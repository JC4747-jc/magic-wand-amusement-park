using System;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine.Rendering.Universal;
using Perception;
using Object=UnityEngine.Object;

// Reproduce the effect on an original colour frame. Only the detector box is
// replayed; every output mask and the print composite are recomputed here.
public static class RiotReview
{
    public const string Art="Assets/MagicMR/Materials/RiotAtlas.png";
    public const string ShaderPath="Assets/MagicMR/Materials/RiotPaper.shader";
    const string Output="outputs/riot-remix/";
    const string Source=".codex-tmp/ab109-20261214-222206/00548_548_1797258216180.jpg";

    public static void ConfigureArt()
    {
        var importer=(TextureImporter)AssetImporter.GetAtPath(Art);
        if(importer.npotScale==TextureImporterNPOTScale.None && importer.alphaIsTransparency &&
            importer.textureCompression==TextureImporterCompression.Uncompressed) return;
        importer.mipmapEnabled=true;
        importer.npotScale=TextureImporterNPOTScale.None;
        importer.alphaIsTransparency=true;
        importer.textureCompression=TextureImporterCompression.Uncompressed;
        importer.wrapMode=TextureWrapMode.Clamp;
        importer.filterMode=FilterMode.Trilinear;
        importer.SaveAndReimport();
    }

    static byte[] Raw(Texture2D t,string path)
    {
        if(!t.LoadImage(File.ReadAllBytes(path)) || t.width!=640 || t.height!=480)
            throw new InvalidDataException(path);
        Color32[] pixels=t.GetPixels32();
        var rgba=new byte[4*pixels.Length];
        for(int i=0;i<pixels.Length;i++)
        {
            rgba[4*i]=pixels[i].r;
            rgba[4*i+1]=pixels[i].g;
            rgba[4*i+2]=pixels[i].b;
            rgba[4*i+3]=255;
        }
        return rgba;
    }

    // Diagnostic only. Replayed boxes already come from the detector.
    // Coverage here is not object-detection accuracy or stereo success.
    public static void CheckReplay()
    {
        var mask=new RiotStencil();
        if(mask.Fit(new byte[640*480*4],2560,new Vector2(320,240),100,out _))
            throw new Exception("Empty image accepted");
        const string boxes=".codex-tmp/collage-rois.csv";
        if(!File.Exists(boxes)) return;
        var texture=new Texture2D(2,2,TextureFormat.RGB24,false);
        int attempts=0, accepted=0;
        var log=new System.Text.StringBuilder("video,frame,score,x1,y1,x2,y2,fit\n");
        foreach(string line in File.ReadLines(boxes))
        {
            var fields=line.Split(',');
            if(fields[0]=="video") continue;
            float Get(int i) => float.Parse(fields[i],System.Globalization.CultureInfo.InvariantCulture);
            var rect=Rect.MinMaxRect(Get(3),Get(4),Get(5),Get(6));
            if(Get(2)<.7f || rect.height<29 || rect.height>275 || rect.width>rect.height*.65f) continue;
            attempts++;
            bool fit=mask.Fit(Raw(texture,fields[7]),640*4,rect.center,rect.height,out _);
            if(fit) accepted++;
            log.Append(string.Join(",",fields,0,7)).Append(fit ? ",1\n" : ",0\n");
        }
        Object.DestroyImmediate(texture);
        File.WriteAllText(Output+"replay.csv",log.ToString());
        Debug.Log($"RIOT_REPLAY fit={accepted}/{attempts}");
    }

    public static void BuildMain()
    {
        if (!Application.isBatchMode) throw new Exception("Batch mode only");
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        RightHandSpellVfxChecks.Run();
        RenderSwitching();
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        BridgeStereoBuild.BuildCurrent();
    }

