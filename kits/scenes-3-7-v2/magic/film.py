# the last step: every finished picture goes through the finishing pass and, with the sound, becomes the film
#   python3 film.py stills OUTDIR N...            a few finished pictures (film numbers)
#   python3 film.py make SOUND.flac OUT.mp4 [FIRST LAST] [plain]
# pictures: full/ = flight and hall, walk/ = from the duel on (old numbers), lib2/ = the library as it is now
import sys, os, subprocess, threading, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE + '..'); import clock
P = os.environ.get('PICS', '/home/claude/work/out') + '/'; CUT, X, H0, HX, L0, L1, EX = 834, 11, 426, 11, 905, 2023, clock.EXTRA; LAST = CUT + 3266 + EX; W, H = 1920, 1080
sea = lambda n: P + ('fix' if n == 159 else 'full') + f'/sea_{n:05d}.png'; hall = lambda k: P + f'full/hall_{k:05d}.png'; walk = lambda k: P + (f'lib2/walk_{k:05d}.png' if L0 <= k <= L1 else f'walk/walk_{k if k < L0 else k - EX:05d}.png')
def name(n): k = n - CUT; return sea(n) if k < 0 else hall(k) if k < H0 else walk(k)
rd = lambda f: cv2.imread(f, cv2.IMREAD_COLOR); ease = lambda u: u * u * (3 - 2 * u); mix = lambda p, q, u: cv2.addWeighted(p, 1 - u, q, u, 0)
def frame(n):
    k = n - CUT; p = rd(name(n))
    if 0 <= k < X: p = mix(rd(sea(n)), p, ease((k + 1) / (X + 1)))
    if H0 <= k < H0 + HX: p = mix(rd(hall(k)), p, ease((k - H0 + 1) / (HX + 1)))
    return p[:, :, ::-1]
GOLD, PALE, SILV, ICE = (1, .46, .09), (1, .64, .22), (.55, .72, 1.), (.88, .93, 1.)
# motes, by the scene's own time: amount, reach (m), how many, how fast they rise, two colours, sharpest at (m)
MO = [((7.6, 9.2, 13.6, 14.6), 1.0, 8.0, .75, .10, GOLD, PALE, 4.5), ((17.2, 18.6, 33.0, 34.2), .40, 6.0, .45, .03, SILV, ICE, 4.0), ((34.9, 36.4, 59.0, 60.4), 1.25, 8.5, .95, .16, GOLD, PALE, 5.0), ((63.2, 64.6, 75.8, 77.2), .85, 6.5, .70, .08, GOLD, PALE, 4.0), ((79.7, 81.2, 94.6, 97.6), .62, 9.0, .60, -.05, SILV, ICE, 5.0)]
# colour, by film second: glow, contrast, richness, corners, brightness, shadows, highlights
s_ = lambda T: clock.when(T) + CUT / 30
GR = [(0, .10, .55, .16, .15, 1.16, (.93, 1.0, 1.10), (1.03, 1.0, .95)), (8, .13, .62, .22, .16, 1.22, (.92, 1.0, 1.12), (1.04, 1.0, .94)), (15.5, .13, .62, .22, .16, 1.22, (.92, 1.0, 1.12), (1.04, 1.0, .94)), (19, .11, .45, .14, .14, 1.12, (.95, 1.0, 1.08), (1.03, 1.0, .95)), (27.5, .10, .55, .12, .16, 1.03, (.98, 1.0, 1.05), (1.02, 1.0, .97)), (float(s_(8)), .14, .55, .16, .16, 1.04, (.97, 1.0, 1.07), (1.03, 1.0, .95)), (float(s_(16)), .10, .60, .14, .16, 1.03, (.95, 1.0, 1.08), (1.02, 1.0, .96)), (float(s_(33.5)), .10, .60, .14, .16, 1.03, (.95, 1.0, 1.08), (1.02, 1.0, .96)), (float(s_(36)), .15, .38, .10, .17, 1.20, (.97, 1.0, 1.07), (1.02, 1.0, .96)), (float(s_(60)), .13, .42, .10, .17, 1.15, (.97, 1.0, 1.07), (1.02, 1.0, .96)), (float(s_(64)), .13, .28, .12, .16, 1.24, (.96, 1.0, 1.08), (1.02, 1.0, .96)), (float(s_(77)), .13, .28, .12, .16, 1.24, (.96, 1.0, 1.08), (1.02, 1.0, .96)), (float(s_(80)), .15, .45, .18, .16, 1.16, (.93, .99, 1.12), (1.03, 1.0, .96)), (float(s_(87.5)), .15, .42, .18, .16, 1.20, (.93, .99, 1.12), (1.03, 1.0, .96)), (float(s_(90.5)), .14, .35, .18, .15, 1.42, (.93, 1.0, 1.11), (1.03, 1.0, .95)), (float(s_(95)), .13, .42, .20, .15, 1.36, (.93, 1.0, 1.11), (1.03, 1.0, .95)), (float(s_(100)), .14, .55, .18, .15, 1.22, (.93, 1.0, 1.11), (1.03, 1.0, .95)), (float(s_(112)), .14, .55, .18, .15, 1.22, (.93, 1.0, 1.11), (1.03, 1.0, .95))]
GT = np.array([g[0] for g in GR]); GV = np.array([[*g[1:6], *g[6], *g[7]] for g in GR])
ss = lambda a, b, x: ease(min(1., max(0., (x - a) / (b - a))))
def plan(n):
    k = n - CUT; g = [np.interp(n / 30, GT, GV[:, i]) for i in range(GV.shape[1])]; m = [0] * 11; T0 = T1 = w0 = w1 = 0.; lan = 0.; keep = 1.
    if 694 <= n < 752: w0, w1 = (n - .25) / 30, (n + .25) / 30; m = [1.5 * ss(699, 714, n) * (1 - ss(726, 748, n)), 5., 1.6, .05, *GOLD, *PALE, 3.] # we slip into the owl's eyes
    if k >= 0:
        T0, T1 = clock.lens(k - .25)[0], clock.lens(k + .25)[0]; w0, w1 = clock.world(k - .25)[0], clock.world(k + .25)[0]; T = (T0 + T1) / 2
        for (a, b, c, d), am, re, de, ri, c1, c2, fo in MO:
            u = ss(a, b, T) * (1 - ss(c, d, T))
            if u > 0: m = [am * u * (1 + .5 * ss(56.7, 57.6, T) if 36 < T < 60 else 1), re, de, ri, *c1, *c2, fo]
        lan = ss(97.0, 100, T); f = 1 - ss(111.0, 112.6, T); lan *= f; keep = 1.
    return ' '.join(f'{x:.6g}' for x in [n, T0, T1, w0, w1, *m, lan, *g[:5], *g[5:8], *g[8:11], keep])
