Shader "MagicMR/CharredSurface"
{
    Properties
    {
        _CharMap("Ash / fissure / heat / height",2D)="white"{}
        _Metal("Heat affected metal",Range(0,1))=0
        _Heat("Cooling ember heat",Range(0,1))=0
        _BurnProgress("Scorch front",Range(0,1))=1
        _OriginalTint("Clean surface",Color)=(1,.24,.015,1)
        _Part("Part",Float)=0
    }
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
            #include "LighterFinish.hlsl"
            TEXTURE2D(_CharMap); SAMPLER(sampler_CharMap);
            CBUFFER_START(UnityPerMaterial)
                float4 _CharMap_ST;
                half4 _OriginalTint;
                float _Metal, _Heat, _BurnProgress, _Part;
            CBUFFER_END
            struct A
            {
                float4 p:POSITION; float3 n:NORMAL;
                float2 uv:TEXCOORD0; float4 lift:TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct V
            {
                float4 p:SV_POSITION; float3 world:TEXCOORD0; float3 mm:TEXCOORD1;
                float3 n:TEXCOORD2; float2 uv:TEXCOORD3;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            // All authored pieces share the same normalized object coordinates.
            float arrival(float3 mm)
            {
                float lateral=.041*sin(mm.x*.37+mm.y*.19)+.029*sin(mm.z*.63+mm.x*.54);
                return .08+.78*saturate((36-mm.y)/76)+lateral;
            }
            V Vert(A a)
            {
                V o;
                UNITY_SETUP_INSTANCE_ID(a);
                UNITY_TRANSFER_INSTANCE_ID(a,o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 p=a.p.xyz;
                if(_Part<.5 && _Metal<.5) p-=a.lift.xyz;
                o.mm=p*float3(25,80,12);
                float raised=smoothstep(.0,.12,_BurnProgress-arrival(o.mm));
                if(_Part<.5 && _Metal<.5 && a.lift.w>.5)
                {
                    // Hold unburned relief under the smooth factory surface.
                    p.xz*=lerp(.92,1,raised);
                    p+=a.lift.xyz*raised;
                }
                // Slightly buckle the upper rim, soften and slump the push lever.
                if(_Part==1)
                    p.y+=.0045*raised*smoothstep(31,35,o.mm.y)*sin(.51*o.mm.x+.4*o.mm.z);
                if(_Part==3)
                    p.y-=raised*(.012+.006*sin(o.mm.x*.85)) * smoothstep(25,29,o.mm.y);
                o.p=TransformObjectToHClip(p);
                o.world=TransformObjectToWorld(p);
                o.n=TransformObjectToWorldNormal(a.n);
                o.uv=a.uv;
                return o;
            }

            half4 Frag(V i):SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 n=normalize(i.n);
                float3 view=GetWorldSpaceNormalizeViewDir(i.world);
                Light key=GetMainLight();
                float3 l=key.direction;
                float2 uv=(_Part<.5 && _Metal<.5) ? i.uv : (i.mm.xy+i.mm.z*float2(.51,.27))/46+float2(.43,.015);
                float4 detail=SAMPLE_TEXTURE2D(_CharMap,sampler_CharMap,uv);
                float4 fleck=SAMPLE_TEXTURE2D(_CharMap,sampler_CharMap,uv*4+float2(.31,.23));
                float ash=detail.r, crack=detail.g, mottle=detail.b;
                float timeFromFront=_BurnProgress-min(.906,arrival(i.mm)-.13*(mottle-.5)-.035*(fleck.a-.5));
                float started=smoothstep(0,.05,_BurnProgress);
                float burn=smoothstep(-.035,.054,timeFromFront)*started;
                float front=(1-smoothstep(.003,.044,abs(timeFromFront)))*_Heat*started;
                float height=saturate((i.mm.y+40)/63);

                // Fine pitting follows the large, physically modelled flakes.
                float3 dx=ddx(i.world),dy=ddy(i.world);
                float3 r1=cross(dy,n),r2=cross(n,dx);
                float det=dot(dx,r1);
                float h=detail.a+.21*fleck.a;
                float3 slope=(r1*ddx(h)+r2*ddy(h))*sign(det)/max(abs(det),1e-12);
                float scale=length(TransformObjectToWorldDir(float3(0,1,0),false))/.08;
                n=normalize(n-slope*scale*burn*lerp(.00019,.000026,_Metal));
                half diffuse=saturate(dot(n,l)*.65+.35);
                half rim=pow(saturate(1-dot(n,view)),3);
                half gloss=saturate(dot(n,normalize(l+view)));
                half3 fill=clamp(SampleSH(n),.26,.48)+key.color*(.15+.61*diffuse);
                half3 clean=0;
                if(_BurnProgress<1)
                {
                    float finish=_Metal>.5?1:(_Part==0?0:(_Part==3?3:2));
                    float polish=finish==0?.83:(finish==3?.52:.38);
                    clean=LighterFinish(i.mm,n,view,_OriginalTint.rgb,finish,i.uv,polish,.86);
                }
                half3 finalColor;
                if(_Metal>.5)
                {
                    // Oxide bands follow the hot lip and deposits below the vents.
                    float patina=saturate((i.mm.y-23)/12+.48*(mottle-.5)+.15*sin(i.mm.x*.48));
                    float stain=smoothstep(.56,.87,patina);
                    half3 steel=lerp(half3(.27,.235,.18),half3(.15,.079,.043),smoothstep(.01,.35,patina));
                    steel=lerp(steel,half3(.087,.057,.12),smoothstep(.27,.46,patina));
                    steel=lerp(steel,half3(.048,.09,.145),smoothstep(.43,.63,patina));
                    steel=lerp(steel,half3(.021,.020,.022),stain);
                    if(_Part==2) steel=lerp(half3(.048,.047,.047),half3(.31,.27,.21),saturate((i.mm.y-36)*.38+mottle*.34));
                    float wear=smoothstep(.62,.98,ash+.18*fleck.r);
                    float edge=smoothstep(34.35,35,i.mm.y)*(_Part==1);
                    steel=lerp(steel,half3(.42,.39,.34),saturate(.18*wear+.41*edge+.34*rim));
                    float port=abs(i.mm.x-clamp(round(i.mm.x/3.8),-2,2)*3.8);
                    float soot=(1-smoothstep(.5,2.2,port))*smoothstep(27,30,i.mm.y)*(1-smoothstep(31,34.5,i.mm.y));
                    if(_Part==1) steel*=1-.65*soot*smoothstep(5,6,i.mm.z);
                    finalColor=(steel*(.57+fleck.r*.46)*fill+pow(gloss,24)*(.13+.18*wear)+.032*rim)*saturate(i.uv.x);
                }
                else
                {
                    float powder=smoothstep(.37,1,ash*.74+.37*fleck.r+.11*height);
                    float vein=saturate(crack+.35*fleck.g);
                    half3 carbon=lerp(half3(.009,.007,.008),half3(.063,.052,.045),mottle);
                    carbon=lerp(carbon,half3(.29,.27,.24),powder*powder*.67);
                    carbon*=.61+.66*fleck.a;
                    carbon=lerp(carbon,half3(.003,.002,.002),vein*.98);
                    float remnant=1-smoothstep(.012,.077,height+.29*(mottle-.49)+.086*(fleck.r-.45));
                    carbon=lerp(carbon,half3(.58,.05,.006),remnant*(1-vein)*.77);
                    if(_Part==3) carbon=lerp(carbon,half3(.135,.011,.004),.55*mottle);
                    if(_Part==4) carbon=half3(.002,.001,.001);
                    if(_Part==5) carbon*=.46;
                    float pockets=smoothstep(.51,.79,mottle+.20*fleck.r+.12*sin(i.mm.y*.66+i.mm.x*.25));
                    float spark=pow(saturate(crack*1.22),2.1)*pockets*smoothstep(.025,.23,height);
                    if(_Part!=0) spark=0;
                    float hot=_Heat*(.87+.13*sin(i.mm.y*1.7+_Time.y*8));
                    half3 coal=half3(1,.095,.007)*spark*(.036+hot*2.35)
                              +half3(1,.46,.032)*pow(spark,3)*hot;
                    finalColor=carbon*fill+(.018*rim+.035*pow(gloss,11))*(1-vein)+coal;
                }
                half3 flash=half3(1,.23,.025)*front*lerp(1.35,.21,_Metal);
                return half4(lerp(clean,finalColor,burn)+flash,1);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
    }
}
