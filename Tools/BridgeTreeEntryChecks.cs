using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Net;
using System.Net.Sockets;
using System.Reflection;
using System.Text;
using MagicMR;
using Perception;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

[InitializeOnLoad]
public static class BridgeTreeEntryChecks
{
    const string Key = "MagicMR.PublicTreeEntryReplay";
    const string Input = ".codex-tmp/bridge-tree-entry-fixture";
    const string Output = ".codex-tmp/bridge-tree-entry-checks";
    const int ManualChoiceFrame = 10;

    [Serializable] sealed class Setup
    {
        public bool isStereo;
        public string instanceId;
        public float[] intrinsics;
        public float baselineMetres;
        public float supportMedianMetres;
        public int frameCount;
    }

    static Setup config;
    static ParkSharedInterface ui;
    static ParkController controller;
    static ParkStereoReceiver receiver;
    static Perception.TcpClient transport;
    static TcpListener listener;
    static System.Net.Sockets.TcpClient peer;
    static int stage, accepted, sent;
    static float started, firstReply, sendAfter;
    static bool manuallySelected;
    static string[] replies;
    static readonly List<string> Trace = new List<string>();

    static BridgeTreeEntryChecks() { EditorApplication.update += Tick; }

    public static void Run()
    {
        Directory.CreateDirectory(Output);
        SessionState.SetBool(Key,true);
        EditorSceneManager.OpenScene("Assets/Scenes/BridgeStereoFusion.unity");
        EditorApplication.EnterPlaymode();
    }

    static void Tick()
    {
        if (!SessionState.GetBool(Key,false) || !EditorApplication.isPlaying || !Application.isPlaying)
            return;
        try
        {
            if (stage == 0)
            {
                started = Time.unscaledTime;
                stage = 1;
                return;
            }
            Require(Time.unscaledTime-started < 25f, "Bridge Entry or original discovery transport did not complete");
            if (stage == 1)
            {
                var main = UnityEngine.Object.FindFirstObjectByType<ParkSharedInterface>();
                var buttons = UnityEngine.Object.FindObjectsByType<Button>(FindObjectsInactive.Exclude, FindObjectsSortMode.None);
                var entry = buttons.SingleOrDefault(button => button.name == "Entry");
                if (!entry) return;
                Require(SceneManager.GetActiveScene().name == "BridgeStereoFusion" && main && !main.controller
                    && UnityEngine.Object.FindFirstObjectByType<StereoYoloLocator>(), "The saved production Bridge entry changed");
                Trace.Add("BridgeStereoFusion: existing locator present; invoking the saved Entry button");
                stage = 2;
                entry.onClick.Invoke();
                return;
            }
            if (stage == 2)
            {
                if (SceneManager.GetActiveScene().name != "ParkTree") return;
                if (!InitializePark()) return;
                stage = 3;
            }
            if (stage == 3)
            {
                if (!transport.IsConnected || !listener.Pending()) return;
                peer = listener.AcceptTcpClient();
                peer.NoDelay = true;
                peer.SendTimeout = 500;
                stage = 4;
                Trace.Add("ParkTree: live discovery mode and owned local TCP transport connected");
            }
            if (sent != accepted || Time.unscaledTime < sendAfter)
                return;
            if (accepted == ManualChoiceFrame && !manuallySelected)
            {
                if (!ChooseOriginalTarget()) return;
            }
            if (accepted == replies.Length) { CheckResult(); return; }
            SendNext();
        }
        catch (Exception error)
        {
            Trace.Add(error.ToString());
            Finish("FAIL: " + error.Message,2);
        }
    }

    static bool InitializePark()
    {
        ui = UnityEngine.Object.FindFirstObjectByType<ParkSharedInterface>();
        if (!ui || !ui.receiver || !ui.receiver.discoveryMode) return false;
        controller = ui.controller;
        receiver = ui.receiver;
        transport = ui.transport;
        Require(controller && receiver.controller == controller && controller.receiver == receiver && transport
            && transport == receiver.transport && !controller.simulation, "Saved ParkTree discovery binding changed");
        Require(receiver.discovery.minimumConfidence == .65f && receiver.discovery.automatic, "Saved discovery policy changed");
        config = JsonUtility.FromJson<Setup>(File.ReadAllText(Path.Combine(Input,"input.json")));
        replies = File.ReadAllLines(Path.Combine(Input,"replies.jsonl"));
        Require(replies.Length == config.frameCount && replies.Length > ManualChoiceFrame+3, "Discovery replay source is incomplete");
        // The headset Update loop is not used. Socket receive, original receiver and menus are unchanged.
        receiver.enabled = false;
        transport.LineReceived += receiver.Receive;
        receiver.RecognitionAccepted += AcceptedReply;
        transport.AutoConnect = false;
        transport.DisconnectSocket();
        Set(transport,"m_AutoReconnect",false);
        Set(transport,"m_Host","127.0.0.1");
        listener = new TcpListener(IPAddress.Loopback,0);
        listener.Start(1);
        Set(transport,"m_Port",((IPEndPoint)listener.LocalEndpoint).Port);
        transport.ConnectIfNeeded();
        if (config.isStereo)
        {
            var k = config.intrinsics;
            Set(receiver,"left",File.ReadAllBytes(Path.Combine(Input,"left.gray")));
            Set(receiver,"right",File.ReadAllBytes(Path.Combine(Input,"right.gray")));
            Set(receiver,"baseline",config.baselineMetres);
            Set(receiver,"intrinsics",new Vector4(k[0],k[1],k[2],k[3]));
            Set(receiver,"capturePose",Pose.identity);
            Set(receiver,"cameraPose",Pose.identity);
        }
        return true;
    }

