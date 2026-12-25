// ZERO HOUR - light transport for the city: haze, clouds, reflections, street light
#pragma once
#include "city.h"
#include "../render/render.h"
struct CityRender{City&C;World&W;std::vector<LocalLight> near;float fogD=1/3300.f,fogH=300,fogBase=1/12000.f;float mist=1/900.f,mistH=38;V3 hazeTint{.50f,.86f,1.45f};float hazeGain=1.5f;float cloudH=1850,cloudCover=.55f;V3 skyBase{.0050f,.0080f,.0150f};float ambient=1;bool useLights=false;V3 moonDir{.78f,.34f,.62f};float moon=1;float upClouds=1;float murk=0;V3 murkCol{.012f,.019f,.034f};V3 beam(V3 o,V3 d,float t)const;
 explicit CityRender(City&c):C(c),W(c.W){}
 void gather(V3 cam,float rad);
 V3 sky(V3 o,V3 d,bool cheap)const;float gridPower(V2 p)const;
 void haze(V3 o,V3 d,float t,int steps,float j,V3&T,V3&S)const;
 V3 incoming(V3 o,V3 d,float time,float cone,float clampE,float j,int depth)const;
 V3 localLight(V3 P,V3 N,V3 wo,const Mtl&m,float time,Sampler&S)const;
 void ray(V3 o,V3 d,float time,float cone,Sampler&S,Px&out)const;
};
