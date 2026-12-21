using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using static UnityEngine.Mathf;

// Model in millimetres. The renderer uses a non-uniformly scaled unit cube,
// so positions and normals are transformed in opposite directions on export.
internal sealed class LighterForm
{
    const string Folder = "Assets/MagicMR/LighterGeometry/";
    static readonly Vector3 Size = new Vector3(25,80,12);
    readonly List<Vector3> points = new List<Vector3>();
    readonly List<Vector2> finish = new List<Vector2>();
    readonly List<int> triangles = new List<int>();
    readonly Dictionary<int,Vector3> customNormals = new Dictionary<int,Vector3>();
    int Add(Vector3 p, float light=1, float alloy=0)
    {
        int i=points.Count;
        points.Add(p);
        finish.Add(new Vector2(light,alloy));
        return i;
    }
    void Triangle(int a, int b, int c, bool flip=false)
    {
        triangles.Add(a); triangles.Add(flip?c:b); triangles.Add(flip?b:c);
    }
    void Bridge(int a,int b,int count,bool flip=false,bool closed=true)
    {
        for(int i=0;i<(closed?count:count-1);i++)
        {
            int j=(i+1)%count;
            Triangle(a+i,b+i,a+j,flip);
            Triangle(a+j,b+i,b+j,flip);
        }
    }
    void Lid(int start,int count,Vector3 center,bool flip,float light=1,float alloy=0)
    {
        int mid=Add(center,light,alloy);
        for(int i=0;i<count;i++) Triangle(mid,start+i,start+(i+1)%count,flip);
    }
    Mesh Export(string name)
    {
        string path=Folder+name+".asset";
        var mesh=AssetDatabase.LoadAssetAtPath<Mesh>(path);
        if(mesh==null){mesh=new Mesh();AssetDatabase.CreateAsset(mesh,path);}
        mesh.Clear();
        mesh.name=name;
        mesh.SetVertices(points);
        mesh.SetTriangles(triangles,0);
        mesh.SetUVs(0,finish);
        mesh.RecalculateNormals();
        var normals=mesh.normals;
        for(int i=0;i<points.Count;i++)
        {
            var p=points[i];
            points[i]=new Vector3(p.x/Size.x,p.y/Size.y,p.z/Size.z);
            if(customNormals.TryGetValue(i,out var normal))normals[i]=normal;
            normals[i]=Vector3.Scale(normals[i],Size).normalized;
        }
        mesh.SetVertices(points);
        mesh.normals=normals;
        mesh.RecalculateBounds();
        EditorUtility.SetDirty(mesh);
        return mesh;
    }

    internal const float Quarter=9.7f+PI*1.4f+3.2f;
    // The shell and the char layer use the same arc-length parameterisation.
    // Gently bow both long faces and return to the exact 25 x 12 mm envelope.
    internal static Vector3 Surface(float u,float v,out Vector3 outward)
    {
        float d=Repeat(u,1)*4*Quarter;
        int k=Min(3,FloorToInt(d/Quarter));
        float p=d-k*Quarter;
        if(k==1||k==3)p=Quarter-p;
        float theta=Clamp((p-9.7f)/2.8f,0,PI*.5f);
        float sx=k<2?1:-1,sz=k==0||k==3?-1:1;
        float h=v*63, end=Max(0,Min(h,63-h));
        float inset=1.38f-Sqrt(Max(0,1.38f*1.38f-Pow(Max(0,1.38f-end),2)));
        float seam=1-SmoothStep(0,1,InverseLerp(.085f,.265f,Abs(h-1.91f)));
        inset+=.18f*seam;
        float x=Min(p,9.7f), z=Min(3.2f,Quarter-p);
        float crown=.53f*Pow(x/9.7f,2);
        outward=new Vector3(sx*Sin(theta),0,sz*Cos(theta));
        return new Vector3(sx*x*(1-inset/9.7f),h-40,sz*z*(1-(inset+crown)/3.2f))+2.8f*outward;
    }

    internal static Mesh Body()
    {
        var m=new LighterForm();
        const int segments=112;
        float[] levels={0,.032f,.133f,.32f,.57f,.85f,1.13f,1.38f,1.63f,1.73f,1.83f,2,2.1f,2.2f,
                        3.2f,57,60,61.62f,61.87f,62.15f,62.43f,62.68f,62.867f,62.968f,63};
        for(int row=0;row<levels.Length;row++)
        {
            float v=levels[row]/63;
            int start=m.points.Count;
            for(int j=0;j<segments;j++)
            {
                float u=(float)j/segments;
                int i=m.Add(Surface(u,v,out _));
                var du=Surface(u+.002f,v,out _)-Surface(u-.002f,v,out _);
                var dv=Surface(u,v+.0004f,out _)-Surface(u,v-.0004f,out _);
                m.customNormals[i]=Vector3.Cross(dv,du).normalized;
            }
            if(row>0)m.Bridge(start-segments,start,segments);
        }
        m.Lid(0,segments,Vector3.down*40,false);
        m.Lid((levels.Length-1)*segments,segments,Vector3.up*23,true);
        return m.Export("RoundedBody");
    }

