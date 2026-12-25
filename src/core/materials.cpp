#include "materials.h"
#include "../city/layout.h"
#define STB_TRUETYPE_IMPLEMENTATION
#include "../../third_party/stb_truetype.h"
#include <cstdio>
#include <fstream>
#include <iterator>
#include <map>
Env gEnv;std::vector<FacadeStyle> gFacades;
// ---------- text (for displays, signage and the title) ----------
struct Glyph{int w=0,h=0;float ox=0,oy=0,adv=0;std::vector<unsigned char> px;};
static std::map<int,Glyph> gGl;static float gAsc=0;static const int GS=96;
void initMaterials(const std::string&dir){std::ifstream f(dir+"/fonts/Inter-Bold.otf",std::ios::binary);std::vector<unsigned char> d((std::istreambuf_iterator<char>(f)),{});if(d.empty()){fprintf(stderr,"font missing in %s\n",dir.c_str());exit(1);}
 stbtt_fontinfo fi;stbtt_InitFont(&fi,d.data(),0);float sc=stbtt_ScaleForPixelHeight(&fi,GS);int as,de,lg;stbtt_GetFontVMetrics(&fi,&as,&de,&lg);gAsc=as*sc;
 for(int c=32;c<127;c++){Glyph g;int x,y,a,l;stbtt_GetCodepointHMetrics(&fi,c,&a,&l);g.adv=a*sc;unsigned char*b=stbtt_GetCodepointBitmap(&fi,sc,sc,c,&g.w,&g.h,&x,&y);if(b){g.px.assign(b,b+g.w*g.h);stbtt_FreeBitmap(b,0);}g.ox=x;g.oy=y;gGl[c]=g;}}
float glyphText(const std::string&s,V2 uv,float,float&asp){float W=0;for(char c:s)W+=gGl[c].adv;asp=W/(GS*.74f);if(uv.x<0||uv.x>1||uv.y<0||uv.y>1)return 0;float x=uv.x*W,y=gAsc-uv.y*GS*.74f; // y: baseline at 0
 float X=0;for(char c:s){const Glyph&g=gGl[c];if(x<X+g.adv+4){float gx=x-X-g.ox,gy=y-(gAsc+g.oy);int ix=(int)std::floor(gx),iy=(int)std::floor(gy);auto P=[&](int a,int b){return (a<0||b<0||a>=g.w||b>=g.h)?0.f:g.px[b*g.w+a]/255.f;};float fx=gx-ix,fy=gy-iy;return mix(mix(P(ix,iy),P(ix+1,iy),fx),mix(P(ix,iy+1),P(ix+1,iy+1),fx),fy);}X+=g.adv;}return 0;}
// ---------- the grid ----------
float CityPower::arrive(V2 p,uint32_t seed)const{float d=mode==2?dot(p-org,dir):length(p-org);float r=u2f(hsh(seed,77u));return t0+d/speed+(mode==2?.42f*r*r:.55f*r);}
float CityPower::at(V2 p,uint32_t seed)const{if(mode==0)return 1;if(mode==1)return 0;float a=arrive(p,seed);if(mode==2){float x=t-a;if(x<0)return 1;if(x>.34f)return 0;float f=h1((int)(t*24*1.0f),seed&0xffff);return f<.42f?.9f*(1-x/.4f):.07f;}
 float x=t-a;if(x<0)return 0;float k=smooth(0,.5f,x);if(x<.3f&&h1((int)(t*24),seed&0xffff)<.4f)k*=.2f;return k;}
