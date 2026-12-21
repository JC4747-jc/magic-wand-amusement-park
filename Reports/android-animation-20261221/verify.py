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
staged=read(base/(base.name+'-r2')/'source-input.json')['payloadFiles']
assert staged==inputRows
final=read(folder/'source-input.json')['payloadFiles']
assert len(final)==1858 and [f['path'] for f in final]==[f['path'] for f in staged]
assert [x['path'] for x,y in zip(final,staged) if x!=y]==sorted(['Assets/Editor/AllScenesValidationBuild.cs','Assets/Editor/ResourceBoundedAndroidBuild.cs'])
for x,y in zip(final,staged):
 if x!=y:assert sha(base/(P(x['path']).name+'.stage'))==x['sha256']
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
assert r['outcome']=='FULL_BUILD_COMPLETED' and r['exitCode']==0 and not r['guardStop']
receipt=read(folder/'apk-source-assets.json')
inspection,=read(folder/'apk-structure.json')
assert all(inspection[k] for k in ('crc_pass','signature_pass','unaccepted_candidates_absent','packed_source_assets_pass'))
# Editor-only checks never enter Player; the second ParkActor partial is compiled into the same type.
assert set(src['changes'])=={'Assets/Editor/HciSeasonTreeChecks.cs','Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs','Assets/Scripts/MagicMR/ParkActor.cs','Assets/Scripts/MagicMR/NaturalStatueStretch.cs'}
assert set(['Assets/Scripts/MagicMR/ParkActor.cs','Assets/Scripts/MagicMR/NaturalStatueStretch.cs']+inspection['packed_required_sources']+['Assets/Resources/MagicMR/SwanLake.png'])<=set(receipt['sourceAssets'])
cs=set(re.findall('"([^"]+)"',(base/'ResourceBoundedAndroidBuild.cs.stage').read_text().split('var required=new[]{')[1].split('};')[0]))
assert len(cs)==40 and cs<=set(receipt['sourceAssets'])
assert set(inspection['packed_required_sources'])==cs|{'Assets/Resources/MagicMR/NaturalModels/PixelSpider.asset','Assets/Resources/MagicMR/NaturalModels/PixelCockroach.asset'}
apk=folder/'AllScenesValidation.apk'
digest=sha(apk)
assert digest==receipt['sha256']==inspection['sha256']
assert inspection['packed_scenes']==previous['scenes'] and len(previous['scenes'])==15
sdk=P('D:/Unity/Hub/Editor/6000.0.26f1/Editor/Data/PlaybackEngines/AndroidPlayer/SDK')
tools=sdk/'build-tools/34.0.0'
package=subprocess.check_output([str(tools/'aapt.exe'),'dump','badging',str(apk)]).decode(errors='replace')
assert ("package: name='"+previous['package']+"'") in package
signature=subprocess.check_output([str(sdk.parent/'OpenJDK/bin/java.exe'),'-Xmx256m','-jar',str(tools/'lib/apksigner.jar'),'verify','--verbose',str(apk)]).decode()
assert 'Verified using v2 scheme (APK Signature Scheme v2): true' in signature
gradle=project/'Library/Bee/Android/Prj/IL2CPP/Gradle'
assert sha(gradle/'launcher/build/outputs/apk/release/launcher-release.apk')==digest
subprocess.run([str(sdk/'build-tools/34.0.0/zipalign.exe'),'-c','4',str(apk)],check=True)
def sceneObjects(b):
 import struct
 assert int.from_bytes(b[8:12],'big')==22 and b[16]==0
 start=int.from_bytes(b[32:40],'big')
 pos=b.index(b'\0',48)+1
 def take(fmt):
  nonlocal pos
  row=struct.unpack_from('<'+fmt,b,pos)
  pos+=struct.calcsize('<'+fmt)
  return row
 platform,trees,count=take('i?i')
 assert platform==13 and not trees and 0<count<5000
 types=[]
 for _ in range(count):
  cls,_,_=take('i?h')
  types.append(cls)
  pos+=32 if cls==114 else 16
 n,=take('i')
 assert 0<n<5000
 result={}
 for _ in range(n):
  pos=(pos+3)&~3
  key,offset,size,idx=take('qqIi')
  assert key not in result and start+offset+size<=len(b)
  result[key]=(types[idx],b[start+offset:start+offset+size])
 return result
