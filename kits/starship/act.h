#pragma once
#include <functional>
// ================= the second half: every shot has its own flight and its own camera. F is film time in seconds. =================
inline float FT(float t){return t+5.3f;}
inline bool actOn(float t){return gMode<0?t>=FB:gMode==1;}
enum{LCAN,LSTR,LTOP,LPIT,LBAR,LSPC,LEND};
struct Shd{float a,b;int seq,loc;};
enum{QA,QB1,QB2,QB3,QB4,QBK,QD0,QD1,QE,QF,QK,QG,QH,QI,QJ,NQ};
static const Shd SHD[]={
 {46.30f,49.35f,QA,LCAN},   // 0 the pack comes past the camera
 {49.35f,53.00f,QA,LCAN},   // 1 over E1's shoulder
 {53.00f,56.90f,QA,LCAN},   // 2 hero from the front; a wingman takes E1
 {56.90f,59.90f,QB1,LSTR},  // 3 the crossing: everybody turns into the wide street
 {59.90f,62.55f,QB1,LSTR},  // 4 flying inside the fight
 {62.55f,65.10f,QB2,LSTR},  // 5 hero hunts E2
 {65.10f,67.55f,QB2,LSTR},  // 6 E2 goes up, hero comes through the fire
 {67.55f,70.87f,QB3,LSTR},  // 7 the wingman is hit
 {70.87f,72.54f,QB4,LSTR},  // 8 the other wingman answers
 {72.54f,75.33f,QBK,LCAN},   // 9 two on his tail
 {75.33f,78.05f,QBK,LCAN},   // 10 closing in
 {78.05f,79.57f,QBK,LCAN},   // 11 the brakes
 {79.57f,81.75f,QBK,LCAN},   // 12 now he is behind them
 {81.75f,84.20f,QBK,LCAN},   // 13 the last one
 {84.20f,88.20f,QD0,LTOP},  // 14 quiet: the pit
 {88.20f,91.40f,QD0,LPIT},  // 15 along the gun, rings waking up
 {91.40f,94.60f,QD0,LTOP},  // 16 the turrets turn
 {94.60f,98.95f,QD1,LTOP},  // 17 two jets, low
 {98.95f,102.17f,QE,LTOP},  // 18 the turrets open fire
 {102.17f,106.97f,QE,LTOP}, // 19 through the fire
 {106.97f,110.20f,QE,LTOP}, // 20 the wingman takes out a turret
 {110.20f,113.41f,QF,LPIT}, // 21 over the edge
 {113.41f,117.40f,QF,LPIT}, // 22 down past the vents
 {117.40f,120.58f,QF,LPIT}, // 23 the leader is right behind him
 {120.58f,123.00f,QK,LPIT}, // 24 into the gun
 {123.00f,126.60f,QG,LBAR}, // 25 down the barrel
 {126.60f,128.20f,QG,LBAR}, // 26 rings catching up with him
 {128.20f,129.80f,QG,LBAR}, // 27 the last ring; he fires
 {129.80f,131.40f,QG,LBAR}, // 28 the arm
 {131.40f,134.60f,QH,LBAR}, // 29 the core comes loose
 {134.60f,137.79f,QH,LPIT}, // 30 out of the muzzle
 {137.79f,143.38f,QI,LSPC}, // 31 cracks
 {143.38f,147.40f,QI,LSPC}, // 32 it breaks
 {147.40f,151.50f,QJ,LEND}, // 33 home
};
const int NSHD=sizeof(SHD)/sizeof(SHD[0]);
inline int shdAt(float F){int k=0;for(int i=0;i<NSHD;i++)if(F>=SHD[i].a-1e-3f)k=i;return k;}
static int gAct=-1; // the shot being drawn; set once per picture so nothing mixes two shots
inline int curS(float F){return gAct>=0?gAct:shdAt(F);}
inline int locAt(float t){return actOn(t)?SHD[curS(FT(t))].loc:-1;}
// ---- the flight simulator from the chase, for any route
typedef std::function<V(float)> GF;
struct Map3{int k;Fr f;Fr at(V p)const{if(!k)return chart(p);return{f.o+f.m*p,f.m};}};
struct Sim{float a=0;bool on=false;vector<V>W,F,U;vector<float>TH;};
static Sim simulate(const GF&g,float a,float b,const Map3&M,float gmax,float am,int s){Sim S;S.on=true;const float pre=1.2f;S.a=a-pre;const int n0=int((b-a+pre+1.3f)*FHZ);vector<V>raw(n0+90),c(n0+90);for(int n=0;n<n0+90;n++)raw[n]=g(S.a+n/FHZ);for(int n=0;n<n0+90;n++)c[n]=gau(raw,n,.12f);
 S.W.resize(n0);S.F.resize(n0);S.U.resize(n0);S.TH.assign(n0,1);auto Gd=[&](float n){int q=min(max(int(n),0),n0+88);return mix(c[q],c[q+1],clp(n-q));};
 V p=c[0],v=(c[4]-c[0])*(FHZ/4),u(0,1,0);float w=0,ld=0,th=1;const float L=.36f;const int SUB=3;float dt=1/(FHZ*SUB);
 for(int n=0;n<n0;n++){for(int q=0;q<SUB;q++){float m=n+q/(float)SUB;V f=nrm(v);V tg=Gd(m+L*FHZ),t2=Gd(m+L*FHZ+4);V vt=(t2-tg)*(FHZ/4);V need=(tg-p-v*L)*(2/(L*L))*.80f+(vt-v)*(1/L)*.45f;V ap=need-f*dot(need,f);float al=len(ap);if(al>gmax)ap=ap*(gmax/al);
   float along=clp(dot(tg-p-v*L,f)*3.2f+dot(vt-v,f)*1.5f,-am,am);V LV=ap+V(0,14,0);V du=nrm(LV+V(0,30,0));du=nrm(du-f*dot(du,f));u=nrm(u-f*dot(u,f));float err=atan2f(dot(cross(u,du),f),dot(u,du));float wc=clp(err*10.5f,-5.9f,5.9f);w+=clp(wc-w,-46*dt,46*dt);u=rotAxis(f,w*dt)*u;V r=cross(u,f);
   float nc=clp(dot(LV,u),-40,gmax);ld+=(nc-ld)*min(1.f,dt/.055f);float sd=clp(dot(LV,r)*.30f,-45,45);v+=(u*ld+r*sd-V(0,14,0)+f*along)*dt;p+=v*dt;th+=(clp(1+along/70,.45f,1.9f)-th)*min(1.f,dt/.10f);}
  V f=nrm(v);V fn=nrm(f+u*(ld/270*.13f));V un=nrm(u-fn*dot(u,fn));Fr fr=M.at(p);S.W[n]=fr.o;float t=S.a+n/FHZ,bf=sst(90,250,fabsf(ld));V r=cross(un,fn);fn=nrm(fn+r*(.0035f*bf*n1(t*13,s*7+1)+.0025f*n1(t*2.1f,s*7+2))+un*(.0040f*bf*n1(t*15,s*7+3)+.0025f*n1(t*2.3f,s*7+4)));un=nrm(un+r*(.016f*bf*n1(t*11,s*7+5)+.010f*n1(t*2.7f,s*7+6)));S.F[n]=fr.m*fn;S.U[n]=fr.m*un;S.TH[n]=th;}
 return S;}
