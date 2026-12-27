#pragma once
#include "world.h"
// ================= one single flight, 25 seconds, never interrupted. The cuts only change where the camera is. =================
const float FHZ=120,TA=-2.6f,TB=26.6f;const int FN=int((TB-TA)*120);
const float DURT=25.2f;
enum{HERO,E1,E2,E3,NS};
struct Shot{float a,b;};static const Shot SHT[4]={{0,7.6f},{7.6f,12.06f},{12.06f,15.4f},{15.4f,99}};
static int gShot=-1;inline int shotAt(float t){int k=0;for(int i=0;i<4;i++)if(t>=SHT[i].a-1e-4f)k=i;return k;}inline int curS(float t){return gShot>=0?gShot:shotAt(t);}
static const Crv OX{{-4.7f,0,1.0f,1.7f,2.4f,3.3f,4.4f,5.45f,6.6f,7.7f,8.7f,9.65f,10.7f,11.6f,12.6f,13.73f,14.9f,16,17.1f,18.2f,19.2f,20.2f,20.9f,22,23.4f,25.5f,28},
                    {780,300,205,140,45,-30,30,-34,6,-30,34,-4,-38,12,-22,58,-18,22,-20,22,-22,8,0,-14,14,0,0}};
static const Crv OY{{-4.7f,0,1.1f,1.75f,2.35f,3.1f,3.9f,4.9f,5.8f,6.6f,7.7f,8.7f,9.7f,10.7f,11.7f,12.7f,13.7f,14.7f,15.7f,16.7f,17.6f,18.6f,19.4f,19.92f,20.57f,21.3f,22.2f,23.1f,24,25.2f,28},
                    {64,60,57,50,2,-125,-215,-252,-214,-228,-252,-212,-236,-264,-224,-256,-232,-252,-262,-335,-374,-362,-376,-374,-329,-316,-262,-118,18,98,160}};
inline float OZ(float t){static vector<float>T;static bool ok=false;const float H=240;if(!ok){
#pragma omp critical(oz)
  if(!ok){vector<float>q(int(34*H));float z=-1330;static const Crv SV{{-4,2,3,12,16,20,28},{325,325,350,335,345,350,340}};for(size_t k=0;k<q.size();k++){q[k]=z;float t=-4.6f+k/H;float f1=(fx(z+3)-fx(z-3))/6,ox=(OX(t+.01f)-OX(t-.01f))/.02f,oy=(OY(t+.01f)-OY(t-.01f))/.02f,v=SV(t);float a=1+f1*f1,b=2*f1*ox,c=ox*ox+oy*oy-v*v;float D=max(b*b-4*a*c,100.f);z+=(-b+sqrtf(D))/(2*a)/H;}T=q;ok=true;}}
  float f=clp((t+4.6f)*H,0,T.size()-2);int n=f;return mix(T[n],T[n+1],f-n);}
inline V lane(float t,float ax,float dx,float dy){float z=OZ(t),s=(fx(z+6)-fx(z-6))/12,c=1/sqrtf(1+s*s),o=OX(t)*ax;return V(fx(z)+o+dx*c,OY(t)+dy,z-dx*s*c);}
inline float n1(float x,int s){int i=floorf(x);float f=x-i;f=f*f*(3-2*f);return mix(h01(i,s,71),h01(i+1,s,71),f)*2-1;}
const float KILL=20.77f,BLOW=.38f;
inline V keep(V p){float h=hwd(p.z)-46,x=p.x-fx(p.z);if(p.y<30&&fabsf(x)>h*.7f&&fabsf(x)<h+60){float k=(fabsf(x)-h*.7f)/(h*.3f);p.x=fx(p.z)+copysignf(h*(.7f+.3f*tanhf(k)),x);}return p;}
inline V route0(int i,float t);inline V route(int i,float t){V p=route0(i,t);return t>3.2f?keep(p):p;}
inline V route0(int i,float t){auto jk=[&](float f,float A,int s){return A*n1(t*f+s*13.7f,s);};float in=sst(2.6f,4.0f,t);
 static const Crv L1{{-3,1,2.2f,3.6f,4.6f,5.6f,7.6f,11.5f,13,15,17,20.5f,28},{.46f,.42f,.36f,.310f,.245f,.200f,.195f,.200f,.215f,.215f,.195f,.190f,.190f}},L2{{-3,2.2f,4,5.8f,7.6f,12,15,17,21,22.3f,23.3f,24.5f,28},{.70f,.62f,.55f,.46f,.32f,.32f,.40f,.46f,.70f,.58f,.330f,.215f,.205f}},L3{{-3,3,6,12,28},{.95f,.82f,.62f,.46f,.62f}};
 if(i==HERO)return lane(t,1,in*jk(1.1f,4,3),in*jk(1.0f,3,4));
 if(i==E1){float q=sst(20.0f,20.66f,t),v=sst(19.98f,20.32f,t);return lane(t-L1(t),1,5*v+in*(6+jk(.95f,13,41)*(1-q)+8*sst(5.0f,6.0f,t)*(1-sst(7.6f,8.6f,t))),in*(5+jk(.9f,9,42)*(1-q))-13*q+13*sst(2.8f,3.6f,t)*(1-sst(5.9f,7.0f,t)));}
 if(i==E2){float e=sst(21.8f,23.0f,t);return lane(t-L2(t),1-.4f*e,-17+30*e+in*jk(.8f,17,43)*(1-.7f*e),13+in*jk(.85f,11,44)*(1-.6f*e)+8*sst(18,20,t)-14*e);}
 return lane(t-L3(t),1,16+in*jk(.75f,15,45),19+in*jk(.8f,10,46));}
