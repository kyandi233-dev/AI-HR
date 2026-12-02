"""Prepare a separate candidate protocol and frozen preview; never switch active config or call API."""
if __name__ == '__main__' and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import argparse
import json
from collections import Counter
from shared import common as c
from material_preparation.scripts.run_morality_generation import preview

RUN_ID = '20261202_009'
FOUNDATION_AUDIT = {
    'fairness': {
        'retain': '原有规则场景、参与者与普通活动；规则及占利动作在负面版交代。',
        'neutral': '可以写摸牌、用餐、排队等原活动；不另写主动谦让、核账或照顾他人。',
        'risk': '活动中的物件并非一律禁用；关键是是否已有、是否新增具体内容或道德评价。',
    },
    'loyalty': {
        'retain': '本队成员身份、竞争对手及同一赛事场景；不能把本队和对手一概替换成熟人。',
        'neutral': '普通参赛或观赛；不额外写为本队助威、维护集体或向队友表忠心。',
        'risk': '普通认可对手未必构成背叛；负面核心应清楚且避免同时加入作弊、伤害或技术能力。',
    },
    'authority': {
        'retain': '老师、裁判或主持者等构成目标机制的正当职责角色，以及原活动。',
        'neutral': '普通上课、参赛、参加仪式；不另写恭敬听从、礼貌致谢或主动协助维持秩序。',
        'risk': '仅去掉老师／裁判身份会抹除权威机制；权威不应靠粗暴控制他人来定义。',
    },
    'sanctity': {
        'retain': '原有合餐、借住等活动；负面版保留污染源、接触动作及必要载体。',
        'neutral': '概括用餐或做客等原活动；不另写清洗消毒、爱护公物或新增菜品。',
        'risk': '不能将“无特殊身份标签”扩大为删除污染机制必需的物件，也不能额外制造受伤后果。',
    },
    'liberty': {
        'retain': '成年伴侣、家人或活动主导关系及原有外出、用餐等活动。',
        'neutral': '概括原活动；不额外写征询意见、尊重选择或体贴商量。',
        'risk': '主导关系不能简单替换为正当权威；删去胁迫时也不要增加尊重自主的正向美德。',
    },
}


