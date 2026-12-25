// ZERO HOUR - the planet: coastlines, climate, clouds, atmosphere and the lights of the network
#pragma once
#include "../render/render.h"
constexpr float RE=6371.f,RA=6471.f; // km
struct Earth{int W=8192,H=4096;std::vector<uint8_t> land,cloud;std::vector<uint16_t> lights,net;std::vector<unsigned char> marble,topo;int mw=0,mh=0,tw=0,th=0;std::vector<V3> trans; // transmittance LUT
 V3 ax{1,0,0},ay{0,1,0},az{0,0,1};V3 sun{0,1,0};float sunE=20;float night=1;float netPulse=0;float moonGain=1,overcast=0,starGain=1;V3 subGeo{0,0,1};
 void build(const std::string&dir);void orient(float lat,float lon,float spin); // which point sits under local +Y
 V3 toGeo(V3 n)const{return V3(dot(n,ax),dot(n,ay),dot(n,az));} // local direction -> earth fixed (z = north)
 V3 T(float h,float mu)const;                   // transmittance to space
 void air(V3 ro,V3 rd,float t0,float t1,int n,float j,V3&L,V3&Tr)const;
 V3 ground(V3 n,V3 rd,float distKm,float foot,Sampler*S)const;     // lit surface + clouds + lights at a point
 V3 trace(V3 ro,V3 rd,float cone,Sampler*S,int steps,float&hitT,V3&Tr)const; // full planet along a ray, km, centre at origin
 V3 stars(V3 d,float cone)const;};
bool sphere(V3 ro,V3 rd,float R,float&t0,float&t1);
