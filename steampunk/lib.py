"""Set-building toolkit: true-scale materials, walls, pipes, lamps, doors, windows, props."""
import bpy,bmesh,math,os,json,random
import numpy as np
from mathutils import Vector as V,Matrix,Euler
ROOT=os.path.dirname(os.path.abspath(__file__));PH=os.environ.get('PH','/home/claude/film/ph');AS=ROOT+'/assets'
TEX=json.load(open(ROOT+'/tex.json'));R=random.Random(11);PI=math.pi
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);MATS.clear();PHC.clear();LIGHTS.clear()
MATS={};PHC={};LIGHTS=[];GAIN=8.
def link(o,parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    return o
# ---------------------------------------------------------------- materials
class T:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear();s.out=s.n('OutputMaterial')
    def n(s,k,**kw):
        o=s.t.nodes.new('ShaderNode'+k)
        for a,b in kw.items(): setattr(o,a,b)
        return o
    def l(s,a,b): s.t.links.new(a,b)
    def math(s,op,a,b=None,c=None,clamp=False):
        n=s.n('Math',operation=op,use_clamp=clamp)
        for i,x in enumerate((a,b,c)):
            if x is None: continue
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: s.l(x,n.inputs[i])
        return n.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        n=s.n('Mix',data_type='RGBA',blend_type=mode)
        for i,x in ((0,f),(6,a),(7,b)):
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            elif isinstance(x,(tuple,list)): n.inputs[i].default_value=(*x[:3],1)
            else: s.l(x,n.inputs[i])
        return n.outputs[2]
    def noise(s,scale,detail=4,rough=.55,vec=None,dist=0,w=None):
        n=s.n('TexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough;n.inputs['Distortion'].default_value=dist
        s.l(vec if vec is not None else s.obj(),n.inputs['Vector']);return n.outputs[0]
    def ramp(s,f,a,b,lo=0.,hi=1.):
        n=s.n('MapRange',interpolation_type='SMOOTHSTEP');s.l(f,n.inputs[0])
        for i,x in zip((1,2,3,4),(a,b,lo,hi)): n.inputs[i].default_value=x
        return n.outputs[0]
    def obj(s):
        if not hasattr(s,'_o'): s._o=s.n('NewGeometry').outputs['Position']
        return s._o
    def uv(s):
        if not hasattr(s,'_u'): s._u=s.n('UVMap').outputs[0]
        return s._u
    def img(s,path,vec,color=True,ext='REPEAT'):
        i=bpy.data.images.load(path,check_existing=True)
        if not color: i.colorspace_settings.name='Non-Color'
        n=s.n('TexImage',image=i,extension=ext);s.l(vec,n.inputs[0]);return n.outputs[0]
    def bsdf(s,**kw):
        n=s.n('BsdfPrincipled')
        for k,x in kw.items():
            k=k.replace('_',' ');i=n.inputs[k]
            if isinstance(x,(int,float)): i.default_value=x
            elif isinstance(x,(tuple,list)): i.default_value=(*x[:3],1)
            else: s.l(x,i)
        s.l(n.outputs[0],s.out.inputs[0]);s.b=n;return n
    def bump(s,h,strength=.3,dist=.004,normal=None):
        n=s.n('Bump');n.inputs['Strength'].default_value=strength;n.inputs['Distance'].default_value=dist;s.l(h,n.inputs['Height'])
        if normal is not None: s.l(normal,n.inputs['Normal'])
        return n.outputs[0]
def pbr(tex,tint=(1,1,1),val=1,sat=1,rmul=1,radd=0,bump=1,scale=1,rot=0,wet=0,dirt=.35,off=(0,0),key=None):
    """photo-scanned surface at its true size"""
    k=key or ('pbr',tex,tint,val,sat,rmul,radd,bump,scale,rot,wet,dirt)
    if k in MATS: return MATS[k]
    t=T(tex);d=TEX.get(tex,[2,2]);mp=t.n('Mapping');mp.inputs['Scale'].default_value=(1/d[0]/scale,1/d[-1]/scale,1);mp.inputs['Rotation'].default_value=(0,0,rot);mp.inputs['Location'].default_value=(*off,0);t.l(t.uv(),mp.inputs[0]);u=mp.outputs[0]
    P=f'{PH}/tex/{tex}_';c=t.img(P+'diff.jpg',u)
    h=t.n('HueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=val;t.l(c,h.inputs['Color']);c=t.mix(1.,h.outputs[0],tint,'MULTIPLY')
    big=t.noise(.55,3);med=t.noise(3.1,5,.6)
    c=t.mix(1.,c,t.mix(t.ramp(big,.32,.7),(1-dirt,1-dirt,1-dirt*1.05),(1.08,1.06,1.04)),'MULTIPLY')
    r=t.img(P+'rough.jpg',u,False) if os.path.exists(P+'rough.jpg') else t.math('ADD',med,.2)
    r=t.math('MULTIPLY_ADD',r,rmul,radd,True);r=t.math('ADD',r,t.math('MULTIPLY_ADD',med,.22,-.11),clamp=True)
    nrm=None
    if os.path.exists(P+'nor.jpg'):
        nm=t.n('NormalMap');nm.inputs['Strength'].default_value=bump;t.l(t.img(P+'nor.jpg',u,False),nm.inputs['Color']);nrm=nm.outputs[0]
    if wet:
        pud=t.ramp(t.noise(.42,4,.5),.60-wet*.12,.66-wet*.12);damp=t.ramp(med,.25,.65,.35,1.)
        c=t.mix(t.math('MULTIPLY',damp,wet*.75),c,t.mix(1.,c,(.42,.42,.45),'MULTIPLY'));r=t.math('MULTIPLY',r,t.math('MULTIPLY_ADD',damp,-.55*wet,1.));r=t.math('MULTIPLY_ADD',pud,t.math('SUBTRACT',.03,r),r)
        if nrm is not None:
            g=t.n('NewGeometry').outputs['Normal'];m=t.n('Mix',data_type='VECTOR');t.l(pud,m.inputs[0]);t.l(nrm,m.inputs[4]);t.l(g,m.inputs[5]);nrm=m.outputs[1]
        c=t.mix(pud,c,t.mix(1.,c,(.35,.35,.37),'MULTIPLY'))
    kw=dict(Base_Color=c,Roughness=r)
    if nrm is not None: kw['Normal']=nrm
    t.bsdf(**kw);MATS[k]=t.m;return t.m
def solid(name,color,rough=.5,metal=0,var=.25,bump=.0,nscale=9,dark=None,grime=.0,coat=0,sss=0,sheen=0):
    """painted, cast, metal or cloth surface with uneven roughness"""
    k=('solid',name)
    if k in MATS: return MATS[k]
    t=T(name);n1=t.noise(nscale,6,.6);n2=t.noise(nscale*5.3,3,.6)
    c=t.mix(t.ramp(n1,.3,.72),tuple(x*(1-var) for x in color),tuple(min(1,x*(1+var*.6)) for x in color))
    if dark: c=t.mix(t.ramp(n1,.52,.74,0,.85),c,dark)
    r=t.math('ADD',rough,t.math('MULTIPLY_ADD',n1,.3,-.15),clamp=True);r=t.math('ADD',r,t.math('MULTIPLY_ADD',n2,.16,-.08),clamp=True)
    kw=dict(Base_Color=c,Roughness=r,Metallic=metal)
    if bump: kw['Normal']=t.bump(n2,bump)
    if coat: kw['Coat_Weight']=coat
    if sheen: kw['Sheen_Weight']=sheen
    b=t.bsdf(**kw)
    if sss: b.inputs['Subsurface Weight'].default_value=sss
    MATS[k]=t.m;return t.m
def emit(color,strength,name='emit'):
    k=(name,color,strength)
    if k in MATS: return MATS[k]
    t=T(name);e=t.n('Emission');e.inputs[0].default_value=(*color,1);e.inputs[1].default_value=strength;t.l(e.outputs[0],t.out.inputs[0]);MATS[k]=t.m;return t.m
def image_mat(path,rough=.8,emis=0,val=1,tint=(1,1,1),key=None,bump=0,ext='EXTEND',scale=None,paper=False):
    k=key or ('img',path,rough,emis,val,scale)
    if k in MATS: return MATS[k]
    t=T('img');u=t.uv()
    if scale:
        mp=t.n('Mapping');mp.inputs['Scale'].default_value=(scale[0],scale[1],1);t.l(u,mp.inputs[0]);u=mp.outputs[0];ext='REPEAT'
    n=t.img(path,u,True,ext);c=t.mix(1.,n,tuple(x*val for x in tint),'MULTIPLY')
    if emis:
        e=t.n('Emission');t.l(c,e.inputs[0]);e.inputs[1].default_value=emis;t.l(e.outputs[0],t.out.inputs[0])
    else:
        kw=dict(Base_Color=c,Roughness=rough)
        if bump: kw['Normal']=t.bump(t.noise(60,4),bump,.002)
        t.bsdf(**kw)
    MATS[k]=t.m;return t.m
def glass(name='glass',rough=.02,tint=(1,1,1),dirt=.035):
    """cheap window pane: mostly see-through, mirror at flat angles, a little dusty"""
    k=('glass',name)
    if k in MATS: return MATS[k]
    t=T(name);tr=t.n('BsdfTransparent');tr.inputs[0].default_value=(*tint,1);g=t.n('BsdfGlossy');g.inputs['Roughness'].default_value=rough
    f=t.n('Fresnel');f.inputs[0].default_value=1.45;m=t.n('MixShader');t.l(f.outputs[0],m.inputs[0]);t.l(tr.outputs[0],m.inputs[1]);t.l(g.outputs[0],m.inputs[2])
    d=t.n('BsdfDiffuse');d.inputs[0].default_value=(.5,.47,.42,1);m2=t.n('MixShader');t.l(t.math('MULTIPLY',t.ramp(t.noise(4,6),.4,.75),dirt),m2.inputs[0]);t.l(m.outputs[0],m2.inputs[1]);t.l(d.outputs[0],m2.inputs[2]);t.l(m2.outputs[0],t.out.inputs[0]);MATS[k]=t.m;return t.m
def realglass(name='rglass',tint=(1,1,1),rough=.0,ior=1.46):
    k=('rg',name)
    if k in MATS: return MATS[k]
    t=T(name);t.bsdf(Base_Color=tint,Roughness=rough,IOR=ior,Transmission_Weight=1.);MATS[k]=t.m;return t.m
C=dict(
 copper=lambda:solid('copper',(.80,.40,.23),.30,1,.35,.12,7,(.20,.085,.05)),
 brass=lambda:solid('brass',(.72,.50,.22),.30,1,.3,.08,9,(.22,.13,.05)),
 brass_old=lambda:solid('brass_old',(.42,.29,.13),.42,1,.4,.15,8,(.10,.065,.03)),
 iron=lambda:solid('iron',(.035,.035,.037),.42,.25,.35,.25,12,(.05,.03,.02)),
 iron_rust=lambda:solid('iron_rust',(.05,.045,.04),.55,.4,.4,.35,10,(.13,.05,.025)),
 steel=lambda:solid('steel',(.45,.45,.45),.33,1,.25,.05,14,(.12,.1,.08)),
 green=lambda:solid('green',(.030,.042,.030),.38,0,.3,.15,6,(.012,.014,.012)),
 oak=lambda:pbr('dark_wood',(.44,.35,.30),1.08,.70,.75,.05,.9,1,0),
 oakh=lambda:pbr('dark_wood',(.36,.30,.27),1.,.62,.75,.05,.8,1,0),
 mahog=lambda:pbr('wood_table_001',(.85,.75,.7),1.15,.8,.7,.05,.8),
 bench=lambda:pbr('wood_table_worn',(.72,.66,.62),1.,.75,.9,.1,1.2),
 stone=lambda:pbr('concrete_wall_008',(.62,.60,.57),.85,.6,1,.05,1.4),
 porcelain=lambda:solid('porcelain',(.72,.69,.62),.12,0,.06,0,5,(.55,.48,.38),coat=.4),
 paper=lambda:solid('paper',(.62,.53,.39),.85,0,.18,.05,14),
 white=lambda:solid('white',(.68,.63,.54),.7,0,.1,.05,20),
 black=lambda:solid('black',(.012,.012,.012),.5,0,.2,0,10),
 leather=lambda:pbr('brown_leather',(.55,.5,.5),.8,.8,.8,.05,1,.6),
)
def M(n): return C[n]()
# ---------------------------------------------------------------- meshes
def cube_uv(bm,off=None,rot=False):
    uv=bm.loops.layers.uv.verify();o=off or (R.uniform(0,9),R.uniform(0,9))
    for f in bm.faces:
        n=f.normal;a=max(range(3),key=lambda i:abs(n[i]))
        for l in f.loops:
            p=l.vert.co;q=(p.y,p.z) if a==0 else (p.x,p.z) if a==1 else (p.x,p.y)
            l[uv].uv=(q[1]+o[0],q[0]+o[1]) if rot else (q[0]+o[0],q[1]+o[1])
def done(bm,mat,name='o',loc=(0,0,0),rot=(0,0,0),bevel=0,smooth=False,uv=True,parent=None,off=None,uvrot=False,seg=2):
    bm.normal_update()
    if bevel: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.is_manifold and e.calc_face_angle(0)>.5],offset=bevel,segments=seg,profile=.6,affect='EDGES',clamp_overlap=True);bm.normal_update()
    if uv: cube_uv(bm,off,uvrot)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();me.materials.append(mat)
    if smooth or bevel:
        me.shade_smooth()
        if hasattr(me,'set_sharp_from_angle'): me.set_sharp_from_angle(angle=.7)
    o=bpy.data.objects.new(name,me);o.location=loc;o.rotation_euler=rot;return link(o,parent)
def box(a,b,mat,bevel=.004,parent=None,off=None,uvrot=False,rot=None,name='box'):
    a,b=V(a),V(b);lo=V(map(min,a,b));hi=V(map(max,a,b));bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);s=hi-lo;c=(lo+hi)/2
    if rot:
        for v in bm.verts: v.co=V((v.co.x*s.x,v.co.y*s.y,v.co.z*s.z))
        return done(bm,mat,name,c,rot,min(bevel,min(s)*.3),parent=parent,off=off,uvrot=uvrot)
    for v in bm.verts: v.co=V((v.co.x*s.x,v.co.y*s.y,v.co.z*s.z))+c
    return done(bm,mat,name,bevel=min(bevel,min(s)*.3),parent=parent,off=off,uvrot=uvrot)
