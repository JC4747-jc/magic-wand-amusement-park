"""Select only unassigned held Commons photos before decoding any pixels."""
from pathlib import Path
import hashlib,json
if not __debug__:raise RuntimeError('Assertions required')
def sha(b):return hashlib.sha256(b).hexdigest()
def keys(x):
    return {(k,str(x[k])) for k in ('id','sha256','source_page') if x.get(k)}
def main():
    root=Path('.codex-tmp/yolo-training')
    pool=root/'density-pool.json'
    prior=json.loads(pool.read_bytes())
    assert len(prior)==299
    photos={x['sha256'] for x in prior}
    cov=Path('Reports/six-review-674-20261218/coverage.json')
    rows=json.loads(cov.read_bytes())['rows']
    blocked={('sha256',x['image']) for x in rows}
    held=[]
    exposed=[]
    inputs={}
    for p in sorted(Path('TrainingData').glob('*.json')):
        if not any(k in p.name for k in ('plant','room')):continue
        raw=p.read_bytes()
        doc=json.loads(raw)
        if not isinstance(doc,dict):continue
        inputs[p.as_posix()]=sha(raw)
        for x in doc.get('records',[]):
            if not isinstance(x,dict):continue
            blocked.update(keys(x))
            if x.get('split')=='test' and x.get('sha256') in photos:
                exposed.append(dict(manifest=p.as_posix(),id=x['id'],sha256=x['sha256'],
                    viewed='original_and_thumbnail' if x['id']==78768271 else 'thumbnail'))
        for x in doc.get('held',[]):
            if isinstance(x,dict) and x.get('status')=='HOLD_NOT_NEGATIVE' and len(keys(x))==3:
                held.append(x)
    accepted={tuple(sorted(keys(x))) for x in held if not keys(x)&blocked}
    safe=[]
    for x in prior:
        if tuple(sorted(keys(x))) not in accepted:continue
        path=Path(x['path']).resolve()
        assert path.is_relative_to(root.resolve()) and sha(path.read_bytes())==x['sha256']
        safe.append(x)
    assert not any(keys(x)&blocked for x in safe)
    assert not photos.intersection({r['image'] for r in rows})
    assert len(exposed)==26
    (root/'density-held-only.json').write_bytes(json.dumps(safe,sort_keys=True).encode())
    audit=dict(pool_sha=sha(pool.read_bytes()),inputs=inputs,coverage=sha(cov.read_bytes()),prior=len(prior),
        excluded_test=exposed,eligible_for_inspection_only=len(safe),
        safe_sha=sha((root/'density-held-only.json').read_bytes()))
    Path('Reports/plant-dense-20261218/screen.json').write_bytes((json.dumps(audit,indent=2)+'\n').encode())
    print(len(safe),len(exposed))
if __name__=='__main__':main()
