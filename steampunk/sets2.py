from sets import *
import sets as S1
def alpha_img(path,rough=.88,val=.86,bump=.15):
    k=('aimg',path)
    if k in MATS: return MATS[k]
    t=T('cut');u=t.uv();i=bpy.data.images.load(path,check_existing=True);n=t.n('TexImage',image=i,extension='CLIP');t.l(u,n.inputs[0]);t.bsdf(Base_Color=t.mix(1.,n.outputs[0],(val,val*.965,val*.90),'MULTIPLY'),Roughness=rough,Alpha=n.outputs[1],Normal=t.bump(t.noise(35,4),bump,.002));MATS[k]=t.m;return t.m
def beams(x0,y0,x1,y1,h,n=6,along='y',size=(.16,.20)):
    m=pbr('dark_wood',(.34,.27,.22),.9,.6,1,.12,1.4,1.3,PI/2 if along=='y' else 0,dirt=.5);pl=pbr('brown_planks_03',(.26,.20,.16),.75,.7,1,.1,1.2,1.5,0 if along=='x' else PI/2,dirt=.5);slab(x0,y0,x1,y1,h,pl,False)
    for i in range(n):
        if along=='y': x=x0+(x1-x0)*(i+.5)/n;box((x-size[0]/2,y0,h-size[1]),(x+size[0]/2,y1,h),m,.012,uvrot=False)
        else: y=y0+(y1-y0)*(i+.5)/n;box((x0,y-size[0]/2,h-size[1]),(x1,y+size[0]/2,h),m,.012)
    return m
def pendant(c,h,watts,r=.21,swing=True,bulb=True,mat='iron'):
    """enamel shade on a cord with a bare filament bulb. returns the empty it swings from"""
    e=link(bpy.data.objects.new('pend',None));e.location=c;tube([(0,0,0),(0,0,-h)],.004,M('black'),0,e,2);lathe([(.03,0),(.032,-.03),(.012,-.045)],M('iron'),(0,0,0),(0,0,0),18,e)
    lathe([(.022,.0),(.024,-.05),(.035,-.07),(.06,-.085),(r*.62,-.115),(r,-.165),(r*1.015,-.168)],M(mat),(0,0,-h),(0,0,0),40,e);lathe([(r*.985,-.167),(r*.6,-.12),(.055,-.092),(.02,-.085)],solid('enamel',(.62,.58,.50),.35),(0,0,-h),(0,0,0),40,e)
    if bulb:
        q=V((0,0,-h-.15));noshadow(lathe([(.012,.055),(.016,.03),(.028,.0),(.030,-.02),(.022,-.045),(.0,-.056)],glass('bulb',.0,(1,.93,.8),0),q,(0,0,0),20,e))
        for a in range(5): b=a*2*PI/5;noshadow(tube([q+V((.007*math.cos(b),.007*math.sin(b),.02)),q+V((.010*math.cos(b),.010*math.sin(b),-.026))],.0012,emit((1,.62,.28),260,'fil'),0,e,2))
        l=light('POINT',(0,0,-h-.16),watts,(1,.76,.50),.028,flick=.012,name='bulb');l.parent=e
    return e
