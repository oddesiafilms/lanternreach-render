# WALLSRC picks the wall style
# pack scanned materials and models into one file the renderer can map
import cv2,numpy as np,json,struct,os
SZ=1024
def rd(p,g=False):
    i=cv2.imread(p,0 if g else 1); assert i is not None,p
    return cv2.resize(i,(SZ,SZ),interpolation=cv2.INTER_AREA) if i.shape[0]!=SZ else i
T=[('WALLT',os.environ.get('WALLSRC','ashlar').replace('ashlar','plastered_stone_wall')),('BLOCKT','medieval_blocks_03'),('RUBT','castle_wall_varriation'),('ASHT','stone_wall_05'),('COBT','cobblestone_floor_08'),('FLAGT','monastery_stone_floor'),('SLATET','grey_roof_tiles_02'),('DWOODT','dark_wood'),('MWOODT','medieval_wood'),('TABLET','wood_table_worn'),('LACQT','lacquered_cherry_wood'),('RUSTT','rusty_metal_04'),('PAINTT','green_metal_rust'),('IRONT','rust_coarse_01'),('VELT','velour_velvet'),('PLAST','plastered_stone_wall'),('GRAVT','gravel_stones'),('ROCKT','rock_face_03'),('SANDT','large_sandstone_blocks_01')]
out=[];names=[]
def add(name,d,nor,rough,ao,h):
    a=np.dstack([d[:,:,::-1],h]).astype(np.uint8); b=np.dstack([nor[:,:,2],nor[:,:,1],rough,ao]).astype(np.uint8); out.append((a,b)); names.append(name)
def ashlar(d,nn,ao,h):
    # neat cut blocks in level courses, with a real scanned stone face on each
    S=d.shape[0]; rng=np.random.default_rng(11); rows=[122,140,118,134,126,144,112,128]; rows=np.array(rows)*S/sum(rows); y0=np.concatenate([[0],np.cumsum(rows)]); yy,xx=np.mgrid[0:S,0:S].astype(np.float32); wob=cv2.GaussianBlur(rng.normal(0,1,(S,S)).astype(np.float32),(0,0),9,borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT); wob*=1.0/wob.std(); X=xx+wob; Y=yy+np.roll(wob,137,1)
    lab=np.zeros((S,S),np.int32); dist=np.full((S,S),99.,np.float32); k=0
    for r in range(len(rows)):
        a,b=y0[r],y0[r+1]; w=rng.uniform(.8,1.25,5 if r%2 else 4); w*=S/w.sum(); off=(S/9. if r%2 else 0)+rng.uniform(-14,14); e=np.concatenate([[0],np.cumsum(w)])+off; m=(yy>=a)&(yy<b); xs=(X-off)%S+off; dy=np.minimum(np.abs(Y-a),np.abs(b-Y))
        for i in range(len(w)):
            q=m&(xs>=e[i])&(xs<e[i+1]); k+=1; lab[q]=k; dx=np.minimum(xs-e[i],e[i+1]-xs); cr=9.; ddx=np.maximum(cr-dx,0); ddy=np.maximum(cr-dy,0); dd=np.where((dx<cr)&(dy<cr),cr-np.hypot(ddx,ddy),np.minimum(dx,dy)); dist[q]=dd[q]
    gap=np.clip((5.6-dist)/2.6,0,1); lin=(d/255.)**2.2; mean=np.median(lin@np.array([.1,.6,.3])); det=lin/mean; dl=(det@np.array([.1,.6,.3]))[:,:,None]; det=dl*.85+det*.15; out=np.zeros((S,S,3),np.float32)
    for l in range(1,k+1):
        M=lab==l; v=rng.random(); t=(.66+.40*rng.random()) if v<.8 else (1.10+.2*rng.random()) if v<.9 else (.46+.12*rng.random()); sh=(rng.integers(S),rng.integers(S)); D=np.roll(det,sh,(0,1)); out[M]=D[M]*.215*t*(1+rng.normal(0,.018,3))
    g3=gap[:,:,None]; mort=np.array([.030,.032,.035]); edge=np.clip((16-dist)/16,0,1)[:,:,None]; o=(out*(1-.22*edge))*(1-g3)+mort*g3; o=(np.clip(o,0,1)**(1/2.2)*255).astype(np.uint8); H=np.clip((h*.22+185-28*np.clip((14-dist)/14,0,1)**2)*(1-gap)+30*gap,0,255).astype(np.float32); H=cv2.GaussianBlur(H,(0,0),1.1); gx=(np.roll(H,1,1)-np.roll(H,-1,1))*.026; gy=(np.roll(H,-1,0)-np.roll(H,1,0))*.026; nx=(nn[:,:,2]/127.5-1)*1.0+gx; ny=(nn[:,:,1]/127.5-1)*1.0+gy; L=np.sqrt(nx*nx+ny*ny); q=np.where(L>.92,.92/np.maximum(L,1e-6),1); nn=nn.copy(); nn[:,:,2]=np.clip((nx*q+1)*127.5,0,255); nn[:,:,1]=np.clip((ny*q+1)*127.5,0,255); print('ashlar',k,gap.mean().round(3)); cv2.imwrite('/tmp/blocks.jpg',np.hstack([o,cv2.cvtColor(H.astype(np.uint8),8),nn])); return o,nn,np.clip(ao*(1-.5*gap),0,255).astype(np.uint8),H
