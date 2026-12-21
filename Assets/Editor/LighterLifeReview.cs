using System.IO;
using Perception;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

public static class LighterLifeReview
{
    const string Frames = ".codex-tmp/life/";
    const string Output = "outputs/life/";

    public static void Preview()
    {
        if (!Application.isBatchMode) return;
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        Directory.CreateDirectory(Frames);
        Directory.CreateDirectory(Output);
        LighterLifeChecks.Run();
        OnPhoto();
        OnModel();
        Debug.Log("LIFE_PREVIEW_OK");
    }

    public static void Build()
    {
        if (!Application.isBatchMode) return;
        Preview();
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        BridgeStereoBuild.BuildCurrent();
    }

    static void OnPhoto()
    {
        var cam = IceReview.TabletopFrame(out var mask, out var patch, out var raw, out var sheet, out var overlay, out _);
        overlay.enabled = false;
        const float h = .08f;
        Vector3 centre = Vector3.up * .04f;
        cam.orthographicSize = .059f;
        cam.transform.position = centre - cam.transform.forward * .4f;
        var orientation = new LifeCasing();
        if (!orientation.Fit(raw, 2560, sheet.centre, -sheet.down.normalized * 59,
            sheet.across.normalized * 64, out float angle, out var shift) || Mathf.Abs(angle) > 12)
            throw new System.Exception("Real casing tilt check " + angle);
        Debug.Log("LIFE_REAL_FRAME tilt=" + angle + " shift=" + shift);
        Quaternion facing = Quaternion.Euler(0,-28,0);
        var motion = new LighterLifeMotion();
        for (int n = 0; n < 47; n++) motion.Step(Vector3.zero, 0, angle, 1f/72);
        using var rig = new LighterLifeMesh();
        rig.Draw(motion, centre + facing * new Vector3(shift.x, shift.y, 0) * h, facing, h, .024f);
        using var frame = new Frame(cam, 720, 720);
        frame.Save(Output + "tabletop.png");
        mask.Dispose();
        patch.Dispose();
    }

    static void OnModel()
    {
        var scene = EditorSceneManager.OpenScene("Assets/Scenes/BridgeStereoFusion.unity");
        var body = GameObject.Find("Lighter");
        foreach (var go in scene.GetRootGameObjects()) if (go != body) go.SetActive(false);
        body.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
        var editor = body.GetComponent<MagicMR.RealityEditor>();
        new GameObject("AgencyEyes").transform.SetParent(body.transform, false);
        typeof(MagicMR.RealityEditor).GetMethod("Awake", System.Reflection.BindingFlags.Instance |
            System.Reflection.BindingFlags.NonPublic).Invoke(editor, null);
        editor.RegisterVisualBounds(Vector3.zero, .08f);
        var root = new GameObject("Studio motion").transform;
        root.position = Vector3.up * .04f;
        body.transform.SetParent(root, true);
        var key = new GameObject("Key").AddComponent<Light>();
        key.type = LightType.Directional;
        key.transform.rotation = Quaternion.Euler(32, 28, 0);
        key.intensity = 1.2f;
        RenderSettings.ambientMode = AmbientMode.Flat;
        RenderSettings.ambientLight = Color.gray;
        var cam = new GameObject("Life preview").AddComponent<Camera>();
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = new Color(.147f,.208f,.266f);
        cam.orthographic = true;
        cam.allowHDR = false;
        cam.nearClipPlane = .01f;
        cam.farClipPlane = 2;
        cam.GetUniversalAdditionalCameraData().renderPostProcessing = false;
        cam.orthographicSize = .064f;
        cam.transform.rotation = Quaternion.Euler(9,0,0);
        var stage = GameObject.CreatePrimitive(PrimitiveType.Quad);
        stage.transform.SetParent(cam.transform, false);
        stage.transform.localPosition = Vector3.forward * .8f;
        stage.transform.localScale = new Vector3(.128f * 600 / 540, .128f, 1);
        var background = new Material(Shader.Find("Hidden/LighterLifeStage"));
        stage.GetComponent<Renderer>().sharedMaterial = background;
        Vector3 floor = Vector3.zero;
        var motion = new LighterLifeMotion();
        using var rig = new LighterLifeMesh();
        using var frame = new Frame(cam, 600, 540);
        for (int n = 0; n <= 216; n++)
        {
            for (int j = 0; j < 3; j++)
            {
                float t = (n*3+j)/72f;
                float speed = t < .7f ? 0 : t < 1.9f ? .08f : t < 2.75f ? .245f : 0;
                floor.x += speed/72;
                floor.y = Mathf.Clamp01(Mathf.Min((t-5)*3.5f, (7.68f-t)*3.5f)) * .048f;
                if (t >= 5.95f && t < 6.95f)
                    floor.x += Mathf.Cos((t-5.95f)*Mathf.PI*6)*.66f/72;
                float tilt = 39*Mathf.Sin(Mathf.PI*Mathf.Clamp01((t-3.35f)/1.41f));
                motion.Step(floor, 0, tilt, 1f/72);
            }
            Vector3 centre = floor + Vector3.up * .04f;
            // Keep the character in frame while preserving lift, lean and some travel.
            cam.transform.position = new Vector3(floor.x*.94f+.009f, .040f+floor.y*.74f, 0) - cam.transform.forward*.4f;
            Vector3 basePoint = cam.WorldToViewportPoint(new Vector3(floor.x, 0, 0));
            background.SetVector("_Base", new Vector4(basePoint.x, basePoint.y, floor.y/.08f, 0));
            root.SetPositionAndRotation(centre, Quaternion.AngleAxis(-motion.Tilt, Vector3.forward));
            rig.Draw(motion, centre, Quaternion.identity, .08f, .025f);
            frame.Save(Frames + n.ToString("D3") + ".png");
            if (n == 8 || n == 54 || n == 95 || n == 135 || n == 166 || n == 186)
                frame.Save(Output + motion.State + ".png");
        }
        Object.DestroyImmediate(background);
    }

    sealed class Frame : System.IDisposable
    {
        readonly Camera camera;
        readonly RenderTexture rt;
        readonly Texture2D texture;
        internal Frame(Camera cam, int w, int h)
        {
            camera = cam;
            rt = new RenderTexture(w, h, 24) { antiAliasing = 4 };
            texture = new Texture2D(w, h, TextureFormat.RGB24, false);
            camera.targetTexture = rt;
        }
        internal void Save(string path)
        {
            camera.Render();
            RenderTexture.active = rt;
            texture.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
            texture.Apply();
            File.WriteAllBytes(path, texture.EncodeToPNG());
            RenderTexture.active = null;
        }
        public void Dispose()
        {
            camera.targetTexture = null;
            rt.Release();
            Object.DestroyImmediate(rt);
            Object.DestroyImmediate(texture);
        }
    }
}
