#pragma once
#include "base.h"
// ================= canyon layout =================
const float CW=150,CD=640,ZA=2000,ZX=8200,ZE=12700;
inline float tS(float u){return .5f*(1+tanhf(u));}
inline float fx(float z){return 420*tS((z-3300)/240)-780*tS((z-4750)/280)+560*tS((z-6150)/260)+320*tS((z-9750)/330);}
inline float cwid(float z){return CW+120*expf(-powf((z-ZX)/230,2));}
// ================= timing =================
const float DUR=151;
const float WZ=24500,WR=3840,WS=1.6f; // weapon: position, ring radius, scale
const Crv kZ{{24,27.5,31,33.2,36,40,44,48,52,56,60,62.5,80,81.6,83.35,84.3,85.6,87,92,99,101.2,103.2,106,110,114,118,122,126,129,131,134,139,145,151},
             {0,930,1850,2330,3000,4000,5000,5950,6800,7560,8060,8200,8235,8430,8790,8850,8895,9010,9900,11250,11640,11800,12080,13250,14600,16100,17750,19350,20600,21450,23000,26300,30400,34800}};
const Crv kY{{24,27.5,31,32.4,34.5,37,40,44,48,52,56,60,62.5,80,81.8,83.35,87,92,99,101.2,103.2,104.6,106,110,114,118,122,126,129,134,139,145,151},
             {84,50,58,20,-190,-270,-215,-300,-180,-330,-235,-255,-250,-280,-430,-545,-556,-562,-548,-440,-120,90,240,300,420,900,2050,3180,3470,3750,4500,5600,6900}};
const Crv kD{{24,107,110.5,114,117.5,121,125,131,133,139,151},{0,0,170,-190,210,-140,0,0,200,1700,2600}};
inline float dive0(float t){float u=clp((t-4.3f)/19.7f);return u*u*(3-2*u)*.35f+u*.65f;}
inline float lerpDive(float t){float w=2.2f*(1-sst(5,13,t));if(w<.01f)return dive0(t);float s=0,n=0;for(int k=-12;k<=12;k++){float q=1-k*k/169.f;s+=dive0(t+w*k/12.f)*q;n+=q;}return s/n;} // eased start
inline V rail(float t){ // chart coordinates
  if(t<24){float u=lerpDive(max(t,0.f));u=pow(u,1.0f);float y=expf(mix(logf(178000),logf(84),powf(u,1.15f)));const float k1=powf(84.f/178000,.62f);float k=powf(y/178000,.62f)-k1;float q=clp((t-11)/13);float ex=-232*13/3.f*(1-q*q*q);return V(17000*k,y,-52000*k+ex);}
  float z=kZ(t);return V(fx(z)+kD(t),kY(t),z);}
