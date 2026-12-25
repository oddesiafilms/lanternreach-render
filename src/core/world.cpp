#include "world.h"
#include <cstdio>
World::World(){dev=rtcNewDevice(nullptr);}
World::~World(){if(top)rtcReleaseScene(top);for(auto s:blas)rtcReleaseScene(s);rtcReleaseDevice(dev);}
int World::add(std::unique_ptr<Mesh> m){
 m->P.reserve(m->P.size()+2);RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);
 rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,m->P.data(),0,12,m->P.size());
 rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,m->I.data(),0,12,m->M.size());
 rtcCommitGeometry(g);RTCScene s=rtcNewScene(dev);rtcSetSceneFlags(s,RTC_SCENE_FLAG_ROBUST);rtcAttachGeometry(s,g);rtcReleaseGeometry(g);rtcCommitScene(s);
 mesh.push_back(std::move(m));blas.push_back(s);return (int)mesh.size()-1;}
static void setx(RTCGeometry g,int k,const Xf&x){float m[12]={x.x.x,x.x.y,x.x.z,x.y.x,x.y.y,x.y.z,x.z.x,x.z.y,x.z.z,x.p.x,x.p.y,x.p.z};rtcSetGeometryTransform(g,k,RTC_FORMAT_FLOAT3X4_COLUMN_MAJOR,m);}
void World::commit(){
 if(!top){top=rtcNewScene(dev);rtcSetSceneFlags(top,(RTCSceneFlags)(RTC_SCENE_FLAG_ROBUST|RTC_SCENE_FLAG_DYNAMIC));}
 size_t have=ig.size();for(size_t i=nStatic<have?nStatic:have;i<have;i++){rtcDetachGeometry(top,(unsigned)i);}if(have>nStatic)ig.resize(nStatic);have=ig.size();
 for(size_t i=have;i<inst.size();i++){const Instance&q=inst[i];RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_INSTANCE);rtcSetGeometryInstancedScene(g,blas[q.mesh]);rtcSetGeometryTimeStepCount(g,q.moving?2:1);setx(g,0,q.m);if(q.moving)setx(g,1,q.m1);rtcCommitGeometry(g);rtcAttachGeometryByID(top,g,(unsigned)i);rtcReleaseGeometry(g);ig.push_back(g);}
 rtcCommitScene(top);}
bool World::intersect(V3 o,V3 d,float t0,float t1,float time,Hit&h)const{RTCRayHit r;r.ray={o.x,o.y,o.z,t0,d.x,d.y,d.z,time,t1,0xffffffffu,0,0};r.hit.geomID=RTC_INVALID_GEOMETRY_ID;r.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;
 rtcIntersect1(top,&r);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;h.t=r.ray.tfar;h.inst=r.hit.instID[0];h.prim=r.hit.primID;h.u=r.hit.u;h.v=r.hit.v;h.Ng=V3(r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z);return true;}
bool World::occluded(V3 o,V3 d,float t0,float t1,float time)const{RTCRay r={o.x,o.y,o.z,t0,d.x,d.y,d.z,time,t1,0xffffffffu,0,0};rtcOccluded1(top,&r);return r.tfar<0;}
void World::surface(const Hit&h,V3 o,V3 d,float time,float cone,Surf&s)const{
 const Instance&in=inst[h.inst];const Mesh&m=*mesh[in.mesh];Xf x=in.m;if(in.moving){auto L=[&](V3 a,V3 b){return mix(a,b,time);};x={L(in.m.x,in.m1.x),L(in.m.y,in.m1.y),L(in.m.z,in.m1.z),L(in.m.p,in.m1.p)};}
 const uint32_t*i=&m.I[3*h.prim];float w=1-h.u-h.v;V3 n=m.N[i[0]]*w+m.N[i[1]]*h.u+m.N[i[2]]*h.v;s.obj=m.P[i[0]]*w+m.P[i[1]]*h.u+m.P[i[2]]*h.v;
 V2 u0=m.U[i[0]],u1=m.U[i[1]],u2=m.U[i[2]];s.uv=u0*w+u1*h.u+u2*h.v;s.mat=m.M[h.prim];s.in=&in;s.t=h.t;s.P=o+d*h.t;s.wo=-d;
 V3 e1=m.P[i[1]]-m.P[i[0]],e2=m.P[i[2]]-m.P[i[0]];s.Ng=x.nrm(cross(e1,e2));s.N=x.nrm(n);if(dot(s.Ng,d)>0){s.Ng=-s.Ng;}if(dot(s.N,s.Ng)<0)s.N=-s.N;
 // uv tangent frame (world), used by facade interior mapping
 V2 a=u1-u0,b=u2-u0;float det=a.x*b.y-a.y*b.x;V3 T,B;if(std::fabs(det)>1e-12f){T=(e1*b.y-e2*a.y)*(1/det);B=(e2*a.x-e1*b.x)*(1/det);T=x.dir(T);B=x.dir(B);}else{basis(s.N,T,B);}
 s.T=norm(T-s.N*dot(T,s.N));s.B=norm(B-s.N*dot(B,s.N));s.foot=cone*h.t/std::max(.12f,std::fabs(dot(s.N,d)));}
