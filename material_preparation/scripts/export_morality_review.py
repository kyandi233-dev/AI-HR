"""Export the morality master and configured independent reviewers; preserve keyed human inputs."""
if __name__ == '__main__' and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from datetime import date, datetime
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from shared import common as c
from shared.storage import input_files, request_for
from shared import material_results as mr
from material_preparation.scripts.morality_inputs import validate_generated
from material_preparation.scripts.run_morality_generation import preview
from material_preparation.scripts.export_individual_reviews import finish_workbook
from material_preparation.scripts.reviewer_config import load_team, reviewer_file
from material_preparation.scripts.review_support.guidance import build_guidance, append_guidance
from material_preparation.scripts.review_support.paths import review_record

FIRST_ROW = 6
REVIEW_HEADERS = ['材料编号','道德主题','生成状态','负面版本','中性版本','可理解性','自然性','负面效价','中性效价',
                  '主要主题','配对合理性','明显专业证据','审核结论','问题说明','审核日期','材料版本']
REVIEW_MANUAL = ['可理解性','自然性','负面效价','中性效价','主要主题','配对合理性','明显专业证据','审核结论','问题说明','审核日期']

REVIEW_HEADERS_NUMERIC_V2 = ['材料编号','道德主题','生成状态','负面版本','中性版本','可理解性','自然性','负面效价','中性效价',
                             '配对合理性','主题混淆','专业证据','审核结论','问题说明','审核日期','材料版本']
REVIEW_MANUAL_NUMERIC_V2 = ['可理解性','自然性','负面效价','中性效价','配对合理性','主题混淆','专业证据','审核结论','问题说明','审核日期']

MASTER_MANUAL = ['最终是否纳入','决策备注']


def review_root(config=None):
    if config and config.get('review_dir'):
        path = (c.ROOT / config['review_dir']).resolve()
        if not path.is_relative_to(c.ROOT.resolve()):
            raise ValueError('审核输出目录超出项目目录')
        return path
    return c.ROOT / 'material_preparation/review/morality/round1'


def schema_for(scale_version):
    if scale_version == 'numeric_v2':
        return REVIEW_HEADERS_NUMERIC_V2, REVIEW_MANUAL_NUMERIC_V2
    return REVIEW_HEADERS, REVIEW_MANUAL


def has_substantive_comment(cell):
    if not cell.comment:
        return False
    text = (cell.comment.text or '').strip()
    if not text:
        return False
    author = (cell.comment.author or '').strip()
    if author and re.fullmatch(re.escape(author) + r':\s*', text):
        return False
    return True


def read_saved(path, manual):
    result = {}
    if not path.exists():
        return result
    book = load_workbook(path, data_only=False)
    try:
        sheet = book.worksheets[0]
        headers = [cell.value for cell in sheet[5]]
        for cells in sheet.iter_rows(min_row=FIRST_ROW):
            if any(has_substantive_comment(cell) for cell in cells):
                raise ValueError('审核文件有批注，停止覆盖：' + str(path))
            row = dict(zip(headers, [cell.value for cell in cells]))
            if not row.get('材料编号'):
                continue
            values = {key: row.get(key) for key in manual}
            version = row.get('材料版本')
            key = (row['材料编号'], version)
            if key in result:
                raise ValueError('审核文件材料编号与版本重复')
            if version is None and any(value is not None for value in values.values()):
                raise ValueError('旧审核记录没有版本，停止覆盖')
            result[key] = values
        retained = [s for s in book if s.title not in ('提示词与要点','提示词')]
        if len(retained) > (3 if manual == MASTER_MANUAL else 2):
            raise ValueError('审核文件有额外工作表，停止覆盖')
    finally:
        book.close()
    return result


def preserve(current, previous):
    identities = {(row['材料编号'], row['材料版本']) for row in current}
    for key, values in previous.items():
        if key not in identities and any(value is not None for value in values.values()):
            raise ValueError('已审核材料被移除或换版，停止覆盖：' + str(key[0]))
    return [{**row, **previous.get((row['材料编号'], row['材料版本']), {})} for row in current]


