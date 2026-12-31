"""Real human motion for the characters. Picks the best chain of recorded steps, stops, turns and weight shifts for a path (over 69,000 recorded frames,
from the CMU motion capture database), joins them softly, and keeps every planted foot exactly where it landed."""
from rig import *
import hashlib
from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d as mxf
from scipy.spatial.transform import Rotation as Ro
DB={}
def db():
    if not DB:
        z=np.load(ROOT+'/mocap.npz',allow_pickle=False)
        for k in z.files: DB[k]=z[k]
        DB['q']=DB['q'].astype(np.float32);DB['nd']=DB['nd'].astype(np.float32);DB['clips']=[str(c) for c in DB['clips']];DB['names']=[str(c) for c in DB['names']]
        nm=np.array(DB['clips'])[DB['cid']];DB['clip']=nm;DB['talk']=np.isin(nm,('18_08','19_08','139_25'));DB['careful']=np.isin(nm,('91_18','77_28','77_04','139_01','139_03','139_04','139_26','139_27','91_10','91_27'))
        DB['odd']=np.isin(nm,('86_09',))
    return DB
def chain(vx,vy,om,vz,talk,careful,quiet,seed=0,jump=1.6,who=None,block=84,off=None):
    """Viterbi search: the cheapest path through all recorded frames that follows the wanted speed and turning"""
    d=db();LV=d['lv'];n=len(LV);T_=len(vx);nb=d['nb'];nd=d['nd'];pj=np.maximum(nb-1,0);J=jump+16*nd;J[(nb==0)|d['last'][pj]]=1e6;J=J.astype(np.float32);cont=np.r_[0,np.arange(n-1)];cc=np.r_[1e6,np.where(d['last'][:-1],1e6,0)].astype(np.float32)
    st=np.clip((d['side']-.43)/.07,0,3)**2*.35+d['odd']*.25;rng=np.random.default_rng(seed);st=st+rng.random(int(d['cid'].max())+1)[d['cid']]*.05;stair=d['tag']==2;BP=np.zeros((T_,n),np.int8);D_=None
    ot=.55;pen=np.zeros((1,n),np.float32);NB=1
    if who is not None:                                            # one walker, long unbroken passages, and no step used twice
        J=J+4.5;st=st+np.where(np.any([np.char.startswith(d['clip'],w) for w in who if w[0]!='!'],0),0,1.1)*np.where(d['tag']==0,1,0);st=st+sum([np.char.startswith(d['clip'],w[1:])*3. for w in who if w[0]=='!'],np.zeros(n));ot=.85;NB=T_//block+1;pen=np.zeros((NB,n),np.float32)
    if off is not None: C_=d['C'].astype(bool);pv=np.r_[C_[:1],C_[:-1]];ON=((C_&~pv).any(1)).astype(np.float32);AV=np.array([max(0.,1-abs(off-t).min()/5.5) for t in range(T_)])*7.      # a foot should not land together with the other person's
    for turn in range(1 if who is None else 4):
        D_=None
        for t in range(T_):
            c=((LV[:,0]-vx[t])/.13)**2+((LV[:,1]-vy[t])/.13)**2+((LV[:,3]-om[t])/ot)**2+st
            if who is not None and vx[t]>.4: c=c+pen[t//block]
            c=c+((LV[:,2]-vz[t])/.06)**2+(np.where(stair,0,2.5) if vz[t]>.05 else np.where(stair,.8,0))+np.where(d['tag']==3,6,0);c=np.minimum(c,40)
            if off is not None and AV[t]>0 and vx[t]>.3: c=c+ON*AV[t]
            if t==0: c=c+rng.random(n//7+1)[np.arange(n)//7]*9.
            if talk[t]: c=c+np.where(d['talk'],0,.25)
            else: c=c+np.where(d['talk'],.22,0)
            if careful[t]: c=c+np.where(d['careful'],0,.18)
            if D_ is None: D_=c.astype(np.float32);continue
            a=D_[cont]+cc;q=D_[pj]+J;k=q.argmin(1);b=q[np.arange(n),k];w=b<a;BP[t]=np.where(w,k+1,0);D_=(np.where(w,b,a)+c).astype(np.float32);D_-=D_.min()
        i=int(D_.argmin());o=[i]
        for t in range(T_-1,0,-1): k=BP[t,i];i=i-1 if k==0 else int(pj[i,k-1]);o.append(i)
        o=np.array(o[::-1])
        if who is not None:                                        # frames already used in one stretch become expensive in every other
            use=np.zeros((NB,n),np.float32)
            for t in range(T_):
                if vx[t]>.4: use[t//block,max(0,o[t]-5):o[t]+6]=1
            pen=pen*.6+np.array([np.clip(use[:b].sum(0),0,1) for b in range(NB)],np.float32)*2.2
    return o
def onsets(ix):
    """frames where a foot lands while walking"""
    C=db()['C'][ix];v=np.hypot(db()['lv'][ix][:,0],db()['lv'][ix][:,1])>.35;return tuple(int(i) for sd in (0,1) for i in range(1,len(ix)) if C[i,sd] and not C[i-1,sd] and v[i])
def spans(c,mn=3,gap=2):
    c=c.copy();n=len(c);i=0;S=[]
    while i<n:
        if c[i]:
            j=i
            while j<n and c[j]: j+=1
            if S and i-S[-1][1]<=gap: S[-1][1]=j
            else: S.append([i,j])
            i=j
        i+=1
    return [s for s in S if s[1]-s[0]>=mn]
class Mover:
    """same job as Actor, with recorded motion. path: [(t,x,y[,z])]; face: angle or [(t,angle)] used while standing; talk/careful: [(t0,t1)]"""
    PAD=14
    def __init__(s,rig,path,face=None,look=None,ground=None,layers=(),talk=(),careful=(),seed=0,smooth=.32,still=False,hips=None,walker=None,**_):
        s.walker=walker
        s.r=rig;s.P=[(*p,0.)[:4] if len(p)==3 else p for p in path];s.face=face;s.lk=look or [];s.ground=ground;s.layers=layers;s.talk=talk;s.careful=careful;s.seed=seed;s.sm=smooth;s.hipsfn=hips
    def want(s,n):
        P=s.P;t=(np.arange(-s.PAD,n+s.PAD))/FPS;tp=[p[0] for p in P];X=np.stack([np.interp(t,tp,[p[i] for p in P]) for i in (1,2,3)],1)
        if len(P)>1:                                             # run-in and run-out keep the first and last speed
            a,b=P[0],P[1]
            if b[0]>a[0] and getattr(s,'runin',True): v=(np.array(b[1:])-np.array(a[1:]))/(b[0]-a[0]);m=t<a[0];X[m]=np.array(a[1:])+v*(t[m]-a[0])[:,None]
        X=gf(X,s.sm*FPS,axis=0,mode='nearest');V_=np.gradient(X,axis=0)*FPS;sp=np.hypot(V_[:,0],V_[:,1]);tan=np.arctan2(V_[:,1],V_[:,0]);mv=sp>.22;yaw=np.full(len(t),np.nan);yaw[mv]=np.unwrap(tan[mv])
        if s.face is not None:
            F=s.face if isinstance(s.face,(list,tuple)) else [(-99,s.face)];fa=np.interp(t,[f[0] for f in F],[f[1] for f in F])
            i=np.where(~mv)[0]
            for k in i: yaw[k]=fa[k]
        ok=~np.isnan(yaw);yaw=np.interp(np.arange(len(t)),np.where(ok)[0],np.unwrap(yaw[ok])) if ok.any() else np.zeros(len(t));yaw=gf(yaw,.30*FPS,mode='nearest');return t,X,yaw
    def solve(s,n):
        d=db();t,X,yaw=s.want(n);r=s.r;hh=r.rest[B+'Hips'].translation.z*r.H;ins=lambda R:np.array([any(a<=u<=b for a,b in R) for u in t])
        key=hashlib.md5(repr((np.round(X,3).tolist(),np.round(yaw,3).tolist(),list(map(tuple,s.talk)),list(map(tuple,s.careful)),s.seed,getattr(s,'avoid',()),round(hh,3),len(d['cid']),7)+((s.walker,8 if len(getattr(s,'avoid',()))>3 else 5) if s.walker else ())).encode()).hexdigest()[:16];f=f'{ROOT}/moves/{key}.npy'
        if os.path.exists(f): ix=np.load(f)
        else:
            V_=np.gradient(X,axis=0)*FPS/hh;c,q=np.cos(yaw),np.sin(yaw);A=(V_[:,0]*c+V_[:,1]*q,-V_[:,0]*q+V_[:,1]*c,np.gradient(yaw)*FPS,V_[:,2],ins(s.talk),ins(s.careful),None);av=np.array(getattr(s,'avoid',()));best=-1
            for i in range(1 if len(av)<4 or s.walker else 5):
                x=chain(*A,s.seed+101*i,who=s.walker,off=av if s.walker and len(av)>3 else None);o=np.array(onsets(x));sc=float(np.mean([min(abs(av-k).min(),6) for k in o])) if len(o) and len(av)>=4 else 0.
                if sc>best: best,ix=sc,x
            s.offstep=best;os.makedirs(ROOT+'/moves',exist_ok=True);np.save(f,ix)
        USED.add(key+'.npy');return t,X,yaw,ix,hh
    def bake(s,n,pre=1):
        d=db();r=s.r;t,X,yaw,ix,hh=s.solve(n);T_=len(ix);lv=d['lv'][ix];q=d['q'][ix].astype(np.float64).copy();hp=d['hip'][ix].astype(np.float64).copy();NM=d['names']
        # soft joins
        cut=[k for k in range(1,T_) if ix[k]!=ix[k-1]+1];W_=10
        for k in cut:
            a=min(ix[k-1]+1,len(d['cid'])-1);a=a if d['cid'][a]==d['cid'][ix[k-1]] else ix[k-1];m=min(W_,T_-k);u=1-np.array([ease((i+1)/W_) for i in range(m)]);off=(Ro.from_quat(d['q'][a])*Ro.from_quat(d['q'][ix[k]]).inv()).as_rotvec();dh=d['hip'][a]-d['hip'][ix[k]]
            for i in range(m): q[k+i]=(Ro.from_rotvec(off*u[i])*Ro.from_quat(q[k+i])).as_quat()
            hp[k:k+m]+=dh*u[:,None]
        s.cuts=len(cut);s.ix=ix
        # travel: recorded rhythm, wanted route
        om=gf(lv[:,3],1.);yw=np.cumsum(om)/FPS;yw=yw+gf(yaw-yw,.35*FPS,mode='nearest');c,sn=np.cos(yw),np.sin(yw);v=np.stack([lv[:,0]*c-lv[:,1]*sn,lv[:,0]*sn+lv[:,1]*c],1)*hh;v=gf(v,1.,axis=0);xy=np.cumsum(v,0)/FPS;xy=xy+gf(X[:,:2]-xy,.45*FPS,axis=0,mode='nearest');z=X[:,2];s.warp=np.abs(np.gradient(X[:,:2]-xy,axis=0)).max()*FPS
        # rest-pose correction per joint
        rest={n_:r.rest[B+n_].to_3x3() for n_ in NM};pos0={n_:r.rest[B+n_].translation for n_ in NM};KD=dict(LeftShoulder='LeftArm',LeftArm='LeftForeArm',LeftForeArm='LeftHand',LeftUpLeg='LeftLeg',LeftLeg='LeftFoot');KD.update({k.replace('Left','Right'):v_.replace('Left','Right') for k,v_ in list(KD.items())});cor={}
        idle=r.sample('idle',10.);fk0={n_:(Matrix() if 'Hand' in n_ else Matrix.Translation(idle[n_][0]*0)@idle[n_][1].to_matrix().to_4x4()) for n_ in r.names};Rs=Ro.from_quat(q.reshape(-1,4)).as_matrix().reshape(T_,-1,3,3);par={n_:r.par[B+n_] for n_ in NM};FR=[]
        tds={}
        for k in range(T_):
            ci=int(d['cid'][ix[k]])
            if ci not in tds:
                C_={}
                for j,n_ in enumerate(NM):
                    if n_ in KD:
                        a=(pos0[KD[n_]]-pos0[n_]).normalized();b=V(d['td'][ci][j].tolist());Q0=a.rotation_difference(b).to_matrix()
                        if 'Shoulder' in n_ or 'UpLeg' in n_ or n_.endswith('Leg'): Q0=Q().slerp(a.rotation_difference(b),1. if 'Shoulder' not in n_ else 0.).to_matrix()
                        C_[n_]=Q0@rest[n_]
                    else: C_[n_]=rest[n_]
                tds[ci]=C_
            C_=tds[ci];M={}
            for n_ in r.names:
                b=n_[len(B):]
                if b in C_:
                    j=NM.index(b);R_=Matrix(Rs[k,j].tolist())@C_[b]
                    if b.endswith('Hand'):                                       # the recordings have no real wrist data, so the hand follows its forearm
                        f_=M[B+b.replace('Hand','ForeArm')].to_3x3()@(rest[b.replace('Hand','ForeArm')].inverted()@rest[b]);R_=R_.to_quaternion().slerp(f_.to_quaternion(),.88).to_matrix()
                    if b=='Hips': p=V((hp[k]*pos0['Hips'].z).tolist())
                    else: P_=par[b];p=M[P_]@(r.rest[P_].inverted()@r.rest[n_].translation)
                    m=R_.to_4x4();m.translation=p;M[n_]=m
                else: M[n_]=M[r.par[n_]]@r.rel[n_]@fk0[n_]
            [relaxed(r,M,sd) for sd in ('Left','Right')];FR.append(M)
        # planted feet
        H=r.H;ank=r.rest[B+'LeftFoot'].translation.z;C=d['C'][ix];Wm=[Matrix.Translation((xy[k,0],xy[k,1],z[k]))@Matrix.Rotation(yw[k],4,'Z')@Matrix.Scale(H,4) for k in range(T_)];TG={}
        gr=s.ground or (lambda x,y:0.)
        for i,sd in enumerate(('Left','Right')):
            p=np.array([(Wm[k]@FR[k][B+sd+'Foot'].translation)[:] for k in range(T_)]);S=spans(C[:,i]);off=np.full((T_,3),np.nan);s.S=getattr(s,'S',{});s.S[sd]=S
            for a,b in S:
                an=np.median(p[a:b],0);hd=np.median(yw[a:b]);mid=an[:2]+np.array([math.cos(hd),math.sin(hd)])*.05;g=gr(*mid)
                if s.ground and getattr(s.ground,'snap',None): an[:2]+=s.ground.snap(mid[0],mid[1])
                off[a:b,:2]=an[:2]-p[a:b,:2];off[a:b,2]=g+ank*H-np.percentile(p[a:b,2],25)
            if not S: off[:]=0
            for c_ in range(3):
                ok=~np.isnan(off[:,c_]);kk=np.where(ok)[0];y=off[:,c_].copy()
                for u,w in zip(kk,kk[1:]):
                    if w-u>1:
                        for m in range(u+1,w): e=ease((m-u)/(w-u));y[m]=off[u,c_]*(1-e)+off[w,c_]*e
                y[:kk[0]]=off[kk[0],c_];y[kk[-1]+1:]=off[kk[-1],c_];off[:,c_]=y
            tg=p+off
            for k in range(T_):
                q_=tg[k];yk=yw[k];fl=gr(q_[0]+math.cos(yk)*.05,q_[1]+math.sin(yk)*.05)+ank*H*.92
                if q_[2]<fl: q_[2]=fl
            TG[sd]=tg
        # hips sink when a leg would be too short
        LL=((pos0['LeftLeg']-pos0['LeftUpLeg']).length+(pos0['LeftFoot']-pos0['LeftLeg']).length)*H*.993;dr=np.zeros(T_)
        for sd in TG:
            hj=np.array([(Wm[k]@FR[k][B+sd+'UpLeg'].translation)[:] for k in range(T_)]);dx=np.hypot(*(TG[sd]-hj)[:,:2].T);lim=TG[sd][:,2]+np.sqrt(np.maximum(LL**2-dx**2,.04));dr=np.maximum(dr,hj[:,2]-lim)
        dr=gf(mxf(dr,7),2.2,mode='nearest');s.drop=dr.max();F={};s.err=0
        for k in range(s.PAD-pre,s.PAD+n+pre+1):
            tt=t[k];M=FR[k];r.W=Wm[k];r.W_i=Wm[k].inverted();r.wrot=Matrix.Rotation(yw[k],3,'Z');r.shift(M,B+'Hips',V((0,0,-dr[k]/H)))
            for sd in ('Left','Right'):
                kn=(M[B+sd+'Leg'].translation-(M[B+sd+'UpLeg'].translation+M[B+sd+'Foot'].translation)/2);pl=kn if kn.length>.02 else V((1,0,.05));r.ik(M,sd+'UpLeg',sd+'Leg',sd+'Foot',r.W_i@V(TG[sd][k].tolist()),pl+V((.15,0,0)))
            for q_ in s.lk:
                t0,t1,tg=q_[:3];ww=(q_[3] if len(q_)>3 else 1.)*ease((tt-t0)/.55)*(1-ease((tt-t1)/.6))
                if ww>0: gaze(r,M,tg(tt) if callable(tg) else tg,ww)
            for f in s.layers: f(r,M,tt)
            if level(r,M): s.eased=getattr(s,'eased',[])+[k-s.PAD+1]
            F[k-s.PAD+1]=(V((xy[k,0],xy[k,1],z[k])),float(yw[k]),r.bake(M))
        r.set_keys(F);s.frames=F;return s
USED=set()
NOD=[None]
def level(r,M):
    """a neck only bends so far: past the scene's nod limit and past 8 degrees sideways the rest is taken out. below that nothing changes"""
    ax=lambda:M[B+'Head'].to_3x3().normalized()@r.rest[B+'Head'].to_3x3().normalized().inverted();done=False
    if NOD[0] is not None:
        f=ax()@V((1,0,0));p=math.asin(max(-1,min(1,f.z)));L_=math.radians(NOD[0])
        if p<L_:
            done=True;e=(L_+(p-L_)*.22)-p;sd=Matrix.Rotation(math.atan2(f.y,f.x),3,'Z')@V((0,-1,0))
            for n,k in (('Neck',.45),('Head',.55)): r.turn(M,B+n,Q(sd,e*k))
    R_=ax();f=R_@V((1,0,0));a=math.asin(max(-1,min(1,(R_@V((0,1,0))).z)));L_=math.radians(8)
    if abs(a)>L_:
        done=True;e=(math.copysign(L_+(abs(a)-L_)*.12,a)-a)/max(.5,math.cos(math.asin(max(-1,min(1,f.z)))))
        for n,k in (('Neck',.45),('Head',.55)): r.turn(M,B+n,Q(f,e*k))
    return done
def girth(r):
    """half width of the body with clothes at hand height, read from the mesh standing with its arms out"""
    if not hasattr(r,'_g'):
        me=r.mesh[0].data;c=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',c);c=c.reshape(-1,3);r._g=[float(np.percentile(np.abs(c[(c[:,2]>z-.012)&(c[:,2]<z+.012)][:,1]),97)) if ((c[:,2]>z-.012)&(c[:,2]<z+.012)).any() else .1 for z in np.arange(.36,.64,.02)];lo=min(r._g[:6]);r._g=[min(x,lo+.012) for x in r._g]                                   # higher up the arms themselves are in the way of the measurement
    return r._g
def relaxed(r,M,side,k=1.):
    """arms hang beside the clothes, thumbs forward, fingers easy: each a little more bent than the one before"""
    sg=-1 if side=='Right' else 1;A,F_,H_=B+side+'Arm',B+side+'ForeArm',B+side+'Hand';d=(M[H_].translation-M[F_].translation).normalized();w=ease((-d.z-.40)/.35)
    if w>0:
        h=M[H_].translation;tip=h+d*.07;g=float(np.interp(tip.z,np.arange(.36,.64,.02),girth(r)))+.016;x=abs(tip.x-M[B+'Hips'].translation.x);need=(g-sg*tip.y)*(1-ease((x-.09)/.08))
        if need>0: L=max(.2,(M[A].translation-tip).length);r.turn(M,A,Q((1,0,0),sg*min(.40,need/L)*w))
        d=(M[H_].translation-M[F_].translation).normalized();i=M[f'{B}{side}HandIndex1'].translation-M[f'{B}{side}HandPinky1'].translation;i=(i-d*i.dot(d)).normalized();t=V((1,-.25*sg,0));t=(t-d*t.dot(d)).normalized();an=math.atan2(d.dot(i.cross(t)),i.dot(t));an=max(-1.7,min(1.7,an))*w*.92
        r.turn(M,F_,Q(d,an*.55));r.turn(M,H_,Q(d,an*.45))
    for f,a in (('Index',.20),('Middle',.30),('Ring',.38),('Pinky',.44)):
        for j,q in ((1,.9),(2,1.35),(3,.8)):
            n=f'{B}{side}Hand{f}{j}'
            if n in M: r.turn(M,n,Q(r.palm_axis(M,side),a*q*k))
    n=f'{B}{side}HandThumb1'
    if n in M: r.turn(M,n,Q(r.palm_axis(M,side),.16*k))
def gaze(r,M,target,w=1.,mx=1.15):
    """turns the head from wherever the recording has it towards a point, chest a little, eyes level"""
    t=r.to_model(target);h=M[B+'Head'].translation+V((0,0,.05));d=(t-h).normalized();f=(M[B+'Head'].to_3x3()@r.rest[B+'Head'].to_3x3().inverted())@V((1,0,0));y0=math.atan2(f.y,f.x);p0=math.asin(max(-1,min(1,f.z)));y1=max(-mx,min(mx,math.atan2(d.y,d.x)));p1=max(-.8,min(.6,math.asin(max(-1,min(1,d.z)))));w*=.90;dy=(y1-y0)*w;dp=(p1-p0)*w
    for n,k in (('Spine2',.20),('Neck',.35),('Head',.45)): r.turn(M,B+n,Q((0,0,1),dy*k))
    sd=Matrix.Rotation(y0+dy,3,'Z')@V((0,-1,0))
    for n,k in (('Neck',.4),('Head',.6)): r.turn(M,B+n,Q(sd,dp*k))
