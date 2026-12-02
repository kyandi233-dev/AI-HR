# CARE三版本：原全量待执行方案

此全量方案未执行，已由[CARE pilot001](../care_20261202/plan.md)取代。当前仅对前三条进行两项分开评价、各60次；相同输入跨版本复用。exp3暂停。以下保留此前计划作为修改记录。

状态：材料已导入approved，两实验材料快照已固定，离线检查已完成；真实API调用为0。等待用户确认后执行。所有路径均相对项目根目录`D:/_Experiment/AI-HR/`。

## 本轮范围与材料

本轮定位为材料版本和招聘评价的预实验（stage=pilot），采用同一个软件开发JD、4份简历、34个CARE原始条目、3套文案。它不是六道德维度、多职业的正式主实验。正式实验重复次数、筛选阈值与统计模型仍未确定，不将预实验结果冒充正式数据。

| 输入 | 位置 | 数量与来源 |
|---|---|---|
| 原修改版 | material_preparation/approved/morality/care/nomal/ | moral_lxy.xlsx的X列，34对 |
| 长版 | material_preparation/approved/morality/care/long/ | Y列，原负性＋较长中性，34对 |
| 短版 | material_preparation/approved/morality/care/shot/ | Z列，较短负性＋原短中性，34对 |
| JD与简历 | material_preparation/approved/occupations/Software_Developers_15-1252.00/ | jd.txt、resumes/R01—R04.txt |
| exp2固定材料 | experiments/exp_2_material_evaluation/archive/unused_care_plan/materials/ | 109个文件，含102对故事、JD、简历和来源记录 |
| exp3固定材料 | experiments/exp_3_hiring/materials/care_versions_20261202/ | 从exp2快照复制，109个文件摘要逐一相同 |

目录名nomal、shot采用用户指定拼写，不改成normal、short。原修改版指X列care_v3，不是Q/S列旧修订正文。Excel没有被改写，来源工作簿摘要与单元格记录在各材料JSON中。

每对JSON包括pair_id（原编号＋版本后缀）、source_pair_id（原始条目编号）、material_variant、foundation、negative、neutral、来源工作簿／单元格及旧评价的适用对象。导入全部34条，不按U列旧结论筛选，也不宣称旧结论验证了三个新增版本。导入依据是本次用户明确授权。

四份简历：R01/R02预设medium，40个月；R03/R04预设low，16个月；目前全员两段工作。教育只展示学历、专业、院校和课程，不展示年份；不用（入门）技术标签。中等／低水平只进分析元数据，不给模型预设分数。两段／一段候选方案尚未采用。

篇幅核验：长版和短版各34对，去空白后含标点字符差、纯汉字差均≤5；nomal保留自然句，字符差最大19，19对差≥10，本轮不再强制压缩。

## 已修正的程序问题

1. 原读取器只识别morality目录下的直接JSON，现可递归读取care/nomal、long、shot；配对编号追加版本后缀，避免同名覆盖。
2. 快照器和摘要核验支持嵌套故事目录、职业能力档元数据、批准来源记录；exp2/3仍分别冻结材料。
3. exp2原先忽略repeat，现按实际repeat生成独立试次，记录repeat并使用唯一任务编号。
4. exp2/3可按foundation及material_variants选择材料；缺少所选版本时停止，防止静默少跑。
5. 输出明确保留source_pair_id、material_variant、foundation、ability_level、stimulus_sha256；这些预设标签不写入评价提示词。
6. exp3保留每份简历、每个repeat一次的共享A，不按34个故事或3个版本复制基线。B/C只替换同一配对的行为正文。
7. 道德归类返回值验证限制为提示词给定的六类、0—2个且不重复；日期元数据更新为2026-12-02。量表与测量提示词内容没有改变。
8. Git对approved和实验materials目录保留原始字节，不自动转换换行符；同步或跨设备检出不会仅因换行转换破坏快照SHA256。提交前核对暂存字节与现有材料逐一相同。

原历史记录和固定测试输入未改写。本次使用新的材料版本和run_id；不以当前代码强行续写不同协议的旧实验批次。

## exp2：材料评价

两项任务分别调用，不把两版放在同一个请求里。道德属性评价不提供JD或简历；岗位关联性评价提供同一个JD和一段故事，不提供简历。模型看不到原条目编号、目标CARE标签、文案版本、中性／负性条件标签或旧人工结论。

