#pragma once
// ================= the opening: the ship lines up its gun, three fighters come past the camera and dive on it =================
const float OH=60;
// height of the dive above the skimming height: falls by an even share every second, slowly at first
inline float fallH(float t){static vector<float>T;static bool ok=false;if(!ok){
#pragma omp critical(openfall)
  if(!ok){static const Crv r{{-1,3,5,6.5f,8,10,12,16,20,30},{.012f,.028f,.12f,.36f,.47f,.46f,.38f,.345f,.35f,.35f}};vector<float>q(int(30*OH));int k0=int(12*OH);q[k0]=logf(7000);for(int k=k0+1;k<(int)q.size();k++)q[k]=q[k-1]-r(k/OH)/OH;for(int k=k0-1;k>=0;k--)q[k]=q[k+1]+r(k/OH)/OH;T=q;ok=true;}}
  float f=clp(t*OH,1,T.size()-3);int n=f;float u=f-n;float p=T[n-1],b=T[n],c=T[n+1],d=T[n+2];return expf(b+(c-p)*(.5f*u)+(p*2-b*5+c*4-d)*(.5f*u*u)+(b*3-p-c*3+d)*(.5f*u*u*u));}
inline V heroC(float t){float f=fallH(t),k=1-sst(20.f,26.4f,t);float g=f*k;float ext=52000*(1-expf(-3.6f*g/52000));float tz=t>=17.5f?t:17.5f-1.5f*(1-expf(-(17.5f-t)/1.5f));float z=ZT(tz)-ext;
  static const Crv xc{{0,11,13.f,15.4f,18.0f,20.4f,22.6f,27},{0,0,-160,-560,300,30,0,0}};float x=-9000*powf(clp(f/110000),.75f)*(1-sst(13,18,t))+xc(t);return V(fx(z)+x,57+g,z);}
inline V heroB(float t){V s;float w=0;for(int k=-4;k<=4;k++){float q=1-k*k/25.f;s+=heroC(t+k*.06f)*q;w+=q;}return chart(s/w).o;}
struct OF{V o,T,R,U;float bank;};
inline OF oframe(float t){float h=.05f;V a=heroB(t-h),b=heroB(t),c=heroB(t+h);OF q;q.o=b;q.T=nrm(c-a);V up=nrm(b-PC);q.R=nrm(cross(up,q.T));q.U=cross(q.T,q.R);
  float H=.30f;V ac=(heroB(t+H)-b*2+heroB(t-H))/(H*H);q.bank=1.0f*tanhf(dot(ac,q.R)/330.f)*sst(10,13,t);return q;}
// metres ahead of the camera along the dive
inline float aheadH(float t){static const Crv c{{0,4.6f,5.45f,5.95f,6.5f,7.6f,9.5f,13,17.5f,19.6f,21.1f,22.3f,23.5f,24.5f,25.6f,27},{-900,-420,-95,34,120,165,128,86,70,62,38,4,-42,-46,-55,-70}};return c(t);}
inline V formO(int i,float t){float n=1-sst(22.5f,24.5f,t);auto w=[&](float f,float A,int s){return A*n1(t*f+s*9.1f,s);};
  static const Crv e0{{4,5.9f,8,11,20},{1,1,.35f,0,0}},zl{{0,17,20.5f,22.6f,24.6f},{16,16,11,5,-46}},zr{{0,15.8f,18.8f,30},{-8,-8,-65,-65}},xl{{0,8,16,21,30},{-34,-30,-29,-34,-34}},xr{{0,8,16,19,30},{33,31,30,36,33}};float e=e0(t);
  if(i==HERO)return V(w(.45f,5,21)*n+7*e,w(.5f,3,22)*n-5*e+0,0);
  if(i==G1)return V(xl(t)+w(.42f,6,23)*n-9*e,9+w(.5f,4,24)*n+8*e,zl(t)-70*e);
  return V(xr(t)+w(.40f,6,25)*n+16*e,5+w(.47f,4,26)*n+3*e,zr(t)-150*e);}
