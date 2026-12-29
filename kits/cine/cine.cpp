#include "flib.h"
#include <array>
#ifdef OIDN
#include <OpenImageDenoise/oidn.hpp>
#endif
// ================= the shared renderer; the scene header says what is there, who flies where, and where the camera is =================
struct Inst{int m;M3 r;V o;uint32_t seed;float tone;};
struct Light{V p,c;float r;int own=-1;};
struct ShipDef{int mesh;bool good;float sc;};
static vector<Inst>IS,ID;static RTCDevice dev;static RTCScene SS=nullptr,SD=nullptr;
static V SUN=nrm(V(-.60f,.56f,.30f)),SUN0=SUN,SUNC(2.75f,2.35f,1.90f),BPd=nrm(V(.105f,.180f,1));static float BPr=.150f;
static vector<Light>LT,SL;static vector<Strip>WS;static float gT=0;static V gCam;static float SHUT=1/96.f;static Cam gK;
static float GLR=1;static bool(*BOOMOK)(float size,float t)=nullptr;static float LSC=.66f,LMAX=170,LCUT=.010f,WSF=1500; // lamp strength, longest reach of a small lamp, cut level, how far lamp glows are drawn
static void addInst(RTCScene sc,vector<Inst>&L,Inst I,float sz=1){RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_INSTANCE);rtcSetGeometryInstancedScene(g,ME[I.m].sc);float x[12]={I.r.x.x,I.r.x.y,I.r.x.z,I.r.y.x,I.r.y.y,I.r.y.z,I.r.z.x,I.r.z.y,I.r.z.z,I.o.x,I.o.y,I.o.z};rtcSetGeometryTransform(g,0,RTC_FORMAT_FLOAT3X4_COLUMN_MAJOR,x);rtcCommitGeometry(g);rtcAttachGeometryByID(sc,g,L.size());rtcReleaseGeometry(g);L.push_back(I);
 for(auto&l:LP[I.m])SL.push_back({I.o+I.r*l.p,l.c*(LSC*sz*sz),l.r*sz,-1});for(auto&s:SP[I.m])WS.push_back({I.o+I.r*s.a,I.o+I.r*s.b,s.c});}
static Inst place(int m,V c,float yaw,uint32_t seed,float tone,float sz=1){Fr f=fmap(c);V z=f.m.z*cosf(yaw)+f.m.x*sinf(yaw),x=f.m.x*cosf(yaw)-f.m.z*sinf(yaw);return{m,{x,f.m.y,z*sz},f.o,seed,tone};}
// all small lamps in a grid of cells, so that a point only asks the lamps that can reach it
const float LG=72;static vector<uint32_t>LH0;static vector<uint32_t>LHI;const uint32_t LHN=1<<20;
inline uint32_t cellH(int x,int y,int z){return hsh(x,y,z)&(LHN-1);}
static void gridLights(){vector<pair<uint32_t,uint32_t>>e;for(size_t i=0;i<SL.size();i++){auto&l=SL[i];float R=min(sqrtf(max(l.c.x,max(l.c.y,l.c.z))/LCUT),LMAX);int a[3],b[3];float q[3]={l.p.x,l.p.y,l.p.z};for(int k=0;k<3;k++){a[k]=floorf((q[k]-R)/LG);b[k]=floorf((q[k]+R)/LG);}vector<uint32_t>hs;for(int x=a[0];x<=b[0];x++)for(int y=a[1];y<=b[1];y++)for(int z=a[2];z<=b[2];z++){V n(clp(q[0],x*LG,(x+1)*LG)-q[0],clp(q[1],y*LG,(y+1)*LG)-q[1],clp(q[2],z*LG,(z+1)*LG)-q[2]);if(dot(n,n)<R*R)hs.push_back(cellH(x,y,z));}sort(hs.begin(),hs.end());hs.erase(unique(hs.begin(),hs.end()),hs.end());for(auto h:hs)e.push_back({h,(uint32_t)i});}
 sort(e.begin(),e.end());LH0.assign(LHN+1,0);for(auto&p:e)LH0[p.first+1]++;for(uint32_t i=0;i<LHN;i++)LH0[i+1]+=LH0[i];LHI.resize(e.size());for(size_t i=0;i<e.size();i++)LHI[i]=e[i].second;fprintf(stderr,"lamps %zu, grid entries %zu\n",SL.size(),e.size());}

static void addDyn(int m,V c0[4],V c1[4],Inst I){RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_INSTANCE);rtcSetGeometryInstancedScene(g,ME[m].sc);rtcSetGeometryTimeStepCount(g,2);for(int k=0;k<2;k++){V*c=k?c1:c0;float x[12]={c[0].x,c[0].y,c[0].z,c[1].x,c[1].y,c[1].z,c[2].x,c[2].y,c[2].z,c[3].x,c[3].y,c[3].z};rtcSetGeometryTransform(g,k,RTC_FORMAT_FLOAT3X4_COLUMN_MAJOR,x);}rtcCommitGeometry(g);rtcAttachGeometryByID(SD,g,ID.size());rtcReleaseGeometry(g);ID.push_back(I);}
template<class F>static void dyn(float t,F f){Inst A=f(t-SHUT),B=f(t+SHUT),C=f(t);V a[4]={A.r.x,A.r.y,A.r.z,A.o},b[4]={B.r.x,B.r.y,B.r.z,B.o};addDyn(C.m,a,b,C);}
static M3 scl(const M3&m,float s){return{m.x*s,m.y*s,m.z*s};}

// ---- lasers
struct Shot2{int from;float t0;V dir,org;bool good;float life;float big=1;V off;};static vector<Shot2>SH;struct Hitp{float t;V p,n;bool good;uint32_t sd;float big=1;};static vector<Hitp>HP;
struct Hit{float t;V p,n,g,op,on,os,col;int k;const Inst*I;};struct Surf{V a,e,tn;float sp,ro;};
// a jet that has been hit: it burns, tumbles on along its path, then blows up
struct Death{int i;float t,blow;V kick;float sz;bool scrape;V p,v;M3 m;float spin;};static vector<Death>DT;
inline V upAt(V p);
inline V wreckP(const Death&D,float q){float s=(1-expf(-q*.42f))/.42f;return D.p+(D.v*.84f+D.kick)*s-upAt(D.p)*(30.f*q*q);}
inline M3 wreckR(const Death&D,float q){float a=1-expf(-q*9.f);M3 R=mul(rotAxis(D.m.x,(-2.0f*a-7.5f*D.spin)*q),rotAxis(D.m.z,(9.0f*a+4.f)*q*(D.spin<.9f?-1:1)));return mul(R,D.m);}
static void boom(float t,float sz,V at,V v,float st){BM.push_back({t,sz,at,v,(uint32_t)BM.size()*31+7,st});}
typedef function<void(V,V,float,float,V,V)> Spl;
// where the barrels end, in the ship's own frame
inline V muzzle(int mesh,float sc,int q){float s=q?1.f:-1.f;return (mesh==M_HERO?V(s*1.0f,-.14f,6.15f):mesh==M_WING?V(s*2.5f,-.1f,6.05f):mesh==M_LEAD?V(s*1.5f,-.1f,3.45f):V(s*.38f,-.52f,3.65f))*sc;}
static void burst(int,int,float,float,float,float);
#include SCENE
static void wall(Shot2&s){float sp=len(s.dir);V d=s.dir/sp;RTCRayHit q;q.ray.org_x=s.org.x;q.ray.org_y=s.org.y;q.ray.org_z=s.org.z;q.ray.dir_x=d.x;q.ray.dir_y=d.y;q.ray.dir_z=d.z;q.ray.tnear=1;q.ray.tfar=sp*s.life;q.ray.time=0;q.ray.mask=-1;q.ray.flags=0;q.hit.geomID=q.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;rtcIntersect1(SS,&q);if(q.hit.geomID==RTC_INVALID_GEOMETRY_ID)return;float T=q.ray.tfar/sp;s.life=T;const Inst&I=IS[q.hit.instID[0]];V n=nrm(I.r*V(q.hit.Ng_x,q.hit.Ng_y,q.hit.Ng_z));if(dot(n,d)>0)n=-n;HP.push_back({s.t0+T,s.org+d*(q.ray.tfar-.3f),n,s.good,(uint32_t)HP.size(),s.big});}
static Rng gLR(77);
// pairs of bolts from one ship at another, never perfect
static void burst(int from,int to,float a,float b,float rate,float err){Rng&g=gLR;for(float t=a;t<b;t+=rate*g.r(.8,1.25))for(int q=0;q<2;q++){float tq=t+q*.055f;if(gone(from,tq))continue;Pose p=pose(from,tq);bool good=SDEF[from].good;float d=len(pose(to,t).p-p.p),sp=1050;V tg=pose(to,tq+d/sp).p;V m=nrm(tg-p.p);V e=nrm(V(g.r(-1,1),g.r(-1,1),g.r(-1,1)))*err*g.r(.55,1);V dir=nrm(m*d+e);if(dot(dir,p.m.z)<.93f)dir=nrm(p.m.z*1.4f+dir);V of=muzzle(SDEF[from].mesh,SDEF[from].sc,q),o=p.p+p.m*of;SH.push_back({from,tq,dir*(sp+len(p.vel)*.6f),o,good,1.6f,1.f,of});}}
static void makeShots(){sceneShots();for(auto&s:SH)wall(s);}
static void makeDeaths(){for(auto&D:DT){Pose p=pose(D.i,D.t-.01f);D.p=p.p;D.v=p.vel;D.m=p.m;float z=D.sz;if(D.scrape)boom(D.t,8.5f*z,p.p-p.m.z*4.5f-p.m.y*1.5f,D.v*.12f,1.1f);else boom(D.t,6.f*z,p.p-p.m.z*2.f,D.v*.80f,1.2f);float B=D.blow;boom(D.t+B,18*z,wreckP(D,B),D.v*.60f,1.45f);boom(D.t+B+.07f,13*z,wreckP(D,B+.03f)+p.m.x*7.f,D.v*.72f,1.7f);boom(D.t+B+.24f,15*z,wreckP(D,B+.22f),D.v*.55f,1.4f);boom(D.t+B+.46f,17*z,wreckP(D,B+.40f),D.v*.45f,1.35f);}}
static void buildDyn(float t){if(SD)rtcReleaseScene(SD);SD=rtcNewScene(dev);rtcSetSceneBuildQuality(SD,RTC_BUILD_QUALITY_LOW);ID.clear();LT.clear();gK=camera(t);gCam=gK.p;
 for(int i=0;i<NS;i++){if(hid(i,t))continue;float sc=SDEF[i].sc;dyn(t,[&](float s){Pose p=pose(i,s);return Inst{SDEF[i].mesh,scl(p.m,sc),p.p,(uint32_t)i,1};});Pose p=pose(i,t);LT.push_back({p.p-p.m.z*(10.f*sc),(SDEF[i].good?V(.36,.62,1)*130.f:V(1,.20,.08)*40.f)*(sc*sc),3,i});}
 for(size_t k=0;k<DT.size();k++){auto&D=DT[k];if(t<=D.t||t>D.t+5)continue;float z=SDEF[D.i].sc;if(t<D.t+D.blow+.05f){dyn(t,[&](float s){float q=max(0.f,s-D.t);return Inst{SDEF[D.i].mesh,scl(wreckR(D,q),z),wreckP(D,q),(uint32_t)D.i,1};});LT.push_back({wreckP(D,t-D.t)-upAt(D.p)*2.f,V(1,.42,.12)*(420.f+200.f*n1(t*31,5)),4,-1});}
  for(int i=0;i<34;i++){bool late=i%3!=0;float T0=late?D.t+D.blow:D.t;if(t<T0)continue;Rng g(i*77+5+k*991);V d=nrm(V(g.r(-1,1),g.r(-.2f,1.2f),g.r(-1,1)));float sp=g.r(14,75),sz=(i<3?1.15f:g.r(.25,.95))*z*.85f;float w=g.r(3,14);V ax=nrm(V(g.r(-1,1),g.r(-1,1),g.r(-1,1)));if(t-D.t<4.5f)dyn(t,[&](float s){float q=max(0.f,s-T0);V o=wreckP(D,late?D.blow+q*.85f:q)+d*((late?1.f:.7f)*(sp*(1-expf(-q*1.2f))/1.2f))-upAt(D.p)*(10.f*q*q);return Inst{M_DEB+(i<3?4+i%2:i%4),scl(rotAxis(ax,w*q+i),sz),o,(uint32_t)i,1};});}}
 for(auto&b:BM){float q=t-b.t0;if(q<0||q>9||(BOOMOK&&!BOOMOK(b.size,t)))continue;float qr=q*(b.size<34?1.f:max(.46f,powf(34/b.size,.45f)));float e=(q<.03f?q/.03f:1)*(expf(-qr*4.2f)*1.6f+expf(-qr*1.2f)*.25f);V c=b.at+b.vel*((1-expf(-q*1.1f))/1.1f);LT.push_back({c+upAt(c)*(b.size*.2f),V(1,.52,.20)*(b.size*b.size*15.f*e),b.size*.6f});}
 for(auto&h:HP){float q=t-h.t;if(q>0&&q<.5f)LT.push_back({h.p+h.n*2.5f,V(1.25,.50,.20)*(1300.f*h.big*h.big*expf(-q*11)),2.5f*h.big});}
 for(auto&s:SH)if(t>s.t0&&t<s.t0+s.life){V p=s.org+s.dir*(t-s.t0);if(len(p-gCam)<700)LT.push_back({p,(s.good?V(.12f,.45f,1.f):V(1,.12,.05))*(s.big>3?9000.f:13.f*s.big*s.big),s.big>3?6.f:3.f,s.from});}
 sceneDyn(t);rtcCommitScene(SD);if(getenv("NOLT"))LT.clear();}

