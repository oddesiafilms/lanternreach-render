#pragma once
// ================= the opening: the ship lines up its gun, three fighters come past the camera and dive on it =================
// t is story time; s is seconds of film
inline V heroC(float t){float s=t+TS;float k=sst(35.4f,37.4f,s);float zr=zR(s),z=k<=0?zr:mix(zr,ZT(t),k);float x=xR(z);if(z>-1200)x=mix(0.f,fx(z),sst(-1200,0,z));return V(x,yR(s),z);}
inline V heroB(float t){V s;float w=0,h=mix(.115f,.030f,sst(12.5f,17.f,t+TS));for(int k=-8;k<=8;k++){float q=1-k*k/81.f;s+=heroC(t+k*h)*q;w+=q;}return chart(s/w).o;}
// ================= the edit: film seconds -> scene seconds (s), and which camera is on =================
const float CUTA=7.0f,SBEG=15.70f;
inline float filmS(float ft){return ft<CUTA-1e-4f?ft:ft-CUTA+SBEG;}
static int gShot=-1;struct Edl{float s;int cam;};
const Edl EDL[]={{-99,0},{SBEG,1},{17.00f,2},{20.30f,3},{23.70f,4},{25.50f,5},{28.45f,6},{31.30f,7},{33.92f,8}};
inline int shotAt(float s){int c=0;for(auto&e:EDL)if(s>=e.s-1e-3f)c=e.cam;return c;}
struct OF{V o,T,R,U;float bank;};
inline OF oframe(float t){float h=.05f;V a=heroB(t-h),b=heroB(t),c=heroB(t+h);OF q;q.o=b;q.T=nrm(c-a);V up=nrm(b-PC);q.R=nrm(cross(up,q.T));q.U=cross(q.T,q.R);
  float H=.30f;V ac=(heroB(t+H)-b*2+heroB(t-H))/(H*H);q.bank=1.25f*tanhf(dot(ac,q.R)/260.f)*sst(12.5f,15.5f,t+TS);return q;}
