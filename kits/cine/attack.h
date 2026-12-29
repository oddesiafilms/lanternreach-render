#pragma once
#include "gunparts.h"
// ================= the attack: over the roofs, up the avenue of guns, over the edge, down into the well and into the gun =================
#ifndef OUTS
enum{HERO,G1,E2,E3,LD,NS};
static const ShipDef SDEF[NS]={{M_HERO,true,.78f},{M_WING,true,.78f},{M_EN,false,.82f},{M_EN,false,.82f},{M_LEAD,false,1.15f}};
static const Shot SHT[]={{84,88.98f},{88.98f,92.98f},{92.98f,101.0f},{101.0f,103.76f},{103.76f,113.39f},{113.39f,119.32f},{119.32f,122.97f}};
const int NSH=7;inline int shotAt(float t){int k=0;for(int i=0;i<NSH;i++)if(t>=SHT[i].a-1e-4f)k=i;return k;}inline int curS(float t){return gShot>=0?gShot:shotAt(t);}
#endif
const float PR=2619,PO=3078,PF=-1161,AVW=122,AVF=-30,AX=-290,PR3=2190;
inline V upAt(V p){return nrm(p-PC);}inline V sideAt(V p){return chart(unchart(p)).m.x;}
inline float TH(float r){return r<4000?175.f:r<5100?120.f:r<6600?62.f:0.f;} // the stepped fortress
static V gAX,gGO;static M3 gGM; // the gun: direction, origin, frame (world)
const float PORT=-1251;static V gPORT;static Rail RL;
#ifndef OUTS
static Odo OD;static vector<Sim>SM;static vector<CamT>CT;static float SRIM,SPORT;
const float TRIM=108.2f,TPORT=122.97f,TK=102.16f,TE2=102.62f;static float TE3=118.16f;
#endif
// ---- turrets
struct Tur{V p;float dead=1e9;};static vector<Tur>TU;const float TSC=.17f;static int KT=0;static vector<V>PY;
static V tuPiv(int i){Fr f=chart(TU[i].p);return f.o+f.m.y*(150*TSC);}
#ifndef OUTS
// ---- who flies where
inline float ox(float t){float a=1-sst(105.2f,107.2f,t)+.55f*sst(109.5f,111,t);float w=t<94?mix(30.f,46.f,sst(90,95,t)):46.f;if(t>108)w=20;return a*(jk(t,.52f,w,1)+jk(t,1.15f,9,2));}
inline float oy(float t){float a=1-sst(105.0f,106.6f,t)+.5f*sst(109.5f,111,t);return a*(jk(t,.47f,16,3)+jk(t,1.05f,5,4));}
inline V rail(float t,float lag,float r,float u,float k=1){float s=OD(t-lag);return RL.off(s,ox(t-lag)*k+r,oy(t-lag)*k+u);}
static V routeA(int i,float t){
 switch(i){
 case HERO:return rail(t,0,0,0);
 case G1:{float a=sst(98.6f,101.2f,t),b=sst(102.3f,104.5f,t);return rail(t,mix(-.55f,.10f,a)-.9f*b,mix(150.f,96.f,a)+40*b,mix(150.f,118.f,a)+560*b*b,.3f);}
 case E2:{float d=sst(88.6f,91.2f,t);static const Crv L{{84,90,92,96,100,103,110},{.62f,.50f,.36f,.30f,.34f,.36f,.36f}};return rail(t,L(t),-24+(1-d)*-60+jk(t,.75f,9,11),14+(1-d)*95+jk(t,.8f,6,12),.85f);}
 case E3:{float d=sst(88.9f,91.6f,t);static const Crv L{{84,90,93,97,102,106,109,112,115,120},{.9f,.74f,.56f,.50f,.46f,.44f,.38f,.33f,.31f,.31f}};float g=max(0.f,t-116.15f);return rail(t,L(t),26+(1-d)*90+jk(t,.7f,9,13)*(1-sst(114,116,t))+5.2f*g*g,20+(1-d)*120+jk(t,.72f,6,14)*(1-sst(114,116,t)),.8f);}
 default:{float d=sst(89.3f,92.3f,t);static const Crv L{{84,90,93,98,103,107,110,113,116,119,123},{1.3f,1.05f,.86f,.78f,.72f,.70f,.62f,.50f,.40f,.36f,.44f}};return rail(t,L(t),(1-d)*30+jk(t,.6f,10,15),32+(1-d)*160-14*sst(108,111,t)+jk(t,.62f,6,16),.7f);}}}
