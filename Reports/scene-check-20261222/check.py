from pathlib import Path as P
import json,hashlib,subprocess,datetime
d=P('Reports/scene-check-20261222')
old=d.parent/'scene-map-20261220'
rev='c08b816f64a777d046ec0561037622ec82ffc818'
git=lambda *args:subprocess.check_output(['git',*args])
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
import sys,shutil
v=int(sys.argv[1])
run=d.name+'-LegacyStartup-v'+str(v)
lab=d/run
project=P('D:/MagicMRSourceCandidate/20261120')
out=project/('.codex-tmp/legacy-startup-'+run)
log=d.parent/'scene-startup-review-20261120'/run
base=d.parent/'android-gap-20261222'
files=read(lab/'source-input.json')['payloadFiles']
expected=files
assert len(files)==1860 and len(set(x['path'] for x in files))==1860
old=read(base/'candidate-input.json')['payloadFiles']
package=read(base/'acceptance.json')
assert package['source']==read(base/'candidate-input.json')['gitHead'] and git('diff','--name-only',package['source'],rev,'--','Assets','Packages','ProjectSettings')==b'' and expected==old
assert sha(base/(base.name+'-r17')/'AllScenesValidation.apk')==package['sha256']
with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
 for x in old:
  proc.stdin.write((rev+':'+x['path']+'\n').encode());proc.stdin.flush()
  oid,kind,size=proc.stdout.readline().split()
  assert kind==b'blob' and hashlib.sha256(proc.stdout.read(int(size))).hexdigest()==x['sha256'],x['path']
  assert proc.stdout.read(1)==b'\n'
 proc.stdin.close()
 assert proc.wait()==0
before=read(base/'before.json')
restored={x.relative_to(project).as_posix():sha(x) for f in ['Assets','Packages','ProjectSettings'] for x in (project/f).rglob('*') if x.is_file()}
assert before==restored and len(before)==1840
stats=read(log/'resources.json')
assert stats['passed'] and not stats['guardStop'] and stats['sourceMetadataSha256'].lower()==sha(lab/'source-input.json')
assert (out/'result.txt').read_text().startswith('PROBE_COMPLETE: 8 actual scene startups; 0 error logs.')
import csv
plan=P('BRANCH_SCENE_PLAN.md').read_text(encoding='utf-8-sig').splitlines()
scenes={line.split('|')[1].strip() for line in plan[697:711]}
assert len(scenes)==14 and scenes|{'ForestBlockout'}=={P(x).stem for x in package['scenes']}
matrix=d.parent/'matrix-5c6afcdb'
audit=read(matrix/'evidence.json')
assert audit['apk']==package['sha256'] and audit['source']==package['source']
assert sha(matrix/'matrix.csv')==audit['hashes']['matrix.csv']
table=list(csv.reader((matrix/'matrix.csv').read_text(encoding='utf-8-sig').splitlines()))[1:]
goals={}
for line in plan[311:319]:
 case,spells=[x.strip() for x in line.split('|')[1:3]]
 for key,title in zip('ABCD',spells.split(' / '),strict=True): goals[case,key]=title
assert len(goals)==len(table)==32 and set(goals)=={tuple(r[:2]) for r in table}
routes=(matrix/'routes.txt').read_text()
with (d/'coverage.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['案例','手势','计划用语','当前试测内容','编辑器范围','截图','真实定位与 PICO'])
 for r in table:
  if r[4]=='暂停':assert r[0].startswith('打火机') and not r[7]
  else:
   assert sha(matrix/r[7])==r[8]==audit['samples'][r[7]]['sha256']
   scene='Park'+r[7].split('-')[0].replace('Willow','Tree')
   assert scene in scenes and scene+': saved Bridge route' in routes
  w.writerow([*r[:2],goals[tuple(r[:2])],r[3],r[4],r[7],'未验收'])
legacy={}
for p in out.glob('*.json'):
 a=read(p);name=p.stem
 assert name==a['scene'] and a['activeCameras'] and a['errors']==0
 image=p.with_suffix('.png')
 shutil.copyfile(image,d/image.name)
 legacy[name]={k:a[k] for k in ['activeCameras','projectComponents','warnings','errors','warningMessages']}
 legacy[name].update(json=sha(p),image=sha(image))
assert set(legacy)=={n for n in scenes if not n.startswith('Park')}
cap=d.parent/'capture-canvas-20261221'
c=read(cap/'evidence.json')
current={i['path']:i['sha256'] for i in expected}
timeline={}
for scene in ['SampleScene','DesktopCaptureDemo']:
 a=c['runs'][scene+'-r2']
 m=cap/a['run']/'source-input.json'
 assert sha(m)==a['input']
 snapshots={i['path']:i['sha256'] for i in read(m)['payloadFiles']}
 for k in ['Assets/CaptureTo2D.cs','Assets/Scenes/'+scene+'.unity']:assert current[k]==snapshots[k]
 trial=project/'.codex-tmp'/(('sample-' if scene=='SampleScene' else '')+'capture-animation-timeline-'+a['run'])
 assert all(sha(trial/n)==h for n,h in a['files'].items())
 timeline[scene]=dict(run=a['run'],rawFiles=len(a['files']),input=sha(m),result=(trial/'result.txt').read_text()[:300])
report=dict(source=rev,apk=package['sha256'],checked=stats['checkedAtUtc'],plan=sha(P('BRANCH_SCENE_PLAN.md')),run=run,inputs=sha(lab/'source-input.json'),guard=sha(log/'resources.json'),unity=sha(log/'unity.log'),restored=len(before),legacy=legacy,timeline=timeline,coverage=sha(d/'coverage.csv'),matrix=sha(matrix/'evidence.json'))
(d/'audit.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
print(len(legacy),sum(a['warnings'] for a in legacy.values()),len(goals))
