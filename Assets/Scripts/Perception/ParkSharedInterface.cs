using System;
using System.Collections.Generic;
using Perception;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

using UnityEngine.XR.Hands;


namespace MagicMR {
    /// <summary>Shared recognition UI; detection never implies a spatial anchor.</summary>
    [DefaultExecutionOrder(-100)]
    public sealed class ParkSharedInterface:MonoBehaviour {
        public ParkController controller;
        public ParkStereoReceiver receiver;
        public Perception.TcpClient transport;
        public TextAsset replay;
        public bool replayMode;
        public float staleAfter=1.5f;
        public DetectionFrameMessage CurrentFrame {get;private set;}
        public string Feedback {get;private set;}="Waiting for recognition";
        static bool enterDiscovery;
        static bool startReplay;
        static bool recordedReplay;
        static bool automaticSwitching=true;
        static bool requestDemonLighter;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetLighterVariantRequest() { requestDemonLighter=false; }
        readonly DiscoverySelection replaySelection=new DiscoverySelection();
        readonly List<GameObject> boxes=new List<GameObject>();
        readonly List<Button> buttons=new List<Button>();
        readonly List<Button> plantSimulationButtons=new List<Button>();
        readonly List<Button> petSimulationButtons=new List<Button>();
        readonly List<Button> bugSimulationButtons=new List<Button>();
        readonly List<Button> treeSimulationButtons=new List<Button>();
        readonly List<Button> statueSimulationButtons=new List<Button>();
        readonly List<Button> roomExperienceButtons=new List<Button>();
        Button roomWallButton;
        readonly List<Button> plantExperienceButtons=new List<Button>();
        public static bool DesktopPointerCaptured {get=>ParkDesktopInput.PointerCapturedByUi;private set=>ParkDesktopInput.PointerCapturedByUi=value;}
        Text status;
        RectTransform detectionPanel;
        RectTransform menuRect;
        PicoYoloFrameSender previewSender;
        RawImage matchedPreview;
        Texture2D matchedTexture;
        readonly Dictionary<long,byte[]> sentImages=new Dictionary<long,byte[]>();
        readonly Queue<long> sentImageOrder=new Queue<long>();
        GameObject statusRoot,menuRoot;
        bool statusOnRight;
        GameObject candidatesRoot;
        Button moreTargets;
        readonly Button[] candidateButtons=new Button[DiscoveryButtonSlots.Count];
        readonly string[] candidateIds=new string[DiscoveryButtonSlots.Count];
        readonly DiscoveryButtonSlots candidateSlots=new DiscoveryButtonSlots();
        string[] replayLines;
        int replayIndex;
        float receivedAt=-100,nextReplay,nextTouch;
        bool roomAcknowledged;
        bool uiPinchArmed;
        bool rightUiCapture;
        bool leftUiCapture,leftUiPinchArmed;
        Button hoveredButton;
        Color hoverOriginal;
        string actionFeedback;
        float actionFeedbackUntil;
        bool interfaceStarted,interfaceInitialized;

        XRHandSubsystem hands;

