using UnityEngine;
#if XR_HANDS_1_1_OR_NEWER
using UnityEngine.XR.Hands;
#endif

namespace MagicMR
{
    public sealed class TabletopGestureRecognizer : HandGestureDetectorBase
    {
        readonly TabletopGestureRules rules = new TabletopGestureRules();
        public VictoryGesture VictoryOnly { get; set; }
        readonly VictoryGesture collage = new();
        public System.Action<Vector3> CollageInput { get; set; }
        public System.Action<TabletopGestureRules.Sample> IceInput { get; set; }
        public System.Action<TabletopGestureRules.Sample> VoxelInput { get; set; }
        bool releaseFist;
        readonly GestureReachWindow reach = new GestureReachWindow();
        readonly TabletopSummonGesture summon = new TabletopSummonGesture();
        readonly TabletopDismissGesture dismiss = new();
        TabletopInteractionBase tabletop;
        float sampledAt = -100;
        float nextDiagnostic;
        string feedback = "Show right hand";
        RightHandSpellVfx spellVfx;
        RightHandSpellVfx SpellVfx => spellVfx != null ? spellVfx :
            (spellVfx = RightHandSpellVfx.GetOrCreate(GestureManager.Instance != null ? GestureManager.Instance.gameObject : gameObject));
        public float TargetDistance { get; private set; }
        public Vector3 QueryPosition { get; private set; }
        public bool HasFreshHand => Time.unscaledTime - sampledAt <= .15f;
        public bool CanReach => HasFreshHand && reach.Allowed && !dismiss.Reserved &&
            (tabletop == null || !tabletop.IsDismissing);
        public bool DismissPending => dismiss.Reserved;
        float visionHoldUntil;
        public bool HoldVisualFollowing => Time.unscaledTime < visionHoldUntil;
        public string Feedback => HasFreshHand ? feedback : "Show right hand to headset";
        public string ReachFeedback => dismiss.Reserved || (tabletop && tabletop.IsDismissing) ? feedback : HasFreshHand ?
            tabletop != null && !tabletop.InteractionReady ? "Right thumbs-up within 60 cm" :
            $"Hand: {TargetDistance * 100:F0} cm / enter 25 cm" + (CanReach ? " [IN RANGE]" : " [MOVE CLOSER]") : "Hand: not tracked";

        public void ResetRecognition()
        {
            rules.Reset(); reach.Reset(); summon.CancelDwell(); dismiss.Interrupt();
            VictoryOnly?.CancelHold();
            collage.CancelHold();
            sampledAt = -100;
            if (spellVfx) spellVfx.StopPreview();
        }
        public void ResetSummoning()
        {
            ResetRecognition(); dismiss.Reset(); summon.Reset(); collage.Reset(); visionHoldUntil = 0; releaseFist=false;
            if (GestureManager.Instance) GestureManager.Instance.CancelFlight();
            if (spellVfx) spellVfx.Clear();
        }
        void OnApplicationPause(bool paused) { if (paused) ResetRecognition(); }

        bool FinishSummon()
        {
            if (!this || !isActiveAndEnabled || !tabletop || !tabletop.TrySummon())
            {
                summon.Reset();
                return false;
            }
            feedback = summon.AwaitingRelease ? "Summoned! Open hand to continue" : "Summoned!";
            Debug.Log("[TabletopGesture] Summon: right thumbs-up");
            return true;
        }
#if XR_HANDS_1_1_OR_NEWER
        protected override void OnDisable()
        {
            base.OnDisable();
            ResetSummoning();
        }