def pin(p,c=(.45,.02,.015)): lathe([(.001,0),(.001,.010),(.0065,.012),(.0075,.018),(.004,.022)],solid('pin%.2f'%c[0],c,.3),p,(PI/2,0,0),10)
def evidence_board(cx,y,cz,w=2.75,h=1.62):
    """faces -y. papers hang at true reading size; returns their centres"""
    cork=T('cork');n=cork.noise(120,3,.7);n2=cork.noise(900 if False else 420,2);cork.bsdf(Base_Color=cork.mix(cork.ramp(n,.35,.68),(.12,.068,.032),(.30,.19,.095)),Roughness=.95,Normal=cork.bump(n2,.6,.002));mh=M('oakh')
    box((cx-w/2,y-.012,cz-h/2),(cx+w/2,y,cz+h/2),cork.m,0)
    for a,b in (((cx-w/2-.05,y-.04,cz+h/2),(cx+w/2+.05,y,cz+h/2+.06)),((cx-w/2-.05,y-.04,cz-h/2-.06),(cx+w/2+.05,y,cz-h/2)),((cx-w/2-.05,y-.04,cz-h/2),(cx-w/2,y,cz+h/2)),((cx+w/2,y-.04,cz-h/2),(cx+w/2+.05,y,cz+h/2))): box(a,b,mh,.008)
    P={};z0=[0]
    def put(k,m,x,z,ww,hh,rot=0,pins=1,lift=.004):
        z0[0]+=.0007;yy=y-.0135-z0[0];cu=R.uniform(.002,.007)
        plane(ww,hh,m,(cx+x,yy,cz+z),(PI/2,rot,0),None,8,lambda a,b:(a,b,lift+cu*((b/hh-.5)**2*2+(a/ww)**2)+.004*max(0,abs(a/ww)*2-.8)));P[k]=V((cx+x,yy-.012,cz+z));q=V((math.sin(rot),0,math.cos(rot)))*hh*.46
        if pins: pin(P[k]+q+V((0,.004,0)))
        return P[k]+q
    # background scraps first, the user's own papers on top
    scraps=[('ph0',-1.18,-.10,.20,.15),('ph1',-.52,.62,.20,.15),('ph2',.50,.64,.19,.145),('ph3',1.17,.03,.21,.16),('ph4',-.63,-.63,.21,.16),('ph5',.56,-.60,.20,.15),('ph6',1.19,-.62,.19,.145),('ph7',.50,.12,.17,.13),('ph8',.0,.70,.22,.165),('ph9',.80,-.68,.19,.145),('ph10',-.50,.20,.17,.13),('ph11',-1.20,-.62,.19,.145)]
    ST=[]
    for k,x,z,a,b in scraps: ST.append(put(k,image_mat(f'{AS}/{k}.jpg',.5),x,z,a,b,R.uniform(-.08,.08)))
    for k,x,z,a,b in (('doc0',.90,-.36,.36,.375),('doc2',-.50,-.17,.255,.27),('doc3',.55,-.24,.22,.23),('doc1',-.47,.42,.20,.21),('doc4',1.17,.30,.24,.25),('doc5',-.90,-.68,.20,.21)): ST.append(put(k,image_mat(f'{AS}/{k}.jpg',.85),x,z,a,b,R.uniform(-.05,.05)))
    big=[('sterling',-.92,.36,.425,.585,.025),('thorne',.86,.35,.43,.585,-.02),('penn',.005,.36,.46,.575,.012)]
    A={k:put(k,alpha_img(f'{AS}/cut_{k}.png'),x,z,a,b,r) for k,x,z,a,b,r in big}
    A['oil']=put('oil',image_mat(f'{AS}/p_oil.jpg',.42,val=1.15),-.93,-.36,.36,.48,-.03);A['vance']=put('vance',alpha_img(f'{AS}/cut_vance.png'),.03,-.365,.52,.70,-.008)
    for i,(x,z) in enumerate(((-.62,.05),(1.02,-.10),(.40,-.42),(-.28,-.70),(-1.2,.68),(.33,.68),(-.40,.02),(.62,.03),(1.22,.62),(.38,-.72))): put(f'note{i}',image_mat(f'{AS}/note{i}.png',.9),x,z,.115,.082,R.uniform(-.12,.12),0)
    # red string: every lead runs to the poster
    red=solid('string',(.34,.012,.012),.8,0,.2);c=P['vance']+V((0,-.004,.09));k=0
    for q in [A['sterling'],A['thorne'],A['penn'],A['oil']]+ST[1:9:2]+ST[12:17]:
        a=PI*2*k*.381;t=c+V((.135*math.cos(a),0,.135*math.sin(a)));k+=1;m=(q+t)/2+V((0,-.006,-.012));tube([q+V((0,-.012,0)),m,t],.0013,red,.3,res=2);pin(t+V((0,.006,0)))
    ring(c+V((0,.004,0)),.135,.0012,red,(PI/2,0,0),n=40);return P
def tool_row(x,y0,z,n=8):
    for i in range(n): pass
def gear(c,r,n,mat,d=.02,rot=(PI/2,0,0),teeth=18,spokes=6,parent=None):
    e=link(bpy.data.objects.new('gear',None),parent);e.location=c;e.rotation_euler=rot;bm=bmesh.new();N=teeth*4;o=[];ri=r*.78
    for i in range(N): a=2*PI*i/N;k=r if i%4 in(0,1) else r*.88;o.append((k*math.cos(a),k*math.sin(a)))
    T0=[bm.verts.new((*p,d/2)) for p in o];B0=[bm.verts.new((*p,-d/2)) for p in o];T1=[bm.verts.new((ri*math.cos(2*PI*i/N),ri*math.sin(2*PI*i/N),d/2)) for i in range(N)];B1=[bm.verts.new((ri*math.cos(2*PI*i/N),ri*math.sin(2*PI*i/N),-d/2)) for i in range(N)]
    for i in range(N): j=(i+1)%N;bm.faces.new((T0[i],T0[j],T1[j],T1[i]));bm.faces.new((B0[j],B0[i],B1[i],B1[j]));bm.faces.new((T0[j],T0[i],B0[i],B0[j]));bm.faces.new((T1[i],T1[j],B1[j],B1[i]))
    done(bm,mat,'gear',parent=e);lathe([(r*.2,-d*.7),(r*.2,d*.7),(r*.09,d*.75)],mat,(0,0,0),(0,0,0),18,e)
    for i in range(spokes): a=2*PI*i/spokes;tube([(0,0,0),(ri*1.02*math.cos(a),ri*1.02*math.sin(a),0)],r*.05,mat,0,e,3)
    return e
def armillary(c,s=1):
    c=V(c);b=M('brass_old');lathe([(.12*s,0),(.12*s,.012*s),(.09*s,.02*s),(.03*s,.03*s),(.02*s,.05*s)],b,c)
    for i in range(4): a=i*PI/2+.3;lathe([(.012*s,.02*s),(.008*s,.06*s),(.014*s,.09*s),(.008*s,.13*s),(.012*s,.17*s)],b,c+V((.10*s*math.cos(a),.10*s*math.sin(a),0)),seg=12)
    z=c+V((0,0,.18*s));ring(z,.135*s,.008*s,b);ring(z,.112*s,.006*s,b,(PI/2,0,.3));ring(z,.108*s,.005*s,b,(PI/2,.4,1.3));ring(z,.10*s,.004*s,b,(.45,.2,0));lathe([(0,-.03*s),(.021*s,-.02*s),(.03*s,0),(.021*s,.02*s),(0,.03*s)],M('brass'),z,seg=18);tube([z-V((.05,.03,.10))*s,z+V((.05,.03,.10))*s],.003*s,b,0)
