using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace MagicMR
{
    // Original finite point sculpture. Shapes are authored parametrically; no
    // external floral photograph, Gaussian model or webcam recognizer is used.
    public sealed class PointFlowerMorph : MonoBehaviour
    {
        public const int PointBudget=2048;
        const float BrushRadius=.075f;
        const float BrushPush=.035f;
        const float BrushCore=.012f;
        const float HandSampleLifetime=.16f;
        public int Shape {get;private set;}
        public int Palette {get;private set;}
        public bool Alive {get;private set;}
        public bool Active {get;private set;}
        public float Transition {get;private set;}=1;
        public float BurstRemaining=>burst;
        Vector3[] drift;
        public int LivePoints=>cloud?cloud.particleCount:0;
        public int OwnedMaterialCount=>material?1:0;
        public string Status {get;private set;}="Particle flower: A colors, B breathing, C flower/sphere/cube/ring, D scatter and regroup";
        public Vector3[] CurrentPoints=>current;
        internal Vector3 CloudCenter=>root.position;
        Transform root;ParticleSystem cloud;Material material;
        ParticleSystem.Particle[] particles;Vector3[] current,starts;Vector3[][] targets;Color[] flowerColors;
        struct State {public int shape,palette;public bool alive;public float burst;}
        float phase,burst,tilt,motion;readonly State[] history=new State[12];int historyCount;
        Vector3 fingertip, brushWorld;
        float handRemaining, brushWeight;
        static float Sample(uint value){value^=value>>16;value*=0x7feb352d;value^=value>>15;value*=0x846ca68b;value^=value>>16;return (value&0x00ffffff)/16777216f;}
        public void Initialize(Transform visual)
        {
            if(root)return;var shader=Resources.Load<Shader>("MagicMR/SoftParticle");if(!shader)throw new InvalidOperationException("Point flower shader missing");
            root=new GameObject("Owned finite point flower").transform;root.SetParent(visual,false);root.localPosition=new Vector3(0,.30f,0);
            cloud=root.gameObject.AddComponent<ParticleSystem>();cloud.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);
            var main=cloud.main;main.playOnAwake=false;main.loop=false;main.maxParticles=PointBudget;main.simulationSpace=ParticleSystemSimulationSpace.Local;main.scalingMode=ParticleSystemScalingMode.Hierarchy;main.startSpeed=0;
            var emission=cloud.emission;emission.enabled=false;var shape=cloud.shape;shape.enabled=false;
            material=new Material(shader){name="Owned point flower material"};var renderer=cloud.GetComponent<ParticleSystemRenderer>();renderer.sharedMaterial=material;renderer.shadowCastingMode=ShadowCastingMode.Off;renderer.receiveShadows=false;
            particles=new ParticleSystem.Particle[PointBudget];current=new Vector3[PointBudget];starts=new Vector3[PointBudget];targets=new Vector3[4][];flowerColors=new Color[PointBudget];
            for(int i=0;i<4;i++)targets[i]=new Vector3[PointBudget];
            // Upright cup with curved outer petals and a taller inner whorl.
            // Rotation about the stem preserves the silhouette from every side.
            var crown=new Vector3(0,.024f,0);
            drift=new Vector3[PointBudget];
            for(int i=0;i<PointBudget;i++){
                drift[i]=new Vector3(Sample((uint)i+31013),Sample((uint)i+43117),Sample((uint)i+56123));
                float u=(i+.5f)/PointBudget;float angle=i*2.39996323f;
                if(i<148){
                    float q=(i+.5f)/148f;
                    float r=.024f*Mathf.Sqrt(q);
                    targets[0][i]=crown+new Vector3(r*Mathf.Cos(angle),.064f-.024f*q,r*Mathf.Sin(angle));
                    flowerColors[i]=Color.Lerp(new Color(1,.97f,.69f),new Color(1,.57f,.12f),q);
                }else if(u<.76f){
                    // Two offset whorls. Fill each oval uniformly with a golden-angle spiral.
                    int k=i-148, petal=k%12, layer=petal/6, seed=k/12;
                    float spin=seed*2.39996323f+petal*.41f;
                    float disk=Mathf.Sqrt((seed+.5f)/118f);
                    float v=.5f+.5f*disk*Mathf.Cos(spin), across=disk*Mathf.Sin(spin);
                    float a=petal*(Mathf.PI/3f)+layer*.52f;
                    float radius=.012f+(.097f-.042f*layer)*Mathf.Sin(v*1.48f);
                    float width=across*(.035f-.010f*layer)*(.75f+.48f*v);
                    float lift=.006f+layer*.016f+(.055f+.041f*layer)*v+.018f*across*across-.013f*Mathf.Sin(v*Mathf.PI);
                    targets[0][i]=crown+new Vector3(Mathf.Cos(a)*radius-Mathf.Sin(a)*width,lift,Mathf.Sin(a)*radius+Mathf.Cos(a)*width);
                    flowerColors[i]=Color.Lerp(new Color(.83f,.075f,.34f),new Color(1,.83f,.89f),v*.87f+layer*.12f);
                }else if(u<.88f){
                    float v=(u-.76f)/.12f;targets[0][i]=new Vector3(Mathf.Cos(angle)*.006f,-.14f+v*.165f,Mathf.Sin(angle)*.006f);flowerColors[i]=new Color(.19f,.48f,.10f);
                }else{
                    float v=(u-.88f)/.12f;float side=(i%2==0?1:-1);targets[0][i]=new Vector3(side*.09f*v,-.075f+.035f*Mathf.Sin(v*Mathf.PI),Mathf.Sin(angle)*.032f*Mathf.Sin(v*Mathf.PI));flowerColors[i]=new Color(.28f,.57f,.12f);
                }
                float y=1-2*u,radial=Mathf.Sqrt(Mathf.Max(0,1-y*y));targets[1][i]=new Vector3(Mathf.Cos(angle)*radial,y,Mathf.Sin(angle)*radial)*.105f;
                // Six independently filled faces, not a cube-shaped solid noise volume.
                int face=i%6;float a2=Mathf.Repeat(i*.61803399f,1)*2-1,b2=Mathf.Repeat(i*.41421356f,1)*2-1;
                targets[2][i]=(face<2?new Vector3(face==0?-1:1,a2,b2):face<4?new Vector3(a2,face==2?-1:1,b2):new Vector3(a2,b2,face==4?-1:1))*.095f;
                float ring=i*Mathf.PI*2/PointBudget;targets[3][i]=new Vector3(Mathf.Cos(ring)*(.085f+.023f*Mathf.Cos(angle)),.023f*Mathf.Sin(angle),Mathf.Sin(ring)*(.085f+.023f*Mathf.Cos(angle)));
            }
            SetActive(false);
        }
        void Remember(){if(historyCount==history.Length){Array.Copy(history,1,history,0,history.Length-1);historyCount--;}history[historyCount++]=new State{shape=Shape,palette=Palette,alive=Alive,burst=burst};}
        public void SetActive(bool value){Active=value;if(root)root.gameObject.SetActive(value);ResetCloud();}
        public void ResetCloud(){Shape=Palette=0;Alive=false;Transition=1;phase=burst=tilt=motion=0;historyCount=0;handRemaining=brushWeight=0;if(root){root.localRotation=Quaternion.identity;root.localScale=Vector3.one;}if(current!=null){Array.Copy(targets[0],current,PointBudget);Draw();}}
        public void ObserveHand(Vector3 indexTip)
        {
            if(!Active||!root||!TabletopHandSample.Finite(indexTip)||
                Vector3.Distance(indexTip,root.position)>GestureReachWindow.EnterMeters)return;
            fingertip=indexTip;
            if(brushWeight==0)brushWorld=indexTip;
            handRemaining=HandSampleLifetime;
        }
        public void MorphTo(int value)
        {if(value<0||value>=4)return;Array.Copy(current,starts,PointBudget);Shape=value;Transition=0;}
        public bool TryAction(ParkAction action)
        {
            if(!Active)return false;
            if(action==ParkAction.Style){Remember();Palette=(Palette+1)%3;Status="Point flower palette changed";return true;}
            if(action==ParkAction.Awaken){Remember();Alive=!Alive;Status=Alive?"Point flower is breathing and turning":"Point flower rests";return true;}
            if(action==ParkAction.Wind){Remember();MorphTo((Shape+1)%4);Status="Morphing: "+new[]{"flower","sphere","cube","ring"}[Shape];return true;}
            if(action==ParkAction.Reward){Remember();burst=1;Status="Point flower scatters and regroups";return true;}
            if(action==ParkAction.Undo&&historyCount>0){var previous=history[--historyCount];MorphTo(previous.shape);Palette=previous.palette;Alive=previous.alive;burst=previous.burst;Status="Previous point effect restored";return true;}
            return false;
        }
        void Draw()
        {
            if(!cloud||current==null)return;if(!Active){cloud.Clear();return;}
            var brush=brushWeight>0?root.InverseTransformPoint(brushWorld):Vector3.zero;
            // Displace only the rendered cloud so morphs retain their exact targets.
            float pulse=burst>0 && burst<1?Mathf.Sin(burst*Mathf.PI):0;
            // Feather the departure and landing without changing the peak spread.
            pulse=Mathf.SmoothStep(0,1,pulse);
            float twist=(1-2*burst)*pulse;
            for(int i=0;i<PointBudget;i++){
                var p=current[i];
                float glint=0, touch=0;
                if(pulse>0){
                    var seed=drift[i];
                    float wave=pulse*(1+(seed.z-.5f)*twist);
                    // The stem crosses the origin during a morph. Avoid a direction flip there.
                    var radial=p/Mathf.Max(.014f,p.magnitude);
                    var tangent=new Vector3(-radial.z,0,radial.x);
                    p+=radial*((.018f+.14f*seed.x)*wave)
                       +tangent*((.06f+.08f*seed.z)*twist)
                       +Vector3.up*((.045f+.12f*seed.y)*pulse*pulse);
                    glint=wave*Mathf.Clamp01((seed.x-.55f)*2.3f);
                }
                if(brushWeight>0)
                {
                    var delta=p-brush;
                    float squared=delta.sqrMagnitude;
                    if(squared<BrushRadius*BrushRadius)
                    {
                        float distance=Mathf.Sqrt(squared);
                        float falloff=1-distance/BrushRadius;
                        // Soft core keeps the displacement continuous as a point crosses the fingertip.
                        float contact=brushWeight*falloff*falloff;
                        p+=delta*(BrushPush*contact/Mathf.Max(distance,BrushCore));
                        // Light reaches the outer petal before the stronger inward falloff displaces it.
                        touch=brushWeight*falloff*falloff*(3-2*falloff);
                    }
                }
                particles[i].position=p;
                particles[i].startSize=.0055f+Mathf.Max(.005f*glint,.008f*touch);
                var color=flowerColors[i];
                if(Palette==1)color=new Color(color.b*.65f,color.r*.8f,color.g*.5f+.45f);else if(Palette==2)color=new Color(1,color.r*.7f+.2f,color.g*.25f);
                if(glint>0)color=Color.Lerp(color,new Color(1,.78f,.32f),glint);
                if(touch>0)
                {
                    // Separate cool fingertip highlights from the amber scatter animation.
                    var highlight=Color.Lerp(new Color(.09f,.92f,1f),new Color(1f,1f,.92f),touch*touch);
                    color=Color.Lerp(color,highlight,Mathf.Min(1f,2f*touch));
                }
                particles[i].startColor=color;particles[i].startLifetime=10;particles[i].remainingLifetime=10;
            }
            cloud.SetParticles(particles,PointBudget);
        }
        public void Step(float dt)
        {
            if(!Active||!root||!root.gameObject.activeInHierarchy||!float.IsFinite(dt)||dt<0)return;dt=Mathf.Min(dt,.1f);
            float previousMotion=motion;
            motion=Mathf.MoveTowards(motion,Alive?1:0,dt*4);
            phase+=dt*(previousMotion+motion)*.5f;
            Transition=Mathf.MoveTowards(Transition,1,dt/.85f);float t=Mathf.SmoothStep(0,1,Transition);
            for(int i=0;i<PointBudget;i++)current[i]=Vector3.Lerp(starts[i],targets[Shape][i],t);
            burst=Mathf.MoveTowards(burst,0,dt/.9f);
            handRemaining=Mathf.Max(0,handRemaining-dt);
            brushWeight=Mathf.MoveTowards(brushWeight,handRemaining>0?1:0,dt*6);
            if(handRemaining>0)brushWorld=Vector3.Lerp(brushWorld,fingertip,1-Mathf.Exp(-24*dt));
            // Show the ring opening and the cube's top face at eye level.
            tilt=Mathf.MoveTowards(tilt,Shape==3?52f:Shape==2?18f:0f,dt*80f);
            root.localRotation=Quaternion.AngleAxis(tilt,Vector3.right)*Quaternion.AngleAxis(phase*20,Vector3.up);
            root.localScale=Vector3.one*(1+.035f*motion*Mathf.Sin(phase*2.4f));Draw();
        }
        void Update(){Step(Time.unscaledDeltaTime);}
        void OnDisable(){handRemaining=brushWeight=0;if(cloud)cloud.Clear();}
        void OnDestroy(){if(root)Destroy(root.gameObject);if(material)Destroy(material);}
    }
}
