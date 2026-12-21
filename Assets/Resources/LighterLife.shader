Shader "MagicMR/LighterLife"
{
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
            struct Input
            {
                float3 positionOS:POSITION;
                float3 normalOS:NORMAL;
                half4 tint:COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct Output
            {
                float4 positionCS:SV_POSITION;
                half3 normal:TEXCOORD0;
                half3 view:TEXCOORD1;
                half4 tint:COLOR;
                UNITY_VERTEX_OUTPUT_STEREO
            };
            Output Vert(Input v)
            {
                Output o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.positionCS=TransformObjectToHClip(v.positionOS);
                o.normal=TransformObjectToWorldNormal(v.normalOS);
                o.view=GetWorldSpaceNormalizeViewDir(TransformObjectToWorld(v.positionOS));
                o.tint=half4(SRGBToLinear(v.tint.rgb),v.tint.a);
                return o;
            }
            half4 Frag(Output i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half3 n=normalize(i.normal);
                half3 v=normalize(i.view);
                half3 l=normalize(half3(-.44,.88,-.2)+v*.77);
                half diffuse=smoothstep(-.56,.76,dot(n,l));
                half rim=1-saturate(dot(v,n));
                half shine=pow(saturate(dot(n,normalize(l+v))),28);
                half3 c=i.tint.rgb*lerp(half3(.50,.51,.60),half3(1.13,1.08,1.02),diffuse);
                c+=i.tint.a*(.21*shine+half3(.095,.14,.21)*rim*rim*rim);
                return half4(c,1);
            }
            ENDHLSL
        }
    }
}
