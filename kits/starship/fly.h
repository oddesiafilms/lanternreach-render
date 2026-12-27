#pragma once
// ================= flight model 2: a small flight simulator. Each ship has to roll, then pull, to turn. =================
const float FA=26.0f,FB=41.0f,FT0=23.5f,FHZ=120;const int FN=int(19*120);
static int gMode=-1; // while a picture is drawn: 1 in the second half, 0 before it, so the shutter never mixes the two
inline bool flyOn(float t){return t>=FA&&(gMode<0?t<FB:gMode==0);}
inline float n1(float x,int s){int i=floorf(x);float f=x-i;f=f*f*(3-2*f);return mix(h01(i,s,71),h01(i+1,s,71),f)*2-1;}
inline V gau(const vector<V>&a,int n,float sg){int R=int(sg*FHZ*3);V s;float w=0;for(int k=-R;k<=R;k+=2){int m=min(max(n+k,0),(int)a.size()-1);float g=expf(-k*k/(2*sg*sg*FHZ*FHZ));s+=a[m]*g;w+=g;}return s/w;}
inline V smp(const vector<V>&a,float t){float f=clp((t-FT0)*FHZ,1,a.size()-3);int n=f;float u=f-n;V p=a[n-1],b=a[n],c=a[n+1],d=a[n+2];return b+(c-p)*(.5f*u)+(p*2-b*5+c*4-d)*(.5f*u*u)+(b*3-p-c*3+d)*(.5f*u*u*u);}
inline float smf(const vector<float>&a,float t){float f=clp((t-FT0)*FHZ,0,a.size()-2);int n=f;return mix(a[n],a[n+1],f-n);}
// distance flown along the route, at jet speed
inline float ZT(float t){static vector<float>T;static bool ok=false;const float A=16,H=60;if(!ok){
#pragma omp critical(zt)
  if(!ok){static const Crv S{{16,27,30.2f,31.6f,33.2f,35,36.5f,38,44},{385,385,400,372,325,308,350,372,372}};vector<float>q(int(30*H));int k0=int((27-A)*H);q[k0]=430;auto sp=[&](float z){float dx=(fx(z+5)-fx(z-5))/10,dy=z>5?(Yz(z+5)-Yz(z-5))/10:0;return 1/sqrtf(1+dx*dx+dy*dy);};for(int k=k0+1;k<(int)q.size();k++)q[k]=q[k-1]+S(A+k/H)*sp(q[k-1])/H;for(int k=k0-1;k>=0;k--)q[k]=q[k+1]-S(A+k/H)*sp(q[k+1])/H;T=q;ok=true;}}
  float f=clp((t-A)*H,0,T.size()-2);int n=f;return mix(T[n],T[n+1],f-n);}
inline V lane(float z,float ox,float oy){float s=(fx(z+6)-fx(z-6))/12,c=1/sqrtf(1+s*s);float y=mix(57.f,Yz(max(z,6.f)),sst(1350,1950,z));return V(fx(z)+ox*c,y+oy,z-ox*s*c);}
// where each ship wants to be
inline V guide(int i,float t){
  auto at=[&](float tau,float ox,float oy){return lane(ZT(t+tau),ox,oy);};
  static const Crv hx{{23,27.0f,27.9f,28.9f,29.75f,30.6f,31.5f,32.35f,33.2f,34.05f,34.9f,35.7f,36.5f,37.3f,38.1f,38.9f,39.8f},{0,-4,16,-10,26,-24,12,-24,24,-8,14,-24,14,-14,25,-24,16}},
                   hy{{23,27.0f,28.0f,29.0f,29.9f,30.8f,31.7f,32.6f,33.5f,34.4f,35.3f,36.1f,37.0f,37.8f,38.7f,39.8f},{2,6,-2,3,9,-3,3,-4,8,2,10,-8,6,-6,12,0}},
                   hs{{23,31.2f,32.3f,34.2f,35.0f,36.4f,37.4f,41},{0,0,.035f,.0f,-.035f,.045f,.0f,.03f}};
  auto jk=[&](float f,float A,int s){return A*n1(t*f+s*13.7f,s)*1.25f;};
  switch(i){
   case HERO:return at(hs(t),hx(t),hy(t));
   case G1:{float u=max(0.f,t-30.9f);return at(-.12f,-34+jk(.8f,12,31)-70*u*u,9+jk(.7f,5,32)+95*u*u);}
   case G2:{float u=max(0.f,t-29.5f);return at(-.17f,33+jk(.8f,10,33)+80*u*u,5+jk(.7f,5,34)+75*u*u);}
   case E1:return at(mix(-.25f,-.105f,sst(32,35,t)),7+jk(1.05f,27,41),9+jk(.95f,12,42));
   case E2:return at(mix(-.33f,-.150f,sst(32.5f,35.5f,t)),-9+jk(1.0f,26,43),2+jk(.9f,12,44));
   case E3:return at(mix(-.55f,-.135f,sst(34.4f,37.6f,t)),9+jk(.95f,25,45),25+jk(.9f,11,46));
   case E4:{float u=max(0.f,t-29.9f);return at(-.85f,-28+jk(.8f,14,47)-60*u*u,24+30*u*u);}
   case E5:return at(-1.3f,18+jk(.8f,14,48),30);
   default:return at(-1.8f,0,44);}}
