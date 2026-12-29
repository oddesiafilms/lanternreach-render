"""Boats, lamps, pots, barrels, baskets, fountain water, ship."""
import bpy,numpy as np,os,math
from mathutils import Matrix
import mats as MT, layout as L, town
from geo import *
_L={}
def model(k,parts=None,skip=()):
    """[(mesh, matrix)] of a scanned model, small textures"""
    if k not in _L:
        with bpy.data.libraries.load(f'{MT.A}/m/{k}/{k}.blend') as(a,b): b.objects=[n for n in a.objects if (parts is None or n in parts) and not any(q in n for q in skip)]
        r=[]
        for o in b.objects:
            if o.type!='MESH': continue
            M=o.matrix_basis.copy(); q=o.parent
            while q: M=q.matrix_basis@M; q=q.parent
            r.append((o.data,M))
        _L[k]=r
    return _L[k]
def put(coll,k,p,rot=0.,sc=1.,tilt=(0,0),**kw):
    M=Matrix.Translation([float(q) for q in p])@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(tilt[0],4,'X')@Matrix.Rotation(tilt[1],4,'Y')@Matrix.Scale(sc,4)
    for me,m in model(k,**kw): o=bpy.data.objects.new('p_'+k,me); coll.objects.link(o); o.matrix_world=M@m
def lantern_mesh():
    g=G('lantern'); im=MT.iron(); a=np.arange(6)*np.pi/3
    for i in range(6):
        p=lambda r,z,j=i:(r*np.cos(a[j%6]),r*np.sin(a[j%6]),z); g.tube([p(.10,0),p(.155,.34)],.010,4,im); g.tube([p(.155,.34),p(.155,.34,i+1)],.010,4,im); g.tube([p(.10,0),p(.10,0,i+1)],.010,4,im); g.add([p(.095,.01),p(.095,.01,i+1),p(.148,.335,i+1),p(.148,.335)],[(0,1,2,3)],MT.lampglow())
    g.lathe([(.18,.34),(.17,.37),(.09,.45),(.05,.52),(.05,.56),(.0,.58)],6,im,smooth=False); g.lathe([(0,-.07),(.04,-.04),(.11,0),(.10,.01)],6,im,smooth=False); return g.obj(link=False).data
def light(coll,p,e,r=.10,col=(1.,.62,.30)):
    l=bpy.data.lights.new('lamp','POINT'); l.energy=0.; l['e']=float(e); l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new('lamp',l); o.location=[float(q) for q in p]; coll.objects.link(o)
