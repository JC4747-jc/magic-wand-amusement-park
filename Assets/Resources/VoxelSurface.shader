Shader "MagicMR/VoxelSurface"
{
    Properties
    {
        _Left ("Left casing",2D)="black" {}
        _Right ("Right casing",2D)="black" {}
        _Palette ("Grid",2D)="white" {}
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
            TEXTURE2D(_Palette); SAMPLER(sampler_Palette);
            CBUFFER_START(UnityPerMaterial)
            float _Age;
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
            half4 Frag(V i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float2 uv=i.uv, p=(uv-float2(.375,.15))/float2(.25,.70);
                clip(min(min(p.x,p.y),min(1-p.x,1-p.y)));
                half3 mask;
                #if defined(USING_STEREO_MATRICES)
                if(unity_StereoEyeIndex==1) mask=SAMPLE_TEXTURE2D(_Right,sampler_Right,uv).rgb;
                else
                #endif
                mask=SAMPLE_TEXTURE2D(_Left,sampler_Left,uv).rgb;
                float2 grid=p*float2(6,18);
                float2 cell=floor(grid);
                float progress=(_Age-.025)*1.55-(cell.y+.35)/18-.14*frac(dot(cell,float2(.72,.47)));
                float2 tile=frac(grid);
                float edge=min(min(tile.x,tile.y),min(1-tile.x,1-tile.y));
                half3 c=SAMPLE_TEXTURE2D(_Palette,sampler_Palette,p).rgb;
                c*=lerp(.37,1,smoothstep(.0,.06,edge));
                c+=.12*smoothstep(.84,.97,tile.y);
                c=lerp(half3(1,.92,.32),c,smoothstep(.02,.28,progress));
                float a=mask.r*(1-mask.g)*smoothstep(0,.12,progress);
                return half4(c,a);
            }
            ENDHLSL
        }
    }
}
