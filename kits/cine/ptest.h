#pragma once
#include "space_world.h"
enum{HERO,NS};static const ShipDef SDEF[NS]={{M_HERO,true,1.12f}};inline int shotAt(float){return 0;}
static vector<Sim>SM;static Pose pose(int,float t){Pose p;p.p=V(0,2e6f,0);p.m={V(1,0,0),V(0,1,0),V(0,0,1)};return p;}inline bool gone(int,float){return true;}inline bool hid(int,float){return true;}inline float thr(int,float){return 1;}inline float gee(int,float){return 0;}
static void sceneInit(){FLAT=true;gunFrame();SUN=nrm(V(-.55f,.35f,.75f));SUNC=V(2.6f,2.25f,1.85f);BPd=gAX;BPr=.12f;hazeSky=0;airFar=1e9;airSun=0;dustOn=0;span(-1,2);makeTiles();}
static void sceneMeshes(){worldMeshes();}
static void sceneStatic(){for(auto&t:TL)addInst(SS,IS,t.I);addInst(SS,IS,gunI());addInst(SS,IS,pitI());addInst(SS,IS,{M_X0+7,{V(1,0,0),V(0,1,0),V(0,0,1)},PC,1,1});}
static void sceneShots(){}static void sceneBooms(){}static void sceneDyn(float){dyn(0,[&](float){return Inst{M_FOC,scl(gGM,GSC),gGO+gAX*(old::FRS*GS*GSC),3,1};});}
static bool sceneSurf(const Hit&h,Surf&s,float){return worldSurf(h,s,.8f);}
static void sceneOverlay(float,const Cam&,V,V,V,Spl){}
inline float shipKey(V){return .5f;}static V ambAt(V n,V,V P,bool){return spaceAmb(n,P);}static void airAt(V p,float&d,V&c){shellAir(p,d,c);}
static float winK(const Hit&){return 1;}inline float emK(V p){return cityE(p);}inline V sceneGrade(V c){return c;}
static Cam camera(float t){Cam c;V cd=nrm(V(.62f,.70f,.40f));float D=175000-t*3000;c.p=PC+cd*D;V r=nrm(cross(V(0,1,0),cd*-1.f));c.look=PC+r*26000.f+V(0,16000,0);c.up=V(-.25f,1,0);c.fov=54;if(getenv("PN")){c.p=PC+nrm(V(.55f,.80f,.25f))*(RP+9000);c.look=PC+V(0,RP*.93f,RP*.35f);c.fov=60;}return c;}
