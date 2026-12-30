"""The film: every shot with its set, length, camera, action and lines. Times in seconds inside the shot."""
from rig import *
import sets,sets2,sets3
VO=json.load(open(ROOT+'/vo.json'));SH={};ORDER=[]
FOG=dict(street=(.020,(.040,.045,.060)),lobby=(.018,(.055,.040,.028)),stairs=(.015,(.040,.026,.016)),hallway=(.020,(.050,.036,.022)),living=(.014,(.045,.028,.015)),kitchen=(.014,(.045,.031,.020)),bathroom=(.012,(.045,.038,.028)),bedroom=(.013,(.030,.028,.030)),workshop=(.020,(.032,.023,.015)))
def shot(name,set_,dur,vo=(),sfx=(),**kw):
    def d(f): SH[name]=dict(name=name,set=set_,dur=dur,vo=list(vo),sfx=list(sfx),fn=f,**kw);ORDER.append(name);return f
    return d
def go(P,t0=0.,v=1.13):
    """walk through points at an even pace"""
    o=[(t0,*P[0])];t=t0
    for a,b in zip(P,P[1:]): t+=math.dist(a[:2],b[:2])/v;o.append((t,*b))
    return o
class Stage:
    """builds one shot: set, people, camera"""
    def __init__(s,sh): s.sh=sh;s.n=round(sh['dur']*FPS);s.rigs={};s.acts=[]
    def rig(s,k):
        if k not in s.rigs:
            s.rigs[k]=r=Rig(k,dict(rook=1.80,tess=1.68,prof=1.78)[k])
            if k=='rook': r.arm.data.pose_position='POSE';sword(r);s.gun=pistol();armed(r,s.gun)
        return s.rigs[k]
    def act(s,who,path,gun=0,**kw): a=Actor(s.rig(who),path if isinstance(path,list) else [(0.,*path)],**kw);a.bake(s.n);s.acts.append(a);(gunkeys(s.gun,a,gun) if gun else None);return a
    def cam(s,keys,mm=35,fstop=None,focus=None,hand=1.,ease_=True):
        """keys: [(t,loc,target)]. eased moves with a slight human unsteadiness"""
        o=camera(keys[0][1],keys[0][2],mm if isinstance(mm,(int,float)) else mm[0],fstop=fstop,focus=focus or 2);F=range(0,s.n+3);L=[];Qs=[];fo=[];sd=sum(map(ord,s.sh['name']))
        w=lambda t,a:sum(math.sin(t*f+a*7.1+sd+i*2.3)*k for i,(f,k) in enumerate(((.7,1),(1.6,.5),(3.1,.22),(5.3,.08))))
        for f in F:
            t=(f-1)/FPS;A,B_=keys[0],keys[-1]
            for a,b in zip(keys,keys[1:]):
                if t>=a[0]: A,B_=a,b
            k=0 if A is B_ or B_[0]==A[0] else max(0,min(1,(t-A[0])/(B_[0]-A[0])));k=ease(k) if ease_ else k;l=V(A[1]).lerp(V(B_[1]),k);tg=V(A[2]).lerp(V(B_[2]),k);h=hand;l+=V((w(t,1),w(t,2),w(t,3)))*.0032*h;tg+=V((w(t,4),w(t,5),w(t,6)))*.0045*h*max(1,(tg-l).length*.4)
            q=(tg-l).to_track_quat('-Z','Y');q=q if not Qs or Qs[-1].dot(q)>=0 else -q;L.append(l);Qs.append(q);fo.append((tg-l).length if focus is None else (focus(t) if callable(focus) else focus))
        a=bpy.data.actions.new('cam');sl=a.slots.new('OBJECT','cam');cb=a.layers.new('l').strips.new(type='KEYFRAME').channelbag(sl,ensure=True);ad=o.animation_data_create();ad.action=a;ad.action_slot=sl
        for dp,i,vals in [('location',i,[l[i] for l in L]) for i in range(3)]+[('rotation_quaternion',i,[q[i] for q in Qs]) for i in range(4)]:
            fc=cb.fcurves.new(dp,index=i);fc.keyframe_points.add(len(vals));co=np.empty(len(vals)*2);co[0::2]=list(F);co[1::2]=vals;fc.keyframe_points.foreach_set('co',co);fc.keyframe_points.foreach_set('interpolation',[1]*len(vals));fc.update()
        s.camo=o;s.focus=fo;s.mm=mm;return o
    def key(s,o,dp,fn,i=-1):
        for f in range(0,s.n+3): v=fn((f-1)/FPS);(setattr(o,dp,v) if i<0 else getattr(o,dp).__setitem__(i,v));o.keyframe_insert(dp,index=i,frame=f)
    def swing(s,o,a,b,t0,t1): s.key(o,'rotation_euler',lambda t:lerp(a,b,ease((t-t0)/(t1-t0))),2)
# ================================================================= STREET
STREET=lambda st:sets3.set_street()
@shot('01','street',9.0,sfx=[('bell',.4,.55),('steps',3.0,'stone',.8)])
def _(s,S):
    s.act('rook',go([(-1.45,-9.2),(-1.05,4)],.6),look=[(5.5,8.5,(-3,8,3))]);s.act('tess',go([(-.42,-9.75),(-.15,4)],.6),phase=.32)
    s.cam([(0,(.50,-7.1,1.66),(-.12,20,3.0)),(9,(.46,-6.3,1.60),(-.12,20,2.75))],25)