def validate_review(row, scale_version='text_v1'):
    _, manual = schema_for(scale_version)
    if row['生成状态'] != '已生成' and any(row.get(key) is not None for key in manual):
        raise ValueError('尚无正文的任务不能填写材料评分或结论：' + row['材料编号'])
    for key in ['可理解性','自然性','负面效价','中性效价','配对合理性']:
        value = row.get(key)
        if value is not None and (type(value) is not int or not 1 <= value <= 7):
            raise ValueError(key + '须为1–7整数')
    if scale_version == 'numeric_v2':
        if row.get('主题混淆') not in (None, 0, 1) or isinstance(row.get('主题混淆'), bool):
            raise ValueError('主题混淆须为0或1')
        if row.get('专业证据') not in (None, 0, 1, 2) or isinstance(row.get('专业证据'), bool):
            raise ValueError('专业证据须为0、1或2')
        if row.get('审核结论') not in (None, 0, 1, 2) or isinstance(row.get('审核结论'), bool):
            raise ValueError('审核结论须为0、1或2')
        return
    if row.get('审核结论') not in (None, '可用', '需修改', '不采用'):
        raise ValueError('审核结论无效')
    if row.get('明显专业证据') not in (None, '未见明显证据', '有', '待结合岗位'):
        raise ValueError('明显专业证据选项无效')
    if row.get('主要主题') not in (None, *[c.FOUNDATION_CN[f] for f in c.FOUNDATIONS], '无明显道德主题', '多主题难区分'):
        raise ValueError('主要主题选项无效')


def material_rows(tasks, settings, root, run_id):
    latest = {}
    for inp in input_files(root):
        record = c.load_json(inp)
        key = record['task_id']
        if key not in latest or record['attempt'] > latest[key][0]['attempt']:
            latest[key] = (record, inp)
    rows = []
    content_seen = {}
    for task in tasks:
        pid = task['task_id']
        spec = task['metadata']['spec']
        expected_req = request_for(task, settings)
        req_sha = c.sha256(c.canonical(expected_req))
        state, parsed, generated_sha = '待生成', None, None
        neg_text, neu_text = None, None
        output = None
        if pid in latest:
            record, inp = latest[pid]
            if not mr.request_equivalent(record['request'], expected_req):
                raise ValueError('已有请求与本次协议不一致：' + pid)
            req_sha = record.get('request_sha256') or c.sha256(c.canonical(record['request']))
            out = mr.output_path(inp)
            output = c.load_json(out) if out.exists() else {}
            if output.get('status') == 'ok':
                parsed = output['parsed']
                validate_generated(parsed, task)
                raw = output.get('raw_response') or {}
                if json.loads(output['answer']) != parsed or raw['choices'][0]['message']['content'] != output['answer']:
                    raise ValueError('解析结果与原始响应不一致：' + pid)
                if parsed['status'] == 'not_adaptable':
                    state = '不适配'
                    generated_sha = c.sha256(output['answer'])
                else:
                    draft = c.ROOT / 'material_preparation/drafts/morality' / (pid + '.json')
                    if c.load_json(draft) != parsed:
                        raise ValueError('草稿与成功响应不一致：' + pid)
                    generated_sha = c.sha256(draft.read_bytes())
                    neg_text = parsed['negative']
                    neu_text = parsed['neutral']
                    state = '已生成'
            else:
                state = ('待生成' if not out.exists() else
                         '生成失败' if output.get('status') == 'error' else '调用未完成')
        version = c.sha256(c.canonical({'request': req_sha, 'generated': generated_sha}))
        notes = []
        if parsed:
            notes.extend(parsed.get('review_flags', []))
            if parsed['status'] == 'not_adaptable':
                notes.append(parsed['rejection_reason'])
            else:
                signature = c.sha256(re.sub(r'\s+', '', parsed['negative'] + '\n' + parsed['neutral']))
                if signature in content_seen:
                    notes.append('正文与' + content_seen[signature] + '完全重复，需人工处理')
                else:
                    content_seen[signature] = pid
        if (output or {}).get('error_message'):
            notes.append(output['error_message'])
        rows.append({'材料编号': pid, '道德主题': c.FOUNDATION_CN[spec['foundation']],
                     '来源方式': 'MFV改编' if spec['source'] else '规则新编',
                     'MFV编号': spec['source']['library_item_number'] if spec['source'] else None,
                     '原条目推荐': ('是' if spec['source']['recommended'] else '否') if spec['source'] else '不适用',
                     '生成状态': state, '负面版本': neg_text, '中性版本': neu_text,
                     '生成备注': '；'.join(notes) or None, '材料版本': version,
                     '_prompt': str(latest[pid][1]) if pid in latest else None,
                     '_parsed': parsed, '_error': (output or {}).get('error_message'),
                     '_request_sha256': req_sha})
    return rows


