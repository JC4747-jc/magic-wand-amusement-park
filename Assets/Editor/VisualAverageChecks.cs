using System;
using System.Reflection;
using Perception;
using UnityEngine;

public static class VisualAverageChecks
{
    static void Require(bool ok, string message) { if (!ok) throw new Exception(message); }
    static void Near(Vector3 actual, Vector3 expected, string message)
        => Require(Vector3.Distance(actual, expected) < .0001f, message);
    const BindingFlags Fields = BindingFlags.Instance | BindingFlags.NonPublic;
    static void Set(object obj, string field, object value) => obj.GetType().GetField(field, Fields).SetValue(obj, value);
    static void Invoke(object obj, string method) => obj.GetType().GetMethod(method, Fields).Invoke(obj, null);

    public static void Run()
    {
        var follow = new TabletopVisualFollow { AverageMeasurements = true };
        follow.Reset(Vector3.zero);
        Require(follow.Observe(Vector3.one * .01f, 1, 1.02f), "First visual sample rejected");
        Require(follow.Observe(Vector3.one * .02f, 1.1f, 1.12f), "Second visual sample rejected");
        Require(follow.Observe(Vector3.one * .03f, 1.2f, 1.22f), "Third visual sample rejected");
        Vector3 smoothed = follow.Position;
        Require(smoothed.x > .023f && smoothed.x < .03f, "Adaptive filter lags or overshoots");
        Near(smoothed, Vector3.one * smoothed.x, "Inconsistent three-axis motion");
        Require(!follow.Observe(Vector3.zero, 1.2f, 1.23f), "Duplicate capture changed average");
        Require(!follow.Observe(Vector3.zero, 1.19f, 1.23f), "Out-of-order capture changed average");
        var delayed = new TabletopVisualFollow { AverageMeasurements = true };
        delayed.Reset(Vector3.zero);
        Require(delayed.Observe(Vector3.right*.02f, 1.3f, 1.9f), "Delayed valid measurement rejected");
        Near(delayed.Position, Vector3.right*.02f, "Delayed measurement did not move target");
        Near(follow.Position, smoothed, "Rejected frames moved the target");
        Require(!follow.Observe(Vector3.one, 1.3f, 1.32f), "Single outlier entered average");
        Require(follow.Observe(Vector3.one * .04f, 1.4f, 1.42f), "Normal trajectory failed to recover");
        Require(follow.Position.x < .04f && follow.Position.x > .03f, "Outlier polluted averaging window");
        Vector3 held = follow.Position;
        Require(!follow.Observe(Vector3.one * .04f, 2, 2.02f), "Long visual loss bypassed reacquisition");
        Near(follow.Position, held, "First returning frame moved the target");
        Require(!follow.Observe(Vector3.one * .045f, 2.1f, 2.12f), "Only two recovery samples accepted");
        Require(follow.Observe(Vector3.one * .05f, 2.2f, 2.22f), "Third recovery sample rejected");
        Near(follow.Position, Vector3.one * .05f, "Expired samples pulled recovered target backward");
        Require(follow.SampleCount == 1, "Recovery retained old averaging history");
        follow.Reset(Vector3.zero);
        Require(!follow.Observe(Vector3.right * .2f, 3, 3.02f) &&
            !follow.Observe(Vector3.right * .245f, 3.15f, 3.17f) &&
            follow.Observe(Vector3.right * .29f, 3.3f, 3.32f), "Moving jump never confirmed");
        Near(follow.Position, Vector3.right * .29f, "Confirmed jump blended old location");
        follow.Reset(Vector3.zero);
        for (int i = 0; i < 20; i++) follow.Observe(Vector3.right * (i % 2 == 0 ? .001f : -.001f), 4+i*.1f, 4+i*.1f);
        Near(follow.Position, Vector3.zero, "Static noise moved visual target");
        Require(Mathf.Abs(follow.RenderTimeConstant - .037f) < .00001f, "Slow display response changed");
        follow.Reset(Vector3.zero);
        follow.Observe(Vector3.zero, 0);
        Require(follow.Observe(Vector3.right * .023f, .1f) &&
            Mathf.Abs(follow.RenderTimeConstant - .023f) < .00001f,
            "Fast display response did not engage at 0.23 m/s");
        Require(follow.MotionDisplayTimeConstant(.11f) == follow.RenderTimeConstant,
            "A single step was treated as steady movement");
        Require(follow.Observe(Vector3.right * .046f, .2f), "Second steady step was rejected");
        float reduced = follow.MotionDisplayTimeConstant(.21f);
        Require(Mathf.Abs(reduced - .95f * follow.RenderTimeConstant) < .0000001f,
            $"Steady display time was {reduced:R} from {follow.RenderTimeConstant:R}");
        Require(follow.MotionDisplayTimeConstant(.41f) == follow.RenderTimeConstant,
            "Steady-motion display smoothing survived stale input");
        Require(follow.Observe(Vector3.right * .023f, .3f) &&
            follow.MotionDisplayTimeConstant(.31f) == follow.RenderTimeConstant,
            "Display boost survived a reversal");
        Debug.Log("ADAPTIVE_MOTION_DISPLAY_PASS");
        CheckSlowFollow();
        CheckMotionMetrics();
        CheckRenderedVision();
        CheckLocalStereo();
        CheckLocalStereo(turnDisparity: 24);
        CheckLocalStereo(turnDisparity: 22);
        CheckLocalStereo(turnDisparity: 28);
        Debug.Log("LOCAL_STEREO_TURN_RECOVERY_PASS");
        Debug.Log("VISUAL_AVERAGE_CHECKS_PASS");
    }

