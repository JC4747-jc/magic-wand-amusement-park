using UnityEngine;
using static UnityEngine.Mathf;

public static partial class FlowerModelBuilder
{
    const float Tau = PI * 2;
    static float Arch(float t) => Max(0, Sin(PI*t));
    static Vector3 Polar(float angle, float radius, float y) =>
        new Vector3(Cos(angle)*radius,y,Sin(angle)*radius);
    static Color Tint(int rgb) => new Color32((byte)(rgb>>16),(byte)(rgb>>8),(byte)rgb,255);

    static Geometry Stem()
    {
        var stem = new Geometry();
        // Closed, opaque core. All the curved sheaths are outside its coverage radius.
        stem.Grid(10,48,(t,w)=>Polar(w*Tau,9,t*61),
            (t,w)=>Color.Lerp(Tint(0x103d30),Tint(0x498546),
                .23f+.14f*Cos(w*Tau*9-t*5)+.35f*t));
        foreach(float y in new[]{0f,61f})
            stem.Grid(1,48,(t,w)=>Polar(w*Tau,9*t,y),(t,w)=>Tint(0x194533));
        return stem;
    }

    static Geometry Foliage()
    {
        var g = new Geometry();
        // Spiral leaf bases wrap the solid core, opening into overlapping points.
        for(int i=0;i<9;i++)
        {
            float angle=Tau*i/9, height=37+13*Cos(i*2.4f)+10;
            g.Grid(16,12,(t,w)=>{
                float u=w*2-1;
                float span=.47f*(1-Pow(t,3));
                float r=9.18f+(.5f+.55f*t)*(1-u*u)+1.65f*Pow(t,5)+.26f*Sin(angle*3+t*4);
                return Polar(angle+.97f*t+u*span,r,t*height);
            },(t,w)=>Color.Lerp(Tint(0x104435),Tint(0x7eb950),
                .12f+.48f*t+.22f*Sin(PI*w)+.1f*Cos(angle)),2,angle);
        }
        // The blades rise from different nodes; twist and a raised midrib keep
        // the upper and lower surfaces readable while the whole plant rotates.
        for(int i=0;i<7;i++)
        {
            float a=(i*137.508f+21)*Deg2Rad;
            float node=1.5f+5.3f*i;
            float length=20+5*Sin(i*2.2f)+3*Sin(a);
            float halfWidth=7.4f+1.3f*Cos(i*1.8f);
            float rise=18+4*Cos(i*2.7f);
            float roll=.54f*Sin(a*3+.6f);
            g.Grid(24,16,(t,w)=>{
                float u=w*2-1, bell=Pow(Arch(t),.78f);
                float width=halfWidth*bell*(.76f+.49f*t);
                float x=u*width;
                float twist=roll+.48f*Sin(t*3.8f+a);
                float radial=8.7f+length*Pow(t,1.6f)-1.55f*u*u*bell;
                float y=node+rise*t+(6.8f+2*Sin(a))*Arch(t)+x*Sin(twist)
                         +bell*(1.5f*Abs(u)+.48f*Exp(-16*u*u)-.6f*t*t*Cos(10*u+a));
                return Polar(a+.23f*Sin(t*3+a),radial,y)+Polar(a+PI/2,x*Cos(twist),0);
            },(t,w)=>{
                float u=Abs(2*w-1);
                Color c=Color.Lerp(Tint(0x0b503e),Tint(0x69b549),.18f+.66f*t+.12f*Cos(a));
                return Color.Lerp(c,Tint(0xb4d957),.27f*Pow(u,6)+.18f*Pow(t,3));
            },2,a);
        }
        // A small basal rosette softens the edge where the stem meets the tabletop.
        for(int i=0;i<6;i++)
        {
            float a=i*Tau/6+.45f, height=10+3*Cos(i*2.4f);
            g.Grid(15,12,(t,w)=>{
                float u=w*2-1, bell=Pow(Arch(t),.74f);
                return Polar(a+.28f*t+.55f*u*bell,8.8f+8.4f*t*t+bell*(1.7f-u*u),
                    height*t+bell*(2+1.25f*u*u));
            },(t,w)=>Color.Lerp(Tint(0x103e32),Tint(0x6da846),t),2,a);
        }
        // Calyx stays attached when the animated flower head is still closed.
        for(int i=0;i<8;i++)
        {
            float a=i*Tau/8+.2f;
            g.Grid(12,8,(t,w)=>Polar(a+(w-.5f)*.92f*(1-Pow(t,2))+.14f*t,
                8.8f+6*t*t+Sin(w*PI)*Arch(t),45+15*t+1.5f*Sin(a)*t),
                (t,w)=>Color.Lerp(Tint(0x19583b),Tint(0x96c34a),t),2,a);
        }
        return g;
    }

