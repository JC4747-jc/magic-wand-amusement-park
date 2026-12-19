from pathlib import Path as P
from PIL import Image
import hashlib,json,subprocess,csv,shutil,numpy as np
d=P(__file__).parent
parent='3e5ee4e1dcde9a067d6c2de020233affbc2b5107'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=d.parent/'statue-narrative-layout-20261120'
receipt=old/'native-verification.json'
assert sha(receipt)=='4adfd5742d7a5fec04858636c1bee2589e1ef05bbbb41c3be4be44e6864032d8'
j=read(receipt)
assert len(j['evidence'])==44
edits=['Assets/Scripts/MagicMR/ParkActor.StatueNarrative.cs','Assets/Editor/HciStatueNarrativeChecks.cs']
for item in j['evidence']+j['runs']:
 k=item['path']
 if k in edits:assert hashlib.sha256(subprocess.check_output(['git','show',parent+':'+k])).hexdigest()==item['sha256']
 else:assert sha(P(k))==item['sha256'],k
assert (old/'final/result.txt').read_text().startswith('PASS:')
run=d.name+'-r2'
b=d/run
l=d.parent/'statue-effect-review-20261120'/run
r=read(l/'resources.json')
assert r['passed'] and not r['guardStop'] and r['sourceMetadataSha256'].lower()==sha(b/'source-input.json')
m=read(b/'source-input.json')
project=P(m['candidateRoot'])
out=project/'.codex-tmp'/('hci-statue-narrative-'+run)
assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
for i in read(b/'staged-delta.json'):
 p=project/i['path']
 assert (sha(p) if p.exists() else None)==i['oldSha256']
rows=read(d.parent/'android-stars-20261220/candidate-input.json')['payloadFiles']
for row in rows:
 if row['path'] in edits+['Assets/Scripts/MagicMR/RoomPhotoTransfer.cs']:row['sha256']=sha(P(row['path']))
assert len(rows)==1858 and rows==m['payloadFiles']
assert (out/'layout.csv').read_text()==(old/'final/layout.csv').read_text()
gaps=[]
for row in csv.DictReader((out/'layout.csv').open()):
 def mask(k):
  a=np.asarray(Image.open(out/(row['species']+'-mask-'+row['view']+'-'+k+'.png')).convert('RGB'))
  return np.where(a.sum(2)>12)
 y,x=mask('panel')
 assert min(x.min(),y.min())>3 and max(x.max(),y.max())<796
 gap=int(x.min()-mask('body')[1].max())
 assert gap==int(row['gapPixels']) and gap>=2
 gaps.append(gap)
assert len(gaps)==8
views=Image.new('RGB',(1120,560))
fade=Image.new('RGB',(960,480))
compare=Image.new('RGB',(880,768))
scores={}
for n,species in enumerate(['Statue','BronzeBeast']):
 for i,view in enumerate(['front','left','right','perspective']):
  shot=Image.open(out/f'{species}-05-view-{view}.png')
  views.paste(shot.resize((280,280),Image.Resampling.LANCZOS),(280*i,280*n))
 x=[710,810][n]
 series=[Image.open(out/f'{species}-ink-{i}.png').convert('RGB').crop((x,480,x+320,720)) for i in range(3,8)]
 for i,k in enumerate([0,1,2]):fade.paste(series[k],(i*320,n*240))
 a=np.stack([np.asarray(im,dtype=int) for im in series])
 assert (a[:,165:]==a[0,165:]).all()
 amount=abs(a-a[2]).sum((1,2,3)).tolist()
 assert amount[0]>amount[1]>0 and amount[4]>amount[3]>0

 series[0].save(d/f'{species}.gif',save_all=True,append_images=series[1:],duration=[950,300,150,300,950],loop=0)
 levels=[]
 for i,root in enumerate([old/'final',out]):
  im=Image.open(root/f'{species}-05-view-front.png').convert('RGB')
  left=int([396,380][n])*2
  im=im.crop((left+20,510,left+680,1090))
  levels.append(float(np.percentile(np.array(im.convert('L')),1)))
  compare.paste(im.resize((438,384)),(440*i,n*384))
 assert levels[1]<levels[0]
 scores[species]=dict(ink=amount,firstPercentile=levels)
print(scores,gaps)
views.save(d/'views.png')
fade.save(d/'fade.png')
compare.save(d/'comparison.png')
for name in ['layout.csv','result.txt']:shutil.copyfile(out/name,d/name)
report=dict(parent=parent,legacy=sha(receipt),legacyCount=44,run=run,free=min(s['freeRAMGiB'] for s in r['samples']),scores=scores,gaps=gaps,hashes={f.name:sha(f) for f in [b/'source-input.json',b/'bounded.ps1',l/'resources.json',l/'unity.log',*out.glob('*.png'),*out.glob('*.txt'),out/'layout.csv']})
print(report['free'])
(d/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
