"""Materialize diagnostic annotations only, without modifying the active archive."""
import json
from pathlib import Path
from train_six_dev import ROOT, digest


def prepare_cases(workspace,names,report):
    import cv2
    labels=ROOT/'TrainingData/statue-overlap-20261218.json'
    assert digest(labels)=='e0e1cfb0f1865afdacdaa402d57d20032a0e215d451e6cfd6ad197d9e26d1b39'
    doc=json.loads(labels.read_bytes())
    source=ROOT/doc['source']
    assert not doc['training_approved'] and digest(source)==doc['source_sha256']
    held={str(r['id']):r for r in json.loads(source.read_bytes())['held']}
    folder=workspace/'diagnostic'
    (folder/'labels').mkdir(parents=True)
    files={}
    report.update(annotations=digest(labels),adapter=digest(__file__),sources={})
    assert names==['Statue','BronzeBeast']
    for key,boxes in doc['instances'].items():
        row=held[key]
        file=ROOT/row['path']
        assert digest(file)==row['sha256'] and row['status']=='HOLD_NOT_NEGATIVE'
        h,w=cv2.imread(str(file)).shape[:2]
        assert [w,h]==row['size']
        lines=[]
        for name,l,t,r,b in boxes:
            assert 0<=l<r<=w and 0<=t<b<=h
            lines.append(f'{names.index(name)} {(l+r)/(2*w):.9f} {(t+b)/(2*h):.9f} {(r-l)/w:.9f} {(b-t)/h:.9f}')
        target=folder/'labels'/(key+'.txt')
        target.write_text('\n'.join(lines)+'\n',encoding='ascii')
        for line,box in zip(target.read_text().splitlines(),boxes,strict=True):
            c,x,y,bw,bh=map(float,line.split())
            assert [names[int(c)],round((x-bw/2)*w),round((y-bh/2)*h),round((x+bw/2)*w),round((y+bh/2)*h)]==box
        report['sources'][key]=dict(source=row,label_sha256=digest(target),yolo=lines)
        files[key]=file
    return files

