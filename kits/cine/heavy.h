#pragma once
// ================= the heavy gun that unfolds from the hero's back. Everything is in the ship's own frame: x right, y up, z forward =================
const V HGM(0,2.18f,5.35f); // its mouth
struct HGun{float t0,f1,f2;};static HGun HG{1e9,1e9,1e9}; // unfolds at t0, fires at f1 and f2
enum{MH_DOOR=M_X0+40,MH_ARM,MH_BODY,MH_B1,MH_B2,MH_FIN,MH_HULL};
inline float hgU(float t,float a,float b){return sst(a,b,t-HG.t0);}
// how much it is charged, 0..1.3
inline float hgCharge(float t){auto up=[&](float a,float b){return powf(clp((t-a)/(b-a)),1.8f);};if(t<HG.t0+1.15f)return 0;if(t<HG.f1)return .12f+1.05f*up(HG.t0+1.15f,HG.f1-.04f);if(t<HG.f2)return max(.95f*expf(-(t-HG.f1)*6.f),.12f+1.15f*up(HG.f1+.30f,HG.f2-.05f));return max(1.2f*expf(-(t-HG.f2)*3.2f),.10f);}
inline float hgRecoil(float t){float r=0;for(float f:{HG.f1,HG.f2})if(t>=f){float q=t-f;r+=(q<.035f?q/.035f:expf(-(q-.035f)*5.5f));}return r;}
// the push on the whole ship: back, and the nose up a little
inline void hgKick(float t,Pose&o){for(float f:{HG.f1,HG.f2})if(t>=f&&t<f+1.2f){float q=t-f,k=(q<.05f?q/.05f:expf(-(q-.05f)*4.2f));o.p+=o.m.z*(-3.1f*k);float a=.052f*k*cosf((q-.05f)*9);V F=nrm(o.m.z+o.m.y*a),U=nrm(cross(F,o.m.x));o.m={o.m.x,U,F};}}
static void heavyMeshes(){V st(.115f,.118f,.128f),dk(.042f,.043f,.047f),wh(.50f,.485f,.45f);Rng g(911);
 {Mesh&m=ME[MH_DOOR];V p[8]={{0,-.03f,-1.42f},{.50f,-.02f,-1.42f},{.50f,.05f,-1.36f},{0,.06f,-1.36f},{0,-.03f,1.42f},{.50f,-.02f,1.30f},{.50f,.05f,1.24f},{0,.06f,1.36f}};m.hexa(p,wh,5,true);m.box({.25f,-.045f,0},{.19f,.02f,1.15f},dk,8,true);for(int i=0;i<5;i++)m.box({.25f,-.075f,-1.0f+i*.5f},{.17f,.02f,.05f},st,8,true);for(int i=0;i<3;i++)m.cyl({-.02f,0,-1.1f+i*1.1f-.12f},{-.02f,0,-1.1f+i*1.1f+.12f},.05f,.05f,12,st,8);}
 {Mesh&m=ME[MH_ARM];for(int s=-1;s<=1;s+=2)for(int e=0;e<2;e++){float z=e?.75f:-.75f;m.cyl({s*.20f,-1.05f,z},{s*.20f,-.10f,z},.085f,.085f,16,st*1.3f,8);m.cyl({s*.20f,-1.15f,z},{s*.20f,-.55f,z},.12f,.12f,16,dk,8);}m.box({0,-.10f,0},{.34f,.05f,1.05f},dk*1.3f,8,true);}
 {Mesh&m=ME[MH_BODY];m.loft({{-1.55f,0,0,.30f,.24f,3.2f},{-1.35f,0,0,.44f,.33f,3.4f},{-.2f,0,.02f,.50f,.36f,3.6f},{.95f,0,.02f,.46f,.34f,3.4f},{1.35f,0,.02f,.36f,.30f,3.f}},36,st*.95f,8);m.box({0,.36f,-.35f},{.16f,.07f,.75f},wh*.9f,5,true);m.box({0,.45f,-.45f},{.05f,.03f,.5f},dk,8,true);
  for(int s=-1;s<=1;s+=2){m.box({s*.47f,.02f,-.3f},{.05f,.16f,.72f},wh*.85f,5,true);m.cyl({s*.36f,.26f,-1.3f},{s*.36f,.24f,1.05f},.055f,.055f,14,dk*1.6f,8);m.cyl({s*.30f,-.26f,-1.3f},{s*.30f,-.24f,1.2f},.07f,.07f,14,st*.8f,8);for(int i=0;i<4;i++)m.box({s*.525f,.02f,-.82f+i*.34f},{.012f,.10f,.05f},V(1,1,1),3,true);for(int i=0;i<18;i++)m.box({s*g.r(.30f,.50f),g.r(-.22f,.32f),g.r(-1.3f,1.1f)},{g.r(.02f,.07f),g.r(.02f,.07f),g.r(.03f,.14f)},g.u()<.5?dk:st*1.2f,8,true);}
  m.cyl({0,0,1.30f},{0,0,1.62f},.33f,.33f,32,dk*1.4f,8);m.cyl({0,0,1.42f},{0,0,1.50f},.355f,.355f,32,V(1,1,1),3);m.cyl({0,0,-1.75f},{0,0,-1.5f},.16f,.24f,24,dk,8);m.cyl({0,0,-1.78f},{0,0,-1.75f},.12f,.12f,24,V(1,1,1),3);}
 // the barrel: two heavy rails with rings of coil round them, in two stages
 {Mesh&m=ME[MH_B1];for(int s=-1;s<=1;s+=2){V p[8]={{-.13f,s*.12f,0},{.13f,s*.12f,0},{.17f,s*.27f,0},{-.17f,s*.27f,0},{-.12f,s*.11f,3.0f},{.12f,s*.11f,3.0f},{.15f,s*.25f,3.0f},{-.15f,s*.25f,3.0f}};m.hexa(p,st*1.05f,8,true);m.box({0,s*.10f,1.5f},{.035f,.018f,1.45f},V(1,1,1),3,true);}
  for(int i=0;i<6;i++){float z=.28f+i*.50f;m.cyl({0,0,z},{0,0,z+.17f},.325f,.325f,30,dk*1.5f,8);m.cyl({0,0,z+.19f},{0,0,z+.235f},.300f,.300f,30,V(1,1,1),3);m.box({0,.34f,z+.08f},{.05f,.03f,.06f},wh*.8f,5,true);}m.cyl({0,0,2.92f},{0,0,3.10f},.30f,.30f,30,st*1.2f,8);}
 {Mesh&m=ME[MH_B2];for(int s=-1;s<=1;s+=2){V p[8]={{-.10f,s*.10f,0},{.10f,s*.10f,0},{.125f,s*.205f,0},{-.125f,s*.205f,0},{-.09f,s*.095f,2.7f},{.09f,s*.095f,2.7f},{.11f,s*.19f,2.7f},{-.11f,s*.19f,2.7f}};m.hexa(p,st*1.25f,8,true);m.box({0,s*.085f,1.35f},{.03f,.015f,1.3f},V(1,1,1),3,true);}
  for(int i=0;i<4;i++){float z=.42f+i*.56f;m.cyl({0,0,z},{0,0,z+.10f},.245f,.245f,28,dk*1.6f,8);m.cyl({0,0,z+.11f},{0,0,z+.14f},.226f,.226f,28,V(1,1,1),3);}
  m.cyl({0,0,2.55f},{0,0,3.02f},.27f,.285f,32,st*1.1f,8,false);m.cyl({0,0,3.02f},{0,0,2.60f},.225f,.19f,32,dk,8,false);for(int i=0;i<32;i++){float a=2*PI*i/32,b=2*PI*(i+1)/32;m.quad(V(cosf(a)*.225f,sinf(a)*.225f,3.02f),V(cosf(b)*.225f,sinf(b)*.225f,3.02f),V(cosf(b)*.285f,sinf(b)*.285f,3.02f),V(cosf(a)*.285f,sinf(a)*.285f,3.02f),st,8);}m.cyl({0,0,2.62f},{0,0,2.64f},.18f,.18f,24,V(1,1,1),3);for(int s=-1;s<=1;s+=2)for(int i=0;i<3;i++)m.box({s*.285f,0,2.64f+i*.13f},{.02f,.10f,.035f},V(.012f),8,true);}
 {Mesh&m=ME[MH_FIN];V p[8]={{-.02f,0,-.42f},{.02f,0,-.42f},{.02f,0,.42f},{-.02f,0,.42f},{-.012f,.58f,-.52f},{.012f,.58f,-.52f},{.012f,.58f,.14f},{-.012f,.58f,.14f}};m.hexa(p,st*.8f,8,true);m.box({0,.40f,-.18f},{.026f,.10f,.25f},V(1,1,1)*.999f,3,true);}
 // the slot under the doors
 {Mesh&m=ME[MH_HULL];m.box({0,1.36f,-2.4f},{.54f,.10f,1.52f},wh*.94f,5,true);m.box({0,1.465f,-2.4f},{.44f,.012f,1.40f},V(.012f),8,true);for(int i=0;i<7;i++)m.box({0,1.48f,-3.6f+i*.4f},{.42f,.02f,.03f},st,8,true);for(int s=-1;s<=1;s+=2)m.box({s*.50f,1.47f,-2.4f},{.03f,.04f,1.45f},st*1.2f,8,true);}}
