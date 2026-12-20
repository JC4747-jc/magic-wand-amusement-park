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
assert r['outcome']=='BUILD_NOT_COMPLETED' and r['guardStop']=='Host RAM below 3 GiB'
offline=read(folder/'gradle.resources.json')
assert offline['exitCode']==0 and not offline['guardStop']
assert 'BUILD SUCCESSFUL' in (folder/'gradle.stdout.log').read_text()
apk=folder/'AllScenesValidation.apk'
digest=sha(apk)
sdk=P('D:/Unity/Hub/Editor/6000.0.26f1/Editor/Data/PlaybackEngines/AndroidPlayer/SDK')
tools=sdk/'build-tools/34.0.0'
package=subprocess.check_output([str(tools/'aapt.exe'),'dump','badging',str(apk)]).decode(errors='replace')
assert ("package: name='"+previous['package']+"'") in package
signature=subprocess.check_output([str(sdk.parent/'OpenJDK/bin/java.exe'),'-Xmx256m','-jar',str(tools/'lib/apksigner.jar'),'verify','--verbose',str(apk)]).decode()
assert 'Verifies' in signature
gradle=project/'Library/Bee/Android/Prj/IL2CPP/Gradle'
assert sha(gradle/'launcher/build/outputs/apk/release/launcher-release.apk')==digest
subprocess.run([str(sdk/'build-tools/34.0.0/zipalign.exe'),'-c','4',str(apk)],check=True)
entries={}
prior=base.parent/'android-stars-20261220'
previousDigest=read(prior/'acceptance.json')['sha256']
old=prior/'android-stars-20261220-r5'/'AllScenesValidation.apk'
assert sha(old)==previousDigest
with zipfile.ZipFile(apk) as z,zipfile.ZipFile(old) as before:
 assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
 root=gradle/'unityLibrary/src/main'
 exported=[p for p in (root/'assets/bin/Data').rglob('*') if p.is_file()]
 assert len(exported)>15
 for p in exported:
  with z.open(p.relative_to(root).as_posix()) as stream:
   assert hashlib.file_digest(stream,'sha256').hexdigest()==sha(p),p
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
assert src['priorBuildSource']==read(prior/'acceptance.json')['source']
assert sha(prior/'candidate-input.json')==src['priorInputSha256']
priorRows=read(prior/'candidate-input.json')['payloadFiles']
assert [r['path'] for r in inputRows if r not in priorRows]==src['changes']
assert {x.relative_to(project).as_posix() for a in ['Assets','Packages','ProjectSettings'] for x in (project/a).rglob('*') if x.is_file()}==set(baseline)
prep=read(base/(base.name+'-r2')/'build.log.resources.json')
assert prep['outcome']=='BUILD_NOT_COMPLETED' and prep['guardStop']=='Host RAM below 3 GiB'
assert any('Player0ca1829b.dag' in cmd for cmd in prep['backendArguments'])
pre=read(base/(base.name+'-r6')/'prewarm.log.resources.json')
assert pre['guardStop']=='Host RAM below 3 GiB'
first=read(base/(base.name+'-r7')/'prewarm.log.resources.json')
assert first['dagSha256']==pre['dagSha256']=='f6053f652ebabdf7a23f3ecce81665d4aa4c8e97869cb518e26186e9e25f7790'
assert first['exitCode']==0 and first['editorRpcNodes']==0 and first['dependencyNodes']==686
refresh=read(base/(base.name+'-r8')/'prewarm.log.resources.json')
assert refresh['dagSha256']=='a53588640a2fea080460bb3dc63109f6e3d22f213013bc4521be057911fe3447'
assert refresh['exitCode']==0 and refresh['dependencyNodes']>0 and refresh['editorRpcNodes']==0
assert folder.name==base.name+'-r9'
stages={}
for suffix in ['r1','r2','r6','r7','r5','r8','r9']:
 stage=base/(base.name+'-'+suffix)
 assert read(stage/'source-input.json')['payloadFiles']==inputRows
 log=next(stage.glob('*.resources.json'))
 stats=read(log)
 if suffix in ['r1','r2','r6','r5','r9']:
  assert stats['guardStop']=='Host RAM below 3 GiB' and stats['exitCode']!=0
 else:
  assert not stats['guardStop'] and stats['exitCode']==0
 stages[stage.name]=dict(resourcesSha256=sha(log),outcome=stats['outcome'],growthMiB=stats['maximumSampledDiskGrowthMiB'],freeGiB=stats.get('minimumSampledFreeMemoryGiB',stats.get('minimumSampledFreeRAMGiB')))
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
for index,name,keys in [
 (1,'ParkActor_PoseBronzeArc',['Mathf_SmoothStep','Transform_TransformPoint']),
 (1,'ParkActor_PoseStatueStar',['Mathf_SmoothStep','Transform_TransformPoint']),
 (1,'ParkActor_PoseNarrative',['___narrative']),
 (0,'NaturalJellyfish_Initialize',['ShaderVariantCollection_WarmUp']),
 (1,'ParkActor_PoseDreamStar',['___dreamPopOrigin','Transform_set_position','Mathf_SmoothStep']),
 (1,'ParkActor_PosePetHeart',['___rewardPlane','Quaternion_AngleAxis']),
 (1,'ParkActor_PoseBugFeedback',['Mathf_InverseLerp','Transform_set_localRotation']),
 (3,'ParkController_LoseObservation',['ParkController_ResetHandState','ParkActor_SetTracked','ParkController_ReleaseSurface','___confirmations']),
 (4,'RoomPhotoTransfer_Draw',['sqrtf','RoomWindowLandscape_LakePoint'])]:
 candidates=[p for p in cpp.parent.glob('MagicMR*.cpp') if ('void '+name+'_m').encode() in p.read_bytes()]
 paths=[p for p in candidates if re.search(rb'void '+name.encode()+rb'_m\w+\s*\([^;]*?\)\s*\{',p.read_bytes())]
 assert len(paths)==1,(name,paths)
 path=paths[0]
 text=path.read_bytes()
 assert sha(path)==sha(project/'Library/Bee/artifacts/Android/il2cppOutput/cpp'/path.name)
 start=text.rindex(('void '+name+'_m').encode())
 body=text[start:text.index(b'\n}',start)]
 assert all(k.encode() in body for k in keys),(name,keys,path)
 methods[name]=dict(markers=keys,bodySha256=hashlib.sha256(body).hexdigest(),fileSha256=sha(path))
