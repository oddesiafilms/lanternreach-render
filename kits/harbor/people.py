"""Villagers: CC0 MakeHuman body, simple sewn clothes, small idle movements and an easy walk."""
import numpy as np,bpy,os,math
import layout as L, mats as MT
Z=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mh/body.npz')); NM=list(Z['names']); IX={k:i for i,k in enumerate(NM)}; PAR=Z['parent']; TI=Z['ti'].astype(int); TW=Z['tw']
SKIN=['#c08a66','#a8714d','#d3a27e','#8a5a3e','#b98260']; HAIR=['#2a1c14','#4a2f1c','#1c1512','#6d4a2a','#8a8078']
SHIRT=['#e6dcc4','#d8c8a6','#c9d2cc','#e9e2d2','#cbb48e']; TUNIC=['#3f6a62','#8a4a34','#4a5a7c','#6d6a3a','#9a6a3a','#5a3f5c','#2f6f70','#7a3636']; LEG=['#4a3a2c','#5c4c3a','#3a3a40','#6a5540']; SKIRT=['#8a3a4a','#3f6f86','#7a5a94','#b5683c','#4f7a58','#a8843a','#6a4a3a','#c07a72']
def smooth(X,F,it,keep=None,lam=.6):
    """round off a cloth layer so the body under it does not show"""
    E=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]); E=np.vstack([E,E[:,::-1]]); E=E[E[:,0]!=E[:,1]]; n=np.zeros(len(X)); np.add.at(n,E[:,0],1); n=np.maximum(n,1)[:,None]
    for _ in range(it):
        S_=np.zeros_like(X); np.add.at(S_,E[:,0],X[E[:,1]]); Y=X+lam*(S_/n-X); X=np.where(keep[:,None],X,Y) if keep is not None else Y
    return X