// ---- part 1, seconds 0 to 12: the big ship alone in the frame; the camera falls toward it; small ships cross and go ahead
inline V camFar(float s){static const Crv y{{0,4,6.5f,8,9.4f,10.6f,11.7f,12.9f,14.1f,15.4f,17},{412000,391000,342000,268000,146000,66000,27500,10300,4300,2350,1350}},z{{0,7.5f,9.4f,10.6f,11.7f,12.9f,14.1f,15.4f,17},{-52400,-52300,-51200,-47200,-39500,-29500,-21800,-16800,-13500}},x{{0,7.5f,9.4f,10.6f,11.7f,12.9f,14.1f,15.4f,17},{-2600,-2700,-3500,-5000,-6300,-6500,-5600,-4100,-3250}};V a;float w=0;for(int k=-6;k<=6;k++){float q=1-k*k/49.f,u=s+k*.075f;a+=V(x(u),logf(y(u)),z(u))*q;w+=q;}a=a/w;return chart(V(a.x,expf(a.y),a.z)).o;}
struct Bas{V x,y,z;};
inline V cam0(){static V p;static bool ok=false;if(!ok){p=chart(V(27000,412000,-3000)).o;ok=true;}return p;}
// the gun points to the right of the frame, a little up
inline Bas farBas(){static Bas b;static bool ok=false;if(!ok){V p=cam0(),z=nrm(PC-p),g=nrm(canP(0,0,18000)-PC);V x=nrm(g-z*dot(g,z)),y=cross(z,x);float a=-.20f;b={x*cosf(a)+y*sinf(a),y*cosf(a)-x*sinf(a),z};ok=true;}return b;}
struct Run{float tp,x,y,v,ph;};
inline Run runOf(int i){switch(i){case HERO:return{3.02f,-7.5f,-3.6f,320,0};case G1:return{3.36f,13,5.0f,322,1.3f};case G2:return{3.62f,-16,7.5f,322,2.9f};case E1:return{4.10f,8.0f,-5.5f,352,.7f};case E2:return{4.38f,-12,4.5f,352,2.1f};case E3:return{4.74f,17,-7,352,4.0f};default:return{5.20f,-8,-8,352,5.2f};}}
inline V runL(int i,float s){Run r=runOf(i);float q=s-r.tp,k=sst(-.1f,1.5f,q);return V(r.x,r.y,0)+nrm(V(.050f,.018f,1))*(r.v*q)+V(13*sinf(q*1.55f+r.ph)-13*sinf(r.ph),8*sinf(q*1.25f+r.ph*1.7f)-8*sinf(r.ph*1.7f),0)*k;}
inline Pose crossPose(int i,float t){float s=t+TS;Bas b=farBas();auto L=[&](float q){return runL(i,q);};float h=.03f;V p=L(s),v=(L(s+h)-L(s-h))/(2*h);float H=.22f;V ac=(L(s+H)-p*2+L(s-H))/(H*H);V f=nrm(v+V(ac.x*1.1f,ac.y*1.1f,0));V up=nrm(V(.0f,1,0)+V(ac.x,ac.y*.3f,0)*.050f);V r=nrm(cross(up,f));Pose o;auto W=[&](V q){return b.x*q.x+b.y*q.y+b.z*q.z;};o.p=cam0()+W(p);o.m={W(r),W(cross(f,r)),W(f)};o.vel=W(v);return o;}
const int NFAR=4;
inline Pose farShip(int k,float t){float s=t+TS;Bas b=farBas();const float X[NFAR]={900,1840,3200,-2500},Y[NFAR]={-440,-885,-1470,-820},Z[NFAR]={2700,11000,24000,12500},v=430;V p0(X[k],Y[k],Z[k]);V d=nrm(V(9000,4000,420000)-p0);d=nrm(d+V(-.05f,.012f,0));V p=p0+d*(v*s);auto W=[&](V q){return b.x*q.x+b.y*q.y+b.z*q.z;};V r=nrm(cross(V(.05f,1,0),d));Pose o;o.p=cam0()+W(p);o.m={W(r),W(cross(d,r)),W(d)};return o;}
inline bool hideShip(int i,float t){float s=t+TS;if(s<7.6f)return i>E4||i==LD;if(s<15.f)return true;if(i<=E3)return false;return t<21.f;}
// ---- part 2: how the three fly together, and where the camera is while they do
inline V formO(int i,float t){float s=t+TS,n=1-sst(22.5f,24.5f,t);auto w=[&](float f,float A,int k){return A*(n1(t*f+k*9.1f,k)+.16f*n1(t*f*2.1f+k*3.1f,k+7));};
  if(i==HERO){float a=mix(1.f,.45f,sst(33,35,s));return V(w(.55f,8,21)*n*a,w(.60f,5,22)*n*a,0);}
  static const Crv xl{{11,18.4f,20.8f,28.4f,31.2f,44},{30,30,57,57,-34,-34}},yl{{11,18.4f,19.6f,20.8f,28.4f,29.8f,31.2f,44},{7,7,24,9,9,24,9,9}},zl{{11,18.4f,20.8f,28.4f,31.2f,34.5f,36.6f,38.6f,44},{-26,-26,-50,-50,14,11,5,-46,-46}};
  static const Crv xr{{11,18.2f,20.6f,28.6f,30.6f,33,44},{57,57,30,30,32,36,33}},yr{{11,18.2f,19.4f,20.6f,28.6f,30.6f,44},{12,12,-13,5,5,5,5}},zr{{11,18.2f,20.6f,28.6f,30.6f,31.2f,33.0f,44},{-52,-52,-24,-24,-10,-10,-65,-65}};
  if(i>G2){static const float X[3]={20,-19,5},Y[3]={7,13,21},Z[3]={-112,-146,-205};int j=min(i-E1,2);return V(X[j]+w(.62f,15,51+j)*n,Y[j]+w(.70f,8,55+j)*n,Z[j]+w(.35f,10,59+j)*n);}
  if(i==G1)return V(xl(s)+w(.50f,6,23)*n,yl(s)+w(.58f,4,24)*n,zl(s)+w(.3f,5,33)*n);
  return V(xr(s)+w(.47f,6,25)*n,yr(s)+w(.55f,4,26)*n,zr(s)+w(.28f,5,34)*n);}
