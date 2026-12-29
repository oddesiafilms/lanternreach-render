#pragma once
#include "world.h"
// ================= the first half: down from the sky, across the planet, over the great edge, into the long street, the first fight =================
enum{HERO,G1,G2,E4,E5,E6,X1,X2,X3,NS};
static const ShipDef SDEF[NS]={{M_HERO,true,.78f},{M_WING,true,.78f},{M_WING,true,.78f},{M_EN,false,.82f},{M_EN,false,.82f},{M_EN,false,.82f},{M_EN,false,.82f},{M_EN,false,.82f},{M_EN,false,.82f}};
static const Shot SHT[]={{15.6f,18.3f},{18.3f,21.1f},{21.1f,24.2f},{24.2f,29.23f},{29.23f,33.68f},{33.68f,38.43f},{38.43f,43.11f},{43.11f,47.01f},{47.01f,49.24f},{49.24f,54.10f},{54.10f,58.0f},{58.0f,60.25f}};
const int NSH=12;inline int shotAt(float t){int k=0;for(int i=0;i<NSH;i++)if(t>=SHT[i].a-1e-4f)k=i;return k;}inline int curS(float t){return gShot>=0?gShot:shotAt(t);}
inline V upAt(V p){return nrm(p-PC);}inline V sideAt(V p){return chart(unchart(p)).m.x;}
// ---- the lie of the land
const float KZ=1.35f,ZE=-5650,ZM=-3050,BXW=1500;inline float dz(float z){return z<=ZM?z:ZM+(z-ZM)/KZ;}inline float sz(float z){return z<=ZM?z:ZM+(z-ZM)*KZ;}const float ZEND=-3050+(7600+3050)*KZ; // the edge, the mouth of the street, half the width of the great basin
inline float cx(float z){z=dz(z);return 240*tS((z+150)/270)-430*tS((z-950)/300)+300*tS((z-3650)/430)-170*tS((z-5650)/420);}
inline float hw(float z){z=dz(z);float a=mix(150.f,86.f,sst(-1000,-450,z));a=mix(a,78.f,sst(1500,1700,z));a=mix(a,215.f,sst(2690,2990,z));a=mix(a,118.f,sst(4800,5500,z));return a;}
const float TU0=-3050+(1700+3050)*KZ,TU1=-3050+(2700+3050)*KZ,TUY=-214; // the covered part and its ceiling
inline V Wc(float z,float dx,float y){float s=(cx(z+6)-cx(z-6))/12,c=1/sqrtf(1+s*s);return V(cx(z)+dx*c,y,z-dx*s*c);}
inline float yawC(float z){return atanf((cx(z+6)-cx(z-6))/12);}
static Rail RL;static Odo OH,OE;static vector<Sim>SM;static vector<CamT>CT;
const float TBR=48.29f; // the brakes
static float tK4=51.88f,tK5=53.52f,tK6=56.44f;
// ---- who flies where
inline float in(float t){return sst(8.5f,11,t);}
inline float ox(float t){float a=t<28?.30f:mix(.30f,1.f,sst(33.f,35.f,t));float w=t<38?34.f:t<44?20.f:t<47?70.f:t<50?18.f:44.f;static const Crv W{{28,34,37.5f,40.5f,43.6f,45,46.8f,47.6f,49.6f,51,54,56.6f,58},{20,30,30,20,14,46,34,14,16,46,42,36,18}};w=t<28?28.f:W(t);(void)a;return jk(t,.50f,w*.86f,1)+jk(t,1.1f,w*.18f,2);}
inline float oy(float t){static const Crv W{{8,14,28,34,40,43.6f,45,47,47.8f,49.8f,51.5f,56,57.5f},{20,10,12,22,14,9,34,30,8,8,30,26,6}};float w=W(t);return jk(t,.46f,w*.85f,3)+jk(t,1.0f,w*.22f,4);}
inline V at(float s,float t,float r,float u,float k=1){return RL.off(s,ox(t)*k+r,oy(t)*k+u);}
inline V rail(float t,float lag,float r,float u,float k=1){return at(OH(t-lag),t-lag,r,u,k);}
inline V raile(float t,float lag,float r,float u,float k=1){return at(OE(t-lag),t-lag,r,u,k);}
static V route(int i,float t){
 switch(i){
 case HERO:return rail(t,0,0,0);
 case G1:{ // left wing; breaks away when they are jumped; comes back for him
  if(t<45){float b=clp(t-31.6f,0,4),e2=max(0.f,b-1.35f);return rail(t,.11f,-30+8*sst(0,1,b)-60*e2*e2+jk(t,.7f,5,21),7+88*b*b+jk(t,.75f,4,22),.8f);}
  float d=clp(55.5f-t,0,3),e=max(0.f,t-56.9f);return rail(t,.66f-.34f*sst(56.6f,58.2f,t),16+26*d+jk(t,.8f,6,23)-30*sst(56.7f,58,t),18+44*d*d*.8f+10*e,.85f);}
 case G2:{float b=clp(t-31.9f,0,4),e2=max(0.f,b-1.35f);return rail(t,.19f,34-8*sst(0,1,b)+60*e2*e2+jk(t,.65f,5,24),10+88*b*b+jk(t,.7f,4,25),.8f);}
 case E4:{static const Crv L{{14,19,24,29,33,36,42,47,48.4f,49.4f,52,56},{.21f,.25f,.30f,.34f,.36f,.31f,.30f,.27f,.245f,.26f,.44f,.47f}};float d=0,p=sst(47.4f,48.6f,t)*(1-sst(49.9f,50.8f,t));return raile(t,L(t),-18*d+jk(t,.75f,10,11)*(1-p)-30*p,d*240+7+jk(t,.8f,7,12)*(1-p)+3*p,mix(.92f,.55f,p));}
 case E5:{static const Crv L{{14,19,24,29,34,38,43,47,48.4f,49.4f,52,56},{.30f,.36f,.42f,.48f,.52f,.50f,.50f,.42f,.38f,.38f,.46f,.50f}};float d=0,p=sst(47.4f,48.6f,t)*(1-sst(49.9f,50.8f,t));return raile(t,L(t),60*d+20*(1-p)+jk(t,.7f,12,13)*(1-p)+31*p,d*300+17+jk(t,.7f,8,14)*(1-p)-8*p,mix(.85f,.50f,p));}
 case E6:{if(t<45){float d=0,b=clp(t-32.6f,0,4),e2=max(0.f,b-1.35f);return raile(t,mix(.44f,.74f,sst(20,31,t)),10+60*e2*e2,d*330+24+88*b*b,.8f);}
  float d=clp(55.0f-t,0,2.4f);static const Crv L{{50,54,55,58},{.60f,.40f,.34f,.33f}};return rail(t,L(t),-9+jk(t,.8f,8,15)+20*d,9+jk(t,.8f,6,16)+60*d*d,.9f);}
 default:{int k=i-X1;float d=clp(59.6f-t,0,3.2f);return rail(t,.50f+.24f*k,(k==0?-6.f:k==1?-34.f:30.f)+jk(t,.7f,8,31+k),14+10*k+52*d*d,.7f);}}}