static bool trace(V o,V d,float tn,float tf,float tm,Hit&h){RTCRayHit r;auto go=[&](RTCScene s,vector<Inst>&L){r.ray.org_x=o.x;r.ray.org_y=o.y;r.ray.org_z=o.z;r.ray.dir_x=d.x;r.ray.dir_y=d.y;r.ray.dir_z=d.z;r.ray.tnear=tn;r.ray.tfar=tf;r.ray.time=tm;r.ray.mask=-1;r.ray.flags=0;r.hit.geomID=r.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;rtcIntersect1(s,&r);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;tf=r.ray.tfar;h.t=tf;h.I=&L[r.hit.instID[0]];const Mesh&m=ME[h.I->m];const uint32_t*q=&m.Q[r.hit.primID*4];float u=r.hit.u,v=r.hit.v;h.op=m.P[q[0]]*((1-u)*(1-v))+m.P[q[1]]*(u*(1-v))+m.P[q[2]]*(u*v)+m.P[q[3]]*((1-u)*v);h.on=nrm(V(r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z));h.os=nrm(m.N[q[0]]*((1-u)*(1-v))+m.N[q[1]]*(u*(1-v))+m.N[q[2]]*(u*v)+m.N[q[3]]*((1-u)*v));if(dot(h.os,h.on)<0)h.os=-h.os;h.col=m.C[r.hit.primID];h.k=m.K[r.hit.primID];return true;};
 bool a=go(SS,IS),b=go(SD,ID);if(!a&&!b)return false;h.p=o+d*h.t;const M3&R=h.I->r;auto xf=[&](V q){return nrm(R.x*(q.x/dot(R.x,R.x))+R.y*(q.y/dot(R.y,R.y))+R.z*(q.z/dot(R.z,R.z)));};h.n=xf(h.os);h.g=xf(h.on);if(dot(h.g,d)>0){h.g=-h.g;h.n=-h.n;}float nd=dot(h.n,d);if(nd>-.02f)h.n=nrm(h.n-d*(nd+.02f));return true;}
static bool occ(V o,V d,float tn,float tf,float tm){RTCRay r;auto go=[&](RTCScene s){r.org_x=o.x;r.org_y=o.y;r.org_z=o.z;r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;r.tnear=tn;r.tfar=tf;r.time=tm;r.mask=-1;r.flags=0;rtcOccluded1(s,&r);return r.tfar<0;};return go(SD)||go(SS);}
static bool isShipM(int m){return m==M_HERO||m==M_EN||m==M_WING||m==M_LEAD;}
static V sectorC(V p){float s=vn(p*.0052f+V(3,9,2))*.7f+vn(p*.017f+V(5,1,8))*.3f;V c=mix(AM_,CW_,sst(.40f,.47f,s));return mix(c,TE_,sst(.63f,.68f,s));}

