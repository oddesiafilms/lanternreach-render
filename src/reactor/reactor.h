// ZERO HOUR - the Core: a buried power station, twelve pillars around one machine
#pragma once
#include "../render/render.h"
struct CoreLight{V3 p;V3 col;float r;V3 q;int type;float phase;}; // type 0 sphere, 1 line p-q, 2 disk facing down
struct Reactor{World&W;std::vector<CoreLight> L,live;int mRing[3]={-1,-1,-1};float sig=1/150.f;V3 amb{.0028f,.0046f,.0074f};
 explicit Reactor(World&w):W(w){}
 void build();void animate(float t,float sh);void lightsAt(float t);
 V3 sampleLights(V3 P,V3 N,V3 wo,const Mtl*m,float time,Sampler&S)const;
 void ray(V3 o,V3 d,float time,float cone,Sampler&S,Px&out)const;};
float coreEnergy(float t); // 0 dormant .. 1 full power
