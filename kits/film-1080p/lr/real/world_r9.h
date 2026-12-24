// Lanternreach: original academy, a rising spiral of coral terraces around a waterfall
#pragma once
#include "../core.h"
#include "rt.h"
#include <array>
static Mesh S;               // static world
static vector<Lamp> L;       // lamps used for baking and halos
static Rng R0(77);
const float YB = 5, TH = 14; const int K = 13;
const float D2R = PI / 180;
static float Rout(float k) { return 118 - 4.2f * k; }
static float Rin(float k) { return 45 + 0.9f * k; }
static float thS(float k) { return (-150 + 19.0f * k) * D2R; }
static float thE(float k) { return (150 - 2.6f * k) * D2R; }

struct Wall { float R, th0; int dir; float cx, cz; bool flat = false; V o{}, ax{}, nn{};
  V P(float u, float y, float d) const { if (flat) { V p = o + ax * u + nn * d; p.y = y; return p; } float th = th0 + u / R, r = R + dir * d; return {cx + r * sinf(th), y, cz - r * cosf(th)}; } };

static void tube(int m, const vector<V> &p, float r, int ns, bool closed, float aux = 0, float r1 = -1) {
  int n = p.size(); int base = S.v.size(); V prev = {0, 1, 0}; float L0 = 0;
  for (int i = 0; i < n; i++) {
    V t = closed ? p[(i + 1) % n] - p[(i + n - 1) % n] : p[min(i + 1, n - 1)] - p[max(i - 1, 0)]; t = norm(t);
    V a = prev - t * dot(prev, t); if (len(a) < 1e-3f) a = cross(t, {1, 0, 0}); a = norm(a); prev = a; V b = cross(t, a);
    if (i) L0 += len(p[i] - p[i - 1]); float rr = r1 < 0 ? r : mixf(r, r1, i / (float)(n - 1));
    for (int j = 0; j <= ns; j++) { float q = j * 2 * PI / ns; V d = a * cosf(q) + b * sinf(q); S.vert(p[i] + d * rr, d, j / (float)ns, L0, aux); }
  }
  int w = ns + 1;
  for (int i = 0; i < (closed ? n : n - 1); i++) for (int j = 0; j < ns; j++) { int i2 = (i + 1) % n; S.tri(base + i * w + j, base + i2 * w + j, base + i2 * w + j + 1, m); S.tri(base + i * w + j, base + i2 * w + j + 1, base + i * w + j + 1, m); }
}
static void sphere(Mesh &M, int m, V c, float r, int nu, int nv, float aux = 0, V sc = {1, 1, 1}) {
  int b = M.v.size();
  for (int i = 0; i <= nv; i++) for (int j = 0; j <= nu; j++) { float a = i * PI / nv, q = j * 2 * PI / nu; V d = {sinf(a) * cosf(q), cosf(a), sinf(a) * sinf(q)}; M.vert(c + V{d.x * r * sc.x, d.y * r * sc.y, d.z * r * sc.z}, norm({d.x / sc.x, d.y / sc.y, d.z / sc.z}), j / (float)nu, i / (float)nv, aux); }
  for (int i = 0; i < nv; i++) for (int j = 0; j < nu; j++) { int k = b + i * (nu + 1) + j; M.tri(k, k + 1, k + nu + 2, m); M.tri(k, k + nu + 2, k + nu + 1, m); }
}
static V warm(float s) { return mix(V{1.0f, .50f, .17f}, V{1.0f, .66f, .34f}, s); }
static void lampBall(V p, float r, float I, float halo) { sphere(S, LAMP, p, r, 8, 6, 1.0f); L.push_back({p, warm(.5f), I, {0, 1, 0}, true, halo}); }

