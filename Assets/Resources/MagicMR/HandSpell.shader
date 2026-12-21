Shader "MagicMR/HandSpell"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+90" "RenderType"="Transparent" }
        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha, One OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct Attributes { float4 positionOS : POSITION; half4 color : COLOR; float3 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 positionCS : SV_POSITION; half4 color : COLOR; float3 uv : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            Varyings Vert(Attributes input)
            {
                Varyings output;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.color = input.color; output.uv = input.uv;
                return output;
            }
            half4 Frag(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half2 p = abs(input.uv.xy);
                half r = length(p);
                half glow = saturate(1-r);
                half core = 0, opacity = 1;
                if (input.uv.z < .5)
                {
                    half w = saturate(1-p.y);
                    core = w*w*w*w;
                    opacity = saturate(w*w*1.15 + .15*w);
                }
                else if (input.uv.z < 1.5)
                {
                    // Concave four-point rays around a common white-gold nucleus.
                    half rays = saturate(1 - (p.x+p.y+18*p.x*p.y));
                    core = smoothstep(.08,.72,rays);
                    opacity = saturate(.66*glow*glow + 2.8*rays);
                }
                else if (input.uv.z < 2.5)
                {
                    core = glow*glow;
                    opacity = saturate(1.75*core);
                }
                half3 light = lerp(input.color.rgb, half3(1,.94,.73),
                    core * (input.uv.z < .5 ? .27 : .95));
                return half4(light, input.color.a*opacity);
            }
            ENDHLSL
        }
    }
}
