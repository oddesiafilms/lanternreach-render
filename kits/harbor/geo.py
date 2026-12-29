"""Small mesh kit: collects faces in numpy, then hands one mesh to Blender."""
import bpy, numpy as np
from mathutils import Matrix
from mathutils.geometry import tessellate_polygon
import mats as MT
def rotz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
class G:
    def __init__(s,name): s.name=name; s.mats=[]; s.V=[]; s.nv=0; s.Q=[]; s.R=np.eye(3); s.t=np.zeros(3); s.rng=np.random.default_rng(abs(hash(name))%2**31 if False else sum(map(ord,name))*7919%2**31); s.stack=[]
    def push(s,t=(0,0,0),a=0.,sc=1.): s.stack.append((s.R,s.t)); s.t=s.t+s.R@np.asarray(t,float); s.R=s.R@rotz(a)*sc; return s
    def pop(s): s.R,s.t=s.stack.pop()
    def mi(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def add(s,V,F,m,uv=None,rnd=None,smooth=False):
        """V (n,3); F (k,3|4); uv (k,c,2) or None = flat projection in meters"""
        V=np.asarray(V,float)@s.R.T+s.t; F=np.asarray(F,int)
        if len(F)==0: return
        if F.shape[1]==4: # drop fully collapsed quads
            a=V[F[:,2]]-V[F[:,0]]; b=V[F[:,3]]-V[F[:,1]]; ar=np.linalg.norm(np.cross(a,b),axis=1)
        else: a=V[F[:,1]]-V[F[:,0]]; b=V[F[:,2]]-V[F[:,0]]; ar=np.linalg.norm(np.cross(a,b),axis=1)
        k=ar>1e-7; F=F[k]; nrm=np.cross(a,b)[k]
        if len(F)==0: return
        if uv is None:
            n=nrm/np.linalg.norm(nrm,axis=1,keepdims=True); flat=np.abs(n[:,2])>.75; h=np.stack([-n[:,1],n[:,0]],1); hl=np.linalg.norm(h,axis=1,keepdims=True); h=np.where(hl>1e-6,h/np.maximum(hl,1e-6),[1.,0.])
            P=V[F]; u=np.where(flat[:,None],P[...,0],(P[...,:2]*h[:,None]).sum(-1)); v=np.where(flat[:,None],P[...,1],P[...,2]); uv=np.stack([u,v],-1)
        else: uv=np.asarray(uv,float)[k]
        r=s.rng.random(len(F)) if rnd is None else np.broadcast_to(np.asarray(rnd,float),(len(k),))[k]
        s.V.append(V); s.Q.append((F+s.nv,s.mi(m),uv,r,smooth)); s.nv+=len(V)
    # ---- shapes
    def box(s,x0,x1,y0,y1,z0,z1,m,skip='',rnd=None):
        V=[(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; F=dict(d=(0,3,2,1),u=(4,5,6,7),f=(0,1,5,4),r=(1,2,6,5),b=(2,3,7,6),l=(3,0,4,7)); s.add(V,[f for k,f in F.items() if k not in skip],m,rnd=s.rng.random() if rnd is None else rnd)
    def cbox(s,x0,x1,y0,y1,z0,z1,m,c=.02,rnd=None):
        """box with chamfered top/bottom and vertical edges"""
        def ring(i,z): return [(x0+i+c,y0+i,z),(x1-i-c,y0+i,z),(x1-i,y0+i+c,z),(x1-i,y1-i-c,z),(x1-i-c,y1-i,z),(x0+i+c,y1-i,z),(x0+i,y1-i-c,z),(x0+i,y0+i+c,z)]
        R=[ring(c,z0),ring(0,z0+c),ring(0,z1-c),ring(c,z1)]; V=[p for r in R for p in r]; F=[(a*8+i,a*8+(i+1)%8,a*8+8+(i+1)%8,a*8+8+i) for a in range(3) for i in range(8)]
        r=s.rng.random() if rnd is None else rnd; s.add(V,F,m,rnd=r); s.add(R[3],[(0,1,2,3),(0,3,4,7),(4,5,6,7)],m,rnd=r); s.add(R[0],[(3,2,1,0),(7,4,3,0),(7,6,5,4)],m,rnd=r)
    def poly(s,pts,z,m,holes=(),up=True):
        L=[[(*p,0.) for p in pts]]+[[(*p,0.) for p in h] for h in holes]; T=np.array(tessellate_polygon(L)); P=np.array([p for q in L for p in q]); P[:,2]=z
        n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])[:,2]; T=np.where(((n>0)==up)[:,None],T,T[:,::-1]); s.add(P,T,m,rnd=.5)
    def skirt(s,pts,z0,z1,m,closed=True,uv0=0.,smooth=False,rnd=None):
        """vertical wall along points (counter-clockwise = outward)"""
        P=np.asarray(pts,float); Q=np.vstack([P,P[:1]]) if closed else P; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]+uv0; n=len(Q)
        V=np.vstack([np.c_[Q,np.full(n,z0)],np.c_[Q,np.full(n,z1)]]); F=[(i,i+1,n+i+1,n+i) for i in range(n-1)]; uv=[[(d[i],z0),(d[i+1],z0),(d[i+1],z1),(d[i],z1)] for i in range(n-1)]; s.add(V,F,m,uv,rnd,smooth)
    def molding(s,pts,prof,m,closed=True):
        """profile [(out,z)...] swept round a counter-clockwise outline"""
        P=np.asarray(pts,float); n=len(P); 
        def nr(a,b): d=b-a; d/=max(np.linalg.norm(d),1e-9); return np.array([d[1],-d[0]])
        off=[]
        for i in range(n):
            if closed or 0<i<n-1: a,b=nr(P[i-1],P[i]),nr(P[i],P[(i+1)%n]); o=(a+b); o/=max(.25,1+a@b)
            else: o=nr(P[0],P[1]) if i==0 else nr(P[-2],P[-1])
            off.append(o)
        off=np.array(off); V=np.vstack([np.c_[P+off*q,np.full(n,z)] for q,z in prof]); F=[]
        for a in range(len(prof)-1):
            for i in range(n if closed else n-1): j=(i+1)%n; F.append((a*n+i,a*n+j,(a+1)*n+j,(a+1)*n+i))
        s.add(V,F,m,rnd=.5)
    def lathe(s,prof,n,m,c=(0,0,0),smooth=True,rnd=None,a0=0.,arc=2*np.pi,uvs=None):
        prof=np.asarray(prof,float); full=arc>6.28; k=n if full else n+1; an=a0+np.arange(k)*arc/n; V=np.stack([np.outer(prof[:,0],np.cos(an)),np.outer(prof[:,0],np.sin(an)),np.repeat(prof[:,1:2],k,1)],-1).reshape(-1,3)+np.asarray(c,float)
        F=[];uv=[]; sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))]; rm=max(prof[:,0].max(),1e-3)
        for a in range(len(prof)-1):
            for i in range(n): j=(i+1)%k; F.append((a*k+i,a*k+j,(a+1)*k+j,(a+1)*k+i)); u0,u1=i*arc/n*rm,(i+1)*arc/n*rm; uv.append([(u0,sl[a]),(u1,sl[a]),(u1,sl[a+1]),(u0,sl[a+1])])
        if uvs: uv=np.array(uv); uv[...,0]*=uvs[0]/rm/(2*np.pi); uv[...,1]=uv[...,1]/sl[-1]*uvs[1]
        s.add(V,F,m,uv,rnd,smooth)
    def tube(s,path,r,n,m,smooth=True,rnd=None,cap=False):
        P=np.asarray(path,float); k=len(P); r=np.broadcast_to(r,(k,)); T=np.gradient(P,axis=0); T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9); a=np.array([0,0,1.]) if abs(T[0][2])<.9 else np.array([1.,0,0]); X=np.cross(T,a); X/=np.maximum(np.linalg.norm(X,axis=1,keepdims=True),1e-9); Y=np.cross(T,X); an=np.arange(n)*2*np.pi/n
        V=(P[:,None]+r[:,None,None]*(np.cos(an)[None,:,None]*X[:,None]+np.sin(an)[None,:,None]*Y[:,None])).reshape(-1,3); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; w=2*np.pi*r.max()/n
        F=[(a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i) for a in range(k-1) for i in range(n)]; uv=[[(i*w,L[a]),((i+1)*w,L[a]),((i+1)*w,L[a+1]),(i*w,L[a+1])] for a in range(k-1) for i in range(n)]; s.add(V,F,m,uv,rnd,smooth)
        if cap:
            for q in(0,k-1):
                idx=list(range(q*n,q*n+n)); s.add(np.vstack([V[idx],P[q]]),[((i+1)%n,i,n) if q==0 else (i,(i+1)%n,n) for i in range(n)],m,rnd=rnd)
    def sheet(s,X,m,uv=None,smooth=True,rnd=None):
        """grid of points (a,b,3)"""
        X=np.asarray(X,float); a,b=X.shape[:2]; I=np.arange(a*b).reshape(a,b); F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
        if uv is None: uu=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X[:,b//2],axis=0),axis=1))]; vv=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X[a//2],axis=0),axis=1))]; uv=np.stack(np.meshgrid(uu,vv,indexing='ij'),-1)
        s.add(X.reshape(-1,3),F,m,np.asarray(uv,float).reshape(-1,2)[F],rnd,smooth)
    def many(s,tpl,pos,ang=0.,sc=1.,rnd=None):
        """copies of a template G"""
        pos=np.atleast_2d(np.asarray(pos,float)); k=len(pos); ang=np.broadcast_to(ang,(k,)); sc=np.broadcast_to(np.asarray(sc,float).reshape(-1,1) if np.ndim(sc)<2 else sc,(k,3) if np.ndim(sc)==2 else (k,1)); C,S=np.cos(ang),np.sin(ang)
        TV=np.vstack(tpl.V); W=TV[None]*sc[:,None]; X=np.stack([W[...,0]*C[:,None]-W[...,1]*S[:,None],W[...,0]*S[:,None]+W[...,1]*C[:,None],W[...,2]],-1)+pos[:,None]; X=X.reshape(-1,3)@s.R.T+s.t; n=len(TV)
        off=(np.arange(k)*n)[:,None,None]; base=s.nv
        for F,m,uv,r,sm in tpl.Q:
            ff=(F[None]+off).reshape(-1,F.shape[1])+base; rr=np.tile(r,k) if rnd is None else np.repeat(np.broadcast_to(rnd,(k,)),len(F)); s.Q.append((ff,s.mi(tpl.mats[m]),np.tile(uv,(k,1,1)),rr,sm))
        s.V.append(X); s.nv+=len(X)
    def obj(s,coll=None,loc=(0,0,0),rot=0.,link=True):
        me=bpy.data.meshes.new(s.name); V=np.vstack(s.V); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel())
        lo=[F.ravel() for F,*_ in s.Q]; cn=np.concatenate([np.full(len(F),F.shape[1]) for F,*_ in s.Q]); loops=np.concatenate(lo); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index',loops.astype(np.int32)); me.polygons.add(len(cn)); st=np.r_[0,np.cumsum(cn)[:-1]]; me.polygons.foreach_set('loop_start',st.astype(np.int32))
        me.polygons.foreach_set('material_index',np.concatenate([np.full(len(q[0]),q[1]) for q in s.Q]).astype(np.int32)); me.polygons.foreach_set('use_smooth',np.concatenate([np.full(len(q[0]),q[4]) for q in s.Q]).astype(bool))
        u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.concatenate([q[2].reshape(-1) for q in s.Q]).astype(np.float32)); a=me.attributes.new('rnd','FLOAT','FACE'); a.data.foreach_set('value',np.concatenate([np.broadcast_to(q[3],(len(q[0]),)) for q in s.Q]).astype(np.float32))
        for m in s.mats: me.materials.append(m)
        me.update(calc_edges=True); o=bpy.data.objects.new(s.name,me); o.location=loc; o.rotation_euler=(0,0,rot)
        if link: (coll or bpy.context.scene.collection).objects.link(o)
        return o
    def tris(s): return sum(len(q[0])*(q[0].shape[1]-2) for q in s.Q)
