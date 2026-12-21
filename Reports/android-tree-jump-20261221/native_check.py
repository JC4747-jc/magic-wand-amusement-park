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
assert meta['dagSha256']==sha(P(meta['dag']))=='297ad65174f3081010a094bce380759504383be8eb0c29c44445ca8a6abc1d33'
assert read(r/'source-input.json')['payloadFiles']==m['payloadFiles']
lib=P(meta['target'])
assert sha(lib)=='a548a0c4f2e17544c2cfb423ad3d647aeab348bfb7e88cf1d6c9c4d2ec0ba7f4'
with lib.open('rb') as f:h=f.read(65536)
assert h[:5]==b'\x7fELF\x02' and h[18:20]==b'\xb7\x00'
i=h.index(bytes.fromhex('040000001400000003000000474e5500'))+16
bid=h[i:i+20].hex()
old=read(d.parent/'android-bloom-20261221/acceptance.json')
assert bid!=old['arm64BuildId']
a=dict(source=m['gitHead'],sha256=sha(lib),arm64BuildId=bid,dag=meta['dagSha256'],sampleMinGiB=meta['minimumSampledFreeRAMGiB'],preflight=sha(d/'preflight.json'),receipt=sha(r/'prewarm.log.resources.json'),methods={},scope='Native ARM64 only, no APK or device approval')
for file,name,markers in [
 ('MagicMR__3.cpp','ParkController_Observe',['Vector3_Distance','0.449999988f','ParkController_LoseObservation','___scenario','___selected','Object_op_Equality','___selected = (ParkActor_',')NULL;','___waitForPinchRelease = (bool)1','ParkActor_SetHighlighted','(bool)0','Vector3_Distance']),
 ('MagicMR__1.cpp','ParkActor_StepPlantAnimation',['___bloomVisibility','Mathf_SmoothStep','Transform_set_localScale','___plantPetals','Transform_set_localScale','ParkActor_StepPlantDialogue']),
 ('MagicMR__1.cpp','ParkActor_IncludeBloomTop',['Transform_get_localToWorldMatrix','Matrix4x4_MultiplyPoint3x4','Camera_WorldToViewportPoint','Camera_get_nearClipPlane']),
 ('MagicMR__1.cpp','ParkActor_StepPlantDialogue',['___plantCrownCorners','___plantStem','ParkActor_IncludeBloomTop','___plantPetalBounds','ParkActor_IncludeBloomTop','0.0350000001f','Camera_ViewportToWorldPoint','Transform_set_position']),
 ('Assembly-CSharp.cpp','U3CCaptureAndFlyRoutineU3Ed__24_MoveNext',['Rect_get_center','Transform_TransformPoint','Vector3_Lerp','Transform_set_position','____cardInitialScale','L_108 = V_5;','L_109 = V_5;','L_110 = V_5;','il2cpp_codegen_subtract((1.0f), ((float)il2cpp_codegen_multiply(((float)il2cpp_codegen_multiply(L_108, L_109)), L_110)))','Transform_set_localScale','Transform_set_localRotation'])]:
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