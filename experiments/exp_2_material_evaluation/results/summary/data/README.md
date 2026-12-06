# 评分与分析数据

日常阅读用上一级的report.docx和care.xlsx。当前短版34条的保留决定、分歧标记在工作簿Review页。

| 文件 | 用途 |
|---|---|
| scores.csv | 675行完整评分对照。相同正文、相同重复序号的两项独立评价并列，便于检查，不表示一次联合调用 |
| raw_results.csv | 1350条有效调用的原始合并长表。道德属性与岗位相关性使用不同指标，因此另一任务的列为空；不是漏采或漏填 |
| morality.csv、relevance.csv | 两项任务分别导出的全部尝试，包含失败及补跑 |
| summary.json | 每段正文的5次评分与均值 |
| analysis.json、figures/ | 报告采用的条目统计、配对改写差异和三幅图 |
| selection.json、selection.csv | 2026-12-06暂选shot、全部保留；当前短版和其他版本的分歧分别标明 |
| previous_report.md | 上次简要结果说明，保留作记录 |
| layout_migration.json | 上次目录调整的原始映射；其中目标记录的是当时位置 |

原始调用记录保存在所属pilot批次，以上文件不替代原始输入与响应。道德基础原回答为空数组时，Scores显示“未选择”。