float CityPower::floorAt(V2 p,float y,float H,uint32_t seed,float&e)const{e=0;if(mode!=3)return at(p,seed);float x=t-arrive(p,seed);if(x<0)return 0;float dur=fill*(.55f+.5f*u2f(hsh(seed,5u)))*(.45f+H/650);float yf=H*1.08f*smooth(0,1,x/dur*.93f+.07f*x);if(y>yf)return 0;float d=yf-y;e=d<26&&yf<H*1.07f?std::exp(-d/7.f):0;return smooth(0,14,d);}
// ---------- facades ----------
static const V3 WB(.80f,.99f,1.30f); // camera balanced for cool interiors
static V3 winColor(const FacadeStyle&f,uint32_t h){float r=u2f(h),w=f.warm*gEnv.pw.warmth;float k=r<w?mix(2500,3900,r/std::max(w,.01f)):mix(4600,7600,(r-w)/std::max(1-w,.01f));return kelvin(k)*WB;}
V3 facadeMean(const FacadeStyle&f){float w=f.warm*gEnv.pw.warmth;V3 c=mix(kelvin(6000),kelvin(3150),sat(w))*WB;return c*(f.lit*(1-f.sp)*(1-f.mull/f.bay)*f.bright*.36f);}
V3 facadeAccent(uint32_t s){float r=u2f(hsh(s,901u));if(r<.5f)return V3(.16f,.48f,1.0f);if(r<.72f)return V3(.75f,.9f,1.15f);if(r<.9f)return V3(1.15f,.62f,.24f);return V3(.95f,.24f,.42f);}
static float edgeMask(float f,float half,float w){float d=std::min(f,1-f);return 1-smooth(half-w*.5f,half+w*.5f+1e-4f,d);}
static void facade(const Surf&s,Mtl&m,bool sec){
 const FacadeStyle&f=gFacades[s.mat-M_FACADE];uint32_t sd=s.in->seed;float u=s.uv.x,v=s.uv.y;int cu=(int)std::floor(u/f.bay),cv=(int)std::floor(v/f.fh);float fu=u/f.bay-cu,fv=v/f.fh-cv;float wu=s.foot/f.bay,wv=s.foot/f.fh;
 float H=s.in->a;V2 c{s.in->m.p.x,s.in->m.p.z};float edge;float pw=gEnv.pw.floorAt(c,s.P.y,H,sd,edge);
 bool mech=f.mech>0&&((cv+(int)(sd%7))%f.mech)==f.mech-1;
 float cover=sat((1-f.sp)*(1-f.mull/f.bay));float fr=std::max(edgeMask(fu,f.mull*.5f/f.bay,wu),1-smooth(f.sp-wv*.5f,f.sp+wv*.5f+1e-4f,fv));float lod=smooth(.45f,1.6f,std::max(wu*.6f,wv));fr=mix(fr,1-cover,lod);if(mech)fr=1;
 // glass + frame response
 V3 g=f.glass;m.alb=mix(g,f.frame,fr);m.metal=f.frameMetal*fr;m.rough=mix(.035f,f.frameRough,fr);m.f0=mix(f.f0,.05f,fr);
 if(!sec&&fr<.98f){uint32_t hp=hsh(cu,cv,sd);float k=.0035f*(1-lod);V2 w{(vnoise({u*.35f,v*.35f})-.5f)*.012f,(vnoise({u*.31f+9,v*.27f})-.5f)*.012f};m.N=norm(s.N+s.T*((u2f(hp)-.5f)*2*k+w.x*(1-lod))+s.B*((u2f(hsh(hp))-.5f)*2*k+w.y*(1-lod)));}
 if(mech){float l=fract(v/.45f);m.alb=f.frame*(wv>.25f?.4f:(l<.55f?.55f:.12f));m.rough=.6f;}
 V3 em(0);
 if(pw>0&&!mech){float occ=mix(.07f,1.7f,std::pow(u2f(hsh(sd,31u)),2.3f));float fl=u2f(hsh(cv/std::max(1,f.fgroup),sd,11u));float pl=std::min(.92f,f.lit*occ*mix(1,2.6f*fl*fl*fl+.35f,f.floorVar));if(gEnv.pw.warmth>.8f)pl=std::min(.92f,pl*1.35f+.03f);if(H>1200)pl=.95f; // the restored city burns brighter; the Spire is always fully lit
  V3 full=facadeMean(f)*(1.45f/std::max(f.lit,.01f)); // a facade with every window lit
  // tenants light rooms in clusters and whole floors, never as random speckle; distant facades dissolve into those soft patches
  int cg=(int)std::floor((float)cu/f.group);float fx=mix(.26f,.035f,f.floorVar);float cl=smooth(.20f,.80f,vnoise({(cg+.5f)*fx+(sd&255)*1.7f,(cv+.5f)*.36f+((sd>>8)&255)*.9f}));float thr=1-pl;float fr_=u2f(hsh(cv,sd,19u));cl=cl*.62f+fr_*.38f;float q=smooth(thr-.20f,thr+.20f,cl*.80f+.10f);
  float soft=smooth(.17f,.60f,std::max(wv,wu*.45f)),far=smooth(1.3f,4.5f,wv);V3 far_=full*mix(q,pl,far);
  if(soft<1){uint32_t hw=hsh(cg,cv,sd);if(cl*.80f+u2f(hw)*.20f>thr){float bri=f.bright*std::exp(.42f*(u2f(hsh(hw,3u))*2-1));V3 col=winColor(f,hsh(cv/std::max(1,f.fgroup*2),sd,hsh(hw,4u)%3));float room=.36f;
    float near=1-smooth(.10f,.42f,s.foot/f.fh*1.6f);if(near>0&&!sec){V3 d=-s.wo;float dx=dot(d,s.T),dy=dot(d,s.B),dz=std::max(1e-3f,-dot(d,s.N));float W=f.bay*f.group,x=u-cg*W,y=v-cv*f.fh,D=f.depth*(.6f+.8f*u2f(hsh(hw,6u)));float hr=u2f(hsh(hw,7u));
      if(hr<f.blinds){float cut=u2f(hsh(hw,8u))*.8f+.2f;room=(1-fv)<cut?.30f*(.86f+.14f*std::cos(v*TAU/.09f*(s.foot<.03f?1:0))):.36f;}
      else{float tz=D/dz,tx=dx>0?(W-x)/dx:(dx<0?-x/dx:1e9f),ty=dy>0?(f.fh*.93f-y)/dy:(dy<0?-y/dy:1e9f);float tt=std::min(tz,std::min(tx,ty));float X=x+dx*tt,Y=y+dy*tt,Z=dz*tt;float att=1/(1+.05f*Z);
       if(tt==ty&&dy>0){bool L=fract(X/1.8f+.1f)<.22f&&fract(Z/2.6f+.3f)<.62f;room=(L?3.0f:.42f);}
       else if(tt==tz){int bx=(int)std::floor(X/1.1f);float fh=.25f+.5f*h1(bx,(int)hw);room=Y<f.fh*fh*.6f?.10f+.1f*h1(bx,7):.40f;}
       else if(tt==tx)room=.34f;else room=.14f+.08f*h1((int)std::floor(X/1.3f),(int)std::floor(Z/1.3f),(int)hw);
       // furniture silhouettes at the glass line
       float fx=fract(X*.7f);if(y+dy*(1.2f/dz)<.55f+.3f*h1((int)std::floor((x+dx*1.2f/dz)/1.4f),(int)hw))room*=.35f;(void)fx;room*=att;}
      room=mix(.36f,room,near);}
    em=col*(bri*room*(1-fr));}
   if(soft>0)em=mix(em,far_,soft);}else em=far_;
  em*=pw;}
 if(edge>0)em+=V3(.25f,.75f,1.5f)*(edge*.9f*(1-.5f*fr));
 if(f.led>0&&pw>0){float a=0;int per=(int)f.led;int k=((cv%per)+per)%per;if(k==0){float y=fv*f.fh;a=std::max(0.f,1-std::fabs(y-.18f)/std::max(.12f,s.foot))*std::min(1.f,.16f/std::max(.16f,s.foot));}em+=f.ledCol*(a*4.5f*pw);}
 m.emit=em;}
