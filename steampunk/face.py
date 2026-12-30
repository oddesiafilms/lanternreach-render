"""Mouths that open: the lips are cut along their real line, a dark mouth with teeth sits behind, and the jaw follows the recorded voice"""
from rig import *
import bmesh
MP=dict(rook=dict(z=.8655,y0=-.0115,y1=.0120,chin=.842,xl=.0590),tess=dict(z=.8843,y0=-.0130,y1=.0140,chin=.859,xl=.0750))
ss=lambda x:max(0.,min(1.,x))**2*(3-2*max(0.,min(1.,x)))
def skull(r):
    """the whole face turns with the skull: the painted weights tied half of the jaw to the neck, so a turned head sheared it"""
    o=r.mesh[0];me=o.data;cz=MP[r.key]['chin'];hi=o.vertex_groups[B+'Head'].index
    for v in me.vertices:
        x,y,z=v.co
        if z<cz-.012 or x<.004: continue
        k=ss((z-(cz-.012))/.020)*ss((x-.004)/.022)*ss((.062-abs(y))/.016)
        if k<=0: continue
        for g in v.groups:
            if g.group!=hi: g.weight*=1-k
        h=[g for g in v.groups if g.group==hi]
        if h: h[0].weight=h[0].weight*(1-k)+k
        else: o.vertex_groups[hi].add([v.index],k,'REPLACE')
def mouth(r):
    skull(r);p=MP[r.key];me=r.mesh[0].data;zm=p['z'];yc=(p['y0']+p['y1'])/2;hw=(p['y1']-p['y0'])/2;bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();xl=max((v.co.x for v in bm.verts if abs(v.co.y-yc)<.006 and abs(v.co.z-zm)<.004),default=p['xl']);p['x']=xl
    near=lambda c,ry,rz:abs(c.y-yc)<ry and abs(c.z-zm)<rz and c.x>xl-.035
    for _ in range(2):
        E=[e for e in bm.edges if near((e.verts[0].co+e.verts[1].co)/2,.022,.018) and e.calc_length()>.0022]
        if E: bmesh.ops.subdivide_edges(bm,edges=E,cuts=1,use_grid_fill=True)
    G=[f for f in bm.faces if near(f.calc_center_median(),hw*1.5,.012) and f.normal.x>-.2];g=set(G)|{e for f in G for e in f.edges}|{v for f in G for v in f.verts};bmesh.ops.bisect_plane(bm,geom=list(g),dist=1e-6,plane_co=(0,0,zm),plane_no=(0,0,1))
    cut=[e for e in bm.edges if all(abs(v.co.z-zm)<2e-6 and v.co.x>xl-.022 for v in e.verts) and all(abs(v.co.y-yc)<hw*.97 for v in e.verts)]
    r_=bmesh.ops.split_edges(bm,edges=cut);bm.verts.ensure_lookup_table()
    low={v for f in bm.faces if f.calc_center_median().z<zm and near(f.calc_center_median(),.03,.02) for v in f.verts if abs(v.co.z-zm)<2e-6};up={v for f in bm.faces if f.calc_center_median().z>=zm and near(f.calc_center_median(),.03,.02) for v in f.verts if abs(v.co.z-zm)<2e-6}
    both=low&up;LOW={v.index for v in low-both};n0=len(bm.verts);bm.verts.index_update();LOW={v.index for v in low-both}
    # the inside: a dark hollow and a strip of teeth, moving with the head (lower teeth with the jaw)
    dl=bm.verts.layers.deform.verify();hi=r.mesh[0].vertex_groups[B+'Head'].index;mi=len(me.materials);tag=[]
    def add(V_,F_,m):
        vs=[bm.verts.new(v) for v in V_]
        for v in vs: v[dl][hi]=1.
        for f in F_: q=bm.faces.new([vs[i] for i in f]);q.material_index=m;q.smooth=True
        return vs
    c=V((xl-.0125,yc,zm-.0045));A=[];N1,N2=10,14
    for i in range(N1+1):
        for j in range(N2): th=PI*i/N1;a=2*PI*j/N2;sy=math.sin(th)*math.sin(a);A.append(c+V((-.0085*sy*sy+(-abs(math.sin(th))*math.cos(a)*.011 if math.cos(a)>0 else -math.sin(th)*math.cos(a)*.0015),sy*hw*.93,math.cos(th)*.0125)))
    cav=add(A,[(i*N2+j,i*N2+(j+1)%N2,(i+1)*N2+(j+1)%N2,(i+1)*N2+j) for i in range(N1) for j in range(N2)],mi)
    def teeth(z0,z1,ins):
        P=[];K=12
        for i in range(K+1): u=-1+2*i/K;y=yc+u*hw*.72;x=xl-ins-.0075*u*u;P+= [V((x,y,z0)),V((x-.0004,y,z1))]
        return add(P,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(K)],mi+1)
    tu=teeth(zm+.0035,zm-.0006,.0058);tl=teeth(zm-.0062,zm-.0030,.0066);bm.verts.index_update();LT={v.index for v in tl};IN={v.index for v in cav}|{v.index for v in tu}|LT
    bm.to_mesh(me);bm.free();me.materials.append(solid('mouthin',(.010,.0028,.0026),.6,0));me.materials.append(solid('teeth',(.30,.255,.20),.4,0));me.update()
    ob=r.mesh[0];ob.shape_key_add(name='rest',from_mix=False);J=ob.shape_key_add(name='jaw',from_mix=False);W=ob.shape_key_add(name='round',from_mix=False);hz=V((xl-.062,0,zm+.022));ang=math.radians(11.5);co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);j=co.copy();o=co.copy();cb=p['chin']
    for i in np.where((np.abs(co[:,1]-yc)<.05)&(co[:,2]<zm+.012)&(co[:,2]>cb-.012)&(co[:,0]>xl-.06))[0]:
        x,y,z=co[i];u=(y-yc)/hw;prof=max(0,1-u*u)**.6;w=0.
        if i in IN:
            if i in LT: w=.92
            elif z<zm-.004: w=.75*ss((zm-.004-z)/.006)
        elif i in LOW or z<zm-1e-6: d=zm-z;w=lerp(prof,1.,ss(d/.017))*ss((x-(xl-.050))/.030)*ss((z-(cb-.011))/.008);w=w if abs(y-yc)<.030 else w*ss((.044-abs(y-yc))/.014)
        elif z<zm+.007: j[i,2]+=.0010*prof*ss((zm+.007-z)/.007);
        if w>0: d=V((x,y,z))-hz;d=Matrix.Rotation(ang*w,3,'Y')@d;j[i]=(hz+d)[:]
        if abs(z-zm)<.012 and i not in IN and x>xl-.03: k=ss((.012-abs(z-zm))/.012)*ss((hw*1.9-abs(y-yc))/(hw*.9));o[i,1]=yc+(y-yc)*(1-.26*k);o[i,0]+=.0022*k
    J.data.foreach_set('co',j.ravel());W.data.foreach_set('co',o.ravel());r.face=(J,W);return r
