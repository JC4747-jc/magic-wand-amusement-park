using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEditor;
using static UnityEngine.Mathf;
using V = UnityEngine.Vector3;

// Static proportion studies. +X points to the head, +Y up. Design in mm,
// convert once on export. Each movable group gets its own local pivot.
internal sealed class AnimalStudy
{
    internal const string Folder="Assets/MagicMR/Animals/";
    readonly List<V> vertices=new();
    readonly List<Color32> colors=new();
    readonly List<int> indices=new();
    readonly GameObject root;
    readonly Material material;
    string group;
    V pivot;
    int triangles;
    static V P(float x,float y,float z=0)=>new V(x,y,z);
    static Color C(uint rgb,float gloss=.23f)=>new Color32((byte)(rgb>>16),(byte)(rgb>>8),(byte)rgb,(byte)(255*gloss));
    static float Ease(float a,float b,float x)=>SmoothStep(0,1,InverseLerp(a,b,x));
    static Color Shade(Color c,float v)=>new Color(c.r*v,c.g*v,c.b*v,c.a);
    AnimalStudy(string name,Material mat)
    {
        root=new GameObject(name);
        material=mat;
    }
    void Part(string name,V joint)
    {
        Flush();
        group=name;
        pivot=joint;
    }
    void Flush()
    {
        if(vertices.Count==0)return;
        string path=Folder+root.name+"/"+group+".asset";
        var mesh=AssetDatabase.LoadAssetAtPath<Mesh>(path);
        if(!mesh){mesh=new Mesh();AssetDatabase.CreateAsset(mesh,path);}
        mesh.Clear();
        mesh.name=group;
        mesh.SetVertices(vertices);
        mesh.SetColors(colors);
        mesh.SetTriangles(indices,0);
        mesh.RecalculateNormals();
        mesh.RecalculateBounds();
        EditorUtility.SetDirty(mesh);
        var go=new GameObject(group);
        go.transform.SetParent(root.transform,false);
        go.transform.localPosition=pivot*.001f;
        go.AddComponent<MeshFilter>().sharedMesh=mesh;
        go.AddComponent<MeshRenderer>().sharedMaterial=material;
        triangles+=indices.Count/3;
        vertices.Clear();colors.Clear();indices.Clear();
    }
    void Add(V p,Color color)
    {
        vertices.Add((p-pivot)*.001f);
        colors.Add(color);
    }
    void Link(int start,int n,bool close=true)
    {
        for(int j=0;j<(close?n:n-1);j++)
        {
            int a=start+j,b=start+(j+1)%n;
            indices.Add(a);indices.Add(a+n);indices.Add(b);
            indices.Add(b);indices.Add(a+n);indices.Add(b+n);
        }
    }
    void Cap(int start,int sides,V center,Color color,bool end)
    {
        int k=vertices.Count;
        Add(center,color);
        for(int j=0;j<sides;j++)
        {
            int a=start+j,b=start+(j+1)%sides;
            indices.Add(k);indices.Add(end?b:a);indices.Add(end?a:b);
        }
    }
    // Cross sections are defined by centre, radius across the back and height radius.
    void Sweep(int steps,int sides,Func<float,V> axis,Func<float,Vector2> radius,
        Func<float,float,Color> paint,float flat=1)
    {
        V side=V.forward;
        for(int i=0;i<=steps;i++)
        {
            float t=(float)i/steps;
            V p=axis(t);
            V tangent=(axis(Min(1,t+.35f/steps))-axis(Max(0,t-.35f/steps))).normalized;
            if(i==0)side=Abs(tangent.y)>.99f?V.right:V.Cross(tangent,V.up).normalized;
            side=V.ProjectOnPlane(side,tangent).normalized;
            V up=V.Cross(side,tangent);
            Vector2 r=radius(t);
            int start=vertices.Count;
            for(int j=0;j<sides;j++)
            {
                float a=j*PI*2/sides;
                float y=Sin(a);
                Add(p+side*(Cos(a)*r.x)+up*(Max(y,-flat)*r.y),paint(t,a));
            }
            if(i>0)Link(start-sides,sides);
        }
        int first=vertices.Count-(steps+1)*sides,last=vertices.Count-sides;
        Cap(first,sides,axis(0),paint(0,0),false);
        Cap(last,sides,axis(1),paint(1,0),true);
    }
    void Oval(V center,V radius,Color c,float tilt=0,int n=12)
    {
        var q=Quaternion.AngleAxis(tilt,V.forward);
        int start=vertices.Count;
        int rows=Max(4,n/2);
        for(int i=1;i<rows;i++)
        {
            float a=PI*i/rows;
            for(int j=0;j<n;j++)
            {
                float b=j*PI*2/n;
                Add(center+q*P(-Cos(a)*radius.x,Sin(a)*Sin(b)*radius.y,Sin(a)*Cos(b)*radius.z),c);
            }
            if(i>1)Link(vertices.Count-2*n,n);
        }
        Cap(start,n,center-q*V.right*radius.x,c,false);
        Cap(vertices.Count-n,n,center+q*V.right*radius.x,c,true);
    }
    static float Curve(float t,params float[] keys)
    {
        for(int i=2;i<keys.Length;i+=2)
            if(t<=keys[i])return Lerp(keys[i-1],keys[i+1],InverseLerp(keys[i-2],keys[i],t));
        return keys[keys.Length-1];
    }
    static V Bezier(V a,V b,V c,V d,float t)
    {
        float s=1-t;
        return a*(s*s*s)+b*(3*s*s*t)+c*(3*s*t*t)+d*(t*t*t);
    }
    void Rod(V a,V b,float ra,float rb,Color color,int sides=7)
    {
        Sweep(1,sides,t=>V.Lerp(a,b,t),t=>Vector2.one*Lerp(ra,rb,t),(t,u)=>color);
    }
    void Strand(V a,V b,V c,V d,float r,float tip,Color color,int count=12)
    {
        Sweep(count,7,t=>Bezier(a,b,c,d,t),t=>Vector2.one*Lerp(r,tip,t),(t,u)=>color);
    }

