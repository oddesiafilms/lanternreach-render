#pragma once
#define OUTS
#include "gunparts.h"
#include "heavy.h"
// ================= out of the mouth of the gun, with the fire right behind him; then the whole gun goes up =================
enum{HERO,G1,NS};
static const ShipDef SDEF[NS]={{M_HERO,true,1.12f},{M_WING,true,1.12f}};
static const Shot SHT[]={{132.98f,135.37f},{135.37f,137.76f}};
const int NSH=2;inline int shotAt(float t){return t>=SHT[1].a-1e-4f?1:0;}inline int curS(float t){return gShot>=0?gShot:shotAt(t);}
static bool outSurf(const Hit&h,Surf&s){if(heavySurf(h,s))return true;int M=h.I->m;if(M==M_X0+18){V p=h.op*(1/97.f);float a=fbm(p*2.6f+V(0,gT*.5f,0),6);float f=clp((a-.30f)*2.6f);s.a=V(.02f);s.sp=0;s.ro=.6f;float up=sst(132.98f,133.5f,gT);s.e=mix(V(1.2f,.3f,.06f),V(9.f,6.f,3.4f),clp(f+.5f*up))*(1.5f+1.6f*up+.7f*n1(gT*23,7)+.4f*n1(gT*41,3));return true;}
 if(h.k==3&&(M==M_CB||M==M_CB+1||M==M_X0+16||M==M_X0+17)&&h.col.y>.9f){float q=clp((133.55f-gT)*4.f)*.8f+.05f;s.a=V(.02f);s.e=V(1.f,.30f,.10f)*(4.2f*q);s.sp=.03f;s.ro=.6f;return true;}return false;}
#include "attack.h"
const float TT=133.02f,TBIG=135.76f;const V GCAM(5300,600,4300);
static Rail R1,R2;static Odo O1,O2;static vector<Sim>S1_,S2_;static vector<CamT>CTO;
static vector<Sim>&fleet(float t){return curS(t)?S2_:S1_;}
inline V gunW(float x,float y,float s){return gGO+gGM*V(x,y,s);}
static Pose pose(int i,float t){return poseOf(fleet(t)[i],t);}
inline bool gone(int,float){return false;}inline bool hid(int i,float t){return i==G1&&curS(t)==0;}
inline float thr(int i,float t){return smf(fleet(t)[i].TH,t)*1.5f;}inline float gee(int i,float t){return smf(fleet(t)[i].G,t);}
struct Part{V c,v,ax;float w,tb;};static Part PT[32];const int NPT=20;
inline float drift(float q){return q<=0?0:q*q/(q+.7f);}
static bool farFire(float z,float t){return z-floorf(z)<.2f||curS(t)==1;} // fire outside the mouth, only for the view from far away
static void sceneInit(){BOOMOK=farFire;worldInit();gDead=TT+.1f;HG={100.f,129.37f,130.53f};SUNC=V(1.9f,1.50f,1.18f);
 // the first piece of the flight: straight out along the gun
 vector<V>c;for(float s:{900.f,1200.f,1500.f,1800.f,2100.f})c.push_back(ufmap(gunW(-150+(s-1500)*.05f,-64+(s-1500)*.03f,s)));c.push_back(ufmap(gunW(-120,-30,2450)));c.push_back(ufmap(gunW(-60,10,2850)));c.push_back(ufmap(gunW(40,-10,3300)));c.push_back(ufmap(gunW(150,-60,3900)));R1.make(c);
 V p0=ufmap(gunW(-150,-64,1560));auto near=[](const Rail&R,V p){float b=1e9,s0=0;for(float s=0;s<R.S;s+=2){float d=len(R.at(s)-p);if(d<b){b=d;s0=s;}}return s0;};O1.make(130,139,Crv{{130,133,134,139},{350,350,385,400}},near(R1,p0),132.98f);
 // the second: low over the city, away from the gun, toward the camera
 {V u=nrm(V(GCAM.x,0,GCAM.z)),r(u.z,0,-u.x);vector<V>q;const float D[10]={-2700,-2100,-1500,-1000,-600,-250,120,500,1000,1700},X[10]={-330,-280,-190,-90,-20,14,18,-10,-60,-100},Y[10]={430,310,170,60,14,4,12,34,70,140};for(int k=0;k<10;k++)q.push_back(V(GCAM.x,GCAM.y,GCAM.z)+u*D[k]+r*X[k]+V(0,Y[k],0));R2.make(q);}O2.make(132.5f,140,Crv{{132,140},{345,345}},near(R2,GCAM+V(0,8,0)),137.18f);
 span(131.6f,139.2f);S1_.resize(NS);S2_.resize(NS);for(int i=0;i<NS;i++){S1_[i]=simulate(i,[=](float t){return R1.off(O1(t),jk(t,1.1f,5,1),jk(t,1.f,4,2));},280);S2_[i]=simulate(i,[=](float t){float w=jk(t,.7f,14,3+i);return i==HERO?R2.off(O2(t),w,jk(t,.6f,8,5)):R2.off(O2(t)-95,34+w,24+jk(t,.6f,8,7));},270);}
 RL.make({{99000,0,-12000},{99000,0,12000}});}
