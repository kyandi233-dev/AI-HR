# 历史维护工具

这里收拢一次性迁移、旧版试修和清理工具。日常生成与审核导出入口仍位于`material_preparation/`，不需要运行本目录来查看或填写审核表。

| 工具 | 用途 |
|---|---|
| `migrate_result_layout.py` | 已完成的生成记录目录迁移、核验与恢复 |
| `refresh_result_references.py` | 历史目录迁移后的路径引用刷新 |
| `cleanup_old_exports.py` | 旧职业导出布局清理 |
| `cleanup_previous_trial.py` | 旧一轮软件开发试稿清理 |
| `cleanup_review_copies.py` | 旧排版副本清理 |
| `remove_jd_drafts.py` | 指定旧JD草稿归档清理 |
| `archive_resume_drafts.py` | 指定旧简历草稿归档 |
| `revise_care_round1.py` | CARE历史修订阶段与共用计数函数 |
| `review_care_pairs.py` | 已被010纠正取代的008试修程序 |
| `prepare_activity_summary_preview.py` | 历史活动概括方案输入预览 |

例如，只读核验迁移记录：`python -m material_preparation.maintenance.migrate_result_layout --verify`。清理工具仍保留原有预览与执行区分；本次整理不运行删除功能。
