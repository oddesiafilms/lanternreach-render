"""Body control for the rigged characters: sampled walk and idle, blended, then arms, legs, head and hands placed by hand."""
from lib import *
from mathutils import Quaternion as Q
FPS=24;B='mixamorig:'
def ease(x): x=max(0.,min(1.,x));return x*x*x*(x*(x*6-15)+10)
def lerp(a,b,t): return a+(b-a)*t
class Rig:
    def __init__(s,key,height):
        before=set(bpy.data.actions);s.e=glb(f'{AS}/chars/{key}.glb',key);s.arm=[o for o in s.e.children_recursive if o.type=='ARMATURE'][0];s.mesh=[o for o in s.e.children_recursive if o.type=='MESH'];s.H=height;s.key=key
        s.e.scale=(height,)*3;s.names=[b.name for b in s.arm.data.bones];s.rest={b.name:b.matrix_local.copy() for b in s.arm.data.bones};s.par={b.name:(b.parent.name if b.parent else None) for b in s.arm.data.bones}
        s.rel={n:(s.rest[s.par[n]].inverted()@s.rest[n] if s.par[n] else s.rest[n]) for n in s.names};s.rel_i={n:m.inverted() for n,m in s.rel.items()};s.act={}
        for a in [a for a in bpy.data.actions if a not in before]:
            cb=a.layers[0].strips[0].channelbag(a.slots[0]);C={}
            for f in cb.fcurves:
                n=f.data_path.split('"')[1];C.setdefault(n,{})[(f.data_path.split('.')[-1],f.array_index)]=f
            s.act[a.name.split('.')[0]]=(C,a.frame_range[1])
        s.arm.animation_data_clear()
        for pb in s.arm.pose.bones: pb.rotation_mode='QUATERNION'
        # walk travel per loop, in model units
        C,L=s.act['walk'];h=C[B+'Hips'];g=lambda t:V([h[('location',i)].evaluate(t) if ('location',i) in h else 0 for i in range(3)]);d=s.rel[B+'Hips'].to_3x3()@(g(L)-g(0));s.walk_v=d/L;s.stride=d.length*height;s.L=L
        for m in s.mesh:
            for mt in m.data.materials:
                for b in [x for x in mt.node_tree.nodes if x.type=='BSDF_PRINCIPLED']: b.inputs['Specular IOR Level'].default_value=.35
    def sample(s,act,t):
        C,L=s.act[act];t=t%L;o={}
        for n in s.names:
            c=C.get(n)
            if not c: o[n]=(V((0,0,0)),Q());continue
            l=V([c[('location',i)].evaluate(t) if ('location',i) in c else 0. for i in range(3)]);q=Q([c[('rotation_quaternion',i)].evaluate(t) if ('rotation_quaternion',i) in c else (1. if i==0 else 0.) for i in range(4)]);o[n]=(l,q.normalized())
        if act=='walk': l,q=o[B+'Hips'];o[B+'Hips']=(l-s.rel[B+'Hips'].to_3x3().inverted()@(s.walk_v*t),q)
        return o
    def blend(s,a,b,w):
        if w<=0: return a
        if w>=1: return b
        return {n:(a[n][0].lerp(b[n][0],w),a[n][1].slerp(b[n][1] if a[n][1].dot(b[n][1])>=0 else -b[n][1],w)) for n in s.names}
    def fk(s,p):
        M={}
        for n in s.names: m=s.rel[n]@Matrix.Translation(p[n][0])@p[n][1].to_matrix().to_4x4();M[n]=M[s.par[n]]@m if s.par[n] else m
        return M
    def kids(s,n):
        if not hasattr(s,'_k'): s._k={}
        if n not in s._k: s._k[n]=[c for c in s.names if s._under(c,n)]
        return s._k[n]
    def _under(s,c,n):
        while c:
            if c==n: return True
            c=s.par[c]
        return False
    def turn(s,M,n,q,pivot=None):
        """rotate a bone and all below it, in model space"""
        p=pivot if pivot is not None else M[n].translation;T_=Matrix.Translation(p)@q.to_matrix().to_4x4()@Matrix.Translation(-p)
        for c in s.kids(n): M[c]=T_@M[c]
    def shift(s,M,n,d):
        for c in s.kids(n): M[c]=Matrix.Translation(d)@M[c]
    def ik(s,M,a,b,c,target,pole,w=1.,rot=None):
        """two-bone reach: a->b->c lands c on target, middle joint bends towards pole"""
        if w<=0: return
        if c.endswith('Hand') and w>.97: want=V(target)
        else: want=None
        a,b,c=B+a,B+b,B+c;keep=M[c].to_3x3().copy();A=M[a].translation.copy();J=M[b].translation.copy();E_=M[c].translation.copy();T_=E_.lerp(target,w);l1=(J-A).length;l2=(E_-J).length;d=T_-A;L=min(d.length,(l1+l2)*.999);L=max(L,abs(l1-l2)*1.02);u=d.normalized();T_=A+u*L
        ca=(l1*l1+L*L-l2*l2)/(2*l1*L);pv=pole-u*pole.dot(u)
        cur=J-A;cur=cur-u*cur.dot(u);pv=pv.normalized();cur=cur.normalized() if cur.length>1e-5 else pv;pv=cur.lerp(pv,w).normalized();J2=A+u*(l1*ca)+pv*(l1*math.sqrt(max(0,1-ca*ca)))
        s.turn(M,a,(J-A).rotation_difference(J2-A));E2=M[c].translation;J3=M[b].translation;s.turn(M,b,(E2-J3).rotation_difference(T_-J3))
        if want is not None: e_=(M[c].translation-want).length*s.H;s.err=max(getattr(s,'err',0),e_);s.errs=getattr(s,'errs',[]);s.errs.append((len(s.errs),round(e_*100)))
        if rot is not None:
            R0=M[c].to_3x3();q=(rot@R0.inverted()).to_quaternion();s.turn(M,c,Q().slerp(q,w))
        elif rot is None and c.endswith('Foot'): q=(keep@M[c].to_3x3().inverted()).to_quaternion();s.turn(M,c,q)
    def curl(s,M,side,amt=1.,thumb=.5,index=None):
        """close the hand"""
        for f in ('Index','Middle','Ring','Pinky'):
            for k in (1,2,3):
                n=f'{B}{side}Hand{f}{k}'
                if n not in M: continue
                kd=[c for c in s.names if s.par[c]==n]
                if not kd: continue
                h=M[B+side+'Hand'].to_3x3();d=(M[kd[0]].translation-M[n].translation).normalized();ax=s.palm_axis(M,side);a=(amt if f!='Index' or index is None else index)*(1.0,1.25,.8)[k-1];s.turn(M,n,Q(ax,a))
        for k in (1,2,3):
            n=f'{B}{side}HandThumb{k}'
            if n in M: s.turn(M,n,Q(s.palm_axis(M,side),thumb*.45))
    def palm_axis(s,M,side):
        """axis that folds the fingers towards the palm"""
        w=M[B+side+'Hand'].translation;i=M[f'{B}{side}HandIndex1'].translation;p=M[f'{B}{side}HandPinky1'].translation;ax=(i-p).normalized();return ax if side=='Right' else -ax if False else (ax if side=='Right' else -ax)
    def to_model(s,p):
        return s.W_i@V(p)
    def place(s,pos,yaw): s.W=Matrix.Translation(V(pos))@Matrix.Rotation(yaw,4,'Z')@Matrix.Scale(s.H,4);s.W_i=s.W.inverted();s.wrot=Matrix.Rotation(yaw,3,'Z')
    def look(s,M,target,w=1.,mx=1.1,body=.25):
        """turn head, neck and a little of the chest towards a world point"""
        if w<=0: return
        t=s.to_model(target);h=M[B+'Head'].translation+V((0,0,.05));d=(t-h).normalized();yw=max(-mx,min(mx,math.atan2(d.y,d.x)));pt=max(-.75,min(.6,math.asin(max(-1,min(1,d.z)))))
        for n,k in (('Spine2',body),('Neck',.35),('Head',.65-body)): s.turn(M,B+n,Q((0,0,1),yw*w*k))
        side=Matrix.Rotation(yw*w,3,'Z')@V((0,-1,0))
        for n,k in (('Neck',.4),('Head',.6)): s.turn(M,B+n,Q(side,pt*w*k))
    def bake(s,M):
        out={}
        for n in s.names: m=(M[s.par[n]].inverted()@M[n]) if s.par[n] else M[n];l,q,_=(s.rel_i[n]@m).decompose();out[n]=(l,q)
        return out
    def set_keys(s,frames):
        """frames: {frame:(pos,yaw,local pose)} -> keyframes, so motion blur is real"""
        e,ar=s.e,s.arm;e.animation_data_clear();ar.animation_data_clear();fr=sorted(frames);e.rotation_mode='XYZ';prev={}
        def write(obj,D):
            a=bpy.data.actions.new(obj.name);sl=a.slots.new('OBJECT',obj.name);ly=a.layers.new('l');st=ly.strips.new(type='KEYFRAME');cb=st.channelbag(sl,ensure=True);ad=obj.animation_data_create();ad.action=a;ad.action_slot=sl
            for (dp,i),vals in D.items():
                f=cb.fcurves.new(dp,index=i);f.keyframe_points.add(len(fr));co=np.empty(len(fr)*2);co[0::2]=fr;co[1::2]=vals;f.keyframe_points.foreach_set('co',co);f.keyframe_points.foreach_set('interpolation',[1]*len(fr));f.update()
        D={('location',i):[frames[f][0][i] for f in fr] for i in range(3)};ys=np.unwrap([frames[f][1] for f in fr]);D[('rotation_euler',2)]=list(ys);write(e,D);D={}
        for n in s.names:
            qs=[]
            for f in fr:
                q=frames[f][2][n][1]
                if qs and qs[-1].dot(q)<0: q=-q
                qs.append(q)
            for i in range(4): D[(f'pose.bones["{n}"].rotation_quaternion',i)]=[q[i] for q in qs]
            if n==B+'Hips' or any(frames[fr[0]][2][n][0].length>1e-4 for _ in (0,)):
                for i in range(3): D[(f'pose.bones["{n}"].location',i)]=[frames[f][2][n][0][i] for f in fr]
        write(ar,D)
