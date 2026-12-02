import unittest
import tempfile
from zipfile import ZipFile
from pathlib import Path
from unittest.mock import patch
from shared import common as c
from shared.storage import path_for
from experiments.exp_2_material_evaluation.organize_results import destination,run


class Exp2ResultsLayoutTests(unittest.TestCase):
    def test_runtime_is_batch_first_and_other_experiments_unchanged(self):
        with patch.object(c,'ROOT',Path('D:/test_workspace')):
            base=c.ROOT/'experiments/exp_2_material_evaluation/results'
            self.assertEqual(path_for({'task':'moral-check','metadata':{}},'care_pilot003'),base/'care_pilot003/morality')
            self.assertEqual(path_for({'task':'moral-relevance','metadata':{'occupation':'software_developer'}},'care_pilot003'),base/'care_pilot003/relevance/software_developer')
            self.assertEqual(path_for({'task':'abc','metadata':{'occupation':'software_developer'}},'run'),c.ROOT/'experiments/exp_3_hiring/results/abc/software_developer/run')

    def test_old_paths_move_into_batches_and_one_summary(self):
        self.assertEqual(destination('morality/care_pilot001_20261202/records/a.input.json'),Path('care_pilot001_20261202/morality/records/a.input.json'))
        self.assertEqual(destination('relevance/software_developer/care_pilot002_20261202/batch.json'),Path('care_pilot002_20261202/relevance/software_developer/batch.json'))
        self.assertEqual(destination('care_summary_20261202/care.xlsx'),Path('summary/care.xlsx'))
        self.assertEqual(destination('care_summary_20261202/records/morality/a.txt'),Path('care_pilot002_20261202/morality/readable/a.txt'))
        for s in ['summary/care.xlsx','care_pilot001_20261202/morality/records/a.input.json']:
            self.assertEqual(destination(s),Path(s))

    def test_migration_preserves_user_parts_and_repairs_links(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(c,'ROOT',Path(temp)):
            root=c.ROOT/'experiments/exp_2_material_evaluation/results'
            batch=root/'care_pilot001_20261202';text=batch/'records/morality/a.txt';text.parent.mkdir(parents=True)
            text.write_bytes(b'original response')
            workbook=batch/'pilot.xlsx';user_xml=b'<worksheet><user_format colour="red">saved edit</user_format></worksheet>'
            rel=b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" Target="records/morality/a.txt" TargetMode="External"/></Relationships>'
            with ZipFile(workbook,'w') as z:
                z.writestr('xl/worksheets/sheet1.xml',user_xml);z.writestr('xl/worksheets/_rels/sheet1.xml.rels',rel)
            run(['--execute'])
            self.assertEqual((batch/'morality/readable/a.txt').read_bytes(),b'original response')
            with ZipFile(workbook) as z:
                self.assertEqual(z.read('xl/worksheets/sheet1.xml'),user_xml)
                self.assertIn(b'morality/readable/a.txt',z.read('xl/worksheets/_rels/sheet1.xml.rels'))
            before=workbook.read_bytes();run(['--execute']);self.assertEqual(workbook.read_bytes(),before)
