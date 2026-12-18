using System;
using System.IO;

// Bounded, Unity-thread-only pairing for the two RGB streams. Keep one
// previous exposure on each side so a late eye can catch up without a FIFO lag.
public sealed class StereoPairBuffer
{
    public const int Width = 640, Height = 480;
    const int RowBytes = Width * 4;
    const long MaxSkewNs = 5_000_000;

    public sealed class Eye
    {
        public long timestamp;
        public int stride;
        public byte[] pixels;

        public void Prepare(long time, int rowStride, int length)
        {
            if (rowStride < RowBytes || length < (long)rowStride * Height)
                throw new InvalidDataException("Invalid camera RGBA stride or buffer length");
            stride = rowStride;
            timestamp = time;
            if (pixels == null || pixels.Length != length) pixels = new byte[length];
        }

        // Raw PICO rows are bottom-up. Both output images use top-down optical
        // coordinates. The right eye needs no full-size packed colour copy.
        public void Convert(byte[] gray, byte[] colour = null)
        {
            for (int y = 0; y < Height; y++)
            {
                int src = (Height - 1 - y) * stride;
                if (colour != null) Buffer.BlockCopy(pixels, src, colour, y * RowBytes, RowBytes);
                int dst = y * Width;
                for (int x = 0; x < Width; x++, src += 4)
                    gray[dst + x] = (byte)((77 * pixels[src] + 150 * pixels[src + 1] + 29 * pixels[src + 2]) >> 8);
            }
        }
    }

    readonly Eye[] left = { new Eye(), new Eye() };
    readonly Eye[] right = { new Eye(), new Eye() };
    public int Unmatched { get; private set; }
    public Eye Next(bool leftEye)
    {
        var slots = leftEye ? left : right;
        return slots[0].timestamp <= slots[1].timestamp ? slots[0] : slots[1];
    }

    public bool TryPeek(out Eye a, out Eye b)
    {
        a = b = null;
        foreach (var l in left)
        foreach (var r in right)
        {
            if (l.timestamp == 0 || r.timestamp == 0) continue;
            long skew = Math.Abs(l.timestamp - r.timestamp);
            if (skew > MaxSkewNs) continue;
            if (a != null && (l.timestamp < a.timestamp ||
                (l.timestamp == a.timestamp && skew >= Math.Abs(a.timestamp - b.timestamp)))) continue;
            a = l;
            b = r;
        }
        if (a == null)
        {
            // Monotonic streams: only the older eye has missed its pairing window.
            long newestLeft = Math.Max(left[0].timestamp, left[1].timestamp);
            long newestRight = Math.Max(right[0].timestamp, right[1].timestamp);
            foreach (var l in left)
                if (l.timestamp != 0 && l.timestamp < newestRight - MaxSkewNs) { l.timestamp = 0; Unmatched++; }
            foreach (var r in right)
                if (r.timestamp != 0 && r.timestamp < newestLeft - MaxSkewNs) { r.timestamp = 0; Unmatched++; }
            return false;
        }
        return true;
    }

    public void Consume(long leftTime, long rightTime)
    {
        foreach (var l in left) if (l.timestamp <= leftTime) l.timestamp = 0;
        foreach (var r in right) if (r.timestamp <= rightTime) r.timestamp = 0;
    }
}
