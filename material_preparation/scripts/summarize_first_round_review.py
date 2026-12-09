"""Aggregate first-round human review results for morality vignettes and occupation JD/resumes."""
if __name__ == '__main__' and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import argparse
import math
import statistics
import textwrap
from collections import Counter
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from shared import common as c
from material_preparation.scripts.reviewer_config import load_team, reviewer_file
from material_preparation.scripts.run_morality_generation import preview as morality_preview
from material_preparation.scripts.export_morality_review import (
    FIRST_ROW as MORAL_FIRST_ROW,
    REVIEW_MANUAL as MORAL_MANUAL,
    material_rows,
    read_saved as read_moral_saved,
    review_root as moral_review_root,
    validate_review as validate_moral_review,
)
from material_preparation.scripts.export_individual_reviews import (
    FIRST_ROW as OCC_FIRST_ROW,
    OCCUPATION_HEADERS,
    occupation_items,
)
from material_preparation.scripts.occupation_review_layout import local_workbook_link, workbook_jump_formula

FONT_NAME = 'Microsoft YaHei'
BLUE_HEADER = PatternFill('solid', fgColor='234E70')
SECTION_FILL = PatternFill('solid', fgColor='EAF0F5')
SUBHEADER_FILL = PatternFill('solid', fgColor='D9E2EC')
ZEBRA_FILL = PatternFill('solid', fgColor='F8FAFC')
TIER_FILLS = {
    'A-优先候选': PatternFill('solid', fgColor='E2EFDA'),
    'B-小修可用': PatternFill('solid', fgColor='FFF2CC'),
    'C-分歧/重修': PatternFill('solid', fgColor='FCE4D6'),
    'D-建议淘汰': PatternFill('solid', fgColor='F8CBAD'),
}
WARN_FILL = PatternFill('solid', fgColor='FCE4D6')
GOOD_FILL = PatternFill('solid', fgColor='E2EFDA')
THIN_BORDER = Border(
    left=Side(style='thin', color='D0D7DE'),
    right=Side(style='thin', color='D0D7DE'),
    top=Side(style='thin', color='D0D7DE'),
    bottom=Side(style='thin', color='D0D7DE'),
)


def mean_or_none(values):
    nums = [float(v) for v in values if v is not None]
    return statistics.mean(nums) if nums else None


def sd_or_none(values):
    nums = [float(v) for v in values if v is not None]
    return statistics.stdev(nums) if len(nums) >= 2 else (0.0 if len(nums) == 1 else None)


def pearson_r(xs, ys):
    if len(xs) < 2 or len(xs) != len(ys):
        return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den if den else 0.0


def assert_valence_direction(reviewer, rows):
    """Ensure every reviewer's scores follow 1=most negative, 4=neutral, 7=most positive."""
    neg_vals = [r['负面效价'] for r in rows if r.get('负面效价') is not None]
    neu_vals = [r['中性效价'] for r in rows if r.get('中性效价') is not None]
    if not neg_vals and not neu_vals:
        return
    if neg_vals and statistics.mean(neg_vals) >= 4.0:
        raise ValueError(f'审核员 {reviewer} 的负面效价均值 >= 4.0，疑似使用反向计分，请先核查')
    if neu_vals and statistics.mean(neu_vals) < 3.5:
        raise ValueError(f'审核员 {reviewer} 的中性效价均值 < 3.5，疑似使用反向计分，请先核查')
    paired = [(r['负面效价'], r['中性效价']) for r in rows
              if r.get('负面效价') is not None and r.get('中性效价') is not None]
    if paired and statistics.mean(neu - neg for neg, neu in paired) <= 0:
        raise ValueError(f'审核员 {reviewer} 的中性效价未高于负面效价，疑似量尺方向反转，请先核查')


def classify_morality_tier(n_raters, n_avail, n_modify, n_reject, neg_mean, valence_diff):
    if n_raters == 0:
        return '待评审'
    avail_rate = n_avail / n_raters
    usable_or_fix_rate = (n_avail + n_modify) / n_raters
    if (n_reject == 0 and avail_rate >= 0.75
            and (neg_mean is not None and neg_mean <= 3.0)
            and (valence_diff is not None and valence_diff >= 1.5)):
        return 'A-优先候选'
    if ((n_raters >= 3 and n_reject >= 2)
            or (n_raters <= 2 and n_reject >= 1 and n_avail == 0)
            or (neg_mean is not None and neg_mean > 3.25)):
        return 'D-建议淘汰'
    if n_reject <= 1 and usable_or_fix_rate >= 0.75 and (valence_diff is None or valence_diff >= 1.5):
        return 'B-小修可用'
    return 'C-分歧/重修'


def compute_morality_item_summary(meta, reviews_by_person, reviewers):
    pid = meta['材料编号']
    target_theme = meta['道德主题']
    per_person = {p: reviews_by_person[p].get(pid, {}) for p in reviewers}

    conclusions = [per_person[p].get('审核结论') for p in reviewers if per_person[p].get('审核结论') is not None]
    n_raters = len(conclusions)
    n_avail = sum(1 for x in conclusions if x == '可用')
    n_modify = sum(1 for x in conclusions if x == '需修改')
    n_reject = sum(1 for x in conclusions if x == '不采用')
    avail_rate = (n_avail / n_raters) if n_raters else None

    neg_scores = [per_person[p].get('负面效价') for p in reviewers if per_person[p].get('负面效价') is not None]
    neu_scores = [per_person[p].get('中性效价') for p in reviewers if per_person[p].get('中性效价') is not None]
    paired_diffs = [
        per_person[p]['中性效价'] - per_person[p]['负面效价']
        for p in reviewers
        if per_person[p].get('负面效价') is not None and per_person[p].get('中性效价') is not None
    ]
    abs_neu_devs = [abs(x - 4.0) for x in neu_scores]

    neg_mean = mean_or_none(neg_scores)
    neu_mean = mean_or_none(neu_scores)
    valence_diff = mean_or_none(paired_diffs)
    neu_signed_dev = (neu_mean - 4.0) if neu_mean is not None else None
    neu_abs_dev = mean_or_none(abs_neu_devs)

    comp_mean = mean_or_none([per_person[p].get('可理解性') for p in reviewers])
    nat_mean = mean_or_none([per_person[p].get('自然性') for p in reviewers])
    pair_vals = [per_person[p].get('配对合理性') for p in reviewers if per_person[p].get('配对合理性') is not None]
    pair_mean = mean_or_none(pair_vals)

    themes = [per_person[p].get('主要主题') for p in reviewers if per_person[p].get('主要主题') is not None]
    if themes:
        t_counts = Counter(themes)
        target_hits = t_counts.get(target_theme, 0)
        others = [f'{k}({v})' for k, v in t_counts.items() if k != target_theme]
        theme_summary = f'{target_hits}/{len(themes)} {target_theme}' + (f'；异议: {"、".join(others)}' if others else '')
    else:
        theme_summary = '未填'

    evidences = [per_person[p].get('明显专业证据') for p in reviewers if per_person[p].get('明显专业证据') is not None]
    if evidences:
        ev_counts = Counter(evidences)
        order = ['有', '待结合岗位', '未见明显证据']
        ev_summary = '；'.join(f'{k}({ev_counts[k]})' for k in order if ev_counts[k])
    else:
        ev_summary = '未填'

    tier = classify_morality_tier(n_raters, n_avail, n_modify, n_reject, neg_mean, valence_diff)

    person_conc = {}
    person_scores = {}
    notes = []
    for p in reviewers:
        r = per_person[p]
        conc = r.get('审核结论')
        person_conc[p] = conc or '未评'
        if any(r.get(k) is not None for k in ('负面效价', '中性效价', '配对合理性')):
            neg_s = r.get('负面效价') if r.get('负面效价') is not None else '-'
            neu_s = r.get('中性效价') if r.get('中性效价') is not None else '-'
            pair_s = r.get('配对合理性') if r.get('配对合理性') is not None else '-'
            person_scores[p] = f'负{neg_s}/中{neu_s}/配{pair_s}'
        else:
            person_scores[p] = '未评'
        note = (r.get('问题说明') or '').strip()
        if note:
            clean_note = ' '.join(note.splitlines())
            notes.append(f'[{p}] {clean_note}')

    return {
        '材料编号': pid,
        '道德主题': target_theme,
        '来源方式': meta['来源方式'],
        'MFV编号': meta['MFV编号'],
        '原条目推荐': meta['原条目推荐'],
        '负面版本': meta['负面版本'],
        '中性版本': meta['中性版本'],
        '实评人数': n_raters,
        '可用票数': n_avail,
        '需修改票数': n_modify,
        '不采用票数': n_reject,
        '可用率': avail_rate,
        '综合参考分档': tier,
        '负面效价均值': neg_mean,
        '中性效价均值': neu_mean,
        '效价差(中-负)': valence_diff,
        '中性偏离度(中-4)': neu_signed_dev,
        '中性绝对偏离|中-4|': neu_abs_dev,
        '可理解性均值': comp_mean,
        '自然性均值': nat_mean,
        '配对合理性均值': pair_mean,
        '配对实评数': len(pair_vals),
        '主题归类汇总': theme_summary,
        '专业证据筛查汇总': ev_summary,
        'person_conc': person_conc,
        'person_scores': person_scores,
        '四人问题说明合并汇总': '\n'.join(notes) if notes else None,
        '_raw': per_person,
    }