inline float weaveX(float t,float s){return 13*sinf(t*1.7f+s*2.1f)+7*sinf(t*2.9f+s*5.3f);}
inline float weaveY(float t,float s){return 8*sinf(t*1.3f+s*3.7f)+5*sinf(t*2.3f+s*1.9f);}
inline float amp(float t){return sst(24,27,t)*(1-.75f*sst(79,82,t)*(1-sst(105,110,t)))*(1-sst(121,125.5,t));}
const V QC(fx(ZX),-250,ZX),QL(fx(ZX)+13,-250,ZX+15);const float LS=.84f;
inline V loopA(float t){float w=1.02f*(t-62);return QL+LS*V(60*sinf(w)+20*sinf(w*.43f),30*sinf(w*.77f+.6f),62*cosf(w*.93f)+16*sinf(w*.31f));}
inline V loopC(float t){float w=.95f*(t-62)+2.2f;return QL+LS*V(74*cosf(w)+12*sinf(w*.5f),38*sinf(w*.61f+2),58*sinf(w*1.07f));}
inline V loopB(float t){float w=-.98f*(t-62)+4;return QL+LS*V(58*sinf(w),52*cosf(w*.7f+1),84*cosf(w*.9f));}
inline V loopD(float t){float w=1.0f*(t-62)+1.1f;return QL+LS*V(92*sinf(w*.83f),40*sinf(w*.9f+4),74*cosf(w));}
inline float inX(float t){return sst(61,63.5,t)*(1-sst(79,81.3,t));}
enum{HERO,G1,G2,E1,E2,E3,E4,E5,LD,NS};
const float DIE[NS]={999,999,74.2f,56.0f,69.6f,76.5f,88.0f,99.0f,132.6f};
// enemy speeds past the hero during the brake trick
const Crv zE4{{80,81.6,83.35,84.2,85.2,86.4,88,92},{8170,8362,8712,8866,8946,9032,9243,9900}},zE5{{80,81.6,83.35,84.35,85.4,86.6,88,90,91,92,93,94,95,96,97,98,99,101},{8155,8340,8690,8872,8984,9072,9270,9588,9756,9938,10124,10319,10520,10723,10926,11130,11330,11700}};
inline float Yz(float z){static vector<float>tb;if(tb.empty()){tb.resize(6200);for(int i=0;i<6200;i++){float zz=i*5.f,a=24,b=151;for(int k=0;k<30;k++){float m=(a+b)/2;(kZ(m)<zz?a:b)=m;}tb[i]=kY(a);}}float f=clp(z/5,0,6198);int i=f;return mix(tb[i],tb[i+1],f-i);}
inline V along(float z,float dx,float dy){return V(fx(z)+dx,Yz(z)+dy,z);}
inline V rawC(int i,float t){ // planned chart position of ship i, before it makes room for the others
  float a=amp(t);
  auto follow=[&](float lag,float ox,float oy,float s){V p=rail(t-lag);return p+V(ox*mix(1,.8,a)+a*weaveX(t-lag*.6f,s),oy+a*weaveY(t,s),0);};
  if(i==HERO){V p=follow(0,0,0,0);
    if(t<24){p=rail(t);}
    return mix(p,loopA(t),inX(t));}
  if(i==G1||i==G2){float sd=i==G1?1:-1;V p;if(t<27){V r=rail(t);p=r+V(sd*17,-3,5);V q=follow(-.085f,sd*17,i==G1?5:-4,i+3);p=mix(p,q,sst(23,27,t));}else p=follow(-.085f,sd*17,i==G1?5:-4,i+3);
    p=mix(p,i==G1?loopB(t):loopC(t),sst(61,63.5,t));if(i==G1&&t>77)p=p+V(-60,190,-40)*powf((t-77)/2.f,2);return p;}
  if(i==LD){ if(t<62.8f||t<81){V p=follow(.28f,-5,12,9);p=p+V(-30,260,-150)*powf(clp((26.5f-t)/3.5f,0,3),2);p=mix(p,loopC(t-.85f),sst(61,63.5,t));if(t>76)p=p+V(40,150,80)*powf((t-76)/2.f,2);return p;}
    // waits above, then drops in behind the hero after the climb
    V p=follow(.21f,7,6,9);float k=1-sst(104.5,109,t);p=p+V(-240,330,-500)*k;return p;}
  if(i==E1){V p=follow(.17f,13,8,5);p=p+V(20,220,-120)*powf(clp((25.8f-t)/3,0,3),2);if(t>54.4f)p=p+V(0,9*sst(54.4,56,t),0);return p;}
  float lag=i==E2?.15f:i==E3?.23f:i==E4?.19f:.26f,ox=i==E2?-16:i==E3?3:i==E4?-8:18,oy=i==E2?3:i==E3?-7:i==E4?8:1;
  V p=follow(lag,ox,oy,i*1.7f);p=p+V(ox*2,240+i*12,-130)*powf(clp((25.3f+.22f*i-t)/3,0,3),2);
  if(i==E2)return mix(p,loopA(t+.72f)+V(0,3,0),sst(61,65,t));
  if(i==E3)return mix(p,QL+(loopA(t-.55f)-QL)*(1.10f+.75f*sst(75.2,76.5,t))+V(0,9+16*sst(75.2,76.5,t),0),sst(61,64,t));
  V q=mix(p,i==E4?loopD(t):loopD(t-1.7f)+V(0,14,0),sst(61,64,t));
  if(t>78.5f){float z=i==E4?zE4(max(t,80.f)):zE5(max(t,80.f));float pass=sst(82.6,84,t);float far=sst(81.2f,83.2f,t)*(1-sst(86.5f,89.f,t));V r=along(z,(i==E4?mix(-5.f,8.5f,far):mix(6.f,17.f,far))+(i==E5?(9*sinf((t-86)*1.9f)+4*sinf((t-86)*3.1f)*sst(89,91,t))*sst(86,88,t):0),mix(i==E4?6.f:12.f,mix(i==E4?9.f:7.f,i==E4?4.6f:.5f,far),pass)+(i==E5?7*sinf((t-86)*1.35f)*sst(86,88,t):0));q=mix(q,r,sst(78.5,80.7,t));}
  return q;}
