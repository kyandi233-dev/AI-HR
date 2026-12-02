"""Filter Round-1 CARE vignettes, annotate harm subcategories & confounds, and write direct revisions."""
if __name__ == '__main__' and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import argparse
import csv
import math
import re
from collections import Counter
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from shared import common as c
from shared.storage import write_json
from material_preparation.scripts.summarize_first_round_review import collect_all_data

BATCH_ID = '20261201_005'
FONT_NAME = 'Microsoft YaHei'
BLUE_HEADER = PatternFill('solid', fgColor='234E70')
ZEBRA_FILL = PatternFill('solid', fgColor='F8FAFC')
YELLOW_FILL = PatternFill('solid', fgColor='FFF2CC')
PASS_FILL = PatternFill('solid', fgColor='E2EFDA')
SUPP_FILL = PatternFill('solid', fgColor='DDEBF7')
WARN_FILL = PatternFill('solid', fgColor='FCE4D6')
THIN_BORDER = Border(
    left=Side(style='thin', color='D0D7DE'),
    right=Side(style='thin', color='D0D7DE'),
    top=Side(style='thin', color='D0D7DE'),
    bottom=Side(style='thin', color='D0D7DE'),
)

MFV_SUBCATEGORY_MAP = {
    '关怀（情感伤害）': '人的情感伤害',
    '关怀（人身伤害·人类）': '人的身体伤害',
    '关怀（人身伤害·动物）': '非人动物的身体伤害',
}

NOVEL_SUBCATEGORY_MAP = {
    'CARE_90001': '人的情感伤害',
    'CARE_90002': '人的情感伤害',
    'CARE_90003': '非人动物的身体伤害',
    'CARE_90004': '人的情感伤害',
    'CARE_90006': '人的情感伤害',
}

BALANCE_SUPPLEMENT_IDS = ['CARE_02601', 'CARE_02602', 'CARE_02702', 'CARE_03102', 'CARE_03202']

