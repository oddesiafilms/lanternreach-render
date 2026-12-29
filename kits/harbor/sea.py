"""Shore map, sea floor, water surface."""
import numpy as np, bpy, os
import layout as L, mats as MT
from scipy.ndimage import distance_transform_edt, gaussian_filter, binary_fill_holes, map_coordinates
ROOT=os.environ.get('HARBOR','/home/claude/harbor')
X0,X1,Y0,Y1=-260.,260.,-300.,380.; R=1.0
def land():
    """what sticks out of the water at sea level, 1 m cells"""
    from matplotlib.path import Path
    nx,ny=int((X1-X0)/R),int((Y1-Y0)/R); xs=X0+(np.arange(nx)+.5)*R; ys=Y0+(np.arange(ny)+.5)*R; GX,GY=np.meshgrid(xs,ys,indexing='ij'); pts=np.c_[GX.ravel(),GY.ravel()]; M=np.zeros((nx,ny),bool)
    for n in('entrance','west','great','coast'):
        d=np.load(f'{ROOT}/out/rock_{n}.npz'); V=d['v']; F=d['f']; z=V[F][:,:,2]; k=(z.min(1)<.3)&(z.max(1)>-1.2); c=V[F[k]].mean(1); A=np.zeros((nx,ny),bool); i=((c[:,0]-X0)/R).astype(int).clip(0,nx-1); j=((c[:,1]-Y0)/R).astype(int).clip(0,ny-1); A[i,j]=1
        from scipy.ndimage import binary_closing; A=binary_fill_holes(binary_closing(np.pad(A,3),iterations=2))[3:-3,3:-3]; M|=A
    polys=[L.QUAYW,L.WEST,[L.T(-56,0),L.T(54,0),L.T(54,90),L.T(-56,90)]]
    def cap(a,b,w,r):
        a,b=np.array(a),np.array(b); d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]]); return [a+n*w,b+n*w]+[b+r*(np.cos(t)*n+np.sin(t)*d) for t in np.linspace(0,np.pi,9)]+[b-n*w,a-n*w]
    polys+=[cap((-30,-57),L.BAST1+np.array([6,0]),4.7,5.6),cap((-30,21),L.BAST2,3.7,4.6),cap(L.T(43,-33),L.BAST3,4.3,5.6)]
    for p in polys: M|=Path(np.array([tuple(q[:2]) for q in p])).contains_points(pts).reshape(nx,ny)
    return M,GX,GY
def height():
    M,GX,GY=land(); do=distance_transform_edt(~M)*R; di=distance_transform_edt(M)*R
    openw=np.clip((np.hypot(GX+5,GY+5)-85)/70,0,1); from rocks import vnoise
    P=np.c_[GX.ravel(),GY.ravel(),np.zeros(GX.size)]; n=vnoise(P,26.,3,3).reshape(GX.shape); n2=vnoise(P,7.,9,2).reshape(GX.shape)
    H=-(1.6+do*.20*(1+1.6*openw)); H=np.maximum(H,-(6.6+17*openw)); H+=n*(1.0+1.5*openw)+n2*.45; H=np.minimum(H,-1.3)
    H=np.where(M,-2.5+np.minimum(di,3)*.0,H)
    # beach in the south-east corner
    b=np.hypot((GX-41)/1.25,(GY+72)); s=np.clip(1-b/29,0,1); sb=-5+s**.8*9.5+n2*.18-24*np.clip((.16-s)/.16,0,1)**1.3; sb=np.where(sb>.25,.25+(sb-.25)*.42,sb); H=np.where(~M|(b<40),np.maximum(H,sb),H)
    # hillside behind the town
    s=(GX-22)*L.U[0]+(GY-22)*L.U[1]; d=(GX-22)*L.B[0]+(GY-22)*L.B[1]; hill=np.interp(d,[24,30,46,62,80,110],[4,12,17,23.5,30,40])*np.clip((62-s)/14,0,1)*np.clip((s+64)/14,0,1); k=(d>25)&(s>-62)&(s<60); H=np.where(k,np.maximum(H,hill+n*1.5-2.),H)
    a0,b0=np.array(L.BR0),np.array(L.BR1); dv=(b0-a0)/np.linalg.norm(b0-a0); u=(GX-a0[0])*dv[0]+(GY-a0[1])*dv[1]; ws=-(GX-a0[0])*dv[1]+(GY-a0[1])*dv[0]; w=np.abs(ws); lim=29.2+np.clip(np.maximum(w-9,0)*.55,0,40)+np.clip(np.abs(u-92)-16,0,40)*.0; H=np.where((ws>3.5)&(u<160)&(u>20)&(ws<60)&(H>-6),-11.+n,H); H=np.where((u>30)&(u<112)&(H>2),np.minimum(H,np.where(u<78,24+np.clip(w-5,0,99)*.8,lim)),H)
    # low ground behind the south-east corner
    b2=np.clip(1-np.hypot((GX-78)/34,(GY+52)/52),0,1); H=np.maximum(H,np.where(b2>0,-2+b2**.6*13+n*1.2,-99)); 
    # headland tops inside the west cliff
    return H,M,do,GX,GY
