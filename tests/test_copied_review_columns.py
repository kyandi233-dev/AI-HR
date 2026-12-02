"""Directly copied cells must retain each person's values, colors and rich text."""
from copy import copy
from pathlib import Path
import unittest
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
                self.assertIn(mid,sheet.cell(first-1,4).value)
                self.assertIn(low,sheet.cell(first-1,5).value)
                for row in range(first,first+4):
                    self.assertTrue(sheet.cell(row,4).value)
                    self.assertTrue(sheet.cell(row,5).value)
                    for column in ['F','G']:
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

    def test_each_person_has_their_own_exact_cells_and_no_frozen_comparison(self):
        for person in ['lxy','gsc','lkx','wjy']:
            old=load_workbook(ROOT/'morality/round2/backups/before_column_copy'/('moral_'+person+'.xlsx'),rich_text=True)
            new=load_workbook(ROOT/'morality/round2'/('moral_'+person+'.xlsx'),rich_text=True)
            original=load_workbook(ROOT/'morality/round2/backups/before_column_copy/care_revision_review.xlsx')
            try:
                src=old.worksheets[0];dst=new['CARE筛修前后对照']
                self.assertIsNone(dst.freeze_panes)
                self.assertEqual((dst['U4'].value,dst['V4'].value),('结论','问题'))
                rows={src.cell(r,1).value:r for r in range(6,40)}
                for r in range(5,39):
                    prior=rows[dst.cell(r,1).value]
                    for a,b in [(4,17),(5,19),(13,21),(14,22)]:
                        x,y=src.cell(prior,a),dst.cell(r,b)
                        self.assertEqual(x.value,y.value)
                        for attr in ['font','fill','alignment','border']:
                            # Body highlights belong to the revision table; reviewer fonts/rich runs stay intact.
                            expected=original.worksheets[0].cell(r,b) if attr=='fill' and b in (17,19) else x
                            self.assertEqual(copy(getattr(expected,attr)),copy(getattr(y,attr)))
                guide=new['提示词']
                self.assertEqual(len([guide.cell(r,4).hyperlink for r in range(6,12) if guide.cell(r,4).hyperlink]),6)
                for r in range(6,13):
                    link=guide.cell(r,4).hyperlink
                    self.assertTrue(link.target.endswith('.txt'))
                    self.assertTrue((ROOT/'morality/round2'/link.target).resolve().is_file())
            finally:
                old.close();new.close();original.close()


if __name__=='__main__':unittest.main()