class Actor:
    """drives one Rig through a shot. path = [(time,x,y,z?)...] or a spot; everything else is optional layers"""
    def __init__(s,rig,path,face=None,phase=0.,idle_t=0.,look=None,ground=None,layers=(),k=1.):
        s.r=rig;s.P=[(*p,0.)[:4] if len(p)==3 else p for p in path];s.face=face;s.phase=phase;s.idle_t=idle_t;s.lk=look or [];s.ground=ground;s.layers=layers;s.k=k
        T_=[p[0] for p in s.P];s.pos=lambda t:s._pos(t)
        n=1200;t0,t1=T_[0]-1,T_[-1]+1;s.ts=np.linspace(t0,t1,n);xy=np.array([s._pos(t)[:2] for t in s.ts]);seg=np.hypot(*np.diff(xy,axis=0).T);s.dist=np.concatenate([[0],np.cumsum(seg)]);v=np.gradient(s.dist,s.ts);s.v=np.convolve(v,np.ones(41)/41,'same')
        d=np.gradient(xy,axis=0);an=np.arctan2(d[:,1],d[:,0]);ok=v>.05;an=np.interp(np.arange(n),np.where(ok)[0],np.unwrap(an[ok])) if ok.any() else np.full(n,face if isinstance(face,(int,float)) else 0.);k=61;pad=np.pad(an,k,mode='edge');s.yaw=np.convolve(pad,np.ones(k)/k,'same')[k:-k]
    def _pos(s,t):
        P=s.P
        if t<=P[0][0]:
            if len(P)>1 and P[0][0]!=P[1][0] and getattr(s,'ext',True): a,b=P[0],P[1];k=(t-a[0])/(b[0]-a[0]);return [a[i]+(b[i]-a[i])*k for i in (1,2,3)] if P[0][0]>-90 and s.__dict__.get('runin',True) else list(a[1:])
            return list(P[0][1:])
        if t>=P[-1][0]: return list(P[-1][1:])
        for a,b in zip(P,P[1:]):
            if a[0]<=t<=b[0]: k=(t-a[0])/(b[0]-a[0]);return [a[i]+(b[i]-a[i])*k for i in (1,2,3)]
    def at(s,t):
        r=s.r;i=lambda a:float(np.interp(t,s.ts,a));k=max(1,int(.35/(s.ts[1]-s.ts[0])));p=[s._pos(t+u) for u in np.linspace(-.18,.18,9)];pos=V([sum(q[j] for q in p)/9 for j in range(3)]);v=i(s.v);w=ease(v/(.55*s.k));yaw=i(s.yaw)
        if s.face is not None:
            F=s.face if isinstance(s.face,(list,tuple)) else [(0,s.face)];f=F[0][1]
            for a,b in zip(F,F[1:]):
                if t>=a[0]: f=lerp(a[1],b[1],ease((t-a[0])/max(1e-3,b[0]-a[0])))
            if t>=F[-1][0]: f=F[-1][1]
            df=(f-yaw+PI)%(2*PI)-PI;yaw=yaw+df*(1-w)
        dst=i(s.dist);a=r.sample('idle',(s.idle_t+t)*FPS);b=r.sample('walk',(s.phase+dst/(r.stride*s.k))*r.L);pz=r.blend(a,b,w);r.place(pos,yaw);M=r.fk(pz)
        if s.ground or s.k!=1: s.feet(M,pos,yaw,w)
        for q in s.lk:
            t0,t1,tg=q[:3];ww=(q[3] if len(q)>3 else 1.)*ease((t-t0)/.5)*(1-ease((t-t1)/.5));tg=tg(t) if callable(tg) else tg;r.look(M,tg,ww)
        for f in s.layers: f(r,M,t)
        return pos,yaw,r.bake(M)
    def feet(s,M,pos,yaw,w):
        """stand each foot on the real floor or step below it; k shortens the stride for stairs"""
        r=s.r;base=pos.z;hx=M[B+'Hips'].translation.x;T_={}
        for sd in ('Left','Right'):
            f=M[B+sd+'Foot'].translation.copy();f.x=hx+(f.x-hx)*lerp(1,s.k,w);fw=r.W@f;m=r.W@(f+V((.05,0,0)));T_[sd]=fw+V((0,0,(s.ground(m.x,m.y)-base) if s.ground else 0))
        for sd,q in T_.items(): r.ik(M,sd+'UpLeg',sd+'Leg',sd+'Foot',r.W_i@q,V((1,0,.05)))
    def bake(s,n,pre=1):
        F={}
        for f in range(-pre,n+pre+1): F[f+1]=s.at(f/FPS)
        s.r.set_keys(F);s.frames=F;return s
