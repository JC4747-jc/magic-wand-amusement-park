using System;
using System.Collections.Generic;
using MagicMR;
using UnityEngine;
using UnityEngine.XR;
using Unity.XR.PXR;

namespace Perception
{
    /// <summary>Generic translation only; no upright size, bottom, surface-normal or skeleton inference.</summary>
    public sealed class ParkStereoReceiver : MonoBehaviour, IParkTrackingStatus
    {
        public PicoYoloFrameSender sender;
        public TcpClient transport;
        public ParkController controller;
        public bool discoveryMode;
        public readonly DiscoverySelection discovery=new DiscoverySelection();
        public event Action<string,string> DiscoverySceneRequested;
        public event Action<string> RecognitionAccepted;
        public float maxAge=.3f;
        public float maxRecognitionAge=1.5f;
        public float minDepth=.2f, maxDepth=3f;
        [Tooltip("Optional per-frame pet head candidate service on the detector host. Zero disables it.")]
        [SerializeField] int petHeadPort;
        readonly HashSet<string> locatedIds=new HashSet<string>();
        readonly HashSet<string> ambiguousTreeIds=new HashSet<string>();
        readonly StereoPatchMatcher.Sample[] treeSamples = new StereoPatchMatcher.Sample[9];
        PetStereoHeadClient petHead;
        byte[] headRgb;
        long headRgbFrame, headRgbTimestamp;
        public string Status { get; private set; }="NO_TARGET";
        public float AcceptedResultAge {get;private set;}
        public string PetHeadStatus => petHead?.Status ?? "Inactive";
        struct Sample { public long ns; public Pose pose; }
        readonly List<Sample> poses=new List<Sample>(180);
        Texture2D texture;
        AndroidJavaClass clock;
        byte[] left,right;
        Pose capturePose,cameraPose;
        Vector4 intrinsics;
        float baseline,capturedAt,lastReply;
        long expected,lastId,expectedCaptureNs;
        // Only offline replay fixtures inject frame IDs without calling AcceptPair.
        long? expectedTimestampMs;
        bool waiting;
        bool capturePoseValid,headTracked;
        void Awake() { texture=new Texture2D(640,480,TextureFormat.RGBA32,false);
#if UNITY_ANDROID && !UNITY_EDITOR
            clock=new AndroidJavaClass("java.lang.System");
#endif
        }
        long Now() {
#if UNITY_ANDROID && !UNITY_EDITOR
            return clock.CallStatic<long>("nanoTime");
#else
            return (long)(Time.realtimeSinceStartupAsDouble*1e9);
#endif
        }
        void OnEnable() { if(transport)transport.LineReceived+=Receive; }
        void OnDisable() { if(transport)transport.LineReceived-=Receive; waiting=false; InvalidateTracking(); EndHeadSession(); }
        void OnApplicationPause(bool paused)
        {
            if(paused) InvalidateTracking();
        }
        void InvalidateTracking()
        {
            // Recovery cannot validate a pose from the previous tracking interval.
            // Keep the pending frame ID for recognition only.
            capturePoseValid=false;
            headTracked=false;
            poses.Clear();
            RejectHead();
            Status="HEAD_TRACKING_LOST";
            controller?.ExpirePhysicalTargets();
        }
        void OnDestroy() { if(texture)Destroy(texture); clock?.Dispose(); }
#if UNITY_EDITOR
        // Fixed head pose for calibrated editor tests without an XR device.
        [NonSerialized] public Pose? EditorReplayHead;
        public long EditorExposureNs => poses.Count<2 ? 0 :
            poses[poses.Count-2].ns+(poses[poses.Count-1].ns-poses[poses.Count-2].ns)/2;
#endif
        // The UI timeout can expire between replies. Drop the stale scene
        // selection as well, without changing manual or virtual selections.
        void ReleaseExpiredDiscoverySelection()
        {
            if(!discoveryMode || discovery.LockedId!=null || !controller || controller.simulation ||
                string.IsNullOrEmpty(controller.recognitionLock))return;
            controller.recognitionLock=null;
            controller.ResetScene();
        }
        void Update()
        {
            ReleaseExpiredDiscoverySelection();
#if UNITY_EDITOR
            if(EditorReplayHead.HasValue) {
                headTracked=true;
                poses.Add(new Sample {ns=Now(),pose=EditorReplayHead.Value});
                if(poses.Count>180)poses.RemoveAt(0);
            } else
#endif
            {
                var device=InputDevices.GetDeviceAtXRNode(XRNode.CenterEye);
                bool tracked=device.TryGetFeatureValue(CommonUsages.isTracked,out bool valid) && valid;
                headTracked=tracked;
                if(tracked && device.TryGetFeatureValue(CommonUsages.devicePosition,out Vector3 p) && device.TryGetFeatureValue(CommonUsages.deviceRotation,out Quaternion q)) {
                    var root=Camera.main?Camera.main.transform.parent:null;
                    poses.Add(new Sample {ns=Now(),pose=new Pose(root?root.TransformPoint(p):p,root?root.rotation*q:q)}); if(poses.Count>180)poses.RemoveAt(0);
                } else InvalidateTracking();
            }
            if(!transport || !transport.IsConnected) { waiting=false; Status="PC_DISCONNECTED"; controller?.ExpirePhysicalTargets(); }
            else if(waiting && Time.realtimeSinceStartup-capturedAt>maxRecognitionAge) { waiting=false; Status="DETECTION_STALE"; controller?.ExpirePhysicalTargets(); }
            else if(waiting && Time.realtimeSinceStartup-capturedAt>maxAge) {Status="LOCATION_RESULT_STALE: recognition pending";controller?.ExpirePhysicalTargets();}
            if(lastReply>0 && Time.realtimeSinceStartup-lastReply>.65f)controller?.ExpirePhysicalTargets();
            PollHeadSession();
        }
        public void AcceptPair(byte[] rgba,byte[] l,byte[] r,XrCameraIntrinsics k,XrCameraExtrinsics e,float separation,long timestamp)
        {
            if(!isActiveAndEnabled || waiting || !controller || controller.simulation)return;
            // Anchor before texture upload, JPEG encoding and TCP enqueue.
            float receivedAt=Time.realtimeSinceStartup;
            float age=(float)((Now()-timestamp)/1e9);
            if(age<0 || age>maxAge) { Status=age<0?"CAPTURE_CLOCK_MISMATCH":"CAPTURE_TOO_OLD";controller.ExpirePhysicalTargets();return; }
            bool found=false;
            for(int i=poses.Count-1;i>0;i--) { var a=poses[i-1]; var b=poses[i]; if(timestamp<a.ns || timestamp>b.ns || b.ns-a.ns>100000000)continue;
                float t=(float)((double)(timestamp-a.ns)/Math.Max(1,b.ns-a.ns)); capturePose=new Pose(Vector3.Lerp(a.pose.position,b.pose.position,t),Quaternion.Slerp(a.pose.rotation,b.pose.rotation,t)); found=true; break; }
            capturePoseValid=found;
            if(!found)Status="CAPTURE_POSE_UNAVAILABLE: recognition only";
            if(!sender || !transport || !transport.IsConnected) { Status="PC_DISCONNECTED"; return; }
            sender.SceneProfile=discoveryMode?(byte)7:(byte)((int)controller.scenario+1);
            texture.LoadRawTextureData(rgba); texture.Apply(false,false); if(!sender.TrySendTexture(texture))return;
            if(sender.LastSentWidth!=640 || sender.LastSentHeight!=480) { Status="IMAGE_GEOMETRY_MISMATCH"; return; }
            left=l; right=r; intrinsics=new Vector4(k.focalLength.X,k.focalLength.Y,k.principalPoint.X,k.principalPoint.Y); baseline=separation;
            cameraPose=new Pose(new Vector3(e.pose.Position.X,e.pose.Position.Y,e.pose.Position.Z),new Quaternion(e.pose.Orientation.X,e.pose.Orientation.Y,e.pose.Orientation.Z,e.pose.Orientation.W).normalized);
            expected=sender.LastSentFrameId;
            expectedCaptureNs=timestamp;
            expectedTimestampMs=sender.LastSentTimestampMs;
            capturedAt=receivedAt-age;
            waiting=true;
            RememberHeadImage(rgba);
            var recorder=PicoStereoCapture.Active;
            if(capturePoseValid && recorder && recorder.parkReceiver==this)
                recorder.RecordAcceptedPose(expected,timestamp,capturePose,cameraPose,sender.LastSentTimestampMs,sender.LastSentSceneId);
        }
        public void Receive(string json)
        {
            DetectionFrameMessage f;
            try { f=JsonUtility.FromJson<DetectionFrameMessage>(json); } catch(Exception ex) { Debug.LogWarning("[ParkDetection] invalid JSON: "+ex.Message); return; }
            float resultAge=Time.realtimeSinceStartup-capturedAt;
            if(f==null || !waiting || (expectedTimestampMs.HasValue && f.timestamp!=expectedTimestampMs.Value))return;
            if(!RecognitionReplyPolicy.AcceptRecognition(f.frame_id,expected,lastId,f.width,f.height,resultAge,maxRecognitionAge))return;
            waiting=false; lastId=f.frame_id; lastReply=Time.realtimeSinceStartup;
            AcceptedResultAge=resultAge;
            var recorder=PicoStereoCapture.Active;
            if(recorder && recorder.parkReceiver==this)
                recorder.RecordAcceptedReply(f.frame_id,json);
            RecognitionAccepted?.Invoke(json);
            if(discoveryMode && f.scene=="discovery") {
                bool busy=controller.selected && controller.selected.Busy;
                string requested=discovery.Update(f,Time.unscaledTime,busy);
                ReleaseExpiredDiscoverySelection();
                if(requested!=null) {
                    Debug.Log($"[Discovery] class_scene={requested} instance={discovery.LockedId} reason=stable_single_target weights={f.weights}");
                    DiscoverySceneRequested?.Invoke(requested,discovery.LockedId);
                    if(requested!="lighter" && !controller.SwitchContent(requested,discovery.LockedId)) {
                        discovery.Return(Time.unscaledTime);Status="SCENE_CONTENT_NOT_REGISTERED";return;
                    }
                }
                Status=discovery.LockedId==null?"RECOGNITION_ENTRY: choose a candidate; location not ready":"CLASS_RECOGNIZED: "+discovery.LockedScene+"; location not ready";
                if(discovery.LockedId==null || discovery.LockedScene!=controller.Profile)return;
            }
            if(!string.IsNullOrEmpty(f.status) && f.status!="OK") { Status=f.status; RejectHead(); controller.ExpirePhysicalTargets(); return; }
            if(f.scene!=controller.Profile && !(discoveryMode && f.scene=="discovery")) { Status="SCENE_MISMATCH"; RejectHead(); controller.ExpirePhysicalTargets(); return; }
            if(discoveryMode && f.scene=="discovery" && f.status=="OK" && discovery.IsOtherSource(f) &&
                RecognitionReplyPolicy.AcceptSpatial(resultAge,maxAge,capturePoseValid,headTracked)) {
                Status="DISCOVERY: waiting for selected model";
                return;
            }
            if(f.detections==null || f.detections.Length==0) { Status="NO_TARGET"; RejectHead(); controller.ExpirePhysicalTargets(); return; }
            if(!RecognitionReplyPolicy.AcceptSpatial(resultAge,maxAge,capturePoseValid,headTracked)) {
                Status=!capturePoseValid?"CAPTURE_POSE_UNAVAILABLE: recognition only":!headTracked?"HEAD_TRACKING_LOST: recognition only":"LOCATION_RESULT_STALE: recognition only";
                RejectHead();controller.ExpirePhysicalTargets();return;
            }
            bool located=false;
            string stereoFailure=null;
            float stereoFailureConfidence=0;
            DetectionMessage headDetection=null;
            Vector4 headBox=default;
            float headDisparity=0;
            int potentialHeads=0;
            Status="NO_RELIABLE_TARGET";
            bool treeFrame=controller.scenario==ParkScenario.Tree;
            // One location update per ID per frame. Reuse the tree buffers so
            // duplicate boxes cannot satisfy depth confirmation in a single reply.
            locatedIds.Clear();
            ambiguousTreeIds.Clear();
            foreach(var item in f.detections)
                if(item!=null && !string.IsNullOrEmpty(item.instance_id) && !locatedIds.Add(item.instance_id))
                    ambiguousTreeIds.Add(item.instance_id);
            locatedIds.Clear();
            foreach(var d in f.detections) {
                if(d==null)continue;
                if(ambiguousTreeIds.Contains(d.instance_id)) { Status=treeFrame?"AMBIGUOUS_TREE_ID":"AMBIGUOUS_INSTANCE_ID";continue; }
                if(discoveryMode && (d.instance_id!=discovery.LockedId || d.target_scene!=controller.Profile))continue;
                string cls=string.IsNullOrEmpty(d.class_name)?d.@class:d.class_name;
                if(!Finite(d.x1)||!Finite(d.x2)||!Finite(d.y1)||!Finite(d.y2)||!Finite(d.confidence)) { Status="INVALID_DETECTION_COORDINATES";continue; }
                if(!controller.Allows(cls)) { Status="CLASS_NOT_ALLOWED_FOR_SCENE";continue; }
                if(d.confidence<.5f) { Status="LOW_DETECTION_CONFIDENCE";continue; }
                if(string.IsNullOrEmpty(d.instance_id)) { Status="INSTANCE_ID_UNAVAILABLE";continue; }
                if(d.x1<4 || d.y1<4 || d.x2>636 || d.y2>476 || d.x2<=d.x1 || d.y2<=d.y1) { Status="TARGET_CLIPPED_OR_INVALID_BOX";continue; }
                if(controller.Profile=="plant" && DiscoverySelection.SpansTwoPots(f,d)) { Status="AMBIGUOUS_PLANT_BOX";continue; }
                int sx=Mathf.Min(24,Mathf.FloorToInt((d.x2-d.x1)*.3f)-5),sy=Mathf.Min(16,Mathf.FloorToInt((d.y2-d.y1)*.3f)-4);
                if(sx<2 || sy<2) { Status="DEPTH_UNRELIABLE: small target"; continue; }
                // Match the raw camera row convention used by the lighter pipeline.
                float y1=sender.FlipVerticallyBeforeEncode?d.y1:479-d.y2;
                float y2=sender.FlipVerticallyBeforeEncode?d.y2:479-d.y1;
                int u=Mathf.RoundToInt((d.x1+d.x2)*.5f),v=Mathf.RoundToInt((y1+y2)*.5f);
                var estimate=StereoPatchMatcher.EstimateDepth(left,right,640,480,u,v,intrinsics.x,baseline,sx,sy,
                    samples:controller.scenario==ParkScenario.Tree ? treeSamples : null,
                    checkLeftRight:controller.scenario==ParkScenario.Room);
                if(controller.scenario==ParkScenario.Bugs && estimate.valid && estimate.acceptedSamples==4 &&
                    estimate.confidence>=.04f && estimate.depthMeters>=minDepth && estimate.depthMeters<=maxDepth) {
                    // A smooth abdomen can leave the central grid one sample short.
                    // Keep patches inside this box, and require reciprocal matches at the same depth.
                    int wideX=Mathf.Min(48,Mathf.FloorToInt((d.x2-d.x1)*.3f)-5);
                    int wideY=Mathf.Min(32,Mathf.FloorToInt((d.y2-d.y1)*.3f)-4);
                    if(wideX>sx && wideY>sy) {
                        var wide=StereoPatchMatcher.EstimateDepth(left,right,640,480,u,v,intrinsics.x,baseline,
                            wideX,wideY,checkLeftRight:true);
                        bool useWide=DepthFailure(wide)==null &&
                            Mathf.Abs(wide.disparityPixels-estimate.disparityPixels)<=Mathf.Min(2f,.05f*estimate.disparityPixels);
#if UNITY_EDITOR
                        Debug.Log(FormattableString.Invariant($"[BugDepth] {f.frame_id} {d.instance_id} {u} {v} {estimate.acceptedSamples} {wide.acceptedSamples} {estimate.disparityPixels:F3} {wide.disparityPixels:F3} {useWide}"));
#endif
                        if(useWide)estimate=wide;
                    }
                }
                string failure=DepthFailure(estimate);
                if(failure==null && controller.scenario==ParkScenario.Tree &&
                    !StereoPatchMatcher.HasTreeStereoSupport(left,right,640,480,treeSamples))
                    failure="insufficient reciprocal tree matches";
                if(failure!=null) {
                    if(d.confidence>stereoFailureConfidence) {
                        stereoFailureConfidence=d.confidence;
                        stereoFailure=failure;
                    }
                    continue;
                }
                Vector3 optical=new Vector3((u-intrinsics.z)*estimate.depthMeters/intrinsics.x,(v-intrinsics.w)*estimate.depthMeters/intrinsics.y,estimate.depthMeters);
                Vector3 world=capturePose.position+capturePose.rotation*StereoFusionGeometry.OpticalToHead(optical,cameraPose);
                if(treeFrame || controller.scenario==ParkScenario.Plant)locatedIds.Add(d.instance_id);
                controller.ObserveFrame(d.instance_id,cls,world,new MagicMR.ParkHandEvidence.SourceFrame {
                    frame_id=f.frame_id,sent_timestamp_ms=f.timestamp,capture_ns=expectedCaptureNs,label=cls
                });
                var selectedActor=controller.selected;
                if(discoveryMode && selectedActor && !selectedActor.virtualTarget && selectedActor.tracked &&
                   selectedActor.instanceId==d.instance_id && selectedActor.latestSource.frame_id==f.frame_id &&
                   selectedActor.latestSource.sent_timestamp_ms==f.timestamp)
                    discovery.ConfirmSelectedDepth(f,d,Time.unscaledTime);
                located=true;
                if(petHeadPort>0 && controller.PhysicalPetForHead(d.instance_id)) {
                    potentialHeads++;
                    headDetection=d;headBox=new Vector4(d.x1,y1,d.x2,y2);headDisparity=estimate.disparityPixels;
                }
            }
            if(treeFrame)controller.EndTreeFrame(locatedIds);
            else if(controller.scenario==ParkScenario.Plant)controller.EndPlantFrame(locatedIds);
            if(located) { Status="TRANSLATION_ONLY: "+f.model_validation+"; confirm orientation / virtual scale"; Debug.Log($"[ParkDetection] frame={f.frame_id} capture_to_reply_ms={resultAge*1000:F1} capture_to_observe_ms={(Time.realtimeSinceStartup-capturedAt)*1000:F1}"); }
            else {
                if(stereoFailure!=null)Status="DEPTH_UNRELIABLE: "+stereoFailure;
                controller.ExpirePhysicalTargets();
            }
            if(potentialHeads==1 && f.frame_id==headRgbFrame && f.timestamp==headRgbTimestamp && headRgb!=null && f.scene=="pet")
                petHead.Offer(controller.PhysicalPetForHead(headDetection.instance_id),f.frame_id,f.timestamp,
                    headRgb,left,right,headBox,headDisparity,intrinsics,baseline,capturePose,cameraPose,capturedAt,maxAge);
            else RejectHead();
            headRgb=null;
        }
        void RememberHeadImage(byte[] rgba)
        {
            if(petHeadPort<=0 || controller.scenario!=ParkScenario.Pet || discoveryMode || rgba?.Length!=640*480*4) return;
            petHead ??= new PetStereoHeadClient(transport.Host,petHeadPort);
            headRgb=rgba;
            headRgbFrame=sender.LastSentFrameId;
            headRgbTimestamp=sender.LastSentTimestampMs;
        }
        void PollHeadSession() => petHead?.Poll(controller,capturePoseValid && headTracked && transport && transport.IsConnected,maxAge);
        void RejectHead() { petHead?.Reset(); headRgb=null; }
        void EndHeadSession() { petHead?.Dispose();petHead=null;headRgb=null; }
        string DepthFailure(StereoPatchMatcher.Estimate estimate)
        {
            if(!estimate.valid)return estimate.reason;
            if(estimate.acceptedSamples<5)return "too few consistent stereo patches";
            if(estimate.confidence<.04f)return "low stereo confidence";
            if(estimate.depthMeters<minDepth||estimate.depthMeters>maxDepth)
                return FormattableString.Invariant($"target at {estimate.depthMeters:F2} m is outside interaction range ({minDepth:F2}-{maxDepth:F2} m)");
            return null;
        }
        static bool Finite(float value)=>!float.IsNaN(value)&&!float.IsInfinity(value);
    }
}
