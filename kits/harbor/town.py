"""Everything people built. Local frames; town frame = layout.T (s along the front, d back from the terrace edge)."""
import numpy as np, bpy
import layout as L, mats as MT
from geo import *
TR=-np.pi/4
REG=dict(boug=[],ivy=[],pots=[],lamps=[],hang=[],flags=[],people=[],sit=[],shrub=[],barrels=[],crates=[],baskets=[],doors=[],moor=[])
def wpt(x,y,z,loc,rot): c,s=np.cos(rot),np.sin(rot); return np.array([loc[0]+x*c-y*s,loc[1]+x*s+y*c,loc[2]+z])
CORAL=('#cf7257','#dd9072'); PINK=('#c9667a','#dc8f8a'); OCHRE=('#dfa23a','#e9bd62'); ORANGE=('#d97b3e','#e59a55'); TEAL=('#4fa5a3','#7cbdb0'); BLUE=('#4c9db6','#7fbac0'); CREAM=('#e2cfa9','#efe0c0'); ROSE=('#d98873','#e4aa92'); SAND=('#d9b98a','#e6cfa6')
SHUT=['#2f7f7c','#3b6f8c','#5a7d4a','#7a4a34','#2a6a62']
def spread(W,n,m=1.1): return np.linspace(m+ (W-2*m)/(2*n),W-m-(W-2*m)/(2*n),n) if n>0 else []
def house(name,loc,rot,w,d,fl,cols,roof=('hip','clay',.42),kind=0,awn=(),bal=(),door=None,front=None,quoin=True,seed=0,sides=(0,1,2,3),shc=None,base=None,detail=1,peel=.6,top=True,friezes=(),coll=None,wmul=1.):
    g=G(name); r=np.random.default_rng(seed+11); tm=MT.trim(); shc=shc or SHUT[seed%len(SHUT)]; x0,x1,y0,y1=-w/2,w/2,0.,d; z=0.; nf=len(fl)
    if base: g.box(x0-.02,x1+.02,y0-.02,y1+.02,-base,0,MT.blocks())
    for f,h in enumerate(fl):
        c=cols[min(f,len(cols)-1)]; m=c if not isinstance(c,tuple) else MT.stucco(c[0],c[1],peel=peel,seed=seed+f)
        for i in range(4):
            W=side(g,x0,x1,y0,y1,i); ops=[]
            if i in sides:
                if i==0 and front and f in front: ops=[dict(o,z=z+o.get('dz',0)) for o in front[f]]
                elif f==0 and i in(0,):
                    n=max(1,int(W/3.3)); xs=spread(W,n); dk=door if door is not None else n//2
                    for j,x in enumerate(xs):
                        if j==dk: ops.append(dict(x=x,z=z,w=1.35,h=min(2.75,h-.7),k='round',fit='door',trim=.2,dc=['#6d4a32','#2f6f70','#7a5230','#4f6a4a'][r.integers(4)]))
                        else: ops.append(dict(x=x,z=z+1.05,w=1.0,h=min(1.75,h-1.6),k=['round','flat'][kind%2],fit=['window','shutters'][r.integers(2)],sc=shc))
                else:
                    n=max(1,int(W*wmul/(2.7 if f<nf-1 else 2.5))); 
                    if i==2: n=max(1,n-1)
                    hh=min(1.75 if f<nf-1 or nf<3 else 1.35,h-1.35); ft=['window','shutters','lattice','louver'][(kind+f)%4] if detail else 'window'
                    for x in spread(W,n):
                        if r.random()<.93: ops.append(dict(x=x,z=z+.95+(.1 if f else .2),w=.92,h=hh,k='round' if (kind+f)%3!=1 else 'flat',fit=ft,sc=shc,trim=.14))
            wall(g,W,z,z+h,ops,m,.30,tm); g.pop()
        z+=h
        if f<nf-1: band(g,x0,x1,y0,y1,z,tm)
    for (f,h,mm,rep) in friezes: # painted frieze under a floor line
        zz=sum(fl[:f+1]); 
        for i in(0,1,3):
            W=side(g,x0,x1,y0,y1,i); n=max(1,round(W/rep)); g.add([(0,-.035,zz-h),(W,-.035,zz-h),(W,-.035,zz),(0,-.035,zz)],[(0,1,2,3)],mm,[[(0,0),(n,0),(n,1),(0,1)]]); g.pop()
    if quoin: quoins(g,x0,x1,y0,y1,0,z-.3,tm)
    band(g,x0,x1,y0,y1,.22,MT.trim('#b9a78c'),.5,.05)
    for (x,zz,ww) in bal: balcony(g,x,zz,ww,tm)
    for a in awn: awning(g,*a[:3],**a[3])
    if top:
        cornice(g,x0,x1,y0,y1,z,tm)
        if roof[0]=='hip': hiproof(g,x0,x1,y0,y1,z+.02,roof[2],roof[1],.62,rafters=bool(detail),pt=.27 if detail else .36,rl=.40 if detail else .55)
        else:
            g.box(x0,x1,y0,y1,z-.05,z,MT.paving('#c9a98a'),'d'); balustrade(g,[(x0+.05,y0+.05),(x1-.05,y0+.05),(x1-.05,y1-.05),(x0+.05,y1-.05),(x0+.05,y0+.05)],z,h=.95)
    if roof[0]=='hip' and detail and r.random()<.7: cx,cy=r.uniform(-w*.2,w*.2),d*.62; H=z+min(w,d)/2*roof[2]; g.box(cx-.35,cx+.35,cy-.3,cy+.3,z,H+1.,MT.stucco(*SAND,seed=3)); g.box(cx-.45,cx+.45,cy-.4,cy+.4,H+1.,H+1.12,tm)
    o=g.obj(coll,loc,rot); o['h']=z; return o
def octa(r,a0=np.pi/8): return [(r/np.cos(np.pi/8)*np.cos(a0+i*np.pi/4),r/np.cos(np.pi/8)*np.sin(a0+i*np.pi/4)) for i in range(8)]
def octwall(g,r,z0,z1,m,ops=None,depth=.3,tm=None,back=False):
    S=2*r*np.tan(np.pi/8)
    for i in range(8):
        a=i*np.pi/4; g.push((0,0,0),a-np.pi/2+np.pi); g.push((-S/2,-r,0)); o=ops(i,S) if ops else []; wall(g,S,z0,z1,o,m,depth,tm,back=back); g.pop(); g.pop()
def octmold(g,r,z,m,s=1.): g.molding(octa(r),[(0,z-.42*s),(.05*s,z-.40*s),(.06*s,z-.28*s),(.16*s,z-.22*s),(.18*s,z-.10*s),(.26*s,z-.05*s),(.26*s,z+.02),(0,z+.04)],m)
def octdisc(g,r,z,m): g.poly(octa(r),z,m)
def octband(g,r,z0,z1,m,rep=1.):
    S=2*r*np.tan(np.pi/8); P=octa(r)
    for i in range(8):
        a,b=np.array(P[i]),np.array(P[(i+1)%8]); g.add([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],[(0,1,2,3)],m,[[(0,0),(rep,0),(rep,1),(0,1)]])
def domeroof(g,r,z,h,ribs=8,fin=2.6):
    t=np.linspace(0,np.pi/2,13); prof=np.c_[r*np.cos(t)**.92,z+h*np.sin(t)]; prof[0]=(r*1.02,z); g.lathe(prof,40,MT.dome())
    for i in range(ribs): a=i*2*np.pi/ribs+np.pi/8; g.tube([(p[0]*1.005*np.cos(a),p[0]*1.005*np.sin(a),p[1]+.01) for p in prof],.055,5,MT.gold() if False else MT.trim('#b99a62'))
    g.molding([(r*1.03*np.cos(a),r*1.03*np.sin(a)) for a in np.linspace(0,2*np.pi,33)[:-1]],[(0,z-.12),(.10,z-.10),(.12,z+.04),(0,z+.10)],MT.trim())
    f=[(.42,0),(.45,.08),(.2,.2),(.14,.4),(.36,.62),(.40,.78),(.30,.95),(.10,1.08),(.17,1.22),(.17,1.32),(.05,1.5),(.03,fin),(0,fin+.05)]; g.lathe([(a*.8,z+h-.05+b*.8) for a,b in f],14,MT.gold())
