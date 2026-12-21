using System;
using Perception;
using UnityEngine;
using Unity.XR.PXR;
using Stopwatch = System.Diagnostics.Stopwatch;

// Deterministic editor replay. No network, device or display timing is included.
public static class FollowPerformanceChecks
{
    public static void Run()
    {
        var left = new byte[640 * 480];
        var right = new byte[left.Length];
        new System.Random(42).NextBytes(left);
        for (int y = 0; y < 480; y++)
            Array.Copy(left, y * 640 + 24, right, y * 640, 616);
        CheckPairing();
        CheckStereoRates();
        CheckRequests();
        CheckDepthReuse(left, right);
        CheckMotion();
        CheckShortTrack();
        const int count = 40;
        var timer = new Stopwatch();
        for (int i = 0; i < 4; i++) Measure(left, right);
        long before = GC.GetAllocatedBytesForCurrentThread();
        timer.Start();
        for (int i = 0; i < count; i++) Measure(left, right);
        timer.Stop();
        long bytes = GC.GetAllocatedBytesForCurrentThread() - before;
        Debug.Log($"[FollowBench] depthBytes={bytes/count} depthMs={timer.Elapsed.TotalMilliseconds/count:F3}");
        foreach (float hz in new[] { 6.4f, 15f, 30f })
            foreach (int fps in new[] { 30, 72, 90 })
                Replay(hz, fps);
        Replay(60, 90);
        Debug.Log("FOLLOW_PERFORMANCE_CHECKS_PASS");
    }

    static void CheckStereoRates()
    {
        const XrCameraImageFpsPICO low = XrCameraImageFpsPICO.XR_CAMERA_IMAGE_FPS_30_PICO;
        const XrCameraImageFpsPICO high = XrCameraImageFpsPICO.XR_CAMERA_IMAGE_FPS_60_PICO;
        var both = new[] { low, high };
        var slow = new[] { low };
        Require(PicoStereoCapture.SelectStereoRate(60, both, both, out bool fallback) == high && fallback,
            "Dual 60 Hz support ignored");
        Require(PicoStereoCapture.SelectStereoRate(60, both, slow, out _) == low &&
            PicoStereoCapture.SelectStereoRate(60, slow, both, out _) == low &&
            PicoStereoCapture.SelectStereoRate(10, both, both, out _) == low, "Unsafe camera rate");
        bool incompatible = false;
        try { PicoStereoCapture.SelectStereoRate(60, new[] { high }, slow, out _); }
        catch (NotSupportedException) { incompatible = true; }
        Require(incompatible, "Accepted mismatched stereo rates");
        foreach (int fps in new[] { 72, 90 })
        {
            double deadline = 0;
            int sent = 0;
            for (int frame = 0; frame < fps * 10; ++frame)
            {
                double now = frame / (double)fps;
                if (now < deadline) continue;
                deadline = PicoYoloFrameSender.NextStereoDeadline(now, deadline, 60);
                ++sent;
            }
            Require(sent == 600 && PicoYoloFrameSender.NextStereoDeadline(15, deadline, 60) > 15,
                $"60 Hz scheduling failed at {fps} Hz");
            Debug.Log($"STEREO_RATE_CHECK_PASS simulatedUnityHz={fps} targetHz=60 slots={sent} seconds=10");
        }
    }

    static void Require(bool ok, string message)
    {
        if (!ok) throw new Exception(message);
    }

