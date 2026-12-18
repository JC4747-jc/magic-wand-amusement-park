// Rate change, then a single 360 ms gap. Smooth 0.10 m/s target, no local tracking or depth noise.
using System;
using System.IO;
using System.Globalization;
using Perception;
using UnityEngine;

class Period
{
    static void Main(string[] args)
    {
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        using var writer=new StreamWriter(args[1]);
        writer.WriteLine("case,weight,fromHz,toHz,intervals,estimatedMs,timeoutMs,rejectedAfterGap");
        foreach(string line in File.ReadAllLines(args[0]))
        {
            var r=line.Split(',');
            if(r[0]!="base" && !r[0].StartsWith("period")) continue;
            foreach (float start in new[]{6.2f,28.9f})
            foreach (int n in new[]{1,3,6,12})
            {
                float to=start==6.2f?28.9f:6.2f;
                var f=new TrialFollow {AverageMeasurements=true, A0=.025f, A1=.26f,
                    B0=.002f,B1=.0005f,PeriodWeight=float.Parse(r[5])};
                f.Reset(Vector3.zero);
                float t=0;
                bool Submit(float dt)
                {
                    t+=dt;
                    return f.Observe(Vector3.right*.10f*t,t);
                }
                for(int i=0;i<160;i++) if(!Submit(1/start)) throw new Exception("warmup");
                for(int i=0;i<n;i++) if(!Submit(1/to)) throw new Exception("switch");
                float ms=1000*f.SamplePeriod;
                int rejected=0;
                if(!Submit(.36f)) {
                    rejected++;
                    while(!Submit(1/to)) if(++rejected>5) throw new Exception("no recovery");
                }
                writer.WriteLine($"{r[0]},{f.PeriodWeight},{start},{to},{n},{ms},{Mathf.Clamp(3*ms,300,600)},{rejected}");
            }
        }
    }
}
