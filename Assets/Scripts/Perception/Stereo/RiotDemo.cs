using MagicMR;
using Unity.XR.PXR;
using UnityEngine;
using UnityEngine.UI;

namespace Perception
{
    // Installed only in the collage APK. Use the registered depth for scale,
    // the current RGB pair for the contour, and the head pose at exposure time.
    [DefaultExecutionOrder(910)]
    public sealed class RiotDemo : MonoBehaviour
    {
        public Shader paper;
        public Texture2D printPlate;
        public bool staticPrint;
        TabletopGestureRecognizer recognizer;
        RiotSurface surface;
        StereoYoloLocator stereo;
        PicoStereoCapture capture;
        GestureManager gestures;
        Text label;
        Renderer[] oldModel;
        readonly RiotSequence sequence=new RiotSequence();
        uint run;

        void Start()
        {
            stereo=GetComponent<StereoYoloLocator>();
            capture=GetComponent<PicoStereoCapture>();
            oldModel=stereo.lighter.GetComponentsInChildren<Renderer>(true);
            gestures=GestureManager.Instance;
            recognizer=FindFirstObjectByType<TabletopGestureRecognizer>();
            recognizer.VictoryOnly=new VictoryGesture();
            gestures.SetEnabledDimensions(EnabledDimensions.Appearance);
            gestures.PresentEdit=Cast;
            stereo.DismissPresentation=sequence.Peel;
            label=stereo.debugText;
            stereo.debugText=null;
            if(label)
            {
                var panel=label.transform.parent.GetComponent<RectTransform>();
                panel.sizeDelta=new Vector2(470,92);
                panel.localPosition=new Vector3(-.37f,.23f,1.2f);
                label.rectTransform.sizeDelta=new Vector2(446,80);
                label.alignment=TextAnchor.MiddleLeft;
            }
            surface=new RiotSurface(stereo,paper,staticPrint?printPlate:null,staticPrint?null:printPlate);
            capture.ReadPair+=Read;
        }

        void Cast(EditDimension dimension,Vector3 hand,bool hasHand)
        {
            if(dimension!=EditDimension.Appearance || !stereo.InteractionReady) return;
            if (sequence.Show()) Debug.Log("[Riot] Victory. Print on");
        }

        void LateUpdate()
        {
            // Registration is automatic in this build. Never draw the existing
            // 3D lighter over the original before or after the peel.
            if(stereo.CanSummon) stereo.TrySummon();
            foreach(var r in oldModel) if(r) r.forceRenderingOff=true;
            if(!stereo.InteractionReady)
            {
                if(sequence.Active || sequence.Elapsed>0) sequence.StartRun(++run);
                surface.Hide();
            }
            bool fresh=surface.Fresh;
            // Wait for actual visible pixels before revealing the first cut.
            if(fresh || !sequence.Active) sequence.Advance(Time.deltaTime);
            surface.Draw(sequence,staticPrint?0:1,Mathf.Max(0,sequence.Elapsed-RiotSequence.PeelSeconds),fresh);
            if(label)
                label.text=!stereo.transport.IsConnected ? "RIOT  /  Waiting for PC on 5005" :
                    !stereo.InteractionReady ? "RIOT  /  Hold blue lighter upright" :
                    stereo.IsDismissing ? "RIOT  /  Removing print" :
                    recognizer.DismissPending ? "RIOT  /  "+recognizer.Feedback :
                    !sequence.Active ? "RIOT  /  Ready\nHold right V near lighter (0.35 s)" :
                    fresh ? "RIOT  /  "+(staticPrint?"Printed":"Remix")+"\nRight thumb down to remove (0.5 s)" :
                    "RIOT  /  Show the blue casing";
        }

        void Read(StereoPairBuffer.Eye a,StereoPairBuffer.Eye b,
            XrCameraIntrinsics ka,XrCameraExtrinsics ea,XrCameraIntrinsics kb,XrCameraExtrinsics eb)
        {
            if (isActiveAndEnabled && (sequence.Active || sequence.Progress>0)) surface.Read(a,b,ka,ea,kb,eb);
        }

        void OnDestroy()
        {
            if(stereo && stereo.DismissPresentation==sequence.Peel) stereo.DismissPresentation=null;
            if(capture) capture.ReadPair-=Read;
            if(recognizer) recognizer.VictoryOnly=null;
            if(gestures) gestures.PresentEdit=null;
            surface?.Dispose();
        }
    }
}
