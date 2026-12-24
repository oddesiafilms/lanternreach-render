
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
static void (*hall_setup)(), (*hall_cam)(float, float *), (*hall_sub)(float, int, int, int, int, const float *, float *, const unsigned char *), (*gate_setup)(void (*)(float, float *), void (*)(float, int, int, int, int, const float *, float *, const unsigned char *), float (*)(float)), (*gate_cam)(float, float *), (*gate_frame)(float, int, int, int, float *), (*hfin)(const float *, int, int, float, unsigned char *), (*gfin)(const float *, int, int, float, unsigned char *); static float (*hall_door)(float);
static float ss(float a, float b, float x) { x = (x - a) / (b - a); x = x < 0 ? 0 : x > 1 ? 1 : x; return x * x * (3 - 2 * x); }
static void frame(float T, int W, int H, int ns, vector<unsigned char> &px) { size_t N = (size_t)W * H; vector<float> a(N * 3); px.resize(N * 3); gate_frame(T, W, H, ns, a.data()); float w = ss(19.6f, 20.75f, T); vector<unsigned char> x(N * 3), y(N * 3); gfin(a.data(), W, H, T, x.data()); if (w <= 0) { px = x; return; } hfin(a.data(), W, H, T, y.data()); for (size_t i = 0; i < N * 3; i++) px[i] = (unsigned char)(x[i] * (1 - w) + y[i] * w + .5f); }
int main(int ac, char **av) { if (chdir("/home/claude/lr/real/run")) return 1; void *o = dlopen("/home/claude/lr/real/fr_hall5.so", RTLD_NOW | RTLD_LOCAL), *e = dlopen("/home/claude/lr/real/fr_gate.so", RTLD_NOW | RTLD_LOCAL); if (!o || !e) { puts(dlerror()); return 1; }
#define G(h, n, f) *(void **)&f = dlsym(h, n)
  G(o, "hall_setup", hall_setup); G(o, "hall_cam", hall_cam); G(o, "hall_sub", hall_sub); G(o, "hall_door", hall_door); G(o, "hall_finish", hfin); G(e, "gate_setup", gate_setup); G(e, "gate_cam", gate_cam); G(e, "gate_frame", gate_frame); G(e, "gate_finish", gfin); hall_setup(); gate_setup(hall_cam, hall_sub, hall_door); string m = av[1]; int W = atoi(av[2]), H = atoi(av[3]), ns = atoi(av[4]); vector<unsigned char> px;
  if (m == "path") { float p[7], q[7]; for (int i = 575; i < 632; i += 2) { gate_cam(i / 30.f, p); gate_cam((i + 1) / 30.f, q); printf("%d %6.2f %6.2f %6.2f  %5.2f m/s yaw %6.2f pitch %5.2f roll %5.2f\n", i, p[0], p[1], p[2], 30 * sqrtf(powf(q[0] - p[0], 2) + powf(q[1] - p[1], 2) + powf(q[2] - p[2], 2)), atan2f(p[3], -p[5]) * 57.3f, asinf(p[4]) * 57.3f, p[6] * 57.3f); } return 0; }
  if (m == "still") { int n = 0; for (int a = 5; a + 1 < ac; a += 2) { if (n++ >= 2) { int st; wait(&st); } if (!fork()) { frame(atof(av[a]), W, H, ns, px); FILE *f = fopen(av[a + 1], "wb"); fprintf(f, "P6\n%d %d\n255\n", W, H); fwrite(px.data(), 1, px.size(), f); fclose(f); _exit(0); } } int st; while (wait(&st) > 0); return 0; }
  int nseg = (ac - 5) / 3; for (int s = 0; s < nseg; s++) { int f0 = atoi(av[5 + s * 3]), f1 = atoi(av[6 + s * 3]); string out = av[7 + s * 3]; if (s >= 2) { int st; wait(&st); } if (!fork()) { string tmp = out.substr(0, out.size() - 4) + ".part.mp4"; char cmd[700]; snprintf(cmd, 700, "ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s %dx%d -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 15 -preset medium -threads 1 -pix_fmt yuv420p %s", W, H, tmp.c_str()); FILE *p = popen(cmd, "w"); time_t t0 = time(0); for (int f = f0; f < f1; f++) { frame(f / 30.f, W, H, ns, px); fwrite(px.data(), 1, px.size(), p); if ((f - f0) % 10 == 9) fprintf(stderr, "%s %d/%d %.1fs/f\n", out.c_str(), f - f0 + 1, f1 - f0, (time(0) - t0) / (float)(f - f0 + 1)); } int rc = pclose(p); if (!rc) rename(tmp.c_str(), out.c_str()); _exit(rc != 0); } } int st; while (wait(&st) > 0); }