@shot('02','street',3.6,sfx=[('steps',0,'stone',1.)])
def _(s,S):
    s.act('rook',go([(.10,-4.6),(.10,6)],-.35),phase=.05);s.act('tess',go([(-.70,-5.3),(-.66,6)],-.35),phase=.46)
    s.cam([(0,(1.0,-3.05,.13),(-.10,1.5,.50)),(3.6,(.96,-2.90,.13),(-.12,1.5,.52))],30,fstop=4,focus=1.9)
@shot('03','street',7.8,vo=[('T03',.5),('R03',2.85)],sfx=[('steps',0,'stone',.8)])
def _(s,S):
    s.act('rook',go([(-.50,-1.2),(-.60,12)],-1.),look=[(3.4,6.2,lambda t:(.35,1.7+1.13*t,1.55),.55)]);s.act('tess',go([(.32,-1.35),(.26,12)],-1.),phase=.41,look=[(.3,3.2,lambda t:(-.55,.6+1.13*t,1.72),.9)])
    s.cam([(0,(.62,-2.75,1.50),(-.10,2.6,1.42)),(7.8,(.48,5.60,1.50),(-.16,11.0,1.42))],35,ease_=False,fstop=4,focus=2.7)
@shot('04','street',7.6,vo=[('T04a',1.35),('R04a',3.85),('T04b',6.85)],sfx=[('steps',0,'stone',.7,2.0)])
def _(s,S):
    s.act('rook',go([(-1.35,1.2),(-1.75,3.55)],-.35),face=[(1.4,1.55),(2.3,.62)],look=[(1.8,9,(4.7,8.0,11.5),.85)]);s.act('tess',go([(-.55,1.05),(-.80,3.15)],-.30),phase=.3,face=[(1.4,1.55),(2.4,2.2)],look=[(.6,3.1,(4.7,8,9),.8),(3.5,6.3,(-1.75,3.6,1.68),.9),(6.5,9,(4.7,8,2.2),.8)])
    s.cam([(0,(-2.95,1.15,1.52),(-.95,4.35,1.52)),(7.6,(-2.80,1.28,1.55),(-.95,4.35,1.58))],38,fstop=3.5,focus=2.8)
@shot('05','street',5.6,vo=[('R04',1.05)],sfx=[('wind',0,1),('steps',0,'stone',.9)])
def _(s,S):
    zr=lambda x:0. if x<2.80 else .15 if x<4.0 else .235 if x<4.36 else .31
    P=lambda pts,t0:[(t,x,y,float(np.interp(x,[2.65,2.92,3.92,4.06,4.28,4.42],[0,.15,.15,.235,.235,.31]))) for t,x,y in ((t0+math.dist(pts[0],p)/1.13,*p) for p in [(pts[0][0]+(pts[1][0]-pts[0][0])*k/40,pts[0][1]+(pts[1][1]-pts[0][1])*k/40) for k in range(41)])]
    s.act('rook',P([(-.35,6.70),(4.30,7.72)],.55),ground=lambda x,y:zr(x),look=[(-1,9,(4.7,8.0,2.0),.6)]);s.act('tess',P([(-1.0,7.45),(4.30,8.45)],.35),ground=lambda x,y:zr(x),phase=.3,look=[(-1,2.2,(4.7,8,8.),.7)])
    s.cam([(0,(-3.05,5.55,1.25),(4.7,8.05,3.25)),(5.6,(-2.72,5.75,1.32),(4.7,8.05,2.15))],27)
# ================================================================= LOBBY (mirrored: doors x 2.15-3.85, boxes on the x=5 wall, stairs towards -x)
@shot('06','lobby',4.4,sfx=[('door',.35,.8),('steps',1.5,'stone',.7)])
def _(s,S):
    dl,d2=S['doors'];th=lambda t:1.30*ease((t-.65)/1.35);ph_=lambda t:1.20*ease((t-.80)/1.4);s.key(dl,'rotation_euler',th,2);s.key(d2,'rotation_euler',lambda t:PI-ph_(t),2)
    s.act('rook',go([(3.12,-1.18),(3.02,3.4)],.35),look=[(2.2,9,(4.9,3.6,1.5),.8)],layers=[palm('Right',lambda t:V((3.825-math.cos(th(t))*.60-math.sin(th(t))*.03,-.10+math.sin(th(t))*.60-math.cos(th(t))*.03,1.22)),lambda t:(-math.sin(th(t))*-1*0+math.sin(th(t)),math.cos(th(t)),0),a=.15,b=1.35,i=.45,o=.5)])
    s.act('tess',go([(2.72,-1.75),(2.55,3.2)],.35),phase=.43,look=[(2.8,9,(0,2.4,2.4),.7)])
    s.cam([(0,(2.75,4.7,1.28),(3.0,0,1.38)),(4.4,(2.75,4.45,1.30),(3.0,0,1.36))],27)
@shot('07','lobby',10.1,vo=[('R07a',.8),('T07',4.25),('R07b',5.65)],sfx=[('house',0,1)])
def _(s,S):
    s.act('rook',(4.42,3.27),face=.36,look=[(-2,12,(4.97,3.68,1.33))],layers=[grip('Left',(4.885,3.685,1.335),(.99,.10,-.06),(.10,-.99,.0),.004,a=.6,b=4.6,i=.7,o=.7,kind='ball',along=.068,palm=.026,tset=(1.,.2,.1))],idle_t=2);s.act('tess',(3.62,2.62),face=.75,look=[(-2,9,(4.95,3.6,1.35))],idle_t=5)
    s.cam([(0,(4.05,4.62,1.52),(4.74,3.42,1.36)),(10.1,(4.12,4.50,1.49),(4.82,3.45,1.34))],40,fstop=2.8,focus=1.28)
