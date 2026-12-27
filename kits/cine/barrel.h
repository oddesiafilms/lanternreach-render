#pragma once
#include "gunparts.h"
#include "heavy.h"
// ================= inside the gun: a barrel of turning rings, then the firing chamber with the core on its arm. z runs toward the mouth, metres, no curvature =================
enum{HERO,LD,NS};
static const ShipDef SDEF[NS]={{M_HERO,true,1.12f},{M_LEAD,false,1.7f}};
static const Shot SHT[]={{122.97f,126.58f},{126.58f,128.88f},{128.88f,131.69f},{131.69f,132.98f}};
const int NSH=4;inline int shotAt(float t){int k=0;for(int i=0;i<NSH;i++)if(t>=SHT[i].a-1e-4f)k=i;return k;}inline int curS(float t){return gShot>=0?gShot:shotAt(t);}
inline V upAt(V){return V(0,1,0);}inline V sideAt(V){return V(1,0,0);}
const float T0B=122.97f,SPD=330,RB=172,ZCH=2300,RCH=372,ZCORE=3000,ZMZ=3330,RCO=97,THIT=129.76f,TCORE=130.71f,TTOUCH=133.40f;static float TLD=132.40f;
const int NR=18;inline float ringZ(int k){return 130+124.f*k;}static bool bladed(int k){return k==3||k==6||k==8||k==11||k==13||k==16;}
static float RPH[NR],RTP[NR];inline float ringA(int k,float t){return RPH[k]+(k&1?-1:1)*(bladed(k)?.55f:.34f)*(t-RTP[k]);}
static Rail RL;static vector<Sim>SM;static vector<CamT>CT;static Odo OD;
// the core: once the arm is cut nothing holds it in the middle any more
inline V coreP(float t){float q=max(0.f,t-THIT);float k=max(0.f,t-TCORE);return V(18.5f*q*q,-2.6f*q*q,ZCORE+3.f*q+16.f*(1-expf(-k*2.2f)));}
inline V coreHitDir(){return nrm(V(-.42f,-.14f,-1));} // where the second shot goes in
inline float coreA(float t){float q=max(0.f,t-THIT);return -.075f*q*q;}
const float XCUT=-RCH+122; // where the arm breaks
inline V rail(float t,float lag,float r,float u){float s=OD(t-lag);return RL.off(s,r,u);}
static V route(int i,float t){float j=1-sst(129.2f,130.2f,t);if(i==HERO)return rail(t,0,j*(jk(t,1.1f,7,1)),j*(jk(t,1.0f,6,2)));
 static const Crv L{{122,124,127,129,131,132.6f},{.40f,.36f,.33f,.33f,.31f,.29f}};float k=sst(131.2f,132.3f,t);return rail(t,L(t),(9+jk(t,.8f,8,3))*(1-k)+4*k,(9+jk(t,.75f,7,4))*(1-k)+62*k);}
static Pose pose(int i,float t){Pose o=poseOf(SM[i],t);if(i==HERO)hgKick(t,o);if(i==LD&&t>TLD-.6f){float w=sst(TLD-.42f,TLD-.12f,t);V U=nrm(mix(o.m.y,V(-.8f,-.6f,0),w)),F=nrm(o.m.z+V(-.12f,-.42f,0)*(w)+o.m.x*(.05f*sinf(t*47)*w));V R=nrm(cross(U,F));o.m={R,cross(F,R),F};}return o;}
inline bool gone(int i,float t){return i==LD&&t>=TLD;}inline bool hid(int i,float t){return gone(i,t);}
inline float thr(int i,float t){return smf(SM[i].TH,t)*(i==HERO&&t>131.6f?1.35f:1.f);}inline float gee(int i,float t){return smf(SM[i].G,t);}
// surges of power overtake him on their way to the mouth, faster and faster
inline float chQ(float t){return mix(.75f,1.35f,sst(123,130.5f,t));}
inline float pulse(float s,float t){float per=t<129.f?.774f:.387f;float x=(t-122.97f)/per-s/1500.f;x-=floorf(x);return (x<.06f?x/.06f:expf(-(x-.06f)*4.2f));}
const V CH(1.f,.165f,.045f);
static void sceneInit(){FLAT=true;HG={126.80f,129.37f,130.53f};SUN=nrm(V(-.7f,.35f,-.6f));SUNC=V(0,0,0);airSun=0;BPd=V(0,0,1);BPr=.165f;span(119.6f,134.6f);LMAX=170;WSF=900;hazeSky=0;
 vector<V>c;static const Crv an{{-400,0,350,700,1050,1400,1750,2050,2300},{0,.2f,1.1f,2.5f,3.3f,5.0f,6.5f,7.4f,8.2f}},ra{{-400,0,200,700,1200,1700,2100,2300},{0,8,44,58,52,60,40,22}};for(float z=-500;z<=1780;z+=114){float a=an(z),r=ra(z);c.push_back(V(cosf(a)*r,sinf(a)*r,z));}
 c.push_back({51,38,1930});c.push_back({40,42,2110});c.push_back({12,30,2300});c.push_back({-28,6,2480});c.push_back({-77,-28,2680});c.push_back({-131,-64,2870});c.push_back({-162,-82,3010});c.push_back({-162,-80,3170});c.push_back({-142,-60,3340});c.push_back({-112,-26,3560});c.push_back({-84,8,3900});RL.make(c);
 auto near=[&](V p){float b=1e9,s0=0;for(float s=0;s<RL.S;s+=2){float d=len(RL.at(s)-p);if(d<b){b=d;s0=s;}}return s0;};float s0=near(c[4]);(void)s0;float s1=0;{for(float s=0;s<RL.S;s+=1)if(RL.at(s).z>=0){s1=s;break;}}OD.make(119,136,Crv{{119,129,131,134},{SPD,SPD,SPD,SPD+18}},s1,T0B);
 BIAS=[](float t){return mix(26.f,190.f,sst(125.3f,126.4f,t));};SM.resize(NS);for(int i=0;i<NS;i++)SM[i]=simulate(i,[=](float t){return route(i,t);},i==HERO?300:280);
 for(int k=0;k<NR;k++){float z=ringZ(k);RTP[k]=T0B+z/SPD;for(int n=1;n<FN;n++)if(SM[HERO].W[n-1].z<z&&SM[HERO].W[n].z>=z){RTP[k]=TA+n/FHZ;break;}V h=smp(SM[HERO].W,RTP[k]);RPH[k]=bladed(k)?atan2f(h.y,h.x)+PI/3:h01(k,5)*6.28f;}
 for(float t=131.6f;t<133.4f;t+=.004f){V p=smp(SM[LD].W,t)-coreP(t);if(p.z>-34){TLD=t;break;}}fprintf(stderr,"leader meets the arm at %.2f, hero passes the core at x %.0f y %.0f\n",TLD,RL.at(OD(132.06f)).x,RL.at(OD(132.06f)).y);
 DT.push_back({LD,TLD,.20f,V(-20,-26,0),1.5f,true,{},{},{},.7f});}
