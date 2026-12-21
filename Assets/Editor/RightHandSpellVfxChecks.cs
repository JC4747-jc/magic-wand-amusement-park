using System;
using System.Reflection;
using MagicMR;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

public static class RightHandSpellVfxChecks
{
    const BindingFlags Private = BindingFlags.Instance | BindingFlags.NonPublic;

    [MenuItem("MagicMR/Checks/Right Hand Spell VFX")]
    public static void Run()
    {
        var shader = Resources.Load<Shader>("MagicMR/HandSpell");
        Require(shader && !ShaderUtil.ShaderHasError(shader), "Hand spell shader missing or invalid");
        var owner = new GameObject("Spell VFX check");
        var fx = RightHandSpellVfx.GetOrCreate(owner);
        try
        {
            if (!Application.isPlaying) Lifecycle(fx,"Awake");
            var renderer=owner.GetComponentInChildren<MeshRenderer>();
            var mesh=owner.GetComponentInChildren<MeshFilter>().sharedMesh;
            Require(renderer.sharedMaterial.shader==shader,"Wrong spell material");
            float now=Time.unscaledTime;
            var a=new Vector3(.15f,.08f,.03f);
            fx.Cast(EditDimension.Appearance,Vector3.zero,a,false);
            fx.Draw(now,null);
            Require(!renderer.enabled,"Cast without a hand");
            foreach (SpellKind kind in Enum.GetValues(typeof(SpellKind)))
            {
                if (kind==SpellKind.None) continue;
                fx.Clear();
                fx.Release(kind,a,Vector3.zero,now,Vector3.left,previous:SpellKind.Bloom);
                float duration=RightHandSpellVfx.Travel(kind);
                for (int i=1;i<=6;i++)
                {
                    fx.Draw(now+duration*i/7,null);
                    Require(renderer.enabled && mesh.vertexCount>0 && mesh.vertexCount<4096,kind+" flight geometry");
                    Require(float.IsFinite(mesh.bounds.size.sqrMagnitude),kind+" invalid vertices");
                }
                if (kind!=SpellKind.Dismiss)
                {
                    fx.Draw(now+duration+.09f,null);
                    Require(renderer.enabled && mesh.bounds.SqrDistance(Vector3.zero)<.001f,kind+" missed target");
                }
                fx.Draw(now+duration+1,null);
                Require(!renderer.enabled,kind+" leaked geometry");
            }
            for (int i=0;i<100;i++) fx.Release(SpellKind.Bloom,a,Vector3.zero,now);
            fx.Draw(now+.18f,null);
            Require(owner.GetComponentsInChildren<Renderer>().Length==1 && mesh.vertexCount<12000,"Unbounded geometry");
            fx.Clear();
            Require(!renderer.enabled,"Reset leaked geometry");
            var rules=new TabletopGestureRules();
            for (int i=0;i<9;i++)
            {
                var sample=new TabletopGestureRules.Sample {time=now+i*.065f,pointing=true,pinch=.08f,
                    index=a+Vector3.down*(.013f*(2-Mathf.Abs(i%4-2)))};
                var result=rules.Step(sample);
                fx.Track(sample,a);
                if (i==4) Require(rules.FirstTap && rules.FirstTapPosition.y<a.y-.019f,"First tap cue");
                if (i==8) Require(result==EditDimension.Agency,"Life requires both taps");
                else fx.Preview(sample,rules,Vector3.zero);
            }
            fx.Draw(now+.52f,null);
            Require(renderer.enabled,"Missing tap preview");
            fx.Draw(now+.8f,null);
            Require(!renderer.enabled,"Lost tracking retained hand");
            if (!Application.isPlaying) CheckTiming(owner,fx,now);
            fx.Summon(a,Vector3.zero);
            fx.Draw(now+.06f,null);
            Require(renderer.enabled,"Missing summon");
            fx.enabled=false;
            if (!Application.isPlaying) Lifecycle(fx,"OnDisable");
            Require(!renderer.enabled,"Disabled VFX left visible geometry");
        }
        finally
        {
            if (!Application.isPlaying) Lifecycle(fx,"OnDestroy");
            Object.DestroyImmediate(owner);
        }
        TabletopGestureChecks.Run();
        Debug.Log("HAND_SPELL_PASS / timing, cancellation, gestures, mesh bounds, shader, tracking, reset");
    }

    static void CheckTiming(GameObject owner,RightHandSpellVfx fx,float now)
    {
        var manager=owner.AddComponent<GestureManager>();
        var table=owner.AddComponent<SpellCheckTable>();
        int hits=0;
        void Cast() => manager.Launch(SpellKind.Burn,table,Vector3.right,()=>{ hits++; return true; });
        void Tick(float delta) => typeof(GestureManager).GetMethod("AdvanceFlight",Private)
            .Invoke(manager,new object[]{now+delta});
        Cast();
        Cast();
        fx.StopPreview();
        Tick(.08f);
        Require(hits==0 && manager.InFlight,"Early impact");
        Tick(.16f); Tick(.3f);
        Require(hits==1 && !manager.InFlight,"Missing or double impact");
        Cast(); manager.CancelFlight(); Tick(1);
        Cast(); table.ready=false; Tick(.03f); table.ready=true; Tick(1);
        Require(hits==1 && !manager.InFlight,"Cancelled impact replayed");
        var rules = new TabletopGestureRules();
        var hand = new TabletopGestureRules.Sample {fist=true,allowPixels=true,pinch=.01f};
        for (int i=0;i<=13;i++)
        {
            hand.time=i*.05f;
            rules.Step(hand);
            fx.Track(hand,Vector3.zero);
            if (i<13) fx.Preview(hand,rules,Vector3.zero);
            if (i==6 || i==12)
            {
                fx.Draw(hand.time,null);
                var colors=owner.GetComponentInChildren<MeshFilter>().sharedMesh.colors32;
                Require(colors.Length>0 && (i==6 ? colors[0].r>colors[0].b : colors[0].b>colors[0].r),
                    "Short fist and pixel hold lost their distinct cues");
            }
        }
        Require(rules.Requested==TabletopGestureRules.Special.Pixels,"Pixel cue did not become a cast");
        fx.Clear();
    }

    static void Require(bool condition,string message) { if (!condition) throw new Exception(message); }
    static void Lifecycle(RightHandSpellVfx fx,string method) =>
        typeof(RightHandSpellVfx).GetMethod(method,Private).Invoke(fx,null);
}

public sealed class SpellCheckTable : TabletopInteractionBase
{
    public bool ready=true;
    public override bool TargetLocated => ready;
    public override bool InteractionReady => ready;
    public override bool CanSummon => !ready;
    public override bool TrySummon() => false;
    public override Vector3 InteractionPosition => Vector3.zero;
    public override void ResetInteraction() => ready=false;
}