def lobz(x,y): return 0. if x>.15 else min(9,math.floor((.15-x)/.28)+1)*.175
@shot('08','lobby',4.6,sfx=[('steps',0,'stone',.8,2.0),('steps',2.0,'wood',.8)])
def _(s,S):
    def P(x0,y0,y1,t0):
        L=[(t0,x0,y0,0.)];t=t0+(x0-.35)/1.05;L.append((t,.35,y1,0.))
        for k in range(1,22): x=.35-k*.09;L.append((t+(.35-x)/.52,x,y1,max(0.,(.29-x)/.28*.175)))
        return L
    s.act('rook',P(3.0,3.05,2.72,-.6),ground=lobz,k=.6,look=[(2.0,9,(-2.6,2.5,3.1),.8)]);s.act('tess',P(3.9,2.55,2.20,-.6),ground=lobz,k=.6,phase=.35)
    s.cam([(0,(-2.25,2.42,2.95),(1.7,2.45,.95)),(4.6,(-2.30,2.42,3.02),(1.2,2.45,1.05))],25)
# ================================================================= STAIRS
def stairz(x,y):
    if y<1.0: return 0.
    if y>=3.8: return 1.75
    u=(y-1.0)/.28;i=math.floor(u);return min(1.75,(i+1)*.175)
def ramp(y): return max(0.,min(1.75,(y-.86)/.28*.175))
def climb(x,y0,y1,t0,v=.50): return [(t0+(y-y0)/v,x,y,ramp(y)) for y in np.linspace(y0,y1,30)]
@shot('09','stairs',4.6,vo=[('T10',2.75)],sfx=[('steps',0,'wood',.8)])
def _(s,S):
    s.act('rook',climb(1.30,1.0,5.2,-1.6),ground=stairz,k=.5,look=[(2.4,9,(3.5,4.6,4.5),.8)]);s.act('tess',climb(.72,.3,4.5,-1.6),ground=stairz,k=.5,phase=.43)
    s.cam([(0,(1.62,-1.30,1.45),(1.50,4.2,2.05)),(4.6,(1.60,-1.05,1.48),(1.50,4.2,2.45))],21)
@shot('10','stairs',5.8,vo=[('R10',1.0)],sfx=[('steps',0,'wood',.6,1.6),('house',0,1)])
def _(s,S):
    z=1.75;s.act('rook',[(-.2,1.10,4.0,z),(1.25,1.86,4.42,z)],face=[(1.2,.4),(2.3,1.35)],look=[(1.6,9,(1.95,9,3.6),.7)]);s.act('tess',[(-.3,.55,3.95,z),(1.3,1.20,4.42,z)],phase=.3,face=[(1.2,.4),(2.2,.32)],look=[(1.2,9,(1.86,4.42,z+1.68),.9)])
    s.cam([(0,(3.05,2.55,z+1.55),(1.55,4.9,z+1.42)),(5.8,(2.92,2.72,z+1.57),(1.62,4.9,z+1.46))],38,fstop=3.5,focus=2.4)
# ================================================================= HALLWAY (door 24: x 2.15, y 1.15-2.10)
def upz(x,y): return 0. if x>=0 or y<1.40 else min(0.,-1.925+(math.floor((x+3.08)/.28)+1)*.175)
def upramp(x): return min(0.,max(-1.925,-1.925+(x+3.08+.14)/.28*.175))
@shot('11','hallway',7.0,sfx=[('steps',0,'wood',.8,5.2),('house',0,1)])
def _(s,S):
    def P(x0,t0,end,v=.56):
        L=[(t0+(x-x0)/v,x,1.86,upramp(x)) for x in np.linspace(x0,.12,24)];t=L[-1][0];return L+[(t+math.dist((.12,1.86),end)/.95,*end,0.)]
    s.act('rook',P(-2.05,0.,(1.36,1.62)),ground=upz,k=.6,face=0.,look=[(3.3,9,(2.15,1.62,1.62),.8)]);s.act('tess',P(-2.95,.0,(1.18,2.30)),ground=upz,k=.6,phase=.3,face=-.35,look=[(4.6,9,(2.15,1.62,1.62),.8)])
    s.cam([(0,(.86,-.86,1.56),(.02,2.6,1.02)),(7,(.70,-.80,1.54),(.62,2.6,1.20))],24)
K=(.41,.66,1.14)
@shot('12','hallway',2.9,sfx=[('knock',.5,1.)])
def _(s,S):
    def tg(t): h=max(math.exp(-((t-.5-k)/.045)**2) for k in K);return V((2.150+.082*h,1.60,1.44))
    s.act('rook',(1.66,1.50),face=0.,look=[(-2,9,(2.3,1.62,1.62))],layers=[grip('Right',tg,(1,.04,-.05),(.05,.80,.60),.007,a=-.9,b=2.15,i=.5,o=.5,kind='rod',along=-.004,palm=.012,rs=dict(Ring=.8,Pinky=.7))],idle_t=3)
    s.cam([(0,(1.22,2.30,1.60),(2.24,1.55,1.545)),(2.9,(1.25,2.26,1.60),(2.24,1.56,1.545))],38,fstop=2.8,focus=1.15)
@shot('13','hallway',4.4,vo=[('T13',.8)],sfx=[('house',0,1)])
def _(s,S):
    s.act('rook',(1.38,1.40),face=.12,look=[(-2,2.4,(2.3,1.6,1.6)),(2.6,9,(1.35,2.2,1.55),.8)],idle_t=6);s.act('tess',(1.33,2.12),face=-.38,look=[(-2,9,(2.3,1.6,1.55))],idle_t=2)
    s.cam([(0,(.22,.52,1.58),(2.0,2.05,1.45)),(4.4,(.28,.60,1.58),(2.0,2.05,1.45))],33,fstop=3.5,focus=1.7)
