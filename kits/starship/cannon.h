#pragma once
// ================= the planet cannon: seven giant rings on six rails, sunk into the starship and aimed at the blue planet =================
const int NRING=7;const float RS0=900,RSD=1650,RIN=1380,ROUT=1960,COREr=360;const float MUZ=RS0+RSD*(NRING-1);
const float AEL=.60f;inline V aimDir(){Fr f=chart(WPN);return nrm(f.m.z*cosf(AEL)+f.m.y*sinf(AEL)+f.m.x*.17f);}
struct CanF{V o;M3 m;};
inline CanF canF(){static CanF c;static bool ok=false;if(!ok){Fr f=chart(WPN);V A=aimDir(),X=nrm(cross(f.m.y,A));c.m={X,cross(A,X),A};c.o=f.o+f.m.y*600.f;ok=true;}return c;}
inline V canP(float x,float y,float s){CanF c=canF();return c.o+c.m*V(x,y,s);}
static float gCHG=-1; // how many rings are lit, 0..7
inline float rings(float t){static const Crv Q{{-14,41,79,82.85f,82.95f,83.65f,83.75f,84.45f,84.55f,95,117.75f,121.25f,121.3f,121.40f,122.87f,122.97f},{.6f,1.3f,2,2,3,3,4,4,5,5,5,5,5,6,6,7}};return gCHG>=0?gCHG:Q(t);}
const float PPER=1.30f; // seconds between two surges of power
inline float surge(float t,float lag){float s=t>78.5f?(t+5.3f-84.59f)/.80f-lag:(t+14)/PPER-lag;s-=floorf(s);return (s<.06f?s/.06f:expf(-(s-.06f)*5.5f));}
inline float surgeAmp(float t){float s=t+14;return mix(.30f,1.f,sst(.5f,8,s))*mix(mix(1.f,.45f,sst(13,18,s)),.95f,sst(78.5f,79.5f,t));}
inline float ringQ(int i,float t){float a=clp(rings(t)-i);return clp(max(a*.75f,surge(t,i*.095f)*surgeAmp(t))+a*.25f*surge(t,i*.095f));}
inline float ringTurn(int i,float t){float s=max(0.f,t+14-.6f);float a=s<6?.040f*s*s:.040f*36+.48f*(s-6);return (i&1?-1:1)*a*(i==NRING-1?.6f:1.f);}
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
 for(auto&s:S)m.cyl({0,0,s.z0},{0,0,s.z1},s.r0,s.r1,N,V(s.c,s.c*.99f,s.c*.97f),s.k);
 for(int i=0;i<2600;i++){const St&s=S[1+g.i(9)];float a=g.r(0,2*PI),z=g.r(s.z0,s.z1),r=mix(s.r0,s.r1,(z-s.z0)/(s.z1-s.z0));float q=8+90*powf(g.u(),2.3f);V d=D(a),u(-d.y,d.x,0),c=d*(r+q*.12f)+V(0,0,z);V h(q*g.r(.25f,.9f),q*g.r(.4f,1.f),q*g.r(.4f,1.4f));V p[8];for(int k=0;k<8;k++){int x=(k&3)==1||(k&3)==2,y=(k&3)>=2;p[k]=c+d*(x?h.x:-h.x)+u*(y?h.y:-h.y)+V(0,0,k>=4?h.z:-h.z);}m.hexa(p,gray(g,.09f,.25f),g.u()<.35f?1:2,true);if(i%17==0)m.box(c+d*(h.x+2),{5,5,5},i%4?AMB*.8f:REDL,3,true);}
 for(int b=0;b<4;b++){float z=b==0?-2600:b==1?-1400:b==2?-260:-3600;for(int i=0;i<N;i++){float a=2*PI*(i+.5f)/N;V d=D(a),u(-d.y,d.x,0);float r=(b==3?1640:b==0?1840:b==1?1975:2100)+6;V p[8];for(int k=0;k<8;k++){int x=(k&3)==1||(k&3)==2,y=(k&3)>=2;p[k]=d*(r+(x?7:-7))+u*(y?50.f:-50.f)+V(0,0,z+(k>=4?46:-46));}m.hexa(p,V(1,1,1),3,true);}}}
