using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Net;
using System.Net.Sockets;
using System.Text;
using MagicMR;
using Perception;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using Unity.XR.CoreUtils;
using Unity.XR.PXR;

[InitializeOnLoad]
public static partial class CalibratedRoomMagicChainChecks
{
    const string Running = "MagicMR.CalibratedRoomMagicChain";
    const string PlantRun = Running + ".Plant";
    const string VariantRun = Running + ".Variants";
    const string BridgeRun = Running + ".Bridge";
    const string LiveRun = Running + ".Live";
    const float HandStep = .03f;
    static bool Plant => SessionState.GetBool(PlantRun, false);
    static bool Variants => SessionState.GetBool(VariantRun, false);
    static bool FromBridge => SessionState.GetBool(BridgeRun, false);
    static bool Live => SessionState.GetBool(LiveRun, false);
    static string Input => Path.GetFullPath(Plant ? ".codex-tmp/park-plant-chain-fixture" : ".codex-tmp/park-room-chain-fixture");
    static string Output => Path.GetFullPath(Plant ? ".codex-tmp/park-plant-chain-checks" :
        Variants ? ".codex-tmp/park-room-variants-checks" :
        FromBridge ? ".codex-tmp/bridge-room-chain-checks" : ".codex-tmp/park-room-chain-checks");
    static ParkController controller;
    static ParkStereoReceiver receiver;
    static ParkActor target;
    static int gapStage, gapReplies;
    static float gapStart;
    static GameObject roomDetectionPanel;
    static string[] replies;
    static ReplayConfig config;
    static int replyIndex, recognized, spellIndex, spellEvents, handIndex, errors;
    static int recoveryReplyCount = -1;
    static bool capturedPalm, capturedRelease;
    static Texture2D livePhoto;
    static byte[] liveRgba,liveLeft,liveRight;
    static XrCameraIntrinsics liveK;
    static XrCameraExtrinsics liveE;
    static int sentRecognized;
    static bool liveWaiting, liveWarmed;
    static int plantFinalReplyCount = -1;
    static float liveSentAt;
    static readonly List<string> liveReplies = new();
    static readonly Dictionary<string, Texture2D> stagedPhotoCaptures = new();
    static readonly Dictionary<string,RenderTexture> flowerCrops=new();
    static readonly bool deferCrops=SystemInfo.copyTextureSupport!=UnityEngine.Rendering.CopyTextureSupport.None &&
        Environment.GetEnvironmentVariable("MAGICMR_SYNC_CROP")!="1";
    static bool initialized, selectedByPinch, withholdingReplies;
    static bool recoveryCasting;
    static bool needsRoomWall;
    static Vector3 wallWindowPosition;
    static Quaternion wallWindowRotation;
    static PointFlowerMorph pointFlower;
    static ParkSharedInterface plantUi;
    static TcpListener loopback;
    static System.Net.Sockets.TcpClient loopbackPeer;
    static string pendingId;
    static int recognizedBeforePending;
    static float entryStarted = -1;
    static bool bridgeContentRequested;
    static float nextReply, nextHand, readyAt, started;
    static float previousHand = -1;
    static float plantWaitStart=-1;
    static bool lastWindowRequest;
    static Vector3 anchor;
    static float maximumMouth;
    static TabletopHandSample[] handTrace;
    static TabletopHandSample heldHand;
    static readonly List<string> transitions = new List<string>();
    static readonly EditDimension[] Spells =
        { EditDimension.Appearance, EditDimension.Agency, EditDimension.Rule, EditDimension.Deconstruction };

    [Serializable]
    sealed class ReplayConfig
    {
        public float[] intrinsics, hostSeconds;
        public float baselineMetres;
        public string targetId;
    }

    static CalibratedRoomMagicChainChecks()
    {
        EditorApplication.update += Tick;
        Application.logMessageReceived += CountErrors;
    }

    static void CountErrors(string message, string trace, LogType type)
    {
        if (SessionState.GetBool(Running, false) && (type == LogType.Error || type == LogType.Assert || type == LogType.Exception))
            errors++;
    }

    public static void Run() => Begin(false);
    public static void RunPlant() => Begin(true);
    public static void RunRoomVariants() => Begin(false, true);
    public static void RunFromBridge()
    {
        ParkRegressionChecks.RunRecorder();
        Begin(false, fromBridge:true);
    }

    public static void RunLiveFromBridge() => Begin(false, fromBridge:true, live:true);
    public static void RunLivePlantFromBridge() => Begin(true, fromBridge:true, live:true);

    static void Begin(bool plant, bool variants = false, bool fromBridge = false, bool live = false)
    {
        SessionState.SetBool(PlantRun, plant);
        SessionState.SetBool(VariantRun, variants);
        SessionState.SetBool(BridgeRun, fromBridge);
        SessionState.SetBool(LiveRun, live);
        if (!Directory.Exists(Input) || Directory.Exists(Output))
            throw new InvalidOperationException("Expected an existing replay fixture and an empty output path.");
        Directory.CreateDirectory(Output);
        File.WriteAllText(Path.Combine(Output, "result.txt"), "RUNNING");
        SessionState.SetBool(Running, true);
        EditorSceneManager.OpenScene(fromBridge ? "Assets/Scenes/BridgeStereoFusion.unity" :
            plant ? "Assets/Scenes/ParkPlant.unity" : "Assets/Scenes/ParkRoom.unity");
        EditorApplication.EnterPlaymode();
    }

    static void Require(bool condition, string description)
    {
        if (!condition) throw new InvalidOperationException(description);
    }

    static void Finish(int code, string message)
    {
        var previous=RenderTexture.active;
        try{
            foreach(var item in flowerCrops)
                ReadCrop(item.Key,item.Value,new Rect(0,0,item.Value.width,item.Value.height));
        }finally{
            RenderTexture.active=previous;
            foreach(var item in flowerCrops.Values)RenderTexture.ReleaseTemporary(item);
            flowerCrops.Clear();
        }
        foreach (var capture in stagedPhotoCaptures)
        {
            File.WriteAllBytes(Path.Combine(Output,capture.Key),capture.Value.EncodeToPNG());
            UnityEngine.Object.DestroyImmediate(capture.Value);
        }
        stagedPhotoCaptures.Clear();
        File.WriteAllLines(Path.Combine(Output, "trace.txt"), transitions);
        File.WriteAllText(Path.Combine(Output, "result.txt"), message);
        SessionState.SetBool(Running, false);
        if (receiver && FromBridge)
        {
            if (Live) receiver.transport.LineReceived -= ReceiveLive;
            else receiver.transport.LineReceived -= receiver.Receive;
        }
        if (Live) File.WriteAllLines(Path.Combine(Output,"live-picf-replies.jsonl"),liveReplies);
        if (livePhoto) UnityEngine.Object.DestroyImmediate(livePhoto);
        loopbackPeer?.Dispose();
        loopback?.Stop();
        EditorApplication.Exit(code);
    }

    static bool EnterFromBridge()
    {
        if (entryStarted < 0) entryStarted = Time.unscaledTime;
        string command=Plant?"Plant":"Room";
        string scene=Plant?"ParkPlant":"ParkRoom";
        Require(Time.unscaledTime-entryStarted < 10, "The saved Bridge menu did not load "+scene+".");
        if (bridgeContentRequested) return SceneManager.GetActiveScene().name == scene;
        var buttons = UnityEngine.Object.FindObjectsByType<Button>(FindObjectsInactive.Exclude, FindObjectsSortMode.None);
        var content = buttons.SingleOrDefault(button => button.name == command);
        var confirm = buttons.SingleOrDefault(button => button.name == "Confirm room");
        if (!content || (!Plant && !confirm)) return false;
        var ui = UnityEngine.Object.FindFirstObjectByType<ParkSharedInterface>();
        Require(SceneManager.GetActiveScene().name == "BridgeStereoFusion" && ui && !ui.controller &&
                UnityEngine.Object.FindFirstObjectByType<StereoYoloLocator>(),
            "Expected the existing Bridge capture and recognition entry.");
        CheckXrCamera();
        if (!Plant)
        {
            content.onClick.Invoke();
            Require(ui.Feedback.Contains("Confirm room") && SceneManager.GetActiveScene().name == "BridgeStereoFusion",
                "The saved Room button bypassed the room acknowledgement.");
            confirm.onClick.Invoke();
        }
        content.onClick.Invoke();
        bridgeContentRequested = true;
        transitions.Add(Plant ? "Saved Bridge Plant button routed into ParkPlant." :
            "Saved Bridge Room button required Confirm room, then routed into ParkRoom.");
        return false;
    }

    static void Initialize()
    {
        controller = UnityEngine.Object.FindFirstObjectByType<ParkController>();
        Require(controller && controller.scenario == (Plant ? ParkScenario.Plant : ParkScenario.Room), "Wrong saved scene controller.");
        receiver = controller.receiver as ParkStereoReceiver;
        Require(receiver && receiver.sender && receiver.transport && receiver.sender.FlipVerticallyBeforeEncode,
            "Expected saved room receiver and matching byte-row convention.");
        // Only the hardware loop is disabled. All observed positions arrive via Receive.
        if(Live) receiver.EditorReplayHead=ReplayHead;
        else receiver.enabled=false;
        receiver.discoveryMode = false;
        controller.simulation = false;
        receiver.RecognitionAccepted += _ => recognized++;
        if (FromBridge)
        {
            CheckXrCamera();
            var ui = UnityEngine.Object.FindFirstObjectByType<ParkSharedInterface>();
            Require(ui && ui.controller == controller && ui.receiver == receiver && ui.transport == receiver.transport,
                "ParkRoom lost the shared menu/receiver/transport binding.");
            var detectionPanel = Camera.main.transform.Find("Shared YOLO detection");
            Require(detectionPanel, "ParkRoom did not create the normal detection preview panel.");
            roomDetectionPanel = detectionPanel.gameObject;
            var transport = receiver.transport;
            if (Live) transport.LineReceived += ReceiveLive;
            else transport.LineReceived += receiver.Receive;
            transport.AutoConnect = false;
            transport.DisconnectSocket();
            SetTransportField(transport, "m_AutoReconnect", false);
            SetTransportField(transport, "m_Host", IPAddress.Loopback.ToString());
            if (Live)
            {
                SetTransportField(transport, "m_Port", 5005);
                livePhoto = new Texture2D(2,2,TextureFormat.RGB24,false);
                Require(livePhoto.LoadImage(File.ReadAllBytes(Plant?".codex-tmp/bridge-plant-live-picf.png":".codex-tmp/bridge-room-live-picf.png")) &&
                        livePhoto.width==640 && livePhoto.height==480, "Expected the calibrated colour frame.");
                // Match the hardware raw row order before the sender's normal vertical flip.
                var pixels = livePhoto.GetPixels32();
                var flipped = new Color32[pixels.Length];
                for (int row=0; row<480; row++)
                    Array.Copy(pixels,row*640,flipped,(479-row)*640,640);
                liveRgba=new byte[flipped.Length*4];
                for(int i=0;i<flipped.Length;i++){
                    var pixel=flipped[i];
                    liveRgba[4*i]=pixel.r;liveRgba[4*i+1]=pixel.g;
                    liveRgba[4*i+2]=pixel.b;liveRgba[4*i+3]=255;
                }
                livePhoto.SetPixels32(flipped);
                livePhoto.Apply();
                receiver.sender.SceneProfile=(byte)((int)controller.scenario+1);
                transitions.Add("The saved "+controller.scenario+" sender and transport connect to the live YOLO service.");
            }
            else
            {
                loopback = new TcpListener(IPAddress.Loopback, 0);
                loopback.Start(1);
                SetTransportField(transport, "m_Port", ((IPEndPoint)loopback.LocalEndpoint).Port);
            }
            transport.ConnectIfNeeded();
        }
        config = JsonUtility.FromJson<ReplayConfig>(File.ReadAllText(Path.Combine(Input, "input.json")));
        if (!Live)
            replies = Enumerable.Range(1, config.hostSeconds.Length)
                .Select(index => File.ReadAllText(Path.Combine(Input, $"reply-{index}.json"))).ToArray();
        var k = config.intrinsics;
        if(Live){
            liveLeft=File.ReadAllBytes(Path.Combine(Input,"left.gray"));
            liveRight=File.ReadAllBytes(Path.Combine(Input,"right.gray"));
            liveK.focalLength.X=k[0]; liveK.focalLength.Y=k[1];
            liveK.principalPoint.X=k[2]; liveK.principalPoint.Y=k[3];
            liveE.pose.Position.X=.03f;liveE.pose.Position.Y=.01f;
            liveE.pose.Orientation.X=1;
        } else {
            CalibratedParkReplayChecks.Set(receiver, "left", File.ReadAllBytes(Path.Combine(Input, "left.gray")));
            CalibratedParkReplayChecks.Set(receiver, "right", File.ReadAllBytes(Path.Combine(Input, "right.gray")));
            CalibratedParkReplayChecks.Set(receiver, "intrinsics", new Vector4(k[0], k[1], k[2], k[3]));
            CalibratedParkReplayChecks.Set(receiver, "baseline", config.baselineMetres);
            CalibratedParkReplayChecks.Set(receiver, "capturePose", ReplayHead);
            // Match the optical reflection fixture in StereoIntegrationChecks for the room and plant.
            var rotation = !Variants ? Quaternion.Euler(180,0,0) : Quaternion.identity;
            CalibratedParkReplayChecks.Set(receiver, "cameraPose", new Pose(new Vector3(.03f,.01f,0), rotation));
        }
        replyIndex = 1; // Cold request excluded; use the measured warm ages.
        if(Live && FromBridge)WarmBridgeCapture();
        started = nextReply = Time.unscaledTime;
        initialized = true;
    }

