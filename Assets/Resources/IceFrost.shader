Shader "MagicMR/IceFrost"
{
    Properties
    {
        _Left ("Left casing", 2D) = "black" {}
        _Right ("Right casing", 2D) = "black" {}
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" }
        Pass
        {
            Cull Off ZWrite Off
            Blend SrcAlpha OneMinusSrcAlpha, One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_Left); SAMPLER(sampler_Left);
            TEXTURE2D(_Right); SAMPLER(sampler_Right);
            CBUFFER_START(UnityPerMaterial)
            float _Spread, _Seal;
            CBUFFER_END
            struct A { float3 p:POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 p:SV_POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            V Vert(A i)
            {
                V o;
                UNITY_SETUP_INSTANCE_ID(i);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.p=TransformObjectToHClip(i.p);
                o.uv=i.uv;
                return o;
            }

            float Hash(float2 p)
            {
                float3 q=frac(p.xyx*float3(.1031,.1030,.0973));
                q+=dot(q,q.yzx+33.33);
                return frac((q.x+q.y)*q.z);
            }
            // Thin branching ice growing from the outside edges toward the centre.
            float Branch(float2 p)
            {
                float band=floor(p.y);
                float seed=Hash(float2(band,11));
                float u=p.x*(.77+.8*seed);
                float v=abs(frac(p.y)-.5+.21*sin(2.8*u+band*7));
                float rib=abs(frac((u-v*(.72+seed))*5+band*.36)-.5)*.20;
                float tip=1-smoothstep(.48,1.14,u);
                return (1-smoothstep(.006,.034,min(v,rib+max(0,v-.24))))*
                    tip*(1-smoothstep(.06,.40,v+.12*u));
            }
            half4 Frag(V i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float2 uv=i.uv;
                float x=(uv.x-.5)*8, y=(uv.y-.15)/.70;
                clip(min(1.12-abs(x),min(y+.015,1.025-y)));
                half3 m;
                #if defined(USING_STEREO_MATRICES)
                if (unity_StereoEyeIndex==1) m=SAMPLE_TEXTURE2D(_Right,sampler_Right,uv).rgb;
                else
                #endif
                m=SAMPLE_TEXTURE2D(_Left,sampler_Left,uv).rgb;
                float coverage=m.r*(1-m.g)*(1-smoothstep(.94,1.08,abs(x)));
                clip(coverage-.05);
                float2 p=float2(x,y*6.4);
                float grain=Hash(floor(p*34));
                float side=step(0,x);
                float f=Branch(float2(1-abs(x),p.y*1.25+x*.87+side*8.34+.31*sin(p.y*1.75+x)));
                f=max(f,.72*Branch(float2(1-abs(x),p.y*1.70-x*1.55+side*4.5)));
                float front=1.38*_Spread-.19-y+.12*abs(x)+.065*sin(x*4+7*y)+.07*f+.044*(grain-.5);
                float frost=smoothstep(-.046,.072,front);
                float rim=1-smoothstep(.012,.12,abs(front));
                float melt=1-smoothstep(.03,.22,_Seal*1.42-y);
                float light=saturate(.16+.56*f+.32*grain+.42*m.b+.26*rim);
                half3 c=lerp(half3(.14,.54,.93),half3(.94,1,1),light);
                return half4(c,coverage*melt*frost*smoothstep(0,.09,_Spread)*saturate(.43+.39*f+.21*grain+.23*rim));
            }
            ENDHLSL
        }
    }
}
