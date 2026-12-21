using MagicMR;
using Unity.XR.PXR;
using UnityEngine;

namespace Perception
{
    [DefaultExecutionOrder(950)]
    public sealed class IceSpell : MonoBehaviour
    {
        StereoYoloLocator stereo;
        PicoStereoCapture capture;
        TabletopGestureRecognizer input;
        GestureManager manager;
        readonly RiotStencil left = new(), right = new();
        readonly BackgroundPatch a = new(), b = new();
        IceBlock block;
        MeshRenderer patch;
        Material fill, frost;
        readonly SwipeGestureDetector swipe=new();
        Vector3 strike;
        float began, brokenAt, lastPair, nextPair, lastFill, age, radius;
        bool broken, overlay;
        float meltAt=-1, meltFrom;
        public bool Active { get; private set; }
        public string Status { get; private set; }

        void Start()
        {
            manager = GestureManager.Instance;
            capture = GetComponent<PicoStereoCapture>();
            stereo = GetComponent<StereoYoloLocator>();
            input = FindFirstObjectByType<TabletopGestureRecognizer>();
            // Scene-local Riot and Prism presentations own their own gesture routes.
            if (!manager || manager.PresentEdit != null || !capture || !input) return;
            input.IceInput = Hand;
            capture.ReadPair += Read;
        }

        void Hand(TabletopGestureRules.Sample sample)
        {
            if (!isActiveAndEnabled || manager.VoxelActive || stereo.IsHeld) return;
            if (!Active)
            {
                manager.Launch(SpellKind.Freeze, stereo, sample.palm, Freeze);
                return;
            }
            if (broken || meltAt>=0) return;
            bool ready = CanBreak && input.CanReach;
            if (ready) RightHandSpellVfx.GetOrCreate(manager.gameObject).IceReady(sample.open);
            if (!swipe.Step(sample,ready,out var direction)) return;
            strike=direction;
            manager.Launch(SpellKind.Shatter, stereo, sample.palm, Shatter, direction);
        }

        bool Freeze()
        {
            if (!this || !isActiveAndEnabled || manager.VoxelActive || stereo.IsHeld || Active) return false;
            if (block==null) CreateVisuals();
            stereo.lighter.GetComponent<RealityEditor>()?.ResetForSpell();
            overlay=stereo.showDetectionOverlay;
            stereo.showDetectionOverlay=false;
            began=Time.unscaledTime;
            swipe.Reset();
            strike=Vector3.zero;
            age=radius=0;
            lastPair=lastFill=-100;
            nextPair=0;
            Active=manager.IceActive=true;
            return true;
        }

        bool Shatter()
        {
            if (!this || !Active || broken || meltAt>=0 || !CanBreak || stereo.IsHeld) return false;
            broken=true;
            brokenAt=Time.unscaledTime;
            return true;
        }

        void CreateVisuals()
        {
            block=new IceBlock();
            var quad=GameObject.CreatePrimitive(PrimitiveType.Quad);
            quad.name="Ice / stereo background";
            Destroy(quad.GetComponent<Collider>());
            patch=quad.GetComponent<MeshRenderer>();
            patch.enabled=false;
            fill=new Material(Resources.Load<Shader>("IceBackground"));
            frost=new Material(Resources.Load<Shader>("IceFrost"));
        }

        bool Fresh => Time.realtimeSinceStartup-lastPair < .15f && stereo.transport.IsConnected;
        bool CanBreak => age>=IceBlock.SealedAt && Fresh && Time.realtimeSinceStartup-lastFill<.15f;
        public bool Dismiss()
        {
            if (!Active || meltAt>=0) return false;
            if (broken || !Fresh) Restore();
            else
            {
                meltAt=Time.unscaledTime;
                meltFrom=age;
                swipe.Reset();
            }
            return true;
        }

        void LateUpdate()
        {
            if (!Active)
            {
                Status=null;
                return;
            }
            float now=Time.unscaledTime;
            if (!stereo.InteractionReady || stereo.IsHeld || !stereo.transport.IsConnected ||
                (meltAt>=0 && !Fresh) || (broken && (now-brokenAt>=5 || !Fresh)) || (!broken && now-began>20))
            {
                Restore();
                return;
            }
            // Never advance a stale silhouette over the table. A short dropout pauses
            // growth; reacquisition uses current camera masks, not a cached photograph.
            if (age<IceBlock.SealedAt && !Fresh)
            {
                patch.enabled=false;
                block.Hide();
                Status="ICE / Show blue casing to freeze";
                return;
            }
            if (meltAt>=0)
            {
                float t=(now-meltAt)/DismissWave.Duration;
                if (t>=1 || !Fresh) { Restore(); return; }
                age=meltFrom*(1-Mathf.SmoothStep(0,1,t));
            }
            else age=Mathf.Min(IceBlock.SealedAt,age+Mathf.Min(.1f,Time.unscaledDeltaTime));
            patch.enabled=broken || age<IceBlock.SealedAt;
            if (patch.enabled)
            {
                var material=broken ? fill : frost;
                if (patch.sharedMaterial!=material) patch.sharedMaterial=material;
                if (!broken) IceBlock.DrawFrost(frost,left.Map,right.Map,age);
            }
            block.Draw(stereo.CurrentBottom,stereo.RegisteredHeight,age,broken ? now-brokenAt : -1,radius,strike);
            Status=meltAt>=0 ? "ICE / Thawing" :
                broken ? "ICE / Hidden visually - object still present" :
                age<IceBlock.BudsAt ? "ICE / Frost spreading" :
                age<IceBlock.MergeAt ? "ICE / Growing crystals" :
                age<IceBlock.SealedAt ? "ICE / Sealing" :
                !CanBreak ? "ICE / Show blue casing" :
                "ICE / Swipe left or right to shatter";
        }

