# Shapes the two duellists from the open MakeHuman body (CC0): body, skin, boots, trousers and jacket, with bones and weights.
#   python3 people.py /path/to/makehuman/data      writes data/body0.bin (green cloak) and data/body1.bin (red cloak)
import sys, os, json, numpy as np, bpy
MH = sys.argv[1].rstrip('/') + '/'; OUT = os.path.dirname(os.path.abspath(__file__)) + '/data/'; os.makedirs(OUT, exist_ok=True)
V0, F, FG, grp = [], [], [], ''
for l in open(MH + '3dobjs/base.obj'):
    if l.startswith('v '): V0.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('g '): grp = l.split()[1]
    elif l.startswith('f '): F.append([int(q.split('/')[0]) - 1 for q in l.split()[1:]]); FG.append(grp)
V0 = np.array(V0); FG = np.array(FG)
def target(p):
    d = np.zeros_like(V0)
    for l in open(MH + 'targets/' + p + '.target'):
        q = l.split()
        if len(q) == 4 and q[0] != '#': d[int(q[0])] = [float(x) for x in q[1:]]
    return d
SK = json.load(open(MH + 'rigs/default.mhskel')); WT = json.load(open(MH + 'rigs/default_weights.mhw'))['weights']
# our bones: 0 pelvis 1 waist 2 chest 3 neck 4 head, then for each side (right first) 5 clavicle 6 upper arm 7 forearm 8 lower forearm 9 hand 10 thigh 11 shin 12 foot 13 toes, then 15 finger bones a side
def bone(n):
    side = 0 if n.endswith('.R') else 1; b = n.split('.')[0]
    if b in ('root', 'pelvis', 'spine05'): return 0
    if b in ('spine04', 'spine03'): return 1
    if b in ('spine02', 'spine01', 'breast'): return 2
    if b.startswith('neck'): return 3
    m = {'clavicle': 0, 'shoulder01': 0, 'upperarm01': 1, 'upperarm02': 1, 'lowerarm01': 2, 'lowerarm02': 3, 'wrist': 4, 'upperleg01': 5, 'upperleg02': 5, 'lowerleg01': 6, 'lowerleg02': 6, 'foot': 7}
    if b in m: return 5 + 9 * side + m[b]
    if b.startswith('metacarpal'): return 5 + 9 * side + 4
    if b.startswith('toe'): return 5 + 9 * side + 8
    if b.startswith('finger'): f, j = int(b[6]), int(b[8]); return 23 + 15 * side + (f - 1) * 3 + j - 1
    return 4