// ================= what is there =================
static void scaleM(Mesh&m,float s){for(auto&p:m.P)p=p*s;}
static V pr(float a,float r,float z){return V(cosf(a)*r,sinf(a)*r,z);}
static void segm(Mesh&m,float a0,float a1,float r0,float r1,float z0,float z1,V c,int k){V p[8];for(int i=0;i<8;i++){bool x=(i&3)==1||(i&3)==2,y=(i&3)>=2,z=i>=4;p[i]=pr(x?a1:a0,y?r1:r0,z?z1:z0);}m.hexa(p,c,k,true);}
static void ringMesh(Mesh&m,int id,bool blades){Rng g(id*71+400);const int N=48;auto&lp=LP[&m-&ME[0]];(void)lp;for(int i=0;i<N;i++){float a=2*PI*i/N,b=2*PI*(i+1)/N;bool key=i%6==0;float zz=key?13:i&1?9:10.5f,ri=key?113:125;segm(m,a+.004f,b-.004f,ri,RB+8,-zz,zz,metal(g,.08,.15),i%3?2:1);segm(m,a,b,130,RB,-7,7,metal(g,.05,.07),2);
  if(!key){segm(m,a+.012f,b-.012f,123.6f,125.2f,-4.6f,-1.4f,V(1,1,1),3);segm(m,a+.012f,b-.012f,123.6f,125.2f,1.4f,4.6f,V(1,1,1),3);}
  else{segm(m,a+.03f,b-.03f,112.0f,113.2f,-9,9,V(1,1,1),3);}
  for(int s=-1;s<=1;s+=2){float zf=s*(zz+.05f);if(!key&&i%2&&id%3==0)segm(m,a+.02f,b-.02f,136,137.6f,min(zf,zf+s*.5f),max(zf,zf+s*.5f),V(1,1,1),3);for(int q=0;q<4;q++){float u=mix(a,b,g.r(.1f,.9f)),w=g.r(.004f,.02f),r=g.r(132,162),h=g.r(1.5,7),d=g.r(.5,2.6);segm(m,u-w,u+w,r,r+h,min(zf,zf+s*d),max(zf,zf+s*d),metal(g,.07,.2),2);}}
  if(g.u()<.6f){float u=mix(a,b,g.r(.2f,.8f)),w=g.r(.006f,.02f);segm(m,u-w,u+w,ri-g.r(.8f,3.f),ri+1,-g.r(2,6),g.r(2,6),metal(g,.08,.2),2);}}
 if(blades)for(int k=0;k<3;k++){float a=k*2*PI/3;V d=pr(a,1,0),u(-d.y,d.x,0);const int S=5;for(int s=0;s<S;s++){float r0=mix(46.f,122.f,s/(float)S),r1=mix(46.f,122.f,(s+.94f)/S),w0=mix(5.5f,13.f,s/(float)S),w1=mix(5.5f,13.f,(s+1.f)/S);V q[8];for(int e=0;e<8;e++){bool x=(e&3)==1||(e&3)==2,y=(e&3)>=2,z=e>=4;float w=y?w1:w0;q[e]=d*(y?r1:r0)+u*(x?w:-w)+V(0,0,z?4.6f:-4.6f);}m.hexa(q,metal(g,.09,.15),2,true);
   for(int e=-1;e<=1;e+=2){V q2[8];for(int h=0;h<8;h++){bool x=(h&3)==1||(h&3)==2,y=(h&3)>=2,z=h>=4;float w=(y?w1:w0)*e;q2[h]=d*(y?r1-.6f:r0+.6f)+u*(w+(x?.5f:-.1f)*e)+V(0,0,z?1.1f:-1.1f);}m.hexa(q2,V(1,1,1),3,true);for(int h=0;h<5;h++){float z=g.r(.6,3);m.box(d*g.r(r0,r1)+u*g.r(-w0*.8f,w0*.8f)+V(0,0,e*4.9f),{z*g.r(.4f,1),z*g.r(.4f,1),.6f},metal(g,.08,.2),2,true);}}}
   m.box(d*44.6f,{1.6f,1.6f,2.6f},RD_*4.f,3,true);}}
