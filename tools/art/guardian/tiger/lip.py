# วงริมฝีปากต่อเนื่อง + เหงือก + มุมปาก + หนังแก้มหลังมุมปาก (พิกัดโลกท่า bind · ทำซีกขวาแล้วกลับด้าน)
import sys, os, math, numpy as np; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import *
import body as B, mouth as MO
YK = .17      # y ของมุมปาก (พิกัดหัว)
RAD, BL = .0108, .085      # รัศมีริมฝีปาก (ม.) · ครึ่งช่วงผสมน้ำหนักรอบมุมปาก (ม.)
def jworld(v): return B.world(B.jaw_pose(v))
def resample(p, n):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, p[:, i]) for i in range(3)], 1)
def smooth(p, k=2):
    for _ in range(k):
        q = p.copy(); q[1:-1] = .25 * p[:-2] + .5 * p[1:-1] + .25 * p[2:]; p = q
    return p
def rim(T, zf, ys_side):      # ขอบนอกของหนังที่ระดับปาก: หน้า (x=0) → มุมปาก → ท้าย
    def hit(o, d):
        y = o[1]
        for _ in range(4):
            h = T.ray_cast(Vector((o[0], o[1], zf(y))), Vector(d))
            if h[0] is None: return None
            y = h[0][1]
        return np.array(h[0])
    front = []
    for ph in np.linspace(0, 1.45, 60):
        d = (math.sin(ph), math.cos(ph), 0); p = hit((d[0] * 1.2, .33 + d[1] * 1.2, 0), (-d[0], -d[1], 0))
        if p is None: continue
        if p[1] < .34: break
        front.append(p)
    side = [p for y in np.linspace(.34, ys_side, 30) if (p := hit((1.2, y, 0), (-1, 0, 0))) is not None]
    p = np.array(front + side); p[0, 0] = 0; return p
def data(hvf, jvf):
    TH = BVHTree.FromPolygons(hvf[0].tolist(), hvf[1].tolist()); TJ = BVHTree.FromPolygons(jvf[0].tolist(), jvf[1].tolist())
    U = rim(TH, lambda y: float(B.lipz(y)) + .010, -.02); L = rim(TJ, lambda y: -.141, -.02)
    def split(p):      # แยกที่มุมปาก
        i = int(np.argmax(p[:, 1] < YK)); t = (p[i - 1, 1] - YK) / (p[i - 1, 1] - p[i, 1]); k = p[i - 1] * (1 - t) + p[i] * t; return np.vstack([p[:i], k]), np.vstack([k, p[i:]])
    (Uf, Ub), (Lf, Lb) = split(U), split(L)
    def seat(p, dz): q = smooth(p, 3).copy(); n = np.stack([q[:, 0], np.clip(q[:, 1] - .33, 0, None)], 1); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; q[1:, :2] -= n[1:] * .003; q[:, 2] += dz; return q
    Uf, Lf = seat(Uf, -.007), seat(Lf, .007)
    D = dict(Uf=B.world(Uf), Lf=jworld(Lf), Ub=B.world(smooth(Ub, 3)), Lb=jworld(smooth(Lb, 3)), TH=TH, TJ=TJ); round_corner(D); return D
def round_corner(D):      # เส้นวงเดียว โค้งมนที่มุมปาก → แยกเป็น บน u / รอยพับ f / ล่าง l (ทุกชิ้นใช้เส้นเดียวกัน)
    a, b = D['Uf'][-1], D['Lf'][-1]; s = np.linspace(0, 1, 40)[:, None]; f = a * (1 - s) + b * s + np.sin(math.pi * s) * A(-.006, -.030, 0); u, l = resample(D['Uf'], 90), resample(D['Lf'], 90)
    P = np.vstack([u, f[1:-1], l[::-1]]); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; ta, tb = arc[89], arc[89 + 39]; t = np.linspace(0, arc[-1], 420); P = np.stack([np.interp(t, arc, P[:, i]) for i in range(3)], 1)
    k = ss(.13, .03, np.abs(t - (ta + tb) / 2))[1:-1, None]
    for _ in range(260): P[1:-1] += k * .5 * (.5 * (P[:-2] + P[2:]) - P[1:-1])
    ia, ib = np.searchsorted(t, ta - .02), np.searchsorted(t, tb + .02); D['u'], D['f'], D['l'] = P[:ia + 1], P[ia:ib + 1], P[ib:][::-1]
