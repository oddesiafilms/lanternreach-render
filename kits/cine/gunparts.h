#pragma once
#include "world.h"
// the great gun, as designed, brought to a size where a jet still means something next to it
const float GS=.27f;
namespace old{
const V WPN(0,0,0);const double R0=60000.0/GS;inline bool onRoute(float,float,float,float,float){return false;}

// ================= the planet cannon: seven giant rings on six rails, sunk into the starship and aimed at the blue planet =================
const int NRING=7;const float RS0=900,RSD=1650,RIN=1380,ROUT=1960,COREr=360;const float MUZ=RS0+RSD*(NRING-1);
const float AEL=.50f;const float SA_=.479f,CA_=.878f;inline V aimDir(){Fr f=chart(WPN);return nrm(f.m.z*cosf(AEL)+f.m.y*sinf(AEL)+f.m.x*.17f);}
struct CanF{V o;M3 m;};
inline CanF canF(){static CanF c;static bool ok=false;if(!ok){Fr f=chart(WPN);V A=aimDir(),X=nrm(cross(f.m.y,A));c.m={X,cross(A,X),A};c.o=f.o+f.m.y*600.f;ok=true;}return c;}
inline V canP(float x,float y,float s){CanF c=canF();return c.o+c.m*V(x,y,s);}
// one ring, axis along z, real size in metres
inline void canRing(Mesh&m,int sd){Rng g(sd*31+7);const int N=48;auto D=[&](float a){return V(cosf(a),sinf(a),0);};
 auto seg=[&](float a0,float a1,float r0,float r1,float z0,float z1,V c,int k){V p[8];V d0=D(a0),d1=D(a1);p[0]=d0*r0+V(0,0,z0);p[1]=d0*r1+V(0,0,z0);p[2]=d1*r1+V(0,0,z0);p[3]=d1*r0+V(0,0,z0);for(int i=0;i<4;i++)p[i+4]=p[i]+V(0,0,z1-z0);m.hexa(p,c,k,true);};
 for(int i=0;i<N;i++){float a=2*PI*i/N,b=2*PI*(i+1)/N,e=.004f;bool key=i%8==0;float ro=ROUT-(i%2?55:0)+(key?150:0),zz=(key?330:i%2?235:270);
  seg(a+e,b-e,1470,ro,-zz,zz,gray(g,.13f,.20f),1);seg(a,b,RIN,1480,-190,190,gray(g,.07f,.10f),2);
  // plates standing off the outside
  for(int q=0;q<3;q++){float u=mix(a+.012f,b-.03f,g.u()),w=g.r(.012f,.05f),h=g.r(14,70);float z=g.r(-.75f,.75f)*zz,l=g.r(30,120);seg(u,u+w,ro-4,ro+h,z-l,z+l,gray(g,.10f,.24f),2);}
  // cooling fins between the key blocks
  if(!key)for(int q=0;q<4;q++){float u=mix(a,b,(q+.5f)/4);seg(u-.0035f,u+.0035f,ro-6,ro+58,-zz*.8f,zz*.8f,V(.12f),8);}
  // coils facing the barrel, glowing when the ring is charged
  for(int w=-1;w<=1;w++){seg(a,b,RIN-12,RIN+4,w*110.f-17,w*110.f+17,V(1,1,1),3);}for(int w=0;w<10;w++){float u=mix(a,b,(w+.5f)/10);seg(u-.0030f,u+.0030f,RIN-30,RIN+6,-168,168,V(.13f),8);}
  for(int s=-1;s<=1;s+=2){float zf=s*(zz+3);for(int w=0;w<2;w++)seg(a,b,1540+w*66,1556+w*66,min(zf,zf-s*8.f),max(zf,zf-s*8.f),V(1,1,1),3);for(int w=0;w<5;w++){float u=mix(a,b,(w+.5f)/5);seg(u-.006f,u+.006f,1524,1640,min(zf-s*4.f,zf+s*16.f),max(zf-s*4.f,zf+s*16.f),V(.12f),8);}}
  if(key)for(int s=-1;s<=1;s+=2){V c=D((a+b)/2)*1790.f+V(0,0,s*(zz+10));m.box(c,{70,70,14},gray(g,.10f,.16f),2,true);}}
 for(int i=0;i<1500;i++){float a=g.r(0,2*PI),s=6+52*powf(g.u(),2.4f);float r=g.r(1500,1930);int sg=g.u()<.5f?-1:1;V c=D(a)*r+V(0,0,sg*g.r(232,272));V d=D(a),u(-d.y,d.x,0);V h(s*g.r(.4f,1.f),s*g.r(.3f,1.f),s*g.r(.3f,.8f));V p[8];for(int k=0;k<8;k++){int x=(k&3)==1||(k&3)==2,y=(k&3)>=2;p[k]=c+d*(x?h.x:-h.x)+u*(y?h.y:-h.y)+V(0,0,k>=4?h.z:-h.z);}m.hexa(p,gray(g,.09f,.26f),i%5?2:8,true);if(i%19==0){V q=c+V(0,0,sg*(h.z+2));m.box(q,{4,4,2},i%3?AMB*.8f:REDL,3,true);}}}
// the rails between two rings, z from 0 to L
inline void canBay(Mesh&m,int sd,float L){Rng g(sd*17+3);auto D=[&](float a){return V(cosf(a),sinf(a),0);};
 for(int r=0;r<6;r++){float a=PI/6+r*PI/3;V d=D(a),u(-d.y,d.x,0);auto bx=[&](float dr,float du,float z,float hr,float hu,float hz,V c,int k){V cc=d*(1690+dr)+u*du+V(0,0,z);V p[8];for(int q=0;q<8;q++){int x=(q&3)==1||(q&3)==2,y=(q&3)>=2;p[q]=cc+d*(x?hr:-hr)+u*(y?hu:-hu)+V(0,0,q>=4?hz:-hz);}m.hexa(p,c,k,true);};
  for(int s1=-1;s1<=1;s1+=2)for(int s2=-1;s2<=1;s2+=2)bx(s1*92.f,s2*118.f,L/2,26,26,L/2-250,gray(g,.12f,.18f),2);
  int n=12;for(int i=0;i<n;i++){float z=mix(290,L-290,(i+.5f)/n),h=(L-580)/n/2;bx(0,0,z,g.r(48,84),g.r(60,108),h*g.r(.62f,.94f),gray(g,.10f,.19f),1);bx(0,0,z-h,104,132,12,gray(g,.13f,.19f),2);}
  // inner accelerator rail: carries the light that runs toward the muzzle
  bx(-150,0,L/2,14,34,L/2-230,V(.10f),8);bx(-168,0,L/2,5,15,L/2-230,V(1,1,1),3);bx(140,0,L/2,9,7,L/2-240,V(1,1,1),3);
  for(int i=0;i<150;i++){float s=4+34*powf(g.u(),2.2f);int f=g.i(3);float z=g.r(300,L-300);bx(f==0?122:g.r(-90,90),f==0?g.r(-110,110):(f==1?146:-146),z,s*g.r(.3f,1),s*g.r(.3f,1),s*g.r(.5f,2.2f),gray(g,.09f,.24f),2);}
  // cross braces to the next rail
  V d2=D(a+PI/3);for(int i=0;i<4;i++){float z0=mix(260,L-260,i/4.f),z1=mix(260,L-260,(i+1)/4.f);V A=d*1690.f+V(0,0,z0),B=d2*1690.f+V(0,0,z1),C=d*1690.f+V(0,0,z1),E=d2*1690.f+V(0,0,z0);m.cyl(A,B,17,17,8,V(.15f),8);m.cyl(C,E,17,17,8,V(.15f),8);if(i)m.cyl(A,E,22,22,8,V(.17f),8);}}
 for(int sx=0;sx<6;sx++){float a0=PI/6+sx*PI/3+.115f,a1=a0+PI/3-.23f;for(int j=0;j<3;j++){if((sx*5+j*3+sd)%7==0)continue;float z0=mix(250,L-250,(j+.06f)/3),z1=mix(250,L-250,(j+.94f)/3);int nn=9;float off=g.r(0,46);for(int i=0;i<nn;i++){float u0=mix(a0,a1,i/(float)nn),u1=mix(a0,a1,(i+1)/(float)nn);if(g.u()<.06f)continue;V p[8];float r0=1830+off,r1=r0+34+(i%3==1?18:0);V d0=D(u0),d1=D(u1);p[0]=d0*r0+V(0,0,z0);p[1]=d0*r1+V(0,0,z0);p[2]=d1*r1+V(0,0,z0);p[3]=d1*r0+V(0,0,z0);for(int k=0;k<4;k++)p[k+4]=p[k]+V(0,0,z1-z0);m.hexa(p,gray(g,.12f,.21f),2,true);
     for(int k=0;k<7;k++){float ua=g.r(u0+.004f,u1-.02f),s=5+44*powf(g.u(),2.2f),zz=g.r(z0+60,z1-60);V d=D(ua),uu(-d.y,d.x,0),cc=d*(r1+s*.18f)+V(0,0,zz);V h(s*g.r(.2f,.7f),s*g.r(.3f,1.f),s*g.r(.5f,2.4f));V e[8];for(int q=0;q<8;q++){int x=(q&3)==1||(q&3)==2,y=(q&3)>=2;e[q]=cc+d*(x?h.x:-h.x)+uu*(y?h.y:-h.y)+V(0,0,q>=4?h.z:-h.z);}m.hexa(e,gray(g,.09f,.25f),k%3?2:1,true);if(g.u()<.05f)m.box(cc+d*(h.x+2),{4,4,4},g.u()<.7f?AMB*.8f:REDL,3,true);}}
     for(int e=0;e<2;e++){float zz=e?z1:z0;for(int i=0;i<nn;i++){float u0=mix(a0,a1,i/(float)nn),u1=mix(a0,a1,(i+1)/(float)nn);V p[8];float r0=1822+off,r1=r0+78;V d0=D(u0),d1=D(u1);p[0]=d0*r0+V(0,0,zz-13);p[1]=d0*r1+V(0,0,zz-13);p[2]=d1*r1+V(0,0,zz-13);p[3]=d1*r0+V(0,0,zz-13);for(int k=0;k<4;k++)p[k+4]=p[k]+V(0,0,26);m.hexa(p,gray(g,.10f,.15f),2,true);}}}}
 for(int i=0;i<5;i++){float a=-PI/2+(i-2)*.11f;V d=D(a)*(2010.f+g.r(0,40));float r=g.r(34,62);m.cyl(d+V(0,0,180),d+V(0,0,L-180),r,r,18,gray(g,.12f,.2f),8);for(int k=1;k<14;k++)m.cyl(d+V(0,0,L*k/14.f-9),d+V(0,0,L*k/14.f+9),r*1.16f,r*1.16f,18,V(.10f),8);}}
// breech: the back of the gun, z from -4200 to 700
inline void canBreech(Mesh&m){Rng g(77);auto D=[&](float a){return V(cosf(a),sinf(a),0);};const int N=72;
 struct St{float z0,z1,r0,r1;int k;float c;};const St S[]={{-4300,-3900,900,1300,1,.15f},{-3900,-3300,1500,1720,1,.14f},{-3300,-3180,1900,1900,2,.09f},{-3180,-2100,1760,1880,1,.16f},{-2100,-1960,2120,2120,2,.09f},{-1960,-900,1900,2020,1,.15f},{-900,-760,2280,2280,2,.10f},{-760,300,2060,2120,1,.16f},{300,520,2320,2320,2,.10f},{520,700,2080,2000,1,.14f}};
 for(auto&s:S){V sc(s.c*.70f,s.c*.73f,s.c*.80f);m.cyl({0,0,s.z0},{0,0,s.z1},s.r0,s.r1,N,sc,s.k,false);for(int e=0;e<2;e++){float z=e?s.z1:s.z0,R=e?s.r1:s.r0;const float ri=432;for(int q=0;q<3;q++){float a0=mix(ri,R,q/3.f),a1=mix(ri,R,(q+1)/3.f);for(int i=0;i<N;i++){float a=2*PI*i/N,b=2*PI*(i+1)/N;m.quad(D(a)*a0+V(0,0,z),D(b)*a0+V(0,0,z),D(b)*a1+V(0,0,z),D(a)*a1+V(0,0,z),sc*(.75f+.4f*h01(i/3,q,e)),2);}}}}
 for(int i=0;i<2600;i++){const St&s=S[1+g.i(9)];float a=g.r(0,2*PI),z=g.r(s.z0,s.z1),r=mix(s.r0,s.r1,(z-s.z0)/(s.z1-s.z0));float q=8+90*powf(g.u(),2.3f);V d=D(a),u(-d.y,d.x,0),c=d*(r+q*.12f)+V(0,0,z);V h(q*g.r(.25f,.9f),q*g.r(.4f,1.f),q*g.r(.4f,1.4f));V p[8];for(int k=0;k<8;k++){int x=(k&3)==1||(k&3)==2,y=(k&3)>=2;p[k]=c+d*(x?h.x:-h.x)+u*(y?h.y:-h.y)+V(0,0,k>=4?h.z:-h.z);}m.hexa(p,gray(g,.09f,.25f),g.u()<.35f?1:2,true);if(i%17==0)m.box(c+d*(h.x+2),{5,5,5},i%4?AMB*.8f:REDL,3,true);}
 for(int b=0;b<4;b++){float z=b==0?-2600:b==1?-1400:b==2?-260:-3600;for(int i=0;i<N;i++){float a=2*PI*(i+.5f)/N;V d=D(a),u(-d.y,d.x,0);float r=(b==3?1640:b==0?1840:b==1?1975:2100)+6;V p[8];for(int k=0;k<8;k++){int x=(k&3)==1||(k&3)==2,y=(k&3)>=2;p[k]=d*(r+(x?7:-7))+u*(y?50.f:-50.f)+V(0,0,z+(k>=4?46:-46));}m.hexa(p,V(1,1,1),3,true);}}}
// cage and arm around the core; the arm reaches from the muzzle ring (-x) to the cage
inline void canCage(Mesh&m){Rng g(9);const float R=COREr+64;for(int k=0;k<3;k++){int n=64;for(int i=0;i<n;i++){float a=2*PI*i/n,b=2*PI*(i+1)/n;auto D=[&](float q){V v(cosf(q),sinf(q),0);if(k==1)v=V(cosf(q),0,sinf(q));if(k==2)v=V(0,cosf(q),sinf(q));return v;};V ax=k==0?V(0,0,1):k==1?V(0,1,0):V(1,0,0);V p[8];for(int s=0;s<2;s++){V d=D(s?b:a);p[s?4:0]=d*(R-20)-ax*30.f;p[s?5:1]=d*(R+34)-ax*30.f;p[s?6:2]=d*(R+34)+ax*30.f;p[s?7:3]=d*(R-20)+ax*30.f;}m.hexa(p,gray(g,.09f,.15f),2,true);if(i%4==0)m.box(D((a+b)/2)*(R+40),{26,26,26},gray(g,.12f,.2f),2,true);}}
 // clamp
 m.box({-R-70,0,0},{80,190,190},V(.13f),2,true);for(int s=-1;s<=1;s+=2)for(int q=-1;q<=1;q+=2){m.box({-R+30,s*150.f,q*150.f},{150,34,34},V(.15f),2,true);}
 for(int i=0;i<160;i++){float s=5+30*powf(g.u(),2);m.box({-R-70+g.r(-84,84),g.r(-190,190),g.u()<.5f?-192.f:192.f},{s,s*g.r(.4f,1),s*.5f},gray(g,.10f,.24f),2,true);}}
inline void canArm(Mesh&m){Rng g(19);const float L=RIN-(COREr+64)-120; // along +x from the ring wall toward the core
 for(int s1=-1;s1<=1;s1+=2)for(int s2=-1;s2<=1;s2+=2)m.box({L/2,s1*78.f,s2*78.f},{L/2+60,19,19},gray(g,.13f,.18f),2,true);
 int n=9;for(int i=0;i<n;i++){float x=(i+.5f)*L/n;m.box({x,0,0},{L/n*.40f,g.r(48,66),g.r(48,66)},gray(g,.10f,.18f),1,true);m.box({x-L/n*.5f,0,0},{8,104,104},gray(g,.12f,.17f),2,true);for(int s=-1;s<=1;s+=2){m.cyl({x-L/n*.5f,s*78.f,-78},{x+L/n*.5f,s*78.f,78},9,9,8,V(.16f),8);m.cyl({x-L/n*.5f,-78,s*78.f},{x+L/n*.5f,78,s*78.f},9,9,8,V(.16f),8);}}
 m.box({20,0,0},{110,230,230},V(.12f),2,true);for(int i=0;i<4;i++){float a=PI/4+i*PI/2;m.cyl({40,cosf(a)*250,sinf(a)*250},{L*.62f,cosf(a)*96,sinf(a)*96},26,18,12,V(.17f),8);}
 for(int i=0;i<260;i++){float s=3+20*powf(g.u(),2);int f=g.i(4);V c(g.r(0,L),f<2?(f?86.f:-86.f):g.r(-80,80),f<2?g.r(-80,80):(f==2?86.f:-86.f));m.box(c,{s*g.r(.5f,2),s,s},gray(g,.10f,.26f),2,true);}
 for(int s=-1;s<=1;s+=2)m.box({L/2,0,s*100.f},{L/2,5,3},V(1,1,1),3,true);}


// ================= the outside of the great gun: stepped armour sleeves, four claws round the muzzle, and the fortress that carries it =================
struct GunB{Mesh&m;Rng g;float b=.125f;V col(float k){float a=b*k*g.r(.74f,1.26f),c=g.r(-.05f,.05f);return V(a*(.93f+c*.5f),a*.97f,a*(1.09f-c));}
 // a curved armour sleeve; a in radians, s along the barrel
 void sleeve(float a0,float a1,float s0,float s1,float ra,float rb,float th){auto P=[&](float a,float s,float o){float r=mix(ra,rb,(s-s0)/(s1-s0))+o;return V(cosf(a)*r,sinf(a)*r,s);};int nA=max(3,int((a1-a0)*ra/620)),nS=max(3,int((s1-s0)/760));
  auto cell=[&](float u0,float u1,float v0,float v1,float lo,float hi,float in,V c,int k){V p[8];float da=in/ra;for(int i=0;i<8;i++){bool x=(i&3)==1||(i&3)==2,y=(i&3)>=2,z=i>=4;float n=y?1:0;p[i]=P(x?u1-n*da:u0+n*da,z?v1-n*in:v0+n*in,y?hi:lo);}m.hexa(p,c,k,true);};
  for(int i=0;i<nA;i++)for(int j=0;j<nS;j++)cell(mix(a0,a1,i/(float)nA),mix(a0,a1,(i+1)/(float)nA),mix(s0,s1,j/(float)nS),mix(s0,s1,(j+1)/(float)nS),0,th,0,col(.55f),2);
  // plates of mixed size on top
  for(int i=0;i<nA;i++)for(int j=0;j<nS;){int w=1+(g.u()<.45f)+(g.u()<.2f);w=min(w,nS-j);float e=.018f;float h=th+30+floorf(g.u()*4)*26;if(g.u()>.05f){cell(mix(a0,a1,(i+e)/nA),mix(a0,a1,(i+1-e)/nA),mix(s0,s1,(j+e)/nS),mix(s0,s1,(j+w-e)/nS),th-4,h,18,col(1.f),2);
     for(int q=0;q<9*w;q++){float x=8+75*powf(g.u(),2.7f),u=mix(a0,a1,(i+g.r(.12f,.88f))/nA),v=mix(s0,s1,(j+g.r(.08f*w,.92f*w))/nS),da=x*g.r(.35f,1)/ra,dv=x*g.r(.4f,1.5f);cell(u-da,u+da,v-dv,v+dv,h-3,h+x*g.r(.15f,.8f),0,col(g.r(.65f,1.3f)),g.u()<.4f?1:2);}}j+=w;}
  // heavy lips at both ends, and ribs down the long edges
  for(int e=0;e<2;e++){float v=e?s1-190:s0;for(int i=0;i<nA*2;i++)cell(mix(a0,a1,i/(nA*2.f))-.0005f,mix(a0,a1,(i+1)/(nA*2.f)),v,v+190,-60,th+190,40,col(.8f),2);}
  for(int e=0;e<2;e++){float u=e?a1:a0,da=70/ra;for(int j=0;j<nS*2;j++){float v0=mix(s0,s1,j/(nS*2.f)),v1=mix(s0,s1,(j+.86f)/(nS*2.f));cell(u-da,u+da,v0,v1,-90,th+80,14,col(.7f),1);}V p0=P(u+(e?.012f:-.012f),(s0+s1)/2,th*.35f);(void)p0;for(int j=0;j<nS;j++){float v0=mix(s0,s1,(j+.15f)/nS),v1=mix(s0,s1,(j+.85f)/nS),w=u+(e?1:-1)*(da+.004f);V q0=P(w,v0,th*.45f),q1=P(w,v1,th*.45f);m.cyl(q0,q1,16,16,6,V(1,1,1),3);}}}
 // one claw: a tapered blade that swells past the muzzle and closes in at the tip
 void claw(float a,float s0,float s1){const int N=16;V d(cosf(a),sinf(a),0),u(-sinf(a),cosf(a),0);static const Crv R{{0,.12f,.45f,.66f,.84f,1},{2300,2560,2560,2960,2700,1850}},W{{0,.12f,.45f,.70f,.90f,1},{430,680,640,560,330,90}},H{{0,.12f,.45f,.70f,.90f,1},{260,520,560,640,420,120}};auto P=[&](float t,float x,float y){return d*(R(t)+y*H(t))+u*(x*W(t))+V(0,0,mix(s0,s1,t));};
  for(int i=0;i<N;i++){float t0=i/(float)N,t1=(i+.94f)/N;for(int h=-1;h<=1;h+=2){V p[8]={P(t0,h*.06f,-1),P(t0,h*1.f,-.55f),P(t0,h*.92f,.35f),P(t0,h*.06f,1),P(t1,h*.06f,-1),P(t1,h*1.f,-.55f),P(t1,h*.92f,.35f),P(t1,h*.06f,1)};m.hexa(p,col(1.f),2,true);}
   {V p[8]={P(t0,-.5f,-.8f),P(t0,.5f,-.8f),P(t0,.5f,.7f),P(t0,-.5f,.7f),P((i+1)/(float)N,-.5f,-.8f),P((i+1)/(float)N,.5f,-.8f),P((i+1)/(float)N,.5f,.7f),P((i+1)/(float)N,-.5f,.7f)};m.hexa(p,V(.06f),2,true);}
   // light along the inner edge
   {V p[8]={P(t0,-.10f,-1.10f),P(t0,.10f,-1.10f),P(t0,.10f,-.95f),P(t0,-.10f,-.95f),P(t1,-.10f,-1.10f),P(t1,.10f,-1.10f),P(t1,.10f,-.95f),P(t1,-.10f,-.95f)};if(i>1)m.hexa(p,V(1,1,1),3,true);}
   for(int q=0;q<34;q++){float t=mix(t0,t1,g.u()),x=(g.u()<.5f?-1:1)*g.r(.2f,.95f),y=mix(1.f,.35f,fabsf(x));float e=10+80*powf(g.u(),2.5f)*(W(t)/680+.1f);V c=P(t,x,y);m.box(c,{e*g.r(.3f,1),e*g.r(.3f,1),e*g.r(.5f,1.8f)},col(g.r(.65f,1.25f)),g.u()<.4f?1:2,true);}}
  }};
static void gunOuter(Mesh&m){GunB G{m,Rng(611)};const float q=PI/4;for(int i=0;i<8;i++)G.sleeve(i*q+.050f,(i+1)*q-.050f,-2600,5300,3750,3250,300);for(int i=0;i<4;i++)G.sleeve(i*2*q+.20f,(i+1)*2*q-.20f,5750,12600,2780,2520,230);for(int i=0;i<4;i++)G.claw(q+i*2*q,12300,27500);
 // collars where the sleeves step down
 for(float s:{5520.f,12500.f}){float r=s<6000?3050:2420;for(int i=0;i<64;i++){float a=2*PI*i/64,b=2*PI*(i+.9f)/64;V p[8];for(int k=0;k<8;k++){bool x=(k&3)==1||(k&3)==2,y=(k&3)>=2,z=k>=4;float an=x?b:a,rr=r+(y?230.f:-160.f);p[k]=V(cosf(an)*rr,sinf(an)*rr,s+(z?170.f:-170.f));}m.hexa(p,G.col(.7f),1,true);}}}
// everything bolted onto the outside
static V rp(float a,float r,float s){return V(cosf(a)*r,sinf(a)*r,s);}
static void gunParts(Mesh&m){GunB G{m,Rng(977)};Rng&g=G.g;
 auto pol=[&](float a0,float a1,float r0,float r1,float s0,float s1,V c,int k,float in=0){V p[8];for(int i=0;i<8;i++){bool x=(i&3)==1||(i&3)==2,y=(i&3)>=2,z=i>=4;float n=y?in:0;p[i]=rp(x?a1-n/r1:a0+n/r1,y?r1:r0,z?s1-n:s0+n);}m.hexa(p,c,k,true);};
 // four lesser barrels, each with its own coils and a glowing mouth
 for(int q=0;q<4;q++){float a=q*PI/2;V d=rp(a,1,0),u=rp(a+PI/2,1,0),o=d*4650.f;auto cy=[&](float s0,float s1,float r0,float r1,float c,int k,bool cap=true){m.cyl(o+V(0,0,s0),o+V(0,0,s1),r0,r1,44,G.col(c),k,cap);};
  cy(-3200,-2200,420,640,.8f,2);cy(-2200,1500,640,640,1.f,2);cy(1500,1900,780,780,.65f,2);cy(1900,9000,460,420,1.f,2);cy(9000,9500,600,600,.65f,2);cy(9500,16200,330,280,1.f,2);cy(16200,17300,430,470,.8f,2,false);cy(17300,17420,470,430,.6f,2,false);cy(17400,16500,400,250,.3f,2,false);m.cyl(o+V(0,0,16560),o+V(0,0,16600),250,250,32,V(1,1,1),3);
  for(int i=0;i<9;i++){float s=2500+i*720.f;m.cyl(o+V(0,0,s),o+V(0,0,s+240),560,560,44,G.col(.75f),2);m.cyl(o+V(0,0,s+250),o+V(0,0,s+300),500,500,44,V(1,1,1),3);}
  for(float s:{-1200.f,900.f,4600.f,8300.f}){float w=s<1500?260:170;V p[8];for(int i=0;i<8;i++){bool x=(i&3)==1||(i&3)==2,y=(i&3)>=2,z=i>=4;p[i]=d*(y?4300.f:(s<5400?3500.f:2850.f))+u*((x?1:-1)*(y?w:w*2.1f))+V(0,0,s+(z?1:-1)*(y?230.f:420.f));}m.hexa(p,G.col(.85f),1,true);}
  for(int i=0;i<240;i++){float s=g.r(-2100,15800),r=s<1500?640:s<9000?450:310,b=g.r(0,2*PI),e=10+70*powf(g.u(),2.5f)*(r/640+.2f);V n=d*cosf(b)+u*sinf(b);m.box(o+n*r+V(0,0,s),{e*g.r(.4f,1),e*g.r(.4f,1),e*g.r(.6f,2)},G.col(g.r(.65f,1.25f)),g.u()<.35f?1:2,true);}}
 // cooling fins on the diagonals, in banks
 for(int q=0;q<4;q++)for(int j=0;j<9;j++){float a=PI/4+q*PI/2+(j-4)*.082f,s0=-900+fabsf(j-4.f)*260,s1=4700-fabsf(j-4.f)*330,R=5650-fabsf(j-4.f)*230;V d=rp(a,1,0),u=rp(a+PI/2,1,0);V p[8]={d*3500.f-u*46.f+V(0,0,s0),d*3500.f+u*46.f+V(0,0,s0),d*R+u*26.f+V(0,0,s0+900),d*R-u*26.f+V(0,0,s0+900),d*3500.f-u*46.f+V(0,0,s1),d*3500.f+u*46.f+V(0,0,s1),d*R+u*26.f+V(0,0,s1-350),d*R-u*26.f+V(0,0,s1-350)};m.hexa(p,G.col(.75f),2,true);m.box(d*(R+16)+V(0,0,(s0+900+s1-350)/2),V(20,20,(s1-s0-1250)/2),V(1,1,1),3,true);}
 // pistons across the step in the barrel
 for(int q=0;q<8;q++){float a=q*PI/4+PI/8;V o=rp(a,3180,0);m.cyl(o+V(0,0,3600),o+V(0,0,7600),250,250,30,G.col(.9f),2);m.cyl(rp(a,3100,7600),rp(a,2920,11400),130,130,26,V(.30f,.30f,.31f),8);m.cyl(rp(a,2920,11400),rp(a,2920,12000),260,260,30,G.col(.7f),2);for(float s:{3700.f,5600.f,7450.f})m.cyl(o+V(0,0,s),o+V(0,0,s+160),310,310,30,G.col(.6f),2);}
 // control tower and masts on top of the breech sleeve (+y)
 {float y=3900;for(int k=0;k<5;k++){float w=1150-k*190,l=1900-k*300,h=k==0?500:430;V c(0,y+h/2,900-k*160.f);m.frusY(c-V(0,h/2,0),V(w,0,l),c+V(0,h/2,0),V(w*.86f,0,l*.88f),G.col(1.f),1);m.box(c+V(0,h/2,0),{w*.90f,26,l*.92f},G.col(.6f),2,true);m.box(c+V(0,h*.18f,l*.95f),{w*.8f,16,8},V(1,.58f,.24f)*.9f,3,true);for(int i=0;i<70;i++){float e=12+70*powf(g.u(),2.5f);int f=g.i(4);V p=f<2?V((f?1:-1)*w*.93f,g.r(-.45f,.45f)*h,g.r(-.9f,.9f)*l):V(g.r(-.9f,.9f)*w,g.r(-.45f,.45f)*h,(f==2?1:-1)*l*.94f);m.box(c+p,{e*g.r(.4f,1),e*g.r(.4f,1.4f),e*g.r(.4f,1)},G.col(g.r(.65f,1.25f)),g.u()<.5f?1:2,true);}y+=h;}
  m.box({0,y+130,700},{760,130,240},G.col(1.1f),1,true);m.box({0,y+150,948},{700,34,8},V(1,.62f,.30f)*1.3f,3,true);for(int s=-1;s<=1;s++){m.cyl({s*430.f,y+200,500},{s*430.f,y+(s?1500.f:2300.f),430},42,10,12,G.col(.7f),8);m.box({s*430.f,y+(s?1510.f:2310.f),430},{26,26,26},REDL*2.2f,3,true);}}
 // feed pipes from the tanks up into the breech
 for(int s=-1;s<=1;s+=2)for(int k=0;k<4;k++){V a(s*(4300.f+k*220),-2600.f+k*380,-3300.f-k*160),b(s*(3500.f),-700.f+k*640,-1500.f+k*300),mid=mix(a,b,.5f)+V(s*900.f,700,-300);V pv=a;for(int i=1;i<=10;i++){float t=i/10.f;V p=a*((1-t)*(1-t))+mid*(2*t*(1-t))+b*(t*t);m.cyl(pv,p,190,190,22,G.col(k&1?.5f:.75f),8);m.cyl(p-nrm(p-pv)*26.f,p+nrm(p-pv)*26.f,232,232,22,G.col(.55f),8);pv=p;}}}
// the big focusing ring that turns round the claws; axis along z
const float GK=.50f,FRS0=15400,FRS=FRS0*GK,FRR=5200;
// the outside is drawn long and then pushed together: a short, heavy gun
static void shorten(Mesh&m){for(auto&p:m.P)if(p.z>0)p.z*=GK;}
static void focusRing(Mesh&m){GunB G{m,Rng(1201)};Rng&g=G.g;const int N=72;auto pol=[&](float a0,float a1,float r0,float r1,float s0,float s1,V c,int k){V p[8];for(int i=0;i<8;i++){bool x=(i&3)==1||(i&3)==2,y=(i&3)>=2,z=i>=4;p[i]=rp(x?a1:a0,y?r1:r0,z?s1:s0);}m.hexa(p,c,k,true);};
 for(int i=0;i<N;i++){float a=2*PI*i/N,b=2*PI*(i+1)/N;bool key=i%9<2;pol(a,b,FRR-330,FRR+330,-330,330,G.col(.6f),2);if(i%9!=4)pol(a+.004f,b-.004f,FRR-380,FRR+(key?760:430),key?-620:-430,key?620:430,G.col(1.f),2);pol(a,b,FRR-420,FRR-384,-90,90,V(1,1,1),3);for(int s=-1;s<=1;s+=2)pol(a+.01f,b-.01f,FRR-60,FRR+60,s>0?432:-446,s>0?446:-432,V(1,1,1),3);}
 for(int i=0;i<1100;i++){float a=g.r(0,2*PI),e=12+110*powf(g.u(),2.6f);int f=g.i(3);V c=f==0?rp(a,FRR+430,g.r(-380,380)):rp(a,FRR+g.r(-300,380),f==1?430:-430);m.box(c,{e*g.r(.4f,1),e*g.r(.4f,1),e*g.r(.4f,1)},G.col(g.r(.6f,1.3f)),g.u()<.4f?1:2,true);}
 // emitters pointing inward at the claws
 for(int i=0;i<8;i++){float a=2*PI*(i*9+1)/N;V d=rp(a,1,0);m.cyl(d*(FRR-330),d*(FRR-1000),300,170,30,G.col(.9f),2);m.cyl(d*(FRR-1000),d*(FRR-1050),190,190,30,G.col(.6f),2);m.cyl(d*(FRR-1052),d*(FRR-1064),140,140,24,V(1,1,1),3);}}
static void focusArms(Mesh&m){GunB G{m,Rng(1301)};for(int q=0;q<4;q++){float a=q*PI/2+.0f;V d=rp(a,1,0),u=rp(a+PI/2,1,0);(void)0;for(int s=-1;s<=1;s+=2){V p[8];V c0=d*2750.f+u*(s*760.f)+V(0,0,11200),c1=d*(FRR-250)+u*(s*420.f)+V(0,0,FRS0-900);for(int i=0;i<8;i++){bool x=(i&3)==1||(i&3)==2,y=(i&3)>=2,z=i>=4;V c=z?c1:c0;float w=z?120:240;p[i]=c+u*((x?1:-1)*w)+d*((y?1:-1)*w*1.3f);}m.hexa(p,G.col(.9f),1,true);}
  m.box(d*(FRR-60.f)+V(0,0,FRS0-900),V(520,520,170),G.col(.7f),2,true);}}
// round energy tanks beside the fortress, in ground coordinates
static void gunTanks(Mesh&m){GunB G{m,Rng(1409)};Rng&g=G.g;for(int s=-1;s<=1;s+=2)for(int k=0;k<2;k++){V c(s*(6900.f+k*900),1500.f-k*350,-5200.f-k*4300);float R=2050-k*350;m.sph(c,R,G.col(1.05f),2,72,40);for(int b=-1;b<=1;b++){float y=b*R*.42f,r=sqrtf(R*R-y*y);m.cyl(c+V(0,y-70,0),c+V(0,y+70,0),r+46,r+46,84,G.col(.6f),2);if(b)m.cyl(c+V(0,y+b*90,0),c+V(0,y+b*130,0),r-b*b*8+22,r+22,84,V(1,1,1),3);}m.cyl(c+V(0,-R*.55f,0),V(c.x,-900,c.z),R*.80f,R*1.05f,60,G.col(.8f),1);for(int i=0;i<10;i++){float a=2*PI*i/10;V d(cosf(a),0,sinf(a));m.cyl(c+d*(R*1.02f),V(c.x,-700,c.z)+d*(R*1.35f),90,130,16,G.col(.75f),8);}
  for(int i=0;i<260;i++){V n=nrm(V(g.r(-1,1),g.r(-.4f,1),g.r(-1,1)));float e=12+80*powf(g.u(),2.5f);m.box(c+n*(R+e*.2f),{e*g.r(.4f,1),e*g.r(.4f,1),e*g.r(.4f,1)},G.col(g.r(.6f,1.25f)),g.u()<.3f?1:2,true);}m.cyl(c+V(0,R,0),c+V(0,R+420,0),260,200,30,G.col(.7f),2);}}
// ================= the pit: a stepped well sunk into the planet; ground coordinates round WPN, x right, y up, z along the gun =================
const float PITR=9700,PITOUT=11400,PITF=-4300,GUNY=600;
inline float sagY(float x,float z){return -(x*x+z*z)*GS/(2*60000.f);}
static void gunPit(Mesh&m){GunB G{m,Rng(2027)};Rng&g=G.g;const int N=144;auto at=[&](float a,float r,float y){float x=sinf(a)*r,z=cosf(a)*r;return V(x,y+sagY(x,z),z);}; // a=0 looks along the gun
 auto pol=[&](float a0,float a1,float r0,float r1,float y0,float y1,V c,int k,float in=0){V p[8];for(int i=0;i<8;i++){bool x=(i&3)==1||(i&3)==2,y=(i&3)>=2,z=i>=4;float n=y?in:0;p[i]=at(x?a1-n/max(r1,1.f):a0+n/max(r1,1.f),z?r1-n:r0+n,y?y1:y0);}m.hexa(p,c,k,true);};
 auto ring=[&](float r0,float y0,float r1,float y1,float c,int k){for(int i=0;i<N;i++){float a=2*PI*i/N,b=2*PI*(i+1)/N;m.quad(at(a,r0,y0),at(b,r0,y0),at(b,r1,y1),at(a,r1,y1),G.col(c),k);}};
 // profile, from the plain down to the floor
 ring(PITOUT,-900,PITOUT-150,420,.8f,1);ring(PITOUT-150,420,PITOUT-420,760,1.f,2);ring(PITOUT-420,760,PITR+250,760,.9f,2);ring(PITR+250,760,PITR,480,1.f,2);ring(PITR,480,PITR,-760,.55f,1);ring(PITR,-760,8350,-980,.25f,2);ring(8350,-980,8250,-1100,.8f,2);ring(8250,-1100,8250,-2500,.55f,1);ring(8250,-2500,8150,-2500,.7f,2);ring(8150,-2500,8140,PITF,.5f,1);ring(8140,PITF,0,PITF,.45f,2);
 // the collar: armour blocks with gaps, and heavy clamps
 for(int i=0;i<40;i++){float a=2*PI*(i+.04f)/40,b=2*PI*(i+.96f)/40;pol(a,b,PITR+180,PITOUT-300,740,900+g.i(3)*70,G.col(1.05f),2,60);for(int q=0;q<26;q++){float e=14+110*powf(g.u(),2.5f),u=mix(a,b,g.r(.08f,.92f)),r=g.r(PITR+320,PITOUT-460);V c=at(u,r,930);m.box(c,{e*g.r(.4f,1),e*g.r(.3f,1),e*g.r(.4f,1)},G.col(g.r(.65f,1.3f)),g.u()<.5f?1:2,true);}}
 // copper vents, lit from below
 for(int i=0;i<168;i++){float a=2*PI*i/168;if(i%21<2)continue;pol(a+.002f,a+.017f,8420,9560,-900,-330,V(.070f,.064f,.066f)*g.r(.75f,1.2f),2,30);if(i%2==0)pol(a+.0195f,a+.0345f,8480,9520,-905,-880,V(1,1,1),3);}
 for(int i=0;i<8;i++){float a=2*PI*(i*21+1)/168;pol(a-.028f,a+.028f,8300,PITR+400,-960,560,G.col(.95f),1,50);} // piers between the banks
 pol(0,2*PI/N,1,2,0,1,G.col(1),2);
 // second step: machinery, tanks and ducts
 for(int i=0;i<0;i++){float a=g.r(0,2*PI),e=16+170*powf(g.u(),2.5f);m.box(at(a,g.r(7650,8150),-2500+e*.4f),{e*g.r(.4f,1),e*g.r(.4f,1.6f),e*g.r(.4f,1)},G.col(g.r(.6f,1.25f)),g.u()<.55f?1:2,true);}
 for(int i=0;i<1500;i++){float a=g.r(0,2*PI),r=7900*sqrtf(g.r(.10f,1)),e=20+170*powf(g.u(),3.2f);m.box(at(a,r,PITF+e*.4f),{e*g.r(.4f,1),e*g.r(.4f,1.5f),e*g.r(.4f,1)},G.col(g.r(.55f,1.2f)),g.u()<.6f?1:2,true);}
 for(int w=0;w<3;w++){float r=w==0?8262:w==1?8010:PITR-14,y0=w==0?-1900:w==1?-3500:-300;for(int i=0;i<90;i++){float a=2*PI*(i+g.r(.1f,.5f))/90;if(g.u()<.45f)continue;pol(a,a+g.r(.02f,.05f),r-16,r,y0+g.r(-200,200),y0+g.r(210,235),(g.u()<.7f?V(1,.55f,.22f):V(1,.24f,.10f))*g.r(.5f,1.2f),3);}
  for(int i=0;i<64;i++){float a=2*PI*(i+.5f)/64;float yb=w==0?-2450:w==1?PITF:-740,yt=w==0?-1150:w==1?-2560:440;pol(a-.010f,a+.010f,r-150,r+10,yb,yt,G.col(.8f),1,20);}}
 for(int i=0;i<10;i++){float a=2*PI*(i+.5f)/10;V c=at(a,6350,PITF+620);if(i==5)continue;if(fabsf(c.x)>4300&&fabsf(c.z)<3300)continue;m.sph(c,620,G.col(1.f),2,40,24);for(int b=-1;b<=1;b+=2)m.cyl(c+V(0,b*170.f-26,0),c+V(0,b*170.f+26,0),610,610,48,V(1,1,1),3);m.cyl(c+V(0,-600,0),c+V(0,-300,0),700,560,40,G.col(.6f),2);}
 // crown of claws round the edge; the front stays open for the barrel
 for(int i=0;i<14;i++){float a=2*PI*(i+.5f)/14;float fr=fabsf(a>PI?a-2*PI:a);if(fr<.50f)continue;float H=mix(2300.f,4300.f,sst(.5f,2.4f,fr));V b0=at(a,PITOUT-700,500),rad=nrm(V(sinf(a),0,cosf(a))),tan(cosf(a),0,-sinf(a));const int S=9;auto P=[&](float t,float x,float y){float in=-1500*powf(t,1.7f)+350*sinf(t*PI)*.9f,w=mix(620.f,70.f,powf(t,.8f)),d=mix(760.f,90.f,powf(t,.8f));return b0+rad*(in+y*d)+tan*(x*w)+V(0,H*t,0);};for(int s=0;s<S;s++){float t0=s/(float)S,t1=(s+.93f)/S;V p[8]={P(t0,-1,-.6f),P(t0,1,-.6f),P(t0,.6f,1),P(t0,-.6f,1),P(t1,-1,-.6f),P(t1,1,-.6f),P(t1,.6f,1),P(t1,-.6f,1)};m.hexa(p,G.col(1.05f),2,true);V q[8]={P(t0,-.12f,-.76f),P(t0,.12f,-.76f),P(t0,.12f,-.6f),P(t0,-.12f,-.6f),P(t1,-.12f,-.76f),P(t1,.12f,-.76f),P(t1,.12f,-.6f),P(t1,-.12f,-.6f)};m.hexa(q,V(1,1,1),3,true);for(int e=0;e<22;e++){float t=mix(t0,t1,g.u()),x=g.r(-.9f,.9f),z=10+90*powf(g.u(),2.5f)*(1-t*.8f);m.box(P(t,x,g.u()<.5f?1.f:-.6f),{z*g.r(.4f,1),z*g.r(.4f,1.4f),z*g.r(.4f,1)},G.col(g.r(.65f,1.25f)),g.u()<.45f?1:2,true);}}}
 // yoke: two towers that carry the pivot
 V pv(0,GUNY+SA_*1200,CA_*1200);for(int s=-1;s<=1;s+=2){float y=PITF;const float H[5]={1700,1600,1500,1350,900};for(int k=0;k<5;k++){V h(1050.f-k*110,0,2700.f-k*400),c(s*(6450.f-k*60),y,pv.z);m.frusY(c,h,c+V(0,H[k],0),V(h.x*.9f,0,h.z*.88f),G.col(1.f),k&1?1:2);m.box(c+V(0,H[k],0),{h.x*.93f,34,h.z*.91f},G.col(.6f),2,true);for(int i=0;i<150;i++){float e=14+110*powf(g.u(),2.5f),t=g.r(.04f,.95f);int f=g.i(4);V q=f<2?V((f?1:-1)*h.x*mix(1.f,.9f,t),t*H[k],g.r(-.9f,.9f)*h.z):V(g.r(-.9f,.9f)*h.x,t*H[k],(f==2?1:-1)*h.z*mix(1.f,.88f,t));m.box(c+q,{e*g.r(.4f,1),e*g.r(.4f,1.6f),e*g.r(.4f,1)},G.col(g.r(.6f,1.25f)),g.u()<.55f?1:2,true);}for(int e=-1;e<=1;e+=2)m.box(c+V(e*(h.x*.95f+8),H[k]*.62f,0),{8,10,h.z*.7f},V(1,.55f,.22f)*.9f,3,true);y+=H[k];}
  m.cyl(pv+V(s*3500.f,0,0),pv+V(s*7300.f,0,0),1050,1050,60,G.col(.95f),2);m.cyl(pv+V(s*7300.f,0,0),pv+V(s*7600.f,0,0),1250,1150,60,G.col(.7f),2);for(int i=0;i<12;i++){float a=i*PI/6;m.cyl(pv+V(s*7580.f,cosf(a)*900,sinf(a)*900),pv+V(s*7720.f,cosf(a)*900,sinf(a)*900),95,95,16,G.col(.6f),8);}}
 // six arms from the edge to the gun
 for(int i=0;i<6;i++){const float AA[6]={.95f,1.62f,2.45f,-.95f,-1.62f,-2.45f};float a=AA[i],s=fabsf(a)<1.2f?3100:fabsf(a)<2?1900:200;V A=at(a,PITOUT-1100,820),ax(0,GUNY+SA_*s,CA_*s),d=nrm(A-ax);V B=ax+nrm(V(d.x,d.y*.4f+.12f,d.z))*3950.f;V f=nrm(B-A),r=nrm(cross(V(0,1,0),f)),u=cross(f,r);float L=len(B-A);int n=9;for(int e1=-1;e1<=1;e1+=2)for(int e2=-1;e2<=1;e2+=2){V o=r*(e1*330.f)+u*(e2*260.f);m.cyl(A+o,B+o*.75f,72,58,12,G.col(.95f),2);}for(int k=0;k<n;k++){float t0=(k+.06f)/n,t1=(k+.80f)/n;V c0=mix(A,B,t0),c1=mix(A,B,t1);float w=mix(300.f,220.f,t0),h=mix(230.f,170.f,t0);V p[8];for(int q=0;q<8;q++){bool x=(q&3)==1||(q&3)==2,y=(q&3)>=2,z=q>=4;p[q]=(z?c1:c0)+r*((x?1:-1)*w)+u*((y?1:-1)*h);}m.hexa(p,G.col(k&1?.7f:1.f),k&1?1:2,true);for(int q=0;q<12;q++){float e=12+60*powf(g.u(),2.4f);m.box(mix(c0,c1,g.u())+r*g.r(-w,w)+u*((g.u()<.5f?-1:1)*h),{e*g.r(.4f,1),e*g.r(.3f,1),e*g.r(.4f,1)},G.col(g.r(.65f,1.25f)),g.u()<.4f?1:2,true);}}
  m.cyl(A-V(0,900,0),A+V(0,420,0),620,520,40,G.col(.9f),2);m.box(B,{420,420,420},G.col(.7f),2,true);for(int e=-1;e<=1;e+=2)m.cyl(A+r*(e*420.f),B+r*(e*330.f),14,14,8,V(1,1,1),3);}
 // feed lines running over the edge and down into the well
 for(int i=0;i<30;i++){float a=2*PI*(i+.5f)/30;if(fabsf(a>PI?a-2*PI:a)<.45f||fabsf(a-PI-.10f)<.14f)continue;float r=g.r(60,120);V p[5]={at(a,16500+g.r(-2500,2500),-40),at(a,PITOUT+60,300),at(a,PITOUT-300,1020),at(a,PITR+80,1020),at(a,PITR-190,-700)};for(int k=0;k<4;k++){m.cyl(p[k],p[k+1],r,r,16,G.col(i%3?.8f:.5f),8);m.sph(p[k+1],r*1.12f,G.col(.6f),8,16,10);}V l(0,r+8,0);m.cyl(p[0]+l,p[1]+l,13,13,6,V(1,1,1),3);}}


// ================= turret: a stepped drum and a twin gun that turns on it; the gun's z is where it points =================
static void turBaseMesh(Mesh&m){GunB G{m,Rng(3101)};Rng&g=G.g;m.cyl({0,-260,0},{0,30,0},170,160,48,G.col(.9f),1);m.cyl({0,30,0},{0,44,0},172,172,48,G.col(.6f),2);m.cyl({0,44,0},{0,84,0},128,120,48,G.col(1.f),1);m.cyl({0,84,0},{0,96,0},132,132,48,G.col(.7f),2);m.cyl({0,96,0},{0,112,0},96,96,48,G.col(.5f),2);
 for(int i=0;i<24;i++){float a=2*PI*i/24;V d(cosf(a),0,sinf(a));m.box(d*150.f+V(0,38,0),{7,16,7},G.col(.8f),2,true);if(i%3==0)m.box(d*129.f+V(0,64,0),{3,3,3},V(1,.5,.2)*1.6f,3,true);}
 for(int i=0;i<520;i++){float a=g.r(0,2*PI),e=2+13*powf(g.u(),2.3f);bool up=g.u()<.5f;float r=up?g.r(132,160):162.f;m.box(V(cosf(a)*r,up?44+e*.4f:g.r(-60,24),sinf(a)*r),{e*g.r(.4f,1),e*g.r(.4f,1.3f),e*g.r(.4f,1)},G.col(g.r(.6f,1.3f)),g.u()<.5f?1:2,true);}}
static void turGunMesh(Mesh&m){GunB G{m,Rng(3203)};Rng&g=G.g; // pivot at the origin
 auto hx=[&](float x0,float x1,float y0,float y1,float z0,float z1,float tx,float ty,V c,int k){V p[8];for(int i=0;i<8;i++){bool x=(i&3)==1||(i&3)==2,y=(i&3)>=2,z=i>=4;p[i]=V((x?x1:x0)*(z?tx:1),(y?y1:y0)*(z?ty:1),z?z1:z0);}m.hexa(p,c,k,true);};
 for(int s=-1;s<=1;s+=2){hx(s>0?62:-92,s>0?92:-62,-46,40,-70,60,1,.8f,G.col(1.f),1);m.cyl({s*58.f,0,0},{s*98.f,0,0},30,30,28,G.col(.7f),2);}
 hx(-60,60,-34,46,-110,70,.92f,.70f,G.col(1.05f),2);hx(-52,52,-28,30,-170,-108,1.1f,1.2f,G.col(.8f),1);hx(-40,40,46,62,-90,20,.8f,.8f,G.col(.8f),1);hx(-30,30,62,66,-60,-20,1,1,G.col(.6f),2);
 for(int s=-1;s<=1;s+=2){auto cy=[&](float a,float b,float r0,float r1,float c){m.cyl({s*34.f,0,a},{s*34.f,0,b},r0,r1,26,G.col(c),2);};cy(60,110,24,22,.7f);cy(110,190,17,16,1.f);cy(190,206,20,20,.6f);cy(206,300,13,12,1.f);cy(300,330,18,18,.7f);m.cyl({s*34.f,0,331},{s*34.f,0,320},12,9,20,V(.03f),2,false);for(int i=0;i<6;i++)cy(118+i*11,122+i*11,20,20,.6f);m.box({s*34.f,19.5f,85},{2,2,22},V(1,.30,.12)*1.4f,3,true);}
 m.box({0,48,71},{26,3,2},V(1,.36,.14)*1.6f,3,true);
 for(int i=0;i<620;i++){float e=1.6f+10*powf(g.u(),2.4f);int f=g.i(5);V c=f==0?V(g.r(-56,56),47,g.r(-105,40)):f==1?V(g.r(-50,50),g.r(-24,30),-172):V((f&1?1:-1)*(g.u()<.5f?93.f:61.f),g.r(-36,34),g.r(-66,40));m.box(c,{e*g.r(.4f,1),e*g.r(.4f,1),e*g.r(.5f,1.6f)},G.col(g.r(.6f,1.3f)),g.u()<.5f?1:2,true);}}

}