    static void CheckSlowFollow()
    {
        var f = new TabletopVisualFollow { AverageMeasurements = true };
        Vector3 mm = Vector3.right * .001f;
        void Start()
        {
            f.Reset(Vector3.zero);
            Require(f.Observe(Vector3.zero, 0), "Slow follow seed rejected");
        }
        void Ramp(float hz, int first)
        {
            Start();
            for (int i = 1; i <= first; i++)
            {
                float t = i / hz;
                Require(f.Observe(mm * (10 * t), t, t + .08f), "Slow travel rejected");
                if (i < first) Require(f.Position.Equals(Vector3.zero), "Premature slow update");
                Require(!f.Observe(Vector3.one, t, t + .09f), "Duplicate accepted during slow travel");
            }
            Require(f.Position.x > .002f && f.Position.x <= .01f * first / hz &&
                f.SampleCount == first + 1, "Slow travel stalled or overshot");
        }
        Ramp(11.98f, 4);
        Ramp(20, 6);
        Ramp(28.9f, 10);
        Start();
        for (int i = 1; i <= 5; i++) f.Observe(mm * (.5f * i), .05f * i);
        Require(f.Position.Equals(Vector3.zero), "Seed did not retain sub-threshold displacement");
        Require(f.Observe(Vector3.zero, .30f) && f.Position.Equals(Vector3.zero),
            "Returning to rest released a pending displacement");
        for (int i = 1; i <= 100; i++)
            f.Observe(mm * (i % 2 == 0 ? .9f : -.9f), .3f + i / 60f);
        Require(f.Position.Equals(Vector3.zero), "Static noise accumulated into motion");
        Start();
        for (int i = 1; i <= 5; i++) f.Observe(mm * (.5f * i), .05f * i);
        Require(f.Observe(-mm * 20, .30f), "Fast reversal rejected");
        Near(f.Position, Vector3.Lerp(Vector3.zero, -mm * 20, 1f - Mathf.Exp(-.05f / .010f)),
            "Pending displacement altered a fast reversal");
        Start();
        for (int i = 1; i <= 5; i++) f.Observe(mm * (.5f * i), .05f * i);
        Require(f.Observe(mm * 3, .35f) &&
            Mathf.Abs(f.Position.x - .003f * (1f - Mathf.Exp(-.1f / .085f))) < .000001f,
            "Slow capture interval retained an old offset");
        Start();
        for (int i = 1; i <= 5; i++) f.Observe(mm * (.5f * i), .05f * i);
        Require(!f.Observe(mm * 200, .3f) && f.Observe(mm * 200, .35f),
            "Large displacement bypassed confirmation or failed to relocate");
        Near(f.Position, mm * 200, "Confirmed relocation retained a prior displacement");
        Require(f.Observe(mm * 200, .4f) && f.Position.Equals(mm * 200), "Relocated target drifted");
        Debug.Log("SLOW_FOLLOW_ACCUMULATION_PASS");
    }

    static VisualFollowMetrics Motion(StereoYoloLocator locator)
        => (VisualFollowMetrics)typeof(StereoYoloLocator).GetField("motion", Fields).GetValue(locator);

    static void CheckMotionMetrics()
    {
        var m = new VisualFollowMetrics();
        Vector3 zero = Vector3.zero, mm = Vector3.right * .001f;
        m.Applied(zero, mm, zero, 1, false);
        Require(m.TakeWindow(1).Accepted == 0, "Hidden placement counted as follow");
        m.Begin(2);
        m.Applied(zero, zero, zero, 2.1f, false);
        m.Applied(zero, mm, zero, 2.2f, false);
        m.Applied(zero, mm*4, mm*3, 2.3f, true);
        m.Displayed(zero, mm*5, true, 2.97f);
        m.Displayed(mm*5, mm*4, false, 2.99f);
        var first = m.TakeWindow(3);
        Require(first.AcceptedHz == 3 && first.ChangedHz == 1 && first.localAccepted == 1 &&
            first.unchanged == 1 && first.deadbandHeld == 1 && first.previewEnds == 0,
            "Accepted, changed, stationary or pending preview counts incorrect");
        m.Displayed(mm*4, mm*2, false, 3.02f);
        m.Displayed(mm*2, mm*3, false, 3.03f);
        m.Displayed(mm*3, zero, false, 3.12f);
        m.Applied(mm*3, mm*9, mm*8, 3.2f, false);
        var second = m.TakeWindow(3.5f);
        Require(second.Accepted == 1 && second.ChangedHz == 2 && second.deadbandHeld == 0 &&
            Mathf.Abs(second.maxMotionGapMs - 900) < .1f && Mathf.Abs(second.maxPositionGapMs - 900) < .1f,
            "Reporting boundary lost a continuing movement or leaked counters");
        Require(second.previewEnds == 1 && second.previewRollback == 1 &&
            Mathf.Abs(second.previewRollbackMm - 3) < .001f && Mathf.Abs(second.maxPreviewRollbackMm - 3) < .001f,
            "Preview return double-counted, truncated or measured outside the handoff");
        m.Applied(mm*8, mm*9, mm*8, 3.7f, false);
        m.Applied(mm*8, mm*9, mm*8, 5.2f, false);
        m.Displayed(zero, mm, true, 5.21f);
        m.Displayed(mm, mm + Vector3.up, false, 5.22f);
        var idle = m.TakeWindow(5.5f, true);
        Require(!m.Active && idle.maxPositionGapMs > 2200 && idle.maxMotionGapMs == 0 &&
            idle.previewEnds == 1 && idle.previewRollback == 0, "Idle time or lateral movement counted as rollback");
        m.Begin(10);
        var fresh = m.TakeWindow(10.5f, true);
        Require(fresh.maxPositionGapMs == 500 && fresh.maxMotionGapMs == 0 &&
            fresh.previewEnds == 0 && fresh.Accepted == 0, "Movement survived reset");
        Debug.Log("FOLLOW_MOTION_METRICS_PASS");
    }

