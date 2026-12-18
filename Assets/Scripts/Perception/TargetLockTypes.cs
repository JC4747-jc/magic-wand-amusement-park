using System.Collections.Generic;
using UnityEngine;

namespace Perception
{
    public enum TargetLockState
    {
        NO_TARGET = 0,
        TARGET_ACQUIRE = 1,
        TARGET_LOCKED = 2,
        TARGET_LOST = 3
    }

    public enum TargetSelectionMode
    {
        HighestConfidence = 0,
        LargestArea = 1,
        ClosestToCenter = 2
    }

    public interface ITargetSelectionStrategy
    {
        bool TrySelect(IReadOnlyList<ObjectDetectionEvent> candidates, float frameWidth, float frameHeight, out ObjectDetectionEvent selected);
    }

    public interface ITargetMatchingStrategy
    {
        /// <summary>Returns best match index or -1. Also outputs match score.</summary>
        int FindBestMatch(
            ObjectDetectionEvent previous,
            IReadOnlyList<ObjectDetectionEvent> candidates,
            float frameWidth,
            float frameHeight,
            float alpha,
            float beta,
            float minScore,
            out float bestScore);
    }

    public sealed class HighestConfidenceSelection : ITargetSelectionStrategy
    {
        public bool TrySelect(IReadOnlyList<ObjectDetectionEvent> candidates, float frameWidth, float frameHeight, out ObjectDetectionEvent selected)
        {
            selected = default;
            if (candidates == null || candidates.Count == 0)
                return false;

            int best = 0;
            for (int i = 1; i < candidates.Count; i++)
            {
                if (candidates[i].confidence > candidates[best].confidence)
                    best = i;
            }

            selected = candidates[best];
            return true;
        }
    }

    public sealed class LargestAreaSelection : ITargetSelectionStrategy
    {
        public bool TrySelect(IReadOnlyList<ObjectDetectionEvent> candidates, float frameWidth, float frameHeight, out ObjectDetectionEvent selected)
        {
            selected = default;
            if (candidates == null || candidates.Count == 0)
                return false;

            int best = 0;
            for (int i = 1; i < candidates.Count; i++)
            {
                if (candidates[i].Area > candidates[best].Area)
                    best = i;
            }

            selected = candidates[best];
            return true;
        }
    }

    public sealed class ClosestToCenterSelection : ITargetSelectionStrategy
    {
        public bool TrySelect(IReadOnlyList<ObjectDetectionEvent> candidates, float frameWidth, float frameHeight, out ObjectDetectionEvent selected)
        {
            selected = default;
            if (candidates == null || candidates.Count == 0)
                return false;

            float cx = frameWidth * 0.5f;
            float cy = frameHeight * 0.5f;
            int best = 0;
            float bestDist = Dist2(candidates[0], cx, cy);
            for (int i = 1; i < candidates.Count; i++)
            {
                float d = Dist2(candidates[i], cx, cy);
                if (d < bestDist)
                {
                    bestDist = d;
                    best = i;
                }
            }

            selected = candidates[best];
            return true;
        }

        static float Dist2(ObjectDetectionEvent e, float cx, float cy)
        {
            float dx = e.centerX - cx;
            float dy = e.centerY - cy;
            return dx * dx + dy * dy;
        }
    }

    /// <summary>matchScore = alpha * IoU + beta * centerSimilarity</summary>
    public sealed class IoUCenterMatching : ITargetMatchingStrategy
    {
        public int FindBestMatch(
            ObjectDetectionEvent previous,
            IReadOnlyList<ObjectDetectionEvent> candidates,
            float frameWidth,
            float frameHeight,
            float alpha,
            float beta,
            float minScore,
            out float bestScore)
        {
            bestScore = 0f;
            int bestIndex = -1;
            if (candidates == null || candidates.Count == 0)
                return -1;

            float diagonal = UnityEngine.Mathf.Sqrt(frameWidth * frameWidth + frameHeight * frameHeight);
            if (diagonal < 1f)
                diagonal = 1f;

            for (int i = 0; i < candidates.Count; i++)
            {
                ObjectDetectionEvent c = candidates[i];
                float iou = IoU(previous, c);
                float dx = c.centerX - previous.centerX;
                float dy = c.centerY - previous.centerY;
                float dist = UnityEngine.Mathf.Sqrt(dx * dx + dy * dy);
                float centerSim = 1f - UnityEngine.Mathf.Clamp01(dist / diagonal);
                float score = alpha * iou + beta * centerSim;
                if (score > bestScore)
                {
                    bestScore = score;
                    bestIndex = i;
                }
            }

            if (bestIndex < 0 || bestScore < minScore)
                return -1;
            return bestIndex;
        }

        internal static float IoU(ObjectDetectionEvent a, ObjectDetectionEvent b)
        {
            float x1 = UnityEngine.Mathf.Max(a.x1, b.x1);
            float y1 = UnityEngine.Mathf.Max(a.y1, b.y1);
            float x2 = UnityEngine.Mathf.Min(a.x2, b.x2);
            float y2 = UnityEngine.Mathf.Min(a.y2, b.y2);
            float iw = UnityEngine.Mathf.Max(0f, x2 - x1);
            float ih = UnityEngine.Mathf.Max(0f, y2 - y1);
            float inter = iw * ih;
            float union = a.Area + b.Area - inter;
            if (union <= 1e-6f)
                return 0f;
            return inter / union;
        }
    }

