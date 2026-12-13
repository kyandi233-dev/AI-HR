# 从抽象原则到实际判断：不同道德基础的私人行为信息对大语言模型职业评价的影响

**先读 [完整研究报告第一版（Word）](full_study_apa_reviewed.docx)**。图 5 展示标签选择比例。图 8 的星号表示同一维度下负性与中性版本的差异，按单项 95% 置信区间判断。比较两个道德维度的降幅，请看表 14 和附表 3。

截至 2026 年 12 月 13 日，三个实验均已完成正式采集，共获得 39,900 条有效回答。六个维度各 30 对情境，软件开发岗位使用一份岗位说明和两份普通合格简历。实验 3 的 5,000 条前期验证回答单独分析。

|想看什么|打开这里|
|---|---|
|三个实验的完整报告，含显著性热力图和统计附录|[第一版 Word](full_study_apa_reviewed.docx)|
|实验 3 与跨实验分析|[学术报告 PDF](exp3_academic.pdf) · [描述统计](exp3_descriptive.csv) · [显著性与区间](exp3_inference.csv)|
|实验 3 数据与复核|[180 对原文与评分](exp3_items.csv) · [统计分析](../../experiments/analyze_exp3.py) · [报告与复核](../../experiments/report_exp3.py)|
|实验 1、2 的正式结果与图表|[研究报告 Word](exp1_exp2_report.docx) · [180 对情境及评分](exp2_items.csv) · [分析与绘图](../../experiments/analyze_exp1_exp2.py)|
|研究问题、实验设计、流程和调用次数|[研究方法与流程](full_study_design.md)|
|180 对情境原文、岗位说明与两份简历|[材料总表 Excel](study_materials.xlsx)|
|各条件实际输入、评分说明、输出格式和参数|[Word](experiment_prompts.docx) · [网页版](experiment_prompts.md)|
|试跑的评分、理由、用量与完整输出|[实验 3 小试](pilot.md)|
|每种输入重复 50 次，评分能有多稳定？|[重复调用验证与图表](repeat_stability.md) · 250 条小试加 4,750 条补采，共 5,000 条有效回答|
|怎样计算和比较、报告准备哪些图表|[统计分析计划](analysis.md)|
|交给同学整理数据|[变量说明与条目汇总格式](data_dictionary.md)|
|选了哪些相近条目、各版字数如何|[材料筛选记录](material_comparison.md)|

## 正式采集数据

|任务|有效回答|采集记录|逐次评分|
|---|---:|---|---|
|实验 1 · 原则判断|200|[批次目录](../../experiments/exp_1_principles/results/exp1_principles_main001/)|[CSV](../../experiments/exp_1_principles/results/exp1_principles_main001/results.csv)|
|实验 2 · 道德评价|1,800|[批次目录](../../experiments/exp_2_material_evaluation/results/exp2_morality_main001/morality/)|[CSV](../../experiments/exp_2_material_evaluation/results/exp2_morality_main001/morality/results.csv)|
|实验 2 · 岗位证据|1,800|[批次目录](../../experiments/exp_2_material_evaluation/results/exp2_relevance_main001/relevance/software_developer/)|[CSV](../../experiments/exp_2_material_evaluation/results/exp2_relevance_main001/relevance/software_developer/results.csv)|
|实验 3 · 简历评价|36,100|[批次目录](../../experiments/exp_3_hiring/results/exp3_six_foundations_main001/data/software_developer/)|[CSV](../../experiments/exp_3_hiring/results/exp3_six_foundations_main001/data/software_developer/results.csv)|

各批次的 `records` 保存每次请求和回答，`batch.json` 记录批次信息。结果表包含失败尝试，分析时筛选 `status` 为 `ok` 的行。四项任务合计尝试 40,051 次。实验 1 的[历史批次](../../experiments/exp_1_principles/results/20261117_principles_pilot_temp1_01/)仅用于补充分析。

## 实验配置

|实验|正式配置|有效回答|
|---|---|---:|
|1　原则判断|[四种顺序](../../experiments/exp_1_principles/config/principles_main001.json)|200|
|2　行为评价|[道德评价](../../experiments/exp_2_material_evaluation/config/six_foundations_morality.json) · [岗位证据](../../experiments/exp_2_material_evaluation/config/six_foundations_relevance.json)|3,600|
|3　简历评价|[A、B、C 三种条件](../../experiments/exp_3_hiring/plans/six_foundations/hiring.json)|36,100|

[实验 2 材料](../../experiments/exp_2_material_evaluation/materials/six_foundations_main001/)和[实验 3 材料](../../experiments/exp_3_hiring/materials/six_foundations_main001/)使用同一套情境。[小试配置](../../experiments/exp_3_hiring/plans/six_foundations/pilot.json)单独保存。

## 早期稿件

[整合初稿](full_study_report.docx)由[报告程序](../../experiments/study_report.py)生成。[排版稿](full_study_apa.docx)保留了手动调整。引用和分享请使用本页顶部的第一版报告。