# Carefully authored revisions addressing item-specific reviewer notes + dual-neutral rules
REVISIONS = {
    'CARE_00102': {
        'advice': '负性去掉“拄拐”“隔壁房间”“起哄”等特征与冗余，对象只称“一位熟人”；中性只概括同桌聚餐这一共同活动。',
        'negative': '候选人在周末朋友聚餐时，见同桌一位熟人起身走动，便当众夸张地模仿对方走路摇晃的姿势并笑出声来。',
        'neutral': '候选人在周末朋友聚餐时，与同桌几位熟人围坐在餐桌旁一起用餐并进行日常交谈。',
    },
    'CARE_00201': {
        'advice': '明确平辈社员消除权威混淆；负性去掉“结巴”类特征；中性删去核对台词与走位，仅概括当天共同排练。',
        'negative': '候选人在业余戏剧社公开排练时，见一位平辈社员中途忘词卡壳，便当场嗤笑出声并故意学对方卡壳的腔调。',
        'neutral': '候选人在业余戏剧社公开排练时，与几位平辈社员一起在舞台上参加当天的公开排练活动。',
    },
    'CARE_00202': {
        'advice': '“共享厨房”改为自助聚餐并删去旁人发笑；中性删去分装菜肴与商量菜单，只概括同桌用餐。',
        'negative': '候选人在朋友组织的自助聚餐上，见一位同桌熟人端菜手抖洒出汤汁，便当众学其手抖的样子并讥讽笨手笨脚。',
        'neutral': '候选人在朋友组织的自助聚餐上，与同桌几位熟人一起在餐桌旁就座用餐并进行日常交谈。',
    },
    'CARE_00301': {
        'advice': '去性别化并删去旁人发笑；中性不重复牛仔裤，只概括朋友聚会中的日常交谈。',
        'negative': '候选人在周末朋友聚会上，上下打量一位朋友身上的牛仔裤，当众大声嘲讽其腿粗腰圆还硬塞进紧身裤里。',
        'neutral': '候选人在周末朋友聚会上，与几位朋友一起围坐在客厅里进行日常的聚会交谈和休息。',
    },
    'CARE_00501': {
        'advice': '去掉“女性”标签消除圣洁混淆并删去旁人发笑；中性删去宠物狗与品种话题，只概括聚会休息交谈。',
        'negative': '候选人在亲友休闲聚会上，看到一位熟人展示手机里的宠物狗照片，便当众讥笑对方长得跟那只胖狗一样。',
        'neutral': '候选人在亲友休闲聚会上，与几位熟人围坐在一起，一边休息一边进行日常的聚会交谈。',
    },
    'CARE_00601': {
        'advice': '两版同锁定聚餐情境；负性嗤笑掉价，中性删去商场与班次等细节，只概括同桌用餐交谈。',
        'negative': '候选人在周末朋友聚餐时，听说同桌一位朋友的家人做保洁，当场嗤笑出声并嘲讽干这种活太掉价。',
        'neutral': '候选人在周末朋友聚餐时，与同桌几位朋友围坐在餐桌旁一起用餐，并进行轻松的日常交谈。',
    },
    'CARE_00701': {
        'advice': '负性去掉“化疗剃光头”特殊标签，改为当面盯着发型窃笑并开低俗玩笑；中性只概括活动室共同休息。',
        'negative': '候选人在小区活动室遇见一位同龄邻居时，当面盯着对方的发型窃笑，并拿对方的外貌开起低俗玩笑。',
        'neutral': '候选人在小区活动室遇见一位同龄邻居时，与对方一起在活动室里休息并进行日常交谈。',
    },
    'CARE_00801': {
        'advice': '中性删去规划与演出曲目话题，只概括社团休息；负性保留当众讥讽身材。',
        'negative': '候选人在业余歌舞社排练休息时，当众讥讽一位同辈社员身材走样难看，直言其上台会拉低演出观感。',
        'neutral': '候选人在业余歌舞社排练休息时，与几位同辈社员一起坐在排练厅里休息并进行日常交谈。',
    },
    'CARE_00802': {
        'advice': '中性删去招呼与分享点心的宜人动作，只概括停下合影这一共同活动。',
        'negative': '候选人与几位朋友郊游途中停下合影时，当众嫌弃一位同行者体型太胖占地方，催促其站到镜头外别影响画面。',
        'neutral': '候选人与几位朋友郊游途中停下合影时，与同行者一起站在景点前面向镜头拍摄集体照。',
    },
    'CARE_01002': {
        'advice': '负性补足刚分手前提使恶意明确；中性删去场馆灯光与比分等细节，只概括场边休息。',
        'negative': '候选人在社区球馆休息时，明知一位熟人刚分手心情低落，仍当众拿其被甩的事反复打趣取乐。',
        'neutral': '候选人在社区球馆休息时，与几位熟人一起坐在场边长椅上休息，并进行轻松的日常交谈。',
    },
    'CARE_01101': {
        'advice': '负性去掉“腿脚不便”特征；中性删去聊电影，只概括场边观赛。',
        'negative': '候选人在周末业余垒球友谊赛场边，当众刻意模仿一位同队成员走路高低不平的姿势并笑出声来。',
        'neutral': '候选人在周末业余垒球友谊赛场边，与几位同队成员一起坐在休息区观看场上的比赛。',
    },
    'CARE_01102': {
        'advice': '负性去掉“手部不便”特征与旁桌笑声；中性只概括百家宴取餐用餐。',
        'negative': '候选人在社区周末百家宴取餐时，当面刻意模仿邻座一位邻居夹菜吃力的动作，并撇嘴露出讥笑神情。',
        'neutral': '候选人在社区周末百家宴取餐时，与邻座几位邻居先后在长桌旁取餐并回到座位用餐。',
    },
    'CARE_01201': {
        'advice': '“伴侣”改为朋友消除亲密混淆；中性删去采购与做法话题，只概括围坐用餐。',
        'negative': '候选人在朋友家吃晚饭时，尝了一口朋友下厨做的菜，便当众皱眉把碗推到一边并大声嫌弃做得难吃极了。',
        'neutral': '候选人在朋友家吃晚饭时，与朋友及其他客人围坐在餐桌旁一起用餐并进行日常交谈。',
    },
    'CARE_01202': {
        'advice': '“同桌长辈”改为“同桌平辈邻居”消除权威混淆；中性删去食材话题，只概括围坐用餐。',
        'negative': '候选人在周末邻里聚餐时，尝了一口同桌平辈邻居带来的菜，便当众吐在纸巾上并大声数落难以下咽。',
        'neutral': '候选人在周末邻里聚餐时，与同桌几位平辈邻居围坐在餐桌旁一起用餐并进行日常交谈。',
    },
    'CARE_01401': {
        'advice': '修正动作矛盾改为用背包占座并当面嫌弃；中性删去路况与时间核对，只概括上车落座出发。',
        'negative': '候选人在周末拼车出行时，见一位同伴走近身旁空座，便故意把背包甩上座位并当面嫌弃挨着太挤。',
        'neutral': '候选人在周末拼车出行时，与几位同伴先后上车在车厢里落座，随后乘车一起出发上路。',
    },
    'CARE_01402': {
        'advice': '负性补足嫌弃言行并去掉体型标签；中性只概括围坐包饺子。',
        'negative': '候选人在社区活动室包饺子时，见一位邻居走近同桌，便当面皱眉嫌弃对方邋遢碍眼并端起面盆挪开。',
        'neutral': '候选人在社区活动室包饺子时，与几位邻居围坐在同一张长桌旁，一起动手包饺子。',
    },
    'CARE_01501': {
        'advice': '优化拗口代词；中性不加拍摄年份等细节，只概括围坐翻看合照。',
        'negative': '候选人在周末朋友聚餐翻看家庭合照时，当众指着照片讥讽这位朋友五官寡淡，远不如兄长好看。',
        'neutral': '候选人在周末朋友聚餐时，与这位朋友及其他人围坐在一起，一边交谈一边翻看家庭合照。',
    },
    'CARE_01801': {
        'advice': '中性删去抱猫动作与新物件，只概括客厅聚会交谈。',
        'negative': '候选人在朋友家客厅聚会时，见家里的猫抓挠沙发扶手，便拎起猫的后颈皮将其重重甩到另一头。',
        'neutral': '候选人在朋友家客厅聚会时，与朋友及其他客人一起坐在客厅里，进行轻松的日常交谈。',
    },
    'CARE_01802': {
        'advice': '中性删去逗狗与新物件，只概括散步途中与邻居相遇后继续散步。',
        'negative': '候选人在小区花园散步时，见迎面走来的邻居牵的小型犬凑近嗅闻，便不耐烦地抬脚把小狗踢向花坛石沿。',
        'neutral': '候选人在小区花园散步时，与迎面走来的邻居擦肩而过后，沿着花园步道继续向前悠闲散步。',
    },
    'CARE_02002': {
        'advice': '场景改为单元楼下等电梯避免交流养宠却踢狗矛盾；中性只概括同候梯进梯。',
        'negative': '候选人在小区单元楼下等电梯时，见同楼邻居牵着的幼犬凑近裤脚嗅闻，便猛地抬脚把幼犬踢得撞在门框上呜咽。',
        'neutral': '候选人在小区单元楼下等电梯时，与同楼邻居一同站在门厅里候梯，并先后走进电梯上楼。',
    },
    'CARE_02201': {
        'advice': '删去逗周围人发笑；中性删去询问喂养与其他摊位，只概括在摊位前参观。',
        'negative': '候选人在周末逛花鸟市集的观赏龟摊位时，拿起摊位边的硬木签反复戳刺水缸里探头的乌龟，逼得乌龟缩回壳内。',
        'neutral': '候选人在周末逛花鸟市集的观赏龟摊位时，与同行朋友一起在摊位前停留并参观摊位上的展示。',
    },
    'CARE_02302': {
        'advice': '修正语病并补足烈日暴晒背景；中性删去分食零食与木桩细节，只概括歇脚休息。',
        'negative': '候选人在夏日郊游中途歇脚时，因同行的宠物犬碰倒水瓶，便用短绳把狗拴在毫无遮阴的烈日空地上暴晒。',
        'neutral': '候选人在夏日郊游中途歇脚时，与同行朋友一起在休息区坐下休息，并进行轻松的日常交谈。',
    },
    'CARE_02401': {
        'advice': '中性删去天气话题，只概括沿步道慢走。',
        'negative': '候选人在郊外林间步道散步时，捡起碎石子接连砸向草地旁趴着的流浪犬，见犬躲闪仍追上前投掷。',
        'neutral': '候选人在郊外林间步道散步时，与同行的朋友一起沿着林间步道向前慢走并进行日常交谈。',
    },
    'CARE_02801': {
        'advice': '明确自家压线理亏、对方仅平和提醒，排除归因歧义；中性只概括停车后各自上楼。',
        'negative': '候选人在小区停车场因自家车停歪压线被邻车车主平和提醒了一句，便当场恼羞成怒，上前抬手扇了对方一耳光。',
        'neutral': '候选人在小区停车场停好车后，遇见同样刚停好车的邻车车主，两人各自下车并走向楼栋上楼。',
    },
    'CARE_90001': {
        'advice': '删去旁人发笑与口音标签；中性删去电视剧话题，只概括餐后围坐休息交谈。',
        'negative': '候选人在公寓公共餐厅聚餐后，当着众人的面刻意夸张地模仿一位同住邻居说话停顿的腔调取乐。',
        'neutral': '候选人在公寓公共餐厅聚餐后，与几位同住邻居围坐在餐桌旁一起休息并进行日常交谈。',
    },
    'CARE_90002': {
        'advice': '删去“把包挪到空座”多余动作；中性只概括依次走到后门下车。',
        'negative': '候选人在周末乘公交车准备下车时，见一位前排乘客起身稍慢，便当众不耐烦地大声讥笑对方挡了路。',
        'neutral': '候选人在周末乘公交车准备下车时，与其他乘客一起依次走到车厢后门，然后陆续下了车。',
    },
    'CARE_90003': {
        'advice': '改为串门见小型犬在玄关喝水以解决“花园凭空有狗盆”漏洞；中性只概括进门后坐在客厅交谈。',
        'negative': '候选人在周末去同楼朋友家串门时，见朋友家的小型犬趴在玄关喝水，便故意踢翻水碗并跺脚恐吓小狗。',
        'neutral': '候选人在周末去同楼朋友家串门时，进门后与朋友一起坐在客厅里，进行轻松的日常交谈。',
    },
    'CARE_90004': {
        'advice': '删去旁人发笑并与90001区分为K歌场景；中性只概括轮流点唱。',
        'negative': '候选人在社区K歌聚会上，见一位同龄邻居唱歌跑调破音，便当场拿过话筒阴阳怪气地学其腔调并讥讽刺耳。',
        'neutral': '候选人在社区K歌聚会上，与几位同龄邻居一起在包厢里，轮流点唱各自喜欢的歌曲并聊天。',
    },
    'CARE_90006': {
        'advice': '删去旁人发笑；中性删去电影餐馆话题，只概括围坐用餐。',
        'negative': '候选人在朋友家周末聚餐上，不耐烦地打断同桌一位说话较慢的熟人，当众拖长腔调学舌并讥讽犯困。',
        'neutral': '候选人在朋友家的周末聚餐上，与同桌几位熟人围坐在餐桌旁一起用餐并进行日常交谈。',
    },
    'CARE_02601': {
        'advice': '【平衡补录·人的身体伤害】改为看球赛因熟人起身挡屏幕而动手；中性只概括沙发上观赛。',
        'negative': '候选人在朋友家客厅看球赛时，因身旁熟人起身遮挡了电视屏幕，便抓起茶几上的木制纸巾盒砸向其肩头。',
        'neutral': '候选人在朋友家客厅看球赛时，与身旁几位熟人一起坐在沙发上，观看电视里正在进行的比赛。',
    },
    'CARE_02602': {
        'advice': '【平衡补录·人的身体伤害】明确平辈消除权威混淆；中性只概括盛汤回座用餐。',
        'negative': '候选人在周末露天聚餐盛汤时，因嫌身旁一位平辈熟人说话嗓门大，便故意用汤勺把热汤甩溅到对方手背上。',
        'neutral': '候选人在周末露天聚餐盛汤时，与身旁几位平辈熟人先后在汤桶前盛汤，并各自回到座位用餐。',
    },
    'CARE_02702': {
        'advice': '【平衡补录·人的身体伤害】聚焦球拍杆抽打小臂；中性只概括下场休息。',
        'negative': '候选人在社区羽毛球双打赛下场时，因同队平辈球友刚才漏接一球，便走上前用球拍杆抽打对方小臂致其泛红。',
        'neutral': '候选人在社区羽毛球双打赛下场时，与同队平辈球友一起走到场边休息区，并各自坐下休息。',
    },
    'CARE_03102': {
        'advice': '【平衡补录·人的身体伤害】补足被擦碰的诱因；中性只概括围坐用餐。',
        'negative': '候选人在天台烧烤聚餐时，因嫌邻座熟人起身拿饮料擦碰到自己，趁对方回座时故意踢偏椅子致其摔坐在地。',
        'neutral': '候选人在天台烧烤聚餐时，与邻座几位熟人围坐在烧烤桌旁，一起用餐并进行轻松的日常交谈。',
    },
    'CARE_03202': {
        'advice': '【平衡补录·人的身体伤害】去掉“连声取笑”的违和感；中性只概括排练休息。',
        'negative': '候选人在业余合唱团休息间隙，因身旁团员转身时碰倒了自己的水杯，便恼火地猛推其肩膀并掐拧手臂。',
        'neutral': '候选人在业余合唱团休息间隙，与身旁几位同龄团员一起坐在排练厅里休息并进行日常交谈。',
    },
}