def flask(c,r=.075,liquid=(.10,.55,.05),fill=.45,neck=.10,glow=0):
    c=V(c);pr=[(r*math.sin(a),r-r*math.cos(a)) for a in np.linspace(.25,2.75,18)]+[(r*.24,2*r+neck*.6),(r*.32,2*r+neck*.62)];lathe([(0,.001)]+pr,realglass('rglass'),c,seg=32);zt=2*r*fill;L=[(max(.0,(r-.003)*math.sin(a)),r-(r-.003)*math.cos(a)) for a in np.linspace(.0,PI,24)];L=[p for p in L if p[1]<=zt];rr=math.sqrt(max(0,(r-.003)**2-(r-zt)**2));m=realglass('liq%.2f'%liquid[0],liquid,0,1.34)
    lathe(L+[(rr,zt),(0,zt)],m,c,seg=32)
def valve_tube(c,s=1):
    """old glowing radio-style valve"""
    c=V(c);lathe([(.022*s,0),(.022*s,.022*s),(.018*s,.026*s)],M('brass_old'),c,seg=18);noshadow(lathe([(.017*s,.026*s),(.021*s,.045*s),(.021*s,.085*s),(.012*s,.105*s),(.002*s,.112*s)],glass('bulb',.0,(1,.93,.8),0),c,seg=18));noshadow(lathe([(.006*s,.036*s),(.006*s,.08*s)],emit((1,.42,.10),34,'valve'),c,seg=8))
def crate(c,yaw=0,s=1,full=True):
    e=link(bpy.data.objects.new('crate',None));e.location=c;e.rotation_euler=(0,0,yaw);m=pbr('brown_planks_03',(.42,.30,.20),.8,.8,1,.1,1.2,1.)
    w,d,h=.46*s,.34*s,.28*s
    for k in range(3): z=k*h/3;[box(a,b,m,.003,e) for a,b in (((-w/2,-d/2,z+.003),(w/2,-d/2+.014,z+h/3)),((-w/2,d/2-.014,z+.003),(w/2,d/2,z+h/3)),((-w/2,-d/2+.014,z+.003),(-w/2+.014,d/2-.014,z+h/3)),((w/2-.014,-d/2+.014,z+.003),(w/2,d/2-.014,z+h/3)))]
    box((-w/2,-d/2,0),(w/2,d/2,.012),m,0,e)
    if full:
        for i in range(9): gear((R.uniform(-.4,.4)*w,R.uniform(-.35,.35)*d,h*R.uniform(.55,.95)),R.uniform(.035,.075),0,M(R.choice(('brass_old','iron_rust','steel'))),.012,(R.uniform(-.7,.7),R.uniform(-.7,.7),0),R.choice((14,18,22)),5,e)
def workbench(x0,y0,x1,y1,h,face='x-'):
    m=pbr('wood_table_worn',(.52,.42,.34),.95,.7,.95,.1,1.5,1.5,PI/2);d=pbr('dark_wood',(.44,.34,.27),.95,.65,.95,.1,1.4,1.2,0);n=4
    for i in range(n): a=x0+(x1-x0)*i/n;box((a+.001,y0,h-.055),(a+(x1-x0)/n-.001,y1,h+R.uniform(-.002,.002)),m,.006)
    for x in (x0+.05,x1-.05):
        for y in (y0+.06,(y0+y1)/2,y1-.06): box((x-.045,y-.045,0),(x+.045,y+.045,h-.055),d,.008,uvrot=True)
    box((x0+.03,y0+.05,h-.21),(x1-.03,y1-.05,h-.056),d,.004);L=y1-y0
    for i in range(3):
        a=y0+.12+(L-.24)*i/3;box((x0+.012,a+.02,h-.20),(x0+.035,a+(L-.24)/3-.02,h-.07),d,.006);my=a+(L-.24)/6;tube([(x0+.012,my-.05,h-.135),(x0-.018,my-.035,h-.15),(x0-.018,my+.035,h-.15),(x0+.012,my+.05,h-.135)],.006,M('iron'),.02)
    a,b=y0+.12,y0+.12+(L-.24)/3   # drawer stack nearest the camera
    for k in range(3): z=.08+k*.20;box((x0+.012,a,z),(x1-.1,b,z+.185),d,.008);tube([(x0+.012,(a+b)/2-.05,z+.1),(x0-.02,(a+b)/2-.035,z+.085),(x0-.02,(a+b)/2+.035,z+.085),(x0+.012,(a+b)/2+.05,z+.1)],.006,M('iron'),.02)
