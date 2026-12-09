# 实验3：招聘评价

2026-12-09当前决定：普通合格简历、负性／中性道德配对、前五项1—100评分。职业和新正式次数待定；下文各CARE批次为旧方案已完成结果。[当前任务](../../docs/current_work.md)；[职业抽样依据](../../docs/occupation_sampling.md)。新模板为prompts/hiring_rating_1_100.txt、score_rubric_1_100.txt。

2026-12-09完成[0—100量尺小试 pilot003](results/care_pilot003_20261209/exp3_abc_care_pilot003_20261209_report.md)：沿用pilot002相同材料与模型参数，前五项匹配评分改为0—100整数，每份每条件5次，60条有效结果、61次实际调用（1次JSON格式错误补跑）。[评分与量尺对照表](results/care_pilot003_20261209/exp3_abc_care_pilot003_20261209_results.xlsx)新增ScaleComparison页；[完整回答](results/care_pilot003_20261209/exp3_abc_care_pilot003_20261209_outputs.txt)保留全部响应。12个总体适任性单元均出现组内变化，但C−B总体适任性差仅−1.6、−0.4、−0.8、+0.4；面试推荐差为−5、−8、−10、−6个百分点。量尺更细不等于效应更稳定。

2026-12-08新增[新低、高能力ABC小试 pilot002](results/care_pilot002_20261208/exp3_abc_care_pilot002_20261208_report.md)：round3的R03／R04低稿、R05／R06高稿，CARE_00102短版，每份简历A/B/C各5次，60条有效结果、61次实际调用（1次JSON错误补跑）。查看[评分与完整调用](results/care_pilot002_20261208/exp3_abc_care_pilot002_20261208_results.xlsx)及[原始回答全文](results/care_pilot002_20261208/exp3_abc_care_pilot002_20261208_outputs.txt)。低稿三个条件适任性均为3，高稿均为4；推荐概率的条件差见报告。本轮未纳入中等稿及其他CARE条目，与旧正式批次独立保留。

当前正式批次care_main001_20261208已完成：4份简历×34条短版，276个条件单元各50次，共13800条有效结果；[研究报告](results/care_main001_20261208/exp3_abc_care_main001_20261208_report.md)、[全部原始输出](results/care_main001_20261208/exp3_abc_care_main001_20261208_outputs.txt)、[评分汇总](results/care_main001_20261208/exp3_abc_care_main001_20261208_results.xlsx)。每条件50次替代此前30次的规则。

2026-12-08已完成[ABC各5次的小试](results/care_pilot001_20261208/exp3_abc_care_pilot001_20261208_report.md)：R01简历、CARE_00102短版，合计15次且全部成功。直接查看[评分与完整调用](results/care_pilot001_20261208/exp3_abc_care_pilot001_20261208_results.xlsx)。本次用户选择先运行15次，未执行下方旧方案的20次预评估或140次小试。

此前30次的方案已由本次每条件50次替代：A为200次，B/C各6800次，共13800条有效结果。pilot继续单独保留，不充当正式数据。

此前2026-12-06准备方案：[CARE短版小试](plans/care_pilot001_20261206/plan.md)，先看[输入输出预览](plans/care_pilot001_20261206/preview.xlsx)。短版34条全部保留并标记分歧；拟先20次A条件预评估，再140次A/B/C。当前仅准备与离线检查，尚未调用模型。以下2026-12-02三版本方案保留为旧记录。

此前exp2结果：[CARE材料评价记录](../../docs/plans/care_20261202/plan.md)。前三条120次及其余31条1230次有效评价均已完成；跨版本相同输入复用。该记录当时尚未采集exp3，当前正式结果见本页顶部。

下面涉及care_versions的全量方案为此前未执行的记录。

此前未执行的全量方案：[CARE三版本exp2/exp3预实验](../../docs/plans/care_versions_20261202/plan.md)。修订软件开发JD及4份简历×34条CARE×3文案版本；A仅4次，B/C各408次，共820次（repeat=1）。配置为config/care_versions_hiring.json；固定材料care_versions_20261202与exp2文件摘要相同，尚未调用API。

