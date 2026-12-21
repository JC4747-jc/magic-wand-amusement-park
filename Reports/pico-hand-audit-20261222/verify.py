"""Offline verification on the Android build host. Run at repo root with Python 3.11."""
from pathlib import Path as P
import hashlib, json, re, subprocess, zipfile, datetime
if not __debug__: raise RuntimeError('Assertions required')
root=P(__file__).resolve().parent
a=root.parent/'android-stereo-20261222'
project=P('D:/MagicMRSourceCandidate/20261120')
sdk=project/'.local-packages/pico-sdk'
folder=sdk/'Assets/Resources/Controller/ControllerWithHand'
read=lambda f:json.loads(f.read_bytes())
def sha(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
cpp=project/'Library/Bee/artifacts/Android/il2cppOutput/cpp'
apk=a/(a.name+'-r17')/'AllScenesValidation.apk'
aapt=P('D:/Unity/Hub/Editor/6000.0.26f1/Editor/Data/PlaybackEngines/AndroidPlayer/SDK/build-tools/34.0.0/aapt.exe')
manifest=subprocess.check_output([str(aapt),'dump','xmltree',str(apk),'AndroidManifest.xml']).decode()
nm=aapt.parents[3]/'NDK/toolchains/llvm/prebuilt/windows-x86_64/bin/llvm-nm.exe'
lib=P(read(a/(a.name+'-r16')/'prewarm.log.resources.json')['target'])

acc=read(a/'acceptance.json')
native=read(a/'native.json')
assert sha(a/'acceptance.json')=='d74af131d9deada0e9ef25f2ef1a1b4d702ebe0e9651e3a875fbe51b2edb9514'
assert sha(a/'native.json')==acc['nativeProof'] and sha(lib)==native['unstripped'] and sha(apk)==acc['sha256']
with zipfile.ZipFile(apk) as z,z.open('lib/arm64-v8a/libil2cpp.so') as so:
 assert hashlib.file_digest(so,'sha256').hexdigest()==native['sha256']
assert 'com.picovr.permission.HAND_TRACKING' in manifest
assert re.search(r'"handtracking" \(Raw: "handtracking"\)\s+A: android:value\(\w+\)=\(type 0x10\)0x1\b',manifest)
inputs={x['path']:x['sha256'] for x in read(a/'candidate-input.json')['payloadFiles']}
def frozen(name):
 f=P(name)
 assert sha(f)==inputs[name],name
 return f.read_text(encoding='utf-8-sig')
conf=frozen('Assets/Resources/PXR_ProjectSetting.asset')
assert '  handTracking: 1\n' in conf and '  handTrackingSupportType: 0\n' in conf
guid=lambda txt:re.search(r'^guid: (\w+)',txt,re.M)[1]
loader=guid(frozen('Assets/XR/Loaders/PXR_Loader.asset.meta'))
blocks=frozen('Assets/XR/XRGeneralSettingsPerBuildTarget.asset').split('--- !u!114 &')
providers,=[x for x in blocks if 'm_Name: Android Providers' in x]
settings,=[x for x in blocks if 'm_Name: Android Settings' in x]
assert loader in providers and providers.splitlines()[0] in settings and 'm_InitManagerOnStart: 1' in settings
missing='510be29229b88df4f9dd7b7a4a59ee39'
ctrl=sdk/'Runtime/Scripts/Controller'
anim=guid((ctrl/'PXR_ControllerWithHandAnimator.cs.meta').read_text())
power=guid((ctrl/'PXR_ControllerPower.cs.meta').read_text())
log=apk.parent/'build.log'
warnings=[l for l in log.read_text(errors='ignore').splitlines() if 'missing or no valid script' in l]
assert len(set(warnings))==2
assets=[sdk/'package.json',ctrl/'PXR_ControllerWithHandAnimator.cs.meta',ctrl/'PXR_ControllerPower.cs.meta']
removed={}
for side in ('left','right'):
 f=folder/(side+'Hand.prefab')
 meta=P(str(f)+'.meta')
 variant=folder.parent/('PICO 4U '+side[0].upper()+' WithHand.prefab')
 assets.extend([f,meta,variant])
 assert any('/ControllerWithHand/'+f.name in l for l in warnings)
 refs={re.search(r'm_Script: .*guid: (\w+)',b)[1]:b.splitlines()[0] for b in f.read_text().split('--- !u!114 &')[1:]}
 assert set(refs)=={missing,power}
 raw=variant.read_text()
 assert 'fileID: '+refs[missing]+', guid: '+guid(meta.read_text()) in raw.split('m_RemovedComponents:')[1].split('m_SourcePrefab:')[0]
 assert 'm_Script: {fileID: 11500000, guid: '+anim in raw
 removed[side]=refs[missing]
for place in [sdk,project/'Library/PackageCache',project/'Assets',P('Assets')]:
 assert place.is_dir()
 scan=subprocess.run(['rg','--no-ignore','-l','-g','*.meta',missing,str(place)],capture_output=True)
 assert scan.returncode==1,(place,scan.stdout[:150],scan.stderr[:150])
ui=frozen("Assets/Scripts/Perception/ParkSharedInterface.cs")
reader=frozen("Assets/Scripts/MagicMR/ParkHandTracking.cs")
assert "PreviewPanel(ParkHandTracking.Status" in ui and 'system.rightHand.isTracked' in reader
with zipfile.ZipFile(apk) as z:
 metadata=z.read('assets/bin/Data/Managed/Metadata/global-metadata.dat')
 strings=['PXR_HandSubSystem Start','PXRLog Failed to load XRHandSubsystem.','PICO Hands','Hands: tracking unavailable','R: UI | Move off menu to cast']
 assert all(s.encode() in metadata for s in strings)
checks={
 'PXR_HandSubSystem_OnStart':['Debug_Log','SubsystemUpdater_Start'],
 'PXR_Loader_Initialize':['XRLoaderHelper_CreateSubsystem_TisXRHandSubsystemDescriptor'],
 'PXR_Loader_Start':['XRLoaderHelper_StartSubsystem_TisXRHandSubsystem'],
 'PXR_HandSubSystem_RegisterDescriptor':['XRHandSubsystemDescriptor_Register'],
 'PXRHandSubsystemProvider_TryUpdateHands':['PXR_HandTracking_GetJointLocations','PXRHandSubsystemProvider_CreateXRHandJoint','PXR_HandTracking_GetJointLocations','PXRHandSubsystemProvider_CreateXRHandJoint'],
 'ParkHandTracking_get_Current':['SubsystemManager_GetSubsystems_TisXRHandSubsystem','SubsystemWithProvider_get_running'],
 'ParkController_Update':['ParkHandTracking_get_Current','___updatedHands','ParkController_OnUpdatedHands'],
 'ParkController_OnUpdatedHands':['XRHandSubsystem_get_rightHand','TabletopHandSample_TryRead','ParkController_ProcessHandSample']}
symbols={}
with subprocess.Popen([str(nm),'--defined-only',str(lib)],stdout=subprocess.PIPE) as proc:
 for line in proc.stdout:
  fields=line.split()
  if len(fields)==3 and fields[1] in (b't',b'T') and fields[2].split(b'_m')[0].decode(errors='ignore') in checks:
   symbols[fields[2]]=fields[0].decode()
 assert not proc.wait()
result={}
for name,markers in checks.items():
 file=cpp/('Unity.XR.PICO__3.cpp' if name.startswith('PXR') else 'MagicMR__3.cpp')
 t=file.read_bytes()
 hit,=re.finditer(rb'IL2CPP_EXTERN_C IL2CPP_METHOD_ATTR \S+ ('+name.encode()+rb'_m\w+)\s*\([^;]*?\)\s*\{',t)
 body=t[hit.start():t.index(b'\n}',hit.start())]
 lines=b'\n'.join(x for x in body.splitlines() if b'initialize_runtime_metadata' not in x)
 pos=0
 for m in markers:
  assert m.encode() in lines[pos:],(name,m)
  pos=lines.index(m.encode(),pos)+len(m)
 result[name]=dict(offset=symbols[hit[1]],symbol=hit[1].decode(),markers=markers,body=hashlib.sha256(body).hexdigest())
report=dict(source=acc['source'],apk=acc['sha256'],nativeProof=acc['nativeProof'],sdk=read(sdk/'package.json')['version'],sdkInputs={p.relative_to(sdk).as_posix():sha(p) for p in assets},buildLog=sha(log),warnings=sorted(set(warnings)),missing=missing,removed=removed,animator=anim,loader=loader,permission=True,handtracking=1,methods=result,metadataStrings=strings,scope='Static inspection on build host only. No device, camera, XR startup or gestures verified.')
(root/'evidence.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
print('PASS',len(result),sha(root/'evidence.json'))