struct Cam{V p,look,up;float fov;};inline Cam camRaw(float t);inline V unchart(V w){double y=w.y+R0,r=sqrt(double(w.x)*w.x+y*y+double(w.z)*w.z);return V(asin(w.x/r)*R0,r-R0,atan2(double(w.z),y)*R0);}
inline V sepC(int i,float t){V p=rawC(i,t);if(i==HERO)return p;static thread_local float ct=-1;static thread_local V c[NS];if(t!=ct){for(int j=0;j<NS;j++)c[j]=rawC(j,t);ct=t;}
  float tk=sst(24,27,t);if(tk>0){V q=c[i];V off;for(int j=0;j<NS;j++){if(j==i||t>DIE[j]+.05f)continue;float D=j==HERO?24:26;if((i==E4||i==E5)&&t>80&&t<92)D=j==HERO?9:14;if(i==LD&&j==HERO)D=30;V d=q-c[j];d.y*=1.35f;float l=len(d);if(l>=D)continue;float w=(j==HERO||j<i?1.f:.55f)*(D-l);V n=l>1e-3f?d/l:V(1,0,0);n=nrm(n+V(.25f*sinf(i*2.1f+j),.35f*cosf(i*3.7f+j),0)*(1-l/D));off+=n*(w*(j<i||j==HERO?1.f:.7f));}p+=off*tk;
   if(t<135){static thread_local float kt=-1;static thread_local V kc;if(t!=kt){kc=unchart(camRaw(t).p);kt=t;}V d=p-kc;d.z*=.8f;float l=len(d),D=19;if(l<D){V n=l>1e-3f?d/l:V(1,0,0);n=nrm(n+V(i&1?.4f:-.4f,.5f,0)*(1-l/D));p+=n*((D-l)*tk);}}}
  return p;}
inline V wallC(V p,float t){
  // stay clear of the canyon walls and the rooftops
  if(p.y<30&&p.z>ZA+60&&p.z<ZE-300&&fabsf(p.z-ZX)>150){float h=cwid(p.z)/2-19,x=p.x-fx(p.z);float cs=1/sqrtf(1+powf((fx(p.z+4)-fx(p.z-4))/8,2));h/=cs;float k=fabsf(x)/h;if(k>.55f){k=.55f+.45f*tanhf((k-.55f)/.45f);p.x=fx(p.z)+copysignf(k*h,x);}}
  else if(p.z<ZA+60&&t>24&&t<33){float m=46;if(p.y<m)p.y=m-(m-p.y)*.25f;}
  return p;}
// the room ships make for each other is averaged over time, so nobody ever jerks
inline V shipC(int i,float t){V p=rawC(i,t);if(i==HERO)return p;const float HZ=48;const int N=int(DUR*48)+60;static vector<V>T[NS];static bool ok=false;
  if(!ok){
#pragma omp critical(shiptable)
   if(!ok){for(int k=0;k<NS;k++){if(k==HERO)continue;vector<V>o(N);for(int n=0;n<N;n++){float q=(n-10)/HZ;o[n]=sepC(k,q)-rawC(k,q);}T[k].assign(N,V());const int R=30;for(int n=0;n<N;n++){V a;float w=0;for(int d=-R;d<=R;d++){int m=n+d;if(m<0||m>=N)continue;float g=expf(-d*d/(2*11.f*11.f));a+=o[m]*g;w+=g;}T[k][n]=a/w;}}ok=true;}}
  float f=clp(t*HZ+10,1,N-3);int n=f;float u=f-n;const V&a=T[i][n-1],&b=T[i][n],&c=T[i][n+1],&d=T[i][n+2];V o=b+(c-a)*(.5f*u)+(a*2-b*5+c*4-d)*(.5f*u*u)+(b*3-a-c*3+d)*(.5f*u*u*u);return wallC(p+o,t);}