static void arcBox(float cx, float cz, float r0, float r1, float y0, float y1, float a, float b, int m, bool ends = true, int mTop = -1) {
  int n = max(1, (int)ceilf(fabsf(b - a) * r1 / 3.0f)); if (mTop < 0) mTop = m;
  auto P = [&](float r, float t, float y) { return V{cx + r * sinf(t), y, cz - r * cosf(t)}; };
  for (int i = 0; i < n; i++) {
    float t0 = mixf(a, b, i / (float)n), t1 = mixf(a, b, (i + 1) / (float)n), tm = (t0 + t1) / 2, u0 = t0 * r1, u1 = t1 * r1;
    S.quad(m, P(r1, t0, y0), P(r1, t1, y0), P(r1, t1, y1), P(r1, t0, y1), P(r1 + 50, tm, y0), u0, y0, u1, y1);
    S.quad(m, P(r0, t0, y0), P(r0, t1, y0), P(r0, t1, y1), P(r0, t0, y1), P(max(0.f, r0 - 20), tm, y0), u0, y0, u1, y1);
    int nr = max(1, (int)((r1 - r0) / 4));
    for (int j = 0; j < nr; j++) { float ra = mixf(r0, r1, j / (float)nr), rb = mixf(r0, r1, (j + 1) / (float)nr); S.quad(mTop, P(ra, t0, y1), P(ra, t1, y1), P(rb, t1, y1), P(rb, t0, y1), P(r1, tm, y1 + 90), u0, ra, u1, rb); }
    if (y0 > 3) S.quad(m, P(r0, t0, y0), P(r0, t1, y0), P(r1, t1, y0), P(r1, t0, y0), P(r1, tm, y0 - 90), u0, r0, u1, r1);
  }
  if (ends) for (int e = 0; e < 2; e++) { float t = e ? b : a; int nr = max(1, (int)((r1 - r0) / 5)), ny = max(1, (int)((y1 - y0) / 5));
      for (int i = 0; i < nr; i++) for (int j = 0; j < ny; j++) { float ra = mixf(r0, r1, i / (float)nr), rb = mixf(r0, r1, (i + 1) / (float)nr), ya = mixf(y0, y1, j / (float)ny), yb = mixf(y0, y1, (j + 1) / (float)ny); S.quad(m, P(ra, t, ya), P(rb, t, ya), P(rb, t, yb), P(ra, t, yb), P(ra, t + (e ? .5f : -.5f), ya), ra, ya, rb, yb); } }
}
static void bayRound(const Wall &W, float uc, float w, float y0, float h, float rad, float lit) {
  float yc = y0 + h * .5f; const int N = 16; float hu[N + 1], hv[N + 1], ou[N + 1], ov[N + 1];
  for (int i = 0; i <= N; i++) { int k = i % N, s = k / 4; float t = (k % 4) / 4.f * 2 - 1; float x, y; if (s == 0) x = t, y = -1; else if (s == 1) x = 1, y = t; else if (s == 2) x = -t, y = 1; else x = -1, y = -t;
    ou[i] = uc + x * w / 2; ov[i] = yc + y * h / 2; float a = atan2f(y * h, x * w); hu[i] = uc + rad * cosf(a); hv[i] = yc + rad * sinf(a); }
  V eye = W.P(uc, yc, 6), eyeIn = W.P(uc, yc, -.2f);
  int b = S.vert(W.P(uc, yc, -.55f), norm(eye - W.P(uc, yc, 0)), 0, 0, lit);
  for (int i = 0; i < N; i++) {
    S.quad(STONE, W.P(hu[i], hv[i], 0), W.P(hu[i + 1], hv[i + 1], 0), W.P(ou[i + 1], ov[i + 1], 0), W.P(ou[i], ov[i], 0), eye, hu[i], hv[i], ou[i + 1], ov[i + 1]);
    // correct masonry uv per corner
    int q = S.v.size() - 4; S.v[q].u = hu[i]; S.v[q].v = hv[i]; S.v[q + 1].u = hu[i + 1]; S.v[q + 1].v = hv[i + 1]; S.v[q + 2].u = ou[i + 1]; S.v[q + 2].v = ov[i + 1]; S.v[q + 3].u = ou[i]; S.v[q + 3].v = ov[i];
    S.quad(PEARL, W.P(hu[i], hv[i], 0), W.P(hu[i + 1], hv[i + 1], 0), W.P(hu[i + 1], hv[i + 1], -.55f), W.P(hu[i], hv[i], -.55f), eyeIn);
    int a0 = S.vert(W.P(hu[i], hv[i], -.55f), S.v[b].n, (hu[i] - uc) / rad, (hv[i] - yc) / rad, lit), a1 = S.vert(W.P(hu[i + 1], hv[i + 1], -.55f), S.v[b].n, (hu[i + 1] - uc) / rad, (hv[i + 1] - yc) / rad, lit); S.tri(b, a0, a1, WINDOW);
  }
  vector<V> ring; for (int i = 0; i < N; i++) { float a = i * 2 * PI / N; ring.push_back(W.P(uc + (rad + .12f) * cosf(a), yc + (rad + .12f) * sinf(a), .08f)); }
  tube(PEARL, ring, .2f, 5, true, 1);
  if (lit > 0) L.push_back({W.P(uc, yc, .5f), warm(h1(S.v.size())), 5.5f * lit * rad * rad, norm(eye - W.P(uc, yc, 0)), false, 0});
}
static void bayArch(const Wall &W, float uc, float w, float y0, float h, float lit, float af = .36f, float D = 2.4f, float sill = .9f, float head = 1.4f, bool col0 = true) {
  float a = w * af, ysill = y0 + sill, ysp = y0 + h - a - head; vector<array<float, 4>> pt;
  pt.push_back({uc - a, ysill, uc - w / 2, ysill}); pt.push_back({uc - a, (ysill + ysp) / 2, uc - w / 2, (ysill + ysp) / 2});
  for (int i = 0; i <= 12; i++) { float f = PI - i * PI / 12, x = cosf(f), y = sinf(f), ox, oy; if (i <= 3) { ox = -w / 2; oy = mixf(ysp, y0 + h, i / 3.f); } else if (i >= 9) { ox = w / 2; oy = mixf(y0 + h, ysp, (i - 9) / 3.f); } else { ox = mixf(-w / 2, w / 2, (i - 3) / 6.f); oy = y0 + h; } pt.push_back({uc + a * x, ysp + a * y, uc + ox, oy}); }
  pt.push_back({uc + a, (ysill + ysp) / 2, uc + w / 2, (ysill + ysp) / 2}); pt.push_back({uc + a, ysill, uc + w / 2, ysill});
  V eye = W.P(uc, y0 + h / 2, 8), eyeIn = W.P(uc, y0 + h / 2, -.5f); V fn = norm(eye - W.P(uc, y0 + h / 2, 0));
  int c = S.vert(W.P(uc, ysp, -D), fn, 0, .2f, lit); vector<V> rim;
  for (size_t i = 0; i + 1 < pt.size(); i++) { auto &p = pt[i], &q = pt[i + 1];
    S.quad(STONE, W.P(p[0], p[1], 0), W.P(q[0], q[1], 0), W.P(q[2], q[3], 0), W.P(p[2], p[3], 0), eye); int k = S.v.size() - 4; S.v[k].u = p[0]; S.v[k].v = p[1]; S.v[k + 1].u = q[0]; S.v[k + 1].v = q[1]; S.v[k + 2].u = q[2]; S.v[k + 2].v = q[3]; S.v[k + 3].u = p[2]; S.v[k + 3].v = p[3];
    S.quad(LOGGIA, W.P(p[0], p[1], 0), W.P(q[0], q[1], 0), W.P(q[0], q[1], -D), W.P(p[0], p[1], -D), eyeIn, 1, (p[1] - ysp) / a, 1, (q[1] - ysp) / a, lit * .8f);
    int a0 = S.vert(W.P(p[0], p[1], -D), fn, (p[0] - uc) / a, (p[1] - ysp) / a, lit), a1 = S.vert(W.P(q[0], q[1], -D), fn, (q[0] - uc) / a, (q[1] - ysp) / a, lit); S.tri(c, a0, a1, LOGGIA); rim.push_back(W.P(p[0] + (p[0] - uc) * .06f, p[1], .08f)); }
  rim.push_back(W.P(pt.back()[0], pt.back()[1], .08f)); tube(PEARL, rim, .2f, 5, false, 1);
  int a0 = S.vert(W.P(uc - a, ysill, -D), fn, -1, (ysill - ysp) / a, lit), a1 = S.vert(W.P(uc + a, ysill, -D), fn, 1, (ysill - ysp) / a, lit); S.tri(c, a1, a0, LOGGIA);
  S.quad(STONE, W.P(uc - w / 2, y0, 0), W.P(uc + w / 2, y0, 0), W.P(uc + w / 2, ysill, 0), W.P(uc - w / 2, ysill, 0), eye, uc - w / 2, y0, uc + w / 2, ysill);
  S.quad(FLOOR, W.P(uc - a, ysill, 0), W.P(uc + a, ysill, 0), W.P(uc + a, ysill, -D), W.P(uc - a, ysill, -D), W.P(uc, ysill + 9, 0));
  if (col0) { vector<V> col = {W.P(uc - w / 2, y0, .1f), W.P(uc - w / 2, y0 + h * .5f, .1f), W.P(uc - w / 2, y0 + h, .1f)}; tube(PEARL, col, .32f, 7, false, 2); }
  if (lit > 0) L.push_back({W.P(uc, ysp, .3f), warm(h1(S.v.size() + 5)), (af < .2f ? 4.f : 9.f) * lit, fn, false, 0});
}
static void bayPlain(const Wall &W, float uc, float w, float y0, float h) {
  int n = max(1, (int)(h / 4)); for (int i = 0; i < n; i++) { float a = y0 + h * i / n, b = y0 + h * (i + 1) / n; S.quad(STONE, W.P(uc - w / 2, a, 0), W.P(uc + w / 2, a, 0), W.P(uc + w / 2, b, 0), W.P(uc - w / 2, b, 0), W.P(uc, a, 9), uc - w / 2, a, uc + w / 2, b); }
}
static void baySlit(const Wall &W, float uc, float w, float y0, float h, float lit) { bayPlain(W, uc, w, y0, h * .30f); bayArch(W, uc, w, y0 + h * .30f, h * .52f, lit, .105f, .9f, .5f, .9f, false); bayPlain(W, uc, w, y0 + h * .82f, h * .18f); }
static void banner(const Wall &W, float uc, float w, float ytop, float L) { int n = 14; for (int i = 0; i < n; i++) { float a = i / (float)n, b = (i + 1) / (float)n; auto P = [&](float s, float t) { float tip = t > .86f ? (t - .86f) / .14f : 0; return W.P(uc + s * w * .5f * (1 - tip * .98f), ytop - L * t, .75f + .22f * sinf(t * 7 + s * 2 + uc)); }; S.quad(BANNER, P(-1, a), P(1, a), P(1, b), P(-1, b), W.P(uc, ytop - L * a, 9), -1, a, 1, b, L / w); } vector<V> p = {W.P(uc - w * .62f, ytop, .75f), W.P(uc, ytop, .78f), W.P(uc + w * .62f, ytop, .75f)}; tube(BRASS, p, .13f, 6, false); }
static void merlons(float cx, float cz, float r, float y, float a, float b, float mw = 1.35f, float gap = .95f) { // battlements
  arcBox(cx, cz, r - .75f, r, y, y + .95f, a, b, STONE, true); int n = max(3, (int)roundf((b - a) * r / (mw + gap))); float st = (b - a) / n; for (int i = 0; i < n; i++) { float t = a + (i + .5f) * st, d = st * .5f * mw / (mw + gap); arcBox(cx, cz, r - .75f, r, y + .95f, y + 2.05f, t - d, t + d, STONE, true); }
}
static void corbels(float cx, float cz, float r, float out, float y, float a, float b) { // stone brackets that carry the battlements
  arcBox(cx, cz, r - .2f, r + out, y - .75f, y, a, b, STONE, true, FLOOR); int n = max(3, (int)roundf((b - a) * r / 1.9f)); float st = (b - a) / n, d = .36f / r; for (int i = 0; i < n; i++) { float t = a + (i + .5f) * st; arcBox(cx, cz, r - .2f, r + out * .92f, y - 1.45f, y - .75f, t - d, t + d, PEARL, true); arcBox(cx, cz, r - .2f, r + out * .50f, y - 2.15f, y - 1.45f, t - d, t + d, PEARL, true); }
}
static void lantern(V p, float s, float I) { // brass-caged glass lantern on top of a dome
  vector<V> st = {p, p + V{0, s * .5f, 0}}; tube(BRASS, st, s * .12f, 6, false); V c = p + V{0, s * 1.15f, 0}; sphere(S, LAMP, c, s * .55f, 12, 9, 1.6f, {1, 1.15f, 1}); L.push_back({c, warm(.4f), I, {0, 1, 0}, true, s});
  for (int i = 0; i < 6; i++) { float a = i * PI / 3; vector<V> r; for (int j = 0; j <= 8; j++) { float q = j * PI / 8; r.push_back(c + V{sinf(q) * cosf(a) * s * .66f, -cosf(q) * s * .76f, sinf(q) * sinf(a) * s * .66f}); } tube(BRASS, r, s * .045f, 4, false); }
  vector<V> tp = {c + V{0, s * .7f, 0}, c + V{0, s * 1.5f, 0}}; tube(BRASS, tp, s * .1f, 6, false, 0, s * .01f);
}
static void dome(float cx, float cz, float y, float R, float H, float lampS, float I) {
  const int nu = R > 12 ? 96 : 40, nv = 18; int b = S.v.size(); int ribs = R > 12 ? 24 : 12;
  auto P = [&](float q, float t) { float c = powf(max(0.f, cosf(t * PI * .5f)), .72f), r = R * c * (1 + .16f * sinf(PI * t)) * (1 + .035f * fabsf(cosf(q * ribs * .5f))) + R * .03f; float yy = H * (powf(t, .92f)); return V{cx + r * cosf(q), y + yy, cz + r * sinf(q)}; };
  for (int i = 0; i <= nv; i++) for (int j = 0; j <= nu; j++) { float t = i / (float)nv * .985f, q = j * 2 * PI / nu; V p = P(q, t), du = P(q + .01f, t) - P(q - .01f, t), dv = P(q, min(.999f, t + .01f)) - P(q, max(0.f, t - .01f)); V n = norm(cross(dv, du)); if (dot(n, p - V{cx, y - R * .4f, cz}) < 0) n = n * -1.f; S.vert(p, n, q * ribs / (2 * PI), t, 0); }
  for (int i = 0; i < nv; i++) for (int j = 0; j < nu; j++) { int k = b + i * (nu + 1) + j; S.tri(k, k + 1, k + nu + 2, COPPER); S.tri(k, k + nu + 2, k + nu + 1, COPPER); }
  vector<V> ring; int nr = nu; for (int i = 0; i < nr; i++) { float q = i * 2 * PI / nr; ring.push_back({cx + (R * 1.05f) * cosf(q), y + .1f, cz + (R * 1.05f) * sinf(q)}); } tube(BRASS, ring, max(.18f, R * .035f), 6, true);
  lantern({cx, y + H * .97f, cz}, lampS, I);
}
static void tower(float cx, float cz, float r, float y0, float y1, float domeH, float lit, int style = -1) {
  Wall W{r, 0, 1, cx, cz}; int n = max(6, (int)roundf(2 * PI * r / 4.4f)); float w = 2 * PI * r / n; if (style < 0) style = R0.f() < .40f ? 1 : 0; // 1 = lantern dome, 0 = flat battlement with a beacon
  float ytop = y1, hA = min(8.5f, (y1 - y0) * .5f); auto li = [&]() { return R0.f() < lit ? R0.r(.6f, 1.25f) : 0.f; };
  for (int i = 0; i < n; i++) { float u = (i + .5f) * w; if (style == 1 && r > 4.5f) bayArch(W, u, w, ytop - hA, hA, li(), .27f, 1.6f, 1.6f, 1.3f, false); else if (i % 2) baySlit(W, u, w, ytop - hA, hA, li()); else bayPlain(W, u, w, ytop - hA, hA); }
  int nl = max(1, (int)((ytop - hA - y0) / 7.5f)); float h = (ytop - hA - y0) / nl;
  for (int k = 0; k < nl; k++) for (int i = 0; i < n; i++) { float u = (i + .5f) * w; int q = (i * 2 + k) % 5; if (q == 0) baySlit(W, u, w, y0 + k * h, h, li()); else if (q == 3 && k % 2 && w > 3.f) bayRound(W, u, w, y0 + k * h, h, min(w, h) * .22f, li()); else bayPlain(W, u, w, y0 + k * h, h); }
  arcBox(cx, cz, r - .1f, r + .4f, ytop - hA - .45f, ytop - hA, 0, 2 * PI, PEARL, false); float o = .55f + r * .10f; corbels(cx, cz, r, o, ytop + .1f, 0, 2 * PI); arcBox(cx, cz, .2f, r + o, ytop - .1f, ytop + .1f, 0, 2 * PI, STONE, false, FLOOR); merlons(cx, cz, r + o, ytop + .1f, 0, 2 * PI, 1.25f, .9f);
  if (style == 1) dome(cx, cz, ytop + .3f, r * .84f, domeH * .95f, max(.9f, r * .26f), 30 + r * 7); else { arcBox(cx, cz, .1f, r * .30f, ytop, ytop + 1.6f, 0, 2 * PI, PEARL, false); lantern({cx, ytop + 1.6f, cz}, max(.8f, r * .21f), 34 + r * 6); }
}
static void parapet(float r, float y, float a, float b, float lampEvery) {
  if (lampEvery < 12) merlons(0, 0, r, y, a, b); else arcBox(0, 0, r - .1f, r + .6f, y, y + 1.15f, a, b, STONE);
  int nl = max(1, (int)((b - a) * r / (lampEvery * 1.5f))); for (int i = 0; i < nl; i++) { float t = mixf(a, b, (i + .5f) / nl); V p = {(r - .33f) * sinf(t), y + 2.75f, -(r - .33f) * cosf(t)}; vector<V> st = {p - V{0, .9f, 0}, p - V{0, .25f, 0}}; tube(IRON, st, .09f, 5, false, 0, .24f); lampBall(p, .30f, 9, .5f); }
}
static void vault(float a, float b, float r0, float r1, float y, float hv) { // copper barrel roof following the curve
  int n = max(2, (int)((b - a) * r1 / 2.f)), m = 12; float rm = (r0 + r1) / 2, hw = (r1 - r0) / 2; int base = S.v.size();
  for (int i = 0; i <= n; i++) for (int j = 0; j <= m; j++) { float t = mixf(a, b, i / (float)n), q = PI * j / m; float r = rm - hw * cosf(q), yy = y + hv * powf(sinf(q), .8f); V nn = norm(V{-cosf(q) / hw * sinf(t), sinf(q) / hv, cosf(q) / hw * cosf(t)}); S.vert({r * sinf(t), yy, -r * cosf(t)}, nn, t * rm / 2.4f, .35f, 0); }
  for (int i = 0; i < n; i++) for (int j = 0; j < m; j++) { int k = base + i * (m + 1) + j; S.tri(k, k + 1, k + m + 2, COPPER); S.tri(k, k + m + 2, k + m + 1, COPPER); }
  for (int e = 0; e < 2; e++) { float t = e ? b : a; V c = {rm * sinf(t), y + hv * .4f, -rm * cosf(t)}; V nn = V{cosf(t), 0, sinf(t)} * (e ? 1.f : -1.f); int ci = S.vert(c, nn, 0, 0, 1.1f); V prev{}, prevI{};
    for (int j = 0; j <= m; j++) { float q = PI * j / m; float r = rm - hw * cosf(q); V p = {r * sinf(t), y + hv * powf(sinf(q), .8f), -r * cosf(t)}; V pi = mix(c, p, .55f) + nn * .02f; if (j) { S.quad(STONE, prevI, pi, p, prev, c + nn * 9.f, 0, 0, 2, 2); int u = S.vert(prevI, nn, -cosf(PI * (j - 1) / m), sinf(PI * (j - 1) / m), 1.1f), w = S.vert(pi, nn, -cosf(q), sinf(q), 1.1f); S.tri(ci, u, w, WINDOW); } prev = p; prevI = pi; }
    L.push_back({c + nn, warm(.5f), 14, nn, false, 0}); }
}
static void block(float a, float b, float r0, float r1, float y0, float y1, int kind, bool exposed, int kIn) {
  float h = y1 - y0; Wall Wo{r1, a, 1, 0, 0}, Wi{r0, a, -1, 0, 0};
  int n = max(1, (int)roundf((b - a) * r1 / 6.4f)); float w = (b - a) * r1 / n;
  auto lit = [&]() { return R0.f() < .74f ? R0.r(.55f, 1.35f) : 0.f; };
  for (int i = 0; i < n; i++) { float u = (i + .5f) * w; int t = kind; if (t != 0 && (i + kind) % 4 == 0) t = 3; if (t == 1) { bayRound(Wo, u, w, y0, h * .5f, 1.75f, lit()); bayRound(Wo, u, w, y0 + h * .5f, h * .5f, 1.75f, lit()); } else if (t == 0) { bayPlain(Wo, u, w, y0, h * .22f); bayArch(Wo, u, w, y0 + h * .22f, h * .78f, lit(), .29f); } else if (t == 2) { bayRound(Wo, u, w, y0, h, 2.45f, lit()); } else { if (i % 3 == 1) { baySlit(Wo, u, w, y0, h * .5f, lit()); baySlit(Wo, u, w, y0 + h * .5f, h * .5f, lit()); } else if (i % 3 == 2) baySlit(Wo, u, w, y0 + 0, h, lit()); else bayPlain(Wo, u, w, y0, h); } if (t != 0 && R0.f() < .10f) banner(Wo, u, 2.9f, y1 - 2.6f, h * .72f); }
  for (int e = 0; e < 2; e++) { float t = e ? b - .9f / r1 : a + .9f / r1, d = .95f / r1; arcBox(0, 0, r1 - .5f, r1 + 1.5f, y0 - 1, y0 + h * .62f, t - d, t + d, STONE, true); arcBox(0, 0, r1 - .5f, r1 + .75f, y0 + h * .62f, y1 - 2.f, t - d, t + d, STONE, true); }
  n = max(1, (int)roundf((b - a) * r0 / 5.6f)); w = (b - a) * r0 / n;
  for (int i = 0; i < n; i++) { float u = (i + .5f) * w; float tc = a + u / r0; if (fabsf(tc) < 11 * D2R) { bayPlain(Wi, u, w, y0, h); continue; } if (kIn == 0) { bayPlain(Wi, u, w, y0, h * .18f); bayArch(Wi, u, w, y0 + h * .18f, h * .82f, R0.f() < .86f ? R0.r(.7f, 1.4f) : 0); } else { bayRound(Wi, u, w, y0, h * .5f, 1.6f, lit()); bayRound(Wi, u, w, y0 + h * .5f, h * .5f, 1.6f, lit()); } }
  // cheeks where a block sticks out from its neighbour, with a big round window
  for (int e = 0; e < 2; e++) { float t = e ? b : a; auto P = [&](float r, float y) { return V{r * sinf(t), y, -r * cosf(t)}; }; int nr = max(1, (int)((r1 - r0) / 7)); for (int i = 0; i < nr; i++) for (int j = 0; j < 3; j++) { float ra = mixf(r0, r1, i / (float)nr), rb = mixf(r0, r1, (i + 1) / (float)nr), ya = mixf(y0, y1, j / 3.f), yb = mixf(y0, y1, (j + 1) / 3.f); S.quad(STONE, P(ra, ya), P(rb, ya), P(rb, yb), P(ra, yb), V{ra * sinf(t + (e ? .4f : -.4f)), ya, -ra * cosf(t + (e ? .4f : -.4f))}, ra, ya, rb, yb); }
    V nn = V{cosf(t), 0, sinf(t)} * (e ? 1.f : -1.f), ax = {sinf(t), 0, -cosf(t)}; int nw = max(1, (int)((r1 - r0) / 13)); for (int q = 0; q < nw; q++) { V c = P(mixf(r0, r1, (q + .5f) / nw), y0 + h * .55f) + nn * .12f; float rr = 2.7f, li = R0.r(.7f, 1.3f); int ci = S.vert(c, nn, 0, 0, li); vector<V> ring; for (int j = 0; j < 20; j++) { float f0 = j * PI / 10, f1 = (j + 1) * PI / 10; V p0 = c + ax * (rr * cosf(f0)) + V{0, rr * sinf(f0), 0}, p1 = c + ax * (rr * cosf(f1)) + V{0, rr * sinf(f1), 0}; int u = S.vert(p0, nn, cosf(f0), sinf(f0), li), v = S.vert(p1, nn, cosf(f1), sinf(f1), li); S.tri(ci, u, v, WINDOW); ring.push_back(p0 + nn * .1f); } tube(PEARL, ring, .3f, 6, true, 1); L.push_back({c + nn * .6f, warm(R0.f()), 22 * li, nn, false, 0}); } }
  arcBox(0, 0, r0 - .7f, r1 + .2f, y1 - .75f, y1, a, b, STONE, true, FLOOR); corbels(0, 0, r1, .95f, y1, a, b);
  parapet(r1 + .95f, y1, a, b, 11); if (r0 > 10) parapet(r0 + .1f, y1, a, b, 13);
  if (exposed) { int ns = max(1, (int)roundf((r1 - r0 - 5) / 17)); for (int q = 0; q < ns; q++) { float ra = mixf(r0 + 3, r1 - 3.2f, q / (float)ns) + .6f, rb = mixf(r0 + 3, r1 - 3.2f, (q + 1) / (float)ns) - .6f, rm = (ra + rb) / 2, t = (a + b) / 2, span = (b - a) * rm; float pick = R0.f(); if (pick < .45f && span > 9) { float d = 2.2f / rm; arcBox(0, 0, ra, rb, y1, y1 + 4.5f, a + d, b - d, STONE, true); vault(a + d, b - d, ra - .4f, rb + .4f, y1 + 4.5f, 5.5f + R0.r(0, 2)); } else { float rr = min((rb - ra) * .42f, span * .30f); rr = clampf(rr, 2.8f, 7.f); tower(rm * sinf(t), -rm * cosf(t), rr, y1, y1 + 12 + R0.r(0, 11), rr * 1.2f, .85f); } } }
}
// natural cliff that the terraces grow out of
static float rockR(float th, float y, bool outer, float &ok) {
  float k = clampf((y - YB) / TH, 0, K - 1.f); float e = min(th - thS(k) + 7 * D2R, thE(k) + 7 * D2R - th) / (9 * D2R); ok = e; e = sqrtf(sat(e));
  float ro = Rout(k), ri = Rin(k), rm = (ro + ri) / 2; V q = {th * 5.2f + (outer ? 0 : 40.f), y * .045f, 3.3f};
  float n = ridge(q, 4) * 1.0f + (fbm(q * 3.7f, 3) - .5f) * .5f;
  if (outer) { float bias = mixf(4.5f, -13.f, sat((y - 4) / 105)); float r = ro + bias + (n - .45f) * 19; if (y < 8) r += (8 - y) * 1.6f; return mixf(rm, r, e); }
  float bias = mixf(4.5f, -11.f, sat((y - 3) / 45)); float r = ri - bias - (n - .5f) * 11; if (y < 6) r -= (6 - y) * 1.3f; return mixf(rm, r, e);
}
static void rock(bool outer) {
  int nt = outer ? 900 : 520, ny = outer ? 230 : 170; float y0 = -2, y1 = 188; int b = S.v.size(); vector<char> ok((nt + 1) * (ny + 1));
  auto P = [&](float th, float y, float &e) { float r = rockR(th, y, outer, e); float jy = (vn({th * 40, y * .3f, 9}) - .5f) * 1.2f; return V{r * sinf(th), y + jy * (y > 2), -r * cosf(th)}; };
  for (int i = 0; i <= ny; i++) for (int j = 0; j <= nt; j++) { float y = mixf(y0, y1, i / (float)ny), e, d; float kk = clampf((y - YB) / TH, 0, K - 1.f); float jt = j / (float)nt; float th = mixf(thS(kk) - 7 * D2R, thE(kk) + 7 * D2R, jt); V p = P(th, y, e); V dt = P(th + .004f, y, d) - P(th - .004f, y, d), dy = P(th, y + .5f, d) - P(th, y - .5f, d); V n = norm(cross(dt, dy)); V o = V{sinf(th), .1f, -cosf(th)} * (outer ? 1.f : -1.f); if (dot(n, o) < 0) n = n * -1.f; ok[i * (nt + 1) + j] = 1; S.vert(p, n, 0, 0, 0); }
  for (int i = 0; i < ny; i++) for (int j = 0; j < nt; j++) { int k = i * (nt + 1) + j; if (!(ok[k] && ok[k + 1] && ok[k + nt + 1] && ok[k + nt + 2])) continue; k += b; S.tri(k, k + 1, k + nt + 2, ROCK); S.tri(k, k + nt + 2, k + nt + 1, ROCK); }
}
static float terrainH0(float x, float z) {
  float dx = x, dz = z - 200, r = sqrtf(dx * dx + dz * dz), th = atan2f(dx, -dz);
  float shore = 600 + 70 * (fbm({sinf(th) * 2.2f + 7, cosf(th) * 2.2f + 7, 1}, 3) - .5f) * 2; float d = r - shore; if (d < 0) return -3 + d * .05f;
  float rim = 330 * (0.72f + .7f * fbm({sinf(th) * 1.7f + 3, cosf(th) * 1.7f + 9, 4}, 2)); rim *= 1 - .42f * expf(-powf((th + .40f) / .26f, 2.f)); // dip in the rim where the moon hangs
  float s = sat(d / 620); float n = ridge({x * .0042f, 2, z * .0042f}, 6); float h = rim * (powf(s, 1.25f) * 1.05f) * (.55f + .8f * n) + d * .03f;
  h *= 1 - .35f * sstep(700, 1500, d); return h - 1 + min(d * .12f, 3.f);
}
static float terrainH(float x, float z) { float th = atan2f(x, -(z - 200)); float wt = sstep(.02f, .62f, th) * (1 - sstep(2.3f, 2.7f, th)); float h = terrainH0(x, z); return h > 0 ? h * wt - 9 * (1 - wt) : h - 5; }
static void terrain() {
  int nt = 1500, nr = 150; int b = S.v.size(); auto H = [&](float r, float t) { float x = r * sinf(t), z = 200 - r * cosf(t); return V{x, terrainH(x, z), z}; };
  for (int i = 0; i <= nr; i++) for (int j = 0; j <= nt; j++) { float s = i / (float)nr, r = 520 + 1500 * powf(s, 1.5f), t = j * 2 * PI / nt; V p = H(r, t); float e = 1.5f + r * .0015f; V n = norm(V{terrainH(p.x - e, p.z) - terrainH(p.x + e, p.z), 2 * e, terrainH(p.x, p.z - e) - terrainH(p.x, p.z + e)}); S.vert(p, n, 0, 0, 0); }
  // walk by angular strips so the chunks stay compact
  for (int j = 0; j < nt; j += 6) for (int i = 0; i < nr; i++) for (int q = j; q < min(nt, j + 6); q++) { int k = b + i * (nt + 1) + q; S.tri(k, k + 1, k + nt + 2, TERRAIN); S.tri(k, k + nt + 2, k + nt + 1, TERRAIN); }
  Rng g(5); for (int i = 0; i < 26000; i++) { float t = g.r(.05f, 1.6f), r = 545 + 520 * powf(g.f(), 1.5f), x = r * sinf(t), z = 200 - r * cosf(t), y = terrainH(x, z); if (y < 1.5f) continue; if (vn({x * .018f, 8, z * .018f}) < .26f) continue; float h = g.r(9, 21);
    for (int c = 0; c < 3; c++) { float y0 = y + h * (.1f + .27f * c), rr = h * (.24f - .06f * c), y1 = y0 + h * .42f; int ap = S.vert({x, y1, z}, {0, 1, 0}, 0, 1, 0), first = S.v.size(); for (int q = 0; q <= 7; q++) { float a = q * 2 * PI / 7 + i; S.vert({x + rr * cosf(a), y0, z + rr * sinf(a)}, norm({cosf(a), .5f, sinf(a)}), 0, 0, 0); } for (int q = 0; q < 7; q++) S.tri(ap, first + q, first + q + 1, TREE); } }
}
static float camX(float z);
static V trackP(float s); static float trackLen; static vector<V> trackPts; // rail line // defined with the camera path
static void pads() { // giant lily pads, some with a glowing bud
  Rng g(21); float cell = 7.0f;
  for (float z = 120; z < 700; z += cell) for (float x = -330; x < 330; x += cell) {
    float px = x + g.r(-.40f, .40f) * cell, pz = z + g.r(-.40f, .40f) * cell; float cr = sqrtf(px * px + pz * pz), f0 = g.f(), rad = g.r(.7f, 3.3f); if (cr < 165) continue; float lane = fabsf(px - camX(pz)); if (lane < 3.2f) continue; float cl = vn({px * .030f + 3, 1, pz * .030f}); float dens = .04f + .80f * sstep(.44f, .72f, cl) * sstep(4, 26, lane) + .10f * sstep(16, 5, lane); if (f0 > dens) continue; rad = min(rad, (lane - 2.2f) * .8f); if (rad < .5f) continue;
    float dt = 1e9; for (auto &q : trackPts) dt = min(dt, hypotf(q.x - px, q.z - pz)); if (dt < rad + 3.2f) continue;
    float rot = g.r(0, 6.28f), y = g.r(.035f, .07f), sd = g.f(); const int n = 26; int c = S.vert({px, y, pz}, {0, 1, 0}, 0, 0, sd); int pI = -1, pM = -1, pO = -1; for (int i = 0; i <= n; i++) { float a = rot + .16f + (2 * PI - .32f) * i / n; V d = {cosf(a), 0, sinf(a)}; float wv = 1 + .03f * sinf(a * 5 + sd * 9); V m = V{px, y + .015f, pz} + d * (rad * .93f * wv), o = V{px, y + .06f + .045f * rad, pz} + d * (rad * wv); int im = S.vert(m, {0, 1, 0}, .93f, a * 7, sd), io = S.vert(o, norm(V{-d.x, .6f, -d.z}), 1.f, a * 7, sd); if (i) { S.tri(c, pM, im, ICE); S.tri(pM, pO, io, ICE); S.tri(pM, io, im, ICE); } pM = im; pO = io; (void)pI; }
    if (g.f() < .20f && rad > .9f) { V b = {px + rad * .25f, y + .30f, pz}; sphere(S, LAMP, b, .11f, 9, 7, .75f, {1, 1.3f, 1}); L.push_back({b, {1.f, .45f, .30f}, 2.2f, {0, 1, 0}, true, .3f}); for (int k = 0; k < 7; k++) { float a = k * 2 * PI / 7; V d = {cosf(a), 0, sinf(a)}, s = {-d.z, 0, d.x}; V p0 = b - V{0, .18f, 0}, p1 = b + d * .22f + s * .10f, p2 = b + d * .36f + V{0, .20f, 0}, p3 = b + d * .22f - s * .10f; S.quad(PEARL, p0, p1, p2, p3, b + V{0, 1, 0}); } } }
}
// ---- the railway: low rails over the lake, curving into the gatehouse
static vector<float> trackS; static const float DK = 40; static const V GATE = {-62, DK, 100};
static void initTrack() { V c[] = {{21, DK, 900}, {21, DK, 760}, {21, DK, 600}, {21, DK, 450}, {18, DK, 330}, {4, DK, 255}, {-24, DK, 195}, {-50, DK, 146}, {-62, DK, 100}, {-62, DK, 60}, {-62, DK, 30}, {-62, DK, 0}}; int n = 12; for (int i = 1; i + 2 < n; i++) for (int k = 0; k < 60; k++) { float t = k / 60.f, t2 = t * t, t3 = t2 * t; V p = c[i - 1] * (-.5f * t + t2 - .5f * t3) + c[i] * (1 - 2.5f * t2 + 1.5f * t3) + c[i + 1] * (.5f * t + 2 * t2 - 1.5f * t3) + c[i + 2] * (-.5f * t2 + .5f * t3); trackPts.push_back(p); } trackS.push_back(0); for (size_t i = 1; i < trackPts.size(); i++) trackS.push_back(trackS.back() + len(trackPts[i] - trackPts[i - 1])); trackLen = trackS.back(); }
static V trackP(float s) { s = clampf(s, 0, trackLen - .01f); int i = upper_bound(trackS.begin(), trackS.end(), s) - trackS.begin(); i = max(1, min((int)trackS.size() - 1, i)); float f = (s - trackS[i - 1]) / (trackS[i] - trackS[i - 1]); return mix(trackPts[i - 1], trackPts[i], f); }
static void railway() {
  vector<V> ra, rb; V pp{}, ps{}; for (float s = 0; s < trackLen - 1; s += 2.f) { V p = trackP(s), t = norm(trackP(s + .5f) - trackP(max(0.f, s - .5f))), sd = norm(cross(t, {0, 1, 0})); ra.push_back(p + sd * .85f + V{0, .12f, 0}); rb.push_back(p - sd * .85f + V{0, .12f, 0});
    if (s > 0) { S.quad(STONE, pp - ps * 1.7f, pp + ps * 1.7f, p + sd * 1.7f, p - sd * 1.7f, p + V{0, 9, 0}, 0, s, 3.4f, s + 2); for (int e = -1; e <= 1; e += 2) S.quad(STONE, pp + ps * (1.7f * e), p + sd * (1.7f * e), p + sd * (1.6f * e) - V{0, .62f, 0}, pp + ps * (1.6f * e) - V{0, .62f, 0}, p + sd * (20.f * e), s, 0, s + 2, .62f); S.quad(STONE, pp - ps * 1.6f - V{0, .62f, 0}, pp + ps * 1.6f - V{0, .62f, 0}, p + sd * 1.6f - V{0, .62f, 0}, p - sd * 1.6f - V{0, .62f, 0}, p - V{0, 9, 0}); } pp = p; ps = sd; }
  tube(BRASS, ra, .075f, 5, false); tube(BRASS, rb, .075f, 5, false);
  for (float s = 0; s < trackLen - 1; s += 1.1f) { V p = trackP(s), t = norm(trackP(s + .5f) - trackP(max(0.f, s - .5f))), sd = norm(cross(t, {0, 1, 0})); V a = p - sd * 1.25f - t * .16f + V{0, .07f, 0}, b = p + sd * 1.25f - t * .16f + V{0, .07f, 0}; S.quad(WOOD, a, b, b + t * .32f, a + t * .32f, p + V{0, 9, 0}); }
  for (float s = 4; s < trackLen - 12; s += 11) { V p = trackP(s); vector<V> c = {{p.x, -1.2f, p.z}, {p.x, .35f, p.z}}; tube(PEARL, c, .95f, 12, false, 1, .72f); vector<V> d = {{p.x, .35f, p.z}, {p.x, p.y - .9f, p.z}, {p.x, p.y - .55f, p.z}}; tube(STONE, d, .60f, 12, false, 0, 1.35f); }
  for (float s = 15; s < trackLen - 14; s += 33) for (int e = -1; e <= 1; e += 2) { V p = trackP(s), t = norm(trackP(s + .5f) - trackP(s - .5f)), sd = norm(cross(t, {0, 1, 0})) * (float)e; V b = p + sd * 1.62f; vector<V> c = {b, b + V{0, 1.25f, 0}}; tube(IRON, c, .06f, 6, false); lampBall(b + V{0, 1.42f, 0}, .17f, 5, .6f); }
}
static bool GATEDYN = false; // the gate shot swings its own doors open
static float doorTop(float x) { static float h[24]; static bool ok = false; const float cx = -.045f, W2 = 1.005f; if (!ok) { ok = true; const Mod &m = MD[M_DOOR]; for (float &q : h) q = 0; for (int i = 0; i < m.nv; i++) { float a = fabsf(m.v[i].p[0] - cx) / W2; int b = min(23, (int)(a * 24)); h[b] = max(h[b], (m.v[i].p[1] + .03f) * (7.15f / 2.97f)); } for (int i = 1; i < 23; i++) if (h[i] <= 0) h[i] = h[i - 1]; } float f = clampf(fabsf(x) / 3.05f * 24 - .5f, 0, 22.99f); int i = f; return mixf(h[i], h[i + 1], f - i); }
static float gateTop(float x) { static float sh = 1e9f; auto arc = [](float q) { return doorTop(2.85f) + (doorTop(.7f) - doorTop(2.85f)) * sqrtf(max(0.f, 1 - q * q / (3.06f * 3.06f))); }; if (sh > 1e8f) { sh = 0; for (float q = 0; q < 3.f; q += .1f) sh = min(sh, doorTop(q) - arc(q)); } return arc(x) + sh; }
static void castleDoors(Mesh &S, float an) { const float xc = -62, y0 = 39.7f; { const Mod &m = MD[M_DOOR]; for (int e = -1; e <= 1; e += 2) { V h = {xc + e * 3.05f, y0, 79.5f}, ax = {-e * cosf(an), 0, sinf(an)}, on = {e * sinf(an), 0, cosf(an)}; const float cx = -.045f, W2 = 1.005f, SX = 3.05f / W2, SY = 7.15f / 2.97f; vector<int> mp(m.nv, -1); for (int i = 0; i < m.nt; i++) { const MI &t = m.t[i]; float mx = (m.v[t.a].p[0] + m.v[t.b].p[0] + m.v[t.c].p[0]) / 3 - cx; if ((mx > 0) != (e > 0)) continue; int q[3], k = 0; for (int v : {t.a, t.b, t.c}) { if (mp[v] < 0) { const MV &a = m.v[v]; float s = W2 - fabsf(a.p[0] - cx); V p = h + ax * (s * SX) + V{0, (a.p[1] + .03f) * SY, 0} + on * (a.p[2] * 2.0f); V n = norm(ax * (-e * a.n[0] * (a.p[0] - cx > 0 ? 1.f : 1.f) / SX) + V{0, a.n[1] / SY, 0} + on * (a.n[2] / 2.0f)); mp[v] = S.vert(p, n, a.u, a.v, 0); } q[k++] = mp[v]; } S.tri(q[0], q[1], q[2], MODELM + t.m); } } } }
static void curtain() { // battlemented wall rising straight from the lake, and the train's gatehouse
  auto seg = [&](float a, float b) { a *= D2R; b *= D2R; const float r = 147; Wall W{r, a, 1, 0, 0}; int n = roundf((b - a) * r / 6.5f); float w = (b - a) * r / n; for (int i = 0; i < n; i++) { float u = (i + .5f) * w; bayPlain(W, u, w, -1.5f, 6.5f); if (i % 2) baySlit(W, u, w, 5, 8, R0.f() < .7f ? R0.r(.6f, 1.1f) : 0); else bayPlain(W, u, w, 5, 8); if (i % 5 == 2) banner(W, u, 2.8f, 11.4f, 6.4f); if (i % 4 == 0) { float t = a + i * w / r, d = 1.1f / r; arcBox(0, 0, r - .5f, r + 1.9f, -1.5f, 7.5f, t - d, t + d, STONE, true); } }
    arcBox(0, 0, r - 5, r + .1f, -1.5f, 13, a, b, STONE, true, FLOOR); corbels(0, 0, r, .95f, 13, a, b); parapet(r + .95f, 13, a, b, 11); };
  seg(-146, -84); seg(96, 157); for (float a : {-128.f, -106.f, -84.f, 96.f, 116.f, 137.f, 157.f}) { float t = a * D2R; tower(148 * sinf(t), -148 * cosf(t), 6.4f + 1.2f * h1((uint32_t)(a + 300)), -1.5f, 21 + 6 * h1((uint32_t)(a + 500)), 8.5f, .85f, a == 157 || a == -106 ? 1 : 0); }
  V tn = norm(trackP(trackLen - 48) - GATE); tn.y = 0; tn = norm(tn); float th = atan2f(tn.x, -tn.z); const float R = 500; V c = GATE - tn * R; Wall W{R, th, 1, c.x, c.z}; V sd = norm(cross(tn, {0, 1, 0}));
  bayPlain(W, 0, 19, -1.5f, 6.0f); bayArch(W, 0, 19, 4.5f, 17.5f, 1.15f, .245f, 13, 0, 5.2f, false); for (int e = -1; e <= 1; e += 2) { baySlit(W, e * 5.f, 5, 22, 6.5f, 1); banner(W, e * 7.1f, 2.7f, 19.5f, 10.5f); } bayRound(W, 0, 5, 22, 6.5f, 1.75f, 1.3f);
  float hw = 9.5f / R; arcBox(c.x, c.z, R - 14, R + .02f, 22, 28.5f, th - hw, th + hw, STONE, true, FLOOR); for (int e = -1; e <= 1; e += 2) arcBox(c.x, c.z, R - 14, R - .1f, -1.5f, 22, th + e * hw - .0028f, th + e * hw + .0028f, STONE, true); corbels(c.x, c.z, R, .95f, 28.5f, th - hw, th + hw); merlons(c.x, c.z, R + .95f, 28.5f, th - hw, th + hw);
  for (int i = -4; i <= 4; i++) { vector<V> p = {W.P(i * 1.02f, 14.0f, -1.3f), W.P(i * 1.02f, 20, -1.3f)}; tube(IRON, p, .13f, 5, false); } for (int j = 0; j < 4; j++) { vector<V> p = {W.P(-4.6f, 14.7f + j * 1.1f, -1.25f), W.P(4.6f, 14.7f + j * 1.1f, -1.25f)}; tube(IRON, p, .11f, 5, false); }
  for (int e = -1; e <= 1; e += 2) { V p = GATE + sd * (14.2f * e) - tn * 3.f; tower(p.x, p.z, 7.2f, -1.5f, 37, 9.5f, .9f, 1); lampBall(W.P(e * 5.6f, 15.2f, 1.2f), .55f, 34, 1.0f); vector<V> q = {W.P(e * 5.6f, 13.6f, 0), W.P(e * 5.6f, 14.5f, 1.2f)}; tube(IRON, q, .12f, 5, false, 0, .3f); }
  L.push_back({GATE + tn * -4.f + V{0, 8, 0}, warm(.4f), 120, tn, false, 0});
}
static vector<V> buoyP;
static void buoys() { // lantern markers either side of the channel
  Rng g(9); for (int i = 0; i < 17; i++) for (int s = -1; s <= 1; s += 2) { float z = 628 - i * 27 + (s > 0 ? 9 : 0); if (z < 150) continue; float x = camX(z) + s * (7.2f + g.r(0, 2.0f) + i * .30f); float tilt = g.r(-.07f, .07f);
    vector<V> col; for (int j = 0; j <= 10; j++) { float t = j / 10.f; col.push_back({x + tilt * t * 2.4f, -.3f + 2.3f * t, z}); } tube(BRASS, col, .07f, 7, false, 0, .045f);
    // coral-stone float with a rope collar
    int b = S.v.size(); for (int a = 0; a <= 6; a++) for (int q = 0; q <= 18; q++) { float t = a / 6.f, r = .62f * powf(1 - t * t * .92f, .6f), f = q * PI / 9; V n = norm({cosf(f), .3f + t, sinf(f)}); S.vert({x + r * cosf(f), -.12f + .62f * t, z + r * sinf(f)}, n, f, t * 2, 0); } for (int a = 0; a < 6; a++) for (int q = 0; q < 18; q++) { int k = b + a * 19 + q; S.tri(k, k + 1, k + 20, STONE); S.tri(k, k + 20, k + 19, STONE); }
    vector<V> rg; for (int q = 0; q < 20; q++) { float f = q * PI / 10; rg.push_back({x + .63f * cosf(f), .06f, z + .63f * sinf(f)}); } tube(PEARL, rg, .07f, 6, true, 1);
    V c = {x + tilt * 2.6f, 2.28f, z}; sphere(S, LAMP, c, .21f, 14, 10, 1.5f, {1, 1.2f, 1}); L.push_back({c, warm(.4f), 9, {0, 1, 0}, true, .7f}); buoyP.push_back(c);
    for (int q = 0; q < 6; q++) { float a = q * PI / 3; vector<V> r; for (int j = 0; j <= 8; j++) { float f = j * PI / 8; r.push_back(c + V{sinf(f) * cosf(a) * .26f, -cosf(f) * .31f, sinf(f) * sinf(a) * .26f}); } tube(BRASS, r, .014f, 4, false); }
    vector<V> cap = {c + V{0, .27f, 0}, c + V{0, .52f, 0}}; tube(BRASS, cap, .1f, 8, false, 0, .01f); }
}
static void bridge() { // rope-stone bridge crossing in front of the falls
  V A = {-50, 61, 4}, B = {52, 63, 12}; vector<V> path; const int N = 90; for (int i = 0; i <= N; i++) { float t = i / (float)N; path.push_back(mix(A, B, t) + V{0, 9 * sinf(PI * t), 16 * sinf(PI * t)}); }
  V ax = norm(B - A), sd = norm(cross(ax, {0, 1, 0}));
  for (int s = 0; s < 3; s++) { vector<V> h; for (int i = 0; i <= N * 3; i++) { float t = i / (float)(N * 3); V p = mix(A, B, t) + V{0, 9 * sinf(PI * t), 16 * sinf(PI * t)}; float a = t * 26 + s * 2.0944f; float r = 1.25f + 1.6f * powf(fabsf(2 * t - 1), 3.f); h.push_back(p + V{0, -1.9f, 0} + sd * (r * cosf(a)) + V{0, r * .8f * sinf(a), 0}); } tube(STONE, h, 1.05f, 9, false, 0); }
  for (int i = 0; i < N; i++) { V a = path[i], b = path[i + 1]; S.quad(FLOOR, a - sd * 2.4f, b - sd * 2.4f, b + sd * 2.4f, a + sd * 2.4f, a + V{0, 30, 0}); for (int e = -1; e <= 1; e += 2) S.quad(PEARL, a + sd * (2.4f * e), b + sd * (2.4f * e), b + sd * (2.4f * e) - V{0, .7f, 0}, a + sd * (2.4f * e) - V{0, .7f, 0}, a + sd * (30.f * e)); }
  for (int e = -1; e <= 1; e += 2) { vector<V> rail; for (int i = 0; i <= N; i++) rail.push_back(path[i] + sd * (2.25f * e) + V{0, 1.25f + .12f * sinf(i * 1.3f), 0}); tube(PEARL, rail, .17f, 6, false, 1); for (int i = 1; i < N; i += 2) { vector<V> p = {path[i] + sd * (2.25f * e), path[i] + sd * (2.25f * e) + V{.15f, .6f, 0}, path[i + (i % 4 == 1 ? 1 : -1)] + sd * (2.25f * e) + V{0, 1.25f, 0}}; tube(STONE, p, .1f, 5, false); } for (int i = 5; i < N; i += 8) lampBall(path[i] + sd * (2.25f * e) + V{0, 2.05f, 0}, .3f, 9, .6f); }
}
static const float FALLY = 132, FALLR = 53;
static Mesh FM;
static void falls() {
  swap(S, FM); for (int s = 0; s < 3; s++) { int nu = 26, nv = 60, b = S.v.size(); for (int i = 0; i <= nv; i++) for (int j = 0; j <= nu; j++) { float t = i / (float)nv, u = j / (float)nu * 2 - 1; float y = FALLY * (1 - t) - 1 * t, w = 7.5f + 4.5f * t - s * .9f, z = -FALLR + 3.5f + 10 * sqrtf(t) + s * 1.7f + 2.2f * (1 - u * u); S.vert({u * w, y, z}, norm({u * .5f, .1f, 1}), u, t, (float)s); } for (int i = 0; i < nv; i++) for (int j = 0; j < nu; j++) { int k = b + i * (nu + 1) + j; S.tri(k, k + 1, k + nu + 2, FALL); S.tri(k, k + nu + 2, k + nu + 1, FALL); } } swap(S, FM);
  // carved shell mouth the water pours from
  for (int i = 0; i < 9; i++) { vector<V> p; float a = PI * (i + .5f) / 9; for (int j = 0; j <= 10; j++) { float t = j / 10.f; p.push_back({cosf(a) * (2 + 11 * t), FALLY - 1 + sinf(a) * (2 + 10 * t), -FALLR + 1.5f + 4.f * t * t}); } tube(PEARL, p, .9f, 7, false, 2, 1.7f); }
  arcBox(0, 0, FALLR - 7, FALLR + 2, FALLY - 2.5f, FALLY - .8f, -13 * D2R, 13 * D2R, PEARL, true, FLOOR); for (int s = -1; s <= 1; s += 2) lampBall({s * 10.5f, FALLY + 1.5f, -FALLR + 7}, .8f, 60, 1.4f);
}
static int academyEnd = 0;
// ------------------------------------------------------------------ straight-walled medieval blocks
static float LITF = .40f;
static void box(V a, V b, int m, int mt = -1, bool bottom = false) { if (mt < 0) mt = m; const float g = 5; int nx = max(1, (int)ceilf((b.x - a.x) / g)), ny = max(1, (int)ceilf((b.y - a.y) / g)), nz = max(1, (int)ceilf((b.z - a.z) / g));
  for (int s = 0; s < 2; s++) { float z = s ? b.z : a.z, x = s ? b.x : a.x; float e = s ? 60.f : -60.f;
    for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) { float x0 = mixf(a.x, b.x, i / (float)nx), x1 = mixf(a.x, b.x, (i + 1) / (float)nx), y0 = mixf(a.y, b.y, j / (float)ny), y1 = mixf(a.y, b.y, (j + 1) / (float)ny); S.quad(m, {x0, y0, z}, {x1, y0, z}, {x1, y1, z}, {x0, y1, z}, {x0, y0, z + e}, x0, y0, x1, y1); }
    for (int i = 0; i < nz; i++) for (int j = 0; j < ny; j++) { float z0 = mixf(a.z, b.z, i / (float)nz), z1 = mixf(a.z, b.z, (i + 1) / (float)nz), y0 = mixf(a.y, b.y, j / (float)ny), y1 = mixf(a.y, b.y, (j + 1) / (float)ny); S.quad(m, {x, y0, z0}, {x, y0, z1}, {x, y1, z1}, {x, y1, z0}, {x + e, y0, z0}, z0, y0, z1, y1); } }
  for (int i = 0; i < nx; i++) for (int j = 0; j < nz; j++) { float x0 = mixf(a.x, b.x, i / (float)nx), x1 = mixf(a.x, b.x, (i + 1) / (float)nx), z0 = mixf(a.z, b.z, j / (float)nz), z1 = mixf(a.z, b.z, (j + 1) / (float)nz); S.quad(mt, {x0, b.y, z0}, {x1, b.y, z0}, {x1, b.y, z1}, {x0, b.y, z1}, {x0, b.y + 60, z0}, x0, z0, x1, z1); if (bottom) S.quad(m, {x0, a.y, z0}, {x1, a.y, z0}, {x1, a.y, z1}, {x0, a.y, z1}, {x0, a.y - 60, z0}, x0, z0, x1, z1); } }
