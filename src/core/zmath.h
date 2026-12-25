// ZERO HOUR - core maths, hashing, noise
#pragma once
#include <cmath>
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <vector>
#include <array>
#include <string>
constexpr float PI=3.14159265358979f, TAU=6.28318530717959f;
struct V2{float x=0,y=0;};
inline V2 operator+(V2 a,V2 b){return{a.x+b.x,a.y+b.y};}
inline V2 operator-(V2 a,V2 b){return{a.x-b.x,a.y-b.y};}
inline V2 operator*(V2 a,float s){return{a.x*s,a.y*s};}
inline float dot(V2 a,V2 b){return a.x*b.x+a.y*b.y;}
inline float length(V2 a){return std::sqrt(dot(a,a));}
struct V3{float x=0,y=0,z=0; V3(){} constexpr V3(float a,float b,float c):x(a),y(b),z(c){} explicit constexpr V3(float a):x(a),y(a),z(a){}
 float&operator[](int i){return (&x)[i];} float operator[](int i)const{return (&x)[i];}};
inline V3 operator+(V3 a,V3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
inline V3 operator-(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
inline V3 operator-(V3 a){return{-a.x,-a.y,-a.z};}
inline V3 operator*(V3 a,V3 b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
inline V3 operator*(V3 a,float s){return{a.x*s,a.y*s,a.z*s};}
inline V3 operator*(float s,V3 a){return a*s;}
inline V3 operator/(V3 a,float s){return a*(1.f/s);}
inline V3 operator/(V3 a,V3 b){return{a.x/b.x,a.y/b.y,a.z/b.z};}
inline V3&operator+=(V3&a,V3 b){a=a+b;return a;}
inline V3&operator*=(V3&a,V3 b){a=a*b;return a;}
inline V3&operator*=(V3&a,float b){a=a*b;return a;}
inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float length(V3 a){return std::sqrt(dot(a,a));}
inline V3 norm(V3 a){float l=length(a);return l>1e-20f?a*(1.f/l):V3(0,1,0);}
inline float lum(V3 c){return .2126f*c.x+.7152f*c.y+.0722f*c.z;}
inline float clampf(float x,float a,float b){return x<a?a:(x>b?b:x);}
inline float sat(float x){return clampf(x,0,1);}
inline float mix(float a,float b,float t){return a+(b-a)*t;}
inline V3 mix(V3 a,V3 b,float t){return a+(b-a)*t;}
inline V3 vmin(V3 a,V3 b){return{std::min(a.x,b.x),std::min(a.y,b.y),std::min(a.z,b.z)};}
inline V3 vmax(V3 a,V3 b){return{std::max(a.x,b.x),std::max(a.y,b.y),std::max(a.z,b.z)};}
inline float maxc(V3 a){return std::max(a.x,std::max(a.y,a.z));}
inline V3 vexp(V3 a){return{std::exp(a.x),std::exp(a.y),std::exp(a.z)};}
inline float smooth(float a,float b,float x){float t=sat((x-a)/(b-a));return t*t*(3-2*t);}
inline float smoother(float a,float b,float x){float t=sat((x-a)/(b-a));return t*t*t*(t*(t*6-15)+10);}
inline float fract(float x){return x-std::floor(x);}
inline float sqr(float x){return x*x;}
inline V3 reflect(V3 d,V3 n){return d-n*(2*dot(d,n));}
inline void basis(V3 n,V3&t,V3&b){float s=n.z>=0?1.f:-1.f;float a=-1/(s+n.z),c=n.x*n.y*a;t=V3(1+s*n.x*n.x*a,s*c,-s*n.x);b=V3(c,s+n.y*n.y*a,-n.y);}
inline V3 rotY(V3 p,float a){float c=std::cos(a),s=std::sin(a);return{c*p.x+s*p.z,p.y,-s*p.x+c*p.z};}
// column-major affine
struct Xf{V3 x{1,0,0},y{0,1,0},z{0,0,1},p{0,0,0};
 V3 pt(V3 a)const{return x*a.x+y*a.y+z*a.z+p;} V3 dir(V3 a)const{return x*a.x+y*a.y+z*a.z;}
 V3 nrm(V3 n)const{V3 cx=cross(y,z),cy=cross(z,x),cz=cross(x,y);float d=dot(x,cx)<0?-1.f:1.f;return norm((cx*n.x+cy*n.y+cz*n.z)*d);}};
inline Xf mul(const Xf&a,const Xf&b){return{a.dir(b.x),a.dir(b.y),a.dir(b.z),a.pt(b.p)};}
inline Xf xfT(V3 p){Xf m;m.p=p;return m;}
inline Xf xfRY(float a,V3 p=V3(0)){Xf m;m.x=rotY({1,0,0},a);m.z=rotY({0,0,1},a);m.p=p;return m;}
inline Xf xfAxis(V3 k,float a,V3 p=V3(0)){k=norm(k);float c=std::cos(a),s=std::sin(a);auto R=[&](V3 v){return v*c+cross(k,v)*s+k*(dot(k,v)*(1-c));};return{R({1,0,0}),R({0,1,0}),R({0,0,1}),p};}
inline Xf xfS(V3 s,V3 p=V3(0)){return{{s.x,0,0},{0,s.y,0},{0,0,s.z},p};}
inline Xf xfFrame(V3 fwd,V3 up,V3 p){V3 z=norm(fwd),x=norm(cross(up,z)),y=cross(z,x);return{x,y,z,p};} // z=forward
// hashing
inline uint32_t hsh(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
inline uint32_t hsh(uint32_t a,uint32_t b){return hsh(a*0x9E3779B9u^hsh(b+0x632BE5ABu));}
inline uint32_t hsh(uint32_t a,uint32_t b,uint32_t c){return hsh(hsh(a,b),c);}
inline float u2f(uint32_t h){return (h>>8)*(1.f/16777216.f);}
inline float h1(int a,int b=0,int c=0){return u2f(hsh((uint32_t)a,(uint32_t)b,(uint32_t)c));}
struct Rng{uint32_t s; Rng(uint32_t x=1):s(hsh(x)|1){} uint32_t next(){s=s*747796405u+2891336453u;uint32_t w=((s>>((s>>28)+4))^s)*277803737u;return (w>>22)^w;}
 float f(){return u2f(next());} float r(float a,float b){return a+(b-a)*f();} int i(int n){return (int)(f()*n);} bool chance(float p){return f()<p;}
 float gauss(){float u=std::max(f(),1e-7f),v=f();return std::sqrt(-2*std::log(u))*std::cos(TAU*v);}};
// value / gradient noise
inline float vnoise(V2 p){int ix=(int)std::floor(p.x),iy=(int)std::floor(p.y);float fx=p.x-ix,fy=p.y-iy;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);
 return mix(mix(h1(ix,iy),h1(ix+1,iy),fx),mix(h1(ix,iy+1),h1(ix+1,iy+1),fx),fy);}
inline float fbm(V2 p,int o){float a=.5f,s=0;for(int i=0;i<o;i++){s+=a*vnoise(p);p={p.x*1.6f+p.y*1.2f+7.3f,-p.x*1.2f+p.y*1.6f+3.1f};a*=.5f;}return s;}
inline float vnoise3(V3 p){int ix=(int)std::floor(p.x),iy=(int)std::floor(p.y),iz=(int)std::floor(p.z);float fx=p.x-ix,fy=p.y-iy,fz=p.z-iz;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);fz=fz*fz*(3-2*fz);
 auto H=[&](int a,int b,int c){return u2f(hsh((uint32_t)(ix+a),(uint32_t)(iy+b),(uint32_t)(iz+c)));};
 return mix(mix(mix(H(0,0,0),H(1,0,0),fx),mix(H(0,1,0),H(1,1,0),fx),fy),mix(mix(H(0,0,1),H(1,0,1),fx),mix(H(0,1,1),H(1,1,1),fx),fy),fz);}
inline float fbm3(V3 p,int o){float a=.5f,s=0;for(int i=0;i<o;i++){s+=a*vnoise3(p);p=V3(p.y*1.7f+p.z*1.05f+1.7f,-p.x*1.7f+p.z*1.05f+9.2f,-p.x*.35f-p.y*.9f+p.z*1.75f+5.4f);a*=.5f;}return s;}
// blackbody-ish light tints (linear, normalised to luminance ~1)
inline V3 kelvin(float k){float t=k/100;float r,g,b;if(t<=66){r=255;g=99.47f*std::log(t)-161.12f;b=t<=19?0:138.52f*std::log(t-10)-305.04f;}else{r=329.7f*std::pow(t-60,-.1332f);g=288.12f*std::pow(t-60,-.0755f);b=255;}
 V3 c(sat(r/255),sat(g/255),sat(b/255));c=V3(std::pow(c.x,2.2f),std::pow(c.y,2.2f),std::pow(c.z,2.2f));return c/std::max(.05f,lum(c));}
inline V3 cosHemi(V3 n,float u,float v){float r=std::sqrt(u),p=TAU*v;V3 t,b;basis(n,t,b);return norm(t*(r*std::cos(p))+b*(r*std::sin(p))+n*std::sqrt(std::max(0.f,1-u)));}
