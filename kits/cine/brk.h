#pragma once
#include "space_world.h"
#include "heavy.h"
// ================= the end of the weapon planet: cracks race round it, the crust breaks into thick pieces, the core goes up; then the way home =================
enum{HERO,G1,NS};static const ShipDef SDEF[NS]={{M_HERO,true,1.12f},{M_WING,true,1.12f}};
static const Shot SHT[]={{137.76f,140.95f},{140.95f,143.37f},{143.37f,147.40f},{147.40f,151.f}};
const int NSH=4;inline int shotAt(float t){int k=0;for(int i=0;i<NSH;i++)if(t>=SHT[i].a-1e-4f)k=i;return k;}inline int curS(float t){return gShot>=0?gShot:shotAt(t);}
const float T0=137.76f,TB=143.37f;const int NP=104;
#undef TB_
struct Piece{V c,ax,mv;float w,th,tb,ang;V bc;};static Piece PC_[NP];static vector<int>TP;static vector<float>TDB;
inline V wrp(V d){auto N=[&](float f,float o){return V(vn(d*f+V(o,1,2)),vn(d*f+V(3,o,5)),vn(d*f+V(7,4,o)))-V(.5f,.5f,.5f);};return nrm(d+N(5.f,1)*.20f+N(13.f,9)*.085f+N(31.f,17)*.034f);}
// nearest seed, and how far (in metres) the border to the next one is
static thread_local float CST=1; // strength of the nearest border
inline int cellOf(V d,float&bd){V w=wrp(d);float a=-2,b=-2;int k=0,k2=0;for(int i=0;i<NP;i++){float c=dot(w,PC_[i].c);if(c>a){b=a;k2=k;a=c;k=i;}else if(c>b){b=c;k2=i;}}CST=h01(min(k,k2),max(k,k2),77);bd=(acosf(clp(b,-1,1))-acosf(clp(a,-1,1)))*.5f*RP;return k;}
inline float angG(V d){return acosf(clp(d.y,-1,1));} // angle away from the gun, which sits at the top
// the moment the crack gets there: fast, but it jumps and hesitates
inline float tArr(V d){float a=angG(d);return T0+.25f+1.95f*powf(a/1.9f,.80f)+.55f*(vn(d*3.3f+V(4,4,1))-.5f)*sst(.1f,.6f,a);}
static V CAM2,CDR;static vector<Sim>FL[NSH];static vector<CamT>CT;
// the camera is pushed away from the planet; the ships fly in the same moving frame
inline V camOff(int s,float t){if(s==1){V u=nrm(CAM2-PC),f=nrm(PC+V(0,RP,0)-CAM2),r=nrm(cross(u,f));return u*(900.f*(t-141.f))+r*(2600.f*(t-141.f));}if(s==2){float q=max(0.f,t-143.37f);V r=nrm(cross(V(0,1,0),CDR));return CDR*(4200.f*q*q)+r*(11000.f*q)+V(0,3500.f*q,0);}return V();}
static Pose pose(int i,float t){int s=max(1,curS(t));Pose o=poseOf(FL[s][i],t);o.p+=camOff(s,t);return o;}
inline bool gone(int,float){return false;}inline bool hid(int,float t){return curS(t)==0;}inline float thr(int i,float t){return smf(FL[max(1,curS(t))][i].TH,t)*1.4f;}inline float gee(int,float){return 0;}
// how far a piece has moved: a slow heave first, thrown out when the core goes
inline float mvA(const Piece&p,float t){float q=max(0.f,t-p.tb),r=max(0.f,t-TB);return 900*q*q/(q+.8f)*(1+1.4f*expf(-p.ang*1.6f))+r*mix(12500.f,6200.f,clp(p.ang/2.4f))*(r/(r+.28f));}
inline float mvR(const Piece&p,float t){float q=max(0.f,t-p.tb),r=max(0.f,t-TB);return p.w*(.35f*q*q/(q+.8f)+r*(r/(r+.3f)));}
static void frameP(int k,float t,M3&R,V&O){const Piece&p=PC_[k];R=rotAxis(p.ax,mvR(p,t));V c=p.bc;O=c+p.mv*mvA(p,t)-R*c;} // about the middle of the piece
static vector<M3>FR_(NP);static vector<V>FO_(NP);
static void sceneInit(){FLAT=true;gunFrame();SUN=nrm(V(-.55f,.35f,.75f));SUNC=V(2.6f,2.25f,1.85f);BPd=gAX;BPr=.12f;hazeSky=0;airFar=1e9;airSun=0;dustOn=0;vapOn=0;span(136.f,152.5f);
 Rng g(90210);for(int k=0;k<NP;k++){V d;float sz=k<9?.62f:k<26?.36f:k<54?.20f:.11f;for(int it=0;it<90;it++){d=nrm(V(g.r(-1,1),g.r(-1,1),g.r(-1,1)));float want=sz*(.75f+.35f*clp(angG(d)/1.6f));bool ok=true;for(int j=0;j<k;j++)if(acosf(clp(dot(d,PC_[j].c),-1,1))<want){ok=false;break;}if(ok)break;}PC_[k].c=d;PC_[k].ang=angG(d);PC_[k].th=g.r(7000,14500);PC_[k].ax=nrm(V(g.r(-1,1),g.r(-1,1),g.r(-1,1)));PC_[k].w=g.r(.05f,.26f)*(g.u()<.5f?-1:1);PC_[k].tb=tArr(d)+g.r(1.0f,1.9f);V t=nrm(d-V(0,1,0)*dot(d,V(0,1,0))+V(1e-3f,0,0));PC_[k].mv=nrm(d+t*g.r(.05f,.35f)+V(g.r(-1,1),g.r(-1,1),g.r(-1,1))*.16f)*(.55f+1.5f*powf(g.u(),1.7f));PC_[k].bc=PC+d*(RP-PC_[k].th*.45f);}
 makeTiles();TP.resize(TL.size());TDB.resize(TL.size());
#pragma omp parallel for
 for(size_t i=0;i<TL.size();i++){float b;TP[i]=cellOf(TL[i].d,b);TDB[i]=b;}
 CAM2=PC+nrm(V(.55f,.80f,.25f))*(RP+11500);
 // flights
 auto line=[&](int s,vector<V>c,float v,V at,float ta,V off,float lag){Rail R;R.make(c);float b=1e9,s0=0;for(float q=0;q<R.S;q+=4){float d=len(R.at(q)-at);if(d<b){b=d;s0=q;}}FL[s].resize(NS);for(int i=0;i<NS;i++)FL[s][i]=simulate(i,[=](float t){float q=s0+v*(t-ta-i*lag);return R.off(q,(i?off.x:0)+jk(t,.8f,7,i*3+s),(i?off.y:0)+jk(t,.7f,5,i*3+s+20));},260);};
 {V u=nrm(CAM2-PC),f=nrm(nrm(PC+V(0,RP*.97f,-RP*.10f)-CAM2)+u*.05f),r=nrm(cross(u,f)),y=cross(f,r);vector<V>c;for(int k=-3;k<=3;k++){float d=k*700.f;c.push_back(CAM2-f*d+r*(-19.f-.02f*fabsf(d))+y*(6.f+.02f*d));}line(1,c,340,CAM2,142.72f,V(44,20,0),.24f);}
 {CDR=nrm(V(.60f,.60f,.53f));V p=PC+CDR*270000.f,f=CDR*-1.f,r=nrm(cross(V(0,1,0),f)),u=cross(f,r);vector<V>c;for(int k=-3;k<=3;k++){float d=k*800.f;c.push_back(p-f*d+r*(-20.f+.012f*d)+u*(-7.f));}line(2,c,345,p-f*0.f,144.98f,V(38,19,0),.30f);}
 {V p=V(0,3.0e5f,2.0e5f);V f=BPd,r=nrm(cross(V(0,1,0),f)),u=cross(f,r);vector<V>c;for(int k=-3;k<=4;k++){float d=k*500.f;c.push_back(p+f*d+r*(-14.f+.020f*max(d,0.f))+u*(-9.f+.012f*max(d,0.f)));}line(3,c,64,p,147.05f,V(35,13,0),.35f);}
 CDR=nrm(V(.60f,.60f,.53f));}
