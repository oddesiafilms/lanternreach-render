#pragma once
// ================= enemy dreadnought, 1.7 km: armour slabs clamped around a dark lit spine, two outrigger blades, stepped citadel =================
inline void dread(Mesh&m){Rng g(4117);auto W=[](float z){static const Crv c{{-760,-560,-250,120,480,760,905},{118,150,158,132,88,44,17}};return c(z);};auto HU=[](float z){static const Crv c{{-760,-560,-250,120,480,760,905},{66,86,88,66,44,24,10}};return c(z);};auto HD=[](float z){static const Crv c{{-760,-560,-250,120,480,760,905},{54,70,78,64,42,20,8}};return c(z);};
 const float B=.150f;auto col=[&](float k){float a=B*k*g.r(.80,1.2),c=g.r(-.04,.04);return V(a*(1+c),a,a*(1.03f-c));};
 auto hx=[&](V a0,V a1,V b0,V b1,V c0,V c1,V d0,V d1,V c,int k){V p[8]={a0,b0,c0,d0,a1,b1,c1,d1};m.hexa(p,c,k,true);};
 // spine
 for(int i=0;i<26;i++){float z0=mix(-742,860,i/26.f),z1=mix(-742,860,(i+1)/26.f),w0=W(z0)*.86f,w1=W(z1)*.86f;hx({-w0,-15,z0},{-w1,-15,z1},{w0,-15,z0},{w1,-15,z1},{w0,15,z0},{w1,15,z1},{-w0,15,z0},{-w1,15,z1},col(.5f),1);}
 // armour, upper and lower, cut into segments with gaps
 const float ZC[]={-748,-600,-452,-262,-96,74,236,386,520,646,768,900};
 for(int s=0;s<11;s++){float z0=ZC[s]+5,z1=ZC[s+1]-5;for(int ud=0;ud<2;ud++){float sg=ud?-1:1;auto H=[&](float z){return ud?HD(z):HU(z);};float in=ud?.50f:.42f,mid=ud?.55f:.62f;
   for(int e=-1;e<=1;e+=2){ // each half: flat top strip and sloped flank, with a groove along the middle
    auto P=[&](float z,float a,float y,float o){return V(e*(W(z)*a+o),sg*(y*H(z)),z);};
    hx(V(e*5,sg*14,z0),V(e*5,sg*14,z1),P(z0,1,.20f,0),P(z1,1,.20f,0),P(z0,in,1,0),P(z1,in,1,0),V(e*5,sg*H(z0),z0),V(e*5,sg*H(z1),z1),col(ud?.78f:1.f),2);
    // flank plates standing off the slope
    int n=2+g.i(3);for(int i=0;i<n;i++){float a=mix(z0+4,z1-4,i/(float)n)+2,b=mix(z0+4,z1-4,(i+1)/(float)n)-2;for(int r=0;r<3;r++){if(g.u()<.16f)continue;float k0=mix(.04f,.96f,(r+.05f)/3),k1=mix(.04f,.96f,(r+.95f)/3),t=g.r(2,6);auto Q=[&](float z,float k,float o){float wa=mix(1.f,in,k),yy=mix(.20f,1.f,k)*H(z);float nx=H(z)*.8f,ny=W(z)*(1-in),nl=sqrtf(nx*nx+ny*ny);return V(e*(W(z)*wa+o*nx/nl),sg*(yy+o*ny/nl),z);};hx(Q(a,k0,-1),Q(b,k0,-1),Q(a,k1,-1),Q(b,k1,-1),Q(a,k1,t),Q(b,k1,t),Q(a,k0,t),Q(b,k0,t),col(ud?.8f:1.05f),2);
      for(int q=0;q<9;q++){float z=g.r(a+5,b-5),k=g.r(k0+.02f,k1-.02f),x=1.2f+7*powf(g.u(),2.2f);V c=Q(z,k,t+x*.3f);m.box(c,{x*g.r(.4,1),x*g.r(.3,.8),x*g.r(.5,2)},col(g.r(.7,1.3)),g.u()<.3f?1:2,true);}}}
    // top plates
    for(int i=0;i<4;i++){float a=mix(z0+3,z1-3,i/4.f)+1.5f,b=mix(z0+3,z1-3,(i+1)/4.f)-1.5f;float w=min(W(a),W(b))*in;if(w<14)continue;int c=w>50?2:1;for(int r=0;r<c;r++){float x0=mix(8.f,w-3,r/(float)c)+1,x1=mix(8.f,w-3,(r+1)/(float)c)-1,t=g.r(1.5,8);float ya=H(a),yb=H(b);hx(V(e*x0,sg*(ya-1),a),V(e*x0,sg*(yb-1),b),V(e*x1,sg*(ya-1),a),V(e*x1,sg*(yb-1),b),V(e*(x1-1),sg*(ya+t),a),V(e*(x1-1),sg*(yb+t),b),V(e*(x0+1),sg*(ya+t),a),V(e*(x0+1),sg*(yb+t),b),col(ud?.8f:1.1f),2);
      for(int q=0;q<16;q++){float x=1+9*powf(g.u(),2.6f),z=g.r(a+x,b-x),u=g.r(x0+x,x1-x);if(x1-x0<2*x)continue;m.box({e*u,sg*(mix(ya,yb,(z-a)/(b-a))+t+x*.25f),z},{x*g.r(.3,1),x*g.r(.2,.8),x*g.r(.4,1.7)},col(g.r(.7,1.3)),g.u()<.3f?1:2,true);}}}
   }}}
 // lit trench along both sides
 for(int e=-1;e<=1;e+=2){for(int i=0;i<330;i++){float z=g.r(-735,840),w=W(z);float t=clp(w/110,.25f,1);m.box({e*(w*.86f+g.r(1,14)*t),g.r(-12,12)*t,z},{g.r(1,9)*t,g.r(.8,4)*t,g.r(2,16)*t},gray(g,.06,.18),g.u()<.5f?1:2,true);}
  for(float z=-735;z<820;z+=g.r(16,34)){float w=W(z);if(g.u()<.72f)m.box({e*(w*.94f),g.u()<.5f?10.f:-10.f,z},{1.2,.8,g.r(3,11)},g.u()<.75f?AMB*.9f:WHB*.8f,3,true);}
  // hangar mouth, midships
  m.box({e*(W(-180)*.90f),0,-180},{8,11,58},V(.05),2,true);m.box({e*(W(-180)*.93f),0,-180},{8.6f,8.5f,54},V(1,.62f,.34f)*.55f,3,true);for(int q=-4;q<=4;q++)m.box({e*(W(-180)*.95f),0,-180.f+q*12},{8.8f,9,.9f},V(.06),2,true);}
 // citadel: stepped blocks aft with a wide bridge
 {float y=HU(-420)-2;struct K{float z0,z1,w,h,t;};const K ks[]={{-640,-250,58,26,.90f},{-600,-300,44,24,.88f},{-565,-360,32,30,.84f},{-540,-420,20,34,.74f}};for(auto&k:ks){float a=(k.z0+k.z1)/2,l=(k.z1-k.z0)/2;m.frusY({0,y,a},{k.w,0,l},{0,y+k.h,a-l*.05f},{k.w*k.t,0,l*k.t},col(1.f),1);m.box({0,y+k.h*.86f,a-l*.05f},{k.w*mix(1.f,k.t,.86f)+2,1.6f,l*mix(1.f,k.t,.86f)+2},col(.7f),2,true);for(int q=0;q<120;q++){int f=g.i(4);float o=g.r(-.9,.9),yy=y+g.r(.05,.9)*k.h,u=mix(1.f,k.t,(yy-y)/k.h),x=1+5*powf(g.u(),2);V c=f<2?V((f?1:-1)*k.w*u,yy,a+o*l*u):V(o*k.w*u,yy,a+(f==2?1:-1)*l*u);m.box(c,{x*g.r(.4,1),x*g.r(.4,1.6),x*g.r(.4,1)},col(g.r(.7,1.2)),g.u()<.5f?1:2,true);}y+=k.h-1;}
  m.box({0,y+6,-470},{64,7,13},col(1.1f),2,true);m.box({0,y+7,-456.4f},{60,1.8f,.8f},V(1,.55f,.30f)*1.2f,3,true);for(int e=-1;e<=1;e+=2){m.frusY({e*58.f,y-6,-472},{9,0,17},{e*61.f,y+26,-478},{4,0,8},col(1.f),2);m.cyl({e*20.f,y+12,-480},{e*20.f,y+54,-486},1.6f,.5f,8,V(.12),8);}m.cyl({0,y+12,-490},{0,y+84,-498},2.2f,.6f,8,V(.12),8);m.box({0,y+85,-498},{1.6f,1.6f,1.6f},REDL*2.f,3,true);}
 // outrigger blades on three pylons each
 for(int e=-1;e<=1;e+=2){auto X=[&](float z){return e*mix(262.f,226.f,clp((z+700)/900));};auto h=[&](float z){static const Crv c{{-720,-500,-100,260,420},{24,40,34,18,5}};return c(z);};for(int i=0;i<8;i++){float z0=mix(-715,415,i/8.f)+3,z1=mix(-715,415,(i+1)/8.f)-3;float a=h(z0),b=h(z1);for(int ud=-1;ud<=1;ud+=2)hx(V(X(z0)-13,ud*2,z0),V(X(z1)-13,ud*2,z1),V(X(z0)+13,ud*2,z0),V(X(z1)+13,ud*2,z1),V(X(z0)+5,ud*a,z0),V(X(z1)+5,ud*b,z1),V(X(z0)-5,ud*a,z0),V(X(z1)-5,ud*b,z1),col(1.f),2);
   for(int q=0;q<46;q++){float z=g.r(z0,z1),k=g.r(-.9,.9),x=1+5*powf(g.u(),2.2f);int s=g.u()<.5f?-1:1;m.box({X(z)+s*mix(13.f,5.f,fabsf(k)),k*h(z),z},{x*.6f,x*g.r(.4,1),x*g.r(.5,2)},col(g.r(.6,1.2)),g.u()<.4f?1:2,true);}}
  m.box({X(-150),0,-150},{9,2,540},V(.05),1,true);for(float z=-690;z<380;z+=38)m.box({X(z)+e*11.f,0,z},{1,.9f,g.r(4,12)},g.u()<.8f?AMB*.8f:REDL,3,true);
  const float PZ[]={-560,-300,-40};for(float z:PZ){float w=W(z)*.9f;hx(V(e*w,-9,z-46),V(e*w,-9,z+46),V(X(z),-6,z-30),V(X(z),-6,z+30),V(X(z),6,z-30),V(X(z),6,z+30),V(e*w,9,z-46),V(e*w,9,z+46),col(.8f),2);for(int q=0;q<24;q++){float k=g.r(.08,.9),x=1+4*powf(g.u(),2);m.box({mix(e*w,X(z),k),(g.u()<.5f?-1:1)*mix(9.f,6.f,k),z+g.r(-32,32)},{x,x*.5f,x*g.r(.5,2)},col(g.r(.7,1.2)),2,true);}}
  V o(X(-720),0,-716);m.cyl(o,o-V(0,0,26),17,20,32,V(.09),8,false);m.cyl(o-V(0,0,26),o-V(0,0,23),21,21,32,V(.12),8,false);m.cyl(o-V(0,0,14),o-V(0,0,13),14,14,28,V(1,.30f,.09f)*1.7f,3);}
 // guns
 auto gun=[&](V b,float s,float sg,float yaw){V d(sinf(yaw),0,cosf(yaw)),r(d.z,0,-d.x),u(0,sg,0);m.cyl(b-u*4.f,b+u*(5*s),13*s,11*s,24,V(.10),2);V p[8];for(int q=0;q<8;q++){int x=(q&3)==1||(q&3)==2,y=(q&3)>=2,z=q>=4;p[q]=b+r*((x?1:-1)*(y?6.5f:10.f)*s)+d*((z?(y?5.f:11.f):(y?-9.f:-12.f))*s)+u*((y?14.f:5.f)*s);}m.hexa(p,col(1.15f),2,true);for(int e=-1;e<=1;e+=2)m.cyl(b+r*(e*3.4f*s)+u*(9.5f*s)+d*(7*s),b+r*(e*3.4f*s)+u*(12*s)+d*(44*s),1.6f*s,1.1f*s,12,V(.09),8);};
 const float GZ[]={-690,-160,-20,150,310,450,580};for(float z:GZ)for(int e=-1;e<=1;e+=2){gun({e*W(z)*.27f,HU(z)+5,z},W(z)/135,1,e*g.r(0,.4));if(z>-500)gun({e*W(z)*.3f,-HD(z)-5,z},W(z)/150,-1,e*g.r(0,.5));}
 // stern: five deep engines in a dark block
 m.box({0,0,-764},{104,44,18},V(.055),2,true);for(int i=0;i<420;i++){float x=1.5f+9*powf(g.u(),2.2f);m.box({g.r(-100,100),g.r(-42,42),-783},{x*g.r(.4,1),x*g.r(.3,1),g.r(1,9)},gray(g,.05,.14),g.u()<.3f?1:2,true);}
 for(int i=-2;i<=2;i++){V o(i*41.f,i%2?-4.f:6.f,-782);float r=i%2?16.f:21.f;m.cyl(o,o-V(0,0,34),r*.86f,r,40,V(.10),8,false);m.cyl(o-V(0,0,34),o-V(0,0,30),r*1.08f,r*1.08f,40,V(.13),8,false);m.cyl(o-V(0,0,33),o-V(0,0,4),r*.93f,r*.6f,40,V(.04),8,false);m.cyl(o-V(0,0,10),o-V(0,0,9),r*.70f,r*.70f,36,V(1,.30f,.09f)*1.9f,3);for(int k=0;k<16;k++){float a=2*PI*k/16;m.box(o+V(cosf(a),sinf(a),0)*(r*1.1f)-V(0,0,17),{1.3f,1.3f,15},V(.12),8,true);}}
 // spinal gun in the bow
 m.cyl({0,0,820},{0,0,1010},9,6.5f,24,V(.09),8);for(int i=0;i<5;i++)m.cyl({0,0,846.f+i*32},{0,0,853.f+i*32},11.5f-i*.7f,11.5f-i*.7f,24,V(.15),8);}