static Pose pose(int i,float t){Pose o=poseOf(SM[i],t);if(i==HERO){ // the brakes: the nose comes up, everything stands against the air
  float b=sst(TBR-.02f,TBR+.16f,t)*(1-sst(TBR+.78f,TBR+1.15f,t));if(b>0){float a=.66f*b;V F=nrm(o.m.z*cosf(a)+o.m.y*sinf(a)),U=nrm(cross(F,o.m.x));o.m={o.m.x,U,F};}}
 return o;}
inline bool gone(int i,float t){return (i==E4&&t>=tK4)||(i==E5&&t>=tK5)||(i==E6&&t>=tK6);}
inline bool hid(int i,float t){if(gone(i,t))return true;switch(i){case G1:return t>36&&t<53.2f;case G2:return t>36;case E6:return t>36&&t<52.9f;case X1:case X2:case X3:return t<56.9f;default:return false;}}
inline float brk(float t){return sst(TBR-.04f,TBR+.08f,t)*(1-sst(TBR+.80f,TBR+1.0f,t));}
inline float thr(int i,float t){float k=smf(SM[i].TH,t);if(i==HERO){k*=1-.97f*brk(t);k+=1.0f*sst(TBR+.95f,TBR+1.1f,t)*(1-sst(TBR+1.9f,TBR+2.9f,t));}return k;}inline float gee(int i,float t){return i==HERO&&brk(t)>.1f?24.f:smf(SM[i].G,t);}
static const float Z30=-2583,Z47=2964;
static void sceneInit(){SUN=nrm(V(-.80f,.24f,.42f));SUNC=V(1.25f,1.0f,.82f);LMAX=170;WSF=1500;hazeSky=1.05f;SIMV0=true;GLR=.72f;span(13.6f,61.8f);
 vector<V>c={{-40,230,-14600},{60,205,-13700},{-50,185,-12850},{-95,176,-12000},{20,170,-11200},{105,164,-10400},{60,160,-9650},{-75,158,-8950},{-70,152,-8250},{20,140,-7600},{45,104,-7000},{0,88,-6450},{0,88,-5950},{0,84,-5600},{0,0,-5330},{0,-165,-5060},{0,-300,-4760},{10,-345,-4400},{0,-338,-3900},{0,-318,-3400},{0,-300,-2950}};
 struct K{float z,y;};static const K k[]={{-2500,-255},{-2000,-235},{-1500,-262},{-1000,-248},{-500,-270},{0,-240},{450,-282},{900,-262},{1300,-300},{1650,-322},{2200,-322},{2700,-312},{3100,-250},{3500,-225},{3900,-232},{4300,-228},{4700,-250},{5100,-262},{5400,-236},{5650,-200},{5880,-118},{6100,-8},{6320,66},{6620,76},{7000,62},{7400,55},{7750,52},{8300,54},{8900,54},{9600,56},{10400,56}};for(auto&q:k)c.push_back(V(cx(sz(q.z))+185*sst(6180,6900,q.z),q.y,sz(q.z)));
 RL.make(c);auto sOf=[&](float z){float r=0,b=1e9;for(float s=0;s<RL.S;s+=2){float d=fabsf(RL.at(s).z-z);if(d<b){b=d;r=s;}}return r;};
 // the street keeps its old timing: at 30.0 he is just inside, at 56.0 near the end; between them everything is a third faster than before
 float sa=sOf(sz(Z30)),sb=sOf(sz(Z47)),VS=(sb-sa)/17.f;const float vk=VS/334;OE.make(13,63,Crv{{13,17,20.5f,23.3f,26,63},{640,625,585,520,VS,VS}},sa,30.f);
 OH.make(13,63,Crv{{13,17,20.5f,23.3f,26,TBR,TBR+.20f,TBR+.80f,TBR+1.25f,TBR+1.9f,TBR+2.6f,TBR+3.4f,63},{640,625,585,520,VS,VS,135*vk,108*vk,250*vk,350*vk,335*vk,335*vk,VS}},sa,30.f);
 for(float t:{15.6f,18.3f,21.1f,23.f,24.2f,26.f,29.2f,33.7f,38.4f,43.1f,47.f,50.f,54.f,56.4f,58.f,58.8f,60.4f}){V p=RL.at(OH(t));fprintf(stderr,"t %.1f he is at x %.0f y %.0f z %.0f (old z %.0f)\n",t,p.x,p.y,p.z,dz(p.z));}fprintf(stderr,"line %.0f m, street speed %.0f; after the brakes he is %.0f m back at 50.0, %.0f at 53.9\n",RL.S,VS,OE(50.f)-OH(50.f),OE(53.9f)-OH(53.9f));
 SM.resize(NS);
#pragma omp parallel for
 for(int i=0;i<NS;i++)SM[i]=simulate(i,[=](float t){return route(i,t);},i==HERO?300:290,i==HERO?420:130);
 DT.push_back({E4,tK4,.26f,V(-6,14,0),1.05f,false,{},{},{},1});DT.push_back({E5,tK5,.40f,V(10,-14,0),1.1f,false,{},{},{},.8f});DT.push_back({E6,tK6,.30f,V(-12,10,0),1.05f,false,{},{},{},1});}
