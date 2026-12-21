using System;
using System.Collections.Generic;
using Unity.Profiling;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.XR;
using Unity.XR.PXR;

namespace Perception
{
    public enum LighterFollowMode { VisualAverage = 0, HybridGrip = 1 }
    // Keeps the exact stereo pair and capture pose until its PICF frame_id is answered.
    [DefaultExecutionOrder(-40)]
    public sealed class StereoYoloLocator : MagicMR.TabletopInteractionBase
    {
        public PicoYoloFrameSender sender;
        public DetectionManager detections;
        public TcpClient transport;
        public Transform trackedCamera;
        public Transform lighter;
        public Text debugText;
        public bool showDetectionOverlay = true;
        LighterDetectionOverlay detectionOverlay;
        [Tooltip("Display-only lead in milliseconds, limited to 2 mm. Zero disables prediction.")]
        [Range(0, 35)] public float predictionMs;
        [Tooltip("Shorten display smoothing by 5% during consistent motion only.")]
        public bool fasterMotionDisplay;
        internal float RenderTimeConstant => returningFromPreview ? .065f :
            fasterMotionDisplay && UsesVisualAverage && !previewSelected
                ? follow.MotionDisplayTimeConstant(Time.realtimeSinceStartup) : follow.RenderTimeConstant;
        const float MaxDisplayLead = .002f;
        internal void ShowPlacement()
        {
            if (detectionOverlay != null && detectionOverlay.enabled)
                detectionOverlay.Placement(InteractionPosition, TargetLocated);
        }
        public float maxResultAgeSeconds = 1.5f;
        [Tooltip("Bounded local evidence: at most 60 detected pairs and 6 empty pairs per launch. No pose server.")]
        public bool recordStereoDiagnostics;
        [Tooltip("Allow a consistent five-point cross to skip the four corners during visual following.")]
        public bool fastStereoCross;
        [Tooltip("Reject abrupt template jumps inconsistent with the last confirmed track.")]
        public bool guardLocalJumps;
        [Tooltip("Recheck short reversals and fast, aligned motion with extra stereo validation.")]
        public bool adaptiveLocalMotion;
        StereoFrameDiagnostics evidence;
        readonly StereoMeasurementCache measurements = new StereoMeasurementCache();
        static readonly ProfilerMarker OverlayMarker = new ProfilerMarker("Lighter.DebugOverlay");
        float nextTextAt, metricsSince, worstFrameMs;
        readonly float[] frameTimes = new float[1024];
        int sent, replies, applied, rendered, lastDepthCount, lastCacheHits, confirming;
        float maxAppliedAgeMs, sumAppliedAgeMs;
        F2GPoseClient poseClient;
        [Tooltip("Run JPEG and TCP on a worker and allow two matching stereo requests.")]
        public bool pipelineStereo;
        internal int CameraConfigHz { get; set; }
        readonly StereoRequestBuffer requests = new StereoRequestBuffer();
        int sendErrors, expiredRequests, rejectedReplies, peakPending, queued, directQueued, overlaySkipped;
        float jpegMs, writeMs;
        string pipelineStatus = "TX/RX/3D Hz: sampling";
        internal bool RetainsGray(byte[] buffer) => ReferenceEquals(left, buffer) || requests.Retains(buffer);
        bool HasCapacity => requests.Count < (pipelineStereo ? StereoRequestBuffer.Capacity : 1);
        public bool CanRequestFrame => isActiveAndEnabled && tracking && !paused && HasCapacity &&
            sender != null && sender.CanSendNow;
        int previewAttempts, previewSearches, previewMatches;
        float previewUntil, previewTime = float.NegativeInfinity;
        Vector3 previewPosition;
        readonly VisualFollowMetrics motion = new VisualFollowMetrics();
        bool previewSelected, returningFromPreview;
        readonly FollowClipControl clips = new FollowClipControl();
        long appliedStamp, appliedId, previewStamp, previewId;
        internal void RecordVisualStep(Vector3 before, Vector3 after, Vector3 target, float dt, float tau, Transform anchor)
        {
            if (motion.Active) motion.Displayed(before, after, previewSelected, Time.realtimeSinceStartup);
            clips.Active?.Record(new FollowClip.Display { kind = "display", at = Time.realtimeSinceStartup,
                stamp = previewSelected ? previewStamp : appliedStamp, id = previewSelected ? previewId : appliedId,
                preview = previewSelected, before = before, target = target, anchor = anchor.position, dt = dt, tau = tau });
        }
        // Only bridge a reply gap when the link is already busy. No extra
        // tracking work on the normal one-request-per-camera-frame path.
        internal bool NeedsPreviewPair => !HasCapacity && CanPreviewPair;
        bool CanPreviewPair => pipelineStereo && isActiveAndEnabled && UsesVisualAverage &&
            InteractionReady && requests.Count > 0 && state == "FOLLOWING_3D" && previewAttempts < 2 &&
            Time.realtimeSinceStartup - verifiedCaptureAt < .18f;
        internal Vector3 DisplayTarget(Vector3 confirmed)
            => DisplayTargetAt(confirmed, Time.realtimeSinceStartup);

        Vector3 DisplayTargetAt(Vector3 confirmed, float now)
        {
            previewSelected = false;
            returningFromPreview = false;
            // An older reply can change tracking state, but cannot revoke a
            // newer local exposure. Never extend the original 50 ms lifetime.
            if (pipelineStereo && InteractionReady && UsesVisualAverage && previewUntil > 0)
            {
                if (now < previewUntil && (state == "FOLLOWING_3D" || capturedAt < previewTime))
                {
                    previewSelected = true;
                    return state == "LOCAL_STEREO" ? Vector3.Lerp(confirmed, previewPosition, .8f) : previewPosition;
                }
                // No more preview point. Dampen only the return toward an older
                // measurement. AcceptReply clears this on an equal/newer exposure.
                returningFromPreview = capturedAt < previewTime && now < previewUntil + .04f;
            }
            if (state != "FOLLOWING_3D") return confirmed;
            if (predictionMs <= 0 || capturedAt != verifiedCaptureAt) return confirmed;
            // Slow input gives us less evidence of a stop. Taper the display
            // lead between 10 and 8 Hz without modifying measured positions.
            float strength = 1f - Mathf.InverseLerp(.10f, .125f, follow.SamplePeriod);
            if (strength <= 0) return confirmed;
            Vector3 offset = Vector3.ClampMagnitude(follow.Prediction(now, predictionMs * .001f), MaxDisplayLead) * strength;
            if (offset.sqrMagnitude > 0) recovery.leadFrames++;
            return confirmed + offset;
        }
        string detectionStatus = "waiting", depthStatus = "waiting", replyStatus = "waiting";
        float measurementLogAt, pairGapMs;
        long captureTimestampNs;
        [Tooltip("VisualAverage follows only YOLO + stereo measurements. HybridGrip enables left-hand continuation.")]
        public LighterFollowMode followMode = LighterFollowMode.VisualAverage;
        public bool UsesVisualAverage => followMode == LighterFollowMode.VisualAverage;
        public const float VisualAcquireConfidence = .5f;
        public const float VisualTrackingConfidence = .28f;
        ObjectDetectionEvent verifiedDetection;
        ObjectDetectionEvent pendingMoveBox;
        float pendingMoveAt = float.NegativeInfinity;
        Vector2 verifiedBoxVelocity;
        int associationExtra, associationExtraApplied, associationSkipped, associationChanged;
        long extraMatchFrame = -1, overlapFrame = -1;
        int overlapTried, overlapApplied, emptyReplies, localSearched, localMatched, localDepth, localApplied, edgeRejected;
        struct RecoveryMetrics
        {
            public int inactive, noAnchor, invalidPair, noTemplate, lowTexture, superseded, outOfOrder, expired, exhausted;
            public int extendedSearch, extendedApplied, travelRejected, followRejected;
            public int noOverlap, competing, ambiguous, missingDepth, travelConflict, resolved, resolvedApplied;
            public int duplicateChecks, duplicateNoDepth, duplicateConflict, duplicateConfirmed, duplicateApplied;
            public int leadFrames, bonusSearch, bonusApplied, distantSearch, distantApplied;
            public int adaptiveSearch, adaptiveApplied;
            public float maxGapMs;
        }
        RecoveryMetrics recovery;
        long resolvedFrame = -1, duplicateFrame = -1;
        const float DuplicateMinIoU = .92f;
        const float DuplicateMaxSeparation = .015f; // metres between two same-frame estimates
        float lastFollowUpdate = -1;
        readonly ShortVisualTrack localTrack = new ShortVisualTrack();
        static readonly ProfilerMarker LocalMarker = new ProfilerMarker("Lighter.LocalSearch");

        internal void RecordAssociation(int original, int current)
        {
            if (original < 0)
            {
                associationExtra++;
                extraMatchFrame = pendingId;
            }
            else if (current != original) associationChanged++;
        }

        internal bool TryRecoverOverlap(ObjectDetectionEvent reference, IReadOnlyList<ObjectDetectionEvent> candidates,
            int original, float dynamicScore, float minScore)
        {
            associationSkipped++;
            var decision = VisualBoxMatching.EvaluateOverlap(reference, candidates, original, dynamicScore, minScore);
            switch (decision)
            {
                case VisualBoxMatching.OverlapDecision.NoOverlap: recovery.noOverlap++; return false;
                case VisualBoxMatching.OverlapDecision.Ambiguous: recovery.ambiguous++; return false;
                case VisualBoxMatching.OverlapDecision.Competing:
                case VisualBoxMatching.OverlapDecision.CheckStereo:
                    bool competing = decision == VisualBoxMatching.OverlapDecision.Competing;
                    if (competing) recovery.competing++;
                    // Find rejected a tie only if the best score met the threshold.
                    // A one-pixel difference can change the overlap decision as
                    // the target moves. Check for the same pair on both paths.
                    if (dynamicScore >= minScore && candidates.Count == 2 &&
                        IoUCenterMatching.IoU(candidates[0], candidates[1]) >= DuplicateMinIoU)
                    {
                        if (!ConfirmDuplicate(candidates[original], candidates[1 - original])) return false;
                        duplicateFrame = pendingId;
                        break;
                    }
                    if (competing) return false;
                    // Neither a missing depth nor a higher confidence is evidence
                    // against the other candidate. Use the same pair as TryLocate.
                    if (!TryStereoPoint(candidates[original], out var selected) ||
                        !TryStereoPoint(candidates[1 - original], out var other))
                    { recovery.missingDepth++; return false; }
                    if (!WithinVerifiedTravel(selected) ||
                        !(Vector3.Distance(other, verifiedPosition) > VerifiedTravelLimit + .04f))
                    { recovery.travelConflict++; return false; }
                    recovery.resolved++;
                    resolvedFrame = pendingId;
                    break;
                case VisualBoxMatching.OverlapDecision.Recover: break;
                default: return false;
            }
            overlapTried++;
            overlapFrame = pendingId;
            return true;
        }

