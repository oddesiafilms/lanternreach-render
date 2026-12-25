# the people in the paintings: invented sitters, dressed, lit like old oil paintings, and alive inside their frames
import sys, os, json, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE + '../scenes-1-2-v2')
import bpy, bl; from mathutils import Matrix, Vector; from bl import G, S, mesh, reset, light, render_raw, drop
Z = np.load(HERE + 'bodies/sitters.npz'); INFO = json.loads(str(Z['info'])); NC = len(INFO); QUADS, PART, TURN, LIP, BR = Z['quads'], Z['part'], Z['turn'], Z['lip'], Z['br']; _P = Z['P0']; _k = ~((PART == 0) & ((np.abs(_P[QUADS][:, :, 0]).max(1) > .105) & (_P[QUADS][:, :, 1].min(1) < .03) | (_P[QUADS][:, :, 1].min(1) < -.075))); QUADS, PART = QUADS[_k], PART[_k]; KEEP, QUADS = np.unique(QUADS, return_inverse=True); QUADS = QUADS.reshape(-1, 4); TURN, LIP, BR = TURN[KEEP], LIP[KEEP], BR[KEEP]; TRI = np.concatenate([QUADS[:, [0, 1, 2]], QUADS[:, [0, 2, 3]]]); TP = np.concatenate([PART, PART])
TB = lambda p: np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1) # to Blender's axes
smooth = lambda x: (lambda q: q * q * (3 - 2 * q))(np.clip(x, 0, 1))
# ---- who wears what
HAIRC = ((.022, .015, .011), (.070, .034, .017), (.20, .068, .024), (.34, .20, .085), (.23, .205, .18), (.50, .47, .42), (.036, .020, .013))
CLOTH = ((.030, .046, .110), (.020, .066, .042), (.014, .013, .015), (.105, .056, .028), (.29, .165, .048), (.085, .024, .068), (.080, .105, .140), (.018, .080, .092), (.36, .30, .22), (.092, .088, .032), (.23, .012, .018), (.20, .062, .024), (.044, .032, .028), (.046, .072, .160))
INNER = ((.50, .44, .35), (.24, .012, .018), (.018, .015, .017), (.32, .19, .064), (.46, .41, .36), (.11, .085, .066), (.038, .058, .11)); SKINS = {0: ((.62, .40, .29), (.56, .35, .245), (.66, .46, .35)), 1: ((.215, .112, .070), (.145, .074, .048), (.30, .165, .105)), 2: ((.56, .375, .245), (.50, .32, .20), (.60, .42, .29))}
def design(c):
    r = np.random.default_rng(c * 97 + 11); I = INFO[c]; fem, old = I['fem'], I['old']; d = dict(c=c, fem=fem, old=old); d['skin'] = SKINS[I['race']][c % 3]
    d['hair'] = [1, 4, 1, 5, 6, 2][(c * 5 + c // 6) % 6] if fem else ([0, 3, 7, 1, 0, 7][(c * 3 + c // 5) % 6] if old > .5 else [0, 1, 0, 3, 1, 0][(c * 3 + c // 5) % 6]) # 0 short 1 long 2 gathered up 3 curls 4 long waves 5 plaited crown 6 curls long 7 balding
    d['hat'] = [0, 1, 0, 2, 0, 4, 0, 3, 1, 0, 6, 0, 2, 0, 5, 1][(c * 7 + c // 16) % 16]; # 1 pointed hat 2 beret 3 skullcap 4 veil 5 turban 6 circlet
    if fem and d['hat'] == 3: d['hat'] = 4
    if not fem and d['hat'] == 4: d['hat'] = 1
    d['beard'] = 0 if fem else [0, 3, 1, 2, 0, 3, 4, 1][(c * 3 + 1) % 8] if old > .35 else [0, 1, 0, 4][c % 4] # 1 short 2 pointed 3 long and full 4 moustache
    d['collar'] = [0, 1, 2, 3, 4, 2, 1, 5][(c * 5 + c // 8) % 8] # 0 plain 1 ruff 2 broad white 3 fur 4 tall 5 scarf
    d['chain'] = r.random() < .42; d['robe'] = CLOTH[[0, 2, 1, 3, 10, 6, 5, 12, 4, 7, 2, 9, 13, 8, 1, 11, 0, 2, 3, 6, 12, 10, 7, 5][(c * 5 + c // 24) % 24]]; d['inner'] = INNER[(c * 3 + c // 7) % 7]; d['cut'] = c % 4; d['hc'] = HAIRC[4 + c % 2] if old > .72 else HAIRC[[0, 1, 3, 6, 2, 1, 0][c % 7]] if old > .3 else HAIRC[[1, 3, 0, 2, 6][c % 5]]; d['iris'] = ((.10, .055, .025), (.13, .19, .22), (.10, .13, .07), (.05, .028, .016))[(c * 3 + c // 4) % 4] if I['race'] == 0 else (.045, .024, .014)
    d['bg'] = (c * 5 + c // 6) % 6; d['high'] = .50 + .13 * r.random() + (.12 if d['hat'] == 1 else 0); d['body'] = (-1 if r.random() < .5 else 1) * r.uniform(.10, .62); d['ox'] = r.uniform(-.02, .02); d['seed'] = c; d['wide'] = (.90 if fem else 1.04) + .06 * I['fat']; return d
# ---- shapes: everything is in metres from the pit of the neck, y up, z towards the painter
RK = np.array([[.066, .070, .046, .016], [.098, .092, .022, -.022], [.158, .112, -.022, -.068], [.208, .134, -.078, -.130], [.240, .150, -.160, -.212], [.258, .162, -.300, -.340], [.272, .172, -.520, -.540]])
def rings(s): # shoulders under cloth, s from the neck (0) down (1)
    x = np.clip(s, 0, 1) * 6; i = np.minimum(5, x.astype(int)); f = (x - i)[..., None]; g = lambda k: RK[np.clip(k, 0, 6)]; return .5 * ((2 * g(i)) + (g(i + 1) - g(i - 1)) * f + (2 * g(i - 1) - 5 * g(i) + 4 * g(i + 1) - g(i + 2)) * f ** 2 + (3 * g(i) - g(i - 1) - 3 * g(i + 1) + g(i + 2)) * f ** 3)
def drape(s, ph, wide, off=0, fold=1, seed=0): # a point on the robe
    q = rings(s); c, sn = np.cos(ph), np.sin(ph); e = 2 / 2.35; X = np.sign(sn) * np.abs(sn) ** e; Zc = np.sign(c) * np.abs(c) ** e; am = fold * .012 * smooth((s - .22) / .5); w = np.sin(ph * 17 + 2.2 * np.sin(ph * 3 + seed) + 3 * s + seed) * .55 + np.sin(ph * 29 + 3 * np.sin(ph * 2 + seed * 2) - 5 * s) * .30 + np.sin(ph * 7 + 9 * s + seed) * .5
    d = off + am * w; a, b = q[..., 0] * (1 + (wide - 1) * smooth(s / .4)) + d, q[..., 1] + d; y = q[..., 2] + (q[..., 3] - q[..., 2]) * c * c + (d - off) * .2 + off * .6; return np.stack([a * X, y, b * Zc - .012], -1)
def grid(P, uv, close=False): # a sheet of points into a mesh
    P = np.asarray(P, float); uv = np.broadcast_to(uv, P.shape); n, m = P.shape[:2]; V = np.concatenate([P.reshape(-1, 3), uv.reshape(-1, 3)], 1); i, j = np.meshgrid(np.arange(n - 1), np.arange(m - (0 if close else 1)), indexing='ij'); a = i * m + j; b = i * m + (j + 1) % m; return V, np.concatenate([np.stack([a, b, b + m], -1).reshape(-1, 3), np.stack([a, b + m, a + m], -1).reshape(-1, 3)])
def join(*L):
    V, T_, k = [], [], 0
    for v, t in L: V.append(v); T_.append(t + k); k += len(v)
    return np.concatenate(V), np.concatenate(T_)
def tube(P, r, n=8, id_=0): # along a line of points
    P = np.asarray(P, float); r = np.broadcast_to(r, len(P)); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; up = np.where(np.abs(t[:, 1:2]) > .9, [[1., 0, 0]], [[0, 1., 0]]); a = np.cross(up, t); a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9; b = np.cross(t, a); th = np.arange(n) * 2 * np.pi / n; Q = P[:, None] + (a[:, None] * np.cos(th)[None, :, None] + b[:, None] * np.sin(th)[None, :, None]) * r[:, None, None]; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); uv = np.stack(np.broadcast_arrays(L[:, None], th[None] / 6.283, id_), -1); return grid(Q, uv, True)
def ballm(p, r, n=8, id_=0): a = np.linspace(0, np.pi, n)[:, None]; b = np.arange(n) * 2 * np.pi / n; r = np.broadcast_to(r, 3); Q = np.stack(np.broadcast_arrays(p[0] + r[0] * np.sin(a) * np.cos(b), p[1] + r[1] * np.cos(a), p[2] + r[2] * np.sin(a) * np.sin(b)), -1); return grid(Q, np.stack(np.broadcast_arrays(a, b, id_), -1), True)
def put(name, vt, mat, low=None): # low: nothing is needed below the frame
    v, t = vt
    if low is not None: t = t[v[t][:, :, 1].max(1) > low]
    o = mesh(name, v.astype(np.float32), t.astype(np.int32), mat); me = o.data; bpy.data.objects.remove(o); u = np.unique(t); a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', v[u, :3].astype(np.float32).ravel()); return me
class Skull: # a smooth head under the hair
    def __init__(k, P, m): s = P[(TURN > .97) & (P[:, 1] > m[0][1] + .02)]; k.top = m[5][1]; k.a = np.percentile(np.abs(s[:, 0]), 98); z0, z1 = np.percentile(s[:, 2], [1, 97]); k.c = np.array([0, k.top - .108, (z0 + z1) / 2]); k.r = np.array([k.a, .108, (z1 - z0) / 2])
    def at(k, th, ph, off=0): # th from the crown down, ph round from the face
        r = k.r + off; return k.c + np.stack([r[0] * np.sin(th) * np.sin(ph), r[1] * np.cos(th), r[2] * np.sin(th) * np.cos(ph)], -1)
    def out(k, p, off): # pushes points out of the head
        q = (p - k.c) / (k.r + off); l = np.linalg.norm(q, axis=-1, keepdims=True); return np.where((l < 1) & (p[..., 1:2] > k.c[1] - .10), k.c + q / np.maximum(l, 1e-6) * (k.r + off), p)
# ---- hair and beards, strand by strand
def strands(d, P, m, N, rng):
    sk = Skull(P, m); t = TRI[TP == 0]; A = P[t]; cen = A.mean(1); ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); nr = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-12; tn = TURN[t].mean(1); ey, mo, jw = (m[0] + m[1]) / 2, m[2], m[3]; ax = np.abs(cen[:, 0]); out = []
    def roots(w, n):
        w = w * ar
        if w.sum() <= 0: return None
        i = rng.choice(len(t), n, p=w / w.sum()); u = rng.random((n, 2)); f = u.sum(1) > 1; u[f] = 1 - u[f]; a = A[i]; return a[:, 0] + (a[:, 1] - a[:, 0]) * u[:, :1] + (a[:, 2] - a[:, 0]) * u[:, 1:], nr[i]
    def grow(R, n, L, flow, grav, curl=0, freq=60, clump=.5, NP=9, shape=None, thick=.00055, off=.003, taper=.35, group=24):
        p, dr = R; M_ = len(p); L = L * (.8 + .4 * rng.random(M_)); st = (L / (NP - 1))[:, None]; q = np.zeros((M_, NP, 3)); q[:, 0] = p; v = dr.copy(); g = rng.choice(M_, max(1, M_ // group), replace=False); own = g[np.argmin(((p[:, None] - p[None, g]) ** 2).sum(-1), 1)]; 
        for k in range(1, NP):
            f = flow(q[:, k - 1], k / (NP - 1)); v = v * .55 + f * .55 + np.array([0, -1., 0]) * (grav * k / NP); v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-9; q[:, k] = sk.out(q[:, k - 1] + v * st, off + .010 * rng.random((M_, 1)) * min(1, k / 2)); y = q[:, k]; s_ = np.clip((np.hypot(y[:, 0], y[:, 2] + .012) - .10) / .11, 0, 1); lay = .035 - .115 * s_ ** 1.5; low = y[:, 1] < lay; y[low, 1] = lay[low] + .004 # lies on the shoulders
        ph = own * 1.7; w = np.linspace(0, 1, NP)[None, :]; 
        if curl: a = ph[:, None] + w * L[:, None] * freq; q += np.stack([np.cos(a), np.sin(a * .9 + 1), np.sin(a)], -1) * curl * np.sqrt(w)[..., None]
        k_ = clump * w[..., None] ** 1.3; q = q * (1 - k_) + (q[own] + (q[:, :1] - q[own][:, :1]) * .35) * k_; r = np.broadcast_to(thick * (1 - (1 - taper) * w ** 2), (M_, NP)); out.append((q, r))
    fwd = cen[:, 2] - sk.c[2]; hl = sk.top - (.052 if d['fem'] else .046 + .022 * d['old']); line = hl - np.clip(ax - .035, 0, 1) * 1.1 - np.clip(-fwd, 0, 1) * 9; scalp = (tn > .75) * smooth((cen[:, 1] - line) / .012) * (cen[:, 1] > ey[1] - .055); h = d['hair']; hat = d['hat']; fl_back = lambda p, w: np.stack([(p[:, 0] - .02 * (1 if d['seed'] % 2 else -1)) * 7, -.10 - w * .8 + 0 * p[:, 1], -np.ones(len(p)) * .9], 1)
    if h == 7: scalp = scalp * (cen[:, 1] < sk.top - .062) # bald on top
    part = .018 * (1 if d['seed'] % 2 else -1); 
    def side(p, w): # over the skull from the parting, then straight down
        n = (p - sk.c) / sk.r; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; f = np.stack([np.sign(p[:, 0] - part) * (.9 if w < .35 else .05), np.full(len(p), -.35 - 1.3 * w), np.full(len(p), -.30 + .10 * w)], 1); return f - n * np.clip((f * n).sum(1, keepdims=True), 0, 9) * (p[:, 1:2] > sk.c[1] - .06) * .9 - np.array([1., 0, 0]) * np.clip(np.abs(p[:, :1]) - (sk.a + .030), 0, 1) * np.sign(p[:, :1]) * 14 * (p[:, 1:2] > .02)
    bun = sk.at(np.array(.62), np.array(np.pi), .010)
    if hat == 4: scalp = scalp * (cen[:, 2] > sk.c[2] + .02)
    if h in (0, 7): grow(roots(scalp, N), N, .050 if h == 0 else .040, fl_back, .5, .0025, 90, .45, 7, thick=.0005)
    elif h in (1, 4): grow(roots(scalp, N), N, (.40 if d['fem'] else .22), side, 1.5, .009 if h == 4 else .003, 34, .55, 14, off=.007)
    elif h in (3, 6): grow(roots(scalp, N), N, .11 if h == 3 else .26, (lambda p, w: (lambda q: q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-9))(p - sk.c) * (1 - .5 * w)) if h == 3 else side, .55 if h == 3 else 1.2, .014, 120, .75, 14, off=.012)
    elif h in (2, 5): grow(roots(scalp, N), N, .150, (lambda p, w: (lambda q, n: q - n * np.clip((q * n).sum(1, keepdims=True), 0, 9))((bun - p) / (np.linalg.norm(bun - p, axis=1, keepdims=True) + 1e-9), (lambda a: a / np.linalg.norm(a, axis=1, keepdims=True))((p - sk.c) / sk.r))), 0, .0012, 60, .35, 10, off=.003)
    if h in (2, 5) and hat in (0, 6): # gathered at the back of the crown
        q = rng.normal(size=(N // 4, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True); c0 = sk.at(np.array(.62), np.array(np.pi), .030); a = np.linspace(0, 2.4, 9)[None, :]; ax_ = np.cross(q, rng.normal(size=q.shape)); ax_ /= np.linalg.norm(ax_, axis=1, keepdims=True); W = q[:, None] * np.cos(a)[..., None] + np.cross(ax_, q)[:, None] * np.sin(a)[..., None]; out.append((c0 + W * .044 * (.9 + .12 * rng.random((len(q), 1, 1))), np.full(W.shape[:2], .0006)))
    b = d['beard']; front = (cen[:, 2] > jw[2] - .075) * (tn > .55) * (np.linalg.norm((cen - mo) * [1, 1.6, .6], axis=1) > .021); under = cen[:, 1] < mo[1] + .010; jawm = front * (smooth((mo[1] + .002 + np.clip(ax - .030, 0, 1) * .95 - cen[:, 1]) / .012)) * smooth((cen[:, 1] - (jw[1] - .035)) / .015); mus = (np.abs(cen[:, 1] - (mo[1] + .017)) < .0085) * (ax < .034) * (cen[:, 2] > mo[2] - .035)
    dn = lambda p, w: np.stack([-p[:, 0] * (1 + 3 * w), -1.0 + 0 * p[:, 0], .42 - .5 * w + 0 * p[:, 0]], 1)
    if b in (1, 2, 3):
        if b == 2: jawm = jawm * (ax < .030)
        n = N // 2; grow(roots(jawm, n), n, {1: .026, 2: .060, 3: .19}[b], dn, .7, {1: .0015, 2: .002, 3: .006}[b], 70, .6, 11, thick=.0005, off=-.03, group=30)
    if b: n = N // 10; grow(roots(mus * 1., n), n, .036 if b != 3 else .06, lambda p, w: np.stack([np.sign(p[:, 0]) * (1.1 - .3 * w), -.55 - .5 * w + 0 * p[:, 0], .5 - .4 * w + 0 * p[:, 0]], 1), .3, .001, 60, .4, 7, thick=.00045, off=-.03)
    brow = []; w = (BR[t].mean(1) > .60) * (tn > .9) * (ax > .012) * (ax < .054) * 1.; e = m[0]; arch = e[1] + .0215 + .10 * np.clip(ax - .018, 0, 1) - 6.5 * np.clip(ax - .036, 0, 1) ** 2 * 10 * .4; w = (np.abs(cen[:, 1] - arch) < (.0026 if d['fem'] else .0040) - .06 * np.clip(ax - .03, 0, 1)) * (ax > .012) * (ax < .052) * (cen[:, 2] > ey[2] - .03) * (tn > .9) * 1.; R = roots(w, max(60, N // (40 if d['fem'] else 26))); sv, out = out, []
    if R is not None: 
        p, nn = R; NP = 4; q = np.zeros((len(p), NP, 3)); s_ = np.sign(p[:, 0]); dirn = np.stack([s_ * 1., .35 - 14 * np.clip(np.abs(p[:, 0]) - .022, 0, 1), -.25 * np.ones(len(p))], 1) + nn * .35; dirn /= np.linalg.norm(dirn, axis=1, keepdims=True)
        for k in range(NP): q[:, k] = p + nn * .0006 + dirn * .0095 * (1 + d['old'] * .5) * k / (NP - 1)
        brow.append((q, np.full((len(p), NP), .00036)))
    return sk, sv, brow
def curves(name, L, mat, thin=1):
    L = [x for x in L if len(x[0])]; 
    if not L: return None
    h = bpy.data.hair_curves.new(name); h.add_curves([q.shape[1] for q, r in L for _ in range(len(q))]); P = np.concatenate([TB(q).reshape(-1, 3) for q, r in L]).astype(np.float32); R = np.concatenate([r.reshape(-1) for q, r in L]).astype(np.float32) * thin; h.points.foreach_set('position', P.ravel()); a = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', R); h.materials.append(mat); return h
# ---- paint
def attr(g, name): a = g.t.nodes.new('ShaderNodeAttribute'); a.attribute_name = name; return S(g, a.outputs['Vector'])
def split(g, v): x = g.t.nodes.new('ShaderNodeSeparateXYZ'); g.put(x.inputs[0], v); return [S(g, x.outputs[i]) for i in range(3)]
def mats(d, m):
    M = {}; c = d['c']; e, e2, mo = m[0], m[1], m[2]; old = d['old']
    g = G(f'skin{c}'); P = attr(g, 'rest'); x, y, z = split(g, P); ax = x.abs(); mk = attr(g, 'mask'); lip, lid, _ = split(g, mk); f = g.noise(P, 26, 5, .6); f2 = g.noise(P, 90, 3, .6); col = np.array(d['skin']); base = g.mul(tuple(col), (.80 + .40 * f)); blob = lambda px, py, r: (1 - (((ax - px) * (ax - px) + (y - py) * (y - py)).sqrt() / r)).sat(); red = (blob(.042, mo[1] + .034, .036) * .8 + blob(0, mo[1] + .038, .020) * z.gt(.10) * .9 + blob(0, .004, .026) * .35).sat(); ruddy = tuple(col * [1.12, .62, .52]); base = g.mix(base, ruddy, red * (.42 + .25 * (c % 3 == 0))); base = g.mix(base, tuple(col * [.62, .50, .50]), (blob(e[0], e[1] - .002, .026) * .30 + lid * .35).sat()); base = g.mix(base, tuple(col * ([.72, .34, .32] if d['fem'] else [.70, .44, .40])), lip.step(.22, .60) * .85)
    if not d['fem'] and old < .8: base = g.mix(base, tuple(col * [.62, .60, .64]), (((mo[1] + .016 - y) / .03).sat() * ax.lt(.075) * z.gt(.03) * (y + .02).sat()._m('GREATER_THAN', 0)) * .22)
    wr = ((y * 330 + g.noise(P, 14, 2) * 5).sin() * ((y - e[1] - .032) / .012).sat() * (1 - ax / .055).sat()) * old; h = f * .0012 + f2 * .0006 * (.4 + old) + wr * .0005; M['skin'] = g.done(g.pbr(base, .46 + .14 * f, g.bump(h, 1, .8), spec=.42))
    g = G(f'eye{c}'); q = attr(g, 'rest'); x, y, z = split(g, q); r = (x * x + y * y).sqrt(); an = y._m('ARCTAN2', x); front = z.gt(0); ir = front * (1 - r.step(.46, .52)); pu = front * (1 - r.step(.17, .21)); col_ = g.mix(g.mul((.44, .385, .33), .85 + .3 * g.noise(q, 4, 3)), g.mul(d['iris'], (.55 + .9 * g.noise(g.vec(an * 3, r * 2, 0), 5, 3)) * (1 - .6 * r.step(.38, .50))), ir); col_ = g.mix(col_, (.004, .003, .003), pu); col_ = g.mul(col_, 1 - .45 * y.step(.15, .75)); M['eye'] = g.done(g.pbr(col_, .08, None, spec=.7))
    g = G(f'teeth{c}'); M['teeth'] = g.done(g.pbr((.42, .35, .25), .3)); g = G(f'tongue{c}'); M['tongue'] = g.done(g.pbr((.25, .06, .05), .4))
    def cloth(nm, colr, kind, seed=0): # 0 wool 1 velvet 2 silk 3 brocade 4 linen
        g = G(nm); u, v, a = g.u, g.vv, g.ax; P = attr(g, 'rest'); f = g.noise(P, 9, 5, .6); w = g.noise(P, 160, 2); c_ = g.mul(colr, .72 + .55 * f + .12 * w); met = 0; ro = {0: .85, 1: .7, 2: .36, 3: .5, 4: .8}[kind]
        if kind == 3: k = g.noise(g.vec(((u * 5.09).frac() - .5).abs() * 3, (v * 9).frac() * 1.4, seed), 3.2, 2, .4); fig = (k - .5).abs().step(.055, .02); c_ = g.mix(c_, (.34, .20, .066), fig * .8); met = fig * .6
        if kind == 4: c_ = g.mul(c_, 1 - .30 * v.step(.90, .94) * (g.noise(g.vec(u * 60, v * 60, 1), 1, 1).gt(.55)))
        return g, c_, ro, met, w
    g, c_, ro, met, w = cloth(f'robe{c}', d['robe'], [0, 1, 3, 2][(c * 3 + 1) % 4], c); P = attr(g, 'rest'); x, y, z = split(g, P)
    if d['cut'] in (0, 1, 3): wd = (.012 + (-(y + .02)).sat() * (.42 if d['cut'] == 0 else .20 if d['cut'] == 1 else .0)); op = x.abs() - wd; inn = op.lt(0) * z.gt(0); f = g.noise(P, 12, 4); c2 = g.mul(d['inner'], (.7 + .5 * f) * (.80 + .20 * (x * 300 + f * 6).sin())); tr = (op.abs() - .0).abs().lt(.0075) * z.gt(0); but = (((y * 26).frac() - .5).abs() / 26).lt(.0075) * x.abs().lt(.0075) * z.gt(0); c_ = g.mix(c_, c2, inn); gold = tr.max(but * (d['cut'] != 0)); c_ = g.mix(c_, (.42, .25, .080), gold); met = gold * .85 if isinstance(met, (int, float)) else met.max(gold * .85); h = w * .0004 + gold * .0025
    else: h = w * .0004
    M['robe'] = g.done(g.pbr(c_, ro, g.bump(h, 1, .9), spec=.35, metal=met, sheen=.4 if (c * 3 + 1) % 4 in (0, 1) else 0)); g, c_, ro, met, w = cloth(f'linen{c}', (.60, .55, .47), 4); M['linen'] = g.done(g.pbr(c_, .8, g.bump(w * .0005, 1, .8), spec=.25)); hc = d['robe'] if c % 3 else (.022, .019, .021); g, c_, ro, met, w = cloth(f'hat{c}', hc, 1); M['hat'] = g.done(g.pbr(c_, .75, g.bump(w * .0008, 1, .8), spec=.3, sheen=.4)); g, c_, ro, met, w = cloth(f'veil{c}', ((.52, .47, .40), (.030, .027, .030), (.16, .14, .13), (.20, .035, .035))[(c // 3) % 4], 0); M['veil'] = g.done(g.pbr(c_, .75, g.bump(w * .0005, 1, .8), spec=.25)); g, c_, ro, met, w = cloth(f'tur{c}', ((.50, .42, .30), (.24, .030, .028), (.055, .095, .16))[(c // 2) % 3], 2); M['turban'] = g.done(g.pbr(c_, .5, g.bump(w * .0005, 1, .8), spec=.35))
    g = G(f'gold{c}'); f = g.noise(g.P, 9, 4); M['gold'] = g.done(g.pbr(g.mul((.62, .38, .125), .6 + .7 * f), .26, None, metal=.9)); g = G(f'gem{c}'); M['gem'] = g.done(g.pbr(((.35, .010, .016), (.010, .16, .07), (.014, .04, .30), (.30, .02, .24))[c % 4], .06, None, spec=.9))
    def hairm(nm, col): g = G(nm); hi = g.t.nodes.new('ShaderNodeHairInfo'); r = S(g, hi.outputs['Random']); a = g.t.nodes.new('ShaderNodeBsdfHair'); a.component = 'Reflection'; a.inputs['RoughnessU'].default_value = .32; a.inputs['RoughnessV'].default_value = .6; g.put(a.inputs['Color'], g.mul(tuple(min(1, q * 1.4 + .05) for q in col), .5 + .7 * r)); b = g.t.nodes.new('ShaderNodeBsdfDiffuse'); g.put(b.inputs['Color'], g.mul(tuple(q * 1.25 for q in col), .55 + .9 * r)); return g.done(g.mixs(S(g, b.outputs[0]), S(g, a.outputs[0]), .32))
    M['hair'] = hairm(f'hair{c}', d['hc']); M['brow'] = hairm(f'brow{c}', tuple(.75 * q for q in d['hc'])); M['fur'] = hairm(f'fur{c}', ((.050, .028, .016), (.50, .46, .39), (.020, .016, .014))[c % 3]); return M
# the painted ground behind each sitter gives its own light, so no shadow falls on it
def ground(d):
    g = G(f'ground{d["c"]}'); u, v = g.u, g.vv; c = d['c']; k = d['bg']; P = g.vec(u, v, c * 3.7); f = g.noise(P, 3.2, 6, .62, .4); f2 = g.noise(g.vec(u * 2 + v, v * 5 - u * 2, c), 4, 5, .65, .8); gl = (1 - ((u + .10) * (u + .10) * 3.2 + (v - .14) * (v - .14) * 1.9).sqrt()).sat(); A = ((.060, .038, .022), (.030, .038, .030), (.100, .010, .014), (.030, .034, .048), (.075, .052, .026), (.022, .050, .036))[k]
    col = g.mul(A, (.42 + 1.25 * gl * gl) * (.60 + .55 * f + .35 * f2))
    if k == 2 or k == 5: fold = ((u * 15 + (v * 2.2 + c).sin() * .9 + f * 1.4).sin() * .5 + .5); col = g.mul(col, .35 + .95 * fold) # a hanging curtain
    if k == 3: # an open window on the evening
        X, Y = u - (.27 if c % 2 else -.27), v - .10; inn = (X.abs()).lt(.135) * Y.gt(-.22) * (Y - .16 + (X * X) * 6).lt(.10); hill = (g.noise(g.vec(u * 3, c, 0), 2, 4) * .20 - .20); sky = g.mix(g.mix((.36, .22, .11), (.085, .115, .155), ((Y + .12) * 3.6 + (f - .5) * .8).sat()), (.030, .040, .034), Y.lt(hill)); bar = (X.abs().lt(.007)).max((Y - .02).abs().lt(.006)); col = g.mix(col, g.mul(sky, (1 - bar * .85) * (.7 + .5 * f2)), inn); fr = ((X.abs() - .145).abs().lt(.012) * Y.gt(-.23) * Y.lt(.12)); col = g.mul(col, 1 - .45 * fr)
    return g.done(g.emis(col, 1.0))
# ---- one sitter, ready to be set in any number of frames
class Sitter:
    def __init__(k, c, N=8000, thin=1):
        k.d = d = design(c); rng = np.random.default_rng(c + 500); k.P = Z[f'P{c}'][KEEP].astype(np.float64); k.m = m = Z[f'marks{c}'].astype(np.float64); k.del_ = {n: Z[f'{n}{c}'][KEEP].astype(np.float64) for n in ('blink', 'speak', 'smile', 'purse', 'brow')}; M = k.M = mats(d, m); sk, hair, brow = strands(d, k.P, m, N, rng); k.sk = sk; k.pivot = np.array([0, m[4][1] - .035, m[4][2] - .010]); w = d['wide']; k.torso, k.head = [], []
        lid = np.linalg.norm(k.del_['blink'], axis=1); k.lid = lid / lid.max(); k.eyes = [np.unique(QUADS[PART == p]) for p in (1, 2)]; k.ec = [k.P[i].mean(0) for i in k.eyes]; k.er = [np.linalg.norm(k.P[i] - e, axis=1).max() for i, e in zip(k.eyes, k.ec)]
        k.top = m[5][1] + (.20 if d['hat'] == 1 else .05); low = k.top + .035 - d['high'] - .07; ph = np.linspace(-np.pi, np.pi, 180, endpoint=False); s = np.linspace(0, 1, 46)[:, None]; robe = drape(np.broadcast_to(s, (46, 180)), np.broadcast_to(ph, (46, 180)), w, .004, 1, c); k.torso.append(put('robe', grid(robe, np.stack(np.broadcast_arrays(ph / 6.283, s, 0.), -1), True), M['robe'], low)); col = d['collar']
        if col == 1: # a pleated ruff
            a = np.linspace(-np.pi, np.pi, 420, endpoint=False); r = np.linspace(0, 1, 7)[:, None]; R = .070 + r * (.082 if d['fem'] else .070); wv = np.sin(a * 24) * .0145 * smooth(r * 2.5); y = .040 + .020 * r - .030 * r * np.cos(a) + wv; k.torso.append(put('ruff', join(*[grid(np.stack([R * np.sin(a) * 1.05, y + o, R * np.cos(a) * 1.02 - .004], -1), np.stack(np.broadcast_arrays(a / 6.283, r, 0.), -1), True) for o in (0, .004)]), M['linen']))
        if col == 2: s2 = np.linspace(.02, 1, 16)[:, None]; k.torso.append(put('fall', grid(drape(np.broadcast_to(s2 * .40, (16, 180)), np.broadcast_to(ph, (16, 180)), w, .013, 0, c) + np.stack(np.broadcast_arrays(0., .006 * np.sin(ph * 26) * s2 ** 4 * .5, 0.), -1), np.stack(np.broadcast_arrays(ph / 6.283, s2, 0.), -1), True), M['linen']))
        if col == 3: n = N // 2; a = rng.uniform(-np.pi, np.pi, n); s_ = rng.uniform(.06, .36, n) + .14 * np.exp(-(a / .5) ** 2) * rng.random(n); p0 = drape(s_, a, w, .010, 0, c); nn = np.stack([np.sin(a), .55 * np.ones(n), np.cos(a)], 1) + rng.normal(size=(n, 3)) * .35; nn /= np.linalg.norm(nn, axis=1, keepdims=True); t_ = np.linspace(0, 1, 5)[None, :, None]; q = p0[:, None] + nn[:, None] * t_ * .030 + np.array([0, -1, 0]) * t_ ** 2 * .017; k.fur = curves('fur', [(q, np.full(q.shape[:2], .0007))], M['fur'], thin); k.torso.append(k.fur)
        if col == 4: r = np.linspace(0, 1, 8)[:, None]; R = .068 + .020 * r ** 2; y = .028 + r * (.052 - .032 * np.cos(ph) ** 2 * (np.cos(ph) > 0)); k.torso.append(put('tall', join(*[grid(np.stack([(R + o) * np.sin(ph), np.broadcast_to(y, (8, 180)), (R + o) * np.cos(ph) * 1.04 - .006], -1), np.stack(np.broadcast_arrays(ph / 6.283, r, 0.), -1), True) for o in (0, .004)]), M['robe']))
        if col in (0, 5): # soft linen, or a wound scarf
            L = [tube(np.stack([(.070 + .008 * i) * np.sin(ph), .030 + .017 * i * (-1 if i % 2 else 1) * .6 + .010 * np.sin(ph * 2 + i) - .016 * np.cos(ph), (.072 + .008 * i) * np.cos(ph) - .006], 1), (.017 if col == 5 else .008) + .004 * np.sin(ph * 9 + i), 10, i) for i in range(3 if col == 5 else 1)]; k.torso.append(put('scarf', join(*L), M['turban'] if col == 5 else M['linen']))
        if d['chain'] and col != 5:
            a = np.linspace(-1.45, 1.45, 60); s_ = .30 + .33 * np.cos(a / 1.45 * np.pi / 2) ** 1.5; p = drape(s_, a, w, .013, 1, c); k.torso.append(put('chain', join(*[ballm(q, .0062 if i % 5 else .0095, 7, i) for i, q in enumerate(p)]), M['gold'])); q = drape(np.array([.70]), np.array([0.]), w, .017, 1, c)[0]; k.torso.append(put('medal', join(ballm(q, (.021, .024, .006), 14)), M['gold'])); k.torso.append(put('stone', ballm(q + [0, 0, .005], (.009, .011, .006), 12), M['gem']))
        hh = d['hat']; th = np.linspace(-np.pi, np.pi, 96, endpoint=False); tilt = .16
        if hh == 1: # a tall soft pointed hat, a little battered
            r = np.linspace(0, 1, 26)[:, None]; H = .30 + .05 * (c % 3); R = (sk.a + .012) * (1 - r) ** .92 + .003 + .006 * np.sin(r * 22 + c) * (1 - r); bend = r ** 2; X = R * np.sin(th) + bend * .075 * (1 if c % 2 else -1); Zz = R * 1.18 * np.cos(th) - bend * .06; Y = r * H + .004 * np.sin(th * 3 + r * 17); b = np.linspace(0, 1, 9)[:, None]; RB = (sk.a + .010) + b * .092; BX = RB * np.sin(th); BZ = RB * 1.10 * np.cos(th); BY = -.018 * b ** 2 + .016 * b * np.sin(th * 2 + c) + .010 * b * np.sin(th * 5 + 2 * c); uv = lambda q: np.stack(np.broadcast_arrays(th / 6.283, q, 0.), -1); o = sk.c + [0, .046, -.006]; Rx = lambda p: np.stack([p[..., 0], p[..., 1] * math.cos(tilt) + p[..., 2] * math.sin(tilt), p[..., 2] * math.cos(tilt) - p[..., 1] * math.sin(tilt)], -1) + o
            k.head.append(put('cone', join(grid(Rx(np.stack(np.broadcast_arrays(X, Y, Zz), -1)), uv(r), True), grid(Rx(np.stack(np.broadcast_arrays(BX, BY, BZ), -1)), uv(b), True), grid(Rx(np.stack(np.broadcast_arrays(BX, BY - .004, BZ), -1)), uv(b), True)), M['hat'])); bd = np.linspace(0, 1, 4)[:, None]; k.head.append(put('band', grid(Rx(np.stack(np.broadcast_arrays((sk.a + .015 - bd * .010) * np.sin(th), .004 + bd * .026, (sk.a + .015 - bd * .010) * 1.18 * np.cos(th)), -1)), uv(bd), True), M['gold']))
        if hh == 2: # a wide velvet beret
            a = np.linspace(.0, np.pi, 24)[:, None]; sg = 1 if c % 2 else -1; X = .138 * np.sin(a) ** .8 * np.sin(th); Zz = .132 * np.sin(a) ** .8 * np.cos(th) - .012; Y = .040 * np.cos(a) * (1 + .25 * np.sin(th * 5 + c)) - .28 * X * sg - .10 * Zz * -1; o = sk.c + [.014 * sg, .082, 0]; k.head.append(put('beret', join(grid(np.stack(np.broadcast_arrays(X, Y, Zz), -1) + o, np.stack(np.broadcast_arrays(th / 6.283, a / 3.2, 0.), -1), True)), M['hat'])); k.head.append(put('bband', tube(sk.at(np.full(97, 1.03), np.linspace(-np.pi, np.pi, 97), .009), .009, 8), M['hat']))
            if c % 3: n = 500; t0 = rng.random(n); s0 = np.sign(rng.random(n) - .5); base = o + np.array([.10 * sg, .015, .03]); spine = lambda q: base + np.stack([sg * (.02 * q - .10 * q ** 2), .13 * np.sin(q * 1.5), -.17 * q], -1); q = spine(t0)[:, None] + (np.stack([s0 * .010, .008 + 0 * s0, -.018 + 0 * s0], 1) * (1.1 - .7 * t0)[:, None])[:, None] * np.linspace(0, 1, 4)[None, :, None] * 1.6; k.feather = curves('feather', [(q, np.full(q.shape[:2], .0010))], M['fur'], thin); k.head.append(k.feather)
        if hh == 3: a = np.linspace(0, 1.18, 16)[:, None]; k.head.append(put('cap', grid(sk.at(np.broadcast_to(a, (16, 96)), np.broadcast_to(th, (16, 96)), .012), np.stack(np.broadcast_arrays(th / 6.283, a / 1.2, 0.), -1), True), M['hat'])); k.head.append(put('cband', tube(sk.at(np.full(97, 1.17), np.linspace(-np.pi, np.pi, 97), .013), .0045, 8), M['gold'] if c % 2 else M['hat']))
        if hh == 4: # a veil over the hair, down to the shoulders
            q = np.linspace(-1, 1, 90); r = np.linspace(0, 1, 34)[:, None]; ph_ = np.pi + q * 2.05; a = np.minimum(r * 2.6, 1.62); p = sk.at(np.broadcast_to(a, (34, 90)), np.broadcast_to(ph_, (34, 90)), .017); dn = np.maximum(0, r - .62) / .38; p = p + np.stack(np.broadcast_arrays(np.sin(ph_) * .070 * dn ** 1.3, -.22 * dn, np.cos(ph_) * .055 * dn - .02 * dn), -1) + np.stack(np.broadcast_arrays(np.sin(ph_), 0., np.cos(ph_)), -1) * (.007 * dn * np.sin(q * 26 + c))[..., None]; fr = np.linspace(-2.05, 2.05, 90); front = sk.at(np.minimum(np.linspace(0, 1, 34)[:, None] * 0 + .62, 9) * np.ones((34, 90)), np.broadcast_to(ph_, (34, 90)), .017); k.head.append(put('veil', join(grid(p, np.stack(np.broadcast_arrays(q, r, 0.), -1)), grid(sk.at(np.broadcast_to(np.linspace(0, .80, 10)[:, None], (10, 96)), np.broadcast_to(th, (10, 96)), .017), np.stack(np.broadcast_arrays(th, np.linspace(0, 1, 10)[:, None], 0.), -1), True)), M['veil'])); k.head.append(put('vband', tube(sk.at(np.full(97, .80), np.linspace(-np.pi, np.pi, 97), .018), .006, 8), M['gold'] if c % 2 else M['linen']))
        if hh == 5: L = [tube(np.stack([(sk.a + .016 - .010 * abs(i - 1.5)) * np.sin(ph) * 1.06, sk.c[1] + .030 + i * .020 + .014 * np.sin(ph + i * 2.2), (sk.r[2] + .014 - .010 * abs(i - 1.5)) * np.cos(ph) + sk.c[2]], 1), .020 + .003 * np.sin(ph * 5 + i * 2), 12, i) for i in range(4)]; L.append(grid(sk.at(np.broadcast_to(np.linspace(0, .9, 8)[:, None], (8, 96)), np.broadcast_to(th, (8, 96)), .022), np.stack(np.broadcast_arrays(th, 0., 0.), -1), True)); k.head.append(put('turban', join(*L), M['turban'])); k.head.append(put('jewel', ballm(sk.at(np.array(.98), np.array(0.), .042), (.011, .015, .007), 12), M['gem']))
        if hh == 6: a = np.linspace(-np.pi, np.pi, 97); k.head.append(put('circlet', join(tube(sk.at(np.full(97, 1.02) - .10 * np.exp(-(a / .5) ** 2), a, .012), .0038, 8), *[ballm(sk.at(np.array(.98 - .1 * math.exp(-(b / .5) ** 2)), np.array(b), .014), .006, 7) for b in np.linspace(-1.5, 1.5, 11)]), M['gold'])); k.head.append(put('cjewel', ballm(sk.at(np.array(.90), np.array(0.), .016), (.008, .012, .006), 12), M['gem']))
        if hh in (1, 3, 5): hair = [(q[(lambda y: y < sk.c[1] + (.050 if hh == 1 else .035 if hh == 5 else .3))(q.max(1)[:, 1])], r[(lambda y: y < sk.c[1] + (.050 if hh == 1 else .035 if hh == 5 else .3))(q.max(1)[:, 1])]) for q, r in hair]
        if hh == 2: hair = [(np.concatenate([q[..., :1], np.minimum(q[..., 1:2], sk.c[1] + .070), q[..., 2:]], -1), r) for q, r in hair]
        k.hair = curves('hair', hair, M['hair'], thin); k.brows = curves('brows', brow, M['brow'], thin); k.ground = ground(d); k.head += [k.hair] if k.hair else []
    def pose(k, a): # where every point of the face is, for one instant
        P = k.P + k.del_['blink'] * (a['blink'] * 1.16 - .16) + k.del_['speak'] * a['speak'] + k.del_['smile'] * a['smile'] + k.del_['brow'] * a['brow'] + k.del_['purse'] * a['purse']; P = P.copy()
        for i, c in zip(k.eyes, k.ec): P[i] = (P[i] - c) @ rot(a['gx'], a['gy'], 0).T + c
        w = TURN[:, None]; q = P - k.pivot; R = [rot(a['yaw'] * s, a['pitch'] * s, a['roll'] * s) for s in np.linspace(0, 1, 9)]; W = TURN * 8; i = np.minimum(7, W.astype(int)); f = (W - i)[:, None]; al = np.stack([q @ r.T for r in R]); n = np.arange(len(q)); return al[i, n] * (1 - f) + al[i + 1, n] * f + k.pivot
def rot(yaw, pitch, roll): cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll); return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]]) # +yaw to the viewer's right, +pitch down
CB = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]); STILL = dict(yaw=0, pitch=0, roll=0, gx=0, gy=0, blink=0, speak=0, smile=0, brow=0, purse=0, breath=0, lean=0)
def m4(R, t): M = np.eye(4); M[:3, :3] = CB @ R @ CB.T; M[:3, 3] = CB @ t; return Matrix(M.tolist())
CLOSE = {711, 712, 626, 713} # the paintings the lens passes closest to: finer hair, always the same
class Easel: # a wall of little stages, one for each frame, all drawn in one go
    PX = 100.
    def __init__(k): k.S = {}; k.obs = []; k.pool = {}
    def sitter(k, c, fine): k.S[(c, fine)] = k.S.get((c, fine)) or Sitter(c, 5000 if fine else 1500, 1.2 if fine else 1.9); return k.S[(c, fine)]
    def frame(k, W, H): # a sheet of a new size
        s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = W, H; s.camera.data.ortho_scale = W / k.PX; s.camera.location = (W / 200, -90, -H / 200)
    def clear(k):
        for o in k.obs: bpy.data.objects.remove(o)
        k.obs = []
    def skin(k, key, s, P, fine):
        me = k.pool.get(key)
        if me is None:
            V = np.zeros((len(P), 6), np.float32); V[:, :3] = 0; o = mesh('skin', V, TRI.astype(np.int32), None); me = o.data; bpy.data.objects.remove(o); k.pool[key] = me
            for n in ('skin', 'eye', 'eye', 'teeth', 'teeth', 'tongue'): me.materials.append(s.M[n])
            me.polygons.foreach_set('material_index', TP.astype(np.int32)); r = s.P.copy()
            for i, c, q in zip(s.eyes, s.ec, s.er): r[i] = (r[i] - c) / q
            a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', r.astype(np.float32).ravel()); a = me.attributes.new('mask', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.stack([LIP, s.lid, 0 * LIP], 1).astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(TRI), bool))
        me.vertices.foreach_set('co', TB(P).astype(np.float32).ravel()); me.update(); return me
    def stage(k, key, c, a, cx, cy, h, w, crop=1, near=0): # centre and size in pixels; near: how far in front of the rows above, so nobody's robe hangs over the frame below
        s = k.sitter(c, key in CLOSE); d = s.d; high = d['high'] * crop; f = h / k.PX / high; base = Matrix.Translation((cx / k.PX, -near, cy / k.PX)) @ Matrix.Scale(f, 4); col = bpy.context.scene.collection.objects; up = high / 2 - s.top - .035; tr = Matrix.Translation((d['ox'], 0, up)); br = a['breath']; body = rot(d['body'] * .55 + a['lean'] * .3, 0, a['lean'] * .5); B_ = base @ tr @ m4(body, np.array([0, .0022 * br, 0])) @ Matrix.Diagonal((1 + .004 * br, 1 + .014 * br, 1, 1)); hb = dict(a); P = s.pose(hb); fine = h > 300 # smoother faces only for the largest: they need a great deal of memory
        def add(me, M): o = bpy.data.objects.new('p', me); o.matrix_world = M; col.link(o); k.obs.append(o); return o
        for me in s.torso: add(me, B_)
        lift = np.array([a['lean'] * .02, .0020 * br, 0]); H0 = base @ tr @ m4(rot(d['body'] * .22, 0, a['lean'] * .4), lift); o = add(k.skin(key, s, P, fine), H0)
        if fine: m = o.modifiers.new('s', 'SUBSURF'); m.levels = 1; m.render_levels = 1
        R = rot(a['yaw'], a['pitch'], a['roll']); H1 = H0 @ m4(R, s.pivot - R @ s.pivot)
        for me in s.head: add(me, H1)
        if s.brows: add(s.brows, H1 @ Matrix.Translation((0, 0, .0045 * a['brow'])))
        x, y = w / h * high / 2, high / 2; e = x / high; g = mesh('ground', np.array([[-x, -y, -.42, -e, -.5, 0], [x, -y, -.42, e, -.5, 0], [x, y, -.42, e, .5, 0], [-x, y, -.42, -e, .5, 0]], np.float32), np.array([[0, 1, 2], [0, 2, 3]]), s.ground); me = g.data; bpy.data.objects.remove(g); o = add(me, base); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
def easel_scene(W, H, spp):
    s = reset(W, H, spp, .03); s.cycles.max_bounces = 3; s.cycles.diffuse_bounces = 2; s.render.use_motion_blur = False; cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.sensor_fit = 'HORIZONTAL'; cam.ortho_scale = W / Easel.PX; cam.clip_start = .1; cam.clip_end = 200; o = bpy.data.objects.new('c', cam); o.location = (W / 200, -90, -H / 200); o.rotation_euler = (math.pi / 2, 0, 0); s.collection.objects.link(o); s.camera = o
    def sun(d, col, k, soft): l = bpy.data.lights.new('s', 'SUN'); l.color = col; l.energy = k; l.angle = soft; o = bpy.data.objects.new('s', l); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o)
    sun((.72, .50, -.60), (1, .82, .58), math.pi * 1.25, .12); sun((-.75, -.35, -.45), (.95, .70, .46), math.pi * .16, .3); w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = (.62, .50, .40, 1); b.inputs[1].default_value = .050
    if not w.node_tree.nodes.get('World Output'): w.node_tree.links.new(b.outputs[0], w.node_tree.nodes.new('ShaderNodeOutputWorld').inputs[0])
    return s