static Pose pose(int i,float t){Pose o=poseOf(SM[i],t);if(i==E3&&t>TE3-.7f){float w=sst(TE3-.62f,TE3-.2f,t);V up=upAt(o.p),f=nrm(o.vel),r=cross(up,f);(void)r;V in=nrm(chart(V(-290,0,-1500)).o-o.p);in=nrm(in-f*dot(in,f));V U=nrm(mix(o.m.y,nrm(in*1.f+up*.25f),w)),F=nrm(o.m.z+in*(.42f*w+.05f*sinf(t*46)*w));V R=nrm(cross(U,F));o.m={R,cross(F,R),F};}return o;}
static float tE2=TE2;
inline bool gone(int i,float t){return (i==E2&&t>=tE2)||(i==E3&&t>=TE3);}
inline bool hid(int i,float t){return gone(i,t)||(i==G1&&(t<94.5f||t>106.5f))||(i>=E2&&t<88.3f);}
inline float thr(int i,float t){float k=smf(SM[i].TH,t);if(i==E3&&t>TE3-.6f)k*=1.7f;return k;}inline float gee(int i,float t){return smf(SM[i].G,t);}
#endif
// ---- charge of the gun: a pulse that runs from the breech to the mouth, quicker and hotter toward the end
static float gDead=1e9; // when the gun dies
inline float chQ(float t){float k=mix(.55f,1.25f,sst(84,122,t));if(t>gDead)k*=max(.05f,expf(-(t-gDead)*1.1f))*(.55f+.45f*n1(t*19,4));return k;}
inline float pulse(float s,float t){float per=mix(1.55f,.775f,sst(100,118,t));float x=(t-85.39f)/per-s/1900.f;x-=floorf(x);return (x<.08f?x/.08f:expf(-(x-.08f)*4.6f));}
const V CH(1.f,.150f,.040f);
static void worldInit(){Fr f=chart(V(0,162,0));gGO=f.o;gAX=old::aimDir();V x=nrm(cross(f.m.y,gAX));gGM={x,cross(gAX,x),gAX};gPORT=gGO+gAX*PORT;BPd=gAX;BPr=.165f;SUN=nrm(V(-.80f,.24f,.42f));SUNC=V(1.55f,1.22f,.96f);LMAX=190;WSF=1700;hazeSky=1.15f;}
#ifndef OUTS
static void sceneInit(){worldInit();SIMV0=true;GLR=.72f;span(82.4f,124.4f);
 V pp=unchart(gPORT);auto ax=[&](float d){return unchart(gPORT+gAX*d);};
 vector<V>c={{-520,170,-19800},{-600,160,-18800},{-480,150,-17800},{-340,150,-16900},{-420,146,-16000},{-570,140,-15100},{-500,136,-14200},{-330,132,-13300},{-240,126,-12400},{-360,120,-11500},{-440,112,-10700},{-330,102,-9800},{-215,92,-9000},{-330,84,-8200},{-275,76,-7400},{AX,68,-6600},{AX,58,-5600},{AX,64,-4600},{AX,82,-3850},{AX,165,-3440},{AX,296,-3170},{AX,344,-2930},{AX,342,-2700},{AX,250,-2480},{AX,0,-2215},{AX,-330,-1930},{AX,-630,-1650}};
 const float cy[]={-795,-850,-878,-882,-868,-850,-820,-775};const V C(-712,0,-1430);for(int k=0;k<8;k++){float a=k*PI/4;c.push_back(V(C.x+422*cosf(a),cy[k],C.z+422*sinf(a)));}
 V q=ax(-420);c.push_back(q);c.push_back(ax(-200));c.push_back(pp);c.push_back(ax(260));c.push_back(ax(700));
 RL.make(c);auto near=[&](V p,float a){float b=1e9,s0=0;for(float s=a;s<RL.S;s+=2){float d=len(RL.at(s)-p);if(d<b){b=d;s0=s;}}return s0;};SRIM=near({AX,344,-2880},0);SPORT=near(pp,SRIM+2500);float v2=(SPORT-SRIM)/(TPORT-TRIM);
 fprintf(stderr,"line %.0f m, edge at %.0f, port at %.0f, speed in the well %.0f\n",RL.S,SRIM,SPORT,v2);OD.make(80,126,Crv{{80,97,101,104.5f,107,109.5f,121,126},{600,570,505,435,385,v2,v2,v2}},SRIM,TRIM);for(int k=0;k<3;k++){float e=(SPORT-OD(TPORT))/(TPORT-109);v2+=e;OD.make(80,126,Crv{{80,97,101,104.5f,107,109.5f,121,126},{600,570,505,435,385,v2,v2,v2}},SRIM,TRIM);}
 SM.resize(NS);
#pragma omp parallel for
 for(int i=0;i<NS;i++)SM[i]=simulate(i,[=](float t){return routeA(i,t);},i==HERO?300:285);
 // pylons along the turn
 {const float T[7]={113.2f,114.3f,115.4f,116.5f,117.87f,119.0f,120.6f},R[7]={-84,86,-84,90,62,-86,84};for(int k=0;k<7;k++){V p=RL.off(OD(T[k]),R[k],0);for(int it=0;it<40&&k!=4;it++){float b=1e9;V bq;for(float s=SRIM;s<RL.S;s+=4){V q=RL.at(s);if(q.y>-190)continue;float d=hypotf(q.x-p.x,q.z-p.z);if(d<b){b=d;bq=q;}}if(b>66)break;p.x+=(p.x-bq.x)*.1f;p.z+=(p.z-bq.z)*.1f;}PY.push_back(p);fprintf(stderr,"pylon %d %.0f %.0f\n",k,p.x,p.z);}}
 // where the last jet cannot hold the turn any more, he meets one
 for(float t=116.4f;t<119.5f;t+=.004f){V a=unchart(poseOf(SM[E3],t).p);if(hypotf(a.x-PY[4].x,a.z-PY[4].z)<21.5f){TE3=t;break;}}fprintf(stderr,"E3 meets the pylon at %.2f\n",TE3);
 DT.push_back({E2,tE2,.30f,V(0,16,0),1.f,false,{},{},{},1});{V a=unchart(poseOf(SM[E3],TE3).p);V in=chart(a).o-chart(V(PY[4].x,a.y,PY[4].z)).o;DT.push_back({E3,TE3,.36f,nrm(in)*70.f+V(0,16,0),1.15f,true,{},{},{},.8f});}
 TU.clear();for(float z:{-6350.f,-5700.f,-5080.f,-4470.f,-3860.f})for(int s=-1;s<=1;s+=2){float zz=z+(s>0?270:0);V p(AX+s*(AVW+22),0,zz);p.y=TH(hypotf(p.x,p.z))+6;TU.push_back({p});}
 KT=4;TU[KT].p=V(AX-AVW-6,TH(5250)+10,-5250);TU[KT].dead=TK;for(int k=0;k<7;k++){float a=PI+(k-3)*.17f+.185f;TU.push_back({V(sinf(a)*2850,262,cosf(a)*2850)});}}
