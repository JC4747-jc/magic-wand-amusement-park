using Unity.XR.PXR;
using UnityEngine;

namespace Perception
{
    // Sample a bounded neighbourhood in each eye, not the entire camera image.
    // The principal axis of a connected patch also works past the angle at
    // which fitting the centre of each horizontal scan line becomes unreliable.
    public sealed class LifeCasing
    {
        const int N = 65;
        readonly bool[] plastic = new bool[N * N];
        readonly int[] queue = new int[N * N];

        public bool Fit(byte[] pixels, int stride, Vector2 centre, Vector2 up, Vector2 right,
            out float angle, out Vector2 offset)
        {
            angle = 0;
            offset = default;
            float height = up.magnitude, scale = right.magnitude;
            if (pixels == null || stride < 2560 || pixels.Length < 480 * stride ||
                !(height > 26 && scale > 26 && scale < 330) || !float.IsFinite(centre.sqrMagnitude)) return false;
            float pitch = scale * .022f;
            Vector2 start = centre - Vector2.one * (32 * pitch);
            for (int y = 0; y < N; y++)
            {
                int py = Mathf.FloorToInt(start.y + y * pitch);
                for (int x = 0; x < N; x++)
                {
                    int px = Mathf.FloorToInt(start.x + x * pitch);
                    plastic[y * N + x] = px >= 0 && px < 640 && py >= 0 && py < 480 &&
                        RiotStencil.Blue(pixels, (479 - py) * stride + 4 * px);
                }
            }

            float best = 0;
            for (int i = 0; i < plastic.Length; i++)
            {
                if (!plastic[i]) continue;
                plastic[i] = false;
                int count = 1;
                queue[0] = i;
                float sx = 0, sy = 0, xx = 0, xy = 0, yy = 0;
                for (int j = 0; j < count; j++)
                {
                    int k = queue[j], x = k % N, y = k / N;
                    sx += x; sy += y; xx += x*x; xy += x*y; yy += y*y;
                    if (x > 0) Visit(k - 1, ref count);
                    if (x < N - 1) Visit(k + 1, ref count);
                    if (y > 0) Visit(k - N, ref count);
                    if (y < N - 1) Visit(k + N, ref count);
                }
                if (count < 105 || count > 790) continue;
                sx /= count; sy /= count;
                xx = xx / count - sx*sx;
                xy = xy / count - sx*sy;
                yy = yy / count - sy*sy;
                float gap = Mathf.Sqrt((xx-yy)*(xx-yy) + 4*xy*xy);
                float length = Mathf.Sqrt(6 * (xx + yy + gap)) * pitch;
                if (gap < .41f * (xx + yy) || length < .45f * height || length > 1.03f * scale) continue;
                Vector2 delta = start + new Vector2(sx, sy) * pitch - centre;
                if (delta.magnitude > scale * .48f) continue;
                float score = count / (1 + 12 * delta.sqrMagnitude / (scale * scale));
                if (score <= best) continue;
                float a = .5f * Mathf.Atan2(2 * xy, xx - yy);
                Vector2 axis = new(Mathf.Cos(a), Mathf.Sin(a));
                if (Vector2.Dot(axis, up) < 0) axis = -axis;
                // Express the image axis in the projected world basis. Camera
                // roll and a downward viewing angle are not lighter rotation.
                Vector2 v = ToBasis(axis, up, right);
                float lean = Mathf.Atan2(v.x, v.y) * Mathf.Rad2Deg;
                if (Mathf.Abs(lean) > 70) continue;
                angle = lean;
                offset = ToBasis(delta, up, right) + v.normalized * .095f;
                best = score;
            }
            return best > 0;
        }

        void Visit(int i, ref int count)
        {
            if (!plastic[i]) return;
            plastic[i] = false;
            queue[count++] = i;
        }

        static Vector2 ToBasis(Vector2 p, Vector2 up, Vector2 right)
        {
            float d = right.x * up.y - right.y * up.x;
            if (Mathf.Abs(d) < 1) return Vector2.zero;
            return new Vector2(p.x * up.y - p.y * up.x, right.x * p.y - right.y * p.x) / d;
        }

        internal bool Observe(StereoPairBuffer.Eye eye, XrCameraIntrinsics lens, XrCameraExtrinsics extrinsics,
            Pose head, Vector3 centre, Vector3 side, float height, out float tilt, out Vector2 offset)
        {
            tilt = 0; offset = default;
            var p = extrinsics.pose.Position;
            var q = extrinsics.pose.Orientation;
            var camera = new Pose(new Vector3(p.X, p.Y, p.Z), new Quaternion(q.X, q.Y, q.Z, q.W).normalized);
            var inverse = Quaternion.Inverse(head.rotation);
            Vector3 Optical(Vector3 point) => StereoFusionGeometry.HeadToOptical(inverse * (point - head.position), camera);
            Vector2 Project(Vector3 point) => new(lens.principalPoint.X + lens.focalLength.X * point.x / point.z,
                lens.principalPoint.Y + lens.focalLength.Y * point.y / point.z);
            Vector3 optical = Optical(centre);
            if (optical.z < .14f) return false;
            Vector2 Span(Vector3 axis) => Project(Optical(centre + axis * (.5f * height))) -
                                          Project(Optical(centre - axis * (.5f * height)));
            return Fit(eye.pixels, eye.stride, Project(optical), Span(Vector3.up), Span(side), out tilt, out offset);
        }
    }
}
