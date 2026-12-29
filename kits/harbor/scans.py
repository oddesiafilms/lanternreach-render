"""Photo-scanned rock laid over the cliffs, boulders at the foot."""
import bpy,numpy as np,os
from mathutils import Matrix
import mats as MT, rocks as RK, layout as L
def load(k,ob):
    with bpy.data.libraries.load(f'{MT.A}/m/{k}/{k}.blend') as(a,b): b.objects=[ob]
    o=b.objects[0]; 
    for m in list(o.modifiers): o.modifiers.remove(m)
    return o
def grab(o):
    me=o.data; n=len(me.vertices); V=np.zeros(n*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); me.calc_loop_triangles(); t=len(me.loop_triangles); F=np.zeros(t*3,int); me.loop_triangles.foreach_get('vertices',F); LI=np.zeros(t*3,int); me.loop_triangles.foreach_get('loops',LI); u=np.zeros(len(me.loops)*2); me.uv_layers.active.data.foreach_get('uv',u); return V,F.reshape(-1,3),u.reshape(-1,2)[LI].reshape(-1,3,2)
def mesh(name,V,F,U,m):
    us=np.unique(F); re=np.full(len(V),-1); re[us]=np.arange(len(us)); V=V[us]; F=re[F]; me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(len(F),dtype=np.int32)*3); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',U.astype(np.float32).ravel()); me.materials.append(m); me.update(calc_edges=True); return me
def tex(k):
    d=f'{MT.A}/m/{k}/textures'; fs=os.listdir(d); f=lambda *q:next((f'm/{k}/textures/{x}' for x in sorted(fs,reverse=True) if any(w in x for w in q)),None); return f('diff','col'),f('nor'),f('rough','arm')
def scanmat(k,gain=1.,keep=.35):
    """scan color pulled to the harbor's warm stone, tied together by the same stains, damp line and light ripples"""
    s=MT.N('scan_'+k); uv=s.uv(); p=s.geo('Position'); d,n,r=tex(k); big=s.noise(p,.035,3); base=s.ramp(big,[(.30,'#a5856c'),(.44,'#c4a686'),(.56,'#cfb392'),(.70,'#bd9378')]); base=s.mix(s.ss(s.noise(p,.09,3),.55,.72,0,.5),base,'#c98f6e')
    c=s.img(d,uv); bw=s.n('RGBToBW'); s.l(c,bw.inputs[0]); a=MT.avg(f'{MT.A}/{d}'); la=float(a@np.array([.21,.72,.07])); g=s.mul(bw.outputs[0],gain/la); cx=s.n('CombineXYZ'); [s.put(cx.inputs[i],g) for i in range(3)]; own=s.mix(1.,c,tuple(float(gain/max(x,.01)) for x in a),'MULTIPLY'); det=s.mix(keep,cx.outputs[0],own); col=s.mix(1.,det,base,'MULTIPLY')
    o=s.obj(); col=s.mix(.5,col,s.tint('t/rock_face_03_diff.jpg',s.scale(o,1/2.2),col,True)); q=s.sep(p); mid=s.noise(p,.16,4,.6)
    streak=s.noise(s.scale(p,(.7,.7,.05)),1.,3); col=s.mix(s.ss(streak,.56,.74,0,.42),col,s.mix(1.,col,(.42,.38,.34),'MULTIPLY')); wz=s.add(q[2],s.mul(s.sub(mid,.5),2.4)); wet=s.ss(wz,1.7,.5); col=s.mix(s.mul(wet,.8),col,s.mix(1.,col,(.30,.31,.24),'MULTIPLY'))
    nz=s.sep(s.geo('Normal'))[2]; gr=s.mul(s.ss(s.add(nz,s.mul(s.sub(mid,.5),.9)),.62,.86),s.ss(q[2],2.5,7.)); grass=s.mix(s.noise(p,1.7,4,.7),'#4c5a24','#8a8a42'); col=s.mix(gr,col,grass)
    nm=s.n('NormalMap'); s.put(nm.inputs['Color'],s.img(n,uv,data=True)); nm.inputs['Strength'].default_value=1.; b=s.bump(s.img('t/rock_face_03_disp.jpg',s.scale(o,1/2.2),True,True),.10,.7,nm.outputs[0]); sh=s.bsdf(col,s.mixf(wet,.88,.35),b,.35)
    t=s.n('Value'); t.name=t.label='TIME'; r1=s.noise(p,.34,0,.5,1.2,s.mul(t.outputs[0],.16)); net=s.math('EXPONENT',s.mul(s.math('ABSOLUTE',s.sub(r1,.5)),-28.)); low=s.mul(s.math('EXPONENT',s.mul(q[2],-1/20.)),s.ss(nz,.45,-.75)); kk=s.mul(low,s.add(.20,s.mul(net,.55))); e=s.n('Emission'); s.put(e.inputs[0],s.mix(1.,col,(1.,.93,.74),'MULTIPLY')); s.put(e.inputs[1],kk); ad=s.n('AddShader'); s.l(sh,ad.inputs[0]); s.l(e.outputs[0],ad.inputs[1]); return s.done(ad.outputs[0],'#b89a7a')