#endif
// ================= what is there =================
static void scaleM(Mesh&m,float s){for(auto&p:m.P)p=p*s;}
static void portMesh(Mesh&m){old::GunB G{m,Rng(4242)};Rng&g=G.g;auto P=[&](float a,float r,float s){return V(cosf(a)*r,sinf(a)*r,s);};
 m.cyl({0,0,PORT-10},{0,0,PORT+130},140,196,72,G.col(.8f),2,false);m.cyl({0,0,PORT+20},{0,0,PORT-12},116,112,72,G.col(.35f),2,false);for(int i=0;i<72;i++){float a=2*PI*i/72,b=2*PI*(i+1)/72;m.quad(P(a,112,PORT-12),P(b,112,PORT-12),P(b,140,PORT-10),P(a,140,PORT-10),G.col(.6f),2);}
 const float TL=PORT+1000;for(int k=0;k<34;k++){float s0=PORT+k*30,s1=s0+30;for(int i=0;i<48;i++){float a=2*PI*i/48,b=2*PI*(i+1)/48;m.quad(P(a,112,s0),P(b,112,s0),P(b,112,s1),P(a,112,s1),G.col(.22f+.25f*h01(i/2,k,3)),2);}
  for(int i=0;i<16;i++){float a=2*PI*(i+.5f)/16;V d=P(a,1,0),u(-d.y,d.x,0);V q[8];for(int e=0;e<8;e++){bool x=(e&3)==1||(e&3)==2,y=(e&3)>=2,z=e>=4;q[e]=d*(y?113.f:(k%4?104.f:97.f))+u*(x?5.f:-5.f)+V(0,0,z?s0+(k%4?7:12):s0);}m.hexa(q,G.col(.8f),2,true);}
  if(k%3==0)for(int i=0;i<48;i++){float a=2*PI*(i+.10f)/48,b=2*PI*(i+.90f)/48;m.quad(P(a,110.5f,s0+17),P(b,110.5f,s0+17),P(b,110.5f,s0+20),P(a,110.5f,s0+20),V(1,1,1),3);}}
 for(int i=0;i<8;i++){float a=2*PI*i/8+.2f;V d=P(a,1,0);m.cyl(d*105.f+V(0,0,PORT),d*105.f+V(0,0,TL),3.4f,3.4f,10,G.col(.7f),8,false);}
 for(int q=0;q<5;q++)m.cyl({0,0,TL-300+q*60.f},{0,0,TL-240+q*60.f},112-q*15.f,97-q*15.f,60,G.col(.3f),2,false);m.cyl({0,0,TL},{0,0,TL+1},40,40,60,V(1.6f,1.6f,1.6f),3);
 for(int i=0;i<12;i++){float a=2*PI*(i+.5f)/12;V d=P(a,1,0),u(-d.y,d.x,0);V q[8];for(int k=0;k<8;k++){bool x=(k&3)==1||(k&3)==2,y=(k&3)>=2,z=k>=4;q[k]=d*((z?205.f:178.f)+(y?20:-26))+u*((x?1:-1)*(z?30.f:15.f))+V(0,0,z?PORT+150:PORT-64);}m.hexa(q,G.col(1.05f),2,true);V c=d*151.f+V(0,0,PORT-60);m.box(c,{3,3,8},V(1,1,1),3,true);for(int e=0;e<16;e++){float z=g.r(1.5,9);m.box(d*(g.r(176,206))+u*g.r(-14,14)+V(0,0,g.r(PORT-50,PORT+140)),{z*g.r(.4f,1),z*g.r(.4f,1),z},G.col(g.r(.6f,1.3f)),2,true);}}
 for(int i=0;i<260;i++){float a=g.r(0,2*PI),s=g.r(PORT-4,PORT+126),r=mix(140.f,196.f,(s-PORT)/130),e=1.2f+8*powf(g.u(),2.3f);m.box(P(a,r,s),{e*g.r(.4f,1),e*g.r(.4f,1),e*g.r(.5f,1.6f)},G.col(g.r(.6f,1.3f)),2,true);}}
static void pylonMesh(Mesh&m){Rng g(808);const float H=930;auto&lp=LP[M_X0+7];for(int e=0;e<4;e++){float x=(e&1?1:-1)*13.f,z=(e&2?1:-1)*13.f;m.box({x,H/2,z},{3.2f,H/2,3.2f},metal(g,.09,.13),2);}
 for(float y=6;y<H;y+=31){m.box({0,y,0},{17,1.8f,17},metal(g,.08,.13),2,true);for(int s=0;s<4;s++){V a=s==0?V(-13,y,-15):s==1?V(-13,y,15):s==2?V(-15,y,-13):V(15,y,-13),b=s==0?V(13,y+31,-15):s==1?V(13,y+31,15):s==2?V(-15,y+31,13):V(15,y+31,13);m.cyl(a,b,.9f,.9f,8,metal(g,.10,.15),8,false);}
  if(g.u()<.75f){float h=g.r(7,14),w=g.r(6,12);m.box({g.r(-2,2),y+15,g.r(-2,2)},{w,h,w*g.r(.7,1.2)},metal(g,.07,.14),g.u()<.5?1:2,true);}for(int i=0;i<9;i++){float q=g.r(.6,3);int f=g.i(4);V c=f<2?V(g.r(-14,14),y+g.r(2,28),f?15.5f:-15.5f):V(f==2?15.5f:-15.5f,y+g.r(2,28),g.r(-14,14));m.box(c,{q*g.r(.4f,1),q*g.r(.4f,1.6f),q*g.r(.4f,1)},metal(g,.08,.2),2,true);}
  if(int(y/31)%3==1){V c=int(y/31)%2?AM_:CW_;for(int s=-1;s<=1;s+=2){m.box({s*16.8f,y+15,0},{.3f,12,.6f},c*6.f,3,true);m.box({0,y+15,s*16.8f},{.6f,12,.3f},c*6.f,3,true);lp.push_back({{s*24.f,y+15,0},c*420.f,5});lp.push_back({{0,y+15,s*24.f},c*420.f,5});}}
  for(int s=0;s<4;s++)if(int(y/31)%2)m.box({(s&1?1:-1)*17.f,y,(s&2?1:-1)*17.f},{.7f,.7f,.7f},RD_*8.f,3,true);}}