static Surf surf(const Hit&h,float fp){Surf s;s.e=V(0);s.sp=.03;s.ro=.6;V p=h.op,n=h.on;uint32_t sd=h.I->seed;V a=h.col*h.I->tone;int M=h.I->m;if(sceneSurf(h,s,fp))return s;const float EK=emK(h.p);
 if(h.k==3){V c=h.col;if(M>=M_CITY&&M<M_HERO)c=c*.9f;if(isShipM(M))c=c*2.4f;else c=c*EK;s.a=V(.02);s.e=c;return s;}
 V an(fabsf(n.x),fabsf(n.y),fabsf(n.z));float u,v;int ax;if(an.y>an.x&&an.y>an.z){u=p.x;v=p.z;ax=1;}else if(an.x>an.z){u=p.z;v=p.y;ax=0;}else{u=p.x;v=p.y;ax=2;}
 // clean plates with crisp seams: sizes chosen so that they fade out before they turn into noise
 auto panel=[&](float cw,float ch,float k,float seam,float dk){float f=1-sst(min(cw,ch)*.16f,min(cw,ch)*.6f,fp);if(f<=0)return;int c=floorf(u/cw),r=floorf(v/ch);float x0=0,x1=1,y0=0,y1=1,X=u/cw-c,Y=v/ch-r;uint32_t id=hsh(c+int(sd%911),r,ax+7);for(int L=0;L<3;L++){float q=.25f+.5f*((id>>8&255)/255.f);if((id&255)>214)break;if((id>>16&1)^(L&1)){float s=mix(x0,x1,q);if(X<s){x1=s;id=hsh(id*2+1);}else{x0=s;id=hsh(id*2+2);}}else{float s=mix(y0,y1,q);if(Y<s){y1=s;id=hsh(id*2+1);}else{y0=s;id=hsh(id*2+2);}}}
  float e=min(min(X-x0,x1-X)*cw,min(Y-y0,y1-Y)*ch),t=(id>>4&255)/255.f;a=a*(1+f*k*(t-.5f)*2);float t2=(id>>12&255)/255.f-.5f,t3=(id>>16&255)/255.f-.5f;s.tn+=(ax==1?V(t2,0,t3):ax==0?V(0,t3,t2):V(t2,t3,0))*(f*.045f);float w=max(seam,fp*.7f);a=a*(1-dk*f*min(1.f,seam/w)*(1-sst(w*.5f,w*1.3f,e)));};
 if(h.k==10){float zz=p.z/3.2f;int b=floorf(zz);float hb=h01(b+int(sd%733),2);float f=1-sst(1.f,5.f,fp);float mu=1-.8f*(1-sst(.03f,.07f,.5f-fabsf(zz-b-.5f)));float y=vn(V(p.z*.22f,p.y*.5f,sd%61));float room=(.35f+1.1f*y)*mix(1.f,.55f+.75f*hb,.8f);s.a=V(.03);s.e=h.col*(mix(1.f,mu,f)*room*2.1f*EK);s.sp=.08f;s.ro=.2f;return s;}
 if(h.k==12){float x=fabsf(p.x);panel(12,10,.20f,.16f,.7f);float g=vn(h.p*.035f)*.6f+vn(h.p*.13f)*.4f;a=a*(.5f+.9f*g);s.sp=.07f;s.ro=.24f;(void)x;}
 else if(h.k==1){bool city=M>=M_CITY&&M<M_HERO;panel(15,21,.13f,.10f,.5f);
  if(ax!=1){float fh=city?3.2f:4.1f,fw=city?1.9f:2.5f;int r=floorf(v/fh);float uu=u;int c=floorf(uu/fw);V w=h.p;float S=vn(w*.011f+V(1,7,3))*.55f+vn(w*.034f+V(4,2,8))*.45f;float fr=h01(r+int(sd%401),ax,17);float pr=mix(.05f,.74f,sst(.44f,.74f,S))*(city?.55f:1.f);if(fr<.10f)pr=max(pr,.82f);else if(fr>.80f)pr*=.12f;
   V C=sectorC(w);if(city)C=mix(C,AM_,.55f);if(M==M_GUN||M==M_PIT)C=AM_;float f=1-sst(fw*.40f,fw*1.5f,fp);float cov=.60f*.46f;V av=C*(pr*cov*1.35f);V E(0);
   float du=uu/fw-c,dv=v/fh-r;bool in=du>.20f&&du<.80f&&dv>.30f&&dv<.76f;float hh=h01(c+int(sd%733),r,ax+31);if(f>0){if(in){if(hh<pr){float b=h01(c,r,int(sd&511));V Q=h01(c/3,r,int(sd&255))<.12f?mix(C,b<.5f?AM_:CW_,.8f):C;E=Q*(.45f+3.4f*b*b*b)*(.6f+.7f*vn(V(du*4+c*7,dv*3,r*3.f)));a=V(.03);}else{a=mix(a,V(.012,.016,.022),.85f*f);s.sp=mix(s.sp,.10f,f);s.ro=mix(s.ro,.15f,f);}}
    if(fr<.10f&&dv>.80f&&dv<.88f)E=E+C*1.2f;}
   s.e=mix(av,E,f)*(winK(h)*EK);}
  float g1=fbm(V(u*.05f,v*.02f,sd%97),3);a=a*(.70f+.6f*g1);}
 else if(h.k==2&&(M==M_GUN||M==M_PIT||M==M_FOC||M==M_CB||M==M_CB+1||M>=M_P0)){ // the great gun: cast steel in big plates, no grain
  panel(71,53,.16f,.42f,.65f);panel(23,17,.13f,.16f,.55f);panel(6.4f,8.2f,.08f,.06f,.40f);float g1=fbm(p*.021f+V(sd%97,1,2),4),g2=vn(p*.31f);a=a*(.72f+.45f*g1)*(.92f+.16f*g2);float st=vn(V(u*.11f,v*.012f,sd%31));a=a*(1-.16f*sst(.62f,.85f,st));s.sp=.075f;s.ro=.30f+.16f*g2;}
 else if(h.k==2){float q=M>=M_CITY&&M<M_HERO?.35f:1;panel(17.f*q,26.f*q,.20f,.12f*q,.55f);panel(5.6f*q,7.4f*q,.09f,.05f*q,.40f);float g1=fbm(V(u*.045f,v*(ax==1?.045f:.010f),sd%97),4),g2=vn(V(u*.35f,v*.05f,sd%31));a=a*(.58f+.75f*g1)*(.84f+.32f*g2);s.sp=.055f;s.ro=.34f+.2f*g2;}
 else if(h.k==8){if(isShipM(M)||(M>=M_DEB&&M<M_DEB+6)){a=a*(.65f+.7f*vn(p*3.f));s.sp=.06;s.ro=.38;}else{float g=fbm(V(p.x*.2f,p.y*.2f,p.z*.04f)+V(sd%61,0,0),4);a=a*(.6f+.8f*g);s.sp=.07f;s.ro=.34f;}}
 else if(h.k>=5&&h.k<=7){bool foe=h.k==6;if(!foe){float l=(a.x+a.y+a.z)/3;a=mix(V(l),a,.8f)*.66f;}V O(.62,.17,.028);float x=fabsf(p.x);bool st=false;float ef=max(.010f,fp*.6f);
  if(h.k==5){float r1=mix(1.62f,1.06f,clp((p.z+1.7f)/6.0f));st=(x>.9f&&x<1.9f&&p.z>-1.0f&&p.z<4.25f&&p.y>-.02f&&n.y>.25f&&fabsf(x-r1)<.085f)||(x>1.0f&&x<3.3f&&p.y>-.02f&&p.z<-2.55f&&p.z>-4.9f&&fabsf((p.z+3.6f)+(p.y-.4f)*1.05f)<.17f)||(x>1.75f&&p.y<.16f&&p.z<.9f&&fabsf(n.y)>.3f&&fabsf((p.z-.12f)+(x-1.9f)*1.24f)<.17f)||(x<.9f&&p.y>.55f&&p.z<-3.9f&&p.z>-4.12f);}
  if(st)a=O*(.80f+.35f*vn(p*5.f));
  auto plates=[&](float cu,float cv,float wd,float dk,float tone,int salt){int c=floorf(u/cu);float vv=v/cv+h01(c,ax,salt);int r=floorf(vv);float x0=0,x1=1,y0=0,y1=1,fx=u/cu-c,fy=vv-r;uint32_t id=hsh(c,r,salt*7+ax);for(int L=0;L<3;L++){float k=.28f+.44f*((id>>8&255)/255.f);if((id&255)>200)break;if((id>>16&1)^(L&1)){float s=mix(x0,x1,k);if(fx<s){x1=s;id=hsh(id*2+1);}else{x0=s;id=hsh(id*2+2);}}else{float s=mix(y0,y1,k);if(fy<s){y1=s;id=hsh(id*2+1);}else{y0=s;id=hsh(id*2+2);}}}
   float e=min(min(fx-x0,x1-fx)*cu,min(fy-y0,y1-fy)*cv);float vis=1-sst(cu*.10f,cu*.45f,fp);float t=(id>>4&255)/255.f;a=a*(1+vis*tone*(t-.5f)*2);uint32_t kd=id>>20&255;if(kd<18&&!st&&!foe)a=mix(a,V(.30,.295,.28),.75f*vis);float ln=dk*min(1.f,2.f*wd/(wd+ef))*vis*(1-sst(wd*.5f,wd+ef,e));a=a*(1-ln);
   float tx=((id>>12&255)/255.f-.5f)*.05f*vis,ty=((id>>16&255)/255.f-.5f)*.05f*vis;s.tn+=ax==1?V(tx,0,ty):ax==0?V(0,ty,tx):V(tx,ty,0);};
  plates(1.45f,1.15f,.011f,.72f,foe?.18f:.07f,1);float g1=fbm(V(p.x*3.4f,p.y*3.4f,p.z*.42f)+V(3,1,7),5),g2=fbm(p*1.7f+V(9,2,4),4);
  if(!foe){a=a*mix(V(1),V(.62,.54,.46),clp(g1*2.6f-1.0f)*.65f);a=a*(.86f+.28f*g2);float back=clp((-p.z-4.0f)/1.5f);a=a*mix(V(1),V(.42,.37,.33),back*(.35f+.6f*g1));s.sp=.05f;s.ro=.40f;}else{a=a*(.75f+.8f*g1)*1.25f;s.sp=.07f;s.ro=.26f+.16f*g2;}}
 else if(h.k==4){s.sp=.09;s.ro=.08;}
 s.a=a;return s;}

#include "planet.h"
static V sky(V o,V d,float px){if(!skyOn)return V(.004f,.007f,.014f);V c(.0016,.0024,.0052);float n=fbm(d*2.3f+V(5,2,1),5);c+=V(.0040,.0060,.0125)*sst(.42f,.75f,n);for(int L=0;L<2;L++){float S=L?430:210;V q=d*S;int x=floorf(q.x),y=floorf(q.y),z=floorf(q.z);float h=h01(x*131+y*7,z*17+y,L+5);if(h<.0042f){V p(x+.2f+.6f*h01(x,y,z),y+.2f+.6f*h01(y,z,x),z+.2f+.6f*h01(z,x,y));V e=nrm(p);float a=len(cross(d,e)),r=max(px*.8f,.00042f);float b=.12f+2.2f*powf(h01(x,z,y),9.f);c+=mix(V(.75,.86,1),V(1,.86,.7),h01(z,y,3))*(b*expf(-a*a/(r*r))*min(1.f,.00042f*.00042f/(r*r)*3.f));}}
 planetCol(d,px,c);float su=dot(d,SUN);c+=V(1,.92,.78)*(su>.99975f?60.f:0)+V(1,.8,.55)*(powf(max(su,0.f),900)*.9f+powf(max(su,0.f),60)*.05f);float el=dot(d,upAt(o));c+=V(.018,.034,.066)*(expf(-max(el+.02f,0.f)*11.f)*hazeSky);return c;}
