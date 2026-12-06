import json, subprocess, sys, tempfile, unittest
from pathlib import Path
from hashlib import sha256
class CLI(unittest.TestCase):
    def test_synthetic_fixture_run_preservation_and_conflicts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'fixture'
            def call(*args, expected=0):
                p=subprocess.run([sys.executable,'-B','demo.py',*map(str,args)],capture_output=True,text=True)
                self.assertEqual(p.returncode,expected,p.stderr)
                return p
            call('fixture',root)
            before={p.name:sha256(p.read_bytes()).hexdigest() for p in root.iterdir()}
            out=Path(tmp)/'review.xlsx'
            report=json.loads(call('run',root/'manifest.json',out).stdout)
            self.assertEqual(report['status'],'review_ready')
            self.assertTrue(any('conflict' in a['status'] or 'ambiguous' in a['status'] for a in report['audit']))
            self.assertEqual(before,{p.name:sha256(p.read_bytes()).hexdigest() for p in root.iterdir()})
            original=out.read_bytes()
            call('run',root/'manifest.json',out,expected=2)
            call('fixture',root,expected=2)
            self.assertEqual(original,out.read_bytes())

