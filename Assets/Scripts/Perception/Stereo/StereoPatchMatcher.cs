using System;

public static class StereoPatchMatcher
{
    [Serializable]
    public struct Sample
    {
        public int x, y;
        internal int integerDisparity;
        public bool valid, inlier;
        public float disparity, confidence, texture;
        public int verticalOffset;
        public string reason;
    }
    [Serializable]
    public struct Estimate
    {
        public bool valid;
        public float disparityPixels;
        public float depthMeters;
        public float confidence;
        public float validRatio;
        public float verticalOffsetPixels;
        public int acceptedSamples;
        public int attemptedSamples;
        public int matchedSamples;
        public string reason;
    }

    struct Match
    {
        public bool valid;
        public float disparity;
        public int integerDisparity;
        public float confidence;
        public int verticalOffset;
        public float texture;
        public string reason;
    }

    const int PatchRadiusX = 4;
    const int PatchRadiusY = 3;
    const int MinDisparity = 2;
    const int MaxDisparity = 120;
    const int MaxVerticalOffset = 5;
    const float MinimumTexture = 4f;
    const float MinimumConfidence = 0.025f;

    static readonly int[] SampleOffsetX = { -24, 0, 24, -24, 0, 24, -24, 0, 24 };
    static readonly int[] SampleOffsetY = { -16, -16, -16, 0, 0, 0, 16, 16, 16 };

    // One scratch area per calling thread. No array from it escapes EstimateDepth.
    sealed class Scratch
    {
        public readonly float[] disparity = new float[9], confidence = new float[9],
            vertical = new float[9], sorted = new float[9];
        public readonly int[] costs = new int[MaxDisparity + 1], offsets = new int[MaxDisparity + 1];
        public readonly int[] rightSums = new int[2 * MaxVerticalOffset + 1];
    }
    [ThreadStatic] static Scratch threadScratch;
    static readonly string[] InsufficientMatches =
        { "Only 0/9 textured matches", "Only 1/9 textured matches", "Only 2/9 textured matches" };

    // Mean-adjusted byte differences are in [-510, 510]. Avoid a branch for
    // each pixel in the inner loop (up to 742k differences per detection).
    [System.Runtime.CompilerServices.MethodImpl(System.Runtime.CompilerServices.MethodImplOptions.AggressiveInlining)]
    static int Magnitude(int delta)
    {
        int sign = delta >> 31;
        return (delta ^ sign) - sign;
    }

    static bool ReturnsToSource(byte[] left, byte[] right, int width, int height,
        int x, int y, int disparity, int verticalOffset)
    {
        // Compare discrete patch centers before using subpixel disparity for depth.
        Match reverse = MatchPoint(right, left, width, height, x - disparity, y + verticalOffset, 1);
        return reverse.valid && Math.Abs(disparity - reverse.integerDisparity) <= 1
            && Math.Abs(verticalOffset + reverse.verticalOffset) <= 1;
    }

    // Only inspect inliers from an already accepted forward estimate. Keep its depth unchanged.
    public static bool HasTreeStereoSupport(byte[] left, byte[] right, int width, int height, Sample[] samples)
    {
        int returned = 0;
        foreach (var sample in samples)
        {
            if (!sample.inlier) continue;
            if (ReturnsToSource(left, right, width, height, sample.x, sample.y,
                sample.integerDisparity, sample.verticalOffset) && ++returned == 2) return true;
        }
        return false;
    }

