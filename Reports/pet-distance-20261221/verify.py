from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/pet-distance-20261221')
old=d.parent/'scene-map-20261220'
rev='cb7f1a706df863146b3d551d97889434fd6899d0'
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
base=d.parent/'android-stereo-light-20261221'
files=read(lab/'source-input.json')['payloadFiles']
expected=files[:-2]
assert len(files)==1860 and len(set(x['path'] for x in files))==1860
old=read(base/'candidate-input.json')['payloadFiles']
package=read(base/'acceptance.json')
tree='Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs'
assert package['source']==rev and len(old)==len(expected)
actor='Assets/Scripts/MagicMR/ParkActor.cs'
parent='162c7480de261ce8da7582201fdd7a9d091ab5dd'
rig='Assets/Scripts/MagicMR/NaturalStatueStretch.cs'
editor='Assets/Editor/HciSeasonTreeChecks.cs'
editorInput=P(editor)
assert next(a for a in expected if a['path']==rig)['sha256']==sha(P(rig))
assert {a['path'] for a,b in zip(expected,old) if a!=b}=={actor,tree,editor,rig}
assert next(a for a in expected if a['path']==editor)['sha256']==sha(editorInput)
if v==2:assert sha(P(actor))==hashlib.sha256(git('show',parent+':'+actor)).hexdigest()
assert next(a for a in expected if a['path']==actor)['sha256']==sha(P(actor))
assert next(a for a in expected if a['path']==tree)['sha256']==sha(P(tree))
assert sha(base/(base.name+'-r14')/'AllScenesValidation.apk')==package['sha256']
with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
 for x in expected:
  if x['path']==actor and v!=2:continue
  proc.stdin.write((parent+':'+x['path']+'\n').encode());proc.stdin.flush()
  oid,kind,size=proc.stdout.readline().split()
  assert kind==b'blob' and hashlib.sha256(proc.stdout.read(int(size))).hexdigest()==x['sha256'],x['path']
  assert proc.stdout.read(1)==b'\n'
 proc.stdin.close()
 assert proc.wait()==0
assert [i['sha256'] for i in files[-2:]]==[sha(d/n) for n in ['dog.cs.txt' if v==4 else 'routes.cs.txt','routes.meta.txt']]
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
  file=case+'-'+key+'.png'
  im=Image.open(out/file).convert('RGB')
  assert im.size==(768,432) and im.getbbox()
  if prev:assert ImageChops.difference(im,prev).getbbox()
  prev=im
  sheet.paste(im.resize((296,166)),(296*j,168*i))
  shutil.copyfile(out/file,d/file)
  records.append(rec+['虚拟目标单次触发及状态通过',row[2],state[3],file,sha(d/file),'未测'])