def plane(w,h,mat,loc=(0,0,0),rot=(0,0,0),parent=None,sub=0,fn=None,name='plane'):
    """w x h sheet in local XY, UV 0..1"""
    n=max(1,sub);bm=bmesh.new();uv=bm.loops.layers.uv.verify();vs=[[bm.verts.new(((i/n-.5)*w,(j/n-.5)*h,0)) for i in range(n+1)] for j in range(n+1)]
    for j in range(n):
        for i in range(n):
            f=bm.faces.new((vs[j][i],vs[j][i+1],vs[j+1][i+1],vs[j+1][i]))
            for l,(a,b) in zip(f.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))): l[uv].uv=(a/n,b/n)
    if fn:
        for v in bm.verts: v.co=V(fn(v.co.x,v.co.y))
    return done(bm,mat,name,loc,rot,uv=False,smooth=sub>0,parent=parent)
def lathe(prof,mat,loc=(0,0,0),rot=(0,0,0),seg=28,parent=None,name='lathe',scallop=0,scale=1):
    bm=bmesh.new();rings=[]
    for r,z in prof:
        k=1+(scallop*max(0,(z-prof[0][1])/(prof[-1][1]-prof[0][1]+1e-9))**4 if scallop else 0)
        rings.append([bm.verts.new(((r*(1+(k-1)*math.cos(6*2*PI*i/seg)))*math.cos(2*PI*i/seg)*scale,(r*(1+(k-1)*math.cos(6*2*PI*i/seg)))*math.sin(2*PI*i/seg)*scale,z*scale)) for i in range(seg)])
    for a,b in zip(rings,rings[1:]):
        for i in range(seg): bm.faces.new((a[i],a[(i+1)%seg],b[(i+1)%seg],b[i]))
    if prof[0][0]>1e-4: bm.faces.new(rings[0][::-1])
    if prof[-1][0]>1e-4 and not scallop: bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);return done(bm,mat,name,loc,rot,smooth=True,parent=parent)
