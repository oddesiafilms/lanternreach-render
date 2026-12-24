import cv2,json,numpy as np,os
D='/home/claude/lr/real/por/'; L=json.load(open(D+'list.json')); det=cv2.FaceDetectorYN.create(D+'yunet.onnx','',(320,320),.55); R=[]
for o,t,e,a,u in L:
    i=cv2.imread(f'{D}img/{o}.jpg')
    if i is None: continue
    s=640/max(i.shape[:2]); j=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); det.setInputSize((j.shape[1],j.shape[0])); _,f=det.detect(j)
    if f is None or len(f)!=1: continue
    f=f[0]/s; x,y,w,h=f[:4]; H,W=i.shape[:2]
    if h/H<.13 or h/H>.5 or y/H<.04: continue
    R.append(dict(o=o,t=t,e=e,a=a,W=W,H=H,f=[float(v) for v in f[:14]]))
print(len(L),len(R)); json.dump(R,open(D+'faces.json','w'))
im=[]
for k,r in enumerate(R):
    i=cv2.imread(f'{D}img/{r["o"]}.jpg'); x,y,w,h=r['f'][:4]; H,W=i.shape[:2]
    # crop to 3:4 round the sitter
    ch=min(H,h*3.3); cw=ch*.75
    if cw>W: cw=W; ch=cw/.75
    cx=x+w/2; cy=y+h*.5; x0=min(max(0,cx-cw/2),W-cw); y0=min(max(0,cy-ch*.36),H-ch); r['c']=[x0,y0,cw,ch]; c=i[int(y0):int(y0+ch),int(x0):int(x0+cw)]; c=cv2.resize(c,(150,200),interpolation=cv2.INTER_AREA); cv2.putText(c,str(k),(3,16),0,.5,(0,255,255),1,cv2.LINE_AA); im.append(c)
json.dump(R,open(D+'faces.json','w'))
while len(im)%14: im.append(np.zeros((200,150,3),np.uint8))
cv2.imwrite('/tmp/por.jpg',np.vstack([np.hstack(im[i:i+14]) for i in range(0,len(im),14)]),[1,88])