# ------------------------------------------------ gestures (used as layers)
def win(t,a,b,i=.45,o=.45): return ease((t-a)/i)*(1-ease((t-b)/o))
def reach(side,target,a,b,i=.5,o=.5,pole=None,curl=.35,index=None,rot=None,relax=0.):
    """hand goes to a world point between times a and b"""
    def f(r,M,t):
        w=win(t,a,b,i,o)
        if w<=0: return
        tg=target(t) if callable(target) else target;sg=-1 if side=='Right' else 1;pl=pole or V((-.35,sg*.55,-.8));r.ik(M,side+'Arm',side+'ForeArm',side+'Hand',r.to_model(tg),pl,w,rot(r,M,t) if rot else None);r.curl(M,side,curl*w,.6*w,None if index is None else index*w)
    return f
def lean(a,b,ang,i=.6,o=.6,side=0.):
    def f(r,M,t):
        w=win(t,a,b,i,o)
        if w<=0: return
        for n in ('Spine','Spine1','Spine2'): r.turn(M,B+n,Q((0,1,0),ang*w/3));r.turn(M,B+n,Q((1,0,0),side*w/3))
    return f
def shrug(a,b,k=1.):
    """shoulders go up a good two inches, forearms open a little, head tips. a..b = held at the top"""
    def f(r,M,t):
        w=win(t,a,b,.30,.50);h=win(t,a+.05,b+.04,.34,.62)
        if w<=0 and h<=0: return
        for sd,sg in (('Left',1),('Right',-1)):
            u=.44*k*w*sg;r.turn(M,B+sd+'Shoulder',Q((1,0,0),u));r.turn(M,B+sd+'Arm',Q((1,0,0),-u+.10*k*w*sg))
            m=.22*k if sd=='Left' else .46*k                                             # the free hand says more than the one by the pistol
            r.turn(M,B+sd+'ForeArm',Q((0,1,0),-m*h));r.turn(M,B+sd+'ForeArm',Q((1,0,0),(.05 if sd=='Left' else .26)*k*h*sg))
            d=(M[B+sd+'Hand'].translation-M[B+sd+'ForeArm'].translation).normalized();r.turn(M,B+sd+'ForeArm',Q(d,-.55*k*h*sg));r.turn(M,B+sd+'Hand',Q(d,-.55*k*h*sg))
        for n,q in (('Neck',.045),('Head',.075)): r.turn(M,B+n,Q((1,0,0),q*k*w));r.turn(M,B+n,Q((0,1,0),-.035*k*w))
    return f