    static void SetTransportField(Perception.TcpClient transport, string name, object value)
    {
        var field = typeof(Perception.TcpClient).GetField(name,
            System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
        Require(field != null, "Transport test field missing: " + name);
        field.SetValue(transport, value);
    }

    static void PumpLiveRecognition(float now)
    {
        if (withholdingReplies || now < nextReply || !receiver.transport.IsConnected) return;
        if (liveWaiting)
        {
            Require(now-liveSentAt < (liveWarmed ? 1.5f : 8f), "The live detector did not answer the pending PICF frame.");
            return;
        }
        // Avoid starting a new location request just before synchronous GPU readback.
        if (PlantReadbackDue(now) || (!Plant && needsRoomWall && Time.unscaledTime>=readyAt)) return;
        long exposure=receiver.EditorExposureNs;
        if(exposure<=0)return;
        uint previous=receiver.sender.LastSentFrameId;
        sentRecognized=recognized;
        receiver.AcceptPair(liveRgba,liveLeft,liveRight,liveK,liveE,config.baselineMetres,exposure);
        if(receiver.sender.LastSentFrameId==previous)return;
        liveSentAt=now;
        liveWaiting=true;
        nextReply=now+.14f;
    }

    static void WarmBridgeCapture()
    {
        // Pay the first offscreen render and readback cost before any timed PICF request.
        var camera=Camera.main;
        var prior=camera.targetTexture;
        var active=RenderTexture.active;
        var surface=RenderTexture.GetTemporary(1024,1024,24);
        var probe=new Texture2D(1,1,TextureFormat.RGBA32,false);
        try{
            camera.targetTexture=surface;
            camera.Render();
            RenderTexture.active=surface;
            probe.ReadPixels(new Rect(0,0,1,1),0,0);
        }finally{
            camera.targetTexture=prior;
            RenderTexture.active=active;
            RenderTexture.ReleaseTemporary(surface);
            UnityEngine.Object.DestroyImmediate(probe);
        }
    }

    static bool PlantReadbackDue(float now)
    {
        // Stage 10's last capture has finished once we start reacquisition.
        return Plant && recoveryReplyCount<0 && Live && FromBridge && selectedByPinch && target && !target.Busy &&
               now>=readyAt && (shapeStage==10 || (shapeStage==0 && !pointFlower && spellIndex==0));
    }

    static void ReceiveLive(string raw)
    {
        var f=JsonUtility.FromJson<DetectionFrameMessage>(raw);
        var sender=receiver.sender;
        Require(liveWaiting && f.frame_id==sender.LastSentFrameId && f.timestamp==sender.LastSentTimestampMs &&
                f.scene==(Plant?"plant":"room") && f.status=="OK" && f.width==640 && f.height==480 &&
                raw.Contains("f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36"),
            "The live PICF response did not match the sent frame or detector.");
        liveWaiting=false;
        liveReplies.Add(raw);
        if (!liveWarmed)
        {
            liveWarmed=true;
            transitions.Add("First live reply processed by the saved receiver.");
        }
        transitions.Add(FormattableString.Invariant($"Pair {f.frame_id} {f.timestamp} {recognized-sentRecognized} {receiver.AcceptedResultAge:F4} {receiver.Status}"));
        if(!target && !receiver.Status.StartsWith("TRANSLATION_ONLY")){
            Require(receiver.Status.StartsWith("LOCATION_RESULT_STALE") || receiver.Status=="DETECTION_STALE","Unexpected startup status "+receiver.Status);
            return;
        }

        Require(f.detections.Length==(Plant?2:1) &&
                f.detections.All(d => d.class_name==(Plant?"PottedPlant":"chair")), "Unexpected live candidates.");
        // The calibrated fixture labels the right-hand pot as the selected subject.
        var id=f.detections.OrderByDescending(d => d.centerX).First().instance_id;
        if (target) Require(target.instanceId==id, "The live detector changed the selected candidate ID.");
        if (Plant && replyIndex==1) RecordPlantCandidates(f);
        var before=sentRecognized;
        Require(recognized==before+1, "A warm live reply was skipped by the saved receiver.");
        CheckRecognizedActor(id,before);
        replyIndex++;
    }

    static void PumpRecognition(float now)
    {
        if (Live)
        {
            PumpLiveRecognition(now);
            return;
        }
        if (pendingId != null)
        {
            if (recognized == recognizedBeforePending) return;
            CheckRecognizedActor(pendingId, recognizedBeforePending);
            pendingId = null;
        }
        if (withholdingReplies || now < nextReply) return;
        if (FromBridge && loopbackPeer == null)
        {
            if (!receiver.transport.IsConnected || !loopback.Pending()) return;
            loopbackPeer = loopback.AcceptTcpClient();
            loopbackPeer.NoDelay = true;
            loopbackPeer.SendTimeout = 500;
            transitions.Add("ParkRoom received original PICF lines through the saved TCP component over local loopback.");
        }
        Require(replyIndex < replies.Length, "Exhausted recorded PICF responses.");
        float age = config.hostSeconds[replyIndex];
        Require(age > 0 && age < receiver.maxAge, "A recorded reply missed the spatial freshness gate.");
        var reply = JsonUtility.FromJson<DetectionFrameMessage>(replies[replyIndex]);
        Require(reply.detections.Length == (Plant ? 2 : 1) &&
                reply.detections.All(d => d.class_name == (Plant ? "PottedPlant" : "chair")), "Unexpected routed candidates.");
        string id = Plant ? config.targetId : reply.detections[0].instance_id;
        Require(reply.detections.Count(d => d.instance_id == id) == 1, "Requested detector instance missing.");
        if (target) Require(target.instanceId == id, "Detection changed target ID within one replay session.");
        if (Plant && replyIndex == 1)
            RecordPlantCandidates(reply);
        int before = recognized;
        string raw = replies[replyIndex++];
        if (FromBridge)
        {
            CalibratedParkReplayChecks.Set(receiver, "waiting", true);
            CalibratedParkReplayChecks.Set(receiver, "expected", reply.frame_id);
            CalibratedParkReplayChecks.Set(receiver, "capturedAt", Time.realtimeSinceStartup-age);
            CalibratedParkReplayChecks.Set(receiver, "capturePoseValid", true);
            CalibratedParkReplayChecks.Set(receiver, "headTracked", true);
            pendingId = id;
            recognizedBeforePending = before;
            byte[] line = Encoding.UTF8.GetBytes(raw+"\n");
            loopbackPeer.GetStream().Write(line,0,line.Length);
        }
        else
        {
            CalibratedParkReplayChecks.Supply(receiver, raw, age);
            CheckRecognizedActor(id, before);
        }
        nextReply = now + .14f;
    }

    static void CheckRecognizedActor(string id, int before)
    {
        Require(receiver.Status.StartsWith("TRANSLATION_ONLY") && recognized == before + 1,
            "An actual replay frame failed to refresh the room observation: " + receiver.Status);
        if (!target)
            target = UnityEngine.Object.FindObjectsByType<ParkActor>(FindObjectsInactive.Include, FindObjectsSortMode.None)
                .SingleOrDefault(a => a.instanceId == id);
        Require(target && !target.virtualTarget, "The requested detector instance did not become a spatial actor.");
    }

    static void RecordPlantCandidates(DetectionFrameMessage reply)
    {
        var left = File.ReadAllBytes(Path.Combine(Input, "left.gray"));
        var right = File.ReadAllBytes(Path.Combine(Input, "right.gray"));
        foreach (var d in reply.detections)
        {
            int u=Mathf.RoundToInt((d.x1+d.x2)*.5f),v=Mathf.RoundToInt((d.y1+d.y2)*.5f);
            int sx=Mathf.Min(24,Mathf.FloorToInt((d.x2-d.x1)*.3f)-5),sy=Mathf.Min(16,Mathf.FloorToInt((d.y2-d.y1)*.3f)-4);
            var depth=StereoPatchMatcher.EstimateDepth(left,right,640,480,u,v,config.intrinsics[0],config.baselineMetres,sx,sy);
            transitions.Add(FormattableString.Invariant($"Plant candidate {d.instance_id}: confidence={d.confidence:R}, inliers={depth.acceptedSamples}/9, metres={depth.depthMeters:R}, quality={depth.confidence:R}, reason={depth.reason}."));
        }
    }

    static TabletopHandSample Hand(Vector4 fingers, float pinch, Vector3 offset)
    {
        var point = anchor + offset;
        return TabletopHandSample.Create(Time.unscaledTime, point - Vector3.up * .03f, point,
            point + Vector3.right * pinch, point - Vector3.forward * .04f, fingers, Vector3.right, pinch);
    }

    static void SelectAndCalibrate()
    {
        anchor = target.transform.position;
        Require(!controller.selected, "Recognition selected an actor without the user's gesture.");
        if (FromBridge)
            Require(roomDetectionPanel.activeInHierarchy, "The live detection preview was hidden before selection.");
        var point = new Vector4(.95f,.55f,.55f,.55f);
        Require(controller.ProcessHandSample(Hand(point,.02f,-Vector3.forward*.09f), true) == EditDimension.None &&
                controller.selected == target, "Point and pinch did not select the YOLO-tracked actor.");
        Require(target.ConfirmOrientation(20f), "Manual test orientation could not be confirmed.");
        Require(controller.RequestFit() && controller.ConfirmFit(anchor, true) &&
                controller.ConfirmFit(anchor + Vector3.up * (Plant ? .26f : .65f), true), "Manual test fit failed.");
        if (LiveRoomRain){
            Require(!target.confirmedPlane && !controller.Dispatch(ParkAction.Reward,anchor,true) &&
                target.Feedback.Contains("ceiling"),"D bypassed ceiling confirmation");
            CheckRainCleared();
            transitions.Add("Room D blocked before ceiling confirmation");
        }
        if (!Plant)
            Require(controller.RequestManualPlane() &&
                    controller.ConfirmManualPlane(target.visual.TransformPoint(Vector3.up*.9f), true), "Manual ceiling test anchor failed.");
        needsRoomWall = !Plant && !Variants;
        selectedByPinch = true;
        heldHand = Hand(Vector4.one*.95f,.08f,Vector3.up*.05f);
        readyAt = Time.unscaledTime + .3f;
        transitions.Add("Selected original detector instance " + target.instanceId +
            " by synthetic point/pinch after three stereo observations.");
    }

    static void CalibrateRoomWall()
    {
        var room = target.GetComponent<RoomMagicVisual>();
        CheckPassthroughRoom();
        var ceiling = target.environmentAnchor;
        Vector3 ceilingPosition = ceiling.position;
        Require(!controller.Dispatch(ParkAction.Awaken,anchor,true) &&
                !target.RoomWindowRequested && controller.InteractionStatus.Contains("Place window"),
            "Room B cast before the wall was marked.");
        var button = UnityEngine.Object.FindObjectsByType<Button>(FindObjectsInactive.Exclude, FindObjectsSortMode.None)
            .SingleOrDefault(item => item.name == "Place window");
        Require(button && button.interactable, "The selected Room did not expose the live wall placement button.");
        button.onClick.Invoke();
        Require(controller.PlaneConfirmationPending, "The wall button did not own the next two pinch edges.");
        Vector3 facing = Vector3.ProjectOnPlane(anchor-Camera.main.transform.position,Vector3.up);
        Quaternion wallFrame = facing.sqrMagnitude>.0001f ? Quaternion.LookRotation(facing) : target.transform.rotation;
        Vector3 right = wallFrame*Vector3.right;
        Vector3 center = anchor - right*.32f + wallFrame*Vector3.forward*.26f;
        Vector3 first = center-right*.20f;
        Vector3 second = center+right*.20f;
        var open = Vector4.one*.95f;
        controller.ProcessHandSample(Hand(open,.08f,first-anchor),true);
        controller.ProcessHandSample(Hand(open,.02f,first-anchor),true);
        controller.ProcessHandSample(Hand(open,.02f,second-anchor),true);
        Require(controller.PlaneConfirmationPending&&!target.RoomWindowWallPlaced&&!controller.LastMagicAccepted,
            "A held pinch placed or cast the window.");
        // Crossing the entry threshold alone must not create the second corner.
        controller.ProcessHandSample(Hand(open,.045f,second-anchor),true);
        controller.ProcessHandSample(Hand(open,.02f,second-anchor),true);
        Require(controller.PlaneConfirmationPending&&!target.RoomWindowWallPlaced,
            "Pinch jitter placed the second window corner.");
        controller.ProcessHandSample(default,false);
        controller.ProcessHandSample(Hand(open,.02f,second-anchor),true);
        Require(controller.PlaneConfirmationPending&&!target.RoomWindowWallPlaced,
            "Tracking recovery replayed a held window pinch.");
        controller.ProcessHandSample(Hand(open,.08f,second-anchor),true);
        controller.SetRightHandUiCapture(true);
        try { controller.ProcessHandSample(Hand(open,.02f,second-anchor),true); }
        finally { controller.SetRightHandUiCapture(false); }
        controller.ProcessHandSample(Hand(open,.02f,second-anchor),true);
        Require(controller.PlaneConfirmationPending&&!target.RoomWindowWallPlaced,
            "UI capture handed a closed pinch to wall placement.");
        Require(!controller.ConfirmManualPlane(first+.02f*right,true) &&
                !controller.ConfirmManualPlane(second+.2f*Vector3.up,true), "An invalid wall edge was accepted.");
        controller.ProcessHandSample(Hand(open,.08f,second-anchor),true);
        controller.ProcessHandSample(Hand(open,.02f,second-anchor),true);
        Require(target.RoomWindowWallPlaced&&!target.RoomWindowRequested&&!controller.PlaneConfirmationPending,
            "Two wall corner pinches did not place the window without casting it.");
        Require(target.environmentAnchor==ceiling&&ceiling.position==ceilingPosition&&target.confirmedPlane,
            "Wall placement moved or invalidated the ceiling anchor.");
        wallWindowPosition=room.Window.position;
        wallWindowRotation=room.Window.rotation;
        // Measure the rendered relief in the user-marked wall frame, not its transform scale.
        var relief=room.LandscapeRenderer.GetComponent<MeshFilter>().sharedMesh;
        var points=relief.vertices.Select(v=>room.LandscapeRenderer.transform.TransformPoint(v)).ToArray();
        var wallNormal=wallWindowRotation*Vector3.forward;
        float minX=points.Min(v=>Vector3.Dot(v-center,right));
        float maxX=points.Max(v=>Vector3.Dot(v-center,right));
        float clearance=points.Min(v=>Vector3.Dot(center-v,wallNormal));
        float baseY=points.Min(v=>v.y-center.y);
        Require(Mathf.Abs(minX+.20f)<.001f && Mathf.Abs(maxX-.20f)<.001f &&
                Mathf.Abs(baseY)<.001f && clearance>.002f,"Wall relief missed marks or crossed the wall");
        transitions.Add(FormattableString.Invariant($"Wall mesh left={minX:F5} right={maxX:F5} bottom={baseY:F5} clearance={clearance:F5}"));

        Require(Vector3.Distance(wallWindowPosition,center)>.016f&&
                Vector3.Distance(wallWindowPosition,center)<.020f, "The window was not offset just in front of the wall.");
        target.transform.position+=right*.06f;
        Require(room.Window.position==wallWindowPosition&&room.Window.rotation==wallWindowRotation,
            "The placed window followed a change in the recognized target pose.");
        target.transform.position=anchor;
        if (FromBridge)
        {
            Require(!roomDetectionPanel.activeInHierarchy, "The live detection preview still covered the selected Room.");
            transitions.Add("The live detection preview was visible before selection and yielded to the tracked room; Place window remained usable.");
            Capture("passthrough-idle.png");
        }
        needsRoomWall=false;
        readyAt=Time.unscaledTime+.3f;
        transitions.Add("The live Place window menu used two synthetic corner pinches and held world position during a target shift. The ceiling anchor was unchanged.");
    }

    static EditDimension PlannedSpell => Variants && roomVariant == RoomVariant.Portal && spellIndex < 2
        ? (spellIndex == 0 ? EditDimension.Agency : EditDimension.Appearance)
        : Spells[spellIndex];

    static void StartSpell(float now)
    {
        controller.ProcessMagicSample(default, false);
        var open = Vector4.one * .95f;
        var point = new Vector4(.95f,.55f,.55f,.55f);
        var near = Variants ? VariantGestureOffset(PlannedSpell) : Vector3.up * .05f;
        var samples = new List<TabletopHandSample> { Hand(open,.08f,near), Hand(open,.08f,near) };
        switch (PlannedSpell)
        {
            case EditDimension.Appearance:
                if (LiveRoomRain && recoveryReplyCount < 0 && recastStage == 0)
                {
                    // Long hold at the original contact depth, followed by a
                    // looser HCI tap that must not select or place a corner.
                    for (int n=0;n<18;n++) samples.Add(Hand(open,.02f,near));
                    samples.Add(Hand(open,.08f,near));
                    for (int n=0;n<5;n++) samples.Add(Hand(open,.045f,near));
                    samples.Add(Hand(open,.056f,near));
                }
                else
                {
                    for (int n=0;n<8;n++) samples.Add(Hand(open,.02f,near));
                    samples.Add(Hand(open,.08f,near));
                }
                break;
            case EditDimension.Agency:
                for (int n=0;n<=32;n++)
                {
                    float angle = n / 32f * Mathf.PI * 2;
                    samples.Add(Hand(point,.08f,near+new Vector3(Mathf.Cos(angle),Mathf.Sin(angle),0)*.04f));
                }
                break;
            case EditDimension.Rule:
                for (int n=1;n<=6;n++) samples.Add(Hand(open,.08f,near));
                break;
            case EditDimension.Deconstruction:
                int count = Mathf.CeilToInt(TabletopGestureRules.FistMinimumSeconds / HandStep) + 1;
                for (int n=0;n<count;n++) samples.Add(Hand(Vector4.one*.55f,.02f,near));
                samples.Add(Hand(open,.08f,near));
                break;
        }
        handTrace = samples.ToArray();
        handIndex = spellEvents = 0;
        nextHand = now;
    }

    static float swipeBegan;
    static void AdvanceHand(float now)
    {
        if (now < nextHand) return;
        var sample = handTrace[handIndex++];
        if (PlannedSpell == EditDimension.Rule && handIndex >= 2)
        {
            // Anchor to the initial neutral sample, then sweep at 1 m/s independent of render cadence.
            if (handIndex == 2) swipeBegan = now;
            var offset = handTrace[1].gesture.index - anchor;
            float travel = Mathf.Min(.174f, now - swipeBegan);
            sample = Hand(Vector4.one * .95f, .08f, offset + Vector3.right * travel);
            transitions.Add(FormattableString.Invariant($"Swipe seconds={now-swipeBegan:F6} meters={travel:F6}"));
        }
        sample.gesture.time = now;
        var outcome = SendHand(sample, now);
        if (PlannedSpell == EditDimension.Appearance && handTrace.Length == 27)
        {
            Require(controller.selected == target && !controller.PlaneConfirmationPending &&
                !controller.FitConfirmationPending, "Tap disturbed the selected wall target.");
            Require(outcome == (handIndex == handTrace.Length ? EditDimension.Appearance : EditDimension.None),
                "Long hold cast or loose pinch failed.");
            transitions.Add(FormattableString.Invariant($"TapProbe {handIndex} {now:R} {sample.gesture.pinch:R} {outcome}"));
        }
        heldHand = sample;
        if (outcome != EditDimension.None)
        {
            Require(outcome == PlannedSpell && controller.LastMagicAccepted, "Gesture rejected: " + controller.InteractionStatus);
            spellEvents++;
        }
        nextHand = now + HandStep;
        if (handIndex < handTrace.Length) return;
        Require(spellEvents == 1, "Expected exactly one shared gesture event: " + PlannedSpell);
        transitions.Add($"Accepted {PlannedSpell} once using {(Live?"live":"recorded")} frames through reply {replyIndex}.");
        handTrace = null;
        spellIndex++;
        if(LiveRoomRain && spellIndex==Spells.Length){
            rainStart=recastStage==0?now:-1;
            readyAt=now+2.65f;
            return;
        }
        readyAt = now + (Variants ? 1.2f : pointFlower ? 1.05f :
            Plant ? (spellIndex >= 3 ? 2.25f : 1.15f) : (spellIndex == 2 ? 2.65f : 1.05f));
    }

    static void SampleRoomView(float now)
    {
        double renderStart=EditorApplication.timeSinceStartup;
        var room=target.GetComponent<RoomMagicVisual>();
        var jelly=target.GetComponentInChildren<NaturalJellyfish>(true);
        float elapsed=now-readyAt+(spellIndex==2?2.65f:1.05f);
        float interval=spellIndex==2?.075f:.05f;
        if(elapsed<0 || elapsed>(spellIndex==2?2.1f:1f))return;
        string key=$"view-{spellIndex}-{Mathf.FloorToInt(elapsed/interval):D2}.png";
        if(stagedPhotoCaptures.ContainsKey(key))return;
        var cam=Camera.main;
        Require(Vector3.Distance(cam.transform.position,ReplayHead.position)<.001f &&
            Quaternion.Angle(cam.transform.rotation,ReplayHead.rotation)<.1f,"Room sample head drift");
        var active=RenderTexture.active;
        var prior=cam.targetTexture;
        var surface=RenderTexture.GetTemporary(640,640,24);
        var pixels=new Texture2D(640,640,TextureFormat.RGBA32,false);
        try {
            cam.targetTexture=surface;
            cam.aspect=1;
            UnityEngine.Object.FindFirstObjectByType<ParkSharedInterface>().PrepareRoomView(cam);
            double layoutEnd=EditorApplication.timeSinceStartup;
            cam.Render();
            double renderEnd=EditorApplication.timeSinceStartup;
            RenderTexture.active=surface;
            pixels.ReadPixels(new Rect(0,0,640,640),0,0,false);
            if(spellIndex==2){
                double readEnd=EditorApplication.timeSinceStartup;
                transitions.Add(FormattableString.Invariant($"LakeSample {key} {Time.unscaledDeltaTime*1000:F3} {(layoutEnd-renderStart)*1000:F3} {(renderEnd-layoutEnd)*1000:F3} {(readEnd-renderEnd)*1000:F3} {room.WindowProgress:F5}"));
            }
            stagedPhotoCaptures.Add(key,pixels);
            pixels=null;
            var transfer=room.PhotoTransfer;
            if(spellIndex==3)
                transitions.Add(FormattableString.Invariant($"LampSample {key} frameMs={Time.unscaledDeltaTime*1000:F2} readbackMs={(EditorApplication.timeSinceStartup-renderStart)*1000:F2} replies={recognized} tracked={target.tracked}"));
            transitions.Add(FormattableString.Invariant($"View {key} {elapsed:F4} {transfer.Stage} {transfer.Elapsed:F4} {transfer.LiveParticles} {room.WindowProgress:F4} {jelly.Visibility:F4}"));
        } finally {
            cam.targetTexture=prior;
            cam.ResetAspect();
            RenderTexture.active=active;
            RenderTexture.ReleaseTemporary(surface);
            if(pixels)UnityEngine.Object.DestroyImmediate(pixels);
        }
    }

    static void MaintainHand(float now)
    {
        if (now < nextHand) return;
        heldHand.gesture.time = now;
        Require(SendHand(heldHand, now) == EditDimension.None,
            "A stationary held hand repeated a spell.");
        if(FromBridge && !Live && !Plant && !Variants && spellIndex==4 && !withholdingReplies &&
           recoveryReplyCount<0 && target && target.RoomWindowRequested && target.RoomLampRequested){
            float age=now-(float)RainClock.GetValue(target);
            if(age>.1f && age<1.05f)CaptureRainView($"square-{Mathf.FloorToInt(age*10):D2}.png",age);
        }
        if(LiveRoomRain && rainStart>=0 && !withholdingReplies && recoveryReplyCount<0){
            float age=now-rainStart;
            if(age<2.65f)CaptureRainView($"rain-{Mathf.FloorToInt(age*12):D2}.png",age);
        }
        if(recastStage==0 && FromBridge && !Plant && !Variants && target && (spellIndex==2 || spellIndex==3))
            SampleRoomView(now);
        if(FromBridge && !Plant && !Variants && spellIndex==2 && target){
            var transfer=target.GetComponent<RoomPhotoTransfer>();
            if(transfer && transfer.Running && transfer.Stage=="held" && !capturedPalm){
                Require(Vector3.Distance(transfer.Focus,heldHand.gesture.palm+Vector3.up*.025f)<.002f,
                    "Gathered particles did not follow the current palm sample.");
                Capture("swan-lake-palm.png");capturedPalm=true;
            }else if(transfer && transfer.Running && transfer.Elapsed>1.33f && transfer.Elapsed<1.65f && !capturedRelease){
                Capture("swan-lake-release.png");capturedRelease=true;
            }
        }
        nextHand = now + HandStep;
    }

    static EditDimension SendHand(TabletopHandSample sample, float now)
    {
        if(Plant && Live && FromBridge && previousHand>=0 && spellIndex==0 && !pointFlower && shapeStage==0)
            transitions.Add(FormattableString.Invariant($"PlantSample {Time.frameCount} {replyIndex} {now-previousHand:R} {liveWaiting} {handIndex}"));
        if(Plant && Live && FromBridge && previousHand>=0)
            transitions.Add(FormattableString.Invariant($"PlantGap {Time.frameCount} {replyIndex} {now-previousHand:R} {shapeStage} {spellIndex} {(pointFlower ? 1 : 0)}"));
        if(Live && FromBridge && !Plant && !Variants && previousHand>=0 && spellIndex==Spells.Length)
            transitions.Add(FormattableString.Invariant($"RoomHand {Time.frameCount} {replyIndex} {now-previousHand:R} {withholdingReplies}"));
        if (previousHand >= 0 && now - previousHand > .1f)
            transitions.Add(FormattableString.Invariant($"Hand sample cadence gap {now-previousHand:R}s at room time {now-started:R}s, reply {replyIndex}."));
        previousHand = now;
        return controller.ProcessHandSample(sample, true);
    }

    static void CheckEffects()
    {
        var room = target.GetComponent<RoomMagicVisual>();
        var jelly = target.GetComponentInChildren<NaturalJellyfish>(true);
        transitions.Add(FormattableString.Invariant(
            $"Final effect state: style={target.RoomStyle}, window={target.RoomWindowRequested}/{(room ? room.WindowProgress : -1):R}, lamp={target.RoomLampRequested}/{(jelly ? jelly.Visibility : -1):R}, feedback={target.Feedback}."));
        Require(room && jelly && target.RoomStyle == 1 && target.RoomWindowRequested &&
                room.WindowProgress > .99f && target.RoomLampRequested && jelly.Visibility > .99f,
            "First three effects did not coexist on the recognized room.");
        Require(room.PhotoTransfer.Photo && room.PhotoTransfer.Photo==room.LandscapeRenderer.sharedMaterial.GetTexture("_BaseMap")
                && room.LandscapeRenderer.sharedMaterial.shader.name=="MagicMR/SwanLakeWindow"
                && room.LandscapeRenderer.sharedMaterial.shader.isSupported,
            "The photo particles and placed lake must use the same artwork.");
        if(FromBridge)Require(capturedPalm && capturedRelease,"Missing intermediate lake particles.");
        Capture("swan-lake-wall.png");
        if(FromBridge && Live){
            Capture("swan-lake-left.png");
            Capture("swan-lake-right.png");
        }
        if(FromBridge && !Live){
            CheckLampStroke(jelly);
            CheckLakeMotion(room.LandscapeRenderer);
            CaptureLakeFlight(room);
        }
        CheckPassthroughRoom();
        Require(target.RoomWindowWallPlaced && room.Window.position==wallWindowPosition &&
                room.Window.rotation==wallWindowRotation,
            "Room B changed the manually placed wall pose when opening.");
        var overlay = target.transform.Find("MR room style wash");
        var overlayMaterial = overlay ? overlay.GetComponent<MeshRenderer>().sharedMaterial : null;
        Require(overlay && overlay.gameObject.activeInHierarchy && overlayMaterial &&
                overlayMaterial.shader.isSupported && overlayMaterial.GetFloat("_Reveal") > .9f,
            "The physical Room style wash did not animate on the tracked target.");
        var pool = (List<Transform>)typeof(ParkActor).GetField("pool",
            System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).GetValue(target);
        Require(pool.Count == 32 && pool.Count(x => x.gameObject.activeSelf) == 24 && target.confirmedPlane,
            "Ceiling-gated reward pool was not active.");
        if(FromBridge && !Live)CaptureCandyRain(pool,jelly);
        if(FromBridge && !Live)CaptureStyleSwitch(room,overlay,overlayMaterial);
    }

    static void CaptureStyleSwitch(RoomMagicVisual room,Transform overlay,Material mat)
    {
        var go=new GameObject("Style sweep inspection");
        var camera=go.AddComponent<Camera>();
        camera.enabled=false;
        camera.transform.position=overlay.TransformPoint(new Vector3(0,-.65f,-1.13f));
        camera.transform.LookAt(overlay.position,overlay.up);
        camera.fieldOfView=55;
        camera.nearClipPlane=.01f;
        camera.clearFlags=CameraClearFlags.SolidColor;
        camera.backgroundColor=Color.clear;
        camera.cullingMask=1<<30;
        int layer=overlay.gameObject.layer;
        var prior=RenderTexture.active;
        var rt=RenderTexture.GetTemporary(480,360,24);
        try{
            camera.targetTexture=rt;
            overlay.gameObject.layer=30;
            room.SetStyle(0);
            Require(!overlay.gameObject.activeSelf && mat.GetFloat("_Reveal")==0,"Style reset failed");
            room.SetStyle(1);
            for(int n=1;n<=36;n++){
                if(n==13 || n==25){
                    room.SetStyle(n==13?2:1);
                    Require(mat.GetFloat("_Reveal")==1 && Mathf.Abs(mat.GetFloat("_CyberMix")-(n==13?0:1))<.001f,
                        "Style jumped on switch");
                }
                room.Step(.05f,true);
                float expected=Mathf.Clamp01(1-Mathf.Abs(n-24)/12f);
                Require(Mathf.Abs(mat.GetFloat("_CyberMix")-expected)<.001f && overlay.gameObject.activeInHierarchy &&
                    Mathf.Abs(mat.GetFloat("_Reveal")-Mathf.Min(1,n/11f))<.001f,"Style sweep interrupted");
                camera.Render();
                RenderTexture.active=rt;
                var tex=new Texture2D(rt.width,rt.height,TextureFormat.RGBA32,false);
                stagedPhotoCaptures.Add($"style-{n:D2}.png",tex);
                tex.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
                tex.Apply();
            }
            room.SetStyle(2);
            room.Step(.1f,true);
            float mix=mat.GetFloat("_CyberMix");
            room.SetStyle(1);
            Require(mix>0 && mix<1 && mat.GetFloat("_CyberMix")==mix,"Reversal jumped");
            room.Step(.1f,true);
            Require(mat.GetFloat("_CyberMix")<.001f,"Reversal incomplete");
            transitions.Add("Style 36 frames: reveal, cyber sweep, watercolor return and partial reversal passed");
        }
        finally{
            overlay.gameObject.layer=layer;
            camera.targetTexture=null;
            RenderTexture.active=prior;
            RenderTexture.ReleaseTemporary(rt);
            UnityEngine.Object.DestroyImmediate(go);
        }
    }

    static bool LiveRoomRain => Live && FromBridge && !Plant && !Variants;
    static float rainStart=-1;
    static int recastStage;
    static int repeatStages, lastRepeatFrame=-1;
    static void ObserveLakeRepeat()
    {
        var room=target.GetComponent<RoomMagicVisual>();
        var photo=room.PhotoTransfer;
        if(!photo.Running || lastRepeatFrame==Time.frameCount)return;
        lastRepeatFrame=Time.frameCount;
        Require(room.WindowProgress>.99f && room.Window.gameObject.activeSelf,
            "Lake vanished during repeat "+photo.Stage);
        int bit=photo.Stage=="photo"?1:photo.Stage=="gather"?2:photo.Stage=="held"?4:8;
        if((repeatStages&bit)==0){
            repeatStages|=bit;
            CaptureRainView($"repeat-{photo.Stage}.png",Time.unscaledTime-originalRainStart);
        }
        transitions.Add(FormattableString.Invariant($"LakeRepeat {Time.frameCount} {photo.Stage} {photo.Elapsed:R} {room.WindowProgress:R} {photo.LiveParticles} {room.Window.gameObject.activeSelf}"));
    }
    static float originalRainStart;
    static readonly System.Reflection.FieldInfo RainClock=typeof(ParkActor).GetField("particleStart",
        System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic);

    static int handBreakPass, breakReplies;
    static void CheckHandBreak(float now)
    {
        var room=target.GetComponent<RoomMagicVisual>();
        var photo=room.PhotoTransfer;
        var jelly=target.GetComponentInChildren<NaturalJellyfish>(true);
        Require(target.RoomStyle==1 && target.RoomWindowWallPlaced && target.confirmedPlane,
            "Hand interruption lost the style or either placement");
        MaintainHand(now);
        if(recastStage==9){
            string phase=handBreakPass==0?"gather":"release";
            // Perform plays the initial hand-to-target spell before starting the transfer.
            if(!photo.Running && target.Busy && now<readyAt)return;
            Require(photo.Running,"Missed interruption phase "+phase);
            if(photo.Stage!=phase || photo.Elapsed<(handBreakPass==0?.55f:1.34f))return;
            Require(photo.LiveParticles>0 && room.WindowProgress>.99f && jelly.Visibility>.99f,
                "Missing effects before hand loss");
            CaptureRainView($"break-{phase}.png",now-(float)RainClock.GetValue(target));
            transitions.Add(FormattableString.Invariant($"HandBreak {phase} {photo.Elapsed:R} {photo.LiveParticles} {recognized}"));
            breakReplies=recognized;
            controller.ProcessHandSample(default,false);
            recastStage=10;
            readyAt=now+1.1f;
        }
        if(recastStage==10){
            Require(!photo.Running && photo.LiveParticles==0 && !room.Window.gameObject.activeSelf &&
                !target.RoomWindowRequested && !target.RoomLampRequested && jelly.Visibility==0 &&
                target.RoomWindowWallPlaced && target.confirmedPlane && target.RoomStyle==1,
                "Hand loss retained active effects or reset placement");
            CheckRainCleared();
            if(now<readyAt || recognized<=breakReplies)return;
            CaptureRainView($"break-clear-{handBreakPass}.png",-1);
            transitions.Add($"HandClear {handBreakPass} {recognized} {photo.LiveParticles} {room.WindowProgress} {jelly.Visibility}");
            recastStage=11;spellIndex=1;StartSpell(now);return;
        }
        if(now<readyAt || target.Busy)return;
        Require(target.RoomWindowRequested && room.WindowProgress>.99f && !photo.Running &&
            target.RoomLampRequested==(spellIndex>=3) && (spellIndex>=3?jelly.Visibility>.99f:jelly.Visibility==0),
            "Unexpected effect after hand reacquisition");
        if(spellIndex<4){
            if(spellIndex==2)CheckRainCleared();
            else {
                var pool=(List<Transform>)typeof(ParkActor).GetField("pool",
                    System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(target);
                var active=pool.Where(p=>p.gameObject.activeSelf).ToArray();
                Require(active.Length==6 && active.All(p=>p.GetComponent<MeshFilter>().sharedMesh.name=="ParkFeedback_Mote"),
                    "Expected six lamp motes and no candy before fresh D");
                transitions.Add($"LampMotes {handBreakPass} {active.Length}");
            }
            StartSpell(now);return;
        }
        float clock=(float)RainClock.GetValue(target);
        Require(clock>originalRainStart,"Old candy clock restored");
        CaptureRainView($"break-recovered-{handBreakPass}.png",now-clock);
        transitions.Add(FormattableString.Invariant($"HandRecovered {handBreakPass} {recognized} {clock:R}"));
        if(++handBreakPass==2){withholdingReplies=true;return;}
        recastStage=9;spellIndex=1;StartSpell(now);
    }

    static void CheckRoomRecast(float now)
    {
        if(now<nextHand)return;
        MaintainHand(now);
        var room=target.GetComponent<RoomMagicVisual>();
        var jelly=target.GetComponentInChildren<NaturalJellyfish>(true);
        var pool=(List<Transform>)typeof(ParkActor).GetField("pool",
            System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance).GetValue(target);
        int candy=pool.Count(p=>p.gameObject.activeSelf && p.GetComponent<MeshFilter>().sharedMesh.name=="ParkFeedback_Candy");
        float clock=(float)RainClock.GetValue(target);
        transitions.Add(FormattableString.Invariant($"Recast {recastStage} {target.RoomStyle} {room.WindowProgress:F3} {jelly.Visibility:F3} {candy} {clock:R} {recognized}"));
        Require(target.RoomStyle==(recastStage<=5?2:1) && target.RoomWindowRequested && room.WindowProgress>.99f &&
            target.RoomLampRequested && jelly.Visibility>.99f && target.confirmedPlane &&
            room.Window.position==wallWindowPosition && room.Window.rotation==wallWindowRotation,
            "Room recast changed an unrelated effect or placement at "+recastStage);
        if(recastStage==2)Require(repeatStages==15,"Missing a repeat transfer phase");
        if(recastStage==7)CheckRainCleared();
        else Require(candy==24 && (recastStage==8 ? clock>originalRainStart : clock==originalRainStart),
            "Candy stopped or restarted at recast stage "+recastStage);
        CaptureRainView($"recast-{recastStage}.png",recastStage==7?-1:now-clock);
        if(recastStage==8){recastStage=9;spellIndex=1;StartSpell(now);return;}
        recastStage++;
        if(recastStage<=3 || recastStage==8){
            spellIndex=recastStage==8?3:recastStage-1;
            StartSpell(now);
        }else{
            Require(controller.Dispatch(ParkAction.Undo,target.InteractionCenter,true),"Room undo rejected");
            if(recastStage==7)CheckRainCleared();
            else {
                Require((float)RainClock.GetValue(target)==originalRainStart &&
                    pool.Take(24).All(p=>p.gameObject.activeSelf) && pool.Take(24).Count(p=>p.lossyScale.x>.01f)>=16,
                    "Undo hid the rain for a frame");
                CaptureRainView($"instant-{recastStage}.png",now-originalRainStart);
            }
            readyAt=now+.75f;
        }
    }
    static void CaptureRainView(string key,float age)
    {
        if(stagedPhotoCaptures.ContainsKey(key))return;
        var camera=Camera.main;
        var prior=camera.targetTexture;
        var active=RenderTexture.active;
        var rt=RenderTexture.GetTemporary(640,640,24);
        var pixels=new Texture2D(640,640,TextureFormat.RGBA32,false);
        try{
            camera.targetTexture=rt;
            camera.aspect=1;
            var pool=(List<Transform>)typeof(ParkActor).GetField("pool",
                System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance).GetValue(target);
            int visible=0;
            if(age>=0){
                Require(target.tracked && target.confirmedPlane && target.environmentAnchor,"Candy lost ceiling");
                for(int i=0;i<24;i++){
                    var piece=pool[i];
                    // The same pool carries six transient sparks while D winds up.
                    if(!piece.gameObject.activeSelf ||
                        piece.GetComponent<MeshFilter>().sharedMesh.name!="ParkFeedback_Candy")continue;
                    float drop=target.environmentAnchor.position.y-piece.position.y;
                    var v=camera.WorldToViewportPoint(piece.position);
                    float width=Mathf.Abs(piece.lossyScale.x);
                    Require(drop>.019f && drop<.31f && v.z>camera.nearClipPlane,"Candy outside ceiling band");
                    if(width>.01f && v.x>0 && v.x<1 && v.y>0 && v.y<1)visible++;
                    transitions.Add(FormattableString.Invariant($"Sweet {key} {i} {v.x:F5} {v.y:F5} {drop:F5} {width:F5}"));
                }
            }else CheckRainCleared();
            UnityEngine.Object.FindFirstObjectByType<ParkSharedInterface>().PrepareRoomView(camera);
            camera.Render();
            RenderTexture.active=rt;
            pixels.ReadPixels(new Rect(0,0,640,640),0,0,false);
            if(key.StartsWith("square-")){
                float margin=.5f-PanelExtent(camera);
                Require(margin>.01f,"Clipped square-view menu");
                transitions.Add(FormattableString.Invariant($"SquareMargin {key} {margin:F5}"));
            }
            stagedPhotoCaptures.Add(key,pixels);
            pixels=null;
            transitions.Add(FormattableString.Invariant($"RainView {key} {age:F4} {visible} {recognized}"));
        }finally{
            camera.targetTexture=prior;
            camera.ResetAspect();
            RenderTexture.active=active;
            RenderTexture.ReleaseTemporary(rt);
            if(pixels)UnityEngine.Object.DestroyImmediate(pixels);
        }
    }

    static void CheckRainCleared()
    {
        var pool=(List<Transform>)typeof(ParkActor).GetField("pool",
            System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance).GetValue(target);
        Require(pool.Count==32 && pool.All(p=>p&&!p.gameObject.activeSelf),"Expired candy still active");
    }

    static void CaptureCandyRain(List<Transform> pool,NaturalJellyfish jelly)
    {
        const System.Reflection.BindingFlags flags=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance;
        var pose=typeof(ParkActor).GetMethod("PoseCandy",flags);
        var swim=typeof(ParkActor).GetMethod("StepRoomJellyfish",flags);
        var pieces=pool.Take(24).ToArray();
        var nodes=pieces.Concat(new[]{jelly.Surface.transform}).ToArray();
        var layers=nodes.Select(p=>p.gameObject.layer).ToArray();
        var held=pieces.Select(p=>(p.position,p.rotation,p.localScale)).ToArray();
        var ceiling=target.environmentAnchor;
        var origin=ceiling.position;
        var right=Vector3.ProjectOnPlane(target.transform.right,Vector3.up).normalized;
        var forward=Vector3.Cross(right,Vector3.up);
        var go=new GameObject("Ceiling rain inspection");
        var camera=go.AddComponent<Camera>();
        camera.enabled=false;
        camera.transform.position=origin-forward*.96f-Vector3.up*.36f;
        camera.transform.LookAt(origin-Vector3.up*.36f,Vector3.up);
        camera.fieldOfView=47;
        camera.nearClipPlane=.01f;
        camera.clearFlags=CameraClearFlags.SolidColor;
        camera.backgroundColor=Color.clear;
        camera.cullingMask=1<<30;
        var prior=RenderTexture.active;
        var rt=RenderTexture.GetTemporary(576,600,24);
        int wraps=0,peak=0;
        var last=new float[24];
        var centers=new Vector3[24];
        try{
            camera.targetTexture=rt;
            foreach(var p in nodes)p.gameObject.layer=30;
            for(int n=0;n<=48;n++){
                float age=n*.05f;
                swim.Invoke(target,new object[]{0f,age});
                int visible=0;
                for(int i=0;i<24;i++){
                    var p=pieces[i];
                    pose.Invoke(target,new object[]{p,i,age});
                    var delta=p.position-origin;
                    float fall=-delta.y;
                    float width=p.lossyScale.x;
                    Require(fall>.019f && fall<.31f && Mathf.Abs(Vector3.Dot(right,delta))>.15f,
                        "Candy left the ceiling bounds or crossed the central lane");
                    Require(width<=.0491f && width>=0,"Candy world size outside bounds");
                    if(width>.001f)visible++;
                    if(fall<last[i]-.01f){
                        Require(width<.025f,"Candy reappeared at full size");
                        wraps++;
                    }
                    last[i]=fall;
                }
                int close=0,large=0;
                for(int i=0;i<24;i++){
                    if(pieces[i].lossyScale.x<.03f)continue;
                    large++;
                    centers[i]=camera.WorldToScreenPoint(pieces[i].position);
                    for(int j=0;j<i;j++)
                        if(pieces[j].lossyScale.x>=.03f && Vector2.Distance(centers[i],centers[j])<21)close++;
                }
                transitions.Add($"RainSpacing {n} {large} {close}");
                if(n==0)Require(visible==0,"Rain started mid-fall");
                peak=Mathf.Max(peak,visible);
                if(n==0)continue;
                camera.Render();
                RenderTexture.active=rt;
                var tex=new Texture2D(rt.width,rt.height,TextureFormat.RGBA32,false);
                stagedPhotoCaptures.Add($"candy-{n:D2}.png",tex);
                tex.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
                tex.Apply();
            }
            Require(peak>=20 && wraps>=16,"Not enough sustained rain");
            transitions.Add($"Candy 48 frames: peak={peak}, returns={wraps}, ceiling={origin}");
        }
        finally{
            for(int i=0;i<nodes.Length;i++)nodes[i].gameObject.layer=layers[i];
            for(int i=0;i<24;i++){
                pieces[i].SetPositionAndRotation(held[i].position,held[i].rotation);
                pieces[i].localScale=held[i].localScale;
            }
            swim.Invoke(target,new object[]{0f,Time.unscaledTime});
            camera.targetTexture=null;
            RenderTexture.active=prior;
            RenderTexture.ReleaseTemporary(rt);
            UnityEngine.Object.DestroyImmediate(go);
        }
    }

    static void CheckPlantBeforeNextSpell()
    {
        if (spellIndex == 1)
        {
            var highlight=target.visual.parent.Find("Selected virtual target highlight");
            Require(highlight && highlight.gameObject.activeInHierarchy && !target.PlantBloomVisible,
                "A did not retain the selected plant highlight.");
        }
        if (spellIndex == 2)
        {
            var audio=target.GetComponent<AudioSource>();
            Require(target.PlantVoiceActive && audio && audio.clip && audio.clip.channels==1 && maximumMouth>.05f,
                "B did not run the original audio and mouth envelope.");
            transitions.Add(FormattableString.Invariant($"B voice active; observed mouth amplitude {maximumMouth:R}."));
        }
        if (spellIndex == 3)
        {
            Require(Mathf.Abs(target.growthTime-1f)<.001f, "C did not reach the grown state.");
            transitions.Add("C reached the grown state on the selected plant.");
        }
    }

    static void CheckPlantCleared()
    {
        var speech=target.GetComponentsInChildren<TextMesh>(true).Single(t=>t.name=="Virtual plant dialogue");
        var audio=target.GetComponent<AudioSource>();
        Require(!speech.gameObject.activeInHierarchy && !target.PlantBloomVisible && !target.PlantVoiceActive &&
                target.PlantVoiceMouth==0 && !audio.clip && Mathf.Abs(target.growthTime-.45f)<.001f &&
                target.sizeConfirmed && target.orientationConfirmed,
            "D did not clear plant effects while preserving manual placement.");
        transitions.Add("D cleared plant effects, restored base growth and kept fit/orientation.");
    }

    static void BeginPointFlower(float now)
    {
        plantUi=UnityEngine.Object.FindFirstObjectByType<ParkSharedInterface>();
        Require(plantUi, "Saved shared UI is missing.");
        plantUi.Command("Particle flower");
        pointFlower=target.PointFlower;
        Require(target.PointFlowerMode && pointFlower && pointFlower.Active && controller.selected==target,
            "Original menu did not enable the point flower on the same recognized plant.");
        transitions.Add("Shared menu opened Particle flower on the same detector instance.");
        CheckPointFlowerBrush();
        spellIndex=0;
        readyAt=Time.unscaledTime+.2f;
    }

    static void CheckPointFlowerBrush()
    {
        var root=target.visual.Find("Owned finite point flower");
        Require(root,"Tracked plant did not create its point cloud.");
        var cloud=root.GetComponent<ParticleSystem>();
        var points=pointFlower.CurrentPoints;
        var tip=points.Where(point=>Vector3.Distance(root.TransformPoint(point),root.position)<.18f)
                      .OrderByDescending(point=>point.y).First();
        Vector3 offset=root.TransformPoint(tip)-anchor;
        Require(tip.y>0,"The test could not reach a point on the flower crown.");
        var hand=Hand(Vector4.one*.95f,.08f,offset);
        Capture("point-flower-brush-rest.png");
        for(int i=0;i<2;i++)
            Require(controller.ProcessMagicSample(hand,true)==EditDimension.None&&!controller.LastMagicAccepted,
                "A stationary fingertip cast a spell.");
        pointFlower.Step(.10f);
        var particles=new ParticleSystem.Particle[PointFlowerMorph.PointBudget];
        Require(cloud.GetParticles(particles)==particles.Length,"Fingertip changed the point budget.");
        float maximum=0;
        int moved=0;
        for(int i=0;i<points.Length;i++)
        {
            float delta=Vector3.Distance(points[i],particles[i].position);
            if(delta>.0001f)moved++;
            if(Vector3.Distance(points[i],tip)>=.08f)
                Require(delta<.0001f,"Fingertip changed a distant point.");
            maximum=Mathf.Max(maximum,delta);
        }
        Require(moved>0&&moved<particles.Length&&maximum>.008f&&maximum<=.0351f,
            "The fingertip did not produce a bounded local displacement.");
        Capture("point-flower-brush-active.png");
        for(int i=0;i<4;i++)pointFlower.Step(.10f);
        cloud.GetParticles(particles);
        Require(points.Select((p,i)=>Vector3.Distance(p,particles[i].position)).Max()<.0001f,
            "Point displacement did not relax after hand samples stopped.");
        var far=Hand(Vector4.one*.95f,.08f,root.position-anchor+Vector3.forward*.5f);
        controller.ProcessMagicSample(far,true);
        pointFlower.Step(.10f);
        cloud.GetParticles(particles);
        Require(points.Select((p,i)=>Vector3.Distance(p,particles[i].position)).Max()<.0001f,
            "An out-of-range fingertip changed the flower.");
        transitions.Add(FormattableString.Invariant(
            $"A stationary fingertip at the crown displaced {moved} of {particles.Length} particles, maximum {maximum:R} local units; stopped hand samples restored the points and out-of-range motion left them still."));
    }

    static void CheckPointFlower()
    {
        Require(target.PointFlowerMode && pointFlower.LivePoints==PointFlowerMorph.PointBudget &&
                pointFlower.OwnedMaterialCount==1, "Point flower ownership or count changed.");
        if (spellIndex >= 1) Require(pointFlower.Palette==1,"A did not change the point palette.");
        if (spellIndex >= 2) Require(pointFlower.Alive,"B did not enable breathing.");
        if (spellIndex >= 3)
            Require(pointFlower.Shape==1 && pointFlower.Transition>=.999f &&
                    pointFlower.CurrentPoints.All(p=>Mathf.Abs(p.magnitude-.105f)<.0002f),
                "C did not form the sphere on the recognized plant.");
        if (spellIndex == 4)
        {
            Require(pointFlower.Status.Contains("scatters and regroups") && pointFlower.BurstRemaining==0,
                "D did not complete scatter/regroup.");
            if(Live && FromBridge)
            {
                Require(stagedPhotoCaptures.ContainsKey("scatter.png") && stagedPhotoCaptures.ContainsKey("return.png"),
                    "Missing mid-burst main camera evidence.");
                var cloud=target.visual.Find("Owned finite point flower").GetComponent<ParticleSystem>();
                var particles=new ParticleSystem.Particle[PointFlowerMorph.PointBudget];
                Require(cloud.GetParticles(particles)==particles.Length,"D lost particles.");
                for(int i=0;i<particles.Length;i++)
                    Require((particles[i].position-pointFlower.CurrentPoints[i]).sqrMagnitude<1e-8f,
                        "D left a residual particle displacement.");
                transitions.Add("All 2048 rendered particles regrouped on the sphere.");
            }
        }
    }

    static void FinishPlantPass()
    {
        plantUi.Command("Plant effects");
        Require(!target.PointFlowerMode && !pointFlower.Active && controller.selected==target,
            "Original menu did not restore default Plant on the same instance.");
        transitions.Add($"{recognized} {(Live?"live":"recorded")} real PICF replies maintained the selected instance.");
        withholdingReplies=true;
    }

    static int shapeStage;
    static int flowerCaptureFrame=-1;
    static int plantClearedFrame=-1, brushReferenceFrame=-1;
    static ParticleSystem.Particle[] brushReference;
    const int BrushFrames=36;
    static readonly string[] shapeNames={"flower","sphere","cube","ring"};
    static ParticleSystem.Particle[] beforeBurst;

    // Extend the gesture pass with timed production controller commands on the same tracked pot.
    static void CheckOtherShapes(float now)
    {
        int shape=(2+(shapeStage-1)/3)%4;
        string label=shapeNames[shape];
        var cloud=target.visual.Find("Owned finite point flower").GetComponent<ParticleSystem>();
        var sample=new ParticleSystem.Particle[PointFlowerMorph.PointBudget];
        Require(cloud.GetParticles(sample)==sample.Length && pointFlower.OwnedMaterialCount==1 &&
            pointFlower.Alive && pointFlower.Palette==1,"Point ownership, breathing or palette changed.");
        switch((shapeStage-1)%3)
        {
            case 0:
                Require(controller.Dispatch(ParkAction.Wind,anchor,true),"Shape switch rejected: "+target.Feedback);
                readyAt=now+.96f;
                break;
            case 1:
                Require(pointFlower.Shape==shape && pointFlower.Transition==1,"Shape transition unfinished: "+label);
                beforeBurst=sample;
                CapturePlantMain(label+"-rest.png");
                Require(controller.Dispatch(ParkAction.Reward,anchor,true),"Burst rejected: "+target.Feedback);
                readyAt=now+.48f;
                break;
            case 2:
                Require(pointFlower.BurstRemaining>0 && pointFlower.BurstRemaining<.65f,"Missed burst peak.");
                int moved=sample.Where((p,i)=>(p.position-beforeBurst[i].position).magnitude>.04f).Count();
                Require(moved>sample.Length/2,"Too few displaced particles.");
                CapturePlantMain(label+"-burst.png");
                Require(controller.Dispatch(ParkAction.Undo,anchor,true),"Mid-burst undo rejected: "+target.Feedback);
                transitions.Add($"{label}: {moved} points moved over 4 cm in local coordinates. Mid-burst Undo accepted.");
                readyAt=now+.96f;
                break;
        }
        shapeStage++;
    }

    static void VerifyShapeUndo()
    {
        int shape=(1+(shapeStage-1)/3)%4;
        var cloud=target.visual.Find("Owned finite point flower").GetComponent<ParticleSystem>();
        var sample=new ParticleSystem.Particle[PointFlowerMorph.PointBudget];
        Require(cloud.GetParticles(sample)==sample.Length && pointFlower.Shape==shape && pointFlower.Transition==1 &&
            pointFlower.BurstRemaining==0 && pointFlower.Alive && pointFlower.Palette==1,"Undo state mismatch.");
        for(int i=0;i<sample.Length;i++)
            Require((sample[i].position-beforeBurst[i].position).sqrMagnitude<1e-8f &&
                sample[i].startColor.Equals(beforeBurst[i].startColor) && sample[i].startSize==beforeBurst[i].startSize,
                "Particle position, color or size drift after undo.");
        CapturePlantMain(shapeNames[shape]+"-undo.png");
        transitions.Add(shapeNames[shape]+": all 2048 positions, colors and sizes restored.");
        CheckFlowerMotion(cloud,sample,shapeNames[shape]);
    }

    static void ReadCrop(string key,RenderTexture source,Rect crop)
    {
        RenderTexture.active=source;
        var tex=new Texture2D((int)crop.width,(int)crop.height,TextureFormat.RGBA32,false);
        stagedPhotoCaptures.Add(key,tex);
        tex.ReadPixels(crop,0,0,false);
    }

    static void StageFlowerCrop(string key,RenderTexture source,Rect crop)
    {
        if(!deferCrops){ReadCrop(key,source,crop);return;}
        // Copy before the next camera render. ReadPixels uses a bottom-left origin.
        Require(flowerCrops.Count<97 && !flowerCrops.ContainsKey(key),"Unexpected flower crop");
        var tile=RenderTexture.GetTemporary(320,320,0,source.format);
        flowerCrops.Add(key,tile);
        Graphics.CopyTexture(source,0,0,(int)crop.x,(int)crop.y,320,320,tile,0,0,0,0);
    }

    static void CheckFlowerMotion(ParticleSystem cloud,ParticleSystem.Particle[] sample,string label)
    {
        var timer=System.Diagnostics.Stopwatch.StartNew();
        var node=cloud.transform;
        var start=node.localRotation;
        Require(pointFlower.TryAction(ParkAction.Awaken),"Cannot pause flower");
        pointFlower.Step(0);
        Require(Quaternion.Angle(start,node.localRotation)<.1f,"Pause snapped heading");
        for(int i=0;i<5;i++)pointFlower.Step(.05f);
        var held=node.localRotation;
        for(int i=0;i<10;i++)pointFlower.Step(.1f);
        Require(Quaternion.Angle(held,node.localRotation)<.1f && node.localScale==Vector3.one,"Rest drifted");
        Require(pointFlower.TryAction(ParkAction.Awaken),"Cannot resume flower");
        pointFlower.Step(.05f);
        Require(Quaternion.Angle(held,node.localRotation)<.25f,"Resume snapped heading");
        Require(pointFlower.TryAction(ParkAction.Reward),"Cannot scatter flower");
        var camera=Camera.main;
        var prior=camera.targetTexture;
        var active=RenderTexture.active;
        var surface=RenderTexture.GetTemporary(1024,1024,24);
        float peak=0,landing=0;
        try{
            camera.targetTexture=surface;
            camera.aspect=1;
            var center=camera.WorldToScreenPoint(node.position);
            var crop=new Rect(Mathf.Clamp(Mathf.Round(center.x)-160,0,704),
                              Mathf.Clamp(Mathf.Round(center.y)-128,0,704),320,320);
            for(int n=0;n<=19;n++){
                pointFlower.Step(n==0?0:.05f);
                Require(cloud.GetParticles(sample)==sample.Length,"Lost particles");
                float spread=0;
                for(int i=0;i<sample.Length;i++){
                    spread=Mathf.Max(spread,Vector3.Distance(sample[i].position,beforeBurst[i].position));
                    if(n==19)Require(sample[i].startColor.Equals(beforeBurst[i].startColor) &&
                        sample[i].startSize==beforeBurst[i].startSize,"Regroup appearance drift");
                }
                if(n==9)peak=spread;
                if(n==17)landing=spread;
                if(n==19)Require(spread<.0001f && pointFlower.BurstRemaining==0,"Regroup drift");
                camera.Render();
                StageFlowerCrop($"{label}-flow-{n:D2}.png",surface,crop);
            }
            Require(peak>.12f && landing<.03f && Quaternion.Angle(held,node.localRotation)>12,"Motion envelope failed");
            transitions.Add($"{label} paused, resumed and regrouped 2048 points. Peak {peak:F4}, landing {landing:F4}");
            if(label=="flower")flowerCaptureFrame=Time.frameCount;
            transitions.Add(FormattableString.Invariant($"CaptureBatch {label} {deferCrops} {timer.Elapsed.TotalMilliseconds:F3} {replyIndex}"));
        }finally{
            camera.targetTexture=prior;
            camera.ResetAspect();
            RenderTexture.active=active;
            RenderTexture.ReleaseTemporary(surface);
        }
    }

    static void CaptureBrushAfterHand(float now)
    {
        // Each deterministic pass starts from ResetCloud, so normal hand updates can run between them.
        if(Time.frameCount<=Mathf.Max(flowerCaptureFrame,brushReferenceFrame) || now<nextHand)return;
        float gap=now-previousHand;
        MaintainHand(now);
        Require(previousHand==now && target.PointFlowerMode && pointFlower.Shape==0 &&
            pointFlower.Transition==1 && pointFlower.BurstRemaining==0 &&
            pointFlower.OwnedMaterialCount==1,"Lost flower between captures");
        var timer=System.Diagnostics.Stopwatch.StartNew();
        var cloud=target.visual.Find("Owned finite point flower").GetComponent<ParticleSystem>();
        if(brushReference==null){
            brushReference=new ParticleSystem.Particle[BrushFrames*PointFlowerMorph.PointBudget];
            pointFlower.ResetCloud();
            var baseline=new ParticleSystem.Particle[PointFlowerMorph.PointBudget];
            for(int n=0;n<BrushFrames;n++){
                BrushAction(n);
                pointFlower.Step(.05f);
                Require(cloud.GetParticles(baseline)==PointFlowerMorph.PointBudget,"Reference particle loss");
                Array.Copy(baseline,0,brushReference,n*PointFlowerMorph.PointBudget,PointFlowerMorph.PointBudget);
            }
            pointFlower.ResetCloud();
            brushReferenceFrame=Time.frameCount;
            transitions.Add(FormattableString.Invariant($"BrushReference {brushReferenceFrame} {timer.Elapsed.TotalMilliseconds:F3} {replyIndex}"));
            return;
        }
        var camera=Camera.main;
        var prior=camera.targetTexture;
        var active=RenderTexture.active;
        var surface=RenderTexture.GetTemporary(1024,1024,24);
        try{
            camera.targetTexture=surface;
            camera.aspect=1;
            var center=camera.WorldToScreenPoint(cloud.transform.position);
            var crop=new Rect(Mathf.Clamp(Mathf.Round(center.x)-160,0,704),
                              Mathf.Clamp(Mathf.Round(center.y)-128,0,704),320,320);
            CheckMovingBrush(cloud,new ParticleSystem.Particle[PointFlowerMorph.PointBudget],camera,surface,crop);
            transitions.Add(FormattableString.Invariant($"CaptureBatch brush {deferCrops} {timer.Elapsed.TotalMilliseconds:F3} {replyIndex}"));
            transitions.Add(FormattableString.Invariant($"BrushHand {flowerCaptureFrame} {Time.frameCount} {gap:R}"));
        }finally{
            camera.targetTexture=prior;
            camera.ResetAspect();
            RenderTexture.active=active;
            RenderTexture.ReleaseTemporary(surface);
        }
        brushReference=null;
        flowerCaptureFrame=brushReferenceFrame=-1;
        FinishPlantPass();
    }

    static void BrushAction(int n)
    {
        if(n==3 || n==12)Require(pointFlower.TryAction(ParkAction.Wind),"Morph rejected");
        if(n==7)Require(pointFlower.TryAction(ParkAction.Reward),"Scatter rejected");
    }

    static void CheckMovingBrush(ParticleSystem cloud,ParticleSystem.Particle[] sample,
        Camera camera,RenderTexture surface,Rect crop)
    {
        pointFlower.ResetCloud();
        var node=cloud.transform;
        var contact=pointFlower.CurrentPoints[0];
        for(int i=0;i<4;i++){
            pointFlower.ObserveHand(node.TransformPoint(contact));
            pointFlower.Step(.05f);
        }
        Require(cloud.GetParticles(sample)==sample.Length &&
            Vector3.Distance(sample[0].position,contact)<.0001f && sample[0].startSize>.009f,
            "Centered brush must glow without kicking the particle upwards.");
        float jump=0;
        var last=sample[0].position;
        for(int i=-4;i<=4;i++){
            pointFlower.ObserveHand(node.TransformPoint(contact+Vector3.right*(i*.0005f)));
            pointFlower.Step(.025f);
            cloud.GetParticles(sample);
            jump=Mathf.Max(jump,Vector3.Distance(last,sample[0].position));
            last=sample[0].position;
        }
        Require(jump<.004f && last.x<contact.x,"Brush crossing discontinuity");

        int touchedFrames=0,overlap=0,lit=0;
        float maximum=0;
        pointFlower.ResetCloud();
        for(int n=0;n<BrushFrames;n++){
            BrushAction(n);
            if(n<26){
                var tip=new Vector3(.075f*Mathf.Sin((n-4)*.3f),.08f+.052f*Mathf.Sin((n-7)*.18f),.02f);
                pointFlower.ObserveHand(node.TransformPoint(tip));
            }
            pointFlower.Step(.05f);
            Require(cloud.GetParticles(sample)==sample.Length,"Brush particle loss");
            int moved=0;
            for(int i=0;i<sample.Length;i++){
                var rest=brushReference[n*sample.Length+i];
                float distance=Vector3.Distance(sample[i].position,rest.position);
                Require(distance<=.0351f,"Brush exceeded displacement limit");
                maximum=Mathf.Max(maximum,distance);
                if(distance>.0001f)moved++;
                if(sample[i].startSize>rest.startSize)lit++;
                if(n>=33)Require(distance<.0001f && sample[i].startSize==rest.startSize &&
                    sample[i].startColor.Equals(rest.startColor),"Stopped brush left a residual");
            }
            if(moved>0){
                touchedFrames++;
                if(pointFlower.BurstRemaining>0 && pointFlower.Transition<1)overlap++;
            }
            camera.Render();
            StageFlowerCrop($"brush-{n:D2}.png",surface,crop);
        }
        Require(pointFlower.Shape==2 && pointFlower.Transition==1 && pointFlower.BurstRemaining==0 &&
            maximum>.01f && lit>0 && overlap>=5 && touchedFrames>=15,"Insufficient brush overlap");
        transitions.Add($"Moving brush: jump={jump:F5}, maximum={maximum:F5}, touched={touchedFrames}, overlap={overlap}, lit={lit}, restored=2048");
    }

    static void CheckXrCamera()
    {
        var scene = SceneManager.GetActiveScene();
        var camera = Camera.main;
        var origin = camera ? camera.GetComponentInParent<XROrigin>() : null;
        Require(camera && camera.isActiveAndEnabled && camera.gameObject.scene == scene &&
                origin && origin.isActiveAndEnabled && origin.Camera == camera,
            scene.name + " did not render through its own XR Origin camera.");
        var settings = camera.GetComponent<UniversalAdditionalCameraData>();
        Require(!camera.orthographic && camera.stereoTargetEye == StereoTargetEyeMask.Both && settings &&
                settings.allowXRRendering && settings.renderType == CameraRenderType.Base && settings.cameraStack.Count == 0,
            scene.name + " lost its perspective, both-eye XR routing or base camera ownership.");
        Require(camera.clearFlags == CameraClearFlags.SolidColor && camera.backgroundColor == Color.clear &&
                !camera.allowHDR && !camera.allowMSAA && !settings.allowHDROutput &&
                !settings.renderPostProcessing && settings.antialiasing == AntialiasingMode.None,
            scene.name + " used camera settings that can alter the passthrough alpha.");
        Require(Camera.allCameras.Count(other => other.cameraType == CameraType.Game && !other.targetTexture &&
                other.targetDisplay == camera.targetDisplay) == 1,
            scene.name + " had a second game camera rendering to the XR camera display.");
        transitions.Add(scene.name + " retained one active XR Origin perspective camera, Both eyes, RGBA clear=(0,0,0,0), no camera stack, HDR, MSAA or postprocessing.");
    }

    static void CheckPassthroughRoom()
    {
        var body = (List<Renderer>)typeof(ParkActor).GetField("body",
            System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).GetValue(target);
        Require(body.Count==0 && !target.transform.Find("MR room miniature") &&
                !target.visual.Find("Plaster walls") && !target.visual.Find("ReadingChair"),
            "The recognized Room added a virtual room shell or furnishings over passthrough.");
    }

    static void CaptureLakeFlight(RoomMagicVisual room)
    {
        var transfer=room.PhotoTransfer;
        var surface=room.LandscapeRenderer;
        var cloud=target.GetComponentsInChildren<ParticleSystem>(true).Single(p=>p.name=="Room photo particles - bounded");
        var anchor=surface.transform;
        var palm=transfer.Focus;
        var card=transfer.transform.Find("Room photo card").gameObject;
        int cardLayer=card.layer;
        var center=anchor.TransformPoint(new Vector3(0,.26f,.018f));
        var aim=Vector3.Lerp(center,palm,.30f);
        float distance=Mathf.Max(.88f*anchor.lossyScale.y,Vector3.Distance(center,palm)*1.5f);
        var go=new GameObject("Fixed flight inspection");
        var camera=go.AddComponent<Camera>();
        camera.enabled=false;
        camera.transform.position=aim+anchor.rotation*new Vector3(.36f,.13f,-1)*distance;
        camera.transform.LookAt(aim,anchor.up);
        camera.fieldOfView=48;
        camera.nearClipPlane=.01f;
        camera.clearFlags=CameraClearFlags.SolidColor;
        camera.backgroundColor=Color.clear;
        camera.cullingMask=1<<30;
        int wallLayer=surface.gameObject.layer,particleLayer=cloud.gameObject.layer;
        var prior=RenderTexture.active;
        var rt=RenderTexture.GetTemporary(640,480,24);
        float original=room.WindowProgress;
        try{
            camera.targetTexture=rt;
            card.layer=surface.gameObject.layer=cloud.gameObject.layer=30;
            room.BeginPhotoScene(palm);
            float previous=0;
            float maxStep=0,jitter=0,travel=0;
            var releaseAnchor=palm;
            var cloudPoints=new ParticleSystem.Particle[RoomPhotoTransfer.ParticleBudget];
            float sampleStart=Time.unscaledTime-1.9f;
            for(int n=1;n<=38;n++){
                for(int sub=1;sub<=4;sub++){
                    int k=(n-1)*4+sub;
                    float t=k*.0125f;
                    float sweep=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.24f,.73f,t));
                    var ideal=palm+new Vector3(-.14f*sweep,.065f*sweep,0);
                    var hand=ideal-Vector3.up*.025f+Vector3.right*(k%2==0?.004f:-.004f);
                    if(t>1.04f)hand+=Vector3.right*.28f;
                    bool missing=k>=46 && k<=51;
                    var before=transfer.ParticleAnchor;
                    var finger=hand+Vector3.up*.03f;
                    var sample=TabletopHandSample.Create(sampleStart+t,hand,finger,
                        finger+Vector3.right*.08f,hand,Vector4.one*.75f,Vector3.right,.08f);
                    if(!missing)Require(controller.ProcessHandSample(sample,true)==EditDimension.None,
                        "Palm motion triggered a second spell");
                    transfer.Step(.0125f);
                    var after=transfer.ParticleAnchor;
                    maxStep=Mathf.Max(maxStep,Vector3.Distance(before,after));
                    if(missing)Require(before==after,"Sample gap moved the particles");
                    if(k>=70 && k<=80)jitter=Mathf.Max(jitter,Vector3.Distance(after,ideal));
                    if(k==80){
                        travel=Vector3.Distance(after,palm);
                        int count=cloud.GetParticles(cloudPoints);
                        Vector3 mean=Vector3.zero;
                        for(int i=0;i<count;i++)mean+=cloudPoints[i].position;
                        Require(count==cloudPoints.Length && Vector3.Distance(mean/count,ideal)<.05f,
                            "Held cloud did not reach the moving palm");
                    }
                    if(k==82)releaseAnchor=after;
                    if(k>82)Require(after==releaseAnchor,"Released cloud chased the hand");
                }
                float opening=transfer.Reveal;
                Require(opening>=previous,"Lake contracted during release");
                previous=opening;
                room.SetWindow(opening);
                Require(transfer.LiveParticles==(transfer.Running && transfer.Elapsed>=.2f?RoomPhotoTransfer.ParticleBudget:0),
                    "Flight particle count changed");
                void Record(string name)
                {
                    camera.Render();
                    RenderTexture.active=rt;
                    var pixels=new Texture2D(640,480,TextureFormat.RGBA32,false);
                    stagedPhotoCaptures.Add(name,pixels);
                    pixels.ReadPixels(new Rect(0,0,640,480),0,0,false);
                }
                Record($"flight-{n:D2}.png");
                if(n>=31 && n<=37)
                {
                    var view=new Pose(camera.transform.position,camera.transform.rotation);
                    try
                    {
                        camera.cullingMask=1<<30;
                        cloud.gameObject.layer=0;
                        Record($"clear-{n:D2}.png");
                        camera.transform.position=aim+anchor.rotation*new Vector3(-.65f,.13f,-1)*distance;
                        camera.transform.LookAt(aim,anchor.up);
                        Record($"side-clear-{n:D2}.png");
                        cloud.gameObject.layer=30;
                        Record($"side-{n:D2}.png");
                    }
                    finally
                    {
                        cloud.gameObject.layer=30;
                        camera.transform.SetPositionAndRotation(view.position,view.rotation);
                    }
                }
            }
            Require(!transfer.Running && previous==1,"Flight did not settle");
            Require(maxStep<=.01876f && travel>.14f && jitter<.002f,"Palm filter outside motion bounds");
            transitions.Add(FormattableString.Invariant($"Palm visual: travel={travel:R} maxStep={maxStep:R} heldError={jitter:R} gap=6 samples"));
            transitions.Add($"Fixed view flight: palm={palm} lake={center} distance={distance}");
        }
        finally{
            room.CancelPhotoScene();
            room.SetWindow(original);
            surface.gameObject.layer=wallLayer;
            cloud.gameObject.layer=particleLayer;
            card.layer=cardLayer;
            camera.targetTexture=null;
            RenderTexture.active=prior;
            RenderTexture.ReleaseTemporary(rt);
            UnityEngine.Object.DestroyImmediate(go);
        }
    }