sheet.save(d/'overview.png')
for n in ['states.tsv','casts.tsv','routes.txt','result.txt']:shutil.copyfile(out/n,d/n)
with (d/'matrix.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f)
 w.writerow(['案例','编号','模拟手势','目标效果','编辑器','触发维度','截图延迟秒','截图','SHA256','PICO'])
 w.writerows(records)
diffs={}
for line in (out/'pulse.tsv').read_text().splitlines():
 name,b,x,y,r=line.split()
 b,x,y,r=map(float,(b,x,y,r))
 assert (name=='peak' and b>.94 or name=='low' and b<.06) and abs(.034+.029*b-r)<.0002
 for suffix in ['','-off']:
  f=name+suffix+'.png'
  shutil.copyfile(out/f,d/f)
 delta=ImageChops.difference(Image.open(d/(name+'.png')).convert('RGB'),Image.open(d/(name+'-off.png')).convert('RGB'))
 # The viewport was sampled before binding the 16:9 target. Use the trunk
 # in the prior locked-view Willow-C capture, independent of Editor aspect.
 rect=(512,233,548,269)
 count=sum(max(rgb)>65 for rgb in delta.crop(rect).get_flattened_data())
 assert count==sum(max(rgb)>65 for rgb in delta.get_flattened_data())
 diffs[name]=[b,x,y,r,delta.getbbox(),count]
print(diffs)
assert set(diffs)=={'peak','low'} and min(i[-1] for i in diffs.values())>=6
shutil.copyfile(out/'pulse.tsv',d/'pulse.tsv')
motion=[list(map(float,l.split())) for l in (out/'lash.tsv').read_text().splitlines()]
assert len(motion)>75 and motion[0][0]<.05 and motion[-1][0]>=2.44
assert max(row[1] for row in motion)<.0001
angles=list(zip(*motion))[2:]
assert len(angles)==5
motionStats=[]
for values in angles:
 peak=max(values)
 windup=min(values[:values.index(peak)])
 rebound=min(values[values.index(peak):])
 step=max(abs(a-b) for a,b in zip(values,values[1:]))
 motionStats.append([windup,peak,motion[values.index(peak)][0],rebound,values[-1],round(step,4)])
print(motionStats)
shutil.copyfile(out/'lash.tsv',d/'lash.tsv')
strip=Image.new('RGB',(3*164,3*132))
for i in range(9):
 f='lash-'+str(i)+'.png'
 shutil.copyfile(out/f,d/f)
 strip.paste(Image.open(out/f).crop((440,164,604,296)),(164*(i%3),132*(i//3)))
strip.save(d/'sequence.png')
for name in ('interrupt.tsv','interrupted.png','before-loss.png','recovered.png','recast.png'):
 shutil.copyfile(out/name,d/name)
trace=[list(map(float,l.split())) for l in (d/'interrupt.tsv').read_text().splitlines()]
assert set(row[1] for row in trace)==set(range(1,9))
assert all(len(row)==10 for row in trace)
def mag(row):return max(map(abs,row[5:]))
assert max(mag(r) for r in trace if r[1]==4)>20
assert max(mag(r) for r in trace if 5<=r[1]<=7)<.05
assert trace[-1][2]==6 and mag(trace[-1])>20
assert any(r[2]==3 and r[4]==1 and mag(r)<.05 for r in trace)
steps=[]
for revId in [2,3]:
 i=next(i for i,r in enumerate(trace) if r[2]==revId)
 assert mag(trace[i-1])>5
 chunk=[r for r in trace[i-1:] if r[0]<=trace[i][0]+.20]
 gaps=[b[0]-a[0] for a,b in zip(chunk,chunk[1:])]
 assert min(gaps)>0 and max(gaps)<.04
 steps.append(max(round(abs(x-y),4) for a,b in zip(chunk,chunk[1:]) for x,y in zip(a[5:],b[5:])))
print('steps',steps)
for f in ['face.tsv','names.txt']+[f'omit-{i}.png' for i in range(11)]+[f'face-{i}{s}.png' for i in range(5) for s in ('','-off','-detail')]:
 shutil.copyfile(out/f,d/f)
timing=[list(map(float,l.split())) for l in (d/'face.tsv').read_text().splitlines()]
assert len(timing)==5 and timing[0][3]<timing[2][3]*.4 and timing[3][3]<timing[2][3]*.3 and timing[4][3]>timing[2][3]*.9 and timing[0][4]<timing[2][4]
def changed(a,b):
 diff=ImageChops.difference(Image.open(d/a).convert('RGB'),Image.open(d/b).convert('RGB'))
 return [diff.getbbox(),sum(max(rgb)>65 for rgb in diff.get_flattened_data())]
counts=[changed(f'face-{i}.png',f'face-{i}-off.png') for i in range(5)]
parts=[(n,changed('face-2.png',f'omit-{i}.png')) for i,n in enumerate((d/'names.txt').read_text().splitlines())]
print('face',counts,parts)
track=[list(map(float,l.split())) for l in (out/'stretch.tsv').read_text().splitlines()]
assert all(len(r)==10 and r[6]<.0001 for r in track)
assert [int(r[-1]) for r in track if r[-1]>=0]==list(range(56))
assert max(r[7] for r in track)==2 and all(abs(x)<.0001 for x in track[-1][2:9])
assert all(0<b[0]-a[0]<.1 and b[1]>=a[1] for a,b in zip(track,track[1:]))
shutil.copyfile(out/'stretch.tsv',d/'stretch.tsv')
captures={}
for n in range(56):
 p=out/f'pose-{n}.png'
 captures[p.name]=sha(p)
summary=dict(samples=len(track),drift=max(r[6] for r in track),peak=[max(r[k] for r in track) for k in (2,3)],half=[next(r[0] for r in track if r[k]>max(t[k] for t in track)*.5) for k in (2,3)],firstRibbon=next(r[0] for r in track if r[7]==2),frames=captures)
print(summary['peak'],summary['half'],summary['firstRibbon'])
e=dict(rig=sha(P(rig)),stretch=summary,editor=sha(editorInput),faceChanges=counts,components=parts,interruptMaxStep=steps,trace=sha(d/'interrupt.tsv'),parent=parent,actor=sha(P(actor)),motionStats=motionStats,frames=len(motion),maxDrift=max(row[1] for row in motion),baseApkSource=rev,tree=sha(P(tree)),pulse=diffs,baseApkOnly=package['sha256'],run=run,sourceCount=len(expected),restored=len(before),minRAM=min(x['freeRAMGiB'] for x in stats['samples']),elapsed=stats['seconds'],hashes={p.name:sha(p) for p in [lab/'source-input.json',log/'unity.log',log/'resources.json',d/'matrix.csv',d/('dog.cs.txt' if v==4 else 'routes.cs.txt'),d/'routes.meta.txt']},tested=len(rows),physical=0,scope='Editor virtual test and synthetic joints, no camera recognition or PICO')
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
print(e['tested'],e['elapsed'],e['minRAM'])