// ================= the gun in twenty pieces =================
static void breakGun(){Mesh&A=ME[M_GUN];size_t n=A.Q.size()/4;const float ZB[6]={-1400,-560,220,880,1660,4000};vector<int>cnt(NPT);vector<V>sm(NPT);auto cell=[&](V c){int b=0;while(b<4&&c.z>ZB[b+1])b++;float a=atan2f(c.y,c.x);int q=int(floorf(a/(PI/2)+4+.12f*sinf(c.z*.011f)))&3;return b*4+q;};
 for(size_t f=0;f<n;f++){V c;for(int j=0;j<4;j++)c+=A.P[A.Q[f*4+j]]*.25f;int k=cell(c);Mesh&m=ME[M_P0+k];m.quad(A.P[A.Q[f*4]],A.P[A.Q[f*4+1]],A.P[A.Q[f*4+2]],A.P[A.Q[f*4+3]],A.C[f],A.K[f]);sm[k]+=c;cnt[k]++;}
 for(int k=0;k<NPT;k++){V c=sm[k]/max(cnt[k],1);Rng g(k*7+3);V rd=nrm(V(c.x,c.y,0));PT[k].c=c;PT[k].v=rd*g.r(55,120)+V(0,0,g.r(-15,70));PT[k].ax=nrm(cross(V(0,0,1),rd)+V(g.r(-.4f,.4f),g.r(-.4f,.4f),g.r(-.4f,.4f)));PT[k].w=g.r(.04f,.13f);PT[k].tb=TT+.55f+fabsf(c.z-1500)/1900.f+g.r(0,.35f);}A.P.clear();A.Q.clear();A.C.clear();A.K.clear();A.N.clear();}