        bool ConfirmDuplicate(ObjectDetectionEvent first, ObjectDetectionEvent second)
        {
            recovery.duplicateChecks++;
            if (!TryStereoPoint(first, out var a) || !TryStereoPoint(second, out var b))
            { recovery.duplicateNoDepth++; return false; }
            if (!WithinVerifiedTravel(a) || !WithinVerifiedTravel(b) ||
                Vector3.Distance(a, b) > DuplicateMaxSeparation)
            { recovery.duplicateConflict++; return false; }
            recovery.duplicateConfirmed++;
            return true;
        }

        // Reuse the same frame/ROI cache as the overlay and final anchor update.
        bool TryStereoPoint(ObjectDetectionEvent candidate, out Vector3 point)
        {
            point = default;
            if (sender == null || detections == null || left == null || right == null || captureTimeInvalid() ||
                !IsMatchingReply(detections.LastFrameId, pendingId, detections.LastFrameWidth, detections.LastFrameHeight,
                    Time.realtimeSinceStartup - capturedAt, maxResultAgeSeconds) ||
                !Measure(candidate, out var measurement)) return false;
            clips.Active?.Measured("candidate", pendingId, captureTimestampNs, measurement, Time.realtimeSinceStartup);
            if (!measurement.depth.valid || !ShortVisualTrack.Inside(measurement.box)) return false;
            point = ProjectMeasurement(measurement);
            return float.IsFinite(point.sqrMagnitude);
        }

        void ClearAssociationMetrics()
        {
            associationExtra = associationExtraApplied = associationSkipped = associationChanged = 0;
            extraMatchFrame = overlapFrame = resolvedFrame = duplicateFrame = -1;
            recovery = default;
            overlapTried = overlapApplied = emptyReplies = localSearched = localMatched = localDepth = localApplied = edgeRejected = 0;
        }

        internal bool TryGetVisualReference(out ObjectDetectionEvent box, out Vector2 velocity, out float dt)
        {
            box = verifiedDetection;
            velocity = verifiedBoxVelocity;
            dt = capturedAt - verifiedCaptureAt;
            return InteractionReady && UsesVisualAverage && box.HasBBox && dt > 0 && dt <= .5f;
        }

        // Only a unique strong box may continue a staged move when both
        // committed matchers missed. Never use this reference for weak boxes,
        // template matching, velocity, or ambiguity resolution.
        internal int FindPendingMove(IReadOnlyList<ObjectDetectionEvent> candidates, float minScore, out float score)
        {
            score = 0;
            float dt = capturedAt - pendingMoveAt;
            if (!InteractionReady || !UsesVisualAverage || !follow.HasPendingMove ||
                !(dt > 0 && dt <= .4f) || candidates.Count != 1 ||
                candidates[0].confidence < VisualAcquireConfidence) return -1;
            return VisualBoxMatching.Find(pendingMoveBox, Vector2.zero, dt, candidates, minScore, out score);
        }
        Vector3 verifiedPosition;
        float verifiedImageHeightMeters;
        float verifiedCaptureAt = float.NegativeInfinity;

        StereoFollowDepth DepthReference(float at, Vector4 k, Pose camera, Pose head)
        {
            if (!UsesVisualAverage || !InteractionReady) return default;
            var hint = new StereoFollowDepth { enabled = true, earlyExit = fastStereoCross };
            if (!float.IsFinite(verifiedCaptureAt) || at <= verifiedCaptureAt) return hint;
            Vector3 p = StereoFusionGeometry.HeadToOptical(
                Quaternion.Inverse(head.rotation) * (verifiedPosition - head.position), camera);
            if (!(p.z >= .2f && p.z <= 10f)) return hint;
            hint.age = at - verifiedCaptureAt;
            hint.expectedZ = p.z;
            hint.expectedU = k.z + k.x * p.x / p.z;
            hint.expectedV = k.w + k.y * p.y / p.z;
            hint.fy = k.y;
            hint.verifiedHeight = verifiedImageHeightMeters;
            return hint;
        }

        // Only stereo-verified observations can authorize a low-score continuation.
        // Image coordinates alone cannot establish or revive a lost physical target.
        public bool CanContinueVisualDetection(ObjectDetectionEvent detection)
        {
            float dt = capturedAt - verifiedCaptureAt;
            if (!UsesVisualAverage || !tabletopLock.IsLocked || !tracking || paused ||
                !float.IsFinite(dt) || dt <= 0 || dt > .5f ||
                Time.realtimeSinceStartup - capturedAt < 0 || Time.realtimeSinceStartup - capturedAt > maxResultAgeSeconds ||
                !float.IsFinite(detection.confidence) || detection.confidence < VisualTrackingConfidence ||
                !string.Equals(detection.className, "Lighter", StringComparison.OrdinalIgnoreCase)) return false;
            float width = detection.x2 - detection.x1, height = detection.y2 - detection.y1;
            float oldWidth = verifiedDetection.x2 - verifiedDetection.x1;
            float oldHeight = verifiedDetection.y2 - verifiedDetection.y1;
            if (!(width > oldWidth * .6f && width < oldWidth * 1.5f &&
                height > oldHeight * .65f && height < oldHeight * 1.35f)) return false;
            var delta = new Vector2((detection.x1 + detection.x2 - verifiedDetection.x1 - verifiedDetection.x2) * .5f,
                (detection.y1 + detection.y2 - verifiedDetection.y1 - verifiedDetection.y2) * .5f);
            return float.IsFinite(delta.sqrMagnitude) && delta.magnitude <=
                1.5f * new Vector2(Mathf.Max(width, oldWidth), Mathf.Max(height, oldHeight)).magnitude;
        }

        void RememberVerifiedDetection(ObjectDetectionEvent detection, Vector3 position)
        {
            float dt = capturedAt - verifiedCaptureAt;
            verifiedBoxVelocity = InteractionReady && dt >= .02f && dt <= .2f
                ? (VisualBoxMatching.Center(detection) - VisualBoxMatching.Center(verifiedDetection)) / dt
                : Vector2.zero;
            verifiedDetection = detection;
            verifiedPosition = position;
            verifiedImageHeightMeters = (detection.y2 - detection.y1) * depth / intrinsics.y;
            verifiedCaptureAt = capturedAt;
        }

        public bool IsCurrentVisualDetectionVerified(ObjectDetectionEvent detection)
            => UsesVisualAverage && float.IsFinite(verifiedCaptureAt) && verifiedCaptureAt == capturedAt &&
                detection.x1 == verifiedDetection.x1 && detection.x2 == verifiedDetection.x2 &&
                detection.y1 == verifiedDetection.y1 && detection.y2 == verifiedDetection.y2 &&
                detection.confidence == verifiedDetection.confidence && detection.className == verifiedDetection.className;
        bool ProtectVision => !UsesVisualAverage && gestureRecognizer != null && gestureRecognizer.HoldVisualFollowing;
        LighterFollowMode appliedFollowMode = LighterFollowMode.VisualAverage;
        struct TimedPose { public long time; public Pose pose; }
        readonly TimedPose[] poses = new TimedPose[180];
        int poseCount, poseNext;
        readonly StereoPositionGuard positionGuard = new StereoPositionGuard();
        readonly TabletopTargetLock tabletopLock = new TabletopTargetLock();
        readonly TabletopVisualFollow follow = new TabletopVisualFollow();
        readonly PinchGripFollow grip = new PinchGripFollow();
        readonly LighterHoldEvidence ownership = new LighterHoldEvidence();
        readonly LighterGripContact contact = new LighterGripContact();
        readonly LighterAppearanceTrack appearance = new LighterAppearanceTrack();
        float objectSeenAt=-100, objectTrackAt;
        string objectTrackStatus="NO_TEMPLATE";
        bool ObjectRecent => Time.realtimeSinceStartup-objectSeenAt<.9f;
        public override Vector3 VisualPosition => lighter!=null?lighter.position:InteractionPosition;
        bool handDriving;
        bool reacquiringVision;
        float diagnosticsAt,lastReplyAt=-100,lastReplyAgeMs=-1;
        public override bool IsHeld => !UsesVisualAverage && TargetLocated && grip.IsHolding && ownership.Confirmed;
        public override bool HasGripCandidate => !UsesVisualAverage && TargetLocated && grip.IsHolding;
        public override void UpdateGripContact(bool valid,Vector3 thumb,Vector3 index,float now)
        { if (!UsesVisualAverage) contact.Observe(valid&&TargetLocated,thumb,index,InteractionPosition,registeredWidth,registeredHeight,now); }
        public override void UpdatePinchHand(bool palmValid, Pose palm, bool tipsValid, bool closed, Vector3 pinch, float now, bool beforeRender)
        {
            if (UsesVisualAverage) return;
            if (!TargetLocated) { grip.Reset(); ownership.Reset(); contact.Reset(); return; }
            if(beforeRender)
            {
                if(IsHeld && grip.Preview(palmValid,palm,tipsValid,closed,pinch,now,out var position))
                { anchorManager?.RenderHandPlacement(position); FindFirstObjectByType<LighterUnderAnchorBinder>()?.RefreshFollowingEffects(); }
                return;
            }
            bool candidateBefore=grip.IsHolding;
            grip.Observe(palmValid,palm,tipsValid,closed,pinch,InteractionPosition,now);
            if(!candidateBefore&&grip.IsHolding)
            {
                ownership.Begin(InteractionPosition,now);
                Debug.Log("[ObjectGrip] CANDIDATE - waiting for real lighter motion");
            }
            if(!grip.IsHolding)ownership.Reset();
            if(candidateBefore&&!grip.IsHolding)contact.Reset();
            if(grip.IsHolding&&!ownership.Confirmed&&contact.Recent(now))
            {
                ownership.ConfirmContact();
                Debug.Log("[ObjectGrip] CONTACT_CONFIRMED - thumb/index bracket the registered lighter");
            }
            UpdateFollowingHold();
        }
        AnchorManager anchorManager;
        MagicMR.TabletopGestureRecognizer gestureRecognizer;
        bool holdFollowing;
        float resumeCaptureAfter;
        public int RegistrationRevision { get; private set; }
        bool summoned;
        public override bool TargetLocated => tabletopLock.IsLocked && tracking && !paused;
        public override bool InteractionReady => TargetLocated && summoned;
        // A verified tabletop anchor remains usable while the hand occludes vision.
        // Reset / head-tracking loss clear it; rejected frames must not revoke summon permission.
        public override bool CanSummon => TargetLocated && !summoned;
        public override Vector3 InteractionPosition => TargetLocated && anchorManager != null ? anchorManager.PlacementPosition : tabletopLock.Position;
        public override bool TrySummon()
        {
            UpdateFollowingHold();
            if (!CanSummon) return false;
            var binder = FindFirstObjectByType<LighterUnderAnchorBinder>();
            if (binder == null || !binder.PrepareSummon(this)) return false;
            summoned = true;
            if (UsesVisualAverage && pipelineStereo) clips.OnSummon();
            lastFollowUpdate = UsesVisualAverage ? Time.realtimeSinceStartup : -1;
            if (UsesVisualAverage) motion.Begin(lastFollowUpdate);
            GetComponent<F2GPoseClient>()?.CalibrateAtSummon();
            SetModelVisible(true);
            Debug.Log($"[Tabletop] SUMMONED world={InteractionPosition:F4} bottom={CurrentBottom:F4} height={registeredHeight:F4} " +
                $"root={lighter.position:F4} yaw={lighter.eulerAngles.y:F1} protected={holdFollowing}");
            return true;
        }
        float registeredHeight, registeredBottomOffset, registeredWidth;
        public float RegisteredHeight => registeredHeight;
        internal float RegisteredWidth => registeredWidth;
        internal bool RecentLifePosition => ObjectRecent || Time.realtimeSinceStartup - validAt < .9f;
        public Vector3 RegisteredBottom => tabletopLock.Position + Vector3.up * registeredBottomOffset;
        public Vector3 CurrentBottom => InteractionPosition + Vector3.up * registeredBottomOffset;