    // Drive the production sheet through Print -> Remix -> Print -> peel.
    // The fixed recording has a left view only, so use its mask for both inputs.
    static void RenderSwitching()
    {
        const string folder="outputs/collage-main/";
        const string frames=".codex-tmp/collage-main/";
        Directory.CreateDirectory(folder);
        Directory.CreateDirectory(frames);
        var photo=new Texture2D(2,2,TextureFormat.RGB24,false);
        var raw=Raw(photo,"outputs/collage/109-548.jpg");
        var stencil=new RiotStencil();
        if (!stencil.Fit(raw,2560,new Vector2(291,132),99.6f,out var crop))
            throw new Exception("Missing blue casing in collage replay");
        stencil.Sample(raw,2560,crop);
        var cam=new GameObject("Collage review").AddComponent<Camera>();
        cam.orthographic=true;
        cam.orthographicSize=85;
        cam.allowHDR=false;
        cam.GetUniversalAdditionalCameraData().renderPostProcessing=false;
        var bg=GameObject.CreatePrimitive(PrimitiveType.Quad);
        bg.transform.localScale=new Vector3(640,480,1);
        var plain=new Material(Shader.Find("Universal Render Pipeline/Unlit"));
        plain.SetTexture("_BaseMap",photo);
        bg.GetComponent<Renderer>().sharedMaterial=plain;
        var config=cam.gameObject.AddComponent<CollageSpell>();
        RiotDemoBuild.ConfigureCollage(config);
        using var sheet=new RiotSurface(null,config.paper,config.plate,config.atlas);
        var focus=new Vector3(crop.centre.x-320,240-crop.centre.y,-1);
        cam.transform.position=focus-Vector3.forward*350;
        sheet.Align(stencil.Map,stencil.Map,focus,
            Quaternion.Euler(0,0,Mathf.Atan2(-crop.across.y,crop.across.x)*Mathf.Rad2Deg),
            new Vector3(crop.across.magnitude,crop.down.magnitude,1));
        var state=new CollageSession();
        var rt=RenderTexture.GetTemporary(540,600,24);
        var pixels=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
        var old=RenderTexture.active;
        cam.targetTexture=rt;
        try
        {
            byte[] original=null;
            for(int n=0;n<174;n++)
            {
                if(n==5 || n==40 || n==125) state.Cycle();
                if(n==154) state.Dismiss();
                state.Tick(1f/20,true);
                sheet.Draw(state.Sequence,state.Mix,state.Clock,true);
                cam.Render();
                RenderTexture.active=rt;
                pixels.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
                pixels.Apply();
                byte[] png=pixels.EncodeToPNG();
                File.WriteAllBytes(frames+n.ToString("D3")+".png",png);
                if(n==28) { original=png; File.WriteAllBytes(folder+"print.png",png); }
                if(n==84) File.WriteAllBytes(folder+"remix.png",png);
                if(n==144 && !original.AsSpan().SequenceEqual(png))
                    throw new Exception("Returning to Print did not restore the fixed art");
            }
            if (state.Active || sheet.Visible) throw new Exception("Sheet remained after peel");
            Debug.Log("COLLAGE_SWITCH_RENDER_PASS");
        }
        finally
        {
            cam.targetTexture=null;
            RenderTexture.active=old;
            RenderTexture.ReleaseTemporary(rt);
            Object.DestroyImmediate(pixels); Object.DestroyImmediate(plain); Object.DestroyImmediate(photo);
            stencil.Dispose();
        }
    }