// ---------- displays ----------
static V3 pal(float t,V3 a,V3 b,V3 c,V3 d){auto C=[&](float x,float y){return std::cos(TAU*(x*t+y));};return V3(a.x+b.x*C(c.x,d.x),a.y+b.y*C(c.y,d.y),a.z+b.z*C(c.z,d.z));}
static float textAt(const std::string&s,V2 p,float cx,float cy,float h){float asp;glyphText(s,{-1,0},0,asp);float w=h*asp;return glyphText(s,{(p.x-cx)/w+.5f,(p.y-cy)/h+.5f},0,asp);}
V3 screenImage(uint32_t id,V2 uv,float w,float h,float foot){
 static const char*names[]={"MERIDIAN","HALCYON","ORBITAL GRID","AURELIA","NOVA TRANSIT","KESTREL","SOLENNE","POLARIS LINE","VANTA","TWELVE","ISOLA","HELIOS"};
 static const char*tag[]={"POWER WITHOUT NIGHT","CITY OF TWELVE","GRID 100%","LIGHT, EVERYWHERE","ALWAYS ON","ARRIVING 00:00","BEYOND DAYLIGHT","NEXT 2 MIN"};
 float T=gEnv.t;int kind=hsh(id,1u)%6;uint32_t hs=hsh(id,2u);float ph=u2f(hs);std::string nm=names[hsh(id,3u)%12],tg=tag[hsh(id,4u)%8];float asp=w/std::max(h,.1f);V2 p{(uv.x-.5f)*asp,uv.y-.5f};V3 c(0);bool tall=asp<.9f;float hue=u2f(hsh(id,5u));
 V3 d=hue<.45f?V3(.55f,.62f,.70f):hue<.75f?V3(.02f,.12f,.24f):V3(.9f,.02f,.15f);
 float ts=T*.25f+ph*10;float ft=std::min(.34f,.62f*asp/std::max(1.f,(float)nm.size()*.62f));
 switch(kind){
 case 0:{float a=0;for(int i=0;i<4;i++){float y=.22f*std::sin(p.x*(2.2f+i*.7f)+ts*(2+.3f*i)+i*1.7f)+(i-1.5f)*.09f;a+=.010f/(std::fabs(p.y-y)+.006f);}c=pal(.4f+.2f*p.x+ts*.1f,V3(.35f),V3(.35f),V3(1),d)*(a*.55f)+V3(.01f,.02f,.05f);c+=V3(1.6f)*textAt(nm,p,0,tall?.3f:0,ft);}break;
 case 1:{V2 q{p.x,p.y+(tall?.08f:0)};float R=tall?.3f*std::min(1.f,asp*1.3f):.33f,r=length(q);c=mix(V3(.02f,.03f,.07f),V3(.05f,.10f,.2f),uv.y);if(r<R){float z=std::sqrt(R*R-r*r)/R;float l=sat(z*.4f+.7f*(q.x*std::cos(ts)+q.y*std::sin(ts))/R);c=mix(V3(.15f,.25f,.5f),V3(1.6f,1.2f,.8f),l)*(.3f+1.2f*l);}else c+=V3(.4f,.7f,1.3f)*(.012f/(r-R+.012f));if(tall)c+=V3(1.4f)*textAt(nm,p,0,-.38f,ft*.8f);}break;
 case 2:{float s=std::sin(8*(p.x*std::cos(ph*6)+p.y*std::sin(ph*6))-ts*4),n=fbm({p.x*3+ts,p.y*3},3);c=pal(n+ts*.05f,V3(.4f),V3(.4f),V3(1),d)*(.35f+.65f*smooth(-.3f,.5f,s));c*=.75f;c=mix(c,V3(1.9f),textAt(nm,p,0,.02f,ft));c+=V3(1.2f)*textAt(tg,p,0,-.30f,ft*.32f);}break;
 case 3:{c=V3(.015f,.03f,.06f);for(int i=0;i<18;i++){float x=((i+.5f)/18-.5f)*asp*.9f;float hh=.1f+.5f*vnoise({i*.6f,ts*2});if(std::fabs(p.x-x)<asp*.018f&&p.y<-.42f+hh&&p.y>-.42f)c+=mix(V3(.05f,.35f,1.2f),V3(.6f,1.3f,1.6f),(p.y+.42f)/hh);}c+=V3(1.5f)*textAt("GRID 100%",p,0,.36f,std::min(.16f,.12f*asp));}break;
 case 4:{float k=fract(p.y*.9f+ts*.35f);float b=smooth(0,.05f,k)*smooth(.55f,.3f,k);c=mix(V3(.02f,.02f,.05f),pal(p.x*.2f+ph,V3(.5f),V3(.5f),V3(1),d),b);c=c*.9f+V3(1.8f)*textAt(nm,p,0,0,ft);}break;
 default:{V2 q{p.x+.1f*std::sin(ts),p.y};float n=fbm({q.x*2.2f+ts*.4f,q.y*2.2f-ts*.3f},5),n2=fbm({q.x*4+n*3,q.y*4+ts*.2f},4);c=mix(V3(.02f,.05f,.14f),mix(V3(.1f,.5f,1.2f),V3(1.5f,.75f,.35f),sat(n2*1.4f-.2f)),sat(n*2.4f-.7f));c+=V3(1.3f)*textAt(tg,p,0,-.36f,std::min(.12f,.075f*asp));}}
 float px=.09f;if(foot<px*.5f){float a=std::fabs(fract(uv.x*w/px)-.5f),b=std::fabs(fract(uv.y*h/px)-.5f);float dots=(a<.36f&&b<.36f)?1.7f:.25f;c*=mix(dots,1.f,smooth(px*.1f,px*.5f,foot));}
 float e=std::min(std::min(uv.x,1-uv.x)*w,std::min(uv.y,1-uv.y)*h);if(e<.25f)c=V3(.01f);return c;}
