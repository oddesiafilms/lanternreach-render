// ZERO HOUR - frame buffers, sampling helpers, denoise, finishing
#pragma once
#include "../core/world.h"
#include "../core/materials.h"
#include <atomic>
#include <thread>
#include <functional>
struct Camera{V3 pos,fwd{0,0,1},up{0,1,0};float fov=40;float focus=1000,aperture=0;}; // vertical fov, aperture radius in metres
struct Grade{float exposure=1;V3 lift{0,0,0},gain{1,1,1};float sat=1.28f,contrast=1.45f;float bloom=.055f,streak=.012f;float vignette=.32f;float grain=.012f;float fade=1;float white=0;float rain=0;V3 rainVel{0,0,0};float ca=.0007f;V3 shadowTint{0,0,0};};
struct Px{V3 direct,noisy,alb,nrm;float depth=1e9f;};
struct Frame{int W,H;std::vector<V3> direct,noisy,alb,nrm,out;std::vector<float> depth;std::vector<unsigned char> rgb;Frame(int w,int h):W(w),H(h),direct(w*h),noisy(w*h),alb(w*h),nrm(w*h),out(w*h),depth(w*h),rgb(w*h*3){}};
struct Sampler{uint32_t px;int s,n,dim=0;float next(){uint32_t h=hsh(px,(uint32_t)dim);dim++;static const float A[8]={.61803399f,.75487767f,.56984029f,.81917251f,.67104360f,.54970048f,.43168260f,.35470150f};return fract(u2f(h)+s*A[(dim-1)&7]);}};
inline V3 schlick(V3 f0,float c){float k=std::pow(1-sat(c),5.f);return f0+(V3(1)-f0)*k;}
V3 ggxDir(V3 N,V3 wo,float rough,float u,float v,float&g); // sampled reflection direction, g = shadowing weight
float ggxEval(V3 N,V3 wo,V3 wi,float rough);               // D*G/(4 nl nv) * nl
using Radiance=std::function<void(V3 o,V3 d,float time,float cone,Sampler&S,Px&out)>;
void renderFrame(Frame&f,const Camera&a,const Camera&b,int spp,uint32_t seed,const Radiance&R,int threads);
void denoise(Frame&f);
void finish(Frame&f,const Grade&g,float t,int frame);
void drawTitle(Frame&f,float alpha,float track);
extern int gThreads;extern float gAA; // highlight-weighted antialiasing: exposure * 0.2
extern std::string gAssets;
void parallelRows(int H,const std::function<void(int)>&fn);
