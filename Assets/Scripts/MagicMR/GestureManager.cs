using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR.Hands;

namespace MagicMR
{
    /// <summary>
    /// Central gesture dispatch. Detectors call <see cref="Notify"/> directly
    /// (UnityEvent wiring was silently dropping events on device).
    /// </summary>
    [DefaultExecutionOrder(-50)]
    public class GestureManager : MonoBehaviour
    {
        public static GestureManager Instance { get; private set; }

        [Header("Study Session")]
        [SerializeField]
        string m_SubjectId = StudySpec.DefaultSubjectId;

        [SerializeField]
        string m_Condition = StudySpec.DefaultCondition;

        [SerializeField]
        int m_TrialId = StudySpec.DefaultTrialId;

        [SerializeField]
        bool m_AutoStartSession = true;

        [Header("Gesture Gating")]
        [SerializeField]
        EnabledDimensions m_EnabledDimensions = EnabledDimensions.All;

        [SerializeField]
        float m_GlobalCooldownSeconds = StudySpec.GlobalCooldownSeconds;

        [SerializeField]
        Handedness m_TrackedHand = Handedness.Right;

        [Header("References")]
        [SerializeField]
        PinchGestureDetector m_PinchDetector;

        [SerializeField]
        CircleGestureDetector m_CircleDetector;

        [SerializeField]
        SnapGestureDetector m_SnapDetector;

        [SerializeField]
        FistBurstGestureDetector m_FistBurstDetector;

        [SerializeField]
        TwoHandScaleGestureDetector m_ScaleDetector;

        [SerializeField]
        RealityEditor m_RealityEditor;

        float m_LastGestureTime = -999f;
        float m_BlockGesturesUntil;
        Vector3 m_LastHandPosition;
        bool m_HasHandPosition;
        public string LastGestureFeedback { get; private set; } = "No action yet";
        // Optional scene-local presentation override, after all recognition and reach checks.
        public System.Action<EditDimension, Vector3, bool> PresentEdit { get; set; }
        public bool IceActive { get; set; }
        public bool VoxelActive { get; set; }
        public bool CollageActive { get; set; }
        public bool CanStartTabletopSpell => !CollageActive && CanCastCollage;
        public bool CanCastCollage => !InFlight && !IceActive && !VoxelActive && Time.time>=m_BlockGesturesUntil &&
            Time.time-m_LastGestureTime>=TabletopGestureRules.RepeatCooldownSeconds;

        System.Func<bool> impact;
        TabletopInteractionBase destination;
        float arriveAt;
        SpellKind flying;
        public bool InFlight => impact != null;
        public SpellKind CurrentSpell => IceActive ? SpellKind.Freeze : VoxelActive ? SpellKind.Pixels :
            CollageActive ? SpellKind.Collage :
            m_RealityEditor ? RightHandSpellVfx.Kind(m_RealityEditor.ActiveDimension) : SpellKind.None;

        // Recognition reserves the action. The clock belongs to gameplay, so a missing
        // shader or disabled renderer cannot block an accepted transformation.
        public void Launch(SpellKind kind, TabletopInteractionBase table, Vector3 source,
            System.Func<bool> onArrival, Vector3 direction = default)
        {
            if (InFlight || !table || !isActiveAndEnabled || onArrival == null) return;
            flying = kind;
            destination = table;
            impact = onArrival;
            arriveAt = Time.unscaledTime + RightHandSpellVfx.Travel(kind);
            RightHandSpellVfx.GetOrCreate(gameObject).Release(kind, source, table.VisualPosition,
                Time.unscaledTime, direction, table);
        }

        public void CancelFlight()
        {
            if (InFlight) GetComponent<RightHandSpellVfx>()?.Clear();
            impact = null;
            destination = null;
        }

        void AdvanceFlight(float now)
        {
            if (!InFlight) return;
            if (!destination || !destination.isActiveAndEnabled || destination.IsDismissing ||
                !(flying == SpellKind.Summon ? destination.CanSummon : destination.InteractionReady))
            {
                CancelFlight();
                return;
            }
            if (now < arriveAt) return;
            var apply = impact;
            impact = null;
            destination = null;
            if (!apply()) GetComponent<RightHandSpellVfx>()?.Clear();
        }

#if XR_HANDS_1_1_OR_NEWER
        XRHandSubsystem m_HandSubsystem;
        static readonly List<XRHandSubsystem> s_HandSubsystems = new List<XRHandSubsystem>();
#endif

