using UnityEngine;

namespace Perception
{
    // Same timeline for both eyes, the APK and the fixed-camera review.
    // Atlas rows: stock, upper scrap, lower scrap, tape, subject, type, crest, rays.
    public sealed class RiotSequence
    {
        public const float PeelSeconds=.58f;
        public const float SubjectSeconds=1.6f;
        public const int Count=8;
        static readonly float[] holds={1.29f,.43f,.57f,.79f,SubjectSeconds,1.07f,.93f,.49f};
        static readonly float[] offsets={.12f,.14f,.04f,.29f,0,.22f,.05f,.11f};
        static readonly int Back=Shader.PropertyToID("_Back");
        static readonly int Front=Shader.PropertyToID("_Front");
        static readonly int Motion=Shader.PropertyToID("_Motion");
        static readonly int ProgressId=Shader.PropertyToID("_Progress");

        readonly int[,] order=new int[Count,Count];
        readonly int[] lastBag=new int[Count];
        uint seed;
        public bool Active { get; private set; }
        public float Progress { get; private set; }
        public float Elapsed { get; private set; }

        public RiotSequence() { StartRun(0); }

        static uint Mix(uint n)
        {
            unchecked
            {
                n ^= n>>16; n*=0x7feb352d; n^=n>>15; n*=0x846ca68b;
                return n^(n>>16);
            }
        }

        public void StartRun(uint run)
        {
            seed=run;
            for(int i=0;i<Count;i++) lastBag[i]=-1;
            Elapsed=Progress=0;
            Active=false;
        }

        public bool Show()
        {
            if (Active) return false;
            if (Progress<=0 && Elapsed>0) StartRun(seed+1);
            Active=true;
            return true;
        }

        public bool Peel()
        {
            if (!Active) return false;
            Active=false;
            return true;
        }

        // Offline reviews play the two halves of a scripted sequence.
        public void Toggle() { if (Active) Peel(); else Show(); }

        public void Advance(float dt)
        {
            Progress=Mathf.MoveTowards(Progress,Active?1:0,dt/PeelSeconds);
            if(Active) Elapsed+=dt;
        }

        public int Tile(int layer,float time)
        {
            int step=Mathf.FloorToInt((time+offsets[layer])/holds[layer]);
            int bag=step/Count;
            if(lastBag[layer]!=bag)
            {
                // Permute the middle six. Consecutive bags also have distinct
                // boundary values, and seeking in a replay is deterministic.
                uint key=Mix(seed*31u+(uint)layer+1);
                int first=seed==0 ? 0 : (int)(key%Count);
                int shift=(first+3*bag)%Count;
                for(int j=0;j<Count;j++) order[layer,j]=(j+shift)%Count;
                for(int j=Count-2;j>1;j--)
                {
                    key=Mix(key+(uint)(bag*17+j));
                    int pick=1+(int)(key%(uint)j);
                    int v=order[layer,pick];
                    order[layer,pick]=order[layer,j];
                    order[layer,j]=v;
                }
                lastBag[layer]=bag;
            }
            return order[layer,step%Count];
        }

        public void Apply(Material m) => Draw(m,Mathf.Max(0,Elapsed-PeelSeconds),Progress);

        public void Draw(Material m,float time,float progress)
        {
            m.SetFloat(ProgressId,progress);
            m.SetVector(Back,new Vector4(Tile(0,time),Tile(1,time),Tile(2,time),Tile(3,time)));
            m.SetVector(Front,new Vector4(Tile(4,time),Tile(5,time),Tile(6,time),Tile(7,time)));
            float mood=(time+.48f)/2.16f;
            // Offset the colour change from the subject swap.
            m.SetVector(Motion,new Vector4(Mathf.Floor(time*9),Mathf.Floor(time*4.7f),
                Mathf.Floor(mood)%6,Mathf.Clamp01((mood-Mathf.Floor(mood))*6)));
        }
    }
}
