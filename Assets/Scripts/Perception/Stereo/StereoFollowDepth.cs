using System;

namespace Perception
{
    // Built from the last committed detection, expressed in the current
    // exposure's optical frame. Local matches and previews never advance it.
    public struct StereoFollowDepth
    {
        public bool enabled, earlyExit;
        public float age, expectedZ, expectedU, expectedV, verifiedHeight, fy;

        public StereoPatchMatcher.Sampling Sampling(float height, int spreadY, float fxBaseline)
        {
            if (!enabled) return default;
            int outer = Math.Min((int)Math.Round(height * .35f), (int)(height * .5f) - 4);
            int limit = 0;
            if (age > 0 && age <= .5f && expectedZ >= .2f && expectedZ <= 10f)
            {
                // Even at the far end of plausible travel the right patch
                // needs room for a neighbour on each side of the optimum.
                float far = expectedZ + Math.Min(.16f, .015f + 1.2f * age);
                limit = (int)Math.Floor(fxBaseline / far + .5f) + 1;
            }
            return new StereoPatchMatcher.Sampling {
                requiredSearchLimit = limit, earlyExit = earlyExit, requireConsensus = true, checkCrossDepth = earlyExit,
                outerSpreadY = outer > spreadY ? outer : 0
            };
        }

        public bool Conflicts(float z, float u, float v, float width, float height)
        {
            if (!enabled || !(age > 0 && expectedZ >= .2f && expectedZ <= 10f &&
                verifiedHeight > 0 && fy > 0)) return false;
            // Waiting behind an occluder must not by itself make a large
            // fractional jump plausible, especially at close range.
            float allowance = Math.Max(.06f, Math.Min(.15f * expectedZ, Math.Min(.16f, .015f + 1.2f * age)));
            if (Math.Abs(z - expectedZ) <= allowance) return false;

            // Repeated high-confidence matches on one background plane are
            // not independent evidence of movement. Require a change of
            // scale consistent with Z, or a clearly displaced detection.
            // Existing multi-frame relocation checks still apply to both.
            float ratio = (height * z / fy) / verifiedHeight;
            float tolerance = age <= .5f ? 1.25f : 1.5f;
            if (ratio >= 1 / tolerance && ratio <= tolerance) return false;
            return Math.Abs(u - expectedU) <= Math.Max(width, .5f * height) &&
                   Math.Abs(v - expectedV) <= height;
        }
    }
}
