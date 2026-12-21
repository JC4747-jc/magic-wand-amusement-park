from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/room-menu-20261221')
old=d.parent/'scene-map-20261220'
rev='4ced67fc1ea868822d5f2d1929198a5700622713'
git=lambda *args:subprocess.check_output(['git',*args])
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import sys,shutil
v=int(sys.argv[1])
run=d.name+'-BridgeRoutes-v'+str(v)
lab=d/run
project=P('D:/MagicMRSourceCandidate/20261120')
out=project/('.codex-tmp/park-bridge-route-checks-'+run)
log=d.parent/'park-bridge-routes-20261122'/run
base=d.parent/'android-spell-20261221'
files=read(lab/'source-input.json')['payloadFiles']
expected=files[:-2]
assert len(files)==1862 and len(set(x['path'] for x in files))==1862
old=read(base/'candidate-input.json')['payloadFiles']
assert len(expected)==1860
delta={x['path'] for x in expected if x not in old}
actor='Assets/Scripts/MagicMR/ParkActor.cs'
ui='Assets/Scripts/Perception/ParkSharedInterface.cs'
assert delta=={actor,ui,'Assets/Scripts/MagicMR/RoomPhotoTransfer.cs','Assets/Editor/RoomSpellPreview.cs','Assets/Editor/RoomSpellPreview.cs.meta'}
with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
 for x in expected:
  if x['path']==ui:
   assert x['sha256']==sha(P(ui))
   continue
  proc.stdin.write((rev+':'+x['path']+'\n').encode());proc.stdin.flush()
  oid,kind,size=proc.stdout.readline().split()
  assert kind==b'blob' and hashlib.sha256(proc.stdout.read(int(size))).hexdigest()==x['sha256'],x['path']
  assert proc.stdout.read(1)==b'\n'
 proc.stdin.close()
 assert proc.wait()==0
