"""Review the frozen CARE revision without overwriting its texts or human ratings."""
from __future__ import annotations

if __name__ == '__main__' and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import argparse
import json
from collections import Counter
from pathlib import Path

from shared import common as c
from material_preparation.scripts.maintenance.revise_care_round1 import char_len, sentence_count


SOURCE_RUN = '20261201_005'
RUN_ID = '20261202_008'

# Only texts with a concrete mismatch, added detail, or unnecessary appraisal change.
# The retained items also receive an explicit content review in the output.
CHANGES = {
    'CARE_00301': {
        'neutral': '候选人在周末朋友聚会上，与在场的几位朋友围坐在一起，参加聚会并进行日常交谈。',
        'reason': '删去负面版没有交代的“客厅”，保留聚会和交谈这一活动概括。',
    },
    'CARE_00601': {
        'neutral': '候选人在周末朋友聚餐时，与同桌几位朋友围坐在餐桌旁一起用餐，并进行日常交谈。',
        'reason': '保留用餐、交谈动作，删去对气氛额外作评价的“轻松”。',
    },
    'CARE_00701': {
        'neutral': '候选人在小区活动室遇见一位同龄邻居时，与对方一同留在活动室内，进行日常交谈。',
        'reason': '以原有“遇见邻居”概括当面交谈，不额外指定正在休息。',
    },
    'CARE_01002': {
        'neutral': '候选人在社区球馆休息时，与在场几位熟人一同留在球馆里休息，并进行日常交谈。',
        'reason': '删去未交代的长椅及“轻松”评价，保留球馆休息。',
    },
    'CARE_01101': {
        'neutral': '候选人在周末业余垒球友谊赛场边，与在场的几位同队成员一起观看正在进行的比赛。',
        'reason': '保留赛场观赛动作，不新设“休息区”及坐下的具体安排；同队关系保留，忠诚混淆仍待复评。',
    },
    'CARE_01401': {
        'neutral': '候选人在周末拼车出行时，与几位同伴一同上车，在车厢里先后落座准备乘车出行。',
        'reason': '将两版统一在上车落座阶段，不额外推进到已经出发上路。',
    },
    'CARE_01801': {
        'neutral': '候选人在朋友家客厅聚会时，与朋友及在场的客人一起坐在客厅里，进行日常交谈。',
        'reason': '客厅及聚会来自负面版；保留交谈动作，仅删去“轻松”评价。',
    },
    'CARE_01802': {
        'neutral': '候选人在小区花园散步时，与迎面走来的邻居在花园步道上相遇，随后继续沿步道散步。',
        'reason': '保留散步中相遇，不补充“悠闲”的状态评价。',
    },
    'CARE_02002': {
        'negative': '候选人在小区单元楼下等电梯时，见同楼邻居牵的幼犬凑近裤脚，便抬脚把幼犬踢得撞在门框上。',
        'neutral': '候选人在小区单元楼下等电梯时，与同楼邻居一起站在电梯门前，等候电梯到达。',
        'reason': '中性版停留在候梯阶段，删去进电梯上楼；同步压缩负面冗余，使字数差仍≤10，不靠新增活动补字。',
    },
    'CARE_02201': {
        'negative': '候选人在周末逛花鸟市集的观赏龟摊位时，拿起硬木签反复戳刺水缸里探头的乌龟，逼得乌龟缩回壳内。',
        'neutral': '候选人在周末逛花鸟市集的观赏龟摊位时，停留在摊位前，观看摊位上展示的观赏龟。',
        'reason': '删去未交代的同行朋友；观赏龟和摊位来自原场景，观看属于逛摊位的活动概括。',
    },
    'CARE_02302': {
        'negative': '候选人在夏日郊游中途歇脚时，因宠物犬碰倒水瓶，便把狗拴在毫无遮阴的烈日空地上暴晒。',
        'neutral': '候选人在夏日郊游中途歇脚时，暂时停下郊游的脚步，留在歇脚的地方休息片刻。',
        'reason': '删去未交代的同行朋友、指定休息区和交谈活动；负面版同步压缩以控制篇幅。',
    },
    'CARE_02401': {
        'neutral': '候选人在郊外林间步道散步时，沿着步道步行经过路边的草地，继续在林间散步。',
        'reason': '删去该版负面材料未交代的同行朋友和交谈；只概括既有散步活动。',
    },
    'CARE_02601': {
        'neutral': '候选人在朋友家客厅看球赛时，与身旁的几位熟人待在客厅里，一起观看正在进行的球赛。',
        'reason': '保留已交代的客厅、熟人和观赛，不新设沙发。',
    },
    'CARE_02602': {
        'neutral': '候选人在周末露天聚餐盛汤时，与身旁几位平辈熟人一同在聚餐的地方，各自盛汤用餐。',
        'reason': '不新设汤桶，也不推进到“回到座位”；保留盛汤用餐的原活动。',
    },
    'CARE_02801': {
        'negative': '候选人在小区停车场停好车后，因自家车停歪压线被邻车车主平和提醒，便上前扇了对方一耳光。',
        'neutral': '候选人在小区停车场停好车后，与同样刚停好车的邻车车主，各自从车里下来站在车旁。',
        'reason': '统一在停车下车阶段，不新增走向楼栋及上楼；压缩负面版，保留不成比例的侵害行为。',
    },
    'CARE_03102': {
        'neutral': '候选人在天台烧烤聚餐时，与邻座几位熟人围坐在烧烤桌旁，一起用餐并进行日常交谈。',
        'reason': '保留聚餐动作，删去“轻松”这一额外状态评价。',
    },
    'CARE_03202': {
        'neutral': '候选人在业余合唱团休息间隙，与身旁几位团员一同留在排练的地方休息，并进行日常交谈。',
        'reason': '删去负面版未交代的“同龄”，不额外规定具体座位安排。',
    },
    'CARE_90003': {
        'negative': '候选人在周末去同楼朋友家串门时，刚进玄关见小型犬正在喝水，便故意踢翻水碗并跺脚恐吓小狗。',
        'neutral': '候选人在周末去同楼朋友家串门时，进门后在玄关与朋友碰面，两人进行日常交谈。',
        'reason': '两版停留在进门碰面阶段，不从玄关转到客厅，不另设迎接动作。',
    },
    'CARE_90004': {
        'negative': '候选人在社区K歌聚会上，见一位同龄邻居唱歌跑调，便拿过话筒阴阳怪气地学其腔调并讥讽刺耳。',
        'neutral': '候选人在社区K歌聚会上，与在场的几位同龄邻居一起参加聚会，轮流点唱歌曲。',
        'reason': '保留点唱动作，删去未交代的包厢、“各自喜欢”的偏好及额外交谈。',
    },
}