static void cutArm(Mesh&all,Mesh&a,Mesh&b,float xc){size_t n=all.Q.size()/4;for(size_t f=0;f<n;f++){V p[4];float x=0;for(int j=0;j<4;j++){p[j]=all.P[all.Q[f*4+j]];x+=p[j].x/4;}Mesh&m=x<xc?a:b;for(int j=0;j<4;j++){float jag=9*(vn(V(p[j].y*.12f,p[j].z*.12f,3))-.5f);if(&m==&a)p[j].x=min(p[j].x,xc+jag);else p[j].x=max(p[j].x,xc+jag);}m.quad(p[0],p[1],p[2],p[3],all.C[f],all.K[f]);}}
static void sceneMeshes(){heavyMeshes();heroMesh(ME[M_HERO]);enemyMesh(ME[M_LEAD],true);
 for(int i=0;i<8;i++)bayG(ME[M_BAY+i],LP[M_BAY+i],SP[M_BAY+i],i+40,94);for(int i=0;i<8;i++)bayG(ME[M_BAY+8+i],LP[M_BAY+8+i],SP[M_BAY+8+i],i+60,202);
 for(int i=0;i<4;i++)ringMesh(ME[M_CR+i],i,false);for(int i=0;i<3;i++)ringMesh(ME[M_CR+4+i],i+4,true);
 for(int i=0;i<2;i++){old::canRing(ME[M_CB+i],i);scaleM(ME[M_CB+i],GS);}
 for(int i=0;i<6;i++){Mesh&m=ME[M_DEB+i];Rng q(i+90);if(i<4)m.loft({{-1,0,0,q.r(.1,.5),q.r(.1,.4),2.5},{-.2,q.r(-.2,.2),0,q.r(.4,1),q.r(.2,.6),2.2},{.6,q.r(-.3,.3),0,q.r(.3,.8),q.r(.1,.5),2.4},{1.1,0,0,.1,.1,2}},7,V(.035),8);else m.box({0,0,0},{2,.12f,1.1f},V(.03),2,true);}
 ME[M_CORE].sph({0,0,0},RCO,V(1,1,1),3,96,64);{Mesh&m=ME[M_CAGE];Rng g(9);const float R=RCO+15;for(int k=0;k<3;k++){float bt=.35f+k*PI/3;V d(0,cosf(bt),sinf(bt)),ax=cross(V(1,0,0),d);int n=56;for(int i=0;i<n;i++){float a=2*PI*i/n,b=2*PI*(i+1)/n;auto D=[&](float q){return V(cosf(q),0,0)+d*sinf(q);};float w=i%7==0?9.f:6.2f,o=i%7==0?9.f:5.f;V p[8];for(int s=0;s<2;s++){V e=D(s?b-.006f:a+.006f);p[s?4:0]=e*(R-5)-ax*w;p[s?5:1]=e*(R+o)-ax*w;p[s?6:2]=e*(R+o)+ax*w;p[s?7:3]=e*(R-5)+ax*w;}m.hexa(p,metal(g,.07,.13),2,true);if(i%7==3)m.box(D((a+b)/2)*(R+5.5f),{1.4,1.4,1.4},RD_*5.f,3,true);for(int e=0;e<4;e++){float z=g.r(.8,3.4);m.box(D(g.r(a,b))*(R+o)+ax*g.r(-w,w),{z*g.r(.4f,1),z*g.r(.4f,1),z*g.r(.4f,1)},metal(g,.08,.2),2,true);}}}
  m.cyl({-R-26,0,0},{-R-2,0,0},34,24,28,metal(g,.10,.13),2);m.cyl({R-2,0,0},{R+10,0,0},20,14,28,metal(g,.10,.13),2);for(int i=0;i<90;i++){float s=1+5*powf(g.u(),2),a=g.r(0,6.28f);m.box({-R-26+g.r(0,22),cosf(a)*32,sinf(a)*32},{s,s*g.r(.4f,1),s*g.r(.4f,1)},metal(g,.08,.2),2,true);}}
 {Mesh t;old::canArm(t);scaleM(t,GS);Rng g(77);for(int i=0;i<240;i++){float s=.5f+3.5f*powf(g.u(),2);int f=g.i(4);V c(g.r(0,250),f<2?(f?24.f:-24.f):g.r(-22,22),f<2?g.r(-22,22):(f==2?24.f:-24.f));t.box(c,{s*g.r(.5f,2),s,s},metal(g,.08,.22),2,true);}cutArm(t,ME[M_ARM],ME[M_X0],XCUT+RCH);}
 // rails of light along the corners of the barrel, and the step from the barrel into the chamber
 {Mesh&m=ME[M_X0+1];Rng g(5);m.box({-3,0,0},{3,5.5f,31},metal(g,.08,.12),2,true);m.box({-6.6f,0,0},{.8f,2.2f,31},V(.03),2,true);m.box({-7.6f,0,0},{.35f,.65f,31},V(1,1,1),3,true);for(int i=0;i<6;i++)m.box({-4,0,-26.f+i*10.4f},{4.4f,7.f,1.2f},metal(g,.09,.15),2,true);}
 {Mesh&m=ME[M_X0+2];Rng g(6);for(int i=0;i<72;i++){float a=2*PI*i/72,b=2*PI*(i+1)/72;for(int q=0;q<6;q++){float r0=mix(150.f,RCH+30,q/6.f),r1=mix(150.f,RCH+30,(q+.96f)/6);float d=g.r(0,13);segm(m,a+.003f,b-.003f,r0,r1,-14,d,metal(g,.07,.15),g.u()<.35f?1:2);for(int e=0;e<3;e++){float u=mix(a,b,g.r(.1f,.9f)),w=g.r(.6,4)/r0,h=g.r(1,8),rr=g.r(r0,r1-h);segm(m,u-w,u+w,rr,rr+h,d-1,d+g.r(.6,5),metal(g,.08,.2),2);}if(q==1||q==4)segm(m,a+.01f,b-.01f,r0-1.2f,r0+.2f,d+.3f,d+1.f,V(1,1,1),3);}}}
 {Mesh&m=ME[M_X0+4];Rng g(8);for(int i=0;i<36;i++)for(int q=0;q<4;q++){float a=2*PI*i/36,b=2*PI*(i+1)/36;segm(m,a+.004f,b-.004f,mix(46.f,200.f,q/4.f),mix(46.f,200.f,(q+.95f)/4),-20,g.r(0,16),metal(g,.07,.15),2);if(q==0)segm(m,a+.01f,b-.01f,40,46,-4,6,V(2.4f,1.5f,.9f),3);}m.cyl({0,0,-30},{0,0,-29},46,46,40,V(1.6f,.62f,.24f),3);}
 // light lines of the chamber, long, aimed at the mouth
 {Mesh&m=ME[M_X0+3];m.box({-8,0,0},{5,6,52},V(.05,.055,.065),2,true);m.box({-13.4f,0,0},{.5f,1.1f,50},V(1,1,1),3,true);}}