// ---- the pieces: torn along the blocks they were built from
static void pieceMeshes(){for(size_t q=0;q<TL.size();q++){const Tile&T=TL[q];int k=TP[q];Mesh&m=ME[M_P0+k];const float e=1.f/NF;auto D=[&](float du,float dv){return cubeCell(T.f,T.u+du*e,T.v+dv*e).d;};V c[4]={D(-1,-1),D(1,-1),D(1,1),D(-1,1)};auto bot=[&](V d){return RP-PC_[k].th*(.70f+.55f*vn(d*9.f+V(1,2,3))+.20f*vn(d*31.f));};V a[4],b[4];for(int i=0;i<4;i++){a[i]=PC+c[i]*(RP-300);b[i]=PC+c[i]*bot(c[i]);}V gc=V(.05f,.052f,.056f)*(.7f+.6f*h01(T.i,T.j,T.f));m.quad(a[0],a[1],a[2],a[3],gc,20);m.quad(b[0],b[1],b[2],b[3],gc,20);
  static const int dx[4]={0,1,0,-1},dy[4]={-1,0,1,0};for(int s=0;s<4;s++){float bd;V nd=cubeCell(T.f,T.u+dx[s]*2*e,T.v+dy[s]*2*e).d;if(cellOf(nd,bd)==k)continue;V p0=c[s],p1=c[(s+1)&3];V out=nrm(nd-T.d);const int L=8;for(int l=0;l<L;l++){float r0=mix(RP-300,(bot(p0)+bot(p1))/2,l/(float)L),r1=mix(RP-300,(bot(p0)+bot(p1))/2,(l+1.f)/L);float j=(h01(T.i*5+s,T.j,l*7+T.f)-.62f)*760.f*(l?1.f:.4f);V o=out*j;V q0=PC+p0*r0+o,q1=PC+p1*r0+o,q2=PC+p1*r1+o,q3=PC+p0*r1+o;V wc=V(.055f,.055f,.058f)*(.5f+.9f*h01(T.i,T.j*3+s,l+T.f*11));m.quad(q0,q1,q2,q3,wc,21);m.quad(PC+p0*r0,PC+p1*r0,q1,q0,wc,21);m.quad(PC+p0*r1,PC+p1*r1,q2,q3,wc,21);}}}
 // middle of every piece in its own coordinates stays where it is: meshes are in world space
 for(int k=0;k<NP;k++)if(ME[M_P0+k].P.empty())ME[M_P0+k].quad(PC,PC,PC,PC,V(0),20);}