const V WPN(fx(WZ),0,WZ);const float CH=3500; // weapon centre on the ground, height of the core
struct Pose{V p;M3 m;V vel;};
static bool gOv=false;static Pose gOvH;
#include "fly.h"
V aimDir();V canP(float,float,float);
#include "route.h"
#include "open.h"
// at the start the three fighters overtake the camera, one after the other
inline V entry(int i,float s){if(i>G2||s>10)return V(0,0,0);float k=1-sst(4.2f+.55f*i,7.6f+.6f*i,s);if(k<=0)return V(0,0,0);Cam c=camRaw(s);V z=nrm(c.look-c.p),x=nrm(cross(c.up,z)),y=cross(z,x);return z*(-150*k)+(i==HERO?y*(-46*k)+x*(20*k):i==G1?x*(74*k)+y*(10*k):x*(-70*k)+y*(26*k));}
inline Pose pose(int i,float t){if(gOv){if(i==HERO)return gOvH;}if(t<FA)return openPose(i,t);if(flyOn(t)){Pose q;flyPose(i,t,q.p,q.m,q.vel);return q;}auto W=[&](float s){return chart(shipC(i,s)).o+entry(i,s);};float h=.04f;Pose q;q.p=W(t);V v=(W(t+h)-W(t-h))/(2*h);q.vel=v;V up=chart(shipC(i,t)).m.y;float H=.22f;V ac=(W(t+H)-q.p*2+W(t-H))/(H*H);
  V f=nrm(v);if(t>=83.2f&&t<=86&&i==HERO)f=nrm(mix(nrm(W(83.1f)-W(83.0f)),nrm(W(86.6f)-W(86.4f)),sst(83.2,86,t)));
  if(i==HERO&&t>126&&t<131.0f){V tgt=chart(WPN+V(-1200,CH-20,0)).o;float w=sst(128.2,129.1,t)*(1-sst(129.9,130.8,t));f=nrm(mix(f,nrm(tgt-q.p),w));}
  V r=nrm(cross(up,f));V u=cross(f,r);float lat=dot(ac,r),ver=dot(ac,u)+70;float rl=atan2f(lat,max(ver,45.f))*1.0f;rl=clp(rl,-1.35,1.35);
  if(t<24)rl=(i==HERO?0:(i==G1?.25f:-.25f))*sinf(t*.9f);if(i==HERO&&t>83.2f&&t<86)rl*=.2f;if(i==HERO&&t>131&&t<135)rl=mix(rl,1.15f,sst(131,131.5,t)*(1-sst(133,135,t)));
  if(i==LD&&t>132.6f)rl+=0;q.m={r*cosf(rl)-u*sinf(rl),u*cosf(rl)+r*sinf(rl),f};return q;}
// ================= explosions =================
struct Boom{float t0,size;int ship;V at;V vel;uint32_t seed;};
inline vector<Boom>&booms(){static vector<Boom>b;if(b.empty()){int s[]={G2,E1,E2,E3,E4,E5,LD};float z[]={24,30,21,24,28,38,30};for(int k=0;k<7;k++){Pose p=pose(s[k],DIE[s[k]]-.02f);b.push_back({DIE[s[k]],z[k],s[k],p.p,p.vel*.32f,(uint32_t)k*31+7});}
  auto W=[&](V o,float t,float sz,int k){b.push_back({t,sz,-1,chart(WPN+o).o,V(0,0,0),(uint32_t)k*17+3});};
W({-180,CH,0},131.15,900,1);W({-3560,CH-90,0},131.7,640,2);W({-1450,CH-300,90},131.6,480,3);W({480,CH-800,-190},132.2,520,4);W({830,CH+240,90},132.8,430,5);W({-3680,CH-1100,150},133.3,560,6);W({0,1150,0},133.8,620,7);W({1440,CH-480,0},134.5,430,8);W({-2400,800,-480},135.4,640,9);}return b;}
// ================= camera =================

