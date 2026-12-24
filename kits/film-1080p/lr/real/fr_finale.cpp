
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