    void Snake()
    {
        // The curled pose preserves the centreline length. Tail, trunk and
        // raised neck are sampled by arc length, independent of the bounding box.
        float Width(float t)=>Curve(t,0,.13f,.04f,1.5f,.14f,3.7f,.28f,5.35f,.45f,6,.63f,5.92f,.82f,5.2f,.96f,4.21f,1,4.5f);
        V Raw(float t)
        {
            float r=Width(t);
            return P(200*t-105,r*.76f+13*Ease(.8f,1.045f,t),30*Sin(3.5f*PI*t-.91f)*(1-.61f*Ease(.75f,1,t)));
        }
        float Length(Func<float,V> f)
        {
            float sum=0;
            V p=f(0);
            for(int i=1;i<=800;i++){V q=f(i/800f);sum+=V.Distance(q,p);p=q;}
            return sum;
        }
        float scale=1;
        V Axis(float t)=>V.Scale(Raw(t),P(scale,1,scale));
        for(int i=0;i<4;i++)scale*=284/Length(Axis);
        V neck=Axis(1);
        V forward=V.ProjectOnPlane(neck-Axis(.993f),V.up).normalized;
        V across=V.Cross(forward,V.up);
        V H(float x,float y=0,float z=0)=>neck+x*forward+y*V.up+z*across;
        var tan=C(0xAD7541,.17f);var belly=C(0xE4C490,.12f);var dark=C(0x42281E,.18f);
        Part("Body",Axis(.5f));
        Sweep(188,22,Axis,t=>new Vector2(Width(t),Width(t)*.94f),(t,a)=>{
            float y=Sin(a),z=Cos(a);
            float phase=2*PI*(t*18.4f+.12f*Sin(t*44)+.045f*Sin(t*81));
            float saddle=Cos(phase+.4f*z+.47f*Sin(3*a))+.84f*y+.13f*Sin(9*a+phase);
            float spots=-Cos(phase+.6f*z)-3.6f*Abs(y-.02f);
            float pattern=Max(saddle-.89f,spots-.31f);
            Color back=Color.Lerp(tan,dark,Ease(-.1f,.16f,pattern));
            back=Color.Lerp(back,C(0x815032,.19f),Ease(.28f,.7f,pattern));
            return Color.Lerp(back,belly,Ease(-.23f,-.49f,y+.04f*Sin(phase)));
        },.81f);
        Part("Head",neck);
        Sweep(21,22,t=>H(-1+17*t,1.14f*Sin(t*2.34f)),t=>new Vector2(
            Curve(t,0,4.28f,.18f,5.8f,.34f,6.56f,.5f,6.25f,.83f,4.62f,.94f,3.4f,1,.3f),
            Curve(t,0,3.87f,.34f,4.98f,.62f,4.51f,.9f,3.1f,1,.36f)),(t,a)=>{
                float y=Sin(a);
                var top=Color.Lerp(C(0x99623A),dark,Ease(.21f,.09f,Abs(y-.22f))*Ease(.81f,.67f,t));
                return Color.Lerp(top,belly,Ease(-.12f,-.32f,y));
            },.83f);
        foreach(int s in new[]{-1,1})
        {
            V eye=H(9.6f,2.6f,5.21f*s);
            Oval(eye,V.one*1.53f,C(0x291B13,.18f),0,16);
            V look=(across*s+forward*.33f+V.up*.26f).normalized;
            Oval(eye+look*.56f,V.one*1.16f,C(0xCD8C35,.33f),0,16);
            Oval(eye+look*1.15f,V.one*.72f,C(0x120E0C,.85f),0,16);
            Oval(H(14.05f,2.04f,3.83f*s),V.one*.48f,dark);
            Strand(H(3,-.34f,6.04f*s),H(9,-.5f,6.57f*s),H(15,.05f,4.47f*s),H(15.93f,.57f,0),.15f,.115f,dark);
        }
        Part("Tongue",H(15));
        var red=C(0x8F2133,.19f);
        Strand(H(15,.58f),H(19,0),H(21,-1),H(24,-.6f),.46f,.31f,red);
        foreach(int s in new[]{-1,1})
            Strand(H(24,-.6f),H(25,-.44f,s*.3f),H(27,0,s*2.16f),H(29,.5f,2.56f*s),.28f,.055f,red);
        Debug.Log($"ANIMAL Snake centreline {Length(Axis)+16:F2} mm, diameter {Width(.45f)*2} mm");
    }