#define CT {0,8,24,27.5,31,34,38,43,46.5,51,56.6,62.4,81,83.1,86,88.6,95,98.4,101,103.6,106,110,113.6,117.6,121.6,126,131,140,144.5,148.6,151}
const Crv cA{CT,{180,180,180,192,180,180,176,166,26,10,-4,-180,-180,-150,-153,-180,-196,-180,-184,-188,-196,-206,-326,-346,-540,-554,-540,-706,-712,-900,-900}};
const Crv cE{CT,{6,6,7,7,8,15,7,6,5,7,6,8,6,4,5,8,5,8,-12,-14,3,6,6,5,8,3.5f,9,4,5,8,8}};
const Crv cR{CT,{40,40,62,72,72,66,64,60,33,31,42,62,60,25,25,27,24,28,32,38,40,37,28,28,29,31,33,30,28,40,64}};
const Crv cH{CT,{16,16,18,16,12,2,10,6,-16,-18,-24,6,8,13,17,14,14,14,12,30,34,20,-14,-16,30,200,420,-10,-8,300,520}};
inline V hsm(float t){V s;for(int k=-3;k<=3;k++)s+=shipC(HERO,t+k*.09f);return s/7;}
inline Cam chase(float t){Fr f=chart(hsm(t));float tq=max(t,4.4f);V a=chart(hsm(tq-.12f)).o,b=chart(hsm(tq+.12f)).o;V T=nrm(b-a);if(t>118.5f&&t<132)T=nrm(mix(T,nrm(chart(WPN+V(-60,CH,0)).o-f.o),sst(118.5,123.5,t)));
  if(t>60&&t<83)T=nrm(mix(T,f.m.z,sst(60,61.5f,t)*(1-sst(81.2f,82.7f,t))));
  V up=f.m.y;if(t<24)up=nrm(mix(f.m.z,f.m.y,sst(12,21,t)));if(fabsf(dot(T,up))>.93f)up=nrm(mix(up,f.m.z*-1.f,sst(.93,1,dot(T,up))));V r=nrm(cross(up,T)),u=cross(T,r);
  float az=cA(t)*PI/180,el=cE(t)*PI/180,d=cR(t);V o=(T*cosf(az)+r*sinf(az))*cosf(el)+u*sinf(el);Cam c;c.p=f.o+o*d;c.look=f.o+T*cH(t)+u*(.05f*d);c.up=up;if(t>118.5f&&t<132){V core=chart(WPN+V(-120,CH*.93f,0)).o;float w=sst(118.5,123.5,t)*.60f;c.look=c.p+nrm(mix(nrm(c.look-c.p),nrm(core-c.p),w))*len(c.look-c.p);}c.fov=mix(56,64,sst(24,30,t));c.fov=mix(c.fov,52,sst(120,127,t));return c;}
