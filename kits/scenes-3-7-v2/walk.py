# the walkway and the two duellists: surfaces, lights and assembly
import sys, os, json, math; HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; KIT = os.path.normpath(HERE + '../scenes-1-2-v2') + '/'; sys.path.insert(0, KIT)
import bl
from bl import *
import hall, sea, lanterns
SKH, SKF, JACK, TROU, BOOT, EYEB, LASH, CLOTHW, ROD2, TIP2 = 140, 142, 144, 146, 148, 150, 152, 154, 156, 158; PAVE, BOOKW, WINL, SHAD, WCOP, LEATH = range(160, 166); XC, ZC = 8.4, -173.4
Md = np.array([math.sin(math.radians(-33)) * math.cos(math.radians(17)), math.sin(math.radians(17)), -math.cos(math.radians(-33)) * math.cos(math.radians(17))])
def own_photos():
    for n, L, h in (('pave', 3.3, .075), ('wool', .30, .0014), ('leath', .42, .0016)):
        bl.PHOTO[n] = [L, h]
        for k in ('col', 'rgh', 'hgt'): im = bpy.data.images.load(HERE + f'tex/{n}_{k}' + ('.png' if k == 'hgt' else '.jpg')); im.name = f'{n}_{k}'; im.colorspace_settings.name = 'sRGB' if k == 'col' else 'Non-Color'; bl.PICS[f'{n}_{k}'] = im
def ell(g, u, v, cx, cy, a, b, ang=0): # soft ellipse mask on the face
    x, y = u - cx, v - cy; ca, sa = math.cos(ang), math.sin(ang); X, Y = (x * ca + y * sa) / a, (y * ca - x * sa) / b; return 1 - (X * X + Y * Y).sqrt()