def tube(pts,r,mat,bend=None,parent=None,res=5,name='tube',cyclic=False):
    """pipe through points with rounded corners"""
    pts=[V(p) for p in pts];bend=r*2.6 if bend is None else bend;Q=[]
    for i,p in enumerate(pts):
        if 0<i<len(pts)-1 and bend>0:
            a=(pts[i-1]-p);b=(pts[i+1]-p);k=min(bend,a.length*.48,b.length*.48);a=p+a.normalized()*k;b=p+b.normalized()*k
            for j in range(7):
                t=j/6;Q.append(a*(1-t)**2+p*2*t*(1-t)+b*t*t)
        else: Q.append(p)
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=res;cu.use_fill_caps=True
    s=cu.splines.new('POLY');s.points.add(len(Q)-1);s.use_smooth=True;s.use_cyclic_u=cyclic
    for q,p in zip(s.points,Q): q.co=(*p,1)
    cu.materials.append(mat);return link(bpy.data.objects.new(name,cu),parent)
def orient(d): return V(d).to_track_quat('Z','Y').to_euler()
def collar(p,d,r,mat,parent=None): return lathe([(r*1.0,-r*.55),(r*1.32,-r*.5),(r*1.36,0),(r*1.32,r*.5),(r*1.0,r*.55)],mat,p,orient(d),18,parent,'collar')
def pipe(pts,r,mat='copper',cm='copper',every=1.1,parent=None,wall=None):
    """copper run with collars at joints and brackets"""
    m=M(mat) if isinstance(mat,str) else mat;o=tube(pts,r,m,parent=parent);pts=[V(p) for p in pts]
    for a,b in zip(pts,pts[1:]):
        L=(b-a).length;d=(b-a)/max(L,1e-6);t=r*3.1
        while t<L-r*2.4:
            collar(a+d*t,d,r,M(cm),parent);t+=every*R.uniform(.75,1.25)
        if L>r*7: collar(b-d*r*3.1,d,r,M(cm),parent)
    return o
def ring(c,rad,r,mat,rot=(0,0,0),parent=None,n=40): 
    e=Euler(rot).to_matrix();return tube([V(c)+e@V((rad*math.cos(2*PI*i/n),rad*math.sin(2*PI*i/n),0)) for i in range(n)],r,mat,0,parent,cyclic=True,name='ring')
def wheel(c,n,rad,mat,parent=None,spokes=5,stem=.05):
    """hand valve facing direction n"""
    q=V(n).to_track_quat('Z','Y');c=V(c);m=q.to_matrix();a0=R.random()*2
    ring(c,rad,rad*.105,mat,q.to_euler(),parent,28)
    for i in range(spokes):
        a=a0+2*PI*i/spokes;tube([c,c+m@V((math.cos(a)*rad,math.sin(a)*rad,0))],rad*.075,mat,0,parent,3)
    lathe([(rad*.24,-stem),(rad*.24,rad*.12),(rad*.12,rad*.2)],mat,c,q.to_euler(),14,parent)
def dial_image():
    p=AS+'/dial.png'
    if os.path.exists(p): return p
    from PIL import Image,ImageDraw,ImageFont
    S=512;im=Image.new('RGB',(S,S),(206,196,170));d=ImageDraw.Draw(im);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',34)
    for i in range(51):
        a=math.radians(225-270*i/50);r0=.80 if i%5 else .72;d.line([S/2+S/2*r0*math.cos(a),S/2-S/2*r0*math.sin(a),S/2+S/2*.88*math.cos(a),S/2-S/2*.88*math.sin(a)],fill=(25,20,15),width=3 if i%5 else 6)
        if i%10==0: d.text((S/2+S/2*.57*math.cos(a),S/2-S/2*.57*math.sin(a)),str(i*2),font=f,fill=(25,20,15),anchor='mm')
    d.text((S/2,S*.72),'LBS',font=f,fill=(25,20,15),anchor='mm');im.save(p);return p
def gauge(c,n,rad,parent=None,ang=None,mat='brass_old',depth=.6):
    q=V(n).to_track_quat('Z','Y');e=q.to_euler();c=V(c);m=q.to_matrix();h=rad*depth
    lathe([(rad*.9,-h),(rad*1.05,-h*.8),(rad*1.05,h*.12),(rad*1.12,h*.25),(rad*1.08,h*.45),(rad*.95,h*.42),(rad*.93,h*.2)],M(mat),c,e,36,parent,'gauge')
    up=V((0,0,1));z=V(n).normalized();x=up.cross(z).normalized();rm=Matrix((x,z.cross(x),z)).transposed()
    plane(rad*1.92,rad*1.92,image_mat(dial_image(),.35),c+z*h*.16,rm.to_euler(),parent)
    a=math.radians(ang if ang is not None else R.uniform(-30,210));dr=rm@V((math.cos(a),math.sin(a),0));p=c+z*h*.27;tube([p-dr*rad*.2,p+dr*rad*.72],rad*.022,M('black'),0,parent,2);lathe([(rad*.09,0),(rad*.07,rad*.05)],M('brass'),p,e,12,parent)
