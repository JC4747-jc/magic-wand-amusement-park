from pathlib import Path as P
import json,hashlib,subprocess,os,shutil,collections
import numpy as np
source='5230a6dd182f0834c442bd5dbcc2a8d1091e772b'
d=P(__file__).resolve().parent
w=P('.codex-tmp')/d.name
w.mkdir(parents=True,exist_ok=True)
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
proof={}
def checked(path):
 p=P(path)
 assert p.read_bytes()==subprocess.check_output(['git','show',source+':'+p.as_posix()])
 proof[p.as_posix()]=sha(p)
 return p
scale=P('Reports/tree-miti-scale-20261221')
models=read(checked(scale/'confirm.json'))['models']
for m in models:assert sha(P(m['path']))==m['sha256']
assert read(checked('object-detection-demo/scene_profiles.json'))['tree']['weights'] is None
matcher=checked('Assets/Scripts/Perception/Stereo/StereoPatchMatcher.cs')
receiver=checked('Assets/Scripts/Perception/ParkStereoReceiver.cs').read_text()
support=read(checked('Reports/tree-stereo-support-20261221/comparison.json'))
assert support['matcher']==sha(matcher)
for n in ('NuGet.Config','Probe.csproj'):shutil.copyfile(checked(scale/(n+'.txt')),w/n)
shutil.copyfile(matcher,w/matcher.name)
program=checked(scale/'Program.cs.txt').read_text()
gate=program[program.index('string DepthFailure'):].rstrip()[:-1].strip()
assert gate in receiver and 'HasTreeStereoSupport' in receiver
program=program.replace('return new { item.Id, estimate, failure, samples };','''bool supported = failure==null && StereoPatchMatcher.HasTreeStereoSupport(
        File.ReadAllBytes(item.Left),File.ReadAllBytes(item.Right),640,480,samples);
    return new { item.Id, estimate, failure, samples, supported };''')
(w/'Program.cs').write_text(program)
stats=read(checked(scale/'results.json'))
casesFile=P('.codex-tmp')/scale.name/'cases.json'
assert sha(casesFile)==stats['caseHash']
cases=read(casesFile)
masks={}
refs={}
for group in ['pilot','confirm']:
 folder=P('Reports/public-tree-miti360-'+group+'-20261122')
 meta=folder/'result.json'
 proof[meta.as_posix()]=sha(meta)
 assert sha(meta)=={'pilot':'379b04bbf7938962d1a10017ac1a2db574bda39291d2213e3c4b8eab0ee97d24','confirm':'79554307925187427caa204d634e17ff4ab5c9bad414a10ef2f0f4d2d7d53e25'}[group]
 for o in read(meta)['observations']:
  root=folder/o['folder']
  for n in ('left.gray','right.gray','left-mask.gray','left.jpg'):assert sha(root/n)==o['files'][n]
  mask=np.fromfile(root/'left-mask.gray',np.uint8).reshape(480,640)>127
  yy,xx=np.where(mask)
  x,y,u,v=o['annotationBox']
  assert (xx.min(),yy.min(),xx.max()+1,yy.max()+1)==(x,y,u,v)
  key=group+'-'+o['folder']
  masks[key]=mask
  refs[str(root/'left.gray')]=key
  cases.append(dict(Id=key,Left=str(root/'left.gray'),Right=str(root/'right.gray'),CenterX=round((x+u)/2),CenterY=round((y+v)/2),SpreadX=min(24,int((u-x)*.3)-5),SpreadY=min(16,int((v-y)*.3)-4),Fx=o['intrinsics'][0],Baseline=o['baselineMetres'],CheckLeftRight=False,MinDepth=.2,MaxDepth=3))
assert len(cases)==193 and len(masks)==18
(w/'in.json').write_text(json.dumps(cases))
env={**os.environ,'DOTNET_PROCESSOR_COUNT':'1','DOTNET_GCHeapHardLimit':'10000000'}
subprocess.run(['dotnet','build','Probe.csproj','-c','Release','--disable-build-servers','-m:1','-p:UseSharedCompilation=false'],cwd=w,env=env,timeout=45,check=True)
raw=subprocess.check_output(['dotnet',str(w/'bin/Release/net11.0/Probe.dll'),str(w/'in.json')],env=env,timeout=60)
(w/'out.json').write_bytes(raw)

boxes={b['case']:b for g in stats['groups'].values() for r in g for b in r['boxes'] if b.get('case')}
records={}
pairs={k:dict(matches=0,localized=0,majority=0) for k in masks}
for r,c in zip(json.loads(raw),cases,strict=True):
 i=c['Id']
 assert r['Id']==i
 k=refs[c['Left']]
 ok=r['supported']
 pts=[(p['x'],p['y']) for p in r['samples'] if p['inlier']]
 hits=sum(int(masks[k][y,x]) for x,y in pts)
 majority=2*hits>len(pts)
 rec=dict(pair=k,depth=r['estimate']['depthMeters'],gate='pass' if ok else r['failure'] or 'reciprocal',onMask=hits,inliers=len(pts),majority=majority)
 records[i]=rec
 if i in masks:
  pairs[k]['reference']=rec
  continue
 assert ok==support['records'].get(i,{}).get('accepted',False)
 rec['iou']=boxes[i]['iou']
 if rec['iou']>=.5:
  pairs[k]['matches']+=1
  pairs[k]['localized']+=int(ok)
  pairs[k]['majority']+=int(ok and majority)
assert sum(v['matches'] for v in pairs.values())==71
assert sum(v['majority'] for v in pairs.values())==24
assert sum(v['reference']['gate']=='pass' for v in pairs.values())==5
assert len(records)==193 and sum(v['localized'] for v in pairs.values())==24
out=dict(source=source,inputs=proof,caseHash=sha(w/'in.json'),responseHash=sha(w/'out.json'),pairs=pairs,records=records)
(d/'evidence.json').write_text(json.dumps(out,indent=2)+'\n')
