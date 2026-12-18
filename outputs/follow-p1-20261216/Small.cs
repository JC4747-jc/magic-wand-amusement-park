// Deterministic, noise-free input to isolate the filter deadband from the detector.
using System;
using System.IO;
using System.Globalization;
using Perception;
using UnityEngine;

class Small
{
    static TrialFollow Create(string[] fields)
    {
        var f = new TrialFollow { AverageMeasurements=true,
            A0=float.Parse(fields[1])/1000f,A1=float.Parse(fields[2])/1000f,PeriodWeight=float.Parse(fields[5]),
            B0=float.Parse(fields[3])/1000f,B1=float.Parse(fields[4])/1000f };
        f.Reset(Vector3.zero);
        return f;
    }
    static void Main(string[] args)
    {
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        using var writer=new StreamWriter(args[1]);
        writer.WriteLine("case,hz,stepMin_mm,step2Final_mm,step3Final_mm,step5Final_mm,rampFirst_s,rampUpdates,rampMeanGap_mm,rampRestGap_mm");
        foreach (string line in File.ReadAllLines(args[0]))
        foreach (float hz in new[]{6.2f,11.98f,28.9f})
        {
            var fields=line.Split(',');
            float Step(float mm)
            {
                var f=Create(fields);
                for (int i=0;i<=2*hz;i++)
                    if(!f.Observe(i==0 ? Vector3.zero : Vector3.right*(mm/1000),i/hz))
                        throw new Exception("Unexpected step rejection");
                return f.Position.x*1000;
            }
            int min=1;
            while (min<200 && Step(min*.05f)==0) min++;
            var ramp=Create(fields);
            int changes=0,count=0;
            float first=-1,err=0;
            for(int i=0;i<=4*hz;i++)
            {
                float t=i/hz, x=Math.Min(3,t)*.01f;
                float before=ramp.Position.x;
                if(!ramp.Observe(Vector3.right*x,t)) throw new Exception("Unexpected ramp rejection");
                if(t>3) continue;
                if(before!=ramp.Position.x) {changes++; if(first<0) first=t;}
                err+=Math.Abs(x-ramp.Position.x); count++;
            }
            writer.WriteLine(string.Join(",",new object[]{fields[0],hz,min*.05f,Step(2),Step(3),
                Step(5),first,changes,1000*err/count,30-1000*ramp.Position.x}));
        }
    }
}
