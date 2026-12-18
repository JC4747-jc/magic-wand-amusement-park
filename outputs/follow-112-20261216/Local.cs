// Run the production 2D search against a fixed set of JPEG greyscale pairs.
// TTL/attempt filters are applied later. Search never updates its own seed.
using System;
using System.IO;
using System.Globalization;
using Perception;
using UnityEngine;
class Local
{
    static void Main(string[] args)
    {
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        using var gray = File.OpenRead(args[0]);
        using var writer=new StreamWriter(args[2]);
        writer.WriteLine("profile,seed,frame,ms,rank,ready,found,x,y,width,height");
        var tracker=new ShortVisualTrack();
        byte[] frame=new byte[640*480];
        void Read(int id)
        {
            gray.Position=(long)id*frame.Length;
            int offset=0;
            while(offset<frame.Length) {
                int n=gray.Read(frame,offset,frame.Length-offset);
                if(n==0) throw new EndOfStreamException();
                offset+=n;
            }
        }
        int last=-1,count=0,hits=0;
        string profile=null;
        foreach(var row in File.ReadLines(args[1]))
        {
            var s=row.Split(',');
            int seed=int.Parse(s[1]),id=int.Parse(s[2]);
            float V(int i)=>float.Parse(s[i]);
            if(seed!=last || profile!=s[0]) {
                Read(seed);
                tracker.Capture(frame,Rect.MinMaxRect(V(5),V(6),V(7),V(8)),0);
                last=seed;
                profile=s[0];
            }
            Read(id);
            float time=V(3)/1000;
            bool ready=tracker.CanSearch(time,0);
            bool ok=tracker.TryFind(frame,time,0,new Vector2(V(9),V(10)),out var box);
            if(ok) hits++;
            count++;
            writer.WriteLine($"{s[0]},{seed},{id},{s[3]},{s[4]},{(ready?1:0)},{(ok?1:0)},{box.x},{box.y},{box.width},{box.height}");
        }
        Console.WriteLine($"{args[2]}: {hits}/{count} translated");
    }
}
