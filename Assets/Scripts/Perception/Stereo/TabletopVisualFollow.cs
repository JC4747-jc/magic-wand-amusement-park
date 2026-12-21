using UnityEngine;

namespace Perception
{
    // Translation only: preserve the registered size and all child animation offsets.
    public sealed class TabletopVisualFollow
    {
        public Vector3 Position { get; private set; }
        public bool AverageMeasurements { get; set; }
        public int SampleCount { get; private set; }
        public float RenderTimeConstant { get; private set; }
        public float SamplePeriod { get; private set; }
        float lastObserved, lastAccepted;
        Vector3 lastRaw, previousVelocity, predictionVelocity;
        Vector3 heldOffset;
        Vector3 candidate,candidateStep;
        float candidateAt;
        int confirmations;
        bool reacquiring;
        // A clip may start in the middle of a confirmed move. Reproduce each
        // filter decision independently, including hidden sub-deadband motion.
        [System.Serializable]
        public sealed class History
        {
            public Vector3 position, lastRaw, previousVelocity, predictionVelocity, heldOffset, candidate, candidateStep;
            public float lastObserved, lastAccepted, period, candidateAt, tau;
            public int confirmations, samples;
            public bool hasObserved, hasAccepted, reacquiring;

            public History(TabletopVisualFollow f)
            {
                position = f.Position; samples = f.SampleCount; period = f.SamplePeriod; tau = f.RenderTimeConstant;
                hasObserved = float.IsFinite(f.lastObserved); hasAccepted = float.IsFinite(f.lastAccepted);
                lastObserved = hasObserved ? f.lastObserved : 0; lastAccepted = hasAccepted ? f.lastAccepted : 0;
                lastRaw = f.lastRaw; previousVelocity = f.previousVelocity; predictionVelocity = f.predictionVelocity;
                heldOffset = f.heldOffset; candidate = f.candidate; candidateStep = f.candidateStep;
                candidateAt = f.candidateAt; confirmations = f.confirmations; reacquiring = f.reacquiring;
            }
#if UNITY_EDITOR
            public bool Replay(bool local, Vector3 raw, float captured, float now, out Vector3 filtered)
            {
                var f = new TabletopVisualFollow {
                    AverageMeasurements = true, Position = position, SampleCount = samples,
                    SamplePeriod = period, RenderTimeConstant = tau,
                    lastObserved = hasObserved ? lastObserved : float.NegativeInfinity,
                    lastAccepted = hasAccepted ? lastAccepted : float.NegativeInfinity,
                    lastRaw = lastRaw, previousVelocity = previousVelocity, predictionVelocity = predictionVelocity,
                    heldOffset = heldOffset, candidate = candidate, candidateStep = candidateStep,
                    candidateAt = candidateAt, confirmations = confirmations, reacquiring = reacquiring
                };
                bool result = local ? f.ContinueLocally(raw, captured, now) : f.Observe(raw, captured, now);
                filtered = f.Position;
                return result;
            }
#endif
        }
        internal bool HasPendingMove => confirmations > 0;
        internal void DiscardPendingMove()
        {
            confirmations = 0;
            candidateStep = Vector3.zero;
        }
        public void Reset(Vector3 position, bool requireConfirmation=false)
        {
            Position = position; confirmations = 0; candidateStep = Vector3.zero; reacquiring = requireConfirmation;
            SampleCount = 0;
            lastObserved = lastAccepted = float.NegativeInfinity;
            lastRaw = position;
            heldOffset = Vector3.zero;
            predictionVelocity = previousVelocity = Vector3.zero;
            RenderTimeConstant = .03f;
            SamplePeriod = .15f;
        }
        public bool Observe(Vector3 point, float now)
            => Observe(point, now, now);

        // Capture time, not Unity Update time, identifies an independent measurement.
        public bool Observe(Vector3 point, float capturedAt, float now)
            => Observe(point, capturedAt, now, false);

        // A template match may continue normal motion, never confirm a relocation.
        internal bool ContinueLocally(Vector3 point, float capturedAt, float now)
            => AverageMeasurements && SampleCount > 0 && confirmations == 0 && !reacquiring &&
               Observe(point, capturedAt, now, true);

