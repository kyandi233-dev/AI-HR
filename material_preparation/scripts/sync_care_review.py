"""Synchronize the current CARE JSON, comparison workbook and revision list without API calls."""
if __name__ == '__main__' and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import csv
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from xml.etree import ElementTree as E
from zipfile import ZipFile, ZIP_DEFLATED
from openpyxl import load_workbook
from shared import common as c

RUN_ID = '20261202_010'


def set_calculation(path):
    """Apply workbook settings through XML; the bundled formatter uses unavailable os.fchmod on Windows."""
    with ZipFile(path) as z:
        parts = {name: z.read(name) for name in z.namelist()}
    ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    root = E.fromstring(parts['xl/workbook.xml'])
    calc = root.find(ns + 'calcPr')
    if calc is None:
        calc = E.SubElement(root, ns + 'calcPr')
    calc.attrib.update(calcMode='autoNoTable', iterate='1', iterateCount='100', iterateDelta='0.001')
    parts['xl/workbook.xml'] = E.tostring(root, encoding='utf-8', xml_declaration=True)
    # Match the template's visible font for default/previously blank cells too.
    # Cell sizes, fills, borders, alignment and row/column dimensions stay intact.
    styles = E.fromstring(parts['xl/styles.xml'])
    fonts = styles.find(ns + 'fonts')
    style_xfs = styles.find(ns + 'cellStyleXfs')
    normal = next((x for x in styles.find(ns + 'cellStyles') if x.get('name') == 'Normal'), None)
    if normal is not None:
        font_id = int(style_xfs[int(normal.get('xfId', '0'))].get('fontId', '0'))
        font = fonts[font_id]
        name = font.find(ns + 'name')
        if name is None:
            name = E.SubElement(font, ns + 'name')
        name.set('val', 'Microsoft YaHei')
        scheme = font.find(ns + 'scheme')
        if scheme is not None:
            font.remove(scheme)
    parts['xl/styles.xml'] = E.tostring(styles, encoding='utf-8', xml_declaration=True)
    theme = E.fromstring(parts['xl/theme/theme1.xml'])
    drawing_ns = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
    for kind in ('majorFont', 'minorFont'):
        latin = theme.find('.//' + drawing_ns + kind + '/' + drawing_ns + 'latin')
        if latin is not None:
            latin.set('typeface', 'Microsoft YaHei')
    parts['xl/theme/theme1.xml'] = E.tostring(theme, encoding='utf-8', xml_declaration=True)
    pending = path.with_name('.' + path.stem + '.calculation.xlsx')
    with ZipFile(pending, 'w', ZIP_DEFLATED) as z:
        for name, raw in parts.items():
            z.writestr(name, raw)
    pending.replace(path)


def validate(source, result, records):
    before = load_workbook(source, data_only=False)
    after = load_workbook(result, data_only=False)
    by_id = {r['pair_id']: r for r in records}
    try:
        if before.sheetnames != after.sheetnames:
            raise ValueError('CARE工作表结构变化')
        for old, new in zip(before, after):
            comp = old.title == 'CARE筛修前后对照'
            changed = {'A1', 'A3'}
            for r in range(5, old.max_row + 1):
                rec = by_id[old.cell(r, 1).value]
                for col in ('O', 'Q', 'S', 'T') if comp else ('D', 'E'):
                    changed.add(f'{col}{r}')
                if new.cell(r, 17 if comp else 4).value != rec['negative'] or new.cell(r, 19 if comp else 5).value != rec['neutral']:
                    raise ValueError('Excel正文与当前JSON不一致')
                if not comp and (old.cell(r, 4).value, old.cell(r, 5).value) != (rec['negative'], rec['neutral']):
                    if any(old.cell(r, col).value is not None or old.cell(r, col).comment for col in range(6, 16)):
                        raise ValueError('旧稿已有复评分数或批注，不能将其转记为新稿评分')
            for row in old:
                for cell in row:
                    target = new[cell.coordinate]
                    if cell.coordinate not in changed and target.value != cell.value:
                        raise ValueError('无关内容发生变化：' + cell.coordinate)
                    if cell.comment != target.comment:
                        raise ValueError('批注发生变化：' + cell.coordinate)
            if old.freeze_panes != new.freeze_panes:
                raise ValueError('冻结位置变化')
            old_dv = [(d.type, d.formula1, d.formula2, str(d.sqref)) for d in old.data_validations.dataValidation]
            new_dv = [(d.type, d.formula1, d.formula2, str(d.sqref)) for d in new.data_validations.dataValidation]
            if old_dv != new_dv:
                raise ValueError('评分数据验证发生变化')
    finally:
        before.close()
        after.close()


