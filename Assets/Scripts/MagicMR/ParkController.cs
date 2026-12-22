using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;
#if XR_HANDS_1_1_OR_NEWER
using UnityEngine.XR.Hands;
#endif

namespace MagicMR
{
    public interface IParkTrackingStatus { string Status { get; } }
    /// <summary>Six independent scenes, manual-plane fallback, explicit virtual test mode.</summary>
    public sealed class ParkController : MonoBehaviour
    {
        public ParkScenario scenario;
        public ParkActor actorPrefab;
        public ParkActor[] registeredActors;
        public string recognitionLock;
        public bool SwitchContent(string profile,string instance) {
            int index=System.Array.IndexOf(new[]{"tree","bugs","statue","room","plant","pet"},profile);
            if(index<0 || registeredActors==null || registeredActors.Length!=6 || !registeredActors[index])return false;
            if(AnimationBusy)return false;
            Clear();scenario=(ParkScenario)index;actorPrefab=registeredActors[index];recognitionLock=instance;
            status="CLASS RECOGNIZED: "+profile+"; waiting for reliable stereo location";return true;
        }
        public bool simulation=false;
        EnabledDimensions studyDimensions=EnabledDimensions.All;
        string dispatchSource="controller_api";
        public EnabledDimensions StudyDimensions=>studyDimensions;
        // Explicit opt-in: ordinary preview sessions must not become study data.
        public bool StartStudySession(string subjectId,int trialId=1) {
            if(string.IsNullOrWhiteSpace(subjectId)||trialId<1)return false;
            var logger=DataLogger.Instance;
            if(!logger)logger=new GameObject("Study DataLogger").AddComponent<DataLogger>();
            if(logger.SessionActive)return false;
            var study=FindFirstObjectByType<ExperimentConditionSwitcher>();
            if(!study)return false;
            string label="C"+study.CurrentConditionId;
            logger.StartSession(simulation?"SIM_"+subjectId:subjectId,label,trialId);
            study.SetCondition(study.CurrentConditionId);
            return true;
        }
        void Awake() {
            if(!FindFirstObjectByType<ExperimentConditionSwitcher>())
                gameObject.AddComponent<ExperimentConditionSwitcher>();
        }
        public void ApplyStudyCondition(EnabledDimensions dimensions) {
            studyDimensions=dimensions;ResetHandInteraction();
            foreach(var actor in actors.Values)if(actor) {ReleaseSurface(actor);actor.ResetEffects();}
            status="Study condition: "+dimensions+"; open hand before next action";
        }
        static EditDimension ActionDimension(ParkAction action) {
            switch(action) {
                case ParkAction.Style:return EditDimension.Appearance;
                case ParkAction.Awaken:return EditDimension.Agency;
                case ParkAction.Wind:return EditDimension.Rule;
                case ParkAction.Reward:return EditDimension.Deconstruction;
                default:return EditDimension.None;
            }
        }
        bool StudyAllows(ParkAction action) {
            if(action==ParkAction.Reset||action==ParkAction.Stop||action==ParkAction.Undo)return true;
            var dimension=ActionDimension(action);
            // Extra debug actions are not part of the four study dimensions.
            if(dimension==EditDimension.None)return studyDimensions==EnabledDimensions.All;
            var flag=(EnabledDimensions)(int)dimension;
            return (studyDimensions&flag)==flag;
        }
        void LogAction(ParkAction action,Vector3 hand,bool valid,bool accepted,string reason) {
            var logger=DataLogger.Instance;if(!logger||!logger.SessionActive)return;
            bool finite=valid&&TabletopHandSample.Finite(hand);
            logger.LogEvent(accepted?"park_action_accepted":"park_action_rejected",ActionDimension(action),
                finite&&selected?Vector3.Distance(hand,selected.InteractionCenter):-1,-1,-1,
                finite?(Vector3?)hand:null,
                $"profile={Profile};target={(selected?selected.instanceId:"none")};experience={ContentExperience};mode={(simulation?"virtual_test":"physical")};input={dispatchSource};action={action};reason={reason};velocity_duration=unavailable");
        }
        public int maxInstances=8;
        public float lostAfter=.65f;
        [Header("Shared gesture timing (PICO validation pending)")]
        [Min(.1f)] public float openPalmStableSeconds=.3f;
        [Min(.005f)] public float openPalmMaximumDriftMeters=.035f;
        [Min(.05f)] public float handSampleMaximumGapSeconds=.25f;
        [Min(.02f)] public float pinchMinimumSeconds=.08f;
        [Min(.1f)] public float pinchMaximumSeconds=.8f;
        [Min(.3f)] public float fistHoldSeconds=.7f;
        [Min(.05f)] public float motionHeadMaximumSpeed=.25f;
        [Min(1f)] public float motionHeadMaximumAngularSpeed=45f;
        [Min(.1f)] public float motionHeadSettlingSeconds=.2f;
        public MonoBehaviour receiver;
        public ParkActor selected;
        public TextMesh hud;
        public bool sharedInterface;
        public string InteractionStatus=>status;
        public string GestureHint=>Hint();
        public bool AnimationBusy=>(selected && selected.Busy) || FitConfirmationPending || PlaneConfirmationPending ||
            (!rightHandUiCapture && (pinchHeld || fistHeld || openPalmSince>=0));
        public void ResetScene() { Clear();status="RESET: targets and effects cleared"; }
        readonly Dictionary<string,ParkActor> actors=new Dictionary<string,ParkActor>();
        readonly Dictionary<string,float> seen=new Dictionary<string,float>();
        readonly Dictionary<string,Vector3> pendingTreePoints=new Dictionary<string,Vector3>();
        readonly Dictionary<string,int> confirmations=new Dictionary<string,int>();
        readonly List<string> expired=new List<string>();
        readonly List<Transform> buttons=new List<Transform>();
        readonly List<string> buttonActions=new List<string>();
        readonly TabletopGestureRules rules=new TabletopGestureRules(continuousPalm:true);
        readonly GestureReachWindow gestureReach=new GestureReachWindow();
        ParkActor gestureTarget;
        public EditDimension LastRecognizedDimension {get;private set;}
        public bool LastMagicAccepted {get;private set;}
        Vector3 lastPalm;
        float lastPalmAt, pinchAt, fistAt, leftFistAt, spreadStart, nextPull, menuAt;
        bool pinchHeld, fistHeld,leftFistHeld,pullArmed,hasPalm,pointHeld,undoFired;
        bool clapArmed;
        bool bothFistsResetFired;
        float openPalmSince=-1;
        readonly ParkStableHold openPalmHold=new ParkStableHold();
        readonly ParkPinchLifecycle pinchLifecycle=new ParkPinchLifecycle();
        bool openPalmFired;
        ParkActor pinchTarget;
        ParkActor pointingTarget;
        bool requireGestureRelease;
        float lastHandSampleAt=-1;
        // An input reset cannot prove physical release after selection, UI capture or tracking loss.
        bool waitForPinchRelease;
        float headSampleAt=-1,headMotionBlockedUntil;
        Vector3 previousHeadPosition;
        Quaternion previousHeadRotation;
        public string MotionGestureStatus {get;private set;}="Motion: waiting for head samples";
        bool AcceptMotionHeadPose(Vector3 position,Quaternion rotation,float now) {
            float norm=rotation.x*rotation.x+rotation.y*rotation.y+rotation.z*rotation.z+rotation.w*rotation.w;
            bool finite=float.IsFinite(position.x)&&float.IsFinite(position.y)&&float.IsFinite(position.z)&&
                float.IsFinite(rotation.x)&&float.IsFinite(rotation.y)&&float.IsFinite(rotation.z)&&float.IsFinite(rotation.w)&&float.IsFinite(now)&&float.IsFinite(norm)&&Mathf.Abs(norm-1)<.02f;
            float dt=now-headSampleAt;
            bool continuous=finite && headSampleAt>=0 && dt>0 && dt<=handSampleMaximumGapSeconds;
            bool moving=!continuous || !float.IsFinite(motionHeadMaximumSpeed) || motionHeadMaximumSpeed<=0 ||
                !float.IsFinite(motionHeadMaximumAngularSpeed) || motionHeadMaximumAngularSpeed<=0 ||
                !float.IsFinite(motionHeadSettlingSeconds) || motionHeadSettlingSeconds<.1f;
            if(continuous)moving|=Vector3.Distance(position,previousHeadPosition)/dt>motionHeadMaximumSpeed || Quaternion.Angle(rotation,previousHeadRotation)/dt>motionHeadMaximumAngularSpeed;
            if(moving)headMotionBlockedUntil=now+Mathf.Max(.1f,float.IsFinite(motionHeadSettlingSeconds)?motionHeadSettlingSeconds:.2f);
            headSampleAt=finite?now:-1;previousHeadPosition=position;previousHeadRotation=rotation;
            bool accepted=finite && !moving && now>=headMotionBlockedUntil;
            MotionGestureStatus=!finite?"Motion: invalid head pose":moving?"Motion: paused; keep head still":accepted?"Motion: ready (PICO unverified)":"Motion: settling";
            return accepted;
        }
        bool AcceptHandSample(float now) {
            bool valid=!float.IsNaN(now) && !float.IsInfinity(now) &&
                !float.IsNaN(handSampleMaximumGapSeconds) && !float.IsInfinity(handSampleMaximumGapSeconds) && handSampleMaximumGapSeconds>0;
            bool continuous=valid && (lastHandSampleAt<0 || (now>=lastHandSampleAt && now-lastHandSampleAt<=handSampleMaximumGapSeconds));
            lastHandSampleAt=valid?now:-1;
            if(!continuous)ResetHandInteraction();
            return continuous;
        }
        float lastSpread,lastSpreadAt,clapArmedAt;
        readonly Dictionary<ParkActor,Transform> surfaceAnchors=new Dictionary<ParkActor,Transform>();
        ParkActor planeTarget,fitTarget;
        bool placingWindowWall;
        Vector3? firstWindowCorner;
        Vector3 fitBottom,fitStart;
        bool fitHasBottom;
        public bool FitConfirmationPending=>fitTarget!=null;
        bool suppressPinchRelease;
        bool rightHandUiCapture,leftHandUiCapture;
        // XR Dynamic can precede the shared menu Update. Claim this sample
        // without clicking. Only the menu releases capture after a held pinch.
        public System.Func<bool> RightHandOverUi { get; set; }
        void CaptureCurrentRoomUi(bool fresh) {
            if(fresh && scenario==ParkScenario.Room && !rightHandUiCapture && RightHandOverUi!=null && RightHandOverUi())
                rightHandUiCapture=true;
        }
        public void SetLeftHandUiCapture(bool captured) { leftHandUiCapture=captured; }
        public void SetRightHandUiCapture(bool captured) { rightHandUiCapture=captured; }
        bool StepFists(bool rightClosed,bool leftClosed,float now,out ParkAction action) {
            action=ParkAction.Undo;
            if(rightClosed && !fistHeld) {fistAt=now;undoFired=false;}
            if(leftClosed && !leftFistHeld)leftFistAt=now;
            if(!rightClosed && !leftClosed)bothFistsResetFired=false;
            // A pair owns this hold even if the left hand releases, is lost or enters UI.
            // A fresh right-hand release/press is required before a solo command.
            if(rightClosed && leftClosed)undoFired=true;
            bool fire=false;
            if(rightClosed && leftClosed && !bothFistsResetFired && now-Mathf.Max(fistAt,leftFistAt)>.5f) {
                action=ParkAction.Reset;bothFistsResetFired=true;fire=true;
            } else if(rightClosed && !leftClosed && !bothFistsResetFired && !undoFired && now-fistAt>=fistHoldSeconds) {
                action=scenario==ParkScenario.Room?ParkAction.Stop:ParkAction.Undo;undoFired=true;fire=true;
            }
            fistHeld=rightClosed;leftFistHeld=leftClosed;
            return fire;
        }
        void ResetHandInteraction() {
            ResetHandState(true);
        }
        void ResetHandState(bool interruptEffects) {
            if(interruptEffects&&selected)selected.EndHandInteraction();
            rules.Interrupt();gestureReach.Reset();gestureTarget=null;hasPalm=false;
            pinchHeld=fistHeld=leftFistHeld=pullArmed=clapArmed=false;
            undoFired=false;bothFistsResetFired=false;suppressPinchRelease=true;
            lastSpread=lastSpreadAt=0;
            openPalmSince=-1;openPalmFired=false;
            openPalmHold.Reset();
            pinchLifecycle.Cancel();
            pinchTarget=null;
            if(pointingTarget)pointingTarget.SetHighlighted(pointingTarget==selected);
            pointingTarget=null;
            requireGestureRelease=true;
        }
        public bool PlaneConfirmationPending=>planeTarget!=null;
        string status="VIRTUAL TEST - no real object removed";
#if XR_HANDS_1_1_OR_NEWER
        XRHandSubsystem hands;
#endif
        static readonly string[] SceneNames={"ParkTree","ParkBugs","ParkStatue","ParkRoom","ParkPlant","ParkPet"};
        public string Profile => new[]{"tree","bugs","statue","room","plant","pet"}[(int)scenario];
        public string TargetClasses=>new[]{"Tree","Cockroach / Spider","Statue / BronzeBeast","Room: manual space confirmation","PottedPlant","Cat / Dog"}[(int)scenario];
        public int InstanceCount=>actors.Count;
        public int TrackedTargetCount {
            get {
                int count=0;
                foreach(var actor in actors.Values)
                    if(actor && actor.tracked && !actor.virtualTarget)count++;
                return count;
            }
        }
        void Start()
        {
            var study=FindFirstObjectByType<ExperimentConditionSwitcher>();
            if(study)studyDimensions=study.CurrentDimensions;
            var camera=Camera.main; if(!camera)return;
            if(!sharedInterface && !hud) { hud=new GameObject("Park operating instructions").AddComponent<TextMesh>(); hud.transform.SetParent(camera.transform,false); hud.transform.localPosition=new Vector3(0,.24f,.85f); hud.characterSize=.008f; hud.fontSize=40; hud.anchor=TextAnchor.MiddleCenter; }
            var actions=sharedInterface?System.Array.Empty<string>():new[]{"Tree","Bugs","Statue","Room","Plant","Pet","Mode","Place","Plane","Reset","Lighter","TreeMode","Fit"};
            for(int i=0;i<actions.Length;i++) {
                var b=GameObject.CreatePrimitive(PrimitiveType.Cube); b.name=actions[i]; b.transform.SetParent(camera.transform,false); b.transform.localPosition=new Vector3((i%6-2.5f)*.11f,-.23f-i/6*.07f,.7f); b.transform.localScale=new Vector3(.095f,.045f,.01f);
                Destroy(b.GetComponent<Collider>()); b.GetComponent<Renderer>().sharedMaterial=actorPrefab.sharedMaterial;
                var text=new GameObject("Label").AddComponent<TextMesh>(); text.transform.SetParent(b.transform,false); text.transform.localScale=new Vector3(1/.095f,1/.045f,100); text.transform.localPosition=new Vector3(0,0,-.6f); text.characterSize=.005f; text.fontSize=32; text.anchor=TextAnchor.MiddleCenter; text.text=actions[i];
                buttons.Add(b.transform); buttonActions.Add(actions[i]);
            }
            if(simulation)SpawnVirtual();
            else PreparePlant();
        }

