// ZERO HOUR - skyscraper architecture: a massing grammar that writes real geometry
#pragma once
#include "../core/materials.h"
struct Tower{int mesh=-1;float w=0,d=0,h=0;V3 glow;float perim=0;bool screenable=false;int kind=0;std::vector<std::array<float,5>> faces;}; // faces: vertical flat walls {x,z,angle,width,top}
struct Skyline{std::vector<Tower> low,mid,tall,super;Tower spire;int lampPost=-1,screen=-1,drone=-1;};
void buildSkyline(World&w,Skyline&s);
void buildSpire(World&w,Tower&t);
