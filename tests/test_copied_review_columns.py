"""Current review layouts and exporters must protect human edits."""
import hashlib
from pathlib import Path
import re
import shutil
import tempfile
import unittest
from unittest.mock import patch
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parents[1]/'material_preparation/review'


class CopiedReviewColumnsTests(unittest.TestCase):
    def test_occupation_dimension_scores_follow_comparison_and_overall_scores_stay_with_resume(self):
        path=ROOT/'occupation/round2/software_developer_review.xlsx'
        book=load_workbook(path)
        try:
            self.assertEqual(book.sheetnames,['JDReview','ResumeReview','WritingRules'])
            sheet=book['ResumeReview'];validations=sheet.data_validations.dataValidation
            for mid,low,first,overall in [('R01','R03',8,14),('R02','R04',20,26)]:
                self.assertIn(mid,sheet.cell(first-1,5).value)
                self.assertIn(low,sheet.cell(first-1,6).value)
                for row in range(first,first+4):
                    self.assertTrue(sheet.cell(row,5).value)
                    self.assertTrue(sheet.cell(row,6).value)
                    for column in ['G','H']:
                        self.assertTrue(any(f'{column}{row}' in rule.sqref and rule.formula1=='1' and rule.formula2=='5' for rule in validations))
                for row,key in [(overall,mid),(overall+1,low)]:
                    self.assertEqual(sheet.cell(row,2).value,key)
                    self.assertTrue(any(f'F{row}' in rule.sqref and rule.formula1=='0' and rule.formula2=='100' for rule in validations))
            self.assertEqual(book['WritingRules']['B7'].value,'JD结构')
            for sheet in book:
                self.assertIsNone(sheet.freeze_panes)
                for row in sheet:
                    for cell in row:
                        if cell.hyperlink:self.assertTrue((path.parent/cell.hyperlink.target).resolve().is_file())
        finally:
            book.close()

    def test_single_care_review_appends_two_v3_columns_without_frozen_panes(self):
        folder=ROOT/'morality/round2'
        # Excel's owner file is temporary state, not another review workbook.
        self.assertEqual(sorted(p.name for p in folder.glob('*.xlsx') if not p.name.startswith('~$')),['moral_lxy.xlsx'])
        book=load_workbook(folder/'moral_lxy.xlsx',rich_text=True)
        try:
            sheet=book['CARE筛修前后对照']
            self.assertIsNone(sheet.freeze_panes)
            self.assertEqual((sheet['U4'].value,sheet['V4'].value),('结论','问题'))
            self.assertIn('总体修改原则',sheet['W1'].value)
            self.assertIn('具体修改',sheet['W4'].value)
            self.assertIn('修改后文本',sheet['X4'].value)
            for row in range(5,39):
                self.assertTrue(sheet.cell(row,23).value)
                negative,neutral=sheet.cell(row,24).value.split('\n\n中性：')
                negative=negative.removeprefix('负性：')
                outside_reference=False
                for pattern in [r'\S',r'[\u4e00-\u9fff]']:
                    outside_reference |= abs(len(re.findall(pattern,negative))-len(re.findall(pattern,neutral)))>=10
                # Length is a review reference, not permission to damage a fluent sentence.
                if outside_reference:self.assertIn('参考目标外',sheet.cell(row,23).value)
                for col in (23,24):self.assertTrue(sheet.cell(row,col).border.left.style)
            guide=book['提示词']
            for row in list(range(6,13))+[19]:
                link=guide.cell(row,4).hyperlink
                self.assertTrue(link.target.endswith('.txt'))
                self.assertTrue((folder/link.target).resolve().is_file())
        finally:
            book.close()

    def test_old_care_sync_does_not_overwrite_personal_v3_or_recreate_shared_file(self):
        from material_preparation.scripts import sync_care_review
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp)/'material_preparation/review/morality/round2'
            folder.mkdir(parents=True)
            target=folder/'moral_lxy.xlsx'
            shutil.copyfile(ROOT/'morality/round2/moral_lxy.xlsx',target)
            before=hashlib.sha256(target.read_bytes()).digest()
            with patch.object(sync_care_review.c,'ROOT',Path(temp)):
                self.assertEqual(sync_care_review.run(),0)
            self.assertEqual(hashlib.sha256(target.read_bytes()).digest(),before)
            self.assertEqual(list(folder.iterdir()),[target])

    def test_long_and_short_pairs_keep_the_correct_v3_anchor_and_match_lengths(self):
        book=load_workbook(ROOT/'morality/round2/moral_lxy.xlsx',rich_text=True)
        try:
            sheet=book['CARE筛修前后对照']
            self.assertIn('长版本',sheet['Y4'].value)
            self.assertIn('短版本',sheet['Z4'].value)
            pattern=r'负性（(\d+)字）：(.+)\n\n中性（(\d+)字，差(\d+)）：(.+)'
            for row in range(5,39):
                original_negative,original_neutral=str(sheet.cell(row,24).value).removeprefix('负性：').split('\n\n中性：')
                long_pair=re.fullmatch(pattern,sheet.cell(row,25).value)
                short_pair=re.fullmatch(pattern,sheet.cell(row,26).value)
                self.assertIsNotNone(long_pair)
                self.assertIsNotNone(short_pair)
                self.assertEqual(long_pair[2],original_negative)
                self.assertEqual(short_pair[5],original_neutral)
                for match in (long_pair,short_pair):
                    negative,neutral=match[2],match[5]
                    self.assertEqual((len(negative),len(neutral)),(int(match[1]),int(match[3])))
                    self.assertEqual(abs(len(negative)-len(neutral)),int(match[4]))
                    for count_pattern in (r'\S',r'[\u4e00-\u9fff]'):
                        self.assertLessEqual(abs(len(re.findall(count_pattern,negative))-len(re.findall(count_pattern,neutral))),5)
                for col in (25,26):self.assertTrue(sheet.cell(row,col).border.left.style)
        finally:
            book.close()


if __name__=='__main__':unittest.main()
