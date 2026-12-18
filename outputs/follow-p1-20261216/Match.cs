// Offline one-step association tests. Identity flags are used for scoring only.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using Perception;
using UnityEngine;

class Match
{
    static void Main(string[] args)
    {
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        var cases = File.ReadAllLines(args[0]);
        var old = new IoUCenterMatching();
        int decisions=0;
        using var writer=new StreamWriter(args[2]);
        writer.WriteLine("profile,frame,case,exists,pick,rival,legacy,backstop,ambiguous,edge,merged,twinIoU,topPairIoU,topBothBlue");
        foreach(string line in File.ReadLines(args[1]))
        {
            var r=line.Split(',');
            int pos=2;
            float Next() => float.Parse(r[pos++]);
            ObjectDetectionEvent ReadBox()
            {
                float x=Next(),y=Next(),X=Next(),Y=Next(),conf=Next();
                return new ObjectDetectionEvent("Lighter",conf,(x+X)*.5f,(y+Y)*.5f,1,x,y,X,Y);
            }
            var previous=ReadBox();
            var velocity=new Vector2(Next(),Next());
            float dt=Next();
            var candidates=new List<ObjectDetectionEvent>();
            var target=new List<bool>();
            while(pos<r.Length)
            {
                var box=ReadBox();
                bool real=Next()>0;
                if(box.confidence<.5f && !TrialMatcher.Eligible(previous,box)) continue;
                candidates.Add(box);
                target.Add(real);
            }
            int original=old.FindBestMatch(previous,candidates,640,480,.7f,.3f,.3f,out _);
            string Label(int idx) => idx<0 ? "hold" : target[idx] ? "hit" : "wrong";
            int control=VisualBoxMatching.Find(previous,velocity,dt,candidates,.3f,out float controlScore);
            float twin=0;
            for(int i=0;i<candidates.Count;i++)
            for(int j=0;j<i;j++)
                if(target[i] && target[j])
                    twin=Math.Max(twin,IoUCenterMatching.IoU(candidates[i],candidates[j]));
            foreach(var s in cases)
            {
                var fields=s.Split(',');
                TrialMatcher.Iou=float.Parse(fields[1]);
                TrialMatcher.CenterWeight=float.Parse(fields[2]);
                TrialMatcher.Discount=float.Parse(fields[3]);
                TrialMatcher.Gap=float.Parse(fields[5]);
                int pick=TrialMatcher.Find(previous,velocity,dt,candidates,.3f,out float score);
                if(fields[0]=="base" && (pick!=control || score!=controlScore))
                    throw new Exception("Matching baseline differs");
                int winner=TrialMatcher.Winner, runner=TrialMatcher.Runner;
                bool pair=winner>=0 && runner>=0 && fields[0]=="base" && pick<0 && score>=.3f;
                float topIoU=pair?IoUCenterMatching.IoU(candidates[winner],candidates[runner]):0;
                bool bothBlue=pair && target[winner] && target[runner];
                // Exploratory comparison only on ambiguous frames. Do not suppress
                // boxes for preview, detection, acquisition, or other candidates.
                float cutoff=float.Parse(fields[4]);
                bool merged=false;
                if(cutoff<1 && pick<0 && score>=.3f)
                {
                    var indices=new List<int>();
                    var unique=new List<ObjectDetectionEvent>();
                    // Real inputs are ordered by confidence. Synthetic order is shuffled.
                    var order=new List<int>();
                    for(int i=0;i<candidates.Count;i++) order.Add(i);
                    order.Sort((i,j)=>candidates[j].confidence.CompareTo(candidates[i].confidence));
                    foreach(int i in order)
                    {
                        bool skip=false;
                        foreach(var b in unique)
                            if(IoUCenterMatching.IoU(b,candidates[i])>=cutoff) {skip=true;break;}
                        if(!skip) {indices.Add(i);unique.Add(candidates[i]);}
                    }
                    if(unique.Count<candidates.Count)
                    {
                        merged=true;
                        int newPick=TrialMatcher.Find(previous,velocity,dt,unique,.3f,out float retry);
                        if(newPick>=0) {pick=indices[newPick];score=retry;}
                    }
                }
                // Record additional requests for depth verification without treating them as accepted.
                string backstop="none";
                if(pick<0 && original>=0)
                    backstop=VisualBoxMatching.EvaluateOverlap(previous,candidates,original,score,.3f).ToString();
                bool edge=pick>=0 && !(candidates[pick].x1>4 && candidates[pick].y1>4 &&
                    candidates[pick].x2<636 && candidates[pick].y2<476);
                writer.WriteLine($"{r[0]},{r[1]},{fields[0]},{(target.Contains(true)?1:0)},{Label(pick)},{(target.Contains(false)?1:0)},{Label(original)},{backstop},{(pick<0 && score>=.3f ? 1:0)},{(edge?1:0)},{(merged?1:0)},{twin},{topIoU},{(bothBlue?1:0)}");
            }
            decisions++;
        }
        Console.WriteLine("PASS original Find agrees on "+decisions+" cases per setting");
    }
}