def wall(p0,p1,h,mat,openings=(),thick=.24,z=0,back=None,name='wall',off=(0,0)):
    """wall whose visible face is on the left of p0->p1. openings: (u0,u1,z0,z1,arch_rise)"""
    p0,p1=V((*p0,0)),V((*p1,0));L=(p1-p0).length;d=(p1-p0)/L;n=V((-d.y,d.x,0));bm=bmesh.new();uv=bm.loops.layers.uv.verify();back=back or mat
    us=sorted({0,L,*[o[0] for o in openings],*[o[1] for o in openings]});zs=sorted({0,h,*[o[2] for o in openings],*[o[3] for o in openings]})
    def face(P,flip=False,uvs=None,mi=0):
        f=bm.faces.new([bm.verts.new(p0+d*u+V((0,0,z+w))-n*t) for u,w,t in (P[::-1] if flip else P)]);f.material_index=mi
        for l,(u,w,t) in zip(f.loops,(P[::-1] if flip else P)): l[uv].uv=(u+off[0]+t,w+z+off[1]) if uvs is None else (t+u*uvs,w+u*(1-uvs)+z)
    for a,b in zip(us,us[1:]):
        for c,e in zip(zs,zs[1:]):
            um,zm=(a+b)/2,(c+e)/2
            if any(o[0]<um<o[1] and o[2]<zm<o[3] for o in openings): continue
            face([(a,c,0),(b,c,0),(b,e,0),(a,e,0)],True);face([(a,c,thick),(b,c,thick),(b,e,thick),(a,e,thick)],False,mi=1)
    for o in openings:
        a,b,c,e=o[:4];k=o[4] if len(o)>4 else 0
        if k:
            N=14;A=[(a+(b-a)*i/N,e-k+k*math.sqrt(max(0,1-(2*i/N-1)**2))) for i in range(N+1)] if k>=(b-a)*.45 else [(a+(b-a)*i/N,e-k*(2*i/N-1)**2) for i in range(N+1)]
            for (x0,y0),(x1,y1) in zip(A,A[1:]):
                for t,fl in ((0,True),(thick,False)): face([(x0,y0,t),(x1,y1,t),(x1,e,t),(x0,e,t)],fl)
                face([(x0,y0,0),(x1,y1,0),(x1,y1,thick),(x0,y0,thick)],True)
            top=e-k
        else: top=e;face([(a,e,0),(b,e,0),(b,e,thick),(a,e,thick)],True)
        face([(a,c,0),(a,top,0),(a,top,thick),(a,c,thick)],True);face([(b,c,0),(b,top,0),(b,top,thick),(b,c,thick)],False)
        if c>0: face([(a,c,0),(b,c,0),(b,c,thick),(a,c,thick)],False)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.normal_update();me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();me.materials.append(mat);me.materials.append(back);return link(bpy.data.objects.new(name,me))
def slab(x0,y0,x1,y1,z,mat,up=True,rot=False,off=(0,0),name='slab'):
    bm=bmesh.new();v=[bm.verts.new(p) for p in ((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z))];bm.faces.new(v if up else v[::-1]);return done(bm,mat,name,off=off or (0,0),uvrot=rot)
PROF=dict(
 base=[(0,0),(.022,0),(.022,.13),(.014,.15),(.012,.17),(.0,.185)],
 basebig=[(0,0),(.03,0),(.03,.19),(.022,.21),(.022,.225),(.012,.245),(0,.26)],
 chair=[(0,-.05),(.012,-.045),(.02,-.02),(.04,-.012),(.048,.0),(.04,.014),(.018,.02),(0,.03)],
 pic=[(0,-.03),(.012,-.026),(.022,-.008),(.034,.0),(.03,.012),(0,.018)],
 crown=[(0,-.20),(.015,-.19),(.02,-.16),(.045,-.12),(.09,-.07),(.12,-.05),(.125,-.025),(.15,-.018),(.155,0),(0,0)],
 case=[(0,-.07),(.02,-.07),(.032,-.05),(.024,-.03),(.024,.02),(.036,.045),(.036,.07),(0,.07)])
def trim(p0,p1,z,prof,mat,parent=None,ext=0):
    """moulding along a wall, sticking out to the left of p0->p1"""
    p0,p1=V((*p0,0)),V((*p1,0));d=(p1-p0).normalized();n=V((-d.y,d.x,0));p0-=d*ext;p1+=d*ext;P=PROF[prof] if isinstance(prof,str) else prof;bm=bmesh.new()
    A=[bm.verts.new(p0+n*a+V((0,0,z+b))) for a,b in P];B=[bm.verts.new(p1+n*a+V((0,0,z+b))) for a,b in P];k=len(P)
    for i in range(k): bm.faces.new((A[i],B[i],B[(i+1)%k],A[(i+1)%k]))
    bm.faces.new(A[::-1]);bm.faces.new(B);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);o=done(bm,mat,'trim',parent=parent,uvrot=abs(d.y)>.5 and False);o.data.shade_smooth();o.data.set_sharp_from_angle(angle=.6);return o
def panelling(p0,p1,h,mat,w=.62,parent=None,board=False,skip=()):
    """wainscot: raised panels or tongue-and-groove boards, on the left of p0->p1"""
    p0,p1=V((*p0,0)),V((*p1,0));L=(p1-p0).length;d=(p1-p0)/L;n=V((-d.y,d.x,0));a=math.atan2(d.y,d.x)
    def bx(u0,u1,z0,z1,t0,t1,b=.004,m=mat):
        if any(s0<(u0+u1)/2<s1 for s0,s1 in skip): return
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
        for v in bm.verts: v.co=V(((v.co.x+.5)*(u1-u0)+u0,(v.co.y+.5)*(t1-t0)+t0,(v.co.z+.5)*(z1-z0)+z0))
        done(bm,m,'panel',p0,(0,0,a),b,parent=parent,uvrot=True)
    runs=[];u=0
    for s0,s1 in sorted(skip): runs.append((u,s0));u=s1
    runs.append((u,L))
    for u0,u1 in runs:
        if u1-u0<.05: continue
        q0,q1=p0+d*u0,p0+d*u1
        if board:
            k=max(1,round((u1-u0)/.11))
            for i in range(k): x=u0+(u1-u0)*i/k;bx(x+.0015,x+(u1-u0)/k-.0015,0,h,0,.018+R.uniform(-.001,.001),.004)
        else:
            bx(u0,u1,0,h,0,.012,0);k=max(1,round((u1-u0)/w));s=(u1-u0)/k
            bx(u0,u1,h-.10,h,.012,.03);bx(u0,u1,.0,.27,.012,.03)
            for i in range(k+1): x=u0+s*i;bx(max(u0,x-.05),min(u1,x+.05),.27,h-.10,.012,.03)
            for i in range(k):
                x=u0+s*i;bx(x+.065,x+s-.065,.285,h-.115,.012,.022,.003);bx(x+.115,x+s-.115,.335,h-.165,.012,.032,.009)
        trim(q0[:2],q1[:2],0,'base',mat,parent);trim(q0[:2],q1[:2],h,'chair',mat,parent)
