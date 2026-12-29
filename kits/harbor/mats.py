"""All surfaces. Photo textures are divided by their own average, then multiplied by the color I want, so color stays under control."""
import bpy, os, json, numpy as np
A=os.environ.get('ASSETS','/home/claude/harbor/assets')
_avg={}
def lin(h):
    if not isinstance(h,str): return tuple(h)
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
def avg(p):
    if p not in _avg:
        import cv2
        a=cv2.imread(p); a=cv2.resize(a,(64,64),interpolation=cv2.INTER_AREA)[...,::-1]/255.; _avg[p]=(np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)).reshape(-1,3).mean(0)
    return _avg[p]
class N:
    def __init__(s,name):
        m=bpy.data.materials.new(name); m.use_nodes=True; s.m=m; s.t=m.node_tree; s.t.nodes.clear(); s.c={}
        s.out=s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s,ty,**k):
        x=s.t.nodes.new('ShaderNode'+ty)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def put(s,sock,v):
        if hasattr(v,'node'): s.l(v,sock)
        elif isinstance(v,str): sock.default_value=(*lin(v),1)
        elif isinstance(v,(tuple,list,np.ndarray)):
            v=tuple(float(q) for q in v); sock.default_value=v if len(sock.default_value)==len(v) else (*v,1)
        else: sock.default_value=v
    def math(s,op,a,b=0.,c=None,clamp=False):
        x=s.n('Math',operation=op,use_clamp=clamp); s.put(x.inputs[0],a); s.put(x.inputs[1],b)
        if c is not None: s.put(x.inputs[2],c)
        return x.outputs[0]
    def mul(s,a,b): return s.math('MULTIPLY',a,b)
    def add(s,a,b): return s.math('ADD',a,b)
    def sub(s,a,b): return s.math('SUBTRACT',a,b)
    def ss(s,v,a,b,to0=0.,to1=1.):
        x=s.n('MapRange',interpolation_type='SMOOTHSTEP'); s.put(x.inputs[0],v); s.put(x.inputs[1],a); s.put(x.inputs[2],b); s.put(x.inputs[3],to0); s.put(x.inputs[4],to1); return x.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('Mix',data_type='RGBA',blend_type=mode); s.put(x.inputs[0],f); s.put(x.inputs[6],a); s.put(x.inputs[7],b); return x.outputs[2]
    def mixf(s,f,a,b):
        x=s.n('Mix',data_type='FLOAT'); s.put(x.inputs[0],f); s.put(x.inputs[2],a); s.put(x.inputs[3],b); return x.outputs[0]
    def uv(s,name=None):
        k=('uv',name)
        if k not in s.c:
            x=s.n('UVMap'); 
            if name: x.uv_map=name
            s.c[k]=x.outputs[0]
        return s.c[k]
    def obj(s):
        if 'o' not in s.c: s.c['o']=s.n('TexCoord').outputs['Object']
        return s.c['o']
    def geo(s,k):
        if 'g' not in s.c: s.c['g']=s.n('NewGeometry')
        return s.c['g'].outputs[k]
    def sep(s,v):
        x=s.n('SeparateXYZ'); s.put(x.inputs[0],v); return x.outputs
    def attr(s,name,k='Fac'):
        x=s.n('Attribute',attribute_name=name); return x.outputs[k]
    def scale(s,v,sc,off=(0,0,0),rot=(0,0,0)):
        x=s.n('Mapping'); s.put(x.inputs[0],v); x.inputs[1].default_value=off; x.inputs[2].default_value=rot; x.inputs[3].default_value=sc if isinstance(sc,(tuple,list)) else (sc,)*3; return x.outputs[0]
    def noise(s,v,sc,det=3.,rough=.55,dist=0.,w=None):
        x=s.n('TexNoise'); s.put(x.inputs['Vector'],v); x.inputs['Scale'].default_value=sc; x.inputs['Detail'].default_value=det; x.inputs['Roughness'].default_value=rough; x.inputs['Distortion'].default_value=dist
        if w is not None: x.noise_dimensions='4D'; s.put(x.inputs['W'],w)
        return x.outputs[0]
    def img(s,file,v,box=False,data=False,interp='Linear',ext='REPEAT'):
        p=file if os.path.isabs(file) else f'{A}/{file}'
        im=bpy.data.images.load(p,check_existing=True)
        if data: im.colorspace_settings.name='Non-Color'
        x=s.n('TexImage',image=im,interpolation=interp,extension=ext)
        if box: x.projection='BOX'; x.projection_blend=.25
        s.put(x.inputs[0],v); return x.outputs[0]
    def tint(s,file,v,col,box=False,gain=1.):
        """photo detail with my color"""
        c=s.img(file,v,box); a=avg(f'{A}/{file}'); t=lin(col) if not hasattr(col,'node') else None
        if t is not None: return s.mix(1.,c,tuple(float(q/max(b,.01)*gain) for q,b in zip(t,a)),'MULTIPLY')
        d=s.mix(1.,c,tuple(float(gain/max(b,.01)) for b in a),'MULTIPLY'); return s.mix(1.,d,col,'MULTIPLY')
    def ramp(s,f,stops):
        x=s.n('ValToRGB'); s.put(x.inputs[0],f); e=x.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,c) in zip(e,stops): q.position=p; q.color=(*lin(c),1)
        return x.outputs[0]
    def bump(s,h,dist=.05,strength=1.,n=None):
        x=s.n('Bump'); x.inputs['Strength'].default_value=strength; x.inputs['Distance'].default_value=dist; s.put(x.inputs['Height'],h)
        if n is not None: s.l(n,x.inputs['Normal'])
        return x.outputs[0]
    def bsdf(s,col,rough=.8,n=None,spec=.5,metal=0.,**k):
        x=s.n('BsdfPrincipled'); s.put(x.inputs['Base Color'],col); s.put(x.inputs['Roughness'],rough); s.put(x.inputs['Metallic'],metal); s.put(x.inputs['Specular IOR Level'],spec)
        if n is not None: s.l(n,x.inputs['Normal'])
        for a,b in k.items(): s.put(x.inputs[a.replace('_',' ')],b)
        return x.outputs[0]
    def done(s,sh,cheap=None):
        """cheap: plain color used when the surface is only seen in bounced light or reflections"""
        if cheap is not None and not os.environ.get('NOCHEAP'):
            lp=s.n('LightPath'); d=s.n('BsdfDiffuse'); s.put(d.inputs[0],cheap); m=s.n('MixShader'); s.l(lp.outputs['Is Camera Ray'],m.inputs[0]); s.l(d.outputs[0],m.inputs[1]); s.l(sh,m.inputs[2]); sh=m.outputs[0]
        s.l(sh,s.out.inputs[0]); return s.m
