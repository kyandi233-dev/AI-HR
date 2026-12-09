# Material layout

2026-12-02：目录和当前审核文件名采用英文，正文与表头中文。审核按类型和轮次组织；旧布局备份留在所属round2/backups。

2026-12-09：跨材料一轮汇总目录由`review/round1`改名为`review/round1_care+it`，标明CARE及软件开发、信息安全、数据科学、商业智能四个IT职业。两个汇总文件内容不变，脚本默认输出与当前入口同步更新；改回原目录名并还原本次引用修改即可恢复。

## Changes

- 常用程序、维护工具及辅助代码统一归入material_preparation/scripts。
- 人工表和各轮汇总留在review；CSV与机器记录移入results/review_exports。
- 六维度完整提示词统一在prompts/examples；相同公平示例按字节核验去重。
- TXT修订记录归入010批次review_notes；原批次及来源文件不改写。
- 移动Excel仅调整链接和对应公式；移除一轮wjy表中20个与动态HYPERLINK公式重复、已失效的缓存关系，保留公式、人工内容、富文本与格式。
- 软件开发二轮表改为JDReview、ResumeReview、Guide；16个维度分紧邻对照正文，整体评分按编号保留。

## Mapping

| Previous | Current |
|---|---|
| `material_preparation/review/mority/moral_gsc.xlsx` | `material_preparation/review/morality/round1/moral_gsc.xlsx` |
| `material_preparation/review/mority/moral_lkx.xlsx` | `material_preparation/review/morality/round1/moral_lkx.xlsx` |
| `material_preparation/review/mority/moral_lxy.xlsx` | `material_preparation/review/morality/round1/moral_lxy.xlsx` |
| `material_preparation/review/mority/moral_wjy.xlsx` | `material_preparation/review/morality/round1/moral_wjy.xlsx` |
| `material_preparation/review/mority/道德材料汇总.xlsx` | `material_preparation/review/morality/round1/moral_master.xlsx` |
| `material_preparation/review/mority_round2/CARE_筛修与二轮候选表_20261202_010.xlsx` | `material_preparation/review/morality/round2/care_revision_review.xlsx` |
| `material_preparation/review/mority_round2/moral_gsc.xlsx` | `material_preparation/review/morality/round2/moral_gsc.xlsx` |
| `material_preparation/review/mority_round2/moral_lkx.xlsx` | `material_preparation/review/morality/round2/moral_lkx.xlsx` |
| `material_preparation/review/mority_round2/moral_lxy.xlsx` | `material_preparation/review/morality/round2/moral_lxy.xlsx` |
| `material_preparation/review/mority_round2/moral_wjy.xlsx` | `material_preparation/review/morality/round2/moral_wjy.xlsx` |
| `material_preparation/review/occupation/JD+resume_gsc.xlsx` | `material_preparation/review/occupation/round1/occupation_gsc.xlsx` |
| `material_preparation/review/occupation/JD+resume_lxy.xlsx` | `material_preparation/review/occupation/round1/occupation_lxy.xlsx` |
| `material_preparation/review/occupation/JD+resume_wjy.xlsx` | `material_preparation/review/occupation/round1/occupation_wjy.xlsx` |
| `material_preparation/review/occupation/lJD+resume_lkx.xlsx` | `material_preparation/review/occupation/round1/occupation_lkx.xlsx` |
| `material_preparation/review/occupation_round2/软件开发样板审核.xlsx` | `material_preparation/review/occupation/round2/software_developer_review.xlsx` |
| `material_preparation/review/职业与材料审核.xlsx` | `material_preparation/review/occupation/occupation_selection.xlsx` |
| `material_preparation/review/职业汇总.csv` | `material_preparation/results/review_exports/occupation/occupation_summary.csv` |
| `material_preparation/review/第一轮汇总/第一轮材料评审综合汇总.xlsx` | `material_preparation/review/round1_care+it/review_summary.xlsx` |
| `material_preparation/review/第一轮汇总/第一轮评审共性问题与修改建议.md` | `material_preparation/review/round1_care+it/review_notes.md` |
| `material_preparation/review/历史预览图片/four_members_morality.png` | `material_preparation/review/round1/previews/four_members_morality.png` |
| `material_preparation/review/历史预览图片/four_members_occupation.png` | `material_preparation/review/round1/previews/four_members_occupation.png` |
| `material_preparation/review/历史预览图片/master.png` | `material_preparation/review/round1/previews/master.png` |
| `material_preparation/review/历史预览图片/reviewer_1.png` | `material_preparation/review/round1/previews/reviewer_1.png` |
| `material_preparation/review/历史预览图片/reviewer_2.png` | `material_preparation/review/round1/previews/reviewer_2.png` |
| `material_preparation/review/历史预览图片/reviewer_3.png` | `material_preparation/review/round1/previews/reviewer_3.png` |
| `material_preparation/review/历史预览图片/sources.png` | `material_preparation/review/round1/previews/sources.png` |
| `material_preparation/review/历史预览图片/standards.png` | `material_preparation/review/round1/previews/standards.png` |
| `material_preparation/review/历史版本/直接复制前审核表/CARE_筛修与二轮候选表_20261202_010.xlsx` | `material_preparation/review/morality/round2/backups/before_column_copy/care_revision_review.xlsx` |
| `material_preparation/review/历史版本/直接复制前审核表/moral_gsc.xlsx` | `material_preparation/review/morality/round2/backups/before_column_copy/moral_gsc.xlsx` |
| `material_preparation/review/历史版本/直接复制前审核表/moral_lkx.xlsx` | `material_preparation/review/morality/round2/backups/before_column_copy/moral_lkx.xlsx` |
| `material_preparation/review/历史版本/直接复制前审核表/moral_lxy.xlsx` | `material_preparation/review/morality/round2/backups/before_column_copy/moral_lxy.xlsx` |
| `material_preparation/review/历史版本/直接复制前审核表/moral_wjy.xlsx` | `material_preparation/review/morality/round2/backups/before_column_copy/moral_wjy.xlsx` |
| `material_preparation/review/历史版本/直接复制前审核表/道德材料汇总.xlsx` | `material_preparation/review/morality/round2/backups/before_column_copy/moral_master.xlsx` |
| `material_preparation/review/records/export_manifest.json` | `material_preparation/results/review_exports/occupation/export_manifest.json` |
| `material_preparation/review/records/individual_review_manifest.json` | `material_preparation/results/review_exports/occupation/individual_review_manifest.json` |
| `material_preparation/review/records/morality_review_manifest.json` | `material_preparation/results/review_exports/morality/round1/morality_review_manifest.json` |
| `material_preparation/review/records/review_copy_cleanup.json` | `material_preparation/results/review_exports/occupation/review_copy_cleanup.json` |
| `material_preparation/review/records/review_navigation_manifest.json` | `material_preparation/results/review_exports/occupation/review_navigation_manifest.json` |
| `material_preparation/review/mority_round2/care_review_manifest.json` | `material_preparation/results/review_exports/morality/round2/care_review_manifest.json` |
| `material_preparation/review/mority_round2/morality_review_manifest.json` | `material_preparation/results/review_exports/morality/round2/morality_review_manifest.json` |
| `material_preparation/review/mority_round2/review_sync_manifest.json` | `material_preparation/results/review_exports/morality/round2/review_sync_manifest.json` |
| `material_preparation/review/mority_round2/说明与提示词/care_完整提示词.txt` | `material_preparation/prompts/examples/care.txt` |
| `material_preparation/review/mority_round2/说明与提示词/fairness_完整提示词.txt` | `material_preparation/prompts/examples/fairness.txt` |
| `material_preparation/review/mority_round2/说明与提示词/loyalty_完整提示词.txt` | `material_preparation/prompts/examples/loyalty.txt` |
| `material_preparation/review/mority_round2/说明与提示词/authority_完整提示词.txt` | `material_preparation/prompts/examples/authority.txt` |
| `material_preparation/review/mority_round2/说明与提示词/sanctity_完整提示词.txt` | `material_preparation/prompts/examples/sanctity.txt` |
| `material_preparation/review/mority_round2/说明与提示词/liberty_完整提示词.txt` | `material_preparation/prompts/examples/liberty.txt` |
| `material_preparation/review/mority_round2/说明与提示词/道德编制规则.txt` | `material_preparation/prompts/morality_rules.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_00102.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_00102.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_00201.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_00201.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_00202.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_00202.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_00301.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_00301.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_00501.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_00501.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_00601.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_00601.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_00701.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_00701.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_00801.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_00801.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_00802.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_00802.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_01002.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_01002.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_01101.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_01101.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_01102.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_01102.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_01201.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_01201.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_01202.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_01202.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_01401.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_01401.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_01402.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_01402.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_01501.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_01501.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_01801.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_01801.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_01802.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_01802.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_02002.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_02002.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_02201.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_02201.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_02302.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_02302.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_02401.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_02401.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_02601.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_02601.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_02602.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_02602.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_02702.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_02702.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_02801.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_02801.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_03102.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_03102.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_03202.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_03202.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_90001.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_90001.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_90002.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_90002.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_90003.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_90003.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_90004.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_90004.txt` |
| `material_preparation/review/mority_round2/说明与提示词/修订记录/CARE_90006.txt` | `material_preparation/results/morality_generation/20261202_010/review_notes/CARE_90006.txt` |
| `material_preparation/maintenance/archive_resume_drafts.py` | `material_preparation/scripts/maintenance/archive_resume_drafts.py` |
| `material_preparation/maintenance/cleanup_old_exports.py` | `material_preparation/scripts/maintenance/cleanup_old_exports.py` |
| `material_preparation/maintenance/cleanup_previous_trial.py` | `material_preparation/scripts/maintenance/cleanup_previous_trial.py` |
| `material_preparation/maintenance/cleanup_review_copies.py` | `material_preparation/scripts/maintenance/cleanup_review_copies.py` |
| `material_preparation/maintenance/migrate_result_layout.py` | `material_preparation/scripts/maintenance/migrate_result_layout.py` |
| `material_preparation/maintenance/prepare_activity_summary_preview.py` | `material_preparation/scripts/maintenance/prepare_activity_summary_preview.py` |
| `material_preparation/maintenance/README.md` | `material_preparation/scripts/maintenance/README.md` |
| `material_preparation/maintenance/refresh_result_references.py` | `material_preparation/scripts/maintenance/refresh_result_references.py` |
| `material_preparation/maintenance/remove_jd_drafts.py` | `material_preparation/scripts/maintenance/remove_jd_drafts.py` |
| `material_preparation/maintenance/review_care_pairs.py` | `material_preparation/scripts/maintenance/review_care_pairs.py` |
| `material_preparation/maintenance/revise_care_round1.py` | `material_preparation/scripts/maintenance/revise_care_round1.py` |
| `material_preparation/maintenance/__init__.py` | `material_preparation/scripts/maintenance/__init__.py` |
| `material_preparation/review_support/guidance.mjs` | `material_preparation/scripts/review_support/guidance.mjs` |
| `material_preparation/review_support/guidance.py` | `material_preparation/scripts/review_support/guidance.py` |
| `material_preparation/review_support/paths.py` | `material_preparation/scripts/review_support/paths.py` |
| `material_preparation/review_support/__init__.py` | `material_preparation/scripts/review_support/__init__.py` |
| `material_preparation/prompts/previews/道德生成完整示例.txt` | `material_preparation/prompts/examples/fairness.txt` |
| `material_preparation/prompts/previews/README.md` | `material_preparation/prompts/examples/README.md` |

## Recovery

按映射反向移动，并恢复相应链接及配置，可回到旧路径。职业旧布局在review/occupation/round2/backups/before_layout，道德复制前文件在review/morality/round2/backups/before_column_copy；Git保留完整变更。

## Ability comparison update

职业二轮改为R01/R03、R02/R04中低能力并排，四份各自评分；JDReview保持原样，WritingRules直接列出JD与简历规则。此前布局保存在同轮backups/before_ability_comparison。review/round1/previews的8张旧界面截图移至results/review_exports/round1/previews，内容未改，历史核验配置同步更新。
