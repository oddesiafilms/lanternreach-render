import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
TIME = 0.0
MOON = math.pi * .165
SD = ROOT + 'data/'
ROCK, STONE, COPPER, BRASS, WINDOW, LAMP, ICE, FALL, TERRAIN, FLOOR, WOOD, HULL, LOGGIA, TREE, BELLY, EYE, PEARL, BANNER, IRON, CAR, TWIN, FEATH, CLAW, OEYE, STEEL, CLOTH, SLATE, ASH, IVY = range(29)

def stone(g, trim=False):
    """photographed masonry, aged for this place: rain runs, soot, moss, worn corners"""
    P = g.P; big = g.noise(P, .10, 5, .6); mid = g.noise(P, .55, 5, .6); fine = g.noise(P, 5, 5, .65); N, edge = rounded(g, .05 if trim else .09)
    if trim: c, h, r = photo(g, 'trim', g.u * 1.0 + g.px * .3, g.vv + g.pz * .2, seed=2); c = toned(g, c, (1.0, .93, .84), .45, 3.1)
    else:
        c, h, r = photo(g, 'wall', g.u, g.vv); c = toned(g, c, (1.0, .955, .90), .60, 2.05); c2, h2, r2 = photo(g, 'old', g.u, g.vv, seed=5); c2 = toned(g, c2, (1.0, .94, .86), .62, .92); m = (g.noise(P, .13, 6, .62) + (h - .05) * .5).step(.595, .612); c, h, r = g.mix(c, c2, m), h + m * (h2 - h), r + m * (r2 - r)
    run = g.noise(g.scale(P, (1.5, 1.5, .055)), 1, 6, .62); wash = g.noise(g.scale(P, (.42, .42, .030)), 1, 4, .55); dirt = (1 - g.ao(1.3)).step(.10, .70)
    c = g.mul(c, (.50 + 1.0 * big) * (.72 + .56 * mid)); c = g.mix(c, g.scale(c, (.36, .35, .36)), run.step(.50, .70) * (.35 + .65 * wash) * .95); c = g.mix(c, g.mix(c, (.40, .39, .36), .45), run.step(.44, .32) * wash.step(.50, .66) * .6)
    lich = g.noise(P, 1.9, 7, .72).step(.60, .66) * g.noise(P, .16, 3).step(.48, .62); c = g.mix(c, (.33, .33, .25), lich * .42)
    c = g.mix(c, g.mul(c, 1.45), edge * fine.step(.35, .6) * .6); c = g.mix(c, (.030, .027, .025), dirt * (.48 + .4 * mid)); ledge = (g.nz - .35).sat() * 1.4; moss = (g.noise(P, .45, 5, .62).step(.46, .62) * ledge + g.pz.step(26, 2) * g.noise(P, .5, 6, .68).step(.50, .58) * (.4 + .6 * dirt) + (1 - (h / .09).sat()) * g.noise(P, .22, 4).step(.52, .62) * .5).sat(); c = g.mix(c, g.mix((.018, .027, .010), (.060, .074, .026), fine), moss * .84)
    wet = (g.pz + 1.6 * g.noise(P, .5, 3)).step(4.6, .6); c = g.mul(c, 1 - .60 * wet); hh = h + fine * .006 + moss * .02 + edge * (g.noise(P, 3, 4, .7) - .5) * .05
    return c, (r * .55 + .42 - .30 * run.step(.5, .72) * wash - .45 * wet).max(.18).sat(), g.bump(hh, 1.0, 1, N)

def cut(g):
    """one real stone at a time: its own colour, its own piece of photographed rock, then the same weather as everything else"""
    P = g.P; id_ = g.ax; r1, r2, r3 = [g.rnd(id_ * 911, i, 3) for i in (1, 2, 3)]; big = g.noise(P, .10, 5, .6); mid = g.noise(P, .55, 5, .6); fine = g.noise(P, 5, 5, .65); L = 1.9; hs = PHOTO['rock'][1] * L / PHOTO['rock'][0]
    uv = g.vec(g.u / L, g.vv / L); c = pic(g, 'rock', 'col', uv); h = pic(g, 'rock', 'hgt', uv)._m('MULTIPLY', hs); r = pic(g, 'rock', 'rgh', uv)._m('MULTIPLY', 1); t = pic(g, 'trim', 'col', g.vec(g.u / 1.7, g.vv / 1.7)); th = pic(g, 'trim', 'hgt', g.vec(g.u / 1.7, g.vv / 1.7))._m('MULTIPLY', .014); sm = r3.gt(.55)
    c = g.mix(toned(g, c, (1.0, .955, .90), .66, 1.30), toned(g, t, (1.0, .955, .90), .55, 2.7), sm); h = sm * th + (1 - sm) * h * .55; c = g.mul(c, .62 + .72 * r1); c = g.mix(c, g.scale(c, (1.10, .88, .72)), r2.step(.72, .98) * .9); c = g.mix(c, g.scale(c, (.80, .90, 1.02)), r2.step(.30, .05) * .8)
    run = g.noise(g.scale(P, (1.5, 1.5, .055)), 1, 6, .62); wash = g.noise(g.scale(P, (.42, .42, .030)), 1, 4, .55); dirt = (1 - g.ao(.9)).step(.20, .85)
    c = g.mul(c, (.52 + .95 * big) * (.74 + .52 * mid)); c = g.mix(c, g.scale(c, (.36, .35, .36)), run.step(.50, .70) * (.35 + .65 * wash) * .95); lich = g.noise(P, 1.9, 7, .72).step(.60, .66) * g.noise(P, .16, 3).step(.48, .62); c = g.mix(c, (.33, .33, .25), lich * .40)
    c = g.mix(c, (.028, .025, .023), dirt * (.50 + .4 * mid)); ledge = (g.nz - .25).sat() * 1.4; moss = (g.noise(P, .45, 5, .62).step(.44, .60) * ledge + g.pz.step(26, 2) * g.noise(P, .5, 6, .68).step(.50, .58) * (.4 + .6 * dirt)).sat(); c = g.mix(c, g.mix((.018, .027, .010), (.060, .074, .026), fine), moss * .84)
    c = g.mul(c, 1.35); return g.pbr(c, (r * .5 + .46 - .30 * run.step(.5, .72) * wash).max(.2).sat(), g.bump(h + fine * .006 + moss * .02, 1, 1), spec=.38)

