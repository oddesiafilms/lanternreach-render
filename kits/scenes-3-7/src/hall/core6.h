// Lanternreach renderer: maths, noise, mesh, rasteriser
#pragma once
#include <cmath>
#include <vector>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <string>
using namespace std;
const float PI = 3.14159265f;
struct V { float x, y, z; };
static inline V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static inline V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static inline V operator*(V a, float s) { return {a.x * s, a.y * s, a.z * s}; }
static inline V operator*(V a, V b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
static inline V &operator+=(V &a, V b) { a = a + b; return a; }
static inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static inline float len(V a) { return sqrtf(dot(a, a)); }
static inline V norm(V a) { float l = len(a); return l > 1e-12f ? a * (1.f / l) : V{0, 1, 0}; }
static inline float clampf(float x, float a, float b) { return x < a ? a : (x > b ? b : x); }
static inline float sat(float x) { return clampf(x, 0, 1); }
static inline float mixf(float a, float b, float t) { return a + (b - a) * t; }
static inline V mix(V a, V b, float t) { return a + (b - a) * t; }
static inline float sstep(float a, float b, float x) { float t = sat((x - a) / (b - a)); return t * t * (3 - 2 * t); }
static inline float smoother(float t) { t = sat(t); return t * t * t * (t * (t * 6 - 15) + 10); }
static inline uint32_t hashu(uint32_t x) { x ^= x >> 16; x *= 0x7feb352dU; x ^= x >> 15; x *= 0x846ca68bU; x ^= x >> 16; return x; }
static inline float h1(uint32_t a) { return (hashu(a) >> 8) * (1.f / 16777216.f); }
static inline float h2(int a, int b) { return h1((uint32_t)a * 73856093u ^ (uint32_t)b * 19349663u); }
static inline float h3(int a, int b, int c) { return h1((uint32_t)a * 73856093u ^ (uint32_t)b * 19349663u ^ (uint32_t)c * 83492791u); }

struct Rng { uint32_t s; Rng(uint32_t x) : s(x * 2654435761u + 12345u) {} float f() { s = s * 1664525u + 1013904223u; return (hashu(s) >> 8) * (1.f / 16777216.f); } float r(float a, float b) { return a + (b - a) * f(); } };

// value noise from a tiling lattice
static float NT[64 * 64 * 64];
static void initNoise() { for (int i = 0; i < 64 * 64 * 64; i++) NT[i] = h1(i * 7 + 3); }
static inline float vn(V p) {
  float fx = floorf(p.x), fy = floorf(p.y), fz = floorf(p.z);
  int x = (int)fx, y = (int)fy, z = (int)fz;
  float u = p.x - fx, v = p.y - fy, w = p.z - fz;
  u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); w = w * w * (3 - 2 * w);
  int x0 = x & 63, x1 = (x + 1) & 63, y0 = (y & 63) << 6, y1 = ((y + 1) & 63) << 6, z0 = (z & 63) << 12, z1 = ((z + 1) & 63) << 12;
  float a = NT[x0 | y0 | z0] + (NT[x1 | y0 | z0] - NT[x0 | y0 | z0]) * u;
  float b = NT[x0 | y1 | z0] + (NT[x1 | y1 | z0] - NT[x0 | y1 | z0]) * u;
  float c = NT[x0 | y0 | z1] + (NT[x1 | y0 | z1] - NT[x0 | y0 | z1]) * u;
  float d = NT[x0 | y1 | z1] + (NT[x1 | y1 | z1] - NT[x0 | y1 | z1]) * u;
  a += (b - a) * v; c += (d - c) * v;
  return a + (c - a) * w;
}
static inline float fbm(V p, int o) { float s = 0, a = .5f, n = 0; for (int i = 0; i < o; i++) { s += a * vn(p); n += a; a *= .5f; p = V{p.x * 2.03f + 11.3f, p.y * 2.03f + 5.7f, p.z * 2.03f + 3.1f}; } return s / n; }
static inline float ridge(V p, int o) { float s = 0, a = .5f, n = 0; for (int i = 0; i < o; i++) { float v = 1 - fabsf(2 * vn(p) - 1); s += a * v * v; n += a; a *= .5f; p = V{p.x * 2.03f + 11.3f, p.y * 2.03f + 5.7f, p.z * 2.03f + 3.1f}; } return s / n; }