static void battlement(float x0, float x1, float z0, float z1, float y, float out = .9f) { // corbels, wall-walk, parapet and square merlons on all four sides
  float X0 = x0 - out, X1 = x1 + out, Z0 = z0 - out, Z1 = z1 + out; box({X0, y - .7f, Z0}, {X1, y, Z1}, STONE, FLOOR, true);
  auto run = [&](bool alongX, float a, float b, float f, float s) { int n = max(1, (int)roundf((b - a) / 2.1f)); float st = (b - a) / n; for (int i = 0; i < n; i++) { float c = a + (i + .5f) * st; for (int q = 0; q < 2; q++) { float d = q ? out * .5f : out * .92f, yt = y - .7f - q * .75f, yb = yt - .75f; float e0 = f, e1 = f + s * d; if (e0 > e1) swap(e0, e1); if (alongX) box({c - .36f, yb, e0}, {c + .36f, yt, e1}, STONE, -1, true); else box({e0, yb, c - .36f}, {e1, yt, c + .36f}, STONE, -1, true); } } };
  run(true, x0, x1, z1, 1); run(true, x0, x1, z0, -1); run(false, z0, z1, x0, -1); run(false, z0, z1, x1, 1);
  const float th = .8f; box({X0, y, Z1 - th}, {X1, y + 1.05f, Z1}, STONE); box({X0, y, Z0}, {X1, y + 1.05f, Z0 + th}, STONE); box({X0, y, Z0}, {X0 + th, y + 1.05f, Z1}, STONE); box({X1 - th, y, Z0}, {X1, y + 1.05f, Z1}, STONE);
  auto mer = [&](bool alongX, float a, float b, float lo, float hi) { int n = max(2, (int)roundf((b - a) / 2.7f)); float st = (b - a - 1.6f) / (n - 1 > 0 ? n - 1 : 1); for (int i = 0; i < n; i++) { float c = a + .8f + i * st; if (alongX) box({c - .8f, y + 1.05f, lo}, {c + .8f, y + 2.35f, hi}, STONE); else box({lo, y + 1.05f, c - .8f}, {hi, y + 2.35f, c + .8f}, STONE); } };
  mer(true, X0, X1, Z1 - th, Z1); mer(true, X0, X1, Z0, Z0 + th); mer(false, Z0, Z1, X0, X0 + th); mer(false, Z0, Z1, X1 - th, X1); }
