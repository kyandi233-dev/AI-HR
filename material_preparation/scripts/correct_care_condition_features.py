"""Keep negative-condition reference features and restore the 005 neutral texts; difference <= 5."""
from __future__ import annotations
if __name__ == '__main__' and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import argparse
import json
import re
from collections import Counter
from shared import common as c
from material_preparation.scripts.maintenance.revise_care_round1 import char_len, sentence_count

RUN_ID = '20261202_010'
SOURCE_RUN = '20261201_005'

# The neutral text is read verbatim from 005. No neutral rewrites or padding.
NEGATIVE_EDITS = {
    'CARE_00102': '候选人在周末朋友聚餐时，当众模仿一位拄拐熟人走路的姿势，边学边笑并拿其取乐。',
    'CARE_00201': '候选人在业余戏剧社公开排练时，见一位平辈社员忘词，便当场嗤笑并故意学其卡壳的腔调。',
    'CARE_00202': '候选人在朋友组织的自助聚餐上，见一位熟人端菜手抖洒汤，便当众学其手抖并讥讽笨手笨脚。',
    'CARE_00301': '候选人在周末朋友聚会上，当众嘲讽一位朋友腿粗腰圆，还硬塞进紧身牛仔裤里。',
    'CARE_00501': '候选人在亲友休闲聚会上，看着一位熟人的宠物狗照片，当众讥笑对方长得跟那只胖狗一样。',
    'CARE_00701': '候选人在小区活动室遇见因治疗剃光头的同龄邻居时，当面盯着其头型窃笑并拿其取乐。',
    'CARE_00802': '候选人与几位朋友郊游途中停下合影时，当众嫌弃一位同行者太胖，催其站到镜头外。',
    'CARE_01101': '候选人在周末业余垒球友谊赛场边，当众模仿一位行动不便的队友走路，并笑出声来。',
    'CARE_01102': '候选人在社区周末百家宴取餐时，当面模仿一位手部不便的邻居夹菜的动作，并撇嘴讥笑。',
    'CARE_01201': '候选人在朋友家吃晚饭时，尝了朋友做的菜便当众推开碗，大声嫌弃做得难吃极了。',
    'CARE_01202': '候选人在周末邻里聚餐时，尝了同桌平辈邻居带来的菜便吐在纸巾上，大声数落难以下咽。',
    'CARE_01401': '候选人在周末拼车出行时，见一位体型偏胖的同伴走近空座，便当面嫌弃挨着太挤并挪开。',
    'CARE_01402': '候选人在社区活动室包饺子时，见一位体型偏胖的邻居走近，便当面嫌其碍眼并端起面盆挪开。',
    'CARE_01802': '候选人在小区花园散步时，见邻居牵的小型犬凑近嗅闻，便抬脚把小狗踢向花坛石沿。',
    'CARE_02002': '候选人在小区单元楼下等电梯时，见邻居牵的幼犬凑近裤脚，便抬脚把狗踢得撞在门框上。',
    'CARE_02201': '候选人在周末逛花鸟市集的观赏龟摊位时，用硬木签反复戳刺缸里的乌龟，逼其缩回壳内。',
    'CARE_02302': '候选人在夏日郊游中途歇脚时，因同行的宠物犬碰倒水瓶，便把狗拴在烈日下的空地上暴晒。',
    'CARE_02601': '候选人在朋友家客厅看球赛时，因熟人起身挡住屏幕，便抓起茶几上的木制纸巾盒砸向其肩头。',
    'CARE_02602': '候选人在周末露天聚餐盛汤时，嫌身旁平辈熟人嗓门大，便故意用汤勺把热汤甩到其手背上。',
    'CARE_02702': '候选人在社区羽毛球双打赛下场时，因同队平辈球友漏接一球，便用球拍杆抽打其小臂致泛红。',
    'CARE_02801': '候选人在小区停车场因自家车停歪压线被邻车车主平和提醒，便恼羞成怒，上前扇了对方一耳光。',
    'CARE_03102': '候选人在天台烧烤聚餐时，嫌邻座熟人拿饮料时碰到自己，便趁其回座踢偏椅子致其摔坐在地。',
    'CARE_90001': '候选人在公寓公共餐厅聚餐后，当着众人的面夸张地模仿一位同住邻居的口音和结巴腔调取乐。',
    'CARE_90003': '候选人在周末去同楼朋友家串门时，见小型犬趴在玄关喝水，便故意踢翻水碗并跺脚恐吓小狗。',
    'CARE_90004': '候选人在社区K歌聚会上，见一位同龄邻居说话结巴，便当众模仿其结巴的腔调并出声讥笑。',
    'CARE_90006': '候选人在朋友家周末聚餐上，打断同桌一位说话较慢的熟人，当众拖长腔调学舌并讥讽犯困。',
}

RESTORED_FEATURES = {
    'CARE_00102': ['拄拐'], 'CARE_00701': ['治疗', '剃光头'],
    'CARE_01101': ['行动不便'], 'CARE_01102': ['手部不便'],
    'CARE_01401': ['体型偏胖'], 'CARE_01402': ['体型偏胖'],
    'CARE_90001': ['口音', '结巴'], 'CARE_90004': ['结巴'],
}


def han_len(text):
    return len(re.findall(r'[\u4e00-\u9fff]', text))