def node(b,title):
 import struct
 objects=sceneObjects(b)
 for key,(cls,data) in objects.items():
  if cls!=1:continue
  count,=struct.unpack_from('<I',data)
  off=4+12*count+4
  size,=struct.unpack_from('<I',data,off)
  if data[off+4:off+4+size]!=title.encode():continue
  transform,=struct.unpack_from('<q',data,8)
  t,rect=objects[transform]
  assert t==224 and struct.unpack_from('<iq',rect)==(0,key)
  return key,transform,rect[-40:]
 raise ValueError(title)
entries={}
prior=base.parent/'android-stereo-light-20261221'
previousDigest=read(prior/'acceptance.json')['sha256']
old=prior/(prior.name+'-r14')/'AllScenesValidation.apk'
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
 for literal in (b'_LakeReveal',b'_WorldToLake'):
  assert literal in data and literal in before.read('assets/bin/Data/Managed/Metadata/global-metadata.dat')
 for marker in ('treeWakeTime','lastTreeJoy','PoseTreeSmile'):
  token=marker.encode()+b'\0'
  assert token in data and token in before.read('assets/bin/Data/Managed/Metadata/global-metadata.dat')
 assert b'_cardInitialRotation\0' in data and b'_cardInitialRotation\0' in before.read('assets/bin/Data/Managed/Metadata/global-metadata.dat')
 for token in (b'LightStretch', b'SampleWristLights', b'WristLight', b'leftLight', b'rightLight'):
  assert token+b'\0' in data and token+b'\0' in before.read('assets/bin/Data/Managed/Metadata/global-metadata.dat')
 import struct
 # This Unity version stores Texture2D with length-prefixed name and aligned fields.
 lakeMeta='Assets/Resources/MagicMR/SwanLake.png.meta'
 raw=P(lakeMeta).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==inputs[lakeMeta]
 prevMeta=subprocess.check_output(['git','show',src['priorBuildSource']+':'+lakeMeta])
 assert prevMeta==raw
 lakeKey='assets/bin/Data/'+re.search(rb'(?m)^guid: ([0-9a-f]{32})',raw)[1].decode()
 lakeProof={}
 for label,archive,mode,bias in [('previous',before,2,-.45),('current',z,2,-.45)]:
  asset=archive.read(lakeKey)
  start=asset.index(b'\x08\0\0\0SwanLake')+12
  fields=struct.unpack_from('<23I',asset,start)
  assert fields[1:3]==(683,1024) and fields[5:7]==(3,11)
  actual=struct.unpack_from('<iif',asset,start+13*4)
  assert actual[:2]==(mode,1) and abs(actual[2]-bias)<1e-6,actual
  assert fields[3]==fields[22]==sum(max(1,683>>level)*max(1,1024>>level)*3 for level in range(11))
  pixels=asset[start+92:start+92+fields[3]]
  assert len(pixels)==fields[3]
  lakeProof[label]=dict(size=fields[1:3],levels=fields[6],filter=actual[0],bias=actual[2],pixels=hashlib.sha256(pixels).hexdigest(),asset=hashlib.sha256(asset).hexdigest())
 assert lakeProof['previous']['pixels']==lakeProof['current']['pixels']
 layouts={}
 for scene,title,anchors,v1,v2 in [
  ('BridgeStereoFusion','Stereo Debug',(.5,.5),(-.5,.12,470,300),(.445,-.365,470,300)),
  ('SampleScene','Backpack_Icon',(1,0),(-30,30,80,80),(-56,56,80,80)),
  ('SampleScene','2D_Card_UI',(.5,.5),(0,0,256,384),(0,0,256,256))]:
  idx=order.index('Assets/Scenes/'+scene+'.unity')
  key='assets/bin/Data/level'+str(idx)
  prev,now=before.read(key),z.read(key)
  def fields(rect):return struct.pack('<10f',*anchors,*anchors,*rect,.5,.5)
  assert prev.count(fields(v2))==1 and fields(v1) not in prev,title
  assert now.count(fields(v2))==1 and fields(v1) not in now,title
  assert title.encode() in now and title.encode() in prev
  objectId,rectId,actual=node(now,title)
  assert node(prev,title)[2]==fields(v2) and actual==fields(v2)
  layouts[title]=dict(gameObject=objectId,rectTransform=rectId,scene=scene,index=idx,before=v2,current=v2,offset=now.index(fields(v2)),levelSha256=hashlib.sha256(now).hexdigest())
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
assert prep['outcome']=='CODEGEN_DAG_READY_NOT_APK' and not prep['guardStop']
assert 'Player0ca1829b.dag' in (base/(base.name+'-r2')/'build.log').read_text(errors='replace')
pre=refresh=read(base/(base.name+'-r4')/'prewarm.log.resources.json')
assert refresh['dagSha256']=='f08409eb01dc8ea484000a9b7047642be836cc26be6e42b7d05674383eac482d'
assert refresh['exitCode']==0 and refresh['dependencyNodes']>0 and refresh['editorRpcNodes']==0 and not refresh['guardStop']
assert folder.name==base.name+'-r14'
stages={row['run']:row for row in proof['runs']}
for stage,filename in [(base/(base.name+'-r4'),'prewarm.log.resources.json'),(folder,'build.log.resources.json')]:
 assert read(stage/'source-input.json')['payloadFiles']==(final if stage==folder else staged)
 log=stage/filename
 stats=read(log)
 stages[stage.name]=dict(resourcesSha256=sha(log),outcome=stats['outcome'],freeGiB=stats.get('minimumSampledFreeMemoryGiB',stats.get('minimumSampledFreeRAMGiB')))
