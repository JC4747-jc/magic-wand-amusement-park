using System;
using System.Reflection;
using MagicMR;
using Perception;
using UnityEditor;
using UnityEngine;
using Result = MagicMR.TabletopDismissGesture.Result;

public static class DismissChecks
{
    const BindingFlags Private = BindingFlags.Instance | BindingFlags.NonPublic;
    static void Require(bool ok, string scenario)
    {
        if (!ok) throw new Exception("Thumb-down / " + scenario);
    }

    public static void Run()
    {
        var shader = Resources.Load<Shader>("DismissWave");
        Require(shader && !ShaderUtil.ShaderHasError(shader), "gold sweep shader");
        CheckGesture();
        CheckTarget();
        Debug.Log("DISMISS_KEEP_SUMMON_PASS");
    }

    static void CheckGesture()
    {
        bool Pose(Vector3 axis, float i=.48f) => TabletopDismissGesture.IsDown(i,.48f,.52f,.5f,
            Vector3.zero, axis*.028f, axis*.054f, Vector3.right*.034f);
        Require(Pose(Vector3.down) && !Pose(Vector3.up) && !Pose(Vector3.left) &&
            !Pose(Vector3.down,.95f) && !Pose(Vector3.down*.36f), "thumb orientation / folded fingers");
        Require(!TabletopDismissGesture.IsDown(.5f,.5f,.5f,.5f,Vector3.zero,Vector3.down*.028f,
            Vector3.down*.05f,Vector3.down*.047f), "ordinary fist or pinch");
        var trigger = new TabletopDismissGesture();
        var rules = new TabletopGestureRules();
        for (int n=0; n<=80; n++)
        {
            float t=n/80f;
            Result result=trigger.Step(true,false,t);
            Require(result==(n<40 ? Result.Holding : n==40 ? Result.Fire : Result.Release),
                "hold 0.5 seconds and fire once");
            if (result==Result.Pass)
                rules.Step(new TabletopGestureRules.Sample { fist=true, time=t, allowPixels=true });
        }
        Require(trigger.Step(false,false,1.01f)==Result.Release &&
            trigger.Step(false,true,1.1f)==Result.Release && trigger.Step(false,true,1.2f)==Result.Pass,
            "release should swallow residual fist and opening");
        Require(rules.Step(new TabletopGestureRules.Sample {open=true,time=1.2f,pinch=.09f})==EditDimension.None &&
            rules.Requested==TabletopGestureRules.Special.None, "no flower or pixels on release");
        for (int n=0; n<4; n++) trigger.Step(true,false,2+n*.1f);
        Require(trigger.Step(true,false,2.6f)==Result.Holding && trigger.Progress==0, "tracking gap");
        trigger.Interrupt();
        Require(trigger.Step(true,false,2.65f)==Result.Holding && trigger.Progress==0, "interrupted hold");
        trigger.Reset();
        Require(trigger.Step(false,false,3)==Result.Pass, "full Reset");
    }

