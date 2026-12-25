#include "layout.h"
namespace Plan{
std::vector<Band> bands;
void init(){bands.clear();float r=PLAZA;int i=0;while(r<13500){float mid=r+65;int n=12;while(TAU*mid/n>185)n*=2;float d=r<6400?130.6f:260.f;float w=(i%4==3)?34.f:21.f;Band b{r,r+d,n,w};bands.push_back(b);r+=d;i++;}}
int bandOf(float r){if(r<bands[0].r0)return -1;int a=0,b=(int)bands.size()-1;if(r>=bands[b].r1)return b;while(a<b){int m=(a+b+1)/2;if(bands[m].r0<=r)a=m;else b=m-1;}return a;}
float heightField(float x,float z){float r=std::sqrt(x*x+z*z);float h=52+350*std::exp(-sqr(r/1000))+115*std::exp(-sqr(r/2300));
 const float C[7][4]={{2500,900,360,520},{-1900,2300,330,560},{900,3300,300,480},{-3400,-300,310,520},{3600,-2300,260,560},{-2700,-3300,250,600},{5200,2200,240,700}};
 for(auto&c:C)h+=c[2]*std::exp(-(sqr(x-c[0])+sqr(z-c[1]))/sqr(c[3]));h*=.75f+.6f*fbm({x/700+3,z/700+8},3);float rd=std::fabs(riverDist(x,z));h*=mix(.62f,1.f,smooth(150,420,rd));return h;}
}