static void sceneMeshes(){heavyMeshes();worldMeshes();pieceMeshes();heroMesh(ME[M_HERO]);wingMesh(ME[M_WING]);wingBits(ME[M_WING]);ME[M_CORE].sph(PC,RP*.74f,V(1),22,240,140);}
static void sceneStatic(){}
static void sceneShots(){}
static vector<Boom>BG;
static void sceneBooms(){Rng g(4242);V up(0,1,0);auto at=[&](V d,float h){return PC+d*(RP+h);};
 for(int k=0;k<5;k++)boom(T0-.5f+k*.24f,g.r(3400,5200),V(g.r(-3000,3000),2500+k*900,g.r(-3000,3000))+gAX*2500.f,up*g.r(1500,3200)+gAX*900.f,1.2f);
 // where the cracks run, things blow out of them
 int n=0;for(int it=0;it<4000&&n<30;it++){V d=nrm(V(g.r(-1,1),g.r(-.5f,1),g.r(-1,1)));if(dot(d,nrm(V(.62f,.70f,.40f)))<.25f)continue;float bd;cellOf(d,bd);if(bd>260)continue;float t=tArr(d)+g.r(.05f,1.6f);if(t>TB-.3f)continue;boom(t,g.r(900,2600)*(1+.8f*expf(-angG(d)*2)),at(d,400),d*g.r(1500,4200),1.5f);n++;}
 // the core
 boom(TB,36000,PC+V(0,14000,0),V(0,3000,0),1.05f);boom(TB+.05f,33000,PC+V(16000,2000,14000),V(3500,0,3500),1.f);boom(TB+.10f,34000,PC+V(-14000,-8000,18000),V(-3500,-2500,2500),1.f);boom(TB+.16f,30000,PC+V(18000,16000,-14000),V(4500,4500,-2500),1.1f);boom(TB+.22f,26000,PC+V(4000,36000,6000),V(1500,16000,3500),1.7f);boom(TB+.35f,24000,PC+V(-20000,16000,-12000),V(-7000,5000,-3000),1.3f);boom(TB+.42f,24000,PC+V(12000,-26000,16000),V(4000,-9000,4000),1.3f);}
