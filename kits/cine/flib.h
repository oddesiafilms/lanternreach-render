#pragma once
#include "world.h"
// ================= flight: every ship is a small simulation that has to roll, then pull, to turn. The scene file says where it wants to go. =================
static bool FLAT=false; // inside the gun there is no curved ground
inline Fr fmap(V p){if(FLAT)return{p,{V(1,0,0),V(0,1,0),V(0,0,1)}};return chart(p);}inline V ufmap(V p){return FLAT?p:unchart(p);}
const float FHZ=120;static float TA=0,TEND=1;static int FN=1;static void span(float a,float b){TA=a;TEND=b;FN=int((b-a)*FHZ);}
static int gShot=-1;
inline float n1(float x,int s){int i=floorf(x);float f=x-i;f=f*f*(3-2*f);return mix(h01(i,s,71),h01(i+1,s,71),f)*2-1;}
struct Sim{vector<V>W,F,U,A;vector<float>TH,G;};
inline V gau(const vector<V>&a,int n,float sg){int R=int(sg*FHZ*3);V s;float w=0;for(int k=-R;k<=R;k+=2){int m=min(max(n+k,0),(int)a.size()-1);float g=expf(-k*k/(2*sg*sg*FHZ*FHZ));s+=a[m]*g;w+=g;}return s/w;}
static float(*BIAS)(float)=nullptr; // how strongly a ship wants to keep its top up
static bool SIMV0=false; // start at full speed
static Sim simulate(int id,const function<V(float)>&route,float gmax,float am=130){Sim S;const int n0=FN;vector<V>raw(n0+90),c(n0+90);for(int n=0;n<n0+90;n++)raw[n]=route(TA+n/FHZ);for(int n=0;n<n0+90;n++)c[n]=gau(raw,n,.10f);
 S.W.resize(n0);S.F.resize(n0);S.U.resize(n0);S.A.resize(n0);S.TH.assign(n0,1);S.G.assign(n0,0);auto Gd=[&](float n){int q=min(max(int(n),0),n0+88);return mix(c[q],c[q+1],clp(n-q));};
 V p=SIMV0?raw[0]:c[0],v=SIMV0?(raw[4]-raw[0])*(FHZ/4):(c[4]-c[0])*(FHZ/4),u(0,1,0);float w=0,ld=0,th=1;const float L=.32f;const int SUB=3;float dt=1/(FHZ*SUB);
 for(int n=0;n<n0;n++){for(int q=0;q<SUB;q++){float m=n+q/(float)SUB;V f=nrm(v);V tg=Gd(m+L*FHZ),t2=Gd(m+L*FHZ+4);V vt=(t2-tg)*(FHZ/4);V need=(tg-p-v*L)*(2/(L*L))*.85f+(vt-v)*(1/L)*.45f;V ap=need-f*dot(need,f);float al=len(ap);if(al>gmax)ap=ap*(gmax/al);
   float along=clp(dot(tg-p-v*L,f)*3.2f+dot(vt-v,f)*1.5f,-am,am);V LV=ap+V(0,14,0);V du=nrm(LV+V(0,BIAS?BIAS(TA+m/FHZ):26.f,0));du=nrm(du-f*dot(du,f));u=nrm(u-f*dot(u,f));float err=atan2f(dot(cross(u,du),f),dot(u,du));float wc=clp(err*10.5f,-6.4f,6.4f);w+=clp(wc-w,-50*dt,50*dt);u=rotAxis(f,w*dt)*u;V r=cross(u,f);
   float nc=clp(dot(LV,u),-60,gmax);ld+=(nc-ld)*min(1.f,dt/.05f);float sd=clp(dot(LV,r)*.32f,-50,50);v+=(u*ld+r*sd-V(0,14,0)+f*along)*dt;p+=v*dt;th+=(clp(1+along/70,.45f,1.9f)-th)*min(1.f,dt/.10f);}
  V f=nrm(v);V fn=nrm(f+u*(ld/270*.15f));V un=nrm(u-fn*dot(u,fn));Fr fr=fmap(p);S.W[n]=fr.o;S.A[n]=p;S.G[n]=ld/9.8f;float t=n/FHZ,bf=sst(90,250,fabsf(ld));int s=id;V r=cross(un,fn);fn=nrm(fn+r*(.0035f*bf*n1(t*13,s*7+1)+.0025f*n1(t*2.1f,s*7+2))+un*(.0040f*bf*n1(t*15,s*7+3)+.0025f*n1(t*2.3f,s*7+4)));un=nrm(un+r*(.016f*bf*n1(t*11,s*7+5)+.010f*n1(t*2.7f,s*7+6)));S.F[n]=fr.m*fn;S.U[n]=fr.m*un;S.TH[n]=th;}
 return S;}