cpp=project/'Library/Bee/Android/Prj/IL2CPP/Il2CppBackup/il2cppOutput/MagicMR__4.cpp'
text=cpp.read_bytes()
methods={}
for name,keys in [('Draw',['Mathf_SmoothStep','0.00800000038f','0.0900000036f','0.920000017f','Color_Lerp']),('Step',['___motion','Mathf_MoveTowards'])]:
 start=text.rindex(('void PointFlowerMorph_'+name+'_m').encode())
 part=text[start:text.index(b'\n}',start)]
 assert all(k.encode() in part for k in keys)
 methods[name]=dict(markers=keys,bodySha256=hashlib.sha256(part).hexdigest())
assert methods['Draw']['bodySha256']=='5c359493599f5f8b8348fdb70dbd97345a948dc09b247c3e6319c57b72758299'
assert methods['Draw']['bodySha256']==read(prior/'acceptance.json')['methods']['Draw']['bodySha256']
assert inputs['Assets/Scripts/MagicMR/PointFlowerMorph.cs']==read(base.parent/'plant-touch-20261221'/'plant-r2-checks.json')['touchSource']
with zipfile.ZipFile(apk) as z,zipfile.ZipFile(old) as before:
 lib='lib/arm64-v8a/libil2cpp.so'
 native=hashlib.sha256(z.read(lib)).hexdigest()
 assert native!=hashlib.sha256(before.read(lib)).hexdigest()
 assert hashlib.sha256(before.read(lib)).hexdigest()==read(prior/'acceptance.json')['nativeSha256']
