import re
src=open('../main11.cpp').read(); L=src.split('\n')
new=open('surf_new.txt').read(); helpt=open('surf_help.txt').read()
def find(p,s=0):
    for i in range(s,len(L)):
        if L[i].startswith(p): return i
    raise SystemExit('missing '+p)
a=find('static V shade(const Tri &t'); b=find('// ---------------------------------------------------------------- water')
old=L[a:b]; keep=['ROCK','TERRAIN','TREE','ICE','FEATH','CLAW','CLOTH','OEYE','CAR','TWIN','FALL','HULL','BELLY','EYE']
cases=[l for l in old if any(l.startswith(f'    case {k}:') for k in keep)]
cases=[l.replace('return mix(V{1.0f, .60f, .24f} * (2.3f * (.55f + .5f * sat(-dot(n, dn)))), V{.10f, .06f, .025f}, b2 * .9f);','break;').replace('return c * (.55f * (1 - .85f * bar) * gl * shade * (.80f + .25f * h0) * (1 - .45f * powf(x / .66f, 4.f)));','s.em = c * .5f; s.lit = true; return;') for l in cases]
import os
if os.path.exists('feath_new.txt'):
    f=open('feath_new.txt').read().rstrip('\n'); cases=[l for l in cases if not l.startswith('    case FEATH:') and not l.startswith('    case OEYE:')]; new=new+f+'\n'
