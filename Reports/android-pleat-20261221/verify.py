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
subprocess.run([sys.executable,str(base/'check_preflight.py')],check=True)
proof=read(base/'preflight.json')
staged=inputRows
assert staged==read(folder/'source-input.json')['payloadFiles']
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
assert 'Verified using v2 scheme (APK Signature Scheme v2): true' in signature
gradle=project/'Library/Bee/Android/Prj/IL2CPP/Gradle'
assert sha(gradle/'launcher/build/outputs/apk/release/launcher-release.apk')==digest
subprocess.run([str(sdk/'build-tools/34.0.0/zipalign.exe'),'-c','4',str(apk)],check=True)
entries={}
prior=base.parent/'android-filament-20261221'
previousDigest=read(prior/'acceptance.json')['sha256']
old=prior/'android-filament-20261221-r9'/'AllScenesValidation.apk'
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
 markers=previous['metadataMarkers']+['cyberMix','styleProgress','brushWorld','brushWeight','autumnGust','springGust']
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
assert folder.name==base.name+'-r1'
stages={row['run']:row for row in proof['runs']}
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
 assert native==hashlib.sha256(before.read(lib)).hexdigest()
 assert hashlib.sha256(before.read(lib)).hexdigest()==read(prior/'acceptance.json')['nativeSha256']
assert len(entries)==15 and [v['path'] for v in entries.values() if v['changed']]==['Assets/MagicMR/NaturalJellyfish.shader']
for index,name,keys in [
 (1,'ParkActor_PoseBronzeArc',['Mathf_SmoothStep','Transform_TransformPoint']),
 (1,'ParkActor_PoseStatueStar',['Mathf_SmoothStep','Transform_TransformPoint']),
 (1,'ParkActor_PoseNarrative',['___narrative']),
 (0,'NaturalJellyfish_Initialize',['ShaderVariantCollection_WarmUp']),
 (1,'ParkActor_PoseDreamStar',['___dreamPopOrigin','Transform_set_position','Mathf_SmoothStep','0.25999999f','0.155000001f','0.0140000004f']),
 (1,'ParkActor_PoseSeasonLeaf',['ParkActor_IsSpringPetal','0.0949999988f','0.0780000016f']),
 (1,'ParkActor_PosePetHeart',['___rewardPlane','Quaternion_AngleAxis']),
 (1,'ParkActor_PoseBugFeedback',['Mathf_InverseLerp','Transform_set_localRotation']),
 (3,'ParkController_LoseObservation',['ParkController_ResetHandState','ParkActor_SetTracked','ParkController_ReleaseSurface','___confirmations']),
 (1,'ParkActor_PoseCandy',['1.22000003f','0.0309999995f','Transform_set_rotation']),
 (1,'ParkActor_PoseDanceBeat',['6.0f','Mathf_SmoothStep','Transform_set_rotation','0.0759999976f','0.0540000014f','0.116999999f']),
 (4,'RoomPhotoTransfer_Draw',['0.349999994f','sqrtf','RoomWindowLandscape_LakePoint'])]:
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
nativeTarget=project/'Library/Bee/artifacts/Android/d8kzr/libil2cpp.so'
with nativeTarget.open('rb') as stream:
 header=stream.read(65536)
 prefix=bytes.fromhex('040000001400000003000000474e5500')
 i=header.index(prefix)+len(prefix)
 expectedId=header[i:i+20].hex()
assert expectedId==read(prior/'acceptance.json')['arm64BuildId']
note=bytes.fromhex('040000001400000003000000474e5500'+expectedId)
with nativeTarget.open('rb') as stream:assert note in stream.read(65536)
with zipfile.ZipFile(apk) as z,zipfile.ZipFile(old) as before:
 with z.open(lib) as stream:assert note in stream.read(65536)
 with before.open(lib) as stream:assert note in stream.read(65536)
report=dict(arm64BuildId=expectedId,nativeSha256=native,cppSha256=sha(cpp),methods=methods,stages=stages,sha256=digest,bytes=apk.stat().st_size,source=src['gitHead'],prior=previousDigest,scenes=order,libs=libs,metadata=markers,entries=entries,restored=len(baseline),temporaryChanges=len(delta),zipalign=True,resources={k:v for k,v in r.items() if k.startswith(('minimum','maximum'))},proof={p.name:sha(p) for p in [base/'candidate-input.json',folder/'build.log',*folder.glob('*.json')]})
finalDag=project/'Library/Bee/Player0ca1829b.dag'
buildlog=(folder/'build.log').read_text(errors='replace')
assert 'ANDROID_PREFLIGHT_REUSED' not in buildlog and 'assembleRelease' in buildlog
assert '*** Tundra build success' in buildlog[:buildlog.rindex('assembleRelease')]
report.update(dag=sha(finalDag),preflightSha256=sha(base/'preflight.json'),unityBuildReport=False,offlineGradle=True,exportedDataFiles=len(exported),signature=signature,crc=True,package=previous['package'],offlineMinGiB=min(i['freeRAMGiB'] for i in offline['samples']))
assert not any(msg in buildlog for msg in ['OutOfMemoryException','Script Compilation Error','Tundra build failed'])
db=project/'Library/BuildPlayerData/Editor/TypeDb-All.json'
assert sha(db)==read(prior/'acceptance.json')['typeDb']
assert b'tree view active' in data
report.update(typeDb=sha(db),gradleLog=sha(folder/'gradle.stdout.log'))
assert 'Rebuilding Data files because Assets/MagicMR/NaturalJellyfish.shader is dirty (hash)' in buildlog
assert 'Compiling shader "MagicMR/NaturalJellyfish"' in buildlog and 'Shader error' not in buildlog
generated={}
for name in ['PerformanceTestRunInfo','PerformanceTestRunSettings']:
 guid=re.search(r'(?m)^guid: ([0-9a-f]{32})',(folder/'generated'/(name+'.json.meta')).read_text())[1]
 generated[guid]=name
with zipfile.ZipFile(apk) as z,zipfile.ZipFile(old) as before:
 def hashes(archive):
  result={}
  for key in archive.namelist():
   with archive.open(key) as stream:result[key]=hashlib.file_digest(stream,'sha256').hexdigest()
  return result
 a,b=hashes(before),hashes(z)
 diff={k:[a.get(k),b.get(k)] for k in sorted(a.keys()|b.keys()) if a.get(k)!=b.get(k)}
 for guid,name in generated.items():assert name.encode() in z.read('assets/bin/Data/'+guid)
 shaderGuid=next(k for k,v in entries.items() if v['changed'])
 removed={k.split('/')[-1]:next(name for name in generated.values() if name.encode() in before.read(k)) for k in a.keys()-b.keys()}
 assert sorted(removed.values())==sorted(generated.values())
 allowed=set(generated)|set(removed)|{shaderGuid,'globalgamemanagers','boot.config','unity_app_guid'}
 assert set(diff)=={'assets/bin/Data/'+k for k in allowed}
 report.update(changedFiles=diff,generated=generated,removed=removed,zipEntries=len(b))
(base/'acceptance.json').write_text(json.dumps(report,indent=2)+'\n')
print(digest,report['resources'],[v['path'] for v in entries.values() if v['changed']])
