using UnityEngine;

namespace Perception
{
    // Translation search between YOLO observations. All coordinates are top-down
    // in the 640x480 left eye. Neither the template nor its lifetime can be
    // refreshed from a local result.
    public sealed class ShortVisualTrack
    {
        const int Width = 640, Height = 480;
        const int Columns = 6, Rows = 12, Count = Columns * Rows;
        const int Radius = 36, Stride = 2, Side = 2 * Radius / Stride + 1;
        const int RefineRadius = 3;
        // Never extend the template lifetime beyond the original YOLO exposure.
        const float MaxGap = .40f;
        const int MaxAttempts = 5;
        const int BonusAttempts = 3;
        const int Renewal = 2, HardLimit = 12;
        internal enum SearchStatus { Ready, NoTemplate, LowTexture, Superseded, OutOfOrder, Expired, Exhausted }
        SearchStatus templateStatus = SearchStatus.NoTemplate;
        readonly LighterAppearanceTrack bands = new LighterAppearanceTrack();
        readonly int[] pixels = new int[Count];
        readonly float[] pattern = new float[Count];
        readonly float[] scores = new float[Side * Side];
        // Adjacent searches read the same 3x3 pixel sums thousands of times.
        // Bound the scratch space, and use direct reads for very large boxes.
        readonly ushort[] sums = new ushort[32768];
        readonly int[] sumOffsets = new int[Count];
        int sumStride;
        Vector2 confirmedOffset, candidateOffset, localVelocity;
        float confirmedAt;
        bool hasCandidate;
        internal bool JumpRejected { get; private set; }
        public bool RecoveryCandidate { get; private set; }
        Vector2 turnVelocity;
        bool turned, missedTemplate;
        Vector3 pendingPoint;
        int pendingAttempt;
        float pendingTime;
        Rect reference;
        float seedTime, lastSearch, energy;
        int attempts;
        int attemptLimit = MaxAttempts;

        public void Reset()
        {
            bands.Reset();
            templateStatus = SearchStatus.NoTemplate;
            seedTime = lastSearch = float.NegativeInfinity;
            confirmedOffset = candidateOffset = localVelocity = Vector2.zero;
            hasCandidate = JumpRejected = false;
            turned = missedTemplate = RecoveryCandidate = false;
            pendingAttempt = -1;
            attempts = 0;
            attemptLimit = MaxAttempts;
        }

        public static bool Inside(Rect box) => box.xMin > 4 && box.xMax < Width - 4 &&
            box.yMin > 4 && box.yMax < Height - 4;

        public void Capture(byte[] gray, Rect box, float time)
        {
            Reset();
            if (!Inside(box) || !float.IsFinite(time) || gray == null || gray.Length != Width * Height ||
                box.width < 12 || box.height < 24) return;
            templateStatus = SearchStatus.LowTexture;
            bands.Capture(gray, box);
            if (!bands.Ready) return;
            reference = box;
            float sum = 0;
            for (int y = 0; y < Rows; y++)
            for (int x = 0; x < Columns; x++)
            {
                int u = Mathf.RoundToInt(box.xMin + box.width * (.12f + .76f * (x + .5f) / Columns));
                int v = Mathf.RoundToInt(box.yMin + box.height * (y + .5f) / Rows);
                int i = y * Columns + x;
                pixels[i] = v * Width + u;
                pattern[i] = Patch(gray, pixels[i]);
                sum += pattern[i];
            }
            energy = 0;
            for (int i = 0; i < Count; i++)
            {
                pattern[i] -= sum / Count;
                energy += pattern[i] * pattern[i];
            }
            // Each patch is a sum of nine pixels. Reject near-uniform templates.
            if (energy < Count * 81 * 9) { bands.Reset(); return; }
            confirmedAt = seedTime = lastSearch = time;
            templateStatus = SearchStatus.Ready;
        }

        internal SearchStatus CheckSearch(float time, float verifiedAt)
        {
            if (templateStatus != SearchStatus.Ready) return templateStatus;
            if (seedTime != verifiedAt) return SearchStatus.Superseded;
            if (!float.IsFinite(time) || time <= lastSearch) return SearchStatus.OutOfOrder;
            if (time > seedTime + MaxGap) return SearchStatus.Expired;
            return attempts >= attemptLimit ? SearchStatus.Exhausted : SearchStatus.Ready;
        }

