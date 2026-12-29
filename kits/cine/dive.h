#pragma once
#include "space_world.h"
// ================= one unbroken take: the weapon planet from space, the chase bursts past the lens, and we go down with them, through the air, between the towers =================
enum{HERO,G1,G2,E4,E5,E6,NS};
static const ShipDef SDEF[NS]={{M_HERO,true,.85f},{M_WING,true,.82f},{M_WING,true,.82f},{M_EN,false,.88f},{M_EN,false,.88f},{M_EN,false,.88f}};
const float DEND=15.6f;static const Shot SHT[]={{0,DEND}};const int NSH=1;inline int shotAt(float){return 0;}inline int curS(float){return 0;}
static vector<Sim>SM;static vector<CamT>CT;static V XC0,XF0,XR0,XU0,XV0,UD0;static float L0;static const float TP[NS]={5.46f,5.68f,5.94f,6.36f,6.62f,6.92f};
static Cam camera(float);static M3 QG; // the gun stands a little further on than the place where he comes down
inline V rotP(V p){return PC+QG*(p-PC);}
static Pose pose(int i,float t){return poseOf(SM[i],t);}inline bool gone(int,float){return false;}inline bool hid(int i,float t){return t<4.6f||(i==E6&&t>8.4f&&t<12.6f);}inline float thr(int i,float t){return smf(SM[i].TH,t)*1.25f;}inline float gee(int i,float t){return t>12?smf(SM[i].G,t):0;}
struct Big{int m,s;float sc;V p,v,h;float roll;};static vector<Big>BS;
inline float chg(float t){return .55f+.45f*sst(0,7.5f,t);}
inline float pls(float s,float t){float x=s/2600.f-t*.62f;x-=floorf(x);return expf(-powf((x-.5f)/.13f,2.f));}
// ---- the way down: a line across the city, and a distance from it that melts away; so everything grows evenly, faster and faster
static Rail RL;static float SA0;const float VF=660,TL0=12.9f; // speed over the city; the moment he is down
static vector<float>KI;inline float kk(float t){return .022f+1.16f*sst(5.6f,8.7f,t);}
inline float LL(float t){float f=clp((t+3)*200,0,KI.size()-2);int n=f;return L0*expf(-mix(KI[n],KI[n+1],f-n));}
inline V Fc(float t){float s=SA0+VF*(t-TL0);if(s>=0)return W(RL.at(min(s,RL.S-4)));V a=RL.at(0);return W(V(a.x,a.y-s*.05f,a.z+s));}
inline V UL(){return chart(V(0,0,-9700)).m.y;}
inline V Cc(float t){return Fc(t)+nrm(UD0+UL()*(.40f*sst(5.5f,8.8f,t)))*LL(t);}
static void frameOf(V c,V look,V up,V&f,V&r,V&u){f=nrm(look-c);r=nrm(cross(up,f));u=cross(f,r);}
static M3 basis(float t){V v=nrm(Cc(t+.04f)-Cc(t-.04f)),f=nrm(mix(XF0,v,sst(5.6f,7.8f,t)));V up=nrm(Cc(t)-PC);V r=nrm(cross(up,f));return{r,cross(f,r),f};}
inline float hc(float t){return len(Cc(t)-PC)-RP;}
inline float AB(float t){return 1-sst(logf(800.f),logf(14000.f),logf(max(60.f,hc(t))));} // how much we are in the air
static float gAB=0;
static Pose bigP(const Big&b,float t){Pose o;o.p=b.p+b.v*t;o.vel=b.v;V f=b.h,u=nrm(o.p-PC);V r=nrm(cross(u,f));u=cross(f,r);M3 R=rotAxis(f,b.roll);o.m={R*r,R*u,f};return o;}
static void fleet(){auto add=[](int m,float sc,V q,V w,float roll){V p=XC0+XR0*q.x+XU0*q.y+XF0*q.z,v=XR0*w.x+XU0*w.y+XF0*w.z;BS.push_back({m,0,sc,p,v+XV0,nrm(v),roll});};
 add(M_BAT,2.3f,V(1650,700,-450),V(-190,-70,1250),-.12f);add(M_BAT,2.1f,V(-6100,-250,12500),V(560,-150,1050),.10f);
 for(int i=0;i<4;i++)add(M_X0+9,4.2f,V(-3300.f-i*1150,-2650.f+i*130,8600.f+i*2200),V(430,90,760),.04f);
 add(M_X0+10,3.4f,V(-10800,5200,22000),V(900,-420,1500),0);add(M_BAT,2.0f,V(13900,2500,31000),V(-1250,-330,1900),0);
 // the ones he tears past on the way down
 auto way=[](int m,float sc,float t,float x,float y,float roll){M3 B=basis(t);V p=Cc(t)+B.x*x+B.y*y;V h=nrm(B.z*.8f+B.x*(x>0?-.35f:.35f));BS.push_back({m,0,sc,p-h*(260.f*t),h*260.f,h,roll});};
 way(M_BAT,2.0f,7.75f,-900,-520,.08f);way(M_BAT,1.5f,8.75f,1500,-420,-.10f);way(M_BAT,1.1f,9.55f,-560,-190,.06f);way(M_BAT,.62f,10.35f,330,-120,-.05f);way(M_BAT,.40f,11.05f,-190,-62,.04f);}
