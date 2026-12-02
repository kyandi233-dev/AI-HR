"""Current condition rules preserve negative references without rewriting the neutral source."""
import copy
import unittest

from material_preparation.scripts.correct_care_condition_features import build_records, RESTORED_FEATURES
from material_preparation.scripts.morality_inputs import validate_generated


class ConditionFeatureTests(unittest.TestCase):
    def record(self):
        return {
            'pair_id': 'CARE_00102', 'foundation': 'care', 'status': 'generated',
            'negative': '候选人在周末朋友聚餐时，当众模仿一位拄拐熟人走路的姿势，边学边笑并拿其取乐。',
            'neutral': '候选人在周末朋友聚餐时，与同桌几位熟人围坐在餐桌旁一起用餐并进行日常交谈。',
            'scene_summary': '朋友聚餐', 'dominant_violation': '嘲弄拄拐熟人',
            'adaptation_note': '负性保留拄拐参照', 'neutral_rationale': '概括原聚餐，不强调拄拐特征',
            'other_foundations': [], 'review_flags': [], 'rejection_reason': '',
        }

    def task(self, version='morality_pool_v6_condition_features'):
        return {'task_id': 'CARE_00102', 'metadata': {'foundation': 'care', 'generation_protocol': version}}

    def test_restored_references_stay_in_negative_and_neutrals_match_source_verbatim(self):
        rows = build_records()
        self.assertEqual(len(rows), 34)
        for row in rows:
            self.assertEqual(row['neutral'], row['correction']['source_neutral'])
            self.assertLessEqual(row['char_diff'], 5)
            self.assertLessEqual(row['han_char_diff'], 5)
            for feature in RESTORED_FEATURES.get(row['pair_id'], []):
                self.assertIn(feature, row['negative'])
                self.assertIn(feature, row['correction']['feature_reference'])
                self.assertNotIn(feature, row['neutral'])

    def test_current_validator_accepts_five_but_rejects_six(self):
        record = self.record()
        validate_generated(record, self.task())
        record['neutral'] = '常' * (len(record['negative']) + 5)
        # Match punctuation count, so the two counting methods both differ by five.
        record['neutral'] = record['neutral'][:-3] + '，、。'
        validate_generated(record, self.task())
        record['neutral'] += '常'
        with self.assertRaisesRegex(ValueError, '≤5'):
            validate_generated(record, self.task())

    def test_historical_and_not_adaptable_records_are_not_reinterpreted(self):
        record = self.record()
        record['neutral'] += '原始历史版本保留内容'
        validate_generated(record, self.task('morality_pool_v4'))
        record.update(status='not_adaptable', negative='', neutral='', rejection_reason='无法保留目标机制')
        validate_generated(record, self.task())


if __name__ == '__main__':
    unittest.main()
