using Unity.XR.PXR;
using UnityEngine;

namespace Perception
{
    // One stereo sheet and one pair of masks shared by both kinds of print.
    // The owner determines how gestures and model visibility are handled.
    public sealed class RiotSurface : System.IDisposable
    {
        readonly StereoYoloLocator stereo;
        readonly RiotStencil left=new(), right=new();
        readonly MeshRenderer sheet;
        readonly Material ink;
        readonly Texture2D plate, atlas;
        float lastPair=-100, nextRead;
        bool usingPlate;
        public bool Visible => sheet && sheet.enabled;
        public bool Fresh => Time.realtimeSinceStartup-lastPair<.135f &&
            stereo && stereo.transport && stereo.transport.IsConnected;

        public RiotSurface(StereoYoloLocator stereo, Shader paper, Texture2D plate, Texture2D atlas)
        {
            this.stereo=stereo;
            this.plate=plate;
            this.atlas=atlas;
            ink=new Material(paper);
            if (plate) ink.SetTexture("_Still",plate);
            var quad=GameObject.CreatePrimitive(PrimitiveType.Quad);
            quad.name="Riot / stereo print";
            Release(quad.GetComponent<Collider>());
            sheet=quad.GetComponent<MeshRenderer>();
            sheet.sharedMaterial=ink;
            sheet.enabled=false;
            SelectPlate(plate!=null);
        }

        void SelectPlate(bool fixedArt)
        {
            usingPlate=fixedArt;
            if (fixedArt) ink.EnableKeyword("RIOT_STATIC");
            else ink.DisableKeyword("RIOT_STATIC");
            ink.SetTexture("_Print",fixedArt ? plate : atlas);
            ink.SetVector("_Motion",new Vector4(0,0,0,1));
        }

        public void Hide()
        {
            nextRead=0;
            lastPair=-100;
            if (sheet) sheet.enabled=false;
        }

        public void Draw(RiotSequence sequence, float mix, float clock, bool fresh)
        {
            sheet.enabled=sequence.Progress>0 && fresh;
            if (!sheet.enabled) return;
            if (usingPlate!=(mix<=0)) SelectPlate(mix<=0);
            if (usingPlate) ink.SetFloat("_Progress",sequence.Progress);
            else
            {
                ink.SetFloat("_Remix",mix);
                sequence.Draw(ink,clock,sequence.Progress);
            }
        }

        public void Read(StereoPairBuffer.Eye a,StereoPairBuffer.Eye b,
            XrCameraIntrinsics ka,XrCameraExtrinsics ea,XrCameraIntrinsics kb,XrCameraExtrinsics eb)
        {
            if(!stereo.InteractionReady ||
               Time.unscaledTime<nextRead) return;
            nextRead=Time.unscaledTime+.023f;
            if(!stereo.TryGetCapturePose(a.timestamp,out var head,out float at) ||
               !RiotStencil.Locate(stereo,a,ka,ea,head,left,out var l) || !RiotStencil.Locate(stereo,b,kb,eb,head,right,out var r)) return;
            // Reject inconsistent stereo matches rather than leaving a second
            // print over a detached blue background patch.
            if(Vector3.Distance(l.centre,r.centre)>.25f*stereo.RegisteredHeight ||
               Vector3.Dot(l.down.normalized,r.down.normalized)<.955f) return;
            left.Sample(a.pixels,a.stride,l.crop);
            right.Sample(b.pixels,b.stride,r.crop);
            Vector3 across=(l.across+r.across)*.5f, up=-(l.down+r.down)*.5f;
            Quaternion rotation=Quaternion.LookRotation(Vector3.Cross(across,up),up);
            float blend=Time.realtimeSinceStartup-lastPair<.12f ? .49f : 1f;
            Align(left.Map,right.Map,(l.centre+r.centre)*.5f,rotation,
                new Vector3(across.magnitude,up.magnitude,1),blend);
            lastPair=at;
        }

        public void Align(Texture a,Texture b,Vector3 centre,Quaternion rotation,Vector3 size,float blend=1)
        {
            ink.SetTexture("_Left",a);
            ink.SetTexture("_Right",b);
            Transform target=sheet.transform;
            target.SetPositionAndRotation(centre,Quaternion.Slerp(target.rotation,rotation,blend));
            target.localScale=Vector3.Lerp(target.localScale,size,blend);
        }

        static void Release(Object obj)
        {
            if (Application.isPlaying) Object.Destroy(obj);
            else Object.DestroyImmediate(obj);
        }

        public void Dispose()
        {
            if (sheet) Release(sheet.gameObject);
            if (ink) Release(ink);
            left.Dispose();
            right.Dispose();
        }
    }
}