def fountain_water(coll):
    s=MT.N('pool'); p=s.obj(); t=s.n('Value'); t.name=t.label='TIME'; r=s.math('SQRT',s.add(s.mul(s.sep(p)[0],s.sep(p)[0]),s.mul(s.sep(p)[1],s.sep(p)[1]))); w=s.math('SINE',s.sub(s.mul(r,11.),s.mul(t.outputs[0],6.))); n=s.noise(p,3.2,3,.55,.3,s.mul(t.outputs[0],1.2)); b=s.bump(s.add(s.mul(w,.012),s.mul(n,.055)),1.,.8); c=s.mix(s.ss(s.noise(p,2.6,4,.6,.5,s.mul(t.outputs[0],.8)),.50,.66),'#3aa3a3','#bfe3dc'); pool=s.done(s.bsdf(c,.05,b,.6))
    s=MT.N('stream'); uv=s.uv(); t=s.n('Value'); t.name=t.label='TIME'; q=s.sep(uv); cx=s.n('CombineXYZ'); s.put(cx.inputs[0],s.mul(q[0],14.)); s.put(cx.inputs[1],s.sub(s.mul(q[1],1.6),s.mul(t.outputs[0],-5.5))); n=s.noise(cx.outputs[0],1.,4,.65); a=s.ss(n,.36,.60); d=s.n('BsdfPrincipled'); s.put(d.inputs['Base Color'],(.82,.90,.92)); d.inputs['Roughness'].default_value=.12; tr=s.n('BsdfTransparent'); m=s.n('MixShader'); s.l(s.mul(a,.72),m.inputs[0]); s.l(tr.outputs[0],m.inputs[1]); s.l(d.outputs[0],m.inputs[2]); st=s.done(m.outputs[0])
    g=G('fwater'); 
    for r,z in((3.42,.70),(1.50,1.985),(.80,3.075)): g.lathe([(0,z),(r,z)],40,pool,smooth=False)
    def fall(r0,z0,v,z1,n,w,ph):
        for i in range(n):
            a=i*2*np.pi/n+ph; T=np.sqrt(2*(z0-z1)/9.8); t=np.linspace(0,T,12); r=r0+v*t; z=z0-4.9*t*t; W=w*(1+.5*t/T); X=np.array([[((r_)*np.cos(a)-q*np.sin(a),(r_)*np.sin(a)+q*np.cos(a),z_) for q in np.linspace(-w_,w_,4)] for r_,z_,w_ in zip(r,z,W)]); g.sheet(X,st,np.array([[(k/3.,l) for k in range(4)] for l in np.linspace(0,1,12)*np.sqrt(z0-z1)]))
    fall(.92,3.10,.36,2.0,14,.075,.1); fall(1.60,2.03,.62,.70,18,.10,.25)
    t=np.linspace(0,1,9); 
    for i in range(9): a=i*2*np.pi/9; tt=np.linspace(0,.80,14); r=.05+.42*tt; z=3.7+3.1*tt-4.9*tt*tt; g.tube(np.c_[r*np.cos(a),r*np.sin(a),z],.022+.02*tt,6,st)
    g.tube([(0,0,3.6),(0,0,4.0),(0,0,4.28)],[.07,.055,.02],8,st)
    o=g.obj(coll,(*L.FOUNT,L.QZ)); return o