NB = 53
def make(k, mix, tall):
    v = V0.copy()
    for p, w in mix: v += target(p) * w
    v *= .1; bd = v[np.unique(np.concatenate([F[i] for i in np.where(FG == 'body')[0]]))][:, 1]; v *= tall / (bd.max() - bd.min()); J = {n: v[i].mean(0) for n, i in SK['joints'].items()}; head = lambda b: J[SK['bones'][b]['head']]; tail = lambda b: J[SK['bones'][b]['tail']]
    v -= [0, v[np.unique(np.concatenate([F[i] for i in np.where(FG == 'body')[0]]))][:, 1].min(), 0]; J = {n: v[i].mean(0) for n, i in SK['joints'].items()}
    W = np.zeros((len(v), NB))
    for n, L in WT.items():
        a = np.array(L); W[a[:, 0].astype(int), bone(n)] += a[:, 1]
    W /= np.maximum(W.sum(1, keepdims=True), 1e-6)
    H, T = np.zeros((NB, 3)), np.zeros((NB, 3)); put = lambda i, a, b: (H.__setitem__(i, a), T.__setitem__(i, b))
    put(0, (head('upperleg01.L') + head('upperleg01.R')) / 2, head('spine04')); put(1, head('spine04'), head('spine02')); put(2, head('spine02'), head('neck01')); put(3, head('neck01'), head('head')); put(4, head('head'), tail('head'))
    for s, e in enumerate(('.R', '.L')):
        o = 5 + 9 * s; put(o, head('clavicle' + e), head('upperarm01' + e)); put(o + 1, head('upperarm01' + e), head('lowerarm01' + e)); put(o + 2, head('lowerarm01' + e), head('wrist' + e)); put(o + 3, head('lowerarm01' + e), head('wrist' + e)); put(o + 4, head('wrist' + e), head('finger3-1' + e)); put(o + 5, head('upperleg01' + e), head('lowerleg01' + e)); put(o + 6, head('lowerleg01' + e), head('foot' + e)); put(o + 7, head('foot' + e), head('toe2-1' + e)); put(o + 8, head('toe2-1' + e), tail('toe2-3' + e))
        for f in range(1, 6):
            for j in range(1, 4): b = f'finger{f}-{j}{e}'; put(23 + 15 * s + (f - 1) * 3 + j - 1, head(b), tail(b))
    # one round of smoothing subdivision, carrying the weights along
    def sub(groups, lv=1):
        ids = [i for i in range(len(F)) if FG[i] in groups]; used, inv = np.unique(np.concatenate([F[i] for i in ids]), return_inverse=True); fs, p = [], 0
        for i in ids: fs.append([int(x) for x in inv[p:p + len(F[i])]]); p += len(F[i])
        me = bpy.data.meshes.new('m'); me.from_pydata(v[used].tolist(), [], fs); o = bpy.data.objects.new('m', me); bpy.context.scene.collection.objects.link(o)
        for b in range(NB):
            a = me.attributes.new(f'w{b}', 'FLOAT', 'POINT'); a.data.foreach_set('value', W[used, b].astype(np.float32))
        if lv: m = o.modifiers.new('s', 'SUBSURF'); m.levels = lv; m.render_levels = lv
        d = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(d).to_mesh(); n = len(e.vertices); co = np.zeros(n * 3, np.float32); e.vertices.foreach_get('co', co); w = np.zeros((n, NB), np.float32)
        for b in range(NB): q = np.zeros(n, np.float32); e.attributes[f'w{b}'].data.foreach_get('value', q); w[:, b] = q
        q = [list(x.vertices) for x in e.polygons]; bpy.data.objects.remove(o); return co.reshape(-1, 3), w, np.array([x if len(x) == 4 else x + [x[-1]] for x in q])
    P, Wb, Q = sub({'body'}); y = P[:, 1]; dom = lambda bs: Wb[:, bs].sum(1)
    def normals(P, Q):
        n = np.cross(P[Q[:, 2]] - P[Q[:, 0]], P[Q[:, 3]] - P[Q[:, 1]]); N = np.zeros_like(P); [np.add.at(N, Q[:, i], n) for i in range(4)]; return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    def smooth(P, Q, it, keep=None):
        E = np.unique(np.sort(np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1), axis=0); E = E[E[:, 0] != E[:, 1]]; d = np.bincount(E.ravel(), minlength=len(P)).astype(float); P = P.copy()
        for _ in range(it):
            S = np.zeros_like(P); np.add.at(S, E[:, 0], P[E[:, 1]]); np.add.at(S, E[:, 1], P[E[:, 0]]); L = S / np.maximum(d, 1)[:, None]; a = .5 if keep is None else .5 * (1 - keep)[:, None]; P = P + (L - P) * a
        return P
    parts = [] # (positions, weights, quads, kind)
    def take(mask, P2, kind): # the faces whose corners are all inside the mask
        q = Q[mask[Q].all(1)]; u, inv = np.unique(q, return_inverse=True); parts.append((P2[u], Wb[u], inv.reshape(q.shape), kind))
    N = normals(P, Q); hands = dom([9, 18] + list(range(23, 53))); headw = dom([3, 4]); arm = dom([6, 7, 8, 15, 16, 17]); leg = dom([10, 11, 12, 13, 19, 20, 21, 22])
    wr = [H[9], H[18]]; nearhand = np.minimum(*[np.linalg.norm(P - w, axis=1) for w in wr])
    take((hands > .02) & (nearhand < .30), P, 0); take(headw > .02, P, 1)
    s1 = smooth(P, Q, 14); s1 = s1 + normals(s1, Q) * .011; take((headw < .97) & (hands < .55) & (y > H[0][1] - .16) & ~((arm > .6) & (nearhand < .035)), s1, 2) # jacket and sleeves' lining
    s2 = smooth(P, Q, 10); s2 = s2 + normals(s2, Q) * .012; take((leg + dom([0]) > .5) & (y < H[11][1] - .02) & (y > .26), s2, 3) # trousers
    toe = np.clip((.115 - y) / .06, 0, 1); s3 = smooth(P, Q, 16); s3 = smooth(s3, Q, 22, 1 - toe); n3 = normals(s3, Q); s3 = s3 + n3 * (.0115 + .004 * toe)[:, None]; low = s3[:, 1] < .012; s3[low, 1] = .012 + (s3[low, 1] - .012) * .08; s3[:, 2] += toe * np.clip((s3[:, 2] - H[12][2] - .10) / .10, 0, 1) * .014; take((y < .335) & (leg > .5), s3, 4) # boots
    for g in ('helper-l-eye', 'helper-r-eye'):
        p, w, q = sub({g}, 1); w[:] = 0; w[:, 4] = 1; parts.append((p, w, q, 5))
    p, w, q = sub({f'helper-{a}-eyelashes-{b}' for a in 'lr' for b in '12'}, 0); w[:] = 0; w[:, 4] = 1; parts.append((p, w, q, 6))
    with open(OUT + f'body{k}.bin', 'wb') as f:
        nv = sum(len(a[0]) for a in parts); nq = sum(len(a[2]) for a in parts); np.array([NB, nv, nq], np.int32).tofile(f); np.concatenate([H, T], 1).astype(np.float32).tofile(f); b = 0; vs, bi, bw, qs = [], [], [], []
        for p, w, q, kind in parts:
            i = np.argsort(-w, 1)[:, :4]; z = np.take_along_axis(w, i, 1); z /= z.sum(1, keepdims=True); vs.append(p); bi.append(i); bw.append(z); qs.append(np.concatenate([q + b, np.full((len(q), 1), kind)], 1)); b += len(p)
        np.concatenate(vs).astype(np.float32).tofile(f); np.concatenate(bi).astype(np.int32).tofile(f); np.concatenate(bw).astype(np.float32).tofile(f); np.concatenate(qs).astype(np.int32).tofile(f)
    grp_ = lambda g_: v[np.unique(np.concatenate([F[i] for i in np.where(FG == g_)[0]]))].mean(0); tip_ = P[(headw > .9) & (np.abs(P[:, 0]) < .012)]; tip_ = tip_[tip_[:, 2].argmax()]; json.dump({'eyeL': grp_('joint-l-eye').tolist(), 'eyeR': grp_('joint-r-eye').tolist(), 'mouth': grp_('joint-mouth').tolist(), 'nose': tip_.tolist(), 'head': H[4].tolist()}, open(OUT + f'face{k}.json', 'w'))
    print(k, 'height %.3f' % P[:, 1].max(), 'verts', nv, 'quads', nq, [len(a[2]) for a in parts]); print(' hip %.3f shoulder y %.3f half %.3f z %.3f  upper arm %.3f forearm %.3f  thigh %.3f shin %.3f ankle %.3f neck %.3f head %.3f' % (H[0][1], H[6][1], H[15][0], H[6][2], np.linalg.norm(T[6] - H[6]), np.linalg.norm(T[7] - H[7]), np.linalg.norm(T[10] - H[10]), np.linalg.norm(T[11] - H[11]), H[12][1], H[3][1], H[4][1]))
bpy.ops.wm.read_factory_settings(use_empty=True); m = 'macrodetails/'
make(0, [(m + 'universal-male-young-averagemuscle-averageweight', 1), (m + 'caucasian-male-young', .6), (m + 'asian-male-young', .2), (m + 'african-male-young', .2), (m + 'height/male-young-averagemuscle-averageweight-maxheight', .18)], 1.80)
make(1, [(m + 'universal-male-young-averagemuscle-averageweight', .72), (m + 'universal-male-old-averagemuscle-averageweight', .28), (m + 'caucasian-male-young', .35), (m + 'african-male-young', .40), (m + 'caucasian-male-old', .25), (m + 'height/male-young-averagemuscle-averageweight-maxheight', .24)], 1.84)