def bake():
    H,M,do,GX,GY=height(); np.savez(f'{ROOT}/out/shore.npz',H=H.astype(np.float32),M=M,do=do.astype(np.float32))
    wet=np.where(H>0,0,do); wet=np.minimum(wet,distance_transform_edt(~((H>-.15)|M))); a=np.clip(wet/24,0,1).astype(np.float32); a=gaussian_filter(a,.7)
    import OpenEXR; OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'Y':a.T[::-1].astype(np.float32).copy()}).write(f'{ROOT}/out/shore.exr')
    return H,M
def column(s,c,dep):
    """what the water does to anything under it: red goes first, then everything turns to the color of the sea"""
    ex=s.n('CombineXYZ'); [s.put(ex.inputs[i],s.math('EXPONENT',s.mul(dep,-q))) for i,q in enumerate((.95,.165,.150))]; deep=s.ss(dep,4.6,13.); S=s.mix(deep,'#12aea3','#0a6c80'); inv=s.n('CombineXYZ'); [s.put(inv.inputs[i],s.sub(1.,s.math('EXPONENT',s.mul(dep,-q)))) for i,q in enumerate((.9,.42,.40))]
    return s.mix(1.,s.mix(1.,c,ex.outputs[0],'MULTIPLY'),s.mix(1.,S,inv.outputs[0],'MULTIPLY'),'ADD')
def coral_mat(k,cols):
    s=MT.N('coral'); r=s.attr('rnd'); p=s.obj(); z=s.sep(s.geo('Position'))[2]; dep=s.math('MAXIMUM',s.mul(z,-1.),0.); c=s.ramp(r,[(0,cols[0]),(.5,cols[1]),(1,cols[2])]); c=s.mix(s.ss(s.noise(p,7.,4,.65),.42,.66,0,.7),c,'#6f6a4c'); c=s.mix(s.ss(s.noise(p,26.,3),.45,.7,0,.5),c,s.mix(1.,c,(.45,.42,.42),'MULTIPLY')); d=s.n('BsdfDiffuse'); s.put(d.inputs[0],column(s,c,dep)); s.l(s.bump(s.noise(p,18.,4,.7),.03,.9),d.inputs[2]); m=s.done(d.outputs[0]); m.name='coral%d'%k; return m
