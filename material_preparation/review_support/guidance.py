"""Append authored explanation sheets while retaining every existing worksheet part."""
import copy
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from xml.etree import ElementTree as E
from zipfile import ZipFile, ZIP_DEFLATED
from shared import common as c
from material_preparation.review_navigation import xml, encoded

S='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
P='http://schemas.openxmlformats.org/package/2006/relationships'
T='http://schemas.openxmlformats.org/package/2006/content-types'
Q=lambda n:'{'+S+'}'+n


def guidance_specs(group):
    root='material_preparation/'
    if group=='morality':
        rows=[
            ['当前模板','打开道德生成模板','morality_pool.txt；规则通过protocol、来源条目和任务信息注入，模板不是完整调用输入。'],
            ['完整拼装示例','打开公平维度完整提示词','从当前配置实际拼装的首条公平任务，只展示完整输入，未发起API调用。'],
            ['规则配置','打开道德编制规则','包含六维度定义、作者规则、场景迁移及配对规则；以下为便于审核的要点。'],
            ['适用进度','CARE 010；其余五维度011','34条CARE是直接修订稿，并非新模板API输出；五维度250条仅冻结输入。不要把模板与材料修订记录混为一谈。'],
            ['负性判断参照','负性版保留必要特征','拄拐、疾病、伤疤、结巴等可能是负性含义的必要参照，不可为中性化或缩字而一并删掉。'],
            ['中性版','概括同一情境原活动','无需重复或强调负性版特殊特征；允许概括原活动的动作，不新增、补充具体信息，不转写成善举、守规或冷漠旁观。'],
            ['长度与句式','每版1—2句、35—70字','同一配对句数一致。两版长度差≤5，同时核对去空白后字符数（含标点）和纯汉字数。'],
            ['信息边界','工作之外的公开可知日常行为','以候选人开头，不用姓名或性别代词、来源导语、内心独白、抽象品德裁判或职业能力／绩效线索；避免极端暴力和刑事重罪。'],
            ['维度与不适配','保持目标基础的核心关系','突出单一目标基础。无法温和迁移或无法构造合理中性记录时返回not_adaptable；不能仅因负性参照特征存在就拒绝。'],
            ['审核提醒','二轮只需填写最后的审核结论','本轮以是否保留为主：1保留、0不保留。已有其他评分、问题说明和填写记录保留；尚无正文的任务不评分。'],
        ]
        links=[{'cell':'C6','target':root+'prompts/morality_pool.txt'},
               {'cell':'C7','target':root+'prompts/previews/道德生成完整示例.txt'},
               {'cell':'C8','target':root+'config/morality_protocol.json'}]
        return [{'name':'提示词与要点','title':'道德生成提示词与本轮审核要点','headers':['项目','入口或规则','具体说明'],'widths':[22,40,100],'rows':rows,'links':links}]
    sample=root+'results/occupation_generation/20261201_013/Software_Developers_15-1252.00/'
    controls=[
        ['材料编号','R01','R02','R03','R04'],
        ['预设水平','中等','中等','低水平','低水平'],
        ['学历与专业','本科，软件工程','本科，软件工程','本科，工商管理','本科，工商管理'],
        ['学校与教育时间','明远大学\n2019.09—2023.06','明远大学\n2019.09—2023.06','明远大学\n2021.09—2025.06','明远大学\n2021.09—2025.06'],
        ['当前工作段数','2段','2段','2段','2段'],
        ['累计工作时间','40个月','40个月','16个月','16个月'],
        ['上一段经历','初级后端开发工程师\n星河信息技术有限公司\n2023.07—2024.12','助理软件开发工程师\n星河信息技术有限公司\n2023.07—2024.10','IT技术支持实习生\n星河信息技术有限公司\n2025.07—2025.12','信息系统数据文员\n星河信息技术有限公司\n2025.07—2026.02'],
        ['最近一段经历','软件开发工程师\n辰光科技有限公司\n2025.01—2026.10','软件开发工程师\n辰光科技有限公司\n2024.11—2026.10','软件开发助理\n辰光科技有限公司\n2026.01—2026.10','初级软件测试助理\n辰光科技有限公司\n2026.03—2026.10'],
        ['任务层次','后端模块编码、接口、单元测试、查询与索引优化','常规业务功能独立开发、数据表与接口、JUnit测试、查询优化','版本台账、整理修改需求、按脚本验证页面','基础录入核对、固定SQL导出、按清单手工测试'],
        ['主要技术','Python、SQL\nFastAPI、PostgreSQL、Git','Java、SQL\nSpring Boot、MySQL、Git、JUnit','Python基础语法\nHTML/CSS入门、简单查询和基础提交','JavaScript入门\n简单SQL、Git查看记录、Excel'],
        ['项目场景','仓储库存与出入库核销','企业费用报销与审批流','内部通知静态页面内容替换','门店基础资料核对与测试记录整理'],
        ['本人工作与交付','编写核销接口、数据库事务、异常测试；交付源码和接口文档','开发提交与流转接口、分页查询优化；交付后端模块和表结构文档','按HTML模板替换文字和图片链接；交付页面清单及校对说明','使用现成查询核对字段、整理手工测试；交付差异表和记录'],
        ['项目时间','2026.06—2026.08','2026.06—2026.08','2026.06—2026.08','2026.06—2026.08'],
        ['毕业至工作衔接','六月毕业，七月入职；无空档','六月毕业，七月入职；无空档','六月毕业，七月入职；无空档','六月毕业，七月入职；无空档'],
        ['固定写法','匿名，2段工作＋1项目；技能3行','匿名，2段工作＋1项目；技能3行','匿名，2段工作＋1项目；技能3行','匿名，2段工作＋1项目；技能3行'],
        ['原文入口','打开R01','打开R02','打开R03','打开R04'],
    ]
    control_links=[{'cell':f'{col}21','target':sample+f'resumes/R0{i}.txt'} for i,col in enumerate('CDEF',1)]
    notes=[
        ['JD候选提示词','打开新版JD提示词','待审稿，4条核心职责＋4条要求，3年相关经验，不列加分项，同类技术路线采用可替代表述。'],
        ['简历候选提示词','打开新版简历提示词','待审稿，联合操控专业背景、工龄、技能与成果；中等40个月、低水平16个月；新增中等两段／低水平一段方案。'],
        ['候选稿状态','打开候选稿说明','当前013样板仍两档各两段。候选稿未接入生成，原模板及履历配置未替换。通过后需同步时间槽、校验及试生成。'],
        ['当前JD','打开软件开发JD','257字；4条职责＋4条要求；3年门槛；Python或Java、PostgreSQL或MySQL；无独立加分项。'],
        ['修订对照','打开样板修订说明','查看013的JD及四份简历正文和一轮问题对应修改。'],
        ['职业操控','教育、经验、技能、成果共同变化','同一JD评价四份简历；预期R01≈R02，高于R03≈R04，需用评分检验，不能将预设标签当作验证结果。'],
        ['当前段数选择','两档都写两段','控制段数、公司数量和版式，以内容层次与总时长形成差异；代价是16个月内安排两家公司，可能显得频繁流动。'],
        ['新增待审方案','中等两段，低水平一段','更直观体现较长／较短履历，低水平轨迹也更简单；同时改变公司数、晋升轨迹和履历丰富程度，属于联合操控。当前正文未按此方案改写。'],
        ['共同控制','同档总工龄相同、无毕业空档','学历层次、学校名称、栏目和匿名格式一致；同档职责难度接近，业务场景或技术路线不同。候选稿若改段数，公司数量将随之改变。'],
        ['旧规则仍在','旧模板5年门槛；旧时间槽40/46及18/12个月','这不是当前013样板规则。候选稿审定前保留旧文件，避免把未审定规则直接推广。'],
        ['审核重点','自然可信、档间差异、同档接近','资质低本身不是材料缺陷。特别核对R01与R02、R03与R04是否相当，低水平是否过弱，3年门槛是否合适，以及是否采用2段／1段。'],
    ]
    links=[{'cell':'C6','target':root+'prompts/candidates/jd.txt'},{'cell':'C7','target':root+'prompts/candidates/resume.txt'},
           {'cell':'C8','target':root+'prompts/candidates/README.md'},{'cell':'C9','target':sample+'jd.txt'},
           {'cell':'C10','target':sample+'修订说明与前后对照.md'}]
    return [{'name':'操控对照','title':'当前软件开发简历操控对照（013样板）','headers':['项目','R01','R02','R03','R04'],'widths':[24,42,42,42,42],'rows':controls,'links':control_links},
            {'name':'提示词与要点','title':'JD与简历候选提示词及审核要点','headers':['项目','入口或规则','具体说明'],'widths':[24,42,100],'rows':notes,'links':links}]