assert len(entries)==15 and [v['path'] for v in entries.values() if v['changed']]==[]
for index,name,keys in [
 (1,'ParkActor_PoseBronzeArc',['Mathf_SmoothStep','Transform_TransformPoint']),
 (1,'ParkActor_PoseStatueStar',['Mathf_SmoothStep','Transform_TransformPoint']),
 (1,'ParkActor_PoseNarrative',['___narrative']),
 (0,'NaturalJellyfish_Initialize',['ShaderVariantCollection_WarmUp']),
 (1,'ParkActor_PoseDreamStar',['___dreamPopOrigin','Transform_set_position','Mathf_SmoothStep','0.25999999f','0.155000001f','0.0140000004f']),
 (1,'ParkActor_PoseSeasonLeaf',['Mathf_InverseLerp','(0.400000006f), (1.5f)','ParkActor_IsSpringPetal','0.0949999988f','0.0780000016f']),
 (1,'ParkActor_PosePetHeart',['___rewardPlane','Quaternion_AngleAxis']),
 (1,'ParkActor_PoseBugFeedback',['Mathf_InverseLerp','Transform_set_localRotation']),
 (3,'ParkController_LoseObservation',['ParkController_ResetHandState','ParkActor_SetTracked','ParkController_ReleaseSurface','___confirmations']),
 (1,'ParkActor_Undo',['___rainStart','___particleStart','ParkActor_PoseCandy','ParkActor_Emit','GameObject_SetActive']),
 (1,'ParkActor_PoseCandy',['(1.32000005f), (1.32000005f)','0.063000001f','0.0320000015f','0.184f','1.22000003f','0.0309999995f','Transform_set_rotation']),
 (1,'ParkActor_PoseDanceBeat',['6.0f','Mathf_SmoothStep','Transform_set_rotation','0.0759999976f','0.0540000014f','0.287f','0.0970000029f','0.158000007f']),
 (4,'RoomMagicVisual_BeginPhotoScene',['RoomPhotoTransfer_Begin']),
 (4,'RoomMagicVisual_Step',['___opening','RoomPhotoTransfer_get_Reveal','Mathf_Max','RoomMagicVisual_SetWindow']),
 (5,'RoomPhotoTransfer_Draw',['0.349999994f','sqrtf','RoomWindowLandscape_LakePoint'])]:
 candidates=[p for p in cpp.parent.glob('MagicMR*.cpp') if ('void '+name+'_m').encode() in p.read_bytes()]
 paths=[p for p in candidates if re.search(rb'void '+name.encode()+rb'_m\w+\s*\([^;]*?\)\s*\{',p.read_bytes())]
 assert len(paths)==1,(name,paths)
 path=paths[0]
 text=path.read_bytes()
 assert sha(path)==sha(project/'Library/Bee/artifacts/Android/il2cppOutput/cpp'/path.name)
 start=text.rindex(('void '+name+'_m').encode())
 body=text[start:text.index(b'\n}',start)]
 assert all(k.encode() in body for k in keys),(name,keys,path)
 if name=='RoomMagicVisual_BeginPhotoScene':assert b'RoomMagicVisual_SetWindow' not in body
 if name=='RoomMagicVisual_Step':assert body.index(b'RoomPhotoTransfer_get_Reveal')<body.index(b'Mathf_Max')<body.index(b'RoomMagicVisual_SetWindow')
 methods[name]=dict(markers=keys,bodySha256=hashlib.sha256(body).hexdigest(),fileSha256=sha(path))
nativeTarget=P(refresh['target'])
with nativeTarget.open('rb') as stream:
 header=stream.read(65536)
 prefix=bytes.fromhex('040000001400000003000000474e5500')
 i=header.index(prefix)+len(prefix)
 expectedId=header[i:i+20].hex()
precompiled=read(base/'native.json')
assert precompiled['source']==src['gitHead'] and precompiled['preflight']==sha(base/'preflight.json')
assert sha(nativeTarget)==precompiled['sha256'] and expectedId==precompiled['arm64BuildId']
assert expectedId!=read(prior/'acceptance.json')['arm64BuildId']
note=bytes.fromhex('040000001400000003000000474e5500'+expectedId)
with nativeTarget.open('rb') as stream:assert note in stream.read(65536)
with zipfile.ZipFile(apk) as z,zipfile.ZipFile(old) as before:
 with z.open(lib) as stream:assert note in stream.read(65536)
 with before.open(lib) as stream:assert note not in stream.read(65536)