    static void CheckRequests()
    {
        var queue = new StereoRequestBuffer();
        StereoRequestBuffer.Request Frame(int id) => new StereoRequestBuffer.Request {
            id = id, timestampNs = id * 33_333_333L, capturedAt = id / 30f, left = new byte[] { (byte)id },
            right = new byte[] { (byte)(id + 10) }, head = new Pose(Vector3.right * id, Quaternion.identity)
        };
        var a = Frame(1); var b = Frame(2);
        queue.Add(a);
        Require(!queue.CanAdd(a.timestampNs), "Duplicate exposure accepted");
        queue.Add(b);
        Require(queue.Retains(a.left) && queue.Retains(b.left) && !queue.CanAdd(100000000),
            "Reused live gray pair or exceeded capacity");
        Require(!queue.TryTake(1, 480, 640, .1f, .3f, out _) && queue.Count == 2,
            "Wrong dimensions consumed a pair");
        Require(queue.TryTake(1, 640, 480, .1f, .3f, out var r) && r.left == a.left &&
            r.right == a.right && r.head.position.x == 1 && queue.Retains(b.left),
            "Newer pair replaced the first reply");
        queue.Add(Frame(3));
        Require(queue.TryTake(3, 640, 480, .15f, .3f, out r) && r.left[0] == 3 && r.right[0] == 13 &&
            !queue.TryTake(2, 640, 480, .16f, .3f, out _) && queue.Count == 0, "Stale result rewound pose");
        queue.Add(Frame(4)); queue.Add(Frame(5));
        Require(queue.Expire(.45f, .3f) == 1 && queue.Count == 1, "Wrong timeout window");
        queue.Cancel(5);
        Require(queue.Count == 0, "Failed send not released");
        queue.Add(Frame(6)); queue.Clear();
        Require(!queue.TryTake(6, 640, 480, .25f, .3f, out _), "Reset did not invalidate old frame");
        Debug.Log("STEREO_REQUEST_WINDOW_PASS");
    }