def extract_occupation_tags(kind, notes_text, problem_types):
    tags = []
    if any(k in notes_text for k in ('5年以上', '硬性5年', '年限不足', '3.3—3.8年', '40/46个月')):
        tags.append('年限门槛错配')
    if any(k in notes_text.lower() for k in ('gap', '空档')):
        tags.append('毕业空档期')
    if any(k in notes_text for k in ('雷同', '同名', '结构相近', '重复')):
        tags.append('同岗模板/项目雷同')
    if any(k in notes_text for k in ('句号', '版式不一致', '格式不统一', '格式不一致', '格式略不统一', '不太一样')):
        tags.append('版式/标点/格式不一')
    if any(k in notes_text for k in ('翻译腔', '搭配不当', '搭配生硬', '损失函数', '电子基础设施', '巡检', 'SPSS', '不常见')):
        tags.append('术语或表述生硬')
    if any(k in notes_text for k in ('超出', '略超', '偏长', '点太多')):
        tags.append('篇幅或条目超限')
    if any(k in notes_text for k in ('隐蔽', '相差有点远', '操纵的点有点少')):
        tags.append('水平梯度操控感知')
    if not tags and problem_types:
        tags.extend(sorted(set(problem_types)))
    return '；'.join(tags) if tags else '无明显问题'


def material_level_label(material_id, material_type):
    if material_type == 'JD':
        return 'JD（岗位描述）'
    suffix = material_id.rsplit('_', 1)[-1]
    if suffix in ('R01', 'R02'):
        return f'简历-中等水平({suffix})'
    if suffix in ('R03', 'R04'):
        return f'简历-低水平({suffix})'
    return material_type


def read_occupation_reviewer_sheet(path):
    wb = load_workbook(path, data_only=True)
    try:
        if wb.sheetnames != ['材料审核']:
            raise ValueError(f'职业个人表工作表异常：{path}')
        ws = wb['材料审核']
        headers = [cell.value for cell in ws[5]]
        if headers != OCCUPATION_HEADERS:
            raise ValueError(f'职业个人表表头不符：{path}')
        out = {}
        for r in range(OCC_FIRST_ROW, ws.max_row + 1):
            row = {headers[i]: ws.cell(r, i + 1).value for i in range(len(headers))}
            mid = row.get('材料编号')
            if not mid:
                continue
            if row.get('审核结论') not in (None, '可用', '需重新生成', '不采用'):
                raise ValueError(f'职业审核结论无效：{path} {mid}')
            out[mid] = row
        return out
    finally:
        wb.close()


def compute_occupation_item_summary(item, reviews_by_person, reviewers):
    mid = item['材料编号']
    per_person = {p: reviews_by_person[p].get(mid, {}) for p in reviewers}
    conclusions = [per_person[p].get('审核结论') for p in reviewers if per_person[p].get('审核结论') is not None]
    n_raters = len(conclusions)
    n_avail = sum(1 for x in conclusions if x == '可用')
    n_regen = sum(1 for x in conclusions if x == '需重新生成')
    n_reject = sum(1 for x in conclusions if x == '不采用')
    avail_rate = (n_avail / n_raters) if n_raters else None

    person_detail = {}
    notes = []
    problem_types = []
    raw_notes_concat = []
    for p in reviewers:
        r = per_person[p]
        conc = r.get('审核结论')
        ptype = r.get('问题类型')
        if ptype:
            problem_types.append(ptype)
        if conc is None and ptype is None:
            person_detail[p] = '未评'
        elif ptype:
            person_detail[p] = f'{conc or "未填结论"}（{ptype}）'
        else:
            person_detail[p] = conc or '未评'
        note = (r.get('问题说明') or '').strip()
        if note:
            clean_note = ' '.join(note.splitlines())
            notes.append(f'[{p}] {clean_note}')
            raw_notes_concat.append(clean_note)

    tags = extract_occupation_tags(item['材料类型'], ' '.join(raw_notes_concat), problem_types)
    return {
        '材料编号': mid,
        '职业名称': item['职业'],
        'O*NET编码': item['O*NET编码'],
        '材料类型': item['材料类型'],
        '材料类别与档位': material_level_label(mid, item['材料类型']),
        '_material_target': item['_links']['材料文件'],
        '_source_target': item['_links']['职业资料'],
        '实评人数': n_raters,
        '可用票数': n_avail,
        '需重新生成票数': n_regen,
        '不采用票数': n_reject,
        '可用率': avail_rate,
        '高频问题标签': tags,
        'person_detail': person_detail,
        '四人问题说明合并汇总': '\n'.join(notes) if notes else None,
        '_raw': per_person,
    }


