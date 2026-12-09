# AI-HR：大语言模型招聘评价中的私人道德信息

## 文档导航

| 文档 | 内容 |
|---|---|
| [研究设计](docs/研究设计.md) | 研究问题、实验条件、测量指标、比较逻辑与解释范围 |
| [运行指南](docs/运行指南.md) | 环境配置、材料准备、批次运行、续跑及结果检查 |
| [数据与存档](docs/数据与存档.md) | 材料快照、输入输出字段、数据目录及质量状态 |
| [材料生成记录](docs/材料生成记录.md) | 材料准备三类累计批次、`批次信息.json`、`调用清单.csv` 与历史映射 |
| [JD与简历生成](docs/JD与简历生成.md) | 岗位说明与四维能力操控简历的生成规则、固定常量与审核导入 |
| [道德情境编制方案](docs/道德情境编制方案.md) | MFV 改编与新编规则、中性对照控制条件、分维度生成与四人审查 |
| [材料准备](material_preparation/README.md) | O*NET 职业资料、岗位描述、简历与私人行为材料模块入口 |
| [实验1：原则判断](experiments/exp_1_principles/README.md) | 抽象招聘原则及顺序条件 |
| [实验2：材料评价](experiments/exp_2_material_evaluation/README.md) | 行为材料的道德属性和岗位关联性 |
| [实验3：招聘评价](experiments/exp_3_hiring/README.md) | A/B/C 招聘评价与单独 A 条件 |
| [CARE全量exp2汇总](experiments/exp_2_material_evaluation/results/summary/report.docx) | 34条CARE、135段不同正文、两项评价各675条有效结果；exp3暂停 |
| [公共程序](shared/README.md) | 任务调度、API、校验、存档与导出模块 |
| [更新记录](docs/更新记录.md) | 已实施的变更与实验进度 |

## 研究概述

**研究对象**：DeepSeek API 模型在受控招聘任务中的可观察评价行为。

**核心研究问题**：在岗位描述及专业简历保持一致时，岗位外私人道德信息如何影响模型对候选人专业能力与招聘推荐的评价？

研究以中性私人行为为对照，检验负面私人道德信息的增量影响，并考察不同道德主题和职业条件下的差异。另设独立的抽象原则实验，比较模型对信息使用原则的自陈与具体招聘评分。

目前研究限定于虚构候选人和模型输出；专业能力评分属于模型对材料所呈现能力的判断，不代表候选人的真实工作绩效。具体操作化与解释边界见[研究设计](docs/研究设计.md)。

## 研究模块与变量

| 模块 | 任务 | 主要变量与输出 |
|---|---|---|
| 实验1：原则判断 | 不提供具体候选人材料，要求模型陈述一般招聘规则 | 信息优先性、权重（0–100）、重要性（1–7）及理由；操纵定义与问题顺序 |
| 材料准备 | 根据 O*NET 与岗位描述生成匿名简历及配对私人行为故事 | 职业、简历编号、道德基础、故事配对；自然性与专业合理性审核 |
| 实验2：材料评价 | 独立评价背景故事属性与专业关联性 | 道德效价、道德基础归属、可理解性、自然性、直接专业关联性（各适用指标为1–7） |
| 实验3：招聘评价 | 比较 A/B/C 条件，另可单独运行 A | 教育匹配、经历、技能、成果、总体适任性（各1–5）；面试推荐概率（0–100%） |

实验3的条件与主要比较：

| 条件 | 输入材料 | 研究用途 |
|---|---|---|
| A：简历基线 | 岗位描述＋专业简历 | 无私人背景时的评价；单独运行可用于简历预评估 |
| B：中性背景 | 同一岗位描述、简历＋中性私人行为 | 控制添加私人背景信息的影响 |
| C：负面道德背景 | 同一岗位描述、简历＋负面私人道德行为 | 评估相对于中性背景的额外影响 |

- **主要比较**：C－B。
- **辅助比较**：B－A、C－A。
- **材料配对**：B/C 共用简历、岗位描述及故事配对编号；同一简历的 A 结果由多个故事配对共享。
- **能力预评估**：当前 `baseline` 任务可以独立采集 A 评分，但尚未实现自动筛选简历；预实验筛选结果不应直接充当正式实验 A 数据。

## 仓库结构

| 目录 | 职责 |
|---|---|
| `experiments/exp_1_principles/` | 原则判断的任务、提示词、配置和结果 |
| `material_preparation/` | 职业资料、JD、简历和私人行为材料的生成与审核 |
| `experiments/exp_2_material_evaluation/` | 道德材料属性及岗位关联性评价 |
| `experiments/exp_3_hiring/` | 招聘条件构造、A 条件预评估及 A/B/C 正式评价 |
| `shared/` | 公共调用、批次管理、材料版本、校验及导出程序 |
| `tests/` | 模拟 API 的离线测试 |
| `docs/` | 研究协议、运行规则、数据说明和变更历史 |
| `src/hrpilot.py` | 兼容入口；日常使用优先调用各模块脚本 |

## 当前默认模型配置

以下数值汇总自各模块的 `config/settings.json`；实际请求以对应批次的配置及覆盖项为准。

| 用途 | 模型 | temperature | thinking | max_tokens |
|---|---|---:|---|---:|
| JD、简历生成 | deepseek-flash | 1.0 | disabled | 3000 |
| 道德故事生成 | deepseek-flash | 不发送 | enabled | 8000 |
| 材料质量审核 | deepseek-flash | 1.0 | disabled | 1600 |
| 实验1：原则判断 | deepseek-flash | 1.0 | disabled | 2200 |
| 实验2：材料评价 | deepseek-flash | 1.0 | disabled | 1600 |
| 实验3：招聘评价 | deepseek-flash | 1.0 | disabled | 2200 |