        // Build once during scene startup, before the first timed stereo reply.
        // No detector ID, selection or tracking entry exists until Create consumes it.
        ParkActor preparedPlant;
        void PreparePlant()
        {
            if (scenario != ParkScenario.Plant || simulation || !actorPrefab ||
                preparedPlant || actors.Count != 0 || maxInstances < 1) return;
#if UNITY_EDITOR
            double startedAt = Time.realtimeSinceStartupAsDouble;
#endif
            preparedPlant = Instantiate(actorPrefab, Vector3.zero, Quaternion.identity);
            preparedPlant.name = "Prepared plant";
            preparedPlant.instanceId = null;
            preparedPlant.species = "PottedPlant";
            preparedPlant.virtualTarget = false;
            preparedPlant.gameObject.SetActive(false);
            preparedPlant.Build();
            preparedPlant.SetTracked(false);
#if UNITY_EDITOR
            Debug.Log(System.FormattableString.Invariant($"[PlantPrepare] elapsed_ms={(Time.realtimeSinceStartupAsDouble-startedAt)*1000:F3}"));
#endif
        }
        public bool Allows(string cls)
        {
            switch(scenario) {
                case ParkScenario.Tree:return cls=="Tree";
                case ParkScenario.Bugs:return cls=="Cockroach" || cls=="Spider";
                case ParkScenario.Statue:return cls=="Statue" || cls=="BronzeBeast";
                case ParkScenario.Room:return cls=="chair" || cls=="couch" || cls=="bed" || cls=="dining table" || cls=="Lamp";
                case ParkScenario.Plant:return cls=="PottedPlant";
                case ParkScenario.Pet:return cls=="Cat" || cls=="Dog";
                default:return false;
            }
        }
        ParkActor Create(string id,string cls,Vector3 position,bool virtualTarget)
        {
            ParkActor actor;
            if (!virtualTarget && scenario == ParkScenario.Plant && preparedPlant)
            {
                actor = preparedPlant;
                preparedPlant = null;
                actor.transform.SetPositionAndRotation(position, Quaternion.identity);
            }
            else actor = Instantiate(actorPrefab,position,Quaternion.identity);
            actor.name="Anchor_"+id; actor.species=cls; actor.instanceId=id; actor.virtualTarget=virtualTarget; actor.gameObject.SetActive(true); actor.Build();
            if(sharedInterface && actor.label)actor.label.gameObject.SetActive(false);
            actors.Add(id,actor); seen[id]=Time.unscaledTime; confirmations[id]=0; if(!virtualTarget)actor.SetTracked(false); return actor;
        }
        public void SpawnVirtual() {SpawnVirtual(null);}
        public bool SelectVirtualPet(string species)
        {
            return (species=="Cat"||species=="Dog")&&SelectVirtualSpecies(ParkScenario.Pet,species);
        }
        public bool SelectVirtualBug(string species)
        {
            return (species=="Cockroach"||species=="Spider")&&SelectVirtualSpecies(ParkScenario.Bugs,species);
        }
        public bool SelectVirtualStatue(string species)
        {
            return (species=="Statue"||species=="BronzeBeast")&&SelectVirtualSpecies(ParkScenario.Statue,species);
        }
        bool SelectVirtualSpecies(ParkScenario expected,string species)
        {
            if(!simulation||scenario!=expected||AnimationBusy||(selected&&!selected.virtualTarget))return false;
            if(selected&&selected.species==species)return true;
            Clear();recognitionLock=null;SpawnVirtual(species);return selected&&selected.species==species;
        }
        public string ContentExperience=>selected?(selected.RoomPortalMode?"room_portals":selected.RoomSnowMode?"room_snow":selected.PointFlowerMode?"point_flower":selected.scenario==ParkScenario.Tree?TreeExperience:"default"):"none";
        public string TreeExperience=>selected&&selected.scenario==ParkScenario.Tree?(selected.magicTree?"whomping_willow":"four_seasons"):"none";
        public bool CanSelectRoomExperience=>scenario==ParkScenario.Room&&selected&&selected.scenario==ParkScenario.Room&&
            selected.tracked&&selected.isActiveAndEnabled&&!selected.IsExiting&&!AnimationBusy&&
            selected.virtualTarget==simulation&&actors.TryGetValue(selected.instanceId??"",out var roomOwned)&&roomOwned==selected&&
            (selected.virtualTarget||(seen.TryGetValue(selected.instanceId,out var roomSeen)&&Time.unscaledTime-roomSeen<=lostAfter));
        public bool SetRoomPortalExperience(bool portals)
        {
            if(!CanSelectRoomExperience){status="Select a fresh tracked Room and finish the current action first";return false;}
            if(placingWindowWall)CancelSurfaceRequest();
            ResetHandInteraction();bool accepted=selected.SetRoomPortalMode(portals);status=selected.Feedback;return accepted;
        }
        public bool SetRoomSnowExperience()
        {
            if(!CanSelectRoomExperience){status="Select a fresh tracked Room and finish the current action first";return false;}
            if(placingWindowWall)CancelSurfaceRequest();
            ResetHandInteraction();bool accepted=selected.SetRoomSnowMode(true);status=selected.Feedback;return accepted;
        }
        public bool CanSelectPlantExperience=>scenario==ParkScenario.Plant&&selected&&selected.scenario==ParkScenario.Plant&&
            selected.tracked&&selected.isActiveAndEnabled&&!selected.IsExiting&&!AnimationBusy&&
            selected.virtualTarget==simulation&&actors.TryGetValue(selected.instanceId??"",out var plantOwned)&&plantOwned==selected&&
            (selected.virtualTarget||(seen.TryGetValue(selected.instanceId,out var plantSeen)&&Time.unscaledTime-plantSeen<=lostAfter));
        public bool SetPointFlowerExperience(bool particles)
        {
            if(!CanSelectPlantExperience){status="Select a fresh tracked Plant and finish the current action first";return false;}
            ResetHandInteraction();bool accepted=selected.SetPointFlowerMode(particles);status=selected.Feedback;return accepted;
        }
        // Content selection for an existing target; never fabricates recognition or changes its identity.
        public bool CanSelectTreeExperience=>scenario==ParkScenario.Tree&&selected&&selected.scenario==ParkScenario.Tree&&
            selected.tracked&&selected.isActiveAndEnabled&&!selected.IsExiting&&!AnimationBusy&&
            selected.virtualTarget==simulation&&actors.TryGetValue(selected.instanceId??"",out var owned)&&owned==selected&&
            (selected.virtualTarget||(seen.TryGetValue(selected.instanceId,out var last)&&Time.unscaledTime-last<=lostAfter));
        public bool SetTreeExperience(bool fantasy)
        {
            if(!CanSelectTreeExperience){status="Select a fresh tracked Tree and finish the current interaction before choosing its experience";return false;}
            // Even an idempotent UI selection must release gesture ownership, without resetting effects.
            ResetHandInteraction();
            if(selected.magicTree==fantasy)return true;
            bool accepted=selected.SetTreeExperience(fantasy);
            if(accepted) {
                ReleaseSurface(selected);status=selected.Feedback;
                var logger=DataLogger.Instance;
                if(logger&&logger.SessionActive)logger.LogEvent("park_tree_experience_selected",EditDimension.None,-1,-1,-1,
                    notes:$"profile={Profile};target={selected.instanceId};experience={ContentExperience};mode={(simulation?"virtual_test":"physical")};input=content_selection;effects_reset=true;placement_preserved=true");
            }
            return accepted;
        }
        public bool SetVirtualTreeMode(bool fantasy)
        {
            if(!simulation||scenario!=ParkScenario.Tree||AnimationBusy||(selected&&!selected.virtualTarget))return false;
            if(!selected)SpawnVirtual();
            return SetTreeExperience(fantasy);
        }
        public void SpawnVirtual(string recognizedClass)
        {
            if(!Camera.main || !actorPrefab)return;
            var cam=Camera.main.transform; Vector3 point=cam.position+cam.forward*1.35f+cam.right*.5f-cam.up*.2f;
            string species=scenario==ParkScenario.Pet?(string.Equals(recognizedClass?.Trim(),"Dog",System.StringComparison.OrdinalIgnoreCase)?"Dog":"Cat"):scenario==ParkScenario.Bugs?(string.Equals(recognizedClass?.Trim(),"Spider",System.StringComparison.OrdinalIgnoreCase)?"Spider":"Cockroach"):scenario==ParkScenario.Statue?(string.Equals(recognizedClass?.Trim(),"BronzeBeast",System.StringComparison.OrdinalIgnoreCase)?"BronzeBeast":"Statue"):scenario.ToString();
            selected=Create("virtual:"+actors.Count,species,point,true);
            selected.SetVirtualPreviewSize(scenario==ParkScenario.Room ? .82f : scenario==ParkScenario.Pet ? .48f : .35f);
            if(simulation)
                selected.PlacePreviewCastPoint(cam.position,cam.forward,cam.right,cam.up);
            status="VIRTUAL TEST: point/pinch to select; no YOLO/depth claim";
        }
        public void Observe(string id,string cls,Vector3 point) => ObserveFrame(id,cls,point,default);
        public void ObserveFrame(string id,string cls,Vector3 point,ParkHandEvidence.SourceFrame source)
        {
            if(!string.IsNullOrEmpty(recognitionLock) && id!=recognitionLock)return;
            if(simulation || !Allows(cls))return;
            if(float.IsNaN(point.x)||float.IsNaN(point.y)||float.IsNaN(point.z)||float.IsInfinity(point.x)||float.IsInfinity(point.y)||float.IsInfinity(point.z))return;
            if(!actors.TryGetValue(id,out var actor)) { if(actors.Count>=maxInstances)return; actor=Create(id,cls,point,false); }
            // The receiver can run before Update after a slow frame. Expire the previous
            // observation before overwriting its time, even during depth confirmation.
            if(Time.unscaledTime-seen[id]>lostAfter) LoseObservation(actor);
            // Large jumps require re-selection rather than animating a false tracked path.
            float displacement=Vector3.Distance(actor.transform.position,point);
            if(displacement>.45f) {
                LoseObservation(actor);
                // An IoU track can reuse the selected tree ID across a discontinuity.
                // Ordinary missed frames still recover without losing the selection.
                if(scenario==ParkScenario.Tree && selected==actor) {
                    selected=null;
                    waitForPinchRelease=true;
                    actor.SetHighlighted(false);
                }
                status="Depth jump rejected; select a newly verified target"; return;
            }
            if(!actor.tracked) {
                if(displacement>.12f)confirmations[id]=0;
                actor.transform.position=point; seen[id]=Time.unscaledTime;
                if(++confirmations[id]<3) { status="CONFIRMING_DEPTH: keep target visible"; return; }
            }
            if(scenario==ParkScenario.Tree && actor.tracked) {
                // A single bad depth must neither move the tree nor extend its lifetime.
                if(displacement>.12f && (!pendingTreePoints.TryGetValue(id,out var prior) ||
                    Vector3.Distance(prior,point)>.12f)) {
                    pendingTreePoints[id]=point;
                    return;
                }
                pendingTreePoints.Remove(id);
            }
            float dt=Mathf.Max(0,Time.unscaledTime-seen[id]);
            float blend=1-Mathf.Exp(-dt/.08f);
            actor.transform.position=Vector3.Lerp(actor.transform.position,point,blend); actor.SetTracked(true); seen[id]=Time.unscaledTime;
            actor.latestSource=source;
            // Never silently switch the selected instance on each frame.
            status="2D class + stereo translation. Point to select; Place confirms virtual orientation.";
        }
        public ParkActor PhysicalPetForHead(string id)
        {
            if (scenario != ParkScenario.Pet || simulation || string.IsNullOrEmpty(id) ||
                (!string.IsNullOrEmpty(recognitionLock) && id != recognitionLock) ||
                (selected && selected.instanceId != id)) return null;
            return actors.TryGetValue(id, out var actor) && actor && !actor.virtualTarget ? actor : null;
        }
        void LoseObservation(ParkActor actor) {
            // SetTracked(false) handles actor-specific cleanup, including pet state.
            if(actor.tracked && actor==selected) ResetHandState(false);
            actor.SetTracked(false);
            actor.latestSource=default;
            ReleaseSurface(actor);
            pendingTreePoints.Remove(actor.instanceId);
            confirmations[actor.instanceId]=0;
        }
        // An intermittent merged pot box can survive the loss timeout at high frame rates.
        // Require consecutive depth hits only during acquisition and reacquisition.
        public void EndPlantFrame(HashSet<string> locatedIds) {
            foreach(var pair in actors)
                if(!pair.Value.virtualTarget && !pair.Value.tracked && !locatedIds.Contains(pair.Key))
                    confirmations[pair.Key]=0;
        }
        // A neighboring tree can keep the scene live while this tree is missing.
        // Break the depth confirmation streak without ending the normal tracking grace period.
        public void EndTreeFrame(HashSet<string> locatedIds) {
            if(pendingTreePoints.Count==0)return;
            foreach(var id in actors.Keys)
                if(!locatedIds.Contains(id))pendingTreePoints.Remove(id);
        }
        public void ExpirePhysicalTargets() { foreach(var actor in actors.Values)if(!actor.virtualTarget)LoseObservation(actor); }
        public bool RequestFit() {
            if(!selected || !selected.tracked || selected.Busy)return false;
            bool oriented=selected.orientationConfirmed;float yaw=selected.transform.eulerAngles.y;
            ReleaseSurface(selected);selected.ResetEffects();if(oriented)selected.ConfirmOrientation(yaw);
            fitTarget=selected;fitHasBottom=false;status="FIT: pinch at target bottom, then pinch at top; hold target still";return true;
        }
        public bool ConfirmFit(Vector3 point,bool valid) {
            if(!fitTarget || fitTarget!=selected || !fitTarget.tracked || !valid || !float.IsFinite(point.x) || !float.IsFinite(point.y) || !float.IsFinite(point.z))return false;
            if(!fitHasBottom) {
                if(Vector3.Distance(point,fitTarget.transform.position)>1.2f) { status="FIT: bottom must be near the selected target";return false; }
                fitBottom=point;fitStart=fitTarget.transform.position;fitHasBottom=true;status="FIT: bottom recorded; pinch at top";return true;
            }
            if(Vector3.Distance(fitTarget.transform.position,fitStart)>.08f) { fitTarget=null;fitHasBottom=false;status="FIT cancelled: target moved; keep it still and retry";return false; }
            if(!fitTarget.FitRepresentation(fitBottom,point,true)) { status="FIT: confirm a vertical height of 0.005 to 3 metres";return false; }
            status=fitTarget.Feedback;fitTarget=null;fitHasBottom=false;return true;
        }
        public bool RequestManualPlane() {
            if(!selected || !selected.tracked) { status="Select a tracked target before confirming a surface";return false; }
            CancelSurfaceRequest();
            fitTarget=null;fitHasBottom=false;planeTarget=selected;
            status=selected.RoomPortalMode
                ? "Touch a horizontal surface with your index tip and pinch to place both portals"
                : "Touch the intended surface with index tip, then pinch to confirm a horizontal manual anchor";
            return true;
        }
        public bool CanPlaceRoomWindow=>CanSelectRoomExperience&&selected&&!selected.virtualTarget&&
            !selected.RoomPortalMode&&!selected.RoomSnowMode;

