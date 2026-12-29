"""Cliffs and sea arches: solid shapes cut into fractured blocks, then turned into meshes (numpy only). Writes npz."""
import numpy as np, sys, time
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
import layout as L
def vnoise(P,scale,seed,oct=3):
    """smooth value noise, about -1..1"""
    r=np.zeros(len(P),np.float32); amp=1.;tot=0
    for o in range(oct):
        rng=np.random.default_rng(seed+o*17); G=rng.random((32,32,32),dtype=np.float32)*2-1
        q=P/scale*(2**o)+o*7.3; i=np.floor(q).astype(np.int32); f=(q-i).astype(np.float32); f=f*f*(3-2*f); i&=31; j=(i+1)&31
        a=G[i[:,0],i[:,1],i[:,2]]*(1-f[:,0])+G[j[:,0],i[:,1],i[:,2]]*f[:,0]; b=G[i[:,0],j[:,1],i[:,2]]*(1-f[:,0])+G[j[:,0],j[:,1],i[:,2]]*f[:,0]
        c=G[i[:,0],i[:,1],j[:,2]]*(1-f[:,0])+G[j[:,0],i[:,1],j[:,2]]*f[:,0]; d=G[i[:,0],j[:,1],j[:,2]]*(1-f[:,0])+G[j[:,0],j[:,1],j[:,2]]*f[:,0]
        r+=amp*((a*(1-f[:,1])+b*f[:,1])*(1-f[:,2])+(c*(1-f[:,1])+d*f[:,1])*f[:,2]); tot+=amp; amp*=.5
    return r/tot*1.6
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def ridge(X,Y,Z,pts,base=-14.):
    """thick wall following points (x,y,radius,top)"""
    d=None
    for (x0,y0,r0,h0),(x1,y1,r1,h1) in zip(pts,pts[1:]):
        vx,vy=x1-x0,y1-y0; t=np.clip(((X-x0)*vx+(Y-y0)*vy)/(vx*vx+vy*vy),0,1)
        r=r0+(r1-r0)*t; h=h0+(h1-h0)*t
        q=np.sqrt((X-x0-vx*t)**2+(Y-y0-vy*t)**2)
        lean=1+.16*np.clip((h-Z)/h.clip(5),0,1.3)**1.5       # wider at the foot
        dh=(q-r*lean)*.93; dv=Z-h
        k=5.; e=np.sqrt(np.clip(dh+k,0,None)**2+np.clip(dv+k,0,None)**2)-k; e=np.minimum(e,np.maximum(dh,dv)) if False else np.where((dh>-k)&(dv>-k),e,np.maximum(dh,dv))
        d=e if d is None else smin(d,e,6.)
    return d
def blob(X,Y,Z,x,y,z,rx,ry,rz):
    q=np.sqrt(((X-x)/rx)**2+((Y-y)/ry)**2+((Z-z)/rz)**2); return (q-1)*min(rx,ry,rz)
def tunnel(X,Y,Z,c,azd,a,h,foot=-3.,flare=.0,p=2.3):
    ux,uy=np.cos(np.radians(azd)),-np.sin(np.radians(azd))     # across the opening
    s=(X-c[0])*ux+(Y-c[1])*uy; w=(X-c[0])*uy*-1+(Y-c[1])*ux
    a2=a*(1+flare*np.abs(w)/20.); zz=np.clip((Z-foot)/(h-foot),0,None)
    q=(np.abs(s/a2)**p+zz**p)**(1/p); return (1-q)*min(a,h)*.9 # positive inside
def fracture(P,seed,size,amp,vert=1.35,crack=.12,crackd=.5):
    rng=np.random.default_rng(seed); lo=P.min(0)-size*2; hi=P.max(0)+size*2
    S=np.array([size,size,size*vert]); n=np.ceil((hi-lo)/S).astype(int)
    g=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3).astype(np.float32)
    g[:,0]+=.5*(g[:,2].astype(int)%2); c=lo+(g+.5+rng.uniform(-.42,.42,g.shape))*S
    off=rng.uniform(-1,1,len(c))*amp; tilt=rng.normal(0,.13,(len(c),3))
    tree=cKDTree(c/S); dd,ii=tree.query(P/S,k=2,workers=-1)
    e=(dd[:,1]-dd[:,0])                                         # 0 on a joint
    r=off[ii[:,0]]+((P-c[ii[:,0]])*tilt[ii[:,0]]).sum(1)
    return (r-crackd*amp*np.exp(-(e/crack)**2)).astype(np.float32)
