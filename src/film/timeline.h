// ZERO HOUR - the cut: ten sequences, cameras, light cues
#pragma once
#include "../render/render.h"
#include "../city/cityrender.h"
#include "../reactor/reactor.h"
#include "../orbital/station.h"
enum WorldId{W_CITY,W_CORE,W_SPACE};
struct ShotFrame{int shot=0,world=W_CITY;Camera a,b;Grade g;float title=0,black=0,murk=0,feather=.72f,glow=1,halo=1;V3 sun{0,1,0};float lat=30,lon=20,spin=0,night=1,beam=1,cloud=0,stationE=1;bool station=true;};
constexpr float FPS=24,LENGTH=120;constexpr int FRAMES=2880;
void setupFrame(float t,float shutter,ShotFrame&f);   // fills gEnv too
int worldAt(float t);
void setupWorld(float t,float shutter,ShotFrame&f,int world); // force a world, for the cloud dissolve
int sppFor(float t,int base);
V3 spline(const std::vector<V3>&p,float u);