    static void CheckLakeMotion(Renderer lake)
    {
        var original=new MaterialPropertyBlock();
        var state=new MaterialPropertyBlock();
        lake.GetPropertyBlock(original);
        lake.GetPropertyBlock(state);
        try {
            foreach(int percent in new[]{12,25,37,50,62,75,87,100}){
                state.SetFloat("_Opening",percent*.01f);
                lake.SetPropertyBlock(state);
                Capture($"ripple-open-{percent}.png");
            }
            state.SetFloat("_Opening",original.GetFloat("_Opening"));
            int index=0;
            foreach(float phase in new[]{0f,.18f,.36f,2*Mathf.PI}){
                state.SetFloat("_LandscapePhase",phase);
                lake.SetPropertyBlock(state);
                Capture($"ripple-{index++}.png");
            }
            if(Environment.GetEnvironmentVariable("MR_LAKE_CLIP")=="1"){
                for(int frame=0;frame<36;frame++){
                    state.SetFloat("_LandscapePhase",frame*(.18f/12));
                    lake.SetPropertyBlock(state);
                    Capture($"ripple-clip-{frame:D2}.png");
                }
            }
        }
        finally { lake.SetPropertyBlock(original); }
    }

    static void CheckLampStroke(NaturalJellyfish jelly)
    {
        var step=typeof(ParkActor).GetMethod("StepRoomJellyfish",
            System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
        var mount=jelly.transform.parent;
        Require(step!=null && jelly.Surface.enabled && jelly.Surface.gameObject.activeInHierarchy,"Missing active jellyfish");
        float low=1,high=0;
        float initial=jelly.Visibility;
        try {
            jelly.SetVisibility(0);
            float previous=.44f;
            for(int n=1;n<=8;n++){
                step.Invoke(target,new object[]{.04375f,.04375f*n});
                Require(mount.localPosition.y>previous,"Lamp did not rise during summon");
                previous=mount.localPosition.y;
                Capture($"lamp-entry-{n}.png");
            }
            for(int n=0;n<4;n++){
                step.Invoke(target,new object[]{0f,n*.7f});
                var p=mount.localPosition;
                Require(Mathf.Abs(p.x)<=.0701f && Mathf.Abs(p.z)<=.0351f &&
                    Mathf.Abs(p.y-.6f)<.045f && Quaternion.Angle(Quaternion.identity,mount.localRotation)<10,
                    "Jellyfish escaped its anchor");
                if(n==1)high=p.y;
                if(n==3)low=p.y;
                transitions.Add(FormattableString.Invariant($"Lamp {n}: y={p.y:R}, phase={jelly.Phase:R}"));
                Capture($"lamp-{n}.png");
            }
            Require(high-low>.045f,"No upward stroke on contraction");
        }
        finally { jelly.SetVisibility(initial); step.Invoke(target,new object[]{0f,Time.unscaledTime}); }
    }

    static float PanelExtent(Camera camera)
    {
        float extent = 0;
        var corners = new Vector3[4];
        foreach (var name in new[] { "Shared status", "Shared scene menu" })
        {
            var panel = Camera.main.transform.Find(name) as RectTransform;
            Require(panel && panel.gameObject.activeInHierarchy, "Missing " + name);
            panel.GetWorldCorners(corners);
            foreach (var corner in corners)
            {
                var point = camera.WorldToViewportPoint(corner);
                Require(point.z > camera.nearClipPlane && point.z < camera.farClipPlane, name + " outside depth range");
                extent = Mathf.Max(extent, Mathf.Abs(point.x - .5f), Mathf.Abs(point.y - .5f));
            }
        }
        return extent;
    }

    static Pose ReplayHead => new Pose(new Vector3(.12f,-.04f,.3f), Quaternion.Euler(0,20,0));

    static void CapturePlantMain(string phase=null)
    {
        Require(!roomDetectionPanel.activeInHierarchy, "Detection preview obscures selected plant.");
        var key=phase??("main-"+(pointFlower?"flower":"plant")+"-"+spellIndex+".png");
        if(stagedPhotoCaptures.ContainsKey(key)||flowerCrops.ContainsKey(key))return;
        var camera=Camera.main;
        var active=RenderTexture.active;
        var prior=camera.targetTexture;
        var surface=RenderTexture.GetTemporary(1024,1024,24);
        Texture2D pixels=null;
        try {
            camera.targetTexture=surface;
            camera.aspect=1;
            var screen=camera.WorldToViewportPoint(target.transform.position);
            Require(screen.z>camera.nearClipPlane && screen.z<camera.farClipPlane &&
                screen.x>0 && screen.x<1 && screen.y>0 && screen.y<1,"Plant anchor outside view");
            transitions.Add($"{key} anchor {screen:F3}, fov {camera.fieldOfView:F2}, mouth {target.PlantVoiceMouth:F3}");
            camera.Render();
            if(key=="main-plant-0.png" && deferCrops){
                var snapshot=RenderTexture.GetTemporary(1024,1024,0,surface.format);
                flowerCrops.Add(key,snapshot);
                Graphics.CopyTexture(surface,0,0,snapshot,0,0);
                return;
            }
            pixels=new Texture2D(1024,1024,TextureFormat.RGBA32,false);
            RenderTexture.active=surface;
            pixels.ReadPixels(new Rect(0,0,1024,1024),0,0);
            pixels.Apply();
            stagedPhotoCaptures.Add(key,pixels);
            pixels=null;
        } finally {
            camera.targetTexture=prior;
            camera.ResetAspect();
            RenderTexture.active=active;
            RenderTexture.ReleaseTemporary(surface);
            if(pixels)UnityEngine.Object.DestroyImmediate(pixels);
        }
    }

    static void CaptureRoomMain()
    {
        var camera = Camera.main;
        var active = RenderTexture.active;
        var prior = camera.targetTexture;
        var pose = new Pose(camera.transform.position, camera.transform.rotation);
        var surface = RenderTexture.GetTemporary(1024,1024,24);
        var pixels = new Texture2D(1024,1024,TextureFormat.RGBA32,false);
        try
        {
            camera.targetTexture = surface;
            camera.aspect = 1;
            var center = target.visual.TransformPoint(new Vector3(0,.38f,.025f));
            Require(Vector3.Distance(pose.position,ReplayHead.position)<.001f &&
                    Quaternion.Angle(pose.rotation,ReplayHead.rotation)<.1f, "Replay head drift");
            transitions.Add($"Synthetic PICF head {ReplayHead.position}, projection {camera.WorldToViewportPoint(center)}, clip {camera.nearClipPlane}..{camera.farClipPlane}");
            var point = camera.WorldToViewportPoint(center);
            Require(point.z>camera.nearClipPlane && point.z<camera.farClipPlane &&
                    point.x>0 && point.x<1 && point.y>0 && point.y<1, "Room center outside replay head view");
            UnityEngine.Object.FindFirstObjectByType<ParkSharedInterface>().PrepareRoomView(camera);
            camera.Render();
            var margin = .5f - PanelExtent(camera);
            transitions.Add($"Room main FOV {camera.fieldOfView:F2}, square panel margin {margin:F4}");
            Require(margin >= .01f, "Main room panels clipped");
            RenderTexture.active = surface;
            // CPU-only inspection and PNG encoding need no GPU upload or array copy.
            pixels.ReadPixels(new Rect(0,0,1024,1024),0,0,false);
            var rgba = pixels.GetPixelData<Color32>(0);
            int visible = 0;
            for (int y=0; y<1024; y++)
                for(int x=400; x<1024; x++)
                    if (rgba[y*1024+x].a>30) visible++;
            float cornerAlpha=pixels.GetPixel(1000,1000).a;
            if(visible<=5000 || cornerAlpha>=.02f)
                File.WriteAllBytes(Path.Combine(Output,"room-main-failed.png"),pixels.EncodeToPNG());
            transitions.Add($"Room coverage pixels={visible}, corner alpha={cornerAlpha:F4}");
            Require(visible>5000 && cornerAlpha<.02f, "Room effects missing or passthrough blocked");
            transitions.Add($"Room pixels outside menu at alpha >30: {visible}");
            if(Live && FromBridge){
                stagedPhotoCaptures.Add("room-main.png",pixels);
                pixels=null;
            }else File.WriteAllBytes(Path.Combine(Output,"room-main.png"),pixels.EncodeToPNG());
            if(FromBridge && !Live)
            {
                var lamp=target.GetComponentInChildren<NaturalJellyfish>(true).Surface;
                var lake=target.GetComponentInChildren<RoomMagicVisual>(true).LandscapeRenderer;
                bool lampOn=lamp.enabled, lakeOn=lake.enabled;
                try
                {
                    Require(lampOn && lakeOn,"Expected both room surfaces");
                    foreach(int side in new[]{-1,0,1})
                    {
                        camera.transform.position=pose.position+camera.transform.right*(side*.18f);
                        foreach(string layer in new[]{"full","no-lamp","no-lake"})
                        {
                            lamp.enabled=layer!="no-lamp";
                            lake.enabled=layer!="no-lake";
                            camera.Render();
                            RenderTexture.active=surface;
                            var shot=new Texture2D(1024,1024,TextureFormat.RGBA32,false);
                            shot.ReadPixels(new Rect(0,0,1024,1024),0,0,false);
                            stagedPhotoCaptures.Add($"view-{side}-{layer}.png",shot);
                        }
                    }
                }
                finally
                {
                    lamp.enabled=lampOn;
                    lake.enabled=lakeOn;
                    camera.transform.SetPositionAndRotation(pose.position,pose.rotation);
                }
            }
        }
        finally
        {
            camera.targetTexture = prior;
            camera.ResetAspect();
            RenderTexture.active = active;
            RenderTexture.ReleaseTemporary(surface);
            if(pixels)UnityEngine.Object.DestroyImmediate(pixels);
        }
    }

    static void Capture(string filename = null)
    {
        var go = new GameObject("Room chain test camera");
        var camera = go.AddComponent<Camera>();
        var center = target.visual.TransformPoint(new Vector3(0,Plant?.28f:.38f,.025f));
        bool passthroughReview = !Plant && !Variants;
        var view = target.transform;
        camera.transform.position = center + view.TransformDirection(new Vector3(passthroughReview ? -.55f : .7f,passthroughReview ? .62f : .3f,-1.5f));
        camera.transform.LookAt(center);
        camera.orthographic = !passthroughReview;
        camera.fieldOfView = 42;
        camera.orthographicSize = (Plant?.31f:.52f) * target.visual.lossyScale.y;
        bool particlesOnly=filename=="swan-lake-palm.png" || filename=="swan-lake-release.png";
        GameObject cloud=null;
        int cloudLayer=0;
        if(particlesOnly){
            camera.orthographic=true;
            var particles=target.GetComponentsInChildren<ParticleSystem>(true).Single(p=>p.name=="Room photo particles - bounded");
            var points=new ParticleSystem.Particle[particles.particleCount];
            int count=particles.GetParticles(points);
            Require(count==RoomPhotoTransfer.ParticleBudget,"Missing lake particles at capture.");
            var bounds=new Bounds(points[0].position,Vector3.zero);
            for(int i=1;i<count;i++)bounds.Encapsulate(points[i].position);
            camera.transform.position=bounds.center+new Vector3(.045f,.025f,-.5f);
            camera.transform.LookAt(bounds.center);
            camera.orthographicSize=Mathf.Max(.08f,bounds.extents.magnitude*1.24f);
            cloud=particles.gameObject;
            cloudLayer=cloud.layer;
            camera.cullingMask=1<<30;
        }
        bool ripple=filename!=null && filename.StartsWith("ripple-");
        bool lakeDetail=filename=="swan-lake-wall.png" || filename=="swan-lake-left.png" ||
            filename=="swan-lake-right.png" || ripple;
        var landscape=(lakeDetail || particlesOnly)?target.GetComponent<RoomMagicVisual>().LandscapeRenderer:null;
        int priorLayer=landscape?landscape.gameObject.layer:0;
        if(lakeDetail){
            var wall=landscape.transform;
            camera.orthographic=false;
            camera.fieldOfView=40;
            // The anchor scales the wall plane and relief depth independently.
            // Fit its eight padded mesh corners in camera space at the capture aspect.
            camera.aspect=6f/5f;
            float yaw=filename=="swan-lake-left.png"?24f:filename=="swan-lake-right.png"?-24f:0f;
            var rotation=wall.rotation*Quaternion.Euler(0,yaw,0);
            var inverse=Quaternion.Inverse(rotation);
            var box=landscape.localBounds;
            var lakeCenter=wall.TransformPoint(box.center);
            float slope=Mathf.Tan(.5f*camera.fieldOfView*Mathf.Deg2Rad)*.90f;
            float distance=.02f;
            for(int corner=0;corner<8;corner++){
                var signs=new Vector3((corner&1)==0?-1:1,(corner&2)==0?-1:1,(corner&4)==0?-1:1);
                var offset=inverse*wall.TransformVector(Vector3.Scale(box.extents,signs));
                float extent=Mathf.Max(Mathf.Abs(offset.y),Mathf.Abs(offset.x)/camera.aspect);
                distance=Mathf.Max(distance,Mathf.Max(.02f,extent/slope)-offset.z);
            }
            camera.transform.SetPositionAndRotation(lakeCenter-rotation*Vector3.forward*distance,rotation);
            camera.cullingMask=1<<30;
        }
        var lamp=filename!=null && filename.StartsWith("lamp-") ?
            target.GetComponentInChildren<NaturalJellyfish>(true).Surface : null;
        if(lamp){
            var basis=lamp.transform.parent.parent;
            camera.transform.position=basis.TransformPoint(new Vector3(.2f,.58f,-.82f));
            camera.transform.LookAt(basis.TransformPoint(new Vector3(0,.47f,0)),basis.up);
            priorLayer=lamp.gameObject.layer;
            camera.cullingMask=1<<30;
        }
        camera.nearClipPlane = .01f;
        camera.clearFlags = CameraClearFlags.SolidColor;
        camera.backgroundColor = passthroughReview ? Color.clear : new Color(.14f,.16f,.18f);
        int width=ripple && filename.StartsWith("ripple-clip-")?480:960;
        int height=width*5/6;
        var surface = RenderTexture.GetTemporary(width,height,24);
        var pixels = new Texture2D(width,height,passthroughReview ? TextureFormat.RGBA32 : TextureFormat.RGB24,false);
        var old = RenderTexture.active;
        try
        {
            if(landscape)landscape.gameObject.layer=30;
            if(cloud)cloud.layer=30;
            if(lamp)lamp.gameObject.layer=30;
            camera.targetTexture = surface;
            camera.Render();
            RenderTexture.active = surface;
            pixels.ReadPixels(new Rect(0,0,width,height),0,0);
            pixels.Apply();
            if(lakeDetail)Require(pixels.GetPixel(width/2,height/2).a>.98f && pixels.GetPixel(8,8).a<.02f,
                "The placed lake lost its solid center or clear exterior.");
            if(Live && FromBridge && passthroughReview && filename==null)filename="recognized-room-effects.png";
            if(ripple || lamp || particlesOnly || (Live && FromBridge && lakeDetail) || (Live && Plant && filename!=null) || filename=="recognized-room-effects.png")
            {
                // Compress after replay so PNG encoding cannot starve the tracked samples.
                stagedPhotoCaptures.Add(filename,pixels);
                pixels=null;
            }
            else File.WriteAllBytes(Path.Combine(Output,filename??(Plant?"recognized-plant-point-flower.png":
                Variants?"recognized-room-snow.png":"recognized-room-effects.png")), pixels.EncodeToPNG());
            if(filename=="passthrough-idle.png")
                Require(pixels.GetPixel(480,400).a<.02f && pixels.GetPixel(8,8).a<.02f,
                    "The tracked room blocked passthrough before its effects were cast.");
        }
        finally
        {
            if(landscape)landscape.gameObject.layer=priorLayer;
            if(cloud)cloud.layer=cloudLayer;
            if(lamp)lamp.gameObject.layer=priorLayer;
            camera.targetTexture = null;
            RenderTexture.active = old;
            RenderTexture.ReleaseTemporary(surface);
            UnityEngine.Object.DestroyImmediate(go);
            if(pixels)UnityEngine.Object.DestroyImmediate(pixels);
        }
    }


    static void CheckPlantRecovery(float now)
    {
        Require(target && !target.virtualTarget && controller.selected==target &&
                Vector3.Distance(target.transform.position,anchor)<.001f,"Plant switched during recovery.");
        int count=recognized-recoveryReplyCount;
        if(count<3){
            Require(!target.tracked,"Plant reappeared before three confirmations.");
            MaintainHand(now);
            return;
        }
        Require(target.tracked && !target.PointFlowerMode && !pointFlower.Active &&
                !target.PlantBloomVisible && !target.sizeConfirmed && !target.orientationConfirmed,
            "Recovered plant retained expired flower or calibration.");
        if(!recoveryCasting){
            Require(!target.PlantVoiceActive,"Playback restarted without a gesture.");
            if(roomDetectionPanel.activeInHierarchy){MaintainHand(now);return;}
            transitions.Add($"Restored Plant {target.instanceId} after {count} acknowledged replies; previous playback and calibration cleared.");
            recoveryCasting=true;
            maximumMouth=0;
            spellIndex=1;
            StartSpell(now);
            return;
        }
        if(handTrace!=null){AdvanceHand(now);return;}
        MaintainHand(now);
        if(now<readyAt)return;
        CheckPlantBeforeNextSpell();
        transitions.Add("Fresh B restarted voice on the same recovered plant.");
        // Do not close the transport between sending a PICF frame and ReceiveLive.
        // Await one acknowledged frame after the voice check, reusing any in flight.
        plantFinalReplyCount = liveReplies.Count + 1;
        transitions.Add($"Awaiting final plant reply {plantFinalReplyCount}, pending={liveWaiting}.");
    }

    static void DrainPlantReply(float now)
    {
        if (liveReplies.Count < plantFinalReplyCount)
        {
            PumpLiveRecognition(now);
            return;
        }
        Require(!liveWaiting && liveReplies.Count == plantFinalReplyCount &&
                target && target.tracked && controller.selected == target,
            "Final plant reply did not preserve the selected instance.");
        transitions.Add($"Final plant reply acknowledged {liveReplies.Count}.");
        Finish(0,"PASS: saved BridgeStereoFusion sent live Plant PICF, verified point flower, expiry and same-instance recovery.");
    }

    static void CheckRoomRecovery(float now)
    {
        Require(target && !target.virtualTarget && controller.selected == target &&
                Vector3.Distance(target.transform.position,anchor)<.001f,
            "Resumed observations changed the selected target or its spatial anchor.");
        CheckPassthroughRoom();
        if(gapStage>0){
            Require(target.tracked,"Gap test unexpectedly lost the object");
            var lamp=target.GetComponentInChildren<NaturalJellyfish>(true);
            if(gapStage==1){
                MaintainHand(now);
                if(target.Busy || now<gapStart+.6f)return;
                Require(controller.Dispatch(ParkAction.Wind,anchor,true),"Gap probe C rejected: "+target.Feedback);
                gapStage=2;
                return;
            }
            if(gapStage==2){
                MaintainHand(now);
                if(lamp.Visibility<.3f)return;
                Require(target.RoomLampRequested,"Gap probe lamp missing");
                gapStart=previousHand;gapReplies=recognized;gapStage=3;
                transitions.Add($"Gap probe started visibility={lamp.Visibility:F3}, tracked={target.tracked}");
                return;
            }
            float age=now-gapStart;
            if(age<TabletopGestureRules.MaximumSampleGapSeconds-.001f){
                Require(target.RoomLampRequested,"Lamp vanished inside allowed hand gap");
                return;
            }
            if(age<.2f || recognized==gapReplies)return;
            Require(age<controller.lostAfter && !target.RoomLampRequested && lamp.Visibility==0 &&
                target.Feedback=="Virtual effects stopped","Missing hand-only cleanup: "+target.Feedback);
            transitions.Add(FormattableString.Invariant($"Hand gap {age:F4}s, replies advanced {recognized-gapReplies}, selected target tracked, lamp cleared."));
            Finish(0,"PASS: saved BridgeStereoFusion acknowledged Room, routed to ParkRoom, replayed PICF over saved TCP, and verified four tracked effects, expiry, recovery and hand-only interruption.");
            return;
        }
        int restoredReplies = recognized - recoveryReplyCount;
        if (restoredReplies < 3)
        {
            Require(!target.tracked,
                "The room became visible before three stable observations returned.");
            MaintainHand(now);
            return;
        }

        Require(target.tracked, "Stable observations did not restore room tracking.");
        if(!recoveryCasting)CheckRainCleared();
        Require(!target.RoomWindowRequested && !target.RoomWindowWallPlaced && !target.RoomLampRequested &&
                !target.confirmedPlane, "Resumed observations restored expired effects or wall placement.");
        if (!recoveryCasting)
        {
            Require(target.RoomStyle == 0, "Room style returned before a new gesture.");
            if (roomDetectionPanel.activeInHierarchy) { MaintainHand(now); return; }
            Require(!controller.Dispatch(ParkAction.Awaken,anchor,true) &&
                    !target.RoomWindowRequested && controller.InteractionStatus.Contains("Place window"),
                "Recovered Room accepted B without a fresh wall placement.");
            transitions.Add($"Restored Room {target.instanceId} after {restoredReplies} acknowledged replies; detection preview yielded again and B still required wall placement.");
            recoveryCasting = true;
            spellIndex = 0;
            StartSpell(now);
            return;
        }
        if (handTrace != null) { AdvanceHand(now); return; }
        MaintainHand(now);
        if (now < readyAt) return;
        Require(target.RoomStyle == 1,
            "A fresh shared A gesture did not apply to the recovered Room.");
        transitions.Add("Fresh A changed the recovered Room style; old B/C/D and the manual plane remained cleared.");
        // Test the destructive hand-loss path only after the full coexistence and expiry checks.
        if(!Live){
            var interrupted=target.GetComponent<RoomPhotoTransfer>();
            interrupted.Begin(heldHand.gesture.palm);
            for(int n=0;n<5;n++)interrupted.Step(.08f);
            Require(interrupted.Running && interrupted.LiveParticles>0,"Missing interruptible particles");
            controller.ProcessHandSample(default,false);
            Require(!interrupted.Running && interrupted.LiveParticles==0,"Tracking loss did not clear flight");
            transitions.Add("Explicit stale hand interrupted the second transfer and cleared particles.");
            if(FromBridge){gapStage=1;gapStart=now;return;}
        }
        if(Live && FromBridge && !Variants)InspectRecoveredWash();
        Finish(0,Live
            ? "PASS: saved BridgeStereoFusion sent live Room PICF, rendered four effects, and reacquired the same target."
            : "PASS: saved BridgeStereoFusion acknowledged Room, routed to ParkRoom, replayed PICF over saved TCP, and verified four tracked effects, expiry and same-instance recovery.");
    }

    // Only after the tracked cast. Isolate optical checks from TCP and hand timing.
    static void InspectRecoveredWash()
    {
        var room=target.GetComponent<RoomMagicVisual>();
        var wash=target.transform.Find("MR room style wash");
        Require(room && wash && wash.gameObject.activeInHierarchy && target.tracked &&
                controller.selected==target && room.Style==1,"Recovered wash missing");
        var head=Camera.main.transform;
        var saved=new Pose(head.position,head.rotation);
        var center=wash.position;
        var initialRotation=wash.rotation;
        var rotation=initialRotation;
        var layer=wash.gameObject.layer;
        var previous=RenderTexture.active;
        var rt=RenderTexture.GetTemporary(448,336,24);
        var view=new GameObject("Recovered wash inspection").AddComponent<Camera>();
        view.enabled=false;
        view.targetTexture=rt;
        view.clearFlags=CameraClearFlags.SolidColor;
        view.backgroundColor=Color.clear;
        view.cullingMask=1<<30;
        view.nearClipPlane=.005f;
        view.fieldOfView=54;
        float distance=wash.TransformVector(Vector3.right).magnitude*1.25f;
        var facing=Vector3.ProjectOnPlane(center-head.position,Vector3.up).normalized;
        Require(distance>.01f && facing.sqrMagnitude>.99f,"Degenerate inspection geometry");
        void Observe(string label,float yaw,float pitch,bool restart=false)
        {
            var look=Quaternion.LookRotation(Quaternion.AngleAxis(yaw,Vector3.up)*facing)*Quaternion.Euler(pitch,0,0);
            head.SetPositionAndRotation(center-look*Vector3.forward*distance,look);
            if(restart){
                room.SetStyle(0);
                Require(!wash.gameObject.activeSelf,"Old wash retained");
                room.SetStyle(1);
                rotation=wash.rotation;
            }
            for(int i=0;i<7;i++)room.Step(.1f,false);
            Require(Vector3.Distance(center,wash.position)<.0001f && Quaternion.Angle(rotation,wash.rotation)<.05f,
                "Wash moved with view "+label);
            float cosine=Mathf.Abs(Vector3.Dot(head.forward,wash.forward));
            if(restart)Require(cosine>.73f,"Oblique reset "+label);
            if(pitch==90 && restart)Require(cosine>.999f,"Overhead wash tilted");
            view.transform.SetPositionAndRotation(head.position,head.rotation);
            view.Render();
            ReadCrop("wash-"+label+".png",rt,new Rect(0,0,rt.width,rt.height));
            transitions.Add(FormattableString.Invariant($"WashView {label} {yaw} {pitch} {cosine:F5} {distance:F5}"));
        }
        try{
            wash.gameObject.layer=30;
            Observe("recovered",0,20);
            Observe("left",-45,15);
            Observe("right",45,15);
            Observe("above",0,90);
            Observe("level",70,0,true);
            Observe("sweep",100,25);
            Observe("below",-30,-18,true);
            Observe("overhead",0,90,true);
        }finally{
            head.SetPositionAndRotation(saved.position,saved.rotation);
            wash.rotation=initialRotation;
            wash.gameObject.layer=layer;
            view.targetTexture=null;
            RenderTexture.active=previous;
            RenderTexture.ReleaseTemporary(rt);
            UnityEngine.Object.DestroyImmediate(view.gameObject);
        }
    }

    static void Tick()
    {
        if (!SessionState.GetBool(Running,false) || !EditorApplication.isPlaying || !Application.isPlaying) return;
        try
        {
            if (!initialized)
            {
                if (!FromBridge || EnterFromBridge()) Initialize();
                return;
            }
            // Editor XR updates can overwrite a one-time pose. Drive each simulated
            // sample with the same head transform as the recorded stereo fixture.
            if (!Variants)
                Camera.main.transform.SetPositionAndRotation(ReplayHead.position,ReplayHead.rotation);
            float now = Time.unscaledTime;
            if (Plant && target) maximumMouth=Mathf.Max(maximumMouth,target.PlantVoiceMouth);
            if (Plant && Live && FromBridge && pointFlower && pointFlower.BurstRemaining>0)
            {
                float remaining=pointFlower.BurstRemaining;
                if(remaining<=.55f && remaining>.38f) CapturePlantMain("scatter.png");
                if(remaining<=.20f && remaining>.035f) CapturePlantMain("return.png");
            }
            if (Plant && Live && FromBridge && target && !pointFlower && target.PlantVoiceActive)
            {
                if (target.PlantVoiceMouth>.8f) CapturePlantMain("voice-open.png");
                else if (target.PlantVoiceMouth<.04f && stagedPhotoCaptures.ContainsKey("voice-open.png"))
                    CapturePlantMain("voice-closed.png");
            }
            Require(errors == 0 && now-started < (LiveRoomRain?56f:shapeStage>0?40f:30f), "Room chain reported runtime errors or timed out.");
            if (Live && Plant && plantFinalReplyCount >= 0)
            {
                DrainPlantReply(now);
                return;
            }
            PumpRecognition(now);
            if (recoveryReplyCount >= 0) {
                if(Plant)CheckPlantRecovery(now);else CheckRoomRecovery(now);
                return;
            }
            if (!selectedByPinch)
            {
                if (target && target.tracked) SelectAndCalibrate();
                return;
            }
            if (needsRoomWall)
            {
                if (Time.unscaledTime>=readyAt && !liveWaiting) CalibrateRoomWall();
                return;
            }
            if (withholdingReplies)
            {
                if (target.tracked) { MaintainHand(now); return; }
                if (Variants)
                {
                    FinishRoomVariants();
                    return;
                }
                if (Plant)
                {
                    Require(!target.PlantVoiceActive && !target.sizeConfirmed && !target.orientationConfirmed,
                        "Expired plant retained playback or fit.");
                    if (FromBridge && !roomDetectionPanel.activeInHierarchy) { MaintainHand(now); return; }
                    if (FromBridge) transitions.Add("Plant preview returned after expiry.");
                    transitions.Add("Withheld replies; tracked plant expired.");
                    if(Live && FromBridge){
                        recoveryReplyCount=recognized;
                        withholdingReplies=false;
                        return;
                    }
                    Finish(0,Live
                        ? "PASS: saved BridgeStereoFusion sent live Plant PICF, verified point flower and target expiry."
                        : "PASS: saved ParkPlant actual PICF and stereo replay selected one tracked plant, verified shared A/B/C/D and target expiry.");
                    return;
                }
                Require(target.RoomStyle == 0 && !target.RoomWindowRequested && !target.RoomWindowWallPlaced && !target.RoomLampRequested &&
                        !target.confirmedPlane, "Timed-out real target retained effects or plane calibration.");
                var overlay = target.transform.Find("MR room style wash");
                Require(overlay && !overlay.gameObject.activeSelf, "Timed-out real target retained the MR room wash.");
                CheckRainCleared();
                CheckPassthroughRoom();
                // The UI runs before the controller's expiry tick and refreshes on the next frame.
                if (FromBridge && !roomDetectionPanel.activeInHierarchy) { MaintainHand(now); return; }
                if(LiveRoomRain)CaptureRainView("rain-expired.png",-1);
                transitions.Add("Withheld replies; production target timeout cleared A/B/C/D and manual plane.");
                if (FromBridge)
                {
                    transitions.Add("While its last frame was still fresh, the live detection preview returned after the selected Room expired.");
                    recoveryReplyCount = recognized;
                    withholdingReplies = false;
                    return;
                }
                Finish(0,"PASS: saved ParkRoom actual PICF and stereo replay selected the tracked chair, A/B/C/D coexisted, and target expiry cleared effects.");
                return;
            }
            float targetShift=Vector3.Distance(target.transform.position,anchor);
            Require(target.tracked && controller.selected == target && targetShift<.001f,
                $"Magic target changed: tracked={target.tracked}, selected={controller.selected==target}, shift={targetShift:R} m.");
            if (lastWindowRequest != target.RoomWindowRequested)
            {
                lastWindowRequest = target.RoomWindowRequested;
                transitions.Add(FormattableString.Invariant($"Window requested={lastWindowRequest} at room time {now-started:R}s, reply {replyIndex}, {target.Feedback}."));
            }
            if(LiveRoomRain && recastStage>=9 && handTrace==null){CheckHandBreak(now);return;}
            if(LiveRoomRain && recastStage==2)ObserveLakeRepeat();
            if (handTrace != null) { AdvanceHand(now); return; }
            if (now < readyAt || target.Busy) { MaintainHand(now); return; }
            if (LiveRoomRain && recastStage>0){CheckRoomRecast(now);return;}
            if (liveWaiting && PlantReadbackDue(now))
            {
                if(plantWaitStart<0)plantWaitStart=now;
                MaintainHand(now);
                return;
            }
            if (Variants)
            {
                CheckRoomVariants(now);
                return;
            }
            if(shapeStage>0)
            {
                if(flowerCaptureFrame>=0){CaptureBrushAfterHand(now);return;}
                if(shapeStage%3==1){
                    // Start each 20-frame capture immediately after a due sample.
                    if(Live && FromBridge && now<nextHand)return;
                    if((Live && FromBridge) || shapeStage==10)MaintainHand(now);
                    VerifyShapeUndo();
                }
                if(shapeStage<=9){CheckOtherShapes(now);return;}
                Require(flowerCaptureFrame>=0,"Missing final flower capture");
                return;
            }
            if (Plant && Live && FromBridge)
            {
                if(plantClearedFrame>=0){
                    if(Time.frameCount<=plantClearedFrame || now<nextHand)return;
                    MaintainHand(now);
                    plantClearedFrame=-1;
                    BeginPointFlower(now);
                    return;
                }
                if(!pointFlower && (spellIndex==0 || spellIndex==Spells.Length))MaintainHand(now);
                var timer=System.Diagnostics.Stopwatch.StartNew();
                CapturePlantMain();
                if(spellIndex==0 && !pointFlower){
                    float wait=plantWaitStart<0?0:now-plantWaitStart;
                    transitions.Add(FormattableString.Invariant($"PlantFirstView {Time.frameCount} {replyIndex} {wait:R} {now-liveSentAt:R} {timer.Elapsed.TotalMilliseconds:F3}"));
                    plantWaitStart=-1;
                }
            }
            if (pointFlower) CheckPointFlower();
            else if (Plant) CheckPlantBeforeNextSpell();
            if (spellIndex < Spells.Length) { StartSpell(now); return; }
            if (Plant)
            {
                if (!pointFlower)
                {
                    CheckPlantCleared();
                    if(Live && FromBridge)plantClearedFrame=Time.frameCount;
                    else BeginPointFlower(now);
                    return;
                }
                transitions.Add("Point flower retained 2048 points and one material; A/B/C/D completed on the selected instance.");
                Capture();
                if(Live && FromBridge){shapeStage=1;CheckOtherShapes(now);}
                else FinishPlantPass();
                return;
            }
            // Preserve the same frame for all three views, immediately after a due hand sample.
            if(Live && FromBridge && !Variants){
                if(now<nextHand)return;
                MaintainHand(now);
            }
            var readback=System.Diagnostics.Stopwatch.StartNew();
            Capture();
            double overviewMs=readback.Elapsed.TotalMilliseconds;
            if (!Plant && !Variants) CaptureRoomMain();
            double mainMs=readback.Elapsed.TotalMilliseconds;
            CheckEffects();
            if(Live && FromBridge && !Variants)
                transitions.Add(FormattableString.Invariant($"RoomCapture {Time.frameCount} {replyIndex} {now-previousHand:R} {overviewMs:F3} {mainMs-overviewMs:F3} {readback.Elapsed.TotalMilliseconds-mainMs:F3}"));
            transitions.Add($"All four effects coexisted; {recognized} valid {(Live?"live":"recorded")} responses refreshed exactly one target.");
            if(LiveRoomRain){
                originalRainStart=(float)RainClock.GetValue(target);
                rainStart=-1;
                recastStage=1;
                spellIndex=0;
                StartSpell(now);
                return;
            }
            withholdingReplies = true;
        }
        catch (Exception failure)
        {
            Debug.LogException(failure);
            Finish(2, "FAIL: " + failure);
        }
    }
}
