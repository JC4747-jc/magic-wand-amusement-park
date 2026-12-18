using System;
using UnityEngine;

namespace Perception
{
    // Owned by the Unity thread. The JPEG worker never reads these gray buffers.
    public sealed class StereoRequestBuffer
    {
        public const int Capacity = 2;
        public struct Request
        {
            public long id, timestampNs;
            public float capturedAt, queuedAt, pairGapMs, baseline;
            public Pose head, camera;
            public Vector4 intrinsics;
            public byte[] left, right;
        }

        readonly Request[] requests = new Request[Capacity];
        long newestTimestamp;
        public int Count { get; private set; }
        public bool CanAdd(long timestampNs) => Count < Capacity && timestampNs > newestTimestamp;

        public void Add(Request request)
        {
            if (!CanAdd(request.timestampNs) || request.id <= 0)
                throw new InvalidOperationException("Invalid stereo request order or capacity");
            requests[Count++] = request;
            newestTimestamp = request.timestampNs;
        }

        public bool Retains(byte[] left)
        {
            for (int i = 0; i < Count; i++)
                if (ReferenceEquals(requests[i].left, left)) return true;
            return false;
        }

        public bool TryTake(long id, int width, int height, float now, float maxAge, out Request request)
        {
            request = default;
            for (int i = 0; i < Count; i++)
            {
                var r = requests[i];
                if (!StereoYoloLocator.IsMatchingReply(id, r.id, width, height, now - r.capturedAt, maxAge))
                    continue;
                request = r;
                // If an earlier reply was dropped, never rewind to that exposure.
                RemoveFirst(i + 1);
                return true;
            }
            return false;
        }

        public int Expire(float now, float maxAge)
        {
            int expired = 0;
            while (expired < Count && now - requests[expired].capturedAt > maxAge) expired++;
            if (expired > 0) RemoveFirst(expired);
            return expired;
        }

        public void Cancel(long id)
        {
            for (int i = 0; i < Count; i++)
            {
                if (requests[i].id != id) continue;
                if (i == 0) RemoveFirst(1);
                else requests[--Count] = default;
                return;
            }
        }

        void RemoveFirst(int n)
        {
            Count -= n;
            if (Count > 0) Array.Copy(requests, n, requests, 0, Count);
            Array.Clear(requests, Count, n);
        }

        public void Clear()
        {
            RemoveFirst(Count);
            newestTimestamp = 0;
        }
    }
}
