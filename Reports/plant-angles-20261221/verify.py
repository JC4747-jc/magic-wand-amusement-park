from pathlib import Path as P
from PIL import Image
import hashlib,json,subprocess,shutil,itertools
d=P(__file__).resolve().parent
base=d.parent/'android-card-20261221'
project=P('D:/MagicMRSourceCandidate/20261120')
parent='04328552bc3fe4f68ce47b84b04dac061c4291f5'
plant='Assets/Scripts/MagicMR/ParkActor.NaturalPlants.cs'
test='Assets/Editor/HciPlantFlowChecks.cs'
read=lambda p:json.loads(p.read_bytes())
digest=lambda b:hashlib.sha256(b).hexdigest()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(base/'candidate-input.json')=='14221c1ece3536d153ee114442e95311b6aab3e50d5b339a26eef18ab567b35e'
payload={r['path']:r['sha256'] for r in read(base/'candidate-input.json')['payloadFiles']}
before=read(base/'before.json')
assert len(before)==1840 and before=={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
e={'parent':parent,'plant':sha(P(plant)),'restored':len(before)}
def output(v):return project/('.codex-tmp/hci-plant-flow-'+d.name+'-ab-PlantFlow-v'+str(v))
stages=['B-dialogue','C-grown','C-seedling']
for v in (1,2,3):
 run=d.name+'-ab-PlantFlow-v'+str(v)
 lab=d/run
 log=d.parent/'plant-effect-review-20261120'/run
 out=output(v)
 src=lab/'source-input.json'
 stats=read(log/'resources.json')
 assert stats['passed'] and not stats['guardStop'] and stats['sourceMetadataSha256'].lower()==sha(src)
 files=read(src)['payloadFiles']
 expected=dict(payload)
 expected[plant]=digest(subprocess.check_output(['git','show',parent+':'+plant])) if v==1 else e['plant']
 expected[test]=sha(d/('Motion.cs.txt' if v==3 else 'Flow.cs.txt'))
 assert len(files)==1858 and {r['path']:r['sha256'] for r in files}==expected
 rows=[r.split() for r in (out/'angles.tsv').read_text().splitlines()]
 fixed=[r for r in rows if r[0] in stages]
 assert [(r[0],int(r[1]),int(r[2])) for r in fixed]==list(itertools.product(stages,[0,35,65],[0,60,-60]))
 gaps=[float(r[3]) for r in fixed]
 hits=sum(x<0 for x in gaps)
 assert hits>0 if v==1 else min(float(r[3]) for r in rows)>5 and min(float(r[4]) for r in rows)>5
 assert (out/'result.txt').read_text().startswith('PASS ')
 for n in ['angles.tsv','geometry-samples.txt','result.txt']:
  shutil.copyfile(out/n,d/(str(v)+'-'+n))
 e[str(v)]=dict(minGap=min(gaps),overlaps=hits,minRAM=min(x['freeRAMGiB'] for x in stats['samples']),hashes={p.name:sha(p) for p in [src,log/'resources.json',log/'unity.log',*out.glob('*.png')]})
 print(v,min(gaps),hits,len(rows))
shutil.copyfile(out/'motion.tsv',d/'motion.tsv')
motion=[r.split() for r in (d/'motion.tsv').read_text().splitlines()]
samples=[r for r in rows if r[0].startswith('step')]
assert len(samples)>30 and [r[0] for r in motion]==[r[0] for r in samples]
for stage,sign in [('4',1),('5',-1)]:
 growth=[float(r[2]) for r in motion if r[3]==stage]
 assert len(set(growth))>5 and all(sign*(b-a)>=0 for a,b in zip(growth,growth[1:]))
 assert growth[-1]==(1 if sign==1 else 0)
def crop(p):return Image.open(p).convert('RGB').crop((288,40,688,590))
frames=[crop(out/(r[0]+'_65_-60.png')) for r in motion]
ms=[round(100*(float(b[1])-float(a[1])))*10 for a,b in zip(motion,motion[1:])]+[320]
assert min(ms)>0
frames[0].save(d/'growth.gif',save_all=True,append_images=frames[1:],duration=ms,loop=0,disposal=2)
e.update(samples=len(samples),movingMin=min(float(r[3]) for r in samples),gifFrames=Image.open(d/'growth.gif').n_frames)
sheet=Image.new('RGB',(960,880))
for j,v in enumerate([1,2]):
 for i,name in enumerate(stages):
  sheet.paste(crop(output(v)/(name+'_65_-60.png')).resize((320,440),Image.Resampling.LANCZOS),(i*320,j*440))
sheet.save(d/'comparison.png')
print(e['movingMin'],e['gifFrames'])
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')