inline V smq(const vector<V>&a,float a0,float t){float f=clp((t-a0)*FHZ,1,a.size()-3);int n=f;float u=f-n;V p=a[n-1],b=a[n],c=a[n+1],d=a[n+2];return b+(c-p)*(.5f*u)+(p*2-b*5+c*4-d)*(.5f*u*u)+(b*3-p-c*3+d)*(.5f*u*u*u);}
// ---- places
const float CXX=200.0f; // the canyon's centre line at the crossing
inline V stl(float d,float side,float y){return V(CXX+d,y,ZX-side);} // the wide street, d metres past the crossing
const float APA=2.70f;  // the direction from which they come at the pit
inline V rad(float r,float side,float h){float sx=sinf(APA),cx=cosf(APA);return V(WPN.x+r*sx+side*-cx,h,WPN.z+r*cx+side*sx);} // side: to the right when flying in
inline float jj(float F,float f,float A,int s){return A*n1(F*f+s*13.7f,s+300);}
struct CanF;CanF canF();
static V gCO;static M3 gCM; // the gun's own frame, set at the start
// ---- when each ship is gone (film time)
const float NEV=9999;
struct Kill{int ship;float F;int seq;float size;};
static const Kill KILL[]={{E1,56.05f,QA,26},{E2,65.88f,QB2,26},{G2,70.70f,QB3,28},{E3,71.95f,QB4,26},{E4,81.02f,QBK,26},{E5,83.36f,QBK,30},{LD,132.25f,QH,34}};
inline float killF(int seq,int i){for(auto&k:KILL)if(k.ship==i&&k.seq==seq)return k.F;return NEV;}
// distance flown along the canyon, at a real speed along the path: metres before (-) or after (+) z=8000
inline float zAt(float s){static vector<float>T;if(T.empty()){
#pragma omp critical(zat)
  if(T.empty()){vector<float>q(8000);auto sp=[&](float z){float dx=(fx(z+5)-fx(z-5))/10,dy=(Yz(z+5)-Yz(z-5))/10;return 1/sqrtf(1+dx*dx+dy*dy);};q[4000]=8000;for(int k=4001;k<8000;k++)q[k]=q[k-1]+2*sp(q[k-1]);for(int k=3999;k>=0;k--)q[k]=q[k+1]-2*sp(max(q[k+1],10.f));T=q;}}
 float f=clp(s/2+4000,0,7998);int n=f;return mix(T[n],T[n+1],f-n);}