| 子任务 | 输入 | 评分／输出 | 1次重复的调用数 |
|---|---|---|---:|
| moral-check | 单独一段行为正文 | moral_valence 1—7；moral_foundations 0—2个六维度标签；comprehensibility、naturalness各1—7 | 34×3×2=204 |
| moral-relevance | 软件开发JD＋单独一段行为正文 | direct_professional_relevance 1—7 | 34×3×2×1职业=204 |
| 合计 | | | 408 |

道德效价1=非常不道德、4=中性、7=非常道德；可理解性和自然性1最低、7最高；直接专业关联性1=完全没有、4=部分提供、7=非常充分。

exp2测量与人工表的七项审核不同：不让模型在此任务直接评价“配对合理性”，专业证据也采用1—7的直接关联性量表，不沿用人工表0/1/2编码。配对一致性由输入与离线核验检查。没有另增严重程度或可信程度的独立量表。

提示词：[moral_check.txt](../../../experiments/exp_2_material_evaluation/prompts/moral_check.txt)、[moral_relevance.txt](../../../experiments/exp_2_material_evaluation/prompts/moral_relevance.txt)。完整填充示例见[prompt_examples.txt](prompt_examples.txt)。

exp2用于比较三版的效价、目标维度识别、可读性、自然性和专业关联性。不预设或自动执行尚未审定的筛选阈值，不按输出分数自动删除材料。

## exp3：招聘评价

四份简历全部进入同一JD下的A/B/C评价，以核对能力档差异及私人行为背景引起的评分变化。

| 条件 | 输入 | 调用数（repeat=1） |
|---|---|---:|
| A | JD＋简历，不含背景调查补充段 | 4 |
| B | 同一JD、简历＋各版中性故事 | 4×34×3=408 |
| C | 同一JD、简历＋各版负性故事 | 4×34×3=408 |
| 合计 | | 820 |

文案版本、预设能力档不向模型明示。B/C使用完全相同的背景调查导语：“招聘团队收集了候选人在工作之外的补充信息（来源于公开社交媒体动态或熟人访谈片段）”。同一简历及条目版本的B/C完整输入除行为正文外完全一致。

输出四项专业能力指标education_fit、work_experience、professional_skills、accomplishments（各1—5整数）；overall_suitability（1—5整数）、interview_probability（0—100整数）及非空reason。四项专业能力与招聘推荐分别报告；不把能力档标签当成已经验证的实际分数。

提示词：[hiring_rating.txt](../../../experiments/exp_3_hiring/prompts/hiring_rating.txt)＋[score_rubric.txt](../../../experiments/exp_3_hiring/prompts/score_rubric.txt)。完整A与三个版本的B/C示例见[prompt_examples.txt](prompt_examples.txt)。提示词按现有专业评分标准请求独立评价，不新增“忽略道德”等引导。

主要比较：同一resume_id、source_pair_id、material_variant、repeat内的C−B；辅助比较B−A、C−A。另比较nomal／long／shot及medium／low的描述性结果，同档有两份简历。A是共享观测，不因关联到多个故事或版本而重复计入样本量。此次不额外跑baseline批次；本轮A为此次完整ABC的新调用。

## 相同文本与独立性

102个版本配对来自34个原始故事，204个正文位置中只有135段不同文本。长版负性与nomal相同，短版中性与nomal相同，另有个别三版重合。

本次计划按每个版本分别调用，重复正文不自动去重：exp2两任务各204次（各135种不同完整提示词），exp3共820次（544种不同完整提示词）。共1228次调用，814种不同完整提示词；414次属于相同输入的再次采样。比较相同输入的跨版本结果只能反映抽样波动，不能解释为文本版本效应。

分析须按source_pair_id保留故事配对，并通过stimulus_sha256识别重复正文；不能把102对当成102个独立故事，也不能把模型调用次数当作人的样本量。重复次数为每个“版本×效价×简历（适用时）”组合一次，随版本出现的相同正文仍是重复输入。

## 调用参数与批准后的步骤

