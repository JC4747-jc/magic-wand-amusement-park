"""Keep supplemental stone controls and overlapping figures outside the training splits."""
import json
from pathlib import Path
from train_six_dev import ROOT, digest

LABELS=ROOT/'TrainingData/statue-groups-20261218.json'
PIN='9b565cc6fa51d89af1cfba660e05222d93e8249528b7707ea3594992745167a4'

def records():
    assert digest(LABELS)==PIN
    doc=json.loads(LABELS.read_bytes())
    assert not doc['training_approved']
    rows={}
    for batch in ('beast','places','outdoor','negative'):
        manifest=ROOT/f'TrainingData/statue-{batch}-20261217.json'
        for row in json.loads(manifest.read_bytes())['held']:
            key=str(row.get('id',row.get('image_id')))
            if key not in doc['instances']:continue
            assert key not in rows
            assert row['license'].startswith('https://creativecommons.org/licenses/by-sa/')
            assert row['author'].strip() and (row.get('source_page') or row['page']).startswith('https://')
            rows[key]=(row,doc['instances'][key])
    assert len(rows)==len(doc['instances'])==9
    return rows

def prepare_cases(workspace,names,report):
    import cv2
    assert names==['Statue','BronzeBeast']
    folder=workspace/'diagnostic/labels'
    folder.mkdir(parents=True)
    report.update(annotations=PIN,adapter=digest(__file__),sources={})
    files={}
    for key,(row,boxes) in records().items():
        file=ROOT/(row.get('path') or row['image_path'])
        assert digest(file)==row['sha256']
        h,w=cv2.imread(str(file)).shape[:2]
        assert [w,h]==row['size']
        lines=[]
        for name,l,t,r,b in boxes:
            assert 0<=l<r<=w and 0<=t<b<=h
            lines.append(f'{names.index(name)} {(l+r)/(2*w):.9f} {(t+b)/(2*h):.9f} {(r-l)/w:.9f} {(b-t)/h:.9f}')
        target=folder/(key+'.txt')
        target.write_bytes(''.join(s+'\n' for s in lines).encode())
        for line,box in zip(target.read_text().splitlines(),boxes,strict=True):
            c,x,y,bw,bh=map(float,line.split())
            assert [names[int(c)],round((x-bw/2)*w),round((y-bh/2)*h),round((x+bw/2)*w),round((y+bh/2)*h)]==box
        report['sources'][key]=dict(source=row,label_sha256=digest(target),yolo=lines)
        files[key]=file
    return files

if __name__=='__main__':
    from audit_statue_overlap import audit
    if not __debug__: raise RuntimeError('Assertions required')
    result=audit(records())
    print(json.dumps(result,indent=2))

