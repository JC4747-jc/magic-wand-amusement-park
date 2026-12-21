using System.Collections;
using UnityEngine;

namespace MagicMR
{
    public enum EditDimension
    {
        None = 0,
        Appearance = 1,
        Agency = 2,
        // Bit 4 is retired. Preserve serialized values for the remaining effects.
        Deconstruction = 8,
        Scale = 16
    }

    [System.Flags]
    public enum EnabledDimensions
    {
        None = 0,
        Appearance = EditDimension.Appearance,
        Agency = EditDimension.Agency,
        Deconstruction = EditDimension.Deconstruction,
        Scale = EditDimension.Scale,
        All = Appearance | Agency | Deconstruction | Scale
    }

    /// <summary>
    /// Four-dimensional reality editing controller for MR study targets.
    /// Appearance (Pinch), Agency (Double tap), Deconstruction (Fist→Open).
    /// </summary>
    public class RealityEditor : MonoBehaviour
    {
        [Header("Appearance")]
        [SerializeField]
        Renderer m_TargetRenderer;

        [SerializeField]
        Material m_BurntMaterial;

        [SerializeField]
        AudioSource m_AudioSource;

        [SerializeField]
        AudioClip m_BurnSfx;

        [Header("Agency")]
        [SerializeField]
        Animator m_AgencyAnimator;

        [SerializeField]
        string m_AliveBoolParameter = StudySpec.AliveBoolParameter;

        [SerializeField]
        GameObject m_EyesObject;

        [SerializeField]
        float m_IdlePulseSpeed = StudySpec.IdlePulseSpeed;

        [SerializeField]
        float m_IdlePulseScale = StudySpec.IdlePulseScale;

        [Header("Deconstruction")]
        [SerializeField]
        ParticleSystem m_DeconstructionVfx;

        [SerializeField]
        GameObject m_FlowerPrefab;

        [SerializeField]
        float m_DeconstructionDelay = StudySpec.DeconstructionDelay;

        Material m_OriginalMaterial;
        Material[] m_OriginalChildMaterials;
        Renderer[] m_AllRenderers;
        Vector3 m_BaseScale;
        float m_CurrentScaleMultiplier = 1f;
        LighterInteriorView m_InteriorView;
        public bool InteriorVisible => m_InteriorView != null && m_InteriorView.Visible;
        Vector3 m_InitialPosition;
        Rigidbody m_Rigidbody;
        EditDimension m_ActiveDimension = EditDimension.None;
        float m_StateEnterTime;
        Coroutine m_DeconstructionCoroutine;
        ParticleSystem m_FlowerBurst;
        GameObject m_SpawnedFlower;
        Vector3 m_FlowerSupportPoint;
        float m_FlowerHeight = .11f;
        Vector3 m_FlowerLighterSize = new Vector3(.025f,.08f,.012f);
        bool m_IsDeconstructed;
        ParticleSystem m_SmokeParticles;
        float m_LastGrowlTime;
        float m_HeatUntil;
        const float BurnDuration = 2.5f;
        MeshFilter m_CharBody;
        Mesh m_CleanBody;
        bool m_Reheating;
        MaterialPropertyBlock m_HeatProperties;
        void SampleBurn(float elapsed)
        {
            float heat = 1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(1.05f, BurnDuration, elapsed));
            SetHeat(heat, m_Reheating ? 1f : Mathf.Clamp01(elapsed / 1.26f));
        }

        void SetHeat(float heat, float progress = 1f)
        {
            if (m_AllRenderers == null) return;
            m_HeatProperties ??= new MaterialPropertyBlock();
            foreach (var renderer in m_AllRenderers)
            {
                if (renderer == null) continue;
                renderer.GetPropertyBlock(m_HeatProperties);
                m_HeatProperties.SetFloat("_Heat", heat);
                m_HeatProperties.SetFloat("_BurnProgress", progress);
                renderer.SetPropertyBlock(m_HeatProperties);
            }
        }
        public EditDimension ActiveDimension => m_ActiveDimension;
        public bool AtScaleLimit => m_CurrentScaleMultiplier >= StudySpec.ScaleMaxMultiplier - .0001f;
        // The stereo scene supplies a separate rig around the passthrough image.
        public bool PhysicalLife { get; set; }
        public bool IsDeconstructed => m_IsDeconstructed;
        public float CurrentStateDuration => m_ActiveDimension == EditDimension.None ? 0f : Time.time - m_StateEnterTime;
        public float CurrentVelocity =>
            m_Rigidbody != null ? m_Rigidbody.linearVelocity.magnitude : 0f;