static Inst tube(int m,float a,float r,float z,float len_,uint32_t s,float tone){V n(-cosf(a),-sinf(a),0),t(-sinf(a),cosf(a),0);return{m,{n,t*1.f,cross(n,t)*len_},V(cosf(a)*r,sinf(a)*r,z),s,tone};}
static void sceneStatic(){ // walls of the barrel: twelve flat sides made of the same plates as the canyon
 int k=0;for(float z=-1460;z<ZCH;z+=60,k++)for(int i=0;i<12;i++){float a=2*PI*(i+.5f)/12;uint32_t s=hsh(k,i,3);Inst I=tube(M_BAY+s%8,a,RB,z,1,s,.8f+.35f*h01(k,i,4));I.o=I.o+I.r.y*47.f;addInst(SS,IS,I);Inst R=tube(M_X0+1,2*PI*i/12,RB+3,z,1,s,1);R.r.x=-R.r.x;R.r.z=-R.r.z;addInst(SS,IS,R);}
 k=0;for(float z=ZCH+20;z<ZMZ+60;z+=60,k++)for(int i=0;i<12;i++){float a=2*PI*(i+.5f)/12;uint32_t s=hsh(k,i,13);Inst I=tube(M_BAY+8+s%8,a,RCH+26,z,1,s,.8f+.35f*h01(k,i,14));I.o=I.o+I.r.y*101.f;addInst(SS,IS,I);}
 for(int i=0;i<12;i++)for(float z=ZCH+70;z<ZMZ;z+=110){Inst R=tube(M_X0+3,2*PI*i/12,RCH+16,z,1,i,1);R.r.x=-R.r.x;R.r.z=-R.r.z;addInst(SS,IS,R);}
 addInst(SS,IS,{M_X0+4,{V(1,0,0),V(0,1,0),V(0,0,1)},V(0,0,-1480),1,1});addInst(SS,IS,{M_X0+2,{V(1,0,0),V(0,1,0),V(0,0,1)},V(0,0,ZCH),1,1});}
