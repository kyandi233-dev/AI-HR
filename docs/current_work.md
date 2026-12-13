# 当前任务与进度

**2026-12-13 正式采集完成**　[完整方法与流程](formal/full_study_design.md) · [六维各30对原文](../experiments/exp_3_hiring/plans/six_foundations/selected_pairs.csv) · [筛选记录](formal/material_comparison.md)

- 实验1每条件新采 50 次，共 200 条。另将历史温度 1 的 100 条并入补充分析。
- 实验2使用 180 对故事（关怀长版），道德与岗位证据分别评价，每段各 5 次，共 3,600 条。
- 实验3采用软件开发同一 JD、两份普通合格简历，均列出 40 个月经验。前五项 1–100 分，推荐概率 0–100%。每输入 50 次，A 共享，共 36,100 条。
- [正式实验资料](formal/README.md)已整理。实验 2、3 材料已确定，实验 3 已完成 5,000 条回答的稳定性验证。三个实验共获得 39,900 条有效回答，见[第一版完整报告](formal/full_study_apa_reviewed.docx)。下方历史分工、交叉评审和多职业计划仅供追溯。

## 前期方案与工作记录

更新：2026-12-13。先看[跨维度制作补充说明](moral_material_guide.md)。AI接续工作先读本页，再读所在模块说明；历史批次、旧候选提示词与审核意见保留原义，不自动充当新方案。

## 前期研究方案

- 研究不同道德基础的私人行为信息如何影响AI对候选人的职业评价，通过简历评价中的专业能力、总体岗位适任性及招聘推荐体现。
- 保留JD和专业简历。每职业只使用普通合格水平，内部标记neutral；这里的neutral指统一的专业履历条件，道德故事仍是负性／中性配对。
- 教育匹配、经历、技能、成果、总体适任性改为1—100整数。面试推荐概率仍为0—100%，保留其概率含义；实验2及人工材料审核的1—7量尺不随此调整。
- A为JD＋简历，B/C增加配对的中性／负性背景，主要比较C−B。同一简历的A不按故事或维度重复计数。
- 职业类型、抽样依据、道德期待标签和研究假设仅保留在研究端，不明示给招聘评价模型。评价请求只含JD公告、简历、当次行为正文和统一问题／量尺；不发送生成用依据记录或其他条件结果。职业名称与真实任务本身仍可被识别。
- 后续可比较预先定义的外部职业类型，也可依据各道德维度C−B效应对职业作探索性聚类。外部分类与效应聚类分开保存；不能用同一份效应数据聚类后再把组间效应差当独立验证。
- 尚未确定职业抽样方案、最终职业名单、每职业简历份数、新方案正式调用次数。旧的12职业建议仅为示例；不得当作批准名单。旧批次每条件50次不自动成为新方案要求。

## 已完成、保留使用范围

| 工作 | 已核对状态 |
|---|---|
| O*NET | 70个不重复职业、23大类；均保存初始页面。67个含任务等详细资料；3个军职仅有限栏目。未展开网页more内容 |
| CARE材料评价exp2 | 34对故事、三文本版本；135段不同正文；两项独立评价合计1350条有效结果 |
| 原CARE正式exp3 | care_main001_20261208，旧中／低简历、1—5评分，13800条有效结果；不是新方案的数据 |
| 新低／高小试 | care_pilot002_20261208，60条有效，1—5评分 |
| 量尺小试 | care_pilot003_20261209，60条有效，0—100评分；原回答不转换为1—100 |
| 公平材料 | [负责人自审表](../material_preparation/review/morality/round3/fairness/process/fairness_review_v4.xlsx)的 v4 已评 36 对，90011 停用，35 对进入[四人交叉评审](../material_preparation/review/README.md)。对应[公平提示词 v6](../material_preparation/prompts/candidates/fairness_v6.txt)。四人各自评全部 35 对，尚未汇总 |
| 权威材料 | 30 对，已有 lxy 评审记录 |
| 神圣材料 | 第三批 38 对中保留 32 对，提示词 v6 |
| 自由材料 | 30 对，保留云端自由维度草稿、提示词及生成记录 |
| 交叉评审 | [四个维度定稿与个人表](../material_preparation/review/README.md)共 127 对，每人审核全部材料。待汇总，尚未纳入 approved |
| 忠诚材料 | [负责人定稿](../material_preparation/review/morality/round3/loyalty/loyalty_final.xlsx) 30 对，尚缺四人个人表与生成记录 |

现有70职业是每大类约3项的目的性候选池，不是随机样本或就业人口代表样本。职业选择依据与限制见[occupation_sampling.md](occupation_sampling.md)。旧选用表中的4个计算机相关职业只表示旧试点。

权威和自由本轮专版分别见[权威 v3](../material_preparation/prompts/candidates/morality_authority_v3.txt)和[自由 v4](../material_preparation/prompts/candidates/morality_liberty_v4.txt)。两份团队配置仍指向共享 v3，复现时请先核对对应批次记录与提示词。

## 四人分工入口

后续修订从最新 main 开始。操作者在自己的工作目录和本地.env配置API；不把密钥写入Git。各分支只改本维度的配置、材料和审核结果，公共提示词修改须统一协调。批次累计号按以下配置预留，不另行争用同一编号。

| 维度 | 配置 | 预留批次 | 初审输出位置 |
|---|---|---|---|
| loyalty | material_preparation/config/team/loyalty.json | 20261209_013 | review/morality/round3/loyalty/ |
| authority | material_preparation/config/team/authority.json | 20261209_014 | review/morality/round3/authority/ |
| sanctity | material_preparation/config/team/sanctity.json | 20261209_015 | review/morality/round3/sanctity/ |
| liberty | material_preparation/config/team/liberty.json | 20261209_016 | review/morality/round3/liberty/ |

