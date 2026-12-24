# finished pictures from the hall's last seconds onward:  frames.py OUTDIR W H SPP n n n ...   (picture n is n / 30 s after the hall begins)
import sys, os, subprocess, time, shutil
import ending
from ending import *
out, W, H, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); L = [int(x) for x in sys.argv[5:]]; os.makedirs(out, exist_ok=True); tmp = f'{HERE}tmp_{os.getpid()}'; os.makedirs(tmp); quiet_ = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
png = lambda f: f'{out}/walk_{f:05d}.png'; L = [f for f in L if not os.path.exists(png(f))]; MOUTH = 563; DOOR0, DOOR1 = 30.14, 34.72; TOW0, TOW1 = 58.6, 62.55; TFILM = 3144 # the last picture, with the last of the music # inside the hall's corridor up to MOUTH; the library shows through its doors from DOOR0; the lens is through them at DOOR1
# the library runs a little quicker than it was first laid out, so the whole film ends with the music
ss = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, (x - a) / (b - a)))); speed = lambda p: 1 + .19 * ss(34.2, 35.8, p) * (1 - ss(57.6, 59.0, p)); PT, FT = [0.], [0.]
while PT[-1] < 112: PT.append(PT[-1] + .005); FT.append(FT[-1] + .005 / speed(PT[-1] - .0025))
def clock(f): p = float(np.interp(f / 30, FT, PT)); return p, speed(p)
def scene(): s = reset(W, H, SPP, .025); s.cycles.diffuse_bounces = 3; s.cycles.max_bounces = 6; bl.PICS.clear(); bl.CLOCKS.clear(); GL.clear(); return s
def camfile(): R, _ = rows(tmp + '/wcam.txt'); c = R[1]; open(tmp + '/c.cam', 'w').write('\n'.join(' '.join('%.6f' % x for x in z) for z in c[:4]) + '\n%.6f\n' % c[4][0]); return R
def lens(f): # the same path for every part
    t, r = clock(f); subprocess.check_call([HERE + 'src/export', 'frame', tmp, HERE + 'data', f'{t:.6f}', f'{r:.5f}']); set_clock(t); return t, camfile()
def ship(f): subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', tmp + '/o.ppm', png(f)])
inside = [f for f in L if f <= MOUTH]; books_ = [f for f in L if DOOR0 <= clock(f)[0] < TOW1]; stairs = [f for f in L if TOW0 <= clock(f)[0] < ROOM1]; room = [f for f in L if ROOM1 <= clock(f)[0] < TOUT]; away = [f for f in L if clock(f)[0] >= BG0]; outside = [f for f in L if clock(f)[0] < DOOR1]; new = []
if inside: # the hall by itself, with its own sky and moon
    s = scene(); M = hall.passage_mats(hall.hmaterials()); hall.still(M)
    for f in inside: t0 = time.time(); drop(new); new.clear(); s.cycles.seed = f * 7 + 1; t, R = lens(f); subprocess.check_call([KIT + 'src/hall/export', 'frame', tmp, f'{t:.6f}'], **quiet_); hall.moving(M, tmp, new); camera_moving(R); render_raw(tmp + f'/h{f}'); os.remove(tmp + f'/h{f}.exr') if os.path.exists(tmp + f'/h{f}.exr') else None; print(f'hall {f}: {time.time() - t0:.0f}s', flush=True)
if stairs: # the tower: first the people in the paintings, all on one sheet, then the tower they hang in
    for f in stairs: t0 = time.time(); t, r = clock(f); d = tmp + f'/t{f}'; os.makedirs(d); subprocess.check_call([HERE + 'src/towx', 'frame', d, f'{t:.6f}', f'{r:.5f}'], **quiet_); n, sz = gallery(rows(d + '/wcam.txt')[0][1], t, W, H, max(12, SPP), d, 's'); print(f'paintings {f}: t={t:.2f} {n} on {sz} {time.time() - t0:.0f}s', flush=True)
    s = scene(); M = tstill(); new = []
    if any(clock(f)[0] >= ROOM0 for f in stairs): M = rstill(M)
    for f in stairs:
        t0 = time.time(); drop(new); new.clear(); s.cycles.seed = f * 7 + 1; t, r = clock(f); d = tmp + f'/t{f}'; set_clock(t); shutil.copy(d + '/wcam.txt', tmp + '/wcam.txt'); R = camfile(); tmoving(M, d, new, t, d + '/s', room_on(M, t))
        if t >= ROOM0: G_ = rmoving(M, d, new, t); q = np.loadtxt(d + '/glow.txt'); np.savetxt(d + '/glow.txt', np.concatenate([q, np.array(G_)]), fmt='%.5g')
        camera_moving(R); render_raw(tmp + '/r'); a = [HERE + 'src/posttow', f'{t:.6f}', tmp + '/c.cam', tmp + '/r.raw', str(W), str(H), tmp + '/o.ppm', '1.25', d + '/glow.txt']
        if t < TOW1: subprocess.check_call(a + [tmp + f'/w{f}.lit'], **quiet_)
        else: subprocess.check_call(a, **quiet_); ship(f)
        shutil.rmtree(d); print(f'tower {f}: t={t:.2f} {time.time() - t0:.0f}s', flush=True)
