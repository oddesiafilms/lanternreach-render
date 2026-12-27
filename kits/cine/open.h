#pragma once
#include "space_world.h"
// ================= the opening: the weapon planet with its gun loading, big ships on their way to it, then the chase bursts past and dives for the surface =================
enum{HERO,G1,G2,E4,E5,E6,NS};
static const ShipDef SDEF[NS]={{M_HERO,true,1.12f},{M_WING,true,1.12f},{M_WING,true,1.12f},{M_EN,false,1.18f},{M_EN,false,1.18f},{M_EN,false,1.18f}};
static const Shot SHT[]={{0,4.15f},{4.15f,7.9f}};const int NSH=2;inline int shotAt(float t){return t>=4.15f-1e-4f?1:0;}inline int curS(float t){return gShot>=0?gShot:shotAt(t);}
static vector<Sim>SM;static vector<CamT>CT;static V XC0,XF0,XR0,XU0,XV0,XC1,XF1,XR1,XU1,XV1;static const float TP[NS]={5.46f,5.68f,5.94f,6.36f,6.62f,6.92f};
static Pose pose(int i,float t){return poseOf(SM[i],t);}inline bool gone(int,float){return false;}inline bool hid(int,float t){return curS(t)==0;}inline float thr(int i,float t){return smf(SM[i].TH,t)*1.35f;}inline float gee(int,float){return 0;}
struct Big{int m,s;float sc;V p,v,h;float roll;};static vector<Big>BS; // a big ship: where it is at the start of its shot, how it moves
inline float chg(float t){return .55f+.45f*sst(0,7.5f,t);}
inline float pls(float s,float t){float x=s/2600.f-t*.62f;x-=floorf(x);return expf(-powf((x-.5f)/.13f,2.f));} // a wave of light that runs up the barrel
static void fleet(){ // every ship flies with the camera and a little faster, so all of them visibly pull away toward the planet
 auto add=[](int s,int m,float sc,V q,V w,float roll){V c=s?XC1:XC0,f=s?XF1:XF0,r=s?XR1:XR0,u=s?XU1:XU0,b=s?XV1:XV0;V p=c+r*q.x+u*q.y+f*q.z,v=r*w.x+u*w.y+f*w.z;BS.push_back({m,s,sc,p,v+b,nrm(v),roll});};
 add(0,M_BAT,2.3f,V(1650,700,-450),V(-190,-70,1250),-.12f);add(0,M_BAT,2.1f,V(-6100,-250,12500),V(560,-150,1050),.10f);
 for(int i=0;i<4;i++)add(0,M_X0+9,4.2f,V(-3300.f-i*1150,-2650.f+i*130,8600.f+i*2200),V(430,90,760),.04f);
 add(0,M_X0+10,3.4f,V(-10800,5200,22000),V(900,-420,1500),0);add(0,M_BAT,2.0f,V(13900,2500,31000),V(-1250,-330,1900),0);
 add(1,M_BAT,2.0f,V(1650,430,1200),V(-120,-80,560),-.10f);add(1,M_BAT,2.0f,V(-5300,-100,10800),V(330,-190,760),.06f);for(int i=0;i<3;i++)add(1,M_X0+9,4.0f,V(3500.f+i*500,-1300.f-i*150,7800.f+i*2100),V(-200,-130,620),0);add(1,M_X0+10,3.f,V(-7800,2100,18500),V(520,-330,950),0);}