# ---- openings
def outline(cx,z0,w,h,kind='round',g=0.,n=14,gb=0.):
    """left foot, over the top, right foot"""
    a=w/2+g; b=z0-gb; H=h+g
    if kind=='flat': P=[(-a,b),(-a,z0+H),(a,z0+H),(a,b)]
    elif kind=='seg': r=a*.28; t=np.linspace(0,np.pi,n); P=[(-a,b)]+[(-a*np.cos(q),z0+H-r+r*np.sin(q)) for q in t]+[(a,b)]
    elif kind=='ogee':
        sp=z0+h-w*.78; t=np.linspace(0,1,n); top=z0+H+g*.6; L=[]
        for q in t: # bulge then sweep up into a point
            L.append((-a*(np.cos(q*np.pi/2)**.75 if q<1 else 0),sp+(top-sp)*(np.sin(q*np.pi/2)*.80+.20*q**5)))
        P=[(-a,b)]+L+[(-x,z) for x,z in L[-2::-1]]+[(a,b)]
    else: t=np.linspace(0,np.pi,n+6); sp=z0+h-w/2; P=[(-a,b)]+[(-a*np.cos(q),sp+a*np.sin(q)) for q in t]+[(a,b)]
    return np.array([(cx+x,z) for x,z in P])
def wall(g,W,z0,z1,ops,m,depth=.32,tm=None,x0=0.,back=False):
    """wall on local y=0 facing -y, from x0 to x0+W, with real openings"""
    x1=x0+W; pts=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]; holes=[]; feet=[]
    for o in ops:
        P=outline(o['x'],o['z'],o['w'],o['h'],o.get('k','round')); 
        if abs(o['z']-z0)<1e-6: feet.append((P[0][0],P[-1][0],P))
        else: holes.append(P)
    if feet:
        feet.sort(key=lambda f:f[0]); pts=[(x0,z0)]
        for a,b,P in feet: pts+= [tuple(p) for p in P]
        pts+=[(x1,z0),(x1,z1),(x0,z1)]
    L=[[(p[0],p[1],0.) for p in pts]]+[[(p[0],p[1],0.) for p in h] for h in holes]; T=np.array(tessellate_polygon(L)); P=np.array([p for q in L for p in q]); V=np.c_[P[:,0],np.zeros(len(P)),P[:,1]]
    n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])[:,1]; T=np.where((n<0)[:,None],T,T[:,::-1]); g.add(V,T,m,rnd=.5)
    if back: g.add(V+[0,depth,0],T[:,::-1],m,rnd=.5)
    for o in ops:
        P=outline(o['x'],o['z'],o['w'],o['h'],o.get('k','round')); k=len(P); cl=abs(o['z']-z0)>1e-6; Q=np.vstack([P,P[:1]]) if cl else P; k=len(Q); V=np.vstack([np.c_[Q[:,0],np.zeros(k),Q[:,1]],np.c_[Q[:,0],np.full(k,depth),Q[:,1]]]); g.add(V,[(i,k+i,k+i+1,i+1) for i in range(k-1)],o.get('rm',tm or m),rnd=.5)
        fit(g,o,depth,tm,cl)