#ifdef OUTS
static void outMeshes();
#endif
// real towers close to the flight lane: they rush past and give the eye its speed
static vector<V>WY;static Cam camera(float);
static bool freeW(float x,float z,float hw,float h){for(auto&p:WY)if(p.y<h+12&&fabsf(p.x-x)<hw+11&&fabsf(p.z-z)<hw+13)return false;return true;}
#ifndef OUTS
static void WAYS(){int g=gShot;gShot=-1;for(float t=84.f;t<122.9f;t+=.02f){WY.push_back(unchart(camera(t).p));for(int i=0;i<NS;i++)if(!hid(i,t))WY.push_back(unchart(pose(i,t).p));}gShot=g;}
#else
static void WAYS(){}
#endif
static void lane(const Rail&L,float z0,float z1,float gnd,float off){Rng g(4711);for(int e=-1;e<=1;e+=2)for(float s=g.r(0,60);s<L.S;s+=g.r(60,140)){V p=L.at(s);if(p.z<z0||p.z>z1)continue;int m=M_X0+4+g.i(4);float R=1,H=1;for(auto&q:ME[m].P){R=max(R,max(fabsf(q.x),fabsf(q.z)));H=max(H,q.y);}float hw=g.r(10,21),h=p.y-gnd+(g.u()<.45f?g.r(-34,-14):g.r(25,150));if(h<45)continue;V o=L.off(s,e*(off+hw+g.r(0,26)),0);Inst I=place(m,V(o.x,gnd-1,o.z),g.i(4)*PI/2+g.r(-.1f,.1f),(uint32_t)g.i(9999),.62f);I.r={I.r.x*(hw/R),I.r.y*(h/H),I.r.z*(hw/R)};if(freeW(o.x,o.z,hw,h))addInst(SS,IS,I);}}
static void sceneMeshes(){pylonMesh(ME[M_X0+7]);for(int i=0;i<16;i++)bay(i);for(int i=0;i<4;i++)rib(i);rails();for(int i=0;i<6;i++)floorTile(i);for(int i=0;i<5;i++)girder(i);for(int i=0;i<17;i++)cityTile(ME[M_CITY+i],i);heroMesh(ME[M_HERO]);wingMesh(ME[M_WING]);enemyMesh(ME[M_EN],false);enemyMesh(ME[M_LEAD],true);
 for(int i=0;i<6;i++){Mesh&m=ME[M_DEB+i];Rng q(i+90);if(i<4)m.loft({{-1,0,0,q.r(.1,.5),q.r(.1,.4),2.5},{-.2,q.r(-.2,.2),0,q.r(.4,1),q.r(.2,.6),2.2},{.6,q.r(-.3,.3),0,q.r(.3,.8),q.r(.1,.5),2.4},{1.1,0,0,.1,.1,2}},7,V(.035),8);else{V p[8];for(int k=0;k<8;k++){int x=(k&3)==1||(k&3)==2,y=(k&3)>=2;p[k]=V(k<4?-1.9f:2.3f,y?.10f:-.10f,(x?1:-1)*(k<4?1.25f:.28f)+(k<4?0.f:-.7f));}m.hexa(p,V(.024,.024,.028),6,true);for(int k=0;k<7;k++)m.box({-1.9f-q.r(0,.6f),q.r(-.15f,.15f),q.r(-1.1f,1.1f)},{q.r(.2f,.7f),q.r(.03f,.12f),q.r(.05f,.3f)},V(.05),8,true);}}
 {Mesh&m=ME[M_GUN];old::gunOuter(m);old::gunParts(m);old::focusArms(m);old::shorten(m);old::canBreech(m);scaleM(m,GS);portMesh(m);}

 old::focusRing(ME[M_FOC]);scaleM(ME[M_FOC],GS);old::gunPit(ME[M_PIT]);scaleM(ME[M_PIT],GS);
 {Mesh&m=ME[M_PIT];Rng g(31337);auto P=[&](float a,float r,float y){return V(sinf(a)*r,PF+y,cosf(a)*r);};for(int k=0;k<16;k++){float a=2*PI*(k+.3f)/16;V d=P(a,1,-PF),u(d.z,0,-d.x);for(float r=260;r<2120;r+=62){float h=g.r(46,64),w=g.r(17,24);V q[8];for(int e=0;e<8;e++){bool x=(e&3)==1||(e&3)==2,y=(e&3)>=2,z=e>=4;q[e]=V(0,PF,0)+d*(z?r+60:r)+u*(x?w:-w)+V(0,y?h:0,0);}m.hexa(q,metal(g,.07,.12),2,true);for(int s=-1;s<=1;s+=2)m.box(V(0,PF+66,0)+d*(r+30)+u*(s*w),{1.6f,1.2f,1.6f},(k&1?AM_:CW_)*6.f,3,true);}
   for(int s=-1;s<=1;s+=2)m.cyl(V(0,PF+68,0)+d*260.f+u*(s*14.f),V(0,PF+68,0)+d*2120.f+u*(s*14.f),1.5f,1.5f,8,(k%4==1?V(1,.42f,.13f)*2.0f:k%4==3?V(.55f,.72f,.88f)*1.1f:V(.02f,.02f,.02f)),3,false);}
  for(int w=0;w<5;w++){float r=520+w*380.f;const int N=220;for(int i=0;i<N;i++){float a=2*PI*i/N,b=2*PI*(i+1)/N;V q[8];for(int e=0;e<8;e++){bool x=(e&3)==1||(e&3)==2,y=(e&3)>=2,z=e>=4;q[e]=P(x?b:a,z?r+26:r-26,y?74:0);}m.hexa(q,metal(g,.06,.11),i%5?2:1,true);for(int s=-1;s<=1;s+=2){V l[8];for(int e=0;e<8;e++){bool x=(e&3)==1||(e&3)==2,y=(e&3)>=2,z=e>=4;l[e]=P(x?b-.0015f:a+.0015f,r+s*24.f+(z?1.4f:-1.4f),y?76.4f:74);}if(h01(i/4,w,s+5)<.72f)m.hexa(l,V(1,.36f,.10f)*(w&1?1.6f:.9f),3,true);}}}}
 old::turBaseMesh(ME[M_TB]);scaleM(ME[M_TB],TSC);old::turGunMesh(ME[M_TG]);scaleM(ME[M_TG],TSC);
 for(int i=0;i<4;i++)plateTile(ME[M_X0+i],i);for(int i=0;i<3;i++){tower(ME[M_X0+4+i],i==2?3:i);scaleM(ME[M_X0+4+i],i==0?.30f:i==1?.36f:.26f);}
#ifdef OUTS
 outMeshes();
#endif
}
static Inst polar(int m,float a,float r,float y,bool out,uint32_t seed,float tone,float sz=1){float Y=out?atan2f(-cosf(a),sinf(a)):atan2f(cosf(a),-sinf(a));return place(m,V(sinf(a)*r,y,cosf(a)*r),Y,seed,tone,sz);}
static void sceneStatic(){WAYS();lane(RL,-1e6f,-7000,0,38);auto inAv=[&](V p,float m){return p.z<0&&fabsf(p.x-AX)<AVW+m;};int k=0;
#ifndef OUTS
 addInst(SS,IS,{M_GUN,gGM,gGO,1,1});
#endif
addInst(SS,IS,{M_PIT,chart(V(0,0,0)).m,chart(V(0,0,0)).o,2,.8f});
 // terraces: facades, rooftops, spires
 const float RF[3]={6600,5100,4000},HT[3]={62,120,175};
 for(int q=0;q<3;q++){int n=int(2*PI*RF[q]/60);for(int i=0;i<n;i++){float a=2*PI*(i+.5f)/n;V p(sinf(a)*RF[q],0,cosf(a)*RF[q]);if(inAv(p,34))continue;uint32_t s=hsh(i,q,3);addInst(SS,IS,polar(M_BAY+s%16,a,RF[q],HT[q],true,s,.8f+.4f*h01(i,q,4),1.01f*2*PI*RF[q]/n/62*1.03f));if(i%2==0)addInst(SS,IS,polar(M_RIB+s/16%4,a+PI/n,RF[q],HT[q],true,s,1));addInst(SS,IS,polar(M_RAIL,a,RF[q],HT[q]+(q==2?60:50),true,s,1,1.01f));}
  float r1=q==0?6600:RF[q],r0=q==2?PO:RF[q+1];for(float r=r1-52;r>r0+20;r-=100){int m=int(2*PI*r/100);for(int i=0;i<m;i++){float a=2*PI*(i+.5f*(int(r)&1))/m;V p(sinf(a)*r,0,cosf(a)*r);if(inAv(p,52+12))continue;uint32_t s=hsh(i,int(r),7);bool pl=h01(i/3,int(r)/300,5)<.36f;Inst I=polar(pl?M_X0+s%4:M_CITY+s%17,a,r,HT[q]+(pl?1:0),true,s,.42f+.30f*h01(i,int(r),6));if(!pl)I.r.y=I.r.y*(h01(i,int(r),8)<.25f?1.9f:1.1f);addInst(SS,IS,I);if(!inAv(p,170)&&h01(i,int(r),21)<.013f)addInst(SS,IS,polar(M_X0+4+s%3,a,r,HT[q],true,s,.8f));}}}
 // rows of tiles right behind the edge of the avenue, so that no gap shows
 for(float z=-6590;z<-3060;z+=60)for(int s=-1;s<=1;s+=2){float x=AX+s*AVW,r=hypotf(x,z);if(r>6590||r<PO)continue;float H=TH(r);uint32_t q=hsh(k,s,3);addInst(SS,IS,place(M_BAY+q%16,V(x,H,z),s>0?PI:0,q,.8f+.4f*h01(k,s,4),1.0f));addInst(SS,IS,place(M_RAIL,V(x,H+(H>100?0:30),z),s>0?PI:0,q,1));if((k+(s>0))%2==0)addInst(SS,IS,place(M_RIB+q/16%4,V(x,H,z+30),s>0?PI:0,q,1));
   for(int n=0;n<2;n++){V p(AX+s*(AVW+13+50+n*78),H-(n?1.5f:0),z);addInst(SS,IS,place(M_CITY+q/7%17,p,(q>>8)%4*PI/2,q,.46f,.62f));}k++;}
 for(float z=-6700;z<-3000;z+=62)addInst(SS,IS,place(M_FLR+hsh(int(z),9)%6,V(AX,AVF,z),0,1,1,1.0f));
 // walls that cross the avenue where a terrace steps up are left open; bridges span it instead
 {int id=0;for(float z:{-6150.f,-5480.f,-4180.f,-3560.f}){float H=TH(fabsf(z));addInst(SS,IS,place(M_BRG+id%3,V(AX,H+(H<100?66:H<150?52:58),z),(id&1?.12f:-.1f),id,1));id++;}for(float z:{-5900.f,-4350.f,-3700.f})addInst(SS,IS,place(M_BRG+3+id%2,V(AX,-16,z),.15f,id++,1));}
 // the flat city outside
 for(int i=-95;i<=95;i++)for(int j=-215;j<100;j++){V p(i*100+50,0,j*100+50);float r=hypotf(p.x,p.z);if(r<6600-40)continue;uint32_t s=hsh(i,j,5);Inst I=place(M_CITY+s%17,V(p.x,h01(i,j,4)*5,p.z),(s>>8)%4*PI/2,s,.42f+.30f*h01(i,j,1));float dn=fabsf(p.x-RL.at(clp((p.z+19800)*1.003f,0,RL.S)).x);I.r.y=I.r.y*(dn<220?.75f:h01(i,j,9)<.12f?2.2f:1.15f);addInst(SS,IS,I);if(r>6700&&dn>150&&h01(i,j,22)<(dn<900?(p.z<-7600?.085f:.018f):p.z<-7600?.03f:.006f)&&freeW(p.x,p.z,24,700))addInst(SS,IS,place(M_X0+4+s%3,V(p.x,0,p.z),(s>>8)%4*PI/2,s,.8f,1));}
 // the well: three tiers of the same walls as the canyon, rings of light, a floor full of machinery
 {const float R[3]={PR-2,2224,PR3},Y[3]={118,-292,-668};for(int q=0;q<3;q++){int n=int(2*PI*R[q]/60);for(int i=0;i<n;i++){float a=2*PI*(i+.5f)/n;uint32_t s=hsh(i,q,43);addInst(SS,IS,polar(M_BAY+s%16,a,R[q],Y[q],false,s,.8f+.4f*h01(i,q,44),2*PI*R[q]/n/62*1.02f));if(i%3==0)addInst(SS,IS,polar(M_RIB+s/16%4,a+PI/n,R[q],Y[q],false,s,1));addInst(SS,IS,polar(M_RAIL,a,R[q],Y[q],false,s,1,1.02f));}}
  for(float r=2130;r>200;r-=100){int m=int(2*PI*r/100);for(int i=0;i<m;i++){float a=2*PI*i/m;uint32_t s=hsh(i,int(r),47);Inst I=polar(M_CITY+s%17,a,r,PF+2,true,s,.5f+.3f*h01(i,int(r),48));I.r.y=I.r.y*(h01(i,int(r),49)<.2f?2.4f:1.3f);addInst(SS,IS,I);}}}
 for(auto&T:TU){Fr f=chart(T.p);addInst(SS,IS,{M_TB,f.m,f.o,9,1});}
 for(size_t k=0;k<PY.size();k++)addInst(SS,IS,place(M_X0+7,V(PY[k].x,PF,PY[k].z),k==4?.35f:k*.7f,k,1));
#ifndef OUTS
 // tall masts along the way down into the well: they rush past close to him
 {int n=0;const float T[]={108.9f,109.25f,109.6f,110.f,110.35f,110.7f,111.1f,111.5f,111.9f,112.3f,112.7f,113.7f,114.9f,116.f,119.5f,120.1f};for(float q:T){for(int e=0;e<2;e++){float r=(((n+e)&1)?1:-1)*(50.f+14*h01(n,3));V p=RL.off(OD(q),r,0);float top=min(p.y+70+90*h01(n,7),330.f);if(freeW(p.x,p.z,19,top)&&hypotf(p.x,p.z)<2600){Inst I=place(M_X0+7,V(p.x,PF,p.z),n*.6f,40+n,1);I.r.y=I.r.y*((top-PF)/930);addInst(SS,IS,I);fprintf(stderr,"mast at %.2f\n",q);break;}}n++;}}
#endif
 // lamps along the gun and in the vents
 }