static Pose bigP(const Big&b,float t){float q=t-SHT[b.s].a;Pose o;o.p=b.p+b.v*q;o.vel=b.v;V f=b.h,u=nrm(o.p-PC);V r=nrm(cross(u,f));u=cross(f,r);M3 R=rotAxis(f,b.roll);o.m={R*r,R*u,f};return o;}
static void frameOf(V c,V look,V up,V&f,V&r,V&u){f=nrm(look-c);r=nrm(cross(up,f));u=cross(f,r);}
static void sceneInit(){FLAT=true;gunFrame();SUN=nrm(V(-.88f,.20f,.30f));SUNC=V(2.5f,2.1f,1.75f);BPd=gAX;BPr=.155f;hazeSky=0;airFar=1e9;airSun=0;dustOn=0;vapOn=0;span(-1.2f,9.2f);makeTiles();
 V gu=nrm(V(0,1,0)-gAX*gAX.y),gr=nrm(cross(gu,gAX));
 auto ev=[](const char*n,float d){const char*e=getenv(n);return e?(float)atof(e):d;};
 XC0=gAX*-ev("D0",112000)+gu*ev("H0",42000)+gr*ev("S0",-26000);frameOf(XC0,XC0+nrm(nrm(gGO-XC0)*ev("K0",.58f)+gAX*(1-ev("K0",.58f)))*1e5f+gu*ev("L0",-9000)+gr*ev("M0",0),nrm(gu+gr*.10f),XF0,XR0,XU0);
 XC1=gAX*-ev("D1",46000)+gu*ev("H1",15000)+gr*ev("S1",-15500);frameOf(XC1,XC1+nrm(nrm(gGO-XC1)*ev("K1",.62f)+gAX*(1-ev("K1",.62f)))*1e5f+gu*ev("L1",-9000)+gr*ev("M1",0),nrm(gu-gr*.16f),XF1,XR1,XU1);
 XV0=XF0*2600.f+XR0*300.f+XU0*-200.f;XV1=XF1*880.f+XU1*-230.f;fleet();
 // the chase: they come from behind the lens and dive
 SM.resize(NS);static const V OF[NS]={V(-9,-6,0),V(24,9,0),V(-34,13,0),V(8,15,0),V(-21,-3,0),V(33,-9,0)};for(int i=0;i<NS;i++){float s1=i<3?190:215,s2=i<3?.25f:.22f;SM[i]=simulate(i,[=](float t){float q=t-TP[i];V c=XC1+XV1*(t-4.15f);float a=max(0.f,q);V o=OF[i];float w=i<3?1.f:1.25f;return c+XF1*(q<0?s1*q:s1*q/(1+s2*q))+XR1*(o.x+6.f*q*(i==1?1.5f:i==2?-1.5f:.4f)+jk(t,.75f,13*w,i*5+1)*sst(.05f,.8f,a))+XU1*(o.y-24.f*a*a/(1+.5f*a)+jk(t,.7f,9*w,i*5+2)*sst(.05f,.8f,a));},300,1500);}}
static void sceneMeshes(){worldMeshes();heroMesh(ME[M_HERO]);wingMesh(ME[M_WING]);wingBits(ME[M_WING]);enemyMesh(ME[M_EN],false);battleship(ME[M_BAT]);{Mesh&m=ME[M_BAT];for(size_t f=0;f<m.K.size();f++)if(m.K[f]!=3)m.C[f]=m.C[f]*V(.74f,.88f,1.10f);else if(m.C[f].z>2.f)m.C[f]=V(3.4f,1.15f,.42f);}cruiserMesh(ME[M_X0+8]);freighter(ME[M_X0+9]);liner(ME[M_X0+10]);}
static void sceneStatic(){for(auto&t:TL)addInst(SS,IS,t.I);addInst(SS,IS,gunI());addInst(SS,IS,pitI());addInst(SS,IS,{M_X0+7,{V(1,0,0),V(0,1,0),V(0,0,1)},PC,1,1});}
static void burst(int,int,float,float,float,float);
static void sceneShots(){burst(E4,HERO,6.02f,6.75f,.10f,7);burst(E5,G1,6.62f,7.05f,.11f,8);burst(E4,HERO,7.05f,7.6f,.10f,7);burst(E6,G2,6.95f,7.5f,.11f,9);burst(E5,HERO,7.35f,7.9f,.11f,8);}static void sceneBooms(){}
static void sceneDyn(float t){int s=curS(t);dyn(t,[&](float q){return Inst{M_FOC,mul(scl(gGM,GSC),rotAxis({0,0,1},.05f*q)),gGO+gAX*(old::FRS*GS*GSC),3,1};});
 for(auto&b:BS)if(b.s==s){dyn(t,[&](float q){Pose p=bigP(b,q);return Inst{b.m,scl(p.m,b.sc),p.p,(uint32_t)b.m*7,b.m==M_BAT?.55f:.8f};});}
 float Q=chg(t);for(int r=0;r<9;r++){float x=(-1250+r*340.f)*GSC;float I=Q*(.35f+1.2f*pls(x,t));for(int k=0;k<4;k++){float a=PI/4+k*PI/2,R=(r<6?1230:900)*GSC;LT.push_back({gGO+gAX*x+gGM.x*(cosf(a)*R)+gGM.y*(sinf(a)*R),CH*(4.6e4f*GSC*GSC*I),90*GSC});}}}
