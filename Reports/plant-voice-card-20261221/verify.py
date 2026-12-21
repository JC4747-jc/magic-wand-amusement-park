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
plant='Assets/Scripts/MagicMR/ParkActor.NaturalPlants.cs'
e.update(parent='db22fe3990d29cc54a4836394aee5ce2e8674e07',changed={plant:sha(P(plant))})
assert hashlib.sha256(subprocess.check_output(['git','show',e['parent']+':'+plant])).hexdigest()==next(x['sha256'] for x in read(base/'candidate-input.json')['payloadFiles'] if x['path']==plant)
initial=d.name+'-ab-BridgeRoutes-v1'
first=project/('.codex-tmp/park-bridge-route-checks-'+initial)
e['previewOnly']=dict(result=(first/'result.txt').read_text(),input=sha(d/initial/'source-input.json'),reason='Only Plant, six-route guard failed')

for suite,v in [('ab',2),('d',2)]:
 run=d.name+'-'+suite+'-BridgeRoutes-v'+str(v)
 lab=d/run
 out=project/('.codex-tmp/park-bridge-route-checks-'+run)
 log=d.parent/'park-bridge-routes-20261122'/run
 files=read(lab/'source-input.json')['payloadFiles']
 orig=read(base/'candidate-input.json')['payloadFiles']
 assert len(files)==1860 and [(i['path'],j['path']) for i,j in zip(files,orig) if i!=j]==[(plant,plant)]
 assert next(x['sha256'] for x in files if x['path']==plant)==sha(P(plant))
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

import numpy as np
old=d.parent/'effects-card-20261221'
oldfile=project/('.codex-tmp/park-bridge-route-checks-'+old.name+'-ab-BridgeRoutes-v1/ParkPlant-2.png')
assert sha(oldfile)==read(old/'evidence.json')['cases']['Plantb']['sha']
folder=shots['Plant','b'].parent
def crop(p):
 im=Image.open(p).convert('RGB')
 assert im.size==(768,432)
 return im.crop((388,45,656,305))
strip=Image.new('RGB',(804,260))
for i,p in enumerate([oldfile,shots['Plant','b'],shots['Plant','d']]):
 strip.paste(crop(p),(268*i,0))
strip.save(d/'comparison.png')
data=np.loadtxt(d/'ab-voice.tsv')
assert data.shape==(14,5) and np.all(np.diff(data[:,1])>0)
assert np.corrcoef(data[:,2],data[:,3])[0,1]>.99 and np.ptp(data[:,2])>.3
frames=[crop(folder/f'pulse-{i}.png') for i in range(len(data))]
durations=[round(t*100)*10 for t in np.diff(data[:,1])]+[160]
frames[0].save(d/'voice.gif',save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=2)
def bands(im):
 a=np.asarray(im)
 y=np.where((a[:130].min(axis=2)>175).any(axis=1))[0]
 return [[int(z.min()),int(z.max())] for z in np.split(y,np.where(np.diff(y)>1)[0]+1) if len(z)]
e['voice']=dict(mouthRange=np.ptp(data[:,2]),correlation=np.corrcoef(data[:,2],data[:,3])[0,1],before=bands(crop(oldfile)),after=bands(crop(shots['Plant','b'])),sequence=[sha(folder/f'pulse-{i}.png') for i in range(len(data))],gifFrames=Image.open(d/'voice.gif').n_frames,first=data[0,1],last=data[-1,1])
# Pixel check is specific to the fixed 768x432 Bridge camera and this actor position.
widths=[]
for im in frames:
 roi=np.asarray(im).astype(int)[116:122,67:202]
 green=(roi[:,:,1]-roi[:,:,0]>55)&(roi[:,:,1]>90)
 widths.append(int(green.sum(axis=1).max()))
assert min(widths)>=10 and max(widths)>65 and np.corrcoef(widths,data[:,2])[0,1]>.98
e['voice'].update(renderedWidths=widths,renderedCorrelation=np.corrcoef(widths,data[:,2])[0,1])
assert not np.asarray(crop(shots['Plant','d']))[:122].any()
print(e['voice']['before'],e['voice']['after'],e['voice']['gifFrames'])
(d/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
