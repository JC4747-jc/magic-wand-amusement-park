using System;
using System.IO;
using Perception;
using UnityEngine;

public static class FollowClipChecks
{
    static void Check(bool ok, string reason)
    {
        if (!ok) throw new Exception("Follow clip " + reason);
    }

    public static void Run()
    {
        var clip = new FollowClip(Path.GetFullPath(".codex-tmp/clip-checks"), 1);
        try
        {
            var pair = new StereoRequestBuffer.Request {
                id = 123, timestampNs = 1234567890123456L, capturedAt = 1.1f, queuedAt = 1.12f,
                head = new Pose(new Vector3(.1f, .2f, .3f), Quaternion.Euler(2, 10, 3)),
                camera = new Pose(Vector3.zero, Quaternion.Euler(180, 0, 0)),
                left = new byte[FollowClip.EyeBytes], right = new byte[FollowClip.EyeBytes],
                intrinsics = new Vector4(400, 400, 320, 240), baseline = .036f };
            new System.Random(16).NextBytes(pair.left);
            for (int y = 0; y < 480; y++)
                Array.Copy(pair.left, y * 640 + 24, pair.right, y * 640, 616);
            var box = new ObjectDetectionEvent("Lighter", .9f, 320, 240, 1, 304, 196, 336, 284);
            var cache = new StereoMeasurementCache();
            var filter = new TabletopVisualFollow { AverageMeasurements = true };
            for (int i = 0; i < 3; i++)
            {
                if (i == 2)
                {
                    Array.Clear(pair.left, 0, pair.left.Length);
                    Array.Clear(pair.right, 0, pair.right.Length);
                }
                float now = pair.capturedAt + .035f;
                clip.Capture(pair, pair.timestampNs + 1000, true, now - .01f);
                clip.Record(new FollowClip.Reply { kind = "reply", stamp = pair.timestampNs, id = pair.id,
                    boxes = i == 1 ? Array.Empty<FollowClip.Box>() : new[] { new FollowClip.Box {
                        label = box.className, confidence = box.confidence, x1 = box.x1, x2 = box.x2, y1 = box.y1, y2 = box.y2 } },
                    at = now });
                Check(cache.TryMeasure(pair.id, box, true, pair.left, pair.right, 400, .036f, true,
                    out var measurement, follow: new StereoFollowDepth { enabled = i > 0, earlyExit = i == 1,
                        expectedZ = .6f, age = .05f }) && measurement.depth.valid == (i < 2), "synthetic depth");
                Check(measurement.samples.Length == (i == 0 ? 9 : 15) &&
                    (i != 1 || measurement.depth.attemptedSamples == 5), "capture sampling");
                if (i == 1)
                    clip.Record(new FollowClip.Search { kind = "search", at = now, stamp = pair.timestampNs,
                        id = pair.id, attempt = 1, seedAt = 1.1f, matched = true, guardJumps = true,
                        adaptiveMotion = true, box = measurement.box });
                clip.Measured(i == 1 ? "local" : "yolo", pair.id, pair.timestampNs, measurement, now, i == 1 ? 1 : 0);
                if (i == 2) break;
                var raw = StereoYoloLocator.ProjectMeasurement(measurement, pair.intrinsics, pair.camera, pair.head);
                if (i == 0) filter.Reset(raw + Vector3.left * .01f);
                var history = new TabletopVisualFollow.History(filter);
                var before = filter.Position;
                bool applied = i == 0 ? filter.Observe(raw, pair.capturedAt, now) :
                    (bool)typeof(TabletopVisualFollow).GetMethod("ContinueLocally",
                        System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic)
                        .Invoke(filter, new object[] { raw, pair.capturedAt, now });
                Check(applied, "synthetic filter");
                clip.Record(new FollowClip.Observation { kind = "filter", at = now, stamp = pair.timestampNs,
                    id = pair.id, before = history, applied = true, raw = raw, filtered = filter.Position,
                    local = i == 1, capturedAt = pair.capturedAt });
                clip.Record(new FollowClip.Display { kind = "display", at = now + .01f, stamp = pair.timestampNs,
                    id = pair.id, before = before, target = filter.Position, dt = .014f, tau = .03f,
                    anchor = TabletopVisualFollow.RenderStep(before, filter.Position, .014f, .03f) });
                pair.timestampNs += 50000000;
                pair.id++;
                pair.capturedAt += .05f;
                pair.queuedAt += .05f;
                pair.head.position += Vector3.right * .003f;
            }
            clip.Capture(default, 0, false, 1.3f);
            clip.Capture(pair, 0, false, 6);
            Check(clip.Count == 3 && clip.Dropped == 1 && !clip.Due(5.99f) && clip.Due(6), "bounds");
        }
        finally { clip.Stop(1.4f, "test"); }
        clip.Stop(2, "duplicate");
        Check(clip.Writer.Wait(10000), "worker timeout");
        var result = FollowClipReplay.Replay(clip.DirectoryPath);
        Check(result.pairs == 3 && result.depths == 3 && result.valid == 2 && result.applied == 2 &&
            result.searches == 1 && result.displays == 2 && result.differences == 0 &&
            result.unmatched == 0, result.ToString());
        Debug.Log("FOLLOW_CLIP_ROUNDTRIP_PASS " + result + " " + clip.DirectoryPath);
    }
}
