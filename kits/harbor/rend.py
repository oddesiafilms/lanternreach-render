import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,time,argparse,numpy as np
a=argparse.ArgumentParser(); a.add_argument('frames'); a.add_argument('-w',type=int,default=640); a.add_argument('-s',type=int,default=12); a.add_argument('-o',default='out/t'); a.add_argument('-e',default='jpg'); a.add_argument('--cam',default=''); a.add_argument('--blend',default='out/scene.blend'); a=a.parse_args()
import layout as L, shot, sea
t0=time.time(); bpy.ops.wm.open_mainfile(filepath=os.path.join(shot.ROOT,a.blend) if not os.path.isabs(a.blend) else a.blend); S=shot.setup(); W=sea.Water(S.collection.children['rock'])
try: import life; anim=life.Anim(S).step
except ImportError: anim=None
fr=[]
for q in a.frames.split(','):
    if ':' in q: x=[int(v) for v in q.split(':')]; fr+=list(range(*x))
    else: fr.append(int(float(q[:-1])*L.FPS) if q.endswith('s') else int(q))
if a.cam: # free camera: x,y,z,lx,ly,lz,fov
    v=[float(q) for q in a.cam.split(',')]; shot.cam=lambda f:(np.array(v[:3]),np.array(v[3:6]),v[6])
os.makedirs(os.path.dirname(a.o) or '.',exist_ok=True); print('ready %.0fs'%(time.time()-t0),flush=True)
for f in fr: shot.frame(f,S,a.w,a.w*9//16//2*2,a.s,f'{a.o}{f:05d}.{a.e}',W,anim)