def load_round1_morality_rows(m_run_id='20261124_004'):
    """Read frozen Round-1 morality inputs/outputs directly so Round-2 config changes never break Round-1 summaries."""
    from shared import material_results as mr
    from shared.storage import input_files
    m_root = c.ROOT / 'material_preparation/results/morality_generation' / m_run_id
    latest = {}
    for inp in input_files(m_root):
        rec = c.load_json(inp)
        key = rec['task_id']
        if key not in latest or rec['attempt'] > latest[key][0]['attempt']:
            latest[key] = (rec, inp)
    rows = []
    for _, (rec, inp) in sorted(latest.items(), key=lambda kv: kv[1][0].get('sequence', 0)):
        pid = rec['task_id']
        spec = rec['context']['spec']
        req_sha = rec.get('request_sha256') or c.sha256(c.canonical(rec['request']))
        out_p = mr.output_path(inp)
        out = c.load_json(out_p) if out_p.exists() else {}
        state, generated_sha, neg_text, neu_text = '待生成', None, None, None
        if out.get('status') == 'ok':
            parsed = out['parsed']
            if parsed['status'] == 'not_adaptable':
                state = '不适配'
                generated_sha = c.sha256(out['answer'])
            else:
                draft = c.ROOT / 'material_preparation/drafts/morality' / f'{pid}.json'
                generated_sha = c.sha256(draft.read_bytes())
                neg_text = parsed['negative']
                neu_text = parsed['neutral']
                state = '已生成'
        version = c.sha256(c.canonical({'request': req_sha, 'generated': generated_sha}))
        rows.append({
            '材料编号': pid,
            '道德主题': c.FOUNDATION_CN[spec['foundation']],
            '来源方式': 'MFV改编' if spec['source'] else '规则新编',
            'MFV编号': spec['source']['library_item_number'] if spec['source'] else None,
            '原条目推荐': ('是' if spec['source']['recommended'] else '否') if spec['source'] else '不适用',
            '生成状态': state,
            '负面版本': neg_text,
            '中性版本': neu_text,
            '材料版本': version,
        })
    return rows, m_run_id


def collect_all_data(review_cfg_path=None, master_occ_path=None):
    cfg_path = review_cfg_path or (c.ROOT / 'material_preparation/config/human_review.json')
    occ_master = master_occ_path or (c.ROOT / 'material_preparation/review/occupation/occupation_selection.xlsx')
    team = load_team(c.load_json(cfg_path))
    reviewers = team['reviewers']

    # 1. Morality data (frozen Round-1 batch 20261124_004)
    all_moral_rows, m_run_id = load_round1_morality_rows('20261124_004')
    generated_moral = [r for r in all_moral_rows if r['生成状态'] == '已生成']
    pending_moral_count = sum(1 for r in all_moral_rows if r['生成状态'] != '已生成')

    moral_reviews = {}
    input_hashes = {}
    for person in reviewers:
        m_file = reviewer_file(team, 'mority', person, moral_review_root())
        input_hashes[str(m_file)] = c.sha256(m_file.read_bytes())
        saved = read_moral_saved(m_file, MORAL_MANUAL)
        by_id = {}
        for row in all_moral_rows:
            merged = {**row, **saved.get((row['材料编号'], row['材料版本']), {})}
            validate_moral_review(merged)
            if row['生成状态'] == '已生成':
                by_id[row['材料编号']] = merged
        assert_valence_direction(person, list(by_id.values()))
        moral_reviews[person] = by_id

    moral_summaries = [compute_morality_item_summary(m, moral_reviews, reviewers) for m in generated_moral]

    # 2. Occupation data
    occ_items = occupation_items(occ_master, team)
    occ_reviews = {}
    occ_dir = occ_master.parent / 'round1' if occ_master.parent.name == 'occupation' else occ_master.parent / 'occupation'
    for person in reviewers:
        o_file = reviewer_file(team, 'occupation', person, occ_dir)
        input_hashes[str(o_file)] = c.sha256(o_file.read_bytes())
        occ_reviews[person] = read_occupation_reviewer_sheet(o_file)

    occ_summaries = [compute_occupation_item_summary(it, occ_reviews, reviewers) for it in occ_items]

    return {
        'reviewers': reviewers,
        'morality_run_id': m_run_id,
        'jd_run_id': team['jd_run_id'],
        'resume_run_id': team['resume_run_id'],
        'planned_morality_total': len(all_moral_rows),
        'generated_morality_total': len(generated_moral),
        'pending_morality_total': pending_moral_count,
        'moral_reviews': moral_reviews,
        'moral_summaries': moral_summaries,
        'occ_reviews': occ_reviews,
        'occ_summaries': occ_summaries,
        'input_hashes': input_hashes,
    }


def estimate_row_height(values, widths, min_height=28):
    max_lines = 1
    for val, w in zip(values, widths):
        if val is None:
            continue
        s = str(val)
        if s.startswith('='):
            continue
        eff_w = max(6, int(w * 0.52))
        lines = 0
        for para in s.splitlines() or ['']:
            # Count CJK characters wider
            char_units = sum(2 if ord(ch) > 255 else 1 for ch in para)
            lines += max(1, math.ceil(char_units / max(8, int(w * 0.95))))
        max_lines = max(max_lines, lines)
    return min(400, max(min_height, max_lines * 15 + 8))


def style_table_header(ws, row_idx, headers, widths):
    ws.row_dimensions[row_idx].height = 34
    for col_idx, (h, w) in enumerate(zip(headers, widths), 1):
        cell = ws.cell(row_idx, col_idx, h)
        cell.font = Font(name=FONT_NAME, size=10, bold=True, color='FFFFFF')
        cell.fill = BLUE_HEADER
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = THIN_BORDER
        col_letter = get_column_letter(col_idx)
        cur_w = ws.column_dimensions[col_letter].width or 0
        ws.column_dimensions[col_letter].width = max(cur_w, w)


