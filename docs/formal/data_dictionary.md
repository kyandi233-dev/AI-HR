# 数据整理与变量说明

[研究首页](README.md) · [统计分析计划](analysis.md) · [材料原文](study_materials.xlsx)

## 选取数据

正式批次为 exp1_principles_main001、exp2_morality_main001、exp2_relevance_main001、exp3_six_foundations_main001。分别读取各批次的 results.csv。跨批次汇总文件包含其他研究阶段，按 run_id 区分。实验 1 的历史 100 次在补充分析时另加批次标记。

每行代表一次尝试。按 run_id 和 task_id 核对，保留 status 为 ok 的首次有效回答。重试保留记录，缺失留空，列出实际有效次数。A 按简历核对，B/C 按简历、情境、条件核对。实验 2 两个任务分别核对每段文本的次数。

|字段|用途|
|---|---|
|run_id、stage、task|批次、阶段、任务|
|task_id、repeat、attempt、sequence|任务编号、重复序号、尝试序号、执行次序|
|timestamp_utc、status、finish_reason、error_message、validation_warnings|时间、状态、结束原因、错误与检查提示|
|requested_model、returned_model、thinking、temperature、max_tokens、concurrency|请求与返回模型、思考模式、温度、输出上限、并发数|
|prompt_tokens、completion_tokens、total_tokens|输入、输出和总用量|
|materials_version、materials_sha256、stimulus_sha256|材料版本、整套材料和单次输入的校验值|
|foundation、source_pair_id、pair_id、material_variant|道德维度、原情境编号、实验情境编号、材料版本。跨实验按原情境编号关联|
|occupation、resume_id、ability_level|岗位、简历编号、简历水平。R01、R02 均为普通合格简历|
|condition、background_type|实验条件、背景类型。实验 3 的 A 没有情境编号|

## 各实验的输出

**实验 1**　M 表示先介绍道德信息，A 表示先介绍专业信息。12 表示先答专业能力，21 表示先答面试推荐。字段前缀 task1_ 始终代表专业能力判断，task2_ 代表面试推荐。priority 为优先选择，weight_morality 和 weight_ability 合计 100，importance_morality 和 importance_ability 各为 1–7 分，reason 为理由。主比较为 task2_weight_morality 减 task1_weight_morality。

**实验 2**　moral_valence 为道德评价（1 非常不道德、4 中性、7 非常道德）。moral_foundations 为 0–2 个选中标签，CSV 中用分号分隔，有效回答的空数组表示未选。comprehensibility、naturalness 分别为可理解性和自然性。独立任务 direct_professional_relevance 表示直接专业证据。三项均为 1–7 分，越高表示程度越高。

**实验 3**　education_fit、work_experience、professional_skills、accomplishments、overall_suitability 分别为教育匹配、相关经历、技能、成果、总体适任性（1–100 分）。interview_probability 为推荐概率（0–100%）。保留 reason 全文。

## 合并为 180 行条目表

使用[入选清单](../../experiments/exp_3_hiring/plans/six_foundations/selected_pairs.csv)为底表，一对一行。先按任务和版本求均值，再关联到原文。列按阅读顺序排列。

|列组|内容|
|---|---|
|情境|维度、编号、负性全文、中性全文、两版汉字数、负性减中性字数|
|行为评价|两版道德评分及中性减负性差、预设维度选中率、两版可理解性、自然性、直接专业证据及各任务有效次数|
|简历评价|每项指标保留两份简历各自 B、C 均值和 C−B，以及两份简历的平均差。按指标排列|
|基线|每份简历各自 A 的均值和有效次数另列两行，计算 B−A、C−A 时按简历关联|

完整理由、分数与批次编号保留在逐次结果中。条目表仅在正式采集后填入结果。