inline float fireRate(float s){return s>9000?.27f:s<34?1.f:max(.46f,powf(34/s,.45f));} // big fires move slowly
static vector<Vol>VO;struct Fire{V c;M3 m;float L;int n,g;vector<float>D,T,sh,gl;float fade,st;};static vector<Fire>FI;
static void loadVols(){VO.resize(3);int sd[3]={11,23,37};for(int k=0;k<3;k++){char n[64];snprintf(n,64,"vol%d.bin",k);FILE*f=fopen(n,"rb");Vol&v=VO[k];v.n=112;v.frames=84;size_t S=size_t(v.n)*v.n*v.n*v.frames;v.d.resize(S);v.t.resize(S);if(f){bool ok=fread(v.d.data(),1,S,f)==S&&fread(v.t.data(),1,S,f)==S;fclose(f);if(ok)continue;}Gas g;v=g.run(112,sd[k],84,1.0f);f=fopen(n,"wb");if(f){fwrite(v.d.data(),1,S,f);fwrite(v.t.data(),1,S,f);fclose(f);}}}
static V bbody(float T){T=clp(T,0,1.35f);float T2=T*T;return V(1,.70f*powf(T,1.6f),.40f*T2*T2)*(T2*T*powf(T,.3f));}
static void buildFire(float t){FI.clear();if(VO.empty()||getenv("NOFIRE"))return;for(auto&b:BM){float q=t-b.t0;if(q<=0||q>12||(BOOMOK&&!BOOMOK(b.size,t)))continue;FI.emplace_back();Fire&F=FI.back();F.st=b.str;float ff=q*24*fireRate(b.size);const Vol&v=VO[(b.seed/7)%3];int n=F.n=v.n;float fl=min(ff,v.frames-1.001f);int f0=fl;float w=fl-f0;F.fade=expf(-max(0.f,ff-56)/34.f);if(F.fade<.03f){FI.pop_back();continue;}F.L=b.size*(4.5f+.012f*ff);F.c=b.at+b.vel*((1-expf(-q*1.3f))/1.3f)+upAt(b.at)*(b.size*.03f*q);V z=nrm(b.vel);float an=h01(b.seed,3)*6.28f;V x=nrm(cross(fabsf(z.y)<.95f?V(0,1,0):V(1,0,0),z));x=rotAxis(z,an)*x;F.m={x,cross(z,x),z};
   size_t S=size_t(n)*n*n;F.D.resize(S);F.T.resize(S);const uint8_t*d0=&v.d[S*f0],*d1=d0+S,*t0=&v.t[S*f0],*t1=t0+S;
#pragma omp parallel for
   for(size_t e=0;e<S;e++){F.D[e]=mix(d0[e],d1[e],w)/200.f;F.T[e]=mix(t0[e],t1[e],w)/190.f;}
   int g=F.g=n/2;size_t G=size_t(g)*g*g;F.sh.assign(G,1);F.gl.assign(G,0);vector<float>dd(G);
#pragma omp parallel for
   for(int k=0;k<g;k++)for(int j=0;j<g;j++)for(int i=0;i<g;i++){size_t e=2*i+n*(2*j+size_t(n)*2*k);float d=0,tt=0;for(int q=0;q<8;q++){size_t r=e+(q&1)+((q>>1)&1)*n+size_t(q>>2)*n*n;d+=F.D[r];tt+=powf(F.T[r],3.2f)*min(1.f,F.D[r]*3);}size_t h=i+g*(j+size_t(g)*k);dd[h]=d/8;F.gl[h]=tt/8;}
   V sl(dot(SUN,F.m.x),dot(SUN,F.m.y),dot(SUN,F.m.z));
#pragma omp parallel for
   for(int k=0;k<g;k++)for(int j=0;j<g;j++)for(int i=0;i<g;i++){float o=0;V p(i+.5f,j+.5f,k+.5f);for(int s=1;s<16;s++){V q=p+sl*(s*1.6f);int x=q.x,y=q.y,z=q.z;if(x<0||y<0||z<0||x>=g||y>=g||z>=g)break;o+=dd[x+g*(y+size_t(g)*z)];}F.sh[i+g*(j+size_t(g)*k)]=expf(-o*.62f);}
   vector<float>tm(G);for(int it=0;it<3;it++){int r=it==0?1:it==1?3:5;for(int ax=0;ax<3;ax++){size_t st=ax==0?1:ax==1?g:size_t(g)*g;
#pragma omp parallel for
     for(int k=0;k<g;k++)for(int j=0;j<g;j++)for(int i=0;i<g;i++){size_t e=i+g*(j+size_t(g)*k);int c=ax==0?i:ax==1?j:k;float s=0;for(int q=-r;q<=r;q++){int z=c+q;if(z>=0&&z<g)s+=F.gl[e+(ptrdiff_t)st*q];}tm[e]=s/(2*r+1);}F.gl.swap(tm);}}}}
static void fireball(const Fire&F,V o,V d,float T,V&c,Rng&g){V r=o-F.c;float h=F.L*.5f;V lo(dot(r,F.m.x),dot(r,F.m.y),dot(r,F.m.z)/F.st),ld(dot(d,F.m.x),dot(d,F.m.y),dot(d,F.m.z)/F.st);float t0=0,t1=T;for(int k=0;k<3;k++){float O=k==0?lo.x:k==1?lo.y:lo.z,D=k==0?ld.x:k==1?ld.y:ld.z;if(fabsf(D)<1e-7f){if(fabsf(O)>h)return;continue;}float a=(-h-O)/D,b=(h-O)/D;if(a>b)swap(a,b);t0=max(t0,a);t1=min(t1,b);}if(t1<=t0)return;
 const int N=F.n;float st=F.L/58;float t=t0+st*g.u();float tr=1;V ac;float vox=N/F.L;while(t<t1&&tr>.015f){V p=(lo+ld*t)*vox+V(N*.5f);float D=Gas::sam(F.D,N,p.x,p.y,p.z);if(D<.004f){t+=st;continue;}V w=p*.40f;float n1=vn(w),n2=vn(w*2.1f+V(7,3,1)),n3=vn(w*4.3f+V(1,9,4)),n4=vn(w*8.7f+V(5,5,2));V q=p+V(n1-.5f,n2-.5f,vn(w+V(31,5,9))-.5f)*2.8f;D=Gas::sam(F.D,N,q.x,q.y,q.z);float Tm=Gas::sam(F.T,N,q.x,q.y,q.z);float er=n1*.38f+n2*.30f+n3*.20f+n4*.12f;D=clp(D*1.3f-(1-er)*.46f*(1-clp(D*.95f)))*F.fade;if(D>.03f){D=(D-.03f)*1.03f;Tm*=.48f+1.0f*er;float a=1-expf(-D*st*vox*.42f);int G=F.g;float gl=Gas::sam(F.gl,G,q.x*.5f-.25f,q.y*.5f-.25f,q.z*.5f-.25f),sh=Gas::sam(F.sh,G,q.x*.5f-.25f,q.y*.5f-.25f,q.z*.5f-.25f);V e=bbody(Tm*.95f)*4.2f;V s=V(.13f,.122f,.12f)*(SUNC*(sh*.10f)+V(.03,.045,.08)*.9f)+V(1,.32f,.07f)*(gl*1.35f);ac+=(e+s)*(tr*a);tr*=1-a;}t+=st;}c=c*tr+ac;}

struct Frag{V c;float z;V al,no;};
static bool isShip(const Inst*I){return isShipM(I->m);}
static V lights(const Hit&h,V P,V n,V R,float ro,float sp,V&spe){V dif;auto spec=[&](V l){float x=clp(dot(R,l));float e=min(2/(ro*ro*ro*ro+1e-3f),500.f);return powf(x,e)*(e+2)*.14f*sp;};auto one=[&](const Light&l){if(l.own>=0&&isShip(h.I)&&(int)h.I->seed==l.own)return;if(l.r>12000&&h.k!=20&&h.k!=21&&!isShip(h.I))return; // a light inside the planet only reaches the torn sides
 V q=l.p-P;float d2=dot(q,q);float I=max(l.c.x,max(l.c.y,l.c.z))/(d2+l.r*l.r);if(I<LCUT)return;V ld=q/sqrtf(d2);float nn=l.r>1000?clp(dot(n,ld)):clp(dot(n,ld)*.90f+.10f);if(nn<=0)return;V e=l.c*((1-LCUT/I)/(d2+l.r*l.r));dif+=e*nn;if(sp>0)spe+=e*(spec(ld)*nn);};
 for(auto&l:LT)one(l);uint32_t H=cellH(floorf(P.x/LG),floorf(P.y/LG),floorf(P.z/LG));for(uint32_t k=LH0[H];k<LH0[H+1];k++)one(SL[LHI[k]]);return dif;}