def pieces():
    """cut the long scans into chunks that can follow curved walls; returns (mesh, half width, half height)"""
    out=[]
    for k,ob,n,g in(('coastal_cliff_02','coastal_cliff_02_LOD2',4,1.05),('namaqualand_cliff_02','namaqualand_cliff_02_LOD1',2,1.0),('namaqualand_cliff_01','namaqualand_cliff_01_LOD1',1,1.0)):
        V,F,U=grab(load(k,ob)); m=scanmat(k,g); lo,hi=V.min(0),V.max(0); e=np.linspace(lo[0],hi[0],n+1); C=V[F].mean(1)
        for i in range(n):
            f=(C[:,0]>e[i]-.6)&(C[:,0]<e[i+1]+.6)&(C[:,2]>lo[2]+.35); W=V-np.array([(e[i]+e[i+1])/2,np.median(V[:,1]),(lo[2]+hi[2])/2]); out.append((mesh(f'{k}_{i}',W,F[f],U[f],m),(e[i+1]-e[i])/2,(hi[2]-lo[2])/2))
    return out
def build(coll):
    P=pieces(); rng=np.random.default_rng(3); n=0
    for name,sp,sc,zt in(('entrance',7.2,(1.35,1.9),40),('west',8.0,(1.5,2.2),33),('great',9.6,(2.0,3.0),84),('coast',19.,(3.6,5.2),90)):
        V,N=RK.anchors(name,sp,seed=1)
        for v,nn in zip(V,N):
            if nn[2]>.50 or v[2]>zt+4: continue
            if name=='great' and (v[0]>150 and nn[0]>.3): continue
            if name=='coast' and nn[1]>.35: continue
            if name=='west' and np.hypot(v[0]+6,v[1]-106)<15 and v[2]>17: continue
            if name=='great' and np.hypot(v[0]-78,v[1]-134)<19 and v[2]>11: continue
            i=rng.choice(len(P),p=np.array([1,1,1,1,1.5,1.5,.4])/7.4); me,hw,hh=P[i]; y=-nn; up=np.array([0,0,1.])
            if abs(nn[2])>.8: up=np.array([.3*rng.normal(),1.,0]) 
            z=up-y*(up@y); z/=np.linalg.norm(z); a=rng.normal(0,.07); x=np.cross(y,z); z=z*np.cos(a)+x*np.sin(a); x=np.cross(y,z); s=rng.uniform(*sc)*(1.35 if i==6 else 1.); mx=rng.choice([-1,1]); M=Matrix(np.c_[np.r_[np.c_[x*s*mx,y*s*rng.uniform(.9,1.2),z*s],[[0,0,0]]],np.r_[v+nn*(-.75*s+rng.normal(0,.12)*s),1.]].tolist()); o=bpy.data.objects.new(f'sc_{name}_{n}',me); coll.objects.link(o); o.matrix_world=M; n+=1
    # far islands and sea stacks share the same pieces
    for (kind,x,y,rz,sc) in L.ISLES:
        me_=bpy.data.meshes.get('rock_'+kind); o=bpy.data.objects.new('isle',me_); coll.objects.link(o); o.location=(x,y,0); o.rotation_euler=(0,0,rz); o.scale=(sc,)*3; V,N=RK.anchors(kind,9.5 if kind=='isle' else 4.2,seed=2); Mo=Matrix.Translation((x,y,0))@Matrix.Rotation(rz,4,'Z')@Matrix.Scale(sc,4)
        for v,nn in zip(V,N):
            if nn[2]>.5: continue
            me,hw,hh=P[rng.integers(len(P))]; yv=-nn; up=np.array([0,0,1.]); z=up-yv*(up@yv); z/=np.linalg.norm(z); xv=np.cross(yv,z); s=rng.uniform(2.,2.9) if kind=='isle' else rng.uniform(.75,1.1); M=Matrix(np.c_[np.r_[np.c_[xv*s,yv*s,z*s],[[0,0,0]]],np.r_[v+nn*(-.75*s),1.]].tolist()); q=bpy.data.objects.new('sc_isle',me); coll.objects.link(q); q.matrix_world=Mo@M; n+=1
    print('scan pieces',n)
    # boulders at the waterline
    B=[]
    for k,ob in(('boulder_01','boulder_01_LOD1'),('namaqualand_boulder_05','namaqualand_boulder_05_LOD1'),('namaqualand_boulder_05','namaqualand_boulder_05_LOD1')): V,F,U=grab(load(k,ob)); r=np.abs(V).max(); B.append(mesh('b_'+k,V/r,F,U,scanmat(k,1.)))
    for name,dens in(('entrance',2.6),('west',4.0),('great',5.)):
        V,N=RK.anchors(name,dens,seed=5,zmin=-1.2)
        for v,nn in zip(V,N):
            if v[2]>1.4 or rng.random()<.35: continue
            s=rng.lognormal(.55,.45); s=min(s,4.6); p=v+np.array([nn[0],nn[1],0])*rng.uniform(.2,2.6); 
            if name=='entrance' and abs(p[0]+15)<15.5 and -146<p[1]<-92: continue
            bo=bpy.data.objects.new('boul',B[rng.integers(3)]); coll.objects.link(bo); bo.location=(p[0],p[1],rng.uniform(-.8,-.05)*s*.45); bo.rotation_euler=rng.uniform(0,6.28,3)*np.array([.25,.25,1]); bo.scale=(s*rng.uniform(.8,1.25),s*rng.uniform(.8,1.25),s*rng.uniform(.7,1.1)); n+=1
    # loose rocks: harbor mouth, beach, foot of the quay
    for x,y,s in((24,-66,2.6),(29,-64,1.8),(33,-60,2.2),(20,-70,1.6),(37,-58,3.),(47,-88,2.8),(26,-86,3.4),(31,-90,2.4),(-34,-82,2.6),(-38,-76,2.0),(-31,-74,1.4),(-14,44,2.8),(-19,49,3.4),(-23,40,2.2),(-11,52,2.4),(-28,52,2.),(-40,-146,3.),(12,-146,2.6),(18,-152,1.8),(-20,57,3.)): bo=bpy.data.objects.new('boul',B[rng.integers(3)]); coll.objects.link(bo); bo.location=(x,y,-.16*s); bo.rotation_euler=(rng.uniform(-.3,.3),rng.uniform(-.3,.3),rng.uniform(0,6.28)); bo.scale=(s,s*rng.uniform(.8,1.2),s*rng.uniform(.7,1.))