inline float sOf(float z){float a=-7900,b=7900;for(int k=0;k<30;k++){float m=(a+b)/2;(zAt(m)<z?a:b)=m;}return a;}
// ---- routes
static V route2(int q,int i,float F){
 auto Lz=[&](float z,float ox,float oy){float s=(fx(z+6)-fx(z-6))/12,c=1/sqrtf(1+s*s);return V(fx(z)+ox*c,Yz(max(z,6.f))+oy,z-ox*s*c);};
 switch(q){
 case QA:{const float v=318;auto at=[&](float lag,float ox,float oy){return Lz(zAt(v*(F-lag-56.9f)),ox,oy);};
   switch(i){case HERO:return at(0,jj(F,.85f,30,1),2+jj(F,.8f,9,2));case E1:return at(.16f,6+jj(F-.12f,.85f,26,1),8+jj(F,.9f,8,4));case E2:return at(.27f,-12+jj(F-.1f,.8f,26,5),0+jj(F,.8f,9,6));case E3:return at(.42f,14+jj(F,.8f,22,7),14+jj(F,.8f,8,8));
    case G2:return at(.62f,-22+jj(F,.7f,14,9),20);case G1:{float k=sst(53.6f,55.6f,F);return at(mix(.80f,.36f,k),mix(24.f,2.f,k)+jj(F,.7f,10*(1-k),10),mix(34.f,26.f,k));}case E4:return at(.95f,-10+jj(F,.8f,20,11),6);case E5:return at(1.15f,16+jj(F,.8f,20,12),18);default:return at(3,0,60);}}
 case QB1:{const float R=235,v=318;auto at=[&](float lag,float ox,float oy){float s=v*(F-lag-56.98f);V c;float th;if(s<0){c=V(CXX,0,ZX-R+s);th=0;}else if(s<R*PI/2){th=s/R;c=V(CXX+R-R*cosf(th),0,ZX-R+R*sinf(th));}else{th=PI/2;c=V(CXX+R+s-R*PI/2,0,ZX);}V r(cosf(th),0,-sinf(th));float y=mix(-252.f,-205.f,sst(0,900,s));return c+r*ox+V(0,y+oy,0);};
   float o=sst(58.3f,59.8f,F);
   switch(i){case HERO:return at(0,o*jj(F,.62f,64,21),o*jj(F,.55f,34,22));case E2:return at(.26f,-6+o*jj(F-.14f,.62f,60,21),10+o*jj(F-.1f,.55f,30,22));case E3:return at(.44f,12+o*jj(F,.6f,58,24),-8+o*jj(F,.6f,30,25));case G1:return at(.66f,-14+o*jj(F,.58f,60,26),16+o*jj(F,.5f,30,27));case G2:return at(.84f,14+o*jj(F,.6f,54,28),2+o*jj(F,.5f,28,29));case E4:return at(1.02f,-8+o*jj(F,.6f,58,30),12+o*jj(F,.55f,30,31));case E5:return at(1.24f,10+o*jj(F,.6f,56,32),-10+o*jj(F,.55f,30,33));default:return at(4,0,80);}}
 case QB2:{const float v=322;auto at=[&](float lag,float ox,float oy){return stl(900+v*(F-lag-62.0f),ox,-215+oy);};float ex=52*sinf(F*2.15f)+16*sinf(F*3.9f+1),ey=26*sinf(F*1.6f+.6f)+9*sinf(F*3.3f);
   auto e=[&](float lg){return V(52*sinf((F-lg)*2.15f)+16*sinf((F-lg)*3.9f+1),26*sinf((F-lg)*1.6f+.6f)+9*sinf((F-lg)*3.3f),0);};
   switch(i){case E2:return at(-mix(.30f,.255f,sst(62,65,F)),ex,ey);case HERO:{V o=e(.10f);return at(0,o.x*.82f,o.y*.8f-1);}case G2:return at(.55f,-46+jj(F,.6f,16,41),24);case E3:return at(.85f,-30+jj(F,.6f,24,42),10);case G1:return at(1.4f,20,40);case E4:return at(1.05f,38+jj(F,.7f,22,43),-6);case E5:return at(1.25f,10+jj(F,.7f,22,44),22);default:return at(5,0,90);}}
 case QB3:{const float v=312;auto at=[&](float lag,float ox,float oy){return stl(1500+v*(F-lag-67.0f),ox,-210+oy);};float hit=max(0.f,F-68.72f);
   switch(i){case G2:return at(0,44*sinf(F*2.0f)*(1-sst(68.7f,69.4f,F))-52*sst(68.7f,70.6f,F),16*sinf(F*1.7f)-22*hit*hit-14*hit);case E3:return at(mix(.27f,.33f,sst(68.7f,70.5f,F)),42*sinf((F-.13f)*2.0f)*(1-sst(68.7f,69.4f,F)),5+15*sinf((F-.1f)*1.7f)+18*hit);case HERO:return at(-.95f,30+jj(F,.6f,20,51),20);case G1:return at(1.1f,30,46);case E4:return at(1.5f,-30,10);case E5:return at(1.7f,20,-10);default:return at(5,0,90);}}
 case QB4:{const float v=325;auto at=[&](float lag,float ox,float oy){return stl(2900+v*(F-lag-70.87f),ox,-205+oy);};
   switch(i){case E3:return at(0,30*sinf(F*2.4f),14*sinf(F*1.9f));case G1:{float k=sst(70.4f,71.7f,F);return at(mix(.30f,.15f,k),mix(-34.f,0.f,k)+24*sinf((F-.12f)*2.4f)*k,mix(52.f,9.f,k)+10*sinf((F-.1f)*1.9f)*k);}case HERO:return at(-1.6f,0,30);default:return at(5,0,90);}}
 case QBK:{const float z0=8790,v=338;static vector<float>D;if(D.empty()){
#pragma omp critical(brk)
   if(D.empty()){vector<float>d;float x=0;const Crv S{{70,78.05f,78.25f,78.60f,78.95f,79.40f,79.9f,81.0f,82.2f,86},{338,338,290,170,170,300,362,362,356,345}};for(float f=70;f<87;f+=.01f){d.push_back(x);x+=S(f)*.01f;}D=d;}}
   auto dh=[&](float f){float q=clp((f-70)/.01f,0,D.size()-2);int n=q;return mix(D[n],D[n+1],q-n);};const float d0=338*(72.54f-70);
   static const float S0=sOf(z0);auto at=[&](float d,float ox,float oy){return Lz(zAt(S0+d-d0),ox,oy);};auto cd=[&](float lag){return 338*(F-lag-70);};
   float cl=sst(74.5f,77.8f,F);float jx=jj(F,.80f,30,61)*(1-sst(77.0f,77.7f,F)*.85f)*(F>79.5f?0:1),jy=jj(F,.75f,10,62)*(1-sst(77.0f,77.7f,F)*.8f)*(F>79.5f?0:1);
   if(i==HERO){float a=sst(79.6f,80.6f,F);V e(jj(F-.12f,.85f,24,64)*sst(80.0f,80.9f,F),jj(F-.1f,.8f,8,65)*sst(80.0f,80.9f,F),0);return at(dh(F),jx+a*e.x*.8f,jy+a*e.y*.8f);}
   if(i==E4)return at(cd(mix(.30f,.135f,cl)),mix(jj(F-.13f,.80f,30,61),-15.f,sst(77.0f,78.0f,F))*(1-sst(79.4f,80.4f,F))+jj(F,.85f,24,64)*sst(79.4f,80.4f,F),5+jy*.6f+jj(F,.8f,8,65)*sst(79.4f,80.4f,F));
   if(i==E5)return at(cd(mix(.42f,.215f,cl))+22*sst(80.5f,83,F),mix(10+jj(F-.2f,.80f,28,61),17.f,sst(77.0f,78.0f,F))*(1-sst(79.4f,80.4f,F))+(jj(F,.90f,28,66)+6)*sst(79.4f,80.4f,F),-2+jy*.5f+jj(F,.8f,9,67)*sst(79.4f,80.4f,F));
   return at(cd(4),0,60);}
 case QD0:{float r=17150-150*(F-84.2f);return i==HERO?rad(r+200,-14,560):i==G1?rad(r+225,22,575):rad(r+9000,0,2500);}
 case QD1:{const float v=330;float r=17100-v*(F-94.6f);float y=560+jj(F,.5f,7,71);if(i==HERO)return rad(r,-11+jj(F,.55f,9,72),y);if(i==G1){float k=sst(96.4f,97.6f,F);return rad(r+20,24+jj(F,.5f,8,73),y+7+5*k);}return rad(r+9000,0,2500);}
 case QE:{const float v=352;float r=15560-v*(F-98.95f);auto at=[&](float lag,float side,float h){return rad(r+v*lag,side,h+55+560*sst(107.6f,110.1f,F));};float dv=sst(99.1f,100.4f,F);
   switch(i){case HERO:return at(0,-10+dv*jj(F,.72f,60,81),575+dv*jj(F,.62f,38,82)+20*dv);case G1:{float k=sst(106.4f,107.8f,F)*(1-sst(108.9f,110.4f,F));return at(.10f-.05f*k,34+dv*jj(F,.70f,60,83)*(1-k)+k*215,592+dv*jj(F,.66f,34,84)+30*dv+k*150-560*sst(107.6f,110.1f,F)+560*sst(109.1f,110.6f,F));}
    case LD:return at(mix(1.5f,.34f,sst(102.6f,106.5f,F)),14+jj(F,.7f,54,85),mix(1150.f,612.f,sst(101.8f,105.2f,F))+jj(F,.6f,22,86));
    default:return at(8,0,3000);}}
 case QF:{ // over the rim, down past the vents, round the well
   static const Crv r{{108,110.2f,111.9f,113.4f,115,117.4f,119.5f,121,122},{11100,10350,9760,9330,8700,7850,7080,6500,6100}},y{{108,110.2f,111.9f,112.6f,113.4f,115,117.4f,119.5f,121,122},{1200,1200,1190,1130,900,430,-430,-1250,-1750,-2000}},sd{{108,112.6f,113.4f,115,117.4f,119.5f,121,122},{0,0,-20,-280,-1050,-1800,-2300,-2600}};
   auto at=[&](float lag,float s,float h){float f=F-lag;return rad(r(f),sd(f)+s,y(f)+h);};float w=sst(112.6f,114.f,F);
   if(i==HERO)return at(0,w*jj(F,.62f,70,91),w*jj(F,.55f,40,92));if(i==LD)return at(mix(.62f,.27f,sst(113,117.5f,F)),7+w*jj(F-.14f,.62f,66,91),10+w*jj(F-.12f,.55f,38,92));if(i==G1)return rad(r(F)+300,260+300*max(0.f,F-110.f),1500+260*max(0.f,F-110.f));return rad(18000,0,4000);}
 case QK:{ // in the gun's frame: along the left side of the barrel, under a lesser barrel, and in through the gap in the second sleeve
   static const Crv s{{118,120.5f,123,125},{1500,2550,3560,4350}},an{{118,120.5f,121.5f,122.3f,123,125},{.62f,.29f,.15f,.05f,.0f,.0f}},rr{{118,120.5f,121.5f,122.3f,123,124,125},{4300,3920,3640,3180,2620,2000,1700}};
   auto at=[&](float lag,float o){float f=F-lag,q=PI-an(f)+o,R=rr(f);return V(cosf(q)*R,sinf(q)*R,s(f));};
   if(i==HERO)return at(0,.006f*jj(F,.9f,1,93));if(i==LD)return at(.27f,.006f+.008f*jj(F,.8f,1,94));return V(0,0,-30000);}
 case QG:{ // inside the barrel, in the gun's frame: x right, y up, z toward the muzzle; fly close to the wall between two rails
   auto at=[&](float s,float a,float r){return V(cosf(a)*r,sinf(a)*r,s);};static const Crv sp{{121,123,126.6f,128.2f,131.4f,134},{800,1500,4550,6000,10250,13400}};
   if(i==HERO)return at(sp(F),-1.45f+.045f*jj(F,.6f,1,95),1262+jj(F,.7f,22,96));if(i==LD)return at(sp(F-.32f),-1.45f+.045f*jj(F-.15f,.6f,1,95)+.018f,1250+jj(F,.8f,20,97));return V(0,0,-30000);}
 case QH:{auto at=[&](float s,float a,float r){return V(cosf(a)*r,sinf(a)*r,s);};
   if(i==HERO){float s=9700+860*(F-131.4f);float k=sst(134.0f,137.0f,F);return at(s,-1.45f,1250)+V(jj(F,.6f,40,101),jj(F,.55f,40,102)+90*k,0);}
   if(i==LD)return at(9450+800*(F-131.4f),-1.43f,mix(1240.f,1000.f,sst(131.4f,132.3f,F)));return V(0,0,-30000);}
 default:return V();}}
