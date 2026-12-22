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
staged=read(base/(base.name+'-r4')/'source-input.json')['payloadFiles']
assert staged==inputRows
final=read(folder/'source-input.json')['payloadFiles']
assert len(final)==1860 and [f['path'] for f in final]==[f['path'] for f in staged]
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
assert src['changes']==['Assets/Scripts/Perception/ParkSharedInterface.cs', 'Assets/Scripts/Perception/ParkStereoReceiver.cs'] and not src['candidateOverride']
assert set(inspection['packed_required_sources'])<=set(receipt['sourceAssets'])
cs=set(re.findall('"([^"]+)"',P('Assets/Editor/ResourceBoundedAndroidBuild.cs').read_text(encoding="utf8").split('var required=new[]{')[1].split('};')[0]))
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
prior=base.parent/'android-buttons-0b89c666'
previousDigest=read(prior/'acceptance.json')['sha256']
old=prior/(prior.name+'-r19')/'AllScenesValidation.apk'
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
 from PIL import Image,ImageChops,ImageStat
 original=Image.open('Assets/Resources/MagicMR/SwanLake.png').convert('RGB')
 expectedImage=original.resize((683,1024),Image.Resampling.LANCZOS).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 packedImage=Image.frombytes('RGB',(683,1024),pixels[:683*1024*3])
 error=ImageStat.Stat(ImageChops.difference(expectedImage,packedImage)).mean
 assert max(error)<6,error
 lakeProof['current']['meanAbsoluteChannelError']=error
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
assert src['priorBuildSource']=='0b89c666c5077f4164a4cc539769b630040c8997'
subprocess.run([sys.executable,str(prior/'verify_inputs.py'),src['priorBuildSource']],check=True,stdout=subprocess.DEVNULL)
assert subprocess.check_output(['git','diff','--name-only',src['priorBuildSource'],src['gitHead'],'--','Assets','ProjectSettings','Packages']).decode().splitlines()==src['changes']
assert sha(prior/'candidate-input.json')==src['priorInputSha256']
priorRows=read(prior/'candidate-input.json')['payloadFiles']
assert [r['path'] for r in inputRows if r not in priorRows]==src['changes']
assert {x.relative_to(project).as_posix() for a in ['Assets','Packages','ProjectSettings'] for x in (project/a).rglob('*') if x.is_file()}==set(baseline)

prev=read(prior/'acceptance.json')
assert sha(prior/'acceptance.json')=='9d7d019d2e268421baed209c5149e5b81060ebf69fd202e0b9b75dd109928622'
assert folder.name==base.name+'-r19'
assert len(entries)==15 and not any(v['changed'] for v in entries.values())


buildlog=(folder/'build.log').read_text(errors='replace')
assert buildlog.count('ANDROID_PREFLIGHT_REUSED: 1DA7851A6659')==2 and 'assembleRelease' in buildlog
assert '*** Tundra build success' in buildlog[:buildlog.rindex('assembleRelease')]
for path,marker in [('Assets/Editor/ResourceBoundedAndroidBuild.cs','ParkNaturalModelChecks.Run();ParkSharedInteractionChecks.Run();'),('Assets/Editor/AllScenesValidationBuild.cs','ProjectSceneAudit.Run();StereoIntegrationChecks.Run();F2GPoseChecks.Run();')]:
 raw=subprocess.check_output(['git','show',src['gitHead']+':'+path]).decode('utf-8-sig')
 assert raw.count(marker)==1 and raw.replace(marker,'Debug.Log("ANDROID_PREFLIGHT_REUSED: 1DA7851A6659");').encode()==(base/(P(path).name+'.stage')).read_bytes()
db=base/(base.name+'-r9')
meta=read(db/'prewarm.log.resources.json')
assert meta['exitCode']==0 and not meta['guardStop'] and meta['editorRpcNodes']==0
assert sha(P(meta['target']))=='86700e36d0b65278f78364e63b7fada81feb05365d863e919f8896acdb6f96d0'
assert read(db/'source-input.json')['payloadFiles']==staged

