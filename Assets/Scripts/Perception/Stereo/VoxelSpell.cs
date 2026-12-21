using MagicMR;
using Unity.XR.PXR;
using UnityEngine;
using HandSample = MagicMR.TabletopGestureRules.Sample;

namespace Perception
{
    // Times are driven by visible frames. Input holds use the independent hand
    // sampling clock so a stalled camera cannot finish a gesture by itself.
    public sealed class VoxelSession
    {
        public enum Phase { Idle, Forming, Solid, Flow, Returning }
        public Phase State { get; private set; }
        public bool Active => State!=Phase.Idle;
        public const float FormSeconds=1.85f, ReturnSeconds=1.55f;
        public float Form { get; private set; }
        public float Flight { get; private set; }
        public float Recall { get; private set; }
        public Vector3 Offset { get; private set; }
        float heldSince=-1, lastHand=-100, lastPalm=-100, elapsed, missing;
        float exitAge, exitForm, exitRecall;
        bool regroup;
        public bool Dismissing { get; private set; }
        Vector3 target;

        public void Reset()
        {
            State=Phase.Idle;
            regroup=Dismissing=false;
            exitAge=exitForm=exitRecall=0;
            Form=Flight=Recall=elapsed=missing=0;
            Offset=target=Vector3.zero;
            heldSince=-1;
            lastPalm=lastHand=-100;
        }

        public void Begin()
        {
            Reset();
            State=Phase.Forming;
        }

        public bool Dismiss()
        {
            if (!Active || Dismissing) return false;
            Dismissing=true;
            exitForm=Form;
            exitRecall=Recall;
            State=Phase.Returning;
            return true;
        }

        public void Hand(HandSample s, float now, Vector3 bottom)
        {
            if (now-lastHand>.12f || now<lastHand) heldSince=-1;
            lastHand=now;
            bool open=State==Phase.Solid && s.open;
            bool close=State==Phase.Flow && s.fist;
            if (State==Phase.Flow || open)
            {
                lastPalm=now;
                if (!s.fist)
                {
                    target=Vector3.ClampMagnitude(s.palm-bottom+.065f*Vector3.up,.28f);
                    target.y=Mathf.Max(.105f,target.y);
                }
            }
            if (!(open || close))
            {
                heldSince=-1;
                return;
            }
            if (heldSince<0) heldSince=now;
            if (now-heldSince < (open?.22f:.20f)) return;
            heldSince=-1;
            if (open) State=Phase.Flow;
            else { regroup=true; State=Phase.Returning; }
        }