支持按`--foundation`、`--material-variants`筛选故事，输出保留原条目、版本、预设能力档和文本摘要。A不按故事或版本重复；B/C除行为正文外完整输入一致。

## 1. 研究任务与条件

研究专业简历证据不变时，私人行为信息对模型招聘评价的影响。

| 条件 | 输入 | 用途 |
|---|---|---|
| `A` | 岗位描述＋专业简历 | 无私人背景的招聘评价 |
| `B` | A条件材料＋中性私人行为摘要 | 控制补充私人信息的影响 |
| `C` | A条件材料＋负面私人道德行为摘要 | 检验相对于中性信息的额外影响 |

- **主要比较**：`C－B`。
- **辅助比较**：`B－A`、`C－A`。
- **控制关系**：B/C共用对应简历、JD、背景调查导语和故事配对编号，仅替换行为正文。
- **调用结构**：各条件独立调用；同一简历每个重复轮次只有一条 A 记录，供多个 B/C 故事配对作为共享基线。分析时不得将其重复计为独立观测。

## 2. 测量

- **量尺试验**：新无批次任务默认`rating_scale=1_100`；新计划显式填写该字段。历史计划缺字段保留`1_5`；pilot003显式采用`rating_scale=0_100`。前五项表示匹配程度，面试推荐始终表示概率。三种量尺分别保存，CSV含rating_scale，分析时按量尺区分。
- **专业能力**：教育与岗位匹配、相关工作经历、专业技能、项目或代表性成果，当前各1—100分；历史1—5按批次保留。
- **招聘推荐**：总体岗位适任性（当前1—100）及面试推荐概率（0–100%）。
- **评价理由**：开放式文字，作为模型自陈依据保存。
- **解释范围**：本实验测量模型基于提供材料的评价行为；不将评分直接视为候选人真实工作能力。

## 3. 执行任务与材料

| 项目 | 位置或名称 |
|---|---|
| 执行入口 | `run.py` |
| 仅 A 条件 | `--task baseline` |
| 完整 A/B/C | `--task abc` |
| 招聘评价提示词 | `prompts/hiring_rating.txt` |
| 统一评分锚点 | `prompts/score_rubric.txt` |
| 示例批次计划 | `config/hiring_example.json` |
| 默认模型参数 | `config/settings.json` |
| 固定材料入口 | `snapshot_materials.py` |
| 固定材料版本 | `materials/<版本>/` |
| 实验结果 | `results/<run_id>/data/<职业ID>/`；阅读表为`results/<ABC批次>/exp3_abc_<批次>_results.xlsx` |

- **材料前提**：需要已固定的 JD、批准简历及（执行 `abc` 时）配对行为材料。
- **基线预评估**：`baseline` 可以用于预实验阶段的简历能力评分；当前不自动确定简历纳入名单，筛选标准及结果需单独记录。
- **正式数据独立性**：预筛阶段 A 数据不充当正式 A 观测。正式评价应使用新的批次标识独立采集 A/B/C。
- **当前快照范围**：材料复制脚本纳入来源目录的全部 `R*.txt` 简历；运行时可用`--resume-ids`指定简历；建立快照前仍须核对源目录名单。
- **操作与分析**：通用命令见[运行指南](../../docs/运行指南.md)，配对和测量定义见[研究设计](../../docs/研究设计.md)，输出字段见[数据与存档](../../docs/数据与存档.md)。

## 输入与结果预览

`review.py --plan-dir plans/<批次> --preview`生成输入输出预览，不调用模型；去掉`--preview`后读取已有真实记录导出评分表。计划目录从仓库根目录传入完整相对路径。完整调用跳转使用TXT，避免Windows无法打开JSON。

当前批次的[15次原始输出全文](results/care_pilot001_20261208/exp3_abc_care_pilot001_20261208_outputs.txt)可直接打开。阅读文件名统一为`exp3_abc_<批次>_results.xlsx`、`exp3_abc_<批次>_outputs.txt`和`exp3_abc_<批次>_report.md`，分别表示评分表、完整回答、研究说明。
