"""Everything that moves: boats, ship, banners, gulls, people."""
import bpy,numpy as np,math,os
from mathutils import Matrix,Vector
import layout as L, mats as MT, town, props, shot
from geo import G
GULLS=[]
def _g():
    r=np.random.default_rng(21)
    for i in range(22):
        if i<9: c=(r.uniform(-40,10),r.uniform(-40,30),r.uniform(16,30))
        elif i<16: c=(r.uniform(-70,40),r.uniform(-170,-90),r.uniform(18,46))
        else: c=(r.uniform(-60,40),r.uniform(90,150),r.uniform(34,52))
        GULLS.append((np.array(c),r.uniform(12,34),r.uniform(5.5,8.)*(1 if r.random()<.5 else -1),r.uniform(0,6.28),r.uniform(.0,1.)))
_g()
def banner_spec():
    out=[]; C=['#5a4fa0','#d8782a','#8a3f86','#2f8f93','#c23f3a','#e0a030']
    for i,q in enumerate(town.REG['flags']): out.append((q[0],q[1],q[2],C[(i*5+q[4])%6],C[(i*5+q[4]+3)%6]))
    for j,(s,d) in enumerate(((-29.,-14.),(-16.4,-16.8),(13.4,-36.2),(44.4,-28.),(31.6,-15.2))): p=L.T(s,d); out.append((p[0],p[1],L.QZ,C[(j*2+1)%6],C[(j*2+4)%6]))
    for j,(x,y) in enumerate(((-46.6,-46.),(-47.6,-3.),(-41.,11.))): out.append((x,y,L.WZ,C[(j*3)%6],C[(j*3+2)%6]))
    return out
NU,NV=9,15
def build(coll):
    B=banner_spec(); g=G('fpoles'); wm=MT.wood('#6b4c35',.9)
    for x,y,z,a,b in B: g.tube([(x,y,z-.2),(x,y,z+4.6)],np.array([.05,.035]),7,wm); g.lathe([(0,4.55),(.07,4.6),(.05,4.7),(.0,4.85)],8,MT.gold(),(x,y,z)); g.tube([(x-.0,y,z+4.35),(x+.62,y+.5,z+4.35)],.018,5,wm)
    g.obj(coll); f=G('banners')
    for x,y,z,a,b in B:
        X=np.zeros((NU,NV,3)); X[...,0]=np.linspace(0,1,NU)[:,None]; X[...,1]=np.linspace(0,1,NV)[None]; X[...,2]=x; f.sheet(X,MT.sail(a,b,a,.45),np.stack(np.meshgrid(np.linspace(0,.8,NU),np.linspace(0,6,NV),indexing='ij'),-1))
    o=f.obj(coll); o['n']=len(B); 
    # gulls: body and wings, rebuilt every frame from a small template
    g=G('gulls'); m=MT.flat('#eee9e0'); m2=MT.flat('#8d9096')
    for i in range(len(GULLS)): V,F=gull(0.); g.add(V,F[:-4],m,smooth=True); g.add(V,F[-4:],m2)
    g.obj(coll)
    try: import people; people.build(coll)
    except ImportError: pass
def gull(ph):
    """one bird about 1.1 m across, nose along +x"""
    V=[];F=[]; k=6; xs=[-.30,-.20,-.05,.10,.20,.27]; rs=[.012,.035,.065,.06,.045,.008]
    for x,r in zip(xs,rs): V+=[(x,r*np.cos(a)*.9,r*np.sin(a)) for a in np.arange(k)*2*np.pi/k]
    for a in range(5): F+=[(a*k+i,a*k+(i+1)%k,(a+1)*k+(i+1)%k,(a+1)*k+i) for i in range(k)]
    n=len(V); V+=[(-.28,.0,.01),(-.42,.09,.0),(-.42,-.09,.0),(-.28,.0,.012)]; F.append((n,n+1,n+2,n+3)); fl=np.sin(ph)
    for s in(1,-1):
        n=len(V); a1=.30+.42*fl; a2=a1-.45-.25*np.cos(ph-.6); y1,z1=.27*np.cos(a1),.27*np.sin(a1); y2,z2=y1+.34*np.cos(a2),z1+.34*np.sin(a2); V+=[(.09,s*.04,.04),(-.08,s*.04,.04),(-.05,s*y1,.04+z1),(.10,s*y1,.04+z1),(-.10,s*y2,.04+z2),(-.04,s*(y2+.02),.04+z2)]; F+=[(n,n+1,n+2,n+3),(n+3,n+2,n+4,n+5)] if s>0 else [(n+3,n+2,n+1,n),(n+5,n+4,n+2,n+3)]
    return np.array(V),F