def build(coll):
    R=town.REG; rng=np.random.default_rng(9); T=L.T; TR=town.TR
    lm=lantern_mesh(); 
    for i,(x,y,z,s) in enumerate(R['hang']):
        s=s*1.05; o=bpy.data.objects.new('hang',lm); coll.objects.link(o); o.location=(x,y,z); o.scale=(s,)*3; g=G('chain'); g.tube([(x,y,z+.57*s),(x,y,z+.57*s+.55)],.012,4,MT.iron()); g.obj(coll); light(coll,(x,y,z+.17*s),95*s*s)
    # lamp posts
    g=G('post'); im=MT.iron(); g.lathe([(.16,0),(.16,.12),(.10,.2),(.07,.5),(.09,.55),(.05,.62),(.04,3.1),(.07,3.15),(.03,3.25),(.0,3.45)],10,im); t=np.linspace(0,1,12); g.tube(np.c_[.72*t,0*t,3.0+.42*np.sin(t*np.pi*.75)],.022,6,im); g.tube([(0.03,0,2.55),(.25,0,2.75),(.42,0,3.28)],.014,5,im); e=(.72,0,3.0+.42*np.sin(np.pi*.75)); g.tube([e,(e[0],0,e[2]-.12)],.01,4,im); pm=g.obj(link=False).data; hz=e[2]-.12-.58*1.15
    PL=[(x,y,z,a) for (x,y,z),a in [((q[0],q[1],q[2]),q[3]) for q in R['lamps']]]
    for s,d,z,a in((9.6,-26.6,L.QZ,0),(35.,-33.5,L.QZ,2.),(6.5,-11.,L.QZ,1.),(30.8,-2.2,L.QZ,.5),(-13.,-8.,L.QZ,0.),(-39.,3.5,L.TZ,-1.),(15.4,3.,L.TZ,-1.2),(47.,3.,L.TZ,0.),(-15.4,4.,L.TZ,-2.)): PL.append((*T(s,d),z,a))
    for x,y,a in((-47,-38,0.),(-50,-8,0.),(-47,12,0.),(-60,-60,0.)): PL.append((x,y,L.WZ,a))
    for x,y,z,a in PL:
        o=bpy.data.objects.new('lpost',pm); coll.objects.link(o); o.location=(x,y,z); o.rotation_euler=(0,0,a); q=bpy.data.objects.new('lhead',lm); coll.objects.link(q); q.location=(x+.72*math.cos(a),y+.72*math.sin(a),z+hz); q.scale=(1.15,)*3; light(coll,(x+.72*math.cos(a),y+.72*math.sin(a),z+hz+.2),120)
    # doors get a pair of pots; stalls their goods
    def pot(p,s=1.,k=None):
        k=k or rng.choice(['potted_plant_01','potted_plant_02','own','own2']); 
        if k in('own','own2'):
            put(coll,'planter_pot_clay',p,rng.uniform(0,6.28),2.0*s); me=[m for m in bpy.data.meshes if m.name.startswith('fshrub' if k=='own' else 'shrub')]; o=bpy.data.objects.new('potp',me[rng.integers(len(me))]); coll.objects.link(o); o.location=(p[0],p[1],p[2]+.42*s+.18*s); o.scale=(.42*s,.42*s,.5*s); o.rotation_euler=(0,0,rng.uniform(0,6.28))
        else: put(coll,k,p,rng.uniform(0,6.28),(1.15 if k.endswith('1') else 1.35)*s,skip=('pebbles','dirt'))
    for q in R['pots']: pot(q[:3],1.)
    for s in(-27.6,-25.2,17.8,22.2,-44.7,-47.3,30.2,41.2,45.6,-37.2,-33.6): pot((*T(s+rng.normal(0,.1),11.2),L.TZ),rng.uniform(.95,1.25))
    for s in np.arange(-53,52,4.4): 
        if not 31<s<45 and rng.random()<.62: pot((*T(s+rng.normal(0,.5),1.1),L.TZ),rng.uniform(.8,1.1))
    for s,d in((30.4,-13.),(30.9,-16.),(45.2,-16.),(45.4,-19.),(27.,-1.2),(13.,-1.2),(-16.5,-1.3),(44.,-34.),(8.6,-30.)): pot((*T(s,d),L.QZ),1.15)
    for x,y in((-46.4,-41),(-49,-12),(-58.,-17),(-57.7,-10.),(-59,-51),(-59,-42),(-44,10.4),(-52,20),(-57.6,-28),(-57.6,-34),(-55,-48.6),(-44.6,-52.6)): pot((x,y,L.WZ),1.1)
    for i in range(16): x=rng.uniform(4,92); w=rng.choice([-3.9,3.9]); an=np.arctan2(*(L.BR1-L.BR0)[::-1]); (pot if i%3 else (lambda p,s:put(coll,'wine_barrel_01',p,rng.uniform(0,6),1.05)))(town.wpt(x,w,0,(*L.BR0,L.BZ),an),.95)
    for q in R['barrels']: put(coll,'wine_barrel_01',q[:3],q[3],rng.uniform(.9,1.1))
    for q in R['crates']: put(coll,'wooden_crate_01',q[:3],q[3],1.); (put(coll,'wooden_crate_01',(q[0],q[1],q[2]+.31),q[3]+.4,.92) if rng.random()<.5 else None)
    for q in R['baskets']: put(coll,rng.choice(['wicker_basket_01','wicker_basket_02']),q[:3],q[3],1.7)
    for s,d,k in((-19.2,-4.6,3),(-26.9,-12.,4),(-15.8,-12.2,3),(8.6,-24.,2),(28.8,-35.4,3),(18.,-35.6,2),(6.6,-3.,3),(24.6,-2.,2),(-28.4,-3.2,3)):
        for i in range(k): p=(*T(s+rng.normal(0,.55),d+rng.normal(0,.45)),L.QZ); put(coll,['wine_barrel_01','wooden_crate_01','jug_01','wicker_basket_02'][rng.integers(4)],p,rng.uniform(0,6.28),[1.05,1.1,2.2,1.8][0] if False else rng.uniform(.95,1.15)*{0:1.,1:1.,2:2.2,3:1.8}[0 if i==0 else i%2])
    for x,y in((-46,-20),(-45.6,-21.2),(-51.6,-45),(-50.6,-45.4),(-43.6,6.4),(-60.6,-22.6),(-60.8,-21.4)): put(coll,'wine_barrel_01',(x,y,L.WZ),rng.uniform(0,6),1.05)
    for s,d,a in((-24.4,10.6,0.),(29.2,10.6,0.),(12.2,2.0,0.),(-6.,2.0,0.)): put(coll,'painted_wooden_bench',(*T(s,d),L.TZ),TR+a+(np.pi if d<5 else 0),1.25)
    # cafe tables
    g=G('cafe'); wm=MT.wood('#8a6243',.8); g.lathe([(0,.74),(.42,.74),(.42,.70),(0,.70)],14,wm,smooth=False); g.lathe([(.22,0),(.05,.06),(.04,.7)],8,MT.iron())
    for a in(.4,2.5,4.6): g.push((.72*np.cos(a),.72*np.sin(a),0),a+np.pi/2+.2); g.box(-.21,.21,-.21,.21,.43,.47,wm); [g.box(x-.02,x+.02,y-.02,y+.02,0,.43 if y<0 else .43,wm) for x in(-.18,.18) for y in(-.18,.18)]; g.box(-.21,.21,-.22,-.19,.47,.92,wm); g.pop()
    cm=g.obj(link=False).data
    for s,d in((-29.0,9.2),(-26.2,8.4),(-20.8,8.9),(-18.6,7.9),(33.6,8.7),(35.8,8.0),(29.4,8.2)): o=bpy.data.objects.new('cafe',cm); coll.objects.link(o); o.location=(*T(s,d),L.TZ); o.rotation_euler=(0,0,rng.uniform(0,6.28))
    fountain_water(coll)