nativeTarget=P(refresh['target'])
with nativeTarget.open('rb') as stream:
 header=stream.read(65536)
 prefix=bytes.fromhex('040000001400000003000000474e5500')
 i=header.index(prefix)+len(prefix)
 expectedId=header[i:i+20].hex()
assert expectedId!=read(prior/'acceptance.json')['arm64BuildId']
note=bytes.fromhex('040000001400000003000000474e5500'+expectedId)
with nativeTarget.open('rb') as stream:assert note in stream.read(65536)
with zipfile.ZipFile(apk) as z,zipfile.ZipFile(old) as before:
 with z.open(lib) as stream:assert note in stream.read(65536)
 with before.open(lib) as stream:assert note not in stream.read(65536)
report=dict(arm64BuildId=expectedId,nativeSha256=native,cppSha256=sha(cpp),methods=methods,stages=stages,dag=refresh['dagSha256'],initialDag=pre['dagSha256'],prepMinGiB=prep['minimumSampledFreeMemoryGiB'],prewarmMinGiB=refresh['minimumSampledFreeRAMGiB'],sha256=digest,bytes=apk.stat().st_size,source=src['gitHead'],prior=previousDigest,scenes=order,libs=libs,metadata=markers,entries=entries,restored=len(baseline),temporaryChanges=len(delta),zipalign=True,resources={k:v for k,v in r.items() if k.startswith(('minimum','maximum'))},proof={p.name:sha(p) for p in [base/'candidate-input.json',folder/'build.log',*folder.glob('*.json')]})
report.update(unityBuildReport=False,offlineGradle=True,exportedDataFiles=len(exported),signature=signature,crc=True,package=previous['package'],offlineMinGiB=min(i['freeRAMGiB'] for i in offline['samples']))
(base/'acceptance.json').write_text(json.dumps(report,indent=2)+'\n')
print(digest,report['resources'],[v['path'] for v in entries.values() if v['changed']])