def blocks(d,nn,ao,h):
    # find every separate stone, give each its own shade, sink and darken the gaps between them
    P=64; hw=np.pad(h,P,mode='wrap').astype(np.float32); loc=cv2.GaussianBlur(hw,(0,0),14); thin=cv2.morphologyEx(cv2.GaussianBlur(hw,(0,0),1.6),cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)))
    src=os.environ.get('WALLSRC','ashlar'); gap=(np.clip((thin-14)/34,0,1) if src=='japanese_stone_wall' else np.clip((np.maximum(thin,(loc-cv2.GaussianBlur(hw,(0,0),2.2))*1.15)-float(os.environ.get('GAPT','20')))/30,0,1))[P:-P,P:-P]; solid=(gap<.28).astype(np.uint8); solid=cv2.erode(np.tile(solid,(3,3)),np.ones((5,5),np.uint8)); k,lab=cv2.connectedComponents(solid,connectivity=4)
    # grow labels back over the gap, on a 3x3 tiling so the edges match
    dist,idx=cv2.distanceTransformWithLabels((lab==0).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.where(lab>0); m=np.zeros(idx.max()+1,np.int32); m[idx[ys,xs]]=lab[ys,xs]; full=m[idx]
    S=d.shape[0]; cen=full[S:2*S,S:2*S]; tw=full.copy(); par={}
    # the same stone cut by the tile edge must keep one shade: name it by its position in the repeat
    g=cv2.connectedComponentsWithStats(solid,connectivity=4)[3]; key=lambda l:(int(round(g[l][0]%S/7.)),int(round(g[l][1]%S/7.)))
    rng=np.random.default_rng(7); tone={}; out=np.zeros((S,S),np.float32); hue=np.zeros((S,S,3),np.float32); lin=(d/255.)**2.2; lum=lin@np.array([.1,.6,.3]); flat=np.zeros((S,S,3),np.float32); cnt=0
    for l in np.unique(cen):
        kk=key(l); 
        if kk not in tone: v=rng.random(); tone[kk]=((.58+.46*rng.random()) if v<.74 else (1.10+.28*rng.random()) if v<.88 else (.38+.15*rng.random()), rng.normal(0,.035,3))
        M=cen==l; cnt+=1; mean=np.median(lum[M]); t,c=tone[kk]; flat[M]=(lin[M]*(.215/max(mean,.02)))*(t*(1+c+np.array([.02,0,-.02])*rng.normal()))
    g3=gap[:,:,None]; mort=np.array([.020,.022,.025]); o=flat*(1-g3)+mort*g3; edge=cv2.GaussianBlur(gap,(0,0),5)[:,:,None]; o*=1-.35*np.clip(edge*1.6,0,1)
    o=(np.clip(o,0,1)**(1/2.2)*255).astype(np.uint8); H=np.clip((h*.35+165)*(1-gap)+8*gap,0,255); H=cv2.GaussianBlur(np.pad(H,P,mode='wrap'),(0,0),1.2)[P:-P,P:-P]
    gx=(np.roll(H,1,1)-np.roll(H,-1,1))*.030; gy=(np.roll(H,-1,0)-np.roll(H,1,0))*.030; nx=nn[:,:,2]/127.5-1+gx; ny=nn[:,:,1]/127.5-1+gy; L=np.sqrt(nx*nx+ny*ny); q=np.where(L>.92,.92/np.maximum(L,1e-6),1); nn=nn.copy(); nn[:,:,2]=np.clip((nx*q+1)*127.5,0,255); nn[:,:,1]=np.clip((ny*q+1)*127.5,0,255); ao=np.clip(ao*(1-.55*gap),0,255).astype(np.uint8); print('stones',cnt,'gap share',gap.mean().round(3)); cv2.imwrite('/tmp/blocks.jpg',np.hstack([o,cv2.cvtColor(H.astype(np.uint8),8),nn])); return o,nn,ao,H
for n,f in T:
    b='tex/'+f+'/'; h=rd(b+'displacement.jpg',True).astype(np.float32); lo,hi=np.percentile(h,[.5,99.5]); h=np.clip((h-lo)/(hi-lo+1e-3)*255,0,255)
    d=rd(b+'diffuse.jpg'); nn=rd(b+'nor_gl.jpg'); aa=rd(b+'ao.jpg',True)
    if n=='WALLT': d,nn,aa,h=(ashlar if os.environ.get('WALLSRC','ashlar')=='ashlar' else blocks)(d,nn,aa,h)
    add(n,d,nn,rd(b+'rough.jpg',True),aa,h); lin=((d/255.)**2.2).reshape(-1,3).mean(0)[::-1]; print(n,f,'mean albedo',lin.round(3),'rough',rd(b+'rough.jpg',True).mean()/255)
# models
M=[('LAMP1','street_lamp_01'),('LAMP2','street_lamp_02'),('DOOR','large_castle_door'),('GOB','brass_goblets'),('CHOLD','brass_candleholders'),('FRAME','fancy_picture_frame_02'),('BOOKS','book_encyclopedia_set_01'),('CHAND','lantern_chandelier_01')]
CT={5123:np.uint16,5125:np.uint32,5126:np.float32,5121:np.uint8}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
mods=[]
def mat4(n):
    if 'matrix' in n: return np.array(n['matrix'],float).reshape(4,4).T
    m=np.eye(4); q=n.get('rotation',[0,0,0,1]); x,y,z,w=q; R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); m[:3,:3]=R*np.array(n.get('scale',[1,1,1])); m[:3,3]=n.get('translation',[0,0,0]); return m