inline Map3 seqMap(int q){if(q==QG||q==QH||q==QK)return{1,{gCO,gCM}};return{0,{}};}
static const Sim&simOf(int q,int i){static Sim T[NQ][NS];static bool ok[NQ]={};if(!ok[q]){
#pragma omp critical(acttable)
  if(!ok[q]){float a=1e9,b=0;for(auto&s:SHD)if(s.seq==q){a=min(a,s.a);b=max(b,s.b);}for(int i2=0;i2<NS;i2++)T[q][i2]=simulate([&](float F){return route2(q,i2,F);},a,b,seqMap(q),i2<=G2?290:270,q==QBK?(i2==HERO?330.f:130.f):130.f,i2+q*11);ok[q]=true;}}
  return T[q][i];}
// ---- the last scenes are in open space, so they are laid out directly
inline Pose freePose(int q,int i,float F);
inline Pose actPose(int i,float t){float F=FT(t);int k=curS(F),q=SHD[k].seq;if(q==QI||q==QJ)return freePose(q,i,F);const Sim&S=simOf(q,i);Pose o;o.p=smq(S.W,S.a,F);o.vel=(smq(S.W,S.a,F+.012f)-smq(S.W,S.a,F-.012f))/.024f;V f=nrm(smq(S.F,S.a,F)),u=smq(S.U,S.a,F);
  if(q==QBK&&i==HERO){float p=.62f*sst(78.12f,78.5f,F)*(1-sst(79.0f,79.7f,F));V r0=nrm(cross(u,f));M3 R=rotAxis(r0,-p);f=nrm(R*f);u=R*u;}
  if(q==QB3&&i==G2){float w=max(0.f,F-68.72f);M3 R=rotAxis(f,2.2f*w*w);u=R*u;}
  if(q==QD1&&i==G1){float w=.55f*sinf((F-96.5f)*7.5f)*sst(96.5f,96.8f,F)*(1-sst(97.9f,98.3f,F));u=rotAxis(f,w)*u;} // he rocks his wings
  V r=nrm(cross(u,f));o.m={r,cross(f,r),f};return o;}