def materials():
    own_photos(); M = {}
    # the paving: photographed irregular slabs, worn to a sheen along the middle, damp in the hollows, with the duelling ring let into it in brass
    g = G('pave'); X, Z = g.px - XC, g.py - 173.4; pc, ph, pr = photo(g, 'pave', g.px, g.py, 3.3); P = g.P; f = g.noise(P, 2.1, 6, .62); big = g.noise(P, .33, 4); c = g.mul(toned(g, pc, (1.0, .97, .94), .45, 3.0), (.60 + .75 * f) * (.66 + .62 * big)); r = (X * X + Z * Z).sqrt(); an = Z._m('ARCTAN2', X); ln = lambda d, w: 1 - d.abs().step(w - .006, w + .006); inn = ln(r - 4.6, .055).max(ln(r - 4.25, .025)).max(ln(r - 1.35, .05)); q = an * 10 / (2 * math.pi); fr = (q - (q + .5).floor()).abs() * 2 * math.pi / 10 * r; inn = inn.max((fr - .16 * (1 - (r - 1.6) / 2.35)).lt(0) * r.gt(1.6) * r.lt(3.95)); inn = inn * g.noise(P, 5, 4, .6).step(.34, .46)
    ph0 = ph * (1 / .075); wet = big.step(.46, .66) * ph0.step(.62, .40); c = g.mul(c, 1 - .42 * wet); c = g.mix(c, (.33, .195, .075), inn * .85); wear = (1 - X.abs().step(1.2, 4.2)) * g.noise(P, .6, 4).step(.35, .7)
    M[PAVE] = g.done(g.pbr(c, (pr * .55 + .42 - .16 * wear - .42 * wet).max(.13), g.bump(ph * (1 - .55 * wet) + f * .006 + g.noise(P, 30, 3) * .0012 * (1 - wet) - inn * .004, 1, .85), spec=.5, metal=inn * .7))
    for k in (0, 1):
        F = json.load(open(HERE + f'data/face{k}.json')); el, er, mo, no = F['eyeL'], F['eyeR'], F['mouth'], F['nose']
        # skin, warmer on lips, nose, cheeks and knuckles, with pores and a little stubble
        for face in (0, 1):
            g = G(f'skin{k}{face}'); u, v, w = g.u, g.vv, g.ax; R = g.vec(u, v, w); base = ((.375, .225, .160), (.255, .145, .095))[k]; n1, n2 = g.noise(R, 26, 5, .62), g.noise(R, 420, 2); c = g.mul(g.scale(g.vec(1, 1, 1), base), .80 + .34 * n1); red = (.30, .115, .090) if k == 0 else (.20, .075, .055)
            if face:
                U = u.abs(); fr_ = w.step(no[2] - .115, no[2] - .055); lips = ell(g, u, v, 0, mo[1] - .001, .026, .0095).step(.0, .5) * fr_; cheek = ell(g, U, v, el[0] + .012, (el[1] + mo[1]) / 2, .034, .030).step(0, .9) * fr_; nose = ell(g, u, v, 0, no[1] + .002, .018, .018).step(0, .9) * fr_; c = g.mix(c, red, (lips * .55 + cheek * .12 + nose * .12).sat())
                hair = g.noise(g.vec(u * 900 + v * 420, v * 160, w * 60), 1, 3, .6); brow = ell(g, U, v, el[0] + .002, el[1] + .0225, .026, .0062, .16).step(.0, .45) * fr_ * hair.step(.36, .56); c = g.mix(c, ((.075, .040, .022), (.020, .014, .011))[k], brow * .9); beard = ell(g, u, v, 0, mo[1] - .012, .060, .044).step(0, .5) * fr_ * (1 - lips) * n2.step(.40, .64); c = g.mix(c, (.10, .075, .062) if k == 0 else (.022, .016, .013), beard * (.20 if k == 0 else .46)); rim = ell(g, U, v, el[0], el[1], .019, .0115).step(-.12, .25) * fr_; c = g.mix(c, red, rim * .35)
            else: nail = 0
            M[(SKH if face == 0 else SKF) + k] = g.done(g.pbr(c, .44 + .16 * n1, g.bump(n2 * .00022 + n1 * .0009, 1, .8), spec=.42, sss=.10))
        # eyes
        g = G(f'eye{k}'); du, dv = g.u.abs() - el[0], g.vv - el[1]; r = (du * du + dv * dv).sqrt(); front = g.ax.gt(el[2] + .004); iris = r.step(.0062, .0056) * front; pup = r.step(.0026, .0022) * front; ic = ((.13, .20, .16), (.17, .085, .03))[k]; c = g.mix((.60, .56, .52), g.mul(g.scale(g.vec(1, 1, 1), ic), .6 + .9 * g.noise(g.vec(dv._m('ARCTAN2', du) * 9, r * 200, 0), 1, 3)), iris); c = g.mix(c, (.004, .004, .005), pup); M[EYEB + k] = g.done(g.pbr(c, .06, spec=.6, coat=.6))
        g = G(f'lash{k}'); tr = g.t.nodes.new('ShaderNodeBsdfTransparent'); hair = g.noise(g.vec(g.u * 1500, g.vv * 60, 0), 1, 2).gt(.52); M[LASH + k] = g.done(g.mixs(S(g, tr.outputs[0]), g.pbr((.02, .014, .011), .6), hair * .85))
        # wool: a photographed weave dyed deep, lined, hemmed with a band of couched metal thread
        dye = ((.0105, .066, .070), (.112, .0135, .024))[k]; line = ((.090, .056, .022), (.050, .058, .088))[k]; metal = ((.50, .315, .115), (.44, .46, .52))[k]; robe = ((.034, .038, .046), (.040, .034, .040))[k]
        g = G(f'cloth{k}'); u, v, a = g.u, g.vv, g.ax; code = (a * .5).floor(); ins = (a - code * 2).gt(.9999); ed = (a - code * 2) - ins; is_robe = code.gt(2.5); hood = code.gt(.5) * code.lt(1.5); wc, wh, wr = photo(g, 'wool', u, v, .30); lum = g.dot(wc, (.33, .33, .33)); nap = g.noise(g.vec(u, v, k * 3), 34, 5, .68); age = g.noise(g.vec(u, v, k * 3 + 9), 2.2, 5, .62)
        c = g.mix(g.mix(dye, line, ins * (1 - is_robe)), robe, is_robe); c = g.mul(c, (.45 + 3.6 * lum) * (.66 + .62 * nap) * (.66 + .66 * age)); dust = (.24 - ed).step(0, .24) * age.step(.42, .66) * (1 - ins); c = g.mix(c, (.085, .078, .070), dust * .34)
        run_ = ed.gt(.012) * ed.lt(.056); line2 = ed.gt(.066) * ed.lt(.074); s = (u + v) * 44; wave = ((s * 1.0).sin() * .011 + .034 - ed).abs().lt(.0052).max((((s * 1.0 + math.pi).sin()) * .011 + .034 - ed).abs().lt(.0052)); dotp = ((s * 2.0).sin().abs().lt(.35)) * (ed - .034).abs().lt(.004); edge = ((ed - .0145).abs().lt(.0030)).max((ed - .0535).abs().lt(.0030)); trim = ((run_ * wave.max(dotp).max(edge)).max(line2)) * (1 - ins * .6); th = g.noise(g.vec(u * 900, v * 900, 1), 1, 2); worn = g.noise(g.vec(u, v, 5), 26, 4, .65).step(.62, .76); trim = trim * (1 - .7 * worn); c = g.mix(c, g.mul(g.scale(g.vec(1, 1, 1), dye), .35), run_ * (1 - is_robe) * .6); c = g.mix(c, g.mul(g.scale(g.vec(1, 1, 1), metal), .5 + .9 * th), trim)
        M[CLOTHW + k] = g.done(g.pbr(c, .90 - .50 * trim, g.bump(wh * 1.0 + nap * .0011 + trim * (.0016 + th * .0008) + age * .004, 1, .95), spec=.22, metal=trim * .65, sheen=.10))
        g = G(f'jacket{k}'); R = g.vec(g.u, g.vv, g.ax); wc, wh, wr = photo(g, 'wool', g.u + g.ax, g.vv, .30); lum = g.dot(wc, (.33, .33, .33)); n = g.noise(R, 30, 5, .66); fold = g.noise(g.vec(g.u * 1.0, g.vv * 2.6, g.ax), 9, 4, .5, .6); seam = (g.u.abs()).lt(.004) * g.ax.gt(.05); but = 0; M[JACK + k] = g.done(g.pbr(g.mul(g.scale(g.vec(1, 1, 1), robe), (.5 + 3.4 * lum) * (.65 + .6 * n) * (1 - .6 * seam)), .88, g.bump(wh + n * .001 + fold * .020 - seam * .003, 1, .9), spec=.22, sheen=.08))
        g = G(f'trousers{k}'); R = g.vec(g.u, g.vv, g.ax); n = g.noise(R, 40, 5, .66); fold = g.noise(g.vec(g.u, g.vv * 1.8, g.ax), 11, 4, .5, .8); M[TROU + k] = g.done(g.pbr(g.mul((.030, .029, .032), .6 + .8 * n), .85, g.bump(fold * .022 + n * .001, 1, .9), spec=.25))
        # tin-glazed boots: leather, creased at the ankle, scuffed at the toe, stacked sole
        g = G(f'boot{k}'); u, v, w = g.u, g.vv, g.ax; R = g.vec(u, v, w); lc, lh, lr = photo(g, 'leath', w + u * .5, v, .42); n = g.noise(R, 14, 5, .64); crease = g.noise(g.vec(u * .5, v * 3.2, w * .5), 26, 3, .5, .5) * v.step(.07, .10) * v.step(.20, .14); sole = v.lt(.017); welt = (v - .0195).abs().lt(.0022); cuff = v.gt(.300); c = g.mul(toned(g, lc, (1.0, .72, .50), .35, .75), .62 + .7 * n); c = g.mix(c, (.115, .085, .060), (v.step(.075, .015) * n.step(.46, .66) * .55)); c = g.mix(c, (.020, .014, .010), sole.max(cuff * .5)); M[BOOT + k] = g.done(g.pbr(c, (.36 + .30 * n + .3 * sole).sat(), g.bump(lh * 1.4 + crease * .010 + n * .0012 - welt * .002 - cuff * .001, 1, .9), spec=.5))
        g = G(f'rod{k}'); s, l = g.u, g.vv; gr = g.noise(g.vec(s * .6, l * 9, 0), 5, 6, .6); M[ROD2 + k] = g.done(g.pbr(g.mix(((.090, .046, .020), (.045, .026, .018))[k], ((.23, .125, .056), (.115, .068, .045))[k], gr), .30 + .22 * gr, g.bump(gr * .0004, 1), spec=.5, coat=.35)); g = G(f'tip{k}'); M[TIP2 + k] = g.done(g.emis(((1, .06, .06), (1, .48, .12))[k], 1.6))
    g = G('wcop'); f = g.noise(g.P, 1.9, 6, .6); b_ = g.noise(g.P, .5, 3); q = g.nx.abs().gt(.7); j_ = (((g.py if True else 0) / 1.05 + g.rnd(g.px.floor(), 1, 1)).frac() - .5).abs().gt(.488); c = g.mul(g.mix((.22, .185, .155), (.37, .32, .27), b_), (.55 + .8 * f) * (1 - .7 * j_)); c = g.mix(c, (.040, .050, .030), g.noise(g.P, 2.6, 6, .7).step(.56, .74) * .55); M[WCOP] = g.done(g.pbr(c, .84, g.bump(f * .022 + g.noise(g.P, 14, 4, .65) * .007 - j_ * .012, 1, .9), spec=.35))
    g = G('winl'); u, v, ax = g.u, g.vv, g.ax; rose = ax.gt(2); r = (u * u + v * v).sqrt(); an = v._m('ARCTAN2', u); cell = g.rnd((r * 4).floor(), (an * 10 / (2 * math.pi) + (r * 4).floor() * .5).floor(), 3); cx, cy = (u * 2.5), (v * 9); dia = g.rnd((cx + cy).floor(), (cx - cy).floor(), 5); lead = ((cx + cy).frac() - .5).abs().gt(.455).max(((cx - cy).frac() - .5).abs().gt(.455)); lr = ((r * 4).frac() - .5).abs().gt(.46).max(((an * 10 / (2 * math.pi) + (r * 4).floor() * .5).frac() - .5).abs().gt(.475)); k_ = rose * cell + (1 - rose) * dia; ld = rose * lr + (1 - rose) * lead; col = g.mix((1.0, .46, .12), (1.0, .66, .32), k_); col = g.mix(col, (.55, .72, .42), k_.gt(.86) * .55); M[WINL] = g.done(g.emis(col, (1 - .93 * ld) * (.62 + .55 * k_) * (.75 + .5 * g.noise(g.P, .9, 3)) * (rose * 1.5 + (1 - rose) * ax * 1.35)))
    g = G('bookw'); q = g.nx.abs().gt(.7); U = q * g.py + (1 - q) * g.px; y = g.pz - .42; sh = y / .62; ro = sh.floor(); fy = sh - ro; x = U / .055 + g.rnd(ro, 1, 1) * 9; i = x.floor(); fx = x - i; hg = .60 + .30 * g.rnd((i / 3).floor(), ro, 2); cs = g.rnd(i, ro, 4); c = g.mix(g.mix((.20, .045, .03), (.035, .10, .085), cs.gt(.35)), g.mix((.05, .06, .14), (.20, .12, .045), cs.gt(.85)), cs.gt(.62)); c = g.mul(c, .5 + .8 * g.rnd(i, ro, 9)); c = g.mix(c, (.36, .23, .08), ((fy - .16).abs().lt(.014)).max((fy - .55).abs().lt(.012))); c = g.mix(c, (.010, .007, .005), fy.gt(hg + .07)); c = g.mix(c, (.11, .06, .03), fy.lt(.07).max(((U / 2.6).frac() - .5).abs().gt(.466))); M[BOOKW] = g.done(g.pbr(c, .6, g.bump((fx * math.pi).sin() * .010, 1), spec=.4)); g = G('shad'); M[SHAD] = g.done(g.pbr((.01, .008, .006), 1)); g = G('leath_'); M[LEATH] = g.done(g.pbr(g.mix((.22, .05, .035), (.05, .10, .10), g.ax.gt(.5)), .5))
    g = G('ocean'); P = g.P; dst = g.path('Ray Length'); n = g.noise(g.scale(P, (1, .8, 1)), .055, 6, .62) * 1.6 + g.noise(g.scale(P, (1, .7, 1)), .34, 5, .6) * .22; M['ocean'] = g.done(g.pbr((.0025, .006, .010), .14, g.bump(n, 1, .55), spec=.5, ior=1.33)); return M
