"""Every set of the film. Each function builds one place in metres and returns useful points."""
from lib import *
import sys
ANIM=[]   # functions called with the time in seconds before each frame
def paperwall(tint_=(.50,.43,.36),img='damask',size=2.1):
    k=('wp',img,tint_)
    if k in MATS: return MATS[k]
    t=T('wallpaper');mp=t.n('Mapping');mp.inputs['Scale'].default_value=(1/size,1/size,1);t.l(t.uv(),mp.inputs[0]);c=t.img(f'{AS}/{img}.jpg',mp.outputs[0])
    st=t.ramp(t.noise(.8,6,.65,dist=.6),.45,.72);dr=t.noise(5,4)
    c=t.mix(1.,c,tint_,'MULTIPLY');c=t.mix(t.math('MULTIPLY',st,.55),c,(.10,.072,.045));t.bsdf(Base_Color=c,Roughness=t.math('ADD',.62,t.math('MULTIPLY',dr,.25)),Normal=t.bump(dr,.12,.002));MATS[k]=t.m;return t.m
def plaster(k='old'):
    return {'old':lambda:pbr('worn_plaster_wall',(.74,.62,.46),.8,.55,1,.1,.5,1.6,dirt=.5),'ceil':lambda:pbr('grey_plaster_03',(.70,.60,.47),.62,.5,1,.15,.7,2.6,dirt=.55),'grey':lambda:pbr('grey_plaster_03',(.60,.57,.50),.55,.45,1,.1,1.1,2.2,dirt=.6),'green':lambda:pbr('plastered_wall_04',(.17,.22,.16),.75,.8,.75,.05,.8,1.2,dirt=.45),'dado':lambda:pbr('worn_cracked_plaster',(.20,.18,.15),.62,.4,.9,.1,.35,2.2,dirt=.5)}[k]()
def brick(k='in'):
    return {'in':lambda:pbr('red_brick_03',(.86,.62,.50),.92,1.05,.95,.02,1.3,1.0,dirt=.42),'out':lambda:pbr('red_brick_03',(.66,.47,.38),.80,1.05,1.0,.06,2.0,1.0,dirt=.5),'dark':lambda:pbr('red_brick_03',(.66,.47,.39),.70,.95,.95,.02,1.3,1.0,dirt=.5)}[k]()
def split_wall(p0,p1,h,rail,low,high,openings=(),thick=.24):
    a=[(o[0],o[1],o[2],min(o[3],rail),*( [o[4]] if len(o)>4 and o[3]<=rail else [])) for o in openings if o[2]<rail];b=[(o[0],o[1],max(0,o[2]-rail),o[3]-rail) for o in openings if o[3]>rail]
    wall(p0,p1,rail,low,a,thick);wall(p0,p1,h-rail,high,b,thick,rail)
