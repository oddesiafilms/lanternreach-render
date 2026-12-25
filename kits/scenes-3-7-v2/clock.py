# picture number -> the scene's clock. In the library the lens takes its time: it glides in, slows without ever stopping, and goes down the well at an easy pace. Everything after the library comes EXTRA pictures later than the scene's own clock would have it
import numpy as np
EXTRA = 258 # 8.6 s, eight beats of the score
P0, P1 = 33.6, 60.6; S0, S1 = 33.6, (1658 + EXTRA) / 30 + P1 - 59.0 # scene time and film second (after the hall begins) where the lens leaves the common clock and comes back to it
RT = ((33.6, 1), (34.3, .97), (35.0, .50), (35.5, .28), (36.2, .34), (37.0, .46), (37.9, .56), (39.2, .54), (40.6, .55), (42.2, .66), (44.2, .72), (47., .92), (50., .92), (52., .78), (54., .62), (56., .64), (57., .66), (58., .80), (59.2, .95), (60.6, 1))
def soft(x, w): k = np.hanning(int(w / DT) | 1); k /= k.sum(); return np.convolve(np.pad(x, len(k) // 2, 'edge'), k, 'valid')
DT = .001; _T = np.arange(P0, P1 + DT / 2, DT); _r = soft(np.interp(_T, *np.array(RT).T), 1.0)
def _span(k): q = 1 / (1 - k * (1 - _r)); return np.concatenate([[0], np.cumsum((q[:-1] + q[1:]) / 2 * DT)])
_a, _b = .3, 1.5
for _ in range(50): _k = (_a + _b) / 2; _a, _b = (_k, _b) if _span(_k)[-1] < S1 - S0 else (_a, _k)
_c = _span(_k); _s = np.arange(S0, S1 + DT / 2, DT); _lens = np.interp(_s - S0, _c * (S1 - S0) / _c[-1], _T)
_q = np.gradient(_lens, DT); _q = soft(_q, 5.); _w = np.concatenate([[0], np.cumsum((_q[:-1] + _q[1:]) / 2 * DT)]); _w = P0 + _w * (P1 - P0) / _w[-1]; _e = np.clip((_s - S0) / 1.5, 0, 1) * np.clip((S1 - _s) / 4, 0, 1); _e = _e * _e * (3 - 2 * _e); _world = _lens + (_w - _lens) * _e # the room follows the same pace, only smoother
def _map(s, tab): return s if s <= S0 else float(np.interp(s, _s, tab)) if s < S1 else P1 + s - S1
def world(n): s = n / 30; h = .004; return _map(s, _world), (_map(s + h, _world) - _map(s - h, _world)) / (2 * h) # time, and how fast it runs
def lens(n): s = n / 30; h = .004; return _map(s, _lens), (_map(s + h, _lens) - _map(s - h, _lens)) / (2 * h)
def when(T): # film second (after the hall begins) at which the scene's clock shows T
    T = np.asarray(T, float); return np.where(T <= P0, T, np.where(T >= P1, S1 + T - P1, np.interp(T, _world, _s)))
if __name__ == '__main__':
    print('strength %.3f' % _k)
    for n in list(range(1000, 1300, 20)) + list(range(1300, 1980, 40)): print(n, 'lens %.2f x%.2f   room %.2f x%.2f' % (*lens(n), *world(n)))
