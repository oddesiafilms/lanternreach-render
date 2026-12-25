#include "mesh.h"
void Mesh::box(const Xf&x,V3 h,int m,bool bottom){
 V3 c[8];for(int i=0;i<8;i++)c[i]=x.pt({(i&1?h.x:-h.x),(i&2?h.y:-h.y),(i&4?h.z:-h.z)});
 float X=2*h.x,Y=2*h.y,Z=2*h.z;auto Q=[&](int a,int b,int d,int e,float w,float t){quad(c[a],c[b],c[d],c[e],m,{0,0},{w,0},{w,t},{0,t});};
 Q(4,5,7,6,X,Y);Q(1,0,2,3,X,Y);Q(5,1,3,7,Z,Y);Q(0,4,6,2,Z,Y);Q(6,7,3,2,X,Z);if(bottom)Q(0,1,5,4,X,Z);}
void Mesh::bbox(const Xf&x,V3 h,float b,int m){
 b=std::min(b,.49f*std::min(h.x,std::min(h.y,h.z))*2);V3 i=h-V3(b);
 // six faces inset + edge chamfers + corners
 auto F=[&](V3 a,V3 bb,V3 c,V3 d){quad(x.pt(a),x.pt(bb),x.pt(c),x.pt(d),m);};
 for(int s=-1;s<=1;s+=2){float S=s;
  if(s>0){F({-i.x,-i.y,h.z},{i.x,-i.y,h.z},{i.x,i.y,h.z},{-i.x,i.y,h.z});F({h.x,-i.y,i.z},{h.x,-i.y,-i.z},{h.x,i.y,-i.z},{h.x,i.y,i.z});F({-i.x,h.y,i.z},{i.x,h.y,i.z},{i.x,h.y,-i.z},{-i.x,h.y,-i.z});}
  else{F({i.x,-i.y,-h.z},{-i.x,-i.y,-h.z},{-i.x,i.y,-h.z},{i.x,i.y,-h.z});F({-h.x,-i.y,-i.z},{-h.x,-i.y,i.z},{-h.x,i.y,i.z},{-h.x,i.y,-i.z});F({-i.x,-h.y,-i.z},{i.x,-h.y,-i.z},{i.x,-h.y,i.z},{-i.x,-h.y,i.z});}
  for(int t=-1;t<=1;t+=2){float T=t;auto E=[&](V3 a,V3 bb,V3 c,V3 d,V3 out){V3 n=cross(bb-a,d-a);if(dot(n,out)<0)F(d,c,bb,a);else F(a,bb,c,d);};
   E({S*h.x,-i.y,T*i.z},{S*i.x,-i.y,T*h.z},{S*i.x,i.y,T*h.z},{S*h.x,i.y,T*i.z},{S,0,T});
   E({S*h.x,T*i.y,-i.z},{S*i.x,T*h.y,-i.z},{S*i.x,T*h.y,i.z},{S*h.x,T*i.y,i.z},{S,T,0});
   E({-i.x,S*h.y,T*i.z},{-i.x,S*i.y,T*h.z},{i.x,S*i.y,T*h.z},{i.x,S*h.y,T*i.z},{0,S,T});}}
 for(int k=0;k<8;k++){float sx=k&1?1:-1,sy=k&2?1:-1,sz=k&4?1:-1;V3 a(sx*h.x,sy*i.y,sz*i.z),bb(sx*i.x,sy*h.y,sz*i.z),c(sx*i.x,sy*i.y,sz*h.z);V3 n=cross(bb-a,c-a);if(dot(n,V3(sx,sy,sz))<0)std::swap(bb,c);n=norm(x.dir(cross(bb-a,c-a)));uint32_t v=vert(x.pt(a),n,{0,0});vert(x.pt(bb),n,{0,0});vert(x.pt(c),n,{0,0});tri(v,v+1,v+2,m);}
}
static Xf along(V3 a,V3 b,V3 up){V3 d=norm(b-a);if(std::fabs(dot(d,up))>.98f)up=std::fabs(d.x)<.9f?V3(1,0,0):V3(0,0,1);return xfFrame(d,up,(a+b)*.5f);}
void Mesh::beam(V3 a,V3 b,float w,float h,int m,V3 up){box(along(a,b,up),{w*.5f,h*.5f,length(b-a)*.5f},m);}
void Mesh::ibeam(V3 a,V3 b,float w,float h,float t,int m,V3 up){Xf x=along(a,b,up);float L=length(b-a)*.5f;Xf q=x;q.p=x.p+x.y*(h*.5f-t*.5f);box(q,{w*.5f,t*.5f,L},m);q.p=x.p-x.y*(h*.5f-t*.5f);box(q,{w*.5f,t*.5f,L},m);box(x,{t*.5f,h*.5f-t,L},m);}
void Mesh::cyl(V3 a,V3 b,float r0,float r1,int seg,int m,bool caps){V3 d=norm(b-a),t,s;basis(d,t,s);float L=length(b-a),sl=(r0-r1)/std::max(L,1e-6f);std::vector<V3> A,B;
 for(int i=0;i<seg;i++){float q0=TAU*i/seg,q1=TAU*(i+1)/seg;V3 e0=t*std::cos(q0)+s*std::sin(q0),e1=t*std::cos(q1)+s*std::sin(q1);V3 n0=norm(e0+d*sl),n1=norm(e1+d*sl);
  quadS(a+e0*r0,a+e1*r0,b+e1*r1,b+e0*r1,n0,n1,n1,n0,m,{q0*r0,0},{q1*r0,0},{q1*r0,L},{q0*r0,L});if(caps){A.push_back(a+t*(r0*std::cos(-q0))+s*(r0*std::sin(-q0)));B.push_back(b+e0*r1);}}
 if(caps){if(r0>1e-5f)poly(A,m);if(r1>1e-5f)poly(B,m);}}