    static Geometry Corolla()
    {
        var g=new Geometry();
        // Alternating whorls, broad lobes, cupped sides and a fine, wavy lip.
        int[] counts={10,9,8,7};
        for(int layer=0;layer<counts.Length;layer++)
        for(int i=0;i<counts[layer];i++)
        {
            float phase=i*2.39996f+layer*1.13f;
            float angle=Tau*i/counts[layer]+layer*.37f+.047f*Sin(phase);
            float reach=33.4f-5.55f*layer+1.45f*Sin(phase*1.71f);
            float width=11.4f-1.5f*layer+1.05f*Cos(phase);
            float lift=4.6f+2.93f*layer+1.65f*Cos(phase*1.62f);
            float lean=.9f*Sin(phase*7)+1.65f;
            float baseHeight=.85f*layer;
            g.Grid(18,22,(t,w)=>{
                float u=Sin((w-.5f)*PI), edge=Abs(u);
                float lip=Pow(t,4);
                float spread=width*(.085f+.915f*Sin(t*2.37f));
                float x=u*spread+lean*t*t;
                float ridge=Cos(u*9+phase+t*2)+.30f*Sin(u*16+phase*4);
                float r=2+(reach-2)*t-lip*(6.3f*(1-Sin(w*PI))+1.28f*Exp(-20*u*u))
                       +.24f*lip*ridge;
                float y=2.6f+baseHeight+lift*(.46f*t+.54f*t*t)
                    +3.05f*u*u*Sin(t*2.6f)+u*t*lean
                    +(.15f*t+.38f*lip)*ridge-(3-layer)*.68f*Pow(t,7);
                return Polar(angle,r,y)+Polar(angle+PI/2,x,0);
            },(t,w)=>{
                float u=Abs(w*2-1);
                float blush=Clamp01(.08f+.92f*t+.08f*Sin(phase)+.07f*u-.04f*layer);
                var c=Color.Lerp(Tint(0x970e45),Tint(0xff5065),SmoothStep(0,1,blush*1.54f));
                c=Color.Lerp(c,Tint(0xffb79a),Pow(blush,2.7f)*.83f);
                return Color.Lerp(c,Tint(0xffdfb8),.38f*Pow(t,8)+.18f*Pow(u,7)*t)
                       *(.70f+.30f*SmoothStep(0,1,(t-.32f)*1.8f));
            },1,phase);
        }
        return g;
    }

    static void Oval(Geometry g,Vector3 center,Vector3 size,Color low,Color high,float turn=0)
    {
        var q=Quaternion.Euler(0,turn,0);
        g.Grid(6,9,(t,w)=>center+q*Vector3.Scale(Polar(w*Tau,Arch(t),-Cos(t*PI)),size),
            (t,w)=>Color.Lerp(low,high,t));
    }

    static Geometry Heart()
    {
        var g=new Geometry();
        Oval(g,Vector3.up*7.2f,new Vector3(8.5f,4.3f,8.5f),Tint(0xba410c),Tint(0xffaa17));
        // Filaments and pollen-bearing anthers surround a spiral of tiny florets.
        for(int i=0;i<46;i++)
        {
            float a=Tau*i/46, r=7.8f+1.15f*(i%2), h=12.3f+1.4f*Sin(i*2.4f);
            var tip=Polar(a,r,h);
            g.Grid(4,6,(t,w)=>Polar(a,r*(.6f+.4f*t*t),4.5f+(h-4.5f)*t)+Polar(w*Tau,.22f,0),
                (t,w)=>Color.Lerp(Tint(0xfa6315),Tint(0xffdd53),t));
            Oval(g,tip,new Vector3(.9f,1.15f,.54f),Tint(0xe5680b),Tint(0xffef83),-a*Rad2Deg);
        }
        for(int i=0;i<60;i++)
        {
            float f=(i+.5f)/60, a=2.39996f*i;
            var p=Polar(a,6.9f*Sqrt(f),11.9f-2.1f*f+.22f*Sin(i*2.5f));
            Oval(g,p,new Vector3(.77f,.93f,.77f),Tint(0xb74209),
                Color.Lerp(Tint(0xffad19),Tint(0xffec67),.45f+.4f*Cos(a)));
        }
        for(int i=0;i<g.vertices.Count;i++) g.vertices[i]+=Vector3.up*.0026f;
        Oval(g,Vector3.up*.6f,new Vector3(7.5f,4.1f,7.5f),Tint(0x175336),Tint(0x899f37));
        return g;
    }
}