    public static Estimate EstimateDepth(byte[] leftGray, byte[] rightGray, int width, int height,
        int centerX, int centerY, float focalLengthPixels, float baselineMeters, int spreadX = 24, int spreadY = 16,
        Sample[] samples = null, bool checkLeftRight = false)
    {
        if (samples != null) Array.Clear(samples, 0, samples.Length);
        var result = new Estimate
        {
            attemptedSamples = SampleOffsetX.Length,
            reason = "No reliable stereo matches"
        };
        if (leftGray == null || rightGray == null || leftGray.Length != width * height ||
            rightGray.Length != width * height || width < 64 || height < 48)
        {
            result.reason = "Invalid grayscale frame buffers";
            return result;
        }
        if (!Finite(focalLengthPixels) || focalLengthPixels <= 0 ||
            !Finite(baselineMeters) || baselineMeters <= 0)
        {
            result.reason = "Invalid stereo calibration";
            return result;
        }

        var scratch = threadScratch ??= new Scratch();
        var disparities = scratch.disparity;
        var confidences = scratch.confidence;
        var verticalOffsets = scratch.vertical;
        int count = 0;
        for (int i = 0; i < SampleOffsetX.Length; i++)
        {
            int x = centerX + Math.Sign(SampleOffsetX[i]) * spreadX;
            int y = centerY + Math.Sign(SampleOffsetY[i]) * spreadY;
            Match match = MatchPoint(leftGray, rightGray, width, height, x, y, -1);
            if (checkLeftRight && match.valid &&
                !ReturnsToSource(leftGray, rightGray, width, height, x, y, match.integerDisparity, match.verticalOffset))
            {
                match.valid = false;
                match.reason = "LEFT_RIGHT_INCONSISTENT";
            }
            if (samples != null && i < samples.Length)
                samples[i] = new Sample { x = x, y = y, integerDisparity = match.integerDisparity, valid = match.valid, disparity = match.disparity,
                    confidence = match.confidence, texture = match.texture, verticalOffset = match.verticalOffset,
                    reason = match.reason };
            if (!match.valid) continue;
            disparities[count] = match.disparity;
            confidences[count] = match.confidence;
            verticalOffsets[count] = match.verticalOffset;
            count++;
        }

        result.matchedSamples = count;
        if (count < 3)
        {
            result.reason = InsufficientMatches[count];
            return result;
        }

        float medianDisparity = Median(disparities, count);
        float tolerance = Math.Max(2f, medianDisparity * 0.25f);
        if (samples != null)
            for (int i = 0; i < Math.Min(samples.Length, SampleOffsetX.Length); i++)
                samples[i].inlier = samples[i].valid && Math.Abs(samples[i].disparity - medianDisparity) <= tolerance;
        // Compact in place. The write index never passes the current read index.
        int accepted = 0;
        for (int i = 0; i < count; i++)
        {
            if (Math.Abs(disparities[i] - medianDisparity) > tolerance) continue;
            disparities[accepted] = disparities[i];
            confidences[accepted] = confidences[i];
            verticalOffsets[accepted] = verticalOffsets[i];
            accepted++;
        }

        result.acceptedSamples = accepted;
        result.validRatio = accepted / (float)SampleOffsetX.Length;
        if (accepted < 3)
        {
            result.reason = "Stereo matches disagree on disparity";
            return result;
        }

        float disparity = Median(disparities, accepted);
        float depth = focalLengthPixels * baselineMeters / disparity;
        result.disparityPixels = disparity;
        result.depthMeters = depth;
        result.confidence = Median(confidences, accepted);
        result.verticalOffsetPixels = Median(verticalOffsets, accepted);
        if (!Finite(depth) || depth < 0.20f || depth > 10f)
        {
            result.reason = "Estimated depth is outside 0.20-10.0 m";
            return result;
        }

        result.valid = true;
        result.disparityPixels = disparity;
        result.depthMeters = depth;
        result.confidence = Median(confidences, accepted);
        result.validRatio = accepted / (float)SampleOffsetX.Length;
        result.verticalOffsetPixels = Median(verticalOffsets, accepted);
        result.acceptedSamples = accepted;
        result.reason = "OK";
        return result;
    }