// put it on the ship; to be called with the ship's place at every moment
template<class F>static void heavyDyn(float t,F pf,float sc){if(HG.t0>1e8f)return;auto at=[&](int mesh,function<M3(float)> R,function<V(float)> O,int id){dyn(t,[&](float s){Pose p=pf(s);M3 m=scl(p.m,sc);return Inst{mesh,mul(m,R(s)),p.p+m*O(s),(uint32_t)id,1};});};M3 I{V(1,0,0),V(0,1,0),V(0,0,1)};auto id=[=](float){return I;};
 at(MH_HULL,id,[](float){return V(0,0,0);},0);
 for(int s=-1;s<=1;s+=2)at(MH_DOOR,[=](float q){float a=1.95f*hgU(q,0,.32f);M3 r=rotAxis({0,0,1},s>0?-a:a);M3 f=s>0?M3{V(-1,0,0),V(0,1,0),V(0,0,1)}:I;return mul(r,f);},[=](float){return V(s*.50f,1.50f,-2.4f);},s+2);
 float up=0;(void)up;auto rise=[](float q){return .98f*hgU(q,.24f,.66f);};auto rc=[](float q){return hgRecoil(q);};
 at(MH_ARM,id,[=](float q){return V(0,1.28f+rise(q)-.02f,-2.3f);},5);
 at(MH_BODY,id,[=](float q){return V(0,1.20f+rise(q),-2.3f-.22f*rc(q));},6);
 at(MH_B1,id,[=](float q){return V(0,1.20f+rise(q),-2.3f-1.4f+2.75f*hgU(q,.60f,.92f)-.95f*rc(q));},7);
 at(MH_B2,id,[=](float q){return V(0,1.20f+rise(q),-2.3f-1.3f+2.75f*hgU(q,.60f,.92f)+2.83f*hgU(q,.84f,1.18f)-1.35f*rc(q));},8);
 for(int s=-1;s<=1;s+=2)for(int e=0;e<2;e++)at(MH_FIN,[=](float q){return rotAxis({0,0,1},-s*mix(2.7f,e?1.95f:1.15f,hgU(q,1.02f,1.34f)));},[=](float q){return V(s*.40f,1.20f+rise(q)+(e?-.12f:.14f),-2.75f-.22f*rc(q));},9+e+(s>0)*2);
 // its light on the ship
 float c=hgCharge(t);if(c>.02f){Pose p=pf(t);LT.push_back({p.p+p.m*(V(0,3.4f,1.0f)*sc),V(.35f,.65f,1.4f)*(16.f*c),1.2f});LT.push_back({p.p+p.m*(V(0,2.2f,6.6f)*sc),V(.35f,.65f,1.4f)*(30.f*c),1.4f});}
 for(float f:{HG.f1,HG.f2}){float q=t-f;if(q>=0&&q<.35f){Pose p=pf(t);LT.push_back({p.p+p.m*(V(0,2.4f,8.f)*sc),V(.55f,.85f,1.6f)*(2600.f*expf(-q*16)),3});}}}
