using System;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

namespace MagicMR
{
    // The actor owns timing and cancellation. This graph animates only the FBX skeleton.
    public sealed class NaturalStatueStretch : MonoBehaviour
    {
        [SerializeField] Animator target;
        [SerializeField] AnimationClip clip;
        PlayableGraph graph;
        AnimationClipPlayable playable;
        public float Duration=>clip?clip.length:0;
        public float Progress {get;private set;}
        public bool GraphValid=>graph.IsValid();
        public void Configure(Animator animator,AnimationClip animation){target=animator;clip=animation;}
        public void Initialize()
        {
            if(graph.IsValid())return;
            if(!target||!clip||clip.length<1)throw new InvalidOperationException("Standing statue animation references missing");
            target.enabled=true;target.applyRootMotion=false;target.cullingMode=AnimatorCullingMode.AlwaysAnimate;
            graph=PlayableGraph.Create("Standing statue stretch");graph.SetTimeUpdateMode(DirectorUpdateMode.Manual);
            playable=AnimationClipPlayable.Create(graph,clip);playable.SetApplyFootIK(false);playable.SetApplyPlayableIK(false);
            AnimationPlayableOutput.Create(graph,"Statue skeleton",target).SetSourcePlayable(playable);
            graph.Play();Sample(0);
        }
        public void Sample(float progress)
        {
            if(!graph.IsValid())Initialize();
            Progress=float.IsFinite(progress)?Mathf.Clamp01(progress):0;
            playable.SetTime(StretchPoseTime(Progress)*clip.length);graph.Evaluate(0);
            SampleWristLights();
        }
        // Spend less time in the almost stationary opening keys. Ease into
        // the long overhead hold, then keep the authored descent unchanged.
        // Progress remains wall-clock normalized for trails and particle timing.
        static float StretchPoseTime(float t)
        {
            const float lead = .07f;
            const float reach = .115f;
            const float settle = .46f;
            if (t >= settle) return t;
            if (t >= reach)
                return t + Mathf.SmoothStep(lead, 0f, (t - reach) / (settle - reach));
            float remaining = 1f - t / reach;
            return t + lead * (1f - remaining * remaining * remaining);
        }

        // Store the trail in rig space so tracking corrections move the entire stroke.
        sealed class WristLight
        {
            const int Capacity=48;
            readonly Vector3[] points=new Vector3[Capacity];
            readonly float[] ages=new float[Capacity];
            readonly Transform wrist;
            readonly LineRenderer line;
            int count;
            public WristLight(Transform root,Transform joint,Material material)
            {
                wrist=joint;
                line=new GameObject("Wrist light "+joint.name).AddComponent<LineRenderer>();
                line.transform.SetParent(root,false);
                line.useWorldSpace=false;
                line.sharedMaterial=material;
                line.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
                line.receiveShadows=false;
                line.numCapVertices=3;
                line.numCornerVertices=2;
                var block=new MaterialPropertyBlock();
                block.SetColor("_BaseColor",new Color(1.55f,.57f,.075f));
                line.SetPropertyBlock(block);
                Clear();
            }
            public void Clear(){count=0;line.positionCount=0;line.enabled=false;}
            public void Push(float seconds,float height)
            {
                if(count>0 && seconds<ages[count-1])Clear();
                int skip=0;
                while(skip<count && (seconds-ages[skip]>.40f || count-skip>=Capacity))skip++;
                if(skip>0){
                    count-=skip;
                    System.Array.Copy(points,skip,points,0,count);
                    System.Array.Copy(ages,skip,ages,0,count);
                }
                var root=line.transform;
                var point=root.InverseTransformPoint(wrist.position);
                if(count==0 || (point-points[count-1]).sqrMagnitude>.000001f){
                    points[count]=point;ages[count++]=seconds;
                }
                float span=count<2?0:root.TransformVector(point-points[0]).magnitude;
                line.enabled=span>height*.024f;
                if(!line.enabled)return;
                line.positionCount=count;
                for(int i=0;i<count;i++)line.SetPosition(i,points[i]);
                line.startWidth=0;
                line.endWidth=height*.039f*Mathf.SmoothStep(0,1,span/(height*.14f));
            }
        }
        WristLight leftLight,rightLight;
        Transform pelvis,foot;
        void SampleWristLights()
        {
            if(Progress<=0 || Progress>=1){
                leftLight?.Clear();rightLight?.Clear();return;
            }
            if(leftLight==null){
                var owner=GetComponentInParent<ParkActor>();
                if(!owner || !owner.sharedMaterial)return;
                Transform left=null,right=null;
                foreach(var bone in GetComponentsInChildren<Transform>(true)){
                    switch(bone.name){
                        case "hand_l":left=bone;break;
                        case "hand_r":right=bone;break;
                        case "pelvis":pelvis=bone;break;
                        case "foot_l":foot=bone;break;
                    }
                }
                if(!left||!right||!pelvis||!foot)return;
                leftLight=new WristLight(transform,left,owner.sharedMaterial);
                rightLight=new WristLight(transform,right,owner.sharedMaterial);
            }
            float height=2f*Vector3.Distance(pelvis.position,foot.position);
            leftLight.Push(Progress*Duration,height);
            rightLight.Push(Progress*Duration,height);
        }
        public void ResetPose(){if(graph.IsValid())Sample(0);}
        void OnDisable(){ResetPose();Release();}
        void OnDestroy(){Release();}
        void Release(){if(graph.IsValid())graph.Destroy();Progress=0;}
    }
}
