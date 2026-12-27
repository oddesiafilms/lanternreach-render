#pragma once
#define AIRRANGE
#include "gunparts.h"
// ================= the weapon planet from space: forty thousand city tiles on a ball, stepped plates, lit canyons, thin blue air =================
const float RP=60000;const int NF=148;const float GSC=3.0f; // the gun is shown larger from here
inline V upAt(V p){return nrm(p-PC);}inline V sideAt(V){return V(0,0,1);}
static V gAX,gGO;static M3 gGM;
struct Cell{V d,x,z;float s;};
inline Cell cubeCell(int f,float u,float v){static const V N[6]={V(0,1,0),V(0,-1,0),V(1,0,0),V(-1,0,0),V(0,0,1),V(0,0,-1)},A[6]={V(1,0,0),V(1,0,0),V(0,0,1),V(0,0,1),V(1,0,0),V(1,0,0)};V B=cross(A[f],N[f]);auto D=[&](float a,float b){return nrm(N[f]+A[f]*tanf(a*PI/4)+B*tanf(b*PI/4));};Cell c;c.d=D(u,v);float e=1e-3f;V x=(D(u+e,v)-D(u-e,v))*(1/(2*e)),z=(D(u,v+e)-D(u,v-e))*(1/(2*e));c.s=sqrtf(len(x)*len(z))*2/NF*RP;c.x=nrm(x);V zz=z-c.x*dot(z,c.x);c.z=nrm(zz);V up=cross(c.z,c.x);if(dot(up,c.d)<0)c.z=c.z*-1.f;return c;}
// big plates of uneven size, each at its own height; the joints between them are canyons
struct PlM{int id[NF][NF];bool can[NF][NF];};static PlM PLM[6];struct Pl{float h,tone;int kind;};static vector<Pl>PLS;
static void makePlates(){for(int f=0;f<6;f++){Rng g(f*31+7);for(int i=0;i<NF;i++)for(int j=0;j<NF;j++)PLM[f].can[i][j]=false;struct R{int a,b,c,d,l;};vector<R>st{{0,0,NF,NF,0}};while(!st.empty()){R r=st.back();st.pop_back();int w=r.c-r.a,h=r.d-r.b;if(max(w,h)>g.i(8)+(g.u()<.22f?9:3)&&max(w,h)>2){bool cn=r.l<6&&g.u()<.62f;if(w>=h){int k=r.a+max(1,int(w*g.r(.28f,.72f)));k=min(k,r.c-1);if(cn&&w>5){for(int j=r.b;j<r.d;j++)PLM[f].can[k][j]=true;}st.push_back({r.a,r.b,k,r.d,r.l+1});st.push_back({k,r.b,r.c,r.d,r.l+1});}else{int k=r.b+max(1,int(h*g.r(.28f,.72f)));k=min(k,r.d-1);if(cn&&h>5){for(int i=r.a;i<r.c;i++)PLM[f].can[i][k]=true;}st.push_back({r.a,r.b,r.c,k,r.l+1});st.push_back({r.a,k,r.c,r.d,r.l+1});}continue;}
   float u=g.u();PLS.push_back({floorf(g.u()*4)*110.f,g.r(.78f,1.22f),u<.60f?0:u<.86f?1:2});for(int i=r.a;i<r.c;i++)for(int j=r.b;j<r.d;j++)PLM[f].id[i][j]=PLS.size()-1;}}}