static Inst partI(int k,float s){float q=drift(s-PT[k].tb);if(s>TBIG)q+=4.2f*drift(s-TBIG);M3 r=rotAxis(PT[k].ax,PT[k].w*q);V c=PT[k].c+PT[k].v*q;M3 m=mul(gGM,r);return Inst{M_P0+k,m,gGO+gGM*c-m*PT[k].c,(uint32_t)k,1};}
static void sceneShots(){}
static void outMeshes(){heavyMeshes();breakGun();for(int i=0;i<2;i++){old::canRing(ME[M_CB+i],i);scaleM(ME[M_CB+i],GS);}
 for(int i=0;i<8;i++)bayG(ME[M_X0+8+i],LP[M_X0+8+i],SP[M_X0+8+i],i+60,202);
 auto seg=[](Mesh&m,float a0,float a1,float r0,float r1,float z0,float z1,V c,int k){V p[8];for(int i=0;i<8;i++){bool x=(i&3)==1||(i&3)==2,y=(i&3)>=2,z=i>=4;float a=x?a1:a0,r=y?r1:r0;p[i]=V(cosf(a)*r,sinf(a)*r,z?z1:z0);}m.hexa(p,c,k,true);};
 for(int w=0;w<2;w++){Mesh&m=ME[M_X0+16+w];Rng g(60+w);float ri=w?392.f:150.f,ro=w?720.f:410.f;for(int i=0;i<72;i++){float a=2*PI*i/72,b=2*PI*(i+1)/72;for(int q=0;q<7;q++){float r0=mix(ri,ro,q/7.f),r1=mix(ri,ro,(q+.95f)/7),d=g.r(0,16);seg(m,a+.003f,b-.003f,r0,r1,-14,d,metal(g,.07,.15),g.u()<.25f?1:2);for(int e=0;e<4;e++){float u=mix(a,b,g.r(.1f,.9f)),x=g.r(.6,5)/r0,h=g.r(1,9),rr=g.r(r0,r1-h);seg(m,u-x,u+x,rr,rr+h,d-1,d+g.r(.6,6),metal(g,.08,.2),2);}if(q==1||q==4)seg(m,a+.01f,b-.01f,r0-1.4f,r0+.3f,d+.3f,d+1.2f,V(.999f,.999f,.999f),3);}}}
 {Mesh&m=ME[M_X0+18];m.sph({0,0,0},97,V(.999f,.999f,.999f),3,72,48);}}
// the chamber at the mouth, as he has just seen it from inside
static void mouth(float t){auto G=[&](V x,V y,V z,V o){return Inst{0,mul(gGM,M3{x,y,z}),gGO+gGM*o,0,1};};int k=0;for(float z=880;z<1690;z+=60,k++)for(int i=0;i<12;i++){float a=2*PI*(i+.5f)/12;V n(-cosf(a),-sinf(a),0),tt(-sinf(a),cosf(a),0);uint32_t s=hsh(k,i,13);dyn(t,[&](float){Inst I=G(n,tt,cross(n,tt),V(cosf(a)*398,sinf(a)*398,z)+tt*101.f);I.m=M_X0+8+s%8;I.seed=s;I.tone=.8f+.35f*h01(k,i,14);return I;});}
 const float ZR[4]={930,1190,1450,1660};for(int q=0;q<4;q++)dyn(t,[&](float s){return Inst{M_CB+q%2,mul(gGM,rotAxis({0,0,1},(q&1?-1:1)*.22f*(s-128))),gGO+gAX*ZR[q],(uint32_t)(20+q),1};});
 dyn(t,[&](float){return Inst{M_X0+16,gGM,gGO+gAX*860.f,1,1};});dyn(t,[&](float){return Inst{M_X0+17,gGM,gGO+gAX*1690.f,2,1};});
 if(t<TT+.25f)dyn(t,[&](float s){float q=s-129.76f;return Inst{M_X0+18,gGM,gGO+gGM*V(min(18.5f*q*q,262.f),-2.6f*q*q,1450),3,1};});}
