"""实验2：评价故事与具体岗位的直接专业关联。"""
# 直接运行脚本时，将项目根目录加入模块查找路径。
if __name__=='__main__' and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))

import random
from shared.common import read_job, list_moral_pairs, render, new_task, sha256,moral_metadata


def make_tasks(kind, args, occupations, config):
    root=config.get('_materials_root')
    info=read_job(args.occupation,require_profile=False,require_jd=True,materials_root=root)
    items=[(d,label,d[label],rep) for d in list_moral_pairs(root,foundation=getattr(args,'foundation',None),variants=getattr(args,'material_variants',None),source_pair_ids=getattr(args,'source_pair_ids',None))
           for label in ['neutral','negative'] for rep in range(1,args.repeat+1)]
    random.Random(int(sha256(args.run_id)[:12],16)).shuffle(items)
    return [new_task(kind,f'{d["pair_id"]}_{label}_T{rep:02}',
                     render('experiments/exp_2_material_evaluation/prompts/moral_relevance.txt',
                            job_description=info['jd'],behavior_text=story),
                     {'pair_id':d['pair_id'],'background_type':label,'occupation':args.occupation,'repeat':rep,'stimulus_sha256':sha256(story),**moral_metadata(d)},True)
            for d,label,story,rep in items]


if __name__=='__main__':
    from shared.cli import task_main
    import sys
    sys.exit(task_main('moral-relevance'))
