# joins the pieces: scene 1, an 11-frame hand-over in the castle doorway, then scene 2, with the soundtrack
import subprocess, glob, os, numpy as np, cv2
W, H = int(os.environ['W']), int(os.environ['H']); P = 'out/parts/'; CUT, X = 645, 11
s1 = sorted(glob.glob(P + 's1_*.mp4')); s2 = sorted(glob.glob(P + 's2_*.mp4')); st = lambda f: int(os.path.basename(f)[3:7])
def fr(p):
    q = subprocess.Popen(['ffmpeg','-v','error','-i',p,'-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24','-f','rawvideo','-'], stdout=subprocess.PIPE); n = W*H*3
    while True:
        b = q.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
k1 = max(i for i, f in enumerate(s1) if st(f) <= CUT); a0 = st(s1[k1]); A = [x for f in s1[k1:] for x in fr(f)]
k2 = next(i for i in range(len(s2)) if (st(s2[i+1]) if i+1 < len(s2) else 10**9) >= X) + 1; B = [x for f in s2[:k2] for x in fr(f)]
out = A[:CUT-a0]
for k in range(X):
    u = (k+1)/(X+1); u = u*u*(3-2*u); out.append(cv2.addWeighted(A[CUT-a0+k], 1-u, B[k], u, 0))
out += B[X:]
e = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','15','-preset','medium','-threads','1','-pix_fmt','yuv420p',P+'blend.mp4'], stdin=subprocess.PIPE)
for f in out: e.stdin.write(f.tobytes())
e.stdin.close(); assert e.wait() == 0
open('out/list.txt','w').write(''.join(f"file 'parts/{os.path.basename(f)}'\n" for f in s1[:k1] + [P+'blend.mp4'] + s2[k2:]))
F = 'out/Lanternreach scenes 1 and 2 1080p.mp4'
subprocess.check_call(['ffmpeg','-v','error','-y','-f','concat','-i','out/list.txt','-i','sound/soundtrack.flac','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',F])
n = int(subprocess.check_output(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',F]).decode().strip().strip(','))
print('frames', n, '(should be 1171)', 'size MB', round(os.path.getsize(F)/1e6)); assert n == 1171