class Anim:
    def __init__(s,S):
        s.S=S; s.ob=bpy.data.objects; s.B=banner_spec() if town.REG['flags'] else None; s.water=None; s.B=None
        o=s.ob.get('fspec'); s.B=[tuple(q) for q in np.array(S['banners']).reshape(-1,3)] if 'banners' in S else []
        s.pp=None; TL=shot.TL; q=shot.cam((TL-3)*L.FPS)[0]; q2=shot.cam((TL-2.5)*L.FPS)[0]; s.a_=math.atan2(q2[1]-q[1],q2[0]-q[0])
        try:
            import people; s.pp=people.Crowd(S)
        except ImportError: pass
    def float_(s,o,x,y,a,ln,t,W,z0=0.,k=1.):
        d=ln*.32; P=np.array([[x,y],[x+d*math.cos(a),y+d*math.sin(a)],[x-d*math.cos(a),y-d*math.sin(a)],[x-.8*math.sin(a),y+.8*math.cos(a)],[x+.8*math.sin(a),y-.8*math.cos(a)]]); h=W.heights(P[:,0],P[:,1],t) if W else np.zeros(5); ph=x*1.7+y*.9; z=h[0]+.03*math.sin(t*1.1+ph); pit=(h[2]-h[1])/(2*d)+.012*math.sin(t*.9+ph); rol=(h[3]-h[4])/1.6*.6+.035*math.sin(t*1.25+ph*1.3)*k; o.location=(x,y,z+z0); o.rotation_euler=(rol,pit,a)
    def step(s,t,W):
        ob=s.ob; wakes=[]
        for n,x,y,a,ln,sl,fu,cl in props.BOATS:
            o=ob.get('boat_'+n)
            if o is None: continue
            v=.55 if ('far' in n or 'out' in n) else 0.; xx,yy=x+math.cos(a)*v*(t-150),y+math.sin(a)*v*(t-150); s.float_(o,xx,yy,a+.03*math.sin(t*.21+x),ln,t,W)
            if v: wakes.append((xx,yy,a,ln,.5))
        # the boat we ride in: camera sits at the stern; it glides on and moors while we lift off
        o=ob.get('boat_hero')
        if o and not L.HERO: o.hide_render=True; o=None
        if o:
            T0=shot.TL-1.5; p,_,_=shot.cam(min(t,T0)*L.FPS); p2,_,_=shot.cam((min(t,T0)+.5)*L.FPS); a=math.atan2(p2[1]-p[1],p2[0]-p[0]); e=max(t-T0,0.); dist=2.7*3.2*(1-math.exp(-e/3.2))+.22*e; ahead=3.3; d0=np.array([math.cos(a),math.sin(a)]); x,y=p[0]+d0[0]*(ahead+dist),p[1]+d0[1]*(ahead+dist); s.float_(o,x,y,a,6.4,t,W,0.02,.7); wakes.append((x,y,a,6.4,.15+.6*math.exp(-e/2.5)))
        # two flower pots at the top of the back street stood 4 cm above the paving; they settle while their feet are still hidden by the steps
        if not hasattr(s,'low'): s.low=[(q,q.location.z) for q in bpy.data.objects if q.location.z>17.9 and (abs(q.location.x-46.53)+abs(q.location.y-63.09)<.1 or abs(q.location.x-48.38)+abs(q.location.y-61.52)<.1)]
        k_=min(max((t*L.FPS-4700)/55,0),1)
        for q,z0 in s.low: q.location.z=z0-.043*k_*k_*(3-2*k_)
        o=ob.get('ship')
        if o:
            u=t-L.DUR; a=math.radians(143); x,y=48+math.cos(a)*1.35*u,-104.5+math.sin(a)*1.35*u; h=W.heights(np.array([x,x+8*math.cos(a),x-8*math.cos(a)]),np.array([y,y+8*math.sin(a),y-8*math.sin(a)]),t) if W else np.zeros(3); o.location=(x,y,float(h[0])*.5-.2); o.rotation_euler=(.03*math.sin(t*.5)+.03,(h[2]-h[1])/16*.6+.012*math.sin(t*.43),a+math.pi/2); o.scale=(.55,)*3; wakes.append((x,y,a,24.,1.))
        f=ob.get('banners')
        if f and len(s.B):
            U,V=np.meshgrid(np.linspace(0,1,NU),np.linspace(0,1,NV),indexing='ij'); X=[]
            for i,(x,y,z) in enumerate(s.B):
                w=.72; H=2.5*(1-.10*np.abs(U-.5)*2*0); g=.55+.35*math.sin(t*.37+i*1.9)+.2*math.sin(t*.9+i); ph=t*2.3+i*2.1; sw=(V**1.4)*(.16*np.sin(ph-V*4.2+U*1.2)+.07*np.sin(ph*1.7-V*8+U*2))*(.5+g); lift=.28*g*V**2; dx,dy=.78,.62; X.append(np.stack([x+dx*U*w+(-dy)*sw+lift*.9,y+dy*U*w+dx*sw+lift*.5,z+4.33-V*(2.55-.5*(1-np.abs(U-.5)*2)*V**6*-1)+lift*.35],-1).reshape(-1,3))
            f.data.vertices.foreach_set('co',np.vstack(X).astype(np.float32).ravel()); f.data.update()
        g=ob.get('gulls')
        if g:
            X=[]
            for c,r,v,ph,gl in GULLS:
                w=v/r; a=ph+w*t; e=1+.25*math.sin(a*2+gl*5); p=c+np.array([math.cos(a)*r*e,math.sin(a)*r*.75*e,2.2*math.sin(a*1.3+gl*9)]); hd=a+math.copysign(math.pi/2,v); fp=math.sin(t*.35+gl*20)>.1; k=(t*(2.6+gl)*6.28+gl*9) if fp else .9; V,_=gull(k); V=V*1.15; V[:,2]*=(1 if fp else .75); bk=math.copysign(.38,v); V=V@np.array([[1,0,0],[0,math.cos(bk),-math.sin(bk)],[0,math.sin(bk),math.cos(bk)]]).T; V=V@np.array([[math.cos(hd),-math.sin(hd),0],[math.sin(hd),math.cos(hd),0],[0,0,1]]).T+p; X+=[V,V]
            g.data.vertices.foreach_set('co',np.vstack(X).astype(np.float32).ravel()); g.data.update()
        if s.pp: s.pp.step(t)
        return wakes
