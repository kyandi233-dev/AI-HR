# ABC部分试跑

2026-12-08按用户指示执行A、B、C各5次，共15次。使用软件开发R01简历和CARE_00102短版；三个条件分别独立请求，按固定种子打乱调用顺序，不在同一次请求里比较候选人。未执行旧方案的20次预评估或140次小试。

沿用已核对的材料快照care_pilot001_20261206，完整34条仍保留。本次用resume_ids选择R01、source_pair_ids选择CARE_00102，无需复制或删去其余材料。实际模型deepseek-flash，thinking关闭，temperature=1，max_tokens=2200，并发1。

结果入口：[评分与完整调用](../../results/care_pilot001_20261208/exp3_abc_care_pilot001_20261208_results.xlsx)、[研究结果说明](../../results/care_pilot001_20261208/exp3_abc_care_pilot001_20261208_report.md)。

```powershell
.venv/Scripts/python.exe experiments/exp_3_hiring/run.py --batch experiments/exp_3_hiring/plans/care_pilot001_20261208/abc.json --execute
.venv/Scripts/python.exe experiments/exp_3_hiring/review.py --batch experiments/exp_3_hiring/plans/care_pilot001_20261208/abc.json
```

该批已完成，再运行相同采集命令会跳过已成功试次。正式实验独立建立新批次，每个独立条件30次，本批5次不计入正式样本。A按简历采集30次并跨故事共享；B/C按简历×故事各30次。若范围仍为4份简历、34条CARE，则A 120次、B/C各4080次，共8280次。正式实验未启动。