// ---------- deck / road helpers ----------
static float line(float x,float c,float half,float w){return 1-smooth(half-w*.5f,half+w*.5f+1e-4f,std::fabs(x-c));}
static V3 lampPools(float along,float across,float spacing,float half,float h,V3 col,float I){V3 e(0);float k=std::floor(along/spacing+.5f);for(int i=-1;i<=1;i++)for(int s=-1;s<=1;s+=2){float dx=along-(k+i)*spacing,dy=across-s*half;float d2=dx*dx+dy*dy+h*h;e+=col*(I*h*h*h/(d2*std::sqrt(d2))/1.f);}return e;}
static void ripples(V3 P,float foot,V3&N,float amt){if(foot>.05f||amt<=0)return;float T=gEnv.t;V2 g(V2{0,0});for(int L=0;L<2;L++){float cs=L?.13f:.23f;int ix=(int)std::floor(P.x/cs),iz=(int)std::floor(P.z/cs);for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++){uint32_t h=hsh(ix+a,iz+b,91+L);float per=.55f+.5f*u2f(h),tt=T/per+u2f(hsh(h));int cyc=(int)std::floor(tt);float ag=(tt-cyc)*per;uint32_t h2=hsh(h,cyc);if(u2f(hsh(h2,3))>.6f)continue;V2 c{(ix+a+.15f+.7f*u2f(h2))*cs,(iz+b+.15f+.7f*u2f(hsh(h2)))*cs};V2 d{P.x-c.x,P.z-c.y};float r=length(d);float R=ag*.32f;float x=(r-R)/.012f;if(std::fabs(x)<3&&r>1e-4f){float w=std::cos(x*2.2f)*std::exp(-x*x*.6f)*std::exp(-ag*5.5f);g=g+d*(w/r);}}}
 float k=amt*.5f*(1-foot/.05f);N=norm(N+V3(g.x*k,0,g.y*k));}
static void wetAsphalt(V3 P,V2 uv,float foot,Mtl&m,V3 N){ // rain-soaked road surface with puddles
 float n=fbm({P.x*.16f,P.z*.16f},4),fine=foot<.02f?h1((int)std::floor(P.x*160),(int)std::floor(P.z*160)):.5f;float mid=fbm({P.x*2.3f,P.z*2.3f},3);
 float pud=smooth(.50f,.60f,n+.10f*(mid-.5f))*gEnv.wet;float a=.030f+.022f*mid+.014f*(fine-.5f);m.alb=mix(V3(a,a*1.01f,a*1.04f)*mix(1.f,.62f,gEnv.wet),V3(.006f,.007f,.008f),pud);m.rough=mix(mix(.62f,.23f+.12f*mid,gEnv.wet),.018f,pud);m.f0=mix(.035f,.024f,pud);m.metal=0;
 V3 nn=N;if(foot<.03f&&pud<1){float e=.006f;float h0=vnoise({P.x*90,P.z*90}),hx=vnoise({(P.x+e)*90,P.z*90}),hz=vnoise({P.x*90,(P.z+e)*90});nn=norm(nn+V3((h0-hx),0,(h0-hz))*(.22f*(1-pud)*(1-foot/.03f)));}
 if(gEnv.rain>0)ripples(P,foot,nn,(.35f+.65f*pud)*gEnv.rain);m.N=nn;(void)uv;}
static const V3 LAMPC=V3(.92f,.98f,1.08f);
static void deck(const Surf&s,Mtl&m,bool sec){ // uv.x across (m, centred), uv.y along (m)
 float x=s.uv.x,y=s.uv.y+s.in->a;wetAsphalt(s.P,s.uv,sec?1.f:s.foot,m,s.N);float w=s.foot;float ax=std::fabs(x);float paint=0;float seg=smooth(.02f,.06f,fract(y/9))*smooth(.40f,.36f,fract(y/9));if(w>3)seg=.35f;
 for(float c:{5.2f,8.8f,12.4f})paint=std::max(paint,line(ax,c,.08f,w)*seg*std::min(1.f,.16f/std::max(.16f,w)));paint=std::max(paint,std::max(line(ax,1.55f,.09f,w),line(ax,15.75f,.09f,w))*std::min(1.f,.18f/std::max(.18f,w)));float wear=.55f+.45f*fbm({s.P.x*3,s.P.z*3},3);paint*=wear;m.alb=mix(m.alb,V3(.42f,.44f,.46f),paint);m.rough=mix(m.rough,.3f,paint*.6f);
 float jt=std::fabs(fract(y/30+.5f)-.5f)*30;if(jt<.12f){m.alb=V3(.012f);m.rough=.4f;}
 V2 c{s.P.x,s.P.z};float p=gEnv.pw.at(c,hsh((int)std::floor(y/120),s.in->seed));if(p>0){V3 E=lampPools(y,x,30,1.2f,11,LAMPC,1.15f);m.emit=m.alb*E*p*3.2f;
  float dl=std::min(1.f,.10f/std::max(.10f,w));V3 lane(0);for(float q:{5.2f,8.8f,12.4f})lane+=V3(.10f,.45f,1.2f)*(line(ax,q+.0f,.05f,w)*dl*(fract(y/9)>.72f&&fract(y/9)<.76f?1:0));m.emit+=lane*3*p;}}