inline Cam camRaw(float t){Cam c=chase(t);
  if(t<14){ // orbit: hold the whole ship in frame, then drop in behind the fighters
    {V z=nrm(PC-c.p),x=nrm(cross(chart(rail(t)).m.z,z));c.p+=x*(150.f*(t-4)*(1-sst(1.8f,5.6f,t)));}
    V rp=rail(t);Fr f=chart(rp);V tgt=chart(V(-3000,0,9000)).o;V ctr=mix(PC,tgt,sst(3,12,t));float w=sst(7,13.5,t);V dd=nrm(ctr-c.p);V bp=chart(WPN).m.z;dd=nrm(dd+nrm(bp-dd*dot(bp,dd))*(.262f*(1-sst(3,11,t))));c.look=mix(c.p+dd*400,c.look+nrm(c.look-c.p)*340,w);c.fov=mix(62,c.fov,w);V side=nrm(cross(f.m.z,nrm(PC-c.p)));V cu=c.up;c.up=nrm(mix(nrm(f.m.z*mix(.45f,1,sst(4,14,t))+side*(-.9f*(1-sst(4,14,t)))),cu,sst(9,13.8f,t)));}
  float wx=sst(60.6,63.2,t)*(1-sst(78.7f,82.f,t));
  if(wx>0){ // crossroads: a steady perch in one corner, drifting slowly, so the fight can be read
    V avg;float n=0;for(int k=-9;k<=9;k++){float w=1-fabsf(k)/10.f;avg+=(loopA(t+.10f+k*.09f)*.78f+loopC(t+k*.09f)*.10f+loopB(t+k*.09f)*.12f)*w;n+=w;}avg=avg/n;float fo=sst(78.2f,79.7f,t);if(fo>0)avg=mix(avg,hsm(t+.06f),fo);
    float s=(t-62)/18;Cam x;V p=QC+V(mix(-80,-46,s)+5*sinf(t*.31f),mix(30,10,sst(0,1,s))+4*sinf(t*.27f+1),mix(-84,-92,s)+4*sinf(t*.23f+2));x.p=chart(p).o;V C0=nrm(QL+V(4,-6,4)-p),C1=nrm(avg-p);float fd=len(avg-p);V L=p+nrm(mix(C0,C1,mix(.80f*sst(18,95,fd),.97f,fo)))*mix(120.f,max(fd,30.f),fo);x.look=chart(L).o;x.up=chart(p).m.y;x.fov=mix(50,42,sst(63.5f,67.5f,t));
    c.p=mix(c.p,x.p,wx);V a=nrm(c.look-c.p),b=nrm(x.look-c.p);c.look=c.p+nrm(mix(a,b,wx))*100;c.up=nrm(mix(c.up,x.up,wx));c.fov=mix(c.fov,x.fov,wx);}
  float wh=sst(130.6,131.6,t)*(1-sst(137.2,140.6,t));
  if(wh>0){Cam h=chase(130.7f);float dt=t-130.7f;V core=chart(WPN+V(-300,CH+60,0)).o;V dir=nrm(core-h.p);h.p=h.p+dir*(420*(1-expf(-dt*.8f)))+h.up*(9*dt);V hp=chart(hsm(t)).o;h.look=mix(core,hp,.10f+.35f*sst(135,139,t));
    c.p=mix(c.p,h.p,wh);float D1=len(c.look-c.p);(void)D1;V a=nrm(c.look-c.p),b=nrm(h.look-h.p);V m=nrm(mix(a,b,wh));c.look=c.p+m*1000;c.up=nrm(mix(c.up,h.up,wh));c.fov=mix(c.fov,h.fov+6*sst(131,134,t),wh);}
  if(t>135.f){static const Crv X{{135,137,138.2,139.2,140.2,141.2,142.2,143.2,144.8,146.4,148.2,151},{190,190,62,27,24,28,30,23,11,12.5,8,5}},Y{{136,140,144.6,146.4,148.2,151},{7,4.5,3.4,3.2,9,13}},Z{{135,136.2,137.2,138.2,139.2,140.2,141.2,142.2,143.2,144.6,146.4,148.2,151},{-2300,-2200,-900,-235,-98,-58,-32,2,21,26,1,-42,-74}};Fr f=chart(hsm(t));V a=chart(hsm(t-.15f)).o,b=chart(hsm(t+.15f)).o,T=nrm(b-a),r=nrm(cross(f.m.y,T)),u=cross(T,r);V hp=f.o;V p=hp+r*X(t)+u*Y(t)+T*Z(t);float w=sst(135.0f,138.3f,t);Cam h=c;c.p=mix(h.p,p,w);V dh=nrm(hp-c.p);float wl=sst(135.0,136.8,t);V dl=nrm(mix(nrm(h.look-h.p),dh,wl));float e=sst(146.6,149.4,t);V bp=chart(WPN).m.z*cosf(.60f)+chart(WPN).m.y*sinf(.60f)+chart(WPN).m.x*.17f;dl=nrm(mix(dl,nrm(dh*.52f+nrm(bp)*.48f),e));c.look=c.p+dl*1000;c.up=nrm(mix(h.up,f.m.y,w));c.fov=mix(h.fov,52,w);{float zm=sst(136.2f,138.4f,t)*(1-sst(139.0f,142.0f,t));c.fov=mix(c.fov,30,zm);}}
  return c;}
static Cam gOvC;
inline Cam camera(float t){if(gOv)return gOvC;Cam c=t<FA?openCam(t):flyOn(t)?flyCam(t):camRaw(t);
  // shake from close blasts
  for(auto&b:booms())if(t>b.t0&&t<b.t0+1.6f){float d=len(b.at-c.p),k=clp(b.size*3.2f/d)*expf(-(t-b.t0)*3.2f)*.012f;V f=nrm(c.look-c.p),r=nrm(cross(c.up,f));float L=len(c.look-c.p);c.look+=(r*sinf(t*71+b.seed)+c.up*sinf(t*83+b.seed*2))*(k*L);}
  return c;}