def serial(value):
    return {'date': value.isoformat()} if isinstance(value, (date, datetime)) else value


def supplement_rows(config, catalog):
    """Read direct revisions as review materials, without fabricating API calls or ratings."""
    rows = []
    sources = {item['library_item_number']: item for item in catalog.get('items', [])}
    for run_id in config.get('review_supplement_batches', []):
        from shared.batch import validate_run_id
        validate_run_id(run_id)
        folder = c.ROOT / 'material_preparation/results/morality_generation' / run_id
        info = c.load_json(folder / mr.INFO)
        if info.get('generation_mode') != 'agent_direct_revision':
            raise ValueError('补充审核批次必须为直接修订记录：' + run_id)
        for item in info['generated']['care_revised']['items']:
            path = (c.ROOT / item['file']).resolve()
            if not path.is_relative_to(folder.resolve()):
                raise ValueError('修订文件超出批次目录')
            rec = c.load_json(path)
            pair_id = rec['pair_id']
            if pair_id != item['pair_id']:
                raise ValueError('修订材料编号不一致')
            source = sources.get(rec.get('mfv_number'))
            version = c.sha256(c.canonical({'run_id': run_id, 'pair_id': pair_id,
                                          'negative': rec['negative'], 'neutral': rec['neutral']}))
            rows.append({'材料编号': pair_id, '道德主题': c.FOUNDATION_CN[rec['foundation']],
                         '来源方式': rec['source_kind'], 'MFV编号': rec.get('mfv_number'),
                         '原条目推荐': ('是' if source['recommended'] else '否') if source else '不适用',
                         '生成状态': '已生成', '负面版本': rec['negative'], '中性版本': rec['neutral'],
                         '生成备注': run_id + ' 直接修订；负性保留参照特征，中性沿用005；字数差≤5；待复评',
                         '材料版本': version, '_prompt': str(path), '_record_label': '打开修订记录'})
    if len({row['材料编号'] for row in rows}) != len(rows):
        raise ValueError('补充审核材料编号重复')
    return rows


def sheet_spec(rows, headers, target):
    values, links = [], []
    for number, row in enumerate(rows, FIRST_ROW):
        output = {**row}
        record_header = next((name for name in ('调用输入', '输入或修订记录') if name in headers), None)
        if record_header:
            path = row.get('_prompt')
            output[record_header] = row.get('_record_label', '打开调用输入') if path else None
            if path:
                if not Path(path).is_file():
                    raise ValueError('链接目标不存在：' + path)
                links.append({'cell': get_column_letter(headers.index(record_header) + 1) + str(number), 'target': path})
        values.append([serial(output.get(name)) for name in headers])
    return {'headers': headers, 'rows': values, 'links': links, 'review': str(target)}