struct Sim{vector<V>W,F,U,A;vector<float>TH,G;};
inline V gau(const vector<V>&a,int n,float sg){int R=int(sg*FHZ*3);V s;float w=0;for(int k=-R;k<=R;k+=2){int m=min(max(n+k,0),(int)a.size()-1);float g=expf(-k*k/(2*sg*sg*FHZ*FHZ));s+=a[m]*g;w+=g;}return s/w;}
static Sim simulate(int id){Sim S;const float gmax=id==HERO?285:265,am=130;const int n0=FN;vector<V>raw(n0+90),c(n0+90);for(int n=0;n<n0+90;n++)raw[n]=route(id,TA+n/FHZ);for(int n=0;n<n0+90;n++)c[n]=gau(raw,n,.10f);
 S.W.resize(n0);S.F.resize(n0);S.U.resize(n0);S.A.resize(n0);S.TH.assign(n0,1);S.G.assign(n0,0);auto Gd=[&](float n){int q=min(max(int(n),0),n0+88);return mix(c[q],c[q+1],clp(n-q));};
 V p=c[0],v=(c[4]-c[0])*(FHZ/4),u(0,1,0);float w=0,ld=0,th=1;const float L=.32f;const int SUB=3;float dt=1/(FHZ*SUB);
 for(int n=0;n<n0;n++){for(int q=0;q<SUB;q++){float m=n+q/(float)SUB;V f=nrm(v);V tg=Gd(m+L*FHZ),t2=Gd(m+L*FHZ+4);V vt=(t2-tg)*(FHZ/4);V need=(tg-p-v*L)*(2/(L*L))*.85f+(vt-v)*(1/L)*.45f;V ap=need-f*dot(need,f);float al=len(ap);if(al>gmax)ap=ap*(gmax/al);
   float along=clp(dot(tg-p-v*L,f)*3.2f+dot(vt-v,f)*1.5f,-am,am);V LV=ap+V(0,14,0);V du=nrm(LV+V(0,26,0));du=nrm(du-f*dot(du,f));u=nrm(u-f*dot(u,f));float err=atan2f(dot(cross(u,du),f),dot(u,du));float wc=clp(err*10.5f,-6.4f,6.4f);w+=clp(wc-w,-50*dt,50*dt);u=rotAxis(f,w*dt)*u;V r=cross(u,f);
   float nc=clp(dot(LV,u),-60,gmax);ld+=(nc-ld)*min(1.f,dt/.05f);float sd=clp(dot(LV,r)*.32f,-50,50);v+=(u*ld+r*sd-V(0,14,0)+f*along)*dt;p+=v*dt;th+=(clp(1+along/70,.45f,1.9f)-th)*min(1.f,dt/.10f);}
  V f=nrm(v);V fn=nrm(f+u*(ld/270*.15f));V un=nrm(u-fn*dot(u,fn));Fr fr=chart(p);S.W[n]=fr.o;S.A[n]=p;S.G[n]=ld/9.8f;float t=n/FHZ,bf=sst(90,250,fabsf(ld));int s=id;V r=cross(un,fn);fn=nrm(fn+r*(.0035f*bf*n1(t*13,s*7+1)+.0025f*n1(t*2.1f,s*7+2))+un*(.0040f*bf*n1(t*15,s*7+3)+.0025f*n1(t*2.3f,s*7+4)));un=nrm(un+r*(.016f*bf*n1(t*11,s*7+5)+.010f*n1(t*2.7f,s*7+6)));S.F[n]=fr.m*fn;S.U[n]=fr.m*un;S.TH[n]=th;}
 return S;}
