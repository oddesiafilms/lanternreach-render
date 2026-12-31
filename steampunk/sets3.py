from sets2 import *
import sets as S1
def tiles(img,size,val=.8,tint_=(1,1,1),wet=0,rough=.32):
    k=('tiles',img,size,val,wet)
    if k in MATS: return MATS[k]
    t=T(img);mp=t.n('Mapping');mp.inputs['Scale'].default_value=(1/size,1/size,1);t.l(t.uv(),mp.inputs[0]);u=mp.outputs[0];c=t.mix(1.,t.img(f'{AS}/{img}.jpg',u),tuple(x*val for x in tint_),'MULTIPLY');h=t.img(f'{AS}/{img}_h.jpg',u,False);n=t.noise(1.3,6,.6);m=t.noise(7,4)
    c=t.mix(1.,c,t.mix(t.ramp(n,.35,.7),(.62,.58,.52),(1.05,1.03,1)),'MULTIPLY');r=t.math('ADD',rough-.12,t.math('MULTIPLY',m,.38),clamp=True);r=t.math('ADD',r,t.math('MULTIPLY',t.math('LESS_THAN',h,.55),.4),clamp=True)
    if wet: p=t.ramp(n,.56,.62);r=t.math('MULTIPLY_ADD',p,t.math('SUBTRACT',.06,r),r);c=t.mix(p,c,t.mix(1.,c,(.55,.55,.55),'MULTIPLY'))
    t.bsdf(Base_Color=c,Roughness=r,Normal=t.bump(h,.55,.004));MATS[k]=t.m;return t.m
def subway(col=(.016,.017,.016),w=.15,h=.075):
    k=('subway',col)
    if k in MATS: return MATS[k]
    t=T('subway');b=t.n('TexBrick',offset=.5);t.l(t.uv(),b.inputs['Vector']);b.inputs['Scale'].default_value=1;b.inputs['Brick Width'].default_value=w;b.inputs['Row Height'].default_value=h;b.inputs['Mortar Size'].default_value=.0018;b.inputs['Mortar Smooth'].default_value=.3;b.inputs['Color1'].default_value=(*col,1);b.inputs['Color2'].default_value=(*[x*1.9 for x in col],1);b.inputs['Mortar'].default_value=(.05,.045,.04,1)
    n=t.noise(5,4);t.bsdf(Base_Color=b.outputs[0],Roughness=t.math('ADD',.07,t.math('MULTIPLY',n,.18)),Normal=t.bump(t.math('SUBTRACT',t.math('MULTIPLY',n,.12),b.outputs[1]),.5,.003));MATS[k]=t.m;return t.m
def mailbox(c,n_,cols,rows,first=1,w=.155,h=.26,stuffed=None):
    """brass letter boxes. c = lower left on the wall, n_ = direction they face"""
    n_=V(n_).normalized();x=V((0,0,1)).cross(n_).normalized();rm=Matrix((x,n_.cross(x),n_)).transposed();e=link(bpy.data.objects.new('mail',None));e.matrix_world=Matrix.Translation(V(c))@rm.to_4x4();b=solid('brassbox',(.36,.235,.09),.42,1,.4,.12,6,(.10,.06,.025));d=M('black');W_,H_=cols*w,rows*h
    box((-.03,-.03,0),(W_+.03,H_+.03,.05),M('brass_old'),.006,e)
    for r in range(rows):
        for q in range(cols):
            a,z=q*w,(rows-1-r)*h;num=first+r*cols+q;box((a+.004,z+.004,.05),(a+w-.004,z+h-.004,.066),b,.004,e);box((a+.022,z+h-.052,.066),(a+w-.022,z+h-.034,.0665),d,0,e);box((a+.018,z+h-.032,.066),(a+w-.018,z+h-.027,.071),b,.001,e)
            box((a+w/2-.032,z+h-.112,.066),(a+w/2+.032,z+h-.076,.069),M('brass_old'),.001,e);box((a+w/2-.027,z+h-.108,.069),(a+w/2+.027,z+h-.080,.0695),M('white'),0,e);text(str(num),.024,d,(a+w/2,z+h-.094,.0697),(0,0,0),e,.0002)
            lathe([(.011,0),(.011,.004),(.004,.005)],M('brass'),(a+w*.22,z+h*.44,.066),(0,0,0),14,e)
            for i in range(5): lathe([(.006,0),(.0,.0004)],d,(a+w/2-.032+i*.016,z+.045,.0664),(0,0,0),10,e);lathe([(.006,0),(.0,.0004)],d,(a+w/2-.024+i*.016-(.0 if i<4 else .016),z+.031,.0664),(0,0,0),10,e)
            if num==stuffed:
                for i in range(7): o=box((a+w*.18+i*.004,z+h-.047+i*.0018,.02),(a+w*.18+.10+i*.003,z+h-.0455+i*.0018,.115+R.uniform(-.02,.03)),(M('white'),M('paper'))[i%2],0,e);o.rotation_euler=(R.uniform(-.06,.05),R.uniform(-.05,.05),R.uniform(-.04,.04))
                for i in range(3): o=plane(.115,.075,(M('white'),M('paper'))[i%2],(a+w*.5+i*.006,z+h-.075-.012*i,.078+.006*i),(0,0,R.uniform(-.3,.3)),e)
    return e
def scrollwork(p0,p1,h,mat,rise=0,step=.13,parent=None,post=True):
    """iron balustrade panel between two floor points, following the slope"""
    p0,p1=V(p0),V(p1);L=(p1-p0).length;n=max(1,round(L/step));d=(p1-p0)/n;hd=V((d.x,d.y,0)).normalized();yaw=math.atan2(hd.y,hd.x);up=V((0,0,1))
    for i in range(n+1):
        q=p0+d*i;tube([q,q+up*h],.0075,mat,0,parent,2)
        if i<n:
            m=q+d*.5
            for z,r in ((h*.22,.034),(h*.50,.040),(h*.78,.034)):
                ring(m+up*z,r,.0048,mat,(PI/2,0,yaw),parent,18)
                if z==h*.5: lathe([(.020,-.008),(.012,.010),(.004,.014)],mat,m+up*z,(PI/2,0,yaw),8,parent)
            for s in (-1,1): tube([m+up*(h*.5+s*.040),m+up*(h*.5+s*.12)],.0045,mat,0,parent,2)
    for z in (.03,h-.03): tube([p0+up*z,p1+up*z],.009,mat,0,parent,3)
def newel(c,h,mat,ball=True):
    lathe([(.055,0),(.055,.10),(.035,.13),(.030,.2),(.042,.26),(.028,.30),(.026,h*.72),(.040,h*.76),(.028,h*.80),(.032,h*.97),(.045,h)],mat,c,seg=24)
    if ball: lathe([(.02,0),(.028,.015),(.045,.045),(.045,.065),(.028,.092),(0,.10)],M('brass'),V(c)+V((0,0,h+.02)),seg=24)