def boards(x0,y0,x1,y1,along='y',tex='wood_floor_worn',tint_=(.40,.29,.22),w=.14,rad=.05):
    """floor of real separate planks with gaps"""
    m=pbr('dark_wood',(.62,.50,.42),.95,.72,.85,rad,1.1,1.2,0 if along=='x' else PI/2,dirt=.45);slab(x0,y0,x1,y1,-.012,M('black'));L=(x1-x0) if along=='y' else (y1-y0);n=round(L/w);w=L/n;bm=bmesh.new();uv=bm.loops.layers.uv.verify()
    for i in range(n):
        s=(y0 if along=='y' else x0)-R.uniform(0,2.2);end=y1 if along=='y' else x1
        while s<end:
            e=min(end,s+R.uniform(1.6,3.2));a=max(s,y0 if along=='y' else x0)
            if e-a>.02:
                u0,u1=(x0 if along=='y' else y0)+i*w+.0012,(x0 if along=='y' else y0)+(i+1)*w-.0012;z=R.uniform(-.0014,.0012);tl=[R.uniform(-.0008,.0008) for _ in range(2)];o=(R.uniform(0,7),R.uniform(0,7));b=.0025
                P=[(u0,a+.001,z-.003),(u1,a+.001,z-.003),(u1,e-.001,z-.003),(u0,e-.001,z-.003)];Q=[(u0+b,a+.001+b,z+tl[0]),(u1-b,a+.001+b,z+tl[1]),(u1-b,e-.001-b,z+tl[1]),(u0+b,e-.001-b,z+tl[0])]
                if along=='x': P=[(p[1],p[0],p[2]) for p in P];Q=[(p[1],p[0],p[2]) for p in Q]
                A=[bm.verts.new(p) for p in P];B=[bm.verts.new(p) for p in Q]
                for f in [bm.faces.new(B)]+[bm.faces.new((A[j],A[(j+1)%4],B[(j+1)%4],B[j])) for j in range(4)]:
                    for l in f.loops: l[uv].uv=(l.vert.co.x+o[0],l.vert.co.y+o[1])
            s=e
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if sum(f.normal.z for f in bm.faces)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    return done(bm,m,'boards',uv=False)
def fire(c,w=.34,h=.34,watts=30,n=5,yaw=0):
    """coal bed and moving flames"""
    c=V(c);coal=T('coal');no=coal.noise(16,4);g=coal.ramp(no,.50,.66);b=coal.bsdf(Base_Color=(.02,.018,.016),Roughness=.9);coal.l(coal.mix(coal.ramp(no,.5,.75),(1,.12,.01),(1,.45,.10)),b.inputs['Emission Color']);coal.l(coal.math('MULTIPLY',g,9),b.inputs['Emission Strength'])
    for i in range(46):
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=R.uniform(.022,.042))
        for v in bm.verts: v.co*=R.uniform(.75,1.1)
        a=R.uniform(-.5,.5)*w;d=R.uniform(-.3,.3)*w*.7;done(bm,coal.m,'coal',c+Matrix.Rotation(yaw,3,'Z')@V((a,d,R.uniform(.0,.07)*(1-abs(a)/w))),(R.random()*6,)*3)
    t=T('fl');u=t.n('SeparateXYZ');t.l(t.uv(),u.inputs[0]);off=t.n('Combine'+'XYZ');mp=t.n('Mapping');t.l(t.uv(),mp.inputs[0]);mp.inputs['Scale'].default_value=(2.6,1.25,1);oi=t.n('ObjectInfo');add=t.n('VectorMath',operation='ADD');t.l(mp.outputs[0],add.inputs[0]);cb=t.n('CombineXYZ');t.l(t.math('MULTIPLY',oi.outputs['Random'],37),cb.inputs[0]);t.l(cb.outputs[0],add.inputs[1])
    ns=t.noise(2.2,4,.55,add.outputs[0],.5);x=t.math('MULTIPLY',t.math('ABSOLUTE',t.math('SUBTRACT',u.outputs[0],.5)),2);y=u.outputs[1]
    shp=t.math('SUBTRACT',t.math('SUBTRACT',t.math('MULTIPLY',ns,1.9),t.math('MULTIPLY',y,.95)),t.math('MULTIPLY',t.math('POWER',x,1.7),.75));a=t.ramp(shp,.12,.42)
    a=t.math('MULTIPLY',a,t.ramp(y,0,.10))
    e=t.n('Emission');t.l(t.mix(t.ramp(shp,.25,.85),(1,.17,.02),(1,.60,.18)),e.inputs[0]);t.l(t.math('MULTIPLY',t.math('POWER',a,1.4),13),e.inputs[1]);tr=t.n('BsdfTransparent');mx=t.n('MixShader');t.l(t.math('MULTIPLY',a,.8),mx.inputs[0]);t.l(tr.outputs[0],mx.inputs[1]);t.l(e.outputs[0],mx.inputs[2]);t.l(mx.outputs[0],t.out.inputs[0])
    for i in range(n): o=noshadow(plane(w*R.uniform(.5,.95),h*R.uniform(.7,1.1),t.m,c+Matrix.Rotation(yaw,3,'Z')@V((R.uniform(-.2,.2)*w,(i/(n-1)-.5)*w*.45,h*.42+.03)),(PI/2,0,yaw+R.uniform(-.3,.3))));o.visible_diffuse=False
    ANIM.append(lambda s,m=mp:setattr(m.inputs['Location'],'default_value',(0,-s*1.15,s*.35)));light('POINT',c+V((0,0,.16)),watts,(1,.42,.13),.10,flick=.32,name='fire')
