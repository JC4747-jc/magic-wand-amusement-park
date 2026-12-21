using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using MagicMR;
using Perception;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

// Batch replay with simulated joint motion. The rig and the background are editor-only.
public static class StardustReview
{
    const string Frames = ".codex-tmp/stardust";
    const BindingFlags Private = BindingFlags.Instance | BindingFlags.NonPublic;
    const int Fps = 48;
    static readonly Vector3 Target = new(0,.04f,0);
    static readonly SpellKind[] Spells = { SpellKind.Summon, SpellKind.Burn, SpellKind.Life,
        SpellKind.Bloom, SpellKind.Scale, SpellKind.Freeze, SpellKind.Shatter, SpellKind.Pixels, SpellKind.Dismiss };

    sealed class Hand
    {
        readonly Dictionary<string,Transform> joints = new();
        readonly Dictionary<Transform,Quaternion> rest = new();
        public readonly Transform root;
        readonly Quaternion pose;
        readonly Vector3 hinge;
        readonly SkinnedMeshRenderer skin;
        readonly Mesh baked = new();
        public Vector3 At(string key) => joints[key].position;
        public GameObject Mirror()
        {
            var mirror=new GameObject("Left hand");
            mirror.transform.localScale=new Vector3(-1,1,1);
            var model=new GameObject("Mirrored pose");
            model.transform.SetParent(mirror.transform,false);
            model.AddComponent<MeshFilter>().sharedMesh=baked;
            model.AddComponent<MeshRenderer>().sharedMaterial=skin.sharedMaterial;
            reflected=model.transform;
            return mirror;
        }
        Transform reflected;
        public Hand()
        {
            var hand=Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(
                "Assets/Samples/XR Hands/1.5.1/HandVisualizer/Models/RightHand.fbx"));
            root=hand.transform;
            skin=hand.GetComponentInChildren<SkinnedMeshRenderer>();
            skin.updateWhenOffscreen=true;
            skin.sharedMaterial=new Material(Shader.Find("Universal Render Pipeline/Lit"));
            skin.sharedMaterial.SetColor("_BaseColor",new Color(.24f,.37f,.52f));
            skin.sharedMaterial.SetFloat("_Smoothness",.35f);
            // Multiple poses render in a single editor update. Bake each pose explicitly.
            skin.enabled=false;
            var model=new GameObject("Posed hand");
            model.transform.SetParent(skin.transform,false);
            model.AddComponent<MeshFilter>().sharedMesh=baked;
            model.AddComponent<MeshRenderer>().sharedMaterial=skin.sharedMaterial;
            foreach (var t in hand.GetComponentsInChildren<Transform>())
                if (t.name.StartsWith("R_")) { joints[t.name.Substring(2)]=t; rest[t]=t.localRotation; }
            var axis=(At("MiddleProximal")-At("Wrist")).normalized;
            var side=(At("LittleProximal")-At("IndexProximal")).normalized;
            var normal=Vector3.Cross(side,axis).normalized;
            pose=Quaternion.LookRotation(new Vector3(-.81f,.57f,.15f),new Vector3(0,0,-1))*
                Quaternion.Inverse(Quaternion.LookRotation(axis,normal))*root.rotation;
            hinge=root.InverseTransformDirection(side);
            root.localScale*=.165f/Vector3.Distance(At("Wrist"),At("MiddleTip"));
        }