inline const Sim&sim(int i){static Sim T[NS];static bool ok=false;if(!ok){
#pragma omp critical(sims)
  if(!ok){for(int k=0;k<NS;k++)T[k]=simulate(k);ok=true;}}return T[i];}
inline V smp(const vector<V>&a,float t){float f=clp((t-TA)*FHZ,1,a.size()-3);int n=f;float u=f-n;V p=a[n-1],b=a[n],c=a[n+1],d=a[n+2];return b+(c-p)*(.5f*u)+(p*2-b*5+c*4-d)*(.5f*u*u)+(b*3-p-c*3+d)*(.5f*u*u*u);}
inline float smf(const vector<float>&a,float t){float f=clp((t-TA)*FHZ,0,a.size()-2);int n=f;return mix(a[n],a[n+1],f-n);}
struct Pose{V p;M3 m;V vel;};
inline Pose pose(int i,float t){const Sim&S=sim(i);Pose o;o.p=smp(S.W,t);o.vel=(smp(S.W,t+.012f)-smp(S.W,t-.012f))/.024f;V f=nrm(smp(S.F,t)),u=smp(S.U,t);V r=nrm(cross(u,f));o.m={r,cross(f,r),f};
 if(i==E1&&t>19.9f){ // he sees the beam: banks away, stands the jet on its tail, almost makes it
  // first he banks hard to the side, then he levels out and stands the jet on its tail
  V up=nrm(o.p-PC),fw=nrm(o.vel-up*dot(o.vel,up)),rt=cross(up,fw);float bk=-.95f*sst(19.98f,20.16f,t)*(1-sst(20.24f,20.46f,t))+.16f*sinf((t-20.4f)*21)*sst(20.42f,20.5f,t),pi=.10f*sst(20.0f,20.2f,t)+.62f*sst(20.20f,20.56f,t)+.035f*sinf(t*44)*sst(20.4f,20.5f,t);
  V F=nrm(fw*cosf(pi)+up*sinf(pi)),U=nrm(cross(F,rt));V U2=U*cosf(bk)-rt*sinf(bk);float w=sst(19.94f,20.10f,t);F=nrm(mix(o.m.z,F,w));U2=mix(o.m.y,U2,w);V R=nrm(cross(U2,F));o.m={R,cross(F,R),F};}
 return o;}