def ring(g,o,w,y0,y1,m,k=None,gb=None,uv=False,inner=0.):
    """raised band round an opening"""
    k=k or o.get('k','round'); cl=gb is not None; a=outline(o['x'],o['z'],o['w'],o['h'],k,inner,gb=gb or 0.); b=outline(o['x'],o['z'],o['w'],o['h'],k,w,gb=(gb or 0.)+(0 if not cl else 0)); n=len(a)
    f=lambda P,y: np.c_[P[:,0],np.full(n,y),P[:,1]]; V=np.vstack([f(a,y0),f(b,y0),f(b,y1),f(a,y1)]); F=[];U=[]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff((a+b)/2,axis=0),axis=1))]
    for i in range(n-1): F+=[(i,i+1,n+i+1,n+i)]; U+=[[(L[i]/uv,0),(L[i+1]/uv,0),(L[i+1]/uv,1),(L[i]/uv,1)]] if uv else []
    g.add(V,F,m,np.array(U) if uv else None,rnd=.5); g.add(V,[(n+i,n+i+1,2*n+i+1,2*n+i) for i in range(n-1)]+[(3*n+i,3*n+i+1,i+1,i) for i in range(n-1)],m if not uv else o.get('tm',m),rnd=.5)
def voussoirs(g,o,w,y,m,gap=.012,nb=11):
    """separate wedge stones round the arch, slightly uneven"""
    a=outline(o['x'],o['z'],o['w'],o['h'],'round',0.,n=nb*3-6)[1:-1]; b=outline(o['x'],o['z'],o['w'],o['h'],'round',w,n=nb*3-6)[1:-1]; n=len(a); st=(n-1)/nb
    for i in range(nb):
        q=np.linspace(i*st+.05,(i+1)*st-.05,4); ia=lambda P:np.c_[np.interp(q,np.arange(n),P[:,0]),np.interp(q,np.arange(n),P[:,1])]; A,Bb=ia(a),ia(b*1.0); e=g.rng.uniform(0,.02)+(.05 if i==nb//2 else 0); y1=y-e; Bb=Bb if i!=nb//2 else a.mean(0)*0+Bb+(Bb-A)*.22
        V=np.vstack([np.c_[A[:,0],np.full(4,y1),A[:,1]],np.c_[Bb[:,0],np.full(4,y1),Bb[:,1]],np.c_[A[:,0],np.full(4,y+.09),A[:,1]],np.c_[Bb[:,0],np.full(4,y+.09),Bb[:,1]]]); F=[(j,j+1,5+j,4+j) for j in range(3)]+[(4+j,5+j,13+j,12+j) for j in range(3)]+[(8+j,9+j,1+j,j) for j in range(3)]+[(0,4,12,8),(3,11,15,7)]; g.add(V,F,m,rnd=g.rng.random())
WOOD='#6d4a32'
def fit(g,o,d,tm,cl):
    """what sits in the opening"""
    t=o.get('fit','window'); k=o.get('k','round'); x,z,w,h=o['x'],o['z'],o['w'],o['h']; tm=o.get('tm',tm)
    if o.get('trim',.16) and tm:
        if k=='round' and o.get('vous'): voussoirs(g,o,o.get('trim',.3),-.05,tm,nb=o['vous']); 
        else: ring(g,o,o.get('trim',.16),-.06,0.02,tm)
        if cl: sw=w/2+o.get('trim',.16)+.08; g.cbox(x-sw,x+sw,-.16,.05,z-.16,z,tm)
    if t=='none': return
    P=outline(x,z,w,h,k); y=d*.72
    def plate(P,y,m,rnd=None):
        T=np.array(tessellate_polygon([[(p[0],p[1],0.) for p in P]])); V=np.c_[P[:,0],np.full(len(P),y),P[:,1]]; n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])[:,1]; T=np.where((n<0)[:,None],T,T[:,::-1]); g.add(V,T,m,rnd=g.rng.random() if rnd is None else rnd)
    def topz(q): # height of opening at offset q
        i=np.argsort(P[1:-1,0],kind='stable'); return np.interp(q,P[1:-1,0][i],P[1:-1,1][i])
    if t=='window':
        plate(P,y,MT.glass()); fm=MT.paint(o.get('fc','#4a3a2c')); ring(g,dict(o,k=k),0.,y-.06,y,fm,inner=-.07)
        g.box(x-.03,x+.03,y-.05,y,z,topz(x)-.02,fm); n=max(1,int(h/.62)); 
        for i in range(1,n): zz=z+i*h/n; ww=w/2-.02 if zz<z+h-w/2 or k=='flat' else np.sqrt(max(.0004,(w/2)**2-(zz-(z+h-w/2))**2))-.02; g.box(x-ww,x+ww,y-.04,y,zz-.02,zz+.02,fm)
        g.box(x-w/2,x+w/2,y-.07,y,z,z+.07,fm)
    elif t=='lattice':
        plate(P,y+.03,MT.glass()); fm=MT.wood('#5a4030',.5); s=.17
        for sg in(1,-1):
            for c in np.arange(-(w+h),w+h,s*1.414):
                # line u = c + sg*(v)
                v=np.linspace(0,h,40); u=c+sg*v; ok=(np.abs(u)<w/2)&(z+v<topz(np.clip(x+u,x-w/2+1e-3,x+w/2-1e-3)))
                if ok.sum()>1: a,b=np.where(ok)[0][[0,-1]]; p,q=(x+u[a],z+v[a]),(x+u[b],z+v[b]); e=.014; yy=y-.02*(sg>0); g.add([(p[0]-e,yy,p[1]),(p[0]+e,yy,p[1]),(q[0]+e,yy,q[1]),(q[0]-e,yy,q[1])],[(0,1,2,3)],fm)
        ring(g,dict(o),0.,y-.08,y,fm,inner=-.08)
    elif t=='shutters':
        plate(P,y,MT.glass()); fm=MT.paint(o.get('fc','#efe3cd')); g.box(x-.03,x+.03,y-.05,y,z,z+h-.02,fm); 
        for zz in(z+h*.36,z+h*.70): g.box(x-w/2,x+w/2,y-.04,y,zz-.02,zz+.02,fm)
        sm=MT.paint(o.get('sc','#2f7f7c'))
        for sg in(-1,1): sh(g,x+sg*(w/2+w*.27+.04),z,w*.5,h if k=='flat' else h-w*.25,sm,sg*g.rng.uniform(.02,.25))
    elif t=='louver':
        sm=MT.paint(o.get('sc','#2f7f7c')); plate(P,y,sm); 
        for q in np.arange(z+.12,z+h-.05,.085):
            ww=min(w/2,np.sqrt(max(0,(w/2)**2-max(0,q-(z+h-w/2))**2))) if k=='round' else w/2
            for a,b in((-ww+.05,-.03),(.03,ww-.05)):
                if b-a>.06: g.add([(x+a,y-.05,q),(x+b,y-.05,q),(x+b,y-.005,q+.07),(x+a,y-.005,q+.07)],[(0,1,2,3)],sm)
    elif t=='door':
        dm=MT.wood(o.get('dc',WOOD),1.2,'y'); n=max(3,int(w/.24)); e=np.linspace(-w/2,w/2,n+1)
        for a,b in zip(e,e[1:]):
            mid=(a+b)/2; zt=[topz(x+min(max(q,-w/2+.01),w/2-.01)) for q in(a+.004,b-.004)]; g.add([(x+a+.004,y,z),(x+b-.004,y,z),(x+b-.004,y,zt[1]),(x+a+.004,y,zt[0])],[(0,1,2,3)],dm)
        g.box(x-.05,x+.05,y-.06,y,z,topz(x)-.02,dm)
        for zz in(z+h*.18,z+h*.5): g.box(x-w/2+.06,x+w/2-.06,y-.035,y,zz-.05,zz+.05,MT.iron())
        for sg in(-1,1): g.lathe([(0,0),(.05,.0),(.06,.03),(.0,.06)],8,MT.gold(),(x+sg*.14,y-.06,z+1.05))
    elif t=='dark': plate(P,min(d,.9)+1.2,MT.dark())