    public static void Render()
    {
        if(!Application.isBatchMode) throw new Exception("Batch mode only");
        ConfigureArt();
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        Directory.CreateDirectory(Output);
        string photoPath=File.Exists(Source) ? Source : "outputs/collage/109-548.jpg";
        var photo=new Texture2D(2,2,TextureFormat.RGB24,false);
        var input=Raw(photo,photoPath);
        var mask=new RiotStencil();
        var roi=Rect.MinMaxRect(273.5f,82.4f,308.8f,182f);
        if(!mask.Fit(input,640*4,roi.center,roi.height,out var s)) throw new Exception("No blue casing");
        mask.Sample(input,640*4,s);
        Debug.Log($"RIOT_FIT centre={s.centre} across={s.across} down={s.down}");
        var cam=new GameObject("Offscreen").AddComponent<Camera>();
        cam.orthographic=true;
        cam.nearClipPlane=1;
        cam.farClipPlane=1500;
        cam.clearFlags=CameraClearFlags.SolidColor;
        cam.backgroundColor=Color.clear;
        cam.allowHDR=false;
        cam.GetUniversalAdditionalCameraData().renderPostProcessing=false;
        var bg=GameObject.CreatePrimitive(PrimitiveType.Quad);
        bg.transform.localScale=new Vector3(640,480,1);
        var plain=new Material(Shader.Find("Universal Render Pipeline/Unlit"));
        plain.SetTexture("_BaseMap",photo);
        bg.GetComponent<Renderer>().sharedMaterial=plain;
        var print=GameObject.CreatePrimitive(PrimitiveType.Quad);
        var m=new Material(AssetDatabase.LoadAssetAtPath<Shader>(ShaderPath));
        m.SetTexture("_Print",AssetDatabase.LoadAssetAtPath<Texture2D>(Art));
        m.SetTexture("_Left",mask.Map);
        m.SetTexture("_Right",mask.Map);
        print.GetComponent<Renderer>().sharedMaterial=m;
        Vector3 focus=new Vector3(s.centre.x-320,240-s.centre.y,-1);
        print.transform.position=focus;
        print.transform.rotation=Quaternion.Euler(0,0,Mathf.Atan2(-s.across.y,s.across.x)*Mathf.Rad2Deg);
        print.transform.localScale=new Vector3(s.across.magnitude,s.down.magnitude,1);
        var previous=RenderTexture.active;
        var rt=new RenderTexture(1920,1440,24);
        var detail=new RenderTexture(720,864,24);
        var sheet=new Texture2D(1440,864,TextureFormat.RGB24,false);
        var sequence=new RiotSequence();
        void Draw(RenderTexture target,Vector3 centre,float halfHeight,float progress,float time=0)
        {
            sequence.Draw(m,time,progress);
            cam.targetTexture=target;
            cam.transform.position=new Vector3(centre.x,centre.y,-800);
            cam.orthographicSize=halfHeight;
            cam.Render();
            RenderTexture.active=target;
        }
        void Read(Texture2D image,RenderTexture target,int x=0)
        {
            image.ReadPixels(new Rect(0,0,target.width,target.height),x,0);
            image.Apply();
        }
        try
        {
            Draw(rt,Vector3.zero,240,1,1.8f);
            var full=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
            Read(full,rt);
            File.WriteAllBytes(Output+"collage.png",full.EncodeToPNG());
            var native=RenderTexture.GetTemporary(640,480);
            Graphics.Blit(rt,native); RenderTexture.active=native;
            var small=new Texture2D(640,480,TextureFormat.RGB24,false);
            Read(small,native);
            File.WriteAllBytes(Output+"native.png",small.EncodeToPNG());
            RenderTexture.ReleaseTemporary(native);
            Draw(detail,focus,86,0);
            Read(sheet,detail);
            Draw(detail,focus,86,1,1.8f);
            Read(sheet,detail,720);
            File.WriteAllBytes(Output+"before-after.png",sheet.EncodeToPNG());
            if(ShaderUtil.ShaderHasError(m.shader)) throw new Exception("Print shader failed");
            var preview=new RenderTexture(450,540,24);
            var frame=new Texture2D(450,540,TextureFormat.RGB24,false);
            var samples=new Texture2D(4*450,2*540,TextureFormat.RGB24,false);
            var frames=new System.Text.StringBuilder();
            var cues=new System.Text.StringBuilder();
            try
            {
                for(int k=0;k<8;k++)
                {
                    Draw(preview,focus,86,1,(k+.23f)*RiotSequence.SubjectSeconds);
                    samples.ReadPixels(new Rect(0,0,450,540),450*(k%4),540*(1-k/4));
                }
                samples.Apply();
                File.WriteAllBytes(Output+"eight.png",samples.EncodeToPNG());
                const int fps=18, reveal=11;
                // Peel the eighth subject, before the next shuffle starts.
                int duration=Mathf.CeilToInt(RiotSequence.Count*RiotSequence.SubjectSeconds*fps)-1;
                for(int n=0;n<=duration+2*reveal;n++)
                {
                    float time=Mathf.Clamp(n-reveal,0,duration)/(float)fps;
                    float progress=Mathf.Clamp01(Mathf.Min(n,duration+2*reveal-n)/(float)reveal);
                    Draw(preview,focus,86,progress,time);
                    Read(frame,preview);
                    if(n>0) { frames.Append(','); cues.Append(','); }
                    frames.Append('"').Append(Convert.ToBase64String(frame.EncodeToJPG(88))).Append('"');
                    cues.Append('"');
                    for(int row=0;row<8;row++) cues.Append(sequence.Tile(row,time));
                    cues.Append('"');
                }
                File.WriteAllText(Output+"remix.html",File.ReadAllText("Tools/Riot/remix.html")
                    .Replace("__FRAMES__",frames.ToString()).Replace("__CUES__",cues.ToString()));
            }
            finally
            {
                cam.targetTexture=null;
                RenderTexture.active=previous;
                Object.DestroyImmediate(frame);
                Object.DestroyImmediate(samples);
                Object.DestroyImmediate(preview);
            }
            Debug.Log("RIOT_RENDER_OK");
        }
        finally
        {
            cam.targetTexture=null;
            RenderTexture.active=previous;
            Object.DestroyImmediate(rt); Object.DestroyImmediate(detail);
            mask.Dispose();
        }
    }
}