def fists(side='Right',amt=.55,thumb=.5): return lambda r,M,t:r.curl(M,side,amt,thumb)
def kneel(a,b,i=1.1,o=1.1,depth=.232):
    """down on the right knee, left foot planted"""
    def f(r,M,t):
        w=win(t,a,b,i,o)
        if w<=0: return
        lf=M[B+'LeftFoot'].translation.copy();rf=M[B+'RightFoot'].translation.copy();r.shift(M,B+'Hips',V((.02,0,-depth*w/1.)));lt=V((.20,.085,lf.z));rt=V((-.20,-.075,rf.z+.030));r.ik(M,'LeftUpLeg','LeftLeg','LeftFoot',lf.lerp(lt,w),V((1,.12,.1)));r.ik(M,'RightUpLeg','RightLeg','RightFoot',rf.lerp(rt,w),V((1,-.1,-1.2)));r.turn(M,B+'RightFoot',Q((0,1,0),.95*w))
        for n in ('Spine','Spine1','Spine2'): r.turn(M,B+n,Q((0,1,0),.42*w/3))
    return f

def fallen(r,M,t):
    """face down on the floor, head turned, one arm thrown forward"""
    h=M[B+'Hips'].translation.copy();r.turn(M,B+'Hips',Q((0,1,0),PI/2*.985));r.shift(M,B+'Hips',V((0,0,.118))-V((0,0,1))*h.z)
    r.turn(M,B+'Hips',Q((1,0,0),.10));r.turn(M,B+'Spine1',Q((0,0,1),.16));r.turn(M,B+'Spine',Q((0,1,0),.05));r.turn(M,B+'Neck',Q((0,1,0),-.22));r.turn(M,B+'Neck',Q((1,0,0),.55));r.turn(M,B+'Head',Q((1,0,0),.72));r.turn(M,B+'Head',Q((0,0,1),.22))
    hd=M[B+'Head'].translation;R_=Matrix(((0,1,0),(1,0,0),(0,0,-1)))
    r.ik(M,'RightArm','RightForeArm','RightHand',V((hd.x+.20,hd.y-.20,.026)),V((-.2,-1,.05)));r.ik(M,'LeftArm','LeftForeArm','LeftHand',V((hd.x-.22,hd.y+.30,.026)),V((-.6,1,.05)))
    r.ik(M,'LeftUpLeg','LeftLeg','LeftFoot',M[B+'LeftFoot'].translation*1.+V((.10,.10,-M[B+'LeftFoot'].translation.z+.05)),V((.3,1,.1)));r.ik(M,'RightUpLeg','RightLeg','RightFoot',M[B+'RightFoot'].translation+V((.01,-.03,-M[B+'RightFoot'].translation.z+.05)),V((.1,-.3,-1)))
    for sd in ('Left','Right'): r.turn(M,B+sd+'Foot',Q((0,1,0),.55));r.curl(M,sd,.30,.3)
