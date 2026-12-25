#include "timeline.h"
V3 spline(const std::vector<V3>&p,float u){int n=p.size()-1;u=clampf(u,0,1)*n;int i=std::min((int)u,n-1);float f=u-i;auto P=[&](int k){if(k<0)return p[0]*2-p[1];if(k>n)return p[n]*2-p[n-1];return p[k];};V3 a=P(i-1),b=P(i),c=P(i+1),d=P(i+2);return (b*2+(c-a)*f+(a*2-b*5+c*4-d)*(f*f)+(b*3-a-c*3+d)*(f*f*f))*.5f;}
static Camera look(V3 p,V3 q,float fov,float roll=0){Camera c;c.pos=p;c.fwd=norm(q-p);V3 r=norm(cross(c.fwd,V3(0,1,0))),u=cross(r,c.fwd);c.up=u*std::cos(roll)+r*std::sin(roll);c.fov=fov;return c;}
static V2 norm2(V2 a){return a*(1/length(a));}
static float drift(float t,int k){return std::sin(t*.71f+k*1.9f)*.5f+std::sin(t*1.13f+k*3.1f)*.3f+std::sin(t*.37f+k*.7f)*.4f;}
int worldAt(float t){return t<35?W_CITY:t<57?W_CORE:t<74?W_CITY:W_SPACE;}
static V3 polar(float deg,float r,float y){float a=deg*PI/180;return V3(r*std::cos(a),y,r*std::sin(a));}
// 01 + 02 are one breath: a long aerial approach that settles exactly as the clock reaches zero
static Camera camApproach(float t){float u=clampf(t/17.5f,0,1);u=1-std::pow(1-u,1.55f);V3 p=spline({{-3650,205,-1478},{-2960,232,-1462},{-2140,310,-1455},{-1180,430,-1560}},u);V3 q=mix(V3(-150,360,-120),V3(40,610,40),smoother(.1f,1,u));p+=V3(drift(t,1),drift(t,2),drift(t,3))*mix(1.0f,.5f,u);return look(p,q,mix(42,38,smooth(0,1,u)),.045f*std::sin(PI*u)*(1-.4f*u));}
static Camera camRiver(float t){float u=(t-20.6f)/4.4f;V3 p=polar(227.5f-.5f*u,1640-22*u,6.5f);return look(p,V3(60,400,-40),47);}
static Camera camHighway(float t){float u=(t-25)/10;float s=1215-150*smooth(-.15f,1.1f,u)*1.05f;V3 p=polar(210,s,0),e=norm(p),r=cross(V3(0,1,0),e);p=p+r*(8.80f-.05f*u)+V3(0,Plan::DECK_Y+1.75f+.75f*u,0);V3 q=polar(210,s-90,0)+r*(3.0f-1.2f*u)+V3(0,Plan::DECK_Y+9.f+6.5f*u,0);Camera c=look(p+V3(0,.012f*drift(t*2,4),0),q,42);c.focus=22+25*u;c.aperture=.020f;return c;}
static Camera camPlaza(float t){float u=(t-57)/3.4f;V3 p=polar(238,196-9*u,2.4f+5.5f*u);return look(p,V3(4,mix(150,560,smoother(0,1,u)),0),62);}
static Camera camHighway2(float t){float u=(t-60.4f)/3.4f;float s=1420-34*u;V3 p=polar(30,s,0),e=norm(p),r=cross(V3(0,1,0),e);p=p+r*(-14.6f)+V3(0,Plan::DECK_Y+3.1f+.7f*u,0);V3 q=polar(30,s-120,0)+r*(3.f)+V3(0,Plan::DECK_Y+15,0);Camera c=look(p,q,44);return c;}
static Camera camSweep(float t){float u=(t-63.8f)/6.2f;float a=mix(330,296,u);V3 p=polar(a,mix(1750,1980,u),mix(470,690,smooth(0,1,u)));return look(p,V3(0,mix(330,420,u),0),44,.02f*std::sin(u*PI));}
static Camera camRise(float t){float u=t-70;V3 p=polar(296-9*u,1980-60*u,690+40*u+34*u*u);return look(p,V3(0,mix(420,1500,smooth(0,4,u)),0),44);}
static Camera camCity(float t){if(t<20.6f)return camApproach(t);if(t<25)return camRiver(t);if(t<35)return camHighway(t);if(t<60.4f)return camPlaza(t);if(t<63.8f)return camHighway2(t);if(t<70)return camSweep(t);return camRise(t);}
// 04 the long descent, 05 the wake-up
static Camera camCore(float t){
 if(t<47){float u=(t-35)/12;float e=smooth(-.10f,1.10f,u);float a=spline({{239,0,0},{243,0,0},{258,0,0},{280,0,0},{299,0,0}},e).x;V3 p=polar(a,mix(45.4f,42.5f,e),mix(152,64,e));V3 q=polar(a+180,mix(14,0,e),mix(84,86,e));return look(p,q,mix(62,56,e),.06f*(1-e));}
 if(t<49.9f){float u=(t-47)/2.9f;V3 p=polar(35.2f+1.0f*u,56.3f,73.75f);Camera c=look(p,polar(51.5f-.8f*u,56.4f,73.75f+.25f*u),36);c.focus=mix(2.6f,4.2f,u);c.aperture=.030f;return c;}
 float u=(t-49.9f)/7.1f;float e=u*u*(1.55f-.55f*u);V3 p=polar(60+2.5f*u,mix(52.6f,40.2f,e),mix(47.2f,56,e));return look(p,V3(0,mix(78,85,e),0),mix(64,56,e));}