    static void CheckShortTrack()
    {
        var tracker = new ShortVisualTrack();
        var source = new byte[640 * 480];
        var next = new byte[source.Length];
        var patch = new byte[32 * 80];
        new System.Random(91).NextBytes(patch);
        var box = new Rect(300, 200, 32, 80);
        void Draw(byte[] frame, int dx, int dy)
        {
            for (int y = 0; y < 80; y++)
                Array.Copy(patch, y * 32, frame, (200 + dy + y) * 640 + 300 + dx, 32);
        }
        Draw(source, 0, 0);
        Draw(next, 17, -9);
        tracker.Capture(source, box, 1);
        Require(tracker.TryFind(next, 1.07f, 1, Vector2.zero, out var found) &&
            found.center == box.center + new Vector2(17, -9), "Local translation failed");
        Require(!tracker.CanSearch(1.07f, 1) && !tracker.CanSearch(1.06f, 1) &&
            !tracker.CanSearch(1.12f, 1.1f) && !tracker.CanSearch(1.401f, 1) &&
            !tracker.CanSearch(float.NaN, 1),
            "Local search reused stale or superseded evidence");
        Array.Fill(next, (byte)127);
        Require(!tracker.TryFind(next, 1.14f, 1, Vector2.zero, out _), "Flat occluder followed");
        Draw(next, -20, 0); Draw(next, 21, 0);
        Require(!tracker.TryFind(next, 1.18f, 1, Vector2.zero, out _), "Identical targets confused");
        Require(tracker.TryFind(source, 1.28f, 1, Vector2.zero, out _) &&
            tracker.TryFind(source, 1.35f, 1, Vector2.zero, out _) &&
            !tracker.CanSearch(1.38f, 1), "Extended local search failed or exceeded five attempts");
        tracker.Capture(source, box, 1);
        Array.Clear(next, 0, next.Length);
        Draw(next, 2, 0);
        var steady = Vector2.right * 60;
        Require(tracker.TryFind(next, 1.033f, 1, steady, out _, true), "Small step lost");
        tracker.ConfirmLocalUpdate();
        for (int i = 2; i <= 4; i++)
        {
            Array.Clear(next, 0, next.Length);
            Draw(next, 2*i-18, 0);
            Require(!tracker.TryFind(next, 1+.033f*i, 1, steady, out _, true),
                "A lookalike replaced the tracked lighter");
        }
        Array.Clear(next, 0, next.Length);
        Draw(next, 10, 0);
        Require(tracker.TryFind(next, 1.165f, 1, steady, out _, true),
            "A rejected offset polluted recovery of the original target");
        bool Step(int ms, int x, int y, Vector2 guide, bool adaptive = true)
        {
            Array.Clear(next, 0, next.Length);
            Draw(next, x, y);
            return tracker.TryFind(next, 1 + ms * .001f, 1, guide, out var match, true, adaptive)
                && match.center == box.center + new Vector2(x, y);
        }
        var turnGuide = new Vector2(-100, -390);
        foreach (bool adaptive in new[] { false, true })
        {
            tracker.Capture(source, box, 1);
            foreach (var p in new[] { (33,-4,-12), (68,-8,-17), (98,-11,-16) })
            {
                Require(Step(p.Item1, p.Item2, p.Item3, turnGuide, adaptive), "Turn setup failed");
                tracker.ConfirmLocalUpdate();
            }
            Array.Clear(next, 0, next.Length);
            Require(!tracker.TryFind(next, 1.134f, 1, turnGuide, out _, true, adaptive), "Occluder matched");
            Require(Step(168, -8, -11, turnGuide, adaptive) == adaptive && tracker.RecoveryCandidate == adaptive,
                "Turn recovery failed or changed the legacy guard");
            if (!adaptive) continue;
            Require(tracker.CheckRecovery(Vector3.forward, .01f, 5, .1f), "Strong stereo recovery failed");
            tracker.ConfirmLocalUpdate();
            foreach (var p in new[] { (196,-8,-9), (232,-5,-5), (268,-4,0) })
            {
                Require(Step(p.Item1, p.Item2, p.Item3, turnGuide) && !tracker.RecoveryCandidate,
                    "Recovery did not rejoin the normal trajectory");
                tracker.ConfirmLocalUpdate();
            }
        }
        tracker.Capture(source, box, 1);
        var fastGuide = new Vector2(-703, 758);
        Require(Step(34, -20, 18, fastGuide), "Fast seed failed");
        tracker.ConfirmLocalUpdate();
        // The synthetic template is wider than the recording, so use a
        // 28 px step to cross its 14.4 px residual threshold.
        Require(Step(67, -40, 38, fastGuide) && tracker.RecoveryCandidate, "Aligned fast motion lost");
        Require(tracker.CheckRecovery(Vector3.forward, .01f, 5, .1f), "Fast stereo recovery failed");
        tracker.ConfirmLocalUpdate();
        Require(Step(103, -57, 50, fastGuide), "Fast motion did not continue");
        tracker.Capture(source, box, 1);
        Require(!Step(34, 30, 0, Vector2.zero), "Recovery bypassed an unsupported first jump");
        Require(Step(66, 4, 0, steady), "Straight track setup failed");
        tracker.ConfirmLocalUpdate();
        Array.Clear(next, 0, next.Length);
        Require(!tracker.TryFind(next, 1.099f, 1, steady, out _, true, true) &&
            !Step(132, -10, 0, steady) && !Step(165, -8, 0, steady), "Lookalike entered after a miss");
        Debug.Log("LOCAL_ADAPTIVE_MOTION_PASS");
        // Cache bounds at a clipped search and the direct-read fallback.
        foreach (var bounds in new[] { new Rect(5,5,32,80), new Rect(603,395,32,80),
                                      new Rect(88,70,440,340) })
        {
            var image = new byte[640*480];
            new System.Random(8).NextBytes(image);
            tracker.Capture(image, bounds, 1);
            Require(tracker.TryFind(image, 1.035f, 1, Vector2.zero, out var same, true) &&
                same.Equals(bounds), "Cached ROI or oversize fallback changed a stationary target");
        }
        Debug.Log("LOCAL_SEARCH_CONTINUITY_AND_BOUNDS_PASS");
        tracker.Capture(source, box, 1);
        Require(tracker.TryFind(source, 1.4f, 1, Vector2.zero, out _) &&
            !tracker.CanSearch(1.41f, 1), "Local measurement refreshed its own expiry");
        foreach (int limit in new[] { 8, 10, 12 })
        {
            tracker.Capture(source, box, 1);
            for (int attempt = 1; attempt <= limit; attempt++)
            {
                Require(tracker.TryFind(source, 1 + .025f * attempt, 1, Vector2.zero, out _),
                    "Ended local tracking before the earned limit");
                if (attempt == 5 || attempt == 6 || (attempt == 7 && limit >= 10) ||
                    (attempt == 10 && limit >= 12))
                    tracker.ConfirmLocalUpdate();
                Require(!tracker.CanSearch(1.401f, 1), "Adaptive search moved the expiry");
            }
            Require(!tracker.CanSearch(1.35f, 1), "2D success renewed a stale stereo confirmation");
        }
        Debug.Log("ADAPTIVE_STEREO_LIMITS_PASS");
        var blank = new byte[source.Length];
        tracker.Capture(blank, box, 1);
        Require(!tracker.CanSearch(1.1f, 1), "Textureless template retained the last identity");
        tracker.Capture(source, box, 1);
        tracker.Reset();
        Require(!tracker.CanSearch(1.21f, 1), "Reset retained local tracking");
        Array.Clear(next, 0, next.Length);
        Draw(next, 54, 0);
        var velocity = new Vector2(540, 0);
        void Search()
        {
            tracker.Capture(source, box, 2);
            Require(tracker.TryFind(next, 2.1f, 2, velocity, out var moved) &&
                moved.center == box.center + Vector2.right * 54, "Velocity-guided search failed");
        }
        Search();
        var timer = new Stopwatch();
        long before = GC.GetAllocatedBytesForCurrentThread();
        timer.Start();
        for (int i = 0; i < 20; i++) Search();
        timer.Stop();
        long bytes = GC.GetAllocatedBytesForCurrentThread() - before;
        Debug.Log($"[FollowBench] localBytes={bytes/20} localMs={timer.Elapsed.TotalMilliseconds/20:F3}");
        Debug.Log("SHORT_VISUAL_TRACK_CHECKS_PASS");
    }