// ================= what is there =================
static void scaleM(Mesh&m,float s){for(auto&p:m.P)p=p*s;}
static V warm(V c){return c.z>c.x*2.2f?V(c.z*1.05f,c.y*.62f,c.x*.9f):c;} // this street burns amber where the other one was green
// real towers close to the flight lane: they rush past and give the eye its speed
static vector<V>WY;static Cam camera(float);
static void WAYS(){int g=gShot;gShot=-1;for(float t=15.5f;t<60.6f;t+=.02f){WY.push_back(unchart(camera(t).p));for(int i=0;i<NS;i++)if(!hid(i,t))WY.push_back(unchart(pose(i,t).p));}gShot=g;}
static bool freeW(float x,float z,float hw,float h){for(auto&p:WY)if(p.y<h+12&&fabsf(p.x-x)<hw+11&&fabsf(p.z-z)<hw+13)return false;return true;}
static void lane(const Rail&L,float z0,float z1,float gnd,float off){Rng g(4711);for(int e=-1;e<=1;e+=2)for(float s=g.r(0,60);s<L.S;s+=g.r(45,105)){V p=L.at(s);if(p.z<z0||p.z>z1)continue;int m=M_X0+4+g.i(4);float R=1,H=1;for(auto&q:ME[m].P){R=max(R,max(fabsf(q.x),fabsf(q.z)));H=max(H,q.y);}float hw=g.r(10,21),h=p.y-gnd+(g.u()<.45f?g.r(-34,-14):g.r(25,150));if(h<45)continue;V o=L.off(s,e*(off+hw+g.r(0,26)),0);Inst I=place(m,V(o.x,gnd-1,o.z),g.i(4)*PI/2+g.r(-.1f,.1f),(uint32_t)g.i(9999),.62f);I.r={I.r.x*(hw/R),I.r.y*(h/H),I.r.z*(hw/R)};if(gnd>-1&&z0>ZM&&o.z<ZEND&&fabsf(o.x-cx(o.z))<::hw(o.z)+hw+16)continue;if(freeW(o.x,o.z,hw,h))addInst(SS,IS,I);}}
static void sceneMeshes(){for(int i=0;i<16;i++)bay(i);for(int i=0;i<4;i++)rib(i);rails();for(int i=0;i<6;i++)floorTile(i);for(int i=0;i<5;i++)girder(i);ringGate();for(int i=0;i<17;i++)cityTile(ME[M_CITY+i],i);heroMesh(ME[M_HERO]);wingMesh(ME[M_WING]);wingBits(ME[M_WING]);enemyMesh(ME[M_EN],false);
 for(int i=0;i<6;i++){Mesh&m=ME[M_DEB+i];Rng q(i+90);if(i<4)m.loft({{-1,0,0,q.r(.1,.5),q.r(.1,.4),2.5},{-.2,q.r(-.2,.2),0,q.r(.4,1),q.r(.2,.6),2.2},{.6,q.r(-.3,.3),0,q.r(.3,.8),q.r(.1,.5),2.4},{1.1,0,0,.1,.1,2}},7,V(.035),8);else{V p[8];for(int k=0;k<8;k++){int x=(k&3)==1||(k&3)==2,y=(k&3)>=2;p[k]=V(k<4?-1.9f:2.3f,y?.10f:-.10f,(x?1:-1)*(k<4?1.25f:.28f)+(k<4?0.f:-.7f));}m.hexa(p,V(.024,.024,.028),6,true);for(int k=0;k<7;k++)m.box({-1.9f-q.r(0,.6f),q.r(-.15f,.15f),q.r(-1.1f,1.1f)},{q.r(.2f,.7f),q.r(.03f,.12f),q.r(.05f,.3f)},V(.05),8,true);}}
 for(int i=0;i<4;i++)plateTile(ME[M_X0+i],i);for(int i=0;i<4;i++)tower(ME[M_X0+4+i],i);battleship(ME[M_BAT]);cruiserMesh(ME[M_X0+8]);freighter(ME[M_X0+9]);liner(ME[M_X0+10]);for(int i=0;i<6;i++){landmark(ME[M_X0+11+i],i);scaleM(ME[M_X0+11+i],2.6f);}
 // airbrake flaps and the flames that push him back
 {Mesh&m=ME[M_X0+20];V p[8]={{-.62f,0,0},{.62f,0,0},{.62f,.05f,0},{-.62f,.05f,0},{-.50f,0,1.25f},{.50f,0,1.25f},{.50f,.05f,1.25f},{-.50f,.05f,1.25f}};m.hexa(p,V(.52f,.50f,.46f),5,true);m.box({0,-.03f,.6f},{.42f,.02f,.5f},V(.10f),8,true);}
 for(int i=0;i<M_N;i++){for(auto&l:LP[i])l.c=warm(l.c);for(auto&s:SP[i])s.c=warm(s.c);}
 for(int i=0;i<M_CITY;i++){Mesh&m=ME[i];for(size_t f=0;f<m.K.size();f++)if(m.K[f]==3||m.K[f]==10)m.C[f]=warm(m.C[f]);}}