        public void Tick(float now,float dt,bool fresh)
        {
            if (!Active) return;
            if (Dismissing)
            {
                exitAge+=dt;
                float t=Mathf.Clamp01(exitAge/DismissWave.Duration);
                Recall=Mathf.Lerp(exitRecall, .82f, Mathf.Clamp01(t*1.8f));
                Form=exitForm*(1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(Flight>0 ? .54f : 0,1,t)));
                if (t>=1 || !fresh) Reset();
                return;
            }
            elapsed+=dt;
            missing=fresh?0:missing+dt;
            if (missing>.65f || elapsed>30) { Reset(); return; }
            if (!fresh) { heldSince=-1; return; }
            dt=Mathf.Min(.08f,dt);
            if (State==Phase.Forming)
            {
                Form=Mathf.Min(FormSeconds,Form+dt);
                if (Form>=FormSeconds) State=Phase.Solid;
            }
            else if (State==Phase.Flow)
            {
                Flight+=dt;
                Offset=Vector3.Lerp(Offset,target,1-Mathf.Exp(-10*dt));
                if (now-lastPalm>1.2f || Flight>=10) State=Phase.Returning;
            }
            else if (State==Phase.Returning)
            {
                Recall+=dt;
                if (regroup)
                {
                    if (Recall>=.82f)
                    {
                        State=Phase.Solid;
                        regroup=false;
                        Flight=Recall=0;
                        Offset=target=Vector3.zero;
                    }
                    return;
                }
                Form=FormSeconds*(1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.82f,ReturnSeconds,Recall)));
                if (Recall>=ReturnSeconds)
                {
                    Reset();
                }
            }
        }
    }

    [DefaultExecutionOrder(960)]
    public sealed class VoxelSpell : MonoBehaviour
    {
        readonly VoxelSession state=new();
        readonly RiotStencil left=new(), right=new();
        readonly BackgroundPatch a=new(), b=new();
        StereoYoloLocator stereo;
        PicoStereoCapture capture;
        TabletopGestureRecognizer input;
        GestureManager manager;
        VoxelCloud cloud;
        MeshRenderer patch;
        Material surface, fill;
        float nextRead, lastPair=-100;
        bool overlay, registered;
        Quaternion facing;
        public bool Active => state.Active;
        public bool Dismiss() => state.Dismiss();
        public string Status { get; private set; }

        void Start()
        {
            manager=GestureManager.Instance;
            stereo=GetComponent<StereoYoloLocator>();
            capture=GetComponent<PicoStereoCapture>();
            input=FindFirstObjectByType<TabletopGestureRecognizer>();
            if (!manager || manager.PresentEdit!=null || !capture || !input) return;
            input.VoxelInput=Hand;
            capture.ReadPair+=Read;
        }

        void Hand(HandSample sample)
        {
            if (!isActiveAndEnabled || manager.IceActive || stereo.IsHeld) return;
            if (!Active)
            {
                manager.Launch(SpellKind.Pixels, stereo, sample.palm, Form);
                return;
            }
            var before = state.State;
            state.Hand(sample,Time.unscaledTime,stereo.CurrentBottom);
            if (Time.realtimeSinceStartup-lastPair >= .15f) return;
            var fx=RightHandSpellVfx.GetOrCreate(manager.gameObject);
            if (state.State==VoxelSession.Phase.Flow)
                fx.Guide(stereo.CurrentBottom+state.Offset, stereo.VisualPosition, state.Flight);
            else if (before==VoxelSession.Phase.Flow && state.State==VoxelSession.Phase.Returning)
                fx.Release(SpellKind.Recall, sample.palm, stereo.VisualPosition, Time.unscaledTime, default, stereo);
            else if (state.State==VoxelSession.Phase.Solid && sample.open && input.CanReach)
                fx.PixelReady();
        }

        bool Form()
        {
            if (!this || !isActiveAndEnabled || manager.IceActive || stereo.IsHeld || Active) return false;
            if (cloud==null) Create();
            state.Begin();
            stereo.lighter.GetComponent<RealityEditor>()?.ResetForSpell();
            manager.VoxelActive=true;
            overlay=stereo.showDetectionOverlay;
            stereo.showDetectionOverlay=false;
            lastPair=-100;
            nextRead=0;
            registered=false;
            return true;
        }

        void Create()
        {
            cloud=new VoxelCloud();
            var quad=GameObject.CreatePrimitive(PrimitiveType.Quad);
            quad.name="Pixels / stereo surface";
            Destroy(quad.GetComponent<Collider>());
            patch=quad.GetComponent<MeshRenderer>();
            patch.enabled=false;
            surface=new Material(Resources.Load<Shader>("VoxelSurface"));
            // Draw the reconstructed background before the flying cubes, including
            // those behind the original object's centre plane.
            fill=new Material(Resources.Load<Shader>("IceBackground")) { renderQueue=VoxelCloud.FillQueue };
        }

        void Read(StereoPairBuffer.Eye x,StereoPairBuffer.Eye y,XrCameraIntrinsics kx,
            XrCameraExtrinsics ex,XrCameraIntrinsics ky,XrCameraExtrinsics ey)
        {
            if (!Active || Time.unscaledTime<nextRead) return;
            nextRead=Time.unscaledTime+.025f;
            if (!stereo.TryGetCapturePose(x.timestamp,out var head,out float at) ||
                !RiotStencil.Locate(stereo,x,kx,ex,head,left,out var l) ||
                !RiotStencil.Locate(stereo,y,ky,ey,head,right,out var r) ||
                Vector3.Distance(l.centre,r.centre)>.20f*stereo.RegisteredHeight ||
                Vector3.Dot(l.down.normalized,r.down.normalized)<.96f) return;
            Vector3 across=(l.across+r.across)*.5f, up=-(l.down+r.down)*.5f;
            if (!registered)
            {
                Vector3 forward=Vector3.ProjectOnPlane(Vector3.Cross(across,up),Vector3.up);
                if (forward.sqrMagnitude<1e-10f) return;
                facing=Quaternion.LookRotation(forward,Vector3.up);
                cloud.Capture(x.pixels,x.stride,l.crop);
                registered=true;
            }
            if (state.Form<VoxelCloud.FullAt || state.State==VoxelSession.Phase.Returning)
            {
                left.Sample(x.pixels,x.stride,l.crop);
                right.Sample(y.pixels,y.stride,r.crop);
            }
            if (state.Form>=VoxelCloud.FullAt-.25f)
            {
                if (!a.Sample(x.pixels,x.stride,l.crop) || !b.Sample(y.pixels,y.stride,r.crop)) return;
                a.Upload(); b.Upload();
                fill.SetTexture("_Left",a.Map);
                fill.SetTexture("_Right",b.Map);
            }
            patch.transform.SetPositionAndRotation((l.centre+r.centre)*.5f,
                Quaternion.LookRotation(Vector3.Cross(across,up),up));
            patch.transform.localScale=new Vector3(across.magnitude,up.magnitude,1);
            lastPair=at;
        }

        void LateUpdate()
        {
            if (!Active) return;
            if (!stereo.InteractionReady || stereo.IsHeld || !stereo.transport.IsConnected)
            {
                Restore();
                return;
            }
            bool fresh=Time.realtimeSinceStartup-lastPair<.15f;
            state.Tick(Time.unscaledTime,Time.unscaledDeltaTime,fresh);
            if (!Active) { Restore(); return; }
            if (!fresh)
            {
                cloud.Hide();
                patch.enabled=false;
                Status="PIXEL / Show blue casing";
                return;
            }
            cloud.Draw(state,stereo.CurrentBottom,stereo.RegisteredHeight,facing);
            cloud.DrawPatch(state,patch,surface,fill,left.Map,right.Map);
            Status=state.State switch {
                VoxelSession.Phase.Solid => "PIXEL / Open palm to scatter",
                VoxelSession.Phase.Flow => "PIXEL / Fist to regroup - thumb down to clear",
                VoxelSession.Phase.Returning => "PIXEL / Reassembling",
                _ => "PIXEL / Building cubes"
            };
        }

        void Restore()
        {
            if (manager && manager.VoxelActive)
            {
                manager.VoxelActive=false;
                if (stereo) stereo.showDetectionOverlay=overlay;
            }
            if (Active) state.Reset();
            if (patch) patch.enabled=false;
            cloud?.Hide();
            Status=null;
        }

        void OnDisable() => Restore();
        void OnDestroy()
        {
            if (input && input.VoxelInput==Hand) input.VoxelInput=null;
            if (capture) capture.ReadPair-=Read;
            if (patch) Destroy(patch.gameObject);
            if (surface) Destroy(surface);
            if (fill) Destroy(fill);
            left.Dispose(); right.Dispose(); a.Dispose(); b.Dispose();
            cloud?.Dispose();
        }
    }
}