M={}
def mat(f):
    def g(*a,**k):
        key=f.__name__+repr(a)+repr(sorted(k.items()))
        if key not in M: M[key]=f(*a,**k); M[key].name=f.__name__+'_'+'_'.join(str(q) for q in a)[:40]
        return M[key]
    return g
@mat
def rock(kind='near'):
    s=N('rock'); p=s.obj(); far=kind=='far'
    big=s.noise(p,.035,3); mid=s.noise(p,.16,4,.6)
    base=s.ramp(big,[(.30,'#a5856c'),(.44,'#c4a686'),(.56,'#cfb392'),(.70,'#bd9378')])
    base=s.mix(s.ss(mid,.52,.70,0,.55),base,'#9c8d80'); base=s.mix(s.ss(s.noise(p,.09,3),.55,.72,0,.5),base,'#c98f6e')
    c1=s.tint('t/rock_face_03_diff.jpg',s.scale(p,1/5.5),base,True); c2=s.tint('t/marble_cliff_05_diff.jpg',s.scale(p,1/9.,rot=(.3,.2,.5)),base,True)
    sel=s.ss(s.noise(p,.11,2),.42,.60); col=s.mix(sel,c1,c2)
    h=s.mixf(sel,s.img('t/rock_face_03_disp.jpg',s.scale(p,1/5.5),True,True),s.img('t/marble_cliff_05_disp.jpg',s.scale(p,1/9.,rot=(.3,.2,.5)),True,True))
    q=s.sep(p); streak=s.noise(s.scale(p,(.7,.7,.05)),1.,3); col=s.mix(s.ss(streak,.55,.75,0,.5),col,'#6b5a4c','MULTIPLY') if False else s.mix(s.ss(streak,.56,.74,0,.42),col,s.mix(1.,col,(.42,.38,.34),'MULTIPLY'))
    # damp dark band by the water
    wz=s.add(q[2],s.mul(s.sub(mid,.5),2.4)); wet=s.ss(wz,1.7,.5); col=s.mix(s.mul(wet,.8),col,s.mix(1.,col,(.30,.31,.24),'MULTIPLY'))
    pt=s.geo('Pointiness'); col=s.mix(s.ss(pt,.50,.42,0,.75),col,s.mix(1.,col,(.36,.31,.27),'MULTIPLY')); col=s.mix(s.ss(pt,.515,.60,0,.5),col,s.mix(.6,col,'#efdcc0'))
    # plants on ledges and tops
    nz=s.sep(s.geo('Normal'))[2]; g=s.mul(s.ss(s.add(nz,s.mul(s.sub(mid,.5),.7)),.60,.80),s.ss(q[2],2.5,7.))
    grass=s.mix(s.noise(p,1.7,4,.7),'#4c5a24','#8a8a42'); grass=s.mix(s.ss(s.noise(p,.35,3),.5,.68),grass,'#9b8560'); col=s.mix(g,col,grass)
    b=s.bump(h,.42 if not far else .9,.9); b=s.bump(s.noise(p,3.2,5,.65),.10,.5,b)
    sh=s.bsdf(col,s.mixf(wet,.88,.35),b,.35)
    if far: return s.done(sh,'#b89a7a')
    # sunlight thrown up from the water, dancing under the arches
    t=s.n('Value'); t.name=t.label='TIME'; r1=s.noise(p,.34,0,.5,1.2,s.mul(t.outputs[0],.16)); rd=s.math('ABSOLUTE',s.sub(r1,.5))
    net=s.math('EXPONENT',s.mul(rd,-28.)); gn=s.sep(s.geo('Normal'))[2]; low=s.mul(s.math('EXPONENT',s.mul(q[2],-1/20.)),s.ss(gn,.45,-.75)); k=s.mul(low,s.add(.20,s.mul(net,.55))); e=s.n('Emission'); s.put(e.inputs[0],s.mix(1.,col,(1.,.93,.74),'MULTIPLY')); s.put(e.inputs[1],k); ad=s.n('AddShader'); s.l(sh,ad.inputs[0]); s.l(e.outputs[0],ad.inputs[1]); return s.done(ad.outputs[0],'#b89a7a')