def stove(c,yaw=0,H=3.0):
    """cast iron pot stove with a glowing grate"""
    e=link(bpy.data.objects.new('stove',None));e.location=c;e.rotation_euler=(0,0,yaw);I=M('iron')
    for x in (-.17,.17):
        for y in (-.14,.14): lathe([(.018,0),(.028,.02),(.016,.06),(.03,.14)],I,(x,y,0),(0,0,0),12,e)
    box((-.24,-.21,.13),(.24,.21,.16),I,.008,e);box((-.21,-.18,.16),(.21,.18,.72),I,.012,e);box((-.25,-.22,.72),(.25,.22,.75),I,.010,e);lathe([(.12,0),(.10,.03),(.085,.05),(.082,.1)],I,(0,.02,.75),(0,0,0),28,e);tube([(0,.02,.8),(0,.02,H)],.078,I,0,e,8)
    for z in (1.4,2.2): ring((0,.02,z),.08,.007,I,parent=e)
    box((-.15,-.195,.36),(.15,-.18,.66),I,.008,e);box((-.105,-.20,.40),(.105,-.192,.60),emit((1,.20,.03),2.3,'grate'),0,e)
    for i in range(6): x=-.095+i*.038;tube([(x,-.205,.395),(x,-.205,.605)],.006,I,0,e,3)
    tube([(-.11,-.207,.50),(.11,-.207,.50)],.006,I,0,e,3);box((-.13,-.195,.20),(.13,-.18,.31),I,.006,e);l=light('POINT',(0,-.30,.48),1.1,(1,.32,.08),.07,flick=.22);l.parent=e
def bookshelf(x,y0,y1,H,d=.34,bays=2):
    """against the wall x, opening towards +x, runs along y"""
    m=pbr('dark_wood',(.48,.37,.29),1.,.65,.95,.1,1.3,1.2,0);L=(y1-y0)/bays;zs=[.62,1.02,1.42,1.82,2.22]
    for i in range(bays+1): y=y0+L*i;box((x,y-.02,0),(x+d,y+.02,H),m,.005,uvrot=True)
    box((x,y0-.03,H),(x+d+.02,y1+.03,H+.04),m,.006);box((x,y0,0),(x+.015,y1,H),m,0,uvrot=True);box((x,y0,0),(x+d+.05,y1,.60),m,.006)
    for i in range(bays*2): a=y0+(y1-y0)*i/(bays*2);box((x+d+.05,a+.02,.06),(x+d+.065,a+(y1-y0)/(bays*2)-.02,.55),m,.008,uvrot=True)
    for z in zs: box((x,y0,z-.02),(x+d,y1,z+.006),m,.003)
    for i in range(bays):
        a,b=y0+L*i+.03,y0+L*(i+1)-.03
        for j,z in enumerate(zs[:-1]):
            z+=.006;k=(i*5+j*3)%4;t=R.uniform(.35,.55)
            books((x+.05,a+(b-a)*t,z),-PI/2,(b-a)*t-.02,.29) if k!=2 else None
            q=a+(b-a)*t+.10
            if k==0: gear((x+.17,q+.10,z+.115),.105,0,M('brass_old'),.02,(0,PI/2,0),20,6);box((x+.10,q+.05,z),(x+.24,q+.15,z+.012),M('mahog'),.003)
            elif k==1:
                for u in range(3): flask((x+.16+.04*(u%2),q+u*.13,z),.045,((.4,.2,.05),(.1,.3,.25),(.35,.3,.1))[u],.4,.05)
            elif k==2: books((x+.05,b-.02,z),-PI/2,.40,.28);ph('vintage_microscope',(x+.18,a+.16,z),PI/2,.72)
            else: ph('brass_vase_03',(x+.18,q,z),0,1.1);ph('retro_multimeter',(x+.18,b-.13,z),PI/2,.6,mul=(.6,.45,.3)) if False else gear((x+.16,b-.13,z+.075),.07,0,M('iron_rust'),.018,(0,PI/2,0),16,5)
        z=zs[-1]+.006;ph('vintage_suitcase',(x+.18,a+.35,H+.04),PI/2,.62,('suitcase_01','suitcase_02')[i%2:i%2+1],(.55,.22,.14),.6,recenter=True)
        books((x+.05,b-.05,z),-PI/2,.5,.26)
def blood(c,seed=3):
    """still, dark pool with a real thickness at its edge, thin runs along the floorboards and a few drops around it"""
    rr=random.Random(seed);bm=bmesh.new();N=420;ph_=[rr.random()*6.28 for _ in range(26)];am=[.17,.11,.08,.055,.04,.035]+[.026/(1+.16*k) for k in range(20)]
    run=[(b+d+rr.uniform(-.05,.05),h,w_) for b in (0.,PI) for d,h,w_ in ((-.42,.15,.060),(-.10,.27,.040),(.20,.12,.070),(.47,.19,.045))]
    def rad(a): return 1+sum(am[k]*math.sin((k+2)*a+ph_[k]) for k in range(26))+sum(h*math.exp(-((math.remainder(a-b,2*PI))/w_)**2) for b,h,w_ in run)
    RA=[rad(2*PI*i/N) for i in range(N)];pr=[(1.0,.0),(.994,.0010),(.982,.0018),(.95,.0023),(.80,.0025)];R_=[]
    for s,z in pr: R_.append([bm.verts.new((.56*(s if s>.9 else s*min(1,1.12/RA[i]))*RA[i]*math.cos(2*PI*i/N),.42*(s if s>.9 else s*min(1,1.12/RA[i]))*RA[i]*math.sin(2*PI*i/N),z)) for i in range(N)])
    ce=bm.verts.new((0,0,.0025))
    for a,b in zip(R_,R_[1:]):
        for i in range(N): bm.faces.new((a[i],a[(i+1)%N],b[(i+1)%N],b[i]))
    for i in range(N): bm.faces.new((R_[-1][i],R_[-1][(i+1)%N],ce))
    for _ in range(26):                                                                # drops
        a=rr.random()*6.28;q=1.12+rr.random()**1.6*.75;r_=.003+.013*rr.random()**2.4;x,y=.60*q*math.cos(a),.46*q*math.sin(a);el=1+rr.random()*.9;A_=[[bm.verts.new((x+r_*f*(math.cos(a)*el*math.cos(u)-math.sin(a)*math.sin(u)),y+r_*f*(math.sin(a)*el*math.cos(u)+math.cos(a)*math.sin(u)),z)) for u in (2*PI*k/14 for k in range(14))] for f,z in ((1,0),(.86,.0008),(.5,.0013))]
        for g,h in zip(A_,A_[1:]):
            for k in range(14): bm.faces.new((g[k],g[(k+1)%14],h[(k+1)%14],h[k]))
        bm.faces.new(A_[-1])
    t=T('blood');n=t.noise(5,5);t.bsdf(Base_Color=t.mix(t.ramp(n,.32,.72),(.010,.0004,.0003),(.030,.0012,.0008)),Roughness=t.math('MULTIPLY_ADD',n,.10,.03),Coat_Weight=.6,IOR=1.40);return done(bm,t.m,'blood',c,smooth=True,uv=False)
