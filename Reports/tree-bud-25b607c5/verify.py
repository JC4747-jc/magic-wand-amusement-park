from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/tree-bud-25b607c5')
old=d.parent/'scene-map-20261220'
rev='c6bfb29c16abcd1363cbcabf424d6fe92d51c912'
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
base=d.parent/'android-rain-20261222'
files=read(lab/'source-input.json')['payloadFiles']
expected=files[:-2]
assert len(files)==1862 and len(set(x['path'] for x in files))==1862
old=read(base/'candidate-input.json')['payloadFiles']
package=read(base/'acceptance.json')
assert package['source']==read(base/'candidate-input.json')['gitHead'] and read(base/'publication-receipt.json')['commit']==rev 
changed={x['path']:x['sha256'] for x,y in zip(expected,old) if x!=y}
assert [x['path'] for x in expected]==[x['path'] for x in old]
assert changed=={k:sha((d if k.endswith('.cs') else d.parent/'tree-color-25b607c5')/(P(k).name+'.txt')) for k in ['Assets/MagicMR/NaturalTreeLeaves.shader','Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs']}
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
assert len(rows)==len(states)==36
for j,gesture in enumerate([1,2,3,3,3,3,4],29):
 assert rows[j][:2]==states[j][:2]==['Tree',str(gesture)] and rows[j][6].startswith('Accepted:')
 assert int(states[j][2])>int(rows[j][5])
assert [s[4] for s in states[31:35]]==['Season: '+x for x in ['Summer','Autumn','Winter','Spring']]
for j in range(1,5):
 assert rows[j][:3]==['Tree','3','Rule'] and rows[j][6].startswith('Accepted:')
 assert int(states[j][2])>int(rows[j][5]) and states[j][4]=='Season: '+['Summer','Autumn','Winter','Spring'][j-1]
for seq in (rows,states):
 assert all(x[:2]==seq[1][:2] for x in seq[2:5])
 del seq[1:4]
records=[]
for i,case in enumerate(cases+['Lighter']):
 prev=None
 for j,key in enumerate('ABCD'):
  if i in (0,6) and j==0:continue
  k=4*i+j-1-int(i>=6)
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
  im=Image.open(out/file).convert('RGB')
  assert im.size==(768,432) and im.getbbox()
  if prev:assert ImageChops.difference(im,prev).getbbox()
  prev=im
  shutil.copyfile(out/file,d/file)
  records.append(rec+['虚拟目标单次触发及状态通过',row[2],state[3],file,sha(d/file),'未测'])
for n in ['material.tsv','states.tsv','casts.tsv','routes.txt','result.txt']:shutil.copyfile(out/n,d/n)
with (d/'matrix.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f)
 w.writerow(['案例','编号','模拟手势','目标效果','编辑器','触发维度','截图延迟秒','截图','SHA256','PICO'])
 w.writerows(records)
assert sha(P('Tools/run_room_magic_review_bounded.ps1'))==stats['launcherSha256'].lower()
e=dict(material=sha(d/"material.tsv"),baseSource=rev,candidate=changed,baseApk=package['sha256'],run=run,sourceCount=len(expected),restored=len(before),minRAM=min(x['freeRAMGiB'] for x in stats['samples']),elapsed=stats['seconds'],hashes={p.name:sha(p) for p in [lab/'source-input.json',log/'unity.log',log/'resources.json',d/'matrix.csv',d/'routes.cs.txt',d/'routes.meta.txt']},tested=26,extraAnime=7,physical=0,scope='Editor virtual test and synthetic joints, no camera recognition or PICO')
import base64
motion=[r.split('\t') for r in (out/'motion.tsv').read_text().splitlines()]
clips=[]
hashes={}
for group in range(9):
 k=group if group<=4 else group-5
 g=[r for r in motion if int(r[2])==group]
 assert len(g)>=6 and float(g[0][3])<.2 and float(g[-1][3])>(1.4 if k<4 else 2.4)
 assert all(float(b[3])>float(a[3]) for a,b in zip(g,g[1:]))
 if k<4:
  targets=[float(r[5]) for r in g]
  assert targets==sorted(targets) and set(targets)=={k/4,(k+1)/4}
  assert all(r[1]=='Tree' and k/4<=float(r[4])<=float(r[5]) for r in g)
  assert float(g[targets.index((k+1)/4)][3])<.65
  assert all(float(b[4])>=float(a[4]) for a,b in zip(g,g[1:]))
  assert float(g[-1][4])==(k+1)/4
 else:
  assert all(r[1]=='Willow' and int(r[6])>0 for r in g)
  assert max(float(r[7]) for r in g)>15 and float(g[-1][7])<1
 frames=[]
 for r in g:
  p=out/(r[0]+'.png')
  with Image.open(p) as im:
   assert im.size==(768,432)
   im.verify()
  hashes[p.name]=sha(p)
  frames.append([float(r[3]),float(r[4 if k<4 else 7]),base64.b64encode(p.read_bytes()).decode()])
 clips.append(frames)
assert len(hashes)==len(motion)
shutil.copyfile(out/'motion.tsv',d/'motion.tsv')
page=(d/'player.html').read_text(encoding='utf8').replace('/*FRAMES*/',json.dumps(clips))
(d/'motion.html').write_text(page,encoding='utf8')
e['motion']=dict(frames=hashes,counts=list(map(len,clips)),tsv=sha(d/'motion.tsv'),player=sha(d/'motion.html'),casts=36)
e['checkedAtUtc']=stats['checkedAtUtc']
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
print(e['tested'],e['elapsed'],e['minRAM'])