@shot('14','hallway',6.0,vo=[('R14',.6)],sfx=[('house',0,.8)])
def _(s,S):
    s.act('rook',(1.60,2.16),face=-.28,look=[(-2,9,(2.3,1.75,1.35),.9)],layers=[lean(-2,99,.16)],idle_t=8);s.cam([(0,(1.02,.62,1.02),(2.28,1.62,1.12)),(1.5,(1.02,.64,.95),(2.28,1.62,1.02)),(6,(1.10,.72,.24),(2.28,1.60,.05))],32,fstop=4,focus=1.5)
H24=(2.28,2.075);W24=.90
@shot('15','hallway',2.0,sfx=[('door',.30,.55)])
def _(s,S):
    d=S['doors'][24];th=lambda t:.10*ease((t-1.55)/.6);s.key(d,'rotation_euler',lambda t:-PI/2+th(t),2);kn=leaf(H24,-PI/2,W24-.06,1.042,.0225+.066);tw=lambda t:.85*ease((t-.75)/.6);light('AREA',(1.05,.9,1.9),1.6,(1,.74,.46),.5,(0,-.75,.35),name='knoblight')
    s.act('rook',(1.83,1.54),face=-.16,look=[(-2,9,(2.3,1.3,1.1))],layers=[grip('Right',lambda t:kn(th(t)),lambda t:Matrix.Rotation(th(t),3,'Z')@V((.97,.10,-.10)),lambda t:Matrix.Rotation(th(t),3,'Z')@V((0,.95*math.cos(tw(t))-.30*math.sin(tw(t)),.30*math.cos(tw(t))+.95*math.sin(tw(t)))),.029,a=-.15,b=9,i=.60,kind='ball',along=.030,palm=.006,pole=(-.55,-.10,-.8))],idle_t=4)
    s.cam([(0,(1.34,.54,.92),(2.20,1.24,1.045)),(2.0,(1.38,.57,.93),(2.21,1.24,1.045))],50,fstop=2.8,focus=1.10)
@shot('15c','living',3.0,vo=[('R15a',.95),('T15',1.95)],sfx=[('creak',.05,.7),('fire',0,.8)])
def _(s,S):
    th=lambda t:lerp(.08,.42,ease((t-.10)/1.6));s.key(S['door'],'rotation_euler',th,2);light('AREA',(3.05,.95,1.75),2.6,(1,.72,.42),.35,(-1.35,0,-.42),flick=.12,name='firespill');s.act('rook',[(.3,2.47,-.86,0.),(1.9,2.52,-.66,0.)],k=.5,face=1.42,look=[(-2,1.7,(3.3,2.0,1.45),.8),(1.8,9,(1.9,3.2,1.1),.55)],idle_t=4)
    s.cam([(0,(3.36,1.42,1.53),(2.66,-.20,1.47)),(3.0,(3.28,1.28,1.53),(2.62,-.20,1.49))],46,fstop=2.8,focus=2.15)
@shot('16','hallway',6.0,vo=[('R15b',.95)],sfx=[('house',0,1)])
def _(s,S):
    d=S['doors'][24];d.rotation_euler.z=-PI/2+.42;s.act('rook',(1.70,1.45),face=.15,look=[(-2,.5,(2.6,1.7,1.5)),(.7,4.6,(1.40,2.35,1.56),.9),(4.9,9,(2.6,1.7,1.5))],idle_t=9);s.act('tess',(1.38,2.30),face=-.55,look=[(-2,.6,(2.5,1.6,1.4)),(.8,5.0,(1.70,1.45,1.68),.9),(5.2,9,(2.5,1.6,1.4))],idle_t=1)
    s.cam([(0,(.62,.42,1.66),(1.62,2.25,1.52)),(6.0,(.66,.50,1.66),(1.62,2.25,1.52))],42,fstop=2.8,focus=2.0)
# ================================================================= LIVING ROOM (door x 1.85-2.80 at y=0, fire on the right wall, kitchen door on the left)
def livdoor(S,s,a,b,t0,t1): s.swing(S['door'],a,b,t0,t1)
HL=(1.875,-.20)
@shot('17','living',4.4,sfx=[('fire',0,1),('creak',.5,.5),('steps',1.6,'wood',.6)])
def _(s,S):
    th=lambda t:lerp(.42,1.46,ease((t-.45)/1.5));s.key(S['door'],'rotation_euler',th,2);pt=leaf(HL,0.,.72,1.18,.05)
    s.act('rook',go([(2.40,-.72),(2.32,1.75)],.75,.95),face=1.57,look=[(1.9,9,(1.0,3.1,.8),.7)],layers=[palm('Left',lambda t:pt(th(t)),lambda t:(-math.sin(th(t)),math.cos(th(t)),0),a=.0,b=1.45,i=.4,o=.5)]);s.act('tess',[(-3.,2.36,-1.50),(1.0,2.36,-1.44),(3.65,2.30,.95)],phase=.3,look=[(2.6,9,(4.2,2.75,.6),.7)])
    s.cam([(0,(3.55,4.25,.78),(2.35,.2,1.20)),(4.4,(3.45,4.10,.80),(2.35,.2,1.20))],28)
@shot('18','living',5.4,vo=[('T17',2.0)],sfx=[('fire',0,1),('steps',0,'wood',.7,2.6)])
def _(s,S):
    livdoor(S,s,1.46,1.46,0,1);s.act('rook',go([(2.16,.35),(1.98,2.20)],.0),face=[(1.8,1.6),(3.0,2.5)],look=[(1.8,9,(.95,3.15,.7))]);s.act('tess',go([(2.72,.45),(2.98,1.95)],.0),phase=.42,face=[(1.5,1.4),(2.6,.75)],look=[(1.4,9,(4.2,2.75,.4))])
    s.cam([(0,(2.40,-.30,1.58),(2.38,5,1.32)),(5.4,(2.40,-.02,1.56),(2.40,5,1.28))],22)