@mat
def ground():
    s=N('ground'); p=s.obj(); mid=s.noise(p,.3,4); g=s.mix(s.noise(p,2.2,5,.7),'#5a5c2c','#98905a'); d=s.tint('t/rocks_ground_02_diff.jpg',s.scale(p,1/3.),'#a08a68',True)
    col=s.mix(s.ss(mid,.45,.6),g,d); return s.done(s.bsdf(col,.95,s.bump(s.noise(p,3,6,.7),.15,.8),.2))
@mat
def stucco(col='#d07a5e',col2=None,under='#d3bb9c',peel=.5,seed=0):
    """old painted lime plaster: faded, peeling, streaked, dirty at the foot. UV in meters, v is height."""
    s=N('stucco'); col2=col2 or col; uv=s.uv(); u3=s.scale(uv,1.,(seed*3.17,seed*1.31,0)); r=s.n('ObjectInfo').outputs['Random']
    wn=s.n('CombineXYZ'); s.put(wn.inputs[2],s.mul(r,40.)); va=s.n('VectorMath',operation='ADD'); s.l(u3,va.inputs[0]); s.l(wn.outputs[0],va.inputs[1]); p=va.outputs[0]
    fade=s.noise(p,.33,4,.6); base=s.mix(s.ss(fade,.35,.68),col,col2)
    light=s.mix(.62,base,'#efe2cb'); base=s.mix(s.ss(s.noise(p,.8,5,.65),.50,.74,0,.62),base,light)
    paint=s.tint('t/red_plaster_weathered_diff.jpg',s.scale(uv,1/3.2),base)
    un=s.tint('t/damaged_plaster_diff.jpg',s.scale(uv,1/3.6,(seed*.37,.1,0)),under)
    pn=s.add(s.noise(p,.55,6,.62,.4),s.mul(s.sub(s.noise(p,3.5,4,.7),.5),.16)); a=.70-.09*peel
    pm=s.ss(pn,a,a+.018); col_=s.mix(pm,paint,un)
    v=s.sep(uv)[1]; streak=s.noise(s.scale(p,(2.6,.16,1.)),1.,4,.6); col_=s.mix(s.ss(streak,.53,.74,0,.40),col_,s.mix(1.,col_,(.52,.47,.42),'MULTIPLY'))
    foot=s.ss(s.add(v,s.mul(s.sub(s.noise(p,1.2,4),.5),1.6)),1.3,.05); col_=s.mix(s.mul(foot,.55),col_,s.mix(1.,col_,(.45,.42,.36),'MULTIPLY'))
    h=s.add(s.mul(s.img('t/red_plaster_weathered_disp.jpg',s.scale(uv,1/3.2),data=True),.35),s.mul(pm,-.55)); b=s.bump(h,.02,.8); b=s.bump(s.noise(p,.9,4),.05,.35,b)
    return s.done(s.bsdf(col_,s.mixf(pm,s.mixf(s.noise(p,2.,3),.62,.86),.93),b,.3),tuple(.5*a+.5*b for a,b in zip(lin(col),lin(col2))))