    static void CheckLocalStereo(int turnDisparity = 0)
    {
        var host = new GameObject("Local stereo source"); host.SetActive(false);
        var output = new GameObject("Local stereo anchor"); output.SetActive(false);
        try
        {
            var locator = host.AddComponent<StereoYoloLocator>();
            var manager = host.AddComponent<SingleTargetManager>();
            locator.guardLocalJumps = locator.fastStereoCross = locator.fasterMotionDisplay = true;
            locator.adaptiveLocalMotion = true;
            var anchor = output.AddComponent<AnchorManager>();
            locator.detections = host.AddComponent<DetectionManager>();
            locator.sender = host.AddComponent<PicoYoloFrameSender>();
            Set(locator, "anchorManager", anchor);
            Set(locator, "tracking", true);
            Set(locator, "summoned", true);
            Set(anchor, "m_Anchor", output.transform);
            Set(anchor, "m_HasTarget", true);
            Set(anchor, "m_SingleTargetManager", manager);
            Set(anchor, "m_StereoLocator", locator);
            Set(anchor, "m_ProjectionMode", AnchorProjectionMode.StereoDepth);
            output.SetActive(true);
            Set(locator.sender, "m_FlipVerticallyBeforeEncode", true);
            Set(locator.sender, "<LastSentWidth>k__BackingField", 640);
            Set(locator.sender, "<LastSentHeight>k__BackingField", 480);
            Set(locator.detections, "<LastFrameWidth>k__BackingField", 640);
            Set(locator.detections, "<LastFrameHeight>k__BackingField", 480);
            Set(locator, "intrinsics", new Vector4(400, 400, 320, 240));
            Set(locator, "baseline", .036f);
            Set(locator, "capturePose", new Pose(Vector3.zero, Quaternion.identity));
            Set(locator, "cameraPose", new Pose(Vector3.zero, Quaternion.Euler(180,0,0)));
            Vector3 origin = Vector3.forward * .6f;
            output.transform.position = origin;
            var acquired = (TabletopTargetLock)typeof(StereoYoloLocator).GetField("tabletopLock", Fields).GetValue(locator);
            for (int i = 0; i < 5; i++) acquired.Observe(origin, i*.2f);
            var follow = (TabletopVisualFollow)typeof(StereoYoloLocator).GetField("follow", Fields).GetValue(locator);
            follow.Reset(origin);
            float start = Time.realtimeSinceStartup - .9f;
            Set(locator, "resumeCaptureAfter", start - 1);
            var pixels = new byte[640 * 480]; new System.Random(19).NextBytes(pixels);
            var left = new byte[pixels.Length]; var right = new byte[pixels.Length];
            Set(locator, "left", left); Set(locator, "right", right);
            void Pair(long id, float dt, int dx, int disparity)
            {
                Set(locator, "pendingId", id);
                Set(locator.detections, "<LastFrameId>k__BackingField", id);
                Set(locator, "capturedAt", start + dt);
                Array.Clear(right, 0, right.Length);
                for (int y = 0; y < 480; y++)
                {
                    Array.Copy(pixels, y*640, left, y*640+dx, 640-dx);
                    if (disparity > 0) Array.Copy(left, y*640+disparity, right, y*640, 640-disparity);
                }
            }
            void Reply(long id, params ObjectDetectionEvent[] detections) => typeof(StereoYoloLocator).GetMethod("OnDetection", Fields)
                .Invoke(locator, new object[] { new DetectionFrame(detections, id, id, 640, 480) });
            int Counter(string key) => (int)typeof(StereoYoloLocator).GetField(key, Fields).GetValue(locator);
            int Recovery(string key)
            {
                object metrics = typeof(StereoYoloLocator).GetField("recovery", Fields).GetValue(locator);
                return (int)metrics.GetType().GetField(key).GetValue(metrics);
            }
            Vector3 Target() => (Vector3)typeof(AnchorManager).GetField("m_TargetPosition", Fields).GetValue(anchor);
            var box = new ObjectDetectionEvent("Lighter", .9f, 320, 240, 1, 304, 200, 336, 280);
            var motion = Motion(locator);
            motion.Begin(Time.realtimeSinceStartup);
            Pair(1, 0, 0, 24);
            Require(locator.TryLocate(box, out var seed, out string reason), "Local seed rejected " + reason);
            Set(anchor, "m_TargetPosition", seed);
            if (turnDisparity != 0)
            {
                // Reverse direction on a confirmed step, then lose the texture.
                Pair(2, .033f, 13, 24); Reply(2);
                Pair(3, .068f, 19, 24); Reply(3);
                Pair(4, .098f, 18, 24); Reply(4);
                Pair(5, .134f, 0, 0);
                Array.Clear(left, 0, left.Length);
                Reply(5);
                Require(Counter("localApplied") == 3, "Invalid setup for stereo turn recovery");
                Vector3 beforeTurn = Target();
                Pair(6, .168f, 10, turnDisparity); Reply(6);
                bool strong = turnDisparity == 24;
                Require(Counter("localApplied") == (strong ? 4 : 3), "Single-frame turn depth gate failed");
                if (!strong) Near(Target(), beforeTurn, "An unconfirmed turn moved the anchor");
                Pair(7, .196f, 8, turnDisparity); Reply(7);
                var turn = motion.TakeWindow(Time.realtimeSinceStartup);
                int expected = strong ? 5 : turnDisparity == 22 ? 4 : 3;
                Require(Counter("localApplied") == expected && turn.localRecoveryCandidates == (strong ? 1 : 2) &&
                    turn.localRecoveryApplied == (turnDisparity == 28 ? 0 : 1) &&
                    turn.localRecoveryHeld == (strong ? 0 : turnDisparity == 22 ? 1 : 2),
                    $"Unexpected turn confirmation disparity={turnDisparity} applied={Counter("localApplied")} " +
                    $"candidates={turn.localRecoveryCandidates} held={turn.localRecoveryHeld} accepted={turn.localRecoveryApplied}");
                if (turnDisparity == 28) Near(Target(), beforeTurn, "Repeated depth outliers moved the anchor");
                else Require(Target().x < beforeTurn.x, "Confirmed reversal did not move the anchor back");
                return;
            }
            // A more recent capture may provide a display-only point while
            // waiting. The pending YOLO reply must still own its measurement.
            bool Preview(long stamp, float dt)
            {
                var r = new StereoRequestBuffer.Request {
                    timestampNs = stamp, capturedAt = start + dt, left = left, right = right,
                    intrinsics = new Vector4(400,400,320,240), baseline = .036f,
                    head = new Pose(Vector3.zero, Quaternion.identity),
                    camera = new Pose(Vector3.zero, Quaternion.Euler(180,0,0))
                };
                return (bool)typeof(StereoYoloLocator).GetMethod("TryPreviewPair", Fields)
                    .Invoke(locator, new object[] { r, start + dt + .04f });
            }
            Pair(3, .07f, 12, 24);
            Require(Preview(100, .07f) && !Preview(100, .07f), "Preview missing or repeated");
            var temporary = (Vector3)typeof(StereoYoloLocator).GetField("previewPosition", Fields).GetValue(locator);
            Require(temporary.x > .01f && Target() == seed && follow.SampleCount == 1 &&
                Counter("localApplied") == 0, "Preview replaced a confirmed position");
            Pair(4, .1f, 16, 0);
            Require(!Preview(101, .1f) && !Preview(102, .25f), "Invalid or stale preview accepted");
            Debug.Log("STEREO_PREVIEW_ISOLATION_PASS");
            Pair(2, .035f, 8, 24);
            Reply(2, box, box);
            Require(Counter("localSearched") == 0, "Local search ran despite YOLO candidates");
            Pair(3, .07f, 16, 25);
            Reply(3);
            Require(Counter("localApplied") == 1 && Target().x > .018f && Target().z < .585f,
                $"Local stereo did not use new depth: search={Counter("localSearched")} match={Counter("localMatched")} depth={Counter("localDepth")} target={Target()}");
            Vector3 held = Target();
            Require(!locator.IsCurrentVisualDetectionVerified(box), "Local frame advanced YOLO identity");
            Reply(3);
            Pair(4, .14f, 20, 0);
            Reply(4);
            Require(Counter("localMatched") == 2 && Counter("localDepth") == 1,
                "Duplicate reused or invalid right eye accepted");
            Pair(5, .20f, 22, 48);
            Reply(5);
            Require(Counter("localDepth") == 2 && Counter("localApplied") == 1,
                "Discontinuous background depth accepted");
            Near(Target(), held, "Invalid stereo altered the anchor");
            var window = motion.TakeWindow(Time.realtimeSinceStartup);
            Require(window.Accepted == 2 && window.positionChanged == 1 && window.localAccepted == 1 &&
                window.localDepthRejected == 1 && window.localTravelRejected == 1 &&
                window.depthRejected == 0 && window.previewEnds == 0,
                "Local/YOLO/preview contributions were mixed or counted twice");
            Pair(6, .28f, 24, 25);
            Reply(6);
            Pair(7, .35f, 28, 25);
            Reply(7);
            Require(Target().x > held.x && Counter("localApplied") == 3 && Recovery("extendedApplied") == 2 &&
                Recovery("extendedSearch") == 2, "Fourth/fifth stereo measurements failed to continue movement");
            Pair(8, .38f, 30, 25);
            Reply(8);
            Require(Recovery("bonusSearch") == 1 && Recovery("bonusApplied") == 1,
                "A stereo-confirmed template did not get its sixth search");
            held = Target();
            Pair(9, .41f, 32, 25);
            Reply(9);
            Near(Target(), held, "An extra search renewed an expired template");
            Require(Counter("localSearched") == 6 && follow.SampleCount == 5 && Recovery("exhausted") == 0 &&
                Recovery("expired") == 1 && Recovery("outOfOrder") == 1 && Recovery("travelRejected") == 1,
                "Local rejection reasons were lost or double counted");
            Pair(10, .44f, 0, 24);
            Require(locator.TryLocate(box, out _, out reason), "YOLO failed to resume: " + reason);
            Pair(11, .46f, 0, 48);
            Set(locator, "overlapFrame", 11L);
            Require(!locator.TryLocate(box, out _, out reason) && reason == "VISUAL_ASSOCIATION_GATE" &&
                !locator.IsCurrentVisualDetectionVerified(box), "Overlap fallback accepted a depth jump");

            // Motion predicts the second box. The old box is a clear IoU winner
            // but dynamic scores tie. Neither missing nor plausible rival depth
            // may authorize a switch. A clearly distant rival can be ruled out.
            Set(manager, "m_StereoLocator", locator);
            Set(manager, "m_State", TargetLockState.TARGET_LOCKED);
            Set(manager, "m_LockedDetection", box);
            manager.SetFrameSize(640, 480);
            Invoke(manager, "RebuildStrategies");
            Invoke(anchor, "OnDisable");
            Invoke(anchor, "OnEnable");
            var rival = new ObjectDetectionEvent("Lighter", .99f, 380, 240, 1, 364, 200, 396, 280);
            void Tie(long id, float dt, int rivalDisparity)
            {
                Pair(id, dt, 0, 24);
                for (int y = 0; y < 480; y++)
                {
                    Array.Clear(right, y * 640 + 315, 80);
                    if (rivalDisparity > 0)
                        Array.Copy(left, y * 640 + 366, right, y * 640 + 366 - rivalDisparity, 30);
                }
                Set(locator, "verifiedBoxVelocity", Vector2.right * (52f / (dt - .44f)));
                var boxes = new[] { rival, box };
                typeof(SingleTargetManager).GetMethod("OnDetectionFrame", Fields).Invoke(manager,
                    new object[] { new DetectionFrame(boxes, id, id, 640, 480) });
            }
            Tie(12, .52f, 0);
            Require(manager.State == TargetLockState.TARGET_LOST && Recovery("missingDepth") == 1,
                "Missing depth decided a dynamic tie");
            Tie(13, .53f, 24);
            Require(manager.State == TargetLockState.TARGET_LOST && Recovery("travelConflict") == 1,
                "Plausible rival depth decided a dynamic tie");
            Tie(14, .54f, 48);
            Require(manager.State == TargetLockState.TARGET_LOCKED && locator.IsCurrentVisualDetectionVerified(box) &&
                Recovery("resolvedApplied") == 1 && Counter("overlapApplied") == 1 &&
                Counter("associationSkipped") == 3, "Stereo did not resolve the unique plausible overlapping target");
            // Two almost identical v6 boxes. The better geometric match has
            // lower confidence and is listed second on the first good frame.
            var a = new ObjectDetectionEvent("Lighter", .47f, 330, 240, 1, 314, 200, 346, 280);
            var b = new ObjectDetectionEvent("Lighter", .99f, 331, 240, 1, 315, 200, 347, 280);
            var cache = (StereoMeasurementCache)typeof(StereoYoloLocator)
                .GetField("measurements", Fields).GetValue(locator);
            void Match(long id, params ObjectDetectionEvent[] boxes)
                => typeof(SingleTargetManager).GetMethod("OnDetectionFrame", Fields).Invoke(manager,
                    new object[] { new DetectionFrame(boxes, id, id, 640, 480) });
            int samples = follow.SampleCount;
            held = Target();
            Pair(15, .57f, 0, 24);
            Match(15, b, a, rival);
            Require(manager.State == TargetLockState.TARGET_LOST && Recovery("duplicateChecks") == 0,
                "A third candidate bypassed ambiguity protection");
            // Prime just the second ROI, modelling missing or different depth
            // on one surface while keeping the selected ROI valid.
            void PrimeSecond(long id, float dt, int disparity)
            {
                Pair(id, dt, 0, disparity);
                // Prime through the locator so the visibility and sampling
                // settings match the subsequent candidate query.
                object[] args = { b, null };
                Require((bool)typeof(StereoYoloLocator).GetMethod("Measure", Fields).Invoke(locator, args)
                    && ((StereoMeasurementCache.Measurement)args[1]).depth.valid == (disparity != 0), "Unexpected rival depth");
                Pair(id, dt, 0, 24);
                Match(id, b, a);
            }
            PrimeSecond(16, .60f, 0);
            Require(manager.State == TargetLockState.TARGET_LOST && Recovery("duplicateNoDepth") == 1,
                "One missing stereo estimate allowed duplicate recovery");
            PrimeSecond(17, .63f, 25);
            Require(manager.State == TargetLockState.TARGET_LOST && Recovery("duplicateConflict") == 1,
                "Two near-identical boxes at different depths were merged");
            Pair(18, .66f, 0, 48);
            Match(18, a, b);
            Require(manager.State == TargetLockState.TARGET_LOST && Recovery("duplicateConflict") == 2 &&
                follow.SampleCount == samples, "Two similar boxes jumped away from the verified position");
            Near(Target(), held, "Rejected duplicate changed the anchor");
            Pair(19, .69f, 0, 24);
            int computations = cache.Computations;
            Match(19, b, a);
            Require(manager.State == TargetLockState.TARGET_LOCKED && locator.IsCurrentVisualDetectionVerified(a) &&
                follow.SampleCount == samples + 1 && Target().x > held.x && cache.Computations == computations + 2,
                "Matching stereo duplicates did not move the anchor exactly once using cached depth");
            Pair(20, .72f, 0, 24);
            Match(20, a, b);
            Require(locator.IsCurrentVisualDetectionVerified(a) && Recovery("duplicateChecks") == 5 &&
                Recovery("duplicateConfirmed") == 2 && Recovery("duplicateApplied") == 2,
                "Duplicate recovery depends on candidate order or miscounts applied positions");
            Debug.Log("STEREO_DUPLICATE_RECOVERY_CHECKS_PASS");
            // The target is still at the seeded texture. Only the other side
            // of the frame has a valid YOLO detection. Check both event orders.
            var distant = new ObjectDetectionEvent("Lighter", .98f, 100, 240, 1, 84, 200, 116, 280);
            var weakNear = new ObjectDetectionEvent("Lighter", .2f, 330, 240, 1, 314, 200, 346, 280);
            samples = follow.SampleCount;
            int searches = Counter("localSearched");
            int bonus = Recovery("bonusApplied");
            Pair(21, .735f, 0, 24);
            Match(21, distant, weakNear);
            Reply(21, distant, weakNear);
            Require(Counter("localSearched") == searches, "Ignored a nearby raw candidate");
            held = Target();
            Pair(22, .75f, 4, 24);
            Reply(22, distant);
            Match(22, distant);
            Require(manager.State == TargetLockState.TARGET_LOST && manager.LockedDetection.centerX == a.centerX &&
                follow.SampleCount == samples + 1 && Target().x > held.x && Recovery("distantApplied") == 1,
                "Distant distractor blocked local stereo or took over YOLO identity");
            Pair(23, .765f, 8, 24);
            Match(23, distant);
            Reply(23, distant);
            Require(Recovery("distantSearch") == 2 && Recovery("distantApplied") == 2 &&
                follow.SampleCount == samples + 2, "Distant fallback depended on subscriber order");
            for (int i = 3; i <= 12; i++)
            {
                Pair(21+i, .74f + i*.012f, Mathf.Min(i*4, 32), 24);
                Reply(21+i);
            }
            held = Target();
            Pair(34, .895f, 34, 24);
            Reply(34);
            Near(Target(), held, "Thirteenth attempt exceeded the per-template budget");
            Require(Counter("localSearched") == searches + 12 && follow.SampleCount == samples + 12 &&
                Recovery("bonusApplied") == bonus + 7 && Recovery("exhausted") == 1 &&
                Recovery("adaptiveSearch") == 4 && Recovery("adaptiveApplied") == 4,
                "Extra searches were renewed or did not share the empty-reply budget");
            Debug.Log("BOUNDED_DISTANT_CONTINUATION_PASS");

            // Lead must never change the anchor source, double-count a
            // preview, or survive an unverified frame.
            var display = typeof(StereoYoloLocator).GetMethod("DisplayTarget", Fields);
            Vector3 Display() => (Vector3)display.Invoke(locator, new object[] { held });
            follow.Reset(Vector3.zero);
            float stamp = Time.realtimeSinceStartup - .04f;
            for (int i=0; i<9; i++)
                Require(follow.Observe(Vector3.right * (i*.04f), stamp - (8-i)*.08f), "Lead setup failed");
            Set(locator, "capturedAt", stamp);
            Set(locator, "verifiedCaptureAt", stamp);
            Set(locator, "state", "FOLLOWING_3D");
            locator.predictionMs = 20;
            Near(Display(), held + Vector3.right * .002f, "Display lead exceeded 2 mm or failed to engage");
            Near(Target(), held, "Lead entered the anchor history");
            locator.pipelineStereo = true;
            Set(locator, "previewPosition", held + Vector3.up*.025f);
            Set(locator, "previewUntil", Time.realtimeSinceStartup + .2f);
            Near(Display(), held + Vector3.up*.025f, "Lead was added to preview");
            Set(locator, "previewUntil", 0f);
            Set(locator, "capturedAt", stamp+.01f);
            Near(Display(), held, "A newer rejected frame retained prediction");
            Set(locator, "capturedAt", stamp);
            Set(locator, "state", "LOCAL_STEREO");
            Near(Display(), held, "Local search drove the predictor");
            follow.Reset(Vector3.zero);
            for (int i=0; i<5; i++)
                Require(follow.Observe(Vector3.right * (i*.04f), stamp - (4-i)*.16f), "Sparse lead setup failed");
            Set(locator, "state", "FOLLOWING_3D");
            Require(follow.Prediction(stamp+.04f, .02f).x > .002f, "Sparse control had no velocity");
            Near(Display(), held, "Sparse input retained display lead");
            Require(Recovery("leadFrames") == 1, "Incorrect lead counter");
            Debug.Log("BOUNDED_DISPLAY_LEAD_PASS");
            Invoke(locator, "ClearAssociationMetrics");
            Require(Recovery("extendedApplied") == 0 && Recovery("resolvedApplied") == 0 &&
                Recovery("bonusApplied") == 0 && Recovery("distantApplied") == 0 && Recovery("leadFrames") == 0 &&
                Recovery("duplicateApplied") == 0 && Recovery("duplicateChecks") == 0 &&
                Counter("localSearched") == 0, "Recovery metrics leaked across reporting windows");
            Debug.Log("STEREO_TIE_RECOVERY_CHECKS_PASS");
            Debug.Log("LOCAL_STEREO_ANCHOR_CHECKS_PASS");

            // A bad depth must not replace the template, the YOLO reference or
            // the lock. A second consistent observation can still relocate it.
            start = Time.realtimeSinceStartup - .85f;
            Set(locator, "resumeCaptureAfter", start-1);
            Set(locator, "verifiedCaptureAt", start-.1f);
            Set(locator, "verifiedBoxVelocity", Vector2.zero);
            Set(manager, "m_State", TargetLockState.TARGET_LOCKED);
            Set(manager, "m_LockedDetection", box);
            follow.Reset(origin);
            Pair(51, 0, 0, 24);
            Match(51, box);
            Require(locator.IsCurrentVisualDetectionVerified(box), "Missing movement baseline");
            var committed = Target();
            var shifted = new ObjectDetectionEvent("Lighter", .9f, 375, 240, 52, 359, 200, 391, 280);
            var farther = new ObjectDetectionEvent("Lighter", .9f, 420, 240, 53, 404, 200, 436, 280);
            Pair(52, .06f, 0, 48);
            Match(52, shifted);
            Require(!locator.IsCurrentVisualDetectionVerified(shifted) && manager.LockedDetection.centerX == 320 &&
                manager.State == TargetLockState.TARGET_LOST && Counter("confirming") > 0 &&
                (float)typeof(StereoYoloLocator).GetField("verifiedCaptureAt", Fields).GetValue(locator) == start,
                "One bad depth changed the committed identity or capture time");
            Near(Target(), committed, "Outlier moved the anchor");
            Require(!locator.TryLocate(shifted, out _, out reason) && reason == "DUPLICATE_VISUAL_FRAME",
                "Repeated exposure confirmed a relocation");
            Pair(53, .11f, 0, 24);
            Match(53, box);
            Require(manager.State == TargetLockState.TARGET_LOCKED && locator.IsCurrentVisualDetectionVerified(box),
                "Valid source could not recover after an outlier");
            Pair(54, .16f, 0, 48);
            Match(54, shifted);
            Require(manager.State == TargetLockState.TARGET_LOST, "Unconfirmed move was published");
            Pair(55, .21f, 0, 48);
            Match(55, farther);
            Require(manager.State == TargetLockState.TARGET_LOCKED && locator.IsCurrentVisualDetectionVerified(farther) &&
                Target().z < .32f && (Vector2)typeof(StereoYoloLocator).GetField("verifiedBoxVelocity", Fields)
                    .GetValue(locator) == Vector2.zero, "Confirmed move lost or stale velocity reused");
            motion.TakeWindow(Time.realtimeSinceStartup);
            Pair(56, .26f, 0, 48);
            var slim = new ObjectDetectionEvent("Lighter", .9f, 420, 240, 56, 410, 210, 430, 270);
            Match(56, slim);
            var slimStats = motion.TakeWindow(Time.realtimeSinceStartup);
            Require(slimStats.narrowTried == 1 && slimStats.narrowApplied == 1 && slimStats.Accepted == 1,
                "20 px measurement did not reach the actual follower exactly once");
            Invoke(manager, "ClearToNoTarget");
            Pair(57, .73f, 0, 24); Match(57, box);
            Pair(58, .75f, 0, 24); Match(58, box);
            Require(manager.State == TargetLockState.TARGET_ACQUIRE && !locator.IsCurrentVisualDetectionVerified(box),
                "First tentative 3D point after loss promoted a new identity");
            Pair(59, .77f, 0, 24); Match(59, box);
            Require(manager.State == TargetLockState.TARGET_ACQUIRE, "Second point bypassed full reacquisition");
            Pair(60, .79f, 0, 24); Match(60, box);
            Require(manager.State == TargetLockState.TARGET_LOCKED && locator.IsCurrentVisualDetectionVerified(box),
                "Three valid returning points failed to restore the lock");
            Debug.Log("STAGED_RELOCATION_AND_NARROW_FOLLOW_PASS");

            // The entire ROI now sees a perfectly textured but unrelated plane.
            // A repeated stale detection must never promote that plane to the lock.
            start = Time.realtimeSinceStartup - .88f;
            Set(locator, "verifiedCaptureAt", start);
            Set(locator, "resumeCaptureAfter", start - 1);
            follow.Reset(origin);
            Pair(61, .02f, 0, 24);
            Require(locator.TryLocate(box, out _, out reason), "Missing guard seed " + reason);
            motion.TakeWindow(Time.realtimeSinceStartup);
            for (int i = 0; i < 8; i++)
            {
                Pair(62+i, .06f+i*.08f, 0, 12);
                Require(!locator.TryLocate(box, out _, out reason) && reason == "VISUAL_DEPTH_CONFLICT" &&
                    !locator.IsCurrentVisualDetectionVerified(box) && follow.SampleCount == 1,
                    "Repeated background became the target " + reason);
            }
            Require(motion.TakeWindow(Time.realtimeSinceStartup).depthConflict == 8,
                "A rejected depth was counted twice or went unreported");
            var close = new ObjectDetectionEvent("Lighter", .95f, 320, 240, 70, 288, 160, 352, 320);
            for (int i = 0; i < 3; i++)
            {
                Pair(70+i, .68f+i*.05f, 0, 48);
                bool accepted = locator.TryLocate(close, out _, out reason);
                Require(accepted == (i == 2) && (accepted || reason == "CONFIRMING_MOVE"),
                    "Scale-consistent approach bypassed confirmation or froze " + reason);
            }
            Require(locator.IsCurrentVisualDetectionVerified(close) && follow.Position.z < .31f,
                "Real approach did not replace the previous reference");
            Pair(74, .835f, 0, 24);
            Set(locator, "capturePose", new Pose(Vector3.back * .3f, Quaternion.identity));
            Require(locator.TryLocate(close, out var still, out reason) && Mathf.Abs(still.z - .3f) < .005f,
                "Head translation became a false depth jump " + reason);
            Set(locator, "capturePose", new Pose(Vector3.zero, Quaternion.identity));
            Debug.Log("FOLLOW_BACKGROUND_AND_APPROACH_PASS");

            var requests = (StereoRequestBuffer)typeof(StereoYoloLocator).GetField("requests", Fields).GetValue(locator);
            var accept = typeof(StereoYoloLocator).GetMethod("AcceptReply", Fields);
            var displayAt = typeof(StereoYoloLocator).GetMethod("DisplayTargetAt", Fields);
            Vector3 At(float now) => (Vector3)displayAt.Invoke(locator,new object[] {committed,now});
            void Empty(long id, float capture)
            {
                requests.Add(new StereoRequestBuffer.Request { id=id, timestampNs=id, capturedAt=capture });
                var emptyFrame = new DetectionFrame(Array.Empty<ObjectDetectionEvent>(),id,id,640,480);
                Require((bool)accept.Invoke(locator,new object[] {emptyFrame}), "Preview reply rejected");
                Reply(id);
            }
            float now = Time.realtimeSinceStartup;
            Set(locator, "previewPosition", committed + Vector3.right*.02f);
            Set(locator, "previewTime", now-.04f);
            Set(locator, "previewUntil", now+.05f);
            Empty(101, now-.08f);
            Near(At(now+.01f), committed + Vector3.right*.02f, "Older empty reply cancelled newer preview");
            Near(At(now+.042f), committed + Vector3.right*.02f, "Preview ended before its deadline");
            Set(locator, "state", "LOCAL_STEREO");
            Near(At(now+.043f), committed + Vector3.right*.016f, "Older local result replaced newer preview");
            Near(At(now+.051f), committed, "Expired preview survived its original deadline");
            float Tau() => (float)typeof(StereoYoloLocator).GetProperty("RenderTimeConstant", Fields).GetValue(locator);
            Require(Tau() == .065f, "Stale return used normal fast response");
            At(now+.091f);
            Require(Tau() == follow.RenderTimeConstant, "Return smoothing survived 40 ms");
            At(now+.052f);
            Empty(102, now-.02f);
            Near(At(now+.015f), committed, "Newer reply did not supersede preview");
            Require(Tau() == follow.RenderTimeConstant, "New exposure retained stale return smoothing");
            Debug.Log("PREVIEW_CAPTURE_ORDER_PASS");
        }
        finally { UnityEngine.Object.DestroyImmediate(output); UnityEngine.Object.DestroyImmediate(host); }
    }