void Mesh::poly(const std::vector<V3>&p,int m){if(p.size()<3)return;V3 n(0),c(0);for(size_t i=0;i<p.size();i++){n+=cross(p[i],p[(i+1)%p.size()]);c+=p[i];}c=c/(float)p.size();n=norm(n);V3 t,b;basis(n,t,b);
 uint32_t o=vert(c,n,{dot(c,t),dot(c,b)});uint32_t f=(uint32_t)P.size();for(auto&q:p)vert(q,n,{dot(q,t),dot(q,b)});for(size_t i=0;i<p.size();i++)tri(o,f+i,f+(i+1)%p.size(),m);}
void Mesh::tube(const std::vector<V3>&p,float r,int seg,int m,bool closed){int n=p.size();if(n<2)return;V3 t,b;V3 d=norm(p[1]-p[0]);basis(d,t,b);std::vector<uint32_t> prev;float L=0;
 for(int i=0;i<n+(closed?1:0);i++){int k=i%n;V3 dn=norm(p[closed?(k+1)%n:std::min(k+1,n-1)]-p[closed?(k+n-1)%n:std::max(k-1,0)]);t=norm(t-dn*dot(t,dn));b=cross(dn,t);if(i)L+=length(p[k]-p[(i-1)%n]);std::vector<uint32_t> cur;
  for(int j=0;j<=seg;j++){float a=TAU*j/seg;V3 e=t*std::cos(a)+b*std::sin(a);cur.push_back(vert(p[k]+e*r,e,{a*r,L}));}
  if(i)for(int j=0;j<seg;j++){tri(prev[j],prev[j+1],cur[j+1],m);tri(prev[j],cur[j+1],cur[j],m);}prev=cur;}}