        public string SubjectId => m_SubjectId;
        public string Condition => m_Condition;
        public int TrialId => m_TrialId;

        void Awake()
        {
            Instance = this;
            ResolveReferences();
            Debug.Log("[MagicMR] GestureManager awake (direct Notify dispatch).", this);
        }

        void OnEnable()
        {
            Instance = this;
            BindDetectors();
#if XR_HANDS_1_1_OR_NEWER
            SubsystemManager.GetSubsystems(s_HandSubsystems);
            if (s_HandSubsystems.Count > 0)
                m_HandSubsystem = s_HandSubsystems[0];
#endif
        }

        void Start()
        {
            ResolveReferences();
            BindDetectors();
            FindFirstObjectByType<LighterAnchorManager>()?.BindPinchHoldListener();

            if (m_AutoStartSession && DataLogger.Instance != null)
                DataLogger.Instance.StartSession(m_SubjectId, m_Condition, m_TrialId);

            Debug.Log(
                $"[MagicMR] GestureManager ready editor={(m_RealityEditor != null)} " +
                $"pinch={(m_PinchDetector != null)} circle={(m_CircleDetector != null)} " +
                $"fist={(m_FistBurstDetector != null)} dims={m_EnabledDimensions}",
                this);
        }

        void OnDisable()
        {
            CancelFlight();
            GetComponent<RightHandSpellVfx>()?.Clear();
            UnbindDetectors();
            if (Instance == this)
                Instance = null;
        }

        void OnDestroy()
        {
            if (m_AutoStartSession && DataLogger.Instance != null && DataLogger.Instance.SessionActive)
                DataLogger.Instance.EndSession();
            if (Instance == this)
                Instance = null;
        }

        void OnApplicationPause(bool paused) { if (paused) CancelFlight(); }

        void Update()
        {
            AdvanceFlight(Time.unscaledTime);
#if XR_HANDS_1_1_OR_NEWER
            if (m_HandSubsystem == null)
            {
                SubsystemManager.GetSubsystems(s_HandSubsystems);
                if (s_HandSubsystems.Count > 0)
                {
                    m_HandSubsystem = s_HandSubsystems[0];
                    if (!m_HandSubsystem.running)
                        m_HandSubsystem.Start();
                }
            }
#endif
            SampleHandForLogging();
        }

        /// <summary>Called directly by gesture detectors (preferred over UnityEvent).</summary>
        public static void Notify(EditDimension dimension, string gestureName)
        {
            if (Instance == null)
                Instance = FindFirstObjectByType<GestureManager>();
            if (Instance == null)
            {
                Debug.LogWarning($"[MagicMR] GestureManager missing; dropped {gestureName}.");
                // Last-resort: apply on RealityEditor directly.
                var lighter = GameObject.Find("Lighter");
                var editor = lighter != null ? lighter.GetComponent<RealityEditor>() : null;
                editor?.ApplyDimension(dimension, Vector3.zero, false);
                return;
            }

            var unified = FindFirstObjectByType<TabletopGestureRecognizer>();
            if (unified != null && unified.isActiveAndEnabled &&
                !gestureName.StartsWith("tabletop_") && gestureName != "two_hand_spread") return;
            Instance.HandleGesture(dimension, gestureName);
        }

        void ResolveReferences()
        {
            var root = GameObject.Find("GestureDetectors");
            if (root != null)
            {
                m_PinchDetector ??= root.GetComponent<PinchGestureDetector>();
                m_CircleDetector ??= root.GetComponent<CircleGestureDetector>();
                m_SnapDetector ??= root.GetComponent<SnapGestureDetector>();
                m_FistBurstDetector ??= root.GetComponent<FistBurstGestureDetector>();
                if (m_FistBurstDetector == null)
                    m_FistBurstDetector = root.AddComponent<FistBurstGestureDetector>();
                m_ScaleDetector ??= root.GetComponent<TwoHandScaleGestureDetector>();
                if (m_ScaleDetector == null)
                    m_ScaleDetector = root.AddComponent<TwoHandScaleGestureDetector>();
            }

            if (m_RealityEditor == null)
            {
                var lighter = GameObject.Find("Lighter");
                if (lighter != null)
                    m_RealityEditor = lighter.GetComponent<RealityEditor>();
            }
        }