report=dict(arm64BuildId=expectedId,nativeSha256=native,cppSha256=sha(cpp),methods=methods,stages=stages,dag=refresh['dagSha256'],initialDag=pre['dagSha256'],prepMinGiB=prep['minimumSampledFreeMemoryGiB'],prewarmMinGiB=refresh['minimumSampledFreeRAMGiB'],sha256=digest,bytes=apk.stat().st_size,source=src['gitHead'],prior=previousDigest,scenes=order,libs=libs,metadata=markers,entries=entries,restored=len(baseline),temporaryChanges=len(delta),zipalign=True,resources={k:v for k,v in r.items() if k.startswith(('minimum','maximum'))},proof={p.name:sha(p) for p in [base/'candidate-input.json',folder/'build.log',*folder.glob('*.json')]})
finalDag=project/'Library/Bee/Player0ca1829b.dag'
assert sha(finalDag)=='973d2b6a4e7ae76a95fc4011a4b2dbc8fc57ef8e907e46376f69ca05601f32b8'
buildlog=(folder/'build.log').read_text(errors='replace')
assert buildlog.count('ANDROID_PREFLIGHT_REUSED: E8DFBF04B712')==2 and 'assembleRelease' in buildlog
assert '*** Tundra build success' in buildlog[:buildlog.rindex('assembleRelease')]
for path,marker in [('Assets/Editor/ResourceBoundedAndroidBuild.cs','ParkNaturalModelChecks.Run();ParkSharedInteractionChecks.Run();'),('Assets/Editor/AllScenesValidationBuild.cs','ProjectSceneAudit.Run();StereoIntegrationChecks.Run();F2GPoseChecks.Run();')]:
 raw=subprocess.check_output(['git','show',src['gitHead']+':'+path]).decode('utf-8-sig')
 assert raw.count(marker)==1 and raw.replace(marker,'Debug.Log("ANDROID_PREFLIGHT_REUSED: E8DFBF04B712");').encode()==(base/(P(path).name+'.stage')).read_bytes()
report.update(dag=sha(finalDag),preflightSha256=sha(base/'preflight.json'),unityBuildReport=True,offlineGradle=False,sourceAssets=len(receipt['sourceAssets']),requiredAssets=inspection['packed_required_sources'],exportedDataFiles=len(exported),signature=signature,crc=True,package=previous['package'])
assert 'ANDROID_PACKED_NATURAL_ASSETS_PASS: 40' in buildlog and 'ALL_SCENES_ANDROID_BUILD_PASS: 15' in buildlog
assert not any(msg in buildlog for msg in ['OutOfMemoryException','Script Compilation Error','Tundra build failed'])
db=base/(base.name+'-r8')
meta=read(db/'prewarm.log.resources.json')
assert meta['exitCode']==0 and not meta['guardStop'] and meta['editorRpcNodes']==0
assert sha(P(meta['target']))=='d09f78cef21edcc8cf9fcf3d973c355b525e5e35de1b08f1330cabc6af87870f'
assert read(db/'source-input.json')['payloadFiles']==staged
assert b'tree view active' in data and b'rainStart' in data
with zipfile.ZipFile(apk) as z,zipfile.ZipFile(old) as before:
 keys={x for x in z.namelist() if x.startswith('assets/bin/Data/')}
 priorKeys={x for x in before.namelist() if x.startswith('assets/bin/Data/')}
 assert keys=={p.relative_to(root).as_posix() for p in exported}
 def digestEntry(z,k):
  with z.open(k) as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
 assert len(keys-priorKeys)==len(priorKeys-keys)==2
 for archive,extra in [(z,keys-priorKeys),(before,priorKeys-keys)]:
  assert all(sum(label in archive.read(k) for k in extra)==1 for label in [b'PerformanceTestRunInfo',b'PerformanceTestRunSettings'])
 changes=sorted(k for k in keys&priorKeys if digestEntry(z,k)!=digestEntry(before,k))
 assert set(changes)=={'assets/bin/Data/'+n for n in ['boot.config','globalgamemanagers','unity_app_guid','Managed/Metadata/global-metadata.dat']}
 report.update(changedData=changes,newTestEntries=sorted(keys-priorKeys),oldTestEntries=sorted(priorKeys-keys),sourceReceiptAvailable=True)