NEAT=[False]                                                          # True: strands get real hair colour and stay clear of his eyes, his hair catches a little light
def strands(r,z0=.846,z1=.955):
    """how much each vertex belongs to a loose strand: something of the head lies a little way behind it"""
    from mathutils.bvhtree import BVHTree
    me=r.mesh[0].data;bm=bmesh.new();bm.from_mesh(me);tr=BVHTree.FromBMesh(bm);bm.free();o=np.zeros(len(me.vertices),np.float32)
    for v in me.vertices:
        x,y,z=v.co
        if not(z0<z<z1 and x>.012 and abs(y)<.060) or (abs(y)<.019 and z<.890) or (abs(y)<.017 and z<.925): continue      # not the mouth, not the nose
        n=0
        for d in (V((-1,0,0)),V((-x-.01,-y,0)).normalized()):
            p=v.co+d*.0006;L_=.034
            for _ in range(4):
                h,nn,i,t=tr.ray_cast(p,d,L_)
                if h is None: break
                if nn.dot(d)<-.15 and (h-v.co).length>.0016: n+=1;break
                p=h+d*.0004;L_-=t+.0004
                if L_<=0: break
        o[v.index]=n/2
    E=np.array([e.vertices[:] for e in me.edges]);
    for _ in range(3):                                                # even out single wrong points
        s=np.zeros(len(o));c=np.zeros(len(o));np.add.at(s,E[:,0],o[E[:,1]]);np.add.at(c,E[:,0],1);np.add.at(s,E[:,1],o[E[:,0]]);np.add.at(c,E[:,1],1);o=(.5*o+.5*s/np.maximum(c,1)).astype(np.float32)
    return np.clip((o-.22)/.30,0,1)