shade='''static void shadeS(const Tri &t, V b, const Mesh &M, V P, V dn, float dist, uint32_t h, bool dyn, Surf &s, V &blV, float &aoV, float &shV) {
  const Vert &A = M.v[t.a], &B = M.v[t.b], &C = M.v[t.c]; V n = norm(A.n * b.x + B.n * b.y + C.n * b.z); if (dot(n, dn) > 0 && t.mat != TREE) n = n * -1.f; V ng = norm(cross(B.p - A.p, C.p - A.p)); if (dot(ng, dn) > 0) ng = ng * -1.f;
  float u = A.u * b.x + B.u * b.y + C.u * b.z, v = A.v * b.x + B.v * b.y + C.v * b.z, ax = A.aux; float ao = A.ao * b.x + B.ao * b.y + C.ao * b.z; V bl = A.bl * b.x + B.bl * b.y + C.bl * b.z; float jit = h1(h + 313);
  V al{.4f, .28f, .2f}, em = {0, 0, 0}; float spec = 0, gloss = 20, wetF = 0; float sh = -1; blV = bl; aoV = ao; shV = -1; s.n = n; s.ng = ng;
  if (t.mat >= MODELM) { s = modelS(t.mat, u, v, P, n, dn, dist, jit, t, M); s.ng = ng; return; }
  switch (t.mat) {
'''+new+'''#define KEEP_OLD 1
'''+'\n'.join(cases)+'''
    default: break; }
  (void)wetF; switch (t.mat) { '''+' '.join(f'case {k}:' for k in keep if not (os.path.exists('feath_new.txt') and k in('FEATH','OEYE')))+''' s.al = al; s.em = em; s.n = n; s.rough = clampf(sqrtf(sqrtf(2 / (gloss + 2))), .12f, .95f); s.f0 = .04f + .04f * spec; if (spec == 0) s.rough = .95f; aoV = ao; blV = bl; shV = sh; break; default: break; } }
'''
light='''// one lamp bounce of maths: D is the soft part, Sp the shine
static inline V ggx(V n, V v, V l, float rough, V f0) { float a = rough * rough; a = max(a, .0012f); V hh = norm(l + v); float nh = sat(dot(n, hh)), nv = max(.05f, dot(n, v)), nl = sat(dot(n, l)), vh = sat(dot(v, hh)); float a2 = a * a, d = nh * nh * (a2 - 1) + 1; float Dg = a2 / (d * d + 1e-9f); float k = a * .5f; float G = .25f / ((nl * (1 - k) + k) * (nv * (1 - k) + k)); float f = powf(1 - vh, 5.f); V Fr = f0 + (V{1, 1, 1} - f0) * f; return Fr * (Dg * G); }
struct PX { V clean, lamp, alb, gi; float vn, vd, gw; }; static vector<PX> PXB; static int GIH = 1;
static void lightPix(const Surf &s, V P, V dn, float dist, uint32_t h, bool dyn, float ao, float shF, int mat, PX &o, bool full, int pat) {
  o.lamp = o.alb = o.gi = {0, 0, 0}; o.vn = o.vd = o.gw = 0; if (s.lit) { o.clean = s.em; return; } V n = s.n, v = dn * -1.f; if (dot(n, v) < .02f) n = norm(n + v * (.04f - dot(n, v))); V kd = s.al * (1 - s.metal), f0 = mix(V{s.f0, s.f0, s.f0}, s.al, s.metal); V Po = P + s.ng * (.012f + dist * .0004f); V c = s.em; Rng g(h ^ 0x5bd1e995u);
  float nl = sat(dot(n, Lm)), gl = dot(s.ng, Lm); if (s.sss > 0) nl = max(nl, s.sss * sat(-dot(n, Lm))); float sh = shF; if (nl > 0 && (gl > 0 || s.sss > 0)) { if (sh < 0) { if (mat == TERRAIN || mat == TREE) sh = .95f; else if (full && dist < 150) { V ld = norm(Lm + V{g.f() - .5f, g.f() - .5f, g.f() - .5f} * .022f); sh = rtOcc(Po, ld, 400) ? 0.f : 1.f; } else sh = dyn ? 1.f : shadow(P, s.ng, h); } } else sh = 0;
  c += (kd + ggx(n, v, Lm, s.rough, f0)) * MOON * (nl * sh * s.cavity);
  V fd = FP - P; float f2 = dot(fd, fd); if (f2 < 6400) { V fn = fd * (1 / sqrtf(f2 + 1e-4f)); float fw = sat(-dot(fn, FD) * 1.25f - .18f); if (fw > 0) { float a = FI * fw * fw * sat(dot(n, fn)) / (f2 + 2.f); c += (kd + ggx(n, v, fn, s.rough, f0)) * FC * a; } }
  V Dl = {0, 0, 0}, Sp = {0, 0, 0}; float ws = 0; int pick = -1; if (mat != TERRAIN && mat != TREE) for (int i : lampsAt(P)) { const Lamp &l = L[i]; V d = l.p - P; float r2 = dot(d, d); if (r2 > 170) continue; float r = sqrtf(r2) + 1e-3f; d = d * (1 / r); float a = dot(n, d); if (s.sss > 0) a = max(a, -a * s.sss); if (a <= 0) continue; if (!l.omni) a *= sat(-dot(l.n, d) * 1.2f + .25f); float fall = 1 - r2 / 170; V E = l.c * (l.I * 1.15f * a * fall * fall / (r2 + .35f)); Dl += E; Sp += ggx(n, v, d, sqrtf(s.rough * s.rough + .02f / (r + .4f)), f0) * E; float w = lum(E); ws += w; if (g.f() * ws < w) pick = i; }
  if (pick >= 0) { o.lamp = kd * Dl * s.cavity + Sp; if (full) { if (((pat ^ 1) & GIH) == 0 || GIH == 0) { V d = L[pick].p + V{g.f() - .5f, g.f() - .5f, g.f() - .5f} * .16f - Po; float r = len(d); d = d * (1 / r); bool oc = dot(d, s.ng) < 0 && s.sss == 0 ? true : L[pick].omni ? rtOcc(Po, d, max(.05f, r - .42f)) : false; o.vd = ws; o.vn = oc ? 0 : ws; } } else c += o.lamp; }
  V ka = (kd + f0 * (s.metal * (s.refl ? 0.f : .45f))) * (s.aoT * (.4f + .6f * s.cavity)); if (full) { if ((pat & GIH) == GIH || GIH == 0) { V d = cosDir(s.ng, g.f(), g.f()); RHit r = rtHit(Po, d, 55); V q = hitCol(r, d); float m = max(q.x, max(q.y, q.z)); if (m > 1.2f) q = q * (1.2f / m); o.gi = q; o.gw = 1; } o.alb = ka; } else c += ka * (mix(GNDA, SKYA, n.y * .5f + .5f) * ao * 1.25f + V{.004f, .003f, .002f});
  if (full && s.refl) { V rr = dn - n * (2 * dot(n, dn)); float a = s.rough * s.rough; V t1, t2; onb(rr, t1, t2); float u1 = g.f(), u2 = g.f() * 2 * PI; float rd = a * sqrtf(u1 / (1.0001f - u1 * .92f)); rr = norm(rr + t1 * (rd * cosf(u2)) + t2 * (rd * sinf(u2))); if (dot(rr, s.ng) < .01f) rr = norm(rr + s.ng * (.03f - dot(rr, s.ng))); RHit r = rtHit(Po, rr, 260); V q = r.tri < 0 ? skyCol(norm(V{rr.x, fabsf(rr.y), rr.z}), false, false) * (rr.y < 0 ? .5f : 1.f) : hitCol(r, rr); float m = max(q.x, max(q.y, q.z)); if (m > 2.f) q = q * (2.f / m); float fr = powf(1 - sat(dot(n, v)), 5.f) * (1 - s.rough * .8f); c += (f0 + (V{1, 1, 1} - f0) * fr) * q; }
  o.clean = c; }
'''
fog=find('static V fogApply(')
body='\n'.join(L)
i0=find('// ---------------------------------------------------------------- fog')
seg_pre='\n'.join(L[:a]); seg_mid='\n'.join(L[b:])
# fog keeps its transparency for the layers
seg_pre=seg_pre.replace('static V fogApply(V col,','static float FOGK = 1;\nstatic V fogApply(V col,',1).replace('float k = expf(-tau - th); col = col * k + fc * (1 - k);','float k = expf(-tau - th); FOGK = k; col = col * k + fc * (1 - k);',1)
seg_pre=seg_pre.replace('#include "world8.h"','#include "world_r.h"\n').replace('#include "ocean.h"','#include "../ocean.h"')
seg_mid=seg_mid.replace('static Mesh D, Ship;','static Mesh Ship;',1)
# see-through things also dim the split layers
def rep(s,x,y,n=1):
    assert s.count(x)>=1,('missing',x[:80]); return s.replace(x,y) if n==0 else s.replace(x,y,n)
