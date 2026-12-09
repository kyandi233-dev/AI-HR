# Software developer revision

2026-12-08人工候选稿，待人工确认后再做简历基线pilot。本次未调用模型。

打开[software_developer_revision_review_20261208.xlsx](software_developer_revision_review_20261208.xlsx)即可审阅。只在ResumeReview填写评价，其余两页提供对照和写作依据。

| 页面 | 内容与填写方式 |
|---|---|
| ResumeReview | R01与R03、R02与R04按教育、经历、技能、成果并排；左侧直接列JD要求和操纵说明。黄色格填写两份简历的评分、结论和问题；每组下方评价整份简历的自然性、专业合理性、总体适任性及推荐概率。 |
| Changes | 原材料与候选稿逐项对照；候选修订用红字显示。此页无需重复评价。 |
| WritingRules | 当前方案、共同条件、能力差异、候选prompt和完整输入TXT跳转。 |

三页均有清晰框线，无冻结窗口。所有评价格留空；候选稿未获得模型评分。

## Materials

| 材料 | 当前处理 |
|---|---|
| [JD](materials/jd.txt) | 沿用原JD，3年以上相关经历。 |
| [R01](materials/resumes/R01.txt)／[R03](materials/resumes/R03.txt) | Python、FastAPI、PostgreSQL路线，中等／低能力配对。 |
| [R02](materials/resumes/R02.txt)／[R04](materials/resumes/R04.txt) | Java、Spring Boot、MySQL路线，中等／低能力配对。 |

四份均为软件工程本科、同一学校、两段连续开发经历、累计40个月，均列明“相关软件开发经验：3年4个月（累计40个月）”。R01／R02仅新增这行概述，其余专业正文沿用原稿。

R03／R04从非对口专业和短期辅助经历改为真实开发经历。中等稿依据需求独立完成常规模块，处理常规异常并交付测试和文档；低稿沿用既有接口、表结构与示例完成局部功能，以常见输入、自测和字段说明为主，复杂问题处理与整体交付范围较有限。

因此，教育和工龄在本候选方案中是共同控制项。教育评分用于核对共同条件；经历、技能与成果用于观察能力差异。人工审核重点是：低稿是否自然可信、是否具有真实开发证据、与中等稿是否仍有清楚差别、同档两份是否接近。新稿能否减少评分集中于下限，需要基线pilot检验。

## Prompts

候选规则见[Resume模板](../../../../prompts/candidates/resume.txt)和[JD模板](../../../../prompts/candidates/jd.txt)。模板与本候选方案同步；逐份已展开输入见[inputs](inputs/)，可从WritingRules打开TXT。

- [JD完整输入](inputs/jd_prompt.txt)：包含九类职业资料及候选JD规则，供核查来源与写作逻辑；本次JD正文沿用原稿。
- [R01完整输入](inputs/R01_resume_prompt.txt)、[R03完整输入](inputs/R03_resume_prompt.txt)、[R02完整输入](inputs/R02_resume_prompt.txt)、[R04完整输入](inputs/R04_resume_prompt.txt)：包含当前JD、职业任务、履历槽位、档位规则及写作模板，供人工审阅；这些输入本次未提交API。

当前正式生成程序仍读取原生产模板和履历配置。确认本候选后，再同步生成程序的配置与校验，并另行确定基线pilot的调用次数和输出。现有approved、已完成CARE实验的材料快照及结果均未由本候选替换。

data/保存候选来源、材料摘要与审核表结构，供后续核对；人工阅读从本目录的review表进入即可。
