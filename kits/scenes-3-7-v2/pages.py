# draws the ink of the great book's two pages: an invented script, ruled borders, and a sun circle with moons (brightness = ink)
import cairocffi as cairo, math, random, os
OUT = os.path.dirname(os.path.abspath(__file__)) + '/tex/'; W, H = 1120, 1600
def page(k):
    R = random.Random(40 + k); s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); c.set_source_rgb(0, 0, 0); c.paint(); c.set_source_rgb(1, 1, 1); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    def ring(x, y, r, w): c.set_line_width(w); c.new_path(); c.arc(x, y, r, 0, 2 * math.pi); c.stroke()
    def frame(m, w): c.set_line_width(w); c.rectangle(m, m, W - 2 * m, H - 2 * m); c.stroke()
    frame(58, 7); frame(74, 2.5); frame(118, 2.5)
    n = 30; per = 2 * (W + H - 2 * 192)
    def edge(d): # a braid running round the border
        a, b = W - 192, H - 192; d %= 2 * (a + b)
        if d < a: return 96 + d, 96, 0, 1
        d -= a
        if d < b: return W - 96, 96 + d, -1, 0
        d -= b
        if d < a: return W - 96 - d, H - 96, 0, -1
        return 96, H - 96 - (d - a), 1, 0
    for ph in (0, math.pi):
        c.set_line_width(3.2); c.new_path()
        for i in range(1501): d = per * i / 1500; x, y, nx, ny = edge(d); q = 9 * math.sin(d / per * 2 * math.pi * 64 + ph); (c.move_to if i == 0 else c.line_to)(x + nx * q, y + ny * q)
        c.stroke()
    def glyph(x, y, h): # a letter of no real alphabet: a stem or bowl with hooks and dots
        w = h * R.uniform(.42, .72); c.set_line_width(h * .115); c.new_path(); t = R.randrange(6); up = R.random() < .28; dn = R.random() < .2; top = y - h * (1.55 if up else 1); bot = y + (h * .5 if dn else 0)
        if t == 0: c.move_to(x, top); c.curve_to(x + w * .1, y - h * .5, x - w * .1, y - h * .3, x + w * .1, bot); c.stroke(); c.move_to(x + w * .1, y - h * .55); c.curve_to(x + w * .8, y - h * 1.05, x + w * 1.0, y - h * .4, x + w * .72, y); c.stroke()
        elif t == 1: c.arc(x + w * .5, y - h * .48, h * .40, .5, 5.6); c.stroke(); c.move_to(x + w * .2, y - h * .5); c.line_to(x + w * .95, y - h * .55); c.stroke()
        elif t == 2: c.move_to(x + w * .1, y - h * .9); c.curve_to(x + w * 1.1, y - h * 1.1, x + w * .9, y - h * .5, x + w * .35, y - h * .48); c.curve_to(x + w * 1.2, y - h * .4, x + w * .8, y + h * .1, x, y); c.stroke()
        elif t == 3: c.move_to(x, top); c.line_to(x + w * .06, y); c.stroke(); c.move_to(x + w * .7, y - h); c.curve_to(x + w * .6, y - h * .4, x + w * .3, y - h * .2, x + w * .75, bot); c.stroke(); c.move_to(x + w * .05, y - h * .6); c.line_to(x + w * .66, y - h * .48); c.stroke()
        elif t == 4: c.move_to(x, y - h * .95); c.curve_to(x + w * .2, y - h * .1, x + w * .7, y - h * .1, x + w * .8, y - h * .95); c.curve_to(x + w * .85, y - h * .2, x + w * .7, y + h * .3, x + w * .2, bot + h * .1); c.stroke()
        else: c.arc(x + w * .4, y - h * .3, h * .26, 0, 6.3); c.stroke(); c.move_to(x + w * .7, top); c.curve_to(x + w * .75, y - h * .6, x + w * .7, y - h * .3, x + w * .95, y); c.stroke()
        if R.random() < .16: c.new_path(); c.arc(x + w * .5, y - h * 1.35, h * .10, 0, 6.3); c.fill()
        return w + h * .22
    def line(x0, x1, y, h):
        x = x0
        while x < x1 - h * 1.5:
            for _ in range(R.randrange(2, 9)):
                if x > x1 - h: break
                x += glyph(x, y, h)
            x += h * .62
    def sun(cx, cy, r, rays=12):
        ring(cx, cy, r * .30, 9); ring(cx, cy, r * .24, 3)
        for i in range(rays):
            a = i * 2 * math.pi / rays; c.set_line_width(5); L = r * (.62 if i % 2 else .74); c.new_path(); c.move_to(cx + math.cos(a - .13) * r * .33, cy + math.sin(a - .13) * r * .33); c.curve_to(cx + math.cos(a - .10) * L * .7, cy + math.sin(a - .10) * L * .7, cx + math.cos(a + .06) * L * .8, cy + math.sin(a + .06) * L * .8, cx + math.cos(a) * L, cy + math.sin(a) * L); c.curve_to(cx + math.cos(a + .12) * L * .7, cy + math.sin(a + .12) * L * .7, cx + math.cos(a + .14) * r * .5, cy + math.sin(a + .14) * r * .5, cx + math.cos(a + .13) * r * .33, cy + math.sin(a + .13) * r * .33); (c.fill if i % 2 == 0 else c.stroke)()
        ring(cx, cy, r * .80, 4); ring(cx, cy, r * .97, 6); ring(cx, cy, r, 2)
        for i in range(44): a = i * 2 * math.pi / 44; c.save(); c.translate(cx + math.cos(a) * r * .885, cy + math.sin(a) * r * .885); c.rotate(a + math.pi / 2); glyph(-12, 12, 26); c.restore()
        c.new_path(); c.arc(cx, cy, r * .09, 0, 6.3); c.fill()
    if k == 0:
        c.set_line_width(4); c.rectangle(168, 176, 250, 262); c.stroke(); c.save(); c.translate(168 + 60, 176 + 226); glyph(0, 0, 150); c.restore(); sun(168 + 190, 176 + 70, 46, 8)
        for i in range(4): line(446, W - 170, 236 + i * 60, 34)
        for i in range(15): line(172, W - 170, 512 + i * 62, 34)
    else:
        line(260, W - 250, 214, 42); sun(W / 2, 660, 360, 12)
        for i, dx in enumerate((-300, -150, 0, 150, 300)): # the moon's quarters
            x, y, r = W / 2 + dx, 1130, 38; ring(x, y, r, 4); f = (i - 2) / 2; c.new_path(); c.arc(x, y, r, -math.pi / 2, math.pi / 2); c.save(); c.translate(x, y); c.scale(max(.05, abs(f)), 1); (c.arc if f < 0 else c.arc_negative)(0, 0, r, math.pi / 2, -math.pi / 2); c.restore(); c.fill()
        for i in range(5): line(172, W - 170, 1236 + i * 58, 32)
    s.write_to_png(OUT + f'page{k}.png')
page(0); page(1)