        protected override void OnUpdatedHands(XRHandSubsystem subsystem, XRHandSubsystem.UpdateSuccessFlags flags,
            XRHandSubsystem.UpdateType type)
        {
            if (tabletop == null) tabletop = FindFirstObjectByType<TabletopInteractionBase>();
            if (tabletop != null && tabletop.TargetLocated && NearTarget(subsystem.rightHand))
                visionHoldUntil = Time.unscaledTime + .45f;
            UpdateLeftGrip(subsystem.leftHand, (flags & XRHandSubsystem.UpdateSuccessFlags.LeftHandJoints) != 0,
                type == XRHandSubsystem.UpdateType.BeforeRender);
            // Casting state advances only once; BeforeRender updates position only.
            if (type != XRHandSubsystem.UpdateType.Dynamic) return;
            if ((flags & XRHandSubsystem.UpdateSuccessFlags.RightHandJoints) == 0)
            { ResetRecognition(); return; }
            ProcessHand(subsystem.rightHand);
        }
        protected override void ProcessHand(XRHand hand)
        {
            if (VictoryOnly != null && !CanReach) VictoryOnly.CancelHold();
            if (tabletop == null) tabletop = FindFirstObjectByType<TabletopInteractionBase>();
            if (!hand.isTracked || !Read(hand, XRHandJointID.Palm, out var palm) ||
                !Read(hand, XRHandJointID.IndexTip, out var index) || !Read(hand, XRHandJointID.ThumbTip, out var thumb) ||
                !Extension(hand, XRHandJointID.IndexProximal, XRHandJointID.IndexIntermediate, XRHandJointID.IndexDistal, XRHandJointID.IndexTip, out float i) ||
                !Extension(hand, XRHandJointID.MiddleProximal, XRHandJointID.MiddleIntermediate, XRHandJointID.MiddleDistal, XRHandJointID.MiddleTip, out float m) ||
                !Extension(hand, XRHandJointID.RingProximal, XRHandJointID.RingIntermediate, XRHandJointID.RingDistal, XRHandJointID.RingTip, out float r) ||
                !Extension(hand, XRHandJointID.LittleProximal, XRHandJointID.LittleIntermediate, XRHandJointID.LittleDistal, XRHandJointID.LittleTip, out float l))
            { ResetRecognition(); return; }
            sampledAt = Time.unscaledTime;
            if (tabletop == null || !tabletop.TargetLocated)
            { ResetSummoning(); feedback = "Keep real lighter visible and still"; return; }
            var manager = GestureManager.Instance;
            var root = Camera.main != null ? Camera.main.transform.parent : null;
            Vector3 worldPalm = root != null ? root.TransformPoint(palm) : palm;
            Vector3 worldIndex = root != null ? root.TransformPoint(index) : index;
            Vector3 worldThumb = root != null ? root.TransformPoint(thumb) : thumb;
            Vector3 pinch = (index + thumb) * .5f;
            Vector3 worldPinch = root != null ? root.TransformPoint(pinch) : pinch;
            QueryPosition = worldPalm;
            if (Vector3.Distance(worldIndex, tabletop.InteractionPosition) < Vector3.Distance(QueryPosition, tabletop.InteractionPosition)) QueryPosition = worldIndex;
            if (Vector3.Distance(worldPinch, tabletop.InteractionPosition) < Vector3.Distance(QueryPosition, tabletop.InteractionPosition)) QueryPosition = worldPinch;
            TargetDistance = Vector3.Distance(QueryPosition, tabletop.InteractionPosition);
            int extended = (i > .82f ? 1 : 0) + (m > .82f ? 1 : 0) + (r > .82f ? 1 : 0) + (l > .82f ? 1 : 0);
            bool openHand = extended >= 3 && Vector3.Distance(index, thumb) > .06f;
            // Continue sampling while a spell travels. Do not accept a second spell,
            // but count the open-hand release after the thumbs-up without extra dwell.
            if (manager && manager.InFlight)
            {
                if (openHand) collage.Reset();
                if (summon.AwaitingRelease) summon.BlockTransforms(!openHand, sampledAt);
                return;
            }
            if (!tabletop.InteractionReady)
            {
                rules.Reset(); reach.Reset(); dismiss.Reset();
                if (!Read(hand, XRHandJointID.ThumbProximal, out var thumbBase) ||
                    !Read(hand, XRHandJointID.ThumbDistal, out var thumbJoint))
                { ResetRecognition(); return; }
                if (summon.AwaitingRelease) summon.Reset(); // cancelled flight before registration
                bool thumbsUp = TabletopSummonGesture.IsThumbsUp(i, m, r, l,
                    root != null ? root.TransformPoint(thumbBase) : thumbBase,
                    root != null ? root.TransformPoint(thumbJoint) : thumbJoint, worldThumb, worldIndex);
                bool eligible = tabletop.CanSummon && Vector3.Distance(worldPalm, tabletop.InteractionPosition) <= .60f;
                if (summon.Step(eligible, thumbsUp, worldPalm, sampledAt))
                {
                    if (manager && manager.PresentEdit == null)
                    {
                        feedback = "Summoning";
                        manager.Launch(SpellKind.Summon, tabletop, worldThumb, FinishSummon);
                    }
                    else if (FinishSummon()) SpellVfx.Summon(worldThumb, tabletop.VisualPosition);
                    return;
                }
                else feedback = !tabletop.CanSummon ? "Locate lighter before summoning" :
                    !eligible ? "Move hand within 60 cm" :
                    !thumbsUp ? "Thumb up, curl four fingers" :
                    $"Thumbs-up - hold: {summon.Progress * 100:F0}%";
                SpellVfx.SummonPreview(worldThumb, summon.Progress, sampledAt);
                if (sampledAt >= nextDiagnostic)
                {
                    nextDiagnostic = sampledAt + 2f;
                    Debug.Log($"[TabletopThumb] pose={thumbsUp} eligible={eligible} extension={i:F2},{m:F2},{r:F2},{l:F2} " +
                        $"progress={summon.Progress:F2}");
                }
                return;
            }
            if (summon.BlockTransforms(!openHand, sampledAt))
            { rules.Reset(); reach.Reset(); feedback = "Summoned! Open hand to continue"; return; }
            var camera=Camera.main;
            var sample=new TabletopGestureRules.Sample {
                time=sampledAt, pinch=Vector3.Distance(index,thumb), index=worldIndex, palm=worldPalm,
                swipeAxis=camera ? camera.transform.right : Vector3.right,
                forward=camera ? Vector3.ProjectOnPlane(camera.transform.forward,Vector3.up).normalized : Vector3.forward
            };
            sample.Classify(i,m,r,l);
            // Dismissal is available outside the casting radius and takes priority
            // over ordinary fists, pixel recall, ice and the standalone demos.
            bool down = Read(hand, XRHandJointID.ThumbProximal, out var baseJoint) &&
                Read(hand, XRHandJointID.ThumbDistal, out var distal) &&
                TabletopDismissGesture.IsDown(i, m, r, l, root ? root.TransformPoint(baseJoint) : baseJoint,
                    root ? root.TransformPoint(distal) : distal, root ? root.TransformPoint(thumb) : thumb, worldIndex);
            var action = dismiss.Step(down, extended >= 2 || sample.pointing, sampledAt);
            if (action != TabletopDismissGesture.Result.Pass || tabletop.IsDismissing)
            {
                if (tabletop.IsDismissing && spellVfx) spellVfx.FollowReclaim(worldThumb);
                rules.Reset();
                reach.Reset();
                releaseFist = sample.fist;
                VictoryOnly?.CancelHold();
                collage.CancelHold();
                if (action == TabletopDismissGesture.Result.Fire)
                {
                    var previous = manager ? manager.CurrentSpell : SpellKind.None;
                    if (spellVfx) spellVfx.Clear();
                    bool cleared = tabletop.TryDismiss();
                    if (cleared)
                    {
                        VictoryOnly?.Reset();
                        collage.Reset();
                        if (previous != SpellKind.None)
                            SpellVfx.Reclaim(previous, tabletop.VisualPosition, worldThumb);
                    }
                    feedback = cleared ? "Effect cleared" : "No effect to clear";
                }
                else if (action == TabletopDismissGesture.Result.Holding)
                {
                    if (manager && manager.CurrentSpell != SpellKind.None)
                        SpellVfx.DismissPreview(worldThumb, dismiss.Progress, sampledAt);
                    feedback = $"Thumb down / clear {dismiss.Progress:P0}";
                }
                else feedback = tabletop.IsDismissing ? "Clearing effect" : "Release thumb to cast";
                return;
            }
            bool near=reach.Observe(true, TargetDistance, sampledAt);
            if (manager && (manager.VoxelActive || manager.IceActive))
            {
                collage.Reset();
                SpellVfx.Track(sample, worldThumb);
                if (manager.IceActive) ReadTips(hand, root, worldIndex);
                if (manager.VoxelActive) VoxelInput?.Invoke(sample);
                else IceInput?.Invoke(sample);
                releaseFist=sample.fist;
                return;
            }
            if (releaseFist)
            {
                releaseFist=sample.fist;
                return;
            }
            if (!near)
            {
                if (openHand) collage.Reset(); else collage.CancelHold();
                rules.Reset(); if (spellVfx) spellVfx.StopPreview();
                feedback = "Move hand closer to real lighter"; return;
            }
            if (VictoryOnly != null)
            {
                if (VictoryOnly.Step(sampledAt,i,m,r,l,sample.pinch))
                    GestureManager.Notify(EditDimension.Appearance,"tabletop_victory");
                return;
            }
            // V also satisfies the tolerant one-finger tap classifier. Reserve it
            // before tap motion is accumulated, including the opening sample.
            if (CollageInput != null && manager)
            {
                bool v = VictoryGesture.Matches(i,m,r,l,sample.pinch);
                bool waiting = collage.WaitingForOpen;
                bool ready = manager.CanCastCollage && !tabletop.IsHeld;
                bool cast = ready && collage.Step(sampledAt,i,m,r,l,sample.pinch);
                if (!ready) collage.CancelHold();
                if (v || waiting || manager.CollageActive)
                {
                    rules.Reset();
                    if (v && ready && !waiting)
                    {
                        var middle = Read(hand,XRHandJointID.MiddleTip,out var tip) ?
                            (root ? root.TransformPoint(tip) : tip) : worldIndex;
                        SpellVfx.CollagePreview(worldIndex,middle,cast ? 1 : collage.Progress,sampledAt);
                        if (cast) CollageInput((worldIndex+middle)*.5f);
                        feedback = cast ? "Collage cast" : $"V / collage {collage.Progress:P0}";
                    }
                    else
                    {
                        if (spellVfx) spellVfx.StopPreview();
                        feedback = collage.WaitingForOpen ? "Open hand before next V" : "V to switch / thumb down to clear";
                    }
                    return;
                }
            }
            bool available=manager && manager.CanStartTabletopSpell && !tabletop.IsHeld;
            sample.allowPixels=available && VoxelInput!=null && TargetDistance<=GestureReachWindow.EnterMeters;
            sample.allowIce=available && IceInput!=null;
            if (sample.allowIce && sample.open &&
                Read(hand,XRHandJointID.Wrist,out var wrist) &&
                Read(hand,XRHandJointID.IndexProximal,out var indexBase) &&
                Read(hand,XRHandJointID.LittleProximal,out var littleBase))
            {
                sample.palmDown=TabletopGestureRules.PalmFacesDown(
                    root ? root.TransformPoint(wrist) : wrist,
                    root ? root.TransformPoint(indexBase) : indexBase,
                    root ? root.TransformPoint(littleBase) : littleBase);
            }
            var dimension=rules.Step(sample);
            SpellVfx.Track(sample, worldThumb);
            if (sample.palmDown) ReadTips(hand, root, worldIndex);
            if (rules.Requested!=TabletopGestureRules.Special.None)
            {
                if (rules.Requested==TabletopGestureRules.Special.Pixels) VoxelInput(sample);
                else IceInput(sample);
                releaseFist=sample.fist;
                rules.Reset();
                return;
            }
            if (dimension == EditDimension.None && (!manager || manager.CanStartTabletopSpell))
                SpellVfx.Preview(sample, rules, tabletop.VisualPosition);
            feedback = rules.Status;
            if (sampledAt >= nextDiagnostic)
            {
                nextDiagnostic = sampledAt + 2f;
                Debug.Log($"[TabletopHand] distance={TargetDistance:F3} pinch={sample.pinch:F3} " +
                    $"extension={i:F2},{m:F2},{r:F2},{l:F2} fist={sample.fist} open={sample.open} point={sample.pointing} state={feedback}");
            }
            if (dimension != EditDimension.None)
            {
                Debug.Log($"[TabletopGesture] {dimension} distance={TargetDistance:F3} extension={i:F2},{m:F2},{r:F2},{l:F2}");
                GestureManager.Notify(dimension, "tabletop_" + dimension);
            }
        }
        void ReadTips(XRHand hand, Transform root, Vector3 fallback)
        {
            Vector3 Tip(XRHandJointID id) => Read(hand, id, out var tip) ?
                (root ? root.TransformPoint(tip) : tip) : fallback;
            SpellVfx.SetTips(Tip(XRHandJointID.MiddleTip), Tip(XRHandJointID.RingTip), Tip(XRHandJointID.LittleTip));
        }
        static bool Read(XRHand hand, XRHandJointID id, out Vector3 p)
        { bool valid = hand.GetJoint(id).TryGetPose(out var pose); p = pose.position; return valid; }
        void UpdateLeftGrip(XRHand hand, bool jointsFresh, bool beforeRender)
        {
            if (tabletop == null) return;
            if (!jointsFresh || !hand.isTracked || !hand.GetJoint(XRHandJointID.Palm).TryGetPose(out var palm))
            {
                if(!beforeRender)tabletop.UpdateGripContact(false,default,default,Time.realtimeSinceStartup);
                tabletop.UpdatePinchHand(false,default,false,false,Vector3.zero,Time.realtimeSinceStartup,beforeRender); return;
            }
            var root = Camera.main != null ? Camera.main.transform.parent : null;
            var worldPalm = new Pose(root != null ? root.TransformPoint(palm.position) : palm.position,
                root != null ? root.rotation*palm.rotation : palm.rotation);
            bool indexValid=Read(hand,XRHandJointID.IndexTip,out var index);
            bool thumbValid=Read(hand,XRHandJointID.ThumbTip,out var thumb);
            bool tipsValid=indexValid&&thumbValid;
            Vector3 pinch=(index+thumb)*.5f;
            if(root!=null)pinch=root.TransformPoint(pinch);
            if(!beforeRender)tabletop.UpdateGripContact(tipsValid,root!=null?root.TransformPoint(thumb):thumb,
                root!=null?root.TransformPoint(index):index,Time.realtimeSinceStartup);
            bool closed=tipsValid&&Vector3.Distance(index,thumb)<(tabletop.HasGripCandidate?.07f:.055f);
            tabletop.UpdatePinchHand(true,worldPalm,tipsValid,closed,pinch,Time.realtimeSinceStartup,beforeRender);
        }
        bool NearTarget(XRHand hand)
        {
            if (!hand.isTracked) return false;
            var root = Camera.main != null ? Camera.main.transform.parent : null;
            return NearJoint(hand, XRHandJointID.Palm, root) ||
                NearJoint(hand, XRHandJointID.Wrist, root) || NearJoint(hand, XRHandJointID.MiddleTip, root) ||
                NearJoint(hand, XRHandJointID.RingTip, root) || NearJoint(hand, XRHandJointID.LittleTip, root) ||
                NearJoint(hand, XRHandJointID.IndexTip, root) || NearJoint(hand, XRHandJointID.ThumbTip, root);
        }
        bool NearJoint(XRHand hand, XRHandJointID id, Transform root)
        {
            if (!Read(hand, id, out var point)) return false;
            var world=root != null ? root.TransformPoint(point) : point;
            return Vector3.Distance(world, tabletop.InteractionPosition) < .18f || Vector3.Distance(world, tabletop.VisualPosition)<.18f;
        }
        static bool Extension(XRHand hand, XRHandJointID a, XRHandJointID b, XRHandJointID c, XRHandJointID d, out float value)
        {
            value = 0;
            if (!Read(hand,a,out var p0) || !Read(hand,b,out var p1) || !Read(hand,c,out var p2) || !Read(hand,d,out var p3)) return false;
            float length = Vector3.Distance(p0,p1) + Vector3.Distance(p1,p2) + Vector3.Distance(p2,p3);
            if (length < .01f) return false;
            value = Vector3.Distance(p0,p3) / length; return true;
        }
#else
        protected override void ProcessHand(object hand) { }
#endif
    }
}
