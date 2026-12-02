# Exp2 results

按批次查看原始记录，只从summary进入跨批次合并结果。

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
    care.xlsx                      全部34条、1350条有效评分的合并表
    report.md                      结果说明及复核关注点
    results.csv                    两项任务的1350条有效评分
    summary.json                   正文、5次评分与统计
    morality.csv                   道德属性全部尝试，含失败记录
    relevance.csv                  岗位相关性全部尝试
    layout_migration.json          目录移动映射及备份位置
```

每项评价的records存原始输入／输出JSON，readable存便于打开的完整调用TXT。合并表直接链接到所属批次，避免复制多份。

本次只移动文件、修复链接与CSV路径；原始输入、响应、评分、失败尝试及单元格内容和格式均保留。迁移备份及逐文件映射见summary/layout_migration.json。未新增模型调用。

后续批次由shared/storage.py直接写入“批次→评价任务→职业（适用时）”，导出器将跨批次CSV写入summary。不会重新生成顶层morality、relevance目录。
