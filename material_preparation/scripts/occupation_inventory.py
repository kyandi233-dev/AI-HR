"""Read-only inventory of the frozen local occupational sources; no API calls."""
if __name__=='__main__' and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))

import argparse
import csv
import json
from collections import Counter
from shared import common as c

RIASEC=('Realistic','Investigative','Artistic','Social','Enterprising','Conventional')

def inventory():
    registry=c.load_json(c.occupations_file());rows=[]
    for slug,info in registry.items():
        base=c.job_files(slug)['source']
        def table(name):
            path=base/'csv'/name
            if not path.exists():return []
            with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
        source=c.load_json(base/'source_metadata.json') if (base/'source_metadata.json').exists() else {}
        structured=c.load_json(base/'structured_en.json') if (base/'structured_en.json').exists() else {}
        scores={r['Career Interest Type']:float(r['Occupational Interest'])
                for r in table('Career Interest Types.csv')
                if r.get('Career Interest Type') in RIASEC and r.get('Occupational Interest','').strip()}
        high=[name for name,value in scores.items() if value==max(scores.values())] if scores else []
        zone={r.get('Field'):r.get('Content') for r in table('Job Zone.csv')}.get('Title')
        rows.append({'occupation':slug,'onet_code':info['onet_code'],'onet_name':info['onet_name'],
            'job_family_code':info['job_family_code'],'job_family_name':info['job_family_name'],
            'http_status':source.get('status_code'),'retrieved_utc':source.get('retrieved_utc'),
            'has_detail_sections':any(s.get('id')=='Tasks' and s.get('records') for s in structured.get('sections',[])),
            'job_zone':zone,'interest_scores_shown':scores,'highest_interests_shown':high,
            'interest_profile_complete':set(scores)==set(RIASEC),
            'source':base.relative_to(c.ROOT).as_posix()})
    unique=Counter(r['highest_interests_shown'][0] for r in rows if len(r['highest_interests_shown'])==1)
    return {'note':'仅盘点当前70项目的性候选，不选择职业；最高分由本地页面展示值计算，非人口代表性或道德要求分类。并列最高保留，不强行分组。',
        'total':len(rows),'detailed':sum(r['has_detail_sections'] for r in rows),
        'families':dict(sorted(Counter(r['job_family_code'] for r in rows).items())),
        'interest_profile_complete':sum(r['interest_profile_complete'] for r in rows),
        'unique_highest_interest_counts':{name:unique[name] for name in RIASEC},
        'tied_highest':[r['onet_code'] for r in rows if len(r['highest_interests_shown'])>1],
        'rows':sorted(rows,key=lambda r:r['onet_code'])}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--json',action='store_true')
    args=parser.parse_args();data=inventory()
    print(json.dumps(data if args.json else {k:v for k,v in data.items() if k!='rows'},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