struct Tile{Inst I;V d;int f,i,j;float u,v;};static vector<Tile>TL;
static void makeTiles(){makePlates();for(int f=0;f<6;f++)for(int i=0;i<NF;i++)for(int j=0;j<NF;j++){Cell c=cubeCell(f,(i+.5f)*2/NF-1,(j+.5f)*2/NF-1);float ang=acosf(clp(c.d.y,-1,1))*RP;if(ang<3078*GSC*1.0f)continue;const Pl&p=PLS[PLM[f].id[i][j]];bool can=PLM[f].can[i][j];uint32_t s=hsh(i,j,f*7+3);float k=c.s/100;float tr=ang<3078*GSC*1.9f?mix(520.f,120.f,(ang/(3078*GSC)-1)/.9f):0;V up=cross(c.z,c.x);if(dot(up,c.d)<0)up=up*-1.f;Inst I;I.seed=s;I.tone=p.tone*(.80f+.35f*h01(i,j,f+20));float hy;if(can){I.m=M_X0+4+s%3;hy=-260;I.r={c.x*k,up*(k*.55f),c.z*k};I.tone=.7f;}else if(p.kind==1){I.m=M_X0+s%4;hy=p.h+60;I.r={c.x*k,up*(k*1.5f),c.z*k};}else{I.m=M_CITY+s%17;hy=p.h;float tall=h01(i,j,f+40)<.06f?2.6f:p.kind==2?1.5f:1.05f;I.r={c.x*k,up*(k*tall),c.z*k};}if(s>>9&1){V q=I.r.x;I.r.x=I.r.z;I.r.z=q*-1.f;}I.o=PC+c.d*(RP+hy+tr);TL.push_back({I,c.d,f,i,j,(i+.5f)*2/NF-1,(j+.5f)*2/NF-1});}fprintf(stderr,"tiles %zu plates %zu\n",TL.size(),PLS.size());}
static void scaleM(Mesh&m,float s){for(auto&p:m.P)p=p*s;}
static void debMeshes(){for(int i=0;i<6;i++){Mesh&m=ME[M_DEB+i];Rng q(i+90);if(i<4)m.loft({{-1,0,0,q.r(.1,.5),q.r(.1,.4),2.5},{-.2,q.r(-.2,.2),0,q.r(.4,1),q.r(.2,.6),2.2},{.6,q.r(-.3,.3),0,q.r(.3,.8),q.r(.1,.5),2.4},{1.1,0,0,.1,.1,2}},7,V(.035),8);else{for(int k=0;k<7;k++)m.box({q.r(-1,1),q.r(-.3f,.3f),q.r(-.8f,.8f)},{q.r(.2f,.9f),q.r(.05f,.4f),q.r(.1f,.7f)},V(.05),8,true);}}}
static void worldMeshes(){for(int i=0;i<17;i++)cityTile(ME[M_CITY+i],i);for(int i=0;i<4;i++)plateTile(ME[M_X0+i],i);
 for(int i=0;i<3;i++){Mesh&m=ME[M_X0+4+i];Rng g(i*7+50);m.box({0,-3,0},{50,3,50},V(.03f,.034f,.04f),2);V a=i==1?AM_:CW_,b=i==2?TE_:AM_;for(int s=-1;s<=1;s+=2){m.box({s*9.f,1.2f,0},{1.3f,1,50},a*1.2f,3);m.box({0,1.2f,s*9.f},{50,1,1.3f},b*1.0f,3);}for(int k=0;k<60;k++){float x=(g.u()<.5?-1:1)*g.r(14,48),z=(g.u()<.5?-1:1)*g.r(14,48),h=g.r(3,34);m.box({x,h/2,z},{g.r(1.5,7),h/2,g.r(1.5,7)},metal(g,.08,.2),g.u()<.7?1:2);}for(int k=0;k<14;k++)m.box({g.r(-46,46),g.r(4,20),g.r(-46,46)},{1.0f,.8f,1.0f},(g.u()<.6?AM_:CW_)*4.f,3,true);}
 {Mesh&m=ME[M_GUN];old::gunOuter(m);old::gunParts(m);old::focusArms(m);old::shorten(m);old::canBreech(m);scaleM(m,GS);}old::focusRing(ME[M_FOC]);scaleM(ME[M_FOC],GS);old::gunPit(ME[M_PIT]);scaleM(ME[M_PIT],GS);
 // ground under the tiles
 ME[M_X0+7].sph({0,0,0},RP-300,V(.03f,.034f,.04f),2,360,180);debMeshes();}