    static Match MatchPoint(byte[] left, byte[] right, int width, int height, int x, int y, int direction)
    {
        var result = new Match { reason = "PATCH_OUT_OF_BOUNDS" };
        int available = direction < 0 ? x - PatchRadiusX - 1 : width - x - PatchRadiusX - 2;
        int maxDisparity = Math.Min(MaxDisparity, available);
        if (x - PatchRadiusX < 0 || x + PatchRadiusX >= width ||
            maxDisparity <= MinDisparity || y - PatchRadiusY - MaxVerticalOffset < 0 ||
            y + PatchRadiusY + MaxVerticalOffset >= height)
            return result;

        int sampleCount = (PatchRadiusX * 2 + 1) * (PatchRadiusY * 2 + 1);
        int leftSum = 0;
        for (int py = -PatchRadiusY; py <= PatchRadiusY; py++)
            for (int px = -PatchRadiusX; px <= PatchRadiusX; px++)
                leftSum += left[(y + py) * width + x + px];
        int leftMean = leftSum / sampleCount;
        int texture = 0;
        for (int py = -PatchRadiusY; py <= PatchRadiusY; py++)
            for (int px = -PatchRadiusX; px <= PatchRadiusX; px++)
                texture += Math.Abs(left[(y + py) * width + x + px] - leftMean);
        result.texture = texture / (float)sampleCount;
        result.reason = "LOW_TEXTURE";
        if (result.texture < MinimumTexture) return result;

        var scratch = threadScratch ??= new Scratch();
        var costs = scratch.costs;
        var offsets = scratch.offsets;
        for (int d = 0; d <= maxDisparity; d++) costs[d] = int.MaxValue;

        for (int disparity = MinDisparity; disparity <= maxDisparity; disparity++)
        {
            int rightX = x + direction * disparity;
            for (int dy = -MaxVerticalOffset; dy <= MaxVerticalOffset; dy++)
            {
                int rightY = y + dy;
                int slot = dy + MaxVerticalOffset;
                int rightSum = 0;
                if (disparity == MinDisparity)
                {
                    for (int py = -PatchRadiusY; py <= PatchRadiusY; py++)
                        for (int px = -PatchRadiusX; px <= PatchRadiusX; px++)
                            rightSum += right[(rightY + py) * width + rightX + px];
                }
                else
                {
                    // The reverse check slides in the opposite direction.
                    rightSum = scratch.rightSums[slot];
                    int entering = rightX + direction * PatchRadiusX;
                    int leaving = rightX - direction * (PatchRadiusX + 1);
                    for (int py = -PatchRadiusY; py <= PatchRadiusY; py++)
                    {
                        int row = (rightY + py) * width;
                        rightSum += right[row + entering] - right[row + leaving];
                    }
                }
                scratch.rightSums[slot] = rightSum;
                int rightMean = rightSum / sampleCount;
                int cost = 0;
                for (int py = -PatchRadiusY; py <= PatchRadiusY; py++)
                {
                    int leftRow = (y + py) * width;
                    int rightRow = (rightY + py) * width;
                    for (int px = -PatchRadiusX; px <= PatchRadiusX; px++)
                    {
                        int a = left[leftRow + x + px] - leftMean;
                        int b = right[rightRow + rightX + px] - rightMean;
                        cost += Magnitude(a - b);
                    }
                }
                if (cost < costs[disparity])
                {
                    costs[disparity] = cost;
                    offsets[disparity] = dy;
                }
            }
        }

        int bestDisparity = -1;
        int bestCost = int.MaxValue;
        for (int d = MinDisparity; d <= maxDisparity; d++)
        {
            if (costs[d] >= bestCost) continue;
            bestCost = costs[d];
            bestDisparity = d;
        }
        result.disparity = bestDisparity;
        result.verticalOffset = bestDisparity >= 0 ? offsets[bestDisparity] : 0;
        result.reason = "DISPARITY_AT_SEARCH_LIMIT";
        if (bestDisparity <= MinDisparity || bestDisparity >= maxDisparity) return result;

        int secondCost = int.MaxValue;
        for (int d = MinDisparity; d <= maxDisparity; d++)
        {
            if (Math.Abs(d - bestDisparity) <= 2) continue;
            if (costs[d] < secondCost) secondCost = costs[d];
        }
        result.reason = "AMBIGUOUS_MATCH";
        if (secondCost == int.MaxValue || secondCost <= 0) return result;
        float confidence = (secondCost - bestCost) / (float)secondCost;
        result.confidence = confidence;
        if (confidence < MinimumConfidence) return result;

        float subpixel = 0f;
        int previous = costs[bestDisparity - 1];
        int next = costs[bestDisparity + 1];
        int denominator = previous - 2 * bestCost + next;
        if (previous != int.MaxValue && next != int.MaxValue && denominator != 0)
        {
            subpixel = 0.5f * (previous - next) / denominator;
            if (subpixel < -1f) subpixel = -1f;
            if (subpixel > 1f) subpixel = 1f;
        }

        result.valid = true;
        result.reason = "OK";
        result.disparity = bestDisparity + subpixel;
        result.integerDisparity = bestDisparity;
        result.confidence = confidence;
        result.verticalOffset = offsets[bestDisparity];
        return result;
    }

    static float Median(float[] values, int count)
    {
        var copy = threadScratch.sorted;
        for (int i = 0; i < count; i++)
        {
            int j = i;
            while (j > 0 && copy[j - 1] > values[i])
            {
                copy[j] = copy[j - 1];
                j--;
            }
            copy[j] = values[i];
        }
        int middle = count / 2;
        return count % 2 == 0 ? (copy[middle - 1] + copy[middle]) * 0.5f : copy[middle];
    }

    static bool Finite(float value) => !float.IsNaN(value) && !float.IsInfinity(value);
}

