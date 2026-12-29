"""Trees, palms, flame trees, bougainvillea, ivy, shrubs: real little leaves, no see-through cards."""
import numpy as np, bpy
from mathutils import Matrix
import mats as MT, layout as L
from geo import G
def leaves(g,P,N,size,m,rnd,asp=.5,fold=.25,rng=None):
    """one bent leaf (2 quads) at each point"""
    k=len(P); N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6); a=rng.normal(size=(k,3)); X=np.cross(N,a); X/=np.maximum(np.linalg.norm(X,axis=1,keepdims=True),1e-6); Y=np.cross(N,X); s=np.broadcast_to(size,(k,))[:,None]; w=s*asp
    V=np.stack([P,P+X*s*.45-Y*w*.5+N*s*fold*.3,P+X*s,P+X*s*.45+Y*w*.5+N*s*fold*.3],1); F=(np.arange(k)[:,None]*4+np.array([[0,1,2,3]])); g.add(V.reshape(-1,3),F,m,np.tile([[0,0],[1,0],[1,1],[0,1]],(k,1,1)),rnd,False)
def inst(name,me,coll,p,rot=0.,sc=1.,tilt=None,flip=False):
    o=bpy.data.objects.new(name,me); coll.objects.link(o); o.location=p; o.rotation_euler=(tilt[0],tilt[1],rot) if tilt is not None else (0,0,rot); o.scale=(sc,)*3 if np.ndim(sc)==0 else sc; return o
def branch(g,p0,d,Ln,r,rng,depth,tips,m,spread=.6,up=.15,k=5):
    P=[np.array(p0,float)]; d=np.array(d,float); d/=np.linalg.norm(d)
    for i in range(k): d=d+rng.normal(0,.13,3)+np.array([0,0,up*.25]); d/=np.linalg.norm(d); P.append(P[-1]+d*Ln/k)
    g.tube(P,np.linspace(r,r*.55,k+1),7 if depth>1 else 5,m)
    if depth==0: tips.append((P[-1],d)); tips.append((P[-2],d)); return
    n=rng.integers(2,4) if depth<3 else rng.integers(3,5)
    for i in range(n):
        a=rng.uniform(0,6.28); s=np.array([np.cos(a),np.sin(a),0]); e=d*(1-spread*.5)+s*spread*rng.uniform(.7,1.2); branch(g,P[-1] if i else P[-1],e,Ln*rng.uniform(.62,.85),r*.6,rng,depth-1,tips,m,spread,up,4)
def tree(kind,seed,h=8.):
    """broadleaf (rounded) or flame tree (wide flat umbrella)"""
    rng=np.random.default_rng(seed); g=G(f'{kind}{seed}'); tips=[]; bm=MT.bark('tree'); fl=kind=='flame'
    branch(g,(0,0,-.6),(rng.normal(0,.12),rng.normal(0,.12),1),h*(.34 if fl else .38),h*.035,rng,4,tips,bm,.95 if fl else .72,.05 if fl else .22)
    C=np.array([t[0] for t in tips]); 
    if fl: zt=np.percentile(C[:,2],85); C[:,2]=C[:,2]*.45+zt*.55+rng.normal(0,.22,len(C))-.02*(C[:,0]**2+C[:,1]**2)*.6
    c0=C.mean(0); per=int(15000/len(C)); cr=h*(.095 if fl else .115)
    for c in C:
        q=rng.normal(size=(per,3)); q/=np.linalg.norm(q,axis=1,keepdims=True); rad=cr*rng.uniform(.55,1.25); P=c+q*rad*rng.uniform(.35,1.,(per,1))**.5*np.array([1.25,1.25,.5 if fl else .8]); out=(P-c0); n=q*.6+out/np.linalg.norm(out,axis=1,keepdims=True)*.5+np.array([0,0,.55])+rng.normal(0,.35,(per,3)); tone=np.clip(.45+.35*q[:,2]+rng.normal(0,.16,per)+rng.normal(0,.10),0,1)
        if fl: top=(q[:,2]+rng.normal(0,.35,per))>-.15; leaves(g,P[top],n[top],rng.uniform(.17,.27,top.sum())*h/8*1.05,MT.leaf('red',.35),tone[top],.72,.3,rng); leaves(g,P[~top],n[~top],.24*h/8,MT.leaf('green'),tone[~top],.45,.3,rng)
        else: leaves(g,P,n,rng.uniform(.16,.27,per)*h/8*1.1,MT.leaf('green'),tone,.55,.3,rng)
    o=g.obj(link=False); return o.data
