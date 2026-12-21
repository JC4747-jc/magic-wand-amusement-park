using System;
using System.IO;
using System.Linq;
using MagicMR;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using Object=UnityEngine.Object;

public sealed class PrismDemoBuild : IProcessSceneWithReport
{
    const string Gallery="Assets/Scenes/PrismGallery.unity";
    const string Follow="Assets/Scenes/BridgeStereoFusion.unity";
    const string Apk="Builds/Android/MagicMR-Prism.apk";
    const string Id="com.yn.picmagicmr.prism";
    public int callbackOrder => 100;

    static PrismDemo AddDemo(Camera camera)
    {
        var d=new GameObject("Prism demo").AddComponent<PrismDemo>();
        SceneManager.MoveGameObjectToScene(d.gameObject,camera.gameObject.scene);
        d.viewer=camera;
        d.ink=AssetDatabase.LoadAssetAtPath<Shader>("Assets/MagicMR/Materials/PrismInk.shader");
        d.meshes=Directory.GetFiles("Assets/MagicMR/LighterGeometry","*.asset")
            .Select(p=>AssetDatabase.LoadAssetAtPath<Mesh>(p.Replace('\\','/'))).Where(m=>m).ToArray();
        d.flower=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/MagicMR/Prefabs/Flower.prefab");
        if(!d.ink || !d.flower || d.meshes.Length!=11) throw new Exception("Prism geometry missing");
        return d;
    }

    // Only the copy being packaged in this APK gets the alternate gesture presenter.
    public void OnProcessScene(Scene scene,BuildReport report)
    {
        if(report==null || scene.path!=Follow || PlayerSettings.GetApplicationIdentifier(NamedBuildTarget.Android)!=Id) return;
        var locator=scene.GetRootGameObjects().SelectMany(o=>o.GetComponentsInChildren<Perception.StereoYoloLocator>()).Single();
        AddDemo(locator.trackedCamera.GetComponent<Camera>()).stereo=locator;
        locator.showDetectionOverlay=false;
        Debug.Log("PRISM_TRACKED_PRESENTER_INCLUDED");
    }