def floor(g):
    c, h, r = photo(g, 'deck', g.px, g.py, 3.4, seed=9); c = toned(g, c, (1.0, .92, .84), .5, 1.55); f = g.noise(g.P, 2.1, 5, .6); wet = g.noise(g.P, .55, 5, .6).step(.46, .60); pud = wet * (1 - (h / .05).sat()).step(.25, .75); c = g.mul(c, (.6 + .7 * f) * (1 - .48 * wet)); return g.pbr(c, (r * .8 + .1 - .5 * wet).max(.10) * (1 - .8 * pud) + .03, g.bump(h * (1 - pud * .9) + f * .004, 1, 1), spec=.5)

def materials(owlgeo=True):
    M = {}
    g = G('stone'); c, r, n = stone(g); M[STONE] = g.done(g.pbr(c, r, n, spec=.38))
    g = G('cut'); M[ASH] = g.done(cut(g))
    g = G('ivy'); lf = g.noise(g.vec(g.u * 2, g.vv * 2, g.ax * 50), 1, 2); vein = g.u.abs().step(.10, .02) * .5; c = g.mix(g.mix((.012, .030, .012), (.040, .066, .022), g.ax), (.085, .045, .018), g.rnd(g.ax * 731, 2, 1).gt(.90) * .8); c = g.mix(g.mul(c, .7 + .6 * lf), (.075, .100, .050), vein); M[IVY] = g.done(g.mixs(g.pbr(c, .42, spec=.5), g.translucent(g.mul(c, 1.5)), .25))
    g = G('rock'); P = g.P; c, h, r = box(g, 'rock', 9.0); l, lh, lr = box(g, 'lichen', 5.0, 4); w = g.noise(P, .16, 4); big = g.noise(P, .075, 5, .6); fine = g.noise(P, 1.3, 7, .62); strata = g.noise(g.scale(P, (.045, .045, .75)), 1, 5, .6, .6)
    c = toned(g, c, (1.0, .97, .95), .72, .95); l = toned(g, l, (.95, 1.0, .97), .5, 2.0); c = g.mix(c, l, (big + (fine - .5) * .5).step(.46, .56) * .75); c = g.mul(c, (.5 + .9 * big) * (.55 + .8 * strata)); c = g.mix(c, (.020, .018, .018), (1 - g.ao(2.2)).step(.15, .8) * .75); grass = (g.nz + (fine - .5) * .55).step(.58, .80) * g.pz.step(2.6, 5.5); c = g.mix(c, g.mix((.022, .036, .018), (.070, .080, .036), g.noise(P, .9, 4)), grass)
    wet = (g.pz + 2.2 * (fine - .5)).step(3.4, .4); c = g.mul(c, 1 - .72 * wet); weed = (g.pz + 1.5 * (w - .5)).step(1.3, .2) * .7; c = g.mix(c, (.012, .016, .010), weed)
    M[ROCK] = g.done(g.pbr(c, .92 - .66 * wet, g.bump(h * .8 + lh * .3 + strata * .5 + fine * .12, 1.0, 1), spec=.5))
    g = G('terrain'); P = g.P; f = g.noise(P, .02, 6, .6); c = g.mix((.060, .062, .075), (.175, .158, .155), f); gr = (g.nz + (f - .5) * .5).step(.50, .76); c = g.mix(c, g.mix((.020, .042, .028), (.045, .048, .040), g.noise(P, .05, 3)), gr); M[TERRAIN] = g.done(g.pbr(c, .95, g.bump(g.noise(P, .09, 8, .62), 6, .8), spec=.2))
    g = G('tree'); M[TREE] = g.done(g.pbr(g.mul(g.mix((.010, .026, .020), (.030, .058, .040), g.noise(g.P, 1.1, 3)), .4 + .7 * g.vv), .9, g.bump(g.noise(g.P, 1.6, 5, .7), 1.2, 1), spec=.2))
    g = G('slate'); P = g.P; c, h, r = photo(g, 'slate', g.u, g.vv, 4.6, seed=3, patch=.3); st = g.noise(g.scale(P, (1.2, 1.2, .25)), 1, 5, .6); c = toned(g, c, (.86, .95, 1.10), .7, .62); c = g.mul(c, (.45 + 1.0 * g.noise(P, .3, 4)) * (.6 + .7 * st)); c = g.mix(c, (.050, .064, .030), g.noise(P, .45, 6, .66).step(.55, .66) * .75); c = g.mix(c, (.02, .02, .022), (1 - g.ao(1.0)).step(.15, .8) * .7); M[SLATE] = g.done(g.pbr(c, (r * .7 + .1).max(.25), g.bump(h * 1.5 + st * .01, 1, 1), spec=.5))
    g = G('floor'); M[FLOOR] = g.done(floor(g))
    g = G('copper'); P = g.P; f = g.noise(P, 1.4, 6, .64); st = g.noise(g.scale(P, (2.4, 2.4, .3)), 1, 5, .6); pc, ph, pr = photo(g, 'plate', g.px, g.py, 2.2, seed=6); c = g.mix((.026, .038, .034), (.070, .115, .098), (f - .2) * st * 2); c = g.mix(c, toned(g, pc, (1, .95, .88), .6, .9), .30); c = g.mix(c, (.012, .011, .011), (g.noise(P, .8, 5).step(.38, .66) * .7 + (1 - g.ao(.25)).step(.1, .7) * .5).sat()); M[COPPER] = g.done(g.pbr(c, .42 + .35 * f, g.bump(ph + f * .004, 1, 1), metal=.35))
    def brass(g, k=1): # brass that is polished now and then and otherwise left to the weather
        f = g.noise(g.P, 3.2, 6, .66); t = g.noise(g.P, .7, 4); d = (1 - g.ao(.14)).step(.10, .7); N, edge = rounded(g, .008); c = g.mix((.42 * k, .27 * k, .115 * k), (.085, .058, .036), (f * .75 + t * .5).step(.42, .74) * .92); c = g.mix(c, (.55 * k, .38 * k, .18 * k), edge * .6); c = g.mix(c, (.014, .012, .011), d * .88); return g.pbr(c, (.26 + .42 * f + .3 * d - .1 * edge).sat(), g.bump(f * .004 + g.noise(g.P, 30, 3) * .001, 1, .9, N), metal=.95)
    g = G('brass'); M[BRASS] = g.done(brass(g))
    g = G('iron'); f = g.noise(g.P, 5, 6, .65); M[IRON] = g.done(g.pbr(g.mix((.036, .035, .038), (.115, .052, .028), f.step(.55, .74) * .7), .38 + .4 * f, g.bump(f, .006), metal=.6))
    g = G('steel'); f = g.noise(g.P, 3, 5); M[STEEL] = g.done(g.pbr(g.mul((.080, .092, .100), .6 + .7 * f), .28 + .2 * f, metal=.9))
    g = G('wood'); f = g.noise(g.scale(g.P, (5, 5, .8)), 1, 5, .6); M[WOOD] = g.done(g.pbr(g.mix((.050, .030, .020), (.150, .095, .060), f), .72, g.bump(f, .02)))
    g = G('pearl'); c, r, n = stone(g, True); tw = ((g.vv * 11 + g.u * 6.283).sin() * .5 + .5); rope = g.ax.gt(.5); M[PEARL] = g.done(g.pbr(g.mul(c, 1 - rope * .42 * (1 - tw)), r, g.bump(tw * rope, .05, .8, n), spec=.38))
    g = G('lamp'); M[LAMP] = g.done(g.emis(g.mix((1, .46, .13), (1, .74, .42), .5), g.ax * 3.0 * (1 - g.wet())))
    # windows: glowing rooms behind leaded glass, a little different every time
    def leaded(g, u, v, k, lit, tone, half=.62):
        """old leaded glass with a real room behind it: the eye's ray is followed to the back wall, ceiling or floor, lit by one lamp somewhere inside; every pane is set at its own slight angle"""
        p, q = (u + v * .62) * k, (u - v * .62) * k; ip, iq = p.floor(), q.floor(); fp, fq = p - ip, q - iq; e = (fp.min(1 - fp)).min(fq.min(1 - fq)); lead = e.step(.075, .035); r1, r2, r3 = [g.rnd(ip + tone * 31, iq, i) for i in (1, 2, 3)]; rip = g.noise(g.P, 7, 3); R = [g.rnd(tone * 97, i, 4) for i in range(6)]
        I = S(g, g.geo.outputs['Incoming']); up = (0, 0, 1); fw = g.cross(up, g.N); dn = g.dot(I, g.N).max(.06); dl = -g.dot(I, fw) + (r1 - .5) * .16 + (rip - .5) * .10; dh = -g.dot(I, up) + (r3 - .5) * .12 + (rip - .5) * .08; x0, y0 = u * half, v * half; far = 99; D = 3.2 + 2.6 * R[0]
        tb = D / dn; tc = (2.3 - y0) / dh.max(1e-3) + dh.lt(1e-3) * far; tf = (y0 + 1.3) / (-dh).max(1e-3) + dh.gt(-1e-3) * far; ts = (2.4 - x0 * dl.gt(0) + x0 * dl.lt(0)) / dl.abs().max(1e-3); t = tb.min(tc).min(tf.min(ts)); X, Y, Z = x0 + dl * t, y0 + dh * t, dn * t
        lx, ly, lz = (R[1] - .5) * 3.4, .1 + R[2] * 1.5, .7 + R[3] * (D - 1.2); d2 = (X - lx) * (X - lx) + (Y - ly) * (Y - ly) + (Z - lz) * (Z - lz); irr = 1.5 / (d2 + .30) + .05; ceil = tc.lt(tb) * tc.lt(tf) * tc.lt(ts); beam = ceil * ((Z / .85).frac().lt(.26)); wall = .55 + .75 * g.noise(g.vec(X * 1.3, Y * 1.3, Z * 1.3 + tone * 40), 1, 5, .6)
        rl = g.dot(g.vec(dl, dh, dn), g.vec(dl, dh, dn)); s0 = ((lx - x0) * dl + (ly - y0) * dh + lz * dn) / rl; cx, cy, cz = x0 + dl * s0 - lx, y0 + dh * s0 - ly, dn * s0 - lz; cl = cx * cx + cy * cy + cz * cz; flame = .030 / (cl + .010) * s0.lt(t + .1)
        hang = R[4].gt(.45); dr = (u.abs() + .10 * g.noise(g.vec(u * 6, v * .4, tone * 9), 1, 3)).step(.40 + .0, .58) * hang; fold = .35 + .65 * (g.noise(g.vec(u * 9, v * .25, tone * 9), 1, 2)).step(.3, .7); body = irr * wall * (1 - .72 * beam) * (.75 + .5 * r1) * (1 - dr) + dr * fold * .16 + flame * (1 - dr); warm = g.mix((1, .50, .18), (1, .70, .36), (body * .30 + R[5] * .35).sat()); warm = g.mix(warm, (1, .70, .42), (flame * .5).sat()); warm = g.mix(warm, (.86, .30, .07), r2.gt(.93) * .7)
        glass = g.pbr((.012, .014, .015), .05, g.bump(rip * .010 + r1 * .02 * u + r3 * .02 * v + lead * .008, 1, 1), spec=.6); return g.add(glass, g.emis(warm, lit * 1.6 * (1 + 1.9 * g.path('Ray Length').step(70, 320)) * body * (1 - .96 * lead) * (1 - g.wet())))
    g = G('window'); u, v, ax = g.u, g.vv, g.ax; r = (u * u + v * v).sqrt(); lit = ax.max(0); tone = (ax * 57.3).frac(); mull = (u.abs().lt(.055)).max((v.abs()).lt(.040) * r.lt(.93)).max(r.gt(.93)); fr = g.pbr((.055, .045, .038), .7); M[WINDOW] = g.done(g.mixs(leaded(g, u, v, 2.6, lit, tone), fr, mull))
    g = G('loggia'); u, v, ax = g.u, g.vv, g.ax; gx = (u - .45) / .30 - .5; gh = (v + .2) / 1.1; wy = gh.step(.60, .64) * gh.step(.86, .80); wx = (gx + .02).abs().step(.26, .18); pool = (gx - .05 + (.52 - gh) * .3).abs().step(.34, .10) * gh.step(.40, .52) * gh.step(.62, .58); gap = g.add(g.add(g.emis((.013, .015, .026), .35 + .65 * gh), g.emis((.080, .115, .150), wx * wy)), g.emis((.036, .046, .060), pool)); hall = (ax - .0713).abs().lt(.0003); reveal = u.gt(.9992) * (1 - hall); P = g.P; f = g.noise(P, 2.4, 6, .64); rc = g.mul(g.mix((.250, .212, .185), (.385, .335, .295), g.noise(P, .9, 3)), .55 + .8 * f); rs = g.pbr(rc, .88, g.bump(f * .035, 1, .8)); mull = u.abs().lt(.060).max((v + .55).abs().lt(.035)).max((u * u + (v.max(0)) * (v.max(0))).sqrt().gt(.945)); pane = g.mixs(leaded(g, u, v, 3.4, ax.max(0), (ax * 57.3).frac()), g.pbr(g.mul(rc, .8), .85), mull); body = g.mixs(pane, rs, reveal); M[LOGGIA] = g.done(g.mixs(body, gap, hall))
    g = G('banner'); y = g.vv * g.ax * 2; d = (g.u * g.u + (y - 1.9) * (y - 1.9)).sqrt(); edge = g.u.abs().gt(.82) * g.u.abs().lt(.95); an = (y - 1.9)._m('ARCTAN2', g.u); ray = d.gt(.42) * d.lt(.68) * (an * 8).cos().gt(.35); gold = edge.max(d.lt(.34)).max(ray); c = g.mix(g.mul((.014, .050, .080), .6 + .7 * g.noise(g.P, 3, 4)), (.62, .40, .13), gold); M[BANNER] = g.done(g.pbr(c, .8, g.bump(g.noise(g.scale(g.P, (2.2, 2.2, .25)), 1, 3), .12), sheen=.4))
    def paint(g, col): # old varnished paint on steel and timber: photographed scratches, soot from the chimney, road dirt from below, rain runs, bare worn corners
        P = g.P; f = g.noise(P, 2.2, 6, .62); pc, ph, pr = photo(g, 'paint', g.px * .7 + g.py * .7, g.pz, 1.5, seed=4, patch=.6); lum = g.dot(pc, (.3, .59, .11)) * 17; drip = g.noise(g.scale(P, (9, 9, .5)), 1, 6, .64); low = (g.vv + (f - .5) * .5).step(.28, 0); soot = g.noise(P, .9, 6, .64).step(.40, .70) * (.45 + .55 * g.nz.sat()); ao = g.ao(.20); dirt = (1 - ao).step(.08, .62); N, edge = rounded(g, .012); chip = edge * g.noise(P, 11, 5, .7).step(.48, .60)
        c = g.mul(col, (.55 + .45 * lum.sat()) * (.70 + .60 * f)); c = g.mix(c, g.scale(c, (.34, .33, .32)), drip.step(.50, .70) * .85); c = g.mix(c, (.095, .080, .062), drip.step(.40, .28) * .10 + low * .22); c = g.mix(c, (.013, .012, .011), (soot * .62 + dirt * .82).sat()); c = g.mix(c, (.10, .085, .070), chip * .8); return c, (.20 + .34 * f + .34 * soot + .3 * dirt + .22 * drip.step(.5, .7) + .3 * low).sat(), g.bump(ph * 1.6 + g.noise(P, 26, 3) * .0012 + g.noise(P, 1.1, 3) * .010 - chip * .002, 1, 1, N), (1 - soot * .85 - dirt - low * .7).sat()
    g = G('car'); c, r, n, k = paint(g, g.mix((.010, .040, .034), (.16, .075, .050), g.ax.gt(.5))); M[CAR] = g.done(g.pbr(c, r, n, spec=.5, coat=k * .55))
    g = G('train'); u, v, sd = g.u, g.vv, g.ax; U = u.frac(); x = (U - .5).abs() * 2; top = v - (.80 - .29 * x * x); win = x.lt(.66) * v.gt(.30) * top.lt(0); c, r, n, k = paint(g, (.011, .040, .034)); line = (v - .90).abs().lt(.0045).max((v - .885).abs().lt(.002)); c = g.mix(c, (.40, .27, .11), line * .75 * g.noise(g.P, 4, 5, .7).step(.34, .5)); body = g.pbr(c, r, n, spec=.5, coat=k * .6)
    # a lit compartment: the eye's own ray is followed to the ceiling, the seats, the floor or the far wall
    I = S(g, g.geo.outputs['Incoming']); up = (0, 0, 1); fw = g.cross(up, g.N); dn = g.dot(I, g.N).max(.04); dl = -g.dot(I, fw) * sd; dh = -g.dot(I, up); l, h = u * 1.6, v * 2.45; big = 99; tb = 2.6 / dn; tc = (2.40 - h) / dh.max(1e-3) + dh.lt(1e-3) * big; tf = (h + .02) / (-dh).max(1e-3) + dh.gt(-1e-3) * big; ad = dl.abs().max(1e-3); cell = l / 1.6; fr1 = dl.gt(0) * (1 - cell.frac()) + (1 - dl.gt(0)) * cell.frac(); t1 = fr1 * 1.6 / ad; t2 = t1 + 1.6 / ad
    def seat(t): z = dn * t; return (h + dh * t).lt(1.22) * (h + dh * t).gt(0) * z.lt(2.5) * (1 - z.gt(1.02) * z.lt(1.52))
    w0 = tb.min(tc).min(tf); s1 = seat(t1) * t1.lt(w0); s2 = seat(t2) * t2.lt(w0) * (1 - s1); t = s1 * t1 + s2 * t2 + (1 - s1 - s2) * w0; hl, hh, hz = l + dl * t, h + dh * t, dn * t; st = s1 + s2; ceil = tc.lt(tb) * tc.lt(tf) * (1 - st); floor_ = tf.lt(tb) * tf.lt(tc) * (1 - st); back = (1 - st - ceil - floor_).sat()
    ob = (hl / 1.6).frac() - .5; far = ob.abs().lt(.33) * hh.gt(.75) * hh.lt(1.92); post = ob.abs().gt(.33) * ob.abs().lt(.365); wood = g.noise(g.vec(hl * 1.5, hh * 9, 3), 1, 4); cw = g.mix(g.mul((.25, .150, .080), .55 + .9 * wood), (.012, .016, .026), far); cw = g.mix(cw, (.42, .25, .10), post * .6); rack = (hh - 2.02).abs().lt(.03); cw = g.mix(cw, (.5, .34, .15), rack); cc = g.mix((.62, .50, .36), (.30, .17, .08), ((hl / .8).frac() - .5).abs().gt(.44)); btn = ((hh * 9).sin() * (hz * 14).sin()).abs().step(.25, .9); cs = g.mul((.052, .026, .020), .55 + .75 * btn); cs = g.mix(cs, (.42, .37, .29), hh.gt(.98) * hh.lt(1.17) * ((hl / 1.6).frac() - .5).abs().lt(.42)); cs = g.mix(cs, (.12, .070, .038), hh.gt(1.17)); K = g.mix(g.mix(g.mix(cw, cc, ceil), (.085, .050, .034), floor_), cs, st)
    lx = ((hl / 3.2).frac() - .5) * 3.2; r2 = lx * lx + (hh - 2.12) * (hh - 2.12) + (hz - 1.3) * (hz - 1.3); irr = 1.9 / (r2 + .22) + .42; bulb = ceil * r2.lt(.115); inside = g.emis(g.mix(g.mul(K, 1), (1, .8, .5), bulb), irr * (1 + bulb * 2.2) * (1 - g.wet() * .9)); tint = g.t.nodes.new('ShaderNodeVectorMath'); tint.operation = 'MULTIPLY'; g.put(tint.inputs[0], g.mix(K, (1, .86, .60), bulb)); tint.inputs[1].default_value = (1.0, .72, .43); drape = (x + .10 * g.noise(g.vec(x * 5, v * 2, u * 3), 1, 2)).step(.44, .52) * v.gt(.30); folds = .30 + .70 * g.noise(g.vec(x * 26, v * .6, u * 2), 1, 2).step(.32, .68); inside = g.emis(S(g, tint.outputs[0]), (1 - drape) * (1 + 2.6 * g.path('Ray Length').step(40, 260)) * irr * .95 * (1 + bulb * 3.0) * (1 - g.wet() * .9))
    glass = g.pbr((.004, .005, .005), .04 + .16 * g.noise(g.P, 2.2, 6, .7).step(.45, .75), g.bump(g.noise(g.P, 3.5, 2), .006), spec=.7); smear = 1 - .30 * g.noise(g.scale(g.P, (3, 3, .8)), 1, 4).step(.5, .75) - .35 * (x.step(.52, .66)); curtain = g.emis(g.mix((.42, .17, .085), (.66, .33, .16), v.step(.35, .75)), drape * folds * .26 * (1 + 1.5 * g.path('Ray Length').step(40, 260)) * (1 - g.wet())); M[TWIN] = g.done(g.mixs(body, g.add(g.add(glass, inside), curtain), win))
    g = G('claw'); M[CLAW] = g.done(g.pbr(g.mix((.13, .095, .055), (.015, .014, .015), g.ax), .55 - .35 * g.ax, g.bump(g.noise(g.P, 260, 2), .0006)))
    g = G('eye'); c = g.mix(g.mix((.003, .003, .004), g.mix((.75, .30, .03), (.95, .55, .10), g.noise(g.P, 700, 2)), g.u.gt(.17)), (.01, .01, .012), g.u.gt(.36)); M[OEYE] = g.done(g.pbr(c, .03, spec=.9, coat=1))
    # feathers: barred vanes with a pale shaft, thin enough for light to pass through
    g = G('feather'); u, v, ax = g.u, g.vv, g.ax; idn = ax.floor(); h0 = ax - idn; cont = idn.gt(19.5); dk, lt = (.060, .046, .036), (.330, .225, .135); L = idn * .1
    bar = ((v * (15 + 5 * h0) + h0 * 6 + u.abs() * .7).sin() * .5 + .5).step(.32, .70); barb = ((v * L * 14 + u.abs() * 5.5) * 26).sin() * .5 + .5; c1 = g.mix(dk, lt, bar * (.45 + .55 * u.abs())); shaft = u.abs().step(.10, .03); c1 = g.mix(g.mul(c1, .78 + .30 * barb), (.42, .33, .24), shaft * .75)
    li = (idn - 20) * .1; c2 = g.mix((.115, .082, .056), (.50, .415, .315), li); spot = v.step(.45, .85) * u.abs().step(.60, .15) * .75; c2 = g.mix(c2, (.045, .034, .027), spot); c2 = g.mul(c2, (.78 + .4 * h0) * (.85 + .3 * ((v * 40 + u.abs() * 14).sin() * .5 + .5))); c = g.mix(c1, c2, cont); p = g.pbr(c, .72, spec=.16); M[FEATH] = g.done(g.mixs(p, g.translucent(g.mul(c, 1.3)), .24))
    g = G('falls'); u, v, ax = g.u, g.vv, g.ax; tf = v.max(0).sqrt() * 5; w = u * (7 + 4 * v); tt = g.clock()
    n1 = g.noise(g.vec(w * 1.5 + ax * 9, (tf - tt) * 1.7, ax * 7), 1, 4); n2 = g.noise(g.vec(w * 4.6 + ax * 3, (tf - tt) * 2.6, 5 + ax), 1, 4); n3 = g.noise(g.vec(w * .55 + 30, (tf - tt) * .9, ax * 3), 1, 2); s_ = n1 * .40 + n2 * .34 + n3 * .30
    al = ((1 - u.abs()) * 1.25 + (n3 - .5) * 1.1 + (n1 - .5) * .5).step(.05, .75) * (.35 + .6 * s_.step(.36, .64)); tr = g.t.nodes.new('ShaderNodeBsdfTransparent'); d = g.mixs(g.pbr(g.mul((.62, .74, .86), .45 + .9 * s_), .35, spec=.6), g.translucent((.6, .72, .85)), .45); d = g.add(d, g.emis((.020, .025, .033), .5 + .9 * s_)); M[FALL] = g.done(g.mixs(S(g, tr.outputs[0]), d, al.sat()))
    return M