static void sceneShots(){burst(LD,HERO,123.9f,124.9f,.10f,8);burst(LD,HERO,125.5f,126.3f,.10f,7);burst(LD,HERO,126.9f,127.8f,.10f,7);burst(LD,HERO,128.1f,128.7f,.10f,7);burst(LD,HERO,129.9f,130.4f,.10f,8);burst(LD,HERO,131.0f,131.7f,.10f,9);
 // two shots of the heavy gun: the arm, then the core itself
 for(int k=0;k<2;k++){float tf=k?HG.f2:HG.f1,th=k?TCORE:THIT;Pose p=pose(HERO,tf);V of=HGM*SDEF[HERO].sc,o=p.p+p.m*of,tg=k?coreP(TCORE)+coreHitDir()*(RCO+2):V(XCUT,-4,ZCORE-22);Shot2 s;s.from=HERO;s.t0=tf;s.org=o;s.dir=(tg-o)*(1/(th-tf));s.good=true;s.life=th-tf;s.big=5.5f;s.off=of;SH.push_back(s);HP.push_back({th,tg,k?coreHitDir():V(0,0,-1),true,(uint32_t)HP.size(),6.f});}}
static void sceneBooms(){V p(XCUT,0,ZCORE);boom(THIT,20,p+V(0,0,-14),V(12,-8,-30),1.f);boom(THIT+.07f,26,p+V(6,-6,4),V(40,-20,-14),1.1f);boom(THIT+.28f,18,p+V(-14,8,0),V(-10,14,-20),1.f);boom(131.5f,11,V(XCUT-6,-10,ZCORE+4),V(10,-30,-20),1);V d=coreHitDir(),c=coreP(TCORE);boom(TCORE,24,c+d*(RCO+4),d*70.f,1.3f);boom(TCORE+.12f,30,c+d*(RCO+10),d*110.f+V(0,20,0),1.5f);boom(TCORE+.55f,20,c+d*(RCO+2)+V(20,30,0),d*60.f+V(20,60,0),1.2f);boom(TCORE+1.0f,24,coreP(TCORE+1)+d*(RCO)+V(-20,-40,10),d*50.f+V(-30,-40,0),1.2f);}
static void sceneDyn(float t){M3 I{V(1,0,0),V(0,1,0),V(0,0,1)};
 for(int k=0;k<NR;k++){if(fabsf(ringZ(k)-gCam.z)>2600)continue;dyn(t,[&](float s){return Inst{bladed(k)?M_CR+4+k%3:M_CR+k%4,rotAxis({0,0,1},ringA(k,s)),V(0,0,ringZ(k)),(uint32_t)k,1};});}
 const float ZR[4]={ZCH+170,ZCH+430,ZCORE,ZMZ-10};for(int k=0;k<4;k++)dyn(t,[&](float s){return Inst{M_CB+k%2,rotAxis({0,0,1},k==2?0.f:(k&1?-1:1)*.22f*(s-128)),V(0,0,ZR[k]),(uint32_t)(20+k),1};});
 heavyDyn(t,[&](float s){return pose(HERO,s);},SDEF[HERO].sc);dyn(t,[&](float s){float k=max(0.f,s-TCORE);float r=1+.05f*(1-expf(-k*8))*cosf(k*16)*expf(-k*1.4f)+.03f*k;return Inst{M_CORE,scl(rotAxis({.2f,1,.1f},s*.5f),r),coreP(s),1,1};});dyn(t,[&](float s){return Inst{M_CAGE,rotAxis({.2f,.3f,1},coreA(s)),coreP(s),1,1};});
 dyn(t,[&](float s){float q=max(0.f,s-THIT);return Inst{M_ARM,rotAxis({0,1,.3f},.10f*(1-expf(-q*3))*cosf(q*9)*expf(-q*1.2f)),V(-RCH,0,ZCORE),1,1};});
 dyn(t,[&](float s){M3 m=rotAxis({.2f,.3f,1},coreA(s));return Inst{M_X0,m,coreP(s)+m*V(-RCH,0,0),2,1};});
 // light: the charge in the rings, and the core
 float Q=chQ(t);for(int k=0;k<NR;k++){float z=ringZ(k),d=fabsf(z-gCam.z);if(d>1100)continue;float q=Q*(.22f+1.2f*pulse(z,t))*(1-sst(800,1100,d));for(int e=0;e<3;e++){float a=e*2*PI/3+k;LT.push_back({V(cosf(a)*100,sinf(a)*100,z),V(1.f,.27f,.11f)*(2300.f*q),14});}}
 for(int k=0;k<4;k++){float q=Q*(.25f+1.2f*pulse(ZR[k],t));for(int e=0;e<4;e++){float a=e*PI/2+.6f;LT.push_back({V(cosf(a)*320,sinf(a)*320,ZR[k]),V(1.f,.27f,.11f)*(.5e4f*q),30});}}
 for(int k=0;k<8;k++){float a=k*PI/4+.3f;LT.push_back({V(cosf(a)*300,sinf(a)*300,ZCH+160+(k%2)*420.f),V(.62f,.82f,1.f)*7.5e3f,20});}LT.push_back({V(-RCH+60,60,ZCORE-70),V(.70f,.86f,1.f)*5.5e3f,8});LT.push_back({V(-RCH+150,-52,ZCORE-60),V(.70f,.86f,1.f)*3.4e3f,8});
 V c=coreP(t);float fl=1+.10f*n1(t*13,5)+.16f*pulse(ZCORE,t)+.8f*sst(TCORE,TCORE+2.2f,t)+(t>TCORE?1.6f*expf(-(t-TCORE)*9.f):0);LT.push_back({c,V(1,.66f,.40f)*(2.4e4f*fl),RCO*.9f});}