    // Exercise actual stereo projection, quality gates and displayed anchor with right hand nearby.
    static void CheckRenderedVision()
    {
        var host = new GameObject("Visual average regression"); host.SetActive(false);
        var displayed = new GameObject("Visual average displayed anchor");
        try
        {
            var locator = host.AddComponent<StereoYoloLocator>();
            var anchor = host.AddComponent<AnchorManager>();
            var hand = host.AddComponent<MagicMR.TabletopGestureRecognizer>();
            locator.detections = host.AddComponent<DetectionManager>();
            locator.sender = host.AddComponent<PicoYoloFrameSender>();
            Set(locator, "tracking", true); Set(locator, "anchorManager", anchor);
            Set(locator, "gestureRecognizer", hand);
            Set(hand, "visionHoldUntil", Time.unscaledTime + 10);
            Set(anchor, "m_Anchor", displayed.transform); Set(anchor, "m_HasTarget", true);
            Set(anchor, "m_ProjectionMode", AnchorProjectionMode.StereoDepth); Set(anchor, "m_StereoLocator", locator);
            Set(locator.sender, "m_FlipVerticallyBeforeEncode", true);
            Set(locator.sender, "<LastSentWidth>k__BackingField", 640);
            Set(locator.sender, "<LastSentHeight>k__BackingField", 480);
            Set(locator.detections, "<LastFrameWidth>k__BackingField", 640);
            Set(locator.detections, "<LastFrameHeight>k__BackingField", 480);
            // Deliberately incompatible registration sizes must not block visual following.
            Set(locator, "registeredWidth", .4f); Set(locator, "registeredHeight", .9f);
            Set(locator, "intrinsics", new Vector4(400, 400, 320, 240));
            Set(locator, "baseline", .036f);
            Set(locator, "cameraPose", new Pose(Vector3.zero, Quaternion.Euler(180,0,0)));
            Vector3 origin = Vector3.forward * .6f;
            displayed.transform.position = origin;
            var acquired = (TabletopTargetLock)typeof(StereoYoloLocator).GetField("tabletopLock", Fields).GetValue(locator);
            for (int i=0;i<5;i++) acquired.Observe(origin,i*.2f);
            var follow = (TabletopVisualFollow)typeof(StereoYoloLocator).GetField("follow", Fields).GetValue(locator);
            follow.Reset(origin);
            var left = new byte[640*480]; var right = new byte[left.Length]; new System.Random(42).NextBytes(left);
            for(int y=0;y<480;y++) for(int x=0;x<616;x++) right[y*640+x]=left[y*640+x+24];
            Set(locator, "left", left); Set(locator, "right", right);
            var det = new ObjectDetectionEvent("Lighter", .9f, 320, 240, 1, 306, 210, 334, 270);
            float start = Time.realtimeSinceStartup;
            Set(locator, "resumeCaptureAfter", start-1);
            void NextFrame(long id, float time)
            {
                Set(locator, "pendingId", id);
                Set(locator.detections, "<LastFrameId>k__BackingField", id);
                Set(locator, "capturedAt", time);
            }
            for (int i=0;i<3;i++)
            {
                NextFrame(i+1, start-.6f+i*.05f);
                Set(locator, "capturePose", new Pose(Vector3.right * ((i+1)*.01f), Quaternion.identity));
                Require(locator.TryLocate(det, out var p, out string reason), "Visual projection rejected with right hand nearby: "+reason);
                Set(anchor, "m_TargetPosition", p); Invoke(anchor, "LateUpdate");
                Near(displayed.transform.position, p, "Pre-summon anchor must align with the registration");
            }
            Require(displayed.transform.position.x > .023f && displayed.transform.position.x <= .0301f, "Stereo movement missing or overshot");
            // A low-score continuation still traverses real stereo and rendered-anchor gates.
            var weak = new ObjectDetectionEvent("Lighter", .35f, 320, 240, 4, 306, 210, 334, 270);
            NextFrame(4, start-.45f);
            Set(locator, "capturePose", new Pose(Vector3.right*.04f, Quaternion.identity));
            Require(locator.CanContinueVisualDetection(weak), "Recent matching low-score box could not continue");
            Require(locator.TryLocate(weak, out var continued, out var why), "Reliable low-score stereo rejected: "+why);
            Set(locator, "summoned", true);
            var motion = Motion(locator);
            Require(!motion.Active, "Pre-summon location activated counters");
            motion.Begin(Time.realtimeSinceStartup);
            Vector3 previous = displayed.transform.position;
            Set(anchor, "m_TargetPosition", continued);
            Invoke(anchor, "Update");
            Near(displayed.transform.position, previous, "Update wrote a second visual pose");
            Invoke(anchor, "LateUpdate");
            Near(displayed.transform.position, TabletopVisualFollow.RenderStep(previous, continued,
                Time.unscaledDeltaTime, follow.RenderTimeConstant), "Summoned anchor did not apply the display step");
            // The loss test below starts after the display has settled.
            displayed.transform.position = continued;
            Require(continued.x > .033f && continued.x <= .0401f, "Low-score continuation stalled or overshot");
            Require(!locator.TryLocate(det, out _, out why) && why=="DUPLICATE_VISUAL_FRAME", "Duplicate replaced verified association");
            NextFrame(5, start-.425f);
            var unrelated = new ObjectDetectionEvent("Lighter", .35f, 560, 240, 5, 546, 210, 574, 270);
            Require(!locator.CanContinueVisualDetection(unrelated), "Unrelated low-score object matched");
            Set(locator, "capturePose", new Pose(Vector3.right*.3f, Quaternion.identity));
            Require(!locator.TryLocate(weak, out _, out why) && why=="VISUAL_ASSOCIATION_GATE", "Low-score 3D teleport accepted");
            Set(locator, "capturePose", new Pose(Vector3.right*.045f, Quaternion.identity));
            NextFrame(6, start-.4f);
            Set(locator, "right", new byte[left.Length]);
            Require(!locator.TryLocate(weak, out _, out why) && why=="NoReliableLighterDepth", "Low-score box bypassed depth reliability");
            NextFrame(7, start-.375f);
            Set(locator, "right", right);
            Set(locator, "verifiedCaptureAt", start-1f);
            Require(!locator.CanContinueVisualDetection(weak), "Old association revived from a weak detection");
            Require(!locator.TryLocate(weak, out _, out why) && why=="VISUAL_QUALITY_GATE", "Weak detection revived stale target");
            NextFrame(8, start-.35f);
            var tiny = new ObjectDetectionEvent("Lighter", .9f, 320, 240, 8, 311, 210, 329, 270);
            Require(!locator.TryLocate(tiny, out _, out why) && why == "LighterTooSmall", "Small-box floor changed");
            var rejectedWindow = motion.TakeWindow(Time.realtimeSinceStartup);
            Require(rejectedWindow.Accepted == 0 && rejectedWindow.smallBoxRejected == 1 &&
                rejectedWindow.depthRejected == 1 && rejectedWindow.travelRejected == 1 &&
                rejectedWindow.duplicateRejected == 1 && rejectedWindow.confidenceRejected == 1,
                "Selected box rejection reasons were mixed or counted twice");
            Debug.Log("FOLLOW_MOTION_REJECTIONS_PASS");
            // Restore recent identity for the remainder of the existing lifecycle checks.
            Set(locator, "verifiedCaptureAt", start-.45f);
            Vector3 before = displayed.transform.position;
            for(int i=0;i<40;i++)
            {
                float now = start+i*.01f;
                locator.UpdateGripContact(true,before+Vector3.left*.02f,before+Vector3.right*.02f,now);
                locator.UpdatePinchHand(true,new Pose(before+Vector3.up*.1f,Quaternion.identity),true,true,before,now,false);
                locator.UpdatePinchHand(true,new Pose(before+Vector3.up*.2f,Quaternion.identity),true,true,before,now,true);
            }
            Require(!locator.IsHeld&&!locator.HasGripCandidate,"Visual mode gave motion ownership to hand");
            locator.Invalidate("NO_LIGHTER"); Invoke(anchor,"LateUpdate");
            Near(displayed.transform.position,before,"Visual loss or hand motion moved the displayed anchor");
            Set(locator,"capturedAt",Time.realtimeSinceStartup-.02f);
            Require(!locator.TryLocate(new ObjectDetectionEvent("Lighter",.2f,320,240,2,306,210,334,270),out _,out var rejected)&&
                rejected=="VISUAL_QUALITY_GATE","Low-confidence measurement bypassed quality gate");
            locator.followMode=LighterFollowMode.HybridGrip; Invoke(locator,"UpdateFollowingHold");
            Require(!locator.TryLocate(det,out _,out rejected)&&rejected=="RIGHT_HAND_PROTECTION","Hybrid protection lost after switching modes");
            locator.followMode=LighterFollowMode.VisualAverage; Invoke(locator,"UpdateFollowingHold");
            Near(displayed.transform.position,before,"Switching follow mode moved the displayed anchor");
            acquired.Reset();
            Require(!locator.CanContinueVisualDetection(weak), "Reset kept low-score continuation alive");
            Set(locator, "left", left);
            Require(!locator.TryLocate(weak, out _, out rejected) && rejected=="ACQUIRE_CONFIDENCE_GATE", "Weak detection acquired a new registration");
            Debug.Log("VISUAL_AVERAGE_RENDERED_ANCHOR_CHECK_PASS");
        }
        finally { UnityEngine.Object.DestroyImmediate(host); UnityEngine.Object.DestroyImmediate(displayed); }
    }
}

