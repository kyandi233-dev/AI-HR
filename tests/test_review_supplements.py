import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from shared import common as c
from material_preparation.scripts.export_morality_review import supplement_rows


class ReviewSupplementTests(unittest.TestCase):
    def setup_batch(self, root):
        batch = root / 'material_preparation/results/morality_generation/20261202_010'
        (batch / 'care').mkdir(parents=True)
        rec = {'pair_id': 'CARE_00102', 'foundation': 'care', 'mfv_number': None,
               'source_kind': '规则新编', 'negative': '带负性参照的正文', 'neutral': '普通活动概括',
               'revision_advice': '修改建议'}
        item = batch / 'care/CARE_00102.json'
        item.write_text(json.dumps(rec), encoding='utf-8')
        info = {'generation_mode': 'agent_direct_revision', 'generated': {'care_revised': {'items': [
            {'pair_id': rec['pair_id'], 'file': item.relative_to(root).as_posix()}]}}}
        (batch / '批次信息.json').write_text(json.dumps(info), encoding='utf-8')
        return item, rec, batch, info

    def test_review_versions_follow_text_not_administrative_notes(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(c, 'ROOT', Path(tmp)):
            item, rec, _, _ = self.setup_batch(Path(tmp))
            config = {'review_supplement_batches': ['20261202_010']}
            original = supplement_rows(config, {'items': []})[0]
            rec['revision_advice'] = '仅修改说明'
            item.write_text(json.dumps(rec), encoding='utf-8')
            self.assertEqual(supplement_rows(config, {'items': []})[0]['材料版本'], original['材料版本'])
            rec['negative'] += '正文换版'
            item.write_text(json.dumps(rec), encoding='utf-8')
            self.assertNotEqual(supplement_rows(config, {'items': []})[0]['材料版本'], original['材料版本'])
            self.assertEqual(original['_record_label'], '打开修订记录')
            self.assertNotIn('审核结论', original)

    def test_supplement_cannot_reference_a_file_outside_its_batch(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(c, 'ROOT', Path(tmp)):
            _, _, batch, info = self.setup_batch(Path(tmp))
            info['generated']['care_revised']['items'][0]['file'] = 'outside.json'
            (batch / '批次信息.json').write_text(json.dumps(info), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, '超出批次'):
                supplement_rows({'review_supplement_batches': ['20261202_010']}, {'items': []})


if __name__ == '__main__':
    unittest.main()
