# 材料准备

日常查找审核文件从[审核入口](review/README.md)开始。`review/`根目录保留职业总入口与CSV，一轮汇总收于`review/第一轮汇总/`，导出清单收于`review/records/`；历史迁移、清理和旧试修工具收于`maintenance/`。移动映射与恢复办法见[材料目录整理](../docs/材料目录整理.md)。

当前二轮道德审核使用 `review/mority_round2/`：

- [CARE 前后对照与二轮复核表](review/mority_round2/CARE_筛修与二轮候选表_20261202_010.xlsx)：对应修订批次 `20261202_010`，34条。
- 同目录四份 `moral_<成员>.xlsx`直接沿用上述修订对照表，在T列修订字数差后复制U列“结论”、V列“问题”，不再另填多项评分。已填写的1可用、0不用、2需修改原样保留；lxy的正文局部红字及问题标红保留。
- 负性版保留界定负性的重要参照；中性版无需强调这些特征，沿用原活动概括；两版字数差≤5。CARE中性正文沿用`005`，一轮原评分仅对应一轮原稿，不作为新稿评分。
- 其余五维度输入冻结于`20261202_011`，每维度50条，尚无API输出。`008`、`009`已被纠正取代；带旧批次号的CARE表作为历史版本保留。

当前二轮直接在原修订对照表及各人的同结构副本填写，不再使用旧导出器重建表格；两个旧刷新入口已加保护，避免覆盖现有结论、问题和标红。原评分布局及旧汇总表存于`review/历史版本/直接复制前审核表/`。250条待生成任务仍保留在生成记录中，没有正文的不混入本轮34条修订审核。

根目录的33份常用Python／MJS程序已收拢至[scripts](scripts/README.md)，根目录只保留README与包入口。历史维护工具仍在`maintenance/`。

软件开发样板的新版职业审核入口为[软件开发样板审核](review/occupation_round2/软件开发样板审核.xlsx)，对应`occupation_generation/20261201_013`。表内可跳转新版JD、四份简历及修订前后对照，并包含自然性、专业合理性（1–7）、四项专业能力与总体适任性（1–5）、面试推荐概率（0–100）、问题说明及是否保留（1保留、0不保留）；JD行不填写候选人能力、适任性或推荐概率。评分锚点见表内“评分标准”页，原职业审核表仍作为一轮记录保留。

职业表中“操控对照”可并排核对四份简历；候选提示词位于[prompts/candidates](prompts/candidates/README.md)，未替换生产模板与履历配置。道德表中的“提示词”页现逐行列出六维度的定义、编写边界和完整TXT输入示例，并另列共同规则；规则与修订记录均使用TXT阅读副本，不再依赖Windows的JSON文件关联。点击修订对照表“本轮逐条修改建议”单元格，可打开该材料的TXT修订记录。

## 1. 任务范围

当前全职业抓取、原文规范化及Excel/CSV审核表的命令与边界见 [O*NET职业资料整理](../docs/O-NET职业资料整理.md)。此阶段不需要API密钥，也不执行下述材料生成阶段。

本模块负责为招聘评价实验建立可追溯的岗位、简历和私人行为材料，不直接执行 A/B/C 招聘评分。

- **职业来源**：基于 O*NET 职业资料，保留下载原文、来源信息及人工审核后的专业资料。
- **岗位描述（JD）**：读取约定的职业模块，按已确认的学历、经验和写作规则生成，人工审核后固定；不额外设定公司背景或岗位层级。
- **匿名简历**：围绕同一 JD 生成中等、低水平两类候选人材料，以教育、经验、技能和成果范围控制生成目标，不预置已验证的能力分数。
- **私人行为故事**：按六类道德基础生成中性/负面配对摘要，避免直接描述职业技能和工作绩效。
- **质量审核**：检查专业材料的自然性、合理性与一致性，以及行为材料的道德属性与可理解性；结果供人工筛选。

