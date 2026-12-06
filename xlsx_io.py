"""Bounded XLSX adapters. No macro, formula calculation, or arbitrary feature preservation."""
from pathlib import Path
from io import BytesIO
import hashlib
import json
import re
import zipfile
from xml.etree import ElementTree as ET
from openpyxl import load_workbook


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def validate_package(path):
    path=Path(path)
    if path.suffix.lower()!='.xlsx': raise ValueError('only plain .xlsx is supported; macros are held')
    allowed=re.compile(r'(\[Content_Types\]\.xml|_rels/\.rels|docProps/(app|core)\.xml|xl/(workbook\.xml|styles\.xml|sharedStrings\.xml|_rels/workbook\.xml\.rels|theme/theme1\.xml|worksheets/sheet[1-9][0-9]*\.xml))')
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        if len(set(names))!=len(names): raise ValueError('duplicate archive members')
        if any(not allowed.fullmatch(n) for n in names):raise ValueError('unsupported workbook part; preservation not verified')
        if sum(i.file_size for i in z.infolist())>25_000_000:raise ValueError('workbook exceeds 25 MB uncompressed contract')
        for n in names:
            data=z.read(n)
            if b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():raise ValueError('XML entities unsupported')
            tree=ET.fromstring(data)
            for element in tree.iter():
                tag=element.tag.rsplit('}',1)[-1]
                if tag in {'extLst','oleObjects','drawing','legacyDrawing','mergeCells','dataValidations','conditionalFormatting'} or (tag=='definedNames' and len(element)):raise ValueError('unsupported workbook structure')
                if tag=='Relationship' and element.get('TargetMode')=='External':raise ValueError('external relationships unsupported')
    return path


def read_table(path, sheet, required):
    validate_package(path)
    wb=load_workbook(path,data_only=False,read_only=False,keep_links=False)
    try:
        if sheet not in wb.sheetnames:raise ValueError('missing sheet: '+sheet)
        ws=wb[sheet]
        if ws.max_row>100000 or ws.max_column>100:raise ValueError('table dimensions exceed contract')
        headers=[c.value for c in ws[1]]
        if any(not isinstance(v,str) or not v.strip() for v in headers):raise ValueError('blank or invalid header')
        if len(set(headers))!=len(headers):raise ValueError('duplicate headers')
        if set(required)-set(headers):raise ValueError('missing columns: '+','.join(sorted(set(required)-set(headers))))
        rows=[]
        for cells in ws.iter_rows(min_row=2):
            if any(c.data_type=='f' for c in cells):raise ValueError('formula input unsupported')
            values=[c.value for c in cells]
            rows.append(dict(zip(headers,values)))
        return headers,rows
    finally:wb.close()

from datetime import datetime
from openpyxl import Workbook