static bool sceneSurf(const Hit&h,Surf&s,float fp){int M=h.I->m;if(h.k==3&&(M==M_GUN||M==M_FOC||M==M_PIT)&&h.col.y>.9f){float z=h.op.z*GSC,hot=h.col.x;float q=M==M_PIT?.55f+.35f*pls(0,gT):chg(gT)*(.35f+1.6f*pls(M==M_FOC?6200.f:z,gT));V c=mix(CH,V(1.f,.42f,.20f),clp(q*.42f))*(q*4.4f*hot);s.a=V(.02f);s.e=c;s.sp=.03f;s.ro=.6f;return true;}
 if(M==M_BAT||M==M_X0+8||M==M_X0+9||M==M_X0+10){s.sp=.05f;s.ro=.45f;if(h.k==3){s.a=V(.02f);s.e=h.col*1.5f;return true;}if(M==M_BAT)return false;V p=h.op;float a=vn(p*(1/38.f)),b=vn(p*(1/7.f)+V(3,1,2)),c=vn(V(p.x*.09f,p.y*.09f,p.z*.004f)+V(8,2,1));s.a=h.col*V(.80f,.90f,1.06f)*((.62f+.55f*a)*(.82f+.36f*b)*(.78f+.40f*c));return true;}
 bool k=worldSurf(h,s,chg(gT));
 // close to the ground every block needs its own windows, and the fields their lines of lamps
 bool city=M>=M_CITY&&M<M_HERO,pl=M>=M_X0&&M<M_X0+4;if(k&&h.k!=3&&(city||pl)){float ks=len(h.I->r.x);V p=h.op*ks;float E=cityE(h.p);bool side=fabsf(h.on.y)<.6f;uint32_t bq=hsh(int(h.col.x*40000),int(h.col.z*40000),h.I->seed&1023);if(city&&side){float bl=.10f+3.2f*powf((bq&1023)/1023.f,4.f);float pr=clp((.034f+E*.115f)*bl,0,.42f);float lv=max(0.f,log2f(max(1e-3f,fp*.9f/13.f)));int l0=floorf(lv);float fr=lv-l0;fr=sst(.3f,.7f,fr);V e;for(int q=0;q<2;q++){float wt=q?fr:1-fr;if(wt<=0)continue;float m=powf(2.f,l0+q),cs=13.f*m,ch=16.f*m;float uu=(fabsf(h.on.x)>fabsf(h.on.z)?p.z:p.x)/cs+.31f,vv=p.y/ch;int iu=floorf(uu),iv=floorf(vv);float pq=pr/(1+.35f*(l0+q));if(h01(iu,iv+(bq&4095),7+l0+q)>=pq)continue;if(m<1.5f&&!(uu-iu>.18f&&uu-iu<.82f&&vv-iv>.25f&&vv-iv<.80f))continue;float hq=h01(iu,iv,bq&511);V c=hq<.62f?V(1.f,.60f,.27f):hq<.92f?V(.78f,.90f,1.f):V(.28f,.88f,.95f);e+=c*(wt*(.6f+2.8f*powf(h01(iv,iu,bq&127),2.f))*2.6f);}s.e=e;}
  else if(city)s.e=s.e*.25f;else{float g=pl?96.f:80.f;float ax=p.x/g,az=p.z/g;float fx=fabsf(ax-roundf(ax))*g,fz=fabsf(az-roundf(az))*g;float w=max(2.2f,fp*.6f);float dt=24;float px=p.x/dt,pz=p.z/dt;float ex=fabsf(px-roundf(px))*dt,ez=fabsf(pz-roundf(pz))*dt;float l=0;if(fz<w&&ex<w&&h01(int(roundf(az)),h.I->seed&255,3)<.35f)l=1;if(fx<w&&ez<w&&h01(int(roundf(ax)),h.I->seed&255,4)<.35f)l=1;V c=h01(int(roundf(ax)),int(roundf(az)),h.I->seed&63)<.6f?V(1.f,.62f,.28f):V(.7f,.88f,1.f);s.e=s.e*.3f+c*(l*3.2f*min(1.f,2.2f*2.2f/(w*w)*2.5f)*(.45f+E));}if(true){s.a=s.a*V(.52f,.58f,.68f);return true;}}if(k&&(M<M_HERO||M>=M_X0)){s.e=s.e*(curS(gT)?.42f:.62f);s.a=s.a*V(.84f,.92f,1.04f);}return k;}
