# Invents the academy's painted sitters from the open MakeHuman body (CC0): every face is a new mix, nobody real.
#   python3 sitters.py /path/to/makehuman/data      writes bodies/sitters.npz  (faces, blinking, speaking, brows, what turns with the head, roots of hair and beard)
import sys, os, json, numpy as np
MH = sys.argv[1].rstrip('/') + '/'; HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; N = 40
V0, F, FG, grp = [], [], [], ''
for l in open(MH + '3dobjs/base.obj'):
    if l.startswith('v '): V0.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('g '): grp = l.split()[1]
    elif l.startswith('f '): F.append([int(q.split('/')[0]) - 1 for q in l.split()[1:]]); FG.append(grp)
V0 = np.array(V0); FG = np.array(FG); memo = {}
def T(p):
    if p not in memo:
        d = np.zeros_like(V0)
        for l in open(MH + 'targets/' + p + '.target'):
            q = l.split()
            if len(q) == 4 and q[0] != '#': d[int(q[0])] = [float(x) for x in q[1:]]
        memo[p] = d
    return memo[p]
def two(p, a, b, w): return T(f'{p}-{a}') * -w if w < 0 else T(f'{p}-{b}') * w
def both(p, a, b, w): return two('/'.join([p.split('/')[0], 'l-' + p.split('/')[1]]), a, b, w) + two('/'.join([p.split('/')[0], 'r-' + p.split('/')[1]]), a, b, w)
SK = json.load(open(MH + 'rigs/default.mhskel')); WT = json.load(open(MH + 'rigs/default_weights.mhw'))['weights']
neck = np.zeros(len(V0)); k = {'neck01': .22, 'neck02': .48, 'neck03': .76}
for n, L in WT.items():
    b = n.split('.')[0]; w = k.get(b, 0 if any(b.startswith(x) for x in ('root', 'pelvis', 'spine', 'breast', 'clavicle', 'shoulder', 'upper', 'lower', 'wrist', 'foot', 'toe', 'finger', 'meta')) else 1)
    if w: a = np.array(L); neck[a[:, 0].astype(int)] += a[:, 1] * w