enum Mat { ROCK, STONE, COPPER, BRASS, WINDOW, LAMP, ICE, FALL, TERRAIN, FLOOR, WOOD, HULL, LOGGIA, TREE, BELLY, EYE, PEARL, BANNER, IRON, CAR, TWIN, FEATH, CLAW, OEYE, STEEL, CLOTH };
struct Vert { V p, n; float u, v, aux, ao; V bl; };
struct Tri { int a, b, c; int mat; };
struct Mesh {
  vector<Vert> v; vector<Tri> t;
  void clear() { v.clear(); t.clear(); }
  int vert(V p, V n, float u = 0, float w = 0, float aux = 0) { v.push_back({p, n, u, w, aux, 1, {0, 0, 0}}); return (int)v.size() - 1; }
  void tri(int a, int b, int c, int m) { t.push_back({a, b, c, m}); }
  // flat quad; the normal is turned to face the point "eye"
  void quad(int m, V a, V b, V c, V d, V eye, float u0 = 0, float v0 = 0, float u1 = 1, float v1 = 1, float aux = 0) {
    V n = norm(cross(b - a, d - a)); if (len(cross(b - a, d - a)) < 1e-9f) n = norm(cross(c - b, a - b));
    V ce = (a + b + c + d) * .25f; if (dot(n, eye - ce) < 0) n = n * -1.f;
    int i = vert(a, n, u0, v0, aux); vert(b, n, u1, v0, aux); vert(c, n, u1, v1, aux); vert(d, n, u0, v1, aux);
    tri(i, i + 1, i + 2, m); tri(i, i + 2, i + 3, m);
  }
};
struct Lamp { V p, c; float I; V n; bool omni; float halo; };

struct Cam {
  V pos, r, u, f; float fl, cx, cy; int W, H;
  void look(V p, V dir, float roll, float hfov, int w, int h) {
    W = w; H = h; pos = p; f = norm(dir); V up0 = {0, 1, 0}; r = norm(cross(f, up0)); u = cross(r, f);
    V r2 = r * cosf(roll) + u * sinf(roll); u = u * cosf(roll) - r * sinf(roll); r = r2; fl = w * .5f / tanf(hfov * .5f); cx = w * .5f; cy = h * .5f;
  }
  inline V ray(float x, float y) const { return f + r * ((x - cx) / fl) - u * ((y - cy) / fl); }
  inline bool proj(V p, float &x, float &y, float &z) const { V d = p - pos; z = dot(d, f); if (z < .05f) return false; x = cx + fl * dot(d, r) / z; y = cy - fl * dot(d, u) / z; return true; }
};
struct ZBuf { int W, H; vector<float> q; vector<int> id; void init(int w, int h) { W = w; H = h; q.assign((size_t)w * h, 0); id.assign((size_t)w * h, -1); } void clear() { fill(q.begin(), q.end(), 0.f); fill(id.begin(), id.end(), -1); } };