        public bool RequestRoomWindowWall()
        {
            if(!CanPlaceRoomWindow) { status="Select a tracked Room in Magic window mode";return false; }
            ResetHandInteraction();
            fitTarget=null;fitHasBottom=false;
            planeTarget=selected;
            placingWindowWall=true;
            firstWindowCorner=null;
            status="WINDOW: touch the wall and pinch at the first bottom corner";
            return true;
        }

        void CancelSurfaceRequest()
        {
            planeTarget=null;
            placingWindowWall=false;
            firstWindowCorner=null;
        }

        bool ConfirmWindowCorner(Vector3 point)
        {
            if(!firstWindowCorner.HasValue)
            {
                firstWindowCorner=point;
                status="WINDOW: release, then pinch at the other bottom corner at the same height";
                return true;
            }
            Vector3 first=firstWindowCorner.Value;
            Vector3 right=point-first;
            right.y=0;
            float width=right.magnitude;
            if(width<.2f||width>1.2f||Mathf.Abs(point.y-first.y)>.10f)
            {
                status="WINDOW: pinch the other corner 20–120 cm away at the same height";
                return false;
            }
            Vector3 center=(point+first)*.5f;
            Vector3 forward=Vector3.Cross(right.normalized,Vector3.up);
            var viewer=Camera.main;
            if(viewer&&Vector3.Dot(viewer.transform.position-center,forward)>0)forward=-forward;
            planeTarget.PlaceRoomWindowOnWall(center-forward*.018f,Quaternion.LookRotation(forward),width);
            CancelSurfaceRequest();
            status="Window anchored to the marked wall; cast B";
            return true;
        }