inline float thr(int i,float t){return smf(sim(i).TH,t);}inline bool gone(int i,float t){return i==E1&&t>=KILL;}
inline bool hid(int i,float t){return gone(i,t)||(i==E3&&t>19.7f);} // he has fallen back by then
// ================= cameras =================
struct Cam{V p,look,up;float fov;};
static V wreck(float q){static Pose p=pose(E1,KILL-.01f);Fr f=chart(sim(E1).A[int((KILL-TA)*FHZ)]);V v=p.vel*.84f+f.m.y*34.f+f.m.x*5.f;float s=(1-expf(-q*.42f))/.42f;return p.p+v*s-f.m.y*(30.f*q*q);}
static M3 wreckM(float q){static Pose p=pose(E1,KILL-.01f);float a=1-expf(-q*9.f);M3 R=mul(rotAxis(p.m.x,(-2.0f*a-7.5f)*q),rotAxis(p.m.z,(9.0f*a+4.f)*q));return mul(R,p.m);}
struct CamT{vector<V>P,D,U;vector<float>S;};
inline V stay(V c){float x=c.x-fx(c.z),h=hwd(c.z);if(c.y<14&&fabsf(x)<h+10){float k=h-33;if(fabsf(x)>k)c.x=fx(c.z)+copysignf(k,x);if(c.y<-DEP+16)c.y=-DEP+16;}else if(fabsf(x)>h-10&&c.y<30)c.y=30;return c;}
const float TC=13.73f;inline V perch(){float z=sim(HERO).A[int((TC-TA)*FHZ)].z+4;return V(fx(z)+hwd(z)-31,-224,z);}
static CamT mkCam(int s){CamT T;T.P.resize(FN);T.D.resize(FN);T.U.resize(FN);T.S.assign(FN,0);vector<V>raw(FN),want(FN),up(FN);
 static const Crv la{{-2.6f,0,1.45f,2.3f,3.3f,4.3f,5.4f,6.5f,7.8f},{-1.9f,-.88f,0,.105f,.130f,.190f,.300f,.325f,.325f}},ax{{-3,0,2,3.2f,8},{1,1,1,.45f,.12f}},xa{{-3,0,1.5f,2.5f,4,6,8},{10,10,9,8,-8,9,-4}},ya{{-3,0,1.5f,2.6f,3.6f,5,8},{-7,-7,-8,12,7,5,6}};
 static const Crv lb{{6,7.6f,9.2f,10.6f,11.4f,12.1f,13},{-.170f,-.165f,-.150f,-.130f,-.080f,.012f,.15f}},xb{{6,8,9.6f,11,12.2f},{-14,-12,10,-13,-9}},yb{{6,8,10,12.2f},{9,6,10,6.5f}};
 static const Crv ld{{14,15.4f,17.2f,18.3f,19.2f,20.0f,20.8f,21.5f,22.1f,23.2f,24.3f,25.3f,27},{-.085f,-.090f,-.078f,-.045f,.130f,.340f,.420f,.620f,.640f,.400f,.320f,.315f,.315f}},xd{{14,17,18.3f,19.3f,20.1f,21.2f,22.6f,24,26},{25,25,27,24,8,5,-8,9,10}},yd{{14,16,17.4f,18.3f,19.6f,20.5f,21.2f,22.0f,23.4f,24.4f,25.3f,27},{6,4,3,7,11,15,22,20,9,5,0,-2}};
 auto cn=[&](float t){if(s==0){V c=lane(t-la(t),ax(t),xa(t),ya(t));float w=1-sst(.7f,2.1f,t);if(w>0){V r=lane(t-la(t),0,132,0);c=mix(c,V(r.x,66-9*sst(0,1.7f,t),r.z),w);}return c;}if(s==1)return lane(t-lb(t),mix(.5f,1.f,sst(10.6f,11.8f,t)),xb(t),yb(t));if(s==3)return lane(t-ld(t),mix(.6f,.5f,sst(19,20,t)),xd(t),yd(t));return perch();};
 for(int n=0;n<FN;n++)raw[n]=stay(cn(TA+n/FHZ));for(int n=0;n<FN;n++)T.P[n]=W(s==2?raw[n]:gau(raw,n,.17f));
 if(s!=2)for(int it=0;it<3;it++){vector<V>pu(FN);for(int n=0;n<FN;n++)for(int k=0;k<NS;k++){if(gone(k,TA+n/FHZ))continue;V d=T.P[n]-sim(k).W[n];float l=len(d),D=k==HERO?(s==1?10.f:20.f):27.f;if(l<D)pu[n]+=d*((D-l)/max(l,.5f));}for(int n=0;n<FN;n++)T.P[n]+=gau(pu,n,.14f)*1.25f;}
 for(int n=0;n<FN;n++){float t=TA+n/FHZ;auto sh=[&](int k,float a){return smp(sim(k).W,min(t+a,TB-.05f));};int m=min(n+int(.09f*FHZ),FN-1);V cp=T.P[m];V a=sh(HERO,.09f),dir;
  if(s==0){V dn=nrm(a-cp);V far=W(V(fx(OZ(t)+900)-25,-30,OZ(t)+900));float w=sst(1.25f,1.95f,t);dir=nrm(mix(nrm(far-cp),dn,w));if(t>2){V road=W(lane(t+.55f,.3f,0,0));dir=nrm(mix(dir,nrm(road-cp),.34f*sst(2.0f,3.2f,t)));}}
  else if(s==1){V b=sh(E1,.09f);dir=nrm(mix(nrm(a-cp),nrm(b-cp),.22f*(1-sst(10.8f,11.5f,t))));}
  else if(s==2){float w=sst(TC+.02f,TC+.35f,t);(void)w;V b=sh(E1,.09f);dir=nrm(mix(nrm(a-cp),nrm(b-cp),.25f*(1-sst(TC-.5f,TC-.2f,t))+.12f*sst(TC+.6f,TC+1.1f,t)));}
  else{V b=sh(E1,.09f);float w=.40f*(1-sst(17.9f,18.5f,t))+(.30f*sst(19.4f,20,t)+.34f*sst(20.0f,20.3f,t))*(1-sst(20.7f,21,t));dir=nrm(mix(nrm(a-cp),nrm(b-cp),w));V road=W(lane(t+.5f,.3f,0,0));dir=nrm(mix(dir,nrm(road-cp),.24f*sst(19.4f,20.2f,t)*(1-sst(22,23,t))));if(t>KILL-.1f&&t<22.2f){V wk=wreck(t-KILL+.06f);float ww=(.58f-.16f*sst(21.15f,21.4f,t))*sst(KILL-.1f,KILL+.12f,t)*(1-sst(21.55f,22.0f,t));if(dot(wk-cp,dir)>12)dir=nrm(mix(dir,nrm(wk-cp),ww));}float el=sst(23.2f,24.6f,t);if(el>0){V hz=W(V(fx(OZ(t)+2500)+90,350,OZ(t)+2500));dir=nrm(mix(dir,nrm(hz-cp),.46f*el));}}
  want[n]=dir;int A=max(n-20,0),B=min(n+20,FN-1),C=(A+B)/2;float h=(B-A)*.5f/FHZ;V ac=(T.P[B]-T.P[C]*2+T.P[A])/(h*h);V u=nrm(T.P[n]-PC);ac=ac-want[n]*dot(ac,want[n]);ac=ac-u*dot(ac,u);float l=len(ac);if(l>95)ac=ac*(95/l);up[n]=nrm(u*62.f+ac*(s==2?0.f:s==1?.16f:.28f));
  float b0=0;for(int k=0;k<NS;k++){float d=len(smp(sim(k).W,t)-T.P[n]);b0+=1/(1+powf(d/26,2.f));}T.S[n]=min(b0,1.5f);}
 // the operator swings to follow the ship: he has mass, so he is late and then catches up
 const float om=s==0?5.6f:s==1?8.5f:s==2?11.f:9.2f,ze=.82f,mxw=s==2?4.4f:s==3?4.6f:3.4f;int n0=max(0,int((SHT[s].a-.5f-TA)*FHZ));V d=want[n0],w;for(int n=0;n<n0;n++)T.D[n]=want[n];for(int n=n0;n<FN;n++){float dt=1/FHZ;V a=(want[n]-d)*(om*om)-w*(2*ze*om);w+=a*dt;float l=len(w);if(l>mxw)w=w*(mxw/l);d=nrm(d+w*dt);T.D[n]=d;}
 for(int n=0;n<FN;n++)T.U[n]=nrm(gau(up,n,.20f));vector<float>s2(FN);float e=0;for(int n=0;n<FN;n++){e=max(T.S[n],e*expf(-1/(FHZ*.38f)));s2[n]=e;}T.S.swap(s2);return T;}