    // Separate root for each leg. A slight fore/aft offset keeps the two
    // tripods legible in profile without changing the footprint height.
    void Leg(int s,int j,V hip,V knee,V ankle,V foot,float width,Color color,bool spines)
    {
        Part((s==1?"L":"R")+new[]{"_Foreleg","_Midleg","_Hindleg"}[j],hip);
        V upper=V.Lerp(hip,knee,.27f)+P(0,-.45f*width);
        Rod(hip,upper,width*.93f,width*.7f,color);
        Rod(upper,V.Lerp(upper,knee,.53f),width*.76f,width,color);
        Rod(V.Lerp(upper,knee,.53f),knee,width,width*.64f,color);
        Oval(knee,V.one*(width*.72f),Shade(color,.76f),0,8);
        Rod(knee,ankle,width*.51f,width*.65f,Shade(color,1.17f));
        if(spines)
            for(int i=1;i<=5;i++)
            {
                V basePoint=V.Lerp(knee,ankle,i/6f);
                V end=basePoint+(ankle-knee).normalized*width*1.3f+P(0,.44f,(i%2==0?-1:1)*s)*width*1.68f;
                Rod(basePoint,end,width*.18f,width*.024f,color,5);
            }
        var knuckle=V.Lerp(ankle,foot,.42f);
        knuckle.y=width*.33f;
        Rod(ankle,knuckle,width*.48f,width*.34f,color);
        Rod(knuckle,foot,width*.34f,width*.19f,Shade(color,.79f));
    }
    void Ant()
    {
        var black=C(0x261B19,.44f);
        var brown=C(0x492A1C,.29f);
        var leg=C(0x563324,.24f);
        Part("Gaster",P(-.86f,1.4f));
        Sweep(24,18,t=>P(-4+3.24f*t,1.49f+.19f*Sin(t*PI)),t=>{
            float a=Pow(Max(.001f,Sin(t*PI)),.68f)*(.86f+t*.26f);
            return new Vector2(a*1.04f,a*.98f);
        },(t,a)=>Color.Lerp(black,C(0x755139,.31f),.62f*Pow(Max(0,Cos((t-.11f)*PI*8)),6)));
        Part("Thorax",V.zero);
        Oval(P(-.64f,1.36f),P(.58f,.25f,.26f),brown,4);
        Oval(P(-.69f,1.63f),P(.26f,.48f,.38f),black,13);
        Oval(P(.06f,1.51f),P(.66f,.58f,.57f),brown,-7,16);
        Oval(P(.79f,1.69f),P(.76f,.52f,.54f),brown,15,16);
        Oval(P(1.32f,1.78f),P(.58f,.67f,.74f),C(0x382219,.32f),15,16);
        Rod(P(1.56f,1.71f),P(2.24f,1.6f),.34f,.39f,brown);
        Part("Head",P(1.91f,1.62f));
        Sweep(15,18,t=>P(1.8f+t*1.85f,1.69f-.31f*t),t=>{
            float a=Pow(Max(.002f,Sin(t*PI)),.56f);
            return new Vector2(a*(1.1f-t*.33f),a*.8f);
        },(t,a)=>Color.Lerp(black,brown,t*.8f));
        foreach(int s in new[]{-1,1})
        {
            Oval(P(2.61f,1.85f,.824f*s),P(.245f,.22f,.145f),C(0x0C0908,.74f),0,14);
            Strand(P(3.34f,1.2f,.48f*s),P(3.87f,1.18f,.55f*s),P(3.91f,.91f,.23f*s),
                P(4,.97f,.015f*s),.19f,.028f,C(0x6C3921),8);
        }
        foreach(int s in new[]{-1,1})
        {
            float d=s*.19f;
            V start=P(3.13f,1.94f,.48f*s),elbow=P(3.92f,2.56f+d,1.67f*s);
            Part("Antenna_"+(s==1?"L":"R"),start);
            Rod(start,elbow,.077f,.054f,brown);
            Oval(elbow,V.one*.087f,black,0,8);
            Strand(elbow,P(4.62f,2.4f+d,1.51f*s),P(5.4f,2.21f+d,.68f*s),P(5.79f,1.15f+2*d,1.32f*s),.064f,.042f,leg);
            Leg(s,0,P(1.28f,1.57f,.39f*s),P(2.09f+d,2.25f,1.44f*s),P(2.37f+d,.26f,2.26f*s),P(3.16f+d,.022f,2.82f*s),.107f,leg,false);
            Leg(s,1,P(.72f,1.39f,.38f*s),P(.32f-d,2.08f,1.77f*s),P(-.24f-d,.22f,2.95f*s),P(-.58f-d,.022f,3.64f*s),.112f,leg,false);
            Leg(s,2,P(.05f,1.33f,.31f*s),P(-1.6f+d,2.36f,1.61f*s),P(-2.95f+d,.25f,2.57f*s),P(-3.96f+d,.024f,3.14f*s),.124f,leg,false);
        }
    }

