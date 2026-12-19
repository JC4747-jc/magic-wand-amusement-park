from pathlib import Path as P
import json,subprocess,hashlib,zipfile,re,sys
def sha(f):
 with f.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
base=P(__file__).resolve().parent
folder=base/sys.argv[1]
prior=base.parent/'android-flow-20261218'
previous=read(prior/'acceptance.json')
src=read(base/'candidate-input.json')
subprocess.run([sys.executable,str(base/'verify_inputs.py'),src['gitHead']],check=True)
inputRows=src['payloadFiles']
assert inputRows==read(folder/'source-input.json')['payloadFiles']
inputs={f['path']:f['sha256'] for f in inputRows}
delta=read(folder/'staged-delta.json')
baseline=read(base/'before.json')
project=P('D:/MagicMRSourceCandidate/20261120')
assert len(baseline)==1840
for k,v in baseline.items():assert sha(project/k)==v,k
for f in delta:
 p=P('D:/MagicMRSourceCandidate/20261120')/f['path']
 assert (sha(p) if p.exists() else None)==baseline.get(f['path']),p
r=read(folder/'build.log.resources.json')
assert r['outcome']=='FULL_BUILD_COMPLETED' and not r['guardStop']
apk=folder/'AllScenesValidation.apk'
digest=sha(apk)
structure=read(folder/'apk-structure.json')[0]
assets=read(folder/'apk-source-assets.json')
assert digest==structure['sha256']==assets['sha256']
assert structure['signature_pass'] and structure['crc_pass'] and structure['package']==previous['package']
assert set(previous['assets'])<=set(assets['sourceAssets'])
sdk=P('D:/Unity/Hub/Editor/6000.0.26f1/Editor/Data/PlaybackEngines/AndroidPlayer/SDK')
subprocess.run([str(sdk/'build-tools/34.0.0/zipalign.exe'),'-c','4',str(apk)],check=True)
entries={}
old=prior/'android-flow-20261218-v6'/'AllScenesValidation.apk'
assert sha(old)==previous['sha256']
with zipfile.ZipFile(apk) as z,zipfile.ZipFile(old) as before:
 assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
 libs=[n for n in z.namelist() if n.startswith('lib/arm64-v8a/') and n.endswith('.so')]
 assert len(libs)==16
 order=[s.decode() for s in re.findall(rb'Assets/Scenes/[A-Za-z0-9_]+\.unity',z.read('assets/bin/Data/globalgamemanagers'))]
 assert order==previous['scenes'] and order[0].endswith('/BridgeStereoFusion.unity')
 for i in range(15):assert z.getinfo(f'assets/bin/Data/level{i}').file_size>0
 markers=previous['metadataMarkers']+['cyberMix','styleProgress']
 data=z.read('assets/bin/Data/Managed/Metadata/global-metadata.dat')
 for marker in markers:assert marker.encode()+b'\0' in data,marker
 for path in previous['assets']+['Assets/Resources/MagicMR/PhotoCard.shader','Assets/Resources/MagicMR/PetOutline.shader']:
  meta=P(path+'.meta')
  assert sha(meta)==inputs[meta.as_posix()],path
  guid=re.search(rb'(?m)^guid: ([0-9a-f]{32})\s*$',meta.read_bytes())[1].decode()
  key='assets/bin/Data/'+guid
  blob=z.read(key)
  assert blob and guid not in entries
  changed=blob!=before.read(key)
  if path in [x['path'] for x in src['changes']]:
   assert changed and sha(P(path))==inputs[path],path
  entries[guid]=dict(path=path,changed=changed,packedSha256=hashlib.sha256(blob).hexdigest())
pre=read(base/'android-style-20261219-r2/prewarm.log.resources.json')
assert not pre['guardStop'] and pre['exitCode']==0
report=dict(prewarmMinGiB=pre['minimumSampledFreeRAMGiB'],sha256=digest,bytes=apk.stat().st_size,source=src['gitHead'],prior=previous['sha256'],scenes=order,libs=libs,metadata=markers,entries=entries,restored=len(baseline),temporaryChanges=len(delta),zipalign=True,resources={k:v for k,v in r.items() if k.startswith(('minimum','maximum'))},proof={p.name:sha(p) for p in [base/'candidate-input.json',folder/'build.log',*folder.glob('*.json')]})
(base/'acceptance.json').write_text(json.dumps(report,indent=2)+'\n')
print(digest,report['resources'],[v['path'] for v in entries.values() if v['changed']])