def sh(g,x,z,w,h,m,open_=.1):
    """one louvered shutter leaf lying against the wall"""
    g.push((x,-.05,0)); y0=-.05
    g.box(-w/2,-w/2+.07,y0,0,z,z+h,m); g.box(w/2-.07,w/2,y0,0,z,z+h,m)
    for q in(z,z+h*.5-.04,z+h-.08): g.box(-w/2,w/2,y0,0,q,q+.08,m)
    q=np.arange(z+.10,z+h-.12,.075)
    for a in q: g.add([(-w/2+.06,y0+.005,a),(w/2-.06,y0+.005,a),(w/2-.06,-.008,a+.065),(-w/2+.06,-.008,a+.065)],[(0,1,2,3)],m)
    g.pop()
# ---- architecture parts
def baluster_tpl(h=.72,n=8):
    g=G('bal'); m=MT.trim(); g.box(-.085,.085,-.085,.085,0,.07,m,'d'); g.lathe([(.06,.07),(.075,.10),(.05,.14),(.095,.27),(.085,.36),(.045,.50),(.05,.60),(.075,.63),(.06,.66)],n,m); g.box(-.085,.085,-.085,.085,.66,h,m,'du'); return g
_B={}
def balustrade(g,path,z,post=3.0,step=.30,h=1.02,ends=True,m=None):
    """path: list of (x,y) or (x,y,z)"""
    m=m or MT.trim(); 
    if 'b' not in _B: _B['b']=baluster_tpl()
    P=[np.array(p if len(p)==3 else (*p,z),float) for p in path]
    for i,(a,b) in enumerate(zip(P,P[1:])):
        L=np.linalg.norm((b-a)[:2]); 
        if L<.05: continue
        d=(b-a)/L; an=np.arctan2(d[1],d[0]); sl=d[2]; k=max(1,int(round(L/post))); 
        def slab(u0,u1,w,z0,z1):
            V=[]
            for u in(u0,u1):
                c=a+d*u; nx=np.array([-d[1],d[0]])*w
                V+=[(c[0]-nx[0],c[1]-nx[1],c[2]+z0),(c[0]+nx[0],c[1]+nx[1],c[2]+z0),(c[0]+nx[0],c[1]+nx[1],c[2]+z1),(c[0]-nx[0],c[1]-nx[1],c[2]+z1)]
            g.add(V,[(0,4,7,3),(3,7,6,2),(2,6,5,1),(1,5,4,0),(0,3,2,1),(4,5,6,7)],m)
        slab(0,L,.16,0,.14); slab(0,L,.13,h-.16,h-.10); slab(0,L,.18,h-.10,h)
        for j in range(k):
            u0,u1=L*j/k+.2,L*(j+1)/k-.2; q=int((u1-u0)/step); 
            if q>0: u=u0+(np.arange(q)+.5)*(u1-u0)/q; pos=a[None]+d[None]*u[:,None]; pos[:,2]+=.14; g.many(_B['b'],pos,an)
        for j in range(0 if (ends or i>0) else 1,k+(1 if i==len(P)-2 and ends else 0)):
            c=a+d*(L*j/k); g.push((c[0],c[1],0),an); g.cbox(-.2,.2,-.2,.2,c[2],c[2]+h+.03,m); g.cbox(-.25,.25,-.25,.25,c[2]+h+.03,c[2]+h+.13,m,.03); g.pop()
