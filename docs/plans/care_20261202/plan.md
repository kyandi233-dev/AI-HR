# CARE pilot001

批次：`care_pilot001_20261202`。状态：已完成，120次成功，失败和补跑0次。exp3未执行。

本轮选择二轮表前三条：CARE_00102、CARE_00201、CARE_00202。每条有负性原句、负性短句、中性短句、中性长句，共12段不同正文。

| 正文 | 版本对应 |
|---|---|
| 负性原句 | nomal、long共享 |
| 负性短句 | shot |
| 中性短句 | nomal、shot共享 |
| 中性长句 | long |

同一完整输入在每个repeat中只调用一次，结果对应回相关版本。repeat=1—5作为5次独立采样保留。不是负性×中性的配对请求，而是每段正文分别评价。

| 任务 | 提供材料 | 指标 | 调用数 |
|---|---|---|---:|
| 道德属性 | 单段行为正文 | 道德效价、道德基础、可理解性、自然性 | 3×(2＋2)×5=60 |
| 岗位相关性 | 软件开发JD＋单段行为正文 | 直接专业相关性 | 3×(2＋2)×5=60 |
| 合计 | 两项任务独立调用 | | 120 |

请求和返回模型均为deepseek-flash；thinking=disabled，temperature=1.0，max_tokens=1600，并发1、超时120秒。每次一条独立user消息，JSON模式，无历史对话。所有响应均为stop并通过字段校验。

文件夹已统一为批次名，原版本标识care_20261202经位置映射保持有效。固定材料位于`experiments/exp_2_material_evaluation/materials/care_pilot001_20261202/`，共16个文件（9份三版本JSON、职业材料及来源记录）。只向模型传入指定正文及岗位相关性任务所需JD；版本、原条目和旧评价均不写入prompt。

提示词仍分别使用[moral_check.txt](../../../experiments/exp_2_material_evaluation/prompts/moral_check.txt)、[moral_relevance.txt](../../../experiments/exp_2_material_evaluation/prompts/moral_relevance.txt)。本次未合并两项测量。

执行配置：[care_morality.json](../../../experiments/exp_2_material_evaluation/config/care_morality.json)、[care_relevance.json](../../../experiments/exp_2_material_evaluation/config/care_relevance.json)。两份配置共享批次名，材料选择和5次重复一致，`deduplicate_inputs=true`。

```powershell
.venv/Scripts/python.exe experiments/exp_2_material_evaluation/evaluate_morality.py --batch experiments/exp_2_material_evaluation/config/care_morality.json --execute
.venv/Scripts/python.exe experiments/exp_2_material_evaluation/evaluate_relevance.py --batch experiments/exp_2_material_evaluation/config/care_relevance.json --execute
```

当前配置使用相同run_id重启时跳过已成功调用；改变材料、prompt或参数时建立新批次。后续批次采用care_pilot002_YYYYMMDD等编号，避免覆盖pilot001。

## 结果入口

- [汇总工作簿](../../../experiments/exp_2_material_evaluation/results/care_pilot001_20261202/pilot.xlsx)：正文及5次均值、两项任务的每次评分、原始调用跳转；保留清晰框线。
- [结果说明与正文对照](../../../experiments/exp_2_material_evaluation/results/care_pilot001_20261202/pilot.md)
- [12段正文与完整5次评分汇总](../../../experiments/exp_2_material_evaluation/results/care_pilot001_20261202/materials.csv)
- [120次调用结果](../../../experiments/exp_2_material_evaluation/results/care_pilot001_20261202/results.csv)
- [完整结果JSON](../../../experiments/exp_2_material_evaluation/results/care_pilot001_20261202/summary.json)

原始记录分别位于exp2/results/care_pilot001_20261202/morality及exp2/results/care_pilot001_20261202/relevance/software_developer，各含batch.json、results.csv和records输入／输出JSON。这里exp2指experiments/exp_2_material_evaluation。

## 本轮观察

60次直接专业相关性评分均为1。可理解性全部为7；中性正文自然性均值为7，道德效价均值4.0—4.2。

三条负性原句的道德效价均值均为2.0；对应短句为2.0、2.8、2.2。戏剧社忘词条目（CARE_00201）的短句在这5次中较不负面，值得结合删改内容继续比较。30次负性评价都标记了关怀／伤害，其中3次另标公平／欺骗。

这些是三条材料、每段每项5次调用的描述结果，尚不据此自动筛选，也不作为正式推断。exp3继续暂停，待审阅本轮pilot。

## 剩余材料已完成

care_pilot002_20261202对剩余31条材料采集两项各615条有效结果，并发3，标签格式异常2条均已补跑成功；其余参数与pilot001一致。合并原120条结果后，两项各675条，共1350条有效评分。

[全部材料合并表和结果说明](../../../experiments/exp_2_material_evaluation/results/summary/report.docx)。原pilot工作簿及用户修改保留。
