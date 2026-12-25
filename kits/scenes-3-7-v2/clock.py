# picture number -> the scene's clock. In the library the lens has a clock of its own: it hovers at the railing for a second and a half while everything else goes on
import numpy as np
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
DT = .001; S0, S1, P0, P1 = 34.2, 1658 / 30, 34.2, 59.0; HOLD0, HOLD1 = 35.34, 36.84 # film seconds after the hall begins: the lens stands still from HOLD0 to HOLD1
_s = np.arange(S0, S1 + DT / 2, DT)
def _rate(v): return 1 + (.03 - 1) * ss(34.72, HOLD0, _s) + (v - .03) * ss(HOLD1, HOLD1 + 1.15, _s) + (1 - v) * ss(S1 - 1.2, S1, _s)
_a, _b = 1., 2.
for _ in range(50): _v = (_a + _b) / 2; _a, _b = (_v, _b) if P0 + (_rate(_v) * DT).sum() < P1 else (_a, _v)
V = (_a + _b) / 2; _r = _rate(V); _lens = P0 + np.concatenate([[0], np.cumsum((_r[:-1] + _r[1:]) / 2 * DT)]); _lens = P0 + (_lens - P0) * (P1 - P0) / (_lens[-1] - P0)
_c = np.clip(_s, 34.72, HOLD1 + 1.15); _ahead = np.interp(_c, _s, _s - _lens); _world = _lens + _ahead * (1 - ss(HOLD1 + 1.15, HOLD1 + 13.5, _s)) # how far the room runs ahead of the lens, made good on the way down
def _map(s, tab): return s if s <= S0 else float(np.interp(s, _s, tab)) if s < S1 else P1 + s - S1
def world(n): s = n / 30; h = .004; return _map(s, _world), (_map(s + h, _world) - _map(s - h, _world)) / (2 * h) # time, and how fast it runs
def lens(n): s = n / 30; h = .004; return _map(s, _lens), (_map(s + h, _lens) - _map(s - h, _lens)) / (2 * h)
def when(T): # film second (after the hall begins) at which the scene's clock shows T
    T = np.asarray(T, float); return np.where(T <= P0, T, np.where(T >= P1, S1 + T - P1, np.interp(T, _world, _s)))
if __name__ == '__main__':
    print('speed on the way down %.3f' % V)
    for n in list(range(1026, 1160, 9)) + [1300, 1450, 1560, 1596, 1610, 1640, 1658, 1700]: print(n, 'lens %.2f x%.2f   room %.2f x%.2f' % (*lens(n), *world(n)))
