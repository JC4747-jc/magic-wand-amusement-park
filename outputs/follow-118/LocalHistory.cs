using System;
using System.Globalization;
using System.Diagnostics;
using System.IO;
using Perception;
using UnityEngine;

class LocalHistory
{
    static void Main(string[] args)
    {
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        using var input=File.OpenRead(args[0]);
        using var log=new StreamWriter(args[2]);
        log.WriteLine("video,seed,frame,attempt,old,checked,rejected,old_us,cached_us,checked_us");
        var old=new ArchivedTrack();
        var cached=new ShortVisualTrack();
        var guarded=new ShortVisualTrack();
        var image=new byte[640*480];
        var ticks=new double[3];
        string previous="";
        int number=0;
        void Read()
        {
            if(input.Read(image,0,image.Length)!=image.Length) throw new EndOfStreamException();
        }
        foreach(string line in File.ReadLines(args[1]))
        {
            var fields=line.Split(',');
            float F(int i)=>float.Parse(fields[i]);
            string key=fields[0]+"/"+fields[1];
            if(previous!=key)
            {
                Read();
                var rect=Rect.MinMaxRect(F(4),F(5),F(6),F(7));
                old.Capture(image,rect,0);
                cached.Capture(image,rect,0);
                guarded.Capture(image,rect,0);
                previous=key;
            }
            Read();
            float t=F(3)*.001f;
            Vector2 velocity=new Vector2(F(8),F(9));
            if(!old.CanSearch(t,0)) continue;
            Rect a=default,b=default,c=default;
            bool x=false,y=false,z=false,eligible=guarded.CanSearch(t,0);
            for(int step=0;step<3;step++)
            {
                int k=(number+step)%3;
                long start=Stopwatch.GetTimestamp();
                if(k==0) x=old.TryFind(image,t,0,velocity,out a);
                if(k==1) y=cached.TryFind(image,t,0,velocity,out b);
                if(k==2 && eligible) z=guarded.TryFind(image,t,0,velocity,out c,true);
                ticks[k]=(Stopwatch.GetTimestamp()-start)*1e6/Stopwatch.Frequency;
            }
            if(x!=y || !a.Equals(b) || old.Attempts!=cached.Attempts || (z && (!x || !a.Equals(c))))
                throw new Exception("Changed search "+key);
            if(x) old.ConfirmLocalUpdate();
            if(y) cached.ConfirmLocalUpdate();
            if(z) guarded.ConfirmLocalUpdate();
            number++;
            log.WriteLine(string.Join(",",fields[0],fields[1],fields[2],old.Attempts,x?1:0,z?1:0,
                eligible && guarded.JumpRejected?1:0,ticks[0],ticks[1],ticks[2]));
        }
        if(input.Position!=input.Length) throw new Exception("Unconsumed video data");
    }
}
