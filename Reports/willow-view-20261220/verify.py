from pathlib import Path as P
import hashlib,json,shutil,re,csv,collections
from PIL import Image
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=P('Reports/willow-view-20261220')
e={'parent':'b9f07449068fd565d16af98b598b4ae2319194b8'}
for variant in ['willow','season']:
 run=base.name+'-'+variant+'-v2'
 lab=base/run
 project=P('D:/MagicMRSourceCandidate/20261120')
 out=project/('.codex-tmp/miti360-hci-'+variant+'-'+run)
 log=P('Reports/public-tree-miti360-hci-20261122')/run
 res=read(log/'resources.json')
 assert res['passed'] and not res['guardStop'] and res['sourceMetadataSha256'].lower()==sha(lab/'source-input.json')
 src=read(lab/'source-input.json')
 files={r['path']:r['sha256'] for r in src['payloadFiles']}
 original=read(P('Reports/android-style-20261219/candidate-input.json'))
 diff=sorted(r['path'] for r in original['payloadFiles'] if r['sha256']!=files[r['path']])
 print(diff)
 assert len(files)==1860 and diff==['Assets/Editor/HciSeasonTreeChecks.cs','Assets/MagicMR/NaturalTreeLeaves.shader','Assets/Scripts/MagicMR/ParkActor.cs','Assets/Scripts/MagicMR/PointFlowerMorph.cs']
 for p in diff[1:]:assert sha(P(p))==files[p]
 staged=read(lab/'staged-delta.json')
 for f in staged:
  p=project/f['path']
  assert (sha(p) if p.exists() else None)==f['oldSha256']
 assert files["Assets/Editor/HciSeasonTreeChecks.cs"]==sha(base/"winter.cs")
 for name in ['Miti360TreeHciReplay.cs','Miti360TreeHciReplay.cs.meta']:
  assert files['Assets/Editor/'+name]==sha(P('Reports/gust-20261218')/name)
 
 route=(out/'route.txt').read_text().splitlines()
 assert len(route)==2 and route[0].startswith('Assets/Scenes/BridgeStereoFusion.unity') and route[1].startswith('Assets/Scenes/ParkTree.unity')
 trace=(out/'public-picf-chain.txt').read_text()
 n,identity=re.search(r'acceptedReplies=(\d+) stableSelectedId=(\S+) repeatedStereoPair=True',trace).groups()
 assert [int(x) for x in re.findall(r'^frame=(\d+)',trace,re.M)]==list(range(1,int(n)+1))
 assert 'frame=5 status=NO_TARGET tracked=False' in trace and 'tracked=True' in re.search(r'frame=8 .*',trace)[0]
 assert 'selected='+identity+' from=productionPointPinch syntheticHands=True' in trace
 timing=(out/'gesture-timing.txt').read_text().splitlines()
 assert len(timing)==(2 if variant=='season' else 1) and all(x.endswith('events=1') for x in timing)
 events=collections.Counter(r['dimension'] for r in csv.DictReader((out/'synthetic-events.csv').read_text(encoding='utf-8-sig').splitlines()) if r['event_type']=='park_action_accepted')
 assert all(events[v]>0 for v in ['Appearance','Agency','Rule','Deconstruction'])
 assert (out/'result.txt').read_text().startswith('PASS:')
 if variant=='season':
  assert 'moving_leaves=24' in (out/'gust-motion.txt').read_text() and 'zero active leaves' in (out/'winter-gust.txt').read_text()
  shots=['01-anime-spring','02-awake','fall-14','06-winter']
 else:shots=['01-dark','02-lash-motion','04-scar-detail','07-treasure-detail']
 sheet=Image.new('RGB',(800,800))
 for i,name in enumerate(shots):
  im=Image.open(out/(name+'.png'))
  sheet.paste(im.convert('RGB').resize((400,400)),(i%2*400,i//2*400))
 sheet.save(base/(variant+'.jpg'),quality=93)
 for name in ['projection.txt','route.txt','public-picf-chain.txt','gesture-timing.txt','result.txt']:
  shutil.copyfile(out/name,base/(variant+'-'+name))
 e[variant]=dict(replies=int(n),instance=identity,actionsIncludingSetup=events,inputs=len(files),restored=len(staged),minFreeGiB=min(x['freeRAMGiB'] for x in res['samples']),shots=shots,hashes={p.name:sha(p) for p in [log/'resources.json',log/'unity.log',lab/'source-input.json',base/'winter.cs',out/'synthetic-events.csv',*out.glob('*.txt'),*out.glob('*.png')]})
 print(variant,n,e[variant]['minFreeGiB'],events)
import numpy as np
def willow(num):return P('D:/MagicMRSourceCandidate/20261120/.codex-tmp/miti360-hci-willow-willow-view-20261220-willow-v'+str(num))
def load(num,name):return Image.open(willow(num)/('main-'+name+'.png')).convert('RGBA').crop((260,210,480,410))
a,b=load(1,'dark'),load(2,'dark')
assert load(1,'natural').tobytes()==load(2,'natural').tobytes()
assert a.getchannel('A').tobytes()==b.getchannel('A').tobytes()
mask=np.asarray(a)[:,:,3]>240
def stats(im):
 rgb=np.asarray(im)[mask,:3]
 return [round(float(v),2) for v in np.percentile(rgb@[.2126,.7152,.0722],[10,50,90])]
print(mask.sum(),stats(a),stats(b))
assert stats(b)[1]>stats(a)[1]+10
comp=Image.new('RGB',(660,350),(40,46,51))
for i in range(3):
 img= Image.open(willow(1 if i<2 else 2)/('main-natural.png' if i==0 else 'main-dark.png')).convert('RGBA').crop((260,210,480,560))
 comp.paste(img,(i*220,0),img)
comp.save(base/'canopy.png')
e['comparison']=dict(region=[260,210,480,410],alphaAbove=240,pixels=int(mask.sum()),before=stats(a),after=stats(b),naturalUnchanged=True)

prior=base/(base.name+'-willow-v1')
def sources(folder):return {row['path']:row['sha256'] for row in read(folder/'source-input.json')['payloadFiles']}
before=sources(prior)
after=sources(base/(base.name+'-willow-v2'))
assert before.keys()==after.keys() and [p for p in before if before[p]!=after[p]]==['Assets/MagicMR/NaturalTreeLeaves.shader']
assert sha(willow(1)/'projection.txt')==sha(willow(2)/'projection.txt')
assert read(log.parent/prior.name/'resources.json')['passed']
e['baseline']={p.name:sha(p) for p in [prior/'source-input.json',log.parent/prior.name/'resources.json',willow(1)/'main-dark.png',willow(1)/'main-natural.png',willow(1)/'projection.txt']}
(base/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')

