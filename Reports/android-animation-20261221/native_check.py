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
assert meta['dagSha256']==sha(P(meta['dag']))=='f08409eb01dc8ea484000a9b7047642be836cc26be6e42b7d05674383eac482d'
assert read(r/'source-input.json')['payloadFiles']==m['payloadFiles']
lib=P(meta['target'])
assert sha(lib)=='7c00029e9070f22103bf797e7ca0900f7efe25fe3363189d03f49f58e702a411'
with lib.open('rb') as f:h=f.read(65536)
assert h[:5]==b'\x7fELF\x02' and h[18:20]==b'\xb7\x00'
i=h.index(bytes.fromhex('040000001400000003000000474e5500'))+16
bid=h[i:i+20].hex()
old=read(d.parent/'android-stereo-light-20261221/acceptance.json')
assert bid!=old['arm64BuildId']
a=dict(source=m['gitHead'],sha256=sha(lib),arm64BuildId=bid,dag=meta['dagSha256'],sampleMinGiB=meta['minimumSampledFreeRAMGiB'],preflight=sha(d/'preflight.json'),receipt=sha(r/'prewarm.log.resources.json'),methods={},scope='Native ARM64 only, no APK or device approval')
for file,name,markers in [
 ('MagicMR__1.cpp','ParkActor_StepTreeWind',['___willowBlendStart','0.180000007f','Mathf_SmoothStep','ParkActor_WillowLashDegrees','___willowFrom']),
 ('MagicMR__1.cpp','ParkActor_StepBarkMark',['___treeScarRenderer','___willowWisps','LineRenderer_set_positionCount','LineRenderer_SetPosition']),
 ('MagicMR__1.cpp','ParkActor_PosePetHeart',['0.104999997f','0.326000005f','___rewardPlane','0.0700000003f','Transform_set_localScale']),
 ('MagicMR__2.cpp','NaturalStatueStretch_StretchPoseTime',['0.460000008f','0.115000002f','Mathf_SmoothStep','0.0700000003f']),
 ('Assembly-CSharp.cpp','PicoStereoCapture_SelectPair',['___captureTime','___1_lastL','___2_lastR','5000000','PairWindow_Match']),
 ('Assembly-CSharp.cpp','PairWindow_Match',['PairWindow_Push','PairWindow_Push','5000001','5000000','PairWindow_DiscardThrough','PairWindow_DiscardThrough']),
 ('Assembly-CSharp.cpp','U3CStartU3Ed__58_MoveNext',['PairWindow__ctor','PicoStereoCapture_SelectPair','ParkStereoReceiver_AcceptPair']),
 ('Assembly-CSharp__1.cpp','ParkStereoReceiver_InvalidateTracking',['___capturePoseValid','___headTracked','___poses','ParkStereoReceiver_RejectHead','ParkController_ExpirePhysicalTargets']),
 ('Assembly-CSharp__1.cpp','ParkStereoReceiver_OnApplicationPause',['___0_paused','ParkStereoReceiver_InvalidateTracking']),
 ('Assembly-CSharp__1.cpp','ParkStereoReceiver_Update',['___devicePosition','___deviceRotation','ParkStereoReceiver_InvalidateTracking','ParkStereoReceiver_PollHeadSession']),
 ('Assembly-CSharp__1.cpp','ParkStereoReceiver_Receive',['RecognitionReplyPolicy_AcceptRecognition','___capturePoseValid','___headTracked','RecognitionReplyPolicy_AcceptSpatial','ParkController_Observe']),
 ('MagicMR__5.cpp','RoomPhotoTransfer_Draw',['0.00499999989f','0.0170000009f','RoomWindowLandscape_LakePoint','0.519999981f','0.579999983f','cosf','29.0f','10.0f','1.20000005f','1.45000005f','Color32__ctor','(int32_t)131','(int32_t)229','(int32_t)255','Color32_Lerp','0.469999999f']),
 ('MagicMR.cpp','FullBodyBronzeBeast_LightStretch',['Renderer_SetPropertyBlock','Renderer_HasPropertyBlock','FullBodyBronzeBeast_Tint','FullBodyBronzeBeast_Tint','FullBodyBronzeBeast_Tint']),
 ('MagicMR.cpp','FullBodyBronzeBeast_Tint',['Material_GetColor','Color_Lerp','MaterialPropertyBlock_SetColor','Renderer_SetPropertyBlock']),
 ('MagicMR.cpp','FullBodyBronzeBeast_Sample',['BronzeStretchMath_Amount','FullBodyBronzeBeast_LightStretch','Transform_set_localPosition','FullBodyBronzeBeast_Plant']),
 ('MagicMR.cpp','FullBodyBronzeBeast_ResetPose',['FullBodyBronzeBeast_LightStretch','FullBodyBronzeBeast_RestoreBones']),
 ('MagicMR__2.cpp','NaturalStatueStretch_SampleWristLights',['WristLight_Clear','WristLight__ctor','WristLight_Push','WristLight_Push']),
 ('MagicMR__2.cpp','WristLight_Push',['Transform_InverseTransformPoint','Renderer_set_enabled','LineRenderer_SetPosition','LineRenderer_set_startWidth','LineRenderer_set_endWidth']),
 ('MagicMR__1.cpp','ParkActor_BuildPlantDialogue',['___plantCaptionAnchor','TextMesh_set_richText','TextMesh_set_fontSize','___plantPanelHeight','___plantVoiceLine']),
 ('MagicMR__1.cpp','ParkActor_StepPlantDialogue',['___plantCaptionAnchor','___plantCrownCorners','Camera_WorldToViewportPoint','___plantPanelHeight','Mathf_SmoothStep','Camera_ViewportToWorldPoint','Transform_set_position','ParkActor_StepPlantVoice','___plantVoiceLine','Transform_set_localScale']),
 ('MagicMR__1.cpp','ParkActor_PoseDanceBeat',['6.0f','0.287f','0.0970000029f','0.158000007f','0.0540000014f','Transform_set_rotation']),
 ('MagicMR__1.cpp','ParkActor_BuildSeasonTreeFace',['___faceUnit','1.17999995f','1.41999996f','___treeSmile','ParkActor_PoseTreeSmile']),
 ('MagicMR__1.cpp','ParkActor_PoseTreeSmile',['___lastTreeJoy','___treeSmile','0.479999989f','0.389999986f','___faceUnit','LineRenderer_SetPosition']),
 ('MagicMR__1.cpp','ParkActor_StepSeasonTreeFace',['___treeWakeTime','0.319999993f','LineRenderer_set_widthMultiplier','Transform_set_localScale','0.159999996f','0.449999988f','ParkActor_PoseTreeSmile']),
 ('Assembly-CSharp.cpp','CaptureTo2D_ResetCardToCenter',['RectTransform_set_anchoredPosition','____cardInitialRotation','Transform_set_localRotation','____cardInitialScale','Transform_set_localScale']),
 ('Assembly-CSharp.cpp','U3CCaptureAndFlyRoutineU3Ed__24_MoveNext',['CaptureTo2D_RefreshCardSnapshot','Time_get_unscaledTime','0.25999999f','Mathf_SmoothStep','Transform_set_localRotation','RectTransform_get_rect','Rect_get_center','Transform_TransformPoint','4.0f','Vector3_Lerp','Vector3_Distance','0.159999996f','Transform_set_position','14.0f','Transform_set_localRotation']),
 ('MagicMR__4.cpp','RoomMagicVisual_SetWindow',['___styleOverlayMaterial','Material_SetFloat','Transform_get_worldToLocalMatrix','Material_SetMatrix','MaterialPropertyBlock_SetFloat'])]:
 p=lib.parent.parent/'il2cppOutput/cpp'/file
 t=p.read_bytes()
 hit,=re.finditer(rb'IL2CPP_EXTERN_C IL2CPP_METHOD_ATTR \S+ '+name.encode()+rb'_m\w+\s*\([^;]*?\)\s*\{',t)
 b=t[hit.start():t.index(b'\n}',hit.start())]
 k=0
 for marker in markers:
  assert marker.encode() in b[k:],(name,marker)
  k=b.index(marker.encode(),k)+len(marker)
 digest=hashlib.sha256(b).hexdigest()
 if name=='ParkActor_PoseDanceBeat':assert hashlib.sha256(b[b.index(b'void '+name.encode()):]).hexdigest()==old['methods'][name]['bodySha256']
 if name=='RoomMagicVisual_SetWindow':assert digest==old['methods'][name]['bodySha256']
 a['methods'][name]=dict(file=sha(p),body=digest,markers=markers)
(d/'native.json').write_text(json.dumps(a,indent=2)+'\n')
print(bid)
