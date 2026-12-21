// Controlled stereo sequences. Fixed camera, parallel eyes, no rotations.
// The tracker and stereo estimator never see the evaluation labels.
using System;
using System.Globalization;
using System.IO;
using Perception;
using UnityEngine;

class Stereo
{
    const int W=640, H=480, Width=32, Height=80, Disparity=32;
    const float Focal=320f, Baseline=.06f;
    static readonly byte[] left=new byte[W*H], right=new byte[W*H];
    static byte[] textures;
    static StreamWriter log;
    static Vector3 Point(int u,int v,float z) => new Vector3((u-320)*z/Focal,(v-240)*z/Focal,z);
    static void Paint(byte[] eye,int x,int texture,int startRow)
    {
        for(int y=startRow;y<Height;y++)
            Buffer.BlockCopy(textures,(texture*Height+y)*Width,eye,(200+y)*W+x-16,Width);
    }
    class Branch
    {
        public int cap;
        public ShortVisualTrack tr=new ShortVisualTrack();
        public TabletopVisualFollow f=new TabletopVisualFollow { AverageMeasurements=true };
        public Vector3 origin;
        public float seed;
    }
    static void Trial(int hz,int speed,int texture,string scene,int missing)
    {
        var branches=Array.ConvertAll(new[]{0,5,8,12},c=>new Branch {cap=c});
        var cache=new StereoMeasurementCache();
        for(int i=-2;i<=missing+3;i++)
        {
            float t=1f+(float)i/hz;
            int x=320+Mathf.RoundToInt(speed*i/(float)hz);
            bool local=i>0 && i<=missing;
            bool hidden=(scene=="brief" && i>=4 && i<=6) || (scene=="late" && i>=6 && i<=9);
            int entry=scene=="twin1"?1:scene=="twin6"?6:9;
            bool rival=(scene.StartsWith("twin") || scene=="other") && local && i>=entry;
            int px=rival ? x-18 : x;
            int tex=rival && scene=="other" ? (texture+5)%12 : texture;
            bool badRight=(scene=="noDepth" && i>=1 && i<=5) || (scene=="bad78" && (i==7 || i==8));
            int start=scene=="partial" && local ? 18 : 0;
            Array.Clear(left,0,left.Length);
            Array.Clear(right,0,right.Length);
            if(!hidden)
            {
                Paint(left,px,tex,start);
                if(!badRight) Paint(right,px-Disparity,tex,start);
            }
            var truth=Point(x,240,Focal*Baseline/Disparity);
            foreach(var b in branches)
            {
                bool searched=false,matched=false,depth=false,used=false;
                float error=-1;
                Rect box=new Rect(x-16,200,Width,Height);
                if(local && b.tr.Attempts<b.cap && b.tr.CanSearch(t,b.seed))
                {
                    searched=true;
                    matched=b.tr.TryFind(left,t,b.seed,new Vector2(speed,0),out box);
                }
                if((!local || matched) && cache.TryMeasureBox(i+10,box,left,right,Focal,Baseline,false,
                    out var m,allowNarrow:true) && m.depth.valid)
                {
                    depth=true;
                    Vector3 raw=Point(m.u,m.v,m.depth.depthMeters);
                    error=Vector3.Distance(raw,truth)*1000;
                    if(i==-2) b.f.Reset(raw);
                    if(local)
                    {
                        if(Vector3.Distance(raw,b.origin)<=Mathf.Min(.12f,.015f+1.2f*(t-b.seed)))
                            used=b.f.ContinueLocally(raw,t,t+.08137f);
                        if(used) b.tr.ConfirmLocalUpdate();
                    }
                    else
                    {
                        used=b.f.Observe(raw,t,t+.08137f);
                        if(used)
                        {
                            b.origin=raw;
                            b.seed=t;
                            b.tr.Capture(left,box,t);
                        }
                    }
                }
                if(i<=0)
                {
                    if(!used) throw new Exception("Seed failed "+texture+" "+scene);
                    continue;
                }
                bool good=used && !hidden && !rival && error<=10;
                float held=Vector3.Distance(b.f.Position,truth)*1000;
                log.WriteLine(string.Join(",",scene,hz,speed,texture,b.cap,missing,i,local?1:0,
                    searched?b.tr.Attempts:0,matched?1:0,depth?1:0,used?1:0,good?1:0,
                    hidden?1:0,rival?1:0,error,held));
            }
        }
    }
    static void Main(string[] args)
    {
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        textures=File.ReadAllBytes(args[0]);
        if(textures.Length!=12*Width*Height) throw new InvalidDataException();
        var valid=new System.Collections.Generic.List<int>();
        using(var checks=new StreamWriter(args[2]))
        {
            checks.WriteLine("texture,depth_valid,ready,depth_m,reason");
            for(int j=0;j<12;j++)
            {
                Array.Clear(left,0,left.Length);
                Array.Clear(right,0,right.Length);
                Paint(left,320,j,0);
                Paint(right,320-Disparity,j,0);
                var box=new Rect(304,200,32,80);
                var tr=new ShortVisualTrack();
                tr.Capture(left,box,0);
                var cache=new StereoMeasurementCache();
                cache.TryMeasureBox(10,box,left,right,Focal,Baseline,false,out var m,allowNarrow:true);
                checks.WriteLine(string.Join(",",j,m.depth.valid,tr.CanSearch(.01f,0),m.depth.depthMeters,m.depth.reason));
                // Keep low-texture local templates in the sample if YOLO can seed depth.
                if(m.depth.valid) valid.Add(j);
            }
        }
        using(log=new StreamWriter(args[1]))
        {
            log.WriteLine("scene,hz,px_s,texture,cap,missing,frame,local,attempt,match,depth,used,good,hidden,rival,raw_error_mm,position_error_mm");
            foreach(string scene in new[]{"short","medium","long","partial","brief","late","noDepth","bad78","other","twin1","twin6","twin"})
            {
                foreach(int hz in new[]{30,42})
                foreach(int speed in new[]{45,135})
                foreach(int j in valid)
                    Trial(hz,speed,j,scene,scene=="short"?4:scene=="medium"?8:16);
                log.Flush();
                Console.WriteLine("Complete "+scene);
            }
        }
    }
}