def tower(name,loc,rot,r,z_base,shaft,cols,tile=True,coll=None,drum=True,belv=4.3,seed=0):
    """octagonal bell tower with open arcade and teal dome"""
    g=G(name); tm=MT.trim(); m=MT.stucco(cols[0],cols[1],peel=1.1,seed=seed+4); z=0.
    g.skirt(octa(r+.22),z_base,1.5,MT.blocks()); octmold(g,r+.1,1.62,tm); octwall(g,r,1.4,shaft,m,lambda i,S:[dict(x=S/2,z=shaft*.58,w=.7,h=1.5,fit='lattice',trim=.14)] if i%2==0 and shaft>7 else [])
    z=shaft
    if tile: octmold(g,r,z+.05,tm,.7); octband(g,r+.03,z+.02,z+2.05,MT.mosaic('diamond'),.5 if r<3 else 1.); z+=2.05
    octmold(g,r+.05,z+.30,tm,1.1); z+=.3; octdisc(g,r+.25,z,MT.paving()); ra=r-.12; S=2*ra*np.tan(np.pi/8); aw=S-.62
    octwall(g,ra,z,z+belv,MT.trim('#ddccb0'),lambda i,S:[dict(x=S/2,z=z,w=aw,h=belv-.75,fit='none',trim=.14,tm=tm)],.34,tm,back=True)
    P=octa(ra); 
    for i in range(8): 
        a=np.array(P[i]); q=a*(1-.02); g.lathe([(.26,z),(.26,z+.2),(.19,z+.26),(.17,z+belv-1.9),(.26,z+belv-1.75),(.28,z+belv-1.6)],10,tm,(q[0],q[1],0))
        b=np.array(P[(i+1)%8]); mdl=(a+b)/2; dv=(b-a)/np.linalg.norm(b-a); balustrade(g,[tuple(mdl-dv*aw/2),tuple(mdl+dv*aw/2)],z,post=9,step=.25,h=.9)
    octdisc(g,ra,z+belv-.3,MT.dark('#8a7a66')); g.poly(octa(ra-.35),z+belv-.32,MT.trim('#c9b596'),up=False)
    REG['hang'].append((*wpt(0,0,z+belv-1.4,loc,rot),1.3)); z+=belv; octmold(g,ra+.02,z+.05,tm,1.15); rr=ra-.1
    if drum:
        S2=2*rr*np.tan(np.pi/8); octwall(g,rr,z,z+1.9,MT.trim('#ddccb0'),lambda i,S:[dict(x=S*q,z=z+.45,w=.42,h=1.05,fit='window',trim=.07) for q in(.28,.72)],.25,tm); z+=1.9; octmold(g,rr,z+.25,tm,1.1); z+=.25
    octdisc(g,rr+.2,z,tm); domeroof(g,rr-.05,z,rr*.88); o=g.obj(coll,loc,rot); return o
def pavilion(name,loc,rot,coll=None):
    """big octagon with blue tile roof on the west quay"""
    g=G(name); tm=MT.trim(); r=5.6; h1=6.4; S=2*r*np.tan(np.pi/8)
    g.skirt(octa(r+.35),-3,.9,MT.blocks()); octmold(g,r+.2,1.0,tm)
    octwall(g,r,.9,h1,MT.stucco('#c9604f','#dc8a70',peel=.8,seed=9),lambda i,S:[dict(x=S/2,z=.9,w=1.5,h=3.4,k='round',fit='door',trim=.35)] if i==3 else [dict(x=S/2,z=2.0,w=1.0,h=2.4,fit='lattice',trim=.2,tm=MT.trim('#6fa3a8'))],.4,tm)
    for i in range(8): # big blind arches with ochre spandrels
        a=i*np.pi/4; g.push((0,0,0),a+np.pi/2); g.push((-S/2,-r,0)); ring(g,dict(x=S/2,z=.9,w=3.3,h=4.5,k='round'),.34,-.16,0.,tm); g.pop(); g.pop()
    octband(g,r+.03,h1-.95,h1,MT.mosaic('frieze'),1.); octmold(g,r+.05,h1+.35,tm,1.4); z=h1+.35; octdisc(g,r+.4,z,MT.paving()); 
    octband(g,r+.12,z,z+1.15,MT.mosaic('diamond'),1.5); octmold(g,r+.12,z+1.3,tm,.8); ra=r-.35; z+=1.15; hb=4.6; S=2*ra*np.tan(np.pi/8); octdisc(g,r,z,MT.paving())
    octwall(g,ra,z,z+hb,MT.stucco('#cf7257','#e09a72',peel=.7,seed=5),lambda i,S:[dict(x=S/2,z=z,w=S-.95,h=hb-1.0,fit='none',trim=.26,vous=11)],.42,tm,back=True)
    for p in octa(ra+.05): 
        for q in(-.22,.22): t=np.array([-p[1],p[0]])/np.hypot(*p)*q; g.lathe([(.22,z),(.22,z+.25),(.15,z+.32),(.14,z+2.0),(.22,z+2.15),(.24,z+2.35)],10,tm,(p[0]*1.02+t[0],p[1]*1.02+t[1],0))
    P=octa(ra+.05)
    for a,b in zip(P,P[1:]+P[:1]): a,b=np.array(a),np.array(b); d=(b-a)/np.linalg.norm(b-a); balustrade(g,[tuple(a+d*.5),tuple(b-d*.5)],z,post=9,step=.27)
    REG['hang'].append((*wpt(0,0,z+hb-1.6,loc,rot),1.8)); z+=hb; octmold(g,ra+.02,z+.1,tm,1.3); re=ra+.75; Se=2*re*np.tan(np.pi/8); rise=.62; sl=np.hypot(1,rise); PE=octa(re)
    for i in range(8):
        a,b=np.array([*PE[i],z+.1]),np.array([*PE[(i+1)%8],z+.1]); e=(b-a)/Se; c=np.array([0,0,z+.1+re*rise]); mid=(a+b)/2; sv=(c-mid)/np.linalg.norm(c-mid); slope(g,a,e,sv,Se,re*sl,.5*Se/(re*sl),.5*Se/(re*sl),'blue',.26,.40); ridgecap(g,a+[0,0,.05],c+[0,0,.05],'blue',.15)
    g.poly(octa(re-.03),z+.05,MT.wood('#5f4331',1.3),up=False); zt=z+.1+re*rise; g.lathe([(.5,zt-.35),(.42,zt),(.2,zt+.2),(.16,zt+.45),(.42,zt+.75),(.42,zt+.95),(.12,zt+1.2),(.05,zt+1.6),(.02,zt+2.6),(0,zt+2.62)],14,tm); return g.obj(coll,loc,rot)
def steps(g,x0,x1,y0,y1,z0,z1,m,rail=True,n=None,side=True):
    """stairs rising towards +y"""
    n=n or int(round((z1-z0)/.16)); dy=(y1-y0)/n; dz=(z1-z0)/n
    for i in range(n): g.box(x0,x1,y0+i*dy-.03,y0+(i+1)*dy+.02,z0+(i+1)*dz-.07,z0+(i+1)*dz,m,'b'); g.box(x0,x1,y0+i*dy,y1,z0+i*dz,z0+(i+1)*dz-.07,m,'udb' if i else 'ub')
    if rail:
        for x,s in((x0-.18,-1),(x1+.18,1)):
            t=MT.trim(); V=[(x-.24,y0-.1,z0-.0),(x+.24,y0-.1,z0),(x-.24,y1,z0),(x+.24,y1,z0),(x-.24,y0-.1,z0+.28),(x+.24,y0-.1,z0+.28),(x-.24,y1,z1+.25),(x+.24,y1,z1+.25)]; g.add(V,[(0,4,6,2),(1,3,7,5),(0,1,5,4),(4,5,7,6)],MT.blocks())
            balustrade(g,[(x,y0,z0+.25),(x,y1,z1+.25)],0,post=3.4,step=.33)
