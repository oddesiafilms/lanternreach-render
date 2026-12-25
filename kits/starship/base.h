#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
#include <algorithm>
#include <functional>
#include <omp.h>
#include <embree4/rtcore.h>
using namespace std;
struct V{float x=0,y=0,z=0;V(){}V(float a,float b,float c):x(a),y(b),z(c){}explicit V(float a):x(a),y(a),z(a){}};
inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
inline V operator*(V a,float s){return{a.x*s,a.y*s,a.z*s};}inline V operator*(float s,V a){return a*s;}inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
inline V operator/(V a,float s){return a*(1/s);}inline V operator-(V a){return{-a.x,-a.y,-a.z};}inline V&operator+=(V&a,V b){a=a+b;return a;}
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float len(V a){return sqrtf(dot(a,a));}inline V nrm(V a){float l=len(a);return l>1e-20f?a/l:V(0,1,0);}
inline float clp(float x,float a=0,float b=1){return x<a?a:x>b?b:x;}inline float mix(float a,float b,float t){return a+(b-a)*t;}inline V mix(V a,V b,float t){return a+(b-a)*t;}
inline float sst(float a,float b,float x){float t=clp((x-a)/(b-a));return t*t*(3-2*t);}
const float PI=3.14159265f;
inline uint32_t hsh(uint32_t x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return x;}
inline uint32_t hsh(int a,int b,int c=0){return hsh(uint32_t(a)*73856093u^hsh(uint32_t(b)*19349663u^hsh(uint32_t(c)*83492791u+77)));}
inline float h01(int a,int b,int c=0){return (hsh(a,b,c)&0xffffff)/16777216.f;}
struct Rng{uint32_t s;Rng(uint32_t a=1):s(hsh(a)|1){}float u(){s^=s<<13;s^=s>>17;s^=s<<5;return (s&0xffffff)/16777216.f;}float r(float a,float b){return a+(b-a)*u();}int i(int n){return int(u()*n)%n;}};
inline float vn(V p){int x=floorf(p.x),y=floorf(p.y),z=floorf(p.z);float fx=p.x-x,fy=p.y-y,fz=p.z-z;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);fz=fz*fz*(3-2*fz);
 auto H=[&](int i,int j,int k){return h01(x+i,y+j,z+k);};
 return mix(mix(mix(H(0,0,0),H(1,0,0),fx),mix(H(0,1,0),H(1,1,0),fx),fy),mix(mix(H(0,0,1),H(1,0,1),fx),mix(H(0,1,1),H(1,1,1),fx),fy),fz);}
inline float fbm(V p,int o){float a=.5,s=0;for(int i=0;i<o;i++){s+=a*vn(p);p=p*2.03f+V(17.1,3.7,9.2);a*=.5;}return s;}
struct M3{V x,y,z;V operator*(V p)const{return x*p.x+y*p.y+z*p.z;}V inv(V p)const{return{dot(x,p),dot(y,p),dot(z,p)};}};
inline M3 mul(const M3&a,const M3&b){return{a*b.x,a*b.y,a*b.z};}
inline M3 rotAxis(V a,float t){a=nrm(a);float c=cosf(t),s=sinf(t);auto f=[&](V v){return v*c+cross(a,v)*s+a*(dot(a,v)*(1-c));};return{f({1,0,0}),f({0,1,0}),f({0,0,1})};}
// keyed cubic curve
struct Crv{vector<float>T,Y;float operator()(float t)const{int n=T.size();if(t<=T[0])return Y[0];if(t>=T[n-1])return Y[n-1]+0;int i=upper_bound(T.begin(),T.end(),t)-T.begin()-1;
  auto m=[&](int k){if(k<=0)return (Y[1]-Y[0])/(T[1]-T[0])*(k<0?0:1);if(k>=n-1)return (Y[n-1]-Y[n-2])/(T[n-1]-T[n-2]);float a=(Y[k]-Y[k-1])/(T[k]-T[k-1]),b=(Y[k+1]-Y[k])/(T[k+1]-T[k]);if(a*b<=0)return 0.f;float w=(T[k+1]-T[k])/(T[k+1]-T[k-1]);return a*w+b*(1-w);};
  float h=T[i+1]-T[i],u=(t-T[i])/h,u2=u*u,u3=u2*u;return Y[i]*(2*u3-3*u2+1)+h*m(i)*(u3-2*u2+u)+Y[i+1]*(-2*u3+3*u2)+h*m(i+1)*(u3-u2);}};
// ---- planet chart: x right, y up (height), z forward along the chase
const double R0=60000;const V PC(0,-60000,0);
struct Fr{V o;M3 m;};
inline Fr chart(V p){double a=p.z/R0,b=p.x/R0,ca=cos(a),sa=sin(a),cb=cos(b),sb=sin(b),r=R0+p.y;return{V(r*sb,r*cb*ca-R0,r*cb*sa),{V(cb,-sb*ca,-sb*sa),V(sb,cb*ca,cb*sa),V(0,-sa,ca)}};}
inline float alt(V w){double y=w.y+R0;return float(sqrt(double(w.x)*w.x+y*y+double(w.z)*w.z)-R0);}
