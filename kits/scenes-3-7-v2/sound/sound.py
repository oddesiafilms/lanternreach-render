# the whole film's sound: the first part as it was, then every effect after the great hall, made here from noise and tones, under the full score
#   python3 sound.py SCORE.mp3 OUT.flac
import sys, os, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; R = 48000; END = (834 + 3525) / 30; N = int(round(END * R)); HALL = 27.8; rng = np.random.default_rng(41); TAU = 2 * np.pi
rd = lambda f: np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, '-ar', str(R), '-ac', '2', '-f', 'f32le', '-']), np.float32).reshape(-1, 2).astype(np.float64)
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); db = lambda v: 10 ** (v / 20)
G = 5.505; score = rd(sys.argv[1]) * G
def again(x, out, back, sec=2.0): # eight beats are played twice, joined on the same chord, so that the music lasts as long as the slower library
    o, b, h = int(out * R), int(back * R), int(sec * R / 2); u = np.linspace(0, 1, 2 * h)[:, None]; j = x[o - h:o + h] * np.cos(u * np.pi / 2) + x[b - h:b + h] * np.sin(u * np.pi / 2); return np.concatenate([x[:o - h], j, x[b + h:]])
sys.path.insert(0, HERE + '..'); import clock; score = again(score, 67.45 + clock.EXTRA / 30, 67.45); score = np.pad(score, ((0, max(0, N - len(score))), (0, 0)))[:N]; first = rd(HERE + '../../scenes-1-2-v2/sound/soundtrack.flac'); fx = np.zeros((N, 2)); m = min(len(first), N); fx[:m] = first[:m] - score[:m]
# the scene's own clock -> film seconds
sys.path.insert(0, HERE + '..'); import clock; at = lambda T: HALL + clock.when(T); t = np.arange(N) / R
last = 45.0; fx *= (1 - ss(43.4, 45.2, t))[:, None] # hand over from the first part
def band(n, lo, hi, order=2): # noise between two pitches
    f = np.fft.rfftfreq(n, 1 / R); s = np.fft.rfft(rng.normal(size=n)); s *= 1 / np.sqrt(1 + (np.maximum(f, 1e-3) / hi) ** (2 * order)) * np.sqrt((f / lo) ** (2 * order) / (1 + (f / lo) ** (2 * order))); x = np.fft.irfft(s, n); return x / (x.std() + 1e-12)
def add(s0, x, v, pan=0.): # mono or stereo sound at film second s0, v in dB, pan -1..1
    k = int(round(s0 * R)); x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414 if x.ndim == 1 else x; a, b = max(0, k), min(N, k + len(x))
    if b > a: fx[a:b] += x[a - k:b - k] * db(v)
def room(x, sec=1.6, wet=.35, lo=250, hi=5200): # a stone room's echo
    n = int(sec * R); w = np.exp(-np.arange(n) / R * 6.9 / sec); y = np.zeros((len(x) + n, 2)); y[:len(x)] += x[:, None]; L = len(y)
    for c in range(2): ir = band(n, lo, hi, 1) * w; ir /= np.sqrt((ir ** 2).sum()); y[:, c] += wet * np.fft.irfft(np.fft.rfft(x, 2 * L) * np.fft.rfft(ir, 2 * L), 2 * L)[:L]
    return y
def bed(lo, hi, env, v, wander=.6): # a long quiet air, a little different in each ear
    i = np.where(env > 1e-4)[0]
    if not len(i): return
    a, b = i[0], i[-1] + 1
    for c in range(2): k = np.arange(a / R, b / R + 1, .8); fx[a:b, c] += band(b - a, lo, hi) * np.interp(t[a:b], k, rng.uniform(1 - wander / 2, 1 + wander / 2, len(k))) * env[a:b] * db(v)
env = lambda T0, T1, T2, T3: ss(at(T0), at(T1), t) * (1 - ss(at(T2), at(T3), t)); tt = lambda s: np.arange(int(s * R)) / R
def creak(sec, f0=95): # old hinges: a rough, wavering stick and slip
    q = tt(sec); f = f0 * (1 + .25 * np.interp(q, np.linspace(0, sec, 14), rng.uniform(-1, 1, 14))); ph = np.cumsum(f) / R; x = (ph % 1 < .08) * 1.; x = np.convolve(x - x.mean(), np.exp(-np.arange(900) / 90) * np.sin(np.arange(900) / R * TAU * 780), 'same') + .5 * np.convolve(x - x.mean(), np.exp(-np.arange(1200) / 140) * np.sin(np.arange(1200) / R * TAU * 410), 'same'); x *= np.interp(q, np.linspace(0, sec, 24), rng.uniform(.1, 1, 24) ** 1.6) * ss(0, .2, q) * (1 - ss(sec - .4, sec, q)); return x / (abs(x).max() + 1e-9)