def mesh(kind,rng):
    """rest shape in meters, facing -y; list of (vertices, faces, bones, weights, color)"""
    old=rng.random()<.25; T={'m':Z['mo'] if old else Z['my'],'f':Z['fo'] if old else Z['fy']}[kind]; V=Z['V']+T*1.; J=np.stack([V[j].mean(0) for j in Z['J']]); sc=.1*(.985 if kind=='m' else 1.045)*rng.uniform(.96,1.05); y0=V[Z['f_body']].reshape(-1,3)[:,1].min()
    cv=lambda P:np.stack([P[...,0],-P[...,2],P[...,1]-y0],-1)*sc
    def normals(F):
        n=np.zeros_like(V); a,b,c,d=[V[F[:,i]] for i in range(4)]; fn=np.cross(c-a,d-b); [np.add.at(n,F[:,i],fn) for i in range(4)]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    B,Tt,Sk,Hr=Z['f_body'],Z['f_helper_tights'],Z['f_helper_skirt'],Z['f_helper_hair']; P=[]
    def part(F,col,off=0.,mod=None,N=None,sm=0):
        u=np.unique(F); re=np.full(len(V),-1); re[u]=np.arange(len(u)); X=V[u].copy(); f=re[F]
        if sm: X=smooth(X,f,sm)
        if off: X+=normals(F if N is None else N)[u]*off
        if mod: X=mod(X)
        P.append((cv(X),f,TI[u],TW[u],col))
    c=lambda F:V[F].mean(1); C=c(B); hand=(np.abs(C[:,0])>3.95)&(C[:,1]<4); head=C[:,1]>5.55; sk=SKIN[rng.integers(5)]; part(B[hand|head],('skin',sk)); part(np.vstack([Z['f_helper_l_eye'],Z['f_helper_r_eye']]),('eye','#2a1a12'))
    Ct=c(Tt); torso=(np.abs(Ct[:,0])<1.72)&(Ct[:,1]>.1); up=Ct[:,1]>.55; sh=SHIRT[rng.integers(5)]; arm=up&(np.abs(Ct[:,0])>1.2)
    part(Tt[up],('shirt',sh),.10,None,None,3)
    hb=IX['head']; hd=J[hb]
    def cap(prof,col,n=18,dz=0.):
        """hat turned round the head, tied to the head bone; sizes in decimeters"""
        a=np.arange(n)*2*np.pi/n; X=np.vstack([np.c_[r*np.cos(a)*.93,np.full(n,hd[1]+y),hd[2]+.32+dz+r*np.sin(a)*1.10] for r,y in prof]); f=np.array([(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]); ti=np.zeros((len(X),4),int)+hb; tw=np.zeros((len(X),4)); tw[:,0]=1; P.append((cv(X),f,ti,tw,col))
    def hood(col,r,low,flare,bun=False):
        """headscarf or gathered hair: a shell round the skull, open at the face"""
        n=26; a=np.arange(n)*2*np.pi/n; m=12; R=[]; tp=top+.10
        for i in range(m):
            q=i/(m-1); y=tp-(tp-low)*q**1.15; k=np.sqrt(max(0.,1-max(0.,(y-(tp-1.0))/1.0)**2)); rr=r*max(k,.03)*(1+flare*max(0,(.55-y)/.9)**2); R.append(np.c_[rr*np.cos(a)*.90,np.full(n,hd[1]+y),hd[2]+.36+rr*np.sin(a)*1.12-.10*q])
        X=np.vstack(R); f=[]; by=ey+.40-hd[1]
        for i in range(m-1):
            for j in range(n):
                am=(j+.5)*2*np.pi/n; yy=X[i*n,1]-hd[1]; 
                if abs(am-np.pi/2)<(.98 if yy<by-.5 else .86) and yy<by: continue
                f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
        ti=np.zeros((len(X),4),int)+hb; tw=np.zeros((len(X),4)); tw[:,0]=1; P.append((cv(X),np.array(f),ti,tw,col))
        if bun: t=np.linspace(0,np.pi,7); Y=np.vstack([np.c_[.42*np.sin(u)*np.cos(a),hd[1]+.75+.40*np.cos(u)+0*a,hd[2]-.92+.40*np.sin(u)*np.sin(a)] for u in t]); g=np.array([(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(6) for j in range(n)]); P.append((cv(Y),g,np.zeros((len(Y),4),int)+hb,np.tile([1.,0,0,0],(len(Y),1)),col))
    top=V[Hr].reshape(-1,3)[:,1].max()-hd[1]; hc=c(Hr); ey=V[Z['f_helper_l_eye']].reshape(-1,3)[:,1].mean(); face=(hc[:,2]>hd[2]+.28)&(hc[:,1]<ey+.42)&(np.abs(hc[:,0])<.80); Hr=Hr[~face]
    if kind=='m':
        tu=TUNIC[rng.integers(8)]; part(Tt[~up],('leg',LEG[rng.integers(4)]),.12,None,None,2); part(Tt[torso],('tunic',tu),.36,None,Tt,14); ln=rng.uniform(.34,.56); part(Sk,('tunic',tu),.10,lambda X:np.c_[X[:,0]*1.10,np.where(X[:,1]<1.5,1.5+(X[:,1]-1.5)*ln,X[:,1]),X[:,2]*1.06],None,3); part(Tt[Ct[:,1]<-5.0],('boot','#3a2a1e'),.17,None,Tt,2)
        hc=c(Hr); part(Hr[hc[:,1]>ey-.45],('hair',HAIR[4 if old else rng.integers(4)]),.07); h=rng.random()
        if h<.34: cap([(1.75,top-.72),(1.35,top-.78),(.92,top-.62),(.90,top-.10),(.62,top+.22),(.02,top+.26)],('hat',['#b89a5e','#a8874a','#8a6a42'][rng.integers(3)]))
        elif h<.62: cap([(.98,top-.86),(1.10,top-.62),(1.02,top-.15),(.60,top+.16),(.02,top+.20)],('hat',['#7a3636','#3f5a6a','#5a4a34','#4a5a3a'][rng.integers(4)]),dz=-.06)
    else:
        st=SKIRT[rng.integers(8)]; bd=SKIRT[rng.integers(8)]; part(Tt[~up],('leg','#5a4a3e'),.02); part(Tt[torso&(Ct[:,1]<4.9)],('tunic',bd),.29,None,Tt,7); part(Sk,('skirt',st),.08,lambda X:np.c_[X[:,0]*(1+.16*np.clip((1-X[:,1])/8,0,1)),np.maximum(X[:,1],-8.05),X[:,2]*(1+.16*np.clip((1-X[:,1])/8,0,1))],None,2); part(Tt[Ct[:,1]<-6.5],('boot','#4a3526'),.10,None,Tt)
        if rng.random()<.6: part(Sk[(V[Sk].mean(1)[:,2]>.35)&(np.abs(V[Sk].mean(1)[:,0])<1.15)&(V[Sk].mean(1)[:,1]>-6.2)],('apron',SHIRT[rng.integers(5)]),.30,None,Sk,2)
        h=rng.random()
        if h<.55: hood(('scarf',['#e8e2d4','#c9624a','#d9b25a','#7fa3a8','#e4d3b4'][rng.integers(5)]),1.09,-.28,.16)
        else:
            hood(('hair',HAIR[4 if old else rng.integers(4)]),.985,.02,.05,True)
            if h>.8: cap([(1.85,top-.74),(1.40,top-.80),(.94,top-.64),(.92,top-.12),(.64,top+.20),(.02,top+.24)],('hat','#c2a262'))
    return P,cv(J)
def rot(rx,ry,rz):
    x,y,z=np.radians([rx,ry,rz]); cx,sx,cy,sy,cz,sz=np.cos(x),np.sin(x),np.cos(y),np.sin(y),np.cos(z),np.sin(z); return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def fk(J,pose):
    n=len(J); G=np.zeros((n,3,4)); 
    for i in range(n):
        R=rot(*pose[NM[i]]) if NM[i] in pose else None; p=PAR[i]; A=G[p] if p>=0 else np.eye(3,4)
        if R is None: G[i]=A
        else: G[i,:,:3]=A[:,:3]@R; G[i,:,3]=A[:,:3]@(J[i]-R@J[i])+A[:,3]
    return G
def pose(act,t,ph,k):
    """k: per-person variation 0..1"""
    s=math.sin; b=s(t*1.3+ph); P={}; dn=45
    for q in('2','3','4','5'):
        for j,a in(('1',16),('2',26),('3',18)): P[f'finger{q}-{j}.L']=(0,a*.9,0); P[f'finger{q}-{j}.R']=(0,-a*.9,0)
    P['upperarm01.L']=(2*b,dn,0); P['upperarm01.R']=(2*s(t*1.1+ph),-dn,0); P['lowerarm01.L']=(24,6,0); P['lowerarm01.R']=(24,-6,0); P['spine03']=(1+1.0*b,0,0); P['spine01']=(0,1.2*s(t*.5+ph),4*s(t*.33+ph)); P['neck01']=(2+2*s(t*.41+ph),0,9*s(t*.27+ph*2)); P['head']=(3*s(t*.7+ph),0,8*s(t*.23+ph))
    if act=='talk': g=max(0,s(t*.55+ph*3)); P['upperarm01.R']=(-16*g,-dn+4,0); P['lowerarm01.R']=(26-58*g+7*s(t*3.1+ph)*g,0,0); P['head']=(4*s(t*1.9+ph)*g,0,8*s(t*.31+ph))
    if act=='cross': P['upperarm01.L']=(-14,dn-2,0); P['upperarm01.R']=(-14,-dn+2,0); P['lowerarm01.L']=(-38,0,38); P['lowerarm01.R']=(-34,0,-38)
    if act=='vendor': P['upperarm01.L']=(-22+4*b,dn-8,0); P['upperarm01.R']=(-26-6*s(t*.8+ph),-dn+8,0); P['lowerarm01.L']=(2,0,0); P['lowerarm01.R']=(-6+10*s(t*.8+ph),0,0); P['spine03']=(8+2*b,0,0); P['neck01']=(6,0,14*s(t*.3+ph))
    if act=='carry': P['upperarm01.L']=(-20,dn-10,0); P['lowerarm01.L']=(-26,0,24); P['upperarm01.R']=(-20,-dn+10,0); P['lowerarm01.R']=(-26,0,-24)
    if act in('walk','carryw'):
        w=ph; A=17*(.75+.25*k); sw=s(w); P['upperleg01.L']=(-A*sw,0,0); P['upperleg01.R']=(A*sw,0,0); kn=lambda q:7+28*max(0,s(q))**1.3; P['lowerleg01.L']=(kn(w+2.0+math.pi*0-1.2+math.pi),0,0); P['lowerleg01.R']=(kn(w+2.0-1.2),0,0); P['foot.L']=(-8*s(w+.6),0,0); P['foot.R']=(8*s(w+.6),0,0); P['spine03']=(3,0,4*sw); P['spine01']=(0,0,-6*sw); P['neck01']=(2,0,3*sw); P['head']=(1,0,5*s(t*.4+k*9))
        if act=='walk': P['upperarm01.L']=(17*sw,dn,0); P['upperarm01.R']=(-17*sw,-dn,0); P['lowerarm01.L']=(20-6*sw,0,0); P['lowerarm01.R']=(20+6*sw,0,0)
        else: P['upperarm01.L']=(-20,dn-10,0); P['lowerarm01.L']=(-26,0,24); P['upperarm01.R']=(-20,-dn+10,0); P['lowerarm01.R']=(-26,0,-24)
    return P
def spec():
    """(kind, action, path or point, heading, speed, time at which a walker is halfway)"""
    T=L.T; Q=L.QZ; H=L.TZ; W=L.WZ; o=[]; K={w[0]:k[0] for w,k in zip(L.WALK,L.K) if w[0]}
    def pt(k,a,p,face): f=np.array(face[:2])-np.array(p[:2]); o.append(dict(k=k,a=a,p=tuple(p),h=math.atan2(f[1],f[0])+math.pi/2))
    def grp(c,r,ks,acts,z,ph=0.):
        for i,(k,a) in enumerate(zip(ks,acts)): q=ph+i*2*math.pi/len(ks); pt(k,a,(c[0]+r*math.cos(q),c[1]+r*math.sin(q),z),c)
    def wk(k,A,B,t,v=1.05,a='walk'): o.append(dict(k=k,a=a,A=np.array(A,float),B=np.array(B,float),t=t,v=v))
    grp(T(15.6,-24.5),.55,'mm',('talk','cross'),Q,.6); grp(T(28.4,-24.2),.62,'fmf',('talk','idle','cross'),Q,.3); grp(T(17.2,-13.4),.55,'mf',('idle','talk'),Q,1.9); grp(T(27.8,-13.6),.52,'fm',('talk','cross'),Q,.2); grp(T(8.4,-17.),.6,'mmf',('talk','idle','idle'),Q,.8); grp(T(-20.6,-13.8),.55,'mm',('talk','idle'),Q,.4)
    for s,d,k in((9.4,-4.9,'m'),(15.7,-4.0,'f'),(22.1,-3.8,'m'),(28.,-4.6,'f'),(-8.7,-3.0,'m'),(3.3,-3.4,'f')): pt(k,'vendor',(*T(s,d),Q),T(s,d-5))
    for s,d,k,a in((10.2,-8.2,'f','idle'),(8.3,-8.1,'m','talk'),(16.6,-7.3,'f','carry'),(21.2,-7.2,'m','cross'),(27.,-7.9,'f','idle'),(28.3,-7.8,'f','talk'),(-8.4,-6.3,'f','idle')): pt(k,a,(*T(s,d),Q),T(s,d+4))
    wk('f',(*T(12,-30),Q),(*T(31,-27.5),Q),K['Fountain square']+13,.95,'carryw'); wk('m',(*T(30,-10.5),Q),(*T(8,-11.5),Q),K['Fountain square']+17,1.1); wk('m',(*T(39.6,-21),Q),(*T(31,-30),Q),K['The grand stairs']-2,1.0); wk('f',(*T(-14,-6.6),Q),(*T(5,-7.2),Q),K['Fountain square']-2,1.)
    # terrace: couples strolling, people at the rail and at the tables
    wk('m',(*T(4,4.6),H),(*T(30,3.4),H),K['Terrace']+9,.8); wk('f',(*T(3.2,4.0),H),(*T(29.2,2.8),H),K['Terrace']+9,.8); wk('m',(*T(-26,3.6),H),(*T(-6,4.4),H),K['Arcade']-6,1.); wk('f',(*T(-3,6.4),H),(*T(-30,5.2),H),K['Arcade']+1,.95,'carryw')
    for s,k,a in((-12.3,'m','cross'),(-13.1,'f','talk'),(-38.,'m','idle'),(20.6,'f','idle'),(-50.,'m','cross')): pt(k,a,(*T(s,.95),H),T(s+.5,-9))
    grp(T(-2.8,8.6),.55,'fm',('talk','idle'),H,.5); grp(T(16.2,9.6),.5,'mf',('talk','cross'),H,2.2); grp(T(-24.0,6.4),.6,'mfm',('idle','talk','idle'),H,1.); grp(T(31.6,6.0),.52,'ff',('talk','idle'),H,1.3)
    # behind the arcade and the back street
    grp(T(5.2,18.9),.5,'mf',('talk','idle'),H,.7); wk('f',(*T(-9.6,31.4),H+5.),(*T(4.5,30.8),H+5.),K['Courtyard steps']+5,.8,'carryw'); pt('f','idle',(*T(-11.55,34.9),H+5.04),T(-9,36)); pt('m','cross',(*T(-9.5,35.4),H+5.04),T(-12,34)); pt('m','idle',(*T(-15.2,47.4),H+10),T(-10,44)); pt('f','talk',(*T(-14.4,46.6),H+10),T(-15.5,48))
    # high bridge
    an=math.atan2(*(L.BR1-L.BR0)[::-1]); d=np.array([math.cos(an),math.sin(an)]); n=np.array([-d[1],d[0]]); br=lambda u,w:(*(L.BR0+d*u+n*w),L.BZ); tb=K['The high bridge']
    for u0,u1,w,k,dt in((52,26,2.4,'m',5),(52.7,26.7,1.7,'f',5),(14,36,-2.2,'m',3),(70,48,-.8,'m',10),(70.5,48.5,.0,'f',10),(58,74,2.6,'m',12),(88,64,-2.6,'f',12)): wk(k,br(u0,w),br(u1,w),tb+dt,1.0)
    pt('m','cross',br(21,-3.7),br(21,-9)[:2]); pt('f','idle',br(22.2,-3.7),br(24,-9)[:2]); pt('m','talk',br(44,3.6),br(43,0)[:2])
    # west quay and piers
    grp((-45.6,-33.6),.55,'mm',('talk','cross'),W,.4); grp((-50.,-6.5),.55,'fmf',('talk','idle','idle'),W,.4); pt('m','vendor',(-54.3,-36,W),(-40,-36)); pt('f','idle',(-49.7,-35.4,W),(-60,-36)); pt('m','vendor',(-55.1,-22,W),(-40,-22)); wk('m',(-46.8,-12,W),(-46.,-32,W),K['West quay and pavilion']+12,1.); wk('f',(-51,-18,W),(-49.6,4,W),K['West quay and pavilion']+16,.95,'carryw')
    wk('f',(47,-64,2.2),(40,-78,1.4),K['Coral shallows and beach']+7,.7); wk('m',(48,-63.6,2.3),(41,-77.4,1.5),K['Coral shallows and beach']+7,.7)
    pt('m','idle',(-19.2,-54.2,W),(-10,-50)); pt('f','talk',(-20.0,-54.4,W),(-19,-53)); pt('m','cross',(6.6,-57.6,3.0),(-3,-62)); wk('f',(22.5,-43.,3.02),(11.5,-55.,3.02),K['Harbor mouth']-1,.8); wk('m',(21.9,-43.8,3.02),(10.9,-55.8,3.02),K['Harbor mouth']-1,.8)
    # nobody stands in the lens: drop anyone the camera would pass within a few meters
    import shot; ct=np.arange(0,L.DUR,.5); cp=np.array([shot.cam(t*L.FPS)[0] for t in ct]); cq=np.array([shot.cam(t*L.FPS)[1] for t in ct]); keep=[]
    for q in o:
        if 'p' in q: pp=np.repeat(np.array(q['p'])[None],len(ct),0)
        else: d=q['B']-q['A']; Ln=np.linalg.norm(d); u=np.clip(q['v']*(ct-q['t'])+Ln/2,0,Ln)/Ln; pp=q['A']+d*u[:,None]
        v=pp+[0,0,1.2]-cp; r=np.linalg.norm(v,axis=1); f=cq-cp; f/=np.linalg.norm(f,axis=1,keepdims=True); infr=((v*f).sum(1)/np.maximum(r,1e-6))>.62; m=r[infr].min() if infr.any() else 99; q['near']=float(m); lim=5.6 if L.K[22][0]>0 else 5
        if m>lim or (pp[0][2]>12.5 and pp[0][2]<19 and m>2.2): keep.append(q)
    return keep
class Crowd:
    def __init__(s,S=None):
        s.sp=spec(); s.gz(); s.P=[]; 
        for i,q in enumerate(s.sp): r=np.random.default_rng(500+i*13); P,J=mesh(q['k'],r); s.P.append((P,J,r.uniform(0,6.28),r.random()))
        s.me=bpy.data.objects['crowd'].data if S is not None and 'crowd' in bpy.data.objects else None
    def gz(s):
        """people on natural ground stand on it"""
        import sea; H=np.load(sea.ROOT+'/out/shore.npz')['H']; from scipy.ndimage import map_coordinates; s.H=lambda x,y:float(map_coordinates(H,[[x-sea.X0-.5],[y-sea.Y0-.5]],order=1)[0])
    def where(s,q,t):
        if 'p' in q: return np.array(q['p']),q['h'],q['a'],None
        d=q['B']-q['A']; Ln=np.linalg.norm(d); u=q['v']*(t-q['t'])+Ln/2; c=min(max(u,0),Ln); h=math.atan2(d[1],d[0])+math.pi/2; P=q['A']+d*c/Ln; P[2]=s.H(P[0],P[1]) if q['A'][0]>38 and q['A'][1]<-55 else P[2]; return P,h,(q['a'] if 0<u<Ln else ('carry' if q['a']=='carryw' else 'idle')),c
    def verts(s,t):
        X=[]
        for q,(P,J,ph,k) in zip(s.sp,s.P):
            p,h,a,c=s.where(q,t); wa=a in('walk','carryw'); G=fk(J,pose(a,t,(c/1.32*2*math.pi+ph) if wa else ph,k)); bob=(.022*abs(math.cos(c/1.32*2*math.pi+ph))-.018) if wa else 0.; ca,sa=math.cos(h),math.sin(h)
            for V,F,ti,tw,col in P:
                M=(G[ti]*tw[:,:,None,None]).sum(1); Y=np.einsum('nij,nj->ni',M[:,:,:3],V)+M[:,:,3]; X.append(np.stack([Y[:,0]*ca-Y[:,1]*sa+p[0],Y[:,0]*sa+Y[:,1]*ca+p[1],Y[:,2]+p[2]+bob],-1))
        return np.vstack(X)
    def step(s,t): s.me.vertices.foreach_set('co',s.verts(t).astype(np.float32).ravel()); s.me.update()
def skinmat(c):
    s=MT.N('skin'); b=s.bsdf(s.mix(s.ss(s.noise(s.obj(),6,3),.4,.7,0,.3),c,s.mix(1.,c,(1.15,.9,.82),'MULTIPLY')),.55,None,.35); return s.done(b)
_S={}
def build(coll):
    C=Crowd(); F=[];mi=[];n=0; mats=[];
    def m(col):
        k,c=col
        if (k,c) not in _S: _S[(k,c)]=len(mats); mats.append(skinmat(c) if k=='skin' else MT.flat(c,.35 if k=='eye' else {'hair':.5,'boot':.6,'hat':.95}.get(k,.92)))
        return _S[(k,c)]
    for P,J,ph,k in C.P:
        for V,f,ti,tw,col in P: F.append(f+n); mi.append(np.full(len(f),m(col))); n+=len(V)
    F=np.vstack(F); mi=np.concatenate(mi); me=bpy.data.meshes.new('crowd'); me.vertices.add(n); X=C.verts(0.); me.vertices.foreach_set('co',X.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F[:,::1].astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(len(F),dtype=np.int32)*4); me.polygons.foreach_set('material_index',mi.astype(np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); [me.materials.append(q) for q in mats]; me.update(calc_edges=True); o=bpy.data.objects.new('crowd',me); coll.objects.link(o); print('people',len(C.P),'faces',len(F))
