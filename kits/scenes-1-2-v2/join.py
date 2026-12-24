# joins the finished pictures: the flight, an 11-picture hand-over in the gate passage, then the hall, with the soundtrack
import sys, os, subprocess, glob, cv2
D, OUT = sys.argv[1], sys.argv[2]; CUT, X, HALL = 834, 11, 526; mode = sys.argv[3] if len(sys.argv) > 3 else 'full'
sea = {int(os.path.basename(f)[4:9]): f for f in glob.glob(D + '/**/sea_*.png', recursive=True)}; hall = {int(os.path.basename(f)[5:10]): f for f in glob.glob(D + '/**/hall_*.png', recursive=True)}
rd = lambda f: cv2.imread(f, cv2.IMREAD_COLOR); order = [n for n in range(CUT + HALL) if (n in sea if n < CUT else (n - CUT) in hall)]
if mode == 'full': miss = [n for n in range(CUT + HALL) if n not in set(order)]; assert not miss, f'missing pictures: {miss[:40]}'
def frame(n):
    if n < CUT: return rd(sea[n])
    k = n - CUT; b = rd(hall[k])
    if k < X and n in sea: u = (k + 1) / (X + 1); u = u * u * (3 - 2 * u); b = cv2.addWeighted(rd(sea[n]), 1 - u, b, u, 0)
    return b
def encode(ns, path):
    h, w = frame(ns[0]).shape[:2]; e = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '30', '-i', '-', '-ss', f'{ns[0] / 30:.4f}', '-i', os.path.dirname(os.path.abspath(__file__)) + '/sound/soundtrack.flac', '-t', f'{len(ns) / 30:.4f}', '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-crf', '15', '-preset', 'slow', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for n in ns: e.stdin.write(frame(n).tobytes())
    e.stdin.close(); assert e.wait() == 0; print(path, len(ns), 'pictures')
runs = []
for n in order:
    if runs and n == runs[-1][-1] + 1: runs[-1].append(n)
    else: runs.append([n])
if mode == 'full': encode(order, OUT)
else:
    for i, r in enumerate(r for r in runs if len(r) > 5): encode(r, OUT.replace('.mp4', f' part {i + 1}.mp4'))