// ---- ships: flown in calm air first, then carried along with the dive
static Sim carry(int i,const function<V(float)>&r){Sim S=simulate(i,[=](float t){V q=r(t);return V(q.x,q.y,q.z+330*t);},260,400);for(size_t n=0;n<S.W.size();n++){float t=TA+n/FHZ;V c=Cc(t);M3 B=basis(t);V q=S.A[n]-V(0,0,330*t);S.W[n]=c+B*q;S.F[n]=B*S.F[n];S.U[n]=B*S.U[n];}return S;}
static V route(int i,float t){float q=t-TP[i];static const V OF[NS]={V(-9,-6,0),V(24,9,0),V(-34,13,0),V(8,15,0),V(-21,-3,0),V(33,-9,0)},LF[NS]={V(0,-7,64),V(21,2,58),V(-25,-1,70),V(-12,4,38),V(15,9,47),V(4,14,-34)};float s1=i<3?190:215,s2=i<3?.25f:.22f;float a=max(0.f,q);V o=OF[i];o.z=q<0?s1*q:s1*q/(1+s2*q);o.y-=24.f*a*a/(1+.5f*a);o.x+=6*a*(i==1?1.5f:i==2?-1.5f:.4f);float w=sst(6.9f+.12f*i,9.3f+.2f*i,t);V e=mix(o,LF[i],w);float am=i<3?1.f:1.2f,k=sst(.05f,.8f,a);float j=mix(1.f,1.5f,sst(11,13,t));return e+V(jk(t,.62f,14*am*j,i*5+1)*k,jk(t,.58f,8*am*j,i*5+2)*k,jk(t,.4f,7,i*5+3)*k);}
struct DB{float t;V o,d;int from;};static vector<DB>DBS; // bolts fired while everything falls together
static void sceneInit(){span(-1.2f,DEND+1.2f);gunFrame();makeTiles();QG=rotAxis({1,0,0},6500/60000.f);for(auto&t:TL){t.I.o=rotP(t.I.o);t.I.r=mul(QG,t.I.r);t.d=QG*t.d;}gGO=rotP(gGO);gAX=QG*gAX;gGM=mul(QG,gGM);
 SUN=nrm(V(-.80f,.24f,.42f));SUNC=V(2.5f,2.1f,1.75f);BPd=gAX;BPr=.155f;hazeSky=0;airFar=1e9;airSun=0;dustOn=0;vapOn=0;LMAX=170;WSF=1500;GLR=.6f;
 RL.make({{0,900,-15000},{0,700,-13600},{-10,520,-12300},{-40,390,-11300},{-55,300,-10500},{-20,240,-9700},{45,196,-8950},{70,170,-8250},{20,154,-7550},{-45,146,-6850},{-60,146,-6150},{-20,150,-5450},{10,160,-4700},{10,180,-3900}});{float b=1e9;for(float s=0;s<RL.S;s+=2){float d=fabsf(RL.at(s).z+9700);if(d<b){b=d;SA0=s;}}}
 V gu=nrm(V(0,1,0)-gAX*gAX.y),gr=nrm(cross(gu,gAX));auto ev=[](const char*n,float d){const char*e=getenv(n);return e?(float)atof(e):d;};
 XC0=gGO+gAX*-ev("D0",112000)+gu*ev("H0",44000)+gr*ev("S0",-26000);frameOf(XC0,XC0+nrm(nrm(gGO-XC0)*ev("K0",.58f)+gAX*(1-ev("K0",.58f)))*1e5f+gu*ev("L0",-9000),nrm(XC0-PC),XF0,XR0,XU0);
 {double s=0;for(int n=0;n<4200;n++){KI.push_back(s);s+=kk(-3+n/200.f)/200.;}float z=KI[600];for(auto&k:KI)k-=z;}L0=len(XC0-Fc(0));UD0=nrm(XC0-Fc(0));XV0=(Cc(5)-Cc(0))/5.f;fleet();
 for(float t:{0.f,5.f,7.f,8.f,9.f,10.f,11.f,12.f,13.f,14.f,15.f})fprintf(stderr,"t %.0f height %.0f m speed %.0f in the air %.2f\n",t,hc(t),len(Cc(t+.05f)-Cc(t-.05f))*10,AB(t));
 SM.resize(NS);FLAT=true;for(int i=0;i<NS;i++)SM[i]=carry(i,[=](float t){return route(i,t);});FLAT=false;
 // who fires when, while they fall
 Rng g(5);auto bst=[&](int a,int b,float t0,float t1,float r,float err){for(float t=t0;t<t1;t+=r*g.r(.8f,1.25f))for(int q=0;q<2;q++){float tq=t+q*.055f;M3 B=basis(tq);auto loc=[&](V p){V e=p-Cc(tq);return V(dot(e,B.x),dot(e,B.y),dot(e,B.z));};Pose p=pose(a,tq);V o=loc(p.p+p.m*muzzle(SDEF[a].mesh,SDEF[a].sc,q)),to=loc(pose(b,tq+.12f).p);V m=to-o;float l=len(m);V d=nrm(m+nrm(V(g.r(-1,1),g.r(-1,1),g.r(-1,1)))*err);(void)l;DBS.push_back({tq,o,d,a});}};
 bst(E4,HERO,6.02f,6.75f,.10f,7);bst(E5,G1,6.62f,7.05f,.11f,8);bst(E4,HERO,7.05f,7.6f,.10f,7);bst(E6,G2,6.95f,7.5f,.11f,9);bst(E5,HERO,7.35f,7.95f,.11f,8);bst(E4,HERO,8.4f,9.0f,.11f,7);bst(E5,HERO,9.3f,9.8f,.11f,7);bst(E4,HERO,10.9f,11.5f,.10f,6);bst(E5,G1,11.5f,12.0f,.10f,6);bst(E4,HERO,12.3f,12.95f,.10f,6);bst(E5,HERO,13.2f,13.8f,.10f,6);bst(E6,HERO,13.6f,14.1f,.11f,7);bst(E4,HERO,14.3f,14.95f,.10f,6);bst(E5,G2,15.0f,15.6f,.10f,7);
 if(getenv("DEV"))for(auto&b:DBS){V c=camera(b.t).p;Pose p=pose(b.from,b.t);Cam K=camera(b.t);V z=nrm(K.look-K.p),x=nrm(cross(K.up,z));float d=len(p.p-c);printf("L %.3f 1 %.1f %.2f %.1f %.3f 1.00\n",b.t,d,dot(p.p-c,x)/max(d,1.f),min(d,14.f),b.t);}}