    internal static Mesh Foot()
    {
        var m=new LighterForm();
        const int count=112;
        foreach(float h in new[]{1.81f,1.86f,1.96f,2.01f})
        {
            int start=m.points.Count;
            for(int j=0;j<count;j++)
            {
                Vector3 p=Surface((float)j/count,h/63,out var n);
                m.Add(p+n*.048f,.68f);
            }
            if(start>0)m.Bridge(start-count,start,count);
        }
        return m.Export("BaseSeam");
    }

    // Rounded rectangle, counterclockwise. Separate tangent endpoints keep the
    // straight sections flat even on small radii and long pressed edges.
    static Vector2 RoundPoint(int i,int steps,float x,float y,float radius)
    {
        int quadrant=i/(steps+1);
        float a=(quadrant+(i%(steps+1))/(float)steps)*PI*.5f;
        return new Vector2((quadrant==1||quadrant==2?-1:1)*(x-radius)+radius*Cos(a),
            (quadrant>=2?-1:1)*(y-radius)+radius*Sin(a));
    }
    void Block(Vector3 center,Vector3 size,float radius,float bevel,float light=1)
    {
        const int count=32;
        int first=points.Count;
        float half=size.y*.5f;
        foreach(var edge in new[]{(-half,bevel),(-half+bevel*.29f,bevel*.29f),(-half+bevel,0f),
                                  (half-bevel,0f),(half-bevel*.29f,bevel*.29f),(half,bevel)})
        {
            int start=points.Count;
            for(int i=0;i<count;i++)
            {
                var p=RoundPoint(i,7,size.x*.5f-edge.Item2,size.z*.5f-edge.Item2,radius-edge.Item2);
                Add(center+new Vector3(p.x,edge.Item1,p.y),light);
            }
            if(start>first)Bridge(start-count,start,count);
        }
        Lid(first,count,center-Vector3.up*half,false,light);
        Lid(first+5*count,count,center+Vector3.up*half,true,light);
    }
    internal static Mesh Collar()
    {
        var m=new LighterForm();
        m.Block(new Vector3(0,22.72f,0),new Vector3(24.6f,1.68f,11.86f),2.85f,.33f);
        m.Block(new Vector3(0,23.74f,0),new Vector3(23.96f,.52f,11.15f),2.35f,.11f,.72f);
        m.Block(new Vector3(0,25.35f,0),new Vector3(21.7f,3.3f,9.35f),1.85f,.4f,.65f);
        m.Block(new Vector3(0,28.6f,1.52f),new Vector3(21.15f,6.2f,6.12f),1.1f,.45f,.46f);
        m.Block(new Vector3(0,32.36f,1.34f),new Vector3(20.9f,1.54f,6.6f),1.1f,.24f,.78f);
        foreach(float sign in new[]{-1f,1f})
            m.Block(new Vector3(8.49f*sign,28.48f,-2.28f),new Vector3(3,3.46f,4.31f),.65f,.35f,.86f);
        return m.Export("Collar");
    }
    internal static Mesh Button()
    {
        var m=new LighterForm();
        m.Block(new Vector3(0,27.75f,-3.51f),new Vector3(13.8f,3.24f,4.72f),1.45f,.56f);
        for(int i=-5;i<=5;i++)
            m.Block(new Vector3(i*1.05f,29.36f,-3.9f),new Vector3(.54f,.4f,3.26f),.25f,.14f);
        return m.Export("ThumbLever");
    }
    const float Bottom=23.92f, Top=35.04f, Mid=29.48f;
    const int PortCount=28;
    static float Crown(float x)=>5.985f-.34f*(x*x)/(9.5f*9.5f);
    const float RolledEdge=.39f;
    static float Roll(float y)
    {
        float t=Clamp01(1-Min(y-Bottom,Top-y)/RolledEdge);
        return t*t*.24f;
    }
    static readonly float[] EdgeSamples={-1,-.95f,-.76f,-.37f,.37f,.76f,.95f,1};
    static Vector2 PanelPoint(int i)
    {
        int q=i/7, j=i%7;
        float a=j<=3?1:EdgeSamples[10-j], b=j>=3?1:EdgeSamples[4+j];
        Vector2 xy=q%2==0?new Vector2(a,b):new Vector2(b,a);
        return new Vector2((q==1||q==2?-1:1)*xy.x*1.9f,(q>=2?-1:1)*xy.y*(5.56f-RolledEdge));
    }
    int Opening(float x,float width,float height,float radius,float depth,float shade)
    {
        int start=points.Count;
        for(int j=0;j<PortCount;j++)
        {
            var p=RoundPoint(j,6,width,height,radius);
            Add(new Vector3(x+p.x,Mid+p.y,Crown(x+p.x)-depth),shade);
        }
        return start;
    }
    internal static Mesh Vent(int index)
    {
        var m=new LighterForm();
        float x=(index-2)*3.8f;
        int a=m.Opening(x,.895f,2.23f,.70f,.86f,.09f);
        int b=m.Opening(x,.882f,2.22f,.69f,.38f,.33f);
        m.Bridge(a,b,PortCount);
        m.Lid(a,PortCount,new Vector3(x,Mid,Crown(x)-.86f),false,.07f);
        return m.Export("Vent"+index);
    }

