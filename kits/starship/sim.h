#pragma once
#include "base.h"
// A small gas simulation: hot fuel bursts, expands, rolls and cools into smoke.
struct Vol{int n;int frames;vector<uint8_t>d,t;};// per frame n^3, density and temperature
struct Gas{int N;vector<float>u,v,w,p,q,T,D,a,b,c,dv,tu,tv,tw;float h;
 inline int id(int i,int j,int k)const{return i+N*(j+N*k);}
 static float sam(const vector<float>&f,int N,float x,float y,float z){x=clp(x,0,N-1.001f);y=clp(y,0,N-1.001f);z=clp(z,0,N-1.001f);int i=x,j=y,k=z;float a=x-i,b=y-j,c=z-k;const float*g=&f[i+N*(j+N*k)];int s=N,t=N*N;return ((g[0]*(1-a)+g[1]*a)*(1-b)+(g[s]*(1-a)+g[s+1]*a)*b)*(1-c)+((g[t]*(1-a)+g[t+1]*a)*(1-b)+(g[t+s]*(1-a)+g[t+s+1]*a)*b)*c;}
 void adv(const vector<float>&f,vector<float>&o,float dt,bool sharp){
#pragma omp parallel for
  for(int k=0;k<N;k++)for(int j=0;j<N;j++)for(int i=0;i<N;i++){int e=id(i,j,k);float x=i-dt*u[e]*N,y=j-dt*v[e]*N,z=k-dt*w[e]*N;o[e]=sam(f,N,x,y,z);}
  if(!sharp)return;static thread_local vector<float>r;vector<float>back(f.size());
#pragma omp parallel for
  for(int k=0;k<N;k++)for(int j=0;j<N;j++)for(int i=0;i<N;i++){int e=id(i,j,k);back[e]=sam(o,N,i+dt*u[e]*N,j+dt*v[e]*N,k+dt*w[e]*N);}
  vector<float>o2=o;
#pragma omp parallel for
  for(int k=1;k<N-1;k++)for(int j=1;j<N-1;j++)for(int i=1;i<N-1;i++){int e=id(i,j,k);float x=clp(i-dt*u[e]*N,0,N-2.f),y=clp(j-dt*v[e]*N,0,N-2.f),z=clp(k-dt*w[e]*N,0,N-2.f);int g=id(int(x),int(y),int(z));float lo=1e9,hi=-1e9;for(int q=0;q<8;q++){float s=f[g+(q&1)+((q>>1)&1)*N+(q>>2)*N*N];lo=min(lo,s);hi=max(hi,s);}o[e]=clp(o2[e]+.5f*(f[e]-back[e]),lo,hi);}}
 void project(int it){
#pragma omp parallel for
  for(int k=1;k<N-1;k++)for(int j=1;j<N-1;j++)for(int i=1;i<N-1;i++){int e=id(i,j,k);a[e]=.5f*N*(u[e+1]-u[e-1]+v[e+N]-v[e-N]+w[e+N*N]-w[e-N*N])-dv[e];}
  float h2=1.f/(N*N)*4;// wide stencil, matched to the central differences above
  for(int s=0;s<it;s++){for(int col=0;col<2;col++){
#pragma omp parallel for
   for(int k=2;k<N-2;k++)for(int j=2;j<N-2;j++)for(int i=2+((k/1+j+col)&1);i<N-2;i+=2){int e=id(i,j,k);float r=(p[e+2*0+1]+p[e-1]+p[e+N]+p[e-N]+p[e+N*N]+p[e-N*N]-a[e]*h2*.25f)/6;p[e]+=1.72f*(r-p[e]);}}}
#pragma omp parallel for
  for(int k=1;k<N-1;k++)for(int j=1;j<N-1;j++)for(int i=1;i<N-1;i++){int e=id(i,j,k);u[e]-=.5f*N*(p[e+1]-p[e-1]);v[e]-=.5f*N*(p[e+N]-p[e-N]);w[e]-=.5f*N*(p[e+N*N]-p[e-N*N]);}}
 Vol run(int n,uint32_t seed,int frames,float rise){N=n;size_t S=size_t(n)*n*n;for(auto*f:{&u,&v,&w,&p,&q,&T,&D,&a,&b,&c,&dv,&tu,&tv,&tw})f->assign(S,0);Rng g(seed);
  struct Bl{V c;float r,t0,s;V k;};vector<Bl>B;int nb=20;for(int i=0;i<nb;i++){float yy=1-2*(i+.5f)/nb,ph=i*2.399963f+g.r(-.35,.35);float rr=sqrtf(1-yy*yy);V d=nrm(V(rr*cosf(ph),yy,rr*sinf(ph))+V(g.r(-1,1),g.r(-1,1),g.r(-1,1))*.35f);float o=i==0?0:g.r(.030,.088);B.push_back({V(.5,.5,.5)+d*o,i==0?.058f:g.r(.018,.044),i==0?0:g.r(0,.16),g.r(.7,1.2),d*g.r(.45,1.45)});}
  Vol V0;V0.n=n;V0.frames=frames;V0.d.resize(S*frames);V0.t.resize(S*frames);const int sub=3;float dt=1/24.f/sub;float tm=0;
  for(int f=0;f<frames;f++){for(int s=0;s<sub;s++,tm+=dt){
#pragma omp parallel for
    for(int k=0;k<N;k++)for(int j=0;j<N;j++)for(int i=0;i<N;i++){int e=id(i,j,k);V x((i+.5f)/N,(j+.5f)/N,(k+.5f)/N);dv[e]=0;for(auto&bb:B){float age=tm-bb.t0;if(age<0||age>.17f)continue;V d=x-bb.c;float nz=(vn(d*46.f+V(seed%97,3,1))-.5f)*.8f+(vn(d*105.f+V(1,seed%53,1))-.5f)*.4f;float r=len(d)/(bb.r*(1+nz*.75f));if(r<1){float m=1-r*r;T[e]=max(T[e],(.75f+.45f*m)*bb.s);D[e]=max(D[e],.9f);dv[e]+=m*36.f*bb.s*(1-age/.17f);u[e]+=bb.k.x*dt*9*m;v[e]+=bb.k.y*dt*9*m;w[e]+=bb.k.z*dt*9*m;}}
     if(tm<.5f)dv[e]+=T[e]*2.4f*expf(-tm*4);}
    // swirl
#pragma omp parallel for
    for(int k=1;k<N-1;k++)for(int j=1;j<N-1;j++)for(int i=1;i<N-1;i++){int e=id(i,j,k);float wx=(w[e+N]-w[e-N])-(v[e+N*N]-v[e-N*N]),wy=(u[e+N*N]-u[e-N*N])-(w[e+1]-w[e-1]),wz=(v[e+1]-v[e-1])-(u[e+N]-u[e-N]);a[e]=wx;b[e]=wy;c[e]=wz;q[e]=sqrtf(wx*wx+wy*wy+wz*wz);}
    float eps=.085f*expf(-tm*.5f)+.03f;
#pragma omp parallel for
    for(int k=2;k<N-2;k++)for(int j=2;j<N-2;j++)for(int i=2;i<N-2;i++){int e=id(i,j,k);if(D[e]<.004f)continue;V n(q[e+1]-q[e-1],q[e+N]-q[e-N],q[e+N*N]-q[e-N*N]);float l=len(n)+1e-5f;n=n/l;V o(a[e],b[e],c[e]);V F=cross(n,o)*eps;V x((i+.5f)/N,(j+.5f)/N,(k+.5f)/N);float tb=(.35f+T[e])*min(1.f,D[e]*2)*expf(-tm*1.3f)*.72f;u[e]+=F.x*.5f+tb*dt*(13*(vn(x*11.f+V(tm*3,0,seed%31))-.5f)+22*(vn(x*23.f+V(tm*5,0,seed%31))-.5f));v[e]+=F.y*.5f+dt*rise*T[e]+tb*dt*(13*(vn(x*11.f+V(9,tm*3,seed%31))-.5f)+22*(vn(x*23.f+V(9,tm*5,seed%31))-.5f));w[e]+=F.z*.5f+tb*dt*(13*(vn(x*11.f+V(seed%31,7,tm*3))-.5f)+22*(vn(x*23.f+V(seed%31,7,tm*5))-.5f));}
    project(34);
    adv(u,tu,dt,false);adv(v,tv,dt,false);adv(w,tw,dt,false);swap(tu,q);swap(u,q);swap(v,tv);swap(w,tw);q.swap(tu);
    // the velocity just advanced itself; use it to carry heat and smoke
    adv(T,a,dt,tm<1.1f);adv(D,b,dt,tm<1.1f);swap(T,a);swap(D,b);
    float dr=expf(-dt*(1.1f+.5f*tm));double mu=0,mv=0,mw=0,ms=1e-6;for(size_t e=0;e<S;e+=3){float m=D[e];mu+=u[e]*m;mv+=v[e]*m;mw+=w[e]*m;ms+=m;}float cu=mu/ms,cv=mv/ms,cw=mw/ms;
#pragma omp parallel for
    for(size_t e=0;e<S;e++){float t=T[e];T[e]=max(0.f,t-dt*(.42f*t+1.0f*t*t*t+.05f));D[e]*=1-dt*.16f;u[e]=(u[e]-cu)*dr;v[e]=(v[e]-cv)*dr;w[e]=(w[e]-cw)*dr;}
#pragma omp parallel for
    for(int k=0;k<N;k++)for(int j=0;j<N;j++)for(int i=0;i<N;i++){float m=min(min(min(i,N-1-i),min(j,N-1-j)),min(k,N-1-k))/float(N);if(m<.09f){float f=sst(.01,.09,m);D[id(i,j,k)]*=mix(.90f,1,f);T[id(i,j,k)]*=mix(.90f,1,f);}}}
   uint8_t*pd=&V0.d[S*f],*pt=&V0.t[S*f];
#pragma omp parallel for
   for(size_t e=0;e<S;e++){pd[e]=clp(D[e]*200,0,255);pt[e]=clp(T[e]*190,0,255);}}
  return V0;}
};
