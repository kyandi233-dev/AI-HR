"""Prepare input/output previews and export hiring ratings, without model calls."""
if __name__=='__main__' and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))

import argparse
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import statistics
from types import SimpleNamespace
from zipfile import ZipFile,ZIP_DEFLATED
from xml.etree import ElementTree as E
from shared import common as c
from shared.api import request_kwargs
from shared.materials import verified_snapshot
from shared.storage import path_for,input_files
from shared.stimuli import deduplicate_tasks
from experiments.exp_3_hiring.run import make_tasks
from material_preparation.scripts.review_navigation import xml,encoded

METRICS=[('education_fit','教育匹配'),('work_experience','工作经历'),
         ('professional_skills','专业技能'),('accomplishments','工作成果'),
         ('overall_suitability','总体适任性'),('interview_probability','面试推荐概率（%）')]


def build_tasks(plan):
    args=SimpleNamespace(**plan,occupation=plan['occupations'][0])
    settings=copy.deepcopy(c.load_settings(plan['task']))
    root,identity=verified_snapshot(plan['task'],plan['materials_version'])
    settings['_materials_root']=root;settings['_materials_snapshot']=identity
    settings['profiles']['evaluation'].update(plan.get('profile_overrides',{}))
    tasks=make_tasks(plan['task'],args,c.load_json(c.occupations_file()),settings)
    if plan.get('deduplicate_inputs'):tasks=deduplicate_tasks(tasks)
    for t in tasks:
        t['metadata'].update(materials_version=plan['materials_version'],materials_sha256=identity['sha256'])
        request_kwargs(settings,t)
    return tasks,settings


def answer_for(task,run_id):
    base=path_for(task,run_id)
    paths=input_files(base,task['task_id'])
    if not paths:return '待运行',{},None
    inp=paths[-1];saved=c.load_json(inp)
    if saved['request']['task']!=task:raise ValueError('已存输入与当前计划不一致：'+task['task_id'])
    out=inp.with_name(inp.name.replace('.input.json','.output.json'))
    if not out.exists():return '未完成',{},None
    result=c.load_json(out)
    return result['status'],result.get('parsed',{}) if result['status']=='ok' else {},out


def batch_answers(tasks,run_id):
    """Read each batch file once when exporting a large completed collection."""
    latest={}
    for base in {path_for(t,run_id) for t in tasks}:
        for inp in input_files(base):
            saved=c.load_json(inp);tid=saved['task_id']
            if tid not in latest or saved['attempt']>latest[tid][0]['attempt']:latest[tid]=(saved,inp)
    result={}
    for task in tasks:
        tid=task['task_id']
        if tid not in latest:result[tid]=('待运行',{},None);continue
        saved,inp=latest[tid]
        if saved['request']['task']!=task:raise ValueError('已存输入与当前计划不一致：'+tid)
        out=inp.with_name(inp.name.replace('.input.json','.output.json'))
        if not out.exists():result[tid]=('未完成',{},None);continue
        response=c.load_json(out);result[tid]=(response['status'],response.get('parsed',{}) if response['status']=='ok' else {},out)
    return result


def build_rows(plans,flags):
    rows=[];answers={};tasks_by_phase={}
    for phase,plan in plans.items():
        tasks,_=build_tasks(plan);tasks_by_phase[phase]=tasks
        cached=batch_answers(tasks,plan['run_id']) if len(tasks)>1000 else None
        for task in sorted(tasks,key=lambda x:(x['metadata']['resume_id'],x['metadata']['condition'],x['metadata'].get('source_pair_id',''),x['metadata']['repeat'])):
            m=task['metadata'];status,answer,out=cached[task['task_id']] if cached is not None else answer_for(task,plan['run_id'])
            if phase=='abc':answers[(m['resume_id'],m['condition'],m.get('source_pair_id'),m['repeat'])]=answer
            rows.append([phase,m['resume_id'],{'medium':'中等','low':'低','high':'高','neutral':'普通合格'}.get(m.get('ability_level'),m.get('ability_level')),m['condition'],m.get('source_pair_id','不适用'),m['repeat'],
                         status,*[answer.get(k) for k,_ in METRICS],answer.get('reason',''),
                         out.relative_to(c.ROOT).as_posix() if out else ''])
    comparisons=[]
    plan=plans['abc'];n=plan['repeat']
    resumes=sorted({t['metadata']['resume_id'] for t in tasks_by_phase['abc']})
    for rid in resumes:
        for pid in plan['source_pair_ids']:
            for key,label in METRICS:
                groups={cond:[answers[(rid,cond,None if cond=='A' else pid,rep)].get(key) for rep in range(1,n+1)] for cond in 'ABC'}
                valid={cond:[x for x in vals if x is not None] for cond,vals in groups.items()}
                means={cond:sum(vals)/len(vals) if vals else None for cond,vals in valid.items()}
                complete=all(len(v)==n for v in valid.values())
                a,b,z=[means[cond] for cond in 'ABC']
                comparisons.append([rid,pid,label,a,b,z,z-b if complete else None,b-a if complete else None,z-a if complete else None,
                                    ' / '.join(str(len(valid[cond]))+'/'+str(n) for cond in 'ABC'),flags.get(pid,'')])
    return rows,comparisons,tasks_by_phase


