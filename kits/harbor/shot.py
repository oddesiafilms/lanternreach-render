"""Camera, light, sky, frame rendering and the film finish."""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, math
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter1d, gaussian_filter
import layout as L, mats as MT
ROOT=os.environ.get('HARBOR','/home/claude/harbor'); A=MT.A
_P=None
TL=L.K[4][0]      # the moment the camera leaves the boat
def path():
    """smooth camera for every frame: position, look, angle of view"""
    global _P
    if _P is None:
        t=np.array([k[0] for k in L.K],float); pad=8*L.FPS; T=np.arange(-pad,L.NF+pad)/L.FPS; o=[]
        for j,sg in((1,20),(2,26),(3,40)):
            v=np.array([np.atleast_1d(k[j]) for k in L.K],float); f=CubicSpline(t,v,axis=0,bc_type='natural') if j==1 else PchipInterpolator(t,v,axis=0); y=f(np.clip(T,0,L.DUR)); d0=(f(.01)-f(0))/.01; d1=(f(L.DUR)-f(L.DUR-.01))/.01; y+=np.where(T<0,T,0)[:,None]*d0+np.where(T>L.DUR,T-L.DUR,0)[:,None]*d1; o.append(gaussian_filter1d(y,sg,axis=0)[pad:-pad])
        # turn the head smoothly: the view direction is eased as angles, not as a point
        f0=lambda j:PchipInterpolator(t,np.array([np.atleast_1d(k[j]) for k in L.K],float),axis=0)(np.clip(T,0,L.DUR)); d=f0(2)-CubicSpline(t,np.array([k[1] for k in L.K],float),axis=0,bc_type='natural')(np.clip(T,0,L.DUR)); ya=np.unwrap(np.arctan2(d[:,0],d[:,1])); pi_=np.arctan2(d[:,2],np.hypot(d[:,0],d[:,1])); ya=gaussian_filter1d(ya,50,mode='nearest')[pad:-pad]; pi_=gaussian_filter1d(pi_,44,mode='nearest')[pad:-pad]; o[1]=o[0]+30*np.stack([np.sin(ya)*np.cos(pi_),np.cos(ya)*np.cos(pi_),np.sin(pi_)],1)
        _P=o
    return _P
def cam(f):
    P,Q,F=path(); i=np.clip(f,0,L.NF-1); a=int(i); b=min(a+1,L.NF-1); w=i-a; return P[a]*(1-w)+P[b]*w,Q[a]*(1-w)+Q[b]*w,float(F[a][0]*(1-w)+F[b][0]*w)
def sway(t,p):
    """tiny living movement: boat rocking first, later a slow drift"""
    b=np.clip((TL+4-t)/9,0,1 if L.HERO else (TL+4-845/24)/9); n=lambda s,f:np.sin(t*f*6.283+s)*.6+np.sin(t*f*1.73*6.283+s*2.1)*.4
    return np.array([n(1,.09)*.05,n(2,.07)*.04,n(3,.16)*.07*b+n(4,.08)*.025]),math.radians(n(5,.115)*1.15*b+n(6,.05)*.25),math.radians(n(7,.14)*.55*b)
def setup_world():
    W=bpy.data.worlds.new('sky'); bpy.context.scene.world=W; W.use_nodes=True; nt=W.node_tree; nt.nodes.clear()
    class Z(MT.N):
        def __init__(s): s.t=nt; s.c={}; s.out=nt.nodes.new('ShaderNodeOutputWorld')
    s=Z(); d=s.n('TexCoord').outputs['Generated']; n=s.n('VectorMath',operation='NORMALIZE'); s.l(d,n.inputs[0]); q=s.sep(n.outputs[0]); R=s.n('Value'); R.name='ROT'; R.outputs[0].default_value=0.; T=s.n('Value'); T.name='DUSK'; T.outputs[0].default_value=0.; k=T.outputs[0]
    # u of the sun in the photo is .6128 -> put it at SKYSUN
    a=s.math('ARCTAN2',q[0],q[1]); u=s.math('FRACT',s.add(s.math('DIVIDE',s.sub(a,math.radians(L.SKYSUN)),2*math.pi),s.add(.6128,R.outputs[0]))); el=s.math('ARCSINE',s.math('MAXIMUM',q[2],.0005)); v=s.math('DIVIDE',el,math.pi/2); c=s.n('CombineXYZ'); s.put(c.inputs[0],u); s.put(c.inputs[1],v)
    im=bpy.data.images.load(f'{A}/sky/sky.exr'); x=s.n('TexImage',image=im,extension='EXTEND',interpolation='Linear'); s.l(c.outputs[0],x.inputs[0]); col=x.outputs[0]
    sun=az=L.az(L.SKYSUN); dt=s.n('VectorMath',operation='DOT_PRODUCT'); s.l(n.outputs[0],dt.inputs[0]); dt.inputs[1].default_value=(sun[0],sun[1],.04); near=s.ss(dt.outputs[1],-.3,1.)
    # day look -> dusk look, by height and by closeness to the sun
    day=s.mix(s.ss(v,.0,.45),s.mix(near,(1.08,1.0,.94),(1.22,1.0,.74)),(.86,.98,1.16)); dusk_h=s.mix(near,(1.20,.88,.90),(1.34,.93,.68)); dusk=s.mix(s.ss(v,.02,.55),dusk_h,(.98,.80,1.06)); g=s.mix(k,day,dusk); col=s.mix(1.,col,g,'MULTIPLY')
    hs=s.n('HueSaturation'); s.put(hs.inputs['Color'],col); s.put(hs.inputs['Saturation'],s.mixf(k,1.18,1.12)); col=hs.outputs[0]
    bg=s.n('Background'); s.put(bg.inputs[0],col); S=s.n('Value'); S.name='SKYGAIN'; S.outputs[0].default_value=1.; s.l(S.outputs[0],bg.inputs[1]); s.l(bg.outputs[0],s.out.inputs[0]); W.cycles.sampling_method='MANUAL'; W.cycles.sample_map_resolution=1024