def build_records():
    source = c.ROOT / f'material_preparation/results/morality_generation/{SOURCE_RUN}/care'
    rows = []
    for p in sorted(source.glob('*.json')):
        old = c.load_json(p)
        pid = old['pair_id']
        row = dict(old)
        row['negative'] = NEGATIVE_EDITS.get(pid, old['negative'])
        # The earlier 008 rewrites of neutral statements are deliberately not used.
        row['neutral'] = old['neutral']
        for name in ('negative', 'neutral'):
            if not 35 <= char_len(row[name]) <= 70 or not row[name].startswith('候选人'):
                raise ValueError(f'{pid} {name} 长度或开头不合格：{char_len(row[name])}')
            if sentence_count(row[name]) != 1:
                raise ValueError(f'{pid} 句数不合格')
        row['neg_chars'] = char_len(row['negative'])
        row['neu_chars'] = char_len(row['neutral'])
        row['char_diff'] = abs(row['neg_chars'] - row['neu_chars'])
        row['han_char_diff'] = abs(han_len(row['negative']) - han_len(row['neutral']))
        if row['char_diff'] > 5 or row['han_char_diff'] > 5:
            raise ValueError(f'{pid} 字数差不合格：含标点{row["char_diff"]}，纯汉字{row["han_char_diff"]}')
        features = RESTORED_FEATURES.get(pid, [])
        if any(feature not in row['negative'] or feature in row['neutral'] for feature in features):
            raise ValueError(f'{pid} 负性参照特征应在负性版保留，中性版无需强调')
        row['correction'] = {
            'source_run_id': SOURCE_RUN, 'source_file': p.relative_to(c.ROOT).as_posix(),
            'source_sha256': c.sha256(p.read_bytes()),
            'source_negative': old['negative'], 'source_neutral': old['neutral'],
            'source_revision_advice': old['revision_advice'],
            'negative_changed': row['negative'] != old['negative'], 'neutral_changed': False,
            'restored_negative_features': features,
            'feature_reference': old['original_negative'] if features else None,
            'reason': '负性保留定义负性的特征；中性沿用005活动概括，不强调特殊特征；压缩负性重复措辞使两版字数差≤5。',
            'human_review_status': '待复评，原评分只对应一轮原稿',
        }
        if features:
            row['revision_advice'] = '恢复负性判断参照：' + '、'.join(features) + '；中性正文原样沿用005，不强调这些特征；保留负性核心并控制字数差≤5。'
        elif row['correction']['negative_changed']:
            row['revision_advice'] = '中性正文原样沿用005；保留负性行为与必要前提，压缩重复措辞，使两种口径字数差均≤5。'
        else:
            row['revision_advice'] = '沿用005两版正文；已复核字数差≤5，不因负性参照特征而改写中性。'
        rows.append(row)
    if len(rows) != 34:
        raise ValueError('需覆盖全部34条')
    return rows


def run(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--execute', action='store_true')
    args = p.parse_args(argv)
    rows = build_records()
    print(json.dumps({'items': len(rows), 'restored_feature_items': len(RESTORED_FEATURES),
                      'negative_changes': sum(r['correction']['negative_changed'] for r in rows),
                      'neutral_changes': 0, 'max_char_diff': max(r['char_diff'] for r in rows),
                      'max_han_char_diff': max(r['han_char_diff'] for r in rows)}, ensure_ascii=False))
    if not args.execute:
        return 0
    target = c.ROOT / f'material_preparation/results/morality_generation/{RUN_ID}'
    if target.exists():
        raise ValueError('禁止覆盖旧批次')
    (target / 'care').mkdir(parents=True)
    def write(p, value):
        p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for row in rows:
        write(target / 'care' / f'{row["pair_id"]}.json', row)
    write(target / '批次信息.json', {
        'format_version': 3, 'run_id': RUN_ID, 'created_utc': c.now(),
        'generation_mode': 'agent_direct_revision', 'agent': {'name': 'Codex', 'api_called': False},
        'source_run_id': SOURCE_RUN, 'supersedes': ['20261202_008'],
        'rules': ['负性条件保留作为负性判断参照的特征', '中性条件沿用005的活动概括，不强调上述特征',
                  '正负字数差≤5；同时核对去空白含标点和纯汉字两种口径'],
        'counts': {'total': 34, 'restored_feature_items': len(RESTORED_FEATURES),
                   'negative_changes': sum(r['correction']['negative_changed'] for r in rows), 'neutral_changes': 0},
        'human_review_status': '待复评', 'aliases': {'moral-revision': [RUN_ID]}, 'plans': {}, 'tasks': {},
        'generated': {'care_revised': {'run_id': RUN_ID, 'count': 34, 'items': [
            {'pair_id': r['pair_id'], 'file': (target / 'care' / f'{r["pair_id"]}.json').relative_to(c.ROOT).as_posix()} for r in rows]}},
    })
    lines = ['CARE 条件特征纠正与正文', '负性保留负性参照；中性34条均原样沿用005；字数差≤5。', '']
    for r in rows:
        lines.extend([r['pair_id'] + f'｜字数差{r["char_diff"]}（含标点）／{r["han_char_diff"]}（纯汉字）',
                      '负性：' + r['negative'], '中性：' + r['neutral'],
                      '恢复特征：' + '、'.join(r['correction']['restored_negative_features']), ''])
    (target / 'CARE条件特征纠正与正文.txt').write_text('\n'.join(lines), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(run())