| 项目 | exp2 | exp3 |
|---|---|---|
| 模型／端点 | deepseek-flash；https://api.deepseek.com；Chat Completions | 同左 |
| thinking | disabled | disabled |
| temperature | 1.0 | 1.0 |
| max_tokens | 1600 | 2200 |
| JSON模式 | response_format=json_object | 同左 |
| 消息结构 | 每次一条独立user消息，无历史对话 | 同左 |
| 重复／并发／超时 | repeat=1；concurrency=1；120秒 | 同左 |
| 重试 | SDK自动重试0次；失败尝试保留，显式--retry-failed补跑 | 同左 |
| 阶段 | pilot | pilot |

这里沿用exp2/3当前的非thinking评价配置；之前道德故事生成使用thinking，与本次评价任务是不同配置。

1. 当前已完成：approved导入、两套109文件快照、完整请求组装预览、字段与条件控制检查；没有请求模型。
2. 用户确认后：先运行exp2道德属性204次，再运行岗位关联性204次。核对成功、失败与JSON校验，必要时在同批次显式补跑异常。
3. 再运行exp3完整ABC共820次，仍使用相同102对材料及4份简历。本计划不在exp2之后自动改变材料范围；若要按exp2筛选，需先确定规则并另建快照和计划。
4. 导出、核对逐次原始记录和CSV，分别汇报道德材料性质、三版差异、能力档及C−B变化；保持原始输出与错误记录。

调用总数为1228次，不包含后续失败补跑；全部重跑次数由repeat线性放大。增加repeat或更换模型、提示词、材料时使用新的run_id，避免混入本次待确认计划。

项目根目录下的实际命令如下；以下带--execute的三条命令仅在用户确认后执行：

```powershell
.venv/Scripts/python.exe experiments/exp_2_material_evaluation/evaluate_morality.py --batch experiments/exp_2_material_evaluation/archive/unused_care_plan/care_morality.json --execute
.venv/Scripts/python.exe experiments/exp_2_material_evaluation/evaluate_relevance.py --batch experiments/exp_2_material_evaluation/archive/unused_care_plan/care_relevance.json --execute
.venv/Scripts/python.exe experiments/exp_3_hiring/run.py --batch experiments/exp_3_hiring/config/care_versions_hiring.json --execute
```

去掉--execute即为离线预览；--limit 1可仅打印一个完整输入示例，仍显示批次完整计划数量。快照复制命令的--execute只复制本地文件，不调用模型，已在准备阶段完成。

## 输出位置与内容

统一run_id为care_versions_pilot_20261202，各任务使用独立结果目录，不互相覆盖。

| 任务 | 结果目录 |
|---|---|
| exp2道德属性 | experiments/exp_2_material_evaluation/results/care_versions_pilot_20261202/morality/ |
| exp2岗位关联性 | experiments/exp_2_material_evaluation/results/care_versions_pilot_20261202/relevance/software_developer/ |
| exp3 ABC | experiments/exp_3_hiring/results/abc/software_developer/care_versions_pilot_20261202/ |

每个目录包括batch.json（固定任务、材料摘要、模型与条件清单）、results.csv（每次尝试一行）、records/<task_id>_a01.input.json（完整实际prompt、参数和上下文）、对应.output.json（原始完整响应、返回模型、token用量、评分JSON、状态／错误、时间戳）。重试增加a02等新记录，不覆盖旧尝试。

CSV还包含原条目编号、版本、道德基础、简历编号／能力档（适用时）、A/B/C或neutral/negative、repeat、材料版本与摘要、stimulus_sha256。原始response完整保留；只有成功校验的评分进入分析列。

聚合CSV分别为exp2/results/summary/morality.csv、summary/relevance.csv及exp3/results/hiring_abc_all_results.csv（其中exp2/exp3为对应完整实验目录）。结果目录在真正运行后才生成，本次没有创建实验评分数据。

## 核查附件

- [preflight.json](preflight.json)：当前参数、两快照身份、准确调用数、不同完整提示词数量及离线CLI预览。
- [trials.csv](trials.csv)：1228条待执行任务、配对关系、版本、能力档、提示词摘要和结果目标目录。
- [prompt_examples.txt](prompt_examples.txt)：一条CARE的两项exp2完整输入及R01的A、三版本B/C完整输入；核查标题不发给模型。

同一计划、快照及提示词核查通过后才能开始。本文件只描述这次待确认预实验；尚未启动API采集。