static float li2(float f = -1) { return R0.f() < (f < 0 ? LITF : f) ? R0.r(.45f, 1.0f) : 0.f; }
// rows: s = arrow slits, a = tall arched windows, r = round windows, c = open arcade, p = blank stone
static void facade(const Wall &W, float len_, float y0, float y1, const char *rows, float bay = 6.2f) { int nr = strlen(rows); float h = (y1 - y0) / nr; int n = max(1, (int)roundf(len_ / bay)); float w = len_ / n;
  for (int j = 0; j < nr; j++) for (int i = 0; i < n; i++) { float u = (i + .5f) * w, y = y0 + j * h; char k = rows[j]; if (k == 's') { if ((i + j) % 2) baySlit(W, u, w, y, h, li2()); else bayPlain(W, u, w, y, h); } else if (k == 'a') { bayArch(W, u, w, y, h, li2(), min(.21f, 1.35f / w), .85f, h * .24f, h * .13f, false); } else if (k == 'r') { if (i % 2) bayPlain(W, u, w, y, h); else bayRound(W, u, w, y, h, min(1.55f, h * .26f), li2()); } else if (k == 'c') bayArch(W, u, w, y, h, li2(LITF * 1.3f), .30f, 2.4f, 1.1f, h * .13f, false); else bayPlain(W, u, w, y, h); } }
