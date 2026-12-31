"""The film, second version: long takes, recorded human motion, spoken lines with moving mouths. Times in seconds inside the shot."""
from moves import *
import face
import sets,sets2,sets3,scans
paperwall_=lambda:sets.paperwall()
VO=json.load(open(ROOT+'/vo.json'));SH={};ORDER=[]
def shot(name,set_,dur,L=None,sfx=(),**kw):
    def d(f): SH[name]=dict(name=name,set=set_,dur=dur,vo=list(L.vo) if L else [],sfx=list(sfx),fn=f,**kw);ORDER.append(name);return f
    return d
class Lines:
    """lines(2.0,'T01',.35,'R01',...): each line starts the given pause after the last one ends"""
    def __init__(s,t,*a):
        s.vo=[];s.s={};s.e={}
        for q in a:
            if isinstance(q,str): s.vo.append((q,round(t,3)));s.s[q]=t;t+=VO[q]['dur'];s.e[q]=t
            else: t+=q
        s.end=t
def walk(P,t0=0.,v=.85):
    """even pace through points -> timed path"""
    o=[(t0,*P[0])];t=t0
    for a,b in zip(P,P[1:]): t+=math.dist(a[:2],b[:2])/v;o.append((t,*b))
    return o
HT=dict(rook=1.80,tess=1.68,prof=1.78)
class Stage:
    def __init__(s,sh): s.sh=sh;s.n=round(sh['dur']*FPS);s.rigs={};s.acts=[];s.mv={};s.q=[];s.camo=None
    def rig(s,k):
        if k not in s.rigs:
            s.rigs[k]=r=Rig(k,HT[k]);r.arm.data.pose_position='POSE'
            if k in face.MP: face.mouth(r)
            face.life(r)
            if k=='rook': s.gun=pistol();armed(r,s.gun)
        return s.rigs[k]
    def head(s,k,dz=0.):
        """where somebody's face is at time t, from the planned route"""
        def f(t):
            if k not in s._w: a=s.mv[k];tt,X,yaw=a.want(s.n);s._w[k]=(tt,X)
            tt,X=s._w[k];return V([float(np.interp(t,tt,X[:,i])) for i in range(3)])+V((0,0,HT[k]*.925+dz))
        return f
    _w=None
    def act(s,who,path,gun=0,look=(),talk=None,**kw):
        """talk: moments with speaking gestures; by default while this person speaks"""
        s._w=s._w or {};path=path if isinstance(path,list) else [(0.,*path)]
        if talk is None: talk=[(t+.1,t+VO[k]['dur']+.3) for k,t in s.sh['vo'] if VO[k]['who']==who]
        m=Mover(s.rig(who),path,talk=talk or [],**kw);s.mv[who]=m;m.lk=[(a,b,s.head(c) if isinstance(c,str) else c,*w) for a,b,c,*w in look];s.q.append((who,m,gun));return m
    def finish(s):
        for who,m,gun in s.q:
            if who=='tess' and 'rook' in s.mv and hasattr(s.mv['rook'],'ix'): m.avoid=onsets(s.mv['rook'].ix)          # two people never walk in step
            m.bake(s.n);s.acts.append(m)
            if gun: gunkeys(s.gun,m,gun)
            if who in face.MP: face.speak(m.r,s.n,[(k,t) for k,t in s.sh['vo'] if VO[k]['who']==who])
    def corpse(s,x,y,yaw,layer=None):
        """one frozen pose. nothing moves"""
        r=s.rig('prof');r.place((x,y,0),yaw);M=r.fk(r.sample('idle',24.));(layer or fallen)(r,M,0.);r.set_keys({0:(V((x,y,0)),yaw,r.bake(M))})
    def cam(s,keys,mm=35,fstop=None,focus=None,hand=1.,soft=.9):
        """keys: [(t,loc,target)], one flowing move with a slight human unsteadiness. focus: metres, or 'rook'/'tess', or [(t,name)]"""
        o=camera(keys[0][1],keys[0][2],mm,fstop=fstop,focus=2);F=np.arange(0,s.n+3);T_=(F-1)/FPS;sd=sum(map(ord,s.sh['name']));kt=[k[0] for k in keys];pad=int(soft*FPS*3);tt=(np.arange(-pad,len(F)+pad)-1)/FPS
        g=lambda j,i:gf(np.interp(tt,kt,[k[j][i] for k in keys]),soft*FPS,mode='nearest')[pad:pad+len(F)];Lo=np.stack([g(1,i) for i in range(3)],1);Ta=np.stack([g(2,i) for i in range(3)],1)
        w=lambda a:sum(np.sin(T_*f+a*7.1+sd+i*2.3)*k for i,(f,k) in enumerate(((.55,1),(1.3,.45),(2.6,.16))));Lo=Lo+np.stack([w(1),w(2),w(3)],1)*.0040*hand;ds=np.linalg.norm(Ta-Lo,axis=1);Ta=Ta+np.stack([w(4),w(5),w(6)],1)*.0045*hand*np.maximum(1,ds*.4)[:,None]
        Qs=[]
        for l,t in zip(Lo,Ta): q=V((t-l).tolist()).to_track_quat('-Z','Y');q=q if not Qs or Qs[-1].dot(q)>=0 else -q;Qs.append(q)
        a=bpy.data.actions.new('cam');sl=a.slots.new('OBJECT','cam');cb=a.layers.new('l').strips.new(type='KEYFRAME').channelbag(sl,ensure=True);ad=o.animation_data_create();ad.action=a;ad.action_slot=sl
        for dp,i,vals in [('location',i,Lo[:,i]) for i in range(3)]+[('rotation_quaternion',i,[q[i] for q in Qs]) for i in range(4)]:
            fc=cb.fcurves.new(dp,index=i);fc.keyframe_points.add(len(F));co=np.empty(len(F)*2);co[0::2]=F;co[1::2]=vals;fc.keyframe_points.foreach_set('co',co);fc.keyframe_points.foreach_set('interpolation',[1]*len(F));fc.update()
        if focus is None: fo=ds
        elif isinstance(focus,(int,float)): fo=np.full(len(F),float(focus))
        else:
            FS=[(-9,focus)] if isinstance(focus,str) or hasattr(focus,'__len__') and len(focus)==3 and not isinstance(focus[0],tuple) else focus;D_=[]
            for t0,k in FS: hf=s.head(k) if isinstance(k,str) else (lambda t,k=k:V(k));D_.append(np.array([(hf(t)-V(l.tolist())).length for t,l in zip(T_,Lo)]))
            fo=D_[0].copy()
            for (t0,_),d in zip(FS[1:],D_[1:]): m=np.array([ease((t-t0)/.7) for t in T_]);fo=fo*(1-m)+d*m
        s.camo=o;s.focus=[float(x) for x in fo];s.mm=mm;return o
    def follow(s,e,off,col,size=.9):
        """soft lamplight on the faces that moves along with them (the lamps they pass)"""
        l=light('AREA',(0,0,0),e,col,size,(0,0,0),name='passing');c=s.camo;fc={(f.data_path,f.array_index):f for f in c.animation_data.action.layers[0].strips[0].channelbag(c.animation_data.action.slots[0]).fcurves}
        for f in range(0,s.n+3,4):
            p=V([fc[('location',i)].evaluate(f) for i in range(3)]);h=(s.head('rook')((f-1)/FPS)+s.head('tess')((f-1)/FPS))/2;d=(h-p);d.z=0;d.normalize();r=V((-d.y,d.x,0));l.location=p+d*.3+r*off[0]+V((0,0,off[1]));l.rotation_mode='QUATERNION';l.rotation_quaternion=(h-l.location).to_track_quat('-Z','Y');l.keyframe_insert('location',frame=f);l.keyframe_insert('rotation_quaternion',frame=f)
        return l
    def filmlight(s,name,e,off,col,size,warm=None,who=None):
        """light for people only, carried along with them like a crew would: off = (right of camera, behind them, above their heads)"""
        l=light('AREA',(0,0,0),e,col,size,(0,0,0),name=name);c=s.camo;fc={(f.data_path,f.array_index):f for f in c.animation_data.action.layers[0].strips[0].channelbag(c.animation_data.action.slots[0]).fcurves}
        for f in range(0,s.n+3,4):
            p=V([fc[('location',i)].evaluate(f) for i in range(3)]);h=s.head(who)((f-1)/FPS) if who else (s.head('rook')((f-1)/FPS)+s.head('tess')((f-1)/FPS))/2;d=(h-p);d.z=0;d.normalize();r=V((-d.y,d.x,0))*-1;l.location=h+r*off[0]+d*off[1]+V((0,0,off[2]));l.rotation_mode='QUATERNION';l.rotation_quaternion=(h-V((0,0,.25))-l.location).to_track_quat('-Z','Y');l.keyframe_insert('location',frame=f);l.keyframe_insert('rotation_quaternion',frame=f)
            if warm: L=[(o.matrix_world.translation-h).length_squared for o,_,_,_ in LIGHTS if o.name.startswith('lamp')];q=sum(max(0,1-d2/81)**2/(d2+1.5) for d2 in L);l.data.energy=e*GAIN*(warm+(1-warm)*min(1,q/.06));l.data.keyframe_insert('energy',frame=f)      # strong beside a street lamp, weaker between two
        s.people=getattr(s,'people',[])+[l];s.whose=getattr(s,'whose',{});s.whose[name]=who;return l
    def key(s,o,dp,fn,i=-1):
        for f in range(0,s.n+3): v=fn((f-1)/FPS);(setattr(o,dp,v) if i<0 else getattr(o,dp).__setitem__(i,v));o.keyframe_insert(dp,index=i,frame=f)