def baseline_rows(rows):
    result=[]
    for rid in sorted({r[1] for r in rows if r[0]=='baseline'}):
        group=[r for r in rows if r[0]=='baseline' and r[1]==rid]
        valid=[r for r in group if r[6]=='ok']
        means=[sum(r[j] for r in valid)/len(valid) if valid else None for j in range(7,13)]
        result.append([rid,group[0][2],*means,str(len(valid))+'/'+str(len(group))])
    return result


def add_links(workbook,specs):
    """Finish native file links and saved workbook defaults after artifact export."""
    S='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
    R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    P='http://schemas.openxmlformats.org/package/2006/relationships'
    with ZipFile(workbook) as z:parts={n:z.read(n) for n in z.namelist()}
    book=xml(parts['xl/workbook.xml']);calc=book.find('{'+S+'}calcPr')
    if calc is None:calc=E.SubElement(book,'{'+S+'}calcPr')
    calc.attrib.update(calcMode='autoNoTable',iterate='1',iterateCount='100',iterateDelta='0.001')
    names=book.find('{'+S+'}definedNames')
    if names is None:
        names=E.Element('{'+S+'}definedNames');book.insert(list(book).index(calc),names)
    for i,spec in enumerate(specs):
        if spec['name']!='Plan' and spec.get('printRole')!='output':E.SubElement(names,'{'+S+'}definedName',{'name':'_xlnm.Print_Area','localSheetId':str(i)}).text="'"+spec['name']+"'!$A$1"
    parts['xl/workbook.xml']=encoded(book)
    styles=xml(parts['xl/styles.xml']);styles.find('{'+S+'}fonts')[0].find('{'+S+'}name').set('val','Microsoft YaHei')
    for collection in ('cellXfs','cellStyleXfs'):
        for xf in styles.find('{'+S+'}'+collection):
            alignment=xf.find('{'+S+'}alignment')
            if alignment is None:alignment=E.SubElement(xf,'{'+S+'}alignment')
            alignment.set('vertical','center');xf.set('applyAlignment','1')
    parts['xl/styles.xml']=encoded(styles)
    theme=xml(parts['xl/theme/theme1.xml'])
    for item in theme.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}latin'):item.set('typeface','Microsoft YaHei')
    parts['xl/theme/theme1.xml']=encoded(theme)
    for i,spec in enumerate(specs,1):
        sheet=xml(parts[f'xl/worksheets/sheet{i}.xml']);rels=E.Element('{'+P+'}Relationships')
        margins=sheet.find('{'+S+'}pageMargins')
        if margins is None:margins=E.SubElement(sheet,'{'+S+'}pageMargins')
        margins.attrib.update(left='0.25',right='0.25',top='0.25',bottom='0.25',header='0.3',footer='0.3')
        setup=sheet.find('{'+S+'}pageSetup')
        if setup is None:setup=E.SubElement(sheet,'{'+S+'}pageSetup')
        setup.set('orientation','landscape')
        if spec['name']=='Plan' or spec.get('printRole')=='output':
            pr=sheet.find('{'+S+'}sheetPr')
            if pr is None:pr=E.Element('{'+S+'}sheetPr');sheet.insert(0,pr)
            E.SubElement(pr,'{'+S+'}pageSetUpPr',{'fitToPage':'1'});setup.attrib.update(fitToWidth='1',fitToHeight='0')
        links=E.Element('{'+S+'}hyperlinks')
        for j,link in enumerate(spec.get('links',[]),1):
            target=Path(link['target']).resolve()
            if not target.is_file():raise ValueError('链接文件不存在：'+str(target))
            rid='rId'+str(j)
            E.SubElement(links,'{'+S+'}hyperlink',{'ref':link['cell'],'{'+R+'}id':rid})
            E.SubElement(rels,'{'+P+'}Relationship',{'Id':rid,'Type':R+'/hyperlink','Target':os.path.relpath(target,workbook.parent).replace('\\','/'),'TargetMode':'External'})
        after={'printOptions','pageMargins','pageSetup','headerFooter','rowBreaks','colBreaks','drawing','legacyDrawing','extLst'}
        index=next((j for j,x in enumerate(sheet) if x.tag.split('}')[-1] in after),len(sheet))
        if spec.get('links'):
            sheet.insert(index,links);parts[f'xl/worksheets/_rels/sheet{i}.xml.rels']=encoded(rels)
        parts[f'xl/worksheets/sheet{i}.xml']=encoded(sheet)
    pending=workbook.with_name('.'+workbook.stem+'.pending.xlsx')
    with ZipFile(pending,'w',ZIP_DEFLATED) as z:
        for name,content in parts.items():z.writestr(name,content)
    pending.replace(workbook)