inline const CamT&camT(int s){static CamT T[4];static bool ok=false;if(!ok){
#pragma omp critical(cams)
  if(!ok){for(int k=0;k<4;k++)T[k]=mkCam(k);ok=true;}}return T[s];}
struct Boom{float t0,size;V at,vel;uint32_t seed;float str;};static vector<Boom>BM;
inline Cam camera(float t){int s=curS(t);const CamT&T=camT(s);Cam c;c.p=smp(T.P,t);V d=nrm(smp(T.D,t)),u=smp(T.U,t);V r=nrm(cross(u,d)),q=cross(d,r);float k=s==2?.55f:1.15f,b=clp(smf(T.S,t)-.16f,0,1.3f);
 float hx=(.0042f*n1(t*1.3f,1+s)+.0020f*n1(t*4.3f,2)+.0009f*n1(t*12.3f,3))*k+b*(.0045f*n1(t*17,11)+.0030f*n1(t*27,12)),hy=(.0040f*n1(t*1.2f,4+s)+.0020f*n1(t*4.7f,5)+.0010f*n1(t*13.7f,6))*k+b*(.0050f*n1(t*18.5f,13)+.0030f*n1(t*29,14)),hr=(.012f*n1(t*1.0f,7)+.004f*n1(t*3.9f,8))*k+b*.007f*n1(t*15,15);
 for(auto&m:BM)if(t>m.t0&&t<m.t0+1.8f){float D=len(m.at-c.p),a=clp(m.size*3.4f/D)*expf(-(t-m.t0)*3.2f)*.0048f;hx+=a*n1(t*11.f,m.seed+3);hy+=a*n1(t*13.f,m.seed+7);}
 d=nrm(d+r*hx+q*hy);c.look=c.p+d*100;c.up=nrm(q+r*hr);static const Crv fa{{0,1.5f,3.2f,4.2f,5.6f,8},{54,58,65,60,46,45}},fc{{12,13.0f,13.45f,13.72f,14.3f,15.5f},{15,24,42,56,46,15}},fd{{15,18.5f,19.5f,20.2f,21.0f,22,23.2f,24.2f,26},{55,56,58,49,51,45,46,45,45}};c.fov=s==0?fa(t):s==1?52:s==2?fc(t):fd(t);return c;}
