// ZERO HOUR - a two minute film, rendered entirely from this program
#include "film/timeline.h"
#include "audio/score.h"
#include <chrono>
#include <cstdio>
#include <memory>
#define STB_IMAGE_WRITE_IMPLEMENTATION
#include "../third_party/stb_image_write.h"
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
static std::vector<float> cam;
struct Film{std::unique_ptr<World> cw;std::unique_ptr<City> city;std::unique_ptr<CityRender> cr;std::unique_ptr<World> kw;std::unique_ptr<Reactor> core;std::unique_ptr<World> sw;std::unique_ptr<Orbital> orb;
 void need(int w){if(w==W_CITY&&!city){double t=now();cw=std::make_unique<World>();city=std::make_unique<City>(*cw);city->build();cw->freeze();cr=std::make_unique<CityRender>(*city);fprintf(stderr,"[city] built in %.1fs\n",now()-t);}
  if(w==W_CORE&&!core){kw=std::make_unique<World>();core=std::make_unique<Reactor>(*kw);core->build();fprintf(stderr,"[core] %zu triangles, %zu instances\n",kw->tris(),kw->inst.size());}
  if(w==W_SPACE&&!orb){double t=now();sw=std::make_unique<World>();orb=std::make_unique<Orbital>(*sw);orb->build();fprintf(stderr,"[orbit] built in %.1fs\n",now()-t);}}
 void trace(Frame&f,float t,int fr,int spp,bool dn,ShotFrame&s){float sh=.5f/FPS;need(s.world);gAA=.2f*s.g.exposure;if(cam.size()==7){Camera q;q.pos=V3(cam[0],cam[1],cam[2]);q.fwd=norm(V3(cam[3],cam[4],cam[5])-q.pos);q.fov=cam[6];V3 r=norm(cross(q.fwd,V3(0,1,0)));q.up=cross(r,q.fwd);s.a=s.b=q;}
  if(s.world==W_CITY){cw->resetDynamic();city->traffic(t,sh,s.a.pos,s.shot==3?1500:9000);cr->useLights=(s.shot==3||(t>60.4f&&t<63.8f));cr->murk=s.murk;cw->commit();cr->gather(s.a.pos,420);renderFrame(f,s.a,s.b,spp,fr,[&](V3 o,V3 d,float tm,float c,Sampler&S,Px&p){cr->ray(o,d,tm,c,S,p);},0);}
  if(s.world==W_CORE){core->animate(t,sh);core->lightsAt(t);renderFrame(f,s.a,s.b,spp,fr,[&](V3 o,V3 d,float tm,float c,Sampler&S,Px&p){core->ray(o,d,tm,c,S,p);},0);}
  if(s.world==W_SPACE){Earth&E=orb->E;E.sun=norm(s.sun);E.orient(s.lat,s.lon,s.spin);E.night=s.night;E.moonGain=s.shot==7?mix(4.5f,1.f,smooth(77.5f,82,t)):1.f;E.overcast=s.shot==7?.62f:0.f;E.starGain=s.shot==7?clampf(std::pow(3.6f/s.g.exposure,1.9f),1,5.f):1.f;E.netPulse=gEnv.pulse;orb->beam=s.beam;orb->cloudOn=s.cloud;orb->feather=s.feather;orb->glow=s.glow;orb->halo=s.halo;orb->showStation=s.station;orb->animate(t,sh);orb->meterSun(s.a.pos,.5f);renderFrame(f,s.a,s.b,spp,fr,[&](V3 o,V3 d,float tm,float c,Sampler&S,Px&p){orb->ray(o,d,tm,c,S,p);},0);}
  if(dn)denoise(f);else f.out=f.noisy;}
 void render(Frame&f,float t,int fr,int base,bool dn){double t0=now();ShotFrame s;int spp=sppFor(t,base);const float X0=73.7f,X1=74.35f; // the cloud dissolve
  if(t>117.25f){setupFrame(t,0,s);std::fill(f.out.begin(),f.out.end(),V3(0));std::fill(f.direct.begin(),f.direct.end(),V3(0));std::fill(f.depth.begin(),f.depth.end(),1e6f);}
  else if(t>X0&&t<X1){float k=smooth(X0,X1,t);setupWorld(t,.5f/FPS,s,W_CITY);trace(f,t,fr,spp,dn,s);std::vector<V3> a(f.out.size());float ea=s.g.exposure;for(size_t i=0;i<a.size();i++)a[i]=(f.out[i]+f.direct[i])*ea;setupWorld(t,.5f/FPS,s,W_SPACE);trace(f,t,fr,spp,dn,s);float eb=s.g.exposure;for(size_t i=0;i<a.size();i++){f.out[i]=mix(a[i]/eb,f.out[i]+f.direct[i],k);f.direct[i]=V3(0);}}
  else{setupFrame(t,.5f/FPS,s);trace(f,t,fr,spp,dn,s);}
  double t1=now();finish(f,s.g,t,fr);if(s.title>0)drawTitle(f,s.title,.30f);fprintf(stderr,"frame %d t=%.2f shot %d spp %d %.1fs + post %.1fs\n",fr,t,s.shot,spp,t1-t0,now()-t1);}};