// what carries it: made in ground coordinates (x right, y up, z forward) around WPN
inline void canMount(Mesh&m,const vector<V>&rc){Rng g(5);auto blk=[&](V c,V h,V c2,V h2,float a,float b){m.frusY(c,h,c2,h2,gray(g,a,b),1);};
 for(int s=-1;s<=1;s+=2){ // stepped halls on both sides of the breech
  for(int i=0;i<7;i++){float z=-4200+i*820.f,w=g.r(700,1250),h=g.r(700,1700)*(i==3?1.35f:1);V c(s*(2150+w),-60,z);blk(c,V(w,0,390),c+V(-s*120,h*.62f,0),V(w*.82f,0,360),.12f,.19f);blk(c+V(-s*120,h*.62f,0),V(w*.70f,0,310),c+V(-s*220,h,0),V(w*.52f,0,280),.13f,.20f);for(int b=1;b<6;b++){float k=b/6.f;float ww=mix(w,w*.82f,k);m.box(c+V(-s*120*k,h*.62f*k,0),{ww+9,10,mix(390,360,k)+9},V(.09f),2,true);}for(int k=0;k<150;k++){float q=10+70*powf(g.u(),2.2f);m.box(c+V(g.r(-.8f,.8f)*w*.9f-s*120,h*.62f+q*.3f,g.r(-330,330)),{q*g.r(.4f,1),q*g.r(.2f,.9f),q*g.r(.4f,1)},gray(g,.10f,.24f),g.u()<.5f?1:2);}}
  // A-frames under the first rings
  for(int r=0;r<4&&r<(int)rc.size();r++){V c=rc[r];for(int e=-1;e<=1;e+=2){V top=c+V(s*1980.f,-260,e*150.f),bot(c.x+s*(2700+r*420.f),-80,c.z+e*(520+r*170.f));bot.y-=(bot.x*bot.x+bot.z*bot.z)/(2*R0)-40;float w0=250+r*50,w1=110;{const int S=7+r*2;auto P=[&](float k,int q){float w=mix(w0,w1,k);return mix(bot,top,k)+V(((q&3)==1||(q&3)==2)?w:-w,0,(q&3)>=2?w:-w);};for(int q=0;q<4;q++)m.cyl(P(0,q),P(1,q),34,22,10,V(.15f),8);for(int k=0;k<S;k++){float k0=k/(float)S,k1=(k+1)/(float)S;for(int q=0;q<4;q++){m.cyl(P(k0,q),P(k1,(q+1)&3),12,12,6,V(.14f),8);m.cyl(P(k0,(q+1)&3),P(k1,q),12,12,6,V(.14f),8);m.cyl(P(k0,q),P(k0,(q+1)&3),16,16,6,V(.16f),8);}float w=mix(w0,w1,k0);if(k%2==1){V cc=mix(bot,top,k0);m.box(cc,{w*1.12f,40,w*1.12f},gray(g,.11f,.17f),1,true);m.box(cc+V(0,52,0),{w*.8f,14,w*.8f},V(.10f),2,true);for(int z=0;z<14;z++){float s=6+26*powf(g.u(),2);m.box(cc+V(g.r(-w,w),44+s*.5f,g.r(-w,w)),{s,s*g.r(.4f,1.2f),s},gray(g,.10f,.24f),2);}if(k%4==1)m.box(cc+V(w*1.13f,0,0),{3,4,w*.5f},AMB*.7f,3,true);}V core=mix(bot,top,(k0+k1)/2);m.box(core,{w*.34f,(top.y-bot.y)/S*.44f,w*.34f},gray(g,.10f,.16f),1,true);}m.box(bot+V(0,60,0),{w0*1.6f,120,w0*1.6f},gray(g,.12f,.17f),1,true);}}V a=c+V(s*1980.f,-200,0);m.box(a,{170,230,300},gray(g,.12f,.17f),2,true);
   for(int q=1;q<4;q++){float k=q/4.f;V A=mix(V(c.x+s*(2700+r*420.f),-80-(c.z*c.z)/(2*R0),c.z-(520+r*170.f)),c+V(s*1980.f,-260,-150),k),B=mix(V(c.x+s*(2700+r*420.f),-80-(c.z*c.z)/(2*R0),c.z+(520+r*170.f)),c+V(s*1980.f,-260,150),k);m.cyl(A,B,46,46,10,V(.14f),8);}}}
 // power lines feeding the breech from the city
 for(int i=0;i<26;i++){float a=PI*(.62f+.76f*(i+.5f)/26)+PI/2;V d(cosf(a),0,sinf(a));float L=g.r(5200,9000),r=g.r(40,95);V p0=d*2300.f+V(0,g.r(60,500),-1700),p1=d*L+V(0,-40,-1700);m.cyl(p0,p1,r,r,14,gray(g,.11f,.18f),8);for(int k=1;k<26;k++){V c=mix(p0,p1,k/26.f);m.cyl(c-d*14.f,c+d*14.f,r*1.2f,r*1.2f,14,V(.10f),8);}V l=V(0,r+4,0);m.cyl(p0+l,p1+l,7,7,6,V(1,1,1),3);}}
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
