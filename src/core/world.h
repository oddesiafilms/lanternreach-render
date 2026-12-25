// ZERO HOUR - ray tracing world: meshes, instances, Embree acceleration
#pragma once
#include "mesh.h"
#include <embree4/rtcore.h>
#include <memory>
struct Instance{int mesh;Xf m,m1;bool moving=false;uint32_t seed=0;V3 tint{1,1,1};float a=0,b=0;}; // m1 = pose at shutter close
struct Hit{float t=1e30f;int inst=-1,prim=-1;float u=0,v=0;V3 Ng;int mesh=-1;};
struct Surf{V3 P,N,Ng,T,B;V2 uv;int mat=0;const Instance*in=nullptr;float t=0,foot=0;V3 wo;V3 obj;};
struct World{
 RTCDevice dev=nullptr;RTCScene top=nullptr;std::vector<std::unique_ptr<Mesh>> mesh;std::vector<RTCScene> blas;std::vector<Instance> inst;size_t nStatic=0;std::vector<RTCGeometry> ig;
 World();~World();
 int add(std::unique_ptr<Mesh> m);int add(Mesh&&m){return add(std::make_unique<Mesh>(std::move(m)));}
 void place(int mesh,const Xf&x,uint32_t seed=0,V3 tint=V3(1),float a=0,float b=0){Instance i;i.mesh=mesh;i.m=i.m1=x;i.seed=seed;i.tint=tint;i.a=a;i.b=b;inst.push_back(i);}
 void placeMoving(int mesh,const Xf&x0,const Xf&x1,uint32_t seed=0,V3 tint=V3(1),float a=0,float b=0){place(mesh,x0,seed,tint,a,b);inst.back().m1=x1;inst.back().moving=true;}
 void freeze(){nStatic=inst.size();}            // everything so far is permanent
 void resetDynamic(){inst.resize(nStatic);}
 void commit();
 bool intersect(V3 o,V3 d,float tmin,float tmax,float time,Hit&h)const;
 bool occluded(V3 o,V3 d,float tmin,float tmax,float time)const;
 void surface(const Hit&h,V3 o,V3 d,float time,float cone,Surf&s)const;
 size_t tris()const{size_t n=0;for(auto&m:mesh)n+=m->tris();return n;}
};