if away: # outside: first what the open window shows, then the flight round and away
    M = ending.outside(W, H, SPP); new = []
    for f in away:
        t0 = time.time(); t, r = clock(f); inside_ = t < TOUT; outdoor(M, f, t, W, H, SPP, tmp, new, tmp + f'/b{f}.lit' if inside_ else None)
        if not inside_: ship(f)
        print(f'outside {f}: t={t:.2f} {time.time() - t0:.0f}s', flush=True)
if room: # the star room by itself
    s = scene(); M = roomonly(); new = []
    for f in room:
        t0 = time.time(); drop(new); new.clear(); s.cycles.seed = f * 7 + 1; t, r = clock(f); set_clock(t); subprocess.check_call([HERE + 'src/towx', 'frame', tmp, f'{t:.6f}', f'{r:.5f}'], **quiet_); R = camfile(); G_ = rmoving(M, tmp, new, t); np.savetxt(tmp + '/glow.txt', np.array(G_), fmt='%.5g')
        if t > 87.9: owl_in(M, tmp, new, t)
        camera_moving(R); render_raw(tmp + '/r'); b = tmp + f'/b{f}.lit'; bg = [b, f'{smooth_((t - BG0) / 1.3):.4f}'] if os.path.exists(b) else []; subprocess.check_call([HERE + 'src/posttow', f'{t:.6f}', tmp + '/c.cam', tmp + '/r.raw', str(W), str(H), tmp + '/o.ppm', '1.25', tmp + '/glow.txt', '-'] + bg, **quiet_); ship(f); [os.remove(b) for _ in bg[:1]]; print(f'room {f}: t={t:.2f} {time.time() - t0:.0f}s', flush=True)
if books_: # the library
    s = scene(); M = lstill(); new = []
    for f in books_:
        t0 = time.time(); drop(new); new.clear(); s.cycles.seed = f * 7 + 1; t, r = clock(f); set_clock(t); subprocess.check_call([HERE + 'src/libx', 'frame', tmp, f'{t:.6f}', f'{r:.5f}']); R = camfile(); lmoving(M, tmp, new, t); camera_moving(R); port_open(M, t >= TOW0); render_raw(tmp + '/r'); a = [HERE + 'src/postlib', f'{t:.6f}', tmp + '/c.cam', tmp + '/r.raw', str(W), str(H), tmp + '/o.ppm', '1.25', HERE + 'data']
        if t >= TOW0: # the tower, seen through the tunnel
            q, b = np.fromfile(tmp + '/r.raw', np.float32).reshape(-1, 5), np.fromfile(tmp + f'/w{f}.lit', np.float32).reshape(-1, 4); k = 1 - np.clip(q[:, 3:4], 0, 1); np.concatenate([q[:, :3] + b[:, :3] * k, np.ones_like(k), np.where(k < .5, q[:, 4:], 1 / np.maximum(b[:, 3:4], 1e-5))], 1).astype(np.float32).tofile(tmp + '/r.raw'); os.remove(tmp + f'/w{f}.lit')
        if t < DOOR1: subprocess.check_call(a + [tmp + f'/l{f}.lit'])
        else: subprocess.check_call(a); ship(f)
        print(f'library {f}: t={t:.2f} {time.time() - t0:.0f}s', flush=True)
if outside: s = scene(); M = still(); new = []
for f in outside:
    t0 = time.time(); drop(new); new.clear(); s.cycles.seed = f * 7 + 1; t, R = lens(f); moving(M, tmp, new, t); camera_moving(R); t1 = time.time(); render_raw(tmp + '/r'); t2 = time.time(); rd = lambda p, n: np.fromfile(p, np.float32).reshape(-1, n)
    if f <= MOUTH: a, b = rd(tmp + f'/h{f}.raw', 5), rd(tmp + '/r.raw', 5); k = 1 - np.clip(a[:, 3:4], 0, 1); o = np.concatenate([a[:, :4] + b[:, :4] * k, np.where(a[:, 3:4] > .5, a[:, 4:], b[:, 4:])], 1); o.astype(np.float32).tofile(tmp + '/r.raw'); os.remove(tmp + f'/h{f}.raw') # lay the hall over the walkway
    if t >= DOOR0: # set the library behind the open doors
        a, b = rd(tmp + '/r.raw', 5), rd(tmp + f'/l{f}.lit', 4); x = tmp + '/x.txt'; subprocess.check_call([HERE + 'src/post', 'door', tmp + '/c.cam', x, str(W), str(H)]); m = np.fromfile(x, np.float32).reshape(-1, 1); k = (1 - np.clip(a[:, 3:4], 0, 1)) * m; dep = np.where(b[:, 3:4] > 1e-5, 1 / np.maximum(b[:, 3:4], 1e-5), 1e6); o = np.concatenate([a[:, :3] + b[:, :3] * k, a[:, 3:4] + k, np.where(a[:, 3:4] > .5, a[:, 4:], np.where(m > .5, dep, a[:, 4:]))], 1); o.astype(np.float32).tofile(tmp + '/r.raw'); os.remove(tmp + f'/l{f}.lit')
    subprocess.check_call([HERE + 'src/post', f'{t:.6f}', tmp + '/c.cam', tmp + '/r.raw', str(W), str(H), tmp + '/o.ppm', '1.25', '1.2', '2.0', HERE + 'data']); ship(f); print(f'walk {f}: t={t:.2f} setup {t1 - t0:.0f}s light {t2 - t1:.0f}s air {time.time() - t2:.0f}s', flush=True)
shutil.rmtree(tmp, ignore_errors=True)
