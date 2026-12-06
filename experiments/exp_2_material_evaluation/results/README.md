# Exp2 results

先看[研究报告](summary/report.docx)，逐句对照看[汇总工作簿](summary/care.xlsx)。

工作簿的Review页展示短版34条的负性／中性正文、评分与分歧，本轮全部保留。Scores页把同一正文的两项独立评价并列，675行评分完整。原有Materials、Morality、Relevance页保留。

```text
results/
  care_pilot001_20261202/
    pilot.xlsx                     前三条的pilot表，保留已有修改
    morality/                      道德属性：batch.json、results.csv、records、readable
    relevance/software_developer/  岗位相关性：同上
  care_pilot002_20261202/
    morality/                      剩余31条的道德属性记录
    relevance/software_developer/  剩余31条的岗位相关性记录
  summary/
    report.docx                    研究目的、方法、结果、讨论及图表
    care.xlsx                      材料、评分、短版选择及分歧
    data/                          原始导出、统计数据和来源记录
```

需要细查时再进入[data说明](summary/data/README.md)或所属批次的完整调用TXT。两项任务的原始CSV使用不同评分列，另一任务的指标为空，不能把这种空白解释为漏采。

1350条有效评价已经采集完成。本次补齐报告、完整评分对照和材料选择标记，没有新增模型调用。

后续批次由shared/storage.py直接写入“批次→评价任务→职业（适用时）”，导出器将跨批次CSV写入summary/data，不在阅读入口放多份数据文件。