def castle(M, near=True): # a real piece of the castle, standing beyond the right-hand arches
    v, t = load(KIT + 'data/static.bin'); c = v[t[:, 0], :3]; k = (c[:, 0] > 31.4) & (c[:, 0] < 107) & (c[:, 2] > -65.5) & (c[:, 2] < 4.6) & (c[:, 1] > 6) & ~np.isin(t[:, 3], (sea.FALL, sea.TERRAIN, sea.ROCK)); t = t[k]; sh = np.array([-54 + 62, -36.81, -84 - 79.2, 0, 0, 0], np.float32); v = v + sh
    for m in np.unique(t[:, 3]):
        if int(m) in M: o = mesh(f'c{m}', v, t[t[:, 3] == m][:, :3], M[int(m)]); o.visible_shadow = int(m) not in (sea.LAMP, sea.WINDOW)
def still(outside=True):
    H = hall.hmaterials(); M = materials(); M.update({k: x for k, x in H.items() if k not in M}); v, t = load(HERE + 'data/walk.bin')
    for m in np.unique(t[:, 3]):
        o = mesh(f'w{m}', v, t[t[:, 3] == m][:, :3], M.get({hall.VAULT: hall.TIMB, hall.PLANK: hall.OAK}.get(int(m), int(m)), M[hall.WALL])); o.visible_shadow = bool(m != WINL)
    K = lanterns.Kit(); K.p.setdefault('iron', ([], []))
    for q in np.loadtxt(HERE + 'data/wlamps.txt'):
        p = q[:3].astype(float); s = 1 if p[0] < XC else -1
        if q[3] == 0:
            d = p.copy(); K.lathe('iron', d, [(.17, 0), (.17, .03), (.13, .05), (.06, .09), (.05, .16), (.10, .19), (.10, .21), (.02, .22)], 14); c = p + [0, .22 + .28 * 1.15, 0]; K.lantern(c, np.array([1., 0, 0]), np.array([0, 0, 1.]), 1.15); light('POINT', c, (1, .56, .24), 39.5 * 1.7, .05)
        else: light('POINT', p + [0, .25, .12], (1, .47, .16), 39.5 * 2.6, .12)
    K.add('walk', M[hall.IRN], M[hall.WALL], 1.1)
    # an empty box behind the library doors: nothing of the night shows or shines in there, the library's own picture is laid into it
    h = bpy.data.materials.new('through'); h.use_nodes = True; n = h.node_tree.nodes; n.clear(); h.node_tree.links.new(n.new('ShaderNodeHoldout').outputs[0], n.new('ShaderNodeOutputMaterial').inputs[0])
    x0, x1, y0, y1, z0, z1 = XC - 3.28, XC + 3.28, .40, 8.6, -222.95, -227.2; C = np.array([[x, y, z, 0, 1, 0] for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)], np.float32); mesh('through', C, np.array([[0, 1, 5], [0, 5, 4], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 3, 7], [1, 7, 5], [4, 5, 7], [4, 7, 6]]), h, smooth=False)
    if outside: SM = sea.materials(owlgeo=False); castle(SM); w = mesh('ocean', np.array([[-4000, -36.8, 1500, 0, 0, 0], [4000, -36.8, 1500, 0, 0, 0], [4000, -36.8, -5000, 0, 0, 0], [-4000, -36.8, -5000, 0, 0, 0]], np.float32), np.array([[0, 1, 2], [0, 2, 3]]), M['ocean'])
    m = light('SUN', (0, 80, 0), (.62, .79, 1.0), math.pi * .46, .012, -Md); m.name = 'moon'; sea.dry(bpy.data.objects['ocean']) if outside else None; w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; b = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = (.36, .52, .86, 1); b.inputs[1].default_value = .105
    if not w.node_tree.nodes.get('World Output'): w.node_tree.links.new(b.outputs[0], w.node_tree.nodes.new('ShaderNodeOutputWorld').inputs[0])
    return M