inline float rollO(int i,float t){static const Crv a{{0,6.1f,7.1f,8.5f,10,30},{0,0,-1.15f,-.35f,0,0}},b{{0,6.4f,7.4f,8.9f,10.4f,30},{0,0,-1.3f,-.3f,0,0}},c{{0,6.8f,7.8f,9.2f,10.6f,30},{0,0,1.2f,.3f,0,0}};return i==HERO?a(t):i==G1?b(t):c(t);}
inline Pose openPose(int i,float t){Pose fp;float k=i<=G2?sst(23.7f,25.2f,t):1;if(k>0){float tt=max(t,FT0+.05f);flyPose(i,tt,fp.p,fp.m,fp.vel);if(t<tt)fp.p=fp.p+fp.vel*(t-tt);}
  if(i>G2){ // the pursuers fall in from high behind
    auto off=[&](float s){float q=max(0.f,25.7f+.12f*(i-E1)-s);V up=nrm(fp.p-PC),bk=fp.m.z*-1.f;return up*(26*q*q)+bk*(30*q*q)+fp.m.x*((i&1?-7.f:9.f)*q*q);};
    V o=off(t),v=(off(t+.02f)-off(t-.02f))/.04f;fp.p+=o;fp.vel+=v;V f=nrm(fp.vel),u=fp.m.y,r=nrm(cross(u,f));fp.m={r,cross(f,r),f};return fp;}
  if(k>=1)return fp;OF q=oframe(t);auto at=[&](float s){OF z=oframe(s);V f=formO(i,s);return z.o+z.R*f.x+z.U*f.y+z.T*f.z;};Pose o;o.p=at(t);float h=.04f;V v=(at(t+h)-at(t-h))/(2*h);o.vel=v;
  V f0=formO(i,t),fa=(formO(i,t+.15f)-formO(i,t-.15f))/.3f,ac=(formO(i,t+.2f)-f0*2+formO(i,t-.2f))/.04f;V f=nrm(q.T+q.R*clp(fa.x/260,-.2f,.2f)+q.U*(clp(fa.y/260,-.2f,.2f)+.02f));float rl=q.bank+.9f*tanhf(ac.x/38)+rollO(i,t)+.05f*n1(t*1.7f,i*3+60);
  V r=nrm(cross(q.U,f)),u=cross(f,r);o.m={r*cosf(rl)-u*sinf(rl),u*cosf(rl)+r*sinf(rl),f};
  if(k>0){o.p=mix(o.p,fp.p,k);o.vel=mix(o.vel,fp.vel,k);V z=nrm(mix(o.m.z,fp.m.z,k)),y=nrm(mix(o.m.y,fp.m.y,k)),x=nrm(cross(y,z));o.m={x,cross(z,x),z};}return o;}
inline Cam openCam(float t){OF q=oframe(t);float s=aheadH(t);Cam c;float az=sst(19.2f,21.8f,t);
  V p=q.o-q.T*s+q.U*mix(11.f,3.5f,az)+q.R*mix(-6.f,40.f,az);c.p=p;
  V pc=nrm(PC-p),bp=aimDir();
  // wide: the whole ship on the left, its target on the right, the gun between them
  V d0=nrm(pc*.57f+bp*.50f),r0=nrm(bp-d0*dot(bp,d0));V u0=nrm(cross(d0,r0));if(dot(u0,q.R)<0&&false)u0=-u0;
  // dive: along the path, with the gun and the planet in the upper half
  V gun=nrm(canP(0,0,14000)-p),ah=nrm(oframe(t+1.6f).o-p);V hd=nrm(q.o+q.T*20.f-p);V d1=nrm(mix(ah,gun,.50f)*1.f+bp*.10f);d1=nrm(mix(d1,nrm(mix(hd,gun,mix(.46f,.30f,sst(16,19.5f,t)))),sst(10.5f,14.f,t)));V u1=nrm(p-PC);u1=nrm(u1-d1*dot(u1,d1));{V r1=cross(u1,d1);float b=q.bank*.24f;u1=nrm(u1*cosf(b)+r1*sinf(b));}
  float k=sst(5.2f,10.8f,t);V d=nrm(mix(d0,d1,k)),u=nrm(mix(u0,u1,sst(5.8f,11.5f,t)));
  // side: swing round the leader to look back at what is behind him
  float k2=sst(18.8f,21.0f,t);if(k2>0){Pose h=openPose(HERO,t);V dh=nrm(h.p-p);d=nrm(mix(d,dh,k2));u=nrm(mix(u,nrm(p-PC),k2));}
  c.fov=mix(mix(71,61,sst(5.5f,11.f,t)),52,sst(17.f,21.f,t));float k3=sst(23.6f,24.9f,t);
  if(k3>0){Cam f=flyCam(max(t,FT0+.05f));c.p=mix(c.p,f.p,k3);d=nrm(mix(d,nrm(f.look-f.p),k3));u=nrm(mix(u,f.up,k3));c.fov=mix(c.fov,f.fov,k3);}
  {V r=nrm(cross(u,d)),y=cross(d,r);float a=(1-k3)*mix(.35f,1.f,sst(5,8,t));d=nrm(d+(r*(.0040f*n1(t*1.1f,41)+.0016f*n1(t*4.1f,42))+y*(.0036f*n1(t*1.0f,43)+.0016f*n1(t*4.6f,44)))*a);u=nrm(y+r*(.010f*n1(t*.9f,45)*a));}
  c.look=c.p+d*100;c.up=u;return c;}
