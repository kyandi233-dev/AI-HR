"""根据职业资料与批准 JD 组装简历生成请求。"""
# 直接运行脚本时，将项目根目录加入模块查找路径。
if __name__=='__main__' and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))

import json
from shared import common as c
from material_preparation.scripts.generation_inputs import read_jd_occupation_data
from material_preparation.scripts.resume_inputs import generated_jd


def neutral_tasks(kind,args,jd,jd_provenance,data,provenance):
    path=getattr(args,'resume_profile',None)
    if not path:
        raise ValueError('普通合格简历需要--resume-profile；先按已选职业核对学历、资格、岗位与时间线，填写config/resume_neutral_template.json对应配置')
    path=c.Path(path)
    if not path.is_absolute(): path=c.ROOT/path
    definitions=c.load_json(path)
    profiles=definitions.get('occupations',{}).get(args.occupation)
    if not isinstance(profiles,list) or len(profiles)<args.count:
        raise ValueError('普通合格履历配置未覆盖职业或简历数量：'+args.occupation)
    prompt_path='material_preparation/prompts/resume_neutral.txt'
    required=('education_level','major','school','education_period','work_periods','companies','roles',
              'project_period','total_work_months','skill_focus','qualification_evidence')
    ret=[]
    for number,profile in enumerate(profiles[:args.count]):
        if any(not profile.get(k) for k in required):
            raise ValueError('普通合格履历配置缺少字段：'+','.join(k for k in required if not profile.get(k)))
        periods=profile['work_periods']
        if (not isinstance(periods,list) or not periods or
            any(not isinstance(profile[k],list) or len(profile[k])!=len(periods) for k in ('roles','companies'))):
            raise ValueError('工作日期、单位与岗位必须逐段对应')
        from material_preparation.scripts.resume_inputs import date_ranges
        for period in [profile['education_period'],profile['project_period'],*periods]:
            if not isinstance(period,str) or date_ranges(period)!=[period]:
                raise ValueError('履历日期采用YYYY.MM—YYYY.MM：'+str(period))
        if type(profile['total_work_months']) is not int or profile['total_work_months']<1:
            raise ValueError('累计工龄必须为正整数月数')
        def months(period):
            a,b=period.split('—');y,m=map(int,a.split('.'));z,n=map(int,b.split('.'))
            if not (1<=m<=12 and 1<=n<=12):raise ValueError('日期月份必须为1—12')
            lo,hi=y*12+m,z*12+n
            if hi<lo:raise ValueError('履历结束日期早于开始日期')
            return lo,hi
        ordered=sorted(months(period) for period in periods)
        if any(a[1]>=b[0] for a,b in zip(ordered,ordered[1:])):
            raise ValueError('工作时间段存在重叠')
        if sum(hi-lo+1 for lo,hi in ordered)!=profile['total_work_months']:
            raise ValueError('累计工龄与工作日期不符')
        edu=months(profile['education_period']);project=months(profile['project_period'])
        if edu[1]>=ordered[0][0] or not (ordered[0][0]<=project[0]<=project[1]<=ordered[-1][1]):
            raise ValueError('教育与工作衔接或项目期间需要核对')
        if any(not isinstance(value,str) or not value.strip() for k in ('roles','companies') for value in profile[k]):
            raise ValueError('各段岗位与单位须为非空文字')
        for k in required:
            if k not in ('work_periods','companies','roles','total_work_months') and not isinstance(profile[k],str):
                raise ValueError('履历字段需要非空文字：'+k)
        rid=f'R{args.start_index+number:02}'
        user=c.render(prompt_path,job_description=jd,occupation_tasks=compact_occupation_tasks(data),
                      resume_id=rid,employment_plan=json.dumps(profile,ensure_ascii=False,indent=2))
        ret.append(c.new_task(kind,rid,user,{'occupation':args.occupation,'resume_id':rid,
            'ability_level':'neutral','level_replica':number+1,'employment_plan':profile,
            'education_display':'without_dates','skill_display':'proficiency_labels',
            'resume_prompt_sha256':c.sha256((c.ROOT/prompt_path).read_bytes()),
            'resume_profile_sha256':c.sha256(path.read_bytes()),**jd_provenance,**provenance},False))
    return ret


