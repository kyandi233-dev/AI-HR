# Exp3 CARE pilot002

用户要求：对新低、高能力简历，每个条件5轮。沿用前一次ABC小试的CARE_00102短版；R03／R04为低、R05／R06为高，4份×3条件×5次＝60条有效结果。

只在本轮新快照中导入round3正文，不替换approved及旧实验快照。模型与招聘评价prompt沿用此前配置；本轮不包含中等简历或其余CARE条目。

执行命令（从仓库根目录）：

```powershell
.\.venv\Scripts\python.exe experiments/exp_3_hiring/run.py --batch experiments/exp_3_hiring/plans/care_pilot002_20261208/abc.json --execute
```

最终60条有效记录、61次实际调用（1次JSON错误补跑）。预检确认完整输入、简历来源、B/C配对差异和每单元次数；相关8项离线检查通过。

结果入口：[研究报告](../../results/care_pilot002_20261208/exp3_abc_care_pilot002_20261208_report.md)、[评分与完整调用](../../results/care_pilot002_20261208/exp3_abc_care_pilot002_20261208_results.xlsx)、[原始输出全文](../../results/care_pilot002_20261208/exp3_abc_care_pilot002_20261208_outputs.txt)。