        public bool ConfirmManualPlane(Vector3 point,bool valid) {
            if(!planeTarget || planeTarget!=selected || !planeTarget.tracked || !valid || !float.IsFinite(point.x) || !float.IsFinite(point.y) || !float.IsFinite(point.z))return false;
            if(placingWindowWall)return ConfirmWindowCorner(point);
            if (planeTarget.RoomPortalMode && planeTarget.RoomPortals)
            {
                planeTarget.RoomPortals.PlaceOnConfirmedSurface(point);
                status = planeTarget.RoomPortals.Status;
                CancelSurfaceRequest();
                ResetHandInteraction();
                return true;
            }
            if(!surfaceAnchors.TryGetValue(planeTarget,out var anchor)) {
                anchor=new GameObject("Manual horizontal surface - "+planeTarget.instanceId).transform;anchor.SetParent(transform,true);surfaceAnchors.Add(planeTarget,anchor);
            }
            anchor.SetPositionAndRotation(point,Quaternion.identity);planeTarget.environmentAnchor=anchor;planeTarget.confirmedPlane=true;
            CancelSurfaceRequest();status="Horizontal surface confirmed manually; no scene reconstruction";return true;
        }
        void ReleaseSurface(ParkActor actor) {
            if(planeTarget==actor)CancelSurfaceRequest();
            if(fitTarget==actor) { fitTarget=null;fitHasBottom=false; }
            if(surfaceAnchors.TryGetValue(actor,out var anchor)) { if(anchor)Destroy(anchor.gameObject);surfaceAnchors.Remove(actor); }
            if(actor) { actor.environmentAnchor=null;actor.confirmedPlane=false; }
        }
        public bool Dispatch(ParkAction action,Vector3 hand,bool valid)
        {
            if(!StudyAllows(action)) {status="Disabled by study condition: "+action;LogAction(action,hand,valid,false,"dimension_disabled");return false;}
            if(!selected) { status="Select an instance first";LogAction(action,hand,valid,false,"no_target"); return false; }
            if(action==ParkAction.Reset)ReleaseSurface(selected);
            else if(FitConfirmationPending||PlaneConfirmationPending) { status="Finish Fit/Plane or Reset before effects";LogAction(action,hand,valid,false,"calibration_pending");return false; }
            bool accepted=selected.TryAction(action,hand,valid); status=selected.Feedback;
            LogAction(action,hand,valid,accepted,status);return accepted;
        }
        // Shared by desktop previews and recognized four-dimensional gestures.
        // Scenario-specific meaning is implemented by the actor, not by a second input consumer.
        public bool DispatchDimension(EditDimension dimension,Vector3 hand,bool valid)
        {
            switch(dimension) {
                case EditDimension.Appearance:return Dispatch(ParkAction.Style,hand,valid);
                case EditDimension.Agency:return Dispatch(ParkAction.Awaken,hand,valid);
                case EditDimension.Rule:return Dispatch(ParkAction.Wind,hand,valid);
                case EditDimension.Deconstruction:return Dispatch(ParkAction.Reward,hand,valid);
                default:status="Unsupported Park dimension";return false;
            }
        }
        public bool ConfirmVirtualAttack(ParkActor pointedTarget,Vector3 hand,bool valid)
        {
            if(scenario!=ParkScenario.Bugs || !pointedTarget || pointedTarget!=selected || !pointedTarget.tracked || !actors.ContainsValue(pointedTarget)) {
                status="Attack cancelled: point at a valid virtual enemy before pinching";return false;
            }
            return Dispatch(ParkAction.Reward,hand,valid);
        }
        void Clear(bool animateExit=true)
        {
            if (preparedPlant) { Destroy(preparedPlant.gameObject); preparedPlant = null; }
            ResetHandInteraction();
            CancelSurfaceRequest();fitTarget=null;fitHasBottom=false;suppressPinchRelease=false;
            foreach(var pair in surfaceAnchors) {
                if(pair.Key) {pair.Key.environmentAnchor=null;pair.Key.confirmedPlane=false;}
                if(pair.Value)Destroy(pair.Value.gameObject);
            }surfaceAnchors.Clear();
            foreach(var actor in actors.Values) { if(actor) { if(animateExit && Application.isPlaying && actor.isActiveAndEnabled)actor.ExitAndDestroy();else {actor.ResetEffects();Destroy(actor.gameObject);} } }
            actors.Clear(); seen.Clear(); confirmations.Clear(); pendingTreePoints.Clear(); selected=null; rules.Interrupt(); hasPalm=false; pullArmed=false; clapArmed=false;
        }
        void Menu(string command,Vector3 hand)
        {
            if(Time.unscaledTime-menuAt<.6f)return; menuAt=Time.unscaledTime;
            int scene=System.Array.IndexOf(new[]{"Tree","Bugs","Statue","Room","Plant","Pet"},command);
            if(scene>=0) { Clear(); SceneManager.LoadScene(SceneNames[scene]); return; }
            switch(command) {
                case "Mode": Clear(); simulation=!simulation; if(simulation)SpawnVirtual(); else status="REAL DETECTION: PC profile must match "+Profile; break;
                case "Place":
                    if(simulation) { if(actors.Count<maxInstances)SpawnVirtual(); }
                    else if(selected && selected.ConfirmOrientation(Camera.main.transform.eulerAngles.y)) { status="Orientation confirmed manually; virtual size and bottom remain uncalibrated"; }
                    break;
                case "Plane": RequestManualPlane(); break;
                case "Fit": RequestFit(); break;
                case "Reset": foreach(var a in actors.Values) { ReleaseSurface(a);a.ResetEffects(); } break;
                case "TreeMode": if(selected)SetTreeExperience(!selected.magicTree); break;
                case "Lighter": Clear(); SceneManager.LoadScene("BridgeStereoFusion"); break;
            }
        }
        ParkActor Point(Vector3 origin,Vector3 direction,bool select)
        {
            if(!float.IsFinite(origin.x)||!float.IsFinite(origin.y)||!float.IsFinite(origin.z)||!float.IsFinite(direction.x)||!float.IsFinite(direction.y)||!float.IsFinite(direction.z)||direction.sqrMagnitude<.001f)return null; direction.Normalize(); float best=.06f; int button=-1;
            for(int i=0;i<buttons.Count;i++) { Vector3 delta=buttons[i].position-origin; float along=Vector3.Dot(delta,direction); float distance=(delta-direction*along).magnitude; if(along>0 && along<2 && distance<best) { best=distance;button=i; } }
            if(button>=0 && select) { Menu(buttonActions[button],origin); return null; }
            ParkActor candidate=null;
            float bestDepth=3f, bestOffset=.17f;
            foreach(var actor in actors.Values) {
                if(!actor || !actor.tracked)continue;
                var delta=actor.transform.position-origin;
                float along=Vector3.Dot(delta,direction);
                float offset=(delta-direction*along).magnitude;
                if(!(along>0 && along<bestDepth && offset<.17f))continue;
                bestDepth=along;bestOffset=offset;candidate=actor;
            }
            // Resolve nearby bugs by aim only within 3 cm of the frontmost hit.
            // Freeze the limit so successive neighbours cannot shift it backwards.
            if(candidate && scenario==ParkScenario.Bugs) {
                float limit=Mathf.Min(3f,bestDepth+.03f);
                foreach(var actor in actors.Values) {
                    if(!actor || !actor.tracked || actor==candidate)continue;
                    var delta=actor.transform.position-origin;
                    float along=Vector3.Dot(delta,direction);
                    if(!(along>0 && along<limit))continue;
                    float offset=(delta-direction*along).magnitude;
                    if(offset<bestOffset || (offset==bestOffset && along<bestDepth)) {
                        bestDepth=along;bestOffset=offset;candidate=actor;
                    }
                }
            }
            if(candidate && select) {
                if(selected!=candidate) {
                    if(selected)selected.EndHandInteraction();
                    rules.Interrupt();gestureReach.Reset();gestureTarget=null;hasPalm=false;pullArmed=clapArmed=false;
                    openPalmHold.Reset();openPalmSince=-1;openPalmFired=false;
                }
                candidate.selectionSource=candidate.latestSource;
                selected=candidate; status="Locked instance "+selected.instanceId;
            }
            return candidate;
        }
        void Update()
        {
            if(planeTarget && (planeTarget!=selected || !planeTarget.tracked))CancelSurfaceRequest();
            if(fitTarget && (fitTarget!=selected || !fitTarget.tracked)) { fitTarget=null;fitHasBottom=false; }
            expired.Clear(); foreach(var pair in actors)if(!pair.Value.virtualTarget && Time.unscaledTime-seen[pair.Key]>lostAfter) { LoseObservation(pair.Value); if(Time.unscaledTime-seen[pair.Key]>5)expired.Add(pair.Key); }
            foreach(var id in expired) { if(selected==actors[id]) {ResetHandInteraction();selected=null;} Destroy(actors[id].gameObject); actors.Remove(id); seen.Remove(id); confirmations.Remove(id); }
            foreach(var actor in actors.Values)
                actor.SetHighlighted(actor==selected || actor==pointingTarget);
#if XR_HANDS_1_1_OR_NEWER
            var currentHands=ParkHandTracking.Current;
            if(hands!=currentHands) {
                if(hands!=null)hands.updatedHands-=OnUpdatedHands;
                hands=currentHands;
                if(hands!=null)hands.updatedHands+=OnUpdatedHands;
                ResetHandState(lastHandSampleAt>=0);lastHandSampleAt=-1;
            }
            // Do not advance gesture time using cached joints from Update/BeforeRender.
            if(lastHandSampleAt>=0&&Time.unscaledTime-lastHandSampleAt>TabletopGestureRules.MaximumSampleGapSeconds) {
                ResetHandInteraction();lastHandSampleAt=-1;
            }
#endif
            if(hud)hud.text=scenario+" | "+(simulation?"VIRTUAL TEST":"REAL: "+Profile)+"\n"+(FitConfirmationPending?(fitHasBottom?"FIT: bottom captured; pinch at top vertically (0.005-3m); hold still":"FIT: pinch at target bottom; hold still"):status)+"\n"+(receiver && !simulation?(receiver as IParkTrackingStatus)?.Status+"\n":"")+Hint();
#if UNITY_EDITOR || UNITY_STANDALONE
            if(simulation && selected) {
                var hand=selected.transform.position+Vector3.up*.1f;
                if(ParkDesktopInput.KeyDown(KeyCode.Alpha1))DispatchDimension(EditDimension.Appearance,hand,true);
                if(ParkDesktopInput.KeyDown(KeyCode.Alpha2))DispatchDimension(EditDimension.Agency,hand,true);
                if(ParkDesktopInput.KeyDown(KeyCode.Alpha3))DispatchDimension(EditDimension.Rule,hand,true);
                if(ParkDesktopInput.KeyDown(KeyCode.Alpha4))DispatchDimension(EditDimension.Deconstruction,hand,true);
                if(ParkDesktopInput.KeyDown(KeyCode.B))Dispatch(ParkAction.Pull,hand,true);
                if(ParkDesktopInput.KeyDown(KeyCode.F))Dispatch(ParkAction.Feed,hand,true);
                if(ParkDesktopInput.KeyDown(KeyCode.O))Dispatch(ParkAction.Poke,hand,true);
                if(ParkDesktopInput.KeyDown(KeyCode.UpArrow))Dispatch(ParkAction.GrowUp,hand,true);
                if(ParkDesktopInput.KeyDown(KeyCode.DownArrow))Dispatch(ParkAction.GrowDown,hand,true);
                if(ParkDesktopInput.KeyDown(KeyCode.Z))Dispatch(ParkAction.Undo,hand,true);
                if(ParkDesktopInput.KeyDown(KeyCode.R))Dispatch(ParkAction.Reset,hand,true);
                if(ParkDesktopInput.KeyDown(KeyCode.G))Menu("Plane",hand);
                if(ParkDesktopInput.KeyDown(KeyCode.T)&&scenario==ParkScenario.Tree)SetVirtualTreeMode(!selected.magicTree);
                if(ParkDesktopInput.KeyDown(KeyCode.N))SceneManager.LoadScene(SceneNames[((int)scenario+1)%6]);
            }
            if(ParkDesktopInput.ClickDown && !ParkDesktopInput.PointerCapturedByUi && Camera.main) { var ray=Camera.main.ScreenPointToRay(ParkDesktopInput.Pointer); Point(ray.origin,ray.direction,true); }
#endif
        }
        string Hint() {
            if(selected && selected.UsesPreviewCastPoint && scenario!=ParkScenario.Room && scenario!=ParkScenario.Plant) {
                if(FitConfirmationPending || PlaneConfirmationPending)return "Finish Fit or Plane before casting.";
                return "Start 40 cm forward, 15 cm right and down. Stay within 20 cm of that point.\n"+
                    "A: pinch and release | B: index circle\nC: palm swipe | D: fist then open";
            }
            if(scenario==ParkScenario.Plant && selected && selected.UsesPreviewCastPoint) {
                if(FitConfirmationPending || PlaneConfirmationPending)return "Finish Fit or Plane before casting.";
                return "Start 40 cm forward, 15 cm right and down. Stay within 20 cm of that point.\n"+
                    (selected.PointFlowerMode
                    ? "Pinch: color | Circle: breathe\nSwipe: shape | Fist-open: scatter\nPoint to brush the petals."
                    : "Pinch: select | Circle: awaken\nSwipe: grow | Fist-open: reset");
            }
            if(scenario==ParkScenario.Room && selected && !selected.RoomSnowMode && !selected.RoomPortalMode) {
                if(FitConfirmationPending || PlaneConfirmationPending)
                    return "Finish Fit or Plane before casting. Open your hand after confirming.";
                if(rightHandUiCapture)return "Menu active. Release the pinch and move off the buttons before casting.";
                return "A Style: pinch, release in <0.5s\nB Lake: index circle 8-12cm in 1s\nC Jelly: palm swipe 18cm in 0.2s\nD Candy: Plane, fist then open";
            }
            return selected&&selected.PointFlowerMode?"Point with your index finger to move nearby points. A colors | B breathing | C morph | D scatter/regroup":selected&&selected.RoomSnowMode?"Snow room: A on/off | B gather | C wind | D freeze/unfreeze":selected&&selected.RoomPortalMode?"Portal room: Plane places both doors | A pick/release | B open/close | C send seed | D celebrate\nCast within 20 cm of the interaction centre; Undo/Reset: controls.":"Same as lighter: pinch-release A | point-circle B | palm-swipe C | fist-open D\nMove hand within 20 cm; UI Fit/Plane owns input while confirming. Undo/Reset: controls.";
        }
        string lastDirection;
        int lastRangeCm=-1;
        string lastRangeMessage;
        // The preview anchor stays fixed in world space. Express the correction
        // in the current view, including when the hand has passed the anchor.
        static string Correction(Vector3 v) {
            float x=Mathf.Abs(v.x),y=Mathf.Abs(v.y),z=Mathf.Abs(v.z);
            if(z>=x && z>=y)return v.z>0?"forward":"back toward you";
            if(x>=y)return v.x>0?"right":"left";
            return v.y>0?"up":"down";
        }
        string VirtualRangeHint(float metres,bool preview,Vector3 offset) {
            if(!float.IsFinite(metres))return "Waiting for a valid virtual target";
            int cm=Mathf.CeilToInt(metres*100f);
            var eye=preview?Camera.main:null;
            string direction=eye?Correction(eye.transform.InverseTransformDirection(offset)):preview?"closer":null;
            if(cm!=lastRangeCm || lastRangeMessage==null || direction!=lastDirection) {
                lastRangeCm=cm;
                lastDirection=direction;
                lastRangeMessage=preview?"Cast point: "+cm+" cm away. Move hand "+direction+". Aim within 20 cm."
                    :"Hand to virtual target: "+cm+" cm. Cast within 20 cm.";
            }
            return lastRangeMessage;
        }