def carry(rig,e,bone,W):
    """fix a prop to a bone. W is where it sits, in metres, when the body stands at rest at the origin facing +x"""
    pb=rig.arm.data.bones[B+bone];M_=Matrix.Scale(rig.H,4)@pb.matrix_local@Matrix.Translation((0,pb.length,0));e.parent=rig.arm;e.parent_type='BONE';e.parent_bone=B+bone;e.matrix_parent_inverse=M_.inverted();e.matrix_basis=W;return e
def frame(o,x,z):
    """matrix with local +y along x-direction argument (barrel, blade) and +z towards z"""
    y=V(x).normalized();z=V(z);z=(z-y*z.dot(y)).normalized();return Matrix.Translation(V(o))@Matrix((y.cross(z),y,z)).transposed().to_4x4()
def pistol(length=.319):
    """the user's own pistol. empty at the grip, barrel along +y, sights towards +z"""
    g=glb(f'{AS}/chars/gun.glb','gunsrc');ms=[o for o in g.children_recursive if o.type=='MESH'];P=[o.matrix_world@V(c) for o in ms for c in o.bound_box];lo=V([min(p[i] for p in P) for i in range(3)]);hi=V([max(p[i] for p in P) for i in range(3)]);c=(lo+hi)/2;k=length/(hi.y-lo.y);grip=c+V((0,-17.6,-5.4))*((hi.y-lo.y)/55.555)
    e=link(bpy.data.objects.new('pistol',None));e.rotation_mode='QUATERNION';W=Matrix.Scale(k,4)@Matrix.Translation(-grip)
    for o in ms: m=o.matrix_world.copy();o.parent=e;o.matrix_parent_inverse=Matrix();o.matrix_basis=W@m
    return e
def sword(rig):
    """lacquered sheath with the scanned hilt, worn on the left hip"""
    e=link(bpy.data.objects.new('sword',None));ph('antique_katana_01',(0,0,0),0,1.0,rot=(-PI/2,0,0),parent=e);l=solid('lacquer',(.012,.010,.010),.16,0,.2,0,6,coat=.6);tube([(0,.29,.0),(0,.55,.006),(0,.80,.022),(0,1.03,.05)],.019,l,.1,e,5);lathe([(.021,0),(.023,.01),(.021,.03)],M('brass_old'),(0,.275,0),(-PI/2,0,0),16,e);lathe([(.021,0),(.021,.03),(.012,.045)],M('brass_old'),(0,1.0,.045),(-PI/2-.12,0,0),16,e);ring((0,.42,0),.027,.004,solid('cord',(.10,.02,.015),.9),(PI/2,0,0),e,16)
    return carry(rig,e,'Hips',frame((.30,.215,1.06),(-.92,.06,-.36),(-.36,0,.92)))
