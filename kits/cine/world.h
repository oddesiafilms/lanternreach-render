#pragma once
#include "base.h"
#include "mesh.h"
#include "sim.h"
// ================= the canyon: one long deep cut through the city, straight runs and three hard bends =================
const float DEP=420,LB=60;
inline float tS(float u){return .5f*(1+tanhf(u));}
inline float fx(float z){return -300*tS((z-1800)/300)+340*tS((z-3050)/300)-330*tS((z-5150)/300);}
inline float bmp(float z,float c,float w){float q=(z-c)/w;return expf(-q*q);}
inline float hwd(float z){return 95+34*bmp(z,4350,420)-22*sst(5500,5900,z)*(1-sst(7000,7500,z));}
inline V unchart(V w){double y=w.y+R0,r=sqrt(double(w.x)*w.x+y*y+double(w.z)*w.z);return V(asin(w.x/r)*R0,r-R0,atan2(double(w.z),y)*R0);}
inline V W(V p){return chart(p).o;}
struct Lamp{V p,c;float r;};struct Strip{V a,b,c;};
enum{M_BAY=0,M_RIB=16,M_RAIL=20,M_FLR=21,M_BRG=27,M_LOW=32,M_GATE,M_CITY,M_HERO=M_CITY+17,M_EN,M_DEB,M_WING=M_DEB+6,M_LEAD,M_GUN,M_FOC,M_PIT,M_CR,M_CB=M_CR+7,M_CBR=M_CB+6,M_CORE,M_CAGE,M_ARM,M_TB,M_TG,M_BAT,M_X0,M_P0=M_X0+64,M_N=M_P0+110};
static vector<Mesh>ME;static vector<Lamp>LP[M_N];static vector<Strip>SP[M_N];
const V CW_(.66f,.84f,1.f),AM_(1.f,.56f,.20f),TE_(.22f,.86f,.95f),RD_(1.f,.10f,.05f);
static V metal(Rng&g,float a,float b){float k=g.r(a,b)*.72f;float w=g.r(-.05,.05);return V(k*(.92f+w),k*.97f,k*(1.09f-w));}
static V lampC(Rng&g){float u=g.u();return u<.52f?CW_:u<.84f?AM_:TE_;}
// one 60 m section of wall. x grows out of the wall into the canyon, y runs from 0 down to the floor, z along it
static void bay(int id){Mesh&m=ME[M_BAY+id];auto&lp=LP[M_BAY+id];auto&sp=SP[M_BAY+id];Rng g(id*97+11);const float L=31;m.box({-4,-DEP/2-5,0},{4,DEP/2+5,L},metal(g,.05,.07),1);
 m.box({6,-3.5,0},{7,5.5,L},metal(g,.10,.15),2,true);for(int i=0;i<4;i++)m.box({13.2,-g.r(1,6),-24.f+i*16},{.6,g.r(1,2.5),g.r(3,7)},metal(g,.08,.18),2);
 float y=-9;int last=-1;while(y>-DEP+6){static const float HS[6]={16,24,34,46,62,84};float h=min(HS[g.i(6)],y+DEP-2);float yc=y-h/2,u=g.u(),d;int ty=u<.40f?0:u<.72f?1:u<.84f?2:3;if(ty==last&&ty>1)ty=1;last=ty;
  if(ty==0){d=g.r(3,19);V c=metal(g,.07,.13);m.box({d/2,yc,0},{d/2,h/2,L},c,1,true);int n=1+g.i(3);for(int i=0;i<n;i++){float w=g.r(5,14),e=g.r(1.5,6.5),hh=h*g.r(.3,.5);m.box({d+e/2,yc+g.r(-1,1)*(h/2-hh),g.r(-1,1)*(L-w)},{e/2,hh,w},metal(g,.07,.15),g.u()<.6?1:2,true);}
   if(g.u()<.45f){float st=g.u()<.5?7.5f:12;for(float z=-L+st/2;z<L;z+=st)m.box({d+.7f,yc,z},{.8,h/2,.42},metal(g,.06,.12),2);}}
  else if(ty==1){d=g.r(6,22);m.box({d/2,yc,0},{d/2,h/2,L},metal(g,.09,.17),2,true);int n=3+g.i(6);for(int i=0;i<n;i++){float w=g.r(2.5,13),hh=g.r(2,h*.42f),e=g.r(.4,2.4);m.box({d+e/2,yc+g.r(-1,1)*max(0.f,h/2-hh),g.r(-1,1)*(L-w)},{e/2,hh,w},metal(g,.08,.20),2,true);}
   for(int i=0;i<10;i++){float w=g.r(.4,2.2);m.box({d+g.r(.3,1.6),yc+g.r(-.48,.48)*h,g.r(-28,28)},{g.r(.4,1.4),g.r(.3,2.2),w},metal(g,.08,.22),2,true);}
   if(g.u()<.40f){V c=lampC(g);float w=g.r(5,13),z=g.r(-15,15),yy=yc+g.r(-.35,.35)*h;m.box({d+2.55f,yy,z},{.12,.55,w},c*5.5f,3,true);m.box({d+1.5f,yy,z},{1.1,1.3,w+.8f},V(.05),2,true);lp.push_back({{d+9,yy,z},c*320.f,5});sp.push_back({{d+2.8f,yy,z-w},{d+2.8f,yy,z+w},c});}
   if(g.u()<.16f)m.box({d+.3f,yc,g.r(-15,15)},{.4,h*.5f,g.r(3,6)},V(.30,.105,.035),2,true);}
  else if(ty==2){h=min(h,g.r(13,22));yc=y-h/2;d=g.r(10,18);V c=g.u()<.5?AM_:CW_;m.box({.6,yc,0},{.6,h/2,L},c,10);m.box({d/2,y-.7f,0},{d/2,.8,L},metal(g,.1,.16),2,true);m.box({d/2,y-h+.8f,0},{d/2,.8,L},metal(g,.1,.16),2,true);for(float z=-25;z<30;z+=10)m.box({d-1.2f,yc,z},{.8,h/2,.7},metal(g,.07,.12),2);m.box({d-.4f,y-h+2.4f,0},{.12,.10,L},metal(g,.2,.3),2);for(int i=0;i<9;i++){float w=g.r(.8,3),hh=g.r(.8,3.4);m.box({g.r(3,d-3),y-h+1.6f+hh,g.r(-27,27)},{w,hh,w*g.r(.6,1.6)},metal(g,.08,.2),2);}lp.push_back({{d+5,yc,-14},c*420.f,6});lp.push_back({{d+5,yc,14},c*420.f,6});sp.push_back({{d*.6f,yc,-28},{d*.6f,yc,28},c*.8f});}
  else{d=g.r(8,15);m.box({1.5,yc,0},{1.5,h/2,L},metal(g,.05,.08),2);float yy=y-3;while(yy>y-h+3){float r=g.r(1.0,3.6);if(yy-r<y-h)break;yy-=r;m.cyl({d-r,yy,-L},{d-r,yy,L},r,r,14,g.u()<.16?V(.30,.11,.04):metal(g,.10,.20),8,false);for(int k=-1;k<=1;k++)m.cyl({d-r,yy,k*20.f-.8f},{d-r,yy,k*20.f+.8f},r*1.16f,r*1.16f,14,metal(g,.08,.14),8);yy-=r+g.r(.6,3);}for(int k=-1;k<=1;k++)m.box({d*.5f,yc,k*20.f+6},{d*.5f,h/2,.9},metal(g,.06,.10),2);}
  y-=h;m.box({(d+3)/2,y-.6f,0},{(d+3)/2,.8,L},metal(g,.10,.18),2,true);
  if(g.u()<.34f){V c=lampC(g);for(int k=0;k<5;k++)m.box({d+1.6f,y-1.5f,-24.f+k*12},{.5,.16,.9},c*6.f,3,true);lp.push_back({{d+5,y-7,-15},c*150.f,3});lp.push_back({{d+5,y-7,15},c*150.f,3});}
  y-=1.4f;}
}
// the same wall, any height
static void bayG(Mesh&m,vector<Lamp>&lp,vector<Strip>&sp,int id,const float DEP){Rng g(id*97+11);const float L=31;m.box({-4,-DEP/2-5,0},{4,DEP/2+5,L},metal(g,.05,.07),1);
 m.box({6,-3.5,0},{7,5.5,L},metal(g,.10,.15),2,true);for(int i=0;i<4;i++)m.box({13.2,-g.r(1,6),-24.f+i*16},{.6,g.r(1,2.5),g.r(3,7)},metal(g,.08,.18),2);
 float y=-9;int last=-1;while(y>-DEP+6){static const float HS[6]={16,24,34,46,62,84};float h=min(HS[g.i(6)],y+DEP-2);float yc=y-h/2,u=g.u(),d;int ty=u<.40f?0:u<.72f?1:u<.84f?2:3;if(ty==last&&ty>1)ty=1;last=ty;
  if(ty==0){d=g.r(3,19);V c=metal(g,.07,.13);m.box({d/2,yc,0},{d/2,h/2,L},c,1,true);int n=1+g.i(3);for(int i=0;i<n;i++){float w=g.r(5,14),e=g.r(1.5,6.5),hh=h*g.r(.3,.5);m.box({d+e/2,yc+g.r(-1,1)*(h/2-hh),g.r(-1,1)*(L-w)},{e/2,hh,w},metal(g,.07,.15),g.u()<.6?1:2,true);}
   if(g.u()<.45f){float st=g.u()<.5?7.5f:12;for(float z=-L+st/2;z<L;z+=st)m.box({d+.7f,yc,z},{.8,h/2,.42},metal(g,.06,.12),2);}}
  else if(ty==1){d=g.r(6,22);m.box({d/2,yc,0},{d/2,h/2,L},metal(g,.09,.17),2,true);int n=3+g.i(6);for(int i=0;i<n;i++){float w=g.r(2.5,13),hh=g.r(2,h*.42f),e=g.r(.4,2.4);m.box({d+e/2,yc+g.r(-1,1)*max(0.f,h/2-hh),g.r(-1,1)*(L-w)},{e/2,hh,w},metal(g,.08,.20),2,true);}
   for(int i=0;i<10;i++){float w=g.r(.4,2.2);m.box({d+g.r(.3,1.6),yc+g.r(-.48,.48)*h,g.r(-28,28)},{g.r(.4,1.4),g.r(.3,2.2),w},metal(g,.08,.22),2,true);}
   if(g.u()<.40f){V c=lampC(g);float w=g.r(5,13),z=g.r(-15,15),yy=yc+g.r(-.35,.35)*h;m.box({d+2.55f,yy,z},{.12,.55,w},c*5.5f,3,true);m.box({d+1.5f,yy,z},{1.1,1.3,w+.8f},V(.05),2,true);lp.push_back({{d+9,yy,z},c*320.f,5});sp.push_back({{d+2.8f,yy,z-w},{d+2.8f,yy,z+w},c});}
   if(g.u()<.16f)m.box({d+.3f,yc,g.r(-15,15)},{.4,h*.5f,g.r(3,6)},V(.30,.105,.035),2,true);}
  else if(ty==2){h=min(h,g.r(13,22));yc=y-h/2;d=g.r(10,18);V c=g.u()<.5?AM_:CW_;m.box({.6,yc,0},{.6,h/2,L},c,10);m.box({d/2,y-.7f,0},{d/2,.8,L},metal(g,.1,.16),2,true);m.box({d/2,y-h+.8f,0},{d/2,.8,L},metal(g,.1,.16),2,true);for(float z=-25;z<30;z+=10)m.box({d-1.2f,yc,z},{.8,h/2,.7},metal(g,.07,.12),2);m.box({d-.4f,y-h+2.4f,0},{.12,.10,L},metal(g,.2,.3),2);for(int i=0;i<9;i++){float w=g.r(.8,3),hh=g.r(.8,3.4);m.box({g.r(3,d-3),y-h+1.6f+hh,g.r(-27,27)},{w,hh,w*g.r(.6,1.6)},metal(g,.08,.2),2);}lp.push_back({{d+5,yc,-14},c*420.f,6});lp.push_back({{d+5,yc,14},c*420.f,6});sp.push_back({{d*.6f,yc,-28},{d*.6f,yc,28},c*.8f});}
  else{d=g.r(8,15);m.box({1.5,yc,0},{1.5,h/2,L},metal(g,.05,.08),2);float yy=y-3;while(yy>y-h+3){float r=g.r(1.0,3.6);if(yy-r<y-h)break;yy-=r;m.cyl({d-r,yy,-L},{d-r,yy,L},r,r,14,g.u()<.16?V(.30,.11,.04):metal(g,.10,.20),8,false);for(int k=-1;k<=1;k++)m.cyl({d-r,yy,k*20.f-.8f},{d-r,yy,k*20.f+.8f},r*1.16f,r*1.16f,14,metal(g,.08,.14),8);yy-=r+g.r(.6,3);}for(int k=-1;k<=1;k++)m.box({d*.5f,yc,k*20.f+6},{d*.5f,h/2,.9},metal(g,.06,.10),2);}
  y-=h;m.box({(d+3)/2,y-.6f,0},{(d+3)/2,.8,L},metal(g,.10,.18),2,true);
  if(g.u()<.34f){V c=lampC(g);for(int k=0;k<5;k++)m.box({d+1.6f,y-1.5f,-24.f+k*12},{.5,.16,.9},c*6.f,3,true);lp.push_back({{d+5,y-7,-15},c*150.f,3});lp.push_back({{d+5,y-7,15},c*150.f,3});}
  y-=1.4f;}
}
static void rib(int id){Mesh&m=ME[M_RIB+id];auto&lp=LP[M_RIB+id];auto&sp=SP[M_RIB+id];Rng g(id*41+5);float y=8;const float D=26;while(y>-DEP){float h=g.r(36,74),d=D-g.r(0,6),w=g.r(3.6,6.2);h=min(h,y+DEP+1);if(h<2)break;V c=metal(g,.10,.17);m.frusY({d/2,y-h,0},{d/2,0,w},{d/2,y-4,0},{d/2,0,w*.86f},c,2);m.box({d/2,y-2,0},{d/2-1.2f,2,w*.7f},metal(g,.06,.09),2,true);for(int i=0;i<5;i++){float hh=g.r(2,9);m.box({d+.4f,y-g.r(5,h-2),g.r(-.4,.4)*w},{g.r(.5,1.3),hh,g.r(.5,1.6)},metal(g,.08,.2),2,true);}for(int s=-1;s<=1;s+=2)for(int i=0;i<3;i++)m.box({g.r(3,d-3),y-g.r(5,h-2),s*(w+.3f)},{g.r(1,5),g.r(1,6),.7},metal(g,.08,.18),2,true);y-=h;}
 auto strip=[&](float a,float b,V c){m.box({D+1.1f,(a+b)/2,0},{.25,(a-b)/2,.42},c*7.f,3,true);m.box({D+.3f,(a+b)/2,0},{.8,(a-b)/2+1,1.1},V(.04),2,true);sp.push_back({{D+1.5f,a,0},{D+1.5f,b,0},c*1.6f});for(float q=a-9;q>b;q-=26)lp.push_back({{D+6,q,0},c*900.f,7});};
 if(id==0)strip(-70,-176,CW_);if(id==1){strip(-150,-236,AM_);}if(id==2)strip(-205,-318,CW_);if(id==3){strip(-40,-92,TE_);strip(-290,-372,AM_);}
 m.box({D-3,10,0},{.4,6,.4},V(.15),2);m.box({D-3,16.5,0},{.5,.5,.5},RD_*6.f,3,true);}
