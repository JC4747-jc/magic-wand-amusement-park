using System.Collections.Generic;
using UnityEngine;

namespace MagicMR
{
    public sealed class VictoryGesture
    {
        public const float HoldSeconds = .35f;
        float start = -1, last = -1;
        public float Progress => start < 0 ? 0 : Mathf.Clamp01((last-start)/HoldSeconds);
        public static bool Matches(float index, float middle, float ring, float little, float thumbGap) =>
            index > .82f && middle > .82f && ring < .68f && little < .68f && thumbGap > .045f;
        public bool WaitingForOpen { get; private set; }
        public void CancelHold() => start = -1;
        public void Reset() { CancelHold(); WaitingForOpen = false; }

        public bool Step(float now, float index, float middle, float ring, float little, float thumbGap)
        {
            if (now - last > .15f || now < last) CancelHold();
            last = now;
            bool two = index > .82f && middle > .82f && thumbGap > .045f;
            if (WaitingForOpen)
            {
                if (two && ring > .82f && little > .82f) WaitingForOpen = false;
                return false;
            }
            if (!Matches(index,middle,ring,little,thumbGap)) { CancelHold(); return false; }
            if (start < 0) start = now;
            if (now - start < HoldSeconds) return false;
            CancelHold();
            WaitingForOpen = true;
            return true;
        }
    }

    public sealed class GestureReachWindow
    {
        public const float EnterMeters = .25f;
        public const float ExitMeters = .32f;
        float nearAt = -100;
        public bool Allowed { get; private set; }
        public bool Observe(bool valid, float distance, float now)
        {
            if (!valid || !float.IsFinite(distance)) { Reset(); return false; }
            if (distance <= EnterMeters) nearAt = now;
            Allowed = distance <= EnterMeters || (distance <= ExitMeters && now - nearAt <= .65f);
            return Allowed;
        }
        public void Reset() { Allowed = false; nearAt = -100; }
    }

    // Shared pose classification and motion history keep a single hand action
    // from firing two effects, especially on the first open frame after a fist.
    public sealed class TabletopGestureRules
    {
        public const float RepeatCooldownSeconds=.50f, PixelHold=.65f;
        public enum Special { None, Pixels, Ice }
        public Special Requested { get; private set; }
        public struct Sample
        {
            public float time, pinch;
            public Vector3 index, palm, swipeAxis, forward;
            public bool fist, open, pointing, palmDown, allowPixels, allowIce;

            public void Classify(float i,float m,float r,float l)
            {
                int curled=(m<.68f?1:0)+(r<.68f?1:0)+(l<.68f?1:0);
                int straight=(i>.82f?1:0)+(m>.82f?1:0)+(r>.82f?1:0)+(l>.82f?1:0);
                pointing=i>.82f && curled>=2;
                fist=!pointing && curled+(i<.68f?1:0)>=3;
                open=straight>=3;
            }
        }
        public string Status { get; private set; }="Show right hand";
        enum Mode { Idle, Pinch, Fist, Release }
        Mode mode;
        float began, lastClosed, cooldownUntil, lastTime=-100;
        bool fistArmed;
        Vector3 pressStart;
        float pressBegan;
        bool pressing;
        Vector3 tapOrigin;
        float tapBegan;
        int taps;
        bool tapping, extended;

        // Visual cues read the same state as recognition, including the release hysteresis.
        public float FistSeconds => mode == Mode.Fist ? lastClosed - began : 0;
        public bool ChargingPinch => mode == Mode.Pinch && lastTime - began <= .85f;
        public bool Pointing => tapping;
        public bool FirstTap => taps == 1;
        public Vector3 FirstTapPosition { get; private set; }
        public float FreezeCharge(Vector3 palm) => pressing ?
            Mathf.Clamp01((pressStart.y - palm.y) / .07f) : 0;

        public static bool PalmFacesDown(Vector3 wrist,Vector3 indexBase,Vector3 littleBase)
        {
            // Right hand only. Knuckle positions avoid vendor-specific palm rotations.
            var normal=Vector3.Cross(littleBase-indexBase,(indexBase+littleBase)*.5f-wrist);
            return Vector3.Dot(normal.normalized,Vector3.down)>=.7071f;
        }

