"""Export one compact round-three master directly from frozen API outputs."""
import json
import os
import re
import shutil
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as E
from openpyxl import load_workbook
from shared import common as c, material_results as mr
from material_preparation.scripts.review_navigation import xml, encoded, Q, REL
from material_preparation.scripts.run_material_generation import immutable_bytes

HEADERS=['材料编号','生成状态','来源方式','负性版本','中性版本','原始字数（负/中/差）','结论','问题','生成备注','完整调用记录']


def review_rows(rows, tasks, settings, root, run_id):
    """No rewriting of model text; length and formatting issues remain review notes."""
    task_map={t['task_id']:t for t in tasks}
    result=[];links=[]
    rules=root/'writing_rules.txt'
    template=(c.ROOT/c.load_json(root/'批次信息.json')['plans']['moral-generate']['config']['prompt'])
    immutable_bytes(rules,template.read_bytes())
    for number,row in enumerate(rows,6):
        task=task_map[row['材料编号']];spec=task['metadata']['spec']
        source=(f"MFV {row['MFV编号']} 变体{spec['variant']}" if spec['source'] else '规则新编')
        negative,neutral=row['负面版本'],row['中性版本']
        notes=[row['生成备注']] if row['生成备注'] else []
        other=(row.get('_parsed') or {}).get('other_foundations',[])
        if other:notes.append('模型另标主题：'+'、'.join(c.FOUNDATION_CN[x] for x in other))
        lengths=None
        if row['生成状态']=='已生成':
            texts=[re.sub(r'\s+','',x) for x in (negative,neutral)]
            lengths=list(map(len,texts));diff=abs(lengths[0]-lengths[1])
            han_counts=[len(re.findall('[\u4e00-\u9fff]',x)) for x in texts]
            han_diff=abs(han_counts[0]-han_counts[1])
            if diff>=10 or han_diff>=10:notes.append(f'字数参考目标外：字符差{diff}、汉字差{han_diff}；保留模型原句')
            if any(not x.startswith('候选人') for x in texts):notes.append('主语格式待核对')
            if any(x in negative or x in neutral for x in ('平辈','同龄','同辈','同侪')):notes.append('含年龄／辈分限定，待人工核对')
            count_text=f'{lengths[0]} / {lengths[1]} / {diff}\n汉字差 {han_diff}'
        else:count_text=None
        inp=Path(row['_prompt'])
        frozen=c.load_json(inp);out_path=mr.output_path(inp)
        out=c.load_json(out_path) if out_path.exists() else {}
        request=frozen['request'];profile=request['config']
        raw=out.get('raw_response') or {};choices=raw.get('choices') or []
        reasoning=choices[0].get('message',{}).get('reasoning_content','') if choices else ''
        text='\n'.join([
            f'批次：{run_id}',f'材料：{row["材料编号"]}',f'调用状态：{out.get("status","未执行")}',
            f'请求模型：{profile["model"]}',f'返回模型：{out.get("returned_model","")}',
            f'thinking：{profile["thinking"]}',f'完成原因：{out.get("finish_reason","")}',
            f'输入SHA256：{frozen["request_sha256"]}',
            '\n【完整生成提示词】',request['task']['messages'][0]['content'],
            '\n【模型原始正文】',out.get('answer') or '',
            '\n【API返回的思考内容】',reasoning,
            '\n【错误信息】',out.get('error_message') or '',
        ])+'\n'
        record=out_path.with_name('record.txt')
        immutable_bytes(record,text.encode('utf-8'))
        links.append({'cell':f'K{number}','target':str(record)})
        result.append([row['材料编号'],row['生成状态'],source,negative,neutral,count_text,None,None,'；'.join(notes) or None,'查看调用记录'])
    return result,links,rules


