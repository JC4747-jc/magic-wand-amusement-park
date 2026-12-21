Shader "MagicMR/DismissWave"
{
    Properties { _Progress("Progress",Range(0,1)) = 0 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent+80" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha, One OneMinusSrcAlpha
            Cull Off
            ZWrite Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float _Progress;
            CBUFFER_END
            struct Attributes { float3 p:POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 p:SV_POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            Varyings Vert(Attributes v)
            {
                Varyings o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.p=TransformObjectToHClip(v.p);
                o.uv=v.uv;
                return o;
            }
            half4 Frag(Varyings i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float t=_Progress;
                float y=1.08-1.14*smoothstep(0,1,t);
                float d=i.uv.y-y;
                float aa=max(fwidth(d),.003);
                float edge=1-smoothstep(.009,.018+aa,abs(d));
                float glint=pow(saturate(cos((i.uv.x-t)*18.84956)),16);
                float glow=exp(-abs(d)*lerp(30,10,step(0,d)));
                float fade=smoothstep(0,.13,t)*(1-smoothstep(.79,1,t));
                float alpha=saturate(edge*.82+glow*(.33+.42*glint))*fade;
                return half4(lerp(half3(1,.55,.115),half3(1,.995,.87),edge),alpha);
            }
            ENDHLSL
        }
    }
}