        // Only an applied 3D point counts. First five earn 6-8, 7/8 earn 9-10,
        // 9/10 earn 11-12. Never advance the original seed time.
        public void ConfirmLocalUpdate()
        {
            if (!hasCandidate) return;
            hasCandidate = false;
            // Pixel quantization makes the last step noisy at high input rates.
            Vector2 stepVelocity = (candidateOffset - confirmedOffset) / (lastSearch - confirmedAt);
            bool reverseX = Reversed(localVelocity.x, stepVelocity.x);
            bool reverseY = Reversed(localVelocity.y, stepVelocity.y);
            localVelocity = confirmedAt > seedTime ? Vector2.Lerp(localVelocity, stepVelocity, .5f) : stepVelocity;
            // Keep the original prediction for the primary jump guard. Only
            // the secondary check can discard momentum on a reversing axis.
            turned = reverseX || reverseY;
            turnVelocity = new Vector2(reverseX ? stepVelocity.x : localVelocity.x,
                reverseY ? stepVelocity.y : localVelocity.y);
            missedTemplate = false;
            pendingAttempt = -1;
            confirmedOffset = candidateOffset;
            confirmedAt = lastSearch;
            if (attemptLimit == MaxAttempts) attemptLimit += BonusAttempts;
            else if (attemptLimit < HardLimit && attempts > attemptLimit - Renewal)
                attemptLimit += Renewal;
        }
        internal bool LastSearchBonus => attempts > MaxAttempts;
        internal bool LastSearchAdaptive => attempts > MaxAttempts + BonusAttempts;
        internal int Attempts => attempts;

        public bool CanSearch(float time, float verifiedAt)
            => CheckSearch(time, verifiedAt) == SearchStatus.Ready;

        // Read after TryFind. Measures the additional coverage over 1.10.7.
        internal bool LastSearchExtended => attempts > 3 || lastSearch > seedTime + .22f;

        // A tiny box filter keeps translations of odd pixel counts visible on
        // the two-pixel grid. Precomputed offsets avoid resampling a full ROI.
        static int Patch(byte[] g, int i) =>
            g[i-Width-1] + g[i-Width] + g[i-Width+1] +
            g[i-1] + g[i] + g[i+1] +
            g[i+Width-1] + g[i+Width] + g[i+Width+1];

        void PrepareSums(byte[] gray, int x0, int y0)
        {
            // The first/last samples delimit the complete grid, including
            // refinement around both the winner and the runner-up.
            int left = Mathf.Max(1, pixels[0] % Width + x0 - RefineRadius);
            int top = Mathf.Max(1, pixels[0] / Width + y0 - RefineRadius);
            int right = Mathf.Min(Width - 2, pixels[Count - 1] % Width + x0 + 2 * Radius + RefineRadius);
            int bottom = Mathf.Min(Height - 2, pixels[Count - 1] / Width + y0 + 2 * Radius + RefineRadius);
            int stride = right - left + 1;
            sumStride = 0;
            if (stride < 1 || bottom < top || stride * (bottom - top + 1) > sums.Length) return;
            sumStride = stride;
            for (int i = 0; i < Count; i++)
                sumOffsets[i] = (pixels[i] / Width - top) * stride + pixels[i] % Width - left;
            int dst = 0;
            for (int y = top; y <= bottom; y++)
            {
                int p = y * Width + left;
                int a = gray[p - Width - 1] + gray[p - 1] + gray[p + Width - 1];
                int b = gray[p - Width] + gray[p] + gray[p + Width];
                for (int x = left; x <= right; x++, p++)
                {
                    int c = gray[p - Width + 1] + gray[p + 1] + gray[p + Width + 1];
                    sums[dst++] = (ushort)(a + b + c);
                    a = b;
                    b = c;
                }
            }
        }

