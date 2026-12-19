from pathlib import Path as P
import json,hashlib,sys,math,cmath,shutil
from PIL import Image
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=P('Reports/gust-spiral-20261220')
run=base.name+'-v2'
lab=base/run
project=P('D:/MagicMRSourceCandidate/20261120')
out=project/('.codex-tmp/miti360-hci-season-'+run)
log=P('Reports/public-tree-miti360-hci-20261122')/run
res=read(log/'resources.json')
assert res['passed'] and not res['guardStop'] and res['sourceMetadataSha256'].lower()==sha(lab/'source-input.json')
src=read(lab/'source-input.json')
files={r['path']:r['sha256'] for r in src['payloadFiles']}
original=read(P('Reports/android-style-20261219/candidate-input.json'))
diff=sorted(r['path'] for r in original['payloadFiles'] if r['sha256']!=files[r['path']])
print(diff)
assert len(files)==1860 and diff==['Assets/Editor/HciSeasonTreeChecks.cs','Assets/Scripts/MagicMR/ParkActor.cs','Assets/Scripts/MagicMR/PointFlowerMorph.cs']
for p in diff[1:]:assert sha(P(p))==files[p]
staged=read(lab/'staged-delta.json')
for f in staged:
 p=project/f['path']
 assert (sha(p) if p.exists() else None)==f['oldSha256']
assert files["Assets/Editor/HciSeasonTreeChecks.cs"]==sha(base/"winter.cs")
for name in ['Miti360TreeHciReplay.cs','Miti360TreeHciReplay.cs.meta']:
 assert files['Assets/Editor/'+name]==sha(P('Reports/gust-20261218')/name)
assert len([x for x in (out/'gesture-timing.txt').read_text().splitlines() if x.startswith('D ') and x.endswith('events=1')])==2
assert 'moving_leaves=24' in (out/'gust-motion.txt').read_text()
assert 'acceptedReplies=140' in (out/'public-picf-chain.txt').read_text()
assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
assert 'zero active leaves' in (out/'winter-gust.txt').read_text()
rows=[list(map(float,x.split())) for x in (out/'fall.txt').read_text().splitlines()]
assert len(rows)>=12 and rows[0][3]>.38 and rows[-1][3]<.09
assert all(x[2]==24 and x[4]>.2 for x in rows)
assert all(b[3]<a[3] for a,b in zip(rows,rows[1:]))
points=[[] for _ in rows]
for line in (out/'orbit.txt').read_text().splitlines():
 f,i,x,y,z,w=map(float,line.split())
 assert int(i)==len(points[int(f)]) and math.isfinite(x+y+z+w)
 if int(i)%4:points[int(f)].append(complex(x,-z)) # Positive rotation about Unity +Y takes +X toward -Z
 else:points[int(f)].append(None)
assert all(len(p)==24 for p in points)
def centered(frame):
 pts=[x for x in frame if x!=None]
 return [x-sum(pts)/len(pts) for x in pts]
centeredFrames=list(map(centered,points))
radii=[sum(map(abs,p))/len(p) for p in centeredFrames]
def sample(age):return min(range(len(rows)),key=lambda n:abs(rows[n][1]-age))
i,j,k=map(sample,[.36,.87,1.72])
turns=[sum(cmath.phase(b/a) for a,b in zip(series,series[1:])) for series in zip(*centeredFrames[i:k+1])]
print(len(rows),radii[i],radii[j],radii[k],min(turns),max(turns))
assert radii[j]<.65*radii[i] and radii[k]>2*radii[j] and min(turns)>3.14
frames=[Image.open(out/f'fall-{n:02}.png').convert('RGB').resize((480,480),Image.Resampling.BOX).quantize(colors=48) for n in range(len(rows))]
dur=[round((b[1]-a[1])*1000) for a,b in zip(rows,rows[1:])]+[110]
clip=base/'gust.gif'
frames[0].save(clip,save_all=True,append_images=frames[1:],duration=dur,loop=0)
assert Image.open(clip).n_frames==len(rows)
for name in ['winter-gust.txt','winter-gust.png','fall.txt','orbit.txt','gust-motion.txt','result.txt','public-picf-chain.txt','gesture-timing.txt']:
 shutil.copyfile(out/name,base/name)
e=dict(parent='641ccadfd67892cd047c92ae4af8c18b07110279',run=run,inputs=len(files),restored=len(staged),fixture=src['replayBinding'],scope='Saved ParkTree, repeated public stereo pair and PICF, synthetic poses/gestures. No PICO or Android.',frames=len(rows),sampleTimes=[rows[n][1] for n in (i,j,k)],radii=[radii[n] for n in (i,j,k)],turnsRad=turns,minFreeGiB=min(x['freeRAMGiB'] for x in res['samples']),hashes={p.name:sha(p) for p in [log/'unity.log',log/'resources.json',lab/'source-input.json',base/'winter.cs',clip,*out.glob('*.png'),*out.glob('*.txt')]})
(base/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
print(e['sampleTimes'],e['minFreeGiB'],clip.stat().st_size)