def steps_(ground,snap): g=lambda x,y:ground(x,y);f=lambda x,y:g(x,y);f.snap=snap;return f
MOVE=lambda a,b,t0,t1:(lambda t:lerp(a,b,ease((t-t0)/(t1-t0))))
# ================================================================= STREET. One long walk towards us, a stop under the lamp, on to the door
L1=Lines(2.4,'T01',.5,'R01',2.0,'T02',.8,'R02',1.0,'T03',.7,'R03',.8,'T04a',.7,'R03b',.6,'T04',.40,'R03c')
def zr(x,y=0): return 0. if x<2.80 else .15 if x<4.0 else .235 if x<4.36 else .31
zz=lambda x:float(np.interp(x,[2.65,2.92,3.92,4.06,4.28,4.42],[0,.15,.15,.235,.235,.31]))
def P5(P,t0,v): 
    o=[];t=t0
    for a,b in zip(P,P[1:]):
        n=max(1,int(math.dist(a,b)/.12))
        for i in range(n): k=i/n;o.append((t+math.dist(a,b)*k/v,a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,zz(a[0]+(b[0]-a[0])*k)))
        t+=math.dist(a,b)/v
    return o+[(t,*P[-1],zz(P[-1][0]))]
CALM=('69_','36_','!69_25')                                                            # people who simply walk
TW=43.0                                                                       # from here on they turn towards the building
@shot('01','street',49.5,L1,sfx=[('bell',.3,.5),('steps',0,'stone',.8),('wind',TW-1.,.8)])
def _(s,S):
    """one unbroken move and they never stop walking: stones, up past their boots to a three-quarter view, slowly across in front of them while they talk, then they pass and the camera turns with them to the door"""
    v=.95;tx=42.4;y0=12.6+v*tx;D_=s.sh['dur'];y=lambda t:y0-v*t;S_,E_=L1.s,L1.e
    R1=[(-1,-.42,y(-1),0.),(14.,-.36,y(14.),0.),(28.,-.40,y(28.),0.)];R2=P5([(-.33,12.6),(.30,10.95),(1.45,9.65),(2.75,8.55),(4.25,7.95)],tx,.93)
    T1=[(-1,.44,y(-1)+.05,0.),(14.,.47,y(14.)-.02,0.),(28.,.42,y(28.)+.06,0.),(42.2,.47,y(42.2)+.05,0.)];T2=[(q[0],q[1],q[2],zz(q[1])) for q in ((43.6,1.10,12.06),(45.1,1.02,11.28),(46.3,1.60,10.62),(50.4,3.80,8.75))]      # lets him go ahead, then follows
    aR,aT=(lambda t:(-1.6,y(t)-9.,1.75)),(lambda t:(1.7,y(t)-9.,1.75));WI,DO=(4.7,12.4,5.4),(4.7,8.,1.9)      # the street ahead, the lit window, the door
    s.act('rook',R1+R2,ground=zr,walker=('15_','!15_01'),layers=[shrug(S_['R03c']+.22,S_['R03c']+.66)],talk=[(S_[q]+.1,E_[q]+.3) for q in ('R01','R03b')],
        look=[(-2,S_['R01']-.5,aR,.5),(S_['R01']-.2,E_['R01'],'tess',.8),(E_['R01']+.3,S_['T02']+.1,aR,.5),(S_['T02']+.4,S_['R02']+1.6,'tess',.75),(S_['R02']+1.7,S_['R02']+4.6,aR,.5),(S_['R02']+4.8,S_['R02']+6.6,'tess',.75),(S_['R02']+6.8,S_['R02']+7.9,aR,.45),(S_['R02']+8.0,S_['T03']+1.2,'tess',.8),(S_['T03']+1.4,S_['R03']+1.7,aR,.5),(S_['R03']+1.9,E_['R03']+.5,'tess',.8),(E_['R03']+.7,S_['R03b']-.4,aR,.5),(S_['R03b']-.2,E_['R03b'],'tess',.7),(E_['R03b']+.4,S_['R03c']-.35,aR,.5),(S_['R03c']-.25,S_['R03c']+.75,'tess',.62),(S_['R03c']+1.1,TW+.2,DO,.5),(TW+.5,TW+1.7,WI,.9),(TW+2.1,90,DO,.6)],seed=1)
    s.act('tess',T1+T2,ground=zr,walker=CALM,
        look=[(-2,S_['T01']-.3,aT,.5),(S_['T01'],E_['T01']+1.2,'rook',.8),(E_['T01']+1.4,S_['T02']-.2,aT,.5),(S_['T02'],S_['R02']+2.2,'rook',.85),(S_['R02']+2.4,S_['R02']+4.2,aT,.45),(S_['R02']+4.4,E_['R02']-.8,'rook',.8),(E_['R02']-.6,S_['T03']-.1,aT,.4),(S_['T03'],S_['R03']+1.0,'rook',.85),(S_['R03']+1.2,S_['R03']+2.4,aT,.45),(S_['R03']+2.6,E_['R03']+.6,'rook',.85),(E_['R03']+.8,S_['T04a']+.5,aT,.5),(S_['T04a']+.6,E_['T04a']+.6,'rook',.8),(E_['T04a']+.8,S_['T04']-.2,aT,.45),(S_['T04'],E_['R03c']+.3,'rook',.8),(E_['R03c']+.6,TW+.6,DO,.5),(TW+.9,TW+2.2,WI,.9),(TW+2.6,90,DO,.6)],seed=2)
    P_=R1+R2;cy=lambda t:float(np.interp(t,[q[0] for q in P_],[q[2] for q in P_]));X=lambda t:1.50-3.05*ease((t-12.5)/25.5);Dd=lambda t:2.45-.30*math.sin(PI*min(1,max(0,(t-10.)/26.)))
    K=[(0,(.78,y0-3.30,.40),(-.02,y0-2.72,.0)),(1.2,(.92,y0-3.66,.27),(-.10,y0-2.40,.0)),(2.6,(1.22,cy(2.6)-2.95,.23),(.26,cy(2.6)-.3,.32)),(4.0,(1.42,cy(4.0)-2.72,.72),(.36,cy(4.0)-.1,.86)),(5.6,(1.50,cy(5.6)-2.55,1.34),(.38,cy(5.6),1.18))]
    K+=[(t,(X(t),cy(t)-Dd(t),1.50),(.38-.52*ease((t-12.5)/25.5),cy(t),1.22+.05*math.sin(PI*min(1,max(0,(t-10.)/26.))))) for t in np.arange(6.6,41.4,.7)]      # beside them, closer while they talk, slowly across to his side
    K+=[(42.4,(-1.78,cy(42.4)-2.50,1.49),(.05,cy(42.4)+.1,1.22)),(44.0,(-1.98,9.10,1.46),(1.00,11.1,1.50)),(45.6,(-2.38,8.55,1.42),(2.5,10.8,2.20)),(47.3,(-2.74,7.10,1.40),(3.7,9.9,2.25)),(48.9,(-2.72,6.70,1.40),(4.3,9.0,1.90)),(51.0,(-2.45,6.50,1.40),(4.7,8.4,1.60))]
    s.cam(K,32,fstop=4,focus=[(0,(-.02,y0-2.72,0.)),(1.7,'rook')],soft=1.1)
    for f in range(0,s.n+3): s.camo.data.lens=lerp(32,27.5,ease((f/FPS-43.0)/3.2));s.camo.data.keyframe_insert('lens',frame=f)              # a little wider for the house
    s.filmlight('rkey',3.6,(1.25,-1.2,.38),(1,.74,.48),1.1,.6,'rook');s.filmlight('rfill',1.1,(-1.3,-1.4,.08),(1,.86,.74),1.4,.7,'rook');s.filmlight('tkey',3.2,(-1.25,-1.3,.34),(1,.76,.52),1.1,.6,'tess');s.filmlight('tfill',1.0,(1.3,-1.4,.08),(1,.84,.70),1.4,.7,'tess')
    s.filmlight('frim',12,(-1.7,2.3,1.5),(.40,.60,1),.6);s.filmlight('frimw',6.5,(1.9,2.4,1.3),(1,.62,.30),.5,.25)
    dl=s.filmlight('dkey',11,(-1.5,-1.3,.6),(1,.70,.42),1.4)
    for f in range(0,s.n+3,6): dl.data.energy=11*GAIN*ease((f/FPS-44.4)/2.4);dl.data.keyframe_insert('energy',frame=f)          # the lamp and the door light reach them here
    l=light('AREA',(3.75,7.9,3.0),6,(1,.56,.24),.7,(0,0,0),name='doorglow',flick=.04);l.rotation_mode='QUATERNION';l.rotation_quaternion=(V((1.3,9.7,1.1))-l.location).to_track_quat('-Z','Y')          # the two lamps beside the door