// ---------- the ground plane: streets, plazas, water, traffic ----------
static V3 traffic(float along,float across,float half,float foot,float dens,uint32_t sd,float p){ // cars as moving lights with bodies
 V3 e(0);float lane=3.4f;int nl=std::max(1,(int)((half-1.5f)/lane));float ax=std::fabs(across)-1.0f;int li=(int)std::floor(ax/lane);if(ax<0||li>=nl)return e;float dir=across>0?1:-1;float lc=(li+.5f)*lane+1.0f;float T=gEnv.t;float sp=(13+4*li)*dir;float cell=mix(22,60,u2f(hsh(sd,li,dir>0)))/std::max(.25f,dens);float s=along-sp*T;
 float mv=p;for(int k=-1;k<=1;k++){int ci=(int)std::floor(s/cell)+k;uint32_t h=hsh(ci,li*2+(dir>0),sd);if(u2f(h)>.72f)continue;float cp=(ci+.2f+.6f*u2f(hsh(h)))*cell;float d=(s-cp)*dir,yy=std::fabs(across)-lc;float w=std::max(.55f,foot*.6f);float am=(.55f*.55f)/(w*w);
  auto spot=[&](float cx,float sy,float r){float a=(d-cx)/r,b=(std::fabs(yy)-sy)/r;return std::exp(-(a*a+b*b)*1.4f);};
  e+=V3(1.05f,1.05f,1.1f)*(spot(2.2f,foot>1?0:.65f,w)*am*20)+V3(1.5f,.07f,.03f)*(spot(-2.2f,foot>1?0:.65f,w)*am*15);
  float g=std::exp(-sqr(yy/1.5f))*(d>2?std::exp(-(d-2)/7.f)*smooth(2,4.5f,d):0);e+=V3(.8f,.82f,.9f)*(g*.10f);}
 return e*mv;}
