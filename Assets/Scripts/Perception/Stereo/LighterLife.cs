using MagicMR;
using Unity.XR.PXR;
using UnityEngine;

namespace Perception
{
    [DefaultExecutionOrder(960)]
    public sealed class LighterLife : MonoBehaviour
    {
        StereoYoloLocator stereo;
        PicoStereoCapture capture;
        RealityEditor target;
        readonly LifeCasing casing = new();
        readonly LighterLifeMotion motion = new();
        LighterLifeMesh rig;
        Vector2 offset, correction;
        float tilt, lastFit = -100, nextFit;
        bool visible;
        public bool Active => isActiveAndEnabled && target && target.PhysicalLife &&
            target.ActiveDimension == EditDimension.Agency && stereo && stereo.InteractionReady;
        public string Status => visible ? "LIFE / " + motion.State : "LIFE / Show the blue casing";

        void Start()
        {
            stereo = GetComponent<StereoYoloLocator>();
            capture = GetComponent<PicoStereoCapture>();
            if (!stereo || !capture || !stereo.lighter ||
                (GestureManager.Instance && GestureManager.Instance.PresentEdit != null)) return;
            target = stereo.lighter.GetComponent<RealityEditor>();
            if (!target) return;
            target.PhysicalLife = true;
            capture.ReadPair += Read;
        }

        void OnEnable()
        {
            if (target) target.PhysicalLife = true;
        }

        void OnDisable()
        {
            Hide();
            if (!target) return;
            if (target.ActiveDimension == EditDimension.Agency) target.ResetTarget();
            target.PhysicalLife = false;
        }

        void OnDestroy()
        {
            if (capture) capture.ReadPair -= Read;
            rig?.Dispose();
        }

        void Hide()
        {
            if (rig != null && rig.Renderer) rig.Renderer.enabled = false;
            visible = false;
            tilt = nextFit = 0;
            lastFit = -100;
            offset = correction = Vector2.zero;
            motion.Reset();
        }

        static Quaternion Facing(Vector3 centre, Vector3 eye)
        {
            var forward = Vector3.ProjectOnPlane(centre - eye, Vector3.up);
            return forward.sqrMagnitude > .0001f ? Quaternion.LookRotation(forward) : Quaternion.identity;
        }

        void Read(StereoPairBuffer.Eye a, StereoPairBuffer.Eye b, XrCameraIntrinsics ka,
            XrCameraExtrinsics ea, XrCameraIntrinsics kb, XrCameraExtrinsics eb)
        {
            if (!Active || Time.unscaledTime < nextFit) return;
            nextFit = Time.unscaledTime + .033f;
            if (!stereo.TryGetCapturePose(a.timestamp, out var head, out float at)) return;
            float h = stereo.RegisteredHeight;
            Vector3 centre = stereo.CurrentBottom + Vector3.up * (.5f * h);
            Vector3 right = Facing(centre, head.position) * Vector3.right;
            if (!casing.Observe(a, ka, ea, head, centre, right, h, out float l, out var x) ||
                !casing.Observe(b, kb, eb, head, centre, right, h, out float r, out var y) ||
                Mathf.Abs(l - r) > 10 || (x - y).sqrMagnitude > .12f * .12f) return;
            tilt = (l + r) * .5f;
            offset = Vector2.ClampMagnitude((x + y) * .5f, .22f);
            lastFit = at;
        }

        void LateUpdate()
        {
            if (!Active || !stereo.trackedCamera || !stereo.transport || !stereo.transport.IsConnected)
            {
                if (visible || lastFit > -100) Hide();
                return;
            }
            bool fit = Time.realtimeSinceStartup - lastFit < .22f;
            if (!fit && !stereo.RecentLifePosition && !stereo.IsHeld)
            {
                if (visible) Hide();
                return;
            }
            rig ??= new LighterLifeMesh();
            float h = stereo.RegisteredHeight, dt = Time.unscaledDeltaTime;
            if (h <= .001f) { Hide(); return; }
            // The measured base moves with the anchor. The locked base is
            // fixed at summon time and is the reference plane for a pickup.
            Vector3 bottom = stereo.CurrentBottom;
            Vector3 centre = bottom + Vector3.up * (.5f * h);
            Quaternion facing = Facing(centre, stereo.trackedCamera.position);
            correction = Vector2.Lerp(correction, fit ? offset : Vector2.zero, 1 - Mathf.Exp(-dt * 19));
            centre += facing * new Vector3(correction.x, correction.y, 0) * h;
            motion.Step(bottom, stereo.RegisteredBottom.y, fit ? tilt : 0, dt);
            rig.Draw(motion, centre, facing, h, stereo.RegisteredWidth);
            rig.Renderer.enabled = visible = true;
        }
    }
}
