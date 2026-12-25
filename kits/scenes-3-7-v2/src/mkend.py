# the outside scene of the opening, with the ending's own flight, lens and air put in its place
import os
H = os.path.dirname(os.path.abspath(__file__)) + '/'; SEA = H + '../../scenes-1-2-v2/src/sea/'
s = open(SEA + 'main11.cpp').read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
r('static V flyRaw(float t) {', '#include "ending.h"\nstatic V flyRaw(float t) { if (t > 80) return eOut(eOwl(t));')
r('static float beatAmp(float t) { return', 'static float beatAmp(float t) { if (t > 80) return .12f + .78f * sstep(94.3f, 95.0f, t) - .30f * sstep(99.f, 101.f, t); return')
r('static V eyeDir(float t) {', 'static V eyeDir(float t) { if (t > 80) return norm(flyRaw(t + .5f) - flyRaw(t));')
r('static float inEyes(float t) { return', 'static float inEyes(float t) { if (t > 80) return eEyes(t); return')
r('static V camPos(float t) {', 'static V camPos(float t) { if (t > 80) return eOut(ePos(t));'); r('static V camDir(float t) {', 'static V camDir(float t) { if (t > 80) return eDirOut(t);')
r('static float camRoll(float t) {', 'static float camRoll(float t) { if (t > 80) return -.10f * sstep(95.5f, 97.2f, t) * (1 - sstep(98.6f, 101.2f, t)) + .010f * sinf(t * 1.3f) * (1 - sstep(100, 103, t));'); r('static float hfovAt(float t) { return', 'static float hfovAt(float t) { if (t > 80) return mixf(72, 66, smoother((t - 99.5f) / 6.f)) * D2R; return')
r('static float trainHead(float t) { const', 'static float trainHead(float t) { if (t > 60) t -= 77; const'); r('static void makeSmoke(float t, const Cam &c) { PF.clear();', 'static void makeSmoke(float t, const Cam &c) { if (t > 80) t -= 77; PF.clear();')
open(H + 'end_main.h', 'w').write(s)
e = open(SEA + 'export.cpp').read(); e = e.replace('#include "main11.cpp"', '#include "end_main.h"'); open(H + 'endx.cpp', 'w').write(e)
p = open(SEA + 'post.cpp').read(); p = p.replace('#include "main11.cpp"', '#include "end_main.h"'); a = '  for (auto &v : col) v = v * expo;'; assert p.count(a) == 1
p = p.replace(a, '  if (ac > 19) { vector<float> w(raw.size()); FILE *f = fopen(av[19], "rb"); if (!f || fread(w.data(), 4, w.size(), f) != w.size()) return 1; fclose(f); for (size_t i = 0; i < col.size(); i++) { float *q = &w[i * 5], al = sat(q[3]); col[i] = col[i] * (1 - al) + V{q[0], q[1], q[2]}; } } // the owl close by, laid over the finished sky\n  if (ac > 17 && string(av[17]) != "-") { FILE *f = fopen(av[17], "wb"); for (size_t i = 0; i < col.size(); i++) { float a[4] = {col[i].x * expo, col[i].y * expo, col[i].z * expo, iz[i]}; fwrite(a, 4, 4, f); } fclose(f); return 0; }\n  if (ac > 18) expo *= atof(av[18]);\n' + a); open(H + 'endpost.cpp', 'w').write(p)
