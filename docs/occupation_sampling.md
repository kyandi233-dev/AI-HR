# 职业抽样的依据与待定方案

更新：2026-12-09。本页提出选择规则，尚未批准职业名单；此前12职业建议仅为说明覆盖面的示例。

## 编码含义

O*NET职业编码沿用SOC层级。11、13、15直到55是官方23个大类代码，不是研究中顺序编号；缺少12、14等不是漏抓。完整编码如15-1252.00包含大类、细分职业及O*NET扩展。代码按类别识别，不表示高低、人数或重要性。[2018 SOC Manual，SOC coding structure，第11—13页](https://www.bls.gov/soc/2018/soc_2018_manual.pdf)。

## 先明确代表什么

| 目标 | 依据与需要的数据 | 结论边界 |
|---|---|---|
| 代表就业人口 | 定义国家、年份、就业者／职位等总体，采用职业就业人数及分层概率抽样／权重 | 美国O*NET候选池不能代表中国就业人口；每类选同样数量也不按人口比例 |
| 覆盖不同职业环境 | Holland RIASEC六类环境及O*NET职业兴趣数值；SOC大类、Job Zone和工作情境用于检查覆盖 | 属于理论分层的职业刺激样本，不等于人口代表样本 |
| 检验职业期待的调节 | 角色期待／人物知觉研究，加上独立中文预评估的道德期待、能力期待、熟悉度等 | O*NET的共情／诚信条目不能直接当作六类道德规范，职业名称也不能凭直觉贴标签 |

## 职业类型在研究端保留

职业抽样与分类不进入招聘评价提示词。模型接收正常JD、简历、单条行为和统一评分问题，后台单独保存职业类别、抽样依据与研究假设。职业名称和任务仍可识别，不能保证模型不自行推断职业特点。可先比较外部类型的效应，再探索效应聚类；不要求后者复现原有分类，也不预设六类或固定簇数。

## 推荐先讨论的方案

以职业环境覆盖作为主要目标：在完整抽样框中按RIASEC主导环境分层，若资源允许，可先考虑每层至少两个职业，12只是六层覆盖的设计示例，最终数量需结合计算预算及职业变异确定。RIASEC允许混合与并列，不强行将并列最高分职业塞进单一层。

1. 明确抽样框：现有70项是目的性候选，可作探索；要提高覆盖，应使用同一版本O*NET全库兴趣数据，在预先约定的资料完整性、日常中文可理解性和职业可对应性条件下形成候选框。不能把70项子集内抽样称为全库随机抽样。
2. 采用O*NET已给定的兴趣数值／high-point code，记录版本与来源。以主导类型分层；同时保留六维连续向量，不把兴趣类型当人格、能力或道德水平。
3. 层内按预先规定规则抽取，或选择接近层内典型兴趣轮廓且适任要求明确的职业；若使用典型性距离，先固定变量、标准化方式、距离和替补规则，再计算名单。两种方案不要事后混称随机抽样。
4. 检查SOC大类、Job Zone、互动和责任情境的覆盖；不能用工资直接替代公众职业声望，不能因预期某职业道德效应更大而选它。
5. 中文独立预评估核查职业熟悉度、名称对应、角色期待和JD／普通合格简历的自然性、专业合理性及基线；筛选材料质量，不按正式道德效应选择职业。
6. 锁定职业与替补名单，所有道德维度用于所有入选职业；每职业若仅一份简历，应说明职业差异与具体简历的可分离性有限。增加同档简历是待决定的设计选项。

## 本地数据能提供什么

只读运行 `python -m material_preparation.scripts.occupation_inventory`，加--json输出每职业的来源、Job Zone、页面展示的六类兴趣分数和并列情况。脚本不生成名单、不改原始文件、不请求网络。

当前70职业覆盖23大类，67个有Tasks及完整六类兴趣展示，3个军职缺这些详细资料。67项中唯一最高分为：Realistic 26、Investigative 6、Artistic 2、Social 10、Enterprising 9、Conventional 13；另1项并列最高。数字表示当前候选池构成，不表示美国或中国的职业人口分布。艺术类候选少，更说明不能凭“已有资料方便”直接确定层内代表职业。

## 理论与数据来源

- [O*NET Career Interest Types数据字典](https://www.onetcenter.org/dictionary/30.3/text/career_interest_types.html)：职业环境的RIASEC数值及high-point代码；当前网页版本不自动替换本地冻结版本。
- [O*NET Interest Profiler Manual](https://www.onetcenter.org/dl_files/IP_Manual.pdf)：Holland框架及职业兴趣研究背景；该框架不是本研究道德效应的预言。
- [O*NET Job Zones](https://www.onetonline.org/help/online/zones)：教育、经验和训练准备要求，不能直接当能力分数。
- [Fousiani等，2022](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2022.923329/full)：组织目标改变道德／能力信息的评价权重；支持情境调节问题，未验证本项目六维度或AI效应。
- [Stereotype content of occupational groups in Germany](https://doi.org/10.1111/jasp.12872)：职业刻板内容研究可供提出预评估维度；德国常模不能直接充当中文职业印象常模。

尚未取得目标中国就业总体的职业权重、未完成全O*NET抽样框与中文预评估，因此当前不提供“最具代表性”的最终职业名单。

## 同学资料的具体启发（已阅读范围）

资料来自[能力和职业整理](https://drive.google.com/drive/folders/1kLWAXKLCKC4ELKiBMxbcGUW7kh3Sq5aA)及[AI职业画像](https://drive.google.com/drive/folders/19uMfHfhNOrm-ixf5MXKc9vgrFjnP3HKm)。本次读取三篇整理文档及以下表格的文字内容，未修改云端文件。

| 资料 | 可沿用内容 | 本轮适用边界 |
|---|---|---|
| [1030能力研究综述](https://drive.google.com/file/d/1GM3bLxFaR4OJ-PPJqpKzHRszEKgOENxA/view) | 能力、道德、社交性区分；Stellar与Willer的社会智力解释；职业差异的候选假设 | 整理中的任务型／人际型建议不等于已经验证的职业分类；原文证据与作者建议分别对待 |
| [1028能力综述](https://drive.google.com/file/d/1rtkWXVDm7spLzuK8E8lEOOt9NlHY8nqM/view) | Abele等人的人物知觉框架；分清能力与广义胜任力；简历避免加入品格词 | 是评价内容框架，不是职业分类；高低能力操控的旧建议不再作为当前因素 |
| [1031 ONET多职业思路](https://drive.google.com/file/d/1aAuiLfSlSoLA-xSnohlZySkOfcpmK4lU/view) | 依据Tasks与技能写具体职业材料，保留来源 | 原文明确职业只作刺激抽样、不作调节变量，并排除护理和销售；该限制与当前比较职业差异／聚类的目的不同，不直接沿用。仅凭同量尺差值接近，不能宣称严格操控匹配 |
| [All_Occupations.csv](https://drive.google.com/file/d/1QVz3JuYv-kazVO6Y-W5YgYWsC-dqXNqJ/view) | 职业代码、名称、Job Zone和Data-level，可扩展候选框并识别缺数据职业 | 文件不直接提供RIASEC、道德期待或效应分组；需核对版本并补对应数据 |
| [Essential Skills.xlsx](https://drive.google.com/file/d/1vFWDuW5xcO-DtEVwl5lzrsILzmc4Chbq/view) | 技能指标、Importance／Level、N、标准误／区间、日期及来源，可用于外部职业特征 | 本表主要为基础技能；不足以单独代表全部社会技能、工作活动与能力要求，不混用IM／LV尺度 |
| [Occupation Level Metadata.xlsx](https://drive.google.com/file/d/1KDFRHSUPC9rLWkwU9CYipdLIfeMzBBRh/view) | 职业资料的采样与来源质量：日期、问卷数、响应／完整率等 | 不是职业能力得分，也不是该职业就业人数或就业权重 |

Work Styles.xlsx已定位，但正文读取两次失败，本次不依据其具体数值下结论。原始整理文档中引用论文的结论与设计建议需区分，本次对下列核心职业分类来源另作了核验。

## 可作为外部比较的职业分类依据

- Holland RIASEC：职业兴趣／环境六类，适于检查覆盖和保留连续特征；不等同于六种道德基础。
- [Prediger（1982）](https://doi.org/10.1016/0001-8791(82)90036-7)：提出并检验data/ideas、things/people两个维度；是有依据的工作任务结构，不凭“护士=人际、程序员=任务”指定类别。
- [Prediger与Swaney（2004）](https://doi.org/10.1177/1069072704267737)：在不同职业数据库中检验上述两个连续工作任务维度，可用于构造外部职业特征或与效应聚类比较；当前只有摘要级核验，尚未复现原评分与转换方法。
- [Peterson等（2001）](https://doi.org/10.1111/j.1744-6570.2001.tb00100.x)：O*NET以跨职业描述符提供共同描述语言；可使用技能、工作活动等外部向量，但具体因子或聚类需有方法与稳定性证据。

推荐保留SOC／RIASEC等外部类别和连续工作特征作为比较基准，同时探索基于道德效应的职业结构。先明确职业覆盖与资料条件，再固定抽样；不根据正式效应大小挑职业。按职业分别计算各道德维度的负性−中性差形成效应向量，明确使用哪一结果指标及聚类依据（整体强度或相对形状），不默认把教育、技能、适任性及推荐概率混成一项。以故事、简历及调用的不确定性检验聚类稳定性；用留出材料／独立采集检验其可复现性。若只用同一数据发现簇并描述组间差异，结论限于探索性结构。
