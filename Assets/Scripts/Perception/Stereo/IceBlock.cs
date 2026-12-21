using UnityEngine;

namespace Perception
{
    // Adjacent wedges share their corners, including the uneven fracture planes.
    public sealed class IceBlock
    {
        // Seconds of visible growth. The three effects overlap at their boundaries.
        public const float BudsAt=.58f, MergeAt=1.55f, SealedAt=2.45f;
        public static float Seal(float age) => Mathf.InverseLerp(MergeAt,SealedAt,age);
        public static void DrawFrost(Material material,Texture left,Texture right,float age)
        {
            material.SetTexture("_Left",left);
            material.SetTexture("_Right",right);
            material.SetFloat("_Spread",Mathf.Clamp01(age/1.05f));
            material.SetFloat("_Seal",Seal(age));
        }

        const int Count=32;
        readonly Transform root=new GameObject("Ice / crystal").transform;
        public Transform Root => root;
        readonly Transform[] pieces=new Transform[Count];
        readonly Mesh[] meshes=new Mesh[Count];
        readonly Vector3[] centres=new Vector3[Count];
        readonly Material frost=new Material(Resources.Load<Shader>("IceCrystal"));
        readonly MeshRenderer buds;
        readonly Mesh needles;
        readonly Material growth=new Material(Resources.Load<Shader>("IceBuds"));
        static readonly Vector2[] rim={
            new(-.22f,-.30f),new(.21f,-.30f),new(.30f,-.19f),new(.30f,.22f),
            new(.20f,.30f),new(-.19f,.30f),new(-.30f,.21f),new(-.30f,-.21f)};
        static Vector3 Corner(int layer,int side)
        {
            bool end=layer==0 || layer==4;
            var p=side<0 ? Vector2.zero : rim[side%8]*(end?.91f:1);
            float y=layer*.29f+(end?0:.078f*Mathf.Sin(layer*18+(side%8)*2.4f));
            return new Vector3(p.x,y,p.y);
        }

        public IceBlock()
        {
            int[] triangles={0,1,2,3,5,4,0,3,1,1,3,4,1,4,2,2,4,5,2,5,0,0,5,3};
            for(int n=0;n<Count;n++)
            {
                int layer=n/8, side=n%8;
                var verts=new Vector3[triangles.Length];
                var bary=new Vector3[verts.Length];
                var indices=new int[verts.Length];
                var corners=new Vector3[6];
                for(int k=0;k<6;k++)
                {
                    corners[k]=Corner(layer+k/3,k%3==0?-1:side+k%3-1);
                    centres[n]+=corners[k]/6;
                }
                for(int k=0;k<verts.Length;k++)
                {
                    verts[k]=corners[triangles[k]]-centres[n];
                    bary[k][k%3]=1;
                    // Suppress the construction diagonal on each four-sided facet.
                    if(k>=6) bary[k][(k/3)%2==0?0:2]=1;
                    indices[k]=k;
                }
                var mesh=meshes[n]=new Mesh {name="Ice wedge",vertices=verts,triangles=indices};
                mesh.SetUVs(0,bary);
                mesh.RecalculateNormals();
                var obj=new GameObject("Crystal "+n);
                pieces[n]=obj.transform;
                obj.transform.SetParent(root,false);
                obj.AddComponent<MeshFilter>().sharedMesh=mesh;
                obj.AddComponent<MeshRenderer>().sharedMaterial=frost;
            }
            var sprout=new GameObject("Ice / faceted growth");
            sprout.transform.SetParent(root,false);
            needles=BuildBuds();
            sprout.AddComponent<MeshFilter>().sharedMesh=needles;
            buds=sprout.AddComponent<MeshRenderer>();
            buds.sharedMaterial=growth;
            Hide();
        }

