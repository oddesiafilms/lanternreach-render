# the tower of staircases: an eight-sided well of balconies hung with paintings that live inside their frames
from libr import *
import actors, paint, cv2
TBLK, TSTN, TBRS, TWOD, TAXL, TIRON, TPNT, TFRM, TLIT, TWAX, TCAR, TDOR, TPAN, TGLD = range(240, 254); KL = 39.5 * .62
def tmaterials(M):
    M = dict(M)
    g = G('twall'); u, v, P = g.u, g.vv, g.P; pc, ph, pr = photo(g, 'wall', u, v, 2.9); f = g.noise(P, 1.9, 6, .6); big = g.noise(P, .25, 4); c = g.mul(toned(g, pc, (1.0, .88, .76), .55, 1.35), (.60 + .66 * f) * (.62 + .66 * big)); c = g.mix(c, (.028, .022, .018), (1 - g.ao(.5)).step(.2, .9) * .5); M[hall.WALL] = g.done(g.pbr(c, .84, g.bump(ph + f * .010, 1, .9), spec=.35))
    # dressed stone; paving with a brass compass; plain slabs seen from below
    g = G('tstn'); a = g.ax; P = g.P; ge = g.t.nodes.new('ShaderNodeNewGeometry'); se = g.t.nodes.new('ShaderNodeSeparateXYZ'); g.t.links.new(ge.outputs['True Normal'], se.inputs[0]); up = S(g, se.outputs[2]); flat = up.abs().gt(.6); pav = (a.gt(20) * a.lt(60)).max(a.gt(69.5) * a.lt(70.5)) * flat; X, Y = g.px - TCX, g.py + TCZ; r = (X * X + Y * Y).sqrt(); an = X._m('ARCTAN2', Y); w = .78; rr = (r / w).floor(); nn = (rr * 2 * math.pi * w / 1.25 + 3).floor().max(6); aa = an / (2 * math.pi) * nn + .5 * (rr * .5).frac() * 2; ce = aa.floor(); fr_ = r / w - rr; j = (fr_.min(1 - fr_) * w).min((aa - ce).min(1 - (aa - ce)) * 2 * math.pi * r / nn); id_ = g.rnd(rr, ce, 4)
    pc, ph, pr = photo(g, 'trim', g.nx.abs().gt(.6) * g.py + (1 - g.nx.abs().gt(.6)) * g.px + a * 3.3 + pav * id_ * 9, flat * g.py + (1 - flat) * g.pz + pav * id_ * 5, 2.4); f = g.noise(P, 2.1, 6, .6); s = g.mul(toned(g, pc, (1.0, .86, .72), .55, 1.12), (.55 + .75 * f)); fl = g.mul(g.mix(g.mix((.150, .118, .092), (.072, .062, .056), id_.gt(.55)), toned(g, pc, (1.0, .84, .68), .6, 1.1), .45), (.5 + .85 * f) * (.75 + .5 * id_)); c = g.mix(s, fl, pav); jn = j.step(.024, .006) * pav; ln = lambda d, ww: d.abs().step(ww + .008, ww - .008); ns = 16; k = an * ns / (2 * math.pi); ki = (k + .5).floor(); dd = (k - ki).abs() * 2 * math.pi / ns * r; ray = (dd - .55 * (1 - r / (12.5 - 3.5 * (ki * .5).frac() * 2))).lt(0) * r.gt(2.2); inn = ln(r - 13.4, .06).max(ln(r - 13.0, .025)).max(ln(r - 2.1, .05)).max(ray) * pav * g.pz.lt(TY0 + 1) * g.noise(P, 5, 4, .6).step(.30, .44); inn = inn.max((ln(r - 18.6, .045).max(ln(r - 23.4, .045))) * pav * g.pz.gt(TY0 + 1)); c = g.mul(c, 1 - .7 * jn); c = g.mix(c, (.30, .19, .070), inn * .85); c = g.mix(c, (.030, .024, .019), (1 - g.ao(.35)).step(.2, .95) * .5); M[TSTN] = g.done(g.pbr(c, (.62 + .25 * f - .28 * pav - .1 * inn).max(.18), g.bump(ph * .7 + f * .005 - jn * .010, 1, .8), spec=.45, metal=inn * .75))
    g = G('tbrs'); f = g.noise(g.P, 4, 5, .6); M[TBRS] = g.done(g.pbr(g.mix((.60, .36, .135), (.13, .085, .045), f.step(.36, .70) * .85), .26 + .35 * f, metal=1))
    g = G('twod'); u, v, a = g.u, g.vv, g.ax; w = wood(g, v, u * .35, a, (.034, .016, .008), (.150, .074, .032)); M[TWOD] = g.done(g.pbr(w[0], .26 + .30 * w[2], g.bump(w[2] * .002, 1, .8), spec=.5))
    g = G('taxl'); pc, ph, pr = photo(g, 'trim', g.u, g.vv, 2.4); f = g.noise(g.P, 1.8, 6, .6); c = g.mul(toned(g, pc, (1.0, .87, .73), .55, 1.2), .52 + .75 * f); c = g.mix(c, (.030, .024, .019), (1 - g.ao(.25)).step(.15, .9) * .6); M[TAXL] = g.done(g.pbr(c, .8, g.bump(ph * .6 + f * .006, 1, .8), spec=.35))
    # carpet, panelling, doors
    g = G('tcar'); f = g.noise(g.P, 60, 3, .7); f2 = g.noise(g.P, 3, 4); M[TCAR] = g.done(g.pbr(g.mul((.205, .012, .018), (.55 + .7 * f) * (.7 + .5 * f2)), .95, g.bump(f * .004, 1, .8), spec=.1, sheen=.5))
    g = G('tpan'); u, v, a = g.u, g.vv, g.ax; w = wood(g, v + u * .1, u, a, (.034, .016, .008), (.140, .070, .031)); p = u / 1.1; d = ((p - (p + .5).floor()).abs() * 1.1); d = (.55 - d); e = d.min((v - .08)).min(1.04 - v); rail = e.lt(.085); gr = (e - .095).abs().lt(.012); c = g.mul(w[0], (1 - .25 * (1 - rail)) * (1 - .55 * gr)); M[TPAN] = g.done(g.pbr(c, .30 + .3 * w[2], g.bump(w[2] * .002 + rail * .012 - gr * .010, 1, .9), spec=.5))
    g = G('tdor'); u, v, a = g.u, g.vv, g.ax; k = (u / .30).floor(); j = ((u / .30).frac() - .5).abs().gt(.462); w = wood(g, v, u, a * 3 + k, (.040, .020, .010), (.165, .086, .040)); st = ((v - .55).abs().min((v - 1.95).abs()).min((v - 3.2).abs())).lt(.07); sd = (((u / .30).frac() - .5) * ((u / .30).frac() - .5) * .09 + ((v - .55).abs().min((v - 1.95).abs()).min((v - 3.2).abs())) * ((v - .55).abs().min((v - 1.95).abs()).min((v - 3.2).abs()))).sqrt().lt(.030) * st; ring = (((u.abs() - .72) * (u.abs() - .72) + (v - 1.3) * (v - 1.3)).sqrt() - .10).abs().lt(.018); c = g.mul(w[0], 1 - .8 * j); c = g.mix(c, (.045, .040, .036), st); c = g.mix(c, (.42, .27, .10), ring); M[TDOR] = g.done(g.pbr(c, .42 + .2 * w[2] - .1 * st, g.bump(w[2] * .003 - j * .010 + st * .010 + sd * .016 + ring * .02, 1, .9), spec=.45, metal=(st * .8).max(ring)))
    # frames: carved, gilded over red clay, some dark or coloured
    g = G('tfrm'); u, v, a = g.u, g.vv, g.ax; fr = a.floor(); i = a - fr; f = g.noise(g.P, 7, 5, .65); f2 = g.noise(g.P, 40, 3, .6); lip = v.lt(.15).max(v.gt(.67) * v.lt(.90)); mid = v.gt(.18) * v.lt(.64); plain = fr.gt(.5) * fr.lt(1.5); egg = ((u * 9 + i * 3).frac() - .5).abs(); leaf = ((u * 9 + i * 3) * 2 * math.pi).sin() * ((v - .40) * 13).cos(); carve = mid * (1 - plain) * (leaf * .5 + .5) + lip * ((u * 26).frac() - .5).abs().step(.42, .16) * .6; gold = g.mix((.62, .385, .135), (.24, .075, .035), (f.step(.50, .74) * .7 + (1 - carve) * mid * .25).sat()); gold = g.mul(gold, .55 + .55 * f + .25 * carve); pick = lambda k: fr.gt(k - .5) * fr.lt(k + .5); body = g.mix((.080, .040, .018), (.018, .015, .014), pick(2)); body = g.mix(body, (.170, .012, .018), pick(3)); c = g.mix(gold, g.mul(body, .6 + .8 * f), mid * (pick(1).max(pick(2)).max(pick(3)))); me = 1 - mid * (pick(1).max(pick(2)).max(pick(3))); c = g.mix(c, (.022, .015, .010), (1 - g.ao(.05)).step(.2, .9) * .5); M[TFRM] = g.done(g.pbr(c, .30 + .30 * f, g.bump(carve * .016 + f2 * .002, 1, .9), metal=me * .85, spec=.5))
    g = G('twax'); M[TWAX] = g.done(g.pbr((.62, .50, .36), .5, em=(1, .42, .12), emk=(g.vv * 4).sat() * .35)); g = G('tlit'); M[TLIT] = g.done(g.emis(g.mix((1, .60, .22), (1, .34, .07), (1 - g.vv / .9).sat()), 5.0)); g = G('tgld'); x, y = g.u, g.vv - 1.75; r = ((x / 1.95) * (x / 1.95) + (y / 2.6) * (y / 2.6)).sqrt(); M['gold'] = g.v(0.); rings = .85 + .3 * g.noise(g.vec(x * .8, y * .5, 1), 1.2, 3); M[TGLD] = g.done(g.emis(g.mix((1, .62, .22), (1, .36, .08), r.sat()), M['gold'] * (.25 + .9 * (1 - r).sat()) * rings)); g = G('tglow'); M[hall.GLOW] = g.done(g.emis((1, .55, .19), 9.0))
    # the paintings: varnished canvas; their picture is laid in new for every frame
    g = G('tpnt'); u, v = g.u, g.vv; im = bpy.data.images.new('atlas', 16, 16); n = g.t.nodes.new('ShaderNodeTexImage'); n.image = im; n.extension = 'EXTEND'; n.interpolation = 'Linear'; g.put(n.inputs[0], g.vec(u, v)); M['atlas'] = n; vo = g.t.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; g.put(vo.inputs['Vector'], g.scale(g.P, 34)); cr = (S(g, vo.outputs['Distance'])).lt(.022); wv = (g.px * 900).sin() * (g.pz * 900).sin(); f = g.noise(g.P, 22, 4); M[TPNT] = g.done(g.pbr(g.scale(S(g, n.outputs[0]), .95), .34 + .16 * f, g.bump(f * .0016 + wv * .00025 - cr * .0004, 1, .8), spec=.30))
    M[hall.PIL] = M[TAXL]; return M
