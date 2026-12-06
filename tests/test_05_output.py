import unittest,tempfile,json
from pathlib import Path
from io import BytesIO
from openpyxl import load_workbook
from xlsx_io import workbook_bytes,publish,validate_output
class OutputSafety(unittest.TestCase):
    def test_formula_injection_is_literal_and_bytes_are_deterministic(self):
        values=['=1+1','+SUM(A1)','-2+3','@SUM(A1)','\t=1+1']
        rows=[{'text':v} for v in values]
        a=workbook_bytes(['text'],rows);b=workbook_bytes(['text'],rows)
        self.assertEqual(a,b)
        w=load_workbook(BytesIO(a));cells=list(w.active.iter_rows(min_row=2))
        self.assertEqual([r[0].value for r in cells],values)
        self.assertTrue(all(r[0].data_type=='s' for r in cells));w.close()
    def test_output_no_overwrite_alias_and_sidecar_conflict(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'review.xlsx';src=Path(d)/'source.xlsx';src.write_bytes(b'unchanged')
            for bad in [src,Path(d)/'wrong.xlsm',Path(d)/'absent'/'review.xlsx']:
                with self.subTest(path=str(bad)),self.assertRaises(ValueError):validate_output(bad,[src])
            report=publish(p,b'synthetic',{'status':'review_ready'},[src])
            self.assertEqual(json.loads(p.with_suffix('.audit.json').read_text()),report)
            with self.assertRaises(ValueError):publish(p,b'other',{},[src])
            self.assertEqual(p.read_bytes(),b'synthetic');self.assertEqual(src.read_bytes(),b'unchanged')
            p.unlink()
            with self.assertRaises(ValueError):publish(p,b'other',{},[src])