seg_mid=rep(seg_mid,'col[i] = mix(col[i], k, al); } } }','col[i] = mix(col[i], k, al); if (!mir) TR[i] *= 1 - al; } } }')
seg_mid=rep(seg_mid,'V &o = col[(size_t)py * W + px]; o = o * (1 - min(.6f, al)) + k; } }','V &o = col[(size_t)py * W + px]; o = o * (1 - min(.6f, al)) + k; if (!mir) TR[(size_t)py * W + px] *= 1 - min(.6f, al); } }')
sm=re.search(r'static void drawSmoke.*?\n(?=static|//)',seg_mid,re.S).group(0); open('smoke_old.txt','w').write(sm)
seg_mid=rep(seg_mid,'k = mix(skyCol(norm(V{c.f.x, .05f, c.f.z}), false, false), k, fog); col[i] = mix(col[i], k, a);','k = mix(skyCol(norm(V{c.f.x, .05f, c.f.z}), false, false), k, fog); col[i] = mix(col[i], k, a); TR[i] *= 1 - a;')
seg_mid=rep(seg_mid,'col[i] = mix(col[i], k, Cv[i] * nf); } }','col[i] = mix(col[i], k, Cv[i] * nf); if (!mir) TR[i] *= 1 - Cv[i] * nf; } }')
dw=[l for l in seg_mid.split('\n') if l.startswith('static void drawWater')][0]; open('water_old.txt','w').write(seg_mid[seg_mid.index('static void drawWater'):seg_mid.index('static void owl(')])
# view: split the light into layers
c0=seg_mid.index('static void buildCar('); c1=seg_mid.index('static void feather('); seg_mid=seg_mid[:c0]+'#include "train_r.h"\n'+seg_mid[c1:]
c0=seg_mid.index('static void feather('); c1=seg_mid.index('static inline V J3('); seg_mid=seg_mid[:c0]+seg_mid[c1:]
c0=seg_mid.index('static void owl('); c1=seg_mid.index('static V toePath(float t, int s) {'); seg_mid=seg_mid[:c0]+'#include "owl_r.h"\n'+seg_mid[c1:]
seg_mid=rep(seg_mid,'V{0, 5.2f, 0} + f * 4.5f','V{0, 4.88f, 0} + f * 4.5f'); seg_mid=rep(seg_mid,'V p = o + f * 6.0f + u * 2.28f;','V p = o + f * 5.32f + u * 3.62f;')
seg_mid=rep(seg_mid,'v.bl += V{.030f, .036f, .046f} * sat','if (v.bl.x > 0 || 1) v.bl += V{.004f, .005f, .007f} * sat')
seg_mid=rep(seg_mid,'if (q.y < 1.0f) v.ao = .35f; for (auto &l : near)','if (q.y < 1.0f) v.ao = .35f; if (v.bl.x == 0) for (auto &l : near)')
seg_mid=rep(seg_mid,'  owl(t, c);','  OWB = TC + (t - TC) * .30f; owl(t, c); // OWLT')
seg_mid=rep(seg_mid,'V{1.f, .52f, .20f} * (1.6f * powf','V{1.f, .62f, .34f} * (.42f * powf') # splash light
s0=seg_mid.index('static void shadeView('); s1=seg_mid.index('static vector<array<float, 4>> WK;')
view=seg_mid[s0:s1]
view=view.replace('static void shadeView(ZBuf &z, vector<V> &out, const Cam &c, bool mir, uint32_t seed) {','static void shadeView(ZBuf &z, vector<V> &out, const Cam &c, bool mir, uint32_t seed, bool full = false, bool guide = false, int sub = 0) { PXA = 1 / c.fl; if (full) { PXB.resize((size_t)z.W * z.H); }')
view=view.replace('V dm = c.ray(x + .5f, y + .5f);','if (full) { PX &p = PXB[i]; p.lamp = p.alb = p.gi = {0, 0, 0}; p.vn = p.vd = p.gw = 0; } V dm = c.ray(x + .5f, y + .5f);',1)
view=rep(view,'out[i] = fogApply(shade(t, bc, M, P, dn, tz * dl, h, dyn), o, d, tz, jit, false); } }','''Surf s; V blv; float aov, shf; float dist = tz * dl; shadeS(t, bc, M, P, dn, dist, h, dyn, s, blv, aov, shf); PX px; lightPix(s, P, dn, dist, h, dyn, aov, shf, t.mat, px, full, (x + y + sub) & 1); out[i] = fogApply(px.clean, o, d, tz, jit, false); if (full) { float k = FOGK; PXB[i] = {px.clean, px.lamp * k, px.alb * k, px.gi, px.vn, px.vd, px.gw}; }
    if (guide && !s.lit) { V N = t.mat == FEATH ? V{0, 0, 0} : s.ng; F.nx[i] = N.x; F.ny[i] = N.y; F.nz[i] = N.z; F.q[i] = q; float np = dot(N, P - o); if (fabsf(np) > 1e-4f) { F.qx[i] = dot(N, c.r) / (c.fl * np); F.qy[i] = -dot(N, c.u) / (c.fl * np); } if (t.mat == FEATH) { F.nx[i] = dn.x; F.ny[i] = dn.y; F.nz[i] = dn.z; } } } }''')
