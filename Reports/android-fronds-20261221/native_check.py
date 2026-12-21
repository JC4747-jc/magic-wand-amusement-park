from pathlib import Path as P
import json,hashlib,re,subprocess,sys
d=P(__file__).parent
read=lambda p:json.loads(p.read_bytes())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
m=read(d/'candidate-input.json')
subprocess.run([sys.executable,d/'verify_inputs.py',m['gitHead']],check=True,stdout=subprocess.PIPE)
subprocess.run([sys.executable,d/'check_preflight.py'],check=True)
r=d/(d.name+'-r5')
meta=read(r/'prewarm.log.resources.json')
assert meta['exitCode']==0 and not meta['guardStop'] and meta['editorRpcNodes']==0
assert meta['dagSha256']==sha(P(meta['dag']))=='d9d89b2d4aa98c07fb89ec37ccef22b8e9933a4d404555773954c62b16b5bb9a'
assert read(r/'source-input.json')['payloadFiles']==m['payloadFiles']
lib=P(meta['target'])
assert sha(lib)=='1a9e55750f5d19ae27983773a33ae67c8e60ea9a20b515226404ed0c6e48c059'
with lib.open('rb') as f:h=f.read(65536)
assert h[:5]==b'\x7fELF\x02' and h[18:20]==b'\xb7\x00'
i=h.index(bytes.fromhex('040000001400000003000000474e5500'))+16
bid=h[i:i+20].hex()
old=read(d.parent/'android-aurora-20261221/acceptance.json')
assert bid!=old['arm64BuildId']
a=dict(source=m['gitHead'],sha256=sha(lib),arm64BuildId=bid,dag=meta['dagSha256'],sampleMinGiB=meta['minimumSampledFreeRAMGiB'],preflight=sha(d/'preflight.json'),receipt=sha(r/'prewarm.log.resources.json'),methods={},scope='Native ARM64 only, no APK or device approval')
for file,name,markers in [
 ('MagicMR__1.cpp','ParkActor_RestingTreeCoin',['0.0280000009f','0.0160000008f','0.0260000005f','-0.0140000004f']),
 ('MagicMR__1.cpp','ParkActor_StepWillowEffects',['0.569999993f','0.939999998f','ParkActor_RestingTreeCoin','0.101000004f','0.0710000023f','0.839999974f','0.600000024f','-68.0f','Transform_SetLocalPositionAndRotation']),
 ('MagicMR__1.cpp','ParkActor_BuildNaturalTree',['___willowTreeBranches','2.20000005f','2.3499999f','2.5f']),
 ('MagicMR__1.cpp','ParkActor_ProtectLakeView',['RoomWindowLandscape_LakePoint','Mathf_SmoothStep','RoomMagicVisual_get_WindowProgress','Mathf_Lerp']),
 ('MagicMR__4.cpp','RoomMagicVisual_PrepareLake',['Shader_get_isSupported','ShaderVariantCollection_Add','ShaderVariantCollection_WarmUp','ShaderVariantCollection_get_isWarmedUp']),
 ('Assembly-CSharp.cpp','ParkSharedInterface_PrepareRoomView',['ParkSharedInterface_LayoutRoomPanels','Canvas_ForceUpdateCanvases']),
 ('Assembly-CSharp.cpp','ParkSharedInterface_LayoutRoomPanels',['LeftInset','Camera_get_stereoEnabled','Mathf_Clamp','MoveU7C']),
 ('MagicMR__1.cpp','ParkActor_EmitForSeason',['___summerGust =','___summerGust','0.389999986f','0.939999998f']),
 ('MagicMR__1.cpp','ParkActor_PoseSeasonLeaf',['___summerGust','0.280','0.170','0.115','ParkActor_get_ConfirmedBottomWorld','Transform_set_position','___summerGust','1.17999995f','Transform_set_localScale']),
 ('MagicMR__5.cpp','RoomPhotoTransfer_Begin',['Camera_get_main','RoomPhotoTransfer_BeginFrom']),
 ('MagicMR__5.cpp','RoomPhotoTransfer_BeginFrom',['RoomPhotoTransfer_Prepare','RoomPhotoTransfer_Cancel','Quaternion_LookRotation','RoomPhotoTransfer_Draw'])]:
 p=lib.parent.parent/'il2cppOutput/cpp'/file
 t=p.read_bytes()
 hit,=re.finditer(rb'IL2CPP_EXTERN_C IL2CPP_METHOD_ATTR \S+ '+name.encode()+rb'_m\w+\s*\([^;]*?\)\s*\{',t)
 b=t[hit.start():t.index(b'\n}',hit.start())]
 k=0
 for marker in markers:
  assert marker.encode() in b[k:],(name,marker)
  k=b.index(marker.encode(),k)+len(marker)
 digest=hashlib.sha256(b).hexdigest()
 a['methods'][name]=dict(file=sha(p),body=digest,markers=markers)
(d/'native.json').write_text(json.dumps(a,indent=2)+'\n')
print(bid)