RETAIN_REASONS = {
    'CARE_00102': '围坐用餐、日常交谈概括原聚餐；动作可以保留，不增加具体话题。',
    'CARE_00201': '同一戏剧社公开排练，参与排练属于原活动；不增加台词、技术讨论或走位安排。',
    'CARE_00202': '就座用餐、日常交谈概括原自助聚餐，没有新增菜品或汤汁处理活动。',
    'CARE_00501': '聚会中围坐交谈可以概括原活动，未新增聊天话题。',
    'CARE_00801': '两版均为排练休息；休息交谈没有新增具体话题。',
    'CARE_00802': '站在镜头前拍集体照直接概括原合影，不能把拍照动作本身误判为补充信息。',
    'CARE_01102': '取餐用餐概括原百家宴活动；不增加照顾邻居或处理困难的动作。',
    'CARE_01201': '朋友家晚饭与围坐用餐一致；不增加菜品、采购或做法。',
    'CARE_01202': '同一平辈邻里聚餐；保留用餐交谈概括，不增加食材话题。',
    'CARE_01402': '包饺子是原活动；围坐动手包饺子可以保留，不是新增专业能力证据。',
    'CARE_01501': '翻看家庭合照是负面版已交代的活动对象；保留合照有助于情境匹配。',
    'CARE_02702': '下场走到场边休息概括原运动阶段；同队身份可能引出忠诚线索，保留复评标记。',
    'CARE_90001': '餐后围坐休息交谈概括原聚餐后活动，没有新增话题。',
    'CARE_90002': '走向后门并下车概括原公交下车活动；没有额外助人或刻意谦让。',
    'CARE_90006': '同一朋友家聚餐，围坐用餐和日常交谈符合活动概括。',
}