def palm(seed,h=6.5):
    rng=np.random.default_rng(seed); g=G(f'palm{seed}'); k=16; t=np.linspace(0,1,k); lean=rng.uniform(.3,1.2); a=rng.uniform(0,6.28); P=np.c_[np.cos(a)*lean*t**2,np.sin(a)*lean*t**2,h*t-.3]; g.tube(P,.17-.05*t+.05*np.exp(-t*12)+.012*(np.arange(k)%2),10,MT.bark('palm')); top=P[-1]; m=MT.leaf('palm',.4); n=30
    g.lathe([(0,-.35),(.16,-.3),(.21,-.05),(.14,.2),(0,.3)],8,MT.bark('palm'),tuple(top))
    for i in range(n):
        az=i*2.39996+rng.normal(0,.15); el=np.radians(np.interp(i/n,[0,1],[78,-32])+rng.normal(0,6)); Lf=rng.uniform(2.3,3.0)*(.8 if i<5 else 1.); q=np.linspace(0,1,20); drop=1.05*q**2*Lf*.5*(1.1 if i>4 else .5); hx=np.cos(el)*Lf*q; hz=np.sin(el)*Lf*q-drop; dx,dy=np.cos(az),np.sin(az); R=np.c_[top[0]+dx*hx,top[1]+dy*hx,top[2]+hz+.1]; g.tube(R,np.linspace(.028,.006,20),4,MT.flat('#8a8a45')); T=np.gradient(R,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); S=np.cross(T,[0,0,1.]); S/=np.maximum(np.linalg.norm(S,axis=1,keepdims=True),1e-6); U=np.cross(S,T); V=[];F=[];r=[]; tone=np.clip(.55-.012*i+rng.normal(0,.1),0,1)
        for u in np.linspace(.12,.99,40):
            j=u*19; a0=int(min(j,18)); w=j-a0; f=lambda A:A[a0]*(1-w)+A[a0+1]*w; b,tt,ss,uu=f(R),f(T),f(S),f(U); ln=.78*np.sin(np.pi*(u*.86+.12))**.7
            for sg in(-1,1): d=ss*sg*.86+tt*.55+uu*(.28-.1*u)+rng.normal(0,.05,3); d/=np.linalg.norm(d); e=b+d*ln; e2=b+d*ln*.5; w_=np.cross(d,uu); w_/=np.linalg.norm(w_); wd=.026; k0=len(V); V+=[b-w_*wd*.5,b+w_*wd*.5,e2+w_*wd-uu*.02,e2-w_*wd-uu*.02,e-np.array([0,0,.20*ln])]; F+=[(k0,k0+1,k0+2,k0+3)]; F+=[(k0+3,k0+2,k0+4,k0+4)]; r+=[tone+rng.normal(0,.05)]*2
        g.add(V,[f for f in F],m,np.zeros((len(F),4,2)),np.clip(r,0,1))
    return g.obj(link=False).data
def clump(name,kind,n,size,shape,seed,flower=None,ff=0.,asp=.6,trans=.4):
    """loose heap of leaves (and flowers)"""
    rng=np.random.default_rng(seed); g=G(name); q=rng.normal(size=(n,3)); q/=np.linalg.norm(q,axis=1,keepdims=True); P=q*rng.uniform(.25,1.,(n,1))**.45*np.array(shape); bl=rng.normal(size=(9,3))*np.array(shape)*.55; P+=bl[rng.integers(9,size=n)]*.7; nn=q+np.array([0,0,.5])+rng.normal(0,.4,(n,3)); f=rng.random(n)<ff; tone=np.clip(.45+.3*q[:,2]+rng.normal(0,.18,n),0,1); s=rng.uniform(.7,1.3,n)*size
    if (~f).any(): leaves(g,P[~f],nn[~f],s[~f],MT.leaf(kind,trans),tone[~f],asp,.3,rng)
    if f.any(): leaves(g,P[f]*1.06,nn[f],s[f]*1.05,MT.leaf(flower,.4),tone[f],.85,.4,rng)
    return g.obj(link=False).data
