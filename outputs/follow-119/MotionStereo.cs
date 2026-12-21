// Fixed calibrated cameras. Only the painted image shifts are synthetic.
// A distractor replaces the true patch at the same depth on the return.
using System;
using System.Globalization;
using System.IO;
using Perception;
using UnityEngine;

class MotionStereo
{
    const int W = 640, H = 480, D = 32;
    const float F = 420f, B = .046f;
    static readonly byte[] left = new byte[W*H], right = new byte[W*H];
    static byte[] patches;
    static StreamWriter log;

    static void Paint(byte[] eye, int x, int y, int patch)
    {
        for (int i=0; i<80; ++i)
            Buffer.BlockCopy(patches, (80*patch+i)*32, eye, (y-40+i)*W+x-16, 32);
    }

    static Vector3 Project(int x, int y, float z) => new Vector3((x-320)*z/F, (y-240)*z/F, z);

    static void Trial(bool fast, int patch, int hz, int direction, int shift)
    {
        var tracker = new ShortVisualTrack();
        var cache = new StereoMeasurementCache();
        var follow = new TabletopVisualFollow { AverageMeasurements = true };
        var axis = new[] { Vector2.right, Vector2.up, Vector2.left, Vector2.down }[direction];
        var cross = new Vector2(-axis.y,axis.x);
        var guide = fast ? (axis*703 + cross*758) : axis*380;
        var path = fast ? new[] {0,20,40,57} : new[] {0,13,19,18,14,10,8,4,0};
        int entry = fast ? 2 : 5;
        var origin = Vector3.zero;
        for (int i=0; i<path.Length; ++i)
        {
            float t = (float)i/hz;
            bool hidden = !fast && i==4;
            Vector2 truth = new Vector2(320,240) + axis * path[i];
            if (fast) truth += cross * new[] {0,18,38,50}[i];
            Vector2 pos = i>=entry ? truth + axis * shift : truth;
            Array.Clear(left,0,left.Length);
            Array.Clear(right,0,right.Length);
            if (!hidden)
            {
                Paint(left,(int)pos.x,(int)pos.y,patch);
                Paint(right,(int)pos.x-D,(int)pos.y,patch);
            }
            Rect box = new Rect(304,200,32,80);
            bool matched = true, used = false, recovery = false;
            if (i>0)
            {
#if ADAPTIVE
                matched = tracker.TryFind(left,t,0,guide,out box,true,true);
                recovery = tracker.RecoveryCandidate;
#else
                matched = tracker.TryFind(left,t,0,guide,out box,true);
#endif
            }
            var hint = new StereoFollowDepth { enabled=true, earlyExit=true,
                expectedZ=origin.z, expectedU=320, expectedV=240, age=t, fy=F, verifiedHeight=80*origin.z/F };
            if (matched && cache.TryMeasureBox(i+1,box,left,right,F,B,false,out var m,allowNarrow:true,follow:hint)
                && m.depth.valid && !m.depthConflict)
            {
                Vector3 raw = Project(m.u,m.v,m.depth.depthMeters);
                if (i==0)
                {
                    origin = raw;
                    follow.Reset(raw);
                    if (!follow.Observe(raw,t,t+.08f)) throw new Exception("Invalid seed");
                    tracker.Capture(left,box,t);
                }
                else if (Vector3.Distance(raw,origin)<=Mathf.Min(.12f,.015f+1.2f*t))
                {
                    bool supported = true;
#if ADAPTIVE
                    if (recovery) supported = tracker.CheckRecovery(raw,Mathf.Abs(m.depth.depthMeters-origin.z),
                        m.depth.acceptedSamples,m.depth.confidence);
#endif
                    used = supported && follow.ContinueLocally(raw,t,t+.08f);
                    if (used) tracker.ConfirmLocalUpdate();
                }
            }
            else if (i==0) return;
            if (i>=entry)
                log.WriteLine(string.Join(",",fast?"fast":"turn",patch,hz,direction,shift,i-entry,
                    matched?1:0,recovery?1:0,used?1:0));
        }
    }

    static void Main(string[] args)
    {
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        patches=File.ReadAllBytes(args[0]);
        using (log=new StreamWriter(args[1]))
        {
            log.WriteLine("motion,patch,hz,axis,shift,step,match,recovery,applied");
            foreach (bool fast in new[]{false,true})
            foreach (int hz in fast ? new[]{30} : new[]{30,42})
            foreach (int shift in new[]{0,-18,18})
            for (int direction=0; direction<4; ++direction)
            for (int p=0; p<12; ++p)
                Trial(fast,p,hz,direction,shift);
        }
    }
}
