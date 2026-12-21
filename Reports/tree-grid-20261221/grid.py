from pathlib import Path as P
import json,hashlib,subprocess,os,shutil,collections
import numpy as np
source='84a513c5c799323957f754ccf1c1ed6e93009a83'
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
# Instrument a private copy only, leaving the production gate untouched.
start=program.index('    return new { item.Id')
program=program[:start]+'''    var l=File.ReadAllBytes(item.Left);
    var r=File.ReadAllBytes(item.Right);
    int reciprocal=samples.Count(p=>p.inlier && StereoPatchMatcher.ReturnsToSource(l,r,640,480,p.x,p.y,p.integerDisparity,p.verticalOffset));
'''+program[start:].replace('samples, supported };','samples, supported, reciprocal };')
code=matcher.read_text()
assert code.count('static bool ReturnsToSource(')==1
(w/matcher.name).write_text(code.replace('static bool ReturnsToSource(', 'public static bool ReturnsToSource('))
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
prior=read(checked('Reports/tree-mask-depth-20261221/evidence.json'))
assert hashlib.sha256(json.dumps(cases).encode()).hexdigest()==prior['caseHash']
original=cases[:]
for c in original:
 cases.append(dict(c,Id=c['Id']+'-inner',SpreadX=max(2,c['SpreadX']//2),SpreadY=max(2,c['SpreadY']//2)))
cases.extend([dict(c,Id=c['Id']+'-strict',CheckLeftRight=True) for c in cases[193:]])
(w/'in.json').write_text(json.dumps(cases))
env={**os.environ,'DOTNET_PROCESSOR_COUNT':'1','DOTNET_GCHeapHardLimit':'10000000'}
subprocess.run(['dotnet','build','Probe.csproj','-c','Release','--disable-build-servers','-m:1','-p:UseSharedCompilation=false'],cwd=w,env=env,timeout=45,check=True)
raw=subprocess.check_output(['dotnet',str(w/'bin/Release/net11.0/Probe.dll'),str(w/'in.json')],env=env,timeout=60)
(w/'out.json').write_bytes(raw)


rows=json.loads(raw)
assert len(rows)==579
results={}
for c,a,b,t in zip(original,rows[:193],rows[193:386],rows[386:],strict=True):
 i=c['Id']
 assert i==a['Id'] and b['Id']==i+'-inner'
 old=prior['records'][i]
 assert a['supported']==(old['gate']=='pass') and a['estimate']['depthMeters']==old['depth']
 ea,eb=a['estimate'],b['estimate']
 da,db=ea['depthMeters'],eb['depthMeters']
 retry=(a['failure']=='too few consistent stereo patches' and .2<=da<=3 and ea['confidence']>=.04)
 add=retry and b['supported'] and abs(db-da)<=.1*da
 assert t['Id']==i+'-inner-strict'
 dt=t['estimate']['depthMeters']
 strict=retry and t['supported'] and abs(dt-da)<=.1*da
 mask=masks[refs[c['Left']]]
 pts=[p for p in b['samples'] if p['inlier']]
 on=sum(int(mask[p['y'],p['x']]) for p in pts)
 tp=[p for p in t['samples'] if p['inlier']]
 ton=sum(int(mask[p['y'],p['x']]) for p in tp)
 kind='reference' if i in masks else 'matched' if old['iou']>=.5 else 'other'
 results[i]=dict(pair=old['pair'],kind=kind,center=[c['CenterX'],c['CenterY']],reciprocal=a["reciprocal"],base=a['supported'],baseDepth=da,baseCount=ea['acceptedSamples'],retry=retry,inner=b['supported'],innerDepth=db,innerCount=len(pts),innerOn=on,add=add,strictAdd=strict,strictDepth=dt,strictOn=ton,strictCount=len(tp))
summary={}
for kind in ['reference','matched','other']:
 group=[v for v in results.values() if v['kind']==kind]
 summary[kind]=dict(n=len(group),**{k:sum(v[k] for v in group) for k in ['base','retry','inner','add','strictAdd']},strictOff=sum(v['strictAdd'] and 2*v['strictOn']<=v['strictCount'] for v in group),lostIfReplaced=sum(v['base'] and not v['inner'] for v in group),backgroundAdds=sum(v['add'] and 2*v['innerOn']<=v['innerCount'] for v in group))
print(summary)
for k,v in results.items():
 if v['strictAdd']:print(k,v['kind'],v['pair'],v['strictDepth'],v['strictOn'],v['strictCount'])
# Deliberately unrelated right views. These are controls, not extra real observations.
right=[x['Right'] for x in original[-18:]]
assert len(set(right))==18
controls=[]
for shift in [1,9,17]:
 wrong=[dict(c,Right=right[(right.index(c['Right'])+shift)%18]) for c in original]
 assert all(a['Right']!=b['Right'] for a,b in zip(original,wrong))
 path=w/'control.json'
 path.write_text(json.dumps(wrong))
 run=lambda:subprocess.check_output(['dotnet',str(w/'bin/Release/net11.0/Probe.dll'),str(path)],env=env,timeout=30)
 first=run()
 eligible=[]
 passed=[]
 for a,c in zip(json.loads(first),wrong,strict=True):
  assert a['Id']==c['Id']
  if a['supported']:passed.append([a['Id'],a['reciprocal']])
  if a['failure']=='too few consistent stereo patches' and .2<=a['estimate']['depthMeters']<=3 and a['estimate']['confidence']>=.04:
   eligible.append((dict(c,SpreadX=max(2,c['SpreadX']//2),SpreadY=max(2,c['SpreadY']//2),CheckLeftRight=True),a['estimate']['depthMeters']))
 path.write_text(json.dumps([c for c,_ in eligible]))
 second=run()
 added=[]
 for b,(c,da) in zip(json.loads(second),eligible,strict=True):
  assert b['Id']==c['Id']
  if b['supported'] and abs(b['estimate']['depthMeters']-da)<=.1*da:added.append(c['Id'])
 controls.append(dict(shift=shift,n=len(wrong),passed=passed,retries=len(eligible),added=added,sha256=hashlib.sha256(first+second).hexdigest()))
 print(shift,len(passed),len(eligible),len(added))
assert summary['matched']['base']==24 and summary['matched']['strictAdd']==1 and summary['other']['strictAdd']==0
assert results['pilot-prior-1280-5-2']['strictOn']==8
for m in range(2,6):
 counts={k:sum(v['kind']==k and v['base'] and v['reciprocal']>=m for v in results.values()) for k in summary}
 counts['wrong']=sum(n>=m for c in controls for i,n in c['passed'])
 print(m,counts)
(d/'grid.json').write_text(json.dumps(dict(source=source,inputs=proof,controls=controls,summary=summary,cases=sha(w/'in.json'),response=sha(w/'out.json'),records=results),indent=2)+'\n')