def handrail(pts,mat): return tube(pts,.030,mat,.16,res=6)
def flight(x0,x1,y0,z0,n,rise,run,dirn=1,risers=True):
    """stairs going up along y"""
    w=pbr('dark_wood',(.62,.48,.38),1.05,.75,.8,.05,1.2,1.2,0,dirt=.5);I=M('iron');st=pbr('dark_wood',(.24,.20,.18),.8,.6,.9,.1,1.2,1.2,0);br=M('brass')
    for i in range(n):
        y=y0+dirn*run*i;z=z0+rise*(i+1);a,b=(y-.03*dirn,y+run*dirn);box((x0,min(a,b),z-.035),(x1,max(a,b),z),w,.010);box((x0,min(y,y+.02*dirn),z0+rise*i),(x1,max(y,y+.02*dirn),z-.035),st,.0);box((x0+.12,min(a,a+.035*dirn),z-.002),(x1-.12,max(a,a+.035*dirn),z+.003),br,.001)
        if risers:
            for k in range(int((x1-x0-.1)/.085)): ring((x0+.09+k*.085,y-.004*dirn,z0+rise*(i+.45)),.032,.004,I,(PI/2,0,0),n=14)
    for x in (x0-.02,x1+.02):
        L=n*run;bm=bmesh.new();P=[(y0-.05*dirn,z0-.0),(y0-.05*dirn,z0+rise+.05),(y0+dirn*L,z0+n*rise+.05),(y0+dirn*L,z0+n*rise-.30)];A=[bm.verts.new((x-.025,p,q)) for p,q in P];B=[bm.verts.new((x+.025,p,q)) for p,q in P];bm.faces.new(A);bm.faces.new(B[::-1])
        for i in range(4): bm.faces.new((A[i],B[i],B[(i+1)%4],A[(i+1)%4]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);done(bm,I,'stringer',bevel=.006)
        for i in range(n*2): lathe([(.012,0),(.008,.007),(0,.009)],I,(x+(.025 if x>x0 else -.025),y0+dirn*run*(i+.5)/2,z0+rise*(i+.5)/2-.09),(0,PI/2 if x>x0 else -PI/2,0),8)
def leaded(w,h,z0,x0,y,parent,cols=5,rows=8,diamond=True):
    """old leaded glass panel"""
    plane(w,h,realglass('old',(.86,.90,.92),.10),(x0+w/2,y,z0+h/2),(PI/2,0,0),parent);L=M('iron')
    for i in range(cols+1): x=x0+w*i/cols;tube([(x,y,z0),(x,y,z0+h)],.0035,L,0,parent,1)
    for j in range(rows+1): z=z0+h*j/rows;tube([(x0,y,z),(x0+w,y,z)],.0035,L,0,parent,1)
    if diamond:
        for k in ((.5,) if h<.6 else (.18,.42,.62,.86)): c=V((x0+w/2,y,z0+h*k));r=.045 if k!=.86 else .07;tube([c+V((r,0,0)),c+V((0,0,r)),c-V((r,0,0)),c-V((0,0,r))],.0035,L,0,parent,1,cyclic=True)
def glazed_door(w,h,mat):
    e=link(bpy.data.objects.new('gdoor',None));t=.05;b=lambda a,c,bv=.005:box(a,c,mat,bv,e,uvrot=True);s=.12
    b((0,-t/2,0),(s,t/2,h));b((w-s,-t/2,0),(w,t/2,h));b((s,-t/2,h-.14),(w-s,t/2,h));b((s,-t/2,.82),(w-s,t/2,.96));b((s,-t/2,0),(w-s,t/2,.26));b((s,-t*.2,.26),(w-s,t*.2,.82),0);b((s+.04,-t*.42,.31),(w-s-.04,t*.42,.77),.014);leaded(w-2*s,h-.14-.96,.96,s,0,e,5,9)
    for q in (-1,1): box((.02,q*t/2,.02),(w-.02,q*(t/2+.003),.21),M('brass_old'),.001,e);tube([(w-.06,q*(t/2+.0),.98),(w-.06,q*(t/2+.055),1.0),(w-.06,q*(t/2+.055),1.26),(w-.06,q*(t/2),1.28)],.011,M('brass'),.03,e)
    for z in (h-.20,.88): box((.0,-t/2-.006,z-.02),(w*.62,-t/2,z+.02),M('iron'),.002,e)
    return e
def lantern(c,watts=26,r=.17):
    c=V(c);b=M('brass_old');tube([c,c-V((0,0,.55))],.008,b,0);z=c.z-.55
    for h,k in ((0,.8),(-.05,1),(-.46,1),(-.50,.9)): ring((c.x,c.y,z+h),r*k,.011,b)
    for i in range(6): a=i*PI/3;p=V((math.cos(a)*r,math.sin(a)*r,0));tube([V((c.x,c.y,z))+p*.8,V((c.x,c.y,z-.05))+p,V((c.x,c.y,z-.46))+p,V((c.x,c.y,z-.50))+p*.9],.006,b,0,res=2);lathe([(0,-.045),(.012,-.03),(.008,0)],b,V((c.x,c.y,z-.50))+p*.9,seg=10)
    noshadow(lathe([(r*.96,-.46),(r*.96,-.05)],glass('lan',.02,(1,.95,.86),.05),(c.x,c.y,z),seg=36));lathe([(r*.9,-.50),(r*.4,-.505),(.02,-.53)],b,(c.x,c.y,z),seg=24)
    for i in range(3): a=i*2.1;p=V((c.x+.05*math.cos(a),c.y+.05*math.sin(a),z-.42));lathe([(.012,0),(.012,.12)],M('white'),p,seg=12);flame(p+V((0,0,.12)),1,None,120)
    light('POINT',(c.x,c.y,z-.26),watts,WARM,.07,flick=.04)
def group(o,yaw,before,name='grp'):
    """move everything built since `before` to its place"""
    g=link(bpy.data.objects.new(name,None))
    for q in [q for q in bpy.data.objects if q not in before and q.parent is None and q is not g]: q.parent=g
    g.location=o;g.rotation_euler=(0,0,yaw);return g
def passage(o,yaw,L=4.06,hw=.75,H=2.5,near=True,far=True,dim=1.):
    """narrow brick passage from the living room to the kitchen, built along local +y"""
    before=set(bpy.data.objects);b=brick('in');bd=pbr('dark_wood',(.34,.27,.22),.95,.62,.9,.08,1.3,1.1,0,dirt=.55);okh=M('oakh');ok=M('oak');cu='copper';I=M('iron_rust')
    wall((hw,0),(hw,L),H,b,thick=.05);wall((-hw,L),(-hw,0),H,b,thick=.05);slab(-hw,0,hw,L,H,plaster('ceil'),False);boards(-hw,0,hw,L,'y');rug(0,L*.47,L*.80,.92,PI/2)
    panelling((hw,0),(hw,L),1.0,bd,board=True);panelling((-hw,L),(-hw,0),1.0,bd,board=True)
    if far: wall((hw,L-.004),(-hw,L-.004),H,plaster('old'),[(hw-.5,hw+.5,0,2.1)],.01)
    if near: wall((-hw,.004),(hw,.004),H,plaster('old'),[(hw-.5,hw+.5,0,2.1)],.01)
    # peeling plaster left on the brick
    for x,y,z,w,h,sd in ((-hw+.002,.75,1.55,.26,.62,1),(-hw+.002,1.75,2.15,.30,.55,2),(hw-.002,2.55,1.75,.20,.80,3),(-hw+.002,2.9,1.18,.5,.22,4),(hw-.002,.7,1.25,.34,.28,5)):
        rr=random.Random(sd);N=26;bm=bmesh.new();c=bm.verts.new((0,0,.004));P=[bm.verts.new((w/2*math.cos(a)*(1+rr.uniform(-.28,.28)),h/2*math.sin(a)*(1+rr.uniform(-.28,.28)),rr.uniform(.001,.004))) for a in [2*PI*i/N for i in range(N)]];uv=bm.loops.layers.uv.verify()
        for i in range(N): bm.faces.new((c,P[i],P[(i+1)%N]))
        for f in bm.faces:
            for l in f.loops: l[uv].uv=(l.vert.co.x+y,l.vert.co.y+z)
        q=done(bm,plaster('old'),'peel');q.location=(x,y,z);q.rotation_euler=(PI/2,0,PI/2 if x<0 else -PI/2)
    X=-hw+.09;pipe([(X,.55,H),(X,.55,1.18),(X,2.35,1.18),(X,2.35,H)],.034,cu,cu);wheel((X+.10,.62,1.52),(1,0,0),.085,I);lathe([(.055,-.07),(.062,0),(.055,.07)],M('brass_old'),(X,.55,1.52),seg=18)
    pipe([(X,-.0+.02,2.36),(X,.95,2.30),(X,.95,2.02),(X,2.05,2.02),(X,2.05,H)],.030,cu,cu)
    X=hw-.09;pipe([(X,.62,H),(X,.62,.95),(X,2.05,1.10),(X,2.45,1.10),(X,2.45,H)],.034,cu,cu);pipe([(X,.62,.95),(X,.62,.05)],.026,cu,cu);pipe([(X-.02,1.12,H),(X-.02,1.12,1.32),(X-.02,2.1,1.24)],.030,cu,cu)
    for y,z in ((1.12,2.02),(1.12,1.58),(.62,1.86)): wheel((X-.13,y,z),(-1,0,0),.07,I);lathe([(.05,-.055),(.056,0),(.05,.055)],M('brass_old'),(X-.02 if y>1 else X,y,z),seg=18)
    pipe([(X,2.85,H),(X,2.85,.08)],.022,cu,cu);[gauge((X-.02,y,z),(-1,0,0),.062,ang=a) for y,z,a in ((2.70,1.72,60),(2.95,1.66,120))];wheel((X-.08,2.85,1.42),(-1,0,0),.06,I);wheel((X-.08,2.85,1.20),(-1,0,0),.05,I)
    for x in (-.42,-.32,.34,.46): tube([(x,.0,H-.07-.02*(x>0)),(x,L,H-.07-.02*(x>0))],.024 if x>0 else .018,M('copper'),0)
    tube([(-hw,3.2,H-.13),(hw,3.2,H-.13)],.024,M('copper'),0);tube([(-hw,1.7,H-.13),(hw,1.7,H-.13)],.016,M('copper'),0)
    if far: pipe([(-hw,L-.05,2.36),(.12,L-.05,2.36),(.20,L-.05,2.28),(hw-.07,L-.05,2.28),(hw-.07,L-.05,.05)],.024,cu,cu)
    sconce((-hw,3.05,1.62),(1,0,0),6*dim,'white',s=.95,pipeup=.7)
    light('AREA',(0,.06,1.7),4.5*dim,(1,.72,.45),.8,(PI/2,0,0),name='passagein',sizey=1.4).visible_glossy=False
    return group(o,yaw,before,'passage')
def plate(path,w,h,loc,rot,e=1.):
    """a rendered view of the next place, standing behind a doorway"""
    if os.path.exists(path): return noshadow(plane(w,h,image_mat(path,emis=e,key=('plate',path)),loc,rot))
def mirror(W):
    """flip the whole set left to right, keeping lettering readable"""
    e=link(bpy.data.objects.new('mirror',None))
    for o in [o for o in bpy.data.objects if o.parent is None and o is not e]: o.parent=e
    e.location=(W,0,0);e.scale=(-1,1,1)
    for o in bpy.data.objects:
        if o.type=='FONT': o.scale.x*=-1
def set_lobby(open_=0):
    W,D,H=5.0,5.4,3.35;b=brick('in');ok,okh=M('oak'),M('oakh');dx0,dx1=1.15,2.85;dh=2.35;th=.55
    wall((0,0),(W,0),H,b,[(dx0,dx1,0,dh+th+.08)],.3);wall((0,D),(0,0),H,b);wall((W,0),(W,D),H,b,[(1.35,3.55,0,3.0,.85)],.42);wall((W,D),(0,D),H,b,[(1.8,3.0,0,2.3)],.3)
    slab(0,-1,W,D,0,tiles('octa_lobby',1.2,.62,wet=1));bm=image_mat(f'{AS}/border.jpg',.4,val=.55,scale=(1,1),key='border')
    for x0,y0,x1,y1 in ((.35,.45,W-.35,.60),(.35,D-.6,W-.35,D-.45)): o=plane(x1-x0,y1-y0,bm,((x0+x1)/2,(y0+y1)/2,.0012));[setattr(l,'uv',(l.uv.x*(x1-x0)/.6,l.uv.y)) for l in o.data.uv_layers[0].data]
    for x in (.42,W-.42): o=plane(D-1.2,.15,bm,(x,D/2,.0014),(0,0,PI/2));[setattr(l,'uv',(l.uv.x*(D-1.2)/.6,l.uv.y)) for l in o.data.uv_layers[0].data]
    slab(0,0,W,D,H,plaster('ceil'),False);cornice([(0,0),(W,0),(W,D),(0,D)],H,okh)
    panelling((0,0),(dx0-.16,0),.98,ok);panelling((dx1+.16,0),(W,0),.98,ok);panelling((0,D),(0,0),.98,ok);panelling((W,0),(W,1.35),.98,ok);panelling((W,3.55),(W,D),.98,ok);panelling((W,D),(0,D),.98,ok,skip=((1.7,3.1),))
    casing((dx0,0,0),0,dx1-dx0,dh+th+.06,ok,.3);box((dx0,-.18,dh),(dx1,-.06,dh+.10),ok,.006);e=link(bpy.data.objects.new('tr',None));leaded(dx1-dx0-.16,th-.14,dh+.13,dx0+.08,-.12,e,12,4);
    for i in (.25,.75): pass
    dl=glazed_door((dx1-dx0)/2-.03,dh-.02,ok);dl.location=(dx0+.025,-.10,.012);d2=glazed_door((dx1-dx0)/2-.03,dh-.02,ok);d2.location=(dx1-.025,-.10,.012);d2.rotation_euler=(0,0,PI);dl.rotation_euler.z=-open_;d2.rotation_euler.z=PI+open_
    noshadow(plane(17,9.6,image_mat(f'{AS}/street_plate.jpg' if os.path.exists(f'{AS}/street_plate.jpg') else view(),emis=.9,key='stp'),(2.0,-5.5,1.7),(PI/2,0,0)));light('AREA',(2.0,-1.2,2.3),.02,MOON,1.6,(PI/2-.5,0,0),name='moon',sizey=2.2)
    mailbox((-.0,1.05+1.55,1.12),(1,0,0),10,2,1) if False else None
    mailbox((.0,2.75,1.15),(1,0,0),6,2,13,.17,.30,24);mailbox((.0,4.25,1.15),(1,0,0),6,2,1,.17,.30)
    mailbox((3.85,0,1.12),(0,1,0),5,2,25,.12,.24)
    sconce((.0,1.02,1.95),(1,0,0),8);sconce((3.45,0,1.95),(0,1,0),7);sconce((W,4.35,1.95),(-1,0,0),9);lantern((2.45,2.6,H),17)
    pipe([(3.10,.05,0),(3.10,.05,.75),(3.10,.05,H)],.030);pipe([(3.25,.05,H),(3.25,.05,2.7),(3.10,.05,2.55)],.026);pipe([(3.0,.05,.28),(2.98,.05,.52),(3.10,.05,.55)],.022);gauge((3.10,.12,1.55),(0,1,0),.055);wheel((3.10,.13,1.30),(0,1,0),.06,M('brass_old'));pipe([(.55,.03,H),(.55,.03,1.35)],.010);box((.50,0,1.18),(.60,.05,1.38),M('brass_old'),.006)
    # stairs beyond the arch on the right wall, rising along +x
    sg=link(bpy.data.objects.new('stairgrp',None));before=set(bpy.data.objects);flight(-.95,.95,0,0,9,.175,.28,1);I=M('iron')
    for s in (-1,1): scrollwork((s*.90,-.05,.16),(s*.90,9*.28,9*.175+.05),.88,I);newel((s*.92,-.14,0),1.08,I);handrail([(s*.92,-.24,1.06),(s*.92,-.05,1.10),(s*.90,9*.28,9*.175+1.0),(s*.90,9*.28+.4,9*.175+1.0)],M('mahog'))
    for o in [o for o in bpy.data.objects if o not in before and o.parent is None]: o.parent=sg
    sg.location=(W-.15,2.45,0);sg.rotation_euler=(0,0,-PI/2)
    wall((W+.42,.9),(W+3.6,.9),4.6,b,name='s1');wall((W+3.6,4.0),(W+.42,4.0),4.6,b,name='s2');wall((W+3.6,.9),(W+3.6,4.0),4.6,plaster('old'));slab(W+.42,.9,W+3.6,4.0,4.6,plaster('ceil'),False);slab(W+.3,.9,W+3.6,4.0,-.001,tiles('octa_lobby',1.2,.62,wet=1));sconce((W+2.2,.9,2.9),(0,1,0),12);panelling((W+.42,.9),(W+3.6,.9),.98,ok);wall((W+.44,4.4),(W+.44,.4),4.6,b,[(.4,3.5,0,4.6)],.02);slab(W-.2,-.3,W+3.9,.88,4.61,M('black'),False);box((W+.43,-.4,-.1),(W+.47,1.36,4.7),b,0);box((W+.43,3.55,-.1),(W+.47,5.8,4.7),b,0);box((W+.36,1.2,3.02),(W+.47,3.7,4.7),b,0)
    mirror(W);return dict(doors=(dl,d2),W=W,D=D,H=H)
def boardwain(x,y0,y1,z0,z1,h,mat,side):
    """sloped tongue-and-groove dado beside a stair, on wall x facing side"""
    n=max(1,round(abs(y1-y0)/.10))
    for i in range(n):
        a,b=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n;z=z0+(z1-z0)*(i+.5)/n;box((x,min(a,b)+.001,z-.25),(x+side*.018,max(a,b)-.001,z+h),mat,.004,uvrot=True)
    tube([(x+side*.03,y0,z0+h+.02),(x+side*.03,y1,z1+h+.02)],.034,mat,0,res=4);tube([(x+side*.02,y0,z0+.10),(x+side*.02,y1,z1+.10)],.022,mat,0,res=3)
def set_stairs():
    """flight A climbs along +y to a landing with the window; flight B goes on up to the right along the back wall"""
    W,D,H=5.6,5.3,7.4;b=brick('in');ok=pbr('dark_wood',(.36,.28,.23),.95,.62,.9,.08,1.3,1.1,0,dirt=.5);I=M('iron');rs,rn,N=.175,.28,10;yl=1.0+N*rn;zl=N*rs;F=-1.6
    wall((0,F),(W,F),H,b);wall((W,F),(W,D),H,b,[(1.2-F,2.1-F,0,2.05)]);wall((W,D),(0,D),H,b,[(W-2.45,W-1.40,zl+.80,zl+2.75,.12)],.34);wall((0,D),(0,F),H,b)
    boards(-.2,F-.2,W+.2,D,'x');flight(.05,2.05,1.0,0,N,rs,rn,1,False);before=set(bpy.data.objects);boards(0,yl,2.65,D,'x')
    for o in bpy.data.objects:
        if o not in before: o.location.z=zl
    box((0,yl-.03,zl-.22),(2.65,yl+.02,zl+.004),I,.006);box((0,yl,zl-.10),(2.65,D,zl-.02),I,0)
    g=link(bpy.data.objects.new('fB',None));before=set(bpy.data.objects);flight(.05,1.35,0,0,11,rs,rn,1,False);scrollwork((1.40,0,.14),(1.40,11*rn,11*rs+.03),.86,I);handrail([(1.40,-.1,1.0),(1.40,.05,1.03),(1.40,11*rn,11*rs+.95)],M('mahog'))
    for o in [o for o in bpy.data.objects if o not in before and o.parent is None]: o.parent=g
    g.location=(2.60,D,zl);g.rotation_euler=(0,0,-PI/2)
    sash((2.45,D,zl+.80),PI,1.05,1.95,M('green'),3,(2,2),.14,view(),.75);light('AREA',(1.9,D-.4,zl+1.8),1.6,MOON,1.,(-PI/2,0,0),name='moon',sizey=1.8)
    boardwain(0,1.0,yl,0,zl,1.0,ok,1);before=set(bpy.data.objects);panelling((2.65,D),(0,D),.95,ok,board=True,skip=((.1,1.35),));panelling((0,D),(0,yl),.95,ok,board=True)
    for o in bpy.data.objects:
        if o not in before and o.parent is None: o.location.z+=zl
    panelling((0,1.0),(0,F),1.0,ok,board=True);panelling((W,F),(W,D),1.0,ok,board=True,skip=((1.05-F,2.25-F),));panelling((0,F),(W,F),1.0,ok,board=True)
    casing((W,1.2,0),PI/2,.9,2.05,solid('olive',(.055,.055,.03),.45,0,.3,.15));dd=door(.85,2.02,solid('olived',(.16,.115,.045),.45,0,.35,.2,5),4);dd.location=(W+.05,1.225,.01);dd.rotation_euler.z=PI/2
    scrollwork((2.10,.95,.14),(2.10,yl-.1,zl+.03),.86,I);scrollwork((2.10,yl-.02,zl+.02),(2.60,yl-.02,zl+.02),.86,I);scrollwork((2.12,.85,0),(2.12,-.5,0),.86,I);newel((2.10,.86,0),1.05,I);newel((2.12,-.58,0),1.0,I)
    handrail([(2.12,-.55,.98),(2.12,.70,.98),(2.10,.95,1.03),(2.10,yl-.14,zl+.93),(2.14,yl-.02,zl+.95),(2.60,yl-.02,zl+1.0)],M('mahog'))
    pipe([(.42,D-.07,zl),(.42,D-.07,H)],.050);pipe([(.62,D-.07,zl),(.62,D-.07,H)],.050);pipe([(.84,D-.05,zl),(.84,D-.05,H)],.016);gauge((.84,D-.10,zl+1.75),(0,-1,0),.07);wheel((1.02,D-.08,zl+.82),(1,-.2,0),.06,solid('redv',(.20,.03,.02),.5));tube([(.62,D-.07,zl+.82),(1.0,D-.07,zl+.82)],.022,M('copper'),0)
    for y in (3.0,3.2): pipe([(W-.06,y,0),(W-.06,y,H)],.040)
    gauge((W-.05,2.75,1.75),(-1,0,0),.07);wheel((W-.12,3.0,1.35),(-1,0,0),.08,M('iron_rust'))
    sconce((0,yl-.35,zl+1.95),(1,0,0),11,'amber',s=1.2,pipeup=1.6);sconce((3.35,D,zl+2.35),(0,-1,0),11,'amber',s=1.15,pipeup=1.5);sconce((0,.6,2.05),(1,0,0),10,'amber',s=1.2,pipeup=1.4);sconce((3.6,D,1.75),(0,-1,0),9,'amber',s=1.1);sconce((W,.35,2.35),(-1,0,0),13,'amber',s=1.4,pipeup=2.)
    slab(0,F,W,D,H,plaster('ceil'),False)
    for y in (-.6,1.2,2.6,4.0): box((0,y-.07,H-.18),(W,y+.07,H),I,.006)
    return dict(yl=yl,zl=zl,rs=rs,rn=rn,N=N,W=W,D=D,H=H)
def set_hallway(ajar=0):
    """corridor along +y. door 24 is in the right wall"""
    W,D,H=2.15,10.5,3.0;b=brick('in');ok,okh=M('oak'),M('oakh');dd=plaster('dado');pg=plaster('grey');dy=[1.15,4.15,6.35,8.3];dw=.95;RL=1.02
    op=[(y,y+dw,0,2.1) for y in dy];a=[(o[0],o[1],0,RL) for o in op];hi=[(o[0],o[1],0,o[3]-RL) for o in op];lw=wall((W,0),(W,D),RL,dd,a);wall((W,0),(W,D),H-RL,b,hi,z=RL);bm=bmesh.new();bm.from_mesh(lw.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(abs(v.co.z-RL)<1e-4 for v in f.verts)],context='FACES');bm.to_mesh(lw.data);bm.free()   # no ledge across the open doorways
    wall((0,D),(0,2.3),H,pg);wall((W,D),(0,D),H,pg);wall((0,-1),(W,-1),H,pg)
    rp=pbr('rectangular_parquet',(.40,.27,.19),.95,.85,1.,.14,2.2,1.0,0,dirt=.5);slab(0,-1,W,D,0,rp);slab(-4.6,-1,W,D,H,plaster('ceil'),False)
    for y0,y1 in zip([0]+[y+dw+.13 for y in dy],[y-.13 for y in dy]+[D]): trim((W,y0),(W,y1),RL,'chair',okh);trim((W,y0),(W,y1),0,'basebig',okh)
    trim((0,D),(0,2.3),0,'basebig',okh);trim((W,0),(W,D),H,'crown',plaster('grey'));trim((0,D),(0,2.3),H,'crown',plaster('grey'))
    D_={}
    for i,y in enumerate(dy):
        casing((W,y,0),PI/2,dw,2.1,ok if i else pbr('rosewood_veneer_02',(.20,.19,.155),1.,.80,.8,.08,1.,.9,0,dirt=.45));num=24+i*(1);d=door(dw-.05,2.07,ok) if i else door24(dw-.05,2.07);d.location=(W+.13,y+dw-.025,.012);d.rotation_euler=(0,0,-PI/2);D_[num]=d
        if i: text(str(num),.105,M('brass'),(dw/2-.025,-.0245,1.66),(PI/2,0,0),d,.004);box((dw/2-.125,-.031,.90),(dw/2+.075,-.0225,.975),M('brass_old'),.003,d);box((dw/2-.105,-.0325,.925),(dw/2+.055,-.031,.95),M('black'),0,d);lathe([(.018,0),(.018,.006),(.008,.008)],M('brass'),(dw/2-.025,-.023,1.48),(PI/2,0,0),16,d)
    for x0,x1,yy in ((-.05,W+.05,3.55),(-.05,W+.05,5.75),(-.05,W+.05,7.9)):   # plaster arches across the corridor
        N_=20;bm=bmesh.new();fr=[]
        for y in (yy-.16,yy+.16):
            top=[bm.verts.new((x0+(x1-x0)*i/N_,y,H)) for i in range(N_+1)];bot=[bm.verts.new((x0+(x1-x0)*i/N_,y,2.30+.42*math.sqrt(max(0,1-(2*i/N_-1)**2)))) for i in range(N_+1)];fr.append((top,bot));[bm.faces.new((bot[i],bot[i+1],top[i+1],top[i])) for i in range(N_)]
        [bm.faces.new((fr[0][1][i],fr[0][1][i+1],fr[1][1][i+1],fr[1][1][i])) for i in range(N_)];bmesh.ops.recalc_face_normals(bm,faces=bm.faces);done(bm,pg,'arch')
    X=W-.09;pipe([(X,-.9,2.70),(X,3.25,2.70),(X,3.25,2.45),(X,3.9,2.45),(X,3.9,2.70),(X,D,2.70)],.048);pipe([(W-.05,-.9,2.82),(W-.05,D,2.82)],.018);pipe([(X,4.6,2.62),(.25,4.6,2.62),(.25,2.4,2.62)],.032);wheel((1.2,4.6,2.80),(0,0,1),.08,M('iron_rust'));tube([(1.2,4.6,2.62),(1.2,4.6,2.80)],.018,M('iron_rust'),0)
    for y in (3.35,3.47): pipe([(W-.03,y,2.68),(W-.03,y,1.66)],.012)
    box((W-.10,3.26,1.28),(W-.002,3.56,1.68),M('brass_old'),.012);gauge((W-.10,3.41,1.55),(-1,0,0),.075,ang=140);gauge((W-.06,3.70,1.78),(-1,0,0),.065);[knob((W-.10,3.33+i*.055,1.36),(-1,0,0),'brass',None,.013) for i in range(4)]
    sconce((W,2.42,1.95),(-1,0,0),17,pipeup=.7);sconce((W,5.62,1.95),(-1,0,0),14,pipeup=.7);sconce((0,8.9,1.95),(1,0,0),10)
    for z in (1.42,1.24): lathe([(.10,0),(.098,.02),(.075,.045),(.03,.06),(.012,.075),(.0,.078)],M('brass_old'),(W-.03,2.78,z),(0,-PI/2,0),28)
    box((W-.03,2.73,1.13),(W-.001,2.83,1.55),M('iron'),.006);box((W-.035,2.50,1.22),(W-.001,2.58,1.42),M('brass_old'),.005);[knob((W-.035,2.54,z),(-1,0,0),'brass',None,.013) for z in (1.27,1.37)]
    pipe([(W-.05,.18,0),(W-.05,.18,H)],.038);sconce((W,.66,1.95),(-1,0,0),15,pipeup=.7);light('POINT',(-1.3,.3,2.3),13,WARM,.12,flick=.03);light('POINT',(1.0,7.2,2.75),4,WARM,.12);pipe([(W-.12,3.72,0),(W-.12,3.72,.22),(W-.0,3.72,.24)],.035,'copper');pipe([(W-.12,6.0,0),(W-.12,6.0,.22),(W-.0,6.0,.24)],.035)
    # stairwell on the left: wooden balusters around the opening, stairs dropping away
    rs,rn,NS=.175,.28,11;mh=pbr('dark_wood',(.46,.33,.25),1.,.75,.7,.05,1.1,1.1,PI/2);tn=[(.022,0),(.022,.08),(.013,.12),(.018,.22),(.021,.34),(.013,.52),(.018,.60),(.013,.64),(.022,.70),(.022,.86)]
    wall((0,2.3),(-4.6,2.3),H+3.2,pg,z=-3.2);wall((-4.6,2.3),(-4.6,-1),H+3.2,pg,z=-3.2);wall((-4.6,-1),(0,-1),H+3.2,pg,z=-3.2);box((-.02,-1,-3.2),(.0,1.40,-.0),pg,0);slab(-4.6,-1,0,2.3,-3.1,M('black'))
    b4=set(bpy.data.objects);flight(.06,.86,0,0,NS,rs,rn,1,False);group((-NS*rn,2.30,-NS*rs),-PI/2,b4,'upflight');b4=set(bpy.data.objects);boards(-4.6,-1,-NS*rn,2.3,'x');[setattr(o.location,'z',o.location.z-NS*rs) for o in bpy.data.objects if o not in b4]
    for i in range(21): lathe(tn,mh,(.03,-.95+i*.115,.0),seg=14)                                       # rail that guards the stairwell
    for i in range(NS*2): x=-.09-i*rn/2;k=math.floor((x+NS*rn)/rn);lathe(tn,mh,(x,1.40,-NS*rs+(k+1)*rs),seg=12)   # rail that follows the steps down
    box((-.01,1.34,-.3),(.09,1.46,1.02),mh,.01,uvrot=True);lathe([(.0,1.02),(.05,1.03),(.055,1.05),(.03,1.09),(0,1.10)],mh,(.04,1.40,0),seg=18);tube([(.03,-1,.90),(.03,1.40,.90)],.034,mh,0);tube([(.02,1.40,.90),(-.10,1.40,.92),(-NS*rn,1.40,-NS*rs+rs+.92-.06)],.034,mh,.05)
    box((-.05,1.42,-.24),(.0,2.30,-.0),M('iron'),.004);sconce((-2.9,2.3,-.15),(0,-1,0),7,'amber',s=1.1);light('POINT',(-3.4,.4,.9),3.2,WARM,.12)
    box((W+.24,dy[0]-.3,-.02),(W+3,dy[0]+dw+.3,-.001),M('black'),0);light('AREA',(W+.9,dy[0]+dw/2,1.2),5.5,(1,.62,.32),1.3,(0,PI/2,0),flick=.10,name='room24',sizey=1.8);light('AREA',(W+.30,dy[0]+dw/2,.012),.9,(1,.62,.32),.02,(0,PI/2,0),flick=.10,name='gap24',sizey=.8)
    return dict(doors=D_,W=W,D=D,H=H,dy=dy,dw=dw,rs=rs,rn=rn,NS=NS)