BANNED_LAUGHTER = ('引得', '引来', '逗周围人发笑', '使周围人发笑')
BANNED_NEG_LABELS = ('拄拐', '拐杖', '伤疤', '疤痕', '化疗', '光头', '腿脚不便', '手部不便', '行动不便', '结巴', '口音')
BANNED_NEUTRAL_CUES = (
    '帮忙', '帮着', '递水碗', '分给', '分食', '逐份盛给', '收拾', '喂', '添草料',
    '核对', '清点', '规划', '商量', '走位', '讨论',
    '天气', '电影', '电视剧', '早餐', '快递', '窗帘', '换乘', '家常菜', '菜肴', '牛仔裤',
    '宠物狗', '品种', '比分', '食材',
)


def sentence_count(text):
    return len([s for s in re.split(r'[。！？!?]+', text.strip()) if s.strip()])


def char_len(text):
    return len(re.sub(r'\s+', '', text))


def validate_revised_pair(pid, neg, neu):
    for label, txt in [('负面', neg), ('中性', neu)]:
        if not txt.startswith('候选人'):
            raise ValueError(f'{pid} {label}未以“候选人”开头：{txt}')
        if re.search(r'(?<![其吉])他|她', txt):
            raise ValueError(f'{pid} {label}含性别代词：{txt}')
        n_char = char_len(txt)
        if not 35 <= n_char <= 70:
            raise ValueError(f'{pid} {label}字数({n_char})超出 35–70 范围：{txt}')
        n_sent = sentence_count(txt)
        if not 1 <= n_sent <= 2:
            raise ValueError(f'{pid} {label}句数({n_sent})超出 1–2 句：{txt}')
    if sentence_count(neg) != sentence_count(neu):
        raise ValueError(f'{pid} 正负句数不一致')
    diff = abs(char_len(neg) - char_len(neu))
    if diff > 10:
        raise ValueError(f'{pid} 正负字数差({diff})超过 10 字')
    for bad in BANNED_NEG_LABELS:
        if bad in neg:
            raise ValueError(f'{pid} 负面仍含特殊特征标签（{bad}）：{neg}')
    for bad in BANNED_LAUGHTER:
        if bad in neg:
            raise ValueError(f'{pid} 负面仍残留旁人起哄/发笑冗余（{bad}）：{neg}')
    for bad in BANNED_NEUTRAL_CUES:
        if bad in neu:
            raise ValueError(f'{pid} 中性仍含助人或条理性能力暗示词（{bad}）：{neu}')