# ================================================================= LOBBY (mirrored: doors x 2.15-3.85, boxes on the x=5 wall, stairs towards -x)
L3=Lines(5.4,'R05',.8,'T05',.7,'R06')
@shot('03','lobby',L3.end+1.7,L3,sfx=[('door',.25,.7),('steps',.6,'stone',.7)])
def _(s,S):
    dl,d2=S['doors'];th=lambda t:1.50*ease((t-.10)/1.9);s.key(dl,'rotation_euler',th,2);tl=L3.s['R06']+1.2
    s.act('rook',[(-1,3.33,-.42),(.25,3.33,-.41),(1.0,3.32,-.22),(1.4,3.31,.0),(2.3,3.32,.50),(3.2,3.42,1.15),(5.6,4.42,3.27)]+[(L3.e['R06']+.1,4.42,3.27),(L3.e['R06']+2.4,2.9,2.9)],face=.30,look=[(2.4,L3.s['R06']+.3,(4.95,3.68,1.33),.9),(L3.s['R06']+.4,tl+1.4,'tess',.9)],talk=[(L3.s['R06'],L3.e['R06'])],seed=6,
        layers=[palm('Right',lambda t:V((3.825-math.cos(th(t))*.42-math.sin(th(t))*.055,-.10+math.sin(th(t))*.42-math.cos(th(t))*.055,1.24)),lambda t:(math.sin(th(t)),math.cos(th(t)),0),a=-.9,b=1.65,i=.6,o=.5,curl=.02),grip('Left',(4.885,3.685,1.335),(.99,.10,-.06),(.10,-.99,.0),.004,a=6.0,b=8.9,i=.7,o=.7,kind='ball',along=.068,palm=.026,tset=(1.,.2,.1))])
    s.act('tess',[(-1,3.32,-1.95),(1.5,3.32,-1.60),(3.6,3.36,.20),(4.4,3.38,.95),(6.22,3.92,2.36)]+[(L3.e['R06']-.2,3.92,2.36),(L3.e['R06']+2.0,1.9,2.6)],face=.85,look=[(3.4,L3.s['T05'],(4.95,3.6,1.35),.8),(L3.s['T05'],L3.e['R06'],'rook',.95)],seed=7)
    s.cam([(0,(2.62,4.95,1.42),(3.0,0,1.30)),(1.6,(2.66,4.92,1.45),(3.1,.6,1.30)),(5.0,(3.38,4.94,1.52),(4.38,3.08,1.40)),(L3.end+1.7,(3.40,4.90,1.52),(4.28,3.05,1.42))],30,fstop=5.6,focus='rook');s.follow(1.2,(.9,.55),(1,.72,.44),.7)
# ================================================================= STAIRS. They climb up to us
def stairz(x,y): return 0. if y<1.0 else 1.75 if y>=3.8 else min(1.75,(math.floor((y-1.0)/.28)+1)*.175)
def snapy(x,y):
    if not 1.0<=y<3.8: return np.zeros(2)
    u=(y-1.0)/.28;c=1.0+(math.floor(u)+.5)*.28;return np.array([0.,max(-.09,min(.09,c-y))])
