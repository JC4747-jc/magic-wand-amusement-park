using System;
using System.Collections.Concurrent;
using System.IO;
using System.Threading.Tasks;
using UnityEngine;

namespace Perception
{
    // One producer on the Unity thread. Only immutable snapshots go to the disk worker.
    public sealed class FollowClip
    {
        public const int EyeBytes = 640 * 480, MaxPairs = 300;
        public const float Seconds = 5;
        public const string Folder = "follow-captures";
        [Serializable] public class Entry
        {
            public string kind;
            public long id, stamp;
            public float at;
        }
        [Serializable] public sealed class Pair : Entry
        {
            public int index;
            public float capturedAt, queuedAt, pairGapMs, baseline;
            public long rightStamp;
            public bool jpegFlipped;
            public Pose head, camera;
            public Vector4 intrinsics;
        }
        [Serializable] public struct Box
        {
            public string label;
            public float confidence, x1, y1, x2, y2;
        }
        [Serializable] public sealed class Reply : Entry { public Box[] boxes; }
        [Serializable] public sealed class Write : Entry { public bool success; public float encodeMs, writeMs; }
        [Serializable] public sealed class Search : Entry
        {
            public int attempt;
            public float seedAt;
            public bool matched, distant, guardJumps, adaptiveMotion, recovery;
            public Vector2 velocity;
            public Rect box;
        }
        [Serializable] public sealed class Depth : Entry
        {
            public string source;
            public int attempt;
            public StereoMeasurementCache.Measurement measurement;
        }
        [Serializable] public sealed class Observation : Entry
        {
            public TabletopVisualFollow.History before;
            public bool local, applied;
            public Vector3 raw, filtered;
            public float capturedAt;
        }
        [Serializable] public sealed class Display : Entry
        {
            public bool preview;
            public Vector3 before, target, anchor;
            public float dt, tau;
        }
        [Serializable] public sealed class Summary
        {
            public int format = 1, pairs, droppedPairs, droppedEvents;
            public float start, end;
            public string version, reason;
        }

        readonly ConcurrentQueue<byte[]> pool = new ConcurrentQueue<byte[]>();
        readonly BlockingCollection<(Entry entry, byte[] pixels)> queue =
            new BlockingCollection<(Entry, byte[])>(256);
        readonly Summary summary;
        public string DirectoryPath { get; }
        public Task Writer { get; }
        public bool Recording { get; private set; } = true;
        public int Count => summary.pairs;
        public int Dropped => summary.droppedPairs;
        public bool Due(float now) => now - summary.start >= Seconds || Count >= MaxPairs;
        public FollowClip(string root, float now)
        {
            DirectoryPath = Path.Combine(root, Folder,
                DateTime.UtcNow.ToString("yyyyMMdd-HHmmss-fff") + "-" + Guid.NewGuid().ToString("N").Substring(0, 8));
            summary = new Summary { start = now, version = Application.version };
            for (int i = 0; i < 6; i++) pool.Enqueue(new byte[EyeBytes * 2]);
            Writer = Task.Run(WriteFiles);
        }

        // No waiting for a free slot. Indices count pairs actually queued, never attempts.
        public void Capture(StereoRequestBuffer.Request request, long rightStamp, bool flipped, float now)
        {
            if (!Recording || Due(now)) return;
            if (request.left?.Length != EyeBytes || request.right?.Length != EyeBytes ||
                !pool.TryDequeue(out var pixels))
            {
                summary.droppedPairs++;
                return;
            }
            Buffer.BlockCopy(request.left, 0, pixels, 0, EyeBytes);
            Buffer.BlockCopy(request.right, 0, pixels, EyeBytes, EyeBytes);
            var pair = new Pair { kind = "pair", at = now, index = Count, id = request.id,
                stamp = request.timestampNs, rightStamp = rightStamp, capturedAt = request.capturedAt,
                queuedAt = request.queuedAt, pairGapMs = request.pairGapMs, jpegFlipped = flipped,
                head = request.head, camera = request.camera, intrinsics = request.intrinsics,
                baseline = request.baseline };
            if (queue.TryAdd((pair, pixels))) summary.pairs++;
            else { pool.Enqueue(pixels); summary.droppedPairs++; }
        }

        public void Record(Entry entry)
        {
            if (Recording && !queue.TryAdd((entry, null))) summary.droppedEvents++;
        }

        internal void Boxes(DetectionFrame frame, long stamp)
        {
            var boxes = new Box[frame.Count];
            for (int i = 0; i < frame.Count; i++)
            {
                var b = frame.detections[i];
                boxes[i] = new Box { label = b.className, confidence = b.confidence,
                    x1 = b.x1, y1 = b.y1, x2 = b.x2, y2 = b.y2 };
            }
            Record(new Reply { kind = "reply", id = frame.frameId, stamp = stamp,
                at = Time.realtimeSinceStartup, boxes = boxes });
        }

        public void Measured(string source, long id, long stamp, StereoMeasurementCache.Measurement m, float at, int attempt = 0)
        {
            // The cache reuses the sampling array as soon as another frame arrives.
            if (m.samples != null) m.samples = (StereoPatchMatcher.Sample[])m.samples.Clone();
            Record(new Depth { kind = "depth", id = id, stamp = stamp, source = source,
                at = at, attempt = attempt, measurement = m });
        }

        public void Stop(float now, string reason)
        {
            if (!Recording) return;
            Recording = false;
            summary.reason = reason;
            summary.end = now;
            queue.CompleteAdding();
        }

        void WriteFiles()
        {
            Directory.CreateDirectory(DirectoryPath);
            using (var raw = new FileStream(Path.Combine(DirectoryPath, "pairs.gray"),
                FileMode.CreateNew, FileAccess.Write, FileShare.None, 65536))
            using (var trace = new StreamWriter(Path.Combine(DirectoryPath, "trace.jsonl")))
            {
                foreach (var item in queue.GetConsumingEnumerable())
                {
                    if (item.pixels != null)
                    {
                        raw.Write(item.pixels, 0, item.pixels.Length);
                        pool.Enqueue(item.pixels);
                    }
                    trace.WriteLine(JsonUtility.ToJson(item.entry));
                }
            }
            // A missing completion marker means a failed/interrupted take. Never replay it silently.
            string marker = Path.Combine(DirectoryPath, "done.json");
            File.WriteAllText(marker + ".tmp", JsonUtility.ToJson(summary));
            File.Move(marker + ".tmp", marker);
        }
    }
}
