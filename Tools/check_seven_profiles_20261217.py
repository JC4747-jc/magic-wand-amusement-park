"""Independent readback and source-coordinate comparison. Run at project root."""
import json
from collections import Counter
from zipfile import ZipFile
from pathlib import Path
import yaml
from prepare_seven_profiles_20261217 import BASE, FIELD, LEGACY, NAMES, PINS, build, digest, require

TARGET = BASE / 'seven-profiles-20261217.zip'


def verify():
    rebuilt = build()
    with ZipFile(TARGET) as z, ZipFile(FIELD) as field, ZipFile(LEGACY) as prior:
        require(z.testzip() is None and z.namelist()==sorted(rebuilt), 'zip inventory')
        require(all(z.read(k)==v for k,v in rebuilt.items()), 'rebuild')
        raw = z.read('index.json')
        require(digest(raw)=='3c150f6c5595bb5fa419fc1dcda157629ad208e6b7915df44e5792b4e4317c76', 'index')
        data = json.loads(raw)
        records = data['records']
        images = {r['image_sha256'] for r in records}
        held = {r['image_sha256'] for r in data['legacy_not_exported']}
        require(len(images)==591 and not images.intersection(held), 'split leak')
        for task, names in NAMES.items():
            cfg = yaml.safe_load(z.read(task+'/data.yaml'))
            require(cfg==dict(train='train/images',val='valid/images',test='test/images',names=names), task)
        for r in records:
            p,s,k = r['profile'],r['split'],r['id']
            for kind in ('image','label'):
                n = r[kind]
                require(n.startswith(f'{p}/{s}/{kind}s/{k}.') and digest(z.read(n))==r[kind+'_sha256'], n)
                if r['cohort']=='field':
                    require(z.read(n)==field.read(n),n)
                elif r['cohort']=='legacy':
                    require(z.read(n)==prior.read(n),n)
                if r['cohort']!='field':
                    require(s=='train',n)
            lines = z.read(r['label']).decode().splitlines()
            require(len(lines)==len(r['classes']),k)
            for line,c in zip(lines,r['classes']):
                i,x,y,w,h=map(float,line.split())
                require(i==NAMES[p].index(c) and w>0 and h>0 and x-w/2>=-1e-6 and y-h/2>=-1e-6
                        and x+w/2<=1.000001 and y+h/2<=1.000001,k)
        room,_,pet = [json.loads(Path(path).read_bytes()) for path in PINS]
        old = {r['image_id']:r for r in room['records']+pet['records'] if r['split']=='train'}
        new = {r['id']:r for r in records if r['cohort'] in ('pet-v2','room-development')}
        require(len(old)==91 and old.keys()==new.keys(),'train set')
        for k,r in new.items():
            source = old[k]
            require(source['sha256']==r['image_sha256'],k)
            for line,box in zip(z.read(r['label']).splitlines(),source['boxes'],strict=True):
                i,x,y,w,h=map(float,line.split())
                corners = [x-w/2,y-h/2,x+w/2,y+h/2]
                require(i==box['class_id'] and all(abs(a-b)<1e-6 for a,b in
                        zip(corners,box['xyxy_normalized'],strict=True)),k)
        points = 'pet/sources/face-points.json'
        orig = json.loads(field.read(points))['points']
        require(json.loads(z.read(points))['points']==orig | {k:[None]*len(r['classes'])
                for k,r in new.items() if r['profile']=='pet'},'face points')
        print(len(z.namelist()),digest(raw),digest(TARGET.read_bytes()))
        print(Counter(r['split'] for r in records),len(held))


if __name__=='__main__':
    verify()