def fold(D, s):      # รอยพับมุมปาก: s 0 = ปลายบน, 1 = ปลายล่าง
    f = D['f']; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]; x = np.asarray(s) * t[-1]; return np.stack([np.interp(x, t, f[:, i]) for i in range(3)], 1)
def wj_tau(t): return ss(-BL, BL, t)
def arcback(p): return np.r_[np.cumsum(np.linalg.norm(np.diff(p[::-1], axis=0), axis=1))[::-1], 0]      # ระยะจากปลาย (มุมปาก)
def ring(D, n, nf):      # เส้นริมฝีปากทั้งวง + น้ำหนักกราม
    u, l = resample(D['u'], n), resample(D['l'], n); f = fold(D, np.linspace(0, 1, nf)); lf = np.linalg.norm(np.diff(fold(D, np.linspace(0, 1, 20)), axis=0), axis=1).sum()
    wu, wl = wj_tau(-(arcback(u) + lf / 2)), wj_tau(arcback(l) + lf / 2); wf = wj_tau((np.linspace(0, 1, nf) - .5) * lf)
    P = np.vstack([u, f[1:-1], l[::-1]]); W = np.r_[wu, wf[1:-1], wl[::-1]]; return P, W, (u, wu), (l, wl), (f, wf)
def seams(D):      # จุดรอยต่อกับหนัง + น้ำหนักกราม (ให้หนังขยับตามริมฝีปาก)
    P, W, (u, wu), (l, wl), (f, wf) = ring(D, 60, 14); up = [u, f[:7]]; uw = [wu, wf[:7]]; lo = [l, f[7:]]; lw = [wl, wf[7:]]
    ub, lb = D['Ub'], D['Lb']; up.append(ub); uw.append(wf[0] * ss(.10, 0, np.linalg.norm(ub - ub[0], axis=1))); lo.append(lb); lw.append(wf[-1] + (1 - wf[-1]) * ss(0, .10, np.linalg.norm(lb - lb[0], axis=1)))
    return (np.vstack(up), np.r_[tuple(uw)]), (np.vstack(lo), np.r_[tuple(lw)])
def blend(D, P, W, lower):      # W = น้ำหนักเดิมของหนัง → เติม jaw (หัว) หรือ head (กราม) ใกล้รอยต่อ
    S, sw = seams(D)[1 if lower else 0]; q = np.abs(P[:, :1]); Q = np.c_[q, P[:, 1:]]; d = np.linalg.norm(Q[:, None] - S[None], axis=2); i = d.argmin(1); fall = ss(.085, .022, d[np.arange(len(P)), i])
    k = ((1 - sw[i]) if lower else sw[i]) * fall; out = {b: x * (1 - k) for b, x in W.items()}; b = 'head' if lower else 'jaw'; out[b] = out.get(b, 0) + k; return out
def strip(rows, wts, inside):      # ตาราง (n, m, 3) → จุด หน้า uv น้ำหนัก · หน้าหันออกจากจุด inside
    n, m = rows.shape[:2]; V = rows.reshape(-1, 3); F = MO.quads(n, m); c = V[F].mean(1); nn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if (nn * (c - inside(c))).sum() < 0: F = F[:, ::-1]
    uv = np.stack(np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing='ij'), 2).reshape(-1, 2); w = wts.ravel(); return V, F, uv, {'head': 1 - w, 'jaw': w}
AX = lambda c: np.stack([0 * c[:, 0], c[:, 1] - .12, c[:, 2]], 1)      # ในปาก (ใช้หาทิศผิว)
def width(D, P):      # ครึ่งความกว้างริมฝีปาก: หน้าแคบ 60% · เขี้ยว 100% · ข้าง 80% · มุมนุ่ม
    yk = D['f'][:, 1].mean(); yf = D['u'][0, 1]; yc = B.world(np.array([[.12, .49, -.12]]))[0, 1]
    return RAD * np.interp(P[:, 1], [yk, yk + .08, yc - .09, yc - .01, yc + .02, yf - .008], [.72, .80, .80, 1., .94, .60])
