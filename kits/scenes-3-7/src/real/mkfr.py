# the opening and the ending on the new materials: same shots, new light
import re
X='/home/claude/lr/'; RR=X+'real/'
def one(t,a,b,n=1):
    assert t.count(a)>=1,('missing',a[:100]); return t.replace(a,b)
fin=open(X+'fin/mkfin.py').read(); intro=open(X+'fin/mkintro.py').read()
SET='loadAssets("/home/claude/lr/real/assets.bin"); buildWorld(); bake(); lampGrid(); bounceTable(); rtInit(); rtStatic(S, rtSkip); makeChunks(S, CS);'
def common(t, mo, am, la, gl):
    add='''
def _lit(s):
    def R1(s,a,b):
        assert s.count(a)>=1,a[:80]; return s.replace(a,b)
    s=R1(s,'static V matAlb(int m)','static float KFOG = 0; static V matAlb(int m)')
    s=R1(s,'* MOON * (nl * sh * s.cavity);','* MOON * (nl * sh * s.cavity * (dyn ? 1.f : mat == TREE ? .22f : mat == TERRAIN ? .5f : mat == COPPER ? .8f : %s));')
    s=R1(s,'V ka = (kd + f0 * (s.metal * (s.refl ? 0.f : .45f))) * (s.aoT * (.4f + .6f * s.cavity));','V ka = (kd + f0 * (s.metal * (s.refl ? 0.f : .45f))) * (s.aoT * (.4f + .6f * s.cavity)); if (!dyn && mat != TERRAIN && mat != TREE) ka = ka * %s; if (mat == TREE) ka = ka * .55f;')
    s=R1(s,'o.lamp = kd * Dl * s.cavity + Sp;','o.lamp = (kd * Dl * s.cavity + Sp) * (dyn ? 1.f : %s);')
    s=R1(s,'if (s.lit) { o.clean = s.em; return; }','if (s.lit) { o.clean = mat == GLASSC && !dyn ? s.em * %s : s.em; return; }')
    return s
''' % (mo, am, la, gl)
    t=t.replace("import re\n","import re\n"+add,1)
    t=one(t,'buildWorld(); bake(); makeChunks(S, CS);',SET)
    t=re.sub(r'shadeView\(ZB, COL, c, false, hashu\(s \* 991 \+ \(int\)\((ts|TC) \* 1000\)\)\);',r'if (s == 0) { F.init(W, H); TR.resize((size_t)W * H); } rtDyn(D, rtSkip); fill(TR.begin(), TR.end(), 1.f); shadeView(ZB, COL, c, false, hashu(s * 991 + (int)(\1 * 1000)), true, s == ns / 2, s);',t); assert 'rtDyn' in t
    t=t.replace('ZB.q[i] = oq[i]; }','ZB.q[i] = oq[i]; PXB[i] = PX{{0, 0, 0}, {0, 0, 0}, {0, 0, 0}, {0, 0, 0}, 0, 0, 0}; if (s == ns / 2) F.q[i] = 0; }')
    t=one(t,'memcpy(out, COL.data(), sizeof(float) * 3 * W * H);','layerAdd(); memcpy(out, COL.data(), sizeof(float) * 3 * W * H); if (s == ns - 1) { static vector<V> ex; ex.assign((size_t)W * H, V{0, 0, 0}); compose(ex, ns); for (size_t i = 0; i < ex.size(); i++) { out[i * 3] += ex[i].x * ns; out[i * 3 + 1] += ex[i].y * ns; out[i * 3 + 2] += ex[i].z * ns; } }')
    return t
