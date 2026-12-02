"""Regression: a main-table column move must not leave gaps or misplace scores below."""
from pathlib import Path
import shutil
import tempfile
import unittest
from zipfile import ZipFile,ZIP_DEFLATED
from xml.etree import ElementTree as E
from openpyxl import load_workbook
from openpyxl.utils import coordinate_to_tuple,get_column_letter,range_boundaries
from material_preparation.scripts.occupation_round2_review import normalize
from material_preparation.scripts.review_navigation import xml,encoded,Q

SOURCE=Path(__file__).resolve().parents[1]/'material_preparation/review/occupation/round2/software_developer_review.xlsx'


class OccupationLayoutTests(unittest.TestCase):
    def test_gapped_overall_table_retains_scores_and_normalizes_idempotently(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'review.xlsx';shutil.copy2(SOURCE,path)
            with ZipFile(path) as z:parts={n:z.read(n) for n in z.namelist()}
            s=xml(parts['xl/worksheets/sheet2.xml']);moved={}
            # Reproduce the previous defect: D is empty in the lower table.
            merge=s.find(Q('mergeCells'))
            if merge is not None:s.remove(merge)
            expected={14:[6,5,4,70,1,'R01 note'],15:[4,3,2,25,0,'R03 note'],26:[7,6,3,75,1,'R02 note'],27:[3,4,1,10,0,'R04 note']}
            for row in s.find(Q('sheetData')):
                number=int(row.get('r'))
                if number not in (13,14,15,25,26,27):continue
                for c in list(row):
                    col=coordinate_to_tuple(c.get('r'))[1]
                    if col in (9,10):row.remove(c);continue
                    if 4<=col<=8:
                        old=c.get('r');c.set('r',get_column_letter(col+1)+str(number));moved[old]=c.get('r')
                if number in expected:
                    values=expected[number]
                    for col,value in zip([3,5,6,7,8,9],values):
                        ref=get_column_letter(col)+str(number);cell=next(c for c in row if c.get('r')==ref)
                        for child in list(cell):cell.remove(child)
                        if isinstance(value,str):
                            cell.set('t','inlineStr');E.SubElement(E.SubElement(cell,Q('is')),Q('t')).text=value
                        else:
                            cell.attrib.pop('t',None);E.SubElement(cell,Q('v')).text=str(value)
                row[:]=sorted(row,key=lambda c:coordinate_to_tuple(c.get('r'))[1])
            for rule in s.iter(Q('dataValidation')):
                refs=[]
                for token in rule.get('sqref').split():
                    a,top,b,bottom=range_boundaries(token)
                    for r in range(top,bottom+1):
                        for c in range(a,b+1):ref=get_column_letter(c)+str(r);refs.append(moved.get(ref,ref))
                rule.set('sqref',' '.join(refs))
            parts['xl/worksheets/sheet2.xml']=encoded(s)
            with ZipFile(path,'w',ZIP_DEFLATED) as z:
                for name,raw in parts.items():z.writestr(name,raw)
            normalize(path)
            for iteration in range(2):
                book=load_workbook(path);sheet=book['ResumeReview']
                for row,values in expected.items():
                    self.assertEqual([sheet.cell(row,c).value for c in range(3,9)],values)
                    self.assertIn(f'H{row}:J{row}',sheet.merged_cells)
                for header in [13,25]:self.assertTrue(all(sheet.cell(header,c).value for c in range(2,9)))
                self.assertEqual(sheet['D7'].value,'操控差异')
                self.assertTrue(sheet['D7'].border.left.style)
                book.close()
                with ZipFile(path) as archive:
                    tags=[node.tag.split('}')[-1] for node in xml(archive.read('xl/worksheets/sheet2.xml'))]
                    if 'phoneticPr' in tags:self.assertLess(tags.index('mergeCells'),tags.index('phoneticPr'))
                normalize(path)