struct Trk{vector<V>C,W,F,U;vector<float>G,TH;};
inline const Trk&trk(int i){static Trk T[NS];static bool ok=false;if(!ok){
#pragma omp critical(flytable)
  if(!ok){for(int s=0;s<NS;s++){Trk&k=T[s];vector<V>raw(FN+90),g(FN+90);for(int n=0;n<FN+90;n++)raw[n]=guide(s,FT0+n/FHZ);for(int n=0;n<FN+90;n++)g[n]=gau(raw,n,.13f);
    k.C.resize(FN);k.W.resize(FN);k.F.resize(FN);k.U.resize(FN);k.G.assign(FN,0);k.TH.assign(FN,1);
    auto Gd=[&](float n){int a=min(max(int(n),0),FN+88);return mix(g[a],g[a+1],clp(n-a));};
    V p=g[0],v=(g[4]-g[0])*(FHZ/4),u(0,1,0);float w=0,ld=0,th=1;const float L=.36f;const int SUB=3;float dt=1/(FHZ*SUB);
    float gmax=s<=G2?270:250;
    for(int n=0;n<FN;n++){for(int q=0;q<SUB;q++){float m=n+q/(float)SUB;V f=nrm(v);V tg=Gd(m+L*FHZ),t2=Gd(m+L*FHZ+4);V vt=(t2-tg)*(FHZ/4);
        V need=(tg-p-v*L)*(2/(L*L))*.80f+(vt-v)*(1/L)*.45f;V ap=need-f*dot(need,f);float al=len(ap);if(al>gmax)ap=ap*(gmax/al);
        float along=clp(dot(tg-p-v*L,f)*3.2f+dot(vt-v,f)*1.5f,-120,120);V LV=ap+V(0,14,0);V du=nrm(LV+V(0,30,0));du=nrm(du-f*dot(du,f));u=nrm(u-f*dot(u,f));
        float err=atan2f(dot(cross(u,du),f),dot(u,du));float wc=clp(err*10.5f,-5.9f,5.9f);w+=clp(wc-w,-46*dt,46*dt);u=rotAxis(f,w*dt)*u;V r=cross(u,f);
        float nc=clp(dot(LV,u),-40,gmax);ld+=(nc-ld)*min(1.f,dt/.055f);float sd=clp(dot(LV,r)*.30f,-45,45);v+=(u*ld+r*sd-V(0,14,0)+f*along)*dt;p+=v*dt;th+=(clp(1+along/70,.45f,1.9f)-th)*min(1.f,dt/.10f);}
      V f=nrm(v);V fn=nrm(f+u*(ld/270*.13f));V un=nrm(u-fn*dot(u,fn));Fr fr=chart(p);k.C[n]=p;k.W[n]=fr.o;float t=n/FHZ,bf=sst(90,250,fabsf(ld));V r=cross(un,fn);fn=nrm(fn+r*(.0035f*bf*n1(t*13,s*7+1)+.0025f*n1(t*2.1f,s*7+2))+un*(.0040f*bf*n1(t*15,s*7+3)+.0025f*n1(t*2.3f,s*7+4)));un=nrm(un+r*(.016f*bf*n1(t*11,s*7+5)+.010f*n1(t*2.7f,s*7+6)));
      k.F[n]=fr.m*fn;k.U[n]=fr.m*un;k.G[n]=ld/9.8f;k.TH[n]=th;}}
   ok=true;}}
  return T[i];}
