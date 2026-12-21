"""Diagnostic replay of the original 175 boxes and selected live PICF positions."""
import hashlib,json,subprocess,collections
from pathlib import Path as P
d=P(__file__).resolve().parent
source='186a4524c5ecf0c65a15ab32f1c6770105cc2556'
work=P('.codex-tmp/tree-miti-scale-20261221')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def checked(n):
 p=P(n)
 assert subprocess.check_output(['git','show',source+':'+p.as_posix()])==p.read_bytes()
 return json.loads(p.read_bytes())
scale=checked('Reports/tree-miti-scale-20261221/results.json')
for k,h in scale['probe'].items():assert sha(work/k)==h
assert scale['caseHash']==sha(work/'cases.json')
assert subprocess.check_output(['git','show',source+':Assets/Scripts/Perception/Stereo/StereoPatchMatcher.cs'])==(work/'StereoPatchMatcher.cs').read_bytes()
assert hashlib.sha256(subprocess.check_output(['git','show',source+':Assets/Scripts/Perception/ParkStereoReceiver.cs'])).hexdigest()==scale['receiver']
cases=json.loads((work/'cases.json').read_bytes())
info={b['case']:b for rows in scale['groups'].values() for r in rows for b in r['boxes']}
refs={k:json.loads(P(f'Reports/public-tree-miti360-{k}-20261122/result.json').read_bytes())['observations'] for k in ('pilot','confirm')}
assert len({c['Left'] for c in cases})<=18 and len(cases)==175
origin={}
for c in cases:
 group=c['Id'].split('-')[0]
 folder=P(c['Left']).parent.name
 origin[group,folder]=c
 for side in ['Left','Right']:
  p=P(c[side])
  assert sha(p)==refs[group][int(folder)-1]['files'][p.name]
for size in (640,960):
 live=checked(f'Reports/tree-picf-scale-20261221/picf-{size}.json')
 for row in live['samples']:
  last=row['frames'][-1]
  if not last['selected']:continue
  b,=[b for b in row['detections'] if b['instance_id']==last['selected']]
  base=origin[row['batch'],row['folder']]
  n=f"live-{size}-{row['batch']}-{row['folder']}"
  x,y,u,v=b['bbox']
  assert u-x>=100 and v-y>=100
  cases.append(dict(base,Id=n,CenterX=round((x+u)/2),CenterY=round((y+v)/2),SpreadX=24,SpreadY=16))
  info[n]=dict(failure=None,depth=float(last['depth']),iou=row['selectedIoU'],xyxy=b['bbox'])
jobs=[]
for c in cases:
 jobs.append(c)
 if info[c['Id']]['failure']:continue
 for i,(dx,dy) in enumerate([(0,0),(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,-1),(-1,1),(1,1)]):
  x,y,u,v=info[c['Id']]['xyxy']
  sx=min(72,int((u-x)/4));sy=min(48,int((v-y)/4))
  jobs.append(dict(c,Id=c['Id']+':'+str(i),CheckLeftRight=True,CenterX=c['CenterX']+dx*sx,CenterY=c['CenterY']+dy*sy))
path=work/'support.json'
path.write_text(json.dumps(jobs))
raw=subprocess.check_output(['dotnet',str(work/'bin/Release/net11.0/Probe.dll'),str(path)],timeout=55)
results={r['Id']:r for r in json.loads(raw)}
assert len(results)==len(jobs)
out=dict(source=source,matcher=scale['probe'],receiver=scale['receiver'],inputHash=sha(path),outputHash=hashlib.sha256(raw).hexdigest(),jobs=len(jobs),records={})
for c in cases:
 n=c['Id']
 b=info[n]
 ref=results.pop(n)
 assert ref['failure']==b['failure']
 if ref['failure']:continue
 z=ref['estimate']['depthMeters']
 assert abs(z-b['depth'])<.0001
 regions=[]
 for i in range(9):
  r=results.pop(n+':'+str(i))
  e=r['estimate']
  regions.append(dict(depth=e['depthMeters'],matches=e['acceptedSamples'],failure=r['failure'],support=not r['failure'] and abs(z-e['depthMeters'])<=.12))
 row=dict(depth=z,match=b['iou']>=.5,regions=regions,support=sum(r['support'] for r in regions),central=regions[0]['support'])
 out['records'][n]=row
 print(n,round(z,3),row['match'],row['support'],''.join('+' if r['support'] else '-' for r in regions))
assert not results
(d/'support.json').write_text(json.dumps(out,indent=1)+'\n')