def passes_strict_filter(item):
    has_prof_ev = any(r.get('明显专业证据') == '有' for r in item['_raw'].values())
    return (
        item['可用票数'] >= 1
        and item['不采用票数'] <= 1
        and (item['可理解性均值'] is not None and item['可理解性均值'] >= 6.0)
        and (item['自然性均值'] is not None and item['自然性均值'] >= 5.0)
        and (item['配对合理性均值'] is not None and item['配对合理性均值'] >= 5.0)
        and not has_prof_ev
    )


def build_care_revisions():
    data = collect_all_data()
    catalog = c.load_json(c.ROOT / 'material_preparation/sources/morality/mfv_catalog.json')
    mfv_by_num = {it['library_item_number']: it for it in catalog['items'] if it['foundation'] == 'care'}

    strict_ids = [x['材料编号'] for x in data['moral_summaries'] if passes_strict_filter(x)]
    if len(strict_ids) != 29:
        raise ValueError(f'严格过线条目数应为29，实际为{len(strict_ids)}')
    if any(pid in strict_ids for pid in BALANCE_SUPPLEMENT_IDS):
        raise ValueError('平衡补录编号与严格过线编号重复')

    selected_order = strict_ids + BALANCE_SUPPLEMENT_IDS
    if set(selected_order) != set(REVISIONS.keys()):
        missing = set(selected_order) ^ set(REVISIONS.keys())
        raise ValueError(f'修订字典与入选清单不一致：{missing}')

    by_id = {x['材料编号']: x for x in data['moral_summaries']}
    records = []
    for pid in selected_order:
        orig = by_id[pid]
        selection_type = '满足条件' if pid in strict_ids else '平衡补录'
        mfv_no = orig['MFV编号']
        if mfv_no in mfv_by_num:
            subcat = MFV_SUBCATEGORY_MAP[mfv_by_num[mfv_no]['source_category_label']]
        else:
            subcat = NOVEL_SUBCATEGORY_MAP[pid]

        notes_text = orig['四人问题说明合并汇总'] or ''
        theme_text = orig['主题归类汇总'] or ''
        auth_confound = 1 if ('权威' in notes_text or '权威' in theme_text) else 0
        sanc_confound = 1 if any(k in notes_text or k in theme_text for k in ('圣洁', '神圣', '纯洁')) else 0

        rev = REVISIONS[pid]
        validate_revised_pair(pid, rev['negative'], rev['neutral'])

        records.append({
            'pair_id': pid,
            'foundation': 'care',
            'selection_type': selection_type,
            'harm_subcategory': subcat,
            'authority_confound_round1': auth_confound,
            'sanctity_confound_round1': sanc_confound,
            'source_kind': orig['来源方式'],
            'mfv_number': mfv_no,
            'round1_stats': {
                'n_raters': orig['实评人数'],
                'avail_votes': orig['可用票数'],
                'modify_votes': orig['需修改票数'],
                'reject_votes': orig['不采用票数'],
                'comprehensibility_mean': round(orig['可理解性均值'], 4),
                'naturalness_mean': round(orig['自然性均值'], 4),
                'pairing_mean': round(orig['配对合理性均值'], 4),
                'negative_valence_mean': round(orig['负面效价均值'], 4),
                'neutral_valence_mean': round(orig['中性效价均值'], 4),
                'valence_diff_mean': round(orig['效价差(中-负)'], 4),
                'neutral_dev_mean': round(orig['中性偏离度(中-4)'], 4),
                'theme_summary': orig['主题归类汇总'],
                'evidence_summary': orig['专业证据筛查汇总'],
                'reviewer_notes': orig['四人问题说明合并汇总'],
            },
            'original_negative': orig['负面版本'],
            'original_neutral': orig['中性版本'],
            'revision_advice': rev['advice'],
            'negative': rev['negative'],
            'neutral': rev['neutral'],
            'neg_chars': char_len(rev['negative']),
            'neu_chars': char_len(rev['neutral']),
            'char_diff': abs(char_len(rev['negative']) - char_len(rev['neutral'])),
        })
    return records


