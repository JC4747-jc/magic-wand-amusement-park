using UnityEngine;

namespace MagicMR
{
    // A turning thumb still looks like a closed fist. Reserve the whole stroke
    // until the fingers uncurl, including after a brief loss of thumb tracking.
    public sealed class TabletopDismissGesture
    {
        public const float HoldSeconds = .5f;
        public enum Result { Pass, Holding, Fire, Release }
        public bool Reserved { get; private set; }
        public float Progress { get; private set; }
        bool fired;
        float began, last;

        public static bool IsDown(float index, float middle, float ring, float little,
            Vector3 thumbBase, Vector3 thumbJoint, Vector3 thumbTip, Vector3 indexTip)
        {
            // Use the same hand proportions and straight-thumb test as summon.
            // Mirror in world Y so rolling the headset cannot invert this pose.
            Vector3 Mirror(Vector3 p) => new Vector3(p.x, -p.y, p.z);
            Vector3 direction = thumbTip - thumbBase;
            return thumbTip.y < indexTip.y - .022f && direction.y < -.025f &&
                Vector3.Dot(direction.normalized, Vector3.down) >= .68f &&
                TabletopSummonGesture.IsThumbsUp(index, middle, ring, little,
                    Mirror(thumbBase), Mirror(thumbJoint), Mirror(thumbTip), Mirror(indexTip));
        }

        public void Interrupt() { began = -1; Progress = 0; }
        public void Reset() { Interrupt(); Reserved = fired = false; }

        public Result Step(bool down, bool uncurled, float now)
        {
            if (!down)
            {
                if (!Reserved) return Result.Pass;
                Interrupt();
                if (uncurled) Reset();
                return Result.Release;
            }
            if (fired) return Result.Release;
            if (!Reserved || began < 0 || now < last || now - last > .15f) began = now;
            Reserved = true;
            last = now;
            Progress = Mathf.Clamp01((now - began) / HoldSeconds);
            if (Progress < 1) return Result.Holding;
            fired = true;
            return Result.Fire;
        }
    }
}
