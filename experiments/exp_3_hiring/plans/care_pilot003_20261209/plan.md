# Exp3 CARE pilot003

采用pilot002完全相同的4份简历、JD和CARE_00102短版，前五项改为0—100整数匹配程度评分。原文字锚点映射至0／25／50／75／100，面试推荐仍为0—100。每份每条件5次，共60条有效结果，实际61次调用（1次JSON错误补跑）。

材料复用care_pilot002_20261208快照，模型参数与上轮一致；新旧数据按rating_scale明确区分。

执行：

```powershell
.\.venv\Scripts\python.exe experiments/exp_3_hiring/run.py --batch experiments/exp_3_hiring/plans/care_pilot003_20261209/abc.json --execute
```

[结果报告](../../results/care_pilot003_20261209/exp3_abc_care_pilot003_20261209_report.md)