static void sceneMeshes(){worldMeshes();heroMesh(ME[M_HERO]);wingMesh(ME[M_WING]);wingBits(ME[M_WING]);enemyMesh(ME[M_EN],false);battleship(ME[M_BAT]);{Mesh&m=ME[M_BAT];for(size_t f=0;f<m.K.size();f++)if(m.K[f]!=3)m.C[f]=m.C[f]*V(.74f,.88f,1.10f);else if(m.C[f].z>2.f)m.C[f]=V(3.4f,1.15f,.42f);}cruiserMesh(ME[M_X0+8]);freighter(ME[M_X0+9]);liner(ME[M_X0+10]);
 for(int i=0;i<4;i++)tower(ME[M_X0+30+i],i);for(int i=0;i<6;i++){landmark(ME[M_X0+34+i],i);scaleM(ME[M_X0+34+i],2.6f);}for(int i=0;i<5;i++)girder(i);}
static void burst(int,int,float,float,float,float);static void sceneShots(){}static void sceneBooms(){}
// ---- the place where he comes down
const float LX=6400,LZ0=-17200,LZ1=-4300;static bool landing(V p){V c=unchart(p);return fabsf(c.x)<LX&&c.z>LZ0&&c.z<LZ1;}
static void sceneStatic(){vector<V>ex;for(auto&t:TL){if(landing(t.I.o)){ex.push_back(t.I.o);continue;}addInst(SS,IS,t.I);}addInst(SS,IS,gunI());{Inst p=pitI();p.o=rotP(p.o);p.r=mul(QG,p.r);addInst(SS,IS,p);}addInst(SS,IS,{M_X0+7,{V(1,0,0),V(0,1,0),V(0,0,1)},PC,1,1});
 // nothing may stand in the way of the ships or the camera
 vector<V>way;for(float t=9.5f;t<DEND+.3f;t+=.02f){way.push_back(unchart(camera(t).p));for(int i=0;i<NS;i++)if(!hid(i,t))way.push_back(unchart(pose(i,t).p));}auto freeW=[&](float x,float z,float hw,float h){for(auto&p:way)if(p.y<h+22&&fabsf(p.x-x)<hw+12&&fabsf(p.z-z)<hw+16)return false;return true;};auto ext=[&](int m,float&R,float&H){R=1;H=1;for(auto&q:ME[m].P){R=max(R,max(fabsf(q.x),fabsf(q.z)));H=max(H,q.y);}};
 int n=0;auto rx=[&](float z){float b=1e9,x=0;for(float s=0;s<RL.S;s+=20){V q=RL.at(s);if(fabsf(q.z-z)<b){b=fabsf(q.z-z);x=q.x;}}return x;};
 for(int j=int(LZ0/100)-3;j<int(LZ1/100)+3;j++){float z=j*100+50,cxz=rx(z);for(int i=-67;i<67;i++){V p(i*100+50,0,z);V w=W(p);bool in=false;for(auto&e:ex){V d=e-w;d.y=0;if(fabsf(d.x)<470&&fabsf(d.z)<470){in=true;break;}}if(!in)continue;uint32_t q=hsh(i,j,5);float dn=fabsf(p.x-cxz);bool pl=h01(i/4,j/4,5)<.10f&&dn>200;Inst I=place(pl?M_X0+q%4:M_CITY+q%17,V(p.x,h01(i,j,4)*(pl?1:5),p.z),(q>>8)%4*PI/2,q,.42f+.30f*h01(i,j,1));if(!pl)I.r.y=I.r.y*(dn<200?.75f:h01(i,j,9)<.12f?2.4f:1.2f);addInst(SS,IS,I);n++;
  float ed=min(LX-fabsf(p.x),min(p.z-LZ0,LZ1+900-p.z))/2600.f;float fd=dn<700?1.f:sst(.15f,.95f,ed+.9f*(vn(V(p.x/900,3,p.z/900))-.5f));if(dn>150&&h01(i,j,22)<(dn<1300?.11f:.045f)*fd){Inst T=place(M_X0+30+q%4,V(p.x,0,p.z),(q>>4)%4*PI/2,q,.52f);float f=(dn<420?.5f:.62f)+.6f*h01(i,j,23);T.r=scl(T.r,f);float R,H;ext(M_X0+30+q%4,R,H);if(freeW(p.x,p.z,R*f,H*f))addInst(SS,IS,T);}
  if(dn>220&&h01(i,j,24)<.012f){float R,H;ext(M_X0+34+q%6,R,H);if(freeW(p.x,p.z,R,H))addInst(SS,IS,place(M_X0+34+q%6,V(p.x,1,p.z),(q>>4)%6,q,.6f));}}}
 // towers right beside his line, and bridges over it
 {Rng g(4711);for(int e=-1;e<=1;e+=2)for(float s=max(20.f,SA0-1900)+g.r(0,60);s<RL.S;s+=g.r(55,125)){V p=RL.at(s);int m=M_X0+30+g.i(4);float R=1,H=1;for(auto&q:ME[m].P){R=max(R,max(fabsf(q.x),fabsf(q.z)));H=max(H,q.y);}float hw=g.r(12,24),h=p.y+(g.u()<.35f?g.r(-30,-12):g.r(40,260));V o=RL.off(s,e*(30+hw+g.r(0,26)),0);Inst I=place(m,V(o.x,-1,o.z),g.i(4)*PI/2+g.r(-.1f,.1f),(uint32_t)g.i(9999),.62f);I.r={I.r.x*(hw/R),I.r.y*(h/H),I.r.z*(hw/R)};if(freeW(o.x,o.z,hw,h))addInst(SS,IS,I);}
  for(float q:{900.f,1330.f,1780.f}){V p=RL.at(SA0+q);for(auto&w:way)if(fabsf(w.z-p.z)<9)p.y=max(p.y,w.y+14);V T=RL.tan(SA0+q);Inst I=place(M_BRG+int(q)%5,V(p.x,p.y+44,p.z),atan2f(T.x,T.z),7,1);addInst(SS,IS,I);}}
 fprintf(stderr,"the place he lands in: %d blocks\n",n);}
