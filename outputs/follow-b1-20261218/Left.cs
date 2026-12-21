using System;
using System.Globalization;
using System.IO;
using Perception;
using UnityEngine;

// No simultaneous right eye in these recordings. Confirm on any 2D match
// only to measure the opportunity ceiling for each conditional search policy.
class Left
{
    static void Main(string[] args)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        using var file = File.OpenRead(args[0]);
        using var output = new StreamWriter(args[2]);
        output.WriteLine("seed,frame,ms,cap,attempt,found,x,y,w,h");
        var frame = new byte[640*480];
        void Read(int index)
        {
            file.Position = index*(long)frame.Length;
            int at = 0;
            while (at < frame.Length)
            {
                int n = file.Read(frame,at,frame.Length-at);
                if (n==0) throw new EndOfStreamException();
                at+=n;
            }
        }
        var caps = new[] {5,8,12};
        var trackers = Array.ConvertAll(caps, cap => new ShortVisualTrack());
        int previous = -1;
        foreach (string row in File.ReadLines(args[1]))
        {
            var s = row.Split(',');
            float V(int k) => float.Parse(s[k]);
            int seed = int.Parse(s[0]), id = int.Parse(s[1]);
            if (seed!=previous)
            {
                Read(seed);
                foreach(var tr in trackers)
                    tr.Capture(frame,Rect.MinMaxRect(V(3),V(4),V(5),V(6)),0);
                previous=seed;
            }
            Read(id);
            float t=V(2)*.001f;
            for(int i=0;i<caps.Length;i++)
            {
                var tr=trackers[i];
                if(tr.Attempts>=caps[i] || !tr.CanSearch(t,0)) continue;
                bool ok=tr.TryFind(frame,t,0,new Vector2(V(7),V(8)),out var b);
                if(ok) tr.ConfirmLocalUpdate();
                output.WriteLine(string.Join(",",seed,id,s[2],caps[i],tr.Attempts,ok?1:0,b.x,b.y,b.width,b.height));
            }
        }
    }
}