        bool Observe(Vector3 point, float capturedAt, float now, bool local)
        {
            if (!float.IsFinite(point.x) || !float.IsFinite(point.y) || !float.IsFinite(point.z)) return false;
            float elapsed = capturedAt - lastAccepted;
            float jumpLimit = .06f;
            if (AverageMeasurements)
            {
                if (!float.IsFinite(capturedAt) || !float.IsFinite(now) || capturedAt <= lastObserved ||
                    now < capturedAt) return false;
                float interval = capturedAt - lastObserved;
                now = capturedAt;
                // A missed exposure at ~6 Hz must not by itself require a new lock.
                if (!reacquiring && SampleCount > 0 && elapsed > Mathf.Clamp(3f * SamplePeriod, .3f, .6f))
                {
                    if (local) return false;
                    reacquiring = true;
                    confirmations = 0;
                }
                if (SampleCount > 0 && !reacquiring && confirmations == 0)
                {
                    // Allow more travel between sparse observations. Cap the allowance
                    // and never let pending outliers expand it by waiting.
                    float speed = Mathf.Clamp(previousVelocity.magnitude + .35f, .65f, 1.5f);
                    jumpLimit = Mathf.Clamp(.015f + speed * interval, .06f, .16f);
                }
            }
            float distance = Vector3.Distance(Position, point);
            if (!AverageMeasurements && !reacquiring && distance <= .003f) { confirmations = 0; return true; }
            // Require repeated evidence for larger moves; one bad depth must not teleport the object.
            bool relocation = reacquiring || distance > jumpLimit;
            if (local && relocation) return false;
            if (AverageMeasurements) lastObserved = capturedAt;
            if (relocation)
            {
                float dt=now-candidateAt;
                Vector3 step=point-candidate;
                bool clustered=step.magnitude<=(reacquiring?.012f:.025f);
                bool moving=dt>0&&dt<=.4f&&step.magnitude<=Mathf.Min(.16f,.015f+dt*1.2f)&&
                    (candidateStep.magnitude<.012f||Vector3.Dot(candidateStep.normalized,step.normalized)>.4f);
                if (confirmations == 0 || dt<0 || dt > .75f || (!clustered&&!moving))
                { confirmations = 1;candidateStep=Vector3.zero; }
                else {confirmations++;candidateStep=step;}
                // Compare adjacent captures, not every moving point to the first one.
                candidate=point;
                candidateAt = now;
                predictionVelocity = Vector3.zero;
                int required = AverageMeasurements && !reacquiring && SampleCount > 0 ? 2 : 3;
                if (confirmations < required) return false;
            }
            if (AverageMeasurements)
            {
                if (relocation || SampleCount == 0)
                {
                    SampleCount = 0;
                    heldOffset = Vector3.zero;
                    previousVelocity = predictionVelocity = Vector3.zero;
                    RenderTimeConstant = .03f;
                    if (relocation || distance > .002f) Position = point;
                }
                else
                {
                    // Bound the effect of one dropped frame while still learning a new capture rate.
                    SamplePeriod = Mathf.Lerp(SamplePeriod, Mathf.Clamp(elapsed, .04f, Mathf.Min(.2f, SamplePeriod * 1.8f)), .25f);
                    Vector3 velocity = (point - lastRaw) / Mathf.Max(.001f, elapsed);
                    // Tune the speed range and display response together. Both affect jitter.
                    float motion = Mathf.InverseLerp(.025f, .23f, velocity.magnitude);
                    // Adaptive exponential filter driven by exposure time, not rendering FPS.
                    // Keep little history in motion so the display transition doesn't stack
                    // on top of a full three-sample delay.
                    float tau = Mathf.Lerp(.085f, .010f, motion);
                    // At high capture rates a single filter step can stay below
                    // the deadband even during sustained slow travel. Retain only
                    // the unpublished part, never a second copy of an applied step.
                    // Use exposure time, not render rate. Sparse input (<=12 Hz)
                    // and fast movement have no carry. It peaks at 75% from 20 Hz.
                    float carry = .75f * Mathf.InverseLerp(1f / 12f, 1f / 20f, elapsed) * (1f - motion);
                    Vector3 from = Position + heldOffset * carry;
                    Vector3 filtered = Vector3.Lerp(from, point, 1f - Mathf.Exp(-elapsed / tau));
                    if (Vector3.Distance(Position, filtered) > Mathf.Lerp(.002f, .0005f, motion))
                        Position = filtered;
                    heldOffset = filtered - Position;
                    RenderTimeConstant = Mathf.Lerp(.037f, .023f, motion);
                    bool consistent = elapsed <= SamplePeriod * 1.6f && velocity.magnitude > .05f &&
                        Vector3.Dot(previousVelocity.normalized, velocity.normalized) > .8f;
                    predictionVelocity = consistent ? Vector3.ClampMagnitude(velocity, previousVelocity.magnitude) : Vector3.zero;
                    previousVelocity = velocity;
                }
                lastRaw = point;
                lastAccepted = now;
                SampleCount++;
            }
            else Position = point;
            confirmations = 0; reacquiring=false; return true;
        }

        // Reuse the direction agreement of the last two velocities. Keep the
        // normal smoothing on stops, reversals, relocations and stale input.
        public float MotionDisplayTimeConstant(float now)
        {
            float age = now - lastAccepted;
            return AverageMeasurements && predictionVelocity.sqrMagnitude > 0 &&
                age >= 0 && age < Mathf.Min(.18f, 2 * SamplePeriod)
                ? .95f * RenderTimeConstant : RenderTimeConstant;
        }

        // Optional lead is bounded in time AND distance. No velocity integration on lost frames.
        public Vector3 Prediction(float now, float leadSeconds)
        {
            float age = now - lastAccepted;
            if (leadSeconds <= 0 || !float.IsFinite(age) || age <= 0 || age >= 2 * SamplePeriod)
                return Vector3.zero;
            float fade = Mathf.Clamp01(2 - age / SamplePeriod);
            return Vector3.ClampMagnitude(predictionVelocity * Mathf.Min(age, Mathf.Min(leadSeconds, .035f)), .015f) * fade;
        }

        public static Vector3 RenderStep(Vector3 displayed, Vector3 target, float dt, float tau)
        {
            if (dt <= 0) return displayed;
            if ((target - displayed).sqrMagnitude < 1e-8f || tau <= 0) return target;
            return Vector3.Lerp(displayed, target, 1f - Mathf.Exp(-dt / tau));
        }
    }
}