static void fourWalls(float x0, float x1, float z0, float z1, float y0, float y1, const char *front, const char *side, float bay = 6.2f) { Wall F{1, 0, 1, 0, 0}; F.flat = true; Wall A = F, B = F, C = F; F.o = {x0, 0, z1}; F.ax = {1, 0, 0}; F.nn = {0, 0, 1}; A.o = {x0, 0, z0}; A.ax = {0, 0, 1}; A.nn = {-1, 0, 0}; B.o = {x1, 0, z0}; B.ax = {0, 0, 1}; B.nn = {1, 0, 0}; C.o = {x0, 0, z0}; C.ax = {1, 0, 0}; C.nn = {0, 0, -1}; facade(F, x1 - x0, y0, y1, front, bay); facade(A, z1 - z0, y0, y1, side, bay); facade(B, z1 - z0, y0, y1, side, bay); facade(C, x1 - x0, y0, y1, "p", 12); }
static void pilasters(float x0, float x1, float z0, float z1, float y0, float y1, float step, float w = 2.2f, float d = 1.5f) { // buttresses that step back as they climb
  float ym = mixf(y0, y1, .58f), yt = y1 - 3.2f; int n = max(1, (int)roundf((x1 - x0) / step)); for (int i = 0; i <= n; i++) { float x = mixf(x0 + w * .5f, x1 - w * .5f, i / (float)n); box({x - w / 2, y0 - 1, z1 - .2f}, {x + w / 2, ym, z1 + d}, STONE); box({x - w / 2, ym, z1 - .2f}, {x + w / 2, yt, z1 + d * .55f}, STONE); } n = max(1, (int)roundf((z1 - z0) / step)); for (int i = 0; i <= n; i++) { float z = mixf(z0 + w * .5f, z1 - w * .5f, i / (float)n); for (int s = 0; s < 2; s++) { float X = s ? x1 : x0, e = s ? 1 : -1; auto bx = [&](float dd, float a, float b) { float p = X - .2f * e, q = X + dd * e; box({min(p, q), a, z - w / 2}, {max(p, q), b, z + w / 2}, STONE); }; bx(d, y0 - 1, ym); bx(d * .55f, ym, yt); } } }
