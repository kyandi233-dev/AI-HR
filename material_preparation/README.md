# Material preparation

人工审核从[review/README.md](review/README.md)进入。目录和当前审核文件名采用英文；材料正文、表头和说明保留中文。

## Current work

| 工作 | 入口 | 当前状态 |
|---|---|---|
| 道德一轮 | [review/morality/round1](review/morality/round1/) | 原始填写与汇总按轮次保留 |
| 道德二轮 | [moral_lxy.xlsx](review/morality/round2/moral_lxy.xlsx) | 仅保留lxy当前入口；34条CARE，W/X保留原v3，Y长版本、Z短版本各自配对差≤5；原评价及红字保留，无冻结窗口 |
| 道德三轮 | [moral_master.xlsx](review/morality/round3/moral_master.xlsx) | 当前v3提示词生成公平／欺骗50对；一份总表，负性／中性并排，七项评分＋结论／问题；内含评分与提示词说明 |
| 职业一轮 | [review/occupation/round1](review/occupation/round1/) | 四人独立的JD与简历一轮审核 |
| 软件开发二轮 | [software_developer_review.xlsx](review/occupation/round2/software_developer_review.xlsx) | 中等与低能力并排，各自评分；WritingRules直接展示撰写规则 |
| 职业选择与批准 | [occupation_selection.xlsx](review/occupation/occupation_selection.xlsx) | 70个候选职业，当前选择4个；批准列决定后续导入 |
| 一轮综合汇总 | [review_summary.xlsx](review/round1/review_summary.xlsx)、[review_notes.md](review/round1/review_notes.md) | 保留一轮结果，不移入笼统历史版本 |

道德二轮1可用、0不用，已有2需修改原样保留，原评价不自动视为v3评价。CARE仍保留在round2；公平／欺骗的新提示词试生成另放round3，不分成员。旧011批次五维度250项冻结输入保留；本次公平另用012批次，忠诚、权威、神圣、自由四维度仍待生成。

## Directory roles

| 目录 | 内容 |
|---|---|
| review/ | 按类型和round1／round2保存人工表；旧布局备份留在所属轮次的backups/ |
| prompts/ | 正式模板、candidates/待审稿、examples/六维度完整输入示例 |
| scripts/ | 常用程序、maintenance/维护工具、review_support/审核辅助代码 |
| results/ | 生成批次和修订记录；review_exports/机器收据，批次内review_notes/为TXT阅读附件 |
| sources/ | O*NET职业原始资料与MFV来源 |
| config/ | 生成、职业、人员及规则配置 |
| drafts/ | 一轮草稿：20份职业TXT、70份CARE配对JSON；不是最新修订稿入口 |
| approved/ | 已按用户指示导入CARE三版各34对及修订软件开发JD、四份简历；来源与适用范围见[approved/README.md](approved/README.md) |

软件开发修订正文位于results/occupation_generation/20261201_013/Software_Developers_15-1252.00/；CARE修订正文位于results/morality_generation/20261202_010/care/。原始批次内部既有文件名保留原样，便于核验记录。

用于本次exp2/3的最新CARE三版从二轮表X/Y/Z列导入approved/morality/care/nomal、long、shot；不能用010批次正文替代X列最新修改版。前三条CARE已完成exp2两项各60次评价，跨版本同输入复用；exp3暂停，完整方案和结果见[本轮CARE pilot](../docs/plans/care_20261202/plan.md)。

## Reading links

- 完整提示词统一位于prompts/examples/<foundation>.txt，规则阅读副本为prompts/morality_rules.txt。实际生成仍读取prompts/morality_pool.txt及config/morality_protocol.json，不在两处分别手改。
- 道德v3提示词位于prompts/candidates/morality_v3.txt，012批次按此稿实际调用deepseek-flash thinking；默认旧模板与旧版示例保留。三轮总表可跳转本批次规则及每条完整调用TXT。
- CARE逐条TXT修订记录位于010批次的review_notes/，从表中逐条修改建议打开。
- JD／简历候选提示词在prompts/candidates/，仍待审。当前软件开发两档仍各两段工作，中等40个月、低水平16个月；候选稿的两段／一段方案尚未用于改写材料。
- 旧道德评分表导出器、旧CARE同步器识别当前复制布局后停止重导出，避免覆盖结论、问题及标红。

运行规则见[运行指南](../docs/运行指南.md)，程序见[scripts/README.md](scripts/README.md)，移动映射见[material_layout.md](../docs/material_layout.md)。

2026-12-06：CARE两项exp2已完成全部34条、1350条有效评价。下一步暂用shot，34条全部保留；分歧见[合并表Review页](../experiments/exp_2_material_evaluation/results/summary/care.xlsx)。exp3仅准备小试输入输出预览，尚未调用。
