# ปีกข้างขวา: แขนหุ้มขนเป็นขอบหน้ามน + ขนบิน 10+12+3 + ขนคลุมเป็นแถวปลายมนยกขึ้น
import sys, os, math, numpy as np; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import *
import rig as R
UP = nrm(A(-.6, -.2, .75))      # ด้านบนของปีก
def vane(root, d, side, L, W, lift, camber, tip, bend=0., roof=.16, kind='flight', n_=8):      # ใบขน → จุด หน้า uv
    d = nrm(d); s = nrm(side - d * (side @ d)); n = nrm(np.cross(s, d)); n = n if n @ UP > 0 else -n; s = s if s @ A(*side) > 0 else -s; t = np.linspace(0, 1, n_ + 1)
    if kind == 'flight': w = W * np.interp(t, [0, .12, .45, .72, .88, .96, 1], [.30, .78, 1., .86, .62, .36, .04])
    else: w = W * np.interp(t, [0, .18, .46, .70, .87, 1], [.50, .90, 1., .84, .54, .04])
    C = root + d * (t * L)[:, None] + n * (lift + camber * L * np.sin(math.pi * t) * .6 + tip * t * t)[:, None] + nrm(A(0, 0, -1) + d * d[2]) * (bend * L * t * t)[:, None]
    V = np.stack([C + (s + n * roof) * (w * .5)[:, None] - n * (w * .06)[:, None], C + n * .006, C - (s + n * roof) * (w * .5)[:, None] - n * (w * .06)[:, None]], 1).reshape(-1, 3)
    F = np.array([f for i in range(n_) for j in range(2) for a in [i * 3 + j] for f in ((a, a + 1, a + 4), (a, a + 4, a + 3))])
    if np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]).sum(0) @ n < 0: F = F[:, ::-1]
    uv = np.array([[j / 2, ti] for ti in t for j in range(3)])
    return V, F, uv
def low(q):      # ตัวเบา 5 สามเหลี่ยม: คงปลายแหลม
    V, F, uv = q; n_ = len(V) // 3 - 1; k = [0, round(n_ * .5), n_ - 1]; ix = [i * 3 + j for i in k for j in (0, 2)] + [n_ * 3 + 1]; v = V[ix]; u = uv[ix]
    f = np.array([[0, 1, 3], [0, 3, 2], [2, 3, 5], [2, 5, 4], [4, 5, 6]]); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]).sum(0)
    if np.cross(v[1] - v[0], v[3] - v[0]) @ n < 0: f = f[:, ::-1]
    return v, f, u
def smooth_w(u, names):      # ผสมกลุ่มข้างเคียง: u 0..1 ตามกลุ่ม
    n = len(names); x = min(max(u * n - .5, 0), n - 1); i = int(min(x, n - 2)); t = x - i; t = t * t * (3 - 2 * t); return {names[i]: 1 - t, names[i + 1]: t}
