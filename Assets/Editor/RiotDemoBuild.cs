using System;
using System.IO;
using System.Linq;
using MagicMR;
using Perception;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

public sealed class RiotDemoBuild : IProcessSceneWithReport
{
    const string ScenePath="Assets/Scenes/BridgeStereoFusion.unity";
    const string Id="com.yn.picmagicmr.riot";
    const string Apk="Builds/Android/MagicMR-Riot-Remix.apk";
    const string PrintId="com.yn.picmagicmr.riot.print";
    const string MainId="com.yn.picmagicmr.stereo";
    const string PrintArt="Assets/MagicMR/Materials/RiotPrint.png";
    public int callbackOrder => 110;

    internal static void ConfigureCollage(CollageSpell effect)
    {
        effect.paper=AssetDatabase.LoadAssetAtPath<Shader>(RiotReview.ShaderPath);
        effect.plate=AssetDatabase.LoadAssetAtPath<Texture2D>(PrintArt);
        effect.atlas=AssetDatabase.LoadAssetAtPath<Texture2D>(RiotReview.Art);
        if (!effect.paper || ShaderUtil.ShaderHasError(effect.paper) || !effect.plate ||
            !effect.atlas || effect.atlas.width!=2048 || effect.atlas.height!=2048)
            throw new Exception("Invalid collage shader, fixed print or remix atlas");
    }

    public void OnProcessScene(Scene scene,BuildReport report)
    {
        if(scene.path!=ScenePath) return;
        string id=PlayerSettings.GetApplicationIdentifier(NamedBuildTarget.Android);
        bool main=report==null ? EditorApplication.isPlayingOrWillChangePlaymode : id==MainId;
        if(report==null && !main) return;
        bool buildingPrint=id==PrintId;
        if(!main && !buildingPrint && id!=Id) return;
        var roots=scene.GetRootGameObjects();
        var locator=roots.SelectMany(r=>r.GetComponentsInChildren<StereoYoloLocator>()).Single();
        if(!locator.GetComponent<PicoStereoCapture>() || !locator.pipelineStereo ||
            !locator.transport || !locator.lighter || !locator.trackedCamera ||
            !roots.SelectMany(r=>r.GetComponentsInChildren<TabletopGestureRecognizer>()).Any())
            throw new Exception("Missing stereo camera, tracking or gesture input");
        // Only the main build and editor play mode use the shared spell system.
        // Keep the two auto-registered demo APKs isolated.
        if (main)
        {
            var collage=locator.GetComponent<CollageSpell>() ?? locator.gameObject.AddComponent<CollageSpell>();
            ConfigureCollage(collage);
            Debug.Log("MAIN_COLLAGE_SCENE_OK");
            return;
        }
        locator.showDetectionOverlay=false;
        var aim=locator.trackedCamera.Find("Aim Reference");
        if(aim) aim.gameObject.SetActive(false);
        var effect=locator.gameObject.AddComponent<RiotDemo>();
        effect.staticPrint=buildingPrint;
        effect.printPlate=AssetDatabase.LoadAssetAtPath<Texture2D>(buildingPrint ?
            PrintArt : RiotReview.Art);
        effect.paper=AssetDatabase.LoadAssetAtPath<Shader>(RiotReview.ShaderPath);
        if(!effect.printPlate || (!buildingPrint && (effect.printPlate.width!=2048 || effect.printPlate.height!=2048)) ||
           !effect.paper || ShaderUtil.ShaderHasError(effect.paper)) throw new Exception("Check Riot atlas or shader");
        Debug.Log("RIOT_SCENE_OK");
    }

