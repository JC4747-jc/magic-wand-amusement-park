// Offline paired replay. Only the first verified position is seeded.
using System;
using System.IO;
using System.Globalization;
using Perception;
using UnityEngine;

static class CheckDepth
{
    static void Read(BinaryReader f, byte[] eye, bool full, int u, int v)
    {
        if (full)
        {
            if (f.Read(eye, 0, eye.Length) != eye.Length) throw new EndOfStreamException();
            return;
        }
        int skip = Math.Max(0, 152-u);
        for (int j=0; j<144; j++)
        {
            if (skip>0) f.BaseStream.Seek(skip, SeekOrigin.Current);
            if (f.Read(eye, (v-72+j)*640+u-152+skip, 208-skip) != 208-skip)
                throw new EndOfStreamException();
        }
    }

    static void Main(string[] args)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        var left = new byte[640*480];
        var right = new byte[left.Length];
        using var input = new BinaryReader(File.OpenRead(args[0]));
        using var log = new StreamWriter(args[2]);
        log.WriteLine("index,mode,valid,depth,applied,attempts,conflict,reason");
        var modes = new[]{"nine","visibility","guard","release","cross"};
        var filter = new TabletopVisualFollow[modes.Length];
        var hint = new StereoFollowDepth[modes.Length];
        var last = new float[modes.Length];
        int index=0;
        foreach (var row in File.ReadLines(args[1]))
        {
            var fields=row.Split(',');
            int I(int i)=>int.Parse(fields[i]);
            float F(int i)=>float.Parse(fields[i]);
            bool real=fields[0]=="real";
            int frame=I(1), u=I(2), v=I(3), sx=I(4), sy=I(5);
            float fx=F(7), baseline=F(8), width=F(11), height=F(12), t=(frame+1)/30f;
            Read(input,left,real,u,v);
            Read(input,right,real,u,v);
            for (int k=0; k<modes.Length; k++)
            {
                if (real || frame==0)
                {
                    hint[k] = new StereoFollowDepth { enabled=k>0, earlyExit=k==4, expectedZ=F(9),
                        verifiedHeight=height*F(9)/fx, fy=fx, expectedU=u, expectedV=v };
                    last[k]=0;
                    filter[k] = new TabletopVisualFollow { AverageMeasurements=true };
                    var seed = new Vector3(0,0,F(9));
                    filter[k].Reset(seed);
                    filter[k].Observe(seed,0);
                }
                hint[k].age=real?0:t-last[k];
                var sampling=hint[k].Sampling(height,sy,fx*baseline);
                if (k<2) sampling.requireConsensus=false;
                if (k<3) sampling.outerSpreadY=0;
                var z=StereoPatchMatcher.EstimateDepth(left,right,640,480,u,v,fx,baseline,sx,sy,null,sampling);
                bool conflict=k>=2 && z.valid && hint[k].Conflicts(z.depthMeters,u,v,width,height);
                bool valid=z.valid && !conflict;
                bool applied=!real && valid && filter[k].Observe(new Vector3((frame+1)*.002f,0,z.depthMeters),t,t+.08137f);
                if (applied)
                {
                    hint[k].expectedZ=z.depthMeters;
                    hint[k].verifiedHeight=height*z.depthMeters/fx;
                    hint[k].expectedU=u;
                    hint[k].expectedV=v;
                    last[k]=t;
                }
                log.WriteLine(string.Join(",",index,modes[k],valid?1:0,z.depthMeters.ToString("R"),
                    applied?1:0,z.attemptedSamples,conflict?1:0,z.reason));
            }
            index++;
        }
        if (input.BaseStream.Position!=input.BaseStream.Length) throw new Exception("Unconsumed bytes");
        Console.WriteLine($"Checked {index} stereo pairs");
    }
}