def wing():      # → รายการ dict(h=(V,F,uv), l=…, strip, w=น้ำหนักต่อขน/ต่อจุด, t, cell)
    rng = np.random.default_rng(3); S, E, Wr, H = R.WB; out = []; path = R.path
    def add(q, strip, w, lq=True, ql=None): out.append(dict(h=q, l=ql if ql is not None else (low(q) if lq else None), strip=strip, w=w))
    hand = R.HAND; fore = R.FORE
    for i in range(10):      # ขนปลายปีก
        u = i / 9; root = path(hand, 1 - u); L = np.interp(u, [0, .2, .45, 1], [.95, 1.45, 1.60, 1.22]) * (1.07 if i % 2 else .93) * rng.uniform(.97, 1.03)
        k = dict(smooth_w(1 - u, ['pri4.R', 'pri3.R', 'pri2.R', 'pri1.R'][::-1])); k = smooth_w(1 - u, ['pri1.R', 'pri2.R', 'pri3.R', 'pri4.R'])
        add(vane(root, nrm(path(R.PD, u)), H - Wr, L, .185, -.004 * i, .05, 0, .13), 'out' if i >= 1 and i <= 3 else 'pri', k)
    for i in range(12):      # ขนโคนปีก
        u = (i + .5) / 12; root = path(fore, u); d = nrm(path(R.SD, u)); L = np.interp(u, [0, .5, 1], [1.08, .88, .62])
        add(vane(root, d, E - Wr, L, .19, -.048 - .002 * i, .05, 0, .05), 'sec', mixw1(smooth_w(u, ['sec1.R', 'sec2.R', 'sec3.R']), 1))
    for i, (u, L) in enumerate(((.25, .80), (.55, .70), (.85, .55))):
        add(vane(E * (1 - u) + S * u, A(-.06 * i, -1, -.12 - .1 * i), E - S, L, .20, -.02, .05, 0), 'sca', {'scapf.R': .7, 'wing1.R': .3})
    arm = [S, E, (E + Wr) / 2 + A(0, -.03, 0), Wr, Wr * .45 + H * .55, H]; back = [A(*p) for p in ((.02, -.95, -.30), (.40, -.89, -.20), (.56, -.82, .02), (.66, -.73, .20), (.66, -.62, .42), (.48, -.45, .75))]
    seglen = np.r_[0, np.cumsum([np.linalg.norm(arm[i + 1] - arm[i]) for i in range(5)])]
    def armw(u):      # น้ำหนักตามตำแหน่งบนแขน (u 0..1)
        s = np.atleast_1d(np.interp(u, np.linspace(0, 1, 6), seglen)); return R.chainw(s, [-9, seglen[1], seglen[3], 9], ['wing1.R', 'wing2.R', 'wing3.R'], [0, .14, .14, 0])
    def cw(u):      # ขนคลุม: ตามแขน ผสมกลุ่มขนบินใต้มัน
        a = {k: float(v[0]) for k, v in armw(u).items()}
        if .25 < u < .62: g = smooth_w((.62 - u) / .37, ['sec1.R', 'sec2.R', 'sec3.R'])
        elif u >= .62: g = smooth_w((u - .62) / .38, ['pri4.R', 'pri3.R', 'pri2.R', 'pri1.R'])
        else: g = {'scapf.R': 1}
        return mixw1(a, .8, g, .2)
    rows = ((1, .60, 24, .036, .07, .07, .125), (1, .41, 24, .054, .03, .05, .108), (1, .26, 22, .022, .0, .006, .095), (-1, .40, 18, .042, .07, .05, .135), (-1, .23, 17, .024, .0, .006, .11))
    for r, (side, frac, n, off, tipk, tipu, Wc) in enumerate(rows):
        for i in range(n):
            u = (i + .5 * (r % 2) + .2) / n; root = path(arm, u); d = nrm(path(back, u)); Lf = np.interp(u, [0, .2, .45, .65, .85, 1], [.90, 1.15, 1.10, 1.20, 1.0, .55]); tg = nrm(path(arm, min(u + .08, 1)) - path(arm, max(u - .08, 0))); nn = nrm(np.cross(tg, d)); nn = nn if nn @ UP > 0 else -nn
            lead = r in (2, 4); thin = np.interp(u, [0, .2, .42, .65, .85, 1], [.14, .11, .085, .072, .045, .006]) * np.interp(u, [0, .2, .6, 1], [1, .82, .70, .70]); q = vane(root + nn * side * min(off, thin * (.25 if lead else (.45, .65)[r in (1, 3)])) - d * .02, d + nn * side * (.006 if lead else .025), tg, Lf * frac * rng.uniform(.92, 1.08), Wc, 0, .012 if lead else .032, side * (.002 if lead else .006 + .012 * tipk), 0, .14, 'cov', 6)
            add(q, 'lead' if lead else 'top' if side > 0 else 'cov', cw(u), lq=(r in (0, 3) and i % 2 == 0))
            if r in (0, 3) and i % 2 == 0: V, F, uv = out[-1]['l']; c = V[:6].reshape(3, 2, 3); m = c.mean(1, keepdims=True); out[-1]['l'] = (np.r_[(m + (c - m) * 1.7).reshape(-1, 3), V[6:]], F, uv)
    # แขน: ท่อขอบหน้ามนปิด
    t = np.linspace(0, 1, 25); C = np.array([path(arm, u) for u in t]); tg = nrm(np.gradient(C, axis=0)); D = nrm(np.array([path(back, u) for u in t])); D = nrm(D - tg * (D * tg).sum(1)[:, None]); N = nrm(np.cross(tg, D)); N *= np.sign(N @ UP)[:, None]
    rr = np.interp(t, [0, .2, .42, .65, .85, 1], [.14, .11, .085, .072, .045, .006]) * np.interp(t, [0, .2, .6, 1], [1, .82, .70, .70])
    def tubem(nu, nv):
        ii = np.round(np.linspace(0, 24, nu + 1)).astype(int); ang = np.linspace(0, TAU, nv + 1)
        V = np.concatenate([C[i] - D[i] * rr[i] * .25 + D[i] * (-np.cos(ang) * rr[i] * np.where(np.cos(ang) < 0, 1.9, 1.0))[:, None] + N[i] * (np.sin(ang) * rr[i] * .95)[:, None] for i in ii])
        F = np.array([f for i in range(nu) for j in range(nv) for a in [i * (nv + 1) + j] for f in ((a, a + 1, a + nv + 2), (a, a + nv + 2, a + nv + 1))]); Cn = np.repeat(C[ii], nv + 1, 0); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if (n * (V[F].mean(1) - Cn[F].mean(1))).sum() < 0: F = F[:, ::-1]
        uv = np.array([[i / 24, j / nv] for i in ii for j in range(nv + 1)]); return V, F, uv
    q, ql = tubem(24, 12), tubem(8, 4); uu = q[2][:, 0]; aw = armw(uu); aw_l = armw(ql[2][:, 0]); out.append(dict(h=q, l=ql, strip='arm', w=aw, wl=aw_l, vert=True))
    return out
def mixw1(a, ka, b=None, kb=0):
    W = {k: v * ka for k, v in a.items()}
    for k, v in (b or {}).items(): W[k] = W.get(k, 0) + v * kb
    return W