def pot(c,r,h,mat='copper',lid=True,handle=1,yaw=0):
    c=V(c);m=M(mat);lathe([(r*.96,0),(r,.006),(r,h),(r*1.03,h+.004),(r*.97,h+.004),(r*.96,.01),(0,.01)],m,c,seg=32)
    if lid: lathe([(r*1.02,h+.004),(r*1.0,h+.012),(r*.3,h+.022),(.0,h+.024)],m,c,seg=32);lathe([(.008,h+.02),(.008,h+.035),(.016,h+.042),(.012,h+.055),(0,h+.057)],m,c,seg=14)
    d=V((math.cos(yaw),math.sin(yaw),0));p=V((-d.y,d.x,0))
    if handle==1: tube([c+d*r+V((0,0,h*.8)),c+d*(r+.07)+V((0,0,h*.9)),c+d*(r+.17)+V((0,0,h*.95))],.008,M('iron'),.03)
    else: [tube([c+s*d*r+p*.03+V((0,0,h*.75)),c+s*d*(r+.03)+p*.03+V((0,0,h*.78)),c+s*d*(r+.03)-p*.03+V((0,0,h*.78)),c+s*d*r-p*.03+V((0,0,h*.75))],.006,m,.02) for s in (-1,1)]
def kettle(c,s=1,yaw=0):
    c=V(c);m=M('copper');lathe([(.09*s,0),(.105*s,.01*s),(.11*s,.05*s),(.09*s,.10*s),(.05*s,.13*s),(.04*s,.135*s),(.038*s,.145*s),(.01*s,.155*s),(.012*s,.17*s),(0,.175*s)],m,c,seg=36);d=V((math.cos(yaw),math.sin(yaw),0));tube([c+d*.09*s+V((0,0,.05*s)),c+d*.14*s+V((0,0,.08*s)),c+d*.17*s+V((0,0,.13*s))],.014*s,m,.04*s);tube([c-d*.07*s+V((0,0,.11*s)),c-d*.075*s+V((0,0,.22*s)),c+d*.075*s+V((0,0,.22*s)),c+d*.07*s+V((0,0,.11*s))],.006*s,M('iron'),.05*s);tube([c-d*.04*s+V((0,0,.22*s)),c+d*.04*s+V((0,0,.22*s))],.012*s,M('black'),0)
def tap(c,n,s=1):
    c=V(c);n=V(n);b=M('brass');lathe([(.022*s,0),(.022*s,.006*s),(.012*s,.012*s),(.012*s,.05*s)],b,c,orient(n),18);q=c+n*.05*s;tube([q,q+n*.05*s,q+n*.055*s-V((0,0,.05*s))],.010*s,b,.03*s);lathe([(.012*s,0),(.009*s,.035*s)],b,q,seg=14);p=q+V((0,0,.04*s));t=V((-n.y,n.x,0));tube([p-t*.03*s,p+t*.03*s],.005*s,b,0);tube([p-n*.03*s,p+n*.03*s],.005*s,b,0)
