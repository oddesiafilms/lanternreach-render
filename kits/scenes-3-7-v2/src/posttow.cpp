// the tower's air: warm haze, lamp glow, dust, sparks where the great staircases lock, and the lens
#include "../../scenes-1-2-v2/src/hall/core.h"
#include <array>
#include "path.h"
#define main main_old
#include "../../scenes-1-2-v2/src/hall/hall5.cpp"
#undef main
#include "fig.h"
#include "walk.h"
#include "spell.h"
static V owlAt(float T) { return camPos(T) + V{0, .1f, 0}; }
static Cam rcam(const char *f, int W, int H) { FILE *i = fopen(f, "r"); V q[4]; for (auto &v : q) fscanf(i, "%f %f %f", &v.x, &v.y, &v.z); float hf; fscanf(i, "%f", &hf); fclose(i); Cam c; c.look(q[0], q[3], 0, hf, W, H); c.r = q[1]; c.u = q[2]; c.f = q[3]; return c; }
static void par2(int n, function<void(int)> f) { int T = max(1u, thread::hardware_concurrency()); vector<thread> th; for (int k = 0; k < T; k++) th.emplace_back([=] { for (int i = k; i < n; i += T) f(i); }); for (auto &t : th) t.join(); }
#include "spell_draw.h"
#include "lib.h"
#include "tow.h"
static float yAt(float T) { return camPos(T).y; }
#define dot2(col, iz, W, H, c, mir, ...) dotS(col, iz, W, H, c, __VA_ARGS__)
struct Glo { V p; float I; int k; }; static vector<Glo> GL_; static struct { int n; float x[64], y[64], z[64], I[64], h[64]; } GAT;
static const V MLD = norm(V{.135f, 1.f, -.085f});
static float shaftG(V P) { float t = (TYT - 1 - P.y) / MLD.y; if (t < 0) return 0; V q = P + MLD * t; float x = q.x - TC.x, z = q.z - TC.z, r = hypotf(x, z); if (r > 21) return 0; float a = atan2f(x, z) + .3f, s = PI / 3; a -= s * roundf(a / s); float d = min(hypotf(r * sinf(a), r * cosf(a) - 9.8f) - .3f, r); return 1 - sstep(1.5f, 3.2f, d); }
static V airT(V col, V o, V dn, float T, float jit) { float k = expf(-T * .0075f); col = col * k + V{.0150f, .0078f, .0036f} * (1 - k); { const int N = 18; float Tm = min(T, 60.f), L = 0; for (int i = 0; i < N; i++) { float s = Tm * (i + jit) / N; V P = o + dn * s; if (P.y > TYT) break; float g = shaftG(P); if (g > 0) L += g * expf(-s * .012f) * (.5f + .9f * vn({P.x * .23f + T0 * .10f, P.y * .16f - T0 * .16f, P.z * .23f})); } col += V{.62f, .34f, .14f} * (L * Tm / N * .0016f); }
  float R = 0; for (int i = 0; i < GAT.n; i++) { float rx = GAT.x[i] - o.x, ry = GAT.y[i] - o.y, rz = GAT.z[i] - o.z, b = rx * dn.x + ry * dn.y + rz * dn.z, hh = max(0.f, rx * rx + ry * ry + rz * rz - b * b) + GAT.h[i], ih = 1 / sqrtf(hh); R += GAT.I[i] * (atanf((T - b) * ih) + atanf(b * ih)) * ih; } return col + AMB * R; }