配置各含50项候选请求，供自审修改后保留约30对；50不是最终纳入数。本分支的忠诚、神圣采用各自专版，其余两个维度的团队配置保持原样。职业分类尚未定稿不阻塞这四维度的职业无关材料编制。当前配置先输出一份总表，不提前分个人表；自审锁定后，再汇总选中pair_id并组织四人独立审核。最终共同数量按六维度评审通过的最少条数确定；不按正式效应大小筛选。原文、修订文、修改说明及已有格式均需保留。

### 忠诚和神圣生成入口（2026-12-13）

- [忠诚 v4](../material_preparation/prompts/candidates/morality_loyalty_v4.txt) 对应 [loyalty.json](../material_preparation/config/team/loyalty.json)，32 个改编请求加 18 个新编请求。专版提交 `9642aed4`。
- [神圣 v6](../material_preparation/prompts/candidates/morality_sanctity_v6.txt) 对应 [sanctity.json](../material_preparation/config/team/sanctity.json)。[制作说明](sanctity_material_guide.txt)记录修订依据。v4、v5 保留供追溯。
- 两份配置均已纳入 main。已有定稿的维度请使用现有审核表。
- 以下为生成计划。指定 50 条时脚本自动算出新编数。旧配置字段 novel_per_foundation 仅在没有目标总数时生效。若不适配较多，按实际缺少的题材补充，勿把每条请求当作合格条目。
- 共享导出器的 PromptNotes 仍有 v3 和 35–70 字符的历史固定文字。上述两批查实际版本请看冻结的 writing_rules.txt 和各条完整请求，正文以 30–40 个汉字为参考，字数差尽量小于 10。其余维度自行决定。

以待制作的忠诚维度为例。在项目根目录运行：

```powershell
.\.venv\Scripts\python.exe -X utf8 -m material_preparation.scripts.run_morality_generation --config material_preparation/config/team/loyalty.json
# 核对完整请求后，同一命令添加 --execute --concurrency 4 才实际生成。
.\.venv\Scripts\python.exe -X utf8 -m material_preparation.scripts.export_morality_review --config material_preparation/config/team/loyalty.json
```

不要直接使用默认morality_generation.json或公平的morality_round3.json执行其他维度。生成器要求执行时显式指定配置；不指定配置只显示当前入口说明。此次维护不调用API，也不创建未运行的结果批次。审核导出需要该机器已安装的Node及artifact-tool；脚本提示缺依赖时先解决依赖，不生成伪审核表。已有人工表不覆盖。

## JD与普通合格简历

当前JD提示词已取消所有职业统一五年、本科学历及高低梯度加分项；按职业资料编制常规岗位，保留既定品格／人际任职要求排除边界。必要职业互动可在职责中如实呈现，行为与岗位的关联性仍须逐职业检查。

职业选定且JD核查后，为各职业填写config/resume_neutral_template.json的副本。每个履历对象包含学历、专业、匿名院校和单位、岗位、工作／项目日期、累计工龄、技能范围及任职资格依据。不同职业按本岗位普通合格程度呈现，不统一套用本科、科技公司、初级专员或三年工龄。

新简历入口默认neutral并要求--resume-profile；缺配置会停止，不能悄悄套用其他职业。示意命令如下，PROFILE与RUN_ID需由负责人替换为实际配置和新批次：

```powershell
.\.venv\Scripts\python.exe -X utf8 -m material_preparation.scripts.run_material_generation --task resume --levels neutral --resume-profile PROFILE --run-id RUN_ID
```

现有履历草稿与approved仍是历史版本；不得自动覆盖或批量把旧低／高稿当普通合格稿。显式--levels medium low用于历史规则的独立重现，不是当前方案入口。

## 评分与后续执行

新无批次招聘命令默认rating_scale=1_100；新JSON计划必须显式填写该字段。历史JSON计划缺字段仍按1_5，pilot003显式0_100。提示词、校验和结果说明支持三种量尺并保留CSV标签。

新职业和简历审核完成后才能建立新材料快照和新实验计划；不可直接使用旧hiring_example的示例职业、占位快照或旧正式计划启动采集。此次维护未采集新数据、未修改原始记录、未改写人工Excel，也未替用户确定职业名单。

## 本次发现并处理的问题

- 根README和多个模块仍写exp3暂停／未采集：当前状态已更正，旧方案明确标为历史。
- 通用JD仍硬编码五年经验；中／低简历默认与新决定冲突：新入口改为普通合格及显式职业履历配置。
- 评分只有1—5和0—100：新增1—100，同时兼容旧记录。
- 四人若复制公平配置会生成错误维度、使用相同批次和审核目录：已提供四份互相隔离的配置。
- 公平第一版两份个人表以 fairness_v1_ 开头，仅作历史记录。后续修订依据负责人当轮自审意见。
- 职业抽样、中文语义和专业资格核查、普通合格基线、最终条目数和新调用次数仍待决定／完成，不标为已经验证。

- 参考日期：材料生成配置仍冻结在2026-11-15，旧招聘配置在2026-12-02。它们是旧材料的参考日；新职业履历定稿时需明确新批次参考日期及时间线，不能把旧参考日直接描述为采集日期。此次未改写旧配置或原始输入。

## 分工版本交接核对

四个维度的总表说明页按本批实际维度、MFV／新编数量及实际备注生成，不再复用公平批次固定说明；导出收据按维度分开。参与者先自审修订约30对，保留原稿及修改记录，之后再统一组织四人独立评审；不在生成时擅自宣称审核通过。
