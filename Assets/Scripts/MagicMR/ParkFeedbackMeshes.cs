using System.Collections.Generic;
using UnityEngine;

namespace MagicMR
{
    public enum ParkFeedbackShape { Star, Heart, Coin, Candy, Leaf, Fish, Bone, Petal, Mote, Ginkgo, BeatNote }

    /// <summary>Shared, bounded geometry for recognizable virtual feedback.</summary>
    public static class ParkFeedbackMeshes
    {
        static readonly Dictionary<ParkFeedbackShape,Mesh> cache=new Dictionary<ParkFeedbackShape,Mesh>();
        static Mesh WrappedCandy()
        {
            // Twist the pleated ends around the long axis. Share the seam vertices.
            const int sides=8; // 11 rings + two end caps = 90 vertices, under the park's 100-vertex limit.
            float[] x={-.5f,-.39f,-.29f,-.23f,-.13f,0,.13f,.23f,.29f,.39f,.5f};
            float[] radius={.18f,.13f,.056f,.145f,.208f,.223f,.208f,.145f,.056f,.13f,.18f};
            int end=x.Length*sides;
            var vertices=new Vector3[end+2];
            var triangles=new List<int>(end*6);
            for(int k=0;k<x.Length;k++)
            for(int j=0;j<sides;j++)
            {
                float twist=Mathf.Sign(x[k])*Mathf.Max(0,Mathf.Abs(x[k])-.29f)*3;
                float angle=j*2*Mathf.PI/sides+twist;
                float r=radius[k]*(j%2==0?1:1-.58f*Mathf.Abs(twist));
                int a=k*sides+j,b=k*sides+(j+1)%sides;
                vertices[a]=new Vector3(x[k],r*Mathf.Cos(angle),r*Mathf.Sin(angle));
                if(k==0)triangles.AddRange(new[]{end,b,a});
                else triangles.AddRange(new[]{a-sides,b-sides,a,a,b-sides,b});
                if(k==x.Length-1)triangles.AddRange(new[]{end+1,a,b});
            }
            vertices[end]=Vector3.left*.5f;
            vertices[end+1]=Vector3.right*.5f;
            var result=new Mesh{name="ParkFeedback_Candy",vertices=vertices,triangles=triangles.ToArray()};
            result.RecalculateNormals();
            result.RecalculateBounds();
            return result;
        }

        static Mesh FoldedLeaf()
        {
            // Eight points around each closed section. Narrow stem, raised midrib and curled tip.
            float[] y={-.56f,-.43f,-.39f,-.32f,-.26f,-.22f,-.12f,-.07f,.03f,.17f,.32f,.43f};
            float[] width={.012f,.015f,.084f,.168f,.208f,.191f,.262f,.239f,.272f,.226f,.148f,.082f};
            float[] across={1,.18f,0,-.18f,-1,-.18f,0,.18f};
            var vertices=new Vector3[8*y.Length+2];
            var indices=new List<int>();
            int tip=vertices.Length-1;
            vertices[tip-1]=new Vector3(.032f,-.58f,.068f);
            vertices[tip]=new Vector3(.084f,.56f,.16f);
            for(int row=0;row<y.Length;row++) {
                float h=y[row],w=width[row];
                for(int j=0;j<8;j++) {
                    float x=across[j]*w;
                    float ridge=(1-Mathf.Abs(across[j]))*.3f*w;
                    float skin=j==0||j==4?0:j<4?.009f:-.009f;
                    int a=row*8+j,b=row*8+(j+1)%8;
                    vertices[a]=new Vector3(x+.18f*h*h+.04f*h,h,.33f*h*h+.08f*h+ridge+skin+x*h*.55f);
                    if(row==0)indices.AddRange(new[]{tip-1,a,b});
                    if(row+1<y.Length)indices.AddRange(new[]{a,a+8,b,b,a+8,b+8});
                    else indices.AddRange(new[]{a,tip,b});
                }
            }
            var mesh=new Mesh {name="ParkFeedback_Leaf",vertices=vertices,triangles=indices.ToArray()};
            mesh.RecalculateNormals();mesh.RecalculateBounds();
            return mesh;
        }