inline Pose openPose(int i,float t){Pose fp;if(t+TS<10.5f)return crossPose(i,t);float k=i<=E3?sst(23.7f,25.2f,t):1;if(k>0){float tt=max(t,FT0+.05f);flyPose(i,tt,fp.p,fp.m,fp.vel);if(t<tt)fp.p=fp.p+fp.vel*(t-tt);}
  if(i>E3){ // the last two fall in from high behind
    auto off=[&](float s){float q=max(0.f,25.7f+.12f*(i-E1)-s);V up=nrm(fp.p-PC),bk=fp.m.z*-1.f;return up*(26*q*q)+bk*(30*q*q)+fp.m.x*((i&1?-7.f:9.f)*q*q);};
    V o=off(t),v=(off(t+.02f)-off(t-.02f))/.04f;fp.p+=o;fp.vel+=v;V f=nrm(fp.vel),u=fp.m.y,r=nrm(cross(u,f));fp.m={r,cross(f,r),f};return fp;}
  if(k>=1)return fp;OF q=oframe(t);auto at=[&](float s){OF z=oframe(s);V f=formO(i,s);return z.o+z.R*f.x+z.U*f.y+z.T*f.z;};Pose o;o.p=at(t);float h=.04f;V v=(at(t+h)-at(t-h))/(2*h);o.vel=v;
  V f0=formO(i,t),fa=(formO(i,t+.12f)-formO(i,t-.12f))/.24f,ac=(formO(i,t+.34f)-f0*2+formO(i,t+.06f-.06f-.34f+.0f))/(.34f*.34f);V f=nrm(q.T+q.R*clp(fa.x/190,-.30f,.30f)+q.U*(clp(fa.y/210,-.22f,.22f)+.03f+.05f*fabsf(q.bank)));float rl=clp(q.bank+1.05f*tanhf(ac.x/46),-1.5f,1.5f)+.05f*n1(t*1.7f,i*3+60);
  V r=nrm(cross(q.U,f)),u=cross(f,r);o.m={r*cosf(rl)-u*sinf(rl),u*cosf(rl)+r*sinf(rl),f};
  if(k>0){o.p=mix(o.p,fp.p,k);o.vel=mix(o.vel,fp.vel,k);V z=nrm(mix(o.m.z,fp.m.z,k)),y=nrm(mix(o.m.y,fp.m.y,k)),x=nrm(cross(y,z));o.m={x,cross(z,x),z};}return o;}