// lines of light that run the whole length: they carry the eye and the speed
static void rails(){Mesh&m=ME[M_RAIL];Rng g(3);const float Y[3]={-92,-228,-330};const V C[3]={CW_,AM_,CW_};for(int k=0;k<3;k++){m.cyl({27,Y[k],-31},{27,Y[k],31},1.1,1.1,10,V(.07,.075,.085),8,false);for(int i=0;i<2;i++)m.box({13.5,Y[k]-1.6f,-15.f+i*30},{13.5,.7,.7},V(.08),2,true);for(int i=0;i<4;i++)m.box({28.0,Y[k],-22.5f+i*15},{.35,.30,4.3},C[k]*(k==1?5.2f:4.6f),3,true);}}
static void floorTile(int id){Mesh&m=ME[M_FLR+id];Rng g(id*57+9);m.box({0,-3,0},{135,3,31},V(.045,.05,.06),12);for(int s=-1;s<=1;s+=2){m.box({s*15.f,.7,0},{1.6,.9,31},V(.07),2);m.box({s*15.f,1.75,0},{.24,.12,31},CW_*2.9f,3);m.box({s*52.f,1.2,0},{.20,.12,31},AM_*2.2f,3);}
 for(int i=0;i<3;i++)m.box({0,.3,-20.f+i*20},{.22,.14,4},AM_*3.f,3);for(int i=0;i<46;i++){float s=g.u()<.5?-1:1,x=s*g.r(20,128),w=g.r(1.5,8),l=g.r(1.5,11),h=g.r(1,fabsf(x)<44?9:20);m.box({x,h/2,g.r(-1,1)*(30-l)},{w,h/2,l},metal(g,.06,.17),h>9&&g.u()<.6?1:2);}
 for(int i=0;i<3;i++){float x=(g.u()<.5?-1:1)*g.r(24,90),r=g.r(1.5,4);m.cyl({x,r+1,-31},{x,r+1,31},r,r,14,g.u()<.3?V(.3,.11,.04):metal(g,.1,.2),8,false);}
 for(int i=0;i<7;i++){float x=(g.u()<.5?-1:1)*g.r(19,100),z=g.r(-28,28),h=g.r(4,15);V c=g.u()<.66?AM_:CW_;m.cyl({x,0,z},{x,h,z},.22,.16,6,V(.1),8);m.box({x,h,z},{.8,.25,.8},c*8.f,3,true);LP[M_FLR+id].push_back({{x,h-1.5f,z},c*230.f,2.5});}}