static void sceneDyn(float t){float A=gAB=AB(t),h=hc(t);hazeSky=1.05f*A;airSun=A;dustOn=t>11.3f?A:0;vapOn=t>12.f;SUNC=mix(V(1.25f,1.0f,.82f),V(2.5f,2.1f,1.75f),sst(logf(1500.f),logf(40000.f),logf(max(60.f,h))));
 dyn(t,[&](float q){return Inst{M_FOC,mul(scl(gGM,GSC),rotAxis({0,0,1},.05f*q)),gGO+gAX*(old::FRS*GS*GSC),3,1};});
 for(auto&b:BS){V p=bigP(b,t).p;if(len(p-Cc(t))>2.5e5f)continue;dyn(t,[&](float q){Pose p=bigP(b,q);return Inst{b.m,scl(p.m,b.sc),p.p,(uint32_t)b.m*7,b.m==M_BAT?.55f:.8f};});}
 float Q=chg(t);for(int r=0;r<9;r++){float x=(-1250+r*340.f)*GSC;float I=Q*(.35f+1.2f*pls(x,t));for(int k=0;k<4;k++){float a=PI/4+k*PI/2,R=(r<6?1230:900)*GSC;LT.push_back({gGO+gAX*x+gGM.x*(cosf(a)*R)+gGM.y*(sinf(a)*R),CH*(4.6e4f*GSC*GSC*I),90*GSC});}}}
