# เครื่องทรง: มงกุฎ รัศมีหลังศีรษะ เกราะไหล่ ปลอกแขน สายคาดอก เข็มขัด สนับแข้ง ขอบทอง ผ้าคลุมเอว
import math, numpy as np
from body import *
def ring_mesh(P, close=True):      # กวาดหน้าตัดตามวง: P[n][m] = จุด
    n, m = P.shape[:2]; F = []
    for i in range(n if close else n - 1):
        for j in range(m): a, b = i * m + j, i * m + (j + 1) % m; c, d = ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m; F.append([a, c, d, b])
    return P.reshape(-1, 3), F
def vol(V, F):      # ให้หน้าหันออก
    s = 0
    for f in F:
        for k in range(1, len(f) - 1): s += np.dot(V[f[0]], np.cross(V[f[k]], V[f[k + 1]]))
    return F if s > 0 else [f[::-1] for f in F]
def closed(V, F, mat, bone, mir=True, smooth=False, tag='gold'): V = np.asarray(V, float); return put(V, vol(V - V.mean(0), F), mat, bone, mir=mir, smooth=smooth, tag=tag)
def sweep(C, N, B, sec, bone, mat, mir, close=True, smooth=False, tag='gold'):      # sec = [(ตาม N, ตาม B)]
    P = np.stack([C + N * a + B * b for a, b in sec], 1); V, F = ring_mesh(P, close)
    if not close: m = P.shape[1]; F += [list(range(m))[::-1], [(len(C) - 1) * m + j for j in range(m)]]
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; b = np.array([q[1] for q in sec], float); b = b / max(np.abs(b).max(), 1e-9)
    p = closed(V, F, mat, bone, mir, smooth, tag); n_ = len(C); ms = len(sec)
    if np.linalg.norm(np.ptp(C, axis=0)) > .22 and max(abs(q[1]) for q in sec) > .012:
        rows = sorted({*range(0, n_, max(1, n_ // (10 if close else 5)))}) ; rows = rows if close else sorted({*rows, n_ - 1})
        a_ = [q[0] for q in sec]; cols = sorted({int(np.argmin(b)), int(np.argmax(a_)), int(np.argmax(b))}); nc = len(cols); ix = [i * ms + j for i in rows for j in cols]
        lf = [[i * nc + j, i * nc + (j + 1) % nc, ((i + 1) % len(rows)) * nc + (j + 1) % nc, ((i + 1) % len(rows)) * nc + j] for i in range(len(rows) if close else len(rows) - 1) for j in range(nc if close else nc - 1)]
        lp = np.asarray(V)[ix]; p.low = ('sub', ix, vol(lp - lp.mean(0), lf))
    p.st = np.stack([np.repeat(arc, len(sec)), np.tile(b, len(C))], 1); return p
def look_R(z, y=(0, 1, 0)):
    z = nrm(A(*z)); y = A(*y); y = y - z * (y @ z)
    if np.linalg.norm(y) < 1e-3: y = A(1, 0, 0) - z * z[0]
    y = nrm(y); return np.stack([np.cross(y, z), y, z], 1)
def band(c, axis, rx_, ry_, w, t, bone, mir=True, n=28, mat='gold', y=(0, 1, 0), rim=True):      # ห่วงแบนคาดรอบ
    R = look_R(axis, y); th = np.linspace(0, TAU, n, endpoint=False); C = A(*c) + np.cos(th)[:, None] * R[:, 0] * rx_ + np.sin(th)[:, None] * R[:, 1] * ry_; N = nrm(np.cos(th)[:, None] * R[:, 0] / rx_ + np.sin(th)[:, None] * R[:, 1] / ry_); Z = np.broadcast_to(R[:, 2], C.shape)
    sec = [(-t, -w / 2), (t * .7, -w / 2), (t * 1.4, -w * .36), (t * .5, -w * .28), (t * .5, w * .28), (t * 1.4, w * .36), (t * .7, w / 2), (-t, w / 2)] if rim else [(-t, -w / 2), (t, -w / 2), (t, w / 2), (-t, w / 2)]
    sweep(C, N, Z, sec, bone, mat, mir)
def rod(pts, r, bone, mir=True, n=14, sg=6, mat='gold'):
    t = np.linspace(0, 1, n + 1); C = curve(pts, n); T, U, X = frames(C, (0, 0, 1) if abs(nrm(C[-1] - C[0])[2]) < .9 else (0, 1, 0)); a = np.linspace(0, TAU, sg, endpoint=False); rr = np.broadcast_to(r, (n + 1,))
    P = C[:, None] + (U[:, None] * np.cos(a)[None, :, None] + X[:, None] * np.sin(a)[None, :, None]) * rr[:, None, None]; V, F = ring_mesh(P, False); F += [list(range(sg))[::-1], [n * sg + j for j in range(sg)]]; p = closed(V, F, mat, bone, mir)
    if bone == 'weapon' and n <= 2 and (r > .018 and np.linalg.norm(C[-1] - C[0]) > .3 or mat == 'glow' and r >= .008):
        cols = [0, sg // 3, 2 * sg // 3] if sg >= 6 else [0, 1, 2]; ix = [i * sg + j for i in (0, n) for j in cols]; lv = np.asarray(V)[ix]; p.low = ('sub', ix, vol(lv - lv.mean(0), [[j, (j + 1) % 3, 3 + (j + 1) % 3, 3 + j] for j in range(3)]))
def spike(base, d, L, w, bone, mir=True, flat=.55, side=None, mat='gold', collar=False, tag='gold'):      # หนามทรงใบมีดสี่เหลี่ยม
    base, d = A(*base), nrm(A(*d)); s = A(*side) if side is not None else np.cross(d, A(0, 1, 0))
    if np.linalg.norm(s) < 1e-3: s = np.cross(d, A(1, 0, 0))
    s = nrm(s - d * (s @ d)); u = np.cross(d, s); P = []
    for t, k in ((0, .75), (.2, 1.0), (.55, .55)): P += [base + d * L * t + s * w * k, base + d * L * t + u * w * k * flat, base + d * L * t - s * w * k, base + d * L * t - u * w * k * flat]
    P.append(base + d * L); F = []
    for i in range(2):
        for j in range(4): a, b = i * 4 + j, i * 4 + (j + 1) % 4; F.append([a, b, b + 4, a + 4])
    F += [[8 + j, 8 + (j + 1) % 4, 12] for j in range(4)]; F.append([3, 2, 1, 0]); p_ = closed(P, F, mat, bone, mir, False, tag)
    if L >= .11: lv = np.array(P)[[4, 5, 6, 7, 12]]; p_.low = ('sub', [4, 5, 6, 7, 12], vol(lv - lv.mean(0), [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]))
    if collar: band(base + d * L * .07, d, w * .98, w * max(flat, .7), L * .09, w * .10, bone, mir=mir, n=8, y=u, rim=False)
def gem(c, n, rx_, ry_, bone, mir=True, bezel=True, up=(0, 0, 1), depth=.7, mat='ruby'):      # อัญมณีเจียระไน + กรอบทอง
    n = nrm(A(*n)); R = look_R(n, up); c = A(*c); k = 8; a = (np.arange(k) + .5) / k * TAU
    e = np.cos(a)[:, None] * R[:, 0] * rx_ + np.sin(a)[:, None] * R[:, 1] * ry_; h = min(rx_, ry_) * depth
    V = np.concatenate([c + e, c + e * .55 + n * h]); F = [[i, (i + 1) % k, (i + 1) % k + k, i + k] for i in range(k)] + [list(range(k, 2 * k))] + [list(range(k))[::-1]]
    p_ = closed(V, F, mat, bone, mir, False, 'gem')
    if min(rx_, ry_) >= .028: ix = [0, 2, 4, 6, 8, 10, 12, 14]; lv = V[ix]; p_.low = ('sub', ix, vol(lv - c, [[i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4] for i in range(4)] + [[4, 5, 6, 7]]))
    if bezel: C = c + e * 1.18; N = nrm(C - c); t = min(rx_, ry_) * .22; sweep(C, N, np.broadcast_to(n, C.shape), [(-t, -t), (t * 1.3, -t), (t * .8, t * 1.5), (-t * .6, t * 1.5)], bone, 'gold', mir)
def diamond(c, n, rx_, rz_, bone, mir=False, mat='violet'):      # เพชรข้าวหลามตัดใหญ่ + กรอบหนา
    n = nrm(A(*n)); R = look_R(n, (0, 0, 1)); X, U = R[:, 0], R[:, 1]; c = A(*c)
    o = [U * rz_, X * rx_, -U * rz_, -X * rx_]; V = [c + p for p in o] + [c + p * .45 + n * .05 for p in o] + [c + n * .065, c - n * .03]
    F = [[i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4] for i in range(4)] + [[4 + i, 4 + (i + 1) % 4, 8] for i in range(4)] + [[(i + 1) % 4, i, 9] for i in range(4)]; closed(V, F, mat, bone, mir, False, 'gem')
    C = np.array([c + p * 1.2 for p in o]); N = nrm(C - c); sweep(C, N, np.broadcast_to(n, C.shape), [(-.02, -.02), (.028, -.02), (.02, .035), (-.014, .035)], bone, 'gold', mir)
# ---------- ฉายเส้นลงบนผิวร่าง ----------
SKIN = None
def make_skin(v, f, more=()):
    global SKIN
    V = np.concatenate([v, v * A(-1, 1, 1)]); F = [list(q) for q in f] + [list(q[::-1] + len(v)) for q in f]
    for p in more:
        n = len(V); m = len(p.V); V = np.concatenate([V, p.V, p.V * A(-1, 1, 1)]); F += [[i + n for i in q] for q in p.F] + [[i + n + m for i in q[::-1]] for q in p.F]
    SKIN = BVHTree.FromPolygons(V.tolist(), F)
def cast(o, d):
    h = SKIN.ray_cast(Vector(o), Vector(nrm(A(*d)))); return (None, None) if h[0] is None else (np.array(h[0]), np.array(h[1]))
def near(p): h = SKIN.find_nearest(Vector(p)); return np.array(h[0]), np.array(h[1])
def strap(pts, w, t, bone, mir=True, mat='leather', trim=True, n=20, lift=.008):      # สายแบนแนบผิว มีขอบทอง
    C = curve(pts, n); P, N = [], []
    for p in C: q, m = near(p); P.append(q); N.append(m)
    P, N = np.array(P), np.array(N)
    for _ in range(3): N[1:-1] = (N[:-2] + N[1:-1] * 2 + N[2:]) / 4; P[1:-1] = (P[:-2] + P[1:-1] * 2 + P[2:]) / 4
    N = nrm(N); P = P + N * lift; T = nrm(np.gradient(P, axis=0)); B = nrm(np.cross(T, N))
    sweep(P, N, B, [(-.012, -w), (t, -w * .92), (t, w * .92), (-.012, w)], bone, mat, mir, close=False)
    if trim:
        for s in (-1, 1): sweep(P + B * w * s, N, B, [(-.006, -.014), (t + .010, -.010), (t + .010, .010), (-.006, .014)], bone, 'gold', mir, close=False)
    return P, N
def wrapring(z, w, t, bone, mat, n=44, lift=.0, cy=-.05, mat_rim=None):      # สายคาดแนบตัว: วัดผิวทุกระดับความสูงของหน้าตัด (ไม่ลอยเป็นห่วง)
    sec = [(-.012, -w / 2), (t, -w / 2), (t * 1.6, -w * .34), (t, -w * .24), (t, w * .24), (t * 1.6, w * .34), (t, w / 2), (-.012, w / 2)]
    a = np.linspace(0, TAU, n, endpoint=False); N = np.stack([np.sin(a), np.cos(a), 0 * a], 1)
    def radius(zz):
        r = np.array([(lambda q: .3 if q is None else np.linalg.norm(q[:2] - (0, cy)))(cast(A(0, cy, zz), d)[0]) for d in N]); r = np.minimum(r, .60); return np.maximum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2)
    rows = {b: radius(z + b) for _, b in sec}
    P = np.stack([A(0, cy, z + b) + N * (rows[b] + lift + a_)[:, None] for a_, b in sec], 1); V, F = ring_mesh(P, True); p = closed(V, F, mat, bone, False)
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 1], axis=0), axis=1))]; m = len(sec); p.st = np.stack([np.repeat(arc, m), np.tile([2 * b / w for _, b in sec], n)], 1)
    rs = range(0, n, 4); ix = [i * m + j for i in rs for j in (0, 1, 6, 7)]; nr = len(rs); lf = [[i * 4 + j, i * 4 + (j + 1) % 4, ((i + 1) % nr) * 4 + (j + 1) % 4, ((i + 1) % nr) * 4 + j] for i in range(nr) for j in range(4)]; lv = np.asarray(V)[ix]; p.low = ('sub', ix, vol(lv - lv.mean(0), lf))
    return A(0, cy, z) + N * (rows[w * .24] + lift)[:, None], N
