from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/matrix-5c6afcdb')
old=d.parent/'scene-map-20261220'
rev='69bd2b2a4f945af6dc15f3d57e2c61b61147ff55'
git=lambda *args:subprocess.check_output(['git',*args])
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import sys,shutil
v=int(sys.argv[1])
trials=d.parent/'pet-dream-gap-20261222'
run=trials.name+'-BridgeRoutes-v'+str(v)
lab=trials/run
project=P('D:/MagicMRSourceCandidate/20261120')
out=project/('.codex-tmp/park-bridge-route-checks-'+run)
log=d.parent/'park-bridge-routes-20261122'/run
base=d.parent/'android-gap-20261222'
files=read(lab/'source-input.json')['payloadFiles']
expected=files[:-2]
assert len(files)==1862 and len(set(x['path'] for x in files))==1862
old=read(base/'candidate-input.json')['payloadFiles']
package=read(base/'acceptance.json')
assert package['source']==read(base/'candidate-input.json')['gitHead'] and package['source']==rev and expected==old
assert sha(base/(base.name+'-r17')/'AllScenesValidation.apk')==package['sha256']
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
effects=['动漫季 拟人 春夏秋冬 风吹落叶','8bit 卡顿舞 眩晕 爆金币','卡通 伸懒腰 原创故事 荷花许愿树','切换风格 极光雪山湖 水母灯 糖果雨','选中 拟人说话 长大或幼苗 去掉效果','漫画描边 梦境泡 戳破 好感+1','黑暗风 枝条抽打 树疤呼吸 封印宝箱','焦炭火 翅膀咳嗽烟 躲闪 爆炸净化开花']
assert len(rows)==len(states)==40
def choose(items):
 result=[]
 for case in cases:
  four=[r[:] for r in items if r[0]==('Cat48' if case=='Pet' else case)]
  assert len(four)==4
  for row in four:row[0]=case
  result.extend(four)
 return result
rows,states=choose(rows),choose(states)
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
  assert row[6].startswith('Accepted:') and int(row[3])>0
  assert int(state[2])>int(row[5]) and float(state[3])>.3
  assert 'Park'+('Tree' if case=='Willow' else case)+': saved Bridge route' in routes
  file=case+'-'+key+'.png'
  srcfile=file.replace('Pet-','Cat48-')
  im=Image.open(out/srcfile).convert('RGB')
  assert im.size==(768,432) and im.getbbox()
  if prev:assert ImageChops.difference(im,prev).getbbox()
  prev=im
  shutil.copyfile(out/srcfile,d/file)
  records.append(rec+['虚拟目标单次触发及状态通过',row[2],state[3],file,sha(d/file),'未测'])
for n in ['states.tsv','casts.tsv','routes.txt','result.txt']:shutil.copyfile(out/n,d/n)
with (d/'matrix.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f)
 w.writerow(['案例','编号','模拟手势','目标效果','编辑器','触发维度','截图延迟秒','截图','SHA256','PICO'])
 w.writerows(records)
assert sha(P('Tools/run_room_magic_review_bounded.ps1'))==stats['launcherSha256'].lower()
e=dict(source=rev,apk=package['sha256'],run=run,sourceCount=len(expected),restored=len(before),minRAM=min(x['freeRAMGiB'] for x in stats['samples']),elapsed=stats['seconds'],hashes={p.name:sha(p) for p in [lab/'source-input.json',log/'unity.log',log/'resources.json',d/'matrix.csv',d/'routes.cs.txt',d/'routes.meta.txt']},tested=len(rows),physical=0,scope='Editor virtual test and synthetic joints, no camera recognition or PICO')
shutil.copyfile(out/'night.tsv',d/'night.tsv')
night=[]
for line in (d/'night.tsv').read_text().splitlines():
 name,sec,fill=line.split('\t')
 f=out/(name+'.png')
 im=Image.open(f).convert('RGB')
 assert im.size==(768,432)
 rgb=[im.getpixel((x,y)) for y in range(150,235) for x in range(462,590)]
 pixels=[p for p in rgb if max(p)>15]
 assert len(pixels)>100
 night.append(dict(file=f.name,seconds=float(sec),fill=float(fill),sha256=sha(f),pixels=len(pixels),meanRGB=[round(sum(c)/len(pixels),2) for c in zip(*pixels)]))
assert night[0]['seconds']==-1 and night[0]['fill']==0 and night[-1]['fill']==1
assert all(a['seconds']<b['seconds'] and a['fill']<=b['fill'] for a,b in zip(night,night[1:]))
assert len(night)>=6 and any(.1<x['fill']<.9 for x in night)
chosen=[night[0],min(night,key=lambda x:abs(x['fill']-.5)),night[-1]]
assert len({tuple(x['meanRGB']) for x in chosen})==3
for x in chosen:shutil.copyfile(out/x['file'],d/x['file'])
e['night']=night
e['selected']=chosen
e['hashes']['night.tsv']=sha(d/'night.tsv')
e['samples']={r[7]:dict(sha256=r[8],run=run) for r in records[:28]}
print(chosen)
e['checkedAtUtc']=stats['checkedAtUtc']
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
print(e['tested'],e['elapsed'],e['minRAM'])