static void gunFrame(){Fr f=chart(V(0,162*GSC,0));gGO=f.o;gAX=old::aimDir();V x=nrm(cross(f.m.y,gAX));gGM={x,cross(gAX,x),gAX};}
static Inst gunI(){return{M_GUN,scl(gGM,GSC),gGO,1,1};}static Inst pitI(){Fr f=chart(V(0,0,0));return{M_PIT,scl(f.m,GSC),f.o,2,1};}
const V CH(1.f,.165f,.045f);
// where people live: clusters of light with dark country between
inline float city01(V p){V q=p-PC;float a=vn(q*(1/9000.f)+V(3,1,7)),b=vn(q*(1/3100.f)+V(9,4,2)),c=vn(q*(1/1100.f)+V(5,8,1));return sst(.36f,.78f,a*.50f+b*.32f+c*.18f);}
inline float cityE(V p);static thread_local float PWR=1;
static bool worldSurf(const Hit&h,Surf&s,float charge,const V*orig=nullptr){int M=h.I->m;const V wp=orig?*orig:h.p;if(h.k==3&&(M==M_GUN||M==M_FOC||M==M_PIT)&&h.col.y>.9f){s.a=V(.02f);s.sp=.03f;s.ro=.6f;s.e=mix(CH,V(1.f,.42f,.20f),clp(charge*.4f))*(charge*4.6f);return true;}
 bool can=M>=M_X0+4&&M<M_X0+7;if(can||(M>=M_CITY&&M<M_HERO)||(M>=M_X0&&M<M_X0+4)||M==M_X0+7){float E=cityE(wp);s.sp=.045f;s.ro=.45f;if(h.k==3){s.a=V(.02f);s.e=h.col*((can?1.9f:2.2f*E+.12f)*PWR);return true;}
  float l=(h.col.x+h.col.y+h.col.z)/3;uint32_t q=hsh(int(h.col.x*40000),int(h.col.z*40000),h.I->seed&1023);float r=(q&1023)/1023.f,r2=(q>>10&1023)/1023.f;float wx=vn((wp-PC)*(1/2300.f));V c=mix(V(.88f,.97f,1.10f),V(1.06f,.98f,.90f),r2*.55f);s.a=c*(clp(l,.03f,.40f)*h.I->tone*(.50f+.42f*wx));if(M<M_X0+4&&M>=M_X0)s.a=s.a*.72f;
  bool side=fabsf(h.on.y)<.6f;float b=side?powf(r,6.f)*3.4f+.03f:powf(r2,40.f)*2.0f;V lc=r2<.66f?V(1.f,.60f,.26f):r2<.93f?V(.78f,.88f,1.f):V(.25f,.85f,.95f);s.e=lc*(b*E*PWR*(M>=M_X0&&M<M_X0+4?.18f:1.f));return true;}
 return false;}
inline float cityE(V p){float c=city01(p);return .02f+1.8f*c*c*c;}
// air: a shell some kilometres high
const float AIRH=5200;
static bool airRange(V o,V d,float T,float&a,float&b){V q=o-PC;float B=dot(q,d),C=dot(q,q)-(RP+AIRH)*(RP+AIRH),D=B*B-C;if(D<=0)return false;D=sqrtf(D);a=max(0.f,-B-D);b=min(T,-B+D);return b>a+1;}
static void shellAir(V p,float&den,V&col){float a=len(p-PC)-RP;den=.000020f*expf(-max(a,0.f)/1150.f);float su=clp(dot(nrm(p-PC),SUN)*1.6f+.35f);col=V(.050f,.105f,.235f)*(1.5f*su)+V(.006f,.012f,.026f);}
static V spaceAmb(V n,V P){float su=clp(dot(nrm(P-PC),SUN)*1.3f+.3f);float f=.5f+.5f*dot(n,nrm(P-PC));return mix(V(.004f,.005f,.008f),V(.012f,.017f,.030f),su)*(.4f+.6f*f);}
