// scanned materials, ray tracing and noise filter
#pragma once
#include <embree4/rtcore.h>
#include <sys/mman.h>
#include <fcntl.h>
#include <sys/stat.h>
#include <immintrin.h>
#include "assets.h"
#ifdef HALLMODE
enum { LGLASS = 999, MODELM = 1000 };
#else
enum { SLATE = 40, PAINT, SOOTB, GLASSC, INNER, GLOW, LACQM_, LGLASS, MODELM = 100 };
#endif
struct Tex { const uint8_t *a[11], *b[11]; }; static Tex TX[NTEX]; static int TSZ; static float SRGB[256]; static V TMEAN[NTEX];
struct MV { float p[3], n[3], u, v; }; struct MI { int a, b, c, m; }; struct Mod { const MV *v; const MI *t; int nv, nt; }; static Mod MD[NMOD];
static float WSC = 1; // size of the wall blocks
static void loadAssets(const char *fn) { if (getenv("ASSETS")) fn = getenv("ASSETS"); if (getenv("WSC")) WSC = atof(getenv("WSC"));
  int fd = open(fn, O_RDONLY); struct stat st; if (fd < 0 || fstat(fd, &st)) { fprintf(stderr, "no assets %s\n", fn); exit(1); } const uint8_t *q = (const uint8_t *)mmap(0, st.st_size, PROT_READ, MAP_SHARED | MAP_POPULATE, fd, 0), *q0 = q;
  const int *h = (const int *)q; TSZ = h[0]; q += 16; for (int i = 0; i < NMOD; i++) { const int *c = (const int *)q; q += 8; MD[i].nv = c[0]; MD[i].nt = c[1]; MD[i].v = (const MV *)q; q += sizeof(MV) * c[0]; MD[i].t = (const MI *)q; q += sizeof(MI) * c[1]; }
  size_t o = q - q0; q += (64 - o % 64) % 64; for (int i = 0; i < NTEX; i++) for (int l = 0; l < 11; l++) { size_t n = (size_t)(TSZ >> l) * (TSZ >> l) * 4; TX[i].a[l] = q; q += n; TX[i].b[l] = q; q += n; }
  for (int i = 0; i < 256; i++) SRGB[i] = powf(i / 255.f, 2.2f); for (int i = 0; i < NTEX; i++) { const uint8_t *p = TX[i].a[7]; V s = {0, 0, 0}; for (int k = 0; k < 64; k++) s += V{SRGB[p[k * 4]], SRGB[p[k * 4 + 1]], SRGB[p[k * 4 + 2]]}; TMEAN[i] = s * (1 / 64.f); } }