def life(r):
    """skin that lets light in, cloth with a weave and a soft edge, both read from the character's own colour texture"""
    for m in list(r.mesh[0].data.materials)[:1]:
        t=m.node_tree;N=t.nodes;L=t.links;b=[n for n in N if n.type=='BSDF_PRINCIPLED'][0];col=b.inputs['Base Color'].links[0].from_socket;new=lambda k,**a:(lambda n:([setattr(n,x,y) for x,y in a.items()],n)[1])(N.new('ShaderNode'+k))
        hs=new('SeparateColor',mode='HSV');L.new(col,hs.inputs[0])
        def band(sock,a0,a1,b0,b1):
            u=new('MapRange',interpolation_type='SMOOTHSTEP');L.new(sock,u.inputs[0]);u.inputs[1].default_value=a0;u.inputs[2].default_value=a1;v=new('MapRange',interpolation_type='SMOOTHSTEP');L.new(sock,v.inputs[0]);v.inputs[1].default_value=b0;v.inputs[2].default_value=b1;v.inputs[3].default_value=1;v.inputs[4].default_value=0;q=new('Math',operation='MULTIPLY');L.new(u.outputs[0],q.inputs[0]);L.new(v.outputs[0],q.inputs[1]);return q.outputs[0]
        def mul(a,c):
            q=new('Math',operation='MULTIPLY');L.new(a,q.inputs[0]);(L.new(c,q.inputs[1]) if hasattr(c,'node') else q.inputs[1].__setattr__('default_value',c));return q.outputs[0]
        def add(a,c,op='ADD',clamp=False):
            q=new('Math',operation=op,use_clamp=clamp);(L.new(a,q.inputs[0]) if hasattr(a,'node') else q.inputs[0].__setattr__('default_value',a));(L.new(c,q.inputs[1]) if hasattr(c,'node') else q.inputs[1].__setattr__('default_value',c));return q.outputs[0]
        sh=new('Math',operation='FRACT');ad=add(hs.outputs[0],.5);L.new(ad,sh.inputs[0]);skin=mul(mul(band(sh.outputs[0],.46,.49,.590,.625),band(hs.outputs[1],.13,.24,.66,.80)),band(hs.outputs[2],.16,.34,2.,3.));cloth=add(1.,skin,'SUBTRACT')
        if r.key=='rook':                                                              # his hair is black: the painted texture carries a grey shine that lamps turn white
            me=r.mesh[0].data;q=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',q);at=me.attributes.new('headtop','FLOAT','POINT');at.data.foreach_set('value',np.clip((q[2::3]-.848)/.012,0,1).astype(np.float32));an=new('Attribute',attribute_name='headtop')
            hair=mul(mul(mul(an.outputs['Fac'],band(hs.outputs[2],-2.,-1.,.32,.52)),add(1.,skin,'SUBTRACT')),band(hs.outputs[1],-2.,-1.,.30,.48));shine=.46
            if NEAT[0]:
                w=strands(r);at=me.attributes.new('strand','FLOAT','POINT');at.data.foreach_set('value',w);st=new('Attribute',attribute_name='strand').outputs['Fac'];dk=new('Mix',data_type='RGBA');L.new(st,dk.inputs[0]);L.new(col,dk.inputs[6]);dk.inputs[7].default_value=(.040,.035,.034,1);tc=new('TexCoord');mp=new('Mapping');mp.inputs['Scale'].default_value=(420,420,26);L.new(tc.outputs['Object'],mp.inputs[0]);sn=new('TexNoise');sn.inputs['Scale'].default_value=1.;sn.inputs['Detail'].default_value=3;L.new(mp.outputs[0],sn.inputs['Vector']);sr=new('MapRange');L.new(sn.outputs[0],sr.inputs[0]);sr.inputs[1].default_value=.35;sr.inputs[2].default_value=.65;sr.inputs[3].default_value=.35;sr.inputs[4].default_value=1.7;sm=new('Mix',data_type='RGBA',blend_type='MULTIPLY');L.new(st,sm.inputs[0]);L.new(dk.outputs[2],sm.inputs[6]);L.new(sr.outputs[0],sm.inputs[7]);col=sm.outputs[2]      # fine hairs, light and dark;q_=new('Math',operation='MAXIMUM');L.new(hair,q_.inputs[0]);L.new(st,q_.inputs[1]);hair=q_.outputs[0];skin=mul(skin,add(1.,st,'SUBTRACT'));shine=.12
            mx=new('Mix',data_type='RGBA',blend_type='MULTIPLY');L.new(hair,mx.inputs[0]);L.new(col,mx.inputs[6]);mx.inputs[7].default_value=(.20,.18,.175,1) if not NEAT[0] else (.42,.38,.36,1);cloth=add(cloth,hair,'SUBTRACT',True);L.new(mx.outputs[2],b.inputs['Base Color']);L.new(add(.5,mul(hair,shine),'SUBTRACT'),b.inputs['Specular IOR Level'])
        if r.key=='tess':                                                              # loose strands on her right side came out bare and beige: give them her hair colour, and calm the grey shine
            me=r.mesh[0].data;q=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',q);X,Y,Z=q[0::3],q[1::3],q[2::3];top=np.clip((Z-.862)/.006,0,1);va=(top*np.clip(np.maximum((-Y-.026)/.006,(.012-X)/.006),0,1),top*np.clip((.052-X)/.006,0,1));A_=[]
            for nm,v in zip(('strand','headtop'),va): at=me.attributes.new(nm,'FLOAT','POINT');at.data.foreach_set('value',v.astype(np.float32));A_.append(new('Attribute',attribute_name=nm).outputs['Fac'])
            bare=mul(mul(A_[0],band(sh.outputs[0],.47,.50,.72,.78)),band(hs.outputs[1],-2.,-1.,.42,.62));mx=new('Mix',data_type='RGBA');L.new(bare,mx.inputs[0]);L.new(col,mx.inputs[6]);mx.inputs[7].default_value=(.085,.026,.010,1);L.new(mx.outputs[2],b.inputs['Base Color'])
            hair=mul(A_[1],add(1.,mul(skin,add(1.,A_[0],'SUBTRACT')),'SUBTRACT'));cloth=add(cloth,hair,'SUBTRACT',True);L.new(add(.5,mul(hair,.46),'SUBTRACT'),b.inputs['Specular IOR Level'])
        L.new(mul(skin,.32),b.inputs['Subsurface Weight']);b.inputs['Subsurface Radius'].default_value=(1.,.34,.17);b.inputs['Subsurface Scale'].default_value=.0055/r.H;uv=new('TexCoord');n1=new('TexNoise');n1.inputs['Scale'].default_value=260;n1.inputs['Detail'].default_value=3;L.new(uv.outputs['UV'],n1.inputs['Vector']);n2=new('TexNoise');n2.inputs['Scale'].default_value=1100;n2.inputs['Detail'].default_value=2;L.new(uv.outputs['UV'],n2.inputs['Vector'])
        ro=b.inputs['Roughness'].links[0].from_socket;L.new(add(ro,mul(add(n1.outputs[0],-.5),.30),clamp=True),b.inputs['Roughness']);L.new(mul(cloth,.07),b.inputs['Sheen Weight']);b.inputs['Sheen Roughness'].default_value=.45
        nm=b.inputs['Normal'].links[0].from_socket;bp=new('Bump');bp.inputs['Distance'].default_value=.0010;L.new(add(mul(n2.outputs[0],cloth),mul(n1.outputs[0],mul(skin,.35))),bp.inputs['Height']);bp.inputs['Strength'].default_value=.45;L.new(nm,bp.inputs['Normal']);L.new(bp.outputs[0],b.inputs['Normal'])
    return r
LIPS=json.load(open(ROOT+'/lips.json')) if os.path.exists(ROOT+'/lips.json') else {}
def speak(r,n,lines):
    """lines: [(id,start)] spoken by this person in this shot"""
    a=np.zeros(n+4);b=np.zeros(n+4)
    for k,t in lines:
        for i,(x,y) in enumerate(LIPS[k]):
            f=int(round(t*FPS))+i+1
            if 0<=f<len(a): a[f]=max(a[f],x);b[f]=max(b[f],y)
    ky=r.mesh[0].data.shape_keys;act=bpy.data.actions.new('lips');sl=act.slots.new('KEY','lips');cb=act.layers.new('l').strips.new(type='KEYFRAME').channelbag(sl,ensure=True);ad=ky.animation_data_create();ad.action=act;ad.action_slot=sl
    for nm,v in (('jaw',a),('round',b)):
        ky.key_blocks[nm].slider_max=1.5;f=cb.fcurves.new(f'key_blocks["{nm}"].value');f.keyframe_points.add(len(v));co=np.empty(len(v)*2);co[0::2]=np.arange(len(v));co[1::2]=v;f.keyframe_points.foreach_set('co',co);f.keyframe_points.foreach_set('interpolation',[1]*len(v));f.update()
