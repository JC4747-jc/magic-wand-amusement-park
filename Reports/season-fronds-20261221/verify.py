from pathlib import Path
import sys, json, hashlib, subprocess, shutil
import numpy as np
from PIL import Image
q=Path(__file__).parent
project=Path('D:/MagicMRSourceCandidate/20261120')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
before=read(q.parent/'android-aurora-20261221/before.json')
assert len(before)==1840 and before=={p.relative_to(project).as_posix():sha(p) for folder in ['Assets','Packages','ProjectSettings'] for p in (project/folder).rglob('*') if p.is_file()}
runs=[]
outputs=[]
for i,rev in enumerate(['e31edf7694d74225141215df7f4b2251f2f6d864','93da80ac6869297c379a11359cd2ed5ae0329e9a'],1):
 run=q.name+'-SeasonTree-v'+str(i)
 lab=q/run
 g=q.parent/'tree-effect-review-20261120'/run
 out=project/'.codex-tmp'/('hci-season-tree-'+run)
 outputs.append(out)
 subprocess.run([sys.executable,q/'verify_inputs.py',rev,str(i)],check=True,stdout=subprocess.PIPE)
 guard=read(g/'resources.json')
 assert guard['passed'] and not guard['guardStop'] and guard['sourceMetadataSha256'].lower()==sha(lab/'source-input.json')
 assert (out/'result.txt').read_text().startswith('PASS:')
 for n in ['leaf-mask-groups.txt','gust-motion.txt','result.txt','season-wrap.txt','gesture-timing.txt']:
  shutil.copyfile(out/n,q/(str(i)+'-'+n))
 runs.append(dict(commit=rev,input=sha(lab/'source-input.json'),log=sha(g/'unity.log'),guard=sha(g/'resources.json'),minimumSampleGiB=min(a['freeRAMGiB'] for a in guard['samples']),files={p.name:sha(p) for p in out.iterdir() if p.is_file()}))
assert runs[0]['files']['leaf-mask-groups.txt']==runs[1]['files']['leaf-mask-groups.txt']
images=['00-natural-spring','01-anime-spring','03-summer','04-autumn','05-autumn-gust','05-autumn-gust-motion','06-winter','07-return-spring']
sheet=Image.new('RGB',(4*236,2*236))
changes={}
for k,n in enumerate(images):
 x,y=[Image.open(o/(n+'.png')).convert('RGB') for o in outputs]
 delta=np.abs(np.asarray(x,float)-np.asarray(y,float))
 if 'gust' not in n:assert not delta[:500].any(),n
 changes[n]=dict(top500=int(np.any(delta[:500]>0,axis=2).sum()),pixels=int(np.any(delta>0,axis=2).sum()),mean=float(delta.mean()))
 sheet.paste(y.resize((236,236)),((k%4)*236,k//4*236))
print(changes)
sheet.save(q/'seasons.png')
(q/'evidence.json').write_text(json.dumps(dict(runs=runs,changes=changes,restored=len(before)),indent=2)+'\n')