// 07 ascent (space side), 08 wide orbit, 09 retreat, 10 sunrise. Station metres, +Y = zenith.
static float ascentKm(float t){float u=t-73.8f;float a=2.35f+.62f*u+.22f*u*u;if(t<75.6f)return a;float x=(t-75.6f)/9.4f;float l0=std::log(4.18f/795.8f),l1=std::log(773.f/27.f);float e=mix(x,1-(1-x)*(1-x),smooth(0,.35f,x));return 800/(1+std::exp(-mix(l0,l1,e)));}
static Camera camSpace(float t){const float A=800e3f;
 if(t<85){ // climb with the horizon held low in frame, then follow the beam up to its source
  float h=ascentKm(t);float off=mix(mix(3.75f,78.f,smooth(75.8f,80.0f,t)),27.5f,smooth(79.6f,84.6f,t))*1000;float az=mix(232.f,250.f,smooth(75,85,t))*PI/180;V3 p(off*std::cos(az),-A+h*1000,off*std::sin(az));
  float dip=std::acos(RE/(RE+h))*180/PI;float el0=mix(4.f,-dip+10.5f,smooth(75.2f,76.6f,t));V3 to=norm(V3(0,-1300,0)-p);float el1=std::asin(to.y)*180/PI;float el=mix(el0,el1,smoother(77.4f,82.6f,t))*PI/180;V3 in=norm(V3(-p.x,0,-p.z));V3 d=in*std::cos(el)+V3(0,std::sin(el),0);return look(p,p+d*1000,mix(50,35,smooth(80.5f,84.2f,t))+13*std::exp(-sqr((t-79.9f)/1.15f)));}
 if(t<91.6f){float u=(t-85)/6.6f;V3 p=polar(204,mix(9000,6150,u),mix(1050,820,u));V3 q=V3(0,mix(-60,250,u),0)+polar(114,mix(1500,500,u),0);return look(p,q,44,mix(.10f,.03f,u));}
 if(t<100){float u=(t-91.6f)/8.4f;float a=mix(214,238,smooth(-.12f,1.12f,u));V3 p=polar(a,mix(15500,23500,u),mix(4300,8200,smooth(0,1,u)));V3 q=V3(0,mix(-1900,-4600,u),0)+polar(a+90,mix(1800,-900,u),0);return look(p,q,mix(40,44,u),mix(-.09f,.05f,smooth(0,1,u)));}
 if(t<112){float u=(t-100)/12;float e=smooth(-.06f,1.16f,u);float D=std::exp(mix(std::log(1900.f),std::log(12200.f),e));V3 dir=norm(V3(mix(-.20f,.08f,e),1.f,mix(.62f,.30f,e)));V3 c0(0,-(RE+800),0);V3 p=(c0+dir*(RE+D))*1000;V3 q=(c0+dir*mix(RE*.80f,0,smooth(0,.9f,e))+V3(0,0,mix(-3300,0,smooth(0,.8f,e))))*1000;return look(p,q,mix(48,40,e),mix(.10f,0,e));}
 float u=(t-112)/8;V3 p=polar(252.6f-1.6f*u,23500-1100*u,8700-500*u);return look(p,V3(0,-1050+150*u,0)+polar(162,500,0),44);}