研究变量、预设材料范围与 A 条件预评估的关系见[研究设计](../docs/研究设计.md)。

## 2. 材料流程

1. **登记与整理职业**：确认 `config/occupations.json`，保存原始页面并解析为完整的 `structured_en.json`。
2. **选择职业与预览输入**：在审核表“是否选用”填写1或“选用”，通过 `scripts/run_material_generation.py` 保存各职业完整输入预览。不再要求 `profile.txt` 或 `job_setup.json`。
3. **生成与批准 JD**：生成包含依据记录的完整草稿；人工在审核总表“JD是否纳入”列填 `1`，再由 `approve_materials.py --run-id <批次号> --task jd` 精确提取岗位公告至批准目录。
4. **生成与审核简历**：读取对应职业的核心任务与批准 JD（或通过 `--jd-run-id` 明确绑定已生成的 JD 批次原稿，不代填批准记录），按预设时间线与能力档位生成匿名简历。在审核总表“简历1是否纳入—简历4是否纳入”列填 `1` 后，由 `approve_materials.py --run-id <批次号> --task resume` 原字节导入批准目录。
5. **生成与审核行为故事**：建立包含 `pair_id`、`foundation`、`neutral`、`negative` 的故事对，审查后批准。
6. **交付实验材料**：由实验2、3各自的 `snapshot_materials.py` 复制固定版本；不直接将草稿作为正式实验输入。

当前候选清单保留23个职业大类、70个职业；不按沟通、照护等要求提前排除职业。其状态以 `config/occupations.json` 和实际材料为准。

新版 JD/简历的规则、保存路径及执行命令见 [JD与简历生成](../docs/JD与简历生成.md)。新版材料目录使用英文职业名加 O*NET 编码；既有实验快照仍兼容原来的内部键，不迁移或改写历史材料。

当前审核总表只有“职业汇总”一页，JD和四份简历各配独立“是否纳入”列（1纳入、0不纳入、留空待审），不再设置人工分类。材料列直接打开drafts中的原始文本；简历1/2为中等，3/4为低水平。刷新入口为 `scripts/review_material_links.py`，原 `scripts/review_navigation.py` 亦转向此入口。只更新链接时使用 `--links-only --execute`，不改总表单元格内容或审核意见。

四名成员为gsc、lkx、lxy、wjy，名单和实际文件名统一在`config/human_review.json`维护。职业个人表位于`review/occupation/`，沿用`JD+resume_gsc.xlsx`、`lJD+resume_lkx.xlsx`、`JD+resume_lxy.xlsx`、`JD+resume_wjy.xlsx`；第一轮道德个人表保留于`review/mority/`，二轮位于`review/mority_round2/`，均沿用`moral_<成员>.xlsx`。职业个人表每人20项；二轮道德个人表每人34项，均采用原修订对照表；250项待生成任务保留在生成批次，不列入本轮填写。

运行`export_individual_reviews.py --execute`刷新四份职业个人表，不加参数只预览；道德旧评分表由`scripts/export_morality_review.py`维护；当前二轮直接复制布局不再重导出，两者均不调用模型。每人只改自己的黄色审核列。程序按材料编号和版本保留意见；已审核材料换版或移除时停止覆盖。职业个人表范围、版本、链接和标题未变时不重写；当前二轮不合并不同人的结论，负责人在各自原表核对。

`review`只存审核表和审核记录；API草稿正文来自drafts，直接修订正文来自对应results批次。已按用户授权删除16份额外排版副本，相关导出、刷新及批准脚本不再创建或加工副本。简历批准时逐字节复制原稿；JD批准时只执行约定的岗位公告边界提取。短横线等格式要求由提示词约束后续生成，已有原始回答不改动。清理脚本为 `maintenance/cleanup_review_copies.py`，收据记录在 `review/records/review_copy_cleanup.json`。