        DismissWave dismissWave;
        public Func<bool> DismissPresentation { get; set; }
        public override bool IsDismissing => dismissWave?.Active == true;

        public override bool TryDismiss()
        {
            if (!InteractionReady || IsDismissing || !lighter) return false;
            // Keep the summon, anchor, registration and visual following intact.
            bool cleared;
            if (DismissPresentation != null) cleared = DismissPresentation();
            else
            {
                cleared = ice && ice.Dismiss();
                if (voxels && voxels.Dismiss()) cleared = true;
                if (collage && collage.Dismiss()) cleared = true;
                if (lighter.TryGetComponent<MagicMR.RealityEditor>(out var target) &&
                    target.ClearTransformation()) cleared = true;
                if (cleared) SetModelVisible(true);
            }
            if (!cleared) return false;
            dismissWave ??= new DismissWave();
            dismissWave.Begin(Time.unscaledTime);
            Debug.Log("[Tabletop] Transformation cleared, summon retained.");
            return true;
        }

        void LateUpdate()
        {
            if (!IsDismissing) return;
            if (!InteractionReady) dismissWave.Hide();
            else dismissWave.Draw(CurrentBottom, registeredHeight, registeredWidth, Time.unscaledTime);
        }

        public override void ResetInteraction()
        {
            dismissWave?.Hide();
            if (collage && collage.Active) collage.StopCollage();
            clips.Stop("reset");
            appliedId = appliedStamp = previewId = previewStamp = 0;
            ReportMotion(Time.realtimeSinceStartup, true);
            GetComponent<F2GPoseClient>()?.ResetSession();
            FindFirstObjectByType<MagicMR.TabletopGestureRecognizer>()?.ResetSummoning();
            summoned = false;
            RecordFollowGap(Time.realtimeSinceStartup);
            lastFollowUpdate = -1;
            tabletopLock.Reset();
            follow.Reset(Vector3.zero);
            grip.Reset(); ownership.Reset(); contact.Reset(); handDriving = false; reacquiringVision=false;
            localTrack.Reset();
            appearance.Reset();objectSeenAt=-100;
            anchorManager?.EndHandPlacement();
            holdFollowing = false;
            registeredHeight = registeredBottomOffset = registeredWidth = 0;
            positionGuard.Reset();
            verifiedCaptureAt = float.NegativeInfinity;
            ClearRequests(); validAt = -100;
            lighter.GetComponent<MagicMR.RealityEditor>()?.ResetTarget();
            if (lighter.parent != null && lighter.parent.name == "Anchor_Lighter")
                lighter.localPosition = Vector3.zero;
            FindFirstObjectByType<AnchorManager>()?.ResetPlacement();
            SetModelVisible(false);
            state = "SEARCHING - keep lighter still";
            detectionStatus = depthStatus = replyStatus = "waiting";
            Debug.Log("[Tabletop] Reset: reacquiring real lighter.");
        }
        AndroidJavaClass clock;
        Texture2D texture;
        byte[] left, right;
        Pose capturePose, cameraPose;
        Vector4 intrinsics;
        float baseline, sentAt, capturedAt, validAt = -100, depth, quality, distance, lastLogAt;
        int acceptedCount, rejectedCount;
        long pendingId;
        bool tracking, paused;
        Vector3 world;
        string state = "WAITING_FOR_STEREO";
        Renderer[] renderers;
        bool? modelVisible;

        internal void RefreshModelVisibility() => SetModelVisible(InteractionReady);

        void SetModelVisible(bool visible)
        {
            if ((ice && ice.Active) || (voxels && voxels.Active) || (collage && collage.Visible)) visible = false;
            if (modelVisible == visible) return;
            foreach (var r in renderers) if (r != null) r.forceRenderingOff = !visible;
            modelVisible = visible;
        }

        IceSpell ice;
        VoxelSpell voxels;
        LighterLife life;
        CollageSpell collage;
        void Awake()
        {
#if UNITY_ANDROID && !UNITY_EDITOR
            clock = new AndroidJavaClass("java.lang.System");
#endif
            if (!pipelineStereo) texture = new Texture2D(640, 480, TextureFormat.RGBA32, false);
            poseClient = GetComponent<F2GPoseClient>();
            if (recordStereoDiagnostics) evidence = new StereoFrameDiagnostics(Application.persistentDataPath);
            anchorManager = FindFirstObjectByType<AnchorManager>();
            gestureRecognizer = FindFirstObjectByType<MagicMR.TabletopGestureRecognizer>();
            if (pipelineStereo && gestureRecognizer && gameObject.scene.name == "BridgeStereoFusion")
            {
                ice = gameObject.AddComponent<IceSpell>();
                voxels = gameObject.AddComponent<VoxelSpell>();
                life = gameObject.AddComponent<LighterLife>();
                collage = GetComponent<CollageSpell>();
            }
            renderers = lighter.GetComponentsInChildren<Renderer>(true);
            SetModelVisible(false);
        }
        void OnEnable()
        {
            if (UsesVisualAverage && InteractionReady) motion.Begin(Time.realtimeSinceStartup);
            detections.AcceptFrame = AcceptReply;
            detections.DetectionFrameReceived += OnDetection;
            detections.DetectionFrameProcessed += DrawDetectionOverlay;
            if (sender != null) sender.StereoWriteFinished += OnStereoWrite;
        }

        void OnDisable()
        {
            dismissWave?.Hide();
            clips.Stop("disabled");
            ReportMotion(Time.realtimeSinceStartup, true);
            if (sender != null) sender.StereoWriteFinished -= OnStereoWrite;
            detections.AcceptFrame = null;
            detections.DetectionFrameReceived -= OnDetection;
            detections.DetectionFrameProcessed -= DrawDetectionOverlay;
            ClearRequests();
        }

        void ClearRequests()
        {
            requests.Clear();
            pendingMoveAt = float.NegativeInfinity;
            pendingMoveBox = default;
            follow.DiscardPendingMove();
            previewUntil = 0;
            previewSelected = returningFromPreview = false;
            previewTime = float.NegativeInfinity;
            previewAttempts = 0;
            left = right = null;
        }

        void OnStereoWrite(uint id, bool success, float encodeMs, float networkMs)
        {
            clips.Active?.Record(new FollowClip.Write { kind = "write", id = id, at = Time.realtimeSinceStartup,
                success = success, encodeMs = encodeMs, writeMs = networkMs });
            if (!success) { requests.Cancel(id); sendErrors++; return; }
            sent++;
            jpegMs += encodeMs;
            writeMs += networkMs;
        }

        bool AcceptReply(DetectionFrame frame)
        {
            if (!tracking || paused || !requests.TryTake(frame.frameId, frame.width, frame.height,
                Time.realtimeSinceStartup, maxResultAgeSeconds, out var r))
            {
                rejectedReplies++;
                replyStatus = $"rejected id={frame.frameId} pending={requests.Count}";
                return false;
            }
            // Bind before DetectionManager publishes to any subscriber. Sending a
            // newer frame never replaces the calibration or pixels used here.
            BindPair(r);
            clips.Active?.Boxes(frame, r.timestampNs);
            if (showDetectionOverlay && detectionOverlay != null) detectionOverlay.BeginFrame();
            if (r.capturedAt >= previewTime)
            {
                previewUntil = 0;
                returningFromPreview = false;
            }
            return true;
        }

        void BindPair(StereoRequestBuffer.Request r)
        {
            pendingId = r.id;
            left = r.left; right = r.right;
            capturePose = r.head; cameraPose = r.camera;
            intrinsics = r.intrinsics; baseline = r.baseline;
            capturedAt = r.capturedAt; sentAt = r.queuedAt;
            captureTimestampNs = r.timestampNs; pairGapMs = r.pairGapMs;
        }

