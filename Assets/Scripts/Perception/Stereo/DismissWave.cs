using UnityEngine;

namespace Perception
{
    // A single shared world-space sweep for all tabletop effects. It follows
    // the registered footprint without being parented to the scaled model.
    public sealed class DismissWave : System.IDisposable
    {
        public const float Duration = .60f;
        readonly GameObject root;
        readonly Material material;
        readonly Mesh mesh;
        float began;
        public bool Active => root && root.activeSelf;

        public DismissWave()
        {
            root = new GameObject("Clear / gold sweep");
            root.SetActive(false);
            const int n = 48;
            var points = new Vector3[(n+1)*2];
            var uv = new Vector2[points.Length];
            var tris = new int[n*6];
            for (int i=0; i<=n; i++)
            {
                float u = i/(float)n, a = u*2*Mathf.PI;
                int j = i*2;
                points[j] = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a));
                points[j+1] = points[j] + Vector3.up*1.22f;
                uv[j] = new Vector2(u,0);
                uv[j+1] = new Vector2(u,1.22f);
                if (i==n) break;
                int k = i*6;
                tris[k]=j; tris[k+1]=j+1; tris[k+2]=j+2;
                tris[k+3]=j+2; tris[k+4]=j+1; tris[k+5]=j+3;
            }
            mesh = new Mesh { name="Clear / band", vertices=points, uv=uv, triangles=tris };
            root.AddComponent<MeshFilter>().sharedMesh = mesh;
            var renderer = root.AddComponent<MeshRenderer>();
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            material = new Material(Resources.Load<Shader>("DismissWave"));
            renderer.sharedMaterial = material;
        }

        public void Begin(float now) { began = now; root.SetActive(true); }
        public void Hide() { if (root) root.SetActive(false); }

        public void Draw(Vector3 bottom,float height,float width,float now)
        {
            float t = (now-began)/Duration;
            if (t>=1 || t<0 || height<=0) { Hide(); return; }
            float r = Mathf.Clamp(width*.78f,height*.22f,height*.36f);
            root.transform.position = bottom;
            root.transform.localScale = new Vector3(r,height,r);
            material.SetFloat("_Progress",t);
        }

        public void Dispose()
        {
            void Release(Object obj)
            {
                if (Application.isPlaying) Object.Destroy(obj);
                else Object.DestroyImmediate(obj);
            }
            if (root) Release(root);
            Release(mesh);
            Release(material);
        }
    }
}