SAIL=dict(red=('#b8352a','#df6a34','#8a2a52'),teal=('#1f8f86','#4fb79b','#1c6f92'),gold=('#d98f1e','#efbf4a','#c9662a'),pink=('#c8607a','#e39a8a','#9a5a9a'),cream=('#dccba6','#efe2c4','#c9a87a'))
BOATS=[('b_red',T_:=None)] if False else [
 # name, x, y, heading, length, sail colors, furled, hull
 ('red',*L.T(-3.4,-16.2),-.62,7.6,'red',False,'#7b4f33'),('row1',*L.T(-9.6,-15.6),-1.15,4.8,None,False,'#41607a'),('row2',*L.T(2.4,-20.0),.15,5.0,None,False,'#8a5a3a'),('row3',*L.T(6.0,-33.4),-2.3,5.2,None,False,'#6d4630'),
 ('teal',-39.6,-1.5,1.35,8.6,'teal',False,'#6f472f'),('gold',-42.0,-22.,1.60,7.2,'gold',False,'#7b4f33'),('furl',-40.0,-37.0,1.25,7.0,'cream',True,'#83583a'),('row4',-36.2,-43.4,.35,5.0,None,False,'#4a6b5e'),('row5',-36.2,10.0,.9,4.8,None,False,'#8a5a3a'),
 ('pinkfar',-88.,232.,2.6,11.,'pink',False,'#6d4630'),('creamfar',-210.,120.,2.9,11.,'cream',False,'#6d4630'),('far3',-170.,360.,.4,12.,'red',False,'#6d4630'),('out1',-96.,-190.,2.5,9.,'gold',False,'#6d4630'),('out2',118.,-205.,.9,9.,'teal',False,'#6d4630')]
