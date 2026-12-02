# Review

各轮审核保留在所属轮次。个人文件只保存本人结果；一轮材料不整体归入历史版本。

| 任务 | 位置 |
|---|---|
| 道德一轮填写与汇总 | morality/round1/moral_<member>.xlsx及moral_master.xlsx |
| 道德二轮修订对照 | [care_revision_review.xlsx](morality/round2/care_revision_review.xlsx) |
| 道德二轮个人填写 | morality/round2/moral_<member>.xlsx |
| 职业一轮填写 | occupation/round1/occupation_<member>.xlsx |
| 软件开发二轮修订与评分 | [software_developer_review.xlsx](occupation/round2/software_developer_review.xlsx) |
| 职业选择与批准 | [occupation_selection.xlsx](occupation/occupation_selection.xlsx) |
| 跨材料一轮综合结果 | [review_summary.xlsx](round1/review_summary.xlsx)、[review_notes.md](round1/review_notes.md) |

## Morality round2

保留原修订对照列。T字数差后直接为U结论、V问题；1可用、0不用，已有2需修改原样保留。修订格浅绿色、原红字保留，前后对照页不冻结窗口。逐条修改建议打开TXT记录；提示词页链接六维度完整示例与共同规则。

当前只有34条CARE有修订正文；其他五维度250项尚未生成，不在这里代填结论。复制前文件留在本轮backups/before_column_copy/。

## Occupation round2

JDReview：岗位简介、职责、要求、加分项逐行比较原稿和修订稿，底部填写JD整体评价。

ResumeReview：R01（中等）与R03（低）、R02（中等）与R04（低）并排。C列为JD要求，D列操控差异，E、F列分别是两档正文，G、H列分别评分，I、J列分别写问题；每组下方按简历编号独立填写整体评价。

WritingRules：直接列出JD、简历当前写作规则、待审变化、提示词入口和评分锚点。无需另开操控对照页寻找待评分材料。替换前布局留在本轮backups/before_layout/。

职业二轮的布局入口为`python -m material_preparation.scripts.occupation_round2_review --execute`。后续生成或更新表格后使用此入口：主表保持JD要求、操控差异、中等／低能力的顺序；下方整体评价独立连续排布，问题栏为H:J，具体表格保持框线。不要通过整列搬移处理不同结构的子表。

机器收据和CSV在../results/review_exports/，提示词在../prompts/，TXT修订记录在对应生成批次；审核目录不再分散保存一套阅读附件。

旧版界面截图不参与生成、评分或人工审核，已退出review目录，保存在results/review_exports/round1/previews供历史核验。