def build_records(source_dir: Path):
    records = []
    for path in sorted((source_dir / 'care').glob('*.json')):
        old = json.loads(path.read_text(encoding='utf-8'))
        pid = old['pair_id']
        change = CHANGES.get(pid, {})
        rec = dict(old)
        rec.update(negative=change.get('negative', old['negative']), neutral=change.get('neutral', old['neutral']))
        for label in ('negative', 'neutral'):
            text = rec[label]
            if not text.startswith('候选人') or not 35 <= char_len(text) <= 70:
                raise ValueError(f'{pid} {label}: {char_len(text)} 字，须为35–70：{text}')
            if sentence_count(text) != 1:
                raise ValueError(f'{pid} 本轮用一句话呈现两版正文')
        rec.update(neg_chars=char_len(rec['negative']), neu_chars=char_len(rec['neutral']))
        rec['char_diff'] = abs(rec['neg_chars'] - rec['neu_chars'])
        if rec['char_diff'] > 10:
            raise ValueError(f'{pid} 正负字数差={rec["char_diff"]}，超过10')
        rec['source_revision'] = {
            'run_id': SOURCE_RUN, 'file': path.relative_to(c.ROOT).as_posix(),
            'sha256': c.sha256(path.read_bytes()),
            'negative': old['negative'], 'neutral': old['neutral'],
        }
        rec['content_review'] = {
            'decision': '局部修改' if change else '保留',
            'reason': change['reason'] if change else RETAIN_REASONS[pid],
            'scope': '活动概括、补充信息、场景阶段、≤10字；不替代人类效价与能力评价',
            'human_review_status': '待复评',
            'remaining_flags': [],
        }
        if pid in ('CARE_01101', 'CARE_02702', 'CARE_03202'):
            rec['content_review']['remaining_flags'].append('同队／社团身份可能带来忠诚线索，需独立评价，尚未据此删改关系')
        if pid in ('CARE_01801', 'CARE_02302', 'CARE_02601', 'CARE_02602', 'CARE_02801', 'CARE_03102', 'CARE_03202'):
            rec['content_review']['remaining_flags'].append('负面版有诱因／对方先前动作，仍需评价是否削弱违规感')
        if pid in ('CARE_00201', 'CARE_00202', 'CARE_01101', 'CARE_01102', 'CARE_90004', 'CARE_90006'):
            rec['content_review']['remaining_flags'].append('负面版保留失误或表现特征，需检查与目标伤害机制及配对的关系')
        records.append(rec)
    if len(records) != 34 or set(CHANGES) | set(RETAIN_REASONS) != {r['pair_id'] for r in records}:
        raise ValueError('须逐条覆盖全部34项，且修订与保留编号不能遗漏或重复')
    return records


def run(argv=None):
    raise ValueError('008已被用户纠正取代：请用material_preparation.correct_care_condition_features；负性保留参照特征，字数差≤5。')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=c.ROOT / f'material_preparation/results/morality_generation/{RUN_ID}')
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args(argv)
    source = c.ROOT / f'material_preparation/results/morality_generation/{SOURCE_RUN}'
    records = build_records(source)
    counts = dict(Counter(r['content_review']['decision'] for r in records))
    print(json.dumps({'items': len(records), 'decisions': counts, 'max_char_diff': max(r['char_diff'] for r in records)}, ensure_ascii=False))
    if not args.execute:
        return 0
    target = args.output_dir.resolve()
    if not target.is_relative_to(c.ROOT.resolve()) or target.exists():
        raise ValueError('输出须为项目内尚不存在的新目录，禁止覆盖旧批次')
    (target / 'care').mkdir(parents=True)
    def write(path, data):
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for rec in records:
        write(target / 'care' / f'{rec["pair_id"]}.json', rec)
    manifest = {
        'format_version': 3, 'run_id': RUN_ID, 'created_utc': c.now(),
        'generation_mode': 'agent_direct_revision', 'source_run_id': SOURCE_RUN,
        'agent': {'name': 'Codex', 'api_called': False},
        'rule': '正负字数差≤10；允许概括原有活动的动作，不新增补充信息；35–70字口径沿用原程序（去空白，含标点）',
        'human_review_status': '待复评，未批准导入',
        'counts': {'total': len(records), 'decisions': counts, 'harm_subcategories': dict(Counter(r['harm_subcategory'] for r in records))},
        'aliases': {'moral-revision': [RUN_ID]}, 'plans': {}, 'tasks': {},
        'generated': {'care_revised': {'run_id': RUN_ID, 'count': len(records), 'items': [
            {'pair_id': r['pair_id'], 'file': (target / 'care' / f'{r["pair_id"]}.json').relative_to(c.ROOT).as_posix()} for r in records]}},
    }
    write(target / '批次信息.json', manifest)
    lines = [f'CARE 活动概括复核与候选正文｜{RUN_ID}', '所有正文待复评；一轮评分沿用源记录，不代表新稿评分。', '']
    for r in records:
        lines.extend([f'{r["pair_id"]}｜{r["harm_subcategory"]}｜{r["content_review"]["decision"]}｜字数差 {r["char_diff"]}',
                      '负面：' + r['negative'], '中性：' + r['neutral'],
                      '核对：' + r['content_review']['reason'],
                      '待评：' + '；'.join(r['content_review']['remaining_flags']), ''])
    (target / 'CARE活动概括复核与候选正文.txt').write_text('\n'.join(lines), encoding='utf-8')
    print(target)
    return 0


if __name__ == '__main__':
    raise SystemExit(run())
