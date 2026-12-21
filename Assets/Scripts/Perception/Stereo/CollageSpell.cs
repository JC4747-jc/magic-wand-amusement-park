using MagicMR;
using UnityEngine;

namespace Perception
{
    // The peel and the transition between artworks are independent. A switch
    // keeps the current sheet registered, even if it is still being revealed.
    public sealed class CollageSession
    {
        public enum Mode { Off, Print, Remix, Removing }
        public Mode Current { get; private set; }
        public bool Active => Current != Mode.Off;
        public readonly RiotSequence Sequence = new();
        public float Mix { get; private set; }
        public float Clock { get; private set; }
        uint run;

        public bool Cycle()
        {
            switch (Current)
            {
                case Mode.Off:
                    Sequence.StartRun(run++);
                    Sequence.Show();
                    Current=Mode.Print;
                    break;
                case Mode.Print:
                    Current=Mode.Remix;
                    break;
                case Mode.Remix:
                    Current=Mode.Print;
                    break;
                default: return false;
            }
            return true;
        }

        public bool Dismiss()
        {
            if (!Sequence.Peel()) return false;
            Current=Mode.Removing;
            return true;
        }

        public void Tick(float dt, bool fresh)
        {
            if (!Active || (!fresh && Current != Mode.Removing)) return;
            Sequence.Advance(dt);
            if (Current==Mode.Removing)
            {
                if (Sequence.Progress<=0) Reset();
                return;
            }
            Mix=Mathf.MoveTowards(Mix, Current==Mode.Remix ? 1 : 0, dt/.32f);
            if (Current==Mode.Remix) Clock+=dt;
        }

        public void Reset()
        {
            Current=Mode.Off;
            Mix=Clock=0;
            Sequence.StartRun(run);
        }
    }

    [DefaultExecutionOrder(910)]
    public sealed class CollageSpell : MonoBehaviour
    {
        public Shader paper;
        public Texture2D plate, atlas;
        readonly CollageSession session=new();
        StereoYoloLocator stereo;
        PicoStereoCapture capture;
        TabletopGestureRecognizer input;
        GestureManager manager;
        RiotSurface surface;

        public bool Active => session.Active;
        public bool Visible => surface!=null && surface.Visible;
        public string Status => !Visible ? "COLLAGE / Show blue casing - thumb down to clear" :
            session.Current==CollageSession.Mode.Remix ? "REMIX / V for print - thumb down to clear" :
            "PRINT / V for remix - thumb down to clear";

        void Start()
        {
            stereo=GetComponent<StereoYoloLocator>();
            capture=GetComponent<PicoStereoCapture>();
            manager=GestureManager.Instance;
            input=FindFirstObjectByType<TabletopGestureRecognizer>();
            if (!stereo || !capture || !manager || manager.PresentEdit!=null ||
                !input || !paper || !plate || !atlas) { enabled=false; return; }
            input.CollageInput=Cast;
        }

        void OnEnable()
        {
            if (input) input.CollageInput=Cast;
        }

        void Cast(Vector3 source)
        {
            if (!manager.CanCastCollage || !stereo.InteractionReady || stereo.IsHeld ||
                stereo.IsDismissing || session.Current==CollageSession.Mode.Removing) return;
            manager.Launch(SpellKind.Collage,stereo,source,Apply);
        }

        bool Apply()
        {
            if (!this || !isActiveAndEnabled || !stereo || !stereo.InteractionReady || stereo.IsHeld ||
                stereo.IsDismissing || !manager || manager.IceActive || manager.VoxelActive) return false;
            if (!Active)
            {
                surface ??= new RiotSurface(stereo,paper,plate,atlas);
                stereo.lighter.GetComponent<RealityEditor>()?.ClearTransformation(clearSpell:false);
                capture.ReadPair+=surface.Read;
                manager.CollageActive=true;
            }
            return session.Cycle();
        }

        public bool Dismiss() => session.Dismiss();

        void LateUpdate()
        {
            if (!Active) return;
            if (!stereo || !stereo.InteractionReady || !stereo.transport || !stereo.transport.IsConnected ||
                !manager || manager.IceActive || manager.VoxelActive)
            {
                StopCollage();
                return;
            }
            bool visible=Visible;
            bool fresh=surface.Fresh;
            session.Tick(Time.unscaledDeltaTime,fresh);
            if (!Active) { StopCollage(); return; }
            surface.Draw(session.Sequence,session.Mix,session.Clock,fresh);
            // Never leave an empty target when the two eye fits disagree.
            if (visible!=Visible) stereo.RefreshModelVisibility();
        }

        public void StopCollage()
        {
            if (surface!=null)
            {
                if (capture) capture.ReadPair-=surface.Read;
                surface.Hide();
            }
            session.Reset();
            if (manager) manager.CollageActive=false;
            if (stereo && stereo.isActiveAndEnabled) stereo.RefreshModelVisibility();
        }

        void OnDisable()
        {
            if (input && input.CollageInput==Cast) input.CollageInput=null;
            if (Active) StopCollage();
        }

        void OnDestroy() => surface?.Dispose();
    }
}
