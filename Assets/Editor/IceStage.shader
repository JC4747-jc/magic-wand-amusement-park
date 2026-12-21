Shader "Hidden/IceStage"
{
 SubShader
 {
  Pass
  {
   Cull Off
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   float4 _Pieces[32];
   struct V {float4 pos:SV_POSITION; float3 w:TEXCOORD0;};
   V vert(float3 p:POSITION) {
    V o;
    o.w=TransformObjectToWorld(p);
    o.pos=TransformWorldToHClip(o.w);
    return o;
   }
   half4 frag(V i):SV_Target {
    float2 p=i.w.xz/.08;
    float shadow=0,light=0;
    for(int k=0;k<32;k++){
     float4 s=_Pieces[k];
     float2 d=p-s.xz;
     float dd=dot(d,d);
     shadow+=s.w*exp(-dd/(.026+.12*s.y)-4*s.y);
     light+=s.w*exp(-dd*5-2*s.y);
    }
    float haze=exp(-.11*dot(p-float2(.7,1.9),p-float2(.7,1.9)));
    float3 base=float3(.004,.01,.027)+float3(.026,.078,.127)*haze;
    base+=float3(.01,.13,.21)*(1-exp(-light*.37));
    base*=.19+.81*exp(-shadow*1.4);
    return half4(base,1);
   }
   ENDHLSL
  }
 }
}