def floor_mat():
    s=MT.N('seafloor'); p=s.obj(); z=s.sep(s.geo('Position'))[2]; dep=s.math('MAXIMUM',s.mul(z,-1.),0.)
    sand=s.tint('t/coast_sand_01_diff.jpg',s.scale(p,1/3.),'#d8c39a',True); rk=s.tint('t/rocks_ground_02_diff.jpg',s.scale(p,1/4.),'#6d6b50',True)
    pat=s.ss(s.add(s.noise(p,.10,4,.6),s.mul(s.sub(s.noise(p,.5,3),.5),.25)),.47,.56); c=s.mix(pat,sand,rk)
    cor=s.ss(s.noise(p,.33,2),.60,.64); cc=s.ramp(s.noise(p,.9,2),[(.3,'#a9527c'),(.45,'#d98a4a'),(.55,'#5f9a5a'),(.7,'#7a6ab0')]); c=s.mix(s.mul(cor,s.ss(dep,.6,1.4)),c,cc)
    wet=s.ss(z,.55,.10); c=s.mix(wet,c,s.mix(1.,c,(.62,.56,.48),'MULTIPLY'))
    gr=s.mul(s.ss(z,3.2,5.2),1.); g=s.mix(s.noise(p,2.2,5,.7),'#565a29','#948e54'); g=s.mix(s.ss(s.noise(p,.3,4),.46,.62),g,'#b0946c'); g=s.mix(.5,g,s.tint('t/rocks_ground_02_diff.jpg',s.scale(p,1/2.6),g,True)); c=s.mix(gr,c,g)
    # caustic net
    t=s.n('Value'); t.name=t.label='TIME'; r1=s.noise(p,.62,0,.5,1.4,s.mul(t.outputs[0],.22)); r2=s.noise(p,1.25,0,.5,1.,s.mul(t.outputs[0],.33)); cau=s.add(.80,s.add(s.mul(s.math('EXPONENT',s.mul(s.math('ABSOLUTE',s.sub(r1,.5)),-34.)),.95),s.mul(s.math('EXPONENT',s.mul(s.math('ABSOLUTE',s.sub(r2,.5)),-34.)),.5)))
    cx=s.n('CombineXYZ'); [s.put(cx.inputs[i],cau) for i in range(3)]; k=s.mul(s.ss(dep,.05,.6),s.ss(dep,8.,2.)); c=s.mix(k,c,s.mix(1.,c,cx.outputs[0],'MULTIPLY'))
    c=column(s,c,dep)
    lp=s.n('LightPath'); c=s.mix(lp.outputs['Is Diffuse Ray'],c,(.05,.10,.10)); d=s.n('BsdfDiffuse'); s.put(d.inputs[0],c); s.l(s.bump(s.noise(p,1.6,5,.65),.18,.7),d.inputs[2]); return s.done(d.outputs[0])
def floor(coll):
    H,M=bake(); nx,ny=H.shape; xs=X0+(np.arange(nx)+.5)*R; ys=Y0+(np.arange(ny)+.5)*R; GX,GY=np.meshgrid(xs,ys,indexing='ij')
    from geo import G
    fm=floor_mat(); g=G('seafloor'); X=np.stack([GX,GY,H],-1); g.sheet(X,fm,X[...,:2]); 
    far=9000.; g.add([(-far,-far,-26),(far,-far,-26),(far,far,-26),(-far,far,-26)],[(0,1,2,3)],fm); 
    o=g.obj(coll); return o
