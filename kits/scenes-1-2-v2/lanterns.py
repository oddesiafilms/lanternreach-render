# the gas lanterns: iron posts along the bridge and bracket lanterns on the gate, with glass panes and a flame inside. Both scenes use the same ones
from bl import *
Y = np.array([0., 1, 0])
class Kit:
    def __init__(s): s.p = {k: ([], []) for k in ('iron', 'stone', 'glass', 'flame', 'mantle')}; s.n = {k: 0 for k in s.p}
    def put(s, m, v, t, uv=None): v = np.asarray(v, np.float32); uv = np.zeros((len(v), 3), np.float32) if uv is None else np.asarray(uv, np.float32); s.p[m][0].append(np.concatenate([v, uv], 1)); s.p[m][1].append(np.asarray(t, np.int32) + s.n[m]); s.n[m] += len(v)
    def lathe(s, m, c, prof, n=18, sq=0): # turned shapes; repeated heights make a crisp step
        a = np.arange(n) * 2 * np.pi / n + sq; V, T = [], []
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            b = len(V); V += [c + np.array([r0 * np.cos(q), y0, r0 * np.sin(q)]) for q in a] + [c + np.array([r1 * np.cos(q), y1, r1 * np.sin(q)]) for q in a]
            for i in range(n): j = (i + 1) % n; T += [[b + i, b + n + i, b + n + j], [b + i, b + n + j, b + j]]
        s.put(m, V, T)
    def quad(s, m, a, b, c, d): s.put(m, [a, b, c, d], [[0, 1, 2], [0, 2, 3]], [[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]])
    def box(s, m, c, ax, ay, az): # half sizes along three directions
        for u, v, w in ((ax, ay, az), (ay, az, ax), (az, ax, ay)):
            for e in (-1, 1): s.quad(m, c + w * e - u - v, c + w * e + u - v, c + w * e + u + v, c + w * e - u + v)
    def tube(s, m, pts, r, n=8):
        pts = [np.asarray(p, float) for p in pts]; V, T = [], []; prev = np.array([.3, .9, .1])
        for i, p in enumerate(pts):
            t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; t = t / np.linalg.norm(t); a = prev - t * prev.dot(t); a = a / np.linalg.norm(a) if np.linalg.norm(a) > 1e-3 else np.cross(t, [1, 0, 0]); prev = a; b = np.cross(t, a); rr = r[i] if hasattr(r, '__len__') else r
            V += [p + (a * np.cos(q) + b * np.sin(q)) * rr for q in np.arange(n) * 2 * np.pi / n]
        for i in range(len(pts) - 1):
            for j in range(n): k = (j + 1) % n; T += [[i * n + j, i * n + n + j, i * n + n + k], [i * n + j, i * n + n + k, i * n + k]]
        s.put(m, V, T)
    def ball(s, m, c, r): s.lathe(m, c, [(r * math.sin(q), -r * math.cos(q)) for q in np.linspace(.02, math.pi - .02, 7)], 10)
    def lantern(s, c, x, z, k=1.0): # four tapering panes in an iron frame, a hipped cap with a vent and a finial, one gas flame
        lo, hi, yb, yt = .115 * k, .195 * k, -.28 * k, .24 * k; C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; P = lambda r, y, e: c + x * (r * e[0]) + z * (r * e[1]) + Y * y
        for i in range(4):
            a, b = C[i], C[(i + 1) % 4]; s.quad('glass', P(lo, yb, a), P(lo, yb, b), P(hi, yt, b), P(hi, yt, a)); s.tube('iron', [P(lo, yb, a), P(hi, yt, a)], .011 * k, 6); s.tube('iron', [P(lo * 1.03, yb, a), P(lo * 1.03, yb, b)], .013 * k, 6); s.tube('iron', [P(hi * 1.02, yt, a), P(hi * 1.02, yt, b)], .015 * k, 6); m0, m1 = (P(lo, yb, a) + P(lo, yb, b)) / 2, (P(hi, yt, a) + P(hi, yt, b)) / 2; q = .74; s.tube('iron', [P(lo + (hi - lo) * q, yb + (yt - yb) * q, a), P(lo + (hi - lo) * q, yb + (yt - yb) * q, b)], .006 * k, 5)
            for (r0, y0), (r1, y1) in zip([(hi * 1.13, yt), (hi * 1.13, yt + .025 * k), (hi * .78, yt + .10 * k), (.075 * k, yt + .20 * k)], [(hi * 1.13, yt + .025 * k), (hi * .78, yt + .10 * k), (.075 * k, yt + .20 * k), (.07 * k, yt + .21 * k)]): s.quad('iron', P(r0, y0, a), P(r0, y0, b), P(r1, y1, b), P(r1, y1, a))
            s.ball('iron', P(hi * 1.13, yt + .045 * k, a), .016 * k)
        s.lathe('iron', c, [(hi * 1.25, yt - .001), (.05 * k, yt - .001)], 4, math.pi / 4) if False else None
        s.lathe('iron', c, [(x_ * k, yt + y_ * k) for x_, y_ in ((.070, .20), (.070, .265), (.098, .265), (.098, .285), (.040, .345), (.018, .365), (.030, .39), (.030, .41), (.010, .44), (.002, .50))], 14)
        s.lathe('iron', c, [(lo * .9, yb - .012 * k), (lo * .9, yb + .012 * k), (.022 * k, yb + .02 * k), (.018 * k, -.13 * k), (.026 * k, -.125 * k), (.026 * k, -.105 * k), (.004, -.10 * k)], 10)
        s.lathe('flame', c, [(r * k, y * k) for r, y in ((.004, -.105), (.020, -.085), (.029, -.055), (.027, -.02), (.017, .02), (.007, .055), (.001, .075))], 12)
    def post(s, c, t): # c is the flame, the deck is 2.28 m below
        x = np.array([t[0], 0, t[1]]); x = x / np.linalg.norm(x); z = np.cross(x, Y); d = c - Y * 2.28
        s.lathe('stone', d, [(.29, 0), (.29, .10), (.27, .12), (.23, .13), (.23, .33), (.20, .36), (.001, .361)], 8, math.pi / 8)
        s.lathe('iron', d, [(.175, .355), (.175, .40), (.150, .42), (.125, .47), (.150, .52), (.150, .55), (.105, .60), (.080, .74), (.072, .90), (.092, .92), (.092, .96), (.062, .99), (.050, 1.10), (.044, 1.62), (.066, 1.645), (.066, 1.675), (.046, 1.70), (.040, 1.80), (.062, 1.83), (.062, 1.86), (.030, 1.90)], 20)
        for i in range(8): q = i * math.pi / 4; o = np.array([math.cos(q), 0, math.sin(q)]); s.tube('iron', [d + o * .076 + Y * .74, d + o * .046 + Y * 1.62], .007, 5) # reeds
        s.tube('iron', [d + x * -.27 + Y * 1.76, d + x * .27 + Y * 1.76], .012, 8); s.ball('iron', d + x * .27 + Y * 1.76, .022); s.ball('iron', d - x * .27 + Y * 1.76, .022)
        for e in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            o = (x * e[0] + z * e[1]); s.tube('iron', [d + o * r + Y * y for r, y in ((.02, 1.86), (.075, 1.88), (.118, 1.93), (.120, 1.985), (.112, 2.0))], .009, 6)
        s.lantern(c, x, z)
    def bracket(s, c, nn, dw): # hung from a curled arm on the wall
        nn = np.asarray(nn, float); x = np.cross(Y, nn); k = 1.45; w = c - nn * dw; top = c + Y * (.24 + .50) * k; s.box('iron', w + Y * .55 + nn * .03, x * .085, Y * .46, nn * .03)
        for y in (.18, .92): s.ball('iron', w + Y * y + nn * .06, .022)
        L = dw - .06; s.tube('iron', [w + nn * (.06 + L * u) + Y * (.62 + .52 * math.sin(u * math.pi * .5) + .16 * math.sin(u * math.pi)) for u in np.linspace(0, 1, 14)] + [c + Y * 1.13], .021, 8); s.tube('iron', [w + nn * (.06 + L * .62 * u) + Y * (.30 + .66 * u ** 1.6 + .10 * math.sin(u * math.pi)) for u in np.linspace(0, 1, 10)], .014, 6)
        q = np.linspace(0, 4.4 * math.pi, 34); s.tube('iron', [w + nn * (.06 + L * .42) + Y * .70 + (nn * np.cos(a) + Y * np.sin(a)) * (.13 * (1 - i / 44)) for i, a in enumerate(q)], .010, 5); s.tube('iron', [c + Y * 1.13, c + Y * .70 * k], .012, 6); s.lantern(c, x, nn, k)
    def add(s, name, iron, stone, glow=1.0):
        gl = G('glass_' + name); g = gl; tr = g.t.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.93, .92, .88, 1); gs = g.t.nodes.new('ShaderNodeBsdfGlossy'); gs.inputs['Roughness'].default_value = .06; fr = g.t.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.5; grime = (g.noise(g.P, 9, 6, .7).step(.50, .75) * .30 + (g.vv - .5).abs().step(.36, .5) * .35 + (g.u - .5).abs().step(.40, .5) * .25).sat(); clear = g.mixs(S(g, tr.outputs[0]), S(g, gs.outputs[0]), (S(g, fr.outputs[0]) * .9).sat()); du, dv = (g.u - .5) * 1.0, (g.vv - .36) * 1.5; halo = 1 / (1 + (du * du + dv * dv) * 26)
        gm = g.done(g.add(g.mixs(clear, g.pbr((.10, .085, .06), .7), grime * .55), g.emis((1, .58, .24), (.10 + .85 * halo) * (.55 + grime * 1.3) * glow * (1 - g.wet()))))
        f = G('flame_' + name); fm = f.done(f.emis((1, .66, .30), 20 * glow * (1 - f.wet()))); out = []
        for k, m in (('iron', iron), ('stone', stone), ('glass', gm), ('flame', fm)):
            if s.p[k][0]: o = mesh(f'lan_{k}_{name}', np.concatenate(s.p[k][0]), np.concatenate(s.p[k][1]), m, smooth=False if k in ('stone', 'glass') else True); out.append(o); o.visible_shadow = k not in ('flame', 'glass')
        return out