static void worldDyn(float t){if(t<gDead){ float rt=.05f*(t-84);dyn(t,[&](float s){return Inst{M_FOC,mul(gGM,rotAxis({0,0,1},.05f*(s-84))),gGO+gAX*(old::FRS*GS),3,1};});(void)rt;}
 const float dk=t>gDead?expf(-(t-gDead)*3.f):1;
 // the charge lights up the steel around it
 float Q=chQ(t)*dk;for(int r=0;r<9;r++){float s=-1250+r*340.f;float I=Q*(.35f+1.1f*pulse(s,t));V c=gGO+gAX*s;if(r==0){LT.push_back({c-gAX*60.f,CH*(2.4e4f*I),60});continue;}float R=s<720?1230:900;for(int k=0;k<4;k++){float a=PI/4+k*PI/2;LT.push_back({c+gGM.x*(cosf(a)*R)+gGM.y*(sinf(a)*R),CH*(4.6e4f*I),90});}}
 for(int k=0;k<10;k++){float a=2*PI*(k+.5f)/10;LT.push_back({chart(V(sinf(a)*2150,-560,cosf(a)*2150)).o,V(1,.30f,.09f)*(1.0e4f),40});LT.push_back({chart(V(sinf(a)*1200,-960,cosf(a)*1200)).o,V(1,.22f,.06f)*(.9e4f),40});}}
