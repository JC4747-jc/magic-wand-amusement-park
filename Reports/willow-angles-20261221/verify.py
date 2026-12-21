from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/willow-angles-20261221')
old=d.parent/'scene-map-20261220'
rev='cbc89b7a4fdc51db76d91b7352a493f91a9bd97d'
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
base=d.parent/'android-mark-20261221'
files=read(lab/'source-input.json')['payloadFiles']
expected=files[:-2]
assert len(files)==1862 and len(set(x['path'] for x in files))==1862
old=read(base/'candidate-input.json')['payloadFiles']
package=read(base/'acceptance.json')
tree=P('Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs')
delta=[(a,b) for a,b in zip(expected,old,strict=True) if a!=b]
assert package['source']==rev and len(delta)==1 and delta[0][0]['path']==delta[0][1]['path']==tree.as_posix()
assert delta[0][0]['sha256']==sha(tree)
assert sha(base/(base.name+'-r14')/'AllScenesValidation.apk')==package['sha256']
with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
 for x in old:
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
  for idx,x in enumerate(crops):strip.paste(x.resize((296,228),Image.Resampling.LANCZOS),(idx*296,j*228))
  arr=[np.asarray(x,dtype=int) for x in crops]
  changed=[int((abs(x-y).max(2)>16).sum()) for x,y in zip(arr,arr[1:])]
  motion[tag]=dict(sha256={x.name:sha(x) for x in paths},changed=changed)
  print(tag,changed)

  records.append(rec+['虚拟目标单次触发及状态通过',row[2],state[3],case+'-motion.png',sha(out/file),'未测'])
 if i<7:strip.save(d/(case+'-motion.png'))
sheet.save(d/'overview.png')
for n in ['samples.tsv','states.tsv','casts.tsv','routes.txt','result.txt']:shutil.copyfile(out/n,d/n)
with (d/'matrix.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f)
 w.writerow(['案例','编号','模拟手势','目标效果','编辑器','触发维度','截图延迟秒','对照拼图','中段原帧SHA256','PICO'])
 w.writerows(records)
e=dict(source=rev,motion=motion,run=run,sourceCount=len(expected),restored=len(before),minRAM=min(x['freeRAMGiB'] for x in stats['samples']),elapsed=stats['seconds'],hashes={p.name:sha(p) for p in [lab/'source-input.json',log/'unity.log',log/'resources.json',d/'matrix.csv',d/'routes.cs.txt',d/'routes.meta.txt']},tested=len(rows),physical=0,scope='Editor virtual test and synthetic joints, no camera recognition or PICO')

e['apk']=package['sha256']
e['mark']=[]
marks=[l.split('\t') for l in (out/'mark.tsv').read_text().splitlines()]
assert [l[0] for l in marks]==['Willow-C','Willow-C-end','Willow-D-start']
sheet=Image.new('RGB',(3*320,2*320))
for i,(tag,age,u,vertical,z) in enumerate(marks):
 a,b=[out/(tag+k+'.png') for k in ('','-off')]
 assert float(z)>0 and 0<float(u)<1 and 0<float(vertical)<1
 cx,cy=531,251 # fixed trunk crop in 768x432 captures; editor viewport has a different aspect
 on,off=[Image.open(x).convert('RGB') for x in (a,b)]
 diff=abs(np.asarray(on,dtype=int)-np.asarray(off,dtype=int)).max(2)
 roi=diff[cy-24:cy+24,cx-24:cx+24]
 for j,im in enumerate([on,off]):
  tile=im.crop((cx-40,cy-40,cx+40,cy+40))
  sheet.paste(tile.resize((320,320),Image.Resampling.NEAREST),(i*320,j*320))
 e['mark'].append(dict(frame=tag,on=sha(a),off=sha(b),cropCenter=[cx,cy],pixels=int((roi>12).sum()),maxDiff=int(roi.max()),outside=int((diff>12).sum()-(roi>12).sum())))
 print(tag,cx,cy,e['mark'][-1]['pixels'],e['mark'][-1]['outside'])
sheet.save(d/'mark.png')
shutil.copyfile(out/'mark.tsv',d/'mark.tsv')
e['treeDelta']=delta
e['baselineAPK']=e.pop('apk')
assert 'Room: layers persisted through D, cleared on input gap' in routes
for n in ['Room-D-end.png','Room-loss.png','Willow-C.png']:
 shutil.copyfile(out/n,d/n)
assert ImageChops.difference(*[Image.open(d/n).convert('RGB') for n in ['Room-D-end.png','Room-loss.png']]).getbbox()
previous=d.parent/'bridge-phases-20261221'
assert sha(previous/'evidence.json')=='52fbda7dcbd889147f86601f92dbd0b65cf8b91e09d19dbf151000020206e6a3'
e['baselineMark']=read(previous/'evidence.json')['mark']
assert all(i['pixels']>max(j['pixels'] for j in e['baselineMark']) and not i['outside'] for i in e['mark'])
e['angles']={}
e['sourceParent']='0fad9a0ca10122e4a7f7edceb2682c3423d63bff'
e['baselineSource']=e.pop('source')
assert hashlib.sha256(git('show',e['sourceParent']+':'+tree.as_posix())).hexdigest()==read(d/'baseline-evidence.json')['treeDelta'][0][0]['sha256']
tiles=Image.new('RGB',(3*240,3*240))
shutil.copyfile(out/'angles.tsv',d/'angles.tsv')
for i,row in enumerate((d/'angles.tsv').read_text().splitlines()):
 tag,size,fov,near=row.split()
 assert tag==f"angle-{[35,75,130][i//3]}-{[-55,0,55][i%3]}" and float(near)<.35
 a,b=[out/(tag+k+'.png') for k in ('','-off')]
 on,off=[Image.open(x).convert('RGB') for x in (a,b)]
 diff=abs(np.asarray(on,dtype=int)-np.asarray(off,dtype=int)).max(2)
 mask=diff>12
 pixels=int(mask.sum())
 tiles.paste(on.crop((324,156,444,276)).resize((240,240),Image.Resampling.NEAREST),((i%3)*240,(i//3)*240))
 e['angles'][tag]=dict(scale=float(size),on=sha(a),off=sha(b),pixels=pixels)
 print(tag,pixels,size)
tiles.save(d/'angles.png')
assert len(e['angles'])==9 and all(x['pixels']>0 for x in e['angles'].values())
baselineAngles=read(d/'baseline-evidence.json')
assert sha(d/'baseline-angles.png')==baselineAngles['hashes']['angles.png']
assert baselineAngles['hashes']['routes.cs.txt']==sha(d/'routes.cs.txt')
assert min(x['pixels'] for x in e['angles'].values())>=25
for cm in (35,75,130):
 counts=[e['angles'][f'angle-{cm}-{a}']['pixels'] for a in [-55,0,55]]
 assert min(counts)>=.4*max(counts)
e['priorAngles']=sha(d/'baseline-evidence.json')
e['hashes'].update({p.name:sha(p) for p in d.iterdir() if p.suffix in ('.png','.txt','.tsv','.csv')})
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
print(e['tested'],e['elapsed'],e['minRAM'])
