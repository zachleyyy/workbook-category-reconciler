"""Synthetic XLSX fixture generator and offline CLI. Never changes inputs."""
import argparse, json, sys
from pathlib import Path
from workflow import run
from xlsx_io import workbook_bytes

FIXTURE = json.loads("{\"headers\":[\"employee_id\",\"category\",\"protected\"],\"target\":[[\"SYN-001\",null,\"Keep\"],[\"SYN-002\",\"Existing\",\"Keep\"],[\"SYN-003\",null,\"Keep\"]],\"source\":[[\"SYN-001\",\"DEMO-A\",\"Keep\"],[\"SYN-002\",\"DEMO-B\",\"Keep\"],[\"SYN-003\",\"DEMO-A\",\"Keep\"],[\"SYN-003\",\"DEMO-B\",\"Keep\"]],\"manifest\":{\"target\":\"target.xlsx\",\"source\":\"source.xlsx\",\"sheet\":\"Roster\",\"source_sheet\":\"Source\",\"policy\":{\"allowed_categories\":[\"DEMO-A\",\"DEMO-B\"],\"update_existing\":false}}}")

def fixture(directory):
    root = Path(directory)
    root.mkdir(parents=True, exist_ok=False)
    headers = FIXTURE['headers']
    for filename, sheet, key in [('target.xlsx','Roster','target'),('source.xlsx','Source','source')]:
        rows = [dict(zip(headers, row)) for row in FIXTURE[key]]
        (root / filename).write_bytes(workbook_bytes(headers, rows, sheet, filter_rows=False))
    (root / 'manifest.json').write_text(json.dumps(FIXTURE['manifest'],indent=2),encoding='utf-8')
    return {'synthetic':True,'manifest':str(root/'manifest.json')}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='action',required=True)
    f=sub.add_parser('fixture');f.add_argument('directory')
    r=sub.add_parser('run');r.add_argument('manifest');r.add_argument('output')
    a=p.parse_args(argv)
    try:
        result=fixture(a.directory) if a.action=='fixture' else run(a.manifest,a.output)
        print(json.dumps(result,indent=2))
        return 0
    except (ValueError,OSError,TypeError) as e:
        print('Rejected: '+str(e),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())