    // Only for an already summoned visual target. Predict an image-space search
    // region, never a world pose. All distances are in the source camera pixels.
    internal static class VisualBoxMatching
    {
        internal static Vector2 Center(ObjectDetectionEvent d)
            => new Vector2((d.x1 + d.x2) * .5f, (d.y1 + d.y2) * .5f);

        internal static int Find(ObjectDetectionEvent previous, Vector2 velocity, float dt,
            IReadOnlyList<ObjectDetectionEvent> candidates, float minScore, out float bestScore)
        {
            bestScore = 0;
            if (candidates.Count == 0 || !previous.HasBBox || !(dt > 0 && dt <= .5f)) return -1;

            float size = new Vector2(previous.Width, previous.Height).magnitude;
            // At most 120 ms of motion, fading to zero after a short interruption.
            float horizon = Mathf.Min(dt, .12f) * (1f - Mathf.InverseLerp(.15f, .25f, dt));
            Vector2 step = Vector2.ClampMagnitude(velocity * horizon, Mathf.Min(size, 90f));
            Vector2 center = Center(previous) + step;
            var predicted = new ObjectDetectionEvent(previous.className, previous.confidence,
                center.x, center.y, previous.timestamp, previous.x1 + step.x, previous.y1 + step.y,
                previous.x2 + step.x, previous.y2 + step.y);

            // A zero-overlap match needs at least minScore / 0.7 center similarity.
            // Cap the search even for oversized foreground boxes and long gaps.
            float radius = Mathf.Clamp(size * 1.25f + 400f * Mathf.Min(dt, .15f), 48f, 170f);
            if (candidates.Count == 1) radius *= 1.15f;
            float second = 0;
            int best = -1;
            for (int i = 0; i < candidates.Count; i++)
            {
                var candidate = candidates[i];
                if (!candidate.HasBBox) continue;
                // Keep an unshifted fallback for stops and reversals.
                float score = Mathf.Max(Score(predicted, candidate, radius),
                    .82f * Score(previous, candidate, radius));
                if (score > bestScore)
                {
                    second = bestScore;
                    bestScore = score;
                    best = i;
                }
                else if (score > second) second = score;
            }
            // Do not let list order or confidence break an ambiguous crossing.
            if (bestScore < minScore || (second >= minScore && bestScore - second < .05f)) return -1;
            return best;
        }

        // A sudden reversal or change of scale can leave a box overlapping the
        // verified target but outside the predicted search. Never resolve a tie
        // by list order, and require overlap with the verified box itself.
        internal enum OverlapDecision { NoOverlap, Competing, Ambiguous, CheckStereo, Recover }

        // Called only when Find rejected the frame but the original rule chose a box.
        internal static OverlapDecision EvaluateOverlap(ObjectDetectionEvent reference,
            IReadOnlyList<ObjectDetectionEvent> candidates, int original, float dynamicScore, float minScore)
        {
            var candidate = candidates[original];
            float overlap = IoUCenterMatching.IoU(reference, candidate);
            if (!(overlap > 0)) return OverlapDecision.NoOverlap;
            for (int i = 0; i < candidates.Count; i++)
            {
                if (i == original) continue;
                float other = IoUCenterMatching.IoU(reference, candidates[i]);
                if (other > 0 && other >= overlap - .05f) return OverlapDecision.Competing;
            }
            if (dynamicScore < minScore) return OverlapDecision.Recover;
            // A dynamic tie can only be resolved by independent stereo evidence.
            // With more than two boxes the old pick might not even be a finalist.
            return candidates.Count == 2 ? OverlapDecision.CheckStereo : OverlapDecision.Ambiguous;
        }

        static float Score(ObjectDetectionEvent reference, ObjectDetectionEvent candidate, float radius)
        {
            float distance = Vector2.Distance(Center(reference), Center(candidate));
            float centerSimilarity = Mathf.Clamp01(1f - distance / radius);
            return .3f * IoUCenterMatching.IoU(reference, candidate) + .7f * centerSimilarity;
        }
    }

    public readonly struct LockedTargetEvent
    {
        public readonly bool hasTarget;
        public readonly TargetLockState state;
        public readonly ObjectDetectionEvent detection;
        public readonly float matchScore;
        public readonly float lostSeconds;
        public readonly long timestamp;

        public LockedTargetEvent(
            bool hasTarget,
            TargetLockState state,
            ObjectDetectionEvent detection,
            float matchScore,
            float lostSeconds,
            long timestamp)
        {
            this.hasTarget = hasTarget;
            this.state = state;
            this.detection = detection;
            this.matchScore = matchScore;
            this.lostSeconds = lostSeconds;
            this.timestamp = timestamp;
        }
    }
}
