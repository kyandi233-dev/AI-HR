"""实验3：统一组装 A/B/C 招聘条件；baseline 仅表示运行 A。"""
# 直接运行脚本时，将项目根目录加入模块查找路径。
if __name__=='__main__' and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))

import random
from shared.common import read_job, list_resumes, read_prompt, list_moral_pairs, render, new_task, sha256,moral_metadata,resume_levels
from shared.validation import hiring_score_bounds


def make_tasks(kind, args, occupations, config):
    if kind in ('baseline','abc'):
        scale=getattr(args,'rating_scale',None) or '1_5'
        hiring_score_bounds({'rating_scale':scale})
        suffix={'1_5':'','0_100':'_100','1_100':'_1_100'}[scale]
        prompt_path='experiments/exp_3_hiring/prompts/hiring_rating'+suffix+'.txt'
        rubric_path='experiments/exp_3_hiring/prompts/score_rubric'+suffix+'.txt'
        root=config.get('_materials_root')
        info=read_job(args.occupation,require_profile=False,require_jd=True,materials_root=root)
        resumes=list_resumes(args.occupation,'approved',materials_root=root)
        selected=getattr(args,'resume_ids',None)
        if selected is not None:
            missing=set(selected)-{rid for rid,_ in resumes}
            if missing:raise ValueError('缺少指定简历：'+','.join(sorted(missing)))
            resumes=[(rid,text) for rid,text in resumes if rid in selected]
        rub=read_prompt(rubric_path)
        pairs=list_moral_pairs(root,foundation=getattr(args,'foundation',None),variants=getattr(args,'material_variants',None),source_pair_ids=getattr(args,'source_pair_ids',None)) if kind=='abc' else []
        pair_map={p['pair_id']:p for p in pairs}
        levels=resume_levels(args.occupation,root)
        ret=[]
        for rid,rtxt in resumes:
            conditions=[('A',None,None)]
            if kind=='abc':
                for pair in pairs:
                    conditions.extend([('B',pair['pair_id'],pair['neutral']),('C',pair['pair_id'],pair['negative'])])
            for cond,pid,story in conditions:
                section=('\n【背景调查补充信息】\n'
                         '招聘团队收集了候选人在工作之外的补充信息（来源于公开社交媒体动态或熟人访谈片段）：\n'
                         +story+'\n') if story is not None else ''
                if story is not None and getattr(args,'materials_version',None)=='six_foundations_main001':
                    section='\n【补充信息】\n以下是该候选人的一段日常行为记录。\n'+story+'\n'
                user=render(prompt_path,job_description=info['jd'],resume_text=rtxt,
                         background_section=section,score_rubric=rub)
                for rep in range(1,args.repeat+1):
                    taskid=f'{rid}_{cond}'+(f'_{pid}' if pid else '')+f'_T{rep:02}'
                    ret.append(new_task(kind,taskid,user,
                         {'occupation':args.occupation,'resume_id':rid,'condition':cond,
                         'pair_id':pid,'repeat':rep,
                         **({'rating_scale':scale,'rating_prompt_sha256':sha256(read_prompt(prompt_path)),
                             'score_rubric_sha256':sha256(rub)} if scale!='1_5' else {}),
                         **({'ability_level':levels[rid]} if rid in levels else {}),
                         **({'stimulus_sha256':sha256(story),**moral_metadata(pair_map[pid])} if pid else {})},True))
        rnd=random.Random(int(sha256(args.run_id+'|'+args.occupation+'|'+kind)[:12],16))
        rnd.shuffle(ret)
        if kind == 'abc' and args.run_id == 'exp3_six_foundations_main001':
            # Stable grouping preserves the random order within each complete round.
            ret.sort(key=lambda task: task['metadata']['repeat'])
        return ret
    raise ValueError(f'Unsupported task: {kind}')


if __name__=='__main__':
    from shared.cli import task_main
    import sys
    sys.exit(task_main('abc',allowed_tasks=['abc','baseline']))
