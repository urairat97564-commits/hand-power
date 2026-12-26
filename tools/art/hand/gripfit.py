# หาท่ากำไม้คฑาที่พอดีไม้ของแต่ละตัว: นิ้วแต่ละท่อนแตะผิวไม้ (ไม่จม ไม่ลอย) → ตัวเลขใส่เกม
import numpy as np, json
from spec import *; from rig import frames, skin
RS = [1.55, 1.67, 1.2, 2.25, 1.85]; out = []
for c in range(5):
    h = Hand(c); Z = np.load(f'o/cache{c}1.npz'); P = Z['P']; R = RS[c]; best = None
    for y0 in np.arange(6.2, 7.9, .2):
        m = (abs(P[:, 0]) < 2.4 * h.W) & (P[:, 1] > y0 - 2) & (P[:, 1] < y0 + 1.4) & (P[:, 2] > 0); z0 = (P[m, 2] + np.sqrt(np.maximum(R * R - (P[m, 1] - y0) ** 2, 0)) * (abs(P[m, 1] - y0) < R)).max() - .12
        F = []; E = 0
        for i in range(4):
            f = h.D[i]
            def cost(a):
                q = [[0, 0, 0, 0]] * 4; q[i] = [*a, [-.02, 0, .02, .05][i]]; C, X, _ = frames(h, (q, .6))[i]; s = np.linspace(0, 14, 57); k = np.minimum(s.astype(int), 13); t = (s - k)[:, None]; X = X[k] * (1 - t) + X[k + 1] * t; S = np.interp(s, range(15), f.S); r = np.interp(S, f.sJ, f.r); d = np.hypot(X[:, 1] - y0, X[:, 2] - z0) - R - r * .93
                e = 0
                for j in range(3): u = (S >= f.sJ[j] + (1.2 if j == 0 else 0)) & (S <= f.sJ[j + 1]); g = d[u].min(); e += g * g * (6 if g < 0 else 1)
                pp = np.interp(0, [0], [0]); return e + .02 * ((a[0] - 1.1) ** 2 + (a[1] - 1.35) ** 2 + (a[2] - .8) ** 2)
            a = np.array([1.1, 1.3, .8]); st = .3; v = cost(a)
            while st > .008:
                ok = False
                for n in range(3):
                    for g in (st, -st):
                        b = a.copy(); b[n] = np.clip(b[n] + g, [.2, .2, .1][n], [1.55, 1.75, 1.3][n]); w = cost(b)
                        if w < v - 1e-7: a, v, ok = b, w, True
                if not ok: st /= 2
            F.append([round(float(x), 2) for x in a] + [[-.02, 0, .02, .04][i]]); E += v
        if best is None or E < best[0]: best = (E, y0, z0, F)
    E, y0, z0, F = best
    T = []
    for th in np.arange(.2, 1.06, .05):      # โป้ง: ใกล้ไม้หรือพาดนิ้วที่สุดแบบไม่จม
        C, X, _ = frames(h, (F, th))[4]; r = np.interp(h.D[4].S, h.D[4].sJ, h.D[4].r); d = (np.hypot(X[:, 1] - y0, X[:, 2] - z0) - R - r * .95)[5:].min(); o = frames(h, (F, th)); w = min((np.linalg.norm(X[6:, None] - o[i][1][None, 4:], axis=2) - r[6:, None] - np.interp(h.D[i].S, h.D[i].sJ, h.D[i].r)[None, 4:]).min() for i in (0, 1)); T.append((max(0, -d) * 3 + max(0, -w - .15) * 2 + max(0, d) * .5, round(float(th), 2), round(float(d), 2), round(float(w), 2)))
    t = min(T); print(c, 'คลาด', round(E, 3), 'y', round(y0, 2), 'z', round(float(z0), 2), F, 'โป้ง', t, flush=True); out.append(dict(y=round(float(y0), 2), z=round(float(z0), 2), f=F, th=t[1], R=R))
json.dump(out, open('grip.json', 'w'))
