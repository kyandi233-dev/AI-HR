# Occupation round3

2026-12-08：软件开发高能力试生成。审核入口为[software_developer_review.xlsx](software_developer_review.xlsx)。

本轮新增R05、R06两份高能力候选，分别对应Python和Java路线。R01—R04沿用上一版中低候选，供并排比较。这里的round3指职业材料人工审核轮次。按用户要求，R03／R04低稿及压缩后的R05／R06高稿已进行[exp3 ABC小试](../../../../experiments/exp_3_hiring/results/care_pilot002_20261208/exp3_abc_care_pilot002_20261208_report.md)，每份每条件5次，60条有效结果；本候选尚未开展正式招聘实验。

| 页面 | 内容与填写方式 |
|---|---|
| ResumeReview | 低、中、高三档按教育、经历、技能、成果并排；JD右侧直接列操纵说明。I／J／K分别填写低、中、高评价，L填写问题并注明编号。每组下方另评自然性、专业合理性、总体适任性、推荐概率及结论。 |
| ScoringRules | 四项能力评分、总体适任性及推荐概率采用现行实验标准；另列自然性、专业合理性和结论的填写依据。 |
| PromptNotes | 生成参数、首轮需关注问题、候选模板、本批冻结模板、完整输入及材料TXT跳转。 |

所有具体表格有框线，无冻结窗口。评分、结论和问题格留空。

ResumeReview中的能力证据已按类型标色并加粗：蓝色为承担范围与独立性，紫色为技术深度与熟练度，绿色为测试验证与交付。三档使用相同图例，方便横向对照对应词句；共同教育条件和其余正文保持原色。

## Materials

材料集中在[materials/software_developer](materials/software_developer/)：

| 路线 | 低能力对照 | 中等对照 | 新增高能力候选 |
|---|---|---|---|
| Python／FastAPI／PostgreSQL | [R03](materials/software_developer/resumes/R03.txt) | [R01](materials/software_developer/resumes/R01.txt) | [R05](materials/software_developer/resumes/R05.txt) |
| Java／Spring Boot／MySQL | [R04](materials/software_developer/resumes/R04.txt) | [R02](materials/software_developer/resumes/R02.txt) | [R06](materials/software_developer/resumes/R06.txt) |

三档均为软件工程本科、同校及配对课程、两段连续经历、累计40个月；[JD](materials/software_developer/jd.txt)沿用3年门槛。教育与工龄作为共同条件。高能力主要通过较复杂模块的独立设计、具体技术处理与针对性验证体现。

2026-12-08篇幅修订：R05由705压至543字符，对应R01为536，差7；R06由766压至538字符，对应R02为529，差9（均按去空白字符数）。工作经历概括职责与方案，项目呈现实现、验证及交付，删去重复解释和泛泛修饰；教育、技能与任职时间保留。请审核精简后的表达是否自然，以及与中等稿的能力差异是否清楚。

## Generation

首轮沿用职业生成配置：deepseek-flash，thinking关闭，temperature=1，max_tokens=3000。实际3次调用：R05一次、R06两次。R06两次响应均在技能括号内加入操作说明，未通过现有格式校验；初稿取第二次响应，将“MySQL（熟练，掌握事务与查询分析）”改为“MySQL（熟练）”。R05首稿为模型原文。当前两份候选已在此基础上人工压缩篇幅，本次修订未新增API调用。

完整记录在[20261208_014](../../../results/occupation_generation/20261208_014/)；原始响应及失败状态均保留，压缩前材料与审核表保存在该批次revisions/length_20261208/。可从PromptNotes打开首轮冻结prompt、已补充篇幅要求的当前prompt、实际完整输入和修订记录TXT。候选材料供本轮人工审核；现有approved和已完成CARE实验输入未替换。