def ground_parts(coll):
    # ---- lower quay
    g=G('quay'); q=L.QUAY; bl=MT.blocks(); pv=MT.paving(); tm=MT.trim('#cbb698'); P=[(a,b) for a,b in q]; 
    n=len(P); ccw=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n))>0; P=P if ccw else P[::-1]
    g.poly(P,L.QZ,pv); g.skirt(P,-7,L.QZ-.28,bl); g.molding(P,[(0,L.QZ-.32),(.14,L.QZ-.30),(.16,L.QZ-.04),(.10,L.QZ+.02),(-.42,L.QZ+.02),(-.44,L.QZ-.02)],tm); g.molding(P,[(0,.1),(.22,.15),(.22,.75),(.05,.85),(0,.9)],MT.blocks('#8f8a66','#8a7a5a',1.4,.7))
    # ring of darker paving round the fountain
    f=(22.,-20.)
    for r0,r1,c in((6.2,6.75,'#a98d70'),(9.2,9.6,'#b39a7c')): a=np.linspace(0,2*np.pi,65); X=np.array([[(f[0]+r*np.cos(t),f[1]+r*np.sin(t),L.QZ+.006) for t in a] for r in(r1,r0)]); g.sheet(X,MT.paving(c),smooth=False)
    # ---- terrace wall with store arches
    sW,sE=-56.,54.; TW=MT.stucco('#d28a74','#dcae92',peel=1.3,seed=2); 
    def ops():
        o=[]
        for x in np.arange(-26,30,5.4):
            if not -27<x<-19: o.append(dict(x=x-sW,z=L.QZ-.0,w=2.6,h=3.4,fit='dark' if x<8 else 'dark',trim=.34,vous=9))
        return o
    g.push((sW,0,0)); wall(g,sE-sW,L.QZ,L.TZ-.5,ops(),TW,.7,MT.trim()); wall(g,26-1.,-7,L.QZ,[dict(x=x,z=-.4,w=3.0,h=2.5,fit='dark',trim=.3) for x in(3,8,13,18,23)],bl,1.,MT.trim()); g.pop()
    g.push((sE,0,0),np.pi/2); wall(g,30,-7,L.TZ-.5,[],bl); g.pop(); g.push((sW,40,0),-np.pi/2); wall(g,40,-7,L.TZ-.5,[],bl); g.pop()
    g.molding([(sW,40),(sW,0),(sE,0),(sE,30)],[(0,L.TZ-.62),(.08,L.TZ-.58),(.10,L.TZ-.40),(.24,L.TZ-.30),(.26,L.TZ-.08),(.18,L.TZ),(-.5,L.TZ+.0)],MT.trim(),closed=False)
    X=[(sW,.0),(sE,0),(sE,40),(sW,40)]; g.poly(X,L.TZ+.012,MT.paving('#c9b08c',seed=3)); g.poly([(33.0,-.34),(43.0,-.34),(43.0,.2),(33.0,.2)],L.TZ+.008,MT.trim('#cdb99b'))
    g.poly([(-31,.05),(31,.05),(31,2.6),(-31,2.6)],L.QZ+.01,MT.paving('#8f7d66',seed=9)); g.box(-31,31,2.3,2.6,L.QZ,L.TZ-.6,MT.dark('#2a211b'),'udlrb'); g.poly([(-31,.6),(31,.6),(31,2.6),(-31,2.6)],L.TZ-.62,MT.dark('#2a211b'),up=False)
    # stairs opening: grand stair in front of the wall, landing at the terrace
    steps(g,33.4,42.6,-14.6,-.3,L.QZ,L.TZ,MT.trim('#cdb99b')); g.box(33.4,42.6,-.32,.02,L.TZ-1,L.TZ,MT.trim('#cdb99b'))
    balustrade(g,[(sW+.3,30),(sW+.3,.3),(32.9,.3)],L.TZ); balustrade(g,[(43.1,.3),(sE-.3,.3),(sE-.3,24)],L.TZ)
    # south-east pier
    a=np.array([46.,-37.]); 
    g.obj(coll,(*L.O,0),TR)
    for s in np.arange(-54,31,3.9): REG['ivy'].append((*L.T(s,-.12),L.TZ-.25,TR,np.random.default_rng(int(s*10)+999).uniform(.6,2.8)))
def pier(name,a,b,w,zt,rb,coll,flags=3,bal_end=True,za=None):
    """stone mole from a to b with a round bastion"""
    a,b=np.array(a,float),np.array(b,float); D=np.linalg.norm(b-a); an=np.arctan2(*(b-a)[::-1]); g=G(name); bl=MT.blocks('#d2bca0','#d99a86'); tm=MT.trim(); h=w/2; th=np.arcsin(h/rb); t=np.linspace(-np.pi+th,np.pi-th,29)[0:]; arc=[(D+rb*np.cos(q),rb*np.sin(q)) for q in t if True]
    P=[(0,-h)]+arc+[(0,h)]; g.poly(P,zt,MT.paving('#cbb18f',seed=5)); g.skirt(P,-8,zt-.1,bl,smooth=False)
    g.molding(P,[(0,zt-.30),(.10,zt-.27),(.20,zt-.12),(.20,zt+.02),(-.45,zt+.03)],tm,closed=False); g.molding(P,[(0,zt-1.10),(.05,zt-1.06),(.05,zt-.86),(0,zt-.82)],MT.trim('#4f8f92'),closed=False); g.molding(P,[(0,-.2),(.30,-.1),(.30,.75),(.08,1.0),(0,1.02)],MT.blocks('#8f8a66','#8a7a5a',1.4,.7),closed=False)
    for q in(-.6,.0,.6): # carved roundels
        x,y=D+(rb+.02)*np.cos(q*1.2),(rb+.02)*np.sin(q*1.2)
    R=rb-.28; hh=h-.28; th=np.arcsin(min(1,hh/R)); t=np.linspace(-np.pi+th,np.pi-th,17); inner=[(.6,-hh)]+[(D+R*np.cos(q),R*np.sin(q)) for q in t]+[(.6,hh)]; balustrade(g,inner,zt,post=2.7)
    loc=(*a,0.); o=g.obj(coll,loc,an)
    for i in range(flags): x=D*(i+.8)/(flags+.2); REG['flags'].append((*wpt(x,(-hh+.1)*(1 if i%2 else 1),zt,loc,an),an,i))
    return o
