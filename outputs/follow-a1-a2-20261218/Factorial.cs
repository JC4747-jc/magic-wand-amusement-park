// Offline companion to the archived P0 motion generator. Each invocation of Run
// owns its filter and anchor; no state is restored from the baseline mid-trace.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using Perception;
using UnityEngine;

partial class Replay
{
    static void Run(Trace tr, string group, StreamWriter csv, StreamWriter example)
    {
        bool smooth = group == "A" || group == "B";
        var f = new TabletopVisualFollow { AverageMeasurements = true };
        Vector3 display = Truth(0), preview = default;
        f.Reset(display);
        int next = 0, accepted = 0, submitted = 0, previewFrames = 0, stops = 0, turns = 0;
        var still = new Moments[3];
        double[] lag = new double[3], duration = new double[3];
        double error = 0, residual = 0, motionTime = 0, age = 0, backward = 0;
        double stopErr = 0, reversalErr = 0;
        float until = -1, previewCap = -1, lastVerified = -1, overshoot = 0;
        bool isYolo = false, local = false;
        var steps = new List<float>();
        foreach (var frame in tr.frames)
        {
            while (next < frame.events)
            {
                var p = tr.samples[next++];
                if (p.preview)
                {
                    if (tr.profile == "noPreview") continue;
                    if (isYolo && Math.Abs(p.capture - lastVerified - .067f) < .0001f)
                    {
                        preview = p.point;
                        until = frame.now + .05f;
                        previewCap = p.capture;
                    }
                    continue;
                }
                submitted++;
                bool ok = p.local ? f.ContinueLocally(p.point, p.capture, frame.now)
                                  : f.Observe(p.point, p.capture, frame.now);
                if (p.capture >= previewCap) until = -1;
                local = ok && p.local;
                isYolo = ok && !p.local;
                if (isYolo) lastVerified = p.capture;
                if (ok) { accepted++; age += frame.now - p.capture; }
            }

            // Same prevalidated preview and handoff model as 1.10.15's final replay.
            bool showing = frame.now < until;
            if (showing) previewFrames++;
            var old = display;
            var offset = isYolo && !showing ? Vector3.ClampMagnitude(f.Prediction(frame.now, .020f), .002f)
                * (1f - Mathf.InverseLerp(.10f, .125f, f.SamplePeriod)) : Vector3.zero;
            Vector3 target = showing ? Vector3.Lerp(f.Position, preview, local ? .8f : 1f) : f.Position + offset;
            float tau = until > 0 && !showing && frame.now < until + .04f ? .065f : f.RenderTimeConstant;
            display = smooth ? TabletopVisualFollow.RenderStep(old, target, frame.dt, tau) : target;
            if (example != null)
            {
                var axis = Velocity(1).normalized;
                var origin = Truth(8.5);
                float Along(Vector3 x) => 1000 * Vector3.Dot(x - origin, axis);
                example.WriteLine(string.Join(",", group, frame.now, Along(frame.truth), Along(f.Position),
                    Along(target), Along(display), showing ? 1 : 0));
            }
            for (int j = 0; j < end.Length; j += 2)
                if (frame.now >= end[j] && frame.now <= end[j] + .3)
                    overshoot = Math.Max(overshoot, Vector3.Dot(display - frame.truth, Velocity(j).normalized));
            var gap = frame.truth - display;
            if (frame.still > 0) still[frame.still].Add(display);
            if (frame.stop) { stopErr += gap.magnitude; stops++; }
            if (frame.reversal) { reversalErr += gap.magnitude; turns++; }
            if (frame.motion < 0) continue;
            int index = speedIndex[frame.motion];
            var velocity = Velocity(frame.motion);
            backward += Math.Max(0, -Vector3.Dot(display - old, velocity.normalized));
            lag[index] += frame.dt * Vector3.Dot(gap, velocity) / velocity.sqrMagnitude;
            duration[index] += frame.dt;
            error += frame.dt * gap.magnitude;
            residual += frame.dt * ((display - old) / frame.dt - velocity).sqrMagnitude;
            motionTime += frame.dt;
            steps.Add((display - old).magnitude);
        }
        for (int i = 0; i < 3; i++) lag[i] = 1000 * lag[i] / duration[i];
        csv.WriteLine(string.Join(",", new object[] {group, tr.profile, tr.sigma, tr.seed,
            (lag[0]+lag[1]+lag[2])/3, lag[0], lag[1], lag[2], 1000*error/motionTime,
            1000*Math.Sqrt((still[1].Variance+still[2].Variance)*.5), 1000*Math.Sqrt(residual/motionTime),
            1000*P95(steps), 1000*stopErr/stops, 1000*reversalErr/turns, accepted, submitted,
            1000*age/accepted, previewFrames, tr.frames.Count, 1000*overshoot, backward*1000/motionTime}));
    }

    static void Main(string[] args)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        var transmit = Array.ConvertAll(File.ReadAllLines(args[0]), s => int.Parse(s) * .001);
        using (var csv = new StreamWriter(args[1]))
        using (var example = new StreamWriter(args[2]))
        {
            csv.WriteLine("group,profile,sigma_mm,seed,lag_ms,slow_ms,mid_ms,fast_ms,error_mm,jitter_mm,ripple_mm_s,step95_mm,stop_mm,turn_mm,accepted,inputs,age_ms,preview_frames,frames,overshoot_mm,back_mm_s");
            example.WriteLine("group,time_s,truth_mm,position_mm,target_mm,display_mm,preview");
            const double preview = 272.0/328.0;
            void Test(string name, int seed, double hz, double fps, double rate, double age = .08137)
            {
                for (int i = 0; i < 64; i++)
                foreach (float sigma in new[] { .6f, 1.5f, 3f })
                {
                    var tr = Generate(name, seed+i, sigma, hz, fps, age, 92.0/420.0, rate, transmit);
                    foreach (char group in args[3])
                        Run(tr, group.ToString(), csv, name=="fresh12" && i==0 && sigma==1.5f ? example : null);
                }
            }
            Test("fresh12",660000,11.98,89,preview);
            Test("fresh20",670000,20,89,preview);
            Test("fresh29",680000,28.9,89,99.0/114.0);
            Test("sparse",710000,6.2,89.4,11.0/14.0,.0793);
            Test("gaps",720000,11.98,89,preview);
            Test("fps72",730000,11.98,72,preview);
            Test("noPreview",660000,11.98,89,preview);
            for (int j = 0; j < speed.Length; j++) speed[j] = Math.Sign(speed[j])*.01f;
            Test("slow12",740000,11.98,89,preview);
            Test("slow20",750000,20,89,preview);
        }
    }
}