static void sceneBooms(){Rng g(4711);auto ax=[&](float s,float sp,float t,float z,float st){boom(t,z,gunW(g.r(-60,60),g.r(-60,60),s),gAX*sp+gGM.x*g.r(-20,20),st);};
 ax(1450,330,TT,75,1.4f);ax(1560,380,TT+.10f,95,1.6f);ax(1500,300,TT+.32f,110,1.4f);ax(1650,250,TT+.62f,105,1.3f);ax(1500,220,TT+1.0f,120,1.2f);ax(1850,380,134.50f,125,1.4f);ax(2010,380,134.88f,145,1.5f);ax(2140,380,135.24f,160,1.5f);ax(2300,430,134.20f,300.5f,1.5f);ax(2050,320,134.45f,330.5f,1.3f);ax(2600,460,134.62f,280.5f,1.6f);ax(1800,300,135.0f,300.5f,1.3f);
 auto side=[&](float a,float s,float t,float z){V d=gGM*V(cosf(a),sinf(a),0);boom(t,z,gGO+gAX*s+d*820.f,d*90.f+gAX*30.f,1.15f);};side(.6f,1350,TT+.55f,60);side(3.6f,1150,TT+.72f,70);side(2.2f,900,TT+.90f,80);side(5.2f,1000,TT+1.05f,75);side(1.4f,600,TT+1.25f,90);side(4.4f,500,TT+1.45f,90);side(.2f,300,TT+1.7f,95);side(2.9f,150,TT+1.9f,100);side(5.7f,700,TT+2.1f,100);side(3.9f,1300,TT+2.3f,85);
 // and then all of it
 V c=gGO+gAX*700.f,up=upAt(c);boom(TBIG-.42f,170,gGO+gAX*1500.f+gGM.x*200.f,gAX*160.f,1.3f);boom(TBIG,520,c,up*150.f+gAX*60.f,1.1f);boom(TBIG+.08f,600,c+up*420.f+gGM.x*300.f,up*260.f,1.1f);boom(TBIG+.18f,540,c-gGM.x*760.f+up*60.f,up*190.f-gGM.x*120.f,1.f);boom(TBIG+.26f,480,gGO+gAX*1700.f,gAX*330.f,1.5f);boom(TBIG+.40f,560,c+gGM.x*980.f-gAX*400.f,up*200.f+gGM.x*130.f,1.f);boom(TBIG+.62f,620,c+up*1050.f,up*330.f,1.25f);boom(TBIG+.90f,520,c-gGM.x*300.f+up*700.f,up*280.f-gGM.x*60.f,1.2f);
 boom(136.86f,620,c+up*500.f+gGM.x*500.f,up*280.f,1.1f);boom(137.02f,680,c-gGM.x*700.f-gAX*300.f+up*200.f,up*240.f-gGM.x*110.f,1.1f);boom(137.24f,760,c+up*900.f,up*360.f,1.2f);boom(137.45f,820,c+gGM.x*200.f+up*300.f,up*380.f,1.2f);
 for(int k=0;k<9;k++){float a=k*.7f+.3f;boom(TBIG+.20f+k*.10f,g.r(190,300),chart(V(sinf(a)*g.r(2300,2900),g.r(120,260),cosf(a)*g.r(2300,2900))).o,up*g.r(110,240),1.1f);}}
static void sceneDyn(float t){SUNC=V(1.9f,1.50f,1.18f)*(curS(t)?.20f:1.f);worldDyn(t);if(curS(t)==0){mouth(t);LT.push_back({gGO+gGM*V(200,0,1450),V(1,.66f,.40f)*(t<TT+.2f?4.0e4f:0.f),90});for(int k=0;k<6;k++){float a=k*PI/3;LT.push_back({gGO+gGM*V(cosf(a)*300,sinf(a)*300,1250),V(.62f,.82f,1.f)*7.e3f,20});}}for(int k=0;k<NPT;k++)dyn(t,[&](float s){return partI(k,s);});if(curS(t)==0)heavyDyn(t,[&](float s){return pose(HERO,s);},SDEF[HERO].sc);
 // the light of the fire inside, seen through the gaps
 if(t>TT){float q=t-TT,e=mix(1.f,.55f,sst(0,1.5f,q))+1.6f*expf(-powf((t-TBIG-.08f)/.16f,2.f));for(int k=0;k<5;k++)LT.push_back({gGO+gAX*(k*480.f-500.f),V(1,.60f,.32f)*(2.6e5f*e*(k>2?1.f:sst(0,1.2f,q-.25f*(3-k)))*(.8f+.3f*n1(t*17,k))),240});}
 // big pieces thrown out
 if(t>TT+.3f)for(int i=0;i<70;i++){Rng g(i*61+19);bool late=i>=28;float T0=late?TBIG+g.r(0,.5f):TT+g.r(.05f,.9f);if(t<T0)continue;V d=late?nrm(V(g.r(-1,1),g.r(.0f,1.3f),g.r(-1,1))):nrm(gAX*g.r(.6f,1.8f)+gGM.x*g.r(-1,1)*.7f+gGM.y*g.r(-1,1)*.7f);float sp=late?g.r(120,420):g.r(180,430),sz=late?g.r(5,26):g.r(1.5f,6);V o0=late?gGO+gAX*g.r(-300,1500)+d*g.r(300,800):gunW(g.r(-200,200),g.r(-200,200),g.r(1500,1750));V ax=nrm(V(g.r(-1,1),g.r(-1,1),g.r(-1,1)));float w=g.r(.4f,2.4f);dyn(t,[&](float s){float q=max(0.f,s-T0);V o=o0+d*(sp*(1-expf(-q*.25f))/.25f)-upAt(gGO)*(7.f*q*q);return Inst{M_DEB+i%6,scl(rotAxis(ax,w*q+i),sz),o,(uint32_t)i,1};});}}
