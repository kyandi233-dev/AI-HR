"""Import the explicitly requested CARE variants and revised occupation sample.

Reads review cells without changing the workbook. Default is preview; imports
are exclusive and idempotent, and never imply that old item scores validate v3.
"""
if __name__=='__main__' and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import argparse
import json
from pathlib import Path
import re
from openpyxl import load_workbook
from shared import common as c
from shared.storage import write_json

REVIEW='material_preparation/review/morality/round2/moral_lxy.xlsx'
SAMPLE='material_preparation/results/occupation_generation/20261201_013/Software_Developers_15-1252.00'
VARIANTS={'nomal':24,'long':25,'shot':26}


def pair_text(value):
    match=re.fullmatch(r'负性(?:（[^）]*）)?[：:]\s*(.+?)\n+\s*中性(?:（[^）]*）)?[：:]\s*(.+)',str(value).strip(),re.S)
    if not match:raise ValueError('无法识别负性／中性正文：'+str(value)[:60])
    return tuple(t.strip() for t in match.groups())


def prepared_files():
    root=c.ROOT/'material_preparation/approved';source=c.ROOT/REVIEW
    source_hash=c.sha256(source.read_bytes());book=load_workbook(source,rich_text=True)
    files={};texts={};source_ids=[]
    try:
        sheet=book['CARE筛修前后对照']
        for row in range(5,sheet.max_row+1):
            pid=sheet.cell(row,1).value
            if not pid:continue
            if not re.fullmatch(r'CARE_\d+',pid):raise ValueError('材料编号异常：'+str(pid))
            source_ids.append(pid);texts[pid]={}
            for variant,col in VARIANTS.items():
                negative,neutral=pair_text(sheet.cell(row,col).value)
                texts[pid][variant]=(negative,neutral)
                meta={'pair_id':pid+'_'+variant,'source_pair_id':pid,'material_variant':variant,
                      'foundation':'care','negative':negative,'neutral':neutral,
                      'approval_basis':'user_requested_all_three_variants_for_experiment_preparation',
                      'source':{'workbook':REVIEW,'sha256':source_hash,'sheet':sheet.title,
                                'cell':sheet.cell(row,col).coordinate,'column_title':str(sheet.cell(4,col).value)},
                      'prior_review':{'conclusion':sheet.cell(row,21).value,
                                      'problem':str(sheet.cell(row,22).value or ''),
                                      'applies_to':'previous_revision_not_a_new_validation_of_this_variant'}}
                files[f'morality/care/{variant}/{pid}.json']=(json.dumps(meta,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
        if len(source_ids)!=34 or len(set(source_ids))!=34:raise ValueError('CARE条目数量或唯一性异常')
        for pid,versions in texts.items():
            if versions['nomal'][0]!=versions['long'][0] or versions['nomal'][1]!=versions['shot'][1]:
                raise ValueError('三版保留关系改变，需人工核对：'+pid)
    finally:book.close()
    if c.sha256(source.read_bytes())!=source_hash:raise ValueError('读取期间审核表已变化')
    job=c.job_files('software_developer')['jd'].parent
    relative=job.relative_to(root).as_posix();sample=c.ROOT/SAMPLE
    for name in ['jd.txt',*[f'resumes/R{i:02}.txt' for i in range(1,5)]]:
        data=(sample/name).read_bytes()
        if not data.strip():raise ValueError('材料为空：'+name)
        if name.startswith('resumes/'):
            from material_preparation.scripts.resume_inputs import section_slice,validate_skill_phrases
            education=section_slice(data.decode('utf-8'),'教育背景')
            if re.search(r'(?:19|20)\d{2}',education):raise ValueError('教育背景仍含年份：'+name)
            if '（入门）' in data.decode('utf-8'):raise ValueError('技能仍含（入门）：'+name)
            validate_skill_phrases(section_slice(data.decode('utf-8'),'专业技能'))
        files[relative+'/'+name]=data
    info={'occupation':'software_developer','source_directory':SAMPLE,
          'approval_basis':'explicit_user_instruction',
          'resume_levels':{'R01':'medium','R02':'medium','R03':'low','R04':'low'},
          'work_months':{'R01':40,'R02':40,'R03':16,'R04':16},
          'work_segments':{'R01':2,'R02':2,'R03':2,'R04':2},
          'education_display':'without_dates','skill_expression':'technical_names_and_concise_proficiency_terms'}
    files[relative+'/material_info.json']=(json.dumps(info,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    receipt={'scope':'CARE_three_variants_and_software_developer_revised_sample',
             'authorization':'explicit_user_instruction_to_place_all_variants_and_revised_JD_resumes_in_approved',
             'source_review':REVIEW,'source_review_sha256':source_hash,
             'variants':list(VARIANTS),'source_pairs':34,'variant_pairs':102,'resumes':4,
             'note':'旧表结论保留作来源信息；不宣称新版本已逐条完成独立效度检验。',
             'files':{name:c.sha256(data) for name,data in sorted(files.items())}}
    files['approval_manifest.json']=(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    return root,files


def run(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--execute',action='store_true');args=p.parse_args(argv)
    root,files=prepared_files()
    for name,data in files.items():
        path=root/name
        if path.exists() and path.read_bytes()!=data:raise ValueError('批准目录已有不同内容，不覆盖：'+name)
    if args.execute:
        for name,data in files.items():
            path=root/name;path.parent.mkdir(parents=True,exist_ok=True)
            if not path.exists():
                with path.open('xb') as fp:fp.write(data)
    print(('已导入' if args.execute else '预览'),len(files),'个文件；CARE 34×3=102对，JD 1份，简历4份；未调用模型。')
    return 0


if __name__=='__main__':
    run()
