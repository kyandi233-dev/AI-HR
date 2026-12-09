# 常用材料程序

2026-12-09当前方案与任务状态以[当前任务](../../docs/current_work.md)为准：统一普通合格简历，道德负性／中性配对，简历评分1—100。下文带旧日期、分档简历或默认旧提示词的规则保留用于历史核查，不直接作为新分工入口。职业名单尚未批准。

常用Python程序及配套MJS文件集中于此；材料、配置、提示词和审核文件仍在各自目录。历史清理和迁移工具位于`maintenance/`。

| 用途 | 入口 |
|---|---|
| 职业来源下载与解析 | `fetch_occupations.py`、`parse_occupations.py` |
| JD与简历生成 | `run_material_generation.py`、`generate_jd.py`、`generate_resumes.py` |
| 道德输入预览与生成 | `run_morality_generation.py` |
| 道德三轮单一总表 | `export_morality_review.py --config material_preparation/config/morality_round3.json`；配置single_master时仅导出总表，不读取成员名单；已有总表停止覆盖 |
| 当前修订样板导入approved | `approve_reviewed_samples.py`；预览CARE的X/Y/Z三列及013软件开发样板，`--execute`按明确授权写入；保留单元格来源、旧评价适用范围，已有不同内容停止覆盖 |
| 一轮职业审核导出 | `export_individual_reviews.py` |
| 职业二轮固定排版 | `occupation_round2_review.py --execute`；生成或更新后统一主对照、整体评价、评分验证及框线，避免整列移动破坏下方子表 |
| 历史多项评分表导出 | `export_morality_review.py`；识别当前二轮直接复制布局后停止重导出，保留原表及标红 |
| 材料批准 | `approve_materials.py` |
| 职业来源与历史结果核验 | `verify_occupation_exports.py`、`verify_result_layout.py` |

命令示例：`python -m material_preparation.scripts.run_material_generation --help`。原来`python -m material_preparation.<程序名>`改为`python -m material_preparation.scripts.<程序名>`，直接脚本路径也增加`scripts/`。
