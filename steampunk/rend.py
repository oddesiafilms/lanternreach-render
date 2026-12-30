"""Renders pieces of the film on a GitHub machine. python rend.py JOB.json OUTDIR"""
import sys,os,json,time,subprocess
J=json.load(open(sys.argv[1]));O=sys.argv[2];os.makedirs(O,exist_ok=True);T='/tmp/exr';os.makedirs(T,exist_ok=True)
import film;from film import *;import grade,cv2
w,h,spp,mode=J['w'],J['w']*9//16,J['spp'],J['mode'];log=open(O+f"/log_{J['i']}.txt",'w')
def say(*a): print('::',*a,flush=True);log.write(' '.join(map(str,a))+'\n');log.flush()
def flow_mix(P):
    """steady the picture: blend each frame with its neighbours, moved onto it by optical flow, only where they agree"""
    D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST);L=[grade.load(p) for p in P];small=[]
    for a,_ in L: g=(np.clip(a,0,8)/(1+np.clip(a,0,8)))**.45;small.append((cv2.resize(g@np.array([.3,.6,.1],np.float32),(w//2,h//2),interpolation=cv2.INTER_AREA)*255).astype(np.uint8))
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    for i,(a,z) in enumerate(L):
        tm=lambda q:np.log1p(np.clip(q,0,30)*12);A=tm(a);S=A.copy();W_=np.ones((h,w,1),np.float32)
        for j,k in ((i-1,1.),(i+1,1.),(i-2,.6),(i+2,.6)):
            if not 0<=j<len(L): continue
            f=cv2.resize(D.calc(small[i],small[j],None),(w,h),interpolation=cv2.INTER_LINEAR)*2;b=cv2.remap(tm(L[j][0]),xx+f[...,0],yy+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);d=cv2.GaussianBlur(np.abs(b-A).max(2),(0,0),1.6);u=(k*np.exp(-(d/.085)**2))[...,None];S+=b*u;W_+=u
        yield np.expm1(S/W_)/12,z
for n,a,b,st in J['parts']:
    t=time.time();s=build(n,w,h,spp,J.get('noise',.03))
    if J.get('persist',1): s.scene.render.use_persistent_data=True
    fr=[f for f in range(a,b+1,st)] if st>0 else [max(1,min(s.n,round(k*s.n))) for k in J['at']]
    say('BUILT',n,round(time.time()-t,1));P=[]
    for f in fr:
        t1=time.time();p=f'{T}/{n}_{f:04d}.exr';render(s,f,p);P.append(p);say('FRAME',n,f,round(time.time()-t1,1))
    fade=lambda f:1. if not SH[n].get('fade') else 1-ease((f/FPS-(SH[n]['dur']-SH[n]['fade']))/SH[n]['fade'])
    if mode=='anim':
        for f,p in zip(fr,P): cv2.imwrite(f'{O}/{n}_{f:04d}.jpg',grade.grade_exr(p,SH[n]['set'],OFF[n]+f,fade(f),look=SH[n].get('look')),[1,90]);os.remove(p)
    elif mode=='sheet':
        os.makedirs(O+'/exr',exist_ok=True)
        for f,p in zip(fr,P): cv2.imwrite(f'{O}/{n}_{f:04d}.jpg',grade.grade_exr(p,SH[n]['set'],OFF[n]+f,1.,look=SH[n].get('look')),[1,93]);os.replace(p,O+'/exr/'+os.path.basename(p))
    else:
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{w}x{h}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p10le','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-profile:v','high10','-preset','medium','-crf','11',f'{O}/{n}_{a:04d}.mp4'],stdin=subprocess.PIPE)
        for f,(im,z) in zip(fr,flow_mix(P)): ff.stdin.write((grade.grade(im,z,SH[n]['set'],OFF[n]+f,fade(f),look=SH[n].get('look'))*65535).round().astype('<u2').tobytes())
        ff.stdin.close();ff.wait();os.makedirs(O+'/exr',exist_ok=True);[os.replace(p,O+'/exr/'+os.path.basename(p)) for p in P]
    say('PIECE',n,a,b,round(time.time()-t,1))