def handrot(r,M,side,f,a):
    """rotation that points the fingers along f with the index side towards a (model space)"""
    h=M[B+side+'Hand'];w=h.translation;m=M[f'{B}{side}HandMiddle1'].translation;i=M[f'{B}{side}HandIndex1'].translation;p=M[f'{B}{side}HandPinky1'].translation;f0=(m-w).normalized();a0=(i-p);a0=(a0-f0*a0.dot(f0)).normalized();f=V(f).normalized();a=V(a);a=(a-f*a.dot(f)).normalized();A0=Matrix((f0,a0,f0.cross(a0))).transposed();A1=Matrix((f,a,f.cross(a))).transposed();return A1@A0.transposed()@h.to_3x3()
HOL=((.03,-.205,.97),(.16,-.05,-.98),(.98,0,.16))
def armed(rig,g): return carry(rig,g,'Hips',frame(*HOL))
# ------------------------------------------------ real grips: the hand is set around the object, then every finger closes until it touches
FN=('Index','Middle','Ring','Pinky')
def _hand(M,side):
    h=M[B+side+'Hand'].translation;m=M[f'{B}{side}HandMiddle1'].translation;i=M[f'{B}{side}HandIndex1'].translation;p=M[f'{B}{side}HandPinky1'].translation;f=(m-h).normalized();a=i-p;a=(a-f*a.dot(f)).normalized();n=a.cross(f) if side=='Right' else f.cross(a);return h,(m-h).length,f,a,n
def grip(side,target,fdir,adir,r,a=-9,b=99,i=.5,o=.5,kind='rod',along=0.,palm=.013,th=.0085,pole=None,close=.35,idx=None,thumb=None,slide=0.,tset=None,rs=None,loc=False):
    """hold something round. target(t): its middle; fdir/adir(t): where the fingers point and where the index side faces (world);
    r: its radius; along: how far past the finger roots it sits; the closed pose is solved once by contact and reused"""
    S={};fz=lambda x,t:V(x(t) if callable(x) else x);sg=-1 if side=='Right' else 1
    def f(rg,M,t):
        w=win(t,a,b,i,o)
        if w<=0: return
        H=rg.H;RI=rg.wrot.transposed();cd=(M[B+'Spine2'].translation-rg.rest[B+'Spine2'].translation) if loc else None;tg=fz(target,t)/H+V((cd.x,cd.y,cd.z))*.9 if loc else rg.to_model(fz(target,t));F=(fz(fdir,t) if loc else RI@fz(fdir,t)).normalized();A=fz(adir,t) if loc else RI@fz(adir,t);A=(A-F*A.dot(F)).normalized();N=A.cross(F) if side=='Right' else F.cross(A)
        for fg in FN+('Thumb',):                                                       # straighten the walk's half-closed fingers first
            for k in (1,2,3,4):
                n=f'{B}{side}Hand{fg}{k}'
                if n in M:
                    q=rg.par[n];l=M[q].inverted()@M[n];x=rg.rel[n];M[n]=M[q]@(Matrix.Translation(l.translation.lerp(x.translation,w))@l.to_quaternion().slerp(x.to_quaternion(),w).to_matrix().to_4x4())
        _,Lm,_,_,_=_hand(M,side);wr=tg-F*(Lm+along/H)-N*((r+palm)/H)-A*(slide/H);pl=(RI@V(pole)) if pole else V((-.35,sg*.55,-.8))
        h0,_,f0,a0,_=_hand(M,side);R0=Matrix((f0,a0,f0.cross(a0))).transposed();R1=Matrix((F,A,F.cross(A))).transposed();rot=R1@R0.transposed()@M[B+side+'Hand'].to_3x3()
        rg.ik(M,side+'Arm',side+'ForeArm',side+'Hand',wr,pl,w,rot)
        if 'c' not in S:
            K={n:m.copy() for n,m in M.items()}
            if w<.999: rg.ik(K,side+'Arm',side+'ForeArm',side+'Hand',wr,pl,1.,rot);d=wr-K[B+side+'Hand'].translation;[K.__setitem__(n,Matrix.Translation(d)@K[n]) for n in rg.kids(B+side+'Hand')]
            S.update(solve(rg,K,side,tg,A,N,F,r/H,th/H,kind,idx,thumb,tset,rs))
            for n in rg.kids(B+side+'Hand'): pass
        g=ease((w-close)/(1-close));ax=_hand(M,side)[3]*(1 if side=='Right' else -1)
        for n,an in S['c']: rg.turn(M,n,Q(ax,an*g+(1-g)*w*.22))
        hw=M[B+side+'Hand'].to_3x3().normalized()
        for n,v,an in S['t']: rg.turn(M,n,Q(hw@v,an*g))
    f.S=S;return f