inline float actTh(int i,float t){float F=FT(t);int q=SHD[curS(F)].seq;if(q==QI||q==QJ)return 1;const Sim&S=simOf(q,i);float th=smf(S.TH,(F-S.a)+FT0);if(q==QBK&&i==HERO)th*=1-.96f*sst(78.05f,78.2f,F)*(1-sst(79.25f,79.5f,F)),th+=.9f*sst(79.4f,79.6f,F)*(1-sst(80.6f,81.6f,F));return th;}
inline float brakeF(float t){if(!actOn(t))return 0;float F=FT(t);return SHD[curS(F)].seq==QBK?sst(78.08f,78.2f,F)*(1-sst(79.15f,79.4f,F)):0;}
inline bool actHide(int i,float t){float F=FT(t);int k=curS(F),q=SHD[k].seq;if(F>=killF(q,i))return true;
  switch(q){case QA:return i==LD;case QB1:return i==E1||i==LD;case QB2:return i==E1||i==LD||i==G1;case QB3:return i==E1||i==E2||i==LD||i==HERO||i==E4||i==E5;case QB4:return i!=E3&&i!=G1;case QBK:return i!=HERO&&i!=E4&&i!=E5;
   case QD0:case QD1:return i!=HERO&&i!=G1;case QE:return i!=HERO&&i!=G1&&!(i==LD&&F>101.5f);case QF:return i!=HERO&&i!=LD&&!(i==G1&&F<113);case QG:case QH:return i!=HERO&&i!=LD;case QI:return i!=HERO&&i!=G1;default:return i!=HERO&&i!=G1;}}

inline float MUZQ(){return 10800;}
const float FHIT=129.83f,FCON=133.02f; // the arm is hit; the core touches the ring
inline V coreL(float F){float s=max(0.f,F-FHIT-.35f);V p(0,0,MUZQ());float T=FCON-FHIT-.35f;float q=min(s/T,1.f);return p+V(700*q*q*.62f+90*sinf(q*5)*q,-1000*q*q*q*.80f+60*sinf(q*7)*q,-420*q*q);}
inline V coreP(float F){return gCO+gCM*coreL(F);}
// ---- turrets on the plates round the pit: guns longer than a street, they turn after whatever flies
struct Tur{float r,side,s;};
static const Tur TUR[]={{14950,-300,1.f},{14060,330,1.05f},{13450,-400,1.1f},{11790,250,1.f},{12420,-390,1.05f},{11900,-640,1.1f},{15250,560,1.f},{13720,820,1.1f},{14500,-900,1.1f},{12900,-1050,1.15f},{12150,1150,1.15f},{16100,-420,1.f}};
const int NTUR=12;static float gTH[NTUR];const float TURD=108.58f;const int TURX=3; // this one is taken out by the wingman
inline Fr turBase(int k){const Tur&T=TUR[k];Fr f=chart(rad(T.r,T.side,gTH[k]));return f;}
inline V turAim(int k,float t){float F=FT(t);Fr f=turBase(k);V piv=f.o+f.m.y*(150*TUR[k].s);float lg=.30f+.10f*h01(k,5,5);int q=F<98.95f?QD0:QE;const Sim&S=simOf(q==QD0?(F<94.6f?QD0:QD1):QE,k%3==1?G1:HERO);V tg=smq(S.W,S.a,F-lg);V d=nrm(tg-piv);
  float wake=q==QD0?sst(91.6f+.25f*(k%4),93.9f+.3f*(k%3),F):1;V rest=nrm(f.m.x*cosf(k*2.1f)+f.m.z*sinf(k*2.1f)+f.m.y*.10f);d=nrm(mix(rest,d,wake));if(wake>0&&wake<1&&dot(rest,d)<-.9f)d=nrm(d+f.m.x*.2f);float el=dot(d,f.m.y);if(el<.02f)d=nrm(d+f.m.y*(.02f-el));return d;}
inline M3 turM(int k,float t){Fr f=turBase(k);V d=turAim(k,t);V r=nrm(cross(f.m.y,d));return{r,cross(d,r),d};}
inline V turTip(int k,int b,float t){Fr f=turBase(k);M3 m=turM(k,t);float s=TUR[k].s;return f.o+f.m.y*(150*s)+m*V((b?1:-1)*34*s,0,330*s);}
// ---- open space
V aimDir();
inline Bas outBas(){static Bas b;static bool ok=false;if(!ok){Bas q=farBas();b=q;ok=true;}return b;}
inline V homeP(){return cam0()+nrm(cam0()-PC)*2500.f;}
inline Pose freePose(int q,int i,float F){Pose o;if(q==QI){Bas B=farBas();float s=145.45f+(i==G1?.42f:0)-F;V p=cam0()+B.x*((i==G1?13.f:-6.5f)+5*sinf(F*1.1f+i))+B.y*((i==G1?5.f:-3.4f)+3*sinf(F*.9f+i*2))+B.z*(340.f*s);V f=nrm(B.z*-1.f+B.x*(.02f*cosf(F*1.1f+i))),u=nrm(B.y+B.x*(.25f*sinf(F*1.3f+i*2)));V r=nrm(cross(u,f));o.p=p;o.m={r,cross(f,r),f};o.vel=f*340.f;return o;}
  V A=aimDir(),X=nrm(cross(V(0,1,0),A)),U=cross(A,X);float s=F-147.4f;V p=homeP()+A*(15.f*s+4.5f*s*s)+(i==G1?X*(17.f+1.4f*sinf(F*.9f))+U*(2.6f+.9f*sinf(F*.8f+1))-A*13.f:X*(-6.f+.8f*sinf(F*.7f))+U*(-1.2f+.7f*sinf(F*.75f)));float rl=(i==G1?-.10f:.07f)+.05f*sinf(F*.8f+i)+(i==HERO?.9f*sst(149.0f,150.6f,F)*0:0);V f=nrm(A+X*.02f*cosf(F+i)),u0=U*cosf(rl)+X*sinf(rl);V r=nrm(cross(u0,f));o.p=p;o.m={r,cross(f,r),f};o.vel=A*300.f;return o;}