static void girder(int id){Mesh&m=ME[M_BRG+id];auto&lp=LP[M_BRG+id];auto&sp=SP[M_BRG+id];Rng g(id*13+77);const float L=140;V c=metal(g,.08,.13),lc=id%3==0?AM_:id%3==1?CW_:RD_;
 if(id<3){float h=g.r(5,9),w=g.r(9,15);m.box({0,0,0},{L,h,w},c,1,true);for(int s=-1;s<=1;s+=2){m.box({0,h+.7f,s*w},{L,.7,.7},metal(g,.1,.2),2,true);m.box({0,-h-.4f,s*(w-1.5f)},{L,.18,.35},lc*6.f,3,true);m.box({0,-h*.2f,s*(w+.8f)},{L,h*.35f,.9},metal(g,.08,.16),2,true);}for(float x=-L;x<=L;x+=18){m.box({x,0,0},{1.4,h+1.4f,w+1.6f},metal(g,.07,.13),2,true);}for(int i=0;i<14;i++)m.box({g.r(-L,L),h+1.5f,g.r(-w,w)*.7f},{g.r(1,6),g.r(.8,3.5),g.r(1,4)},metal(g,.08,.2),2);for(float x=-80;x<=80;x+=26)lp.push_back({{x,-h-7,0},lc*620.f,6});sp.push_back({{-L,-h-1,0},{L,-h-1,0},lc*1.4f});}
 else{float r=id==3?3.2f:5.f;for(int k=0;k<3;k++){float y=k==2?r*2.4f:0,z=k==0?-r*1.5f:k==1?r*1.5f:0;m.cyl({-L,y,z},{L,y,z},r*.45f,r*.45f,10,c,8,false);}for(float x=-L;x<L;x+=9){m.cyl({x,0,-r*1.5f},{x+4.5f,r*2.4f,0},.35,.35,6,c,8,false);m.cyl({x+4.5f,r*2.4f,0},{x+9,0,-r*1.5f},.35,.35,6,c,8,false);m.cyl({x,0,r*1.5f},{x+4.5f,r*2.4f,0},.35,.35,6,c,8,false);m.cyl({x+4.5f,r*2.4f,0},{x+9,0,r*1.5f},.35,.35,6,c,8,false);}for(float x=-L+6;x<L;x+=12)m.box({x,-r*.5f-.3f,0},{3.6,.2,.3},lc*6.f,3,true);for(float x=-80;x<=80;x+=40)lp.push_back({{x,-7,0},lc*420.f,5});sp.push_back({{-L,-r,0},{L,-r,0},lc});}}