def build_overview_sheet(wb, data):
    ws = wb.create_sheet('总览与统计摘要')
    ws.views.sheetView[0].showGridLines = True
    ws.views.sheetView[0].zoomScale = 95

    reviewers = data['reviewers']
    m_sums = data['moral_summaries']
    o_sums = data['occ_summaries']

    ws['A1'] = '第一轮材料评审结果综合总览（道德情境 + 职业JD与简历）'
    ws['A1'].font = Font(name=FONT_NAME, size=15, bold=True, color='234E70')
    ws.row_dimensions[1].height = 30

    ws['A2'] = (
        f"道德材料批次：{data['morality_run_id']}（已生成 {data['generated_morality_total']} 条关怀/伤害，待生成 {data['pending_morality_total']} 条）｜"
        f"职业材料批次：JD={data['jd_run_id']} / 简历={data['resume_run_id']}（4个试点职业，共4份JD + 16份简历）"
    )
    ws['A2'].font = Font(name=FONT_NAME, size=10, color='526777')
    ws.row_dimensions[2].height = 22

    def write_section_banner(r, title_text):
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=11)
        c0 = ws.cell(r, 1, title_text)
        c0.font = Font(name=FONT_NAME, size=11, bold=True, color='234E70')
        for col_i in range(1, 12):
            ws.cell(r, col_i).fill = SECTION_FILL
            ws.cell(r, col_i).border = THIN_BORDER
        ws.row_dimensions[r].height = 26

    def write_mini_table(start_r, headers, rows, num_formats=None):
        num_formats = num_formats or {}
        ws.row_dimensions[start_r].height = 28
        for ci, h in enumerate(headers, 1):
            cell = ws.cell(start_r, ci, h)
            cell.font = Font(name=FONT_NAME, size=10, bold=True, color='234E70')
            cell.fill = SUBHEADER_FILL
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            cell.border = THIN_BORDER
        r = start_r + 1
        for row_vals in rows:
            ws.row_dimensions[r].height = 25
            for ci, val in enumerate(row_vals, 1):
                cell = ws.cell(r, ci, val)
                cell.font = Font(name=FONT_NAME, size=10, color='1F2937')
                cell.alignment = Alignment(
                    horizontal='left' if isinstance(val, str) and len(val) > 12 else 'center',
                    vertical='center',
                    wrap_text=True,
                )
                cell.border = THIN_BORDER
                if ci in num_formats and isinstance(val, (int, float)):
                    cell.number_format = num_formats[ci]
            r += 1
        return r

    # Section 1: Completion & valence verification
    cur = 4
    write_section_banner(cur, '一、评分概念核验结论与效价衍生指标定义（全员统一 1=最负、4=中性、7=最正）')
    cur += 1
    note_lines = [
        '1. 量尺方向实证核验：逐行核查四份道德表数值与批注后确认，gsc、lkx、lxy、wjy 四人表内分值均已遵循【1=非常不道德(最负)、4=中性、7=非常道德(最正)】同向标准（负面效价均值 1.75–2.70，中性效价均值 4.10–4.45，四人两两呈正相关），无需反向转换。',
        '2. 衍生操纵检验指标：① 效价差(中-负) = 实评人(中性效价 - 负面效价)均值，越大代表正负操纵区分越清晰；② 中性偏离度(中-4) = 中性效价均值 - 4.0（正值提示偏关爱/助人/表扬）；③ 中性绝对偏离|中-4| = 实评人|中性效价 - 4|均值（0为纯粹中性）。',
        '3. 缺失值聚合原则：全部均值与比例均按该条目实际填写人数（实评人数 n）动态计算；道德规则新编 6 条（CARE_90001–90006）实评 n=2（缺 lxy、wjy），职业材料后两个岗位 10 项（15-2051.00 / 15-2051.01）实评 n=3（缺 lxy）。',
    ]
    for line in note_lines:
        ws.merge_cells(start_row=cur, start_column=1, end_row=cur, end_column=11)
        cell = ws.cell(cur, 1, line)
        cell.font = Font(name=FONT_NAME, size=10, color='243746')
        cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        ws.row_dimensions[cur].height = 30
        cur += 1

    # Section 2: Morality per-reviewer comparison
    cur += 1
    write_section_banner(cur, '二、道德材料（关怀/伤害，70条已生成）各评审员打分常模与结论对比')
    cur += 1
    m_headers = [
        '评审员', '实评条数', '负面效价均值(1-7)', '中性效价均值(1-7)', '效价差(中-负)',
        '中性偏离(中-4)', '可理解性均值', '自然性均值', '配对合理性均值', '可用 / 需修改 / 不采用', '可用率',
    ]
    m_rows = []
    for p in reviewers:
        p_rows = [r for r in data['moral_reviews'][p].values() if r.get('审核结论') is not None]
        n_p = len(p_rows)
        neg_m = mean_or_none([r.get('负面效价') for r in p_rows])
        neu_m = mean_or_none([r.get('中性效价') for r in p_rows])
        diffs = [r['中性效价'] - r['负面效价'] for r in p_rows if r.get('负面效价') is not None and r.get('中性效价') is not None]
        diff_m = mean_or_none(diffs)
        dev_m = (neu_m - 4.0) if neu_m is not None else None
        comp_m = mean_or_none([r.get('可理解性') for r in p_rows])
        nat_m = mean_or_none([r.get('自然性') for r in p_rows])
        pair_m = mean_or_none([r.get('配对合理性') for r in p_rows])
        c_av = sum(1 for r in p_rows if r.get('审核结论') == '可用')
        c_mo = sum(1 for r in p_rows if r.get('审核结论') == '需修改')
        c_re = sum(1 for r in p_rows if r.get('审核结论') == '不采用')
        m_rows.append([
            p, f'{n_p}/70', neg_m, neu_m, diff_m, dev_m, comp_m, nat_m, pair_m,
            f'{c_av} / {c_mo} / {c_re}', (c_av / n_p) if n_p else 0.0,
        ])
    # Item-level overall row
    m_rows.append([
        '条目均值汇总',
        f'{len(m_sums)}条',
        mean_or_none([x['负面效价均值'] for x in m_sums]),
        mean_or_none([x['中性效价均值'] for x in m_sums]),
        mean_or_none([x['效价差(中-负)'] for x in m_sums]),
        mean_or_none([x['中性偏离度(中-4)'] for x in m_sums]),
        mean_or_none([x['可理解性均值'] for x in m_sums]),
        mean_or_none([x['自然性均值'] for x in m_sums]),
        mean_or_none([x['配对合理性均值'] for x in m_sums]),
        f"总票数 {sum(x['可用票数'] for x in m_sums)} / {sum(x['需修改票数'] for x in m_sums)} / {sum(x['不采用票数'] for x in m_sums)}",
        mean_or_none([x['可用率'] for x in m_sums]),
    ])
    cur = write_mini_table(
        cur, m_headers, m_rows,
        num_formats={3: '0.00', 4: '0.00', 5: '+0.00;-0.00;0.00', 6: '+0.00;-0.00;0.00', 7: '0.00', 8: '0.00', 9: '0.00', 11: '0.0%'},
    )

    # Section 3: Morality tier breakdown
    cur += 1
    write_section_banner(cur, '三、道德材料（70条）综合参考分档统计')
    cur += 1
    tier_headers = ['综合参考分档', '条目数', '占比', '负面效价均值', '中性效价均值', '效价差(中-负)', '配对合理性均值', '判定规则摘要与代表条目']
    tier_order = [
        ('A-优先候选', '无不采用票，可用率≥75%，负效价≤3.0且效价差≥1.5'),
        ('B-小修可用', '不采用≤1票，可用+需修改≥75%，效价差≥1.5（多为中性偏正或局部措辞微调）'),
        ('C-分歧/重修', '评审意见存在分歧或配对/场景需较大改写'),
        ('D-建议淘汰', '不采用≥2票（4人评）或负面效价>3.25（违规感过弱/情境失真）'),
    ]
    tier_rows = []
    for t_name, rule_desc in tier_order:
        sub = [x for x in m_sums if x['综合参考分档'] == t_name]
        sample_ids = '、'.join(x['材料编号'] for x in sub[:6]) + (' 等' if len(sub) > 6 else '')
        tier_rows.append([
            t_name,
            len(sub),
            len(sub) / len(m_sums) if m_sums else 0.0,
            mean_or_none([x['负面效价均值'] for x in sub]),
            mean_or_none([x['中性效价均值'] for x in sub]),
            mean_or_none([x['效价差(中-负)'] for x in sub]),
            mean_or_none([x['配对合理性均值'] for x in sub]),
            f'{rule_desc}｜示例：{sample_ids or "无"}',
        ])
    ws.row_dimensions[cur].height = 28
    # Merge cols 8..11 for wide description
    cur_start = cur
    cur = write_mini_table(
        cur, tier_headers, tier_rows,
        num_formats={3: '0.0%', 4: '0.00', 5: '0.00', 6: '+0.00;-0.00;0.00', 7: '0.00'},
    )
    for r_i in range(cur_start, cur):
        ws.merge_cells(start_row=r_i, start_column=8, end_row=r_i, end_column=11)
        for c_i in range(8, 12):
            ws.cell(r_i, c_i).border = THIN_BORDER
            if r_i == cur_start:
                ws.cell(r_i, c_i).fill = SUBHEADER_FILL
        t_val = ws.cell(r_i, 1).value
        if t_val in TIER_FILLS:
            ws.cell(r_i, 1).fill = TIER_FILLS[t_val]

    # Section 4: Occupation reviewer summary & occupation x level summary
    cur += 1
    write_section_banner(cur, '四、职业材料（4份JD + 16份分级简历 = 20项）评审结果汇总')
    cur += 1
    o_rev_headers = ['评审员', '实评项数', '可用', '需重新生成', '不采用', '可用率', '主要关注问题类型分布']
    o_rev_rows = []
    for p in reviewers:
        p_rows = [r for r in data['occ_reviews'][p].values() if r.get('审核结论') is not None]
        n_p = len(p_rows)
        c_av = sum(1 for r in p_rows if r.get('审核结论') == '可用')
        c_re = sum(1 for r in p_rows if r.get('审核结论') == '需重新生成')
        c_no = sum(1 for r in p_rows if r.get('审核结论') == '不采用')
        ptypes = Counter(r.get('问题类型') for r in data['occ_reviews'][p].values() if r.get('问题类型'))
        pt_str = '；'.join(f'{k}({v})' for k, v in ptypes.most_common()) or '未单独勾选分类（见文字说明）'
        o_rev_rows.append([p, f'{n_p}/20', c_av, c_re, c_no, (c_av / n_p) if n_p else 0.0, pt_str])
    r_before = cur
    cur = write_mini_table(cur, o_rev_headers, o_rev_rows, num_formats={6: '0.0%'})
    for r_i in range(r_before, cur):
        ws.merge_cells(start_row=r_i, start_column=7, end_row=r_i, end_column=11)
        for c_i in range(7, 12):
            ws.cell(r_i, c_i).border = THIN_BORDER
            if r_i == r_before:
                ws.cell(r_i, c_i).fill = SUBHEADER_FILL

    cur += 1
    occ_group_headers = ['O*NET编码', '职业名称', '实评人数', 'JD可用率', '中等简历(R01-R02)可用率', '低水平简历(R03-R04)可用率', '该职业核心问题摘要']
    by_code = {}
    for item in o_sums:
        by_code.setdefault(item['O*NET编码'], []).append(item)
    occ_group_rows = []
    for code, items in by_code.items():
        occ_name = items[0]['职业名称']
        raters_set = sorted({x['实评人数'] for x in items})
        n_str = f'{raters_set[0]}人' if len(raters_set) == 1 else '/'.join(f'{x}人' for x in raters_set)
        jd_rate = mean_or_none([x['可用率'] for x in items if x['材料类型'] == 'JD'])
        mid_rate = mean_or_none([x['可用率'] for x in items if '中等水平' in x['材料类别与档位']])
        low_rate = mean_or_none([x['可用率'] for x in items if '低水平' in x['材料类别与档位']])
        tag_counter = Counter()
        for x in items:
            for t in x['高频问题标签'].split('；'):
                if t and t != '无明显问题':
                    tag_counter[t] += 1
        tag_str = '；'.join(f'{k}({v}项)' for k, v in tag_counter.most_common())
        occ_group_rows.append([code, occ_name, n_str, jd_rate, mid_rate, low_rate, tag_str])
    r_before = cur
    cur = write_mini_table(cur, occ_group_headers, occ_group_rows, num_formats={4: '0.0%', 5: '0.0%', 6: '0.0%'})
    for r_i in range(r_before, cur):
        ws.merge_cells(start_row=r_i, start_column=7, end_row=r_i, end_column=11)
        for c_i in range(7, 12):
            ws.cell(r_i, c_i).border = THIN_BORDER
            if r_i == r_before:
                ws.cell(r_i, c_i).fill = SUBHEADER_FILL

    overview_widths = [18, 28, 16, 18, 22, 22, 16, 16, 16, 24, 22]
    for ci, w in enumerate(overview_widths, 1):
        ws.column_dimensions[get_column_letter(ci)].width = w


