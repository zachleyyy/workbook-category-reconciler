import unittest,tempfile
from pathlib import Path
from openpyxl import Workbook
from xlsx_io import read_table
class RowCoordinates(unittest.TestCase):
    def test_blank_rows_do_not_shift_audit_or_patch_coordinates(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'input.xlsx';w=Workbook();s=w.active;s.title='Roster';s.append(['employee_id','category']);s.append(['X1','Old']);s.append([None,None]);s.append(['X2','Old']);w.save(p);w.close()
            headers,rows=read_table(p,'Roster',['employee_id'])
            self.assertEqual(len(rows),3);self.assertIsNone(rows[1]['employee_id']);self.assertEqual(rows[2]['employee_id'],'X2')
