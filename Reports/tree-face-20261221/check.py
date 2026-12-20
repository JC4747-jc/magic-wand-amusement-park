from pathlib import Path
import hashlib,json,sys
from PIL import Image
root=Path(__file__).resolve().parent
project=Path('D:/MagicMRSourceCandidate/20261120')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
e={}
for n in (2,int(sys.argv[1])):
 name=root.name+'-season-r'+str(n)
 run=root/name
 out=project/'.codex-tmp'/('miti360-hci-season-'+name)
 resources=json.loads((run/'service-resources.json').read_bytes())
 assert not resources['guardStops'] and resources['nativeExit']==0
 assert (out/'result.txt').read_text().startswith('PASS:')
 for f in json.loads((run/'staged-delta.json').read_bytes()):
  p=project/f['path']
  assert (sha(p) if p.exists() else None)==(f['oldSha256'] or None)
 manifest=json.loads((run/'source-input.json').read_bytes())
 files={f['path']:f['sha256'] for f in manifest['payloadFiles']}
 actor='Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs'
 if n==2:base=files
 else:
  assert [p for p in files if base.get(p)!=files[p]]==[actor] and files[actor]==sha(Path(actor)) and base.keys()==files.keys()
 rows=[list(map(float,s.split())) for s in (out/'expression.tsv').read_text().splitlines()]
 t=rows[0][0]
 eye=max(r[1] for r in rows)
 blink=min(r[1] for r in rows if 1.2<r[0]-t<6)/eye
 assert blink<.3
 if n!=2:
  assert min(h for a,h,y in rows if a-t<.15)<eye*.5
  assert max(h for a,h,y in rows if .32<a-t<.6)>.95*eye
  assert min(y for a,h,y in rows if a-t<.15)<.0002 and min(y for a,h,y in rows if .7<a-t<1.3)>.0028
 for p in ['02-awake.png','08-face-detail.png','expression.tsv','result.txt']:
  (root/('r%d-'%n+p)).write_bytes((out/p).read_bytes())
 im=Image.open(out/'02-awake.png')
 bright=sum(1 for x in range(396,419) for y in range(560,579) if min(im.getpixel((x,y))[:2])>145)
 e[n]=dict(files=len(files),actor=files[actor],minFreeGiB=min(s['freeRAMGiB'] for s in resources['samples']),samples=len(rows),blinkRatio=blink,eyeHeight=eye,smileRise=max(r[2] for r in rows),brightPixels=bright,hashes={p.name:sha(p) for p in [run/'source-input.json',run/'service-resources.json',out/'result.txt',out/'expression.tsv',out/'render-state-samples.txt',out/'public-picf-chain.txt']})
 print(n,bright,blink,eye)
 reply=(out/'public-picf-chain.txt').read_text().strip().splitlines()[-1]
 assert 'acceptedReplies=' in reply and 'repeatedStereoPair=True' in reply
 e[n]['reply']=reply
 e[n]['mouthBright']=sum(im.getpixel((x,y))[0]>150 for y in range(571,575) for x in range(402,414))
 e[n]['eyesBright']=sum(min(im.getpixel((x,y))[:2])>145 for y in range(563,570) for x in range(399,417))
 print(reply,e[n]['eyesBright'],e[n]['mouthBright'])
assert e[n]['brightPixels']>e[2]['brightPixels']
assert e[n]['eyesBright']>e[2]['eyesBright'] and e[n]['mouthBright']>=10
(root/'evidence.json').write_text(json.dumps(e,indent=2)+'\n')
