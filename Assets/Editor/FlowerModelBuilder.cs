using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

// Authored meshes are saved in the existing prefab: no runtime mesh generation.
public static partial class FlowerModelBuilder
{
    const string Folder="Assets/MagicMR/FlowerGeometry";
    const string Prefab="Assets/MagicMR/Prefabs/Flower.prefab";
    public static void PreviewAndBuild() { Preview(); BridgeStereoBuild.Build(); }
    public static void Preview()
    {
        Generate();
        UnityEditor.SceneManagement.EditorSceneManager.NewScene(UnityEditor.SceneManagement.NewSceneSetup.EmptyScene);
        var flower=UnityEngine.Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(Prefab));
        MagicMR.RealityEditor.FitFlowerHeight(flower.transform,.11f);
        MagicMR.RealityEditor.CoverLighterWithStem(flower.transform,new Vector3(.025f,.08f,.012f));
        MagicMR.RealityEditor.AlignFlowerBase(flower.transform,Vector3.zero);
        var light=new GameObject("Preview light").AddComponent<Light>();
        light.type=LightType.Directional; light.intensity=1.2f;
        light.transform.rotation=Quaternion.Euler(40,-35,0);
        RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Flat;
        RenderSettings.ambientLight=new Color(.5f,.5f,.5f);
        var camera=new GameObject("Preview camera").AddComponent<Camera>();
        camera.orthographic=true;
        camera.nearClipPlane=.005f; camera.farClipPlane=2;
        camera.clearFlags=CameraClearFlags.SolidColor; camera.backgroundColor=new Color(.055f,.092f,.125f);
        Capture(camera,"compact-flower-preview",new Vector3(.085f,.128f,-.30f),.061f,.085f);
        Capture(camera,"flower-heart",new Vector3(.015f,.38f,-.18f),.091f,.077f);
        Capture(camera,"flower-side",new Vector3(-.28f,.11f,-.12f),.061f,.085f);
        if(ShaderUtil.ShaderHasError(Shader.Find("MagicMR/FlowerVertexLit"))) throw new Exception("Flower shader error");
        CheckFlowerCoverage(flower.transform);
        StereoIntegrationChecks.Run();
        Debug.Log("COMPACT_FLOWER_PREVIEW_PASS");
    }
    static void CheckFlowerCoverage(Transform flower)
    {
        // Challenge the core alone with all eight corners of a full rectangular
        // lighter, even where the rounded mesh would normally provide more clearance.
        var body=GameObject.CreatePrimitive(PrimitiveType.Cube);
        var origin=flower.position;
        var rotation=flower.rotation;
        var size=new Vector3(.025f,.08f,.012f);
        var flags=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
        var type=typeof(MagicMR.RealityEditor);
        try
        {
            body.transform.position=new Vector3(.23f,.47f,-.39f);
            body.transform.localScale=size;
            var editor=body.AddComponent<MagicMR.RealityEditor>();
            type.GetMethod("CacheRenderers",flags).Invoke(editor,null);
            var stem=flower.Find("Stem");
            var mesh=stem.GetComponent<MeshFilter>().sharedMesh;
            var clearance=float.MaxValue;
            foreach(var pose in new[]{Quaternion.identity,Quaternion.Euler(34,71,-21),Quaternion.Euler(-62,45,49)})
            foreach(float zoom in new[]{1f,3f})
            {
                body.transform.rotation=pose;
                body.transform.localScale=size*zoom;
                type.GetField("m_CurrentScaleMultiplier",flags).SetValue(editor,zoom);
                type.GetMethod("MeasureFlowerSupport",flags).Invoke(editor,null);
                var foot=(Vector3)type.GetField("m_FlowerSupportPoint",flags).GetValue(editor);
                var measured=(Vector3)type.GetField("m_FlowerLighterSize",flags).GetValue(editor);
                if(Vector3.Distance(measured,size)>.00001f || Vector3.Distance(foot,body.transform.position-pose*Vector3.up*.04f)>.00001f)
                    throw new Exception("Flower lost the registered physical dimensions after tilt or zoom");
                flower.rotation=pose;
                MagicMR.RealityEditor.CoverLighterWithStem(flower,measured);
                MagicMR.RealityEditor.AlignFlowerBase(flower,foot);
                for(int step=0;step<72;step++)
                {
                    for(int corner=0;corner<8;corner++)
                    {
                        var sign=new Vector3((corner&1)==0?-1:1,(corner&2)==0?-1:1,(corner&4)==0?-1:1);
                        var p=stem.InverseTransformPoint(body.transform.position+pose*Vector3.Scale(size,sign)*.5f);
                        float margin=(mesh.bounds.extents.x*Mathf.Cos(Mathf.PI/48)-new Vector2(p.x,p.z).magnitude)*stem.lossyScale.x;
                        clearance=Mathf.Min(clearance,margin);
                        if(margin<.0018f || p.y<-.00001f || p.y>mesh.bounds.max.y)
                            throw new Exception("Lighter corner escaped the covered volume");
                    }
                    flower.RotateAround(foot,flower.up,5);
                }
            }
            Debug.Log($"FLOWER_COVERAGE_PASS 432 orientations, minimum radial margin {clearance*1000:F2} mm");
        }
        finally
        {
            UnityEngine.Object.DestroyImmediate(body);
            flower.SetPositionAndRotation(origin,rotation);
        }
    }
    static void Capture(Camera camera,string name,Vector3 eye,float center,float size)
    {
        camera.transform.position=eye;
        camera.transform.LookAt(Vector3.up*center);
        camera.orthographicSize=size;
        var rt=new RenderTexture(1440,1440,24){antiAliasing=4}; camera.targetTexture=rt;
        var previous=RenderTexture.active;
        try
        {
            camera.Render(); RenderTexture.active=rt;
            var texture=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
            texture.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0); texture.Apply();
            Directory.CreateDirectory(".codex-tmp");
            File.WriteAllBytes(".codex-tmp/"+name+".png",texture.EncodeToPNG());
            UnityEngine.Object.DestroyImmediate(texture);
        }
        finally { camera.targetTexture=null; RenderTexture.active=previous; UnityEngine.Object.DestroyImmediate(rt); }
    }
    sealed class Geometry
    {
        public readonly List<Vector3> vertices=new();
        public readonly List<Color> colors=new();
        readonly List<Vector4> surface=new();
        public readonly List<int> triangles=new();
        public void Grid(int rows,int columns,Func<float,float,Vector3> point,Func<float,float,Color> color,
                         int kind=0, float phase=0)
        {
            int start=vertices.Count;
            for(int y=0;y<=rows;y++) for(int x=0;x<=columns;x++)
            {
                float t=(float)y/rows,w=(float)x/columns;
                vertices.Add(point(t,w)*.001f); // Sculpt in millimetres, store in metres.
                colors.Add(color(t,w).linear);
                surface.Add(new Vector4(t,w*2-1,kind,phase));
            }
            for(int y=0;y<rows;y++) for(int x=0;x<columns;x++)
            {
                int a=start+y*(columns+1)+x,b=a+columns+1;
                triangles.AddRange(new[]{a,b,a+1,a+1,b,b+1});
            }
        }
        public Mesh Save(string name)
        {
            foreach(var v in vertices) if(!float.IsFinite(v.sqrMagnitude)) throw new Exception("Nonfinite flower geometry: "+name);
            string path=$"{Folder}/{name}.asset";
            var mesh=AssetDatabase.LoadAssetAtPath<Mesh>(path);
            if(mesh==null) { mesh=new Mesh(); AssetDatabase.CreateAsset(mesh,path); }
            mesh.Clear(); mesh.name=name; mesh.SetVertices(vertices); mesh.SetColors(colors);
            mesh.SetUVs(0,surface);
            mesh.SetTriangles(triangles,0); mesh.RecalculateNormals(); mesh.RecalculateBounds();
            EditorUtility.SetDirty(mesh); return mesh;
        }
    }
    static void Part(Transform parent,string name,Geometry geometry,Material material)
    {
        var go=new GameObject(name); go.transform.SetParent(parent,false);
        go.AddComponent<MeshFilter>().sharedMesh=geometry.Save(name);
        go.AddComponent<MeshRenderer>().sharedMaterial=material;
    }
    [MenuItem("Bridge/Rebuild Compact Flower")]
    public static void Generate()
    {
        Directory.CreateDirectory(Folder); AssetDatabase.Refresh();
        var shader=Shader.Find("MagicMR/FlowerVertexLit");
        if(shader==null) throw new Exception("Flower shader unavailable");
        string matPath=Folder+"/FlowerGradient.mat";
        var material=AssetDatabase.LoadAssetAtPath<Material>(matPath);
        if(material==null) { material=new Material(shader); AssetDatabase.CreateAsset(material,matPath); }
        material.shader=shader; EditorUtility.SetDirty(material);
        // Edit the original root to retain its fileID and all scene references.
        var root=PrefabUtility.LoadPrefabContents(Prefab);
        try
        {
            while(root.transform.childCount>0) UnityEngine.Object.DestroyImmediate(root.transform.GetChild(0).gameObject);
            root.transform.localScale=Vector3.one;
            Part(root.transform,"Stem",Stem(),material);
            Part(root.transform,"Leaves",Foliage(),material);
            var bloom=new GameObject("Blossom").transform;
            bloom.SetParent(root.transform,false);
            bloom.localPosition=Vector3.up*.061f;
            bloom.localRotation=Quaternion.Euler(-22,0,0);
            bloom.localScale=Vector3.one*1.6f;
            Part(bloom,"LayeredPetals",Corolla(),material);
            Part(bloom,"GoldenStamens",Heart(),material);
            var basePoint=new GameObject("Base"); basePoint.transform.SetParent(root.transform,false);
            PrefabUtility.SaveAsPrefabAsset(root,Prefab);
        }
        finally { PrefabUtility.UnloadPrefabContents(root); }
        AssetDatabase.SaveAssets();
        Debug.Log("COMPACT_FLOWER_GENERATED");
    }
}