        public static bool IsMatchingReply(long id, long expected, int width, int height, float age, float maxAge)
            => id > 0 && id == expected && width == 640 && height == 480 && age >= 0 && age <= maxAge;
        long NowNs()
        {
#if UNITY_ANDROID && !UNITY_EDITOR
            return clock.CallStatic<long>("nanoTime");
#else
            return (long)(Time.realtimeSinceStartupAsDouble * 1e9);
#endif
        }
        void Update()
        {
            if (showDetectionOverlay && detectionOverlay == null)
                detectionOverlay = gameObject.AddComponent<LighterDetectionOverlay>();
            if (detectionOverlay != null)
                detectionOverlay.enabled = showDetectionOverlay && tracking && !paused &&
                    !(life && life.Active) && !(collage && collage.Active);
            UpdateFollowingHold();
            var head = InputDevices.GetDeviceAtXRNode(XRNode.CenterEye);
            tracking = !paused && head.TryGetFeatureValue(CommonUsages.isTracked, out bool tracked) && tracked;
            if (tracking && head.TryGetFeatureValue(CommonUsages.devicePosition, out Vector3 p) &&
                head.TryGetFeatureValue(CommonUsages.deviceRotation, out Quaternion q))
            {
                Transform root = trackedCamera.parent;
                poses[poseNext] = new TimedPose { time = NowNs(), pose = new Pose(
                    root != null ? root.TransformPoint(p) : p, root != null ? root.rotation * q : q) };
                poseNext = (poseNext + 1) % poses.Length;
                if (poseCount < poses.Length) poseCount++;
            }
            else
            {
                if (tabletopLock.IsLocked) ResetInteraction();
                tabletopLock.Reset();
                tracking = false; poseCount = poseNext = 0; ClearRequests();
                positionGuard.Reset(); Invalidate("TRACKING_LOST");
            }
            if (tracking && transport != null && !transport.IsConnected)
            { ClearRequests(); Invalidate("PC_DISCONNECTED"); }
            int expired = requests.Expire(Time.realtimeSinceStartup, maxResultAgeSeconds);
            expiredRequests += expired;
            if (expired > 0 && Time.realtimeSinceStartup - lastReplyAt > maxResultAgeSeconds)
            {
                replyStatus = $"timeout ({expired} expired)";
                Invalidate("YOLO_TIMEOUT");
            }
            bool fresh = TargetLocated;
            if (!fresh && state == "LIGHTER_LOCATED") state = "WAITING_FOR_FRESH_POSITION";
            SetModelVisible(InteractionReady);
            clips.Tick(InteractionReady && pipelineStereo && UsesVisualAverage && transport != null && transport.IsConnected);
            RecordTrackingDiagnostics();
            if (debugText == null || Time.unscaledTime < nextTextAt) return;
            nextTextAt = Time.unscaledTime + .15f;
            var gesture = gestureRecognizer;
            debugText.text = clips.Hud + (recordStereoDiagnostics ? "POSITION REPAIR 1.10.1 / POSE OFF\n" :
                !UsesVisualAverage ? "HYBRID GRIP 1.10.0\n" :
                pipelineStereo ? $"1.10.19 / TX target {sender?.MaxSendFps:F0} / CAM cfg {CameraConfigHz} Hz\n" : "VISUAL FOLLOW / CONTINUE 1.10.8\n") +
                (TargetLocated && !summoned ? (CanSummon ? "READY - thumbs-up to summon" : "WAIT TO SUMMON - " + state) :
                InteractionReady ? (IsHeld ? (grip.UsingPalmFallback ? "FOLLOW - brief palm fallback" : !ObjectRecent ? "FOLLOW LEFT GRIP - vision pending" : "FOLLOW LEFT GRIP + vision") : grip.IsHolding ? "VERIFY PICKUP - keep lighter visible" : holdFollowing ? "HOLD - right hand casting" :
                    Time.realtimeSinceStartup - validAt < 1f ? "FOLLOW - right hand to cast" : "HOLD - " + state) : state) +
                (showDetectionOverlay ? "\nGreen: YOLO / Magenta: local / Cyan: anchor\nYellow: NO DEPTH (1m reference only)\nState: " + state : "") + "\nPC: " + (transport != null && transport.IsConnected ? "connected" : "disconnected") +
                "\n" + (pipelineStereo ? pipelineStatus : $"Frame: {pendingId}  Pending: {requests.Count}") +
                (recordStereoDiagnostics ? "\nYOLO: " + detectionStatus + "\nDepth: " + depthStatus + "\nReply: " + replyStatus : "") +
                "\nDistance: " + (fresh ? distance.ToString("F3") + " m" : "--") +
                "   Z: " + (fresh ? depth.ToString("F3") + " m" : "--") +
                "\n" + (IsHeld ? $"Corr: {grip.Corrections} / filter gap: {grip.FilterLagMm:F1} mm" : CanSummon && Time.realtimeSinceStartup - validAt >= 1f ? "Using saved pose; moved? Left Reset" :
                    "Lighter height: " + (fresh ? (registeredHeight * 100).ToString("F1") + " cm" : "--")) +
                "\n" + (gesture != null ? gesture.ReachFeedback : "Hand: --") +
                "\n" + (IsDismissing ? "Clearing effect / lighter remains summoned" :
                    collage && collage.Active ? collage.Status :
                    voxels && voxels.Status != null ? voxels.Status :
                    ice && ice.Status != null ? ice.Status : life && life.Active ? life.Status :
                    gesture != null ? gesture.Feedback : "") +
                "\n" + (MagicMR.GestureManager.Instance != null ? MagicMR.GestureManager.Instance.LastGestureFeedback : "") +
                "\n" + (UsesVisualAverage ? "YOLO + stereo / lost vision: hold pose" : IsHeld ? "Separate left fingers to release" : "Left thumb/index to pick up / Reset") +
                (poseClient is F2GPoseClient pose ? "\nPose: " + pose.Status + "\nLeft Y: pose on/off" : "");
        }
        public bool TryGetCapturePose(long timestamp, out Pose head, out float capturedAt)
        {
            double age = (NowNs() - timestamp) / 1e9;
            capturedAt = Time.realtimeSinceStartup - (float)age;
            head = default;
            return !paused && age >= 0 && age <= .25 && PoseAt(timestamp, out head);
        }
        bool PoseAt(long timestamp, out Pose result)
        {
            result = default;
            if (!tracking) return false;
            for (int i = 1; i < poseCount; i++)
            {
                int index = (poseNext + poses.Length - i) % poses.Length;
                var a = poses[(index + poses.Length - 1) % poses.Length];
                var b = poses[index];
                if (timestamp < a.time || timestamp > b.time) continue;
                if (b.time - a.time > 100000000) return false;
                float t = (float)((double)(timestamp - a.time) / Math.Max(1, b.time - a.time));
                result = new Pose(Vector3.Lerp(a.pose.position, b.pose.position, t),
                    Quaternion.Slerp(a.pose.rotation, b.pose.rotation, t));
                return true;
            }
            return false;
        }
        public void AcceptPair(byte[] rgba, byte[] leftGray, byte[] rightGray,
            XrCameraIntrinsics k, XrCameraExtrinsics e, float separation, long timestamp, long rightTimestamp = 0,
            StereoPairBuffer.Eye rawEye = null)
        {
            UpdateFollowingHold();
            if (paused || (holdFollowing && !IsHeld)) return;
            double age = (NowNs() - timestamp) / 1e9;
            float captureTime = Time.realtimeSinceStartup - (float)age;
            if (tabletopLock.IsLocked && captureTime <= resumeCaptureAfter) return;
            if (age < 0 || age > .25 || !PoseAt(timestamp, out Pose headPose))
            { Invalidate("WAITING_FOR_CAPTURE_POSE"); return; }
            if(IsHeld && Time.realtimeSinceStartup>=objectTrackAt && (gestureRecognizer==null||!gestureRecognizer.HoldVisualFollowing))
            {
                objectTrackAt=Time.realtimeSinceStartup+.14f;
                TrackHeldObject(leftGray,rightGray,k,e,separation,headPose,captureTime);
            }
            bool preview = CanPreviewPair;
            bool submit = CanRequestFrame && requests.CanAdd(timestamp);
            if (!submit && !preview) return;
            var request = new StereoRequestBuffer.Request {
                left = leftGray, right = rightGray, head = headPose,
                camera = new Pose(new Vector3(e.pose.Position.X, e.pose.Position.Y, e.pose.Position.Z),
                    new Quaternion(e.pose.Orientation.X, e.pose.Orientation.Y, e.pose.Orientation.Z, e.pose.Orientation.W).normalized),
                intrinsics = new Vector4(k.focalLength.X, k.focalLength.Y, k.principalPoint.X, k.principalPoint.Y),
                baseline = separation, timestampNs = timestamp, capturedAt = captureTime,
                pairGapMs = rightTimestamp == 0 ? -1f : (float)(Math.Abs(rightTimestamp-timestamp)/1e6)
            };
            if (submit) SubmitPair(rgba, rawEye, ref request);
            clips.Active?.Capture(request, rightTimestamp, sender.FlipVerticallyBeforeEncode, Time.realtimeSinceStartup);
            if (preview) TryPreviewPair(request, Time.realtimeSinceStartup);
        }

        void SubmitPair(byte[] rgba, StereoPairBuffer.Eye rawEye, ref StereoRequestBuffer.Request request)
        {
            uint id;
            if (pipelineStereo)
            {
                if (rawEye != null)
                {
                    if (!sender.TryQueueStereoEye(rawEye, out id)) return;
                    directQueued++;
                }
                else if (!sender.TryQueueStereo(rgba, out id)) return;
            }
            else
            {
                texture.LoadRawTextureData(rgba);
                if (!sender.TrySendTexture(texture)) return;
                id = sender.LastSentFrameId;
                sent++;
            }
            request.id = id;
            request.queuedAt = Time.realtimeSinceStartup;
            requests.Add(request);
            queued++;
            peakPending = Mathf.Max(peakPending, requests.Count);
        }