int main(int ac, char **av) { // t cam raw W H out expo glowfile [lightfile]
  float t = atof(av[1]); int W = atoi(av[4]), H = atoi(av[5]); float expo = atof(av[7]); initNoise(); T0 = t; Cam c = rcam(av[2], W, H); vector<float> raw((size_t)W * H * 5); { FILE *f = fopen(av[3], "rb"); if (fread(raw.data(), 4, raw.size(), f) != raw.size()) return 1; fclose(f); } { FILE *f = fopen(av[8], "r"); Glo g; while (fscanf(f, "%f %f %f %f %d", &g.p.x, &g.p.y, &g.p.z, &g.I, &g.k) == 5) GL_.push_back(g); fclose(f); }
  V o = c.pos; { vector<pair<float, int>> q; for (size_t i = 0; i < GL_.size(); i++) { V d = GL_[i].p - o; if (dot(d, c.f) > -3 && !GL_[i].k) q.push_back({dot(d, d), (int)i}); } sort(q.begin(), q.end()); int n = min<int>(48, q.size()); float far = n ? q[n - 1].first : 1; GAT.n = n; for (int i = 0; i < n; i++) { auto &g = GL_[q[i].second]; GAT.x[i] = g.p.x; GAT.y[i] = g.p.y; GAT.z[i] = g.p.z; GAT.I[i] = .00020f * g.I * sat((1 - q[i].first / far) * 3); GAT.h[i] = .12f; } }
  vector<V> col((size_t)W * H); vector<float> iz((size_t)W * H); par2(H, [&](int y) { for (int x = 0; x < W; x++) { size_t i = (size_t)y * W + x; float *q = &raw[i * 5]; float al = sat(q[3]); V d = c.ray(x + .5f, y + .5f), dn = norm(d); float dl = len(d); bool sky = q[4] > 8e5f || al < .003f; iz[i] = sky ? 0 : 1 / q[4]; V v = {q[0], q[1], q[2]}; col[i] = airT(v, o, dn, sky ? 60.f : min(200.f, q[4] * dl), h1(hashu(i * 2654435761u + 5))); } });
  for (auto &g : GL_) { float r2 = dot(g.p - o, g.p - o); if (r2 < 1.4f || dot(g.p - o, c.f) < .3f) continue; if (!g.k) glowSpr(col, iz, W, H, c, false, g.p, AMB * (.040f * powf(g.I, .7f)), .9f); else glowSpr(col, iz, W, H, c, false, g.p, AMB * (.085f * sat(g.I)), .34f + .22f * g.I); }
  { float op = gOpen(t), u = t - TLK; if (op > .01f) { V R = {sinf(GAZ), 0, cosf(GAZ)}; V p = V{TC.x, flY(GK) + 2.5f, TC.z} + R * (TAP - 1.2f); glowSpr(col, iz, W, H, c, false, p, AMB * (.30f * op), 3.2f); glowSpr(col, iz, W, H, c, false, p - R * 1.5f, AMB * (.10f * op), 7.f); } if (u > 0 && u < 3.2f) for (int i = 0; i < 520; i++) { auto R = [&](int k) { return h1(i * 733 + k * 577 + 31); }; float side = i & 1 ? 1.f : -1.f, an = GAZ + (i & 1 ? GDL : 0) + (R(0) - .5f) * .27f; V p = tc(17.9f - 3.6f * R(1) * R(1) - .9f * R(2) * sat(u * 1.6f), an + side * .02f * u * (R(5) - .3f), flY(GK) - .3f + .9f * R(3) * sat(u * 5) - (.5f + 1.3f * R(4)) * u * u * .62f - .3f * u); float f = sat(u * 9) * sat((3.2f - u * (.8f + .6f * R(6))) * .7f); if (f > 0) dot2(col, iz, W, H, c, false, p, V{1.f, .70f, .38f} * (.35f * f * (.3f + R(7))), .020f, 1.3f); } }
  for (int i = 0; i < 1300; i++) { auto R = [&](int k) { return h1(i * 397 + k * 911 + 7); }; V p = tc(20 * sqrtf(R(0)), R(1) * 6.28f + t * .02f, o.y - 12 + fmodf(R(2) * 46 + t * (.1f + .2f * R(3)) - o.y + 4600, 46.f)); dot2(col, iz, W, H, c, false, p, V{.95f, .60f, .28f} * (.12f * R(4)), .012f, 1.2f); }
  if (ac > 9) { FILE *f = fopen(av[9], "wb"); for (size_t i = 0; i < col.size(); i++) { float a[4] = {col[i].x, col[i].y, col[i].z, iz[i]}; fwrite(a, 4, 4, f); } fclose(f); return 0; }
  for (auto &v : col) v = V{min(v.x, 14.f), min(v.y, 14.f), min(v.z, 14.f)} * expo; vector<uint8_t> px; finish(col, W, H, t + 5, px); FILE *f = fopen(av[6], "wb"); fprintf(f, "P6\n%d %d\n255\n", W, H); fwrite(px.data(), 1, px.size(), f); fclose(f); return 0; }