@shot('19','living',6.6,vo=[('R18',.5)],sfx=[('fire',0,.9),('clock',0,.6)])
def _(s,S):
    livdoor(S,s,1.46,1.46,0,1);s.act('rook',(2.08,2.62),face=2.55,look=[(-2,9,(.95,3.15,.68))],layers=[lean(-2,99,.35)],idle_t=3)
    s.cam([(0,(2.18,3.22,1.24),(.96,3.14,.66)),(6.6,(1.80,3.20,1.02),(.95,3.14,.69))],40,fstop=2.8,focus=lambda t:lerp(1.35,.92,ease(t/6.6)))
@shot('20','living',2.6,sfx=[('clock',0,1.),('fire',0,.6)])
def _(s,S): s.cam([(0,(3.12,3.05,1.42),(4.15,2.72,1.27)),(2.6,(3.20,3.02,1.41),(4.15,2.72,1.27))],48,fstop=2.8,focus=1.08)
@shot('21','living',6.4,vo=[('T20',2.0),('R20',3.75)],sfx=[('pistol',.62,1.),('fire',0,.8)])
def _(s,S):
    livdoor(S,s,1.46,1.46,0,1);up=lambda t:ease((t-1.05)/1.0)
    s.act('rook',(2.75,2.55),face=-.62,gun=lambda t:ease((t-.72)/.25),look=[(-2,1.6,(4.6,1.2,1.1),.6),(1.8,9,(4.8,1.2,1.45),.9)],idle_t=2,layers=[armpose([(.80,(.02,-.225,.985),-1.25,.0),(2.0,LEVEL,-.03,.02),(4.6,LEVEL,-.03,.02),(5.8,READY,-.55,.05)],a=.10,b=99,i=.62)])
    s.act('tess',(1.72,2.02),face=.15,look=[(-2,3.4,(2.95,2.45,1.15),.9),(3.8,9,(2.75,2.55,1.68),.9)],idle_t=6)
    s.cam([(0,(2.42,.86,1.12),(2.86,2.6,1.20)),(6.4,(2.34,.90,1.24),(2.92,2.6,1.36))],27,fstop=3.2,focus=1.70)
# ================================================================= THE PASSAGE, then KITCHEN / BATHROOM (kitchen: they come in through the front wall, x 2.05-3.05)
DRAWN=lambda pitch=-.55:armpose([(0.,READY,pitch,.03)])
@shot('21b','kitchen',4.0,look='passage',sfx=[('house',0,1),('steps',0,'wood',.8),('drip',.5,.4)])
def _(s,S):
    s.act('rook',go([(2.50,-3.05),(2.50,1.0)],-.1,.92),gun=1,layers=[DRAWN(-.35)],look=[(.2,9,(2.55,2.5,1.2),.6)]);s.act('tess',go([(2.72,-3.75),(2.68,.4)],-.1,.92),phase=.43,look=[(.8,2.6,(1.85,-2.0,1.5),.7)])
    s.cam([(0,(2.55,-4.62,1.52),(2.55,1.0,1.36)),(4,(2.55,-4.30,1.52),(2.55,1.0,1.36))],26)
@shot('22','kitchen',5.4,sfx=[('house',0,1),('steps',0,'stone',.6)])
def _(s,S):
    s.act('rook',go([(2.62,-.55),(3.42,1.35),(3.55,2.55),(3.42,3.35)],-.2,.92),gun=1,layers=[DRAWN()],face=1.35,look=[(.2,2.6,(1.5,1.0,1.2),.6),(3.0,9,(3.9,5.5,1.4),.8)]);s.act('tess',go([(2.48,-1.35),(2.42,.35),(1.45,1.25),(1.38,1.95)],-.2,.92),phase=.44,face=2.3,look=[(1.6,9,(.4,2.8,1.0),.9)])
    s.cam([(0,(4.62,.34,1.56),(1.45,4.2,1.22)),(5.4,(4.52,.46,1.55),(1.62,4.2,1.20))],24)
@shot('23','kitchen',3.6,vo=[('T22',1.35)],sfx=[('house',0,1),('kettle',.55,.6)])
def _(s,S):
    kt=S['kettle'];up=lambda t:.055*ease((t-.75)/.7);s.key(kt,'location',lambda t:.852+up(t),2);s.key(kt,'rotation_euler',lambda t:.10*math.sin((t-1.3)*7)*win(t,1.35,2.3,.25,.3),0)
    s.act('tess',(.99,2.50),face=3.30,look=[(-2,9,(.51,2.80,1.02))],layers=[lean(-2,99,.24),grip('Right',lambda t:V((.51,2.80,1.127+up(t))),(-.88,.48,0),(-.48,-.88,0),.015,a=-.30,b=99,i=.6,along=.006,palm=.008)],idle_t=3);s.cam([(0,(1.55,3.62,1.40),(.60,2.72,1.05)),(3.6,(1.47,3.56,1.38),(.58,2.72,1.07))],38,fstop=2.8,focus=1.30)
@shot('24','bathroom',3.6,vo=[('T23',2.0)],sfx=[('drip',0,1),('creak',.1,.4)])
def _(s,S):
    s.act('tess',go([(1.62,-1.35),(1.55,-.42)],-.3,.9),face=1.62,look=[(.9,1.9,(.4,2,1.2),.7),(2.0,9,(2.2,2,.6),.7)]);s.cam([(0,(1.16,-1.32,1.55),(1.38,3.2,1.20)),(3.6,(1.18,-1.10,1.55),(1.36,3.2,1.20))],24)
