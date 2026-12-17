using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using MagicMR;
using Perception;
using UnityEngine;

// Test-only adapter for the existing saved-scene effect harness.
public static class Miti360TreeHciReplay
{
    const string DirectoryName = ".codex-tmp/miti360-tree-hci-fixture";
    const float ReplyCadenceSeconds = .20f;

    [Serializable] sealed class Setup
    {
        public float[] intrinsics;
        public float baselineMetres;
        public string instanceId;
        public float referenceDepthMetres;
        public int emptyFrame;
        public int frameCount;
    }

    static readonly List<string> Trace = new List<string>();
    static ParkStereoReceiver receiver;
    static Setup setup;
    static string[] replies;
    static byte[] left, right, emptyLeft, emptyRight;
    static int next, accepted;
    static float nextReplyTime;

    public static Vector3 Begin(ParkController controller)
    {
        receiver = controller.receiver as ParkStereoReceiver;
        Require(receiver && receiver.controller == controller && receiver.transport && receiver.sender
            && receiver.sender.FlipVerticallyBeforeEncode && controller.Profile == "tree", "Saved Tree receiver wiring changed");
        receiver.enabled = false;
        receiver.discoveryMode = false;
        controller.simulation = false;
        setup = JsonUtility.FromJson<Setup>(Read("input.json"));
        replies = File.ReadAllLines(Path.Combine(DirectoryName, "replies.jsonl"));
        Require(replies.Length == setup.frameCount && setup.emptyFrame == 5, "Unexpected PICF replay length");
        left = Image("close-left.gray");
        right = Image("close-right.gray");
        emptyLeft = Image("empty-left.gray");
        emptyRight = Image("empty-right.gray");

        float[] k = setup.intrinsics;
        Set("intrinsics", new Vector4(k[0], k[1], k[2], k[3]));
        Set("baseline", setup.baselineMetres);
        var camera = Camera.main.transform;
        Set("capturePose", new Pose(camera.position, camera.rotation));
        // Same synthetic optical reflection as StereoIntegrationChecks. Camera
        // pixels run right/down while the Unity head axes run right/up.
        Set("cameraPose", new Pose(Vector3.zero, Quaternion.Euler(180, 0, 0)));
        Set("capturePoseValid", true);
        Set("headTracked", true);
        ConfigureImages(false);
        receiver.RecognitionAccepted += _ => accepted++;

        Refresh();
        Refresh();
        Require(!FindTarget().tracked && !controller.selected, "Fixture bypassed the initial track confirmation");
        Refresh();
        var actor = FindTarget();
        float axialDepth = Vector3.Dot(actor.transform.position - camera.position, camera.forward);
        Require(actor && actor.tracked && !actor.virtualTarget && !controller.selected
            && Mathf.Abs(axialDepth - setup.referenceDepthMetres) < .08f, "Real target did not confirm at the tested depth");
        Trace.Add(FormattableString.Invariant($"initialTrack={actor.instanceId} axialMetres={axialDepth:F3} beforeSelection=True"));
        var detection = JsonUtility.FromJson<DetectionFrameMessage>(replies[next-1]).detections
            .Single(d => d.instance_id == setup.instanceId);
        var pixel = new Vector2((detection.x1+detection.x2)*.5f, (detection.y1+detection.y2)*.5f);
        var relative = actor.transform.position - camera.position;
        var projected = new Vector2(k[2] + k[0]*Vector3.Dot(relative,camera.right)/axialDepth,
                                    k[3] - k[1]*Vector3.Dot(relative,camera.up)/axialDepth);
        float error = Vector2.Distance(projected,pixel);
        Trace.Add(FormattableString.Invariant($"source=({pixel.x:F3},{pixel.y:F3}) projected=({projected.x:F3},{projected.y:F3}) errorPixels={error:F3} syntheticCamera=True"));
        Require(error < .72f, "Tree anchor fails camera projection (nearest pixel tolerance)");
        return actor.transform.position;
    }