        // This is the live recognition path, also replayable with synthetic joint-derived frames.
        public EditDimension ProcessMagicSample(TabletopHandSample frame,bool fresh) {
            LastRecognizedDimension=EditDimension.None;LastMagicAccepted=false;
            if(!fresh||!frame.Valid||rightHandUiCapture||FitConfirmationPending||PlaneConfirmationPending||
                !selected||!selected.tracked) {ResetHandState(false);return EditDimension.None;}
            if(gestureTarget!=selected) {rules.Interrupt();gestureReach.Reset();gestureTarget=selected;}
            if(requireGestureRelease) {
                rules.Interrupt();gestureReach.Reset();
                if(!frame.gesture.open||frame.gesture.pinch<TabletopGestureRules.PinchReleaseMeters) {status="Open hand before starting a new gesture";return EditDimension.None;}
                requireGestureRelease=false;return EditDimension.None;
            }
            selected.ObservePointFlowerHand(frame.gesture.index);
            var center=selected.InteractionCenter;
            var query=frame.ClosestTo(center);
            float metres=Vector3.Distance(query,center);
            if(!gestureReach.Observe(true,metres,frame.gesture.time)) {
                // A rejected sample ends the previous reach window. Returning to the
                // grace band alone cannot start another gesture.
                gestureReach.Reset();
                if(frame.gesture.fist || frame.gesture.pinch<=StudySpec.PinchDistanceThreshold)
                    requireGestureRelease=true;
                rules.Interrupt();status=selected.RoomPortalMode&&selected.RoomPortals&&selected.RoomPortals.UsesConfirmedSurface
                    ? "Move hand within 20 cm of the placed portal centre"
                    : selected.virtualTarget ? VirtualRangeHint(metres,selected.UsesPreviewCastPoint,center-query) : "Move hand within 20 cm of selected real target";
                return EditDimension.None;
            }
            selected.ObserveExperienceHand(frame.gesture.index,frame.gesture.time);
            var dimension=rules.Step(frame.gesture);status=rules.Status;
            DataLogger.Instance?.LogHandTrajectory(query,center);
            if(dimension!=EditDimension.None) {
                LastRecognizedDimension=dimension;
                dispatchSource="shared_hand_recognizer";
                try {LastMagicAccepted=DispatchDimension(dimension,query,true);}
                finally {dispatchSource="controller_api";}
            }
            return dimension;
        }
        public EditDimension ProcessHandSample(TabletopHandSample frame,bool fresh) {
            LastRecognizedDimension=EditDimension.None;LastMagicAccepted=false;
            if(rightHandUiCapture)waitForPinchRelease=true;
            if(!fresh||!frame.Valid) {ResetHandInteraction();lastHandSampleAt=-1;return EditDimension.None;}
            if(rightHandUiCapture) {
                // A tracked hand hovering over Stop still owns the UI, but is not a lost hand.
                // Cancel gesture recognition without cutting off the room's exit animation.
                if(scenario==ParkScenario.Room && selected && selected.tracked &&
                    !selected.RoomPortalMode && !selected.RoomSnowMode &&
                    (lastHandSampleAt<0 || (frame.gesture.time>=lastHandSampleAt &&
                     frame.gesture.time-lastHandSampleAt<=TabletopGestureRules.MaximumSampleGapSeconds))) {
                    lastHandSampleAt=frame.gesture.time;
                    ResetHandState(false);
                } else {ResetHandInteraction();lastHandSampleAt=-1;}
                return EditDimension.None;
            }
            lastHandSampleAt=frame.gesture.time;
            var index=frame.gesture.index;
            bool pinch=frame.gesture.pinch<=TabletopGestureRules.PinchEnterMeters;
            // A closed fist can also bring thumb and index together. Consume that
            // press until the hand uncurls and separates, including during Fit/Plane.
            if(frame.gesture.fist)waitForPinchRelease=true;
            else if(frame.gesture.pinch>=TabletopGestureRules.PinchReleaseMeters)waitForPinchRelease=false;
            bool began=pinch&&!waitForPinchRelease;
            if(began)waitForPinchRelease=true;
            pinchHeld=began||(pinchHeld&&waitForPinchRelease);
            fistHeld=frame.gesture.fist;
            if(selected&&!selected.tracked) {
                ResetHandInteraction();
                // A missing target can retain its ID for recovery. A fresh pinch may
                // still select a visible neighbour, but must never cast on this sample.
                if(began && !FitConfirmationPending && !PlaneConfirmationPending)
                    Point(index,index-frame.indexBase,true);
                return EditDimension.None;
            }
            if(selected){selected.Preview(index,true);selected.FollowRoomPhotoPalm(frame.gesture.palm);}
            if(began) {
                for(int n=0;n<buttons.Count;n++)if(Vector3.Distance(index,buttons[n].position)<.055f) {
                    Menu(buttonActions[n],index);ResetHandState(false);pinchHeld=true;return EditDimension.None;
                }
                if(FitConfirmationPending) {ConfirmFit(index,true);ResetHandState(false);pinchHeld=true;return EditDimension.None;}
                if(PlaneConfirmationPending) {ConfirmManualPlane(index,true);ResetHandState(false);pinchHeld=true;return EditDimension.None;}
                var previous=selected;Point(index,index-frame.indexBase,true);
                if(selected!=previous) {ResetHandState(false);pinchHeld=true;return EditDimension.None;}
            }
            // Preserve the pinch edge while the user holds it during calibration.
            // ResetHandState here would turn one held pinch into repeated confirmations.
            if(FitConfirmationPending||PlaneConfirmationPending) {
                rules.Interrupt();gestureReach.Reset();requireGestureRelease=true;return EditDimension.None;
            }
            return ProcessMagicSample(frame,true);
        }
#if XR_HANDS_1_1_OR_NEWER
        void OnUpdatedHands(XRHandSubsystem subsystem,XRHandSubsystem.UpdateSuccessFlags flags,XRHandSubsystem.UpdateType type) {
            if(type!=XRHandSubsystem.UpdateType.Dynamic)return;
            var recorder=ParkHandEvidence.Active;
            bool recording=!simulation&&recorder!=null;
            bool fresh=(flags&XRHandSubsystem.UpdateSuccessFlags.RightHandJoints)!=0;
            CaptureCurrentRoomUi(fresh);
            ParkHandEvidence.Row observation=recording?CaptureHandContext(fresh):default;
            TabletopHandSample frame=default;
            bool valid=false;
            EditDimension recognized=EditDimension.None;
            if(!fresh) {
                ResetHandInteraction();lastHandSampleAt=-1;
            } else {
                var camera=Camera.main;
                valid=TabletopHandSample.TryRead(subsystem.rightHand,camera?camera.transform.parent:null,
                    camera?camera.transform.right:Vector3.right,Time.unscaledTime,out frame);
                recognized=ProcessHandSample(frame,valid);
            }
            if(recording)RecordHandOutcome(recorder,observation,frame,valid,recognized);
        }
        ParkHandEvidence.Row CaptureHandContext(bool fresh) {
            return new ParkHandEvidence.Row {
                scene=Profile,target_before=selected?selected.instanceId:null,target_tracked_before=selected&&selected.tracked,
                joints_fresh=fresh,sample_seconds=Time.unscaledTime,target_distance_m=-1,
                ui_capture_before=rightHandUiCapture,fit_pending_before=FitConfirmationPending,
                plane_pending_before=PlaneConfirmationPending,release_pending_before=requireGestureRelease
            };
        }
        void RecordHandOutcome(ParkHandEvidence recorder,ParkHandEvidence.Row row,TabletopHandSample frame,
            bool valid,EditDimension recognized) {
            row.sample_valid=valid;
            if(valid) {
                var hand=frame.gesture;
                row.sample_seconds=hand.time;row.pinch_m=hand.pinch;
                row.palm=hand.palm;row.index_tip=hand.index;row.thumb_tip=frame.thumb;row.index_base=frame.indexBase;
                row.swipe_axis=hand.swipeAxis;row.extension=frame.extension;
                row.fist=hand.fist;row.open=hand.open;row.pointing=hand.pointing;
                if(selected) {
                    var center=selected.InteractionCenter;
                    var metres=Vector3.Distance(frame.ClosestTo(center),center);
                    if(float.IsFinite(metres))row.target_distance_m=metres;
                }
            }
            row.target_after=selected?selected.instanceId:null;
            if(selected && !selected.virtualTarget && valid && recognized!=EditDimension.None) {
                row.selection_source=selected.selectionSource;
                if(selected.tracked)row.latest_source=selected.latestSource;
            }
            row.in_reach_after=gestureReach.Allowed;
            row.recognized=recognized;
            row.spell_accepted=recognized!=EditDimension.None&&LastMagicAccepted;
            recorder.Append(row,Time.unscaledTime);
        }
#endif
        void OnDisable() {
#if XR_HANDS_1_1_OR_NEWER
            if(hands!=null)hands.updatedHands-=OnUpdatedHands;
            hands=null;
#endif
            Clear(false);
        }
    }
}