@mat
def trim(col='#d8c6a8',rough=.8):
    s=N('trim'); p=s.obj(); n1=s.noise(p,.7,4); c=s.tint('t/rock_boulder_cracked_diff.jpg' if False else 't/white_plaster_rough_01_diff.jpg',s.scale(p,1/2.3),s.mix(s.ss(n1,.35,.7),col,'#b9a488'),True)
    c=s.mix(.45,c,s.mix(s.ss(n1,.35,.7),col,'#bba78c')); c=s.mix(s.ss(s.noise(s.scale(p,(2.2,2.2,.25)),1.,4),.54,.76,0,.5),c,s.mix(1.,c,(.46,.42,.36),'MULTIPLY'))
    ao=s.n('AmbientOcclusion',samples=3) if False else None
    return s.done(s.bsdf(c,rough,s.bump(s.noise(p,9,5,.7),.012,.8),.35),tuple(.9*q for q in lin(col)))
@mat
def blocks(c1='#cdb497',c2='#d59a84',bw=.95,bh=.42,seed=0,green=1.):
    """dressed stone wall for quays. UV in meters."""
    s=N('blocks'); uv=s.uv(); w=s.noise(uv,.9,2); 
    va=s.n('VectorMath',operation='MULTIPLY_ADD'); s.l(uv,va.inputs[0]); va.inputs[1].default_value=(1,1,1); cx=s.n('CombineXYZ'); s.put(cx.inputs[0],s.mul(s.sub(w,.5),.10)); s.put(cx.inputs[1],s.mul(s.sub(s.noise(uv,1.4,2),.5),.05)); s.l(cx.outputs[0],va.inputs[2]); p=va.outputs[0]
    k=s.n('TexBrick',offset=.5,squash=1.); s.l(p,k.inputs['Vector']); k.inputs['Scale'].default_value=1.; k.inputs['Brick Width'].default_value=bw; k.inputs['Row Height'].default_value=bh; k.inputs['Mortar Size'].default_value=.014; k.inputs['Mortar Smooth'].default_value=.35; k.inputs['Bias'].default_value=0.
    s.put(k.inputs[1],(0,0,0)); s.put(k.inputs[2],(1,1,1)); s.put(k.inputs[3],(.5,.5,.5))
    rnd=k.outputs[0]; mort=k.outputs[1]; zone=s.ss(s.noise(s.scale(uv,(.10,.22,1),(seed,0,0)),1.,3),.42,.60)
    col=s.mix(zone,c1,c2); col=s.mix(s.mul(rnd,.55),col,s.mix(1.,col,(.72,.68,.66),'MULTIPLY')); col=s.mix(s.ss(s.noise(uv,.5,4),.52,.72,0,.5),col,'#e2d2b8')
    col=s.tint('t/worn_rock_natural_01_diff.jpg',s.scale(uv,1/2.7),col); col=s.mix(mort,col,s.mix(1.,col,(.50,.45,.40),'MULTIPLY'))
    z=s.sep(s.geo('Position'))[2]; wz=s.add(z,s.mul(s.sub(s.noise(uv,.8,4),.5),1.1)); wet=s.mul(s.ss(wz,1.15,.35),green); col=s.mix(wet,col,s.mix(s.noise(uv,2.,3),'#4d4a2a','#6e6338'))
    st=s.noise(s.scale(uv,(1.8,.14,1.)),1.,4); col=s.mix(s.ss(st,.55,.75,0,.45),col,s.mix(1.,col,(.45,.43,.38),'MULTIPLY'))
    h=s.add(s.mul(mort,-1.),s.add(s.mul(rnd,.25),s.mul(s.img('t/worn_rock_natural_01_disp.jpg',s.scale(uv,1/2.7),data=True),.7)))
    return s.done(s.bsdf(col,s.mixf(wet,.86,.42),s.bump(h,.03,.9),.35),tuple(.45*a+.45*b for a,b in zip(lin(c1),lin(c2))))
