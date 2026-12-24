import re

def _lit(s):
    def R1(s,a,b):
        assert s.count(a)>=1,a[:80]; return s.replace(a,b)
    s=R1(s,'static V matAlb(int m)','static float KFOG = 0; static V matAlb(int m)')
    s=R1(s,'* MOON * (nl * sh * s.cavity);','* MOON * (nl * sh * s.cavity * (dyn ? 1.f : mat == TREE ? .22f : mat == TERRAIN ? .5f : mat == COPPER ? .8f : 2.2f));')
    s=R1(s,'V ka = (kd + f0 * (s.metal * (s.refl ? 0.f : .45f))) * (s.aoT * (.4f + .6f * s.cavity));','V ka = (kd + f0 * (s.metal * (s.refl ? 0.f : .45f))) * (s.aoT * (.4f + .6f * s.cavity)); if (!dyn && mat != TERRAIN && mat != TREE) ka = ka * (mat == STONE ? 3.1f : 3.9f); if (mat == TREE) ka = ka * .55f;')
    s=R1(s,'o.lamp = kd * Dl * s.cavity + Sp;','o.lamp = (kd * Dl * s.cavity + Sp) * (dyn ? 1.f : 2.8f);')
    s=R1(s,'if (s.lit) { o.clean = s.em; return; }','if (s.lit) { o.clean = mat == GLASSC && !dyn ? s.em * 2.1f : s.em; return; }')
    return s
H='/home/claude/lr/hall/'; X='/home/claude/lr/'
# ---------------- the room, as a library
s=open('/home/claude/lr/real/hall_r11.cpp').read(); i=s.index('int main(int ac'); s=s[:i]
s=s.replace('#include "geo11.h"','#include "geo11.h"')
s+='''
#define API extern "C" __attribute__((visibility("default")))
API void obs_setup() { initNoise(); loadAssets("/home/claude/lr/real/assets.bin"); DAMP = 0; setupTower(); setupObs(); }
API void obs_cam(float T, float *o) { V p = camPos(T), d = camDir(T); o[0] = p.x; o[1] = p.y; o[2] = p.z; o[3] = d.x; o[4] = d.y; o[5] = d.z; o[6] = camRoll(T); }
// the light that comes up out of the open dome, and the little stars that drift away with it
static void shine(float T, int W, int H, const Cam &c) { const V B = {OCT.x, OY, OCT.z}; float op = domeO(T, 0), G = sstep(95.5f, 100.f, T) * op, K = sstep(97.f, 104.f, T); if (G > 0) { glowSpr(COL, ZB.q, W, H, c, false, B + V{0, 24, 0}, V{.210f, .120f, .052f} * G, 28.f); glowSpr(COL, ZB.q, W, H, c, false, B + V{0, 30, 0}, V{.060f, .038f, .022f} * G, 70.f); }
  if (K > 0) { glowSpr(COL, ZB.q, W, H, c, false, B + V{0, 10, 0}, V{.085f, .049f, .021f} * K, 34.f); glowSpr(COL, ZB.q, W, H, c, false, B + V{0, 16, 0}, V{.026f, .016f, .0085f} * K, 80.f); }
  for (int i = 0; i < 620; i++) { auto R = [&](int k) { return h1(i * 397 + k * 911 + 5); }; float tb = 94.4f + 5.6f * R(2), age = T - tb; if (age <= 0) continue; float sp = 4.f + 6.5f * R(3), y = 6 + sp * age, a = R(1) * 6.283f + T * .10f * (R(4) - .3f), r = 23 * sqrtf(R(0)) * (1 - .35f * sat((tb - 97) / 4)) * (1 + y * .006f); V p = oc_(r, a, OY + 17 + y); float f = sat(age * 1.3f) * expf(-age * .20f) * (.50f + .50f * sinf(T * (1.5f + 3 * R(5)) + i)); if (f > .01f) dot2(COL, ZB.q, W, H, c, false, p, (i % 3 ? V{1.f, .74f, .40f} : V{.75f, .86f, 1.f}) * (f * (.6f + 1.5f * R(6))), .12f + .18f * R(7) * R(7), 1.f); } }
API void obs_place(float *o) { o[0] = OCT.x; o[1] = OY; o[2] = OCT.z; o[3] = OMAZ; }
API void obs_sub(float ts, int s, int W, int H, float *rgb, float *q) { T0 = ts; if (ZB.W != W) { ZB.init(W, H); COL.resize((size_t)W * H); } Cam c; c.look(camPos(ts), camDir(ts), camRoll(ts), HFOV, W, H); float jx = fmodf(.5f + s * .7548777f, 1.f) - .5f, jy = fmodf(.5f + s * .5698403f, 1.f) - .5f; c.cx += jx * 1.1f; c.cy += jy * 1.1f; OUTK = sstep(93.0f, 96.0f, ts); MKF = 1 - .62f * sstep(92.6f, 97.f, ts); OBG = 1 + 1.35f * sstep(98.f, 105.f, ts); OPG = sstep(94.5f, 101.f, ts); towDynamic(ts, c.pos, c.f, DYT); makeChunks(DYT, CDT, 300); tsmDraw(DYT, c.pos.y + 10); pickTL(c.pos); ZB.clear(); drawMesh(ZB, c, DYT, CDT, 0, false); shadeTow(ZB, COL, c, nullptr); overlayTow(COL, ZB.q, W, H, c); shine(ts, W, H, c); memcpy(rgb, COL.data(), sizeof(float) * 3 * W * H); for (int i = 0; i < W * H; i++) q[i] = ZB.id[i] < 0 ? 0.f : ZB.q[i]; }
API void obs_finish(const float *a, int W, int H, float t, unsigned char *o) { vector<V> v((V *)a, (V *)a + (size_t)W * H); vector<uint8_t> px; finish(v, W, H, t, px); memcpy(o, px.data(), px.size()); }
'''
open('fr_obs.cpp','w').write(s)
# ---------------- the castle and the ocean, as a library
w=open('/home/claude/lr/real/world_r.h').read()
def R(t,a,b,n=1):
    assert t.count(a)==n,(t.count(a),a[:90]); return t.replace(a,b)