def set_kitchen(shop_open=0,bath_open=1.75):
    """back wall y=D: shelves, sink, hall doorway. left wall x=0: stove, bathroom door. front wall y=0: the workshop door"""
    W,D,H=5.0,4.6,2.95;b=brick('in');ok,okh=M('oak'),M('oakh');hx0,hx1=3.42,4.42;by0,by1=.62,1.42;sx0,sx1=2.05,3.05
    wall((0,0),(W,0),H,b,[(sx0,sx1,0,2.1)]);wall((W,0),(W,D),H,b,[(.50,1.42,0,2.08)]);wall((W,D),(0,D),H,b,[(W-hx1,W-hx0,0,2.1)]);wall((0,D),(0,0),H,b,[(D-by1,D-by0,0,2.1)])
    slab(-.3,-.3,W+.3,D+.3,0,pbr('floor_tiles_06',(.66,.58,.47),.78,.45,1.,-.12,1.2,.52,0,dirt=.5));slab(0,0,W,D,H,plaster('ceil'),False);cornice([(0,0),(W,0),(W,D),(0,D)],H,okh)
    casing((hx1,D,0),PI,hx1-hx0,2.1,ok);casing((0,by1,0),-PI/2,by1-by0,2.1,ok);casing((sx0,0,0),0,sx1-sx0,2.1,ok);casing((W,.50,0),PI/2,.92,2.08,ok)
    ds=door(.87,2.045,ok,4);ds.location=(W+.10,1.395,.024);ds.rotation_euler.z=-PI/2+shop_open;db=door(by1-by0-.05,2.07,ok,4);db.location=(-.03,by0+.025,.012);db.rotation_euler.z=PI/2-bath_open if bath_open else PI/2
    # light from the workshop
    passage(((sx0+sx1)/2,-.24-4.06,0),0,far=True);box((W+.24,-.6,-.02),(W+4.2,2.6,0),pbr('dark_wood',(.62,.50,.42),.95,.72,.85,.05,1.1,1.2,0,dirt=.45),0)
    plate(f'{AS}/shop_plate.jpg',7.2,4.05,(W+4.0,.96,1.42),(PI/2,0,-PI/2),1.6);light('AREA',(W+1.2,.96,1.5),7,(1,.76,.50),1.2,(0,PI/2,0),flick=.02,name='shoplight',sizey=1.6);box((W+.20,.54,.001),(W+.24,1.39,.020),emit((1,.68,.36),5.,'undergap'),0);light('AREA',(W+.02,.965,.012),.55,(1,.72,.42),.02,(0,PI/2,0),name='gapspill',sizey=.80)
    # range
    I=M('iron');rx,ry=.36,3.10;box((.06,2.55,.16),(.72,3.62,.80),I,.010);box((.03,2.52,.80),(.77,3.65,.845),I,.010);tube([(.80,2.58,.79),(.80,3.59,.79)],.012,M('brass'),0)
    for y in (2.62,3.55):
        for x in (.14,.66): lathe([(.035,0),(.045,.02),(.02,.07),(.04,.16)],I,(x,y,0),seg=14)
    for (y0,y1,z0,z1) in ((2.60,2.98,.50,.76),(2.60,2.98,.20,.46),(3.02,3.57,.34,.76),(3.02,3.57,.19,.31)):
        box((.72,y0,z0),(.738,y1,z1),I,.008);box((.738,y0+.035,z0+.035),(.744,y1-.035,z1-.035),I,.004);tube([(.74,y1-.05,(z0+z1)/2-.03),(.775,y1-.05,(z0+z1)/2-.03),(.775,y1-.05,(z0+z1)/2+.03),(.74,y1-.05,(z0+z1)/2+.03)],.007,M('brass'),.015)
        for z in (z0+.05,z1-.05): box((.744,y0+.0,z-.012),(.75,y0+.11,z+.012),M('brass_old'),.002)
    for i in range(7): box((.7445,2.68+i*.034,.27),(.746,2.692+i*.034,.40),emit((1,.18,.03),.9,'ash'),0)
    for y in (2.80,3.30): lathe([(.13,0),(.13,.004),(.12,.006)],I,(.42,y,.845),seg=28)
    lathe([(.11,.845),(.105,1.0),(.09,1.08),(.085,1.12)],I,(.20,2.78,0),seg=24);tube([(.20,2.78,1.1),(.20,2.78,2.45),(.0,2.78,2.45)],.082,I,.12,res=8);[ring((.20,2.78,z),.087,.008,I) for z in (1.35,1.9)]
    _b=set(bpy.data.objects);kettle((0,0,0),1.25,-2.07);kt=group((.51,2.80,.852),0,_b,'kettle');pot((.44,3.32,.852),.115,.13,handle=2,yaw=1.2)
    # cupboards, stone sink
    cb=pbr('dark_wood',(.62,.45,.34),1.12,.72,.8,.08,1.1,1.1,0,dirt=.45);top=pbr('wood_table_worn',(.80,.66,.52),1.1,.85,.8,.05,1.2,1.1);st=solid('soapstone',(.045,.052,.052),.42,0,.4,.12,5,(.10,.105,.10));dz=.86
    def cup(x0,x1,dr=True):
        box((x0,D-.60,.10),(x1,D-.03,dz-.04),cb,.004,uvrot=False);box((x0+.03,D-.55,0),(x1-.03,D-.1,.10),M('black'),0);z=dz-.04
        if dr: box((x0+.02,D-.618,z-.19),(x1-.02,D-.60,z-.02),cb,.007);lathe([(.0,.02),(.035,.012),(.042,.0)],M('brass_old'),((x0+x1)/2,D-.62,z-.105),(PI/2,0,0),18);z-=.20
        box((x0+.02,D-.618,.13),(x1-.02,D-.60,z-.01),cb,.007,uvrot=True);box((x0+.075,D-.612,.185),(x1-.075,D-.6185,z-.065),cb,.003,uvrot=True);knob((x1-.05,D-.618,.45),(0,-1,0),'brass_old',None,.016)
    cup(.80,1.18);cup(1.18,1.62);cup(1.62,2.45,False);cup(2.45,3.05);box((.03,D-.62,dz-.04),(1.62,D,dz),top,.006);box((.03,3.66,dz-.04),(.62,D-.6,dz),top,.006);box((.05,3.68,.1),(.58,D-.62,dz-.04),cb,.004)
    box((2.45,D-.62,dz-.04),(3.10,D,dz),st,.006)
    for a,c in (((1.62,D-.68,dz-.25),(2.45,D-.62,dz+.0)),((1.62,D-.68,dz-.25),(1.68,D-.02,dz)),((2.39,D-.68,dz-.25),(2.45,D-.02,dz)),((1.62,D-.68,dz-.25),(2.45,D-.02,dz-.21)),((1.62,D-.07,dz-.0),(2.45,D-.005,dz+.30))): box(a,c,st,.010)
    tap((1.88,D-.07,dz+.17),(0,-1,0),1.25);tap((2.19,D-.07,dz+.17),(0,-1,0),1.25)
    wb=M('steel');[ring((2.78,D-.30,dz+.02+.10*i),.17+.01*i,.003,wb) for i in range(2)];[tube([(2.78+.17*math.cos(a),D-.30+.17*math.sin(a),dz+.02),(2.78+.18*math.cos(a),D-.30+.18*math.sin(a),dz+.12)],.002,wb,0,res=1) for a in np.linspace(0,6.28,18)]
    for i in range(3): lathe([(.05,0),(.075,.03),(.085,.05),(.08,.05),(.05,.008),(0,.006)],M('porcelain'),(2.78,D-.30,dz+.03+i*.012),(.5,.1*i,0),26)
    lathe([(.06,0),(.062,.15),(.058,.15),(.056,.01),(0,.01)],M('porcelain'),(1.42,D-.22,dz),seg=26);[tube([(1.42+.02*math.cos(i*1.4),D-.22+.02*math.sin(i*1.4),dz+.02),(1.42+.05*math.cos(i*1.4),D-.22+.05*math.sin(i*1.4),dz+.27)],.007,top,0) for i in range(6)]
    for x,r,h in ((.90,.05,.13),(1.06,.055,.15),(1.22,.045,.10)): lathe([(r*.9,0),(r,.02),(r,h*.8),(r*.6,h),(r*.6,h+.012),(r*.65,h+.02),(0,h+.03)],(M('white'),M('brass_old'),M('porcelain'))[int(x*50)%3],(x,D-.18,dz),seg=26)
    # open shelves with copper
    sh=pbr('dark_wood',(.52,.38,.28),1.,.8,.8,.05,1.1,1.1,0)
    for z in (1.42,1.80,2.18):
        box((1.05,D-.25,z-.028),(2.98,D-.005,z),sh,.005)
        for x in (1.2,2.82): box((x-.018,D-.03,z-.20),(x+.018,D-.005,z-.03),sh,.004);tube([(x,D-.03,z-.18),(x,D-.09,z-.08),(x,D-.22,z-.035)],.014,sh,.06)
    for x,r,h,hd in ((1.24,.085,.10,2),(1.52,.06,.07,1),(1.80,.075,.08,1),(2.12,.085,.10,1)): pot((x,D-.13,2.18),r,h,'copper',True,hd,-.2)
    kettle((2.62,D-.13,2.18),1.0,PI)
    for x in (1.20,1.36): [lathe([(.04,0),(.07,.05),(.065,.05),(.038,.006),(0,.005)],M('porcelain'),(x,D-.13,1.80+i*.022),seg=26) for i in range(3)]
    for x,r,h in ((1.58,.075,.09),(1.80,.06,.075),(2.02,.055,.07)): pot((x,D-.13,1.80),r,h,'copper',False,1,-.35)
    lathe([(.045,0),(.05,.02),(.04,.10),(.03,.13),(.034,.145)],M('steel'),(2.25,D-.13,1.80));kettle((2.58,D-.13,1.80),.72,PI)
    for i in range(9): lathe([(.05,0),(.095,.012),(.09,.013),(0,.006)],M('porcelain'),(1.66,D-.13,1.42+i*.0075),seg=28)
    for x in (1.18,1.34): [lathe([(.04,0),(.065,.045),(.06,.045),(.036,.006),(0,.005)],M('porcelain'),(x,D-.13,1.42+i*.02),seg=26) for i in range(3)]
    for x in (1.90,2.04): lathe([(.036,0),(.04,.09),(.036,.09),(.033,.008),(0,.008)],M('porcelain'),(x,D-.13,1.42),seg=24);ring((x+.045,D-.13,1.465),.022,.005,M('porcelain'),(PI/2,0,0),n=16)
    for x in (2.22,2.32,2.42): tumbler((x,D-.13,1.42),0,.10,.032)
    lathe([(.07,0),(.12,.012),(.115,.014),(0,.008)],M('porcelain'),(2.68,D-.05,1.55),(PI/2-.15,0,0),36)
    # left wall shelf and hanging pans above the range
    box((.005,3.05,1.75),(.22,3.95,1.775),sh,.005);pot((.12,3.25,1.775),.08,.11,'copper',True,2,1.5);pot((.12,3.52,1.775),.055,.10,'steel',True,0);pot((.12,3.72,1.775),.055,.10,'steel',True,0);tube([(.08,3.05,1.62),(.08,3.95,1.62)],.008,M('iron'),0)
    for i,(y,r) in enumerate(((3.18,.10),(3.42,.07),(3.62,.085),(3.82,.095))): tube([(.08,y,1.62),(.08,y,1.40)],.006,M('iron'),0);lathe([(r*.85,0),(r,.035),(r*.97,.035),(r*.82,.004),(0,.003)],M(('copper','steel','steel','iron')[i]),(.045,y,1.40-r),(0,PI/2,0),30)
    tube([(.06,3.0,1.10),(.06,3.6,1.10)],.007,M('copper'),0);[(tube([(.06,y,1.10),(.055,y,.95)],.004,M('brass_old'),0),lathe([(0,0),(.02,.004),(.028,.016)],M('brass_old'),(.05,y,.93),(0,PI/2,0),16)) for y in (3.08,3.2,3.32,3.44)]
    # pipes, gauge, radiator
    pipe([(.05,.25,2.55),(.05,1.95,2.55),(.05,1.95,1.05),(.05,2.5,1.05)],.030);pipe([(.05,.22,H),(.05,.22,1.2)],.018);gauge((.05,2.20,1.85),(1,0,0),.105,ang=50);lathe([(.10,0),(.10,.02),(.07,.03),(.06,.06),(.03,.07),(.02,.10)],M('brass_old'),(.03,2.20,1.50),(0,PI/2,0),24);wheel((.13,1.95,1.33),(1,0,0),.07,M('iron_rust'));pipe([(.06,2.20,1.74),(.06,2.20,1.05)],.012);radiator((.17,2.02,0),PI/2,6,.80)
    pipe([(3.22,D-.05,2.50),(1.0,D-.05,2.50)],.022);pipe([(W,D-.05,2.62),(3.22,D-.05,2.50)],.022);pipe([(3.22,D-.05,2.50),(3.22,D-.05,1.38)],.013);knob((3.22,D-.05,1.34),(0,-1,0),'brass_old',None,.036);pipe([(.10,D-.06,0),(.10,D-.06,H)],.028);pipe([(.22,D-.06,.86),(.22,D-.06,H)],.028)
    # table and lamp, dresser
    tx,ty=2.45,2.25;tb=pbr('wood_table_worn',(.78,.62,.48),1.05,.85,.85,.05,1.4,1.2,0,dirt=.4)
    for i in range(4): box((tx-.62,ty-.38+i*.19+.0015,.745),(tx+.62,ty-.38+(i+1)*.19-.0015,.78),tb,.006)
    box((tx-.54,ty-.31,.62),(tx+.54,ty+.31,.745),cb,.004)
    for sx in (-1,1):
        for sy in (-1,1): box((tx+sx*.54-.035,ty+sy*.31-.035,0),(tx+sx*.54+.035,ty+sy*.31+.035,.745),cb,.006,uvrot=True)
        box((tx+sx*.54-.02,ty-.31,.14),(tx+sx*.54+.02,ty+.31,.19),cb,.005)
    box((tx-.54,ty-.02,.145),(tx+.54,ty+.02,.185),cb,.005);knob((tx+.25,ty-.312,.69),(0,-1,0),'iron',None,.016)
    ph('tea_set_01',(tx+.10,ty+.05,.782),.4,1.,('cup_small_01','cup_small_02','saucer','teapot'));lc=V((tx,ty,H));[ring((lc.x,lc.y,H-.03-i*.05),.017,.0035,M('iron'),(PI/2,0,(i%2)*PI/2),n=12) for i in range(9)]
    e=link(bpy.data.objects.new('oil',None));e.location=(tx,ty,H-.46);bo=M('brass_old');noshadow(tube([(-.13,0,-.45),(-.17,0,-.28),(-.06,0,-.02),(0,0,.02),(.06,0,-.02),(.17,0,-.28),(.13,0,-.45)],.006,bo,.10,e));lathe([(.055,-.12),(.20,-.21),(.205,-.215),(.05,-.125)],bo,(0,0,0),(0,0,0),40,e);noshadow(lathe([(.03,-.50),(.075,-.49),(.085,-.45),(.075,-.41),(.03,-.40),(.035,-.38),(.028,-.36)],bo,(0,0,0),(0,0,0),30,e));noshadow(lathe([(.030,-.36),(.045,-.31),(.043,-.26),(.025,-.20),(.022,-.05)],shade_mat('white',2.6),(0,0,0),(0,0,0),26,e));l=light('POINT',(0,0,-.29),36,(1,.77,.50),.05,flick=.035,name='kl');l.parent=e;S1.ANIM.append(lambda s,g=e:setattr(g,'rotation_euler',(.014*math.sin(s*1.3),.022*math.sin(s*1.05+.6),0)))
    ph('vintage_cabinet_01',(W-.36,3.30,0),-PI/2,.92,mul=(.75,.6,.5))
    # bathroom glimpse and hall beyond the openings
    slab(-2.6,-.1,-.24,2.6,.002,tiles('octa_bath',1.0,.7));wall((-2.4,2.4),(-2.4,-.1),H,plaster('old'));wall((-.24,2.4),(-2.4,2.4),H,plaster('old'));wall((-2.4,-.1),(-.24,-.1),H,plaster('old'));light('POINT',(-1.2,1.2,2.2),2.2,WARM,.08)
    boards(hx0-.7,D+.24,hx1+.6,D+4.2,'y');gp=plaster('green')
    for x,s in ((hx0-.35,1),(hx1+.25,-1)):
        a,c=((x,D+4.0),(x,D+.24)) if s>0 else ((x,D+.24),(x,D+4.0));wall(a,c,1.0,gp);wall(a,c,H-1.0,paperwall(),z=1.0);trim(a,c,1.0,'chair',okh);trim(a,c,0,'basebig',okh)
    wall((hx1+.25,D+4.0),(hx0-.35,D+4.0),H,paperwall());slab(hx0-.7,D+.24,hx1+.6,D+4.2,H,plaster('ceil'),False);casing((hx1-.0,D+4.0,0),PI,.9,2.05,ok);d3=door(.86,2.0,ok,4);d3.location=(hx1-.02,D+3.985,.01);d3.rotation_euler.z=PI;sconce((hx0-.35,D+2.2,1.9),(1,0,0),7);picture((hx0-.33,D+1.2,1.6),(1,0,0),.26,.36,f'{AS}/ph3.jpg',None,'mahog',.03)
    return dict(W=W,D=D,H=H,shop=ds,bath=db,kettle=kt,table=(tx,ty,.78),shopx=(sx0,sx1))