def strand(name,seed,length=2.4,kind='ivy',flower=None,ff=0.,w=.35):
    """hanging curtain of vines, origin at the top"""
    rng=np.random.default_rng(seed); g=G(name); 
    if w>.6: # a bushy head so the curtain grows out of something
        n=520; q=rng.normal(size=(n,3)); q/=np.linalg.norm(q,axis=1,keepdims=True); P=q*rng.uniform(.3,1.,(n,1))*np.array([w*1.05,.34,.30])+np.array([0,.05,.05]); leaves(g,P,q+np.array([0,-.3,.6]),rng.uniform(.08,.14,n),MT.leaf(kind,.3),np.clip(.5+.3*q[:,2]+rng.normal(0,.15,n),0,1),.8,.2,rng)
    for i in range(9 if w<=.6 else 13):
        x=rng.uniform(-w,w) if w<=.6 else np.clip(rng.normal(0,.5),-1,1)*w; ln=length*(rng.uniform(.35,1.) if w<=.6 else rng.uniform(.12,1.)**1.5); k=int(ln/.05); z=-np.linspace(0,ln,k); xx=x+.05*np.sin(z*3+i)+np.cumsum(rng.normal(0,.008,k)); yy=-.05-.08*np.sin(np.linspace(0,3,k))*rng.uniform(.3,1.2)+rng.normal(0,.02,k); P=np.c_[xx,yy,z]; P=np.repeat(P,3,0)+rng.normal(0,.045,(3*k,3)); n=np.tile([0,-1,.35],(3*k,1))+rng.normal(0,.5,(3*k,3)); f=rng.random(3*k)<ff; tone=np.clip(rng.normal(.5,.2,3*k),0,1); s=rng.uniform(.06,.115,3*k); leaves(g,P[~f],n[~f],s[~f],MT.leaf(kind,.3),tone[~f],.8,.2,rng)
        if f.any(): leaves(g,P[f],n[f],s[f],MT.leaf(flower,.4),tone[f],.9,.4,rng)
    return g.obj(link=False).data
def path_clear_(x,y,m=8.2):
    a,b=L.BR0,L.BR1; D=np.linalg.norm(b-a); d=(b-a)/D; t=np.dot([x-a[0],y-a[1]],d); s=abs(-(x-a[0])*d[1]+(y-a[1])*d[0]); return not(-14<t<D+12 and s<m)
def tops(coll,LIB,rng):
    """plants on every ledge and cliff top; reads the finished rock meshes"""
    dep=bpy.context.evaluated_depsgraph_get(); n=dict(tree=0,shrub=0,flame=0,palm=0,vine=0); placed=[]
    def far(p,d): 
        return all((p[0]-q[0])**2+(p[1]-q[1])**2>d*d for q in placed)
    KEEP=[(-16,-30,7),(L.BR0[0]-1,L.BR0[1]+11,6.5)]
    def path_clear(x,y):
        a,b=L.BR0,L.BR1; d=(b-a)/np.linalg.norm(b-a); t=np.dot([x-a[0],y-a[1]],d); s=abs(-(x-a[0])*d[1]+(y-a[1])*d[0]); return not(-14<t<np.linalg.norm(b-a)+20 and s<7.5) and np.hypot(x-(L.BR0[0]-1),y-(L.BR0[1]+11))>6
    for name,(tn,sn,sc) in dict(rock_west=(85,420,1.),rock_entrance=(80,430,1.),rock_great=(130,650,1.15),rock_coast=(230,500,1.9)).items():
        o=bpy.data.objects.get(name); me=o.data; V=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); N=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('normal',N); N=N.reshape(-1,3); k=np.where((N[:,2]>.62)&(V[:,2]>7))[0]; hi=V[k,2]; pk=rng.permutation(k); c=0
        for i in pk:
            if c>=tn: break
            p=V[i]
            if not path_clear(*p[:2]) or not far(p,(3.4 if name!='rock_coast' else 7.)): continue
            r=rng.random(); fl=r<(.30 if name!='rock_coast' else .08); pl=(not fl) and r>.88; me_=LIB['flame'][rng.integers(len(LIB['flame']))] if fl else (LIB['palm'][rng.integers(len(LIB['palm']))] if pl else LIB['tree'][rng.integers(len(LIB['tree']))]); s=rng.uniform(.6,1.15)*sc*(1. if not pl else 1.15); inst('tr',me_,coll,(p[0],p[1],p[2]-.25),rng.uniform(0,6.28),s,(rng.normal(0,.05),rng.normal(0,.05))); placed.append(p); c+=1; n['flame' if fl else 'palm' if pl else 'tree']+=1
        k2=np.where((N[:,2]>.35)&(V[:,2]>4.5))[0]
        for i in rng.choice(k2,min(sn,len(k2)),replace=False):
            p=V[i]
            if not path_clear(*p[:2]): continue
            s=rng.uniform(.8,2.1)*sc; j=rng.random(); inst('sh',LIB['shrub'][rng.integers(len(LIB['shrub']))] if j<.90 else LIB['fshrub'][rng.integers(len(LIB['fshrub']))],coll,(p[0],p[1],p[2]+.1),rng.uniform(0,6.28),(s,s,s*rng.uniform(.7,1.1))); n['shrub']+=1
        # curtains over the edges
        k3=np.where((N[:,2]<.45)&(N[:,2]>-.15)&(V[:,2]>12))[0]; k3=k3[V[k3,2]>np.percentile(V[k3,2],35)]
        for i in rng.choice(k3,min(int(sn*.26),len(k3)),replace=False):
            p,q=V[i],N[i]
            if not path_clear(*p[:2]): continue
            inst('vi',LIB['cvine'][rng.integers(len(LIB['cvine']))],coll,p+q*1.1*sc,np.arctan2(q[1],q[0])+np.pi/2,rng.uniform(1.3,3.0)*sc); n['vine']+=1
    return n