def blocky(P,field,seed,size,vert=1.5,jit=.9,dip=(.10,-.06),off=0.):
    """rock as a pile of flat-faced cells: a cell is solid if its middle lies inside the coarser shape"""
    rng=np.random.default_rng(seed); ca,sa=np.cos(seed*1.7),np.sin(seed*1.7); Rm=np.array([[1,0,dip[0]],[0,1,dip[1]],[-dip[0],-dip[1],1]])@np.array([[ca,-sa,0],[sa,ca,0],[0,0,1.]]); S=np.array([size,size,size*vert]); Q=(P@Rm.T)/S; lo=np.floor(Q.min(0))-2; hi=np.ceil(Q.max(0))+2; n=(hi-lo).astype(int)
    g=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3).astype(np.float32); sh=rng.uniform(0,1,(n[2],2)); g[:,:2]+=sh[g[:,2].astype(int)]        # beds are offset from each other
    c=lo+g+rng.uniform(.5-jit*.5,.5+jit*.5,g.shape)*np.array([1,1,.75])+np.array([0,0,.12]); W=(c*S)@np.linalg.inv(Rm).T; d=field(W)+rng.normal(0,off,len(W)); near=np.abs(d)<size*4; c,d=c[near],d[near]
    a,o=cKDTree(c[d<0]),cKDTree(c[d>=0]); da,_=a.query(Q,k=1,p=np.inf,workers=-1); db,_=o.query(Q,k=1,p=np.inf,workers=-1); return ((da-db)*.5*size).astype(np.float32)
def build(name,fn,box,h,seed,fr=((8.,.75),(3.2,.6),(1.3,.5)),lump=2.2):
    from scipy.ndimage import map_coordinates
    t=time.time(); x0,x1,y0,y1,z0,z1=box; org=np.array([x0,y0,z0])
    xs,ys,zs=[np.arange(a,b,h,dtype=np.float32) for a,b in((x0,x1),(y0,y1),(z0,z1))]
    D=np.empty((len(xs),len(ys),len(zs)),np.float32)
    for i in range(0,len(xs),32):
        X,Y,Z=np.meshgrid(xs[i:i+32],ys,zs,indexing='ij'); D[i:i+32]=fn(X,Y,Z)
    m=np.abs(D)<9; idx=np.argwhere(m); P=np.stack([xs[idx[:,0]],ys[idx[:,1]],zs[idx[:,2]]],1); D[m]+=lump*vnoise(P,19.,seed,2)
    for k,(size,w) in enumerate(fr):
        F0=D.copy(); samp=lambda W:map_coordinates(F0,((W-org)/h).T,order=1,mode='nearest'); m=np.abs(D)<size*.95+1.5; idx=np.argwhere(m); P=np.stack([xs[idx[:,0]],ys[idx[:,1]],zs[idx[:,2]]],1)
        Wp=P+np.stack([vnoise(P,size*1.6,seed+31+k,1),vnoise(P,size*1.6,seed+41+k,1),vnoise(P,size*2,seed+51+k,1)],1)*size*.05
        r=blocky(Wp,samp,seed+100+k,size,[1.5,1.25,1.05][min(k,2)],.92,(.10,-.06) if k<2 else (.25,.1),size*.16); v=D[m]*(1-w)+r*w
        q=vnoise(P,30.,seed+61+k,1); w2=np.clip(.9+q*.4,.45,1) if k else 1.; D[m]=D[m]*(1-w2)+v*w2
    m=np.abs(D)<1.5; idx=np.argwhere(m); P=np.stack([xs[idx[:,0]],ys[idx[:,1]],zs[idx[:,2]]],1); D[m]+=.10*vnoise(P,1.6,seed+9,2)
    D[:,:,0]=5
    V,F,_,_=marching_cubes(D,0.); V=V*h+org
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n,lab=connected_components(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(len(V),len(V))),directed=False)
    big=np.bincount(lab)>len(V)*.02; keep=big[lab[F[:,0]]]; F=F[keep]; used=np.unique(F); re=np.full(len(V),-1); re[used]=np.arange(len(used)); V=V[used];F=re[F]
    np.savez(f'out/rock_{name}.npz',v=V.astype(np.float32),f=F.astype(np.int32)); print(name,D.shape,len(V),len(F),'%.0fs'%(time.time()-t),flush=True)
def entrance(X,Y,Z):
    d=ridge(X,Y,Z,[(-78,-112,8,17),(-60,-116,14,33),(-36,-119,14,42),(-12,-119,13,45),(11,-118,13.5,41),(22,-116,9.5,27)])
    d=smin(d,blob(X,Y,Z,-44,-103,0,12,10,12),5); d=smin(d,blob(X,Y,Z,14,-105,0,8,7,8),4); d=smin(d,blob(X,Y,Z,33,-112,-1.5,8,6,6),4); d=smin(d,blob(X,Y,Z,-42,-134,0,11,9,10),4); d=smin(d,blob(X,Y,Z,14,-134,-1,10,8,9),4)
    d=np.maximum(d,tunnel(X,Y,Z,(-15,-118),0,19.5,28.,-4,.10)); return np.maximum(d,tunnel(X,Y,Z,(-66,-114),0,5.5,9,-3,.1))