        float Correlation(byte[] gray, int x, int y)
        {
            if (reference.xMin + x <= 4 || reference.xMax + x >= Width - 4 ||
                reference.yMin + y <= 4 || reference.yMax + y >= Height - 4) return -1;
            float sum = 0, square = 0, cross = 0;
            int offset = y * (sumStride > 0 ? sumStride : Width) + x;
            for (int i = 0; i < Count; i++)
            {
                float value = sumStride > 0 ? sums[sumOffsets[i] + offset] : Patch(gray, pixels[i] + offset);
                sum += value;
                square += value * value;
                cross += pattern[i] * value;
            }
            float variance = square - sum * sum / Count;
            return variance >= Count * 81 * 9 ? cross / Mathf.Sqrt(variance * energy) : -1;
        }

        // A lookalike can have identical texture and depth. Compare against
        // the last applied point, without giving a rejected jump more and
        // more slack on repeated searches. Never renew the YOLO timestamp.
        bool Consistent(Rect box, Vector2 velocity, float time)
        {
            // A stale or noisy YOLO velocity can point past a stop. Use the
            // last applied step for this check only, never to steer the search.
            var speed = Vector2.ClampMagnitude(confirmedAt > seedTime ? localVelocity : velocity, 400f);
            Vector2 origin = reference.center + confirmedOffset;
            float elapsed = time - confirmedAt;
            // After a genuine gap a stop near the last point is plausible.
            // Do not grant this exception across rapid repeated attempts.
            if (elapsed > .1f && time - lastSearch > .05f &&
                (box.center - origin).sqrMagnitude <= .25f * reference.width * reference.width)
                return true;
            Vector2 expected = origin + speed * elapsed;
            float fraction = confirmedAt > seedTime ? .45f : .5f;
            float slack = Mathf.Max(Mathf.Clamp(fraction * reference.width, 12, 28),
                Mathf.Min(32, 300 * (time - lastSearch)));
            return (box.center - expected).sqrMagnitude <= slack * slack;
        }

        static bool Reversed(float previous, float step) =>
            Mathf.Abs(previous) >= 80f && previous * step < 0;

        // A second, narrower hypothesis for an otherwise rejected match.
        // Never use the candidate itself to infer a change of direction.
        bool PlausibleRecovery(Rect box, Vector2 velocity, float time)
        {
            float dt = time - confirmedAt;
            if (confirmedAt <= seedTime || dt > .10f) return false;
            Vector2 delta = box.center - (reference.center + confirmedOffset);
            float tolerance = Mathf.Clamp(reference.width * .35f, 8, 14);
            if (turned && delta.sqrMagnitude <= tolerance * tolerance)
            {
                // After a texture miss the old velocity has little predictive
                // value at a turn. Limit extrapolation to one camera interval.
                float lead = missedTemplate ? Mathf.Min(dt, .04f) : dt;
                Vector2 predicted = Vector2.ClampMagnitude(turnVelocity, 400f) * lead;
                return (delta - predicted).sqrMagnitude <= tolerance * tolerance;
            }
            // Exceed 400 px/s only when the detection history and an applied
            // local measurement independently support fast, aligned movement.
            if (turned || missedTemplate || localVelocity.sqrMagnitude <= 400f * 400f ||
                velocity.sqrMagnitude <= 400f * 400f ||
                Vector2.Dot(localVelocity.normalized, velocity.normalized) < .94f) return false;
            Vector2 fast = Vector2.ClampMagnitude(localVelocity, Mathf.Min(850f, velocity.magnitude));
            return (delta - fast * dt).sqrMagnitude <= tolerance * tolerance;
        }

        // Called only after valid stereo, depth conflict and travel checks.
        // Weak evidence must agree in world space on consecutive attempts.
        // Staging a point never earns another attempt or updates the anchor.
        public bool CheckRecovery(Vector3 point, float depthError, int inliers, float confidence)
        {
            if (!hasCandidate || !RecoveryCandidate || !(depthError >= 0 && depthError <= .08f) ||
                inliers < 3 || !(confidence >= .025f)) return false;
            if (inliers >= 5 && confidence >= .04f && depthError <= .04f) return true;
            float dt = lastSearch - pendingTime;
            if (pendingAttempt == attempts - 1 && dt > 0 && dt <= .06f &&
                Vector3.Distance(point, pendingPoint) <= .01f + 1.2f * dt) return true;
            pendingPoint = point;
            pendingTime = lastSearch;
            pendingAttempt = attempts;
            return false;
        }

