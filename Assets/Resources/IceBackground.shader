Shader "MagicMR/IceBackground"
{
    Properties
    {
        _Left ("Left visibility", 2D) = "black" {}
        _Right ("Right visibility", 2D) = "black" {}
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent+20" "RenderPipeline"="UniversalPipeline" }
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
            struct A {float4 p:POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct V {float4 p:SV_POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO};
            V Vert(A i)
            {
                V o;
                UNITY_SETUP_INSTANCE_ID(i);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.p=TransformObjectToHClip(i.p.xyz);
                o.uv=i.uv;
                return o;
            }
            half4 Frag(V i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                #if defined(USING_STEREO_MATRICES)
                if(unity_StereoEyeIndex==1) return SAMPLE_TEXTURE2D(_Right,sampler_Right,i.uv);
                #endif
                return SAMPLE_TEXTURE2D(_Left,sampler_Left,i.uv);
            }
            ENDHLSL
        }
    }
}
