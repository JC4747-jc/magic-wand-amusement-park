Shader "MagicMR/PrismInk"
{
 Properties {
    _Tint("Base", Color) = (1,1,1,1)
    _Part("Part", Float) = 0
    _Pulse("Mode / style / effect / time",Vector) = (0,0,0,0)
    _Origin("Contact",Vector) = (0,-0.3,0,0)
 }
 SubShader {
    Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
    Pass {
        Tags { "LightMode"="UniversalForward" }
        Cull Off
        HLSLPROGRAM
        #pragma vertex Vert
        #pragma fragment Frag
        #pragma multi_compile_instancing
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
        float4 _Tint, _Pulse, _Origin;
        float _Part;
        CBUFFER_END
        struct Input { float4 pos:POSITION; float3 normal:NORMAL; half4 col:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct Vary { float4 pos:SV_POSITION; float3 normal:TEXCOORD0; float3 p:TEXCOORD1; float3 view:TEXCOORD2; half3 col:COLOR; UNITY_VERTEX_OUTPUT_STEREO };
        Vary Vert(Input v)
        {
            Vary o;
            UNITY_SETUP_INSTANCE_ID(v);
            UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 p=v.pos.xyz;
            // The same casing tapers into the stalk; the foot stays fixed.
            if (_Part<1.5 && _Pulse.x==3) {
                float growth=smoothstep(0.12,0.82,_Pulse.z);
                p.xz*=lerp(float2(1,1),float2(.62,1.23),growth);
            }
            float3 world=TransformObjectToWorld(p);
            o.pos=TransformWorldToHClip(world);
            o.p=v.pos.xyz;
            o.normal=TransformObjectToWorldNormal(v.normal);
            o.view=GetWorldSpaceViewDir(world);
            o.col=v.col.rgb;
            return o;
        }
        float disk(float2 p, float2 radius) {
            float d=length(p/radius);
            return 1-smoothstep(.91,1.06,d);
        }
        half4 Frag(Vary i):SV_Target
        {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float3 n=normalize(i.normal), v=normalize(i.view);
            n*=dot(n,v)<0 ? -1:1;
            float facing=saturate(dot(n,v));
            float3 light=normalize(float3(-.55,.81,-.54));
            float l=dot(n,light)*.5+.5;
            float steps=.51+.23*smoothstep(.32,.36,l)+.31*smoothstep(.68,.72,l);
            float3 ink=float3(.012,.018,.057), gold=float3(1,.61,.13);
            float mode=_Pulse.x, style=_Pulse.y, t=_Pulse.z, clock=_Pulse.w;
            float3 p=i.p;
            float3 base=_Tint.rgb;
            float shine=0;
            if (_Part<1.5) {
                float y=p.y+.5;
                float wave=style*1.36-.16-y+.025*sin(9*p.x+9*p.z+6*y);
                float painted=smoothstep(-.07,.07,wave);
                shine=1-smoothstep(.008,.078,abs(wave));
                base=lerp(base*.68,base,painted);
                if (mode==3) {
                    float green=smoothstep(-.12,.10,t*1.7-.16-y);
                    base=lerp(base,lerp(float3(.018,.24,.20),float3(.27,.75,.20),y),green);
                    shine+=green*(1-green)*3;
                }
                if (_Part<.5) {
                    float2 uv=float2(p.x,p.y*3.2);
                    // Inset enamel rim and a fine reflection along the left bevel.
                    base+=.16*smoothstep(.36,.46,abs(p.x))*step(.43,abs(p.z));
                    base=lerp(base,gold,.8*(1-smoothstep(.004,.012,abs(y-.065))));
                    if (mode==1) {
                        float2 q=float2(p.x+1.5*p.z,p.y*3.2);
                        float veins=sin(14*q.x+sin(15*q.y)*2)+cos(17*q.y+sin(11*q.x)*2);
                        float d=length((p.xy-_Origin.xy)*float2(.3125,1))+.044*veins;
                        float front=1.12*t-.12-d;
                        float coal=smoothstep(-.022,.022,front);
                        float seam=1-smoothstep(.03,.20,abs(veins));
                        base=lerp(base,ink*1.6+float3(1,.23,.026)*seam*(.8+.19*sin(clock*4+q.y*4)),coal);
                        shine+=1-smoothstep(.01,.067,abs(front));
                    }
                    if (mode==5) {
                        float window=min(.428-abs(p.x),min(y-.037,.746-y)*3.2);
                        float edge=t*1.03-.18-y;
                        if(p.z>0 && window>0) {
                            clip(-edge);
                            shine+=1-smoothstep(0,.05,abs(edge));
                        }
                        if(p.z>0 && window<0 && window>-.034) base=lerp(base,gold,t);
                    }
                    if(mode==2 && p.z>.38) {
                        float2 f=(uv+float2(0,.13))*.82;
                        float2 eye=float2(abs(f.x)-.191,f.y-.09);
                        float blink=1-.91*smoothstep(.974,.999,sin(clock*2.65));
                        eye.y/=blink;
                        float3 face=lerp(base,ink,disk(eye,float2(.093,.145)));
                        face=lerp(face,1,disk(eye-float2(.02,.055),float2(.031,.038)));
                        face=lerp(face,float3(1,.19,.18),disk(float2(abs(f.x)-.29,f.y+.062),float2(.071,.035))*.9);
                        float smile=abs(length(f-float2(0,-.025))-.116);
                        face=lerp(face,ink,(1-smoothstep(.009,.021,smile))*step(f.y,-.066));
                        base=lerp(base,face,smoothstep(.15,.65,t));
                    }
                    if(mode==3) base+=t*.09*pow(abs(cos((p.x+p.z)*19)),14);
                }
            }
            // Flower, shell and mechanism use one palette, rim and light response.
            if(_Part==2) {
                base*=lerp(.48,1.32,saturate(i.col.r+.5*i.col.g));
                if(_Tint.r>.9 && _Tint.g<.38)
                    base=lerp(base*float3(.76,.44,.7),float3(1,.46,.44),smoothstep(.002,.027,length(p.xz)));
            }
            float3 c=base*lerp(.46+l*.68,steps,style);
            float spec=smoothstep(.95,.98,dot(n,normalize(light+v)));
            c+=float3(.36,.42,.48)*spec;
            c+=float3(.04,.19,.21)*pow(1-facing,3);
            c=lerp(ink,c,smoothstep(.04,.28,facing));
            c+=shine*float3(1,.55,.13);
            return half4(c,1);
        }
        ENDHLSL
    }
 }
}