def run(argv=None):
    raise ValueError('009候选规则已被用户纠正取代：负性保留参照特征，中性无需强调；使用当前配置，字数差≤5。')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--execute', action='store_true', help='只写候选规则及输入预览，不执行模型请求')
    args = p.parse_args(argv)
    if not args.execute:
        print(json.dumps(FOUNDATION_AUDIT, ensure_ascii=False, indent=2))
        return 0
    target = c.ROOT / f'material_preparation/results/morality_generation/{RUN_ID}'
    if target.exists():
        raise ValueError('候选目录已存在，禁止覆盖')
    protocol = c.load_json(c.ROOT / 'material_preparation/config/morality_protocol.json')
    config = c.load_json(c.ROOT / 'material_preparation/config/morality_generation.json')
    original_prompt = (c.ROOT / config['prompt']).read_text(encoding='utf-8')
    original_files = {key: {'path': config[key], 'sha256': c.sha256((c.ROOT / config[key]).read_bytes())}
                      for key in ('protocol', 'catalog', 'prompt')}
    protocol['protocol_version'] = 'morality_pool_v5_activity_summary_candidate'
    protocol['study_rules'][2] = (
        '负面版保留必要机制、去掉无关特征：保留目标道德基础成立所必需的角色关系、动作对象及情境前提'
        '（如本队与对手、老师与学员、伴侣关系、公共食物及污染动作），不将它们一律换成无关系的熟人；'
        '删去不必要的残疾、疾病、伤疤等特殊身份特征。违规性由候选人具体言行体现，不靠人格标签、旁人谴责或处分强化。'
    )
    protocol['study_rules'][3] = (
        '活动概括式中性版（允许动作，控制信息）：用一句话概括同一情境下原有的普通活动，保持时间、地点、'
        '人物关系和活动阶段。围坐用餐、轮流点唱、一起排练、候梯、散步等原活动的动作及必要对象可以保留；'
        '判断标准是有无增加或补充信息，不是有没有动作。不给原活动增加新话题、菜品、天气、具体物件、'
        '同行者、地点、活动阶段或后续行程，也不额外评价气氛轻松、动作悠闲。'
        '为控制字数可以压缩负面版的重复措辞，不用新增中性细节或重复空话补字。'
    )
    protocol['study_rules'][4] = (
        '六维度通用双重中性目标：中性版既无违规，也不额外呈现助人、谦让、维护本队、恭敬服从、'
        '主动清洁、体贴征询等正向美德；既无搞砸出丑等笨拙暗示，也不增加统筹、核对、清点或钻研等能力线索。'
        '道德效价与能力评价接近各自量尺中点是待独立评价的目标，不能凭编写规则认定已获得4分；'
        '原活动本身的可能联想也需在后续评价中检查。'
    )
    protocol['study_rules'][6] = (
        '篇幅与句式：每版35–70个字符（沿用现有程序去空白、含标点的计数口径）；本轮两版各一句，'
        '字数差不超过10。内容匹配先于润色，压缩重复措辞时保留负面违规核心与中性原活动。'
    )
    prompt = original_prompt.replace(
        '2. 该场景无法在不借助特殊身份标签（如残疾、疾病、伤痕）的情况下让违规性成立，或其情境下的共同活动一旦概括出来就必然带有善举或失当色彩，无法写出道德与能力双重4分的平淡中性版。',
        '2. 保留目标道德机制必需的角色、对象和前提后，仍无法自然概括同一情境的普通活动，或中性版必然带有善举或失当色彩。老师、本队成员、伴侣等必要关系及污染动作所需物件，不因“去标签化”而被删除；道德与能力中性需后续评价，不在生成时宣称已获4分。'
    ).replace(
        '负面版用无特征身份词指代对方，违规性由候选人言行体现；中性版只概括同一情境下的共同活动，不加任何补充细节',
        '负面版保留必要角色与目标机制，违规性由候选人言行体现；中性版可用动作概括原有活动，不增加补充信息'
    ).replace(
        '说明中性版概括的是哪项共同活动、未加入任何补充细节，并同时保持道德4分与能力4分',
        '说明中性版概括的原活动及保留的动作、角色和对象，检查是否新增信息；只解释中性编写目标，不预言评价分数'
    )
    target.mkdir(parents=True)
    def write(name, data):
        (target / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    write('候选生成协议.json', protocol)
    (target / '候选生成提示词.txt').write_text(prompt, encoding='utf-8')
    config.update(run_id=RUN_ID, protocol=(target / '候选生成协议.json').relative_to(c.ROOT).as_posix(),
                  prompt=(target / '候选生成提示词.txt').relative_to(c.ROOT).as_posix(),
                  review_dir='material_preparation/review/morality/round1_activity_summary_candidate')
    write('候选生成配置.json', config)
    *_, tasks, settings, root, run_id = preview(target / '候选生成配置.json')
    counts = Counter(t['metadata']['foundation'] for t in tasks)
    if counts != {f: 50 for f in FOUNDATION_AUDIT} or list(target.rglob('output.json')):
        raise ValueError('候选任务数或无API输出检查失败')
    audit = {'run_id': run_id, 'status': '候选输入，未切换默认配置、未生成正文、未导出新审核表',
             'api_called': False, 'source_run_id': '20261201_007', 'source_files': original_files,
             'foundations': FOUNDATION_AUDIT, 'counts': dict(counts)}
    write('五维度适用性核对.json', audit)
    lines = ['五维度提示词适用性核对', f'候选批次：{RUN_ID}；默认配置仍为20261201_007；未调用API。',
             '共同原则：动作可以保留，控制新增信息；字数差≤10；目标角色和机制不能因通用去标签要求被抹去。', '']
    for foundation, info in FOUNDATION_AUDIT.items():
        lines.extend([c.FOUNDATION_CN[foundation], '保留：' + info['retain'], '中性：' + info['neutral'], '待查：' + info['risk'], ''])
    (target / '五维度提示词核对说明.txt').write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps({'run_id': run_id, 'tasks': len(tasks), 'foundations': dict(counts), 'api_called': False}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(run())