seg_mid=seg_mid[:s0]+light+view+'''static void layerAdd() { size_t N = PXB.size(); for (size_t i = 0; i < N; i++) { const PX &p = PXB[i]; float t = TR[i]; F.lr[i] += p.lamp.x * t; F.lg[i] += p.lamp.y * t; F.lb[i] += p.lamp.z * t; F.ar[i] += p.alb.x * t; F.ag[i] += p.alb.y * t; F.ab[i] += p.alb.z * t; F.vn[i] += p.vn; F.vd[i] += p.vd; F.gr[i] += p.gi.x; F.gg[i] += p.gi.y; F.gb[i] += p.gi.z; F.gw[i] += p.gw; } }
static void compose(vector<V> &acc, int ns) { float *v[2] = {F.vn.data(), F.vd.data()}; size_t N = acc.size(); for (size_t i = 0; i < N; i++) if (F.vd[i] > 0) { float k = 1 / F.vd[i]; float cnt = 1; F.vn[i] *= k; F.vd[i] = cnt; } atrous<2>(v, 3); float *g[4] = {F.gr.data(), F.gg.data(), F.gb.data(), F.gw.data()}; atrous<4>(g, 5); float k = 1.f / ns; for (size_t i = 0; i < N; i++) { float vis = F.vd[i] > 1e-6f ? F.vn[i] / F.vd[i] : 1.f, w = F.gw[i] > 1e-6f ? 1 / F.gw[i] : 0; acc[i] += V{(F.lr[i] * vis + F.ar[i] * F.gr[i] * w) * k, (F.lg[i] * vis + F.ag[i] * F.gg[i] * w) * k, (F.lb[i] * vis + F.ab[i] * F.gb[i] * w) * k}; } }
'''+seg_mid[s1:]
seg_mid=rep(seg_mid,'acc.assign((size_t)W * H, {0, 0, 0}); ZB.init(W, H);','acc.assign((size_t)W * H, {0, 0, 0}); F.init(W, H); TR.resize((size_t)W * H); ZB.init(W, H);')
seg_mid=rep(seg_mid,'shadeView(ZB, COL, c, false, hashu(s * 991 + (int)(t * 1000)));','rtDyn(D, rtSkip); fill(TR.begin(), TR.end(), 1.f); shadeView(ZB, COL, c, false, hashu(s * 991 + (int)(t * 1000)), true, s == ns / 2, s);')
seg_mid=rep(seg_mid,'TT[4] += now() - q4; float k = 1.f / ns;','layerAdd(); TT[4] += now() - q4; float k = 1.f / ns;')
seg_mid=rep(seg_mid,'acc[i] += v * k; } } }','acc[i] += v * k; } } double q9 = now(); compose(acc, ns); TT[5] += now() - q9; }')
seg_mid=rep(seg_mid,'bake(); makeChunks(S, CS);','bake(); lampGrid(); bounceTable(); rtInit(); rtStatic(S, rtSkip); makeChunks(S, CS);')
seg_mid=rep(seg_mid,'buildWorld(); fprintf','loadAssets("assets.bin"); buildWorld(); fprintf')
seg_mid=seg_mid.replace('pid_t p = fork(); if (!p) {','pid_t p = fork(); if (!p) { ')
out=seg_pre.replace('static inline V reflEnv(V r)','static vector<float> TR; static Mesh D; static bool rtSkip(int m) { return m == LAMP || m == LGLASS || m == TERRAIN || m == TREE || m == OEYE; }\nstatic inline V reflEnv(V r)',1)+'\n'+helpt+shade+light.split('// one lamp')[0]+seg_mid

