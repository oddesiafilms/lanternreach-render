import cv2,numpy as np
im=cv2.imread('moon/moon.jpg',0); H,W=im.shape; N=512
y,x=np.mgrid[0:N,0:N].astype(np.float32); x=(x+.5)/N*2-1; y=1-(y+.5)/N*2; a=np.float32(np.deg2rad(-18)); X=x*np.cos(a)-y*np.sin(a); Y=x*np.sin(a)+y*np.cos(a)
r=np.sqrt(X*X+Y*Y); s=np.minimum(1,.996/np.maximum(r,1e-4)); X=X*s; Y=Y*s; Z=np.sqrt(np.maximum(0,1-X*X-Y*Y)); lat=np.arcsin(Y); lon=np.arctan2(X,Z)
o=cv2.remap(cv2.resize(im,(W*2,H*2),interpolation=cv2.INTER_CUBIC),((lon/np.pi+1)*.5*W*2-.5).astype(np.float32),((.5-lat/np.pi)*H*2-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
o=o.astype(np.float32); lo=cv2.GaussianBlur(o,(0,0),8); hi=cv2.GaussianBlur(o,(0,0),1.1)-lo; mm=lo[r<.9].mean(); o=np.clip((lo-mm)*1.9+mm+hi*.42,8,255); m=o[(r<.95)].mean(); o=np.clip(o/m*150,0,255).astype(np.uint8)
cv2.imwrite('moon/disc.png',o)
open('moon_r.h','w').write('static const unsigned char MOONT[%d] = {%s};\nstatic inline float moonAlb(float px, float py) { float x = clampf((px * .5f + .5f) * %d - .5f, 0, %d - 1.01f), y = clampf((.5f - py * .5f) * %d - .5f, 0, %d - 1.01f); int a = (int)x, b = (int)y; float u = x - a, v = y - b; auto M = [&](int i, int j) { return (float)MOONT[j * %d + i]; }; return ((M(a, b) * (1 - u) + M(a + 1, b) * u) * (1 - v) + (M(a, b + 1) * (1 - u) + M(a + 1, b + 1) * u) * v) / 150.f; }\n'%(N*N,','.join(map(str,o.ravel())),N,N,N,N,N))