// ================= lasers =================
struct Shot{int from;float t0;V dir;V org;bool good;float life;};
inline vector<Shot>&shots(){static vector<Shot>s;if(s.empty()){Rng g(77);
  auto burst=[&](int from,int to,float a,float b,float rate,float err,bool good){for(float t=a;t<b;t+=rate*g.r(.7,1.4)){for(int q=0;q<2;q++){Pose p=pose(from,t+q*.07f);float d=len(pose(to,t).p-p.p),sp=950;V tg=pose(to,t+q*.07f+d/sp).p;V m=nrm(tg-p.p);V e=nrm(V(g.r(-1,1),g.r(-1,1),g.r(-1,1)))*err*g.r(.5,1);V dir=nrm(m*d+e);
      if(dot(dir,p.m.z)<.90f)dir=nrm(p.m.z*1.2f+dir);V o=p.p+p.m.x*((q?1:-1)*(good?1.05f:.42f))+p.m.z*(good?6.0f:3.6f)+p.m.y*(good?-.1f:-.55f);s.push_back({from,t+q*.07f,dir*(sp+len(p.vel)*.6f),o,good,good?1.1f:1.0f});}}};
  int en[]={E1,E2,E3,E4,E5,LD};for(int i=0;i<6;i++){int e=en[i];burst(e,i%3==0?HERO:i%3==1?G1:G2,26.6f+i*.35f,60.8f,1.5f,9,false);}
  burst(HERO,E2,66.2,69.65,.34,3.2,true);burst(E3,HERO,63,76,.75,8,false);burst(LD,G2,64,74.1,.7,5,false);burst(G1,E3,73.6,76.5,.4,4,true);burst(G2,E4,63.5,72,.9,9,true);burst(E4,G1,63.5,78,.85,9,false);burst(E5,G2,64,73,.9,9,false);burst(E5,G1,74.5,78,.8,9,false);
  burst(E4,HERO,80.6,83.6,.42,7,false);burst(E5,HERO,80.8,83.5,.5,7,false);burst(HERO,E4,86.0,88.0,.24,2.2,true);burst(HERO,E5,90.2,98.2,.75,8,true);burst(HERO,E5,98.3,99.0,.2,1.5,true);burst(LD,HERO,109,128,.62,10,false);
  V tgt=chart(WPN+V(-1210,CH-22,0)).o;for(int k=0;k<3;k++)for(int q=0;q<2;q++){float t=129.15f+k*.13f;Pose p=pose(HERO,t);V o=p.p+p.m.x*((q?1:-1)*1.05f)+p.m.z*6;V d=tgt-o;s.push_back({HERO,t,d/(130.45f+k*.05f-t),o,true,130.45f+k*.05f-t});}
  {auto aim=[&](int from,int to,float a,float b,float rate,float err){for(float t=a;t<b;t+=rate*g.r(.6f,1.5f))for(int q=0;q<2;q++){float t1=t+q*.075f;Pose p=pose(from,t1);V o=p.p+p.m.x*((q?1:-1)*.42f)+p.m.z*3.6f-p.m.y*.55f;float d=len(pose(to,t1).p-o),T=max(.10f,d/1050.f);V tg=pose(to,t1+T).p+nrm(V(g.r(-1,1),g.r(-1,1),g.r(-.4f,.4f)))*(err*g.r(.6f,1.3f));s.push_back({from,t1,(tg-o)/T,o,false,min(1.6f,T*4.5f)});}};
  aim(E1,HERO,4.55f-TS,6.95f-TS,.34f,9);aim(E2,G1,4.85f-TS,6.95f-TS,.40f,9);aim(E3,HERO,5.2f-TS,6.95f-TS,.46f,11);
  aim(E1,HERO,15.6f-TS,38.4f-TS,.52f,7);aim(E2,G1,15.9f-TS,38.2f-TS,.62f,7);aim(E3,G2,16.2f-TS,38.3f-TS,.75f,8);}
 burst(E1,HERO,24.5f,26.6f,.55f,8,false);burst(E2,G1,24.7f,26.8f,.7f,8,false);burst(E3,G2,24.9f,27.f,.8f,8,false);
 sort(s.begin(),s.end(),[](const Shot&a,const Shot&b){return a.t0<b.t0;});}return s;}