        // A short display-only measurement. Never advance association, the
        // confirmed 3D filter, the acceptance counters or the YOLO timestamp.
        readonly StereoMeasurementCache previewDepth = new StereoMeasurementCache();
        bool TryPreviewPair(StereoRequestBuffer.Request r, float now)
        {
            float dt = r.capturedAt - verifiedCaptureAt;
            if (dt < .05f || dt > .14f || now - r.capturedAt > .10f || now < r.capturedAt ||
                previewAttempts >= 2 || r.capturedAt <= previewTime || r.capturedAt <= resumeCaptureAfter ||
                anchorManager == null || !anchorManager.CanContinueVisual(this) ||
                !localTrack.CanSearch(r.capturedAt, verifiedCaptureAt)) return false;
            previewAttempts++;
            previewSearches++;
            Vector2 velocity = verifiedBoxVelocity;
            if (!sender.FlipVerticallyBeforeEncode) velocity.y = -velocity.y;
            Rect box;
            using (LocalMarker.Auto())
                if (!localTrack.TryPreview(r.left, r.capturedAt, verifiedCaptureAt, velocity, out box, guardLocalJumps))
                    return false;
            if (!previewDepth.TryMeasureBox(r.timestampNs, box, r.left, r.right, r.intrinsics.x,
                r.baseline, clips.Active != null, out var measured, allowNarrow: true,
                follow: DepthReference(r.capturedAt, r.intrinsics, r.camera, r.head))) return false;
            clips.Active?.Measured("preview", r.id, r.timestampNs, measured, Time.realtimeSinceStartup);
            if (!measured.depth.valid || measured.depthConflict ||
                measured.depth.acceptedSamples < 5 || measured.depth.confidence < .04f) return false;
            var point = ProjectMeasurement(measured, r.intrinsics, r.camera, r.head);
            float travel = Vector3.Distance(point, verifiedPosition);
            if (!float.IsFinite(travel) || travel > Mathf.Min(.045f, .01f + .8f * dt)) return false;
            previewTime = r.capturedAt;
            previewStamp = r.timestampNs;
            previewId = r.id;
            previewUntil = now + .05f;
            previewPosition = point;
            previewMatches++;
            return true;
        }
        void OnDetection(DetectionFrame frame)
        {
            if (frame.frameId != pendingId) return;
            replies++;
            lastReplyAt=Time.realtimeSinceStartup;lastReplyAgeMs=(lastReplyAt-capturedAt)*1000;
            if (recordStereoDiagnostics) replyStatus = $"{lastReplyAgeMs:F0} ms capture age";
            bool hasLighter = false;
            foreach (var d in frame.detections)
                if (string.Equals(d.className, "Lighter", StringComparison.OrdinalIgnoreCase)) hasLighter = true;
            if (!hasLighter)
            {
                emptyReplies++;
                if (TryLocalContinuation(frame)) return;
                detectionStatus = "no YOLO box"; depthStatus = "no local update";
                RecordStereoEvidence("NO_LIGHTER");
                Invalidate("NO_LIGHTER");
            }
            else if (Time.realtimeSinceStartup - validAt > .6f) state = "CONFIRMING_LIGHTER";
        }
        // Called only after BOTH association methods missed. An ambiguous tie
        // or a selected box with rejected depth must never take this path.
        internal void ContinuePastDistantBoxes(DetectionFrame frame, ObjectDetectionEvent reference)
        {
            if (frame.detections == null) return;
            const float distancePixels = 180f; // 640x480 source image
            bool anyLighter = false;
            Vector2 center = VisualBoxMatching.Center(reference);
            // Check even low-confidence boxes discarded by FilterLighters.
            for (int i = 0; i < frame.detections.Count; i++)
            {
                var box = frame.detections[i];
                if (!string.Equals(box.className, "Lighter", StringComparison.OrdinalIgnoreCase)) continue;
                if (!box.HasBBox || !float.IsFinite(box.confidence) ||
                    !((VisualBoxMatching.Center(box) - center).sqrMagnitude > distancePixels * distancePixels) ||
                    IoUCenterMatching.IoU(reference, box) > 0) return;
                anyLighter = true;
            }
            if (anyLighter) TryLocalContinuation(frame, true);
        }

        bool TryLocalContinuation(DetectionFrame frame, bool distant = false)
        {
            if (!UsesVisualAverage || !InteractionReady) { recovery.inactive++; return false; }
            if (anchorManager == null || !anchorManager.CanContinueVisual(this))
            { recovery.noAnchor++; return false; }
            if (left == null || right == null || left.Length != 640 * 480 || right.Length != 640 * 480 ||
                detections.LastFrameId != pendingId || captureTimeInvalid() ||
                !IsMatchingReply(frame.frameId, pendingId, frame.width, frame.height,
                    Time.realtimeSinceStartup - capturedAt, maxResultAgeSeconds))
            { recovery.invalidPair++; return false; }
            switch (localTrack.CheckSearch(capturedAt, verifiedCaptureAt))
            {
                case ShortVisualTrack.SearchStatus.NoTemplate: recovery.noTemplate++; return false;
                case ShortVisualTrack.SearchStatus.LowTexture: recovery.lowTexture++; return false;
                case ShortVisualTrack.SearchStatus.Superseded: recovery.superseded++; return false;
                case ShortVisualTrack.SearchStatus.OutOfOrder: recovery.outOfOrder++; return false;
                case ShortVisualTrack.SearchStatus.Expired: recovery.expired++; return false;
                case ShortVisualTrack.SearchStatus.Exhausted: recovery.exhausted++; return false;
                case ShortVisualTrack.SearchStatus.Ready: break;
                default: return false;
            }

            localSearched++;
            if (distant) recovery.distantSearch++;
            Vector2 velocity = verifiedBoxVelocity;
            if (!sender.FlipVerticallyBeforeEncode) velocity.y = -velocity.y;
            bool matched;
            Rect box;
            using (LocalMarker.Auto())
                matched = localTrack.TryFind(left, capturedAt, verifiedCaptureAt, velocity, out box,
                    guardLocalJumps, adaptiveLocalMotion);
            if (motion.Active && localTrack.JumpRejected) motion.counts.localJumpRejected++;
            if (motion.Active && localTrack.RecoveryCandidate) motion.counts.localRecoveryCandidates++;
            if (localTrack.LastSearchExtended) recovery.extendedSearch++;
            if (localTrack.LastSearchBonus) recovery.bonusSearch++;
            if (localTrack.LastSearchAdaptive) recovery.adaptiveSearch++;
            clips.Active?.Record(new FollowClip.Search { kind = "search", matched = matched, distant = distant,
                velocity = velocity, box = box, guardJumps = guardLocalJumps,
                adaptiveMotion = adaptiveLocalMotion, recovery = localTrack.RecoveryCandidate,
                attempt = localTrack.Attempts, seedAt = verifiedCaptureAt, id = pendingId,
                stamp = captureTimestampNs, at = Time.realtimeSinceStartup });
            if (!matched) return false;
            localMatched++;
            var reference = DepthReference(capturedAt, intrinsics, cameraPose, capturePose);
            bool sampled = measurements.TryMeasureBox(pendingId, box, left, right, intrinsics.x, baseline,
                recordStereoDiagnostics || clips.Active != null, out var measured, allowNarrow: true,
                follow: reference);
            if (sampled) clips.Active?.Measured("local", pendingId, captureTimestampNs, measured,
                Time.realtimeSinceStartup, localTrack.Attempts);
            if (!sampled || !measured.depth.valid)
            {
                if (motion.Active) motion.counts.localDepthRejected++;
                return false;
            }
            localDepth++;
            Vector3 point = ProjectMeasurement(measured);
            // Limit travel relative to the last real detection. Local results never
            // update verifiedCaptureAt, the association history or the template.
            if (measured.depthConflict || !WithinVerifiedTravel(point))
            {
                if (motion.Active) motion.counts.localTravelRejected++;
                recovery.travelRejected++; return false;
            }
            if (localTrack.RecoveryCandidate && !localTrack.CheckRecovery(point,
                Mathf.Abs(measured.depth.depthMeters - reference.expectedZ),
                measured.depth.acceptedSamples, measured.depth.confidence))
            {
                if (motion.Active) motion.counts.localRecoveryHeld++;
                return false;
            }
            Vector3 previous = follow.Position;
            if (!ObserveVisual(point, true))
            {
                if (motion.Active) motion.counts.localFollowRejected++;
                recovery.followRejected++; return false;
            }

            depth = measured.depth.depthMeters;
            quality = measured.depth.confidence;
            anchorManager.SetLocalVisualTarget(follow.Position);
            if (motion.Active && localTrack.RecoveryCandidate) motion.counts.localRecoveryApplied++;
            localTrack.ConfirmLocalUpdate();
            localApplied++;
            if (distant) recovery.distantApplied++;
            if (localTrack.LastSearchBonus) recovery.bonusApplied++;
            if (localTrack.LastSearchAdaptive) recovery.adaptiveApplied++;
            if (localTrack.LastSearchExtended) recovery.extendedApplied++;
            RecordApplied(follow.Position, previous, point, true);
            state = "LOCAL_STEREO";
            if (showDetectionOverlay && detectionOverlay != null)
                detectionOverlay.Box(box, depth, true, intrinsics, cameraPose, capturePose, local: true);
            if (recordStereoDiagnostics)
            {
                detectionStatus = distant ? "local (distant boxes)" : "local (YOLO missed)";
                depthStatus = $"{depth:F3}m local";
                RecordStereoEvidence(state, box, 0, measured.depth, measured.samples);
            }
            return true;
        }

        Vector3 ProjectMeasurement(StereoMeasurementCache.Measurement measured)
            => ProjectMeasurement(measured, intrinsics, cameraPose, capturePose);

        public static Vector3 ProjectMeasurement(StereoMeasurementCache.Measurement measured, Vector4 intrinsics,
            Pose cameraPose, Pose capturePose)
        {
            float z = measured.depth.depthMeters;
            Vector3 optical = new Vector3((measured.u - intrinsics.z) * z / intrinsics.x,
                (measured.v - intrinsics.w) * z / intrinsics.y, z);
            return capturePose.position + capturePose.rotation * StereoFusionGeometry.OpticalToHead(optical, cameraPose);
        }

        float VerifiedTravelLimit => Mathf.Min(.12f, .015f + 1.2f * (capturedAt - verifiedCaptureAt));
        bool WithinVerifiedTravel(Vector3 point) => Vector3.Distance(point, verifiedPosition) <= VerifiedTravelLimit;

        void RecordFollowGap(float now)
        {
            if (lastFollowUpdate >= 0)
                recovery.maxGapMs = Mathf.Max(recovery.maxGapMs, (now - lastFollowUpdate) * 1000);
        }

        bool ObserveVisual(Vector3 point, bool local)
        {
            var clip = clips.Active;
            var history = clip != null ? new TabletopVisualFollow.History(follow) : null;
            float now = Time.realtimeSinceStartup;
            bool accepted = local ? follow.ContinueLocally(point, capturedAt, now) : follow.Observe(point, capturedAt, now);
            clip?.Record(new FollowClip.Observation { kind = "filter", at = now, capturedAt = capturedAt, id = pendingId,
                stamp = captureTimestampNs, before = history, local = local, raw = point, applied = accepted,
                filtered = follow.Position });
            return accepted;
        }

        void RecordApplied(Vector3 position, Vector3 previous, Vector3 measured, bool local)
        {
            appliedId = pendingId;
            appliedStamp = captureTimestampNs;
            applied++;
            float now = Time.realtimeSinceStartup;
            if (UsesVisualAverage && InteractionReady)
            {
                motion.Applied(previous, measured, position, now, local);
                RecordFollowGap(now);
                lastFollowUpdate = now;
            }
            float ageMs = (now - capturedAt) * 1000;
            sumAppliedAgeMs += ageMs;
            maxAppliedAgeMs = Mathf.Max(maxAppliedAgeMs, ageMs);
            objectSeenAt = validAt = now;
            reacquiringVision = false;
            distance = Vector3.Distance(position, capturePose.position);
        }