static float gY0(float x,float z){return z>ZE&&z<ZM&&fabsf(x)<BXW?-DEP:0;}
static void sceneStatic(){WAYS();lane(RL,-14500,ZE-60,0,31);lane(RL,ZE+90,ZM-90,-DEP,42);lane(RL,ZM+90,sz(-900),-DEP,44);lane(RL,sz(6500),17500,0,34);int k=0;
 // ---- the street
 float z=ZM+30;while(z<ZEND){float y=yawC(z),c=cosf(y),h=hw(z);float s1=(cx(z+30)-2*cx(z)+cx(z-30))/900.f*c*c*c;float hs=(hw(z+30)-hw(z-30))/60;V p(cx(z),0,z),r(c,0,-sinf(y));for(int s=-1;s<=1;s+=2){uint32_t q=hsh(k,s,3);float ls=clp(1+(-s)*s1*h,.80f,1.25f)*1.02f*sqrtf(1+hs*hs);float yw=y+(s>0?PI:0)+s*atanf(hs)*(1.f);addInst(SS,IS,place(M_BAY+q%16,p+r*(s*h),yw,q,.8f+.4f*h01(k,s,4),ls));addInst(SS,IS,place(M_RAIL,p+r*(s*h),yw,q,1,ls));
   if((k+(s>0?1:0))%2==0){float z2=z+30*c,y2=yawC(z2),h2=hw(z2);V r2(cosf(y2),0,-sinf(y2));addInst(SS,IS,place(M_RIB+(k/2+(s>0?2:0))%4,V(cx(z2),0,z2)+r2*(s*h2),y2+(s>0?PI:0),q,1));}}
  int nf=h>140?2:1;for(int s=0;s<nf;s++)addInst(SS,IS,place(M_FLR+hsh(k,9+s)%6,p+r*(nf==1?0:(s?130.f:-130.f))+V(0,-DEP-(s?.4f:0),0),y,k,1,1.03f));
  // the covered part: a ceiling made like the floor, with lamps looking down, and rings of light
  if(z>TU0&&z<TU1){Inst I=place(M_FLR+hsh(k,29)%6,p+V(0,TUY,0),y,k,1,1.03f);I.r.y=I.r.y*-1.f;addInst(SS,IS,I);I=place(M_X0+hsh(k,31)%4,p+V(0,TUY+10,0),y,k,.6f);addInst(SS,IS,I);if(k%2==0){Inst G=place(M_GATE,V(p.x,-320,z),y,k,1);G.r={G.r.x*1.06f,G.r.y*1.06f,G.r.z};addInst(SS,IS,G);}}
  z+=LB*c;k++;}
 // ---- roofs on both sides of the street
 z=ZM+50;k=0;while(z<19500){float y=yawC(z),c=cosf(y),h=hw(min(z,ZEND-1));V p(cx(z),0,z),r(c,0,-sinf(y));for(int s=-1;s<=1;s+=2)for(int n=0;n<30;n++){uint32_t q=hsh(k*2+(s>0),n,8);V a=p+r*(s*((z<ZEND?h+13:0)+50+n*100.f));Inst I=place(M_CITY+q%17,V(a.x,n?h01(k,n,s+4)*5:0,a.z),y+(q>>8)%4*PI/2,q,.42f+.30f*h01(k,n,s));I.r.y=I.r.y*(n<3?.55f:n<6?.85f:h01(k,n,s+6)<.1f?2.2f:1.2f);addInst(SS,IS,I);if(n>1&&h01(k,n,s+31)<.012f){Inst T=place(M_X0+4+q%4,a,y,q,.8f);float f=.22f+.3f*h01(k,n,s+33);T.r=scl(T.r,f);addInst(SS,IS,T);}}z+=100*c;k++;}
 // ---- the great basin: walls all round, a lit city on its floor
 auto wallX=[&](float z,float x0,float x1,bool face){for(float x=x0+30;x<x1;x+=60){if(z>-4000&&fabsf(x-cx(ZM))<hw(ZM)+24)continue;uint32_t q=hsh(int(x),int(z),3);addInst(SS,IS,place(M_BAY+q%16,V(x,0,z),face?-PI/2:PI/2,q,.8f+.4f*h01(int(x),4),1.0f));addInst(SS,IS,place(M_RAIL,V(x,0,z),face?-PI/2:PI/2,q,1));if((int(x+9000)/60)%2)addInst(SS,IS,place(M_RIB+q/16%4,V(x+30,0,z),face?-PI/2:PI/2,q,1));}};wallX(ZE,-BXW,BXW,true);wallX(ZM,-BXW,BXW,false);
 for(float z=ZE+30;z<ZM;z+=60)for(int s=-1;s<=1;s+=2){uint32_t q=hsh(int(z),s,5);addInst(SS,IS,place(M_BAY+q%16,V(s*BXW,0,z),s>0?PI:0,q,.8f+.4f*h01(int(z),4),1));addInst(SS,IS,place(M_RAIL,V(s*BXW,0,z),s>0?PI:0,q,1));}
 for(float z=ZE+50;z<ZM;z+=100)for(float x=-BXW+50;x<BXW;x+=100){uint32_t q=hsh(int(x),int(z),15);bool road=fabsf(x)<60;if(road){addInst(SS,IS,place(M_FLR+q%6,V(x<0?0:0,-DEP+(x>0?.3f:0),z+(x>0?31:-19)),0,q,1));if(x>0)continue;}else{Inst I=place(M_CITY+q%17,V(x,-DEP+h01(int(x),int(z),6)*5,z),(q>>8)%4*PI/2,q,.5f+.3f*h01(int(x),int(z),7));I.r.y=I.r.y*(fabsf(x)<160?.8f:h01(int(x),int(z),8)<.12f?2.6f:1.3f);addInst(SS,IS,I);if(fabsf(x)>260&&h01(int(x),int(z),9)<.05f){Inst T=place(M_X0+4+q%4,V(x,-DEP,z),0,q,.8f);float f=.22f+.22f*h01(int(x),int(z),10);T.r=scl(T.r,f);addInst(SS,IS,T);}if(fabsf(x)>180&&h01(int(x),int(z),12)<.035f)addInst(SS,IS,place(M_X0+11+q%6,V(x,-DEP+6,z),(q>>4)%6,q,.6f));}}
 // ---- the country before the edge: a forest of towers, then the yards
 for(int i=-60;i<60;i++)for(int j=-172;j<200;j++){V p(i*100+50,0,j*100+50);if(p.z>ZM-0&&fabsf(p.x)<3300)continue;if(p.z>ZE-0&&p.z<ZM&&fabsf(p.x)<BXW+10)continue;uint32_t q=hsh(i,j,5);float dn=fabsf(p.x-RL.at(clp((p.z+14600)*1.004f,0,RL.S)).x);bool yard=p.z>-7700&&p.z<ZE&&fabsf(p.x)<1400;bool pl=yard&&h01(i/4,j/4,5)<.55f;Inst I=place(pl?M_X0+q%4:M_CITY+q%17,V(p.x,h01(i,j,4)*(pl?1:5),p.z),(q>>8)%4*PI/2,q,.42f+.30f*h01(i,j,1));if(!pl)I.r.y=I.r.y*(dn<220&&p.z>-8200?.75f:h01(i,j,9)<.12f?2.4f:1.2f);addInst(SS,IS,I);
  if(p.z<-7750&&dn>150&&h01(i,j,22)<(dn<1300?.13f:.04f)){Inst T=place(M_X0+4+q%4,V(p.x,0,p.z),(q>>4)%4*PI/2,q,.52f);float f=(dn<420?.5f:.62f)+.6f*h01(i,j,23);T.r=scl(T.r,f);if(freeW(p.x,p.z,60*f,900))addInst(SS,IS,T);}else if(p.z>=-7750&&dn>200&&h01(i,j,22)<.010f){Inst T=place(M_X0+4+q%4,V(p.x,0,p.z),0,q,.8f);T.r=scl(T.r,.25f+.25f*h01(i,j,23));addInst(SS,IS,T);}
  if(yard&&dn>(q%6==2?330:170)&&h01(i,j,24)<.06f)addInst(SS,IS,place(M_X0+11+q%6,V(p.x,1,p.z),(q>>4)%6,q,.6f));}
 // ships in the yards; one of them hangs over their way
 addInst(SS,IS,place(M_BAT,V(40,375,-6720),.05f,1,.34f));{Inst I=place(M_X0+8,V(-760,250,-7000),.5f,2,1);addInst(SS,IS,I);I=place(M_X0+8,V(900,300,-6250),-.35f,3,1);addInst(SS,IS,I);}for(int i=0;i<9;i++){Rng g(i*31+3);float x=(i&1?1:-1)*g.r(380,950);Inst I=place(M_X0+9+i%2,V(x,g.r(60,190),g.r(-7600,-5900)),g.r(0,6),i,1);I.r=scl(I.r,g.r(.8f,1.5f));addInst(SS,IS,I);}
 for(int i=0;i<7;i++){Rng g(i*37+8);Inst I=place(M_X0+9+i%2,V((i&1?1:-1)*g.r(400,1000),g.r(-260,-90),g.r(-5300,-3500)),g.r(0,6),i,1);addInst(SS,IS,I);}
 // ---- bridges over and under the street
 {Rng b(77);int id=0;auto py=[&](float z){float s=0,e=1e9;for(float q=0;q<RL.S;q+=10){float d=fabsf(RL.at(q).z-z);if(d<e){e=d;s=q;}}return RL.at(s).y;};auto tz=[&](float t){return RL.at(OH(t)).z;};for(float z=ZM+260;z<sz(6500);z+=b.r(210,390)){if(z>TU0-170&&z<TU1+240)continue;if(z>tz(47.6f)&&z<tz(50.4f))continue;float p=py(z),y=b.u()<.6f?p+b.r(74,130):p-b.r(74,120);if(y>-20)y=p-b.r(80,130);if(y>-20||y<-DEP+22)continue;Inst I=place(M_BRG+id%5,V(cx(z),y,z),yawC(z)+b.r(-.2,.2),id,1);if(hw(z)>140)I.r.x=I.r.x*1.75f;addInst(SS,IS,I);id++;}
  // a wall with one round hole closes the street before the covered part
  for(float x=-hw(TU0);x<hw(TU0);x+=30)(void)x;}}
