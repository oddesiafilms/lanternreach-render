import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
import sea
WALL, FLAG, PLANK, OAK, IRN, BRS, CLO, GLAZ, GLOW, PEW, CRUST, FRUIT, VAULT, EMBER, WET, LINEN, SOOT, WAX, TIMB, CORN, PIL = range(100, 121)

def hmaterials():
    M = {}
    g = G('wall'); u, v, ax = g.u, g.vv, g.ax; P = g.P; side = g.nx.abs().gt(.7); up = g.nz.abs().gt(.7); U0 = side * g.py + (1 - side) * g.px; V0 = up * g.py + (1 - up) * g.pz; U0 = up * g.px + (1 - up) * U0
    pas = ax.gt(2.5); plain = ax.gt(.5) * ax.lt(1.5); colm = ax.gt(1.5) * ax.lt(2.5); U = pas * u + (1 - pas) * U0; W = pas * v + (1 - pas) * V0; a, b, j = blocks(g, U, W, 1.24, .56, 2, .010); rope = colm * g.pz.gt(1.2) * g.pz.lt(15); flat = (plain + rope).sat(); jt = 1 - (1 - j.step(0, .032)) * (1 - flat); a = a * (1 - flat) + .5 * flat
    fine = g.noise(P, 1.9, 6, .6); big = g.noise(P, .22, 4); st = g.noise(g.scale(P, (.7, .7, .10)), 1, 4); fl = flat.gt(.5); pc, ph, pr = photo(g, 'wall', U, W, 2.9); pc = toned(g, pc, (1.0, .93, .85), .45, 2.35); c = g.mix(pc, g.mix((.225, .180, .148), (.385, .320, .265), a), fl); c = g.mul(c, (.62 + .64 * fine) * (.62 + .62 * big) * (.66 + .56 * st)); c = g.mix(c, (.035, .029, .025), (1 - g.ao(.7)).step(.25, .9) * .55); soot = g.pz.step(3.6, 6.5) * g.pz.step(9, 5.5) * g.nx.abs().gt(.6) * .25; c = g.mul(c, 1 - soot); damp = g.pz.step(1.4, 0); c = g.mul(c, 1 - .25 * damp)
    tw = ((u - g.pz * 1.15) * 7).sin(); hgt = ph * (1 - fl) * .9 + fine * (.006 + .016 * fl) + g.noise(P, 14, 4, .65) * .005 + rope * (tw * .5 + .5).pow(.6) * .085; M[WALL] = g.done(g.pbr(c, .86 - .2 * damp, g.bump(hgt, 1, .9), spec=.35))
    g = G('corn'); P = g.P; f = g.noise(P, 1.9, 6, .6); c = g.mul(g.mix((.25, .205, .17), (.39, .33, .275), g.noise(P, .5, 3)), .6 + .75 * f); M[CORN] = g.done(g.pbr(c, .84, g.bump(f * .02 + g.noise(P, 14, 4) * .004, 1, .8), spec=.35))
    g = G('flag'); a, b, j = blocks(g, g.px, g.py, .82, .96, 9, .008); P = g.P; f = g.noise(P, 2.3, 6, .6); worn = g.noise(P, .45, 4).step(.36, .62) * j.step(0, .03); c = g.mix((.100, .086, .078), (.215, .185, .160), a); c = g.mul(c, (.58 + .72 * f) * (.26 + .74 * j.step(.003, .030))); M[FLAG] = g.done(g.pbr(c, .62 - .36 * worn - .10 * f, g.bump(j.step(0, .035) * .014 + a * .006 + f * .006 * (1 - .6 * worn), 1, .8), spec=.5))
    def wood(g, L, Q, sd, dark, light, k=1):
        p = g.vec(L * .55 + sd * 37, Q * 7, sd * 9); gr = g.noise(p, 1, 6, .62, .5); ring = (g.noise(p, .55, 3) * 26).sin() * .5 + .5; f = g.noise(g.vec(L * 1.6 + sd * 7, Q * 48, sd), 1, 3, .7); c = g.mix(dark, light, (gr * .75 + ring * .30 - .05).sat()); c = g.mul(c, .70 + .55 * f); crack = (g.noise(g.vec(L * .35 + sd * 5, Q * 16, sd * 3), 1, 3) - .5).abs().step(.0, .022); c = g.mul(c, .35 + .65 * crack); return c, gr, f, crack
    g = G('timber'); c, gr, f, cr = wood(g, g.u, g.vv, g.ax, (.060, .033, .018), (.215, .125, .066)); ad = g.noise(g.P, 7, 3); M[TIMB] = g.done(g.pbr(g.mul(c, .8 + .4 * g.noise(g.P, .4, 3)), .58 + .2 * f, g.bump(gr * .012 + f * .004 + cr * .012 + ad.step(.35, .65) * .008, 1, .9), spec=.45))
    g = G('oak'); xw = g.px.abs().gt(6.3) * g.nx.abs().gt(.5); L = xw * g.pz + (1 - xw) * g.py; Q = xw * g.py + (1 - xw) * (g.px + g.pz); bd = (Q / .25).floor(); e = ((Q / .25).frac() - .5).abs().lt(.475); c, gr, f, cr = wood(g, L, Q, g.rnd(bd, 2, 4), (.055, .028, .015), (.200, .108, .055)); age = g.noise(g.scale(g.P, (1.6, 1.6, .35)), 1, 6, .66); c = g.mix(c, g.scale(c, (.42, .40, .40)), age.step(.48, .66) * .8); c = g.mix(c, (.16, .115, .080), g.noise(g.P, 6, 6, .7).step(.62, .74) * .35); c = g.mix(c, (.016, .012, .010), (1 - g.ao(.25)).step(.15, .8) * .7); M[OAK] = g.done(g.pbr(g.mul(c, .4 + .6 * e), .42 + .2 * f, g.bump(gr * .006 + f * .002 + cr * .008 + e * .006, 1, .9), spec=.5, coat=.15))
    g = G('irn'); f = g.noise(g.P, 5, 6, .66); M[IRN] = g.done(g.pbr(g.mix((.034, .031, .031), (.105, .050, .028), f.step(.50, .70) * .75), .42 + .4 * f, g.bump(f * .004 + g.noise(g.P, 22, 4) * .003, 1, 1), metal=.65))
    g = G('brs'); f = g.noise(g.P, 5, 5, .6); M[BRS] = g.done(g.pbr(g.mix((.72, .43, .17), (.20, .13, .075), f.step(.42, .72) * .8), .20 + .35 * f, metal=1))
    g = G('pew'); f = g.noise(g.P, 9, 4); M[PEW] = g.done(g.pbr((.52, .51, .50), .22 + .28 * f, metal=1))
    # pillars: cut stone, every block a little different, pitted and rubbed, darker in the joints and hollows
    g = G('pil'); u, v, a = g.u, g.vv, g.ax; P = g.P; pc, ph, pr = photo(g, 'trim', u + a * 9, v + a * 5, 2.2); rc, rh_, _ = photo(g, 'rock', u * 1 + a * 13, v + a * 7, 2.6); fine = g.noise(P, 2.6, 7, .64); big = g.noise(P, .30, 4); pit = g.noise(P, 17, 4, .7).step(.60, .74); bed = g.noise(g.vec(u * .5 + a * 5, v * 6 + a * 11, a * 9), 1, 5, .6); run = g.noise(g.vec(u * 5, v * .28, a * .3), 1, 5, .62)
    c = g.mix(toned(g, pc, (1.0, .91, .81), .55, 5.4), toned(g, rc, (1.0, .90, .79), .70, 2.5), .42); c = g.mul(c, (.74 + .50 * a) * (.62 + .66 * fine) * (.76 + .44 * bed) * (.72 + .52 * big)); c = g.mix(c, g.scale(c, (1.10, .90, .72)), (a * 7.3).frac().step(.55, .95) * .6); c = g.mul(c, 1 - .42 * run.step(.52, .72)); c = g.mul(c, 1 - .45 * pit)
    c = g.mix(c, (.030, .025, .021), (1 - g.ao(.10)).step(.22, .85) * .80); c = g.mul(c, .55 + .45 * g.ao(.9)); sm_ = v.step(4.2, 6.0) * v.step(9.5, 6.4) * g.noise(P, .7, 4).step(.30, .65); c = g.mul(c, 1 - .38 * sm_); damp = v.step(1.7, .4); c = g.mul(c, 1 - .30 * damp); M[PIL] = g.done(g.pbr(c, (.80 + .14 * fine - .16 * damp).sat(), g.bump(ph * 1.6 + rh_ * .030 + fine * .012 + bed * .006 - pit * .007, 1, 1), spec=.4))
    # heavy wool cloth with a pattern in the weave, and gold thread that has rubbed thin in places
    g = G('clo'); u, v, ax = g.u, g.vv, g.ax; run = ax.gt(4.5) * ax.lt(5.5); fr = ax.gt(5.5); e = u.abs(); wv = g.noise(g.P, 60, 2); ym = v * 7.90; X = u * .79; c = g.mix(g.mix((.0150, .088, .100), (.0190, .106, .118), ax.min(1)), (.012, .068, .078), run); dz = ((v / 1.4).frac() * 1.4 - .7).abs(); dm = dz * 1.6 + e; g1 = (e.gt(.80) * e.lt(.93)).max(dm.lt(.42) * dm.gt(.30))
    sx, sy = X / 1.38, (ym - 2.75) / 1.38; r = (sx * sx + sy * sy).sqrt(); an = sy._m('ARCTAN2', sx); ray = (an * 5).sin().abs(); sun = (r.lt(.20) * (1 - r.lt(.13) * r.gt(.10))).max(r.gt(.25) * (r - .25).lt(ray.step(.45, 1) * .20)); up = 7.90 - .95 * e - ym; tip = (up.gt(.12) * up.lt(.30)).max(up.gt(.37) * up.lt(.405)) * e.lt(.93); side = (e.gt(.82) * e.lt(.93)).max(e.gt(.765) * e.lt(.785)) * up.gt(.12); g2 = sun.max(tip).max(side); gold = (run * g1 + (1 - run) * g2).max(fr)
    qx, qy = X / .27, ym / .44; w1 = (qx * math.pi).sin() * (qy * math.pi).sin(); w2 = (qx * math.pi + math.pi / 2).sin() * (qy * math.pi + math.pi / 2).sin(); dam = (w1.abs().step(.50, .58) * (1 - w1.abs().step(.78, .84))).max(w2.abs().step(.90, .93)) * (1 - run) * (1 - gold) * r.gt(.52) * e.lt(.74)
    old = g.noise(g.P, 1.3, 5, .6); rub = g.noise(g.P, 9, 5, .7).step(.60, .74) * (1 - fr); th_ = (g.vec(0, 0, 0), g.noise(g.vec(u * 90, ym * 14, 0), 1, 2))[1]; c = g.mix(c, g.scale(c, (1.75, 1.55, 1.5)), dam * .40); c = g.mul(c, (.66 + .40 * wv) * (.60 + .80 * old)); c = g.mix(c, (.075, .085, .080), old.step(.50, .78) * .22); gc = g.mul(g.mix((.60, .37, .115), (.30, .185, .075), rub), .55 + .8 * th_); gold = gold * (1 - .55 * rub)
    crease = g.noise(g.vec(u * 1.1 + ax * 5, ym * .55, ax * 9), 1, 5, .55); M[CLO] = g.done(g.pbr(g.mix(c, gc, gold), .88 - .42 * gold - .14 * dam, g.bump(wv * .0016 + gold * .0045 + th_ * gold * .003 + dam * .0015 + crease * .055 * (1 - run), 1, .9), spec=.2, metal=gold * .55, sheen=.06))
    # leaded glass: lets coloured moonlight fall into the hall
    g = G('glaz'); s, y, ax = g.u, g.vv, g.ax; cx, cy = s / .42, y / .56; ix, iy = cx.floor(), cy.floor(); fx, fy = cx - ix, cy - iy; lead = (fx.min(1 - fx) * .42).min(fy.min(1 - fy) * .56); pn, p2 = g.rnd(ix, iy, 1), g.rnd(ix, iy, 2); t = g.mix((.80, .95, 1.10), (.62, .95, 1.0), pn); t = g.mix(t, (.30, .85, .85), p2.gt(.86)); t = g.mix(t, (1.15, .85, .45), p2.lt(.06)); cl = g.noise(g.vec(s * .22, y * .30, 3), 1, 5); rip = g.noise(g.vec(s * 2.4 + pn * 9, y * 2.4, pn * 5), 1, 4); op = lead.step(.010, .024); K = (.055 + .19 * cl.step(.38, .72)) * (.62 + .72 * rip) * (.62 + .75 * pn) * ax * op
    em = g.emis(g.mul(t, K), 1.15); gl = g.pbr((.012, .014, .016), .08, g.bump(rip * .01 + pn * .006, 1, .6), spec=.6); n = g.t.nodes.new('ShaderNodeAddShader'); g.t.links.new(em.o, n.inputs[0]); g.t.links.new(gl.o, n.inputs[1]); tr = g.t.nodes.new('ShaderNodeBsdfTransparent'); g.put(tr.inputs[0], g.mul(t, op * .9)); M[GLAZ] = g.done(g.mixs(S(g, n.outputs[0]), S(g, tr.outputs[0]), g.path('Is Shadow Ray')))
    g = G('glow'); M[GLOW] = g.done(g.emis((1, .52, .17), 2.2))
    g = G('wax'); v = g.vv.sat(); lit = g.ax.min(1.4); f = g.noise(g.P, 30, 3); em = g.mix((1, .28, .05), (1, .60, .26), v * v); M[WAX] = g.done(g.pbr((.78, .68, .54), .42, g.bump(f, .004), em=em, emk=lit * (.07 + .95 * v.pow(2.4)), sheen=.1))
    g = G('crust'); f = g.noise(g.P, 24, 5, .65); M[CRUST] = g.done(g.pbr(g.mix((.20, .085, .025), (.60, .38, .18), f.step(.38, .68)), .6, g.bump(f, .01)))
    g = G('fruit'); M[FRUIT] = g.done(g.pbr(g.mix(g.mix((.40, .030, .022), (.55, .28, .03), g.ax.gt(.4)), (.12, .20, .035), g.ax.gt(.7)), .28, spec=.5))
    g = G('soot'); M[SOOT] = g.done(g.pbr((.05, .04, .034), .9)); g = G('fl'); M['FL'] = g.done(g.emis(g.mix((1, .42, .09), (1, .68, .30), .5), g.path('Is Glossy Ray') * 6)); return M