    static void CheckTarget()
    {
        var owner = new GameObject("Test / registered target");
        owner.SetActive(false);
        var body = GameObject.CreatePrimitive(PrimitiveType.Cube);
        DismissWave wave = null;
        try
        {
            var locator = owner.AddComponent<StereoYoloLocator>();
            var type = typeof(StereoYoloLocator);
            void Set(string field, object value) => type.GetField(field, Private).SetValue(locator,value);
            var anchor = (TabletopTargetLock)type.GetField("tabletopLock",Private).GetValue(locator);
            var renderer = body.GetComponent<Renderer>();
            locator.lighter = body.transform;
            Set("renderers", new Renderer[]{renderer});
            Set("tracking", true);
            Set("registeredHeight", .08f);
            Set("registeredWidth", .025f);
            Vector3 position = new(.12f,.81f,.48f);
            for (int i=0; i<5; i++) anchor.Observe(position,i*.2f);
            Vector3 registered = locator.RegisteredBottom;
            int revision = locator.RegistrationRevision;
            new GameObject("AgencyEyes").transform.SetParent(body.transform,false);
            var editor = body.AddComponent<RealityEditor>();
            if (!Application.isPlaying) typeof(RealityEditor).GetMethod("Awake",Private).Invoke(editor,null);
            editor.PhysicalLife = true;
            body.transform.SetPositionAndRotation(position, Quaternion.Euler(0,41,0));
            var rotation = body.transform.rotation;
            editor.TriggerAgency();
            Require(!locator.TryDismiss() && locator.CanSummon && !renderer.enabled, "before summon");
            Set("summoned",true);
            void Verify(string name)
            {
                Require(locator.TryDismiss() && !locator.TryDismiss(), name + " fired more than once");
                wave = (DismissWave)type.GetField("dismissWave",Private).GetValue(locator);
                Require(wave.Active && locator.InteractionReady && !locator.CanSummon &&
                    locator.RegisteredBottom == registered && locator.RegisteredHeight == .08f &&
                    revision == locator.RegistrationRevision, name + " lost calibration");
                Require(body.transform.position == position && body.transform.rotation == rotation &&
                    body.transform.localScale == Vector3.one && renderer.enabled && !renderer.forceRenderingOff &&
                    !editor.InteriorVisible && !editor.IsDeconstructed &&
                    editor.ActiveDimension == EditDimension.None, name + " visual state / pose");
                wave.Begin(4);
                wave.Draw(position,.08f,.025f,4.29f);
                Require(wave.Active, name + " interrupted sweep");
                wave.Draw(position,.08f,.025f,4.61f);
                Require(!locator.IsDismissing, name + " blocked next cast");
            }
            Verify("life");
            Require(!locator.TryDismiss(), "idle should be a no-op");
            editor.TriggerScale();
            Verify("scale");
            for (int n=0; n<8 && !editor.InteriorVisible; n++) editor.TriggerScale();
            Require(editor.InteriorVisible,"interior setup");
            Verify("interior");
            var original = renderer.sharedMaterial;
            var burnt = AssetDatabase.LoadAssetAtPath<Material>("Assets/Models/Materials/burnt.mat");
            typeof(RealityEditor).GetField("m_BurntMaterial",Private).SetValue(editor,burnt);
            editor.TriggerAppearance();
            Require(burnt && renderer.sharedMaterial == burnt, "appearance setup");
            Verify("burn");
            Require(renderer.sharedMaterial == original, "burn left old material");
            // Advance only to the flower's delay. A clear during this window
            // must also cancel the pending transformation, before a flower exists.
            typeof(RealityEditor).GetMethod("EnterState",Private).Invoke(editor,
                new object[] { EditDimension.Deconstruction });
            var bloom = (System.Collections.IEnumerator)typeof(RealityEditor)
                .GetMethod("DeconstructionRoutine",Private).Invoke(editor,null);
            Require(bloom.MoveNext() && bloom.Current is WaitForSeconds && editor.IsDeconstructed,
                "flower delay setup");
            Verify("pending flower");
            CheckHiddenIce(owner,locator,renderer,Verify);
            Debug.Log("DISMISS_PENDING_FLOWER_AND_HIDDEN_ICE_PASS");
            var print = new RiotSequence();
            locator.DismissPresentation = print.Peel;
            print.Show();
            print.Advance(.75f);
            Verify("collage");
            print.Advance(.61f);
            Require(!print.Active && print.Progress==0 && print.Show(),"peel then reapply");
            locator.DismissPresentation = null;
            editor.TriggerAgency();
            Verify("recast without summoning");
        }
        finally
        {
            wave?.Dispose();
            UnityEngine.Object.DestroyImmediate(owner);
            UnityEngine.Object.DestroyImmediate(body);
        }
    }

    // Exercise the actual visibility override when the original renderer is
    // suppressed by the stereo overlay. No camera or TCP connection is needed.
    static void CheckHiddenIce(GameObject owner, StereoYoloLocator locator, Renderer renderer,
        Action<string> verify)
    {
        var ice = owner.AddComponent<IceSpell>();
        var patch = owner.AddComponent<MeshRenderer>();
        var block = new IceBlock();
        var slot = typeof(StereoYoloLocator).GetField("ice", Private);
        var visibility = typeof(StereoYoloLocator).GetMethod("SetModelVisible",Private);
        void Set(string name, object value) => typeof(IceSpell).GetField(name,Private).SetValue(ice,value);
        try
        {
            slot.SetValue(locator,ice);
            Set("patch",patch);
            Set("block",block);
            Set("stereo",locator);
            Set("lastPair",-100f);
            Set("overlay",true);
            foreach (bool broken in new[]{false,true})
            {
                locator.showDetectionOverlay=false;
                Set("broken",broken);
                typeof(IceSpell).GetProperty("Active").SetValue(ice,true);
                patch.enabled=true;
                block.Draw(locator.CurrentBottom,.08f,IceBlock.SealedAt,broken ? .09f : -1f);
                visibility.Invoke(locator,new object[]{true});
                Require(renderer.forceRenderingOff && block.Root.gameObject.activeSelf,"hidden ice setup");
                verify(broken ? "shattered ice" : "stale ice");
                Require(!ice.Active && !patch.enabled && !block.Root.gameObject.activeSelf &&
                    locator.showDetectionOverlay,"ice still covers the summoned lighter");
            }
        }
        finally
        {
            slot.SetValue(locator,null);
            Set("block",null);
            Set("patch",null);
            block.Dispose();
        }
    }
}