def set_workshop():
    W,D,H=6.0,5.4,3.0;b=brick('dark');dx0,dx1=.95,1.85   # door in the front wall
    wall((0,0),(W,0),H,b,[(dx0,dx1,0,2.08)]);wall((W,0),(W,D),H,b);wall((W,D),(0,D),H,b);wall((0,D),(0,0),H,b)
    boards(0,-.3,W,D,'y');bm=beams(0,0,W,D,H,7,'y');casing((dx0,0,0),0,dx1-dx0,2.08,M('oak'));dr=door(dx1-dx0-.05,2.05,M('oak'),4);dr.location=(dx0+.025,-.02,.012)
    post=pbr('dark_wood',(.36,.28,.22),.9,.6,1,.12,1.4,1.3,0,dirt=.5);px=4.72;box((px-.08,D-.17,0),(px+.08,D-.01,H-.2),post,.012,uvrot=True)
    for s in (-1,1): tube([(px,D-.09,2.05),(px+s*.55,D-.09,2.72)],.052,post,0,None,1)
    P=evidence_board(2.72,D,1.62)
    bookshelf(0,2.15,5.05,2.42,.34,2)
    # chalkboard, wall lamp, stove, churn
    cb=T('chalk');n=cb.noise(3,5);cb.bsdf(Base_Color=cb.mix(cb.ramp(n,.3,.75),(.012,.016,.014),(.045,.05,.047)),Roughness=.9);ch=solid('chalkline',(.55,.55,.52),.95,0,.5,0,60);box((4.86,D-.02,1.10),(5.55,D,1.98),cb.m,0)
    for a,c in (((4.82,D-.035,1.06),(5.59,D,1.10)),((4.82,D-.035,1.98),(5.59,D,2.02)),((4.82,D-.035,1.10),(4.86,D,1.98)),((5.55,D-.035,1.10),(5.59,D,1.98))): box(a,c,M('oakh'),.005)
    for x,z,r in ((5.05,1.75,.09),(5.30,1.62,.13),(5.02,1.38,.06)): ring((x,D-.021,z),r,.0014,ch,(PI/2,0,0),n=40);tube([(x-r,D-.021,z),(x+r,D-.021,z)],.0011,ch,0);tube([(x,D-.021,z-r),(x+r*.7,D-.021,z+r*.7)],.0011,ch,0)
    for i,s in enumerate(('p = F / A','v = πDN/60','278 ?')): text(s,.055,ch,(5.18,D-.021,1.90-i*.0-.62*(i==1)-.70*(i==2)-.0),(PI/2,0,0),ext=.0004,font=None)
    sconce((4.42,D-.02,1.78),(0,-1,0),5.5,'white',s=1.05);stove((5.42,D-.42,0),-.35,H)
    lathe([(.13,0),(.14,.03),(.15,.25),(.135,.36),(.07,.42),(.065,.47),(.09,.48),(.09,.50),(.03,.53)],M('copper'),(4.72,D-.42,0),seg=32)
    # pipes on the back wall and right wall
    for x in (1.05,1.21): pipe([(x,D-.05,0),(x,D-.05,H)],.030);
    wheel((1.21,D-.10,1.45),(0,-1,0),.07,M('brass_old'));gauge((1.05,D-.10,1.75),(0,-1,0),.06)
    pipe([(4.35,D-.05,H),(4.35,D-.05,2.62)],.022)
    X=W-.06
    pipe([(X,.2,2.55),(X,4.15,2.55),(X,4.15,2.25),(X,4.0,2.15),(X,4.0,.95)],.030);pipe([(X,4.32,H),(X,4.32,.95)],.030);wheel((X-.05,4.0,1.55),(-1,0,0),.06,M('brass_old'))
    # workbench along the right wall
    by0,by1,bh=.95,4.25,.88;workbench(W-.86,by0,W-.06,by1,bh);sz=(1.52,1.98)
    for z,n in ((1.62,0),(2.08,1)):
        m=pbr('dark_wood',(.42,.33,.26),.95,.65,.95,.1,1.3,1.2,PI/2);box((W-.30,1.0,z-.03),(W-.01,3.45,z),m,.005)
        for y in (1.2,2.2,3.25): tube([(W-.02,y,z-.32),(W-.05,y,z-.10),(W-.25,y,z-.035)],.008,M('iron'),.15)
    for i in range(9): y=1.12+i*.13;(flask((W-.16,y,2.08),R.uniform(.035,.055),((.30,.12,.03),(.10,.2,.12),(.32,.25,.08))[i%3],R.uniform(.2,.6),.06) if i%4!=3 else lathe([(.04,0),(.045,.02),(.045,.12),(.02,.15),(.02,.18)],solid(f'jar',(.10,.045,.02),.2),(W-.16,y,2.08)))
    ph('chemistry_set',(W-.17,2.75,2.081),-PI/2,.8,('bottle_clear_a','beaker_med','bottle_clear_c'),recenter=True)
    books((W-.03,1.55,1.621),-PI/2,.45,.25);gauge((W-.16,1.95,1.76),(-1,-.2,0),.085,ang=100);box((W-.22,1.88,1.62),(W-.10,2.02,1.67),M('brass_old'),.008);ph('brass_goblets',(W-.17,2.35,1.621),0,.55);ph('vintage_oil_lamp',(W-.17,2.95,1.621),0,.5);flask((W-.17,3.2,1.62),.05,(.35,.10,.02),.6,.06)
    for i,(y,z,r,a) in enumerate(((3.20,1.30,.062,30),(3.02,1.30,.062,150),(2.76,1.30,.10,70),(2.50,1.30,.10,120))): gauge((W-.035,y,z),(-1,0,0),r,ang=a);pipe([(W-.05,y,z-r),(W-.05,y,1.02)],.011,'brass_old','brass_old')
    pipe([(W-.05,3.30,1.02),(W-.05,2.30,1.02),(W-.05,2.30,.90)],.014,'brass_old','brass_old',.3)
    for (y,z,r) in ((3.72,1.82,.13),(3.52,1.50,.11),(3.80,1.38,.09)): gear((W-.03,y,z),r,0,M('iron_rust'),.022,(0,PI/2,0),22,6)
    # tool panel
    box((W-.03,3.40,1.66),(W-.005,3.40,1.66),M('oak'),0)
    tl=['adjustable_wrench','cross_pein_hammer','combination_wrench','handsaw_wood'];
    ph('vintage_wooden_drawer_01',(W-.30,3.92,bh),-PI/2,.30,mul=(.55,.42,.34));ph('bench_vice_01',(W-.55,1.25,bh+.10),PI/2,.0+1.,hide=('Icosphere',));ph('brass_blowtorch',(W-.30,1.75,bh),2.2,1.05);ph('vintage_hand_drill',(W-.62,2.05,bh+.03),0,.85,rot=(PI/2,0,.6));ph('small_oil_can_01',(W-.22,3.55,bh),2.6,1);ph('cross_pein_hammer',(W-.70,2.75,bh+.015),0,.95,rot=(PI/2,0,1.1));ph('adjustable_wrench',(W-.62,3.35,bh+.015),0,1,rot=(PI/2,0,-.5))
    # small brass engine, coil and steam boiler
    e0=V((W-.42,2.25,bh));box(e0+V((-.13,-.22,0)),e0+V((.13,.22,.02)),M('mahog'),.004);lathe([(.045,-.10),(.05,-.09),(.05,.09),(.045,.10)],M('copper'),e0+V((0,.08,.09)),(PI/2,0,0));fly=gear(e0+V((0,-.13,.13)),.11,0,M('brass'),.018,(0,PI/2,0),26,6);tube([e0+V((0,-.02,.09)),e0+V((.02,-.13,.13))],.007,M('steel'),0);S1.ANIM.append(lambda s,g=fly:setattr(g,'rotation_euler',Euler((s*1.6,PI/2,0),'XYZ')))
    b0=V((W-.35,2.72,bh));lathe([(.075,0),(.075,.015),(.06,.02),(.06,.14),(.05,.17),(.02,.19),(.015,.24)],M('copper'),b0);valve_tube(b0+V((-.14,.06,0)),1.25);valve_tube(b0+V((-.14,-.07,0)),1.25);light('POINT',b0+V((-.16,0,.09)),.35,(1,.45,.14),.03,flick=.08)
    paper((W-.55,3.05,bh+.004),.42,.30,.1,f'{AS}/doc1.jpg');paper((W-.60,2.45,bh+.006),.24,.25,.7,f'{AS}/doc5.jpg')
    for i in range(6): tube([(W-.62+i*.018,3.62,bh+.01),(W-.63+i*.018,3.62+.17,bh+.01)],.004,(M('mahog'),M('brass'))[i%2],0)
    for c,yw,s in (((W-.62,1.95,0),.1,1.),((W-.55,2.62,0),-.15,.92),((W-.78,3.35,0),.3,.8),((W-.42,3.70,0),0,.9)): crate(c,yw,s)
    ph('treasure_chest',(W-.45,.45,0),-PI/2,.85,mul=(.6,.4,.35));ph('vintage_suitcase',(W-.95,.55,0),.3,.75,('suitcase_01',),(.55,.20,.14),.7,recenter=True)
    # the great desk, left foreground. top 2.5 x 1.05
    X0,X1,Y0,Y1,h=.75,3.05,1.55,2.60,.80;dm=pbr('wood_table_worn',(.46,.36,.28),.95,.7,.9,.08,1.6,1.7,0);dk=pbr('dark_wood',(.40,.31,.24),.95,.6,.9,.1,1.3,1.1,0)
    for i in range(6): a=Y0+(Y1-Y0)*i/6;box((X0,a+.0012,h-.05),(X1,a+(Y1-Y0)/6-.0012,h+R.uniform(-.0015,.0015)),dm,.006)
    for x0,x1 in ((X0+.05,X0+.60),(X1-.60,X1-.05)):
        box((x0,Y0+.07,.04),(x1,Y1-.07,h-.05),dk,.006)
        for k in range(3):
            z=.08+k*.225;box((x0+.03,Y0+.052,z),(x1-.03,Y0+.075,z+.20),dk,.009);mx=(x0+x1)/2;tube([(mx-.055,Y0+.05,z+.11),(mx-.04,Y0+.018,z+.09),(mx+.04,Y0+.018,z+.09),(mx+.055,Y0+.05,z+.11)],.007,M('iron'),.02)
    box((X0+.60,Y0+.10,h-.17),(X1-.60,Y1-.10,h-.05),dk,.004)
    t=h+.002;armillary((1.02,1.98,t),1.12)
    # articulated lamp
    lb=V((1.45,2.28,t));lathe([(.10,0),(.10,.012),(.07,.03),(.018,.04),(.014,.05)],M('iron'),lb,seg=32);j1=lb+V((0,0,.40));j2=j1+V((.24,-.16,.12));tube([lb,j1],.011,M('steel'),0);tube([j1-V((.09,-.06,.045)),j2],.010,M('steel'),0);lathe([(.02,-.02),(.022,0),(.02,.02)],M('iron'),j1,(PI/2,0,.6));hd=V((.32,-.30,-.9)).normalized();q=orient(-hd);lathe([(.02,.05),(.03,.03),(.05,.005),(.085,-.05),(.092,-.085),(.094,-.087)],M('steel'),j2-hd*.03,q,32);lathe([(.090,-.086),(.05,-.0),(.01,.0)],solid('enamel',(.62,.58,.50),.35),j2-hd*.03,q,32);lathe([(0,-.03),(.022,-.02),(.026,.0),(.012,.03)],emit((1,.72,.42),22,'dbulb'),j2+hd*.055,q,14)
    light('SPOT',j2+hd*.085,9,(1,.80,.55),.035,q,flick=.01,spread=2.35,name='desk')
    # chemistry stand with the green flask
    st=V((2.25,2.25,t));box(st+V((-.09,-.06,0)),st+V((.09,.06,.016)),M('iron'),.004);tube([st+V((.0,.03,0)),st+V((0,.03,.62))],.007,M('steel'),0);flask(st+V((-.16,.02,.26)),.075,(.10,.62,.04),.46,.10);ring(st+V((-.16,.02,.27)),.055,.004,M('steel'));tube([st+V((0,.03,.29)),st+V((-.11,.02,.27))],.005,M('steel'),0);tube([st+V((-.16,.02,.46)),st+V((-.16,.02,.60)),st+V((.02,0,.66)),st+V((.16,-.01,.52)),st+V((.17,-.01,.38))],.007,realglass('rglass'),.07);flask(st+V((.17,-.01,.27)),.035,(.5,.6,.3),.2,.03);light('POINT',st+V((-.16,-.10,.36)),.16,(.45,1,.25),.04,name='greenglow')
    candlestick(st+V((-.16,.02,0)),.13,True)
    lathe([(.05,0),(.055,.01),(.015,.13),(.014,.17),(.02,.18)],realglass('rglass'),st+V((-.36,.10,0)));lathe([(.045,.004),(.05,.012),(.030,.075),(0,.075)],realglass('liq2',(.45,.50,.05),0,1.34),st+V((-.36,.10,0)))
    lathe([(.052,0),(.055,.01),(.055,.12),(.035,.155),(.018,.165),(.018,.20)],realglass('rglass'),(1.72,2.12,t));lathe([(.049,.004),(.051,.012),(.051,.05),(0,.05)],realglass('amberliq',(.55,.15,.03),0,1.34),(1.72,2.12,t));lathe([(.016,.185),(.02,.215)],solid('corkp',(.30,.18,.09),.9),(1.72,2.12,t))
    box((1.78,2.24,t),(2.0,2.32,t+.04),M('brass_old'),.005)
    for i in range(3): valve_tube((1.82+i*.07,2.28,t+.04),1.05)
    light('POINT',(1.89,2.20,t+.12),.30,(1,.45,.14),.03,flick=.08)
    for i in range(5): z=t+i*.036;box((2.45,2.30,z),(2.72,2.50,z+.034),solid(f'tome{i%3}',((.09,.022,.016),(.075,.03,.02),(.05,.028,.018))[i%3],.5),.005)
    for i in range(16): paper((R.uniform(.95,2.95),R.uniform(1.62,2.45),t+.001+i*.0011),.21,.29,R.uniform(0,6),(f'{AS}/doc{i%6}.jpg' if i%3 else None))
    for i in range(12): paper((2.72+R.uniform(-.03,.03),2.02+R.uniform(-.03,.03),t+.02+i*.0035),.22,.30,1.4+R.uniform(-.18,.18))
    pgs=M('white')
    for s in (-1,1): plane(.17,.25,pgs,(1.98+s*.085*math.cos(.25),1.86+s*.085*math.sin(.25),t+.030),(0,0,.25),None,10,lambda a,b,s=s:(a,b,.012*math.sin((a*s/.17+.5)*PI)))
    box((1.80,1.725,t+.02),(2.16,1.995,t+.027),M('leather'),.002);ph('magnifying_glass_01',(1.62,1.72,t+.03),0,1.05,rot=(0,PI/2,1.0));ph('vintage_pocket_watch',(1.35,1.68,t+.03),0,1.1,rot=(-PI/2,0,.5));ph('seadogs_compass',(2.40,1.70,t+.02),1.,1.05);ph('stationery_supplies',(1.28,1.80,t+.03),.5,1,('pen_fancy',),recenter=True)
    lathe([(.025,0),(.03,.005),(.03,.035),(.014,.04),(.014,.052)],realglass('rglass'),(1.55,1.95,t));lathe([(.026,.003),(.026,.025),(0,.025)],M('black'),(1.55,1.95,t))
    for a,b in (((1.05,1.68,t+.04),(1.42,1.83,t+.04)),((2.45,2.18,t+.03),(2.92,2.10,t+.03)),((2.43,2.13,t+.03),(2.90,2.24,t+.035))): scroll(a,b,.026)
    for c in ((1.68,1.62,t+.03),(2.9,1.75,t+.03),(2.4,1.0,.035),(3.05,.85,.035),(3.3,3.4,.035),(2.0,3.1,.035)): crumple(c)
    for i in range(13): paper((R.uniform(1.6,4.6),R.uniform(.5,3.9),.003+i*.0004),.21,.29,R.uniform(0,6),(f'{AS}/doc{i%6}.jpg' if i%2 else None))
    # cables on the floor
    for a in range(5):
        x,y=R.uniform(3.8,5.0),R.uniform(1.2,4.4);pts=[(x+.3*math.cos(k*1.3+a)*(1+.1*k),y+.22*math.sin(k*1.3+a)*(1+.15*k),.006) for k in range(7)];tube(pts,.004,M('black') if a%2 else solid('redcab',(.22,.02,.015),.5),.18)
    # lamps
    p1=pendant((3.15,3.75,H-.2),.42,21);p2=pendant((W-.95,2.65,H-.2),.40,11,.17);light('AREA',(1.4,.12,2.5),1.0,(.62,.72,1),1.2,(PI/2-.5,0,0),name='fill',sizey=.5);light('AREA',(3.,2.6,H-.3),1.5,(1,.74,.5),2.2,(0,0,0),name='bounce');S1.ANIM.append(lambda s:setattr(p1,'rotation_euler',(.012*math.sin(s*1.1),.018*math.sin(s*.9+1),0)))
    # desk chair, pushed back
    chair((3.55,1.62,0),.5)
    return dict(P=P,door=dr,W=W,D=D,H=H,body=(3.95,2.75,0))
