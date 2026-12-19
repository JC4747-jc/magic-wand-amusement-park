Shader "MagicMR/PhotoCard"
{
 Properties {
  _BaseMap("Photo",2D)="white"{}
  _Peel("Peel seconds",Float)=-1
 }
 SubShader
 {
  Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
  Pass
  {
   Cull Off
   HLSLPROGRAM
   #pragma target 3.5
   #pragma vertex Vert
   #pragma fragment Frag
   #pragma multi_compile_instancing
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
   CBUFFER_START(UnityPerMaterial)
   float _Peel;
   CBUFFER_END
   struct A { float4 p:POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
   struct V { float4 p:SV_POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
   V Vert(A i){V o;UNITY_SETUP_INSTANCE_ID(i);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);o.p=TransformObjectToHClip(i.p.xyz);o.uv=i.uv;return o;}
   half4 Frag(V i):SV_Target{
    UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
    // Match RoomPhotoTransfer.PeelDelay at each particle's source cell.
    uint2 cell=(uint2)min(floor(saturate(i.uv)*float2(32,48)),float2(31,47));
    uint key=cell.x+32u*cell.y;
    float delay=.004*cell.x+.002*cell.y+.09*((key*37u)%101u)/100;
    clip(delay-_Peel);
    half3 color=SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv).rgb;
    color+=half3(.28,.48,.58)*(1-smoothstep(0,.028,delay-_Peel));
    return half4(color,1);
   }
   ENDHLSL
  }
 }
}