def set_bathroom():
    W,D,H=2.7,3.2,2.75;b=brick('in');pl=plaster('old');sb=subway();ok=M('okh') if False else M('oakh');dz=1.18;wx0,wx1=.78,1.92
    for p,q in (((W,0),(W,D)),((W,D),(0,D)),((0,D),(0,0))): wall(p,q,dz,sb);trim(p,q,dz,'chair',solid('capt',(.014,.015,.014),.12))
    wall((W,0),(W,D),H-dz,pl,z=dz);wall((0,D),(0,0),H-dz,pl,z=dz);wall((W,D),(0,D),H-dz,b,[(W-wx1,W-wx0,1.72-dz,2.42-dz)],.26,z=dz);wall((0,0),(W,0),H,b,[(.85,1.85,0,2.1)])
    slab(0,-1,W,D,0,tiles('octa_bath',1.0,.82,wet=0));slab(0,0,W,D,H,plaster('ceil'),False);cornice([(0,0),(W,0),(W,D),(0,D)],H,ok);[trim(p,q,2.30,'pic',ok) for p,q in (((W,0),(W,D)),((0,D),(0,0)))]
    sash((wx1,D,1.72),PI,wx1-wx0,.70,M('green'),3,(1,1),.10,view(),1.1,sill=True,frost=True,vz=.6);light('AREA',(1.35,D-.25,2.05),.5,MOON,1.,(-PI/2+.3,0,0),name='moon',sizey=.6)
    P=M('porcelain');oo=M('oak');casing((.85,0,0),0,1.0,2.1,oo);bd=door(.95,2.07,oo,4);bd.location=(.875,-.21,.012);bd.rotation_euler.z=-1.62;wall((W+1,-.24),(-1.5,-.24),H,brick('dark'),[(W+1-1.85,W+1-.85,0,2.1)],.01);light('POINT',(1.1,-1.6,2.3),3.5,WARM,.1)
    # toilet
    c=V((.60,1.05,0));lathe([(.13,0),(.13,.05),(.10,.10),(.095,.20),(.15,.30),(.195,.38),(.20,.40),(.15,.40),(.10,.25),(0,.22)],P,c,seg=36);box((.12,.90,.0),(.44,1.20,.13),P,.04);tube([(.30,1.05,.20),(.12,1.05,.24)],.06,P,0);lathe([(.205,.402),(.21,.42),(.19,.435),(0,.437)],M('mahog'),c,seg=40);lathe([(.20,.438),(.205,.452),(.18,.466),(0,.47)],M('mahog'),c,seg=40)
    box((.02,.78,1.98),(.27,1.32,2.32),M('brass_old'),.03);box((.0,.76,2.32),(.29,1.34,2.35),M('brass_old'),.012);[tube([(.0,y,1.72),(.02,y,1.95),(.20,y,1.97)],.010,M('iron'),.10) for y in (.86,1.24)];pipe([(.14,1.05,1.98),(.14,1.05,1.75),(.06,1.05,1.60),(.06,1.05,.42),(.22,1.05,.36)],.024);[ring((.16,.82,1.93-i*.022),.007,.002,M('brass_old'),(PI/2,0,(i%2)*PI/2),n=8) for i in range(30)];lathe([(.004,.0),(.013,-.02),(.017,-.08),(.010,-.11),(0,-.115)],M('mahog'),(.16,.82,1.27),seg=14)
    pipe([(.02,.62,.78),(.10,.62,.78)],.008,'brass_old','brass_old');lathe([(.055,-.05),(.055,.05),(.02,.05)],M('white'),(.10,.62,.70),(PI/2,0,0),26);plane(.10,.12,M('white'),(.155,.62,.64),(PI/2,0,PI/2))
    # basin, mirror, lamps
    z=.84;Y=2.12;bm=bmesh.new();box((.01,Y-.31,z-.02),(.07,Y+.31,z+.13),P,.018)
    ou=[(.02,-.31),(.34,-.31),(.43,-.275),(.475,-.19),(.49,-.06),(.49,.06),(.475,.19),(.43,.275),(.34,.31),(.02,.31)];N=len(ou)
    def rg(k,m_,zz,ox=.02): return [bm.verts.new((ox+(x-.02)*k,Y+y*m_,zz)) for x,y in ou]
    A=rg(1,1,z);B=rg(.985,.985,z-.075);C1=rg(.70,.62,z-.17);C2=rg(.42,.36,z-.215);I1=rg(.80,.84,z-.004,.075);J1=rg(.70,.72,z-.075,.095);J2=rg(.40,.42,z-.125,.15)
    for U,Q in ((B,A),(C1,B),(C2,C1),(A,I1),(I1,J1),(J1,J2)):
        for i in range(N): bm.faces.new((U[i],U[(i+1)%N],Q[(i+1)%N],Q[i]))
    bm.faces.new(J2);bm.faces.new(C2[::-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);done(bm,P,'basin',bevel=.007,seg=3)
    [tap((.05,y,z+.05),(1,0,0),1.1) for y in (Y-.11,Y+.11)];pipe([(.24,Y,z-.20),(.24,Y,z-.32),(.16,Y,z-.38),(.10,Y,z-.30),(.02,Y,z-.30)],.018,'brass_old','brass_old',.3)
    mi=T('mirror2');mi.bsdf(Base_Color=(.60,.58,.53),Metallic=1,Roughness=.04);picture((.012,Y,1.72),(1,0,0),.42,.66,None,None,'brass_old',.055,mi.m);sconce((.0,Y-.40,1.74),(1,0,0),9);sconce((.0,Y+.40,1.74),(1,0,0),9);light('POINT',(1.35,1.7,2.55),5,WARM,.12)
    pipe([(.02,2.80,1.40),(.10,2.80,1.40)],.010,'brass_old','brass_old');curtain((.09,2.70,1.02),PI/2,.18,.42,cloth_mat('towel',(.45,.42,.35),.95,0),2,.018,1.,.5)
    # back wall: pipes, shelf, towel radiator, bin
    pipe([(.12,D-.05,0),(.12,D-.05,H)],.024);pipe([(.28,D-.05,0),(.28,D-.05,2.52),(2.35,D-.05,2.52)],.026);sh=M('oakh');box((.72,D-.17,1.42),(1.62,D-.005,1.445),sh,.005)
    for x,r,h in ((.80,.030,.13),(.90,.034,.17)): lathe([(r,0),(r,h*.7),(r*.35,h*.85),(r*.35,h)],solid('amberg',(.09,.028,.008),.12),(x,D-.09,1.445),seg=20);lathe([(.012,h),(.012,h+.03),(.004,h+.05)],M('black'),(x,D-.09,1.445),seg=12);box((x-r*.8,D-.09-r-.0008,1.47),(x+r*.8,D-.09-r+.003,1.53),M('white'),0)
    tumbler((1.10,D-.09,1.445),0,.09,.032);[tube([(1.10+.01*i,D-.09,1.46),(1.09+.03*i,D-.09,1.62)],.006,M('white'),0) for i in (-1,1)];[box((1.24,D-.16,1.445+i*.034),(1.50,D-.03,1.477+i*.034),cloth_mat('towel',(.45,.42,.35),.95,0),.012) for i in range(3)]
    b_=M('brass_old');x0,x1,yy=.74,1.44,D-.14
    for x in (x0,x1): tube([(x,yy,0),(x,yy,1.02)],.018,b_,0);lathe([(0,-.03),(.03,0),(0,.03)],b_,(x,yy,1.03),seg=16)
    for zz in (.99,.80,.26): tube([(x0,yy,zz),(x1,yy,zz)],.015,b_,0)
    for i in range(8): tube([(x0+.10+i*.071,yy,.26),(x0+.10+i*.071,yy,.80)],.019,b_,0)
    lathe([(.11,0),(.115,.02),(.115,.32),(.12,.325),(.10,.35),(0,.355)],solid('bin',(.10,.085,.065),.45,.8),(.52,D-.25,0),seg=30)
    # clawfoot tub, shower ring
    t0=V((2.08,1.85,0));bm=bmesh.new();N=56;Rg=[]
    for r,zz in ((.60,.17),(.72,.20),(.84,.32),(.95,.50),(1.0,.585),(1.055,.600),(1.075,.615),(1.06,.632),(1.0,.63),(.97,.61),(.90,.45),(.78,.28),(.60,.235)): Rg.append([bm.verts.new((t0.x+.36*r*math.copysign(abs(math.cos(a))**.75,math.cos(a)),t0.y+.80*r*math.copysign(abs(math.sin(a))**.78,math.sin(a)),zz)) for a in [2*PI*i/N for i in range(N)]])
    for a,b2 in zip(Rg,Rg[1:]):
        for i in range(N): bm.faces.new((a[i],a[(i+1)%N],b2[(i+1)%N],b2[i]))
    bm.faces.new(Rg[0][::-1]);bm.faces.new(Rg[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);done(bm,P,'tub',smooth=True)
    for sx in (-1,1):
        for sy in (-1,1): c=t0+V((sx*.24,sy*.52,0));lathe([(.035,0),(.045,.02),(.03,.045),(.022,.09),(.035,.14),(.055,.20)],b_,c,(sy*-.15,sx*.18,0),14);lathe([(.05,0),(.03,.02),(0,.03)],b_,c+V((sx*.03,0,0)),seg=8)
    X=W-.05;tube([(X-.06,1.85,.66),(X-.06,1.85,2.45),(X-.45,1.85,2.45),(X-.45,1.85,2.33)],.014,b_,.10);lathe([(.015,.06),(.03,.04),(.10,.0),(.10,-.012),(0,-.014)],b_,(X-.45,1.85,2.27),seg=36);ring((X-.42,1.85,2.02),.44,.012,b_);tube([(X-.42,2.29,2.02),(X-.42,2.29,H)],.010,b_,0);tube([(X-.06,1.85,2.02),(X,1.85,2.02)],.012,b_,0);tap((X,1.76,.80),(-1,0,0),1.2);tap((X,1.94,.80),(-1,0,0),1.2);tube([(X-.06,1.85,.80),(X-.20,1.85,.80),(X-.22,1.85,.72)],.016,b_,.05);tube([(X-.10,1.92,.85),(X-.16,2.06,.70),(X-.18,2.08,.52),(X-.14,1.98,.66),(X-.10,1.90,.95)],.008,b_,.1)
    lathe([(.05,0),(.05,.004),(0,.004)],M('iron'),(1.25,1.15,.001),seg=24)
    return dict(W=W,D=D,H=H)
def set_bedroom():
    W,D,H=4.5,4.7,2.95;b=brick('in');ok,okh=M('oak'),M('oakh');pl=plaster('old');RL=2.32;wx0,wx1,wz0,wz1=1.55,2.85,.86,2.55;dx0,dx1=1.25,2.20
    split_wall((W,0),(W,D),H,RL,b,pl);split_wall((W,D),(3.0,D),H,RL,b,pl);wall((3.0,D),(0,D),H,b,[(3.0-wx1,3.0-wx0,wz0,wz1)],.3);wall((0,D),(0,0),H,pl);wall((0,0),(W,0),H,pl,[(dx0,dx1,0,2.1)])
    boards(-.3,-.3,W+.3,D+.3,'y');slab(0,0,W,D,H,plaster('ceil'),False);cornice([(0,0),(W,0),(W,D),(0,D)],H,okh)
    for p,q in (((W,0),(W,D)),((W,D),(wx1+.1,D)),((wx0-.1,D),(0,D)),((0,D),(0,0))): trim(p,q,RL,'pic',okh)
    for p,q in (((W,0),(W,D)),((W,D),(0,D)),((0,D),(0,0))): trim(p,q,0,'basebig',okh)
    casing((dx0,0,0),0,dx1-dx0,2.1,ok);dr=door(dx1-dx0-.05,2.07,ok,4);dr.location=(dx0+.025,-.02,.012);dr.rotation_euler.z=1.52
    # hall side: brick over dark panelling, as in the reference
    wall((W+1,-.244),(-1.5,-.244),1.0,plaster('green'),[(W+1-dx1,W+1-dx0,0,1.0)],.01);wall((W+1,-.244),(-1.5,-.244),H-1.0,paperwall(),[(W+1-dx1,W+1-dx0,0,1.1)],.01,z=1.0);trim((W+1,-.24),(dx1+.14,-.24),1.0,'chair',okh);trim((dx0-.14,-.24),(-1.5,-.24),1.0,'chair',okh);light('POINT',(1.0,-2.9,2.2),16,WARM,.1)
    sash((wx1,D,wz0),PI,wx1-wx0,wz1-wz0,M('green'),3,(2,2),.10,view(),.62,vz=-.1);cm=cloth_mat('drape',(.022,.026,.030),.9,.10);tube([(wx0-.35,D-.13,2.66),(wx1+.35,D-.13,2.66)],.016,M('mahog'),0);[lathe([(.0,-.035),(.03,-.015),(.03,.015),(.0,.035)],M('mahog'),(q,D-.13,2.66),(0,PI/2,0),16) for q in (wx0-.37,wx1+.37)]
    curtain((wx0-.30,D-.13,.45),0,.70,2.20,cm,7,.04,.42,.33,1);curtain((wx1-.40,D-.13,.45),0,.70,2.20,cm,7,.04,.42,.33,-1);radiator(((wx0+wx1)/2+.15,D-.17,0),0,13,.70);light('AREA',((wx0+wx1)/2,D-.30,1.7),1.5,MOON,1.2,(-PI/2,0,0),name='moon',sizey=1.6)
    pipe([(.72,D-.05,H),(.72,D-.05,2.6),(.50,D-.05,2.5),(.50,D-.05,2.0)],.028);pipe([(.76,D-.05,H),(.76,D-.05,2.0)],.013);pipe([(W-.10,D-.06,0),(W-.10,D-.06,H)],.02);pipe([(W-.18,D-.06,0),(W-.18,D-.06,H)],.02);pipe([(1.0,D-.08,.14),(1.75,D-.08,.14),(1.75,D-.08,0)],.018);pipe([(1.0,D-.08,.32),(1.9,D-.08,.32),(1.9,D-.08,0)],.018)
    # wardrobe
    m=M('mahog');box((.06,D-.72,.10),(1.0,D-.10,2.0),m,.008,uvrot=True);box((.0,D-.78,2.0),(1.06,D-.06,2.10),m,.02);box((.03,D-.75,0),(1.03,D-.08,.12),m,.012);[box((x0,D-.735,.18),(x1,D-.72,1.94),m,.010,uvrot=True) for x0,x1 in ((.09,.52),(.54,.97))];[box((x0+.06,D-.745,.30),(x1-.06,D-.732,1.82),m,.012,uvrot=True) for x0,x1 in ((.09,.52),(.54,.97))];knob((.57,D-.735,1.05),(0,-1,0),'brass_old',None,.018)
    # washstand and mirror on the left wall
    wy=2.35;box((.04,wy-.42,.72),(.54,wy+.42,.745),m,.008);box((.07,wy-.38,.58),(.50,wy+.38,.72),m,.006);box((.06,wy-.36,.18),(.50,wy+.36,.20),m,.006)
    for x in (.09,.48):
        for y in (wy-.35,wy+.35): lathe([(.016,0),(.024,.03),(.016,.07),(.028,.16),(.026,.24),(.015,.28),(.024,.45),(.026,.60)],m,(x,y,0),seg=16)
    knob((.505,wy,.65),(1,0,0),'brass_old',None,.016);lathe([(.07,0),(.16,.035),(.165,.04),(.15,.036),(.06,.008),(0,.008)],M('porcelain'),(.32,wy+.02,.745),seg=36);ph('ornate_mirror_01',(.07,wy+.02,.80),PI/2,.95);ph('wicker_basket_01',(.28,wy-.02,.20),PI/2,1.05,mul=(.6,.5,.4));lathe([(.05,0),(.065,.03),(.05,.09),(.055,.11)],M('steel'),(.28,wy+.05,.26));lathe([(.03,0),(.034,.07),(.030,.07),(0,.005)],M('porcelain'),(.15,wy+.28,.745),seg=20)
    coat((.0,1.25,1.78),0,(.011,.009,.0075),True)
    # brass bed, head on the right wall
    bx0,bx1,by0,by1=2.35,W-.10,2.35,3.75;I=solid('bedbrass',(.14,.10,.055),.38,1,.4,.1,8,(.06,.045,.03));B=M('brass')
    def rail_end(x,h,scroll_):
        for y in (by0,by1): tube([(x,y,0),(x,y,h)],.021,I,0);lathe([(.03,-.015),(.034,0),(.022,.012)],B,(x,y,h),seg=18);lathe([(.012,0),(.034,.02),(.042,.045),(.034,.072),(0,.088)],B,(x,y,h),seg=22)
        for z in (.36,h-.12): tube([(x,by0,z),(x,by1,z)],.011,I,0)
        for i in range(1,9): y=by0+(by1-by0)*i/9;tube([(x,y,.36),(x,y,h-.12)],.008,I,0,res=3);lathe([(.008,-.02),(.016,0),(.008,.02)],B,(x,y,(h+.24)/2),seg=12)
        if scroll_:
            tube([(x,by0,h-.10),(x,by0+.20,h+.02),(x,by0+.42,h+.20),(x,(by0+by1)/2,h+.26),(x,by1-.42,h+.20),(x,by1-.20,h+.02),(x,by1,h-.10)],.013,I,.16);ym=(by0+by1)/2
            for s in (-1,1):
                for r,dy,z in ((.075,.12,h+.04),(.05,.30,h-.02),(.045,.10,h+.16)): ring((x,ym+s*dy,z),r,.007,I,(0,PI/2,0),n=26)
    rail_end(bx0,.95,False);rail_end(bx1,1.22,True);[tube([(bx0,y,.34),(bx1,y,.34)],.02,I,0) for y in (by0,by1)];lin=cloth_mat('linen',(.52,.46,.36),.95,0);box((bx0+.05,by0+.03,.36),(bx1-.05,by1-.03,.58),lin,.07)
    qm=T('quilt');mp=qm.n('Mapping');mp.inputs['Scale'].default_value=(1.05,1.15,1);qm.l(qm.uv(),mp.inputs[0]);qc=qm.img(f'{AS}/quilt.jpg',mp.outputs[0]);qh=qm.noise(9,4);qm.bsdf(Base_Color=qm.mix(1.,qc,(.56,.47,.36),'MULTIPLY'),Roughness=.95,Sheen_Weight=.25,Normal=qm.bump(qh,.5,.02))
    def drape(x,y,L,Wd,z=.60,edge=.30):
        yy=y;o=max(0,abs(y)-Wd/2);f=.018*math.sin(x*7+1.3)+.012*math.sin(x*13+y*3);puff=.022*math.sin(x*2.1+.4)*math.cos(y*2.4)
        if o>0: k=math.copysign(1,y);return (x,k*(Wd/2+.02+.05*(1-math.exp(-o*9))+f*min(1,o*5)),z-o*1.02+.02*math.exp(-o*20))
        return (x,y,z+puff+.012*math.cos(y/Wd*PI)+.006*math.sin(x*11)*math.sin(y*9))
    xm=(bx0+bx1)/2-.24;ym=(by0+by1)/2;ob=plane(1.50,2.05,qm.m,(xm,ym,0),(0,0,0),None,70,lambda x,y:drape(x,y,1.5,1.40));ob2=plane(.34,2.0,lin,(xm+.90,ym,0),(0,0,0),None,40,lambda x,y:drape(x,y,.34,1.40,.612))
    for (x,y,rz,ry,mt) in ((bx1-.24,by0+.36,.05,-.62,lin),(bx1-.24,by1-.36,-.04,-.60,lin),(bx1-.46,by0+.48,.18,-.72,cloth_mat('cush',(.24,.18,.10),.9,0)),(bx1-.50,by1-.55,-.15,-.75,cloth_mat('cush',(.24,.18,.10),.9,0))):
        bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=22,y_segments=22,size=1);bm2=bm
        up=[v for v in bm.verts];g=bmesh.ops.duplicate(bm,geom=bm.faces[:]+bm.verts[:]+bm.edges[:]);dn=[q for q in g['geom'] if isinstance(q,bmesh.types.BMVert)]
        for L_,s in ((up,1),(dn,-1)):
            for v in L_: x_,y_=v.co.x,v.co.y;f=((1-x_**4)*(1-y_**4))**.55;v.co=V((x_*.20*(1-.10*(1-abs(y_))**2*0-.05*y_*y_),y_*.30*(1-.05*x_*x_),s*.085*f+.006*math.sin(x_*6+y_*5)))
        bmesh.ops.reverse_faces(bm,faces=[f for f in bm.faces if all(v in set(dn) for v in f.verts)]) if False else None;bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.002);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);done(bm,mt,'pillow',(x,y,.80),(0,ry,rz),smooth=True)
    # nightstand, lamp, clock, books
    nx,ny=W-.34,1.88;box((nx-.27,ny-.24,.64),(nx+.27,ny+.24,.665),m,.008);box((nx-.23,ny-.20,.50),(nx+.23,ny+.20,.64),m,.006);box((nx-.22,ny-.19,.14),(nx+.22,ny+.19,.16),m,.005);knob((nx-.232,ny,.57),(-1,0,0),'brass_old',None,.014)
    for x in (-.21,.21):
        for y in (-.18,.18): lathe([(.014,0),(.022,.03),(.014,.07),(.024,.14),(.022,.20),(.013,.24),(.02,.38),(.022,.52)],m,(nx+x,ny+y,0),seg=14)
    lp=V((nx+.10,ny-.08,.665));lathe([(.07,0),(.07,.01),(.03,.03),(.012,.045)],B,lp,seg=28);tube([lp+V((0,0,.04)),lp+V((.05,.02,.20)),lp+V((.0,.0,.40)),lp+V((-.12,.0,.42)),lp+V((-.17,.0,.34))],.008,B,.10);noshadow(lathe([(.035,.045),(.05,.02),(.085,-.055),(.09,-.06)],shade_mat('white',2.2),lp+V((-.175,0,.31)),(0,.25,0),30));light('POINT',lp+V((-.18,0,.27)),13,WHITE,.035,flick=.02,name='bl')
    ph('alarm_clock_01',(nx-.08,ny+.10,.665),-PI/2-.3,.85,mul=(.5,.4,.3));box((nx-.21,ny-.12,.665),(nx-.03,ny+.05,.695),solid('bk9',(.05,.025,.018),.5),.004);books((nx-.18,ny+.16,.16),0,.18,.24);[box((nx+.02,ny-.12,.16+i*.034),(nx+.20,ny+.12,.192+i*.034),solid(f'bk{i+3}',((.03,.045,.035),(.08,.03,.02),(.05,.04,.025))[i%3],.5),.004) for i in range(4)]
    sconce((3.45,D,1.70),(0,-1,0),17,'white',s=1.1);light('POINT',(2.0,2.2,H-.25),7,WARM,.15).visible_glossy=False;ph('fancy_picture_frame_01',(W-.02,3.05,1.85),0,1.0,rot=(0,0,-PI/2),mul=(.55,.48,.40));rug(2.0,2.55,2.7,1.9,0)
    return dict(W=W,D=D,H=H,door=dr)