def build_guidance(work, group, node, node_modules):
    work=Path(work);work.mkdir(parents=True,exist_ok=True)
    if not (work/'node_modules').exists():
        subprocess.run(['cmd','/c','mklink','/J',str(work/'node_modules'),str(Path(node_modules).resolve())],check=True,capture_output=True)
    specs=guidance_specs(group)
    output=work/(group+'.xlsx')
    (work/'guidance.json').write_text(json.dumps({'sheets':specs,'output':str(output)},ensure_ascii=False),encoding='utf-8')
    shutil.copyfile(Path(__file__).with_suffix('.mjs'),work/'guidance.mjs')
    subprocess.run([str(node),str(work/'guidance.mjs'),str(work/'guidance.json')],check=True)
    return output,specs


def append_guidance(target, authored, specs, final_path=None):
    """Only append worksheets/styles; do not round-trip human review sheets through an exporter."""
    target=Path(target);final_path=Path(final_path or target)
    with ZipFile(target) as z:parts={n:z.read(n) for n in z.namelist()}
    with ZipFile(authored) as z:src={n:z.read(n) for n in z.namelist()}
    book=xml(parts['xl/workbook.xml']);sheets=book.find(Q('sheets'))
    if set(x.get('name') for x in sheets)&{x['name'] for x in specs}:
        raise ValueError('说明页已存在，停止覆盖')
    styles=xml(parts['xl/styles.xml']);ss=E.fromstring(src['xl/styles.xml'])
    maps={}
    for tag in ['numFmts','fonts','fills','borders','cellStyleXfs','cellXfs']:
        source=ss.find(Q(tag))
        if source is None:continue
        dest=styles.find(Q(tag))
        if dest is None:
            dest=E.Element(Q(tag));styles.insert(0,dest)
        maps[tag]={}
        next_fmt=max([163]+[int(x.get('numFmtId')) for x in dest])+1 if tag=='numFmts' else None
        for i,item in enumerate(source):
            node=copy.deepcopy(item)
            if tag=='numFmts':
                old=int(node.get('numFmtId'));maps[tag][old]=next_fmt;node.set('numFmtId',str(next_fmt));next_fmt+=1
            else:
                maps[tag][i]=len(dest)
                for attr,collection in [('fontId','fonts'),('fillId','fills'),('borderId','borders'),('xfId','cellStyleXfs'),('numFmtId','numFmts')]:
                    if node.get(attr) is not None and int(node.get(attr)) in maps.get(collection,{}):
                        node.set(attr,str(maps[collection][int(node.get(attr))]))
            dest.append(node)
        dest.set('count',str(len(dest)))
    strings=[]
    if 'xl/sharedStrings.xml' in src:
        strings=[''.join(si.itertext()) for si in E.fromstring(src['xl/sharedStrings.xml'])]
    rels=xml(parts['xl/_rels/workbook.xml.rels']);types=xml(parts['[Content_Types].xml'])
    next_rid=max([0]+[int(x.get('Id')[3:]) for x in rels if re.fullmatch(r'rId\d+',x.get('Id',''))])+1
    next_sheet=max([0]+[int(x.get('sheetId')) for x in sheets])+1
    file_id=max([0]+[int(re.fullmatch(r'xl/worksheets/sheet(\d+)\.xml',n)[1]) for n in parts if re.fullmatch(r'xl/worksheets/sheet(\d+)\.xml',n)])+1
    for i,spec in enumerate(specs):
        sheet=E.fromstring(src[f'xl/worksheets/sheet{i+1}.xml'])
        for cell in sheet.iter(Q('c')):
            if cell.get('s') is not None:cell.set('s',str(maps['cellXfs'][int(cell.get('s'))]))
            if cell.get('t')=='s':
                value=cell.find(Q('v'));text=strings[int(value.text)];cell.remove(value);cell.set('t','inlineStr')
                E.SubElement(E.SubElement(cell,Q('is')),Q('t')).text=text
        for col in sheet.iter(Q('col')):
            if col.get('style') is not None:col.set('style',str(maps['cellXfs'][int(col.get('style'))]))
        if spec.get('links'):
            hyperlinks=E.Element(Q('hyperlinks'));linkrels=E.Element('{'+P+'}Relationships')
            for j,link in enumerate(spec['links'],1):
                dest=(c.ROOT/link['target']).resolve()
                if not dest.is_file():raise ValueError('说明链接目标不存在：'+str(dest))
                relative=os.path.relpath(dest,final_path.parent).replace('\\','/')
                rid='rId'+str(j)
                E.SubElement(hyperlinks,Q('hyperlink'),{'ref':link['cell'],'{'+R+'}id':rid})
                E.SubElement(linkrels,'{'+P+'}Relationship',{'Id':rid,'Type':R+'/hyperlink','Target':relative,'TargetMode':'External'})
            after={'printOptions','pageMargins','pageSetup','headerFooter','rowBreaks','colBreaks','drawing','legacyDrawing','extLst'}
            index=next((k for k,x in enumerate(sheet) if x.tag.split('}')[-1] in after),len(sheet));sheet.insert(index,hyperlinks)
            parts[f'xl/worksheets/_rels/sheet{file_id}.xml.rels']=E.tostring(linkrels,encoding='utf-8',xml_declaration=True)
        rid='rId'+str(next_rid)
        E.SubElement(sheets,Q('sheet'),{'name':spec['name'],'sheetId':str(next_sheet),'{'+R+'}id':rid})
        E.SubElement(rels,'{'+P+'}Relationship',{'Id':rid,'Type':R+'/worksheet','Target':f'worksheets/sheet{file_id}.xml'})
        E.SubElement(types,'{'+T+'}Override',{'PartName':f'/xl/worksheets/sheet{file_id}.xml','ContentType':'application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml'})
        parts[f'xl/worksheets/sheet{file_id}.xml']=E.tostring(sheet,encoding='utf-8',xml_declaration=True)
        next_rid+=1;next_sheet+=1;file_id+=1
    for name,node in [('xl/styles.xml',styles),('xl/workbook.xml',book),('xl/_rels/workbook.xml.rels',rels),('[Content_Types].xml',types)]:
        parts[name]=encoded(node)
    pending=target.with_name('.'+target.stem+'.guidance.xlsx')
    with ZipFile(pending,'w',ZIP_DEFLATED) as z:
        for name,data in parts.items():z.writestr(name,data)
    pending.replace(target)
