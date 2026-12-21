using UnityEngine;
using Unity.Profiling;

namespace Perception
{
    // Detection callbacks are synchronous and can arrive in either subscriber order.
    // Cache the actual sampled ROI, never a list index that target selection can reorder.
    public sealed class StereoMeasurementCache
    {
        [System.Serializable]
        public struct Measurement
        {
            public Rect box;
            public int u, v, spreadX, spreadY;
            public bool tooSmall, narrow, depthConflict;
            public StereoPatchMatcher.Sampling sampling;
            public StereoPatchMatcher.Estimate depth;
            public StereoPatchMatcher.Sample[] samples;

            internal void CheckDepth(StereoFollowDepth follow)
            {
                depthConflict = depth.valid && follow.Conflicts(depth.depthMeters, u, v, box.width, box.height);
            }
        }

#if ENABLE_PROFILER
        static readonly ProfilerMarker DepthMarker = new ProfilerMarker("Lighter.StereoDepth");
#endif
        readonly Measurement[] results = new Measurement[6]; // five overlay candidates + selected target
        long frame = -1;
        int count;
        public int Computations { get; private set; }
        public int Hits { get; private set; }

        public bool TryMeasure(long frameId, ObjectDetectionEvent detection, bool flipBeforeJpeg,
            byte[] left, byte[] right, float fx, float baseline, bool diagnostics, out Measurement result,
            bool allowNarrow = false, StereoFollowDepth follow = default)
        {
            result = default;
            if (!TryBox(detection, flipBeforeJpeg, out Rect box, out Vector2 center)) return false;
            return Measure(frameId, box, center, left, right, fx, baseline, diagnostics, allowNarrow, follow, out result);
        }

        static bool TryBox(ObjectDetectionEvent detection, bool flipBeforeJpeg, out Rect box, out Vector2 center)
        {
            box = default;
            center = default;
            if (!detection.HasBBox) return false;
            // Continuous box edges use [0,480], not the pixel-index interval [0,479].
            float y1 = flipBeforeJpeg ? detection.y1 : 480 - detection.y2;
            float y2 = flipBeforeJpeg ? detection.y2 : 480 - detection.y1;
            if (!(detection.x1 >= 0 && detection.x2 <= 640 && y1 >= 0 && y2 <= 480)) return false;
            box = Rect.MinMaxRect(detection.x1, y1, detection.x2, y2);
            center = new Vector2((detection.x1 + detection.x2) * .5f, (y1 + y2) * .5f);
            return true;
        }

        // A valid uncached ROI remains drawable at the yellow reference depth.
        // A previous exposure must never supply depth to the current overlay.
        public bool TryOverlay(long frameId, ObjectDetectionEvent detection, bool flipBeforeJpeg,
            out Measurement result, out bool cached)
        {
            result = default;
            cached = false;
            if (!TryBox(detection, flipBeforeJpeg, out Rect box, out _)) return false;
            result.box = box;
            if (frameId != frame) return true;
            for (int i = count - 1; i >= 0; i--)
            {
                if (!results[i].box.Equals(box)) continue;
                cached = true;
                result = results[i];
                Hits++;
                break;
            }
            return true;
        }

        // Local tracking already works in normalized, top-down camera coordinates.
        internal bool TryMeasureBox(long frameId, Rect box, byte[] left, byte[] right,
            float fx, float baseline, bool diagnostics, out Measurement result, bool allowNarrow = false,
            StereoFollowDepth follow = default)
        {
            result = default;
            if (!(box.width > 0 && box.height > 0 && box.xMin >= 0 && box.xMax <= 640 &&
                box.yMin >= 0 && box.yMax <= 480)) return false;
            return Measure(frameId, box, box.center, left, right, fx, baseline, diagnostics, allowNarrow, follow, out result);
        }

        bool Measure(long frameId, Rect box, Vector2 center, byte[] left, byte[] right,
            float fx, float baseline, bool diagnostics, bool allowNarrow, StereoFollowDepth follow, out Measurement result)
        {
            result = default;
            if (frameId != frame)
            {
                frame = frameId;
                count = 0;
            }
            int sx = Mathf.Min(24, Mathf.FloorToInt(box.width * .3f) - 5);
            int sy = Mathf.Min(16, Mathf.FloorToInt(box.height * .3f) - 4);
            // A 9x7 patch at +/-2 pixels still leaves >3 px of horizontal
            // margin inside a 20 px box, including centre rounding.
            bool narrow = allowNarrow && sx < 2 && box.width >= 20 && sy >= 2;
            if (narrow) sx = 2;
            var sampling = follow.Sampling(box.height, sy, fx * baseline);
            for (int i = 0; i < count; i++)
            {
                if (!results[i].box.Equals(box) || results[i].narrow != narrow) continue;
                var saved = results[i].sampling;
                if (saved.requiredSearchLimit != sampling.requiredSearchLimit ||
                    saved.requireConsensus != sampling.requireConsensus || saved.checkCrossDepth != sampling.checkCrossDepth ||
                    saved.outerSpreadY != sampling.outerSpreadY || saved.earlyExit != sampling.earlyExit ||
                    (diagnostics && results[i].samples == null && !results[i].tooSmall)) continue;
                // Equal search limits do not imply the same projected target
                // or box scale. Reuse the pixels, recheck the current identity.
                results[i].CheckDepth(follow);
                result = results[i];
                Hits++;
                return true;
            }
            result.box = box;
            result.u = Mathf.RoundToInt(center.x);
            result.v = Mathf.RoundToInt(center.y);
            result.narrow = narrow;
            result.sampling = sampling;
            result.spreadX = sx;
            result.spreadY = sy;
            result.tooSmall = sx < 2 || sy < 2;
            if (!result.tooSmall)
            {
                if (diagnostics)
                {
                    var previous = count < results.Length ? results[count].samples : null;
                    result.samples = previous != null && previous.Length == sampling.SampleCapacity
                        ? previous : new StereoPatchMatcher.Sample[sampling.SampleCapacity];
                }
#if ENABLE_PROFILER
                using var marker = DepthMarker.Auto();
#endif
                result.depth = StereoPatchMatcher.EstimateDepth(left, right, 640, 480,
                    result.u, result.v, fx, baseline, sx, sy, result.samples, sampling);
                result.CheckDepth(follow);
                Computations++;
            }
            if (count < results.Length) results[count++] = result;
            return true;
        }
    }
}
