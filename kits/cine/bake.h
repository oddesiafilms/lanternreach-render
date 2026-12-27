#pragma once
// ================= the desert planet, worked out once at high resolution: land, craters, canyons, wind-blown dust, thin air =================
#include "base.h"
namespace pb{
inline float gr(int x,int y,int z,float fx,float fy,float fz){uint32_t h=hsh(x,y,z)>>7&15;float u=h<8?fx:fy,v=h<4?fy:(h==12||h==14)?fx:fz;return((h&1)?-u:u)+((h&2)?-v:v);}
inline float pn(V p){int x=floorf(p.x),y=floorf(p.y),z=floorf(p.z);float fx=p.x-x,fy=p.y-y,fz=p.z-z;auto q=[](float t){return t*t*t*(t*(t*6-15)+10);};float u=q(fx),v=q(fy),w=q(fz);auto L=[](float a,float b,float t){return a+(b-a)*t;};
 return L(L(L(gr(x,y,z,fx,fy,fz),gr(x+1,y,z,fx-1,fy,fz),u),L(gr(x,y+1,z,fx,fy-1,fz),gr(x+1,y+1,z,fx-1,fy-1,fz),u),v),L(L(gr(x,y,z+1,fx,fy,fz-1),gr(x+1,y,z+1,fx-1,fy,fz-1),u),L(gr(x,y+1,z+1,fx,fy-1,fz-1),gr(x+1,y+1,z+1,fx-1,fy-1,fz-1),u),v),w);}
inline float fb(V p,int o,float g=.5f){float a=1,s=0;for(int i=0;i<o;i++){s+=a*pn(p);a*=g;p=V(p.y*2.03f+13.1f,p.z*2.03f+7.7f,p.x*2.03f+3.3f);}return s;} // about -1..1
inline float rdg(V p,int o){float a=.5f,s=0,w=1;for(int i=0;i<o;i++){float n=1-fabsf(pn(p)*1.6f);n=n*n*w;w=clp(n*1.8f);s+=a*n;a*=.52f;p=V(p.y*2.07f+5.1f,p.z*2.07f+1.7f,p.x*2.07f+9.3f);}return s;}
inline float crat(V p,float dens,int salt){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);float s=0;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)for(int k=-1;k<=1;k++){int x=X+i,y=Y+j,z=Z+k;if(h01(x,y,z*7+salt)>dens)continue;V c(x+h01(x,y,z+salt+1),y+h01(x,y,z+salt+2),z+h01(x,y,z+salt+3));float r=.12f+.30f*powf(h01(x,y,z+salt+4),2.2f);float d=len(p-c)/r;if(d>2.2f)continue;float bowl=d<1?(d*d-1)*.62f:0,rim=.34f*expf(-powf((d-1)/.17f,2.f))+.10f*expf(-(d-1)*2.4f)*(d>1);s+=(bowl+rim)*r*sst(2.2f,1.5f,d);}return s;}
struct Gnd{float h,basin,rock,can;};
inline Gnd land(V n,int o){V p=n*1.35f+V(11.3f,4.1f,7.9f);V w(fb(p*1.1f+V(1,5,2),4),fb(p*1.1f+V(7,2,9),4),fb(p*1.1f+V(3,8,4),4));V q=p+w*.20f;Gnd g;float big=fb(q*.95f,5),mid=rdg(q*2.3f+w*.3f,o);g.basin=sst(.10f,-.22f,big);float mt=sst(-.05f,.30f,big+.25f*fb(q*2.2f+V(4,4,4),3));
 // canyon lands: branching cuts along the zero lines of slow noise
 float cl=fabsf(fb(q*1.55f+V(21,3,8),4)+.35f*w.x),c2=fabsf(fb(q*4.1f+V(2,31,8),4));float cz=sst(.10f,.34f,fb(p*.8f+V(9,9,2),3)+.06f);g.can=cz*(expf(-powf(cl/.040f,2.f))*.42f+.12f*expf(-powf(c2/.030f,2.f))*sst(.20f,.02f,cl))*sst(.35f,.85f,mt);
 float h=big*.55f+mid*(.10f+.42f*mt)+fb(q*9.f,o-3)*.045f*(.4f+mt)-g.can*.20f;
 h+=(crat(p*3.4f,.55f,100)*.20f+crat(p*8.5f,.60f,200)*.085f+crat(p*21.f,.55f,300)*.034f)*(1-.65f*g.basin);
 // dune seas in the basins
 float du=sinf((q.x*.8f+q.y*1.3f+q.z*.5f)*210.f+fb(q*11.f,4)*9.f);h+=g.basin*(du*.5f+.5f)*.0030f*sst(-.2f,.3f,fb(q*6.f+V(3,3,3),3));g.h=h;g.rock=mt;return g;}