        void DrawDetectionOverlay(DetectionFrame frame)
        {
            if (frame.frameId != pendingId || !showDetectionOverlay || detectionOverlay == null ||
                left == null || right == null) return;
            using var marker = OverlayMarker.Auto();
            bool cacheOnly = UsesVisualAverage && InteractionReady && !recordStereoDiagnostics;
            int shown = 0;
            for (int i = 0; i < frame.detections.Count; i++)
            {
                var d = frame.detections[i];
                if (!string.Equals(d.className, "Lighter", StringComparison.OrdinalIgnoreCase) || !d.HasBBox) continue;
                StereoMeasurementCache.Measurement measurement;
                if (!measurements.TryOverlay(pendingId, d, sender.FlipVerticallyBeforeEncode,
                    out measurement, out bool cached)) continue;
                if (!cached)
                {
                    if (cacheOnly) overlaySkipped++;
                    else if (!Measure(d, out measurement)) continue;
                }
                var estimate = measurement.depth;
                bool reliable = estimate.valid && !measurement.depthConflict;
                detectionOverlay.Box(measurement.box, reliable ? estimate.depthMeters : 1f,
                    reliable, intrinsics, cameraPose, capturePose);
                if (++shown >= 5) break;
            }
        }

        bool Measure(ObjectDetectionEvent detection, out StereoMeasurementCache.Measurement measurement)
            => measurements.TryMeasure(pendingId, detection, sender.FlipVerticallyBeforeEncode,
                left, right, intrinsics.x, baseline, recordStereoDiagnostics || clips.Active != null, out measurement,
                allowNarrow: UsesVisualAverage && InteractionReady,
                follow: DepthReference(capturedAt, intrinsics, cameraPose, capturePose));

        public bool TryLocate(ObjectDetectionEvent detection, out Vector3 position, out string reason)
        {
            UpdateFollowingHold();
            rejectedCount++;
            position = default; reason = "StereoWaiting";
            if(tabletopLock.IsLocked && ProtectVision)
            {reason="RIGHT_HAND_PROTECTION";return false;}
            if (holdFollowing && !IsHeld) { reason = "HAND_HOLD"; return false; }
            if (!tracking || left == null || detections.LastFrameId != pendingId ||
                Time.realtimeSinceStartup - capturedAt > maxResultAgeSeconds)
            {
                if (motion.Active) motion.counts.frameRejected++;
                return false;
            }
            if (detections.LastFrameWidth != 640 || detections.LastFrameHeight != 480 ||
                (!pipelineStereo && (sender.LastSentWidth != 640 || sender.LastSentHeight != 480)))
            {
                if (motion.Active) motion.counts.frameRejected++;
                reason = "StereoFrameSizeMismatch"; Invalidate(reason); return false;
            }
            if (!detection.HasBBox)
            {
                if (motion.Active) motion.counts.invalidBoxRejected++;
                return false;
            }
            bool lowScoreContinuation = false;
            if (UsesVisualAverage)
            {
                lowScoreContinuation = detection.confidence < VisualAcquireConfidence && CanContinueVisualDetection(detection);
                if (!float.IsFinite(detection.confidence) ||
                    (detection.confidence < VisualAcquireConfidence && !lowScoreContinuation))
                {
                    if (motion.Active) motion.counts.confidenceRejected++;
                    reason = tabletopLock.IsLocked ? "VISUAL_QUALITY_GATE" : "ACQUIRE_CONFIDENCE_GATE"; Invalidate(reason); return false;
                }
                if (tabletopLock.IsLocked && (capturedAt <= verifiedCaptureAt || capturedAt <= pendingMoveAt))
                {
                    if (motion.Active) motion.counts.duplicateRejected++;
                    reason = "DUPLICATE_VISUAL_FRAME"; return false;
                }
            }
            if (!Measure(detection, out var measurement))
            {
                if (motion.Active) motion.counts.invalidBoxRejected++;
                return false;
            }
            clips.Active?.Measured("yolo", pendingId, captureTimestampNs, measurement, Time.realtimeSinceStartup);
            Rect box = measurement.box;
            float x1 = box.xMin, x2 = box.xMax, y1 = box.yMin, y2 = box.yMax;
            int u = measurement.u, v = measurement.v;
            if (recordStereoDiagnostics)
                detectionStatus = $"{detection.confidence:F2}, box {box.width:F0}x{box.height:F0}px";
            if (measurement.tooSmall)
            {
                if (motion.Active) motion.counts.smallBoxRejected++;
                reason = "LighterTooSmall"; depthStatus = "box too small";
                RecordStereoEvidence(reason, box, detection.confidence);
                Invalidate(reason); return false;
            }
            var estimate = measurement.depth;
            if (measurement.narrow && motion.Active) motion.counts.narrowTried++;
            if (motion.Active)
            {
                if (estimate.attemptedSamples == 5) motion.counts.fastCross++;
                if (estimate.attemptedSamples == 15) motion.counts.outerTried++;
                if (estimate.reason == "RIGHT_EYE_OUT_OF_VIEW") motion.counts.rightOutOfView++;
            }
            if (recordStereoDiagnostics)
                depthStatus = measurement.depthConflict ? "depth conflict" : estimate.valid ?
                    $"{estimate.depthMeters:F3}m, {estimate.acceptedSamples}/{estimate.attemptedSamples}, q={estimate.confidence:F2}" : estimate.reason;
            if (Time.realtimeSinceStartup >= measurementLogAt)
            {
                measurementLogAt = Time.realtimeSinceStartup + 1f;
                Debug.Log($"[StereoMeasure] frame={pendingId} conf={detection.confidence:F3} bbox=({x1:F1},{y1:F1},{x2:F1},{y2:F1}) " +
                    $"ageMs={(Time.realtimeSinceStartup-capturedAt)*1000:F0} pairGapMs={pairGapMs:F2} " +
                    $"matches={estimate.matchedSamples}/{estimate.attemptedSamples} inliers={estimate.acceptedSamples} disparity={estimate.disparityPixels:F2} " +
                    $"dy={estimate.verticalOffsetPixels:F1} z={estimate.depthMeters:F3} q={estimate.confidence:F3} " +
                    $"depthConflict={measurement.depthConflict} reason={estimate.reason}");
            }
            RecordStereoEvidence(measurement.depthConflict ? "VISUAL_DEPTH_CONFLICT" :
                estimate.valid ? "STEREO_OK" : "NoReliableLighterDepth", box, detection.confidence, estimate, measurement.samples);
            quality = estimate.confidence;
            if (!estimate.valid)
            {
                if (motion.Active) motion.counts.depthRejected++;
                reason = "NoReliableLighterDepth"; Invalidate(reason); return false;
            }
            depth = estimate.depthMeters;
            position = ProjectMeasurement(measurement);
            if(!UsesVisualAverage && grip.IsHolding && grip.TryPredictAt(capturedAt,out var predicted))
            {
                float measuredWidth=(x2-x1)*depth/intrinsics.x;
                float objectHeight=(y2-y1)*depth/intrinsics.y;
                bool objectReliable=detection.confidence>=VisualAcquireConfidence && quality>=.04f && estimate.acceptedSamples>=5 &&
                    measuredWidth>registeredWidth*.6f && measuredWidth<registeredWidth*1.5f &&
                    objectHeight>registeredHeight*.65f && objectHeight<registeredHeight*1.35f &&
                    x1>4 && x2<636 && y1>4 && y2<476;
                bool wasConfirmed=ownership.Confirmed;
                if(ownership.Observe(position,predicted,capturedAt,Time.realtimeSinceStartup,objectReliable))
                {
                    position=ownership.ReleasedPosition;
                    grip.ReleaseFromVision();contact.Reset();UpdateFollowingHold();
                    follow.Reset(position);reacquiringVision=false;
                    objectSeenAt=validAt=Time.realtimeSinceStartup;
                    state=reason="OBJECT_RETURNED_TO_VISION";
                    Debug.Log($"[ObjectGrip] RELEASED - real lighter stationary, hand departed; object={position:F4}");
                    return true;
                }
                if(!wasConfirmed&&ownership.Confirmed)
                    Debug.Log("[ObjectGrip] CONFIRMED - hand and real lighter moved together");
                if(objectReliable)objectSeenAt=Time.realtimeSinceStartup;
            }
            if(IsHeld)
            {
                float width=(x2-x1)*depth/intrinsics.x;
                float apparentHeight=(y2-y1)*depth/intrinsics.y;
                bool reliable=detection.confidence>=.6f && quality>=.08f && estimate.acceptedSamples>=6 &&
                    width>registeredWidth*.8f && width<registeredWidth*1.25f &&
                    apparentHeight>registeredHeight*.8f && apparentHeight<registeredHeight*1.2f &&
                    x1>4 && x2<636 && y1>4 && y2<476 &&
                    (gestureRecognizer==null || !gestureRecognizer.HoldVisualFollowing);
                bool corrected=grip.Correct(position,capturedAt,Time.realtimeSinceStartup,reliable);
                if(corrected){objectSeenAt=Time.realtimeSinceStartup;Debug.Log($"[PinchFollow] VISUAL_CORRECTION count={grip.Corrections} captureAge={Time.realtimeSinceStartup-capturedAt:F3}");}
                reason=corrected?"PINCH_VISUAL_CORRECTED":"PINCH_HAND_ONLY";
                // Vision corrects the attachment; never writes an old camera position to the anchor.
                return false;
            }
            if (tabletopLock.IsLocked)
            {
                if (Time.realtimeSinceStartup - capturedAt > (UsesVisualAverage ? maxResultAgeSeconds : .6f) || captureTimeInvalid())
                {
                    if (motion.Active) motion.counts.frameRejected++;
                    reason = "WAITING_FOR_FRESH_POSITION"; Invalidate(reason); return false;
                }
                if (UsesVisualAverage && !ShortVisualTrack.Inside(box))
                {
                    if (motion.Active) motion.counts.edgeRejected++;
                    edgeRejected++; reason = "VISUAL_QUALITY_GATE"; Invalidate(reason); return false;
                }
                if ((lowScoreContinuation || pendingId == overlapFrame) && !WithinVerifiedTravel(position))
                {
                    if (motion.Active) motion.counts.travelRejected++;
                    reason = "VISUAL_ASSOCIATION_GATE"; Invalidate(reason); return false;
                }
                if (measurement.depthConflict)
                {
                    // A repeated background must never confirm a pending move.
                    follow.DiscardPendingMove();
                    pendingMoveAt = float.NegativeInfinity;
                    pendingMoveBox = default;
                    if (motion.Active) motion.counts.depthConflict++;
                    reason = "VISUAL_DEPTH_CONFLICT"; Invalidate(reason); return false;
                }
                Vector3 previous = follow.Position, measured = position;
                // Track the detected center in all three axes; keep initial model size and rotation.
                if (!(UsesVisualAverage ? ObserveVisual(position, false) :
                    follow.Observe(position, Time.realtimeSinceStartup)))
                {
                    if (UsesVisualAverage && follow.HasPendingMove)
                    {
                        pendingMoveAt = capturedAt;
                        pendingMoveBox = detection;
                    }
                    if (motion.Active) motion.counts.confirming++;
                    confirming++; reason = "CONFIRMING_MOVE"; Invalidate(reason); return false;
                }
                if (UsesVisualAverage)
                {
                    RememberVerifiedDetection(detection, measured);
                    // Do not infer a velocity across a confirmed relocation.
                    if (follow.SampleCount == 1) verifiedBoxVelocity = Vector2.zero;
                    pendingMoveAt = float.NegativeInfinity;
                    pendingMoveBox = default;
                }
                position = follow.Position;
                if (measurement.narrow && motion.Active) motion.counts.narrowApplied++;
                if (motion.Active && estimate.attemptedSamples == 15) motion.counts.outerApplied++;
                if (pendingId == extraMatchFrame) associationExtraApplied++;
                if (pendingId == overlapFrame) overlapApplied++;
                if (pendingId == resolvedFrame) recovery.resolvedApplied++;
                if (pendingId == duplicateFrame) recovery.duplicateApplied++;
                if (UsesVisualAverage && InteractionReady)
                {
                    localTrack.Capture(left, box, capturedAt);
                    previewAttempts = 0;
                }
                RecordApplied(position, previous, measured, false);
                state = "FOLLOWING_3D";
                reason = UsesVisualAverage ? "StereoAdaptiveFollow" : "StereoFollow3D";
                return true;
            }
            Vector3 cameraOrigin = capturePose.position + capturePose.rotation * cameraPose.position;
            Vector3 topOptical = new Vector3((u - intrinsics.z) / intrinsics.x, (y1 - intrinsics.w) / intrinsics.y, 1);
            Vector3 bottomOptical = new Vector3((u - intrinsics.z) / intrinsics.x, (y2 - intrinsics.w) / intrinsics.y, 1);
            Vector3 topRay = capturePose.rotation * (StereoFusionGeometry.OpticalToHead(topOptical, cameraPose) - cameraPose.position);
            Vector3 bottomRay = capturePose.rotation * (StereoFusionGeometry.OpticalToHead(bottomOptical, cameraPose) - cameraPose.position);
            if (!StereoFusionGeometry.TryUprightExtent(position, cameraOrigin, topRay.normalized, bottomRay.normalized,
                out Vector3 measuredBottom, out float measuredHeight))
            { reason = "WAITING_FOR_UPRIGHT_LIGHTER"; Invalidate(reason); return false; }
            if (!positionGuard.Accept(position, Time.realtimeSinceStartup))
            { reason = "CONFIRMING_POSITION_CHANGE"; Invalidate(reason); return false; }
            bool locked = tabletopLock.Observe(position, Time.realtimeSinceStartup);
            float blend = 1f / Mathf.Max(1, tabletopLock.SampleCount);
            registeredHeight = Mathf.Lerp(registeredHeight, measuredHeight, blend);
            registeredWidth = Mathf.Lerp(registeredWidth, (x2-x1)*depth/intrinsics.x, blend);
            registeredBottomOffset = Mathf.Lerp(registeredBottomOffset, measuredBottom.y - position.y, blend);
            if (!locked)
            { reason = "STABILIZING - keep lighter still"; state = reason; return false; }
            position = tabletopLock.Position;
            appearance.Capture(left,box);objectSeenAt=Time.realtimeSinceStartup;
            RememberVerifiedDetection(detection, position);
            follow.Reset(position);
            RegistrationRevision++;
            distance = Vector3.Distance(position, capturePose.position);
            acceptedCount++;
            rejectedCount--;
            world = position; validAt = Time.realtimeSinceStartup; state = "LIGHTER_LOCATED"; reason = "StereoDepth";
            Debug.Log($"[Tabletop] READY world={world:F4}; visual translation following enabled.");
            Debug.Log($"[Registration] bbox=({x1:F1},{y1:F1})-({x2:F1},{y2:F1}) height={registeredHeight:F4} " +
                $"bottom={RegisteredBottom:F4} camera={cameraOrigin:F4} captureHead={capturePose.position:F4}");
            Debug.Log($"[StereoYOLO] frame={pendingId} pixel=({u},{v}) z={depth:F4} world={world:F4} quality={quality:F3}");
            return true;
        }
        public void Invalidate(string reason)
        {
            if (Time.realtimeSinceStartup - lastLogAt > (state == reason ? 2f : .25f))
            { Debug.Log($"[StereoYOLO] state={reason} frame={pendingId}"); lastLogAt = Time.realtimeSinceStartup; }
            state = reason; validAt = -100;
        }
        void RecordStereoEvidence(string status, Rect box = default, float confidence = 0,
            StereoPatchMatcher.Estimate estimate = default, StereoPatchMatcher.Sample[] samples = null)
        {
            if (evidence == null) return;
            evidence.Record(new StereoFrameDiagnostics.Frame {
                status = status, frameId = pendingId, captureTimestampNs = captureTimestampNs,
                captureAgeMs = (Time.realtimeSinceStartup-capturedAt)*1000,
                roundTripMs = (Time.realtimeSinceStartup-sentAt)*1000, pairGapMs = pairGapMs,
                hasDetection = box.width > 0, jpegFlipped = sender.FlipVerticallyBeforeEncode,
                confidence = confidence, x1 = box.xMin, x2 = box.xMax, y1 = box.yMin, y2 = box.yMax,
                intrinsics = intrinsics, baseline = baseline, headPose = capturePose, cameraPose = cameraPose,
                estimate = estimate, samples = samples
            }, left, right, Time.realtimeSinceStartup);
        }
        bool captureTimeInvalid() => capturedAt <= resumeCaptureAfter;
        // Separate log line keeps Android logcat from truncating the existing
        // FollowPerf record. Only the summoned part of each window contributes.
        VisualFollowMetrics.Window ReportMotion(float now, bool end)
        {
            if (!motion.Active) return default;
            var m = motion.TakeWindow(now, end);
            Debug.Log($"[FollowMotion] seconds={m.seconds:F3} end={(end ? 1 : 0)} " +
                $"visualAccepted={m.Accepted} visualAcceptedHz={m.AcceptedHz:F2} localAccepted={m.localAccepted} " +
                $"positionChanged={m.positionChanged} positionChangedHz={m.ChangedHz:F2} deadbandHeld={m.deadbandHeld} unchanged={m.unchanged} " +
                $"maxMotionGapMs={m.maxMotionGapMs:F1} maxPositionGapMs={m.maxPositionGapMs:F1} " +
                $"smallBoxRejected={m.smallBoxRejected} narrowTried={m.narrowTried} narrowApplied={m.narrowApplied} " +
                $"depthRejected={m.depthRejected} invalidBoxRejected={m.invalidBoxRejected} " +
                $"rightOutOfView={m.rightOutOfView} depthConflict={m.depthConflict} fastCross={m.fastCross} " +
                $"outerTried={m.outerTried} outerApplied={m.outerApplied} " +
                $"localJumpRejected={m.localJumpRejected} " +
                $"localRecoveryCandidates={m.localRecoveryCandidates} localRecoveryHeld={m.localRecoveryHeld} localRecoveryApplied={m.localRecoveryApplied} " +
                $"frameRejected={m.frameRejected} confidenceRejected={m.confidenceRejected} duplicateRejected={m.duplicateRejected} " +
                $"travelRejected={m.travelRejected} edgeRejected={m.edgeRejected} confirming={m.confirming} " +
                $"localDepthRejected={m.localDepthRejected} localTravelRejected={m.localTravelRejected} localFollowRejected={m.localFollowRejected} " +
                $"previewEnds={m.previewEnds} previewRollback={m.previewRollback} previewRollbackMm={m.previewRollbackMm:F2} " +
                $"maxPreviewRollbackMm={m.maxPreviewRollbackMm:F2}");
            return m;
        }

