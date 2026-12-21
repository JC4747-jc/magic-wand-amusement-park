using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Perception
{
    // Single opaque draw for both eyes. Units are fractions of the registered
    // lighter height, with the camera on -Z. The torso is left open for passthrough.
    public sealed partial class LighterLifeMesh : System.IDisposable
    {
        const int Sides = 12;
        readonly List<Vector3> vertices = new(10000), normals = new(10000);
        readonly List<Color32> colors = new(10000);
        readonly List<int> indices = new(60000);
        readonly Vector2[] circle = new Vector2[Sides];
        readonly Mesh mesh;
        readonly Material material;
        public readonly Transform Root;
        public readonly MeshRenderer Renderer;

        public LighterLifeMesh()
        {
            for (int j = 0; j < Sides; j++)
            {
                float a = j * 2 * Mathf.PI / Sides;
                circle[j] = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
            }
            var go = new GameObject("Life / face, gloves and sneakers");
            Root = go.transform;
            mesh = new Mesh { name = "Living lighter" };
            mesh.MarkDynamic();
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            Renderer = go.AddComponent<MeshRenderer>();
            Renderer.shadowCastingMode = ShadowCastingMode.Off;
            Renderer.receiveShadows = false;
            material = new Material(Resources.Load<Shader>("LighterLife"));
            Renderer.sharedMaterial = material;
        }

        public void Dispose()
        {
            void Release(Object obj)
            {
                if (Application.isPlaying) Object.Destroy(obj);
                else Object.DestroyImmediate(obj);
            }
            if (Root) Release(Root.gameObject);
            Release(mesh);
            Release(material);
        }

        void Join()
        {
            int start = vertices.Count - 2 * Sides;
            for (int j = 0; j < Sides; j++)
            {
                int p = start + j, q = start + (j + 1) % Sides;
                indices.Add(p); indices.Add(q); indices.Add(p + Sides);
                indices.Add(p + Sides); indices.Add(q); indices.Add(q + Sides);
            }
        }

        void Ball(Vector3 centre, float x, float y, float z, Color32 color, Quaternion rotation = default)
        {
            if (rotation.Equals(default(Quaternion))) rotation = Quaternion.identity;
            Vector3 a = rotation * Vector3.right, b = rotation * Vector3.up, c = rotation * Vector3.forward;
            for (int i = 0; i <= 8; i++)
            {
                float angle = i * Mathf.PI / 8;
                float r = Mathf.Sin(angle), h = Mathf.Cos(angle);
                for (int j = 0; j < Sides; j++)
                {
                    float u = circle[j].x * r, v = circle[j].y * r;
                    vertices.Add(centre + a * (x * u) + b * (y * h) + c * (z * v));
                    normals.Add((a * (u / x) + b * (h / y) + c * (v / z)).normalized);
                    colors.Add(color);
                }
                if (i != 0) Join();
            }
        }

        // Quadratic centreline for an elbow, knee or face stroke.
        void Curve(Vector3 a, Vector3 b, Vector3 c, float radius, Color32 color, float taper = 0)
        {
            Vector3 lateral = Vector3.Cross(b - a, Vector3.forward);
            if (lateral.sqrMagnitude < .000001f) lateral = Vector3.Cross(b - a, Vector3.right);
            for (int i = 0; i <= 8; i++)
            {
                float t = i * .125f;
                Vector3 p = Vector3.Lerp(a, b, t), q = Vector3.Lerp(b, c, t);
                Vector3 centre = Vector3.Lerp(p, q, t);
                Vector3 tangent = (q - p).normalized;
                Vector3 cross = Vector3.Cross(tangent, lateral).normalized;
                lateral = Vector3.Cross(cross, tangent).normalized;
                float w = radius * (1 - taper * Mathf.Abs(t * 2 - 1));
                for (int j = 0; j < Sides; j++)
                {
                    Vector3 n = lateral * circle[j].x + cross * circle[j].y;
                    vertices.Add(centre + w * n);
                    normals.Add(n);
                    colors.Add(color);
                }
                if (i != 0) Join();
            }
        }

        public void Draw(LighterLifeMotion motion, Vector3 centre, Quaternion facing, float height, float width)
        {
            vertices.Clear(); normals.Clear(); colors.Clear(); indices.Clear();
            Quaternion pose = facing * Quaternion.AngleAxis(-motion.Tilt, Vector3.forward);
            Root.SetPositionAndRotation(centre - pose * Vector3.up * (.5f * height), pose);
            Root.localScale = Vector3.one * height;
            Vector3 stride = Quaternion.Inverse(pose) * motion.Stride;
            Vector3 drag = Quaternion.Inverse(pose) * motion.Drag;
            float half = Mathf.Clamp(.5f * width / height, .114f, .178f);
            for (int s = -1; s <= 1; s += 2)
            {
                Arm(s, half, motion, stride, drag);
                Leg(s, half, motion, stride, drag);
            }
            Face(motion, half, stride);
            mesh.Clear();
            mesh.SetVertices(vertices);
            mesh.SetNormals(normals);
            mesh.SetColors(colors);
            mesh.SetTriangles(indices, 0, false);
            mesh.bounds = new Bounds(new Vector3(0, .4f, 0), new Vector3(1.8f, 1.8f, 1.5f));
        }
    }
}