def world(sky=ROOT + 'data/sky.bin', k=1.0):
    a = np.fromfile(sky, np.float32).reshape(512, 1024, 4); im = bpy.data.images.new('sky', 1024, 512, float_buffer=True, alpha=False); 
    try: im.colorspace_settings.name = 'Non-Color'
    except Exception: pass
    im.pixels.foreach_set(a.ravel()); im.update()
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w
    try: w.use_nodes = True
    except Exception: pass
    t = w.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputWorld'); b = t.nodes.new('ShaderNodeBackground'); e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = im; e.interpolation = 'Linear'; b.inputs[1].default_value = k
    # the picture is stored with -z in the middle, x to the right. Blender's centre is +y (our -z), turning the same way
    m = t.nodes.new('ShaderNodeMapping'); tc = t.nodes.new('ShaderNodeTexCoord'); m.inputs['Rotation'].default_value = (0, 0, -math.pi / 2); t.links.new(tc.outputs['Generated'], m.inputs[0]); t.links.new(m.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], b.inputs[0]); t.links.new(b.outputs[0], o.inputs[0])

import hall, lanterns
def gate(path): # a picture of the hall itself, taken from where the lens will stand at the hand-over, set just behind the half open doors
    X0, X1, Y0, Y1, Z = hall.CARD; a = np.load(path).astype(np.float32); h, w = a.shape[:2]; im = bpy.data.images.new('gate', w, h, float_buffer=True, is_data=True); im.pixels.foreach_set(np.concatenate([a[::-1] * (1.25 / 1.70), np.ones((h, w, 1), np.float32)], -1).ravel()); im.pack()
    q = np.array([[X0, Y0, Z, 0, 0, 0], [X1, Y0, Z, 1, 0, 0], [X1, Y1, Z, 1, 1, 0], [X0, Y1, Z, 0, 1, 0]], np.float32); q[:, :3] += [-62.0, 36.81, 79.2]
    m = bpy.data.materials.new('gate'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = t.nodes.new('ShaderNodeTexImage'); n.image = im; n.extension = 'EXTEND'; at = t.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'uva'; e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(at.outputs['Vector'], n.inputs[0]); t.links.new(n.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0])
    ob = mesh('gate', q, np.array([[0, 1, 2], [0, 2, 3]]), m); ob.visible_diffuse = False; ob.visible_shadow = False