        // One draw for all hexagonal prisms. Store a unit seed direction, attachment
        // height and per-crystal delay in UV0. Vertices are offsets from that seed.
        static Mesh BuildBuds()
        {
            const int count=64, sides=6;
            var verts=new Vector3[count*sides*9];
            var seeds=new Vector4[verts.Length];
            var indices=new int[verts.Length];
            var random=new System.Random(7281);
            float Pick() => (float)random.NextDouble();
            int cursor=0;
            for (int j=0;j<count;j++)
            {
                float y=.038f+.91f*(j+Pick())/count;
                float angle=j*2.399963f+.24f*Pick();
                var radial=new Vector3(Mathf.Cos(angle),0,Mathf.Sin(angle));
                Vector3 tangent=Vector3.Cross(Vector3.up,radial);
                Vector3 axis=(radial*(.46f+Pick())+Vector3.up*(.54f+Pick())+tangent*(Pick()-.5f)).normalized;
                var seed=new Vector4(radial.x,y,radial.z,.6f*y+.13f*Pick());
                float length=Mathf.Min(.11f+.18f*Pick(),1.145f-y);
                float width=length*(.17f+.14f*Pick());
                var cross=Vector3.Cross(axis,tangent);
                Vector3 Ring(int i) => width*(tangent*Mathf.Cos(i*Mathf.PI/3)+cross*Mathf.Sin(i*Mathf.PI/3));
                void Add(Vector3 v)
                {
                    indices[cursor]=cursor;
                    seeds[cursor]=seed;
                    verts[cursor++]=v;
                }
                for (int i=0;i<sides;i++)
                {
                    Vector3 a=Ring(i), b=Ring(i+1);
                    Vector3 c=axis*length*.70f+a*.82f, d=axis*length*.70f+b*.82f;
                    Add(a); Add(b); Add(c);
                    Add(c); Add(b); Add(d);
                    Add(c); Add(d); Add(axis*length);
                }
            }
            var mesh=new Mesh { name="Ice / seed clusters",vertices=verts,triangles=indices };
            mesh.SetUVs(0,seeds);
            mesh.RecalculateNormals();
            mesh.bounds=new Bounds(Vector3.up*.55f,new Vector3(1.2f,1.5f,1.2f));
            return mesh;
        }

        public void Draw(Vector3 bottom,float height,float age,float t,float radius=.14f,Vector3 strike=default)
        {
            if(t>1.25f || (age<BudsAt && t<0)) { Hide(); return; }
            root.gameObject.SetActive(true);
            root.position=bottom;
            root.localScale=Vector3.one*height;
            float seal=t>=0 ? 1 : Seal(age);
            buds.enabled=seal<1;
            if (buds.enabled)
                growth.SetVector("_Growth",new Vector4((age-BudsAt)/(MergeAt-BudsAt),radius,seal,0));
            frost.SetFloat("_Freeze",seal);
            frost.SetVector("_BaseHeight",new Vector4(bottom.y,height,bottom.x,bottom.z));
            for(int n=0;n<Count;n++)
            {
                if (pieces[n].gameObject.activeSelf!=(seal>0)) pieces[n].gameObject.SetActive(seal>0);
                if (seal<=0) continue;
                Vector3 pos=centres[n];
                float scale=1;
                Quaternion spin=Quaternion.identity;
                if(t>=0)
                {
                    Vector3 radial=new Vector3(pos.x,0,pos.z).normalized;
                    float speed=1.1f+.85f*Mathf.Sin(n*32f);
                    float hop=6f+3f*Mathf.Cos(n*7f);
                    float g=9.81f/Mathf.Max(.04f,height);
                    float land=(hop+Mathf.Sqrt(hop*hop+2*g*pos.y))/g;
                    float flight=Mathf.Min(t,land);
                    pos+=radial*(4*speed*flight+.16f*(1-Mathf.Exp(-8*t)));
                    pos+=strike*(3f*flight);
                    pos.y=Mathf.Max(.085f,pos.y+hop*flight-.5f*g*flight*flight);
                    if(t>land) pos.y+=.12f*Mathf.Abs(Mathf.Sin((t-land)*26))*Mathf.Exp(-9*(t-land));
                    spin=Quaternion.AngleAxis((420+n*21)*flight,Vector3.Cross(radial,Vector3.up));
                    scale=1-Mathf.SmoothStep(0,1,(t-.52f-.12f*Mathf.Sin(n))/.6f);
                    pos.y*=scale;
                }
                pieces[n].SetLocalPositionAndRotation(pos,spin);
                pieces[n].localScale=Vector3.one*scale;
            }
        }
        public void Hide() => root.gameObject.SetActive(false);
        public void Dispose()
        {
            static void Release(Object item)
            {
                if (Application.isPlaying) Object.Destroy(item);
                else Object.DestroyImmediate(item);
            }
            Release(root.gameObject);
            Release(frost);
            Release(growth);
            Release(needles);
            foreach(var mesh in meshes) Release(mesh);
        }
    }
}
