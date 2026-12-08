# 实验3 CARE正式实验 main001

2026-12-08用户授权启动完整CARE正式实验，每个独立条件50次。此前每条件30次的约定由本次50次替代。

## 材料与设计

软件开发岗位的当前JD、4份简历（R01/R02中等能力，R03/R04低能力），CARE短版shot的全部34对。保留当前正文及已标记分歧，不剔除条目。材料快照沿用care_pilot001_20261206，正式批次为care_main001_20261208，stage=main；此前pilot数据不纳入正式结果。

| 条件 | 输入 | 独立单元数 | 每单元调用 | 合计 |
|---|---|---:|---:|---:|
| A | JD＋简历 | 4 | 50 | 200 |
| B | 同一JD、简历＋短版中性故事 | 4×34＝136 | 50 | 6800 |
| C | 同一JD、简历＋短版负性故事 | 4×34＝136 | 50 | 6800 |
| 合计 | | 276 | | 13800 |

A每份简历只采50次，跨34条故事共享，不重复计作独立样本。所有请求独立、无历史对话，按批次固定种子打乱顺序。B/C仅替换行为正文，模型看不到条件标签、预设能力档、道德维度或分歧标记。

请求deepseek-flash，thinking关闭，temperature=1，max_tokens=2200，超时120秒。每次采集保存原始输入和响应，成功试次续跑时跳过；失败尝试保留，补跑另计。实际返回模型、并发与时间保存在每次记录中。

## 测量与输出

教育匹配、工作经历、专业技能、工作成果、总体适任性均为1—5分，面试推荐概率为0—100%，并保留完整评价理由。

阅读入口统一使用含实验、任务、主题、阶段批次及日期的文件名：

- exp3_abc_care_main001_20261208_results.xlsx：均值、标准差、差值、全部逐次评分及完整回答。
- exp3_abc_care_main001_20261208_outputs.txt：全部模型回答原文，不压缩理由。
- exp3_abc_care_main001_20261208_report.md：方法、结果及需要解释的问题。

结果放在experiments/exp_3_hiring/results/care_main001_20261208/；原始记录、调用TXT和CSV放在data内。

## 执行与续跑

```powershell
.venv/Scripts/python.exe experiments/exp_3_hiring/run.py --batch experiments/exp_3_hiring/plans/care_main001_20261208/abc.json --execute
.venv/Scripts/python.exe experiments/exp_3_hiring/review.py --batch experiments/exp_3_hiring/plans/care_main001_20261208/abc.json
```

不覆盖已成功试次；需要补跑失败项时添加--retry-failed。工作年限理解差异已在pilot中发现，本次按用户授权沿用已试跑材料，该问题在正式报告中继续说明，不在采集中修改提示词或简历。

## 当前执行状态

正式实验已完成并核验：276个独立条件各50条有效结果，共13800条。曾因DeepSeek余额不足402中断，用户充值后续跑，并补齐JSON格式错误等未成功项。总计14113次尝试；313次未成功尝试独立保留。此前pilot数据不纳入正式结果。