    public static void Selected(ParkActor actor)
    {
        Require(actor == FindTarget() && actor.tracked && !actor.virtualTarget, "Selection changed the original PICF instance");
        Trace.Add($"selected={actor.instanceId} from=productionPointPinch syntheticHands=True");
    }

    public static void Refresh()
    {
        Send(false);
        nextReplyTime = Time.unscaledTime + ReplyCadenceSeconds;
    }

    public static void Lose()
    {
        ConfigureImages(true);
        Send(true);
        Require(receiver.Status == "NO_TARGET" && !FindTarget().tracked, "Actual empty PICF reply did not clear tracking");
        ConfigureImages(false);
    }

    public static void Pump(ParkActor actor)
    {
        if (Time.unscaledTime < nextReplyTime)
            return;
        Refresh();
        Require(actor == FindTarget() && actor.tracked, "Real PICF refresh lost or replaced the selected Tree");
    }

    public static void Finish(string output, ParkActor actor)
    {
        Require(actor == FindTarget() && actor.tracked && !actor.virtualTarget && accepted == next && accepted > 30,
            "Incomplete real-tree PICF replay during shared HCI effects");
        Trace.Add($"acceptedReplies={accepted} stableSelectedId={setup.instanceId} repeatedStereoPair=True");
        File.WriteAllLines(Path.Combine(output, "public-picf-chain.txt"), Trace);
    }

    public static void SaveFailure(string output)
    {
        File.WriteAllLines(Path.Combine(output, "public-picf-chain.txt"), Trace);
    }

    static void Send(bool empty)
    {
        Require(next < replies.Length, "Exhausted recorded Tree PICF responses");
        string raw = replies[next];
        var reply = JsonUtility.FromJson<DetectionFrameMessage>(raw);
        Require(reply.frame_id == next + 1 && reply.scene == "tree" && reply.status == "OK"
            && (reply.frame_id == setup.emptyFrame) == empty, "Original Tree PICF reply order differs");
        Require(empty ? reply.detections.Length == 0 : reply.detections.Count(target => target.instance_id == setup.instanceId
            && target.class_name == "Tree" && target.confidence >= .5f) == 1, "Original Tree PICF reply content changed");
        Set("waiting", true);
        Set("expected", reply.frame_id);
        Set("capturedAt", Time.realtimeSinceStartup);
        Set("capturePoseValid", true);
        Set("headTracked", true);
        receiver.Receive(raw);
        next++;
        Require(accepted == next, "Scene receiver rejected an original PICF response");
        var actor = FindTarget();
        Trace.Add(FormattableString.Invariant($"frame={reply.frame_id} status={receiver.Status} tracked={(actor && actor.tracked)}"));
    }

    static ParkActor FindTarget() => UnityEngine.Object.FindObjectsByType<ParkActor>(FindObjectsInactive.Include,
        FindObjectsSortMode.None).SingleOrDefault(actor => actor.instanceId == setup.instanceId);

    static void ConfigureImages(bool empty)
    {
        Set("left", empty ? emptyLeft : left);
        Set("right", empty ? emptyRight : right);
    }

    static byte[] Image(string name)
    {
        byte[] bytes = File.ReadAllBytes(Path.Combine(DirectoryName, name));
        Require(bytes.Length == 640 * 480, "Invalid stereo fixture buffer: " + name);
        return bytes;
    }

    static string Read(string name) => File.ReadAllText(Path.Combine(DirectoryName, name));

    static void Set(string name, object value)
    {
        var field = typeof(ParkStereoReceiver).GetField(name, BindingFlags.Instance | BindingFlags.NonPublic);
        Require(field != null, "Missing receiver fixture field: " + name);
        field.SetValue(receiver, value);
    }

    static void Require(bool state, string description)
    {
        if (!state) throw new InvalidOperationException(description);
    }
}