def chandelier(c,watts=16,arms=3,drop=.75):
    c=V(c);b=M('brass_old');lathe([(.07,0),(.07,-.015),(.03,-.05)],b,c);z=c.z-drop
    for i in range(int(drop*.45/.035)): ring((c.x,c.y,c.z-.06-i*.034),.012,.0028,b,(PI/2,0,(i%2)*PI/2),n=10)
    tube([(c.x,c.y,c.z-drop*.5),(c.x,c.y,z+.05)],.008,b,0);lathe([(.008,.10),(.02,.08),(.012,.05),(.03,.03),(.045,.0),(.03,-.03),(.018,-.05),(.026,-.07),(.004,-.10)],b,(c.x,c.y,z))
    for i in range(arms):
        a=.5+2*PI*i/arms;d=V((math.cos(a),math.sin(a),0));q=V((c.x,c.y,z))+d*.30+V((0,0,.06));tube([V((c.x,c.y,z)),V((c.x,c.y,z-.05))+d*.12,V((c.x,c.y,z-.06))+d*.24,q-V((0,0,.03)),q],.008,b,.07);tube([V((c.x,c.y,z+.3)),V((c.x,c.y,z+.06))+d*.06],.004,b,0)
        lathe([(.012,-.02),(.034,-.01),(.036,.0),(.028,.012),(.036,.03)],b,q);noshadow(lathe([(.034,.03),(.056,.06),(.058,.09),(.044,.125),(.05,.155),(.058,.168)],shade_mat('tulip',2.6),q,seg=36,scallop=.12));flame(q+V((0,0,.05)),1,None,80);light('POINT',q+V((0,0,.09)),watts/arms,WARM,.05,flick=.05)
def rug(cx,cy,w,h,yaw=0,z=.006):
    t=T('rug');u=t.uv();c=t.mix(1.,t.img(AS+'/rug.jpg',u,True,'EXTEND'),(.62,.52,.48),'MULTIPLY');n=t.noise(240,2);t.bsdf(Base_Color=c,Roughness=.95,Sheen_Weight=.3,Normal=t.bump(n,.5,.003));o=plane(w,h,t.m,(cx,cy,z),(0,0,yaw),None,24,lambda x,y:(x,y,.004*math.sin(x*3.1+1)*math.sin(y*4.3)+ (.008*max(0,abs(x/w*2)-.93)/.07)));return o
def view(): return AS+'/night_sq.jpg'
def cornice(pts,h,mat,prof='crown'):
    for a,b in zip(pts,pts[1:]+pts[:1]): trim(a,b,h,prof,mat)