# ---- ending
fin=one(fin,"open(H+'hall11.cpp')","open('/home/claude/lr/real/hall_r11.cpp')")
fin=one(fin,'API void obs_setup() { initNoise(); setupTower();','API void obs_setup() { initNoise(); loadAssets("/home/claude/lr/real/assets.bin"); DAMP = 0; setupTower();')
fin=one(fin,"open(X+'world8.h')","open('/home/claude/lr/real/world_r.h')"); fin=one(fin,"open('world9.h','w')","open('world_r9.h','w')")
fin=one(fin,"open(X+'main11.cpp').read(); s=R(s,'world8.h','world9.h')","open('/home/claude/lr/real/out.cpp').read(); s=R(s,'world_r.h','world_r9.h')")
fin=one(fin,'s=R(s,"  owl(t, c);","  if (0) owl(t, c);");','s=R(s,"owl(t, c); // OWLT","// OWLT");')
fin=one(fin,'SKYA = {.0215f, .0300f, .0480f}','SKYA = {.0096f, .0136f, .0222f}')
fin=one(fin,"open('fr_ext.cpp','w').write(s)" if "open('fr_ext.cpp','w').write(s)" in fin else "open('ext.cpp','w').write(s)","open('ext.cpp','w').write(_lit(s))"); fin=common(fin,'2.2f','(mat == STONE ? 3.1f : 3.9f)','2.8f','2.1f')
for a,b in (("open('obs.cpp','w')","open('fr_obs.cpp','w')"),("open('ext.cpp','w')","open('fr_ext.cpp','w')"),("open('finale.cpp','w')","open('fr_finale.cpp','w')"),('/home/claude/lr/fin/obs.so','/home/claude/lr/real/fr_obs.so'),('/home/claude/lr/fin/ext.so','/home/claude/lr/real/fr_ext.so'),('chdir("/home/claude/lr/hall")','chdir("/home/claude/lr/real/run")')): fin=one(fin,a,b)
open('fr_mkfin.py','w').write(fin)
# ---- opening
intro=one(intro,"open('obs.cpp')","open('fr_obs.cpp')"); intro=one(intro,"open('obs_i.cpp','w')","open('fr_obs_i.cpp','w')"); intro=one(intro,"open(X+'main11.cpp').read(); s=R(s,'world8.h','world9.h')","open('/home/claude/lr/real/out.cpp').read(); s=R(s,'world_r.h','world_r9.h')")
intro=one(intro,"open('ext_i.cpp','w')","open('fr_ext_i.cpp','w')"); intro=one(intro,"open('finale.cpp')","open('fr_finale.cpp')"); intro=one(intro,'"fin/obs.so","fin/obs_i.so"','"real/fr_obs.so","real/fr_obs_i.so"'); intro=one(intro,'"fin/ext.so","fin/ext_i.so"','"real/fr_ext.so","real/fr_ext_i.so"'); intro=one(intro,"open('intro.cpp','w')","open('fr_intro.cpp','w')")
intro=one(intro,'const float fx = 1 - sstep(-5.0f, -2.9f, ts);','const float fx = 1 - sstep(-5.0f, -2.9f, ts); KFOG = fx;');  intro=one(intro,'static float FOGX = 0;','static float FOGX = 0, FBTR = 1;'); intro=one(intro,'return col * Tr + acc; }','FBTR = Tr; return col * Tr + acc; }')
intro=one(intro,'V c = fogApply0(col, o, d, tz, jit, sky); float dl = len(d); return FOGX > 0 ? fogBank(c, o, d * (1 / dl), sky ? 5000.f : tz * dl, jit) : c; }','V c = fogApply0(col, o, d, tz, jit, sky); float dl = len(d); if (FOGX > 0) { FBTR = 1; float k0 = FOGK; c = fogBank(c, o, d * (1 / dl), sky ? 5000.f : tz * dl, jit); FOGK = k0 * FBTR; } return c; }')
intro=one(intro,'.95f'and'V{1.0f, .96f, .88f} * (1.05f * (.55f + .75f * sstep(.32f, .62f, mar))','V{1.0f, .96f, .88f} * (1.05f * (.02f + .60f * mar)'); intro=one(intro,'V{1.0f, .97f, .90f} * (1.05f * (.55f + .75f * sstep(.32f, .62f, mar))','V{1.0f, .97f, .90f} * (1.05f * (.02f + .60f * mar)'); intro=one(intro,"open('fr_ext_i.cpp','w').write(s)","open('fr_ext_i.cpp','w').write(_lit(s))"); intro=common(intro,'(1 + .7f * KFOG)','(1 + 1.2f * KFOG)','(1 + 1.0f * KFOG)','(1 + .6f * KFOG)')
open('fr_mkintro.py','w').write(intro)