MATCH = 1.8 # the hall is exposed a little lower than the night outside, so the shared lamps are raised by the same amount
OFF = (-62.0, -79.2, 36.81) # where the hall sits in the world outside: the gate passage is the same stone, course for course
def passage_mats(M):
    SHIFT[:] = OFF; g = G('pstone'); c, r, n = sea.stone(g); M['PS'] = g.done(g.pbr(c, r, n, spec=.38)); g = G('pfloor'); M['PF'] = g.done(sea.floor(g)); SHIFT[:] = (0, 0, 0); g = G('plamp'); M['PL'] = g.done(g.emis((1, .60, .275), 3.0 * 1.2 * MATCH)); return M

def still(M):
    ALIAS = {VAULT: TIMB, PLANK: OAK}; v, t = load(ROOT + 'data/hall.bin'); ax = v[t[:, 0], 5]
    for m in np.unique(t[:, 3]):
        k = t[:, 3] == m
        if m == GLOW: # the six lamps of the arrival passage must not block their own light
            p = k & (v[t[:, 0], 2] > 4) & (v[t[:, 0], 2] < 14); k = k & ~p
        if m == IRN: k = k & ~((v[t[:, 0], 2] > 4) & (v[t[:, 0], 2] < 14) & (abs(v[t[:, 0], 0]) < 4.6) & (abs(v[t[:, 0], 0]) > 3.8) & (v[t[:, 0], 1] > 5.5) & (v[t[:, 0], 1] < 7.5))
        if m in (WALL, FLAG): # the arrival passage is marked 3
            p = k & (ax > 2.5) & (ax < 3.5); k = k & ~p; mesh(f'p{m}', v, t[p][:, :3], M['PS' if m == WALL else 'PF'])
        mesh(f's{m}', v, t[k][:, :3], M.get(ALIAS.get(int(m), int(m)), M[WALL]))
    import lanterns; K = lanterns.Kit()
    for q in np.loadtxt(ROOT + 'data/hlamps.txt'):
        if q[8] == 4: K.bracket(q[:3].astype(float), (-np.sign(q[0]), 0, 0), .46); light('POINT', q[:3], (1, .58, .255), 39.5 * 1.6 * .85 * MATCH, .06); continue
        light('POINT', q[:3], q[3:6], 39.5 * q[6] * .62 * (1.0 if q[8] == 1 else .8), max(.10, q[7]))
    K.add('hall', M[IRN], M[WALL], 1.36); az, el = -7.5 * math.pi / 180, 16.5 * math.pi / 180; Mv = np.array([math.sin(az) * math.cos(el), math.sin(el), -math.cos(az) * math.cos(el)]); light('SUN', (0, 60, 0), (.62, .80, 1.0), math.pi * 1.7, .02, -Mv, glossy=False)
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w
    try: w.use_nodes = True
    except Exception: pass
    b = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = (.36, .52, .86, 1); b.inputs[1].default_value = .36
    if not w.node_tree.nodes.get('World Output'): w.node_tree.links.new(b.outputs[0], w.node_tree.nodes.new('ShaderNodeOutputWorld').inputs[0])

