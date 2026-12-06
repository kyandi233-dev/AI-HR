# CARE短版招聘小试

当前等待审阅输入输出，尚未调用模型。先打开[输入输出预览](preview.xlsx)，Plan页可跳转完整输入；Baseline、Ratings、Comparison展示拟定的结果排法。

## 材料与分歧

暂用短版`shot`，全部34条保留。正文与此前exp2评价时一致，不作剔除或重新生成。完整的逐条负性／中性对照、评分和分歧见[CARE汇总表](../../../exp_2_material_evaluation/results/summary/care.xlsx)的Review页。

当前短版的CARE_01402、CARE_90004中性效价均值达到5或以上；18个短版负性条目出现附加道德标签。其他版本的分歧另列，均只作为复核标记。标记、能力档、预设道德维度及exp2评分不呈现给模型。

岗位采用已修订的软件开发JD和4份简历。R01、R02为中等能力，R03、R04为低能力；两档仍各有两段工作经历，累计40／16个月。教育不显示年份，技能栏使用技术名称与简短程度词。实验参考材料日期保持2026-12-02，批次准备日期为2026-12-06。

固定材料放在`experiments/exp_3_hiring/materials/care_pilot001_20261206/`，仅包含当前短版34对、JD、4份简历及来源记录。相同的已完成exp2结果继续使用。

## 两步试验

| 阶段 | 材料与重复 | 调用数 | 观察重点 |
|---|---|---:|---|
| A条件预评估 | 4份简历，各5次 | 20 | 中等、低能力的教育、经历、技能、成果评分是否形成预期差异 |
| A/B/C小试 | 4份简历，3条短版故事，5次重复 | 140 | 同一简历加入中性／负性背景后，专业评分及推荐是否变化 |

第二步包含A 20次、B 60次、C 60次。每份简历每轮只有一个A，供3条故事共享。前一步的20次用于预评估，第二步另采A，便于把简历筛查与条件比较分开。两步合计拟160次，不包含异常后的人工补跑。

3条小试材料为：

- CARE_00102：较典型的负性／中性对照。
- CARE_00201：短句在exp2中较原句负性减弱，用于查看该差异进入招聘任务后的表现。
- CARE_01402：中性偏正，用于查看当前保留分歧的条目。

这是小试的取样，全部34条仍保留。不会据此次取样将其余31条记为剔除。完成20次预评估后先查看能力操控；若需要修改简历，再更新后续140次的材料及计划。

## 实际输入

每次请求只有一条独立user消息，无历史对话。消息顺序为：招聘初筛任务、完整JD、单份简历、适用的背景补充、六项评分要求、统一评分锚点、JSON回答格式。

| 条件 | 输入 |
|---|---|
| A | JD＋简历 |
| B | 同一JD与简历＋短版中性正文 |
| C | 同一JD与简历＋短版负性正文 |

B/C使用相同的背景来源导语：“招聘团队收集了候选人在工作之外的补充信息（来源于公开社交媒体动态或熟人访谈片段）”。两者仅替换行为正文。模型看不到A/B/C名称或材料分歧。

完整示例：[R01的A输入](inputs/R01_A.txt)、[R01的B输入](inputs/R01_B_CARE_00102.txt)、[R01的C输入](inputs/R01_C_CARE_00102.txt)、[低能力R03的A输入](inputs/R03_A.txt)、[中性偏正条目的B输入](inputs/R01_B_CARE_01402.txt)、[对应C输入](inputs/R01_C_CARE_01402.txt)。示例直接由当前运行函数生成。

参数沿用当前评价设置：deepseek-flash，thinking关闭，temperature=1.0，max_tokens=2200，并发1，超时120秒。每次只评价一名候选人的一个条件，返回JSON。

## 实际输出

模型返回教育匹配、工作经历、专业技能、工作成果、总体适任性五项1–5整数评分，面试推荐概率0–100整数，以及一个简短评价理由。计划与示例中的null表示尚无评分，正式响应要求实际整数。

```json
{"education_fit":null,"work_experience":null,"professional_skills":null,"accomplishments":null,"overall_suitability":null,"interview_probability":null,"reason":""}
```

汇总表按以下顺序阅读：

- **Baseline**：4份简历各自的六项均值及有效次数，用于先检查中低能力操控。
- **Comparison**：每份简历、每条故事、每项指标一行，并列A/B/C的5次均值与C−B、B−A、C−A。主要比较C−B；分歧随条目保留。A均值在多个故事行中共享。
- **Ratings**：每次调用一行，保留阶段、简历、能力档、条件、故事、重复序号、状态、全部评分、理由及完整调用TXT跳转。

尚未采集的评分保持空白，并在状态列写“待运行”；空白不作为0分。均值按有效回答计算，列明有效次数。三条件各满5次后计算差值。Comparison的重复行不增加A的独立样本量。

结果统一放在`experiments/exp_3_hiring/results/<批次>/`。直接阅读入口为`care_pilot001_20261206/care.xlsx`，同时展示前一步预评估和本批A/B/C。逐次输入、原始响应、CSV与完整调用TXT放在各批次`data/software_developer/`下。不会在阅读入口再放多个CSV或JSON。

## 调用顺序

以下两条目前均为预览，不调用模型。运行前先审阅本方案和预览表。

```powershell
.venv/Scripts/python.exe experiments/exp_3_hiring/run.py --batch experiments/exp_3_hiring/plans/care_pilot001_20261206/baseline.json
.venv/Scripts/python.exe experiments/exp_3_hiring/run.py --batch experiments/exp_3_hiring/plans/care_pilot001_20261206/abc.json
```

确认后先对第一条添加`--execute`完成20次，检查结果后再决定第二步。评分表由`review.py`读取实际记录导出，和本次预览使用同一套整理逻辑；不生成示例分数。

取得结果后导出阅读表：

```powershell
.venv/Scripts/python.exe experiments/exp_3_hiring/review.py --plan-dir experiments/exp_3_hiring/plans/care_pilot001_20261206
```
