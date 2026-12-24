// wind-wave ocean: three bands of a real wave spectrum, evolved in time with an FFT
#pragma once
#include "core.h"
#include <complex>
typedef complex<float> cf;
static const int ON = 256; static const float OL[3] = {137.f, 33.f, 6.7f}; static const float ORMS[3] = {.042f, .066f, .056f};
static vector<cf> OH0[3], OTW; static vector<float> OW[3]; static int ORV[ON];
static vector<float> OHT[3]; struct Sl { float x, z, m; }; static vector<Sl> OSL[3][8]; static float OHM = .3f;
static void fft1(cf *a, int st) { cf b[ON]; for (int i = 0; i < ON; i++) b[i] = a[ORV[i] * st]; for (int l = 2; l <= ON; l <<= 1) { int h = l / 2, s = ON / l; for (int i = 0; i < ON; i += l) for (int j = 0; j < h; j++) { cf w = OTW[j * s], u = b[i + j], q = b[i + j + h]; cf v(q.real() * w.real() - q.imag() * w.imag(), q.real() * w.imag() + q.imag() * w.real()); b[i + j] = u + v; b[i + j + h] = u - v; } } for (int i = 0; i < ON; i++) a[i * st] = b[i]; }
static void fft2(vector<cf> &a) { for (int y = 0; y < ON; y++) fft1(&a[y * ON], 1); for (int x = 0; x < ON; x++) fft1(&a[x], ON); }
static inline int oidx(int k) { return k < 0 ? k + ON : k; }
static void oceanInit() {
  OTW.resize(ON / 2); for (int i = 0; i < ON / 2; i++) OTW[i] = cf(cosf(2 * PI * i / ON), sinf(2 * PI * i / ON)); for (int i = 0; i < ON; i++) { int r = 0; for (int b = 0; b < 8; b++) if (i >> b & 1) r |= 1 << (7 - b); ORV[i] = r; }
  Rng g(41); auto gs = [&]() { float u = max(1e-6f, g.f()), v = g.f(); return sqrtf(-2 * logf(u)) * cosf(2 * PI * v); }; const float wd = .62f; // wind direction
  for (int c = 0; c < 3; c++) { OH0[c].assign(ON * ON, cf(0, 0)); OW[c].assign(ON * ON, 0); float dk = 2 * PI / OL[c]; float lo = c ? 2 * PI / OL[c - 1] * 14.f : dk * 1.4f, hi = c < 2 ? 2 * PI / OL[c] * 14.f : dk * 100; double s2 = 0;
    for (int j = -ON / 2 + 1; j < ON / 2; j++) for (int i = -ON / 2 + 1; i < ON / 2; i++) { float kx = i * dk, kz = j * dk, k = sqrtf(kx * kx + kz * kz); int q = oidx(j) * ON + oidx(i); OW[c][q] = sqrtf(9.81f * k * (1 + k * k / (370.f * 370.f))); if (k < lo || k >= hi) continue; const float Lp = 2.6f; float P = expf(-1 / (k * k * Lp * Lp)) / (k * k * k * k); float a = atan2f(kz, kx) - wd; float D = powf(fabsf(cosf(a * .5f)), 5.f) + .06f; P *= D * D; if (c == 2) P *= expf(-powf(k / 70.f, 2.f)); cf h = cf(gs(), gs()) * sqrtf(P * .5f); OH0[c][q] = h; s2 += 2 * norm(h) * k * k * 1.0; }
    float sc = ORMS[c] / sqrtf(s2 + 1e-20); for (auto &h : OH0[c]) h *= sc; }
}
static void oceanUpdate(float t) {
  static vector<cf> S[3], Hh; Hh.assign(ON * ON, cf(0, 0));
  for (int c = 0; c < 3; c++) { S[c].assign(ON * ON, cf(0, 0)); float dk = 2 * PI / OL[c]; for (int j = -ON / 2 + 1; j < ON / 2; j++) for (int i = -ON / 2 + 1; i < ON / 2; i++) { int q = oidx(j) * ON + oidx(i), m = oidx(-j) * ON + oidx(-i); cf a = OH0[c][q], b = conj(OH0[c][m]); if (a == cf(0, 0) && b == cf(0, 0)) continue; float w = OW[c][q] * t; cf e(cosf(w), sinf(w)); cf h = a * e + b * conj(e); float kx = i * dk, kz = j * dk; S[c][q] = cf(0, 1) * kx * h - kz * h; if (c == 0) Hh[q] += h; else if (c == 1) Hh[q] += cf(0, 1) * h; } fft2(S[c]);
    auto &M0 = OSL[c][0]; M0.resize(ON * ON); for (int q = 0; q < ON * ON; q++) { float x = S[c][q].real(), z = S[c][q].imag(); M0[q] = {x, z, x * x + z * z}; }
    for (int l = 1; l < 8; l++) { int n = ON >> l; auto &A = OSL[c][l - 1]; auto &B = OSL[c][l]; B.resize(n * n); for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { const Sl &a = A[2 * y * 2 * n + 2 * x], &b = A[2 * y * 2 * n + 2 * x + 1], &d = A[(2 * y + 1) * 2 * n + 2 * x], &e = A[(2 * y + 1) * 2 * n + 2 * x + 1]; B[y * n + x] = {.25f * (a.x + b.x + d.x + e.x), .25f * (a.z + b.z + d.z + e.z), .25f * (a.m + b.m + d.m + e.m)}; } } }
  fft2(Hh); for (int c = 0; c < 2; c++) { OHT[c].resize(ON * ON); double s = 0; for (int q = 0; q < ON * ON; q++) { float v = c ? Hh[q].imag() : Hh[q].real(); OHT[c][q] = v; s += v * v; } if (c == 0) OHM = 3.0f * sqrtf(s / (ON * ON)) + .03f; }
}
static inline float oh1(int c, float x, float z) { float u = x / OL[c] * ON, v = z / OL[c] * ON; float fu = floorf(u), fv = floorf(v); int a = (int)fu & (ON - 1), b = (a + 1) & (ON - 1), d = ((int)fv & (ON - 1)) * ON, e = (((int)fv + 1) & (ON - 1)) * ON; u -= fu; v -= fv; const float *T = OHT[c].data(); return (T[d + a] * (1 - u) + T[d + b] * u) * (1 - v) + (T[e + a] * (1 - u) + T[e + b] * u) * v; }
static inline void rot(float x, float z, float &u, float &v) { u = x * .8f - z * .6f; v = x * .6f + z * .8f; }
static inline float waveH(float x, float z) { float u, v; rot(x, z, u, v); return oh1(0, x, z) + oh1(1, u, v); }
static void oslope(int c, float x, float z, float foot, float &sx, float &sz, float &var) { float lf = clampf(log2f(max(foot, 1e-6f) / OL[c] * ON), 0, 6.99f); int l = (int)lf; float fr = lf - l; float X = 0, Z = 0, M = 0; for (int q = 0; q < 2; q++) { int n = ON >> (l + q); float u = x / OL[c] * n - .5f * (1 - 1.f / (1 << (l + q))), v = z / OL[c] * n - .5f * (1 - 1.f / (1 << (l + q))); float fu = floorf(u), fv = floorf(v); int a = (int)fu & (n - 1), b = (a + 1) & (n - 1), d = ((int)fv & (n - 1)) * n, e = (((int)fv + 1) & (n - 1)) * n; u -= fu; v -= fv; const Sl *T = OSL[c][l + q].data(); float w = q ? fr : 1 - fr; float k0 = (1 - u) * (1 - v) * w, k1 = u * (1 - v) * w, k2 = (1 - u) * v * w, k3 = u * v * w; const Sl &A = T[d + a], &B = T[d + b], &D = T[e + a], &E = T[e + b]; X += A.x * k0 + B.x * k1 + D.x * k2 + E.x * k3; Z += A.z * k0 + B.z * k1 + D.z * k2 + E.z * k3; M += A.m * k0 + B.m * k1 + D.m * k2 + E.m * k3; } sx += X; sz += Z; var += max(0.f, M - X * X - Z * Z); }
static void seaSlope(float x, float z, float foot, float &sx, float &sz, float &var) { sx = sz = var = 0; oslope(0, x, z, foot, sx, sz, var); float a = 0, b = 0, u, v; rot(x, z, u, v); oslope(1, u, v, foot, a, b, var); oslope(2, u + 3.1f, v + 1.7f, foot, a, b, var); sx += .8f * a + .6f * b; sz += -.6f * a + .8f * b; }
