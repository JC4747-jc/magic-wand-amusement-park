Shader "MagicMR/IceBuds"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        Pass
        {
            Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _Growth;
            CBUFFER_END
            struct A { float3 offset:POSITION; float3 n:NORMAL; float4 seed:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 p:SV_POSITION; float3 n:TEXCOORD0; float3 w:TEXCOORD1; float tip:TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
            V Vert(A i)
            {
                V o;
                UNITY_SETUP_INSTANCE_ID(i);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float rise=smoothstep(0,.39,_Growth.x-i.seed.w);
                float engulf=smoothstep(-.02,.30,_Growth.z*1.52-i.seed.y);
                float3 basePos=float3(i.seed.x*_Growth.y*.85,i.seed.y,i.seed.z*_Growth.y*.85);
                float3 pos=basePos+i.offset*rise*(1-engulf);
                o.w=TransformObjectToWorld(pos);
                o.p=TransformWorldToHClip(o.w);
                o.n=TransformObjectToWorldNormal(i.n);
                o.tip=saturate(length(i.offset)*4.7);
                return o;
            }
            half4 Frag(V i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 v=normalize(GetCameraPositionWS()-i.w);
                float3 n=normalize(i.n);
                float3 r=reflect(-v,n);
                float facing=abs(dot(n,v));
                float glint=pow(saturate(dot(r,normalize(float3(.22,.78,-.48)))),24);
                half3 c=lerp(half3(.013,.14,.44),half3(.20,.81,1),saturate(.34+.45*r.y+.27*i.tip));
                return half4(lerp(c,half3(.90,1,1),saturate(.95*pow(1-facing,3)+.72*glint+.56*pow(i.tip,5))),1);
            }
            ENDHLSL
        }
    }
}