void Mesh::lathe(const std::vector<V2>&pr,int seg,int m,const Xf&x,float a0,float a1,bool sm){int n=pr.size();float L=0;
 std::vector<V2> nn(n);for(int i=0;i<n;i++){V2 a=pr[std::max(0,i-1)],b=pr[std::min(n-1,i+1)];V2 d=b-a;float l=std::max(1e-9f,length(d));nn[i]={d.y/l,-d.x/l};}
 for(int i=0;i+1<n;i++){V2 a=pr[i],b=pr[i+1],d=b-a;float l=length(d);if(l<1e-7f)continue;V2 f{d.y/l,-d.x/l};V2 na=sm?nn[i]:f,nb=sm?nn[i+1]:f;
  for(int j=0;j<seg;j++){float q0=a0+(a1-a0)*j/seg,q1=a0+(a1-a0)*(j+1)/seg;V3 e0(std::cos(q0),0,-std::sin(q0)),e1(std::cos(q1),0,-std::sin(q1));auto Pp=[&](V3 e,V2 q){return x.pt(e*q.x+V3(0,q.y,0));};auto Nn=[&](V3 e,V2 q){return x.nrm(e*q.x+V3(0,q.y,0));};
   float ru=std::max(a.x,b.x);quadS(Pp(e0,a),Pp(e1,a),Pp(e1,b),Pp(e0,b),Nn(e0,na),Nn(e1,na),Nn(e1,nb),Nn(e0,nb),m,{q0*ru,L},{q1*ru,L},{q1*ru,L+l},{q0*ru,L+l});}L+=l;}}
void Mesh::ringBox(float r0,float r1,float y0,float y1,float a0,float a1,int seg,int m,bool ends){lathe({{r0,y0},{r1,y0},{r1,y1},{r0,y1},{r0,y0}},seg,m,Xf(),a0,a1);
 if(ends&&a1-a0<TAU-1e-3f)for(int k=0;k<2;k++){float a=k?a1:a0;V3 e(std::cos(a),0,-std::sin(a));V3 p[4]={e*r0+V3(0,y0,0),e*r1+V3(0,y0,0),e*r1+V3(0,y1,0),e*r0+V3(0,y1,0)};if(k)quad(p[1],p[0],p[3],p[2],m);else quad(p[0],p[1],p[2],p[3],m);}}
void Mesh::torus(const Xf&x,float R,float r,int seg,int s2,int m){std::vector<V2> pr;for(int i=0;i<=s2;i++){float a=TAU*i/s2;pr.push_back({R+r*std::cos(a),r*std::sin(a)});}lathe(pr,seg,m,x,0,TAU,true);}
void Mesh::truss(V3 a,V3 b,float w,float r,int bays,int m,V3 up){Xf x=along(a,b,up);float L=length(b-a);V3 c[4]={x.x*(w/2)+x.y*(w/2),x.x*(-w/2)+x.y*(w/2),x.x*(-w/2)-x.y*(w/2),x.x*(w/2)-x.y*(w/2)};
 for(int k=0;k<4;k++)beam(a+c[k],b+c[k],r*2,r*2,m,up);for(int i=0;i<=bays;i++){V3 p=a+x.z*(L*i/bays);V3 q=a+x.z*(L*(i+1)/bays);for(int k=0;k<4;k++){int l=(k+1)&3;beam(p+c[k],p+c[l],r*1.3f,r*1.3f,m,x.z);if(i<bays){if((i+k)&1)beam(p+c[k],q+c[l],r,r,m,up);else beam(p+c[l],q+c[k],r,r,m,up);}}}}
void Mesh::sphere(V3 c,float r,int seg,int m,V3 sc){std::vector<V2> pr;int h=seg/2;for(int i=0;i<=h;i++){float a=-PI/2+PI*i/h;pr.push_back({r*std::cos(a),r*std::sin(a)});}Xf x=xfS(sc,c);lathe(pr,seg,m,x,0,TAU,true);}
void Mesh::append(const Mesh&o,const Xf&x,int mo){uint32_t b=P.size();for(size_t i=0;i<o.P.size();i++)vert(x.pt(o.P[i]),x.nrm(o.N[i]),o.U[i]);bool flip=dot(cross(x.x,x.y),x.z)<0;for(size_t i=0;i<o.M.size();i++)tri(o.I[3*i]+b,o.I[3*i+(flip?2:1)]+b,o.I[3*i+(flip?1:2)]+b,mo>=0?mo:o.M[i]);}
