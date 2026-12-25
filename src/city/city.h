// ZERO HOUR - city assembly, transport network, autonomous traffic, airborne light volume
#pragma once
#include "towers.h"
#include "layout.h"
struct GlowGrid{ // coarse 3D field of light scattered by the city, used for haze and ambient
 int nx=0,ny=0,nz=0;V3 lo;float cx=40,cy=36;std::vector<V3> g;
 void init(float R,float H);void add(V3 p,V3 e);void solve();
 V3 at(V3 p)const;
};
struct LocalLight{V3 p;V3 col;float r;uint32_t seed;V3 ax;float cone;}; // cone = cos of cutoff about ax, -1 = omni // small emitters for explicit sampling
struct Vehicle{int path;float s0,v,lane;int type;uint32_t seed;V3 tint;};
struct City{
 World&W;Skyline S;GlowGrid glow;std::vector<LocalLight> lights;std::vector<Vehicle> veh;int mPod[3]={-1,-1,-1},mTrain=-1,mTrainNose=-1;
 explicit City(World&w):W(w){}
 void build();
 void traffic(float t,float shutter,V3 cam,float maxDist); // adds dynamic instances for this frame
 Xf onPath(int path,float s,float lane,float y,int dir,bool&ok)const;
 float travel(const Vehicle&v,V2 where,float t)const;
};
