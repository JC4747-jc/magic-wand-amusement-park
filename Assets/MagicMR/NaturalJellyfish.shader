Shader "MagicMR/NaturalJellyfish"
{
    Properties
    {
        _BaseColor("Pearl tint",Color)=(0.72,0.83,0.88,1)
        _Phase("Pulse phase",Float)=0
        _Opacity("Visibility",Range(0,1))=1
        _Motion("Motion strength",Range(0,1))=1
    }
    SubShader
    {
        Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent"}
        Blend One OneMinusSrcAlpha
        ZWrite Off
        Cull Off
        Pass
        {
            Tags {"LightMode"="UniversalForward"}
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half4 _BaseColor;float _Phase,_Opacity,_Motion;
            CBUFFER_END
            struct A {float4 positionOS:POSITION;float3 normalOS:NORMAL;half4 colour:COLOR;float2 uv:TEXCOORD0;float2 anatomy:TEXCOORD1;UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct V {float4 positionCS:SV_POSITION;float3 positionWS:TEXCOORD0;half3 normalWS:TEXCOORD1;half4 colour:COLOR;float2 uv:TEXCOORD2;float role:TEXCOORD3;UNITY_VERTEX_OUTPUT_STEREO};
            V Vert(A input)
            {
                V output=(V)0;UNITY_SETUP_INSTANCE_ID(input);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                float3 p=input.positionOS.xyz;float pulse=sin(_Phase)*_Motion;
                p.xz*=1-pulse*.07;p.y*=1+pulse*.10;
                float along=input.anatomy.y,role=input.anatomy.x;
                if(role>0.5&&role<2.5)
                {
                    // Transport a bend down each arm. Keep every cross-section
                    // together and leave the attachment on the pulsing bell.
                    bool arm=role>1.5;
                    float angle=arm?floor(input.uv.x*4)*1.5707963+.35:input.uv.x*6.2831853;
                    float2 radial=float2(cos(angle),sin(angle));
                    if(!arm)
                    {
                        // Match the 48 marginal tube axes in NaturalJellyfishAssetBuilder.
                        // Widen the cross-section, not the bell radius. Analytic centres
                        // keep duplicate seam vertices coincident, even at grazing angles.
                        // Estimate the projected bell diameter as a fraction of view height.
                        // Use one value across the bell so its two sides stay balanced.
                        float radiusWS=.118*length(mul((float3x3)UNITY_MATRIX_M,float3(1,0,0)));
                        float clipW=abs(TransformObjectToHClip(float3(0,0,0)).w);
                        float diameter=radiusWS*abs(UNITY_MATRIX_P._m11)/max(.001,clipW);
                        // A fixed model-space multiplier loses the narrow ends between pixels.
                        // Estimate one pixel in local space. Cap widening on distant lamps
                        // so adjacent strands retain gaps even when the bell is tiny.
                        float pixel=.236/max(1.0,diameter*_ScaledScreenParams.y);
                        float strand=round(input.uv.x*48);
                        float2 axis=radial*(.118+.003*along*sin(along*2.5+strand));
                        float radius=lerp(.00065,.00013,along);
                        float target=min(.0027,pixel*lerp(.97,.68,along));
                        float expand=max(0.0,target/radius-1.0);
                        p.xz+=(input.positionOS.xz-axis)*(1-pulse*.07)*expand;
                    }
                    float wave=_Phase-along*(arm?4.6:2.0);
                    float envelope=along*along*_Motion;
                    float spread=sin(wave+.35* sin(angle))*(arm?.018:.004);
                    float curl=sin(2*wave+angle)*(arm?.006:.0015);
                    p.xz+=envelope*(radial*spread+float2(-radial.y,radial.x)*curl);
                    // Scale only the root height. Avoid stretching the entire
                    // trailing membrane by 20 percent over a stroke.
                    if(arm)
                    {
                        p.y-=pulse*.10*(input.positionOS.y+.008);
                        // Oral arm UVs encode -1..1 across the folded ribbon.
                        // Cup the distal edges so the membrane retains depth in profile.
                        float side=frac(input.uv.x*4)*25-1;
                        float fan=smoothstep(.32,.94,along)*_Motion;
                        float2 tangent=float2(-radial.y,radial.x);
                        // Broaden the last folds in model space for distant views.
                        float tip=smoothstep(.54,.96,along);
                        // A rounded pleat keeps the ribbon visible edge-on in both
                        // eyes. Keep the centreline fixed and ease in below the bell.
                        float pleat=smoothstep(.06,.55,along)*_Motion;
                        float cup=side*side*(2-side*side);
                        // Gather the folds before the end, keeping the four roots fixed.
                        float gather=smoothstep(.68,1,along);
                        p.xz+=(1-gather)*(tangent*side*fan*(.0032+.0048*tip+.0006*sin(wave))
                             +radial*(pleat*cup*(.010+.004*tip)+fan*side*.001*sin(wave+angle)));
                        float strandId=floor(input.uv.x*4);
                        // Open the four membranes below their common attachment.
                        // Ease out the baked lateral bend before adding a travelling twist.
                        float openArm=smoothstep(.04,.74,along)*_Motion;
                        float bend=sin(along*2.7+strandId*.7)*.025*along;
                        float twist=.007*sin(wave+strandId*1.5707963);
                        p.xz+=openArm*(radial*.035+tangent*(twist-bend*.82));
                        float stagger=.012+.012*sin(strandId*2.4+.8);
                        p.y+=smoothstep(.35,1,along)*stagger+gather*.007*side*side;
                        p.xz+=gather*tangent*.010*sin(wave+angle)*_Motion;
                    }
                }
                output.positionWS=TransformObjectToWorld(p);output.positionCS=TransformWorldToHClip(output.positionWS);
                output.normalWS=TransformObjectToWorldNormal(input.normalOS);output.colour=input.colour;output.uv=input.uv;output.role=role;return output;
            }
            half4 Frag(V input,FRONT_FACE_TYPE front:FRONT_FACE_SEMANTIC):SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half3 normal=normalize(input.normalWS),view=SafeNormalize(GetWorldSpaceViewDir(input.positionWS));
                half rim=pow(1-saturate(abs(dot(normal,view))),2.2);
                half vein=0;
                if(input.role<.5)
                {
                    float radial=abs(sin(input.uv.x*100.53096+sin(input.uv.y*10)*.13));
                    vein=(1-smoothstep(.015,.09,radial))*smoothstep(.13,.7,input.uv.y);
                }
                Light light=GetMainLight();half diffuse=abs(dot(normal,light.direction));
                half3 colour=input.colour.rgb*_BaseColor.rgb*(.55+diffuse*.25)+half3(.45,.52,.55)*rim*.35;
                half pulse=.5+.5*cos(_Phase-input.uv.y*4);
                half3 glow=lerp(half3(.08,.74,1),half3(1,.18,.55),pulse);
                colour+=(vein*.6+rim*.28)*glow;
                if(input.role>0.5 && input.role<2.5)
                    colour+=glow*.18*(pulse*pulse*pulse);
                half alpha=saturate(input.colour.a*(.55+rim*.8)+vein*.075)*saturate(_Opacity);
                // Keep the inner membrane visible from below, with less
                // accumulation where front/back bell triangles overlap.
                if(input.role<.5){
                    // A travelling ring follows the radial UVs from crown to margin.
                    half band=pulse*pulse;
                    band*=band;
                    half margin=smoothstep(.82,1,input.uv.y);
                    colour+=glow*(.38+band*.95+margin*.65);
                    alpha=saturate(alpha*(1.35+band*.8+margin*.7))*IS_FRONT_VFACE(front,1,.35);
                }
                if(input.role>.5 && input.role<1.5)
                {
                    // A soft travelling highlight around the skirt. Match the
                    // azimuth seam and keep premultiplied opacity on dismissal.
                    half sweep=.5+.5*cos(input.uv.x*12.56637-_Phase-input.uv.y*1.6);
                    colour+=glow*(.12+.47*sweep*sweep);
                    alpha*=1-.82*smoothstep(.62,1,input.uv.y);
                }
                if(input.role>1.5&&input.role<2.5)
                {
                    // A soft folded membrane, without high-frequency alpha
                    // patterns that reveal triangles as a wire-like lattice.
                    float across=frac(input.uv.x*4)*25-1;
                    half edge=smoothstep(.52,1,abs(across));
                    half fold=.5+.5*sin(input.uv.y*45+across*2.4+2.4);
                    half crest=pulse*pulse;
                    alpha=input.colour.a*(.36+.23*fold+.15*edge)*saturate(_Opacity);
                    colour=input.colour.rgb*_BaseColor.rgb*(.42+diffuse*.12+fold*.14)
                           +glow*(.25+.5*crest+edge*(.32+.38*crest));
                    // A staggered pulse runs from each attachment out to the tip.
                    // Keep a faint continuous core between beats at small screen sizes.
                    float arm=floor(input.uv.x*4);
                    half beat=saturate(1-abs(frac(_Phase*.15915494-input.uv.y*.64-arm*.085)*2-1)*3);
                    half lightTrail=beat*beat*(3-2*beat);
                    half core=1-smoothstep(.18,.94,abs(across));
                    half charge=smoothstep(.1,.72,_Opacity);
                    half3 pearl=lerp(half3(.16,.87,1),half3(1,.43,.79),frac(arm*.5)*2);
                    half distal=smoothstep(.52,.94,input.uv.y);
                    colour+=pearl*(.28+.32*core+.82*lightTrail+.24*distal)*charge;
                    alpha=lerp(alpha,saturate(_Opacity),charge*(.10+.10*core+.18*lightTrail+.10*distal));
                }
                if(input.role>2.5)colour+=glow*(.46+.65*pulse);
                // A pair of luminous crests climbs the bell on summon.
                // Driven by visibility so an interrupted dismissal retraces the same path.
                if(input.role<.5 && _Opacity<1)
                {
                    half t=saturate(_Opacity);
                    half crest=1.48-1.85*t+.085*sin(input.uv.x*12.56637+t*5);
                    half distanceToCrest=abs(input.uv.y-crest);
                    half arc=1-smoothstep(.018,.095,distanceToCrest);
                    half haze=1-smoothstep(.04,.29,distanceToCrest);
                    half energy=4*t*(1-t);
                    colour+=energy*(arc*half3(.85,.98,1)+haze*half3(.35,.14,.52));
                    alpha=lerp(alpha,1,energy*(.44*arc+.16*haze)*IS_FRONT_VFACE(front,1,.22));
                }
                if(input.role>1.5 && input.role<2.5)
                    alpha*=(.76+.18*smoothstep(.10,.62,input.uv.y))*(1-smoothstep(.78,1,input.uv.y));
                return half4(colour*alpha,alpha);
            }
            ENDHLSL
        }
    }
}