    static void CheckPairing()
    {
        var pairs = new StereoPairBuffer();
        pairs.Next(true).timestamp = 100_000_000;
        pairs.Next(true).timestamp = 133_000_000;
        pairs.Next(false).timestamp = 105_000_000;
        Require(pairs.TryPeek(out var l, out var r) && l.timestamp == 100_000_000,
            "Delayed eye could not use the previous exposure at the 5ms boundary");
        pairs.Consume(l.timestamp, r.timestamp);
        Require(!pairs.TryPeek(out _, out _), "Replayed an old pair");
        pairs.Next(false).timestamp = 139_000_000;
        Require(!pairs.TryPeek(out _, out _) && pairs.Unmatched == 1, "6ms mismatch accepted");
        pairs.Next(true).timestamp = 140_000_000;
        Require(pairs.TryPeek(out _, out _), "Discarded the newer unmatched eye");
        pairs.Next(true).timestamp = 173_000_000;
        pairs.Next(false).timestamp = 174_000_000;
        Require(pairs.TryPeek(out l, out r) && l.timestamp == 173_000_000, "Preferred stale pair");
        pairs.Consume(l.timestamp, r.timestamp);
        Require(!pairs.TryPeek(out _, out _), "Replayed a superseded pair");
        const int stride = 640 * 4 + 32;
        var eye = pairs.Next(true);
        eye.Prepare(1, stride, stride * 480);
        eye.pixels[479 * stride] = 255;
        eye.pixels[2] = 255;
        var gray = new byte[640 * 480];
        var rgba = new byte[gray.Length * 4];
        eye.Convert(gray, rgba);
        Require(gray[0] == 76 && gray[479 * 640] == 28 &&
            rgba[0] == 255 && rgba[479 * 640 * 4 + 2] == 255, "Incorrect row stride or orientation");
    }

