// Offline only. Compiled beside the unchanged production class and its parameterized twin.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;
using Perception;
using Random = System.Random;

class Replay
{
    const double Duration = 16;
    static readonly double[] start = {3, 7, 8.5, 11, 12.5};
    static readonly double[] end   = {6, 8.5, 10, 12.5, 14};
    static readonly float[] speed = {.06f, .36f, -.36f, .18f, -.18f};
    static readonly int[] speedIndex = {0, 2, 2, 1, 1};
    static readonly Vector3[] directions = {
        new Vector3(1, .35f, .20f).normalized, new Vector3(1, -.15f, .35f).normalized,
        new Vector3(.25f, .3f, .8f).normalized
    };
    static Vector3 Velocity(int i) => directions[speedIndex[i]] * speed[i];
    static Vector3 Truth(double t)
    {
        var p = new Vector3(-.23f, 1, .45f);
        for (int i=0; i<start.Length; i++)
            p += Velocity(i) * (float)Math.Max(0, Math.Min(t, end[i]) - start[i]);
        return p;
    }
    static double Gauss(Random rng) => Math.Sqrt(-2*Math.Log(1-rng.NextDouble())) *
        Math.Cos(2*Math.PI*rng.NextDouble());
    static Vector3 Noise(Random rng, float sigma) =>
        new Vector3((float)Gauss(rng), (float)Gauss(rng), 2*(float)Gauss(rng)) * (.001f*sigma);
    struct Sample
    {
        public float capture, arrival;
        public Vector3 point;
        public bool local, preview;
    }
    struct Frame
    {
        public float now, dt;
        public int events, motion, still;
        public Vector3 truth;
        public bool stop, reversal;
    }
    class Trace
    {
        public List<Sample> samples = new List<Sample>();
        public List<Frame> frames = new List<Frame>();
        public string profile;
        public int seed;
        public float sigma;
    }
    // The sampled inputs and display clock are constructed once and shared by all cases.
    static Trace Generate(string name, int seed, float sigma, double hz, double fps, double age,
        double localFraction, double previewPerYolo, double[] transmitTimes)
    {
        var tr = new Trace {profile=name, seed=seed, sigma=sigma};
        var clock = new Random(seed);
        var noise = new Random(70000+seed);
        var renderClock = new Random(50000+seed);
        double cap = clock.NextDouble()/hz;
        double lastArrival = -1;
        int idx=0, offset=clock.Next(0,transmitTimes.Length/3);
        while (cap < Duration)
        {
            double at=cap;
            cap += (0.8 + clock.NextDouble()*.4) / hz;
            // Select from recorded PICF send intervals as a timing proxy, never as 3D ground truth.
            if (name=="irregular")
            {
                double first = transmitTimes[offset];
                while (offset+idx+1 < transmitTimes.Length && transmitTimes[offset+idx] - first < at) idx++;
                at = transmitTimes[offset+idx] - first;
                if (at < 0 || at >= Duration) break;
                idx++;
            }
            if (name=="gaps" && ((at>4.1 && at<4.35) || (at>7.6 && at<8.06) ||
                (at>11.6 && at<11.78))) continue;
            bool local = lastArrival > 0 && clock.NextDouble()<localFraction;
            double arrival = Math.Max(lastArrival+.001, at + age + .018*(clock.NextDouble()-.5) - .5/fps);
            var point = Truth(at)+Noise(noise,sigma);
            tr.samples.Add(new Sample {capture=(float)at,arrival=(float)arrival,point=point,local=local});
            lastArrival=arrival;
            // Prevalidated display inputs model the 50 ms temporary preview; no detection is inferred.
            if (!local && clock.NextDouble()<previewPerYolo)
            {
                double pc = at+.067;
                var preview = Truth(pc)+Noise(noise,sigma);
                if (Vector3.Distance(point,preview)<=.045f)
                    tr.samples.Add(new Sample {capture=(float)pc,arrival=(float)(pc+.033),point=preview,preview=true});
            }
        }
        tr.samples.Sort((a,b)=>a.arrival.CompareTo(b.arrival));
        double now=0;
        int count=0;
        while(now<Duration)
        {
            double dt = (0.92+.16*renderClock.NextDouble())/fps;
            if(name=="irregular" && renderClock.NextDouble()<.03) dt*=1.9;
            now+=dt;
            while (count<tr.samples.Count && tr.samples[count].arrival<=now) count++;
            int motion=-1;
            for(int i=0;i<start.Length;i++)
                if(now>=start[i]+.4 && now<end[i]-.02) motion=i;
            tr.frames.Add(new Frame {
                now=(float)now,dt=(float)dt,events=count,truth=Truth(now),motion=motion,
                still=now>.7 && now<2.95 ? 1 : now>14.75 && now<Duration ? 2 : 0,
                stop=(now>=6.18 && now<6.23)||(now>=10.18 && now<10.23)||(now>=14.18 && now<14.23),
                reversal=(now>=8.5 && now<8.75)||(now>=12.5 && now<12.75)
            });
        }
        return tr;
    }
    struct Moments
    {
        int n;
        Vector3 mean;
        double sum;
        public void Add(Vector3 point)
        {
            var d=point-mean;
            mean+=d/++n;
            sum+=Vector3.Dot(d,point-mean);
        }
        public double Variance => Math.Max(0,sum/n);
    }
    static double P95(List<float> x) { x.Sort(); return x[(int)Math.Ceiling(.95*x.Count)-1]; }
    static int comparedFrames;
    static void Run(Trace tr, string[] line, StreamWriter csv)
    {
        var f = new TrialFollow {AverageMeasurements=true, A0=float.Parse(line[1])/1000f,
            A1=float.Parse(line[2])/1000f, B0=float.Parse(line[3])/1000f, B1=float.Parse(line[4])/1000f};
        var baseline = line[0]=="base" ? new TabletopVisualFollow {AverageMeasurements=true} : null;
        Vector3 display=Truth(0), refDisplay=display;
        f.Reset(display);
        baseline?.Reset(display);
        int next=0,accepted=0,submitted=0,previewFrames=0;
        var still = new Moments[3];
        double[] lag=new double[3], duration=new double[3];
        double error=0, velocityResidual=0, motionTime=0, age=0;
        double stopErr=0,reversalErr=0;
        int stops=0,turns=0;
        var steps=new List<float>();
        float until=-1, previewCap=-1, lastVerified=-1;
        Vector3 preview=default;
        bool isYolo=false;
        foreach(var frame in tr.frames)
        {
            while(next<frame.events)
            {
                var p=tr.samples[next++];
                if(p.preview)
                {
                    if(isYolo && Math.Abs(p.capture-lastVerified-.067f)<.0001f)
                    { preview=p.point; until=frame.now+.05f; previewCap=p.capture; }
                    continue;
                }
                submitted++;
                bool ok = p.local ? f.ContinueLocally(p.point,p.capture,frame.now) :
                    f.Observe(p.point,p.capture,frame.now);
                if (baseline!=null)
                {
                    bool check = p.local ? baseline.ContinueLocally(p.point,p.capture,frame.now) :
                        baseline.Observe(p.point,p.capture,frame.now);
                    if (check!=ok || !f.Position.Equals(baseline.Position) ||
                        f.RenderTimeConstant!=baseline.RenderTimeConstant || f.SamplePeriod!=baseline.SamplePeriod)
                        throw new Exception("Original and trial filters disagree");
                }
                if (p.capture>=previewCap || p.local) until=-1;
                isYolo=ok && !p.local;
                if(isYolo) lastVerified=p.capture;
                if(ok) {accepted++;age+=frame.now-p.capture;}
            }
            bool showing = isYolo && frame.now<until;
            if(showing) previewFrames++;
            var old=display;
            display=TrialFollow.RenderStep(old,showing?preview:f.Position,frame.dt,f.RenderTimeConstant);
            if (baseline!=null)
            {
                refDisplay=TabletopVisualFollow.RenderStep(refDisplay,showing?preview:baseline.Position,
                    frame.dt,baseline.RenderTimeConstant);
                if(!display.Equals(refDisplay)) throw new Exception("Display mismatch");
                comparedFrames++;
            }
            var gap=frame.truth-display;
            if(frame.still>0) still[frame.still].Add(display);
            if(frame.stop) {stopErr+=gap.magnitude; stops++;}
            if(frame.reversal) {reversalErr+=gap.magnitude;turns++;}
            if(frame.motion<0) continue;
            int index=speedIndex[frame.motion];
            var velocity=Velocity(frame.motion);
            lag[index]+=frame.dt*Vector3.Dot(gap,velocity)/velocity.sqrMagnitude;
            duration[index]+=frame.dt;
            error+=frame.dt*gap.magnitude;
            velocityResidual+=frame.dt*((display-old)/frame.dt-velocity).sqrMagnitude;
            motionTime+=frame.dt;
            steps.Add((display-old).magnitude);
        }
        for (int i=0;i<3;i++) lag[i]=1000*lag[i]/duration[i];
        csv.WriteLine(string.Join(",",new object[]{line[0],tr.profile,tr.sigma,tr.seed,
            (lag[0]+lag[1]+lag[2])/3,lag[0],lag[1],lag[2],1000*error/motionTime,
            1000*Math.Sqrt((still[1].Variance+still[2].Variance)*.5),1000*Math.Sqrt(velocityResidual/motionTime),
            1000*P95(steps),1000*stopErr/stops,1000*reversalErr/turns,accepted,submitted,
            1000*age/accepted,previewFrames,tr.frames.Count}));
    }
    static void Main(string[] args)
    {
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        var variants=Array.ConvertAll(File.ReadAllLines(args[0]),s=>s.Split(','));
        var transmit=Array.ConvertAll(File.ReadAllLines(args[1]),double.Parse);
        using(var csv=new StreamWriter(args[2]))
        {
            csv.WriteLine("case,profile,sigma_mm,seed,lag_ms,slow_ms,mid_ms,fast_ms,error_mm,jitter_mm,ripple_mm_s,step95_mm,stop_mm,turn_mm,accepted,inputs,age_ms,preview_frames,frames");
            void Test(string name, int seed, int repeats, double hz, double fps, double age, double preview)
            {
                for (int i=0;i<repeats;i++)
                foreach (var sigma in new[]{.6f,1.5f,3f})
                {
                    var tr=Generate(name,seed+i,sigma,hz,fps,age,92.0/420.0,preview,transmit);
                    foreach(var variant in variants) Run(tr,variant,csv);
                }
            }
            Test("primary",100,24,11.98,89,.08137,272.0/328.0);
            Test("holdout",200,24,11.98,89,.08137,272.0/328.0);
            Test("noPreview",300,10,11.98,89,.08137,0);
            Test("sparse",400,10,6.2,89.4,.0793,11.0/14.0);
            Test("dense",500,10,28.9,88.8,.0811,99.0/114.0);
            Test("irregular",600,10,18.2,89,.0829,49.0/90.0);
            Test("gaps",700,10,11.98,89,.08137,272.0/328.0);
            Test("fps72",800,10,11.98,72,.08137,272.0/328.0);
            // Additional independent seeds after the two one-factor sweeps.
            Test("verify",900,48,11.98,89,.08137,272.0/328.0);
            Test("verifyNoPreview",1000,48,11.98,89,.08137,0);
        }
        Console.WriteLine("PASS original filter and baseline agree on "+comparedFrames+" display frames");
    }
}