static bool sceneSurf(const Hit&h,Surf&s,float fp){int M=h.I->m;s.sp=.03;s.ro=.6;if(heavySurf(h,s))return true;if(M==M_CORE){V p=h.op*(1/RCO);float t=gT;V w=p*2.6f+V(0,t*.5f,0);float a=fbm(w+V(fbm(p*3.1f+V(t*.4f,0,3),4),fbm(p*3.3f+V(7,t*.35f,1),4),0)*1.7f,6);float f=clp((a-.30f)*2.6f);float r=1-fabsf(vn(p*7.f+V(t*.6f,2,1))*2-1);f=clp(f*.8f+.35f*powf(r,6.f));V e=mix(V(.55f,.085f,.012f),V(2.4f,.85f,.20f),f);e=mix(e,V(5.2f,3.1f,1.5f),powf(f,3.f));float mu=clp(fabsf(dot(h.n,nrm(h.p-gCam))));e=e*(.40f+.75f*powf(mu,.6f));{ // the wound: white-hot, with glowing cracks that run round the ball
  float k=t-TCORE;if(k>0){V d=nrm(h.p-coreP(t));float th=acosf(clp(dot(d,coreHitDir()),-1,1));float w=.35f+3.4f*(1-expf(-k*1.1f));float cr=1-fabsf(vn(p*3.4f+V(11,3,5))*2-1),c2=1-fabsf(vn(p*8.3f+V(2,9,5))*2-1);float cq=(powf(cr,14.f)*1.2f+powf(c2,12.f)*.6f)*(1-sst(w*.8f,w,th));e=e*(1-.35f*(1-sst(w*.7f,w,th)))+V(9.f,7.6f,6.2f)*(cq*1.6f);float hole=expf(-(th*th)/(.085f+.05f*k));e+=V(8.f,5.6f,3.8f)*(hole*(1.1f+.4f*sinf(k*31)));float fr=expf(-powf((th-w)/.10f,2.f));e+=V(5.f,3.f,1.5f)*(fr*expf(-k*1.2f));}}
 s.a=V(.02);s.e=e*(1+.35f*pulse(ZCORE,t));(void)fp;return true;}
 if(h.k==3&&h.col.x>.99f&&h.col.y>.99f){float z=h.p.z;float q=chQ(gT)*(.16f+1.5f*pulse(z,gT));V c=mix(CH,V(1.f,.46f,.22f),clp(q*.45f))*(q*4.4f);s.a=V(.02);s.e=c;return true;}return false;}