for n,f in M:
    g=json.load(open(f'mod/{f}/{f}.gltf')); buf=open(f'mod/{f}/{g["buffers"][0]["uri"]}','rb').read()
    def acc(i):
        a=g['accessors'][i]; bv=g['bufferViews'][a['bufferView']]; o=bv.get('byteOffset',0)+a.get('byteOffset',0); c=NC[a['type']]; dt=CT[a['componentType']]; st=bv.get('byteStride')
        if st and st!=c*np.dtype(dt).itemsize: return np.array([np.frombuffer(buf,dt,c,o+k*st) for k in range(a['count'])])
        return np.frombuffer(buf,dt,a['count']*c,o).reshape(-1,c)
    mt=[]
    for m in g['materials']:
        p=m.get('pbrMetallicRoughness',{}); 
        def im(t): return None if t is None else f'mod/{f}/'+g['images'][g['textures'][t['index']]['source']]['uri']
        d=im(p.get('baseColorTexture')); r=im(p.get('metallicRoughnessTexture')); no=im(m.get('normalTexture')); nm=f'{n}_{m["name"]}'
        D=rd(d) if d else np.full((SZ,SZ,3),200,np.uint8); N=rd(no) if no else np.dstack([np.full((SZ,SZ),v,np.uint8) for v in (255,128,128)]); A=rd(r) if r else np.dstack([np.full((SZ,SZ),v,np.uint8) for v in (0,128,255)])
        # height slot carries metalness for models
        add(nm,D,N,A[:,:,1],A[:,:,2] if 'arm' in (r or '') else np.full((SZ,SZ),255,np.uint8),A[:,:,0]); mt.append(len(out)-1)
    V=[];I=[];nv=0
    def walk(i,P):
        global_n=g['nodes'][i]; m=P@mat4(global_n)
        if 'mesh' in global_n:
            for pr in g['meshes'][global_n['mesh']]['primitives']:
                a=pr['attributes']; p=acc(a['POSITION']).astype(float)@m[:3,:3].T+m[:3,3]; no=acc(a['NORMAL']).astype(float)@np.linalg.inv(m[:3,:3]); no/=np.linalg.norm(no,axis=1,keepdims=True)+1e-9; uv=acc(a['TEXCOORD_0']).astype(float); ix=acc(pr['indices']).astype(np.int64).reshape(-1,3)
                b=sum(len(v) for v in V); V.append(np.hstack([p,no,uv]).astype(np.float32)); I.append(np.hstack([ix+b,np.full((len(ix),1),mt[pr['material']])]).astype(np.int32))
        for c in global_n.get('children',[]): walk(c,m)
    for r in g['scenes'][g.get('scene',0)]['nodes']: walk(r,np.eye(4))
    V=np.vstack(V);I=np.vstack(I); mods.append((n,V,I)); print(n,len(V),len(I),'min',V[:,:3].min(0).round(2),'max',V[:,:3].max(0).round(2),[g['materials'][k]['name'] for k in range(len(g['materials']))])
with open(os.environ.get('OUTBIN','assets.bin'),'wb') as fo:
    fo.write(struct.pack('<4i',SZ,len(out),len(mods),0))
    for n,V,I in mods: fo.write(struct.pack('<2i',len(V),len(I))); fo.write(V.tobytes()); fo.write(I.tobytes())
    pad=(-fo.tell())%64; fo.write(b'\0'*pad)
    for a,b in out:
        for lv in range(11):
            s=SZ>>lv; x=a if lv==0 else cv2.resize(a,(s,s),interpolation=cv2.INTER_AREA); y=b if lv==0 else cv2.resize(b,(s,s),interpolation=cv2.INTER_AREA); fo.write(np.ascontiguousarray(x.reshape(s,s,4)).tobytes()); fo.write(np.ascontiguousarray(y.reshape(s,s,4)).tobytes())
with open('assets.h','w') as fo: fo.write('enum TexId { '+', '.join(''.join(c if c.isalnum() else '_' for c in n) for n in names)+', NTEX };\nenum ModId { '+', '.join('M_'+n for n,_,_ in mods)+', NMOD };\n')
print(open('assets.h').read()); print(os.path.getsize('assets.bin')/1e6,'MB')