// the low bridge that kills
static void lowBridge(){Mesh&m=ME[M_LOW];auto&lp=LP[M_LOW];Rng g(515);const float L=112;V dk(.055f,.060f,.070f);
 m.box({0,9,0},{L,5.5f,14},dk,2,true);m.box({0,-9,0},{L,3.6f,12},dk*.9f,2,true);m.box({0,0,4},{L,8,2},V(.02f),2,true);
 for(float x=-L+6;x<=L;x+=17){m.box({x,0,0},{1.5f,14.6f,15.2f},metal(g,.10,.15),2,true);m.box({x,0,-15.6f},{.9f,15.4f,.8f},metal(g,.14,.2),2,true);for(int s=-1;s<=1;s+=2){V p[8];float x0=s>0?x+1:x+16,x1=s>0?x+16:x+1;for(int k=0;k<8;k++){int a=(k&3)==1||(k&3)==2,b=(k&3)>=2;V c(k<4?x0:x1,k<4?-6.f:4.f,-13.4f);p[k]=c+V(0,b?.8f:-.8f,a?.7f:-.7f);}m.hexa(p,metal(g,.12,.18),2,true);}}
 for(int i=0;i<90;i++){float w=g.r(.6,4),h=g.r(.4,1.8);m.box({g.r(-L,L),g.u()<.6?9+g.r(-3,3):-9+g.r(-2,2),-14.3f},{w,h,g.r(.4,1.3)},metal(g,.08,.24),2,true);}for(int i=0;i<40;i++)m.box({g.r(-L,L),14.5f+g.r(.3,1.6),g.r(-11,11)},{g.r(1,6),g.r(.5,2),g.r(1,3)},metal(g,.08,.22),2);
 m.cyl({-L,3.6f,-11},{L,3.6f,-11},1.1f,1.1f,10,V(.24,.085,.03),8,false);m.cyl({-L,-4.4f,-10},{L,-4.4f,-10},1.5f,1.5f,10,metal(g,.12,.18),8,false);
 for(float x=-L+2;x<=L;x+=5.6f)m.box({x,14.2f,-14.6f},{1.5f,.34f,.25f},RD_*9.f,3,true);for(float x=-L+10;x<=L;x+=17)m.box({x+4,-12.9f,-6},{4.5f,.2f,.5f},AM_*6.f,3,true);
 for(float x=-75;x<=75;x+=30){lp.push_back({{x,15,-24},RD_*330.f,6});lp.push_back({{x,-18,-8},AM_*420.f,5});}SP[M_LOW].push_back({{-L,14.2f,-15},{L,14.2f,-15},RD_*1.5f});}