def slope(g,p0,e,s,Lw,Ls,kl,kr,kind='clay',pt=.27,rl=.40):
    """barrel tiles on one roof face. p0 eave start, e along eave, s up the slope (unit); hips cut by kl, kr per meter"""
    e=np.asarray(e,float); s=np.asarray(s,float); nrm=np.cross(e,s); nrm=nrm if nrm[2]>0 else -nrm; nu=max(2,int(round(Lw/pt))); nr=max(2,int(np.ceil(Ls/rl))); K=6
    th=np.linspace(0,2*np.pi,K+1)[:-1]; prof=np.where(np.sin(th)>=0,.075*np.sin(th)**.8 if False else .075*np.abs(np.sin(th))**.8,-.035*np.abs(np.sin(th)))
    uu=np.r_[(np.arange(nu)[:,None]+np.arange(K)/K).ravel(),nu]*Lw/nu; hh=np.r_[np.tile(prof,nu),prof[0]]; X=[];rn=[]
    ju=g.rng.uniform(-.012,.012,(nr,nu)); 
    for r in range(nr):
        for v,lift in((r*rl-.03,.055),(min((r+1)*rl,Ls),.012)):
            u=np.clip(uu,max(0,v)*kl,Lw-max(0,v)*kr); jj=np.r_[np.repeat(ju[r],K),ju[r][-1]]; X.append(np.asarray(p0)+u[:,None]*e+(v+jj)[:,None]*s+(hh+lift)[:,None]*nrm)
    X=np.array(X); b=X.shape[1]; I=np.arange(X.shape[0]*b).reshape(-1,b); R=g.rng.random((nr,nu)); m=MT.tiles(kind)
    F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1); rr=np.repeat(np.repeat(R,K,1),2,0)[:-1]; cross=np.dot(np.cross(e,s),nrm)
    F=F.reshape(-1,4); F=F if cross>0 else F[:,::-1]; g.add(X.reshape(-1,3),F,m,rnd=rr.ravel(),smooth=False)