        public bool TryFind(byte[] gray, float time, float verifiedAt, Vector2 velocity, out Rect found,
            bool guardJumps = false, bool adaptiveMotion = false)
        {
            found = default;
            JumpRejected = hasCandidate = RecoveryCandidate = false;
            if (!CanSearch(time, verifiedAt) || gray == null || gray.Length != Width * Height) return false;
            bool matched = Search(gray, time, velocity, out found);
            JumpRejected = matched && guardJumps && !Consistent(found, velocity, time);
            if (JumpRejected && adaptiveMotion && PlausibleRecovery(found, velocity, time))
            {
                RecoveryCandidate = true;
                JumpRejected = false;
            }
            if (!matched) missedTemplate = true;
            lastSearch = time;
            attempts++;
            if (!matched || JumpRejected) { found = default; return false; }
            candidateOffset = found.center - reference.center;
            hasCandidate = true;
            return true;
        }

        // Read-only with respect to the YOLO template and empty-reply budget.
        // A pending, older reply must still be able to use its own exposure.
        // Preview cannot bypass the primary guard via an unverified recovery.
        internal bool TryPreview(byte[] gray, float time, float verifiedAt, Vector2 velocity, out Rect found,
            bool guardJumps = false)
        {
            found = default;
            if (!CanSearch(time, verifiedAt) || gray == null || gray.Length != Width * Height ||
                !Search(gray, time, velocity, out var candidate) ||
                (guardJumps && !Consistent(candidate, velocity, time))) return false;
            found = candidate;
            return true;
        }

        bool Search(byte[] gray, float time, Vector2 velocity, out Rect found)
        {
            found = default;
            // The search always includes the original center, even after a stop.
            Vector2 step = Vector2.ClampMagnitude(velocity * (time - seedTime), Radius - 2);
            int x0 = Mathf.RoundToInt(step.x) - Radius, y0 = Mathf.RoundToInt(step.y) - Radius;
            PrepareSums(gray, x0, y0);
            float best = -1;
            int bx = 0, by = 0;
            for (int y = 0; y < Side; y++)
            for (int x = 0; x < Side; x++)
            {
                float score = Correlation(gray, x0 + x * Stride, y0 + y * Stride);
                scores[y * Side + x] = score;
                if (score > best) { best = score; bx = x; by = y; }
            }
            if (best < .35f) return false;

            // Refine the runner-up too. On a two-pixel grid the same pattern
            // shifted by one pixel can otherwise look less similar than it is.
            float separation = Mathf.Clamp(reference.width * .45f, 8, 20) / Stride;
            float second = -1;
            int sx = 0, sy = 0;
            for (int y = 0; y < Side; y++)
            for (int x = 0; x < Side; x++)
            {
                int dx = x - bx, dy = y - by;
                float score = scores[y * Side + x];
                if (dx * dx + dy * dy >= separation * separation && score > second)
                { second = score; sx = x; sy = y; }
            }
            best = Refine(gray, x0 + bx * Stride, y0 + by * Stride, out var offset);
            if (best < .76f) return false;
            if (second >= .35f &&
                Refine(gray, x0 + sx * Stride, y0 + sy * Stride, out _) >= best - .06f) return false;
            var candidate = new Rect(reference.position + offset, reference.size);
            if (bands.Score(gray, candidate) < .75f) return false;
            found = candidate;
            return true;
        }

        float Refine(byte[] gray, int cx, int cy, out Vector2 offset)
        {
            float best = -1;
            offset = default;
            for (int y = cy - RefineRadius; y <= cy + RefineRadius; y++)
            for (int x = cx - RefineRadius; x <= cx + RefineRadius; x++)
            {
                float score = Correlation(gray, x, y);
                if (score > best) { best = score; offset = new Vector2(x, y); }
            }
            return best;
        }
    }
}