static void sceneOverlay(float t,const Cam&K,V X,V Y,V Z,Spl S){int s=curS(t);(void)Y;float Q=chg(t);
 // the light in the gun shines in the thin air round it; it gathers in front of the mouth
 V mu=gGO+gAX*(old::FRS*GS*GSC);float f=Q*(.55f+.9f*pls(6200.f,t));float fl=.93f+.07f*n1(t*17,3);S(mu,mu,900,900,CH*(.75f*f*fl),CH*(.75f*f*fl));S(mu,mu,360,360,V(1.9f,.95f,.55f)*(.9f*f*fl),V(1.9f,.95f,.55f)*(.9f*f*fl));S(mu,mu,3600,3600,CH*(.09f*f),CH*(.09f*f));S(gGO,gGO,8200,8200,CH*(.055f*Q),CH*(.055f*Q));S(gGO-gAX*1500.f,mu,1500,900,CH*(.05f*f),CH*(.09f*f));
 // sparks of light pulled in from all sides
 for(int i=0;i<150;i++){Rng g(i*53+11);float pe=g.r(.9f,1.7f),q=t/pe+g.u();q-=floorf(q);V d=nrm(V(g.r(-1,1),g.r(-1,1),g.r(-1,1))+gAX*.45f);float R=g.r(4200,8200);auto at=[&](float x){float k=1-x*x;return mu+rotAxis(gAX,1.5f*x*x)*d*(R*k+250);};float k=sst(0,.25f,q)*(1-sst(.94f,1,q));S(at(max(0.f,q-.035f)),at(q),22,44,CH*(.25f*k*Q),V(2.2f,.85f,.42f)*(.85f*k*Q));}
 // engines and running lights of the big ships
 for(auto&b:BS)if(b.s==s){Pose p=bigP(b,t);auto glow=[&](V o,float r,V c,float len){V a=p.p+(p.m*o)*b.sc;float fc=sst(-.05f,.7f,dot(nrm(K.p-a),-p.m.z));float R=r*b.sc,ds=len>0?1:1;(void)ds;S(a,a-p.m.z*(len*b.sc),R*.8f,R*.25f,c*.55f,c*.03f);S(a,a,R*1.5f,R*1.5f,c*(.40f*fc+.05f),c*(.40f*fc+.05f));S(a,a,R*4.5f,R*4.5f,c*(.05f*fc),c*(.05f*fc));};
  const V rd(1.9f,.42f,.14f),bl(.55f,.95f,2.0f);if(b.m==M_X0+8)for(int i=-1;i<=1;i++)for(int j=0;j<2;j++)glow(V(i*56.f,j*50-25.f,-738),17,rd,85);else if(b.m==M_BAT){for(int i=-1;i<=1;i++)glow(V(i*46.f,-8,-706),15,rd,105);for(int i=-1;i<=1;i+=2)glow(V(i*158.f,-16,-696),12,rd,80);}else if(b.m==M_X0+9)for(int i=-1;i<=1;i+=2)glow(V(i*8.f,0,-133),6,bl,38);else glow(V(0,0,-311),9,bl,55);}
 (void)X;(void)Z;}
inline float shipKey(V){return 1.05f;}static V ambAt(V n,V,V P,bool sk){V a=spaceAmb(n,P);float h=len(P-PC)-RP;if(h>6000){float b=.5f-.5f*dot(n,nrm(P-PC));a+=V(.010f,.013f,.020f)*(sk?1.f:.5f+b);}return a;}
static void airAt(V p,float&d,V&c){shellAir(p,d,c);}
static float winK(const Hit&){return 1;}inline float emK(V p){return len(p-PC)>RP+6000?1.f:cityE(p);}inline V sceneGrade(V c){return c*sst(.05f,1.25f,gT);}
static CamT mkCam(int s){CUP=true;if(s==0){CUPV=XU0;return craft([=](float t){return XC0+XV0*t;},[=](float t,V){return nrm(XF0+XR0*(.010f*(t-2))+XU0*(-.012f*(t-2)));},{},{4,1,1,0},0,0);}
 CUPV=XU1;return craft([=](float t){return XC1+XV1*(t-4.15f);},[=](float t,V){float k=sst(5.5f,7.9f,t);return nrm(XF1+XU1*(-.10f*k)+XR1*(.015f*(t-6)));},{},{4,1,1,0},4.15f,0);}
static Cam camera(float t){static bool ok=false;if(!ok){
#pragma omp critical(cams)
 if(!ok){CT.resize(NSH);for(int k=0;k<NSH;k++)CT[k]=mkCam(k);ok=true;}}
 int s=curS(t);float u=clp((t-SHT[s].a)/(SHT[s].b-SHT[s].a));Cam c=camOf(CT[s],t,s?mix(62.f,58.f,u):mix(64.f,60.f,u),.30f,s+31);float sh=0;if(s==1)for(int i=0;i<NS;i++){float e=t-TP[i];sh+=(i%3?.6f:1.f)*(e<0?expf(e*9):expf(-e*4.5f));}
 V d=nrm(c.look-c.p),r=nrm(cross(c.up,d)),y=cross(d,r);d=nrm(d+r*(.0055f*sh*n1(t*19,3))+y*(.0060f*sh*n1(t*22,5)));c.look=c.p+d*100;return c;}