static V lite(V P,V d,float eps,float tm,Rng&g){Hit h;V up=upAt(P);if(!trace(P,d,eps,3e4,tm,h)){return ambAt(d,up,P,true)*1.2f+(skyOn?V(.05,.04,.03)*powf(clp(dot(d,SUN)),6):V());}Surf s=surf(h,3.2f);V n=h.n;V Q=h.p+h.g*max(.03f,h.t*3e-5f);V df=ambAt(n,up,h.p,false)*.65f;float nl=dot(n,SUN);if(nl>0&&!occ(Q,SUN,.03f,3e4,tm))df+=SUNC*nl;V z;df+=lights(h,h.p,n,d,1,0,z);V r=s.a*df+s.e*(h.k==3?.45f:1.f);float m=max(r.x,max(r.y,r.z));return m>3?r*(3/m):r;}
static Frag shade(V o,V d,float px,float tm,Rng&g){Hit h;Frag F;V c;float T=1e9;bool ok=trace(o,d,.4f,9e5,tm,h);
 if(ok){T=h.t;float cs=max(.10f,fabsf(dot(h.n,d)));float fp=h.t*px/sqrtf(cs);Surf s=surf(h,fp);h.n=nrm(h.n+h.I->r*s.tn);if(dot(h.n,d)>-.02f)h.n=nrm(h.n-d*(dot(h.n,d)+.02f));V up=upAt(h.p);float eps=max(.02f,h.t*2e-5f);V P=h.p+h.g*eps;float nl=dot(h.n,SUN);V dif,spe;V R=d-h.n*(2*dot(d,h.n));bool sh=isShip(h.I);
  if(nl>0){V j=nrm(SUN+V(g.r(-1,1),g.r(-1,1),g.r(-1,1))*.006f);if(!occ(P,j,eps,3e4,tm)){dif+=SUNC*nl;float x=clp(dot(R,SUN)),e=min(2/(s.ro*s.ro*s.ro*s.ro+1e-3f),500.f);spe+=SUNC*(powf(x,e)*(e+2)*.14f*s.sp*nl);}}
  {float a=2*PI*g.u(),r=sqrtf(g.u());V t=nrm(cross(fabsf(h.n.y)<.9?V(0,1,0):V(1,0,0),h.n)),b=cross(h.n,t);V dd=nrm(t*(r*cosf(a))+b*(r*sinf(a))+h.n*sqrtf(max(0.f,1-r*r)));bool met=h.k==2||h.k==8||h.k==12;if(met&&g.u()<.40f){float ro=h.k==12?.09f:.17f;V rd=nrm(R+V(g.r(-1,1),g.r(-1,1),g.r(-1,1))*ro);if(dot(rd,h.g)<=.01f)rd=nrm(rd+h.g*(.02f-dot(rd,h.g)));float fr=(h.k==12?.16f:.10f)+.55f*powf(1-cs,4.f);spe+=lite(P,rd,eps,tm,g)*(fr/.40f);}else dif+=lite(P,dd,eps,tm,g)*(met?.85f/.60f:1.f);}
  dif+=ambAt(h.n,up,h.p,false)*.20f;dif+=lights(h,h.p,h.n,R,s.ro,s.sp,spe);
  if(sh){ // the ships carry their own soft key light, so they always read against the walls
   bool foe=h.I->m==M_EN||h.I->m==M_LEAD;V key=nrm(up*.75f-sideAt(h.p)*.55f-d*.35f);float k1=clp(dot(h.n,key)*.8f+.2f);dif+=V(.25,.31,.41)*(k1*(foe?.75f:1.f)*shipKey(h.p));float tp=.5f+.5f*dot(h.n,up);dif+=V(.050,.066,.095)*(.4f+tp);float rm=powf(1-cs,3.2f);c=(foe?V(.16,.045,.030):V(.085,.125,.20))*(rm*(.45f+.6f*tp));}
  c+=s.a*dif+s.e+spe;
  if(sh&&h.k>=4){float fr=s.sp+(1-s.sp)*powf(1-cs,5)*(1-s.ro*.8f);V rr=nrm(R+V(g.r(-1,1),g.r(-1,1),g.r(-1,1))*(s.ro*s.ro*.55f));if(dot(rr,h.n)>0)c+=lite(P,rr,eps,tm,g)*min(fr*1.6f,1.f);}
  if(h.k==3)F.al=V(.22f);else F.al=V(clp(s.a.x+.30f*clp(s.e.x)),clp(s.a.y+.30f*clp(s.e.y)),clp(s.a.z+.30f*clp(s.e.z)));F.no=h.n;}
 else{c=sky(o,d,px);F.al=V(1);F.no=V(0);}
 // air: every scene says how thick it is and what colour
 {float D=min(T,airFar),A0=0;
#ifdef AIRRANGE
  if(airRange(o,d,T,A0,D))
#endif
  {float od=0;V in;const int N=airN;float pv=A0,Wt=0,pick=-1;float mu=dot(d,SUN),ph=.64f/powf(max(.02f,1.36f-1.2f*mu),1.5f)*.25f;for(int i=0;i<N;i++){float x1=A0+(D-A0)*powf((i+1)/float(N),A0>0?1.f:2.3f),m=(pv+x1)/2,dx=x1-pv,p0=pv;pv=x1;float den;V col;airAt(o+d*m,den,col);float tr=expf(-od),de=den*dx;in+=col*(tr*(1-expf(-de)))*1.25f;float w=tr*(1-expf(-de));Wt+=w;if(g.u()*Wt<w)pick=mix(p0,x1,g.u());od+=de;}
  if(pick>0&&Wt>1e-4f&&airSun>0){V Q=o+d*pick;if(!occ(Q,SUN,.1f,3e4,tm))in+=V(.95f,.95f,1.0f)*(Wt*(.030f+.26f*ph)*airSun);}c=c*expf(-od)+in;}}
 for(auto&q:FI)fireball(q,o,d,T,c,g);F.c=c;F.z=T;return F;}

struct Img{int w,h;vector<V>c,gl;vector<float>z,zf,cv;vector<V>al,no;};
static void splat(Img&I,const Cam&K,V X,V Y,V Z,float foc,V a,V b,float r0,float r1,V ca,V cb,float hard=1){auto P=[&](V p){V q=p-K.p;return V(dot(q,X),dot(q,Y),dot(q,Z));};V A=P(a),B=P(b);const float n=1.f,wr=max(r0,r1);if(A.z<n&&B.z<n)return;if(A.z<n){float t=(n-A.z)/(B.z-A.z);A=mix(A,B,t);r0=mix(r0,r1,t);ca=mix(ca,cb,t);}if(B.z<n){float t=(n-B.z)/(A.z-B.z);B=mix(B,A,t);r1=mix(r1,r0,t);cb=mix(cb,ca,t);}
 float ax=I.w*.5f+foc*A.x/A.z,ay=I.h*.5f-foc*A.y/A.z,bx=I.w*.5f+foc*B.x/B.z,by=I.h*.5f-foc*B.y/B.z,ra=r0*foc/A.z,rb=r1*foc/B.z;float mn=.55f,ka=1,kb=1;if(ra<mn){ka=ra/mn;ra=mn;}if(rb<mn){kb=rb/mn;rb=mn;}float m=max(ra,rb)*3;if(max(ax,bx)+m<0||min(ax,bx)-m>I.w||max(ay,by)+m<0||min(ay,by)-m>I.h)return;int x0=max(0.f,floorf(min(ax,bx)-m)),x1=min<float>(I.w-1,ceilf(max(ax,bx)+m)),y0=max(0.f,floorf(min(ay,by)-m)),y1=min<float>(I.h-1,ceilf(max(ay,by)+m));float dx=bx-ax,dy=by-ay,L2=dx*dx+dy*dy+1e-6f;
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float t=clp(((x+.5f-ax)*dx+(y+.5f-ay)*dy)/L2);float r=mix(ra,rb,t);float ex=x+.5f-ax-dx*t,ey=y+.5f-ay-dy*t;float d2=(ex*ex+ey*ey)/(r*r);if(d2>9)continue;float z=1/mix(1/A.z,1/B.z,t);size_t q=y*I.w+x;float vis=1;if(wr>.9f){auto sf=[&](float zp){float v=clp(.5f+(zp-z)/(1.6f*wr));return v*v*(3-2*v);};float cn=I.cv[q];vis=sf(I.z[q])*cn+sf(I.zf[q])*(1-cn);if(vis<=.002f)continue;}else if(z>I.z[q]+.5f){if(z>I.zf[q]+.5f)continue;vis=1-I.cv[q];if(vis<=0)continue;}(max(ra,rb)>7?I.gl:I.c)[q]+=mix(ca,cb,t)*(expf(-d2*1.6f*hard)*mix(ka,kb,t)*vis);}}