TPH, TAP = math.radians(198), 22.; _r = 25.84 + 16 + TAP; TCX, TCZ = 8.4 + math.sin(math.radians(18)) * _r, -253 + math.cos(math.radians(18)) * _r; TY0 = YB
class Wall: # the paintings: where they hang, and what each sitter is up to
    def __init__(k):
        T = np.loadtxt(HERE + 'data/por.txt'); k.n = len(T); k.d, k.f, k.shape, k.fr = [T[:, i].astype(int) for i in (1, 2, 3, 4)]; k.hw, k.hh, k.crop, k.Tw = T[:, 5], T[:, 6], T[:, 7], T[:, 8]; k.o, k.X, k.U, k.N = T[:, 9:12], T[:, 12:15], T[:, 15:18], T[:, 18:21]; k.lamp = T[:, 21] > 0; p = np.loadtxt(HERE + 'data/tpath.txt'); k.tt, k.path = p[:, 0], p[:, 1:]
        r = np.random.default_rng(9); k.c = np.zeros(k.n, int); last = []; bag = [] # neighbours are never the same person
        for i in range(k.n):
            if len(bag) < 12: bag += [q for q in r.permutation(actors.NC) if q not in (11, 36, 28)]
            near = [j for j in last if np.linalg.norm(k.o[j] - k.o[i]) < 7]; use = {k.c[j] for j in near}; j = next((q for q in range(len(bag)) if bag[q] not in use), 0); k.c[i] = bag.pop(j); last = last[-60:] + [i]
        k.c[[711, 712, 626, 713]] = 4, 23, 30, 31 # those that hang beside the last doorway, seen closest of all
        k.flip = r.random(k.n) < .5; k.h = r.random((k.n, 12)); q = r.random(k.n); k.kind = np.where(q < .42, 0, np.where(q < .60, 1, np.where(q < .84, 2, 3))) # 0 watches 1 dozes 2 whispers with a neighbour 3 bows
        k.kind[[711, 712, 626, 713]] = 0, 3, 0, 0
        k.nb = np.zeros(k.n) # which side the nearest neighbour hangs
        for i in range(k.n): d = k.o - k.o[i]; m = (k.f == k.f[i]) & (np.abs(d[:, 1]) < 1.6) & (np.arange(k.n) != i); s = d @ k.X[i]; k.nb[i] = np.sign(s[m][np.argmin(np.abs(s[m]))]) if m.any() else 1
    def at(k, t): return np.array([np.interp(t, k.tt, k.path[:, j]) for j in range(3)])
    def act(k, i, t): # one sitter at one moment
        h = k.h[i]; A = dict(actors.STILL); kd = k.kind[i]; ps = lambda f, p: math.sin(t * f + p * 6.283); n1 = lambda f, p: .6 * ps(f, p) + .4 * ps(f * 1.73, p * 3 + .3); sm = lambda a, b, x: float(smooth_((x - a) / (b - a)))
        def aim(q): # where the owl is, as the sitter sees it
            d = k.at(q) - k.o[i]; x, y, z = d @ k.X[i], d @ k.U[i], max(.6, d @ k.N[i]); return math.atan2(x, z), math.atan2(y, math.hypot(x, z)), float(np.linalg.norm(d))
        # the moment it notices: when the owl comes near its floor or close by
        if not hasattr(k, 'wake'): k.wake = {}
        if i not in k.wake: ts = np.arange(59, 77, .1); dist = np.array([aim(q)[2] for q in ts]); near = np.where(dist < 17 + 10 * h[0])[0]; k.wake[i] = (ts[near[0]] if len(near) else ts[np.argmin(dist)]) + .7 * h[1], ts[np.argmin(dist)], dist.min()
        tw, tc, dm = k.wake[i]; tw0 = 59.6 + 2.0 * h[1] if tw < 60.4 else tw; w = sm(tw0, tw0 + .75, t); seen = sm(tw0 - .22, tw0 + .12, t)
        ya = np.mean([aim(t - .10 - .07 * j)[0] for j in range(5)]); pa = np.mean([aim(t - .10 - .07 * j)[1] for j in range(5)]); y0, p0, _ = aim(t); yh, phh = float(np.clip(ya * .72, -.72, .72)), float(np.clip(-pa * .60, -.40, .34)); gy, gp = float(np.clip(y0 - yh, -.42, .42)), float(np.clip(-p0 - phh, -.30, .26))
        idle = (.34 * (h[2] - .5) * 2 + .10 * n1(.5, h[3]), .03 + .05 * n1(.41, h[4])); gi = (.16 * math.floor(2 * ps(.9, h[5]) + .5) / 2, .05 * ps(.7, h[6])); A['breath'] = math.sin(t * (1.5 + .5 * h[7]) + h[8] * 6.283); A['lean'] = .035 * n1(.37, h[9]); A['roll'] = .035 * n1(.45, h[10]) + .05 * (h[11] - .5)
        bl_ = 0 # blinking
        per = 2.3 + 2.4 * h[3]; x = ((t + 9 * h[5]) % per); bl_ = max(0, 1 - abs(x - .09) / .09) if x < .18 else 0; x = ((t + 7 * h[6]) % (per * 1.7)); bl_ = max(bl_, max(0, 1 - abs(x - .09) / .09) if x < .18 else 0)
        yaw, pit, gx, g_y = idle[0], idle[1], gi[0], gi[1]; talk = lambda a: max(0, .55 * abs(math.sin(t * 9.3 + 5 * h[2])) * (.5 + .5 * math.sin(t * 2.9 + 9 * h[4])) + .25 * abs(math.sin(t * 14.1 + h[7]))) * a
        if kd == 1: # asleep; most start awake as the owl sweeps by
            stays = h[0] < .35; w = 0 if stays else w; seen = 0 if stays else seen; s = 1 - w; j = math.exp(-((t - tw0 - .16) / .14) ** 2) if not stays else 0; A['blink'] = s; A['roll'] += s * .20 * (1 if h[2] > .5 else -1); pit = .30 + .035 * A['breath']; yaw = idle[0] * .6; A['speak'] += s * .12 * max(0, A['breath']); A['brow'] += .9 * j; A['speak'] += .45 * j; pit -= .25 * j
        if kd == 2: # whispering to the one beside
            on = .5 + .5 * math.sin(t * 1.1 + h[8] * 6.283); s = 1 - w * (1 - sm(tw0 + 2.4, tw0 + 3.4, t)); yaw = k.nb[i] * (.42 + .10 * h[2]) + .05 * n1(1.1, h[4]); pit = .04 + .05 * n1(1.4, h[5]); gx = k.nb[i] * .30; A['speak'] += talk(s) * (on > .42); A['smile'] += .5 * s * (1 - on); A['roll'] += k.nb[i] * .07 * s; w = 1 - s
        A['yaw'] = yaw * (1 - w) + yh * w; A['pitch'] = pit * (1 - w) + phh * w; A['gx'] = gx * (1 - seen) + float(np.clip(y0 - A['yaw'], -.5, .5)) * seen; A['gy'] = g_y * (1 - seen) + float(np.clip(-p0 - A['pitch'], -.30, .28)) * seen
        if kd == 2 and w < .5: A['gx'], A['gy'] = gx * (1 - w) + A['gx'] * w, g_y
        u = t - tw0; A['brow'] += (.85 * math.exp(-max(0, u - .3) / 1.1) * sm(0, .25, u)) * (kd != 1 or w > 0) + .12 * n1(.8, h[9]); A['smile'] += (.15 + .55 * h[7]) * w * sm(.4, 1.4, u) + .12; A['speak'] += .22 * math.exp(-((u - .45) / .35) ** 2) * (h[6] > .45)
        if kd == 3: b = math.exp(-((t - tc) / .55) ** 2); A['pitch'] += .42 * b; A['gy'] -= .22 * b; A['blink'] = max(A['blink'], .55 * b); A['lean'] += 0
        cl = COLLAR.setdefault(int(k.c[i]), actors.design(int(k.c[i]))['collar']); A['pitch'] = min(A['pitch'], {1: .10, 3: .20, 4: .20, 5: .16}.get(cl, .36)) # a stiff ruff leaves little room to nod
        A['blink'] = min(1, max(A['blink'], bl_)); A['brow'] = min(1.2, max(-.3, A['brow'])); A['speak'] = min(.85, max(0, A['speak'])); A['smile'] = min(.9, A['smile']); return A