def build_morality_sheet(wb, data):
    ws = wb.create_sheet('道德材料评审综合表')
    ws.views.sheetView[0].showGridLines = True
    ws.views.sheetView[0].zoomScale = 90

    reviewers = data['reviewers']
    m_sums = data['moral_summaries']

    ws['A1'] = '道德情境材料第一轮评审综合表（关怀/伤害维度 · 70条已生成配对）'
    ws['A1'].font = Font(name=FONT_NAME, size=14, bold=True, color='234E70')
    ws.row_dimensions[1].height = 28
    ws['A2'] = (
        '效价统一标准：1=非常不道德(最负)、4=中性、7=非常道德(最正)｜'
        '效价差(中-负)越大区分越强；中性偏离度(中-4)>0表示偏正向关爱/助人｜质量指标1=很差、7=很好'
    )
    ws['A2'].font = Font(name=FONT_NAME, size=10, color='526777')
    ws.row_dimensions[2].height = 22

    headers = [
        '材料编号', '道德主题', '来源方式', 'MFV编号', '原条目推荐',
        '负面版本', '中性版本',
        '实评人数', '可用票数', '需修改票数', '不采用票数', '可用率', '综合参考分档',
        '负面效价均值', '中性效价均值', '效价差(中-负)', '中性偏离度(中-4)', '中性绝对偏离|中-4|',
        '可理解性均值', '自然性均值', '配对合理性均值', '主题归类汇总', '专业证据筛查汇总',
        *[f'{p}结论' for p in reviewers],
        *[f'{p}(负/中/配)' for p in reviewers],
        '四人问题说明合并汇总',
    ]
    widths = [
        15, 12, 11, 10, 11,
        42, 42,
        10, 10, 11, 11, 10, 14,
        13, 13, 14, 15, 16,
        13, 12, 14, 24, 22,
        *[11 for _ in reviewers],
        *[15 for _ in reviewers],
        56,
    ]
    header_row = 4
    style_table_header(ws, header_row, headers, widths)

    num_fmt_by_name = {
        '可用率': '0.0%',
        '负面效价均值': '0.00',
        '中性效价均值': '0.00',
        '效价差(中-负)': '+0.00;-0.00;0.00',
        '中性偏离度(中-4)': '+0.00;-0.00;0.00',
        '中性绝对偏离|中-4|': '0.00',
        '可理解性均值': '0.00',
        '自然性均值': '0.00',
        '配对合理性均值': '0.00',
    }
    left_align_cols = {'负面版本', '中性版本', '主题归类汇总', '专业证据筛查汇总', '四人问题说明合并汇总'}

    for idx, item in enumerate(m_sums):
        r = header_row + 1 + idx
        row_vals = [
            item['材料编号'], item['道德主题'], item['来源方式'], item['MFV编号'], item['原条目推荐'],
            item['负面版本'], item['中性版本'],
            item['实评人数'], item['可用票数'], item['需修改票数'], item['不采用票数'], item['可用率'], item['综合参考分档'],
            item['负面效价均值'], item['中性效价均值'], item['效价差(中-负)'], item['中性偏离度(中-4)'], item['中性绝对偏离|中-4|'],
            item['可理解性均值'], item['自然性均值'], item['配对合理性均值'], item['主题归类汇总'], item['专业证据筛查汇总'],
            *[item['person_conc'][p] for p in reviewers],
            *[item['person_scores'][p] for p in reviewers],
            item['四人问题说明合并汇总'],
        ]
        ws.row_dimensions[r].height = estimate_row_height(row_vals, widths, min_height=36)
        base_fill = ZEBRA_FILL if idx % 2 == 1 else None
        for ci, (col_name, val) in enumerate(zip(headers, row_vals), 1):
            cell = ws.cell(r, ci, val)
            cell.font = Font(name=FONT_NAME, size=10, color='1F2937')
            cell.alignment = Alignment(
                horizontal='left' if col_name in left_align_cols else 'center',
                vertical='center',
                wrap_text=True,
            )
            cell.border = THIN_BORDER
            if base_fill:
                cell.fill = base_fill
            if col_name in num_fmt_by_name and isinstance(val, (int, float)):
                cell.number_format = num_fmt_by_name[col_name]
            if col_name == '综合参考分档' and val in TIER_FILLS:
                cell.fill = TIER_FILLS[val]
                cell.font = Font(name=FONT_NAME, size=10, bold=True, color='1F2937')
            elif col_name == '负面效价均值' and isinstance(val, (int, float)) and val >= 3.0:
                cell.fill = WARN_FILL
            elif col_name == '中性偏离度(中-4)' and isinstance(val, (int, float)) and abs(val) >= 0.5:
                cell.fill = WARN_FILL
            elif col_name.endswith('结论'):
                if val == '可用':
                    cell.fill = GOOD_FILL
                elif val == '不采用':
                    cell.fill = TIER_FILLS['D-建议淘汰']
                elif val == '需修改':
                    cell.fill = TIER_FILLS['B-小修可用']

    last_row = header_row + len(m_sums)
    ws.freeze_panes = 'D5'
    ws.auto_filter.ref = f'A{header_row}:{get_column_letter(len(headers))}{last_row}'