static void sceneDyn(float t){int s=curS(t);BPr=s==3?.30f:.12f;hazeSky=0;if(s==3){heavyDyn(t,[&](float q){return pose(HERO,q);},SDEF[HERO].sc);LT.push_back({pose(HERO,t).p-BPd*4000.f+V(900,1400,0),V(1.f,.60f,.32f)*(1.5e7f*mix(1.f,.35f,sst(147.4f,150.5f,t))),50});return;}
 vector<M3>&R=FR_;vector<V>&O=FO_;M3 R0_[NP],R1_[NP];V O0[NP],O1[NP];for(int k=0;k<NP;k++){frameP(k,t,R[k],O[k]);frameP(k,t-SHUT,R0_[k],O0[k]);frameP(k,t+SHUT,R1_[k],O1[k]);}
 // the tiles ride on their pieces
 V fw=nrm(gK.look-gK.p);for(size_t i=0;i<TL.size();i++){int k=TP[i];const Inst&I=TL[i].I;V p=O[k]+R[k]*I.o;V v=p-gK.p;if(dot(v,fw)<-2500)continue;if(dot(R[k]*TL[i].d,v)>0&&dot(v,v)>9e8f&&dot(R[k]*TL[i].d,nrm(v))>.25f)continue;V a[4]={R0_[k]*I.r.x,R0_[k]*I.r.y,R0_[k]*I.r.z,O0[k]+R0_[k]*I.o},b[4]={R1_[k]*I.r.x,R1_[k]*I.r.y,R1_[k]*I.r.z,O1[k]+R1_[k]*I.o};Inst J=I;J.r=mul(R[k],I.r);J.o=p;J.seed=(I.seed&0xffffff)|(uint32_t(k)<<24);addDyn(I.m,a,b,J);}
 for(int k=0;k<NP;k++)dyn(t,[&](float q){M3 r;V o;frameP(k,q,r,o);return Inst{M_P0+k,r,o,(uint32_t)k,1};});
 if(t<TB+.35f)dyn(t,[&](float){return Inst{M_CORE,{V(1,0,0),V(0,1,0),V(0,0,1)},V(0,0,0),1,1};});
 if(t<T0+.9f){dyn(t,[&](float){return gunI();});dyn(t,[&](float){return Inst{M_FOC,scl(gGM,GSC),gGO+gAX*(old::FRS*GS*GSC),3,1};});}dyn(t,[&](float){return pitI();});
 // loose wreckage, from house-size to mountain-size
 for(int i=0;i<1500;i++){Rng g(i*61+19);bool core=i>=150;float tb;V d;if(core){d=nrm(V(g.r(-1,1),g.r(-1,1),g.r(-1,1)));tb=TB+g.r(0,.35f);}else{d=nrm(V(g.r(-1,1),g.r(-.4f,1),g.r(-1,1)));tb=tArr(d)+g.r(.2f,2.2f);}if(t<tb)continue;float sp=core?g.r(9000,30000):g.r(1200,4200),sz=core?160+1500*powf(g.u(),3.f):90+520*powf(g.u(),3.f);V ax=nrm(V(g.r(-1,1),g.r(-1,1),g.r(-1,1)));float w=g.r(.2f,1.6f);V o0=PC+d*(core?RP*g.r(.75f,1.f):RP);V dr=nrm(d+V(g.r(-1,1),g.r(-1,1),g.r(-1,1))*.35f);dyn(t,[&](float q0){float q=max(0.f,q0-tb);return Inst{M_DEB+i%6,scl(rotAxis(ax,w*q+i),sz),o0+dr*(sp*q),(uint32_t)i,1};});}
 // light from inside
 float q=t-T0;float in=sst(1.2f,5.6f,q)*.6f+(t>TB?3.2f*expf(-(t-TB)*1.1f):0);LT.push_back({PC,V(1.f,.55f,.24f)*(in*1.3e9f),30000});
 if(t<T0+2.5f)LT.push_back({V(0,9000,0)+gAX*4000.f,V(1.f,.62f,.32f)*(2.2e8f*(.35f+expf(-q*1.6f))),3000});if(s==1){Pose p=pose(HERO,t);(void)p;}}