static void overlay(Img&I,const Cam&K,V X,V Y,V Z,float foc,float t,V cv){auto S=[&](V a,V b,float r0,float r1,V c,V c2,float h=1){splat(I,K,X,Y,Z,foc,a,b,r0,r1,c,c2,h);};auto S1=[&](V a,V b,float r0,float r1,V c){S(a,b,r0,r1,c,c);};
 // the glow that strong lamps make in the air
 for(auto&s:WS){V m=(s.a+s.b)*.5f;float ds=len(m-K.p);if(ds>WSF)continue;if(dot(m-K.p,Z)<-60)continue;float f=(1-sst(WSF*.6f,WSF,ds))*sst(14,50,ds);float r=6+ds*.012f;S1(s.a,s.b,r,r,s.c*(.030f*f));S1(s.a,s.b,r*2.8f,r*2.8f,s.c*(.0075f*f));}
 sceneOverlay(t,K,X,Y,Z,[&](V a,V b,float r0,float r1,V c,V c2){S(a,b,r0,r1,c,c2);});
 // bolts: a white-hot head, a coloured tail, very thin and very fast
 for(auto&s:SH)if(t>s.t0&&t<s.t0+s.life+.02f){V d=nrm(s.dir);V p=s.org+s.dir*(min(t,s.t0+s.life)-s.t0);float ds=len(p-K.p);float L=(17+ds*.030f)*s.big;L=min(L,len(p-s.org));if(s.from>=0&&t<s.t0+.4f&&!gone(s.from,t)){Pose f=pose(s.from,t);L=min(L,max(.3f,dot(p-(f.p+f.m*s.off),d)));}float w=(.085f+ds*.00042f)*s.big;float nd=1e9;for(int q=0;q<=8;q++)nd=min(nd,len(p-d*(q*L/8)-K.p));float nf=sst(3,12,nd)*(1-sst(420*s.big,820*s.big,ds));if(nf<=0)continue;V tail=p-d*L;V c1=s.good?V(.04,.16,.75):V(1.5,.14,.05),c2=s.good?V(.02,.10,.50):V(.5,.06,.03),c3=s.good?V(2.6,4.6,7.4):V(7,3.6,2.6);S(tail,p,w*2.8f,w*3.6f,c1*(.08f*nf),c1*(1.1f*nf));S(mix(tail,p,.35f),p,w*.8f,w*1.15f,c2*nf,c3*nf);S1(p,p,w*8+.5f,w*8+.5f,c1*(.17f*nf));}
 for(auto&s:SH){float q=t-s.t0;if(q>=0&&q<.055f&&s.from>=0&&s.big<3){Pose p=pose(s.from,t);V m=p.p+p.m*s.off;float k=1-q/.055f,ds=len(m-K.p),r=.30f+ds*.0035f;V a=s.good?V(1.3,2.2,4.2):V(4.2,1.5,.7),b=s.good?V(.3,.7,1.9):V(1.9,.4,.15);S1(m,m,r,r,a*(.9f*k));S(m,m+p.m.z*(3.2f+ds*.012f),r*.55f,r*.12f,a*(1.0f*k),b*(.2f*k));S1(m,m,r*3.2f,r*3.2f,b*(.30f*k));}else if(q>=0&&q<.10f&&s.from<0){float f=1-q/.10f,r=2.2f*s.big;S1(s.org,s.org,r,r,V(2.6,1.0,.45)*(1.3f*f*f));S1(s.org,s.org+nrm(s.dir)*(r*4),r*.5f,r*.1f,V(3,1.6,.9)*(f));}}
 for(int i=0;i<NS;i++){if(hid(i,t))continue;const bool good=SDEF[i].good;const float k=SDEF[i].sc;Pose p=pose(i,t);float fl=1+.10f*sinf(t*90+i)+.06f*sinf(t*151+i*2);float tq=thr(i,t);V c=good?V(.26,.58,1.45):V(1.6,.18,.06);

  auto plume=[&](V o,float r,float L){L*=.62f*(.15f+.95f*tq);r*=.80f+.20f*tq;V a=p.p+(p.m*o)*k,b=a-p.m.z*(L*fl*k);S(a,b,r*.66f*k,r*.12f*k,c*.95f,c*.10f);S(a,mix(a,b,.45f),r*.36f*k,r*.08f*k,(good?V(1.5,1.85,2.3):V(2.3,1.05,.7))*1.0f,(good?V(.5,.8,1.3):V(1.2,.3,.1))*.4f);S1(a,a,r*1.7f*k,r*1.7f*k,c*.16f);
   float fc=sst(-.05f,.55f,dot(nrm(K.p-a),-p.m.z)),ds0=len(a-K.p),ds=min(ds0,300.f);float gs=(good?.62f:.40f)+ds*.0050f,fl2=.5f+ds*.011f;S1(a,a,gs,gs,(good?V(.55,.80,1.35):V(1.5,.36,.16))*(.95f*GLR*fc));S1(a,a,gs*3.2f,gs*3.2f,c*(.10f*GLR*fc));for(int q=-1;q<=1;q+=2)S(a,a+X*(q*(2.0f+ds*.036f)),.22f*fl2,.05f*fl2,c*(.34f*GLR*fc),c*(.02f*GLR));};
  if(good){if(tq>.05f){plume({2.15,-.05,-6},.55,8);plume({-2.15,-.05,-6},.55,8);}}else for(int q=-1;q<=1;q+=2)plume({q*.30f,0,-4.9f},.28f,7);
  {float ff=sst(.55f,.97f,dot(nrm(K.p-p.p),p.m.z)),ds=len(K.p-p.p);if(ff>0&&ds>18)for(int q=-1;q<=1;q+=2){V a=p.p+(p.m*(good?V(q*1.75f,-.25f,2.8f):V(q*.42f,-.2f,3.4f)))*k;float gs=.16f+min(ds,500.f)*.0030f,b=ff*sst(18,60,ds);V cc=good?V(1.35,1.6,2.0):V(2.0,.32,.12);S1(a,a,gs,gs,cc*(1.5f*b));S1(a,a,gs*3.4f,gs*3.4f,cc*(.10f*b));S(a,a+X*(q*(ds*.030f)),gs*.35f,gs*.1f,cc*(.35f*b),cc*.01f);}}

  // vapour off the wing tips when he pulls hard
  {float hw=good?5.6f:3.4f,bz=good?-3.6f:-3.2f;const int N=75;float dt=.005f;if(vapOn&&len(p.p-K.p)<400)for(int q=-1;q<=1;q+=2){V pv;float ap=0;for(int k2=0;k2<=N;k2++){float s=t-k2*dt;if(s<TA+.02f)break;Pose o=pose(i,s);float g=gee(i,s);V a=o.p+(o.m*V(q*hw,good?-.35f:0,bz))*k;float f=1-k2/float(N);float w=sst(12,25,g)*f*f*(.55f+.45f*vn(V(s*31,q*3.f,i)));if(k2&&max(w,ap)>.004f)S(pv,a,(.06f+.0136f*(k2-1)),(.06f+.0136f*k2),V(.30,.37,.48)*(ap*.15f*vapOn),V(.30,.37,.48)*(w*.15f*vapOn));pv=a;ap=w;}}}}

 // wrecks and their burning pieces
 for(size_t dk=0;dk<DT.size();dk++){auto&D=DT[dk];float q0=t-D.t;if(q0<=0||q0>3.4f)continue;V pv;if(q0<D.blow+.02f)for(int k=0;k<60;k++){float q=q0-k*.012f;if(q<0)break;V e=wreckP(D,q);float R=1.6f+k*.13f;float f=1-k/60.f;if(k)S1(pv,e,R,R,mix(V(.05,.045,.045),V(1.9,.62,.15),f*f*f)*(f*.40f*expf(-q0*.8f)));pv=e;}
  for(int i=0;i<34;i++){Rng g(i*77+5+dk*991);V d=nrm(V(g.r(-1,1),g.r(-.2f,1.2f),g.r(-1,1)));float sp=g.r(14,75);if(i%2||(i%3==0&&i%4))continue;bool late=i%3!=0;float q1=q0-(late?D.blow:0.f);if(q1<0)continue;auto at=[&](float q){return wreckP(D,late?D.blow+q*.85f:q)+d*((late?1.f:.7f)*(sp*(1-expf(-q*1.2f))/1.2f))-upAt(D.p)*(10.f*q*q);};V p0;for(int k=0;k<22;k++){float q=q1-k*.014f;if(q<0)break;V e=at(q);float f=1-k/22.f;if(k)S1(p0,e,.10f+k*.030f,.10f+k*.030f,V(2.0,.75,.20)*(f*f*.55f*expf(-q0*1.1f)));p0=e;}}
  if(q0<1.3f){V up=upAt(D.p);V c0=D.p-D.m.z*5.f-D.m.y*2.2f;for(int i=0;i<(D.scrape?230:120);i++){Rng g(i*131+17+dk*77);float lf=g.r(.25,1.2),bt=g.r(0,.09f),e=q0-bt;if(e<0||e>lf)continue;V o=c0+nrm(D.v)*(bt*(D.scrape?190.f:len(D.v)));V d=nrm(nrm(D.v)*g.r(.1f,1.4f)+up*g.r(-.1f,.8f)+D.m.x*g.r(-.9f,.9f));float sp=g.r(40,190);V dv=D.scrape?V():D.v*.6f;auto at=[&](float s){return o+dv*s+d*(sp*(1-expf(-s*1.9f))/1.9f)-up*(16.f*s*s);};float k=1-e/lf;S(at(max(0.f,e-.028f)),at(e),.035f,.075f,V(1.4,.55,.12)*(k*k*2),V(3.6,2.1,.9)*(k*k*3));}if(q0<.12f){float f=1-q0/.12f;S1(c0,c0,3.2f,3.2f,V(3,1.9,.9)*(f*1.4f));}}}

 for(auto&b:BM){float q=t-b.t0;if(q<0||q>2.6f||(BOOMOK&&!BOOMOK(b.size,t)))continue;V up=upAt(b.at);if(q<.16f){float f=(1-q/.16f);S1(b.at+b.vel*q,b.at+b.vel*q,b.size*.7f,b.size*.7f,V(1.9,1.25,.7)*(f*f*.8f));S1(b.at+b.vel*q-X*(b.size*3*f),b.at+b.vel*q+X*(b.size*3*f),b.size*.014f,b.size*.014f,V(1.6,1.1,.7)*(f*f*.45f));}
  for(int i=0;i<150;i++){Rng g(b.seed*51+i*7+1);float lf=g.r(.4,1.9);if(q>lf)continue;V d=nrm(V(g.r(-1,1),g.r(-1,1),g.r(-1,1)));float sp=b.size*g.r(1.2,6.0);auto at=[&](float s){return b.at+b.vel*((1-expf(-s*.7f))/.7f)+d*(sp*(1-expf(-s*1.5f))/1.5f)-up*(9.f*s*s);};float k=1-q/lf;S(at(max(0.f,q-.030f)),at(q),.04f,.08f,V(1.4,.5,.1)*(k*k*2),V(3.4,1.7,.6)*(k*k*3));}}
 for(auto&h:HP){float q=t-h.t;if(q<0||q>1.1f)continue;V up=upAt(h.p);if(q<.14f)S1(h.p,h.p,2.6f*h.big,2.6f*h.big,(h.good?V(.9,1.5,2.6):V(2.6,1.25,.5))*(1.4f*(1-q/.14f)));S1(h.p,h.p,.7f,.7f,V(1.6,.35,.07)*(.8f*(1-q/1.1f)));for(int i=0;i<40;i++){Rng g(h.sd*131+i*7+3);float lf=g.r(.25,1.0);if(q>lf)continue;V d=nrm(h.n*1.1f+V(g.r(-1,1),g.r(-1,1),g.r(-1,1)));float sp=g.r(14,85);auto at=[&](float s){return h.p+d*(sp*(1-expf(-s*2.2f))/2.2f)-up*(12.f*s*s);};float k=1-q/lf;S1(at(max(0.f,q-.03f)),at(q),.05f,.05f,V(2.8,1.4,.45)*(k*k*2.6f));}}

 // dust in the air close to the lens: it streaks and tells the eye how fast we go
 if(dustOn>0){const float C=11;V o=K.p;int cx=floorf(o.x/C),cy=floorf(o.y/C),cz=floorf(o.z/C);const int R=4;for(int i=-R;i<=R;i++)for(int j=-R;j<=R;j++)for(int k=-R;k<=R;k++){int a=cx+i,b=cy+j,c=cz+k;if(h01(a*7+b,c,41)<.45f)continue;V p((a+h01(a,b,c))*C,(b+h01(b,c,a+9))*C,(c+h01(c,a,b+5))*C);V q=p-o;if(dot(q,Z)<3)continue;float ds=len(q);if(ds>C*R)continue;float f=(1-ds/(C*R))*sst(3,9,ds);V m=cv*(SHUT*1.0f);S1(p-m,p+m,.018f,.018f,V(.30,.38,.52)*(.20f*dustOn*f/(.3f+len(m)*.10f)));}}}