def setup(scene=None):
    S=bpy.context.scene; S.render.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'; c.max_bounces=7; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=5; c.transparent_max_bounces=10; c.volume_bounces=0; c.sample_clamp_indirect=3.; c.sample_clamp_direct=30.; c.caustics_reflective=False; c.caustics_refractive=False; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.adaptive_min_samples=8; c.blur_glossy=.8; c.use_light_tree=True; S.render.use_persistent_data=True; c.debug_bvh_type='DYNAMIC_BVH'; S.render.film_transparent=False; S.view_settings.view_transform='Raw' if 'Raw' in [i.name for i in S.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    # sunlight thrown back from the bright town onto the shaded west quay
    from mathutils import Vector
    al=bpy.data.lights.new('bounce','AREA'); al.shape='RECTANGLE'; al.size,al.size_y=46,22; al.energy=5200; al.color=(1.,.80,.60); ao=bpy.data.objects.new('bounce',al); ao.location=(-2,-14,17); ao.rotation_euler=(Vector((-66,-22,8))-Vector((-2,-14,17))).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(ao); ao.visible_glossy=False; ao.visible_camera=False; ao.visible_transmission=False
    S.render.use_motion_blur=False; S.render.threads_mode='AUTO'; vl=S.view_layers[0]; vl.use_pass_z=True; vl.use_pass_combined=True
    s=S.render.image_settings
    try: s.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    s.file_format='OPEN_EXR_MULTILAYER'; s.color_depth='16'; s.exr_codec='ZIP'
    cd=bpy.data.cameras.new('cam'); cd.sensor_width=36; cd.clip_start=.05; cd.clip_end=30000; o=bpy.data.objects.new('cam',cd); S.collection.objects.link(o); S.camera=o
    
    for m in bpy.data.materials:
        try: m.cycles.emission_sampling='NONE'
        except Exception: pass
    c.use_fast_gi=True; c.fast_gi_method='REPLACE'; c.ao_bounces_render=1; bpy.context.scene.world and None
    l=bpy.data.lights.new('sun','SUN'); l.angle=math.radians(1.1); so=bpy.data.objects.new('sun',l); S.collection.objects.link(so); setup_world(); return S
def place(f,S):
    from mathutils import Matrix,Vector
    t=f/L.FPS; p,q,fov=cam(f); d,roll,pit=sway(t,p); p=p+d; o=S.camera; v=Vector(q-p); R=v.to_track_quat('-Z','Y').to_matrix().to_4x4()@Matrix.Rotation(roll,4,'Z')@Matrix.Rotation(pit,4,'X'); o.matrix_world=Matrix.Translation(Vector(p))@R; o.data.angle=math.radians(fov); fw=-(R.to_3x3()@Vector((0,0,1))); return p,np.array(fw),math.atan2(fw.x,fw.y),t