static bool sceneSurf(const Hit&h,Surf&s,float fp){int M=h.I->m;if(h.k==3&&(M==M_GUN||M==M_FOC||M==M_PIT)&&h.col.y>.9f){float z=h.op.z*GSC,hot=h.col.x;float q=M==M_PIT?.55f+.35f*pls(0,gT):chg(gT)*(.35f+1.6f*pls(M==M_FOC?6200.f:z,gT));V c=mix(CH,V(1.f,.42f,.20f),clp(q*.42f))*(q*4.4f*hot);s.a=V(.02f);s.e=c;s.sp=.03f;s.ro=.6f;return true;}
 if(M==M_BAT||M==M_X0+8||M==M_X0+9||M==M_X0+10){s.sp=.05f;s.ro=.45f;if(h.k==3){s.a=V(.02f);s.e=h.col*1.5f;return true;}if(M==M_BAT)return false;V p=h.op;float a=vn(p*(1/38.f)),b=vn(p*(1/7.f)+V(3,1,2)),c=vn(V(p.x*.09f,p.y*.09f,p.z*.004f)+V(8,2,1));s.a=h.col*V(.80f,.90f,1.06f)*((.62f+.55f*a)*(.82f+.36f*b)*(.78f+.40f*c));return true;}
 if(((M>=M_CITY&&M<M_HERO)||(M>=M_X0&&M<M_X0+4))&&len(h.I->r.x)<2.5f)return false; // the part of the city he lands in is the real one
 if(M>=M_X0+30&&M<M_X0+40)return false;
 bool k=worldSurf(h,s,chg(gT));
 // close to the ground every block needs its own windows, and the fields their lines of lamps
 bool city=M>=M_CITY&&M<M_HERO,pl=M>=M_X0&&M<M_X0+4;if(k&&h.k!=3&&(city||pl)){float ks=len(h.I->r.x);V p=h.op*ks;float E=cityE(h.p);bool side=fabsf(h.on.y)<.6f;uint32_t bq=hsh(int(h.col.x*40000),int(h.col.z*40000),h.I->seed&1023);if(city&&side){float bl=.10f+3.2f*powf((bq&1023)/1023.f,4.f);float pr=clp((.034f+E*.115f)*bl,0,.42f);float lv=max(0.f,log2f(max(1e-3f,fp*.9f/13.f)));int l0=floorf(lv);float fr=lv-l0;fr=sst(.3f,.7f,fr);V e;for(int q=0;q<2;q++){float wt=q?fr:1-fr;if(wt<=0)continue;float m=powf(2.f,l0+q),cs=13.f*m,ch=16.f*m;float uu=(fabsf(h.on.x)>fabsf(h.on.z)?p.z:p.x)/cs+.31f,vv=p.y/ch;int iu=floorf(uu),iv=floorf(vv);float pq=pr/(1+.35f*(l0+q));if(h01(iu,iv+(bq&4095),7+l0+q)>=pq)continue;if(m<1.5f&&!(uu-iu>.18f&&uu-iu<.82f&&vv-iv>.25f&&vv-iv<.80f))continue;float hq=h01(iu,iv,bq&511);V c=hq<.62f?V(1.f,.60f,.27f):hq<.92f?V(.78f,.90f,1.f):V(.28f,.88f,.95f);e+=c*(wt*(.6f+2.8f*powf(h01(iv,iu,bq&127),2.f))*2.6f);}s.e=e;}
  else if(city)s.e=s.e*.25f;else{float g=pl?96.f:80.f;float ax=p.x/g,az=p.z/g;float fx=fabsf(ax-roundf(ax))*g,fz=fabsf(az-roundf(az))*g;float w=max(2.2f,fp*.6f);float dt=24;float px=p.x/dt,pz=p.z/dt;float ex=fabsf(px-roundf(px))*dt,ez=fabsf(pz-roundf(pz))*dt;float l=0;if(fz<w&&ex<w&&h01(int(roundf(az)),h.I->seed&255,3)<.35f)l=1;if(fx<w&&ez<w&&h01(int(roundf(ax)),h.I->seed&255,4)<.35f)l=1;V c=h01(int(roundf(ax)),int(roundf(az)),h.I->seed&63)<.6f?V(1.f,.62f,.28f):V(.7f,.88f,1.f);s.e=s.e*.3f+c*(l*3.2f*min(1.f,2.2f*2.2f/(w*w)*2.5f)*(.45f+E));}if(true){s.a=s.a*V(.52f,.58f,.68f);return true;}}if(k&&(M<M_HERO||M>=M_X0)){s.e=s.e*(.62f);s.a=s.a*V(.84f,.92f,1.04f);}return k;}
