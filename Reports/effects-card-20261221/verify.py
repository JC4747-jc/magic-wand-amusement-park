from pathlib import Path as P
from PIL import Image,ImageDraw
import hashlib,json,subprocess,shutil,re,sys
d=P(__file__).resolve().parent
base=d.parent/'android-card-20261221'
project=P('D:/MagicMRSourceCandidate/20261120')
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
read=lambda p:json.loads(p.read_bytes())
apk=read(base/'acceptance.json')
rev='43dd22eb18ac8f41f2fe0abd1321db89836d7938'
assert apk['source']==rev and apk['sha256']==sha(base/(base.name+'-r14')/'AllScenesValidation.apk')
subprocess.run([sys.executable,base/'verify_inputs.py',rev],check=True,stdout=subprocess.PIPE)
assert sha(base/'candidate-input.json')==apk['proof']['candidate-input.json']
before=read(base/'before.json')
restored={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
assert before==restored and len(before)==1840
scenes=['Tree','Bugs','Statue','Room','Plant','Pet']
e=dict(source=rev,apk=apk['sha256'],inputs=1858,restored=1840,checks={},cases={})
shots={}
for suite,v in [('ab',1),('c',1),('d',1)]:
 run=d.name+'-'+suite+'-BridgeRoutes-v'+str(v)
 lab=d/run
 out=project/('.codex-tmp/park-bridge-route-checks-'+run)
 log=d.parent/'park-bridge-routes-20261122'/run
 files=read(lab/'source-input.json')['payloadFiles']
 assert files[:-2]==read(base/'candidate-input.json')['payloadFiles']
 assert [i['sha256'] for i in files[-2:]]==[sha(d/(suite+'.'+n+'.txt')) for n in ['cs','meta']]
 assert [i['path'] for i in files[-2:]]==['Assets/Editor/ParkBridgeRouteChecks.cs'+x for x in ['','.meta']]
 stats=read(log/'resources.json')
 assert stats['passed'] and not stats['guardStop'] and stats['sourceMetadataSha256'].lower()==sha(lab/'source-input.json')
 assert (out/'result.txt').read_text().startswith('PASS: original Bridge menu opened and returned from all six Park scenes')
 routes=(out/'routes.txt').read_text()
 effects=(out/'effects.txt').read_text().splitlines()
 rows=[l.split('\t') for l in (out/('swipes.tsv' if suite=='c' else 'casts.tsv')).read_text().splitlines()]
 if suite=='d':assert (out/'overlap.txt').read_text().splitlines()==[scene+' '+kind+' 24 safe' for scene in ('Statue','Room') for kind in ('fit','surface')]
 assert len(rows)==dict(ab=72,c=84,d=45)[suite] and len(effects)==(11 if suite=='d' else 12)
 for scene in scenes:
  assert 'Park'+scene+': saved Bridge route' in routes
  masks=['UI','loss','gap','far']+dict(ab=['slow'],c=['vertical','hold'],d=['slow','brief'])[suite]
  for sign in dict(ab=['1','2'],c=['1','-1'],d=['4'])[suite]:
   subset=[r for r in rows if r[:2]==[scene,sign] and r[2]!='cast']
   assert [x[2] for x in subset]==masks and all(x[3:]==(['0','0'] if suite=='c' else ['0']) for x in subset)
  casts=[r for r in rows if r[0]==scene and r[2]=='cast']
  assert [r[1] for r in casts]==(['1','-1'] if suite=='c' else ['1'] if suite=='d' and scene not in ['Statue','Room','Plant'] else ['1','2'])
  assert all(r[3]=='1' and int(r[4])>40 and 0<float(r[5])<=.15 for r in casts)
  if suite=='d' and scene in ['Statue','Room']:
   assert scene+' pending blocked, pinch anchored' in effects and any(l.startswith('Park'+scene+' 1 Confirm a ground') for l in effects)
  for letter in suite:
   prefix='Park'+scene+' '
   if suite=='c':
    traces=[l for l in effects if l.startswith(prefix)]
    assert len(traces)==2 and all('observed=True' in l for l in traces)
   else:
    step=1 if letter=='a' else len(casts)
    traces=[l for l in effects if l.startswith(prefix+str(step)+' ')]
    assert len(traces)==1
   file=out/('Park'+scene+dict(a='-1',b='-2',c='',d='-D')[letter]+'.png')
   shots[scene,letter]=file
   e['cases'][scene+letter]=dict(traces=traces,image=file.name,sha=sha(file))
 for f in out.iterdir():
  if f.suffix in ('.txt','.tsv'):shutil.copyfile(f,d/(suite+'-'+f.name))
 e['checks'][suite]=dict(run=run,minGiB=min(i['freeRAMGiB'] for i in stats['samples']),maxGap=max(float(x[5]) for x in rows if x[2]=='cast'),hashes={f.name:sha(f) for f in [lab/'source-input.json',log/'resources.json',log/'unity.log',*out.glob('*.txt'),*out.glob('*.tsv')]})
 print(suite,e['checks'][suite]['minGiB'],e['checks'][suite]['maxGap'])

subprocess.run([sys.executable,d/'willow.py'],check=True)
willow=read(d/'willow.json')['willow1']
assert [willow['actionsIncludingSetup'][k] for k in ('Appearance','Agency','Rule','Deconstruction')]==[3,1,1,1]
e['willow']=sha(d/'willow.json')
hci='eae26868f857a7607a9fa2973fe9bc88c0260740'
raw=subprocess.check_output(['git','show',hci+':Assets/Scripts/MagicMR/HciMeetingScenario.cs'])
for n in ['PinchGestureDetector','CircleGestureDetector','SwipeGestureDetector','FistBurstGestureDetector','StudySpec','GestureManager','PicoHandPoseGestureBridge','TabletopGestureRules','ParkController']:
 p='Assets/Scripts/MagicMR/'+n+'.cs'
 commit=hci if n not in ('TabletopGestureRules','ParkController') else rev
 src=subprocess.check_output(['git','show',commit+':'+p])
 e.setdefault('detectors',{})[n]=dict(commit=commit,sha256=hashlib.sha256(src).hexdigest())
doc=subprocess.check_output(['git','show',hci+':README.md'])
e['hciReadme']=hashlib.sha256(doc).hexdigest()
assert all(x in doc.decode('utf8') for x in ('响指 Snap','0.02 m','1.5 m/s'))
for name,parts in {
 'GestureManager':['m_SnapDetector.enabled = false','!poseBridge.OwnsFistBurst'],
 'StudySpec':['PinchDistanceThreshold = 0.055f','AppearanceTapMaxSeconds = 0.5f','SwipeSpeedThreshold = 0.85f','SwipeMinHorizontalRatio = 0.65f','FistMinHoldSeconds = 0.04f','FistMaxBurstSeconds = 0.55f'],
 'PinchGestureDetector':['heldFor < m_TapMaxSeconds'],
 'CircleGestureDetector':['state.PathLength >= m_MinPathLength','aspect <= m_MaxAspectRatio'],
 'SwipeGestureDetector':['speed < m_SwipeSpeedThreshold','horizRatio < m_MinHorizontalRatio'],
 'PicoHandPoseGestureBridge':['held > m_MaxBurstSeconds','held >= m_MinFistHoldSeconds'],
 'FistBurstGestureDetector':['held > m_MaxBurstSeconds','held >= m_MinFistHoldSeconds'],
 'TabletopGestureRules':['IsClosedCircle(circle)','HorizontalStroke(s)','StudySpec.AppearanceTapMaxSeconds','FistMaximumSeconds'],
 'ParkController':['rules.Step(frame.gesture)']
}.items():
 text=subprocess.check_output(['git','show',e['detectors'][name]['commit']+':Assets/Scripts/MagicMR/'+name+'.cs']).decode('utf8')
 assert all(x in text for x in parts),name
matches=re.findall(r'case HciMeetingScenario\.(\w+):\s+return "A(.*?)  B(.*?)  C(.*?)  D(.*?)";',raw.decode('utf8'))
mapping=dict(PixelCritter='Bugs',HistoricStatue='Statue',Bedroom='Room',DeskPlant='Plant',MangaPet='Pet',SeasonTree='Tree')
assert len(matches)==8 and {r[0] for r in matches}==set(mapping)|{'LighterDemon','WhompingWillow'}
e.update(hci=hci,requirements=hashlib.sha256(raw).hexdigest())
lines=['# HCI 手势与画面核对','',f'需求版本 {hci}，Android 源码 {rev}。A 捏合松开，B 画圈，C 横挥，D 握拳张开。','',
'六场景使用 Unity 虚拟目标和合成手势。打人柳使用固定图片推理和合成手势。每行只记录测试范围，全部缺少 PICO 实机验收。','',
'|案例|手势|目标|证据|','|---|---|---|---|']
for name,*labels in matches:
 for l,label in zip('abcd',labels):
  if name in mapping:
   key=mapping[name]+l
   group='ab' if l in 'ab' else l
   note=f'[{key}]({group}-effects.txt) '+ ' / '.join(e['cases'][key]['traces'])
  elif name=='WhompingWillow':note='[固定双目图 YOLO](willow1-result.txt)'
  else:note='用户暂停，未执行'
  lines.append('|'+ '|'.join([name,l.upper(),label,note.replace('|','/')])+'|')
(d/'matrix.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
assert len(shots)==24
for i in range(3):
 sheet=Image.new('RGB',(1280,416),'#151820')
 draw=ImageDraw.Draw(sheet)
 for j,scene in enumerate(scenes[i*2:i*2+2]):
  for k,l in enumerate('abcd'):
   x,y=k*320,j*208
   draw.text((x+10,y+4),scene+' / '+l.upper(),fill='white')
   with Image.open(shots[scene,l]) as im:
    im.thumbnail((318,180))
    sheet.paste(im,(x+160-im.width//2,y+22))
 sheet.save(d/f'sheet{i+1}.png')
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n',encoding='utf8')
