"""Renders pieces of the film on a GitHub machine. python rend.py JOB.json OUTDIR"""
import sys,os,json,time,subprocess
J=json.load(open(sys.argv[1]));O=sys.argv[2];os.makedirs(O,exist_ok=True);TMP_='/tmp/exr';os.makedirs(TMP_,exist_ok=True)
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
def still_mix(P,CAM,N=5):
    """for a moving camera in a standing world: every pixel of the set is looked up again in the frames before and after, at the exact place where the camera saw it.
    stones, bricks and lamps then keep their shape instead of being re-invented by the noise filter each frame. people keep the softer flow blend"""
    import numpy as np
    L=[(a,cv2.medianBlur(cv2.medianBlur(np.minimum(z,400.).astype(np.float32),3),3)) for a,z in map(grade.load,P)];ID=[grade.index(p) for p in P];MK=[cv2.dilate((i>.02).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))).astype(np.float32) for i in ID];yy,xx=np.mgrid[0:h,0:w].astype(np.float32);fl=list(flow_mix(P))
    tm=lambda q:np.log1p(np.clip(q,0,30)*12);TM=[tm(a) for a,_ in L];LO=[cv2.GaussianBlur(cv2.resize(a.mean(2),(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),2.2) for a in TM]
    for i,(a,z) in enumerate(L):
        M,fx=CAM[i];S=TM[i].copy();W_=np.ones((h,w),np.float32);zi=np.minimum(z,400.);X=(xx+.5-w/2)/fx*zi;Y=-(yy+.5-h/2)/fx*zi;Pw=np.stack([X,Y,-zi],2)@M[:3,:3].T+M[:3,3]
        for j in range(max(0,i-N),min(len(L),i+N+1)):
            if j==i: continue
            Mj,fj=CAM[j];q=(Pw-Mj[:3,3])@Mj[:3,:3];zz=np.maximum(-q[...,2],1e-3);u=(q[...,0]/zz*fj+w/2-.5).astype(np.float32);v=(-q[...,1]/zz*fj+h/2-.5).astype(np.float32)
            g=lambda im,it=cv2.INTER_LINEAR:cv2.remap(im,u,v,it,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
            b=cv2.remap(TM[j],u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0);zb=g(np.minimum(L[j][1],400.),cv2.INTER_NEAREST);inside=(u>1)&(u<w-2)&(v>1)&(v<h-2)
            ok=inside&(np.abs(zb-zz)<.03*zz+.05)&(g(MK[j])<.01);lo=cv2.remap(LO[j],(u+.5)/4-.5,(v+.5)/4-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);dl=np.abs(lo-cv2.resize(LO[i],(w,h),interpolation=cv2.INTER_LINEAR))
            ok=cv2.GaussianBlur(cv2.erode(ok.astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float32),(0,0),.7)*inside;k=(1-abs(j-i)/(N+1.))*ok*np.exp(-(dl/.10)**2);S+=b*k[...,None];W_+=k
        st_=np.expm1(np.maximum(S/W_[...,None],0))/12;m=cv2.GaussianBlur(MK[i],(0,0),2.)[...,None];yield st_*(1-m)+fl[i][0]*m,z
for n,a,b,st in J['parts']:
    t=time.time();s=build(n,w,h,spp,J.get('noise',.03),heads=tuple(J['heads']) if J.get('heads') else None)
    if J.get('persist',1): s.scene.render.use_persistent_data=True
    fr=[f for f in range(a,b+1,st)] if st>0 else [max(1,min(s.n,round(k*s.n))) for k in J['at']]
    say('BUILT',n,round(time.time()-t,1));P=[]
    PADF=J.get('pad',0);full=fr;fr=[f for f in range(max(1,a-PADF),min(s.n,b+PADF)+1)] if PADF and mode=='film' else fr;CAM=[]
    for f in fr:
        t1=time.time();p=f'{TMP_}/{n}_{f:04d}.exr';render(s,f,p);P.append(p);say('FRAME',n,f,round(time.time()-t1,1))
        if PADF: import numpy as np;CAM.append((np.array(s.camo.matrix_world),s.camo.data.lens/s.camo.data.sensor_width*w))
    fade=lambda f:1. if not SH[n].get('fade') else 1-ease((f/FPS-(SH[n]['dur']-SH[n]['fade']))/SH[n]['fade'])
    if mode=='anim':
        for f,p in zip(fr,P): cv2.imwrite(f'{O}/{n}_{f:04d}.jpg',grade.grade_exr(p,SH[n]['set'],OFF[n]+f,fade(f),look=SH[n].get('look')),[1,90]);os.remove(p)
    elif mode=='sheet':
        os.makedirs(O+'/exr',exist_ok=True)
        for f,p in zip(fr,P): cv2.imwrite(f'{O}/{n}_{f:04d}.jpg',grade.grade_exr(p,SH[n]['set'],OFF[n]+f,1.,look=SH[n].get('look')),[1,93]);os.replace(p,O+'/exr/'+os.path.basename(p))
    else:
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{w}x{h}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p10le','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-profile:v','high10','-preset','medium','-crf','11',f'{O}/{n}_{a:04d}.mp4'],stdin=subprocess.PIPE)
        for f,(im,z) in zip(fr,still_mix(P,CAM) if PADF else flow_mix(P)):
            if f<a or f>b: continue
            grade.air_of(P[fr.index(f)]);ff.stdin.write((grade.grade(im,z,SH[n]['set'],OFF[n]+f,fade(f),look=SH[n].get('look'))*65535).round().astype('<u2').tobytes())
        ff.stdin.close();ff.wait();os.makedirs(O+'/exr',exist_ok=True);[os.replace(p,O+'/exr/'+os.path.basename(p)) for p in P]
    say('PIECE',n,a,b,round(time.time()-t,1))