// ---- what the air does to them: fire on the noses, streaks past the lens, mist; and the bolts of the fall
static void diveFx(float t,const Cam&K,V X,V Y,V Z,Spl S){float he=sst(8.55f,9.45f,t)*(1-sst(10.7f,11.6f,t));M3 B=basis(t);V C=Cc(t);
 if(he>.01f)for(int i=0;i<NS;i++){if(hid(i,t))continue;Pose p=pose(i,t);float k=SDEF[i].sc,fl=.82f+.18f*n1(t*31,i*3)+.10f*n1(t*67,i*3+1);V n=p.p+p.m.z*(6.2f*k);float h2=he*fl*mix(.30f,1.f,sst(24,72,len(n-K.p)));S(n,n-p.m.z*(15*k),1.5f*k,3.4f*k,V(2.4f,1.05f,.42f)*(.42f*h2),V(1.7f,.45f,.16f)*(.20f*h2));S(n-p.m.z*(4*k),n-p.m.z*(56*k),2.8f*k,7.5f*k,V(1.5f,.42f,.20f)*(.05f*h2),V(.8f,.16f,.20f)*(.003f*h2));S(n,n,1.0f*k,1.0f*k,V(3.4f,2.4f,1.5f)*(.55f*h2),V(3.4f,2.4f,1.5f)*(.55f*h2));
  for(int q=0;q<16;q++){Rng g(q*37+i*501+int(t*18)*7);float a=g.r(0,6.28f),r=g.r(.7f,3.6f)*k,z0=g.r(-2,5)*k,l=g.r(9,34)*k;V o=p.p+(p.m.x*cosf(a)+p.m.y*(sinf(a)*.55f))*r+p.m.z*z0;S(o,o-p.m.z*l,.05f,.12f,V(3.0f,1.5f,.65f)*(.55f*h2*g.u()),V(1.6f,.4f,.12f)*(.02f*h2));}}
 // streaks: thin air first, then mist
 float st=sst(7.9f,9.2f,t)*(1-sst(11.7f,12.6f,t));if(st>.01f)for(int i=0;i<170;i++){Rng g(i*91+3);float pe=g.r(.16f,.42f),q=t/pe+g.u();float ci=floorf(q);q-=ci;Rng g2(i*91+3+int(ci)*7919);float a=g2.r(0,6.28f),r=g2.r(5,46);float z=mix(190.f,3.f,q);V o=K.p+Z*z+X*(cosf(a)*r)+Y*(sinf(a)*r);V d=(B.z*-1.f)*(5+16*st);float b=sst(0,.25f,q)*st*.5f;V c=mix(V(.34f,.44f,.66f),V(1.5f,.62f,.26f),he*.75f)*(b*g2.r(.15f,.9f));S(o,o+d,.035f+z*.00035f,.02f,c,c*.1f);}
 // clouds: thin mist in layers, he falls through them
 for(int i=0;i<70;i++){Rng g(i*57+9);float ti=g.r(9.7f,11.9f);M3 b=basis(ti);float hh=hc(ti);V p=Cc(ti)+b.x*(g.r(-1,1)*hh*1.1f)+b.y*(g.r(-.5f,.6f)*hh*.5f);float ds=len(p-K.p);if(dot(p-K.p,Z)<0)continue;float R=hh*g.r(.05f,.16f);float f=sst(hh*.05f,hh*.55f,ds)*(1-sst(hh*4.f,hh*9.f,ds));if(f<=0)continue;V c=V(.070f,.092f,.140f)*(.13f*f);V w=b.x*(R*g.r(.6f,1.8f));S(p-w,p+w,R,R*.8f,c,c);}
 // bolts
 for(auto&b:DBS){float q=t-b.t;if(q<0||q>.62f)continue;const float sp=900;V p=C+B*(b.o+b.d*(q*sp));V d=B*b.d;float ds=len(p-K.p);float L=min(17+ds*.030f,q*sp),w=.085f+ds*.00042f;float nd=1e9;for(int e=0;e<=8;e++)nd=min(nd,len(p-d*(e*L/8)-K.p));float nf=sst(3,12,nd)*(1-sst(380,560,ds));if(nf<=0)continue;V tl=p-d*L;S(tl,p,w*2.8f,w*3.6f,V(1.5,.14,.05)*(.08f*nf),V(1.5,.14,.05)*(1.1f*nf));S(mix(tl,p,.35f),p,w*.8f,w*1.15f,V(.5,.06,.03)*nf,V(7,3.6,2.6)*nf);S(p,p,w*8+.5f,w*8+.5f,V(1.5,.2,.08)*(.12f*nf),V(1.5,.2,.08)*(.12f*nf));if(q<.055f){Pose f=pose(b.from,t);V m=C+B*b.o;float k=1-q/.055f,r=.30f+ds*.0035f;S(m,m,r,r,V(4.2,1.5,.7)*(.9f*k),V(4.2,1.5,.7)*(.9f*k));S(m,m+f.m.z*(3.2f+ds*.012f),r*.55f,r*.12f,V(4.2,1.5,.7)*k,V(1.9,.4,.15)*(.2f*k));}}}
