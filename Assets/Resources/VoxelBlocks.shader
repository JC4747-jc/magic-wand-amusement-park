Shader "MagicMR/VoxelBlocks"
{
    Properties { _Palette ("Grid",2D)="white" {} }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent-10" }
        Pass
        {
            ZWrite On
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_Palette); SAMPLER(sampler_Palette);
            CBUFFER_START(UnityPerMaterial)
            float4 _Motion, _Palm;
            CBUFFER_END
            struct A
            {
                float3 corner:POSITION;
                float3 n:NORMAL;
                float2 uv:TEXCOORD0;
                float4 home:TEXCOORD1;
                float4 seed:TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct V
            {
                float4 p:SV_POSITION;
                float2 uv:TEXCOORD0;
                half3 color:TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };
            float3 Rotate(float3 a,float2 yaw,float2 pitch)
            {
                a.xy=float2(a.x*pitch.y-a.y*pitch.x,a.x*pitch.x+a.y*pitch.y);
                a.xz=float2(a.x*yaw.y-a.z*yaw.x,a.x*yaw.x+a.z*yaw.y);
                return a;
            }
            V Vert(A i)
            {
                V o;
                UNITY_SETUP_INSTANCE_ID(i);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float4 s=i.seed;
                float age=_Motion.x, time=_Motion.y, recall=_Motion.z, unit=_Motion.w/18;
                float3 home=i.home.xyz;
                float row=home.y/18;
                float grow=smoothstep(0,.30,age-.63-.58*row-.09*s.y);
                float3 centre=home*unit;
                centre.z=centre.z*grow-unit*1.8*sin(grow*3.14159);
                float2 coord=float2((home.x+3)/6,row);
                half3 color=SAMPLE_TEXTURE2D_LOD(_Palette,sampler_Palette,coord,0).rgb;
                float scale=unit*.958*grow;
                float3 n=i.n, corner=i.corner;
                if (time>0)
                {
                    float release=smoothstep(.0,.52,time-.17*s.z);
                    float gather=smoothstep(0,.59,recall-.20*s.x);
                    float fly=release*(1-gather);
                    // A brief radial impulse rolls into an orbit. During recall the
                    // orbit clock freezes and each block follows its own arc home.
                    float lane=floor(s.y*3);
                    float angle=6.283185*s.x+time*(1.6+.75*lane)+2.0*gather;
                    float2 orbit;
                    sincos(angle,orbit.x,orbit.y);
                    float radius=.042+.018*lane+.016*s.w;
                    float elevation=(lane-1)*.032+.028*sin(angle+lane*2)+.022*(s.z-.5);
                    float3 ring=float3(orbit.x*radius,elevation,orbit.y*radius*.75);
                    float3 burst=float3((s.x-.5)*.16,(s.y+.12)*.082,(s.z-.5)*.15);
                    centre=lerp(centre,_Palm.xyz+ring,fly);
                    centre+=burst*(sin(release*3.14159)*(1-gather)+.62*sin(gather*3.14159)*release);
                    float2 yaw,pitch;
                    sincos((time*(1+3*s.z)+s.w*5)*fly,yaw.x,yaw.y);
                    sincos((time*(.5+s.y)+s.z*3)*fly,pitch.x,pitch.y);
                    n=Rotate(n,yaw,pitch);
                    corner=Rotate(corner,yaw,pitch);
                    scale=lerp(scale,clamp(unit*1.56,.005,.010)*(.55+.76*s.w),fly);
                    float3 accent=s.w<.33 ? float3(1,.94,.32) : s.w<.65 ? float3(1,.36,.012) : float3(1,.76,.025);
                    color=lerp(color,accent,fly*step(.69,i.home.w));
                    color+=fly*float3(.095,.065,.006);
                }
                o.p=TransformObjectToHClip(centre+corner*scale);
                o.uv=i.uv;
                float light=.68+.54*dot(n,normalize(float3(-.46,.82,-.38)));
                o.color=color*light+max(n.y,0)*.11;
                return o;
            }
            half4 Frag(V i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float edge=max(abs(i.uv.x),abs(i.uv.y));
                half bevel=smoothstep(.82,1,edge);
                half bright=saturate(.48+.52*(i.uv.y-i.uv.x));
                return half4(i.color*(1-.36*bevel)+bevel*bright*.24,1);
            }
            ENDHLSL
        }
    }
}
