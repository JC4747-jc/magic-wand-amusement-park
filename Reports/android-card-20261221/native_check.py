from pathlib import Path as P
import json,hashlib,re,subprocess,sys
d=P(__file__).parent
read=lambda p:json.loads(p.read_bytes())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
m=read(d/'candidate-input.json')
subprocess.run([sys.executable,d/'verify_inputs.py',m['gitHead']],check=True,stdout=subprocess.PIPE)
subprocess.run([sys.executable,d/'check_preflight.py'],check=True)
r=d/(d.name+'-r4')
meta=read(r/'prewarm.log.resources.json')
assert meta['exitCode']==0 and not meta['guardStop'] and meta['editorRpcNodes']==0
assert meta['dagSha256']==sha(P(meta['dag']))=='b17f6a67990d49c45ea644b963d52e110864b544dc35df600b7aa01b40ec2f7e'
assert read(r/'source-input.json')['payloadFiles']==m['payloadFiles']
lib=P(meta['target'])
assert sha(lib)=='008c1f6553146597504dec2a1ed761047982b307236d5392400f643fa4fd5b4f'
with lib.open('rb') as f:h=f.read(65536)
assert h[:5]==b'\x7fELF\x02' and h[18:20]==b'\xb7\x00'
i=h.index(bytes.fromhex('040000001400000003000000474e5500'))+16
bid=h[i:i+20].hex()
old=read(d.parent/'android-awake-20261221/acceptance.json')
assert bid!=old['arm64BuildId']
a=dict(source=m['gitHead'],sha256=sha(lib),arm64BuildId=bid,dag=meta['dagSha256'],sampleMinGiB=meta['minimumSampledFreeRAMGiB'],preflight=sha(d/'preflight.json'),receipt=sha(r/'prewarm.log.resources.json'),methods={},scope='Native ARM64 only, no APK or device approval')
for file,name,markers in [
 ('MagicMR__1.cpp','ParkActor_PoseDanceBeat',['6.0f','0.287f','0.0970000029f','0.158000007f','0.0540000014f','Transform_set_rotation']),
 ('MagicMR__1.cpp','ParkActor_BuildSeasonTreeFace',['___faceUnit','1.24000001f','1.36000001f','___treeSmile','ParkActor_PoseTreeSmile']),
 ('MagicMR__1.cpp','ParkActor_PoseTreeSmile',['___lastTreeJoy','___treeSmile','0.579999983f','___faceUnit','LineRenderer_SetPosition']),
 ('MagicMR__1.cpp','ParkActor_StepSeasonTreeFace',['___treeWakeTime','0.319999993f','Transform_set_localScale','0.159999996f','0.449999988f','ParkActor_PoseTreeSmile']),
 ('Assembly-CSharp.cpp','CaptureTo2D_ResetCardToCenter',['RectTransform_set_anchoredPosition','____cardInitialRotation','Transform_set_localRotation','____cardInitialScale','Transform_set_localScale']),
 ('Assembly-CSharp.cpp','U3CCaptureAndFlyRoutineU3Ed__24_MoveNext',['CaptureTo2D_RefreshCardSnapshot','Time_get_unscaledTime','0.25999999f','Mathf_SmoothStep','Transform_set_localRotation','RectTransform_get_rect','Rect_get_center','Transform_TransformPoint','4.0f','Vector3_Lerp','Vector3_Distance','0.159999996f','Transform_set_position','14.0f','Transform_set_localRotation']),
 ('MagicMR__4.cpp','RoomMagicVisual_SetWindow',['___styleOverlayMaterial','Material_SetFloat','Transform_get_worldToLocalMatrix','Material_SetMatrix','MaterialPropertyBlock_SetFloat'])]:
 p=lib.parent.parent/'il2cppOutput/cpp'/file
 t=p.read_bytes()
 hit,=re.finditer(rb'IL2CPP_EXTERN_C IL2CPP_METHOD_ATTR \S+ '+name.encode()+rb'_m\w+\s*\([^;]*?\)\s*\{',t)
 b=t[hit.start():t.index(b'\n}',hit.start())]
 k=0
 for marker in markers:k=b.index(marker.encode(),k)+len(marker)
 digest=hashlib.sha256(b).hexdigest()
 if name=='ParkActor_PoseDanceBeat':assert hashlib.sha256(b[b.index(b'void '+name.encode()):]).hexdigest()==old['methods'][name]['bodySha256']
 if name=='RoomMagicVisual_SetWindow':assert digest==old['methods'][name]['bodySha256']
 a['methods'][name]=dict(file=sha(p),body=digest,markers=markers)
(d/'native.json').write_text(json.dumps(a,indent=2)+'\n')
print(bid)