@shot('25','kitchen',3.8,sfx=[('house',0,1),('steps',0,'stone',.8),('hum',0,.25)])
def _(s,S):
    s.act('rook',go([(1.15,1.42),(3.35,1.55),(3.95,2.6),(3.95,5.2)],-1.1,1.05),gun=1,layers=[DRAWN()]);s.act('tess',go([(.55,1.10),(3.15,1.18),(3.85,2.2),(3.85,4.6)],-1.3,1.05),phase=.3);s.cam([(0,(3.02,3.05,.17),(5.0,.96,.42)),(3.8,(3.10,2.94,.17),(5.0,.96,.36))],32,fstop=4,focus=2.7)
# ================================================================= BEDROOM
@shot('26','bedroom',3.8,sfx=[('house',0,1),('creak',.0,.3),('steps',0,'wood',.6)])
def _(s,S): s.act('rook',go([(1.72,-.75),(1.80,.9),(2.05,2.7)],-.2,.80),gun=1,layers=[DRAWN(-.25)],look=[(1.5,9,(3.6,3,.8),.8)]);s.cam([(0,(1.72,-1.75,1.54),(2.0,4.7,1.18)),(3.8,(1.74,-1.30,1.54),(2.0,4.7,1.18))],24)
@shot('27','bedroom',1.6,vo=[('R27a',.25)],sfx=[('house',0,1)])
def _(s,S): s.cam([(0,(1.75,1.35,1.35),(3.4,3.1,.70)),(1.6,(1.82,1.42,1.33),(3.4,3.1,.70))],34,fstop=4,focus=2.4)
@shot('28','bedroom',2.6,sfx=[('house',0,1)])
def _(s,S): light('AREA',(1.5,2.5,2.35),4.2,(1,.74,.46),.4,(0,.75,.35),name='coatlight');s.cam([(0,(2.60,2.75,1.48),(.10,1.42,1.38)),(2.6,(2.40,2.62,1.50),(.10,1.42,1.45))],38,fstop=4,focus=2.6)
@shot('29','bedroom',6.0,vo=[('T27',.7),('R27b',3.2)],sfx=[('house',0,1),('wind',0,.5)])
def _(s,S):
    s.act('rook',(1.92,3.72),face=1.62,gun=1,layers=[armpose([(0.,(.20,-.24,.94),-1.05,.0)])],look=[(-2,2.6,(2.2,9,2.5),.6),(2.8,9,(1.2,2.4,1.2),.35)],idle_t=4);s.act('tess',(1.30,2.55),face=.95,look=[(-2,9,(1.92,3.72,1.65),.9)],idle_t=8)
    s.cam([(0,(2.05,.95,1.52),(1.95,4.7,1.42)),(6,(2.02,1.25,1.52),(1.98,4.7,1.44))],34,fstop=4,focus=2.7)
# ================================================================= KITCHEN AGAIN: back through the hall doorway, the lit door is in the right wall (x=5, y .50-1.42)
HS=(5.10,1.395)
@shot('30','kitchen',4.4,vo=[('T28',1.6)],sfx=[('house',0,1),('steps',0,'stone',.6,1.3),('hum',0,.35)])
def _(s,S):
    s.act('rook',go([(3.98,5.0),(3.98,3.55)],-.6,1.0),face=-1.10,gun=1,layers=[DRAWN()],look=[(2.2,9,(5.0,.96,.3),.9)]);s.act('tess',go([(3.72,5.6),(3.62,4.0),(3.16,2.95)],-.6,1.0),phase=.3,face=-.85,look=[(.8,9,(5.0,.96,.10),1.)]);s.cam([(0,(2.92,4.18,1.62),(4.70,.80,.98)),(4.4,(2.95,4.06,1.60),(4.72,.80,.92))],29,fstop=5,focus=3)
@shot('31','kitchen',3.8,sfx=[('door',.5,.9),('hum',.8,.7)])
def _(s,S):
    th=lambda t:1.20*ease((t-.95)/2.3);s.key(S['shop'],'rotation_euler',lambda t:-PI/2+th(t),2);pt=leaf(HS,-PI/2,.60,1.24,.0225)
    s.act('rook',[(1.3,4.45,.98,0.),(3.6,4.80,.94,0.)],k=.6,face=-.02,gun=1,look=[(-2,9,(6.5,.96,1.25))],layers=[armpose([(0.,READY,-.45,.05),(1.2,READY,-.45,.05),(2.8,(.40,-.14,1.25),-.12,.03)]),palm('Left',lambda t:pt(th(t)),lambda t:(math.cos(th(t)),math.sin(th(t)),0),a=-.25,b=2.4,i=.6,o=.6)],idle_t=5)
    s.cam([(0,(3.55,1.98,1.56),(5.0,.86,1.30)),(3.8,(3.66,1.92,1.56),(5.05,.86,1.32))],34,fstop=2.8,focus=1.5)
# ================================================================= WORKSHOP (door x .95-1.85 at y=0; board on y=5.4 around x 2.72; body near 3.95,2.75)
def body(s):
    light('AREA',(4.35,2.35,2.55),5.0,(1,.74,.46),.35,(.12,.35,0),flick=.03,name='benchlamp');s.act('prof',(4.02,2.38),face=1.95,layers=[fallen],idle_t=1);bl=sets2.blood((3.86,3.16,.003),3);bl.rotation_euler.z=1.7;bl.scale=(1.30,1.42,1.)