def smooth_(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
WALLP = None; EASEL = [None]; COLLAR = {}
def walls(): global WALLP; WALLP = WALLP or Wall(); return WALLP
def onscreen(w, C, W, H, zoom=1.0): # every painting the lens can see, and how tall it stands in the picture
    p, r, u, f, hf = [np.array(q, float) for q in C[:4]] + [C[4][0]]; fl = W / 2 / math.tan(hf / 2); d = w.o - p; z = d @ f; x, y = d @ r / np.maximum(z, .1) * fl, d @ u / np.maximum(z, .1) * fl; h = 2 * w.hh / np.maximum(z, .3) * fl; facing = -(d * w.N).sum(1) > .3; ok = (z > .4) & facing & (np.abs(x) < W / 2 + h * .8) & (np.abs(y) < H / 2 + h * .8); return np.where(ok)[0], h
def gallery(C, t, W, H, spp, tmp, name): # draws all the sitters in view into one sheet, then paints it
    w = walls(); ids, h = onscreen(w, C, W, H); hs = np.clip(h[ids] * 1.12, 22 * W / 1920, 760 * W / 1920).astype(int) + 2; od = np.argsort(-hs, kind='stable'); AW = max(1024, int(2300 * W / 1920)); x = y = row = 0; near = 0.; place = {}
    for j in od:
        H_ = int(hs[j]); w_ = int(H_ * w.hw[ids[j]] / w.hh[ids[j]]); gx, gy = int(w_ * 1.24) + 3, int(H_ * 1.15) + 3
        if x + gx > AW: x = 0; y += row; near += .75 * row / 100 / .37; row = 0
        if not x: row = gy
        place[ids[j]] = (x + gx // 2 - w_ // 2, y + gy // 2 - H_ // 2, w_, H_, near); x += gx
    AH = max(32, y + row + 2); E = EASEL[0]
    if E is None: actors.easel_scene(AW, AH, spp); E = EASEL[0] = actors.Easel(); bpy.context.scene.cycles.use_auto_tile = False
    E.clear(); E.frame(AW, AH)
    for i, (X, Y, w_, H_, near) in place.items():
        a = w.act(i, t); fl_ = -1 if w.flip[i] else 1
        if fl_ < 0: a = dict(a, yaw=-a['yaw'], gx=-a['gx'], roll=-a['roll'], lean=-a['lean'])
        E.stage(i, int(w.c[i]), a, X + w_ / 2, -(Y + H_ / 2), H_, w_, w.crop[i], near)
    actors.render_raw(tmp + '/g'); a = np.fromfile(tmp + '/g.raw', np.float32).reshape(AH, AW, 5)[..., :3]; out = np.zeros((AH, AW, 3), np.float32); uv = np.zeros((w.n, 4), np.float32)
    for i, (X, Y, w_, H_, _) in place.items():
        q = E.S[(int(w.c[i]), i in actors.CLOSE)]; hi = q.d['high'] * w.crop[i]; up = .5 - (q.top + .035) / hi; o = paint.paint(a[Y:Y + H_, X:X + w_].copy(), int(w.c[i]), (q.d['ox'] / hi, up + .14 / hi, .17 / hi)); out[max(0, Y - 2):Y + H_ + 2, max(0, X - 2):X + w_ + 2] = cv2.copyMakeBorder(o, min(2, Y), 2, min(2, X), 2, cv2.BORDER_REPLICATE)[:AH - max(0, Y - 2), :AW - max(0, X - 2)]; uv[i] = (X / AW, 1 - (Y + H_) / AH, w_ / AW, H_ / AH)
        if w.flip[i]: uv[i, 0] += uv[i, 2]; uv[i, 2] *= -1
    cv2.imwrite(tmp + f'/{name}.png', (np.clip(out, 0, 1)[..., ::-1] ** (1 / 2.2) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]); np.save(tmp + f'/{name}.npy', uv); return len(place), (AW, AH)
def tstill():
    H = hall.hmaterials(); M = materials(); M.update({k: x for k, x in H.items() if k not in M}); M = tmaterials(M); v, t = load(HERE + 'data/tow.bin'); w = walls(); f = np.unique(t[t[:, 3] == TFRM][:, :3]); i = np.round(v[f, 5]).astype(int); v = v.copy(); v[f, 5] = w.fr[i] + .02 + .95 * ((i * .618) % 1)
    for m in np.unique(t[:, 3]):
        q = t[t[:, 3] == m][:, :3]; o = mesh(f't{m}', v, q, M.get(int(m), M[hall.WALL])); o.visible_shadow = int(m) not in (TLIT, hall.GLOW)
        if m == TPNT: u = np.unique(q); M['canvas'] = (o, v[u, 3:6].copy())
    L = np.loadtxt(HERE + 'data/tlights.txt'); M['lamps'] = [(q, light('POINT', q[:3], (1, .56, .24), KL * .62 * q[3], .09)) for q in L]; M['pics'] = []
    for i in np.where(w.lamp)[0]: ks = .80 + .30 * w.hh[i]; p = w.o[i] + w.U[i] * (w.hh[i] + .075 + .105 * w.hh[i] + .05 + .30 * ks) + w.N[i] * (.26 + .16 * w.hh[i]) * .95; M['pics'].append((i, p, light('POINT', p, (1, .60, .28), KL * .42 * w.hh[i] ** 1.5, .04)))
    wd = bpy.data.worlds.new('w'); bpy.context.scene.world = wd; b = wd.node_tree.nodes.get('Background') or wd.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = (.02, .014, .009, 1); b.inputs[1].default_value = .3
    if not wd.node_tree.nodes.get('World Output'): wd.node_tree.links.new(b.outputs[0], wd.node_tree.nodes.new('ShaderNodeOutputWorld').inputs[0])
    return M
def surge(p, T, D): x = T - D[1] - .10 - np.linalg.norm(np.array(p) - D[2:5]) / 24; q = min(1, max(0, x / .8)); return .80 + .24 * q ** 3 * (q * (q * 6 - 15) + 10) + (.34 * math.exp(-x * 1.5) * min(1, x * 7) if x > 0 else 0)
def room_on(M, t): # the star room is only switched on once its doorway comes into view
    on = t >= 71.9
    for o in M.get('room', []): o.hide_render = not on
    for q, o in M.get('olamps', []): o.hide_render = not on
    if 'roommoon' in bpy.data.objects: bpy.data.objects['roommoon'].hide_render = not on
    return on
def tmoving(M, frame, new, t, sheet, on=False):
    D = np.loadtxt(frame + '/door.txt'); G_ = []
    for q, o in M['lamps']: k = surge(q[:3], t, D); o.data.energy = KL * .62 * q[3] * k; G_.append((*q[:3], q[3] * k, 0))
    w = walls()
    for i, p, o in M['pics']: k = surge(p, t, D) * (1 + .05 * math.sin(t * 9 + i) * math.sin(t * 5.3 + i * 2)); o.data.energy = KL * .42 * w.hh[i] ** 1.5 * k; G_.append((*p, w.hh[i] * k, 1))
    v, tr = load(frame + '/tdyn.bin'); vel = np.fromfile(frame + '/tdynv.bin', np.float32).reshape(-1, 3)
    for m in np.unique(tr[:, 3]): o = mesh(f'y{m}', v, tr[tr[:, 3] == m][:, :3], M.get(int(m), M[hall.WALL]), vel=vel); o.visible_shadow = int(m) not in (TLIT, hall.GLOW, TGLD); new.append(o)
    v, tr = load(frame + '/trail.bin')
    for m in np.unique(tr[:, 3]): o = mesh(f'z{m}', v, tr[tr[:, 3] == m][:, :3], M.get(int(m), M[hall.WALL])); o.visible_shadow = int(m) not in (TLIT, hall.GLOW); new.append(o)
    for q in np.loadtxt(frame + '/tdlights.txt', ndmin=2): new.append(light('POINT', q[:3], (1, .56, .24), KL * .62 * q[3] * surge(q[:3], t, D), max(.09, q[4] * .12))); G_.append((*q[:3], q[3], 0))
    M['gold'].o.default_value = 5.0 * D[0] + .02; o, uvi = M['canvas']; uv = np.load(sheet + '.npy')[np.round(uvi[:, 2]).astype(int)]; A = np.stack([uv[:, 0] + (uvi[:, 0] * .5 + .5) * uv[:, 2], uv[:, 1] + (uvi[:, 1] * .5 + .5) * uv[:, 3], 0 * uv[:, 0]], 1).astype(np.float32); o.data.attributes['uva'].data.foreach_set('vector', A.ravel()); o.data.update(); old = M['atlas'].image; im = bpy.data.images.load(sheet + '.png'); im.colorspace_settings.name = 'sRGB'; M['atlas'].image = im; bpy.data.images.remove(old); np.savetxt(frame + '/glow.txt', np.array(G_), fmt='%.5g')