@mat
def paving(col='#cbb491',sc=3.4,seed=0):
    s=N('paving'); uv=s.uv(); n=s.noise(uv,.13,4); c=s.mix(s.ss(n,.35,.65),col,'#b89a78'); c=s.mix(s.ss(s.noise(uv,.35,4),.55,.7,0,.6),c,'#c9a48a')
    k=s.n('TexBrick',offset=.37,offset_frequency=2,squash=1.25,squash_frequency=3); w=s.n('VectorMath',operation='MULTIPLY_ADD'); s.l(uv,w.inputs[0]); w.inputs[1].default_value=(1,1,1); cx=s.n('CombineXYZ'); s.put(cx.inputs[0],s.mul(s.sub(s.noise(uv,.8,2),.5),.16)); s.put(cx.inputs[1],s.mul(s.sub(s.noise(s.scale(uv,1.,(9,4,0)),.8,2),.5),.12)); s.l(cx.outputs[0],w.inputs[2]); s.l(w.outputs[0],k.inputs['Vector'])
    k.inputs['Scale'].default_value=1.; k.inputs['Brick Width'].default_value=.82; k.inputs['Row Height'].default_value=.52; k.inputs['Mortar Size'].default_value=.016; k.inputs['Mortar Smooth'].default_value=.5
    s.put(k.inputs[1],(0,0,0)); s.put(k.inputs[2],(1,1,1)); s.put(k.inputs[3],(.5,.5,.5)); rnd,mort=k.outputs[0],k.outputs[1]
    c=s.mix(s.mul(rnd,.7),c,s.mix(1.,c,(.70,.66,.62),'MULTIPLY')); c=s.tint('t/worn_rock_natural_01_diff.jpg',s.scale(uv,1/2.3),c); c=s.mix(.35,c,s.tint('t/patio_tiles_diff.jpg',s.scale(uv,1/5.1),c)) if False else c
    c=s.mix(mort,c,s.mix(1.,c,(.38,.34,.29),'MULTIPLY')); m=s.mul(mort,s.ss(s.noise(uv,.4,3),.52,.66)); c=s.mix(m,c,'#5c5f30')
    h=s.add(s.mul(mort,-1.),s.add(s.mul(rnd,.35),s.mul(s.img('t/worn_rock_natural_01_disp.jpg',s.scale(uv,1/2.3),data=True),.45)))
    return s.done(s.bsdf(c,s.mixf(s.noise(uv,1.1,4),.55,.85),s.bump(h,.022,.9),.4),tuple(.8*q for q in lin(col)))
