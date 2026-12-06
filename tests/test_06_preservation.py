import unittest,tempfile,zipfile
from io import BytesIO
from pathlib import Path
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font
from xlsx_io import patch_categories,digest
class CopyOnlyPatch(unittest.TestCase):
    def test_only_explicit_category_cells_change_and_other_sheets_are_untouched(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'source.xlsx';w=Workbook();s=w.active;s.title='Roster';s.append(['employee_id','category','note']);s.append(['X1','Old','Keep']);s.append(['X2',None,'Keep too']);s['B2'].font=Font(bold=True)
            other=w.create_sheet('Unrelated');other.append(['category']);other.append(['Protected']);w.save(p);w.close();before=digest(p)
            value='=Literal & <illustration>'
            payload,proof=patch_categories(p,'Roster',2,{2:value,3:'New'})
            self.assertEqual(digest(p),before);self.assertEqual(proof['approved_cells'],['B2','B3'])
            self.assertEqual(patch_categories(p,'Roster',2,{2:value,3:'New'})[0],payload)
            with zipfile.ZipFile(p) as a,zipfile.ZipFile(BytesIO(payload)) as b:
                self.assertEqual(a.namelist(),b.namelist())
                for n in a.namelist():
                    if n!=proof['approved_member']:self.assertEqual(a.read(n),b.read(n),n)
            out=load_workbook(BytesIO(payload));self.assertEqual(out['Roster']['B2'].value,value);self.assertEqual(out['Roster']['B2'].data_type,'s');self.assertTrue(out['Roster']['B2'].font.bold)
            self.assertEqual(out['Roster']['B3'].value,'New');self.assertEqual(out['Unrelated']['A2'].value,'Protected');self.assertEqual(out['Roster']['C2'].value,'Keep');out.close()
            with self.assertRaisesRegex(ValueError,'row absent'):patch_categories(p,'Roster',2,{99:'New'})
