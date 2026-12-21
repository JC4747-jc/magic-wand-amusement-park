Shader "MagicMR/RiotPaper"
{
    Properties
    {
        _Print ("Screen print", 2D) = "white" {}
        _Still ("Fixed artwork", 2D) = "white" {}
        _Remix ("Reveal animated layers", Range(0,1)) = 1
        _Left ("Left visibility", 2D) = "black" {}
        _Right ("Right visibility", 2D) = "black" {}
        _Progress ("Peel", Range(0,1)) = 1
        _Back ("Stock, paper scraps and tape", Vector) = (0,0,0,0)
        _Front ("Subject, type, crest and accents", Vector) = (0,0,0,0)
        _Motion ("Accent clock, paper clock, palette, wipe", Vector) = (0,0,0,1)
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent+20" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Cull Off ZWrite Off
            Blend SrcAlpha OneMinusSrcAlpha, One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_local_fragment _ RIOT_STATIC
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_Print); SAMPLER(sampler_Print);
            TEXTURE2D(_Still); SAMPLER(sampler_Still);
            TEXTURE2D(_Left); SAMPLER(sampler_Left);
            TEXTURE2D(_Right); SAMPLER(sampler_Right);
            CBUFFER_START(UnityPerMaterial)
            float _Progress, _Remix;
            float4 _Back, _Front, _Motion;
            CBUFFER_END
            struct A {float4 p:POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct V {float4 p:SV_POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO};
            V Vert(A i)
            {
                V o;
                UNITY_SETUP_INSTANCE_ID(i);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.p=TransformObjectToHClip(i.p.xyz);
                o.uv=i.uv;
                return o;
            }
            half4 Tile(float2 p, float row, float col)
            {
                // Source file rows count from the top. Keep the mip footprint
                // away from the neighbouring cells and fade the outer gutter.
                float2 q=abs(p-.5);
                float edge=max(q.x,q.y);
                p=clamp(p,.021,.979);
                half4 c=SAMPLE_TEXTURE2D(_Print,sampler_Print,(p+float2(col,7-row))*.125);
                c.a*=1-smoothstep(.479,.496,edge);
                return c;
            }

            void Paste(inout half4 dst,half4 paper)
            {
                dst=dst*(1-paper.a)+half4(paper.rgb*paper.a,paper.a);
            }

            half3 Grade(half3 c, float mood)
            {
                half value=dot(c,half3(.25,.62,.13));
                if(mood<.5) return c;
                if(mood<1.5) return lerp(half3(.009,.008,.016),half3(1,.92,.76),smoothstep(.02,.72,value));
                if(mood<2.5) return lerp(c,c.brg,.78);
                if(mood<3.5) return lerp(half3(.018,.008,.028),half3(1,.96,.4),value)+half3(.78,.012,.04)*saturate(1-abs(value-.35)*3);
                if(mood<4.5) return lerp(c,c.gbr,.77);
                return lerp(half3(.011,.008,.03),half3(.33,1,.97),value)+half3(.64,.025,.27)*smoothstep(.025,.34,value);
            }

            half4 Frag(V i):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float2 uv=i.uv;
                half3 mask=SAMPLE_TEXTURE2D(_Left,sampler_Left,uv).rgb;
                #if defined(USING_STEREO_MATRICES)
                    if(unity_StereoEyeIndex==1) mask=SAMPLE_TEXTURE2D(_Right,sampler_Right,uv).rgb;
                #endif
                float row=floor(uv.y*21);
                float offset=sin(row*7+_Motion.x*19);
                float2 drift=float2(sin(_Motion.x*2.12),cos(_Motion.x*3.8));
                float2 shift=float2(sin(_Motion.y*3.77),cos(_Motion.y*2.45));
                float cut=uv.y+.13*(uv.x-.5)+.016*sin(uv.x*51)+.014*offset;
                float wave=_Progress*1.27-.14-cut;
                float2 paper=uv;
                paper.x+=saturate(1-abs(wave)*9)*offset*.045;
                #if defined(RIOT_STATIC)
                half4 print=SAMPLE_TEXTURE2D(_Print,sampler_Print,saturate(paper));
                #else
                half4 print=0;
                Paste(print,Tile(paper+.014*drift,7,_Front.w));
                Paste(print,Tile(paper,0,_Back.x));
                Paste(print,Tile(paper+.008*shift,1,_Back.y));
                Paste(print,Tile(paper-.011*shift.yx,2,_Back.z));
                Paste(print,Tile(paper,4,_Front.x));
                Paste(print,Tile(paper+.004*shift,3,_Back.w));
                Paste(print,Tile(paper-.005*drift,6,_Front.z));
                Paste(print,Tile(paper+.004*shift.yx,5,_Front.y));
                print.rgb/=max(.003h,print.a);
                // Change the ink in a torn diagonal sweep, never a full-field flash.
                float wipe=smoothstep(-.08,.08,_Motion.w*1.3-.15-cut);
                float previous=_Motion.z<.5 ? 5 : _Motion.z-1;
                print.rgb=lerp(Grade(print.rgb,previous),Grade(print.rgb,_Motion.z),wipe);
                // Switch between two actual sources without peeling the sheet off.
                if (_Remix<1)
                {
                    half4 still=SAMPLE_TEXTURE2D(_Still,sampler_Still,saturate(paper));
                    float reveal=smoothstep(-.055,.055,_Remix*1.36-.18-cut);
                    print=lerp(still,print,reveal);
                }
                #endif
                // Transfer highlights from the real plastic and convert them to print dots.
                float body=(1-smoothstep(.115,.138,abs(uv.x-.5)))*step(.15,uv.y)*step(uv.y,.858);
                float2 dotCell=frac(float2(uv.x*.8+uv.y,uv.y-uv.x*.8)*37)-.5;
                float dots=1-smoothstep(.18,.26,length(dotCell));
                float glare=smoothstep(.18,.56,mask.b)*body*mask.r;
                print.rgb*=lerp(1,.76+mask.b*.84,body);
                print.rgb=lerp(print.rgb,half3(1,.96,.83),glare*(.26+.68*dots));
                print.rgb=lerp(print.rgb,half3(1,.9,.55),.78*(1-smoothstep(.002,.036,abs(wave))));
                float protect=smoothstep(.18,.73,mask.g);
                print.a*=smoothstep(-.012,.01,wave)*(1-protect);
                // Keep holes in the visible cutout, including a hand over the casing.
                print.a*=lerp(1,smoothstep(.06,.52,mask.r),body*step(uv.y,.719));
                return print;
            }
            ENDHLSL
        }
    }
}