def moving(M, frame, new):
    v, t = load(frame + '/hdyn.bin'); w = np.fromfile(frame + '/hdynv.bin', np.float32).reshape(-1, 3)
    for m in np.unique(t[:, 3]): new.append(mesh(f'd{m}', v, t[t[:, 3] == m][:, :3], M.get(int(m), M[WALL]), vel=w))
    fl = np.atleast_2d(np.loadtxt(frame + '/hflames.txt')); vs, ts = [], []
    for q in fl: # little flames that only reflections can see, and the light each candle throws
        r, h = (.09, .42) if q[4] == 0 else (.022, .11); b = len(vs); p = q[:3]; vs += [p + [r, 0, 0], p + [0, 0, r], p + [-r, 0, 0], p + [0, 0, -r], p + [0, h, 0], p - [0, h * .2, 0]]; ts += [[b + a, b + (a + 1) % 4, b + 4] for a in range(4)] + [[b + (a + 1) % 4, b + a, b + 5] for a in range(4)]
        if q[4] == 1: new.append(light('POINT', p, (1, .56, .23), 39.5 * .030 * q[3], .03))
    o = mesh('flames', np.array(vs, np.float32), np.array(ts), M['FL']); o.visible_camera = False; o.visible_diffuse = False; o.visible_shadow = False; new.append(o)