# ---------------------------------------------------------------- the street
def lamp_post(x,y,lit=26,h=4.05,yaw=0):
    I=M('iron');lathe([(.20,0),(.20,.10),(.16,.13),(.17,.40),(.13,.48),(.14,.55),(.10,.62),(.085,.95),(.10,.98),(.065,1.05),(.055,h-1.15),(.08,h-1.12),(.05,h-1.05),(.042,h-.35),(.07,h-.30),(.03,h-.20)],I,(x,y,0),seg=20);tube([(x-.32,y,h-.62),(x+.32,y,h-.62)],.013,I,0);[lathe([(0,-.025),(.022,0),(0,.025)],I,(x+s*.32,y,h-.62),seg=10) for s in (-1,1)];wheel((x,y-.07,h-1.55),(0,-1,0),.16,M('brass_old'),None,6,.07)
    c=V((x,y,h-.20));gl=noshadow(lathe([(.10,.02),(.185,.42)],glass('lampg',.06,(1,.86,.62),.22),c,(0,0,yaw+PI/4),4))
    for i in range(4): a=yaw+PI/4+i*PI/2;tube([c+V((.10*math.cos(a),.10*math.sin(a),.02)),c+V((.185*math.cos(a),.185*math.sin(a),.42))],.009,I,0)
    lathe([(.21,.42),(.20,.45),(.10,.56),(.08,.60),(.05,.62),(.055,.66),(.02,.70),(.012,.80),(0,.82)],I,c,(0,0,yaw+PI/4),4 if False else 8);lathe([(.105,0),(.105,.02)],I,c,(0,0,0),12)
    if lit: noshadow(lathe([(.0,.08),(.045,.12),(.055,.18),(.03,.27),(.0,.33)],emit((1,.52,.17),34,'gas'),c,seg=14));light('POINT',c+V((0,0,.20)),lit*1.30,(1,.53,.20),.07,flick=.05,name='lamp',reach=REACH)
def stwin(x,z,w,h,face,o,lit=0,arch=.10,parent=None,cols=3):
    """street window. o = wall x, face = +1 looks to +x"""
    e=link(bpy.data.objects.new('stw',None),parent);e.location=(o,x,z);e.rotation_euler=(0,0,PI/2 if face>0 else -PI/2);g=M('green');st=M('stone');y=.13 # local -y points into the street
    s=lambda a,b,m=g,bv=.004:box(a,b,m,bv,e)
    s((-w/2-.10,-.10,-.14),(w/2+.10,.14,0),st,.012)
    for a in (-1,1): s((a*w/2-.03,y-.03,0),(a*w/2+.03,y+.05,h))
    s((-w/2,y-.03,h-.06),(w/2,y+.05,h));s((-w/2,y-.03,h/2-.03),(w/2,y+.03,h/2+.03));s((-w/2,y-.03,0),(w/2,y+.05,.06))
    for i in range(1,cols): xx=-w/2+w*i/cols;s((xx-.012,y-.012,0),(xx+.012,y+.012,h),g,.002)
    for k in (.25,.75): s((-w/2,y-.012,h*k-.012),(w/2,y+.012,h*k+.012),g,.002)
    plane(w,h,glass('stpane',.03,(.7,.75,.8),.35),(0,y+.012,h/2),(PI/2,0,0),e)
    if lit: plane(w*1.16,h*1.06,image_mat(f'{AS}/room{int(x*7)%3}.jpg',emis=abs(lit)*2.6,tint=(1,.62,.28),key=('room',int(x*7)%3,lit)),(0,y+.16,h/2),(PI/2,0,0),e);
    else: plane(w*1.4,h*1.2,M('black'),(0,y+.35,h/2),(PI/2,0,0),e)
def shopfront(o,y0,y1,face,lit=.7):
    """dark green shopfront with panes, stall riser and fascia"""
    e=link(bpy.data.objects.new('shop',None));e.location=(o,(y0+y1)/2,0);e.rotation_euler=(0,0,PI/2 if face>0 else -PI/2);w=y1-y0;g=solid('shopgreen',(.022,.030,.022),.42,0,.4,.15,5,(.05,.042,.026));s=lambda a,b,m=g,bv=.008:box(a,b,m,bv,e)
    for a in (-1,1): s((a*w/2-.14,-.20,0),(a*w/2+.14,.05,2.95));s((a*w/2-.10,-.225,.25),(a*w/2+.10,-.20,2.55));s((a*w/2-.17,-.30,2.95),(a*w/2+.17,.05,3.35),g,.03)
    s((-w/2,-.16,0),(w/2,.05,.62));n=max(2,round(w/.7));[s((-w/2+.16+i*(w-.32)/n+.04,-.18,.14),(-w/2+.16+(i+1)*(w-.32)/n-.04,-.16,.52),g,.012) for i in range(n)]
    s((-w/2,-.24,2.60),(w/2,.05,3.12));s((-w/2+.2,-.255,2.68),(w/2-.2,-.24,3.04),pbr('green_metal_rust',(.20,.22,.14),.4,.6,1,.2),.006);s((-w/2-.12,-.34,3.12),(w/2+.12,.05,3.24),g,.02);s((-w/2,-.20,.62),(w/2,.0,.70),g,.01)
    for i in range(n+1): x=-w/2+.14+(w-.28)*i/n;s((x-.025,-.14,.70),(x+.025,-.06,2.60),M('mahog'),.005)
    s((-w/2+.1,-.14,2.10),(w/2-.1,-.06,2.15),M('mahog'),.005);plane(w-.28,1.9,glass('stpane',.03,(.7,.75,.8),.35),(0,-.09,1.65),(PI/2,0,0),e);plane(w-.2,2.0,emit((1,.55,.22),lit,'shopl'),(0,.55,1.6),(PI/2,0,0),e) if lit else None
    for i in range(7): lathe([(.05,0),(.07,.05),(.05,.16),(.03,.2),(.035,.23)],M('black'),(-w/2+.4+i*(w-.8)/6,.12,.72+(i%2)*.0),(0,0,0),12,e)
