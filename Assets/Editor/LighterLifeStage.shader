Shader "Hidden/LighterLifeStage"
{
    SubShader
    {
        Pass
        {
            Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            float4 _Base;
            struct Varyings
            {
                float4 vertex:SV_POSITION;
                float2 uv:TEXCOORD0;
            };
            Varyings Vert(float3 p:POSITION)
            {
                Varyings o;
                o.vertex=TransformObjectToHClip(p);
                o.uv=p.xy+.5;
                return o;
            }
            half4 Frag(Varyings i):SV_Target
            {
                float2 p=i.uv-.5;
                float ramp=smoothstep(-.47,.13,p.y);
                half3 bg=lerp(half3(.17,.38,.41),half3(.044,.137,.20),ramp);
                bg+=half3(.14,.23,.21)*exp(-dot(p,p)*5);
                float2 d=i.uv-_Base.xy;
                d.x*=1.11;
                float2 near=d/float2(.17,.032);
                float2 far=(d-float2(.042,.008))/float2(.24,.054);
                float ao=.48*exp(-dot(near,near)-_Base.z*5)+.24*exp(-dot(far,far)-_Base.z);
                float2 atFoot=float2(abs(d.x)-.132,d.y+.009)/float2(.058,.012);
                ao+=.37*exp(-dot(atFoot,atFoot)-_Base.z*15);
                bg*=1-ao;
                bg*=1-.37*dot(p,p);
                return half4(bg,1);
            }
            ENDHLSL
        }
    }
}
