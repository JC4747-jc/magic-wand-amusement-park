using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace MagicMR
{
    public enum ParkScenario { Tree, Bugs, Statue, Room, Plant, Pet }
    public enum ParkAction { Style, Awaken, Wind, Reward, Pull, Poke, Feed, GrowUp, GrowDown, Undo, Reset, Stop, Bloom }

    /// <summary>Virtual representation only. Root is a tracking/confirmed-placement anchor.</summary>
    public sealed partial class ParkActor : MonoBehaviour
    {
        public ParkScenario scenario;
        public string species = "Cat";
        public bool magicTree;
        public float interactionRadius = .65f;
        [Tooltip("Gesture range for explicitly virtual test objects; does not change real target distance checks.")]
        public float virtualInteractionRadius = 2f;
        public float cooldown = .45f;
        public float transitionSeconds = .7f;
        public float environmentRadius = .6f;
        public float headOffset = .38f;
        public bool reliableHeadPose;
        public bool confirmedPlane;
        public bool sizeConfirmed { get; private set; }
        public void SetVirtualPreviewSize(float height) {
            if(!virtualTarget || !built || !float.IsFinite(height) || height<.05f || height>1 || neutralBounds.size.y<.001f)return;
            if(scenario==ParkScenario.Pet)petPreviewExtent=height;
            float scale=height/Mathf.Max(neutralBounds.size.x,neutralBounds.size.y,neutralBounds.size.z);
            representationFit.localScale=Vector3.one*scale;
            representationFit.localPosition=-new Vector3(neutralBounds.center.x,neutralBounds.min.y,neutralBounds.center.z)*scale;
            sizeConfirmed=false;
            if(label)label.transform.localPosition=Vector3.up*(neutralBounds.size.y*scale+.08f);
        }
        Transform representationFit;
        Bounds neutralBounds;
        public Vector3 ConfirmedBottomWorld=>representationFit?representationFit.TransformPoint(new Vector3(neutralBounds.center.x,neutralBounds.min.y,neutralBounds.center.z)):transform.position;
        public float ConfirmedHeight=>sizeConfirmed?neutralBounds.size.y*representationFit.localScale.y:0;
        public bool FitRepresentation(Vector3 bottom,Vector3 top,bool valid) {
            if(!built || !tracked || Busy || !valid || !FinitePoint(bottom) || !FinitePoint(top) || Vector3.Dot(transform.up,Vector3.up)<.99f)return false;
            float height=top.y-bottom.y;
            if(height<.005f || height>3 || new Vector2(top.x-bottom.x,top.z-bottom.z).magnitude>.1f ||
                !FinitePoint(neutralBounds.center) || !FinitePoint(neutralBounds.size) || neutralBounds.size.y<.001f)return false;
            float scale=height/neutralBounds.size.y;
            representationFit.localScale=Vector3.one*scale;
            representationFit.localPosition=transform.InverseTransformPoint(bottom)-new Vector3(neutralBounds.center.x,neutralBounds.min.y,neutralBounds.center.z)*scale;
            sizeConfirmed=true;Feedback="Manual nominal height / bottom confirmed; no 3D pose inference";return true;
        }
        static bool FinitePoint(Vector3 p)=>float.IsFinite(p.x)&&float.IsFinite(p.y)&&float.IsFinite(p.z);
        internal bool SetTreeExperience(bool fantasy)
        {
            if(!built||scenario!=ParkScenario.Tree||!tracked||!isActiveAndEnabled||IsExiting||Busy)return false;
            var fitPosition=representationFit.localPosition;var fitScale=representationFit.localScale;bool fitted=sizeConfirmed,oriented=orientationConfirmed;
            magicTree=fantasy;ResetEffects();representationFit.localPosition=fitPosition;representationFit.localScale=fitScale;sizeConfirmed=fitted;orientationConfirmed=oriented;
            Feedback=(virtualTarget?"VIRTUAL ":"Selected Tree: ")+(fantasy?"Whomping willow":"Four seasons")+"; effects reset; open hand before casting";return true;
        }
        public bool orientationConfirmed { get; private set; }
        public bool ConfirmOrientation(float yaw) {
            if(!tracked || !float.IsFinite(yaw))return false;
            if(sizeConfirmed) { sizeConfirmed=false;representationFit.localPosition=Vector3.zero;representationFit.localScale=Vector3.one; }
            transform.rotation=Quaternion.Euler(0,yaw,0);orientationConfirmed=true;return true;
        }
        public Transform environmentAnchor;
        public Transform headAnchor;
        public string story = "I watched the seasons from a quiet pedestal.\nOne night, a wind carried a seed to my feet.\nI woke to shelter its first leaf.\nNow each visitor helps my little garden grow.";
        public string storySource = "Original fantasy; this monument's history is not identified";
        public AudioClip storyAudio;
        public bool virtualTarget = true;
        public string instanceId;
        [System.NonSerialized] public ParkHandEvidence.SourceFrame latestSource, selectionSource;
        public bool tracked = true;
        public Transform visual;
        public Material sharedMaterial;
        public TextMesh label;
        public float seasonTime;
        public float growthTime = .45f;
        public Vector3 windDirection = Vector3.right;
        public float windStrength = .2f;
        bool autumnGust, springGust, summerGust;
        public string Feedback { get; private set; } = "Ready";
        public bool Busy => motion != null || (roomPortalMode&&roomPortals&&roomPortals.IsTravelling);
        public bool IsExiting {get;private set;}
        float entryProgress=1;
        bool hasPresented;
        public float EntryProgress=>entryProgress;
        public int Affection => state.affection;
        // Each selected virtual enemy is one round; its defeated state is the score source of truth.
        public int VirtualScore=>scenario==ParkScenario.Bugs && state.rewarded?100:0;
        public bool RoomCandySelected=>scenario==ParkScenario.Room; // Legacy API: D is independent of A.
        public int RoomStyle=>roomMagic?roomMagic.Style:0;
        public bool RoomWindowRequested=>scenario==ParkScenario.Room&&state.awake;
        public bool RoomWindowWallPlaced=>roomMagic&&roomMagic.WallPlaced;
        public bool RoomLampRequested=>scenario==ParkScenario.Room&&state.bubble;
        RoomMagicVisual roomMagic;
        RoomPortalPuzzle roomPortals;bool roomPortalMode;
        RoomSnowMagic roomSnow;bool roomSnowMode;
        PointFlowerMorph pointFlower;bool pointFlowerMode;
        public bool RoomPortalMode=>roomPortalMode;
        public bool RoomSnowMode=>roomSnowMode;
        public bool PointFlowerMode=>pointFlowerMode;
        public RoomPortalPuzzle RoomPortals=>roomPortals;
        // Virtual Magic Window and potted plant only. Store the cast point once, in world space.
        // Moving the headset must not move the spell or extend real-object reach.
        Vector3? previewCastPoint;
        internal void PlacePreviewCastPoint(Vector3 eye,Vector3 forward,Vector3 right,Vector3 up) {
            if(!virtualTarget)return;
            Vector3 point=eye+forward*.40f+right*.15f-up*.15f;
            if(FinitePoint(point))previewCastPoint=point;
        }
        public bool UsesPreviewCastPoint=>virtualTarget &&
            !roomPortalMode && !roomSnowMode && !sizeConfirmed && previewCastPoint.HasValue;
        public Vector3 InteractionCenter => roomPortalMode && roomPortals && roomPortals.UsesConfirmedSurface
            ? roomPortals.SurfaceInteractionCenter : UsesPreviewCastPoint?previewCastPoint.Value:transform.position;
        internal void SetRoomReferenceVisible(bool visible)
        {
            foreach (var renderer in body)
                if (renderer) renderer.forceRenderingOff = !visible;
        }
        public RoomSnowMagic RoomSnow=>roomSnow;
        public PointFlowerMorph PointFlower=>pointFlower;
        public bool SetRoomPortalMode(bool value)=>SetRoomContent(value?1:0);
        public bool SetRoomSnowMode(bool value)=>SetRoomContent(value?2:0);
        internal void PlaceRoomWindowOnWall(Vector3 center, Quaternion rotation, float width)
        {
            roomMagic.PlaceOnWall(center,rotation,width);
        }
        bool SetRoomContent(int mode)
        {
            if(scenario!=ParkScenario.Room||!tracked||!isActiveAndEnabled||IsExiting||Busy||mode<0||mode>2)return false;
            if((roomPortalMode?1:roomSnowMode?2:0)==mode)return true;
            Cancel();state=default;history.Clear();FinishFantasyExit();roomMagic.SetStyle(0);roomMagic.SetWindow(0);
            if(mode==1&&!roomPortals){roomPortals=gameObject.AddComponent<RoomPortalPuzzle>();roomPortals.Initialize(this);}
            if(mode==2&&!roomSnow){roomSnow=gameObject.AddComponent<RoomSnowMagic>();roomSnow.Initialize(visual);}
            roomPortalMode=mode==1;roomSnowMode=mode==2;
            if(roomPortals)roomPortals.SetEnabled(roomPortalMode);if(roomSnow)roomSnow.SetActive(roomSnowMode);Revision++;
            Feedback=roomPortalMode?"Portal room: B links openings; A carries/releases light seed; C sends it through; D celebrates":roomSnowMode?"Snow room: A snow on/off; B gather; C wind; D freeze":"Magic window room: original A/B/C/D restored";
            return true;
        }
        public bool SetPointFlowerMode(bool value)
        {
            if(scenario!=ParkScenario.Plant||!tracked||!isActiveAndEnabled||IsExiting||Busy)return false;
            if(value==pointFlowerMode)return true;
            Cancel();state=default;history.Clear();
            if(value&&!pointFlower){pointFlower=gameObject.AddComponent<PointFlowerMorph>();pointFlower.Initialize(visual);}
            pointFlowerMode=value;if(pointFlower)pointFlower.SetActive(value);ApplyVisibility();Revision++;
            Feedback=value?"Particle flower: A colors; B breathing; C flower/sphere/cube/ring; D scatter":"Original plant effects restored";return true;
        }
        public void ObserveExperienceHand(Vector3 hand,float time){if(roomPortalMode&&roomPortals)roomPortals.ObserveHand(hand,time);if(roomSnowMode&&roomSnow)roomSnow.ObserveHand(hand,time);}
        internal void ObservePointFlowerHand(Vector3 hand){if(pointFlowerMode&&pointFlower)
                pointFlower.ObserveHand(UsesPreviewCastPoint ? pointFlower.CloudCenter+(hand-InteractionCenter) : hand);}
        public int Revision { get; private set; }

        [Serializable] struct State { public int style, affection; public bool awake, rewarded, bubble, sealedTree, scar, wind, bloom, petComic; public float growth, season, rainStart; }
        State state;
        readonly Stack<State> history = new Stack<State>();
        readonly List<Renderer> body = new List<Renderer>();
        readonly Dictionary<Renderer,Color> componentColors = new Dictionary<Renderer,Color>();
        readonly List<Transform> branches = new List<Transform>();
        readonly List<Transform> pool = new List<Transform>();
        Transform eyes, bubble, portal, jellyfish, scar, reward, environment, branchRoot, preview, spell, ears;
        readonly List<Transform> dreamContents=new List<Transform>();
        Transform[] stoppingEffects;
        Transform statueScan;
        StatueWishGarden statueGarden;
        NaturalBronzeBeast naturalBronze;
        Transform plantFlower;
        float bloomVisibility;
        float bugDefeatProgress;
        readonly List<Vector3> bugRestScales=new List<Vector3>();
        readonly List<Transform> plantPetals=new List<Transform>();
        public bool PlantBloomVisible=>plantFlower && plantFlower.gameObject.activeInHierarchy;
        const float PetDreamHeadLift=.12f;
        float petPreviewExtent;
        const float PetTouchRadius=.10f;
        float dreamVisibility;
        float windBlend;
        Vector3 dreamRestScale=Vector3.one*.2f;
        Vector3[] stoppingScales;
        Transform selectionHighlight;
        AudioSource audioSource;
        MaterialPropertyBlock block;
        Mesh fragmentMesh;
        Coroutine motion;
        float acceptedAt = -100, bend, spin, stretch, targetGrowth, targetSeason, styleMix;
        Vector3 dance;
        Color targetColor = new Color(.2f,.65f,.35f), currentColor;
        int particleCount;
        Quaternion rewardPlane=Quaternion.identity;
        float rewardSpreadScale=1f;
        Vector3 rewardDrift;
        Vector3 dreamPopOrigin;
        bool dreamPop;
        float particleStart;
        ParkAction particleKind;
        bool built;

        public void Build()
        {
            if (built) return; built = true;
            block = new MaterialPropertyBlock();
            if (sharedMaterial == null) throw new InvalidOperationException("ParkActor requires a shared URP material");
            if (visual == null) { visual = new GameObject("Visual - animation only").transform; visual.SetParent(transform,false); }
            representationFit=new GameObject("Manual fit - separate from tracking and animation").transform;representationFit.SetParent(transform,false);visual.SetParent(representationFit,false);
            audioSource = gameObject.AddComponent<AudioSource>(); audioSource.spatialBlend=1; audioSource.volume=.18f; audioSource.playOnAwake=false;
            eyes = new GameObject("Eyes").transform; eyes.SetParent(visual,false);
            switch(scenario)
            {
                case ParkScenario.Tree:
                    BuildNaturalTree();
                    BuildNaturalTreeMark();
                    BuildSeasonTreeFace();
                    break;
                case ParkScenario.Bugs:
                    BuildNaturalBug();
                    break;
                case ParkScenario.Statue:
                    var scan=new GameObject("Virtual statue scan ring").AddComponent<LineRenderer>();
                    statueScan=scan.transform;statueScan.SetParent(visual,false);
                    scan.useWorldSpace=false;scan.loop=true;scan.positionCount=48;scan.widthMultiplier=.006f;scan.sharedMaterial=sharedMaterial;
                    var scanColor=new MaterialPropertyBlock();scanColor.SetColor("_BaseColor",Color.cyan);scan.SetPropertyBlock(scanColor);
                    for(int i=0;i<48;i++) {float a=i*Mathf.PI*2/48;scan.SetPosition(i,new Vector3(Mathf.Cos(a)*.25f,0,Mathf.Sin(a)*.25f));}
                    statueScan.gameObject.SetActive(false);
                    BuildNaturalStatue();
                    break;
                case ParkScenario.Room:
                    roomMagic=gameObject.AddComponent<RoomMagicVisual>();
                    // Preview and tracked targets share the same shell-free visual layer.
                    roomMagic.Initialize(body.ToArray(),visual,passthrough:true);
                    BuildNaturalJellyfish();
                    break;
                case ParkScenario.Plant:
                    BuildNaturalPlant();
                    BuildNaturalBlossom();
                    break;
                case ParkScenario.Pet:
                    BuildNaturalPet();
                    break;
            }
            bubble=Part(visual,"Dream bubble",PrimitiveType.Sphere,new Vector3(0,headOffset,0),Vector3.one*.2f,new Color(.7f,.85f,1),false);
            dreamRestScale=bubble.localScale;
            // An opaque shell hid the selectable dream content inside it.
            if(scenario==ParkScenario.Pet) {
                bubble.GetComponent<Renderer>().enabled=false;
                var outline=new GameObject("Dream bubble outline").AddComponent<LineRenderer>();
                outline.transform.SetParent(bubble,false);outline.useWorldSpace=false;outline.loop=true;
                outline.positionCount=48;outline.widthMultiplier=.003f;outline.sharedMaterial=sharedMaterial;
                var tint=new MaterialPropertyBlock();tint.SetColor("_BaseColor",new Color(.7f,.85f,1));outline.SetPropertyBlock(tint);
                for(int i=0;i<48;i++) {float angle=i*Mathf.PI*2/48;outline.SetPosition(i,new Vector3(Mathf.Cos(angle)*.5f,Mathf.Sin(angle)*.5f,0));}
            }
            var food=Part(bubble,species=="Dog"?"Virtual bone":"Virtual fish",PrimitiveType.Cube,Vector3.zero,new Vector3(.18f,.18f,.08f),species=="Dog"?Color.white:new Color(1,.75f,.2f),false);
            food.GetComponent<MeshFilter>().sharedMesh=ParkFeedbackMeshes.Get(species=="Dog"?ParkFeedbackShape.Bone:ParkFeedbackShape.Fish);dreamContents.Add(food);
            foreach(var shape in new[]{ParkFeedbackShape.Star,ParkFeedbackShape.Heart}) {
                var content=Part(bubble,"Dream "+shape,PrimitiveType.Cube,Vector3.zero,Vector3.one*.12f,shape==ParkFeedbackShape.Heart?new Color(1,.2f,.45f):Color.yellow,false);
                content.GetComponent<MeshFilter>().sharedMesh=ParkFeedbackMeshes.Get(shape);dreamContents.Add(content);
            }
            if(scenario==ParkScenario.Pet)foreach(var content in dreamContents)content.localScale*=3;
            reward=scenario==ParkScenario.Tree?BuildTreeChest():Part(visual,"Reward chest",PrimitiveType.Cube,new Vector3(.2f,.06f,0),new Vector3(.12f,.08f,.1f),new Color(1,.7f,.1f),false);
            environment=new GameObject("Confirmed-plane environment only").transform; environment.SetParent(transform,false);
            if(scenario==ParkScenario.Statue){statueGarden=environment.gameObject.AddComponent<StatueWishGarden>();statueGarden.Initialize();}
            preview=Part(transform,"Gesture preview",PrimitiveType.Sphere,Vector3.zero,Vector3.one*.012f,Color.cyan,false);
            spell=Part(transform,"Spell transfer",PrimitiveType.Sphere,Vector3.zero,Vector3.one*.018f,Color.yellow,false);
            for(int i=0;i<32;i++) { var p=Part(visual,"Pooled feedback "+i,PrimitiveType.Cube,Vector3.zero,Vector3.one*.018f,Color.yellow,false); p.gameObject.SetActive(false); pool.Add(p); }
            fragmentMesh=pool[0].GetComponent<MeshFilter>().sharedMesh;
            if(label==null) { label=new GameObject("Local instructions").AddComponent<TextMesh>(); label.transform.SetParent(transform,false); label.transform.localPosition=Vector3.up*.72f; label.characterSize=.014f; label.fontSize=38; label.anchor=TextAnchor.MiddleCenter; }
            if(scenario==ParkScenario.Bugs)foreach(var renderer in body)bugRestScales.Add(renderer.transform.localScale);
            ResetEffects(); currentColor=targetColor;
            bool first=true;
            foreach(var renderer in body) { var bounds=NeutralGeometryBounds(renderer);for(int corner=0;corner<8;corner++) {
                var local=bounds.center+Vector3.Scale(bounds.extents,new Vector3((corner&1)==0?-1:1,(corner&2)==0?-1:1,(corner&4)==0?-1:1));
                var point=representationFit.InverseTransformPoint(renderer.transform.TransformPoint(local));
                if(first) { neutralBounds=new Bounds(point,Vector3.zero);first=false; } else neutralBounds.Encapsulate(point);
            } }
            bool passthroughRoom=scenario==ParkScenario.Room;
            // Fit still controls the room effects at their original authored proportions.
            if(passthroughRoom)neutralBounds=new Bounds(new Vector3(0,.275f,.025f),new Vector3(.8f,.55f,.55f));
            var highlightBounds=passthroughRoom
                ? new Bounds(Vector3.zero,new Vector3(.18f,.12f,.18f)) : neutralBounds;
            selectionHighlight=new GameObject("Selected virtual target highlight").transform;
            selectionHighlight.SetParent(representationFit,false);
            if(scenario==ParkScenario.Tree) {
                // Keep selection visible near the roots without boxing in the moving crown.
                selectionHighlight.localPosition=new Vector3(highlightBounds.center.x,highlightBounds.min.y+.008f,highlightBounds.center.z);
                float radius=Mathf.Clamp(highlightBounds.size.y*.13f,.05f,.16f);
                var gold=new MaterialPropertyBlock();
                gold.SetColor("_BaseColor",new Color(1.78f,1.21f,.43f));
                for(int i=0;i<4;i++) {
                    var arc=new GameObject("Tree selection arc").AddComponent<LineRenderer>();
                    arc.transform.SetParent(selectionHighlight,false);
                    arc.useWorldSpace=false;arc.sharedMaterial=sharedMaterial;arc.SetPropertyBlock(gold);
                    arc.positionCount=17;arc.startWidth=.002f;arc.endWidth=.007f;
                    arc.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;arc.receiveShadows=false;
                    for(int j=0;j<17;j++) {
                        float angle=(i*90f+j*4f)*Mathf.Deg2Rad;
                        arc.SetPosition(j,new Vector3(Mathf.Cos(angle)*radius,0,Mathf.Sin(angle)*radius));
                    }
                }
            } else for(int i=0;i<4;i++) {
                var point=new Vector3((i%2==0?highlightBounds.min.x:highlightBounds.max.x),highlightBounds.min.y,(i<2?highlightBounds.min.z:highlightBounds.max.z));
                Part(selectionHighlight,"Selection corner",PrimitiveType.Cube,point,Vector3.one*.018f,Color.cyan,false);
            }
            selectionHighlight.gameObject.SetActive(false);
            if(scenario==ParkScenario.Plant)BuildPlantDialogue(neutralBounds);
            if(scenario==ParkScenario.Statue)BuildStatueNarrative();
            if(statueScan) {
                float radius=Mathf.Max(neutralBounds.extents.x,neutralBounds.extents.z)+.015f;
                var line=statueScan.GetComponent<LineRenderer>();line.widthMultiplier=.003f;
                for(int i=0;i<48;i++){float a=i*Mathf.PI*2/48;line.SetPosition(i,new Vector3(Mathf.Cos(a)*radius,0,Mathf.Sin(a)*radius));}
            }
            entryProgress=Application.isPlaying?0:1;
            if(Application.isPlaying)visual.localScale=Vector3.zero;
        }
        static Bounds NeutralGeometryBounds(Renderer renderer)
        {
            // Nominal fitting uses the bind-pose mesh, not the skin's expanded culling box.
            // Bounds remain readable in a player without retaining a CPU copy of all vertices or baking a temporary mesh.
            return renderer is SkinnedMeshRenderer skin&&skin.sharedMesh?skin.sharedMesh.bounds:renderer.localBounds;
        }
        public void SetHighlighted(bool value) {
            value=value && tracked;
            if(selectionHighlight)selectionHighlight.gameObject.SetActive(value);
            if(label)label.color=value?Color.cyan:Color.white;
        }

        Transform Part(Transform parent,string name,PrimitiveType type,Vector3 position,Vector3 size,Color color,bool tint=true)
        {
            var go=GameObject.CreatePrimitive(type); go.name=name; go.transform.SetParent(parent,false); go.transform.localPosition=position; go.transform.localScale=size;
            var collider=go.GetComponent<Collider>(); if(Application.isPlaying) Destroy(collider); else DestroyImmediate(collider);
            var r=go.GetComponent<Renderer>(); r.sharedMaterial=sharedMaterial;
            var b=new MaterialPropertyBlock(); b.SetColor("_BaseColor",color); r.SetPropertyBlock(b); if(tint) {body.Add(r);componentColors[r]=color;}
            return go.transform;
        }

        public bool TryAction(ParkAction action,Vector3 hand,bool valid)
        {
            if(IsExiting) {Feedback="Scene exit in progress";return false;}
            if(!built) Build();
            if(action==ParkAction.Reset) { ResetEffects(); return true; }
            if(action==ParkAction.Bloom && scenario!=ParkScenario.Plant) {Feedback="Bloom is a virtual plant action";return false;}
            if(!FinitePoint(hand)) {Feedback="Blocked: invalid hand position";return false;}
            if(action==ParkAction.Stop&&pointFlowerMode&&pointFlower){if(!isActiveAndEnabled||!tracked||!valid)return false;pointFlower.ResetCloud();Feedback="Point flower motion stopped";return true;}
            if(action==ParkAction.Stop) {
                if(!isActiveAndEnabled || !tracked || !valid || (scenario!=ParkScenario.Room && scenario!=ParkScenario.Pet && scenario!=ParkScenario.Statue)) {Feedback="Blocked: stop requires an active tracked fantasy target";return false;}
                if(stoppingEffects!=null)return true;
                var visibleParticles=new List<Transform>();var scales=new List<Vector3>();
                foreach(var p in pool)if(p.gameObject.activeSelf) {visibleParticles.Add(p);scales.Add(p.localScale);}
                Cancel();
                for(int i=0;i<visibleParticles.Count;i++) {visibleParticles[i].localScale=scales[i];visibleParticles[i].gameObject.SetActive(true);}
                motion=StartCoroutine(StopFantasy());return true;
            }
            float radius=virtualTarget?virtualInteractionRadius:interactionRadius;
            if(!isActiveAndEnabled || !tracked || !valid || !float.IsFinite(radius) || radius<=0) { Feedback="Blocked: target / tracking / distance"; return false; }
            Vector3 interactionPoint=InteractionCenter;
            bool physicalPetContact=scenario==ParkScenario.Pet && !virtualTarget && (action==ParkAction.Poke || action==ParkAction.Feed);
            if(physicalPetContact) {
                if(!reliableHeadPose || !headAnchor || !FinitePoint(headAnchor.position)) {
                    Feedback="Blocked: pet head position is not verified; use virtual dream controls";return false;
                }
                interactionPoint=headAnchor.position;
                if(action==ParkAction.Poke)interactionPoint+=Vector3.up*PetDreamHeadLift;
                radius=Mathf.Min(radius,PetTouchRadius);
            }
            if(Vector3.Distance(hand,interactionPoint)>radius) {
                Feedback=physicalPetContact?"Blocked: hand outside pet contact range":"Blocked: target / tracking / distance";return false;
            }
            if(Busy || Time.unscaledTime-acceptedAt<cooldown) { Feedback="Blocked: transition / cooldown"; return false; }
            if(roomPortalMode&&roomPortals){bool accepted=roomPortals.TryAction(action,hand);Feedback=roomPortals.Status;if(accepted){acceptedAt=Time.unscaledTime;Revision++;}return accepted;}
            if(roomSnowMode&&roomSnow){bool accepted=roomSnow.TryAction(action);Feedback=roomSnow.Status;if(accepted){acceptedAt=Time.unscaledTime;Revision++;}return accepted;}
            if(pointFlowerMode&&pointFlower){bool accepted=pointFlower.TryAction(action);Feedback=pointFlower.Status;if(accepted){acceptedAt=Time.unscaledTime;Revision++;}return accepted;}
            if(action==ParkAction.Undo) { Undo(); return true; }
            if(scenario==ParkScenario.Room&&!virtualTarget&&action==ParkAction.Awaken&&!RoomWindowWallPlaced) {
                Feedback="Use Place window to mark the wall before casting B";return false;
            }
            if(scenario==ParkScenario.Bugs && action==ParkAction.Reward && state.rewarded) { Feedback="Already defeated; Reset starts a new virtual round";return false; }
            if((scenario==ParkScenario.Statue || scenario==ParkScenario.Room) && action==ParkAction.Reward && (!confirmedPlane || environmentAnchor==null)) { Feedback="Confirm a ground/ceiling plane first"; return false; }
            if(scenario==ParkScenario.Pet && (action==ParkAction.Feed || action==ParkAction.Poke) && !state.bubble) { Feedback="Pull open dream bubble first"; return false; }
            if(scenario==ParkScenario.Pet && action==ParkAction.Wind && !state.bubble) { Feedback="Open a dream bubble before swiping to pop it"; return false; }
            if(scenario==ParkScenario.Tree && magicTree && action==ParkAction.Reward && !state.scar) { Feedback="Swipe C to reveal the breathing scar before sealing"; return false; }
            if(scenario==ParkScenario.Pet&&naturalPetRig)naturalPetRig.SetWalking(false);
            // A new spell may arrive while foliage is still blending. Preserve the
            // selected season, so undo cannot freeze the tree between seasons.
            state.growth=growthTime;
            state.season=scenario==ParkScenario.Tree && !magicTree ? targetSeason : seasonTime;
            history.Push(state); acceptedAt=Time.unscaledTime;
            motion=StartCoroutine(Perform(action,hand)); return true;
        }

        IEnumerator StopFantasy() {
            yield return FadeFantasyEffects();motion=null;
        }
        IEnumerator FadeFantasyEffects() {
            Feedback="Stopping virtual effects";
            var exiting=new List<Transform>{bubble,portal};
            if(roomMagic)exiting.Add(roomMagic.Window);
            if(statueGarden)exiting.Add(environment);
            foreach(var p in pool)if(p.gameObject.activeSelf)exiting.Add(p);
            stoppingEffects=exiting.ToArray();stoppingScales=new Vector3[stoppingEffects.Length];
            float jellyOpacity=naturalJellyfish?naturalJellyfish.Visibility:0;
            for(int i=0;i<stoppingEffects.Length;i++)if(stoppingEffects[i])stoppingScales[i]=stoppingEffects[i].localScale;
            float elapsed=0;
            while(elapsed<.3f) {
                elapsed+=Time.unscaledDeltaTime;
                for(int i=0;i<stoppingEffects.Length;i++)if(stoppingEffects[i])stoppingEffects[i].localScale=stoppingScales[i]*(1-Mathf.SmoothStep(0,1,elapsed/.3f));
                if(naturalJellyfish && jellyOpacity>0) {
                    // Keep the bell pulsing along the entry curve instead of collapsing its mesh.
                    naturalJellyfish.SetVisibility(jellyOpacity*(1-Mathf.SmoothStep(0,1,elapsed/.3f)));
                    StepRoomJellyfish(0,Time.unscaledTime);
                }
                yield return null;
            }
            FinishFantasyExit();
        }
        void FinishFantasyExit() {
            state.awake=state.bubble=state.wind=state.rewarded=false;
            if(naturalBronze)naturalBronze.ResetPose();if(naturalStatueStretch)naturalStatueStretch.ResetPose();if(bronzeStretch)bronzeStretch.ResetPose();
            if(naturalJellyfish)naturalJellyfish.ResetPose();if(roomMagic)roomMagic.SetWindow(0);
            if(statueGarden)statueGarden.Clear();
            dreamVisibility=0;
            RestoreStoppedScales();particleCount=0;foreach(var p in pool)p.gameObject.SetActive(false);
            ApplyVisibility();Feedback="Virtual effects stopped";
        }
        void RestoreStoppedScales() {
            if(stoppingEffects==null)return;
            for(int i=0;i<stoppingEffects.Length;i++)if(stoppingEffects[i])stoppingEffects[i].localScale=stoppingScales[i];
            stoppingEffects=null;stoppingScales=null;
        }
        IEnumerator Perform(ParkAction action,Vector3 hand)
        {
            Feedback="Accepted: "+action; preview.gameObject.SetActive(false); spell.gameObject.SetActive(true);
            Vector3 from=transform.InverseTransformPoint(hand); float elapsed=0;
            audioSource.PlayOneShot(MagicMRAudioFactory.Whoosh,.6f);
            while(elapsed<.3f) { elapsed+=Time.unscaledDeltaTime; spell.localPosition=Vector3.Lerp(from,Vector3.up*.15f,Mathf.SmoothStep(0,1,elapsed/.3f)); yield return null; }
            spell.gameObject.SetActive(false); Revision++;
            if (scenario == ParkScenario.Tree && magicTree && state.wind &&
                (action == ParkAction.Awaken || action == ParkAction.Wind ||
                 action == ParkAction.Reward || action == ParkAction.Poke))
            {
                // The cast can finish while the previous lash is still rebounding.
                // Start at the displayed pose, not the new curve's neutral origin.
                if (willowFrom == null || willowFrom.Length != branches.Count)
                    willowFrom = new Quaternion[branches.Count];
                for (int i = 0; i < branches.Count; i++)
                    willowFrom[i] = branches[i].localRotation;
                willowBlendStart = Time.unscaledTime;
            }
            switch(action)
            {
                case ParkAction.Style:
                    if(scenario==ParkScenario.Plant) {SetHighlighted(true);Feedback="Plant selected";break;}
                    if(scenario==ParkScenario.Pet) {state.petComic=!state.petComic;Feedback=state.petComic?"Pet: manga outline":"Pet: natural appearance";break;}
                    if(scenario==ParkScenario.Bugs) {state.style=state.style==2?0:2;Feedback=state.style==2?"Insect: 8bit voxel appearance":"Insect: natural appearance";break;}
                    if(scenario==ParkScenario.Statue) {state.style=1-state.style;Feedback=state.style==1?"Statue: cartoon appearance":"Statue: original material";break;}
                    if(scenario==ParkScenario.Room){state.style=state.style==1?2:1;Feedback=state.style==1?"Room: watercolor wash":"Room: cyber lines";break;}
                    if(scenario==ParkScenario.Tree && !magicTree) {state.style=1-state.style;Feedback=state.style==1?"Season tree: anime canopy":"Season tree: natural canopy";}
                    else if(scenario==ParkScenario.Tree) {state.style=1-state.style;Feedback=state.style==1?"Willow: dark woodland":"Willow: natural woodland";}
                    else {
                        int variants=scenario==ParkScenario.Room?2:3;
                        state.style=(state.style+1)%variants;
                        targetColor=state.style==1?new Color(.15f,.16f,.2f):state.style==2?new Color(.9f,.3f,.5f):new Color(.25f,.65f,.4f);
                    }
                    break;
                case ParkAction.Awaken:
                    if(scenario==ParkScenario.Room){state.awake=true;roomMagic.BeginPhotoScene(hand);Feedback="Room photo gathers at casting hand, then releases into the virtual window";break;}
                    state.awake=true;Emit(ParkAction.Awaken,16);
                    if(scenario==ParkScenario.Tree&&magicTree){state.wind=true;state.sealedTree=false;state.rewarded=false;treeGustUntil=Time.unscaledTime+WillowLashDuration;Feedback="Willow: branch lash and recovery";}
                    // HCI MangaPet B (circle): open the dream, including on repeated casts.
                    if(scenario==ParkScenario.Pet) { state.bubble=true; Feedback="Dream opened; swipe to pop"; }
                    if(scenario==ParkScenario.Plant){StartPlantVoice();Feedback="Virtual plant: A little light helps me grow.";}
                    if(scenario==ParkScenario.Tree&&!magicTree)Feedback="Season tree awakened";
                    if(scenario==ParkScenario.Statue) {
                        Feedback=naturalStatueStretch?"Virtual statue: stretching and returning to rest":"Bronze guardian: bowing, stretching and returning to rest";
                    }
                    break;
                case ParkAction.Pull: state.bubble=scenario==ParkScenario.Pet?!state.bubble:true; break;
                case ParkAction.Bloom: state.bloom=!state.bloom;Feedback=state.bloom?"Virtual blossom opening":"Virtual blossom closing";break;
                case ParkAction.Poke: state.bubble=false; if(magicTree) { state.sealedTree=true; Feedback="Scar soothed; decorative branches rest"; } Emit(ParkAction.Poke,20); break;
                case ParkAction.Feed:
                    state.affection++;
                    Emit(ParkAction.Feed,12);
                    if(naturalPetRig&&virtualTarget)yield return FeedVirtualPet();
                    else if(naturalPetRig)naturalPetRig.Sniff();
                    break;
                case ParkAction.GrowUp: targetGrowth=Mathf.Clamp01(growthTime+.2f); targetSeason=seasonTime+.25f; break;
                case ParkAction.GrowDown: targetGrowth=Mathf.Clamp01(growthTime-.2f); targetSeason=seasonTime-.25f; break;
                case ParkAction.Reward:
                    if(scenario==ParkScenario.Room){state.rewarded=true;Feedback="Room: candy rain below confirmed ceiling";Emit(ParkAction.Reward,24);state.rainStart=particleStart;break;}
                    if(scenario==ParkScenario.Statue){state.rewarded=true;Feedback="Virtual lotus wish tree unfolding on the confirmed ground";Emit(ParkAction.Reward,12);break;}
                    if(scenario==ParkScenario.Tree&&!magicTree) {
                        state.wind=true;treeGustUntil=Time.unscaledTime+2.4f;
                        windDirection=(hand-transform.position).sqrMagnitude>.001f?(transform.position-hand).normalized:Vector3.right;
                        EmitForSeason(ParkAction.Wind,24,targetSeason);
                        Feedback=particleCount==0?"Winter gust: branches sway":"Seasonal gust: falling foliage";
                        break;
                    }
                    if(scenario==ParkScenario.Plant) {
                        // Clear the magic, not the confirmed real-world placement or undo snapshot.
                        StopPlantVoice();
                        state=default;targetGrowth=.45f;targetSeason=0;targetColor=new Color(.25f,.65f,.4f);
                        // Selection is controller navigation state, not a magic effect.
                        particleCount=0;foreach(var p in pool)p.gameObject.SetActive(false);
                        Feedback="Plant effects cleared; placement retained";break;
                    }
                    state.rewarded=true; state.sealedTree=magicTree; state.bubble=false; if(scenario==ParkScenario.Tree&&magicTree){state.wind=false;Feedback="Willow sealed; treasure revealed";} if(scenario==ParkScenario.Pet) { state.affection++; state.style=0; targetColor=new Color(.25f,.65f,.4f); } Emit(ParkAction.Reward,24); if(scenario==ParkScenario.Bugs)Feedback="+100 virtual EXP / coins; physical insect remains visible"; break;
                case ParkAction.Wind:
                    if(scenario==ParkScenario.Room){state.bubble=true;Emit(ParkAction.Wind,6);Feedback="Room: jellyfish lamp floating";break;}
                    if(scenario==ParkScenario.Tree&&magicTree){state.scar=true;state.sealedTree=false;state.rewarded=false;state.wind=false;Feedback="Willow: breathing bark mark; fist-open to seal";break;}
                    if(scenario==ParkScenario.Tree&&!magicTree) {
                        targetSeason+=.25f;Feedback="Season: "+new[]{"Spring","Summer","Autumn","Winter"}[(int)(Mathf.Repeat(targetSeason,1)*4)%4];break;
                    }
                    if(scenario==ParkScenario.Plant) {targetGrowth=targetGrowth>.5f?0:1;Feedback=targetGrowth>.5f?"Plant growing":"Plant returning to seedling";break;}
                    // HCI MangaPet C is a remote spell on the bubble, not a physical head poke.
                    // Keep Poke/Feed's verified-head gates for direct-touch interactions.
                    if(scenario==ParkScenario.Pet) {
                        state.bubble=false;
                        Emit(ParkAction.Poke,20);
                        dreamPop=true;
                        dreamPopOrigin=bubble.position;
                        Feedback="Dream popped"; break;
                    }
                    state.wind=true;
                    windDirection=(hand-transform.position).sqrMagnitude>.001f?(transform.position-hand).normalized:Vector3.right;
                    Emit(ParkAction.Wind,24); if(scenario==ParkScenario.Statue) { Feedback=story+"\nSource: "+storySource; StartStatueNarrative(); } break;
            }
            if(!(scenario==ParkScenario.Plant&&action==ParkAction.Awaken))audioSource.PlayOneShot(action==ParkAction.Reward?MagicMRAudioFactory.Ding:MagicMRAudioFactory.ResetChime,.5f);
            elapsed=0; float duration=action==ParkAction.Awaken&&naturalStatueStretch?naturalStatueStretch.Duration:
                action==ParkAction.Awaken&&bronzeStretch?bronzeStretch.Duration:Mathf.Max(.3f,transitionSeconds);
            while(elapsed<duration)
            {
                elapsed+=Time.unscaledDeltaTime; float t=Mathf.Clamp01(elapsed/duration); float pulse=Mathf.Sin(t*Mathf.PI);
                if(action==ParkAction.Awaken && scenario==ParkScenario.Statue){if(naturalStatueStretch)naturalStatueStretch.Sample(t);else if(bronzeStretch)bronzeStretch.Sample(t);else SetScanProgress(t);}
                stretch=action==ParkAction.Awaken?pulse:0;
                // Willow windup -> bounded side sweep -> recovery; never moves the anchor.
                bend=0; // Willow B owns the bounded branch-only lash in StepTreeWind.
                spin=action==ParkAction.Wind && scenario==ParkScenario.Bugs?Mathf.SmoothStep(0,1,t)*720:0;
                dance=action==ParkAction.Awaken && scenario==ParkScenario.Bugs?Vector3.right*(Mathf.Min(5,Mathf.FloorToInt(t*6))%2==0?.04f:-.04f):Vector3.zero;
                yield return null;
            }
            if(statueScan)statueScan.gameObject.SetActive(false);
            bend=spin=stretch=0; dance=Vector3.zero; motion=null;
        }
        void SetScanProgress(float progress) {
            if(!statueScan)return;
            bool visible=tracked && float.IsFinite(progress) && progress>=0 && progress<1;
            statueScan.gameObject.SetActive(visible);
            if(visible)statueScan.localPosition=new Vector3(neutralBounds.center.x,Mathf.Lerp(neutralBounds.min.y,neutralBounds.max.y,progress),neutralBounds.center.z);
        }

        void Emit(ParkAction kind,int count) => EmitForSeason(kind,count,seasonTime);

        void EmitForSeason(ParkAction kind,int count,float season) {
            // The continuous D rain owns the shared pool; C may still turn on its lamp.
            if(scenario==ParkScenario.Room&&kind==ParkAction.Wind&&state.rewarded)return;
            particleKind=kind; particleCount=Mathf.Min(count,pool.Count); particleStart=Time.unscaledTime;
            dreamPop=false;
            if(scenario==ParkScenario.Pet && kind==ParkAction.Reward){
                // Freeze the spread direction at the cast so a head turn won't drag the hearts.
                // Snapshot angular compensation once. Preserve the calibrated pet's
                // scale and avoid pulsing the whole fan as the viewer moves.
                var eye=Camera.main;
                float width=Mathf.Abs(visual.lossyScale.x);
                float range=eye?Vector3.Distance(eye.transform.position,visual.position):0f;
                rewardSpreadScale=width>.001f && float.IsFinite(range)
                    ? Mathf.Clamp(.62f*range/width,1f,1.85f):1f;
                // Drift away from the camera-mounted menu as the fan opens.
                // Snapshot once so subsequent head motion does not drag the effect.
                rewardDrift=Vector3.zero;
                var menu=eye ? eye.transform.Find("Shared scene menu") as RectTransform : null;
                if(menu && menu.gameObject.activeInHierarchy && width>.001f) {
                    var edge=eye.transform.InverseTransformPoint(menu.TransformPoint(menu.rect.xMax,0f,0f));
                    var origin=eye.transform.InverseTransformPoint(visual.position);
                    if(edge.z>.001f && origin.z>eye.nearClipPlane) {
                        float left=edge.x*origin.z/edge.z;
                        float right=origin.z*Mathf.Tan(.5f*eye.fieldOfView*Mathf.Deg2Rad)*Mathf.Min(1f,eye.aspect);
                        float reach=.54f*rewardSpreadScale*width;
                        float target=left+reach<=right-reach ? Mathf.Clamp(origin.x,left+reach,right-reach) : (left+right)*.5f;
                        float offset=Mathf.Clamp(target-origin.x,-reach,reach);
                        rewardDrift=visual.InverseTransformVector(eye.transform.right*offset);
                    }
                }
                var forward=Vector3.ProjectOnPlane(bubble.forward,Vector3.up);
                rewardPlane=Quaternion.Inverse(visual.rotation)*(forward.sqrMagnitude>.0001f ?
                    Quaternion.LookRotation(forward,Vector3.up) : visual.rotation);
            }
            if(scenario==ParkScenario.Room && kind==ParkAction.Wind)particleCount=Mathf.Min(particleCount,6);
            if(scenario==ParkScenario.Tree && kind!=ParkAction.Wind)particleCount=Mathf.Min(particleCount,6);
            if(scenario==ParkScenario.Statue && kind==ParkAction.Awaken)particleCount=Mathf.Min(particleCount,6);
            int windSeason=(int)(Mathf.Repeat(season,1)*4)%4;
            bool seasonalWind=scenario==ParkScenario.Tree && !magicTree && kind==ParkAction.Wind;
            autumnGust=seasonalWind && windSeason==2;
            springGust=seasonalWind && windSeason==0;
            summerGust=seasonalWind && windSeason==1;
            if(scenario==ParkScenario.Tree && kind==ParkAction.Wind && windSeason==3)particleCount=0;
            for(int i=0;i<particleCount;i++) {
                var shape=ParkFeedbackShape.Star; var color=Color.yellow;
                if(scenario==ParkScenario.Room && kind==ParkAction.Wind){shape=ParkFeedbackShape.Mote;color=new Color(.68f,.80f,.85f);}
                if(scenario==ParkScenario.Tree && kind!=ParkAction.Wind){shape=ParkFeedbackShape.Mote;color=new Color(.70f,.59f,.40f);}
                if(scenario==ParkScenario.Statue && kind==ParkAction.Awaken){
                    if(naturalStatueStretch)color=Color.Lerp(new Color(1,.58f,.16f),new Color(1,.95f,.65f),1-i/2*.4f);
                    else if(bronzeStretch)color=i%2==0 ? new Color(1,.78f,.32f) : new Color(.23f,1,.83f);
                    else {shape=ParkFeedbackShape.Mote;color=new Color(.62f,.53f,.37f);}
                }
                if(scenario==ParkScenario.Bugs && kind==ParkAction.Awaken) {
                    shape=i<6?ParkFeedbackShape.BeatNote:ParkFeedbackShape.Mote;
                    color=i%2==0?new Color(.09f,.96f,1):new Color(1,.22f,.62f);
                }
                if(scenario==ParkScenario.Bugs && kind==ParkAction.Reward)shape=ParkFeedbackShape.Coin;
                if(scenario==ParkScenario.Pet && (kind==ParkAction.Feed || kind==ParkAction.Reward)) {
                    shape=ParkFeedbackShape.Heart;
                    color=kind==ParkAction.Feed || i%3==0 ? new Color(1,.2f,.45f) :
                        i%3==1 ? new Color(1,.49f,.62f) : new Color(1,.75f,.58f);
                }
                if(scenario==ParkScenario.Room && kind==ParkAction.Reward) {
                    shape=ParkFeedbackShape.Candy;
                    color=i%3==0?new Color(1,.56f,.72f):i%3==1?new Color(.45f,.94f,1):new Color(1,.81f,.42f);
                }
                if(scenario==ParkScenario.Tree && kind==ParkAction.Wind) { shape=ParkFeedbackShape.Leaf;
                    color=Color.Lerp(new Color(.32f,.61f,.12f),new Color(.78f,.96f,.27f),(i*7%17)/16f); }
                if(summerGust)
                    color=Color.Lerp(new Color(.39f,.76f,.20f),new Color(.94f,1f,.35f),(i*7%17)/16f);
                if(IsSpringPetal(i)) {
                    shape=ParkFeedbackShape.Petal;
                    color=Color.Lerp(new Color(1,.26f,.47f),new Color(1,.85f,.76f),(i*7%17)/16f);
                }
                if(autumnGust) {
                    shape=ParkFeedbackShape.Ginkgo;
                    color=Color.Lerp(new Color(.94f,.29f,.035f),new Color(1,.78f,.15f),(i*7%17)/16f);
                }
                bool fragment=scenario==ParkScenario.Bugs && kind==ParkAction.Reward && i<8;
                pool[i].GetComponent<MeshFilter>().sharedMesh=fragment?fragmentMesh:ParkFeedbackMeshes.Get(shape);
                if(fragment)color=new Color(.5f,.16f,.1f);
                var r=pool[i].GetComponent<Renderer>();r.GetPropertyBlock(block);block.SetColor("_BaseColor",color);r.SetPropertyBlock(block);
            }
        }
        public void Preview(Vector3 world,bool valid) { if(!built)return; preview.gameObject.SetActive(valid && tracked && !Busy); if(valid)preview.position=world; }
        public void EndHandInteraction() {
            if(!built)return;
            // Interrupt transient animation and continuous emissions even after the spell coroutine ends.
            // Keep discrete scene choices (including the pet's dream content) for recovery.
            Cancel();state.wind=false;
            if(scenario==ParkScenario.Room)FinishFantasyExit();
            else ApplyVisibility();
            Preview(Vector3.zero,false);
        }
        public void SetTracked(bool value) {
            if(tracked==value)return;tracked=value;
            if(!value) {
                // Brief pet occlusion ends motion but keeps the chosen dream and affection.
                // Full Reset/scene exit still clears everything through ResetEffects.
                if(scenario==ParkScenario.Pet){Cancel();reliableHeadPose=false;headAnchor=null;}else ResetEffects();
                Feedback="TARGET_LOST - interaction paused";
            } else {
                if(!hasPresented)entryProgress=0;
                // Ease the saved dream back in without moving the calibrated pet or replaying B.
                if(scenario==ParkScenario.Pet && bubble){
                    dreamVisibility=state.bubble ? Mathf.Min(.45f,dreamVisibility) : 0f;
                    StepDreamTransition(0f);
                }
                Feedback="Target recovered; waiting for a new gesture";
            }
            if(visual)visual.gameObject.SetActive(value);
            if(!value)SetHighlighted(false);
        }
        public void Undo()
        {
            Cancel();
            if(history.Count>0)
            {
                state=history.Pop();
                targetGrowth=growthTime=state.growth;
                targetSeason=seasonTime=state.season;
                targetColor=state.style==1?new Color(.15f,.16f,.2f):state.style==2?new Color(.9f,.3f,.5f):new Color(.25f,.65f,.4f);
                Revision++;
                ApplyGrowthPose();
                if(scenario==ParkScenario.Bugs){bugDefeatProgress=state.rewarded?1:0;ApplyBugDefeatPose();}
                if(scenario==ParkScenario.Room && state.rewarded && tracked && confirmedPlane && environmentAnchor)
                {
                    // Cancel clears the shared pool. Restore D at the original phase
                    // so undoing another spell cannot restart the staggered drops.
                    Emit(ParkAction.Reward,24);
                    particleStart=state.rainStart;
                    // Input may run after this frame's actor update.
                    float age=Mathf.Max(0,Time.unscaledTime-particleStart);
                    var rainEye=RainEye();
                    for(int i=0;i<particleCount;i++){
                        PoseCandy(pool[i],i,age);
                        ProtectLakeView(pool[i],rainEye);
                        pool[i].gameObject.SetActive(true);
                    }
                }
                ApplyVisibility();
            }
            Feedback="Undo latest effect";
        }
        void ApplyGrowthPose() {
            if(scenario==ParkScenario.Plant && branchRoot)branchRoot.localScale=new Vector3(1,Mathf.Lerp(.15f,1.4f,growthTime),1);
            if(scenario==ParkScenario.Tree){ApplyNaturalTreeGrowth();ApplyNaturalTreeSeason();}
        }
        public void ResetEffects()
        {
            entryProgress=1;
            if(statueGarden)statueGarden.Clear();
            orientationConfirmed=false;sizeConfirmed=false;
            if(representationFit) { representationFit.localPosition=Vector3.zero;representationFit.localScale=Vector3.one; }
            Cancel(); history.Clear(); state=default; targetGrowth=growthTime=.45f; targetSeason=seasonTime=0; targetColor=new Color(.25f,.65f,.4f); Revision++; Feedback="Reset";
            if(roomMagic)roomMagic.ClearWallPlacement();
            acceptedAt=-100;currentColor=targetColor;styleMix=0;
            ApplyComponentColors(0);
            StepNaturalBug(0,false);
            dreamVisibility=0;if(bubble && scenario==ParkScenario.Pet)bubble.localScale=dreamRestScale;
            if(naturalJellyfish)naturalJellyfish.ResetPose();if(roomMagic)roomMagic.SetWindow(0);
            bloomVisibility=0;if(plantFlower) {plantFlower.localScale=Vector3.zero;plantFlower.gameObject.SetActive(false);}
            if(naturalBronze)naturalBronze.ResetPose();if(naturalStatueStretch)naturalStatueStretch.ResetPose();if(bronzeStretch)bronzeStretch.ResetPose();
            if(scenario==ParkScenario.Plant && branchRoot) {branchRoot.localRotation=Quaternion.identity;StepPlantAnimation(0,0);branchRoot.localRotation=Quaternion.identity;}
            bugDefeatProgress=0;ApplyBugDefeatPose();
            windBlend=0;
            if(scenario==ParkScenario.Tree)ResetNaturalTreePose();
            confirmedPlane=false; environmentAnchor=null; reliableHeadPose=false; headAnchor=null;
            if(visual) { visual.localPosition=Vector3.zero; visual.localRotation=Quaternion.identity; visual.localScale=scenario==ParkScenario.Pet?Vector3.one*Mathf.Lerp(.6f,1.15f,.45f):Vector3.one; }
            if(roomPortals)roomPortals.ResetPlacement();
            if(scenario==ParkScenario.Plant && branchRoot)branchRoot.localScale=new Vector3(1,Mathf.Lerp(.15f,1.4f,.45f),1);
            if(built) ApplyVisibility();
        }
        void Cancel() {
            willowBlendStart = float.NegativeInfinity;
            if(roomSnow)roomSnow.Clear();if(pointFlower)pointFlower.ResetCloud(); if(roomPortals)roomPortals.Clear(); if(roomMagic)roomMagic.CancelPhotoScene(); StopStatueNarrative(); StopPlantVoice(); if(statueScan)statueScan.gameObject.SetActive(false);StopPetMeal();if(naturalBronze)naturalBronze.ResetPose();if(naturalStatueStretch)naturalStatueStretch.ResetPose();if(bronzeStretch)bronzeStretch.ResetPose();StopAllCoroutines(); RestoreStoppedScales();motion=null; if(audioSource)audioSource.Stop(); particleCount=0; foreach(var p in pool)if(p)p.gameObject.SetActive(false); if(preview)preview.gameObject.SetActive(false); if(spell)spell.gameObject.SetActive(false); bend=spin=stretch=0; dance=Vector3.zero; }
        public void ExitAndDestroy() {
            if(IsExiting)return;
            if(!Application.isPlaying || !isActiveAndEnabled || !built || !visual) {Destroy(gameObject);return;}
            Vector3 fromScale=visual.localScale;
            // Reset clears calibration for reuse. An exiting representation must
            // retain its displayed size/bottom until it has finished shrinking.
            Vector3 fitPosition=representationFit.localPosition,fitScale=representationFit.localScale;
            ResetEffects();IsExiting=true;tracked=false;SetHighlighted(false);
            representationFit.localPosition=fitPosition;representationFit.localScale=fitScale;
            if(label)label.gameObject.SetActive(false);
            foreach(var collider in GetComponentsInChildren<Collider>())collider.enabled=false;
            StartCoroutine(ExitPresentation(fromScale));
        }
        IEnumerator ExitPresentation(Vector3 fromScale) {
            float elapsed=0;
            while(elapsed<.22f) {
                elapsed+=Time.unscaledDeltaTime;
                visual.localScale=fromScale*(1-Mathf.SmoothStep(0,1,elapsed/.22f));
                yield return null;
            }
            Destroy(gameObject);
        }
        void OnDisable() { ResetEffects(); }

        void ApplyVisibility()
        {
            if(petOutline)petOutline.SetVisible(state.petComic&&tracked);
            if(statueCartoon)statueCartoon.SetActive(state.style==1&&tracked);
            if(scenario==ParkScenario.Bugs)foreach(var r in body)if(r)r.enabled=!state.rewarded || bugDefeatProgress<1;
            eyes.gameObject.SetActive(scenario!=ParkScenario.Room && state.awake && !(scenario==ParkScenario.Bugs && state.rewarded) && !(scenario==ParkScenario.Tree&&magicTree));
            if(plantSpeech)plantSpeech.gameObject.SetActive(state.awake);
            bubble.gameObject.SetActive(scenario==ParkScenario.Pet && (state.bubble || dreamVisibility>0));
            for(int i=0;i<dreamContents.Count;i++)dreamContents[i].gameObject.SetActive(i==state.style);
            if(scar)scar.gameObject.SetActive(state.scar && !state.sealedTree);
            reward.gameObject.SetActive(state.rewarded && scenario==ParkScenario.Tree);
            bool gardenAllowed=scenario==ParkScenario.Statue&&tracked&&confirmedPlane&&environmentAnchor;
            if(statueGarden)statueGarden.SetRequested(state.rewarded&&gardenAllowed);
            environment.gameObject.SetActive(gardenAllowed&&(state.rewarded||(statueGarden&&statueGarden.Progress>0)));
            if(roomMagic)roomMagic.SetStyle(tracked?state.style:0);
            if(jellyfish)jellyfish.gameObject.SetActive((scenario==ParkScenario.Room?state.bubble:state.awake) || (naturalJellyfish && naturalJellyfish.Visibility>0));
            if(portal)portal.gameObject.SetActive(state.bubble);
        }
        void StepDreamTransition(float dt) {
            if(!bubble || scenario!=ParkScenario.Pet || !float.IsFinite(dt) || dt<0)return;
            dreamVisibility=Mathf.MoveTowards(dreamVisibility,state.bubble?1:0,dt/.3f);
            bubble.localScale=dreamRestScale*Mathf.SmoothStep(0,1,dreamVisibility);
            bubble.gameObject.SetActive(state.bubble || dreamVisibility>0);
        }
        Quaternion[] willowFrom;
        float willowBlendStart = float.NegativeInfinity;
        const float WillowLashDuration = 2.4f;

        // Let the five sectors follow one another. Each turn has zero velocity
        // at its endpoints, including the last return to the bind pose.
        static float WillowLashDegrees(float elapsed, int sector)
        {
            float t = elapsed - sector * .045f;
            if (t <= 0f || t >= 2.2f) return 0f;
            if (t < .34f) return Mathf.SmoothStep(0f, -12f, t / .34f);
            if (t < .56f) return Mathf.SmoothStep(-12f, 28f, (t - .34f) / .22f);
            if (t < 1f) return Mathf.SmoothStep(28f, -9f, (t - .56f) / .44f);
            if (t < 1.44f) return Mathf.SmoothStep(-9f, 4f, (t - 1f) / .44f);
            if (t < 1.84f) return Mathf.SmoothStep(4f, -1.5f, (t - 1.44f) / .4f);
            return Mathf.SmoothStep(-1.5f, 0f, (t - 1.84f) / .36f);
        }
        void StepTreeWind(float dt,float now) {
            if(state.wind&&now>=treeGustUntil)state.wind=false;
            bool valid=float.IsFinite(dt) && dt>=0 && float.IsFinite(now) && float.IsFinite(windStrength) && FinitePoint(windDirection);
            if(valid)windBlend=Mathf.MoveTowards(windBlend,state.wind && !state.sealedTree?1:0,dt/.25f);
            else windBlend=0;
            float blendAge = now - willowBlendStart;
            bool blending = valid && magicTree && blendAge >= 0f && blendAge < .18f;
            float weight = blending ? Mathf.SmoothStep(0f, 1f, blendAge / .18f) : 1f;
            float sway=valid?Mathf.Clamp01(windStrength)*10*windBlend:0;
            for(int i=0;i<branches.Count;i++) {
                float wave=valid?Mathf.Sin(now+i)*sway:0;
                if (magicTree && float.IsFinite(treeGustUntil))
                    wave = valid && state.wind && !state.sealedTree
                        ? WillowLashDegrees(now - (treeGustUntil - WillowLashDuration), i) : 0f;
                var branch=branches[i];
                var direction=valid?Vector3.ProjectOnPlane(windDirection,Vector3.up):Vector3.zero;
                var axis=Vector3.Cross(Vector3.up,direction);
                var localAxis=axis.sqrMagnitude>.00001f?branch.parent.InverseTransformDirection(axis.normalized):Vector3.right;
                var target = Quaternion.AngleAxis(wave+bend,localAxis)*treeBranchRest[i];
                branch.localRotation = blending ? Quaternion.Slerp(willowFrom[i], target, weight) : target;
            }
        }
        void ApplyBugDefeatPose() {
            if(scenario!=ParkScenario.Bugs)return;
            float t=Mathf.Clamp01(bugDefeatProgress);
            // Impact squash, then dissolve by shrinking virtual geometry; pooled rewards stay full size.
            float squash=Mathf.Sin(Mathf.Clamp01(t/.35f)*Mathf.PI);
            float shrink=1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.25f,1,t));
            if(naturalBugRig)
            {
                // Scale the mesh and its skeleton together; renderer-only scaling is cancelled by skin bind matrices.
                naturalBugRig.transform.localScale=Vector3.Scale(naturalBugRestScale,new Vector3(1+squash*.2f,1-squash*.35f,1+squash*.2f))*shrink;return;
            }
            for(int i=0;i<body.Count && i<bugRestScales.Count;i++)if(body[i])
                body[i].transform.localScale=Vector3.Scale(bugRestScales[i],new Vector3(1+squash*.2f,1-squash*.35f,1+squash*.2f))*shrink;
        }
        // Presentation only: keep the pot, fitted representation and tracking anchor fixed.
        void StepPlantAnimation(float dt,float now) {
            if(!branchRoot || !float.IsFinite(dt) || dt<0 || !float.IsFinite(now))return;
            ApplyGrowthPose();
            float growing=Mathf.Clamp01(Mathf.Abs(targetGrowth-growthTime)/.12f);
            float sway=Mathf.Sin(now*1.6f)*(.65f+growing*1.8f);
            branchRoot.localRotation=Quaternion.Euler(0,0,sway);
            StepNaturalPlant(now);
            if(!plantFlower){StepPlantDialogue(now);return;}
            bloomVisibility=Mathf.MoveTowards(bloomVisibility,state.bloom?1:0,dt/.65f);
            float open=Mathf.SmoothStep(0,1,bloomVisibility);
            plantFlower.localScale=Vector3.one*open;
            plantFlower.gameObject.SetActive(state.bloom || bloomVisibility>0);
            for(int i=0;i<plantPetals.Count;i++) {
                float petalOpen=Mathf.SmoothStep(0,1,Mathf.InverseLerp(i*.045f,.8f+i*.045f,bloomVisibility));
                plantPetals[i].localScale=Vector3.one*.026f*Mathf.Lerp(.25f,1,petalOpen);
            }
            StepPlantDialogue(now);
        }
        void Update()
        {
            if(!built || !tracked || IsExiting || stoppingEffects!=null)return;
            float dt=Time.unscaledDeltaTime;
            if(scenario==ParkScenario.Tree && selectionHighlight && selectionHighlight.gameObject.activeSelf)
                selectionHighlight.Rotate(0,18f*dt,0);
            if(statueGarden)statueGarden.Step(dt,Time.unscaledTime);
            StepStatueNarrative();
            if(scenario==ParkScenario.Bugs) {bugDefeatProgress=Mathf.MoveTowards(bugDefeatProgress,state.rewarded?1:0,dt/.3f);ApplyBugDefeatPose();}
            growthTime=Mathf.MoveTowards(growthTime,targetGrowth,dt*.35f); seasonTime=Mathf.MoveTowards(seasonTime,targetSeason,dt*.2f);
            styleMix=Mathf.MoveTowards(styleMix,state.style/2f,dt);
            currentColor=Color.Lerp(currentColor,targetColor,1-Mathf.Exp(-dt*4));
            ApplyComponentColors(styleMix*2);
            StepNaturalBug(Time.unscaledTime,state.awake && !state.rewarded);
            if(naturalBronze)naturalBronze.Step(dt,Time.unscaledTime,state.awake);
            float breathing=state.awake && !state.sealedTree && scenario!=ParkScenario.Room && scenario!=ParkScenario.Statue && scenario!=ParkScenario.Plant && scenario!=ParkScenario.Tree?Mathf.Sin(Time.unscaledTime*2)*.018f:0;
            visual.localPosition=dance; visual.localRotation=Quaternion.Euler(0,spin,breathing*100);
            visual.localScale=Vector3.one*(1+breathing)+(scenario==ParkScenario.Room||scenario==ParkScenario.Statue||scenario==ParkScenario.Plant||scenario==ParkScenario.Tree?Vector3.zero:Vector3.up*stretch*.15f);
            if(scenario==ParkScenario.Pet)visual.localScale*=Mathf.Lerp(.6f,1.15f,growthTime);
            entryProgress=Mathf.MoveTowards(entryProgress,1,dt/.28f);
            visual.localScale*=Mathf.SmoothStep(0,1,entryProgress);
            if(entryProgress>=1)hasPresented=true;
            if(scenario==ParkScenario.Plant)StepPlantAnimation(dt,Time.unscaledTime);
            if(scenario==ParkScenario.Tree) {
                ApplyNaturalTreeGrowth();ApplyNaturalTreeSeason();
                StepSeasonTreeFace(Time.unscaledTime);
                StepWillowEffects(dt,Time.unscaledTime);
                StepTreeWind(dt,Time.unscaledTime);
            }
            if(scenario==ParkScenario.Statue)for(int i=0;i<branches.Count;i++)branches[i].localRotation=Quaternion.Euler(0,0,(i==0?-1:1)*stretch*45);
            if(ears)ears.localRotation=Quaternion.Euler(0,0,state.awake?Mathf.Sin(Time.unscaledTime*3)*5:0);
            StepRoomJellyfish(dt,Time.unscaledTime);if(roomMagic)roomMagic.Step(dt,state.awake&&tracked);
            if(portal)portal.localScale=new Vector3(Mathf.Lerp(portal.localScale.x,state.bubble?.6f:.01f,dt*4),.45f,.02f);
            if(bubble && scenario==ParkScenario.Pet) {
                StepDreamTransition(dt);
                if(reliableHeadPose && headAnchor)bubble.position=headAnchor.position+Vector3.up*PetDreamHeadLift;
                else if(virtualTarget && naturalPetRig) {
                    // The visual starts at zero scale. Measure after entry and growth, independent of the bubble fade.
                    float lift=PetDreamHeadLift;
                    if(petPreviewExtent>0) {
                        float diameter=visual.TransformVector(Vector3.up*dreamRestScale.y).magnitude;
                        lift=Mathf.Max(lift,Mathf.Max(petPreviewExtent*.37f,diameter*.85f+petPreviewExtent*.04f));
                    }
                    bubble.position=naturalPetRig.Head.position+Vector3.up*lift;
                }
                else bubble.localPosition=Vector3.up*headOffset;
                // Face only the flat dream content toward the viewer; never rotate the tracking anchor.
                var viewer=Camera.main;
                if(viewer) {
                    Vector3 facing=bubble.position-viewer.transform.position;
                    if(FinitePoint(facing) && facing.sqrMagnitude>.0001f)
                        bubble.rotation=Quaternion.LookRotation(facing,viewer.transform.up);
                }
            }
            if(environmentAnchor && confirmedPlane) {
                var center=environmentAnchor.position;
                float radius=Mathf.Clamp(environmentRadius,.1f,2);
                if(statueGarden && UsesPreviewCastPoint) {
                    // Only the unfitted preview uses a near-hand casting point.
                    // The hand sets ground height while the flowers surround the statue.
                    var foot=transform.position;
                    var axis=Vector3.ProjectOnPlane(foot-InteractionCenter,Vector3.up);
                    if(axis.sqrMagnitude>.001f) {
                        var forward=axis.normalized;
                        foot-=.25f*(forward+Vector3.Cross(Vector3.up,forward));
                    }
                    center=new Vector3(foot.x,center.y,foot.z);
                    radius=Mathf.Min(radius,.40f);
                }
                environment.SetPositionAndRotation(center,environmentAnchor.rotation);
                environment.localScale=Vector3.one*radius;
            }
            float age=Time.unscaledTime-particleStart;
            bool seasonGust=scenario==ParkScenario.Tree && !magicTree && particleKind==ParkAction.Wind;
            bool risingStars=naturalStatueStretch && particleKind==ParkAction.Awaken && particleCount>0;
            bool bronzeArc=bronzeStretch && particleKind==ParkAction.Awaken && particleCount>0;
            // Synchronize with the arm lift even when the imported clip duration changes.
            if(risingStars)age=1.6f*naturalStatueStretch.Progress/.52f;
            if(bronzeArc)age=1.6f*bronzeStretch.Progress/.94f;
            var starCamera=(risingStars || bronzeArc) && age<1.6f ? Camera.main : null;
            bool bugDance=scenario==ParkScenario.Bugs && particleKind==ParkAction.Awaken && particleCount>0;
            float danceDuration=Mathf.Max(.3f,transitionSeconds);
            float danceEnd=danceDuration*5f/6f+.68f;
            var rainEye=scenario==ParkScenario.Room && state.rewarded && particleCount>0 ? RainEye() : null;
            var rewardCamera=scenario==ParkScenario.Pet && particleKind==ParkAction.Reward && age<1.6f ? Camera.main : null;
            var beatCamera=bugDance && age<danceEnd ? Camera.main : null;
            for(int i=0;i<pool.Count;i++) {
                // Reuse the existing bounded pool for sustained candy rain. No per-frame spawning.
                bool candyRain=scenario==ParkScenario.Room && state.rewarded && particleKind==ParkAction.Reward && confirmedPlane && environmentAnchor;
                float particleAge=age;
                bool on=i<particleCount && (candyRain || age<(bugDance?danceEnd:seasonGust?2.4f:1.6f)); var p=pool[i]; p.gameObject.SetActive(on); if(!on)continue;
                if(bronzeArc){
                    PoseBronzeArc(p,i,bronzeStretch.Progress,starCamera);
                    continue;
                }
                if(risingStars){
                    PoseStatueStar(p,i,age,starCamera);
                    continue;
                }
                if(scenario==ParkScenario.Pet && (particleKind==ParkAction.Awaken || dreamPop)){
                    PoseDreamStar(p,i,age);
                    continue;
                }
                if(scenario==ParkScenario.Pet && particleKind==ParkAction.Reward){
                    PosePetHeart(p,i,age,rewardCamera);
                    continue;
                }
                if(bugDance) {
                    PoseDanceBeat(p,i,age,danceDuration,beatCamera);
                    continue;
                }
                if(scenario==ParkScenario.Bugs && (particleKind==ParkAction.Wind || particleKind==ParkAction.Reward)){
                    PoseBugFeedback(p,i,age,particleKind==ParkAction.Reward);
                    continue;
                }
                if(seasonGust) {
                    PoseSeasonLeaf(p,i,age);
                    continue;
                }
                if(candyRain) {
                    PoseCandy(p,i,age);
                    ProtectLakeView(p,rainEye);
                    continue;
                }
                float angle=i*2.39996f; Vector3 direction=new Vector3(Mathf.Cos(angle),.5f,Mathf.Sin(angle));
                p.localPosition=particleKind==ParkAction.Wind?Vector3.up*.4f+windDirection*age*.25f+direction*.05f:new Vector3(0,.2f,0)+direction*age*.15f+Vector3.down*age*age*.07f;
                p.localRotation=Quaternion.Euler(particleAge*80,i*30,particleAge*100); p.localScale=Vector3.one*.045f*Mathf.Clamp01((1.6f-particleAge)/.3f);
                if(scenario==ParkScenario.Room && particleKind==ParkAction.Wind){p.localPosition=Vector3.up*(.6f+age*.025f)+direction*age*.035f;p.localScale=Vector3.one*.009f*Mathf.Clamp01((1.6f-particleAge)/.3f);}
                if(scenario==ParkScenario.Tree && particleKind!=ParkAction.Wind){p.position=TreeScarWorldPosition+visual.TransformVector(direction*age*.025f+Vector3.up*age*.02f);p.localScale=Vector3.one*.009f*Mathf.Clamp01((1.6f-particleAge)/.3f);}
            }
            ApplyVisibility();
            if(label) { label.text=scenario+" / "+(virtualTarget?"VIRTUAL TEST":"STEREO TRANSLATION")+"\n"+(StatueNarrativeVisible?"Story scroll open; swipe to replay":Feedback)+"\n"+(scenario==ParkScenario.Plant?"Moisture: DEMO 55% | no sensor":scenario==ParkScenario.Pet?"Affection (virtual): "+state.affection+" | head "+(reliableHeadPose?"tracked":"approximate"):"Local effects")+"\nOrientation: "+(orientationConfirmed?"manually confirmed":"UNCONFIRMED")+" | "+(sizeConfirmed?"MANUAL nominal height/bottom":"virtual size; bottom uncalibrated"); if(Camera.main)label.transform.rotation=Quaternion.LookRotation(label.transform.position-Camera.main.transform.position); }
        }

        // Eight staggered hearts, each followed by two smaller echoes. Reuse the
        // dream's viewing plane; neither tracking nor the fitted pet turns with it.
        void PoseBronzeArc(Transform p,int i,float progress,Camera viewer)
        {
            // Sweep from the haunches over the shoulders as the front legs bend.
            int rank=i/2;
            float side=i%2==0 ? -1 : 1;
            float t=Mathf.Clamp01((progress-.045f-.065f*rank-.025f*(i%2))/.74f);
            float arch=Mathf.Sin(t*Mathf.PI);
            var size=neutralBounds.size;
            var offset=new Vector3(side*size.x*(.32f+.22f*arch),
                size.y*(.21f+.52f*t+.23f*arch),size.z*(.29f-.56f*t));
            p.position=representationFit.TransformPoint(neutralBounds.center+offset);
            var facing=viewer ? viewer.transform.rotation : representationFit.rotation;
            p.rotation=facing*Quaternion.AngleAxis(side*(t*175+rank*24),Vector3.forward);
            float pulse=Mathf.SmoothStep(0,1,t/.16f)*Mathf.SmoothStep(0,1,(1-t)/.32f);
            p.localScale=Vector3.one*(size.y*(.094f-.023f*rank)*pulse);
        }

        void PoseStatueStar(Transform p,int i,float age,Camera viewer)
        {
            // Keep the rising trails outside the torso, independent of the animated skin.
            int rank=i/2;
            float side=i%2==0 ? -1 : 1;
            float t=Mathf.Clamp01((age-.12f*rank-.04f*(i%2))/1.3f);
            float height=neutralBounds.size.y;
            var origin=representationFit.TransformPoint(neutralBounds.center);
            var facing=viewer ? viewer.transform.rotation : representationFit.rotation;
            var axis=Vector3.ProjectOnPlane(facing*Vector3.right,representationFit.up);
            if(axis.sqrMagnitude<.001f)axis=representationFit.right;
            float reach=.27f+.14f*Mathf.Sin(t*Mathf.PI)+.012f*rank;
            p.position=origin+(axis.normalized*(side*reach)+representationFit.up*(.75f*t-.37f))*
                (height*representationFit.lossyScale.y);
            p.rotation=facing*Quaternion.AngleAxis(side*(t*125+rank*29),Vector3.forward);
            float pulse=Mathf.SmoothStep(0,1,t/.15f)*Mathf.SmoothStep(0,1,(1-t)/.23f);
            p.localScale=Vector3.one*(height*(.061f-.015f*rank)*pulse);
        }

        void PoseDreamStar(Transform p,int i,float age)
        {
            // Pair a bright star with a delayed spark. Only the opening follows the head.
            int ray=i/2, echo=i%2;
            float t=Mathf.Clamp01((age-.09f*echo-.025f*(ray%3))/1.45f);
            float angle=ray*4f*Mathf.PI/particleCount+(dreamPop?.24f:1.35f)*t;
            // Ease the spark into its own arc as it brightens, especially on the slower burst.
            if(echo!=0)angle-=(dreamPop?.26f:.155f)*Mathf.SmoothStep(0,1,t/.16f);
            float radius=dreamPop ? .055f+(.063f+.009f*(ray%5))*t*(2-t) :
                .128f+.009f*Mathf.Sin(5*t+ray);
            Vector3 offset=new Vector3(radius*Mathf.Cos(angle),radius*Mathf.Sin(angle),0);
            if(dreamPop)offset.y+=.045f*t-.06f*t*t;
            p.position=(dreamPop?dreamPopOrigin:bubble.position)+bubble.rotation*(offset*visual.lossyScale.x);
            p.rotation=bubble.rotation*Quaternion.AngleAxis(110*t+ray*37,Vector3.forward);
            float pulse=Mathf.SmoothStep(0,1,t/.15f)*Mathf.SmoothStep(0,1,(1-t)/.35f);
            p.localScale=Vector3.one*((echo==0?.027f:.014f)*pulse);
        }
        void PosePetHeart(Transform p,int i,float age,Camera viewer)
        {
            int lane=i/3, echo=i%3, rank=lane/2;
            float side=(lane&1)==0 ? -1f : 1f;
            float delay=.041f*((lane*5)%8)+.078f*echo;
            float t=Mathf.Clamp01((age-delay)/(1.6f-delay));
            float spread=1f-(1f-t)*(1f-t)*(1f-t);
            // Clear the ears early and leave room for each heart silhouette.
            float fan=rewardSpreadScale;
            // Stagger the rise but open neighboring lanes together to avoid crossing.
            float fanAge=Mathf.Clamp01((age-.078f*echo)/1.6f);
            float launch=1f-Mathf.Pow(1f-fanAge,8f);
            float x=side*(.022f+(.052f+.128f*rank)*launch+.004f*Mathf.Sin(t*7+lane))*fan;
            float y=.326f+(.064f*launch+(.391f-.066f*rank)*t+.015f*Mathf.Sin(lane*2f)*spread-.044f*echo)
                *Mathf.Lerp(1f,fan,.72f);
            float z=.014f*Mathf.Sin(lane*2.4f)*spread;
            p.localPosition=rewardPlane*new Vector3(x,y,z)+rewardDrift*launch;
            var facing=bubble.rotation;
            if(viewer){
                Vector3 ray=p.position-viewer.transform.position;
                if(Vector3.Cross(ray,viewer.transform.up).sqrMagnitude>.000001f)
                    facing=Quaternion.LookRotation(ray,viewer.transform.up);
            }
            p.rotation=facing*Quaternion.AngleAxis(side*(12f+9f*Mathf.Sin(t*5+lane)),Vector3.forward);
            float size=fan*(echo==0 ? .075f-.003f*rank : echo==1 ? .024f : .014f);
            float pulse=Mathf.SmoothStep(0,1,t/.17f)*Mathf.SmoothStep(0,1,(1-t)/.24f);
            p.localScale=Vector3.one*(size*pulse);
        }

        void PoseDanceBeat(Transform p,int i,float age,float duration,Camera viewer)
        {
            // Six alternating beats with a short trail. Keep each note over its launch
            // side when the insect snaps back across the anchor on the following beat.
            int beat=i%6;
            int trail=i/6;
            float t=(age-beat*duration/6f-trail*.045f)/.59f;
            if(t<=0 || t>=1) { p.localScale=Vector3.zero; return; }
            float side=beat%2==0?1:-1;
            float arc=Mathf.Sin(t*Mathf.PI);
            // Older notes on each side start higher, so the next pair can rise
            // underneath them even when viewed obliquely. Trails inherit the lane.
            int pair=beat/2;
            // Launch beyond the extended feet even on the low final pair.
            float offset=.287f+.097f*t+.009f*arc;
            float height=.158f-.054f*pair+.166f*t+.008f*arc;
            p.localPosition=new Vector3(side*offset,height,.012f*arc)-dance;
            float tilt=side*(10-23*t);
            p.rotation=(viewer?viewer.transform.rotation:transform.rotation)*Quaternion.Euler(0,0,tilt);
            float envelope=Mathf.SmoothStep(0,1,t/.13f)*(1-Mathf.SmoothStep(0,1,(t-.62f)/.38f));
            p.localScale=Vector3.one*(envelope*(trail==0?.076f:trail==1?.024f:.014f));
        }

        void PoseBugFeedback(Transform p,int i,float age,bool reward)
        {
            float fade=1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(1.24f,1.6f,age));
            if(!reward){
                // Eight comets in the spinning insect's local frame.
                int tail=i/8;
                float t=Mathf.Max(0,age-.026f*tail);
                float rise=Mathf.SmoothStep(0,1,t/.23f);
                float angle=(i%8)*Mathf.PI*.25f+t*2.7f-tail*.13f;
                float radius=.056f+.083f*rise;
                p.localPosition=new Vector3(radius*Mathf.Cos(angle),.13f+.115f*rise+.023f*Mathf.Sin(2*angle+t*3),radius*Mathf.Sin(angle));
                // Let the orbit inherit the spin without turning the flat stars edge-on.
                p.localRotation=Quaternion.Inverse(visual.localRotation)*Quaternion.Euler(25,0,95*t+i*31);
                p.localScale=Vector3.one*((tail==0?.052f:tail==1?.019f:.011f)*rise*fade);
                return;
            }

            // Match the first eight fragment slots assigned in Emit.
            bool shard=i<8;
            int index=shard?i:i-8;
            float variation=(index*7%11)*.1f;
            float time=Mathf.Max(0,age-(shard?0:.09f*variation));
            float azimuth=index*(shard?.7853982f:.3926991f)+(shard?.18f:0);
            float reach=(shard?.18f+.085f*variation:.16f+.055f*(index%2))*(1-Mathf.Exp(-3*time));
            float height;
            if(shard){
                height=Mathf.Max(.022f,.065f+time*(.18f+.12f*variation-.48f*time));
                float tumble=Mathf.Min(time,.78f);
                p.localRotation=Quaternion.Euler(260*tumble,index*67,345*tumble);
            }else{
                float speed=.57f+.13f*variation+.12f*(index%2);
                height=.07f+time*(speed-.47f*time);
                p.localRotation=Quaternion.Euler(28+15*Mathf.Sin(5*time+index),time*280+index*47,12);
            }
            p.localPosition=new Vector3(reach*Mathf.Cos(azimuth),Mathf.Max(.022f,height),reach*Mathf.Sin(azimuth));
            p.localScale=Vector3.one*((shard?.024f:.048f)*Mathf.SmoothStep(0,1,time/.12f)*fade);
        }

        bool IsSpringPetal(int index) => springGust && index%3!=0;

        void PoseSeasonLeaf(Transform p,int i,float age)
        {
            // The wind comes from a world-space hand. Keep gravity vertical after manual fitting.
            Vector3 wind=Vector3.ProjectOnPlane(windDirection,Vector3.up);
            wind=FinitePoint(wind)&&wind.sqrMagnitude>.0001f?wind.normalized:Vector3.right;
            Vector3 across=Vector3.Cross(Vector3.up,wind);
            float seed=i*2.399963f;
            float delay=.38f*(i*5%23)/22f;
            float landing=1.84f+.56f*(i*17%24)/23f;
            float t=Mathf.Clamp01((age-delay)/(landing-delay));
            float height=neutralBounds.size.y;
            float radius=.17f+.09f*(i*13%19)/18f;
            float flutter=seed+t*(10+2*Mathf.Sin(seed));
            float strength=float.IsFinite(windStrength)?Mathf.Clamp01(windStrength):0;
            float downwind=radius*Mathf.Cos(seed)+(.18f+.12f*strength)*t*(2-t);
            float lateral=radius*Mathf.Sin(seed)+.077f*t*Mathf.Sin(flutter);
            if(autumnGust){
                // A shared rotating updraft gathers the inner leaves before the gust fans out.
                float gather=Mathf.SmoothStep(0,1,(age-.18f)/.66f);
                float release=Mathf.SmoothStep(0,1,(age-.91f)/.88f);
                float spin=Mathf.SmoothStep(0,1,(age-.12f)/1.8f);
                bool outer=i%4==0;
                float orbit=outer?(i/4)*Mathf.PI/3:seed;
                orbit+=spin*(outer?4.3f:6.6f+.52f*Mathf.Sin(seed));
                float reach=outer?.25f+.04f*release:radius*(1-.62f*gather+.97f*release);
                float drift=Mathf.SmoothStep(0,1,age/.91f)*(.28f+.08f*strength);
                downwind=drift+reach*Mathf.Cos(orbit)+release*t*(.034f+.03f*Mathf.Cos(seed));
                lateral=reach*Mathf.Sin(orbit)+.046f*t*Mathf.Sin(flutter);
            }
            float drop=(.6f+.27f*(i*11%23)/22f)*(1-t*(.32f+.68f*t));
            if(summerGust){
                // Separate the windward edge from a dense summer crown. The
                // initial impulse decays into a broad, fluttering descent.
                float push=1-(1-t)*(1-t)*(1-t);
                float arc=Mathf.Sin(Mathf.PI*t);
                downwind+=push*(.28f+.09f*strength+.08f*Mathf.Cos(seed));
                lateral+=push*.17f*Mathf.Sin(seed)+arc*.05f*Mathf.Sin(flutter);
                drop+=arc*(.115f+.065f*Mathf.Cos(seed+4*t));
            }
            // Petals catch a short updraft, then drift ahead of the heavier leaves.
            if(IsSpringPetal(i)){
                float lift=Mathf.Sin(Mathf.PI*t);
                downwind+=(.12f+.06f*strength)*t;
                lateral+=.078f*lift*Mathf.Sin(seed+7*t);
                drop+=lift*(.095f+.038f*Mathf.Cos(seed+8*t));
            }
            Vector3 offset=wind*downwind+across*lateral+Vector3.up*(drop+.018f*Mathf.Sin(flutter)*t);
            p.position=ConfirmedBottomWorld+offset*(height*representationFit.lossyScale.y);
            p.rotation=Quaternion.LookRotation(wind)*Quaternion.Euler(45*Mathf.Sin(flutter),i*47+t*220,seed*57+t*310);
            float envelope=Mathf.SmoothStep(0,1,t/.075f)*Mathf.SmoothStep(0,1,(1-t)/.14f);
            // Give small fitted trees a legible silhouette without oversizing full-size foliage.
            float fittedHeight=height*Mathf.Abs(representationFit.lossyScale.y);
            float boost=1f+.6f*(1f-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.4f,1.5f,fittedHeight)));
            if(summerGust)boost*=1.18f;
            p.localScale=Vector3.one*(height*(.039f+.011f*Mathf.Cos(seed))*boost*envelope);
        }

        Transform RainEye()
        {
            if(!roomMagic || !roomMagic.Window || roomMagic.WindowProgress<=0)return null;
            var cam=Camera.main;
            return cam ? cam.transform : null;
        }

        // Keep paths world-anchored. Ease size only where the view ray crosses
        // the summit or its reflection, including after a wall refit.
        void ProtectLakeView(Transform piece,Transform eye)
        {
            if(!eye)return;
            var lake=roomMagic.Window;
            var origin=lake.InverseTransformPoint(eye.position);
            var ray=lake.InverseTransformPoint(piece.position)-origin;
            if(Mathf.Abs(ray.z)<.0001f)return;
            float t=(RoomWindowLandscape.LakePoint(.36f,.52f).z-origin.z)/ray.z;
            if(t<=0)return;
            var hit=origin+t*ray;
            float u=hit.x/RoomWindowLandscape.LakeWidth+.5f,v=hit.y/.516f;
            float peak=Mathf.Max(Mathf.Abs(u-.31f)-.20f,Mathf.Abs(v-.74f)-.12f);
            float reflection=Mathf.Max(Mathf.Abs(u-.40f)-.19f,Mathf.Abs(v-.34f)-.11f);
            float clearance=Mathf.SmoothStep(0,1,Mathf.Min(peak,reflection)/.105f);
            float reveal=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.24f,.74f,roomMagic.WindowProgress));
            piece.localScale*=Mathf.Lerp(1,clearance,reveal);
        }

        void PoseCandy(Transform p,int i,float age)
        {
            // Keep a clear central lane above the jellyfish, independent of head movement.
            float side=i%2==0?-1:1;
            // Three staggered pieces share a period in each of four lanes
            // per side. Faster pieces cannot catch slower ones in their lane.
            int order=(i*7)%24;
            int lane=(order/2)%4;
            float period=1.22f+.031f*lane+.012f*(i%2);
            float turns=Mathf.Max(0,age-.048f*order)/period;
            float cycle=Mathf.Floor(turns);
            float t=turns-cycle;
            float phase=i*2.39996f+cycle*1.618f;
            float drift=Mathf.Sin(phase+5*t);
            // Open out from the ceiling in a shallow arc. Neighbours share the
            // main sweep so their wrappers stay distinct as they tumble.
            float sweep=Mathf.Sin(Mathf.PI*t);
            float x=side*(.184f+.063f*lane+.006f*drift+.032f*sweep);
            float z=.014f*Mathf.Cos(phase)+.009f*Mathf.Sin(phase-4*t);
            var right=Vector3.ProjectOnPlane(transform.right,Vector3.up).normalized;
            if(right.sqrMagnitude<.5f)right=Vector3.right;
            var forward=Vector3.Cross(right,Vector3.up);
            // Only narrow the near virtual rain. Keep the confirmed ceiling,
            // vertical fall and world-space tracking fixed as the user turns.
            float spread=1f;
            if(UsesPreviewCastPoint) {
                float distance=Vector3.ProjectOnPlane(environmentAnchor.position-InteractionCenter,Vector3.up).magnitude;
                spread=Mathf.Lerp(.50f,1f,Mathf.SmoothStep(0,1,distance/.32f));
            }
            p.position=environmentAnchor.position+(right*x+forward*z)*spread-Vector3.up*(.028f+t*(.045f+.232f*t));
            float roll=side*(t*(185+13*(i%9))+18*drift);
            p.rotation=Quaternion.LookRotation(forward)*Quaternion.Euler(i*31+roll,22*drift,47*Mathf.Sin(phase+t*4));
            float envelope=Mathf.SmoothStep(0,1,t/.095f)*Mathf.SmoothStep(0,1,(1-t)/.16f);
            // Keep the wrapper size in world units when a user refits the room.
            float scale=Mathf.Max(.01f,Mathf.Abs(p.parent.lossyScale.x));
            // Thicken the pleats across the spin axis while keeping the lane-length limit.
            p.localScale=new Vector3(1f,1.32f,1.32f)*((.047f+.002f*Mathf.Cos(phase))*spread*envelope/scale);
        }
    }
}
