from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/jelly-rim-20261221')
old=d.parent/'scene-map-20261220'
rev='b2e640d08693319b641fc0318f04fe3133981494'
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
base=d.parent/'android-pet-20261221'
files=read(lab/'source-input.json')['payloadFiles']
expected=files[:-4]
assert len(files)==1864 and len(set(x['path'] for x in files))==1864
old=read(d.parent/'jelly-exit-20261221/jelly-exit-20261221-BridgeRoutes-v2/source-input.json')['payloadFiles'][:-2]
package=read(base/'acceptance.json')
shaderPath='Assets/MagicMR/NaturalJellyfish.shader'
assert package['source']=='6dc80968f7cb38cb687ed71b9bd5db2122c4230d'
assert len(expected)==len(old)
assert [(a['path'],a['sha256']) for a,b in zip(expected,old) if a!=b]==[(shaderPath,sha(P(shaderPath)))]
assert next(i for i in old if i['path']==shaderPath)['sha256']==hashlib.sha256(git('show',rev+':'+shaderPath)).hexdigest()
assert all(a['path']==b['path'] for a,b in zip(expected,old))
assert sha(base/(base.name+'-r14')/'AllScenesValidation.apk')==package['sha256']
with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
 for x in old:
  proc.stdin.write((rev+':'+x['path']+'\n').encode());proc.stdin.flush()
  oid,kind,size=proc.stdout.readline().split()
  assert kind==b'blob' and hashlib.sha256(proc.stdout.read(int(size))).hexdigest()==x['sha256'],x['path']
  assert proc.stdout.read(1)==b'\n'
 proc.stdin.close()
 assert proc.wait()==0
assert [i['sha256'] for i in files[-4:-2]]==[sha(d/n) for n in ['routes.cs.txt','routes.meta.txt']]
assert [i['path'] for i in files[-4:-2]]==['Assets/Editor/ParkBridgeRouteChecks.cs'+e for e in ['','.meta']]
assert [i['path'] for i in files[-2:]]==['Assets/Editor/TestPriorJellyfish.shader'+e for e in ['','.meta']]
assert [i['sha256'] for i in files[-2:]]==[sha(d/n) for n in ['baseline.txt','baseline.meta.txt']]
assert (d/'baseline.txt').read_bytes()==git('show',rev+':'+shaderPath).replace(b'Shader "MagicMR/NaturalJellyfish"',b'Shader "Hidden/TestPriorJellyfish"')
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
timeline=[line.split('\t') for line in (out/'timeline.tsv').read_text().splitlines()]
assert len(timeline)==112
shutil.copyfile(out/'timeline.tsv',d/'timeline.tsv')
details=[]
sheet=Image.new('RGB',(4*296,7*168))
records=[]
for i,case in enumerate(cases+['Lighter']):
 prev=None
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
  file=case+'-'+key+'-peak.png'
  im=Image.open(out/file).convert('RGB')
  assert im.size==(768,432) and im.getbbox()
  if prev:assert ImageChops.difference(im,prev).getbbox()
  prev=im
  sheet.paste(im.resize((296,166)),(296*j,168*i))
  phases=[]
  images=[]
  for phase,entry in zip(('before','early','peak','end'),timeline[4*k:4*k+4],strict=True):
   tag,frame,seconds,age,revision=entry
   assert tag==case+'-'+key+'-'+phase
   if phases:assert int(frame)>phases[-1]['frame'] and float(seconds)>phases[-1]['seconds']
   source=out/(tag+'.png')
   img=Image.open(source).convert('RGBA')
   assert img.size==(768,432) and img.getbbox()
   images.append(img)
   shutil.copyfile(source,d/source.name)
   phases.append(dict(file=source.name,sha256=sha(source),frame=int(frame),seconds=float(seconds),age=float(age),revision=int(revision)))
  assert phases[0]['age']==-1 and phases[1]['age']>=.179 and abs(phases[2]['age']-float(state[3]))<.002 and phases[3]['age']>=1.249
  assert phases[0]['revision']==int(row[5]) or phases[0]['revision']<int(row[5])
  assert phases[2]['revision']==int(state[2])
  # Only flag low visual response. Idle motion and UI can also alter pixels.
  def changes(a,b):
   diff=ImageChops.difference(a,b)
   return sum(ImageChops.lighter(ImageChops.lighter(diff.getchannel(0),diff.getchannel(1)),ImageChops.lighter(diff.getchannel(2),diff.getchannel(3))).histogram()[16:])
  changed=[changes(images[0],x) for x in images[1:]]
  details.append(dict(scene=case,key=key,label=rec[0],gesture=rec[2],effect=rec[3],samples=phases,changed=changed))
  records.append(rec+['虚拟目标单次触发及状态通过',row[2],state[3],file,sha(d/file),'未测'])
sheet.save(d/'overview.png')
for n in ['states.tsv','casts.tsv','routes.txt','result.txt']:shutil.copyfile(out/n,d/n)
with (d/'matrix.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f)
 w.writerow(['案例','编号','模拟手势','目标效果','编辑器','触发维度','截图延迟秒','截图','SHA256','PICO'])
 w.writerows(records)
e=dict(source=rev,shader=sha(P(shaderPath)),prior_apk_without_change=package['sha256'],run=run,sourceCount=len(expected),restored=len(before),minRAM=min(x['freeRAMGiB'] for x in stats['samples']),elapsed=stats['seconds'],hashes={p.name:sha(p) for p in [lab/'source-input.json',log/'unity.log',log/'resources.json',d/'matrix.csv',d/'routes.cs.txt',d/'routes.meta.txt']},tested=len(rows),physical=0,scope='Editor virtual test and synthetic joints, no camera recognition or PICO')
e.update(details=details,raw={n:sha(d/n) for n in ('timeline.tsv','routes.txt','result.txt','casts.tsv','states.tsv','overview.png')})
assert 'Room Stop and Rule redispatch reused rig' in routes
shutil.copyfile(out/'exit.tsv',d/'exit.tsv')
samples=[list(map(float,line.split())) for line in (d/'exit.tsv').read_text().splitlines()]
unique={}
for row in samples:
 assert unique.setdefault(row[0],row)==row
samples=list(unique.values())
assert all(x[0]<y[0] and x[1]<y[1] for x,y in zip(samples,samples[1:]))
assert samples[-1][2]==0 and all(x[2]>=y[2] for x,y in zip(samples,samples[1:]))
fade=[r for r in samples if 0<r[2]<1]
assert len(fade)>=3 and len(set(r[3] for r in fade))>=3 and fade[0][4]>fade[-1][4]
e['exit']=dict(trace=sha(d/'exit.tsv'),fadeSamples=len(fade),firstZero=next(r[1] for r in samples if r[2]==0),pictures={})
for name in ['beforeStop','front','side','below','front-old','side-old','below-old','retreat','off','restart']:
 file=name+'.png'
 shutil.copyfile(out/file,d/file)
 im=Image.open(d/file).convert('RGB')
 assert im.size==(400,400)
 bounds=im.getbbox()
 if name=='off':assert not bounds
 else:assert bounds and min(bounds[:2])>0 and max(bounds[2:])<400,(file,bounds)
 e['exit']['pictures'][file]=dict(bounds=bounds,sha256=sha(d/file))
assert sha(d/'front.png')==sha(d/'restart.png')
print(e['exit']['fadeSamples'],e['exit']['firstZero'])
print(sorted((max(v['changed']),v['scene'],v['key']) for v in details)[:8])
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
print(e['tested'],e['elapsed'],e['minRAM'])