// the city goes dark, outward from the gun
inline float emK(V p){float q=gT-TBIG;if(q<=0)return 1;float r=len(p-gGO);float x=(q*4200.f-r)/500.f;if(x<=0)return 1;float f=h01(int(p.x/140),int(p.z/140),5);return x>1+f?.03f:(h01(int(gT*24),int(p.x/140),int(p.z/140))<.5f?.9f:.1f);}
static CamT mkOut(int s){auto to=[](V a,V b){return nrm(b-a);};
 if(s==0){auto sh=[](float t){return smp(S1_[HERO].W,min(t,TEND-.05f));};static const Crv la{{132,133,133.8f,134.6f,135.6f},{-.130f,-.130f,-.150f,-.165f,-.150f}},dx{{132,133,134.2f,135.6f},{9,8,-9,-14}},dy{{132,133,134.2f,135.6f},{-4,-5,-6,-2}};
  return craft([=](float t){float s2=O1(t-la(t));return R1.off(s2,dx(t),dy(t));},[=](float t,V c){V h=to(c,sh(t+.09f)),k=to(c,gunW(0,0,1500));return lim(h,nrm(mix(h,k,.50f)),8.f);},{{&S1_[HERO],12.f,[](float){return false;}}},{7.4f,.84f,3.6f,.18f},132.98f);}
 auto sh=[](int i,float t){return smp(S2_[i].W,min(t,TEND-.05f));};V P=GCAM;V u0=nrm(V(GCAM.x,0,GCAM.z));
 return craft([=](float t){return P+u0*(16.f*(t-135.37f));},[=](float t,V c){V g=to(c,gunW(0,330,1050)),h=to(c,sh(HERO,t+.05f));return nrm(mix(g,h,.30f*(1-sst(136.6f,137.0f,t))));},{{&S2_[HERO],13.f,[](float){return false;}},{&S2_[G1],15.f,[](float){return false;}}},{4.f,.95f,1.6f,0},135.37f,0);}
static Cam camera(float t){static bool ok=false;if(!ok){
#pragma omp critical(camo)
 if(!ok){CTO.resize(2);for(int k=0;k<2;k++)CTO[k]=mkOut(k);ok=true;}}
 static const Crv f0{{132.9f,133.6f,134.4f,135.4f},{46,50,56,54}},f1{{135.3f,136.4f,137.8f},{53,54,57}};int s=curS(t);Cam c=camOf(CTO[s],t,(s?f1:f0)(t),s?.7f:1.2f,s);
 if(s){float q=t-137.18f;float k=0;for(int i=0;i<2;i++){float e=t-(137.18f+i*.28f);k+=(i?.6f:1.f)*(e<0?expf(e*9):expf(-e*4.5f));}V d=nrm(c.look-c.p),r=nrm(cross(c.up,d)),u=cross(d,r);(void)q;d=nrm(d+r*(.006f*k*n1(t*21,3))+u*(.007f*k*n1(t*24,5)));c.look=c.p+d*100;}return c;}
