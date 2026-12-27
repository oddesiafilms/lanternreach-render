#pragma once
// ================= the target: a red desert world with spiral dust storms, a warm haze, a faint dust ring and one small moon =================
struct PlB{V X,Y;V sl;};
// height of the land in planet coordinates (unit sphere)
static float dHgt(V m,V w0){float a=fbm(m*1.3f+w0*1.2f+V(4,4,1),7),rg=1-fabsf(fbm(m*3.4f+w0*2.2f+V(1,6,2),6)-.48f)*5.f;return a*1.0f+.16f*max(rg,0.f);}
// winds: turn the point around each storm centre, more the closer it is
static V windm(V n,float&eye){static const struct{V c;float s,a;}ST[]={{nrm(V(.30f,.26f,-.88f)),.30f,4.6f},{nrm(V(-.50f,.42f,-.72f)),.22f,-3.8f},{nrm(V(.05f,-.62f,-.76f)),.24f,3.4f}};eye=0;V q=n;for(auto&s:ST){float d=len(n-s.c)/s.s;if(d>3.2f)continue;float k=expf(-d*d*.55f);q=rotAxis(s.c,s.a*k*(1/(1+d*1.3f))*1.9f)*q;eye=max(eye,expf(-d*d*1.1f));}return q;}
static void planetCol(V d,float px,V&c){const V X=nrm(cross(BPd,V(0,1,0))),Y=cross(X,BPd);float cs=dot(d,BPd);if(cs<cosf(BPr*3.4f))return;float sB=sinf(BPr),u=dot(d,X)/sB,v=dot(d,Y)/sB,r2=u*u+v*v,r=sqrtf(r2);
 V ls=nrm(SUN-BPd*.80f);V sl(dot(ls,X),dot(ls,Y),dot(ls,BPd));float qs=(u*sl.x+v*sl.y)/max(r,1e-3f);bool body=r<1;
 if(body){float mu=sqrtf(1-r2);V n(u,v,-mu);float ns=dot(n,sl);float eye;V nw=windm(n,eye);V m=n*2.1f+V(3.7f,1.4f,5.2f),mw=nw*2.1f+V(3.7f,1.4f,5.2f);
  V w0(fbm(m*.9f+V(2,1,7),4)-.5f,fbm(m*.9f+V(8,3,1),4)-.5f,fbm(m*.9f+V(4,9,2),4)-.5f);w0=w0*2.f;
  float h=dHgt(m,w0);V T=nrm(sl-n*ns);const float e=.012f;float h1=dHgt(m+T*(e*2.1f),w0);float rel=(h-h1)/e; // slope toward the light
  float t1=sst(.42f,.60f,h),t2=fbm(m*2.6f+w0*2.4f+V(7,1,3),7),t3=fbm(V(m.x*2.f,m.y*9.f,m.z*2.f)+w0*3.f,6);
  V rust(.215f,.040f,.014f),red(.365f,.080f,.026f),ochre(.430f,.160f,.050f),sand(.450f,.225f,.100f),rock(.058f,.022f,.020f);
  V a=mix(rust,red,sst(.36f,.54f,t2));a=mix(a,ochre,t1*sst(.44f,.64f,t3)*.85f);a=mix(a,sand,sst(.62f,.76f,h)*.55f);a=mix(a,rock,sst(.45f,.36f,h)*.50f*(.5f+.5f*t2));a=a*(.74f+.56f*fbm(m*17.f+w0*4.f,5));{float l=dot(a,V(.3f,.59f,.11f));a=mix(V(l*1.12f,l*.98f,l*.90f),a,.84f);}
  float cren=clp(.90f+rel*.34f,.42f,1.45f);
  // dust: long streaks pulled along the winds, thick round the storm eyes
  V sw=mw*1.25f+w0*1.1f;V w1(fbm(sw*1.7f,5)-.5f,fbm(sw*1.7f+V(5,1,3),5)-.5f,fbm(sw*1.7f+V(2,8,4),5)-.5f);float cl=fbm(sw*1.5f+w1*2.6f,9),fin=fbm(V(mw.x*7.f,mw.y*7.f,mw.z*7.f)+w1*7.f,6);float dc=sst(.505f-.095f*eye,.760f-.07f*eye,cl+.40f*(fin-.46f));float thick=sst(.60f,.76f,cl+.30f*(fin-.46f)+.05f*eye);
  float cl2=fbm((sw+T*.030f)*1.5f+w1*2.6f,6),sh=clp(1+(cl-cl2)*7.f,.45f,1.5f);float shd=sst(.52f,.70f,cl2);
  V dust=mix(V(.430f,.200f,.092f),V(.600f,.405f,.262f),thick);a=a*(1-.42f*shd*(1-dc));
  float day=sst(-.10f,.20f,ns);V sun=mix(V(1.10f,.36f,.13f),V(1.f,.93f,.84f),sst(.02f,.42f,ns));float li=max(ns,0.f)*1.02f+.035f*day;
  V k=a*sun*(li*cren*1.10f);k=mix(k,dust*sun*(li*sh*.92f),dc*.74f);
  float hz=powf(1-mu,2.3f);k=mix(k,V(.86f,.42f,.20f)*sun*(li*.62f+.02f*day),clp(.03f+.55f*hz));
  // a few settlements on the dark side
  float nt=1-sst(-.12f,.02f,ns);if(nt>0){auto rdg=[&](V q,int o,float w){return powf(clp(1-fabsf(fbm(q,o)-.485f)*w),2.f);};float dn=sst(.54f,.66f,fbm(m*3.1f+V(1,7,3),6)),w2=rdg(m*26.f+w0*3.f,4,34.f),s1=powf(vn(m*330.f+V(4,1,8)),14.f),s4=powf(vn(m*130.f+V(9,2,3)),20.f);k+=V(1,.68,.36)*((.045f*w2+2.6f*s1+6.f*s4)*(.02f+dn)*(1-dc)*(.35f+.65f*mu)*.80f*nt);k+=V(.0030,.0014,.0010)*nt;}
  c=k;}
 // air: warm haze hugging the edge, and wisps of dust being pulled off it
 float e=r-1;if(e>-.004f){float g=expf(-max(e,0.f)*95)*.80f+expf(-max(e,0.f)*24)*.20f;float lit=sst(-.42f,.42f,qs);float edge=sst(-.004f,.001f,e);c+=mix(V(.55,.13,.03),V(.95,.53,.25),sst(-.1f,.45f,qs))*(g*.40f*lit*edge);
  if(e<.42f&&e>0){V q(u,v,0);V s0=q*2.3f;V w(fbm(s0+V(3,1,2),4)-.5f,fbm(s0+V(7,4,9),4)-.5f,0);float an=atan2f(v,u);float f=1-fabsf(fbm(V(cosf(an)*2.2f,sinf(an)*2.2f,r*3.4f)+w*2.2f,6)-.48f)*8.f;float wi=powf(max(f,0.f),2.2f)*expf(-e*9.f)*sst(.50f,.66f,fbm(V(cosf(an)*1.6f,sinf(an)*1.6f,4.f),4));c+=V(.62,.40,.24)*(wi*.13f*lit*edge);}}
 // ring of dust and grit, thin and broken, passing behind and in front
 {const V RN=nrm(V(.30f,.86f,.36f));float D=1/sB;V ro(0,0,-D),rd(dot(d,X),dot(d,Y),cs);float dn=dot(rd,RN);if(fabsf(dn)>1e-4f){float t=-dot(ro,RN)/dn;V P=ro+rd*t;float R=len(P);if(t>0&&R>1.45f&&R<2.7f){bool behind=body&&P.z>-sqrtf(max(0.f,1-r2));if(!behind){float b=fbm(V(R*7.f,2,1),4);float dens=sst(1.45f,1.60f,R)*(1-sst(2.2f,2.7f,R))*sst(.36f,.60f,b);float A=atan2f(dot(P,cross(RN,V(0,0,1))),P.z);dens*=.25f+1.1f*sst(.38f,.66f,fbm(V(cosf(A)*1.8f,sinf(A)*1.8f,R*1.5f),5));float gr=vn(V(P.x*90,P.y*90,P.z*90)),g2=vn(V(P.x*210,P.y*210,P.z*210));dens*=.35f+2.2f*powf(gr,5.f)*2.f+3.f*powf(g2,9.f);
    float pl=dot(P,sl);V cr=P-sl*pl;float shw=pl<0&&len(cr)<1?.06f:1.f;c+=V(.60,.43,.29)*(dens*.030f*shw);}}}}
 // moon
 {const V mc(1.62f,.66f,0);const float mr=.066f;float x=(u-mc.x)/mr,y=(v-mc.y)/mr,q=x*x+y*y;if(q<1){V n(x,y,-sqrtf(1-q));float ns=max(dot(n,sl),0.f);float t=fbm(n*3.f+V(2,5,1),6),cr=vn(n*6.f+V(3,3,1));c=V(.36,.30,.26)*((.45f+.9f*t)*(.8f+.3f*cr)*ns*1.5f)+V(.004,.003,.003);}}}