def chair(c,yaw):
    """swivel captain's chair with a torn leather seat"""
    e=link(bpy.data.objects.new('chair',None));e.location=c;e.rotation_euler=(0,0,yaw);m=pbr('wood_table_001',(.80,.62,.52),1.1,.75,.75,.05,.9,.9,0);le=M('leather')
    for i in range(4): a=i*PI/2+PI/4;d=V((math.cos(a),math.sin(a),0));tube([V((0,0,.20)),d*.12+V((0,0,.17)),d*.31+V((0,0,.085))],.024,m,.08,e,3);lathe([(0,-.028),(.02,-.02),(.028,0),(.02,.02),(0,.028)],M('iron'),d*.31+V((0,0,.032)),(PI/2,0,a),14,e)
    lathe([(.04,.16),(.03,.2),(.022,.24),(.022,.38),(.10,.40)],M('iron'),(0,0,0),seg=20,parent=e);box((-.25,-.24,.40),(.25,.24,.435),m,.014,e);bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=24,y_segments=24,size=.5)
    for v in bm.verts: x,y=v.co.x*2,v.co.y*2;f=(1-x**6)*(1-y**6);v.co=V((x*.235,y*.225,.435+.05*f-.018*math.exp(-(x*x+y*y)*2.5)+.004*math.sin(x*9+y*4)))
    done(bm,le,'seat',smooth=True,parent=e)
    for s in (-1,1):
        tube([(s*.235,-.17,.43),(s*.27,-.17,.56),(s*.265,-.16,.665)],.017,m,.05,e,4);tube([(s*.235,.10,.43),(s*.26,.12,.56),(s*.265,.13,.665)],.015,m,.05,e,4);box((s*.27-.028,-.22,.665),(s*.27+.028,.22,.69),m,.010,e);tube([(s*.20,.22,.43),(s*.21,.26,.75),(s*.205,.32,1.02)],.019,m,.15,e,4)
    box((-.235,.295,.95),(.235,.325,1.07),m,.014,e,rot=None)
    for i in range(6): x=-.145+i*.058;box((x-.018,.255,.47),(x+.018,.268,.97),m,.004,e,uvrot=True,rot=(-.10,0,0))
    return e