struct TexSm { V al; float h; V n; float rough, ao; };
static inline float fr1(float x) { return x - floorf(x); }
// one mip level, picked at random between two, bilinear inside it
static inline TexSm texS(int id, float u, float v, float lod, float jit) { int l = (int)clampf(floorf(lod + jit), 0, 10); int s = TSZ >> l; float x = fr1(u) * s - .5f, y = fr1(v) * s - .5f; int ix = (int)floorf(x), iy = (int)floorf(y); float fx = x - ix, fy = y - iy; int m = s - 1; int x0 = ix & m, x1 = (ix + 1) & m, y0 = (iy & m) * s, y1 = ((iy + 1) & m) * s; const int k[4] = {(y0 + x0) * 4, (y0 + x1) * 4, (y1 + x0) * 4, (y1 + x1) * 4}; const float w[4] = {(1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy}; const uint8_t *A = TX[id].a[l], *B = TX[id].b[l]; float r[8] = {0, 0, 0, 0, 0, 0, 0, 0}; for (int i = 0; i < 4; i++) { const uint8_t *p = A + k[i], *q = B + k[i]; float W = w[i]; r[0] += W * SRGB[p[0]]; r[1] += W * SRGB[p[1]]; r[2] += W * SRGB[p[2]]; r[3] += W * p[3]; r[4] += W * q[0]; r[5] += W * q[1]; r[6] += W * q[2]; r[7] += W * q[3]; } const float I = 1 / 255.f; float nx = r[4] * I * 2 - 1, ny = r[5] * I * 2 - 1; return {{r[0], r[1], r[2]}, r[3] * I, {nx, ny, sqrtf(max(.02f, 1 - nx * nx - ny * ny))}, r[6] * I, r[7] * I}; }
static inline float texH(int id, float u, float v, int l) { int s = TSZ >> l, m = s - 1; float x = fr1(u) * s - .5f, y = fr1(v) * s - .5f; int ix = (int)floorf(x), iy = (int)floorf(y); float fx = x - ix, fy = y - iy; const uint8_t *A = TX[id].a[l]; int y0 = (iy & m) * s, y1 = ((iy + 1) & m) * s, x0 = ix & m, x1 = (ix + 1) & m; return ((A[(y0 + x0) * 4 + 3] * (1 - fx) + A[(y0 + x1) * 4 + 3] * fx) * (1 - fy) + (A[(y1 + x0) * 4 + 3] * (1 - fx) + A[(y1 + x1) * 4 + 3] * fx) * fy) * (1 / 255.f); }
// ---------------------------------------------------------------- rays
static RTCDevice RDEV; static RTCScene RSs, RSd; static vector<uint32_t> RIs, RId; static vector<int> RTs, RTd; static RTCGeometry RGd = 0;
static void rtGeom(RTCScene sc, const Mesh &m, vector<uint32_t> &ix, vector<int> &tr, bool (*skip)(int), RTCBuildQuality bq) { ix.clear(); tr.clear(); for (int i = 0; i < (int)m.t.size(); i++) { const Tri &t = m.t[i]; if (skip(t.mat)) continue; ix.push_back(t.a); ix.push_back(t.b); ix.push_back(t.c); tr.push_back(i); } if (tr.empty()) return; RTCGeometry g = rtcNewGeometry(RDEV, RTC_GEOMETRY_TYPE_TRIANGLE); rtcSetGeometryBuildQuality(g, bq); float *vb = (float *)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, 12, m.v.size()); for (size_t i = 0; i < m.v.size(); i++) { vb[i * 3] = m.v[i].p.x; vb[i * 3 + 1] = m.v[i].p.y; vb[i * 3 + 2] = m.v[i].p.z; } uint32_t *ib = (uint32_t *)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, 12, tr.size()); memcpy(ib, ix.data(), ix.size() * 4); rtcCommitGeometry(g); rtcAttachGeometry(sc, g); rtcReleaseGeometry(g); }
static void rtInit() { RDEV = rtcNewDevice("threads=1,set_affinity=0"); RSs = rtcNewScene(RDEV); RSd = nullptr; }
static void rtStatic(const Mesh &m, bool (*skip)(int)) { rtGeom(RSs, m, RIs, RTs, skip, RTC_BUILD_QUALITY_MEDIUM); rtcCommitScene(RSs); }
static void rtDyn(const Mesh &m, bool (*skip)(int)) { if (RSd) rtcReleaseScene(RSd); RSd = rtcNewScene(RDEV); rtcSetSceneBuildQuality(RSd, RTC_BUILD_QUALITY_LOW); rtGeom(RSd, m, RId, RTd, skip, RTC_BUILD_QUALITY_LOW); rtcCommitScene(RSd); }
static inline bool rtOcc(V o, V d, float tmax) { RTCRay r; r.org_x = o.x; r.org_y = o.y; r.org_z = o.z; r.tnear = 0; r.dir_x = d.x; r.dir_y = d.y; r.dir_z = d.z; r.time = 0; r.tfar = tmax; r.mask = -1; r.id = 0; r.flags = 0; if (RSd) { rtcOccluded1(RSd, &r); if (r.tfar < 0) return true; } rtcOccluded1(RSs, &r); return r.tfar < 0; }
struct RHit { float t; int tri; bool dyn; float u, v; };
static inline RHit rtHit(V o, V d, float tmax) { RTCRayHit h; auto &r = h.ray; r.org_x = o.x; r.org_y = o.y; r.org_z = o.z; r.tnear = 0; r.dir_x = d.x; r.dir_y = d.y; r.dir_z = d.z; r.time = 0; r.tfar = tmax; r.mask = -1; r.id = 0; r.flags = 0; h.hit.geomID = RTC_INVALID_GEOMETRY_ID; h.hit.instID[0] = RTC_INVALID_GEOMETRY_ID; RHit R{tmax, -1, false, 0, 0}; rtcIntersect1(RSs, &h); if (h.hit.geomID != RTC_INVALID_GEOMETRY_ID) R = {r.tfar, RTs[h.hit.primID], false, h.hit.u, h.hit.v}; if (RSd) { h.hit.geomID = RTC_INVALID_GEOMETRY_ID; rtcIntersect1(RSd, &h); if (h.hit.geomID != RTC_INVALID_GEOMETRY_ID) R = {r.tfar, RTd[h.hit.primID], true, h.hit.u, h.hit.v}; } return R; }
static inline void onb(V n, V &t, V &b) { float s = n.z >= 0 ? 1.f : -1.f, a = -1 / (s + n.z), c = n.x * n.y * a; t = {1 + s * n.x * n.x * a, s * c, -s * n.x}; b = {c, s + n.y * n.y * a, -n.y}; }
static inline V cosDir(V n, float u, float v) { V t, b; onb(n, t, b); float r = sqrtf(u), a = 2 * PI * v; return norm(t * (r * cosf(a)) + b * (r * sinf(a)) + n * sqrtf(max(0.f, 1 - u))); }
static inline float lum(V c) { return .3f * c.x + .6f * c.y + .1f * c.z; }
// ---------------------------------------------------------------- per-frame buffers and the edge-aware filter
struct FB { int W, H; vector<float> cr, cg, cb, lr, lg, lb, ar, ag, ab, vn, vd, gr, gg, gb, gw, nx, ny, nz, q, qx, qy, w; void init(int w_, int h_) { W = w_; H = h_; size_t n = (size_t)W * H; for (auto *v : {&cr, &cg, &cb, &lr, &lg, &lb, &ar, &ag, &ab, &vn, &vd, &gr, &gg, &gb, &gw, &nx, &ny, &nz, &q, &qx, &qy, &w}) v->assign(n, 0); } }; static FB F;
template <int NCH> static void atrous(float *const (&ch)[NCH], int levels) { int W = F.W, H = F.H; size_t N = (size_t)W * H; static vector<float> tmp[8], ws; for (int c = 0; c < NCH; c++) tmp[c].resize(N); vector<float> wr(W); const float K[3] = {.375f, .25f, .0625f};
  for (int l = 0; l < levels; l++) for (int ax = 0; ax < 2; ax++) { int st = 1 << l; float SD = 1.f / (.006f + .003f * l);
#define ROW(p) (&(p)[(size_t)y * W])
    for (int y = 0; y < H; y++) { float *o[NCH]; for (int c = 0; c < NCH; c++) { o[c] = ROW(tmp[c]); const float *s = ROW(ch[c]); for (int x = 0; x < W; x++) o[c][x] = s[x] * K[0]; }
      const float *nx = ROW(F.nx), *ny = ROW(F.ny), *nz = ROW(F.nz), *q = ROW(F.q), *g = ax ? ROW(F.qy) : ROW(F.qx);
      for (int k = -2; k <= 2; k++) { if (!k) continue; int off = k * st; if (ax && (y + off < 0 || y + off >= H)) continue; ptrdiff_t d = ax ? (ptrdiff_t)off * W : off; int x0 = ax ? 0 : max(0, -off), x1 = ax ? W : min(W, W - off); float kw = K[abs(k)]; float *w = wr.data();
#pragma GCC ivdep
        for (int x = x0; x < x1; x++) { float nd = nx[x] * nx[x + d] + ny[x] * ny[x + d] + nz[x] * nz[x + d]; nd = nd > 0 ? nd : 0; nd *= nd; nd *= nd; nd *= nd; nd *= nd; float dq = q[x + d] - q[x] - g[x] * off; dq = fabsf(dq) * SD / (q[x] + 1e-9f); float e = 1 - dq; e = e > 0 ? e : 0; w[x] = kw * nd * e; }
        for (int c = 0; c < NCH; c++) { const float *s = ROW(ch[c]) + d; float *oc = o[c];
#pragma GCC ivdep
          for (int x = x0; x < x1; x++) oc[x] += w[x] * s[x]; } } }
#undef ROW
    for (int c = 0; c < NCH; c++) memcpy(ch[c], tmp[c].data(), N * 4); } }