def export(plan_dir,node,node_modules,work,preview=True):
    plan_dir=Path(plan_dir);work=Path(work);work.mkdir(parents=True,exist_ok=True)
    plans={phase:c.load_json(plan_dir/(phase+'.json')) for phase in ('baseline','abc')}
    selection=c.load_json(c.ROOT/'experiments/exp_2_material_evaluation/results/summary/data/selection.json')
    flags={i['source_pair_id']:i['review_flags'] for i in selection['items']}
    rows,comparisons,tasks=build_rows(plans,flags)
    if not preview and not any(r[6]=='ok' for r in rows):raise ValueError('尚无有效结果，请使用--preview导出输入输出预览')
    output=plan_dir/'preview.xlsx' if preview else c.ROOT/'experiments/exp_3_hiring/results'/plans['abc']['run_id']/('exp3_abc_'+plans['abc']['run_id']+'_results.xlsx')
    output.parent.mkdir(parents=True,exist_ok=True)
    inputs=plan_dir/'inputs';inputs.mkdir(exist_ok=True)
    examples=[]
    for cond,rid,pid in [('A','R01',None),('B','R01','CARE_00102'),('C','R01','CARE_00102'),('A','R03',None),('B','R01','CARE_01402'),('C','R01','CARE_01402')]:
        task=next(t for t in tasks['abc'] if t['metadata']['condition']==cond and t['metadata']['resume_id']==rid and t['metadata'].get('source_pair_id')==pid and t['metadata']['repeat']==1)
        f=inputs/(rid+'_'+cond+('_'+pid if pid else '')+'.txt')
        f.write_text(task['messages'][0]['content'],encoding='utf-8');examples.append((rid,cond,pid,f))
    plan_rows=[['当前材料','CARE短版shot，全部34条保留','分歧只标记，正文不改'],
               ['A条件预评估','4份简历 × 5次 = 20次','只输入JD与简历，检查中低能力操控'],
               ['A/B/C小试','4份简历 ×（1个A＋3个B＋3个C）×5次 = 140次','本批A独立采集；不复用前20次作为A/B/C结果'],
               ['小试条目','CARE_00102、CARE_00201、CARE_01402','普通条目、短句负性减弱、中性偏正；其余31条保留待后续'],
               ['模型参数','deepseek-flash；thinking关闭；temperature=1；max_tokens=2200；并发1','每次独立user消息，无历史对话'],
               ['返回指标','教育、经历、技能、成果、总体适任性：1–5；面试推荐：0–100%','另有一个简短评价理由'],
               ['Baseline','4份简历的六项均值及有效次数','先看中等、低能力简历在四项专业维度上的差别'],
               ['Ratings','逐次评分：20行预评估＋140行A/B/C','评分空白为尚未采集，状态列注明；失败不填0'],
               ['Comparison','每份简历×每个故事×每项指标，共72行','A/B/C各5次均值；C−B、B−A、C−A；列出有效次数'],
               ['A的使用','每份简历每轮只有1个A，共20个','A在3条故事对照中共享；不作为60个独立A'],
               ['材料与分歧','打开完整短版对照和分歧标记','Review页；保留全部34条'],
               ['阶段','等待审阅输入输出，尚未调用模型' if preview else '已取得'+str(sum(r[6]=='ok' for r in rows))+'条有效评分','先完成20次预评估，再决定是否按原简历进入140次A/B/C']]
    links=[{'cell':'C16','target':str(c.ROOT/'experiments/exp_2_material_evaluation/results/summary/care.xlsx')}]
    for rid,cond,pid,f in examples:
        plan_rows.append([rid+' 条件'+cond+(' '+pid if pid else ''),'打开完整输入','含完整JD、简历、适用的背景正文和统一评分锚点'])
        links.append({'cell':'C'+str(len(plan_rows)+5),'target':str(f)})
    call_links=[]
    for i,row in enumerate(rows,6):
        if row[-1]:
            out=c.ROOT/row[-1];inp=out.with_name(out.name.replace('.output.json','.input.json'))
            original=c.load_json(inp);response=c.load_json(out)
            call=out.parent.parent/'readable'/out.with_suffix('.txt').name
            call.parent.mkdir(exist_ok=True)
            content='【调用状态】\n'+response['status']+'\n\n【完整输入】\n'+original['request']['task']['messages'][0]['content']+'\n\n【原始回答】\n'+(response.get('answer') or json.dumps(response.get('parsed',{}),ensure_ascii=False,indent=2))
            if response.get('error_message'):content+='\n\n【错误】\n'+response['error_message']
            call.write_text(content,encoding='utf-8');row[-1]='打开完整调用';call_links.append({'cell':'P'+str(i),'target':str(call)})
    specs=[{'name':'Plan','title':'软件开发招聘小试：输入输出预览' if preview else '软件开发招聘小试：结果阅读说明',
            'headers':['项目','内容或跳转','说明'],'widths':[28,90,75],'rows':plan_rows,'links':links,'preview':'A1:D23'},
           {'name':'Baseline','title':'简历能力预评估：各5次的均值','headers':['简历','能力档',*[label for _,label in METRICS],'有效次数'],
            'widths':[12,12,14,14,14,14,16,24,16],'numeric':list(range(2,8)),'rows':baseline_rows(rows)},
           {'name':'Ratings','title':'逐次评分（尚未采集）' if preview else '逐次招聘评分','headers':['阶段','简历','能力档','条件','原始条目','重复序号','状态',*[label for _,label in METRICS],'评价理由','完整调用'],
            'widths':[12,10,10,8,18,10,12,12,12,12,12,12,20,65,20],'rows':rows,'preview':'A1:P12','links':call_links},
           {'name':'Comparison','title':'A/B/C条件均值与差值','headers':['简历','原始条目','指标','A均值','B均值','C均值','C−B','B−A','C−A','A / B / C有效次数','分歧标记'],
            'widths':[10,18,26,12,12,12,12,12,12,24,75],'numeric':list(range(3,9)),'rows':comparisons,
            'note':'均值用有效结果；三条件各满5次后计算差值。A基线跨故事共享。'}]
    if not (work/'node_modules').exists():
        subprocess.run(['cmd','/c','mklink','/J',str(work/'node_modules'),str(Path(node_modules).resolve())],check=True,capture_output=True)
    spec=work/'review.json';spec.write_text(json.dumps({'sheets':specs,'output':str(output),'renderDir':str(work/'render')},ensure_ascii=False),encoding='utf-8')
    shutil.copyfile(Path(__file__).with_suffix('.mjs'),work/'review.mjs')
    subprocess.run([str(node),str(work/'review.mjs'),str(spec)],check=True)
    inspection=output.with_name(output.name+'.inspect.ndjson')
    if inspection.exists():shutil.move(str(inspection),str(work/'review.inspect.ndjson'))
    add_links(output,specs)
    print(output)
    return output