assert 'Shader error' not in buildlog
assert 'ANDROID_PACKED_NATURAL_ASSETS_PASS: 40' in buildlog and 'ALL_SCENES_ANDROID_BUILD_PASS: 15' in buildlog
assert not any(msg in buildlog for msg in ['OutOfMemoryException','Script Compilation Error','Tundra build failed'])
from variants import inspect
checks={}
with zipfile.ZipFile(apk) as z,zipfile.ZipFile(old) as before:
 name='MagicMR/SwanLakeWindow'
 guid,=[g for g,e in entries.items() if e['path'].endswith('/SwanLakeWindow.shader')]
 key='assets/bin/Data/'+guid
 current,previousCode=[inspect(archive.read(key),name) for archive in (z,before)]
 assert current==previousCode==prev['variants'][name]
 checks[name]=current
 name='MagicMR/NaturalJellyfish'
 guid,=[g for g,e in entries.items() if e['path']=='Assets/MagicMR/NaturalJellyfish.shader']
 key='assets/bin/Data/'+guid
 current,previousCode=[inspect(archive.read(key),name) for archive in (z,before)]
 for mode in ['mono','multiview']:
  assert current[mode]['newCode'] and current[mode]==previousCode[mode]==prev['variants'][name][mode]

 checks[name]=current
 from variants import leaf
 guid,=[g for g,e in entries.items() if e['path']=='Assets/MagicMR/NaturalTreeLeaves.shader']
 key='assets/bin/Data/'+guid
 oldLeaves,newLeaves=[leaf(archive.read(key)) for archive in (before,z)]
 import runpy
 verifier=runpy.run_path(str(base.parent/'tree-natural-25b607c5/shader.py'))
 verifier['validate'](newLeaves,verifier['tools']['unpack_shader'](z.read(key)))
 for row in newLeaves.values():row['springNightFillVerified']=row['forward']
 assert sum(r['springNightFillVerified'] for r in newLeaves.values())==4
 checks['MagicMR/NaturalTreeLeaves']=newLeaves
 lib='lib/arm64-v8a/libil2cpp.so'
 raw=z.read(lib)
 native=hashlib.sha256(raw).hexdigest()
 assert native!=prev['nativeSha256'] and hashlib.sha256(before.read(lib)).hexdigest()==prev['nativeSha256']
 assert raw==(root/'jniLibs/arm64-v8a/libil2cpp.so').read_bytes()
 sig=bytes.fromhex('040000001400000003000000474e5500')
 offset=raw.index(sig,0,65536)+len(sig)
 build=raw[offset:offset+20].hex()
 pre=base/(base.name+'-r18')
 meta=read(pre/'prewarm.log.resources.json')
 assert meta['exitCode']==0 and not meta['guardStop'] and not meta['editorRpcNodes']
 assert meta['dagSha256']=='14539ea09acfd42604add9e355d2c05bb0b1f3cabdb18518e3737cc6612b7607' and sha(P(meta['target']))=='e57cb37d31fa2f959a9c6637522a7983994f5365d66e1807f2b44c40aa98d066'
 import struct,io
 def machine_code(f):
  h=f.read(65536)
  assert h[:6]==bytes.fromhex('7f454c460201') and h[18:20]==bytes.fromhex('b700') and sig+bytes.fromhex(build) in h
  pos=struct.unpack_from('<Q',h,40)[0]
  stride,count,strings=struct.unpack_from('<HHH',h,58)
  def section(i):
   f.seek(pos+i*stride)
   return struct.unpack('<IIQQQQIIQQ',f.read(64))
  table=section(strings)
  f.seek(table[4])
  names=f.read(table[5])
  sec,=[r for r in map(section,range(count)) if names[r[0]:].split(bytes(1),1)[0]==b'.text']
  assert sec[5]>0 and sec[2]&4
  f.seek(sec[4])
  return hashlib.sha256(f.read(sec[5])).hexdigest()
 with P(meta['target']).open('rb') as unstripped:
  code=machine_code(unstripped)
 assert code==machine_code(io.BytesIO(raw))
 assert read(pre/'source-input.json')['payloadFiles']==staged
 assert build!=prev['arm64BuildId']
 proofNative=dict(source=src['gitHead'],candidateOverride=src['candidateOverride'],arm64BuildId=build,sha256=native,textSHA256=code,unstripped=sha(P(meta['target'])),methods={})
 from native_check import inspect_methods
 inspect_methods(project,proofNative)
 proofNative['discoveryChecks']={}
 for file,method,tokens in [
  ('Assembly-CSharp__1','ParkStereoReceiver_Receive',['ParkStereoReceiver_ReleaseExpiredDiscoverySelection','DiscoverySelection_ConfirmSelectedDepth','DiscoverySelection_IsOtherSource','___locatedIds','ParkController_EndPlantFrame']),
  ('Assembly-CSharp__1','ParkStereoReceiver_ReleaseExpiredDiscoverySelection',['___recognitionLock','___simulation','ParkController_ResetScene','___discoveryMode','DiscoverySelection_get_LockedId']),
  ('Assembly-CSharp__1','ParkStereoReceiver_Update',['ParkStereoReceiver_ReleaseExpiredDiscoverySelection']),
  ('Assembly-CSharp','DiscoverySelection_ConfirmSelectedDepth',['___lockedSource','___frame_id','___weights','___instance_id','___lastSeen','___lastFrame']),
  ('Assembly-CSharp','DiscoveryButtonSlots_Refresh',['___lastVisible','___ids','___Visible','0.699999988f']),
  ('Assembly-CSharp','ParkSharedInterface_RefreshCandidates',['DiscoveryButtonSlots_Refresh','GameObject_SetActive','___Visible']),
  ('Assembly-CSharp','ParkSharedInterface_OnDisable',['DiscoveryButtonSlots_Reset']),
  ('Assembly-CSharp','ParkSharedInterface_Update',['___recognitionLock','ParkController_get_TrackedTargetCount','DiscoverySelection_get_LockedValidation']),
  ('MagicMR__3','ParkController_EndPlantFrame',['___virtualTarget','___tracked','___confirmations'])]:
  cpp=(project/'Library/Bee/artifacts/Android/il2cppOutput/cpp'/(file+'.cpp')).read_bytes()
  hit,=re.finditer(rb'IL2CPP_EXTERN_C IL2CPP_METHOD_ATTR void '+method.encode()+rb'_m\w+\s*\([^;]*?\)\s*\{',cpp)
  body=cpp[hit.start():cpp.index(b'\n}',hit.start())]
  assert all(t.encode() in body for t in tokens)
  proofNative['discoveryChecks'][method]=dict(body=hashlib.sha256(body).hexdigest(),tokens=tokens)
 reference=prior/'native.json'
 assert sha(reference)==prev['nativeProof']
 oldMethods={k.replace('EffectsU3Ed__181','EffectsU3Ed__182'):v for k,v in read(reference)['methods'].items()}
 assert proofNative['methods']['ParkActor_EvaluateSeasonTreeFoliage']['body']==read(reference)['season']['body']
 proofNative['recordOutcome']=proofNative['methods'].pop('ParkController_RecordHandOutcome')
 assert len(proofNative['frameChecks'])==5
 proofNative['season']=proofNative['methods'].pop('ParkActor_EvaluateSeasonTreeFoliage')



 assert len(oldMethods)==84 and len(proofNative['methods'])==84
 currentMethods=proofNative['methods']
 assert oldMethods.keys()==currentMethods.keys()
 changedMethods=[k for k,v in oldMethods.items() if k in currentMethods and currentMethods[k]['body']!=v['body']]
 assert changedMethods==['ParkSharedInterface_Update','ParkStereoReceiver_Receive'],changedMethods
 unit=project/'Library/Bee/artifacts/Android/il2cppOutput/cpp/MagicMR.cpp'
 bronze=unit.read_bytes()
 match,=re.finditer(rb'IL2CPP_EXTERN_C IL2CPP_METHOD_ATTR void FullBodyBronzeBeast_BuildGeometry_m\w+\s*\([^;]*?\)\s*\{',bronze)
 fn=bronze[match.start():bronze.index(b'\n}',match.start())]
 colors=[b'(0.600000024f), (0.370000005f), (0.170000002f)',b'(0.100000001f), (0.579999983f), (0.479999989f)',b'(0.939999998f), (0.699999988f), (0.319999993f)',b'(0.0160000008f), (0.023f), (0.0209999997f)']
 assert all(fn.count(c)==1 for c in colors) and fn.count(b'= (0.579999983f);')==1
 proofNative['bronze']=dict(unit=sha(unit),body=hashlib.sha256(fn).hexdigest(),colors=[c.decode() for c in colors],metallic=0.58)
 assert proofNative['virtualDreamGap']
 t=(project/'Library/Bee/artifacts/Android/il2cppOutput/cpp/MagicMR__1.cpp').read_bytes()
 hit,=re.finditer(rb'IL2CPP_EXTERN_C IL2CPP_METHOD_ATTR void ParkActor_SetVirtualPreviewSize_m\w+\s*\([^;]*?\)\s*\{',t)
 body=t[hit.start():t.index(b'\n}',hit.start())]
 assert body.index(b'___virtualTarget') < body.index(b'___scenario') < body.index(b'___petPreviewExtent') < body.index(b'Transform_set_localScale')
 proofNative['virtualSizeSetter']=hashlib.sha256(body).hexdigest()
 proofNative['changedMethods']=changedMethods
 proofNative.update(priorMethods=sha(reference),prewarm=sha(pre/'prewarm.log.resources.json'),database=sha(db/'prewarm.log.resources.json'))
 (base/'native.json').write_bytes(json.dumps(proofNative,indent=2).encode())





 assert len(exported)==474 and len(receipt['sourceAssets'])>=42
 assert set(libs)==set(prev['libs'])
 burst='lib/arm64-v8a/lib_burst_generated.so'
 assert {k for k in libs if z.read(k)!=before.read(k)}=={lib}
 stage=gradle/'launcher/build/intermediates/stripped_native_libs/release/stripReleaseDebugSymbols/out'/burst
 assert stage.read_bytes()==z.read(burst)
 import tempfile
 def abi(archive,digest):
  payload=archive.read(burst)
  assert hashlib.sha256(payload).hexdigest()==digest
  with tempfile.TemporaryDirectory() as temp:
   f=P(temp)/'burst.so'
   f.write_bytes(payload)
   lines=subprocess.check_output(['D:/Unity/Hub/Editor/6000.0.26f1/Editor/Data/PlaybackEngines/AndroidPlayer/NDK/toolchains/llvm/prebuilt/windows-x86_64/bin/llvm-readelf.exe','--wide','--dyn-syms','--dynamic','-h',str(f)]).decode().splitlines()
  assert any('Machine:' in l and 'AArch64' in l for l in lines)
  symbols=sorted((v[3:6],v[6]=='UND',v[7:]) for l in lines if (v:=l.split()) and v[0][:-1].isdigit() and v[0].endswith(':') and len(v)>=8)
  deps=sorted(l.split('[')[-1].rstrip(']') for l in lines if 'NEEDED' in l)
  assert len(symbols)==642 and len({v[2][0] for v in symbols})==607 and deps==['libc.so','libdl.so','libm.so']
  return symbols,deps
 oldburst=prev['burst']['after']
 newburst='1bcc333250372c039820c9003219a22ad60db420580d0572f85a76beaffcdd9d'
 assert abi(z,newburst)==abi(before,oldburst)
 for marker in ('ParkController','waitForPinchRelease','SetHighlighted'):
  token=marker.encode()+b'\0'
  assert token in data and token in before.read('assets/bin/Data/Managed/Metadata/global-metadata.dat')
 report=dict(burst=dict(before=oldburst,after=newburst,symbolRows=642,distinctNames=607,gradleMatch=True),source=src['gitHead'],candidateOverride=src['candidateOverride'],prior=previousDigest,sha256=digest,bytes=apk.stat().st_size,package=previous['package'],scenes=order,libs=libs,arm64BuildId=build,nativeSha256=native,entries=entries,layouts=layouts,variants=checks,lakeTexture=lakeProof,exportedFiles=len(exported),signature=signature,zipalign=True,crc=True,restored=len(baseline),preflight=sha(base/'preflight.json'),resources={k:v for k,v in r.items() if k.startswith(('minimum','maximum'))},proof={p.name:sha(p) for p in [base/'candidate-input.json',folder/'build.log',*folder.glob('*.json')]})
 keys={x for x in z.namelist() if x.startswith('assets/bin/Data/')}
 priorKeys={x for x in before.namelist() if x.startswith('assets/bin/Data/')}
 assert keys=={p.relative_to(root).as_posix() for p in exported}
 def digestEntry(z,k):
  with z.open(k) as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
 assert len(keys-priorKeys)==len(priorKeys-keys)==2
 for archive,extra in [(z,keys-priorKeys),(before,priorKeys-keys)]:
  assert all(sum(label in archive.read(k) for k in extra)==1 for label in [b'PerformanceTestRunInfo',b'PerformanceTestRunSettings'])
 for token in (b'PrepareLake',b'ProtectLakeView',b'LayoutRoomPanels',b'PrepareRoomView',b'StepWillowEffects',b'RestingTreeCoin'):
  assert token+b'\0' in data and token+b'\0' in before.read('assets/bin/Data/Managed/Metadata/global-metadata.dat')
 for token in (b'RoomSpellPreview',b'SamplePreview'):
  assert token+b'\0' not in data
 assert {'ParkActor_BuildNaturalTree','ParkActor_StepWillowEffects','ParkActor_RestingTreeCoin','RoomMagicVisual_PrepareLake','ParkActor_ProtectLakeView','ParkSharedInterface_PrepareRoomView','ParkSharedInterface_LayoutRoomPanels'}<=set(proofNative['methods'])
 for k in src['changes']:assert sha(P(k))==inputs[k]
 changes=sorted(k for k in keys&priorKeys if digestEntry(z,k)!=digestEntry(before,k))
 assert set(changes)=={'assets/bin/Data/'+n for n in ['boot.config','globalgamemanagers','unity_app_guid','Managed/Metadata/global-metadata.dat']+[g for g,v in entries.items() if v['changed']]},changes
 priorData=before.read('assets/bin/Data/Managed/Metadata/global-metadata.dat')
 hint=next(l for l in P('Assets/Scripts/MagicMR/ParkController.cs').read_text(encoding="utf8").splitlines() if 'A Style: pinch' in l).split('"')[1].replace('\\n','\n').encode()
 assert hint in data and hint in priorData and b'B Lake: close an 8-12 cm' not in data
 key='assets/bin/Data/sharedassets7.assets'
 current,previousStatue=z.read(key),before.read(key)
 story=P('Assets/MagicMR/Park/ParkStatue.prefab').read_text(encoding="utf8").split("  story: '")[1].split("'\n")[0].replace('\n\n    ','\n').encode()
 assert story in current and story in previousStatue and current.count(story)==1
 assert b'The Met: 32.11.1 / 1972.118.82 | Our statue is fictional.' in current
 assert current==previousStatue and data!=priorData
 def literals(buf):
  offset,size,start,length=struct.unpack_from('<4I',buf,8)
  assert size%8==0 and start+length<=len(buf)
  return {buf[start+i:start+i+n] for n,i in struct.iter_unpack('<II',buf[offset:offset+size])}
 added=literals(data)-literals(priorData)
 removed=literals(priorData)-literals(data)
 assert added=={b'\nCandidates: '} and removed=={b'\nTargets: '},(added,removed)
 assert b'AMBIGUOUS_INSTANCE_ID' in priorData and b'AMBIGUOUS_INSTANCE_ID' in data and b'AMBIGUOUS_TREE_ID' in data
 assert current.count(b"Original fantasy; this monument's history is not identified")==5
 newPair=struct.pack("<I",len(story))+story+bytes(-len(story)%4)
 credit=b"The Met: 32.11.1 / 1972.118.82 | Our statue is fictional."
 newPair+=struct.pack("<I",len(credit))+credit+bytes(-len(credit)%4)
 offset=current.index(newPair)
 assert current[offset+len(newPair):][:12]==bytes(12)
 assert not any('StatueStory' in k for k in inputs)
 report.update(scrollSha256=hashlib.sha256(current).hexdigest(),roomHint=hint.decode(),scroll=story.decode())
 for token in (b'PlacePreviewCastPoint',b'get_CloudCenter'):
  assert token+bytes(1) in data and token+bytes(1) in priorData
 assert b'PlaceRoomPreviewCastPoint'+bytes(1) not in data and b'PlaceRoomPreviewCastPoint'+bytes(1) not in priorData


 assert b'rewardDrift\x00' in data and b'rewardSpreadScale\x00' in data
 for field in [b'selection_source',b'latest_source',b'expectedCaptureNs',b'selectionSource',b'latestSource',b'ObserveFrame']:
  assert field+bytes(1) in data and field+bytes(1) in priorData,field
 assert b'petPreviewExtent\0' in data and b'petPreviewExtent\0' in priorData and hashlib.sha256(priorData).hexdigest()==prev['positionFilterMetadata']
 for token in (b'threadScratch',b'rightSums',b'InsufficientMatches'):
  assert token+b'\0' in data and token+b'\0' in priorData,token
 for token in (b'preparedPlant',b'PreparePlant'):
  assert token+b'\0' in data and token+b'\0' in priorData,token
 assert b'get_TrackedTargetCount\0' in data and b'get_TrackedTargetCount\0' in priorData
 assert b'\nTracked: ' in data and b'\nCandidates: ' in data
 assert {'ParkController_Point','ParkController_get_TrackedTargetCount','ParkSharedInterface_Update','PetStereoHeadClient_InRange','PetStereoHeadClient_Poll'}<=set(proofNative['methods'])
 assert b'pendingTreePoints\0' in data and b'pendingTreePoints\0' in priorData
 assert b'frameTreeIds\0' not in priorData and b'frameTreeIds\0' not in data
 assert b'locatedIds\0' in data and b'locatedIds\0' in priorData
 for field in (b'EndPlantFrame',b'lockedSource',b'IsOtherSource',b'get_LockedValidation'):
  assert field+b'\0' in data and field+b'\0' in priorData,field
 assert b'ConfirmSelectedDepth\0' in data and b'ConfirmSelectedDepth\0' in priorData
 for token in [b'DiscoveryButtonSlots',b'candidateSlots',b'lastVisible']:
  assert token+b'\0' in data and token+b'\0' in priorData,token
 assert b'ReleaseExpiredDiscoverySelection\0' in data and b'ReleaseExpiredDiscoverySelection\0' not in priorData
 for field in (b'ambiguousTreeIds',b'willowTrails',b'willowTrailRenderer',b'EndTreeFrame',b'BuildWillowTrails'):
  assert field+b'\0' in data and field+b'\0' in priorData,field
 assert b'willowWisps\0' not in data and b'willowWisps\0' not in priorData
 assert {'ParkActor_StepBarkMark','ParkActor_BuildWillowTrails','ParkActor_OnDestroy','ParkController_EndTreeFrame'}<=set(proofNative['methods'])
 assert {'ParkController_ProcessHandSample','ParkController_ObserveFrame','ParkController_Clear','ParkController_LoseObservation'}<=set(proofNative['methods'])
 report['positionFilterMetadata']=hashlib.sha256(data).hexdigest()
 assert b'expectedTimestampMs\0' in data and b'expectedTimestampMs\0' in before.read('assets/bin/Data/Managed/Metadata/global-metadata.dat')
 assert b'EditorReplayHead\0' not in data and b'EditorExposureNs\0' not in data
 assert {'RoomPhotoTransfer_Draw','ParkStereoReceiver_AcceptPair','ParkStereoReceiver_Receive'}<=set(proofNative['methods'])
 report.update(nativeProof=sha(base/'native.json'),changedData=changes,newTestEntries=sorted(keys-priorKeys),oldTestEntries=sorted(priorKeys-keys),sourceReceiptAvailable=True)
room={'Assets/Resources/MagicMR/RoomPassthroughStyle.shader','Assets/Scripts/MagicMR/RoomMagicVisual.cs','Assets/Scripts/MagicMR/RoomPhotoTransfer.cs',
      'Assets/Scripts/MagicMR/NaturalJellyfish.cs','Assets/Resources/MagicMR/SwanLake.png',
      'Assets/Resources/MagicMR/SwanLakeWindow.shader','Assets/MagicMR/NaturalJellyfish.shader',
      'Assets/MagicMR/NaturalJellyfish/Jellyfish.mat','Assets/MagicMR/NaturalJellyfish/Jellyfish.mesh.asset'}
assert room<=set(inputs)
assert all(sha(P(k))==inputs[k] for k in room)
(base/'acceptance.json').write_text(json.dumps(report,indent=2)+'\n')
print(digest,report['resources'],checks.keys())
