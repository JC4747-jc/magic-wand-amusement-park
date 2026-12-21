from pathlib import Path as P
import json,hashlib,re,subprocess,sys
d=P(__file__).parent
read=lambda p:json.loads(p.read_bytes())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
m=read(d/'candidate-input.json')
subprocess.run([sys.executable,d/'verify_inputs.py',m['gitHead']],check=True,stdout=subprocess.PIPE)
subprocess.run([sys.executable,d/'check_preflight.py'],check=True)
r=d/(d.name+'-r6')
meta=read(r/'prewarm.log.resources.json')
assert meta['exitCode']==0 and not meta['guardStop'] and meta['editorRpcNodes']==0
assert meta['dagSha256']==sha(P(meta['dag']))=='43aaaf3abdbbb36b76bd52efa59d44638628a00960f2145ade50f39b102e0270'
assert read(r/'source-input.json')['payloadFiles']==m['payloadFiles']
lib=P(meta['target'])
assert sha(lib)=='d803a824afb2f55f08e1075d44dcd834c1d6b7b0d7d7c2fa18657a9d22781e9b'
with lib.open('rb') as f:h=f.read(65536)
assert h[:5]==b'\x7fELF\x02' and h[18:20]==b'\xb7\x00'
i=h.index(bytes.fromhex('040000001400000003000000474e5500'))+16
bid=h[i:i+20].hex()
old=read(d.parent/'android-headhud-20261221/acceptance.json')
assert bid!=old['arm64BuildId']
a=dict(source=m['gitHead'],sha256=sha(lib),arm64BuildId=bid,dag=meta['dagSha256'],sampleMinGiB=meta['minimumSampledFreeRAMGiB'],preflight=sha(d/'preflight.json'),receipt=sha(r/'prewarm.log.resources.json'),methods={},scope='Native ARM64 only, no APK or device approval')
for file,name,markers in [
 ('MagicMR__3.cpp','ParkController_Point',['___tracked','Vector3_Dot','0.170000002f','___scenario','Mathf_Min','0.029999','___tracked','Vector3_Dot','___selected','ParkActor_EndHandInteraction']),
 ('MagicMR__3.cpp','ParkController_get_TrackedTargetCount',['___actors','___tracked','___virtualTarget']),
 ('Assembly-CSharp.cpp','ParkSharedInterface_Update',['___receiver','___discoveryMode','___Candidates','ParkController_get_TrackedTargetCount']),
 ('Assembly-CSharp__1.cpp','PetStereoHeadClient_InRange',['___x1',' >= ','goto IL_0038','___x2',' < ','goto IL_0038','___y1',' >= ','goto IL_0038','___y2',' < ','goto IL_003a','IL_0038:','return (bool)0;','___disparity']),
 ('Assembly-CSharp__1.cpp','PetStereoHeadClient_Poll',['ParkController_PhysicalPetForHead','PetStereoHeadClient_ClearAnchor','___generation','PetStereoHeadClient_Matches','___verified','PetStereoHeadClient_InRange','PetStereoHeadClient_Reset','___confirmations','___tracked','___headAnchor','___reliableHeadPose']),
 ('MagicMR__3.cpp','ParkController_ProcessHandSample',['___rightHandUiCapture','___waitForPinchRelease','___fist','___waitForPinchRelease','___selected','___tracked','ParkController_ResetHandInteraction','if (!L_31)','goto IL_0134','ParkController_get_FitConfirmationPending','goto IL_0134','ParkController_get_PlaneConfirmationPending','goto IL_0134','___indexBase','ParkController_Point','IL_0134:','return (int32_t)(0);']),
 ('MagicMR__1.cpp','ParkActor_OnDestroy',['___willowTrails','Object_Destroy','Object_DestroyImmediate']),
 ('MagicMR__1.cpp','ParkActor_BuildWillowTrails',['0.0179999992f','0.023f','2.20000005f','0.00329999998f','Mesh_set_vertices','Mesh_set_triangles','___willowTrails','Mesh_RecalculateNormals','Transform_SetParent','Transform_set_localPosition','MeshFilter_set_sharedMesh','___willowTrailRenderer','Renderer_set_sharedMaterial']),
 ('MagicMR__1.cpp','ParkActor_StepBarkMark',['MaterialPropertyBlock_SetFloat','Renderer_SetPropertyBlock','___willowTrailRenderer','ParkActor_BuildWillowTrails','95.0f','Camera_get_main','Camera_get_orthographic','Transform_InverseTransformDirection','Quaternion_FromToRotation','0.850000024f','Quaternion_Slerp','Transform_TransformVector','Mathf_Clamp','0.0270000007f','4.5f','Quaternion_op_Multiply','Transform_set_localRotation','0.819999993f','Transform_set_localScale','Color_Lerp','MaterialPropertyBlock_SetColor']),
 ('MagicMR__3.cpp','ParkController_EndTreeFrame',['___pendingTreePoints','Dictionary_2_get_Count','Dictionary_2_get_Keys','HashSet_1_Contains','___pendingTreePoints','Dictionary_2_Remove']),

 ('MagicMR__3.cpp','ParkController_Observe',['ParkController_LoseObservation','Vector3_Distance','0.449999988f','ParkController_LoseObservation','return;','___tracked','0.119999997f','return;','___scenario','___tracked','0.119999997f','___pendingTreePoints','Dictionary_2_TryGetValue','Vector3_Distance','0.119999997f','___pendingTreePoints','Dictionary_2_set_Item','return;','___pendingTreePoints','Dictionary_2_Remove','0.0799999982f','Vector3_Lerp','Dictionary_2_set_Item']),
 ('MagicMR__3.cpp','ParkController_LoseObservation',['___tracked','___pendingTreePoints','Dictionary_2_Remove','Dictionary_2_set_Item']),
 ('MagicMR__3.cpp','ParkController_Clear',['___pendingTreePoints','Dictionary_2_Clear']),

 ('MagicMR__5.cpp','RoomPhotoTransfer_Draw',['2.09439516f','8.0f','5.0f','0.319999993f','Vector3_Lerp','0.860000014f','0.0209999997f','0.0329999998f','0.0460000001f','0.142000005f','0.00159999996f','0.00209999993f','0.00170000002f','0.119999997f','1.14999998f','ParticleSystem_SetParticles']),
 ('Assembly-CSharp__1.cpp','ParkStereoReceiver_AcceptPair',['___waiting','Time_get_realtimeSinceStartup','ParkStereoReceiver_Now','PicoYoloFrameSender_TrySendTexture','PicoYoloFrameSender_get_LastSentFrameId','___expected =','PicoYoloFrameSender_get_LastSentTimestampMs','___expectedTimestampMs =','___capturedAt = ((float)il2cpp_codegen_subtract','___waiting = (bool)1']),
 ('Assembly-CSharp__1.cpp','ParkStereoReceiver_Receive',['___capturedAt','___waiting','___expectedTimestampMs','Nullable_1_get_HasValue','___timestamp','___expectedTimestampMs','Nullable_1_get_Value','if ((((int64_t)L_13) == ((int64_t)L_15)))','goto IL_005f;','IL_005e:','return;','IL_005f:','___frame_id','RecognitionReplyPolicy_AcceptRecognition','___waiting = (bool)0','RecognitionReplyPolicy_AcceptSpatial','___frameTreeIds','HashSet_1_Clear','___ambiguousTreeIds','HashSet_1_Clear','___frameTreeIds','HashSet_1_Add','___ambiguousTreeIds','HashSet_1_Add','___frameTreeIds','HashSet_1_Clear','___ambiguousTreeIds','HashSet_1_Contains','StereoPatchMatcher_EstimateDepth','___scenario','___acceptedSamples','___confidence','StereoPatchMatcher_EstimateDepth','(bool)1','ParkStereoReceiver_DepthFailure','___disparityPixels','___disparityPixels','Mathf_Min','0.050000','ParkStereoReceiver_DepthFailure','___frameTreeIds','HashSet_1_Add','ParkController_Observe','___frameTreeIds','ParkController_EndTreeFrame']),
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
 if name=='ParkController_ProcessHandSample':
  assert b'___scenario' not in b[:b.index(b'ParkController_Point')]
 k=0
 for marker in markers:
  assert marker.encode() in b[k:],(name,marker)
  k=b.index(marker.encode(),k)+len(marker)
 digest=hashlib.sha256(b).hexdigest()
 a['methods'][name]=dict(file=sha(p),body=digest,markers=markers)
(d/'native.json').write_text(json.dumps(a,indent=2)+'\n')
print(bid)