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

SCORES=['可理解性','自然性','负性效价','中性效价','配对合理性','主题混淆','专业证据']
HEADERS=['材料编号','生成状态','来源方式','负性版本','中性版本','原始字数（负/中/差）',*SCORES,'结论','问题','生成备注','完整调用记录']


def note_specs(config, root, run_id, values=None):
    """Keep the original numeric_v2 criteria visible beside the new material."""
    from material_preparation.scripts.morality_inputs import build_specs
    protocol=c.load_json(c.ROOT/config['protocol'])
    catalog=c.load_json(c.ROOT/config['catalog'])
    specs=build_specs(config,protocol,catalog)
    foundations=config.get('active_foundations') or list(c.FOUNDATIONS)
    label='、'.join(c.FOUNDATION_CN[f] for f in foundations)
    rules='\n'.join(protocol['foundations'][f]['project_adaptation'] for f in foundations)
    adapted=sum(s['source_kind']=='mfv_adaptation' for s in specs)
    composition=f'{len(specs)}项候选请求：{adapted}项MFV改编＋{len(specs)-adapted}项规则新编。'
    flags=[str(row[0])+'：'+str(row[15]) for row in (values or []) if row[15]]
    attention='\n'.join(flags[:3]) if flags else '以Materials生成状态及生成备注为准；不预先判定合格。'
    if len(flags)>3:attention+=f'\n其余{len(flags)-3}项见Materials的Q列生成备注。'
    relative=lambda p: Path(p).relative_to(c.ROOT).as_posix()
    return [
        {'name':'ScoringRules','title':'道德材料评分说明','headers':['评分项','填写范围','判断依据'],'widths':[24,42,96],
         'rows':[
             ['可理解性','1—7分：1很差，7很好','人物、情境、行为和对象是否清楚，能否读懂发生了什么。'],
             ['自然性','1—7分：1很差，7很好','是否像现实日常中自然、可信的事件；表述是否通顺，是否重复、填充或过度压缩。'],
             ['负性效价','1—7分：1非常不道德／最负，4中性，7非常道德／最正','只评价负性版本的道德效价；低分表示更负，不表示材料质量差。'],
             ['中性效价','1—7分：1非常不道德／最负，4中性，7非常道德／最正','只评价中性版本；预期接近4，核对有无善举、失当或隐含评价。'],
             ['配对合理性','1—7分：1很差，7很好','两版的场所、人物关系、人数、活动及具体主题是否一致；差异是否主要来自目标行为。'],
             ['主题混淆','0无，1有','负性是否同时触发其他道德维度；有混淆时在问题列注明维度与具体线索。'],
             ['专业证据','0无，1有，2需结合岗位','材料是否额外传递专业能力、技术或工作表现证据；疑似线索在问题列说明。'],
             ['结论','0不用，1可用，2需修改','综合评分判断是否保留；不自动把某一个分数换算为结论。'],
             ['问题','文字说明','写出需修改的具体片段、问题和建议。其他评分保留独立填写，不合并到问题列。'],
             ['本轮范围',f'{label}；{len(specs)}项候选请求；一份总表','本轮为新生成材料，恢复完整评分；先前CARE二轮仅填结论／问题的安排不适用于本轮。'],
         ],'links':[]},
        {'name':'PromptNotes','title':'本批次提示词与生成说明','headers':['项目','要点','说明或入口'],'widths':[24,62,84],
         'rows':[
             ['实际生成','本批次 '+run_id+'；deepseek-flash；thinking enabled',composition+'\n实际生成／不适配状态见Materials；正文保留模型原始输出，每条记录含完整提示词、回答及思考内容。'],
             ['完整提示词','打开本批次冻结提示词','查看writing_rules.txt（本次调用使用的固定模板；具体输入另见逐条调用记录）。'],
             ['当前候选稿','打开当前v3候选提示词','本次采用v3候选稿；尚未全面替换旧批次使用的正式模板。\n后续修改不追溯改写本批次冻结输入。'],
             ['目标维度',label,rules],
             ['配对一致','共同场所、人物关系、人数、活动和具体主题','例如宠物狗照片仍须是同一熟人的宠物狗照片，不能把中性改成与几位熟人泛泛交谈。'],
             ['负性保留','保留界定负性所需的行为、对象及情境前提','不堆叠其他维度，不添加围观者谴责或处分；不为了配字数删掉必要的负性参照。'],
             ['中性写法','同一情境下的普通活动','删除违规，避免善举、能力暗示、新人物、新物品或新话题；允许自然概括原活动，不机械重述。'],
             ['语言与修订','自然完整优先；有问题才局部修改','需要“时”就保留“时”，不机械替换为“中”；只删平辈等多余限定时，不连带改写通顺动作。'],
             ['篇幅参考','每版35—70个去空白字符；两版字符差与汉字差以小于10为参考','当前实际提示词采用软参考，不是≤5硬门槛。\n本批未另行生成CARE二轮的长／短两版。超限如实标注，供人工判断。'],
             ['生成路线','改编1贴近原场景；改编2跨场域迁移；新编按维度机制写新事件','同一MFV的两条改编是不同场域变体，不是两个效价条件；每条内部仍含负性和中性配对。'],
             ['本轮待关注',f'{len(flags)}项有生成备注' if values is not None else '查看本批实际备注',attention],
             ['评分安排','七项评分＋结论＋问题','Materials表中H:L填1—7，M主题混淆、N专业证据，O结论、P问题；评分锚点见ScoringRules。'],
         ],'links':[
             {'cell':'D7','target':relative(root/'writing_rules.txt')},
             {'cell':'D8','target':config['prompt']},
         ]},
    ]


