from pathlib import Path as P
from PIL import Image,ImageChops
import hashlib,json,subprocess,shutil
d=P(__file__).parent
parent='6c33070b1e9358365483ef575db5c3069cdd2e53'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
run=d.name+'-r2'
b=d/run
prior=d.parent/'statue-calibrated-hci-20261123'
log=prior/run
s=read(b/'source-input.json')
project=P(s['candidateRoot'])
out=project/'.codex-tmp'/('statue-calibrated-hci-checks-'+run)
fix=project/'.codex-tmp/statue-calibrated-hci-fixture'
r=read(log/'resources.json')
assert r['passed'] and not r['guardStop'] and r['sourceMetadataSha256'].lower()==sha(b/'source-input.json')
assert r['launcherSha256'].lower()==sha(P('Tools/run_room_magic_review_bounded.ps1'))
binding=read(prior/'input-v6.json')['fixtures']
assert len(binding)==6
for k,h in binding.items():assert sha(fix/k)==h
timeline=read(prior/'picf-timeline.json')
rows=[json.loads(l) for l in (fix/'replies.jsonl').read_text().splitlines()]
assert len(rows)==203 and rows==[x['reply'] for x in timeline]
cfg=read(fix/'input.json')
ids=[cfg['firstId'],cfg['secondId']]
assert ids[0]!=ids[1]
for n,x in enumerate(rows,1):
 assert x['frame_id']==n and x['status']=='OK' and x['scene']=='statue' and x['weights_sha256']==rows[0]['weights_sha256']
 if 113<=n<=115 or 132<=n<=146:assert not x['detections']
 else:assert x['detections'][0]['instance_id']==ids[int(n>146)] and x['detections'][0]['class']=='Statue'
inputs=s['payloadFiles']
assert len(inputs)==1860
with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
 for item in inputs[:1858]:
  proc.stdin.write((parent+':'+item['path']+'\n').encode())
  proc.stdin.flush()
  _,kind,size=proc.stdout.readline().split()
  assert kind==b'blob' and hashlib.sha256(proc.stdout.read(int(size))).hexdigest()==item['sha256'],item['path']
  assert proc.stdout.read(1)==b'\n'
 proc.stdin.close()
 assert proc.wait()==0
assert inputs[-2]['sha256']==sha(P('Tools/StatueCalibratedHciChecks.cs'))
assert inputs[-1]['sha256']==sha(d/'test-meta.txt')
base=read(d.parent/'android-stars-20261220/before.json')
assert len(base)==1840 and all(sha(project/k)==v.lower() for k,v in base.items())
assert {x.relative_to(project).as_posix() for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}==set(base)
trace=(out/'trace.txt').read_text(encoding='utf-8-sig')
assert (out/'result.txt').read_text(encoding='utf-8-sig').startswith('PASS:')
assert [l.split()[0] for l in trace.splitlines() if ' accepted, synthetic joints' in l]==['A','B','C','D','ReopenStory','RetainedCast','Recast','RecastStory']
assert [l.split(' on ')[1] for l in trace.splitlines() if l.startswith('Chapter ready')]==[k+': STATUE STORY  1 / 4' for k in ids]
for text in ['BridgeStereoFusion.Statue -> ParkStatue','short loss frame=113','short recovery','long loss frame=132','selected '+ids[1]]:assert text in trace
sheet=Image.new('RGB',(1140,620))
for i,k in enumerate(['A-cartoon','B-stretch','D-wish-garden','C-story','C-story-detail','C-recast-detail']):
 im=Image.open(out/(k+'.png')).convert('RGB')
 assert im.size==(760,620)
 sheet.paste(im.resize((380,310)),(380*(i%3),310*(i//3)))
 if i==4:chapter=im.crop((70,110,690,510))
 if i==5:
  after=im.crop((70,110,690,510))
  diff=ImageChops.difference(chapter,after)
  changed=sum(p!=(0,0,0) for p in diff.get_flattened_data())
  peak=max(x[1] for x in diff.getextrema())
  assert peak<=3
  def mask(img):return img.getchannel('R').point(lambda r:255 if r<100 else 0)
  assert mask(chapter).tobytes()==mask(after).tobytes()
  for y,z in [(0,90),(90,285),(285,400)]:assert mask(after).crop((0,y,620,z)).histogram()[255]>1000
sheet.save(d/'review.png')
for name in ['trace.txt','result.txt']:shutil.copyfile(out/name,d/name)
report=dict(parent=parent,run=run,weight=rows[0]['weights_sha256'],frames=len(rows),ids=ids,fixtures=binding,minFree=min(x['freeRAMGiB'] for x in r['samples']),hashes={p.name:sha(p) for p in [b/'source-input.json',log/'resources.json',log/'unity.log',prior/'picf-timeline.json',*out.glob('*.png'),*out.glob('*.txt')]})
report.update(changedPixels=changed,peakChannelDifference=peak)
print(report['minFree'],changed,peak)
(d/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
