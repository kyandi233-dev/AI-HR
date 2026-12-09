# Material preparation

当前研究方案、分工命令与未完成项见[当前任务](../docs/current_work.md)，职业选择依据见[职业抽样](../docs/occupation_sampling.md)。

| 工作 | 当前入口与状态 |
|---|---|
| 职业来源 | sources/occupations/；70职业、23大类，67有详细任务资料；[只读盘点程序](scripts/occupation_inventory.py) |
| 旧职业选择 | [occupation_selection.xlsx](review/occupation/occupation_selection.xlsx)；旧4个计算机相关试点，不代表新名单获批 |
| 当前JD模板 | [jd.txt](prompts/jd.txt)；按职业基本要求生成，无统一五年门槛 |
| 当前普通合格简历 | [resume_neutral.txt](prompts/resume_neutral.txt)＋[履历配置模板](config/resume_neutral_template.json)；需选职业并填写核对后使用 |
| 道德四维度分工 | [team配置目录](config/team/)；v3配对提示词；各50项候选，保留约30对后送审，尚未生成 |
| CARE二轮 | [moral_lxy.xlsx](review/morality/round2/moral_lxy.xlsx)，34对及长短候选、原评价与红字 |
| 公平三轮 | [lxy](review/morality/round3/moral_master_lxy.xlsx)、[wjy](review/morality/round3/moral_master_wjy.xlsx)；已有50对，实际人工评价看原表 |
| 职业历史审核 | [round1](review/occupation/round1/)、[软件开发round2](review/occupation/round2/software_developer_review.xlsx)、[round3](review/occupation/round3/software_developer_review.xlsx) |
| CARE＋IT职业一轮综合意见 | [review_summary.xlsx](review/round1_care+it/review_summary.xlsx)、[review_notes.md](review/round1_care+it/review_notes.md) |

目录和文件名用英文，正文与表头用中文。sources保留原始依据；results保留生成请求与原始输出；drafts保留原稿；review按类型和轮次保留人工修订与评价；approved是既有导入材料，不能自动当作新普通合格方案已批准。

新程序入口默认预览，--execute才调用API。旧medium／low履历配置和旧批次仍保留用于核查；实际执行新方案时使用neutral职业履历配置。所有人工表的内容、颜色、框线保持原样，不调用旧导出器覆盖。
