def normalize_id(value):
    """Trim/casefold strings; never discard leading zeros or punctuation."""
    if value is None:
        return ''
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ValueError('IDs must be text or integer, not float/bool')
    return str(value).strip().upper()

def build_index(records, keys):
    """Retain identical duplicates; keep conflicts explicitly, never last-wins."""
    index = {}
    for row in records:
        signature = tuple(sorted(row.items()))
        for key in set(normalize_id(row.get(k)) for k in keys) - {''}:
            bucket = index.setdefault(key, [])
            bucket.append((signature, row))
    return index

def lookup(index, key):
    records = index.get(normalize_id(key), [])
    if not records:
        return None, 'unmatched'
    unique = {sig for sig, row in records}
    if len(unique) != 1:
        return None, 'conflict'
    return records[0][1], 'duplicate_identical' if len(records)>1 else 'matched'

def reconcile(targets, sources, policy):
    if not isinstance(policy,dict) or set(policy)!={'allowed_categories','update_existing'} or not isinstance(policy['update_existing'],bool):
        raise ValueError('explicit allowed_categories and update_existing boolean required')
    allowed=policy['allowed_categories']
    if not isinstance(allowed,list) or not allowed or any(not isinstance(v,str) or not v.strip() for v in allowed):
        raise ValueError('allowed_categories must be a nonempty string list')
    index=build_index(sources,['employee_id'])
    counts={}
    for row in targets:
        k=normalize_id(row.get('employee_id')); counts[k]=counts.get(k,0)+1
    output=[]; audit=[]
    for i,row in enumerate(targets,2):
        updated=dict(row); key=normalize_id(row.get('employee_id'))
        match,status=lookup(index,key)
        if not key: status='missing_id'; match=None
        elif counts[key]>1: status='duplicate_target'; match=None
        if match is not None:
            value=match.get('category')
            if value not in allowed: status='category_not_allowed'
            elif row.get('category')==value: status='unchanged'
            elif row.get('category') not in (None,'') and not policy['update_existing']: status='existing_preserved'
            else: updated['category']=value;status='updated'
        output.append(updated);audit.append({'row':i,'status':status})
    return output,audit

from pathlib import Path
import json
from xlsx_io import read_table, digest, validate_output, publish, workbook_bytes


def manifest_path(base, raw):
    if not isinstance(raw,str) or not raw or Path(raw).is_absolute():raise ValueError('input paths must be relative to the manifest')
    result=(base/raw).resolve()
    if not result.is_relative_to(base.resolve()):raise ValueError('input path escapes manifest directory')
    return result


def checked_manifest(path, keys):
    path=Path(path).resolve()
    manifest=json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(manifest,dict) or set(manifest)!=set(keys):raise ValueError('manifest requires exactly: '+','.join(keys))
    return path,manifest


def ensure_unchanged(paths, before):
    after=[digest(p) for p in paths]
    if before!=after:raise ValueError('an input changed during processing; output held')
    return after

from xlsx_io import patch_categories

def run(manifest, output):
    manifest,m=checked_manifest(manifest,['target','source','sheet','source_sheet','policy'])
    target=manifest_path(manifest.parent,m['target']);source=manifest_path(manifest.parent,m['source'])
    paths=[manifest,target,source];validate_output(output,paths);before=[digest(p) for p in paths]
    headers,rows=read_table(target,m['sheet'],['employee_id','category'])
    _,sources=read_table(source,m['source_sheet'],['employee_id','category'])
    result,audit=reconcile(rows,sources,m['policy'])
    changes={i+2:r['category'] for i,r in enumerate(result) if r.get('category')!=rows[i].get('category')}
    data,proof=patch_categories(target,m['sheet'],headers.index('category')+1,changes)
    ensure_unchanged(paths,before)
    report={'status':'review_ready','workflow':'category_update','rows':len(result),'audit':audit,'preservation':proof,'input_sha256':before}
    return publish(output,data,report,paths)