def export_master(config, tasks, settings, root, run_id, rows, node, node_modules, output_dir=None):
    folder=Path(output_dir) if output_dir else c.ROOT/config['review_dir']
    folder=folder.resolve()
    if not folder.is_relative_to(c.ROOT.resolve()):raise ValueError('审核表必须位于项目内')
    target=folder/'moral_master.xlsx'
    if target.exists():raise ValueError('总表已存在，停止重导出以保留人工修改：'+str(target))
    if any(row['生成状态'] in ('待生成','调用未完成') for row in rows):
        raise ValueError('本批次仍有未执行或未完成调用，完成后再导出总表')
    values,links,rules=review_rows(rows,tasks,settings,root,run_id)
    counts=dict(Counter(row['生成状态'] for row in rows))
    profile=settings['profiles']['moral_generation']
    work=Path(tempfile.mkdtemp(prefix='ai_hr_round3_master_'))
    subprocess.run(['cmd','/c','mklink','/J',str(work/'node_modules'),str(Path(node_modules).resolve())],check=True,capture_output=True)
    title=c.FOUNDATION_CN[tasks[0]['metadata']['foundation']]+'材料 '+folder.name
    payload={'run_id':run_id,'title':title,'foundation':tasks[0]['metadata']['foundation'],'headers':HEADERS,'rows':values,'counts':counts,
             'model':profile['model'],'thinking':profile['thinking'],'output':str(work/'authored.xlsx'),'work':str(work)}
    (work/'payload.json').write_text(json.dumps(payload,ensure_ascii=False),encoding='utf-8')
    builder=Path(__file__).with_suffix('.mjs');shutil.copyfile(builder,work/builder.name)
    proc=subprocess.run([str(node),str(work/builder.name),str(work/'payload.json')],capture_output=True,text=True,encoding='utf-8',errors='replace')
    if proc.returncode:raise ValueError('总表生成失败：'+proc.stderr[-1800:])
    with ZipFile(work/'authored.xlsx') as z:parts={n:z.read(n) for n in z.namelist()}
    sheet=xml(parts['xl/worksheets/sheet1.xml'])
    hyperlinks=E.Element(Q('hyperlinks'))
    package='http://schemas.openxmlformats.org/package/2006/relationships'
    rels=E.Element('{'+package+'}Relationships')
    for i,link in enumerate([{'cell':'K2','target':str(rules)},*links],1):
        path=Path(link['target']);assert path.is_file()
        rid='rId'+str(i)
        E.SubElement(hyperlinks,Q('hyperlink'),{'ref':link['cell'],'{'+REL+'}id':rid})
        E.SubElement(rels,'{'+package+'}Relationship',{'Id':rid,'Type':REL+'/hyperlink','Target':os.path.relpath(path,folder).replace('\\','/'),'TargetMode':'External'})
    after={'printOptions','pageMargins','pageSetup','headerFooter','rowBreaks','colBreaks','drawing','legacyDrawing','extLst'}
    index=next((i for i,x in enumerate(sheet) if x.tag.split('}')[-1] in after),len(sheet))
    sheet.insert(index,hyperlinks);parts['xl/worksheets/sheet1.xml']=encoded(sheet)
    parts['xl/worksheets/_rels/sheet1.xml.rels']=E.tostring(rels,encoding='utf-8',xml_declaration=True)
    book=xml(parts['xl/workbook.xml']);calc=book.find(Q('calcPr'))
    if calc is None:calc=E.SubElement(book,Q('calcPr'))
    calc.attrib.update(calcMode='autoNoTable',iterate='1',iterateCount='100',iterateDelta='0.001')
    parts['xl/workbook.xml']=encoded(book)
    candidate=work/'moral_master.xlsx'
    with ZipFile(candidate,'w',ZIP_DEFLATED) as z:
        for n,b in parts.items():z.writestr(n,b)
    saved=load_workbook(candidate,rich_text=True)
    try:
        assert saved.sheetnames==['Materials']
        s=saved.worksheets[0]
        assert [s.cell(5,col).value for col in range(2,12)]==HEADERS
        assert s.freeze_panes is None
        for r,expected in enumerate(values,6):
            for col,value in enumerate(expected,2):assert s.cell(r,col).value==value,(r,col)
            assert all(s.cell(r,col).border.left.style for col in range(2,12))
            assert any(f'H{r}' in rule.sqref for rule in s.data_validations.dataValidation)
        for row in s:
            for cell in row:
                if cell.hyperlink:assert (folder/cell.hyperlink.target).resolve().is_file()
    finally:saved.close()
    folder.mkdir(parents=True,exist_ok=True)
    if target.exists():raise ValueError('导出期间总表已创建，停止覆盖')
    with target.open('xb') as f:f.write(candidate.read_bytes())
    receipt=c.ROOT/'material_preparation/results/review_exports/morality/round3/morality_review_manifest.json'
    receipt.parent.mkdir(parents=True,exist_ok=True)
    receipt.write_text(json.dumps({'run_id':run_id,'exported_utc':c.now(),'workbook':target.relative_to(c.ROOT).as_posix(),
                                  'sha256':c.sha256(target.read_bytes()),'reviewers':[],'counts':counts,'rows':len(values),
                                  'prompt_sha256':tasks[0]['metadata']['prompt_sha256'],'preview_directory':str(work)},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('已生成1份总表，无成员文件：',target,'；状态：',counts,'；预览：',work)
    return 0