        void Awake()
        {
            CacheRenderers();

            if (m_TargetRenderer != null)
                m_OriginalMaterial = m_TargetRenderer.sharedMaterial;

            m_BaseScale = transform.localScale;
            m_InitialPosition = transform.position;

            m_Rigidbody = GetComponent<Rigidbody>();
            if (m_Rigidbody == null)
            {
                m_Rigidbody = gameObject.AddComponent<Rigidbody>();
                m_Rigidbody.useGravity = false;
                m_Rigidbody.constraints = RigidbodyConstraints.FreezeRotation;
            }

            m_Rigidbody.linearDamping = 10f;

            EnsureAudioSource();
            EnsureAgencyEyes();
            m_IdlePulseSpeed = StudySpec.IdlePulseSpeed;
            m_IdlePulseScale = StudySpec.IdlePulseScale;
            if (m_BurnSfx == null)
                m_BurnSfx = Resources.Load<AudioClip>("MagicMR/BurnSizzle");

            if (m_EyesObject != null)
                m_EyesObject.SetActive(false);
        }

        void EnsureAudioSource()
        {
            if (m_AudioSource == null)
                m_AudioSource = GetComponent<AudioSource>();
            if (m_AudioSource == null)
                m_AudioSource = gameObject.AddComponent<AudioSource>();
            m_AudioSource.playOnAwake = false;
            m_AudioSource.loop = false;
            m_AudioSource.spatialBlend = 0.6f;
            if (m_AudioSource.isPlaying)
                m_AudioSource.Stop();
        }

        void EnsureAgencyEyes()
        {
            if (m_EyesObject == null)
            {
                var existing = transform.Find("AgencyEyes");
                if (existing != null)
                    m_EyesObject = existing.gameObject;
            }

            if (m_EyesObject != null)
                return;

            m_EyesObject = new GameObject("AgencyEyes");
            m_EyesObject.transform.SetParent(transform, false);
            m_EyesObject.transform.localPosition = new Vector3(0f, 0.55f, 0.35f);

            CreateEyeQuad(m_EyesObject.transform, "Eye_L", new Vector3(-0.1f, 0f, 0f));
            CreateEyeQuad(m_EyesObject.transform, "Eye_R", new Vector3(0.1f, 0f, 0f));
            m_EyesObject.SetActive(false);
        }

