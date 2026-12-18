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
        Rect reference;
        float seedTime, lastSearch, energy;
        int attempts;
        int attemptLimit = MaxAttempts;

        public void Reset()
        {
            bands.Reset();
            templateStatus = SearchStatus.NoTemplate;
            seedTime = lastSearch = float.NegativeInfinity;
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
            seedTime = lastSearch = time;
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
            if (attempts <= 0) return;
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

        float Correlation(byte[] gray, int x, int y)
        {
            if (reference.xMin + x <= 4 || reference.xMax + x >= Width - 4 ||
                reference.yMin + y <= 4 || reference.yMax + y >= Height - 4) return -1;
            float sum = 0, square = 0, cross = 0;
            int offset = y * Width + x;
            for (int i = 0; i < Count; i++)
            {
                float value = Patch(gray, pixels[i] + offset);
                sum += value;
                square += value * value;
                cross += pattern[i] * value;
            }
            float variance = square - sum * sum / Count;
            return variance >= Count * 81 * 9 ? cross / Mathf.Sqrt(variance * energy) : -1;
        }

        public bool TryFind(byte[] gray, float time, float verifiedAt, Vector2 velocity, out Rect found)
        {
            found = default;
            if (!CanSearch(time, verifiedAt) || gray == null || gray.Length != Width * Height) return false;
            lastSearch = time;
            attempts++;
            return Search(gray, time, velocity, out found);
        }

        // Read-only with respect to the YOLO template and empty-reply budget.
        // A pending, older reply must still be able to use its own exposure.
        internal bool TryPreview(byte[] gray, float time, float verifiedAt, Vector2 velocity, out Rect found)
        {
            found = default;
            return CanSearch(time, verifiedAt) && gray != null && gray.Length == Width * Height &&
                Search(gray, time, velocity, out found);
        }

        bool Search(byte[] gray, float time, Vector2 velocity, out Rect found)
        {
            found = default;
            // The search always includes the original center, even after a stop.
            Vector2 step = Vector2.ClampMagnitude(velocity * (time - seedTime), Radius - 2);
            int x0 = Mathf.RoundToInt(step.x) - Radius, y0 = Mathf.RoundToInt(step.y) - Radius;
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
            for (int y = cy - 3; y <= cy + 3; y++)
            for (int x = cx - 3; x <= cx + 3; x++)
            {
                float score = Correlation(gray, x, y);
                if (score > best) { best = score; offset = new Vector2(x, y); }
            }
            return best;
        }
    }
}