        void RecordTrackingDiagnostics()
        {
            float now=Time.realtimeSinceStartup;
            if (metricsSince <= 0) { metricsSince = now; return; }
            float frameMs = Time.unscaledDeltaTime * 1000;
            frameTimes[rendered++] = frameMs;
            worstFrameMs = Mathf.Max(worstFrameMs, frameMs);
            float elapsed = now - metricsSince;
            if (elapsed >= 5f || rendered == frameTimes.Length)
            {
                // Unity Update intervals only. XR compositor timing must be measured on-device.
                Array.Sort(frameTimes, 0, rendered);
                float p95 = frameTimes[Mathf.CeilToInt(.95f * rendered) - 1];
                float p99 = frameTimes[Mathf.CeilToInt(.99f * rendered) - 1];
                int slowCount = (rendered + 99) / 100;
                float slowMs = 0;
                for (int i = rendered - slowCount; i < rendered; i++) slowMs += frameTimes[i];
                RecordFollowGap(now);
                Debug.Log($"[FollowPerf] updateHz={rendered/elapsed:F1} worstFrameMs={worstFrameMs:F1} " +
                    $"p95Ms={p95:F1} p99Ms={p99:F1} low1Hz={(slowMs > 0 ? 1000f*slowCount/slowMs : 0):F1} " +
                    $"sentHz={sent/elapsed:F1} replyHz={replies/elapsed:F1} acceptedHz={applied/elapsed:F1} " +
                    $"meanAcceptedAgeMs={(applied == 0 ? -1 : sumAppliedAgeMs/applied):F1} peakAcceptedAgeMs={maxAppliedAgeMs:F1} " +
                    $"depthCalls={measurements.Computations-lastDepthCount} cacheHits={measurements.Hits-lastCacheHits} confirming={confirming} " +
                    $"assocExtra={associationExtra} assocExtraApplied={associationExtraApplied} " +
                    $"assocSkipped={associationSkipped} assocChanged={associationChanged} " +
                    $"overlapTried={overlapTried} overlapApplied={overlapApplied} edgeRejected={edgeRejected} " +
                    $"emptyReplies={emptyReplies} localSearched={localSearched} localMatched={localMatched} " +
                    $"localDepth={localDepth} localApplied={localApplied} yoloApplied={applied-localApplied} " +
                    $"maxGapMs={recovery.maxGapMs:F1} extendedSearch={recovery.extendedSearch} extendedApplied={recovery.extendedApplied} " +
                    $"skipInactive={recovery.inactive} skipNoAnchor={recovery.noAnchor} skipPair={recovery.invalidPair} " +
                    $"skipTemplate={recovery.noTemplate} skipTexture={recovery.lowTexture} skipSuperseded={recovery.superseded} " +
                    $"skipOrder={recovery.outOfOrder} skipExpired={recovery.expired} skipLimit={recovery.exhausted} " +
                    $"localTravelRejected={recovery.travelRejected} localFollowRejected={recovery.followRejected} " +
                    $"overlapNone={recovery.noOverlap} overlapCompeting={recovery.competing} overlapAmbiguous={recovery.ambiguous} " +
                    $"overlapNoDepth={recovery.missingDepth} overlapConflict={recovery.travelConflict} " +
                    $"tieResolved={recovery.resolved} tieApplied={recovery.resolvedApplied} " +
                    $"dupChecks={recovery.duplicateChecks} dupNoDepth={recovery.duplicateNoDepth} " +
                    $"dupConflict={recovery.duplicateConflict} dupConfirmed={recovery.duplicateConfirmed} dupApplied={recovery.duplicateApplied} " +
                    $"leadFrames={recovery.leadFrames} bonusSearch={recovery.bonusSearch} bonusApplied={recovery.bonusApplied} " +
                    $"distantSearch={recovery.distantSearch} distantApplied={recovery.distantApplied}");
                var movement = ReportMotion(now, false);
                if (pipelineStereo)
                {
                    string age = applied > 0 ? $"{sumAppliedAgeMs/applied:F0}ms" : "--";
                    pipelineStatus = movement.seconds > 0
                        ? $"TX/RX/3D/Move Hz {sent/elapsed:F0}/{replies/elapsed:F0}/{movement.AcceptedHz:F0}/{movement.ChangedHz:F0}  {age}"
                        : $"TX/RX/3D Hz {sent/elapsed:F1}/{replies/elapsed:F1}/{applied/elapsed:F1}  {age}";
                    Debug.Log($"[StereoPipeline] queued={queued} sent={sent} replies={replies} peakPending={peakPending} " +
                        $"adaptiveSearch={recovery.adaptiveSearch} adaptiveApplied={recovery.adaptiveApplied} " +
                        $"previewSearches={previewSearches} previewMatches={previewMatches} " +
                        $"directQueued={directQueued} overlaySkipped={overlaySkipped} " +
                        $"sendErrors={sendErrors} expired={expiredRequests} rejected={rejectedReplies} " +
                        $"meanJpegMs={jpegMs/Mathf.Max(1,sent):F2} meanWriteMs={writeMs/Mathf.Max(1,sent):F2}");
                }
                ResetPipelineMetrics();
                ClearAssociationMetrics();
                lastDepthCount = measurements.Computations;
                lastCacheHits = measurements.Hits;
                rendered = sent = replies = applied = confirming = 0;
                sumAppliedAgeMs = maxAppliedAgeMs = worstFrameMs = 0;
                metricsSince = now;
            }
            if(!TargetLocated||now<diagnosticsAt)return;
            diagnosticsAt=now+2;
            Debug.Log($"[FollowMetrics] held={IsHeld} fallback={grip.UsingPalmFallback} reacquire={reacquiringVision} " +
                $"mode={followMode} trackSamples={follow.SampleCount} " +
                $"handGapMs={grip.HandGapMs:F1} filterGapMm={grip.FilterLagMm:F2} " +
                $"replyAgeMs={lastReplyAgeMs:F0} replyAgoMs={(lastReplyAt<0?-1:(now-lastReplyAt)*1000):F0} " +
                $"visionResidualMm={grip.VisionResidualMm:F1} vision={grip.VisionStatus} " +
                $"object={objectTrackStatus} score={appearance.LastScore:F2} objectAgoMs={(now-objectSeenAt)*1000:F0} " +
                $"ownership={ownership.Status} candidate={grip.IsHolding} contact={contact.Touching} attachments={grip.Attachments} fallbacks={grip.Fallbacks} release={grip.ReleaseReason}");
        }
        void TrackHeldObject(byte[] gray,byte[] other,XrCameraIntrinsics k,XrCameraExtrinsics e,float separation,Pose head,float captured)
        {
            objectTrackStatus="NO_TEMPLATE";
            if(!appearance.Ready)return;
            var camera=new Pose(new Vector3(e.pose.Position.X,e.pose.Position.Y,e.pose.Position.Z),
                new Quaternion(e.pose.Orientation.X,e.pose.Orientation.Y,e.pose.Orientation.Z,e.pose.Orientation.W).normalized);
            Vector3 headPoint=Quaternion.Inverse(head.rotation)*(grip.Position-head.position);
            Vector3 optical=StereoFusionGeometry.HeadToOptical(headPoint,camera);
            if(optical.z<.15f||optical.z>2)return;
            float fx=k.focalLength.X,fy=k.focalLength.Y,cx=k.principalPoint.X,cy=k.principalPoint.Y;
            Vector2 center=new Vector2(cx+fx*optical.x/optical.z,cy+fy*optical.y/optical.z);
            Vector2 size=new Vector2(fx*registeredWidth/optical.z,fy*registeredHeight/optical.z);
            objectTrackStatus="NO_APPEARANCE_MATCH";
            if(!appearance.Find(gray,new Rect(center-size*.5f,size),out var box))return;
            int sx=Mathf.Min(24,Mathf.FloorToInt(box.width*.3f)-5),sy=Mathf.Min(16,Mathf.FloorToInt(box.height*.3f)-4);
            if(sx<2||sy<2)return;
            var estimate=StereoPatchMatcher.EstimateDepth(gray,other,640,480,Mathf.RoundToInt(box.center.x),Mathf.RoundToInt(box.center.y),
                fx,separation,sx,sy);
            objectTrackStatus="NO_RELIABLE_OBJECT_DEPTH";
            if(!estimate.valid||estimate.acceptedSamples<5||estimate.confidence<.05f)return;
            float measuredHeight=box.height*estimate.depthMeters/fy;
            if(measuredHeight<registeredHeight*.65f||measuredHeight>registeredHeight*1.4f)return;
            Vector3 p=new Vector3((box.center.x-cx)*estimate.depthMeters/fx,(box.center.y-cy)*estimate.depthMeters/fy,estimate.depthMeters);
            Vector3 worldPoint=head.position+head.rotation*StereoFusionGeometry.OpticalToHead(p,camera);
            if(Vector3.Distance(worldPoint,grip.Position)>.09f)return;
            objectSeenAt=Time.realtimeSinceStartup;
            bool corrected=grip.Correct(worldPoint,captured,Time.realtimeSinceStartup,true,true);
            objectTrackStatus=grip.VisionStatus;
            if(corrected)Debug.Log($"[ObjectTrack] CORRECTED score={appearance.LastScore:F2} residual={grip.VisionResidualMm:F1}mm");
        }
        void UpdateFollowingHold()
        {
            if (appliedFollowMode != followMode)
            {
                ReportMotion(Time.realtimeSinceStartup, true);
                if (UsesVisualAverage && InteractionReady) motion.Begin(Time.realtimeSinceStartup);
                anchorManager?.EndHandPlacement();
                grip.Reset(); ownership.Reset(); contact.Reset();
                handDriving = holdFollowing = false;
                ClearRequests();
                resumeCaptureAfter = Time.realtimeSinceStartup;
                localTrack.Reset();
                lastFollowUpdate = -1;
                follow.Reset(InteractionPosition, TargetLocated);
                verifiedCaptureAt = float.NegativeInfinity;
                appliedFollowMode = followMode;
            }
            follow.AverageMeasurements = UsesVisualAverage;
            if (UsesVisualAverage) return;
            grip.Tick(Time.realtimeSinceStartup);
            if (IsHeld)
            {
                if (!handDriving)
                {
                    Debug.Log($"[PinchFollow] ATTACHED position={grip.Position:F4}");
                    ClearRequests();resumeCaptureAfter=Time.realtimeSinceStartup;reacquiringVision=false;
                }
                handDriving = true;
                // Reliable left-hand tracking remains the motion source during visual loss
                // and right-hand casting. Vision only corrects the captured grip offset.
                anchorManager?.SetHandPlacement(grip.Position);
                follow.Reset(grip.Position); holdFollowing = true;
                distance = trackedCamera != null ? Vector3.Distance(grip.Position,trackedCamera.position) : distance;
                return;
            }
            if (handDriving)
            {
                handDriving = false; anchorManager?.EndHandPlacement();
                reacquiringVision=true;
                follow.Reset(InteractionPosition,true);
                resumeCaptureAfter = Time.realtimeSinceStartup;
                Debug.Log($"[Handheld] RELEASE_OR_TRACKING_LOST reason={grip.ReleaseReason} position={InteractionPosition:F4}; confirming fresh vision.");
            }
            bool hold = tabletopLock.IsLocked && ProtectVision;
            if (hold && !holdFollowing)
            {
                Debug.Log($"[SummonPose] Hand hold bottom={CurrentBottom:F4} height={registeredHeight:F4} age={Time.realtimeSinceStartup-validAt:F2}");
            }
            if (hold)
            {
                ClearRequests();
                anchorManager?.HoldPlacement();
                follow.Reset(InteractionPosition,reacquiringVision);
                resumeCaptureAfter = Time.realtimeSinceStartup;
            }
            if (holdFollowing && !hold) resumeCaptureAfter = Time.realtimeSinceStartup;
            holdFollowing = hold;
        }
        void ResetPipelineMetrics()
        {
            queued = sendErrors = expiredRequests = rejectedReplies = peakPending = 0;
            directQueued = overlaySkipped = 0;
            previewSearches = previewMatches = 0;
            jpegMs = writeMs = 0;
        }

        void OnApplicationPause(bool value)
        {
            paused = value;
            pipelineStatus = "TX/RX/3D Hz: sampling";
            ResetPipelineMetrics();
            ResetInteraction();
            poseCount = poseNext = 0;
            ClearAssociationMetrics();
            metricsSince = worstFrameMs = sumAppliedAgeMs = maxAppliedAgeMs = 0;
            rendered = sent = replies = applied = confirming = 0;
            lastDepthCount = measurements.Computations;
            lastCacheHits = measurements.Hits;
            Invalidate(value ? "PAUSED" : "WAITING_FOR_STEREO");
        }
        void OnDestroy() { dismissWave?.Dispose(); Destroy(texture); clock?.Dispose(); }
    }
}


