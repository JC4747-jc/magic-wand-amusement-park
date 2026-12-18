using System;
using System.Reflection;
using Perception;
using UnityEngine;

public static class VisualCandidateChecks
{
    const BindingFlags Private = BindingFlags.Instance | BindingFlags.NonPublic;
    static void Require(bool value, string message) { if (!value) throw new Exception(message); }
    static void Set(object instance, string field, object value)
        => instance.GetType().GetField(field, Private).SetValue(instance, value);
    static void Invoke(object instance, string method, params object[] args)
        => instance.GetType().GetMethod(method, Private).Invoke(instance, args);
    static ObjectDetectionEvent Box(float confidence, float center = 320, float width = 40)
        => new ObjectDetectionEvent("Lighter", confidence, center, 240, 1,
            center - width / 2, 200, center + width / 2, 280);

    public static void Run()
    {
        var host = new GameObject("Visual candidate association regression");
        host.SetActive(false);
        try
        {
            var locator = host.AddComponent<StereoYoloLocator>();
            var manager = host.AddComponent<SingleTargetManager>();
            Set(manager, "m_StereoLocator", locator);
            manager.SetFrameSize(640, 480);
            Invoke(manager, "RebuildStrategies");
            long frame = 0;
            void Send(params ObjectDetectionEvent[] detections)
                => Invoke(manager, "OnDetectionFrame", new DetectionFrame(detections, ++frame, frame, 640, 480));
            void PrepareContinuation(ObjectDetectionEvent previous, float elapsed = .15f)
            {
                float captured = Time.realtimeSinceStartup - .02f;
                Set(locator, "capturedAt", captured);
                Set(locator, "verifiedCaptureAt", captured - elapsed);
                Set(locator, "verifiedDetection", previous);
            }

            Send(Box(.35f));
            Require(manager.State == TargetLockState.NO_TARGET, "Weak candidate started acquisition");
            Send(Box(.9f));
            Send(Box(.35f));
            Require(manager.State == TargetLockState.NO_TARGET, "Weak candidate completed initial lock");
            Send(Box(.9f)); Send(Box(.9f));
            Require(manager.State == TargetLockState.TARGET_LOCKED, "Strong candidate did not acquire");

            Set(locator, "tracking", true);
            var tabletop = (TabletopTargetLock)typeof(StereoYoloLocator).GetField("tabletopLock", Private).GetValue(locator);
            for (int i = 0; i < 5; i++) tabletop.Observe(Vector3.forward, i * .2f);
            // Model the synchronous Anchor -> stereo validation contract here. The
            // rendered-anchor checks exercise the actual stereo projection separately.
            bool stereoPassed = true;
            ObjectDetectionEvent emitted = default;
            manager.LockedTargetUpdated += evt =>
            {
                if (evt.state != TargetLockState.TARGET_LOCKED) return;
                emitted = evt.detection;
                if (stereoPassed)
                    Invoke(locator, "RememberVerifiedDetection", evt.detection, Vector3.forward);
            };

            PrepareContinuation(Box(.9f));
            Send(Box(.99f, 520), Box(.35f, 324));
            Require(manager.State == TargetLockState.TARGET_LOCKED && manager.LockedDetection.centerX == 324 &&
                emitted.confidence == .35f, "Higher-score distant box displaced associated weak target");

            PrepareContinuation(manager.LockedDetection);
            stereoPassed = false;
            Send(Box(.35f, 328));
            Require(manager.State == TargetLockState.TARGET_LOST && manager.LockedDetection.centerX == 324,
                "Stereo-rejected weak box poisoned matching identity");
            Set(manager, "m_LostElapsed", .25f);
            PrepareContinuation(manager.LockedDetection);
            Send(Box(.35f, 328));
            Require(manager.State == TargetLockState.TARGET_LOST && manager.LostElapsed == .25f &&
                manager.LockedDetection.centerX == 324, "Rejected weak reacquisition reset loss grace or identity");

            stereoPassed = true;
            PrepareContinuation(manager.LockedDetection);
            Send(Box(.99f, 520), Box(.35f, 328));
            Require(manager.State == TargetLockState.TARGET_LOCKED && manager.LostElapsed == 0 &&
                manager.LockedDetection.centerX == 328, "Verified weak continuation did not recover lost track");

            // A 60 px step of a 40 px wide box has zero IoU. The old policy
            // remains in force until summon, even for a high-confidence candidate.
            PrepareContinuation(manager.LockedDetection);
            Send(Box(.9f, 388));
            Require(manager.State == TargetLockState.TARGET_LOST, "Pre-summon matching changed");
            Set(locator, "summoned", true);
            float t = Time.realtimeSinceStartup - 1.1f;
            Set(locator, "verifiedCaptureAt", t);
            Set(locator, "verifiedBoxVelocity", Vector2.zero);
            void Next(float delta, params ObjectDetectionEvent[] boxes)
            {
                t += delta;
                Set(locator, "capturedAt", t);
                Set(locator, "pendingId", frame + 1);
                Send(boxes);
            }
            void CheckLock(float x, string message)
                => Require(manager.State == TargetLockState.TARGET_LOCKED &&
                    manager.LockedDetection.centerX == x, message);

            Next(.08f, Box(.9f, 388));
            CheckLock(388, "Non-overlapping single target did not recover");
            Next(.08f, Box(.99f, 388), Box(.65f, 448));
            CheckLock(448, "Stationary distractor beat the moving target");
            Next(.08f, Box(.85f, 448));
            CheckLock(448, "Sudden stop lost the target");
            Next(.08f, Box(.91f, 388));
            CheckLock(388, "Reversal lost the target");
            Next(.08f);
            Require(manager.State == TargetLockState.TARGET_LOST, "Empty frame synthesized a target");
            Next(.08f, Box(.8f, 268), Box(.99f, 570));
            CheckLock(268, "Short occlusion lost a moving target");
            Next(.08f, Box(.99f, 570));
            Require(manager.State == TargetLockState.TARGET_LOST && manager.LockedDetection.centerX == 268,
                "A distant single box hijacked the lock");
            stereoPassed = false;
            Next(.08f, Box(.92f, 188));
            Require(emitted.centerX == 188 && manager.State == TargetLockState.TARGET_LOST &&
                manager.LockedDetection.centerX == 268, "A stereo failure changed the visual reference");
            stereoPassed = true;
            Next(.12f, Box(.99f, 228), Box(.8f, 308));
            Require(manager.State == TargetLockState.TARGET_LOST,
                "Ambiguous candidates should not be decided by list order");
            Next(.08f, Box(.95f, 328));
            CheckLock(328, "Fresh unambiguous box did not recover");
            // The tall box still overlaps the verified target after a sharp
            // reversal. Dynamic center distance alone rejects it.
            ObjectDetectionEvent Tall(float y) => new ObjectDetectionEvent("Lighter", .9f,
                328, y, 1, 308, y - 80, 348, y + 80);
            Next(.08f, Tall(240));
            Set(locator, "verifiedBoxVelocity", new Vector2(0, -900));
            Next(.08f, Tall(365));
            Require(manager.State == TargetLockState.TARGET_LOCKED && manager.LockedDetection.centerY == 365 &&
                (int)typeof(StereoYoloLocator).GetField("overlapTried", Private).GetValue(locator) == 1,
                "Overlapping target lost on reversal");
            Next(.08f, Tall(240), Tall(242));
            Require(manager.State == TargetLockState.TARGET_LOST && manager.LockedDetection.centerY == 365,
                "Competing overlaps bypassed ambiguity protection");
            Next(.08f, Tall(240));
            Require(manager.State == TargetLockState.TARGET_LOCKED && manager.LockedDetection.centerY == 240,
                "Overlap recovery failed after an ambiguous frame");
            Next(.55f, Box(.9f, 388));
            Require(manager.State == TargetLockState.TARGET_LOST, "Expired velocity revived a distant box");
            Set(locator, "summoned", false);
            Debug.Log("VISUAL_MOTION_ASSOCIATION_CHECKS_PASS");

            PrepareContinuation(manager.LockedDetection);
            Send(Box(.35f, 328, 120));
            Require(manager.State == TargetLockState.TARGET_LOST, "Wrong-size weak candidate continued target");
            PrepareContinuation(manager.LockedDetection, 1f);
            Send(Box(.35f, 328));
            Require(manager.State == TargetLockState.TARGET_LOST, "Old stereo evidence revived weak target");
            PrepareContinuation(manager.LockedDetection);
            tabletop.Reset();
            Send(Box(.35f, 328));
            Require(manager.State == TargetLockState.TARGET_LOST, "Registration reset retained weak continuation permission");

            Invoke(manager, "ClearToNoTarget");
            Send(Box(.35f, 328));
            Require(manager.State == TargetLockState.NO_TARGET, "Expired image lock acquired a weak candidate");
            locator.followMode = LighterFollowMode.HybridGrip;
            Send(Box(.35f)); Send(Box(.35f));
            Require(manager.State == TargetLockState.TARGET_LOCKED, "Visual candidate policy changed legacy hybrid acquisition");
            Debug.Log("VISUAL_CANDIDATE_CHECKS_PASS");
        }
        finally { UnityEngine.Object.DestroyImmediate(host); }
    }
}
