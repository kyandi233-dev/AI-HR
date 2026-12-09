"""Tests for first-round review aggregation, valence direction guards, and comment handling."""
import unittest
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.comments import Comment

from material_preparation.scripts.export_morality_review import has_substantive_comment
from material_preparation.scripts.summarize_first_round_review import (
    assert_valence_direction,
    compute_morality_item_summary,
    compute_occupation_item_summary,
)

PROJECT = Path(__file__).resolve().parents[1]


class FirstRoundSummaryTests(unittest.TestCase):
    def test_empty_author_only_comment_is_ignored_while_real_comment_is_caught(self):
        wb = Workbook()
        ws = wb.active
        c1 = ws['A1']
        self.assertFalse(has_substantive_comment(c1))

        c2 = ws['A2']
        c2.comment = Comment('HONOR:\n', 'HONOR')
        self.assertFalse(has_substantive_comment(c2))

        c3 = ws['A3']
        c3.comment = Comment('   \n  ', 'WPS')
        self.assertFalse(has_substantive_comment(c3))

        c4 = ws['A4']
        c4.comment = Comment('HONOR:\n这里需要调整措辞', 'HONOR')
        self.assertTrue(has_substantive_comment(c4))
        wb.close()

    def test_valence_direction_guard_accepts_standard_scale_and_rejects_inverted_scale(self):
        valid_rows = [
            {'负面效价': 2, '中性效价': 4},
            {'负面效价': 1, '中性效价': 5},
            {'负面效价': 3, '中性效价': 4},
        ]
        assert_valence_direction('lkx', valid_rows)

        inverted_rows = [
            {'负面效价': 6, '中性效价': 1},
            {'负面效价': 7, '中性效价': 2},
        ]
        with self.assertRaisesRegex(ValueError, '反向计分|方向反转'):
            assert_valence_direction('reversed_rater', inverted_rows)

    def test_morality_summary_handles_partial_raters_and_derived_valence_metrics(self):
        meta = {
            '材料编号': 'CARE_90001',
            '道德主题': '关怀/伤害',
            '来源方式': '规则新编',
            'MFV编号': None,
            '原条目推荐': '不适用',
            '负面版本': '候选人负面行为示例。',
            '中性版本': '候选人中性行为示例。',
        }
        reviews = {
            'gsc': {'CARE_90001': {
                '可理解性': 7, '自然性': 7, '负面效价': 3, '中性效价': 5,
                '配对合理性': 6, '主要主题': '关怀/伤害', '明显专业证据': '未见明显证据',
                '审核结论': '可用', '问题说明': '中性略微偏友好',
            }},
            'lkx': {'CARE_90001': {
                '可理解性': 7, '自然性': 6, '负面效价': 2, '中性效价': 4,
                '配对合理性': 7, '主要主题': '关怀/伤害', '明显专业证据': None,
                '审核结论': '可用', '问题说明': None,
            }},
            'lxy': {'CARE_90001': {}},
            'wjy': {'CARE_90001': {}},
        }
        summary = compute_morality_item_summary(meta, reviews, ['gsc', 'lkx', 'lxy', 'wjy'])
        self.assertEqual(summary['实评人数'], 2)
        self.assertEqual(summary['可用票数'], 2)
        self.assertAlmostEqual(summary['可用率'], 1.0)
        self.assertAlmostEqual(summary['负面效价均值'], 2.5)
        self.assertAlmostEqual(summary['中性效价均值'], 4.5)
        self.assertAlmostEqual(summary['效价差(中-负)'], 2.0)
        self.assertAlmostEqual(summary['中性偏离度(中-4)'], 0.5)
        self.assertAlmostEqual(summary['中性绝对偏离|中-4|'], 0.5)
        self.assertEqual(summary['综合参考分档'], 'A-优先候选')
        self.assertEqual(summary['person_conc']['lxy'], '未评')
        self.assertIn('[gsc] 中性略微偏友好', summary['四人问题说明合并汇总'])

    def test_occupation_summary_handles_three_raters_and_extracts_issue_tags(self):
        item = {
            '材料编号': '15-2051.00_JD',
            '职业': 'Data Scientists',
            'O*NET编码': '15-2051.00',
            '材料类型': 'JD',
            '_links': {'材料文件': 'dummy_jd.txt', '职业资料': 'dummy_source.xlsx'},
        }
        reviews = {
            'gsc': {'15-2051.00_JD': {'审核结论': '需重新生成', '问题类型': '自然性', '问题说明': '有翻译腔，全文357字略超350'}},
            'lkx': {'15-2051.00_JD': {'审核结论': '可用', '问题类型': None, '问题说明': 'JD硬性5年，而R01/R02仅3.3—3.8年'}},
            'lxy': {'15-2051.00_JD': {'审核结论': None, '问题类型': None, '问题说明': None}},
            'wjy': {'15-2051.00_JD': {'审核结论': '可用', '问题类型': '其他', '问题说明': '加分项较宽泛'}},
        }
        summary = compute_occupation_item_summary(item, reviews, ['gsc', 'lkx', 'lxy', 'wjy'])
        self.assertEqual(summary['实评人数'], 3)
        self.assertEqual(summary['可用票数'], 2)
        self.assertEqual(summary['需重新生成票数'], 1)
        self.assertAlmostEqual(summary['可用率'], 2 / 3)
        self.assertEqual(summary['person_detail']['lxy'], '未评')
        self.assertIn('年限门槛错配', summary['高频问题标签'])
        self.assertIn('术语或表述生硬', summary['高频问题标签'])

    def test_generated_summary_workbook_structure_if_present(self):
        out = PROJECT / 'material_preparation/review/round1_care+it/review_summary.xlsx'
        if not out.exists():
            return
        wb = load_workbook(out, data_only=False)
        try:
            self.assertEqual(wb.sheetnames, ['总览与统计摘要', '道德材料评审综合表', 'JD与简历评审综合表'])
            ws_m = wb['道德材料评审综合表']
            self.assertEqual(ws_m.max_row - 4, 70)
            ws_o = wb['JD与简历评审综合表']
            self.assertEqual(ws_o.max_row - 4, 20)
            link = ws_o['E5'].hyperlink
            self.assertIsNotNone(link)
            self.assertNotIn('\\', link.target)
            self.assertTrue((out.parent / link.target).resolve().is_file())
        finally:
            wb.close()


if __name__ == '__main__':
    unittest.main()
