# a still from anywhere: close.py OUT t px py pz tx ty tz hfov W H SPP [plain]
import sys, os, subprocess, time
from walk import *
out, t = sys.argv[1], float(sys.argv[2]); a = [float(x) for x in sys.argv[3:13]]; p, q, hf, W, H, SPP = np.array(a[:3]), np.array(a[3:6]), a[6], int(a[7]), int(a[8]), int(a[9]); plain = len(sys.argv) > 13
s = reset(W, H, SPP, .025); s.cycles.diffuse_bounces = 3; s.cycles.max_bounces = 6; M = still(not plain); tmp = HERE + 'tmpc'; os.makedirs(tmp, exist_ok=True); set_clock(t); subprocess.check_call([HERE + 'src/export', 'frame', tmp, HERE + 'data', f'{t:.5f}'])
if hf == 0: R, _ = rows(tmp + '/wcam.txt')
else: _, r, u, f = look(p, q); R = [(p, r, u, f, (math.radians(hf),))] * 3
c = R[1]; open(tmp + '/c.cam', 'w').write('\n'.join(' '.join('%.6f' % x for x in z) for z in c[:4]) + '\n%.6f\n' % c[4][0]); new = []; moving(M, tmp, new); camera_moving(R); t0 = time.time(); render_raw(tmp + '/r'); print('light', round(time.time() - t0)); subprocess.check_call([HERE + 'src/post', f'{t:.6f}', tmp + '/c.cam', tmp + '/r.raw', str(W), str(H), tmp + '/o.ppm', '1.25', '1.2', '2.0', HERE + 'data']); subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', tmp + '/o.ppm', out])