static void blur(vector<V>&a,int w,int h,int r){if(r<1)return;vector<V>b(a.size());for(int it=0;it<3;it++){
#pragma omp parallel for
 for(int y=0;y<h;y++){V s;for(int x=-r;x<=r;x++)s+=a[y*w+min(max(x,0),w-1)];for(int x=0;x<w;x++){b[y*w+x]=s/(2*r+1);s+=a[y*w+min(x+r+1,w-1)]-a[y*w+max(x-r,0)];}}
#pragma omp parallel for
 for(int x=0;x<w;x++){V s;for(int y=-r;y<=r;y++)s+=b[min(max(y,0),h-1)*w+x];for(int y=0;y<h;y++){a[y*w+x]=s/(2*r+1);s+=b[min(y+r+1,h-1)*w+x]-b[max(y-r,0)*w+x];}}}}

int main(int ac,char**av){string out=av[1];int f0=atoi(av[2]),f1=atoi(av[3]),st=atoi(av[4]),W_=atoi(av[5]),H=atoi(av[6]),spp=atoi(av[7]);bool dn=ac<=8||atoi(av[8]);const int W=W_;
 dev=rtcNewDevice(nullptr);double T0=omp_get_wtime();ME.resize(M_N);sceneInit();loadPlanet();const bool chk=out=="check"||out=="size"||out=="events"||out=="path";sceneMeshes();for(auto&m:ME)if(m.P.size())m.build(dev);SS=rtcNewScene(dev);SD=rtcNewScene(dev);rtcCommitScene(SD);rtcSetSceneBuildQuality(SS,RTC_BUILD_QUALITY_MEDIUM);sceneStatic();rtcCommitScene(SS);fprintf(stderr,"static %zu strips %zu\n",IS.size(),WS.size());gridLights();makeShots();makeDeaths();sceneBooms();bool nv=getenv("FRL")!=nullptr;for(auto&b:BM)if(b.t0<f1/24.f&&b.t0+8>f0/24.f)nv=true;if(!chk&&BM.size()&&nv)loadVols();fprintf(stderr,"build %.1fs hits %zu\n",omp_get_wtime()-T0,HP.size());
 auto clear=[&](V p,float R=60){float b=1e9;for(int i=0;i<160;i++){float y=1-2*(i+.5f)/160,a=i*2.399963f,r=sqrtf(1-y*y);RTCRayHit q;q.ray.org_x=p.x;q.ray.org_y=p.y;q.ray.org_z=p.z;q.ray.dir_x=r*cosf(a);q.ray.dir_y=y;q.ray.dir_z=r*sinf(a);q.ray.tnear=0;q.ray.tfar=R;q.ray.time=0;q.ray.mask=-1;q.ray.flags=0;q.hit.geomID=q.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;rtcIntersect1(SS,&q);if(q.hit.geomID!=RTC_INVALID_GEOMETRY_ID)b=min(b,q.ray.tfar);}return b;};
 // does the straight line between two moments go through something?
 auto seg=[&](V a,V b){V d=b-a;float l=len(d);if(l<1e-3f)return false;d=d/l;RTCRay r;r.org_x=a.x;r.org_y=a.y;r.org_z=a.z;r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;r.tnear=0;r.tfar=l;r.time=0;r.mask=-1;r.flags=0;rtcOccluded1(SS,&r);return r.tfar<0;};
 if(out=="check"||out=="size"){if(out=="size")printf("   t shot| cam: wall v | per ship: size%%(x,y) dist | hero wall g v\n");
  for(int f=f0;f<f1;f+=st){float t=f/24.f;gShot=shotAt(t);Cam c=camera(t);V z=nrm(c.look-c.p),x=nrm(cross(c.up,z)),y=cross(z,x);float T=tanf(c.fov*PI/360);float cw=clear(c.p);V cv=(camera(t+.01f).p-camera(t-.01f).p)/.02f;if(out=="size")printf("%6.2f %d | %3.0f v%4.0f |",t,gShot,min(cw,999.f),len(cv));else{if(cw<7){int bm=-1;V bo;float b=1e9;for(int i=0;i<400;i++){float y=1-2*(i+.5f)/400,a=i*2.399963f,r=sqrtf(1-y*y);Hit h;if(trace(c.p,V(r*cosf(a),y,r*sinf(a)),0,60,0,h)&&h.t<b){b=h.t;bm=h.I->m;bo=h.op;}}printf("%.2f camera %.1f m from a wall (mesh %d at %.0f %.0f %.0f)\n",t,cw,bm,bo.x,bo.y,bo.z);}if(f>f0&&shotAt(t-1/24.f)==gShot&&seg(camera(t-1/24.f).p,c.p))printf("%.2f CAMERA GOES THROUGH A WALL\n",t);}
   for(int i=0;i<NS;i++){if(hid(i,t)){if(out=="size")printf("  -                  ");continue;}Pose p=pose(i,t);V d=p.p-c.p;float D=dot(d,z);if(out=="size"){if(D<1)printf(" behind (%4.0f)       ",len(d));else printf(" %3.0f%%(%5.2f,%5.2f)%5.0f",100*13.f*SDEF[i].sc/(2*D*T),dot(d,x)/D/T,dot(d,y)/D/T/.5625f,len(d));}else{float q=clear(p.p);if(q<9)printf("%.2f ship %d %.1f m from a wall\n",t,i,q);if(!hid(i,t-1/24.f)&&seg(pose(i,t-1/24.f).p,p.p))printf("%.2f SHIP %d GOES THROUGH A WALL\n",t,i);if(len(d)<9)printf("%.2f ship %d %.1f m from camera\n",t,i,len(d));if(i==HERO&&D>1){V q=p.p-d*(.02f);if(seg(c.p+d*.02f,q))printf("%.2f hero hidden behind something\n",t);}for(int j=0;j<i;j++)if(!hid(j,t)&&len(pose(j,t).p-p.p)<(j==0?55:15))printf("%.2f ships %d %d %.1f apart\n",t,i,j,len(pose(j,t).p-p.p));}}
   if(out=="size"){Pose h=pose(HERO,t);V u=ufmap(h.p);printf(" | %3.0f g%3.0f v%4.0f at (%.0f %.0f %.0f)\n",min(clear(h.p),999.f),gee(HERO,t),len(h.vel),u.x,u.y,u.z);}}
  return 0;}
 if(out=="events"){auto rel=[&](const Cam&c,V p,float&d,float&pan){V z=nrm(c.look-c.p),x=nrm(cross(c.up,z)),q=p-c.p;d=len(q);pan=dot(q,x)/max(d,1.f);};float d,p;
  for(int f=f0*2;f<f1*2;f++){float t=f/48.f;gShot=shotAt(t);Cam c=camera(t);printf("F %.4f %d",t,gShot);for(int i=0;i<NS;i++){d=9999;p=0;if(!hid(i,t))rel(c,pose(i,t).p,d,p);printf(" %.1f %.2f %d",d,p,SDEF[i].good);}puts("");}
  for(auto&s:SH){if(s.t0<f0/24.f-1||s.t0>f1/24.f)continue;gShot=shotAt(max(f0/24.f,s.t0));Cam c=camera(s.t0);rel(c,s.org,d,p);float nd=1e9,nt=0;for(float q=0;q<s.life;q+=.01f){Cam k=camera(s.t0+q);float e=len(s.org+s.dir*q-k.p);if(e<nd){nd=e;nt=s.t0+q;}}printf("L %.3f %d %.1f %.2f %.1f %.3f %.2f\n",s.t0,s.from<0?99:SDEF[s.from].good?0:1,d,p,nd,nt,s.big);}
  for(auto&h:HP){if(h.t<f0/24.f||h.t>f1/24.f)continue;gShot=shotAt(h.t);Cam c=camera(h.t);rel(c,h.p,d,p);printf("H %.3f %.1f %.2f %.2f\n",h.t,d,p,h.big);}
  for(auto&b:BM){if(b.t0<f0/24.f||b.t0>f1/24.f)continue;gShot=shotAt(b.t0);Cam c=camera(b.t0);rel(c,b.at,d,p);printf("B %.3f %.0f %.1f %.2f\n",b.t0,b.size,d,p);}
  // things that rush past the lens: found by feeling around the camera
  for(int f=f0*2+2;f<f1*2;f++){float t=f/48.f;gShot=shotAt(t);if(shotAt(t-1/48.f)!=gShot)continue;Cam a=camera(t);V v=(a.p-camera(t-1/48.f).p)*48;float sp=len(v);V vd=nrm(v),x=nrm(cross(upAt(a.p),vd)),y=cross(vd,x);float best=1e9,pn=0;for(int k=0;k<14;k++){float an=2*PI*k/14;V dd=x*cosf(an)+y*sinf(an);RTCRayHit q;q.ray.org_x=a.p.x;q.ray.org_y=a.p.y;q.ray.org_z=a.p.z;q.ray.dir_x=dd.x;q.ray.dir_y=dd.y;q.ray.dir_z=dd.z;q.ray.tnear=0;q.ray.tfar=120;q.ray.time=0;q.ray.mask=-1;q.ray.flags=0;q.hit.geomID=q.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;rtcIntersect1(SS,&q);if(q.hit.geomID!=RTC_INVALID_GEOMETRY_ID&&q.ray.tfar<best){best=q.ray.tfar;V R=nrm(cross(a.up,nrm(a.look-a.p)));pn=dot(dd,R);}}printf("N %.4f %.1f %.2f %.0f\n",t,min(best,999.f),pn,sp);}
  return 0;}

 Img I;I.w=W;I.h=H;
#ifdef OIDN
 oidn::DeviceRef od=oidn::newDevice(oidn::DeviceType::CPU);od.commit();
#endif
 vector<int>FRL;if(getenv("FRL")){char*e=getenv("FRL");while(*e){FRL.push_back(int(strtof(e,&e)*24+.5f));while(*e==' '||*e==',')e++;}}else for(int fr=f0;fr<f1;fr+=st)FRL.push_back(fr);
 for(int fr:FRL){double t1=omp_get_wtime();float t=fr/24.f;gT=t;gShot=shotAt(t);SHUT=getenv("NOBLUR")?1e-5f:1/96.f;gShot=shotAt(t);buildDyn(t);buildFire(t);double t2=omp_get_wtime();Cam K=camera(t);if(getenv("CP")){V a,b;float fv;sscanf(getenv("CP"),"%f,%f,%f,%f,%f,%f,%f",&a.x,&a.y,&a.z,&b.x,&b.y,&b.z,&fv);K.p=fmap(a).o;K.look=fmap(b).o;K.up=upAt(K.p);K.fov=fv;}if(getenv("LK")){float v[6];sscanf(getenv("LK"),"%f,%f,%f,%f",v,v+1,v+2,v+3);Pose p=pose((int)v[0],t);float a=v[1]*PI/180,e=v[2]*PI/180;V d=(p.m.z*cosf(a)+p.m.x*sinf(a))*cosf(e)+p.m.y*sinf(e);K.p=p.p+d*v[3];K.look=p.p;K.up=p.m.y;K.fov=38;}gK=K;gCam=K.p;
  V Z=nrm(K.look-K.p),X=nrm(cross(K.up,Z)),Y=cross(Z,X);float foc=W*.5f/tanf(K.fov*PI/360);struct CB{V p,x,y,z;};CB cb[2];for(int k=0;k<2;k++){Cam q=(getenv("LK")||getenv("CP"))?K:camera(t+(k?SHUT:-SHUT));V z=nrm(q.look-q.p),x=nrm(cross(q.up,z));cb[k]={q.p,x,cross(z,x),z};}V cvel=(cb[1].p-cb[0].p)/(2*SHUT);float px=1/foc;I.c.assign(W*H,V());I.z.assign(W*H,1e9);I.zf.assign(W*H,0);I.cv.assign(W*H,0);I.al=I.no=I.c;
#pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){Rng g(hsh(x,y,fr));V c,a,n;float z=1e9,zf=0;float zs[64];int N=spp;double s1=0,s2=0;float off=hsh(x,y,fr*31+7)/4294967296.f;const int q=max(1,int(sqrtf((float)spp)));
   for(int s=0;s<N;s++){float jx=(s%q+g.u())/q,jy=(s/q%q+g.u())/q;if(s>=q*q){jx=g.u();jy=g.u();}float u=(x+jx-W*.5f)/foc,v=-(y+jy-H*.5f)/foc;float tm=fmodf(off+s*.61803399f,1.f);tm=tm<.5f?sqrtf(tm*.5f):1-sqrtf((1-tm)*.5f);V co=mix(cb[0].p,cb[1].p,tm),cz=mix(cb[0].z,cb[1].z,tm),cx=mix(cb[0].x,cb[1].x,tm),cy=mix(cb[0].y,cb[1].y,tm);V d=nrm(cz+cx*u+cy*v);Frag f=shade(co,d,px/sqrtf((float)max(1,spp/2)),tm,g);float m=max(f.c.x,max(f.c.y,f.c.z));if(m>14)f.c=f.c*(14/m);if(!(m==m))f.c=V(0);c+=f.c;a+=f.al;n+=f.no;float zz=f.z*dot(d,Z);z=min(z,zz);zf=max(zf,zz);if(s<64)zs[s]=zz;float l=min(1.5f,(f.c.x+f.c.y+f.c.z)/3);s1+=l;s2+=l*l;
    if(s==spp-1&&spp>=9&&N==spp){float mu=s1/spp,va=max(0.,s2/spp-mu*mu);float er=sqrtf(va/spp)/(mu+.02f);if(er>.09f)N=spp+int(spp*2*clp((er-.09f)/.16f));}}
   float mid=sqrtf(max(z,1e-3f)*max(zf,1e-3f)),nn=0;for(int s=0;s<min(N,64);s++)nn+=zs[s]<mid;I.zf[y*W+x]=zf;I.cv[y*W+x]=nn/min(N,64);I.c[y*W+x]=c/N;I.al[y*W+x]=a/N;I.no[y*W+x]=n/N;I.z[y*W+x]=z;}
  double t3=omp_get_wtime();
#ifdef OIDN
  if(dn){vector<V>o(W*H);for(int k=0;k<2;k++){vector<V>&A=k?I.no:I.al;vector<V>b(W*H);auto p=od.newFilter("RT");const char*nm=k?"normal":"albedo";p.setImage(nm,A.data(),oidn::Format::Float3,W,H);p.setImage("output",b.data(),oidn::Format::Float3,W,H);p.commit();p.execute();A=b;}auto f=od.newFilter("RT");f.set("cleanAux",true);f.setImage("color",I.c.data(),oidn::Format::Float3,W,H);f.setImage("albedo",I.al.data(),oidn::Format::Float3,W,H);f.setImage("normal",I.no.data(),oidn::Format::Float3,W,H);f.setImage("output",o.data(),oidn::Format::Float3,W,H);f.set("hdr",true);f.commit();f.execute();const char*e;if(od.getError(e)!=oidn::Error::None)fprintf(stderr,"oidn %s\n",e);I.c=o;}
#endif
  {int R=max(1,W/900);vector<float>b(W*H);
#pragma omp parallel for
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){float s=0,w=0;for(int j=-R;j<=R;j++)for(int i=-R;i<=R;i++){int u=x+i,v=y+j;if(u<0||v<0||u>=W||v>=H)continue;s+=I.cv[v*W+u];w++;}b[y*W+x]=s/w;}I.cv.swap(b);}
  I.gl.assign(W*H,V());if(!getenv("NOOVER"))overlay(I,K,X,Y,Z,foc,t,cvel);blur(I.gl,W,H,max(1,W/640));for(size_t q=0;q<I.c.size();q++)I.c[q]+=I.gl[q];
  {int bw=W/2,bh=H/2;vector<V>b(bw*bh);for(int y=0;y<bh;y++)for(int x=0;x<bw;x++){V s=(I.c[2*y*W+2*x]+I.c[2*y*W+2*x+1]+I.c[(2*y+1)*W+2*x]+I.c[(2*y+1)*W+2*x+1])/4;float m=max(s.x,max(s.y,s.z));b[y*bw+x]=s*(clp((m-.55f)/1.2f));}float sc=W/1920.f;auto b1=b,b2=b,b3=b;blur(b1,bw,bh,max(1,int(3*sc+.5f)));blur(b2,bw,bh,max(1,int(13*sc)));blur(b3,bw,bh,max(2,int(48*sc)));
#pragma omp parallel for
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){float u=min(max((x-.5f)/2,0.f),bw-1.01f),v=min(max((y-.5f)/2,0.f),bh-1.01f);int i=u,j=v;float a=u-i,c=v-j;auto S=[&](vector<V>&q){return mix(mix(q[j*bw+i],q[j*bw+i+1],a),mix(q[(j+1)*bw+i],q[(j+1)*bw+i+1],a),c);};I.c[y*W+x]+=S(b1)*.22f+S(b2)*.16f+S(b3)*.13f;}}
  vector<uint8_t>o(W*H*3);static float EX=getenv("EXPO")?atof(getenv("EXPO")):1.35f;