    // Batch authoring only. Do not change the project's default build scenes.
    public static void Prepare()
    {
        if(!Application.isBatchMode) throw new Exception("Use batch mode for scene generation");
        var source=EditorSceneManager.OpenScene(Follow);
        var rig=Object.Instantiate(GameObject.Find("XR Origin (VR)"));
        rig.name="XR Origin (VR)";
        var camera=rig.GetComponentInChildren<Camera>();
        while(camera.transform.childCount>0) Object.DestroyImmediate(camera.transform.GetChild(0).gameObject);
        var gallery=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Additive);
        SceneManager.MoveGameObjectToScene(rig,gallery);
        SceneManager.SetActiveScene(gallery);
        EditorSceneManager.CloseScene(source,true);
        camera.clearFlags=CameraClearFlags.SolidColor;
        camera.backgroundColor=new Color(.048f,.073f,.133f,0);
        camera.nearClipPlane=.025f;
        AddDemo(camera);
        if(!EditorSceneManager.SaveScene(gallery,Gallery)) throw new Exception("Cannot save gallery");
        Preview();
    }

    public static void Preview()
    {
        RenderReview(false);
    }

    public static void ExportReview() => RenderReview(true);

    static void RenderReview(bool animate)
    {
        if(!Application.isBatchMode) throw new Exception("Use batch mode for offscreen render");
        EditorSceneManager.OpenScene(Gallery);
        var d=Object.FindFirstObjectByType<PrismDemo>();
        d.viewer.gameObject.SetActive(false);
        var cam=new GameObject("Preview").AddComponent<Camera>();
        cam.clearFlags=CameraClearFlags.SolidColor;
        cam.backgroundColor=new Color(.046f,.072f,.134f,1);
        cam.nearClipPlane=.015f;
        cam.fieldOfView=37;
        var holder=new GameObject("Model").transform;
        holder.rotation=Quaternion.Euler(0,166,0);
        cam.transform.position=new Vector3(0,.053f,-.259f);
        cam.transform.LookAt(new Vector3(0,.028f,0));
        var model=new PrismSpecimen(holder,d.ink,d.meshes,d.flower);
        Directory.CreateDirectory("outputs/prism");
        var rt=new RenderTexture(380,500,24);
        var sheet=new Texture2D(380*5,500*2,TextureFormat.RGB24,false);
        var previous=RenderTexture.active;
        try
        {
            cam.targetTexture=rt;
            float[] moments={1.16f,1.05f,1.50f,1.28f,1.62f};
            for(int i=0;i<5;i++)
            for(int j=0;j<2;j++)
            {
                model.Draw((PrismSpell)(i+1),j==0 ? moments[i] : PrismDemo.Full,2.2f);
                cam.Render();
                RenderTexture.active=rt;
                sheet.ReadPixels(new Rect(0,0,380,500),380*i,500*(1-j));
                if(Mathf.Abs(model.Root.position.y-.04f*model.Root.localScale.y+.04f)>.0001f)
                    throw new Exception("Foot moved");
            }
            sheet.Apply();
            File.WriteAllBytes("outputs/prism/comparison.png",sheet.EncodeToPNG());
            if(animate)
            {
                var frame=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
                var frames=new System.Text.StringBuilder("[");
                for(int k=0;k<96;k++)
                for(int i=1;i<=5;i++)
                {
                    float time=k/24f;
                    model.Draw((PrismSpell)i,Mathf.Min(PrismDemo.Full,time),time);
                    cam.Render();
                    RenderTexture.active=rt;
                    frame.ReadPixels(new Rect(0,0,380,500),0,0);
                    frame.Apply();
                    frames.Append('"').Append(Convert.ToBase64String(frame.EncodeToJPG(92))).Append("\",");
                }
                frames.Length--;
                frames.Append(']');
                Object.DestroyImmediate(frame);
                File.WriteAllText("outputs/prism/Prism.html",
                    File.ReadAllText("Tools/PrismReview.html").Replace("__FRAMES__",frames.ToString()));
            }
            if(ShaderUtil.ShaderHasError(d.ink)) throw new Exception("Ink shader failed");
            Debug.Log("PRISM_PREVIEW_PASS");
        }
        finally
        {
            RenderTexture.active=previous;
            cam.targetTexture=null;
            Object.DestroyImmediate(rt);
            Object.DestroyImmediate(sheet);
        }
    }

    [MenuItem("Bridge/Build Prism Demo")]
    public static void Build()
    {
        var target=NamedBuildTarget.Android;
        string id=PlayerSettings.GetApplicationIdentifier(target),name=PlayerSettings.productName;
        string version=PlayerSettings.bundleVersion;
        int code=PlayerSettings.Android.bundleVersionCode;
        bool signing=PlayerSettings.Android.useCustomKeystore;
        try
        {
            PlayerSettings.SetApplicationIdentifier(target,Id);
            PlayerSettings.productName="Magic MR Prism";
            PlayerSettings.bundleVersion="1.8.0";
            PlayerSettings.Android.bundleVersionCode=13;
            PlayerSettings.Android.useCustomKeystore=false;
            Directory.CreateDirectory("Builds/Android");
            var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{
                scenes=new[]{Gallery,Follow},target=BuildTarget.Android,
                locationPathName=Apk,options=BuildOptions.Development
            });
            if(report.summary.result!=BuildResult.Succeeded) throw new Exception("Prism build failed");
            Debug.Log("PRISM_APK_PASS");
        }
        finally
        {
            PlayerSettings.SetApplicationIdentifier(target,id);
            PlayerSettings.productName=name;
            PlayerSettings.bundleVersion=version;
            PlayerSettings.Android.bundleVersionCode=code;
            PlayerSettings.Android.useCustomKeystore=signing;
            AssetDatabase.SaveAssets();
        }
    }

    public static void VerifyAndBuild()
    {
        Preview();
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        Build();
    }
}