static bool heavySurf(const Hit&h,Surf&s){int M=h.I->m;if(M<MH_DOOR||M>MH_HULL)return false;s.sp=.09f;s.ro=.30f;if(h.k==3){float c=hgCharge(gT);s.a=V(.02f);s.e=mix(V(.20f,.55f,1.5f),V(1.6f,2.1f,2.8f),clp(c*c*.8f))*(.25f+5.2f*c)*(M==MH_FIN?.5f:1.f);return true;}s.a=h.col*(.75f+.4f*vn(h.op*6.f));if(h.k==5){s.sp=.05f;s.ro=.4f;s.a=h.col*V(.50f,.53f,.60f)*(.85f+.25f*vn(h.op*3.f));}return true;}
// the glow at the mouth while it charges, the flash when it fires, and the smoke ring after it
static void heavyGlow(float t,const Pose&p,float sc,const Spl&S,V X,const Cam&K){if(HG.t0>1e8f)return;float c=hgCharge(t);V m=p.p+p.m*(HGM*sc);float ds=len(m-K.p);if(c>.05f&&t<HG.f2+.5f){S(m,m,.34f+.22f*c,.34f+.22f*c,V(1.2f,1.9f,3.f)*(1.1f*c*c),V(1.2f,1.9f,3.f)*(1.1f*c*c));S(m,m,1.5f,1.5f,V(.25f,.55f,1.4f)*(.40f*c),V(.25f,.55f,1.4f)*(.40f*c));
  for(int i=0;i<16;i++){float l=.42f,u=(t+h01(i,3)*l)/l;int n=floorf(u);u-=n;Rng g(i*91+n*57);V d=nrm(V(g.r(-1,1),g.r(-1,1),g.r(-.2f,1.2f)));V a=m+p.m*(d*(3.4f*(1-u)*(1-u)+.15f)),b=m+p.m*(d*(3.4f*powf(1-min(1.f,u+.07f),2.f)+.15f));S(a,b,.018f,.026f,V(.4f,.8f,1.8f)*(.8f*c*u),V(.7f,1.2f,2.4f)*(1.2f*c*u));}}
 for(float f:{HG.f1,HG.f2}){float q=t-f;if(q>=0&&q<.16f){float k=1-q/.16f;S(m,m+p.m.z*(9.f*k),1.5f,.3f,V(3.4f,4.2f,5.2f)*(1.5f*k),V(.6f,1.2f,2.6f)*(.6f*k));S(m,m,3.2f,3.2f,V(1.2f,2.1f,4.f)*(.9f*k*k),V(1.2f,2.1f,4.f)*(.9f*k*k));S(m-X*(ds*.35f*k),m+X*(ds*.35f*k),.06f+ds*.0016f,.06f+ds*.0016f,V(.9f,1.5f,2.8f)*(.8f*k),V(.9f,1.5f,2.8f)*(.8f*k));}
  if(q>=0&&q<.7f){float R=1.0f+13.f*(1-expf(-q*4.f));V o=m-p.m.z*(q*60.f);float a=expf(-q*6.f)*.10f;V pv;for(int i=0;i<=28;i++){float an=2*PI*i/28;V e=o+p.m.x*(cosf(an)*R)+p.m.y*(sinf(an)*R);if(i)S(pv,e,.35f+R*.07f,.35f+R*.07f,V(.5f,.75f,1.2f)*a,V(.5f,.75f,1.2f)*a);pv=e;}}}}
