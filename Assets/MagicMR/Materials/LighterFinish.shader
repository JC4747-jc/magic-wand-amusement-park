Shader "MagicMR/LighterFinish"
{
    Properties
    {
        _BaseColor("Pigment",Color)=(1,.24,.015,1)
        _Metallic("Metallic",Range(0,1))=0
        _Smoothness("Polish",Range(0,1))=.83
        _Finish("Finish",Float)=0
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "LighterFinish.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _BaseColor;
                float _Metallic, _Smoothness, _Finish;
            CBUFFER_END
            struct Input
            {
                float3 p:POSITION; float3 n:NORMAL; float2 surface:TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct Varyings
            {
                float4 clip:SV_POSITION; float3 world:TEXCOORD0; float3 n:TEXCOORD1;
                float3 mm:TEXCOORD2; float2 surface:TEXCOORD3;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };
            Varyings Vert(Input a)
            {
                Varyings o;
                UNITY_SETUP_INSTANCE_ID(a);
                UNITY_TRANSFER_INSTANCE_ID(a,o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.clip=TransformObjectToHClip(a.p);
                o.world=TransformObjectToWorld(a.p);
                o.n=TransformObjectToWorldNormal(a.n);
                o.mm=a.p*float3(25,80,12);
                o.surface=a.surface;
                return o;
            }
            half4 Frag(Varyings i):SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                return half4(LighterFinish(i.mm,normalize(i.n),GetWorldSpaceNormalizeViewDir(i.world),
                       _BaseColor.rgb,_Finish,i.surface,_Smoothness,_Metallic),1);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
    }
}
