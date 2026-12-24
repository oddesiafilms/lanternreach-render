# renders a run of finished frames:  python frames.py sea|hall FIRST LAST WIDTH HEIGHT SAMPLES OUTDIR [STEP]
import sys, os, subprocess, time, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
import sea, hall
which, a, b, W, H, SPP, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]; step = int(sys.argv[8]) if len(sys.argv) > 8 else 1
os.makedirs(out, exist_ok=True); tmp = f'{ROOT}tmp_{which}_{a}'; os.makedirs(tmp, exist_ok=True); START = -12.9
ss = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, x)))
def blend(t, keys): # eases between the looks set at each moment
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1: u = ss((t - t0) / (t1 - t0)); return [x + (y - x) * u for x, y in zip(v0, v1)]
    return keys[-1][1]
# thin air, its height, sea mist, its height, sky light, moon in the fog, exposure, glow | light on surfaces, light on the owl, strength of the moon
AIR = [(-7.8, [.0027, 66, .0062, 11, 1.9, 2.1, 1.60, 1.30, 1.6, 1.6, 1.7]), (-2.2, [.0015, 60, .011, 9, 2.5, 2.4, 1.92, .90, 1.7, 2.8, 1.8]), (3.0, [.0015, 60, .011, 9, 2.5, 2.4, 1.92, .90, 1.5, 2.8, 2.2]), (7.2, [.0012, 60, .010, 9, 2.3, 2.2, 1.78, .80, 1.1, 2.3, 2.6]), (13.5, [.0012, 60, .010, 9, 2.2, 2.0, 1.70, .70, 1.1, 2.3, 2.6])]
s = reset(W, H, SPP, .025); s.cycles.seed = 1
if which == 'sea': M = sea.materials(); M['sea'] = sea.seamat(); NG = sea.fuse(sea.splashmat()); sea.still(M); BG = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND')
else: M = hall.passage_mats(hall.hmaterials()); hall.still(M); s.cycles.diffuse_bounces = 3; s.cycles.max_bounces = 6
new = []
for f in ([int(x) for x in os.environ['FRAMES'].split()] if os.environ.get('FRAMES') else range(a, b, step)):
    png = f'{out}/{which}_{f:05d}.png'
    if os.path.exists(png): continue
    t0 = time.time(); drop(new); new.clear(); t = f / 30 + (START if which == 'sea' else 0); s.cycles.seed = f * 7 + 1; ex = f'{ROOT}src/{which}/export'; po = f'{ROOT}src/{which}/post'; set_clock(t)
    subprocess.check_call([ex, 'frame', tmp, f'{t:.6f}'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); R, extra = rows(tmp + '/cam.txt'); p, r, u, fw, (hf,) = R[1]; cam = tmp + '/c.cam'; open(cam, 'w').write('\n'.join(' '.join('%.6f' % x for x in q) for q in (p, r, u, fw)) + '\n%.6f\n' % hf)
    if which == 'sea':
        k = blend(t, AIR); BG.inputs[1].default_value = k[8]; bpy.data.objects['moon'].data.energy = sea.MOON * k[10]; subprocess.check_call([po, 'water', f'{t:.6f}', cam, tmp + '/water.bin', str(max(.12, p[1] * .6)), '1300', '1000'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        sea.moving(M, tmp, new); w = sea.water(tmp + '/water.bin', M['sea']); new.append(w); sea.dry(w); sp = sea.splash(tmp + '/beads.bin', NG)
        if sp: new.append(sp)
        if extra[1][0] < .98: sea.hero([bpy.data.objects.get(f'd{m}') for m in (sea.FEATH, sea.CLAW, sea.OEYE)] + [sp], extra[0], r, u, fw, k[9] * (1 - extra[1][0]), new)
        args = [po, 'post', f'{t:.6f}', cam, tmp + '/r.raw', str(W), str(H), tmp + '/o.ppm'] + [f'{x:.6g}' for x in k[:8]] + ['1']
    else: hall.moving(M, tmp, new); args = [po, f'{t:.6f}', cam, tmp + '/r.raw', str(W), str(H), tmp + '/o.ppm', '1.25', '1.2', '2.0']
    t1 = time.time(); camera_moving(R); render_raw(tmp + '/r'); t2 = time.time(); subprocess.check_call(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', tmp + '/o.ppm', png]); print(f'{which} {f}: t={t:.2f} setup {t1 - t0:.0f}s light {t2 - t1:.0f}s air {time.time() - t2:.0f}s', flush=True)
shutil.rmtree(tmp, ignore_errors=True)
