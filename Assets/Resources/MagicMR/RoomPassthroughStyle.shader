Shader "MagicMR/RoomPassthroughStyle"
{
    Properties
    {
        _RoomStyle("Watercolor / cyber",Float)=1
        _Reveal("Reveal",Range(0,1))=0
        _CyberMix("Cyber sweep",Range(0,1))=0
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" }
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

            CBUFFER_START(UnityPerMaterial)
            float _RoomStyle;
            float _Reveal;
            float _CyberMix;
            float _LakeReveal;
            float4x4 _WorldToLake;
            CBUFFER_END

            struct Attributes
            {
                float4 position : POSITION;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct Varyings
            {
                float4 position : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 worldPos : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };
            Varyings Vert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.position = TransformObjectToHClip(input.position.xyz);
                output.worldPos = TransformObjectToWorld(input.position.xyz);
                output.uv = input.uv * 2 - 1;
                return output;
            }
            half4 Frag(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float2 p = input.uv;
                float radius = length(p);
                float time = _Time.y;
                float fade = 1 - smoothstep(.59, .99, radius);
                float reveal = 1 - smoothstep(0, .16, radius - 1.1 * _Reveal);
                float wash = sin(p.x*8 + sin(p.y*7 - time*.9) + time) * .5 + .5;
                float3 tint = lerp(float3(.025,.42,.59), float3(1,.40,.18), wash);
                float pool = radius + .067*sin(9*p.y+wash*4+time*.6) + .055*wash;
                // A wet pigment front, followed by a thinner settling tide mark.
                float bleed = .018*sin(31*p.x+13*p.y+wash*5) + .012*sin(47*p.y-21*p.x);
                float ink = pool + bleed;
                float rim = 1-smoothstep(.006,.042,abs(ink-.61));
                float tide = 1-smoothstep(.003,.019,abs(ink-.51+.04*wash));
                float bloom = 1-smoothstep(.02,.13,abs(ink-.78*_Reveal));
                tint = lerp(tint,float3(.025,.14,.34),.48*tide);
                tint = lerp(tint,float3(1,.81,.44),rim);
                float opacity = fade * min(.68,.17 + .17*wash + .29*rim + .13*tide + .14*bloom);
                if (_CyberMix > 0)
                {
                    float edge = .66*saturate(pool)+.02;
                    float blend = smoothstep(edge,edge+.30,_CyberMix);
                    float2 cell = abs(frac(p*6 + float2(0,time*.22)) - .5);
                    float lines = smoothstep(.43,.48,max(cell.x,cell.y));
                    float pulse = .6 + .4 * sin(radius*20 - time*3);
                    float ring = 1-smoothstep(.005,.022,abs(radius-.66));
                    float3 neon = lerp(float3(.16,.9,1),float3(.92,.22,.79),pulse);
                    tint = lerp(tint,lerp(neon,float3(.64,1,1),ring),blend);
                    opacity = lerp(opacity,fade*(.055+max(lines*.42*pulse,ring*.55)),blend);
                }
                if (_LakeReveal > 0)
                {
                    float3 eye = mul(_WorldToLake,float4(GetCameraPositionWS(),1)).xyz;
                    float3 ray = mul((float3x3)_WorldToLake,input.worldPos-GetCameraPositionWS());
                    // Intersect the viewing ray with the middle of the relief.
                    // Coordinates follow RoomWindowLandscape.CreateLakeMesh.
                    float depth = .0175-eye.z;
                    if (abs(ray.z) > .00001 && depth*ray.z > 0)
                    {
                        float2 xy = eye.xy + ray.xy*(depth/ray.z);
                        float2 q = abs((xy-float2(0,.258))/float2(.16,.258));
                        float2 square = q*q;
                        float edge = dot(square*square,q);
                        float margin = 1-smoothstep(1.22,2.1,edge);
                        opacity *= 1-margin*smoothstep(.08,.64,_LakeReveal);
                    }
                }
                return half4(tint, opacity * reveal * _Reveal);
            }
            ENDHLSL
        }
    }
}
