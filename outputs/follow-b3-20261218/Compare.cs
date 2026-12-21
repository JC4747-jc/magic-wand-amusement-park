// Compiled separately from Unity Assets. The temporary partial class uses
// the current production MatchPoint, Median and Scratch implementations.
using System;
using System.IO;
using System.Diagnostics;
using System.Globalization;
using Perception;
using UnityEngine;

public static partial class StereoPatchMatcher
{
    // center, vertical, horizontal, then corners. Extra outer rows only for rescue.
    static readonly int[] dx={0,0,0,-1,1,-1,1,-1,1,-1,0,1,-1,0,1};
    static readonly int[] dy={0,-1,1,0,0,-1,-1,1,1,-1,-1,-1,1,1,1};
    static readonly Match[] points=new Match[15];
    static readonly byte[] L=new byte[640*480], R=new byte[640*480];
    static int u,v,sx,sy,outer;
    static float fx,baseline;
    static readonly string[] modes={"nine","five","three","one","adaptive","rescue","combo"};

    static Estimate Variant(int mode)
    {
        if(mode==0) return EstimateDepth(L,R,640,480,u,v,fx,baseline,sx,sy);
        var s=threadScratch ??= new Scratch();
        int n=mode==3?1:mode==2?3:mode==5?9:5;
        int matched=0,first=0;
        while(true)
        {
            for(int i=first;i<n;i++)
                points[i]=MatchPoint(L,R,640,480,u+dx[i]*sx,v+dy[i]*(i<9?sy:outer),s);
            if((mode==4 || mode==6) && n==5)
            {
                bool early=true;
                float lo=999,hi=-1;
                for(int i=0;i<5;i++)
                {
                    var p=points[i];
                    lo=Math.Min(lo,p.disparity);
                    hi=Math.Max(hi,p.disparity);
                    if(!p.valid || p.confidence<.08f) early=false;
                }
                if(!early || hi-lo>1) {first=5;n=9;continue;}
            }
            bool extra=n==15;
            matched=0;
            for(int i=extra?9:0;i<n;i++)
            {
                var p=points[i];
                if(!p.valid) continue;
                s.disparity[matched]=p.disparity;
                s.confidence[matched++]=p.confidence;
            }
            int minimum=mode==3?1:3;
            Estimate result=new Estimate{attemptedSamples=n,matchedSamples=matched};
            if(matched>=minimum)
            {
                float med=Median(s.disparity,matched,s.sorted);
                float tol=extra?1.5f:Math.Max(2f,med*.25f);
                int a=0;
                for(int i=0;i<matched;i++)
                {
                    if(Math.Abs(s.disparity[i]-med)>tol) continue;
                    s.disparity[a]=s.disparity[i];
                    s.confidence[a++]=s.confidence[i];
                }
                result.acceptedSamples=a;
                if(a>=minimum)
                {
                    float disparity=Median(s.disparity,a,s.sorted);
                    float z=fx*baseline/disparity;
                    result.confidence=Median(s.confidence,a,s.sorted);
                    result.valid=z>=.2f && z<=10f && (!extra || result.confidence>=.10f);
                    result.depthMeters=z;
                }
            }
            if((mode==5 || mode==6) && n==9 && !result.valid) {first=9;n=15;continue;}
            return result;
        }
    }

    static void Read(BinaryReader f,byte[] eye)
    {
        int skip=Math.Max(0,152-u);
        for(int j=0;j<144;j++)
        {
            if(skip>0) f.BaseStream.Seek(skip,SeekOrigin.Current);
            if(f.Read(eye,(v-72+j)*640+u-152+skip,208-skip)!=208-skip) throw new EndOfStreamException();
        }
    }