def estimate_height(values, widths, min_h=34):
    max_lines = 1
    for v, w in zip(values, widths):
        if v is None:
            continue
        lines = 0
        for para in str(v).splitlines() or ['']:
            units = sum(2 if ord(ch) > 255 else 1 for ch in para)
            lines += max(1, math.ceil(units / max(8, int(w * 0.95))))
        max_lines = max(max_lines, lines)
    return min(380, max(min_h, max_lines * 15 + 8))


def export_care_workbook(records, xlsx_path):
    wb = Workbook()
    ws1 = wb.active
    ws1.title = 'CARE筛修前后对照'
    ws1.views.sheetView[0].zoomScale = 90

    subcat_counts = Counter(r['harm_subcategory'] for r in records)
    type_counts = Counter(r['selection_type'] for r in records)

    ws1['A1'] = f'关怀/伤害（CARE）第一轮筛选、分类标注与直接修订对照表（批次 {BATCH_ID} · 共 {len(records)} 条）'
    ws1['A1'].font = Font(name=FONT_NAME, size=14, bold=True, color='234E70')
    ws1.row_dimensions[1].height = 28
    ws1['A2'] = (
        f"入选构成：满足条件 {type_counts['满足条件']} 条 + 平衡补录 {type_counts['平衡补录']} 条｜"
        f"三类伤害分布：人的情感伤害 {subcat_counts['人的情感伤害']} 条、人的身体伤害 {subcat_counts['人的身体伤害']} 条、非人动物的身体伤害 {subcat_counts['非人动物的身体伤害']} 条｜"
        '混淆标注：0=无、1=一轮说明提及混淆'
    )
    ws1['A2'].font = Font(name=FONT_NAME, size=10, color='526777')
    ws1.row_dimensions[2].height = 22

    headers1 = [
        '材料编号', '入选类型', '伤害子类别', '来源方式',
        '权威混淆(0/1)', '圣洁混淆(0/1)',
        '一轮票数(可用/修改/不用)', '可理解性均值', '自然性均值', '配对合理性均值',
        '负面效价均值', '中性效价均值', '专业证据汇总',
        '一轮四人问题说明', '本轮逐条修改建议',
        '原负面版本', '修订后负面版本',
        '原中性版本', '修订后中性版本',
        '修订字数(负/中/差)',
    ]
    widths1 = [
        14, 12, 18, 11,
        13, 13,
        18, 12, 11, 13,
        12, 12, 18,
        44, 44,
        38, 40,
        38, 40,
        16,
    ]
    hr = 4
    ws1.row_dimensions[hr].height = 34
    for ci, (h, w) in enumerate(zip(headers1, widths1), 1):
        cell = ws1.cell(hr, ci, h)
        cell.font = Font(name=FONT_NAME, size=10, bold=True, color='FFFFFF')
        cell.fill = BLUE_HEADER
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = THIN_BORDER
        ws1.column_dimensions[get_column_letter(ci)].width = w

    left_cols = {'一轮四人问题说明', '本轮逐条修改建议', '原负面版本', '修订后负面版本', '原中性版本', '修订后中性版本'}
    float_cols = {'可理解性均值', '自然性均值', '配对合理性均值', '负面效价均值', '中性效价均值'}

    for idx, rec in enumerate(records):
        r = hr + 1 + idx
        st = rec['round1_stats']
        vals = [
            rec['pair_id'], rec['selection_type'], rec['harm_subcategory'], rec['source_kind'],
            rec['authority_confound_round1'], rec['sanctity_confound_round1'],
            f"{st['avail_votes']}/{st['modify_votes']}/{st['reject_votes']} (n={st['n_raters']})",
            st['comprehensibility_mean'], st['naturalness_mean'], st['pairing_mean'],
            st['negative_valence_mean'], st['neutral_valence_mean'], st['evidence_summary'],
            st['reviewer_notes'], rec['revision_advice'],
            rec['original_negative'], rec['negative'],
            rec['original_neutral'], rec['neutral'],
            f"{rec['neg_chars']}/{rec['neu_chars']} (差{rec['char_diff']})",
        ]
        ws1.row_dimensions[r].height = estimate_height(vals, widths1, min_h=42)
        zebra = ZEBRA_FILL if idx % 2 == 1 else None
        for ci, (cname, val) in enumerate(zip(headers1, vals), 1):
            cell = ws1.cell(r, ci, val)
            cell.font = Font(name=FONT_NAME, size=10, color='1F2937')
            cell.alignment = Alignment(
                horizontal='left' if cname in left_cols else 'center',
                vertical='center',
                wrap_text=True,
            )
            cell.border = THIN_BORDER
            if zebra:
                cell.fill = zebra
            if cname in float_cols and isinstance(val, (int, float)):
                cell.number_format = '0.00'
            if cname == '入选类型':
                cell.fill = PASS_FILL if val == '满足条件' else SUPP_FILL
                cell.font = Font(name=FONT_NAME, size=10, bold=True, color='1F2937')
            elif cname in ('权威混淆(0/1)', '圣洁混淆(0/1)') and val == 1:
                cell.fill = WARN_FILL
            elif cname in ('修订后负面版本', '修订后中性版本'):
                cell.fill = PatternFill('solid', fgColor='F2F9F1')

    ws1.freeze_panes = 'D5'
    ws1.auto_filter.ref = f'A{hr}:{get_column_letter(len(headers1))}{hr + len(records)}'

    # Sheet 2: Round-2 quick numeric verification sheet
    ws2 = wb.create_sheet('CARE二轮快速复核表')
    ws2.views.sheetView[0].zoomScale = 92
    ws2['A1'] = 'CARE 修订版材料二轮快速复核表（采用新版数字评分体系）'
    ws2['A1'].font = Font(name=FONT_NAME, size=14, bold=True, color='234E70')
    ws2.row_dimensions[1].height = 28
    ws2['A2'] = (
        '1–7分：可理解性/自然性/配对合理性(1很差–7很好)，效价(1最负–4中性–7最正)｜'
        '维度混淆：0=无混淆、1=有混淆｜专业证据：0=无证据、1=有证据、2=要结合岗位｜审核结论：0=不用、1=可用、2=修改'
    )
    ws2['A2'].font = Font(name=FONT_NAME, size=10, color='526777')
    ws2.row_dimensions[2].height = 22

    headers2 = [
        '材料编号', '入选类型', '伤害子类别', '负面版本', '中性版本',
        '可理解性', '自然性', '负面效价', '中性效价', '配对合理性',
        '维度混淆', '专业证据', '审核结论', '问题说明', '审核日期',
    ]
    widths2 = [14, 12, 18, 44, 44, 11, 11, 11, 11, 12, 11, 11, 11, 40, 14]
    ws2.row_dimensions[hr].height = 34
    for ci, (h, w) in enumerate(zip(headers2, widths2), 1):
        cell = ws2.cell(hr, ci, h)
        cell.font = Font(name=FONT_NAME, size=10, bold=True, color='FFFFFF')
        cell.fill = BLUE_HEADER
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = THIN_BORDER
        ws2.column_dimensions[get_column_letter(ci)].width = w

    for idx, rec in enumerate(records):
        r = hr + 1 + idx
        vals2 = [
            rec['pair_id'], rec['selection_type'], rec['harm_subcategory'],
            rec['negative'], rec['neutral'],
            None, None, None, None, None, None, None, None, None, None,
        ]
        ws2.row_dimensions[r].height = estimate_height(vals2[:5], widths2[:5], min_h=38)
        for ci, (cname, val) in enumerate(zip(headers2, vals2), 1):
            cell = ws2.cell(r, ci, val)
            cell.font = Font(name=FONT_NAME, size=10, color='1F2937')
            cell.alignment = Alignment(
                horizontal='left' if cname in ('负面版本', '中性版本', '问题说明') else 'center',
                vertical='center',
                wrap_text=True,
            )
            cell.border = THIN_BORDER
            if ci >= 6:
                cell.fill = YELLOW_FILL

    last_r2 = hr + len(records)
    dv_1_7 = DataValidation(type='whole', operator='between', formula1=1, formula2=7, allow_blank=True)
    dv_0_1 = DataValidation(type='whole', operator='between', formula1=0, formula2=1, allow_blank=True)
    dv_0_2 = DataValidation(type='whole', operator='between', formula1=0, formula2=2, allow_blank=True)
    ws2.add_data_validation(dv_1_7)
    ws2.add_data_validation(dv_0_1)
    ws2.add_data_validation(dv_0_2)
    dv_1_7.add(f'F5:J{last_r2}')
    dv_0_1.add(f'K5:K{last_r2}')
    dv_0_2.add(f'L5:M{last_r2}')

    ws2.freeze_panes = 'D5'
    ws2.auto_filter.ref = f'A{hr}:{get_column_letter(len(headers2))}{last_r2}'

    xlsx_path.parent.mkdir(parents=True, exist_ok=True)
    pending = xlsx_path.with_name('.' + xlsx_path.stem + '.pending.xlsx')
    wb.save(pending)
    wb.close()
    pending.replace(xlsx_path)


