from pathlib import Path as P
from PIL import Image
import json,hashlib,shutil
base=P('Reports/room-style-20261219')
run=base.name+'-r1'
out=P('D:/MagicMRSourceCandidate/20261120/.codex-tmp/bridge-room-chain-checks-room-style-20261219-r1')
log=P('Reports/bridge-room-chain-20261122')/run
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
manifest=base/run/'source-input.json'
src=read(manifest)
inputs={x['path']:x['sha256'] for x in src['payloadFiles']}
prior=read(P('Reports/room-candy-20261219/room-candy-20261219-r2/source-input.json'))
changes=[x['path'] for x in prior['payloadFiles'] if inputs[x['path']]!=x['sha256']]
print(changes)
assert len(inputs)==1860 and len(changes)==3
for k in changes:assert sha(P(k))==inputs[k]
delta=read(base/run/'staged-delta.json')
for f in delta:
 p=P(src['candidateRoot'])/f['path']
 assert (sha(p) if p.exists() else None)==f['oldSha256']
r=read(log/'resources.json')
assert r['passed'] and not r['guardStop'] and (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
assert 'Explicit stale hand interrupted' in (out/'trace.txt').read_text(encoding='utf-8-sig')
assert not any(x in (log/'unity.log').read_text(errors='replace') for x in ['MissingReferenceException:', 'InvalidOperationException:', 'error CS','Shader error'])
bounds={}
frames=[]
for n in range(1,37):
 im=Image.open(out/f'style-{n:02}.png').convert('RGBA')
 box=im.getchannel('A').getbbox()
 assert box and min(box[0],box[1],480-box[2],360-box[3])>0,(n,box)
 bounds[str(n)]=box
 alpha=im.getchannel('A')
 if n>=12:assert 5000<sum(alpha.histogram()[5:]) and alpha.getextrema()[1]<190
 frames.append(im.convert('RGB'))
assert 'Style 36 frames' in (out/'trace.txt').read_text(encoding='utf-8-sig')
assert 'Candy 48 frames: peak=24' in (out/'trace.txt').read_text(encoding='utf-8-sig')
assert 'Palm visual: travel=' in (out/'trace.txt').read_text(encoding='utf-8-sig')
for n in ['room-main.png','recognized-room-effects.png','trace.txt','result.txt']:shutil.copyfile(out/n,base/n)
frames[0].save(base/'style.gif',save_all=True,append_images=frames[1:],duration=50,loop=0)
report=dict(run=run,restored=len(delta),inputs=len(inputs),changed={k:inputs[k] for k in changes},bounds=bounds,minFreeGiB=min(x['freeRAMGiB'] for x in r['samples']),hashes={p.name:sha(p) for p in [manifest,log/'unity.log',log/'resources.json',*out.glob('*.txt'),*out.glob('*.png')]})
(base/'evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print(report['minFreeGiB'])