static bool sceneSurf(const Hit&h,Surf&s,float){if(heavySurf(h,s))return true;int M=h.I->m;s.sp=.04f;s.ro=.5f;float t=gT;
 if(h.k==22){V p=(h.op-PC)*(1/(RP*.74f));float a=fbm(p*5.f+V(t*.25f,0,0)+V(fbm(p*9.f,3),0,fbm(p*8.f+V(3,1,2),3))*1.2f,5);float f=clp((a-.28f)*2.4f);s.a=V(.02f);s.e=mix(V(1.1f,.22f,.035f),V(5.5f,3.0f,1.3f),f*f)*(.9f+2.5f*sst(TB-1.2f,TB,t));return true;}
 if(h.k==20||h.k==21){float dep=RP-len(h.op-PC);V d=nrm(h.op-PC);float bn=vn(h.op*(1/900.f)),b2=vn(h.op*(1/260.f));s.a=h.col*(.55f+.8f*bn);float hot=sst(1200,11000,dep);float cool=expf(-max(0.f,t-TB)*.50f);float q=max(0.f,t-tArr(d)-.1f);float lay=dep/420.f;float lf=lay-floorf(lay);float dk=(lf<.16f?1.f:0.f);float f=fbm(h.op*(1/2600.f)+V(0,t*.15f,0),4);float dk2=.35f+.9f*vn(V(lay*.9f,b2*2,bn*3));V e=mix(V(.55f,.075f,.010f),V(3.4f,1.35f,.36f),clp(hot*.9f+f*1.5f-.85f))*(hot*hot*(.25f+2.6f*f*f)*dk2*cool*sst(0,.8f,q));e+=V(1.f,.55f,.22f)*(dk*powf(b2,3.f)*1.8f*(1-hot)*sst(0,.3f,q)*expf(-q*.25f));if(h.k==20&&dep<800)e=V(0);s.e=e;return true;}
 float ta=1e9,q=-1;bool tile=(M>=M_CITY&&M<M_HERO)||(M>=M_X0&&M<M_X0+7);PWR=1;V po=h.p;if(tile){int k=h.I->seed>>24;if(k<NP)po=FR_[k].inv(h.p-FO_[k]);} // back to where this point was before anything moved
 if(tile){float bd=1e9;V d0=nrm(po-PC);if(t<TB+.2f){int k=cellOf(d0,bd);(void)k;}ta=tArr(d0);q=t-ta;if(q>0){float fl=h01(int(t*24),int(d0.x*700),int(d0.z*700));PWR=q<.5f?(fl<.5f?1.2f:.05f):.02f;}
  bool r=worldSurf(h,s,.8f,&po);if(q>-.05f&&t<TB+.2f){float n1_=vn(d0*70.f),n2=vn(d0*230.f+V(3,1,1)),n3=vn(d0*22.f+V(9,3,1));float cs=.10f+1.5f*CST*CST;q-=.55f*(1-CST);float w=(50+560*sst(0,2.6f,q))*(.25f+1.5f*n1_*n3*1.8f)*(.45f+.75f*cs);float c=expf(-powf(bd*(.6f+.8f*n2)/w,1.6f));float head=expf(-powf(q/.10f,2.f));V hot=mix(V(2.2f,.55f,.10f),V(7.f,4.2f,2.0f),clp(c*1.3f-.25f));s.e+=hot*(c*sst(-.05f,.08f,q)*(.10f+1.5f*sst(.25f,.75f,n2*.5f+n1_*.5f))*cs*(1+2.f*head));s.e+=V(1.2f,.30f,.06f)*(.10f*cs*expf(-bd/(w*4.f))*sst(0,.3f,q));}return r;}
 return worldSurf(h,s,t<T0?1.f:.2f);}
