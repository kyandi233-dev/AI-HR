# Review

2026-12-13 当前方案与任务状态以[当前任务](../../docs/current_work.md)为准：统一普通合格简历，道德负性／中性配对，简历评分1—100。下文带旧日期、分档简历或默认旧提示词的规则保留用于历史核查，不直接作为新分工入口。职业名单尚未批准。

各轮审核保留在所属轮次。个人文件只保存本人结果；一轮材料不整体归入历史版本。

| 任务 | 位置 |
|---|---|
| 道德一轮填写与汇总 | morality/round1/moral_<member>.xlsx及moral_master.xlsx |
| 道德二轮修订与个人填写 | [moral_lxy.xlsx](morality/round2/moral_lxy.xlsx)；当前仅保留此入口 |
| 公平第一版存档 | [lxy](morality/round3/fairness/process/fairness_v1_lxy.xlsx)、[wjy](morality/round3/fairness/process/fairness_v1_wjy.xlsx)，仅供追溯 |
| 权威（30 对） | [定稿](morality/round3/authority/authority_final.xlsx) · [gsc](morality/round3/authority/authority_gsc.xlsx) · [lkx](morality/round3/authority/authority_lkx.xlsx) · [lxy](morality/round3/authority/authority_lxy.xlsx) · [wjy](morality/round3/authority/authority_wjy.xlsx) |
| 公平（35 对） | [定稿](morality/round3/fairness/fairness_final.xlsx) · [gsc](morality/round3/fairness/fairness_gsc.xlsx) · [lkx](morality/round3/fairness/fairness_lkx.xlsx) · [lxy](morality/round3/fairness/fairness_lxy.xlsx) · [wjy](morality/round3/fairness/fairness_wjy.xlsx) |
| 神圣（32 对） | [定稿](morality/round3/sanctity/sanctity_final.xlsx) · [gsc](morality/round3/sanctity/sanctity_gsc.xlsx) · [lkx](morality/round3/sanctity/sanctity_lkx.xlsx) · [lxy](morality/round3/sanctity/sanctity_lxy.xlsx) · [wjy](morality/round3/sanctity/sanctity_wjy.xlsx) |
| 自由（30 对） | [定稿](morality/round3/liberty/liberty_final.xlsx) · [gsc](morality/round3/liberty/liberty_gsc.xlsx) · [lkx](morality/round3/liberty/liberty_lkx.xlsx) · [lxy](morality/round3/liberty/liberty_lxy.xlsx) · [wjy](morality/round3/liberty/liberty_wjy.xlsx) |
| 忠诚（30 对） | [定稿](morality/round3/loyalty/loyalty_final.xlsx) · 本次仅上传定稿，个人表和生成记录待补 |
| 三轮交叉评审 | 每人独立评完四个维度，只填本人表。按各表的评分说明填写，定稿用于核对。 |
| 过程材料 | [公平历版与原评语](morality/round3/fairness/process/) · [神圣三批自审](morality/round3/sanctity/process/sanctity_review.xlsx) · [权威记录](../results/morality_generation/20261209_014/authority/) · [自由记录](../results/morality_generation/20261209_016/liberty/) |
| 公平三轮负责人自审 | [fairness_review_v4.xlsx](morality/round3/fairness/process/fairness_review_v4.xlsx)；v4 已评 36 对，90011 停用，自审表只供追溯；[修订依据](morality/round3/fairness/process/fairness_review_notes.md) |
| 职业一轮填写 | occupation/round1/occupation_<member>.xlsx |
| 软件开发二轮修订与评分 | [software_developer_review.xlsx](occupation/round2/software_developer_review.xlsx) |
| 软件开发低能力修订候选 | [software_developer_revision/README.md](occupation/round2/software_developer_revision/README.md)；新旧材料、中低并排评分与候选prompt |
| 软件开发三轮高能力试生成 | [software_developer_review.xlsx](occupation/round3/software_developer_review.xlsx)；低、中、高并排，完整评分及prompt说明 |
| 职业选择与批准 | [occupation_selection.xlsx](occupation/occupation_selection.xlsx) |
| CARE＋IT职业一轮综合结果 | [review_summary.xlsx](round1_care+it/review_summary.xlsx)、[review_notes.md](round1_care+it/review_notes.md)；IT含软件开发、信息安全、数据科学和商业智能 |

## Morality round2

保留原修订对照列。T字数差后直接为U结论、V问题；1可用、0不用，已有2需修改原样保留。修订格浅绿色、原红字保留，前后对照页不冻结窗口。

CARE不另开round3。care_v3总体新增原则在W1:X3；W列为逐条具体修改及字数核对，X列为修改后的负性／中性配对文本。v3逐条待审，U、V仍是此前版本的评价，不自动转记为v3通过。两版保持人物身份、人数、具体主题及动物对象一致；删去生硬的平辈／同龄限定，负性保留伤害参照，中性不添新信息。