def solve(rg,M,side,c,A,N,F,r,th,kind,idx,thumb,tset,rs=None):
    ax=A*(1 if side=='Right' else -1);C=[];T_=[]
    def dist(p,q):
        """closest approach of a finger piece to the thing"""
        best=9
        for u in (0.,.25,.5,.75,1.):
            x=p.lerp(q,u)-c
            if kind=='rod': x=x-A*x.dot(A)
            best=min(best,x.length)
        return best
    P=lambda n:M[n].translation.copy()
    for fg in FN:
        J=[f'{B}{side}Hand{fg}{k}' for k in (1,2,3,4)];rr=r*(rs or {}).get(fg,1.)
        if fg=='Index' and idx is not None:
            for n,an in zip(J,idx): rg.turn(M,n,Q(ax,an));C.append((n,an))
            continue
        if kind=='ball':
            tot=0
            while tot<1.3 and min(dist(P(J[k]),P(J[k+1])) for k in range(1,3))>rr+th:
                tot+=.03
                for n,k in zip(J,(.75,1.,.7)): rg.turn(M,n,Q(ax,.03*k))
            C+=[(n,tot*k) for n,k in zip(J,(.75,1.,.7))];lim_=getattr(solve,'last',None) if fg!='Index' else None
            if lim_ is not None and tot>lim_+.12: [rg.turn(M,n,Q(ax,-(tot-lim_-.12)*k)) for n,k in zip(J,(.75,1.,.7))];C[-3:]=[(n,(lim_+.12)*k) for n,k in zip(J,(.75,1.,.7))];tot=lim_+.12
            solve.last=tot
        else:
            for k,mx in ((0,1.35),(1,1.75),(2,1.25)):
                an=0.
                while an<mx and dist(P(J[k]).lerp(P(J[k+1]),.35),P(J[k+1]))>rr+th: rg.turn(M,J[k],Q(ax,.03));an+=.03
                C.append((J[k],an))
    J=[f'{B}{side}HandThumb{k}' for k in (1,2,3,4)];tn,ta,tf=tset or ((.75,.75,.1) if kind=='ball' else (1.0,.35,.35));q=(r+th*1.2);goal=c+N*(q*tn)+A*(q*ta)+F*(q*tf)
    if thumb: goal=c+N*(thumb[0]/rg.H)+A*(thumb[1]/rg.H)+F*(thumb[2]/rg.H)
    hw=M[B+side+'Hand'].to_3x3().normalized().transposed();lim=[.75,.75,.95];use=[0.,0.,0.]
    for _ in range(14):
        for k in (2,1,0):
            p=P(J[k]);e=P(J[3])-p;g=goal-p;v=e.cross(g)
            if v.length<1e-9: continue
            an=min(e.angle(g),.12,lim[k]-use[k])
            if an<=.002: continue
            v.normalize();rg.turn(M,J[k],Q(v,an));use[k]+=an;T_.append((J[k],hw@v,an))
    return dict(c=C,t=T_,miss=(P(J[3])-goal).length*rg.H)

def gun_pose(h,Lm,f,a,n,tilt=.30,fwd=-.020,up=-.002,side=.021):
    """where the pistol sits in a closed right hand: everything in world metres, from the hand's own directions"""
    d=f*math.cos(tilt)+a*math.sin(tilt);u=a*math.cos(tilt)-f*math.sin(tilt);return frame(h+f*(Lm+fwd)+a*up+n*side,d,u)
def hand_world(rg,p,side='Right'):
    """hand frame in world metres from a baked pose dict and the rig's current place()"""
    M=rg.fk(p);h,Lm,f,a,n=_hand(M,side);return rg.W@h,Lm*rg.H,rg.wrot@f,rg.wrot@a,rg.wrot@n