int main(int c,char**v){std::string cmd=c>1?v[1]:"help";int W=1920,H=1080,spp=8,a=0,b=FRAMES,step=1;std::string out="out";std::vector<float> ts;bool dn=true;float crf=14;
 for(int i=2;i<c;i++){std::string k=v[i];auto N=[&](){return std::string(v[++i]);};if(k=="--w"){W=stoi(N());H=W*9/16;}else if(k=="--spp")spp=stoi(N());else if(k=="--frames"){a=stoi(N());b=stoi(N());}else if(k=="--step")step=stoi(N());else if(k=="--out")out=N();else if(k=="--assets")gAssets=N();else if(k=="--threads")gThreads=stoi(N());else if(k=="--raw")dn=false;else if(k=="--crf")crf=stof(N());else if(k=="--cam"){for(int q=0;q<7;q++)cam.push_back(stof(N()));}else if(k=="--t"){while(i+1<c&&v[i+1][0]!='-')ts.push_back(stof(N()));}}
 if(cmd=="audio")return writeScore(out)?0:1;if(cmd=="effects")return writeScore(out,true)?0:1;
 initMaterials(gAssets);Film film;Frame f(W,H);
 if(cmd=="still"){for(float t:ts){film.render(f,t,(int)std::lround(t*FPS),spp,dn);char p[512];snprintf(p,512,"%s_%06.2f.png",out.c_str(),t);stbi_write_png(p,W,H,3,f.rgb.data(),W*3);}return 0;}
 if(cmd=="probe"){for(float t=ts[0];t<ts[1];t+=.25f){ShotFrame s;setupFrame(t,0,s);film.need(s.world);World*w=s.world==W_CITY?film.cw.get():s.world==W_CORE?film.kw.get():nullptr;if(!w)continue;w->resetDynamic();w->commit();float m=1e9;V3 md;for(int i=0;i<3000;i++){float z=1-2*(i+.5f)/3000,a=i*2.399963f,q=std::sqrt(1-z*z);V3 d(q*std::cos(a),z,q*std::sin(a));Hit h;if(w->intersect(s.a.pos,d,0,1e5,0,h)&&h.t<m){m=h.t;md=d;}}printf("t=%.2f clearance %.2f m dir %.2f %.2f %.2f  pos %.0f %.0f %.0f\n",t,m,md.x,md.y,md.z,s.a.pos.x,s.a.pos.y,s.a.pos.z);}return 0;}
 if(cmd=="render"){char q[1024];std::string tmp=out+".part.mp4";snprintf(q,1024,"ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s %dx%d -r 24 -i - -c:v libx264 -preset medium -crf %.0f -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709:out_range=tv -g 24 -bf 0 -movflags +faststart '%s'",W,H,crf,tmp.c_str());FILE*p=popen(q,"w");for(int i=a;i<b;i+=step){film.render(f,i/FPS,i,spp,dn);fwrite(f.rgb.data(),1,f.rgb.size(),p);}int rc=pclose(p);if(rc==0)rename(tmp.c_str(),out.c_str());return rc!=0;}
 fprintf(stderr,"usage: zerohour still --t 3 7.5 --w 960 --spp 4 --out still | render --frames 0 48 --spp 8 --out seg.mp4 | audio --out score.wav | effects --out effects.wav\n");return 1;}