def boom(f=48, sec=2.2): q = tt(sec); x = np.sin(TAU * f * (q + .03 * np.exp(-q * 18))) * np.exp(-q * 3.2) + .5 * band(len(q), 60, 420) * np.exp(-q * 16); return x / abs(x).max()
def rush(sec, lo, hi, peak=.5, sh=2.): q = tt(sec) / sec; return band(len(q), lo, hi) * (np.sin(np.pi * q ** (np.log(.5) / np.log(peak))) ** sh)
def chime(f, sec=1.6): q = tt(sec); x = sum(a * np.sin(TAU * f * k * q + rng.uniform(0, 6)) * np.exp(-q * d) for k, a, d in ((1, 1, 3), (2.76, .5, 5), (5.4, .25, 9), (8.9, .12, 14))); return x * ss(0, .004, q)
def flap(v=1): q = tt(.34); return band(len(q), 90, 900) * np.sin(np.pi * np.clip(q / .34, 0, 1)) ** 2 * v
# ---- the walkway and the duel
bed(70, 520, env(17.6, 19.5, 33.4, 34.8), -43); bed(500, 2600, env(18.5, 20.5, 32.6, 34), -58)
def cast(T0, T1, near, pan): # a spell leaves the wand, tears through the air, breaks on a shield
    s = at(T0); q = tt(.5); add(s - .05, room(band(len(q), 300, 6000) * np.exp(-q * 11) * ss(0, .015, q), 2.0, .5), -29 + near, pan); q = tt(at(T1) - s); add(s, room(band(len(q), 700, 5200) * (.35 + .65 * (np.sin(TAU * 43 * q) > .2)) * ss(0, .05, q), 1.4, .3), -36 + near, pan); q = tt(.9); add(s, room(np.sin(TAU * np.cumsum(520 * np.exp(-q * 2.4) + 90) / R) * np.exp(-q * 5), 1.6, .4), -33 + near, pan)
    h = at(T1); add(h, room(boom(62, 1.4), 2.2, .5), -25 + near, -pan * .4)
    for f in (392, 587, 880, 1174, 1760): add(h + rng.uniform(0, .03), room(chime(f * rng.uniform(.99, 1.01), 2.4), 2.4, .5), -37 + near, rng.uniform(-.5, .5))
    for k in range(46): u = rng.exponential(.28); q = tt(.05); add(h + u, band(len(q), 2500, 11000) * np.exp(-q * 95), -40 + near - 9 * u, rng.uniform(-.8, .8)) # sparks on stone
cast(24.85, 25.58, 0, -.25); cast(27.00, 27.72, 4, .3)
for T0, v in ((23.9, -46), (24.7, -43), (26.8, -45), (29.6, -37), (30.4, -35)): add(at(T0), rush(.7, 120, 1500), v, rng.uniform(-.4, .5)) # cloaks
# ---- the library doors, books on the wing, the great book
add(at(30.15), room(creak(2.9, 60), 2.4, .5), -35); add(at(30.2), room(rush(2.8, 30, 160, .4, 1), 2, .4), -33); add(at(30.12), room(boom(70, 1), 2, .5), -33); bed(90, 700, env(33.6, 35.5, 58, 60.5), -50)
f_ = (.5 + .5 * np.sin(TAU * 9.2 * t + 2 * np.sin(t * 1.7))) * (.5 + .5 * np.sin(TAU * 6.1 * t + 1)); bed(700, 4800, env(34.0, 35.6, 47, 51) * (.25 + .75 * f_), -44, 1.2); bed(900, 5200, env(56.7, 57.0, 58.8, 60) * (.3 + .7 * f_), -36, .8)
for k in range(150): T0 = rng.uniform(34.6, 50); q = tt(rng.uniform(.10, .3)); add(at(T0), band(len(q), 900, 6500) * np.abs(np.sin(TAU * rng.uniform(11, 19) * q)) * np.exp(-q * 7), rng.uniform(-47, -38), rng.uniform(-.9, .9)) # pages close by
for k in range(80): add(at(rng.uniform(50.5, 59.5)), chime(rng.choice([1318, 1568, 1976, 2349, 2637, 3136]), 1.2), rng.uniform(-54, -46), rng.uniform(-.8, .8)) # letters lifting off the page
e = at(56.68); add(e - 1.0, rush(1.05, 120, 1800, .92, 1.4), -33); add(e, room(boom(41, 2.6), 3, .5), -23); add(e, room(rush(2.6, 200, 5200, .16, 1.2), 2.6, .5), -27)
w = at(34.9); add(w - 1.2, room(rush(4.2, 90, 1400, .42, 1.3), 3.2, .6), -33); add(w - .1, room(boom(37, 3.0), 3.4, .6), -27) # the room opens up
for k, f in enumerate((659, 988, 1318, 1568, 1976, 2637)): add(w + .15 + k * .17, room(chime(f, 3.2), 3.6, .65), -46 + (k == 0) * 2, (-1) ** k * .5)
for k in range(46): add(at(rng.uniform(36, 50)), room(chime(rng.choice([1318, 1568, 1976, 2637]), 2.0), 3, .6), rng.uniform(-60, -52), rng.uniform(-.9, .9)) # gold dust
# ---- the tunnel, the turning staircases, the whispering walls
add(at(59.4), rush(at(62.8) - at(59.4), 60, 520, .62, 1.5), -32); bed(80, 420, env(61.6, 62.6, 77, 79.5), -52)
g = env(62.45, 63.6, 67.2, 68.4); bed(28, 130, g, -28, .5); bed(160, 900, g * (.4 + .6 * (np.sin(TAU * 3.3 * t) > .3)), -45, 1); L_ = at(68.45); add(L_, room(boom(44, 2.6), 3.2, .6), -20); add(L_ + .04, room(boom(92, .9), 2, .5), -27); add(L_ + .16, room(creak(1.7, 74), 2.6, .5), -36)
for f in (523, 659, 784, 1046): add(L_ + .5 + rng.uniform(0, .25), room(chime(f, 2.8), 3, .6), -42, rng.uniform(-.5, .5))
for k in range(130): # murmurs from the frames
    T0 = rng.uniform(61.5, 76.5); n = rng.integers(3, 9); v = rng.uniform(-51, -43); pan = rng.uniform(-.95, .95); s = at(T0); f1 = rng.uniform(350, 800); f2 = rng.uniform(1300, 2600)
    for j in range(n): q = tt(rng.uniform(.07, .17)); x = band(len(q), f1 * .8, f1 * 1.25) * .8 + band(len(q), f2 * .85, f2 * 1.2) * .7 + band(len(q), 3500, 7500) * .25 * (rng.random() < .4); add(s, x * np.sin(np.pi * q / q[-1]), v, pan); s += q[-1] + rng.uniform(.01, .08); f1 *= rng.uniform(.8, 1.25); f2 *= rng.uniform(.85, 1.18)
