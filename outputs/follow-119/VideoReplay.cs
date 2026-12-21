using System;
using System.IO;
using System.Globalization;
using System.Reflection;
using UnityEngine;
using Perception;

// Left-only replay. Confirming hits simulates an available depth and provides
// an upper bound on the number of attempts. No simulated depth enters scoring.
class VideoReplay
{
    static T Read<T>(ShortVisualTrack tr, string name) =>
        (T)typeof(ShortVisualTrack).GetField(name, BindingFlags.Instance|BindingFlags.NonPublic).GetValue(tr);

    static void Main(string[] args)
    {
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        using var input=File.OpenRead(args[0]);
        using var log=new StreamWriter(args[2]);
        log.WriteLine("test,seed,frame,ms,step,version,result,x,y,w,h,pred_x,pred_y,residual,limit,from_last,recovery");
        var old=new OldTrack();
        var current=new ShortVisualTrack();
        var trial=new TrialTrack();
        var image=new byte[640*480];
        void Load(int id)
        {
            input.Position=(long)(id-1)*image.Length;
            if(input.Read(image,0,image.Length)!=image.Length) throw new EndOfStreamException();
        }
        string previous="";
        int step=0;
        Rect reference=default;
        foreach(string line in File.ReadLines(args[1]))
        {
            var s=line.Split(',');
            int I(int i)=>int.Parse(s[i]);
            float F(int i)=>float.Parse(s[i]);
            var key=s[0]+"/"+s[1];
            if(key!=previous)
            {
                Load(I(1));
                reference=Rect.MinMaxRect(F(4),F(5),F(6),F(7));
                old.Capture(image,reference,0);
                current.Capture(image,reference,0);
                trial.Capture(image,reference,0);
                step=0;
                previous=key;
            }
            Load(I(2));
            step++;
            var velocity=new Vector2(F(8),F(9));
            float time=F(3)*.001f;
            var prev=Read<Vector2>(current,"confirmedOffset")+reference.center;
            float confirmed=Read<float>(current,"confirmedAt");
            var speed=Vector2.ClampMagnitude(confirmed>0?Read<Vector2>(current,"localVelocity"):velocity,400);
            var pred=prev+speed*(time-confirmed);
            float limit=Mathf.Max(Mathf.Clamp((confirmed>0?.45f:.5f)*reference.width,12,28),
                Mathf.Min(32,300*(time-Read<float>(current,"lastSearch"))));
            bool a=old.CanSearch(time,0),b=current.CanSearch(time,0),c=trial.CanSearch(time,0);
            var hitA=old.TryFind(image,time,0,velocity,out var ra);
            var hitB=current.TryFind(image,time,0,velocity,out var rb,true);
            var hitC=trial.TryFind(image,time,0,velocity,out var rc,true,true);
            if(hitA)old.ConfirmLocalUpdate();
            if(hitB)current.ConfirmLocalUpdate();
            if(hitC)trial.ConfirmLocalUpdate();
            if(hitB && (!hitA || !ra.Equals(rb)) || hitC && (!hitA || !ra.Equals(rc)))
                throw new Exception("Unexpected change to template selection "+line);
            string N(float x)=>x.ToString("F3");
            void Write(string version,bool ready,bool hit,bool rejected,Rect box)
            {
                string result=!ready?"inactive":hit?"hit":rejected?"jump":"miss";
                log.WriteLine(string.Join(",",s[0],s[1],s[2],s[3],step,version,result,
                    hit?N(box.x):"",hit?N(box.y):"",hit?N(box.width):"",hit?N(box.height):"",
                    version=="118"?N(pred.x):"",version=="118"?N(pred.y):"",
                    version=="118"&&b&&hitA?N(Vector2.Distance(pred,ra.center)):"",
                    version=="118"&&b?N(limit):"",
                    version=="118"&&b&&hitA?N(Vector2.Distance(prev,ra.center)):"",
                    version=="119" && trial.RecoveryCandidate ? 1 : 0));
            }
            Write("117",a,hitA,false,ra);
            Write("118",b,hitB,current.JumpRejected,rb);
            Write("119",c,hitC,trial.JumpRejected,rc);
        }
    }
}
