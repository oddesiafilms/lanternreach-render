"""Soundtrack: music plus sounds that get louder and move left or right as the camera passes their source."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import subprocess,numpy as np,glob
import layout as L, shot
SR=48000; A=os.environ.get('AUD','/home/claude/harbor/audio'); N=int(SR*L.DUR)
def rd(k):
    f=[x for x in sorted(glob.glob(A+'/*.mp3')) if k in x][0]; return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
def rms(a): return np.sqrt((a**2).mean())+1e-9
def loop(a,n,xf=1.2):
    """repeat with soft overlaps so no seam is heard"""
    x=int(xf*SR); w=np.sin(np.linspace(0,np.pi/2,x))[:,None]; o=np.zeros((n+int(len(a)*1.2),2)); p=0
    rg=np.random.default_rng(len(a)); m0=len(a)
    while p<n: # every pass is a little faster or slower, softer, and sometimes mirrored, so repeats are not noticed
        q=1+(rg.uniform(-.09,.09) if p else 0.); ix=np.arange(int(m0/q)-1)*q; a_=np.stack([np.interp(ix,np.arange(m0),a[:,c]) for c in((0,1) if rg.random()<.5 else (1,0))],1)*10**(rg.uniform(-4,0)/20 if p else 0.); a_=np.roll(a_,0,0); b=a_; b[:x]*=w; b[-x:]*=w[::-1]; o[p:p+len(b)]+=b[:len(o)-p]; p+=len(b)-x
    return o[:n]
ct=np.arange(0,L.DUR+.01,.25); C=np.array([np.r_[shot.cam(min(t*L.FPS,L.NF-1))[0],shot.cam(min(t*L.FPS,L.NF-1))[1]] for t in ct]); P=C[:,:3]; D=C[:,3:]-P; yaw=np.arctan2(D[:,0],D[:,1])
def src(p,ref,roll=1.4,far=60.):
    """gain and pan of something at a fixed place"""
    v=np.asarray(p,float)-P; d=np.linalg.norm(v,axis=1); g=(ref/np.maximum(d,ref))**roll*np.clip((far*2-d)/far,0,1); a=np.arctan2(v[:,0],v[:,1])-yaw; return g,np.sin(a)*np.clip(d/6,0,1)*.7
def keys(*k): t,v=zip(*k); return np.interp(ct,t,v)
def lay(a,db,g,pan=0.):
    a=a/rms(a)*10**(db/20); T=np.arange(N)/SR; from scipy.ndimage import gaussian_filter1d as gf; g=np.interp(T,ct,gf(g,3)); pn=np.interp(T,ct,gf(np.broadcast_to(np.asarray(pan,float),ct.shape).copy(),5)); l=np.cos((pn+1)*np.pi/4)*1.414; r=np.sin((pn+1)*np.pi/4)*1.414; b=loop(a,N); return np.stack([b[:,0]*g*l,b[:,1]*g*r],1)
K={w[0]:k[0] for w,k in zip(L.WALK,L.K) if w[0]}; E=L.DUR
def build():
    o=np.zeros((N,2)); hi=np.clip((P[:,2]-14)/25,0,1); wat=np.clip(1.15-P[:,2]/16,0,1)
    gw=keys((0,1),(K['Lifting off the boat'],1),(K['Lifting off the boat']+9,.35),(K['West quay and pavilion'],.55),(K['Across the basin']+6,.5),(K['Fountain square']+4,.12),(K['The grand stairs'],0),(E,0)); o+=lay(rd('Tiny_waves'),-33,gw,.15); CREAK=float(os.environ.get('CREAK','.12')); o+=lay(rd('small_waves_lapping'),-31,CREAK*keys((0,1),(K['Lifting off the boat'],1),(K['Lifting off the boat']+9,.35),(K['West quay and pavilion'],.55),(K['Across the basin']+6,.5),(K['Fountain square']+4,.12),(K['The grand stairs'],0),(E,0)))
    ug=K['Under the arch']; o+=lay(rd('echoing_water'),-34,keys((0,.12),(ug-5,.35),(ug+3,1),(ug+11,.35),(ug+17,0),(E,0)))
    o+=lay(rd('seagulls'),-37,keys((0,1),(K['Fountain square'],.8),(K['Arcade'],.35),(K['Back street'],.12),(K['Over the roofs']+4,.9),(E-14,1.1),(E,1.)))
    g,p=src((36,-76,0),9,1.2,40); o+=lay(rd('Tiny_waves'),-29,g+keys((0,0),(K['The long pull back']+14,0),(E-20,.30),(E,.42)),p)
    g,p=src((*L.T(16,-10),3),13,1.1,55); g2,_=src((*L.T(-20,-6),3),9,1.2,40); o+=lay(rd('market_murmur'),-32,np.clip(g+.5*g2,0,1.1)*(1-.8*hi)*keys((0,1),(K['Arcade'],1),(K['Courtyard steps'],.5),(K['Back street'],.25),(E,.25)),p*.6)
    g,p=src((*L.FOUNT,3.5),5.5,1.25,45); o+=lay(rd('fountain'),-27,g*keys((0,1),(K['Arcade'],1),(K['Courtyard steps'],.35),(K['Back street'],.0),(E,0)),p)
    o+=lay(rd('songbirds') if any('songbirds' in x for x in glob.glob(A+'/*')) else rd('seagulls'),-35,keys((0,0),(K['Terrace'],.15),(K['Arcade'],.6),(K['Courtyard steps'],1),(K['Back street']+6,1),(K['Over the roofs']+5,.35),(K['The high bridge'],.4),(K['The long pull back'],.25),(K['The long pull back']+12,0),(E,0)))
    o+=lay(rd('steady_wind'),-36,.10+.9*hi)
    o+=lay(rd('crickets'),-40,keys((0,0),(K['Courtyard steps'],0),(K['Back street'],.5),(K['The high bridge'],1),(K['The long pull back'],.9),(K['The long pull back']+16,.2),(E,.15)))
    b=rd('church_bell'); 
    for t,db,pn in((K['Across the basin']+3,-31,.1),(K['The long pull back']+8,-33,.0)): i=int(t*SR); q=b/rms(b)*10**(db/20); q=q*np.array([np.cos((pn+1)*np.pi/4),np.sin((pn+1)*np.pi/4)])*1.414; m=min(len(q),N-i); o[i:i+m]+=q[:m]
    mu=rd('Relaxing_instrumental'); mu=mu[:N]; mu=np.vstack([mu,np.zeros((N-len(mu),2))]); T=np.arange(N)/SR; mu=mu/rms(mu)*10**(-20.5/20)*np.interp(T,[0,1.5,6,E-7,E-.6,E],[.0,.55,1,1,.10,0])[:,None]
    o=o*10**(4/20); x=o+mu; x*=np.interp(T,[0,1.2,E-3.5,E],[0,1,1,0])[:,None]; return x,o,mu
if __name__=='__main__':
    x,o,mu=build(); 
    for n,a in(('mix',x),('sounds',o)): 
        a=np.tanh(a*1.0/.98)*.98; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-17:TP=-1.5:LRA=14:linear=true' if n=='mix' else 'anull','-ar',str(SR),f'{A}/{n}.wav'],input=a.astype(np.float32).tobytes())
    h=int(SR*10); print('per 10 s: music / sounds dB'); print([(int(i/SR),round(20*np.log10(rms(mu[i:i+h])),1),round(20*np.log10(rms(o[i:i+h])),1)) for i in range(0,N,h)])
