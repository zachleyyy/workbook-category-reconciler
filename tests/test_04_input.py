import unittest, tempfile, zipfile
from pathlib import Path
from openpyxl import Workbook
from xlsx_io import read_table, digest, validate_package
class InputContract(unittest.TestCase):
    def test_missing_duplicate_headers_and_unsupported_inputs(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'input.xlsx';w=Workbook();s=w.active;s.title='Roster';s.append(['employee_id','department']);s.append(['0001','Desk']);w.save(p);w.close()
            before=digest(p)
            self.assertEqual(read_table(p,'Roster',['employee_id'])[1][0]['employee_id'],'0001')
            with self.assertRaisesRegex(ValueError,'missing columns'):read_table(p,'Roster',['absent'])
            with self.assertRaisesRegex(ValueError,'missing sheet'):read_table(p,'Missing',[])
            self.assertEqual(digest(p),before)
            with self.assertRaises(ValueError):validate_package(p.with_suffix('.xlsm'))
            with zipfile.ZipFile(p,'a') as z:z.writestr('xl/vbaProject.bin',b'invented-not-a-macro')
            with self.assertRaisesRegex(ValueError,'unsupported workbook part'):read_table(p,'Roster',[])
    def test_formula_and_duplicate_header_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'input.xlsx';w=Workbook();s=w.active;s.title='Roster';s.append(['employee_id','employee_id']);s.append(['X1','X2']);w.save(p)
            with self.assertRaisesRegex(ValueError,'duplicate headers'):read_table(p,'Roster',[])
            s.cell(1,2,'department');s.cell(2,2,'=1+1');w.save(p);w.close()
            with self.assertRaisesRegex(ValueError,'formula input'):read_table(p,'Roster',[])