static void sceneShots(){burst(E4,HERO,15.75f,16.4f,.10f,8);burst(E5,HERO,16.9f,17.5f,.11f,9);burst(E4,HERO,18.0f,18.7f,.10f,8);burst(E5,G2,19.1f,19.7f,.11f,10);burst(E4,HERO,20.1f,20.8f,.10f,7);burst(E4,HERO,21.4f,22.0f,.10f,8);burst(E5,G1,22.3f,22.9f,.11f,10);burst(E4,HERO,24.5f,25.2f,.11f,9);burst(E5,HERO,25.9f,26.5f,.12f,10);burst(E4,HERO,27.5f,28.2f,.11f,9);burst(E5,G2,28.6f,29.1f,.12f,11);burst(E4,HERO,29.6f,30.2f,.12f,10);burst(E4,HERO,31.1f,31.7f,.12f,11);burst(E5,G2,31.5f,32.2f,.12f,12);burst(E4,HERO,33.0f,33.6f,.12f,10);burst(E4,HERO,34.4f,35.4f,.11f,8);burst(E5,HERO,35.9f,36.7f,.12f,10);burst(E4,HERO,37.2f,38.1f,.11f,8);burst(E4,HERO,39.0f,39.8f,.11f,8);burst(E5,HERO,40.3f,41.0f,.12f,9);burst(E4,HERO,41.7f,42.6f,.11f,7);burst(E4,HERO,43.5f,44.2f,.11f,8);burst(E5,HERO,44.9f,45.6f,.12f,9);burst(E4,HERO,46.0f,46.8f,.11f,7);burst(E4,HERO,47.4f,48.2f,.10f,6);
 burst(HERO,E4,50.75f,51.2f,.12f,5);burst(HERO,E4,51.45f,51.86f,.085f,1.2f);burst(HERO,E5,52.3f,52.8f,.12f,5);burst(HERO,E5,53.05f,53.5f,.085f,1.2f);
 burst(E6,HERO,54.5f,55.2f,.11f,7);burst(E6,HERO,55.6f,56.1f,.10f,6);burst(G1,E6,55.50f,55.75f,.12f,6);burst(G1,E6,56.02f,56.42f,.085f,1.2f);burst(X1,HERO,58.3f,58.7f,.12f,12);}
