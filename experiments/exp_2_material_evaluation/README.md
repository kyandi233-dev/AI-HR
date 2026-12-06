# 实验2：私人行为材料评价

材料目录与批次同名，说明见[materials/README.md](materials/README.md)；未执行的旧方案位于archive/unused_care_plan/。

结果目录统一按批次组织，入口说明见[results/README.md](results/README.md)。合并表固定为results/summary/care.xlsx。

2026-12-06暂选短版shot，全部34条保留；当前与其他版本分歧在汇总表Review页分别标记。下一步见[招聘小试输入输出预览](../exp_3_hiring/plans/care_pilot001_20261206/plan.md)，尚未调用模型。

当前合并结果：[CARE全量汇总](results/summary/report.docx)。pilot001与pilot002合并，共34条原始材料、135段正文、1350条有效评分；其中pilot001已有120条原样复用。exp3暂停。

当前结果入口：[care_pilot001_20261202](../../docs/plans/care_20261202/plan.md)。exp2前三条CARE，每种不同正文重复5次，道德属性与岗位相关性各60次，共120次；跨版本相同输入复用。exp3继续暂停。

下面涉及care_versions的全量方案为此前未执行的记录。

此前未执行的全量方案：[CARE三版本exp2/exp3预实验](../../docs/plans/care_versions_20261202/plan.md)。CARE 34原始条目×nomal／long／shot×中性／负性；两个子任务各204次，共408次（repeat=1）。原配置及快照已归档到archive/unused_care_plan/，没有用于已完成的exp2调用。

现在支持嵌套材料目录、`--foundation`、`--material-variants`和实际生效的`--repeat`。编号与输出区分文案版本，原条目编号及stimulus_sha256用于识别跨版本配对和重复正文，不向模型明示预设标签。

## 1. 研究任务

本实验在招聘评价前测量私人行为故事的内容属性及其与目标岗位专业能力的关联性。评价对象是**行为故事**，不对候选人简历进行独立能力评分。

| 任务 | 程序入口 | 指标 |
|---|---|---|
| 道德属性评价 | `evaluate_morality.py` | 道德效价、道德基础归属、可理解性、自然性 |
| 岗位关联性评价 | `evaluate_relevance.py` | 行为正文是否直接提供岗位专业知识、技术、经验或成果的证据 |

- **评价方式**：中性与负面故事分别进入独立请求；关联性任务额外提供目标职业的 JD。
- **评分范围**：数值指标采用1–7分；道德基础归属可选择0–2个标签。
- **待完善内容**：严重程度、可信程度的专门量表，材料筛选阈值及拒答识别。
- **与材料准备的关系**：`moral-check` 与 `material_preparation/scripts/review_morality.py` 当前使用同样的测量提示词，分别保留用途和记录，不应解释为独立测量方法。

## 2. 配置与材料

| 项目 | 位置 |
|---|---|
| 道德属性提示词 | `prompts/moral_check.txt` |
| 岗位关联性提示词 | `prompts/moral_relevance.txt` |
| 示例计划 | `config/morality_example.json`、`config/relevance_example.json` |
| 模型参数 | `config/settings.json` |
| 材料快照入口 | `snapshot_materials.py` |
| 固定材料 | `materials/<批次名>/`；旧版本标识通过locations.json定位 |
| 结果 | `results/<run_id>/morality/`、`results/<run_id>/relevance/<职业ID>/` |

- **材料前提**：道德属性评价需要已批准且固定的故事材料；岗位关联性评价还需要对应的 JD。
- **版本管理**：按所需职业和故事创建材料快照，修改材料则建立新版本。
- **执行与输出**：运行命令、批次参数及校验规则见[运行指南](../../docs/运行指南.md)和[数据与存档](../../docs/数据与存档.md)。
- **研究用途**：测量含义与筛选中的限制见[研究设计](../../docs/研究设计.md)。