room={'Assets/Resources/MagicMR/RoomPassthroughStyle.shader','Assets/Scripts/MagicMR/RoomMagicVisual.cs','Assets/Scripts/MagicMR/RoomPhotoTransfer.cs',
      'Assets/Scripts/MagicMR/NaturalJellyfish.cs','Assets/Resources/MagicMR/SwanLake.png',
      'Assets/Resources/MagicMR/SwanLakeWindow.shader','Assets/MagicMR/NaturalJellyfish.shader',
      'Assets/MagicMR/NaturalJellyfish/Jellyfish.mat','Assets/MagicMR/NaturalJellyfish/Jellyfish.mesh.asset'}
assert room<=set(inputs)
assert all(sha(P(k))==inputs[k] for k in room)

for file,name,keys in [
 ('MagicMR__1.cpp','ParkActor_PoseNarrative',['___narrativeCredit','ParkActor_FitNarrativeLabel','___narrativeScale']),
 ('MagicMR__4.cpp','RoomMagicVisual_PreviewLake',['2.20000005f','0.407000005f','Transform_set_localScale']),
 ('MagicMR__4.cpp','RoomMagicVisual_PlaceOnWall',['0.319999993f','0.5f','Transform_SetPositionAndRotation']),
 ('MagicMR__6.cpp','TabletopGestureRules_Interrupt',['___palmCount','___swiping','___fistArmed']),
 ('MagicMR__6.cpp','TabletopGestureRules_HorizontalEnough',['___x','___z','0.649999976f']),
 ('MagicMR__6.cpp','TabletopGestureRules_Fire',['___nextParkGesture','___nextParkSwipe','0.5f']),
 ('MagicMR__3.cpp','ParkController_ProcessHandSample',['___fist','___waitForPinchRelease','___pinch']),
 ('MagicMR__3.cpp','ParkController_ProcessMagicSample',['TabletopGestureRules_Interrupt','TabletopGestureRules_Step','ParkController_DispatchDimension']),
 ('MagicMR__1.cpp','ParkActor_EvaluateSeasonTreeFoliage',['2.54999995f','0.610000014f','Mathf_SmoothStep']),
 ('MagicMR__1.cpp','ParkActor_EmitForSeason',['___springGust','___autumnGust','Mathf_Repeat','___particleCount']),
 ('MagicMR__3.cpp','ParkController__ctor',['TabletopGestureRules__ctor','(bool)1, NULL)']),
 ('MagicMR__6.cpp','TabletopGestureRules_HorizontalStroke',['___palmHistory','___palmCount','TabletopGestureRules_HorizontalEnough','Vector3_Distance','___nextParkSwipe','0.850000024f']),
 ('MagicMR__4.cpp','RoomMagicVisual_OrientWash',['48.0f','Camera_get_main','Vector3_ProjectOnPlane','Quaternion_LookRotation','Transform_set_rotation']),
 ('MagicMR__4.cpp','RoomMagicVisual_SetStyle',['RoomMagicVisual_OrientWash','Material_SetFloat']),
 ('MagicMR__6.cpp','TabletopGestureRules_MeetsParkCircleBounds',['0.0250000004f','0.0900000036f','2.5999999f']),
 ('MagicMR__6.cpp','TabletopGestureRules_Step',['TabletopGestureRules_HorizontalStroke','TabletopGestureRules_Fire','0.0549999997f','0.5f','2.5f','TabletopGestureRules_MeetsParkCircleBounds']),
 ('Assembly-CSharp.cpp','ParkSharedInterface_Panel',['LayerMask_NameToLayer','GameObject_set_layer','Canvas_set_worldCamera'])]:
 path=cpp.parent/file
 assert sha(path)==sha(project/'Library/Bee/artifacts/Android/il2cppOutput/cpp'/file)
 text=path.read_bytes()
 hit,=re.finditer(rb'IL2CPP_EXTERN_C IL2CPP_METHOD_ATTR \S+ '+name.encode()+rb'_m\w+\s*\([^;]*?\)\s*\{',text)
 body=text[hit.start():text.index(b'\n}',hit.start())]
 assert all(k.encode() in body for k in keys),(name,keys,path)
 if name=='ParkController_ProcessHandSample':
  guard=body[body.index(b'.___fist;'):]
  assert guard.index(b'___waitForPinchRelease = (bool)1')<guard.index(b'.___pinch')<guard.index(b'___waitForPinchRelease = (bool)0')
 if name=='TabletopGestureRules_Interrupt':assert not any(key in body for key in [b'___nextParkGesture',b'___nextParkSwipe',b'___lastFistFireTime',b'___cooldownUntil'])
 if name=='ParkController__ctor':assert re.search(rb'TabletopGestureRules__ctor_m\w+\(\w+, \(bool\)1, NULL\)',body)
 methods[name]=dict(markers=keys,bodySha256=hashlib.sha256(body).hexdigest(),fileSha256=sha(path))
