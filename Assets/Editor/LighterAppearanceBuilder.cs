using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

public static class LighterAppearanceBuilder
{
    const string Folder="Assets/MagicMR/LighterGeometry/";
    public static void UpdateMaterials()
    {
        var map=LighterCharSculpt.Bake(Folder+"CharredAsh.png");
        Configure("Assets/Models/Materials/burnt.mat",map,0);
        Directory.CreateDirectory("Assets/Resources/MagicMR"); AssetDatabase.Refresh();
        Configure("Assets/Resources/MagicMR/BurntMetal.mat",map,1);
        AssetDatabase.SaveAssets();
    }
    static void Configure(string path,Texture2D map,float metal)
    {
        var m=AssetDatabase.LoadAssetAtPath<Material>(path);
        if(m==null){m=new Material(Shader.Find("MagicMR/CharredSurface"));AssetDatabase.CreateAsset(m,path);}
        m.shader=Shader.Find("MagicMR/CharredSurface");m.SetTexture("_CharMap",map);m.SetFloat("_Metal",metal);EditorUtility.SetDirty(m);
    }
    public static void Preview()
    {
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        RenderSettings.ambientMode=AmbientMode.Flat; RenderSettings.ambientLight=new Color(.65f,.65f,.65f);
        var light=new GameObject("Studio key").AddComponent<Light>();light.type=LightType.Directional;light.intensity=1.15f;light.transform.rotation=Quaternion.Euler(36,143,0);
        var camera=new GameObject("Preview camera").AddComponent<Camera>();camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=new Color(.12f,.15f,.19f);camera.orthographic=true;camera.orthographicSize=.048f;camera.nearClipPlane=.001f;camera.farClipPlane=10;
        camera.transform.position=new Vector3(.085f,.066f,.20f);camera.transform.LookAt(Vector3.up*.04f);
        var root=GameObject.CreatePrimitive(PrimitiveType.Cube);root.name="VR Lighter";root.transform.localScale=new Vector3(.025f,.08f,.012f);root.transform.position=Vector3.up*.04f;
        LighterModelBuilder.Apply(root);
        UpdateMaterials();
        LighterInteriorBuilder.Build();
        if(ShaderUtil.ShaderHasError(Shader.Find("MagicMR/LighterFinish")))throw new Exception("Lighter finish shader error");
        var clean=root.GetComponent<MeshFilter>().sharedMesh;
        Directory.CreateDirectory(".codex-tmp/lighter-appearance");
        Capture(camera,"original-orange");
        if(File.Exists(".codex-tmp/lighter-appearance/previous-orange.png"))
            SaveStages("lighter-comparison","previous-orange","original-orange");
        camera.transform.position=new Vector3(.11f,.165f,.24f);
        camera.transform.LookAt(Vector3.up*.0675f);
        camera.orthographicSize=.025f;
        Capture(camera,"clean-detail");
        camera.transform.position=new Vector3(-.133f,.122f,-.19f);
        camera.transform.LookAt(Vector3.up*.04f);
        camera.orthographicSize=.048f;
        Capture(camera,"clean-back");
        camera.transform.position=new Vector3(.085f,.066f,.20f);
        camera.transform.LookAt(Vector3.up*.04f);
        root.SetActive(false);
        new GameObject("AgencyEyes").transform.SetParent(root.transform,false);
        var editor=root.AddComponent<MagicMR.RealityEditor>();
        var so=new SerializedObject(editor);so.FindProperty("m_BurntMaterial").objectReferenceValue=AssetDatabase.LoadAssetAtPath<Material>("Assets/Models/Materials/burnt.mat");so.ApplyModifiedPropertiesWithoutUndo();
        // Exercise the real appearance transition and reset on the same meshes used in the game.
        root.SetActive(true);
        typeof(MagicMR.RealityEditor).GetMethod("Awake",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance).Invoke(editor,null);
        var sample=typeof(MagicMR.RealityEditor).GetMethod("SampleBurn",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance);
        editor.TriggerAppearance();
        var smoke=root.GetComponentInChildren<ParticleSystem>();
        smoke.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);
        var shell=root.GetComponent<MeshFilter>().sharedMesh;
        if(shell==clean||shell.name!="CharredBody")throw new Exception("Sculpted shell missing");
        CheckOpaqueCore(clean,shell);
        Capture(camera,"burn-start");
        CheckStartFrame();
        sample.Invoke(editor,new object[]{.66f});
        smoke.Simulate(.66f,true,true,false);
        Capture(camera,"spreading");
        sample.Invoke(editor,new object[]{1.26f});
        smoke.Simulate(1.26f,true,true,false);
        var flakes=smoke.transform.Find("Falling char").GetComponent<ParticleSystem>();
        if(flakes.particleCount==0 || flakes.GetComponent<ParticleSystemRenderer>().mesh==null)
            throw new Exception("Char flakes missing");
        Capture(camera,"embers");
        smoke.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);
        sample.Invoke(editor,new object[]{2.5f});
        Capture(camera,"carbonized");
        SaveStages("char-stages","spreading","embers","carbonized");
        camera.transform.position=new Vector3(-.126f,.075f,-.20f);
        camera.transform.LookAt(Vector3.up*.04f);
        Capture(camera,"char-back");
        if(ShaderUtil.ShaderHasError(Shader.Find("MagicMR/CharredSurface")))throw new Exception("Charred shader error");
        var body=root.GetComponent<Renderer>();
        if(body.sharedMaterial.shader.name!="MagicMR/CharredSurface")throw new Exception("Carbonization failed");
        var head=root.transform.Find("RealisticDetails/WindShield").GetComponent<Renderer>();
        if(head.sharedMaterial.GetFloat("_Metal")!=1)throw new Exception("Metal finish missing");
        for(int i=0;i<4;i++)editor.TriggerScale();
        CheckFlowerFit(editor);
        camera.transform.position=new Vector3(-.31f,.23f,.53f);
        camera.transform.LookAt(new Vector3(0,.080f,0));camera.orthographicSize=.091f;
        Capture(camera,"char-detail");
        editor.TriggerScale();
        if(!editor.InteriorVisible || body.enabled)throw new Exception("Shell visible through the cutaway");
        var interior=root.transform.Find("LighterInterior_Piezoelectric");
        var ghost=interior.Find("TransparentShell/RoundedBody");
        if(ghost.GetComponent<MeshFilter>().sharedMesh!=clean ||
           Vector3.Distance(ghost.position,root.transform.position)>.00005f ||
           Vector3.Distance(ghost.lossyScale,root.transform.lossyScale)>.00005f)
            throw new Exception("Interior no longer follows the original housing");
        Debug.Log("LIGHTER_CUTAWAY_FIT_PASS");
        camera.transform.position=new Vector3(.15f,.106f,.53f);
        camera.transform.LookAt(Vector3.up*.04f);camera.orthographicSize=.142f;
        Capture(camera,"interior-check");
        editor.ResetTarget();
        if(root.GetComponent<MeshFilter>().sharedMesh!=clean||editor.InteriorVisible||!body.enabled)
            throw new Exception("Reset failed to restore clean mesh");
        editor.TriggerAppearance();
        editor.TriggerAppearance();
        editor.ResetTarget();
        if(root.GetComponent<MeshFilter>().sharedMesh!=clean)throw new Exception("Reheat overwrote original mesh");
        if(body.sharedMaterial.GetColor("_BaseColor").r<.9f)throw new Exception("Reset lost orange finish");
        Debug.Log("LIGHTER_APPEARANCE_AND_RESET_PASS");
        AssetDatabase.SaveAssets();
    }
    static void CheckStartFrame()
    {
        var frame=new Texture2D(2,2);
        try
        {
            frame.LoadImage(File.ReadAllBytes(".codex-tmp/lighter-appearance/original-orange.png"));
            var clean=frame.GetPixels32();
            frame.LoadImage(File.ReadAllBytes(".codex-tmp/lighter-appearance/burn-start.png"));
            var burn=frame.GetPixels32();
            int changed=0;
            for(int i=0;i<clean.Length;i++)
                if(Mathf.Abs(clean[i].r-burn[i].r)+Mathf.Abs(clean[i].g-burn[i].g)+Mathf.Abs(clean[i].b-burn[i].b)>12)changed++;
            if(changed>clean.Length*.002f)throw new Exception("Discontinuity on first burn frame: "+changed);
            Debug.Log($"LIGHTER_TRANSITION_PASS changed={changed}/{clean.Length}");
        }
        finally { UnityEngine.Object.DestroyImmediate(frame); }
    }
    static void CheckFlowerFit(MagicMR.RealityEditor editor)
    {
        var flags=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
        var type=editor.GetType();
        type.GetMethod("MeasureFlowerSupport",flags).Invoke(editor,null);
        var size=(Vector3)type.GetField("m_FlowerLighterSize",flags).GetValue(editor);
        var foot=(Vector3)type.GetField("m_FlowerSupportPoint",flags).GetValue(editor);
        if(Vector3.Distance(size,new Vector3(.025f,.08f,.012f))>.00002f || foot.magnitude>.00002f)
            throw new Exception($"Physical size or foot changed {size*1000} / {foot*1000}");
        var flower=UnityEngine.Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/MagicMR/Prefabs/Flower.prefab"));
        try
        {
            MagicMR.RealityEditor.FitFlowerHeight(flower.transform,.112f);
            MagicMR.RealityEditor.CoverLighterWithStem(flower.transform,size);
            MagicMR.RealityEditor.AlignFlowerBase(flower.transform,foot);
            typeof(FlowerModelBuilder).GetMethod("CheckFlowerCoverage",System.Reflection.BindingFlags.Static|
                System.Reflection.BindingFlags.NonPublic).Invoke(null,new object[]{flower.transform});
        }
        finally { UnityEngine.Object.DestroyImmediate(flower); }
    }
    static void CheckOpaqueCore(Mesh clean,Mesh shell)
    {
        var positions=shell.vertices;
        var lift=new System.Collections.Generic.List<Vector4>();
        shell.GetUVs(1,lift);
        int start=lift.FindIndex(p=>p.w==0);
        if(start<0)throw new Exception("Missing opaque core");
        var original=clean.vertices;
        for(int i=0;i<original.Length;i++)
            if((positions[start+i]-original[i]).sqrMagnitude>1e-10f || lift[start+i]!=Vector4.zero)
                throw new Exception("Burn moves an original shell vertex");
        var triangles=shell.triangles;
        var source=clean.triangles;
        int first=Array.IndexOf(triangles,start);
        for(int i=0;i<source.Length;i++)
            if(triangles[first+i]!=source[i]+start)throw new Exception("Missing opaque triangle");
        Debug.Log("CHAR_OPAQUE_CORE_PASS");
    }
    static void SaveStages(string output,params string[] stages)
    {
        const string folder=".codex-tmp/lighter-appearance/";
        const int width=620, height=1440;
        var sheet=new Texture2D(width*stages.Length,height,TextureFormat.RGB24,false);
        var frame=new Texture2D(2,2,TextureFormat.RGB24,false);
        try
        {
            for(int i=0;i<stages.Length;i++)
            {
                frame.LoadImage(File.ReadAllBytes(folder+stages[i]+".png"));
                sheet.SetPixels(i*width,0,width,height,frame.GetPixels((frame.width-width)/2,0,width,height));
            }
            sheet.Apply();
            File.WriteAllBytes(folder+output+".png",sheet.EncodeToPNG());
        }
        finally
        {
            UnityEngine.Object.DestroyImmediate(frame);
            UnityEngine.Object.DestroyImmediate(sheet);
        }
    }
    static void Capture(Camera camera,string name)
    {
        var rt=new RenderTexture(900,1440,24){antiAliasing=4};camera.targetTexture=rt;var old=RenderTexture.active;
        try {camera.Render();camera.Render();RenderTexture.active=rt;var t=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);t.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);t.Apply();File.WriteAllBytes(".codex-tmp/lighter-appearance/"+name+".png",t.EncodeToPNG());UnityEngine.Object.DestroyImmediate(t);}
        finally{camera.targetTexture=null;RenderTexture.active=old;UnityEngine.Object.DestroyImmediate(rt);}
    }
}
