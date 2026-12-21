using UnityEngine;

namespace Perception
{
    // Diagnostics only. All positions are world metres, all times use the Unity
    // realtime clock. A reporting boundary must not interrupt a movement or preview.
    public sealed class VisualFollowMetrics
    {
        public struct Window
        {
            public float seconds, maxPositionGapMs, maxMotionGapMs;
            public int positionChanged, deadbandHeld, unchanged, localAccepted;
            public int smallBoxRejected, depthRejected, invalidBoxRejected, frameRejected;
            public int narrowTried, narrowApplied;
            public int rightOutOfView, depthConflict, fastCross, outerTried, outerApplied;
            public int confidenceRejected, duplicateRejected, travelRejected, edgeRejected, confirming;
            public int localDepthRejected, localTravelRejected, localFollowRejected, localJumpRejected;
            public int localRecoveryCandidates, localRecoveryHeld, localRecoveryApplied;
            public int previewEnds, previewRollback;
            public float previewRollbackMm, maxPreviewRollbackMm;
            public int Accepted => positionChanged + deadbandHeld + unchanged;
            public float ChangedHz => seconds > 0 ? positionChanged / seconds : 0;
            public float AcceptedHz => seconds > 0 ? Accepted / seconds : 0;
        }

        internal Window counts;
        public bool Active { get; private set; }
        float windowStart, lastChange, motionStart, lastEvidence;
        Vector3 reference;
        bool seeded, moving;

        const float MotionDistance = .002f, QuietSeconds = .35f;
        const float ReturnSeconds = .1f, ReturnFloorMm = .1f;
        bool previewing, observingReturn;
        Vector3 previewStart, previewEnd, direction;
        float returnUntil, excursion, peakReturn;

        public void Begin(float now)
        {
            Active = true;
            counts = default;
            windowStart = lastChange = now;
            seeded = moving = previewing = observingReturn = false;
        }

        public void Applied(Vector3 before, Vector3 measured, Vector3 after, float now, bool local)
        {
            if (!Active) return;
            if (local) counts.localAccepted++;
            bool changed = !before.Equals(after);
            if (changed) counts.positionChanged++;
            else if (measured.Equals(before)) counts.unchanged++;
            else counts.deadbandHeld++;

            // Motion is inferred from accepted raw positions, never from display
            // interpolation. Count gaps only up to observed movement, not idle tails.
            if (!seeded) { reference = before; seeded = true; }
            if ((measured - reference).sqrMagnitude >= MotionDistance * MotionDistance)
            {
                if (!moving) motionStart = now;
                moving = true;
                lastEvidence = now;
                reference = measured;
                counts.maxMotionGapMs = Mathf.Max(counts.maxMotionGapMs, (now - motionStart) * 1000);
            }
            else if (now - lastEvidence >= QuietSeconds) moving = false;
            if (!changed) return;
            RecordPositionGap(now);
            lastChange = motionStart = now;
        }

        void RecordPositionGap(float now)
            => counts.maxPositionGapMs = Mathf.Max(counts.maxPositionGapMs, (now - lastChange) * 1000);

        // Only count a retreat of the rendered anchor along the displacement it
        // actually made in preview. A new preview closes the preceding handoff.
        public void Displayed(Vector3 before, Vector3 after, bool preview, float now)
        {
            if (!Active) return;
            if (observingReturn && (preview || now > returnUntil)) FinishReturn();
            if (preview)
            {
                if (!previewing) previewStart = before;
                previewing = true;
                previewEnd = after;
                return;
            }
            if (previewing)
            {
                previewing = false;
                direction = previewEnd - previewStart;
                excursion = direction.magnitude;
                if (excursion > 0) direction /= excursion;
                peakReturn = 0;
                observingReturn = true;
                returnUntil = now + ReturnSeconds;
            }
            if (observingReturn)
                peakReturn = Mathf.Max(peakReturn, Mathf.Min(excursion, Vector3.Dot(previewEnd - after, direction)));
        }

        void FinishReturn()
        {
            observingReturn = false;
            counts.previewEnds++;
            float mm = peakReturn * 1000;
            if (mm < ReturnFloorMm) return;
            counts.previewRollback++;
            counts.previewRollbackMm += mm;
            counts.maxPreviewRollbackMm = Mathf.Max(counts.maxPreviewRollbackMm, mm);
        }

        public Window TakeWindow(float now, bool end = false)
        {
            if (!Active) return default;
            if (observingReturn && (end || now > returnUntil)) FinishReturn();
            RecordPositionGap(now);
            counts.seconds = now - windowStart;
            Window result = counts;
            counts = default;
            windowStart = now;
            if (end) Active = false;
            return result;
        }
    }
}