@mat
def tiles(kind='clay'):
    s=N('tiles'); r=s.attr('rnd'); p=s.obj(); n=s.noise(p,.5,4)
    if kind=='clay': c=s.ramp(r,[(0,'#9c4a2c'),(.25,'#c06238'),(.55,'#d27a48'),(.8,'#dd9562'),(1,'#a8573a')]); c=s.mix(s.ss(n,.5,.72,0,.55),c,'#8a6a4c'); ro=s.mixf(s.noise(p,6,3),.62,.9)
    else: c=s.ramp(r,[(0,'#1f5a72'),(.3,'#2f7d92'),(.6,'#3f93a4'),(.85,'#2a6b8e'),(1,'#5aa7ac')]); c=s.mix(s.ss(n,.54,.74,0,.5),c,'#7c8b7c'); ro=s.mixf(s.noise(p,5,3),.28,.62)
    c=s.mix(s.ss(s.noise(p,7,4,.7),.45,.75,0,.4),c,s.mix(1.,c,(.5,.45,.4),'MULTIPLY'))
    return s.done(s.bsdf(c,ro,s.bump(s.noise(p,22,3),.006,.6),.4),'#b8683f' if kind=='clay' else '#33809a')
@mat
def dome():
    s=N('dome'); uv=s.uv(); p=s.obj(); k=s.n('TexBrick',offset=0.); s.l(uv,k.inputs['Vector']); k.inputs['Scale'].default_value=1.; k.inputs['Brick Width'].default_value=.5; k.inputs['Row Height'].default_value=.42; k.inputs['Mortar Size'].default_value=.012; k.inputs['Mortar Smooth'].default_value=.4; s.put(k.inputs[1],(0,0,0)); s.put(k.inputs[2],(1,1,1)); s.put(k.inputs[3],(.5,.5,.5))
    c=s.ramp(k.outputs[0],[(0,'#2b8186'),(.5,'#3f9a9c'),(1,'#58b0ab')]); c=s.mix(s.ss(s.noise(p,.9,5),.5,.75,0,.6),c,'#8fb7a0'); c=s.mix(s.ss(s.noise(s.scale(p,(3,3,.5)),1.,4),.55,.75,0,.5),c,'#4a6455'); c=s.mix(s.mul(k.outputs[1],.7),c,'#23484a')
    return s.done(s.bsdf(c,s.mixf(s.noise(p,3,3),.30,.6),s.bump(s.mul(k.outputs[1],-1),.015,.8),.5))
@mat
def wood(col='#7a5238',sc=1.6,axis='x',rough=.7):
    s=N('wood'); uv=s.uv(); v=s.scale(uv,1/sc,rot=(0,0,1.5708 if axis=='y' else 0)); r=s.attr('rnd'); c=s.tint('t/weathered_planks_diff.jpg',v,col); c=s.mix(s.mul(r,.45),c,s.mix(1.,c,(.6,.55,.5),'MULTIPLY')); c=s.mix(s.ss(s.noise(s.obj(),1.5,4),.5,.75,0,.35),c,'#a08c74')
    return s.done(s.bsdf(c,rough,s.bump(s.img('t/weathered_planks_disp.jpg',v,data=True),.012,.9),.35))
@mat
def paint(col='#2f7f7c',rough=.55):
    s=N('paint'); p=s.obj(); c=s.mix(s.ss(s.noise(p,2.2,5,.65),.52,.72,0,.55),col,s.mix(.5,col,'#c9b79a')); return s.done(s.bsdf(c,rough,s.bump(s.noise(s.scale(p,(14,14,2)),1.,3),.004,.6),.4))