#pragma omp parallel for
  for(int y=0;y<H;y++){Rng g(hsh(y,fr,3));for(int x=0;x<W;x++){V c=I.c[y*W+x]*EX;float vx=(x+.5f)/W-.5f,vy=((y+.5f)/H-.5f);c=sceneGrade(c)*(1-.60f*(vx*vx+vy*vy));auto f=[](float x){x=max(0.f,x);return (x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f);};V m(f(c.x*.82f),f(c.y*.82f),f(c.z*.82f));float l=dot(m,V(.3,.59,.11));m=mix(V(l),m,1.06f);V sh=mix(V(.0012,.0024,.0056),V(0),sst(0,.30,l));auto toe=[](float x){x=max(0.f,x);return x*x/(x+.012f)*1.012f;};m=V(toe(m.x),toe(m.y),toe(m.z))+sh;for(int k=0;k<3;k++){float v=k==0?m.x:k==1?m.y:m.z;v=powf(clp(v),1/2.2f);o[(y*W+x)*3+k]=clp(v*255+g.r(-1.1,1.1),0,255);}}}
  char n[512];snprintf(n,512,"%s/f%05d.ppm",out.c_str(),fr);FILE*q=out=="-"?stdout:fopen(n,"wb");if(q!=stdout)fprintf(q,"P6\n%d %d\n255\n",W,H);fwrite(o.data(),1,o.size(),q);if(q!=stdout)fclose(q);fprintf(stderr,"frame %d dyn %.2f trace %.2f post %.2f\n",fr,t2-t1,t3-t2,omp_get_wtime()-t3);}
}