    static void CheckDepthReuse(byte[] left, byte[] right)
    {
        var cache = new StereoMeasurementCache();
        var a = new ObjectDetectionEvent("Lighter", .9f, 320, 240, 1, 306, 210, 334, 270);
        var b = new ObjectDetectionEvent("Lighter", .9f, 325, 240, 1, 311, 210, 339, 270);
        StereoMeasurementCache.Measurement Get(long id, ObjectDetectionEvent d, byte[] other)
        {
            Require(cache.TryMeasure(id, d, true, left, other, 407f, .06392f, true, out var m),
                "Valid box rejected");
            return m;
        }
        var first = Get(1, a, right);
        var other = Get(1, b, right);
        var repeat = Get(1, a, right);
        Require(first.depth.valid && repeat.depth.depthMeters == first.depth.depthMeters &&
            first.samples != null && first.samples == repeat.samples && first.samples != other.samples &&
            cache.Computations == 2 && cache.Hits == 1, "Depth cache mixed two boxes or computed twice");
        var flat = new byte[left.Length];
        Require(!Get(2, a, flat).depth.valid && !Get(2, a, flat).depth.valid &&
            cache.Computations == 3 && cache.Hits == 2, "Stale depth or repeated failed match");

        ObjectDetectionEvent Box(float w, float h) => new ObjectDetectionEvent("Lighter", .91f, 320, 240, 3,
            320-w/2, 240-h/2, 320+w/2, 240+h/2);
        var narrow = Box(20, 60);
        Require(Get(3, narrow, right).tooSmall, "Pre-summon narrow-box policy changed");
        Require(cache.TryMeasure(3, narrow, true, left, right, 407f, .06392f, true, out var result, true) &&
            result.narrow && result.depth.valid && Mathf.Abs(result.depth.disparityPixels-24)<.6f,
            "20 px box did not recover known disparity");
        foreach (var sample in result.samples)
            Require(sample.x >= 318 && sample.x <= 322, "Narrow patch centre moved outside the inner columns");
        foreach (var small in new[] { Box(19.9f, 60), Box(20, 19.9f) })
            Require(cache.TryMeasure(4, small, true, left, right, 407f, .06392f, false, out var rejected, true)
                && rejected.tooSmall, "Undersized ROI bypassed patch margins");
        Require(cache.TryMeasure(4, narrow, true, left, flat, 407f, .06392f, false, out var missing, true) &&
            !missing.depth.valid, "Narrow ROI ignored missing disparity");
        // A 20 px foreground object at disparity 36 in front of a disparity-12 background.
        byte[] layered = new byte[left.Length];
        for (int y = 0; y < 480; y++)
        {
            Array.Copy(left, y*640+12, layered, y*640, 628);
            if (y >= 210 && y < 270) Array.Copy(left, y*640+310, layered, y*640+274, 20);
        }
        // The background copy also duplicates the exact foreground texture at
        // disparity 12. Two perfect matches must be rejected as ambiguous.
        Require(cache.TryMeasure(5, narrow, true, left, layered, 407f, .06392f, false, out var duplicate, true) &&
            !duplicate.depth.valid, "Duplicated texture gave a false depth");
        // Replace the disoccluded strip with independent background texture.
        for (int y = 210; y < 270; y++) Array.Copy(left, y*640+510, layered, y*640+298, 20);
        Require(cache.TryMeasure(6, narrow, true, left, layered, 407f, .06392f, false, out var foreground, true) &&
            foreground.depth.valid && Mathf.Abs(foreground.depth.disparityPixels-36)<.6f,
            "Narrow patch matched background instead of foreground");
        Debug.Log("NARROW_STEREO_ROI_PASS");

        var selected = Get(7, a, right);
        int calls = cache.Computations;
        Require(cache.TryOverlay(7, b, true, out var extra, out bool cached) && !cached && !extra.depth.valid &&
            extra.box.width == 28 && cache.TryOverlay(7, a, true, out var same, out cached) &&
            cached && same.depth.valid && same.depth.depthMeters == selected.depth.depthMeters &&
            cache.TryOverlay(8, a, true, out var stale, out cached) && !cached && !stale.depth.valid &&
            cache.Computations == calls, "Overlay recomputed or borrowed another ROI's depth");
        Debug.Log("CACHE_ONLY_OVERLAY_PASS");
    }