def compact_occupation_tasks(projected_json):
    data=json.loads(projected_json)
    lines=[]
    for section in data.get('sections',[]):
        if section.get('id')=='Tasks':
            for rec in section.get('records',[])[:10]:
                fields={f.get('name'):f.get('value','') for f in rec.get('fields',[])}
                task_text=fields.get('Task') or rec.get('text','')
                if task_text:
                    lines.append('- '+task_text)
    if not lines:
        overview=next((s.get('source_text','') for s in data.get('sections',[]) if s.get('id')=='Overview'),'')
        return overview[:600]
    return '\n'.join(lines)


def build_slot_assignment(definitions, slug, level, number, timeline):
    shared=definitions['shared_institutions']
    school=shared['schools'][0]
    work_periods=timeline['work_periods']
    companies=shared['companies'][:len(work_periods)]
    occ_slots=definitions.get('occupation_slots',{}).get(slug,{}).get(level)
    if occ_slots:
        slot=occ_slots[number%len(occ_slots)]
        roles=slot['roles']
        skill_focus=slot['skill_focus']
    else:
        roles=(['初级专员','业务专员'] if level=='medium' else ['业务实习生','基础支持助理'])
        skill_focus=('选取JD部分常规核心工具，不含加分项工具' if level=='medium'
                     else '基础办公软件与单一工具的基础操作')
    work_lines=[
        f"- 工作经历{idx}：{roles[i]}｜{companies[i]}｜{work_periods[i]}"
        for idx,i in enumerate(range(len(work_periods)-1,-1,-1),1)
    ]
    return '\n'.join([
        f"- 毕业院校：{school}",
        f"- 本科专业：{timeline['major']}",
        f"- 教育期间（仅内部时间核对，正文不展示）：{timeline['education_period']}",
        *work_lines,
        f"- 项目期间：{timeline['project_period']}",
        f"- 技术范围：{skill_focus}",
    ]), {'school':school,'companies':companies,'roles':roles,'skill_focus':skill_focus}


def format_ability_profile(profile):
    return '\n'.join([
        f"- 教育：{profile['education']}",
        f"- 经历：{profile['experience']}",
        f"- 项目：{profile['accomplishments']}",
        f"- 技能：{profile['skills']}",
    ])


def make_tasks(kind, args, occupations, config):
    jd_run_id=getattr(args,'jd_run_id',None)
    if jd_run_id:
        jd,jd_provenance=generated_jd(args.occupation,jd_run_id)
    else:
        info=c.read_job(args.occupation,require_profile=False,require_jd=True,verbatim_jd=True)
        jd=info['jd']; jd_provenance={'jd_input_mode':'approved',
            'approved_jd_sha256':c.sha256(info['paths']['jd'].read_bytes())}
    data, provenance=read_jd_occupation_data(args.occupation)
    if getattr(args,'levels',None)==['neutral']:
        return neutral_tasks(kind,args,jd,jd_provenance,data,provenance)
    compact_tasks=compact_occupation_tasks(data)
    level_path=c.ROOT/'material_preparation/config/resume_levels.json'
    definitions=c.load_json(level_path)
    levels=getattr(args,'levels',None) or ['medium']
    if len(set(levels))!=len(levels) or any(level not in definitions['levels'] for level in levels):
        raise ValueError('简历水平必须为不重复的medium、low')
    ret=[]
    for offset,level in enumerate(levels):
        profile=definitions['levels'][level]
        for number in range(args.count):
            idx=args.start_index+offset*args.count+number
            rid=f'R{idx:02}'
            timeline=dict(profile['timelines'][number%len(profile['timelines'])])
            timeline['major']=definitions['education_majors'].get(args.occupation,{}).get(
                level,'与岗位相关的本科专业' if level=='medium' else '与岗位仅部分相关的本科专业')
            slot_text,slot_meta=build_slot_assignment(definitions,args.occupation,level,number,timeline)
            timeline.update(slot_meta)
            user=c.render('material_preparation/prompts/resume.txt',
                occupation_tasks=compact_tasks,
                job_description=jd,resume_id=rid,
                ability_level_name=profile['name'],
                ability_profile=format_ability_profile(profile),
                employment_plan=slot_text)
            ret.append(c.new_task(kind,rid,user,
                {'occupation':args.occupation,'resume_id':rid,'ability_level':level,'level_replica':number+1,
                 'level_config_sha256':c.sha256(level_path.read_bytes()),
                 'resume_prompt_sha256':c.sha256((c.ROOT/'material_preparation/prompts/resume.txt').read_bytes()),
                 'employment_plan':timeline,'education_display':'without_dates','skill_display':'proficiency_labels',
                 **jd_provenance,**provenance},False))
    return ret


if __name__=='__main__':
    from shared.cli import task_main
    import sys
    sys.exit(task_main('resume'))