def ramp(y): return max(0.,min(1.75,(y-.80)/.28*.175))
def climb(x,y0,y1,t0,v): return [(t0+(y-y0)/v,x,y,ramp(y)) for y in np.linspace(y0,y1,40)]
L4=Lines(.9,'T06',.6,'R07',1.6,'T07',.9,'R08')
@shot('04','stairs',L4.end+1.0,L4,sfx=[('steps',0,'wood',.8),('house',0,1)])
def _(s,S):
    bpy.data.objects['moon'].data.energy*=.22                                          # the window behind us: only a hint of blue on their faces
    g=steps_(stairz,snapy);z=1.75;a=climb(1.36,.9,3.75,-.4,.40);b=climb(.72,.35,3.75,-.4,.40);s.act('rook',a+[(a[-1][0]+.8,1.44,4.12,z),(40,1.44,4.12,z)],face=[(0,1.57),(L4.s['T07'],1.4),(L4.s['T07']+1.2,.55)],ground=g,look=[(L4.s['R07'],L4.e['R07'],'tess',.7),(L4.s['R08']-.5,L4.s['R08']+1.6,(3.2,5.6,z+1.5),.8),(L4.s['R08']+2.2,L4.e['R08']+.3,'tess',.6)],talk=[],seed=8)
    s.act('tess',b+[(b[-1][0]+.7,.72,4.26,z),(40,.72,4.26,z)],face=[(0,1.2),(9,.40)],ground=g,look=[(L4.s['T06']-.2,L4.e['R07'],'rook',.8),(L4.s['T07'],L4.e['R08'],'rook',.8)],talk=[],seed=9)
    s.cam([(0,(1.55,5.02,z+1.62),(1.08,1.3,1.25)),(4.5,(1.75,5.05,z+1.62),(1.10,2.4,2.10)),(L4.s['T07']+1,(2.45,5.10,z+1.60),(1.12,4.05,z+1.44)),(L4.end+1,(2.42,5.08,z+1.60),(1.12,4.05,z+1.46))],27,fstop=5.6,focus='rook');s.follow(1.0,(.9,.55),(1,.72,.44),.7)
# ================================================================= HALLWAY, one take: up the last steps, the knock, the open door
def upz(x,y): return 0. if x>=0 or y<1.40 else min(0.,-1.925+(math.floor((x+3.08)/.28)+1)*.175)
def snapx(x,y):
    if x>=0 or y<1.40: return np.zeros(2)
    u=(x+3.08)/.28;return np.array([max(-.09,min(.09,-3.08+(math.floor(u)+.5)*.28-x)),0.])
def upramp(x): return min(0.,max(-1.925,-1.925+(x+3.08+.20)/.28*.175))
L5=Lines(7.8,'T08',1.9,'T09',1.5,'R09');KN=(5.85,6.15,6.44);H24=(2.28,2.075);FACE24=2.2575
@shot('05','hallway',L5.end+.5,L5,sfx=[('steps',0,'wood',.8),('knock',KN[0]-.02,1.),('creak',L5.s['R09']-.15,.6),('house',0,1)])
def _(s,S):
    def P(x0,t0,end,v=.42,u=.72):
        L=[(t0+(x-x0)/v,x,1.86,upramp(x)) for x in np.linspace(x0,.10,24)];t=L[-1][0];return L+[(t+math.dist((.10,1.86),end)/u,*end,0.)]
    wall((4.9,-.2),(4.9,3.4),1.95,paperwall_(),z=1.0);wall((4.9,-.2),(4.9,3.4),1.0,sets.plaster('green'));wall((4.9,3.4),(2.4,3.4),2.95,paperwall_());wall((2.4,-.2),(4.9,-.2),2.95,paperwall_());slab(2.39,-.3,5.,3.5,2.95,sets.plaster('ceil'),False);slab(2.39,-.3,5.,3.5,-.002,pbr('dark_wood',(.62,.50,.42),.95,.72,.85,.05,1.1,1.2,0,dirt=.45));light('POINT',(3.7,2.6,2.3),5,WARM,.1,name='roomlight')      # the living room behind the door
    to=L5.s['R09'];th=lambda t:.75*ease((t-to+.25)/2.2);d=S['doors'][24];s.key(d,'rotation_euler',lambda t:-PI/2+th(t),2);pt=leaf(H24,-PI/2,.78,1.24,.0225)
    def tg(t): h=max(math.exp(-((t-k)/.05)**2) for k in KN);return V((FACE24-float(np.interp(t,KN,KO))-.10*(1-h),1.62,1.46))
    nrm=lambda t:(math.cos(th(t)),math.sin(th(t)),0)
    s.act('rook',P(-.95,-.4,(1.86,1.44))+[(to-.35,1.90,1.44,0.),(to+.4,2.10,1.43,0.),(to+1.4,2.46,1.41,0.),(to+3,3.05,1.40,0.)],ground=steps_(upz,snapx),face=.06,look=[(3.0,L5.s['T09']-.2,(2.3,1.62,1.62),.85),(L5.s['T09'],L5.e['T09']+.2,'tess',.8),(to-.6,60,(2.35,1.25,1.35),.9)],talk=[],seed=10,
        layers=[grip('Right',tg,(1,.05,-.04),(.05,.55,.84),.007,a=KN[0]-.55,b=KN[2]+.25,i=.5,o=.6,kind='rod',along=-.004,palm=.012,rs=dict(Ring=.8,Pinky=.7)),palm('Right',lambda t:pt(th(t)),nrm,a=to-.95,b=99,i=.65,o=.7)])
    s.act('tess',P(-1.75,-.4,(1.30,2.38),.42,.72)+[(40,1.30,2.38,0.)],ground=steps_(upz,snapx),face=-.55,look=[(4.2,L5.s['T09']-.1,(2.3,1.62,1.55),.85),(L5.s['T09'],L5.e['T09']+.3,'rook',.9),(to-.1,60,(2.35,1.4,1.3),.9)],talk=[],seed=11)
    s.cam([(0,(.80,-.88,1.56),(.10,2.4,1.12)),(2.2,(.80,-.86,1.56),(.35,2.4,1.18)),(5.6,(.86,-.42,1.55),(1.62,1.95,1.40)),(L5.end+.5,(.94,-.24,1.55),(1.72,1.92,1.42))],30,fstop=5.6,focus='rook');s.follow(0.9,(.9,.55),(1,.72,.44),.7)
