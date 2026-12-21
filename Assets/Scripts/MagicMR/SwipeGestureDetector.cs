using UnityEngine;

namespace MagicMR
{
    // Only IceSpell feeds this detector. A short sliding window ignores time
    // spent waiting with the palm open before the actual stroke begins.
    public sealed class SwipeGestureDetector
    {
        const int Capacity=48;
        readonly Vector3[] positions=new Vector3[Capacity];
        readonly float[] times=new float[Capacity];
        int next, count;
        float lastTime;

        public void Reset() => count=next=0;

        public bool Step(TabletopGestureRules.Sample sample,bool ready,out Vector3 direction)
        {
            direction=Vector3.zero;
            if (!ready || !sample.open || sample.fist || sample.pinch<=.035f)
            {
                Reset();
                return false;
            }
            float now=sample.time;
            if (now<=lastTime || now-lastTime>.12f) Reset();
            lastTime=now;
            var axis=Vector3.ProjectOnPlane(sample.swipeAxis,Vector3.up).normalized;
            Vector3 previous=sample.palm;
            float path=0;
            for (int n=1;n<=count;n++)
            {
                int j=(next-n+Capacity)%Capacity;
                float dt=now-times[j];
                if (dt>.35f) break;
                path+=Vector3.Distance(previous,positions[j]);
                previous=positions[j];
                if (n<2 || dt<.07f) continue;
                Vector3 delta=sample.palm-previous;
                float lateral=Vector3.Dot(delta,axis);
                float travel=Mathf.Abs(lateral);
                if (travel>=.08f && travel>=.45f*dt && travel>=.85f*path)
                {
                    direction=axis*Mathf.Sign(lateral);
                    Reset();
                    return true;
                }
            }
            positions[next]=sample.palm;
            times[next]=now;
            next=(next+1)%Capacity;
            count=Mathf.Min(count+1,Capacity);
            return false;
        }
    }
}