# ---------------------------------------------------------------- lights and fittings
def light(kind,loc,energy,color=(1,.62,.30),size=.04,rot=(0,0,0),flick=0,name='L',spread=None,sizey=None,reach=None):
    energy*=GAIN;l=bpy.data.lights.new(name,kind);l.energy=energy;l.color=color
    if kind=='AREA':
        l.size=size
        if sizey: l.shape='RECTANGLE';l.size_y=sizey
        if spread: l.spread=spread
    else: l.shadow_soft_size=size
    if kind=='SPOT' and spread: l.spot_size=spread;l.spot_blend=.8
    if reach:                                                                      # a small flame: normal falloff, and nothing left of it past `reach` metres
        l.use_nodes=True;nt=l.node_tree;nt.nodes.clear();ou=nt.nodes.new('ShaderNodeOutputLight');em=nt.nodes.new('ShaderNodeEmission');lp=nt.nodes.new('ShaderNodeLightPath');em.inputs[0].default_value=(1,1,1,1)
        def mt(op,*a):
            n=nt.nodes.new('ShaderNodeMath');n.operation=op
            for i,v in enumerate(a): (nt.links.new(v,n.inputs[i]) if hasattr(v,'links') else setattr(n.inputs[i],'default_value',v))
            return n.outputs[0]
        nt.links.new(mt('POWER',mt('MAXIMUM',mt('SUBTRACT',1.,mt('POWER',mt('DIVIDE',lp.outputs['Ray Length'],reach),4.)),0.),2.),em.inputs[1]);nt.links.new(em.outputs[0],ou.inputs[0])
    o=bpy.data.objects.new(name,l);o.location=loc;o.rotation_euler=rot;link(o);LIGHTS.append((o,energy,flick,R.random()*99))
    if kind=='AREA': o.visible_glossy=name in ('undergap','gap24','gapspill');o.visible_camera=False
    return o
WARM=(1,.70,.43);AMBER=(1,.58,.27);WHITE=(1,.78,.54);MOON=(.42,.58,1)
def shade_mat(kind,s):
    k=('shade',kind,s)
    if k in MATS: return MATS[k]
    t=T('shade');col={'tulip':(1,.66,.33),'amber':(1,.42,.10),'green':(.42,.75,.18),'white':(1,.72,.42)}[kind]
    lw=t.n('LayerWeight');lw.inputs[0].default_value=.45;e=t.n('Emission');e.inputs[0].default_value=(*col,1);t.l(t.math('MULTIPLY_ADD',t.math('POWER',t.math('SUBTRACT',1,lw.outputs[1]),2.4),s*2.2,s*.30),e.inputs[1])
    g=t.n('BsdfGlossy');g.inputs['Roughness'].default_value=.18;g.inputs[0].default_value=(.6,.6,.6,1);m=t.n('MixShader');m.inputs[0].default_value=.12;t.l(e.outputs[0],m.inputs[1]);t.l(g.outputs[0],m.inputs[2]);t.l(m.outputs[0],t.out.inputs[0]);MATS[k]=t.m;return t.m
def noshadow(o): o.visible_shadow=False;return o
def flame(c,s=1,parent=None,power=60): return noshadow(lathe([(.001,0),(.007*s,.006*s),(.0085*s,.018*s),(.005*s,.036*s),(.0008,.055*s)],emit((1,.62,.25),power,'flame'),c,(0,0,0),12,parent,'flame'))
def sconce(c,n,watts=14,kind='tulip',parent=None,s=1,flick=.06,lit=True,pipeup=0):
    """gas wall lamp. c on the wall, n away from it"""
    c=V(c);n=V(n).normalized();b=M('brass_old');e=orient(n)
    lathe([(.062*s,0),(.062*s,.008*s),(.045*s,.016*s),(.03*s,.03*s),(.012*s,.05*s)],b,c,e,26,parent)
    q=c+n*.17*s+V((0,0,.02*s));tube([c+n*.03*s,c+n*.09*s-V((0,0,.055*s)),q-V((0,0,.065*s)),q],.0085*s,b,.05*s,parent,4)
    lathe([(.012*s,-.02*s),(.03*s,-.012*s),(.034*s,.0),(.026*s,.012*s),(.036*s,.024*s),(.036*s,.034*s)],b,q,(0,0,0),20,parent)
    P={'tulip':[(.034,.034),(.05,.055),(.056,.085),(.047,.125),(.043,.15),(.052,.178),(.064,.195)],'amber':[(.034,.034),(.06,.055),(.078,.09),(.074,.125),(.05,.155),(.042,.168),(.05,.185)],'white':[(.03,.034),(.045,.06),(.05,.09),(.036,.13),(.028,.17),(.03,.21)]}[kind]
    sh=noshadow(lathe([(r*s,z*s) for r,z in P],shade_mat(kind,3.2 if lit else .02),q,(0,0,0),36,parent,'shade',.13 if kind!='white' else 0))
    if lit:
        flame(q+V((0,0,.06*s)),s,parent,90);light('POINT',q+V((0,0,.10*s)),watts,AMBER if kind=='amber' else WARM,.045*s,flick=flick,name='sconce')
    if pipeup: pipe([c+V((0,0,.0))+n*.012,c+V((0,0,pipeup))+n*.012],.008,'brass_old','brass_old',.9,parent)
    return q
def knob(c,n,mat='brass',parent=None,r=.028):
    lathe([(r*.95,0),(r*.95,.006),(r*.4,.01),(r*.36,.035),(r*.85,.045),(r*1.05,.062),(r*.85,.08),(r*.3,.088)],M(mat),c,orient(n),22,parent,'knob')
def door(w,h,mat,style=6,t=.045,number=None,brass=True,glazed=False,both=True):
    """panel door in its own space: hinge at x=0, front face y=-t/2. returns the empty to swing"""
    e=link(bpy.data.objects.new('door',None));m=mat
    def bx(x0,x1,z0,z1,d,b=.004,mm=None,rot=True): return box((x0,-d/2,z0),(x1,d/2,z1),mm or m,b,e,uvrot=rot)
    st=.105;rows={6:[(.20,.86),(1.02,1.62),(1.70,h-.12)],4:[(.22,.92),(1.08,h-.13)],2:[(.22,.95)]}[style]
    rail=[0]+[z for r in rows for z in r]+[h]
    bx(0,st,0,h,t);bx(w-st,w,0,h,t);bx(w/2-.045,w/2+.045,rows[0][0],rows[-1][1],t-.001)
    for a,b in zip(rail[::2],rail[1::2]): bx(st,w-st,a,b,t-.0005,rot=False)
    for a,b in rows:
        for x0,x1 in ((st,w/2-.045),(w/2+.045,w-st)):
            bx(x0,x1,a,b,t*.35,0);bx(x0+.012,x1-.012,a+.012,b-.012,t*.55,.004);bx(x0+.05,x1-.05,a+.05,b-.05,t*.82,.010)
    if brass:
        for s in ((-1,1) if both else (-1,)):
            box((.03,s*t/2,.03),(w-.03,s*(t/2+.002),.19),M('brass_old'),.001,e);box((w-.085,s*t/2,.90),(w-.035,s*(t/2+.004),1.12),M('brass_old'),.002,e);knob((w-.06,s*(t/2+.004),1.03),(0,s,0),'brass',e)
        for z in (.25,h/2,h-.25): box((-.006,-t/2-.004,z-.05),(.012,t/2+.004,z+.05),M('brass_old'),.002,e)
    return e