static inline void rasterTri(ZBuf &z, float x0, float y0, float q0, float x1, float y1, float q1, float x2, float y2, float q2, int id, int ymin, int ymax) {
  float minx = min(x0, min(x1, x2)), maxx = max(x0, max(x1, x2)), miny = min(y0, min(y1, y2)), maxy = max(y0, max(y1, y2));
  int ix0 = max(0, (int)ceilf(minx - .5f)), ix1 = min(z.W - 1, (int)floorf(maxx - .5f));
  int iy0 = max(ymin, (int)ceilf(miny - .5f)), iy1 = min(ymax, (int)floorf(maxy - .5f));
  if (ix0 > ix1 || iy0 > iy1) return;
  float A = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0);
  if (fabsf(A) < 1e-9f) return;
  float iA = 1.f / A;
  // barycentric gradients
  float b1x = (y2 - y0) * iA, b1y = -(x2 - x0) * iA, b2x = -(y1 - y0) * iA, b2y = (x1 - x0) * iA;
  for (int y = iy0; y <= iy1; y++) {
    float py = y + .5f - y0, px = ix0 + .5f - x0;
    float b1 = px * b1x + py * b1y, b2 = px * b2x + py * b2y;
    float *Q = &z.q[(size_t)y * z.W]; int *I = &z.id[(size_t)y * z.W];
    float dq = (q1 - q0) * b1x + (q2 - q0) * b2x, qq = q0 + (q1 - q0) * b1 + (q2 - q0) * b2;
    for (int x = ix0; x <= ix1; x++, b1 += b1x, b2 += b2x, qq += dq)
      if (b1 >= 0 && b2 >= 0 && b1 + b2 <= 1 && qq > Q[x]) { Q[x] = qq; I[x] = id; }
  }
}
static float MIRY = 0; static inline float my(float y, float ms) { return ms < 0 ? 2 * MIRY - y : y; }
struct Chunk { int a, b; V lo, hi; };
static void makeChunks(const Mesh &m, vector<Chunk> &c, int n = 400) {
  c.clear();
  for (int i = 0; i < (int)m.t.size(); i += n) {
    Chunk k{i, min((int)m.t.size(), i + n), {1e9, 1e9, 1e9}, {-1e9, -1e9, -1e9}};
    for (int j = k.a; j < k.b; j++) for (int e : {m.t[j].a, m.t[j].b, m.t[j].c}) { V p = m.v[e].p; k.lo = {min(k.lo.x, p.x), min(k.lo.y, p.y), min(k.lo.z, p.z)}; k.hi = {max(k.hi.x, p.x), max(k.hi.y, p.y), max(k.hi.z, p.z)}; }
    c.push_back(k);
  }
}
// draw a mesh (optionally mirrored in the water plane) into a visibility buffer
static void drawMesh(ZBuf &z, const Cam &c, const Mesh &m, const vector<Chunk> &ch, int idBase, bool mir) {
  const float NEAR = .06f;
  float ms = mir ? -1.f : 1.f;
  float kx = c.W * .5f / c.fl * 1.02f, ky = c.H * .5f / c.fl * 1.02f;
  for (auto &k : ch) {
    if (mir && k.hi.y < MIRY) continue;
    int oL = 0, oR = 0, oT = 0, oB = 0, oN = 0; float zmin = 1e9;
    for (int i = 0; i < 8; i++) {
      V p = {(i & 1) ? k.hi.x : k.lo.x, my((i & 2) ? k.hi.y : k.lo.y, ms), (i & 4) ? k.hi.z : k.lo.z}; V d = p - c.pos;
      float zz = dot(d, c.f), xx = dot(d, c.r), yy = dot(d, c.u); zmin = min(zmin, zz);
      oN += zz < NEAR; oL += xx < -kx * zz; oR += xx > kx * zz; oT += yy > ky * zz; oB += yy < -ky * zz;
    }
    if (oN == 8 || oL == 8 || oR == 8 || oT == 8 || oB == 8) continue;
    for (int j = k.a; j < k.b; j++) {
      const Tri &t = m.t[j]; float X[4], Y[4], Q[4]; V cp[3]; int bad = 0;
      const int e[3] = {t.a, t.b, t.c};
      for (int i = 0; i < 3; i++) { V p = m.v[e[i]].p; p.y = my(p.y, ms); V d = p - c.pos; cp[i] = {dot(d, c.r), dot(d, c.u), dot(d, c.f)}; bad += cp[i].z < NEAR; }
      if (bad == 3) continue;
      if (!bad) {
        for (int i = 0; i < 3; i++) { Q[i] = 1.f / cp[i].z; X[i] = c.cx + c.fl * cp[i].x * Q[i]; Y[i] = c.cy - c.fl * cp[i].y * Q[i]; }
        rasterTri(z, X[0], Y[0], Q[0], X[1], Y[1], Q[1], X[2], Y[2], Q[2], idBase + j, 0, z.H - 1);
      } else {
        V o[4]; int n = 0;
        for (int i = 0; i < 3; i++) { V a = cp[i], b = cp[(i + 1) % 3]; if (a.z >= NEAR) o[n++] = a; if ((a.z >= NEAR) != (b.z >= NEAR)) { float s = (NEAR - a.z) / (b.z - a.z); o[n++] = a + (b - a) * s; } }
        for (int i = 0; i < n; i++) { Q[i] = 1.f / o[i].z; X[i] = c.cx + c.fl * o[i].x * Q[i]; Y[i] = c.cy - c.fl * o[i].y * Q[i]; }
        for (int i = 2; i < n; i++) rasterTri(z, X[0], Y[0], Q[0], X[i - 1], Y[i - 1], Q[i - 1], X[i], Y[i], Q[i], idBase + j, 0, z.H - 1);
      }
    }
  }
}