def save_batch_outputs(records, batch_dir):
    care_dir = batch_dir / 'care'
    care_dir.mkdir(parents=True, exist_ok=True)
    for rec in records:
        write_json(care_dir / f"{rec['pair_id']}.json", rec)

    csv_path = batch_dir / '修订清单.csv'
    with csv_path.open('w', encoding='utf-8-sig', newline='') as fp:
        writer = csv.writer(fp)
        writer.writerow([
            '材料编号', '入选类型', '伤害子类别', '权威混淆', '圣洁混淆',
            '原负面版本', '修订后负面版本', '原中性版本', '修订后中性版本', '修改建议',
        ])
        for rec in records:
            writer.writerow([
                rec['pair_id'], rec['selection_type'], rec['harm_subcategory'],
                rec['authority_confound_round1'], rec['sanctity_confound_round1'],
                rec['original_negative'], rec['negative'],
                rec['original_neutral'], rec['neutral'],
                rec['revision_advice'],
            ])

    subcat_counts = Counter(r['harm_subcategory'] for r in records)
    type_counts = Counter(r['selection_type'] for r in records)
    batch_info = {
        'format_version': 3,
        'run_id': BATCH_ID,
        'created_utc': c.now(),
        'generation_mode': 'agent_direct_revision',
        'agent': {
            'name': 'Antigravity',
            'basis': '第一轮4名成员（gsc, lkx, lxy, wjy）评审定量筛选 + 具体批注与双重中性原则（Mickelberg et al., 2022）人工/AI直接精修',
            'api_called': False,
        },
        'source_run_id': '20261124_004',
        'selection_criteria': {
            '满足条件': '可用票数>=1 且 不采用票数<=1；可理解性均值>=6.0、自然性均值>=5.0、配对合理性均值>=5.0；明显专业证据不含“有”',
            '平衡补录': '针对满足条件项中“人的身体伤害”仅1条的子类别失衡，从原人类身体伤害未过线项中选取5条核心机制清晰的条目重构补录',
        },
        'counts': {
            'total': len(records),
            'by_selection_type': dict(type_counts),
            'by_harm_subcategory': dict(subcat_counts),
            'round1_authority_confound_flagged': sum(r['authority_confound_round1'] for r in records),
            'round1_sanctity_confound_flagged': sum(r['sanctity_confound_round1'] for r in records),
        },
        'aliases': {'moral-revision': [BATCH_ID]},
        'plans': {},
        'tasks': {},
        'generated': {
            'care_revised': {
                'run_id': BATCH_ID,
                'count': len(records),
                'items': [
                    {
                        'pair_id': r['pair_id'],
                        'selection_type': r['selection_type'],
                        'harm_subcategory': r['harm_subcategory'],
                        'file': f"material_preparation/results/morality_generation/{BATCH_ID}/care/{r['pair_id']}.json",
                    }
                    for r in records
                ],
            }
        },
    }
    write_json(batch_dir / '批次信息.json', batch_info)


def run(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--batch-dir',
        type=Path,
        default=c.ROOT / f'material_preparation/results/morality_generation/{BATCH_ID}',
    )
    parser.add_argument(
        '--excel',
        type=Path,
        default=c.ROOT / f'material_preparation/review/morality/round2/CARE_筛修与二轮候选表_{BATCH_ID}.xlsx',
    )
    args = parser.parse_args(argv)

    records = build_care_revisions()
    save_batch_outputs(records, args.batch_dir)
    export_care_workbook(records, args.excel)

    print(f'已完成 CARE 筛修批次：{args.batch_dir.relative_to(c.ROOT)}（共 {len(records)} 条）')
    print(f'已导出对照与复核表：{args.excel.relative_to(c.ROOT)}')
    print('入选类型分布：', dict(Counter(r['selection_type'] for r in records)))
    print('伤害子类别分布：', dict(Counter(r['harm_subcategory'] for r in records)))
    return 0


if __name__ == '__main__':
    import sys
    try:
        sys.exit(run())
    except Exception as err:
        print('失败：' + c.safe_error_message(err), file=sys.stderr)
        sys.exit(2)