def bridge(coll):
    a,b=L.BR0,L.BR1; D=np.linalg.norm(b-a); an=np.arctan2(*(b-a)[::-1]); g=G('bridge'); w=4.6; z=L.BZ; tm=MT.trim(); bl=MT.blocks('#ccb494','#cf9f88',1.1,.5); n=5; sp=D/n; pw=3.4; 
    g.poly([(-6,-w),(D+7,-w),(D+7,w),(-6,w)],z,MT.paving('#c6ae8c',seed=8)); 
    for sg in(-1,1):
        g.push((0 if sg<0 else D,sg*w,0),0 if sg<0 else np.pi); ops=[dict(x=(i+.5)*sp,z=-8,w=sp-pw,h=8+z-3.0,fit='none',trim=.55,vous=17) for i in range(n)]; wall(g,D,-8,z-.35,ops,bl,w*2 if sg<0 else .1,tm); g.pop()
        P=[(-6,sg*w),(D+7,sg*w)] if sg<0 else [(D+7,w),(-6,w)]; g.molding(P,[(0,z-.75),(.10,z-.7),(.12,z-.5),(.30,z-.38),(.32,z-.06),(.22,z),(-.4,z+.01)],tm,closed=False)
        balustrade(g,[(-5.5,sg*(w-.25)),(D+6,sg*(w-.25))],z,post=3.4,h=1.05)
        for i in range(n+1): 
            x=i*sp; g.box(x-1.1,x+1.1,sg*w-(.5 if sg<0 else 0),sg*w+(.5 if sg>0 else 0),-8,z-6.5,bl); g.molding([(x-1.1,sg*w-.5 if sg<0 else w),(x+1.1,sg*w-.5 if sg<0 else w),(x+1.1,sg*w if sg<0 else w+.5),(x-1.1,sg*w if sg<0 else w+.5)],[(0,z-6.6),(.12,z-6.5),(.12,z-6.3),(0,z-6.0)],tm)
    # gate
    gx=D*.40; gh=7.2; gd=2.6; 
    g.push((gx,-w,0)); 
    for y0 in(0,): pass
    g.pop()
    for face,ang,xo in((0,np.pi/2,gx+gd/2),(1,-np.pi/2,gx-gd/2)):
        g.push((xo,-w if face==0 else w,0),ang); W=2*w; wall(g,W,z,z+gh,[dict(x=W*.29,z=z,w=2.9,h=5.0,fit='none',trim=.34,vous=11),dict(x=W*.71,z=z,w=2.9,h=5.0,fit='none',trim=.34,vous=11)],MT.blocks('#d3bd9d','#d2a78e',1.0,.5),gd if face==0 else .05,tm)
        g.add([(.6,-.05,z+5.15),(W-.6,-.05,z+5.15),(W-.6,-.05,z+6.15),(.6,-.05,z+6.15)],[(0,1,2,3)],MT.mosaic('frieze'),[[(0,0),(4,0),(4,1),(0,1)]]); g.pop()
    for y in(-w-.25,w+.25): g.box(gx-gd/2-.2,gx+gd/2+.2,y-.55,y+.55,z-3,z+gh+.1,MT.blocks('#d3bd9d','#d2a78e',1.0,.5))
    R=[(gx-gd/2-.2,-w-.8),(gx+gd/2+.2,-w-.8),(gx+gd/2+.2,w+.8),(gx-gd/2-.2,w+.8)]; g.molding(R,[(0,z+gh-.5),(.1,z+gh-.45),(.14,z+gh-.2),(.34,z+gh-.05),(.36,z+gh+.3),(0,z+gh+.35)],tm); g.poly(R,z+gh+.33,tm)
    loc=(*a,0.); g.obj(coll,loc,an)
    for i,x in enumerate(np.arange(4,D+4,11.5)):
        if abs(x-gx)<3: continue
        REG['lamps'].append((*wpt(x,(w-.75)*(1 if i%2 else -1),z,loc,an),an+(np.pi/2 if i%2 else -np.pi/2)))
    # small temple at the far end
    e=wpt(D+1.5,0,z,loc,an); t=G('temple'); ra=4.0; t.skirt(octa(ra+1.2),-9,.3,MT.blocks()); octdisc(t,ra+1.2,.3,MT.paving()); hb=5.4; octwall(t,ra,.3,hb+.3,MT.trim('#dccbb0'),lambda i,S:[dict(x=S/2,z=.3,w=S-.9,h=hb-1.1,fit='none',trim=.24,vous=9)],.5,tm,back=True)
    for p in octa(ra+.12): t.lathe([(.3,.3),(.3,.6),(.2,.7),(.18,3.2),(.3,3.4),(.32,3.65)],12,tm,(p[0],p[1],0))
    octmold(t,ra+.05,hb+.65,tm,1.5); octdisc(t,ra+.3,hb+.6,tm); octband(t,ra+.03,hb-.55,hb+.1,MT.mosaic('frieze'),1.); domeroof(t,ra-.05,hb+.65,ra*.9); t.obj(coll,tuple(e),an); REG['hang'].append((e[0],e[1],e[2]+4.2,1.6)); return D
def fountain(coll):
    g=G('fountain'); s=MT.trim('#cbb89a',.6); r=3.5; a=np.linspace(0,2*np.pi,65)[:-1]; R=r*(1+.10*np.abs(np.cos(2*a))**6)
    P=[(q*np.cos(t),q*np.sin(t)) for q,t in zip(R,a)]; g.molding(P,[(.45,0),(.45,.14),(.32,.18),(.25,.30),(.25,.62),(.34,.70),(.38,.80),(.36,.88),(-.12,.88),(-.14,.80),(-.10,.1)],s); 
    n=20
    for i in range(n): # carved panels
        t=i*2*np.pi/n+.1; q=np.interp(t%(2*np.pi),a,R)+.26; g.push((q*np.cos(t),q*np.sin(t),0),t+np.pi/2); ring(g,dict(x=0,z=.34,w=.62,h=.24,k='flat'),.035,-.03,0,s,gb=0.); g.lathe([(0,0),(.09,0),(.07,.03),(0,.04)],8,s,(0,0,0)) if False else None; g.pop()
    g.poly([(p[0]*.99,p[1]*.99) for p in P],.12,MT.mosaic('diamond') if False else MT.flat('#3f8f92')); 
    for t in range(4): c=t*np.pi/2; x,y=3.95*np.cos(c),3.95*np.sin(c); g.push((x,y,0),c); g.cbox(-.42,.42,-.55,.55,0,.98,s,.04); g.cbox(-.5,.5,-.63,.63,.98,1.10,s,.03); g.pop()
    g.lathe([(.75,.1),(.75,.5),(.55,.62),(.38,.8),(.30,1.1),(.42,1.35),(.5,1.45),(1.0,1.62),(1.5,1.85),(1.62,2.0),(1.60,2.06),(1.5,2.03),(1.0,1.86),(.4,1.8)],36,s); g.lathe([(.36,1.8),(.36,1.95),(.22,2.1),(.17,2.4),(.24,2.65),(.55,2.82),(.86,3.0),(.93,3.1),(.9,3.14),(.8,3.1),(.3,3.0)],30,s); g.lathe([(.2,3.0),(.13,3.15),(.10,3.4),(.17,3.55),(.12,3.7),(0,3.72)],16,s)
    loc=(*L.FOUNT,L.QZ); g.obj(coll,loc); return loc
def stall(name,loc,rot,c1,c2,w=3.2,d=2.0,seed=0,coll=None,kind='fruit'):
    g=G(name); r=np.random.default_rng(seed); wm=MT.wood('#7b5a40',.9); h0,h1=2.5,2.05
    for x in(-w/2,w/2):
        for y,h in((0,h1),(d,h0)): g.tube([(x+r.normal(0,.03),y,0),(x,y,h+.06)],.045,7,wm)
    for y,h in((0,h1),(d,h0)): g.tube([(-w/2-.12,y,h),(w/2+.12,y,h)],.035,6,wm)
    n=22; U=np.linspace(-w/2-.12,w/2+.12,n); V=np.linspace(-.28,d+.12,9); X=np.array([[(u,v,h1+(h0-h1)*v/d+.05-.13*np.sin(np.pi*np.clip(v/d,0,1))*(1-.55*(2*u/w)**2)+.02*np.sin(u*5+v*3)) for v in V] for u in U]); m=MT.cloth(c1,c2,.28); g.sheet(X,m,np.array([[(u+w,v) for v in V] for u in U]))
    va=np.array([[(u,-.29-.01*k,h1-.0-.03-.30*k*(.65+.35*abs(np.sin((u+w)/.28/2*np.pi)))) for k in(0,.5,1)] for u in U]); g.sheet(va,m,np.array([[(u+w,k*.3) for k in(0,.5,1)] for u in U]))
    # counter with slanted trays
    g.box(-w/2+.1,w/2-.1,.35,d-.35,0,.62,MT.wood('#8a6545',1.1)); k=max(3,int(w/.75)); tw=(w-.3)/k
    FR=[('#c62f1f','#d9552a','#b3201c'),('#6f9a2e','#8fb23c','#55802a'),('#e08a1e','#eda83a','#d06f18'),('#e3c62f','#efd95a','#cfa81f'),('#7a2a52','#93406a','#5c1f42'),('#d9b487','#c79a66','#b7844f')]
    sp=G('fr'); sp.lathe([(0,-.05),(.035,-.035),(.05,0),(.035,.035),(0,.045)],7,MT.flat('#ffffff'))
    for i in range(k):
        x0=-w/2+.15+i*tw; x1=x0+tw-.05; z0,z1=.66,.98; y0,y1=.30,d-.5; g.add([(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1),(x0,y0,z0+.14),(x1,y0,z0+.14),(x1,y1,z1+.14),(x0,y1,z1+.14)],[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],MT.wood('#a37a52',.7)); c=FR[(i+seed)%len(FR)]; sp.mats=[MT.rnd_ramp('fruit_'+c[0],*c)]
        nx,ny=max(2,int((x1-x0)/.105)),max(3,int((y1-y0)/.10)); px,py=np.meshgrid(np.linspace(x0+.06,x1-.06,nx),np.linspace(y0+.06,y1-.06,ny)); px=px.ravel()+r.normal(0,.012,px.size); py=py.ravel()+r.normal(0,.012,py.size); pz=z0+(z1-z0)*(py-y0)/(y1-y0)+.09+r.uniform(-.01,.05,px.size); g.many(sp,np.c_[px,py,pz],0,r.uniform(.85,1.25,px.size),r.random(px.size))
    if kind=='rug': 
        for q in(-1,1): x=q*(w/2-.55); g.add([(x-.5,-.06,.35),(x+.5,-.06,.35),(x+.5,-.05,1.95),(x-.5,-.05,1.95)],[(0,1,2,3)],MT.cloth(rug=True),[[(0,0),(0,1),(1,1),(1,0)]])
    loc=tuple(loc); g.obj(coll,loc,rot)
    for q in range(int(r.integers(2,5))): REG[['baskets','crates','barrels'][r.integers(3)]].append((*wpt(r.uniform(-w/2-.6,w/2+.6),r.choice([-.55,d+.3]),0,loc,rot),r.uniform(0,6.28)))
