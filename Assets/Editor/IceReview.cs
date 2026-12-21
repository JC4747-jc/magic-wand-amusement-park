using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using System.IO;
using Perception;

public static class IceReview
{
    public static void CheckStages()
    {
        if (!(0<IceBlock.BudsAt && IceBlock.BudsAt<IceBlock.MergeAt &&
            IceBlock.MergeAt<IceBlock.SealedAt && IceBlock.Seal(IceBlock.BudsAt)==0 &&
            IceBlock.Seal(IceBlock.SealedAt)==1)) throw new System.Exception("Ice timing");
        // Use a synthetic pair so this check also runs without a recording.
        const int stride=640*4;
        var raw=new byte[stride*480];
        for(int y=190;y<290;y++)
        for(int x=306;x<334;x++)
        {
            int k=(479-y)*stride+4*x;
            raw[k+2]=180;
            if (x<317) { raw[k]=210; raw[k+1]=125; raw[k+2]=80; }
        }
        var sheet=new RiotStencil.Sheet(new Vector2(320,240),new Vector2(112,0),new Vector2(0,140));
        var l=new RiotStencil();
        var r=new RiotStencil();
        l.Sample(raw,stride,sheet);
        r.Sample(new byte[raw.Length],stride,sheet);
        bool distinct=l.Map.GetPixel(57,70).r>.9f && r.Map.GetPixel(57,70).r<.1f &&
            l.Map.GetPixel(50,70).g>.9f && l.Map.GetPixel(6,70).r<.1f;
        l.Dispose(); r.Dispose();
        if (!distinct) throw new System.Exception("Frost eye separation or fingertip mask");
        Debug.Log("ICE_FROST_MASK_OK");
    }

    public static void Hybrid()
    {
        if (!Application.isBatchMode) return;
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        CheckStages();
        Directory.CreateDirectory("outputs/ice");
        Directory.CreateDirectory(".codex-tmp/hybrid");
        var cam=TabletopFrame(out var mask,out var patch,out var raw,out var s,out var overlay,out var unit);
        const float height=.08f;
        Vector3 mid=Vector3.up*height*.5f;
        var ice=new IceBlock();
        var frost=new Material(Resources.Load<Shader>("IceFrost"));
        var fill=new Material(Resources.Load<Shader>("IceBackground"));
        fill.SetTexture("_Left",patch.Map);
        fill.SetTexture("_Right",patch.Map);
        float radius=Mathf.Clamp(unit*s.across.magnitude/(height*8),.085f,.17f);
        RenderIce(ice,cam,mask,patch,overlay,frost,fill,mid,unit,height,radius);
    }