#ifndef OUTS
static M3 tuAim(int i,float t){V o=tuPiv(i);float te=min(t,TU[i].dead)-.12f;V h=poseOf(SM[HERO],te).p;float d=len(h-o);V aim=nrm(h+poseOf(SM[HERO],te).vel*(d/950)-o);V up=upAt(o);float e=dot(aim,up);if(e<-.42f)aim=nrm(aim+up*(-.42f-e));V r=nrm(cross(up,aim));return{r,cross(aim,r),aim};}
static void tuFire(int i,float a,float b,float rate,float err){static Rng g(5150);for(float t=a;t<b;t+=rate*g.r(.85f,1.15f))for(int q=0;q<2;q++){float tq=t+q*rate*.5f;if(tq>TU[i].dead)continue;M3 m=tuAim(i,tq);V o=tuPiv(i)+m.x*((q?34:-34)*TSC)+m.z*(332*TSC);const float sp=980;V h=pose(HERO,tq).p;float d=len(h-o);V tg=pose(HERO,tq+d/sp).p+nrm(V(g.r(-1,1),g.r(-1,1),g.r(-1,1)))*(err*g.r(.6f,1.2f));V dir=nrm(tg-o);if(dot(dir,m.z)<.9f)dir=nrm(m.z*1.2f+dir);SH.push_back({-1-i,tq,dir*sp,o,false,1.5f,1.55f});}}
static void burst(int,int,float,float,float,float);
static void sceneShots(){
 burst(E2,HERO,91.4f,92.6f,.12f,9);burst(E2,HERO,93.6f,94.4f,.12f,8);burst(E3,HERO,95.0f,95.7f,.12f,9);burst(E2,HERO,96.6f,97.5f,.11f,8);burst(LD,HERO,98.4f,99.2f,.10f,9);burst(E2,HERO,99.6f,100.3f,.12f,8);burst(E2,HERO,101.0f,101.9f,.12f,9);burst(E3,HERO,104.4f,105.2f,.12f,9);burst(LD,HERO,106.0f,106.8f,.10f,9);burst(E3,HERO,109.6f,110.4f,.12f,9);burst(LD,HERO,111.2f,112.2f,.10f,9);burst(LD,HERO,113.9f,115.1f,.10f,8);burst(E3,HERO,115.3f,116.2f,.11f,8);burst(LD,HERO,117.0f,117.7f,.10f,8);burst(LD,HERO,119.9f,121.0f,.10f,8);burst(LD,HERO,121.6f,122.5f,.10f,8);
 burst(G1,HERO,1,1,1,1);
 auto near=[&](float zoff,float a,float b,float r){for(int i=0;i<(int)TU.size();i++){if(i>=10&&a<104)continue;}(void)zoff;(void)b;(void)r;};(void)near;
 // each turret opens up as he comes into its reach
 for(int i=0;i<(int)TU.size();i++){V p=TU[i].p;float ta=0;for(float t=88;t<112;t+=.05f){V h=unchart(pose(HERO,t).p);if(h.z>p.z-1050){ta=t;break;}}float a=max(ta+h01(i,3)*.5f,92.98f+.15f*(i%3)),b=ta+3.6f;if(i>=10){a=max(a,104.6f);b=108.6f;}tuFire(i,a,min(b,TU[i].dead),.30f+.08f*h01(i,5),i==KT?13:15);}
 // the wingman takes the turret
 {Rng g(99);for(float t=100.95f;t<102.05f;t+=.11f)for(int q=0;q<2;q++){Pose p=pose(G1,t+q*.05f);V tg=tuPiv(KT)+V(g.r(-9,9),g.r(-14,6),g.r(-9,9));V o=p.p+p.m.x*(q?1.1f:-1.1f)+p.m.z*6.f;SH.push_back({G1,t+q*.05f,nrm(tg-o)*1250.f,o,true,1.4f});}}}
static void sceneBooms(){V p=tuPiv(KT);V u=upAt(p);boom(TK,30,p-u*8.f,u*26.f+V(8,0,16),1.f);boom(TK+.10f,46,p+u*10.f,u*46.f+V(14,0,30),1.25f);boom(TK+.34f,36,p+V(20,6,22),u*30.f+V(40,0,50),1.2f);boom(TK+.62f,38,p-V(12,10,-26),u*34.f+V(6,0,20),1.2f);}
static void sceneDyn(float t){for(int i=0;i<(int)TU.size();i++){if(t>TU[i].dead+.05f)continue;dyn(t,[&](float s){return Inst{M_TG,tuAim(i,s),tuPiv(i),(uint32_t)i,1};});}
 // pieces of the broken turret
 if(t>TK+.04f&&t<TK+4)for(int i=0;i<46;i++){Rng g(i*53+9);V d=nrm(V(g.r(-1,1),g.r(.1f,1.6f),g.r(-1,1)));float sp=g.r(25,110),sz=i<8?g.r(2.5f,5.f):g.r(.7f,2.4f);V ax=nrm(V(g.r(-1,1),g.r(-1,1),g.r(-1,1)));float w=g.r(1.5f,7);V o0=tuPiv(KT)+V(g.r(-10,10),g.r(-12,8),g.r(-10,10));dyn(t,[&](float s){float q=max(0.f,s-TK-.04f);V o=o0+d*(sp*(1-expf(-q*.5f))/.5f)-V(0,1,0)*(12.f*q*q);return Inst{M_DEB+i%6,scl(rotAxis(ax,w*q+i),sz),o,(uint32_t)i,1};});}
 worldDyn(t);}