inline V eFrame(const OF&q,V f){return q.o+q.R*f.x+q.U*f.y+q.T*f.z;}
inline Cam rideCam(float t);
inline Cam openCam(float t){float w=t+TS;int id=gShot>=0?gShot:shotAt(w);if(id==8)return rideCam(t);Cam c;V p,d,u;float hh=1,shk=0;
  auto P=[&](int i){return openPose(i,t).p;};auto fixAt=[&](float s0,V f){return eFrame(oframe(s0-TS),f);};
  if(id==0){Bas B=farBas();p=cam0();d=nrm(nrm(PC-p)+B.x*.017f+B.y*-.006f);u=B.y;c.fov=mix(34.f,31.5f,clp(w/7));hh=.22f;for(int i:{HERO,G1,G2,E1,E2,E3,E4}){float q=w-runOf(i).tp;if(q>-.05f)shk+=(i==HERO?1.f:.55f)*expf(-max(q,0.f)*5.5f)*sst(-.05f,.03f,q);}shk=min(shk,1.3f)*1.0f;
    V hp=P(HERO);float k=.20f*sst(3.15f,4.4f,w);d=nrm(mix(d,nrm(hp-p),k));}
  else{V up;V gun=nrm(canP(0,0,14000)-(oframe(t).o));V h=P(HERO),g1=P(G1),g2=P(G2);V G=h*.6f+(g1+g2)*.2f;OF q=oframe(t);
    if(id==1){p=fixAt(16.28f+.40f*(w-16.28f),V(-9.5f,-7.5f,0));V a=nrm(oframe(t+.75f).o-p);d=nrm(mix(a,nrm(canP(0,0,14000)-p),.40f*(1-sst(16.3f,17.2f,w))));d=nrm(mix(d,nrm(G-p),.72f*sst(16.32f,16.8f,w)));c.fov=mix(60.f,44.f,sst(16.5f,17.5f,w));}
    if(id==2){float k=(w-17.0f)/3.3f;p=eFrame(q,V(mix(-34.f,-24.f,k),mix(12.f,16.f,k),mix(24.f,46.f,k)));d=nrm(h*.72f+(g1+g2)*.10f+P(E1)*.08f-p);c.fov=mix(56.f,47.f,k);}
    if(id==3){V e=formO(E2,t-.10f);p=eFrame(q,V(e.x+5.f,e.y+6.8f,e.z-25));V e2=P(E2)+q.T*10.f;d=nrm(nrm(G-p)*.62f+nrm(e2-p)*.38f);c.fov=52;}
    if(id==4){p=fixAt(24.42f+.34f*(w-24.42f),V(-10.5f,-8.5f,0));V a=nrm(oframe(25.9f-TS).o+nrm(q.o-PC)*25.f-p);d=nrm(mix(a,nrm(G-p),.60f*sst(24.45f,25.0f,w)));c.fov=mix(60.f,48.f,sst(24.6f,25.5f,w));}
    if(id==5){float k=(w-25.5f)/2.95f;p=eFrame(q,V(mix(-37.f,-42.f,k),mix(-1.f,-5.f,k),mix(-30.f,10.f,k)));d=nrm(h*.62f+(g1+g2)*.19f-p);c.fov=mix(58.f,51.f,k);}
    if(id==6){p=fixAt(28.85f+.55f*(w-28.85f),V(-17,15,0));V a=nrm(oframe(31.6f-TS).o-p);d=nrm(mix(a,nrm(canP(0,0,15000)-p),.62f)+aimDir()*.16f);d=nrm(mix(d,nrm(G-p),.46f*sst(28.9f,30.0f,w)));c.fov=55;}
    if(id==7){float k=(w-31.3f)/2.6f;p=eFrame(q,V(mix(10.f,-7.f,k),mix(3.2f,6.5f,k),mix(23.f,29.f,k)));V f0=formO(HERO,t-.10f);p=p+q.R*(f0.x*.7f)+q.U*(f0.y*.7f);d=nrm(h-q.T*16.f+q.U*1.5f-p);c.fov=54;}
    up=nrm(p-PC);u=nrm(up-d*dot(up,d));bool fixd=id==1||id==4||id==6;if(!fixd){float b=q.bank*.42f*clp(dot(d,q.T)*1.6f,-1,1);V r1=cross(u,d);u=nrm(u*cosf(b)+r1*sinf(b));}
    float bz=0;for(int i:{HERO,G1,G2,E1,E2,E3})bz+=1/(1+powf(len(P(i)-p)/20,2.f));shk=clp(bz-.10f,0,1.2f)*(fixd?.85f:.30f);hh=fixd?.55f:1.25f;}
  c.p=p;V r=nrm(cross(u,d)),y=cross(d,r);d=nrm(d+(r*(.0040f*n1(t*1.1f,41)+.0018f*n1(t*4.1f,42)+.0008f*n1(t*11.f,46))+y*(.0036f*n1(t*1.0f,43)+.0018f*n1(t*4.6f,44)+.0008f*n1(t*12.f,47)))*hh+(r*(.0075f*n1(t*17,11)+.0045f*n1(t*27,12))+y*(.0085f*n1(t*18.5f,13)+.0045f*n1(t*29,14)))*shk);u=nrm(y+r*(.010f*n1(t*.9f,45)*hh+.010f*n1(t*15,15)*shk));c.look=c.p+d*100;c.up=u;return c;}
