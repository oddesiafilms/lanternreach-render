#pragma once
// ================= the target: a red desert world with spiral dust storms, a warm haze, a faint dust ring and one small moon =================
#include "bake.h"
static pb::Map PM;static V gSl;
static void loadPlanet(){V X=nrm(cross(BPd,V(0,1,0))),Y=cross(X,BPd);V ls=nrm(SUN0-BPd*.80f);gSl=V(dot(ls,X),dot(ls,Y),dot(ls,BPd));const int N=1800;FILE*f=fopen("planet.bin","rb");PM.N=N;if(f){PM.c.resize(size_t(N)*N);PM.a.resize(size_t(N)*N);bool ok=fread(PM.c.data(),sizeof(V),PM.c.size(),f)==PM.c.size()&&fread(PM.a.data(),4,PM.a.size(),f)==PM.a.size();fclose(f);if(ok)return;}PM=pb::bake(N,gSl);f=fopen("planet.bin","wb");if(f){fwrite(PM.c.data(),sizeof(V),PM.c.size(),f);fwrite(PM.a.data(),4,PM.a.size(),f);fclose(f);}}
static void planetCol(V d,float px,V&c){const V X=nrm(cross(BPd,V(0,1,0))),Y=cross(X,BPd);float cs=dot(d,BPd);if(cs<cosf(BPr*3.4f))return;float sB=sinf(BPr),u=dot(d,X)/sB,v=dot(d,Y)/sB,r2=u*u+v*v,r=sqrtf(r2);V sl=gSl;bool body=r<1;(void)px;
 if(r<PM.R*.99f){const int N=PM.N;float x=(u/PM.R*.5f+.5f)*N-.5f,y=(-v/PM.R*.5f+.5f)*N-.5f;int i=min(max(int(x),0),N-2),j=min(max(int(y),0),N-2);float a=clp(x-i),b=clp(y-j);size_t q=size_t(j)*N+i;V p=mix(mix(PM.c[q],PM.c[q+1],a),mix(PM.c[q+N],PM.c[q+N+1],a),b);float al=mix(mix(PM.a[q],PM.a[q+1],a),mix(PM.a[q+N],PM.a[q+N+1],a),b);c=c*(1-al)+p*.92f;}
 // ring of dust and grit, thin and broken, passing behind and in front
 {const V RN=nrm(V(.30f,.86f,.36f));float D=1/sB;V ro(0,0,-D),rd(dot(d,X),dot(d,Y),cs);float dn=dot(rd,RN);if(fabsf(dn)>1e-4f){float t=-dot(ro,RN)/dn;V P=ro+rd*t;float R=len(P);if(t>0&&R>1.45f&&R<2.7f){bool behind=body&&P.z>-sqrtf(max(0.f,1-r2));if(!behind){float b=fbm(V(R*7.f,2,1),4);float dens=sst(1.45f,1.60f,R)*(1-sst(2.2f,2.7f,R))*sst(.36f,.60f,b);float A=atan2f(dot(P,cross(RN,V(0,0,1))),P.z);dens*=.25f+1.1f*sst(.38f,.66f,fbm(V(cosf(A)*1.8f,sinf(A)*1.8f,R*1.5f),5));float gr=vn(V(P.x*90,P.y*90,P.z*90)),g2=vn(V(P.x*210,P.y*210,P.z*210));dens*=.35f+2.2f*powf(gr,5.f)*2.f+3.f*powf(g2,9.f);
    float pl=dot(P,sl);V cr=P-sl*pl;float shw=pl<0&&len(cr)<1?.06f:1.f;c+=V(.60,.43,.29)*(dens*.018f*shw);}}}}
 // moon
 {const V mc(1.62f,.66f,0);const float mr=.066f;float x=(u-mc.x)/mr,y=(v-mc.y)/mr,q=x*x+y*y;if(q<1){V n(x,y,-sqrtf(1-q));float ns=max(dot(n,sl),0.f);float t=fbm(n*3.f+V(2,5,1),6),cr=vn(n*6.f+V(3,3,1));c=V(.36,.30,.26)*((.45f+.9f*t)*(.8f+.3f*cr)*ns*1.5f)+V(.004,.003,.003);}}}
