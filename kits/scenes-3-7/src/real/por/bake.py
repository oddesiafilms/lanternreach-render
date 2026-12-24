import cv2,json,numpy as np,struct
D='/home/claude/lr/real/por/'; R=json.load(open(D+'faces.json'))
S=[1,9,13,17,19,22,26,30,34,41,46,53,54,55,56,57,58,64,65,67,68,71,72,74,84,86,87,91,92,93,95,98,100,101,103,105,106,111,112,115,119,121,124,125,126,128,134,140,144,146,151,160,163,164,166,171,172,173,176,181,184,186,188,189,191,192,193,195,200,202,206,209,213,215,219,221,223,228,229,231,234,237,238,239,245,249,250,251,254]
S=[k for k in S if k not in (13,19,71,72,74,115,58,121,166,41,213,126,100,54,249,68,134)][:72]; assert len(S)==72,len(S)
rng=np.random.default_rng(3); rng.shuffle(S); W,H,Y=300,400,9
old=np.fromfile('/home/claude/lr/hall/port2.bake',np.uint8,offset=16).reshape(72,9,H,W,3); om=((old[:,4]/255.)**2.2).mean(); print('old mean',om)
out=np.zeros((72,Y,H,W,3),np.uint8); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); prev=[]
for n,k in enumerate(S):
    r=R[k]; i=cv2.imread(f'{D}img/{r["o"]}.jpg'); x0,y0,cw,ch=r['c']; s=W/cw; M=np.float32([[s,0,-x0*s],[0,s,-y0*s]]); a=cv2.warpAffine(i,M,(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if s<.8: a=cv2.resize(i[int(y0):int(y0+ch),int(x0):int(x0+cw)],(W,H),interpolation=cv2.INTER_AREA)
    f=np.array(r['f']); P=lambda px,py:((px-x0)*s,(py-y0)*s); fx,fy=P(f[0]+f[2]/2,f[1]+f[3]*.42); fw,fh=f[2]*s,f[3]*s; ex=[P(f[4],f[5]),P(f[6],f[7])]; no=P(f[8],f[9])
    # age the picture: old varnish, darker edges
    L=(a/255.)**2.2; mean=L.mean(); tgt=.050; g=np.clip(tgt/mean,.45,1.6); L=L*g*np.array([.74,.90,1.0]); v=1-.45*np.clip((((xx/W-.5)*1.5)**2+((yy/H-.46)*1.35)**2)*1.3,0,1); L*=v[:,:,None]; a=(np.clip(L,0,1)**(1/2.2)*255).astype(np.uint8)
    # a soft relief for the head so it can turn
    q=((xx-fx)/(fw*1.05))**2+((yy-fy)/(fh*1.02))**2; head=np.clip(1-q,0,1)**1.35; body=np.exp(-((xx-fx)/(fw*2.0))**2-((yy-(fy+fh*1.7))/(fh*1.1))**2)*.35; nose=np.exp(-((xx-no[0])/(fw*.15))**2-((yy-no[1])/(fh*.16))**2); eye=sum(np.exp(-((xx-e[0])/(fw*.075))**2-((yy-e[1])/(fh*.045))**2) for e in ex)
    for t in range(Y):
        th=(t/(Y-1)*2-1); d=-th*fw*(.150*head+.05*body+.050*nose+.028*eye); sq=(xx-fx)*(.035*th*th)*head; out[n,t]=cv2.remap(a,(xx+d+sq).astype(np.float32),yy.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)[:,:,::-1]
    prev.append(np.hstack([cv2.resize(out[n,j][:,:,::-1],(105,140),interpolation=cv2.INTER_AREA) for j in (0,4,8)]))
print('new mean',((out[:,4]/255.)**2.2).mean())
with open(D+'port_real.bake','wb') as fo: fo.write(struct.pack('<4i',W,H,72,Y)); fo.write(out.tobytes())
json.dump([(R[k]['t'],R[k]['a'],R[k]['e']) for k in S],open(D+'used.json','w'))
cv2.imwrite('/tmp/pb.jpg',np.vstack([np.hstack(prev[i:i+6]) for i in range(0,48,6)]),[1,88])