def shopdoor(S,s,a,b,t0,t1): s.swing(S['door'],a,b,t0,t1)
def shopback():
    """the kitchen behind the open door"""
    slab(-1.2,-5.2,4.2,-.24,0,pbr('floor_tiles_06',(.66,.58,.47),.78,.45,1.,-.12,1.2,.52,0,dirt=.5));wall((3.4,-5.2),(-1.0,-5.2),2.95,sets.brick('in'));wall((-1.0,-5.2),(-1.0,-.24),2.95,sets.brick('in'));wall((3.4,-.24),(3.4,-5.2),2.95,sets.brick('in'));slab(-1.2,-5.2,4.2,-.24,2.95,sets.plaster('ceil'),False);light('POINT',(.9,-2.7,2.05),20,WARM,.06,flick=.035)
@shot('32','workshop',4.2,sfx=[('hum',0,1),('creak',0,.6)])
def _(s,S):
    shopback();shopdoor(S,s,.55,1.65,-.3,1.7);s.act('rook',go([(1.44,-.9),(1.47,.72)],.9,.8),face=1.5,gun=1,layers=[armpose([(0.,(.40,-.14,1.25),-.12,.03),(2.6,READY,-.5,.03)])],look=[(1.2,9,(2.4,3.2,1.),.8)]);s.act('tess',go([(1.38,-1.9),(1.36,-.12)],1.0,.75),phase=.3,face=1.5,look=[(1.8,9,(2.6,5.4,1.7),.8)]);s.cam([(0,(2.92,3.35,1.18),(1.45,0,1.30)),(4.2,(2.80,3.25,1.20),(1.45,0,1.30))],32,fstop=5,focus=3.6)
@shot('33','workshop',6.2,sfx=[('hum',0,1),('steps',.4,'wood',.6,3.0)])
def _(s,S):
    body(s);shopdoor(S,s,1.65,1.65,0,1);s.act('rook',go([(1.50,.62),(1.95,1.02),(2.55,1.02)],.2,.7),face=[(2.0,1.3),(3.4,.9)],gun=1,layers=[DRAWN()],look=[(1.2,9,(2.7,5.4,1.6),.7)]);s.cam([(0,(3.62,.22,1.70),(2.55,5.2,1.14)),(6.2,(3.52,.42,1.66),(2.60,5.2,1.14))],23)
@shot('34','workshop',4.8,sfx=[('hum',0,1)])
def _(s,S): body(s);s.cam([(0,(.62,.92,1.32),(1.60,2.35,.92)),(4.8,(1.55,.88,1.30),(2.35,2.35,.95))],35,fstop=3.2,focus=1.55)
@shot('35','workshop',3.4,sfx=[('hum',0,.8),('steps',0,'wood',.6,1.0)])
def _(s,S):
    body(s);s.act('tess',go([(1.62,.78),(3.12,1.05)],-.9,.9),face=[(.6,.6),(1.4,.95)],look=[(-2,.9,(5,2.5,1.2),.6),(1.0,9,(3.95,2.7,.1))],idle_t=2);s.cam([(0,(4.75,3.55,.42),(3.25,1.05,1.14)),(3.4,(4.68,3.45,.44),(3.25,1.05,1.18))],36,fstop=2.8,focus=2.85)
@shot('36','workshop',4.6,vo=[('T33',.35)],sfx=[('hum',0,.6)])
def _(s,S): body(s);s.cam([(0,(3.98,2.50,2.68),(3.90,2.62,0)),(4.6,(3.96,2.60,2.52),(3.88,2.72,0))],21,hand=.6)
@shot('37','workshop',9.0,vo=[('R35a',1.6),('T35',4.7),('R35b',6.6)],sfx=[('hum',0,.7)])
def _(s,S):
    body(s);s.act('rook',(3.30,2.86),face=.35,look=[(-2,9.5,(3.9,3.0,.15))],layers=[kneel(-1.4,99,1.6),lean(.3,3.9,.80,.8,.9),palm('Right',(3.74,2.78,.372),(.12,.05,-1),(.95,.12,.05),.7,3.4,.7,.8,curl=.22)],idle_t=3);s.act('tess',(2.62,3.42),face=-.45,look=[(-2,9,(3.9,3.0,.1))],idle_t=5)
    s.cam([(0,(5.05,1.38,.86),(3.35,2.98,.80)),(9,(4.95,1.48,.84),(3.32,2.95,.84))],27,fstop=3.5,focus=2.3)
@shot('38','workshop',2.8,sfx=[('hum',0,.7)])
def _(s,S):
    body(s);g=glb(f'{AS}/chars/glasses.glb','goggles');g.scale=(.088,)*3;g.location=(3.36,3.55,.026);g.rotation_euler=(.12,.05,2.1);s.cam([(0,(2.92,3.05,.36),(3.42,3.55,.03)),(2.8,(2.96,3.09,.34),(3.42,3.55,.03))],45,fstop=2.8,focus=.75)
@shot('39','workshop',3.4,vo=[('T37',1.3)],sfx=[('hum',0,.7),('steps',0,'wood',.5,1.0)])
def _(s,S):
    body(s);s.act('tess',go([(2.95,2.75),(2.92,3.45)],-.2,.8),face=1.62,look=[(-1,9,(2.75,5.4,1.4))],idle_t=5);s.act('rook',(3.55,2.62),face=1.75,look=[(1.4,9,(2.75,5.4,1.5),.9)],layers=[kneel(-9,1.6,1,1.6)],idle_t=7);s.cam([(0,(3.02,1.30,1.56),(2.85,5.0,1.36)),(3.4,(3.00,1.48,1.57),(2.82,5.0,1.38))],31,fstop=4,focus=2.4)
