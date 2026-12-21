using System.Collections.Generic;
using UnityEngine;

namespace Perception
{
    // One immutable mesh for the whole cloud. The vertex shader moves every corner
    // of a given block with the same seed, so there are no per-cube GameObjects.
    public sealed class VoxelCloud
    {
        public const float FullAt=1.62f;
        // After opaque camera imagery, before the voxel mesh and other transparents.
        public const int FillQueue=2950;
        const int Columns=6, Rows=18, Depth=4;
        readonly GameObject root=new("Pixels / voxel lighter");
        readonly Mesh mesh;
        readonly Material blocks=new(Resources.Load<Shader>("VoxelBlocks"));
        readonly Texture2D palette=new(Columns,Rows,TextureFormat.RGBA32,false)
            { wrapMode=TextureWrapMode.Clamp, filterMode=FilterMode.Point, name="Pixels / casing palette" };
        readonly Color32[] cells=new Color32[Columns*Rows];
        public int Count => mesh.vertexCount/24;
        public VoxelCloud()
        {
            mesh=Build();
            root.AddComponent<MeshFilter>().sharedMesh=mesh;
            root.AddComponent<MeshRenderer>().sharedMaterial=blocks;
            blocks.SetTexture("_Palette",palette);
            Hide();
        }

        static Mesh Build()
        {
            var vertices=new List<Vector3>();
            var normals=new List<Vector3>();
            var uv=new List<Vector2>();
            var centres=new List<Vector4>();
            var randoms=new List<Vector4>();
            var indices=new List<int>();
            var random=new System.Random(2121);
            float Rand() => (float)random.NextDouble();
            Vector3[] axes={Vector3.right,Vector3.up,Vector3.forward};
            for(int y=0;y<Rows;y++)
            for(int x=0;x<Columns;x++)
            for(int z=0;z<Depth;z++)
            {
                if ((x==0 || x==Columns-1) && (z==0 || z==Depth-1)) continue;
                if (y==Rows-1 && (x<2 || x>4 || z==0 || z==Depth-1)) continue;
                var centre=new Vector4(x-2.5f,y+.5f,z-1.5f,Rand());
                var seed=new Vector4(Rand(),Rand(),Rand(),Rand());
                for(int face=0;face<6;face++)
                {
                    int axis=face%3;
                    var n=axes[axis]*(face<3?1:-1);
                    var u=axes[(axis+1)%3];
                    var v=Vector3.Cross(n,u);
                    int first=vertices.Count;
                    for(int k=0;k<4;k++)
                    {
                        float s=k==1 || k==2 ? 1 : -1;
                        float t=k>=2 ? 1 : -1;
                        vertices.Add((n+u*s+v*t)*.5f);
                        normals.Add(n);
                        uv.Add(new Vector2(s,t));
                        centres.Add(centre);
                        randoms.Add(seed);
                    }
                    indices.Add(first); indices.Add(first+1); indices.Add(first+2);
                    indices.Add(first); indices.Add(first+2); indices.Add(first+3);
                }
            }
            var m=new Mesh {name="Pixels / rigid cubes"};
            m.SetVertices(vertices); m.SetNormals(normals);
            m.SetUVs(0,uv); m.SetUVs(1,centres); m.SetUVs(2,randoms);
            m.SetTriangles(indices,0);
            // The mesh pivot stays at the lighter even when the palm moves away.
            m.bounds=new Bounds(Vector3.up*.18f,Vector3.one*1.25f);
            return m;
        }

        // Sample once at the start. Retain only 108 quantized swatches, shared by
        // the stereo mosaic and the visible faces of the extruded model.
        public void Capture(byte[] rgba,int stride,RiotStencil.Sheet sheet)
        {
            for(int y=0;y<Rows;y++)
            for(int x=0;x<Columns;x++)
            {
                Vector2 p=sheet.Pixel(.375f+.25f*(x+.5f)/Columns,.15f+.70f*(y+.5f)/Rows);
                int k=(479-Mathf.Clamp((int)p.y,0,479))*stride+4*Mathf.Clamp((int)p.x,0,639);
                float light=(rgba[k]*.22f+rgba[k+1]*.55f+rgba[k+2]*.23f)/255f;
                float h=Mathf.Round(Mathf.Clamp01(light*1.9f)*5)/5;
                int hash=(x*17+y*37+x*y*13)%41;
                Color c;
                if (y>=15)
                {
                    c=Color.Lerp(new Color(.19f,.17f,.14f),new Color(.99f,.96f,.86f),
                        Mathf.Clamp01(h+.12f*(hash%4)+(y==15?.22f:0)));
                    if (y==16 && x<2) c=new Color(1,.28f,.12f);
                }
                else
                {
                    float t=Mathf.Clamp01(.12f+h*.51f+.15f*y/Rows+.095f*(hash%4));
                    c=Color.Lerp(new Color(.87f,.50f,.015f),new Color(1,.96f,.14f),t);
                    if (hash==1 || hash==23) c=new Color(1,.97f,.51f);
                    if (hash==7 || hash==32) c=new Color(1,.62f,.04f);
                    if (hash==12 || hash==28) c=new Color(1,.87f,.025f);
                }
                cells[y*Columns+x]=c;
            }
            palette.SetPixels32(cells);
            palette.Apply(false);
        }

        public void DrawPatch(VoxelSession state,MeshRenderer patch,Material surface,Material fill,
            Texture left,Texture right)
        {
            bool cover=state.Form>=FullAt;
            var material=cover?fill:surface;
            if (patch.sharedMaterial!=material) patch.sharedMaterial=material;
            patch.enabled=true;
            if (cover) return;
            surface.SetTexture("_Palette",palette);
            surface.SetTexture("_Left",left);
            surface.SetTexture("_Right",right);
            surface.SetFloat("_Age",state.Form);
        }

        public void Draw(VoxelSession state,Vector3 bottom,float height,Quaternion facing)
        {
            if (!state.Active || state.Form<.63f) { Hide(); return; }
            root.SetActive(true);
            float turn=Mathf.SmoothStep(0,24,Mathf.InverseLerp(.95f,FullAt,state.Form));
            facing*=Quaternion.Euler(0,turn,0);
            root.transform.SetPositionAndRotation(bottom,facing);
            blocks.SetVector("_Motion",new Vector4(state.Form,state.Flight,state.Recall,height));
            blocks.SetVector("_Palm",Quaternion.Inverse(facing)*state.Offset);
        }

        public void Hide() => root.SetActive(false);
        public void Dispose()
        {
            static void Release(Object obj)
            {
                if (Application.isPlaying) Object.Destroy(obj); else Object.DestroyImmediate(obj);
            }
            Release(root); Release(mesh); Release(blocks); Release(palette);
        }
    }
}