static void sceneOverlay(float t,const Cam&K,V X,V Y,V Z,Spl S){int s=curS(t);(void)Y;float Q=chg(t);
 // the light in the gun shines in the thin air round it; it gathers in front of the mouth
 V mu=gGO+gAX*(old::FRS*GS*GSC);float f=Q*(.55f+.9f*pls(6200.f,t));float fl=.93f+.07f*n1(t*17,3);S(mu,mu,900,900,CH*(.75f*f*fl),CH*(.75f*f*fl));S(mu,mu,360,360,V(1.9f,.95f,.55f)*(.9f*f*fl),V(1.9f,.95f,.55f)*(.9f*f*fl));S(mu,mu,3600,3600,CH*(.09f*f),CH*(.09f*f));S(gGO,gGO,8200,8200,CH*(.055f*Q),CH*(.055f*Q));S(gGO-gAX*1500.f,mu,1500,900,CH*(.05f*f),CH*(.09f*f));
 // sparks of light pulled in from all sides
 for(int i=0;i<150;i++){Rng g(i*53+11);float pe=g.r(.9f,1.7f),q=t/pe+g.u();q-=floorf(q);V d=nrm(V(g.r(-1,1),g.r(-1,1),g.r(-1,1))+gAX*.45f);float R=g.r(4200,8200);auto at=[&](float x){float k=1-x*x;return mu+rotAxis(gAX,1.5f*x*x)*d*(R*k+250);};float k=sst(0,.25f,q)*(1-sst(.94f,1,q));S(at(max(0.f,q-.035f)),at(q),22,44,CH*(.25f*k*Q),V(2.2f,.85f,.42f)*(.85f*k*Q));}
 // engines and running lights of the big ships
 for(auto&b:BS){(void)s;Pose p=bigP(b,t);auto glow=[&](V o,float r,V c,float len){V a=p.p+(p.m*o)*b.sc;float fc=sst(-.05f,.7f,dot(nrm(K.p-a),-p.m.z));float R=r*b.sc,ds=len>0?1:1;(void)ds;S(a,a-p.m.z*(len*b.sc),R*.8f,R*.25f,c*.55f,c*.03f);S(a,a,R*1.5f,R*1.5f,c*(.40f*fc+.05f),c*(.40f*fc+.05f));S(a,a,R*4.5f,R*4.5f,c*(.05f*fc),c*(.05f*fc));};
  const V rd(1.9f,.42f,.14f),bl(.55f,.95f,2.0f);if(b.m==M_X0+8)for(int i=-1;i<=1;i++)for(int j=0;j<2;j++)glow(V(i*56.f,j*50-25.f,-738),17,rd,85);else if(b.m==M_BAT){for(int i=-1;i<=1;i++)glow(V(i*46.f,-8,-706),15,rd,105);for(int i=-1;i<=1;i+=2)glow(V(i*158.f,-16,-696),12,rd,80);}else if(b.m==M_X0+9)for(int i=-1;i<=1;i+=2)glow(V(i*8.f,0,-133),6,bl,38);else glow(V(0,0,-311),9,bl,55);}
 diveFx(t,K,X,Y,Z,S);}