def ridgecap(g,a,b,kind='clay',r=.14):
    a,b=np.asarray(a,float),np.asarray(b,float); L=np.linalg.norm(b-a); n=max(1,int(L/.42)); d=(b-a)/L; x=np.cross(d,[0,0,1.]); x/=max(np.linalg.norm(x),1e-6); up=np.cross(x,d); t=np.linspace(-.25,np.pi+.25,7)
    for i in range(n):
        p=[a+d*(L*i/n-.04),a+d*(L*(i+1)/n)]; rr=[r*1.12,r*.92]; V=[q+x*np.cos(w)*k+up*(np.sin(w)*k-.02) for q,k in zip(p,rr) for w in t]; g.add(V,[(j,j+1,8+j,7+j) for j in range(6)],MT.tiles(kind),rnd=g.rng.random(),smooth=True)
def hiproof(g,x0,x1,y0,y1,z,rise=.42,kind='clay',over=.6,rafters=True,pt=.27,rl=.40):
    X0,X1,Y0,Y1=x0-over,x1+over,y0-over,y1+over; w,d=X1-X0,Y1-Y0; hw=min(w,d)/2; H=hw*rise; sl=np.hypot(1,rise); m=MT.wood('#5f4331',1.3)
    f=lambda e,s:(np.array([*e,0.]),np.array([s[0]/sl,s[1]/sl,rise/sl])); k=1/sl
    for p0,e,s,L in(((X0,Y0,z),(1,0),(0,1),w),((X1,Y0,z),(0,1),(-1,0),d),((X1,Y1,z),(-1,0),(0,-1),w),((X0,Y1,z),(0,-1),(1,0),d)): ee,ss=f(e,s); slope(g,p0,ee,ss,L,hw*sl,k,k,kind,pt,rl)
    if w>=d: r0,r1=(X0+hw,Y0+hw,z+H),(X1-hw,Y0+hw,z+H)
    else: r0,r1=(X0+hw,Y0+hw,z+H),(X0+hw,Y1-hw,z+H)
    up=np.array([0,0,.06])
    if abs(w-d)>.3: ridgecap(g,np.array(r0)+up,np.array(r1)+up,kind)
    C=[(X0,Y0,z),(X1,Y0,z),(X1,Y1,z),(X0,Y1,z)]; E=[r0,r1,r1,r0] if w>=d else [r0,r0,r1,r1]
    for c,e in zip(C,E): ridgecap(g,np.array(c)+up,np.array(e)+up,kind)
    # soffit and rafter tails
    g.box(X0+.04,X1-.04,Y0+.04,Y1-.04,z-.10,z-.02,m,'u')
    if rafters:
        for a in np.arange(X0+.3,X1-.2,.62):
            for ya,yb in((Y0+.08,y0+.02),(y1-.02,Y1-.08)): g.box(a-.06,a+.06,ya,yb,z-.26,z-.09,m)
        for a in np.arange(Y0+.3,Y1-.2,.62):
            for xa,xb in((X0+.08,x0+.02),(x1-.02,X1-.08)): g.box(xa,xb,a-.06,a+.06,z-.26,z-.09,m)
    return z+H