    static void CheckMotion()
    {
        var follow = new TabletopVisualFollow { AverageMeasurements = true };
        follow.Reset(Vector3.zero);
        for (int i = 0; i < 20; i++)
            Require(follow.Observe(Vector3.right * (i % 2 == 0 ? .001f : -.001f), i * .1f),
                "Small static noise caused a loss");
        Require(follow.Position == Vector3.zero, "Small static noise moved the lighter");
        follow.Reset(Vector3.zero);
        Require(follow.Observe(Vector3.zero, 0) && follow.Observe(Vector3.right * .08f, .156f) &&
            follow.Observe(Vector3.right * .22f, .468f), "Single missed exposure forced reacquisition");
        Vector3 before = follow.Position;
        Require(!follow.Observe(Vector3.one, .468f) && !follow.Observe(Vector3.one, .4f) &&
            !follow.Observe(Vector3.one, .624f) && follow.Position == before, "Bad sample moved the target");
        Require(follow.Observe(Vector3.right * .23f, .78f), "Normal sample after outlier rejected");
        Require(!follow.Observe(Vector3.one, .88f) && !follow.Observe(Vector3.one, 1.45f) &&
            !follow.Observe(Vector3.one, 1.55f) && follow.Observe(Vector3.one, 1.65f),
            "Old jump counted toward reacquisition after a long gap");
        Require(!follow.Observe(Vector3.zero, 1.75f) && follow.Observe(Vector3.zero, 1.85f),
            "A confirmed relocation while tracking must need two consistent samples");
        follow.Reset(Vector3.zero);
        for (int i = 0; i < 4; i++)
            Require(follow.Observe(Vector3.right * (i * .05f), i * .1f), "Steady motion blocked");
        float lead = follow.Prediction(.34f, .1f).x;
        Require(lead > 0 && lead <= .01501f && follow.Prediction(.34f, 0) == Vector3.zero &&
            follow.Prediction(1f, .1f) == Vector3.zero, "Unbounded prediction or drift");
        Require(follow.Observe(Vector3.right * .15f, .4f) && follow.Prediction(.44f, .035f) == Vector3.zero &&
            follow.Observe(Vector3.right * .1f, .5f) && follow.Prediction(.54f, .035f) == Vector3.zero,
            "Lead survived stop or reversal");
        foreach (int fps in new[] { 30, 60, 90 })
        {
            Vector3 p = Vector3.zero;
            for (int i = 0; i < fps / 10; i++)
            {
                var next = TabletopVisualFollow.RenderStep(p, Vector3.right, 1f / fps, .03f);
                Require(next.x >= p.x && next.x <= 1, "Display overshot");
                p = next;
            }
            Require(Mathf.Abs(p.x - (1f - Mathf.Exp(-.1f / .03f))) < .0001f, "FPS-dependent smoothing");
        }
    }

    static void Measure(byte[] left, byte[] right)
    {
        var result = StereoPatchMatcher.EstimateDepth(left, right, 640, 480, 320, 240, 407, .06392f, 3, 7);
        if (!result.valid || Mathf.Abs(result.disparityPixels - 24) > .5f)
            throw new Exception("Shifted stereo pair failed");
    }

    static float PathAt(float time)
    {
        // 0.5 m/s, stop for half a second, reverse, stop.
        return .5f * (Mathf.Clamp(time - .5f, 0, 1) - Mathf.Clamp(time - 2, 0, 1));
    }

    static void Replay(float hz, int fps)
    {
        var follow = new TabletopVisualFollow { AverageMeasurements = true };
        follow.Reset(Vector3.zero);
        int sample = 0, accepted = 0;
        float maxStep = 0, error = 0;
        Vector3 display = Vector3.zero;
        for (int frame = 0; frame < fps * 4; frame++)
        {
            float now = frame / (float)fps;
            if (sample / hz <= now)
            {
                float captured = sample++ / hz;
                if (follow.Observe(Vector3.right * PathAt(captured), captured, now)) accepted++;
            }
            Vector3 previous = display;
            display = TabletopVisualFollow.RenderStep(display, follow.Position, 1f / fps, follow.RenderTimeConstant);
            maxStep = Mathf.Max(maxStep, Vector3.Distance(display, previous));
            error += Mathf.Abs(display.x - PathAt(now));
        }
        Require(accepted == sample && error / (fps * 4) < .03f && maxStep < .07f,
            $"Synthetic trajectory regression at {hz} Hz and {fps} FPS");
        Debug.Log($"[FollowBench] hz={hz} fps={fps} accepted={accepted}/{sample} meanErrorMm={error*1000/(fps*4):F2} maxStepMm={maxStep*1000:F2}");
    }
}