// winds
struct St{V c;float s,a;};inline const vector<St>&storms(){static vector<St>S{{nrm(V(.26f,.20f,-.92f)),.27f,1.0f},{nrm(V(-.42f,.46f,-.75f)),.15f,-.75f},{nrm(V(.20f,-.60f,-.74f)),.13f,.70f}};return S;}
inline float psi(V n){float s=.050f*fb(n*2.1f+V(5,1,8),4,.46f)+.030f*sinf(n.y*8.f+fb(n*1.6f,2)*2.f);return s;}
inline V wind(V n){const float e=.004f;float a=psi(n+V(e,0,0))-psi(n-V(e,0,0)),b=psi(n+V(0,e,0))-psi(n-V(0,e,0)),c=psi(n+V(0,0,e))-psi(n-V(0,0,e));return cross(n,V(a,b,c)/(2*e));}
struct Map{int N=0;float R=1.30f;vector<V>c;vector<float>a;};
inline V air(float ns,float mu){(void)mu;return V(expf(-.55f/(max(ns,0.f)+.06f)*.11f),expf(-1.15f/(max(ns,0.f)+.06f)*.11f),expf(-2.1f/(max(ns,0.f)+.06f)*.11f));}
static Map bake(int N,V sl){Map M;M.N=N;M.c.assign(size_t(N)*N,V());M.a.assign(size_t(N)*N,0);const float R=M.R,px=2*R/N;auto at=[&](int i){return ((i+.5f)/N*2-1)*R;};
 // where did the air at each spot come from
 const int K=N/2;vector<V>src(size_t(K)*K);vector<float>sp(size_t(K)*K);const float lim=1.0f;
#pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<K;j++)for(int i=0;i<K;i++){float u=((i+.5f)/K*2-1)*R,v=-((j+.5f)/K*2-1)*R,r=sqrtf(u*u+v*v);if(r>lim){float k=lim/r;u*=k;v*=k;}V n=nrm(V(u,v,-sqrtf(max(1e-4f,1-u*u-v*v))));V p=n;V w0=wind(n);for(int s=0;s<0;s++){V a=wind(p),b=wind(nrm(p-a*.030f));p=nrm(p-b*.060f);}src[size_t(j)*K+i]=p;sp[size_t(j)*K+i]=len(w0);}
 auto sam=[&](float x,float y){x=clp(x*.5f-.25f,0,K-1.01f);y=clp(y*.5f-.25f,0,K-1.01f);int i=x,j=y;float a=x-i,b=y-j;auto&S=src;size_t q=size_t(j)*K+i;return nrm(mix(mix(S[q],S[q+1],a),mix(S[q+K],S[q+K+1],a),b));};
 vector<float>D(size_t(N)*N,0);
#pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<N;j++)for(int i=0;i<N;i++){float u=at(i),v=-at(j),r=sqrtf(u*u+v*v);if(r>1.0f)continue;V n(u,v,-sqrtf(max(0.f,1-r*r)));V s=sam(i+.5f,j+.5f);float eye=0,arm=0;V sr=s;for(auto&t:storms()){float d=len(n-t.c)/t.s;if(d>4.5f)continue;float f=expf(-d*d*.16f);sr=rotAxis(t.c,t.a/fabsf(t.a)*(1.55f*logf(1/(d+.16f)+1.f))*f)*sr;float e=expf(-d*d*.34f)*(1-.85f*expf(-d*d*30));eye=max(eye,e*fabsf(t.a));arm=max(arm,f);}
   // thin veils over whole regions; banks of dust torn into fibres along the wind, open at their edges
   V ax=nrm(V(.35f,.90f,.25f));float al=dot(sr,ax);V st=sr+ax*(al*1.9f);V w1(fb(sr*2.2f+V(2,2,9),4),fb(sr*2.2f+V(8,1,4),4),fb(sr*2.2f+V(4,4,1),4));V q=st*2.0f+w1*.30f+V(3,7,1);float base=fb(n*1.25f+V(31,5,2),3)*.75f+eye*.70f-.34f;float b1=fb(q,9,.57f),b2=fb(st*8.f+w1*.8f+V(5,5,5),7,.60f);float d=base+b1*.80f+b2*.34f;d=max(0.f,d-.02f);D[size_t(j)*N+i]=.055f+.05f*clp(base+.5f)+.66f*(1-expf(-d*1.35f));}
 auto Dp=[&](float x,float y){x=clp(x,0,N-1.01f);y=clp(y,0,N-1.01f);int i=x,j=y;float a=x-i,b=y-j;size_t q=size_t(j)*N+i;return mix(mix(D[q],D[q+1],a),mix(D[q+N],D[q+N+1],a),b);};
 const float SH=.0058f;
#pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<N;j++)for(int i=0;i<N;i++){float u=at(i),v=-at(j),r2=u*u+v*v,r=sqrtf(r2);V c;float cov=0;size_t id=size_t(j)*N+i;
  if(r<1){float mu=sqrtf(1-r2);V n(u,v,-mu);float ns=dot(n,sl);cov=clp((1-r)/px+.5f);V T1=nrm(cross(fabsf(n.y)<.9f?V(0,1,0):V(1,0,0),n)),T2=cross(n,T1);const float e=px*1.1f;Gnd g=land(n,9);float hx=land(nrm(n+T1*e),9).h-g.h,hy=land(nrm(n+T2*e),9).h-g.h;const float A=.115f;V nn=nrm(n-(T1*hx+T2*hy)*(A/e));float nl=dot(nn,sl);
   // cast shadows where the sun is low
   float sh=1;if(ns>-.05f&&ns<.55f){V sd=sl-n*ns;float sl2=len(sd);V tg=sd/max(sl2,1e-4f);float tn=ns/max(sl2,1e-4f);for(int k=1;k<=11;k++){float d=e*1.3f*powf(1.5f,k);float hh=land(nrm(n+tg*d),6).h;float rise=(hh-g.h)*A-d*tn-.0008f;sh=min(sh,1-sst(0,.0028f+.0016f*k,rise));if(sh<=0)break;}}
   V p=n*1.35f+V(11.3f,4.1f,7.9f);float v1=fb(p*2.2f+V(3,3,8),7),v2=fb(p*7.f+V(1,9,5),6),v3=fb(p*33.f,5,.6f);
   V sand(.375f,.122f,.056f),ochre(.345f,.094f,.037f),red(.285f,.060f,.024f),rust(.170f,.040f,.020f),rock(.074f,.031f,.026f),pale(.430f,.215f,.130f);
   V a=mix(red,ochre,sst(-.10f,.42f,v1));a=mix(a,sand,g.basin*.75f*sst(-.4f,.2f,v2));a=mix(a,rust,g.rock*sst(-.3f,.35f,v2+.3f*v1)*.8f);float slope=1-dot(nn,n);a=mix(a,rock,clp(slope*9.f)*.55f+g.can*.22f);a=mix(a,rock*1.25f,sst(.10f,.34f,fb(p*1.25f+V(41,2,3),7))*.62f);a=mix(a,pale,sst(.20f,.55f,v1*.6f+v2*.6f-.2f*g.rock)*.30f);a=a*(1+.34f*v2+.38f*v3);
   V sun=air(ns,mu);float amb=.020f*sst(-.22f,.25f,ns);V k=a*(sun*(max(nl,0.f)*sh*sst(-.03f,.05f,ns)*2.45f)+V(1.0f,.62f,.42f)*amb*1.6f);
   // dust in the air above it: shaded by itself, and shading the ground
   V s2(dot(sl,V(1,0,0)),-dot(sl,V(0,1,0)),0);float s2l=len(s2);float fi=i,fj=j;float dn=D[id];float up=0,gs=0;for(int q=1;q<=6;q++){float st=q*q*1.1f*N/2400.f*2;up+=max(0.f,Dp(fi+s2.x*st,fj+s2.y*st)-dn*.55f)*(1.f/q);gs+=Dp(fi+s2.x*st*2.2f,fj+s2.y*st*2.2f)*(q==2||q==3?.5f:0);}(void)s2l;
   k=k*(1-.50f*clp(gs)*sst(0,.25f,ns));
   float lit=max(ns*.92f+.08f*sst(-.1f,.2f,ns),0.f);float self=expf(-up*1.55f);V dc=mix(V(.400f,.180f,.095f),V(.600f,.375f,.245f),clp(dn*1.15f));V du=dc*(sun*(lit*(.34f+.80f*self)*2.15f)+V(1.f,.62f,.42f)*amb*1.4f);
   float op=1-expf(-dn*1.75f/(.35f+.65f*mu));k=mix(k,du,clp(op*.88f));
   c=k;}
  // thin dusty air, integrated along the line of sight
  {V ac;V tr(1);float zmax=1.050f;if(r<zmax){float zo=sqrtf(zmax*zmax-r2);float z0=-zo,z1=r<1?-sqrtf(1-r2):zo;const int S=22;float dz=(z1-z0)/S;V be(4.6f,3.5f,2.5f);be=be*.9f;for(int q=0;q<S;q++){float z=z0+(q+.5f)*dz;V P(u,v,z);float rr=len(P),h=rr-1;float den=expf(-max(h,0.f)/SH)+.05f*expf(-max(h,0.f)/.017f);float cs=dot(P,sl)/rr;V st;if(cs<0&&len(P-sl*dot(P,sl))<1.f)st=V(0);else{float x=cs>0?1/(cs+.13f*powf(1.62f-min(acosf(clp(cs,-1,1)),1.60f),1.f)*.35f+.045f):22.f;float t=expf(-max(h,0.f)/SH)*SH*min(x,26.f)*6.f;st=V(expf(-t*.8f),expf(-t*1.7f),expf(-t*3.1f));}
      float se=den*dz;V od=be*se*1.75f;V nt(tr.x*expf(-od.x),tr.y*expf(-od.y),tr.z*expf(-od.z));ac+=V(st.x*(tr.x-nt.x),st.y*(tr.y-nt.y),st.z*(tr.z-nt.z))*1.f;tr=nt;}
     V sc(.66f,.335f,.175f);c=c*tr*(r<1?1.f:0.f)+V(ac.x*sc.x,ac.y*sc.y,ac.z*sc.z)*1.10f;float ex=1-(tr.x+tr.y+tr.z)/3;cov=max(cov,r<1?1.f:ex);}}
  M.c[id]=c;M.a[id]=cov;}
 return M;}
}