void groundMaterial(const Surf&s,Mtl&m,bool sec){
 V3 P=s.P;float r=std::sqrt(P.x*P.x+P.z*P.z);float th=Plan::angleOf(P.x,P.z);float rd=Plan::riverDist(P.x,P.z);float foot=s.foot;m.N=s.N;m.metal=0;
 int bi=Plan::bandOf(r);const auto&B=Plan::bands[std::max(0,bi)];float da=TAU/B.n;int sec_=(int)std::floor(th/da+.5f);float ds=r*(th-sec_*da);int sc=((sec_%B.n)+B.n)%B.n;bool blv=Plan::isBoulevard(sc,B.n);float hs=blv?27.f:8.5f;
 float d0=r-B.r0,d1=B.r1-r;float w0=bi>0?Plan::bands[bi-1].w1:20;float hr,dr;uint32_t rid;if(d0<d1){dr=d0;hr=w0*.5f;rid=bi;}else{dr=-d1;hr=B.w1*.5f;rid=bi+1;}
 bool inRad=std::fabs(ds)<hs&&r>Plan::PLAZA,inRing=std::fabs(dr)<hr&&r>Plan::PLAZA;bool water=std::fabs(rd)<Plan::RIVERW*.5f&&!(blv&&std::fabs(ds)<16)&&!(std::fabs(r-Plan::HWY_R[0])<17||std::fabs(r-Plan::HWY_R[1])<17);
 V2 c{P.x,P.z};float p=gEnv.pw.at(c,hsh(bi,sc));
 if(water){m.alb=V3(.004f,.007f,.010f);m.f0=.075f;m.rough=.04f;V3 n=s.N;float T=gEnv.t;float a=sat(1.2f-foot/9)*.045f;float e=.7f;auto H=[&](float x,float z){return vnoise({x*.10f+T*.22f,z*.16f-T*.15f})*1.6f+vnoise({x*.31f-T*.5f,z*.27f+T*.3f})*.6f+vnoise({x*.9f+T*.8f,z*.8f})*.22f;};float h0=H(P.x,P.z);n=norm(n+V3(h0-H(P.x+e,P.z),0,h0-H(P.x,P.z+e))*(a/e*1.6f));m.N=n;m.rough=.03f+.10f*sat(foot/9);
  float ed=Plan::RIVERW*.5f-std::fabs(rd);if(ed<6)m.emit=V3(.9f,.75f,.5f)*(p*.10f*std::exp(-ed*.6f));return;}
 float emb=std::fabs(rd)-Plan::RIVERW*.5f;V3 E(0);uint32_t bs=hsh(bi,sc);float tone=u2f(hsh(bi/3,sc*24/B.n,13));tone=mix(tone,.42f,smooth(5500,8000,r));V3 lc=mix(V3(1.25f,.80f,.42f),V3(.80f,.98f,1.22f),smooth(.35f,.65f,tone));
 if(r<Plan::PLAZA){ // the central plaza: radial inlaid light, wet stone
  float tile=std::min(fract(r/6),fract(th*36/TAU*3));m.alb=V3(.10f,.105f,.11f)*(tile<.03f&&foot<.5f?.4f:.85f+.3f*h1((int)(r/6),(int)(th*108/TAU)));m.rough=.16f;m.f0=.035f;float a12=th*12/TAU;float f=std::fabs(fract(a12+.5f)-.5f)*TAU/12*r;float g=line(f,0,.45f,std::max(.3f,foot))+line(std::fabs(r-120),0,.5f,std::max(.3f,foot))+line(std::fabs(r-160),0,.35f,std::max(.3f,foot));m.emit=V3(.25f,.6f,1.25f)*(g*2.2f*p*std::min(1.f,.9f/std::max(.9f,foot)))+m.alb*V3(.8f,.95f,1.2f)*(.55f*p);return;}
 if(inRad||inRing){wetAsphalt(P,s.uv,sec?1.f:foot,m,s.N);float I=blv?1.7f:1.0f;if(inRad)E+=lampPools(r,ds,34,hs-1.5f,9,lc,I);if(inRing)E+=lampPools(r*th,dr,34,hr-1.5f,9,lc,1.1f);
  float al=inRad?r:r*th,ac=inRad?ds:dr,hw=inRad?hs:hr;float curb=hw-std::fabs(ac);if(curb<3.2f){m.alb=V3(.16f,.165f,.17f)*(.8f+.3f*fbm({P.x*.8f,P.z*.8f},2));m.rough=.35f;}
  else{float w=foot;float pt=line(ac,0,.12f,w)*std::min(1.f,.24f/std::max(.24f,w));float q=fract(std::fabs(ac)/3.4f)*3.4f;pt+=line(q,1.0f,.07f,w)*(fract(al/8)<.4f?1:0)*std::min(1.f,.14f/std::max(.14f,w));if(inRad&&!inRing){float cw=std::min(d0-w0*.5f,d1-B.w1*.5f);if(cw>1&&cw<5)pt+=fract(ac/1.2f)<.5f?.8f:0;}m.alb=mix(m.alb,V3(.4f),sat(pt)*.7f);}
  if(p>0){uint32_t sd=inRad?hsh(sc,B.n):hsh(rid,999);float dens=blv?1.6f:(inRad?.8f:1.0f);dens*=mix(1.1f,.6f,smooth(2500,6000,r));V3 tr=foot<5?traffic(al,ac,hw,foot,dens,sd,1):V3(.34f,.24f,.20f)*(dens*.5f);if(!(inRad&&inRing))m.emit+=tr*p;}
 }else{ // block interior: paving, courtyards, service lights
  float n=h1((int)std::floor(P.x/7),(int)std::floor(P.z/7));m.alb=V3(.075f,.078f,.082f)*(.7f+.5f*n);m.rough=.3f;float glow=.10f+.35f*sqr(u2f(hsh(bs,(int)std::floor(P.x/23),(int)std::floor(P.z/23))));float e1=std::fabs(ds)-hs,e2=std::fabs(dr)-hr;float ne=std::min(e1,e2);glow=glow*.55f+.9f*std::exp(-std::max(0.f,ne)/7);E+=mix(lc,V3(.80f,.95f,1.15f),.45f)*glow;if(r>9000||foot>30)E=lc*.5f;}
 if(emb<14&&emb>0){m.alb=V3(.14f);E+=V3(1.1f,.85f,.55f)*(.8f*std::exp(-sqr((emb-7)/5)));if(emb<1.2f)m.emit+=V3(.2f,.55f,1.2f)*(p*1.3f*std::min(1.f,1.2f/std::max(1.2f,foot)));}
 p*=mix(1.f,.12f,smooth(8500,17000,r));m.emit+=m.alb*E*(3.6f*p);
 if(gEnv.pw.mode==3){float x=gEnv.pw.t-(gEnv.pw.t0+r/gEnv.pw.speed);if(blv&&std::fabs(ds)<27&&x>-1.4f){float lead=x+.55f;float w=std::max(1.2f,foot*.7f);float ln=std::exp(-sqr((std::fabs(ds)-14)/w))*std::min(1.f,1.6f/w);float pulse=lead>0?std::exp(-lead*1.1f):0;m.emit+=V3(.25f,.8f,1.7f)*(ln*pulse*9);}}
}
// ---------- vehicles: panel lines, glass and lamps are resolved in object space ----------
static void vehicle(const Surf&s,Mtl&m){ // object: +z forward, y up. instance.a = type (0 pod, 1 hauler, 2 coach), b = speed state 1 moving 0 stopped
 int ty=(int)s.in->a;V3 o=s.obj;float L=ty==0?2.35f:ty==1?4.6f:7.0f,Hh=ty==0?1.46f:ty==1?3.0f:3.15f;float ax=std::fabs(o.x);float foot=s.foot;bool gl=false;V3 body=s.in->tint;
 if(ty==0){float belt=.80f+.05f*o.z/L;float zf=o.z/L;gl=o.y>belt-.04f*zf&&zf>-.70f&&zf<.74f;if(gl&&std::fabs(o.z+.55f)<.035f)gl=false;}
 else if(ty==1){gl=o.y>1.45f&&o.y<2.35f&&o.z>L-1.55f;}else{gl=o.y>1.15f&&o.y<2.6f&&std::fabs(o.z)<L-.35f;if(gl&&ax>1.1f&&std::fabs(fract(o.z/2.2f)-.5f)*2.2f<.05f)gl=false;}
 m.N=s.N;if(gl){m.alb=V3(.008f,.010f,.012f);m.f0=.055f;m.rough=.02f;m.metal=0;if(ty==2)m.emit=V3(.95f,.85f,.65f)*(.55f*gEnv.carLights*(.7f+.3f*h1((int)std::floor(o.z/2.2f),(int)s.in->seed)));}
 else{m.alb=body;m.f0=.05f;m.metal=.35f;m.rough=.16f;if(o.y<.30f){m.alb=V3(.02f);m.metal=0;m.rough=.4f;}{float u=std::max(0.f,1-std::fabs(o.y-.235f)/std::max(.022f,foot*.6f))*std::min(1.f,.022f/std::max(.022f,foot*.6f));if(std::fabs(o.z)<L*.80f)m.emit+=V3(.10f,.50f,1.3f)*(u*5*std::max(gEnv.carLights,.0f));}
  float gap=1;if(ty==0){gap=std::min(gap,std::fabs(o.z+.55f));gap=std::min(gap,std::fabs(o.z-.75f));if(ax>.8f&&gap<.008f+foot*.4f&&o.y>.34f)m.alb*=mix(.15f,1.f,sat(foot/.03f));}
  else if(ty==1&&o.z<L-1.9f){float g2=std::min(std::fabs(fract(o.z/1.4f)-.5f)*1.4f,std::fabs(o.y-2.0f));if(g2<.015f+foot*.4f)m.alb*=mix(.25f,1.f,sat(foot/.05f));}}
 if(gEnv.wet>0&&foot<.03f&&!gl){float d=vnoise({s.uv.x*70,s.uv.y*70});if(d>.72f)m.rough=.04f;}
 // lamps: a continuous light blade front and rear
 float zf=L-std::fabs(o.z);float yb=ty==0?.66f:ty==1?.95f:.85f;float hw=ty==0?.035f:.05f;float blade=std::max(0.f,1-std::fabs(o.y-yb)/std::max(hw,foot*.6f))*std::min(1.f,hw/std::max(hw,foot*.6f));blade=std::min(1.f,blade*3);
 if(zf<(ty==0?.62f:.4f)&&ax>.12f){if(o.z>0)m.emit+=V3(1.0f,1.05f,1.15f)*(blade*16*gEnv.carLights*mix(1.f,16.f,smooth(.06f,1.2f,foot)));else m.emit+=V3(1.5f,.05f,.03f)*(blade*5*gEnv.carLights*mix(1.f,24.f,smooth(.06f,1.2f,foot)));
  if(gEnv.hazard>0){float ph=u2f(hsh(s.in->seed,8u));float k=sqr(std::max(0.f,std::sin((gEnv.t*.62f+ph*.8f)*TAU)));m.emit+=V3(1.7f,.42f,.03f)*(blade*(ax>.55f?7.f:0.f)*k*gEnv.hazard);}}
 if(ty!=0&&gEnv.carLights>0){float r=std::max(0.f,1-std::fabs(o.y-(Hh-.35f))/std::max(.03f,foot*.5f))*std::min(1.f,.03f/std::max(.03f,foot*.5f));if(ty==1&&o.z<L-2)m.emit+=V3(.15f,.55f,1.3f)*(r*4*gEnv.carLights);}}
