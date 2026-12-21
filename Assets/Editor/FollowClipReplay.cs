using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using Perception;
using UnityEngine;

// Replay the same matcher, world projection, filter and render step used by the APK.
// Recorded ROIs are inputs. There is no PC detector or headset dependency at replay time.
public static class FollowClipReplay
{
    public sealed class Result
    {
        public int pairs, searches, depths, valid, observations, applied, displays, unmatched, differences;
        public float worstDepthMm, worstPointMm, worstFilterMm, worstDisplayMm;
        public override string ToString() => FormattableString.Invariant(
            $"pairs={pairs} searches={searches} depth={depths} valid={valid} observations={observations} applied={applied} displays={displays} unmatched={unmatched} differences={differences} maxMm(depth,point,filter,display)={worstDepthMm:F4},{worstPointMm:F4},{worstFilterMm:F4},{worstDisplayMm:F4}");
    }

    public static void Run()
    {
        var args = Environment.GetCommandLineArgs();
        int i = Array.IndexOf(args, "-followClip");
        if (i < 0 || i + 1 >= args.Length) throw new ArgumentException("Pass -followClip <directory>");
        var result = Replay(Path.GetFullPath(args[i + 1]));
        Debug.Log("FOLLOW_CLIP_REPLAY " + result);
        if (result.differences != 0) throw new InvalidDataException("Replay differences. See replay.csv.");
    }

    [UnityEditor.MenuItem("Tools/Virtual Lighter/Replay stereo clip")]
    static void PickClip()
    {
        string path = UnityEditor.EditorUtility.OpenFolderPanel("Choose folder containing done.json",
            Path.GetFullPath(".codex-tmp/follow-captures"), "");
        if (string.IsNullOrEmpty(path)) return;
        Debug.Log("FOLLOW_CLIP_REPLAY " + Replay(path));
    }

    static string F(float x) => x.ToString("R", CultureInfo.InvariantCulture);
    static string V(Vector3 v) => F(v.x) + "," + F(v.y) + "," + F(v.z);
    static float Mm(Vector3 a, Vector3 b) => 1000f * Vector3.Distance(a, b);