个人表的“职业资料”复用总表的 `workbook_jump_formula`，通过 `CELL("filename",A1)` 动态拼接相对于当前工作簿所在目录的本地路径，直接打开目标 `职业资料.xlsx` 的 `Overview!A1`；JD／简历文本使用正斜杠 `/` 相对文件链接；道德汇总表与道德个人表直接在表内并列展示`负面版本`与`中性版本`正文，不另建外部阅读文件。移动仓库或组员 `git clone` 到其他电脑后无需重跑脚本即可直接查看或跳转；如需对旧职业表做局部链接升级，可运行 `export_individual_reviews.py --links-only --execute`，保留现有排版和审核值。

当前四份JD与十六份分级简历位于 `results/occupation_generation/20261125_012`，按职业配套。道德第一轮批次`20261124_004`保留70条CARE输出；当前CARE修订位于`results/morality_generation/20261202_010`，其余五维度250条待生成输入位于`20261202_011`。每批只有一份“批次信息.json”和“调用清单.csv”，单次调用只保存input／output；具体读取方法和历史迁移说明见[材料生成记录](../docs/材料生成记录.md)。历史原始回答和已有草稿保持原文，不代填审核结论、不自动放入approved。

职业个人表固定显示A至E列，包括“材料类型”和“材料文件”；横向滚动只移动F列及其后的内容，避免JD／简历链接被遮住。`--links-only --execute`也可局部修正旧文件的冻结位置。

## 3. 程序入口

| 文件 | 任务 |
|---|---|
| `scripts/fetch_occupations.py` | 下载 O*NET 职业网页并记录来源；不自动批准 |
| `scripts/generate_jd.py` | 生成目标岗位描述 |
| `scripts/generate_resumes.py` | 生成与 JD 匹配的匿名简历 |
| `scripts/run_morality_generation.py` | 按MFV来源与固定协议构造全量输入，显式执行后生成配对摘要 |
| `scripts/export_morality_review.py` | 按共享名单汇总来源、生成状态及四名成员的独立审查资料 |
| `scripts/generate_morality.py` | 旧版按主题自由起草的兼容入口；新材料使用上述来源驱动流程 |
| `scripts/review_resumes.py` | 审核简历自然性、专业合理性及时间线 |
| `scripts/review_morality.py` | 辅助审核道德故事文本 |

- **职业登记**：`config/occupations.json`。
- **默认模型参数**：`config/settings.json`。
- **提示词**：`prompts/jd.txt`、`resume.txt`、新版 `morality_pool.txt` 及相应审核模板。
- **草稿**：`drafts/occupations/<职业ID>/`、`drafts/morality/`。
- **批准材料**：`approved/occupations/<职业ID>/`、`approved/morality/`。
- **生成与审核记录**：`results/`。

## 4. 当前实现的边界

道德材料的定义、MFV编制标准、固定prompt、命令与审核文件见[道德情境编制方案](../docs/道德情境编制方案.md)。当前生成配置面向其余五个维度，每维度50条，共250个待生成任务（冻结于`results/morality_generation/20261202_011`，支持按`--foundation`分维度生成）；另将`20261202_010`的34条CARE直接修订稿并入二轮审核。个人道德表由 `scripts/export_morality_review.py` 维护，职业个人表导出器不会覆盖这些文件。

- **简历质量评分**：`naturalness` 和 `professional_plausibility` 属于材料审核指标，不等同于模型的专业能力评价。能力预评估可调用实验3的 `baseline`。
- **审核与测量**：`scripts/review_morality.py` 与实验2的道德属性评价目前采用相同的测量提示词；两份结果不能视为独立评价方法。
- **材料批准**：程序校验基本文件与字段，材料的职业适切性和最终纳入仍需人工决定。
- **编号管理**：重复生成相同材料编号可能触发草稿冲突；不得覆盖或混用旧版本。
- **运行方式**：通用命令、批次参数及异常处理统一参见[运行指南](../docs/运行指南.md)。
