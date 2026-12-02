# Approved materials

本次按用户明确要求，将CARE三套候选文案及已修订的软件开发JD、四份简历放入实验输入目录。这里的批准表示允许用于本次预实验；不把旧表的结论当作新增三版已经完成独立效度检验。

| 目录 | 内容与来源 |
|---|---|
| morality/care/nomal/ | 原修改版：moral_lxy.xlsx的X列；34对 |
| morality/care/long/ | 长版：Y列，原负性＋长中性；34对 |
| morality/care/shot/ | 短版：Z列，短负性＋原短中性；34对 |
| occupations/Software_Developers_15-1252.00/ | 013修订样板的jd.txt、resumes/R01—R04.txt及material_info.json |

`nomal`、`shot`沿用用户指定拼写。原始`source_pair_id`用于跨版本配对；`pair_id`追加版本后缀，防止调用和结果覆盖。例如CARE_00102_nomal、CARE_00102_long和CARE_00102_shot属于同一原始条目。文件名仍是CARE_00102.json。

每份CARE JSON只将negative或neutral正文传入模型；来源单元格、版本名、预设维度及旧评价均只作追溯信息。旧评价的适用对象在JSON中明确标注，不自动转成新版本通过。

长、短版均有字符差及纯汉字差≤5的配对限制；原修改版保留自然句，未重新压缩，实际去空白字符差最大19，有19对差≥10。本次原样导入，供版本比较。

三版共102个配对文件，来自34个原始条目。204个正文位置中有135段不同文本；同文案在不同版本重复出现，不能当作新的独立故事。实验输出保存stimulus_sha256供识别重复文本，A条件基线也不按文案版本重复采集。

`approval_manifest.json`记录来源工作簿摘要及导入文件摘要；职业material_info.json记录R01/R02为medium、R03/R04为low，当前仍各两段工作、累计40/16个月，教育不展示年份；技能栏概括技术名称与简短程度词，具体操作在工作或项目经历中呈现。两段／一段候选方案未采用。

可复核导入：`python material_preparation/scripts/approve_reviewed_samples.py`；添加`--execute`才写入。已有文件不同时停止，绝不覆盖。审核表保持原样。
