// ZERO HOUR - procedural mesh construction kit
#pragma once
#include "zmath.h"
#include <functional>
struct Mesh{
 std::vector<V3> P,N; std::vector<V2> U; std::vector<uint32_t> I; std::vector<uint16_t> M;
 V3 lo{1e9f,1e9f,1e9f},hi{-1e9f,-1e9f,-1e9f};
 uint32_t vert(V3 p,V3 n,V2 u){P.push_back(p);N.push_back(n);U.push_back(u);lo=vmin(lo,p);hi=vmax(hi,p);return (uint32_t)P.size()-1;}
 void tri(uint32_t a,uint32_t b,uint32_t c,int m){I.push_back(a);I.push_back(b);I.push_back(c);M.push_back((uint16_t)m);}
 void quad(V3 a,V3 b,V3 c,V3 d,int m,V2 ua,V2 ub,V2 uc,V2 ud){V3 n=norm(cross(b-a,d-a));if(length(cross(b-a,d-a))<1e-12f)n=norm(cross(c-b,d-b));uint32_t i=vert(a,n,ua);vert(b,n,ub);vert(c,n,uc);vert(d,n,ud);tri(i,i+1,i+2,m);tri(i,i+2,i+3,m);}
 void quad(V3 a,V3 b,V3 c,V3 d,int m){float w=length(b-a),h=length(d-a);quad(a,b,c,d,m,{0,0},{w,0},{w,h},{0,h});}
 void quadS(V3 a,V3 b,V3 c,V3 d,V3 na,V3 nb,V3 nc,V3 nd,int m,V2 ua,V2 ub,V2 uc,V2 ud){uint32_t i=vert(a,na,ua);vert(b,nb,ub);vert(c,nc,uc);vert(d,nd,ud);tri(i,i+1,i+2,m);tri(i,i+2,i+3,m);}
 void box(const Xf&x,V3 h,int m,bool bottom=true); // half extents h in frame x
 void box(V3 c,V3 h,int m){box(xfT(c),h,m);}
 void bbox(const Xf&x,V3 h,float bev,int m);        // chamfered box
 void beam(V3 a,V3 b,float w,float h,int m,V3 up={0,1,0}); // rectangular beam between two points
 void ibeam(V3 a,V3 b,float w,float h,float t,int m,V3 up={0,1,0});
 void cyl(V3 a,V3 b,float r0,float r1,int seg,int m,bool caps=true);
 void tube(const std::vector<V3>&path,float r,int seg,int m,bool closed=false);
 void lathe(const std::vector<V2>&prof,int seg,int m,const Xf&x=Xf(),float a0=0,float a1=TAU,bool smoothP=false); // profile (radius,y)
 void ringBox(float r0,float r1,float y0,float y1,float a0,float a1,int seg,int m,bool ends=true); // rectangular ring sector about Y
 void torus(const Xf&x,float R,float r,int seg,int seg2,int m);
 void truss(V3 a,V3 b,float w,float r,int bays,int m,V3 up={0,1,0}); // square lattice truss
 void sphere(V3 c,float r,int seg,int m,V3 sc={1,1,1});
 void poly(const std::vector<V3>&p,int m); // convex cap
 void append(const Mesh&o,const Xf&x,int matOverride=-1);
 size_t tris()const{return M.size();}
};