def arcade(coll):
    g=G('arcade'); w=28.; n=6; sp=w/n; H=7.0; tm=MT.trim(); fr=MT.mosaic('fresco',.75); x0=-14.; pk=MT.stucco('#cf7d66','#dc9d82',peel=.9,seed=7); D=5.6; aw=sp-1.15; ah=5.0
    for y,ang,xo in((0.,0.,x0),(D+.7,np.pi,-x0)):
        g.push((xo,y,0),ang); wall(g,w,0,H,[dict(x=(i+.5)*sp,z=0,w=aw,h=ah,fit='none',trim=.36,vous=13) for i in range(n)],fr,.7,tm,back=False)
        for q in g.Q[-1:]: pass
        g.pop()
    # rescale fresco uv
    fi=g.mats.index(fr); g.Q=[(F,m,(uv*np.array([1/3.6,1/2.02]) if m==fi else uv),r,s) for F,m,uv,r,s in g.Q]
    for y in(0.,D):
        for i in range(n+1):
            x=x0+i*sp; hw=.575 if 0<i<n else .62; a,b=max(x0-.05,x-hw-.05),min(-x0+.05,x+hw+.05); g.box(a,b,y-.07,y+.77,0,ah-aw/2-.32,pk); g.molding([(a,y-.07),(b,y-.07),(b,y+.77),(a,y+.77)],[(0,0),(.12,.02),(.12,.32),(.05,.40),(0,.44)],tm); zc=ah-aw/2; g.molding([(a,y-.07),(b,y-.07),(b,y+.77),(a,y+.77)],[(0,zc-.42),(.05,zc-.38),(.05,zc-.26),(.15,zc-.12),(.17,zc),(0,zc+.02)],tm); g.poly([(a-.1,y-.17),(b+.1,y-.17),(b+.1,y+.87),(a-.1,y+.87)],zc,tm)
            if y==0: REG['ivy'].append((*wpt(x+.1,-.1,zc-.2,(*L.T(0,12),L.TZ),TR),TR,3.0)); REG['pots'].append((*wpt(x+.05,-.75,0,(*L.T(0,12),L.TZ),TR),.9))
    m=MT.wood('#6b4a34',1.2); g.box(x0,-x0,0,D+.7,H-.55,H-.4,m)
    for x in np.arange(x0+.6,-x0,1.15): g.box(x-.09,x+.09,.6,D+.1,H-.80,H-.55,m)
    for i in range(n): x=x0+(i+.5)*sp; REG['hang'].append((*wpt(x,.35,ah-.05-.95,(*L.T(0,12),L.TZ),TR),.95)); 
    cornice(g,x0,-x0,0,D+.7,H+.25,tm,1.5); g.poly([(x0,0),(-x0,0),(-x0,D+.7),(x0,D+.7)],H+.2,MT.paving()); balustrade(g,[(x0+.2,.2),(-x0-.2,.2)],H+.25,h=.95)
    # courtyard steps behind
    steps(g,-6,6,9.5,17.5,0,5.0,MT.trim('#cdb99b')); g.box(x0,-6.4,9.5,17.5,0,5.0,MT.blocks()); g.box(6.4,-x0,9.5,17.5,0,5.0,MT.blocks()); g.poly([(x0,9.5),(-6.4,9.5),(-6.4,17.5),(x0,17.5)],5.01,MT.paving()); g.poly([(6.4,9.5),(-x0,9.5),(-x0,17.5),(6.4,17.5)],5.01,MT.paving()); balustrade(g,[(x0+.3,9.8),(-6.7,9.8)],5.0); balustrade(g,[(6.7,9.8),(-x0-.3,9.8)],5.0)
    for y0 in(10.,): [REG['boug'].append((*wpt(u,9.5,5.6,(*L.T(0,12),L.TZ),TR),TR,.7)) for u in np.r_[np.linspace(-13,-7.5,6),np.linspace(7.5,13,6)]]
    g.obj(coll,(*L.T(0,12),L.TZ),TR)
    for u in np.linspace(-14,14,30): REG['boug'].append((*wpt(u,-.12,H+.25,(*L.T(0,12),L.TZ),TR),TR,1.0 if (u<-5 or u>2) else .45))