    static void SendNext()
    {
        string raw = replies[sent];
        var frame = JsonUtility.FromJson<DetectionFrameMessage>(raw);
        Require(frame.frame_id == sent+1 && frame.scene == "discovery" && frame.status == "OK"
            && frame.model_validation.Contains("RESEARCH_ONLY"), "Unexpected stored discovery reply");
        Set(receiver,"expected",frame.frame_id);
        Set(receiver,"waiting",true);
        Set(receiver,"capturedAt",Time.realtimeSinceStartup);
        Set(receiver,"capturePoseValid",config.isStereo);
        Set(receiver,"headTracked",config.isStereo);
        var bytes = Encoding.UTF8.GetBytes(raw+"\n");
        sent++;
        peer.GetStream().Write(bytes,0,bytes.Length);
        sendAfter = Time.unscaledTime+.15f;
    }

    static void AcceptedReply(string json)
    {
        if (accepted == 0) firstReply = Time.unscaledTime;
        accepted++;
    }

    static bool ChooseOriginalTarget()
    {
        Require(Time.unscaledTime-firstReply >= receiver.discovery.stableSeconds && receiver.discovery.Candidates.Count == 1,
            "Expected one stable original discovery candidate");
        var original = receiver.discovery.Candidates[0];
        Require(original.instance_id == config.instanceId && original.target_scene == "tree" && !controller.selected
            && string.IsNullOrEmpty(controller.recognitionLock) && receiver.discovery.LockedId == null,
            "Unvalidated Tree unexpectedly routed or selected automatically");
        var button = UnityEngine.Object.FindObjectsByType<Button>(FindObjectsInactive.Exclude,FindObjectsSortMode.None)
            .SingleOrDefault(value=>value.name.StartsWith("Tree ",StringComparison.Ordinal) && value.name.EndsWith("\n"+config.instanceId,StringComparison.Ordinal));
        if (!button) return false;
        button.onClick.Invoke();
        Require(receiver.discovery.LockedId == config.instanceId && receiver.discovery.LockedScene == "tree"
            && controller.recognitionLock == config.instanceId && !controller.selected && !controller.simulation,
            "Live candidate button did not retain the real recognition instance");
        Trace.Add(FormattableString.Invariant($"automaticSuppressed=True manualLock={config.instanceId} confidence={original.confidence:F4} after={accepted} frames"));
        manuallySelected = true;
        return true;
    }

    static void CheckResult()
    {
        Require(accepted==config.frameCount && manuallySelected && controller.recognitionLock==config.instanceId,
            "Original instance did not survive the full TCP replay");
        var actors = UnityEngine.Object.FindObjectsByType<ParkActor>(FindObjectsInactive.Include,FindObjectsSortMode.None);
        if (!config.isStereo)
            Require(receiver.Status=="CAPTURE_POSE_UNAVAILABLE: recognition only" && !controller.selected
                && !actors.Any(actor=>actor.tracked),"Single RGB input produced an incorrect location or selected actor");
        else
            Require(receiver.Status.StartsWith("TRANSLATION_ONLY",StringComparison.Ordinal)
                && actors.Count(actor=>actor.tracked && !actor.virtualTarget && actor.instanceId==config.instanceId)==1
                && !controller.selected, "Calibrated discovery did not locate the manually locked original instance");
        Trace.Add($"accepted={accepted} stereo={config.isStereo} location={receiver.Status} lockedId={controller.recognitionLock}");
        ui.Command("Reset");
        Require(controller.recognitionLock==null && receiver.discovery.LockedId==null && !controller.selected,
            "Reset failed to release the discovery instance");
        Trace.Add("Reset released discovery lock and target selection");
        Finish("PASS: saved BridgeStereoFusion Entry routed original discovery PICF through explicit live candidate selection.",0);
    }

    static void Finish(string result, int code)
    {
        SessionState.SetBool(Key,false);
        if (transport)
        {
            if (receiver) transport.LineReceived -= receiver.Receive;
            transport.DisconnectSocket();
        }
        peer?.Dispose();
        listener?.Stop();
        File.WriteAllLines(Path.Combine(Output,"trace.txt"),Trace);
        File.WriteAllText(Path.Combine(Output,"result.txt"),result);
        EditorApplication.Exit(code);
    }

    static void Set(object instance, string name, object value)
    {
        var field=instance.GetType().GetField(name,BindingFlags.Instance|BindingFlags.NonPublic);
        Require(field!=null,"Missing local replay setup field: "+name);
        field.SetValue(instance,value);
    }

    static void Require(bool condition,string reason)
    {
        if (!condition) throw new InvalidOperationException(reason);
    }
}