assert b'palmHistory\0' in data and b'MITI360 tree / research only' in data
assert all(sha(P(path))==inputs[path] for path in src['changes'])
report.update(roomSources={k:inputs[k] for k in sorted(room)})

assert 'Shader error' not in buildlog
for key,proof in precompiled['methods'].items():
 path=next(f for f in cpp.parent.glob('*.cpp') if f.name.startswith(('MagicMR','Assembly-CSharp')) and sha(f)==proof['file'])
 t=path.read_bytes()
 hit,=re.finditer(rb'IL2CPP_EXTERN_C IL2CPP_METHOD_ATTR \S+ '+key.encode()+rb'_m\w+\s*\([^;]*?\)\s*\{',t)
 definition=t[hit.start():t.index(b'\n}',hit.start())]
 assert hashlib.sha256(definition).hexdigest()==proof['body'],key
 assert sha(project/'Library/Bee/artifacts/Android/il2cppOutput/cpp'/path.name)==proof['file']
 if key in methods:assert methods[key]['fileSha256']==proof['file']
 else:methods[key]=dict(fileSha256=proof['file'],bodySha256=proof['body'],markers=proof['markers'])
assert {'RoomMagicVisual_SetWindow','ParkActor_StepBarkMark','ParkActor_StepTreeWind','ParkActor_PosePetHeart','NaturalStatueStretch_StretchPoseTime','ParkActor_PoseTreeSmile','ParkActor_StepSeasonTreeFace'}<=precompiled['methods'].keys()
report.update(animationInputs={k:inputs[k] for k in src['changes']},editorOnly=['Assets/Editor/HciSeasonTreeChecks.cs'])
assert methods['RoomPhotoTransfer_Draw']['bodySha256']==read(prior/'acceptance.json')['methods']['RoomPhotoTransfer_Draw']['bodySha256']
report.update(lakeTexture=lakeProof,layouts=layouts,exportedFiles=len(exported),nativeProof=sha(base/'native.json'))
report.update(typeDb=sha(P(meta['target'])),typeLog=sha(db/'prewarm.log.stdout.log'),typeResources=sha(db/'prewarm.log.resources.json'))
(base/'acceptance.json').write_text(json.dumps(report,indent=2)+'\n')
print(digest,report['resources'],[v['path'] for v in entries.values() if v['changed']])