    public static Result Replay(string directory)
    {
        var info = JsonUtility.FromJson<FollowClip.Summary>(File.ReadAllText(Path.Combine(directory, "done.json")));
        using var input = File.OpenRead(Path.Combine(directory, "pairs.gray"));
        if (info.format != 1 || info.pairs < 0 || info.pairs > FollowClip.MaxPairs ||
            input.Length != (long)info.pairs * FollowClip.EyeBytes * 2)
            throw new InvalidDataException("Incomplete or incompatible stereo clip");
        var stats = new Result();
        var pairs = new Dictionary<long, FollowClip.Pair>();
        var points = new Dictionary<(long, bool), Vector3>();
        var samples = new StereoPatchMatcher.Sample[9];
        var left = new byte[FollowClip.EyeBytes];
        var right = new byte[FollowClip.EyeBytes];
        var tracker = new ShortVisualTrack();
        float seedAt = float.NaN;
        int attempt = 0, currentIndex = -1;
        long yoloStamp = -1;
        Rect yoloBox = default;
        void LoadPair(int index)
        {
            if (index == currentIndex) return;
            input.Position = (long)index * 2 * FollowClip.EyeBytes;
            ReadEye(left);
            ReadEye(right);
            currentIndex = index;
        }
        void ReadEye(byte[] pixels)
        {
            int i = 0;
            while (i < pixels.Length)
            {
                int n = input.Read(pixels, i, pixels.Length - i);
                if (n == 0) throw new EndOfStreamException("Truncated stereo pair");
                i += n;
            }
        }
        using var csv = new StreamWriter(Path.Combine(directory, "replay.csv"));
        csv.WriteLine("at_s,frame_id,stamp_ns,stage,source,accepted,input_x,input_y,input_z,recorded_x,recorded_y,recorded_z,replay_x,replay_y,replay_z,error_mm,different");
        foreach (var line in File.ReadLines(Path.Combine(directory, "trace.jsonl")))
        {
            var e = JsonUtility.FromJson<FollowClip.Entry>(line);
            string prefix = $"{F(e.at)},{e.id},{e.stamp},{e.kind},";
            switch (e.kind)
            {
                case "pair":
                    var p = JsonUtility.FromJson<FollowClip.Pair>(line);
                    if (p.index != stats.pairs++ || p.index >= info.pairs || p.stamp <= 0)
                        throw new InvalidDataException("Invalid pair order or timestamp");
                    pairs.Add(p.stamp, p);
                    break;
                case "search":
                {
                    var search = JsonUtility.FromJson<FollowClip.Search>(line);
                    if (seedAt != search.seedAt || search.attempt != attempt + 1 ||
                        !pairs.TryGetValue(e.stamp, out var pair) || e.id != pair.id)
                    {
                        // No guessing when recording started after the seed or lost an intermediate pair.
                        stats.unmatched++;
                        seedAt = float.NaN;
                        break;
                    }
                    LoadPair(pair.index);
                    bool eligible = tracker.CanSearch(pair.capturedAt, seedAt);
                    bool hit = tracker.TryFind(left, pair.capturedAt, seedAt, search.velocity, out var box,
                        search.guardJumps, search.adaptiveMotion);
                    bool mismatch = !eligible || hit != search.matched || (hit && !box.Equals(search.box)) ||
                        tracker.RecoveryCandidate != search.recovery;
                    attempt++;
                    stats.searches++;
                    if (mismatch) stats.differences++;
                    csv.WriteLine(prefix + $"local,{hit},,,,,,,,,,,{mismatch}");
                    break;
                }
                case "depth":
                {
                    var d = JsonUtility.FromJson<FollowClip.Depth>(line);
                    var m = d.measurement;
                    if (m.tooSmall) break;
                    if (!pairs.TryGetValue(e.stamp, out var pair) || e.id != pair.id)
                    {
                        stats.unmatched++;
                        break; // capture started mid-request or storage pool was full
                    }
                    LoadPair(pair.index);
                    if (samples.Length != m.sampling.SampleCapacity)
                        samples = new StereoPatchMatcher.Sample[m.sampling.SampleCapacity];
                    var z = StereoPatchMatcher.EstimateDepth(left, right, 640, 480, m.u, m.v,
                        pair.intrinsics.x, pair.baseline, m.spreadX, m.spreadY, samples, m.sampling);
                    float diff = 1000 * Mathf.Abs(z.depthMeters - m.depth.depthMeters);
                    stats.depths++;
                    if (z.valid) stats.valid++;
                    stats.worstDepthMm = Mathf.Max(stats.worstDepthMm, diff);
                    bool mismatch = z.valid != m.depth.valid || z.acceptedSamples != m.depth.acceptedSamples ||
                        z.attemptedSamples != m.depth.attemptedSamples || z.matchedSamples != m.depth.matchedSamples ||
                        diff > .1f || Mathf.Abs(z.disparityPixels - m.depth.disparityPixels) > .001f ||
                        m.samples == null || m.samples.Length != samples.Length;
                    for (int j = 0; !mismatch && j < samples.Length; j++)
                    {
                        var a = samples[j]; var b = m.samples[j];
                        mismatch = a.x != b.x || a.y != b.y || a.valid != b.valid || a.inlier != b.inlier ||
                            a.verticalOffset != b.verticalOffset || Mathf.Abs(a.disparity - b.disparity) > .001f;
                    }
                    if (mismatch) stats.differences++;
                    // Depth rows use the Z columns only. Coordinates are metres.
                    csv.WriteLine(prefix + $"{d.source},{z.valid},,,,,,{F(m.depth.depthMeters)},,,{F(z.depthMeters)},{F(diff)},{mismatch}");
                    if ((d.source == "yolo" || d.source == "local") && z.valid && !m.depthConflict)
                    {
                        if (d.source == "yolo") { yoloStamp = e.stamp; yoloBox = m.box; }
                        m.depth = z;
                        points[(e.stamp, d.source == "local")] =
                            StereoYoloLocator.ProjectMeasurement(m, pair.intrinsics, pair.camera, pair.head);
                    }
                    break;
                }
                case "filter":
                {
                    var o = JsonUtility.FromJson<FollowClip.Observation>(line);
                    bool accepted = o.before.Replay(o.local, o.raw, o.capturedAt, o.at, out var filtered);
                    float diff = Mm(o.filtered, filtered);
                    bool mismatch = diff > .1f || accepted != o.applied;
                    if (points.TryGetValue((e.stamp, o.local), out var point))
                    {
                        float distance = Mm(point, o.raw);
                        stats.worstPointMm = Mathf.Max(distance, stats.worstPointMm);
                        mismatch |= distance > .1f;
                    }
                    else if (pairs.ContainsKey(e.stamp)) stats.unmatched++;
                    stats.observations++;
                    if (o.applied)
                    {
                        stats.applied++;
                        // Drive the next budget from actual accepted points, independent of replay errors.
                        if (o.local) tracker.ConfirmLocalUpdate();
                        else if (yoloStamp == o.stamp && pairs.TryGetValue(o.stamp, out var pair))
                        {
                            LoadPair(pair.index);
                            seedAt = o.capturedAt;
                            attempt = 0;
                            tracker.Capture(left, yoloBox, seedAt);
                        }
                        else seedAt = float.NaN;
                    }
                    stats.worstFilterMm = Mathf.Max(stats.worstFilterMm, diff);
                    if (mismatch) stats.differences++;
                    csv.WriteLine(prefix + $"{(o.local ? "local" : "yolo")},{accepted},{V(o.raw)},{V(o.filtered)},{V(filtered)},{F(diff)},{mismatch}");
                    break;
                }
                case "display":
                {
                    var d = JsonUtility.FromJson<FollowClip.Display>(line);
                    Vector3 predicted = TabletopVisualFollow.RenderStep(d.before, d.target, d.dt, d.tau);
                    float diff = Mm(d.anchor, predicted);
                    stats.displays++;
                    stats.worstDisplayMm = Mathf.Max(stats.worstDisplayMm, diff);
                    if (diff > .1f) stats.differences++;
                    csv.WriteLine(prefix + $"{(d.preview ? "preview" : "confirmed")},,{V(d.target)},{V(d.anchor)},{V(predicted)},{F(diff)},{diff > .1f}");
                    break;
                }
            }
        }
        if (stats.pairs != info.pairs) throw new InvalidDataException("Missing pair metadata");
        return stats;
    }
}
