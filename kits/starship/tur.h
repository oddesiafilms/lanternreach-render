#pragma once
// ================= turret: a stepped drum and a twin gun that turns on it; the gun's z is where it points =================
static void turBaseMesh(Mesh&m){GunB G{m,Rng(3101)};Rng&g=G.g;m.cyl({0,-260,0},{0,30,0},170,160,48,G.col(.9f),1);m.cyl({0,30,0},{0,44,0},172,172,48,G.col(.6f),2);m.cyl({0,44,0},{0,84,0},128,120,48,G.col(1.f),1);m.cyl({0,84,0},{0,96,0},132,132,48,G.col(.7f),2);m.cyl({0,96,0},{0,112,0},96,96,48,G.col(.5f),2);
 for(int i=0;i<24;i++){float a=2*PI*i/24;V d(cosf(a),0,sinf(a));m.box(d*150.f+V(0,38,0),{7,16,7},G.col(.8f),2,true);if(i%3==0)m.box(d*129.f+V(0,64,0),{3,3,3},V(1,.5,.2)*1.6f,3,true);}
 for(int i=0;i<520;i++){float a=g.r(0,2*PI),e=2+13*powf(g.u(),2.3f);bool up=g.u()<.5f;float r=up?g.r(132,160):162.f;m.box(V(cosf(a)*r,up?44+e*.4f:g.r(-60,24),sinf(a)*r),{e*g.r(.4f,1),e*g.r(.4f,1.3f),e*g.r(.4f,1)},G.col(g.r(.6f,1.3f)),g.u()<.5f?1:2,true);}}
static void turGunMesh(Mesh&m){GunB G{m,Rng(3203)};Rng&g=G.g; // pivot at the origin
 auto hx=[&](float x0,float x1,float y0,float y1,float z0,float z1,float tx,float ty,V c,int k){V p[8];for(int i=0;i<8;i++){bool x=(i&3)==1||(i&3)==2,y=(i&3)>=2,z=i>=4;p[i]=V((x?x1:x0)*(z?tx:1),(y?y1:y0)*(z?ty:1),z?z1:z0);}m.hexa(p,c,k,true);};
 for(int s=-1;s<=1;s+=2){hx(s>0?62:-92,s>0?92:-62,-46,40,-70,60,1,.8f,G.col(1.f),1);m.cyl({s*58.f,0,0},{s*98.f,0,0},30,30,28,G.col(.7f),2);}
 hx(-60,60,-34,46,-110,70,.92f,.70f,G.col(1.05f),2);hx(-52,52,-28,30,-170,-108,1.1f,1.2f,G.col(.8f),1);hx(-40,40,46,62,-90,20,.8f,.8f,G.col(.8f),1);hx(-30,30,62,66,-60,-20,1,1,G.col(.6f),2);
 for(int s=-1;s<=1;s+=2){auto cy=[&](float a,float b,float r0,float r1,float c){m.cyl({s*34.f,0,a},{s*34.f,0,b},r0,r1,26,G.col(c),2);};cy(60,110,24,22,.7f);cy(110,190,17,16,1.f);cy(190,206,20,20,.6f);cy(206,300,13,12,1.f);cy(300,330,18,18,.7f);m.cyl({s*34.f,0,331},{s*34.f,0,320},12,9,20,V(.03f),2,false);for(int i=0;i<6;i++)cy(118+i*11,122+i*11,20,20,.6f);m.box({s*34.f,19.5f,85},{2,2,22},V(1,.30,.12)*1.4f,3,true);}
 m.box({0,48,71},{26,3,2},V(1,.36,.14)*1.6f,3,true);
 for(int i=0;i<620;i++){float e=1.6f+10*powf(g.u(),2.4f);int f=g.i(5);V c=f==0?V(g.r(-56,56),47,g.r(-105,40)):f==1?V(g.r(-50,50),g.r(-24,30),-172):V((f&1?1:-1)*(g.u()<.5f?93.f:61.f),g.r(-36,34),g.r(-66,40));m.box(c,{e*g.r(.4f,1),e*g.r(.4f,1),e*g.r(.5f,1.6f)},G.col(g.r(.6f,1.3f)),g.u()<.5f?1:2,true);}}
