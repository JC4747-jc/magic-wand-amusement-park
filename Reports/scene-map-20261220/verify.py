from pathlib import Path as P
import hashlib,json,subprocess
from PIL import Image,ImageDraw
d=P(__file__).resolve().parent
parent='0e0e7d483a89155f0c0f7f052c2d567690254e84'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=d.parent/'android-tide-20261220'
subprocess.run([__import__('sys').executable,str(source/'verify_inputs.py'),parent],check=True,stdout=subprocess.DEVNULL)
payload=read(source/'candidate-input.json')['payloadFiles']
scenes=[P(x).stem for x in read(source/'acceptance.json')['scenes'] if P(x).stem!='ForestBlockout']
plan=P('BRANCH_SCENE_PLAN.md').read_text(encoding='utf-8-sig').splitlines()
assert len(scenes)==14 and set(scenes)=={x.split('|')[1].strip() for x in plan[697:711]}
sheet=Image.new('RGB',(1008,4*166),(26,29,35))
draw=ImageDraw.Draw(sheet)
seen=set()
report=dict(parent=parent,plan=sha(P('BRANCH_SCENE_PLAN.md')),runs={},scenes={},effects=[])
changed=['Assets/Scripts/MagicMR/ParkActor.cs','Assets/Scripts/MagicMR/ParkController.cs','Assets/Editor/HciRoomMagicChecks.cs']
for i,check in enumerate(['LegacyStartup','BridgeRoutes','CaptureTimeline','SampleCaptureTimeline']):
 run=d.name+'-'+check+('-v5' if i==1 else '')
 b=d/run
 m=read(b/'source-input.json')
 project=P(m['candidateRoot'])
 log=d.parent/('park-bridge-routes-20261122' if i==1 else 'scene-startup-review-20261120')/run
 r=read(log/'resources.json')
 out=P(r['captures']+'-'+run)
 assert r['passed'] and not r['guardStop'] and r['exitCode']==0
 assert r['sourceMetadataSha256'].lower()==sha(b/'source-input.json') and r['launcherSha256'].lower()==sha(P('Tools/run_room_magic_review_bounded.ps1'))
 rows=m['payloadFiles']
 expected=[dict(item) for item in payload]
 if i==1:
  for item in expected:
   if item['path'] in changed:item['sha256']=sha(P(item['path']))
 assert rows[:1858]==expected and len(rows)==1858+2*(i==1)
 if i==1:
  for item in rows[1858:]:
   assert item['sha256']==sha(d/('routes.meta.txt' if item['path'].endswith('.meta') else 'routes.cs.txt'))
 result=(out/'result.txt').read_text(encoding='utf-8-sig').strip()
 assert result.startswith('PASS:' if i else 'PROBE_COMPLETE:')
 report['runs'][check]=dict(result=result,free=min(v['freeRAMGiB'] for v in r['samples']),files={p.name:sha(p) for p in [log/'resources.json',log/'unity.log',b/'source-input.json',*sorted(out.glob('*.*'))] if p.is_file()})
 if i==1:
  assert 'Preview body empty' in (out/'routes.txt').read_text()
  routes=(out/'routes.txt').read_text(encoding='utf-8-sig')
  assert 'until its manual confirmation' in routes
  (d/'routes.txt').write_text(routes)
 for p in sorted(out.glob('*.png')):
  name=p.stem if i<2 else ['DesktopCaptureDemo','SampleScene'][i-2]
  if i<2:
   assert name in scenes and name not in seen
   seen.add(name)
   if not i:
    a=read(p.with_suffix('.json'))
    assert a['scene']==name and a['errors']==0
    report['scenes'][name]={k:a[k] for k in ['projectComponents','activeCameras','errors','warnings']}
   else:
    assert name+': saved Bridge route' in routes
    report['scenes'][name]={'test':'virtual preview and return'}
   pos=scenes.index(name)
  else:
   pos=12+i
   assert 'mid-flight reset' in result and 'unscaled completion' in result
  x,y=pos%4*252,pos//4*166
  im=Image.open(p).convert('RGB')
  im.thumbnail((248,140))
  sheet.paste(im,(x+(252-im.width)//2,y))
  draw.text((x+6,y+144),name+(' card' if i>=2 else ''),fill='white')
assert seen==set(scenes)
base=read(d.parent/'android-stars-20261220/before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}==set(base)
sheet.save(d/'overview.png')
run=d.name+'-RoomMagic-v5'
log=d.parent/'room-effect-review-20261120'/run
r=read(log/'resources.json')
out=P(r['captures']+'-'+run)
b=d/run/'source-input.json'
assert read(b)['payloadFiles']==read(d/(d.name+'-BridgeRoutes-v5')/'source-input.json')['payloadFiles'][:1858]
assert r['sourceMetadataSha256'].lower()==sha(b) and r['passed'] and not r['guardStop']
assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
report['runs']['RoomMagic']=dict(free=min(x['freeRAMGiB'] for x in r['samples']),files={p.name:sha(p) for p in [b,log/'resources.json',log/'unity.log',*out.glob('*.*')] if p.is_file()})
shots=Image.new('RGB',(960,540))
for n,name in enumerate(['01-window-opening','02-window-detail-a','03-lamp','04-watercolor','05-cyber','06-candy','07-stopped','08-reset']):
 im=Image.open(out/(name+'.png')).convert('RGB')
 im.thumbnail((240,240))
 x,y=n%4*240,n//4*270
 shots.paste(im,(x+(240-im.width)//2,y))
 ImageDraw.Draw(shots).text((x+5,y+245),name,fill='white')
shots.save(d/'room.png')
old=project/'.codex-tmp'/('park-bridge-route-checks-'+d.name+'-BridgeRoutes')
new=P(str(old)+'-v5')
pair=Image.new('RGB',(768,432))
for i,root in enumerate([old,new]):
 f=root/'ParkRoom.png'
 report['scenes']['ParkRoom']['after' if i else 'before']=sha(f)
 pair.paste(Image.open(f).convert('RGB').crop((326,0,710,432)),(i*384,0))
pair.save(d/'preview.png')
cases=[
 ('暂停','',[]),
 ('Bridge 录制识别与模拟关节','willow-view',['willow-result.txt','willow-route.txt']),
 ('模拟关节，缺完整识别回放','bug-arcs',['checks.json']),
 ('Bridge 录制识别与模拟关节，人形','statue-rise',['trace.txt','result.txt']),
 ('Bridge 录制识别与模拟关节，旧版正式入口','room-gap',['trace.txt','result.txt']),
 ('桌面 YOLO 服务与模拟关节','flower-motion',['trace.txt']),
 ('桌面 YOLO 服务与模拟关节','pet-hearts',['cat-result.txt','dog-result.txt']),
 ('Bridge 录制识别与模拟关节','willow-view',['season-result.txt','season-route.txt'])]
for line,(scope,group,files) in zip(plan[311:319],cases):
 _,case,labels,*_=line.split('|')
 for letter,action in zip('ABCD',labels.split(' / ')):
  refs={}
  if '像素虫' in case and letter=='B':group='bugs-current'
  elif '像素虫' in case:group='bug-arcs'
  for filename in files:
   rel=f'Reports/{group}-20261220/{filename}'
   raw=subprocess.check_output(['git','show',parent+':'+rel])
   assert P(rel).read_bytes()==raw
   text=raw.decode('utf-8-sig')
   if filename.endswith('result.txt'):assert text.startswith('PASS:')
   if filename=='trace.txt':assert ['Appearance','Agency','Rule','Deconstruction']['ABCD'.index(letter)] in text
   if filename=='checks.json':assert ['appearance=pixel','switches=6','C orbit','D min coin']['ABCD'.index(letter)] in text
   refs[rel]=sha(P(rel))
  report['effects'].append(dict(case=case.strip(),gesture=letter,effect=action.strip(),historicalScope=scope,refs=refs,picoVerified=False))
assert len(report['effects'])==32
initial=read(d/(d.name+'-BridgeRoutes')/'source-input.json')['payloadFiles']
assert initial[:1858]==payload
for item in initial[1858:]:
 assert item['sha256']==sha(d/('routes.meta.txt' if item['path'].endswith('.meta') else 'routes-before.cs.txt'))
run=d.name+'-bridge'
log=d.parent/'bridge-room-chain-20261122'/run
r=read(log/'resources.json')
out=P(r['captures']+'-'+run)
mfile=d/run/'source-input.json'
m=read(mfile)
assert r['passed'] and not r['guardStop'] and r['sourceMetadataSha256'].lower()==sha(mfile)
assert m['payloadFiles'][:1858]==read(b)['payloadFiles'] and len(m['payloadFiles'])==1864
for item in m['payloadFiles'][1858:]:
 assert item['sha256']==hashlib.sha256(subprocess.check_output(['git','show',parent+':'+item['path']])).hexdigest()
fixture=d.parent/'room-passthrough-20261123-v2/editor-input.json'
assert sha(fixture)==m['replayBinding'].lower()
for item in read(fixture)['fixtureFiles']:
 assert sha(project/'.codex-tmp/park-room-chain-fixture'/item['path'])==item['sha256'].lower()
trace=(out/'trace.txt').read_text(encoding='utf-8-sig')
result=(out/'result.txt').read_text(encoding='utf-8-sig')
assert result.startswith('PASS:') and 'corner alpha=0.0000' in trace and 'selected target tracked, lamp cleared' in trace
C=[a.split() for a in trace.splitlines() if a.startswith('View view-3-')]
assert len(C)==20 and all(float(a[6])==1 for a in C) and float(C[0][7])==0 and float(C[-1][7])==1
panel=Image.new('RGB',(1088,264))
for j,k in enumerate([1,7,11,-1]):
 panel.paste(Image.open(out/C[k][1]).convert('RGB').crop((300,184,572,448)),(272*j,0))
panel.save(d/'bridge.png')
(d/'bridge-trace.txt').write_bytes((out/'trace.txt').read_bytes())
report['runs']['BridgeRoom']=dict(result=result,free=min(x['freeRAMGiB'] for x in r['samples']),files={p.name:sha(p) for p in [mfile,log/'resources.json',log/'unity.log',out/'trace.txt',out/'result.txt',*[out/a[1] for a in C]]})
for row in report['effects']:
 if '出租屋' in row['case']:row['refs']['Reports/'+d.name+'/bridge-trace.txt']=sha(d/'bridge-trace.txt')
print([row['case'] for row in report['effects'][::4]])
(d/'evidence.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