KO=(.028,.032,.039)   # distance from the held point to the front of the knuckles, measured
# ================================================================= LIVING ROOM, one take: in, the fire, the two glasses, the pistol, on towards the passage
L6=Lines(1.6,'T10',.8,'R10',6.6,'T12',.9,'R12',2.0,'T13',.7,'R13');HL=(1.875,-.20)
@shot('06','living',L6.end+3.2,L6,sfx=[('creak',.0,.5),('steps',4.5,'wood',.6),('fire',0,.9),('clock',0,.5),('pistol',L6.e['R12']+.95,1.)])
def _(s,S):
    t0=L6.e['R10']-.2;ta=L6.s['T12'];tg=L6.e['R12'];te=L6.e['R13']-.7;gd=tg-.15;th=lambda t:lerp(.50,1.50,ease((t+.45)/2.1));s.key(S['door'],'rotation_euler',th,2);pt=leaf(HL,0.,.62,1.22,.05);nr=lambda t:(-math.sin(th(t)),math.cos(th(t)),0)
    for o in bpy.data.objects:                                                    # the second chair stands turned away from the table, so the glasses can be seen
        if o.parent is None and (o.location-V((1.12,3.78,0))).length<.06: o.location=(1.62,4.02,0);o.rotation_euler.z=o.rotation_euler.z-.35
    for o in list(bpy.data.objects):                                              # the red book makes room for a candle, so the glasses can be read
        if any(q.material and q.material.name.startswith('redbook') for q in o.material_slots): bpy.data.objects.remove(o)
    sets.candlestick(S['table']+V((.066,.080,0)),.13,True)
    light('AREA',(.80,3.0,1.55),1.6,(1,.74,.46),.25,(0,0,0),name='tablelight')
    s.act('rook',[(-1.,2.48,-.46),(-.2,2.48,-.30),(1.2,2.52,.16),(t0+.3,2.52,.18),(t0+2.4,2.36,1.10),(t0+5.0,1.98,2.68),(te,1.98,2.68),(te+4.3,4.30,1.25),(te+6,5.6,1.2)],face=[(t0,1.57),(ta+.9,2.70),(tg+.2,2.70),(tg+1.0,1.2),(tg+2.0,-.45)],gun=lambda t:ease((t-gd-.52)/.25),talk=[],
        look=[(-2,L6.e['T10']-.7,(3.0,3.4,1.3),.7),(L6.e['T10']-.5,L6.e['R10']-.6,'tess',.75),(t0+1.0,t0+2.6,(3.8,2.9,1.0),.6),(t0+2.7,L6.s['R12']+.3,(.95,3.15,.66),.95),(L6.s['R12']+.5,tg+.2,'tess',.75),(tg+.6,L6.s['T13']+.2,(4.6,1.2,1.3),.9),(L6.s['T13']+.3,te+.3,'tess',.9),(te+.6,60,(5.6,1.2,1.3),.8)],seed=12,
        layers=[lean(t0+4.8,L6.s['R12']-.1,.16,1.,.9),palm('Left',lambda t:pt(th(t)),nr,a=-1.2,b=.90,i=.4,o=.6),armpose([(gd,(.02,-.225,.985),-1.25,.0),(gd+1.3,(.30,-.18,1.06),-.78,.02),(60,(.30,-.18,1.06),-.78,.02)],a=gd-.05,b=99,i=.55)])
    s.act('tess',[(-1.,2.10,-.98),(t0+.9,2.10,-.95),(t0+1.8,2.30,-.28),(t0+2.9,2.32,.52),(t0+5.2,1.50,1.74),(te+1.,1.50,1.74),(te+5,4.2,1.25)],face=[(t0,1.50),(ta-.5,1.95),(tg+.3,1.95),(tg+1.2,1.35)],look=[(-2,L6.e['T10']-.6,(2.4,3.,1.2),.6),(L6.e['T10']-.7,L6.e['R10'],'rook',.9),(t0+1.8,t0+3.4,(4.2,2.75,.6),.8),(t0+3.6,ta+1.0,(.98,3.14,.68),.95),(ta+1.1,L6.s['T13']-.7,'rook',.9),(L6.s['T13']-.6,L6.e['T13']-.2,(2.1,2.6,1.05),.9),(L6.e['T13']-.1,te+1.2,'rook',.9)],seed=13)
    s.cam([(0,(2.66,2.05,1.53),(2.33,-.4,1.49)),(t0+.2,(2.64,1.98,1.53),(2.33,-.4,1.49)),(t0+2.2,(2.45,3.45,1.52),(2.25,.8,1.28)),(t0+4.2,(1.55,4.36,1.50),(1.95,2.1,1.15)),(t0+5.4,(.56,4.34,1.02),(1.36,2.5,.98)),(ta+.6,(.50,4.24,.88),(1.34,2.5,.99)),(L6.s['R12']+.4,(.50,4.22,.88),(1.36,2.5,1.0)),(tg+1.4,(.40,4.40,1.20),(1.48,2.4,1.04)),(te,(.46,4.40,1.32),(1.62,2.35,1.15)),(L6.end+3.2,(.70,4.40,1.48),(3.1,1.75,1.12))],25,fstop=5.6,focus='rook');s.follow(1.3,(.9,.55),(1,.72,.44),.7)
# ================================================================= THE PASSAGE
DRAWN=lambda pitch=-.55:armpose([(0.,READY,pitch,.03)])
@shot('07','kitchen',5.2,look='passage',sfx=[('house',0,1),('steps',0,'wood',.8),('drip',.5,.4)])
def _(s,S):
    s.act('rook',walk([(2.46,-2.55),(2.50,.6),(2.6,2.2)],-.2,.62),gun=1,layers=[DRAWN(-.40)],look=[(.2,9,(2.55,2.5,1.2),.6)],careful=[(-1,9)],seed=14);s.act('tess',walk([(2.74,-3.15),(2.66,.4),(2.6,2)],-.2,.62),walker=CALM,look=[(1.0,2.8,(1.85,-2.0,1.5),.75)],careful=[(-1,9)],seed=15)
    s.cam([(0,(2.42,-4.20,1.56),(2.56,1.0,1.28)),(5.2,(2.46,-3.05,1.56),(2.56,1.0,1.28))],25)
# ================================================================= KITCHEN, one take, from the far corner: they come in facing us
L8=Lines(6.6,'T14',1.1,'R14');KT=(.51,2.80)
@shot('08','kitchen',L8.end+2.2,L8,sfx=[('house',0,1),('steps',0,'stone',.6),('kettle',5.95,.6)])
def _(s,S):
    kt=S['kettle'];up=lambda t:.055*(ease((t-5.9)/.6)-ease((t-8.1)/.7));s.key(kt,'location',lambda t:.852+up(t),2);s.key(kt,'rotation_euler',lambda t:.10*math.sin((t-6.5)*7)*win(t,6.5,7.4,.25,.3),0);tr=L8.e['R14']-1.4
    s.act('rook',[(-1,2.55,-1.55),(3.2,2.72,1.0),(4.4,2.95,1.55),(tr,2.95,1.55),(tr+2.6,3.92,2.02),(tr+4.4,4.02,2.62)],face=[(3,1.7),(L8.s['R14']-.6,1.9),(L8.s['R14']+.4,2.5)],gun=1,talk=[],careful=[(-1,5)],look=[(.4,2.2,(4.2,1.5,1.2),.7),(2.4,5.2,(1.6,3.4,1.2),.8),(6.3,L8.e['R14']-.7,'tess',.9),(L8.e['R14']-.4,30,(3.95,5.5,1.4),.8)],seed=16,layers=[armpose([(0.,READY,-.45,.03),(2.6,READY,-.45,.03),(4.2,(.17,-.25,.93),-1.12,.02),(60,(.17,-.25,.93),-1.12,.02)])])
    s.act('tess',[(-1,2.52,-2.45),(2.75,2.44,.05),(3.75,2.12,.85),(5.8,.96,2.55),(L8.s['R14']+1.6,.96,2.55),(L8.s['R14']+4.6,.62,1.22),(40,.5,1.1)],face=[(5,2.75),(L8.e['T14']-1.6,2.75),(L8.e['T14']-.4,.6),(L8.s['R14']+1.6,.4),(L8.e['R14']+3,PI)],look=[(2.2,8.2,(.5,2.8,1.05),.95),(8.5,L8.s['R14']+2.2,'rook',.9)],seed=17,
        layers=[lean(5.2,8.0,.24,.8,.8),grip('Right',lambda t:V((*KT,1.127+up(t))),(-.88,.48,0),(-.48,-.88,0),.015,a=5.75,b=8.55,i=.7,o=.6,along=.006,palm=.008)])
    s.cam([(0,(4.30,3.50,1.55),(2.35,.2,1.20)),(3.0,(4.25,3.50,1.55),(1.95,1.1,1.15)),(6.2,(4.10,3.55,1.55),(1.78,2.02,1.12)),(L8.s['R14'],(4.08,3.52,1.55),(1.86,1.92,1.14)),(L8.end+2.2,(3.95,3.50,1.55),(1.55,1.75,1.14))],26,fstop=5.6,focus=[(-9,'rook'),(4.8,'tess'),(L8.s['R14']-.4,'rook')]);s.follow(1.6,(.9,.55),(1,.72,.44),.7)
