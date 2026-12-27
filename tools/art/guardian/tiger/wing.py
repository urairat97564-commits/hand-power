# ปีกข้างขวา: แขนหุ้มขนเป็นขอบหน้ามน + ขนบิน 10+12+3 + ขนคลุมเป็นแถวปลายมนยกขึ้น
import sys, os, math, numpy as np; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import *
import rig as R
from fur import lockmesh, softn, lowlock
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
        if r in (2, 4): continue      # แถวขอบหน้าเดิม แทนด้วยใบขนบนแขน
        for i in range(n):
            u = (i + .5 * (r % 2) + .2) / n; root = path(arm, u); d = nrm(path(back, u)); Lf = np.interp(u, [0, .2, .45, .65, .85, 1], [.90, 1.15, 1.10, 1.20, 1.0, .55]); tg = nrm(path(arm, min(u + .08, 1)) - path(arm, max(u - .08, 0))); nn = nrm(np.cross(tg, d)); nn = nn if nn @ UP > 0 else -nn
            lead = r in (2, 4); thin = np.interp(u, [0, .2, .42, .65, .85, 1], [.14, .11, .085, .072, .045, .006]) * np.interp(u, [0, .2, .6, 1], [1, .82, .70, .70]); q = vane(root + nn * side * min(off, thin * (.25 if lead else (.45, .65)[r in (1, 3)])) - d * .02, d + nn * side * (.006 if lead else .025), tg, Lf * frac * rng.uniform(.92, 1.08), Wc, 0, .012 if lead else .032, side * (.002 if lead else .006 + .012 * tipk), 0, .14, 'cov', 6)
            add(q, 'lead' if lead else 'top' if side > 0 else 'cov', cw(u), lq=(r in (0, 3) and i % 2 == 0))
            if r in (0, 3) and i % 2 == 0: V, F, uv = out[-1]['l']; c = V[:6].reshape(3, 2, 3); m = c.mean(1, keepdims=True); out[-1]['l'] = (np.r_[(m + (c - m) * 1.7).reshape(-1, 3), V[6:]], F, uv)
    # แขน: ท่อขอบหน้ามนปิด
    t = np.linspace(0, 1, 25); C = np.array([path(arm, u) for u in t]); tg = nrm(np.gradient(C, axis=0)); D = nrm(np.array([path(back, u) for u in t])); D = nrm(D - tg * (D * tg).sum(1)[:, None]); N = nrm(np.cross(tg, D)); N *= np.sign(N @ UP)[:, None]
    rr = np.interp(t, [0, .2, .42, .65, .85, 1], [.14, .11, .085, .072, .045, .006]) * np.interp(t, [0, .2, .6, 1], [1, .82, .70, .70])
    def tubem(nu, nv, k=1., back=1.9):
        ii = np.round(np.linspace(0, 24, nu + 1)).astype(int); ang = np.linspace(0, TAU, nv + 1)
        V = np.concatenate([C[i] + D[i] * (-np.cos(ang) * rr[i] * k * np.where(np.cos(ang) < 0, back, 1.0))[:, None] + N[i] * (np.sin(ang) * rr[i] * k * .95)[:, None] for i in ii])
        F = np.array([f for i in range(nu) for j in range(nv) for a in [i * (nv + 1) + j] for f in ((a, a + 1, a + nv + 2), (a, a + nv + 2, a + nv + 1))]); Cn = np.repeat(C[ii], nv + 1, 0); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if (n * (V[F].mean(1) - Cn[F].mean(1))).sum() < 0: F = F[:, ::-1]
        uv = np.array([[i / 24, j / nv] for i in ii for j in range(nv + 1)]); return V, F, uv
    def sleeve(nu, fr, h=-.003):      # ปลอกขาวตัวละเอียด: หน้าตัดตรงกับแนวผิวใบขน (feathers.surf) ลึกลงไป 3 มม. ด้านหลังปิดแบน → ไม่มีร่องลอดใต้ใบ
        ii = np.round(np.linspace(0, 24, nu + 1)).astype(int); nv = len(fr); V = []
        for i in ii:
            r = max(rr[i], .012); o = max(r + h, r * .6); o95 = max(r * .95 + h, r * .55); qq = r * math.pi / 2
            for j in range(nv + 1):
                a = fr[j % nv] * qq; g = 1 if a >= 0 else -1; a = abs(a)
                V.append(C[i] - D[i] * math.cos(a / r) * o + N[i] * g * math.sin(a / r) * o95 if a <= qq else C[i] + D[i] * (a - qq) + N[i] * g * o95)
        V = np.array(V); F = np.array([f for i in range(nu) for j in range(nv) for a in [i * (nv + 1) + j] for f in ((a, a + 1, a + nv + 2), (a, a + nv + 2, a + nv + 1))]); Cn = np.repeat(C[ii] + D[ii] * rr[ii][:, None] * .2, nv + 1, 0); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if (n * (V[F].mean(1) - Cn[F].mean(1))).sum() < 0: F = F[:, ::-1]
        return V, F, np.array([[i / 24, j / nv] for i in ii for j in range(nv + 1)])
    q, ql = sleeve(24, (-2.0, -1.6, -1.2, -.9, -.6, -.3, 0, .3, .6, .9, 1.2, 1.7)), tubem(8, 4, .9, 1.3);      # ปลอกรองใต้ใบขน
    uu = q[2][:, 0]; aw = armw(uu); aw_l = armw(ql[2][:, 0]); out.append(dict(h=q, l=ql, strip='arm', w=aw, wl=aw_l, vert=True))
    feathers(add, out, arm, seglen, armw)
    return out