def still(M):
    """everything that never moves: castle, rocks, bridge, sea bed, lamps and moonlight"""
    v, t = load(SD + 'static.bin')
    for m in np.unique(t[:, 3]):
        k = t[:, 3] == m
        if m == LOGGIA: k = k & ~((v[t[:, 0], 5] > .0711) & (v[t[:, 0], 5] < .0715)) # the painted card behind the gate doors gives way to the real hall
        if m in (WOOD, IRON): # so do the plain doors
            c = (v[t[:, :3].ravel(), :3] - np.array([-62, 36.81, 79.2], np.float32)).reshape(-1, 3, 3); k = k & ~((abs(c[..., 0]).max(1) < 3.25) & (c[..., 2].min(1) > -.4) & (c[..., 2].max(1) < 2.2) & (c[..., 1].min(1) > 2) & (c[..., 1].max(1) < 10.3))
        if m != FALL: mesh(f's{m}', v, t[k][:, :3], M.get(int(m), M[STONE]))
    gate(ROOT + 'gate_view.npy')
    hall.doors_outside(); K = lanterns.Kit()
    for q in np.loadtxt(SD + 'lanterns.txt'):
        c = q[1:4].astype(float)
        if q[0] == 0: K.post(c, q[4:6])
        elif abs(c[0] + 62) < 4.5 and 78 < c[2] < 95: K.bracket(c, (-np.sign(c[0] + 62), 0, 0), .46)
        elif abs(c[0] + 62) < 6: K.bracket(c, (0, 0, 1), 1.15)
        else: K.bracket(c, (0, 0, 1), .5)
    K.add('sea', M[IRON], M[STONE])
    for m in (LAMP, WINDOW):
        if f's{m}' in bpy.data.objects: bpy.data.objects[f's{m}'].visible_shadow = False
    v, t = load(SD + 'falls.bin'); mesh('falls', v, t[:, :3], M[FALL])
    for q in np.loadtxt(SD + 'lamps.txt'):
        p, c, I, n, omni = q[:3], q[3:6], q[6], q[7:10], q[10]; P = 39.5 * I * .85 * (.42 if omni and I == 8 else 1)
        if omni: light('POINT', p, c, P, .06 if I in (8, 1.6, 11) else .16)
        else: light('SPOT', p, c, P, .35, n, 2.9)
    m = light('SUN', (0, 300, 0), (.60, .74, 1.0), MOON, .012, -np.array([-.86, .44, .25])); m.name = 'moon'; world()