// a fine electric arc: a crooked path that splits, thin, gone after two pictures
static void arc(const Spl&S,const Cam&K,V a,V b,Rng&g,float w,float I){V pv=a;const int N=26;V d=b-a;float L=len(d);V ax=nrm(cross(d,V(.3f,1,.2f))),ay=nrm(cross(d,ax));float fx=0,fy=0;for(int n=1;n<=N;n++){float u=n/(float)N,env=sinf(u*PI);fx=fx*.72f+g.r(-1,1);fy=fy*.72f+g.r(-1,1);V p=mix(a,b,u)+(ax*fx+ay*fy)*(L*.030f*env)+ax*(sinf(u*PI)*L*.10f*sinf(w*91));float ds=len(p-K.p);float r=w*.10f+ds*.00033f;S(pv,p,r,r,V(3.2f,2.5f,2.3f)*I,V(3.2f,2.5f,2.3f)*I);S(pv,p,r*5,r*5,V(1.2f,.36f,.14f)*(.16f*I),V(1.2f,.36f,.14f)*(.16f*I));if(g.u()<.10f){V q=p+nrm(d*(1/L)+ax*g.r(-1.4f,1.4f)+ay*g.r(-1.4f,1.4f))*(L*g.r(.05f,.16f));V m=mix(p,q,.5f)+ax*(L*g.r(-.015f,.015f));S(p,m,r*.7f,r*.6f,V(2.2f,1.4f,1.1f)*(I*.6f),V(2.f,1.2f,.9f)*(I*.45f));S(m,q,r*.6f,r*.3f,V(2.f,1.2f,.9f)*(I*.45f),V(1,.4f,.2f)*(I*.1f));}pv=p;}}
static void sceneOverlay(float t,const Cam&K,V X,V Y,V Z,Spl S){(void)Y;(void)Z;V c=coreP(t);float ds=len(c-K.p);float vis=1;
 // the glow of the core in the air
 {float fd=sst(90,420,ds);S(c,c,RCO*1.5f,RCO*1.5f,V(1.f,.42f,.15f)*(.10f*vis*fd),V(1.f,.42f,.15f)*(.10f*vis*fd));S(c,c,RCO*3.6f,RCO*3.6f,V(1.f,.30f,.09f)*(.030f*vis*fd),V(1.f,.30f,.09f)*(.030f*vis*fd));}
 // charge that runs along the rails toward the mouth
 for(int i=0;i<12;i++){float a=2*PI*i/12;for(int k=0;k<46;k++){float sp=1500+300*h01(i,k,2),per=RCH*0+3400/sp;float u=(t+h01(i,k,1)*per)/per;u-=floorf(u);float z=u*3400-60;if(z<K.p.z-200||z>K.p.z+1500)continue;float R=z<ZCH?RB-7:RCH-2;V p(cosf(a)*R,sinf(a)*R,z);float d=len(p-K.p);float r=.22f+d*.0004f;float f=(1-sst(1000,1500,d))*sst(8,30,d);S(p-V(0,0,26),p,r*.5f,r,V(.5f,.10f,.03f)*(f*.4f),V(2.6f,1.2f,.6f)*f);}}
 // arcs from the core to the ring that holds it; many more once it is loose
 {float am=t<THIT?.25f:.6f;int fr=int(t*24+.5f);int N=t<THIT?2:5;for(int k=0;k<N;k++){Rng g((fr/2)*53+k*37+9);if(g.u()>.35f+.5f*(t>THIT))continue;float a=g.r(0,6.28f);if(t>THIT+1.2f)a=g.r(-1.1f,1.1f);V rp=V(cosf(a)*(RCH-6),sinf(a)*(RCH-6),ZCORE+g.r(-45,45));V s0=c+nrm(rp-c)*(RCO+16);arc(S,K,s0,rp,g,1.f+k*.01f,am*(fr%2?.55f:1.f));}}
 if(t>TCORE){float q=t-TCORE;V d=coreHitDir(),o0=coreP(t)+d*(RCO*.98f);for(int i=0;i<150;i++){Rng g(i*47+11);float lf=g.r(.25f,.8f),st=g.r(-.02f,.5f);float b=q-st;if(b<0)continue;b=fmodf(b,lf*1.15f);if(b>lf)continue;V e=nrm(d*1.2f+V(g.r(-1,1),g.r(-1,1),g.r(-1,1))*.75f);float sp=g.r(120,420);auto at=[&](float s){return o0+e*(sp*(1-expf(-s*1.8f))/1.8f);};float k=1-b/lf;S(at(max(0.f,b-.045f)),at(b),.5f,.9f,V(2.0f,.7f,.18f)*(k*.8f),V(5.f,3.2f,1.6f)*(k*k*1.6f));}
  if(q<.25f){float f=1-q/.25f;S(o0,o0,46,46,V(3.2f,3.f,3.2f)*(.8f*f*f),V(3.2f,3.f,3.2f)*(.8f*f*f));}}
 heavyGlow(t,pose(HERO,t),SDEF[HERO].sc,S,X,K);
 // the cut ends of the arm burn and throw sparks
 if(t>THIT){float q=t-THIT;for(int e=0;e<2;e++){V o=e?coreP(t)+rotAxis({.2f,.3f,1},coreA(t))*V(XCUT+5,0,0):V(XCUT-2,0,ZCORE);S(o,o,9,9,V(1.8f,.7f,.2f)*(.55f*expf(-q*.5f)),V(1.8f,.7f,.2f)*(.55f*expf(-q*.5f)));for(int i=0;i<90;i++){Rng g(i*31+e*977+4);float lf=g.r(.3f,1.1f),st=g.r(0,2.2f);float b=q-st;while(b>lf&&st<4){st+=lf*1.3f;b=q-st;}if(b<0||b>lf)continue;V d=nrm(V((e?-1:1)*g.r(.1f,1.1f),g.r(-1.1f,.6f),g.r(-1,1)));float sp=g.r(25,120);auto at=[&](float s){return o+d*(sp*(1-expf(-s*1.6f))/1.6f)-V(0,1,0)*(20.f*s*s);};float k=1-b/lf;S(at(max(0.f,b-.03f)),at(b),.05f,.10f,V(1.4f,.55f,.12f)*(k*k*2),V(3.6f,2.1f,.9f)*(k*k*3));}}}}