static void ringGate(){Mesh&m=ME[M_GATE];Rng g(4);m.torus(66,5.2,V(.12,.125,.14),2,96,14);for(int i=0;i<72;i++){float a=2*PI*i/72;V d(cosf(a),sinf(a),0);for(int s=-1;s<=1;s+=2)m.box(d*60.4f+V(0,0,s*2.6f),{1.0,1.0,.5},(s<0?(i%6<3?AM_:CW_):(i%6<3?CW_:AM_))*7.f,3,true);}
 for(int i=0;i<12;i++){float a=2*PI*(i+.5f)/12;V d(cosf(a),sinf(a),0),e(-sinf(a),cosf(a),0);V p[8];V c0=d*61.f,c1=d*76.f;for(int k=0;k<8;k++){int x=(k&3)==1||(k&3)==2,y=(k&3)>=2;V c=k<4?c0:c1;p[k]=c+e*(x?3.6f:-3.6f)+V(0,0,y?7.f:-7.f);}m.hexa(p,metal(g,.08,.14),2,true);}
 for(int i=0;i<4;i++){float a=PI*(i<2?0:1)+(i&1?.42f:-.42f);V d(cosf(a),sinf(a),0);m.cyl(d*70.f,d*150.f,2.6,3.4,12,V(.09,.095,.11),8);}for(int i=0;i<10;i++){float a=2*PI*i/10;V d(cosf(a),sinf(a),0);LP[M_GATE].push_back({d*52.f,(i&1?AM_:CW_)*420.f,6});}}