        public void Position(SpellKind kind, float t, Vector3 p, float fist)
        {
            foreach (var pair in rest) pair.Key.localRotation=pair.Value;
            float turn=kind==SpellKind.Summon ? -8 : kind==SpellKind.Dismiss ? 172 :
                kind==SpellKind.Freeze ? 30 : 20;
            root.rotation=Quaternion.AngleAxis(turn,Vector3.forward)*pose;
            if (kind==SpellKind.Freeze) root.rotation=Quaternion.AngleAxis(-72,Vector3.right)*root.rotation;
            var axis=root.TransformDirection(hinge);
            foreach (string finger in new[]{"Index","Middle","Ring","Little"})
            {
                float curl=fist;
                if (kind==SpellKind.Life || kind==SpellKind.Burn)
                    curl=finger=="Index" ? (kind==SpellKind.Life ? .02f : .35f) : .8f;
                foreach (string joint in new[]{"Proximal","Intermediate","Distal"})
                    joints[finger+joint].Rotate(axis,(joint=="Intermediate"?92:joint=="Distal"?50:70)*curl,Space.World);
            }
            if (kind==SpellKind.Burn)
            {
                var baseThumb=joints["ThumbMetacarpal"];
                Quaternion align=Quaternion.FromToRotation(At("ThumbTip")-baseThumb.position,At("IndexTip")-baseThumb.position);
                baseThumb.rotation=Quaternion.Slerp(Quaternion.identity,align,1-Mathf.SmoothStep(0,.86f,(t+.05f)/.16f))*baseThumb.rotation;
            }
            if (kind==SpellKind.Summon || kind==SpellKind.Dismiss)
            {
                var joint=joints["ThumbProximal"];
                var direction=kind==SpellKind.Summon?Vector3.up:Vector3.down;
                joint.rotation=Quaternion.FromToRotation(At("ThumbTip")-joint.position,direction)*joint.rotation;
            }
            root.position+=p-At("Palm");
            skin.BakeMesh(baked);
            reflected.SetLocalPositionAndRotation(skin.transform.position,skin.transform.rotation);
            reflected.localScale=skin.transform.lossyScale;
        }
    }

    public static void Stills() => Render(true);
    public static void Replay() => Render(false);

    static void Render(bool stills)
    {
        if (!Application.isBatchMode) throw new InvalidOperationException("Batch preview only");
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        Directory.CreateDirectory(Frames);
        RightHandSpellVfxChecks.Run();
        DismissChecks.Run();
        VoxelReview.Check();
        IceReview.CheckStages();
        LighterLifeChecks.Run();
        var camera=new GameObject("Preview").AddComponent<Camera>();
        camera.tag="MainCamera";
        camera.orthographic=true;
        camera.orthographicSize=.125f;
        camera.nearClipPlane=.01f;
        camera.farClipPlane=2;
        camera.transform.rotation=Quaternion.Euler(14,0,0);
        camera.transform.position=new Vector3(.068f,.058f,0)-camera.transform.forward*.6f;
        camera.clearFlags=CameraClearFlags.SolidColor;
        camera.backgroundColor=new Color(.024f,.05f,.098f);
        camera.allowHDR=false;
        var rt=new RenderTexture(960,600,24){antiAliasing=4};
        var frame=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
        camera.targetTexture=rt;
        var key=new GameObject("Key").AddComponent<Light>();
        key.type=LightType.Directional; key.intensity=1.35f;
        key.transform.rotation=Quaternion.Euler(34,27,0);
        RenderSettings.ambientMode=AmbientMode.Flat;
        RenderSettings.ambientLight=new Color(.47f,.56f,.71f);
        var mat=new Material(Shader.Find("Hidden/LighterLifeStage"));
        var bg=GameObject.CreatePrimitive(PrimitiveType.Quad);
        bg.GetComponent<Renderer>().sharedMaterial=mat;
        bg.transform.SetParent(camera.transform,false);
        bg.transform.localPosition=Vector3.forward*1.2f;
        bg.transform.localScale=new Vector3(.403f,.252f,1);
        Vector3 foot=camera.WorldToViewportPoint(Vector3.zero);
        mat.SetVector("_Base",new Vector4(foot.x,foot.y,0,0));
        var hand=new Hand();
        var mirror=hand.Mirror();
        var fx=RightHandSpellVfx.GetOrCreate(new GameObject("Wand"));
        typeof(RightHandSpellVfx).GetMethod("Awake",Private).Invoke(fx,null);
        var ice=new IceBlock();
        var cloud=new VoxelCloud();
        var sheet=new RiotStencil.Sheet(new Vector2(320,240),new Vector2(112,0),new Vector2(0,140));
        cloud.Capture(new byte[640*480*4],2560,sheet);
        using var life=new LighterLifeMesh();
        var motion=new LighterLifeMotion();
        int sequence=0;
        foreach (var kind in Spells)
        {
            bool paired=kind==SpellKind.Scale;
            mirror.SetActive(paired);
            camera.orthographicSize=paired?.163f:.125f;
            camera.transform.position=new Vector3(paired?0:.068f,.058f,0)-camera.transform.forward*.6f;
            bg.transform.localScale=new Vector3(1.61f,1.01f,1)*camera.orthographicSize*2;
            foot=camera.WorldToViewportPoint(Vector3.zero);
            mat.SetVector("_Base",new Vector4(foot.x,foot.y,0,0));
            var rules=new TabletopGestureRules();
            var body=MagicMRVfxPreview.Lighter();
            body.transform.rotation=Quaternion.Euler(0,166,0);
            var bloom=Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/MagicMR/Prefabs/Flower.prefab"));
            RealityEditor.FitFlowerHeight(bloom.transform,.11f);
            RealityEditor.AlignFlowerBase(bloom.transform,Vector3.zero);
            var blossom=bloom.transform.Find("Blossom").gameObject.AddComponent<MagicMRBloomReveal>();
            typeof(MagicMRBloomReveal).GetMethod("Awake",Private).Invoke(blossom,null);
            var pixels=new VoxelSession();
            fx.Clear(); ice.Hide(); cloud.Hide(); life.Root.gameObject.SetActive(false);
            RealityEditor burn=null;
            float duration=RightHandSpellVfx.Travel(kind);
            int end=kind==SpellKind.Pixels ? 252 : kind==SpellKind.Freeze ? 136 : 80;
            for (int n=-36;n<end;n++)
            {
                float t=n/(float)Fps, hit=t-duration, now=1+t;
                float fist=kind switch {
                    SpellKind.Summon or SpellKind.Dismiss => 1,
                    SpellKind.Bloom => Mathf.SmoothStep(0,1,(-t-.01f)/.14f),
                    SpellKind.Pixels => 1-Mathf.SmoothStep(0,1,(t-2)/.28f)+Mathf.SmoothStep(0,1,(t-3.72f)/.24f),
                    _ => 0
                };
                Vector3 p=new(.162f,.039f,-.02f);
                if (kind==SpellKind.Dismiss) p.y+=.045f;
                if (kind==SpellKind.Freeze) p.y+=.040f+Mathf.Clamp(-t*.23f,0,.07f);
                if (kind==SpellKind.Shatter) p.x+=Mathf.Clamp(-t*.6f,-.04f,.07f);
                if (paired) p.x+=Mathf.Clamp(t*.15f,-.049f,.012f);
                if (kind==SpellKind.Life) p.y-=.028f*Mathf.Abs(Mathf.Sin(Mathf.Clamp(t,-.60f,0)*Mathf.PI/.30f));
                if (kind==SpellKind.Pixels) p.x+=.023f*Mathf.Sin(Mathf.Clamp(t-2.35f,0,1.55f)*4)-.013f;
                hand.Position(kind,t,p,fist);
                Vector3 tip=hand.At("IndexTip"), thumb=hand.At("ThumbTip");
                var sample=new TabletopGestureRules.Sample {time=now, palm=p,index=tip,
                    pinch=kind==SpellKind.Burn?.017f:.085f, pointing=kind==SpellKind.Life,
                    fist=fist>.8f && (kind!=SpellKind.Pixels || n>=-31) && (kind!=SpellKind.Bloom || n>=-22),
                    open=fist<.3f, allowIce=true, palmDown=kind==SpellKind.Freeze,
                    allowPixels=true,forward=Vector3.forward };
                fx.Track(sample,thumb);
                fx.SetTips(hand.At("MiddleTip"),hand.At("RingTip"),hand.At("LittleTip"));
                if (n<0)
                {
                    if (kind==SpellKind.Summon) fx.SummonPreview(thumb,1+t/.30f,now);
                    else if (kind==SpellKind.Dismiss) fx.DismissPreview(thumb,1+t/.5f,now);
                    else if (kind==SpellKind.Shatter) fx.IceReady(true);
                    else
                    {
                        if (paired) fx.Spread(new Vector3(-p.x,p.y,p.z),p,1+t/.4f,now);
                        rules.Step(sample); fx.Preview(sample,rules,Target);
                    }
                }
                if (n==0)
                {
                    Vector3 source=kind switch {
                        SpellKind.Summon=>thumb, SpellKind.Dismiss=>Target, SpellKind.Life=>tip,
                        SpellKind.Burn=>(tip+thumb)*.5f, _=>p
                    };
                    fx.Release(kind,source,kind==SpellKind.Dismiss?thumb:Target,now,Vector3.left,previous:SpellKind.Bloom);
                }
                bool flower=kind==SpellKind.Bloom && hit>=StudySpec.DeconstructionDelay || kind==SpellKind.Dismiss && t<0;
                bloom.SetActive(flower);
                if (flower) blossom.Sample(kind==SpellKind.Dismiss?1:hit-StudySpec.DeconstructionDelay);
                body.SetActive(!flower && !(kind==SpellKind.Summon && hit<0) && !(kind==SpellKind.Shatter && hit>=0));
                if (kind==SpellKind.Burn && hit>=0)
                {
                    if (!burn) burn=MagicMRVfxPreview.StartBurn(body);
                    typeof(RealityEditor).GetMethod("SampleBurn",Private).Invoke(burn,new object[]{hit});
                    foreach (var ps in body.GetComponentsInChildren<ParticleSystem>()) ps.Simulate(hit,true,true,false);
                }
                if (kind==SpellKind.Life && hit>=0)
                {
                    life.Root.gameObject.SetActive(true);
                    motion.Step(Vector3.zero,0,0,1f/Fps);
                    life.Draw(motion,Target,Quaternion.identity,.08f,.025f);
                }
                if (kind==SpellKind.Scale && hit>=0) body.transform.localScale=new Vector3(.025f,.08f,.012f)*StudySpec.ScaleStepMultiplier;
                if (kind==SpellKind.Freeze && hit>=0) ice.Draw(Vector3.zero,.08f,Mathf.Min(hit,IceBlock.SealedAt),-1);
                if (kind==SpellKind.Shatter) ice.Draw(Vector3.zero,.08f,IceBlock.SealedAt,hit,.14f,Vector3.left);
                if (kind==SpellKind.Pixels && hit>=0)
                {
                    if (!pixels.Active) pixels.Begin();
                    var before=pixels.State;
                    pixels.Hand(sample,now,Vector3.zero);
                    pixels.Tick(now,1f/Fps,true);
                    cloud.Draw(pixels,Vector3.zero,.08f,Quaternion.identity);
                    body.SetActive(pixels.Form<VoxelCloud.FullAt);
                    if (pixels.State==VoxelSession.Phase.Flow) fx.Guide(pixels.Offset,Target,pixels.Flight);
                    if (before==VoxelSession.Phase.Flow && pixels.State==VoxelSession.Phase.Returning)
                        fx.Release(SpellKind.Recall,p,Target,now);
                }
                if (stills && n!= -6 && n!=Mathf.RoundToInt(duration*Fps*.68f) &&
                    n!=Mathf.RoundToInt((duration+.14f)*Fps) && n!=58 && n!=153) continue;
                fx.Draw(now,camera);
                camera.Render();
                RenderTexture.active=rt;
                frame.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
                string label=stills ? $"{kind}-{n}" : $"{sequence++:D4}";
                File.WriteAllBytes($"{Frames}/{label}.jpg",frame.EncodeToJPG(96));
            }
            Object.DestroyImmediate(body);
            Object.DestroyImmediate(bloom);
        }
        if (ShaderUtil.ShaderHasError(Resources.Load<Shader>("MagicMR/HandSpell")))
            throw new Exception("Stardust shader");
        camera.targetTexture=null; RenderTexture.active=null;
        rt.Release(); cloud.Dispose(); ice.Dispose();
        typeof(RightHandSpellVfx).GetMethod("OnDestroy",Private).Invoke(fx,null);
        Debug.Log("STARDUST_RENDER_PASS frames="+sequence);
    }
}
