using System;
using MagicMR;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

public sealed class RoomSpellPreview : EditorWindow
{
    const float Length = 5.2f;
    static readonly string[] Views = { "全景", "掌心", "湖面", "水母" };
    float seconds = .86f, speed = .5f, zoom = 1, yaw;
    bool playing;
    int view;
    double last;
    Studio studio;

    [MenuItem("MagicMR/出租屋动画预览")]
    static void Open() => GetWindow<RoomSpellPreview>("出租屋动画").minSize = new Vector2(360,480);

    void OnEnable() => EditorApplication.playModeStateChanged += ModeChanged;
    void ModeChanged(PlayModeStateChange mode)
    {
        if (mode == PlayModeStateChange.ExitingPlayMode) Clear();
        Repaint();
    }
    void Clear() { playing=false; studio?.Dispose(); studio=null; }
    void OnDisable() { EditorApplication.playModeStateChanged -= ModeChanged; Clear(); }
    void Update()
    {
        if (!playing || !EditorApplication.isPlaying) return;
        double now=EditorApplication.timeSinceStartup;
        if (now-last < 1.0/30) return;
        seconds=Mathf.Repeat(seconds+(float)Math.Min(.1,now-last)*speed,Length);
        last=now;
        Repaint();
    }
    void OnGUI()
    {
        EditorGUILayout.HelpBox("模拟施法 · 仅预览动画，不读取摄像头或识别结果。",MessageType.Info);
        if (!EditorApplication.isPlaying || !EditorApplication.isPlayingOrWillChangePlaymode) {
            EditorGUILayout.LabelField("打开空场景，点击 Unity 顶部 ▶ 后即可预览。");
            return;
        }
        view=GUILayout.Toolbar(view,Views);
        using (new EditorGUILayout.HorizontalScope()) {
            if (GUILayout.Button(playing?"暂停":"播放")) { playing=!playing; last=EditorApplication.timeSinceStartup; }
            if (GUILayout.Button("重置")) { seconds=0; playing=false; zoom=1; view=0; yaw=0; }
            speed=EditorGUILayout.Slider(speed,.1f,1.5f);
            GUILayout.Label("倍速",GUILayout.Width(36));
        }
        EditorGUI.BeginChangeCheck();
        seconds=EditorGUILayout.Slider("时间（秒）",seconds,0,Length);
        if (EditorGUI.EndChangeCheck()) playing=false;
        zoom=EditorGUILayout.Slider("放大",zoom,.75f,2.5f);
        yaw=EditorGUILayout.Slider("侧视角（度）",yaw,-55,55);
        using (new EditorGUILayout.HorizontalScope()) {
            Jump("照片",0,.1f); Jump("聚拢",1,.82f); Jump("释放",0,1.32f);
            Jump("展开",2,1.68f); Jump("水母",3,3.4f);
        }
        int active=Studio.Shot(seconds,view);
        EditorGUILayout.LabelField(active==view ? Views[active] : "主体不在近景，暂用全景", $"{seconds:0.00} / {Length:0.00} 秒");
        Rect area=GUILayoutUtility.GetRect(1,1,GUILayout.ExpandHeight(true),GUILayout.ExpandWidth(true));
        if (Event.current.type!=EventType.Repaint) return;
        if (studio==null) { studio=new Studio(); try { studio.Init(); } catch { Clear(); throw; } }
        GUI.DrawTexture(area,studio.Render(seconds,view,zoom,yaw),ScaleMode.ScaleToFit,false);
    }
    void Jump(string label,int shot,float time)
    {
        if (!GUILayout.Button(label)) return;
        seconds=time; view=shot; zoom=1; playing=false;
    }

    internal sealed class Studio : IDisposable
    {
        Scene scene;
        Camera camera;
        RenderTexture target;
        NaturalJellyfish jelly;
        RoomMagicVisual room;
        readonly MaterialPropertyBlock block=new MaterialPropertyBlock();
        readonly Vector3 palm=new Vector3(.035f,-.08f,-.42f);
        public void Init()
        {
            scene=EditorSceneManager.NewPreviewScene();
            var root=new GameObject("Room spell preview");
            SceneManager.MoveGameObjectToScene(root,scene);
            camera=root.AddComponent<Camera>();
            camera.enabled=false;
            camera.scene=scene;
            camera.cameraType=CameraType.Preview;
            camera.stereoTargetEye=StereoTargetEyeMask.None;
            camera.clearFlags=CameraClearFlags.SolidColor;
            camera.backgroundColor=new Color(.055f,.072f,.11f);
            camera.nearClipPlane=.01f; camera.farClipPlane=5;
            target=new RenderTexture(640,640,24){hideFlags=HideFlags.HideAndDontSave};
            camera.targetTexture=target;
            var rig=new GameObject("Animation");
            SceneManager.MoveGameObjectToScene(rig,scene);
            room=rig.AddComponent<RoomMagicVisual>();
            room.Initialize(Array.Empty<Renderer>(),rig.transform,true);
            jelly=UnityEngine.Object.Instantiate(Resources.Load<GameObject>("MagicMR/NaturalModels/Jellyfish"),rig.transform).GetComponent<NaturalJellyfish>();
            jelly.transform.localPosition=new Vector3(.17f,.62f,.03f);
        }
        internal static int Shot(float time,int shot)
        {
            if (shot==1 && (time<.45f || time>1.2f)) return 0;
            if (shot==2 && time<1.52f) return 0;
            if (shot==3 && time<2.09f) return 0;
            return shot;
        }
        public RenderTexture Render(float time,int shot,float zoom,float yaw=0)
        {
            int active=Shot(time,shot);
            if (active!=shot) zoom=1;
            shot=active;
            camera.transform.SetPositionAndRotation(new Vector3(0,0,-1.25f),Quaternion.identity);
            var photo=room.PhotoTransfer;
            photo.SamplePreview(palm,camera,time);
            room.SetWindow(photo.Reveal);
            room.LandscapeRenderer.GetPropertyBlock(block);
            block.SetFloat("_LandscapePhase",Mathf.Max(0,time-1.49f)*.18f);
            room.LandscapeRenderer.SetPropertyBlock(block);
            float age=Mathf.Max(0,time-2.05f);
            jelly.Step(0,age,true);
            jelly.SetVisibility(Mathf.Clamp01(age/.35f));
            Vector3 center=new Vector3(-.17f,.25f,0);
            float size=.7f;
            if (shot==1) { center=palm+Vector3.up*.05f; size=.21f; }
            if (shot==2) { center=room.Window.TransformPoint(new Vector3(0,.258f,0)); size=.61f; }
            if (shot==3) { center=jelly.transform.position-Vector3.up*.08f; size=.23f; }
            camera.orthographic=true; camera.orthographicSize=size/zoom;
            var rotation=Quaternion.Euler(0,yaw,0);
            camera.transform.SetPositionAndRotation(center-rotation*Vector3.forward*1.5f,rotation);
            camera.Render();
            return target;
        }
        public void Dispose()
        {
            if (camera) camera.targetTexture=null;
            if (scene.IsValid()) EditorSceneManager.ClosePreviewScene(scene);
            if (target) { target.Release(); UnityEngine.Object.DestroyImmediate(target); }
        }
    }
}