    internal static Camera TabletopFrame(out RiotStencil mask,out BackgroundPatch patch,
        out byte[] raw,out RiotStencil.Sheet s,out MeshRenderer overlay,out float unit)
    {
        const string source="outputs/ice/110-1787.jpg";
        var photo=new Texture2D(2,2,TextureFormat.RGB24,false);
        if (!photo.LoadImage(File.ReadAllBytes(source))) throw new IOException(source);
        var pixels=photo.GetPixels32();
        raw=new byte[4*pixels.Length];
        for (int i=0;i<pixels.Length;i++)
        {
            raw[4*i]=pixels[i].r; raw[4*i+1]=pixels[i].g;
            raw[4*i+2]=pixels[i].b; raw[4*i+3]=255;
        }
        mask=new RiotStencil();
        patch=new BackgroundPatch();
        if (!mask.Fit(raw,2560,new Vector2(259,330),59,out s) || !patch.Sample(raw,2560,s))
            throw new System.Exception("No casing for preview");
        mask.Sample(raw,2560,s);
        patch.Upload();
        Debug.Log($"ICE_CROP {s.centre} {s.across} {s.down}");
        var cam=new GameObject("Left frame").AddComponent<Camera>();
        cam.orthographic=true;
        cam.nearClipPlane=.01f;
        cam.farClipPlane=2;
        cam.allowHDR=false;
        cam.GetUniversalAdditionalCameraData().renderPostProcessing=false;
        // Estimate the recording's camera angle. There is no synchronized right
        // image or head pose in this recording, so this is a monocular replay.
        const float height=.08f, pitch=22;
        float angle=Mathf.Atan2(-s.across.y,s.across.x)*Mathf.Rad2Deg;
        cam.transform.rotation=Quaternion.Euler(pitch,-28,0)*Quaternion.AngleAxis(-angle,Vector3.forward);
        unit=height*Mathf.Cos(pitch*Mathf.Deg2Rad)/59;
        Vector3 mid=Vector3.up*height*.5f;
        var plain=new Material(Shader.Find("Universal Render Pipeline/Unlit"));
        plain.SetTexture("_BaseMap",photo);
        var bg=GameObject.CreatePrimitive(PrimitiveType.Quad);
        bg.GetComponent<Renderer>().sharedMaterial=plain;
        bg.transform.rotation=cam.transform.rotation;
        bg.transform.position=mid+cam.transform.forward*.40f+
            unit*(cam.transform.right*(320-s.centre.x)+cam.transform.up*(s.centre.y-240));
        bg.transform.localScale=new Vector3(unit*640,unit*480,1);
        overlay=GameObject.CreatePrimitive(PrimitiveType.Quad).GetComponent<MeshRenderer>();
        overlay.transform.position=mid;
        overlay.transform.rotation=cam.transform.rotation*Quaternion.AngleAxis(angle,Vector3.forward);
        overlay.transform.localScale=new Vector3(unit*s.across.magnitude,unit*s.down.magnitude,1);
        return cam;
    }

    static void RenderIce(IceBlock ice,Camera cam,RiotStencil mask,BackgroundPatch patch,
        Renderer overlay,Material frost,Material fill,Vector3 mid,float unit,float height,float radius)
    {
        var rt=new RenderTexture(720,540,24);
        var frame=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
        cam.targetTexture=rt;
        var swipe=new MagicMR.SwipeGestureDetector();
        float shatter=-1;
        Vector3 strike=Vector3.zero;
        for (int n=0;n<=120;n++)
        {
            float time=n/24f;
            float age=Mathf.Clamp(time-.35f,0,IceBlock.SealedAt);
            var axis=Vector3.ProjectOnPlane(cam.transform.right,Vector3.up).normalized;
            var hand=new MagicMR.TabletopGestureRules.Sample {
                time=time, open=true, pinch=.08f, swipeAxis=axis,
                palm=axis*Mathf.Clamp((time-3.40f)*.66f,0,.14f)
            };
            if (shatter<0 && swipe.Step(hand,age>=IceBlock.SealedAt,out strike)) shatter=time;
            float t=shatter<0?-1:time-shatter;
            float zoom=Mathf.SmoothStep(0,1,Mathf.InverseLerp(3.08f,3.72f,time));
            cam.orthographicSize=unit*Mathf.Lerp(54,130,zoom);
            cam.transform.position=mid-cam.transform.forward*.58f+cam.transform.up*unit*(5-15*zoom);
            overlay.enabled=t>=0 || age<IceBlock.SealedAt;
            overlay.sharedMaterial=t>=0?fill:frost;
            IceBlock.DrawFrost(frost,mask.Map,mask.Map,age);
            ice.Draw(Vector3.zero,height,age,t,radius,strike);
            int visible=0;
            foreach (var r in ice.Root.GetComponentsInChildren<MeshRenderer>())
                if (r.enabled && r.gameObject.activeInHierarchy) visible++;
            int expected=t>1.25f || age<IceBlock.BudsAt ? 0 : age<=IceBlock.MergeAt ? 1 :
                age<IceBlock.SealedAt ? 33 : 32;
            if (visible!=expected) throw new System.Exception("Ice renderer count at "+n+" = "+visible);
            cam.Render();
            RenderTexture.active=rt;
            frame.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
            var bytes=frame.EncodeToPNG();
            File.WriteAllBytes($".codex-tmp/hybrid/{n:D3}.png",bytes);
            if (n==22 || n==44 || n==56 || n==69)
                File.WriteAllBytes($"outputs/ice/phase-{n}.png",bytes);
        }
        if (shatter<0 || ice.Root.gameObject.activeSelf) throw new System.Exception("Swipe did not clear the ice");
        ice.Draw(Vector3.zero,height,1,-1);
        if (!ice.Root.gameObject.activeSelf || ice.Root.GetChild(0).gameObject.activeSelf)
            throw new System.Exception("Rearming retained the sealed block");
        ice.Hide();
        cam.targetTexture=null;
        RenderTexture.active=null;
        rt.Release();
        ice.Dispose();
        mask.Dispose();
        Object.DestroyImmediate(patch.Map);
        Debug.Log("ICE_HYBRID_RENDER_OK");
    }

