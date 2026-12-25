// ZERO HOUR - Helios Crown: the orbital solar installation, and light transport in space
#pragma once
#include "earth.h"
struct Orbital{World&W;Earth E;int mTug=-1,mInner=-1,mPetal[3]={-1,-1,-1};float alt=800;std::vector<V3> sisters; // km
 float beam=1;float cloudOn=0,feather=.72f,glow=1,halo=1;V3 moon{-.45f,.55f,-.70f};bool showStation=true;
 explicit Orbital(World&w):W(w){}
 void build();void animate(float t,float sh);
 V3 km(V3 p)const{return V3(p.x*.001f,p.y*.001f+RE+alt,p.z*.001f);} // station metres -> earth centred km
 V3 background(V3 o,V3 d,float cone,Sampler*S,int steps,float&hit)const;
 V3 beamGlow(V3 o,V3 d,float tmax)const;
 void clouds(V3 ro,V3 rd,float tmax,Sampler&S,V3&L,V3&T)const;
 V3 sunSeen{0,0,0};void meterSun(V3 o,float time);V3 glare(V3 d)const;
 void trace(V3 o,V3 d,float time,float cone,Sampler&S,Px&out)const;
 void ray(V3 o,V3 d,float time,float cone,Sampler&S,Px&out)const;};
