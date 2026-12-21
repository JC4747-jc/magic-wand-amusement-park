Shader "MagicMR/FlowerVertexLit"
{
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct Attributes { float4 positionOS:POSITION; float3 normalOS:NORMAL; half4 color:COLOR; float4 surface:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 positionCS:SV_POSITION; float3 normalWS:TEXCOORD0; half4 color:COLOR; float4 surface:TEXCOORD1; half3 view:TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
            Varyings Vert(Attributes v)
            {
                Varyings o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.positionCS=TransformObjectToHClip(v.positionOS.xyz);
                o.normalWS=TransformObjectToWorldNormal(v.normalOS);
                o.color=v.color;
                o.surface=v.surface;
                o.view=GetWorldSpaceNormalizeViewDir(TransformObjectToWorld(v.positionOS.xyz));
                return o;
            }
            half4 Frag(Varyings i, FRONT_FACE_TYPE front:FRONT_FACE_SEMANTIC):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                half3 n=normalize(i.normalWS)*IS_FRONT_VFACE(front,1,-1);
                Light light=GetMainLight();
                half3 c=i.color.rgb;
                float t=i.surface.x, u=i.surface.y, phase=i.surface.w;
                float edge=abs(u);
                if(i.surface.z>1.5)
                {
                    float veinDistance=abs(frac((t-.23*edge-.085*edge*edge)*9+.5)-.5);
                    half veins=(1-smoothstep(.012,.068+fwidth(veinDistance),veinDistance))*saturate(1-edge)*sin(t*3.14159);
                    half midrib=1-smoothstep(.009,.045+fwidth(u),edge);
                    c=lerp(c,half3(.49,.70,.12),.36*midrib+.085*veins);
                }
                else if(i.surface.z>.5)
                {
                    float v=u*(18+4*t)+phase+.42*sin(u*9+phase+t*3);
                    half stria=sin(v*3.14)*.045+sin(v*6.28)*.018;
                    c*=1+stria*saturate(1-fwidth(v))+.13*smoothstep(.93,1,t);
                }
                half diffuse=saturate(dot(n,light.direction)*.55+.45);
                half rim=1-saturate(dot(n,normalize(i.view)));
                half3 illumination=clamp(SampleSH(n),.26,.50)+light.color*(.15+.64*diffuse);
                return half4(c*(illumination+.13*rim*rim),1);
            }
            ENDHLSL
        }
    }
}