@mat
def iron():
    s=N('iron'); p=s.obj(); c=s.mix(s.ss(s.noise(p,6,4),.5,.7),'#1c1a19','#3c2a20'); return s.done(s.bsdf(c,.55,None,.5,.6))
@mat
def gold():
    s=N('gold'); return s.done(s.bsdf(s.mix(s.noise(s.obj(),4,3),'#c29343','#8e6a35'),.35,None,.5,1.))
@mat
def glass():
    s=N('glass'); p=s.obj(); uv=s.uv(); lit=s.attr('rnd'); g=s.n('Value'); g.name='LAMPS'; g.label='LAMPS'; g.outputs[0].default_value=0.
    b=s.bsdf(s.mix(s.noise(p,.6,2),'#10181d','#26343a'),.12,s.bump(s.noise(p,.8,2),.03,.25),.6); e=s.n('Emission'); s.put(e.inputs[0],'#ffb060'); s.put(e.inputs[1],s.mul(s.mul(s.ss(lit,.45,.52),g.outputs[0]),s.mixf(s.noise(p,1.3,2),.3,1.4)))
    a=s.n('AddShader'); s.l(b,a.inputs[0]); s.l(e.outputs[0],a.inputs[1]); return s.done(a.outputs[0])
@mat
def dark(col='#1d1714'):
    s=N('dark'); return s.done(s.bsdf(col,.9))
@mat
def mosaic(name='frieze',rough=.4):
    s=N('mosaic'); uv=s.uv(); c=s.img(f'img/{name}.png',uv); c=s.mix(.16,c,'#cbb795'); c=s.mix(s.ss(s.noise(s.obj(),.8,5,.65),.56,.70,0,.7),c,'#cdbb9c'); return s.done(s.bsdf(c,s.mixf(s.noise(s.obj(),2.,3),rough,.8),s.bump(c,.012,.5),.45))
@mat
def cloth(c1='#d9622f',c2=None,stripe=.36,rough=.9,trans=.45,rug=False):
    """awnings, flags, sails; light glows through"""
    s=N('cloth'); uv=s.uv(); 
    if rug: c=s.img('img/rug.png',uv)
    elif c2: c=s.mix(s.ss(s.math('PINGPONG',s.sep(uv)[0],stripe),stripe*.49,stripe*.51),c1,c2)
    else: c=s.mix(0.,c1,c1)
    c=s.mix(s.ss(s.noise(s.obj(),.9,4),.45,.75,0,.4),c,s.mix(.4,c,'#e8d9bd')); c=s.mix(s.ss(s.noise(s.obj(),3.,4),.55,.75,0,.3),c,s.mix(1.,c,(.55,.5,.45),'MULTIPLY'))
    d=s.n('BsdfDiffuse'); s.put(d.inputs[0],c); t=s.n('BsdfTranslucent'); s.put(t.inputs[0],c); b=s.bump(s.noise(s.scale(uv,(60,60,1)),1.,2),.002,.4); s.l(b,d.inputs[2]); m=s.n('MixShader'); m.inputs[0].default_value=trans; s.l(d.outputs[0],m.inputs[1]); s.l(t.outputs[0],m.inputs[2]); return s.done(m.outputs[0])
@mat
def sail(a='#c8452c',b='#e2893a',c='#8a2c4a',trans=.5):
    s=N('sail'); uv=s.uv(); q=s.sep(uv); n=s.noise(uv,.35,4); f=s.add(s.mul(q[1],.10),s.mul(s.sub(n,.5),.8)); col=s.ramp(s.add(f,.1),[(0,a),(.4,b),(.8,c),(1,a)])
    seam=s.ss(s.math('PINGPONG',q[0],.45),.02,.0); col=s.mix(s.mul(seam,.45),col,s.mix(1.,col,(.45,.4,.4),'MULTIPLY')); col=s.mix(s.ss(s.noise(uv,1.1,5),.5,.75,0,.35),col,'#e6cfae')
    d=s.n('BsdfDiffuse'); s.put(d.inputs[0],col); t=s.n('BsdfTranslucent'); s.put(t.inputs[0],col); bm=s.bump(s.add(s.mul(seam,.6),s.noise(uv,.9,3)),.05,.5); s.l(bm,d.inputs[2]); m=s.n('MixShader'); m.inputs[0].default_value=trans; s.l(d.outputs[0],m.inputs[1]); s.l(t.outputs[0],m.inputs[2]); return s.done(m.outputs[0])