    static void CheckGesture()
    {
        var rules=new TabletopGestureRules();
        EditDimension Step(float t,float gap) => rules.Step(new TabletopGestureRules.Sample{time=t,pinch=gap});
        if(Step(1,.027f)!=EditDimension.None || Step(1.1f,.027f)!=EditDimension.None ||
           Step(1.2f,.075f)!=EditDimension.Appearance || Step(1.3f,.075f)!=EditDimension.None ||
           Step(1.7f,.02f)!=EditDimension.None || Step(1.8f,.07f)!=EditDimension.Appearance)
            throw new Exception("Pinch, hold, release or rearm failed");
        Debug.Log("RIOT_PINCH_OK");
        var v=new VictoryGesture();
        bool V(float t) => v.Step(t,.95f,.94f,.5f,.5f,.08f);
        if(v.Step(0,.95f,.95f,.95f,.95f,.02f) || v.Step(.1f,.95f,.95f,.95f,.95f,.08f) ||
           V(.2f) || V(.3f) || V(.6f) || V(.7f) || V(.8f) || V(.9f) || !V(1f) ||
           V(1.1f) || V(1.2f) || V(1.3f) || V(1.4f) || V(1.5f) ||
           v.Step(1.6f,.95f,.95f,.95f,.95f,.08f) ||
           V(1.7f) || V(1.8f) || V(1.9f) || V(2f) || !V(2.1f))
            throw new Exception("Print V hold, tracking gap or rearm failed");
        Debug.Log("RIOT_VICTORY_OK");
    }

    static void CheckSequence()
    {
        var seq=new RiotSequence();
        var other=new RiotSequence();
        for(uint run=0;run<6;run++)
        {
            seq.StartRun(run);
            other.StartRun(run);
            for(int layer=0;layer<RiotSequence.Count;layer++)
            {
                int last=-1, seen=0, changes=0;
                for(int frame=0;frame<60*60;frame++)
                {
                    float t=frame/60f;
                    int index=seq.Tile(layer,t);
                    if(index<0 || index>=8 || index!=other.Tile(layer,t)) throw new Exception("Inconsistent artwork");
                    if(index==last) continue;
                    if((seen & (1<<index))!=0) throw new Exception("Repeated cutout before completing bag");
                    seen|=1<<index;
                    if(seen==255) seen=0;
                    last=index;
                    changes++;
                }
                if(changes<32) throw new Exception("Stalled layer "+layer);
            }
        }
        if(!seq.Show() || seq.Show()) throw new Exception("V must only apply a print");
        seq.Advance(.20f);
        if(!seq.Peel() || seq.Peel()) throw new Exception("Dismiss must only remove a print");
        float stop=seq.Elapsed;
        seq.Advance(.8f);
        if(seq.Progress!=0 || seq.Elapsed!=stop || seq.Active) throw new Exception("Peel did not reverse");
        seq.Show();
        seq.Advance(4);
        if(!seq.Active || seq.Progress!=1 || seq.Elapsed!=4) throw new Exception("Reactivate failed");
        Debug.Log("RIOT_SEQUENCE_OK");
    }

    [MenuItem("Bridge/Build Riot Collage APK")]
    public static void Build() => BuildVariant(false);

    [MenuItem("Bridge/Build Riot Print APK")]
    public static void BuildPrint() => BuildVariant(true);

    static void BuildVariant(bool print)
    {
        RiotReview.ConfigureArt();
        CheckGesture();
        CheckSequence();
        var target=NamedBuildTarget.Android;
        string id=PlayerSettings.GetApplicationIdentifier(target),name=PlayerSettings.productName;
        string version=PlayerSettings.bundleVersion;
        int code=PlayerSettings.Android.bundleVersionCode;
        bool signing=PlayerSettings.Android.useCustomKeystore;
        try
        {
            PlayerSettings.SetApplicationIdentifier(target,print?PrintId:Id);
            PlayerSettings.productName=print?"Magic MR Riot Print":"Magic MR Riot";
            PlayerSettings.bundleVersion="1.4.0";
            PlayerSettings.Android.bundleVersionCode=16;
            PlayerSettings.Android.useCustomKeystore=false;
            Directory.CreateDirectory("Builds/Android");
            var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions {
                scenes=new[]{ScenePath},target=BuildTarget.Android,
                locationPathName=print?"Builds/Android/MagicMR-Riot-Print-V.apk":Apk,options=BuildOptions.Development
            });
            if(report.summary.result!=BuildResult.Succeeded) throw new Exception("Riot APK failed");
            Debug.Log("RIOT_APK_OK");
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

    public static void ReviewAndBuild()
    {
        RiotReview.Render();
        RiotReview.CheckReplay();
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        Build();
    }
}