        public void RebindDetectors()
        {
            UnbindDetectors();
            ResolveReferences();
            BindDetectors();
            FindFirstObjectByType<LighterAnchorManager>()?.BindPinchHoldListener();
            Debug.Log("[MagicMR] GestureManager rebound.", this);
        }

        void BindDetectors()
        {
            if (FindFirstObjectByType<TabletopGestureRecognizer>() != null)
            {
                UnbindDetectors();
                if (m_PinchDetector != null) m_PinchDetector.enabled = false;
                if (m_CircleDetector != null) m_CircleDetector.enabled = false;
                if (m_SnapDetector != null) m_SnapDetector.enabled = false;
                if (m_FistBurstDetector != null) m_FistBurstDetector.enabled = false;
                // Scale is bimanual and intentionally remains separate from the
                // mutually-exclusive right-hand tabletop recognizer.
                if (m_ScaleDetector != null) m_ScaleDetector.enabled = true;
                return;
            }
            // Detectors call Notify() directly. Clear stale UnityEvent wiring so
            // scene leftovers cannot double-fire. Calibration is FSM-owned.
            if (m_PinchDetector != null)
            {
                SafeClear(m_PinchDetector.DetectedEvent);
                SafeClear(m_PinchDetector.HeldEvent);
            }

            if (m_CircleDetector != null)
                SafeClear(m_CircleDetector.DetectedEvent);


            if (m_SnapDetector != null)
            {
                SafeClear(m_SnapDetector.DetectedEvent);
                m_SnapDetector.enabled = false;
            }

            if (m_FistBurstDetector != null)
            {
                var poseBridge = PicoHandPoseGestureBridge.Instance ??
                                 FindFirstObjectByType<PicoHandPoseGestureBridge>();
                m_FistBurstDetector.enabled = poseBridge == null || !poseBridge.OwnsFistBurst;
                SafeClear(m_FistBurstDetector.DetectedEvent);
            }

            if (m_ScaleDetector != null)
                m_ScaleDetector.enabled = true;
        }

        void UnbindDetectors()
        {
            SafeClear(m_PinchDetector != null ? m_PinchDetector.DetectedEvent : null);
            SafeClear(m_PinchDetector != null ? m_PinchDetector.HeldEvent : null);
            SafeClear(m_CircleDetector != null ? m_CircleDetector.DetectedEvent : null);
            SafeClear(m_SnapDetector != null ? m_SnapDetector.DetectedEvent : null);
            SafeClear(m_FistBurstDetector != null ? m_FistBurstDetector.DetectedEvent : null);
        }

        static void SafeClear(UnityEngine.Events.UnityEvent evt)
        {
            evt?.RemoveAllListeners();
        }