static void sqTower(float cx, float cz, float hw, float hd, float y0, float y1, const char *rows, bool but = true) { fourWalls(cx - hw, cx + hw, cz - hd, cz + hd, y0, y1, rows, rows, 5.2f); if (but && hw > 5) pilasters(cx - hw, cx + hw, cz - hd, cz + hd, y0, y1, 2 * hw, 1.8f, 1.1f); battlement(cx - hw, cx + hw, cz - hd, cz + hd, y1); }
static void squareDome(float cx, float cz, float hw, float y, float H) { // four-sided copper dome for the square observatory
  const int n = 14, nv = 14; for (int s = 0; s < 4; s++) { V a = s == 0 ? V{0, 0, 1} : s == 1 ? V{1, 0, 0} : s == 2 ? V{0, 0, -1} : V{-1, 0, 0}, t = {a.z, 0, -a.x}; auto P = [&](float u, float v) { float r = hw * powf(cosf(v * PI * .5f), .8f); return V{cx, y + H * powf(sinf(v * PI * .5f), .95f), cz} + a * r + t * (u * r); }; int b = S.v.size(); for (int i = 0; i <= nv; i++) for (int j = 0; j <= n; j++) { float v = i / (float)nv * .985f, u = j / (float)n * 2 - 1; V p = P(u, v), dv = P(u, min(.99f, v + .02f)) - P(u, max(0.f, v - .02f)); V nn = norm(cross(t, dv)); if (dot(nn, a + V{0, .3f, 0}) < 0) nn = nn * -1.f; S.vert(p, nn, (u + 1) * 3, v, 0); } for (int i = 0; i < nv; i++) for (int j = 0; j < n; j++) { int k = b + i * (n + 1) + j; S.tri(k, k + 1, k + n + 2, COPPER); S.tri(k, k + n + 2, k + n + 1, COPPER); } vector<V> rib; for (int i = 0; i <= 14; i++) rib.push_back(P(1, i / 14.f * .985f)); tube(BRASS, rib, .28f, 6, false); }
  box({cx - 1.7f, y + H - .5f, cz - 1.7f}, {cx + 1.7f, y + H + 3.2f, cz + 1.7f}, PEARL); box({cx - 2.1f, y + H + 3.2f, cz - 2.1f}, {cx + 2.1f, y + H + 3.7f, cz + 2.1f}, BRASS, -1, true); }
static void barrelRoof(float x0, float x1, float z0, float z1, float y, float H) { // long copper roof of the feast hall
  int n = max(2, (int)((x1 - x0) / 2.4f)), m = 14; float zc = (z0 + z1) / 2, hw = (z1 - z0) / 2; int b = S.v.size(); for (int i = 0; i <= n; i++) for (int j = 0; j <= m; j++) { float q = PI * j / m; S.vert({mixf(x0, x1, i / (float)n), y + H * powf(sinf(q), .85f), zc - hw * cosf(q)}, norm({0, sinf(q) / H, -cosf(q) / hw}), i * .5f, .35f, 0); } for (int i = 0; i < n; i++) for (int j = 0; j < m; j++) { int k = b + i * (m + 1) + j; S.tri(k, k + 1, k + m + 2, COPPER); S.tri(k, k + m + 2, k + m + 1, COPPER); }
  for (int e = 0; e < 2; e++) { float x = e ? x1 : x0; V nn = {e ? 1.f : -1.f, 0, 0}; int c = S.vert({x, y + H * .3f, zc}, nn, 0, H * .3f, 0); int pv = -1; for (int j = 0; j <= m; j++) { float q = PI * j / m; int v = S.vert({x, y + H * powf(sinf(q), .85f), zc - hw * cosf(q)}, nn, -hw * cosf(q), H * sinf(q), 0); if (j) S.tri(c, pv, v, STONE); pv = v; } } }
static void torch(V p, float I = 11) { vector<V> st = {p - V{0, 1.1f, 0}, p - V{0, .2f, 0}}; tube(IRON, st, .10f, 5, false, 0, .26f); lampBall(p, .26f, I, .4f); }
struct LampBody { V p; }; static vector<LampBody> LBODY;
static void flameBall(V c, float s, float I, float halo) { sphere(S, LAMP, c, .050f * s, 10, 8, 2.4f, {1, 1.9f, 1}); L.push_back({c, warm(.4f), I, {0, 1, 0}, true, halo}); }
static void wallLamp(V b, V n, float sc, float I) { V X = norm(cross(V{0, 1, 0}, n)), q; addModel(S, M_LAMP2, b, X, {0, 1, 0}, n, sc, LAMP2_street_lamp_02_glass, LAMP2_street_lamp_02_bulb, &q, 1); flameBall(q, sc, I, .4f); }
static void postLamp(V b, V f, float sc, float I, float halo) { V X = norm(cross(V{0, 1, 0}, f)), q; addModel(S, M_LAMP1, b, X, {0, 1, 0}, f, sc, LAMP1_street_lamp_01_glass, LAMP1_street_lamp_01_bulb, &q, 1); flameBall(q, sc, I, halo); }
static float inletD(float x, float z) { return max(max(-7 - x, x - 31), -34 - z); } // <0 inside the sea inlet
static float islandH(float x, float z) { float ex = fabsf(x) / 131.f, ez = fabsf(z - 6) / 104.f; float s = powf(powf(ex, 7.f) + powf(ez, 7.f), 1 / 7.f); float n = ridge({x * .035f, 5, z * .035f}, 4), n2 = fbm({x * .16f, 9, z * .16f}, 3); float d = (1 - s) * 112 + (n - .5f) * 15 + (n2 - .5f) * 4; float h = 7.5f * (1 - expf(-max(d, 0.f) / 4.2f)) + (d < 0 ? d * .7f : 0) - .8f + 2.0f * (n - .45f) * sat(d / 6); float q = inletD(x, z) + (n2 - .5f) * 3; if (q < 5) h = min(h, -3 + max(0.f, q) * 2.2f); return h; }
static void island() { const float st = .95f; int nx = 300, nz = 250; int b = S.v.size(); auto P = [&](int i, int j) { float x = -142 + i * st, z = -112 + j * st; return V{x, islandH(x, z), z}; }; for (int j = 0; j <= nz; j++) for (int i = 0; i <= nx; i++) { V p = P(i, j); float e = .8f; V n = norm(V{islandH(p.x - e, p.z) - islandH(p.x + e, p.z), 2 * e, islandH(p.x, p.z - e) - islandH(p.x, p.z + e)}); S.vert(p, n); } for (int j = 0; j < nz; j++) for (int i = 0; i < nx; i++) { int k = b + j * (nx + 1) + i; if (max(max(S.v[k].p.y, S.v[k + 1].p.y), max(S.v[k + nx + 1].p.y, S.v[k + nx + 2].p.y)) < -1.5f) continue; S.tri(k, k + 1, k + nx + 2, ROCK); S.tri(k, k + nx + 2, k + nx + 1, ROCK); } }
static void causeway() { // the railway runs on a low, solid medieval sea wall
  V pp{}, ps{}; vector<V> ra, rb; bool first = true; for (float s = 0; s < trackLen - 1; s += 2.f) { V p = trackP(s), t = norm(trackP(s + .5f) - trackP(max(0.f, s - .5f))), sd = norm(cross(t, {0, 1, 0})); ra.push_back(p + sd * .85f + V{0, .10f, 0}); rb.push_back(p - sd * .85f + V{0, .10f, 0}); if (!first) { auto q = [&](V o, V sv, float w, float dy) { V r = o + sv * w; r.y += dy; return r; }; S.quad(FLOOR, q(pp, ps, -2.3f, 0), q(pp, ps, 2.3f, 0), q(p, sd, 2.3f, 0), q(p, sd, -2.3f, 0), p + V{0, 9, 0});
      for (int e = -1; e <= 1; e += 2) { V o = p + sd * (30.f * e); S.quad(STONE, q(pp, ps, 2.3f * e, 0), q(p, sd, 2.3f * e, 0), q(p, sd, 2.3f * e, .42f), q(pp, ps, 2.3f * e, .42f), p + V{0, .2f, 0}, s, 0, s + 2, .42f); S.quad(STONE, q(pp, ps, 2.3f * e, .42f), q(p, sd, 2.3f * e, .42f), q(p, sd, 2.75f * e, .42f), q(pp, ps, 2.75f * e, .42f), p + V{0, 40, 0}, s, 0, s + 2, .5f); S.quad(STONE, q(pp, ps, 2.75f * e, .42f), q(p, sd, 2.75f * e, .42f), q(p, sd, 3.05f * e, -p.y * .5f), q(pp, ps, 3.05f * e, -pp.y * .5f), o, s, 1.9f, s + 2, 0); S.quad(STONE, q(pp, ps, 3.05f * e, -pp.y * .5f), q(p, sd, 3.05f * e, -p.y * .5f), q(p, sd, 3.5f * e, -p.y - 1.2f), q(pp, ps, 3.5f * e, -pp.y - 1.2f), o, s, 0, s + 2, -2.2f); } } pp = p; ps = sd; first = false; }
  tube(BRASS, ra, .07f, 5, false); tube(BRASS, rb, .07f, 5, false); for (float s = 0; s < trackLen - 1; s += 1.1f) { V p = trackP(s), t = norm(trackP(s + .5f) - trackP(max(0.f, s - .5f))), sd = norm(cross(t, {0, 1, 0})); V a = p - sd * 1.25f - t * .16f + V{0, .05f, 0}, b = p + sd * 1.25f - t * .16f + V{0, .05f, 0}; S.quad(WOOD, a, b, b + t * .32f, a + t * .32f, p + V{0, 9, 0}); }
  for (float s = 5; s < trackLen - 40; s += 10.5f) { V p = trackP(s), t = norm(trackP(s + .5f) - trackP(max(0.f, s - .5f))), sd = norm(cross(t, {0, 1, 0})); for (int e = -1; e <= 1; e += 2) { V c = p + sd * (3.1f * e); auto C = [&](float a, float b, float y) { V r = c + t * a + sd * (b * e); r.y = y; return r; }; float yt = p.y + .15f; V eye = p + sd * (30.f * e); S.quad(STONE, C(-1.1f, 1.5f, -1.2f), C(1.1f, 1.5f, -1.2f), C(1.1f, 1.0f, yt - 1), C(-1.1f, 1.0f, yt - 1), eye, 0, 0, 2.2f, 3); S.quad(STONE, C(-1.1f, 1.0f, yt - 1), C(1.1f, 1.0f, yt - 1), C(1.1f, -.4f, yt), C(-1.1f, -.4f, yt), eye + V{0, 40, 0}, 0, 0, 2.2f, 1.4f); for (int q = -1; q <= 1; q += 2) S.quad(STONE, C(1.1f * q, 1.5f, -1.2f), C(1.1f * q, -.6f, -1.2f), C(1.1f * q, -.4f, yt), C(1.1f * q, 1.0f, yt - 1), c + t * (30.f * q), 0, 0, 2, 3); } } }