def moving(M, frame, new):
    """train and owl at this instant, each point carrying its speed for the shutter"""
    v, t = load(frame + '/dyn.bin'); w = np.fromfile(frame + '/dynv.bin', np.float32).reshape(-1, 3)
    for m in np.unique(t[:, 3]): new.append(mesh(f'd{m}', v, t[t[:, 3] == m][:, :3], M.get(int(m), M[STONE]), vel=w))
    o = bpy.data.objects.get(f'd{LAMP}')
    if o: o.visible_shadow = False
    for q in np.atleast_2d(np.loadtxt(frame + '/tlights.txt')): new.append(light('SPOT', q[:3], (1, .56, .22) if q[7] == 0 else (1, .78, .50), 39.5 * q[6] * (1 if q[7] == 0 else 1.6), .30 if q[7] == 0 else .22, q[3:6], 2.5 if q[7] == 0 else .75))

def water(path, mat):
    f = open(path, 'rb'); nx, ny = np.fromfile(f, np.int32, 2); a = np.fromfile(f, np.float32, nx * ny * 6).reshape(-1, 6); i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel().astype(np.int32)
    q = np.stack([i, i + 1, i + nx + 1, i + nx], -1); me = bpy.data.meshes.new('sea'); me.vertices.add(nx * ny); me.vertices.foreach_set('co', B(a[:, :3]).ravel()); me.loops.add(len(q) * 4); me.loops.foreach_set('vertex_index', q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, len(q) * 4, 4, dtype=np.int32))
    n = np.stack([-a[:, 3], np.ones(len(a), np.float32), -a[:, 4]], -1); n /= np.linalg.norm(n, axis=1, keepdims=True); at = me.attributes.new('wn', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', B(n).astype(np.float32).ravel()); at = me.attributes.new('uva', 'FLOAT_VECTOR', 'POINT'); r = np.zeros((len(a), 3), np.float32); r[:, 0] = np.clip(np.maximum(a[:, 5], 1e-6) ** .25, .03, .75); at.data.foreach_set('vector', r.ravel()); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); o = bpy.data.objects.new('sea', me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat); return o

def seamat():
    g = G('sea'); w = g.t.nodes.new('ShaderNodeAttribute'); w.attribute_name = 'wn'; return g.done(g.pbr((.0014, .0030, .0040), g.u, S(g, w.outputs['Vector']), spec=.5, ior=1.333))

def dry(o): # no lamp or moon ever glitters on the sea
    c = bpy.data.collections.get('notsea') or bpy.data.collections.new('notsea')
    for x in list(c.objects): c.objects.unlink(x)
    c.objects.link(o); c.collection_objects[0].light_linking.link_state = 'EXCLUDE'
    for l in bpy.data.objects:
        if l.type == 'LIGHT' and l.light_linking.receiver_collection is None: l.light_linking.receiver_collection = c

def write_cam(path, pos, r, u, f, hfov): open(path, 'w').write('\n'.join(' '.join('%.6f' % x for x in q) for q in (pos, r, u, f)) + '\n%.6f\n' % hfov)

def splashmat():
    g = G('splash'); p = g.pbr((.93, .97, 1), .02, trans=1, ior=1.33, spec=.5); foam = g.mixs(g.pbr((.78, .85, .92), .35), g.translucent((.80, .88, .95)), .5); return g.done(g.mixs(p, foam, g.noise(g.P, 26, 4, .6).step(.48, .74) * .34 + .05))

def fuse(mat, vox=.0015):
    """thousands of beads become one liquid surface; every point of it keeps the speed of its nearest bead"""
    ng = bpy.data.node_groups.new('fuse', 'GeometryNodeTree'); ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, L = ng.nodes, ng.links; on = lambda n: next(x for x in n.outputs if x.enabled and not x.name == 'Exists')
    i = N.new('NodeGroupInput'); e = N.new('NodeGroupOutput'); mp = N.new('GeometryNodeMeshToPoints'); ra = N.new('GeometryNodeInputNamedAttribute'); ra.data_type = 'FLOAT'; ra.inputs['Name'].default_value = 'rad'; pv = N.new('GeometryNodePointsToVolume'); vm = N.new('GeometryNodeVolumeToMesh'); sm = N.new('GeometryNodeSetShadeSmooth'); mt = N.new('GeometryNodeSetMaterial'); mt.inputs['Material'].default_value = mat
    for n in (pv, vm):
        try: n.resolution_mode = 'VOXEL_SIZE'
        except Exception: n.inputs['Resolution Mode'].default_value = 'Size'
        n.inputs['Voxel Size'].default_value = vox
    L.new(i.outputs[0], mp.inputs[0]); L.new(on(ra), mp.inputs['Radius']); L.new(mp.outputs[0], pv.inputs[0]); L.new(on(ra), pv.inputs['Radius']); L.new(pv.outputs[0], vm.inputs[0]); vm.inputs['Threshold'].default_value = .1; L.new(vm.outputs[0], sm.inputs[0]); L.new(sm.outputs[0], mt.inputs[0])
    near = N.new('GeometryNodeSampleNearest'); near.domain = 'POINT'; L.new(i.outputs[0], near.inputs['Geometry']); si = N.new('GeometryNodeSampleIndex'); si.data_type = 'FLOAT_VECTOR'; si.domain = 'POINT'; L.new(i.outputs[0], si.inputs['Geometry']); rv = N.new('GeometryNodeInputNamedAttribute'); rv.data_type = 'FLOAT_VECTOR'; rv.inputs['Name'].default_value = 'bv'; L.new(on(rv), next(x for x in si.inputs if x.name == 'Value' and x.enabled)); L.new(near.outputs[0], si.inputs['Index']); st = N.new('GeometryNodeStoreNamedAttribute'); st.data_type = 'FLOAT_VECTOR'; st.domain = 'POINT'; st.inputs['Name'].default_value = 'velocity'; L.new(mt.outputs[0], st.inputs['Geometry']); L.new(on(si), next(x for x in st.inputs if x.name == 'Value' and x.enabled)); L.new(st.outputs[0], e.inputs[0]); return ng

def splash(path, ng):
    a = np.fromfile(path, np.float32).reshape(-1, 7)
    if len(a) < 50: return None
    me = bpy.data.meshes.new('beads'); me.vertices.add(len(a)); me.vertices.foreach_set('co', B(a[:, :3]).ravel()); at = me.attributes.new('rad', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.clip(a[:, 3], .0009, .0026).astype(np.float32)); at = me.attributes.new('bv', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', B(a[:, 4:7]).astype(np.float32).ravel()); o = bpy.data.objects.new('beads', me); bpy.context.scene.collection.objects.link(o); md = o.modifiers.new('fuse', 'NODES'); md.node_group = ng; return o

def hero(objs, owl, r, u, f, k, new):
    """moonlight that belongs to the owl and its spray alone: a cool rim from beyond, a soft fill from the side"""
    c = bpy.data.collections.get('hero') or bpy.data.collections.new('hero'); [c.objects.unlink(o) for o in list(c.objects)]; [c.objects.link(o) for o in objs if o]
    owl, r, u, f = [np.array(x, float) for x in (owl, r, u, f)]; f = np.array([f[0], 0, f[2]]); f /= np.linalg.norm(f); r = np.array([r[0], 0, r[2]]); r /= np.linalg.norm(r); U = np.array([0, 1., 0])
    for off, size, col, p in ((f * 2.6 - r * 1.6 + U * 1.7, 1.0, (.66, .80, 1.0), 17), (f * 1.2 + r * 2.4 + U * .9, 1.0, (.62, .78, 1.0), 13), (-f * 1.4 - r * 2.6 + U * 1.5, 2.6, (.72, .82, 1.0), 5), (f * 2.0 + r * .4 + U * .35, .8, (1.0, .62, .32), 3.2)):
        d = bpy.data.lights.new('h', 'AREA'); d.size = size; d.energy = p * k; d.color = col; o = bpy.data.objects.new('h', d); q = owl + off; o.location = B(q); o.rotation_euler = Vector(B(owl - q)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); o.visible_camera = False; o.light_linking.receiver_collection = c; new.append(o)