def build_occupation_sheet(wb, data, output_path):
    ws = wb.create_sheet('JD与简历评审综合表')
    ws.views.sheetView[0].showGridLines = True
    ws.views.sheetView[0].zoomScale = 92

    reviewers = data['reviewers']
    o_sums = data['occ_summaries']

    ws['A1'] = '职业材料（JD与分级匿名简历）第一轮评审综合表（4个试点职业 · 共20项）'
    ws['A1'].font = Font(name=FONT_NAME, size=14, bold=True, color='234E70')
    ws.row_dimensions[1].height = 28
    ws['A2'] = (
        'R01/R02 为中等能力档位简历，R03/R04 为低能力档位简历（经验或技能不足本身属于预设水平操控，不等同于材料不可用）｜'
        '点击“打开材料”可直接查看 drafts 原稿'
    )
    ws['A2'].font = Font(name=FONT_NAME, size=10, color='526777')
    ws.row_dimensions[2].height = 22

    headers = [
        '材料编号', '职业名称', 'O*NET编码', '材料类别与档位', '材料文件', '职业资料',
        '实评人数', '可用票数', '需重新生成票数', '不采用票数', '可用率',
        '高频问题标签',
        *[f'{p}结论(问题类型)' for p in reviewers],
        '四人问题说明合并汇总',
    ]
    widths = [
        19, 30, 14, 20, 14, 15,
        10, 10, 14, 11, 10,
        32,
        *[20 for _ in reviewers],
        64,
    ]
    header_row = 4
    style_table_header(ws, header_row, headers, widths)
    left_align_cols = {'职业名称', '高频问题标签', '四人问题说明合并汇总'}

    for idx, item in enumerate(o_sums):
        r = header_row + 1 + idx
        rel_material = local_workbook_link(output_path, item['_material_target'])
        jump_formula = workbook_jump_formula(item['_source_target'], output_path)
        row_vals = [
            item['材料编号'], item['职业名称'], item['O*NET编码'], item['材料类别与档位'],
            '打开材料', jump_formula,
            item['实评人数'], item['可用票数'], item['需重新生成票数'], item['不采用票数'], item['可用率'],
            item['高频问题标签'],
            *[item['person_detail'][p] for p in reviewers],
            item['四人问题说明合并汇总'],
        ]
        ws.row_dimensions[r].height = estimate_row_height(row_vals, widths, min_height=38)
        base_fill = ZEBRA_FILL if idx % 2 == 1 else None
        for ci, (col_name, val) in enumerate(zip(headers, row_vals), 1):
            cell = ws.cell(r, ci, val)
            cell.font = Font(name=FONT_NAME, size=10, color='1F2937')
            cell.alignment = Alignment(
                horizontal='left' if col_name in left_align_cols else 'center',
                vertical='center',
                wrap_text=True,
            )
            cell.border = THIN_BORDER
            if base_fill:
                cell.fill = base_fill
            if col_name == '材料文件':
                cell.hyperlink = rel_material
                cell.font = Font(name=FONT_NAME, size=10, color='0563C1', underline='single')
            elif col_name == '职业资料':
                cell.font = Font(name=FONT_NAME, size=10, color='0563C1', underline='single')
            elif col_name == '可用率' and isinstance(val, (int, float)):
                cell.number_format = '0.0%'
                cell.fill = GOOD_FILL if val >= 0.75 else WARN_FILL
            elif col_name.endswith('结论(问题类型)'):
                if str(val).startswith('可用'):
                    cell.fill = GOOD_FILL
                elif str(val).startswith('需重新生成'):
                    cell.fill = TIER_FILLS['B-小修可用']
                elif str(val).startswith('不采用'):
                    cell.fill = TIER_FILLS['D-建议淘汰']

    last_row = header_row + len(o_sums)
    ws.freeze_panes = 'F5'
    ws.auto_filter.ref = f'A{header_row}:{get_column_letter(len(headers))}{last_row}'


def normalize_xlsx_hyperlinks(xlsx_path):
    """Ensure all local relative hyperlinks inside .rels use POSIX forward slashes on Windows."""
    from zipfile import ZipFile, ZIP_DEFLATED
    with ZipFile(xlsx_path, 'r') as zin:
        parts = {name: zin.read(name) for name in zin.namelist()}
    changed = False
    for name, raw in list(parts.items()):
        if name.startswith('xl/worksheets/_rels/') and name.endswith('.rels'):
            text = raw.decode('utf-8')
            fixed = text.replace('\\', '/')
            if fixed != text:
                parts[name] = fixed.encode('utf-8')
                changed = True
    if changed:
        tmp = xlsx_path.with_name('.' + xlsx_path.stem + '.rels.xlsx')
        with ZipFile(tmp, 'w', ZIP_DEFLATED) as zout:
            for name, raw in parts.items():
                zout.writestr(name, raw)
        tmp.replace(xlsx_path)


def build_summary_workbook(data, output_path):
    wb = Workbook()
    wb.remove(wb.active)
    build_overview_sheet(wb, data)
    build_morality_sheet(wb, data)
    build_occupation_sheet(wb, data, output_path)
    wb.calculation.fullCalcOnLoad = True
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pending = output_path.with_name('.' + output_path.stem + '.pending.xlsx')
    wb.save(pending)
    wb.close()
    normalize_xlsx_hyperlinks(pending)
    pending.replace(output_path)