def fireplace(x,y,yaw,watts=7):
    """cast iron surround. (x,y) middle of the wall face, facing yaw+90"""
    e=link(bpy.data.objects.new('fp',None));I=M('iron');e.location=(x,y,0);e.rotation_euler=(0,0,yaw)
    def b(a,c,bv=.006,m=I): return box(a,c,m,bv,e)
    b((-.66,0,0),(-.44,.17,1.08));b((.44,0,0),(.66,.17,1.08));b((-.66,0,.80),(.66,.17,1.08));b((-.78,0,1.12),(.78,.27,1.165),.008);b((-.72,0,1.08),(.72,.22,1.12),.012)
    for s in (-1,1):
        b((s*.55-.075,.17,.16),(s*.55+.075,.185,.78),.007);b((s*.55-.05,.185,.2),(s*.55+.05,.195,.74),.005);b((s*.55-.12,.0,0),(s*.55+.12,.20,.14),.008);b((s*.55-.10,.17,.85),(s*.55+.10,.19,1.04),.008)
        for z in (.945,.3,.62): lathe([(.05,0),(.045,.012),(.03,.014),(.026,.022),(.012,.026)],I,(s*.55,.187,z),(-PI/2,0,0),20,e,scallop=0)
        for z in (.4,.47,.54): lathe([(.018,0),(.012,.01)],I,(s*.55,.194,z),(-PI/2,0,0),12,e)
    b((-.40,.17,.84),(.40,.188,1.05),.008);b((-.36,.188,.87),(.36,.196,1.02),.006)
    for i in range(-5,6): ring((i*.062,.197,.945),.026 if i%2 else .036,.0055,I,(PI/2,0,0),e,18)
    lathe([(.07,0),(.06,.014),(.04,.016),(.03,.028)],I,(0,.197,.945),(-PI/2,0,0),24,e)
    # inner arch, hood, throat
    b((-.44,.05,0),(-.30,.12,.80));b((.30,.05,0),(.44,.12,.80));b((-.30,.05,.62),(.30,.12,.80));bm=bmesh.new();P=[(-.27,.12,.66),(.27,.12,.66),(.20,.21,.47),(-.20,.21,.47)];f=bm.faces.new([bm.verts.new(p) for p in P]);done(bm,I,'hood',parent=e)
    for i in range(-2,3): ring((i*.075,.172,.555),.03,.005,I,(PI/2-.6,0,0),e,16)
    for q in (((-.30,-.28,0),(-.285,.06,.66)),((.285,-.28,0),(.30,.06,.66)),((-.30,-.29,0),(.30,-.28,.7)),((-.30,-.28,.66),(.30,.06,.68))): b(*q,0,solid('soot',(.010,.008,.007),.95,0,.4,.4,9))
    for z in (.20,.25,.30,.35): tube([(-.24,.05,z),(-.20,.155,z),(.20,.155,z),(.24,.05,z)],.0075,I,.05,e,3)
    for i in range(9): tube([(-.19+i*.0475,.15,.20),(-.19+i*.0475,-.16,.19)],.007,I,0,e,3)
    b((-.24,.10,.04),(.24,.14,.18),.01);box((-.80,0,0),(.80,.52,.03),pbr('concrete_wall_008',(.12,.12,.13),.8,.5,.7,0,.7),.006,e)
    w=Matrix.Translation((x,y,0))@Matrix.Rotation(yaw,4,'Z');fire(w@V((0,.0,.235)),.36,.34,watts,5,yaw);return e,w
def candlestick(c,h=.26,lit=False):
    lathe([(.045,0),(.045,.008),(.02,.02),(.01,.04),(.016,.06),(.009,.08),(.012,h*.6),(.008,h*.75),(.022,h*.86),(.012,h*.9)],M('brass'),c);lathe([(.010,h*.88),(.010,h*1.35),(.004,h*1.37)],solid('wax',(.7,.62,.48),.5,sss=.3),c)
    if lit: flame(V(c)+V((0,0,h*1.38)),.7);light('POINT',V(c)+V((0,0,h*1.42)),1.2,AMBER,.012,flick=.12)
def dbl_curtain(x0,x1,y,ztop,zbot,yaw,mat,lace):
    pass
