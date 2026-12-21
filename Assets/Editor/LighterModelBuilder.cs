using System;
using System.IO;
using UnityEditor;
using UnityEngine;

public static class LighterModelBuilder
{
    const string Folder="Assets/MagicMR/LighterGeometry";
    static readonly Vector3 Units=new Vector3(.025f,.08f,.012f);
    static Material Material(string name,Color color,float metallic,float smoothness,int finish)
    {
        string path=Folder+"/"+name+".mat";
        var m=AssetDatabase.LoadAssetAtPath<Material>(path);
        var shader=Shader.Find("MagicMR/LighterFinish");
        if(shader==null)throw new Exception("Lighter finish shader missing");
        if(m==null){m=new Material(shader);AssetDatabase.CreateAsset(m,path);}
        m.shader=shader;
        m.SetColor("_BaseColor",color);
        m.SetFloat("_Metallic",metallic);
        m.SetFloat("_Smoothness",smoothness);
        m.SetFloat("_Finish",finish);
        EditorUtility.SetDirty(m); return m;
    }
    static void Part(Transform parent,string name,Mesh mesh,Material material)
    {
        var go=new GameObject(name);go.transform.SetParent(parent,false);
        go.AddComponent<MeshFilter>().sharedMesh=mesh;go.AddComponent<MeshRenderer>().sharedMaterial=material;
    }
    public static void Apply(GameObject root)
    {
        Directory.CreateDirectory(Folder);AssetDatabase.Refresh();
        foreach(string old in new[]{"LighterCap","LighterWheel","RealisticDetails"})
        {var child=root.transform.Find(old);if(child!=null)UnityEngine.Object.DestroyImmediate(child.gameObject);}
        // Keep asset names and component counts stable for the tracking scenes.
        var body=Material("BlueGlossPlastic",new Color(1f,.24f,.015f),0,.83f,0);
        var metal=Material("BrushedSteel",new Color(.76f,.79f,.82f),.86f,.61f,1);
        var dark=Material("DarkRecess",new Color(.13f,.135f,.15f),.1f,.38f,2);
        var red=Material("IgnitionLever",new Color(.71f,.075f,.026f),0,.52f,3);
        root.GetComponent<MeshFilter>().sharedMesh=LighterForm.Body();
        root.GetComponent<MeshRenderer>().sharedMaterial=body;
        var group=new GameObject("RealisticDetails").transform;group.SetParent(root.transform,false);
        Part(group,"Collar",LighterForm.Collar(),dark);
        Part(group,"WindShield",LighterForm.Shield(),metal);
        Part(group,"FlintWheel",LighterForm.Wheel(),metal);
        Part(group,"ThumbLever",LighterForm.Button(),red);
        for(int i=0;i<5;i++)Part(group,"Vent"+i,LighterForm.Vent(i),dark);
        Part(group,"BaseSeam",LighterForm.Foot(),dark);
        var collider=root.GetComponent<BoxCollider>();
        if(collider!=null){collider.center=Vector3.zero;collider.size=Vector3.one;}
        AssetDatabase.SaveAssets();
    }
    public static void Preview()
    {
        FlowerModelBuilder.Preview();
        var old=UnityEngine.Object.FindFirstObjectByType<Camera>();
        var flower=GameObject.Find("Flower(Clone)"); if(flower!=null)UnityEngine.Object.DestroyImmediate(flower);
        var root=GameObject.CreatePrimitive(PrimitiveType.Cube);root.name="Lighter preview";root.transform.localScale=Units;
        Apply(root);root.transform.position=Vector3.up*.04f;
        UnityEngine.Object.FindFirstObjectByType<Light>().transform.rotation=Quaternion.Euler(35,145,0);
        old.transform.position=new Vector3(.085f,.075f,.20f);old.transform.LookAt(Vector3.up*.041f);old.orthographicSize=.052f;
        var rt=new RenderTexture(800,1000,24);old.targetTexture=rt;var previous=RenderTexture.active;
        try
        {
            old.Render();old.Render();RenderTexture.active=rt;
            var tex=new Texture2D(800,1000,TextureFormat.RGB24,false);tex.ReadPixels(new Rect(0,0,800,1000),0,0);tex.Apply();
            File.WriteAllBytes(".codex-tmp/realistic-lighter-preview.png",tex.EncodeToPNG());UnityEngine.Object.DestroyImmediate(tex);
        }
        finally{old.targetTexture=null;RenderTexture.active=previous;UnityEngine.Object.DestroyImmediate(rt);}
        root.SetActive(false);
        var editor=root.AddComponent<MagicMR.RealityEditor>();
        var support=new Vector3(.2f,.7f,-.1f);
        editor.RegisterVisualBounds(support,.08f);
        var all=root.GetComponentsInChildren<MeshRenderer>(true);
        Bounds bounds=all[0].bounds;
        foreach(var renderer in all) bounds.Encapsulate(renderer.bounds);
        if(Mathf.Abs(bounds.min.y-support.y)>.0001f || Mathf.Abs(bounds.size.y-.08f)>.0001f)
            throw new Exception("Detailed lighter lost height or bottom registration");
        var bodyMaterial=root.GetComponent<MeshRenderer>().sharedMaterial;
        root.transform.position+=Vector3.right*.1f;
        editor.ResetTarget();
        if(root.GetComponent<MeshRenderer>().sharedMaterial!=bodyMaterial)
            throw new Exception("Detailed lighter reset lost its plastic material");
        Debug.Log("DETAILED_LIGHTER_REGISTRATION_PASS");
    }
    public static void PreviewAndBuild() { Preview(); BridgeStereoBuild.Build(); }
}
