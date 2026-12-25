// ZERO HOUR - procedural material library
#pragma once
#include "world.h"
enum MatId:int{ M_CONCRETE,M_STEEL,M_DARK,M_ROOF,M_HELIPAD,M_DECK,M_GROUND,M_LEDW,M_LEDB,M_LEDA,M_BEACON,M_SCREEN,M_CLOCK,M_LAMP,M_RAIL,M_GLASSD,M_LOUVRE,
 M_CARBODY,M_TYRE,M_TRAIN,M_DRONE,M_CONDUIT,M_LANTERN,M_RIBBON,M_ARCH,
 R_CONCRETE,R_STEEL,R_PAINT,R_COPPER,R_CABLE,R_GRATE,R_LAMP,R_ENERGY,R_COIL,R_RINGMETAL,R_PANEL,R_HAZARD,R_GLASS,R_WARN,R_FLOOR,R_VEIN,R_DUCT,R_WHITE,R_SCREEN,R_SOFT,
 S_HULL,S_SOLAR,S_GOLD,S_RADIATOR,S_TRUSS,S_LIGHT,S_WINDOW,S_EMITTER,S_DARK,S_NAV,S_WHITE,
 M_FACADE=1000 };
struct Mtl{V3 alb{.5f,.5f,.5f};float rough=.5f,metal=0,f0=.04f;V3 emit{0,0,0};V3 N;float trans=0;};
struct FacadeStyle{float fh=3.9f,bay=1.5f,mull=.12f,sp=.28f;int group=3,fgroup=1;V3 glass{.02f,.025f,.03f};float f0=.1f;V3 frame{.3f,.3f,.32f};float frameRough=.4f,frameMetal=.6f;
 float lit=.35f,floorVar=.6f,warm=.4f,bright=1,blinds=.3f;int mech=26;float led=0;V3 ledCol{.4f,.7f,1};float depth=6;};
struct CityPower{ // the state of the grid, evaluated per building / per street point
 int mode=0;       // 0 on, 1 off, 2 blackout wave, 3 restart wave
 float t=0,t0=0;V2 org{0,0};float speed=1000;V2 dir{0,0};float fill=1.6f;float warmth=1;
 float arrive(V2 p,uint32_t seed)const;           // when the wave reaches p
 float at(V2 p,uint32_t seed)const;               // 0..1 street level power
 float floorAt(V2 p,float y,float H,uint32_t seed,float&edge)const; // facade power with bottom-up fill
};
struct Env{ // everything materials need to know about "now"
 float t=0;CityPower pw;float rain=1,wet=1;float lightning=0;V3 lightDir{0,1,0};
 float energy=0,pulse=0;float lamps=1;          // reactor
 float hazard=0;                                // vehicles in fail-safe mode
 float clock=0;float beam=0;float carLights=1;
 float skyMoon=1;V3 fogTint{1,1,1};
};
extern Env gEnv;
extern std::vector<FacadeStyle> gFacades;
void initMaterials(const std::string&assetDir);
void evalMaterial(const Surf&s,Mtl&m,bool secondary);
V3 facadeMean(const FacadeStyle&f); // average emitted radiance
V3 facadeAccent(uint32_t seed);
V3 screenImage(uint32_t id,V2 uv,float w,float h,float foot);
float glyphText(const std::string&s,V2 uv,float foot,float&aspect); // coverage, uv in text box
void groundMaterial(const Surf&s,Mtl&m,bool secondary);
