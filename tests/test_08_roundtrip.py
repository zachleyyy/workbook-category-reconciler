import unittest,tempfile,json
from pathlib import Path
from openpyxl import Workbook,load_workbook
from workflow import run
from xlsx_io import digest

def book(path,sheet,headers,rows):
    w=Workbook();s=w.active;s.title=sheet;s.append(headers)
    for row in rows:
        s.append(row)
        for c in s[s.max_row]:
            if isinstance(c.value,str):c.data_type='s'
    w.save(path);w.close()
class Integration(unittest.TestCase):
    def test_xlsx_roundtrip_and_no_source_modification(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d)
            book(d/'target.xlsx','Roster',['employee_id','category','protected'],[[' x1 ','Old','Hold'],['X2',None,'Hold']]);book(d/'source.xlsx','Source',['employee_id','category'],[['X1','=Literal & <New>']]);m={'target':'target.xlsx','source':'source.xlsx','sheet':'Roster','source_sheet':'Source','policy':{'allowed_categories':['=Literal & <New>'],'update_existing':True}}
            manifest=d/'manifest.json';manifest.write_text(json.dumps(m));inputs=[manifest]+list(d.glob('*.xlsx'));before=[digest(p) for p in inputs]
            out=d/'review.xlsx';report=run(manifest,out)
            self.assertEqual(before,[digest(p) for p in inputs]);self.assertEqual(report['status'],'review_ready');self.assertEqual(report['rows'],2)
            self.assertEqual(json.loads(out.with_suffix('.audit.json').read_text()),report)
            w=load_workbook(out);self.assertEqual(w['Roster']['B2'].value,'=Literal & <New>');self.assertEqual(w['Roster']['B2'].data_type,'s');self.assertEqual(w['Roster']['C2'].value,'Hold');w.close()
            self.assertTrue(any(a['status']=='updated' for a in report['audit']))
            duplicate=d/'second.xlsx';run(manifest,duplicate);self.assertEqual(out.read_bytes(),duplicate.read_bytes())
            with self.assertRaises(ValueError):run(manifest,out)
            self.assertEqual(before,[digest(p) for p in inputs])
    def test_manifest_validation_holds_output(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'manifest.json';p.write_text('{}');out=Path(d)/'review.xlsx'
            with self.assertRaises(ValueError):run(p,out)
            self.assertFalse(out.exists());self.assertFalse(out.with_suffix('.audit.json').exists())