int sppFor(float t,int b){return t<20.6f?b*5/4:t<35?b:t<57?(int)(b*1.25f):t<74?b:t<77.5f?std::max(4,b*3/5):b*2;}
void setupFrame(float t,float sh,ShotFrame&f){setupWorld(t,sh,f,worldAt(t));}
void setupWorld(float t,float sh,ShotFrame&f,int wd){
 gEnv=Env();gEnv.t=t;gEnv.clock=t-15;f=ShotFrame();f.world=wd;Grade&g=f.g;
 if(f.world==W_CITY){f.a=camCity(t);f.b=camCity(t+sh);CityPower&P=gEnv.pw;P.t=t;g.exposure=3.1f;P.warmth=.5f;
  if(t<25){f.shot=t<15?1:2;if(t>=15){P.mode=2;P.dir=norm2({-.6f,-.8f});P.org=P.dir*-6200.f;P.speed=2500;P.t0=15.22f;}g.fade=smooth(0,1.6f,t);float dk=smooth(16.5f,20.5f,t);gEnv.carLights=1-.86f*smooth(16.9f,19,t);g.exposure=mix(3.1f,4.6f,dk);g.rain=0;if(t>20.6f){g.exposure=5.2f;g.rain=.55f;gEnv.hazard=.6f;gEnv.carLights=0;}}
  else if(t<35){f.shot=3;P.mode=1;gEnv.hazard=1;gEnv.carLights=0;g.exposure=8.4f;g.rain=1;g.rainVel=V3(0,0,0);float l=t-30.4f;gEnv.lightning=l>0?(std::exp(-l*16)+.7f*std::exp(-sqr((l-.16f)/.05f))+.35f*std::exp(-sqr((l-.38f)/.10f)))*.55f:0;}
  else if(t<70){f.shot=6;P.mode=3;P.org={0,0};P.warmth=.95f;g.exposure=2.7f;g.rain=.35f;
   if(t<60.4f){P.t0=57.25f;P.speed=170;P.fill=3.1f;gEnv.carLights=0;g.exposure=3.0f;}
   else if(t<63.8f){P.t0=60.4f-1.0f;P.speed=690;P.fill=2.0f;gEnv.carLights=smooth(61.2f,62.4f,t);g.exposure=2.7f;g.rain=.6f;}
   else{P.t0=63.75f;P.speed=880;P.fill=3.1f;g.exposure=2.5f;}}
  else{f.shot=7;P.warmth=.95f;g.exposure=2.5f;}
  gEnv.beam=smooth(67.6f,69.6f,t);f.murk=t>70?std::pow(smooth(71.9f,74.1f,t),3.2f)*.02f:0;g.exposure=t>70?mix(2.5f,3.6f,smooth(71.5f,73.8f,t)):g.exposure;}
 else if(f.world==W_SPACE){f.glow=t<85?.015f:.10f;f.a=camSpace(t);f.b=camSpace(t+sh);gEnv.wet=0;gEnv.energy=1;g.rain=0;g.ca=.0004f;g.vignette=.22f;g.contrast=1.38f;g.sat=1.2f;g.bloom=.045f;g.grain=.010f;auto dir=[](float az,float el){az*=PI/180;el*=PI/180;return V3(std::cos(el)*std::cos(az),std::sin(el),std::cos(el)*std::sin(az));};
  if(t<85){f.shot=7;{float h=ascentKm(t),dip=std::acos(RE/(RE+h))*180/PI;f.sun=dir(mix(66.f,20.f,smooth(79.9f,81.6f,t)),mix(-dip-mix(8.0f,3.6f,smooth(75.6f,79,t)),-20.f,smooth(79.9f,81.6f,t)));}f.lat=38;f.lon=16;f.spin=0;f.cloud=1-smooth(77.0f,78.7f,t);g.exposure=mix(3.6f,1.55f,smooth(77.0f,81.5f,t));f.beam=1;g.streak=.006f;}
  else if(t<100){f.shot=8;f.sun=dir(128,23.f);f.lat=39;f.lon=20;f.spin=.5f;g.exposure=.46f;f.night=1.8f;g.streak=.005f;}
  else if(t<112){f.shot=9;f.halo=.3f;f.sun=norm(V3(-.66f,-.72f,-.30f));f.lat=47;f.lon=mix(86.f,52.f,smooth(99.f,111.5f,t));f.spin=0;g.exposure=mix(.85f,1.05f,smooth(100,104,t));f.night=1.3f;gEnv.pulse=1;g.streak=.004f;}
  else{f.shot=10;f.feather=1.12f;f.glow=mix(2.5f,1.7f,smooth(114.2f,116.2f,t));f.halo=2.2f;gEnv.energy=mix(.9f,.45f,smooth(113,115,t));float r=(t-112)/5.2f;f.sun=dir(75.3f,mix(-27.85f,-26.22f,r));f.lat=20;f.lon=100;g.exposure=mix(1.35f,1.10f,smooth(112.8f,115.5f,t));f.night=1.f;g.streak=.012f;g.bloom=.12f;g.fade=1-smooth(116.0f,117.2f,t);f.title=smooth(116.9f,118.0f,t)*(1-smooth(119.3f,119.92f,t));g.gain=V3(1.05f,1.f,.95f);}}
 else if(f.world==W_CORE){f.a=camCore(t);f.b=camCore(t+sh);f.b.aperture=f.a.aperture;f.b.focus=f.a.focus;gEnv.energy=coreEnergy(t);gEnv.wet=0;g.rain=0;f.shot=t<47?4:5;g.exposure=mix(6.2f,1.05f,smooth(50.2f,55.6f,t));g.streak=.0045f;if(t<36)g.fade=smooth(35,35.8f,t);g.bloom=mix(.05f,.09f,gEnv.energy);if(t>56.5f)g.white=.9f*sqr(smooth(56.5f,57,t));}
}
