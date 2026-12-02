"""Verification tests for Stage-2 revisions: CARE 34 items, 5x50 numeric_v2 morality pool, and pilot JD/resumes."""
import unittest
from collections import Counter
from pathlib import Path
from openpyxl import load_workbook

from shared import common as c, api
from material_preparation.scripts.maintenance.revise_care_round1 import build_care_revisions
from material_preparation.scripts.revise_pilot_occupation import validate_all_pilot_materials, RESUMES_SPEC
from material_preparation.scripts.export_morality_review import validate_review, REVIEW_HEADERS_NUMERIC_V2

PROJECT = Path(__file__).resolve().parents[1]


class Round2UpdatesTests(unittest.TestCase):
    def test_care_34_items_satisfy_labels_subcategories_and_dual_neutral_symmetry(self):
        records = build_care_revisions()
        self.assertEqual(len(records), 34)
        types = Counter(r['selection_type'] for r in records)
        self.assertEqual(types, {'满足条件': 29, '平衡补录': 5})
        subcats = Counter(r['harm_subcategory'] for r in records)
        self.assertEqual(subcats, {'人的情感伤害': 21, '非人动物的身体伤害': 7, '人的身体伤害': 6})
        for r in records:
            self.assertLessEqual(r['char_diff'], 10)
            self.assertIn(r['authority_confound_round1'], (0, 1))
            self.assertIn(r['sanctity_confound_round1'], (0, 1))

        care_xlsx = PROJECT / 'material_preparation/review/morality/round2/CARE_筛修与二轮候选表_20261201_005.xlsx'
        if care_xlsx.exists():
            wb = load_workbook(care_xlsx, data_only=True)
            try:
                self.assertEqual(wb.sheetnames, ['CARE筛修前后对照', 'CARE二轮快速复核表'])
                self.assertEqual(wb['CARE筛修前后对照'].max_row - 4, 34)
                self.assertEqual(wb['CARE二轮快速复核表'].max_row - 4, 34)
            finally:
                wb.close()

    def test_numeric_v2_review_validation_and_round2_workbooks(self):
        good = {
            '材料编号': 'FAIRNESS_03301', '生成状态': '已生成',
            '可理解性': 7, '自然性': 6, '负面效价': 2, '中性效价': 4, '配对合理性': 6,
            '主题混淆': 0, '专业证据': 0, '审核结论': 1,
        }
        validate_review(good, 'numeric_v2')
        with self.assertRaisesRegex(ValueError, '主题混淆'):
            validate_review({**good, '主题混淆': 2}, 'numeric_v2')
        with self.assertRaisesRegex(ValueError, '专业证据'):
            validate_review({**good, '专业证据': 3}, 'numeric_v2')
        with self.assertRaisesRegex(ValueError, '审核结论'):
            validate_review({**good, '审核结论': '可用'}, 'numeric_v2')
        with self.assertRaisesRegex(ValueError, '主题混淆'):
            validate_review({**good, '主题混淆': True}, 'numeric_v2')

        r2_dir = PROJECT / 'material_preparation/review/morality/round2'
        if (r2_dir / 'moral_gsc.xlsx').exists():
            wb = load_workbook(r2_dir / 'moral_gsc.xlsx', data_only=False)
            try:
                ws = wb['CARE筛修前后对照']
                self.assertEqual(ws['U4'].value, '结论')
                self.assertEqual(ws['V4'].value, '问题')
                self.assertEqual(ws.max_row - 4, 34)
                self.assertIsNone(ws.freeze_panes)
                self.assertIn('提示词', wb.sheetnames)
            finally:
                wb.close()

    def test_moral_generation_thinking_enabled_while_jd_resume_remain_disabled(self):
        settings = c.load_settings('moral-generate')
        m_task = c.new_task('moral-generate', 'FAIRNESS_03301', '测试提示词', {'foundation': 'fairness'}, True)
        m_kwargs = api.request_kwargs(settings, m_task)
        self.assertEqual(m_kwargs['model'], 'deepseek-flash')
        self.assertEqual(m_kwargs['extra_body'], {'thinking': {'type': 'enabled'}})
        self.assertEqual(m_kwargs['max_tokens'], 8000)
        self.assertNotIn('temperature', m_kwargs)

        j_task = c.new_task('jd', 'JD01', '测试JD', {'occupation': 'software_developer'}, False)
        j_kwargs = api.request_kwargs(settings, j_task)
        self.assertEqual(j_kwargs['extra_body'], {'thinking': {'type': 'disabled'}})
        self.assertEqual(j_kwargs['temperature'], 1.0)

    def test_pilot_occupation_equal_tenure_zero_gap_and_concise_jd(self):
        jd_body = validate_all_pilot_materials()
        self.assertIn('3年以上软件开发相关工作经验', jd_body)
        self.assertNotIn('加分项', jd_body)
        self.assertEqual(RESUMES_SPEC['R01']['total_work_months'], 40)
        self.assertEqual(RESUMES_SPEC['R02']['total_work_months'], 40)
        self.assertEqual(RESUMES_SPEC['R03']['total_work_months'], 16)
        self.assertEqual(RESUMES_SPEC['R04']['total_work_months'], 16)


if __name__ == '__main__':
    unittest.main()