def set_living(door_open=1.25):
    W,D,H,RL=4.6,5.0,3.05,2.42;ok,okh=M('oak'),M('oakh');dam=paperwall();pl=plaster('old');br=brick();wx0,wx1,wz0,wz1=1.72,2.98,.82,2.72;dx0,dx1=1.85,2.80;ky0,ky1=.70,1.70   # way to the kitchen in the right wall, beside the fireplace
    split_wall((0,0),(W,0),H,RL,dam,pl,[(dx0,dx1,0,2.1)]);split_wall((W,0),(W,D),H,RL,dam,pl,[(ky0,ky1,0,2.1)]);split_wall((W,D),(3.02,D),H,RL,dam,pl)
    wall((3.02,D),(0,D),H,br,[(3.02-wx1,3.02-wx0,wz0,wz1)],.3);split_wall((0,D),(0,0),H,RL,dam,pl)
    boards(-.3,-.3,W+.3,D+.3,'y');slab(0,0,W,D,H,plaster('ceil'),False)
    P=[(0,0),(W,0),(W,D),(0,D)];cornice(P,H,okh)
    for a,b in (((0,0),(W,0)),((W,0),(W,D)),((W,D),(wx1+.1,D)),((wx0-.1,D),(0,D)),((0,D),(0,0))): trim(a,b,RL,'pic',okh)
    for a,b in (((0,0),(dx0-.13,0)),((dx1+.13,0),(W,0)),((W,0),(W,ky0-.13)),((W,ky1+.13),(W,2.0)),((W,3.5),(W,D)),((W,D),(0,D)),((0,D),(0,0))): trim(a,b,0,'basebig',okh)
    casing((dx0,0,0),0,dx1-dx0,2.1,ok);casing((W,ky0,0),PI/2,ky1-ky0,2.1,ok);S3=sys.modules['sets3'];S3.passage((W+.24,(ky0+ky1)/2,0),-PI/2);S3.plate(f'{AS}/kitchen_plate.jpg',3.6,2.7,(W+7.6,(ky0+ky1)/2,1.35),(PI/2,0,-PI/2),1.3);light('AREA',(W+5.0,(ky0+ky1)/2,1.7),6,(1,.77,.50),1.0,(0,PI/2,0),name='kglow',sizey=1.4)
    dr=door24(dx1-dx0-.05,2.07);dr.location=(dx0+.025,-.20,.012);dr.rotation_euler=(0,0,0);dr.name='door24'
    wall((W+.5,-1.9),(-.5,-1.9),H,brick('in'));slab(-.5,-1.9,W+.5,-.24,0,pbr('rectangular_parquet',(.40,.27,.19),.95,.85,1.,.14,2.2,1.0,0,dirt=.5));light('POINT',(3.3,-1.1,2.1),13,WARM,.08,flick=.04)   # corridor outside
    # chimney breast and fire
    cb0,cb1=2.0,3.5;x=W-.34;split_wall((W,cb0),(x,cb0),H,RL,dam,pl,thick=.02);split_wall((x,cb0),(x,cb1),H,RL,dam,pl,[(.42,1.08,0,.72)],.05);split_wall((x,cb1),(W,cb1),H,RL,dam,pl,thick=.02)
    trim((x,cb0),(x,cb1),RL,'pic',okh,ext=.03);trim((x,cb0),(x,cb1),H,'crown',okh,ext=.1);trim((W,cb0),(x,cb0),H,'crown',okh);trim((x,cb1),(W,cb1),H,'crown',okh)
    e,fw=fireplace(x,(cb0+cb1)/2,PI/2)
    top=lambda a,b=.13:fw@V((a,b,1.165));ph('mantel_clock_01',top(.02),-PI/2,1.15);ph('brass_vase_03',top(.45),0,1.0);ph('brass_vase_04',top(-.62),1.,1.);candlestick(top(-.42,.12),.24);candlestick(top(-.52,.17),.19);ph('pocket_watch',top(.30,.15),2.0,1,rot=(PI/2-.25,0,PI/2+.6))
    ph('pocket_watch',top(-.24,.18),0,1,rot=(PI/2-.25,0,PI/2))
    mir=T('mirror');mir.bsdf(Base_Color=(.62,.60,.55),Metallic=1,Roughness=.05);picture((x-.03,(cb0+cb1)/2,1.95),(-1,0,0),.62,.62,None,None,'brass_old',.075,mir.m,0,.42)
    ph('vintage_oil_lamp',(W-.32,4.35,.79),0,.62)
    # window, curtains, radiator
    sash((wx1,D,wz0),PI,wx1-wx0,wz1-wz0,M('green'),3,(2,2),.10,view(),.55,vz=-.1);cm=cloth_mat('drape',(.022,.026,.030),.9,.10);lace=cloth_mat('lace',(.05,.055,.06),.9,.45)
    tube([(wx0-.35,D-.13,2.80),(wx1+.35,D-.13,2.80)],.016,M('mahog'),0)
    for q in (wx0-.37,wx1+.37): lathe([(.0,-.035),(.03,-.015),(.03,.015),(.0,.035)],M('mahog'),(q,D-.13,2.80),(0,PI/2,0),16)
    curtain((wx0-.30,D-.13,.42),0,.72,2.38,cm,7,.04,.42,.33,1);curtain((wx1-.42,D-.13,.42),0,.72,2.38,cm,7,.04,.42,.33,-1)
    for q in (wx0-.14,wx1+.14): ring((q,D-.13,1.21),.085,.008,M('brass_old'),(0,0,0))
    radiator(((wx0+wx1)/2,D-.17,0),0,13,.72);pipe([(3.05,D-.17,.10),(3.45,D-.10,.10),(4.2,D-.10,.10)],.016)
    pipe([(.62,D-.05,H),(.62,D-.05,2.6),(.42,D-.05,2.5),(.42,D-.05,1.15)],.030);pipe([(.66,D-.05,H),(.66,D-.05,1.15)],.014);wheel((.42,D-.10,1.62),(0,-1,0),.075,M('brass_old'));gauge((1.0,D-.03,1.95),(0,-1,0),.085,ang=60);gauge((.66,D-.06,1.80),(0,-1,0),.055,ang=120);pipe([(1.0,D-.03,1.86),(1.0,D-.03,1.15)],.009);box((.95,D-.06,1.60),(1.05,D-.005,1.74),M('brass_old'),.008)
    pipe([(W-.10,D-.06,0),(W-.10,D-.06,H)],.022);pipe([(W-.17,D-.06,0),(W-.17,D-.06,H)],.022)
    # bookcase left of the window
    mh=M('mahog');bx0,bx1,by=.10,1.36,D-.02
    for a,b in (((bx0,by-.32,0),(bx0+.035,by,1.15)),((bx1-.035,by-.32,0),(bx1,by,1.15)),((bx0-.02,by-.34,1.15),(bx1+.02,by,1.185)),((bx0,by-.02,0),(bx1,by,1.15)),((bx0,by-.31,.06),(bx1,by,.09)),((bx0,by-.31,.44),(bx1,by,.465)),((bx0,by-.31,.80),(bx1,by,.825))): box(a,b,mh,.004)
    for z in (.09,.465,.825): books((bx0+.05,by-.05,z),0,.44+R.random()*.1,.27);books((bx0+.70,by-.05,z),0,.46,.27)
    for i in range(3): box((.45,by-.27+i*.01,1.186+i*.034),(.72,by-.08,1.218+i*.034),solid(f'bk{i}',((.09,.03,.02),(.05,.045,.03),(.14,.09,.05))[i],.55),.004)
    ph('seadogs_compass',(1.08,by-.17,1.186),.6,1.1)
    # desk at the right, green lamp, papers
    dx,dy,dz=W-.03,4.15,.79;ph('vintage_wooden_drawer_01',(W-.40,4.22,0),-PI/2,.72,mul=(.5,.36,.30));lp=V((W-.32,4.35,dz))
    noshadow(lathe([(.17,.0),(.165,.02),(.13,.075),(.07,.115),(.03,.13)],shade_mat('green',1.4),lp+V((0,0,.36)),seg=32));light('POINT',lp+V((0,0,.40)),7,WHITE,.04,flick=.03);flame(lp+V((0,0,.36)),1,None,40)
    paper((W-.42,3.98,dz+.004),.21,.29,1.4);paper((W-.55,4.10,dz+.006),.21,.29,1.8);books((W-.09,3.90,dz),-PI/2,.26,.22)
    # chairs, table, glasses, coat
    ph('ArmChair_01',(1.08,2.52,0),1.97,1.05,mul=(.13,.115,.115),sat=.5);ph('ArmChair_01',(1.12,3.78,0),1.13,1.05,mul=(.13,.115,.115),sat=.5);ph('side_table_tall_01',(.95,3.15,0),.4,.82);tt=V((.95,3.15,.625));tumbler(tt+V((-.115,.045,0)),.85,.095,.038);tumbler(tt+V((-.015,.125,0)),.0,.095,.038);decanter(tt+V((.045,-.075,0)),.45)
    box(tt+V((.05,.03,0)),tt+V((.18,.13,.03)),solid('redbook',(.10,.025,.02),.5),.004,rot=None)
    rug(2.55,2.75,2.75,1.85,PI/2);chandelier((2.35,2.6,H),15)
    coat((.03,2.05,1.75));picture((.02,2.65,1.75),(1,0,0),.34,.46,f'{AS}/night.jpg',None,'mahog',.035);ph('fancy_picture_frame_01',(.02,1.25,1.70),PI/2,1.0,rot=(0,0,PI/2));ph('hanging_picture_frame_03',(3.55,D-.03,1.55),0,.9,rot=(0,0,0))
    umbrella((.22,2.02,0));ph('vintage_grandfather_clock_01',(.24,.38,0),PI/2,1.);light('AREA',(2.35,D-.30,1.9),.55,MOON,1.1,(-PI/2,0,0),name='moon',sizey=1.7)
    return dict(W=W,D=D,H=H,door=dr,table=tt,fire=fw)