    void Panel(float x)
    {
        int inner=Opening(x,.865f,2.22f,.68f,.50f,.19f);
        int wall=Opening(x,.865f,2.22f,.68f,.155f,.45f);
        int edge=Opening(x,.907f,2.26f,.72f,.052f,.93f);
        int lip=Opening(x,1.03f,2.38f,.84f,0,1.07f);
        int plane=Opening(x,1.30f,2.65f,1.11f,0,1);
        Bridge(inner,wall,PortCount);
        Bridge(wall,edge,PortCount);
        Bridge(edge,lip,PortCount);
        Bridge(lip,plane,PortCount);
        int frame=points.Count;
        for(int i=0;i<PortCount;i++)
        {
            var p=PanelPoint(i);
            float px=x+p.x,y=Mid+p.y;
            Add(new Vector3(px,y,Crown(px)),1);
        }
        Bridge(plane,frame,PortCount);
        for(int i=lip;i<points.Count;i++)
        {
            var p=points[i];
            customNormals[i]=new Vector3(.00754f*p.x,0,1).normalized;
        }
    }
    void Side(int side)
    {
        float[] samples={-1,-.979f,-.955f,-.93f,-.8835f,-.7068f,-.3441f,
                          .3441f,.7068f,.8835f,.93f,.955f,.979f,1};
        int prev=-1;
        // Turn the sheet around the ends with a small folded return.
        const int last=25;
        for(int j=0;j<=last;j++)
        {
            bool inner=j>12;
            int k=inner?last-j:j;
            float theta=Min(k,9)*PI/18;
            float radius=inner?1.6f:2;
            float x=9.5f+radius*Sin(theta);
            float z=Crown(9.5f)-2+radius*Cos(theta)-Max(0,k-9)*1.95f;
            int start=points.Count;
            foreach(float s in samples)
            {
                float y=Mid+s*5.56f;
                float roll=inner?0:Roll(y);
                float fold=SmoothStep(0,1,InverseLerp(10,12,k));
                int index=Add(new Vector3(side*(x-roll*Sin(theta)),y-Max(s,0)*fold*1.8f,z-roll*Cos(theta)),inner?.38f:1);
                if(!inner)customNormals[index]=new Vector3(side*(Sin(theta)+.0716f*Cos(theta)),
                    (Roll(y+.015f)-Roll(y-.015f))/.03f-.12f*fold,Cos(theta)).normalized;
            }
            if(prev!=-1)Bridge(prev,start,samples.Length,side<0,false);
            prev=start;
        }
        // Close the rolled top and lower flange around the corner.
        foreach(int edge in new[]{0,samples.Length-1})
        {
            int first=prev-last*samples.Length+edge;
            for(int j=0;j<12;j++)
            {
                int a=first+j*samples.Length, b=prev+edge-j*samples.Length;
                bool flip=(edge!=0)==(side==1);
                Triangle(a,b,a+samples.Length,flip);
                Triangle(a+samples.Length,b,b-samples.Length,flip);
            }
        }
    }
    void Flange(float y)
    {
        int last=-1;
        float sign=y==Top?1:-1;
        for(int cell=-2;cell<=2;cell++)
        for(int j=cell==-2?0:1;j<EdgeSamples.Length;j++)
        {
            float x=cell*3.8f+1.9f*EdgeSamples[j];
            int a=points.Count;
            foreach(float inset in new[]{RolledEdge,.25f,.117f,0})
            {
                float h=y-inset*sign;
                int index=Add(new Vector3(x,h,Crown(x)-Roll(h)));
                customNormals[index]=new Vector3(.00754f*x,sign*(1-inset/RolledEdge)*1.23f,1).normalized;
            }
            Add(new Vector3(x,y,Crown(x)-.46f),.84f);
            Add(new Vector3(x,y-sign*.95f,Crown(x)-.56f),.45f);
            if(last>=0)Bridge(last,a,6,y!=Top,false);
            last=a;
        }
    }
    // Concentric machined profiles for the igniter and the two grip drums.
    void Lathe(Vector3 origin,bool axisX,int segments,bool knurled,params (float h,float r,float tooth,float twist,float ao,float alloy)[] rings)
    {
        int start=points.Count, count=segments;
        foreach(var ring in rings)
        {
            int next=points.Count;
            for(int i=0;i<count;i++)
            {
                float a=i*PI*2/count+ring.twist;
                float tooth=knurled && i%4<2?1:0;
                float r=ring.r+ring.tooth*tooth;
                Vector3 offset=axisX?new Vector3(ring.h,Cos(a)*r,Sin(a)*r):new Vector3(Cos(a)*r,ring.h,Sin(a)*r);
                Add(origin+offset,ring.ao*(ring.tooth>0?(.62f+.38f*tooth):1),ring.alloy);
            }
            if(next>start)Bridge(next-count,next,count,axisX);
        }
    }
    internal static readonly Vector3 Outlet=new Vector3(-6.94f,33,1.47f);
    internal static Mesh Shield()
    {
        var m=new LighterForm();
        for(int i=-2;i<=2;i++)m.Panel(i*3.8f);
        m.Side(1);m.Side(-1);m.Flange(Top);m.Flange(Bottom);
        // Support ears and the bearing pins on either side of the toothed drum.
        foreach(float sign in new[]{-1f,1f})
        {
            m.Block(new Vector3(sign*4.96f,33.68f,-.13f),new Vector3(.56f,6.1f,5.62f),.26f,.16f,.65f);
            m.Lathe(new Vector3(sign*5.28f,34.86f,0),true,32,false,
                (-.2f,.01f,0,0,.75f,0),(-.19f,.79f,0,0,.85f,0),(-.1f,1.02f,0,0,1,0),
                (.1f,1.02f,0,0,1,0),(.19f,.79f,0,0,.85f,0),(.2f,.01f,0,0,.75f,0));
        }
        // Recessed gas outlet at the same lateral position as the cutaway.
        m.Lathe(Outlet,false,40,false,
            (0,1.83f,0,0,.4f,0),(.72f,1.83f,0,0,.7f,0),(.87f,1.68f,0,0,.95f,0),
            (.87f,1.27f,0,0,.7f,1),(1.86f,1.27f,0,0,1,1),(1.98f,1.15f,0,0,1,1),
            (1.98f,.72f,0,0,.94f,1),(1.82f,.63f,0,0,.4f,1),(.19f,.63f,0,0,.04f,0));
        return m.Export("WindShield");
    }
    internal static Mesh Wheel()
    {
        var m=new LighterForm();
        var c=new Vector3(0,34.86f,0);
        m.Lathe(c,true,36,false,(-5.14f,.01f,0,0,.55f,0),(-5.14f,1.11f,0,0,.94f,0),
            (-4.95f,1.3f,0,0,.8f,0),(-4.95f,1.63f,0,0,.25f,0),(-4.68f,1.85f,0,0,.42f,0),
            (-4.68f,3.56f,0,0,.93f,0),(-4.49f,3.89f,0,0,.48f,0),
            (4.49f,3.89f,0,0,.48f,0),(4.68f,3.56f,0,0,.93f,0),(4.68f,1.85f,0,0,.42f,0),
            (4.95f,1.63f,0,0,.25f,0),(4.95f,1.3f,0,0,.8f,0),(5.14f,1.11f,0,0,.94f,0),(5.14f,.01f,0,0,.55f,0));
        foreach(float x in new[]{-3.36f,3.36f})
        {
            m.Lathe(c+Vector3.right*x,true,112,true,
                (-1.25f,3.63f,0,0,.65f,0),(-1.25f,4.43f,0,0,.92f,0),
                (-1.08f,4.71f,.32f,0,.89f,0),(-.91f,4.76f,.38f,0,1,0),
                (.91f,4.76f,.38f,0,1,0),(1.08f,4.71f,.32f,0,.89f,0),
                (1.25f,4.43f,0,0,.92f,0),(1.25f,3.63f,0,0,.65f,0));
        }
        // Two helical bands meet in a shallow chevron. Narrow dark grooves
        // visually separate the cutter from the larger knurled grip wheels.
        m.Lathe(c,true,144,true,(-2.01f,3.84f,0,0,.35f,0),(-1.84f,4.24f,.24f,.16f,.74f,0),
            (0,4.24f,.24f,0,.88f,0),(1.84f,4.24f,.24f,.16f,.74f,0),(2.01f,3.84f,0,0,.35f,0));
        return m.Export("SerratedWheel");
    }
}