GL = {}
def door_open(t): u = min(1, max(0, (t - 30.15) / 2.7)); return 1.42 * u * u * (3 - 2 * u)
def moving(M, frame, new, now=0):
    v, t = load(frame + '/wdyn.bin'); w = np.fromfile(frame + '/wdynv.bin', np.float32).reshape(-1, 3)
    for m in np.unique(t[:, 3]):
        o = mesh(f'd{m}', v, t[t[:, 3] == m][:, :3], M.get(int(m), M[hall.WALL]), vel=w); new.append(o)
        if m in (TIP2, TIP2 + 1): o.visible_shadow = False
    if now > 30.15: k = 1 - math.cos(door_open(now)); new.append(light('POINT', (XC, 3.6, -224.6), (1, .56, .24), 39.5 * .62 * 26 * k, .5)); new.append(light('POINT', (XC, 1.6, -223.4), (1, .56, .24), 39.5 * .62 * 5 * k, .4))
    L = np.loadtxt(frame + '/wlights.txt', ndmin=2)
    for q in L:
        if q[6] < .004: continue
        new.append(light('POINT', q[:3], q[3:6], 39.5 * .62 * q[6], q[7], glossy=False)); k = tuple(np.round(q[3:6], 2)) # the lamp itself, and a glowing ball that only wet stone and brass can mirror
        if k not in GL or GL[k].name not in bpy.data.materials: g = G('refl'); GL[k] = g.done(g.emis(tuple(float(x) for x in q[3:6]), 1)); GL[k].name = f'refl{len(GL)}'
        n = 10; r = max(.05, q[7] * .8); a = np.arange(n) * 2 * math.pi / n; vs = [q[:3] + [0, r, 0], q[:3] - [0, r, 0]] + [q[:3] + [r * math.cos(x), 0, r * math.sin(x)] for x in a]; ts = [[0, 2 + i, 2 + (i + 1) % n] for i in range(n)] + [[1, 2 + (i + 1) % n, 2 + i] for i in range(n)]; o = mesh('refl', np.array(vs, np.float32), np.array(ts)); mt = bpy.data.materials.new('rf'); 
        try: mt.use_nodes = True
        except Exception: pass
        mt.node_tree.nodes.clear(); e = mt.node_tree.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = tuple(float(x) for x in q[3:6]) + (1,); e.inputs[1].default_value = float(q[6] / (r * r) * .55); mt.node_tree.links.new(e.outputs[0], mt.node_tree.nodes.new('ShaderNodeOutputMaterial').inputs[0]); mt.cycles.emission_sampling = 'NONE'; o.data.materials.append(mt); o.visible_camera = o.visible_diffuse = o.visible_shadow = False; new.append(o)