static void obox(V p, V t, V sd, float a, float b, float y0, float y1, int m, int mt = -1) { if (mt < 0) mt = m; auto C = [&](float x, float z, float y) { V q = p + t * x + sd * z; q.y = y; return q; }; int ny = max(1, (int)ceilf((y1 - y0) / 5)); for (int j = 0; j < ny; j++) { float ya = mixf(y0, y1, j / (float)ny), yb = mixf(y0, y1, (j + 1) / (float)ny); for (int e = -1; e <= 1; e += 2) { S.quad(m, C(-a, b * e, ya), C(a, b * e, ya), C(a, b * e, yb), C(-a, b * e, yb), p + sd * (90.f * e), 0, ya, 2 * a, yb); S.quad(m, C(a * e, -b, ya), C(a * e, b, ya), C(a * e, b, yb), C(a * e, -b, yb), p + t * (90.f * e), 0, ya, 2 * b, yb); } } S.quad(mt, C(-a, -b, y1), C(a, -b, y1), C(a, b, y1), C(-a, b, y1), {p.x, y1 + 90, p.z}, 0, 0, 2 * a, 2 * b); S.quad(m, C(-a, -b, y0), C(a, -b, y0), C(a, b, y0), C(-a, b, y0), {p.x, y0 - 90, p.z}, 0, 0, 2 * a, 2 * b); }
static vector<Lamp> DL; static const float PSP = 48; static vector<float> pierS;
static void bridgeTall() { // square battlemented towers standing in the sea, strung with stone rope
  auto fr = [&](float s, V &p, V &t, V &sd) { p = trackP(s); t = norm(trackP(s + .6f) - trackP(max(0.f, s - .6f))); sd = norm(cross(t, {0, 1, 0})); }; float sEnd = 0; for (float s = 0; s < trackLen; s += .5f) if (trackP(s).z < 99) { sEnd = s; break; }
  for (float s = sEnd - 158; s > 6; s -= PSP) pierS.push_back(s); for (float s : {sEnd - 22, sEnd - 54, sEnd - 88, sEnd - 122}) { V p, t, sd; fr(s, p, t, sd); obox(p, t, sd, 4.6f, 5.6f, -4, 9, STONE); obox(p, t, sd, 4.9f, 5.9f, 9, 9.7f, STONE); obox(p, t, sd, 3.6f, 4.6f, 9.7f, DK - 7.4f, STONE); obox(p, t, sd, 5.0f, 4.5f, DK - 7.4f, DK - 5.6f, STONE); obox(p, t, sd, 7.0f, 4.4f, DK - 5.6f, DK - 3.8f, STONE); obox(p, t, sd, 9.6f, 4.3f, DK - 3.8f, DK - 1.9f, STONE); }
  for (float s : pierS) { V p, t, sd; fr(s, p, t, sd); obox(p, t, sd, 5.6f, 7.0f, -4, 9, STONE); obox(p, t, sd, 5.9f, 7.3f, 9, 9.8f, STONE); obox(p, t, sd, 4.8f, 6.2f, 9.8f, 23, STONE); obox(p, t, sd, 5.1f, 6.5f, 23, 23.8f, STONE); obox(p, t, sd, 4.1f, 5.5f, 23.8f, DK - 6.2f, STONE); obox(p, t, sd, 5.2f, 5.5f, DK - 6.2f, DK - 4.8f, STONE); obox(p, t, sd, 6.8f, 5.5f, DK - 4.8f, DK - 3.4f, STONE); obox(p, t, sd, 9.0f, 5.5f, DK - 3.4f, DK - 1.9f, STONE);
    for (int e = -1; e <= 1; e += 2) { for (int q = -1; q <= 1; q += 2) { V b = p + sd * (6.0f * e) + t * (3.2f * q); obox(b, t, sd, .9f, 1.5f, -4, 20, STONE); } V c = p + sd * (5.5f * e); obox(c, t, sd, 1.75f, 1.75f, DK - 7.5f, DK + 9.5f, STONE); obox(c, t, sd, 2.15f, 2.15f, DK + 9.5f, DK + 10.2f, PEARL, FLOOR); for (int q = 0; q < 8; q++) { float a[8] = {-1, 0, 1, 1, 1, 0, -1, -1}, d[8] = {-1, -1, -1, 0, 1, 1, 1, 0}; obox(c + t * (a[q] * 1.78f) + sd * (d[q] * 1.78f), t, sd, .37f, .37f, DK + 10.2f, DK + 11.6f, STONE); }
      for (int f = 0; f < 3; f++) { V nn = f == 0 ? sd * (float)e : f == 1 ? t : t * -1.f, ax = f == 0 ? t : sd; V m = c + nn * 1.78f; float yc = DK + 6.6f; V o = {m.x, yc, m.z}; int ci = S.vert(o, nn, 0, 0, .75f); int pv = -1; for (int k = 0; k <= 12; k++) { float g = k * PI / 6; int v = S.vert(o + ax * (.30f * cosf(g)) + V{0, .85f * sinf(g), 0}, nn, cosf(g), sinf(g), .75f); if (k) S.tri(ci, pv, v, WINDOW); pv = v; } L.push_back({o + nn * .5f, warm(.4f), 3.2f, nn, false, 0}); } }
    obox(p, t, sd, .8f, 4.2f, DK + 7.0f, DK + 8.4f, STONE); }
  V pp{}, ps{}; bool first = true; vector<V> ra, rb; for (float s = 0; s < sEnd + 7; s += 2.f) { V p, t, sd; fr(s, p, t, sd); ra.push_back(p + sd * .85f + V{0, .10f, 0}); rb.push_back(p - sd * .85f + V{0, .10f, 0}); auto q = [&](V o, V sv, float w, float dy) { V r = o + sv * w; r.y += dy; return r; }; if (!first) { S.quad(FLOOR, q(pp, ps, -3.9f, 0), q(pp, ps, 3.9f, 0), q(p, sd, 3.9f, 0), q(p, sd, -3.9f, 0), p + V{0, 90, 0}, 0, s, 7.8f, s + 2); S.quad(STONE, q(pp, ps, -4.0f, -1.9f), q(pp, ps, 4.0f, -1.9f), q(p, sd, 4.0f, -1.9f), q(p, sd, -4.0f, -1.9f), p - V{0, 90, 0}, 0, s, 8, s + 2); for (int e = -1; e <= 1; e += 2) { V o = p + sd * (60.f * e); S.quad(STONE, q(pp, ps, 4.0f * e, -1.9f), q(p, sd, 4.0f * e, -1.9f), q(p, sd, 4.0f * e, .38f), q(pp, ps, 4.0f * e, .38f), o, s, 0, s + 2, 2.75f); S.quad(PEARL, q(pp, ps, 4.25f * e, -.45f), q(p, sd, 4.25f * e, -.45f), q(p, sd, 4.25f * e, .05f), q(pp, ps, 4.25f * e, .05f), o, s, 0, s + 2, .5f); S.quad(STONE, q(pp, ps, 3.4f * e, 0), q(p, sd, 3.4f * e, 0), q(p, sd, 3.4f * e, .38f), q(pp, ps, 3.4f * e, .38f), p + V{0, .4f, 0}, s, 0, s + 2, .85f); S.quad(STONE, q(pp, ps, 3.4f * e, .38f), q(p, sd, 3.4f * e, .38f), q(p, sd, 4.0f * e, .38f), q(pp, ps, 4.0f * e, .38f), p + V{0, 90, 0}, s, 0, s + 2, .6f);  } } pp = p; ps = sd; first = false; }
  float sIn = sEnd; while (sIn < trackLen - 1 && trackP(sIn).z > 80.2f) sIn += .25f; for (float s = floorf((sEnd + 7) / 2) * 2 + 2; s < sIn; s += 2.f) { V p, t, sd; fr(s, p, t, sd); ra.push_back(p + sd * .85f + V{0, .10f, 0}); rb.push_back(p - sd * .85f + V{0, .10f, 0}); } // the rails run on through the arch
  for (auto *rl : {&ra, &rb}) for (size_t i = 0; i + 1 < rl->size(); i++) { V a = (*rl)[i], b = (*rl)[i + 1], d = norm(b - a), q = norm(cross(d, {0, 1, 0})); const float pr[8][2] = {{-.075f, -.10f}, {-.075f, -.075f}, {-.014f, -.055f}, {-.014f, .035f}, {-.036f, .050f}, {-.036f, .078f}, {-.026f, .088f}, {0, .090f}}; for (int e = -1; e <= 1; e += 2) for (int k = 0; k < 7; k++) { V p0 = q * (pr[k][0] * e) + V{0, pr[k][1], 0}, p1 = q * (pr[k + 1][0] * e) + V{0, pr[k + 1][1], 0}; S.quad(k >= 5 ? STEEL : IRON, a + p0, b + p0, b + p1, a + p1, a + q * (-e * 9.f) + V{0, k >= 5 ? 9.f : .3f, 0}); } }
  for (float s = 0; s < sIn - .3f; s += .78f) { V p, t, sd; fr(s, p, t, sd); float j = h1((uint32_t)(s * 100)); obox(p + sd * ((j - .5f) * .12f), t, sd, .13f, 1.32f, DK - .02f, DK + .055f + .01f * j, WOOD); for (int e = -1; e <= 1; e += 2) obox(p + sd * (.85f * e), t, sd, .11f, .15f, DK + .05f, DK + .085f, IRON); }
  // lanterns along the near rail
  int lk = 0; for (float s = sEnd - 2; s > 8; s -= 11, lk++) { int e = (lk & 1) ? -1 : 1; if (e < 0 && s < sEnd - 230) continue; V p, t, sd; fr(s, p, t, sd); V b = p + sd * (3.7f * e); obox({b.x, 0, b.z}, t, sd, .26f, .26f, DK + .3f, DK + .52f, STONE); postLamp({b.x, DK + .50f, b.z}, t, .74f, 9, .1f); V c = L.back().p; DL.push_back({c, warm(.4f), 17, {0, 1, 0}, true, 0}); }
  for (size_t i = 0; i + 1 < pierS.size(); i++) for (int e = -1; e <= 1; e += 2) { auto cab = [&](float u) { V p, t, sd; fr(mixf(pierS[i], pierS[i + 1], u), p, t, sd); V q = p + sd * (5.0f * e); float k = 2 * u - 1; q.y = DK + 6.4f + 2.2f * k * k; return q; }; const int N = 72; for (int st = 0; st < 3; st++) { vector<V> h; for (int k = 0; k <= N; k++) { float u = k / (float)N, a = u * 30 + st * 2.0944f; V c = cab(u); V t = norm(cab(min(1.f, u + .01f)) - cab(max(0.f, u - .01f))), sd = norm(cross(t, {0, 1, 0})), up = cross(sd, t); h.push_back(c + sd * (.20f * cosf(a)) + up * (.20f * sinf(a))); } tube(PEARL, h, .21f, 6, false, 0); } for (int k = 1; k < 8; k++) { V c = cab(k / 8.f); vector<V> h = {c, {c.x, DK + .8f, c.z}}; tube(PEARL, h, .10f, 5, false, 1); } }
}
static void fallsNew() { // drops from the back wall straight into the sea inlet
  swap(S, FM); for (int s = 0; s < 3; s++) { int nu = 26, nv = 60, b = S.v.size(); for (int i = 0; i <= nv; i++) for (int j = 0; j <= nu; j++) { float t = i / (float)nv, u = j / (float)nu * 2 - 1; float y = 88 * (1 - t) - 1 * t, w = 5.8f + 3.2f * t - s * .7f, z = -33.f + 9 * sqrtf(t) + s * 1.4f + 1.8f * (1 - u * u); S.vert({12 + u * w, y, z}, norm({u * .5f, .1f, 1}), u, t, (float)s); } for (int i = 0; i < nv; i++) for (int j = 0; j < nu; j++) { int k = b + i * (nu + 1) + j; S.tri(k, k + 1, k + nu + 2, FALL); S.tri(k, k + nu + 2, k + nu + 1, FALL); } } swap(S, FM);
  box({3.5f, 85.2f, -36}, {20.5f, 86.8f, -31.4f}, PEARL, -1, true); box({2.2f, 85, -36}, {5.2f, 98, -31.2f}, STONE); box({18.8f, 85, -36}, {21.8f, 98, -31.2f}, STONE); box({2.2f, 98, -36}, {21.8f, 101, -30.8f}, PEARL, -1, true); }
