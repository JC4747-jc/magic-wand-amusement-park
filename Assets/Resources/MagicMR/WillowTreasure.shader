Shader "MagicMR/WillowTreasure"
{
    Properties { _Finish("Wood, brass, coin", Float) = 0 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float _Finish;
            CBUFFER_END
            struct A { float3 pos:POSITION; float3 normal:NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V {
                float4 pos:SV_POSITION;
                float3 local:TEXCOORD0;
                half3 normal:TEXCOORD1;
                float3 world:TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };
            V Vert(A i)
            {
                V o=(V)0;
                UNITY_SETUP_INSTANCE_ID(i);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.local=i.pos;
                o.world=TransformObjectToWorld(i.pos);
                o.pos=TransformWorldToHClip(o.world);
                o.normal=TransformObjectToWorldNormal(i.normal);
                return o;
            }
            half4 Frag(V i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half3 n=normalize(i.normal);
                half key=.48h+.52h*saturate(dot(n,half3(-.35,.72,-.6)));
                float3 p=i.local;
                if (_Finish < .5) {
                    float v=p.y+.27*p.z+.017*sin(9*p.x+2*p.y);
                    float grain=sin(78*v+1.2*sin(14*v+3*p.x))*(1-smoothstep(.012,.042,fwidth(v)));
                    float seam=abs(frac(3*p.y+.5)-.5);
                    half plank=1-.42*(1-smoothstep(.012,.055,seam))*(1-smoothstep(.015,.08,fwidth(p.y)));
                    return half4(half3(.32,.082,.034)*key*plank*(1+.16*grain),1);
                }
                half edge=1-saturate(dot(n,GetWorldSpaceNormalizeViewDir(i.world)));
                half3 brass=lerp(half3(.68,.29,.06),half3(1,.76,.34),edge);
                if (_Finish < 1.5) return half4(brass*key,1);
                float2 q=2*p.xz;
                float r=length(q);
                float aa=clamp(fwidth(r),.018,.20);
                float rim=smoothstep(.79-aa,.79+aa,r);
                float2 star=abs(q);
                float d=max(star.x,star.y)+2.6*min(star.x,star.y);
                float stamp=1-smoothstep(.53-aa,.53+aa,d);
                half3 face=lerp(half3(.91,.38,.025),half3(1,.88,.41),saturate(.5+q.y*.65-q.x*.38));
                face*=1-.55*(1-smoothstep(.035,.035+aa,abs(r-.72)));
                face=lerp(face,half3(1,.96,.65),max(stamp,rim));
                return half4(face*(.72+.28*key),1);
            }
            ENDHLSL
        }
    }
}