def deterministic_zip(data):
    """Stable bytes under the pinned runtime, not across arbitrary library versions."""
    out=BytesIO()
    with zipfile.ZipFile(BytesIO(data)) as source, zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as target:
        for name in sorted(source.namelist()):
            info=zipfile.ZipInfo(name,(2000,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            target.writestr(info,source.read(name))
    return out.getvalue()


def workbook_bytes(headers, rows, sheet='Review', filter_rows=True):
    wb=Workbook();ws=wb.active;ws.title=sheet
    wb.properties.created=wb.properties.modified=datetime(2000,1,1)
    for row in [headers]+[[r.get(h) for h in headers] for r in rows]:
        ws.append(row)
        for cell in ws[ws.max_row]:
            if isinstance(cell.value,str):cell.data_type='s'
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter
    for cell in ws[1]:
        cell.font=Font(bold=True,color='FFFFFF');cell.fill=PatternFill('solid',fgColor='24465C')
    for i,header in enumerate(headers,1):
        values=[str(header)]+[str(row.get(header) or '') for row in rows]
        ws.column_dimensions[get_column_letter(i)].width=min(40,max(14,max(map(len,values))+3))
    ws.freeze_panes='A2'
    if filter_rows:ws.auto_filter.ref=ws.dimensions
    raw=BytesIO();wb.save(raw);wb.close()
    # openpyxl updates modified on save: replace only our own newly generated metadata.
    source=zipfile.ZipFile(BytesIO(raw.getvalue()));fixed=BytesIO()
    with source,zipfile.ZipFile(fixed,'w',zipfile.ZIP_DEFLATED) as z:
        for name in source.namelist():
            data=source.read(name)
            if name=='docProps/core.xml':
                tree=ET.fromstring(data)
                for el in tree:
                    if el.tag.rsplit('}',1)[-1] in {'created','modified'}:el.text='2000-01-01T00:00:00Z'
                data=ET.tostring(tree,encoding='utf-8')
            z.writestr(name,data)
    return deterministic_zip(fixed.getvalue())


def validate_output(output, inputs):
    output=Path(output)
    if output.suffix.lower()!='.xlsx':raise ValueError('output must be .xlsx')
    audit=output.with_suffix('.audit.json')
    if not output.parent.is_dir():raise ValueError('output parent must already exist')
    protected={Path(p).resolve() for p in inputs}
    if output.resolve() in protected or audit.resolve() in protected:raise ValueError('output aliases an input')
    if output.exists() or audit.exists() or output.is_symlink() or audit.is_symlink():raise ValueError('output or audit already exists; no overwrite')
    return output,audit


def publish(output, data, report, inputs):
    output,audit=validate_output(output,inputs)
    report=dict(report,output_sha256=hashlib.sha256(data).hexdigest())
    encoded=(json.dumps(report,sort_keys=True,indent=2,ensure_ascii=True)+'\n').encode('utf-8')
    created=[]
    try:
        for path,payload in [(output,data),(audit,encoded)]:
            with path.open('xb') as stream:
                created.append(path);stream.write(payload)
    except BaseException:
        for path in created:path.unlink(missing_ok=True)
        raise
    return report

from openpyxl.utils.cell import get_column_letter, column_index_from_string
import posixpath


def patch_categories(path, sheet, category_column, changes):
    """Patch only approved category cells, proving every other member unchanged."""
    validate_package(path)
    ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    ridns='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
    with zipfile.ZipFile(path) as z:
        members={n:z.read(n) for n in z.namelist()}
        workbook=ET.fromstring(members['xl/workbook.xml'])
        sheets=[el for el in workbook.findall('m:sheets/m:sheet',ns) if el.get('name')==sheet]
        if len(sheets)!=1:raise ValueError('sheet mapping unresolved')
        rid=sheets[0].get(ridns)
        rels=ET.fromstring(members['xl/_rels/workbook.xml.rels'])
        destinations=[r.get('Target') for r in rels if r.get('Id')==rid]
        if len(destinations)!=1:raise ValueError('sheet relationship unresolved')
        target=destinations[0]
        member=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
        if member not in members or not member.startswith('xl/worksheets/'):raise ValueError('unsupported sheet relationship')
        root=ET.fromstring(members[member]); original=ET.fromstring(members[member])
        allowed={get_column_letter(category_column)+str(row):value for row,value in changes.items()}
        if any(not isinstance(v,str) for v in allowed.values()):raise ValueError('category must be text')
        rows={int(row.get('r')):row for row in root.findall('m:sheetData/m:row',ns)}
        for number,value in sorted(changes.items()):
            if number not in rows:raise ValueError('category row absent')
            row=rows[number];coord=get_column_letter(category_column)+str(number)
            found=[c for c in row if c.tag=='{'+ns['m']+'}c' and c.get('r')==coord]
            if len(found)>1:raise ValueError('duplicate cell coordinate')
            if found:cell=found[0]
            else:
                cell=ET.Element('{'+ns['m']+'}c',{'r':coord})
                insert=len(row)
                for i,c in enumerate(row):
                    letters=re.sub(r'[0-9]','',c.get('r','A1'))
                    if column_index_from_string(letters)>category_column:insert=i;break
                row.insert(insert,cell)
            for child in list(cell):cell.remove(child)
            cell.set('t','inlineStr')
            inline=ET.SubElement(cell,'{'+ns['m']+'}is');text=ET.SubElement(inline,'{'+ns['m']+'}t')
            text.set('{http://www.w3.org/XML/1998/namespace}space','preserve');text.text=value
        def without_approved(tree):
            for row in tree.findall('m:sheetData/m:row',ns):
                for cell in list(row):
                    if cell.get('r') in allowed:row.remove(cell)
            return ET.tostring(tree)
        if without_approved(original)!=without_approved(ET.fromstring(ET.tostring(root))):raise ValueError('non-category XML changed')
        result=BytesIO()
        with zipfile.ZipFile(result,'w') as out:
            for info in z.infolist():
                out.writestr(info,ET.tostring(root,encoding='utf-8',xml_declaration=True) if info.filename==member and changes else members[info.filename])
    payload=result.getvalue()
    with zipfile.ZipFile(BytesIO(payload)) as check:
        if set(check.namelist())!=set(members):raise ValueError('archive membership changed')
        if any(check.read(n)!=data for n,data in members.items() if n!=member):raise ValueError('unapproved archive member changed')
    return payload, {'approved_member':member,'approved_cells':sorted(allowed),'unmodified_members':len(members)-1}