    void Roach()
    {
        Color wing=C(0x804023,.31f), rim=C(0xDC9952,.25f), shell=C(0x511F11,.34f);
        var leg=C(0x67311B,.22f);
        Part("Abdomen",V.zero);
        Oval(P(3,4.01f),P(10,2.84f,5.63f),shell,0,20);
        Sweep(32,22,t=>P(-15.95f+t*24,3.58f+.56f*t),t=>{
            float a=Pow(Max(.002f,Sin(PI*t)),.56f);
            return new Vector2(a*6.37f,a*3.03f);
        },(t,a)=>Color.Lerp(shell,C(0xB15B2A),.57f*Pow(Max(0,Cos(t*PI*16)),4)));
        foreach(int s in new[]{-1,1})
            Strand(P(-14.55f,3,s*1.84f),P(-15.6f,3,s*2.5f),P(-16.7f,3.3f,s*2.96f),P(-17.48f,3.69f,s*3.13f),.54f,.095f,leg);
        Part("Head",P(12,3.77f));
        Oval(P(14.6f,3.35f),P(2.9f,2.43f,3.11f),shell,-14,20);
        foreach(int s in new[]{-1,1})
        {
            Oval(P(15.22f,4.06f,2.54f*s),P(1.45f,1.28f,.72f),C(0x180D09,.54f),-22,14);
            Strand(P(16.25f,2.54f,s*1.18f),P(17.42f,1.53f,1.33f*s),P(17.7f,1.24f,2*s),P(18.94f,.67f,2.23f*s),.28f,.09f,leg);
        }
        foreach(int s in new[]{-1,1})
        {
            // Overlapping arched forewings with a raised medial seam.
            Part("Wing_"+(s==1?"L":"R"),P(7,6,3*s));
            V Surface(float t,float u)
            {
                float span=Pow(Max(.0005f,Sin(PI*t)),.48f);
                float z=(-.64f+6.95f*u)*span;
                float top=3.72f+.72f*t+3.47f*span;
                return P(-17.5f+27.5f*t,top-2.65f*span*u*u+(s==1?.22f:0),z*s);
            }
            const int count=12;
            for(int i=0;i<=24;i++)
            {
                float t=i/24f;
                for(int j=0;j<=count;j++)
                {
                    float u=j/(float)count;
                    if(s==1)u=1-u;
                    var c=Color.Lerp(wing,C(0xA75226,.24f),u*.85f);
                    if(u<.04f||u>.97f)c=C(0x5C2817,.29f);
                    Add(Surface(t,u),Shade(c,.65f+.42f*Ease(0,.3f,t)));
                }
                if(i>0)Link(vertices.Count-2*(count+1),count+1,false);
            }
            for(int j=1;j<5;j++)
            {
                int k=j;
                Sweep(17,5,t=>Surface(.055f+.82f*t,.19f*k+.075f*Sin(t*PI)),t=>Vector2.one*.046f,
                    (t,a)=>C(0xB36A38,.23f));
            }
        }
        Part("Pronotum",P(10,5.51f));
        Sweep(24,28,t=>P(5.01f+11.51f*t,5.37f+.46f*Sin(t*PI)-.87f*t),t=>{
            float a=Pow(Max(.003f,Sin(t*PI)),.57f);
            return new Vector2(a*(7.78f-t*2.5f),a*3.19f);
        },(t,a)=>{
            float u=Abs(Cos(a));
            float band=Abs(t-.45f)*1.68f+Pow(u,2)*.65f-.12f*Sin(PI*u*2);
            return Color.Lerp(C(0x652613,.31f),rim,Ease(.59f,.78f,band)*Ease(-.3f,.36f,Sin(a)));
        },.65f);
        foreach(int s in new[]{-1,1})
        {
            V basePoint=P(16.41f,3.73f,2.32f*s);
            Part("Antenna_"+(s==1?"L":"R"),basePoint);
            Strand(basePoint,P(24,11.62f,6.2f*s),P(35,8.2f+s*3,8.45f*s),P(44+2*s,1.26f,16.9f*s+3),.208f,.064f,C(0x4F2C1F,.15f),22);
            float offset=s*1.08f;
            Leg(s,0,P(10.76f,3.5f,s*3.19f),P(13+offset,4.28f,s*7.07f),P(14.33f+offset,.72f,s*9.47f),P(18.94f+offset,.11f,s*11.43f),.57f,leg,true);
            Leg(s,1,P(6.74f,3.46f,s*3.74f),P(4.65f-offset,4.83f,8.47f*s),P(3.57f-offset,.65f,s*11.56f),P(.18f-offset,.13f,14.7f*s),.67f,leg,true);
            Leg(s,2,P(2.32f,3.68f,s*3.18f),P(-4.9f+offset,5.52f,8.19f*s),P(-11.96f+offset,.72f,11.42f*s),P(-17.3f+offset,.14f,12.85f*s),.76f,leg,true);
        }
    }

    internal static void Build()
    {
        var shader=Shader.Find("MagicMR/AnimalStudy");
        if(!shader||ShaderUtil.ShaderHasError(shader))throw new Exception("Study shader unavailable");
        var mat=AssetDatabase.LoadAssetAtPath<Material>(Folder+"Study.mat");
        if(!mat){mat=new Material(shader);AssetDatabase.CreateAsset(mat,Folder+"Study.mat");}
        foreach(string id in new[]{"Snake","Ant","Cockroach"})
        {
            if(!AssetDatabase.IsValidFolder(Folder+id))AssetDatabase.CreateFolder(Folder.TrimEnd('/'),id);
            var m=new AnimalStudy(id,mat);
            try
            {
                if(id=="Snake")m.Snake();
                else if(id=="Ant")m.Ant();
                else m.Roach();
                m.Flush();
                PrefabUtility.SaveAsPrefabAsset(m.root,Folder+id+".prefab",out var ok);
                if(!ok)throw new Exception("Could not save "+id);
                Debug.Log($"ANIMAL {id}: {m.root.transform.childCount} groups, {m.triangles} triangles");
            }
            finally { UnityEngine.Object.DestroyImmediate(m.root); }
        }
        AssetDatabase.SaveAssets();
    }
}