L9=Lines(2.1,'T15')
@shot('09','bathroom',4.0,L9,sfx=[('drip',0,1),('creak',.1,.4)])
def _(s,S): l=light('AREA',(2.5,-1.5,1.9),1.3,(1,.74,.46),.5,(0,0,0),name='doorfill');l.rotation_mode='QUATERNION';l.rotation_quaternion=(V((1.58,-.42,1.45))-l.location).to_track_quat('-Z','Y');s.act('tess',[(-1,1.66,-1.75),(1.4,1.56,-.42)],face=1.62,look=[(.7,1.8,(.4,2,1.2),.8),(2.0,9,(2.2,2,.6),.75)],talk=[],careful=[(-1,2)],seed=18);s.cam([(0,(1.14,-1.42,1.55),(1.38,3.2,1.18)),(4.,(1.16,-1.22,1.55),(1.36,3.2,1.18))],25)
# ================================================================= BEDROOM: in with him, then one take back towards the door
@shot('10','bedroom',3.8,sfx=[('house',0,1),('creak',.0,.3),('steps',0,'wood',.6)])
def _(s,S): s.act('rook',walk([(1.72,-1.05),(1.78,.8),(1.95,3.2)],-.2,.70),gun=1,layers=[DRAWN(-.30)],look=[(1.4,9,(3.6,3,.8),.8)],careful=[(-1,9)],seed=19);s.cam([(0,(1.72,-1.95,1.54),(2.0,4.7,1.18)),(3.8,(1.74,-1.45,1.54),(2.0,4.7,1.18))],24)
L11=Lines(2.0,'R15')
@shot('11','bedroom',L11.end+2.6,L11,sfx=[('house',0,1),('wind',0,.5),('steps',0,'wood',.5)])
def _(s,S):
    wall((3.6,-2.3),(-.6,-2.3),1.0,sets.plaster('green'));wall((3.6,-2.3),(-.6,-2.3),1.95,paperwall_(),z=1.0);slab(-.6,-2.4,3.6,-.24,2.95,sets.plaster('ceil'),False);slab(-.6,-2.4,3.6,-.30,-.002,pbr('dark_wood',(.62,.50,.42),.95,.72,.85,.05,1.1,1.2,0,dirt=.45));light('AREA',(1.35,2.4,2.35),3.2,(1,.74,.46),.4,(0,.75,.35),name='coatlight')
    s.act('rook',[(-1,2.05,1.55),(1.4,1.22,1.12),(30,1.22,1.12)],face=[(0,3.0),(1.4,2.80),(L11.e['R15']+.4,2.80),(L11.e['R15']+1.6,1.6)],gun=1,talk=[],look=[(.1,L11.e['R15']+.3,(.12,1.46,1.5),.95),(L11.e['R15']+.5,30,'tess',.9)],seed=20,layers=[armpose([(0.,(.17,-.25,.93),-1.12,.0)])])
    s.act('tess',[(-1,1.80,-1.95),(2.6,1.84,.12),(3.4,1.90,.42),(30,1.90,.42)],face=2.0,look=[(2.4,L11.e['R15']+.6,(.12,1.45,1.5),.9),(L11.e['R15']+.8,30,'rook',.9)],seed=21);s.cam([(0,(1.86,4.05,1.52),(1.18,1.3,1.24)),(L11.end+2.6,(1.78,3.86,1.52),(1.18,1.2,1.28))],30,fstop=5.6,focus='rook');s.follow(.8,(.8,.5),(1,.74,.46),.6)
# ================================================================= KITCHEN AGAIN, one take: the light under the door
HS=(5.10,1.395);L12=Lines(2.4,'T17')
@shot('12','kitchen',8.3,L12,sfx=[('house',0,1),('steps',0,'stone',.6),('hum',0,.35),('door',7.3,.8)])
def _(s,S):
    th=lambda t:1.10*ease((t-7.5)/2.0);s.key(S['shop'],'rotation_euler',lambda t:-PI/2+th(t),2);pt=leaf(HS,-PI/2,.60,1.24,.0225)
    s.act('rook',[(-1,3.95,6.6),(2.0,3.88,4.35),(3.5,3.42,3.25),(6.5,4.56,.88),(7.3,4.68,.84),(8.4,4.94,.84),(9.4,5.1,.84)],face=[(6,-.4),(6.9,-.04)],gun=1,talk=[],careful=[(3,8)],look=[(2.9,60,(5.0,.96,.45),.85)],seed=22,layers=[armpose([(0.,(.17,-.25,.93),-1.12,.02),(4.6,(.17,-.25,.93),-1.12,.02),(6.6,READY,-.45,.03),(60,READY,-.45,.03)]),palm('Left',lambda t:pt(th(t)),lambda t:(math.cos(th(t)),math.sin(th(t)),0),a=6.7,b=99,i=.7,o=.6)])
    s.act('tess',[(-1,3.92,5.45),(1.9,4.02,3.15),(40,4.02,3.15)],face=[(2,-1.25),(4.2,-1.25),(5.2,-1.05)],look=[(1.3,L12.s['T17']+.1,(5.0,.96,.10),.95),(L12.s['T17']+.1,L12.s['T17']+.8,'rook',.6),(L12.s['T17']+.9,60,(5.0,.96,.15),.95)],talk=[],seed=23);s.cam([(0,(2.02,3.10,1.58),(4.40,2.2,1.05)),(3.6,(2.02,3.05,1.58),(4.45,1.95,1.05)),(9.4,(2.35,2.55,1.56),(4.75,1.25,1.12))],27,fstop=5.6,focus=[(-9,'tess'),(4.4,'rook')]);s.follow(.9,(-.8,.6),(1,.74,.46),.6)
# ================================================================= WORKSHOP. The body lies just inside, between us and the door. One take
BX=(3.02,.98,.10)
def body(s):
    light('AREA',(3.55,1.35,2.55),5.0,(1,.74,.46),.35,(-.10,.05,0),flick=.03,name='benchlamp');s.corpse(*BX);bl=sets2.blood((BX[0]+.66,BX[1]+.10,.003),3);bl.rotation_euler.z=.15;bl.scale=(1.08,1.12,1.)
    for o in bpy.data.objects:
        if o.name.startswith('chair') and o.type=='EMPTY': o.location=(2.1,3.15,0);o.rotation_euler.z=2.7