GUN=dict(r=.018,kind='rod',along=-.010,palm=.008,idx=(-.04,.22,.62),thumb=(.014,.045,.050),rs=dict(Ring=.55,Pinky=.35))
def palm(side,target,N,up=(0,0,1),a=-9,b=99,i=.4,o=.4,pole=None,loc=False,curl=.10,off=.026):
    """flat hand against a surface. N: direction from the palm into the surface"""
    f0_=lambda x,t:V(x(t) if callable(x) else x);sg=-1 if side=='Right' else 1
    def f(rg,M,t):
        w=win(t,a,b,i,o)
        if w<=0: return
        RI=rg.wrot.transposed();tg=f0_(target,t)/rg.H if loc else rg.to_model(f0_(target,t));n=f0_(N,t) if loc else RI@f0_(N,t);n=n.normalized();F=f0_(up,t) if loc else RI@f0_(up,t);F=(F-n*F.dot(n)).normalized();A=F.cross(n) if side=='Right' else n.cross(F)
        _,Lm,_,_,_=_hand(M,side);wr=tg-F*(Lm*.70)-n*(off/rg.H);h0,_,f0,a0,_=_hand(M,side);R0=Matrix((f0,a0,f0.cross(a0))).transposed();R1=Matrix((F,A,F.cross(A))).transposed()
        q0,q1,q2=[M[B+side+x].translation for x in ('Arm','ForeArm','Hand')];LA=(q1-q0).length+(q2-q1).length;w0=w;w*=1-ease(((wr-q0).length/LA-.985)/.22);rg.contacts=getattr(rg,'contacts',[]);rg.contacts.append((round(t,2),side,round(w0,2),round(w,2),round(((wr-q0).length-LA)*rg.H,3)))
        if w<=.002: return
        rg.ik(M,side+'Arm',side+'ForeArm',side+'Hand',wr,V((-.35,sg*.55,-.8)) if pole is None else V(pole),w,R1@R0.transposed()@M[B+side+'Hand'].to_3x3());rg.curl(M,side,curl*w,.05*w)
    return f
def leaf(h,ang0,u,z,off=0.):
    """point on a swinging door: h hinge (x,y), u metres along the leaf, off in front of its number side"""
    return lambda a:V((h[0]+math.cos(ang0+a)*u+math.sin(ang0+a)*off,h[1]+math.sin(ang0+a)*u-math.cos(ang0+a)*off,z))
def aim(pitch=0.,yaw=0.):
    """finger and index directions that point the barrel; pitch down is negative, body frame"""
    d=V((math.cos(yaw)*math.cos(pitch),math.sin(yaw)*math.cos(pitch),math.sin(pitch)));u=V((-math.cos(yaw)*math.sin(pitch),-math.sin(yaw)*math.sin(pitch),math.cos(pitch)));return d*math.cos(.30)-u*math.sin(.30),d*math.sin(.30)+u*math.cos(.30)
READY=(.33,-.17,1.16);LEVEL=(.50,-.09,1.36)
def armpose(P,a=-9,b=99,i=.6,o=.6):
    """right arm holding the pistol. P: [(t,(x,y,z) in front of the body,pitch,yaw)]"""
    def at(t):
        A=Z=P[0]
        for p,q in zip(P,P[1:]):
            if t>=p[0]: A,Z=p,q
        if t>=P[-1][0]: A=Z=P[-1]
        k=ease((t-A[0])/(Z[0]-A[0])) if Z[0]>A[0] else 0;return V(A[1]).lerp(V(Z[1]),k),lerp(A[2],Z[2],k),lerp(A[3] if len(A)>3 else 0,Z[3] if len(Z)>3 else 0,k)
    return grip('Right',lambda t:at(t)[0],lambda t:aim(*at(t)[1:])[0],lambda t:aim(*at(t)[1:])[1],a=a,b=b,i=i,o=o,loc=True,**GUN)
def gunkeys(gun,A,w):
    """pistol follows the holster (w=0) or the closed hand (w=1), frame by frame"""
    r=A.r;gun.parent=None;gun.matrix_parent_inverse=Matrix();gun.rotation_mode='QUATERNION';pq=None
    for f in sorted(A.frames):
        t=(f-1)/FPS;pos,yaw,p=A.frames[f];r.place(pos,yaw);M=r.fk(p);hip=r.W@M[B+'Hips']@r.rest[B+'Hips'].inverted()@Matrix.Scale(1/r.H,4)@frame(*HOL);hol=Matrix.Translation(hip.translation)@hip.to_quaternion().to_matrix().to_4x4();h,Lm,F,a,n=_hand(M,'Right');hp=gun_pose(r.W@h,Lm*r.H,r.wrot@F,r.wrot@a,r.wrot@n);m=hol.lerp(hp,w(t) if callable(w) else w)
        l,q,_=m.decompose();q=q if pq is None or pq.dot(q)>=0 else -q;pq=q;gun.location=l;gun.rotation_quaternion=q;gun.scale=(1,1,1);gun.keyframe_insert('location',frame=f);gun.keyframe_insert('rotation_quaternion',frame=f)
