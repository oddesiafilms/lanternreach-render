# joins the whole film:  python3 join_film.py SEA_HALL_PICS WALK_PICS SOUND.flac OUT.mp4 [FIRST LAST]
import sys, os, subprocess, cv2
A, W, SND, OUT = sys.argv[1:5]; a, b = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (0, 834 + 3266); CUT, X, H0, HX = 834, 11, 426, 11 # the flight, then the hall, then everything after it
rd = lambda f: cv2.imread(f, cv2.IMREAD_COLOR); sea = lambda n: f'{A}/sea_{n:05d}.png'; hall = lambda n: f'{A}/hall_{n:05d}.png'; walk = lambda n: f'{W}/walk_{n:05d}.png'; ease = lambda u: u * u * (3 - 2 * u); mix = lambda p, q, u: cv2.addWeighted(p, 1 - u, q, u, 0)
def name(n): k = n - CUT; return sea(n) if k < 0 else hall(k) if k < H0 else walk(k)
miss = [n for n in range(a, b + 1) if not os.path.exists(name(n))]; assert not miss, f'missing {len(miss)}: {miss[:40]}'
def frame(n):
    k = n - CUT; p = rd(name(n))
    if 0 <= k < X: p = mix(rd(sea(n)), p, ease((k + 1) / (X + 1)))
    if H0 <= k < H0 + HX: p = mix(rd(hall(k)), p, ease((k - H0 + 1) / (HX + 1)))
    return p
h, w = frame(a).shape[:2]; e = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '30', '-i', '-', '-ss', f'{a / 30:.4f}', '-i', SND, '-t', f'{(b - a + 1) / 30:.4f}', '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-b:v', '22M', '-maxrate', '40M', '-bufsize', '48M', '-preset', 'medium', '-profile:v', 'high', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n in range(a, b + 1): e.stdin.write(frame(n).tobytes())
e.stdin.close(); assert e.wait() == 0; print(OUT, b - a + 1, 'pictures')