def shopback():
    """the kitchen behind the open door"""
    slab(-1.2,-5.2,4.2,-.24,0,pbr('floor_tiles_06',(.66,.58,.47),.78,.45,1.,-.12,1.2,.52,0,dirt=.5));wall((3.4,-5.2),(-1.0,-5.2),2.95,sets.brick('in'));wall((-1.0,-5.2),(-1.0,-.24),2.95,sets.brick('in'));wall((3.4,-.24),(3.4,-5.2),2.95,sets.brick('in'));slab(-1.2,-5.2,4.2,-.24,2.95,sets.plaster('ceil'),False);light('POINT',(.9,-2.7,2.05),20,WARM,.06,flick=.035)
L13=Lines(3.0,'T18',3.3,'R17',.9,'T19',1.9,'R18',1.9,'T20');HG=(.975,-.02)
@shot('13','workshop',L13.end+1.6,L13,sfx=[('creak',.0,.5),('hum',0,1),('steps',1.0,'wood',.6)])
def _(s,S):
    shopback();body(s);th=lambda t:.12+1.48*ease((t+.55)/2.3);s.key(S['door'],'rotation_euler',th,2);pt=leaf(HG,0.,.60,1.24,.0225);nr=lambda t:(-math.sin(th(t)),math.cos(th(t)),0);tk=L13.e['T18']+1.5;tu=L13.s['T20']+.9
    s.act('rook',[(-1,1.44,-.46),(0,1.45,-.20),(1.2,1.47,.26),(2.2,1.50,.46),(L13.e['T18'],1.50,.42),(tk,3.03,.52),(60,3.03,.52)],face=[(0,1.5),(2.6,.45),(L13.e['T18'],.4),(tk-.2,1.05),(tu,1.05),(tu+1.4,1.5)],gun=lambda t:1-ease((t-L13.e['T18']-.75)/.25),talk=[],look=[(1.4,L13.e['R17']-1.2,(3.5,1.,.10),.95),(L13.s['T19']-.1,L13.s['R18']+.2,'tess',.85),(L13.s['R18']+.5,L13.e['R18'],(4.6,2.4,1.6),.6),(L13.s['T20']+.3,60,(2.7,5.4,1.5),.9)],seed=24,
        layers=[armpose([(-1.,(.12,-.23,1.02),-.95,.03),(.30,(.12,-.23,1.02),-.95,.03),(1.35,(.34,-.15,1.18),-.45,.03),(L13.e['T18']+.1,(.34,-.15,1.18),-.45,.03),(L13.e['T18']+.9,(.02,-.225,.985),-1.25,.0)],a=-9,b=L13.e['T18']+.85,o=.5),palm('Left',lambda t:pt(th(t)),nr,a=-1.5,b=1.15,i=.4,o=.6),kneel(tk-.35,tu,1.3,1.3),lean(tk+.6,L13.s['T19'],.74,.9,1.),palm('Right',(3.20,.86,.40),(.10,.05,-1),(.55,.82,.05),L13.s['R17']-.6,L13.e['R17']-1.6,.8,.9,curl=.22)])
    s.act('tess',[(-1,1.38,-1.75),(.6,1.38,-1.45),(3.2,1.34,.62),(L13.e['T18']+.4,1.34,.62),(L13.e['T18']+2.2,1.72,.72),(L13.s['T20']+.6,1.72,.72),(60,1.9,.95)],face=[(2,.9),(3.6,.25),(L13.s['T20']-1.4,.2),(L13.s['T20']-.1,1.25)],look=[(2.0,L13.s['T19']-.2,(3.5,1.,.15),.95),(L13.s['T19'],L13.s['R18']+1.6,'rook',.9),(L13.s['R18']+2.0,L13.s['T20']+.3,(2.7,5.4,1.6),.9),(L13.s['T20']+.3,L13.e['T20']-.5,'rook',.9),(L13.e['T20']-.3,60,(2.7,5.4,1.6),.9)],seed=25)
    s.cam([(0,(4.82,2.62,1.30),(3.35,.95,.18)),(.7,(4.84,2.66,1.34),(3.05,.88,.36)),(2.0,(4.88,2.74,1.42),(2.66,.74,.62)),(tk,(4.80,2.68,1.46),(2.76,.76,.58)),(L13.s['R17'],(4.66,2.55,1.44),(2.74,.76,.62)),(L13.s['R18'],(4.40,2.32,1.38),(2.62,.72,.74)),(tu,(4.30,2.24,1.40),(2.56,.70,.84)),(L13.end+1.6,(4.38,2.32,1.52),(2.50,.70,1.02))],24,fstop=5.6,focus=[(-9,(3.6,1.0,.2)),(2.2,'tess'),(tk-.6,'rook'),(L13.s['T20']-.3,'tess')]);s.follow(2.3,(.9,.55),(1,.72,.44),.7)
# ================================================================= THE WALL: one slow move that follows her voice from paper to paper
B_=lambda x,z,d:((x+.04,5.38-d,z+.01),(x,5.38,z))
L14=Lines(1.9,'R19',1.8,'T21',1.4,'R20',2.0,'T22');c14=L14.s['T21'];r14=L14.s['R20']
@shot('14','workshop',L14.end+1.0,L14,sfx=[('hum',0,.7)])
def _(s,S):
    K=[(0,(2.72,2.45,1.60),(2.72,5.4,1.61)),(c14-1.4,(2.66,3.05,1.62),(2.66,5.4,1.64)),(c14+.3,*B_(1.84,1.96,1.32)),(c14+1.7,*B_(1.86,1.96,1.28)),(c14+3.0,*B_(2.70,1.97,1.28)),(c14+3.7,*B_(2.74,1.97,1.26)),(c14+4.9,*B_(3.52,1.96,1.26)),(c14+5.6,*B_(3.50,1.96,1.30)),(c14+7.0,*B_(2.72,1.86,1.95)),(r14-.6,*B_(2.70,1.86,1.90)),(r14+1.0,*B_(2.05,1.93,1.42)),(r14+3.0,*B_(2.72,1.92,1.32)),(r14+5.4,*B_(3.45,1.90,1.32)),(r14+7.4,*B_(3.05,1.90,1.55)),(r14+9.0,*B_(2.28,1.97,.98)),(L14.e['R20']+.3,*B_(2.29,1.96,.92)),(L14.s['T22']-.3,*B_(2.75,1.30,1.36)),(L14.end+1,*B_(2.75,1.26,1.12))]
    s.cam(K,40,fstop=8,hand=.5,soft=.55)
# ================================================================= THE TWO OF THEM, seen from the board
L15=Lines(.7,'R21',.8,'T23',.7,'R22')
@shot('15','workshop',L15.end+1.7,L15,sfx=[('hum',0,.7)])
def _(s,S):
    bpy.context.view_layer.update()
    for o in list(bpy.data.objects):                                                    # the glass tubes would seem to touch her face from here
        if o.type in ('MESH','CURVE') and o.name.startswith(('tube','lathe')):
            c=[o.matrix_world@V(q) for q in o.bound_box];z=[q.z for q in c]
            if abs(c[0].x-2.25)<.6 and abs(c[0].y-2.25)<.3 and (max(z)>1.35 or min(z)>1.02): bpy.data.objects.remove(o)
    body(s);light('AREA',(2.75,5.34,1.6),2.8,(1,.78,.52),1.1,(-PI/2,0,0),name='boardbounce');s.act('rook',(3.16,3.82),face=[(0,1.75),(L15.s['T23']-.2,1.75),(L15.s['T23']+.9,2.05),(L15.s['R22']-.6,2.05),(L15.s['R22']+.3,1.7)],look=[(-2,L15.s['T23']+.1,(2.75,5.4,1.3),.9),(L15.s['T23']+.2,L15.s['R22']-.5,'tess',.8),(L15.s['R22']-.3,60,(2.75,5.4,1.3),.9)],talk=[],seed=26)
    s.act('tess',(2.34,3.80),face=1.25,look=[(-2,.4,(2.75,5.4,1.3),.9),(.7,L15.e['R22']-.6,'rook',.9),(L15.e['R22']-.4,60,(2.75,5.4,1.3),.9)],seed=27);s.cam([(0,(2.74,5.26,1.54),(2.77,3.6,1.37)),(L15.end+1.7,(2.75,5.10,1.54),(2.78,3.6,1.39))],32,fstop=1.8,focus='rook')