// put a scanned model into a mesh; the bulb becomes a real light source and the glass is kept aside
static void addModel(Mesh &M, int id, V o, V X, V Y, V Z, float sc, int glass, int bulb, V *bulbAt, float flame) { const Mod &m = MD[id]; vector<int> mp(m.nv, -1); V bc = {0, 0, 0}; int bn = 0; for (int i = 0; i < m.nt; i++) { const MI &t = m.t[i]; if (t.m == bulb) { for (int k : {t.a, t.b, t.c}) { bc += V{m.v[k].p[0], m.v[k].p[1], m.v[k].p[2]}; bn++; } continue; } int q[3], k = 0; for (int e : {t.a, t.b, t.c}) { if (mp[e] < 0) { const MV &v = m.v[e]; V p = o + (X * v.p[0] + Y * v.p[1] + Z * v.p[2]) * sc, n = norm(X * v.n[0] + Y * v.n[1] + Z * v.n[2]); mp[e] = M.vert(p, n, v.u, v.v, 0); } q[k++] = mp[e]; } M.tri(q[0], q[1], q[2], t.m == glass ? (int)LGLASS : MODELM + t.m); } if (bn && bulbAt) { bc = bc * (1.f / bn); *bulbAt = o + (X * bc.x + Y * bc.y + Z * bc.z) * sc; } (void)flame; }