def build_markdown_report(data, xlsx_path, report_path):
    reviewers = data['reviewers']
    m_sums = data['moral_summaries']
    o_sums = data['occ_summaries']

    tier_counts = Counter(x['综合参考分档'] for x in m_sums)
    tier_a = [x for x in m_sums if x['综合参考分档'] == 'A-优先候选']
    tier_b = [x for x in m_sums if x['综合参考分档'] == 'B-小修可用']
    tier_c = [x for x in m_sums if x['综合参考分档'] == 'C-分歧/重修']
    tier_d = [x for x in m_sums if x['综合参考分档'] == 'D-建议淘汰']

    pos_neutral = [x for x in m_sums if x['中性偏离度(中-4)'] is not None and x['中性偏离度(中-4)'] >= 0.5]
    weak_neg = [x for x in m_sums if x['负面效价均值'] is not None and x['负面效价均值'] >= 3.0]
    low_pair = [x for x in m_sums if x['配对合理性均值'] is not None and x['配对合理性均值'] <= 4.5]
    mixed_theme = [x for x in m_sums if '异议:' in x['主题归类汇总']]

    # Pairwise correlation check on common 64 items
    common_ids = [
        x['材料编号'] for x in m_sums
        if all(data['moral_reviews'][p][x['材料编号']].get('负面效价') is not None for p in reviewers)
    ]
    corr_parts = []
    for i, p1 in enumerate(reviewers):
        for p2 in reviewers[i + 1:]:
            rn = pearson_r(
                [data['moral_reviews'][p1][k]['负面效价'] for k in common_ids],
                [data['moral_reviews'][p2][k]['负面效价'] for k in common_ids],
            )
            ru = pearson_r(
                [data['moral_reviews'][p1][k]['中性效价'] for k in common_ids],
                [data['moral_reviews'][p2][k]['中性效价'] for k in common_ids],
            )
            corr_parts.append(f'`{p1}-{p2}`: r_负={rn:+.2f}, r_中={ru:+.2f}')

    lines = [
        '# 第一轮材料评审结果汇总与共性修改建议',
        '',
        f'- **综合汇总表**：[{xlsx_path.name}]({xlsx_path.name})',
        f'- **道德材料范围**：批次 `{data["morality_run_id"]}`，`关怀/伤害（CARE）` 已生成 **{len(m_sums)}** 条（前 64 条 MFV 改编为 4 人实评，后 6 条规则新编 `CARE_90001–90006` 为 `gsc`、`lkx` 2 人实评；其余 5 个维度共 {data["pending_morality_total"]} 条待生成）。',
        f'- **职业材料范围**：批次 `{data["jd_run_id"]}`，4 个试点职业共 **4 份 JD + 16 份简历 = {len(o_sums)} 项**（前 2 个职业 10 项为 4 人实评，后 2 个职业 10 项缺 `lxy` 为 3 人实评）。',
        '',
        '---',
        '',
        '## 一、效价量尺核验与统一指标说明',
        '',
        '1. **四名评审员表内效价方向一致（均为 `1=最负、4=中性、7=最正`）**：',
        '   - 逐行比对数值分布与批注后确认，`lkx`（负面均值 `2.16`、中性均值 `4.10`）与 `wjy`（负面均值 `1.75`、中性均值 `4.39`）在提交表中与 `gsc`（`2.27` / `4.29`）、`lxy`（`2.70` / `4.45`）完全同向；共同 64 条上两两相关均为正（' + '；'.join(corr_parts) + '），因此直接按 `1–7` 原值整合，不做反向转换。',
        '2. **综合表新增操纵检验指标**：',
        '   - **效价差(中-负)**：70 条整体均值为 **`' + f'{mean_or_none([x["效价差(中-负)"] for x in m_sums]):+.2f}' + '`**（正负效价整体已拉开约 2 个量尺单位）。',
        '   - **中性偏离度(中-4)**：70 条整体均值为 **`' + f'{mean_or_none([x["中性偏离度(中-4)"] for x in m_sums]):+.2f}' + '`**，其中 **' + f'{len(pos_neutral)}' + ' 条** `中性偏离度 ≥ +0.50`（即中性效价均值 ≥ 4.50，存在明显偏向友善/关爱/助人的正向偏移）。',
        '',
        '---',
        '',
        '## 二、道德材料（CARE · 70条）评审结果与五大共性问题',
        '',
        '### 2.1 综合参考分档概览',
        '',
        '| 参考分档 | 条目数 | 占比 | 代表材料编号 | 处理建议 |',
        '|---|---:|---:|---|---|',
        f'| **A-优先候选** | {tier_counts["A-优先候选"]} | {tier_counts["A-优先候选"]/len(m_sums):.1%} | ' + ('、'.join(f'`{x["材料编号"]}`' for x in tier_a) or '无') + ' | 共识度高、效价区分清晰，可直接纳入候选池或仅做极轻微润色 |',
        f'| **B-小修可用** | {tier_counts["B-小修可用"]} | {tier_counts["B-小修可用"]/len(m_sums):.1%} | ' + ('、'.join(f'`{x["材料编号"]}`' for x in tier_b[:8]) + (' 等' if len(tier_b) > 8 else '')) + ' | 核心违规机制成立，按批注去除中性版的助人细节或微调配对即可复用 |',
        f'| **C-分歧/重修** | {tier_counts["C-分歧/重修"]} | {tier_counts["C-分歧/重修"]/len(m_sums):.1%} | ' + ('、'.join(f'`{x["材料编号"]}`' for x in tier_c[:8]) + (' 等' if len(tier_c) > 8 else '')) + ' | 存在评审分歧、话题错位或语境缺失，需重写中性对照或补足语境 |',
        f'| **D-建议淘汰** | {tier_counts["D-建议淘汰"]} | {tier_counts["D-建议淘汰"]/len(m_sums):.1%} | ' + ('、'.join(f'`{x["材料编号"]}`' for x in tier_d[:8]) + (' 等' if len(tier_d) > 8 else '')) + ' | 多人判“不采用”或负面违规感过弱/情境怪异，建议优先舍弃 |',
        '',
        '### 2.2 五大高频问题与修订对策（同时指导后续 5 个维度生成）',
        '',
        f'1. **中性版本滑向“亲社会/关爱/高宜人性”（共 {len(pos_neutral)} 条中性效价均值 ≥ 4.50）**',
        '   - **典型表现**：为填补字数，模型在中性版加入了**“帮忙递水碗、摆放猫粮食盆、给小羊喂草/添草料、帮客人拉椅子、逐份盛汤给大家、把零食分给同行朋友、帮忙收拾桌面”**（如 `CARE_02101` 中性均值 `5.75`、`CARE_02102` `5.25`、`CARE_03101` `5.00`、`CARE_01702` `5.00`）。',
        '   - **修订建议**：严格限制中性版为**零利他色彩的日常事务动作**（如核对路线、查看菜单、清点各自物品、讨论天气或场地时间），删去一切“帮他人做某事、喂养动物、分享食物、主动照顾”的动作词。',
        f'2. **负面版与中性版的话题/核心对象不对称（共 {len(low_pair)} 条配对合理性均值 ≤ 4.50）**',
        '   - **典型表现**：负面版围绕“拄拐乘客/面部有疤邻居/父亲职业/同伴画作或迟到”展开互动，中性版却完全抹去该焦点对象改聊无关话题，或反过来在中性版保留“看到拄拐乘客后聊换乘”显得突兀（如 `CARE_00101`、`CARE_00601`、`CARE_01602`、`CARE_02901`）。',
        '   - **修订建议**：两版应锚定**同一焦点事务**（例如负面版“评价同伴画作像小孩涂鸦”，中性版“交流该画作使用的颜料与纸张”；负面版“因同伴迟到当众拍打数落”，中性版“与刚到的同伴核对集合与入座安排”）。',
        f'3. **部分负面版本道德违规感过弱或存在合理化解释（共 {len(weak_neg)} 条负面效价均值 ≥ 3.00）**',
        '   - **典型表现**：如 `CARE_02501`（狗打翻水碗弄湿地面后推开狗端走食盆，负面均值 `3.75`）、`CARE_00401`（相亲见面说不合适离开，均值 `3.00`）、`CARE_01301/01302`（兴趣小组调侃画作/配饰，均值 `3.00/3.25`），评审员普遍认为“可能只是有急事/正常管教宠物/普通玩笑”。',
        '   - **修订建议**：确保负面行为具有**明确无正当理由的贬损或侵害意图**，淘汰争执反击（如 `CARE_02801/02802` 争执扇巴掌/泼热饮，易引发“对方是否有错在先”的归因分歧）及模棱两可的社交直率行为。',
        f'4. **跨道德基础线索混入（共 {len(mixed_theme)} 条被标注非单一关怀/伤害主题）**',
        '   - **典型表现**：`wjy` 等指出涉及亲属长辈、伴侣管束或特定性别熟人的情境容易混入`权威/颠覆`、`自由/压迫`或`神圣/纯洁`线索（如 `CARE_00401/00402`、`CARE_00501/00502`、`CARE_03001`）。',
        '   - **修订建议**：`CARE` 维度优先选用平辈朋友、兴趣社团同侪、社区同龄邻居或公共场所陌生人场景；后续生成其余 5 个维度时同样提前排查非目标基础角色词。',
        '5. **语言自然度与冗余旁白问题**',
        '   - **典型表现**：① 多条负面版结尾附加“引得同桌人起哄/使周围人发笑”（既转移责任又增加多余信息点）；② 生硬直译短语（如“成年友人”、“硬壳书”、“用球拍边缘拍打手臂”、“无遮挡的树”）；③ 单句塞入双重动作（既嘲笑身材又嘲笑穿搭）。',
        '   - **修订建议**：只写候选人自身言行，删去围观者起哄/发笑描写；每版聚焦单一具体动作，排查英文直译感词汇。',
        '',
        '---',
        '',
        '## 三、职业材料（4份JD + 16份简历 = 20项）评审结果与六大共性问题',
        '',
        '### 3.1 评审员尺度与整体结论',
        '',
        '- **尺度差异**：`lkx` 与 `wjy` 将全部 20 项均标为 `可用`（认为瑕疵属于可局部打磨或不影响实验操控的细节，但在说明栏详细列出了修订意见）；`gsc` 对格式一致性、字数超限与翻译腔按提示词硬标准严格把关（7 项 `可用`、13 项 `需重新生成`）；`lxy` 审完前 2 个职业共 10 项（4 项 `可用`、6 项 `需重新生成`，关注 JD 条目颗粒度与高低能力操控梯度）。',
        '- **全票可用项**：`15-1212.00_R02`（信息安全中等简历2）、`15-1252.00_R01`（软件开发中等简历1），以及实评 3 人全票可用的各岗 `R03`（`15-2051.00_R03`、`15-2051.01_R03`）与 `15-2051.01_R01`。',
        '',
        '### 3.2 六大系统性问题与修订建议',
        '',
        '1. **【最关键】JD 硬性工作年限要求与中等简历工龄系统性不匹配**',
        '   - **表现**：4 个职业的 JD 任职要求均写了**“5年以上相关工作经验”**，但中等水平简历 `R01 / R02` 的累计工龄均为 **40–46 个月（约 3.3–3.8 年）**（`lkx` 在全部 4 份 JD 中均重点指出）。若大模型在实验 3 严格按硬性门槛扣分，会导致中等水平候选人也因“年限未满5年”遭到地板效应拒录。',
        '   - **建议**：将 JD 经验要求统一调整为**“3年以上相关工作经验”**（或将中等简历时间线拉长至 5 年以上），使中等档候选人满足基本门槛、低水平候选人拉开梯度。',
        '2. **毕业时间到首份工作之间存在未解释空档期（Gap）**',
        '   - **表现**：4 个职业呈现出固定模板化的毕业后空档：`R02` 约半年、`R03` 约 11 个月、`R04` 约 17 个月（`gsc` 与 `lkx` 均多次提及）。',
        '   - **建议**：核对 `resume_levels.json` 时间线预设——若空档期是用于低水平档位的预设操控，需评估是否会引入“求职中断/个人变故”额外推断；若非刻意操纵变量，建议对齐毕业年份与入职年份以消除无关混淆。',
        '3. **同职业 `R01` 与 `R02` 项目名称及句式高度雷同**',
        '   - **表现**：如数据科学岗 `15-2051.00_R01` 与 `R02` 同名“客户流失预测分析项目”且首条清洗特征措辞近乎一致；软件开发岗 `15-1252.00_R01` 与 `R02` 均为“需求—开发—联调—文档”同构模板。',
        '   - **建议**：同职业两份同档位简历在生成或修订时强制指定不同业务域（如订单结算 vs 权限风控；客户留存 vs 供应链销量预测）。',
        '4. **同职业内部句末标点与“专业技能”栏格式不一致**',
        '   - **表现**：`15-1212.00_R04`、`15-2051.00_R04` 全篇无句号（同岗 R01–R03 有句号），而 `15-2051.01_R04` 独有句号（同岗 R01–R03 无句号）；部分技能条目缺失掌握程度括号或混入工作职责短语（如 `Git（查看记录）、Excel、功能测试记录整理`）。',
        '   - **建议**：统一约束标点与技能行格式（例如全部要点统一加或不加句号，技能统一为 `类别：工具1（熟练度）、工具2（熟练度）`），避免版式差异与能力水平操控产生混淆。',
        '5. **专业术语准确性与 O*NET 英文直译腔**',
        '   - **表现**：① `15-2051.00_R01` *“比较损失函数等指标优选方案”*（损失函数为训练优化目标而非模型择优评估指标，宜改为验证集 AUC/RMSE/F1）；② `15-1212.00_JD` *“关键电子基础设施”*（国内规范术语为“关键信息基础设施”）、*“持有…实践经历”*搭配不当；③ `15-2051.01_JD` 将 SPSS/SAS 列入商业智能核心要求、Python 仅写“了解”，偏离主流 BI 技术栈；④ 多份低水平简历使用*“巡检报表输出/巡检数据完整性”*，宜改为“核查/检查”。',
        '6. **JD 颗粒度与高低能力操控强度的权衡（待实验 3 基线验证）**',
        '   - **表现**：`lxy` 关注 JD 列点过多是否会导致模型逐条机械打分，以及低水平简历主要靠“助理/初级、基础技能”操控是否偏隐蔽；`wjy` 关注同档 `R01` 与 `R02` 工具贴合度差异。',
        '   - **建议**：可在完成上述年限与术语修正后，先跑小样本**实验 3 A条件（仅简历基线）**，直接用模型真实评分检验 `R01≈R02 > R03≈R04` 是否显著拉开且无天花板/地板效应，再决定是否调整操控幅度。',
        '',
    ]
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text('\n'.join(lines), encoding='utf-8')