static void sceneBooms(){}
static void sceneDyn(float t){float b=brk(t);if(b>.01f){ // flaps out, flames forward
  for(int s=-1;s<=1;s+=2)for(int e=0;e<2;e++)dyn(t,[&](float q){Pose p=pose(HERO,q);float a=-1.15f*brk(q);M3 m=mul(scl(p.m,SDEF[HERO].sc),mul(rotAxis({1,0,0},e?-a:a),M3{V(1,0,0),V(0,1,0),V(0,0,1)}));V o=p.p+p.m*(V(s*2.15f,e?-1.02f:.92f,-3.2f)*SDEF[HERO].sc);return Inst{M_X0+20,m,o,(uint32_t)e,1};});
  Pose p=pose(HERO,t);LT.push_back({p.p+p.m.z*8.f,V(.5f,.75f,1.6f)*(420.f*b),3});}
 if(t<20)for(int k=0;k<14;k++){float z=-7330.f+k*104;V p=chart(V(40+(k&1?70:-70),262,z)).o;LT.push_back({p,V(.50f,.74f,1.f)*(k%3?.7e4f:1.2e4f),20});}
 }
static bool sceneSurf(const Hit&h,Surf&s,float){if(h.I->m==M_X0+20){s.sp=.05f;s.ro=.4f;s.e=V();s.a=h.col*.6f;return true;}return false;}
static void sceneOverlay(float t,const Cam&K,V X,V Y,V Z,Spl S){(void)Y;(void)Z;
 // traffic on the walls and the floor of the street, and on the road through the basin
 V kc=unchart(K.p);for(int s=-1;s<=1;s+=2)for(int k=0;k<9;k++){bool wal=k<3;float v=(k&1?1:-1)*s*(50+22*h01(k,s,3)),sp=19+15*h01(k,s,4),y=wal?-126.f-68*k:-DEP+3+(k%3)*4,off=wal?0:22+k*5.5f;float lo=max(wal?ZM:ZE,kc.z-900),hi=min(sz(6900.f),kc.z+1700);if(hi<lo)continue;int i0=ceilf((lo-v*t)/sp),i1=floorf((hi-v*t)/sp);for(int i=i0;i<=i1;i++){if(h01(i,k,s+9)<(wal?.86f:.5f))continue;float z=i*sp+v*t+9*h01(i,k,s);bool ins=z<ZM;float x=wal?s*(hw(z)-30):s*off,c=ins?0:cx(z);V a=W(V(c+x,y,z)),b=W(V((ins?0:cx(z+(v>0?3:-3)))+x,y,z+(v>0?3:-3)));float d=len(a-K.p);bool away=(v>0)==(z>kc.z);float r=.26f+d*.00035f;V q=(away?V(1.7,.22,.08):V(1.25,1.2,1.05))*(1.1f*(1-sst(1100,1700,d)));S(a,b,r,r,q,q);}}
 // small craft crossing the basin and the sky
 for(int i=0;i<60;i++){float v=30+45*h01(i,5);float x=fmodf(h01(i,1)*2800+v*t,2800.f)-1400;if(i&1)x=-x;float z=mix(-5500.f,-3200.f,h01(i,2)),y=mix(-330.f,-60.f,h01(i,3));V a=W(V(x,y,z)),b=W(V(x+(i&1?4:-4),y,z));float d=len(a-K.p);if(d>4200)continue;float r=.3f+d*.0004f;V q=(i%3?V(1.2,.75,.35):V(1.2,1.2,1.2))*(1-sst(3000,4200,d));S(a,b,r,r,q,q);}
 // brake flames
 float b=brk(t);if(b>.01f){Pose p=pose(HERO,t);for(int s=-1;s<=1;s+=2){V o=p.p+p.m*(V(s*2.15f,-.05f,-.7f)*SDEF[HERO].sc);float fl=1+.12f*sinf(t*170+s);for(int k=0;k<3;k++){float a=k*2*PI/3+.5f;V d=nrm(p.m.z+p.m.x*(cosf(a)*.30f)+p.m.y*(sinf(a)*.30f));V q=o+(p.m.x*cosf(a)+p.m.y*sinf(a))*.8f;S(q,q+d*(3.6f*b*fl),.26f,.06f,V(1.3f,1.7f,2.6f)*(1.0f*b),V(.3f,.6f,1.6f)*(.15f*b));}S(o,o,1.7f,1.7f,V(.35f,.6f,1.4f)*(.28f*b),V(.35f,.6f,1.4f)*(.28f*b));}(void)X;}}