def run():
    folder = c.ROOT / 'material_preparation/review/morality/round2'
    # The active round now contains one reviewer workbook with appended v3 edits.
    # Never recreate the retired shared workbook or overwrite human annotations.
    personal = folder / 'moral_lxy.xlsx'
    if personal.exists():
        current = load_workbook(personal, read_only=True)
        protected = current.worksheets[0]['U4'].value == '结论'
        current.close()
        if protected:
            print('本轮仅保留moral_lxy.xlsx；原文、结论、问题、标红及care_v3列受保护，未重导出或重建共享表。')
            return 0
    target = folder / 'care_revision_review.xlsx'
    if target.exists():
        current = load_workbook(target, read_only=True)
        copied_layout = current.worksheets[0]['U4'].value == '结论'
        current.close()
        if copied_layout:
            print('修订对照表已直接复制结论、问题并保留原格式；不再使用旧同步器重导出，以免丢失标红。')
            return 0
    source = target if target.exists() else folder / 'CARE_筛修与二轮候选表_20261201_005.xlsx'
    batch = c.ROOT / f'material_preparation/results/morality_generation/{RUN_ID}'
    records = [c.load_json(p) for p in sorted((batch / 'care').glob('*.json'))]
    if len(records) != 34:
        raise ValueError('CARE记录应为34条')
    work = Path(tempfile.mkdtemp(prefix='ai_hr_care_review_'))
    shutil.copy2(source, work / 'before.xlsx')
    sha = c.sha256(source.read_bytes())
    runtime = Path.home() / '.cache/codex-runtimes/codex-primary-runtime/dependencies/node'
    node = Path(os.environ.get('CODEX_PRIMARY_RUNTIME_NODE', runtime / 'bin/node.exe'))
    modules = Path(os.environ.get('CODEX_PRIMARY_RUNTIME_NODE_MODULES', runtime / 'node_modules'))
    subprocess.run(['cmd', '/c', 'mklink', '/J', str(work / 'node_modules'), str(modules)], check=True, capture_output=True)
    builder = Path(__file__).with_suffix('.mjs')
    shutil.copy2(builder, work / builder.name)
    payload = {'source': str(source), 'output': str(work / target.name), 'work': str(work), 'records': records, 'mode': 'edit'}
    inp = work / 'input.json'
    inp.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')
    completed = subprocess.run([str(node), str(work / builder.name), str(inp)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if completed.returncode:
        raise ValueError(completed.stderr[-2000:])
    result = work / target.name
    set_calculation(result)
    validate(source, result, records)
    if c.sha256(source.read_bytes()) != sha:
        raise ValueError('导出期间源审核表已变化，停止覆盖')
    pending = target.with_name('.' + target.stem + '.pending.xlsx')
    shutil.copy2(result, pending)
    pending.replace(target)
    with (batch / '修订清单.csv').open('w', encoding='utf-8-sig', newline='') as f:
        fields = ['材料编号', '入选类型', '伤害子类别', '一轮原负性', '修订负性', '一轮原中性', '修订中性', '负性参照恢复', '字数差', '纯汉字差', '修改建议']
        writer = csv.writer(f)
        writer.writerow(fields)
        for r in records:
            writer.writerow([r['pair_id'], r['selection_type'], r['harm_subcategory'], r['original_negative'], r['negative'],
                             r['original_neutral'], r['neutral'], '、'.join(r['correction']['restored_negative_features']),
                             r['char_diff'], r['han_char_diff'], r['revision_advice']])
    receipt = {'run_id': RUN_ID, 'exported_utc': c.now(), 'workbook': target.relative_to(c.ROOT).as_posix(),
               'workbook_sha256': c.sha256(target.read_bytes()), 'source_backup': str(work / 'before.xlsx'),
               'source_sha256': sha, 'preview_directory': str(work), 'rows': len(records)}
    (folder / 'care_review_manifest.json').write_text(c.canonical(receipt) + '\n', encoding='utf-8')
    info = c.load_json(batch / '批次信息.json')
    info['review_workbook'] = receipt['workbook']
    info['revision_list'] = (batch / '修订清单.csv').relative_to(c.ROOT).as_posix()
    (batch / '批次信息.json').write_text(json.dumps(info, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('已同步CARE对照/复核表及修订清单：', target)
    print('预览与原表备份：', work)
    return 0


if __name__ == '__main__':
    raise SystemExit(run())
