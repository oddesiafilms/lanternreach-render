// writes out the tower of staircases and portraits:  static DIR | frame DIR t rate
#include "../../scenes-1-2-v2/src/hall/core.h"
#include <functional>
#include <thread>
#include <array>
#include <unistd.h>
static const float D2R = PI / 180; static float T0 = 0;
#include "../../scenes-1-2-v2/src/hall/geo5.h"
#include "path.h"
#include "fig.h"
#include "walk.h"
#include "lib.h"
#include "tow.h"
static float yAt(float T) { return camPos(T).y; }
static const float HFOV = 72 * D2R;
static void wmesh(const Mesh &M, string f) { FILE *o = fopen(f.c_str(), "wb"); int nv = M.v.size(), nt = M.t.size(); fwrite(&nv, 4, 1, o); fwrite(&nt, 4, 1, o); for (auto &v : M.v) { float a[6] = {v.p.x, v.p.y, v.p.z, v.u, v.v, v.aux}; fwrite(a, 4, 6, o); } for (auto &t : M.t) { int a[4] = {t.a, t.b, t.c, t.mat}; fwrite(a, 4, 4, o); } fclose(o); }
static void wlights(const vector<TLamp> &L, string f, float T, const char *mode) { FILE *o = fopen(f.c_str(), mode); for (auto &l : L) fprintf(o, "%g %g %g %g %g\n", l.p.x, l.p.y, l.p.z, l.I, l.h); fclose(o); }
static PorI inst(const Por &p, float T) { const V Y = {0, 1, 0}; float a = TPH + p.f * PI / 4; V R = {sinf(a), 0, cosf(a)}, t = {cosf(a), 0, -sinf(a)}; PorI q; float tl = (p.ph - .5f) * .022f; V X = t * -1.f; q.X = X * cosf(tl) + Y * sinf(tl); q.U = Y * cosf(tl) - X * sinf(tl); q.N = R * -1.f; q.o = V{TC.x, p.y, TC.z} + R * (TAP - .02f) + t * p.s; q.hw = p.hw; q.hh = p.hh; q.d = p.d; q.f = p.f; q.fr = p.fr; q.crop = p.crop; q.yaw = 0; q.lit = p.lamp ? 1.f + .04f * sinf(T * 9 + p.ph * 50) * sinf(T * 5.3f + p.ph * 20) : 0; q.ls = p.s; q.ly = p.y; q.lo = .26f + .16f * p.hh; q.ln = p.hw * .46f; q.R = p.hh * 1.9f; q.wd = 1; return q; }
int main(int ac, char **av) { initNoise(); buildLib(); setupTower(); string m = av[1], d = av[2]; const V Y = {0, 1, 0};
  if (m == "static") { S.clear(); TPASS = 0; towDynamic(60, {TC.x, TY0 + 9, TC.z}, {0, 0, 1}, S); wlights(TLM, d + "/tlights.txt", 60, "w"); wlights(TLD, d + "/tlights.txt", 60, "a");
    // walls of the same laid stone as the hall, a tunnel mouth below and the great archway above; roped shafts in the corners
    const float side = 2 * TAP * tanf(PI / 8); for (int f = 0; f < 8; f++) { float a = TPH + f * PI / 4; V R = {sinf(a), 0, cosf(a)}, t = {cosf(a), 0, -sinf(a)}; Pl W = {V{TC.x, 0, TC.z} + R * TAP, t, R * -1.f}; vector<Arch> ho; if (f == 0) ho.push_back({0, 2.02f, TY0 - .02f, TY0 + 2.9f}); if (f == UF) ho.push_back({0, UW + .10f, UY0 - .02f, UY0 + UYS}); if (f == GF) ho.push_back({0, 1.95f, flY(GK) - .02f, flY(GK) + 3.f}); wallWith(W, -side / 2, side / 2, TY0 - .1f, TYT + .6f, ho, .42f); if (f == 0) { opening(W, ho[0], .5f, WALL, .15f); }
      float ac_ = a + PI / 8, rc = TAP / cosf(PI / 8) - .15f; int ny = (int)((TYT + .5f - TY0) / .30f); const int n = 40; int b = S.v.size(); for (int j = 0; j <= ny; j++) for (int i = 0; i <= n; i++) { float q = i * 2 * PI / n, y = mixf(TY0, TYT + .5f, j / (float)ny); V o = tc(rc, ac_, y); float k = 5 * q - (y - TY0) * 1.55f, r = .86f + .115f * powf(fabsf(sinf(k * .5f)), .8f); float dk = .115f * .8f * powf(max(.02f, fabsf(sinf(k * .5f))), -.2f) * cosf(k * .5f) * (sinf(k * .5f) > 0 ? .5f : -.5f); V e = {sinf(q), 0, cosf(q)}, tg = {cosf(q), 0, -sinf(q)}; V nn = norm(e - tg * (dk * 5 / r) + Y * (dk * 1.55f)); S.vert(o + e * r, nn, q * .95f, y, 2); } for (int j = 0; j < ny; j++) for (int i = 0; i < n; i++) { int k = b + j * (n + 1) + i; S.tri(k, k + 1, k + n + 2, TAXL); S.tri(k, k + n + 2, k + n + 1, TAXL); }
      for (int k = 0; k <= NF; k++) { float y = k == NF ? TYT - .1f : flY(k); V o = tc(rc, ac_, y); lathe(PIL, o, k ? vector<pair<float, float>>{{.98f, -.95f}, {1.02f, -.90f}, {.98f, -.84f}, {1.0f, -.70f}, {1.12f, -.50f}, {1.22f, -.46f}, {1.22f, -.40f}} : vector<pair<float, float>>{{1.25f, 0}, {1.25f, .30f}, {1.16f, .36f}, {1.18f, .46f}, {1.06f, .56f}, {1.10f, .64f}, {1.0f, .72f}}, 32, .5f); } }
    POR_FLAMES = 0; for (size_t i = 0; i < POR.size(); i++) putPortrait(inst(POR[i], 60), POR[i].shape, i, POR[i].lamp, S); T_eye = {TC.x, TY0 + 30, TC.z};
    wmesh(S, d + "/tow.bin"); FILE *o = fopen((d + "/por.txt").c_str(), "w"); for (size_t i = 0; i < POR.size(); i++) { PorI q = inst(POR[i], 60); fprintf(o, "%zu %d %d %d %d %g %g %g %g %g %g %g %g %g %g %g %g %g %g %g %g %d\n", i, q.d, q.f, POR[i].shape, q.fr, q.hw, q.hh, q.crop, POR[i].Tw, q.o.x, q.o.y, q.o.z, q.X.x, q.X.y, q.X.z, q.U.x, q.U.y, q.U.z, q.N.x, q.N.y, q.N.z, POR[i].lamp ? 1 : 0); } fclose(o);
    o = fopen((d + "/tpath.txt").c_str(), "w"); for (int i = 0; i <= 30 * 26; i++) { float t = 54 + i / 30.f; V p = camPos(t); fprintf(o, "%g %g %g %g\n", t, p.x, p.y, p.z); } fclose(o); printf("tower %zu tris, %zu portraits, %zu lamps\n", S.t.size(), POR.size(), TLM.size() + TLD.size()); return 0; }
  float t = atof(av[3]), rate = atof(av[4]); const float h = .004f; T0 = t; V eye = camPos(t), fw = camDir(t); T_eye = eye; Mesh M[3]; TPASS = 1; for (int k = 0; k < 3; k++) { towDynamic(t + (k - 1) * h, eye, fw, M[k]); if (k == 1) wlights(TLD, d + "/tdlights.txt", t, "w"); } bool ok = M[0].v.size() == M[1].v.size() && M[2].v.size() == M[1].v.size(); vector<V> vel(M[1].v.size(), V{0, 0, 0}); if (ok) for (size_t i = 0; i < vel.size(); i++) vel[i] = (M[2].v[i].p - M[0].v[i].p) * (.5f / h * rate); wmesh(M[1], d + "/tdyn.bin"); FILE *o = fopen((d + "/tdynv.bin").c_str(), "wb"); fwrite(vel.data(), 12, vel.size(), o); fclose(o);
  Mesh R; TPASS = 2; towDynamic(t, eye, fw, R); POR_FLAMES = 1; T_por = t; for (size_t i = 0; i < POR.size(); i++) if (POR[i].lamp) { PorI q = inst(POR[i], t); float L = len(q.o - eye); q.wd = max(1.f, .013f * L); putPortrait(q, POR[i].shape, i, true, R); } wmesh(R, d + "/trail.bin");
  o = fopen((d + "/door.txt").c_str(), "w"); V dp = doorP(); fprintf(o, "%g %g %g %g %g\n", gOpen(t), TLK, dp.x, dp.y, dp.z); fclose(o);
  o = fopen((d + "/wcam.txt").c_str(), "w"); for (int k = -1; k <= 1; k++) { float q = t + k * rate / 30.f; Cam c; c.look(camPos(q), camDir(q), camRoll(q), HFOV, 1920, 1080); for (V x : {c.pos, c.r, c.u, c.f}) fprintf(o, "%.6f %.6f %.6f\n", x.x, x.y, x.z); fprintf(o, "%.6f\n", HFOV); } fclose(o); return 0; }