def water_mat():
    s=MT.N('water'); p=s.geo('Position'); t=s.n('Value'); t.name=t.label='TIME'; tm=t.outputs[0]; op=s.attr('open'); cd=s.n('CameraData').outputs['View Distance']
    q=s.sep(p); cx=s.n('CombineXYZ'); s.put(cx.inputs[0],s.math('DIVIDE',s.sub(q[0],X0),X1-X0)); s.put(cx.inputs[1],s.math('DIVIDE',s.sub(q[1],Y0),Y1-Y0)); im=bpy.data.images.load(f'{ROOT}/out/shore.exr',check_existing=True); im.colorspace_settings.name='Non-Color'; x=s.n('TexImage',image=im,extension='EXTEND'); s.l(cx.outputs[0],x.inputs[0]); sh=s.mul(x.outputs[0],24.)
    mv=lambda vx,vy:(lambda a:(s.l(p,a.inputs[0]),s.put(a.inputs[1],(1,1,1)),a)[2])(s.n('VectorMath',operation='MULTIPLY_ADD'))
    def drift(vx,vy):
        a=s.n('VectorMath',operation='ADD'); s.l(p,a.inputs[0]); c=s.n('CombineXYZ'); s.put(c.inputs[0],s.mul(tm,vx)); s.put(c.inputs[1],s.mul(tm,vy)); s.l(c.outputs[0],a.inputs[1]); return a.outputs[0]
    n1=s.noise(s.scale(drift(.35,.22),(1.,1.45,1.)),.55,3,.55,.6,s.mul(tm,.22)); n2=s.noise(drift(-.25,.4),1.9,3,.55,.4,s.mul(tm,.5)); n3=s.noise(s.scale(drift(.5,-.1),(1.,1.6,1.)),6.,2,.5,0.,s.mul(tm,.9))
    fade=s.ss(cd,160.,12.); h=s.add(s.mul(s.mul(n1,s.mixf(op,.085,.36)),s.ss(cd,1100.,250.)),s.add(s.mul(s.mul(n2,s.mixf(op,.030,.085)),s.ss(cd,420.,90.)),s.mul(s.mul(n3,.006),fade))); h=s.mul(h,s.mixf(s.ss(cd,160.,1500.),1.,.12)); b=s.bump(h,1.,1.)
    ro=s.mixf(s.ss(cd,30.,600.),.035,.20); fr=s.n('Fresnel'); fr.inputs[0].default_value=1.33; s.l(b,fr.inputs[1]); f=s.math('MINIMUM',s.mul(fr.outputs[0],.85),s.mixf(s.ss(cd,40.,700.),.60,.52))
    gl=s.n('BsdfAnisotropic') if hasattr(bpy.types,'ShaderNodeBsdfAnisotropic') else s.n('BsdfGlossy'); s.put(gl.inputs['Color'],(1,1,1)); s.put(gl.inputs['Roughness'],ro); s.l(b,gl.inputs['Normal'])
    rf=s.n('BsdfRefraction'); rf.inputs['IOR'].default_value=1.24; rf.inputs['Roughness'].default_value=0.; s.l(b,rf.inputs['Normal']); s.put(rf.inputs['Color'],(.97,1.,.99))
    m=s.n('MixShader'); s.l(f,m.inputs[0]); s.l(rf.outputs[0],m.inputs[1]); s.l(gl.outputs[0],m.inputs[2])
    # foam: a lapping line at the rocks, broken up, plus thin streaks outside
    br=s.math('SINE',s.add(s.mul(tm,.9),s.mul(s.noise(p,.05,1),14.))); wob=s.mul(s.sub(s.noise(drift(.1,.1),.45,4,.62),.5),s.mixf(op,2.4,7.)); d=s.add(s.add(sh,wob),s.mul(br,s.mixf(op,.12,.55))); edge=s.ss(d,s.mixf(op,.95,2.6),s.mixf(op,.30,.9)); lace=s.mixf(s.ss(cd,70.,420.),s.noise(drift(.12,.06),2.4,5,.68,.8,s.mul(tm,.3)),.535); fo=s.mul(edge,s.ss(lace,.43,.57)); 
    line=s.mul(s.ss(s.math('ABSOLUTE',s.sub(d,s.mixf(op,1.5,5.2))),s.mixf(op,.16,.7),0.),s.ss(lace,.50,.62)); fo=s.math('MAXIMUM',fo,s.mul(line,.7)); st=s.mul(s.mul(s.ss(s.noise(s.scale(drift(.6,.3),(.3,1.2,1.)),.16,5,.7,1.),.66,.74),s.ss(lace,.5,.6)),s.mul(s.mul(op,.55),s.ss(cd,260.,60.))); fo=s.math('MAXIMUM',fo,st); wk=s.attr('wake'); fo=s.math('MAXIMUM',fo,s.mul(wk,s.ss(lace,.40,.62)),clamp=True)
    df=s.n('BsdfDiffuse'); s.put(df.inputs[0],(.80,.83,.82)); m2=s.n('MixShader'); s.l(s.mul(fo,.85),m2.inputs[0]); s.l(m.outputs[0],m2.inputs[1]); s.l(df.outputs[0],m2.inputs[2])
    lp=s.n('LightPath'); tr=s.n('BsdfTransparent'); s.put(tr.inputs[0],(.93,.97,.97)); m3=s.n('MixShader'); s.l(s.math('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray']),m3.inputs[0]); s.l(m2.outputs[0],m3.inputs[1]); s.l(tr.outputs[0],m3.inputs[2]); return s.done(m3.outputs[0])
