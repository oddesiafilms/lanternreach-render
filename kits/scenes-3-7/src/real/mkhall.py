import re,sys
N=sys.argv[1]; H='/home/claude/lr/hall/'; R='/home/claude/lr/real/'
s=open(H+f'hall{N}.cpp').read(); g=open(H+f'geo{N}.h').read()
# the candles gather into a tall H
a=g.index('float a, r; if (i < 24) {'); b=g.index('p = mix(p, em, g2);',a)
g=g[:a]+'''float ex, ey; /* 60 in the two uprights, 18 in the crossbar, 16 in the feet and heads */ if (i < 60) { int c = i / 15, q = i % 15; ex = (c < 2 ? -1.f : 1.f) * (2.45f + ((c & 1) ? .26f : -.26f)); ey = mixf(-4.1f, 4.1f, q / 14.f); } else if (i < 78) { int q = i - 60; ex = mixf(-1.72f, 1.72f, (q / 2) / 8.f); ey = (q & 1) ? .26f : -.26f; } else { int q = min(i - 78, 15), e = q / 4; const float ofs[4] = {-1.12f, -.70f, .70f, 1.12f}; ex = (e & 1 ? 1.f : -1.f) * 2.45f + ofs[q % 4]; ey = e < 2 ? -4.1f : 4.1f; } (void)ro; if (i >= 94) { ex = 0; ey = 0; } V em = EMC + V{0, -.9f, 0} + V{1, 0, 0} * (ex * .88f) + up * (ey * .85f - .55f + .04f * sinf(T * 1.3f + i)); '''+g[b:]
# waxier candles with runs down the side
g=g.replace("lathe(WAX, {0, 0, 0}, {{.040f * s, .0f}, {.038f * s, k.L * .5f * s}, {.036f * s, k.L * .93f * s}, {.030f * s, k.L * s}, {.0f, k.L * .985f * s}}, NS2, k.lit, &D);","{ size_t w0 = D.v.size(); lathe(WAX, {0, 0, 0}, {{.043f * s, .0f}, {.040f * s, k.L * .18f * s}, {.038f * s, k.L * .5f * s}, {.0365f * s, k.L * .80f * s}, {.037f * s, k.L * .93f * s}, {.034f * s, k.L * .985f * s}, {.026f * s, k.L * s}, {.0f, k.L * s}}, NS2 + 4, k.lit, &D); uint32_t hs = hashu((uint32_t)(k.L * 1e5f)); for (size_t i = w0; i < D.v.size(); i++) { Vert &q = D.v[i]; float t = q.p.y / (k.L * s), an = atan2f(q.p.z, q.p.x); float run = 0; for (int e = 0; e < 3; e++) { float da = an - h1(hs + e) * 6.283f; da -= 6.283f * roundf(da / 6.283f); run += expf(-da * da * 9) * sstep(.15f + .5f * h1(hs + e + 9), 1.f, t + .25f); } { float w = .16f * run * sstep(.97f, .80f, t); q.p.x *= 1 + w; q.p.z *= 1 + w; } } }")
x='float am = kind == 0 ? 1 - .82f'
assert x in g; g=g.replace(x,'if (kind > 0) { /* clear view of the H */ float w = smoother((T - 9.2f) / 1.6f) * (1 - smoother((T - 12.9f) / 1.3f)) * (1 - g3); V dc = norm(EMC + V{0, -1.3f, 0} - eye), qv = p - eye; float L_ = len(qv), c_ = dot(qv, dc); V pp = qv - dc * c_; float pl = len(pp), a_ = atan2f(pl, c_); if (w > 0 && L_ < 40 && pl > 1e-3f) { float a2 = a_ + w * .30f * expf(-a_ * a_ / .095f); p = eye + (dc * cosf(a2) + pp * (sinf(a2) / pl)) * L_; } }\n    '+x,1)
open(R+f'geo_r{N}.h','w').write(g)
m0=s.index('static void material(int m, V P, V n'); m1=s.index('    case EMBER:',m0); mt=open(R+'hall_mat.txt').read()
mid=s[m0:m1]; vault=re.search(r'    case VAULT:.*?break; }\n',mid,re.S).group(0)
s=s[:m0]+mt+vault+s[m1:]
s=s.replace(f'#include "geo{N}.h"',f'#include "rt.h"\n#include "geo_r{N}.h"').replace('struct Mt { V al, em;','#undef DAMP_\n#include "mat_core.h"\nstruct Mt { V al, em;',1)
s=s.replace('#include "core.h"','#include "../hall/core.h"').replace('#include "core6.h"','#include "../hall/core6.h"')
for f in ('duel_light.h','duel_fx.h','lens.h','duel_geo.h','lib_geo.h','lib_fx.h','tow_geo.h','tow_fx.h','obs_geo.h','obs_fx.h','por_geo.h'): s=s.replace(f'#include "{f}"',f'#include "../hall/{f}"')
for f in ('duel_light.h','duel_fx.h','lens.h','duel_geo.h','lib_geo.h','lib_fx.h','tow_geo.h','tow_fx.h','obs_geo.h','obs_fx.h','por_geo.h'):
    t=open(R+f'geo_r{N}.h').read(); t=t.replace(f'#include "{f}"',f'#include "../hall/{f}"'); t=t.replace('#include "../hall/lib_geo.h"','#include "x_lib_geo.h"').replace('#include "../hall/duel_geo.h"','#include "x_duel_geo.h"'); open(R+f'geo_r{N}.h','w').write(t)
s=s.replace('Mt m; material(t.mat,','MH = h; PXA = 1 / c.fl; Mt m; material(t.mat,')
s=s.replace('initNoise(); buildHall();','initNoise(); loadAssets("/home/claude/lr/real/assets.bin"); DAMP = 0; buildHall();')
s=s.replace(f'bake("hall{N}.bake")',f'bake("/home/claude/lr/hall/hall{N}.bake")')
for f in ('duel_light.h','lib_fx.h','tow_fx.h','obs_fx.h'): s=s.replace(f'#include "../hall/{f}"',f'#include "x_{f}"')
s=s.replace('buildHall();','buildHall();',1)
open(R+f'hall_r{N}.cpp','w').write(s)