@mat
def leaf(kind='green',trans=.35):
    P=dict(green=[(0,'#3f5f20'),(.4,'#63862f'),(.75,'#8aa33c'),(1,'#b0b452')],shrub=[(0,'#3a5c24'),(.5,'#678836'),(1,'#a3b058')],red=[(0,'#c02412'),(.35,'#e43c1a'),(.7,'#f4602a'),(1,'#fb9044')],pink=[(0,'#a5124f'),(.35,'#cf1f6a'),(.7,'#e24386'),(1,'#f07fae')],palm=[(0,'#365722'),(.5,'#5f7f2d'),(1,'#a3a04a')],ivy=[(0,'#345722'),(.5,'#5a8034'),(1,'#94aa4c')],violet=[(0,'#7a2f8c'),(.5,'#a950b0'),(1,'#d08ad0')])[kind]
    s=N('leaf'); r=s.attr('rnd'); c=s.ramp(r,P); 
    d=s.n('BsdfPrincipled'); s.put(d.inputs['Base Color'],c); d.inputs['Roughness'].default_value=.5; d.inputs['Specular IOR Level'].default_value=.35 if kind not in('red','pink','violet') else .15; t=s.n('BsdfTranslucent'); s.put(t.inputs[0],s.mix(.35,c,s.mix(1.,c,(1.5,1.35,.6) if kind not in('red','pink','violet') else (1.5,1.1,1.1),'MULTIPLY'))); m=s.n('MixShader'); m.inputs[0].default_value=trans; s.l(d.outputs[0],m.inputs[1]); s.l(t.outputs[0],m.inputs[2]); return s.done(m.outputs[0])
@mat
def bark(kind='tree'):
    s=N('bark'); uv=s.uv(); c=s.tint('t/palm_tree_bark_diff.jpg',s.scale(uv,(1/1.2,1/1.2,1)),'#8f7a62' if kind=='palm' else '#6f5a47'); return s.done(s.bsdf(c,.9,s.bump(s.img('t/palm_tree_bark_disp.jpg',s.scale(uv,(1/1.2,1/1.2,1)),data=True),.03,1.),.3))
@mat
def terracotta():
    s=N('terra'); p=s.obj(); c=s.mix(s.noise(p,2.,5),'#a85b3a','#c98055'); c=s.mix(s.ss(s.noise(p,3,4),.55,.7,0,.6),c,'#cbb29a'); return s.done(s.bsdf(c,.8,s.bump(s.noise(p,14,3),.005,.7),.35))
@mat
def flat(col='#888888',rough=.7):
    s=N('flat'); return s.done(s.bsdf(s.mix(s.ss(s.noise(s.obj(),4,3),.4,.7,0,.35),col,s.mix(1.,col,(.6,.58,.55),'MULTIPLY')),rough))
@mat
def rnd_ramp(name,*stops):
    s=N(name); return s.done(s.bsdf(s.ramp(s.attr('rnd'),[(i/max(1,len(stops)-1),c) for i,c in enumerate(stops)]),.5,None,.4))
@mat
def lampglow():
    s=N('lampglow'); g=s.n('Value'); g.name='LAMPS'; g.label='LAMPS'; g.outputs[0].default_value=0.; e=s.n('Emission'); s.put(e.inputs[0],'#ffb25a'); s.put(e.inputs[1],s.add(s.mul(g.outputs[0],9.),.25)); b=s.bsdf('#e8c890',.2); a=s.n('AddShader'); s.l(b,a.inputs[0]); s.l(e.outputs[0],a.inputs[1]); return s.done(a.outputs[0])