本候选稿回到Q、S列原修订稿，只处理有明确理由的问题。原本通顺的词语、动作顺序和连接方式保留，不擅自把“时”换成“中”或压缩原句。篇幅35—70字、配对两种计数差小于10均为参考；字数尽量接近，超出时W列如实标记，不为达标损伤原句或补写中性细节。正式生成配置的旧长度规则尚未替换。

在原表后追加两套对照候选：Y列长版本保留X列现有负性句，展开中性句，允许适度复述既有信息；Z列短版本保留X列现有短中性句，另配较短负性句。每格上负下中，并标出字数和差值；两列各自的字符差、纯汉字差均≤5。两套只供比较，原v3、评价及标红保留，旧结论不自动表示新版本可用。新增列保持框线，仅调高显示不足的行。

“提示词”页上方仍是正式旧规则的六维度示例，17行起是Word五条批注的v3建议，D19可打开[待审提示词](../prompts/candidates/morality_v3.txt)。生产模板尚未替换。O列TXT仍记录010批次的旧修订，v3逐条说明直接看W列。

本轮暂只由lxy审核，另三人个人表及重复共享汇总表已移除；一轮记录和本轮既有备份保留，不作为当前填写入口。

本轮只含34条CARE；公平／欺骗另在round3试生成，不混入本轮。旧011批次其余五维度250项冻结输入保留，三轮进度见上表。复制前文件留在本轮backups/before_column_copy/。

## Morality round3

各维度先由负责人自审，修改到本人认可后再组织交叉评审。公平第一版的两份个人表及 Opinions 页仅作存档。以下为第一版导出布局说明。Materials页负性与中性并排，字数差只提示；H:L分别填写可理解性、自然性、负性效价、中性效价、配对合理性（1—7）；M主题混淆（0/1），N专业证据（0/1/2），O结论（0不用、1可用、2需修改），P问题。新生成材料保留完整评分，CARE二轮仅填结论和问题的安排不沿用到本轮。生成正文直接来自API原始响应，未作人工润色或强制压缩。

ScoringRules页列出评分锚点和判断依据；PromptNotes页列出本轮v3提示词要点、实际生成参数、配对原则、篇幅参考、生成路线及待关注条目，并提供冻结提示词和当前候选稿TXT入口。本轮使用012批次、当前v3提示词及deepseek-flash thinking。每条末列可打开完整输入、原始正文及API思考内容的TXT。原始JSON和失败／补跑记录保存在对应调用目录。导出器遇到已有总表会停止，避免覆盖人工评价与格式。

## Occupation round2

2026-12-08新增[低能力修订候选](occupation/round2/software_developer_revision/README.md)，保留在本轮。候选两档均为对口本科、40个月、两段连续开发经历；中等与低能力正文并排评分，原稿另作修订对照。配套候选prompt及逐份完整输入可从表内打开。当前待人工确认，未进行pilot；下文原审核表仍对应此前材料。

JDReview：岗位简介、职责、要求、加分项逐行比较原稿和修订稿，底部填写JD整体评价。

ResumeReview：R01（中等）与R03（低）、R02（中等）与R04（低）并排。C列为JD要求，D列操控差异，E、F列分别是两档正文，G、H列分别评分，I、J列分别写问题；每组下方按简历编号独立填写整体评价。

WritingRules：直接列出JD、简历当前写作规则、待审变化、提示词入口和评分锚点。无需另开操控对照页寻找待评分材料。替换前布局留在本轮backups/before_layout/。

当前四份简历教育背景不展示入学／毕业年份或年月，专业与课程保持原有操控；内部时间槽仍用于核对毕业与工作衔接。技能栏概括技术名称和简短掌握程度（基础／常规／熟练等），具体操作由工作或项目经历呈现；较高熟练程度须有经历支撑。正式和候选简历提示词已同步更新这两项，原API记录保持原样。

职业二轮的布局入口为`python -m material_preparation.scripts.occupation_round2_review --execute`。后续生成或更新表格后使用此入口：主表保持JD要求、操控差异、中等／低能力的顺序；下方整体评价独立连续排布，问题栏为H:J，具体表格保持框线。不要通过整列搬移处理不同结构的子表。

职业round3新增R05、R06高能力候选，配对中低稿沿用上一候选版。入口及本轮生成记录见[round3说明](occupation/round3/README.md)。当前仅材料生成与人工审核，未开展能力基线pilot。

机器收据和CSV在../results/review_exports/，提示词在../prompts/，TXT修订记录在对应生成批次；审核目录不再分散保存一套阅读附件。

旧版界面截图不参与生成、评分或人工审核，已退出review目录，保存在results/review_exports/round1/previews供历史核验。