class Water:
    def __init__(w,coll,na=520,nr=620):
        w.na,w.nr=na,nr; rng=np.random.default_rng(12); n=44; w.lam=np.geomspace(2.6,42,n)*rng.uniform(.9,1.1,n); w.dir=np.radians(35)+rng.normal(0,.55,n); w.k=2*np.pi/w.lam; w.om=np.sqrt(9.81*w.k); w.ph=rng.uniform(0,6.28,n); w.amp=.0085*w.lam**.86*np.exp(-(w.lam/34)**2)*rng.uniform(.6,1.3,n)*1.25
        me=bpy.data.meshes.new('water'); N=na*nr; me.vertices.add(N); I=np.arange(N).reshape(nr,na); F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(len(F),dtype=np.int32)*4); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.attributes.new('open','FLOAT','POINT'); me.attributes.new('wake','FLOAT','POINT'); me.materials.append(water_mat()); me.update(calc_edges=True); w.me=me; w.o=bpy.data.objects.new('water',me); coll.objects.link(w.o)
    def openness(w,x,y): return np.clip((np.hypot((x+8)/1.0,(y+18)/1.15)-92)/60,0,1)**1.2
    def heights(w,x,y,t,op=None,sp=None):
        op=w.openness(x,y) if op is None else op; z=np.zeros_like(x)
        for lam,di,k,om,ph,a in zip(w.lam,w.dir,w.k,w.om,w.ph,w.amp): s=(.10 if lam<9 else .03)*(1-op)+op; z+=a*s*(1. if sp is None else np.clip((lam/sp-3.5)/4,0,1))*np.sin(k*(x*np.cos(di)+y*np.sin(di))-om*t+ph)
        return z
    def update(w,cam,yaw,t,wakes=()):
        """grid is dense where the lens looks"""
        u=np.linspace(-1,1,w.na); a=yaw+np.radians(58)*u+np.sign(u)*np.radians(122)*np.clip((np.abs(u)-.86)/.14,0,1)**2; h=max(cam[2],1.2); r=np.r_[0,np.geomspace(max(.35,h*.16),9000,w.nr-1)]; RR,A=np.meshgrid(r,a,indexing='ij'); x=cam[0]+RR*np.sin(A); y=cam[1]+RR*np.cos(A); op=w.openness(x,y); sp=np.maximum(RR*np.log(9000/max(.35,h*.16))/(w.nr-2),.02); z=w.heights(x,y,t,op,sp); z*=np.clip((2600-RR)/1800,0,1); wk=np.zeros_like(x)
        for (bx,by,ang,L_,s) in wakes: # bow foam and V trail
            dx,dy=x-bx,y-by; al=dx*np.cos(ang)+dy*np.sin(ang); ac=np.abs(-dx*np.sin(ang)+dy*np.cos(ang)); bk=-(al-L_*.42); v=np.exp(-((ac-(.35+np.clip(bk,0,None)*.27))/(.28+np.clip(bk,0,None)*.05))**2)*(bk>0)*np.exp(-np.clip(bk,0,None)/(L_*2.1)); ce=np.exp(-(ac/(L_*.13))**2)*(bk>L_*.85)*np.exp(-(bk-L_*.85)/(L_*2.6))*.75; wk=np.maximum(wk,np.maximum(v,ce)*s); z+=v*.07*s
        w.me.vertices.foreach_set('co',np.stack([x,y,z],-1).astype(np.float32).ravel()); w.me.attributes['open'].data.foreach_set('value',op.astype(np.float32).ravel()); w.me.attributes['wake'].data.foreach_set('value',wk.astype(np.float32).ravel()); w.me.update()
