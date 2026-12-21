using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using static UnityEngine.Mathf;

// One continuous unwrap from the rear seam around both broad faces. All relief
// is baked in the editor; no mesh generation, noise loops or texture reads on CPU in MR.
internal static class LighterCharSculpt
{
    const int MapSize = 1024, Sides = 128, Rows = 116;
    const float Perimeter = 4 * LighterForm.Quarter;
    static readonly Vector3 Units = new Vector3(25,80,12);
    static Vector3 Local(Vector3 mm) => new Vector3(mm.x/Units.x,mm.y/Units.y,mm.z/Units.z);
    static float Ramp(float a, float b, float x) => SmoothStep(0,1,InverseLerp(a,b,x));
    static float Noise(float x,float y) => PerlinNoise(x+63.8f,y+71.1f);
    static float Cloud(float x, float y, float scale)
    {
        float a = Noise(x*scale,y*scale);
        if (x < Perimeter-10) return a;
        return Lerp(a,Noise((x-Perimeter)*scale,y*scale),Ramp(Perimeter-10,Perimeter,x));
    }

    sealed class Fractures
    {
        readonly int columns;
        readonly float pitch;
        readonly Vector2[,] seeds;
        public Fractures(int count,float spacing, System.Random random)
        {
            columns=count; pitch=spacing;
            seeds=new Vector2[count,CeilToInt(64/spacing)+10];
            for(int x=0;x<count;x++) for(int y=0;y<seeds.GetLength(1);y++)
                seeds[x,y]=new Vector2((float)random.NextDouble(),(float)random.NextDouble());
        }
        public float Gap(float x,float y)
        {
            x*=columns/Perimeter; y=y/pitch+4;
            int ix=FloorToInt(x),iy=FloorToInt(y);
            float first=100,second=100;
            for(int j=iy-1;j<=iy+1;j++) for(int i=ix-1;i<=ix+1;i++)
            {
                Vector2 seed=seeds[(i+columns)%columns,j];
                float dx=x-i-seed.x,dy=y-j-seed.y,d=dx*dx+dy*dy;
                if(d<first){second=first;first=d;}else if(d<second)second=d;
            }
            return Sqrt(second)-Sqrt(first);
        }
    }