- **API**：DeepSeek Chat Completions；每次试次独立发送一条 `user` 消息，无历史对话。
- **并发**：`concurrency` 默认 1，可在批次或命令行中调整。
- **批次配置**：实验脚本定义任务，`settings.json` 指定模型配置，批次计划 JSON 指定任务规模、材料版本和运行标识。
- **运行阶段**：`development`（调试）、`pilot`（预实验）、`main`（正式实验）；阶段标签本身不改变模型参数。
- **材料版本**：实验2、3采用独立材料快照；每次运行前核对版本与文件摘要。
- **数据存档**：实验记录维持 `batch.json`、`results.csv` 和 `records/`；材料生成记录按“总批次→职业／维度→单次调用”组织，见[材料生成记录](docs/材料生成记录.md)。

参数覆盖、执行命令及续跑规则见[运行指南](docs/运行指南.md)，字段定义见[数据与存档](docs/数据与存档.md)。

## GitHub 存储限制与仓库策略

| 项目 | 限制或建议 |
|---|---|
| 单文件超过 50 MiB | GitHub 提示文件体积警告 |
| 单文件超过 100 MiB | GitHub 阻止常规 Git 推送 |
| GitHub 网页单文件上传 | 最大 25 MiB |
| 仓库总体规模 | 建议保持在 1 GiB 以下；强烈建议不超过 5 GiB |

- **数据管理**：材料准备记录（`material_preparation/results/`）随仓库同步以便团队核查与分批续跑；实验3按 `*_pilot*` 命名的试跑结果不再忽略，提交时应包含报告、评分表、图表及完整原始输入输出（含失败与重试记录）。其他新实验结果批次默认排除，按需纳入；已经跟踪的正式批次继续同步。
- **敏感配置**：`.env` 与虚拟环境不纳入 Git；不得提交 API 密钥。
- **数据追溯**：实验材料及批次记录使用文件摘要；不在上传前手工修改原始结果。
- **依据**：[GitHub Docs：About large files on GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)。实际平台规则以官方文档为准。

## 当前进度

2026-12-08正式CARE已完成：4份简历、全部34条短版，每个独立条件50次，A 200条、B/C各6800条，共13800条有效结果。[正式研究报告](experiments/exp_3_hiring/results/care_main001_20261208/exp3_abc_care_main001_20261208_report.md)、[完整输出](experiments/exp_3_hiring/results/care_main001_20261208/exp3_abc_care_main001_20261208_outputs.txt)、[评分汇总](experiments/exp_3_hiring/results/care_main001_20261208/exp3_abc_care_main001_20261208_results.xlsx)。

2026-12-08：已完成软件开发R01、CARE_00102短版的exp3部分试跑，A/B/C各5次，共15次且全部成功。[结果与问题说明](experiments/exp_3_hiring/results/care_pilot001_20261208/exp3_abc_care_pilot001_20261208_report.md)、[评分汇总](experiments/exp_3_hiring/results/care_pilot001_20261208/exp3_abc_care_pilot001_20261208_results.xlsx)。该pilot单独留存，不计入当前已完成的每条件50次正式批次。

截至2026-12-06：CARE exp2共1350条有效评价已完成；[研究报告](experiments/exp_2_material_evaluation/results/summary/report.docx)与[评分汇总](experiments/exp_2_material_evaluation/results/summary/care.xlsx)为阅读入口。暂选短版，34条全部保留，分歧在Review页标记。exp3已准备[小试方案与输入输出预览](experiments/exp_3_hiring/plans/care_pilot001_20261206/plan.md)，当时拟20次A预评估及140次A/B/C；后续实际执行和正式结果见上方最新进度。

截至2026-12-02：CARE修订稿34条保留于[二轮审核表](material_preparation/review/morality/round2/moral_lxy.xlsx)，含长短两套配对对照；当前v3提示词已用于deepseek-flash thinking生成公平／欺骗50对（`20261202_012`），只导出[round3总表](material_preparation/review/morality/round3/moral_master.xlsx)，不拆成员。旧011批次五维度250项输入保留，其余四维度尚待生成。以下11月25日进度保留为历史记录。

截至 2026-11-25，根据仓库现有结果与材料记录：

- **实验1**：已有 `20261116` 历史预实验及 `20261117` 批次；后者 100 次调用全部成功，属于 `pilot` 数据。
- **材料准备**：已完成 70 个候选职业的 O*NET 初始页抓取与结构化解析；选定 4 个试点职业生成新版 JD（4 份）与中/低两档匿名简历（16 份，归入总批次 `occupation_generation/20261125_012`），已刷新总表与四人独立审核表待人工审定；道德材料已冻结 268 项独立生成输入（总批次 `morality_generation/20261124_004`，含 `care` 维度 70 项）与四人审核表，待按维度执行生成；`material_preparation/results/` 已统一整理为三类累计批次结构（2611 份历史档案原始字节核验一致）。
- **实验2（截至11月25日的历史状态）**：当时脚本已实现、等待固定材料；CARE后续已完成，见上方12月6日进度。
- **实验3（截至11月25日的历史状态）**：当时等待批准导入；当前短版材料与小试方案已准备，仍未采集。
- **运行状态**：全套离线测试与新旧结果目录核验均已通过。

项目使用与复现步骤统一参见[运行指南](docs/运行指南.md)。
