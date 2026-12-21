Shader "MagicMR/SwanLakeWindow"
{
    Properties
    {
        _BaseMap("Lake", 2D)="white"{}
        _Opening("Opening", Range(0,1))=1
        _LandscapePhase("Wave phase", Float)=0
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="AlphaTest" "RenderType"="TransparentCutout" }
        Pass
        {
            Tags { "LightMode"="SRPDefaultUnlit" }
            Cull Off ZWrite On
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            CBUFFER_START(UnityPerMaterial)
                float _Opening, _LandscapePhase;
            CBUFFER_END
            struct Attr {float4 vertex:POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID};
            struct Vary {float4 pos:SV_POSITION; float2 uv:TEXCOORD0; half4 wave:TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO};
            float Wake(float2 uv,float2 center,float scale){
                float r=length((uv-center)*float2(1,4.8))*scale;
                return sin(46*r-13*_LandscapePhase)*saturate(1-r*1.8);
            }
            Vary Vert(Attr v){
                Vary o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float2 uv=v.uv;
                // Keep the two birds and distant shoreline stationary.
                float nearBird=smoothstep(.38,.42,uv.x)*(1-smoothstep(.94,.99,uv.x));
                float farBird=smoothstep(.10,.14,uv.x)*(1-smoothstep(.36,.40,uv.x));
                float water=(1-smoothstep(.49,.535,uv.y))
                    *(1-nearBird*smoothstep(.363,.397,uv.y))
                    *(1-farBird*smoothstep(.445,.465,uv.y))*smoothstep(.55,1,_Opening);
                float2 angles=float2(dot(uv,float2(14,94))+9*_LandscapePhase,
                                     dot(uv,float2(-21,147))-12*_LandscapePhase);
                float2 height,slope;
                sincos(angles,height,slope);
                float wake=Wake(uv,float2(.66,.41),1)+Wake(uv,float2(.24,.48),1.65);
                v.vertex.z+=water*(dot(height,float2(.00095,.00048))+.00038*wake);
                // Shift reflected detail with the local slope. Broader ripples
                // in the foreground, shorter distortions at the far waterline.
                // The unshifted UV still owns the opening and particle edge.
                float depth=1-smoothstep(.08,.49,uv.y);
                float2 bank=min(uv,1-uv);
                float flow=water*(.32+.68*depth)*smoothstep(.035,.12,min(bank.x,bank.y));
                float2 bend=float2(dot(slope,float2(.005,-.003))+.002*wake,
                                   dot(height,float2(.0014,.00075))+.00055*wake);
                o.wave=half4(water*(dot(slope,float2(.55,.45))+.45*wake),water,flow*bend);
                o.pos=TransformObjectToHClip(v.vertex.xyz); o.uv=uv; return o;
            }
            float Hash(float2 p){
                float3 q=frac(p.xyx*float3(.1031,.1030,.0973));
                q+=dot(q,q.yzx+33.33);
                return frac((q.x+q.y)*q.z);
            }
            half4 Frag(Vary i):SV_Target {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float2 uv=i.uv;
                float2 q=abs(uv*2-1);
                float edge=pow(pow(q.x,5)+pow(q.y,5),.2);
                float grain=Hash(floor(uv*float2(230,350)));
                float scallop=.021*sin(uv.y*92+uv.x*45)+.012*sin(uv.x*119-uv.y*59);
                // Start on the waterline. A broad current reaches the banks
                // before the sky clears. Preserve the final irregular silhouette.
                float spread=1-(1-_Opening)*(1-_Opening);
                float2 delta=uv-float2(.52,.51);
                float sweep=length(delta*float2(1.22,1.70));
                float front=1.34*_Opening-sweep+.034*sin(uv.x*25+spread*9);
                float rim=spread*(.98+scallop)-edge;
                // Settle the sky and side banks into a continuous torn edge.
                // Retain the grain on the moving front and the falling beads below.
                float settle=smoothstep(.66,.98,_Opening)*smoothstep(.24,.34,uv.y);
                float bankNoise=.5+.19*sin(uv.x*158+uv.y*129)+.11*sin(uv.x*271-uv.y*243);
                float erosion=lerp(grain,.86*bankNoise+.14*grain,settle);
                float coverage=min(rim,front)-.055*erosion;
                float lakeRim=0;
                // Let the lower bank spill into the room. All masks use mesh UVs
                // so the two eyes see the same beads, even on a tilted wall.
                if(uv.y<.24 && _Opening>.42){
                    float bank=smoothstep(.42,.88,_Opening);
                    float x=uv.x-.54;
                    float tongue=1-smoothstep(.05,.43,abs(x));
                    float lip=.169-.078*tongue+.016*sin(uv.x*23+2*_LandscapePhase)
                              +.008*sin(uv.x*54-4*_LandscapePhase);
                    float depth=lip-uv.y;
                    lakeRim=bank*smoothstep(-.036,.004,depth);
                    float shore=-2*depth+.047*(.5-grain)+.008*sin(uv.x*137);
                    // Sixteen rows per repeating tile. Integer scroll periods
                    // keep the phase wrap continuous without an extra texture.
                    float2 cell=uv*float2(56,90);
                    cell.x+=.54*sin(uv.y*55+uv.x*21+3*_LandscapePhase)+.25*sin(uv.y*108-uv.x*37);
                    float lane=Hash(float2(floor(cell.x),7));
                    cell.y+=lane*13+_LandscapePhase*(16/6.2831853)*(1+floor(lane*2));
                    float2 key=floor(cell);
                    key.y-=16*floor(key.y/16);
                    float seed=Hash(key);
                    float2 bead=frac(cell)-.5+float2(Hash(key+13.7)-.5,seed-.5)*.36;
                    float density=(1-smoothstep(.003,.089,depth))*smoothstep(.006,.041,uv.y);
                    float drop=(.32*density-length(bead*float2(1,.92)))*.11;
                    drop=min(drop,(density-seed*.86)*.06);
                    float torn=min(coverage,max(shore,drop));
                    coverage=lerp(coverage,torn,bank);
                }
                clip(coverage);
                half3 color=SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,uv+i.wave.zw).rgb;
                half crest=smoothstep(.52,1.12,i.wave.x);
                color*=1+.16*i.wave.x;
                color+=half3(.09,.17,.23)*crest*crest*i.wave.y;
                float glint=(1-smoothstep(0,.026,coverage))*smoothstep(.79,.99,grain);
                color+=lerp(half3(.34,.19,.08),half3(.07,.28,.45),lakeRim)*glint;
                half foam=(1-smoothstep(0,.085,coverage))*(1-smoothstep(.72,1,_Opening));
                color+=half3(.12,.38,.49)*foam*(.42+.58*grain);
                // A travelling thread follows the reveal, leaving short flecks in its wake.
                // Mesh coordinates keep both eyes and the particle edge in register.
                if (_Opening < .94 && coverage < .13) {
                    float strength=smoothstep(.015,.19,_Opening)*(1-smoothstep(.57,.94,_Opening));
                    float phase=dot(delta,float2(14,-9))+_Opening*17;
                    float current=.5+.5*sin(phase+1.4*sin(uv.y*21-_Opening*9));
                    float strand=abs(min(rim,front)-.047-.021*current);
                    float thread=1-smoothstep(.002,.014,strand);
                    float pulse=1-smoothstep(.012,.13,coverage);
                    float sparks=smoothstep(.86,.99,grain)*pulse;
                    color+=strength*(half3(.18,.62,.83)*thread*(.25+.75*current)
                                    +half3(1,.59,.19)*sparks*(1.35-current));
                }
                return half4(color,1);
            }
            ENDHLSL
        }
    }
}
