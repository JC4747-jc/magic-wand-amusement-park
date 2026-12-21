using System;
using System.Reflection;
using MagicMR;
using Perception;
using UnityEngine;
using Mode = Perception.CollageSession.Mode;
using Object = UnityEngine.Object;

public static class CollageChecks
{
    const BindingFlags Private = BindingFlags.NonPublic | BindingFlags.Instance;
    static void Require(bool ok, string scenario)
    {
        if (!ok) throw new Exception("Collage / " + scenario);
    }

    public static void Run()
    {
        CheckSwitching();
        CheckIntegration();
        Debug.Log("COLLAGE_MAIN_CHECKS_PASS");
    }

    static void CheckSwitching()
    {
        var state=new CollageSession();
        var gesture=new VictoryGesture();
        int fired=0;
        void V(int frame)
        {
            if (!gesture.Step(frame*.025f,.94f,.96f,.43f,.42f,.07f)) return;
            Require(state.Cycle(),"cycle rejected");
            fired++;
        }
        Require(!VictoryGesture.Matches(.95f,.52f,.44f,.45f,.07f) &&
            !VictoryGesture.Matches(.95f,.96f,.44f,.45f,.02f),"point or pinch treated as V");
        for(int i=0;i<14;i++) V(i);
        Require(!state.Active && !state.Dismiss(),"premature activation");
        for(int i=14;i<50;i++) V(i);
        Require(state.Current==Mode.Print && fired==1,"hold must print once");
        state.Tick(1,false);
        Require(state.Sequence.Progress==0,"stale mask started peel");
        state.Tick(2,true);
        Require(state.Sequence.Progress==1 && state.Mix==0 && state.Clock==0,"fixed plate");
        gesture.Step(1.25f,.94f,.95f,.96f,.94f,.08f);
        for(int n=51;n<80;n++) V(n);
        Require(fired==2 && state.Current==Mode.Remix,"second V must switch to remix");
        state.Tick(.16f,true);
        Require(state.Mix>0 && state.Mix<1 && state.Sequence.Progress==1,"switch peeled the sheet");
        state.Tick(2,true);
        float before=state.Clock;
        state.Tick(1,false);
        Require(state.Clock==before && state.Mix==1,"clock advanced while obscured");
        gesture.Step(2,.96f,.94f,.95f,.97f,.08f);
        for(int n=81;n<110;n++) V(n);
        state.Tick(2,true);
        Require(fired==3 && state.Current==Mode.Print && state.Clock==before && state.Mix==0,"third V must restore print");
        Require(state.Dismiss() && !state.Cycle() && !state.Dismiss(),"peel protection");
        state.Tick(.61f,false);
        Require(!state.Active && state.Clock==0 && state.Cycle() && state.Current==Mode.Print,"recast after peel");
        state.Cycle();
        state.Tick(2,true);
        Require(state.Dismiss(),"dismiss during remix");
        state.Tick(.61f,true);
        Require(!state.Active && state.Sequence.Progress==0,"remix still visible");
    }

    static void CheckIntegration()
    {
        var owner=new GameObject("Test / stereo");
        owner.SetActive(false);
        var caster=new GameObject("Test / collage caster");
        var body=GameObject.CreatePrimitive(PrimitiveType.Cube);
        var effect=caster.AddComponent<CollageSpell>();
        try
        {
            var stereo=owner.AddComponent<StereoYoloLocator>();
            var capture=owner.AddComponent<PicoStereoCapture>();
            var manager=owner.AddComponent<GestureManager>();
            void Set(object obj,string name,object value) =>
                obj.GetType().GetField(name,Private).SetValue(obj,value);
            bool Apply()=>(bool)typeof(CollageSpell).GetMethod("Apply",Private).Invoke(effect,null);
            RiotDemoBuild.ConfigureCollage(effect);
            Set(effect,"manager",manager);
            Set(effect,"stereo",stereo);
            Set(effect,"capture",capture);
            Set(stereo,"collage",effect);
            Set(stereo,"tracking",true);
            Set(stereo,"renderers",new Renderer[]{body.GetComponent<Renderer>()});
            stereo.lighter=body.transform;
            var anchor=(TabletopTargetLock)typeof(StereoYoloLocator).GetField("tabletopLock",Private).GetValue(stereo);
            for(int n=0;n<5;n++) anchor.Observe(Vector3.one,n*.2f);
            new GameObject("AgencyEyes").transform.SetParent(body.transform,false);
            var editor=body.AddComponent<RealityEditor>();
            if(!Application.isPlaying) typeof(RealityEditor).GetMethod("Awake",Private).Invoke(editor,null);
            body.transform.position=new Vector3(.21f,.55f,.41f);
            var position=body.transform.position;
            editor.TriggerScale();
            PicoStereoCapture.PairReader other=(a,b,c,d,e,f)=>{};
            capture.ReadPair=other;
            Require(stereo.CanSummon && !Apply(),"cast before summon");
            Set(stereo,"summoned",true);
            manager.IceActive=true;
            Require(!Apply(),"overlapped ice");
            manager.IceActive=false;
            manager.VoxelActive=true;
            Require(!Apply(),"overlapped pixels");
            manager.VoxelActive=false;
            Require(Apply() && effect.Active && manager.CollageActive &&
                manager.CurrentSpell==SpellKind.Collage && !manager.CanStartTabletopSpell,"activation");
            Require(body.transform.position==position && body.transform.localScale==Vector3.one &&
                editor.ActiveDimension==EditDimension.None,"previous transform not cleared in place");
            Require(Apply() && Apply() && capture.ReadPair.GetInvocationList().Length==2,"duplicate camera readers");
            Require(stereo.TryDismiss() && !stereo.CanSummon && stereo.InteractionReady,"dismiss lost summon");
            effect.StopCollage();
            Require(!manager.CollageActive && !effect.Visible && capture.ReadPair==other,"subscriber or visibility leak");
            var wave=(DismissWave)typeof(StereoYoloLocator).GetField("dismissWave",Private).GetValue(stereo);
            wave.Dispose();
            Set(stereo,"dismissWave",null);
            Require(Apply(),"recast while summoned");
            effect.StopCollage();
        }
        finally
        {
            effect.StopCollage();
            Object.DestroyImmediate(caster);
            Object.DestroyImmediate(owner);
            Object.DestroyImmediate(body);
        }
    }
}