def feathers(add, out, arm, seglen, armw):      # ใบขนเล็ก 5 แถวหุ้มแขน (บน 2, ขอบหน้า 1, ล่าง 2) + ปอยใหญ่ที่หัวไหล่
    rng = np.random.default_rng(17); U = np.linspace(0, 1, 201); Cs = np.array([R.path(arm, u) for u in U]); sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Cs, axis=0), axis=1))]
    back = [A(*p) for p in ((.02, -.95, -.30), (.40, -.89, -.20), (.56, -.82, .02), (.66, -.73, .20), (.66, -.62, .42), (.48, -.45, .75))]; Ds = np.array([nrm(R.path(back, u)) for u in U]); Tg = nrm(np.gradient(Cs, axis=0)); Ds = nrm(Ds - Tg * (Ds * Tg).sum(1)[:, None]); Ns = nrm(np.cross(Tg, Ds)); Ns *= np.sign(Ns @ UP)[:, None]
    rad = np.interp(U, [0, .2, .42, .65, .85, 1], [.14, .11, .085, .072, .045, .006]) * np.interp(U, [0, .2, .6, 1], [1, .82, .70, .70]); ip = lambda X, s: np.array([np.interp(s, sl, X[:, i]) for i in range(3)])
    smax = seglen[3] + .14; wrist = seglen[3]
    def surf(s, a, h):      # จุดบนผิวหุ้มแขน: a = ระยะโค้งจากขอบหน้า (+ บน, − ล่าง)
        s = min(max(s, 0), sl[-1]); r = max(np.interp(s, sl, rad), .035); c, d, n = ip(Cs, s), nrm(ip(Ds, s)), nrm(ip(Ns, s)); g = 1 if a >= 0 else -1; a = abs(a); q = r * math.pi / 2
        if a <= q: ph = a / r; return c - d * math.cos(ph) * (r + h) + n * g * math.sin(ph) * (r * .95 + h)
        return c + d * (a - q) + n * g * (r * .95 + h)
    def blade(s0, a0, g, h0, L, W, th, lift, ts, hw, under=True, cup=.0012):
        V = []; uv = []; N = []
        def pt(t, q, dh):
            p, qq = t * L, q * W; s_, a_, h_ = s0 + p * math.sin(th) + qq * math.cos(th), a0 + g * (p * math.cos(th) - qq * math.sin(th)), h0 + p * math.sin(lift); N.append(nrm(surf(s_, a_, h_ + .03) - surf(s_, a_, h_))); return surf(s_, a_, h_ + dh)      # แนวผิว = ผิวหุ้มแขน (เรียบนุ่ม ไม่เป็นปุ่ม)
        n = len(ts) - 1
        for i in range(n):
            for j, m in enumerate((-1, 0, 1)): V.append(pt(ts[i], m * hw[i], cup if m == 0 else 0)); uv.append((j / 2, ts[i]))
        V.append(pt(1., 0, 0)); uv.append((.5, 1.)); tip = len(V) - 1; bm = []
        for i in range(n): bm.append(len(V)); V.append(pt(ts[i], 0, -.0022)); uv.append((.5, ts[i]))
        F = []
        for i in range(n - 1):
            a, b = i * 3, i * 3 + 3
            F += [(a, a + 1, b + 1), (a, b + 1, b), (a + 1, a + 2, b + 2), (a + 1, b + 2, b + 1)]
        a = (n - 1) * 3; F += [(a, a + 1, tip), (a + 1, a + 2, tip)]; top = len(F)
        if not under:      # มีปลอกขาวรองข้างใต้ ไม่ต้องมีหน้าล่าง
            V = np.array(V[:tip + 1]); F = np.array(F); N = np.array(N[:tip + 1]); d = (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * N[F].mean(1)).sum(1); F[d < 0] = F[d < 0][:, ::-1]
            return (V, F, np.array(uv[:tip + 1], float)), N
        for i in range(n - 1):
            a, b = i * 3, i * 3 + 3; F += [(a, bm[i + 1], bm[i]), (a, b, bm[i + 1]), (bm[i], bm[i + 1], b + 2), (bm[i], b + 2, a + 2)]
        a = (n - 1) * 3; F += [(a, tip, bm[-1]), (bm[-1], tip, a + 2)]
        V = np.array(V); F = np.array(F); N = np.array(N)
        d = (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * N[F].mean(1)).sum(1); flip = np.where(np.arange(len(F)) < top, d < 0, d > 0); F[flip] = F[flip][:, ::-1]      # หน้าบนหันออก หน้าล่างหันเข้า
        uv = np.array(uv, float); used = np.unique(F[top:]); re = np.arange(len(V)); re[used] = len(V) + np.arange(len(used)); F = F.copy(); F[top:] = re[F[top:]]      # หน้าล่างใช้จุดของตัวเอง เส้นตั้งฉากชี้เข้าใน (ไม่ดำเมื่อมองลอดช่อง)
        return (np.vstack([V, V[used]]), F, np.vstack([uv, uv[used]])), np.vstack([N, -N[used]])
    def wt(s): return {k: float(v[0]) for k, v in armw(float(np.clip(s / sl[-1], 0, 1))).items()}
    # เกล็ดขนใบเรียวซ้อนแบบกระเบื้อง: แกนยาวไปตามแขน ปลายชี้ข้อมือ เฉียงไปขอบหลัง ~20° · 9 แถวครึ่งหน้า + 3 แถวท้ายอุดร่องก่อนถึงขนคลุม แถวข้างเคียงเหลื่อมครึ่งใบ
    for row, fa in enumerate((-1.12, -.86, -.58, -.29, 0., .28, .55, .82, 1.10, 1.40, -1.42, -1.74)):      # ตำแหน่งรอบแขน (เท่าของเศษหนึ่งส่วนสี่วง) − ล่าง + บน
        g = 1 if fa >= 0 else -1; s = .005 + (row % 2) * .0225
        while s < smax:
            q4 = max(np.interp(s, sl, rad), .012) * math.pi / 2; k = rng.uniform(.88, 1.12); L = np.interp(s, [0, wrist], [.098, .090]) * k; W = np.interp(s, [0, wrist], [.035, .029]) * rng.uniform(.95, 1.)
            th = math.radians(90 - 20 + rng.uniform(-6, 6))
            q, nn = blade(s, fa * q4 + rng.uniform(-.003, .003), g, .0004 + .0003 * (row % 2), L, W, th, math.radians(rng.uniform(3.5, 5)), [0, .30, .55, .80], [.36, .50, .48, .30], under=False, cup=.0028); out.append(dict(h=q, l=None, strip='lead', n=nn, w=wt(s))); s += .45 * L
    for a0, g, s, L, W in ((.1, 1, .04, .26, .11), (.1, 1, .27, .24, .11), (.1, 1, .50, .22, .10), (.1, 1, .74, .20, .09), (1.1, 1, .10, .26, .11), (-.3, -1, .05, .26, .11), (-.3, -1, .30, .24, .11), (-.3, -1, .54, .22, .10), (-.3, -1, .80, .19, .09), (-1.1, -1, .15, .25, .11)):      # ตัวเบา: ใบใหญ่ 10 ใบ ทิศเดียวกัน ปลายแหลม
        r = max(np.interp(s, sl, rad), .035); q, nn = blade(s, a0 * r, g, .012, L, W, math.radians(70), math.radians(5), [0, .55], [.40, .5]); out.append(dict(h=None, l=q, strip='lead', ln=nn, w=wt(s)))
    for i, (ang, s, L, W) in enumerate(((95, .0, .34, .12), (40, .02, .33, .12), (-10, .01, .31, .11), (-70, .0, .30, .11), (150, .03, .30, .11), (65, .12, .27, .10), (20, .13, .26, .10), (-40, .12, .25, .10))):      # ปอยหัวไหล่ กลืนกับแผงคอ
        ph = math.radians(ang); r = np.interp(s, sl, rad); c, d, n, t = ip(Cs, s), nrm(ip(Ds, s)), nrm(ip(Ns, s)), nrm(ip(Tg, s)); o = -d * math.cos(ph) + n * math.sin(ph); p0 = c + o * r * .65 - t * .06
        cv = bez([p0, p0 + o * .065 + t * L * .35 + d * L * .12, p0 + o * .03 + t * L * .70 + d * L * .45], np.linspace(0, 1, 7)); up = np.repeat(o[None], 7, 0); h = lockmesh(cv, W, up)
        out.append(dict(h=h, l=lowlock(cv, W * 1.2, up) if i < 3 else None, strip='shoulder', rect='k_w', n=softn(cv, up), w={'wing1.R': .6, 'scapf.R': .4}))
def mixw1(a, ka, b=None, kb=0):
    W = {k: v * ka for k, v in a.items()}
    for k, v in (b or {}).items(): W[k] = W.get(k, 0) + v * kb
    return W
