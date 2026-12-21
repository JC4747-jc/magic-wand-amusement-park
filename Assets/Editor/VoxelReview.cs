using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Perception;
using MagicMR;
using Hand = MagicMR.TabletopGestureRules.Sample;
using Phase = Perception.VoxelSession.Phase;

public static class VoxelReview
{
    static void Require(bool ok,string message)
    {
        if (!ok) throw new System.Exception("Voxel check failed: "+message);
    }

    public static void Check()
    {
        foreach (var name in new[]{"VoxelSurface","VoxelBlocks"})
        {
            var shader=Resources.Load<Shader>(name);
            Require(shader && !ShaderUtil.ShaderHasError(shader),name);
        }
        var zero=Vector3.zero;
        var open=new Hand { palm=new Vector3(.32f,.11f,0), pinch=.09f };
        open.Classify(.94f,.97f,.98f,.5f);
        var fist=new Hand { pinch=.02f, allowPixels=true };
        fist.Classify(.4f,.5f,.51f,.9f);
        Require(open.open && fist.fist,"three-finger tolerance");
        var rules=new TabletopGestureRules();
        var s=new VoxelSession();
        float now=0;
        void Step(Hand hand,int frames,bool fresh=true)
        {
            for (int i=0;i<frames;i++)
            {
                now+=.05f;
                hand.time=now;
                if (s.Active) s.Hand(hand,now,zero);
                else
                {
                    rules.Step(hand);
                    if (rules.Requested==TabletopGestureRules.Special.Pixels)
                    { s.Begin(); rules.Reset(); }
                }
                s.Tick(now,.05f,fresh);
            }
        }
        Step(fist,10);
        now+=.3f;
        Step(fist,7);
        Require(!s.Active,"tracking gap");
        Step(fist,9);
        Require(s.State==Phase.Forming,"launch");
        Step(open,15);
        Require(s.Flight==0 && s.State==Phase.Forming,"premature scatter");
        Step(default,25);
        Require(s.State==Phase.Solid,"solid");
        Step(open,15);
        Require(s.State==Phase.Flow && s.Offset.x>.20f && s.Offset.magnitude<.30f,"palm follow");
        Step(fist,6);
        Require(s.State==Phase.Returning,"fist");
        Step(fist,20);
        Require(s.State==Phase.Solid && s.Flight==0 && s.Form==VoxelSession.FormSeconds,"fist only regroups");
        Step(open,12);
        Require(s.State==Phase.Flow && s.Dismiss() && !s.Dismiss(),"dismiss in flight once");
        Step(default,14);
        Require(!s.Active,"dismiss in flight");
        s.Begin();
        Step(default,6);
        Require(s.Dismiss(),"dismiss during formation");
        float partial=s.Form;
        Step(default,4);
        Require(s.Form<partial,"partial effect jumped to full on dismiss");
        Step(default,10);
        Require(!s.Active,"dismiss during formation");
        s.Begin();
        Step(default,40);
        Require(s.Dismiss(),"dismiss from solid");
        Step(default,14);
        Require(!s.Active,"dismiss from solid");
        rules.Reset();
        Step(fist,16);
        Require(s.Active,"second cast");
        Step(default,16,false);
        Require(!s.Active,"stale stereo");
        Step(fist,16); Step(default,40); Step(open,12);
        for (int i=0;i<65;i++) { now+=.05f; s.Tick(now,.05f,true); }
        Require(!s.Active,"lost hand recall");
        Debug.Log("VOXEL_SESSION_OK");
    }

    public static void Render()
    {
        if (!Application.isBatchMode) return;
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        Check();
        Directory.CreateDirectory("outputs/voxel");
        Directory.CreateDirectory(".codex-tmp/voxel");
        var cam=IceReview.TabletopFrame(out var mask,out var bg,out var rgba,out var sheet,out var quad,out var unit);
        var surface=new Material(Resources.Load<Shader>("VoxelSurface"));
        var fill=new Material(Resources.Load<Shader>("IceBackground")) { renderQueue=VoxelCloud.FillQueue };
        fill.SetTexture("_Left",bg.Map);
        fill.SetTexture("_Right",bg.Map);
        var cloud=new VoxelCloud();
        Require(cloud.Count==346,"mesh count");
        cloud.Capture(rgba,2560,sheet);
        var session=new VoxelSession();
        var facing=Quaternion.Euler(0,-28,0);
        var rt=new RenderTexture(720,540,24);
        var frame=new Texture2D(720,540,TextureFormat.RGB24,false);
        cam.targetTexture=rt;
        const float dt=1f/24;
        Color original=default;
        bool hidden=false;
        var rules=new TabletopGestureRules();
        for (int n=0;n<=183;n++)
        {
            float time=n*dt;
            var palm=facing*new Vector3(.085f*Mathf.Sin((time-3.1f)*3.0f),.064f+.020f*Mathf.Cos(time*4),.015f);
            var sample=new Hand { time=time, pinch=.08f, allowPixels=true, open=time>=2.75f && time<5.5f,
                fist=time<.85f || time>=5.5f, palm=palm };
            if (session.Active) session.Hand(sample,time,Vector3.zero);
            else if (time<1)
            {
                rules.Step(sample);
                if (rules.Requested==TabletopGestureRules.Special.Pixels) session.Begin();
            }
            if (n==160) session.Dismiss();
            session.Tick(time,dt,true);
            float zoom=Mathf.SmoothStep(0,1,Mathf.InverseLerp(2.54f,3.45f,time))*
                (1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(6.1f,6.99f,time)));
            cam.orthographicSize=unit*Mathf.Lerp(54,155,zoom);
            cam.transform.position=Vector3.up*.04f-cam.transform.forward*.58f+cam.transform.up*unit*(2+zoom*54);
            cloud.Draw(session,Vector3.zero,.08f,facing);
            if (session.Active) cloud.DrawPatch(session,quad,surface,fill,mask.Map,mask.Map);
            else quad.enabled=false;
            cam.Render();
            RenderTexture.active=rt;
            frame.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
            // Sample the same physical point on the blue casing at every zoom.
            var probe=cam.WorldToScreenPoint(Vector3.up*.023f);
            var pixel=frame.GetPixel((int)probe.x,(int)probe.y);
            if (n==0)
            {
                original=pixel;
                Require(original.b-original.r>.10f,"source probe");
            }
            if (n>=96 && n<=124 && pixel.b-pixel.r<.08f) hidden=true;
            if (n==183)
                Require(hidden && pixel==original,"casing removal and restoration");
            var bytes=frame.EncodeToPNG();
            File.WriteAllBytes($".codex-tmp/voxel/{n:D3}.png",bytes);
            if (n==24 || n==38 || n==59 || n==101 || n==145)
                File.WriteAllBytes($"outputs/voxel/phase-{n}.png",bytes);
        }
        Require(!session.Active,"replay end");
        Require(!ShaderUtil.ShaderHasError(surface.shader),"mosaic shader");
        cam.targetTexture=null; RenderTexture.active=null;
        rt.Release();
        mask.Dispose(); cloud.Dispose();
        Object.DestroyImmediate(bg.Map);
        Debug.Log("VOXEL_RENDER_OK");
    }

    public static void RenderAndBuild()
    {
        if (!Application.isBatchMode) return;
        Render();
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        BridgeStereoBuild.BuildCurrent();
    }
}