@shot('16','workshop',7.0,sfx=[('hum',0,.8),('bell',3.4,.4)],fade=2.6)
def _(s,S): s.cam([(0,(2.80,3.62,1.34),(2.75,5.38,1.335)),(7,(2.78,4.12,1.32),(2.75,5.38,1.315))],50,fstop=5.6,focus=(2.75,5.38,1.255),hand=.5)
# ================================================================= build and render
def build(name,w=1920,h=1080,spp=32,noise=.03,bounces=5,heads=None):
    sh=SH[name];reset();sets.ANIM.clear();R.seed(11);S=getattr(sets3,'set_'+sh['set'])();scans.dress(sh['set']);s=Stage(sh);s._w={};face.NEAT[0]=sh['set']=='street';NOD[0]={'06':-34,'08':-40,'13':-40}.get(name);sh['fn'](s,S);s.finish();c=setup(w,h,spp,bounces,noise=noise,world=(.004,.006,.012) if sh['set']=='street' else (.0008,.0009,.0012));bpy.context.scene.camera=s.camo;c.frame_start=1;c.frame_end=s.n;c.render.use_motion_blur=True;c.render.motion_blur_shutter=.5
    vl=bpy.context.view_layer;vl.use_pass_z=True;vl.use_pass_combined=True;vl.use_pass_object_index=True
    for r_ in s.rigs.values(): [setattr(o,'pass_index',1) for o in r_.e.children_recursive]                                          # marks people and what they carry, see rend.still_mix
    if getattr(s,'people',None):                                                          # film lights touch the actors, never the street
        co=bpy.data.collections.new('actors');[co.objects.link(o) for o in {o for r_ in s.rigs.values() for o in r_.e.children_recursive}|set(s.gun.children_recursive if getattr(s,'gun',None) else []) if o.type=='MESH']
        one={}
        for k,r_ in s.rigs.items():
            cp=bpy.data.collections.new('only_'+k);[cp.objects.link(o) for o in {o for o in r_.e.children_recursive if o.type=='MESH'}];one[k]=cp
        for l in s.people:
            w_=s.whose.get(l.name.split('.')[0]);l.light_linking.receiver_collection=one[w_] if w_ else co
            if w_: l.light_linking.blocker_collection=one[w_]                                   # nobody stands in the other one's light
    if getattr(s,'gun',None): [setattr(o,'pass_index',1) for o in s.gun.children_recursive]
    c.render.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(c.render.image_settings,'media_type') else c.render.image_settings.media_type
    s.heads=heads;c.render.image_settings.file_format='OPEN_EXR_MULTILAYER';c.render.image_settings.color_depth='16';c.render.image_settings.exr_codec='DWAA';s.scene=c;return s
OFF={}
def absstart():
    o=0
    for n in ORDER: OFF[n]=o;o+=round(SH[n]['dur']*FPS)
    return o
TOTAL=absstart()
def air(s,w):
    """tells the finishing step where the lamps stand, for the mist"""
    if s.sh['set']!='street': return None
    L=[]
    for o,e,fl,ph_ in LIGHTS:
        n=o.name.split('.')[0]
        if n in ('lamp','doorlamp','carlight') and o.data.energy>.3: L.append((*o.matrix_world.translation,*(o.data.energy*c*k for c,k in zip(o.data.color,(1,.90,.74)))))
        if n=='shopspill': L+=[(o.location.x+q,o.location.y,1.9,*(o.data.energy*.22*c for c in o.data.color)) for q in (-2.2,0,2.2)]
    return dict(lamps=L,M=[list(q) for q in s.camo.matrix_world],fx=s.camo.data.lens/s.camo.data.sensor_width*w,w=w,k=AIRK)
AIRK=.00027
def render(s,f,path,seed=0):
    t=(OFF[s.sh['name']]+f-1)/FPS;[g(t) for g in sets.ANIM]
    for o,e,fl,ph_ in LIGHTS:
        if fl: o.data.energy=e*(1+fl*(.5*math.sin(t*7.3+ph_)+.3*math.sin(t*13.1+ph_*2)+.35*math.sin(t*2.1+ph_*3)))
    if s.camo.data.dof.use_dof: s.camo.data.dof.focus_distance=s.focus[min(len(s.focus)-1,f)]
    s.scene.cycles.seed=seed+f;s.scene.frame_set(f);s.scene.render.filepath=path;A_=air(s,s.scene.render.resolution_x)
    if A_: import json;json.dump(A_,open(path+'.air','w'))
    bpy.ops.render.render(write_still=True)
    if s.heads:                                                                                  # both heads once more with many more light samples, laid over the frame by grade.load
        import json;from bpy_extras.object_utils import world_to_camera_view as wv;r=s.scene.render;c=s.scene.cycles;keep=(c.samples,c.adaptive_threshold,c.adaptive_min_samples);B_=[]
        for k in s.mv:
            if k=='prof': continue
            h=s.head(k)((f-1)/FPS);P=[wv(s.scene,s.camo,h+V((x,y,z))) for x in (-.16,.16) for y in (-.16,.16) for z in (-.20,.17)]
            if min(p.z for p in P)<.2: continue
            q=[max(0,min(p.x for p in P)),min(1,max(p.x for p in P)),max(0,min(p.y for p in P)),min(1,max(p.y for p in P))]
            if q[1]-q[0]>.012 and q[3]-q[2]>.02: B_.append(q)
        if len(B_)==2 and min(B_[0][1],B_[1][1])>max(B_[0][0],B_[1][0]) and min(B_[0][3],B_[1][3])>max(B_[0][2],B_[1][2]): B_=[[min(B_[0][0],B_[1][0]),max(B_[0][1],B_[1][1]),min(B_[0][2],B_[1][2]),max(B_[0][3],B_[1][3])]]
        c.samples,c.adaptive_threshold,c.adaptive_min_samples=s.heads;r.use_border=True;r.use_crop_to_border=False
        for i,q in enumerate(B_): r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=q;r.filepath=path+f'.h{i}.exr';bpy.ops.render.render(write_still=True)
        r.use_border=False;c.samples,c.adaptive_threshold,c.adaptive_min_samples=keep;json.dump(B_,open(path+'.heads','w'))
if __name__=='__main__':
    print(len(ORDER),'shots',TOTAL,'frames',round(TOTAL/FPS,1),'s');[print(n,SH[n]['set'],round(SH[n]['dur'],1),[(k,round(t,1)) for k,t in SH[n]['vo']]) for n in ORDER]