assert [i['sha256'] for i in files[-2:]]==[sha(d/n) for n in ['routes.cs.txt','routes.meta.txt']]
assert [i['path'] for i in files[-2:]]==['Assets/Editor/ParkBridgeRouteChecks.cs'+e for e in ['','.meta']]
before=read(base/'before.json')
restored={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
assert before==restored and len(before)==1840
stats=read(log/'resources.json')
assert stats['passed'] and not stats['guardStop'] and stats['sourceMetadataSha256'].lower()==sha(lab/'source-input.json')
assert (out/'result.txt').read_text().startswith('PASS: original Bridge menu opened and returned from all six Park scenes')
rows=[l.split('\t') for l in (out/'casts.tsv').read_text().splitlines()]

from PIL import Image,ImageChops
import csv
states=[l.split('\t') for l in (out/'states.tsv').read_text().splitlines()]
routes=(out/'routes.txt').read_text()
cases=['Tree','Bugs','Statue','Room','Plant','Pet','Willow']
labels=['四季树','像素虫','历史石像','出租屋','桌面植物','漫画萌宠','打人柳','打火机·焦炭小恶魔']
effects=['动漫季 拟人 春夏秋冬 风吹落叶','8bit 卡顿舞 眩晕 爆金币','卡通 伸懒腰 讲史 荷花许愿树','水彩或赛博 落地窗 水母灯 糖果雨','选中 拟人说话 长大或幼苗 去掉效果','漫画描边 梦境泡 戳破 好感+1','黑暗风 枝条抽打 树疤呼吸 封印宝箱','焦炭火 翅膀咳嗽烟 躲闪 爆炸净化开花']
assert len(rows)==len(states)==28
sheet=Image.new('RGB',(4*296,7*168))
records=[]
import numpy as np
samples=[x.split('\t') for x in (out/'samples.tsv').read_text().splitlines()]
assert len(samples)==84
motion={}

for i,case in enumerate(cases+['Lighter']):
 prev=None
 strip=Image.new('RGB',(4*296,4*228))
 for j,key in enumerate('ABCD'):
  k=4*i+j
  rec=[labels[i],key,['捏合松开','指尖画圈','张掌横挥','握拳张开'][j],effects[i].split()[j]]
  if i==7:
   records.append(rec+['暂停','','','','','未测'])
   continue
  row=rows[k]
  state=states[k]
  assert row[:2]==state[:2]==[case,str(j+1)]
  assert row[2]==['Appearance','Agency','Rule','Deconstruction'][j]
  assert int(state[2])>int(row[5]) and float(state[3])>.3
  assert 'Park'+('Tree' if case=='Willow' else case)+': saved Bridge route' in routes
  file=case+'-'+key+'.png'
  im=Image.open(out/file).convert('RGB')
  assert im.size==(768,432) and im.getbbox()
  if prev:assert ImageChops.difference(im,prev).getbbox()
  prev=im
  sheet.paste(im.resize((296,166)),(296*j,168*i))
  group=samples[3*k:3*k+3]
  tag=case+'-'+key
  assert [x[0] for x in group]==[tag+'-'+suffix for suffix in ('before','start','end')]
  assert float(group[0][1])==-1 and .14<=float(group[1][1])<float(state[3])<float(group[2][1])
  assert int(group[0][2])<int(group[1][2])<int(group[2][2])
  paths=[out/(x[0]+'.png') for x in group]
  paths.insert(2,out/file)
  images=[Image.open(x).convert('RGB') for x in paths]
  assert all(x.size==(768,432) for x in images)
  crops=[x.crop((330,64,710,356)) for x in images]
  if case=='Room':
   for idx,x in enumerate(crops):strip.paste(x.resize((296,228),Image.Resampling.LANCZOS),(idx*296,j*228))
  motion[tag]={x.name:sha(x) for x in paths}
 if case=='Room':strip.save(d/'room.png')
for name in ['samples.tsv','casts.tsv','states.tsv','routes.txt','result.txt','continuity.tsv']:
 shutil.copyfile(out/name,d/name)
samples=[x.split('\t') for x in (d/'continuity.tsv').read_text().splitlines()]
assert [a[0] for a in samples]==['end1','end2','gap2','end3','gap3','end4','gap4']
for k,a in enumerate(samples):
 assert float(a[3])<=.15 and a[5]=='1' and a[8]=='True'
 assert (float(a[2])>.15)==(k==6)
 assert (a[6]=='True')==(1<=k<=5) and (a[7]=='True')==(3<=k<=5)
assert int(samples[5][4])>int(samples[3][4])>int(samples[1][4])>0
assert len(motion)==28
e=dict(source=rev,run=run,tested=28,inputs=len(expected),restored=len(before),minRAM=min(x['freeRAMGiB'] for x in stats['samples']),elapsed=stats['seconds'],hashes={p.name:sha(p) for p in [lab/'source-input.json',log/'unity.log',log/'resources.json',d/'continuity.tsv',d/'routes.cs.txt',d/'routes.meta.txt',out/'Room-timeout.png']},motion=motion)
prior=d.parent/'room-swan-motion-20261221'
control=read(prior/'evidence.json')
prev=read(prior/control['run']/'source-input.json')['payloadFiles']
assert len(prev)==len(files) and [x['path'] for x,y in zip(prev,files) if x!=y]==[ui,'Assets/Editor/ParkBridgeRouteChecks.cs']
assert control['actor']==sha(P(actor))
e['actor']=control['actor']
e['control']=sha(prior/'evidence.json')
shutil.copyfile(out/'sweep.tsv',d/'sweep.tsv')
e['hashes']['sweep.tsv']=sha(d/'sweep.tsv')
arr=np.loadtxt(d/'sweep.tsv').reshape(3,63,24,4)
assert np.array_equal(arr[:,:,:,:3],np.indices((3,63,24)).transpose(1,2,3,0))
ratios=arr[:,:,:,3]
assert np.isfinite(ratios).all() and ratios.min()>=0 and ratios.max()<=1
assert (ratios[:,61]==1).all() and np.array_equal(ratios[:,60],ratios[:,62])
pair=Image.new('RGB',(4*480,3*270))
metrics=[]
for j,track in enumerate(ratios[:,:61]):
 for idx,step in enumerate([0,30,60,61]):
  name=out/f'sweep-{j}-{step}.png'
  e['hashes'][name.name]=sha(name)
  shot=Image.open(name).convert('RGB')
  assert shot.size==(768,432)
  pair.paste(shot.resize((480,270),Image.Resampling.LANCZOS),(480*idx,270*j))
 delta=np.abs(np.diff(track,axis=0))
 metrics.append(dict(min=float(track.min()),max=float(track.max()),partial=int(((track>0)&(track<1)).sum()),maxStep=float(delta.max()),changed=int((np.ptp(track,axis=0)>.001).sum())))
pair.save(d/'comparison.png')
print(metrics)
assert all(m['min']==0 and m['max']==1 and m['partial']>0 and m['changed']>0 and m['maxStep']<.05 for m in metrics)
assert all(np.max(abs(ratios[j,:61]-ratios[j-1,:61]))>.1 for j in (1,2))
e['interface']=sha(P(ui))
shutil.copyfile(out/'menu.tsv',d/'menu.tsv')
e['hashes']['menu.tsv']=sha(d/'menu.tsv')
menu=np.loadtxt(d/'menu.tsv')
print(menu)
assert menu.shape==(3,4) and np.all(np.diff(menu[:,1])<0) and np.all(menu[:,2]>.01) and np.all(menu[:,3]>=17)
controlOut=project/('.codex-tmp/park-bridge-route-checks-'+control['run'])
pair=Image.new('RGB',(768,864))
counts=[]
changes=[]
for i,folder in enumerate([controlOut,out]):
 name='sweep-2-60.png'
 assert sha(folder/name)==[control,e][i]['hashes'][name]
 pic=Image.open(folder/name).convert('RGB')
 pair.paste(pic,(0,i*432))
 region=np.asarray(pic)[210:237,274:309]
 counts.append(int((region.min(axis=2)>140).sum()))
 # At 60 and 61 the eye and drop phase match. The only change is closing the lake.
 closed=folder/'sweep-2-61.png'
 assert sha(closed)==[control,e][i]['hashes'][closed.name]
 off=np.asarray(Image.open(closed).convert('RGB'),int)[210:237,274:309]
 changes.append(int((np.abs(region-off).max(axis=2)>40).sum()))
pair.save(d/'menu.png')
print(counts)
print(changes)
assert changes[0]<.15*35*27 and changes[1]>.85*35*27
assert counts[1]>3*counts[0]
e['swanToggle']=changes
e['swanLight']=counts
e.update(layouts=metrics,closedRestored=True,reopenedMatched=True)
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
print(e['tested'],e['minRAM'])
