using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace MagicMR
{
    // One world-space mesh for both eyes. No per-spark objects or generated textures.
    sealed class SpellMesh : System.IDisposable
    {
        readonly List<Vector3> points = new(4096);
        readonly List<Vector3> uv = new(4096);
        readonly List<Color32> colors = new(4096);
        readonly List<int> indices = new(6144);
        readonly Mesh mesh;
        readonly MeshRenderer renderer;
        readonly Material material;
        public Vector3 right, up, forward;
        public const float Tau = Mathf.PI * 2;

        public SpellMesh(Transform owner, Shader shader)
        {
            mesh = new Mesh { name = "Stardust" };
            mesh.MarkDynamic();
            material = new Material(shader);
            var root = new GameObject("Stardust / hand and flight");
            root.transform.SetParent(owner, false);
            root.AddComponent<MeshFilter>().sharedMesh = mesh;
            renderer = root.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = material;
            renderer.shadowCastingMode = ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            renderer.lightProbeUsage = LightProbeUsage.Off;
            renderer.reflectionProbeUsage = ReflectionProbeUsage.Off;
            renderer.enabled = false;
        }

        public void Begin(Transform camera)
        {
            right = camera ? camera.right : Vector3.right;
            up = camera ? camera.up : Vector3.up;
            forward = Vector3.Cross(right, up);
            points.Clear(); uv.Clear(); colors.Clear(); indices.Clear();
        }

        public void Hide() { if (renderer) renderer.enabled = false; }

        public void Upload()
        {
            if (points.Count == 0) { Hide(); return; }
            var local = renderer.transform.worldToLocalMatrix;
            for (int i = 0; i < points.Count; i++) points[i] = local.MultiplyPoint3x4(points[i]);
            mesh.Clear();
            mesh.SetVertices(points);
            mesh.SetColors(colors);
            mesh.SetUVs(0, uv);
            mesh.SetTriangles(indices, 0, true);
            renderer.enabled = true;
        }

        public void Dispose()
        {
            void Release(Object obj)
            {
                if (Application.isPlaying) Object.Destroy(obj);
                else Object.DestroyImmediate(obj);
            }
            if (renderer) Release(renderer.gameObject);
            Release(material);
            Release(mesh);
        }

        public Vector3 Radial(float a) => right * Mathf.Cos(a) + up * Mathf.Sin(a);
        public static Color Tint(Color c, float alpha) { c.a *= Mathf.Clamp01(alpha); return c; }

        void Vertex(Vector3 p, Color c, float x, float y, float mode)
        {
            points.Add(p); colors.Add(c); uv.Add(new Vector3(x, y, mode));
        }

        void Join()
        {
            int i = points.Count - 4;
            indices.Add(i); indices.Add(i+1); indices.Add(i+2);
            indices.Add(i+2); indices.Add(i+1); indices.Add(i+3);
        }

        // UV.z selects the feathered ribbon, star, soft mote or solid facet.
        public void Star(Vector3 p, float radius, Color c, float angle = 0, bool mote = false)
        {
            if (radius < .0001f || c.a < .004f) return;
            var x = Radial(angle)*radius;
            var y = Radial(angle+Mathf.PI*.5f)*radius;
            float mode = mote ? 2 : 1;
            Vertex(p-x-y,c,-1,-1,mode); Vertex(p+x-y,c,1,-1,mode);
            Vertex(p-x+y,c,-1,1,mode); Vertex(p+x+y,c,1,1,mode);
            Join();
        }

        // Width includes the soft halo. Skip segments parallel to the viewing axis.
        public void Line(Vector3 a, Vector3 b, float width, Color c, float endRatio = 1)
        {
            Vector3 normal = Vector3.Cross(forward, b-a);
            if (normal.sqrMagnitude < 1e-10f || c.a < .004f) return;
            normal = normal.normalized * (width*.5f);
            Vertex(a-normal,c,0,-1,0); Vertex(a+normal,c,0,1,0);
            normal *= endRatio;
            Vertex(b-normal,c,1,-1,0); Vertex(b+normal,c,1,1,0);
            Join();
        }

        public void Ring(Vector3 p, float radius, Color c, float width = .002f,
            float angle = 0, int sides = 36, float squash = 1, float arc = 1)
        {
            var last = p + right * radius;
            for (int i=0; i<=sides; i++)
            {
                float a = angle + Tau * i / sides * arc;
                var next = p + radius*(right*Mathf.Cos(a) + up*(squash*Mathf.Sin(a)));
                if (i>0) Line(last,next,width,c);
                last = next;
            }
        }

        public void Cube(Vector3 p, float size, float yaw, Color c)
        {
            var x = (right*Mathf.Cos(yaw) + forward*Mathf.Sin(yaw)) * size;
            var y = (up*.91f + forward*.41f)*size;
            var z = Vector3.Cross(x, y).normalized * size;
            x = Vector3.Cross(y,z).normalized * size;
            var corner = p - (x+y+z)*.5f;
            float w = Mathf.Clamp(size*.19f,.0014f,.0029f);
            for (int i=0; i<4; i++)
            {
                int j = i%2, k = i/2;
                Vector3 a = corner+y*j+z*k, b = corner+x*j+z*k, d = corner+x*j+y*k;
                Line(a,a+x,w,c); Line(b,b+y,w,c); Line(d,d+z,w,c);
            }
        }

        // A folded teardrop with a bright vein, rolled around the long axis.
        public void Petal(Vector3 p, float length, float angle, float roll, Color c)
        {
            Vector3 axis = Radial(angle), side = Radial(angle+Mathf.PI*.5f);
            Vector3 wing = side*Mathf.Cos(roll)+forward*Mathf.Sin(roll);
            var root = p - axis*(length*.4f);
            for (int sign=-1; sign<=1; sign+=2)
            {
                for (int i=0; i<=8; i++)
                {
                    float u = i/8f;
                    float bulge = Mathf.Sin(Mathf.PI*u);
                    Vector3 mid = root+axis*(u*length)-forward*(length*.16f*bulge);
                    var edge = mid + wing*(sign*length*.34f*Mathf.Sqrt(Mathf.Max(0,bulge))*u*(2-u));
                    var vein = Color.Lerp(c,new Color(1,.78f,.39f,c.a),1-u);
                    Vertex(mid,vein,0,0,3);
                    Vertex(edge,Tint(c,sign==1?.86f:.54f),0,0,3);
                    if (i>0) Join();
                }
            }
            Star(root+axis*length,.002f,c,angle,true);
        }

        public void Flake(Vector3 p, float radius, float turn, Color c)
        {
            Ring(p,radius*.48f,c,.0016f,turn,6);
            for (int i=0; i<6; i++)
            {
                float a = turn + i*Tau/6;
                var ray = Radial(a)*radius;
                Line(p,p+ray,.0026f,c,.35f);
                for (int sign=-1; sign<=1; sign+=2)
                {
                    var arm = Radial(a+sign*.85f)*radius;
                    Line(p+ray*.62f,p+ray*.62f+arm*.32f,.0019f,c,.35f);
                }
                Star(p+ray,.003f,c,a);
            }
        }
    }
}