def boat(name,loc,rot,Lh=6.,sail=None,cl='#7b4f33',coll=None,furl=False,seed=0,mast=True,static=True):
    """clinker boat; origin at the waterline"""
    g=G(name); wm=MT.wood(cl,1.1); wi=MT.wood('#9a7350',1.1); B=Lh*.29; n=25; t=np.linspace(-1,1,n); W=B/2*np.clip(1-np.abs(t)**2.6,0,1)**.8; W=np.maximum(W,.02); sheer=.52+.55*np.abs(t)**2.6*(1+.35*(t>0)); keel=-.34+.75*np.abs(t)**5; X=t*Lh/2*(1+.03*np.abs(t)); ns=8
    def hull(inset):
        R=[]
        for s in(-1,1):
            q=np.linspace(0,1,ns); G_=np.array([[(X[i]*(1-inset*.02),s*max(0,W[i]-inset)*np.sin(np.pi/2*k)**.72,keel[i]+inset*.8+(sheer[i]-keel[i]-inset*.8*(1-k))*(1-np.cos(np.pi/2*k))**.9) for k in q] for i in range(n)]); R.append(G_)
        return R
    out=hull(0.); 
    for s,Gx in zip((-1,1),out):
        # each strake steps out a little
        for a in range(ns-1):
            S=Gx[:,a:a+2].copy(); S[:,0]+=np.array([0,s*.022,-.004]); g.sheet(S if s>0 else S[::-1],wm,rnd=g.rng.random(),smooth=True)
    for s,Gx in zip((-1,1),hull(.055)): g.sheet(Gx if s<0 else Gx[::-1],wi,rnd=.4)
    for s in(-1,1): P=[(X[i],s*(W[i]+.0),sheer[i]+.02) for i in range(n)]; g.tube(P,.045,6,MT.wood('#5b3a26',.8),rnd=.3)
    z0=.02; bi=lambda x:np.interp(x,X,W)*.80
    for x in np.arange(-Lh*.40,Lh*.40,.26): # floor boards across
        b=bi(x)*.78; g.box(x,x+.235,-b,b,z0-.12,z0-.08,wi)
    for x in(-Lh*.27,.0,Lh*.25): b=bi(x)*1.08; g.box(x-.15,x+.15,-b,b,.24,.29,wi)
    for x in np.linspace(-Lh*.40,Lh*.40,9): # ribs
        for s in(-1,1): i=np.argmin(abs(X-x)); g.tube([(x,s*(max(0,W[i]-.06))*np.sin(np.pi/2*k)**.72,keel[i]+.05+(sheer[i]-keel[i]-.05)*(1-np.cos(np.pi/2*k))**.9) for k in np.linspace(.15,1,6)],.028,5,wm)
    for e,i in((1,-1),(-1,0)): g.cbox(X[i]-.07,X[i]+.07,-.06,.06,keel[i]-.1,sheer[i]+(.34 if e>0 else .2),MT.wood('#5b3a26',.8),.02)
    if mast and sail:
        mh=Lh*.86; mx=Lh*.07; g.tube([(mx,0,-.1),(mx,0,mh)],np.linspace(.075,.05,2),8,MT.wood('#7d5a3c',1.)); ya=np.array([mx+Lh*.42,.12,mh*.30]); yb=np.array([mx-Lh*.40,.12,mh*1.42]); yard=np.array([ya+(yb-ya)*q+np.array([0,0,-.18*np.sin(np.pi*q)]) for q in np.linspace(0,1,12)]); g.tube(yard,np.linspace(.05,.03,12),6,MT.wood('#7d5a3c',1.))
        if furl:
            for q in range(26): p=yard[0]+(yard[-1]-yard[0])*q/25
            g.tube([yard[0]+(yard[-1]-yard[0])*q+np.array([0,.02,-.10-.05*np.sin(q*23)]) for q in np.linspace(.03,.97,30)],.10+.03*np.sin(np.linspace(0,40,30)),8,MT.cloth('#e2d4b6'))
        else:
            clew=np.array([mx-Lh*.40,-.25,mh*.20]); k=22; j=16; S=np.zeros((k,j,3))
            for i,q in enumerate(np.linspace(.02,.98,k)):
                p=ya+(yb-ya)*q+np.array([0,0,-.18*np.sin(np.pi*q)]); base=ya+(clew-ya)*q**.85*1.0
                for v,h in enumerate(np.linspace(0,1,j)): b=p*(1-h)+base*h; bulge=.17*Lh*np.sin(np.pi*min(1,q*1.02))*np.sin(np.pi*h**.8)*.62; S[i,v]=b+np.array([0,bulge+.04*np.sin(q*9+h*4),0])
            g.sheet(S,MT.sail(*sail)); g.tube([clew,(-Lh*.42,0,.6)],.012,4,MT.flat('#b09a74'))
        for e in((-Lh*.46,0,.75),(Lh*.47,0,.85),(mx-.2,B*.46,.6),(mx-.2,-B*.46,.6)): g.tube([(mx,0,mh-.1),e],.012,4,MT.flat('#8f7a58'))
    else:
        for s in(-1,1): g.tube([(-Lh*.30,s*.25,.36),(Lh*.32,s*.42,.40)],.028,6,wi); g.box(Lh*.28,Lh*.44,s*.42-.07,s*.42+.07,.38,.41,wi)
    r=[(np.cos(a)*(.16+.018*a/6),np.sin(a)*(.16+.018*a/6),.0) for a in np.linspace(0,31,90)]; g.push((Lh*.33,.05,.33)); g.tube(r,.018,5,MT.flat('#b39a6c')); g.pop()
    return g.obj(coll,loc,rot)
def posts(coll):
    g=G('posts'); m=MT.wood('#7a6047',.9,'y'); rp=MT.flat('#a89068'); r=np.random.default_rng(4); P=np.array([L.T(*p) for p in L.QUAY[1:16]]); seg=np.linalg.norm(np.diff(P,axis=0),axis=1); cum=np.r_[0,np.cumsum(seg)]; last=None
    for i,u in enumerate(np.arange(1.,cum[-1]-1,3.4)):
        k=min(np.searchsorted(cum,u,'right')-1,len(seg)-1); d=(P[k+1]-P[k])/seg[k]; nrm=np.array([d[1],-d[0]]); c=P[k]+d*(u-cum[k]); inside=1 if ((L.T(10,-8)-c)@nrm)>0 else -1; c=c-nrm*inside*.28; h=L.QZ+r.uniform(.75,1.35); g.tube([(*c,-5),(c[0]+r.normal(0,.04),c[1]+r.normal(0,.04),h)],.15,9,m,rnd=r.random(),cap=True); g.lathe([(.165,h-.42),(.175,h-.36),(.17,h-.24)],9,rp,(*c,0))
        top=np.array([*c,h-.3])
        if last is not None and i%4: q=np.linspace(0,1,9)[:,None]; w=last*(1-q)+top*q; w[:,2]-=.42*np.sin(np.pi*q[:,0]); g.tube(w,.025,5,rp)
        last=top; REG['moor'].append(tuple(top))
    g.obj(coll)
def lane(g):
    """back street climbing between two houses: steps, an arch overhead, washing lines, wall lamps"""
    x0,x1=-12.05,-8.95; st=MT.trim('#c9b493'); steps(g,x0,x1,37.6,45.1,5.0,10.0,st,rail=False); r=np.random.default_rng(8)
    for y,ht in((36.2,5.2),): 
        g.push((x0-.1,y,0)); W=x1-x0+.2; wall(g,W,5.0,5.0+ht,[dict(x=W/2,z=5.0,w=2.55,h=3.7,fit='none',trim=.22,vous=9)],MT.stucco('#d9b083','#e6cda4',seed=61),.7,MT.trim(),back=True); g.box(-.05,W+.05,-.1,.8,5+ht,5+ht+.16,MT.trim()); g.pop()
        REG['boug']+= [(*wpt(u,y-.1,5+ht+.15,(*L.O,L.TZ),TR),TR,.8) for u in np.linspace(x0+.2,x1-.2,5)]; REG['hang'].append((*wpt((x0+x1)/2,y+.35,8.0,(*L.O,L.TZ),TR),.8))
    C=['#e8e0cf','#c8574a','#e5b04a','#4f9aa0','#ddd3bf','#8a5a92','#d9865a','#f0e8d8']
    for k,(y,z) in enumerate(((33.9,9.4),(38.9,10.6),(41.2,11.8),(43.4,12.6))): # washing
        t=np.linspace(0,1,9); P=np.c_[x0+(x1-x0)*t,np.full(9,y),z-.22*np.sin(np.pi*t)]; g.tube(P,.008,4,MT.flat('#c8bda6')); u=.10
        while u<.86:
            w=r.uniform(.14,.24); h=r.uniform(.5,1.0); q=np.linspace(u,min(u+w,.94),6); X=np.array([[(x0+(x1-x0)*a,y+.05*np.sin(a*30+k+v*3)*v,z-.22*np.sin(np.pi*a)-v*h) for v in np.linspace(0,1,7)] for a in q]); g.sheet(X,MT.cloth(C[r.integers(len(C))],None,trans=.4)); u+=w+r.uniform(.02,.05)
    for x,y,z,s in((x0+.02,35.0,7.6,1),(x1-.02,40.0,9.9,-1),(x0+.02,44.0,12.4,1)): # lamps on brackets
        g.tube([(x,y,z+.55),(x+s*.25,y,z+.72),(x+s*.42,y,z+.62)],.018,5,MT.iron()); g.tube([(x,y,z+.25),(x+s*.3,y,z+.66)],.012,4,MT.iron()); REG['hang'].append((*wpt(x+s*.42,y,z+.02,(*L.O,L.TZ),TR),.72))
    for i,(y,s) in enumerate(((33.2,1),(34.6,-1),(35.6,1),(37.2,-1),(39.4,1),(41.4,-1),(42.8,1),(44.8,-1),(46.4,1),(46.6,-1))): # pots on the steps
        zz=5.0+max(0,min(1,(y-37.6)/7.5))*5.0; REG['pots'].append((*wpt((x0+.34) if s>0 else (x1-.34),y,zz+.04,(*L.O,L.TZ),TR),.8))
    for y,s,ln in((33.6,1,3.0),(38.4,-1,2.6),(40.6,1,3.4),(45.0,-1,2.8)): REG['ivy'].append((*wpt(x0+.03 if s>0 else x1-.03,y,11.6 if y<38 else 14.2,(*L.O,L.TZ),TR),TR+(np.pi/2 if s>0 else -np.pi/2),ln+.01))