// ================= air and light =================
inline float shipKey(V p){float a=unchart(p).y;return a<0?1.f:.62f;}inline float emK(V){return 1;}
static V ambAt(V n,V up,V P,bool sk){(void)sk;float al=alt(P);float su=.5f+.5f*dot(n,up);V a=mix(V(.030,.032,.040),V(.036,.050,.082),su);if(al<0){float dn=clp(-al/DEP);V u=unchart(P);float op=u.z<ZM?.55f:0;a=mix(a,mix(V(.018,.030,.056),V(.009,.018,.038),dn)*(.65f+.6f*su),sst(0,.12f,dn)*(1-op));if(u.z>TU0&&u.z<TU1&&al<TUY)a=a*.45f;}return a*.95f;}
static void airAt(V p,float&den,V&col){float a=alt(p);if(a>0){den=.000085f*expf(-a/300);col=V(.030,.044,.074);return;}float z=(atan2f(p.z,float(p.y+R0)))*float(R0);bool bas=z<ZM;float nz=vn(p*.008f+V(0,gT*.05f,0));den=(bas?mix(.00012f,.00030f,sst(-120,-DEP,a)):mix(.00022f,mix(.00072f,.00110f,sst(-160,-DEP,a)),sst(0,-120,a)))*(.72f+.56f*nz);col=mix(V(.026,.046,.086),V(.022,.040,.086),sst(0,-240,a))+V(.024,.013,.004)*sst(-300,-DEP,a);}
static float winK(const Hit&h){int m=h.I->m;return m>=M_X0+4&&m<M_X0+8?.55f:m>=M_CITY&&m<M_HERO?.85f:1.f;}inline V sceneGrade(V c){return c;}
// ================= cameras =================
static CamT mkCam(int s){vector<Near>nr;for(int i=0;i<NS;i++)nr.push_back({&SM[i],i==HERO?((s==4||s==6||s==10)?11.f:16.f):s==8?17.f:24.f,[i](float t){return hid(i,t);}});auto sh=[](int i,float t){return smp(SM[i].W,min(t,TEND-.05f));};auto to=[](V a,V b){return nrm(b-a);};
 struct P4{Crv la,dx,dy;float k;};
 auto chase=[&](Crv la,Crv dx,Crv dy,float ahead,float w,float lm,Oper o,float k=.62f){return craft([=](float t){return rail(t,la(t),dx(t),dy(t),k);},[=](float t,V c){V h=to(c,sh(HERO,t+.09f)),r=to(c,rail(t+ahead,0,0,0,.2f));return lim(h,nrm(mix(h,r,w)),lm);},nr,o,SHT[s].a);};
 auto front=[&](Crv la,Crv dx,Crv dy,int e1,float w,float lm,Oper o,float k=.7f){return craft([=](float t){return rail(t,la(t),dx(t),dy(t),k);},[=](float t,V c){V h=to(c,sh(HERO,t+.09f)),e=to(c,e1>=0?sh(e1,t+.09f):rail(t-1.2f,0,0,30));return lim(h,nrm(mix(h,e,w)),lm);},nr,o,SHT[s].a);};
 switch(s){
 case 0:return front({{15,15.6f,17,18.6f},{-.115f,-.115f,-.105f,-.085f}},{{15,15.6f,17,18.6f},{-15,-14,6,14}},{{15,15.6f,17,18.6f},{-5,-5,-7,3}},E4,.36f,8.f,{7.f,.86f,3.f,.16f});
 case 1:return craft([=](float t){static const Crv la{{17.8f,18.3f,19.6f,21.3f},{-.075f,-.070f,-.020f,.040f}},dx{{17.8f,18.3f,19.8f,21.3f},{-40,-39,-34,-24}},dy{{17.8f,18.3f,21.3f},{3,3,9}};return rail(t,la(t),dx(t),dy(t),.75f);},[=](float t,V c){V h=to(c,sh(HERO,t+.09f)),r=to(c,rail(t+.5f,0,0,0,.2f));return lim(h,nrm(mix(h,r,.30f*sst(19,20.8f,t))),9.f);},nr,{8.f,.86f,4.f,.18f},18.3f);
 case 2:return chase({{20.6f,21.1f,22.4f,23.4f,24.4f},{.125f,.125f,.130f,.135f,.150f}},{{20.6f,21.1f,22.4f,24.4f},{-12,-11,8,-9}},{{20.6f,21.1f,22.4f,23.3f,24.4f},{6,6,9,14,12}},.95f,.42f,8.5f,{6.4f,.84f,3.2f,.24f});
 case 3:return craft([=](float t){static const Crv la{{23.8f,24.2f,25.6f,27.f,28.2f,29.4f},{-.100f,-.098f,-.070f,-.020f,.080f,.150f}},dx{{23.8f,24.2f,26,27.4f,28.4f,29.4f},{46,46,44,38,24,12}},dy{{23.8f,24.2f,26,27.6f,29.4f},{-8,-8,-5,2,6}};return rail(t,la(t),dx(t),dy(t),.8f);},[=](float t,V c){V h=to(c,sh(HERO,t+.09f)),w=to(c,(sh(G1,t+.09f)+sh(G2,t+.09f))*.5f),r=to(c,rail(t+1.3f,0,0,0,.2f));float k=sst(27.2f,28.4f,t);return lim(h,nrm(mix(nrm(mix(h,w,.42f)),nrm(mix(h,r,.42f)),k)),9.5f);},nr,{6.0f,.86f,2.8f,.16f},24.2f);
 case 4:return front({{28.6f,29.3f,31,32.6f,33.9f},{-.150f,-.150f,-.150f,-.135f,-.115f}},{{28.6f,29.3f,31.5f,33.9f},{10,9,-9,8}},{{28.6f,29.3f,31.5f,33.9f},{0,0,3,4}},E4,.42f,6.5f,{7.2f,.85f,3.0f,.18f});
 case 5:return chase({{33,33.7f,35.4f,37,38.6f},{.17f,.17f,.20f,.19f,.18f}},{{33,33.7f,35.5f,37.2f,38.6f},{12,11,-9,8,-6}},{{33,33.7f,35.5f,37.2f,38.6f},{8,8,5,7,5}},.7f,.34f,8.5f,{6.4f,.82f,3.4f,.28f});
 case 6:return front({{38,38.5f,40.5f,42,43.3f},{-.120f,-.120f,-.110f,-.105f,-.095f}},{{38,38.5f,40.4f,42,43.3f},{-11,-10,9,-5,4}},{{38,38.5f,40.4f,42,43.3f},{4,4,6,3,2}},E4,.40f,6.f,{7.8f,.84f,3.6f,.18f});
 case 7:return chase({{42.6f,43.2f,44.4f,45.6f,47.2f},{.120f,.120f,.165f,.19f,.16f}},{{42.6f,43.2f,44.4f,45.8f,47.2f},{-5,-5,8,17,22}},{{42.6f,43.2f,44.4f,45.8f,47.2f},{4,4,7,9,5}},.7f,.34f,8.5f,{6.4f,.82f,3.4f,.26f});
 case 8:{ // beside him while he brakes: the hunters shoot past on both sides, he falls back through the picture
  static const Crv dx{{46.5f,47,48.2f,48.9f,49.6f,50.6f},{36,35,33,30,20,10}},dy{{46.5f,47,48.2f,49,50.6f},{6,6,5,8,8}},la{{46.5f,47,48.2f,48.6f,49.0f,49.5f,50.6f},{-.085f,-.080f,-.055f,-.005f,.05f,.100f,.125f}};
  return craft([=](float t){return rail(t,la(t),dx(t),dy(t),.7f);},[=](float t,V c){V h=to(c,sh(HERO,t+.07f)),e=to(c,(sh(E4,t+.07f)+sh(E5,t+.07f))*.5f);float w=.40f*(1-sst(48.2f,48.5f,t))+.40f*sst(48.7f,49.2f,t);return lim(h,nrm(mix(h,e,w)),10.f);},nr,{9.5f,.84f,4.6f,.14f},47.01f);}
 case 9:return craft([=](float t){static const Crv la{{48.8f,49.24f,49.6f,50.2f,51,52.2f,53.2f,54.3f},{.30f,.29f,.23f,.155f,.125f,.140f,.140f,.150f}},dx{{48.8f,49.24f,50.5f,52,53.2f,54.3f},{10,9,8,-9,9,4}},dy{{48.8f,49.24f,50.5f,52,53.2f,54.3f},{5,5,7,6,7,8}};return rail(t,la(t),dx(t),dy(t),.75f);},[=](float t,V c){V h=to(c,sh(HERO,t+.09f)),e=to(c,t<tK4+.35f?(t<tK4?sh(E4,t+.09f):wreckP(DT[0],t-tK4)):t<tK5?sh(E5,t+.09f):wreckP(DT[1],min(t-tK5,1.f)));return lim(h,nrm(mix(h,e,.46f)),9.f);},nr,{7.0f,.82f,3.6f,.26f},49.24f);
 case 11:return chase({{57.6f,58,59.2f,60.6f},{.13f,.13f,.15f,.16f}},{{57.6f,58,59.2f,60.6f},{-10,-9,9,14}},{{57.6f,58,59.2f,60.6f},{7,7,8,6}},.8f,.38f,8.f,{6.8f,.84f,3.4f,.26f});
 default:return craft([=](float t){static const Crv la{{53.6f,54.2f,55.6f,56.8f,57.6f,59},{-.130f,-.130f,-.125f,-.115f,-.095f,-.080f}},dx{{53.6f,54.2f,55.8f,57.2f,59},{-10,-9,9,14,-8}},dy{{53.6f,54.2f,55.8f,57.2f,59},{-2,-2,-4,-2,3}};return rail(t,la(t),dx(t),dy(t),.7f);},[=](float t,V c){V h=to(c,sh(HERO,t+.09f)),e=to(c,t<tK6?(sh(E6,t+.09f)*.6f+sh(G1,t+.09f)*.4f):t<57.3f?wreckP(DT[2],t-tK6):sh(X1,t+.09f));return lim(h,nrm(mix(h,e,.44f)),7.f);},nr,{7.4f,.84f,3.4f,.18f},54.10f);}}
static Cam camera(float t){static bool ok=false;if(!ok){
#pragma omp critical(cams)
 if(!ok){CT.resize(NSH);for(int k=0;k<NSH;k++)CT[k]=mkCam(k);ok=true;}}
 int s=curS(t);static const Crv f3{{24.1f,26,27.6f,29.3f},{50,48,52,56}},f8{{47,48.2f,48.7f,49.4f,50.5f},{52,54,62,60,54}};const float A[NSH]={54,58,60,0,42,56,44,58,0,56,46,58},B[NSH]={58,60,64,0,46,58,46,56,0,60,48,60};float u=clp((t-SHT[s].a)/(SHT[s].b-SHT[s].a));float f=s==3?f3(t):s==8?f8(t):mix(A[s],B[s],u);Cam cw=camOf(CT[s],t,f,s<4?.9f:1.15f,s);cw.fov=min(88.f,cw.fov*((s==4||s==6||s==10)?1.40f:1.22f));return cw;}