def door24(w,h,t=.045):
    """the front door of number 24, drawn from the reference: six panels, brass 24, peephole, dial, letter slot, locks, kick plate. hinge at x=0, number side at y=-t/2"""
    e=link(bpy.data.objects.new('door24',None));wv=pbr('rosewood_veneer_02',(.30,.30,.25),1.,.80,.8,.04,1.,.9,0,dirt=.5);wd=pbr('rosewood_veneer_02',(.20,.19,.155),1.,.80,.8,.08,1.,.9,0,dirt=.45);br=M('brass_old');sw,mw=.125,.085;k=h/2.07
    rows=[(.19*k,.70*k),(.885*k,1.595*k),(1.70*k,1.955*k)];rail=[(0,rows[0][0]),(rows[0][1],rows[1][0]),(rows[1][1],rows[2][0]),(rows[2][1],h)]
    box((0,-t/2,0),(sw,t/2,h),wv,.004,e,uvrot=True);box((w-sw,-t/2,0),(w,t/2,h),wv,.004,e,uvrot=True)
    for a,b in rail: box((sw-.001,-t/2+.0006,a),(w-sw+.001,t/2-.0006,b),wv,.002,e)
    for a,b in rows:
        box((w/2-mw/2,-t/2+.0003,a-.001),(w/2+mw/2,t/2-.0003,b+.001),wv,.002,e,uvrot=True)
        for x0,x1 in ((sw,w/2-mw/2),(w/2+mw/2,w-sw)):
            box((x0,-t*.16,a),(x1,t*.16,b),wd,0,e,uvrot=True)
            for sg in (-1,1):
                y1=sg*t*.5;y0=sg*t*.16
                for q,r_ in ((.0,.013),(.013,.024)):                             # stepped moulding around each panel
                    d=y0+(y1-y0)*(.86 if q==0 else .45);lo,hi=min(y0,d),max(y0,d)
                    for A,B_ in (((x0+q,lo,a+q),(x0+r_,hi,b-q)),((x1-r_,lo,a+q),(x1-q,hi,b-q)),((x0+r_,lo,a+q),(x1-r_,hi,a+r_)),((x0+r_,lo,b-r_),(x1-r_,hi,b-q))): box(A,B_,wd,.0025,e,uvrot=True)
                lo,hi=min(y0,y1*.80),max(y0,y1*.80);box((x0+.046,lo,a+.046),(x1-.046,hi,b-.046),wv,.013,e,uvrot=True)
    f=-t/2;text('24',.125,M('brass'),(w/2,f-.004,1.648*k),(PI/2,0,0),e,.005)
    lathe([(.030,0),(.030,.006),(.024,.012),(.018,.010),(.016,.006)],br,(w/2,f,1.435*k),(PI/2,0,0),28,e);lathe([(.016,.004),(.010,.009),(0,.010)],M('black'),(w/2,f,1.435*k),(PI/2,0,0),20,e);gauge((w/2,f-.022,1.12*k),(0,-1,0),.040,e,ang=215)
    z=.79*k;box((w/2-.105,f-.004,z-.036),(w/2+.105,f+.001,z+.036),br,.002,e);box((w/2-.082,f-.0065,z-.018),(w/2+.082,f-.003,z+.018),solid('slot',(.10,.065,.025),.35,.8,.3,.1,8),.0015,e);[lathe([(.004,0),(.003,.0015),(0,.002)],M('brass'),(w/2+a*.095,f-.004,z+b*.026),(PI/2,0,0),8,e) for a in (-1,1) for b in (-1,1)]
    for z in (1.24*k,1.10*k): lathe([(.021,0),(.021,.007),(.013,.011),(.012,.018),(0,.019)],br,(w-.055,f,z),(PI/2,0,0),24,e);box((w-.0565,f-.0205,z-.008),(w-.0535,f-.018,z+.004),M('black'),0,e)
    for s in (-1,1): box((w-.078,s*t/2 if s>0 else f-.004,.86*k),(w-.032,s*t/2+.004 if s>0 else f,1.05*k),br,.0018,e);knob((w-.055,s*(t/2+.004),.965*k),(0,s,0),'brass_old',e,.029);box((.045,s*t/2 if s>0 else f-.0022,.025),(w-.045,s*t/2+.0022 if s>0 else f,.165*k),br,.001,e);[lathe([(.005,0),(.004,.002),(0,.0026)],M('brass'),(.06+i*(w-.12)/4,s*(t/2+.002),zz),(-s*PI/2 if s>0 else PI/2,0,0),8,e) for i in range(5) for zz in (.04,.15*k)]
    for z in (.27,h/2+.02,h-.25): box((-.010,-t/2-.005,z-.055),(.026,-t/2+.002,z+.055),M('brass'),.0015,e);lathe([(.0065,-.058),(.0065,.058),(0,.062)],M('brass'),(-.004,-t/2-.008,z),(0,0,0),12,e)
    return e
def text(s,size,mat,loc,rot,parent=None,ext=.004,font=None):
    c=bpy.data.curves.new('txt','FONT');c.body=s;c.size=size;c.extrude=ext;c.bevel_depth=ext*.3;c.align_x='CENTER';c.align_y='CENTER';c.materials.append(mat)
    f='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
    if os.path.exists(f): c.font=bpy.data.fonts.load(f,check_existing=True)
    o=bpy.data.objects.new('txt',c);o.location=loc;o.rotation_euler=rot;return link(o,parent)
def casing(p,yaw,w,h,mat,t=.24,parent=None,both=True,blocks=True):
    """door surround around an opening whose left foot is at p on the visible wall face, opening runs along yaw"""
    e=link(bpy.data.objects.new('casing',None),parent);e.location=p;e.rotation_euler=(0,0,yaw)
    for s,y in (((1,0),(-1,-t)) if both else ((1,0),)):
        for x0,x1 in ((-.13,0),(w,w+.13)):
            box((x0,y,0),(x1,y+s*.028,h+.0),mat,.004,e,uvrot=True);box((x0+.03,y,.2),(x1-.03,y+s*.036,h),mat,.008,e,uvrot=True);box((x0-.008,y,0),(x1+.008,y+s*.036,.2),mat,.004,e,uvrot=True)
        box((-.0,y,h),(w,y+s*.028,h+.13),mat,.004,e);box((0,y,h+.03),(w,y+s*.036,h+.10),mat,.008,e)
        for x0,x1 in ((-.138,.002),(w-.002,w+.138)): box((x0,y,h-.002),(x1,y+s*.042,h+.138),mat,.004,e)
        box((-.16,y,h+.138),(w+.16,y+s*.06,h+.165),mat,.006,e)
    box((-.0,-t,0),(.022,0,h),mat,.002,e,uvrot=True);box((w-.022,-t,0),(w,0,h),mat,.002,e,uvrot=True);box((0,-t,h-.022),(w,0,h),mat,.002,e);return e
