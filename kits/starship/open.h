#pragma once
// ================= the opening: the ship lines up its gun, three fighters come past the camera and dive on it =================
// t is story time; s is seconds of film
inline V heroC(float t){float s=t+TS;float k=sst(35.4f,37.4f,s);float zr=zR(s),z=k<=0?zr:mix(zr,ZT(t),k);float x=xR(z);if(z>-1200)x=mix(0.f,fx(z),sst(-1200,0,z));return V(x,yR(s),z);}
inline V heroB(float t){V s;float w=0,h=mix(.115f,.030f,sst(12.5f,17.f,t+TS));for(int k=-8;k<=8;k++){float q=1-k*k/81.f;s+=heroC(t+k*h)*q;w+=q;}return chart(s/w).o;}
struct OF{V o,T,R,U;float bank;};
inline OF oframe(float t){float h=.05f;V a=heroB(t-h),b=heroB(t),c=heroB(t+h);OF q;q.o=b;q.T=nrm(c-a);V up=nrm(b-PC);q.R=nrm(cross(up,q.T));q.U=cross(q.T,q.R);
  float H=.30f;V ac=(heroB(t+H)-b*2+heroB(t-H))/(H*H);q.bank=1.25f*tanhf(dot(ac,q.R)/260.f)*sst(12.5f,15.5f,t+TS);return q;}
// metres ahead of the camera along the dive
inline float aheadH(float t){static const Crv c{{0,4.6f,5.45f,5.95f,6.5f,7.6f,9.5f,13,17.f,21,26,31,33.6f,35.1f,36.3f,37.5f,38.5f,39.6f,41},{-900,-420,-95,34,120,165,128,92,74,66,66,66,62,38,4,-42,-46,-55,-70}};return c(t+TS);}
inline V formO(int i,float t){float n=1-sst(22.5f,24.5f,t);auto w=[&](float f,float A,int s){return A*n1(t*f+s*9.1f,s);};
  static const Crv e0{{4,5.9f,8,11,20},{1,1,.35f,0,0}},zl{{0,31,34.5f,36.6f,38.6f},{16,16,11,5,-46}},zr{{0,29.8f,32.8f,44},{-8,-8,-65,-65}},xl{{0,8,17,35,44},{-34,-30,-29,-34,-34}},xr{{0,8,17,33,44},{33,31,30,36,33}};float s1=t+TS,e=e0(s1);
  if(i==HERO)return V(w(.45f,5,21)*n+7*e,w(.5f,3,22)*n-5*e+0,0);
  if(i==G1)return V(xl(s1)+w(.42f,6,23)*n-9*e,9+w(.5f,4,24)*n+8*e,zl(s1)-70*e);
  return V(xr(s1)+w(.40f,6,25)*n+16*e,5+w(.47f,4,26)*n+3*e,zr(s1)-150*e);}
inline float rollO(int i,float t){static const Crv a{{0,6.1f,7.1f,8.5f,10,30},{0,0,-1.15f,-.35f,0,0}},b{{0,6.4f,7.4f,8.9f,10.4f,30},{0,0,-1.3f,-.3f,0,0}},c{{0,6.8f,7.8f,9.2f,10.6f,30},{0,0,1.2f,.3f,0,0}};t+=TS;return i==HERO?a(t):i==G1?b(t):c(t);}
inline Pose openPose(int i,float t){Pose fp;float k=i<=G2?sst(23.7f,25.2f,t):1;if(k>0){float tt=max(t,FT0+.05f);flyPose(i,tt,fp.p,fp.m,fp.vel);if(t<tt)fp.p=fp.p+fp.vel*(t-tt);}
  if(i>G2){ // the pursuers fall in from high behind
    auto off=[&](float s){float q=max(0.f,25.7f+.12f*(i-E1)-s);V up=nrm(fp.p-PC),bk=fp.m.z*-1.f;return up*(26*q*q)+bk*(30*q*q)+fp.m.x*((i&1?-7.f:9.f)*q*q);};
    V o=off(t),v=(off(t+.02f)-off(t-.02f))/.04f;fp.p+=o;fp.vel+=v;V f=nrm(fp.vel),u=fp.m.y,r=nrm(cross(u,f));fp.m={r,cross(f,r),f};return fp;}
  if(k>=1)return fp;OF q=oframe(t);auto at=[&](float s){OF z=oframe(s);V f=formO(i,s);return z.o+z.R*f.x+z.U*f.y+z.T*f.z;};Pose o;o.p=at(t);float h=.04f;V v=(at(t+h)-at(t-h))/(2*h);o.vel=v;
  V f0=formO(i,t),fa=(formO(i,t+.15f)-formO(i,t-.15f))/.3f,ac=(formO(i,t+.2f)-f0*2+formO(i,t-.2f))/.04f;V f=nrm(q.T+q.R*clp(fa.x/260,-.2f,.2f)+q.U*(clp(fa.y/260,-.2f,.2f)+.02f));float rl=q.bank+.9f*tanhf(ac.x/38)+rollO(i,t)+.05f*n1(t*1.7f,i*3+60);
  V r=nrm(cross(q.U,f)),u=cross(f,r);o.m={r*cosf(rl)-u*sinf(rl),u*cosf(rl)+r*sinf(rl),f};
  if(k>0){o.p=mix(o.p,fp.p,k);o.vel=mix(o.vel,fp.vel,k);V z=nrm(mix(o.m.z,fp.m.z,k)),y=nrm(mix(o.m.y,fp.m.y,k)),x=nrm(cross(y,z));o.m={x,cross(z,x),z};}return o;}