def doors_outside(): # the hall's own doors, half open, hung in the gate of the scene outside
    SHIFT[:] = [-x for x in OFF]; M = hmaterials(); SHIFT[:] = (0, 0, 0); at = np.array([-62.0, 36.81, 79.2, 0, 0, 0], np.float32)
    v, t = load(ROOT + 'data/hdoors.bin'); t = t[(t[:, 3] == OAK) | (t[:, 3] == IRN)]
    for m in (OAK, IRN): mesh(f'gd{m}', v + at, t[t[:, 3] == m][:, :3], M[m])
    v, t = load(ROOT + 'data/hall.bin'); c = v[t[:, 0]]; k = (t[:, 3] == OAK) & (abs(c[:, 0]) < 3.2) & (c[:, 2] > -1) & (c[:, 2] < 1) & (c[:, 5] > 3.5) & (c[:, 5] < 4.5); mesh('gdtop', v + at, t[k][:, :3], M[OAK])

def through(out, w=448, h=512):
    """what you see of the hall between the half open doors, from where the lens stands at the hand-over; the sea scene shows it behind its own doors"""
    import subprocess; s = reset(w, h, 160, .01); s.cycles.diffuse_bounces = 3; s.cycles.max_bounces = 6; M = passage_mats(hmaterials()); still(M); subprocess.check_call([ROOT + 'src/hall/export', 'frame', ROOT + 'data', '0'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); new = []; moving(M, ROOT + 'data', new)
    v, t = load(ROOT + 'data/hdyn.bin'); drop([new.pop(i) for i in range(len(new) - 1, -1, -1) if new[i].name.split('.')[0] in (f'd{OAK}', f'd{IRN}')])
    R, _ = rows(ROOT + 'data/cam.txt'); c = R[1][0]; X0, X1, Y0, Y1, Z = CARD; d = c[2] - Z; cam = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', cam); s.collection.objects.link(o); s.camera = o; o.location = B(np.array(c)); o.rotation_euler = (math.pi / 2, 0, 0)
    cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.lens = 36 * d / (X1 - X0); cam.shift_x = ((X0 + X1) / 2 - c[0]) / (X1 - X0); cam.shift_y = ((Y0 + Y1) / 2 - c[1]) / (X1 - X0); cam.clip_start = d; cam.clip_end = 400; s.render.pixel_aspect_x = 1; s.render.pixel_aspect_y = w / h * (Y1 - Y0) / (X1 - X0)
    render_raw(ROOT + 'data/through'); a = np.fromfile(ROOT + 'data/through.raw', np.float32).reshape(h, w, -1)[..., :3]; np.save(out, a.astype(np.float16)); return a
CARD = (-3.1, 3.1, 2.85, 10.15, -.12) # the plane just behind the doors, in the hall's own measure

if __name__ == '__main__': through(ROOT + 'gate_view.npy')