def entrance(o,yc,face,z0=.31):
    """the front door: the same pair of doors that stand in the lobby"""
    before=set(bpy.data.objects);ok=M('oak');st=M('stone');w,dh,th=1.70,2.35,.55;casing((-w/2,0,z0),0,w,dh+th+.06,ok,.3);box((-w/2,-.18,z0+dh),(w/2,-.06,z0+dh+.10),ok,.006);e=link(bpy.data.objects.new('tr',None));e.location=(-w/2,0,z0);leaded(w-.16,th-.14,dh+.13,.08,-.12,e,12,4)
    for x,rz in ((-w/2+.025,0),(w/2-.025,PI)): d=glazed_door(w/2-.03,dh-.02,ok);d.location=(x,-.10,z0+.012);d.rotation_euler=(0,0,rz)
    box((-1.35,-.62,.14),(1.35,.02,.235),st,.018);box((-1.15,-.34,.235),(1.15,.02,z0),st,.016);box((-1.02,-.02,z0),(-.85,-.0,3.35),st,.006)
    for sx in (-1,1): box((sx*1.0-.13,-.10,z0),(sx*1.0+.13,.03,3.42),st,.016);box((sx*1.0-.17,-.14,z0),(sx*1.0+.17,.03,z0+.34),st,.02)
    box((-1.30,-.24,3.42),(1.30,.03,3.62),st,.02);box((-1.42,-.34,3.62),(1.42,.03,3.72),st,.02)
    noshadow(plane(3.6,3.2,image_mat(f'{AS}/lobby_plate.jpg',emis=1.3,key='lobpl') if os.path.exists(f'{AS}/lobby_plate.jpg') else emit((1,.62,.32),.35,'lobglow'),(0,1.6,1.75),(PI/2,0,0)));[box((sx*1.5-.01,0,0),(sx*1.5+.01,1.6,3.4),M('black'),0) for sx in (-1,1)]
    for sx in (-1,1): c=V((sx*1.0,-.20,2.35));box(c+V((-.05,-.05,.19)),c+V((.05,.05,.23)),M('iron'),.01);noshadow(lathe([(.05,-.12),(.075,.18)],glass('lampg',.06,(1,.86,.62),.22),c,(0,0,PI/4),4));tube([c+V((0,.18,.27)),c+V((0,.02,.30)),c+V((0,0,.23))],.010,M('iron'),.03);flame(c+V((0,0,-.02)),1.3,None,70);light('POINT',c+V((0,0,.02)),3.4,(1,.53,.20),.05,flick=.05,name='doorlamp')
    return group((o,yc,0),PI/2 if face>0 else -PI/2,before,'entrance')
def facade(o,y0,y1,face,floors,seed,shop=None,lit=(),bays=None,fh=3.4,balcony=None,depth=1.,front=None):
    """brick front of one building. windows are real openings"""
    r=random.Random(seed);L=y1-y0;H=floors*fh+1.1;n=bays or max(2,round(L/2.4));bw=L/n;op=[];W_=[]
    for f in range(floors):
        for i in range(n):
            c=bw*(i+.5);w,h,z=(1.05,1.95,1.05+.0) if f==0 else (1.02,1.85-.12*(f>2),f*fh+1.0)
            if shop and f==0 and shop[0]<=y0+c<=shop[1]: continue
            if front and f==0 and abs(y0+c-front)<1.75: continue
            op.append((c-w/2,c+w/2,z,z+h,.13));W_.append((c,z,w,h,f,i))
    if front: op.append((front-y0-.85,front-y0+.85,.31,.31+2.98)) 
    if face>0: wall((o,y1),(o,y0),H,brick('out'),[(L-q[1],L-q[0],*q[2:]) for q in op],.32)
    else: wall((o,y0),(o,y1),H,brick('out'),op,.32)
    st=M('stone');fx=face
    for z,d,h in ((fh+.05,.09,.22),(H-.45,.14,.14),(H-.16,.24,.18)): box((o-.05*fx,y0,z),(o+d*fx,y1,z+h),st,.015)
    for a,b in (((y0,y1),) if not front else ((y0,front-1.15),(front+1.15,y1))): box((o-.05*fx,a,0),(o+.10*fx,b,.75),st,.015)
    if front: entrance(o,front,fx)
    for i in range(int(L/.42)): box((o,y0+.1+i*.42,H-.30),(o+.17*fx,y0+.24+i*.42,H-.16),st,.012)
    for c,z,w,h,f,i in W_:
        l=.0
        if (f,i) in lit: l=.50
        elif r.random()<.10: l=.09
        stwin(y0+c,z,w,h,fx,o,l);k=7;[box((o-.01*fx,y0+c-w/2-.05+(w+.1)*j/k+.006,z+h-.02),(o+.022*fx,y0+c-w/2-.05+(w+.1)*(j+1)/k-.006,z+h+.24),pbr('red_brick_03',(.60,.44,.36),.7,.9,.9,0,1.2,1.,PI/2,wet=.3),.006) for j in range(k)]
    if shop: shopfront(o,shop[0],shop[1],fx,shop[2] if len(shop)>2 else .7)
    y=(y0+.35 if r.random()<.5 else y1-.35);pipe([(o+.13*fx,y,H-.4),(o+.13*fx,y,.45),(o+.24*fx,y,.12)],.055,solid('oldcopper',(.20,.085,.045),.52,1,.4,.12,11,(.05,.035,.028)),'copper',2.2)
    if balcony:
        yb,zb=balcony;I=M('iron');box((o,yb-1.3,zb-.10),(o+1.05*fx,yb+1.3,zb),I,.01);[tube([(o,yb+s*1.15,zb-.75),(o+.35*fx,yb+s*1.15,zb-.55),(o+.95*fx,yb+s*1.15,zb-.10)],.028,I,.35) for s in (-1,1)]
        for a,b in (((o+1.02*fx,yb-1.27),(o+1.02*fx,yb+1.27)),((o,yb-1.27),(o+1.02*fx,yb-1.27)),((o,yb+1.27),(o+1.02*fx,yb+1.27))):
            [tube([(*a,zb+z),(*b,zb+z)],.017,I,0) for z in (.06,1.02,.94)];q=max(2,round(math.dist(a,b)/.16));[tube([(a[0]+(b[0]-a[0])*i/q,a[1]+(b[1]-a[1])*i/q,zb),(a[0]+(b[0]-a[0])*i/q,a[1]+(b[1]-a[1])*i/q,zb+1.02)],.008,I,0,res=1) for i in range(q+1)]
        [gear((o+1.03*fx,yb-.78+i*.78,zb+.50),.33,0,I,.03,(0,PI/2,0),16,6) for i in range(3)]
    return H
def bridge(y,z,x0,x1,roof=True,w=2.0):
    I=M('iron');
    for yy in (y-w/2,y+w/2):
        tube([(x0,yy,z),(x1,yy,z)],.09,I,0);tube([(x0,yy,z+1.05),(x1,yy,z+1.05)],.05,I,0);n=10;N_=24
        tube([(x0+(x1-x0)*i/N_,yy,z-1.15*(2*i/N_-1)**2-.08) for i in range(N_+1)],.07,I,0)
        for i in range(n+1):
            x=x0+(x1-x0)*i/n;tube([(x,yy,z-1.15*(2*i/n-1)**2-.08),(x,yy,z+(2.75 if roof else 1.05))],.045,I,0,res=2)
            if i<n: b=x0+(x1-x0)*(i+1)/n;tube([(x,yy,z),(b,yy,z+1.05)],.028,I,0,res=1);tube([(b,yy,z),(x,yy,z+1.05)],.028,I,0,res=1)
        if roof: tube([(x0,yy,z+2.75),(x1,yy,z+2.75)],.07,I,0)
    box((x0,y-w/2,z-.10),(x1,y+w/2,z),I,0)
    if roof:
        o=lathe([(w/2+.2,x0),(w/2+.2,x1)],solid('zinc',(.05,.055,.065),.5,.5),(0,y,z+2.45),(0,PI/2,0),28)
def steam(c,s=1,h=2.2,dens=.5,n=3,tint_=(.72,.66,.58)):
    """soft drifting steam: layered cards whose pattern rises"""
    t=T('steam');u=t.n('SeparateXYZ');t.l(t.uv(),u.inputs[0]);mp=t.n('Mapping');t.l(t.uv(),mp.inputs[0]);mp.inputs['Scale'].default_value=(1.3,1.6,1);oi=t.n('ObjectInfo');cb=t.n('CombineXYZ');t.l(t.math('MULTIPLY',oi.outputs['Random'],53),cb.inputs[0]);t.l(cb.outputs[0],cb.inputs[1]) if False else None;ad=t.n('VectorMath',operation='ADD');t.l(mp.outputs[0],ad.inputs[0]);t.l(cb.outputs[0],ad.inputs[1]);ns=t.noise(1.7,6,.58,ad.outputs[0],.7);x=t.math('MULTIPLY',t.math('ABSOLUTE',t.math('SUBTRACT',u.outputs[0],.5)),2);y=u.outputs[1]
    a=t.math('MULTIPLY',t.ramp(ns,.40,.78),t.math('MULTIPLY',t.ramp(x,1.,.25),t.math('MULTIPLY',t.ramp(y,0,.12),t.ramp(y,1.,.25))));d=t.n('BsdfDiffuse');d.inputs[0].default_value=(*tint_,1);tl=t.n('BsdfTranslucent');tl.inputs[0].default_value=(*tint_,1);m=t.n('MixShader');m.inputs[0].default_value=.5;t.l(d.outputs[0],m.inputs[1]);t.l(tl.outputs[0],m.inputs[2]);tr=t.n('BsdfTransparent');mx=t.n('MixShader');t.l(t.math('MULTIPLY',a,dens),mx.inputs[0]);t.l(tr.outputs[0],mx.inputs[1]);t.l(m.outputs[0],mx.inputs[2]);t.l(mx.outputs[0],t.out.inputs[0])
    S1.ANIM.append(lambda q,m=mp:setattr(m.inputs['Location'],'default_value',(q*.05,-q*.26,q*.05)));O=[]
    for i in range(n): o=noshadow(plane(s*(1+.25*i),h*(.8+.15*i),t.m,V(c)+V((R.uniform(-.1,.1)*s,(i-1)*.18,h*(.4+.075*i))),(PI/2,0,R.uniform(-.25,.25))));O.append(o)
    return O
DRY=True
def setts(x0,x1,y0,y1,w=.205,h=.125,pools=((.15,-1.7,.62,.30),(1.9,1.2,.42,.25),(-1.75,1.9,.55,.26),(1.25,5.6,.6,.35),(-1.1,8.5,.8,.4),(-2.3,-3.4,.4,.5))):
    """granite setts as real stones, wet, each with its own height, tilt and tone"""
    bm=bmesh.new();uv=bm.loops.layers.uv.verify();cl=bm.loops.layers.color.new('tone');rows=int((y1-y0)/h)
    for j in range(rows):
        y=y0+j*h;x=x0-R.uniform(0,w)
        while x<x1:
            ww=w*R.uniform(.72,1.18);a,b=max(x0,x),min(x1,x+ww)
            if b-a>.05 and not any(abs(abs((a+b)/2)-.72)<.0 for _ in (0,)):
                g=.008;z=R.uniform(-.007,.006)+.010*math.sin(a*1.7+y*.6)*math.sin(y*.9);tx,ty=R.uniform(-.045,.045),R.uniform(-.05,.05);c=((a+b)/2,y+h/2);P=[(a+g,y+g),(b-g,y+g),(b-g,y+h-g),(a+g,y+h-g)];P=[(p+R.uniform(-.006,.006),q+R.uniform(-.006,.006)) for p,q in P]
                f=lambda p,q,zz:(p,q,zz+z+(p-c[0])*tx+(q-c[1])*ty);k=.022;A=[bm.verts.new(f(p,q,-.045)) for p,q in P];B=[bm.verts.new(f(p,q,-.012)) for p,q in P];I1=[(p+(c[0]-p)*k/(ww/2)*.8,q+(c[1]-q)*k/(h/2)*.6) for p,q in P];C2=[bm.verts.new(f(p,q,-.001)) for p,q in I1];ce=bm.verts.new(f(c[0]+R.uniform(-.02,.02),c[1]+R.uniform(-.01,.01),.003+R.uniform(0,.004)));tn=R.uniform(.55,1.25);o=(R.uniform(0,5),R.uniform(0,5))
                for q in range(4):
                    r=(q+1)%4
                    for F in ((A[q],A[r],B[r],B[q]),(B[q],B[r],C2[r],C2[q]),(C2[q],C2[r],ce)):
                        fc=bm.faces.new(F);fc.smooth=True
                        for l in fc.loops: l[uv].uv=(l.vert.co.x+o[0],l.vert.co.y+o[1]);l[cl]=(tn,tn,tn,1)
            x+=ww
    t=T('sett');vc=t.n('VertexColor',layer_name='tone');mp=t.n('Mapping');mp.inputs['Scale'].default_value=(1.3,1.3,1);t.l(t.uv(),mp.inputs[0]);d=t.img(f'{PH}/tex/stone_pavers_diff.jpg',mp.outputs[0]);h_=t.n('HueSaturation');h_.inputs['Saturation'].default_value=.4;h_.inputs['Value'].default_value=1.7 if DRY else .55;t.l(d,h_.inputs['Color']);c=t.mix(1.,h_.outputs[0],vc.outputs[0],'MULTIPLY')
    fine=t.noise(55,5,.6);big=t.noise(.5,4,.55);med=t.noise(2.6,4);wet=t.math('MULTIPLY',t.ramp(big,.30,.62,.35,1.),t.ramp(med,.2,.6,.6,1.));c=t.mix(t.math('MULTIPLY',wet,.38 if DRY else .65),c,t.mix(1.,c,(.42,.42,.45),'MULTIPLY'));r=t.math('ADD',.76,t.math('MULTIPLY',fine,.14),clamp=True)                 # dry: no hard glints that jump from frame to frame
    t.bsdf(Base_Color=c,Roughness=r,Specular_IOR_Level=.32,Normal=t.bump(fine,.30,.004));done(bm,t.m,'setts',uv=False)
    pd=T('puddle');pd.bsdf(Base_Color=(.006,.006,.007),Roughness=.02,IOR=1.33,Normal=pd.bump(pd.noise(3,2),.02,.002))
    for x,y,a,b in pools:   # water standing in the low spots
        q=bmesh.new();n=40;ph1,ph2=R.random()*6,R.random()*6
        if DRY: q.free();continue
        q.faces.new([q.verts.new((x+a*math.cos(2*PI*i/n)*(1+.22*math.sin(3*2*PI*i/n+ph1)+.12*math.sin(5*2*PI*i/n+ph2)),y+b*math.sin(2*PI*i/n)*(1+.18*math.sin(2*2*PI*i/n+ph2)+.12*math.sin(7*2*PI*i/n+ph1)),.0015)) for i in range(n)]);done(q,pd.m,'puddle',uv=False)
