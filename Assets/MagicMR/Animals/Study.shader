Shader "MagicMR/AnimalStudy"
{
    Properties { _Tint("Tint",Color)=(1,1,1,1) }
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
            CBUFFER_START(UnityPerMaterial)
            half4 _Tint;
            CBUFFER_END
            struct A { float3 p:POSITION; float3 n:NORMAL; half4 c:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V
            {
                float4 p:SV_POSITION; float3 n:TEXCOORD0; float3 w:TEXCOORD1;
                half4 c:COLOR;
                UNITY_VERTEX_OUTPUT_STEREO
            };
            V Vert(A a)
            {
                V o;
                UNITY_SETUP_INSTANCE_ID(a);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.p=TransformObjectToHClip(a.p);
                o.w=TransformObjectToWorld(a.p);
                o.n=TransformObjectToWorldNormal(a.n);
                o.c=a.c;
                return o;
            }
            half4 Frag(V i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 v=GetWorldSpaceNormalizeViewDir(i.w), n=normalize(i.n);
                Light key=GetMainLight();
                float3 l=key.direction;
                float3 r=reflect(-v,n);
                float g=i.c.a;
                float sheen=pow(saturate(dot(n,SafeNormalize(l+v))),lerp(14,96,g));
                float back=pow(saturate(dot(r,normalize(float3(.36,.68,.61)))),16);
                float edge=pow(1-saturate(dot(v,n)),3);
                float ao=.56+.44*saturate(n.y+.42);
                float3 fill=lerp(float3(.17,.13,.11),float3(.42,.45,.49),n.y*.5+.5);
                float3 light=fill+key.color*saturate(.82*dot(n,l)+.18)*.84;
                float3 base=SRGBToLinear(i.c.rgb)*_Tint.rgb;
                float3 spec=(.54*sheen*key.color+.29*back*float3(.84,.93,1)+.21*edge)*g;
                return half4((base*light+spec)*ao,1);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
    }
}