    public static void Main(string[] args)
    {
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        using var input=new BinaryReader(File.OpenRead(args[0]));
        using var log=new StreamWriter(args[2]);
        log.WriteLine("index,mode,valid,depth,accepted,confidence,attempts,us,applied,filtered_z");
        int size=args.Length>3?7:6;
        using var diagnostics=new StreamWriter(args[2]+".samples");
        diagnostics.WriteLine("index,x,y,valid,inlier,disparity,confidence,texture,reason");
        var filters=new TabletopVisualFollow[size];
        var output=new Estimate[size];
        var times=new double[size,21];
        int index=0;
        foreach(var row in File.ReadLines(args[1]))
        {
            var fields=row.Split(',');
            int I(int i)=>int.Parse(fields[i]);
            float F(int i)=>float.Parse(fields[i]);
            bool real=fields[0]=="real";
            int frame=I(1);
            u=I(2);v=I(3);sx=I(4);sy=I(5);outer=I(6);
            fx=F(7);baseline=F(8);
            // Real samples retain full sensor coordinates, including boundary checks.
            if(real)
            {
                if(input.Read(L,0,L.Length)!=L.Length || input.Read(R,0,R.Length)!=R.Length) throw new EndOfStreamException();
            }
            else
            {
                Read(input,L);Read(input,R);
                if(frame==0)
                    for(int k=0;k<size;k++)
                    {
                        filters[k]=new TabletopVisualFollow{AverageMeasurements=true};
                        filters[k].Reset(new Vector3(0,0,F(9)));
                        filters[k].Observe(new Vector3(0,0,F(9)),0);
                    }
            }
            if(index==0) for(int i=0;i<70;i++) Variant(i%size);
            int count=real?21:1;
            for(int rep=0;rep<count;rep++)
                for(int j=0;j<size;j++)
                {
                    int k=(index+rep+j)%size;
                    long start=Stopwatch.GetTimestamp();
                    output[k]=Variant(k);
                    times[k,rep]=(Stopwatch.GetTimestamp()-start)*1e6/Stopwatch.Frequency;
                }
            // All full nine-point paths must agree with the original matcher.
            for(int k=4;k<size;k++)
                if(output[k].attemptedSamples==9 &&
                   (output[k].valid!=output[0].valid || (output[0].valid &&
                    (Math.Abs(output[k].depthMeters-output[0].depthMeters)>0.000001f || output[k].acceptedSamples!=output[0].acceptedSamples ||
                     output[k].confidence!=output[0].confidence)))) throw new Exception($"Nine-point mismatch {index} {k} {output[0].depthMeters:R}/{output[k].depthMeters:R} {output[0].acceptedSamples}/{output[k].acceptedSamples} {output[0].confidence:R}/{output[k].confidence:R}");
            if(real)
            {
                var samples=new Sample[9];
                EstimateDepth(L,R,640,480,u,v,fx,baseline,sx,sy,samples);
                foreach(var p in samples) diagnostics.WriteLine(string.Join(",",index,p.x,p.y,p.valid,p.inlier,p.disparity,p.confidence,p.texture,p.reason));
            }
            for(int k=0;k<size;k++)
            {
                var z=output[k];
                int applied=0;
                float t=(frame+1)/30f;
                if(!real && z.valid && filters[k].Observe(new Vector3((frame+1)*.002f,0,z.depthMeters),t,t+.08137f)) applied=1;
                double us=times[k,0];
                if(real)
                {
                    var values=new double[count];
                    for(int i=0;i<count;i++) values[i]=times[k,i];
                    Array.Sort(values);
                    us=values[count/2];
                }
                log.WriteLine(string.Join(",",index,modes[k],z.valid?1:0,z.depthMeters.ToString("R"),z.acceptedSamples,
                    z.confidence,z.attemptedSamples,us.ToString("F3"),applied,real?0:filters[k].Position.z));
            }
            index++;
        }
        if(input.BaseStream.Position!=input.BaseStream.Length) throw new Exception("Unconsumed bytes");
        Console.WriteLine($"Checked {index} stereo pairs in {size} branches");
    }
}
