#ifndef MAGICMR_LIGHTER_FINISH_INCLUDED
#define MAGICMR_LIGHTER_FINISH_INCLUDED

// A low-frequency reflection rig for passthrough scenes without an environment
// probe. Its lobes follow the reflected view, including rotation of the lighter.
float LighterBand(float x, float center, float width)
{
    float d=(x-center)/width;
    return exp2(-d*d);
}
float LighterNoise(float2 p)
{
    float3 q=frac(float3(p.xyx)*float3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return frac((q.x+q.y)*q.z)-.5;
}
float3 LighterFinish(float3 mm,float3 n,float3 v,float3 pigment,float finish,
                     float2 surface,float polish,float metal)
{
    Light key=GetMainLight();
    float3 r=reflect(-v,n);
    float3 l=key.direction;
    float3 localOffset=TransformObjectToWorldDir(mm/float3(25,80,12),false);
    localOffset*=80/max(.001,length(TransformObjectToWorldDir(float3(0,1,0),false)));
    float u=r.x+.036*localOffset.x+.075*r.z-.12*r.y;
    float t=r.y+.009*localOffset.y;
    float f=saturate(1-dot(n,v));
    float fresnel=f*f*f*f;
    float gloss=saturate(dot(n,SafeNormalize(l+v)));
    float diffuse=saturate(dot(n,l)*.66+.34);
    float3 env=clamp(SampleSH(n),.18,.46)+clamp(key.color,0,1.4)*(.14+.49*diffuse);
    float2 p=mm.xy+float2(.57,.19)*mm.z;
    float pixel=max(length(ddx(p)),length(ddy(p)));
    float grain=LighterNoise(floor(p*17))*(1-smoothstep(.044,.18,pixel));
    float side=LighterBand(u,.71,.22)+LighterBand(u,-.68,.18);
    float stripLight=LighterBand(u,-.755,.045)+.57*LighterBand(u,.79,.055);
    float top=LighterBand(t,.62,.22);
    float strength=saturate(surface.x);
    float3 sky=float3(.79,.9,1);
    if(finish==1)
    {
        // Horizontal micro-scratches follow the stamped sheet. Filter the grain
        // by projected footprint so it does not sparkle when viewed at 1:1.
        float brush=LighterNoise(floor(float2(p.x*.33,mm.y*23)))+
            .55*LighterNoise(floor(float2(p.x*.08,mm.y*9)));
        brush*=1-smoothstep(.044,.24,pixel);
        float broad=LighterBand(u,-.21,.28)+.8*LighterBand(u,.31,.22);
        float shade=LighterBand(u,-.47,.18)+.66*LighterBand(u,.54,.115);
        float3 reflected=lerp(float3(.084,.064,.051),float3(.185,.22,.28),saturate(.48+t*.72));
        reflected*=1-.82*shade;
        reflected+=sky*(.45*side+.12*top+.113*broad+.195*stripLight+.065*fresnel);
        reflected+=float3(1,.97,.89)*(.412*LighterBand(u,-.12,.14)+.36*LighterBand(u,.345,.11));
        reflected+=.35*pow(gloss,66)+.083*pow(gloss,10);
        reflected*=.78+.28*env;
        reflected*=1+.145*brush+.076*grain;
        float shadow=1-.57*exp2(-max(0,mm.y-23.92)*2.5);
        float3 tint=lerp(pigment*1.65,float3(1.06,.59,.15),surface.y);
        return lerp(pigment*env,reflected*tint,metal)*shadow*strength;
    }
    float spec=.27*side+.31*stripLight+.15*top+.81*pow(gloss,100)+.24*fresnel;
    float satin=.055*pow(gloss,10)+.027*top;
    if(finish>1.5)
    {
        float ao=strength*(.48+.52*smoothstep(23,24,mm.y));
        if(mm.y<0)ao=strength;
        return (pigment*env*(1+grain*.12)+sky*(spec*.18*polish+satin*.36))*ao;
    }

    // Clear-coated moulded resin. Keep the core opaque for physical occlusion.
    float h=saturate((mm.y+40)/63);
    float3 resin=pigment*lerp(float3(.6,.46,.41),float3(1.14,1.40,1.36),h);
    float shadow=1-.57*exp2(-max(0,21.93-mm.y)*1.65);
    float heel=1-.33*exp2(-abs(mm.y+38.09)*6);
    float3 color=resin*env*(.93+.11*side)*(1+.027*grain);
    color+=float3(1,.105,.012)*(.073*LighterBand(h,.61,.43)+.04*fresnel);
    float vertical=.27+.73*LighterBand(h,.71,.34);
    float reflections=spec*.49*vertical+.035*LighterBand(u,.14,.32)+satin*.51;
    color+=lerp(float3(1,.73,.51),sky,.48)*reflections*polish*(1+.074*grain);
    return color*shadow*heel;
}
#endif