def sash(p,yaw,w,h,mat,cols=3,rows=(2,2),depth=.12,view=None,vs=.5,parent=None,sill=True,frost=False,vz=0,vscale=1.):
    """sash window. p is the lower left corner of the opening on the visible wall face. view = picture outside"""
    e=link(bpy.data.objects.new('sash',None),parent);e.location=p;e.rotation_euler=(0,0,yaw);y=-depth
    for x0,x1 in ((0,.05),(w-.05,w)): box((x0,y-.09,0),(x1,y+.03,h),mat,.004,e,uvrot=True)
    box((0,y-.09,h-.05),(w,y+.03,h),mat,.004,e);box((0,y-.09,0),(w,y+.05,.045),mat,.004,e)
    H=(h-.095)/2;g=realglass('frost',(.8,.9,1),.28) if frost else glass('pane')
    for k,(z0,yy,nr) in enumerate(((.045,y,rows[1]),(.045+H,y-.045,rows[0]))):
        for x0,x1 in ((.05,.092),(w-.092,w-.05)): box((x0,yy-.02,z0),(x1,yy+.02,z0+H),mat,.003,e,uvrot=True)
        for a,b in ((z0,z0+.05),(z0+H-.04,z0+H)): box((.05,yy-.02,a),(w-.05,yy+.02,b),mat,.003,e)
        for i in range(1,cols): x=.092+(w-.184)*i/cols;box((x-.011,yy-.014,z0+.05),(x+.011,yy+.014,z0+H-.04),mat,.004,e,uvrot=True)
        for j in range(1,nr): z=z0+.05+(H-.09)*j/nr;box((.09,yy-.014,z-.011),(w-.09,yy+.014,z+.011),mat,.004,e)
        plane(w-.18,H-.09,g,(w/2,yy,z0+.05+(H-.09)/2),(PI/2,0,0),e)
    if sill: box((-.09,-depth+.02,-.05),(w+.09,.09,0),mat,.008,e)
    if view: noshadow(plane(4.3*vscale,4.3*vscale,image_mat(view,emis=vs,key=('view',view,vs)),(w/2,-4.2,h/2+vz),(PI/2,0,0),e))
    return e
def radiator(c,yaw,n=10,h=.75,mat='brass_old',parent=None):
    e=link(bpy.data.objects.new('rad',None),parent);e.location=c;e.rotation_euler=(0,0,yaw);m=M(mat);s=.062
    for i in range(n):
        x=(i-(n-1)/2)*s
        for y in (-.055,.055): tube([(x,y,.10),(x,y,h-.05)],.021,m,0,e,4)
        lathe([(.012,-.08),(.03,-.07),(.034,0),(.03,.07),(.012,.08)],m,(x,0,h-.04),(PI/2,0,0),14,e);lathe([(.012,-.08),(.03,-.07),(.034,0),(.03,.07),(.012,.08)],m,(x,0,.10),(PI/2,0,0),14,e)
    for x in (-(n-1)/2*s,(n-1)/2*s):
        for y in (-.05,.05): lathe([(.024,0),(.014,.02),(.017,.09)],m,(x,y,0),(0,0,0),12,e)
    X=(n-1)/2*s;tube([(-X-.02,0,.10),(X+.12,0,.10),(X+.12,0,0)],.014,M('copper'),None,e);wheel((X+.12,-.05,.12),(0,-1,0),.03,M('brass'),e);return e
def picture(c,n,w,h,img,parent=None,frame='brass_old',fw=.05,mat=None,tilt=.0,wire=0,mount=.0):
    c=V(c);z=V(n).normalized();x=V((0,0,1)).cross(z).normalized();rm=Matrix((x,z.cross(x),z)).transposed();e=link(bpy.data.objects.new('pic',None),parent);e.matrix_world=Matrix.Translation(c)@rm.to_4x4()@Matrix.Rotation(tilt,4,'Z');fm=M(frame)
    for x0,x1,y0,y1 in ((-w/2-fw,w/2+fw,h/2,h/2+fw),(-w/2-fw,w/2+fw,-h/2-fw,-h/2),(-w/2-fw,-w/2,-h/2,h/2),(w/2,w/2+fw,-h/2,h/2)): box((x0,y0,0),(x1,y1,.028),fm,.009,e)
    if mount: plane(w,h,M('white'),(0,0,.006),(0,0,0),e)
    plane(w-2*mount,h-2*mount,mat or image_mat(img,.45),(0,0,.009),(0,0,0),e)
    if wire:
        for s in (-1,1): tube([(s*w*.35,h/2+fw*.5,.005),(0,h/2+wire,.004)],.0016,M('black'),0,e,2)
    return e
def curtain(p,yaw,w,h,mat,folds=7,amp=.045,gather=.55,gz=.35,side=1,parent=None):
    """hanging cloth, pulled in at gz of its height towards the window edge"""
    N,K=90,40;bm=bmesh.new();ph=R.random()*6;G=[]
    for j in range(K+1):
        t=j/K;z=h*(1-t);g=1-(1-gather)*math.exp(-((z/h-gz)/.16)**2)-(.12*(1-gather) if z/h<gz else 0);row=[]
        for i in range(N+1):
            s=i/N;x=(s*g if side>0 else 1-(1-s)*g)*w;a=s*folds*2*PI+ph+.5*math.sin(3*t+s*4);row.append(bm.verts.new((x,amp*(.55+.45*g)*math.sin(a)+.012*math.sin(2.3*a+t*5),z)))
        G.append(row)
    uv=bm.loops.layers.uv.verify()
    for j in range(K):
        for i in range(N):
            f=bm.faces.new((G[j+1][i],G[j+1][i+1],G[j][i+1],G[j][i]))
            for l,(a,b) in zip(f.loops,((i,j+1),(i+1,j+1),(i+1,j),(i,j))): l[uv].uv=(a/N*w*2,h-b/K*h)
    return done(bm,mat,'curtain',p,(0,0,yaw),uv=False,smooth=True,parent=parent)