@shot('40','workshop',5.2,vo=[('R40',.9)],sfx=[('hum',0,.7)])
def _(s,S): s.cam([(0,(2.72,2.75,1.60),(2.72,5.4,1.61)),(5.2,(2.72,3.10,1.61),(2.72,5.4,1.61))],31,hand=.6)
def paper_shot(k,x,z,d0,d1,mm=50):
    def f(s,S): s.cam([(0,(x+.05,5.38-d0,z+.01),(x,5.38,z)),(9,(x+.02,5.38-d1,z),(x,5.38,z))],mm,fstop=5.6,focus=lambda t:lerp(d0,d1,ease(t/9)),hand=.45)
    return f
shot('41','workshop',3.3,vo=[('R41',.7)],sfx=[('hum',0,.6)])(paper_shot('sterling',1.80,1.98,1.56,1.36))
shot('42','workshop',2.9,vo=[('R42',.5)],sfx=[('hum',0,.6)])(paper_shot('penn',2.725,1.98,1.56,1.36))
shot('43','workshop',5.4,vo=[('T43',.5)],sfx=[('hum',0,.6)])(paper_shot('thorne',3.58,1.97,1.56,1.30))
@shot('43b','workshop',7.6,vo=[('R43',.5)],sfx=[('hum',0,.6)])
def _(s,S):
    p=lambda x,d:((x+.05,5.38-d,1.99),(x,5.38,1.975))
    s.cam([(0,*p(1.80,1.22)),(1.5,*p(1.86,1.20)),(2.8,*p(2.70,1.20)),(3.9,*p(2.76,1.18)),(5.2,*p(3.53,1.18)),(7.6,*p(3.59,1.06))],50,fstop=5.6,focus=1.18,hand=.5)
shot('44','workshop',3.4,vo=[('T44',.6)],sfx=[('hum',0,.6)])(paper_shot('oil',1.79,1.26,1.36,1.16))
shot('45','workshop',5.6,vo=[('R38',.6),('T45',4.0)],sfx=[('hum',0,.6)])(paper_shot('vance',2.75,1.255,1.98,1.30))
@shot('46','workshop',2.8,sfx=[('hum',0,.7)])
def _(s,S):
    body(s);light('AREA',(2.75,5.34,1.6),1.2,(1,.78,.52),1.1,(-PI/2,0,0),name='boardbounce');s.act('rook',(3.20,3.90),face=1.80,look=[(-2,9,(2.75,5.4,1.3))],idle_t=11);s.act('tess',(2.30,3.80),face=1.30,look=[(-2,.9,(2.75,5.4,1.3)),(1.1,9,(3.20,3.90,1.66),.8)],idle_t=3);s.cam([(0,(2.76,5.30,1.50),(2.80,3.6,1.57)),(2.8,(2.76,5.24,1.51),(2.80,3.6,1.57))],26,fstop=2.8,focus=1.42)
@shot('47','workshop',10.6,vo=[('R45',.7),('R44b',5.9)],sfx=[('hum',0,.8),('bell',7.2,.4)],fade=2.8)
def _(s,S):
    body(s);s.act('rook',(3.30,3.92),face=1.85,look=[(-2,12,(2.75,5.4,1.3))],idle_t=16);s.act('tess',(2.22,3.80),face=1.30,look=[(-2,.8,(3.30,3.92,1.66),.8),(1.2,12,(2.75,5.4,1.3))],idle_t=8);s.cam([(0,(2.86,1.30,1.52),(2.75,5.2,1.22)),(10.6,(2.86,.80,1.57),(2.75,5.2,1.17))],28)
# ================================================================= build and render
def build(name,w=1920,h=1080,spp=32,noise=.03,bounces=5):
    sh=SH[name];reset();sets.ANIM.clear();R.seed(11);S=getattr(sets3,'set_'+sh['set'])();s=Stage(sh);sh['fn'](s,S);c=setup(w,h,spp,bounces,noise=noise,world=(.004,.006,.012) if sh['set']=='street' else (.0008,.0009,.0012));bpy.context.scene.camera=s.camo;c.frame_start=1;c.frame_end=s.n;c.render.use_motion_blur=True;c.render.motion_blur_shutter=.5
    vl=bpy.context.view_layer;vl.use_pass_z=True
    for a in ('use_pass_combined',): setattr(vl,a,True)
    c.render.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(c.render.image_settings,'media_type') else c.render.image_settings.media_type
    c.render.image_settings.file_format='OPEN_EXR_MULTILAYER';c.render.image_settings.color_depth='16';c.render.image_settings.exr_codec='DWAA';s.scene=c;return s
OFF={}
def absstart():
    o=0
    for n in ORDER: OFF[n]=o;o+=round(SH[n]['dur']*FPS)
    return o
TOTAL=absstart()
def render(s,f,path,seed=0):
    t=(OFF[s.sh['name']]+f-1)/FPS;[g(t) for g in sets.ANIM]
    for o,e,fl,ph_ in LIGHTS:
        if fl: o.data.energy=e*(1+fl*(.5*math.sin(t*7.3+ph_)+.3*math.sin(t*13.1+ph_*2)+.35*math.sin(t*2.1+ph_*3)))
    if s.camo.data.dof.use_dof: s.camo.data.dof.focus_distance=s.focus[min(len(s.focus)-1,f)]
    s.scene.cycles.seed=seed+f;s.scene.frame_set(f);s.scene.render.filepath=path;bpy.ops.render.render(write_still=True)
if __name__=='__main__': print(len(ORDER),'shots',TOTAL,'frames',round(TOTAL/FPS,1),'s')