        static void CreateEyeQuad(Transform parent, string name, Vector3 localPos)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Quad);
            go.name = name;
            go.transform.SetParent(parent, false);
            go.transform.localPosition = localPos;
            go.transform.localScale = new Vector3(0.1f, 0.075f, 1f);
            Destroy(go.GetComponent<Collider>());

            var mat = new Material(Shader.Find("Universal Render Pipeline/Unlit") ?? Shader.Find("Unlit/Color"));
            var color = new Color(1f, 0.12f, 0.05f, 1f);
            if (mat.HasProperty("_BaseColor"))
                mat.SetColor("_BaseColor", color);
            if (mat.HasProperty("_Color"))
                mat.SetColor("_Color", color);
            go.GetComponent<Renderer>().sharedMaterial = mat;
        }

        void CacheRenderers()
        {
            if (m_TargetRenderer == null)
                m_TargetRenderer = GetComponentInChildren<Renderer>();

            m_AllRenderers = GetComponentsInChildren<Renderer>(true);
            m_OriginalChildMaterials = new Material[m_AllRenderers.Length];
            for (var i = 0; i < m_AllRenderers.Length; i++)
                m_OriginalChildMaterials[i] = m_AllRenderers[i] != null ? m_AllRenderers[i].sharedMaterial : null;
        }

        void Update()
        {
            if (m_HeatUntil > 0)
            {
                SampleBurn(BurnDuration - (m_HeatUntil - Time.time));
                if (Time.time >= m_HeatUntil) m_HeatUntil = 0;
            }
            if (m_ActiveDimension == EditDimension.Agency && !PhysicalLife)
            {
                ApplyIdlePulse();
                MaybePlayGrowl();
            }

            if (m_SpawnedFlower != null)
                UpdateFlowerPose();
        }

        void MaybePlayGrowl()
        {
            if (m_AudioSource == null || Time.time - m_LastGrowlTime < 2.2f)
                return;

            // Growl near pulse peaks for "alive" feel.
            var phase = Mathf.Sin(Time.time * m_IdlePulseSpeed);
            if (phase < 0.85f)
                return;

            m_LastGrowlTime = Time.time;
            m_AudioSource.PlayOneShot(MagicMRAudioFactory.Growl, 0.28f);
        }

        void UpdateFlowerPose()
        {
            // Rotate about the grounded stem, without lifting it off the former lighter base.
            var flower = m_SpawnedFlower.transform;
            flower.RotateAround(m_FlowerSupportPoint, flower.up, 18f * Time.deltaTime);
        }

        void FixedUpdate()
        {
            ClampToLeash();
        }

        void ClampToLeash()
        {
            if (m_Rigidbody == null || m_IsDeconstructed)
                return;

            var anchor = GetComponent<LighterAnchorManager>();
            if (anchor != null && anchor.IsFollowingHand)
                return;

            var offset = transform.position - m_InitialPosition;
            const float maxDistance = .6f;
            if (offset.magnitude <= maxDistance)
                return;

            var clamped = m_InitialPosition + offset.normalized * maxDistance;
            m_Rigidbody.position = clamped;
            m_Rigidbody.linearVelocity *= 0.1f;
        }

        public void ApplyDimension(EditDimension dimension, Vector3 handPosition, bool hasHandPosition)
        {
            if (dimension==EditDimension.None || ((EnabledDimensions)dimension & EnabledDimensions.All)==0) return;
            // Phase 2 gesture-pipeline validation: confirms gate did not block this call.
            Debug.Log($"[Phase2] RealityEditor.ApplyDimension: dimension={dimension}", this);

            // Coming back from flower: destroy flower and restore lighter before
            // applying a new dimension (except another deconstruction).
            if (m_IsDeconstructed && dimension != EditDimension.Deconstruction)
                RestoreFromDeconstruction();

            switch (dimension)
            {
                case EditDimension.Appearance:
                    TriggerAppearance();
                    break;
                case EditDimension.Agency:
                    TriggerAgency();
                    break;
                case EditDimension.Deconstruction:
                    TriggerDeconstruction();
                    break;
                case EditDimension.Scale:
                    TriggerScale();
                    break;
            }

            if (hasHandPosition && DataLogger.Instance != null)
            {
                DataLogger.Instance.LogEvent(
                    "dimension_applied",
                    dimension,
                    Vector3.Distance(handPosition, transform.position),
                    CurrentVelocity,
                    CurrentStateDuration);
            }
        }

        public float GetHandDistance(Vector3 handPosition, bool hasHandPosition)
        {
            return hasHandPosition ? Vector3.Distance(handPosition, transform.position) : -1f;
        }

        public void SyncWorldAnchor(Vector3 worldPosition)
        {
            var delta = worldPosition - m_InitialPosition;
            m_InitialPosition = worldPosition;
            if (m_IsDeconstructed) m_FlowerSupportPoint += delta;
            if (m_SpawnedFlower != null)
            {
                m_SpawnedFlower.transform.position += delta;
            }
        }

        // Tracking rotation is applied before the binder transports the registered root.
        // Rotate around the OLD root here; SyncWorldAnchor adds its displacement once.
        public void RotateWorldEffects(Quaternion delta)
        {
            if (!m_IsDeconstructed) return;
            m_FlowerSupportPoint = m_InitialPosition + delta * (m_FlowerSupportPoint - m_InitialPosition);
            if (m_SpawnedFlower == null) return;
            var flower = m_SpawnedFlower.transform;
            flower.position = m_InitialPosition + delta * (flower.position - m_InitialPosition);
            flower.rotation = delta * flower.rotation;
        }

        /// <summary>
        /// Re-show the lighter only if it was not intentionally deconstructed.
        /// Calibration must not resurrect a flower+lighter double state.
        /// </summary>
        public void EnsureVisible()
        {
            if (PhysicalLife && m_ActiveDimension == EditDimension.Agency) return;
            if (InteriorVisible) return;
            if (m_IsDeconstructed)
            {
                Debug.Log("[MagicMR] EnsureVisible skipped (deconstructed / flower active).", this);
                return;
            }

            SetAllRenderersEnabled(true);
            gameObject.SetActive(true);
        }

        public void TriggerAppearance()
        {
            EnterState(EditDimension.Appearance);
            SetAllRenderersEnabled(true);

            if (m_BurntMaterial != null)
            {
                var burntMetal = Resources.Load<Material>("MagicMR/BurntMetal");
                m_Reheating = m_CharBody != null;
                m_HeatProperties ??= new MaterialPropertyBlock();
                for (int i = 0; i < m_AllRenderers.Length; i++)
                {
                    var renderer = m_AllRenderers[i];
                    if (renderer == null) continue;
                    var original = m_OriginalChildMaterials[i];
                    bool isMetal = original != null && original.HasProperty("_Metallic") && original.GetFloat("_Metallic") > .5f;
                    var filter = renderer.GetComponent<MeshFilter>();
                    var part = filter != null && filter.sharedMesh != null ? filter.sharedMesh.name : "";
                    if (part == "RoundedBody" && m_CharBody == null)
                    {
                        var relief = Resources.Load<Mesh>("MagicMR/CharredBody");
                        if (relief != null)
                        {
                            m_CharBody = filter;
                            m_CleanBody = filter.sharedMesh;
                            filter.sharedMesh = relief;
                        }
                    }
                    renderer.sharedMaterial = isMetal && burntMetal != null ? burntMetal : m_BurntMaterial;
                    renderer.GetPropertyBlock(m_HeatProperties);
                    m_HeatProperties.SetFloat("_Part", part == "WindShield" ? 1 : part == "SerratedWheel" ? 2 :
                        part == "ThumbLever" ? 3 : part.StartsWith("Vent") ? 4 : part == "Collar" || part == "BaseSeam" ? 5 : 0);
                    m_HeatProperties.SetColor("_OriginalTint", original != null && original.HasProperty("_BaseColor")
                        ? original.GetColor("_BaseColor") : new Color(1f,.24f,.015f));
                    renderer.SetPropertyBlock(m_HeatProperties);
                }

                Debug.Log("[MagicMR] Appearance: burnt material applied.", this);
            }
            else
            {
                Debug.LogWarning("[MagicMR] Appearance: burnt material missing.", this);
            }

            m_HeatUntil = Time.time + BurnDuration;
            SampleBurn(0);
            PlayAppearanceVfx();

            if (m_AudioSource != null)
            {
                if (m_BurnSfx != null)
                    m_AudioSource.PlayOneShot(m_BurnSfx);
                else
                    m_AudioSource.PlayOneShot(MagicMRAudioFactory.Whoosh, 0.35f);
            }
        }

        void PlayAppearanceVfx()
        {
            if (m_SmokeParticles == null)
                m_SmokeParticles = MagicMRVfxFactory.CreateSmoke(transform);

            m_SmokeParticles.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            m_SmokeParticles.Play();
        }

        public void TriggerAgency()
        {
            EnterState(EditDimension.Agency);
            if (PhysicalLife)
            {
                SetAllRenderersEnabled(false);
                return;
            }
            SetAllRenderersEnabled(true);
            EnsureAgencyEyes();

            if (m_EyesObject != null)
                m_EyesObject.SetActive(true);

            if (m_AgencyAnimator != null && !string.IsNullOrEmpty(m_AliveBoolParameter))
                m_AgencyAnimator.SetBool(m_AliveBoolParameter, true);

            if (m_AudioSource != null)
                m_AudioSource.PlayOneShot(MagicMRAudioFactory.Growl, 0.4f);

            Debug.Log("[MagicMR] Agency: alive / pulse + eyes.", this);
        }

        public void TriggerDeconstruction()
        {
            EnterState(EditDimension.Deconstruction);
            MeasureFlowerSupport();
            if (m_DeconstructionCoroutine != null)
                StopCoroutine(m_DeconstructionCoroutine);
            m_DeconstructionCoroutine = StartCoroutine(DeconstructionRoutine());
        }

        void MeasureFlowerSupport()
        {
            // Measure in the lighter's axes. A world AABB grows with yaw and puts
            // the foot off centre when tilted. Undo virtual enlargement about the root.
            var toAxes = Matrix4x4.TRS(transform.position, transform.rotation, Vector3.one).inverse;
            if (TryMeshBounds(m_AllRenderers, out var lighterBounds, toAxes, m_CharBody, m_CleanBody))
            {
                var foot = lighterBounds.center;
                foot.y = lighterBounds.min.y;
                m_FlowerSupportPoint = transform.position + transform.rotation * (foot / m_CurrentScaleMultiplier);
                m_FlowerLighterSize = lighterBounds.size / m_CurrentScaleMultiplier;
                m_FlowerHeight = Mathf.Clamp(m_FlowerLighterSize.y * 1.4f, .10f, .12f);
            }
            else m_FlowerSupportPoint = transform.position;

        }

        IEnumerator DeconstructionRoutine()
        {
            if (m_AudioSource != null)
                m_AudioSource.PlayOneShot(MagicMRAudioFactory.Shatter, 0.85f);

            if (m_DeconstructionVfx != null)
            {
                if (m_FlowerBurst) Destroy(m_FlowerBurst.gameObject);
                m_FlowerBurst = Instantiate(m_DeconstructionVfx, transform.position, transform.rotation);
                Destroy(m_FlowerBurst.gameObject, m_DeconstructionDelay + 1f);
            }

            if (m_EyesObject != null)
                m_EyesObject.SetActive(false);

            m_IsDeconstructed = true;

            yield return new WaitForSeconds(m_DeconstructionDelay);

            // Exchange the two opaque silhouettes in one frame, including during the delay.
            SpawnFlower();
            if (m_SpawnedFlower != null) SetAllRenderersEnabled(false);
            Debug.Log("[MagicMR] Deconstruction: flower spawned, lighter hidden.", this);
        }

        void SpawnFlower()
        {
            if (m_FlowerPrefab == null)
            {
                Debug.LogWarning("[MagicMR] Flower prefab missing.", this);
                return;
            }

            if (m_SpawnedFlower != null)
                Destroy(m_SpawnedFlower);

            m_SpawnedFlower = Instantiate(m_FlowerPrefab, m_FlowerSupportPoint, transform.rotation);
            FitFlowerHeight(m_SpawnedFlower.transform, m_FlowerHeight);
            CoverLighterWithStem(m_SpawnedFlower.transform, m_FlowerLighterSize);
            AlignFlowerBase(m_SpawnedFlower.transform, m_FlowerSupportPoint);
            MagicMRVfxFactory.CreateGoldDust(m_SpawnedFlower.transform);
            var blossom = m_SpawnedFlower.transform.Find("Blossom");
            if (blossom != null) blossom.gameObject.AddComponent<MagicMRBloomReveal>();
            Debug.Log($"[MagicMR] Flower base aligned to lighter bottom={m_FlowerSupportPoint:F4} (no vertical bob).");
        }

        public void TriggerScale()
        {
            EnterState(EditDimension.Scale);
            // Reaching the cap and opening the interior are separate actions.
            if (AtScaleLimit)
            {
                if (InteriorVisible) return;
                m_InteriorView ??= new LighterInteriorView(transform, m_AllRenderers, m_CharBody, m_CleanBody);
                m_InteriorView.Show();
                SetAllRenderersEnabled(false);
                DataLogger.Instance?.LogEvent("interior_revealed", EditDimension.Scale,
                    -1f, CurrentVelocity, CurrentStateDuration, notes: "schematic;scale=3");
                if (m_AudioSource != null)
                    m_AudioSource.PlayOneShot(MagicMRAudioFactory.Whoosh, .45f);
                return;
            }
            SetAllRenderersEnabled(true);

            var previous = m_CurrentScaleMultiplier;
            m_CurrentScaleMultiplier = Mathf.Min(
                StudySpec.ScaleMaxMultiplier,
                previous * StudySpec.ScaleStepMultiplier);

            // Monotonic by construction: Scale can increase or remain capped, never shrink.
            var target = Vector3.Scale(m_BaseScale, Vector3.one * m_CurrentScaleMultiplier);
            transform.localScale = new Vector3(
                Mathf.Max(transform.localScale.x, target.x),
                Mathf.Max(transform.localScale.y, target.y),
                Mathf.Max(transform.localScale.z, target.z));

            if (m_AudioSource != null)
                m_AudioSource.PlayOneShot(MagicMRAudioFactory.Whoosh, 0.45f);

            Debug.Log($"[MagicMR] Scale: grew from {previous:F2}x to {m_CurrentScaleMultiplier:F2}x.", this);
        }
        public void RegisterVisualBounds(Vector3 bottom, float height)
        {
            if (m_AllRenderers == null || m_AllRenderers.Length == 0) CacheRenderers();
            if (!TryMeshBounds(m_AllRenderers, out var bounds, null, m_CharBody, m_CleanBody) || bounds.size.y < .0001f) return;
            transform.localScale *= height / bounds.size.y;
            transform.position += bottom - MeshBottomCenter(m_AllRenderers, transform.position, m_CharBody, m_CleanBody);
            // Reset/Agency must restore the registered size and root offset, not the authored placeholder.
            m_BaseScale = transform.localScale;
            m_InitialPosition = transform.position;
            Debug.Log($"[Registration] virtual bottom={MeshBottomCenter(m_AllRenderers, transform.position, m_CharBody, m_CleanBody):F4} root={transform.position:F4} scale={m_BaseScale:F4}");
        }

        public static void AlignFlowerBase(Transform flower, Vector3 supportPoint)
        {
            var basePoint = flower.Find("Base");
            if (basePoint != null) { flower.position += supportPoint - basePoint.position; return; }
            // The stem is the contact point; asymmetric petals must not shift the base sideways.
            var stem = flower.Find("Stem");
            var source = stem != null ? stem : flower;
            var bottom = MeshBottomCenter(source.GetComponentsInChildren<Renderer>(true), flower.position);
            flower.position += supportPoint - bottom;
        }

        public static void FitFlowerHeight(Transform flower, float height)
        {
            if (TryMeshBounds(flower.GetComponentsInChildren<Renderer>(true), out var bounds) && bounds.size.y > .0001f)
                flower.localScale *= Mathf.Clamp(height, .10f, .12f) / bounds.size.y;
        }

        public static void CoverLighterWithStem(Transform flower, Vector3 lighterSize)
        {
            var stem = flower.Find("Stem");
            if (stem == null) return;
            var filter = stem.GetComponent<MeshFilter>();
            if (filter == null || filter.sharedMesh == null) return;
            // Preserve coverage for every yaw of the rotating flower. Enlarge the bloom
            // and leaves together with the stem, rather than inflating only the stem.
            float diameter = Mathf.Max(.018f,new Vector2(lighterSize.x,lighterSize.z).magnitude + .004f);
            Vector3 size = filter.sharedMesh.bounds.size;
            Vector3 parentScale = flower.lossyScale;
            var scale = stem.localScale;
            scale.x = diameter / Mathf.Max(.0001f,size.x*Mathf.Abs(parentScale.x));
            scale.z = diameter / Mathf.Max(.0001f,size.z*Mathf.Abs(parentScale.z));
            float newHeight = Mathf.Max(.05f,lighterSize.y+.006f);
            scale.y = newHeight / Mathf.Max(.0001f,size.y*Mathf.Abs(parentScale.y));
            stem.localScale = scale;
            var leaves = flower.Find("Leaves");
            if (leaves != null) leaves.localScale = scale;
            var blossom = flower.Find("Blossom");
            if (blossom != null)
            {
                blossom.localPosition = Vector3.up*newHeight/Mathf.Max(.0001f,Mathf.Abs(parentScale.y));
                float radiusSquared=0;
                var petals=blossom.Find("LayeredPetals");
                var mesh=petals != null ? petals.GetComponent<MeshFilter>()?.sharedMesh : null;
                if (mesh != null)
                {
                    var toAxes=Matrix4x4.TRS(blossom.position,flower.rotation,Vector3.one).inverse * petals.localToWorldMatrix;
                    foreach(var vertex in mesh.vertices)
                    {
                        Vector3 p=toAxes.MultiplyPoint3x4(vertex);
                        radiusSquared=Mathf.Max(radiusSquared,p.x*p.x+p.z*p.z);
                    }
                }
                // Vertex radius is independent of the summon yaw; a rotated bounding
                // box would make identical flowers shrink at diagonal viewing angles.
                if(radiusSquared>0)blossom.localScale*=Mathf.Max(.085f,diameter*4.5f)/(2*Mathf.Sqrt(radiusSquared));
            }
        }

        static Vector3 MeshBottomCenter(Renderer[] renderers, Vector3 fallback, MeshFilter relief = null, Mesh clean = null)
        {
            return TryMeshBounds(renderers, out var bounds, null, relief, clean)
                ? new Vector3(bounds.center.x, bounds.min.y, bounds.center.z) : fallback;
        }

        static bool TryMeshBounds(Renderer[] renderers, out Bounds bounds, Matrix4x4? toSpace = null,
            MeshFilter relief = null, Mesh clean = null)
        {
            bounds = default;
            bool found = false;
            if (renderers != null) foreach (var renderer in renderers)
            {
                if (renderer == null || !(renderer is MeshRenderer || renderer is SkinnedMeshRenderer)) continue;
                // Hidden renderers may retain world bounds until Unity's renderer update.
                // Registration scales and queries again in the same frame: transform local bounds explicitly.
                Bounds local;
                if (renderer is SkinnedMeshRenderer skinned) local = skinned.localBounds;
                else
                {
                    var filter = renderer.GetComponent<MeshFilter>();
                    if (filter == null || filter.sharedMesh == null) continue;
                    local = (filter == relief && clean != null ? clean : filter.sharedMesh).bounds;
                }
                for (int corner = 0; corner < 8; corner++)
                {
                    Vector3 sign = new Vector3((corner & 1) == 0 ? -1 : 1, (corner & 2) == 0 ? -1 : 1, (corner & 4) == 0 ? -1 : 1);
                    Vector3 point = renderer.transform.TransformPoint(local.center + Vector3.Scale(local.extents, sign));
                    if (toSpace.HasValue) point = toSpace.Value.MultiplyPoint3x4(point);
                    if (!found) { bounds = new Bounds(point, Vector3.zero); found = true; }
                    else bounds.Encapsulate(point);
                }
            }
            return found;
        }

        void ClearFlower()
        {
            if (m_SpawnedFlower == null)
                return;

            Destroy(m_SpawnedFlower);
            m_SpawnedFlower = null;
        }

        void RestoreFromDeconstruction()
        {
            if (m_DeconstructionCoroutine != null)
            {
                StopCoroutine(m_DeconstructionCoroutine);
                m_DeconstructionCoroutine = null;
            }

            ClearFlower();
            m_IsDeconstructed = false;
            SetAllRenderersEnabled(true);
            RestoreOriginalMaterials();
            transform.localScale = m_BaseScale * m_CurrentScaleMultiplier;
            Debug.Log("[MagicMR] Restored lighter from deconstruction (flower cleared).", this);
        }

        void SetAllRenderersEnabled(bool enabled)
        {
            if (m_AllRenderers == null || m_AllRenderers.Length == 0)
                CacheRenderers();

            foreach (var renderer in m_AllRenderers)
            {
                if (renderer != null)
                    renderer.enabled = enabled;
            }
        }

        void RestoreOriginalMaterials()
        {
            RestoreCleanMesh();
            if (m_AllRenderers == null)
                return;

            for (var i = 0; i < m_AllRenderers.Length; i++)
            {
                if (m_AllRenderers[i] == null)
                    continue;

                if (m_OriginalChildMaterials != null &&
                    i < m_OriginalChildMaterials.Length &&
                    m_OriginalChildMaterials[i] != null)
                {
                    m_AllRenderers[i].sharedMaterial = m_OriginalChildMaterials[i];
                }
                else if (m_OriginalMaterial != null)
                {
                    m_AllRenderers[i].sharedMaterial = m_OriginalMaterial;
                }
            }
        }

        void RestoreCleanMesh()
        {
            if (m_CharBody != null) m_CharBody.sharedMesh = m_CleanBody;
            m_CharBody = null;
            m_CleanBody = null;
            m_Reheating = false;
        }

        void EnterState(EditDimension dimension)
        {
            if (dimension != EditDimension.Appearance)
            {
                m_HeatUntil = 0; SetHeat(0);
                if (m_SmokeParticles != null) m_SmokeParticles.Stop(true, ParticleSystemStopBehavior.StopEmitting);
            }
            if (dimension != EditDimension.Scale && InteriorVisible)
            {
                m_InteriorView.Hide();
                SetAllRenderersEnabled(true);
            }
            if (m_ActiveDimension == dimension)
                return;

            if (m_ActiveDimension != EditDimension.None && DataLogger.Instance != null)
            {
                DataLogger.Instance.LogEvent(
                    "state_exit",
                    m_ActiveDimension,
                    -1f,
                    CurrentVelocity,
                    CurrentStateDuration);
            }

            // Leaving Agency: stop eyes.
            if (m_ActiveDimension == EditDimension.Agency && dimension != EditDimension.Agency)
            {
                if (PhysicalLife) SetAllRenderersEnabled(true);
                if (m_EyesObject != null)
                    m_EyesObject.SetActive(false);
                if (m_AgencyAnimator != null && !string.IsNullOrEmpty(m_AliveBoolParameter))
                    m_AgencyAnimator.SetBool(m_AliveBoolParameter, false);
                transform.localScale = m_BaseScale * m_CurrentScaleMultiplier;
            }

            m_ActiveDimension = dimension;
            m_StateEnterTime = Time.time;

            if (DataLogger.Instance != null)
            {
                DataLogger.Instance.LogEvent(
                    "state_enter",
                    dimension,
                    -1f,
                    CurrentVelocity,
                    0f);
            }
        }

        void ApplyIdlePulse()
        {
            var pulse = 1f + Mathf.Sin(Time.time * m_IdlePulseSpeed) * m_IdlePulseScale;
            transform.localScale = m_BaseScale * (m_CurrentScaleMultiplier * pulse);
        }

        public void ResetTarget() => RestoreTarget(true);

        // Ice and voxels replace the current effect at impact. Keep the incoming spell's trail.
        public void ResetForSpell() => RestoreTarget(true, false);

        // Only the wrist Reset may return the rigidbody to its registration pose.
        public bool ClearTransformation(bool clearSpell = true)
        {
            if (m_ActiveDimension == EditDimension.None && !InteriorVisible && !m_IsDeconstructed &&
                Mathf.Approximately(m_CurrentScaleMultiplier, 1f)) return false;
            RestoreTarget(false, clearSpell);
            return true;
        }

        void RestoreTarget(bool restorePose, bool clearSpell = true)
        {
            m_HeatUntil = 0; SetHeat(0);
            if (clearSpell && GestureManager.Instance != null)
            {
                GestureManager.Instance.CancelFlight();
                GestureManager.Instance.GetComponent<RightHandSpellVfx>()?.Clear();
            }
            m_InteriorView?.Hide();
            StopAllCoroutines();
            m_DeconstructionCoroutine = null;
            if (m_FlowerBurst) Destroy(m_FlowerBurst.gameObject);
            m_FlowerBurst = null;
            if (m_AudioSource) m_AudioSource.Stop();
            ClearFlower();
            m_IsDeconstructed = false;

            SetAllRenderersEnabled(true);
            RestoreOriginalMaterials();

            if (m_EyesObject != null)
                m_EyesObject.SetActive(false);

            if (m_AgencyAnimator != null && !string.IsNullOrEmpty(m_AliveBoolParameter))
                m_AgencyAnimator.SetBool(m_AliveBoolParameter, false);

            transform.localScale = m_BaseScale;
            m_CurrentScaleMultiplier = 1f;
            if (restorePose) transform.position = m_InitialPosition;

            if (restorePose && m_Rigidbody != null && !m_Rigidbody.isKinematic)
            {
                m_Rigidbody.linearVelocity = Vector3.zero;
                m_Rigidbody.angularVelocity = Vector3.zero;
            }

            if (m_SmokeParticles != null)
                m_SmokeParticles.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);

            m_ActiveDimension = EditDimension.None;
            m_StateEnterTime = Time.time;
        }

        public void OnGestureA_Pinch() => ApplyDimension(EditDimension.Appearance, Vector3.zero, false);
        public void OnGestureC_Circle() => ApplyDimension(EditDimension.Agency, Vector3.zero, false);
        public void OnGestureD_Snap() => ApplyDimension(EditDimension.Deconstruction, Vector3.zero, false);
        public void OnGestureD_FistBurst() => ApplyDimension(EditDimension.Deconstruction, Vector3.zero, false);
        public void OnGestureE_Scale() => ApplyDimension(EditDimension.Scale, Vector3.zero, false);

        void OnDestroy()
        {
            m_InteriorView?.Dispose();
        }
    }

}