def mo(x,y):
    global out
    assert out.count(x)==1,('moon',out.count(x),x[:80]); out=out.replace(x,y)
mo('static V skyCol(V d, bool stars, bool moon = true) {','#include "moon_r.h"\nstatic V skyCol(V d, bool stars, bool moon = true) {')
mo('float mar = fbm({px * 1.9f + 4, py * 1.9f + 2, 6}, 4);','float mar = moonAlb(px, py);')
mo('(.55f + .75f * sstep(.32f, .62f, mar)) * (.7f + .3f *','(.02f + .60f * mar) * (.84f + .16f *')
mo('float nf = sstep(.45f, 1.15f, z) * .85f + .15f;','float nf = sstep(.45f, 1.15f, z) * .85f + .15f; { float py_ = c.pos.y + c.ray(x + .5f, y + .5f).y * z; if (!mir) nf *= .10f + .90f * sstep(-.004f, .055f, py_ + .040f * (vn({x * 100.f / W, y * 190.f / W, T0 * 5}) - .5f)); }')
mo('ggx(n, v, Lm, s.rough, f0)','ggx(n, v, Lm, s.refl ? sqrtf(s.rough * s.rough + .34f) : s.rough, f0)')
mo('V ka = (kd + f0 * (s.metal * (s.refl ? 0.f : .45f))) * (s.aoT * (.4f + .6f * s.cavity));','V ka = (kd + f0 * (s.metal * (s.refl ? 0.f : .45f))) * (s.aoT * (.4f + .6f * s.cavity)); if (mat == STONE && !dyn) ka = ka * mixf(1.25f, 3.0f, sstep(97, 125, P.z));')
open('out.cpp','w').write(out)
