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
prior=base.parent/'android-gust-20261220'
previousDigest=read(prior/'acceptance.json')['sha256']
old=prior/'android-gust-20261220-r3'/'AllScenesValidation.apk'
assert sha(old)==previousDigest
with zipfile.ZipFile(apk) as z,zipfile.ZipFile(old) as before:
 assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
 libs=[n for n in z.namelist() if n.startswith('lib/arm64-v8a/') and n.endswith('.so')]
 assert len(libs)==16
 order=[s.decode() for s in re.findall(rb'Assets/Scenes/[A-Za-z0-9_]+\.unity',z.read('assets/bin/Data/globalgamemanagers'))]
 assert order==previous['scenes'] and order[0].endswith('/BridgeStereoFusion.unity')
 for i in range(15):assert z.getinfo(f'assets/bin/Data/level{i}').file_size>0
 markers=previous['metadataMarkers']+['cyberMix','styleProgress','brushWorld','brushWeight','autumnGust']
 data=z.read('assets/bin/Data/Managed/Metadata/global-metadata.dat')
 for marker in markers:assert marker.encode()+b'\0' in data,marker
 for path in previous['assets']+['Assets/Resources/MagicMR/PhotoCard.shader','Assets/Resources/MagicMR/PetOutline.shader','Assets/MagicMR/NaturalTreeLeaves.shader']:
  meta=P(path+'.meta')
  assert sha(meta)==inputs[meta.as_posix()],path
  guid=re.search(rb'(?m)^guid: ([0-9a-f]{32})\s*$',meta.read_bytes())[1].decode()
  key='assets/bin/Data/'+guid
  blob=z.read(key)
  assert blob and guid not in entries
  changed=blob!=before.read(key)
  if path in src['changes']:
   assert changed and sha(P(path))==inputs[path],path
  entries[guid]=dict(path=path,changed=changed,packedSha256=hashlib.sha256(blob).hexdigest())
pre=read(base/'android-lake-20261220-r2/prewarm.log.resources.json')
assert not pre['guardStop'] and pre['exitCode']==4 and pre['outcome']=='CODEGEN_COMPLETE_DAG_REFRESH_REQUIRED_NOT_APK'
prep=read(base/'android-lake-20261220-r1/build.log.resources.json')
assert prep['outcome']=='CODEGEN_DAG_READY_NOT_APK'
assert {x.relative_to(project).as_posix() for a in ['Assets','Packages','ProjectSettings'] for x in (project/a).rglob('*') if x.is_file()}==set(baseline)
refresh=read(base/'android-lake-20261220-r4/prewarm.log.resources.json')
assert refresh['exitCode']==0 and not refresh['guardStop'] and refresh['dagSha256']!=pre['dagSha256']
assert folder.name=='android-lake-20261220-r5'
stages={}
for stage in sorted(base.glob('android-lake-20261220-r[12345]')):
 assert read(stage/'source-input.json')['payloadFiles']==inputRows
 log=next(stage.glob('*.resources.json'))
 stats=read(log)
 if stage.name.endswith('-r3'):
  assert stats['guardStop']=='Host RAM below 3 GiB' and stats['outcome']=='BUILD_NOT_COMPLETED'
 else:assert not stats['guardStop']
 stages[stage.name]=dict(resourcesSha256=sha(log),outcome=stats['outcome'],growthMiB=stats['maximumSampledDiskGrowthMiB'],freeGiB=stats.get('minimumSampledFreeMemoryGiB',stats.get('minimumSampledFreeRAMGiB')))
assert len(stages)==5
cpp=project/'Library/Bee/Android/Prj/IL2CPP/Il2CppBackup/il2cppOutput/MagicMR__4.cpp'
text=cpp.read_bytes()
methods={}
for name,keys in [('Draw',['Mathf_SmoothStep']),('Step',['___motion','Mathf_MoveTowards'])]:
 start=text.rindex(('void PointFlowerMorph_'+name+'_m').encode())
 part=text[start:text.index(b'\n}',start)]
 assert all(k.encode() in part for k in keys)
 methods[name]=dict(markers=keys,bodySha256=hashlib.sha256(part).hexdigest())
with zipfile.ZipFile(apk) as z,zipfile.ZipFile(old) as before:
 lib='lib/arm64-v8a/libil2cpp.so'
 native=hashlib.sha256(z.read(lib)).hexdigest()
 assert native!=hashlib.sha256(before.read(lib)).hexdigest()
 assert hashlib.sha256(before.read(lib)).hexdigest()==read(prior/'acceptance.json')['nativeSha256']
assert len(entries)==15 and [v['path'] for v in entries.values() if v['changed']]==['Assets/MagicMR/NaturalJellyfish.shader']
assert sha(P('Assets/Scripts/MagicMR/RoomPhotoTransfer.cs'))==inputs['Assets/Scripts/MagicMR/RoomPhotoTransfer.cs']
start=text.rindex(b'void RoomPhotoTransfer_Draw_m')
body=text[start:text.index(b'\n}',start)]
oldDraw='6d97b28f61577242c6adb6da82a12e04f4cc4239d51b6c27db867c8099d4a39c'
newDraw=hashlib.sha256(body).hexdigest()
assert newDraw=='1f7f8014a0b604616d25dc7e40594679f3645f88a87e380c381d81d9a181b4fc' and b'sqrtf' in body
assert newDraw!=oldDraw and body.count(b'RoomWindowLandscape_LakePoint')==2
methods['RoomPhotoTransfer.Draw']=dict(bodySha256=newDraw,previousBodySha256=oldDraw,lakePointCalls=2)
nativeTarget=P(refresh['target'])
expectedId='de17f2f5519129e9b57ce25b048102caa4605c53'
note=bytes.fromhex('040000001400000003000000474e5500'+expectedId)
with nativeTarget.open('rb') as stream:assert note in stream.read(65536)
with zipfile.ZipFile(apk) as z,zipfile.ZipFile(old) as before:
 with z.open(lib) as stream:assert note in stream.read(65536)
 with before.open(lib) as stream:assert note not in stream.read(65536)
report=dict(arm64BuildId=expectedId,nativeSha256=native,cppSha256=sha(cpp),methods=methods,stages=stages,dag=refresh['dagSha256'],initialDag=pre['dagSha256'],prepMinGiB=prep['minimumSampledFreeMemoryGiB'],prewarmMinGiB=refresh['minimumSampledFreeRAMGiB'],sha256=digest,bytes=apk.stat().st_size,source=src['gitHead'],prior=previousDigest,scenes=order,libs=libs,metadata=markers,entries=entries,restored=len(baseline),temporaryChanges=len(delta),zipalign=True,resources={k:v for k,v in r.items() if k.startswith(('minimum','maximum'))},proof={p.name:sha(p) for p in [base/'candidate-input.json',folder/'build.log',*folder.glob('*.json')]})
(base/'acceptance.json').write_text(json.dumps(report,indent=2)+'\n')
print(digest,report['resources'],[v['path'] for v in entries.values() if v['changed']])
