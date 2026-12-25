# out of the window and away: the castle of the opening, seen by the ending's own lens
from star import *
import sea, subprocess
TOUT, BG0 = 94.05, 89.9; OWL = (sea.FEATH, sea.CLAW, sea.OEYE); EWA, EWP = 29.65, np.array([72., 163., -18.45]); EA = OMAZ
AIR_ = [(94.5, [.0012, 60, .010, 9, 2.4, 2.2, 2.05, .80, 1.25, 8.0, 2.8]), (104.5, [.0027, 66, .0062, 11, 1.9, 2.1, 1.60, 1.30, 1.6, 1.6, 1.7])]
def air(t):
    (a, x), (b, y) = AIR_; u = smooth_((t - a) / (b - a)); return [p + (q - p) * u for p, q in zip(x, y)]
def fade(t): return 1 - smooth_((t - 106.3) / 2.1)
def outside(W, H, SPP): # the scene, once
    s = reset(W, H, SPP, .025); s.cycles.seed = 1; bl.PICS.clear(); bl.CLOCKS.clear(); M = sea.materials(); M['sea'] = sea.seamat(); M['NG'] = sea.fuse(sea.splashmat()); sea.still(M); M['BG'] = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND')
    n = 24; hw, y0, ys = 2.26, -2.55, .4; P = [[0, .4, 0]] + [[-hw, y0, 0], [hw, y0, 0]] + [[hw * math.cos(math.pi * i / n), ys + hw * math.sin(math.pi * i / n), 0] for i in range(n + 1)]; P = np.array(P) + EWP + [0, 0, .16]; T = [[0, i, i + 1] for i in range(1, n + 3)] + [[0, n + 3, 1]]; g = G('ourwindow'); M['ourwin'] = mesh('ourwindow', np.concatenate([P, 0 * P], 1).astype(np.float32), np.array(T), g.done(g.emis((1, .55, .22), 2.2)), smooth=False); light('POINT', EWP + [0, 0, 2.2], (1, .60, .30), KL * .12, .8); return M
def outdoor(M, f, t, W, H, SPP, tmp, new, lit=None): # one picture (or, for the window, just its light)
    s = bpy.context.scene; drop(new); new.clear(); s.cycles.seed = f * 7 + 1; set_clock(t); q = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); subprocess.check_call([HERE + 'src/endx', 'frame', tmp, f'{t:.6f}'], **q); R, extra = rows(tmp + '/cam.txt'); p, r, u, fw, (hf,) = R[1]; cam = tmp + '/e.cam'; open(cam, 'w').write('\n'.join(' '.join('%.6f' % x for x in z) for z in (p, r, u, fw)) + '\n%.6f\n' % hf); k = air(t); po = HERE + 'src/endpost'
    M['BG'].inputs[1].default_value = k[8]; bpy.data.objects['moon'].data.energy = sea.MOON * k[10]; M['ourwin'].hide_render = t < 96; subprocess.check_call([po, 'water', f'{t:.6f}', cam, tmp + '/water.bin', str(max(.12, p[1] * .6)), '1300', '1000'], **q); sea.moving(M, tmp, new); w = sea.water(tmp + '/water.bin', M['sea']); new.append(w); sea.dry(w)
    sea.hero([bpy.data.objects.get(f'd{m}') for m in OWL], extra[0], r, u, fw, k[9], new); camera_moving(R); a = p[2] - EWP[2] + EWA; s.camera.data.clip_start = max(.05, (EWA + 13.6 - a) / max(.3, fw[2])) if t < TOUT else .05
    for m in OWL:
        o = bpy.data.objects.get(f'd{m}')
        if o: o.hide_render = t < TOUT # through the window it is drawn with the room
    render_raw(tmp + '/r')
    subprocess.check_call([po, 'post', f'{t:.6f}', cam, tmp + '/r.raw', str(W), str(H), tmp + '/o.ppm'] + [f'{x:.6g}' for x in k[:8]] + ['1', lit or '-', f'{fade(t):.5f}'], **q)
def owl_in(M, tmp, new, t): # the same owl, flying inside the room
    subprocess.check_call([HERE + 'src/endx', 'frame', tmp, f'{t:.6f}'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); v, tr = load(tmp + '/dyn.bin'); vel = np.fromfile(tmp + '/dynv.bin', np.float32).reshape(-1, 3); tr = tr[np.isin(tr[:, 3], OWL)]; p = v[np.unique(tr[:, :3])][:, :3].mean(0)
    s, c = math.sin(EA), math.cos(EA); fw = lambda q: np.stack([q[:, 2] * s + q[:, 0] * c, q[:, 1], q[:, 2] * c - q[:, 0] * s], 1); q = v.copy(); d = v[:, :3] - EWP; x = fw(d); w0 = np.array([OCX + EWA * s, OY + 3.70, OCZ + EWA * c]); q[:, :3] = x + w0
    if 'owlM' not in M: M['owlM'] = sea.materials(owlgeo=True) if False else sea.materials()
    for m in OWL:
        k = tr[tr[:, 3] == m][:, :3]
        if len(k): new.append(mesh(f'd{m}', q.astype(np.float32), k, M['owlM'][m], vel=fw(vel).astype(np.float32)))
    o = w0 + fw((p - EWP)[None])[0]; e = light('AREA', o + [0, 1.6, 0], (.62, .78, 1.0), 9, .8) if False else light('POINT', o + [0, 1.5, 0] - 1.9 * np.array([s, 0, c]), (1.0, .90, .76), 330, .4); new.append(e)