def build(coll,REG,ground=None):
    rng=np.random.default_rng(77); LIB=dict(tree=[tree('tree',i,8.+i%2) for i in range(4)],flame=[tree('flame',i,7.5) for i in range(3)],palm=[palm(i,5.5+i*.9) for i in range(4)],shrub=[clump(f'shrub{i}','shrub',1500,.17,(.62,.62,.42),i) for i in range(4)],fshrub=[clump(f'fshrub{i}','shrub',1500,.16,(.6,.6,.42),20+i,'pink' if i else 'violet',.55) for i in range(2)],
        boug=[clump(f'boug{i}','ivy',2100,.085,(.62,.34,.34),40+i,'pink',.74) for i in range(4)],bstr=[strand(f'bstr{i}',i,1.7,'ivy','pink',.62,.45) for i in range(3)],ivy=[strand(f'ivy{i}',30+i,2.2,'ivy',None,0,.4) for i in range(4)],ivyf=[strand(f'ivyf{i}',50+i,2.6,'ivy','violet',.22,.22) for i in range(2)],cvine=[strand(f'cvine{i}',60+i,2.8,'ivy',None,0,.9) for i in range(5)])
    n=tops(coll,LIB,rng)
    for x,y,z,rot,den in REG['boug']:
        d=np.array([np.sin(rot),-np.cos(rot)]); 
        for _ in range(2 if den>.6 else 1):
            if rng.random()<den: inst('bo',LIB['boug'][rng.integers(4)],coll,(x+rng.normal(0,.3)+d[0]*rng.uniform(-.35,.3),y+rng.normal(0,.3)+d[1]*rng.uniform(-.35,.3),z+rng.uniform(-.25,.75)),rot+rng.normal(0,.4),rng.uniform(.75,1.35))
        if rng.random()<den*.95: inst('bs',LIB['bstr'][rng.integers(3)],coll,(x+d[0]*.30,y+d[1]*.30,z+.1),rot+rng.normal(0,.12),(rng.uniform(.9,1.3),1.2,rng.uniform(.6,1.35)*max(.5,den)))
    for i,q in enumerate(REG['ivy']):
        x,y,z,rot,ln=q; d=np.array([np.sin(rot),-np.cos(rot)]); s=ln/2.4; 
        if ln==3.0: inst('iv',LIB['ivyf'][i%2],coll,(x+d[0]*.02,y+d[1]*.02,z),rot,(.8,1,1.)); continue
        if rng.random()<.62: inst('iv',LIB['ivy'][rng.integers(4)],coll,(x+d[0]*.12,y+d[1]*.12,z+.12),rot,(rng.uniform(1.,1.9),1,s))
    # palms and trees round the town
    T=L.T; Z=L.TZ
    for s,d,z,k,sc in((-51.5,4,Z,'palm',.95),(-49.5,6.5,Z,'palm',.75),(-30.6,7.6,Z,'palm',.8),(26.6,9.2,Z,'palm',.72),(37.6,9.4,Z,'palm',.8),(49.6,7.,Z,'palm',.9),(8.2,31.6,Z+5.,'palm',1.05),(11,26.5,Z+5.,'palm',.95),(12.4,24.4,Z+5.,'flame',.55),(-12.4,25.4,Z+5.,'palm',.8),(27,29,Z+4.,'palm',1.),(36,30,Z+4,'palm',.9),(-33.5,28,Z+3,'palm',1.1),(-21,28.5,Z+3.4,'palm',1.),(26.5,44,Z+6,'flame',.85),(-46,44,Z+4,'flame',.9),(51,34,Z+5,'flame',.9),(-1.5,47.5,Z+9,'palm',1.),(23.5,60,Z+11,'palm',1.1),(12,61,Z+11,'flame',.75),(36,60,Z+11,'tree',.8),(-14,60,Z+11,'flame',.8),(56,10,Z,'palm',1.),(59,22,Z,'flame',.9)): inst('t_'+k,LIB[k][rng.integers(len(LIB[k]))],coll,(*T(s,d),z),rng.uniform(0,6.28),sc)
    for x,y,k,sc in((-43.,-61.5,'palm',.9),(-40.5,-63.8,'palm',.7),(-57.5,-62.,'palm',.85),(-56.5,-41,'palm',.7),(-49.5,21.5,'palm',.8),(-51.5,29.5,'palm',.95),(-58,24,'flame',.7),(-72,-58,'palm',1.),(-75,-38,'flame',.8),(-74,-22,'tree',.8),(-73,-4,'palm',1.),(-76,8,'tree',.9),(-74,28,'flame',.9),(-57.5,-4.5,'palm',.7)): inst('t_'+k,LIB[k][rng.integers(len(LIB[k]))],coll,(x,y,L.WZ),rng.uniform(0,6.28),sc)
    # hillsides from the ground height map
    import sea; H=ground
    for x,y,k,sc in((52,-66,'palm',1.05),(56,-72,'palm',.9),(47,-58,'palm',.95),(60,-60,'flame',.9),(66,-78,'tree',1.),(58,-86,'palm',1.1),(63,-94,'flame',.8),(71,-66,'tree',1.1),(45.5,-66.5,'palm',.85),(49.5,-79,'palm',.95),(43.5,-62.5,'palm',.8),(48.5,-70.5,'palm',1.0)): inst('t_'+k,LIB[k][rng.integers(len(LIB[k]))],coll,(x,y,H[int(x-sea.X0),int(y-sea.Y0)]-.1),rng.uniform(0,6.28),sc)
    for _ in range(170): # dune plants where sand meets the slope
        a=rng.uniform(0,6.28); x,y=43+rng.normal(0,11),-72+rng.normal(0,13); z=H[int(x-sea.X0),int(y-sea.Y0)]
        if .75<z<2.6 and np.hypot(x-39,y+71)>5: s_=rng.uniform(.45,1.1); inst('t',LIB['shrub'][rng.integers(4)] if rng.random()<.85 else LIB['fshrub'][rng.integers(2)],coll,(x,y,z+.05),rng.uniform(0,6.28),s_)
    for _ in range(2600):
        x,y=rng.uniform(-40,125),rng.uniform(-105,135); i,j=int((x-sea.X0)/sea.R),int((y-sea.Y0)/sea.R); z=H[i,j]; s=(x-22)*L.U[0]+(y-22)*L.U[1]; d=(x-22)*L.B[0]+(y-22)*L.B[1]
        if z<3.6: continue
        inb=(-58<s<56 and d<66) ; 
        if inb and (d<31 or rng.random()<.75 or (int(d)%19>9)): continue
        if -13<s<-8 and 28<d<50: continue
        if not path_clear_(x,y): continue
        r=rng.random(); q=(x,y,z-.15)
        if r<.10: inst('t',LIB['tree'][rng.integers(4)],coll,q,rng.uniform(0,6.28),rng.uniform(.5,1.))
        elif r<.14: inst('t',LIB['flame'][rng.integers(3)],coll,q,rng.uniform(0,6.28),rng.uniform(.6,1.))
        elif r<.165: inst('t',LIB['palm'][rng.integers(4)],coll,q,rng.uniform(0,6.28),rng.uniform(.8,1.2))
        else: sc=rng.uniform(.9,2.1); inst('t',LIB['shrub'][rng.integers(4)] if r<.90 else LIB['fshrub'][rng.integers(2)],coll,(x,y,z+.15),rng.uniform(0,6.28),sc)
    for o in [q for q in bpy.data.objects if q.name.startswith('isle')]: # trees on the far islands
        me=o.data; V=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); N=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('normal',N); N=N.reshape(-1,3); small=V[:,2].max()<22; k=np.where((N[:,2]>.6)&(V[:,2]>(9 if small else 6)))[0]
        for i in rng.choice(k,min(10 if small else 70,len(k)),replace=False): p=o.matrix_world@Matrix.Translation(V[i].tolist()); r=rng.random(); inst('ti',LIB['tree'][rng.integers(4)] if r<.45 else LIB['shrub'][rng.integers(4)],coll,p.translation,rng.uniform(0,6.28),rng.uniform(.6,1.1) if small else rng.uniform(1.,2.))
    bpy.context.view_layer.update()
    print('plants',n,len(coll.objects)); return LIB