        void HandleGesture(EditDimension dimension, string gestureName)
        {
            if (IceActive || VoxelActive || CollageActive || InFlight) return;
            if (Time.time < m_BlockGesturesUntil)
            {
                LastGestureFeedback = "Blocked: reset / action guard";
                Debug.Log($"[MagicMR] Gesture {gestureName} blocked (guard).");
                return;
            }

            // Strict FSM gating — Cooldown / CalibrationReady / FollowingHand /
            // requireRightHandRelease all drop 4D edits here.
            var fsm = MRGestureController.Instance;
            if (fsm != null && !fsm.CanAcceptEditGesture(dimension))
            {
                Debug.Log(
                    $"[MagicMR] Gesture {gestureName} blocked (FSM state={fsm.State}, " +
                    $"requireRelease={fsm.RequireRightHandRelease}).");
                return;
            }

            if (fsm == null)
            {
                // Legacy fallback when FSM is missing from the scene.
                if (dimension == EditDimension.Appearance)
                {
                    var anchor = m_RealityEditor != null
                        ? m_RealityEditor.GetComponent<LighterAnchorManager>()
                        : FindFirstObjectByType<LighterAnchorManager>();
                    if (anchor != null && !anchor.IsCalibrated)
                    {
                        Debug.Log("[MagicMR] Appearance blocked (not calibrated yet).");
                        return;
                    }
                }

            }

            Debug.Log($"[MagicMR] Gesture detected: {gestureName} -> {dimension}");

            if (!IsDimensionEnabled(dimension))
            {
                LastGestureFeedback = "Disabled: " + dimension;
                LogGesture($"{gestureName}_blocked", dimension, "dimension_disabled");
                return;
            }

            var table = FindFirstObjectByType<TabletopInteractionBase>();
            bool tabletopMode = table != null;
            float cooldown = tabletopMode ? TabletopGestureRules.RepeatCooldownSeconds : m_GlobalCooldownSeconds;
            if (Time.time - m_LastGestureTime < cooldown)
            {
                LastGestureFeedback = "Cooldown: " + dimension;
                Debug.Log($"[MagicMR] {gestureName} blocked: cooldown");
                LogGesture($"{gestureName}_blocked", dimension, "cooldown");
                return;
            }

            if (m_RealityEditor == null)
            {
                ResolveReferences();
                if (m_RealityEditor == null)
                {
                    Debug.LogWarning("[GestureManager] RealityEditor not found.", this);
                    return;
                }
            }

            // Optional proximity / targeting gate (BridgeTest). Absent in MagicMR → no-op.
            // Prefer pinch index tip (Appearance / recent pinch samples), else tracked palm.
            var queryPos = m_LastHandPosition;
            var hasQuery = m_HasHandPosition;
            if (m_PinchDetector != null)
            {
                var tip = m_PinchDetector.LastIndexTipPosition;
                var pinch = m_PinchDetector.LastPinchPosition;
                if (tip.sqrMagnitude > 0.0001f)
                {
                    queryPos = tip;
                    var camera = Camera.main;
                    if (camera != null && camera.transform.parent != null)
                        queryPos = camera.transform.parent.TransformPoint(queryPos);
                    hasQuery = true;
                }
                else if (pinch.sqrMagnitude > 0.0001f)
                {
                    queryPos = pinch;
                    hasQuery = true;
                }
            }

            var gate = FindFirstObjectByType<GestureTargetGateBase>();
#if XR_HANDS_1_1_OR_NEWER
            if (tabletopMode)
            {
                // A cached pinch sample can survive lost tracking. Tabletop casts
                // require a currently tracked right index in world coordinates.
                hasQuery = false;
                if (m_HandSubsystem != null && m_HandSubsystem.rightHand.isTracked &&
                    m_HandSubsystem.rightHand.GetJoint(XRHandJointID.IndexTip).TryGetPose(out var tipPose))
                {
                    var camera = Camera.main;
                    var root = camera != null ? camera.transform.parent : null;
                    queryPos = root != null ? root.TransformPoint(tipPose.position) : tipPose.position;
                    hasQuery = true;
                }
            }
#endif
            var tabletopRecognizer = FindFirstObjectByType<TabletopGestureRecognizer>();
            if (tabletopRecognizer != null)
            {
                queryPos = tabletopRecognizer.QueryPosition;
                hasQuery = tabletopRecognizer.HasFreshHand;
            }
            if (gate != null && !gate.Allow(dimension, gestureName, queryPos, hasQuery))
            {
                LastGestureFeedback = "Blocked: target / hand distance";
                LogGesture($"{gestureName}_blocked", dimension, "target_gate");
                return;
            }

            if (tabletopMode && PresentEdit == null && dimension == EditDimension.Scale &&
                m_RealityEditor.InteriorVisible) return;
            m_LastGestureTime = Time.time;

            if (dimension == EditDimension.Deconstruction)
            {
                m_PinchDetector?.SuppressTapFor(tabletopMode ? TabletopGestureRules.RepeatCooldownSeconds : 1.0f);
                m_BlockGesturesUntil = Time.time + (tabletopMode ? TabletopGestureRules.RepeatCooldownSeconds : 0.5f);
            }

            fsm?.NotifyEditAccepted(dimension);

            var distance = m_RealityEditor.GetHandDistance(queryPos, hasQuery);
            if (tabletopMode && tabletopRecognizer && PresentEdit == null && table.InteractionReady)
            {
                var kind = RightHandSpellVfx.Kind(dimension);
                if (dimension == EditDimension.Scale && m_RealityEditor.AtScaleLimit) kind = SpellKind.Interior;
                var fx = RightHandSpellVfx.GetOrCreate(gameObject);
                LastGestureFeedback = "Casting: " + dimension;
                Launch(kind, table, fx.Source(kind, queryPos), () =>
                {
                    if (!m_RealityEditor || IceActive || VoxelActive) return false;
                    ApplyAcceptedEdit(dimension, gestureName, queryPos, hasQuery, distance);
                    return true;
                });
                return;
            }
            ApplyAcceptedEdit(dimension, gestureName, queryPos, hasQuery, distance);
            RightHandSpellVfx.GetOrCreate(gameObject).Cast(dimension,
                m_RealityEditor.transform.position, queryPos, hasQuery);
        }