def make_payload(config, protocol, catalog, tasks, settings, root, run_id, out_folder=None):
    team = load_team(config)
    people = team['reviewers']
    scale_version = config.get('review_scale_version', 'text_v1')
    rev_headers, rev_manual = schema_for(scale_version)
    target_dir = Path(out_folder) if out_folder else review_root(config)
    current = supplement_rows(config, catalog) + material_rows(tasks, settings, root, run_id)
    if len({row['材料编号'] for row in current}) != len(current):
        raise ValueError('修订材料与生成任务编号重复')
    specs, reviews = [], {}
    before = {}
    for person in people:
        target = reviewer_file(team, 'mority', person, target_dir)
        before[str(target)] = c.sha256(target.read_bytes()) if target.exists() else None
        rows = preserve(current, read_saved(target, rev_manual))
        for row in rows:
            validate_review(row, scale_version)
        reviews[person] = {row['材料编号']: row for row in rows}
        specs.append({**sheet_spec(rows, rev_headers, target), 'kind': 'reviewer', 'title': person + ' · 道德材料审核', 'manual': rev_manual})
    master = target_dir / 'moral_master.xlsx'
    before[str(master)] = c.sha256(master.read_bytes()) if master.exists() else None
    headers = ['材料编号','道德主题','来源方式','MFV编号','原条目推荐','生成状态','负面版本','中性版本','输入或修订记录','生成备注',
               *people, '最终是否纳入','决策备注','材料版本']
    master_rows = preserve(current, read_saved(master, MASTER_MANUAL))
    for row in master_rows:
        for person in people:
            row[person] = reviews[person][row['材料编号']].get('审核结论')
        if row['生成状态'] != '已生成' and any(row.get(k) is not None for k in MASTER_MANUAL):
            raise ValueError('未生成材料不能作最终纳入决定')
        if scale_version == 'numeric_v2':
            if row.get('最终是否纳入') not in (None, 0, 1, 2) or isinstance(row.get('最终是否纳入'), bool):
                raise ValueError('最终纳入选项须为0、1或2')
        elif row.get('最终是否纳入') not in (None, '纳入', '修改后复审', '不纳入'):
            raise ValueError('最终纳入选项无效')
    specs.insert(0, {**sheet_spec(master_rows, headers, master), 'kind': 'master', 'title': '道德材料汇总', 'manual': MASTER_MANUAL})
    return {'specs': specs, 'protocol': protocol, 'catalog': catalog, 'scale_version': scale_version,
            'run_id': run_id, 'config': config, 'reviewers': people, 'target_dir': str(target_dir)}, before


def validate_workbook(path, spec):
    book = load_workbook(path, data_only=False)
    try:
        expected_sheets = ['材料汇总', 'MFV原条目', '定义与标准'] if spec['kind'] == 'master' else ['材料审核', '定义与标准']
        expected_sheets.append('提示词')
        if book.sheetnames != expected_sheets:
            raise ValueError('工作表结构不符')
        sheet = book.worksheets[0]
        if [cell.value for cell in sheet[5]] != spec['headers']:
            raise ValueError('审核表列定义错误')
        version_col = get_column_letter(spec['headers'].index('材料版本') + 1)
        if not sheet.column_dimensions[version_col].hidden:
            raise ValueError('技术版本列应隐藏，避免干扰审核')
        for number, values in enumerate(spec['rows'], FIRST_ROW):
            for col, expected in enumerate(values, 1):
                actual = sheet.cell(number, col).value
                if isinstance(expected, dict) and 'date' in expected:
                    if not isinstance(actual, (date, datetime)) or actual.isoformat()[:10] != expected['date'][:10]:
                        raise ValueError('日期没有保留')
                elif actual != expected:
                    raise ValueError(f'单元格值不符：{number},{col}')
        for link in spec['links']:
            actual = sheet[link['cell']].hyperlink
            if not actual or not actual.target:
                raise ValueError('审核文件链接错误')
            if '\\' in actual.target or ':' in actual.target or actual.target.startswith('/'):
                raise ValueError('审核文件链接必须使用相对正斜杠路径：' + actual.target)
            if (Path(spec['review']).parent / actual.target).resolve() != Path(link['target']).resolve():
                raise ValueError('审核文件链接错误')
    finally:
        book.close()


