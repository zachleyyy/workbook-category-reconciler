from pathlib import Path
import argparse,json
from demo import fixture
from workflow import run
from xlsx_io import read_table
from review_html import page
def demo(output):
    root=Path(output);root.mkdir(parents=True,exist_ok=False)
    fixture(root/'inputs');report=run(root/'inputs/manifest.json',root/'review.xlsx')
    _,before=read_table(root/'inputs/target.xlsx','Roster',['employee_id','category'])
    _,after=read_table(root/'review.xlsx','Roster',['employee_id','category'])
    rows=[{'ID':a['employee_id'],'Before':b.get('category') or '(blank)','After':a.get('category') or '(blank)','Decision':r['status'],'Protected':a['protected']} for b,a,r in zip(before,after,report['audit'])]
    (root/'review.html').write_text(page('Change one cell. Preserve the workbook.','An explicit category policy fills an empty value, preserves an existing category and holds a contradictory source match for review.',{'Input rows':len(rows),'Approved cells':len(report['preservation']['approved_cells']),'Untouched ZIP members':report['preservation']['unmodified_members']},[('Before and after',rows),('Preservation proof',[{'Approved member':report['preservation']['approved_member'],'Approved cells':', '.join(report['preservation']['approved_cells'])}])]),encoding='utf-8')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description="Generate a fresh synthetic review example");p.add_argument('--output',required=True);a=p.parse_args()
    try:print(json.dumps(demo(a.output),indent=2))
    except (ValueError,OSError) as e:p.exit(2,str(e)+'\n')