        public static Mesh Get(ParkFeedbackShape shape)
        {
            if(cache.TryGetValue(shape,out var mesh) && mesh)return mesh;
            if(shape==ParkFeedbackShape.Leaf)return cache[shape]=FoldedLeaf();
            if(shape==ParkFeedbackShape.Candy)return cache[shape]=WrappedCandy();
            var outline=new List<Vector2>();
            if(shape==ParkFeedbackShape.BeatNote) {
                // Joined eighth notes on a ten-unit pixel grid, extruded by the shared mesh builder.
                int[] xy={-5,-4,-5,-2,-4,-2,-4,-1,-3,-1,-3,4,0,4,0,5,5,5,
                          5,-3,4,-3,4,-4,2,-4,2,-3,1,-3,1,-1,2,-1,2,0,3,0,
                          3,3,1,3,1,2,-1,2,-1,-4,-2,-4,-2,-5,-4,-5,-4,-4};
                for(int j=0;j<xy.Length;j+=2)outline.Add(new Vector2(xy[j],xy[j+1])*.1f);
            }
            else if(shape==ParkFeedbackShape.Ginkgo) {
                // Two fan lobes taper into a bent petiole. The fold catches light as the leaf turns.
                outline.AddRange(new[]{
                    new Vector2(-.09f,-.53f),new Vector2(-.04f,-.54f),new Vector2(.025f,-.24f),
                    new Vector2(.17f,-.09f),new Vector2(.46f,.10f),new Vector2(.41f,.25f),
                    new Vector2(.32f,.35f),new Vector2(.21f,.40f),new Vector2(.07f,.42f),
                    new Vector2(-.01f,.21f),new Vector2(-.07f,.43f),new Vector2(-.23f,.38f),
                    new Vector2(-.36f,.30f),new Vector2(-.46f,.13f),new Vector2(-.20f,-.045f),
                    new Vector2(-.03f,-.24f)});
            }
            else if(shape==ParkFeedbackShape.Petal)outline.AddRange(new[]{new Vector2(0,-.5f),new Vector2(-.25f,-.1f),new Vector2(-.35f,.25f),new Vector2(-.2f,.5f),new Vector2(0,.38f),new Vector2(.2f,.5f),new Vector2(.35f,.25f),new Vector2(.25f,-.1f)});
            else if(shape==ParkFeedbackShape.Fish)outline.AddRange(new[]{new Vector2(-.5f,.22f),new Vector2(-.2f,.08f),new Vector2(0,.28f),new Vector2(.32f,.18f),new Vector2(.5f,0),new Vector2(.32f,-.18f),new Vector2(0,-.28f),new Vector2(-.2f,-.08f),new Vector2(-.5f,-.22f)});
            else if(shape==ParkFeedbackShape.Bone)outline.AddRange(new[]{new Vector2(-.5f,-.12f),new Vector2(-.42f,-.25f),new Vector2(-.27f,-.25f),new Vector2(-.2f,-.1f),new Vector2(.2f,-.1f),new Vector2(.27f,-.25f),new Vector2(.42f,-.25f),new Vector2(.5f,-.12f),new Vector2(.43f,0),new Vector2(.5f,.12f),new Vector2(.42f,.25f),new Vector2(.27f,.25f),new Vector2(.2f,.1f),new Vector2(-.2f,.1f),new Vector2(-.27f,.25f),new Vector2(-.42f,.25f),new Vector2(-.5f,.12f),new Vector2(-.43f,0)});
            else {
                int count=shape==ParkFeedbackShape.Star?10:shape==ParkFeedbackShape.Mote?12:40;
                for(int i=0;i<count;i++) {
                    float a=i*Mathf.PI*2/count;
                    if(shape==ParkFeedbackShape.Heart)outline.Add(new Vector2(16*Mathf.Pow(Mathf.Sin(a),3)/32,(13*Mathf.Cos(a)-5*Mathf.Cos(2*a)-2*Mathf.Cos(3*a)-Mathf.Cos(4*a))/32));
                    else if(shape==ParkFeedbackShape.Star) { float r=i%2==0?.5f:.22f; outline.Add(new Vector2(Mathf.Sin(a)*r,Mathf.Cos(a)*r)); }
                    else outline.Add(new Vector2(Mathf.Sin(a)*.5f,Mathf.Cos(a)*.5f));
                }
            }
            // Ear clipping supports the concave heart/star silhouettes.
            float area=0; for(int i=0;i<outline.Count;i++) { var a=outline[i];var b=outline[(i+1)%outline.Count]; area+=a.x*b.y-b.x*a.y; }
            if(area<0)outline.Reverse();
            int n=outline.Count;var vertices=new Vector3[n*2];
            for(int i=0;i<n;i++) {
                var point=outline[i];
                bool fan=shape==ParkFeedbackShape.Ginkgo;
                float fold=fan?.42f*point.x*point.x:0;
                float half=fan?.014f:.08f;
                vertices[i]=new Vector3(point.x,point.y,fold-half);
                vertices[i+n]=new Vector3(point.x,point.y,fold+half);
            }
            var indices=new List<int>();var remaining=new List<int>();for(int i=0;i<n;i++)remaining.Add(i);
            int budget=n*n;
            while(remaining.Count>2 && budget-->0) {
                bool clipped=false;
                for(int j=0;j<remaining.Count;j++) {
                    int a=remaining[(j+remaining.Count-1)%remaining.Count],b=remaining[j],c=remaining[(j+1)%remaining.Count];
                    if(Cross(outline[b]-outline[a],outline[c]-outline[b])<=0)continue;
                    bool inside=false;
                    foreach(int p in remaining)if(p!=a && p!=b && p!=c && Inside(outline[p],outline[a],outline[b],outline[c])) { inside=true;break; }
                    if(inside)continue;
                    indices.AddRange(new[]{a,c,b,a+n,b+n,c+n});remaining.RemoveAt(j);clipped=true;break;
                }
                if(!clipped)throw new System.InvalidOperationException("Feedback polygon could not be triangulated: "+shape);
            }
            for(int i=0;i<n;i++) { int j=(i+1)%n; indices.AddRange(new[]{i,j,j+n,i,j+n,i+n}); }
            mesh=new Mesh { name="ParkFeedback_"+shape };mesh.vertices=vertices;mesh.triangles=indices.ToArray();mesh.RecalculateNormals();mesh.RecalculateBounds();cache[shape]=mesh;return mesh;
        }
        static float Cross(Vector2 a,Vector2 b)=>a.x*b.y-a.y*b.x;
        static bool Inside(Vector2 p,Vector2 a,Vector2 b,Vector2 c)=>Cross(b-a,p-a)>=0 && Cross(c-b,p-b)>=0 && Cross(a-c,p-c)>=0;
    }
}
