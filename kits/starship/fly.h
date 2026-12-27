#pragma once
// ================= new flight model: ships have weight, the camera is its own craft =================
const float FA=26.0f,FB=41.0f,FT0=20,FHZ=60;const int FN=int((48-20)*60);
inline bool flyOn(float t){return t>=FA&&t<FB;}
inline float n1(float x,int s){int i=floorf(x);float f=x-i;f=f*f*(3-2*f);return mix(h01(i,s,71),h01(i+1,s,71),f)*2-1;}
inline V gau(const vector<V>&a,int n,float sg){int R=int(sg*FHZ*3);V s;float w=0;for(int k=-R;k<=R;k++){int m=min(max(n+k,0),(int)a.size()-1);float g=expf(-k*k/(2*sg*sg*FHZ*FHZ));s+=a[m]*g;w+=g;}return s/w;}
inline V smp(const vector<V>&a,float t){float f=clp((t-FT0)*FHZ,1,a.size()-3);int n=f;float u=f-n;V p=a[n-1],b=a[n],c=a[n+1],d=a[n+2];return b+(c-p)*(.5f*u)+(p*2-b*5+c*4-d)*(.5f*u*u)+(b*3-p-c*3+d)*(.5f*u*u*u);}
struct Trk{vector<V>C,W,F,U;};
// how far ahead (+) or behind (-) of the hero each ship flies, in seconds, and where beside him
inline V planC(int i,float t){
  auto off=[&](float tau,float ox,float oy,float ax,float ay,float s){float hi=22*(1-sst(28.6f,31.2f,t+tau));return rail(t+tau)+V(0,hi,0)+V(ox+ax*(.72f*sinf(.74f*t+s*2.1f)+.28f*sinf(1.31f*t+s*4.7f)),oy+ay*(.7f*sinf(.63f*t+s*3.3f)+.3f*sinf(1.17f*t+s*1.9f)),0);};
  switch(i){
   case HERO:return off(0,0,0,27,11,.35f);
   case G1:{V p=off(-.13f,-36,9,10,6,1.7f);float u=max(0.f,t-31.2f);return p+V(-46*u*u,52*u*u,0);}
   case G2:{V p=off(-.17f,34,4,9,6,2.9f);float u=max(0.f,t-28.3f);return p+V(40*u*u,34*u*u,10*u*u);}
   case E1:return off(mix(-.36f,-.24f,sst(33,37,t)),13,10,20,10,3.7f);
   case E2:return off(mix(-.48f,-.33f,sst(33,37,t)),-21,17,18,9,5.1f);
   case E3:return off(-.62f+.14f*sst(33,36,t)+.10f*sst(36,39,t),17,26,15,8,6.6f);
   case E4:{V p=off(-1.5f,-30,40,12,8,7.9f);float u=max(0.f,t-29.6f);return p+V(-30*u*u,18*u*u,0);}
   case E5:return off(-2.1f,20,44,12,8,8.8f);
   default:return off(-2.8f,0,60,10,8,9.9f);}}
inline const Trk&trk(int i){static Trk T[NS];static bool ok=false;if(!ok){
#pragma omp critical(flytable)
  if(!ok){for(int s=0;s<NS;s++){Trk&k=T[s];vector<V>raw(FN);for(int n=0;n<FN;n++){float t=FT0+n/FHZ;raw[n]=wallC(planC(s,t),t);}k.C.resize(FN);k.W.resize(FN);k.F.resize(FN);k.U.resize(FN);for(int n=0;n<FN;n++){k.C[n]=gau(raw,n,.30f);k.W[n]=chart(k.C[n]).o;}
    vector<V>f(FN),u(FN),ac(FN);const int H=6;for(int n=0;n<FN;n++){int a=max(n-H,0),b=min(n+H,FN-1),c=(a+b)/2;float h=(b-a)*.5f/FHZ;ac[n]=(k.W[b]-k.W[c]*2+k.W[a])/(h*h);}
    for(int n=0;n<FN;n++){int a=max(n-2,0),b=min(n+2,FN-1);V v=(k.W[b]-k.W[a])*(FHZ/(b-a)),up=nrm(k.W[n]-PC),d=nrm(v);auto pr=[&](int m){V q=ac[min(max(m,0),FN-1)];return q-d*dot(q,d);};V a1=pr(n+6),a2=pr(n+10);f[n]=nrm(v+a1*(s<=G2?.42f:.34f));{float ve=dot(a2,up);V la=a2-up*ve;u[n]=nrm(la+up*(26.f+clp(ve,-10,60)*.6f));}}
    for(int n=0;n<FN;n++){float t=n/FHZ;V F=nrm(gau(f,n,.10f)),U=nrm(gau(u,n,.15f));V r=nrm(cross(U,F));U=cross(F,r);
      float y=.0090f*n1(t*1.7f,s*7+1)+.0026f*n1(t*8.3f,s*7+2),p=.0090f*n1(t*1.5f,s*7+3)+.0026f*n1(t*9.1f,s*7+4),q=.050f*n1(t*1.25f,s*7+5)+.010f*n1(t*6.7f,s*7+6);
      V F2=nrm(F+r*y+U*p);V U2=nrm(U+r*q);k.F[n]=F2;k.U[n]=U2;}}ok=true;}}
  return T[i];}