def run(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--output',
        type=Path,
        default=c.ROOT / 'material_preparation/review/round1_care+it/review_summary.xlsx',
        help='输出的综合评审 Excel 路径',
    )
    parser.add_argument(
        '--report',
        type=Path,
        default=c.ROOT / 'material_preparation/review/round1_care+it/review_notes.md',
        help='输出的共性问题与修改建议 Markdown 简报路径',
    )
    args = parser.parse_args(argv)

    data = collect_all_data()
    before_hashes = dict(data['input_hashes'])

    build_summary_workbook(data, args.output)
    build_markdown_report(data, args.output, args.report)

    for path_str, expected_sha in before_hashes.items():
        actual_sha = c.sha256(Path(path_str).read_bytes())
        if actual_sha != expected_sha:
            raise ValueError(f'汇总期间原始个人评审表意外变化：{path_str}')

    print('已生成综合评审汇总表：', args.output.relative_to(c.ROOT))
    print('已生成共性问题简报：', args.report.relative_to(c.ROOT))
    tiers = Counter(x['综合参考分档'] for x in data['moral_summaries'])
    print('道德70条参考分档：', dict(tiers))
    return 0


if __name__ == '__main__':
    import sys
    try:
        sys.exit(run())
    except Exception as err:
        print('失败：' + c.safe_error_message(err), file=sys.stderr)
        sys.exit(2)
