// ZERO HOUR - the city plan. A clock face: twelve boulevards, concentric avenues, a river.
#pragma once
#include "../core/zmath.h"
namespace Plan{
struct Band{float r0,r1;int n;float w1;}; // ring block band; n sectors; w1 = width of the avenue at r1
extern std::vector<Band> bands;
void init();
int bandOf(float r);
constexpr float PLAZA=185;constexpr float RIVERW=310;
inline float riverZ(float x){return -1180+300*std::sin(x/1650+.5f);}
inline float riverDist(float x,float z){float s=300/1650.f*std::cos(x/1650+.5f);return (z-riverZ(x))/std::sqrt(1+s*s);}
inline float angleOf(float x,float z){float a=std::atan2(z,x);return a<0?a+TAU:a;}
constexpr float HWY_R[2]={707.5f,1876.25f};constexpr float DECK_Y=26,DECK_W=33;
inline bool isBoulevard(int sector,int n){return sector%(n/12)==0;}
float heightField(float x,float z);
}