def cloth_mat(name,color,rough=.9,trans=.25,weave=900):
    k=('cloth',name)
    if k in MATS: return MATS[k]
    t=T(name);n=t.noise(4,5);c=t.mix(t.ramp(n,.3,.7),tuple(x*.7 for x in color),color);b=t.n('BsdfPrincipled');t.l(c,b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;b.inputs['Sheen Weight'].default_value=.10;t.l(t.bump(t.noise(weave,2),.25,.0008),b.inputs['Normal'])
    tr=t.n('BsdfTranslucent');t.l(c,tr.inputs[0]);m=t.n('MixShader');m.inputs[0].default_value=trans;t.l(b.outputs[0],m.inputs[1]);t.l(tr.outputs[0],m.inputs[2]);t.l(m.outputs[0],t.out.inputs[0]);MATS[k]=t.m;return t.m
def books(p,yaw,L,h=.24,d=.17,parent=None,lean=True):
    e=link(bpy.data.objects.new('books',None),parent);e.location=p;e.rotation_euler=(0,0,yaw);x=0;cols=((.13,.028,.02),(.085,.03,.018),(.03,.045,.03),(.05,.03,.02),(.02,.022,.035),(.16,.09,.045),(.10,.022,.02));gold=M('brass_old')
    while x<L-.02:
        w=R.uniform(.018,.05);hh=h*R.uniform(.72,1.);dd=d*R.uniform(.8,1.)
        if R.random()<.05: x+=R.uniform(.02,.07);continue
        i=R.randrange(len(cols));m=solid(f'book{i}',cols[i],.5,0,.35,.12,30,tuple(c*.4 for c in cols[i]));rt=R.uniform(.10,.2) if lean and R.random()<.09 else 0
        b=box((0,-dd,0),(w,0,hh),m,.004,e);b.location=(x,0,0);b.rotation_euler=(0,rt,0)
        if R.random()<.6:
            for z in (.2,.72,.8): g=box((-.0004,-dd-.0006,hh*z),(w+.0004,-dd+.004,hh*z+.004),gold,0,e);g.location=(x,0,0);g.rotation_euler=(0,rt,0)
        x+=w+.0015+rt*hh*.9
    return e
def paper(c,w=.21,h=.30,yaw=0,img=None,curl=.012,parent=None,mat=None):
    a,b=R.uniform(-1,1)*curl,R.uniform(-1,1)*curl;return plane(w,h,mat or (image_mat(img,.85) if img else M('paper')),c,(0,0,yaw),parent,6,lambda x,y:(x,y,.0015+abs(a)*(x/w*2)**2+abs(b)*(y/h*2)**2+.3*a*(x/w)*(y/h)))
def crumple(c,r=.035,parent=None):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r)
    for v in bm.verts: v.co*=R.uniform(.72,1.12)
    return done(bm,M('white'),'crumple',c,(R.random()*6,R.random()*6,0),parent=parent)
def scroll(a,b,r=.022,parent=None): 
    o=tube([a,b],r,M('paper'),0,parent,6);o.data.use_fill_caps=False;tube([a,b],r*.55,M('white'),0,parent,4);return o
# ---------------------------------------------------------------- scanned props
def _load(n):
    if n in PHC: return PHC[n]
    before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{PH}/models/{n}/{n}.gltf');new=[o for o in bpy.data.objects if o not in before];L=[]
    bpy.context.view_layer.update()
    for o in new:
        if o.type=='MESH' and not o.name.startswith('Icosphere'): L.append((o.name,o.data,o.matrix_world.copy()))
    for o in new: bpy.data.objects.remove(o)
    PHC[n]=L;return L
def tint(me,key,mul,sat=1,rmul=1):
    k=(me.name,key)
    if k in MATS: return MATS[k]
    m2=me.copy()
    for i,mt in enumerate(m2.materials):
        mt=mt.copy();m2.materials[i]=mt;nt=mt.node_tree
        for b in [x for x in nt.nodes if x.type=='BSDF_PRINCIPLED']:
            s=b.inputs['Base Color'];h=nt.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(*mul,1)
            if s.links: nt.links.new(s.links[0].from_socket,h.inputs['Color'])
            else: h.inputs['Color'].default_value=s.default_value
            nt.links.new(h.outputs[0],x.inputs[6]);nt.links.new(x.outputs[2],s)
    MATS[k]=m2;return m2
def ph(n,loc=(0,0,0),yaw=0,s=1,parts=None,mul=None,sat=1,rot=None,parent=None,recenter=False,hide=(),key=None):
    """place a scanned prop. parts: name fragments to keep"""
    L=[x for x in _load(n) if (not parts or any(p in x[0] for p in parts)) and not any(q in x[0] for q in hide)];W=Matrix.Translation(V(loc))@(Euler(rot).to_matrix().to_4x4() if rot else Matrix.Rotation(yaw,4,'Z'))@Matrix.Scale(s,4);out=[]
    if recenter:
        P=[m@V(c) for _,me,m in L for c in [me.vertices[i].co for i in range(0,len(me.vertices),max(1,len(me.vertices)//400))]];lo=V((min(p.x for p in P),min(p.y for p in P),min(p.z for p in P)));hi=V((max(p.x for p in P),max(p.y for p in P),0));W=W@Matrix.Translation(-V(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z)))
    for nm,me,m in L:
        o=bpy.data.objects.new(nm,tint(me,key or (mul,sat),mul or (1,1,1),sat) if (mul or sat!=1) else me);link(o,parent);o.matrix_world=(parent.matrix_world if parent else Matrix())@W@m;out.append(o)
    return out
def glb(path,key):
    """a model of the user's own, returned as loose parts"""
    before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=path);new=[o for o in bpy.data.objects if o not in before];e=link(bpy.data.objects.new(key,None))
    for o in new:
        if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
        elif o.parent is None: o.parent=e
    bpy.context.view_layer.update();return e
# ---------------------------------------------------------------- render
def setup(w=1920,h=1080,spp=64,bounces=6,seed=0,noise=.02,world=(.004,.006,.012)):
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=noise;c.adaptive_min_samples=max(8,spp//4);c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='FAST'
    c.max_bounces=bounces;c.diffuse_bounces=min(4,bounces);c.glossy_bounces=3;c.transmission_bounces=6;c.transparent_max_bounces=12;c.sample_clamp_indirect=2.5;c.sample_clamp_direct=0;c.blur_glossy=.8;c.caustics_reflective=False;c.caustics_refractive=False;c.use_light_tree=True;c.seed=seed;c.light_sampling_threshold=.01
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.fps=24;s.render.use_persistent_data=True;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    wd=bpy.data.worlds.new('w');s.world=wd;wd.node_tree.nodes['Background'].inputs[0].default_value=(*world,1);wd.node_tree.nodes['Background'].inputs[1].default_value=1;return s
def camera(loc,target,mm=35,roll=0,fstop=None,focus=None):
    c=bpy.data.cameras.new('cam');c.lens=mm;c.sensor_width=36;c.clip_start=.02;c.clip_end=400;o=link(bpy.data.objects.new('cam',c));o.location=loc;o.rotation_mode='QUATERNION';q=(V(target)-V(loc)).to_track_quat('-Z','Y');o.rotation_quaternion=q@Euler((0,0,roll)).to_quaternion()
    if fstop: c.dof.use_dof=True;c.dof.aperture_fstop=fstop;c.dof.focus_distance=(focus(0.) if callable(focus) else focus) or (V(target)-V(loc)).length
    bpy.context.scene.camera=o;return o