def west(X,Y,Z):
    d=ridge(X,Y,Z,[(-92,-70,9,14),(-96,-38,15,27),(-93,0,17,33),(-86,40,16,35),(-72,74,15,36),(-46,91,12.5,37),(-22,101,14,33),(-10,111,12,29.4)])
    d=smin(d,blob(X,Y,Z,-74,62,0,10,10,12),5); d=smin(d,blob(X,Y,Z,-16,92,0,11,9,12),5); d=smin(d,blob(X,Y,Z,-104,-55,-2,13,12,13),4)
    d=np.maximum(d,tunnel(X,Y,Z,(-46,91),-17,15.5,25,-4,.10)); d=np.maximum(d,tunnel(X,Y,Z,(-98,-20),78,6,12,-3,.1))
    return d
def great(X,Y,Z):
    d=ridge(X,Y,Z,[(108,140,17,62),(118,116,24,84),(134,84,24,78),(142,44,22,60),(140,4,18,40),(128,-30,14,24)])
    d=smin(d,ridge(X,Y,Z,[(110,146,14,58),(108,170,18,70),(128,184,16,52)]),8)
    d=smin(d,ridge(X,Y,Z,[(76,134,9,25.5),(98,141,12,27)]),5)
    return np.maximum(d,tunnel(X,Y,Z,(114,112),42,15,45,6,.10,2.1))
def coast(X,Y,Z):      # distant headlands seen through the arches
    d=ridge(X,Y,Z,[(20,262,22,40),(48,285,30,58)]); d=smin(d,ridge(X,Y,Z,[(48,285,30,58),(95,290,36,80),(170,260,40,90),(230,190,40,70)]),12)
    return d
def isle(X,Y,Z):      # low headland far out, seen through the north-west arch
    return smin(ridge(X,Y,Z,[(-60,0,20,16),(-15,6,26,34),(30,0,24,26),(70,-8,14,9)]),ridge(X,Y,Z,[(-15,6,26,34),(0,40,20,20)]),8)
def stack(X,Y,Z): return ridge(X,Y,Z,[(0,0,6.5,15),(3,2,5,17)])
def stack2(X,Y,Z): return ridge(X,Y,Z,[(-4,0,5,8),(6,1,4,6)])
J=dict(entrance=(entrance,(-94,82,-150,-84,-7,50),.4,1,((7.0,.45),(2.6,.35)),2.6),
 west=(west,(-128,14,-92,136,-7,44),.55,2,((8.,.45),(3.,.35)),2.8),
 great=(great,(54,176,-54,210,-3,98),.8,3,((13.,.45),(4.6,.35)),3.6),
 coast=(coast,(-20,290,150,350,-5,102),1.6,4,((20.,.4),),5.),
 isle=(isle,(-100,100,-50,80,-5,44),1.1,7,((14.,.45),(5.,.35)),4.),
 stack=(stack,(-14,18,-14,16,-5,22),.35,5,((5.,.5),(2.2,.4)),1.2))
def anchors(name,space,seed=0,step=1.2,zmin=-1.5):
    """even points on the plain shape with outward directions, for placing scanned rock on it"""
    fn,box,*_=J[name]; x0,x1,y0,y1,z0,z1=box; xs,ys,zs=[np.arange(a,b,step,dtype=np.float32) for a,b in((x0-4,x1+4),(y0-4,y1+4),(z0,z1+6))]; X,Y,Z=np.meshgrid(xs,ys,zs,indexing='ij'); D=fn(X,Y,Z); V,F,N_,_=marching_cubes(D,0.); V=V*step+[x0-4,y0-4,z0]
    e=.6; g=np.stack([fn(V[:,0]+e*a,V[:,1]+e*b,V[:,2]+e*c)-fn(V[:,0]-e*a,V[:,1]-e*b,V[:,2]-e*c) for a,b,c in((1,0,0),(0,1,0),(0,0,1))],1); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); rng=np.random.default_rng(seed); o=rng.permutation(len(V)); k=V[o,2]>zmin; o=o[k]; tree=cKDTree(V); dead=np.zeros(len(V),bool); out=[]
    for i in o:
        if dead[i]: continue
        out.append(i); dead[tree.query_ball_point(V[i],space)]=True
    return V[out],g[out]
if __name__=='__main__':
    for n in (sys.argv[1:] or J): f,b,h,s,fr,l=J[n]; build(n,f,b,h,s,fr,l)