inline Cam openCam(float t){OF q=oframe(t);float w=t+TS,s=aheadH(t);Cam c;float az=sst(33.2f,35.8f,w);
  static const Crv sx{{0,15,17,18.6f,20.6f,22.6f,24.4f,26.0f,27.6f,29.2f,31,33.2f,44},{-6,-6,-15,13,-12,15,-8,-20,19,8,-7,-6,-6}},sy{{0,16,18.6f,20.8f,22.6f,24.2f,26.2f,28.f,30,32,44},{11,11,7,12,2,8,1,7,12,11,11}};
  V p=q.o-q.T*s+q.U*mix(sy(w),3.5f,az)+q.R*mix(sx(w),40.f,az);c.p=p;
  V pc=nrm(PC-p),bp=aimDir();
  // wide: the whole ship on the left, its target on the right, the gun between them
  V d0=nrm(pc*.57f+bp*.50f),r0=nrm(bp-d0*dot(bp,d0));V u0=nrm(cross(d0,r0));
  // dive: along the path, with the gun and the planet in the upper half
  V gun=nrm(canP(0,0,14000)-p),ah=nrm(oframe(t+1.6f).o-p);V hd=nrm(q.o+q.T*20.f-p),a2=nrm(oframe(t+.75f).o-p);V d1=nrm(mix(ah,gun,.52f)*1.f+bp*.24f);
  static const Crv gw{{0,12,15.5f,18,20,25,29.5f,31.5f,33.5f,44},{.60f,.60f,.50f,.30f,.17f,.15f,.18f,.40f,.30f,.30f}},pw{{0,13,18,20,29,31,44},{0,0,.30f,.42f,.42f,.12f,0}};
  V d2=nrm(mix(nrm(mix(hd,a2,pw(w))),gun,gw(w)));d1=nrm(mix(d1,d2,sst(10.5f,14.f,w)));V u1=nrm(p-PC);u1=nrm(u1-d1*dot(u1,d1));{V r1=cross(u1,d1);float b=q.bank*.38f;u1=nrm(u1*cosf(b)+r1*sinf(b));}
  float k=sst(5.2f,10.8f,w);V d=nrm(mix(d0,d1,k)),u=nrm(mix(u0,u1,sst(5.8f,11.5f,w)));
  // side: swing round the leader to look back at what is behind him
  float k2=sst(32.8f,35.0f,w);if(k2>0){Pose h=openPose(HERO,t);V dh=nrm(h.p-p);d=nrm(mix(d,dh,k2));u=nrm(mix(u,nrm(p-PC),k2));}
  static const Crv fv{{0,5.5f,9,13,17,19.5f,29,32,35.2f,44},{71,71,70,66,62,64,64,58,52,52}};c.fov=fv(w);float k3=sst(37.6f,38.9f,w);
  if(k3>0){Cam f=flyCam(max(t,FT0+.05f));c.p=mix(c.p,f.p,k3);d=nrm(mix(d,nrm(f.look-f.p),k3));u=nrm(mix(u,f.up,k3));c.fov=mix(c.fov,f.fov,k3);}
  {V r=nrm(cross(u,d)),y=cross(d,r);float a=(1-k3)*mix(.35f,1.f,sst(5,8,w))*(1+.7f*sst(18,21,w)*(1-sst(30,32,w)));d=nrm(d+(r*(.0040f*n1(t*1.1f,41)+.0016f*n1(t*4.1f,42)+.0008f*n1(t*11.f,46))+y*(.0036f*n1(t*1.0f,43)+.0016f*n1(t*4.6f,44)+.0008f*n1(t*12.f,47)))*a);u=nrm(y+r*(.010f*n1(t*.9f,45)*a));}
  c.look=c.p+d*100;c.up=u;return c;}
