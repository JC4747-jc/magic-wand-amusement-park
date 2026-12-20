using System.Collections.Generic;
using UnityEngine;

namespace MagicMR
{
    public sealed class GestureReachWindow
    {
        public const float EnterMeters = .20f;
        public const float ExitMeters = .32f;
        public const float GraceSeconds = .65f;
        float nearAt = -100;
        public bool Allowed { get; private set; }
        public bool Observe(bool valid, float distance, float now)
        {
            if (!valid || !float.IsFinite(distance) || distance < 0 || !float.IsFinite(now)) { Reset(); return false; }
            if (distance <= EnterMeters) nearAt = now;
            Allowed = distance <= EnterMeters || (distance <= ExitMeters && now - nearAt <= GraceSeconds);
            return Allowed;
        }
        public void Reset() { Allowed = false; nearAt = -100; }
    }

    // One mutually exclusive recognizer owns a right-hand action. No callback-order races.
    public sealed class TabletopGestureRules
    {
        public const float RepeatCooldownSeconds = .35f;
        public const float MaximumSampleGapSeconds = .15f;
        public const float PinchEnterMeters = .035f, PinchReleaseMeters = .060f;
        public const float PinchMinimumSeconds = .04f, PinchMaximumSeconds = .85f;
        // HCI production FistBurst/PICO pose bridge use the same bounded fist-open window.
        public const float FistMinimumSeconds = StudySpec.FistMinHoldSeconds;
        public const float FistMaximumSeconds = StudySpec.FistMaxBurstSeconds;
        public const float FistRepeatCooldownSeconds = .65f;
        public struct Sample
        {
            public float time, pinch;
            public Vector3 index, palm, swipeAxis;
            public bool fist, open, pointing;
        }
        public string Status { get; private set; } = "Show right hand";
        enum Mode { Idle, Pinch, Fist }
        Mode mode;
        float began, cooldownUntil, lastTime = -100, lastFistFireTime = -100;
        bool fistArmed, waitForTapRelease;
        readonly List<Vector3> circle = new List<Vector3>();
        float circleBegan;
        Vector3 swipeStart, swipeLast, swipeAxis;
        float swipeBegan, swipePath, nextParkSwipe, nextParkGesture;
        bool swiping;

        // Park can keep a palm open between spells. Retain a short, allocation-free
        // history so the start of a stroke need not coincide with a timer boundary.
        readonly Sample[] palmHistory;
        int palmHead, palmCount;
        public TabletopGestureRules() { }
        public TabletopGestureRules(bool continuousPalm)
        {
            if (continuousPalm) palmHistory = new Sample[64];
        }

        bool HorizontalStroke(Sample s)
        {
            if (!swiping) palmCount = 0;
            swiping = true;
            float path = 0, largestStep = 0;
            var last = s.palm;
            // Match HCI instantaneous velocity, with independent stroke evidence
            // below so an isolated tracking discontinuity cannot trigger a spell.
            bool candidate = false;
            if (palmCount > 0 && s.time >= nextParkSwipe)
            {
                var previous = palmHistory[(palmHead + palmHistory.Length - 1) % palmHistory.Length];
                float dt = s.time - previous.time;
                var move = s.palm - previous.palm;
                float length = move.magnitude;
                candidate = dt > 0 && length >= StudySpec.SwipeSpeedThreshold * Mathf.Max(dt, .0001f)
                    && HorizontalEnough(move, length);
            }
            for (int i = 1; candidate && i <= palmCount; ++i)
            {
                var start = palmHistory[(palmHead + palmHistory.Length - i) % palmHistory.Length];
                float duration = s.time - start.time;
                if (duration > .45f) break;
                float step = Vector3.Distance(last, start.palm);
                path += step;
                largestStep = Mathf.Max(largestStep, step);
                last = start.palm;
                // One tracking jump followed by a stationary hand is not a sweep.
                if (duration < .1f || path - largestStep < .03f) continue;
                var delta = s.palm - start.palm;
                float distance = delta.magnitude;
                if (distance < .10f || distance < .55f * duration || distance < .85f * path) continue;
                if (HorizontalEnough(delta, distance)) return true;
            }
            palmHistory[palmHead] = s;
            palmHead = (palmHead + 1) % palmHistory.Length;
            palmCount = Mathf.Min(palmCount + 1, palmHistory.Length);
            return false;
        }

        static bool HorizontalEnough(Vector3 delta, float distance)
        {
            float minimum = StudySpec.SwipeMinHorizontalRatio * Mathf.Max(distance, .0001f);
            return delta.x * delta.x + delta.z * delta.z >= minimum * minimum;
        }

        public void Reset()
        {
            Interrupt();
            lastFistFireTime = -100;
            cooldownUntil = nextParkSwipe = nextParkGesture = 0;
        }