LAMP=25.;REACH=8.5;SKYW=24.
def steamcar(c,yaw):
    """parked steam carriage: boiler and stack in front, closed cab behind, four spoked wheels"""
    before=set(bpy.data.objects);I=M('iron');br=M('brass_old');body=solid('carbody',(.030,.012,.010),.28,0,.3,.05,7,(.05,.04,.03),coat=.5);wd=M('mahog');cu=M('copper')
    box((-1.62,-.50,.56),(1.62,.50,.68),I,.02)
    for x,rr in ((-1.05,.60),(1.10,.50)):
        tube([(x,-.78,rr),(x,.78,rr)],.035,I,0)
        for sy in (-1,1):
            y=sy*.74;tube([(x+rr*math.cos(a),y,rr+rr*math.sin(a)) for a in np.linspace(0,2*PI,33)],.032,I,0,res=2);tube([(x+(rr-.05)*math.cos(a),y,rr+(rr-.05)*math.sin(a)) for a in np.linspace(0,2*PI,33)],.022,wd,0,res=2);lathe([(0,-.09),(.075,-.08),(.085,0),(.075,.08),(0,.09)],br,(x,y,rr),(PI/2,0,0),14)
            for k in range(10): a=2*PI*k/10;tube([(x+.06*math.cos(a),y,rr+.06*math.sin(a)),(x+(rr-.05)*math.cos(a),y,rr+(rr-.05)*math.sin(a))],.016,wd,0,res=1)
    box((-1.60,-.56,.68),(.18,.56,1.26),body,.05);box((-1.66,-.62,2.02),(.30,.62,2.12),body,.045);box((-1.60,-.585,1.24),(.18,.585,1.28),br,.006)
    for x in (-1.57,-.72,.13):
        for sy in (-1,1): box((x-.03,sy*.53-.03,1.26),(x+.03,sy*.53+.03,2.04),wd,.006)
    for sy in (-1,1): plane(1.70,.74,glass('carpane',.04,(.7,.75,.8),.4),(-.72,sy*.53,1.65),(PI/2,0,0))
    box((-1.4,-.45,1.02),(-1.0,.45,1.60),solid('seat',(.05,.012,.012),.7,0,.2,.1,9),.05)
    lathe([(0,-.60),(.22,-.585),(.33,-.52),(.35,-.45),(.35,.48),(.33,.52),(.20,.60),(0,.62)],cu,(.92,0,1.06),(0,PI/2,0),30);[lathe([(.352,-.02),(.366,-.02),(.366,.02),(.352,.02)],br,(.92+q,0,1.06),(0,PI/2,0),30) for q in (-.38,-.05,.30)]
    lathe([(.085,0),(.075,.10),(.070,.95),(.095,1.0),(.12,1.12),(.10,1.14)],I,(1.24,0,1.36),seg=18);lathe([(.12,0),(.13,.05),(.10,.16),(.03,.24),(0,.26)],br,(.72,0,1.38),seg=18);tube([(.40,.36,1.10),(.10,.42,1.05),(-.10,.50,.80)],.025,cu)
    for sy in (-1,1): lathe([(.06,-.10),(.10,-.02),(.115,.05),(.105,.06)],br,(1.56,sy*.36,1.16),(0,PI/2,0),16);noshadow(lathe([(0,.055),(.095,.055)],emit((1,.58,.22),9,'carlamp'),(1.56,sy*.36,1.16),(0,PI/2,0),16))
    light('POINT',(1.80,0,1.16),5,(1,.60,.29),.08,name='carlight',reach=6.);return group(c,yaw,before,'steamcar')
def crossing(xl,xr,co,pv):
    """where they came from: the wide street their own street runs into, with shops, lamps, tram rails and a parked carriage"""
    st_=R.getstate();R.seed(41);st=M('stone');I=M('iron')
    facade(xl+.6,46,62,1,4,31,(50.2,54.6,.45),{(2,1),(1,4)},6);facade(xr-1.3,46,62,-1,4,32,None,{(1,2)},6)
    for a,b in ((-22,-2.85),(2.85,22)): slab(a,60.6,b,62,.149,pv);[box((a+i*1.15,61.86,-.05),(a+(i+1)*1.15-.012,62.14,.155),st,.02) for i in range(int((b-a)/1.15))]
    slab(-22,71.6,22,74.2,.15,pv);[box((-22+i*1.15,71.46,-.05),(-22+(i+1)*1.15-.012,71.74,.155+R.uniform(-.004,.004)),st,.02) for i in range(38)]
    rl=solid('railtop',(.17,.14,.115),.46,1,.35,.05,9,(.04,.028,.020));[box((-22,y-.02,-.005),(22,y+.02,.009),rl,.003) for y in (66.2,67.64)]
    b=set(bpy.data.objects)
    facade(0,-17,-6.6,1,4,21,(-15,-8.5,.3),{(1,1),(2,3)},4);facade(0,-6.6,4.6,1,3,22,(-4.6,2.4,.55),{(1,1),(1,3)},5);facade(0,4.6,17,1,4,23,(6.2,13,.25),{(2,1),(1,3)},5)
    group((0,74.2,0),-PI/2,b,'farside')
    for x,y,w in ((-5.3,72.3,LAMP*1.2),(3.35,72.3,LAMP*1.2),(9,72.3,LAMP),(-12,72.3,LAMP),(-3.15,53.2,LAMP),(2.55,48.5,LAMP),(2.6,59.6,LAMP*1.2)): lamp_post(x,y,w)
    light('AREA',(-.8,72.9,2.6),11,(1,.55,.22),5.5,(PI/2,0,0),name='shopspill',sizey=1.4,reach=8.)                    # what the shop windows throw on the pavement and into the mist
    steamcar((-.75,70.4,0),0.03);steam((.55,70.4,2.4),.8,2.0,.45);steam((-4.2,66,.02),1.8,3.4,.40);steam((3.2,64.5,.02),1.6,3.0,.36)
    for x,z,n in ((-9.5,14.7,0),(-1.,11.3,1),(9.5,14.7,2)): box((x-1.2,75.4,z-1.4),(x+1.2,76.4,z+1.6),brick('out'),.02);[lathe([(.14,0),(.12,.55),(.15,.60)],solid('potc',(.12,.05,.03),.8),(x-.9+i*.45,75.9,z+1.6),seg=12) for i in range(5)]
    R.setstate(st_)
def set_street():
    """street along +y, 9.4 m wide between fronts, bending right in the distance"""
    xl,xr=-4.7,4.7;co=pbr('square_cobblestone',(.42,.38,.34),.62,.45,.72,-.10,1.7,.95,0,wet=0.,dirt=.5);pv=pbr('stone_pavers',(.52,.47,.42),.62,.5,.8,-.05,1.4,1.,0,wet=0.,dirt=.5)
    slab(-3.0,-12,3.0,70,-.035,solid('joint',(.018,.016,.014),.55,0,.3,.3,30));setts(-2.86,2.86,-11,34);slab(-22,62,22,71.6,-.006,co)
    for a,b in ((xl-.4,-2.85),(2.85,xr+.4)): slab(a,-12,b,62,.15,pv);k=a if a>0 else b;[box((k-.15,-12+i*1.15,-.05),(k+.15,-12+(i+1)*1.15-.012,.155+R.uniform(-.004,.004)),M('stone'),.022) for i in range(48)]
    st=solid('railtop',(.17,.14,.115),.46,1,.35,.05,9,(.04,.028,.020));rs=solid('railside',(.10,.07,.05),.62,.6,.4,.1,14,(.03,.02,.015))
    for x in (-.72,.72): box((x-.034,-12,-.01),(x+.034,67.3,.006),rs,.003);box((x-.017,-12,.0),(x+.017,67.3,.0085),st,.003);box((x-.075,-12,.001),(x-.045,60,.006),M('iron'),0);box((x+.045,-12,.001),(x+.075,60,.006),M('iron'),0)
    st_=R.getstate();R.seed(77);setts(-2.86,2.86,34,62,pools=((-1.9,46.5,.55,.26),))                       # the far end, where the film begins
    for k in (-2.85,2.85): [box((k-.15,-12+i*1.15,-.05),(k+.15,-12+(i+1)*1.15-.012,.155+R.uniform(-.004,.004)),M('stone'),.022) for i in range(48,64)]
    R.setstate(st_)
    facade(xl,-9,3.2,1,4,3,(-1.4,2.0,.30),{(1,1)},5,balcony=(-.6,4.35));facade(xl-2.2,5.2,16,1,4,5,None,{(2,3)},4);facade(xl,16,30,1,4,8,(19,23,.5),{(1,2),(3,4)},6);facade(xl+.6,30,46,1,3,9,None,{(1,1)},6)
    wall((xl-2.4,3.2),(xl,3.2),14.7,brick('out'));wall((xl,16),(xl-2.4,16),14.7,brick('out'));slab(xl-2.6,3.2,xl,16,.15,pv)
    facade(xr,-9,4.0,-1,4,13,(-.4,3.2,.26),{(1,3)},5);facade(xr,4.0,17,-1,5,14,None,{(3,1),(1,3)},5,front=8.0);facade(xr-.4,17,31,-1,4,15,(18,21.5,.6),{(1,3)},6);facade(xr-1.3,31,46,-1,4,16,None,{(2,2)},6)
    # far end: the bend, spires and roofs in the fog
    wall((-9,-12),(9,-12),12,brick('out'));far=solid('far',(.02,.022,.026),.9)
    crossing(xl,xr,co,pv)
    for x,y,h,r in ((-3.4,98,27,2.2),(6.5,106,31,2.6)): box((x-r,y-r,0),(x+r,y+r,h*.72),far,0);lathe([(r*1.15,h*.72),(r*.9,h*.78),(r*.5,h*.88),(.1,h*1.1),(0,h*1.18)],far,(x,y,0),seg=8)
    for x,y,z in ((xl-1.4,-1,14.7),(xl-1.8,9,14.7),(xr+1.2,1,14.7),(xr+1.3,12,18.),(xl-1.2,22,14.7),(xr+1.1,24,14.7)): box((x-.55,y-1.1,z-1.5),(x+.55,y+1.1,z+1.7),brick('out'),.02);[lathe([(.14,0),(.12,.55),(.15,.60)],solid('potc',(.12,.05,.03),.8),(x,y-.8+i*.4,z+1.7),seg=12) for i in range(5)]
    bridge(20.5,7.4,xl,xr-.4,True);bridge(36,5.6,xl+.6,xr-1.3,False)
    for x,y in ((-3.25,5.2),(3.25,1.6),(-3.3,17.5),(3.2,14.0),(-3.2,29.5),(3.0,27),(-3.05,38.7),(3.0,35.4),(-3.25,-6.9),(3.2,-9.6)): lamp_post(x,y,LAMP)
    # pipes, gauges and boxes on the near walls
    for o,f,ys in ((xl,1,(-5.4,-4.9,2.6)),(xr,-1,(-2.4,-1.9,3.6))):
        for i,y in enumerate(ys): box((o,y-.13,1.35),(o+f*.16,y+.13,1.85),M('brass_old'),.015);gauge((o+f*.16,y,1.70),(f,0,0),.085);wheel((o+f*.24,y,1.47),(f,0,0),.085,M('brass'));pipe([(o+f*.08,y-.05,1.35),(o+f*.08,y-.05,.16)],.02);pipe([(o+f*.08,y+.05,1.35),(o+f*.08,y+.05,.16)],.02);pipe([(o+f*.08,y,1.85),(o+f*.08,y,3.25)],.02)
        pipe([(o+f*.16,-8.8,4.7),(o+f*.16,-.5,4.7),(o+f*.16,-.5,5.2),(o+f*.16,3.0,5.2)],.085);pipe([(o+f*.15,-8.8,5.05),(o+f*.15,-1.0,5.05)],.06)
    pipe([(xr-.18,.0,.15),(xr-.18,.0,.62),(xr,.0,.68)],.11);ph('metal_trash_can',(xl+.65,3.0,.15),.4,1.,mul=(.4,.36,.33));ph('wooden_crate_01',(xr-.5,4.3,.15),1.4,1.,mul=(.5,.42,.36));ph('water_manhole_cover',(1.55,3.0,-.055),0,1.)
    for x,y in ((-2.35,-.2),(2.35,.9),(-2.3,9.5)): box((x-.32,y-.22,.001),(x+.32,y+.22,.006),M('black'),0);[box((x-.32,y-.2+i*.05,.004),(x+.32,y-.18+i*.05,.014),M('iron_rust'),.002) for i in range(9)]
    steam((-2.35,-.2,.02),1.0,2.3,.42);steam((2.35,.9,.02),1.0,2.6,.42);steam((3.4,16,.1),1.6,3.2,.35)
    # night sky: heavy cloud lit from below
    sk=T('sky');g=sk.n('SeparateXYZ');sk.l(sk.uv(),g.inputs[0]);mp=sk.n('Mapping');mp.inputs['Scale'].default_value=(2.4,1.1,1);sk.l(sk.uv(),mp.inputs[0]);n=sk.noise(1.6,7,.6,mp.outputs[0],.4);e=sk.n('Emission');sk.l(sk.mix(sk.ramp(n,.32,.72),(.0025,.0050,.016),(.010,.020,.056)),e.inputs[0]);sk.l(e.outputs[0],sk.out.inputs[0]);noshadow(plane(240,110,sk.m,(0,110,42),(PI/2,0,0)));o=noshadow(plane(300,300,sk.m,(0,30,60),(PI,0,0)))
    light('AREA',(0,14,24),SKYW,(.30,.52,1),26,(0,0,0),name='skyglow',sizey=60)
    return dict(xl=xl,xr=xr)