// ---- cameras
inline V aP(int i,float F){return actPose(i,F-5.3f).p;}
inline V aS(int i,float F,float w){V s;for(int k=-4;k<=4;k++)s+=aP(i,F+w*k/4.f);return s/9.f;}
struct AF{V o,T,R,U;};
inline AF aF(int i,float F,float w=.22f){AF q;V a=aS(i,F-.10f,w),b=aS(i,F+.10f,w);q.o=(a+b)*.5f;q.T=nrm(b-a);V up=nrm(q.o-PC);if(SHD[curS(F)].loc==LBAR)up=gCM.y;if(fabsf(dot(up,q.T))>.9f)up=nrm(up+gCM.y*.5f);q.R=nrm(cross(up,q.T));q.U=cross(q.T,q.R);return q;}
inline V inF(const AF&q,float x,float y,float z){return q.o+q.R*x+q.U*y+q.T*z;}
inline Cam actCam(float t){float F=FT(t);int k=curS(F);const Shd&S=SHD[k];float u=(F-S.a)/(S.b-S.a),s=F-S.a;Cam c;c.fov=52;V p,d(0,0,1),up;float hh=1,shk=0;bool fixd=false;float roll=0;
 auto look=[&](V a){d=nrm(a-p);};auto P=[&](int i){return aP(i,F);};auto pass=[&](int i){float l=len(P(i)-p);shk+=1/(1+powf(l/22,2.f));};
 switch(k){
 case 0:{fixd=true;float Fp=47.05f;AF q=aF(HERO,Fp);p=inF(q,-15,-10,0)+q.T*(26*(F-Fp));V a=aP(HERO,F+.05f);V ah=inF(aF(HERO,Fp+1.3f),0,0,0);look(mix(a,ah,.0f));d=nrm(mix(d,nrm((P(E1)+P(E2))*.5f-p),.42f*sst(Fp+.12f,Fp+.7f,F)*(1-sst(48.3f,49.f,F))));c.fov=mix(58.f,46.f,sst(Fp,Fp+.9f,F));for(int i:{HERO,E1,E2,E3,G1,G2,E4})pass(i);break;}
 case 1:{AF q=aF(E1,F-.05f,.16f);p=inF(q,4.0f,6.4f,-22);look(P(HERO)*.6f+P(E1)*.4f+q.T*18.f);c.fov=54;break;}
 case 2:{AF q=aF(HERO,F,.26f);p=inF(q,mix(-11.f,9.f,u),mix(3.5f,7.0f,u),mix(27.f,33.f,u));look(P(HERO)*.60f+P(E1)*.40f);c.fov=mix(56.f,50.f,u);shk=.9f*expf(-max(F-56.05f,0.f)*4)*(F>56.05f);break;}
 case 3:{fixd=true;p=chart(V(CXX+92+9*s,-246+5*s,ZX+52-5*s)).o;V a=mix(P(HERO)*.7f+P(E2)*.3f,P(HERO)*.35f+P(E2)*.3f+P(E3)*.2f+P(G1)*.15f,sst(57.9f,58.7f,F));look(a);c.fov=mix(38.f,50.f,sst(57.0f,58.2f,F));for(int i:{HERO,E2,E3,G1,G2,E4,E5})pass(i);shk*=1.4f;break;}
 case 4:{AF q=aF(HERO,F-.02f,.30f);p=inF(q,mix(38.f,-18.f,sst(0,1,u)),mix(17.f,6.f,u),mix(52.f,40.f,u));look(P(HERO)*.45f+P(E2)*.30f+P(E3)*.25f);c.fov=58;break;}
 case 5:{AF q=aF(HERO,F-.035f,.17f);p=inF(q,mix(-7.5f,8.f,sst(.1f,.9f,u)),6.2f,-25);look(P(E2)*.52f+P(HERO)*.48f);c.fov=54;break;}
 case 6:{fixd=F>65.88f;float Fq=66.62f,xq=max(0.f,F-Fq);AF q=aF(HERO,Fq,.3f);q.o+=q.T*(265*xq*xq/(xq+.16f));AF e=aF(E2,F,.3f);V pf=inF(q,-9.5f,-6.5f,0);V pt=inF(e,9,5,46);float w=sst(65.55f,66.15f,F);p=mix(pt,pf,w);V a=mix(P(E2)*.6f+P(HERO)*.4f,P(HERO),sst(65.8f,66.05f,F));look(a);c.fov=mix(50.f,56.f,w);pass(HERO);shk+=1.1f*expf(-max(F-65.88f,0.f)*3.5f)*(F>65.88f);break;}
 case 7:{AF q=aF(G2,F-.03f,.28f);float w=sst(68.9f,70.4f,F);p=inF(q,mix(-19.f,-24.f,u),mix(5.f,9.f,u),mix(24.f,2.f,w));look(P(G2)*mix(.86f,.97f,w)+P(E3)*mix(.14f,.03f,w)-q.T*2.f);c.fov=52;shk=.8f*expf(-max(F-68.72f,0.f)*4)*(F>68.72f);break;}
 case 8:{AF q=aF(E3,F,.24f);float w=sst(71.95f,72.5f,F);p=inF(q,mix(-12.f,-8.f,u),mix(5.f,7.f,u),mix(30.f,38.f,u));V g=P(G1);look(mix(P(E3)*.55f+g*.45f,g,w));c.fov=56;shk=1.2f*expf(-max(F-71.95f,0.f)*3.5f)*(F>71.95f);pass(G1);break;}
 case 9:{AF q=aF(HERO,F,.26f);p=inF(q,mix(14.f,-10.f,u),mix(8.f,4.f,u),mix(30.f,26.f,u));look(P(HERO)*.74f+P(E4)*.15f+P(E5)*.11f);c.fov=55;break;}
 case 10:{AF q=aF(E5,F-.05f,.17f);p=inF(q,-7.f,6.8f,-21);look(P(HERO)*.55f+P(E4)*.25f+P(E5)*.2f+q.T*10.f);c.fov=mix(56.f,46.f,u);break;}
 case 11:{ // the camera stays with him: he stands on the brakes, the two behind him cannot, and rush past on both sides
   AF q=aF(HERO,F,.30f);p=inF(q,mix(7.5f,-3.5f,sst(.0f,1.f,u)),mix(2.2f,4.0f,u),mix(24.f,21.f,u));look(mix(P(HERO)*.85f+(P(E4)+P(E5))*.075f,P(HERO),sst(78.45f,78.7f,F)));c.fov=mix(52.f,60.f,sst(78.05f,78.6f,F));pass(E4);pass(E5);shk*=1.5f;break;}
 case 12:{AF q=aF(HERO,F-.04f,.18f);p=inF(q,mix(5.5f,3.f,u),mix(6.0f,7.2f,u),-25-3*u);V e4=actPose(E4,min(F,81.0f)-5.3f).p;look(p+nrm(P(HERO)+q.U*4.f-p)*60.f+(p+nrm(mix(e4,P(HERO)+q.T*160.f,sst(81.05f,81.7f,F))-p)*60.f-p));c.fov=mix(56.f,50.f,u);shk=.9f*expf(-max(F-81.02f,0.f)*3)*(F>81.02f);break;}
 case 13:{AF q=aF(F<83.36f?E5:HERO,F,.26f);float w=sst(83.36f,83.7f,F);AF e=aF(HERO,F,.26f);V a=inF(aF(E5,min(F,83.36f),.26f),mix(-10.f,9.f,u),mix(6.f,3.f,u),32)+q.T*(max(0.f,F-83.36f)*300);p=a;look(mix(P(E5)*.55f+P(HERO)*.45f,P(HERO),w));(void)e;c.fov=54;shk=1.5f*expf(-max(F-83.36f,0.f)*2.4f)*(F>83.36f);pass(HERO);break;}
 case 14:{p=chart(rad(23200-420*s,-3300+620*s,5900-330*s)).o;V g=gCO+gCM*V(0,0,3500);d=nrm(g-p);d=nrm(d+nrm(p-PC)*.02f);c.fov=mix(50.f,45.f,u);hh=.35f;break;}
 case 15:{p=gCO+gCM*V(mix(-6500.f,-5600.f,u),mix(6900.f,6300.f,u),mix(-6800.f,-4700.f,u));d=nrm(gCO+gCM*V(-300,900,9000)-p);d=nrm(mix(d,gCM.z,.42f));c.fov=58;hh=.3f;break;}
 case 16:{Fr f=turBase(1);V a=chart(rad(TUR[1].r-430,TUR[1].side+330-30*u,gTH[1]+95+16*u)).o;p=a;V piv=f.o+f.m.y*165.f;d=nrm(piv-p);d=nrm(d+nrm(p-PC)*.02f);c.fov=mix(52.f,46.f,u);hh=.5f;break;}
 case 17:{AF q=aF(HERO,F-.02f,.35f);p=inF(q,mix(-23.f,-16.f,u),mix(2.2f,4.6f,u),mix(25.f,16.f,u));look(P(HERO)*.66f+P(G1)*.34f-q.U*1.2f);c.fov=mix(52.f,48.f,u);hh=.7f;break;}
 case 18:{Fr f=turBase(0);p=chart(rad(TUR[0].r-300,TUR[0].side-190,gTH[0]+255)).o;V a=P(HERO)*.7f+P(G1)*.3f;V piv=f.o+f.m.y*200.f;float w=sst(100.2f,101.8f,F);d=nrm(mix(nrm(piv-p)*.45f+nrm(a-p)*.55f,nrm(a-p),w));c.fov=mix(56.f,50.f,u);shk=.35f;break;}
 case 19:{AF q=aF(HERO,F-.05f,.24f);float w=sst(.35f,.8f,u);p=inF(q,mix(-14.f,12.f,sst(.1f,.8f,u)),mix(8.f,6.f,u),mix(-30.f,-26.f,u));V a=q.o+q.T*70.f;look(P(HERO)*.5f+a*.5f);(void)w;c.fov=60;shk=.12f;break;}
 case 20:{AF q=aF(G1,F-.05f,.22f);float w=sst(108.7f,109.7f,F);p=inF(q,mix(9.f,-12.f,u),mix(7.f,9.f,u),-27);Fr f=turBase(TURX);V tb=f.o+f.m.y*130.f;look(p+mix(nrm(P(G1)-p)*.60f+nrm(tb-p)*.40f,nrm(P(G1)-p),w));c.fov=54;shk=1.0f*expf(-max(F-TURD,0.f)*2.6f)*(F>TURD);break;}
 case 21:{fixd=true;float Fp=111.12f;AF q=aF(HERO,Fp,.3f);p=inF(q,-17,-7,0);AF n=aF(HERO,F,.25f);look(n.o);d=nrm(mix(d,nrm(P(LD)-p),.35f*sst(Fp+.15f,Fp+.6f,F)));c.fov=mix(60.f,48.f,sst(Fp,Fp+1.4f,F));pass(HERO);pass(LD);shk*=1.2f;break;}
 case 22:{AF q=aF(HERO,F-.05f,.25f);float w=sst(.35f,.95f,u);p=inF(q,mix(10.f,-25.f,w),mix(8.f,5.5f,w),mix(-28.f,2.f,w));look(p+mix(nrm(P(HERO)-p)*.6f+nrm(q.T)*.4f,nrm(P(HERO)-p)*.93f+nrm(P(LD)-p)*.07f,w));c.fov=mix(62.f,54.f,w);break;}
 case 23:{AF q=aF(HERO,F,.26f);p=inF(q,mix(12.f,-9.f,u),mix(5.f,8.f,u),mix(29.f,25.f,u));look(P(HERO)*.70f+P(LD)*.30f-q.U*1.5f);c.fov=54;break;}
 case 24:{AF q=aF(HERO,F-.05f,.25f);p=inF(q,mix(9.f,-4.f,u),mix(7.5f,7.f,u),-25);V g=gCO+gCM*V(-900,0,3900);look(p+nrm(P(HERO)+q.U*2.f-p)*.76f+nrm(g-p)*.24f);c.fov=64;break;}
 case 25:{AF q=aF(HERO,F-.04f,.25f);p=inF(q,mix(-7.f,5.f,u),mix(9.f,8.f,u),mix(-26.f,-24.f,u));V m=gCO+gCM*V(0,-250,MUZQ());look(P(HERO)*.42f+(p+nrm(m-p)*60.f)*.58f);c.fov=66;break;}
 case 26:{AF q=aF(HERO,F,.26f);p=inF(q,mix(-10.f,-4.f,u),mix(6.f,5.f,u),28);look(P(HERO)*.55f+P(LD)*.45f);c.fov=62;break;}
 case 27:{AF q=aF(HERO,F-.04f,.22f);p=inF(q,4.5f,6.0f,-21+2*u);V m=gCO+gCM*V(-520,0,MUZQ());look(P(HERO)*.38f+(p+nrm(m-p)*60.f)*.62f);c.fov=mix(58.f,46.f,u);break;}
 case 28:{p=gCO+gCM*V(-60+80*s,-900+40*s,MUZQ()-1500+120*s);V m=gCO+gCM*V(-700+330*sst(.4f,1.6f,s),-40,MUZQ());d=nrm(m-p);c.fov=54;hh=.6f;shk=1.3f*expf(-max(F-129.83f,0.f)*2.0f)*(F>129.83f);break;}
 case 29:{p=gCO+gCM*V(-880+20*s,-820+20*s,MUZQ()-1500-120*s);V cr=coreP(F);d=nrm(cr*.75f+(gCO+gCM*V(300,0,MUZQ()))*.25f-p);c.fov=62;hh=.7f;shk=(F>133.f?1.6f*expf(-(F-133.f)*1.6f):0)+.15f;break;}
 case 30:{fixd=true;float Fp=136.30f;AF q=aF(HERO,Fp,.3f);p=inF(q,-15,-7,0)+q.T*(F<Fp?60*(F-Fp):60*(F-Fp)+730*powf(F-Fp,2.f)/(F-Fp+.10f));V h=P(HERO);V m=gCO+gCM*V(0,-500,9800);float w=sst(Fp-.03f,Fp+.33f,F);d=nrm(mix(nrm(m-p)*.45f+nrm(h-p)*.55f,nrm(aS(HERO,F,.2f)-p),w));c.fov=mix(60.f,40.f,sst(Fp,Fp+1.2f,F));shk=.30f+1.1f*expf(-powf((F-Fp-.1f)/.35f,2.f));break;}
 case 31:case 32:{Bas B=farBas();p=cam0();d=nrm(nrm(PC-p)+B.x*-.006f+B.y*(k==31?0.f:.004f));up=B.y;c.fov=k==31?mix(30.f,27.f,u):mix(36.f,38.f,u);hh=.25f;if(k==32){for(int i:{HERO,G1}){float q=F-(145.45f+(i==G1?.42f:0));if(q>-.05f)shk+=(i==HERO?1.f:.6f)*expf(-max(q,0.f)*5)*sst(-.05f,.03f,q);}shk+=.5f*expf(-max(F-143.38f,0.f)*1.5f);}break;}
 default:{V A=aimDir(),X=nrm(cross(V(0,1,0),A)),U=cross(A,X);p=homeP()-A*(27.f-.6f*s)+X*(4.5f-.9f*s)+U*(4.6f+.25f*s);d=nrm(nrm(A)+U*(-.040f+.010f*s)+X*(.012f));up=U;c.fov=mix(40.f,38.f,u);hh=.4f;}
 }
 if(len(up)<.5f)up=(S.loc==LBAR||k==15||k==30)?gCM.y:nrm(p-PC);V r=nrm(cross(up,d)),y=cross(d,r);
 if(!fixd&&S.loc!=LSPC&&S.loc!=LEND&&k!=14&&k!=15&&k!=16&&k!=18&&k!=28&&k!=29){ // lean into the turn with the jet, a little
   int i=k==7?G2:k==20?G1:HERO;float h=.30f;if(k!=12&&k!=13&&k!=8){V ac=(aS(i,F+h,.12f)-aS(i,F,.12f)*2+aS(i,F-h,.12f))/(h*h);roll=.34f*tanhf(dot(ac,r)/160.f);}}
 if(roll){V y1=y*cosf(roll)+r*sinf(roll);y=y1;r=nrm(cross(y,d));}
 float T=F*1.f;d=nrm(d+(r*(.0040f*n1(T*1.1f,41)+.0018f*n1(T*4.1f,42)+.0008f*n1(T*11.f,46))+y*(.0036f*n1(T*1.0f,43)+.0018f*n1(T*4.6f,44)+.0008f*n1(T*12.f,47)))*hh+(r*(.0075f*n1(T*17,11)+.0045f*n1(T*27,12))+y*(.0085f*n1(T*18.5f,13)+.0045f*n1(T*29,14)))*shk);V u2=nrm(y+r*(.010f*n1(T*.9f,45)*hh+.010f*n1(T*15,15)*shk));
 c.p=p;c.look=p+d*100;c.up=u2;return c;}
