from assemble_six_r2 import *
from PIL import ImageDraw
run='six-win-compare-replay-r2-20261218-2'
folder=Path('.codex-tmp/yolo-training/artifacts')
d=json.loads((folder/run/'report.json').read_bytes())
from score_six_boxes import score
out=Path('Reports/six-r2-groups-20261218')
assert __debug__ and digest(folder/run/'report.json')=='85ac38616334542ab6bc43dfa795ec84870b98c4f2aa2ab9233fe64eec220103'
assert digest(DST)==d['archive'] and d['status']=='COMPARED_DEVELOPMENT_ONLY'
for k,v in d['inputs'].items():
    assert digest(Path('Tools' if k=='score_six_boxes.py' else 'object-detection-demo')/k)==v
runs={}
for key in [run,'room-win-r2-20261218-1','tree-win-r2-20261218-1']:
    file=folder/key/'report.json'
    result=json.loads(file.read_bytes())
    log=Path('Reports')/key/'resources.json'
    monitor=json.loads(log.read_text(encoding='utf-8-sig'))
    script='replay' if key==run else 'train'
    assert monitor['exitCode']==0 and not monitor['guardStop']
    assert monitor['runnerSha256']==result['runner']==digest(Path('Tools/'+script+'_six_r2.py'))
    assert monitor['launcherSha256']==digest(Path('Tools/'+script+'_six_r2_bounded.ps1'))
    rec=dict(report=digest(file),resources=digest(log),seconds=monitor['seconds'],
             minRAMGiB=min(t['freeRAMGiB'] for t in monitor['samples']),
             minGPUFreeMiB=min(t['gpu_free_bytes'] for t in result['samples'])//1048576)
    if key!=run:
        assert result['dev']==d['archive'] and len(result['metrics'])==20 and result['stats']['parameter_changed']
        rec.update(source=result['source'],options=result['options'],best=result['best'],batches=result['stats']['batches'])
    runs[key]=rec
print([(k,v['minRAMGiB'],v['minGPUFreeMiB']) for k,v in runs.items()])
with ZipFile(DST) as z:
    for p,ex in d['profiles'].items():
        keys={k for k in z.namelist() if k.startswith(p+'/valid/images/')}
        for mode,e in ex.items():
            name=p+'-win-'+mode
            model=folder/(name+'-20261218-1')
            assert digest(model/'report.json')==d['fits'][name]
            assert digest(model/'best.pt')==e['sha256']==json.loads((model/'report.json').read_bytes())['best']
            assert set(e['frames'])==keys
            sums={c:Counter() for c in CLASSES[p]}
            for k,v in e['frames'].items():
                raw=z.read(k)
                assert sha(raw)==v['image']
                w,h=Image.open(BytesIO(raw)).size
                gt=[]
                for line in z.read(lab(k)).splitlines():
                    c,x,y,a,b=map(float,line.split())
                    gt.append([CLASSES[p][int(c)],[(x-a/2)*w,(y-b/2)*h,(x+a/2)*w,(y+b/2)*h]])
                assert score(CLASSES[p],gt,v['detections'])==v['counts']
                for c,value in v['counts'].items():sums[c].update(value)
            assert sums==e['classes']
            print(p,mode,sum(sums.values(),Counter()),e['max_det'])
doc=dict(runs=runs,replay={k:d[k] for k in ('inputs','settings','profiles','fits','archive','torch','ultralytics')},deployment=False)
body=json.dumps(doc,sort_keys=True,indent=2).encode()+b'\n'
dest=out/'paired.json'
if not dest.exists():dest.write_bytes(body)
assert dest.read_bytes()==body
print(sha(body))


from PIL import ImageDraw
tiles=[]
with ZipFile(DST) as z:
 for p,ex in d['profiles'].items():
  a,b=ex.values()
  for key,x in a['frames'].items():
   y=b['frames'][key]
   if x['counts']==y['counts']:continue
   im=Image.open(BytesIO(z.read(key))).convert('RGB')
   gt=parse(z.read(lab(key)),CLASSES[p],im.size)
   row=Image.new('RGB',(900,217),'#131621')
   for i,boxes in enumerate([gt,x['detections'],y['detections']]):
    thumb=im.copy();thumb.thumbnail((298,195));g=ImageDraw.Draw(thumb)
    for j,item in enumerate(boxes):
     c=item[0];xy=item[-1]
     color=['cyan','yellow','magenta','lime'][j%4]
     l,t,u,v=[a*b/c for a,b,c in zip(xy,thumb.size*2,im.size*2)]
     g.rectangle((l,t,u,v),outline=color,width=2)
     g.text((l+1,t),c[:2],fill=color,stroke_width=1,stroke_fill='black')
    row.paste(thumb,(i*300,20))
    ImageDraw.Draw(row).text((i*300,1),['GT '+Path(key).stem,'prior','new'][i],fill='white')
   tiles.append(row)
for i in range(0,len(tiles),5):
 group=tiles[i:i+5];pic=Image.new('RGB',(900,len(group)*217))
 for j,row in enumerate(group):pic.paste(row,(0,217*j))
 pic.save(Path('.codex-tmp')/f'compare-r2-{i}.jpg',quality=94)