static void sceneOverlay(float t,const Cam&K,V X,V Y,V Z,Spl S){(void)Z;int s=curS(t);if(s==3){heavyGlow(t,pose(HERO,t),SDEF[HERO].sc,S,X,K);for(int i=0;i<90;i++){Rng g(i*31+7);V o=K.p+Z*g.r(20,260)+X*g.r(-120,120)+Y*g.r(-70,70);V v=BPd*g.r(20,70)+X*g.r(-6,6)+Y*g.r(-6,6);V p=o+v*(t-149.f);float ds=dot(p-K.p,Z);if(ds<5)continue;float tw=.5f+.5f*sinf(t*g.r(3,9)+i);S(p,p-v*.02f,.05f+ds*.0004f,.05f+ds*.0004f,V(1.6f,.62f,.18f)*(.8f*tw*sst(5,25,ds)),V(1.6f,.62f,.18f)*(.3f*tw));}return;}
 // glow of the fire in the thin air and dust
 float q=t-T0;V g0=V(0,6000,0)+gAX*3000.f;if(s==0&&t<T0+3.2f){float f=(.35f+1.2f*expf(-q*3.f));S(g0,g0,9000,9000,V(1.6f,.75f,.28f)*(.10f*f),V(1.6f,.75f,.28f)*(.10f*f));S(g0,g0,26000,26000,V(1.2f,.45f,.14f)*(.035f*f),V(1.2f,.45f,.14f)*(.035f*f));}
 if(t>TB){float r=t-TB;float f=expf(-r*1.0f);S(PC,PC,8.e4f+5.e4f*r,8.e4f+5.e4f*r,V(1.5f,.72f,.30f)*(.14f*f),V(1.5f,.72f,.30f)*(.14f*f));S(PC,PC,2.2e5f,2.2e5f,V(1.2f,.45f,.16f)*(.035f*f),V(1.2f,.45f,.16f)*(.035f*f));if(r<.20f){float k=1-r/.20f;S(PC,PC,2.6e5f,2.6e5f,V(3.f,2.4f,1.9f)*(1.3f*k*k),V(3.f,2.4f,1.9f)*(1.3f*k*k));}
  // glowing splinters thrown far out
  for(int i=0;i<900;i++){Rng h(i*37+5);V d=nrm(V(h.r(-1,1),h.r(-1,1),h.r(-1,1)));float sp=h.r(14000,62000)*(1+.5f*clp(d.y)),st=h.r(0,.25f);float e=r-st;if(e<0)continue;float l=h.r(1.2f,4.2f);if(e>l)continue;float k=1-e/l;V a=PC+d*(RP*.8f+sp*max(0.f,e-.05f)),b=PC+d*(RP*.8f+sp*e);float w=60+240*powf(h.u(),3.f);S(a,b,w*.5f,w,V(1.6f,.55f,.12f)*(k*.5f),V(3.8f,1.9f,.7f)*(k*k*1.2f));}}
 (void)Y;}