#endif
static bool sceneSurf(const Hit&h,Surf&s,float){int M=h.I->m;
#ifdef OUTS
 if(outSurf(h,s))return true;if(M>=M_P0&&M<M_P0+32)M=M_GUN;
#endif
 if(h.k==3&&(M==M_GUN||M==M_FOC||M==M_PIT)&&h.col.y>.9f){float z=h.op.z,hot=h.col.x;float q=M==M_PIT?.55f+.25f*pulse(0,gT):M==M_FOC?chQ(gT)*(.35f+1.2f*pulse(2000,gT)):chQ(gT)*(.30f+1.5f*pulse(z,gT));V c=mix(CH,V(1.f,.42f,.20f),clp(q*.42f))*(q*4.2f*hot);if(M==M_GUN&&hot>1.3f)c=V(6.5f,3.4f,2.2f)*q;s.a=V(.02);s.e=c;s.sp=.03;s.ro=.6;return true;}return false;}
static void sceneOverlay(float t,const Cam&K,V X,V Y,V Z,Spl S){(void)Y;(void)Z;
 for(auto&T:TU)(void)T;
 // glow in the air round the port and the mouth
 float q=chQ(t)*(.45f+.8f*pulse(PORT,t));float ds=len(gPORT-K.p);if(ds>60){float vis=clp(dot(nrm(K.p-gPORT),-gAX)*1.4f+.1f);V p=gPORT-gAX*20.f;float fd=sst(80,500,ds);S(p,p,100,100,CH*(.26f*q*vis*fd),CH*(.26f*q*vis*fd));S(p,p,300,300,CH*(.05f*q*vis*fd),CH*(.05f*q*vis*fd));(void)X;}
 // traffic of small lights along the floor of the avenue
 V kc=unchart(K.p);if(kc.z<-2900)for(int s=-1;s<=1;s+=2)for(int k=0;k<6;k++){float v=(k&1?1:-1)*s*(50+22*h01(k,s,3)),sp=22+15*h01(k,s,4),y=AVF+3+(k%3)*4,off=22+k*9.5f;float lo=max(-6700.f,kc.z-900),hi=min(-3100.f,kc.z+1700);if(hi<lo)continue;int i0=ceilf((lo-v*t)/sp),i1=floorf((hi-v*t)/sp);for(int i=i0;i<=i1;i++){if(h01(i,k,s+9)<.5f)continue;float z=i*sp+v*t+9*h01(i,k,s);V a=W(V(AX+s*off,y,z)),b=W(V(AX+s*off,y,z+(v>0?3:-3)));float d=len(a-K.p);bool away=(v>0)==(z>kc.z);float r=.26f+d*.00035f;V c=(away?V(1.7,.22,.08):V(1.25,1.2,1.05))*(1.1f*(1-sst(1100,1700,d)));S(a,b,r,r,c,c);}}}
// ================= air and light =================
inline float shipKey(V p){float a=unchart(p).y;return a<-20?1.f:.62f;}
static V ambAt(V n,V up,V P,bool sk){float su=.5f+.5f*dot(n,up);V u=unchart(P);V a=mix(V(.030,.032,.040),V(.036,.050,.082),su)*.95f;float r2=u.x*u.x+u.z*u.z;if(r2<PO*PO&&u.y<80){float d=clp((80-u.y)/1240);a=mix(a,mix(V(.026,.036,.062),V(.012,.018,.034),d)*(.65f+.6f*su),sst(0,.2f,d));if(sk&&d>.1f)a=a*.7f;}else if(u.y<TH(sqrtf(r2))-10&&fabsf(u.x-AX)<AVW+30&&u.z<0)a=a*.75f+V(.004f,.007f,.014f);return a;}
static void airAt(V p,float&den,V&col){float a=alt(p);V q=p-gGO;float d2=dot(q,q);den=.000080f*expf(-max(a,0.f)/300);col=V(.030,.044,.074);
 float glow=expf(-d2/(1500.f*1500.f))*chQ(gT);if(d2<4000.f*4000.f){float r=hypotf(p.x,p.z);if(r<PR+200&&a<250){float k=sst(250,-120,a);den=mix(den,mix(.00016f,.00034f,sst(-200,PF,a)),k);col=mix(col,mix(V(.024,.038,.072),V(.016,.026,.052),sst(-250,PF,a)),k);float nz=vn(p*.0035f+V(0,gT*.05f,0))*.65f+vn(p*.011f)*.35f;den*=.45f+1.1f*nz;}den+=.00006f*glow;col+=V(.050f,.012f,.005f)*glow*(a>0?1.f:mix(1.f,.45f,sst(0,-700,a)));
  V e=p-(gPORT-gAX*60.f);float d3=dot(e,e);col+=CH*(.30f*chQ(gT)*expf(-d3/(170.f*170.f)));}
 if(a<20&&fabsf(p.x-AX)<AVW&&p.z<-PO){den=max(den,.00030f);}}