def corals(coll):
    """reef in the shallows by the beach"""
    import sea; d=np.load(sea.ROOT+'/out/shore.npz')['H']; r=np.random.default_rng(31); g=G('reef'); C=[('#94506e','#b98298','#6e3a5c'),('#b87a48','#cfa068','#94603c'),('#67885a','#92aa72','#46684c'),('#74699a','#9a90b8','#54487c'),('#a89668','#c4b48a','#7e6e4a'),('#5a8c92','#86aeb0','#3f6c78'),('#a85a50','#c88272','#7e4038')]; CM=[sea.coral_mat(i,q) for i,q in enumerate(C)]; PC=np.c_[r.uniform(0,33,26),r.uniform(-94,-64,26)]
    n=0
    while n<430:
        q=PC[r.integers(26)]; x,y=q+r.normal(0,2.3,2); i,j=int(x+260),int(y+300); z=d[i,j]
        if not -4.2<z<-.95: continue
        c=CM[r.integers(7)]; s=r.lognormal(-.65,.38); t=r.random(); n+=1; g.push((x,y,z-.06),r.uniform(0,6.28),s)
        if t<.30: # lettuce plates
            for q in range(r.integers(3,6)):
                a=np.linspace(0,2*np.pi,19); R=(.75-.11*q)*(1+.13*np.sin(a*5+q)+.06*np.sin(a*11)); zz=.10+q*.12; o=r.normal(0,.09,2); g.sheet(np.array([np.c_[o[0]+R*f*np.cos(a),o[1]+R*f*np.sin(a),zz+.14*f**2+.045*np.sin(a*7+q)*f] for f in(.05,.5,1.)]),c,rnd=r.random())
        elif t<.52: # brain
            a=np.linspace(0,np.pi/2,8); g.lathe(np.c_[.55*np.cos(a)*(1+.05*np.sin(a*14)),.42*np.sin(a)],16,c,rnd=r.random())
        elif t<.80: # branching
            for q in range(r.integers(9,17)):
                a,e=r.uniform(0,6.28),r.uniform(.5,1.3); v=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]); p=v*.12; h=r.uniform(.4,.85); w=v+r.normal(0,.25,3); g.tube([p*0,p+v*h*.5,p+v*h*.5+w*h*.45],[.05,.04,.022],5,c,rnd=r.random())
        else: # sea grass
            for q in range(14): a=r.uniform(0,6.28); h=r.uniform(.6,1.2); o=r.normal(0,.16,2); X=np.array([[(o[0]+w*np.cos(a)+.2*v*v*np.sin(q),o[1]+w*np.sin(a)+.15*v*v,h*v) for w in(-.03*(1-v),.03*(1-v)+.004)] for v in np.linspace(0,1,5)]); g.sheet(X,MT.leaf('shrub'),rnd=r.random())
        g.pop()
    g.obj(coll)