def boats(coll):
    out=[]
    for i,(n,x,y,a,ln,sl,fu,cl) in enumerate(BOATS): o=town.boat('boat_'+n,(x,y,0),a,ln,SAIL[sl] if sl else None,cl,coll,fu,i,mast=bool(sl)); out.append(o)
    import sea; H=np.load(sea.ROOT+'/out/shore.npz')['H']; hz=lambda x,y:H[int(x-sea.X0),int(y-sea.Y0)]; r=np.random.default_rng(3)
    for i,(bx,by,a,c) in enumerate(((36.5,-67.5,2.5,'#5a7a86'),(42.0,-79.0,2.9,'#a85a3c'))): o=town.boat('beachboat%d'%i,(bx,by,hz(bx,by)+.20),a,5.2,None,c,coll,False,77+i,mast=False); o.rotation_euler=(.14,.04,a)
    g=G('nets'); wm=MT.wood('#7a5c42',.8); pts=[(40.5,-70.5),(43.2,-71.8),(45.8,-73.4)]
    for x,y in pts: z=hz(x,y); g.tube([(x,y,z-.4),(x+.05,y,z+2.1)],.05,6,wm)
    for (xa,ya),(xb,yb) in zip(pts,pts[1:]):
        za,zb=hz(xa,ya)+1.95,hz(xb,yb)+1.95
        for k in range(24): t=k/23.; z0=za+(zb-za)*t-.30*np.sin(np.pi*t); g.tube([(xa+(xb-xa)*t,ya+(yb-ya)*t,z0-q*1.35-.02*np.sin(k*2+q*9)) for q in np.linspace(0,1,5)],.006,3,MT.flat('#c9b58c'))
        for q in range(11): g.tube([(xa+(xb-xa)*t+.02*np.sin(t*40+q),ya+(yb-ya)*t,za+(zb-za)*t-.30*np.sin(np.pi*t)-q*.135) for t in np.linspace(0,1,13)],.006 if q else .014,3,MT.flat('#c9b58c'))
    g.obj(coll)
    for x,y,k,s_ in((38.6,-70.2,'wine_barrel_01',1.),(39.5,-70.0,'wicker_basket_02',2.),(44.4,-75.4,'wooden_crate_01',1.1),(45.2,-75.0,'wicker_basket_01',1.9),(38.0,-72.2,'wicker_basket_02',1.7),(41.2,-76.2,'wine_barrel_01',1.)): put(coll,k,(x,y,hz(x,y)),r.uniform(0,6.28),s_)
    B=[m for m in bpy.data.meshes if m.name.startswith('b_')]
    for i in range(70): # pebbles and stones along the sand
        x,y=r.uniform(22,56),r.uniform(-92,-54); z=hz(x,y)
        if not .05<z<1.9: continue
        s_=r.lognormal(-1.5,.7); s_=min(s_,.9); o=bpy.data.objects.new('peb',B[r.integers(len(B))]); coll.objects.link(o); o.location=(x,y,z-.1*s_); o.rotation_euler=r.uniform(0,6.28,3)*[.2,.2,1]; o.scale=(s_,s_*r.uniform(.8,1.2),s_*.7)
    town.boat('boat_hero',(0,0,0),np.pi/2,6.4,None,'#8a5d3d',coll,False,50,mast=False)
    # tall ship
    em=bpy.data.objects.new('ship',None); coll.objects.link(em); k='ship_pinnace'; cols=[MT.sail('#b9c08a','#ecc98a','#d99a9a',.45),MT.sail('#d99a9a','#efbf94','#a99ac8',.45),MT.sail('#8fbcb8','#c3d6b8','#a3a6d4',.45)]; c=0
    with bpy.data.libraries.load(f'{MT.A}/m/{k}/{k}.blend') as(a,b): b.objects=[n for n in a.objects if n.startswith('geo_') and not (n.startswith('geo_ship_pinnace_sails') and not 'down' in n) and not ('rigging' in n and 'down' in n)]
    for o in b.objects:
        if o.type!='MESH': continue
        M=o.matrix_basis.copy(); q=o.parent
        while q: M=q.matrix_basis@M; q=q.parent
        nm=o.name; o=bpy.data.objects.new('s_'+nm[4:],o.data.copy() if 'sail' in nm else o.data); coll.objects.link(o); o.parent=em; o.matrix_parent_inverse=Matrix(); o.matrix_basis=M   # a clean copy: the original hides itself through its rig
        if '_sails' in nm and 'down' in nm and 'rigging' not in nm:
            c+=1; me=o.data; n=len(me.vertices); V=np.zeros(n*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); u=me.uv_layers.active
            L_=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',L_); u=u or me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.c_[V[L_][:,0],V[L_][:,2]].astype(np.float32).ravel())
            for i in range(max(1,len(me.materials))): 
                if len(me.materials): me.materials[i]=cols[c%3]
                else: me.materials.append(cols[c%3])
    return out