static float winK(const Hit&h){int m=h.I->m;if(m>=M_X0+4)return .45f;V u=unchart(h.I->o);if(m==M_GUN||m==M_PIT)return .22f;if(u.y<PF+60&&m>=M_CITY&&m<M_HERO)return .30f;if(u.x*u.x+u.z*u.z<PO*PO)return .50f;return m>=M_CITY&&m<M_HERO?.75f:1.f;}
#ifndef OUTS
inline float emK(V){return 1;}
#endif
inline V sceneGrade(V c){return c;}
#ifndef OUTS
// ================= cameras =================
static CamT mkCam(int s){vector<Near>nr;for(int i=0;i<NS;i++)nr.push_back({&SM[i],i==HERO?(s==1||s==5?11.f:17.f):27.f,[i](float t){return hid(i,t);}});auto sh=[](int i,float t){return smp(SM[i].W,min(t,TEND-.05f));};
 auto to=[](V a,V b){return nrm(b-a);};
 if(s==0){static const Crv la{{82,84,85.6f,87,89.2f},{.045f,.045f,.085f,.165f,.235f}},dx{{82,84,85.8f,89},{17,15.5f,11,-4}},dy{{82,84,86,89},{1.5f,2.6f,6.2f,13}};
  return craft([=](float t){return rail(t,la(t),dx(t),dy(t),mix(1.f,.55f,sst(85,88,t)));},[=](float t,V c){V h=to(c,sh(HERO,t+.09f)),g=to(c,chart(V(60,1150,0)).o);return lim(h,nrm(mix(h,g,.40f+.12f*sst(84,86.5f,t))),11);},nr,{5.2f,.85f,2.6f,.22f},84);}
 if(s==1){static const Crv la{{88,89,91,93.2f},{-.125f,-.120f,-.105f,-.088f}},dx{{88,89,91,93.2f},{9,8,-3,-9}},dy{{88,90,93.2f},{1.5f,.5f,-1.f}};
  return craft([=](float t){return rail(t,la(t),dx(t),dy(t),.75f);},[=](float t,V c){V h=to(c,sh(HERO,t+.09f)),e=to(c,(sh(E2,t+.09f)+sh(LD,t+.09f))*.5f);return lim(h,nrm(mix(h,e,.42f)),5.f);},nr,{7.f,.85f,3.f,.18f},88.98f);}
 if(s==2){static const Crv la{{92,93.6f,96,98.5f,100.8f},{.150f,.165f,.200f,.175f,.190f}},dx{{92,94,96.2f,98.4f,101},{12,9,-9,8,-6}},dy{{92,94,97,101},{6,7,4,6}};
  return craft([=](float t){return rail(t,la(t),dx(t),dy(t),.62f);},[=](float t,V c){V h=to(c,sh(HERO,t+.09f)),r=to(c,rail(t+.9f,0,0,46,.2f));return lim(h,nrm(mix(h,r,.40f)),8.5f);},nr,{6.2f,.82f,3.2f,.28f},92.98f);}
 if(s==3){V P(AX+40,20,-4960);return craft([=](float){return P;},[=](float t,V c){V h=to(c,sh(HERO,t+.09f)),k=to(c,tuPiv(KT));float w=.60f*sst(100.2f,100.9f,t)*(1-sst(102.35f,102.65f,t));return lim(h,nrm(mix(h,k,w)),mix(7.f,13.5f,sst(100.9f,101.8f,t)));},nr,{10.5f,.84f,4.6f,0},101.0f,0);}
 if(s==4){static const Crv la{{103,104,106,107.4f,108.3f,109.2f,110.4f,112,113.8f},{.170f,.175f,.195f,.200f,.175f,.150f,.150f,.165f,.165f}},dx{{103,105,107,109,111,113.8f},{-10,8,4,-6,9,12}},dy{{103,105.5f,107.2f,108.4f,109.6f,111,113.8f},{5,5,6,12,17,13,8}};
  return craft([=](float t){return rail(t,la(t),dx(t),dy(t),.6f);},[=](float t,V c){V h=to(c,sh(HERO,t+.09f)),r=to(c,rail(t+.8f,0,0,0,.2f));float w=.30f+.12f*sst(107.8f,108.8f,t);V a=nrm(mix(h,r,w)),q=to(c,chart(V(-230,-540,-1000)).o);a=nrm(mix(a,q,.55f*sst(108.4f,109.4f,t)*(1-sst(112.2f,113.2f,t))));return lim(h,a,10.5f);},nr,{6.4f,.80f,3.4f,.26f},103.76f);}
 if(s==5){static const Crv la{{113,114.5f,116,117.4f,118.4f,119.6f},{-.150f,-.145f,-.135f,-.125f,-.110f,-.095f}},dx{{113,115,117,119.6f},{9,14,16,14}},dy{{113,115,117,119.6f},{-5,-8,-9,-7}};
  return craft([=](float t){return rail(t,la(t),dx(t),dy(t),.7f);},[=](float t,V c){V h=to(c,sh(HERO,t+.09f)),e=to(c,(sh(LD,t+.09f)));V a=nrm(mix(h,e,.34f));if(t>TE3-1.2f){V k=t<TE3?sh(E3,t+.06f):SM[E3].W[int((TE3-TA)*FHZ)];a=nrm(mix(a,to(c,k),.60f*sst(TE3-1.3f,TE3-.6f,t)));}return lim(h,a,8.f+7.f*sst(TE3-1.3f,TE3-.6f,t));},nr,{8.f,.84f,3.8f,.20f},113.39f);}
 static const Crv la{{118,119.4f,120.6f,121.8f,122.6f,124},{.150f,.150f,.170f,.165f,.140f,.12f}},dx{{118,120,121.6f,123},{14,10,-5,-3}},dy{{118,120,121.6f,123},{6,7,6,4}};
 return craft([=](float t){return rail(t,la(t),dx(t),dy(t),.6f);},[=](float t,V c){V h=to(c,sh(HERO,t+.09f)),p=to(c,gPORT);return nrm(mix(h,p,.38f*sst(119.6f,121.2f,t)));},nr,{7.0f,.82f,3.8f,.26f},119.32f);}
static Cam camera(float t){static bool ok=false;if(!ok){
#pragma omp critical(cams)
 if(!ok){CT.resize(NSH);for(int k=0;k<NSH;k++)CT[k]=mkCam(k);ok=true;}}
 static const Crv f0{{84,86,89},{58,56,50}},f1{{88.9f,91,93},{42,38,36}},f2{{92.9f,95,98,100.6f},{52,54,52,54}},f3{{100.5f,101.2f,101.8f,102.45f,102.8f,103.8f},{30,34,43,54,54,28}},f4{{103.7f,106,108.2f,109.4f,111,113.4f},{52,52,56,62,58,54}},f5{{113.3f,115,116.6f,117.6f,118.6f,119.4f},{46,42,44,54,54,48}},f6{{119.3f,121,122.4f,123},{52,48,54,62}};
 int s=curS(t);const Crv*F[]={&f0,&f1,&f2,&f3,&f4,&f5,&f6};Cam cw=camOf(CT[s],t,(*F[s])(t),s==3?.6f:1.1f,s);cw.fov=min(88.f,cw.fov*(s==1?1.55f:s==3?1.f:1.22f));return cw;}
#endif