def light(t,S):
    a,el=L.sun(t); k=np.clip(t/L.DUR,0,1); so=bpy.data.objects['sun']; from mathutils import Vector
    d=np.array([np.sin(np.radians(a))*np.cos(np.radians(el)),np.cos(np.radians(a))*np.cos(np.radians(el)),np.sin(np.radians(el))]); so.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler()
    w=k**1.1; c=np.array([1.,.80,.56])*(1-w)+np.array([1.,.66,.38])*w; so.data.color=c; so.data.energy=6.4*(1-w)+7.2*w; N=S.world.node_tree.nodes; dusk=float(np.clip((t/L.DUR-.36)/.56,0,1)); dusk=dusk*dusk*(3-2*dusk); N['DUSK'].outputs[0].default_value=.12+.88*dusk; N['SKYGAIN'].outputs[0].default_value=1.0*(1-dusk)+.88*dusk; lamps=float(np.clip((t/L.DUR-.50)/.22,0,1)); 
    for m in bpy.data.materials:
        if m.node_tree:
            for nn,val in(('TIME',t),('LAMPS',lamps)):
                x=m.node_tree.nodes.get(nn)
                if x: x.outputs[0].default_value=val
    p=np.array(S.camera.matrix_world.translation)
    for o in S['lamps_'] if 'lamps_' in S else [q for q in bpy.data.objects if q.type=='LIGHT' and q.data.name.startswith('lamp')]:
        on=lamps>.03 and np.linalg.norm(np.array(o.location)-p)<48; o.hide_render=not on
        if on: o.data.energy=o.data['e']*lamps*float(np.clip((48-np.linalg.norm(np.array(o.location)-p))/14,0,1))
    return d,c,dusk
_H=None
def horizon(azm,dusk):
    """sky color just above the horizon in any direction, so haze and sky meet without a seam"""
    global _H
    if _H is None:
        import OpenEXR; a=OpenEXR.File(f'{A}/sky/sky.exr').channels()['RGB'].pixels.astype(np.float32); n=a.shape[0]; r=np.minimum(a[int(n*.93):int(n*.99)],8).mean(0); r=r.reshape(512,-1,3).mean(1); r=gaussian_filter1d(r,9,axis=0,mode='wrap'); u=.6128+(np.radians(np.arange(720)*.5-180)-math.radians(L.SKYSUN))/(2*math.pi); x=(u%1)*512-.5; i=np.floor(x).astype(int); f=(x-i)[:,None]; _H=r[i%512]*(1-f)+r[(i+1)%512]*f
    d=np.arange(720)*.5-180; c=np.cos(np.radians(d-L.SKYSUN)); q=np.clip((c+.3)/1.3,0,1); near=(q*q*(3-2*q))[:,None]; day=np.array([1.08,1.,.94])*(1-near)+np.array([1.22,1.,.74])*near; dk=np.array([1.20,.88,.90])*(1-near)+np.array([1.34,.93,.68])*near; C=_H*(day*(1-dusk)+dk*dusk); m=C.max(1,keepdims=True); C=m+(C-m)*(1.18*(1-dusk)+1.12*dusk); C=np.maximum(C,0); x=(np.degrees(azm)+180)*2; i=np.floor(x).astype(int); f=(x-i)[...,None]; return (C[i%720]*(1-f)+C[(i+1)%720]*f)*1.