        // Forget incomplete motion on hand loss, UI ownership or reselection.
        // The same controller still owns the previous cast's deadlines.
        internal void Interrupt()
        {
            mode = Mode.Idle; circle.Clear(); swiping = false; palmCount = 0;
            fistArmed = waitForTapRelease = false; lastTime = -100;
            Status = "Show right hand";
        }

        public EditDimension Step(Sample s)
        {
            if (!float.IsFinite(s.time) || !float.IsFinite(s.pinch) || s.pinch < 0 ||
                !TabletopHandSample.Finite(s.index) || !TabletopHandSample.Finite(s.palm) ||
                !TabletopHandSample.Finite(s.swipeAxis) || s.time < lastTime) {
                if (palmHistory != null) Interrupt(); else Reset();
                Status="Invalid or out-of-order hand sample"; return EditDimension.None;
            }
            // Park taps use the HCI fingertip threshold. Selection and wall
            // confirmation keep their separate press/release hysteresis.
            bool park = palmHistory != null;
            bool pressed = s.pinch <= (park ? StudySpec.PinchDistanceThreshold : PinchEnterMeters);
            if (!pressed) waitForTapRelease = false;
            else if (park && s.time < nextParkGesture) waitForTapRelease = true;
            if (s.time - lastTime > MaximumSampleGapSeconds)
            {
                if (park && mode == Mode.Pinch && pressed) waitForTapRelease = true;
                mode = Mode.Idle; circle.Clear(); swiping = false; fistArmed = false;
            }
            lastTime = s.time;
            if (s.time < cooldownUntil)
            {
                if (park && pressed) waitForTapRelease = true;
                Status = "Done - pause before next action";
                return EditDimension.None;
            }

            if (s.fist)
            {
                if (mode != Mode.Fist) { began = s.time; fistArmed = false; }
                mode = Mode.Fist;
                float held = s.time - began;
                fistArmed = held >= FistMinimumSeconds && held <= FistMaximumSeconds;
                circle.Clear(); swiping = false;
                Status = held > FistMaximumSeconds ? "Fist expired - relax and retry" :
                    fistArmed ? "Fist ready - open fingers" : "Hold fist briefly";
                return EditDimension.None;
            }
            if (mode == Mode.Fist)
            {
                if (s.time - began > FistMaximumSeconds) { mode = Mode.Idle; fistArmed = false; Status = "Open fingers sooner"; return EditDimension.None; }
                if (s.open) {
                    // Evaluate at release as well: a valid short hold need not include a frame at the minimum.
                    mode = Mode.Idle;
                    if (s.time - began >= FistMinimumSeconds) return Fire(EditDimension.Deconstruction, s.time);
                    fistArmed = false; Status = "Hold fist briefly"; return EditDimension.None;
                }
                Status = "Open all fingers";
                return EditDimension.None;
            }

            if (pressed)
            {
                if (waitForTapRelease)
                {
                    Status = "Release before a new pinch";
                    return EditDimension.None;
                }
                if (mode != Mode.Pinch) began = s.time;
                mode = Mode.Pinch; circle.Clear(); swiping = false;
                Status = park ? "Release before 0.5s to change appearance" : "Pinch - release to burn";
                return EditDimension.None;
            }
            if (mode == Mode.Pinch)
            {
                if (!park && s.pinch < PinchReleaseMeters) return EditDimension.None;
                mode = Mode.Idle;
                float durationHeld = s.time - began;
                if (park ? durationHeld > 0 && s.time < began + StudySpec.AppearanceTapMaxSeconds
                         : durationHeld >= PinchMinimumSeconds && durationHeld <= PinchMaximumSeconds)
                    return Fire(EditDimension.Appearance, s.time);
                Status = park ? "Try a quicker pinch" : "Pinch then release within 0.85s";
                return EditDimension.None;
            }

            if (s.pointing)
            {
                swiping = false;
                float window = palmHistory != null ? StudySpec.CircleWindowSeconds : 3f;
                if (circle.Count == 0 || s.time - circleBegan > window)
                { circle.Clear(); circleBegan = s.time; circle.Add(s.index); }
                if (Vector3.Distance(circle[circle.Count - 1], s.index) >= .003f) circle.Add(s.index);
                if (circle.Count > 256) { circle.Clear(); return EditDimension.None; }
                Status = "Pointing - complete one circle";
                if (s.time - circleBegan >= .5f && IsClosedCircle(circle))
                {
                    if (palmHistory == null || MeetsParkCircleBounds(circle))
                        return Fire(EditDimension.Agency, s.time);
                    Status = "Trace a wider, rounder circle";
                }
                return EditDimension.None;
            }
            circle.Clear();

            if (s.open)
            {
                if (palmHistory != null)
                {
                    Status = "Open palm - swipe horizontally";
                    return HorizontalStroke(s) ? Fire(EditDimension.Rule, s.time) : EditDimension.None;
                }
                if (!swiping || s.time - swipeBegan > .45f)
                { swiping = true; swipeStart = swipeLast = s.palm; swipeBegan = s.time; swipePath = 0;
                    swipeAxis=s.swipeAxis.sqrMagnitude>.1f?s.swipeAxis.normalized:Vector3.right; }
                swipePath += Vector3.Distance(swipeLast, s.palm); swipeLast = s.palm;
                Vector3 delta = s.palm - swipeStart;
                float duration = s.time - swipeBegan;
                Status = "Open palm - swipe horizontally";
                if (duration >= .1f && delta.magnitude >= .10f && delta.magnitude / duration >= .55f &&
                    delta.magnitude / Mathf.Max(swipePath, .001f) >= .85f &&
                    Mathf.Abs(Vector3.Dot(delta,swipeAxis)) >= .9f * delta.magnitude)
                    return Fire(EditDimension.Rule, s.time);
            }
            else { swiping = false; Status = "Pinch / point-circle / palm-swipe / fist-open"; }
            return EditDimension.None;
        }