    public static Texture2D Bake(string path)
    {
        var rng=new System.Random(729);
        var plates=new Fractures(11,9.4f,rng);
        var flakes=new Fractures(32,3.15f,rng);
        var tex=new Texture2D(MapSize,MapSize,TextureFormat.RGBA32,false,true);
        var pixels=new Color32[MapSize*MapSize];
        for(int y=0;y<MapSize;y++) for(int x=0;x<MapSize;x++)
        {
            float u=(x+.5f)/MapSize, v=(y+.5f)/MapSize;
            float s=u*Perimeter, h=v*63;
            float mass=Cloud(s,h,.102f), plume=Cloud(s,h*.62f,.19f);
            float mid=Cloud(s,h,.54f), grit=Cloud(s,h,1.75f);
            float grain=(float)rng.NextDouble();
            float warp=(mid-.5f)*.91f+(grit-.5f)*.38f;
            float a=s+(mass-.5f)*4.6f+warp;
            float b=h+(Cloud(s,h,.16f)-.5f)*4.7f+warp*.68f;
            float gap=plates.Gap(a,b);
            float fine=flakes.Gap(a+.5f*warp,b);
            float open=Ramp(.14f,.61f,plume+.22f*(mid-.5f));
            float crack=(1-Ramp(.009f,.13f,gap))*open;
            float split=(1-Ramp(.016f,.14f,fine))*Ramp(.34f,.76f,mid+mass*.25f);
            float ash=Ramp(.38f,.83f,.51f*mass+.31f*mid+.18f*grit+.13f*v+.13f*(grain-.5f));
            float curl=Exp(-Abs(gap-.14f)*13)*open;
            float flake=Clamp01(.16f+.33f*plume+.25f*mass+.14f*mid+.09f*grit+.09f*grain
                                +.19f*curl-.43f*crack-.18f*split);
            // Linear mask channels: ash, fissures, heat distribution and physical height.
            pixels[y*MapSize+x]=new Color(Clamp01(ash+.14f*curl+.06f*grain),
                Clamp01(crack+.51f*split),Clamp01(.64f*plume+.36f*mid),flake);
        }
        tex.SetPixels32(pixels);tex.Apply();
        BuildShell(tex);
        System.IO.File.WriteAllBytes(path,tex.EncodeToPNG());
        UnityEngine.Object.DestroyImmediate(tex);
        AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);
        var importer=(TextureImporter)AssetImporter.GetAtPath(path);
        importer.sRGBTexture=false;
        importer.wrapModeU=TextureWrapMode.Repeat;
        importer.wrapModeV=TextureWrapMode.Mirror;
        importer.alphaSource=TextureImporterAlphaSource.FromInput;
        importer.textureCompression=TextureImporterCompression.Uncompressed;
        importer.SaveAndReimport();
        return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
    }

    static Vector3 Skin(float u,float v,out Vector3 normal)
    {
        var p=LighterForm.Surface(u,v,out normal);
        // Bridge the fine mould seam and keep the relief clear of the smooth bevel.
        float edge=Min(v,1-v)*63;
        return p+normal*(.115f*Ramp(0,.55f,edge)*(1-Ramp(2,3,edge)));
    }

    static void BuildShell(Texture2D map)
    {
        var verts=new List<Vector3>();
        var uv=new List<Vector2>();
        var growth=new List<Vector4>();
        var indices=new List<int>();
        void Add(Vector3 basePoint,Vector3 delta,float u,float v,bool outer=true)
        {
            verts.Add(Local(basePoint+delta));
            var d=Local(delta);
            uv.Add(new Vector2(u,v));growth.Add(new Vector4(d.x,d.y,d.z,outer ? 1 : 0));
        }
        void Join(int start,int width,int rows)
        {
            for(int y=0;y<rows;y++)for(int i=0;i<width;i++)
            {
                int a=start+y*(width+1)+i,b=a+width+1;
                indices.AddRange(new[]{a,b,a+1,a+1,b,b+1});
            }
        }
        float Relief(Color mask,float v) =>
            (.085f+Pow(mask.a,2.5f)*1.52f+.32f*Ramp(.51f,.83f,mask.b))
            *Ramp(0,.11f,v)*(1-Ramp(.953f,1,v))*(.69f+.52f*v);
        for(int y=0;y<=Rows;y++)for(int x=0;x<=Sides;x++)
        {
            float u=(float)x/Sides,v=(float)y/Rows;
            var p=Skin(u,v,out var n);
            Add(p,n*Relief(map.GetPixelBilinear(u,v),v),u,v);
        }
        Join(0,Sides,Rows);
        // Include the complete factory mesh underneath the displaced surface.
        // Its triangles also close the ends and keep the silhouette intact at every phase.
        var core=AssetDatabase.LoadAssetAtPath<Mesh>("Assets/MagicMR/LighterGeometry/RoundedBody.asset");
        int offset=verts.Count;
        foreach(var p in core.vertices)
        {
            var mm=Vector3.Scale(p,Units);
            // The original cap fans and broad faces cross the rear UV seam.
            // Project the core separately so no triangle interpolates across a full wrap.
            Add(mm,Vector3.zero,(mm.x+.47f*mm.z)/Perimeter+.5f,(mm.y+40+.83f*mm.z)/63,false);
        }
        foreach(int i in core.triangles)indices.Add(offset+i);

        // Small lifted lips and blisters interrupt the silhouette near the hottest shoulder.
        var random=new System.Random(77);
        for(int i=0;i<48;i++)
        {
            float u0=(float)random.NextDouble(),v0=.13f+.76f*Pow((float)random.NextDouble(),.68f);
            float width=1.2f+2.35f*(float)random.NextDouble(),height=1.9f+3.9f*(float)random.NextDouble();
            float tilt=(float)random.NextDouble()-.5f;
            int start=verts.Count;
            for(int j=0;j<=6;j++)for(int k=0;k<=8;k++)
            {
                float t=j/6f,w=k/4f-1;
                float u=u0+(width*w*(.33f+.13f*Sin(t*PI))+tilt*t*1.6f)/Perimeter;
                float v=v0+height*(t-.5f-.13f*w*w)/63;
                Vector3 p=Skin(u,v,out var n);
                float lip=Pow(Max(0,1-w*w),.65f)*Pow(Sin(t*PI*.94f),.8f);
                float lift=Relief(map.GetPixelBilinear(u,v),v)+lip*(.35f+.46f*t)-.13f;
                Add(p,n*lift,u,v);
            }
            Join(start,8,6);
        }
        const string path="Assets/Resources/MagicMR/CharredBody.asset";
        var mesh=AssetDatabase.LoadAssetAtPath<Mesh>(path);
        if(mesh==null){mesh=new Mesh();AssetDatabase.CreateAsset(mesh,path);}
        mesh.Clear();mesh.name="CharredBody";mesh.SetVertices(verts);mesh.SetUVs(0,uv);
        mesh.SetUVs(1,growth);mesh.SetTriangles(indices,0);mesh.RecalculateNormals();mesh.RecalculateBounds();
        var normals=mesh.normals;
        Array.Copy(core.normals,0,normals,offset,core.vertexCount);
        for(int row=0;row<=Rows;row++)
        {
            int i=row*(Sides+1);
            normals[i]=normals[i+Sides]=(normals[i]+normals[i+Sides]).normalized;
        }
        mesh.normals=normals;
        EditorUtility.SetDirty(mesh);
        Debug.Log($"CHAR_SHELL vertices={verts.Count} triangles={indices.Count/3} core={core.vertexCount}");
    }
}