inline Cam rideCam(float t){float w=t+TS;Cam c;Bas B=farBas();V pf=w<17?camFar(w):V(0,0,0);float j=sst(13.3f,16.0f,w);V p,d,u;
  // the camera drifts all the way round the group: above, beside, in front, beside, behind
  static const Crv bb{{12,13.5f,14.5f,15.5f,16.4f,17.3f,18.3f,19.3f,20.4f,21.4f,22.3f,23.2f,24.3f,25.4f,26.4f,27.4f,28.3f,29.2f,30.4f,31.6f,32.6f,33.6f,35.1f,36.3f,37.5f,38.5f,39.6f,41},{2200,900,420,190,96,48,8,-32,-56,-46,-6,36,64,58,24,2,24,86,160,135,86,62,38,4,-42,-46,-55,-70}},
   rr{{12,15.5f,16.4f,17.3f,18.3f,19.3f,20.4f,21.4f,22.3f,23.2f,24.3f,25.4f,26.4f,27.4f,28.3f,29.2f,30.4f,31.6f,33.2f,35.8f,41},{-60,-30,-30,-36,-42,-38,-26,-30,-43,-34,-10,-20,-36,-41,-28,-8,6,0,-6,40,40}},
   uu{{12,13.5f,15.5f,16.4f,17.3f,18.3f,19.3f,20.4f,21.4f,22.3f,23.2f,24.3f,25.4f,26.4f,27.4f,28.3f,29.2f,30.4f,31.6f,33.2f,35.8f,41},{400,150,46,24,14,11,16,21,16,8,10,13,7,-2,-5,3,16,34,26,11,3.5f,3.5f}};
  static const Crv gw{{12,15.5f,17,18.2f,23.2f,24.3f,25.4f,26.4f,28.6f,30,31.5f,33.4f,34.9f,44},{.52f,.40f,.14f,0,0,.17f,.10f,0,0,.40f,.40f,.22f,0,0}},wa{{12,16,17.2f,18.3f,22.4f,23.4f,24.3f,25.4f,26.4f,28.3f,29.5f,33,34.4f,44},{0,.08f,.18f,0,0,.24f,.38f,.22f,0,.10f,.14f,.08f,0,0}};
  static const Crv fv{{0,7.6f,10.4f,13,16,18.3f,20.4f,22.3f,24.3f,27.4f,30,33,35.2f,44},{34,34,46,62,60,53,52,54,63,55,60,56,52,52}};c.fov=fv(w);
  if(j>0){OF q=oframe(t);p=q.o-q.T*bb(w)+q.R*rr(w)+q.U*uu(w);if(j<1)p=mix(pf,p,j);}else p=pf;c.p=p;
  // where it looks
  V d0=nrm(nrm(PC-p)+B.x*.012f+B.y*-.004f),u0=B.y;
  if(w<8.5f){d=d0;u=u0;}else{V gun=nrm(canP(0,0,14000)-p);Pose h=openPose(HERO,max(t,12.f-TS));V g1=openPose(G1,max(t,12.f-TS)).p,g2=openPose(G2,max(t,12.f-TS)).p;float gk=.26f*(1-sst(31,33.4f,w));V F=h.p*(1-gk)+(g1+g2)*(gk*.5f);V dh=nrm(F-p);float sg=wa(w);V d1=dh;if(sg>0)d1=nrm(mix(dh,nrm(oframe(t+.8f).o-p),sg));float g=gw(w);if(g>0)d1=nrm(mix(d1,gun,g));
    V u1=nrm(p-PC);u1=nrm(u1-d1*dot(u1,d1));if(w>14){float b=oframe(t).bank*.34f*(1-sst(32.8f,35,w))*sst(14,16,w);V r1=cross(u1,d1);float sd=clp(dot(d1,oframe(t).T)*1.6f,-1,1);u1=nrm(u1*cosf(b*sd)+r1*sinf(b*sd));}
    float k=sst(8.6f,12.4f,w);d=nrm(mix(d0,d1,k));u=nrm(mix(u0,u1,sst(8.8f,12.8f,w)));}
  float k3=sst(37.6f,38.9f,w);
  if(k3>0){Cam f=flyCam(max(t,FT0+.05f));c.p=mix(c.p,f.p,k3);d=nrm(mix(d,nrm(f.look-f.p),k3));u=nrm(mix(u,f.up,k3));c.fov=mix(c.fov,f.fov,k3);}
  {V r=nrm(cross(u,d)),y=cross(d,r);float a=(1-k3)*mix(.16f,1.f,sst(9,13,w))*(1+.6f*sst(16,18,w)*(1-sst(30,32,w)));d=nrm(d+(r*(.0040f*n1(t*1.1f,41)+.0018f*n1(t*4.1f,42)+.0008f*n1(t*11.f,46))+y*(.0036f*n1(t*1.0f,43)+.0018f*n1(t*4.6f,44)+.0008f*n1(t*12.f,47)))*a);u=nrm(y+r*(.010f*n1(t*.9f,45)*a));}
  c.look=c.p+d*100;c.up=u;return c;}
