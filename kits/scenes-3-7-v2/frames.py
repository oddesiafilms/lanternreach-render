# finished pictures from the hall's last seconds onward:  frames.py OUTDIR W H SPP n n n ...   (picture n is at n / 30 s on the hall's clock)
import sys, os, subprocess, time, shutil
from walk import *
out, W, H, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); L = [int(x) for x in sys.argv[5:]]; os.makedirs(out, exist_ok=True); tmp = f'{HERE}tmp_{os.getpid()}'; os.makedirs(tmp); quiet_ = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
png = lambda f: f'{out}/walk_{f:05d}.png'; L = [f for f in L if not os.path.exists(png(f))]; MOUTH = 563 # up to this picture the lens is still inside the hall or its corridor
def scene(): s = reset(W, H, SPP, .025); s.cycles.diffuse_bounces = 3; s.cycles.max_bounces = 6; bl.PICS.clear(); bl.CLOCKS.clear(); GL.clear(); return s
def lens(f): # the same path for both halves
    t = f / 30; subprocess.check_call([HERE + 'src/export', 'frame', tmp, HERE + 'data', f'{t:.6f}']); R, _ = rows(tmp + '/wcam.txt'); c = R[1]; open(tmp + '/c.cam', 'w').write('\n'.join(' '.join('%.6f' % x for x in z) for z in c[:4]) + '\n%.6f\n' % c[4][0]); set_clock(t); return t, R
inside = [f for f in L if f <= MOUTH]; new = []
if inside: # first the hall by itself, with its own sky and moon
    s = scene(); M = hall.passage_mats(hall.hmaterials()); hall.still(M)
    for f in inside: t0 = time.time(); drop(new); new.clear(); s.cycles.seed = f * 7 + 1; t, R = lens(f); subprocess.check_call([KIT + 'src/hall/export', 'frame', tmp, f'{t:.6f}'], **quiet_); hall.moving(M, tmp, new); camera_moving(R); render_raw(tmp + f'/h{f}'); os.remove(tmp + f'/h{f}.exr') if os.path.exists(tmp + f'/h{f}.exr') else None; print(f'hall {f}: {time.time() - t0:.0f}s', flush=True)
s = scene(); M = still(); new = []
for f in L:
    t0 = time.time(); drop(new); new.clear(); s.cycles.seed = f * 7 + 1; t, R = lens(f); moving(M, tmp, new); camera_moving(R); t1 = time.time(); render_raw(tmp + '/r'); t2 = time.time()
    if f <= MOUTH: # lay the hall over the walkway
        a = np.fromfile(tmp + f'/h{f}.raw', np.float32).reshape(-1, 5); b = np.fromfile(tmp + '/r.raw', np.float32).reshape(-1, 5); k = 1 - np.clip(a[:, 3:4], 0, 1); o = np.concatenate([a[:, :4] + b[:, :4] * k, np.where(a[:, 3:4] > .5, a[:, 4:], b[:, 4:])], 1); o.astype(np.float32).tofile(tmp + '/r.raw'); os.remove(tmp + f'/h{f}.raw')
    subprocess.check_call([HERE + 'src/post', f'{t:.6f}', tmp + '/c.cam', tmp + '/r.raw', str(W), str(H), tmp + '/o.ppm', '1.25', '1.2', '2.0', HERE + 'data']); subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', tmp + '/o.ppm', png(f)]); print(f'walk {f}: t={t:.2f} setup {t1 - t0:.0f}s light {t2 - t1:.0f}s air {time.time() - t2:.0f}s', flush=True)
shutil.rmtree(tmp, ignore_errors=True)