i=w.index('  fourWalls(53, 89, -48, -12, 134, 155, "aa", "aa");'); j=w.index('\n',i); print(w[i:j]); w=w[:i]+w[j:]
open('world_r9.h','w').write(w)
s=open('/home/claude/lr/real/out.cpp').read(); s=R(s,'world_r.h','world_r9.h'); i=s.index('int main(int ac'); s=s[:i]
s=R(s,"MAZ = -23.0f * PI / 180, MEL = 14.2f * PI / 180","MAZ = -38.0f * PI / 180, MEL = 24.f * PI / 180")
s=R(s,"owl(t, c); // OWLT","// OWLT"); s=re.sub(r"makeBeads\(t\);","BD.clear();",s,count=1) if "makeBeads(t);" in s else s
s=R(s,"SKYA = {.0074f, .0108f, .0180f}","SKYA = {.0096f, .0136f, .0222f}"); s=R(s,"float s2 = var * .5f + .00020f;","float s2 = var * 1.05f + .0010f;"); s=R(s,"min(1.15f, gl * .0062f)","min(1.15f, gl * .0170f)"); s=R(s,"wind * (a - dr * .5f) + V{.7f * sinf(a * .8f + i), .28f * a,","wind * (.21f * a * a) + V{(.5f + .20f * a) * sinf(a * .5f + i * .031f) + .6f * sinf(a * .8f + i), 2.3f * a / (1 + .035f * a),"); s=R(s,"if (a > 11) continue;","if (a > 18) continue;"); s=R(s,"(1 - sstep(8, 11, a))","(1 - sstep(9, 18, a))"); s=R(s,"float al = .74f * chuff","float al = .25f * chuff"); s=R(s,"expf(-a * .21f)","expf(-a * .13f)"); s=R(s,"> 520) continue;","> 900) continue;")
s=R(s,"const V wind = {1.9f, .35f, .9f};","const V wind = {-1.75f, .35f, 1.55f};"); s=R(s,"for (int i = -270; i < 760; i++)","for (int i = 340; i < 1200; i++)"); s=R(s,"&& te > 20.8f && (i & 7)) continue;","&& te > 20.8f && (i & 1)) continue;")
s+='''
#include <cstring>
#define API extern "C" __attribute__((visibility("default")))
API void ext_setup() { initNoise(); oceanInit(); oceanUpdate(0); loadAssets("/home/claude/lr/real/assets.bin"); buildWorld(); bake(); lampGrid(); bounceTable(); rtInit(); rtStatic(S, rtSkip); makeChunks(S, CS); }
// o: position, direction, roll. obs: the observatory already drawn, with its depth. fogK: how much of the outdoor haze lies over it; dim: how bright the stars are
API void ext_sub(float ts, int s, int ns, int W, int H, const float *o, const float *orgb, const float *oq, float fogK, float dim, float amb, float *out) { T0 = ts; TC = ts; if (ZB.W != W) { ZB.init(W, H); COL.resize((size_t)W * H); } int rw = W * 3 / 4, rh = H * 3 / 4; oceanUpdate(ts + 40); SKIM = 0; WK.clear(); Cam c; V P0 = {o[0], o[1], o[2]}, D0 = {o[3], o[4], o[5]}; c.look(P0, D0, o[6], HFOV, W, H); CN = c; placeAll(ts, c); packGlow(); makeChunks(D, CD);
  const V *OC = (const V *)orgb; if (s % max(1, ns / 2) == 0) { RC.look(c.pos, c.f, o[6], HFOV, rw, rh); ZR.init(rw, rh); drawMesh(ZR, RC, S, CS, 0, true); drawMesh(ZR, RC, D, CD, S.t.size(), true); RF.W = rw; RF.H = rh; RF.c.resize(rw * rh); shadeView(ZR, RF.c, RC, true, s * 77 + 5); drawFalls(RF.c, ZR.q, rw, rh, RC, true); drawAdd(RF.c, ZR.q, rw, rh, RC, true); RF.d = ZR.q; blurCols(); }
  float jx = fmodf(.5f + s * .7548777f, 1.f) - .5f, jy = fmodf(.5f + s * .5698403f, 1.f) - .5f; c.cx += jx * 1.1f; c.cy += jy * 1.1f; ZB.clear(); drawMesh(ZB, c, S, CS, 0, false); drawMesh(ZB, c, D, CD, S.t.size(), false); if (s == 0) { F.init(W, H); TR.resize((size_t)W * H); } rtDyn(D, rtSkip); fill(TR.begin(), TR.end(), 1.f); shadeView(ZB, COL, c, false, hashu(s * 991 + (int)(ts * 1000)), true, s == ns / 2, s);
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { size_t i = (size_t)y * W + x; if (oq[i] > ZB.q[i]) { V d = c.ray(x + .5f, y + .5f); V a = OC[i]; COL[i] = fogK > 0 ? mix(a, fogApply(a, c.pos, d, 1 / oq[i], .5f, false), fogK) : a; ZB.q[i] = oq[i]; PXB[i] = PX{{0, 0, 0}, {0, 0, 0}, {0, 0, 0}, {0, 0, 0}, 0, 0, 0}; if (s == ns / 2) F.q[i] = 0; } else if (ZB.q[i] <= 0) { V d = c.ray(x + .5f, y + .5f), dn = norm(d); float w = mixf(1.f, sstep(.0f, .19f, dn.y), fogK); V hz = fogApply(COL[i], c.pos, d, 2600, .5f, false); COL[i] = mix(hz, OC[i] * dim, w); } }
  drawFalls(COL, ZB.q, W, H, c, false); makeSmoke(ts, c); drawSmoke(COL, ZB.q, W, H, c, s); drawAdd(COL, ZB.q, W, H, c, false); layerAdd(); memcpy(out, COL.data(), sizeof(float) * 3 * W * H); if (s == ns - 1) { static vector<V> ex; ex.assign((size_t)W * H, V{0, 0, 0}); compose(ex, ns); for (size_t i = 0; i < ex.size(); i++) { out[i * 3] += ex[i].x * ns; out[i * 3 + 1] += ex[i].y * ns; out[i * 3 + 2] += ex[i].z * ns; } } (void)amb; }
API void ext_finish(const float *a, int W, int H, float t, unsigned char *o) { vector<V> v((V *)a, (V *)a + (size_t)W * H); vector<uint8_t> px; finish(v, W, H, t, px); memcpy(o, px.data(), px.size()); }
'''
open('fr_ext.cpp','w').write(_lit(s))
open('fr_finale.cpp','w').write(r'''
#include <dlfcn.h>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <string>
#include <unistd.h>
#include <sys/wait.h>
#include <ctime>
using namespace std;
static void (*obs_setup)(), (*ext_setup)(), (*obs_cam)(float, float *), (*obs_place)(float *), (*obs_sub)(float, int, int, int, float *, float *), (*ext_sub)(float, int, int, int, int, const float *, const float *, const float *, float, float, float, float *), (*ofin)(const float *, int, int, float, unsigned char *), (*efin)(const float *, int, int, float, unsigned char *);
static float ss(float a, float b, float x) { x = (x - a) / (b - a); x = x < 0 ? 0 : x > 1 ? 1 : x; return x * x * (3 - 2 * x); }
static float OP[4]; static const float KX = .8f, CX[3] = {71, 134.4f, -29.5f}, SHUT = .24f; static float DEL;
static void toExt(const float *o, float *e) { float c = cosf(DEL), s = sinf(DEL), x = o[0] - OP[0], z = o[2] - OP[2]; e[0] = CX[0] + KX * (x * c + z * s); e[1] = CX[1] + KX * (o[1] - OP[1]); e[2] = CX[2] + KX * (z * c - x * s); e[3] = o[3] * c + o[5] * s; e[4] = o[4]; e[5] = o[5] * c - o[3] * s; e[6] = o[6]; }
static void frame(float T, int W, int H, int ns, vector<unsigned char> &px) { size_t N = (size_t)W * H; vector<float> acc(N * 3, 0.f), rgb(N * 3), q(N), out(N * 3); px.resize(N * 3); for (int s = 0; s < ns; s++) { float ts = T + SHUT / 30.f * ((s + .5f) / ns - .5f), c[7], e[7]; obs_cam(ts, c); toExt(c, e); obs_sub(ts, s, W, H, rgb.data(), q.data()); for (auto &v : q) v /= KX; ext_sub(ts - 68.f, s, ns, W, H, e, rgb.data(), q.data(), ss(92.2f, 95.5f, T), 1 - .42f * ss(92.2f, 98.f, T), 1, out.data()); for (size_t i = 0; i < N * 3; i++) { float v = out[i] * (1 + .16f * ss(95.f, 100.f, T)); acc[i] += (v > 14 ? 14 : v) / ns; } }
  float w = ss(92.6f, 96.5f, T); vector<unsigned char> a(N * 3), b(N * 3); ofin(acc.data(), W, H, T + 19.5f, a.data()); if (w <= 0) { px = a; return; } efin(acc.data(), W, H, T - 68.f, b.data()); for (size_t i = 0; i < N * 3; i++) px[i] = (unsigned char)((a[i] * (1 - w) + b[i] * w) * (1 - ss(109.9f, 111.05f, T)) + .5f); }
int main(int ac, char **av) { if (chdir("/home/claude/lr/real/run")) return 1; void *o = dlopen("/home/claude/lr/real/fr_obs.so", RTLD_NOW | RTLD_LOCAL), *e = dlopen("/home/claude/lr/real/fr_ext.so", RTLD_NOW | RTLD_LOCAL); if (!o || !e) { puts(dlerror()); return 1; }
#define G(h, n, f) *(void **)&f = dlsym(h, n)
  G(o, "obs_setup", obs_setup); G(o, "obs_cam", obs_cam); G(o, "obs_place", obs_place); G(o, "obs_sub", obs_sub); G(o, "obs_finish", ofin); G(e, "ext_setup", ext_setup); G(e, "ext_sub", ext_sub); G(e, "ext_finish", efin); obs_setup(); ext_setup(); obs_place(OP); DEL = M_PI + 38 * M_PI / 180 - OP[3]; string m = av[1]; int W = atoi(av[2]), H = atoi(av[3]), ns = atoi(av[4]); vector<unsigned char> px;
  if (m == "path") { for (float T = 91; T < 111.2f; T += .6f) { float c[7], x[7]; obs_cam(T, c); toExt(c, x); printf("%5.1f  %6.1f %6.1f %6.1f  yaw %6.1f pitch %5.1f roll %5.1f\n", T, x[0], x[1], x[2], atan2f(x[3], -x[5]) * 57.3f, asinf(x[4]) * 57.3f, x[6] * 57.3f); } return 0; }
  if (m == "still") { int n = 0; for (int a = 5; a + 1 < ac; a += 2) { if (n++ >= 2) { int st; wait(&st); } if (!fork()) { frame(atof(av[a]), W, H, ns, px); FILE *f = fopen(av[a + 1], "wb"); fprintf(f, "P6\n%d %d\n255\n", W, H); fwrite(px.data(), 1, px.size(), f); fclose(f); _exit(0); } } int st; while (wait(&st) > 0); return 0; }
  int nseg = (ac - 5) / 3; for (int s = 0; s < nseg; s++) { int f0 = atoi(av[5 + s * 3]), f1 = atoi(av[6 + s * 3]); string out = av[7 + s * 3]; if (s >= 2) { int st; wait(&st); } if (!fork()) { string tmp = out.substr(0, out.size() - 4) + ".part.mp4"; char cmd[700]; snprintf(cmd, 700, "ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s %dx%d -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 15 -preset medium -threads 1 -pix_fmt yuv420p %s", W, H, tmp.c_str()); FILE *p = popen(cmd, "w"); time_t t0 = time(0); for (int f = f0; f < f1; f++) { frame(f / 30.f, W, H, ns, px); fwrite(px.data(), 1, px.size(), p); if ((f - f0) % 10 == 9) fprintf(stderr, "%s %d/%d %.1fs/f\n", out.c_str(), f - f0 + 1, f1 - f0, (time(0) - t0) / (float)(f - f0 + 1)); } int rc = pclose(p); if (!rc) rename(tmp.c_str(), out.c_str()); _exit(rc != 0); } } int st; while (wait(&st) > 0); }
''')