        public DiscoverySelection Selection=>replayMode?replaySelection:receiver?receiver.discovery:replaySelection;
        void ClearRecognitionPresentation() {
            CurrentFrame=null;receivedAt=-100;nextReplay=0;
            sentImages.Clear();sentImageOrder.Clear();
            if(matchedPreview) {matchedPreview.enabled=false;matchedPreview.texture=null;}
            ReleaseGenerated(matchedTexture);matchedTexture=null;
            foreach(var box in boxes)if(box) {box.SetActive(false);ReleaseGenerated(box);}boxes.Clear();
            foreach(var button in candidateButtons)if(button) {buttons.Remove(button);button.gameObject.SetActive(false);ReleaseGenerated(button.gameObject);}Array.Clear(candidateButtons,0,candidateButtons.Length);
            Array.Clear(candidateIds,0,candidateIds.Length);
            candidateSlots.Reset();
            if(moreTargets)moreTargets.gameObject.SetActive(false);
            if(candidatesRoot)candidatesRoot.SetActive(false);
            if(detectionPanel)detectionPanel.gameObject.SetActive(false);
        }
        void OnEnable() {
            UnityEngine.Rendering.RenderPipelineManager.beginCameraRendering+=BeforeRoomRender;
            if(receiver) {receiver.RecognitionAccepted+=Receive;receiver.DiscoverySceneRequested+=DiscoveryRoute;}else if(transport)transport.LineReceived+=Receive;
            if(interfaceStarted)EnsureInterface();
        }
        void DiscoveryRoute(string profile,string id) { if(profile=="lighter")Route(profile,id); }
        void OnDisable() {
            UnityEngine.Rendering.RenderPipelineManager.beginCameraRendering-=BeforeRoomRender;
            DesktopPointerCaptured=false;
            if(previewSender)previewSender.EncodedFrameSent-=CacheSentImage;
            previewSender=null;
            sentImages.Clear();sentImageOrder.Clear();
            ReleaseGenerated(matchedTexture);matchedTexture=null;
            if(controller && controller.RightHandOverUi==RightHandOverUi)controller.RightHandOverUi=null;
            if(controller)controller.SetRightHandUiCapture(false);
            rightUiCapture=false;leftUiCapture=false;uiPinchArmed=false;leftUiPinchArmed=false;
            if(controller)controller.SetLeftHandUiCapture(false);
            if(receiver)receiver.RecognitionAccepted-=Receive;else if(transport)transport.LineReceived-=Receive;
            if(receiver)receiver.DiscoverySceneRequested-=DiscoveryRoute;
            RetirePanel(statusRoot);RetirePanel(menuRoot);RetirePanel(candidatesRoot);
            if(detectionPanel)RetirePanel(detectionPanel.gameObject);
            statusRoot=null;menuRoot=null;candidatesRoot=null;detectionPanel=null;menuRect=null;status=null;matchedPreview=null;roomWallButton=null;
            hoveredButton=null;Array.Clear(candidateIds,0,candidateIds.Length);candidateSlots.Reset();interfaceInitialized=false;
            moreTargets=null;
            Array.Clear(candidateButtons,0,candidateButtons.Length);plantSimulationButtons.Clear();petSimulationButtons.Clear();
            bugSimulationButtons.Clear();treeSimulationButtons.Clear();statueSimulationButtons.Clear();roomExperienceButtons.Clear();plantExperienceButtons.Clear();
            CurrentFrame=null;boxes.Clear();buttons.Clear();
        }
        static void ReleaseGenerated(UnityEngine.Object resource)
        {
            if(!resource)return;
            if(Application.isPlaying)Destroy(resource);else DestroyImmediate(resource);
        }
        static void RetirePanel(GameObject panel) {if(panel){panel.SetActive(false);ReleaseGenerated(panel);}}
        void Start() {interfaceStarted=true;EnsureInterface();}
        void EnsureInterface() {
            if(interfaceInitialized||!Camera.main)return;
            interfaceInitialized=true;
            if(controller)controller.RightHandOverUi=RightHandOverUi;
            statusRoot=ControlPanel("Shared status",.385f,420);
            // Main TargetLockDebugUI uses yellow 24px status; PicoCameraPreviewUI uses black .65 background.
            status=Label(statusRoot.transform,"Status",new Vector2(440,390),24);status.color=Color.yellow;
            status.resizeTextForBestFit=true;status.resizeTextMinSize=16;status.resizeTextMaxSize=24;
            menuRoot=ControlPanel("Shared scene menu",-.105f,420);menuRect=menuRoot.GetComponent<RectTransform>();
            // Keep the original 440-unit button span. Anchor once, never on selection or hand motion.
            if(controller && controller.scenario==ParkScenario.Tree) {
                menuRect.sizeDelta=new Vector2(446,menuRect.sizeDelta.y);
                var position=menuRect.localPosition;
                position.x=-.47f;
                menuRect.localPosition=position;
            }
            string[] commands={"Entry","Lighter","Demon","Tree","Bugs","Statue","Plant","Pet","Room","Auto","Reset","Virtual test","Replay","Confirm room","Fit","Plane","Stop"};
            for(int i=0;i<commands.Length;i++) {
                string command=commands[i];
                AddButton(menuRoot.transform,command,new Vector2((i%3-1)*150,170-i/3*65),()=>Command(command));
            }
            if(controller)foreach(string test in new[]{"Test grow","Test bloom"}) {
                string command=test;AddButton(menuRoot.transform,command,new Vector2((plantSimulationButtons.Count-.5f)*150,-215),()=>Command(command));
                var button=buttons[buttons.Count-1];button.gameObject.SetActive(false);plantSimulationButtons.Add(button);
            }
            if(controller)foreach(string test in new[]{"Preview Cat","Preview Dog","Walk in place","Sleep"}) {
                string command=test;
                var position=command=="Sleep"?new Vector2(0,-270):new Vector2((petSimulationButtons.Count-1)*150,-215);
                AddButton(menuRoot.transform,command,position,()=>Command(command));
                var button=buttons[buttons.Count-1];button.gameObject.SetActive(false);petSimulationButtons.Add(button);
            }
            if(controller)foreach(string test in new[]{"Cockroach","Spider","Test defeat"}) {
                string command=test;AddButton(menuRoot.transform,command,new Vector2((bugSimulationButtons.Count-1)*150,-215),()=>Command(command));
                var button=buttons[buttons.Count-1];button.gameObject.SetActive(false);bugSimulationButtons.Add(button);
            }
            if(controller)foreach(string test in new[]{"Marble statue","Bronze beast"}) {
                string command=test;AddButton(menuRoot.transform,command,new Vector2((statueSimulationButtons.Count-1)*150,-215),()=>Command(command));
                var button=buttons[buttons.Count-1];button.gameObject.SetActive(false);statueSimulationButtons.Add(button);
            }
            if(controller)foreach(string test in new[]{"Natural tree","Fantasy tree","Test awaken"}) {
                string command=test;AddButton(menuRoot.transform,command,new Vector2((treeSimulationButtons.Count-1)*150,-215),()=>Command(command));
                var button=buttons[buttons.Count-1];button.gameObject.SetActive(false);treeSimulationButtons.Add(button);
                if(test!="Test awaken")button.GetComponentInChildren<Text>().text=test=="Natural tree"?"Four seasons":"Whomping willow";
            }
            if(controller)foreach(string choice in new[]{"Magic window","Portal room","Snow room"}) {
                string command=choice;AddButton(menuRoot.transform,command,new Vector2((roomExperienceButtons.Count-1)*150,-215),()=>Command(command));
                var button=buttons[buttons.Count-1];button.gameObject.SetActive(false);roomExperienceButtons.Add(button);
            }
            if(controller) {
                AddButton(menuRoot.transform,"Place window",new Vector2(-150,-275),()=>Command("Place window"));
                roomWallButton=buttons[buttons.Count-1];
                roomWallButton.gameObject.SetActive(false);
            }
            if(controller)foreach(string choice in new[]{"Plant effects","Particle flower"}) {
                string command=choice;AddButton(menuRoot.transform,command,new Vector2((plantExperienceButtons.Count-.5f)*150,-275),()=>Command(command));
                var button=buttons[buttons.Count-1];button.gameObject.SetActive(false);plantExperienceButtons.Add(button);
            }
            detectionPanel=Panel("Shared YOLO detection",new Vector3(.12f,.1f,1.2f),new Vector2(640,480)).GetComponent<RectTransform>();
            var previewObject=new GameObject("Exact sent frame preview",typeof(RectTransform),typeof(RawImage));
            previewObject.transform.SetParent(detectionPanel,false);previewObject.layer=detectionPanel.gameObject.layer;previewObject.transform.SetAsFirstSibling();
            var previewRect=previewObject.GetComponent<RectTransform>();previewRect.sizeDelta=new Vector2(640,480);
            matchedPreview=previewObject.GetComponent<RawImage>();matchedPreview.raycastTarget=false;matchedPreview.enabled=false;
            previewSender=receiver?receiver.sender:FindFirstObjectByType<PicoYoloFrameSender>();
            if(previewSender)previewSender.EncodedFrameSent+=CacheSentImage;
            candidatesRoot=ControlPanel("Choose recognized target",-.48f,180);
            AddButton(candidatesRoot.transform,"More targets",new Vector2(0,-114),()=>{
                candidateSlots.ShowMore(Selection.Candidates,Time.unscaledTime);
            });
            moreTargets=buttons[buttons.Count-1];
            moreTargets.GetComponent<RectTransform>().sizeDelta=new Vector2(220,42);
            moreTargets.GetComponentInChildren<Text>().rectTransform.sizeDelta=new Vector2(218,42);
            moreTargets.gameObject.SetActive(false);
            if(receiver && enterDiscovery) { receiver.discoveryMode=true;enterDiscovery=false; }
            if(recordedReplay)replay=Resources.Load<TextAsset>("MagicMR/recorded-recognition-replay.jsonl");
            if(replay)replayLines=replay.text.Split(new[]{'\r','\n'},StringSplitOptions.RemoveEmptyEntries);
            Selection.automatic=automaticSwitching;
            if(controller && startReplay) {startReplay=false;Command("Replay");}
            if(!controller && requestDemonLighter) {
                requestDemonLighter=false;
                SelectDemonLighter();
            }
        }
        GameObject ControlPanel(string name,float y,float height) {
            // Reserve room for the full 610-unit menu without shifting buttons during a pinch.
            // At 60 degrees, the square view spans 卤0.693 m here. Detection begins at x=-0.2.
            var panel=Panel(name,new Vector3(-.445f,y,1.2f),new Vector2(470,height));
            panel.transform.localScale=Vector3.one*.00092f;
            return panel;
        }
        // Offscreen previews can have a different frustum from the Game view.
        void BeforeRoomRender(UnityEngine.Rendering.ScriptableRenderContext context,Camera cam)
        {
            if(menuRect && cam.transform==menuRect.parent)LayoutRoomPanels(cam);
        }
        // For manual renders, call after binding the target and before Camera.Render.
        // The world-space canvas batch may already be frozen by beginCameraRendering.
        public void PrepareRoomView(Camera cam)
        {
            if(!cam || !menuRect || cam.transform!=menuRect.parent)return;
            LayoutRoomPanels(cam);
            Canvas.ForceUpdateCanvases();
        }
        void LayoutRoomPanels(Camera cam)
        {
            if(!controller || controller.scenario!=ParkScenario.Room || !cam || !menuRect || !statusRoot)return;
            if(rightUiCapture || leftUiCapture || DesktopPointerCaptured || hoveredButton)return;
            // Reserve three percent at the edge. Use the intersection of both
            // eyes for asymmetric projections and cap the reach of the menu.
            float x=LeftInset(Camera.MonoOrStereoscopicEye.Mono);
            if(cam.stereoEnabled)
                x=Mathf.Max(LeftInset(Camera.MonoOrStereoscopicEye.Left),LeftInset(Camera.MonoOrStereoscopicEye.Right));
            if(!float.IsFinite(x))return;
            x=Mathf.Clamp(x,-.70f,-.445f);
            Move(menuRect);Move(statusRoot.transform);

            float LeftInset(Camera.MonoOrStereoscopicEye eye)
            {
                var edge=cam.ViewportToWorldPoint(new Vector3(.03f,.5f,menuRect.localPosition.z),eye);
                return cam.transform.InverseTransformPoint(edge).x+.5f*menuRect.rect.width*menuRect.localScale.x;
            }
            void Move(Transform panel)
            {
                var p=panel.localPosition;
                if(Mathf.Abs(p.x-x)<.0001f)return;
                p.x=x;panel.localPosition=p;
            }
        }
        void PositionTreeStatus(bool treeChoice,bool showingDetection) {
            // Only the read-only text may switch sides. Never move a button under a pointing hand.
            var camera=Camera.main;
            var tree=treeChoice&&controller?controller.selected:null;
            if(!tree || !tree.tracked || tree.virtualTarget || !camera || showingDetection)statusOnRight=false;
            else {
                var inView=camera.WorldToViewportPoint(tree.transform.position);
                if(inView.z<=0 || inView.x>.56f)statusOnRight=false;
                else if(inView.x<.44f)statusOnRight=true;
            }
            var position=statusRoot.transform.localPosition;
            float x=statusOnRight?.445f:-.445f;
            if(position.x!=x) {
                position.x=x;
                statusRoot.transform.localPosition=position;
            }
        }
        GameObject Panel(string name,Vector3 position,Vector2 size) {
            var go=new GameObject(name,typeof(RectTransform),typeof(Canvas),typeof(Image));
            go.transform.SetParent(Camera.main.transform,false);go.layer=LayerMask.NameToLayer("UI");
            var rt=go.GetComponent<RectTransform>();rt.sizeDelta=size;rt.localPosition=position;rt.localScale=Vector3.one*.001f;
            var canvas=go.GetComponent<Canvas>();canvas.renderMode=RenderMode.WorldSpace;canvas.worldCamera=Camera.main;
            go.GetComponent<Image>().color=new Color(0,0,0,.65f);return go;
        }
        Text Label(Transform parent,string name,Vector2 size,int fontSize) {
            var text=new GameObject(name,typeof(RectTransform),typeof(Text)).GetComponent<Text>();
            text.transform.SetParent(parent,false);text.gameObject.layer=parent.gameObject.layer;text.font=Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
            text.color=Color.white;text.fontSize=fontSize;text.alignment=TextAnchor.UpperLeft;
            text.rectTransform.sizeDelta=size;text.raycastTarget=false;return text;
        }
        void AddButton(Transform parent,string caption,Vector2 position,Action action) {
            var go=new GameObject(caption,typeof(RectTransform),typeof(Image),typeof(Button));go.transform.SetParent(parent,false);go.layer=parent.gameObject.layer;
            var rt=go.GetComponent<RectTransform>();rt.sizeDelta=new Vector2(140,55);rt.anchoredPosition=position;
            go.GetComponent<Image>().color=new Color(.08f,.16f,.24f,.95f);
            var button=go.GetComponent<Button>();button.onClick.AddListener(()=>action());buttons.Add(button);
            var label=Label(go.transform,"Label",rt.sizeDelta,19);label.alignment=TextAnchor.MiddleCenter;label.text=caption;
        }
        void Receive(string json) { if(!replayMode)ApplyJson(json,false); }
        public void ApplyJson(string json,bool simulated) {
            DetectionFrameMessage frame;
            try { frame=JsonUtility.FromJson<DetectionFrameMessage>(json); }catch { Feedback="Invalid recognition JSON";return; }
            if(frame==null || frame.width<=0 || frame.height<=0 || frame.width>8192 || frame.height>8192) { Feedback="Invalid image dimensions";return; }
            if(CurrentFrame!=null && !simulated && frame.frame_id<=CurrentFrame.frame_id && Time.unscaledTime-receivedAt<=staleAfter)return;
            CurrentFrame=frame;receivedAt=Time.unscaledTime-(!simulated && receiver?receiver.AcceptedResultAge:0);
            Feedback=frame.status=="OK"?"Recognition received; location is separate":frame.status;
            if(!simulated && (!receiver || !receiver.discoveryMode)) {
                var candidates=CandidateFrame(frame);
                bool automatic=Selection.automatic;Selection.automatic=false;
                Selection.Update(candidates,Time.unscaledTime,controller && controller.AnimationBusy);Selection.automatic=automatic;
            }
            if(simulated) {
                {
                    var route=replaySelection.Update(CandidateFrame(frame),Time.unscaledTime,controller && controller.AnimationBusy);
                    if(route!=null)Route(route,replaySelection.LockedId);
                }
            }
            BindMatchedImage(frame,simulated);
            DrawDetections(frame);
        }
        static DetectionFrameMessage CandidateFrame(DetectionFrameMessage frame) {
            var candidates=new DetectionFrameMessage {status=frame.status,scene="discovery",frame_id=frame.frame_id,width=frame.width,height=frame.height,detections=frame.detections,weights=frame.weights,model_validation=frame.model_validation};
            if(frame.scene!="discovery")foreach(var d in candidates.detections??Array.Empty<DetectionMessage>())if(d!=null)d.target_scene=frame.scene;
            return candidates;
        }
        void CacheSentImage(uint id,byte[] jpeg) {
            if(replayMode || jpeg==null || jpeg.Length>2*1024*1024)return;
            sentImages[id]=jpeg;sentImageOrder.Enqueue(id);
            while(sentImageOrder.Count>4)sentImages.Remove(sentImageOrder.Dequeue());
        }
        void BindMatchedImage(DetectionFrameMessage frame,bool simulated) {
            if(!matchedPreview)return;
            matchedPreview.enabled=false;matchedPreview.texture=null;
            byte[] jpeg;
            if(simulated) {
                if(string.IsNullOrEmpty(frame.replay_image_base64) || frame.replay_image_base64.Length>2800000)return;
                try {jpeg=Convert.FromBase64String(frame.replay_image_base64);}catch(FormatException) {return;}
            } else if(!sentImages.TryGetValue(frame.frame_id,out jpeg))return;
            if(!matchedTexture)matchedTexture=new Texture2D(2,2,TextureFormat.RGB24,false);
            if(!matchedTexture.LoadImage(jpeg) || matchedTexture.width!=frame.width || matchedTexture.height!=frame.height)return;
            matchedPreview.texture=matchedTexture;matchedPreview.enabled=true;
        }
        void DrawDetections(DetectionFrameMessage frame) {
            foreach(var go in boxes)ReleaseGenerated(go);boxes.Clear();
            if(!detectionPanel)return;
            foreach(var d in frame.detections??Array.Empty<DetectionMessage>()) {
                if(d==null||!float.IsFinite(d.x1)||!float.IsFinite(d.y1)||!float.IsFinite(d.x2)||!float.IsFinite(d.y2)||!float.IsFinite(d.confidence)||d.confidence<0||d.confidence>1||d.x1<0||d.y1<0||d.x2>frame.width||d.y2>frame.height||d.x2<=d.x1||d.y2<=d.y1)continue;
                if(DiscoverySelection.SpansTwoPots(frame,d))continue;
                var go=new GameObject("Detection "+d.instance_id,typeof(RectTransform),typeof(Image),typeof(Button));go.transform.SetParent(detectionPanel,false);go.layer=detectionPanel.gameObject.layer;boxes.Add(go);
                var rt=go.GetComponent<RectTransform>();rt.sizeDelta=new Vector2((d.x2-d.x1)*640/frame.width,(d.y2-d.y1)*480/frame.height);
                rt.anchoredPosition=new Vector2((d.x1+d.x2)*320/frame.width-320,240-(d.y1+d.y2)*240/frame.height);
                go.GetComponent<Image>().color=new Color(1,.85f,0,.12f);
                Border(rt);
                var text=Label(go.transform,"Class",new Vector2(Mathf.Max(rt.sizeDelta.x,180),28),18);text.rectTransform.anchoredPosition=new Vector2(0,rt.sizeDelta.y/2+14);
                text.text=(string.IsNullOrEmpty(d.class_name)?d.@class:d.class_name)+" "+d.confidence.ToString("P0")+" "+d.instance_id;
                string id=d.instance_id;go.GetComponent<Button>().onClick.AddListener(()=>Choose(id));
            }
        }
        void Border(RectTransform parent) {
            for(int i=0;i<4;i++) {
                var edge=new GameObject("Box edge",typeof(RectTransform),typeof(Image));edge.transform.SetParent(parent,false);edge.layer=parent.gameObject.layer;
                var rect=edge.GetComponent<RectTransform>();bool horizontal=i<2;
                rect.sizeDelta=horizontal?new Vector2(parent.sizeDelta.x,2):new Vector2(2,parent.sizeDelta.y);
                rect.anchoredPosition=horizontal?new Vector2(0,(i==0?1:-1)*parent.sizeDelta.y/2):new Vector2((i==2?1:-1)*parent.sizeDelta.x/2,0);
                edge.GetComponent<Image>().color=Color.yellow;edge.GetComponent<Image>().raycastTarget=false;
            }
        }
        void RefreshCandidates() {
            if(!candidatesRoot)return;
            candidateSlots.Refresh(Selection.Candidates,Time.unscaledTime);
            bool any=false;
            for(int i=0;i<DiscoveryButtonSlots.Count;i++) {
                var d=candidateSlots.Visible[i];
                var button=candidateButtons[i];
                if(button && (d==null || candidateIds[i]!=d.instance_id)) {
                    buttons.Remove(button);
                    button.gameObject.SetActive(false);
                    ReleaseGenerated(button.gameObject);
                    candidateButtons[i]=button=null;
                    candidateIds[i]=null;
                }
                if(d==null)continue;
                any=true;
                string id=d.instance_id;
                string caption=(string.IsNullOrEmpty(d.class_name)?d.@class:d.class_name)+" "+d.confidence.ToString("P0")+"\n"+id;
                // Keep pointer capture and hover intact when only the score changes.
                if(button) {
                    if(button.name!=caption) {
                        button.name=caption;
                        button.GetComponentInChildren<Text>(true).text=caption;
                    }
                    continue;
                }
                AddButton(candidatesRoot.transform,caption,new Vector2((i%2==0?-1:1)*115,65-i/2*42),()=>Choose(id));
                button=buttons[buttons.Count-1];button.GetComponent<RectTransform>().sizeDelta=new Vector2(220,38);
                var label=button.GetComponentInChildren<Text>(true);label.rectTransform.sizeDelta=new Vector2(218,38);label.fontSize=15;
                candidateButtons[i]=button;
                candidateIds[i]=id;
            }
            if(moreTargets && moreTargets.gameObject.activeSelf!=candidateSlots.HasMore)
                moreTargets.gameObject.SetActive(candidateSlots.HasMore);
            if(candidatesRoot.activeSelf!=any)candidatesRoot.SetActive(any);
        }
        void ShowActionFeedback() {actionFeedback=Feedback;actionFeedbackUntil=Time.unscaledTime+3;}
        public void Choose(string id) {ExecuteChoice(id);ShowActionFeedback();}
        void ExecuteChoice(string id) {
            if(!replayMode && (!transport || !transport.IsConnected)) {Feedback="Disconnected: live candidate selection unavailable";return;}
            if(Time.unscaledTime-receivedAt>staleAfter) { Feedback="Candidate expired";return; }
            var route=Selection.Choose(id,Time.unscaledTime,controller && controller.AnimationBusy);
            if(route!=null)Route(route,id);else Feedback="Candidate unavailable, cooldown, or animation busy";
        }
        void Route(string profile,string id) {
            if(profile=="room" && !roomAcknowledged) { Feedback="Confirm room space manually first";return; }
            if(profile=="lighter") {
                if(!controller) { Feedback="Selected lighter; main tracking and calibration remain active";return; }
                requestDemonLighter=false;SceneManager.LoadScene("BridgeStereoFusion");return;
            }
            if(controller && controller.SwitchContent(profile,id)) {
                Feedback="Selected "+profile;
                if(controller.simulation) {
                    var candidate=Selection.Candidates.Find(d=>d.instance_id==id);
                    string recognized=candidate==null?null:string.IsNullOrWhiteSpace(candidate.class_name)?candidate.@class:candidate.class_name;
                    controller.SpawnVirtual(recognized);Feedback=replayMode?"REPLAY + VIRTUAL ANIMATION: no physical location":"VIRTUAL SIMULATION: no physical location";
                }
            }
        }
        void SetReplayMode(bool enabled) {
            ClearRecognitionPresentation();replayMode=enabled;
            if(receiver) {receiver.discovery.Return(Time.unscaledTime);receiver.enabled=!replayMode;}
            if(controller) {controller.ResetScene();controller.recognitionLock=null;controller.simulation=replayMode;}
            replayIndex=0;replaySelection.ResetSession(Time.unscaledTime);Selection.automatic=automaticSwitching;
            Feedback=replayMode?"REPLAY: JSON frames; no physical location":"LIVE TCP";
        }
        public void Command(string command) {ExecuteCommand(command);ShowActionFeedback();}
        void SelectDemonLighter() {
            var lighter=FindFirstObjectByType<RealityEditor>();
            if(!lighter) {Feedback="Lighter unavailable";return;}
            Feedback="GitHub snapshot lighter: circle uses eyes, pulse and growl";
        }
        void ExecuteCommand(string command) {
            if(command=="Preview Cat"||command=="Preview Dog"||command=="Walk in place"||command=="Sleep") {
                if(!controller||!controller.simulation||replayMode||controller.scenario!=ParkScenario.Pet||(controller.selected&&!controller.selected.virtualTarget)){Feedback="Pet previews require VIRTUAL SIMULATION";return;}
                if((command=="Walk in place"||command=="Sleep")&&!controller.selected){Feedback="Select a Cat or Dog preview first";return;}
                bool accepted=command switch {
                    "Walk in place"=>controller.selected.TryPreviewPetWalk(!controller.selected.PetWalking),
                    "Sleep"=>controller.selected.TryPreviewPetRest(!controller.selected.PetRestRequested),
                    _=>controller.SelectVirtualPet(command=="Preview Dog"?"Dog":"Cat")
                };
                Feedback=accepted?"VIRTUAL pet animation preview":"Wait for animation or Reset";return;
            }
            if(command=="Cockroach"||command=="Spider"||command=="Test defeat") {
                if(!controller||!controller.simulation||replayMode||controller.scenario!=ParkScenario.Bugs||(controller.selected&&!controller.selected.virtualTarget)){Feedback="Bug previews require VIRTUAL SIMULATION";return;}
                if(command=="Test defeat"&&!controller.selected){Feedback="Select a virtual bug first";return;}
                bool accepted=command=="Test defeat"?controller.selected&&controller.ConfirmVirtualAttack(controller.selected,controller.selected.transform.position,true):controller.SelectVirtualBug(command);
                Feedback=accepted?"VIRTUAL bug preview / simulated defeat":"SIMULATION: "+controller.InteractionStatus;return;
            }
            if(command=="Marble statue"||command=="Bronze beast") {
                if(!controller||!controller.simulation||replayMode||controller.scenario!=ParkScenario.Statue||(controller.selected&&!controller.selected.virtualTarget)){Feedback="Statue previews require VIRTUAL SIMULATION";return;}
                bool accepted=controller.SelectVirtualStatue(command=="Bronze beast"?"BronzeBeast":"Statue");
                Feedback=accepted?"VIRTUAL statue variant selected; not object identification":"Finish the current interaction before changing statue";return;
            }
            if(command=="Test awaken") {
                bool supported=controller&&(controller.scenario==ParkScenario.Tree||controller.scenario==ParkScenario.Room||controller.scenario==ParkScenario.Statue);
                if(!supported||!controller.simulation||replayMode||!controller.selected||!controller.selected.virtualTarget){Feedback="Awaken previews require a selected VIRTUAL SIMULATION Tree, Room or Statue";return;}
                bool accepted=controller.Dispatch(ParkAction.Awaken,controller.selected.transform.position,true);
                Feedback=accepted?"SIMULATED awaken input; no gesture or location measurement":"SIMULATION: "+controller.InteractionStatus;return;
            }
            if(command=="Snow room") {
                if(!controller||replayMode){Feedback="Choose a tracked Room outside replay";return;}
                Feedback=controller.SetRoomSnowExperience()?controller.selected.Feedback:controller.InteractionStatus;return;
            }
            if(command=="Plant effects"||command=="Particle flower") {
                if(!controller||replayMode){Feedback="Choose a tracked Plant outside replay";return;}
                Feedback=controller.SetPointFlowerExperience(command=="Particle flower")?controller.selected.Feedback:controller.InteractionStatus;return;
            }
            if(command=="Magic window"||command=="Portal room") {
                if(!controller||replayMode){Feedback="Choose a tracked Room outside replay";return;}
                Feedback=controller.SetRoomPortalExperience(command=="Portal room")?controller.selected.Feedback:controller.InteractionStatus;return;
            }
            if(command=="Place window") {
                if(!controller||replayMode){Feedback="Select a tracked Room outside replay";return;}
                controller.RequestRoomWindowWall();
                Feedback=controller.InteractionStatus;return;
            }
            if(command=="Natural tree"||command=="Fantasy tree") {
                if(!controller||replayMode||controller.scenario!=ParkScenario.Tree){Feedback="Choose a tracked Tree outside replay before selecting its experience";return;}
                bool fantasy=command=="Fantasy tree";
                bool accepted=controller.simulation?controller.SetVirtualTreeMode(fantasy):controller.SetTreeExperience(fantasy);
                Feedback=accepted?(controller.selected.virtualTarget?"VIRTUAL ":"Selected Tree: ")+(fantasy?"Whomping willow":"Four seasons")+"; same target; use A/B/C/D to cast":controller.InteractionStatus;return;
            }
            if(command=="Test grow" || command=="Test bloom") {
                if(!controller || !controller.simulation || replayMode || controller.scenario!=ParkScenario.Plant || !controller.selected || !controller.selected.virtualTarget) {Feedback="Plant animation tests require a selected VIRTUAL SIMULATION target";return;}
                bool accepted=controller.Dispatch(command=="Test grow"?ParkAction.GrowUp:ParkAction.Bloom,controller.selected.transform.position,true);
                Feedback=accepted?"SIMULATED plant animation input; no gesture or location measurement":"SIMULATION: "+controller.InteractionStatus;return;
            }
            if(command=="Replay" && !controller) {startReplay=true;enterDiscovery=true;SceneManager.LoadScene("ParkTree");return;}
            if(command=="Auto") { automaticSwitching=!Selection.automatic;Selection.automatic=automaticSwitching;Feedback="Automatic switching "+(automaticSwitching?"ON":"OFF");return; }
            if(command=="Confirm room") { roomAcknowledged=true;Feedback="Manual room acknowledgement; no reconstruction claim";return; }
            if(command=="Entry") {
                if(controller) { controller.ResetScene();controller.recognitionLock=null;Selection.Return(Time.unscaledTime);if(receiver)receiver.discoveryMode=true; }
                else { enterDiscovery=true;SceneManager.LoadScene("ParkTree"); }return;
            }
            if(command=="Reset") { if(controller) {controller.ResetScene();controller.recognitionLock=null;}else { var reset=FindFirstObjectByType<StudyResetWristUi>();if(reset)reset.TriggerReset(); } Selection.Return(Time.unscaledTime);return; }
            if(command=="Fit") { if(controller)controller.RequestFit();else Feedback="Lighter: use its existing calibration gesture";return; }
            if(command=="Stop") { if(controller && controller.selected)controller.Dispatch(ParkAction.Stop,controller.selected.transform.position,true);return; }
            if(command=="Plane") { if(controller)controller.RequestManualPlane();else Feedback="Select a park scene for manual surface confirmation";return; }
            if(command=="Virtual test") {
                if(controller) {
                    bool enable=replayMode || !controller.simulation;
                    if(replayMode)SetReplayMode(false);
                    else ClearRecognitionPresentation();
                    controller.ResetScene();controller.recognitionLock=null;Selection.Return(Time.unscaledTime);
                    controller.simulation=enable;if(enable)controller.SpawnVirtual();
                    Feedback=enable?"VIRTUAL SIMULATION: no physical location":"LIVE TCP";
                }else Feedback="Select a park scene to preview its own animations";return;
            }
            if(command=="Replay") {SetReplayMode(!replayMode);return;}
            if(command=="Recorded replay") {
                var recording=Resources.Load<TextAsset>("MagicMR/recorded-recognition-images.jsonl")??Resources.Load<TextAsset>("MagicMR/recorded-recognition-replay.jsonl");
                if(!recording) {Feedback="No recorded recognition resource; export offline inference first";return;}
                recordedReplay=true;replay=recording;
                replayLines=replay.text.Split(new[]{'\r','\n'},StringSplitOptions.RemoveEmptyEntries);
                if(replayMode)Command("Replay");Command("Replay");return;
            }
            string profile=command.ToLowerInvariant();
            if(profile=="room" && !roomAcknowledged) { Feedback="Use Confirm room before entering Room";return; }
            if(controller && controller.AnimationBusy) { Feedback="Wait for animation or Reset";return; }
            if(profile=="demon") {
                if(!controller)SelectDemonLighter();
                else {requestDemonLighter=true;SceneManager.LoadScene("BridgeStereoFusion");}
                return;
            }
            if(profile=="lighter") { requestDemonLighter=false;SceneManager.LoadScene("BridgeStereoFusion");return; }
            if(controller) { Selection.Return(Time.unscaledTime);if(receiver)receiver.discoveryMode=false;Route(profile,null); }
            else SceneManager.LoadScene("Park"+command);
        }
        void Update() {
            if(interfaceStarted&&!interfaceInitialized)EnsureInterface();
            if(!interfaceInitialized)return;
            bool petPreview=controller&&controller.simulation&&!replayMode&&controller.scenario==ParkScenario.Pet;
            bool bugPreview=controller&&controller.simulation&&!replayMode&&controller.scenario==ParkScenario.Bugs;
            bool treePreview=controller&&controller.simulation&&!replayMode&&controller.scenario==ParkScenario.Tree;
            bool treeChoice=controller&&!replayMode&&controller.scenario==ParkScenario.Tree&&(treePreview||
                (controller.selected&&controller.selected.tracked&&controller.selected.isActiveAndEnabled&&!controller.selected.IsExiting&&!controller.selected.virtualTarget));
            bool statuePreview=controller&&controller.simulation&&!replayMode&&controller.scenario==ParkScenario.Statue;
            bool awakenPreview=treePreview||(controller&&controller.simulation&&!replayMode&&controller.scenario==ParkScenario.Statue);
            bool roomChoice=controller&&!replayMode&&controller.scenario==ParkScenario.Room;
            foreach(var button in roomExperienceButtons)if(button){button.gameObject.SetActive(roomChoice);button.interactable=controller.CanSelectRoomExperience;}
            bool wallChoice=roomChoice&&!controller.simulation&&controller.selected&&
                !controller.selected.RoomPortalMode&&!controller.selected.RoomSnowMode;
            if(roomWallButton) {
                roomWallButton.gameObject.SetActive(wallChoice);
                roomWallButton.interactable=controller.CanPlaceRoomWindow;
            }
            bool plantChoice=controller&&!replayMode&&controller.scenario==ParkScenario.Plant;
            foreach(var button in plantExperienceButtons)if(button){button.gameObject.SetActive(plantChoice);button.interactable=controller.CanSelectPlantExperience;}
            bool variantPreview=petPreview||bugPreview||awakenPreview||treeChoice||roomChoice;
            float menuHeight=plantChoice||wallChoice?610:variantPreview?485:420;
            if(menuRect&&menuRect.sizeDelta.y!=menuHeight)menuRect.sizeDelta=new Vector2(menuRect.sizeDelta.x,menuHeight);
            foreach(var button in plantSimulationButtons)if(button)button.gameObject.SetActive(controller && controller.simulation && !replayMode && controller.scenario==ParkScenario.Plant&&(!controller.selected||!controller.selected.PointFlowerMode));
            foreach(var button in petSimulationButtons)if(button) {
                button.gameObject.SetActive(petPreview);
                if(button.name=="Walk in place")button.GetComponentInChildren<Text>().text=controller&&controller.selected&&controller.selected.PetWalking?"Stop walking":"Walk in place";
                if(button.name=="Sleep")button.GetComponentInChildren<Text>().text=controller&&controller.selected&&controller.selected.PetRestRequested?"Wake":"Sleep";
            }
            foreach(var button in bugSimulationButtons)if(button)button.gameObject.SetActive(bugPreview);
            foreach(var button in statueSimulationButtons)if(button)button.gameObject.SetActive(statuePreview);
            foreach(var button in treeSimulationButtons)if(button) {
                bool awaken=button.name=="Test awaken";
                button.gameObject.SetActive(awaken?awakenPreview:treeChoice);
                if(!awaken) {
                    button.interactable=controller&&(controller.CanSelectTreeExperience||(treePreview&&!controller.selected&&!controller.AnimationBusy));
                    bool chosen=controller&&controller.selected&&controller.selected.magicTree==(button.name=="Fantasy tree");
                    button.GetComponentInChildren<Text>().color=chosen?Color.cyan:Color.white;
                }
                if(awaken)button.GetComponent<RectTransform>().anchoredPosition=new Vector2(treePreview||statuePreview?150:0,-215);
            }
            Selection.Tick(Time.unscaledTime,controller && controller.AnimationBusy);
            RefreshCandidates();
            if(replayMode && replayLines!=null && replayLines.Length>0 && Time.unscaledTime>=nextReplay) {
                nextReplay=Time.unscaledTime+.4f;if(replayIndex<replayLines.Length)ApplyJson(replayLines[replayIndex++],true);
            }
            bool fresh=Time.unscaledTime-receivedAt<=staleAfter && (replayMode || (transport && transport.IsConnected));
            bool simulated=replayMode || (controller && controller.simulation);
            bool lockedLive=!simulated && receiver && receiver.discoveryMode && controller &&
                Selection.LockedId!=null && controller.recognitionLock==Selection.LockedId;
            bool located=lockedLive && fresh && controller.TrackedTargetCount>0;
            bool polling=lockedLive && CurrentFrame!=null && Selection.IsOtherSource(CurrentFrame);
            // Keep recognition running, but leave the tracked effect unobstructed.
            bool petChoice=controller && controller.scenario==ParkScenario.Pet;
            var focus=(treeChoice || roomChoice || plantChoice || petChoice) && !simulated ? controller.selected : null;
            bool focused=focus && focus.tracked && !focus.virtualTarget;
            if(status && controller && !replayMode && controller.simulation && controller.selected &&
                controller.selected.UsesPreviewCastPoint) {
                var title=controller.scenario==ParkScenario.Tree ? (controller.selected.magicTree?"Willow":"Four seasons")
                    : controller.scenario==ParkScenario.Bugs ? "Bugs | Score "+controller.selected.VirtualScore
                    : controller.scenario.ToString();
                status.text=PreviewPanel(title,ParkHandTracking.Status,rightUiCapture,leftUiCapture,
                    controller.InteractionStatus,controller.GestureHint,Time.unscaledTime<actionFeedbackUntil?actionFeedback:null);
            }
            else if(status)status.text=(replayMode?"REPLAY / SIMULATION":simulated?"VIRTUAL SIMULATION":"LIVE TCP")+" | "+(controller?controller.Profile:"lighter")+
                "\nConnection: "+(transport && transport.IsConnected?"connected":"disconnected")+
                "\nTarget class: "+(controller?controller.TargetClasses:"Lighter")+
                "\nRecognition: "+(fresh?Feedback:"stale / waiting")+
                "\nImage: "+(focused?(treeChoice?"tree view active":plantChoice?"plant view active":petChoice?"pet view active":"room view active"):simulated?(matchedPreview && matchedPreview.enabled?"source JPEG replay":"simulation, no image"):fresh && matchedPreview && matchedPreview.enabled?"exact sent frame":"matching frame unavailable")+
                "\nLocation: "+(simulated?"NOT MEASURED":located && (receiver.Status.StartsWith("TRANSLATION_ONLY") ||
                    receiver.Status=="DISCOVERY: waiting for selected model") ? "Tracked | translation only" : receiver?receiver.Status:LighterLocation())+
                (controller && receiver && !simulated && (!receiver.discoveryMode || lockedLive)
                    ? "\nTracked: "+controller.TrackedTargetCount
                    : "\nCandidates: "+Selection.Candidates.Count)+" | Selected: "+(Selection.LockedId??(controller && controller.selected?controller.selected.instanceId:"none"))+
                (controller && controller.scenario==ParkScenario.Bugs && controller.selected?" | Virtual score: "+controller.selected.VirtualScore:"")+
                (controller && controller.scenario==ParkScenario.Tree && controller.selected?"\nExperience: "+(controller.selected.magicTree?"Whomping willow":"Four seasons"):"")+
                "\nAuto: "+Selection.automatic+" | "+ShortModelStatus(polling ? Selection.LockedValidation : CurrentFrame?.model_validation)+
                "\n"+ParkHandTracking.Status+(rightUiCapture?" | R: UI":"")+(leftUiCapture?" | L: UI":"")+" | Gestures: device validation pending"+
                (controller?"\n"+controller.MotionGestureStatus+" | "+CompactStatus(controller.InteractionStatus):"")+
                "\n"+(Time.unscaledTime<actionFeedbackUntil?actionFeedback:controller?controller.GestureHint:"Main lighter gestures + wrist Reset");
            if(detectionPanel)detectionPanel.gameObject.SetActive(fresh && !focused);
            if(controller && controller.scenario==ParkScenario.Room)LayoutRoomPanels(Camera.main);
            else if(statusRoot)PositionTreeStatus(treeChoice,fresh && !focused);

            hands=ParkHandTracking.Current;
            Button rightTarget=null,leftTarget=null;
            if(hands!=null) {
                rightTarget=ProcessUiHand(hands.rightHand,ref rightUiCapture,ref uiPinchArmed);
                leftTarget=ProcessUiHand(hands.leftHand,ref leftUiCapture,ref leftUiPinchArmed);
            } else {rightUiCapture=leftUiCapture=uiPinchArmed=leftUiPinchArmed=false;}
            if(controller) {
                controller.SetRightHandUiCapture(rightUiCapture);
                controller.SetLeftHandUiCapture(leftUiCapture);
            }
            // Right hand wins simultaneous hover/click contention; both keep ownership.
            Button desktopTarget=null;
#if UNITY_EDITOR || UNITY_STANDALONE
            desktopTarget=ProcessDesktopPointer();
#endif
            SetHover(rightTarget?rightTarget:leftTarget?leftTarget:desktopTarget);
        }
        bool RightHandOverUi() {
            var current=ParkHandTracking.Current;
            return current!=null && HitUiHand(current.rightHand,out _)!=null;
        }
        Button HitUiHand(XRHand hand,out float pinch) {
            pinch=-1f;
            if(!hand.isTracked || !hand.GetJoint(XRHandJointID.IndexTip).TryGetPose(out var index) ||
                !hand.GetJoint(XRHandJointID.ThumbTip).TryGetPose(out var thumb) ||
                !FiniteUiPoint(index.position) || !FiniteUiPoint(thumb.position) || !Camera.main) return null;
            var origin=Camera.main.transform.parent;
            Vector3 world=origin?origin.TransformPoint(index.position):index.position;
            if(!FiniteUiPoint(world)) return null;
            bool rayValid=hand.GetJoint(XRHandJointID.IndexMetacarpal).TryGetPose(out var metacarpal) &&
                hand.GetJoint(XRHandJointID.IndexProximal).TryGetPose(out var proximal);
            Ray ray=default;
            if(rayValid) {
                // Read again to keep definite assignment valid for short-circuit joint lookup.
                hand.GetJoint(XRHandJointID.IndexProximal).TryGetPose(out proximal);
                Vector3 direction=proximal.position-metacarpal.position;rayValid=FiniteUiPoint(proximal.position) && FiniteUiPoint(metacarpal.position) && direction.sqrMagnitude>.000025f;
                ray=new Ray(origin?origin.TransformPoint(proximal.position):proximal.position,origin?origin.TransformDirection(direction.normalized):direction.normalized);
            }
            Button target=null;float nearest=float.MaxValue;
            foreach(var button in buttons)ConsiderButton(button,world,ray,rayValid,ref target,ref nearest);
            foreach(var box in boxes)if(box)ConsiderButton(box.GetComponent<Button>(),world,ray,rayValid,ref target,ref nearest);
            pinch=Vector3.Distance(index.position,thumb.position);
            return target;
        }
        Button ProcessUiHand(XRHand hand,ref bool captured,ref bool armed) {
            var target=HitUiHand(hand,out float pinch);
            if(pinch<0f) {captured=false;armed=false;return null;}
            if(pinch>.045f)captured=false;
            if(target)captured=true;
            // Apply ownership before a click invokes a scene command.
            if(controller) {
                if(hand.handedness==UnityEngine.XR.Hands.Handedness.Right)controller.SetRightHandUiCapture(captured);
                else controller.SetLeftHandUiCapture(captured);
            }
            if(pinch>.045f)armed=true;
            if(pinch<.035f && armed) {
                armed=false;
                if(target && Time.unscaledTime>=nextTouch) {nextTouch=Time.unscaledTime+.7f;target.onClick.Invoke();}
            }
            return target;
        }
        static bool FiniteUiPoint(Vector3 point)=>float.IsFinite(point.x) && float.IsFinite(point.y) && float.IsFinite(point.z);
        public static bool TryButtonRayHit(RectTransform rect,Ray ray,out float distance) {
            distance=0;if(!rect || !rect.gameObject.activeInHierarchy)return false;
            var plane=new Plane(rect.forward,rect.position);
            return plane.Raycast(ray,out distance) && float.IsFinite(distance) && distance>=0 && distance<=3 && rect.rect.Contains(rect.InverseTransformPoint(ray.GetPoint(distance)));
        }
        static string PreviewPanel(string scenario,string hands,bool rightUi,bool leftUi,string interaction,string hint,string feedback) {
            string focus=rightUi?"R: UI | Move off menu to cast":hands.Contains("R: lost")||hands.Contains("unavailable")
                ?"Show your right hand":CompactStatus(interaction);
            return "VIRTUAL SIMULATION | "+scenario+"\nLocation: NOT MEASURED\n"+
                hands+(leftUi?" | L: UI":"")+"\n"+focus+"\n"+
                (string.IsNullOrEmpty(feedback)?"":CompactStatus(feedback)+"\n")+hint;
        }
        static string CompactStatus(string value) {
            if(string.IsNullOrEmpty(value))return "waiting";
            value=value.Replace('\r',' ').Replace('\n',' ');
            return value.Length>100?value.Substring(0,97)+"...":value;
        }
        static string ShortModelStatus(string marker) {
            if(string.IsNullOrEmpty(marker))return "model pending";
            if(marker=="PUBLIC_MITI360_TREE_RESEARCH_ONLY")return "MITI360 tree / research only";
            if(marker.StartsWith("REJECTED",StringComparison.OrdinalIgnoreCase))return "REJECTED / research only";
            if(marker.IndexOf("PENDING",StringComparison.OrdinalIgnoreCase)>=0)return "PENDING / PICO unverified";
            return marker.Length>40?marker.Substring(0,37)+"...":marker;
        }
        void ConsiderButton(Button button,Vector3 finger,Ray ray,bool rayValid,ref Button target,ref float nearest) {
            if(!button || !button.gameObject.activeInHierarchy || !button.interactable)return;
            var rect=button.GetComponent<RectTransform>();var local=rect.InverseTransformPoint(finger);
            float distance;
            if(rect.rect.Contains(local) && Mathf.Abs(local.z)<45)distance=0;
            else if(!rayValid || !TryButtonRayHit(rect,ray,out distance))return;
            if(distance<nearest) {nearest=distance;target=button;}
        }
        void SetHover(Button target) {
            if(hoveredButton==target)return;
            if(hoveredButton && hoveredButton.image)hoveredButton.image.color=hoverOriginal;
            hoveredButton=target;
            if(target && target.image) {hoverOriginal=target.image.color;target.image.color=new Color(.3f,.65f,.75f,.95f);}
        }
        string LighterLocation() {var locator=FindFirstObjectByType<Perception.StereoYoloLocator>();return locator && locator.TargetLocated?"LOCATED":"NOT LOCATED";}
#if UNITY_EDITOR || UNITY_STANDALONE
        Button ProcessDesktopPointer() {
            DesktopPointerCaptured=false;
            if(!Camera.main)return null;
            Ray ray=Camera.main.ScreenPointToRay(ParkDesktopInput.Pointer);Button target=null;float nearest=float.MaxValue;
            foreach(var button in buttons) {
                if(!button || !button.interactable)continue;
                if(TryButtonRayHit(button.GetComponent<RectTransform>(),ray,out float distance) && distance<nearest) {target=button;nearest=distance;}
            }
            foreach(var box in boxes)if(box) {
                var button=box.GetComponent<Button>();if(!button || !button.interactable)continue;
                if(TryButtonRayHit(button.GetComponent<RectTransform>(),ray,out float distance) && distance<nearest) {target=button;nearest=distance;}
            }
            DesktopPointerCaptured=target;
            if(target && ParkDesktopInput.ClickDown && Time.unscaledTime>=nextTouch) {nextTouch=Time.unscaledTime+.7f;target.onClick.Invoke();}
            return target;
        }
#endif
    }
}