def cornice(g,x0,x1,y0,y1,z,m,s=1.):
    R=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; g.molding(R,[(0,z-.42*s),(.05*s,z-.40*s),(.05*s,z-.30*s),(.12*s,z-.26*s),(.14*s,z-.16*s),(.24*s,z-.10*s),(.26*s,z),(0,z+.01)],m)
def band(g,x0,x1,y0,y1,z,m,h=.22,o=.07): g.molding([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],[(0,z-h/2),(o,z-h/2+.03),(o,z+h/2-.05),(o*.5,z+h/2),(0,z+h/2)],m)
def quoins(g,x0,x1,y0,y1,z0,z1,m,h=.42):
    n=int((z1-z0)/h)
    for i in range(n):
        a,b=z0+i*h,z0+(i+1)*h-.015; L,S=(.62,.36) if i%2 else (.36,.62); o=.045
        for sx,x in((-1,x0),(1,x1)):
            for sy,y in((-1,y0),(1,y1)): xa,xb=sorted((x+sx*o,x-sx*L)); ya,yb=sorted((y+sy*o,y-sy*S)); g.cbox(xa,xb,ya,yb,a,b,m,.015)
def balcony(g,x,z,w,m,out=.95,iron=False):
    g.push((x,0,0)); g.cbox(-w/2,w/2,-out,.05,z-.16,z,m,.03); 
    for q in np.linspace(-w/2+.25,w/2-.25,max(2,int(w/1.0))):
        V=[(q-.09,0,z-.75),(q+.09,0,z-.75),(q-.09,0,z-.16),(q+.09,0,z-.16),(q-.09,-out*.8,z-.16),(q+.09,-out*.8,z-.16),(q-.09,-out*.35,z-.42),(q+.09,-out*.35,z-.42)]; g.add(V,[(0,1,7,6),(6,7,5,4),(0,6,4,2),(1,3,5,7)],m)
    p=[(-w/2+.12,0),(-w/2+.12,-out+.12),(w/2-.12,-out+.12),(w/2-.12,0)]
    if iron:
        im=MT.iron(); 
        for a,b in zip(p,p[1:]):
            a,b=np.array(a),np.array(b); L=np.linalg.norm(b-a); n=int(L/.13)
            for zz in(.08,.92): g.tube([(*a,z+zz),(*b,z+zz)],.018,5,im)
            for i in range(n+1): c=a+(b-a)*i/n; g.tube([(*c,z),(*c,z+.92)],.009,4,im)
    else: balustrade(g,p,z,post=9,step=.24,h=.92)
    g.pop()