static void buildWorld() {
  initTrack(); island();
  // ---- curtain wall on the rock, with square towers
  auto wallF = [&](float x0, float x1) { box({x0, 0, 82}, {x1, 19, 87.4f}, STONE, FLOOR); Wall F{1, 0, 1, 0, 0}; F.flat = true; F.o = {x0, 0, 87.5f}; F.ax = {1, 0, 0}; F.nn = {0, 0, 1}; facade(F, x1 - x0, 2, 19, "ps", 6.f); battlement(x0, x1, 82, 87.5f, 19); pilasters(x0, x1, 82, 87.5f, 1, 19, 15, 2.4f, 1.7f); };
  wallF(-112, -84); wallF(-40, -20); wallF(44, 74); wallF(84, 112);
  for (int s = 0; s < 2; s++) { float X = s ? 112 : -117; box({X, 0, -70}, {X + 5, 19, 84}, STONE, FLOOR); battlement(X, X + 5, -70, 84, 19); }
  struct T { float x, z, h, y; const char *r; }; for (T t : {T{-115, 84, 7.5f, 36, "pssa"}, T{115, 84, 7.5f, 33, "pssa"}, T{79, 85, 6.2f, 29, "pss"}, T{-14, 84, 6.8f, 41, "psssa"}, T{38, 84, 6.8f, 41, "psssa"}, T{-115, 5, 6.5f, 31, "pss"}, T{115, 5, 6.5f, 31, "pss"}}) sqTower(t.x, t.z, t.h, t.h, 0, t.y, t.r);
  // ---- gatehouse for the railway
  { Wall F{1, 0, 1, 0, 0}; F.flat = true; F.o = {-71.5f, 0, 95}; F.ax = {1, 0, 0}; F.nn = {0, 0, 1}; facade(F, 19, -1, 39.7f, "ppsps", 4.75f); bayArch(F, 9.5f, 19, 39.7f, 17.3f, 0, .245f, 15, 0, 5.4f, false);
    { vector<Tri> keep; for (auto &q : S.t) { V p = S.v[q.a].p; if ((q.mat == LOGGIA || q.mat == FLOOR) && p.x > -67.5f && p.x < -56.5f && p.z > 78 && p.z < 95.4f && p.y > 39.6f && p.y < 58) continue; keep.push_back(q); } S.t.swap(keep); // a real stone passage behind the arch
      const float hw = 4.655f, y0 = 39.7f, ys = 46.95f, xc = -62; vector<V> pr; vector<float> al; auto add = [&](float x, float y) { V p = {x, y, 0}; al.push_back(pr.empty() ? 0 : al.back() + len(p - pr.back())); pr.push_back(p); }; for (int i = 0; i <= 8; i++) add(xc - hw, mixf(y0, ys, i / 8.f)); for (int i = 1; i < 16; i++) { float f = PI - i * PI / 16; add(xc + hw * cosf(f), ys + hw * sinf(f)); } for (int i = 0; i <= 8; i++) add(xc + hw, mixf(ys, y0, i / 8.f)); for (float z = 79; z < 95; z += 1) for (size_t i = 0; i + 1 < pr.size(); i++) S.quad(STONE, {pr[i].x, pr[i].y, z}, {pr[i].x, pr[i].y, z + 1}, {pr[i + 1].x, pr[i + 1].y, z + 1}, {pr[i + 1].x, pr[i + 1].y, z}, {xc, 45, z}, z, al[i], z + 1, al[i + 1]);
      for (float z = 79; z < 95.5f; z += 1) for (int k = 0; k < 8; k++) { float x = xc - 4.7f + k * 1.175f; S.quad(FLOOR, {x, y0 + .31f, z}, {x + 1.175f, y0 + .31f, z}, {x + 1.175f, y0 + .31f, z + 1}, {x, y0 + .31f, z + 1}, {x, 60, z}, x, z, x + 1.175f, z + 1); } for (float z : {93.6f, 89.8f, 86.0f, 82.2f}) { vector<V> rb; for (auto &p : pr) rb.push_back({xc + (p.x - xc) * .965f, p.y > ys ? ys + (p.y - ys) * .965f : p.y, z}); tube(STONE, rb, .30f, 8, false, 0); }
      for (size_t i = 0; i + 1 < pr.size(); i++) { V c = {xc, 46.6f, 79.2f}, a = {pr[i].x, pr[i].y, 79.2f}, b = {pr[i + 1].x, pr[i + 1].y, 79.2f}; V ma = mix(c, a, .66f), mb = mix(c, b, .66f); S.quad(STONE, ma, mb, b, a, {xc, 45, 90}); int q = S.v.size() - 4; for (int k = 0; k < 4; k++) { S.v[q + k].u = S.v[q + k].p.x; S.v[q + k].v = S.v[q + k].p.y; } }
      for (size_t i = 0; i + 1 < pr.size(); i++) { V c = {xc, 45.0f, 79.06f}; auto K = [&](const V &q) { V r = mix(V{xc, 46.6f, 79.06f}, V{q.x, q.y, 79.06f}, .72f); return r; }; S.quad(WOOD, c, c + V{0, .01f, 0}, K(pr[i + 1]), K(pr[i]), {xc, 45, 90}, 0, 0, 1.3f, 3.f); } S.quad(IRON, {xc - 3.4f, y0, 79.06f}, {xc + 3.4f, y0, 79.06f}, {xc + 3.4f, 43, 79.06f}, {xc - 3.4f, 43, 79.06f}, {xc, 45, 90}); S.quad(IRON, {xc - 4.9f, y0 - .2f, 78.98f}, {xc + 4.9f, y0 - .2f, 78.98f}, {xc + 4.9f, 52, 78.98f}, {xc - 4.9f, 52, 78.98f}, {xc, 45, 90}); if (GATEDYN) for (int i = 0; i < 48; i++) { float a = -3.02f + 6.04f * i / 48, b = a + 6.04f / 48; S.quad(LOGGIA, {xc + a, y0 + .30f, 79.10f}, {xc + b, y0 + .30f, 79.10f}, {xc + b, y0 + gateTop(b) - .10f, 79.10f}, {xc + a, y0 + gateTop(a) - .10f, 79.10f}, {xc, 43, 95}, 0, 0, 1, 1, .0713f); } else S.quad(LOGGIA, {xc - 1.25f, y0, 79.10f}, {xc + 1.25f, y0, 79.10f}, {xc + 1.25f, 46.2f, 79.10f}, {xc - 1.25f, 46.2f, 79.10f}, {xc, 45, 90}, .45f, -.2f, .75f, .9f, .0713f); // light spilling from the hall beyond
      for (int e = -1; e <= 1; e += 2) { S.quad(STONE, {xc + e * 3.02f, y0, 79.22f}, {xc + e * 4.75f, y0, 79.22f}, {xc + e * 4.75f, 42.2f, 79.22f}, {xc + e * 3.02f, 42.2f, 79.22f}, {xc, 43, 95}, 0, 0, 1.7f, 2.5f); }
      if (!GATEDYN) castleDoors(S, .62f);
      for (float z : {91.7f, 87.9f, 84.1f}) for (int e = -1; e <= 1; e += 2) wallLamp({xc + e * 4.62f, 43.3f, z}, {(float)-e, 0, 0}, 1.05f, 1.7f); L.push_back({{xc, 42.5f, 80.9f}, warm(.3f), 5, {0, 0, 1}, false, 0}); } facade(F, 19, 57, 69, "aa", 4.75f); box({-71.5f, 57, 78}, {-52.5f, 69, 94.9f}, STONE, FLOOR); box({-71.5f, 0, 78}, {-52.5f, 39.6f, 94.8f}, STONE, FLOOR); battlement(-71.5f, -52.5f, 78, 95, 69); for (int k = -4; k <= 4; k++) box({-62 + k * 1.0f - .09f, 50.2f, 93.4f}, {-62 + k * 1.0f + .09f, 54.6f, 93.6f}, IRON); for (int k = 0; k < 3; k++) box({-66.6f, 50.8f + k * 1.15f, 93.3f}, {-57.4f, 51.0f + k * 1.15f, 93.7f}, IRON); for (int e = -1; e <= 1; e += 2) { banner(F, 9.5f + e * 7.3f, 2.6f, 56.0f, 11); wallLamp({-62 + e * 5.5f, 46.9f, 95.02f}, {0, 0, 1}, 1.75f, 7.5f); }
    sqTower(-78, 87, 7.2f, 9.5f, 0, 80, "ppspsaa"); sqTower(-46, 87, 7.2f, 9.5f, 0, 80, "ppspsaa"); L.push_back({{-62, 47, 88}, warm(.4f), 20, {0, 0, 1}, false, 0}); }
  // ---- left ward: halls stepping up in straight blocks
  fourWalls(-104, -12, -60, 58, 5, 34, "psar", "psar"); pilasters(-104, -12, -60, 58, 6, 34, 18.4f); battlement(-104, -12, -60, 58, 34);
  fourWalls(-98, -16, -60, 38, 34, 57, "aa", "sa"); pilasters(-98, -16, -60, 38, 34, 57, 16.4f, 2.0f, 1.3f); battlement(-98, -16, -60, 38, 57);
  fourWalls(-90, -40, -8, 28, 57, 67, "a", "s"); barrelRoof(-90.6f, -39.4f, -8.7f, 28.7f, 67, 9.5f);
  sqTower(-80, -38, 17, 18, 57, 106, "saaps"); for (int e = 0; e < 4; e++) { float x = -80 + (e & 1 ? 15.5f : -15.5f), z = -38 + (e & 2 ? 16.5f : -16.5f); sqTower(x, z, 3.4f, 3.4f, 100, 115, "s", false); }
  sqTower(-24, 28, 7.5f, 7.5f, 34, 86, "ssaap"); sqTower(-36, -44, 8.5f, 8.5f, 57, 95, "sap"); sqTower(-97, 51, 6.f, 6.f, 34, 52, "ss");
  // ---- right ward and the great square keep
  fourWalls(34, 107, -60, 62, 5, 40, "psarc", "psasa"); pilasters(34, 107, -60, 62, 6, 40, 18.2f); battlement(34, 107, -60, 62, 40);
  fourWalls(38, 103, -60, 42, 40, 72, "aas", "ssa"); pilasters(38, 103, -60, 42, 40, 72, 16.2f, 2.0f, 1.4f); battlement(38, 103, -60, 42, 72);
  fourWalls(43, 99, -57, -2, 72, 134, "saasap", "saassp"); pilasters(43, 99, -57, -2, 72, 134, 14, 2.6f, 1.9f); battlement(43, 99, -57, -2, 134, 1.3f);
  for (int e = 0; e < 4; e++) { float x = e & 1 ? 97.5f : 44.5f, z = e & 2 ? -3.5f : -55.5f; sqTower(x, z, 5.2f, 5.2f, 118, 150, "psa", false); for (int q = 1; q <= 4; q++) { float hh = 5.2f - q * 1.05f, sx = e & 1 ? -1.f : 1.f, sz = e & 2 ? -1.f : 1.f; box({x + sx * (5.2f - hh) - hh, 118 - q * 1.9f, z + sz * (5.2f - hh) - hh}, {x + sx * (5.2f - hh) + hh, 118 - (q - 1) * 1.9f, z + sz * (5.2f - hh) + hh}, STONE, -1, true); } }

  sqTower(41, 54, 6.5f, 6.5f, 40, 78, "ssaa"); sqTower(100, 35, 6.f, 6.f, 72, 97, "sa"); sqTower(97, 56, 5.5f, 5.5f, 40, 60, "ss");
  // ---- back range joining the two wards behind the falls
  fourWalls(-18, 46, -62, -36, 0, 108, "pppssaapp", "ppssaasap"); battlement(-18, 46, -62, -36, 108); sqTower(-12, -40, 7, 7, 60, 124, "pssaa"); sqTower(33, -40, 6, 6, 60, 118, "pssa");
  { V A = {-17, 45, 34}, B = {41, 45, 34}; const int N = 60; vector<V> path; for (int i = 0; i <= N; i++) { float t = i / (float)N; path.push_back(mix(A, B, t) + V{0, 5 * sinf(PI * t), 0}); } for (int s = 0; s < 3; s++) { vector<V> h; for (int i = 0; i <= N * 3; i++) { float t = i / (float)(N * 3); V p = mix(A, B, t) + V{0, 5 * sinf(PI * t), 0}; float a = t * 15 + s * 2.0944f; h.push_back(p + V{0, -1.8f + 1.0f * sinf(a), 1.25f * cosf(a)}); } tube(STONE, h, 1.0f, 9, false, 0); } for (int i = 0; i < N; i++) { V a = path[i], b = path[i + 1]; box({a.x, min(a.y, b.y) - .5f, 31.6f}, {b.x, max(a.y, b.y), 36.4f}, STONE, FLOOR, true); for (int e = 0; e < 2; e++) { float z = e ? 35.9f : 31.6f; box({a.x, a.y, z}, {b.x, a.y + (i % 3 == 0 ? 2.0f : 1.05f), z + .5f}, STONE); } } }
  fallsNew();
  for (V p : {V{-14, 43.8f, 91.5f}, V{38, 43.8f, 91.5f}, V{-24, 88.8f, 36.2f}, V{41, 80.8f, 61.2f}}) postLamp(p - V{0, 1.6f, 0}, {0, 0, 1}, 1.f, 14, .4f);
  academyEnd = S.t.size(); bridgeTall(); for (size_t i = academyEnd; i < S.t.size(); i++) if (S.t[i].mat == STONE) for (int k : {S.t[i].a, S.t[i].b, S.t[i].c}) S.v[k].aux = 7; terrain();
}