# ---------- มงกุฎ: หนามกรวยเรียวมีสัน ----------
CZ = 2.505
def fluted(base, d, L, w, bone, mir=False, k=8):      # กรวยเรียว 4 สัน
    base, d = A(*base), nrm(A(*d)); R = look_R(d, (0, 1, 0)); th = np.linspace(0, TAU, k, endpoint=False); r = np.where(np.arange(k) % 2 == 0, 1.0, .62); e = (np.cos(th) * r)[:, None] * R[:, 0] + (np.sin(th) * r)[:, None] * R[:, 1]
    V = np.concatenate([base + e * w * .85, base + d * L * .18 + e * w, base + d * L * .58 + e * w * .52, [base + d * L]]); F = [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(2) for j in range(k)] + [[2 * k + j, 2 * k + (j + 1) % k, 3 * k] for j in range(k)] + [list(range(k))[::-1]]
    p = closed(V, F, 'gold', bone, mir); p.low = ('sub', list(range(k, 2 * k, 2)) + [3 * k], [[j, (j + 1) % (k // 2), k // 2] for j in range(k // 2)])
def crown():
    c = A(0, .045, CZ) + HF; ax = nrm(A(0, -.10, 1)); CRX, CRY = .200, .220; band(c, ax, CRX, CRY, .12, .018, 'head', mir=False, n=32)
    def at(deg, up=.045, out=1.0): a = math.radians(deg); return c + A(math.sin(a) * CRX * out, math.cos(a) * CRY * out, 0) + ax * up, nrm(A(math.sin(a) / CRX, math.cos(a) / CRY, 0))
    for deg, L, w, lean in ((0, .475, .052, .07), (58, .43, .042, .30), (30, .27, .032, .24), (100, .28, .033, .42), (138, .27, .032, .35), (180, .30, .034, .25), (15, .13, .020, .2), (44, .13, .020, .3), (79, .14, .021, .45), (119, .13, .020, .45), (159, .13, .020, .35)):
        for s_ in ((1,) if deg in (0, 180) else (1, -1)):
            p, o = at(deg * s_); fluted(p, A(0, 0, 1) + o * lean, L, w, 'head')
            if L > .4: band(p + nrm(A(0, 0, 1) + o * lean) * .035, A(0, 0, 1) + o * lean, w * 1.05, w * 1.05, .035, .009, 'head', mir=False, n=8, rim=False)
    p, o = at(0, .12, 1.09); gem(p, o, .034, .078, 'head', mir=False, depth=.9)
    for deg in (0, 36, 72, 112, 150):
        for s_ in ((1,) if deg == 0 else (1, -1)):
            p, o = at(deg * s_, -.004, 1.08); gem(p, o, .030 if deg == 0 else .018, .034 if deg == 0 else .022, 'head', mir=False)
# ---------- รัศมีวงแหวน: หนา กลม เป็นปล้อง ----------
def halo():
    C0 = HALO_C; R = HALO_R; n0 = len(OUT); th = np.linspace(0, TAU, 72, endpoint=False); N = np.stack([np.sin(th), 0 * th, np.cos(th)], 1); Y = A(0, 1., 0)
    notch = np.where(np.arange(72) % 6 == 0, .70, 1.0); a = np.linspace(0, TAU, 8, endpoint=False)
    P = C0 + N[:, None] * (R + .068 * np.cos(a)[None] * notch[:, None])[..., None] + Y * (.050 * np.sin(a)[None] * notch[:, None])[..., None]; V, F = ring_mesh(P, True); p = closed(V, F, 'gold', 'halo', False, True)
    p.st = np.stack([np.repeat(th * R, 8), np.tile(np.cos(a), 72)], 1); ix = [i * 8 + j for i in range(0, 72, 3) for j in (0, 2, 4, 6)]; lf = [[i * 4 + j, i * 4 + (j + 1) % 4, ((i + 1) % 24) * 4 + (j + 1) % 4, ((i + 1) % 24) * 4 + j] for i in range(24) for j in range(4)]; p.low = ('sub', ix, vol(V[ix] - V[ix].mean(0), lf))
    for s_ in (1, -1): sweep(C0 + N[::2] * R + Y * .048 * s_, N[::2], np.broadcast_to(Y, N[::2].shape), [(-.016, -.004), (0, .012 * s_), (.016, -.004)], 'halo', 'gold', False)
    sweep(C0 + N[::2] * (R - .125), N[::2], np.broadcast_to(Y, N[::2].shape), [(-.013, 0), (0, -.016), (.013, 0), (0, .016)], 'halo', 'gold', False)
    for i in range(12):
        t = TAU * i / 12; d = A(math.sin(t), 0, math.cos(t)); fluted(C0 + d * (R + .050), d, .21, .032, 'halo')
        if i % 3 == 0:
            for s_ in (1, -1): gem(C0 + d * R + A(0, .050 * s_, 0), (0, s_, 0), .030, .042, 'halo', mir=False, up=tuple(d))
        rod([C0 + d * (R - .122), C0 + d * (R - .05)], .013, 'halo', mir=False, n=1, sg=4)
    R_ = rx(HALO_TILT)
    for p in OUT[n0:]: p.V = (p.V - C0) @ R_.T + C0
    y = C0[1] + .015      # แกนประดับสันหลัง + ก้านยึด
    for z0, z1, w in ((2.02, 2.56, .048), (1.98, 1.36, .056)): spike((0, y, z0), (0, .06, 1 if z1 > z0 else -1), abs(z1 - z0), w, 'halo', mir=False, flat=.45, side=(1, 0, 0))
    diamond((0, y - .06, 1.98), (0, -1, 0), .072, .15, 'halo', mat='ruby')
    for s_ in (1, -1): spike((s_ * .03, y - .03, 1.99), (s_, 0, .55), .24, .033, 'halo', mir=False, flat=.4, side=(0, 1, 0))
    q, n = cast((0, -2, 1.78), (0, 1, 0)); rod([(0, q[1] - .02, 1.78), (0, (q[1] + y) / 2, 1.80), (0, y, 1.86)], .038, 'halo', mir=False, n=4)
# ---------- เกราะไหล่: แผ่นกว้างแบบปีกหลังคา ----------
def dome(x0, x1, zk, hw, yc, droop, thick, bone, rimr, mat='armor'):      # แผ่นโดมทรงหยดน้ำ ขอบล่างโค้งตัว S ไม่มีหน้าตัดแบน
    u = np.linspace(0, 1, 14); v = np.linspace(-1, 1, 11); wk = np.interp(u, [0, .08, .22, .42, .62, .80, .92, 1], [.16, .58, .90, 1.0, .88, .60, .32, .03]); W = wk * hw
    X = x0 + (x1 - x0) * u; Z = curve([(t, 0, z) for t, z in zip((0, .3, .6, .85, 1.0), zk)], 13)[:, 2]
    S = np.zeros((14, 11, 3)); S[..., 0] = X[:, None]; S[..., 1] = yc + W[:, None] * v[None]; S[..., 2] = Z[:, None] - droop * (np.abs(v) ** 2.0)[None] * wk[:, None] + .040 * np.sin(u * TAU)[:, None] * (np.abs(v) ** 3)[None]
    th = thick * (1 - .80 * np.maximum((np.abs(v) ** 6)[None], (np.abs(2 * u - 1) ** 8)[:, None]))
    V = np.concatenate([(S + np.array([0, 0, .5]) * th[..., None]).reshape(-1, 3), (S - np.array([0, 0, .5]) * th[..., None]).reshape(-1, 3)]); n, m = 14, 11; o = n * m; F = []
    for i in range(n - 1):
        for j in range(m - 1): a = i * m + j; F.append([a, a + m, a + m + 1, a + 1]); F.append([o + a + 1, o + a + m + 1, o + a + m, o + a])
    e = [(0, j) for j in range(m)] + [(i, m - 1) for i in range(1, n)] + [(n - 1, j) for j in range(m - 2, -1, -1)] + [(i, 0) for i in range(n - 2, 0, -1)]
    for k in range(len(e)):
        a, b_ = e[k], e[(k + 1) % len(e)]; a, b_ = a[0] * m + a[1], b_[0] * m + b_[1]; F.append([a, b_, o + b_, o + a])
    put(V, vol(V - V.mean(0), F), mat, bone, smooth=True, tag='gold', low=.3)
    L = np.array([S[i, j] for i, j in e] + [S[e[0]]]); T = nrm(np.gradient(L, axis=0)); Zz = A(0, 0, 1.); Nn = nrm(np.cross(T, Zz)); Nn = np.where((Nn * (L - L.mean(0))).sum(1)[:, None] < 0, -Nn, Nn)
    sweep(L, Nn, np.broadcast_to(Zz, L.shape), [(-rimr, -rimr * .8), (rimr * .6, -rimr), (rimr, 0), (rimr * .6, rimr), (-rimr, rimr * .8)], bone, 'gold', True)
    return S
def horn(pts, r, bone, mat='gold', n=10, sg=6):      # หนามโค้งเรียวปลายแหลม
    C = curve(pts, n); T, U, X = frames(C, (0, 1, 0)); t = np.linspace(0, 1, n + 1); rr = r * (1 - t) ** .85 + .002; a = np.linspace(0, TAU, sg, endpoint=False); e = U[:, None] * np.cos(a)[None, :, None] + X[:, None] * np.sin(a)[None, :, None]
    e = e * np.where(np.arange(sg) % 2 == 0, 1.0, .72)[None, :, None]; P = C[:, None] + e * rr[:, None, None]; V, F = ring_mesh(P, False); F += [list(range(sg))[::-1], [n * sg + j for j in range(sg)]]; p = closed(V, F, mat, bone)
    ix = [i * sg + j for i in (0, 3, 6, n) for j in (0, 2, 4)]; lv = V[ix]; p.low = ('sub', ix, vol(lv - lv.mean(0), [[i * 3 + j, i * 3 + (j + 1) % 3, (i + 1) * 3 + (j + 1) % 3, (i + 1) * 3 + j] for i in range(3) for j in range(3)]))
def pauldrons():
    b = 'pauldron.R'; yc = -.20
    dome(.54, 1.15, (2.17, 2.21, 2.175, 2.085, 1.975), .325, yc, .17, .040, b, .022)
    S = dome(.36, 1.02, (2.235, 2.325, 2.29, 2.195, 2.10), .36, yc, .19, .055, b, .030)
    rod([S[i, 5] + A(0, 0, .034) for i in (1, 3, 5, 7)], .022, b, n=10)
    for j in (2, 8): rod([S[i, j] + A(0, 0, .032) for i in (2, 5, 8, 11)], .012, b, n=8, sg=4)
    q = S[2, 8] + A(0, .015, .045); gem(q, (-.25, .5, 1), .064, .064, b, up=(1, 0, 0), depth=.9); band(q, (-.25, .5, 1), .088, .088, .04, .016, b, n=12)
    base = S[9, 5] + A(0, 0, -.01); horn([base, base + A(.06, 0, .17), base + A(.15, 0, .31), base + A(.27, 0, .40)], .082, b)
    band(base + A(.02, 0, .055), (.35, 0, 1), .092, .092, .045, .017, b, n=10)
    for d, L, w, off in (((.8, .6, .8), .19, .045, (.02, .08, .01)), ((.8, -.6, .8), .19, .045, (.02, -.08, .01)), ((-.45, .25, 1), .18, .040, (-.085, .035, .02)), ((-.4, -.4, 1), .14, .034, (-.08, -.05, .02)), ((1, 0, .5), .16, .040, (.09, 0, 0))):
        spike(base + A(*off), d, L, w, b, mat='violet', flat=.9, tag='gem')
    fluted(S[4, 3] + A(0, 0, .02), (-.05, -.25, 1), .20, .042, b, mir=True)
# ---------- ปลอกแขน ----------
def bracers():
    ax = nrm(WRI - ELB); F = lambda t: ELB + (WRI - ELB) * t; R = look_R(ax, (0, 1, 0))
    # ปลอกทรงกรวย
    ts = np.linspace(.40, .98, 6); rr = (.168, .170, .168, .172, .180, .192); th = np.linspace(0, TAU, 20, endpoint=False); P = np.stack([F(t) + (np.cos(th)[:, None] * R[:, 0] + np.sin(th)[:, None] * R[:, 1]) * r for t, r in zip(ts, rr)])
    V, Fc = ring_mesh(P, False); V2, _ = ring_mesh(F(ts[0]) + (P - F(ts[0])) , False)
    Fc = vol(V - V.mean(0), Fc + [list(range(20))[::-1], [100 + j for j in range(20)]]); put(V, Fc, 'armor', 'twist.R', tag='gold')
    band(F(.43), ax, .186, .186, .095, .024, 'elbow.R'); band(F(.93), ax, .208, .208, .115, .027, 'twist.R'); band(F(.68), ax, .178, .178, .035, .014, 'twist.R', rim=False)
    th = np.linspace(0, TAU, 20, endpoint=False); e = np.cos(th)[:, None] * R[:, 0] + np.sin(th)[:, None] * R[:, 1]      # แผ่นปิดปากปลอก (ไม่เห็นช่องรอบข้อมือ)
    Vc, Fk = ring_mesh(np.stack([F(t) + e * r for t, r in ((.955, .200), (.995, .140), (.965, .075))]), False); put(Vc, [f if np.cross(Vc[f[1]] - Vc[f[0]], Vc[f[2]] - Vc[f[0]]) @ ax > 0 else f[::-1] for f in Fk], 'leather', 'twist.R', tag='gold', low=1.0)
    for d0, L, w in (((1, .15, 0), .17, .046), ((.75, -.65, 0), .16, .042), ((.1, -1, 0), .12, .036), ((.7, .7, 0), .09, .030)):
        n = nrm(A(*d0) - ax * (A(*d0) @ ax)); spike(F(.46) + n * .17, n * .85 - ax * .65, L, w, 'elbow.R', flat=.5)
        spike(F(.90) + n * .195, n * .9 - ax * .4, L * .62, w * .8, 'twist.R', flat=.5)
    for d0 in ((.65, .75, 0), (.9, -.4, 0)):
        n = nrm(A(*d0) - ax * (A(*d0) @ ax)); gem(F(.68) + n * .195, n, .036, .048, 'twist.R', up=-ax)
# ---------- สายคาดอก + แผ่นอกหลัง ----------
def plate_on(top, bot, front=True, bone='skin', mat='armor', off=.024, nu=12, nv=4, rim=.015, mir=False):      # แผ่นเกราะแนบผิวระหว่างเส้นบน-ล่าง (x, z)
    a = curve([(x, 0, z) for x, z in top], nu); b = curve([(x, 0, z) for x, z in bot], nu); sy = 1 if front else -1; G = np.zeros((nv + 1, nu + 1, 3))
    for j in range(nv + 1):
        for i in range(nu + 1):
            p = a[i] + (b[i] - a[i]) * j / nv; q, n = cast((p[0], 2 * sy, p[2]), (0, -sy, 0))
            if q is None: q, n = near((p[0], .3 * sy - .1, p[2]))
            n = nrm(n); G[j, i] = q + n * off
    V = np.concatenate([G.reshape(-1, 3), (G - (0, sy * (off + .012), 0)).reshape(-1, 3)]); m = nu + 1; o = m * (nv + 1); F = []
    for j in range(nv):
        for i in range(nu): k = j * m + i; F.append([k, k + 1, k + m + 1, k + m]); F.append([o + k + m, o + k + m + 1, o + k + 1, o + k])
    e = [(0, i) for i in range(m)] + [(j, nu) for j in range(1, nv + 1)] + [(nv, i) for i in range(nu - 1, -1, -1)] + [(j, 0) for j in range(nv - 1, 0, -1)]
    for k in range(len(e)):
        p, q = e[k], e[(k + 1) % len(e)]; p, q = p[0] * m + p[1], q[0] * m + q[1]; F.append([p, q, o + q, o + p])
    put(V, vol(V - V.mean(0), F), mat, bone, mir=mir, smooth=True, tag='gold', low=.4)
    L = np.array([G[j, i] for j, i in e] + [G[0, 0]]); Nn = np.array([near(p)[1] for p in L]); T = nrm(np.gradient(L, axis=0)); Bb = nrm(np.cross(T, Nn))
    sweep(L, Nn, Bb, [(-.012, -rim), (rim, -rim * .6), (rim, rim * .6), (-.012, rim)], bone, 'gold', mir)
def filigree(pts, front=True, r=.0085, off=.036, mir=False):      # เส้นทองม้วนบนเกราะ
    P = []; sy = 1 if front else -1
    for x, z in curve([(x, 0, z) for x, z in pts], 10)[:, [0, 2]]:
        q, n = cast((x, 2 * sy, z), (0, -sy, 0)); P.append((q if q is not None else near((x, .3 * sy, z))[0]) + A(0, sy * off, 0))
    rod(P, r, 'skin', mir=mir, n=10, sg=4)
def armplates():      # ห่วงทองต้นแขน
    ax = nrm(ELB - SHO); c = SHO + (ELB - SHO) * .56; R = look_R(ax, (0, 1, 0)); P = []
    for a in np.linspace(0, TAU, 20, endpoint=False):
        d = R[:, 0] * math.cos(a) + R[:, 1] * math.sin(a); q, _ = cast(c + d * .45, -d); r = .15 if q is None else min(np.linalg.norm(q - c), .22); P.append(c + d * (r + .010))
    P = np.array(P)
    for _ in range(2): P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
    N = nrm(P - c - ax * ((P - c) @ ax)[:, None]); sweep(P, N, np.broadcast_to(ax, P.shape), [(-.014, -.050), (.012, -.050), (.024, -.032), (.010, -.022), (.010, .022), (.024, .032), (.012, .050), (-.014, .050)], 'skin', 'gold', True)
    n = nrm(A(1, .5, .2)); gem(c + n * .20, n, .028, .040, 'shoulder.R', up=-ax)
def harness():
    for s_ in (1, -1):
        plate_on([(s_ * .03, 2.10), (s_ * .24, 2.13), (s_ * .46, 2.11)], [(s_ * .03, 2.005), (s_ * .24, 2.045), (s_ * .46, 1.985)], nu=10, nv=2)
        plate_on([(s_ * .02, 1.765), (s_ * .20, 1.745), (s_ * .42, 1.83)], [(s_ * .02, 1.665), (s_ * .20, 1.668), (s_ * .40, 1.73)], nu=10, nv=2)
    plate_on([(-.085, 2.03), (0, 2.03), (.085, 2.03)], [(-.035, 1.74), (0, 1.70), (.035, 1.74)], nu=4, nv=6)
    for s_ in (1, -1):
        filigree([(s_ * .07, 2.075), (s_ * .16, 2.10), (s_ * .27, 2.06), (s_ * .36, 2.085), (s_ * .42, 2.05)])
        filigree([(s_ * .06, 1.70), (s_ * .15, 1.73), (s_ * .24, 1.69), (s_ * .33, 1.775), (s_ * .38, 1.76)])
    for s in (1, -1):
        strap([(s * .44, .22, 2.04), (s * .32, .50, 1.88), (s * .18, .50, 1.72), (s * .0, .40, 1.60)], .036, .030, 'skin', mir=False)
        strap([(s * .44, .22, 2.04), (s * .42, -.02, 2.22), (s * .42, -.22, 2.22), (s * .42, -.50, 2.08)], .045, .022, 'skin', mir=False, n=12)
        q, n = cast((s * .31, 2, 1.885), (0, -1, 0)); gem(q + n * .045, n, .034, .042, 'skin', mir=False)
        strap([(s * .42, .0, 1.77), (s * .47, -.16, 1.79), (s * .42, -.38, 1.78)], .032, .018, 'skin', mir=False, n=10)
    q, n = cast((0, 2, 1.63), (0, -1, 0)); diamond(q + A(0, .035, 0), (0, 1, .0), .085, .105, 'chest')
    plate_on([(-.46, 2.12), (-.2, 2.14), (0, 2.12), (.2, 2.14), (.46, 2.12)], [(-.14, 1.56), (-.08, 1.50), (0, 1.46), (.08, 1.50), (.14, 1.56)], front=False, nu=14, nv=10, off=.034, rim=.020)
    for s_ in (1, -1):      # เส้นทองรูปตัว V บนเกราะหลัง
        for a, c in (((.34, 2.06), (.03, 1.80)), ((.30, 1.90), (.02, 1.64)), ((.22, 1.74), (.02, 1.52)), ((.06, 2.12), (.10, 1.90))):
            filigree([(s_ * (a[0] + (c[0] - a[0]) * t), a[1] + (c[1] - a[1]) * t) for t in np.linspace(0, 1, 4)], front=False, r=.018, off=.058)
# ---------- เข็มขัด ----------
def belt():
    C, N = wrapring(BELT_Z, .120, .022, 'hips', 'gold', lift=.006)
    wrapring(BELT_Z - .085, .085, .014, 'hips', 'leather', lift=.004); wrapring(BELT_Z + .075, .060, .012, 'hips', 'leather', lift=.002)
    f = C[0]      # กลางหน้า
    c = A(0, f[1] + .055, BELT_Z - .005)
    band(c, (0, 1, 0), .122, .150, .06, .024, 'hips', mir=False, n=8, y=(0, 0, 1))
    diamond(c + A(0, .012, 0), (0, 1, 0), .075, .115, 'hips')
    for s in (1, -1):
        spike(c + A(s * .13, -.01, 0), (s, 0, .1), .11, .045, 'hips', mir=False, flat=.4, side=(0, 0, 1))
    spike(c + A(0, -.01, -.155), (0, 0, -1), .12, .048, 'hips', mir=False, flat=.4, side=(1, 0, 0))
    for i in (5, 11, 17): 
        for j in (i, len(C) - i): gem(C[j] + N[j] * .050, N[j], .030, .038, 'hips', mir=False)
# ---------- สนับเข่า สนับแข้ง ห่วงข้อเท้า แผ่นต้นขา ----------
def plate(O, c, Rm, depth, mat, bone, rim=.016, curve_=.10):      # แผ่นนูนจากเส้นรอบ (u, v) บนระนาบ + ขอบทอง
    n = len(O); P = [c + Rm @ A(u, v, -curve_ * u * u / .03) for u, v in O]; Q = [c + Rm @ A(u * .55, v * .55, depth) for u, v in O]; Bk = [p - Rm @ A(0, 0, .035) for p in P]
    V = P + Q + Bk; F = [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)] + [list(range(n, 2 * n))] + [[(i + 1) % n, i, i + 2 * n, (i + 1) % n + 2 * n] for i in range(n)] + [list(range(2 * n, 3 * n))[::-1]]; closed(V, F, mat, bone)
    for i in range(n): rod([P[i], P[(i + 1) % n]], rim, bone, n=1, sg=5)
def shins():
    ax = nrm(KNE - ANK)
    # ปลอกหน้าแข้ง
    ts = np.linspace(.10, .80, 5); rr = (.142, .145, .170, .184, .172); R = look_R(ax, (0, 1, 0)); th = np.linspace(0, TAU, 20, endpoint=False)
    P = np.stack([ANK + (KNE - ANK) * t + (np.cos(th)[:, None] * R[:, 0] + np.sin(th)[:, None] * R[:, 1]) * r + R[:, 1] * (-.012 if t > .3 else 0) for t, r in zip(ts, rr)]); V, F = ring_mesh(P, False); closed(V, F + [list(range(20))[::-1], [80 + j for j in range(20)]], 'armor', 'shin.R')
    for t, r, w in ((.13, .158, .10), (.76, .192, .07)): band(ANK + (KNE - ANK) * t, ax, r, r, w, .018, 'shin.R')
    Rm = look_R((0, 1, .08), (0, 0, 1)); Rm = np.stack([-Rm[:, 0], Rm[:, 1], Rm[:, 2]], 1)
    plate([(-.075, -.142), (0, -.182), (.075, -.142), (.105, .10), (0, .17), (-.105, .10)], ANK + (KNE - ANK) * .48 + A(0, .205, 0), Rm, .035, 'armor', 'shin.R')
    K = KNE + A(0, .215, .0)
    plate([(0, -.20), (.10, -.06), (.135, .09), (0, .16), (-.135, .09), (-.10, -.06)], K, Rm, .060, 'gold', 'shin.R', rim=.018)
    gem(K + A(0, .072, .01), (0, 1, .1), .040, .060, 'shin.R')
    spike(K + A(.09, -.02, .07), (.55, .25, 1), .17, .045, 'shin.R'); spike(K + A(-.09, -.02, .07), (-.45, .25, 1), .12, .035, 'shin.R')
    for t in (.30, .62):
        n = nrm(A(1, -.15, 0)); spike(ANK + (KNE - ANK) * t + n * .16, n + ax * .8, .13, .038, 'shin.R')
    # แผ่นต้นขาด้านนอก
    T = lerp(HIP, KNE, .42); q, n = cast(T + A(2, .03, 0), (-1, 0, 0))
    if q is not None:
        Rm = look_R((1, .35, 0), (0, 0, 1)); Rm = np.stack([-Rm[:, 0], Rm[:, 1], Rm[:, 2]], 1)
        plate([(-.09, .14), (0, .19), (.09, .14), (.075, -.10), (0, -.22), (-.075, -.10)], q + A(.012, .02, 0), Rm, .03, 'armor', 'thigh.R')
        gem(q + A(.055, .035, .04), (1, .35, 0), .030, .045, 'thigh.R')
    # สายรัดต้นขา
    for t, r in ((.20, .0), (.66, .0)):
        c = lerp(HIP, KNE, t); axis = nrm(KNE - HIP); Rm = look_R(axis, (0, 1, 0)); P = []
        for a in np.linspace(0, TAU, 20, endpoint=False):
            d = Rm[:, 0] * math.cos(a) + Rm[:, 1] * math.sin(a); o = c + d * .5; q, _ = cast(o, -d); r_ = .2 if q is None else min(np.linalg.norm(q - c), .235); P.append(c + d * (r_ + .006))
        P = np.array(P); N = nrm(P - c - axis * ((P - c) @ axis)[:, None]); sweep(P, N, np.broadcast_to(axis, P.shape), [(-.015, -.028), (.012, -.020), (.012, .020), (-.015, .028)], 'thigh.R', 'gold', True)
# ---------- ผ้า: แผ่นหนา ปลายแหลม ขอบทอง ----------
def panel(rows, bone, mir=False, mat='cloth', nu=8, th=.014, fold=.014, trim=.020):      # rows = [(กลาง xyz, ครึ่งกว้างเวกเตอร์)] จากเอวลงปลาย
    C = curve([r[0] for r in rows], 10); W = curve([r[1] for r in rows], 10); u = np.linspace(-1, 1, nu + 1)
    S = C[:, None] + W[:, None] * u[None, :, None]; T = np.gradient(S, axis=0); N = nrm(np.cross(np.gradient(S, axis=1), T)); 
    if (N[5, nu // 2] @ (C[5] - A(0, -.06, C[5][2]))) < 0: N = -N
    k = np.linspace(0, 1, 11)[:, None]; S = S + N * (fold * np.sin(u * 3 * math.pi)[None] * k)[..., None]
    n, m = 11, nu + 1; V = np.concatenate([(S + N * th / 2).reshape(-1, 3), (S - N * th / 2).reshape(-1, 3)]); F = []; o = n * m
    for i in range(n - 1):
        for j in range(m - 1): a = i * m + j; F.append([a, a + 1, a + m + 1, a + m]); F.append([o + a + m, o + a + m + 1, o + a + 1, o + a])
    edge = [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, m)] + [(i, m - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(m - 2, 0, -1)]
    for k_ in range(len(edge)):
        a, b = edge[k_], edge[(k_ + 1) % len(edge)]; a, b = a[0] * m + a[1], b[0] * m + b[1]; F.append([a, b, o + b, o + a])
    F = vol(V - V.mean(0), F); uvw = np.stack([np.repeat(np.linspace(0, 1, n), m), np.tile(u, n)], 1); put(V, F, mat, bone, mir=mir, smooth=True, tag='cloth', st=np.concatenate([uvw, uvw]), low=.3)
    line = [S[i, j] for i, j in edge[:n + m - 1 + n - 1]]; nl = [N[i, j] for i, j in edge[:n + m - 1 + n - 1]]; P = np.array(line); Nn = np.array(nl); Tn = nrm(np.gradient(P, axis=0)); B = nrm(np.cross(Tn, Nn))
    sweep(P, Nn, B, [(-th * .9, -trim), (th * .9, -trim), (th * .9, trim * .3), (-th * .9, trim * .3)], bone, 'gold', mir, close=False)
    return S, N
def skirt():
    X = lambda w: (w, 0, 0); n0 = len(OUT)
    S, N = panel([((0, .27, 1.31), X(.165)), ((0, .315, 1.08), X(.140)), ((0, .315, .82), X(.135)), ((0, .29, .58), X(.095)), ((0, .28, .40), X(.008))], 'front1')
    chevrons(S, N, 'front2')
    p, n = S[3, 4], N[3, 4]; diamond(p + n * .025, n, .055, .10, 'front1', mat='gold'); spike(S[6, 4] + N[6, 4] * .015, (0, .05, -1), .20, .04, 'front2', mir=False, flat=.3, side=(1, 0, 0))
    panel([((0, -.33, 1.31), X(.21)), ((0, -.40, 1.08), X(.20)), ((0, -.44, .80), X(.20)), ((0, -.44, .56), X(.13)), ((0, -.43, .36), X(.008))], 'back1')
    for s in (1, -1):
        # ข้างหน้า และ ข้างหลัง (แยกขาได้)
        panel([((s * .295, .185, 1.31), (.085, -.075 * s, 0)), ((s * .385, .165, 1.08), (.080, -.07 * s, 0)), ((s * .43, .14, .90), (.055, -.05 * s, 0)), ((s * .46, .13, .76), (.005, -.004 * s, 0))], 'side.R' if s > 0 else 'side.L', nu=5, fold=.008)
        panel([((s * .355, -.20, 1.31), (.085, .12 * s, 0)), ((s * .47, -.27, 1.04), (.085, .12 * s, 0)), ((s * .52, -.33, .78), (.07, .095 * s, 0)), ((s * .55, -.36, .56), (.006, .008 * s, 0))], 'side.R' if s > 0 else 'side.L', nu=6)
    for p in OUT[n0:]: p.V = warp(p.V)
def extras():
    for y, w in ((.03, .024), (-.085, .032)):      # สายคาดหลังเท้า
        P = []
        for a in np.linspace(-1.75, 1.75, 13):
            c = A(.59, y, .06); d = A(math.sin(a), 0, math.cos(a)); q, _ = cast(c + d * .6, -d); P.append(q + d * .008 if q is not None else c + d * .15)
        P = np.array(P); N = nrm(P - A(.59, y, .04)); sweep(P, N, np.broadcast_to(A(0, 1., 0), P.shape), [(-.012, -w), (.016, -w * .8), (.016, w * .8), (-.012, w)], 'foot.R', 'gold', True, close=False)
    gem((.59, .05, .20), (0, .45, 1), .028, .036, 'foot.R', up=(0, 1, 0))
    for z, L, w, y in ((1.30, .30, .085, -.04), (1.27, .22, .065, .12), (1.27, .22, .065, -.20)):      # แผ่นแหลมข้างสะโพก
        q, n = cast((2, y, z), (-1, 0, 0)); q = A(min(q[0], .40) if q is not None else .36, y, z)
        spike(q + A(.02, 0, .04), (.62, y * .6, -.75), L, w, 'hips', flat=.3, side=np.cross((.62, 0, -.75), (1, 0, 0)) if False else (0, 1, 0))
def tassets():      # เกราะกระโปรงหน้าต้นขา 2 ชั้น + อัญมณีม่วง
    Rm = np.stack([A(1, 0, 0), A(0, 0, 1.), A(0, 1, 0)], 1)
    for z, w, h_, x, off in ((1.20, .125, .14, .335, .040), (1.02, .10, .14, .39, .030)):
        q, n = cast((x, 2, z), (0, -1, 0)); y = (q[1] if q is not None else .25) + off; R_ = rz(-22) @ rx(-6)
        plate([(-w, h_ * .8), (0, h_), (w, h_ * .8), (w * .85, -h_ * .4), (0, -h_ * 1.25), (-w * .85, -h_ * .4)], A(x, y, z), R_ @ Rm, .030, 'armor', 'thigh.R', rim=.018)
        gem(A(x, y, z) + R_ @ A(0, .045, .01), tuple(R_ @ A(0, 1, 0)), .034, .048, 'thigh.R', mat='violet')
def chevrons(S, N, bone):      # ลายบั้งทองบนผ้าหน้า
    for i in (5, 7):
        P = [S[i - 1, 1] + N[i - 1, 1] * .016, S[i, 4] + N[i, 4] * .020, S[i - 1, 7] + N[i - 1, 7] * .016]
        for a, b_ in ((P[0], P[1]), (P[1], P[2])): rod([a, b_], .011, bone, mir=False, n=1, sg=4)
def build(bv):
    make_skin(*bv, more=[p for p in OUT if p.tag == 'foot']); crown(); halo(); pauldrons(); bracers(); harness(); belt(); shins(); skirt(); extras(); armplates(); tassets()