def lips(D, lod):      # หน้าตัดแบน จมในขน ~40%
    P, W = ring(D, *((46, 17) if lod == 'h' else (13, 5)))[:2]; nv = 8 if lod == 'h' else 4
    T = np.gradient(P, axis=0); T[0] = (1, 0, 0); T[-1] = (-1, 0, 0); T = nrm(T); o = nrm(np.stack([P[:, 0], np.clip(P[:, 1] - B.world(np.array([[0, .25, 0]]))[0, 1], 0, None), 0 * P[:, 0]], 1) + A(1e-4, 0, 0)); o = nrm(o - T * (o * T).sum(1)[:, None]); s = nrm(np.cross(T, o))
    w = width(D, P); th = w * .55; C = P + o * (.0025 + .2 * th)[:, None]
    a = np.linspace(0, TAU, nv + 1)[:, None, None]; V = (C[None] + np.cos(a) * (o * th[:, None])[None] + np.sin(a) * (s * w[:, None])[None]).transpose(1, 0, 2)
    V[0, :, 0] = 0; V[-1, :, 0] = 0
    return strip(V, np.repeat(W[:, None], nv + 1, 1), lambda c: C[np.argmin(np.linalg.norm(c[:, None] - C[None], axis=2), axis=1)])
def gums(D, lower, lod):      # เหงือกเรียบ จากด้านในริมฝีปาก → ขอบเพดาน/พื้นปาก
    n, m = (30, 5) if lod == 'h' else (16, 3); _, _, u, l, _ = ring(D, n, 5); P, W = l if lower else u
    ys = np.linspace(.548, YK, 60); e = np.stack([(MO.al(np.minimum(ys, .515)) if lower else MO.au(ys)), np.minimum(ys, .515) if lower else ys, (-.127 + 0 * ys) if lower else B.lipz(ys)], 1); e = np.vstack([[0, e[0, 1] + .004, e[0, 2]], e]); e = resample((jworld if lower else B.world)(e), n)
    inw = e - P; e = e + nrm(inw) * .007 + A(0, 0, -.003 if lower else .003); a = P + nrm(e - P) * .004; e[0, 0] = a[0, 0] = 0
    t = np.linspace(0, 1, m); rows = a[:, None] * (1 - t)[None, :, None] + e[:, None] * t[None, :, None]
    bump = .0045 * np.sin(math.pi * t)[None] * (1 + .5 * np.cos(np.linspace(0, 1, n) * 26)[:, None] ** 2); rows[..., 2] += bump * (1 if lower else -1)
    wt = W[:, None] * (1 - t)[None] + (1. if lower else 0.) * t[None] + 0 * W[:, None]
    uv_in = lambda c: c + A(0, 0, -1 if lower else 1)
    return strip(rows, wt, uv_in)
def web(D, col, colw, lod):      # ผนังมุมปาก: จากรอยพับริมฝีปาก → ขอบหน้าเยื่อแก้ม (โป่งนิดๆ)
    if len(col) < 7: z = np.linspace(0, 1, len(col)); zz = np.linspace(0, 1, 7); col = np.stack([np.interp(zz, z, col[:, i]) for i in range(3)], 1); colw = np.interp(zz, z, colw)      # ตัวเบา: ซอยให้ตามรอยพับโค้ง
    nv = len(col); s = np.linspace(0, 1, nv); f, wf = fold(D, s), ring(D, 20, nv)[4][1]; m = 6 if lod == 'h' else 3; t = np.linspace(0, 1, m)
    rows = f[:, None] * (1 - t)[None, :, None] + col[:, None] * t[None, :, None]; rows[..., 0] += .012 * np.sin(math.pi * t)[None] * np.sin(math.pi * s)[:, None]; rows[:, 0] += A(-.004, .004, 0)
    return strip(rows, wf[:, None] * (1 - t)[None] + colw[:, None] * t[None], AX)
def cheek(D, lod):      # หนังแก้มหลังมุมปาก: ปิดร่องระหว่างหัวกับกราม (ซ้อนใต้ขอบหนัง 1.5 ซม.)
    n, m = (14, 9) if lod == 'h' else (5, 5); ub, lb = resample(D['Ub'], n), resample(D['Lb'], n); s = np.linspace(0, 1, m); (f, wf) = fold(D, s), ring(D, 20, m)[4][1]
    rows = ub[:, None] * (1 - s)[None, :, None] + lb[:, None] * s[None, :, None]; rows[..., 0] += .016 * np.sin(math.pi * s)[None] - .006
    k = ss(.45, 0, np.linspace(0, 1, n))[:, None, None]; rows = rows * (1 - k) + (f[None] + 0 * rows) * k
    z = (s - .5)[None]; rows[1:, 0, 2] += .016; rows[1:, -1, 2] -= .016; rows[1:, 0, 0] -= .008; rows[1:, -1, 0] -= .008
    ks = ss(0, 1, np.linspace(0, 1, n))[:, None]; w = wf[None] * (1 - ks) + ss(.1, .9, s)[None] * ks
    V, F, uv, W = strip(rows, w, lambda c: AX(c)); return V, F, uv, W, rows, w