inline V smp(const vector<V>&a,float t){float f=clp((t-TA)*FHZ,1,a.size()-3);int n=f;float u=f-n;V p=a[n-1],b=a[n],c=a[n+1],d=a[n+2];return b+(c-p)*(.5f*u)+(p*2-b*5+c*4-d)*(.5f*u*u)+(b*3-p-c*3+d)*(.5f*u*u*u);}
inline float smf(const vector<float>&a,float t){float f=clp((t-TA)*FHZ,0,a.size()-2);int n=f;return mix(a[n],a[n+1],f-n);}
struct Pose{V p;M3 m;V vel;};
inline Pose poseOf(const Sim&S,float t){Pose o;o.p=smp(S.W,t);o.vel=(smp(S.W,t+.012f)-smp(S.W,t-.012f))/.024f;V f=nrm(smp(S.F,t)),u=smp(S.U,t);V r=nrm(cross(u,f));o.m={r,cross(f,r),f};return o;}
struct Cam{V p,look,up;float fov;};struct CamT{vector<V>P,D,U;vector<float>S;};
struct Boom{float t0,size;V at,vel;uint32_t seed;float str;};static vector<Boom>BM;
struct Near{const Sim*s;float d;function<bool(float)>gone;};
static V CUPV;static bool CUP=false; // which way is up for the camera, when it is not the ground's way
struct Oper{float om,ze,mx,roll;}; // the operator: how fast he follows, how much he overshoots, his top turning speed, how much the camera banks
// a camera that is itself a craft: it has a path, keeps clear of the ships, and an operator who is always a little late
static CamT craft(const function<V(float)>&path,const function<V(float,V)>&aim,const vector<Near>&nr,Oper O,float tStart,float sg=.17f,const function<V(V)>&stay=nullptr){CamT T;T.P.resize(FN);T.D.resize(FN);T.U.resize(FN);T.S.assign(FN,0);vector<V>raw(FN),want(FN),up(FN);
 for(int n=0;n<FN;n++){V c=path(TA+n/FHZ);raw[n]=stay?stay(c):c;}for(int n=0;n<FN;n++)T.P[n]=fmap(sg>0?gau(raw,n,sg):raw[n]).o;
 if(sg>0)for(int it=0;it<3;it++){vector<V>pu(FN);for(int n=0;n<FN;n++)for(auto&k:nr){if(k.gone&&k.gone(TA+n/FHZ))continue;V d=T.P[n]-k.s->W[n];float l=len(d);if(l<k.d)pu[n]+=d*((k.d-l)/max(l,.5f));}for(int n=0;n<FN;n++)T.P[n]+=gau(pu,n,.14f)*1.25f;}
 for(int n=0;n<FN;n++){float t=TA+n/FHZ;int m=min(n+int(.09f*FHZ),FN-1);want[n]=nrm(aim(t,T.P[m]));int A=max(n-20,0),B=min(n+20,FN-1),C=(A+B)/2;float h=(B-A)*.5f/FHZ;V ac=(T.P[B]-T.P[C]*2+T.P[A])/(h*h);V u=CUP?CUPV:FLAT?V(0,1,0):nrm(T.P[n]-PC);ac=ac-want[n]*dot(ac,want[n]);ac=ac-u*dot(ac,u);float l=len(ac);if(l>95)ac=ac*(95/l);up[n]=nrm(u*62.f+ac*O.roll);float b0=0;for(auto&k:nr){float d=len(smp(k.s->W,t)-T.P[n]);b0+=1/(1+powf(d/26,2.f));}T.S[n]=min(b0,1.5f);}
 int n0=min(FN-1,max(0,int((tStart-.5f-TA)*FHZ)));V d=want[n0],w;for(int n=0;n<n0;n++)T.D[n]=want[n];for(int n=n0;n<FN;n++){float dt=1/FHZ;V a=(want[n]-d)*(O.om*O.om)-w*(2*O.ze*O.om);w+=a*dt;float l=len(w);if(l>O.mx)w=w*(O.mx/l);d=nrm(d+w*dt);T.D[n]=d;}
 for(int n=0;n<FN;n++)T.U[n]=nrm(gau(up,n,.20f));vector<float>s2(FN);float e=0;for(int n=0;n<FN;n++){e=max(T.S[n],e*expf(-1/(FHZ*.38f)));s2[n]=e;}T.S.swap(s2);return T;}