// ================= air and light =================
inline float shipKey(V){return 1.f;}
static V ambAt(V n,V up,V P,bool sk){float su=.5f+.5f*dot(n,up);(void)sk;V a=mix(V(.018,.026,.046),V(.024,.040,.074),su);float g=expf(-fabsf(P.z-ZCORE)/900.f);return a+V(.008f,.004f,.002f)*g;}
static void airAt(V p,float&den,V&col){float r=hypotf(p.x,p.y);if(p.z>ZMZ+40||(r>RCH+40)){den=.000004f;col=V(.010f,.014f,.024f);return;}float nz=vn(p*.010f+V(0,0,gT*.3f))*.65f+vn(p*.031f)*.35f;den=(p.z<ZCH?.00078f:.00034f)*(.5f+1.0f*nz);float q=chQ(gT)*pulse(p.z,gT);col=V(.018f,.032f,.066f)+V(.085f,.017f,.006f)*q;V c=p-coreP(gT);float d2=dot(c,c);col+=V(.30f,.105f,.032f)*(1/(1+d2/(130.f*130.f)));}
static float winK(const Hit&h){(void)h;return .8f;}
inline float emK(V){return 1;}
inline V sceneGrade(V c){return c;}
// ================= cameras =================
static CamT mkCam(int s){vector<Near>nr;for(int i=0;i<NS;i++)nr.push_back({&SM[i],i==HERO?(s==1?11.f:17.f):27.f,[i](float t){return hid(i,t);}});auto sh=[](int i,float t){return smp(SM[i].W,min(t,TEND-.05f));};auto to=[](V a,V b){return nrm(b-a);};
 auto keep=[](V c){float r=hypotf(c.x,c.y),m=c.z<ZCH?96.f:300.f;if(r>m){c.x*=m/r;c.y*=m/r;}return c;};
 if(s==0){static const Crv la{{122,123,124,125.2f,126.8f},{.125f,.135f,.175f,.190f,.165f}},dx{{122,123.4f,125,126.8f},{8,11,-8,7}},dy{{122,124,126,126.8f},{4,6,8,4}};return craft([=](float t){return rail(t,la(t),dx(t),dy(t));},[=](float t,V c){V h=to(c,sh(HERO,t+.09f)),r=to(c,rail(t+1.1f,0,0,0));return lim(h,nrm(mix(h,r,.42f)),9);},nr,{6.6f,.82f,3.6f,.24f},122.97f,.17f,keep);}
 if(s==1){static const Crv az{{126,126.6f,127.4f,128.2f,129.2f},{.42f,.46f,.80f,1.08f,1.30f}},rr{{126,126.6f,127.5f,128.3f,129.2f},{13.5f,13.f,13.5f,14.5f,15.f}},hh{{126,126.6f,127.4f,128.2f,129.2f},{4.6f,5.0f,5.6f,5.4f,4.8f}};return craft([=](float t){Pose p=poseOf(SM[HERO],t);float a=az(t),r=rr(t);return p.p+p.m*V(-sinf(a)*r,hh(t),cosf(a)*r-.5f);},[=](float t,V c){Pose p=poseOf(SM[HERO],min(t+.09f,TEND-.05f));return to(c,p.p+p.m*V(0,1.7f,mix(-.4f,1.7f,sst(127.1f,128.1f,t))));},{},{11.f,.9f,5.f,.0f},126.58f,.12f);}
 if(s==2){static const Crv la{{128,128.9f,129.8f,130.6f,131.8f},{.105f,.108f,.125f,.135f,.150f}},dx{{128,129.4f,130.4f,131.4f},{7,6,10,13}},dy{{128,129.5f,131.4f},{12.5f,12.f,12}};return craft([=](float t){return rail(t,la(t),dx(t),dy(t));},[=](float t,V c){V h=to(c,sh(HERO,t+.09f)),k=to(c,coreP(t)+V(-120*(1-sst(130.0f,130.6f,t)),0,0));return lim(h,nrm(mix(h,k,mix(.55f,.40f,sst(130.9f,131.4f,t)))),mix(11.f,8.f,sst(130.9f,131.4f,t)));},nr,{6.6f,.82f,3.4f,.18f},128.88f,.17f,keep);}
 static const Crv la{{131,131.7f,132.3f,133.1f},{-.160f,-.155f,-.145f,-.125f}},dx{{131,132,133.1f},{-15,-13,-7}},dy{{131,132,133.1f},{-2,-4,-6}};return craft([=](float t){return rail(t,la(t),dx(t),dy(t));},[=](float t,V c){V h=to(c,sh(HERO,t+.09f)),k=to(c,t<TLD?mix(V(XCUT+66,2,ZCORE),sh(LD,t+.06f),sst(131.9f,132.3f,t)):wreckP(DT[0],t-TLD));V co=to(c,coreP(t));V a=nrm(mix(nrm(mix(h,k,.42f)),co,.30f*(1-sst(132.2f,132.6f,t))));return lim(h,a,7.5f);},nr,{7.6f,.84f,3.8f,.16f},131.69f,.17f,keep);}
static Cam camera(float t){static bool ok=false;if(!ok){
#pragma omp critical(cams)
 if(!ok){CT.resize(NSH);for(int k=0;k<NSH;k++)CT[k]=mkCam(k);ok=true;}}
 static const Crv f0{{122.9f,123.6f,125,126.6f},{66,60,54,56}},f1{{126.5f,127.4f,128,129},{48,46,48,52}},f2{{128.9f,130,131,131.7f},{52,50,52,56}},f3{{131.6f,132.1f,132.6f,133},{60,54,50,56}};int s=curS(t);const Crv*F[]={&f0,&f1,&f2,&f3};return camOf(CT[s],t,(*F[s])(t),1.15f,s);}