static void train(const Surf&s,Mtl&m){V3 o=s.obj;bool w=o.y>1.35f&&o.y<2.55f&&std::fabs(std::fabs(o.x)-0)>.9f;m.N=s.N;if(w){m.alb=V3(.01f);m.rough=.03f;m.f0=.05f;float c=fract(o.z/3.1f);m.emit=(c<.08f)?V3(0):kelvin(4600)*(.9f*gEnv.pw.at({s.P.x,s.P.z},3)*(.75f+.4f*h1((int)std::floor(o.z/3.1f),4)));}else{m.alb=V3(.55f,.57f,.6f);m.rough=.22f;m.metal=.3f;float l=std::max(0.f,1-std::fabs(o.y-1.05f)/std::max(.05f,s.foot));m.emit=V3(.2f,.6f,1.4f)*(l*3*gEnv.pw.at({s.P.x,s.P.z},3));}}
void reactorMaterial(const Surf&s,Mtl&m,bool sec);void stationMaterial(const Surf&s,Mtl&m,bool sec);
void evalMaterial(const Surf&s,Mtl&m,bool sec){
 m=Mtl();m.N=s.N;if(s.mat>=M_FACADE){facade(s,m,sec);return;}if(s.mat>=S_HULL){stationMaterial(s,m,sec);return;}if(s.mat>=R_CONCRETE){reactorMaterial(s,m,sec);return;}
 V3 tint=vmin(s.in->tint,V3(1));V2 c{s.P.x,s.P.z};auto PW=[&](){float e;return s.in->a>40?gEnv.pw.floorAt({s.in->m.p.x,s.in->m.p.z},s.P.y,s.in->a,s.in->seed,e):gEnv.pw.at(c,s.in->seed);};auto thin=[&](float w){return std::min(1.f,w/std::max(w,s.foot*.35f));};
 switch(s.mat){
 case M_CONCRETE:{float n=fbm({s.uv.x*.35f+s.P.y*.1f,s.uv.y*.35f},4);float st=smooth(.45f,.8f,fbm({s.uv.x*1.1f,s.uv.y*.12f},3));m.alb=V3(.22f,.225f,.23f)*(.7f+.6f*n)*(1-.35f*st);m.rough=.55f-.2f*gEnv.wet;float j=std::min(std::fabs(fract(s.uv.x/3.6f)-.5f)*3.6f,std::fabs(fract(s.uv.y/3.6f)-.5f)*3.6f);if(s.foot<.2f&&j<.015f)m.alb*=.45f;}break;
 case M_STEEL:m.alb=V3(.36f,.38f,.41f)*tint*(.85f+.3f*vnoise({s.uv.x*.7f,s.uv.y*.7f}));m.metal=.85f;m.rough=.3f;break;
 case M_DARK:m.alb=V3(.045f,.048f,.054f);m.metal=.5f;m.rough=.38f;break;
 case M_ROOF:{float n=fbm({s.uv.x*.2f,s.uv.y*.2f},3);m.alb=V3(.06f,.063f,.068f)*(.6f+.9f*n);m.rough=mix(.6f,.12f,smooth(.45f,.6f,n)*gEnv.wet);float p=PW();m.emit=V3(.7f,.8f,1)*(.012f*p*(n>.6f?1.5f:1));}break;
 case M_HELIPAD:{V2 u=s.uv;float r=length(u);float w=s.foot;m.alb=V3(.055f);m.rough=.18f;float k=line(r,8.6f,.35f,w);bool H=(std::fabs(std::fabs(u.x)-2.2f)<.6f&&std::fabs(u.y)<3.6f)||(std::fabs(u.y)<.6f&&std::fabs(u.x)<2.2f);if(H)k=1;m.alb=mix(m.alb,V3(.55f),k);float a=std::atan2(u.y,u.x)*24/TAU;float q=std::fabs(fract(a)-.5f)*TAU/24*r;float dt=std::exp(-(sqr((r-9.6f)/std::max(.16f,w*.5f))+sqr(q/std::max(.16f,w*.5f))))*thin(.3f);m.emit=V3(.35f,1.3f,.75f)*(dt*9*PW())+m.alb*V3(.8f,.9f,1.1f)*(.5f*PW());}break;
 case M_DECK:deck(s,m,sec);break;
 case M_GROUND:groundMaterial(s,m,sec);break;
 case M_LEDW:m.alb=V3(.05f);m.rough=.3f;if(s.in->a>40&&s.in->a<1200&&u2f(hsh(s.in->seed,61u))>.30f)break;m.emit=V3(1.0f,1.05f,1.18f)*(3.4f*PW()*mix(1.f,.28f,smooth(.25f,2.5f,s.foot)));break;
 case M_LEDB:m.alb=V3(.05f);m.rough=.3f;if(s.in->a>40&&s.in->a<1200&&u2f(hsh(s.in->seed,61u))>.30f)break;m.emit=(s.in->a>40?facadeAccent(s.in->seed):V3(.12f,.48f,1.25f))*(3.2f*PW()*mix(1.f,.28f,smooth(.25f,2.5f,s.foot)));break;
 case M_LEDA:m.alb=V3(.2f);m.emit=V3(1.3f,.75f,.32f)*(4.f*PW());break;
 case M_BEACON:{float ph=u2f(hsh(s.in->seed,21u));float k=smooth(.55f,1.f,std::sin((gEnv.t*.55f+ph)*TAU));m.alb=V3(.2f,.02f,.02f);m.emit=V3(1.7f,.07f,.04f)*(k*30*PW());}break;
 case M_SCREEN:{float w=s.in->tint.x,h=s.in->tint.y;m.alb=V3(.01f);m.rough=.12f;float p=gEnv.pw.at(c,s.in->seed);float x=gEnv.pw.mode==3?gEnv.pw.t-gEnv.pw.arrive(c,s.in->seed):9;if(p>0){V2 q=s.in->tint.z>0?V2{s.uv.x/w,s.uv.y/h}:s.uv;V3 I=screenImage(s.in->seed,q,w,h,s.foot);if(x<1.0f){float k=h1((int)(gEnv.t*24),(int)std::floor(q.y*14),s.in->seed&255);I=mix(V3(.3f,.6f,1.2f)*(k>.5f?.9f:.1f),I,smooth(.35f,1.f,x));}m.emit=I*(2.4f*p);}}break;
 case M_CLOCK:{ // the city clock: a ring display counting to zero hour. uv.x along ring (m), uv.y height (m); tint.x = height
  float h=s.in->tint.x,per=s.in->tint.y;float p=gEnv.pw.mode==0?1:gEnv.pw.at({0,0},7);m.alb=V3(.01f);m.rough=.1f;if(p>0){float ct=gEnv.clock;char b[32];int tot=(int)std::floor(std::fabs(ct));if(ct<0){int sleft=(int)std::ceil(-ct);int ss=60-sleft;snprintf(b,32,sleft<=0?"00:00:00":"23:59:%02d",std::max(0,ss));}else snprintf(b,32,"00:%02d:%02d",tot/60,tot%60);
   float x=fract((s.uv.x+(gEnv.t>63.8f?95.f:gEnv.t>50?47.f:-13.f))/per)*per;float asp;glyphText(b,{-1,0},0,asp);float th=h*.55f,tw=th*asp;float g=glyphText(b,{(x-per*.5f)/tw+.5f,(s.uv.y-h*.225f)/th},0,asp);float ed=std::min(s.uv.y,h-s.uv.y);float ln=ed<h*.035f?1.f:0;V3 col=ct<0&&ct>-5.2f?V3(1.6f,.55f,.25f):V3(.65f,1.05f,1.5f);m.emit=(col*(g*6.5f)+V3(.12f,.5f,1.3f)*(ln*3.5f)+V3(.01f,.025f,.06f))*p;}}break;
 case M_LAMP:m.alb=V3(.2f);m.emit=LAMPC*(26*gEnv.pw.at(c,s.in->seed));break;
 case M_ARCH:m.alb=V3(.1f);m.emit=V3(.16f,.52f,1.2f)*(5.f*gEnv.pw.at(c,s.in->seed)*mix(1.f,.4f,smooth(.1f,1.2f,s.foot)));break;
 case M_RAIL:m.alb=V3(.28f,.29f,.31f);m.metal=.7f;m.rough=.28f;break;
 case M_GLASSD:m.alb=V3(.012f,.015f,.018f);m.f0=.08f;m.rough=.03f;break;
 case M_LOUVRE:{float l=fract(s.uv.y/.4f);m.alb=V3(.12f,.125f,.13f)*(s.foot>.2f?.6f:(l<.5f?1.f:.2f));m.metal=.5f;m.rough=.45f;}break;
 case M_CARBODY:vehicle(s,m);break;
 case M_TYRE:m.alb=V3(.012f);m.rough=.6f;break;
 case M_TRAIN:train(s,m);break;
 case M_DRONE:{V3 o=s.obj;bool gl=o.y>.30f&&o.z>-.8f;m.alb=gl?V3(.01f):V3(.30f,.31f,.33f);m.metal=gl?0.f:.4f;m.rough=gl?.03f:.2f;float k=mix(1.f,1.25f,smooth(.15f,2.f,s.foot))*mix(.012f,1.f,gEnv.pw.mode>=2?gEnv.pw.at(c,s.in->seed):1.f);if(o.z>3.2f)m.emit=V3(1.f,1.05f,1.15f)*(7*k);else if(o.z<-3.3f)m.emit=V3(1.5f,.22f,.12f)*(1.6f*k);else if(std::fabs(o.y)<.07f)m.emit=V3(.15f,.55f,1.3f)*(2.2f*k);}break;
 case M_CONDUIT:{m.alb=V3(.05f);m.rough=.2f;m.metal=.5f;float x=s.uv.y;float k=gEnv.pulse;(void)x;m.emit=V3(.18f,.7f,1.6f)*(k*2);}break;
 case M_LANTERN:{float a=std::max(edgeMask(fract(s.uv.x/2.4f),.07f,s.foot/2.4f),edgeMask(fract(s.uv.y/2.4f),.07f,s.foot/2.4f));V3 col=facadeAccent(s.in->seed);col=mix(col,V3(1),.35f);m.alb=mix(V3(.02f),V3(.2f),a);m.rough=.1f;m.f0=.07f;m.emit=col*((1-a)*mix(.22f,.75f,sqr(u2f(hsh(s.in->seed,33u))))*PW()*(.55f+.45f*fract(s.uv.y/30)));}break;
 case M_RIBBON:{m.alb=V3(.03f);m.rough=.1f;float k=.5f+.5f*std::sin(s.uv.x*.05f-gEnv.t*1.7f);m.emit=mix(V3(.10f,.42f,1.25f),V3(.55f,.95f,1.4f),k)*(2.6f*PW());}break;
 }}