inline Cam camOf(const CamT&T,float t,float fov,float hand,int s){Cam c;c.p=smp(T.P,t);V d=nrm(smp(T.D,t)),u=smp(T.U,t);V r=nrm(cross(u,d)),q=cross(d,r);float k=hand,b=clp(smf(T.S,t)-.16f,0,1.3f);
 float hx=(.0042f*n1(t*1.3f,1+s)+.0020f*n1(t*4.3f,2)+.0009f*n1(t*12.3f,3))*k+b*(.0045f*n1(t*17,11)+.0030f*n1(t*27,12)),hy=(.0040f*n1(t*1.2f,4+s)+.0020f*n1(t*4.7f,5)+.0010f*n1(t*13.7f,6))*k+b*(.0050f*n1(t*18.5f,13)+.0030f*n1(t*29,14)),hr=(.012f*n1(t*1.0f,7)+.004f*n1(t*3.9f,8))*k+b*.007f*n1(t*15,15);
 for(auto&m:BM)if(t>m.t0&&t<m.t0+1.8f){float D=len(m.at-c.p),a=clp(m.size*3.4f/D)*expf(-(t-m.t0)*3.2f)*.0055f;hx+=a*n1(t*11.f,m.seed+3);hy+=a*n1(t*13.f,m.seed+7);}
 d=nrm(d+r*hx+q*hy);c.look=c.p+d*100;c.up=nrm(q+r*hr);c.fov=fov;return c;}
// ---- switches every scene can set
static bool skyOn=true;static float hazeSky=1,airFar=30000,airSun=1,dustOn=1,vapOn=1;static const int airN=10;
// ---- a smooth line through points, measured in metres
struct Rail{vector<V>Q;float S=0;static constexpr float DS=2;
 void make(const vector<V>&c){vector<V>f;int n=c.size();auto g=[&](int i){return i<0?c[0]*2.f-c[1]:i>=n?c[n-1]*2.f-c[n-2]:c[i];};for(int i=0;i+1<n;i++){V p0=g(i-1),p1=g(i),p2=g(i+1),p3=g(i+2);auto kn=[](V a,V b){return sqrtf(max(len(b-a),1e-3f));};float t0=0,t1=t0+kn(p0,p1),t2=t1+kn(p1,p2),t3=t2+kn(p2,p3);int M=max(4,int(len(p2-p1)/4));for(int k=0;k<M;k++){float t=mix(t1,t2,k/(float)M);V A1=p0*((t1-t)/(t1-t0))+p1*((t-t0)/(t1-t0)),A2=p1*((t2-t)/(t2-t1))+p2*((t-t1)/(t2-t1)),A3=p2*((t3-t)/(t3-t2))+p3*((t-t2)/(t3-t2));V B1=A1*((t2-t)/(t2-t0))+A2*((t-t0)/(t2-t0)),B2=A2*((t3-t)/(t3-t1))+A3*((t-t1)/(t3-t1));f.push_back(B1*((t2-t)/(t2-t1))+B2*((t-t1)/(t2-t1)));}}f.push_back(c[n-1]);
  Q.clear();Q.push_back(f[0]);float need=DS;for(size_t i=1;i<f.size();i++){V a=f[i-1],b=f[i];float l=len(b-a),x=0;while(x+need<=l){x+=need;Q.push_back(mix(a,b,x/l));need=DS;}need-=l-x;}
  for(int it=0;it<30;it++){vector<V>r=Q;for(size_t i=10;i+10<Q.size();i++)r[i]=(Q[i-10]+Q[i-5]+Q[i]*2.f+Q[i+5]+Q[i+10])/6.f;Q=r;}S=(Q.size()-1)*DS;}
 V at(float s)const{float f=s/DS;int n=clp(floorf(f),0,Q.size()-2);return Q[n]+(Q[n+1]-Q[n])*(f-n);}
 V tan(float s)const{return nrm(at(s+8)-at(s-8));}
 // a place beside the line: r to the right, u up, both square to it
 V off(float s,float r,float u)const{V T=tan(s),R=nrm(cross(V(0,1,0),T)),U=cross(T,R);return at(s)+R*r+U*u;}};
// distance flown at time t for a speed that changes over time
struct Odo{float a=0;vector<float>D;void make(float t0,float t1,const Crv&v,float s0,float tz){a=t0;D.clear();double x=0;for(float t=t0;t<t1;t+=.01f){D.push_back(x);x+=v(t)*.01;}float z=(*this)(tz);for(auto&d:D)d+=s0-z;}float operator()(float t)const{float f=(t-a)/.01f;int n=clp(floorf(f),0,D.size()-2);return D[n]+(D[n+1]-D[n])*(f-n);}};
inline float jk(float t,float f,float A,int s){return A*n1(t*f+s*13.7f,s+40);}
struct Shot{float a,b;};

// turn the look direction a toward something else, but never so far that the hero h slides out of the picture
inline V lim(V h,V a,float deg){float c=dot(h,a),m=deg*PI/180;if(c>cosf(m))return a;V p=nrm(a-h*c);return nrm(h*cosf(m)+p*sinf(m));}