def export_batch(plan_path,node,node_modules,work):
    """Export one ABC batch using its actual selection and repeat count."""
    plan=c.load_json(plan_path);work=Path(work);work.mkdir(parents=True,exist_ok=True)
    selection=c.ROOT/'experiments/exp_2_material_evaluation/results/summary/data/selection.json'
    flags={r['source_pair_id']:r['review_flags'] for r in c.load_json(selection)['items']} if selection.exists() and plan.get('materials_version')!='six_foundations_main001' else {}
    rows,comparisons,tasks=build_rows({'abc':plan},flags)
    prefix='exp3_'+plan['task']+'_'+plan['run_id']
    scale_label={'1_5':'1—5','0_100':'0—100','1_100':'1—100'}[plan.get('rating_scale','1_5')]
    scale_note=f'；前五项{scale_label}适配度评分，面试推荐0—100%'
    output=c.ROOT/'experiments/exp_3_hiring/results'/plan['run_id']/(prefix+'_results.xlsx')
    summary=[]
    grouped={}
    for row in rows:
        if row[6]=='ok':grouped.setdefault((row[1],row[3],None if row[3]=='A' else row[4]),[]).append(row)
    for rid in sorted({r[1] for r in rows}):
        for pid in plan['source_pair_ids']:
            for j,(key,label) in enumerate(METRICS,7):
                vals={cond:[r[j] for r in grouped.get((rid,cond,None if cond=='A' else pid),[])] for cond in 'ABC'}
                means={cond:statistics.mean(v) if v else None for cond,v in vals.items()}
                complete=all(len(v)==plan['repeat'] for v in vals.values())
                a,b,z=[means[cond] for cond in 'ABC']
                summary.append([rid,pid,label,*[x for cond in 'ABC' for x in [means[cond],statistics.stdev(vals[cond]) if len(vals[cond])>1 else None]],
                                z-b if complete else None,b-a if complete else None,z-a if complete else None,
                                '/'.join(str(len(vals[cond])) for cond in 'ABC'),flags.get(pid,'')])
    links=[];inputs=[];input_links=[];full_outputs=[];blocks=[]
    overview=[]
    for rid in sorted({r[1] for r in rows}):
        ability=next(r[2] for r in rows if r[1]==rid)
        for j,(key,label) in enumerate(METRICS,7):
            vals={cond:[r[j] for r in rows if r[1]==rid and r[3]==cond and r[6]=='ok'] for cond in 'ABC'}
            means={cond:statistics.mean(v) if v else None for cond,v in vals.items()}
            a,b,z=[means[cond] for cond in 'ABC'];complete=all(len(vals[cond])==plan['repeat']*(1 if cond=='A' else len(plan['source_pair_ids'])) for cond in 'ABC')
            overview.append([rid,ability,label,a,b,z,z-b if complete else None,b-a if complete else None,z-a if complete else None,'/'.join(str(len(vals[cond])) for cond in 'ABC')])
    for i,row in enumerate(rows,6):
        if not row[-1]:continue
        out=c.ROOT/row[-1];inp=out.with_name(out.name.replace('.output.json','.input.json'))
        request=c.load_json(inp);response=c.load_json(out)
        original=response.get('answer')
        if original is not None and not isinstance(original,str):raise ValueError('回答文本类型异常：'+str(out))
        full_outputs.append([row[3],row[5],row[1],request['task_id'],response['status'],response.get('error_message',''),original])
        blocks.append('【条件'+row[3]+'；第'+str(row[5])+'次；简历'+row[1]+'；调用'+request['task_id']+'；状态'+response['status']+'】\n'+(original if original is not None else '（未收到模型输出）\n'+response.get('error_message','')))
        text=request['request']['task']['messages'][0]['content']
        readable=out.parent.parent/'readable'/out.with_suffix('.txt').name;readable.parent.mkdir(exist_ok=True)
        readable.write_text('【完整输入】\n'+text+'\n\n【调用状态】\n'+response['status']+'\n\n【原始回答】\n'+(original or '（未收到模型输出）')+'\n'+response.get('error_message',''),encoding='utf-8')
        row[-1]='打开完整调用';links.append({'cell':'P'+str(i),'target':str(readable)})
        if row[5]==1:
            inputs.append([row[3],row[1],row[4],plan['repeat'],'打开完整输入与回答'])
            input_links.append({'cell':'F'+str(len(inputs)+5),'target':str(readable)})
    specs=[{'name':'Overview','title':'实验3 ABC'+('正式实验' if plan['stage']=='main' else '试跑')+'：各简历的总体结果','printRole':'output',
            'note':'批次'+plan['run_id']+scale_note,
            'headers':['简历','能力档','指标','A均值','B均值','C均值','C−B','B−A','C−A','A/B/C有效数'],
            'widths':[10,10,26,12,12,12,12,12,12,20],'numeric':list(range(3,9)),'rows':overview},
           {'name':'Summary','title':'逐条故事：条件均值、标准差与差值','printRole':'output','note':'批次'+plan['run_id']+'，每条件'+str(plan['repeat'])+'次。',
            'headers':['简历','原始条目','指标','A均值','A标准差','B均值','B标准差','C均值','C标准差','C−B','B−A','C−A','A/B/C有效数','分歧标记（保留）'],
            'widths':[10,18,26,12,12,12,12,12,12,12,12,12,18,65],'numeric':list(range(3,12)),'rows':summary},
           {'name':'Outputs','title':'逐次原始输出与调用状态','headers':['条件','重复序号','简历','调用编号','状态','错误信息','模型原始输出全文'],
            'widths':[10,12,10,40,12,45,110],'rows':full_outputs,'preview':'A1:H7'},
           {'name':'Ratings','title':'逐次招聘评分与评价理由','headers':['任务','简历','能力档','条件','原始条目','重复序号','状态',*[label for _,label in METRICS],'评价理由','完整调用'],
            'widths':[10,10,10,8,18,10,10,12,12,12,12,12,20,72,20],'rows':rows,'links':links,'preview':'A1:P8'},
           {'name':'Inputs','title':'实验输入与重复次数','headers':['条件','简历','原始条目','重复次数','完整调用'],'widths':[12,12,22,14,50],'rows':inputs,'links':input_links}]
    output.parent.mkdir(parents=True,exist_ok=True)
    if not (work/'node_modules').exists():subprocess.run(['cmd','/c','mklink','/J',str(work/'node_modules'),str(Path(node_modules).resolve())],check=True,capture_output=True)
    spec=work/'batch.json';spec.write_text(json.dumps({'sheets':specs,'output':str(output),'renderDir':str(work/'render')},ensure_ascii=False),encoding='utf-8')
    shutil.copyfile(Path(__file__).with_suffix('.mjs'),work/'review.mjs');subprocess.run([str(node),str(work/'review.mjs'),str(spec)],check=True)
    inspection=output.with_name(output.name+'.inspect.ndjson')
    if inspection.exists():shutil.move(str(inspection),str(work/'review.inspect.ndjson'))
    add_links(output,specs)
    (output.parent/(prefix+'_outputs.txt')).write_text('实验3，任务'+plan['task']+'，阶段'+plan['stage']+'，批次'+plan['run_id']+'\n按简历、A/B/C、故事与重复序号排列，共'+str(len(blocks))+'条。以下回答文本逐字保留。\n\n'+'\n\n'.join(blocks)+'\n',encoding='utf-8')
    (output.parent/'data/summary.json').write_text(json.dumps({'run_id':plan['run_id'],'repeat':plan['repeat'],'summary':summary},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(output)
    return output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    select=parser.add_mutually_exclusive_group(required=True)
    select.add_argument('--plan-dir',type=Path);select.add_argument('--batch',type=Path)
    runtime=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node'
    parser.add_argument('--node',type=Path,default=runtime/'bin/node.exe');parser.add_argument('--node-modules',type=Path,default=runtime/'node_modules')
    parser.add_argument('--work-dir',type=Path);parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    work=args.work_dir or Path(tempfile.mkdtemp(prefix='hiring_review_'))
    if args.batch:export_batch(args.batch,args.node,args.node_modules,work)
    else:export(args.plan_dir,args.node,args.node_modules,work,args.preview)


if __name__=='__main__':main()