def build(coll):
    ground_parts(coll); T=L.T; Z=L.TZ
    tower('bell',(*L.BELL,L.QZ),TR+np.pi/8*0,3.2,-9,7.2,('#cf6a55','#e09a7c'),coll=coll,seed=1)
    # ---- front row on the terrace
    house('pink',(*T(-46,12),Z),TR,11,11,[4.4,3.5,3.3],[('#9d7fb0','#c98fa0'),PINK],('hip','clay',.42),0,door=1,seed=1,coll=coll,awn=[(3.2,3.1,2.2,dict(c1='#3a9aa0'))])
    house('yellow',(*T(-35.4,13),Z),TR,8.6,9,[3.8,3.2],[OCHRE],('hip','clay',.42),1,seed=2,coll=coll,awn=[(-1.9,3.2,2.3,dict(c1='#2f9f9f')),(1.9,3.2,2.3,dict(c1='#2f9f9f'))],quoin=False)
    fr={0:[dict(x=2.6,dz=1.1,w=1.1,h=1.9,fit='lattice'),dict(x=5.6,dz=0,w=1.5,h=3.0,fit='door',dc='#27606a',trim=.22),dict(x=8.6,dz=1.1,w=1.1,h=1.9,fit='lattice'),dict(x=12.6,dz=1.1,w=1.1,h=1.9,fit='lattice')],
        1:[dict(x=x,dz=.95,w=1.25,h=2.55,fit='lattice',trim=.24) for x in(2.6,5.9,9.2,12.6)]}
    house('blue',(*T(-22.4,12),Z),TR,15.2,13,[4.7,4.6],[('#d3745c','#e08f63'),BLUE],('hip','blue',.40),0,front=fr,seed=3,coll=coll,bal=[(-1.7,5.6,3.4),(5.0,5.6,2.2)],awn=[(-5.0,3.55,2.9,dict(c1='#e08a34',out=1.7)),(-1.95,3.6,2.8,dict(c1='#e08a34',out=1.7)),(1.0,3.5,2.6,dict(c1='#dd7f2e',out=1.6))],friezes=[(1,.62,MT.mosaic('frieze'),1.15)])
    house('lantern_h',(*T(-22.4,16.5),Z+9.3),TR,7.0,6.0,[4.2],[CREAM],('hip','clay',.42),0,seed=4,coll=coll,wmul=1.3)
    arcade(coll)
    # portal house
    fr={0:[dict(x=5.6,dz=0,w=2.3,h=3.6,fit='door',trim=.30)],1:[],2:[dict(x=5.6+q,dz=.55,w=1.05,h=2.55,fit='lattice',trim=.17) for q in(-1.45,0,1.45)]}
    o=house('portal',(*T(20.0,12),Z),TR,11.2,11.,[4.8,1.6,4.0],[('#e3d0ab','#efe1c4')],('hip','clay',.44),0,front=fr,sides=(0,1,3),seed=5,coll=coll,bal=[(0,6.6,5.0)],peel=1.2,friezes=[(2,.95,MT.mosaic('frieze'),1.75)])
    p=G('portal_ring'); e=dict(x=0,z=0,w=2.9,h=4.15,k='ogee',tm=MT.trim()); ring(p,dict(e,w=2.95,h=3.95,k='round'),.62,-.10,.02,MT.mosaic('frieze'),uv=1.15); ring(p,dict(e,w=4.2,h=6.15,k='ogee'),.32,-.20,.02,MT.trim('#e3d3b4')); ring(p,dict(e,w=2.6,h=3.75,k='round'),.17,-.16,.02,MT.trim('#e3d3b4')); 
    P=outline(0,0,4.2,6.15,'ogee'); from mathutils.geometry import tessellate_polygon as tp; Hh=outline(0,0,2.9,3.9,'round'); pts=np.vstack([P,Hh[::-1]]); Tt=np.array(tp([[(a,b,0.) for a,b in pts]])); V=np.c_[pts[:,0],np.full(len(pts),-.04),pts[:,1]]; nn=np.cross(V[Tt[:,1]]-V[Tt[:,0]],V[Tt[:,2]]-V[Tt[:,0]])[:,1]; Tt=np.where((nn<0)[:,None],Tt,Tt[:,::-1]); p.add(V,Tt,MT.mosaic('frieze'),(V[Tt][...,[0,2]]*np.array([1/2.1,1/1.2]))); p.push((0,-.12,4.95),0); p.add(*rosette(.52),MT.trim('#e3d3b4')); p.pop(); p.obj(coll,(*T(20.0,12),Z),TR)
    house('yellow2',(*T(31.5,12.6),Z),TR,11.4,10,[4.3,3.7],[('#d98a5a','#e2aa62'),OCHRE],('hip','clay',.42),0,seed=6,coll=coll,awn=[(2.2,3.4,3.4,dict(c1='#2f9f9c',out=1.7)),(-3.2,3.4,2.4,dict(c1='#c94f3c',c2='#eadbbd'))],friezes=[(1,.5,MT.mosaic('fresco',.7),1.6)])
    house('coral',(*T(43.4,12),Z),TR,11.6,11,[4.4,3.6,3.4],[CORAL],('hip','clay',.42),0,seed=7,coll=coll,bal=[(0,5.0,3.0)])
    house('ochre3',(*T(52.5,16),Z),TR+np.pi/2*0,7.4,9,[3.7,3.2],[SAND,OCHRE],('hip','clay',.42),1,seed=8,coll=coll,quoin=False)
    # ---- rows behind, stepping up the hill
    R=[('palace',-2,34,14,12,5.0,[4.6,4.2,4.0],[('#d9783f','#e39a56'),CORAL],('hip','blue',.40),0),('palace2',8.5,35,9,10,5.0,[4.4,4.0],[ORANGE],('hip','clay',.40),2),
       ('tan',-16,33,8,9,5.0,[4.0,3.4],[CREAM],('hip','clay',.42),0),('rose',-27,31,9,9,4.0,[4.0,3.4,3.2],[ROSE],('hip','clay',.42),1),('red',-39,30,10,10,3.5,[3.9,3.4],[('#b9524a','#d07c68')],('hip','clay',.42),0),
       ('tealt',20,33,8,8,5.5,[4.0,3.6,3.4],[TEAL],('flat',),0),('teal_top',21.5,34.5,4.2,4.2,16.5,[3.0],[ROSE],('hip','clay',.45),0),('white',31,32,9,9,5.0,[3.8,3.4],[CREAM],('hip','clay',.42),1),('pink2',42,33,9,9,5.5,[3.8,3.4,3.0],[PINK],('hip','clay',.42),2),
       ('och4',-8,52,10,9,10.5,[3.8,3.3],[OCHRE],('hip','clay',.42),0),('cor4',5,54,9,9,11.5,[3.8,3.3,3.],[CORAL],('hip','clay',.42),1),('tea4',17,52,8,8,11,[3.8,3.2],[TEAL],('flat',),0),('cre4',29,50,10,9,10.5,[3.8,3.2,3.],[CREAM],('hip','clay',.42),2),('ora4',42,50,9,9,11,[3.8,3.2],[ORANGE],('hip','clay',.42),0),
       ('p5',-20,50,8,8,9.5,[3.6,3.2],[PINK],('hip','clay',.42),1),('b5',-32,46,8,8,8.0,[3.6,3.2],[BLUE],('hip','clay',.42),0),('t6',12,72,9,9,17,[3.6,3.2,3.],[SAND],('hip','clay',.42),0),('t7',25,69,8,8,16.5,[3.6,3.2],[ROSE],('hip','clay',.42),1),('t8',37,67,9,8,16,[3.6,3.2],[OCHRE],('hip','clay',.42),2),('t9',50,48,9,8,10,[3.6,3.2],[CREAM],('hip','clay',.42),0)]
    for i,(nm,s,d,w,dd,dz,fl,co,ro,k) in enumerate(R): house(nm,(*T(s,d),Z+dz),TR+np.random.default_rng(i).normal(0,.04),w,dd,fl,co,ro,k,seed=20+i,coll=coll,base=6,detail=1 if i<8 else 0)
    # upper back terraces so nothing floats
    g=G('backwalls'); 
    for (s0,s1,d0,d1,z) in((-46,48,29.5,46,5.0),(-38,56,45,60,10.),(4,46,62,80,16.)): g.box(s0,s1,d0,d1,z-8,z,MT.blocks(),'u'); g.poly([(s0,d0),(s1,d0),(s1,d1),(s0,d1)],z,MT.paving('#bfa583')); [balustrade(g,q,z) for q in ([[(s0,d0+.3),(-6.5,d0+.3)]] if z==5. else [[(s0,d0+.3),(-12.4,d0+.3)],[(-8.8,d0+.3),(s1,d0+.3)]] if z==10. else [[(s0,d0+.3),(s1,d0+.3)]])]; 
    balustrade(g,[(6.5,29.8),(48,29.8)],5.0); lane(g); g.obj(coll,(*L.O,Z),TR)
    # ---- west quay
    g=G('westquay'); P=L.WEST; n=len(P); g.poly(P,L.WZ,MT.paving('#c8ae8a',seed=6)); g.skirt(P,-8,L.WZ-.25,MT.blocks('#d0b89a','#d59c86')); g.molding(P,[(0,L.WZ-.30),(.12,L.WZ-.28),(.18,L.WZ-.05),(.12,L.WZ+.02),(-.42,L.WZ+.02)],MT.trim()); g.molding(P,[(0,.0),(.25,.1),(.25,.75),(.05,.9),(0,.95)],MT.blocks('#8f8a66','#8a7a5a',1.4,.7)); balustrade(g,[(-52,-65.6),(-27,-62.1)],L.WZ); balustrade(g,[(-27,-52.0),(-40.3,-49.3)],L.WZ) if False else None; g.obj(coll)
    pier('pier1',(-30,-57),tuple(L.BAST1+np.array([6,0])),9.4,L.WZ+.07,5.6,coll,2); pier('pier2',(-30,21),tuple(L.BAST2),7.4,L.WZ+.07,4.6,coll,2)
    a=T(43,-33); pier('pier3',tuple(a),tuple(L.BAST3),8.6,L.QZ+.8,5.6,coll,3)
    pavilion('pavilion',(-50.,-55.,L.WZ),.3,coll); tower('towerB',(-55.,13.,L.WZ),.2,3.4,-6,13.5,CREAM,coll=coll,seed=5)
    house('wy',(-64.,-47.,L.WZ),np.pi/2+.10,12,10,[4.2,3.6],[OCHRE],('hip','clay',.42),0,seed=41,coll=coll,awn=[(2.6,3.3,2.8,dict(c1='#e08a34')),(-2.8,3.3,2.8,dict(c1='#2f9f9c'))]); house('wb',(-63.,-14.,L.WZ),np.pi/2-.06,12,9,[4.0,3.6],[BLUE],('hip','clay',.42),1,seed=42,coll=coll,awn=[(2.4,3.2,2.6,dict(c1='#e08a34'))]); house('wo',(-66.,3.,L.WZ),np.pi/2,9,8,[3.8,3.2],[ORANGE],('hip','clay',.42),0,seed=43,coll=coll); house('wp',(-62.,-31.,L.WZ),np.pi/2+.02,14,8,[3.9,3.],[ROSE],('hip','clay',.40),2,seed=44,coll=coll,awn=[(0,3.1,3.0,dict(c1='#7b4a94'))]); house('wc',(-70.,18.,L.WZ+0),np.pi/2-.2,8,8,[3.8,3.4,3.],[CORAL],('hip','clay',.42),0,seed=45,coll=coll)
    tower('towerC',(L.BR0[0]-1.,L.BR0[1]+11.0,29.0),.25,3.3,-8,8.5,('#d8bfa0','#e2c4aa'),coll=coll,seed=8)
    L.BRL=bridge(coll); fountain(coll); posts(coll)
    ST=[((9.,-6.5),0.0,'#d9792f','#efdcae','fruit'),((15.4,-5.6),0.0,'#3f93b5','#e9e1cc','fruit'),((21.8,-5.4),0.0,'#e0a83a','#c65a2e','rug'),((27.6,-6.2),0.05,'#6a4f8c','#8a78a8','fruit'),((10.6,-26.5),2.0,'#c84a35','#e8b98c','fruit'),((39.5,-32.5),3.35,'#3a9a94','#ead9b2','rug'),((32.,-32.),3.35,'#e0882f','#c94f33','fruit'),((25.5,-33.4),3.14,'#b83a4c','#7d3f86','fruit'),((-9.,-4.6),0.,'#6f4a8a','#c9b7cf','fruit'),((3.,-5.0),0.,'#46a19b','#e8dcc0','rug')]
    for i,(p,a,c1,c2,k) in enumerate(ST): stall(f'stall{i}',(*T(*p),L.QZ),TR+a,c1,c2,3.2 if i%3 else 3.8,2.0,i,coll,k)
    stall('stallw1',(-52,-36,L.WZ),np.pi/2,'#d9792f','#efdcae',3.4,2.,31,coll); stall('stallw2',(-53,-22,L.WZ),np.pi/2,'#7b4a94','#b79ac4',3.,2.,32,coll)
def rosette(r):
    V=[(0,-.05,0)]; F=[]; n=48
    for i in range(n): t=i*2*np.pi/n; q=r*(.72+.28*abs(np.cos(t*4))); V.append((q*np.cos(t),0,q*np.sin(t)))
    for i in range(n): F.append((0,1+i,1+(i+1)%n))
    return np.array(V),np.array(F)