def run(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config', type=Path)
    p.add_argument('--run-id')
    p.add_argument('--output-dir', type=Path, help='可选覆盖道德审核表输出目录')
    p.add_argument('--master-only', action='store_true', help='仅刷新道德材料汇总表，不重写个人审核表')
    base = Path.home() / '.cache/codex-runtimes/codex-primary-runtime/dependencies/node'
    p.add_argument('--node', type=Path, default=os.environ.get('CODEX_PRIMARY_RUNTIME_NODE', base / 'bin/node.exe'))
    p.add_argument('--node-modules', type=Path, default=os.environ.get('CODEX_PRIMARY_RUNTIME_NODE_MODULES', base / 'node_modules'))
    args = p.parse_args(argv)
    # The current second round uses native copies of the revision table, not this legacy score layout.
    if args.output_dir is None:
        from material_preparation.scripts.morality_inputs import load_inputs
        configured = load_inputs(args.config)[0]
        current = review_root(configured) / 'moral_lxy.xlsx'
        if current.exists():
            check = load_workbook(current, read_only=True)
            copied_layout = check.worksheets[0].title == 'CARE筛修前后对照'
            check.close()
            if copied_layout:
                print('本轮使用原修订对照表后的结论、问题两列；已保留原表及标红，未运行旧版多项评分导出。')
                return 0
    config, protocol, catalog, tasks, settings, root, run_id = preview(args.config, args.run_id)
    if config.get('review_layout') == 'single_master':
        from material_preparation.scripts.review_support.morality_master import export_master
        return export_master(config,tasks,settings,root,run_id,
                             material_rows(tasks,settings,root,run_id),args.node,args.node_modules,args.output_dir)
    payload, before = make_payload(config, protocol, catalog, tasks, settings, root, run_id, args.output_dir)
    target_dir = Path(payload['target_dir'])
    write_specs = [payload['specs'][0]] if args.master_only else payload['specs']
    work = Path(tempfile.mkdtemp(prefix='ai_hr_morality_review_'))
    subprocess.run(['cmd', '/c', 'mklink', '/J', str(work / 'node_modules'), str(args.node_modules.resolve())], check=True, capture_output=True)
    builder = Path(__file__).with_suffix('.mjs')
    shutil.copy2(builder, work / builder.name)
    (work / 'inputs.json').write_text(json.dumps({**payload, 'specs': write_specs}, ensure_ascii=False), encoding='utf-8')
    process = subprocess.run([str(args.node), str(work / builder.name), str(work / 'inputs.json'), str(work)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if process.returncode:
        raise ValueError('Excel生成失败：' + process.stderr[-2200:])
    guide, guide_specs = build_guidance(work / 'guidance', 'morality', args.node, args.node_modules)
    for index, spec in enumerate(write_specs):
        candidate = work / (str(index) + '.xlsx')
        finish_workbook(work / (str(index) + '.authored.xlsx'), candidate, spec)
        from material_preparation.scripts.sync_care_review import set_calculation
        set_calculation(candidate)
        append_guidance(candidate, guide, guide_specs, final_path=spec['review'])
        validate_workbook(candidate, spec)
    for file, sha in before.items():
        path = Path(file)
        actual = c.sha256(path.read_bytes()) if path.exists() else None
        if actual != sha:
            raise ValueError('导出期间人工审核文件已变化，停止覆盖：' + file)
    target_dir.mkdir(parents=True, exist_ok=True)
    for index, spec in enumerate(write_specs):
        target = Path(spec['review'])
        pending_file = target.with_name('.' + target.stem + '.pending.xlsx')
        shutil.copyfile(work / (str(index) + '.xlsx'), pending_file)
        pending_file.replace(target)
    manifest = {'run_id': run_id, 'exported_utc': c.now(), 'planned_pairs': len(payload['specs'][0]['rows']),
                'generation_tasks': len(tasks), 'supplement_batches': config.get('review_supplement_batches', []),
                'scale_version': payload['scale_version'],
                'reviewers': payload['reviewers'],
                'generated_pairs': sum(row[5] == '已生成' for row in payload['specs'][0]['rows']),
                'preview_directory': str(work), 'protocol_sha256': tasks[0]['metadata']['protocol_sha256'],
                'catalog_sha256': tasks[0]['metadata']['catalog_sha256'], 'prompt_sha256': tasks[0]['metadata']['prompt_sha256'],
                'files': [{'path': s['review'], 'sha256': c.sha256(Path(s['review']).read_bytes())} for s in payload['specs']]}
    default_mority = (c.ROOT / 'material_preparation/review/morality/round1').resolve()
    manifest_path = review_record(target_dir, 'morality_review_manifest.json', write=True)
    manifest_path.write_text(c.canonical(manifest) + '\n', encoding='utf-8')
    if args.master_only:
        print('已仅刷新道德材料汇总表；', len(payload['reviewers']), '份个人审核表保持原样未改动。预览：', work)
    else:
        print('已生成1份总表和', len(payload['reviewers']), '份独立审核表至', target_dir.relative_to(c.ROOT), '；预览：', work)
    return 0


if __name__ == '__main__':
    import sys
    try:
        sys.exit(run())
    except Exception as error:
        print(c.safe_error_message(error), file=sys.stderr)
        sys.exit(2)