# ---- the star room
bed(60, 300, env(78, 80.5, 92.8, 94), -50)
for k in range(28): add(at(79.5 + k * .5), room(chime(2100 if k % 4 else 1650, .12), 1.8, .5), -50 + rng.uniform(-2, 2), -.3) # clockwork
for k in range(46): add(at(rng.uniform(79.5, 92)), room(chime(rng.choice([784, 988, 1175, 1568, 1760, 2349]), 2.6), 3, .6), rng.uniform(-54, -47), rng.uniform(-.8, .8))
for f in (587, 880, 1175, 1760): add(at(86.6) + rng.uniform(0, .5), room(chime(f, 3.4), 3.4, .6), -43, .2) # the stag lights up
# ---- the owl, the window, the open air
BE = lambda u: .12 + .78 * ss(94.3, 95.0, u) - .30 * ss(99, 101, u)
for k in range(17): u = 94.35 + k / 2.15; far = 0 if u < 98 else (u - 98) * 7; a = float(BE(u)); (a > .3 and add(at(u), room(flap(a), 1.6, .25 if u < 94 else .02), -31 - far, .25 * (-1) ** k * max(0, 1 - (u - 94.3) / 3)))
add(at(90.6), room(creak(2.0, 118), 2.6, .5), -38); add(at(90.55), room(boom(120, .5), 1.8, .5), -36); w_ = env(91.6, 95, 109.4, 112.4); bed(70, 600, w_, -36.5); bed(400, 2200, env(93.2, 95.4, 103, 110) , -46); add(at(93.2), rush(2.0, 90, 1200, .5, 1.6), -31)
for k in range(34): T0 = 97.4 + 13.2 * (k / 34) ** .9; add(at(T0) + rng.uniform(0, .3), room(chime(rng.choice([659, 988, 1318, 1976]), 3.2), 3.8, .7), rng.uniform(-55, -48) - 3 * ss(106, 111, T0), rng.uniform(-.85, .85)) # lanterns let go
fx *= (1 - ss(END - 1.6, END - .05, t))[:, None]; out = score + fx; out *= (1 - ss(END - .8, END - .02, t))[:, None]; pk = abs(out).max(); print('peak %.2f' % pk); B_ = 480; q = np.abs(out).max(1); q = np.pad(q, (0, -len(q) % B_)).reshape(-1, B_).max(1); g_ = np.minimum(1, .90 / np.maximum(q, 1e-6)); g_ = np.array([g_[max(0, i - 22):i + 23].min() for i in range(len(g_))]); w_ = np.hanning(43); g_ = np.convolve(np.pad(g_, 21, 'edge'), w_ / w_.sum(), 'valid'); out *= np.interp(np.arange(N), (np.arange(len(g_)) + .5) * B_, g_)[:, None]; print('after the leveller %.2f' % abs(out).max()) # the loudest moments are held back gently, so nothing clips
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', '-', '-c:a', 'flac', '-sample_fmt', 's16', sys.argv[2]], input=out.astype(np.float32).tobytes(), check=True)
for a in range(42, int(END), 4): i = slice(a * R, (a + 4) * R); print('%d s: score %.0f effects %.0f' % (a, *(20 * np.log10(np.sqrt((q[i] ** 2).mean()) + 1e-9) for q in (score, fx))), end=' | ')
print()