        public void Reset()
        {
            ClearMotion();
            lastTime=-100;
            cooldownUntil=0;
            Status="Show right hand";
        }
        void ClearMotion()
        {
            mode=Mode.Idle;
            fistArmed=pressing=tapping=extended=false;
            taps=0;
            Requested=Special.None;
        }

        public EditDimension Step(Sample s)
        {
            Requested=Special.None;
            if (s.time-lastTime>.15f || s.time<lastTime) ClearMotion();
            lastTime=s.time;
            if (s.time<cooldownUntil) { Status="Done - pause before next action"; return EditDimension.None; }
            if (mode==Mode.Release)
            {
                if (!s.fist) mode=Mode.Idle;
                return EditDimension.None;
            }
            if (!s.open || !s.palmDown || !s.allowIce) pressing=false;
            if (!s.pointing) { tapping=extended=false; taps=0; }
            if (s.fist)
            {
                if (mode!=Mode.Fist) { began=s.time; fistArmed=false; }
                mode=Mode.Fist;
                lastClosed=s.time;
                fistArmed|=s.time-began>=.12f;
                if (s.allowPixels && s.time-began>=PixelHold)
                    return Start(Special.Pixels,s.time);
                Status=s.allowPixels ? "Open for flower / keep fist for pixels" : "Open for flower";
                return EditDimension.None;
            }
            if (mode==Mode.Fist)
            {
                if (s.time-lastClosed>.7f) { mode=Mode.Idle; Status="Open fingers sooner"; return EditDimension.None; }
                if (s.open && fistArmed) return Fire(EditDimension.Deconstruction,s.time);
                Status="Open fingers";
                return EditDimension.None;
            }

            if (s.pinch<=.035f)
            {
                if (mode!=Mode.Pinch) began=s.time;
                mode=Mode.Pinch;
                pressing=tapping=extended=false;
                taps=0;
                Status="Pinch - release to burn";
                return EditDimension.None;
            }
            if (mode==Mode.Pinch)
            {
                if (s.pinch<.060f) return EditDimension.None;
                mode=Mode.Idle;
                if (s.time-began>=.04f && s.time-began<=.85f)
                    return Fire(EditDimension.Appearance,s.time);
                Status="Pinch then release within 0.85s";
                return EditDimension.None;
            }
            if (s.pointing)
            {
                if (!tapping || s.time-tapBegan>1.15f || (s.index-tapOrigin).sqrMagnitude>.09f*.09f)
                {
                    tapOrigin=s.index; tapBegan=s.time; tapping=true; extended=false; taps=0;
                }
                Vector3 travel=s.index-tapOrigin;
                float stroke=Mathf.Max(-travel.y,Vector3.Dot(travel,s.forward));
                if (stroke>=.020f)
                {
                    if (!extended && taps==0) FirstTapPosition=s.index;
                    extended=true;
                }
                if (extended && travel.sqrMagnitude<=.012f*.012f)
                {
                    extended=false;
                    if (++taps==2 && s.time-tapBegan>=.16f) return Fire(EditDimension.Agency,s.time);
                }
                Status=taps==0 ? "Point - tap twice in air" : "Tap once more";
                return EditDimension.None;
            }

            if (s.open)
            {
                if (s.allowIce && s.palmDown)
                {
                    if (!pressing || s.time-pressBegan>.65f || s.palm.y>pressStart.y)
                    { pressing=true; pressStart=s.palm; pressBegan=s.time; }
                    Vector3 drop=pressStart-s.palm;
                    if (s.time-pressBegan>=.10f && drop.y>=.07f && drop.y>=.85f*drop.magnitude)
                        return Start(Special.Ice,s.time);
                }
                Status=pressing ? "Press down to freeze" : "Pinch / tap twice / fist";
            }
            else Status="Pinch / tap twice / fist";
            return EditDimension.None;
        }

        EditDimension Start(Special effect,float time)
        {
            ClearMotion();
            Requested=effect;
            cooldownUntil=time+RepeatCooldownSeconds;
            mode=Mode.Release;
            Status="Started: "+effect;
            return EditDimension.None;
        }

        EditDimension Fire(EditDimension d,float time)
        {
            ClearMotion();
            cooldownUntil=time+RepeatCooldownSeconds;
            Status="Recognized: "+d;
            return d;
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
