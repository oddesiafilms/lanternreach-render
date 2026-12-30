"""Turns linear renders into the finished look: air, lamp glow, film curve, colour, lens, grain."""
import numpy as np,cv2,os,json
FOG=dict(street=(.013,(.020,.022,.030)),lobby=(.012,(.050,.036,.025)),stairs=(.012,(.036,.024,.015)),hallway=(.016,(.045,.032,.020)),living=(.010,(.040,.025,.014)),kitchen=(.011,(.040,.028,.018)),bathroom=(.010,(.040,.034,.025)),bedroom=(.011,(.024,.024,.028)),workshop=(.016,(.028,.020,.013)))
EXP=dict(street=1.25,lobby=.95,stairs=1.15,hallway=1.15,living=1.0,kitchen=1.15,bathroom=.95,bedroom=1.35,workshop=1.15)
def load(p):
    os.environ.setdefault("OPENCV_IO_ENABLE_OPENEXR","1");import OpenEXR
    with OpenEXR.File(p) as f:
        C={}
        for q in f.parts:
            if 'Noisy' in q.name(): continue
            for k,v in q.channels.items(): C[k]=v.pixels
    rgb=[v for k,v in C.items() if k.endswith('Combined')];z=[v for k,v in C.items() if 'Depth' in k]
    if rgb: a=rgb[0][...,:3]
    else: g=lambda e:[v for k,v in C.items() if 'Combined' in k and k.endswith(e)][0];a=np.dstack([g('.R'),g('.G'),g('.B')])
    z=z[0] if z else np.full(a.shape[:2],10.);z=z[...,0] if z.ndim==3 else z
    return np.nan_to_num(a.astype(np.float32),nan=0,posinf=60,neginf=0),np.clip(np.nan_to_num(z.astype(np.float32),nan=1e4,posinf=1e4),0,1e4)
def index(p):
    """1 where a person or something they carry is"""
    os.environ.setdefault("OPENCV_IO_ENABLE_OPENEXR","1");import OpenEXR
    with OpenEXR.File(p) as f:
        for q in f.parts:
            for k,v in q.channels.items():
                if 'IndexOB' in k or 'Object Index' in k or 'IndexOB' in q.name(): a=v.pixels;a=a[...,0] if a.ndim==3 else a;return np.nan_to_num(a.astype(np.float32))
    raise KeyError('no object index in '+p)
def agx(x):
    M=np.array([[.842479062253094,.0784335999999992,.0792237451477643],[.0423282422610123,.878468636469772,.0791661274605434],[.0423756549057051,.0784336,.879142973793104]],np.float32);I=np.array([[1.19687900512017,-.0980208811401368,-.0990297440797205],[-.0528968517574562,1.15190312990417,-.0989611768448433],[-.0529716355144438,-.0980434501171241,1.15107367264116]],np.float32)
    v=np.maximum(x,0)@M.T;v=np.clip((np.log2(np.maximum(v,1e-10))+12.47393)/(4.026069+12.47393),0,1);v2=v*v;v4=v2*v2;v=15.5*v4*v2-40.14*v4*v+31.96*v4-6.868*v2*v+.4298*v2+.1191*v-.00232;return np.clip(v,0,1),I
LOOK=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/look.json')) if os.path.exists(os.path.dirname(os.path.abspath(__file__))+'/look.json') else {}
BASE=dict(e=1.,r=1.,b=1.,sat=1.,gam=1.16,con=.42,hi=.0)
def lens(a,z,st):
    """air and lens glow, still in linear light"""
    h,w=a.shape[:2];k,fc=FOG[st];a=np.minimum(a,60.)*EXP[st];t=np.exp(-k*np.minimum(z,70))[...,None];small=cv2.resize(np.minimum(a,14),(w//4,h//4),interpolation=cv2.INTER_AREA);S=w/1920
    def g(s): return cv2.resize(cv2.GaussianBlur(small,(0,0),max(.6,s*S/4)),(w,h),interpolation=cv2.INTER_LINEAR)
    wide=.55*g(70)+.45*g(230);a=a*t+(1-t)*(np.array(fc,np.float32)+wide*(.95 if st=='street' else .6))
    hot=np.minimum(np.maximum(small-1.1,0),7);blo=lambda s:cv2.resize(cv2.GaussianBlur(hot,(0,0),max(.6,s*S/4)),(w,h),interpolation=cv2.INTER_LINEAR);a=a+.050*blo(8)+.034*blo(30)*np.array([1.08,1,.86],np.float32)+.022*blo(110)*np.array([1.15,1,.8],np.float32)
    y,x=np.mgrid[0:h,0:w].astype(np.float32);r=np.hypot((x-w/2)/(w/2),(y-h/2)/(w/2));a*=(1-.30*np.clip(r,0,1.2)**2.4)[...,None];return a
def tone(a,P):
    """film curve and colour for one place"""
    v1,I=agx(a*np.array([P['r'],1.,P['b']],np.float32)*P['e']);v0,_=agx(a*P['e']);v1=np.clip(v1@I.T,0,1);v0=np.clip(v0@I.T,0,1);W=np.array([.2126,.7152,.0722],np.float32)
    l=(v0@W)[...,None];k=np.clip((l-.22)/.42,0,1);k=k*k*(3-2*k);v=(v1*(1-k)+v0*k)*(1-k+k*np.array([1.055,.962,.74],np.float32));v=np.clip(v,0,1);l=(v@W)[...,None]   # lamplight stays golden, the brown walls stay brown
    c=np.clip(l+(v-l)*P['sat'],0,1)**P['gam'];c=c+(c*c*(3-2*c)-c)*P['con'];c=c-P['hi']*c**3*(1-c**8)
    sh=(1-np.clip(l*3.0,0,1));c=c+sh*np.array([-.004,.002,.010],np.float32)+.006*(1-c)*np.array([.8,.95,1.1],np.float32);return c,l
def grade(a,z,st,frame=1,fade=1.,grain=1.,look=None):
    h,w=a.shape[:2];S=w/1920;c,l=tone(lens(a,z,st),{**BASE,**LOOK.get(look or st,{})})
    m=np.float32([[1+.0007,0,-w*.00035],[0,1+.0007,-h*.00035]]);c[...,0]=cv2.warpAffine(c[...,0],m,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if grain: n=np.random.default_rng(frame*7919).normal(0,1,(h,w)).astype(np.float32);n=cv2.GaussianBlur(n,(0,0),.75*max(.7,S))*1.5;c+=(n*(.0095*grain)*(1-.65*np.clip(l[...,0],0,1)))[...,None]
    return np.clip(c*fade,0,1)
def grade_exr(p,st,frame=1,fade=1.,bits=8,look=None):
    a,z=load(p);c=grade(a,z,st,frame,fade,look=look)[...,::-1];d=np.random.default_rng(frame).random(c.shape,np.float32)-.5;return np.clip(c*255+d*.9+.0,0,255).round().astype(np.uint8)