inline float shipKey(V){return mix(1.05f,.62f,gAB);}static V ambAt(V n,V up,V P,bool sk){V a=spaceAmb(n,P);float h=len(P-PC)-RP;if(h>6000){float b=.5f-.5f*dot(n,nrm(P-PC));a+=V(.010f,.013f,.020f)*(sk?1.f:.5f+b);}float su=.5f+.5f*dot(n,up);return mix(a,mix(V(.030f,.032f,.040f),V(.036f,.050f,.082f),su)*.95f,gAB);}
static void airAt(V p,float&d,V&c){shellAir(p,d,c);if(gAB>.004f){float a=max(0.f,len(p-PC)-RP),e=.000085f*expf(-a/300)*gAB;c=(c*d+V(.030f,.044f,.074f)*e)/(d+e+1e-12f);d+=e;}}
static float winK(const Hit&h){int m=h.I->m;if(m>=M_X0+30&&m<M_X0+34)return .55f;return m>=M_CITY&&m<M_HERO?.85f:1.f;}inline float emK(V p){return len(p-PC)>RP+6000||landing(p)?1.f:cityE(p);}inline V sceneGrade(V c){return c*sst(.05f,1.25f,gT);}
static CamT mkCam(int){return craft([=](float t){return Cc(t);},[=](float t,V c){float w=sst(5.7f,8.0f,t);V a=nrm(XF0+XR0*(.010f*(t-2))+XU0*(-.012f*(t-2)));V b=nrm(Fc(t+1.5f)+UL()*(mix(9000.f,20.f,sst(8,12.4f,t)))-c);V d=nrm(mix(a,b,w));if(t<6.1f)return d;V h=nrm(smp(SM[HERO].W,min(t+.09f,TEND-.05f))-c);return lim(h,d,mix(20.f,8.f,sst(6.1f,8.1f,t)));},{},{8.f,.92f,3.f,0},0,0);}
static Cam camera(float t){static bool ok=false;if(!ok){
#pragma omp critical(cams)
 if(!ok){bool fl=FLAT;FLAT=true;CT.resize(NSH);CT[0]=mkCam(0);for(int n=0;n<FN;n++)CT[0].U[n]=nrm(CT[0].P[n]-PC);FLAT=fl;ok=true;}}
 static const Crv FV{{0,4,5.4f,8.2f,10.5f,12.6f,15.6f},{62,60,60,68,76,74,70}};float A=AB(t);Cam c=camOf(CT[0],t,FV(t),mix(.30f,1.0f,A),31);float sh=0;for(int i=0;i<NS;i++){float e=t-TP[i];sh+=(i%3?.6f:1.f)*(e<0?expf(e*9):expf(-e*4.5f));}sh+=1.25f*sst(8.3f,9.7f,t)*(1-sst(11.0f,12.2f,t))+.9f*expf(-powf((t-12.3f)/.35f,2.f));
 // he banks: the world leans with him once we are down
 float bk=.16f*n1(t*.62f+13.7f*6,41)*sst(11.5f,13,t);V d=nrm(c.look-c.p),r=nrm(cross(c.up,d)),y=cross(d,r);c.up=nrm(y+r*bk);d=nrm(d+r*(.0055f*sh*n1(t*19,3))+y*(.0060f*sh*n1(t*22,5)));c.look=c.p+d*100;return c;}