        EditDimension Fire(EditDimension d, float time)
        {
            mode = Mode.Idle; circle.Clear(); swiping = false; fistArmed = false;
            // Keep collecting stroke evidence before the deadline, but never
            // dispatch a second Park action inside the HCI global cooldown.
            if (palmHistory != null && time < nextParkGesture) {
                Status = "Done - pause before next action";
                return EditDimension.None;
            }
            if (d == EditDimension.Deconstruction) {
                if (time - lastFistFireTime <= FistRepeatCooldownSeconds) {
                    Status = "Done - pause before next fist-open";
                    return EditDimension.None;
                }
                lastFistFireTime = time;
            }
            if (palmHistory != null)
                nextParkGesture = time + StudySpec.GlobalCooldownSeconds;
            if (palmHistory != null && d == EditDimension.Rule)
                nextParkSwipe = time + StudySpec.SwipeCooldownSeconds;
            cooldownUntil = time + RepeatCooldownSeconds; Status = "Recognized: " + d;
            return d;
        }

        // BridgeTest measures the two largest world-axis spans. Keep the
        // closure test too so a diagonal sweep cannot stand in for a loop.
        static bool MeetsParkCircleBounds(List<Vector3> points)
        {
            var min = points[0];
            var max = min;
            float path = 0;
            for (int i = 1; i < points.Count; i++)
            {
                min = Vector3.Min(min, points[i]);
                max = Vector3.Max(max, points[i]);
                path += Vector3.Distance(points[i - 1], points[i]);
            }
            var size = max - min;
            float major = Mathf.Max(size.x, Mathf.Max(size.y, size.z));
            float second = Mathf.Max(Mathf.Min(size.x, size.y), Mathf.Min(Mathf.Max(size.x, size.y), size.z));
            return path >= StudySpec.CircleMinPathLength && second >= StudySpec.CircleMinAxisSpan &&
                major <= StudySpec.CircleMaxAspectRatio * second;
        }

        public static bool IsClosedCircle(IReadOnlyList<Vector3> points)
        {
            if (points.Count < 16) return false;
            Vector3 center = Vector3.zero, normal = Vector3.zero;
            foreach (var p in points) center += p;
            center /= points.Count;
            for (int i = 1; i < points.Count; i++) normal += Vector3.Cross(points[i - 1] - center, points[i] - center);
            if (normal.magnitude < .001f) return false;
            normal.Normalize();
            float radius = 0, planeError = 0, path = 0;
            foreach (var p in points) { radius += Vector3.Distance(p, center); planeError += Mathf.Abs(Vector3.Dot(p - center, normal)); }
            radius /= points.Count;
            if (radius < .022f || radius > .10f || planeError / points.Count > radius * .25f ||
                Vector3.Distance(points[0], points[points.Count - 1]) > radius * .65f) return false;
            float variance = 0, signedAngle = 0, totalAngle = 0;
            for (int i = 0; i < points.Count; i++)
            {
                variance += Mathf.Pow(Vector3.Distance(points[i], center) - radius, 2);
                if (i == 0) continue;
                float a = Vector3.SignedAngle(points[i - 1] - center, points[i] - center, normal);
                signedAngle += a; totalAngle += Mathf.Abs(a);
                path += Vector3.Distance(points[i - 1], points[i]);
            }
            return Mathf.Sqrt(variance / points.Count) / radius < .30f &&
                Mathf.Abs(signedAngle) >= 290f && Mathf.Abs(signedAngle) / Mathf.Max(totalAngle, 1) > .85f &&
                path >= radius * 5f && path <= radius * 8.5f;
        }
    }
}