inline void flyPose(int i,float t,V&p,M3&m,V&vel){const Trk&k=trk(i);p=smp(k.W,t);vel=(smp(k.W,t+.02f)-smp(k.W,t-.02f))/.04f;V f=nrm(smp(k.F,t)),u=smp(k.U,t);V r=nrm(cross(u,f));m={r,cross(f,r),f};}
struct CamT{vector<V>P,D,U;};
inline const CamT&camT(){static CamT T;static bool ok=false;if(!ok){
#pragma omp critical(flycam)
  if(!ok){static const Crv tau{{20,26,28.2,29.3,30.6,31.8,34,37,40,44},{.62f,.62f,.40f,.10f,-.36f,-.72f,-.68f,-.54f,-.42f,-.4f}},xo{{20,27,29.2,30.6,32,34,36.5,39,42},{40,42,46,38,16,-12,10,-10,0}},yo{{20,27,29.2,30.6,31.8,33.2,35.5,38,42},{8,8,12,22,36,44,24,14,14}};
    vector<V>raw(FN);for(int n=0;n<FN;n++){float t=FT0+n/FHZ;V c=rail(t+tau(t))+V(xo(t),yo(t),0);if(c.y<62&&c.z<ZA+20)c.y=62-(62-c.y)*.2f;raw[n]=wallC(c,t);}
    T.P.resize(FN);T.D.resize(FN);T.U.resize(FN);vector<V>pc(FN),want(FN),up(FN);for(int n=0;n<FN;n++)T.P[n]=chart(gau(raw,n,.36f)).o;
    for(int n=0;n<FN;n++){float t=FT0+n/FHZ;auto sh=[&](int s){return smp(trk(s).W,min(t+.17f,FT0+(FN-4)/FHZ));};float g=.30f*(1-sst(28,29.4f,t))+.34f*sst(30.6,32,t);V a=sh(HERO),b=(sh(E1)*.5f+sh(E2)*.5f);V q=mix(a,b,g);int m=min(n+10,FN-1);want[n]=nrm(q-T.P[m]);
      int A=max(n-9,0),B=min(n+9,FN-1),C=(A+B)/2;float h=(B-A)*.5f/FHZ;V ac=(T.P[B]-T.P[C]*2+T.P[A])/(h*h);V u=nrm(T.P[n]-PC);ac=ac-want[n]*dot(ac,want[n]);up[n]=nrm(u*60.f+ac*.55f);}
    // the operator follows with a little delay and overshoot
    V d=want[0],w;const float om=7.5f,ze=.82f;for(int n=0;n<FN;n++){float dt=1/FHZ;V a=(want[n]-d)*(om*om)-w*(2*ze*om);w+=a*dt;d=nrm(d+w*dt);T.D[n]=d;T.U[n]=up[n];}
    vector<V>u2(FN);for(int n=0;n<FN;n++)u2[n]=nrm(gau(T.U,n,.30f));T.U.swap(u2);ok=true;}}
  return T;}
inline Cam flyCam(float t){const CamT&T=camT();Cam c;c.p=smp(T.P,t);V d=nrm(smp(T.D,t)),u=smp(T.U,t);V r=nrm(cross(u,d)),q=cross(d,r);
  float k=1+.9f*sst(29.0f,29.7f,t)*(1-sst(30.2f,31.2f,t))+.5f*sst(32,33,t);float hx=(.0040f*n1(t*1.15f,1)+.0016f*n1(t*3.7f,2)+.0006f*n1(t*11.3f,3))*k,hy=(.0036f*n1(t*1.05f,4)+.0016f*n1(t*4.1f,5)+.0007f*n1(t*12.7f,6))*k,hr=(.010f*n1(t*.9f,7)+.003f*n1(t*3.3f,8))*k;
  d=nrm(d+r*hx+q*hy);c.look=c.p+d*100;c.up=nrm(q+r*hr);c.fov=mix(50,60,sst(30.5f,34.f,t));return c;}