def awning(g,x,z,w,out=1.5,drop=.55,c1='#d9702f',c2=None,poles=False,stripe=.36):
    m=MT.cloth(c1,c2,stripe); n=max(8,int(w/.18)); U=np.linspace(-w/2,w/2,n+1); V=np.linspace(0,1,7); X=np.array([[(x+u,-.04-out*v,z-drop*v-.10*np.sin(np.pi*v)*(1+.25*np.sin(u*3.1))) for v in V] for u in U]); g.sheet(X,m,np.array([[(u+w/2,v*out) for v in V] for u in U]))
    val=np.array([[(x+u,-.04-out-.015*k,z-drop-.27*k*(.72+.28*abs(np.sin((u+w/2)/stripe/2*np.pi)))) for k in(0,.5,1)] for u in U]); g.sheet(val,m,np.array([[(u+w/2,k) for k in(0,.5,1)] for u in U]))
    wm=MT.wood('#6b4c35',.8); g.tube([(x-w/2,-.04-out,z-drop+.01),(x+w/2,-.04-out,z-drop+.01)],.025,6,wm)
    for sg in(-1,1): 
        if poles: g.tube([(x+sg*(w/2-.05),-.04-out,-0.0),(x+sg*(w/2-.05),-.04-out,z-drop+.02)],.04,6,wm)
        else: g.tube([(x+sg*(w/2-.05),0,z-drop-.45),(x+sg*(w/2-.05),-.04-out,z-drop)],.02,5,MT.iron())
def side(g,x0,x1,y0,y1,i):
    """frame for wall i (0 front,1 right,2 back,3 left); returns width"""
    if i==0: g.push((x0,y0,0),0); return x1-x0
    if i==1: g.push((x1,y0,0),np.pi/2); return y1-y0
    if i==2: g.push((x1,y1,0),np.pi); return x1-x0
    g.push((x0,y1,0),-np.pi/2); return y1-y0