def shutter(rgb,z,f,S,n=9):
    """half-frame blur from the camera's own movement (the world is still, the lens is not)"""
    import cv2
    if f<846: return rgb
    amt=float(np.clip((f-845)/75,0,1)); amt=amt*amt*(3-2*amt) # eases in once the boat has left the picture
    H,W=z.shape; tx=math.tan(S.camera.data.angle/2); ty=tx*H/W; M=np.array(S.camera.matrix_world); d=np.minimum(z,2e4); X=((np.arange(W)+.5)/W*2-1)[None]*tx*d; Y=(1-(np.arange(H)+.5)/H*2)[:,None]*ty*d; P=np.stack([X,Y,-d],-1)@M[:3,:3].T+M[:3,3]; uv=[]
    for e in(-.25,.25):
        place(min(max(f+e,0),L.NF-1),S); m=np.array(S.camera.matrix_world); t1=math.tan(S.camera.data.angle/2); q=(P-m[:3,3])@m[:3,:3]; w=np.maximum(-q[...,2],.05); uv.append(np.stack([(q[...,0]/w/t1+1)*W/2-.5,(1-q[...,1]/w/(t1*H/W))*H/2-.5],-1))
    place(f,S); v=(uv[1]-uv[0])*amt; v*=np.minimum(1,26/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6)); g=np.stack(np.meshgrid(np.arange(W),np.arange(H)),-1).astype(np.float32); o=np.zeros_like(rgb); src=np.minimum(rgb,40).astype(np.float32)
    for k in np.linspace(-.5,.5,n): m=(g+v*k).astype(np.float32); o+=cv2.remap(src,m,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return o/n
def finish(rgb,z,f,S,fw,sund,dusk,seed=0):
    """haze, glow, film curve, grain. rgb linear, z distance"""
    H,W=z.shape; o=S.camera; M=np.array(o.matrix_world)[:3,:3]; tx=math.tan(o.data.angle/2); ty=tx*H/W; X=(np.arange(W)+.5)/W*2-1; Y=1-(np.arange(H)+.5)/H*2; dx=X[None]*tx*np.ones((H,1)); dy=(Y*ty)[:,None]*np.ones((1,W)); n=np.sqrt(dx*dx+dy*dy+1); D=np.stack([dx/n,dy/n,-1/n],-1)@M.T; sky=z>2e4; dist=np.where(sky,1e5,z*n if False else z)
    g=L.az(L.SKYSUN); cs=np.clip(D@g,-1,1); toward=np.clip(cs*.5+.5,0,1)**3
    ch=float(o.matrix_world[2][3]); hz=ch+D[...,2]*np.minimum(dist,6000); beta=1/2900.; hs=60.; dh=np.where(np.abs(hz-ch)<1.,1.,hz-ch); av=np.where(np.abs(hz-ch)<1.,np.exp(-ch/hs),hs*(np.exp(-ch/hs)-np.exp(-np.clip(hz,-5,None)/hs))/dh); fog=1-np.exp(-beta*np.minimum(dist,9000)*np.clip(av,.03,1.)); fog=np.where(sky,.94*np.exp(-np.clip(np.degrees(np.arcsin(np.clip(D[...,2],-1,1))),0,90)/1.7),fog)
    fc=horizon(np.arctan2(D[...,0],D[...,1]),dusk); rgb=rgb*(1-fog[...,None])+fc*fog[...,None]
    from scipy.interpolate import PchipInterpolator as _PI; ev=float(_PI([a for a,_ in L.EV],[b for _,b in L.EV])(np.clip(f/L.FPS,0,L.DUR))); ex=1.30*(1-dusk)+1.34*dusk; ex*=2**ev; x=np.clip(rgb*ex*.80,0,60)
    # glow from bright parts only
    import cv2
    L_=x.max(-1,keepdims=True); br=x*np.clip((L_-1.6)/np.maximum(L_,1e-4),0,1); br=np.minimum(br,8).astype(np.float32); s=cv2.resize(br,(W//4,H//4),interpolation=cv2.INTER_AREA); u=W/1920; gl=.55*cv2.GaussianBlur(s,(0,0),3.*u)+.30*cv2.GaussianBlur(s,(0,0),12*u)+.15*cv2.GaussianBlur(s,(0,0),42*u); x=x+cv2.resize(gl,(W,H))*.13
    r2=(X[None]**2+(Y[:,None])**2*.5); x=x*(1-.15*r2**1.2)[...,None]
    # film curve (Hable-like shoulder per channel with a little cross talk)
    x=x@np.array([[.94,.035,.025],[.03,.94,.03],[.02,.05,.93]]).T; a,b,c_,d,e=2.51,.03,2.43,.59,.14; y=x*.62; y=np.clip((y*(a*y+b))/(y*(c_*y+d)+e),0,1)
    y=np.where(y<=.0031308,y*12.92,1.055*np.power(np.maximum(y,1e-6),1/2.4)-.055); l=(y@np.array([.2126,.7152,.0722]))[...,None]; y=l+(y-l)*1.10
    sh=np.clip(1-l*2.2,0,1); y=y+sh*np.array([-.004,.002,.012]); rg=np.random.default_rng(f*7+seed); nz=rg.normal(0,1,(H,W)).astype(np.float32); nz=cv2.GaussianBlur(nz,(0,0),.7*max(u,.5)); y=y+nz[...,None]*.0065*(1-np.abs(l-.45))
    return (np.clip(y,0,1)*255+rg.uniform(-.5,.5,(H,W,1))).round().clip(0,255).astype(np.uint8)
def read(fn):
    import OpenEXR; ch={(p.name() or '')+'/'+k:v for p in OpenEXR.File(fn,separate_channels=True).parts for k,v in p.channels.items()}; g=lambda e:next(v.pixels for k,v in ch.items() if k.endswith(e)); rgb=np.stack([g('Combined.'+q) for q in'RGB'],-1).astype(np.float32); z=[v.pixels for k,v in ch.items() if 'Depth' in k]; return rgb,z[0].astype(np.float32)
def frame(f,S,w,h,spp,out,water=None,anim=None,keep=False):
    import cv2; t0=time.time(); p,fw,yaw,t=place(f,S); d,c,dusk=light(t,S); wk=anim(t,water) if anim else ()
    if water: water.update(p,yaw,t,wk or ())
    S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=w,h,100; S.cycles.samples=spp; S.cycles.seed=f; tmp=f'/tmp/hf_{os.getpid()}.exr'; S.render.filepath=tmp; bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True); rgb,z=read(tmp); rgb=shutter(rgb,z,f,S); img=finish(rgb,z,f,S,fw,d,dusk); cv2.imwrite(out,img[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,97] if out.endswith('jpg') else []); print('frame',f,'t=%.1f'%t,'%.0fs'%(time.time()-t0),'median %.2f'%np.median(rgb),flush=True); return rgb,z