def tumbler(c,fill=.5,h=.085,r=.034):
    lathe([(r*.9,0),(r,h),(r*.93,h),(r*.82,.012),(.0,.010)],realglass('rglass'),c,seg=28)
    if fill: lathe([(r*.80,.0125),(r*(.82+.1*fill),.0125+(h-.02)*fill),(0,.0125+(h-.02)*fill)],realglass('whisky',(.85,.38,.09),0,1.36),c,seg=28)
def decanter(c,fill=.5):
    lathe([(.05,0),(.055,.02),(.055,.11),(.02,.15),(.016,.20),(.026,.215)],realglass('rglass'),c,seg=28);lathe([(.049,.006),(.0535,.02),(.0535,.02+.09*fill),(0,.02+.09*fill)],realglass('whisky',(.85,.38,.09),0,1.36),c,seg=28);lathe([(.012,.205),(.012,.22),(.028,.235),(.028,.26),(.006,.275)],realglass('rglass'),c,seg=8)
def coat(c,yaw=0,col=(.045,.036,.024),hat=False,h=1.05):
    """coat hanging from hooks on a wall facing +x (yaw turns it)"""
    e=link(bpy.data.objects.new('coat',None));e.location=c;e.rotation_euler=(0,0,yaw);box((0,-.30,-.05),(.022,.30,.05),M('mahog'),.006,e)
    for y in (-.2,0,.2): tube([(.02,y,-.01),(.07,y,-.03),(.10,y,.02),(.085,y,.05)],.006,M('iron'),.03,e,3);tube([(.02,y,.02),(.08,y,.06),(.12,y,.13)],.006,M('iron'),.03,e,3)
    m=cloth_mat('wool',col,.95,.02,700);N,K=64,40;bm=bmesh.new();G=[]
    for j in range(K+1):
        t=j/K;w=.05+.17*min(1,t*5)**.7+.05*t;d=.03+.075*min(1,t*4)**.8;row=[]
        for i in range(N):
            a=2*PI*i/N;f=1+.16*math.sin(5*a+2.2*t)*t+.07*math.sin(11*a+5*t)*t;row.append(bm.verts.new((.105+d*math.cos(a)*f,.0+w*math.sin(a)*f+.012*math.sin(t*4),-.02-h*t+.015*math.sin(3*a))))
        G.append(row)
    for a,b in zip(G,G[1:]):
        for i in range(N): bm.faces.new((a[i],a[(i+1)%N],b[(i+1)%N],b[i]))
    done(bm,m,'coat',smooth=True,parent=e)
    for s in (-1,1): tube([(.10,s*.17,-.13),(.13,s*.245,-.35),(.15,s*.235,-.62),(.165,s*.225,-.80)],.052,m,.2,e,6)
    if hat: lathe([(.17,-.01),(.165,.0),(.095,.012),(.095,.02),(.088,.09),(.07,.115),(.02,.105)],cloth_mat('felt',(.014,.011,.008),.9,0),(.13,.2,.08),(0,PI/2-.35,0),36,e)
    return e
def umbrella(c):
    c=V(c);b=M('brass_old')
    for z in (.02,.5): ring(c+V((0,0,z)),.115,.007,b,n=28)
    for i in range(4): a=i*PI/2+.4;tube([c+V((.115*math.cos(a),.115*math.sin(a),0)),c+V((.115*math.cos(a),.115*math.sin(a),.5))],.006,b,0,None,3)
    lathe([(.115,0),(.115,.015),(0,.02)],M('iron'),c);d=V((.05,.03,.9)).normalized();o=c+V((-.03,-.02,.03));lathe([(.004,0),(.012,.05),(.034,.45),(.03,.55),(.012,.60)],solid('silk',(.012,.012,.014),.45,sheen=.5),o,orient(d),10,scallop=0)
    p=o+d*.6;tube([p,p+d*.16,p+d*.25+V((.04,0,0)),p+d*.21+V((.09,0,0)),p+d*.15+V((.095,0,0))],.011,M('mahog'),.04)
