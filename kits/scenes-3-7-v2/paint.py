# turns a drawn sitter into brushwork: the strokes stay put on the canvas, only their colours move
import numpy as np, cv2, os
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; GH, GW = 512, 384; MAPS = []
def strokes(seed, L, W, n): # for every point, how far to the middle of the dab that covers it
    r = np.random.default_rng(seed); off = np.zeros((GH, GW, 2), np.float32); hgt = np.zeros((GH, GW), np.float32); f = cv2.GaussianBlur(r.normal(size=(GH, GW)).astype(np.float32), (0, 0), 60); f = f / f.std() * 1.1 + .6
    for k in range(n):
        cx, cy = r.uniform(-8, GW + 8), r.uniform(-8, GH + 8); a = f[min(GH - 1, max(0, int(cy))), min(GW - 1, max(0, int(cx)))] + r.normal() * .35; l, w = L * r.uniform(.6, 1.4), W * r.uniform(.7, 1.3); R = int(l + 3); x0, x1, y0, y1 = max(0, int(cx) - R), min(GW, int(cx) + R), max(0, int(cy) - R), min(GH, int(cy) + R)
        if x1 <= x0 or y1 <= y0: continue
        Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); dx, dy = X - cx, Y - cy; u = dx * np.cos(a) + dy * np.sin(a); v = -dx * np.sin(a) + dy * np.cos(a); v = v + .10 * u * u / l * (1 if k % 2 else -1); m = (np.abs(u / l) ** 2.6 + np.abs(v / w) ** 2.6) < 1; o = off[y0:y1, x0:x1]; o[m] = (np.stack([-dx, -dy], -1) * .86)[m]; h = hgt[y0:y1, x0:x1]; h[m] = (.5 + .5 * np.cos(v / w * 7 + k) * .5 + (1 - np.abs(v / w)) * .5)[m]
    return off, hgt
def ready():
    if MAPS: return
    f = HERE + 'data/strokes.npz'
    if os.path.exists(f): z = np.load(f); MAPS.extend((z[f'o{i}'], z[f'h{i}']) for i in range(6)); return
    MAPS.extend([strokes(i, 15, 4.6, 15000) for i in range(3)] + [strokes(10 + i, 6.0, 2.1, 60000) for i in range(3)]); os.makedirs(HERE + 'data', exist_ok=True); np.savez(f, **{f'o{i}': m[0] for i, m in enumerate(MAPS)}, **{f'h{i}': m[1] for i, m in enumerate(MAPS)})
def paint(a, seed, face): # a: linear colours of one frame, h x w x 3; face: (x, y, r) of the head, as parts of the height from the middle
    ready(); h, w = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); s = h / GH; k = seed % 3; g = lambda m: cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR if s > .6 else cv2.INTER_AREA); u, v = (X + .5 - w / 2) / h, (h / 2 - Y - .5) / h; fm = np.clip(1.5 - np.hypot(u - face[0], (v - face[1]) * .85) / face[2] * 1.1, 0, 1)[..., None]; ob, of = cv2.resize(MAPS[k][0], (w, h), interpolation=cv2.INTER_NEAREST) * s, cv2.resize(MAPS[3 + k][0], (w, h), interpolation=cv2.INTER_NEAREST) * s
    sm = lambda o: cv2.remap(a, X + o[..., 0], Y + o[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); b = sm(ob) * (1 - fm) + sm(of) * fm; kp = .30 + .32 * fm; o = b * (1 - kp) + a * kp; hg = (g(MAPS[k][1])[..., None] * (1 - fm) + g(MAPS[3 + k][1])[..., None] * fm); o = o * (.88 + .20 * hg)
    l = o @ np.array([.3, .59, .11], np.float32); o = o * 1.55; o = 1 - np.exp(-o * 1.25); l = o.mean(-1, keepdims=True); o = o * (.62 + .55 * np.clip(l * 2.2, 0, 1)); o = (l + (o - l) * .92) * np.array([1.0, .90, .70], np.float32) + np.array([.0050, .0034, .0016], np.float32); vg = 1 - .55 * np.clip(np.hypot(u * 1.25, v) * 1.55 - .32, 0, 1) ** 1.4; return np.clip(o * vg[..., None], 0, 1).astype(np.float32)