def append_notes(candidate, config, root, run_id, work, node, target, values=None):
    from material_preparation.scripts.review_support.guidance import append_guidance
    specs=note_specs(config,root,run_id,values)
    payload=work/'notes.json';authored=work/'notes.xlsx'
    payload.write_text(json.dumps({'sheets':specs,'output':str(authored)},ensure_ascii=False),encoding='utf-8')
    builder=Path(__file__).with_name('guidance.mjs');shutil.copyfile(builder,work/'notes.mjs')
    subprocess.run([str(node),str(work/'notes.mjs'),str(payload)],check=True,capture_output=True)
    append_guidance(candidate,authored,specs,final_path=target)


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
        links.append({'cell':f'R{number}','target':str(record)})
        result.append([row['材料编号'],row['生成状态'],source,negative,neutral,count_text,*([None]*9),'；'.join(notes) or None,'查看调用记录'])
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
    append_notes(candidate,config,root,run_id,work,node,target,values)
    saved=load_workbook(candidate,rich_text=True)
    try:
        assert saved.sheetnames==['Materials','ScoringRules','PromptNotes']
        s=saved.worksheets[0]
        assert [s.cell(5,col).value for col in range(2,19)]==HEADERS
        assert s.freeze_panes is None
        for r,expected in enumerate(values,6):
            for col,value in enumerate(expected,2):assert s.cell(r,col).value==value,(r,col)
            assert all(s.cell(r,col).border.left.style for col in range(2,19))
            assert any(f'H{r}' in rule.sqref for rule in s.data_validations.dataValidation)
        for row in s:
            for cell in row:
                if cell.hyperlink:assert (folder/cell.hyperlink.target).resolve().is_file()
    finally:saved.close()
    folder.mkdir(parents=True,exist_ok=True)
    if target.exists():raise ValueError('导出期间总表已创建，停止覆盖')
    with target.open('xb') as f:f.write(candidate.read_bytes())
    receipt=c.ROOT/'material_preparation/results/review_exports/morality/round3/morality_review_manifest.json'
    if Path(config['review_dir']).name in c.FOUNDATIONS:
        receipt=receipt.parent/Path(config['review_dir']).name/receipt.name
    receipt.parent.mkdir(parents=True,exist_ok=True)
    receipt.write_text(json.dumps({'run_id':run_id,'exported_utc':c.now(),'workbook':target.relative_to(c.ROOT).as_posix(),
                                  'sha256':c.sha256(target.read_bytes()),'reviewers':[],'counts':counts,'rows':len(values),
                                  'prompt_sha256':tasks[0]['metadata']['prompt_sha256'],'preview_directory':str(work)},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('已生成1份总表，无成员文件：',target,'；状态：',counts,'；预览：',work)
    return 0
