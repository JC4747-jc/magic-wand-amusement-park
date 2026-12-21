Shader "MagicMR/IceCrystal"
{
 Properties { _Freeze("Freeze",Range(0,1))=1 }
 SubShader
 {
  Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
  Pass
  {
   Cull Off
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   #pragma multi_compile_instancing
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   CBUFFER_START(UnityPerMaterial)
   float _Freeze;
   float4 _BaseHeight;
   CBUFFER_END
   struct A { float3 p:POSITION; float3 n:NORMAL; float3 b:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
   struct V { float4 p:SV_POSITION; float3 b:TEXCOORD0; float3 n:TEXCOORD1; float3 world:TEXCOORD2; float3 local:TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
   V Vert(A i)
   {
     V o;
     UNITY_SETUP_INSTANCE_ID(i);
     UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
     o.world=TransformObjectToWorld(i.p);
     float h=(o.world.y-_BaseHeight.x)/max(.01,_BaseHeight.y);
     // Use the common base rather than individual shard pivots as the ice expands.
     if(_Freeze<1)
         o.world.xz=lerp(_BaseHeight.zw,o.world.xz,.55+.45*smoothstep(-.12,.27,1.54*_Freeze-h));
     o.p=TransformWorldToHClip(o.world);
     o.n=TransformObjectToWorldNormal(i.n);
     o.b=i.b;
     o.local=i.p;
     return o;
   }
   half4 Frag(V i):SV_Target
   {
     UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
     float3 n=normalize(i.n);
     float3 v=normalize(GetCameraPositionWS()-i.world);
     float rim=pow(saturate(1-abs(dot(n,v))),3);
     float3 d=i.b/max(fwidth(i.b),.0001);
     float seam=1-smoothstep(.04,.93,min(d.x,min(d.y,d.z)));
     float vein=sin(dot(i.local,float3(23,39,27))+sin(i.local.y*85)*.4);
     float2 u=(i.world.xz-_BaseHeight.zw)/max(.01,_BaseHeight.y);
     float front=1.49*_Freeze-.09-(i.world.y-_BaseHeight.x)/max(.01,_BaseHeight.y)
        +.05*sin(u.x*19+u.y*23)+.024*cos(u.y*53-u.x*45);
     if(_Freeze<1) clip(front);
     float fleck=frac(sin(dot(floor(i.local*160),float3(17,29,83)))*327.2);
     float sky=saturate(.36+.48*reflect(-v,n).y+.09*vein+.07*fleck);
     float3 blue=lerp(float3(.008,.10,.32),float3(.23,.84,1),sky);
     float shine=pow(saturate(dot(reflect(-v,n),normalize(float3(-.5,.8,.3)))),16);
     float3 c=lerp(blue,float3(.84,1,1),saturate(rim+seam*(.43+.24*vein)+shine+step(.983,fleck)*.45));
     return half4(lerp(float3(.78,.96,1),c,_Freeze<1?smoothstep(0,.20,front):1),1);
   }
   ENDHLSL
  }
 }
}
