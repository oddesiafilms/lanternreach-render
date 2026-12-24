// writes out the walkway: static DIR | sim DIR | frame DIR DATA t
#include "../../scenes-1-2-v2/src/hall/core.h"
#include <functional>
#include <thread>
#include <unistd.h>
static const float D2R = PI / 180; static float T0 = 0;
#include "../../scenes-1-2-v2/src/hall/geo5.h"
#include "path.h"
#include "fig.h"
#include "walk.h"
#include "spell.h"
static V owlAt(float T) { return camPos(T) + V{0, .1f, 0}; }
static const float HFOV = 72 * D2R;
static void wmesh(const Mesh &M, string f) { FILE *o = fopen(f.c_str(), "wb"); int nv = M.v.size(), nt = M.t.size(); fwrite(&nv, 4, 1, o); fwrite(&nt, 4, 1, o); for (auto &v : M.v) { float a[6] = {v.p.x, v.p.y, v.p.z, v.u, v.v, v.aux}; fwrite(a, 4, 6, o); } for (auto &t : M.t) { int a[4] = {t.a, t.b, t.c, t.mat}; fwrite(a, 4, 4, o); } fclose(o); }
int main(int ac, char **av) { initNoise(); string m = av[1], d = av[2];
  if (m == "static") { buildWalk(); wmesh(S, d + "/walk.bin"); FILE *o = fopen((d + "/wlamps.txt").c_str(), "w"); for (V p : DLAMP) fprintf(o, "%g %g %g 0\n", p.x, p.y, p.z); for (auto &q : TORCH) fprintf(o, "%g %g %g 1\n", q.first.x, q.first.y, q.first.z); fclose(o); printf("walkway %zu tris, %zu lamps\n", S.t.size(), DLAMP.size()); return 0; }
  if (!loadBodies(m == "sim" ? d : string(av[3]))) { printf("no bodies\n"); return 1; } for (int k = 0; k < 2; k++) SHC[k] = shieldC(k);
  if (m == "sim") { simAll(); saveCloth(d + "/cloth.bin"); return 0; }
  float t = atof(av[4]), rate = ac > 5 ? atof(av[5]) : 1; const float h = .004f; LC = t; loadCloth(string(av[3]) + "/cloth.bin", t); auto scene = [&](float q) { T0 = q; D.v.clear(); D.t.clear(); for (int k = 0; k < 2; k++) { bodyMesh(k, q, D); clothMesh(k, q, D); } libDoors(q, D); }; scene(t - h); vector<V> p0; for (auto &v : D.v) p0.push_back(v.p); scene(t + h); vector<V> p1; for (auto &v : D.v) p1.push_back(v.p); scene(t); wmesh(D, d + "/wdyn.bin");
  FILE *o = fopen((d + "/wdynv.bin").c_str(), "wb"); bool ok = p0.size() == D.v.size() && p1.size() == D.v.size(); for (size_t i = 0; i < D.v.size(); i++) { V v = ok ? (p1[i] - p0[i]) * (.5f / h * rate) : V{0, 0, 0}; if (len(v) > 40) v = {0, 0, 0}; fwrite(&v, 4, 3, o); } fclose(o);
  o = fopen((d + "/wcam.txt").c_str(), "w"); for (int k = -1; k <= 1; k++) { float q = t + k * rate / 30.f; Cam c; c.look(camPos(q), camDir(q), camRoll(q), HFOV, 1920, 1080); for (V x : {c.pos, c.r, c.u, c.f}) fprintf(o, "%.6f %.6f %.6f\n", x.x, x.y, x.z); fprintf(o, "%.6f\n", HFOV); } fclose(o);
  o = fopen((d + "/wlights.txt").c_str(), "w"); vector<SL> L; spellLights(t, L); for (auto &l : L) fprintf(o, "%g %g %g %g %g %g %g %g\n", l.p.x, l.p.y, l.p.z, l.c.x, l.c.y, l.c.z, l.I, l.r); fclose(o); return 0; }
