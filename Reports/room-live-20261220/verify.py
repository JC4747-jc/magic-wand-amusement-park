from pathlib import Path as P
import json,hashlib,subprocess,sys,shutil
d=P('Reports/room-live-20261220')
a=P('Reports/android-lake-20261220')
run=d.name+'-r1'
r=d/run
project=P('D:/MagicMRSourceCandidate/20261120')
log=P('Reports/bridge-room-chain-20261122')/run
parent='16e3ce3900f666f943ae7d360acce519ed5179c0'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(k):return hashlib.sha256(subprocess.check_output(['git','show',parent+':'+k])).hexdigest()
subprocess.run([sys.executable,str(a/'verify_inputs.py'),parent],stdout=subprocess.DEVNULL,check=True)
src=read(r/'source-input.json')
rows=src['payloadFiles']
assert len(rows)==1864 and rows[:1858]==read(a/'candidate-input.json')['payloadFiles']
assert all(blob(x['path'])==x['sha256'] for x in rows[1858:])
base=read(a/'before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ('Assets','Packages','ProjectSettings') for x in (project/f).rglob('*') if x.is_file()}==set(base)
assert sha(r/'frame.png')=='53c6fb4bda1c757c90610ff889ec3f0f582bce835b4eb578e24fad08350da694'
svc=read(r/'service-resources.json')
assert not svc['guardStops'] and svc['nativeExit']==0 and svc['sourceBase']==parent
assert all(blob('object-detection-demo/'+k)==v for k,v in svc['inputs'].items())
assert sha(r/'service.log')==svc['serviceLogSha256']
res=read(log/'resources.json')
assert res['passed'] and not res['guardStop'] and res['sourceMetadataSha256'].lower()==sha(r/'source-input.json')
from PIL import Image
from pathlib import Path as P
out=P('D:/MagicMRSourceCandidate/20261120/.codex-tmp/bridge-room-chain-checks-room-live-20261220-r1')
sheet=Image.new('RGB',(1020,640))
for i,n in enumerate(['swan-lake-palm','swan-lake-release','swan-lake-wall','passthrough-idle','room-main','recognized-room-effects']):
 im=Image.open(out/(n+'.png')).convert('RGBA')
 print(n,im.size,im.getchannel('A').getbbox())
 im.thumbnail((340,320))
 sheet.paste(im.convert('RGB'),(340*(i%3)+(340-im.width)//2,320*(i//3)))
sheet.save('Reports/room-live-20261220/views.png')
trace=(out/'trace.txt').read_text(encoding='utf-8-sig')
assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
path=out/'live-picf-replies.jsonl'
responses=[json.loads(l) for l in path.read_text().splitlines()]
assert len(responses)==72
for i,f in enumerate(responses):
 assert f['frame_id']==i+1 and f['scene']=='room' and f['status']=='OK' and f['weights_sha256']==svc['inputs']['yolov8n.pt']
 assert (f['width'],f['height'])==(640,480) and len(f['detections'])==1 and f['detections'][0]['class']=='chair'
 if i:assert responses[i-1]['timestamp']<f['timestamp']
ids={f['detections'][0]['instance_id'] for f in responses}
assert len(ids)==1
for marker in ['All four effects coexisted','production target timeout cleared A/B/C/D and manual plane','Restored Room '+next(iter(ids))+' after 3 acknowledged replies','Fresh A changed','B still required wall placement']:
 assert marker in trace
assert [line.split()[1] for line in trace.splitlines() if line.startswith('Accepted ')]==['Appearance','Agency','Rule','Deconstruction','Appearance']
for name in ['result.txt','trace.txt','room-main.png','recognized-room-effects.png']:shutil.copyfile(out/name,d/name)
e=dict(parent=parent,scope='Repeated Playroom color frame, public stereo fixture, synthetic hands and head, live CPU YOLO, no PICO',android=read(a/'acceptance.json')['sha256'],inputs=svc['inputs'],restored=len(base),minFreeGiB=min(x['freeRAMGiB'] for x in svc['samples']+res['samples']),responses=len(responses),identity=sorted(ids),routerLog=svc['testLogSha256'],hashes={p.name:sha(p) for p in [r/'source-input.json',r/'service.log',r/'service-resources.json',r/'frame.png',log/'resources.json',log/'unity.log',path,*out.glob('*.png'),*out.glob('*.txt')]})
(d/'checks.json').write_text(json.dumps(e,indent=2)+'\n')
print(e['minFreeGiB'],len(rows),len(responses))
