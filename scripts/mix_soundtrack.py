#!/usr/bin/env python3
"""Lay an outside soundtrack under ZERO HOUR, cut so its hits land on the picture.
   mix_soundtrack.py <soundtrack.wav 48k stereo> <effects.wav from './zerohour effects'> <out.wav>
The soundtrack itself is not part of this project."""
import sys, wave, numpy as np
SR = 48000; N = 120 * SR
def load(p):
    w = wave.open(p); b = w.getsampwidth(); d = w.readframes(w.getnframes())
    if b == 2: a = np.frombuffer(d, np.int16).astype(np.float32) / 32768
    else:
        u = np.frombuffer(d, np.uint8).reshape(-1, 3).astype(np.int32); a = ((u[:, 0] << 8 | u[:, 1] << 16 | u[:, 2] << 24) >> 8).astype(np.float32) / 8388608
    assert w.getframerate() == SR and w.getnchannels() == 2; return a.reshape(-1, 2)
trk, fx = load(sys.argv[1]), load(sys.argv[2])[:N]
t = np.arange(N) / SR
sm = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
# (film start, film end, track time minus film time, fade-in, fade-out); fades are equal power and overlap
CUT1, CUT2 = 9.55, 22.05 + 3.05
SEG = [(0.0,            CUT1 + 1.4,    0.0,           0.0, 1.4),   # hit 1 on the first frame
       (CUT1,           CUT2 + 1.4,   -3.05,          1.4, 1.4),   # hit 2 at 15.25: the clock reaches zero, lights fail
       (CUT2,           47.8,         -5.66,          1.4, 3.0),   # hit 3 at 30.46: lightning.  hit 4 at 43.06: the reactor ring passes
       (44.8,           120.0,        50.66,          3.0, 0.0)]   # breakers at 48.4, then the big hit at 57.65: the Spire lights
m = np.zeros((N, 2), np.float32)
for a, b, off, fi, fo in SEG:
    i0, i1 = int(a * SR), min(N, int(b * SR)); j0 = int(round((a + off) * SR)); s = trk[j0:j0 + i1 - i0].copy(); x = np.arange(len(s)) / SR; L = len(s) / SR
    g = np.ones(len(s), np.float32)
    if fi: g *= np.sin(np.clip(x / fi, 0, 1) * np.pi / 2)
    if fo: g *= np.sin(np.clip((L - x) / fo, 0, 1) * np.pi / 2)
    m[i0:i0 + len(s)] += s * g[:, None]
# the quiet first half: more presence above the rumble, so it is heard on small speakers too
f = np.fft.rfftfreq(N, 1 / SR); hs = 1 / (1 + (170 / np.maximum(f, 1)) ** 4)
hi = np.stack([np.fft.irfft(np.fft.rfft(m[:, c]) * hs, N) for c in (0, 1)], 1).astype(np.float32)
m += hi * (0.8 * (1 - sm(55.5, 57.4, t)))[:, None]
# levelling: lift the quiet passages, hold the loud ones back, always ducking just ahead of a hit
h = 480; e = np.sqrt((m.reshape(-1, h, 2) ** 2).mean((1, 2)) + 1e-10); k = 60
pw = np.convolve(np.pad(e ** 2, k, 'edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid'); lv = 10 * np.log10(pw)
want = np.clip(-13 + (lv + 13) * .64 - lv, -4, 12)
W = 45; want = np.array([want[max(0, i - 12):i + W].min() for i in range(len(want))]); q = np.hanning(91); q /= q.sum(); want = np.convolve(np.pad(want, 45, 'edge'), q, 'valid')
m *= (10 ** (np.interp(t, (np.arange(len(want)) + .5) * h / SR, want) / 20))[:, None]
# effects level through the film: present in the quiet scenes, tucked under the music later
fg = np.interp(t, [0, 14.5, 15.5, 19, 21, 34.5, 36, 56.5, 57.6, 69, 71, 74, 76, 99, 108, 112], [.55, .55, .85, .9, 1.0, 1.0, .9, .95, .6, .5, .30, .30, .4, .35, .12, 0])
x = m + fx * fg[:, None]
x *= (sm(0, .015, t) * (1 - sm(118.1, 119.95, t)))[:, None]
# look-ahead limiter
c = .84; pk = np.abs(x).max(1); need = np.minimum(1, c / np.maximum(pk, 1e-6)); B = 48; nb = need.reshape(-1, B).min(1); LA = 6
nb = np.array([nb[max(0, i - 1):i + LA].min() for i in range(len(nb))]); g = np.empty(len(nb)); cur = 1.
for i, v in enumerate(nb): cur = v if v < cur else cur + (v - cur) * .012; g[i] = cur
g = np.convolve(np.pad(g, (3, 3), 'edge'), np.ones(7) / 7, 'valid'); G = np.interp(np.arange(N), (np.arange(len(g)) + .5) * B, g); x = np.clip(x * np.minimum(G, 1)[:, None], -.89, .89)
print('most limiting %.1f dB' % (20 * np.log10(G.min())))
w = wave.open(sys.argv[3], 'wb'); w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR); v = np.round(x * 8388607).astype(np.int32).reshape(-1); o = np.empty((len(v), 3), np.uint8); o[:, 0] = v & 255; o[:, 1] = (v >> 8) & 255; o[:, 2] = (v >> 16) & 255; w.writeframes(o.tobytes())