        void ApplyAcceptedEdit(EditDimension dimension, string gestureName, Vector3 queryPos, bool hasQuery, float distance)
        {
            if (PresentEdit != null) PresentEdit(dimension, queryPos, hasQuery);
            else m_RealityEditor.ApplyDimension(dimension, queryPos, hasQuery);
            LastGestureFeedback = "Applied: " + dimension;
            if (dimension == EditDimension.Scale && m_RealityEditor.InteriorVisible)
                LastGestureFeedback = "Internal view: schematic";
            LogGesture($"{gestureName}_triggered", dimension, distance: distance);
        }

        void LogGesture(string eventType, EditDimension dimension, string notes = "", float distance = -1f)
        {
            if (DataLogger.Instance == null)
                return;

            var velocity = m_RealityEditor != null ? m_RealityEditor.CurrentVelocity : 0f;
            var stateDuration = m_RealityEditor != null ? m_RealityEditor.CurrentStateDuration : 0f;
            DataLogger.Instance.LogEvent(
                eventType,
                dimension,
                distance,
                velocity,
                stateDuration,
                m_HasHandPosition ? m_LastHandPosition : (Vector3?)null,
                notes);
        }

        bool IsDimensionEnabled(EditDimension dimension)
        {
            var flag = (EnabledDimensions)(int)dimension;
            return flag != EnabledDimensions.None && (m_EnabledDimensions & EnabledDimensions.All & flag) == flag;
        }

        void SampleHandForLogging()
        {
#if XR_HANDS_1_1_OR_NEWER
            // Always keep a world-space palm sample for targeting gates / ApplyDimension,
            // even when DataLogger is absent (BridgeTest).
            if (m_HandSubsystem == null)
                return;

            var hand = m_TrackedHand == Handedness.Left ? m_HandSubsystem.leftHand : m_HandSubsystem.rightHand;
            if (!hand.isTracked)
            {
                m_HasHandPosition = false;
                return;
            }

            if (!hand.GetJoint(XRHandJointID.Palm).TryGetPose(out var palmPose))
                return;

            m_LastHandPosition = palmPose.position;
            m_HasHandPosition = true;

            if (DataLogger.Instance != null && m_RealityEditor != null)
                DataLogger.Instance.LogHandTrajectory(m_LastHandPosition, m_RealityEditor.transform.position);
#endif
        }

        public void ConfigureSession(string subjectId, string condition, int trialId, EnabledDimensions enabledDimensions)
        {
            m_SubjectId = subjectId;
            m_Condition = condition;
            m_TrialId = trialId;
            m_EnabledDimensions = enabledDimensions;
        }

        public void SetEnabledDimensions(EnabledDimensions enabledDimensions)
        {
            m_EnabledDimensions = enabledDimensions;
        }

        public void SetConditionLabel(string condition)
        {
            m_Condition = condition;
        }

        public void NotifyStudyReset()
        {
            CancelFlight();
            GetComponent<RightHandSpellVfx>()?.Clear();
            FindFirstObjectByType<TabletopGestureRecognizer>()?.ResetRecognition();
            LastGestureFeedback = "Reset - wait for READY";
            m_BlockGesturesUntil = Time.time + 0.75f;
            m_LastGestureTime = Time.time;
        }

        public void BeginTrial(int trialId)
        {
            m_TrialId = trialId;
            DataLogger.Instance?.SetTrial(trialId);
            m_RealityEditor?.ResetTarget();
        }
    }
}
