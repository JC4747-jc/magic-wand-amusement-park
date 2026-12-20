using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using MagicMR;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.SceneManagement;
using Perception;

[InitializeOnLoad]
public static class HciSeasonTreeChecks
{
    const string Key="MagicMR.HciSeasonTree";
    static bool Willow=>SessionState.GetBool(Key+".Willow",false);
    static bool Live=>SessionState.GetBool(Key+".Live",false);
    static string Output=>Path.GetFullPath(Live?(Willow?".codex-tmp/miti360-hci-willow":".codex-tmp/miti360-hci-season"):(Willow?".codex-tmp/hci-willow":".codex-tmp/hci-season-tree"));
    static ParkSharedInterface shared;static DataLogger logger;static bool menuCaptured;
    static Renderer scarRenderer,trunkRenderer;static Matrix4x4 trunkMatrix;static float minBreath=1,maxBreath;
    static ParkController controller;static ParkActor actor;static Renderer leaves;static Transform face,fit;
    static int springMaskBins,allMaskBins;static float springCoverage;static Color springTint;
    static Vector3 anchor,fitPosition,fitScale;static Quaternion[] rest;
    static Transform[] branches;static int phase,errors;static double started,next;static float clock;
    static List<TabletopHandSample> trace;static int traceIndex,eventCount;static float nextSampleAt;
    static TabletopGestureRules lighter;static EditDimension expectedDimension;static TabletopHandSample heldSample;static bool holdValid;static double settleSeconds;
    const float SampleCadenceSeconds=.03f;
    static int plannedFistSamples;static float fistBeganAt=-1;
    static Quaternion[] willowLashRotations;static float willowLashTime;
    static Transform[] willowCoins;
    static Vector3[] willowCoinRestPositions;
    static Quaternion[] willowCoinRestRotations;
    static bool gustSampled;static float gustSampleTime;static Quaternion[] gustBranchRotations;
    static float lastLeafFrame=-1;
    static int leafFrame;
    static void RecordFoliage(string label){
        var pool=(List<Transform>)typeof(ParkActor).GetField("pool",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(actor);
        var active=pool.Where(p=>p.gameObject.activeSelf).ToArray();
        int petals=active.Count(p=>p.GetComponent<MeshFilter>().sharedMesh==ParkFeedbackMeshes.Get(ParkFeedbackShape.Petal));
        int leaves=active.Count(p=>p.GetComponent<MeshFilter>().sharedMesh==ParkFeedbackMeshes.Get(ParkFeedbackShape.Leaf));
        Require(pool.Count==32 && active.Length==24 && petals+leaves==24,"Unexpected gust pool");
        File.AppendAllText(Output+"/foliage.txt",label+" petals="+petals+" leaves="+leaves+"\n");
        Capture(label);
    }
    static void RecordGust(){
        if(actor==null||Willow||phase<7||phase>8||leafFrame>=32)return;
        var flags=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance;
        if((ParkAction)typeof(ParkActor).GetField("particleKind",flags).GetValue(actor)!=ParkAction.Wind)return;
        float age=Time.unscaledTime-(float)typeof(ParkActor).GetField("particleStart",flags).GetValue(actor);
        if(age>2.55f||age-lastLeafFrame<.077f)return;
        var leaves=((List<Transform>)typeof(ParkActor).GetField("pool",flags).GetValue(actor)).Where(p=>p.gameObject.activeInHierarchy).ToArray();
        if(leaves.Length==0)return;
        var pivot=actor.ConfirmedBottomWorld;
        float avg=leaves.Average(p=>p.position.y-pivot.y);
        float spread=leaves.Max(p=>p.position.x)-leaves.Min(p=>p.position.x);
        File.AppendAllText(Output+"/fall.txt",leafFrame+" "+R(age)+" "+leaves.Length+" "+R(avg)+" "+R(spread)+"\n");
        for(int i=0;i<leaves.Length;i++){
            var q=leaves[i].position-pivot;
            File.AppendAllText(Output+"/orbit.txt",leafFrame+" "+i+" "+R(q.x)+" "+R(q.y)+" "+R(q.z)+" "+R(leaves[i].lossyScale.x)+"\n");
        }
        lastLeafFrame=age;
        Capture("fall-"+leafFrame.ToString("D2"));
        leafFrame++;
    }
    static List<Transform> gustPool;static Vector3[] gustPositions;static bool[] gustActive;
    static float minimumEyeHeight=float.PositiveInfinity,maximumEyeHeight;
    static HciSeasonTreeChecks(){EditorApplication.update+=Tick;Application.logMessageReceived+=(m,s,t)=>{if(SessionState.GetBool(Key,false)&&(t==LogType.Error||t==LogType.Exception||t==LogType.Assert))errors++;};}
    static void Pump(){try{if(Live&&controller&&actor&&!checkingLoss){Miti360TreeHciReplay.Pump(actor);if(Miti360TreeHciReplay.Fresh)replyCount++;}if(controller)FeedTimedHand();if(Willow&&scarRenderer&&scarRenderer.gameObject.activeInHierarchy){var b=new MaterialPropertyBlock();scarRenderer.GetPropertyBlock(b);minBreath=Mathf.Min(minBreath,b.GetFloat("_Breath"));maxBreath=Mathf.Max(maxBreath,b.GetFloat("_Breath"));}if(face&&face.gameObject.activeInHierarchy){float h=face.GetChild(0).localScale.y;minimumEyeHeight=Mathf.Min(minimumEyeHeight,h);maximumEyeHeight=Mathf.Max(maximumEyeHeight,h);}}catch(Exception e){Fail(e);}}
    static void Fail(Exception e){if(Live)Miti360TreeHciReplay.SaveFailure(Output);File.WriteAllText(Output+"/result.txt","FAIL: "+e);SessionState.SetBool(Key,false);Debug.LogException(e);EditorApplication.Exit(2);}
    static void Require(bool ok,string why){if(!ok)throw new Exception(why);}
    public static void Run(){SessionState.SetBool(Key+".Live",false);SessionState.SetBool(Key+".Willow",false);Begin();}
    public static void RunWillow(){SessionState.SetBool(Key+".Live",false);SessionState.SetBool(Key+".Willow",true);Begin();}
    public static void RunLive(){SessionState.SetBool(Key+".Live",true);SessionState.SetBool(Key+".Willow",false);Begin();}
    public static void RunLiveWillow(){SessionState.SetBool(Key+".Live",true);SessionState.SetBool(Key+".Willow",true);Begin();}
    static void Begin(){Directory.CreateDirectory(Output);File.WriteAllText(Output+"/result.txt","RUNNING\n");SessionState.SetBool(Key,true);SessionState.SetBool(Key+".Done",false);EditorSceneManager.OpenScene("Assets/Scenes/BridgeStereoFusion.unity");EditorApplication.EnterPlaymode();}
    static void Later(int value,double seconds=1.6){phase=value;settleSeconds=seconds;next=EditorApplication.timeSinceStartup+seconds;}
    static Button TreeButton(string name)=>UnityEngine.Object.FindObjectsByType<Button>(FindObjectsInactive.Include,FindObjectsSortMode.None).Single(b=>b.name==name);
    static void Choose(bool fantasy){TreeButton(fantasy?"Fantasy tree":"Natural tree").onClick.Invoke();Require(controller.selected==actor&&actor.magicTree==fantasy&&!actor.virtualTarget,"UI tree choice replaced/relabelled target or failed: "+shared.Feedback);}
    static bool initialTrack,checkingLoss;
    static void CheckFocus(bool focused){
        var root=Camera.main.transform;
        var panel=root.Find("Shared YOLO detection");
        var status=root.Find("Shared status");
        var menu=root.Find("Shared scene menu");
        Require(panel&&status&&menu&&shared.CurrentFrame!=null,"Missing recognition UI");
        Require(panel.gameObject.activeInHierarchy!=focused && menu.gameObject.activeInHierarchy,"Tree preview not following focus");
        Require(status.GetComponentInChildren<Text>().text.Contains("tree view active")==focused,"Wrong tree image status");
        Require(status.localPosition.x*(focused?1:-1)>0 && menu.localPosition.x<0,"Status or input targets on wrong side");
        Require(focused ? shared.CurrentFrame.frame_id>=9 : shared.CurrentFrame.frame_id==6,"No recognition");
        File.AppendAllText(Output+"/focus.txt",$"frame={shared.CurrentFrame.frame_id} focus={focused} preview={panel.gameObject.activeInHierarchy} statusX={status.localPosition.x} menuX={menu.localPosition.x}\n");
    }
    static void ValidateLiveSelection(){

        var index=anchor-Vector3.forward*.08f;
        var select=TabletopHandSample.Create(Time.unscaledTime,index-Vector3.up*.04f,index,index+Vector3.right*.02f,index-Vector3.forward*.04f,Vector4.one*.95f,Vector3.right,.02f);
        controller.ProcessHandSample(select,true);actor=controller.selected;Require(actor&&!actor.virtualTarget&&actor.tracked,"Production point/pinch did not select the real PICF Tree");Miti360TreeHciReplay.Selected(actor);
        controller.ProcessHandSample(default,false);shared=UnityEngine.Object.FindFirstObjectByType<ParkSharedInterface>();Require(shared,"Shared UI absent");
        logger=DataLogger.Instance;if(!logger)logger=new GameObject("Synthetic tree study logger").AddComponent<DataLogger>();
        Require(!logger.SessionActive,"Refuse to reuse an existing study session");logger.ConfigureLogging(false,.1f);logger.StartSession("PUBLIC_MITI360_PICF_TREE_"+(Willow?"WILLOW":"SEASON"),"C4");
        logger.LogEvent("public_picf_fixture",EditDimension.None,-1,-1,-1,notes:"Public calibrated stereo, live CPU YOLO PICF replies, production stereo receiver and synthetic capture pose and hand samples; no PICO measurements");
        Require(actor.ConfirmOrientation(23)&&actor.FitRepresentation(anchor,anchor+Vector3.up*.6f,true),"Initial fit failed");
        var fitNode=actor.transform.Find("Manual fit - separate from tracking and animation");var fp=fitNode.localPosition;var fs=fitNode.localScale;var rotation=actor.transform.rotation;string identity=actor.instanceId;
        Choose(true);Choose(false);
        Require(actor.instanceId==identity&&actor.transform.position==anchor&&actor.transform.rotation==rotation&&actor.orientationConfirmed&&actor.sizeConfirmed&&fitNode.localPosition==fp&&fitNode.localScale==fs,"Choice lost physical identity or manual placement");
        int revision=actor.Revision;Choose(false);Require(actor.Revision==revision,"Idempotent choice reset effects");
        TreeButton("Test awaken").onClick.Invoke();Require(actor.Revision==revision&&!actor.Busy,"Virtual awaken accepted on physical target");
        shared.replayMode=true;TreeButton("Fantasy tree").onClick.Invoke();Require(!actor.magicTree&&actor.Revision==revision,"Replay changed live experience");shared.replayMode=false;
        controller.simulation=true;Require(!controller.SetTreeExperience(true)&&!controller.SetVirtualTreeMode(true),"Simulation relabelled physical target");controller.simulation=false;
        Require(controller.Dispatch(ParkAction.Style,anchor,true)&&actor.Busy,"Busy guard setup failed");Require(!controller.SetTreeExperience(true)&&!actor.magicTree&&actor.Busy,"Choice interrupted busy magic");controller.Dispatch(ParkAction.Reset,anchor,true);
        Require(controller.RequestFit()&&!controller.SetTreeExperience(true),"Fit guard failed");controller.Dispatch(ParkAction.Reset,anchor,true);
        Require(controller.RequestManualPlane()&&!controller.SetTreeExperience(true),"Plane guard failed");controller.Dispatch(ParkAction.Reset,anchor,true);
        var seen=(Dictionary<string,float>)typeof(ParkController).GetField("seen",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(controller);
        seen[identity]=Time.unscaledTime-controller.lostAfter-1;Require(!controller.SetTreeExperience(true),"Stale target accepted before Update expiry");Miti360TreeHciReplay.Refresh();
        var foreign=UnityEngine.Object.Instantiate(actor);foreign.instanceId=identity;controller.selected=foreign;Require(!controller.SetTreeExperience(true),"Foreign instance accepted");controller.selected=actor;UnityEngine.Object.DestroyImmediate(foreign.gameObject);
        Miti360TreeHciReplay.Lose();Require(!controller.SetTreeExperience(true),"Lost target accepted");checkingLoss=true;
    }
    static void RecoverLiveSelection(){
        CheckFocus(false);
        Require(!actor.visual.parent.Find("Selected virtual target highlight").gameObject.activeInHierarchy,"Selection survived loss");
        checkingLoss=false;
        int revision;
        for(int i=0;i<3;i++)Miti360TreeHciReplay.Refresh();Require(actor.tracked,"Target did not recover");
        actor.gameObject.SetActive(false);Require(!controller.SetTreeExperience(true),"Disabled target accepted");actor.gameObject.SetActive(true);
        controller.selected=null;Require(!controller.SetTreeExperience(true),"Missing target accepted");controller.selected=actor;
        var scenario=controller.scenario;controller.scenario=ParkScenario.Pet;Require(!controller.SetTreeExperience(true),"Wrong scenario accepted");controller.scenario=scenario;
        Choose(Willow);revision=actor.Revision;
        // A held UI pinch and its release must not become an Appearance spell.
        controller.SetRightHandUiCapture(true);Require(controller.ProcessHandSample(Frame(Time.unscaledTime,"open",.02f),true)==EditDimension.None,"UI pinch leaked");
        controller.SetRightHandUiCapture(false);Require(controller.ProcessHandSample(Frame(Time.unscaledTime+.02f,"open",.02f),true)==EditDimension.None,"Held UI pinch leaked");
        Require(controller.ProcessHandSample(Frame(Time.unscaledTime+.04f,"open"),true)==EditDimension.None&&actor.Revision==revision,"UI release became magic");controller.ProcessHandSample(default,false);
        File.WriteAllText(Output+"/selection-checks.txt","PASS: production point/pinch selected the real Miti360 PICF target; UI both modes preserve identity/placement; idempotent choice; virtual-only awaken and replay denied; simulation/physical mismatch, Busy, Fit, Plane, stale, foreign, lost, disabled, missing, wrong scenario rejected; UI pinch/release does not cast. Live PICF and Unity stereo; synthetic gestures and pose; no PICO claim.\n");
    }
    static void FinishLiveEvidence(){if(!Live)return;Miti360TreeHciReplay.Finish(Output,actor);logger.EndSession();File.Copy(logger.EventFilePath,Output+"/synthetic-events.csv",true);File.AppendAllText(Output+"/result.txt","Original public Miti360 stereo and YOLO PICF replies maintained the same selected instance and shared UI experience selector. Effects driven by timed synthetic hand samples. No PICO or real hand claim.\n");}
    static void CaptureMenu(bool warm=false){
        var begin=Time.realtimeSinceStartup;
        var panel=TreeButton("Natural tree").transform.parent;var camera=new GameObject("Synthetic tree menu review camera").AddComponent<Camera>();
        camera.orthographic=true;camera.aspect=1;camera.nearClipPlane=.01f;camera.farClipPlane=2;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=new Color(.16f,.18f,.2f);
        Canvas.ForceUpdateCanvases();
        var corners=new List<Vector3>();var bounds=new Bounds();bool hasBounds=false;
        var statusPanel=GameObject.Find("Shared status");Require(statusPanel,"Shared status panel missing");
        var reviewPanels=new[]{panel,statusPanel.transform};
        Action<Vector3> include=point=>{corners.Add(point);var local=Quaternion.Inverse(panel.rotation)*(point-panel.position);if(!hasBounds){bounds=new Bounds(local,Vector3.zero);hasBounds=true;}else bounds.Encapsulate(local);};
        foreach(var reviewPanel in reviewPanels)foreach(var rect in reviewPanel.GetComponentsInChildren<RectTransform>()){
            if(!rect.gameObject.activeInHierarchy)continue;var world=new Vector3[4];rect.GetWorldCorners(world);
            foreach(var point in world)include(point);
        }
        int glyphVertices=0;
        foreach(var reviewPanel in reviewPanels)foreach(var text in reviewPanel.GetComponentsInChildren<Text>()){
            if(!text.isActiveAndEnabled)continue;
            foreach(var vertex in text.cachedTextGenerator.verts){include(text.transform.TransformPoint(vertex.position/text.pixelsPerUnit));glyphVertices++;}
        }
        Require(glyphVertices>0,"Menu text geometry unavailable");
        Require(hasBounds,"Menu has no active geometry");
        camera.orthographicSize=Mathf.Max(bounds.extents.y,bounds.extents.x)+.025f;
        var center=panel.position+panel.rotation*new Vector3(bounds.center.x,bounds.center.y,0);
        camera.transform.SetPositionAndRotation(center-panel.forward,panel.rotation);
        foreach(var point in corners){var viewport=camera.WorldToViewportPoint(point);Require(viewport.x>.01f&&viewport.x<.99f&&viewport.y>.01f&&viewport.y<.99f,"Menu framing clipped active UI geometry");}
        if(!warm)File.WriteAllText(Output+"/menu-framing.txt","PASS: both separate status/menu panels; all "+corners.Count+" active UI rectangle/glyph vertices within 1% viewport margin; glyph_vertices="+glyphVertices+" orthographic_size="+R(camera.orthographicSize)+"\n");
        var rt=new RenderTexture(800,800,24);var pixels=new Texture2D(800,800,TextureFormat.RGB24,false);var old=RenderTexture.active;
        try{Canvas.ForceUpdateCanvases();camera.targetTexture=rt;camera.Render();RenderTexture.active=rt;pixels.ReadPixels(new Rect(0,0,800,800),0,0);pixels.Apply();var png=pixels.EncodeToPNG();if(!warm)File.WriteAllBytes(Output+"/menu.png",png);
        File.AppendAllText(Output+"/menu-time.txt",(warm?"warm":"selected")+" "+R(Time.realtimeSinceStartup-begin)+"\n");}
        finally{RenderTexture.active=old;UnityEngine.Object.DestroyImmediate(camera.gameObject);UnityEngine.Object.DestroyImmediate(rt);UnityEngine.Object.DestroyImmediate(pixels);}
    }
    static float Property(string name){var b=new MaterialPropertyBlock();leaves.GetPropertyBlock(b);return b.GetFloat(name);}
    static Color ColourProperty(string name){var b=new MaterialPropertyBlock();leaves.GetPropertyBlock(b);return b.GetColor(name);}
    static int LeafMaskBins(bool retainedOnly=true){var skin=leaves as SkinnedMeshRenderer;Require(skin&&skin.sharedMesh.colors32.Length==skin.sharedMesh.vertexCount,"Canopy whole-leaf masks missing");float coverage=Property("_LeafCoverage");return skin.sharedMesh.colors32.Select(c=>c.a).Distinct().Count(a=>!retainedOnly||a/255f<=coverage);}
    static int LeafMaskTriangles(bool all=false)
    {
        var skin=leaves as SkinnedMeshRenderer;var colours=skin.sharedMesh.colors;var triangles=skin.sharedMesh.triangles;float coverage=Property("_LeafCoverage");int retained=0;
        for(int i=0;i<triangles.Length;i+=3){float mask=colours[triangles[i]].a;Require(Mathf.Abs(mask-colours[triangles[i+1]].a)<.000001f&&Mathf.Abs(mask-colours[triangles[i+2]].a)<.000001f,"Season mask varies inside a leaf triangle; thinning would cut its geometry");if(all||mask<=coverage)retained++;}
        return retained;
    }
    static void CheckSpringWrap()
    {
        var apply=typeof(ParkActor).GetMethod("ApplyNaturalTreeSeason",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic);Require(apply!=null,"Actual seasonal material update missing");float saved=actor.seasonTime;
        try{
            actor.seasonTime=.9999f;apply.Invoke(actor,null);float before=Property("_LeafCoverage"),mixBefore=Property("_SeasonMix");Color tintBefore=ColourProperty("_SeasonTint");
            actor.seasonTime=.0001f;apply.Invoke(actor,null);float after=Property("_LeafCoverage"),mixAfter=Property("_SeasonMix");Color tintAfter=ColourProperty("_SeasonTint");
            Require(Mathf.Abs(before-after)<.001f&&Mathf.Abs(mixBefore-mixAfter)<.001f&&Vector4.Distance(tintBefore,tintAfter)<.001f,"Winter-to-spring material jump at cycle boundary");
            File.WriteAllText(Output+"/season-wrap.txt","Actual renderer properties with explicit temporary boundary times; original season restored in finally. Not a new gesture trace.\ncoverage_before="+R(before)+" coverage_after="+R(after)+" mix_before="+R(mixBefore)+" mix_after="+R(mixAfter)+" tint_delta="+R(Vector4.Distance(tintBefore,tintAfter))+"\n");
        }finally{actor.seasonTime=saved;apply.Invoke(actor,null);}
    }
    static string R(float value)=>value.ToString("R",System.Globalization.CultureInfo.InvariantCulture);
    static TabletopHandSample Frame(float t,string shape,float pinch=.08f,Vector3 delta=default){
        var extension=shape=="fist"?Vector4.one*.55f:shape=="point"?new Vector4(.95f,.55f,.55f,.55f):Vector4.one*.95f;
        var p=actor.transform.position+Vector3.up*.05f+delta;
        return TabletopHandSample.Create(t,p,p+Vector3.up*.04f,p+Vector3.up*.04f+Vector3.right*pinch,p-Vector3.up*.02f,extension,Vector3.right,pinch);
    }
    static void Boundary(){
        var mesh=ParkFeedbackMeshes.Get(ParkFeedbackShape.Leaf);
        Require(mesh.vertexCount<100 && mesh==ParkFeedbackMeshes.Get(ParkFeedbackShape.Leaf),"Leaf mesh cache or budget");
        using(var writer=new StreamWriter(Output+"/blade.tsv")){
            foreach(var v in mesh.vertices)writer.WriteLine("v "+R(v.x)+" "+R(v.y)+" "+R(v.z));
            var ids=mesh.triangles;
            for(int i=0;i<ids.Length;i+=3)writer.WriteLine("f "+ids[i]+" "+ids[i+1]+" "+ids[i+2]);
        }
        var rows=new List<string>();
        foreach(int sign in new[]{-1,1})foreach(int mm in new[]{30,45})
        foreach(float ms in new[]{30f,33.333f,35f,35.29f,35.4f,40f,41.667f,50f}){
            var legacy=new TabletopGestureRules();var park=new TabletopGestureRules(true);
            int a=0,b=0;
            for(int i=0;i<=(mm==30?6:5);i++){
                var p=Vector3.right*(sign*i*mm*.001f);
                var g=TabletopHandSample.Create(i*ms*.001f,p,p+Vector3.up*.04f,p+Vector3.up*.04f+Vector3.right*.08f,p-Vector3.up*.02f,Vector4.one*.95f,Vector3.right,.08f).gesture;
                if(legacy.Step(g)==EditDimension.Rule)a++;
                if(park.Step(g)==EditDimension.Rule)b++;
            }
            rows.Add(sign+"\t"+mm+"\t"+R(ms)+"\t"+a+"\t"+b);
        }
        File.WriteAllLines(Output+"/boundary.tsv",rows);
    }
    static void Cast(EditDimension dimension){
        controller.ProcessHandSample(default,false);clock=0;eventCount=0;lighter=new TabletopGestureRules();trace=new List<TabletopHandSample>();traceIndex=0;nextSampleAt=Time.unscaledTime;expectedDimension=dimension;holdValid=false;
        void Feed(TabletopHandSample f)=>trace.Add(f);
        Feed(Frame(clock,"open"));
        Feed(Frame(clock+.02f,"open")); // First open releases selection/UI ownership; second seeds both recognizers.
        if(dimension==EditDimension.Appearance){for(int n=1;n<=8;n++)Feed(Frame(clock+n*.02f,"open",.02f));Feed(Frame(clock+.18f,"open"));}
        else if(dimension==EditDimension.Agency){for(int n=0;n<=32;n++){float a=n/32f*Mathf.PI*2;Feed(Frame(clock+.02f+n*.02f,"point",.08f,new Vector3(Mathf.Cos(a),Mathf.Sin(a),0)*.04f));}}
        else if(dimension==EditDimension.Rule){for(int n=1;n<=5;n++)Feed(Frame(clock+n*.03f,"open",.08f,Vector3.right*n*.045f));}
        else{
            fistBeganAt=-1;plannedFistSamples=Mathf.CeilToInt(TabletopGestureRules.FistMinimumSeconds/SampleCadenceSeconds)+1;
            Require(plannedFistSamples*TabletopGestureRules.MaximumSampleGapSeconds<TabletopGestureRules.FistMaximumSeconds,"Synthetic D cannot fit the current burst window");
            for(int n=0;n<plannedFistSamples;n++)Feed(Frame(clock+n*SampleCadenceSeconds,"fist",.02f));Feed(Frame(clock+plannedFistSamples*SampleCadenceSeconds,"open"));
        }
    }
    static bool FeedTimedHand(){
        if(trace!=null){
            if(Time.unscaledTime<nextSampleAt)return true;
            var f=trace[traceIndex++];f.gesture.time=Time.unscaledTime;nextSampleAt=Time.unscaledTime+SampleCadenceSeconds;
            if(expectedDimension==EditDimension.Deconstruction&&f.gesture.fist&&fistBeganAt<0)fistBeganAt=f.gesture.time;
            var expected=traceIndex==1?EditDimension.None:lighter.Step(f.gesture);var actual=controller.ProcessHandSample(f,true);
            if(expectedDimension==EditDimension.Rule){
                float dt=traceIndex==1?0:f.gesture.time-heldSample.gesture.time;
                float dx=traceIndex==1?0:f.gesture.palm.x-heldSample.gesture.palm.x;
                File.AppendAllText(Output+"/swipe.tsv",traceIndex+"\t"+R(dt)+"\t"+R(dx)+"\t"+expected+"\t"+actual+"\n");
                if(actual==EditDimension.Rule)Require(dt>0&&dx/dt>=StudySpec.SwipeSpeedThreshold,"Swipe speed below HCI");
            }
            Require(expected==actual,"Recognition diverged from lighter: sample="+traceIndex+" expected="+expected+" actual="+actual+" time="+f.gesture.time+" status="+controller.InteractionStatus);
            if(actual!=EditDimension.None){eventCount++;Require(actual==expectedDimension&&controller.LastMagicAccepted,"Wrong/rejected gesture: "+controller.InteractionStatus);}
            heldSample=f;holdValid=true;
            if(traceIndex==trace.Count){
                if(expectedDimension==EditDimension.Deconstruction){
                    float duration=f.gesture.time-fistBeganAt;
                    Require(fistBeganAt>=0&&duration>=TabletopGestureRules.FistMinimumSeconds&&duration<=TabletopGestureRules.FistMaximumSeconds,"Synthetic D missed existing production window");
                    File.AppendAllText(Output+"/gesture-timing.txt","D fist_seconds="+duration.ToString("R",System.Globalization.CultureInfo.InvariantCulture)+" samples="+plannedFistSamples+" events="+eventCount+"\n");
                }
                Require(eventCount==1,"Gesture was not exactly once: "+expectedDimension+" events="+eventCount);trace=null;next=EditorApplication.timeSinceStartup+settleSeconds;
            }
            return true;
        }
        if(holdValid){heldSample.gesture.time=Time.unscaledTime;Require(controller.ProcessHandSample(heldSample,true)==EditDimension.None,"Static hand repeated cast");}
        return false;
    }
    static void Capture(string name,bool closeFace=false){
        var ring=actor.visual.parent.Find("Selected virtual target highlight");
        Require(ring.gameObject.activeInHierarchy && ring.GetComponentsInChildren<LineRenderer>().Length==4,"Missing root arcs");
        File.AppendAllText(Output+"/ring.tsv",name+"\t"+R(ring.localEulerAngles.y)+"\n");
        File.AppendAllText(Output+"/render-state-samples.txt",name+" season="+R(actor.seasonTime)+" leaf_coverage="+R(Property("_LeafCoverage"))+" season_mix="+R(Property("_SeasonMix"))+" toon_mix="+R(Property("_ToonMix"))+" eye_min="+R(minimumEyeHeight)+" eye_max="+R(maximumEyeHeight)+"\n");
        if(!Willow)File.AppendAllText(Output+"/leaf-mask-groups.txt",name+" retained_mask_bins="+LeafMaskBins()+" total_mask_bins="+LeafMaskBins(false)+" retained_triangles="+LeafMaskTriangles()+" total_triangles="+LeafMaskTriangles(true)+" uniform_triangle_mask=true tint="+ColourProperty("_SeasonTint")+"\n");
        var camera=new GameObject("Synthetic tree review camera").AddComponent<Camera>();camera.orthographic=true;camera.orthographicSize=.38f;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=new Color(.16f,.18f,.20f);camera.nearClipPlane=.01f;
        // Isolated effect review only. CaptureMenu keeps the production camera and its UI.
        camera.cullingMask&=~LayerMask.GetMask("UI");
        var target=actor.ConfirmedBottomWorld+Vector3.up*.29f;camera.transform.position=target+new Vector3(0,.10f,-1.2f);camera.transform.LookAt(target);
        if(name.StartsWith("fall-")||name.StartsWith("spring-")||name=="summer-gust"){
            camera.orthographic=false;
            camera.fieldOfView=39;
            camera.aspect=1;

            target+=Vector3.right*.085f;
            camera.transform.position=target+new Vector3(.05f,.55f,-1.23f);
            camera.transform.LookAt(target);
        }
        if(closeFace){var focus=Willow?scarRenderer.transform:face;camera.orthographicSize=.025f;camera.transform.position=focus.position+focus.forward*.2f;camera.transform.LookAt(focus.position,focus.up);}
        if(name=="06-chest-detail"||name=="07-treasure-detail")ConfigureChestCamera(camera,actor.visual.Find("Reward chest"),name=="07-treasure-detail");
        var rt=new RenderTexture(800,800,24);var pixels=new Texture2D(800,800,TextureFormat.RGB24,false);var old=RenderTexture.active;
        try{camera.targetTexture=rt;camera.Render();RenderTexture.active=rt;pixels.ReadPixels(new Rect(0,0,800,800),0,0);pixels.Apply();File.WriteAllBytes(Output+"/"+name+".png",pixels.EncodeToPNG());}
        finally{RenderTexture.active=old;UnityEngine.Object.DestroyImmediate(camera.gameObject);UnityEngine.Object.DestroyImmediate(rt);UnityEngine.Object.DestroyImmediate(pixels);}
    }
    static void ConfigureChestCamera(Camera camera,Transform chest,bool upper){
        camera.orthographic=true;camera.aspect=1;camera.orthographicSize=.12f;camera.nearClipPlane=.01f;
        camera.transform.position=chest.position+(upper?new Vector3(.11f,.32f,-.16f):new Vector3(.15f,.14f,-.3f));
        camera.transform.LookAt(chest.position+Vector3.up*.045f);
    }
    [Serializable] class ChestCoinView {
        public string name;public Vector3 cameraOffset;public int visiblePixels,silhouettePixels;
        public int[] coinVisiblePixels,coinSilhouettePixels;
    }
    [Serializable] class ChestCoinEvidence {
        public int coinCount;public float minimumClosedLidClearance,minimumFloorClearance,minimumWallClearance,minimumOpenRimClearance;
        public bool stateRestored;public ChestCoinView[] views;
    }
    static void SaveWillowCoinRest(Transform chest)
    {
        willowCoins=chest.GetComponentsInChildren<MeshRenderer>(true).Where(r=>r.name=="Treasure coin").Select(r=>r.transform).ToArray();
        Require(willowCoins.Length==7&&willowCoins.All(c=>c.parent==chest),"Expected seven original coins inside the chest hierarchy");
        willowCoinRestPositions=willowCoins.Select(c=>c.localPosition).ToArray();
        willowCoinRestRotations=willowCoins.Select(c=>c.localRotation).ToArray();
    }
    static void RequireWillowCoinsRested()
    {
        for(int i=0;i<willowCoins.Length;i++)
            Require(Vector3.Distance(willowCoins[i].localPosition,willowCoinRestPositions[i])<.00001f
                &&Quaternion.Angle(willowCoins[i].localRotation,willowCoinRestRotations[i])<.01f,"Coin reveal did not return to its resting pose");
    }
    static int replyCount,measuredReply;
    static void SaveProbe(int step){
        measuredReply=replyCount;
        File.AppendAllText(Output+"/probes.tsv",step+" "+replyCount+" "+Time.frameCount+" "+R(Time.realtimeSinceStartup)+"\n");
    }
    static ChestCoinView frontView;
    static void MeasureChestCoins(Transform chest,bool upperView){
        var renderers=chest.GetComponentsInChildren<Renderer>();var coins=renderers.Where(r=>r.name=="Treasure coin").ToArray();Require(coins.Length==7,"Expected seven existing coin meshes");
        var transforms=chest.GetComponentsInChildren<Transform>();var layers=transforms.Select(t=>t.gameObject.layer).ToArray();
        Require(!UnityEngine.Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None).Any(r=>r.gameObject.layer==31&&!r.transform.IsChildOf(chest)),"Diagnostic layer already in use");
        var materials=renderers.Select(r=>r.sharedMaterials).ToArray();var enabled=renderers.Select(r=>r.enabled).ToArray();
        var propertyBlocks=renderers.Select(r=>{var block=new MaterialPropertyBlock();r.GetPropertyBlock(block);return block;}).ToArray();
        var materialBlocks=renderers.Select((r,i)=>Enumerable.Range(0,materials[i].Length).Select(k=>{var block=new MaterialPropertyBlock();r.GetPropertyBlock(block,k);return block;}).ToArray()).ToArray();
        var hadBlocks=renderers.Select(r=>r.HasPropertyBlock()).ToArray();
        Vector3[] Vertices(Renderer renderer){var mesh=renderer.GetComponent<MeshFilter>();Require(mesh&&mesh.sharedMesh,"Chest renderer has no mesh");return mesh.sharedMesh.vertices.Select(v=>chest.InverseTransformPoint(renderer.transform.TransformPoint(v))).ToArray();}
        Require(coins.Select(r=>r.transform).SequenceEqual(willowCoins),"Treasure changed coin instances");
        var coinPoints=coins.SelectMany((r,i)=>{
            var rest=Matrix4x4.TRS(willowCoinRestPositions[i],willowCoinRestRotations[i],r.transform.localScale);
            return r.GetComponent<MeshFilter>().sharedMesh.vertices.Select(rest.MultiplyPoint3x4);
        }).ToArray();
        var openedPoints=coins.SelectMany(Vertices).ToArray();
        var lid=chest.Find("Hinged lid");var lidPose=lid.localRotation;float underside;
        try{lid.localRotation=Quaternion.identity;underside=Vertices(lid.Find("Lid wood").GetComponent<Renderer>()).Min(v=>v.y);}finally{lid.localRotation=lidPose;}
        float floor=Vertices(chest.Find("Chest floor").GetComponent<Renderer>()).Max(v=>v.y);
        float innerX=renderers.Where(r=>r.name=="Side wall").SelectMany(Vertices).Min(v=>Mathf.Abs(v.x));
        float innerZ=renderers.Where(r=>r.name=="Front/back wall").SelectMany(Vertices).Min(v=>Mathf.Abs(v.z));
        float rim=renderers.Where(r=>r.name=="Side wall"||r.name=="Front/back wall").SelectMany(Vertices).Max(v=>v.y);
        var report=new ChestCoinEvidence{coinCount=coins.Length,minimumClosedLidClearance=underside-coinPoints.Max(v=>v.y),minimumFloorClearance=coinPoints.Min(v=>v.y)-floor,minimumWallClearance=Mathf.Min(innerX-coinPoints.Max(v=>Mathf.Abs(v.x)),innerZ-coinPoints.Max(v=>Mathf.Abs(v.z))),minimumOpenRimClearance=openedPoints.Min(v=>v.y)-rim};
        Require(report.minimumClosedLidClearance>.001f&&report.minimumFloorClearance>=-.0001f&&report.minimumWallClearance>0,"Coin meshes penetrate closed chest");
        Require(report.minimumOpenRimClearance>.001f,"Displayed coins did not clear the chest rim");
        Camera camera=null;Material white=null,black=null;RenderTexture rt=null;Texture2D pixels=null;var old=RenderTexture.active;bool fog=RenderSettings.fog;
        try{
            var shader=Shader.Find("Universal Render Pipeline/Unlit");Require(shader,"URP diagnostic shader missing");
            white=new Material(shader);white.SetColor("_BaseColor",Color.white);black=new Material(shader);black.SetColor("_BaseColor",Color.black);
            camera=new GameObject("Temporary chest self-occlusion camera").AddComponent<Camera>();camera.cullingMask=1<<31;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.black;
            rt=new RenderTexture(800,800,24);pixels=new Texture2D(800,800,TextureFormat.RGBA32,false);camera.targetTexture=rt;RenderSettings.fog=false;
            foreach(var transform in transforms)transform.gameObject.layer=31;
            void Paint(Renderer only,bool silhouette){
                for(int i=0;i<renderers.Length;i++){var renderer=renderers[i];bool coin=coins.Contains(renderer);renderer.enabled=enabled[i]&&(!silhouette||coin);var material=coin&&(only==null||renderer==only)?white:black;renderer.sharedMaterials=Enumerable.Repeat(material,materials[i].Length).ToArray();renderer.SetPropertyBlock(null);for(int k=0;k<materials[i].Length;k++)renderer.SetPropertyBlock(null,k);}
            }
            int Render(string file=null){
                camera.Render();RenderTexture.active=rt;pixels.ReadPixels(new Rect(0,0,800,800),0,0);pixels.Apply();var data=pixels.GetRawTextureData<Color32>();int count=0;
                for(int i=0;i<data.Length;i++)if(data[i].r>224&&data[i].g>224&&data[i].b>224)count++;
                if(file!=null)File.WriteAllBytes(Output+"/"+file+".png",pixels.EncodeToPNG());return count;
            }
            var views=new List<ChestCoinView>();
            foreach(bool upper in new[]{upperView}){
                ConfigureChestCamera(camera,chest,upper);var view=new ChestCoinView{name=upper?"upper":"front",cameraOffset=camera.transform.position-chest.position,coinVisiblePixels=new int[coins.Length],coinSilhouettePixels=new int[coins.Length]};
                Paint(null,false);view.visiblePixels=Render(view.name+"-coin-visible");Paint(null,true);view.silhouettePixels=Render(view.name+"-coin-silhouette");Require(view.silhouettePixels>0,"Coins absent from diagnostic camera");
                for(int i=0;i<coins.Length;i++){
                    Paint(coins[i],false);view.coinVisiblePixels[i]=Render();
                    Paint(coins[i],true);view.coinSilhouettePixels[i]=Render();
                    Require(view.coinSilhouettePixels[i]>0,"Coin outside diagnostic view: "+i);
                    Require(view.coinVisiblePixels[i]>view.coinSilhouettePixels[i]*.55f,view.name+" coin is obscured: "+i);
                }
                views.Add(view);
            }
            if(!upperView)frontView=views.Single();
            report.views=upperView?new[]{frontView,views.Single()}:views.ToArray();
        }finally{
            for(int i=0;i<renderers.Length;i++){renderers[i].sharedMaterials=materials[i];renderers[i].enabled=enabled[i];renderers[i].SetPropertyBlock(propertyBlocks[i].isEmpty?null:propertyBlocks[i]);for(int k=0;k<materials[i].Length;k++)renderers[i].SetPropertyBlock(materialBlocks[i][k].isEmpty?null:materialBlocks[i][k],k);}
            for(int i=0;i<transforms.Length;i++)transforms[i].gameObject.layer=layers[i];RenderSettings.fog=fog;RenderTexture.active=old;
            if(camera)UnityEngine.Object.DestroyImmediate(camera.gameObject);if(rt)UnityEngine.Object.DestroyImmediate(rt);if(pixels)UnityEngine.Object.DestroyImmediate(pixels);if(white)UnityEngine.Object.DestroyImmediate(white);if(black)UnityEngine.Object.DestroyImmediate(black);
        }
        report.stateRestored=renderers.Select((r,i)=>r.enabled==enabled[i]&&r.sharedMaterials.SequenceEqual(materials[i])&&r.HasPropertyBlock()==hadBlocks[i]).All(v=>v)&&transforms.Select((t,i)=>t.gameObject.layer==layers[i]).All(v=>v)&&lid.localRotation==lidPose;
        Require(report.stateRestored,"Chest diagnostic left state changed");File.WriteAllText(Output+"/chest-coins.json",JsonUtility.ToJson(report,true)+"\n");
    }
    static bool requestedTree;
    static double entryStarted=-1;
    static bool EnterTree(){
        if(entryStarted<0)entryStarted=EditorApplication.timeSinceStartup;
        Require(EditorApplication.timeSinceStartup-entryStarted<12,"Bridge Tree button did not route");
        var scene=SceneManager.GetActiveScene();
        if(!requestedTree){
            Require(scene.path=="Assets/Scenes/BridgeStereoFusion.unity","Unexpected entry scene");
            var ui=UnityEngine.Object.FindFirstObjectByType<ParkSharedInterface>();
            var tree=UnityEngine.Object.FindObjectsByType<Button>(FindObjectsInactive.Exclude,FindObjectsSortMode.None)
                .SingleOrDefault(b=>b.name=="Tree");
            if(!tree||!ui)return false;
            Require(!ui.controller && tree.IsInteractable() && tree.gameObject.scene==scene &&
                UnityEngine.Object.FindFirstObjectByType<StereoYoloLocator>(),"Bridge locator/menu missing");
            requestedTree=true;
            File.WriteAllText(Output+"/route.txt",scene.path+" locator and Tree button active\n");
            tree.onClick.Invoke();
            return false;
        }
        if(scene.path!="Assets/Scenes/ParkTree.unity")return false;
        var park=UnityEngine.Object.FindFirstObjectByType<ParkController>();
        var sharedUI=UnityEngine.Object.FindFirstObjectByType<ParkSharedInterface>();
        if(!park||!sharedUI||sharedUI.controller!=park)return false;
        var rx=park.receiver as ParkStereoReceiver;
        Require(park.gameObject.scene==scene && park.Profile=="tree" && !park.simulation &&
            !sharedUI.replayMode && rx && rx.enabled && !rx.discoveryMode && rx.controller==park &&
            rx.sender && rx.transport && rx.sender.FlipVerticallyBeforeEncode,"Tree route wiring changed");
        File.AppendAllText(Output+"/route.txt",scene.path+" tree profile, sender, transport, receiver and UI bound before live inference\n");
        return true;
    }
    static bool menuWarmed,reclaimed;
    static double gateStart=-1;
    [System.Runtime.InteropServices.DllImport("psapi.dll")]
    static extern bool EmptyWorkingSet(IntPtr handle);
    static bool ReadyForBridge(){
        string folder=Environment.GetEnvironmentVariable("MITI_START_GATE");
        Require(Application.isBatchMode && Directory.Exists(folder),"Missing isolated gate");
        if(gateStart<0){
            gateStart=EditorApplication.timeSinceStartup;
            GC.Collect();
            using(var editor=System.Diagnostics.Process.GetCurrentProcess()){
                bool trimmed=EmptyWorkingSet(editor.Handle);
                File.WriteAllText(Path.Combine(folder,"play-ready.txt"),editor.Id+" trimmed="+trimmed);
            }
        }
        if(!reclaimed && EditorApplication.timeSinceStartup-gateStart>3 && !File.Exists(Path.Combine(folder,"service-ready.txt"))){
            reclaimed=true;
            using(var editor=System.Diagnostics.Process.GetCurrentProcess()){
                File.WriteAllText(Path.Combine(folder,"settled.txt"),editor.Id+" trimmed="+EmptyWorkingSet(editor.Handle));
            }
        }
        Require(!File.Exists(Path.Combine(folder,"stop.txt")) && EditorApplication.timeSinceStartup-gateStart<35,"Service RAM or startup guard");
        return File.Exists(Path.Combine(folder,"service-ready.txt"));
    }
    static void Tick(){
        if(!SessionState.GetBool(Key,false))return;
        if(!EditorApplication.isPlaying){if(SessionState.GetBool(Key+".Done",false)&&!EditorApplication.isPlayingOrWillChangePlaymode){SessionState.SetBool(Key,false);EditorApplication.Exit(0);}return;}
        try{
            if(phase==0){if(!ReadyForBridge())return;if(!Miti360TreeHciReplay.Connecting && !EnterTree())return;if(!Miti360TreeHciReplay.Ready())return;started=EditorApplication.timeSinceStartup;new GameObject("Synthetic hand frame driver").AddComponent<HciSeasonTreeHandPump>().sample=Pump;Later(1);return;}
            Require(errors==0,"Runtime error");Require(EditorApplication.timeSinceStartup-started<100,"Timeout");if(trace!=null)return;RecordGust();if(EditorApplication.timeSinceStartup<next)return;
            if(phase==1){
                controller=UnityEngine.Object.FindFirstObjectByType<ParkController>();Require(controller,"Saved ParkTree absent");
                if(Live && !initialTrack){
                    // Pay first camera, glyph rendering and PNG costs before starting the tracked stream.
                    if(!menuWarmed){Boundary();CaptureMenu(true);menuWarmed=true;Later(1,.1);return;}
                    anchor=Miti360TreeHciReplay.Begin(controller);initialTrack=true;Later(1,.025);return;}
                if(Live&&!checkingLoss){ValidateLiveSelection();Later(1,.05);return;}
                if(Live)RecoverLiveSelection();else{controller.simulation=true;controller.SpawnVirtual();Require(controller.SetVirtualTreeMode(Willow),"Tree mode unavailable");actor=controller.selected;}
                Require(actor.ConfirmOrientation(0)&&actor.FitRepresentation(actor.transform.position,actor.transform.position+Vector3.up*.6f,true),"Synthetic fit failed");
                fit=actor.transform.Find("Manual fit - separate from tracking and animation");fitPosition=fit.localPosition;fitScale=fit.localScale;anchor=actor.transform.position;
                leaves=actor.GetComponentsInChildren<Renderer>(true).Single(r=>r.enabled&&r.sharedMaterial&&r.sharedMaterial.shader.name=="MagicMR/NaturalTreeLeaves");
                var canopy=Resources.Load<WillowCanopyData>("MagicMR/NaturalModels/WillowCanopy");
                Require(canopy&&((SkinnedMeshRenderer)leaves).sharedMesh==(Willow?canopy.leaves:actor.GetComponentsInChildren<SkinnedMeshRenderer>().Single(s=>s.name=="Leaves").sharedMesh),"Chosen experience uses the wrong canopy");
                Require(actor.GetComponentsInChildren<SkinnedMeshRenderer>().Count(s=>s.enabled)==2,"Both canopy variants rendered together");
                face=actor.GetComponentsInChildren<Transform>(true).Single(t=>t.name=="Eyes");branches=actor.GetComponentsInChildren<Transform>(true).Where(t=>t.name.StartsWith("Branch_")).OrderBy(t=>t.name).ToArray();rest=branches.Select(t=>t.localRotation).ToArray();
                scarRenderer=actor.GetComponentsInChildren<Renderer>(true).Single(r=>r.sharedMaterial&&r.sharedMaterial.shader.name=="MagicMR/NaturalBarkMark");trunkRenderer=actor.GetComponentsInChildren<Renderer>().Single(r=>r.name=="Trunk");trunkMatrix=trunkRenderer.localToWorldMatrix;
                Require(!face.gameObject.activeInHierarchy,"Face visible before B");Require(!ShaderUtil.ShaderHasError(leaves.sharedMaterial.shader)&&!ShaderUtil.ShaderHasError(scarRenderer.sharedMaterial.shader),"Tree shader error");Later(2);return;
            }
            if(Live&&!menuCaptured){if(!Miti360TreeHciReplay.Fresh)return;Require(TreeButton("Natural tree").gameObject.activeInHierarchy&&TreeButton("Fantasy tree").gameObject.activeInHierarchy&&TreeButton("Natural tree").interactable&&TreeButton("Fantasy tree").interactable&&!TreeButton("Test awaken").gameObject.activeInHierarchy,"Live shared mode buttons hidden or virtual test exposed");Require(TreeButton(Willow?"Fantasy tree":"Natural tree").GetComponentInChildren<Text>().color==Color.cyan,"Chosen experience not highlighted");CheckFocus(true);CaptureMenu();menuCaptured=true;Later(2,.35);return;}
            if(Willow){TickWillow();return;}
            if(phase==2){springCoverage=Property("_LeafCoverage");springTint=ColourProperty("_SeasonTint");springMaskBins=LeafMaskBins();allMaskBins=LeafMaskBins(false);Require(springCoverage>.3f&&springCoverage<.6f&&springMaskBins>=allMaskBins*.25f&&springMaskBins<=allMaskBins*.7f,"Spring is not a sparse whole-leaf canopy");Capture("00-natural-spring");Later(21,.33);}
            else if(phase==21){CaptureMainTree("spring");Later(22,.33);}
            else if(phase==22){Cast(EditDimension.Appearance);Later(3);}
            else if(phase==3){Capture("01-anime-spring");Require(Property("_ToonMix")>.99f&&Mathf.Abs(actor.seasonTime)<.001f,"A changed season or lacks anime shading: toon="+Property("_ToonMix")+" season="+actor.seasonTime+" fantasy="+actor.magicTree+" feedback="+actor.Feedback+" busy="+actor.Busy);Cast(EditDimension.Agency);Later(4);}
            else if(phase==4){Require(face.gameObject.activeInHierarchy&&face.GetComponentsInChildren<Renderer>().Length==5,"B face incomplete");Capture("02-awake");Capture("08-face-detail",true);Cast(EditDimension.Rule);Later(5,2);}
            else if(phase==5){Require(Mathf.Abs(actor.seasonTime-.25f)<.001f,"C did not select summer");Require(Property("_LeafCoverage")>.99f&&Property("_SeasonMix")<.001f&&LeafMaskBins()==allMaskBins&&LeafMaskBins()>springMaskBins,"Summer did not restore complete original foliage");Capture("03-summer");Cast(EditDimension.Deconstruction);Later(51,.95);}
            else if(phase==51){RecordFoliage("summer-gust");Later(52,2.1);}
            else if(phase==52){Require(controller.Dispatch(ParkAction.Undo,anchor,true),"Summer undo failed");Cast(EditDimension.Rule);Later(6,2);}
            else if(phase==6){Require(Mathf.Abs(actor.seasonTime-.5f)<.001f&&Property("_SeasonMix")>.9f,"C did not select autumn");Capture("04-autumn");Cast(EditDimension.Deconstruction);Later(7,.65);}
            else if(phase==7){
                Require(!actor.visual.Find("Reward chest").gameObject.activeInHierarchy,"Season D opened fantasy chest");
                if(!gustSampled){
                    Require(branches.Where((t,i)=>Quaternion.Angle(t.localRotation,rest[i])>.1f).Any(),"D did not move branches");
                    gustSampled=true;gustSampleTime=Time.unscaledTime;gustBranchRotations=branches.Select(b=>b.localRotation).ToArray();
                    var flags=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance;
                    gustPool=(List<Transform>)typeof(ParkActor).GetField("pool",flags).GetValue(actor);
                    Require(gustPool.Count==32,"Wind pool size is not bounded");gustPositions=gustPool.Select(p=>p.position).ToArray();gustActive=gustPool.Select(p=>p.gameObject.activeSelf).ToArray();
                    Require(gustActive.Any(a=>a),"Wind has no visible leaf particles");Capture("05-autumn-gust");Later(7,.2);return;
                }
                int movingBranches=0,movingLeaves=0;float maxAngle=0,maxDistance=0;
                for(int i=0;i<branches.Length;i++){float angle=Quaternion.Angle(gustBranchRotations[i],branches[i].localRotation);if(angle>.01f)movingBranches++;maxAngle=Mathf.Max(maxAngle,angle);}
                for(int i=0;i<gustPool.Count;i++)if(gustActive[i]&&gustPool[i].gameObject.activeSelf){float distance=Vector3.Distance(gustPositions[i],gustPool[i].position);if(distance>.0001f)movingLeaves++;maxDistance=Mathf.Max(maxDistance,distance);}
                Require(movingBranches>0&&movingLeaves>0,"Gust flags changed but branches/leaves did not move between samples");
                File.AppendAllText(Output+"/gust-motion.txt","time0="+R(gustSampleTime)+" time1="+R(Time.unscaledTime)+" moving_branches="+movingBranches+" sampled_branches="+branches.Length+" max_angle="+R(maxAngle)+" moving_leaves="+movingLeaves+" active_before="+gustActive.Count(a=>a)+" active_after="+gustPool.Count(p=>p.gameObject.activeSelf)+" pool="+gustPool.Count+" max_distance="+R(maxDistance)+"\n");
                Capture("05-autumn-gust-motion");Later(8,3);
            }
            else if(phase==8){Require(gustPool.All(p=>!p.gameObject.activeSelf),"Leaves did not expire");Require(branches.Select((t,i)=>Quaternion.Angle(t.localRotation,rest[i])).Max()<.01f,"Bounded gust did not settle");Require(controller.Dispatch(ParkAction.Undo,anchor,true),"Undo D failed");Cast(EditDimension.Rule);Later(9,2);}
            else if(phase==9){Require(Mathf.Abs(actor.seasonTime-.75f)<.001f&&Property("_LeafCoverage")<.03f,"Winter canopy did not shed");Capture("06-winter");Cast(EditDimension.Deconstruction);Later(90,.75);}
            else if(phase==90){
                Require(gustPool.All(p=>!p.gameObject.activeSelf),"Winter gust emitted leaves");
                Require(branches.Where((b,i)=>Quaternion.Angle(b.localRotation,rest[i])>.01f).Any(),"No winter branch motion");
                File.WriteAllText(Output+"/winter-gust.txt","Winter D: branch motion, zero active leaves, 32 pool entries.\n");
                Capture("winter-gust");Later(91,2.5);
            }
            else if(phase==91){
                Require(gustPool.All(p=>!p.gameObject.activeSelf)&&branches.Select((b,i)=>Quaternion.Angle(b.localRotation,rest[i])).Max()<.01f,"Winter gust failed to settle");
                Require(controller.Dispatch(ParkAction.Undo,anchor,true),"Undo winter D failed");
                Cast(EditDimension.Rule);Later(10,2);
            }
            else if(phase==10){Require(Mathf.Abs(actor.seasonTime-1)<.001f&&Mathf.Abs(Property("_LeafCoverage")-springCoverage)<.001f&&LeafMaskBins()==springMaskBins&&Vector4.Distance(ColourProperty("_SeasonTint"),springTint)<.001f,"Spring recovery failed");CheckSpringWrap();Capture("07-return-spring");Cast(EditDimension.Deconstruction);Later(101,.58);}
            else if(phase==101){RecordFoliage("spring-first");Later(102,.42);}
            else if(phase==102){RecordFoliage("spring-mid");Later(103,.42);}
            else if(phase==103){RecordFoliage("spring-late");Later(104,1.5);}
            else if(phase==104){
                Require(gustPool.All(p=>!p.gameObject.activeSelf),"Spring gust did not expire");
                Require(controller.Dispatch(ParkAction.Undo,anchor,true),"Spring undo failed");
                Cast(EditDimension.Appearance);Later(11);
            }
            else if(phase==11){Require(Property("_ToonMix")<.001f&&actor.seasonTime==1,"A toggle changed season");Require(actor.transform.position==anchor&&fit.localPosition==fitPosition&&fit.localScale==fitScale&&actor.sizeConfirmed,"Effects changed placement");Require(controller.DispatchDimension(EditDimension.Agency,anchor,true),"Interruption setup failed");controller.Dispatch(ParkAction.Reset,anchor,true);holdValid=false;Later(12);}
            else if(phase==12){
                Require(!actor.Busy&&!face.gameObject.activeInHierarchy&&actor.seasonTime==0&&Property("_ToonMix")<.001f,"Mid-action reset leaked effects");
                Require(minimumEyeHeight<maximumEyeHeight*.5f,"B eyes did not blink");
                File.WriteAllText(Output+"/result.txt","PASS: saved ParkTree natural mode, synthetic joint traces through production ProcessHandSample match lighter exactly once; A reversible anime canopy without season change; B five-renderer face with measured blink; C summer/autumn/winter/spring including leaf shedding/recovery; D bounded gust with no fantasy chest; Undo; fit/anchor stable; interrupted Reset. Actual PNG list and timing/motion receipts retained; no physical camera/XR/PICO or Android acceptance.\n");FinishLiveEvidence();SessionState.SetBool(Key+".Done",true);EditorApplication.ExitPlaymode();
            }
        }catch(Exception e){Fail(e);}
    }
    static void CaptureMainTree(string label)
    {
        CheckFocus(true);
        var camera=Camera.main;
        var old=camera.targetTexture;
        var active=RenderTexture.active;
        var rt=RenderTexture.GetTemporary(1024,1024,24);
        var pixels=new Texture2D(1024,1024,TextureFormat.RGBA32,false);
        try{
            camera.targetTexture=rt;
            camera.aspect=1;
            var menu=TreeButton("Natural tree").transform.parent as RectTransform;
            var corners=new Vector3[4];
            menu.GetWorldCorners(corners);
            var box=corners.Select(p=>camera.WorldToViewportPoint(p)).ToArray();
            var controls=menu.GetComponentsInChildren<Button>();
            Require(controls.Length==19 && box[0].x>.01f && box[0].y>.01f && box[2].y<.99f,"Tree panel clips viewport or missing control");
            int probes=0;
            foreach(var button in controls){
                var rect=(RectTransform)button.transform;
                Require(rect.sizeDelta==new Vector2(140,55),"Button size changed");
                foreach(float x in new[]{-65f,0f,65f})foreach(float y in new[]{-24f,0f,24f}){
                    var point=rect.TransformPoint(new Vector3(x,y,0));
                    var viewport=camera.WorldToViewportPoint(point);
                    Require(viewport.x>.01f&&viewport.x<.99f&&viewport.y>.01f&&viewport.y<.99f&&viewport.z>0,"Offscreen "+button.name);
                    var ray=new Ray(camera.transform.position,point-camera.transform.position);
                    foreach(var other in controls)
                        Require(ParkSharedInterface.TryButtonRayHit((RectTransform)other.transform,ray,out _)==(other==button),"Ambiguous button ray "+button.name);
                    probes++;
                }
            }
            var ring=actor.visual.parent.Find("Selected virtual target highlight");
            var arc=ring.GetComponentInChildren<LineRenderer>();
            float radius=arc.GetPosition(0).magnitude+arc.endWidth*.5f;
            float minX=1;
            for(int i=0;i<360;i++){
                float angle=i*Mathf.Deg2Rad;
                minX=Mathf.Min(minX,camera.WorldToViewportPoint(ring.TransformPoint(radius*new Vector3(Mathf.Cos(angle),0,Mathf.Sin(angle)))).x);
            }
            float gap=1024*(minX-box[2].x);
            File.AppendAllText(Output+"/rays.tsv",label+" "+controls.Length+" "+probes+" "+R(box[0].x)+" "+R(box[2].x)+" "+R(gap)+"\n");
            Require(gap>3,"Selection overlaps menu "+gap);
            var foot=camera.WorldToViewportPoint(actor.ConfirmedBottomWorld);
            var crown=camera.WorldToViewportPoint(actor.ConfirmedBottomWorld+Vector3.up*.6f);
            float fill=Property("_WillowNightFill");
            Require(foot.z>0 && crown.z>0 && menu.gameObject.activeInHierarchy,"Missing tree or menu");
            Require(Mathf.Abs(fill-(label=="dark"?1:0))<.001f,"Unexpected canopy fill");
            File.AppendAllText(Output+"/projection.txt",FormattableString.Invariant(
                $"{label} fov={camera.fieldOfView:F2} fill={fill:F2} foot={foot:F4} crown={crown:F4} menuMin={box[0]:F4} menuMax={box[2]:F4}\n"));
            camera.Render();
            RenderTexture.active=rt;
            pixels.ReadPixels(new Rect(0,0,1024,1024),0,0);
            pixels.Apply();
            File.WriteAllBytes(Output+"/main-"+label+".png",pixels.EncodeToPNG());
        }finally{
            camera.targetTexture=old;
            camera.ResetAspect();
            RenderTexture.active=active;
            RenderTexture.ReleaseTemporary(rt);
            UnityEngine.Object.DestroyImmediate(pixels);
        }
    }
    static void TickWillow(){
        var chest=actor.visual.Find("Reward chest");var block=new MaterialPropertyBlock();leaves.GetPropertyBlock(block);
        if(phase==2){SaveWillowCoinRest(chest);Require(!controller.DispatchDimension(EditDimension.Deconstruction,anchor,true),"D accepted before scar reveal");Capture("00-natural");CaptureMainTree("natural");Cast(EditDimension.Appearance);Later(3);}
        else if(phase==3){Require(block.GetColor("_BaseColor").r<.6f&&actor.seasonTime==0,"A did not darken or changed season");Capture("01-dark");CaptureMainTree("dark");Cast(EditDimension.Agency);Later(4,.75);}
        else if(phase==4){Require(branches.Where((t,i)=>Quaternion.Angle(t.localRotation,rest[i])>2).Any(),"B did not lash branches");Require(!scarRenderer.gameObject.activeInHierarchy&&!face.gameObject.activeInHierarchy,"B showed C scar or natural-tree face");Capture("02-lash");willowLashRotations=branches.Select(t=>t.localRotation).ToArray();willowLashTime=Time.unscaledTime;Later(41,.22);}
        else if(phase==41){
            float elapsed=Time.unscaledTime-willowLashTime;
            float movement=branches.Select((t,i)=>Quaternion.Angle(t.localRotation,willowLashRotations[i])).Max();
            Require(elapsed>.15f&&movement>.01f,"B successive native frames did not move");
            Capture("02-lash-motion");
            File.WriteAllText(Output+"/willow-motion.txt","B sample_seconds="+R(elapsed)+" max_branch_delta_degrees="+R(movement)+" branch_count="+branches.Length+"\n");
            Later(5,2.5);
        }
        else if(phase==5){Require(branches.Select((t,i)=>Quaternion.Angle(t.localRotation,rest[i])).Max()<.01f,"B did not recover");Cast(EditDimension.Rule);Later(6,1.8);}
        else if(phase==6){Require(scarRenderer.gameObject.activeInHierarchy&&maxBreath-minBreath>.5f,"C scar did not breathe");File.AppendAllText(Output+"/willow-motion.txt","C breath_min="+R(minBreath)+" breath_max="+R(maxBreath)+"\n");Capture("03-breathing-scar");Capture("04-scar-detail",true);Cast(EditDimension.Deconstruction);Later(7,1.5);}
        else if(phase==7){Require(chest.gameObject.activeInHierarchy&&Quaternion.Angle(chest.Find("Hinged lid").localRotation,Quaternion.identity)>100&&!scarRenderer.gameObject.activeInHierarchy,"D did not seal/open chest");Capture("05-sealed");SaveProbe(7);Later(71,.25);}
        else if(phase==71){if(replyCount-measuredReply<3||!Miti360TreeHciReplay.Fresh)return;MeasureChestCoins(chest,false);SaveProbe(71);Later(73,.18);}
        else if(phase==73){if(replyCount-measuredReply<3||!Miti360TreeHciReplay.Fresh)return;MeasureChestCoins(chest,true);SaveProbe(73);Later(72,.18);}
        else if(phase==72){if(replyCount-measuredReply<3||!Miti360TreeHciReplay.Fresh)return;SaveProbe(72);Capture("06-chest-detail");Capture("07-treasure-detail");Require(controller.Dispatch(ParkAction.Undo,anchor,true),"Undo seal rejected");Later(8);}
        else if(phase==8){Require(!chest.gameObject.activeInHierarchy&&scarRenderer.gameObject.activeInHierarchy,"Undo did not restore breathing scar");RequireWillowCoinsRested();Cast(EditDimension.Appearance);Later(9);}
        else if(phase==9){Require(block.GetColor("_BaseColor").r>.99f&&actor.seasonTime==0,"A did not restore natural style");Require(trunkRenderer.localToWorldMatrix==trunkMatrix&&actor.transform.position==anchor&&fit.localPosition==fitPosition&&fit.localScale==fitScale,"Willow moved fitted trunk or anchor");controller.Dispatch(ParkAction.Reset,anchor,true);holdValid=false;Later(10);}
        else if(phase==10){Require(!actor.Busy&&!chest.gameObject.activeInHierarchy&&!scarRenderer.gameObject.activeInHierarchy&&Quaternion.Angle(chest.Find("Hinged lid").localRotation,Quaternion.identity)<.01f,"Reset leaked willow effects");RequireWillowCoinsRested();File.WriteAllText(Output+"/result.txt","PASS: actual ParkTree fantasy variant; synthetic production hand traces match lighter exactly once. A dark/natural without season change; B bounded branch lash, successive rendered motion and recovery; C measured bark luminance breathing; D scar prerequisite, seal and hinged chest; Undo restores C; Reset closes chest; fitted trunk and anchor unchanged before full Reset. Seven lifted coins visible in front and upper masks, with separate selection menu when enabled. Authored narrow-leaf/drooping-frond willow canopy on the existing fixed trunk; final art and real YOLO/XR/PICO/Android acceptance remain pending.\n");FinishLiveEvidence();SessionState.SetBool(Key+".Done",true);EditorApplication.ExitPlaymode();}
    }
}

// Sample on game frames before ParkController.Update, like Dynamic XR updates.
// EditorApplication.update is not synchronized with the player's stale-sample guard.
[DefaultExecutionOrder(-32000)]
public sealed class HciSeasonTreeHandPump:MonoBehaviour {
    public Action sample;
    void Update(){sample?.Invoke();}
}