inline void flyPose(int i,float t,V&p,M3&m,V&vel){const Trk&k=trk(i);p=smp(k.W,t);vel=(smp(k.W,t+.012f)-smp(k.W,t-.012f))/.024f;V f=nrm(smp(k.F,t)),u=smp(k.U,t);V r=nrm(cross(u,f));m={r,cross(f,r),f};}
inline float flyG(int i,float t){return smf(trk(i).G,t);}
inline float flyTh(int i,float t){return smf(trk(i).TH,t);}
struct CamT{vector<V>P,D,U;vector<float>S;};
inline const CamT&camT(){static CamT T;static bool ok=false;if(!ok){
#pragma omp critical(flycam)
  if(!ok){ // seconds ahead of (+) or behind (-) the hero
    static const Crv tau{{23.5f,25.f,26.f,27.f,27.7f,28.95f,29.7f,30.5f,31.6f,33.0f,34.4f,35.5f,36.6f,37.7f,39,42},{.11f,.125f,.160f,.260f,.300f,.0f,-.25f,-.40f,-.39f,-.31f,-.235f,-.225f,-.30f,-.215f,-.20f,-.20f}},xo{{22,27,28.95f,29.8f,30.8f,32,33.2f,34.4f,35.8f,37,38.4f,40},{38,38,40,30,10,-14,12,-10,16,-12,14,-6}},yo{{22,27,28.95f,29.8f,30.8f,31.7f,32.6f,34,36,38,40},{0,0,-1,3,10,17,17,1,-7,-8,-6}};
    T.P.resize(FN);T.D.resize(FN);T.U.resize(FN);T.S.assign(FN,0);vector<V>raw(FN),want(FN),up(FN);
    for(int n=0;n<FN;n++){float t=FT0+n/FHZ,lg=0;if(t<28.6f){int m=min(n+12,FN-1);lg=(ZT(t+(m-n)/FHZ)-trk(HERO).C[m].z)*(1-sst(27.0f,28.6f,t));}V c=lane(ZT(t+tau(t))-lg,xo(t),yo(t));raw[n]=wallC(c,99);}
    for(int n=0;n<FN;n++)T.P[n]=chart(gau(raw,n,.20f)).o;
    for(int it=0;it<3;it++){vector<V>pu(FN);for(int n=0;n<FN;n++)for(int s=0;s<=E5;s++){V d=T.P[n]-trk(s).W[n];float l=len(d),D=s==HERO?24.f:17.f;if(l<D)pu[n]+=d*((D-l)/max(l,.5f));}for(int n=0;n<FN;n++)T.P[n]+=gau(pu,n,.16f)*1.25f;}
    for(int n=0;n<FN;n++){float t=FT0+n/FHZ;auto sh=[&](int s,float a){return smp(trk(s).W,min(t+a,FT0+(FN-4)/FHZ));};int m=min(n+int(.10f*FHZ),FN-1);float g=.20f*sst(31.5f,32.5f,t);V a=sh(HERO,.10f);{V cr=chart(lane(ZT(t+.10f),0,3)).o;a=mix(a,cr,.52f*sst(29.6f,30.8f,t));}V b=sh(E1,.10f)*.5f+sh(E2,.10f)*.5f;want[n]=nrm(mix(a,b,g)-T.P[m]);
      int A=max(n-20,0),B=min(n+20,FN-1),C=(A+B)/2;float h=(B-A)*.5f/FHZ;V ac=(T.P[B]-T.P[C]*2+T.P[A])/(h*h);V u=nrm(T.P[n]-PC);ac=ac-want[n]*dot(ac,want[n]);ac=ac-u*dot(ac,u);float l=len(ac);if(l>90)ac=ac*(90/l);up[n]=nrm(u*62.f+ac*.36f);
      float b0=0;for(int s=0;s<=E5;s++){float d=len(smp(trk(s).W,t)-T.P[n]);b0+=1/(1+powf(d/26,2.f));}T.S[n]=min(b0,1.6f);}
    // the operator swings to follow, but cannot turn infinitely fast
    V d=want[0],w;const float om=9.5f,ze=.80f;for(int n=0;n<FN;n++){float dt=1/FHZ;V a=(want[n]-d)*(om*om)-w*(2*ze*om);w+=a*dt;float l=len(w);if(l>3.6f)w=w*(3.6f/l);d=nrm(d+w*dt);T.D[n]=d;}
    for(int n=0;n<FN;n++)T.U[n]=nrm(gau(up,n,.20f));
    vector<float>s2(FN);float e=0;for(int n=0;n<FN;n++){e=max(T.S[n],e*expf(-1/(FHZ*.38f)));s2[n]=e;}T.S.swap(s2);ok=true;}}
  return T;}
inline Cam flyCam(float t){const CamT&T=camT();Cam c;c.p=smp(T.P,t);V d=nrm(smp(T.D,t)),u=smp(T.U,t);V r=nrm(cross(u,d)),q=cross(d,r);
  float k=1+.35f*sst(29.5f,31,t),b=smf(T.S,t);b=clp(b-.16f,0,1.3f);
  float hx=(.0042f*n1(t*1.3f,1)+.0020f*n1(t*4.3f,2)+.0009f*n1(t*12.3f,3))*k+b*(.0045f*n1(t*17,11)+.0030f*n1(t*27,12)),hy=(.0040f*n1(t*1.2f,4)+.0020f*n1(t*4.7f,5)+.0010f*n1(t*13.7f,6))*k+b*(.0050f*n1(t*18.5f,13)+.0030f*n1(t*29,14)),hr=(.012f*n1(t*1.0f,7)+.004f*n1(t*3.9f,8))*k+b*.007f*n1(t*15,15);
  d=nrm(d+r*hx+q*hy);c.look=c.p+d*100;c.up=nrm(q+r*hr);c.fov=mix(50,66,sst(29.6f,31.5f,t));return c;}