        void Restore()
        {
            if (!Active) return;
            if (manager) manager.IceActive=false;
            if (stereo) stereo.showDetectionOverlay=overlay;
            Active=broken=false;
            meltAt=-1;
            patch.enabled=false;
            block.Hide();
            swipe.Reset();
            Status=null;
        }

        void Read(StereoPairBuffer.Eye x,StereoPairBuffer.Eye y,
            XrCameraIntrinsics kx,XrCameraExtrinsics ex,XrCameraIntrinsics ky,XrCameraExtrinsics ey)
        {
            if (!Active || Time.unscaledTime<nextPair) return;
            nextPair=Time.unscaledTime+.025f;
            if (!stereo.TryGetCapturePose(x.timestamp,out var head,out float at) ||
                !RiotStencil.Locate(stereo,x,kx,ex,head,left,out var l) ||
                !RiotStencil.Locate(stereo,y,ky,ey,head,right,out var r) ||
                Vector3.Distance(l.centre,r.centre)>.20f*stereo.RegisteredHeight ||
                Vector3.Dot(l.down.normalized,r.down.normalized)<.96f) return;
            Vector3 across=(l.across+r.across)*.5f, up=-(l.down+r.down)*.5f;
            if (age<IceBlock.SealedAt)
            {
                left.Sample(x.pixels,x.stride,l.crop);
                right.Sample(y.pixels,y.stride,r.crop);
                // Fit uses four casing widths per sheet. Lock the seed ring once
                // crystals appear so reflections cannot make the geometry breathe.
                if (age<IceBlock.BudsAt || radius==0)
                    radius=Mathf.Clamp(across.magnitude/(8*stereo.RegisteredHeight),.085f,.17f);
            }
            // Prime the background just before sealing, not during the entire growth.
            if (age>=IceBlock.SealedAt-.20f)
            {
                if (a.Sample(x.pixels,x.stride,l.crop) && b.Sample(y.pixels,y.stride,r.crop))
                {
                    a.Upload(); b.Upload();
                    fill.SetTexture("_Left",a.Map);
                    fill.SetTexture("_Right",b.Map);
                    lastFill=at;
                }
                else if (age>=IceBlock.SealedAt) return;
            }
            patch.transform.SetPositionAndRotation((l.centre+r.centre)*.5f,
                Quaternion.LookRotation(Vector3.Cross(across,up),up));
            patch.transform.localScale=new Vector3(across.magnitude,up.magnitude,1);
            lastPair=at;
        }

        void OnDisable() => Restore();
        void OnDestroy()
        {
            if (input && input.IceInput==Hand) input.IceInput=null;
            if (capture) capture.ReadPair-=Read;
            if (patch) Destroy(patch.gameObject);
            if (fill) Destroy(fill);
            if (frost) Destroy(frost);
            left.Dispose(); right.Dispose();
            block?.Dispose();
            a.Dispose(); b.Dispose();
        }
    }

    // Extend each scanline from the two margins of the fitted casing.
    public sealed class BackgroundPatch
    {
        const int W=96,H=128;
        readonly Color32[] pixels=new Color32[W*H];
        public Texture2D Map { get; private set; }
        public bool Sample(byte[] data,int stride,RiotStencil.Sheet s)
        {
            if (data==null || stride<2560 || data.Length<480*stride) return false;
            Color32 Read(Vector2 p)
            {
                int k=(479-(int)p.y)*stride+(int)p.x*4;
                return new Color32(data[k],data[k+1],data[k+2],255);
            }
            for(int j=0;j<H;j++)
            {
                float v=(j+.5f)/H;
                float edge=Mathf.Clamp01((.408f-Mathf.Abs(v-.5f))/.043f);
                if(edge<=0) continue;
                Vector2 p=s.Pixel(.27f,v), q=s.Pixel(.73f,v);
                if(!Inside(p) || !Inside(q)) return false;
                Color32 c=Read(p), d=Read(q);
                for(int i=0;i<W;i++)
                {
                    float u=(i+.5f)/W;
                    float alpha=edge*Mathf.Clamp01((.211f-Mathf.Abs(u-.5f))/.049f);
                    if(alpha<=0) continue;
                    var actual=Read(s.Pixel(u,v));
                    // Keep likely fingers in front of the reconstructed strip.
                    if(actual.r>actual.g+12 && actual.g>actual.b+7 && actual.r>65) alpha=0;
                    var color=Color32.Lerp(c,d,(u-.27f)/.46f);
                    color.a=(byte)(255*alpha);
                    pixels[j*W+i]=color;
                }
            }
            return true;
        }
        static bool Inside(Vector2 p) => p.x>=0 && p.x<640 && p.y>=0 && p.y<480;
        public void Upload()
        {
            if(!Map) Map=new Texture2D(W,H,TextureFormat.RGBA32,false) {wrapMode=TextureWrapMode.Clamp};
            Map.SetPixels32(pixels);
            Map.Apply(false);
        }
        public void Dispose() { if(Map) Object.Destroy(Map); }
    }
}