inline float shipKey(V){return .55f;}static V ambAt(V n,V up,V P,bool sk){(void)up;if(gT>=147.39f){float f=clp(dot(n,BPd)*.5f+.5f);return V(.05f,.022f,.010f)*(sk?1.f:f)+V(.006f,.008f,.013f);}return spaceAmb(n,P);}
static void airAt(V p,float&d,V&c){shellAir(p,d,c);if(gT>TB-1.5f)d*=1-sst(TB-1.5f,TB,gT);if(gT>147.39f)d=0;}
static float winK(const Hit&){return 1;}inline float emK(V){return 1;}inline V sceneGrade(V c){if(gT>149.4f)c=c*(1-sst(149.5f,150.95f,gT));return c;}
// ================= cameras =================
static CamT mkCam(int s){auto to=[](V a,V b){return nrm(b-a);};CUP=true;
 if(s==0){CUPV=nrm(V(-.22f,1,.05f));return craft([=](float t){float q=t-T0;V cd=nrm(V(.62f+.105f*q,.70f-.030f*q,.40f-.075f*q));return PC+cd*(180000.f-15500.f*q);},[=](float t,V c){V f=nrm(PC-c),r=nrm(cross(V(0,1,0),f));(void)t;return to(c,PC+r*15000.f+V(0,25000,0));},{},{6,1,2,0},137.76f,0);}
 if(s==1){CUPV=nrm(CAM2-PC);return craft([=](float t){return CAM2+camOff(1,t);},[=](float t,V c){V a=to(c,PC+V(0,RP*.97f,-RP*.10f)),h=to(c,smp(FL[1][HERO].W,t));V u=nrm(CAM2-PC);a=nrm(a+u*.05f);(void)h;return a;},{},{5,.95f,1.8f,0},140.95f,0);}
 if(s==2){CUPV=nrm(V(-.15f,1,.0f));return craft([=](float t){return PC+CDR*270000.f+camOff(2,t);},[=](float t,V c){(void)t;V f=nrm(PC-c),r=nrm(cross(V(0,1,0),f));return to(c,PC+r*9000.f+V(0,6000,0));},{},{5,1,1.5f,0},143.37f,0);}
 CUPV=nrm(V(.10f,1,0));V p=V(0,3.0e5f,2.0e5f);return craft([=](float t){return p+BPd*(24.f*(t-147.4f))+V(0,5.f*(t-147.4f),0);},[=](float t,V c){V r=nrm(cross(V(0,1,0),BPd)),u=cross(BPd,r);(void)c;(void)t;return nrm(BPd+r*.03f+u*-.02f);},{},{4,1,1,0},147.4f,0);}
static Cam camera(float t){static bool ok=false;if(!ok){
#pragma omp critical(cams)
 if(!ok){CT.resize(NSH);for(int k=0;k<NSH;k++)CT[k]=mkCam(k);ok=true;}}
 int s=curS(t);const float F0[4]={57,60,54,50},F1[4]={52,58,60,46};float u=clp((t-SHT[s].a)/(SHT[s].b-SHT[s].a));Cam c=camOf(CT[s],t,mix(F0[s],F1[s],u),s==1?.9f:.35f,s);
 float sh=0;if(s==0)sh=.5f*expf(-max(0.f,t-T0-.1f)*2);if(s==2){for(int i=0;i<2;i++){float e=t-(144.98f+i*.30f);sh+=(i?.7f:1.f)*(e<0?expf(e*9):expf(-e*4.5f));}sh+=1.4f*expf(-powf((t-146.62f)/.16f,2.f))+1.1f*(t>146.62f?expf(-(t-146.62f)*2.f):0);}if(s==1){for(int i=0;i<2;i++){float e=t-(142.72f+i*.24f);sh+=(i?.7f:1.f)*(e<0?expf(e*9):expf(-e*4.5f));}sh+=.35f;}
 V d=nrm(c.look-c.p),r=nrm(cross(c.up,d)),y=cross(d,r);d=nrm(d+r*(.006f*sh*n1(t*19,3))+y*(.0065f*sh*n1(t*22,5)));c.look=c.p+d*100;return c;}