tot = np.zeros(len(V0))
for L in WT.values(): a = np.array(L); tot[a[:, 0].astype(int)] += a[:, 1]
neck = neck / np.maximum(tot, 1e-6); parts = ['body', 'helper-l-eye', 'helper-r-eye', 'helper-upper-teeth', 'helper-lower-teeth', 'helper-tongue']
J = lambda v, n: v[SK['joints'][n]].mean(0); jh = lambda v, b: J(v, SK['bones'][b]['head']); jt = lambda v, b: J(v, SK['bones'][b]['tail'])
cut = jh(V0, 'neck01')[1] - 1.15; keep = {p: [i for i in np.where(FG == p)[0] if p != 'body' or V0[F[i], 1].min() > cut] for p in parts}
used = np.unique(np.concatenate([np.array(F[i]) for p in parts for i in keep[p]])); ix = -np.ones(len(V0), int); ix[used] = np.arange(len(used)); Q = np.array([(ix[F[i]].tolist() + [ix[F[i][-1]]])[:4] for p in parts for i in keep[p]], np.int32); PT = np.concatenate([[parts.index(p)] * len(keep[p]) for p in parts]).astype(np.int8)
rng = np.random.default_rng(2024); out = {'quads': Q, 'part': PT, 'turn': neck[used].astype(np.float32)}; U = lambda a=-1, b=1: rng.uniform(a, b); RACE = ('caucasian', 'african', 'asian'); info = []
for c in range(N):
    fem = c % 5 in (1, 3); old = min(1, max(0, [.15, .75, .95, .35, .55, 0, .85, .2, 1, .45][(c * 7 + c // 10) % 10] + U(-.08, .08))); r = [0, 0, 1, 0, 2, 0, 1, 0, 0, 2][(c * 3 + c // 7) % 10]; g = 'female' if fem else 'male'; w2 = U(0, .35); mix = {RACE[r]: 1 - w2, RACE[(r + 1 + c % 2) % 3]: w2}
    v = V0.copy()
    for a, w in mix.items(): v += T(f'macrodetails/{a}-{g}-young') * w * (1 - old) + T(f'macrodetails/{a}-{g}-old') * w * old
    fat = U(-.8, 1); mus = 'averagemuscle' if c % 3 else 'minmuscle'; b = lambda q: T(f'macrodetails/universal-{g}-young-{mus}-{q}') * (1 - old) + T(f'macrodetails/universal-{g}-old-{mus}-{q}') * old
    v += b('averageweight') * (1 - abs(fat)) + b('maxweight' if fat > 0 else 'minweight') * abs(fat)
    s = .55 if fem else .85; v += two('head/head-fat', 'decr', 'incr', fat * .5) + two('head/head-scale-horiz', 'decr', 'incr', U() * .5) + two('head/head-scale-vert', 'decr', 'incr', U() * .6) + T('head/' + ['head-oval', 'head-square', 'head-triangular', 'head-round', 'head-rectangular', 'head-diamond', 'head-invertedtriangular'][c % 7]) * U(.3, .8)
    v += two('nose/nose-hump', 'decr', 'incr', U(-.4, 1) * s) + two('nose/nose-scale-vert', 'decr', 'incr', U() * s) + two('nose/nose-scale-horiz', 'decr', 'incr', U() * s) + two('nose/nose-scale-depth', 'decr', 'incr', U(-.6, 1) * s) + two('nose/nose-curve', 'concave', 'convex', U() * s) + two('nose/nose-point', 'down', 'up', U() * s) + two('nose/nose-width1', 'decr', 'incr', U() * .6)
    v += two('chin/chin-width', 'decr', 'incr', U() * s) + two('chin/chin-prominent', 'decr', 'incr', U(-.5, 1) * s) + two('chin/chin-height', 'decr', 'incr', U() * .6) + two('chin/chin-prognathism', 'decr', 'incr', U() * .4) + both('cheek/cheek-bones', 'decr', 'incr', U(-.4, 1) * .9) + both('cheek/cheek-volume', 'decr', 'incr', U() * .8 - old * .4)
    v += two('mouth/mouth-scale-horiz', 'decr', 'incr', U() * .6) + two('mouth/mouth-lowerlip-volume', 'decr', 'incr', U() * .7) + two('mouth/mouth-upperlip-volume', 'decr', 'incr', U() * .7) + two('mouth/mouth-angles', 'down', 'up', U() * .6) + both('eyes/eye-scale', 'decr', 'incr', U() * .5) + both('eyes/eye-bag', 'decr', 'incr', old * 1.0 - .3) + both('eyes/eye-height2', 'decr', 'incr', U() * .5) + two('eyebrows/eyebrows-trans', 'down', 'up', U() * .7) + two('eyebrows/eyebrows-angle', 'down', 'up', U() * .7) + two('forehead/forehead-scale-vert', 'decr', 'incr', U() * .6) + both('ears/ear-scale', 'decr', 'incr', U(-.4, .8)) + two('neck/neck-double', 'decr', 'incr', max(-.3, fat) * .8)
    # small unevenness, as every face has
    n = lambda f: np.array([np.sin(v[:, 0] * f + 3.1 * c + a) * np.cos(v[:, 1] * f * 1.3 + 1.7 * c + 2 * a) for a in range(3)]).T; v += n(1.6) * .018 * np.clip(neck, 0, 1)[:, None]
    e = lambda p: sum(T(f'expression/units/{a}/{p}') * w for a, w in mix.items()); blink = e('eye-left-closure') + e('eye-right-closure'); speak = e('mouth-open'); purse = e('mouth-pursing'); smile = e('mouth-corner-puller'); brow = e('eyebrows-left-up') + e('eyebrows-right-up'); squint = e('eye-left-slit') + e('eye-right-slit')
    # metres, with the pit of the neck at nought
    o = jh(v, 'neck01').copy(); o[0] = 0; m = lambda q: ((q - o) * .1).astype(np.float32); sc = 1.0
    P = m(v)[used]; eyes = [m(np.unique(v[np.concatenate([F[i] for i in np.where(FG == p)[0]])], axis=0).mean(0)[None])[0] for p in ('helper-l-eye', 'helper-r-eye')]; mouth = m((jt(v, 'oris05') + jt(v, 'oris01'))[None] / 2)[0] if 'oris05' in SK['bones'] else None; jaw = m(jt(v, 'jaw')[None])[0]; hd = m(jh(v, 'head')[None])[0]; top = P[:, 1].max()
    lip = np.linalg.norm(T('mouth/mouth-lowerlip-volume-incr'), axis=1) + np.linalg.norm(T('mouth/mouth-upperlip-volume-incr'), axis=1); lip = lip / lip.max(); br = np.linalg.norm(T('eyebrows/eyebrows-trans-up'), axis=1); br /= br.max()
    out.update({f'P{c}': P, f'blink{c}': (blink[used] * .1).astype(np.float16), f'speak{c}': (speak[used] * .1).astype(np.float16), f'smile{c}': (smile[used] * .1).astype(np.float16), f'purse{c}': (purse[used] * .1).astype(np.float16), f'brow{c}': (brow[used] * .1).astype(np.float16), f'marks{c}': np.array([eyes[0], eyes[1], mouth, jaw, hd, [0, top, 0]], np.float32)}); out['lip'] = lip[used].astype(np.float32); out['br'] = br[used].astype(np.float32)
    info.append(dict(fem=fem, old=round(float(old), 2), race=r, fat=round(float(fat), 2)))
out['info'] = np.array(json.dumps(info)); os.makedirs(HERE + 'bodies', exist_ok=True); np.savez_compressed(HERE + 'bodies/sitters.npz', **out); print(len(used), 'points', len(Q), 'faces', os.path.getsize(HERE + 'bodies/sitters.npz') // 1024, 'KB'); print('marks of the first:', out['marks0'].round(3).tolist())