    public static void HybridAndBuild()
    {
        if (!Application.isBatchMode) return;
        RightHandSpellVfxChecks.Run();
        Hybrid();
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        BridgeStereoBuild.BuildCurrent();
    }

    // Batch-mode studio render. Keep the runtime scale for the ballistic motion.
    public static void Render()
    {
        if(!Application.isBatchMode) return;
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        Directory.CreateDirectory("outputs/ice");
        Directory.CreateDirectory(".codex-tmp/iceframes");
        var ice=new IceBlock();
        var ground=GameObject.CreatePrimitive(PrimitiveType.Plane);
        var mat=new Material(Shader.Find("Hidden/IceStage"));
        ground.GetComponent<Renderer>().sharedMaterial=mat;
        var cam=new GameObject("Studio").AddComponent<Camera>();
        cam.nearClipPlane=.01f;
        cam.farClipPlane=10;
        cam.allowHDR=false;
        cam.GetUniversalAdditionalCameraData().renderPostProcessing=false;
        var pieces=new Vector4[32];
        void RenderAt(float t,int w,int h,float zoom,string path)
        {
            ice.Draw(Vector3.zero,.08f,IceBlock.SealedAt,t);
            for(int j=0;j<32;j++)
            {
                var v=ice.Root.GetChild(j);
                var p=v.position/.08f;
                pieces[j]=new Vector4(p.x,p.y,p.z,v.localScale.x);
            }
            mat.SetVectorArray("_Pieces",pieces);
            cam.transform.rotation=Quaternion.Euler(Mathf.Lerp(21,36,zoom),-30,0);
            cam.transform.position=Vector3.up*Mathf.Lerp(.045f,.03f,zoom)-cam.transform.forward*Mathf.Lerp(.28f,.61f,zoom);
            cam.fieldOfView=Mathf.Lerp(28,32,zoom);
            var rt=RenderTexture.GetTemporary(w,h,24);
            cam.targetTexture=rt;
            cam.Render();
            RenderTexture.active=rt;
            var pixels=new Texture2D(w,h,TextureFormat.RGB24,false);
            pixels.ReadPixels(new Rect(0,0,w,h),0,0);
            File.WriteAllBytes(path,pixels.EncodeToPNG());
            Object.DestroyImmediate(pixels);
            RenderTexture.active=null;
            cam.targetTexture=null;
            RenderTexture.ReleaseTemporary(rt);
        }
        RenderAt(-1,1080,1200,0,"outputs/ice/frozen.png");
        for(int j=0;j<=84;j++)
        {
            float t=(j-24)/48f;
            RenderAt(t,800,600,Mathf.SmoothStep(0,1,Mathf.InverseLerp(-.36f,.135f,t)),
                $".codex-tmp/iceframes/{j:D3}.png");
        }
        Debug.Log("ICE_RENDER_OK");
    }
}