def through(ns, sink, plain=False):
    if plain: [sink(n, frame(n)) for n in ns]; return
    pf = f'/tmp/plan{os.getpid()}.txt'; open(pf, 'w').write('\n'.join(plan(n) for n in ns) + '\n'); q = subprocess.Popen([HERE + 'magic', str(W), str(H), pf], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    def feed():
        try: [q.stdin.write(np.ascontiguousarray(frame(n)).tobytes()) for n in ns]
        finally: q.stdin.close()
    t = threading.Thread(target=feed); t.start()
    for n in ns:
        b = q.stdout.read(W * H * 3); assert len(b) == W * H * 3, n; sink(n, np.frombuffer(b, np.uint8).reshape(H, W, 3))
    t.join(); assert q.wait() == 0
if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        d = sys.argv[2]; os.makedirs(d, exist_ok=True); through([int(x) for x in sys.argv[3:]], lambda n, a: cv2.imwrite(f'{d}/film_{n:05d}.png', a[:, :, ::-1]))
    else:
        r = [x for x in sys.argv[4:] if x.isdigit()]; a, b = (int(r[0]), int(r[1])) if len(r) > 1 else (0, LAST); miss = [n for n in range(a, b + 1) if not os.path.exists(name(n))]; assert not miss, f'missing {len(miss)}: {[m - CUT for m in miss[:30]]}'
        e = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-ss', f'{a / 30:.4f}', '-i', sys.argv[2], '-t', f'{(b - a + 1) / 30:.4f}', '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-b:v', os.environ.get('RATE', '22M'), '-maxrate', '40M', '-bufsize', '48M', '-preset', 'medium', '-profile:v', 'high', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', sys.argv[3]], stdin=subprocess.PIPE)
        through(range(a, b + 1), lambda n, x: e.stdin.write(x.tobytes()), 'plain' in sys.argv); e.stdin.close(); assert e.wait() == 0; print(sys.argv[3], b - a + 1, 'pictures')
