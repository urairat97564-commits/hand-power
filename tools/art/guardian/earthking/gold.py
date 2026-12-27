# เครื่องทองของราชาธรณี: มงกุฎ รัศมีหนาม เกราะไหล่ โซ่+เหรียญ ปลอกแขน เข็มขัด สนับเข่า ห่วงข้อเท้า ใบมีดหลัง
import math, numpy as np
from body import *
def ring_mesh(P, sec, close=True):      # กวาดหน้าตัดตามวง: P[n][m] = จุด
    n, m = P.shape[:2]; F = []
    for i in range(n if close else n - 1):
        for j in range(m): a, b = i * m + j, i * m + (j + 1) % m; c, d = ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m; F.append([a, c, d, b])
    return P.reshape(-1, 3), F
def vol(V, F):      # ให้หน้าหันออก
    s = 0
    for f in F:
        for k in range(1, len(f) - 1): s += np.dot(V[f[0]], np.cross(V[f[k]], V[f[k + 1]]))
    return F if s > 0 else [f[::-1] for f in F]
def sweep(C, N, B, sec, bone, mat, mir, close=True, smooth=False, tag='gold', caps=False, ta=False):      # sec = [(ตาม N, ตาม B)]
    P = np.stack([C + N * a + B * b for a, b in sec], 1) if np.ndim(sec) == 2 else np.stack([C + N * s[:, :1] + B * s[:, 1:] for s in np.swapaxes(sec, 0, 1)], 1); V, F = ring_mesh(P, sec, close)
    if caps: m = P.shape[1]; F += [list(range(m))[::-1], [(len(C) - 1) * m + j for j in range(m)]]
    n_, m = P.shape[:2]; arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; bb = np.array([q[1] for q in sec], float); b = np.array([q[0 if ta else 1] for q in sec], float); st = np.stack([np.repeat(arc, m), np.tile(b / max(np.abs(b).max(), 1e-9), n_)], 1)
    ix = np.arange(0, n_, max(1, n_ // 12)) if close else np.r_[np.arange(0, n_ - 1, max(1, n_ // 5)), n_ - 1]; a_ = np.array([q[0] for q in sec]); jx = sorted({int(np.argmin(bb)), int(np.argmax(a_)), int(np.argmax(bb)), int(np.argmin(a_))}); LV, LF = ring_mesh(P[ix][:, jx], None, close)
    return put(V, vol(V - V.mean(0), F), mat, bone, mir=mir, smooth=smooth, tag=tag, st=st, low=(LV, vol(LV - LV.mean(0), LF)))
def band(c, axis, rx, ry, w, t, bone, mir=True, n=28, mat='gold', y=(0, 1, 0), rim=True):      # ห่วงแบนคาดรอบ
    R = look_R(axis, y); th = np.linspace(0, TAU, n, endpoint=False); C = A(*c) + np.cos(th)[:, None] * R[:, 0] * rx + np.sin(th)[:, None] * R[:, 1] * ry; N = nrm(np.cos(th)[:, None] * R[:, 0] / rx + np.sin(th)[:, None] * R[:, 1] / ry); Z = np.broadcast_to(R[:, 2], C.shape)
    sec = [(-t, -w / 2), (t * .7, -w / 2), (t * 1.25, -w * .36), (t * .55, -w * .28), (t * .55, w * .28), (t * 1.25, w * .36), (t * .7, w / 2), (-t, w / 2)] if rim else [(-t, -w / 2), (t, -w / 2), (t, w / 2), (-t, w / 2)]
    sweep(C, N, Z, sec, bone, mat, mir)
def rod(pts, r, bone, mir=True, n=14, sg=6, mat='gold'):
    t = np.linspace(0, 1, n + 1); C = bez(pts, t); T, U, X = frames(C, (0, 0, 1) if abs(nrm(C[-1] - C[0])[2]) < .9 else (0, 1, 0)); a = np.linspace(0, TAU, sg, endpoint=False); rr = np.broadcast_to(r, (n + 1,)) if np.ndim(r) < 2 else r
    P = C[:, None] + (U[:, None] * np.cos(a)[None, :, None] + X[:, None] * np.sin(a)[None, :, None]) * np.asarray(rr)[:, None, None]; V, F = ring_mesh(P, None, False); F += [list(range(sg))[::-1], [n * sg + j for j in range(sg)]]; put(V, vol(V - V.mean(0), F), mat, bone, mir=mir, smooth=False, tag='gold')
def spike(base, d, L, w, bone, mir=True, flat=.55, side=None, mat='gold', collar=True):      # หนามทรงใบมีดสี่เหลี่ยม
    base, d = A(*base), nrm(A(*d)); s = A(*side) if side is not None else np.cross(d, A(0, 1, 0)); s = nrm(s - d * (s @ d)); u = np.cross(d, s); P = []
    for t, k in ((0, .75), (.22, 1.0), (.55, .60)): P += [base + d * L * t + s * w * k, base + d * L * t + u * w * k * flat, base + d * L * t - s * w * k, base + d * L * t - u * w * k * flat]
    P.append(base + d * L); F = []
    for i in range(2):
        for j in range(4): a, b = i * 4 + j, i * 4 + (j + 1) % 4; F.append([a, b, b + 4, a + 4])
    F += [[8 + j, 8 + (j + 1) % 4, 12] for j in range(4)]; F.append([3, 2, 1, 0]); V = np.array(P); LV = V[[4, 5, 6, 7, 12, 0, 1, 2, 3]]; LF = [[j, (j + 1) % 4, 4] for j in range(4)] + [[5 + j, 5 + (j + 1) % 4, (j + 1) % 4, j] for j in range(4)]; put(V, vol(V - V.mean(0), F), mat, bone, mir=mir, tag='gold', low=(LV, vol(LV - LV.mean(0), LF)))
    if collar: band(base + d * L * .06, d, w * .95, w * .95 * max(flat, .7), L * .10, w * .10, bone, mir=mir, n=8, y=u, rim=False)
def cone(base, d, L, w, bone, mir=True, n=10):      # หนามกรวยกลม
    base, d = A(*base), nrm(A(*d)); R = look_R(d, (0, 1, 0) if abs(d[1]) < .9 else (0, 0, 1)); th = np.linspace(0, TAU, n, endpoint=False); e = np.cos(th)[:, None] * R[:, 0] + np.sin(th)[:, None] * R[:, 1]
    V = np.concatenate([base + e * w * .8, base + d * L * .16 + e * w, base + d * L * .6 + e * w * .48, [base + d * L]]); F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(2) for j in range(n)] + [[2 * n + j, 2 * n + (j + 1) % n, 3 * n] for j in range(n)] + [list(range(n))[::-1]]
    LV = np.concatenate([base + e[::2] * w, [base + d * L]]); m = len(LV) - 1; LF = [[j, (j + 1) % m, m] for j in range(m)] + [list(range(m))[::-1]]
    put(V, vol(V - V.mean(0), F), 'gold', bone, mir=mir, tag='gold', low=(LV, vol(LV - LV.mean(0), LF)))
def gem(c, n, rx, ry, bone, mir=True, bezel=True, up=(0, 0, 1), depth=.6, drop=False):      # ทับทิมเจียระไน + กรอบทอง
    n = nrm(A(*n)); R = look_R(n, up); c = A(*c); k = 16 if drop else 8; a = (np.arange(k) + .5) / k * TAU
    def outline(a):      # drop = หยดน้ำ ปลายแหลมขึ้น
        u = np.clip(np.sin(a), 0, 1) if drop else 0 * a; return np.cos(a)[:, None] * R[:, 0] * rx * (1 - .62 * u ** 2)[:, None] + (np.sin(a) * (1 + .45 * u ** 4) - (.15 if drop else 0))[:, None] * R[:, 1] * ry
    e = outline(a); h = min(rx, ry) * depth
    V = np.concatenate([c + e, c + e * .62 + n * h]); F = [[i, (i + 1) % k, (i + 1) % k + k, i + k] for i in range(k)] + [list(range(k, 2 * k))] + [list(range(k))[::-1]]
    la = a[::2 if not drop else 3]; m = len(la); LV = np.concatenate([c + outline(la), [c + n * h]]); LF = [[j, (j + 1) % m, m] for j in range(m)]
    put(V, vol(V - V.mean(0), F), 'ruby', bone, mir=mir, tag='gem', low=(LV, vol(LV - c, LF)))
    if bezel: th = np.linspace(0, TAU, 20 if drop else 12, endpoint=False); C = c + outline(th) * 1.14; N = nrm(C - c); t = min(rx, ry) * .22; sweep(C, N, np.broadcast_to(n, C.shape), [(-t, -t), (t * 1.3, -t), (t * .8, t * 1.4), (-t * .6, t * 1.4)], bone, 'gold', mir)
# ---------- มงกุฎ ----------
CC, CRX, CRY = A(0, .150, 3.095), .275, .285
def crown():
    ax = nrm(A(0, -.10, 1)); band(CC, ax, CRX, CRY, .125, .022, 'head', mir=False, n=36)
    band(CC + ax * .085, ax, CRX * 1.015, CRY * 1.015, .028, .016, 'head', mir=False, n=36, rim=False)
    def at(deg, up=.05, out=1.0): a = math.radians(deg); return CC + A(math.sin(a) * CRX * out, math.cos(a) * CRY * out, 0) + ax * up, nrm(A(math.sin(a) / CRX, math.cos(a) / CRY, 0))
    for deg, L, w, lean, back in ((0, .47, .105, .10, 0), (36, .27, .068, .34, 0), (72, .40, .082, .40, .12), (112, .27, .068, .44, .45), (150, .48, .084, .34, .95)):
        for s in ((1,) if deg == 0 else (1, -1)):
            p, o = at(deg * s); d = nrm(A(0, -back, 1) + o * lean); spike(p, d, L, w, 'head', mir=False, flat=.45, side=np.cross(o, (0, 0, 1)))
    for deg, L in ((18, .17), (54, .22), (92, .16), (132, .24), (180, .38)):
        for s in ((1,) if deg == 180 else (1, -1)):
            p, o = at(deg * s, .06); spike(p, nrm(A(0, -(deg > 100) * .7, 1) + o * .45), L, .042, 'head', mir=False, side=np.cross(o, (0, 0, 1)), collar=False)
    p, o = at(0, .17, 1.07); gem(p, o, .050, .105, 'head', mir=False, depth=.9)
    for deg in (0, 40, 82, 128):
        for s in ((1,) if deg == 0 else (1, -1)):
            p, o = at(deg * s, -.004, 1.09); gem(p, o, .036 if deg == 0 else .026, .042 if deg == 0 else .030, 'head', mir=False)
# ---------- รัศมีวงแหวนหลังศีรษะ ----------
HC, HR = A(0, -.81, 2.75), .615
def halo():
    n0 = len(OUT); th = np.linspace(0, TAU, 56, endpoint=False); N = np.stack([np.sin(th), 0 * th, np.cos(th)], 1); Y = np.broadcast_to(A(0, 1., 0), N.shape)
    sweep(HC + N * HR, N, Y, [(-.082, -.028), (-.070, -.052), (-.050, -.062), (.050, -.062), (.070, -.052), (.082, -.028), (.082, .028), (.070, .052), (.050, .062), (.030, .045), (-.030, .045), (-.050, .062), (-.070, .052), (-.082, .028)], 'halo', 'gold', False, ta=True)
    sweep(HC + N * (HR - .165), N, Y, [(-.022, 0), (-.015, -.018), (0, -.025), (.015, -.018), (.022, 0), (.015, .018), (0, .025), (-.015, .018)], 'halo', 'gold', False)
    for i in range(14):
        a = TAU * i / 14; d = A(math.sin(a), 0, math.cos(a)); cone(HC + d * (HR + .065), d, .22, .058, 'halo', mir=False)
    for a in (0, 180):
        d = A(0, 0, math.cos(math.radians(a)))
        for s in (1, -1): gem(HC + d * HR + A(0, .062 * s, 0), (0, s, 0), .052, .072, 'halo', mir=False, up=(0, 0, 1))
    for i in range(8):
        a = TAU * (i + .5) / 8; d = A(math.sin(a), 0, math.cos(a)); rod([HC + d * (HR - .165), HC + d * (HR - .11), HC + d * (HR - .06)], .018, 'halo', mir=False, n=2, sg=6)
    R = euler(20, 0, 0)
    for p in OUT[n0:]: p.V = (p.V - HC) @ R.T + HC; p.low = None if p.low is None else ((p.low[0] - HC) @ R.T + HC, p.low[1]); p.free = True
    n1 = len(OUT); rod([(.15, -.62, 2.18), (.17, -.56, 2.20), (.20, -.46, 2.30)], .036, 'halo', n=6, sg=6)
    for p in OUT[n1:]: p.free = True
# ---------- เกราะไหล่ซ้อนชั้น ----------
def cap(c, R, r, lat0, bone, mat='armor', nu=14, nv=5, th=.045):      # โดมครึ่งทรงรี คืนเส้นขอบ
    c, r = A(*c), A(*r)
    def pts(lat, k=1.): 
        lon = np.linspace(0, TAU, nu, endpoint=False); q = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.full(nu, np.sin(lat))], 1); return c + (q * r * k) @ R.T
    lats = np.linspace(lat0, math.pi / 2 - .12, nv); P = [pts(l) for l in lats]; V = np.concatenate(P + [pts(lat0, .86)]); F = []
    for i in range(nv - 1):
        for j in range(nu): a, b = i * nu + j, i * nu + (j + 1) % nu; F.append([a, b, b + nu, a + nu])
    F.append([(nv - 1) * nu + j for j in range(nu)])
    for j in range(nu): a, b = j, (j + 1) % nu; F.append([b, a, nv * nu + a, nv * nu + b])
    put(V, F, mat, bone, tag='gold'); return pts
def rimring(pts, lat, bone, w=.04, k=1.02):
    C = pts(lat, k); m = C.mean(0); N = nrm(C - m); Z = nrm(np.cross(N, np.roll(C, -1, 0) - np.roll(C, 1, 0))); Z = np.where((Z @ (pts(1.4) - m).mean(0))[:, None] < 0, -Z, Z)
    sweep(C, N, Z, [(-w * .5, -w), (w * .65, -w), (w, 0), (w * .5, w * .8), (-w * .5, w * .5)], bone, 'gold', True)
def pauldrons():
    b = 'pauldron.R'; R = euler(0, 34, 0); c = A(.93, -.03, 2.41); r = (.47, .47, .38)
    p = cap(c, R, r, -.12, b, nu=18, nv=6); rimring(p, -.10, b, .075, 1.03)
    def surf(d, k=1.0): d = nrm(A(*d)); q = d / A(*r); t = 1 / np.linalg.norm(q); return c + R @ (d * t * k), nrm(R @ (d * t / A(*r) ** 2))
    d0 = nrm(A(.50, .80, .34)); u = nrm(np.cross(A(0, 0, 1), d0)); v = np.cross(d0, u)
    q, n = surf(d0, 1.04); gem(q, n, .112, .140, b, up=(0, 0, 1), drop=True, depth=.8)
    arch = [surf(d0 + u * a + v * h, 1.045)[0] for a, h in ((.47, -.34), (.40, .10), (.20, .40), (0, .56), (-.20, .40), (-.40, .10), (-.47, -.34))]
    for a, bb in ((0, 3), (3, 6)): rod(arch[a:bb + 1], .034, b, n=12, sg=8)
    for d, L, w in (((.20, 0, 1), .36, .095), ((.85, .05, .55), .30, .085), ((.55, -.65, .55), .26, .075)):
        q, n = surf(d, .97); cone(q, nrm(n * .8 + A(.12, 0, .55)), L, w, b)
# ---------- โซ่ เหรียญ ----------
MED = A(0, .575, 1.885)
def link(c, t, n, a, w, r, bone, mir):
    t = nrm(t); n = nrm(n - t * (n @ t)); s = np.cross(t, n); th = np.linspace(0, TAU, 9, endpoint=False); C = c + np.outer(np.cos(th) * a, t) + np.outer(np.sin(th) * w, s); N = nrm(np.outer(np.cos(th) / a, t) + np.outer(np.sin(th) / w, s)); sweep(C, N, np.broadcast_to(n, C.shape), [(r, 0), (0, r), (-r, 0), (0, -r)], bone, 'gold', mir)
def strip(C, N, Bn, sec, bone):      # แผ่นทองตามเส้น หน้าตัดเปลี่ยนความกว้างได้
    n, m = sec.shape[:2]; P = C[:, None] + N[:, None] * sec[:, :, :1] + Bn[:, None] * sec[:, :, 1:]; V, F = ring_mesh(P, None, False); F += [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]]
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; st = np.stack([np.repeat(arc, m), (sec[:, :, 1] / np.abs(sec[:, :, 1]).max(1, keepdims=True)).ravel()], 1); LV, LF = ring_mesh(P[[0, 3, 6]][:, [0, 1, 6, 7]], None, False)
    put(V, vol(V - V.mean(0), F), 'gold', bone, tag='gold', st=st, low=(LV, vol(LV - LV.mean(0), LF)))
def chain():
    P = [(.78, .36, 2.52), (.60, .52, 2.26), (.36, .575, 2.02), (.13, .575, 1.895)]
    for k, (t0, t1, w) in enumerate(((.00, .36, .082), (.31, .68, .095), (.63, 1.0, .108))):      # แผ่นทองซ้อน 3 ชั้น
        t = np.linspace(t0, t1, 7); C = bez(P, t) + A(0, .012 * k, 0); T = nrm(np.gradient(C, axis=0)); N = nrm(A(0, 1, 0) - T * T[:, 1:2]); Bn = np.cross(T, N); f = 1 - .30 * np.abs(np.linspace(-1, 1, 7)) ** 3
        sec = np.array([[(-.02, -w), (.022, -w), (.040, -w * .78), (.020, -w * .62), (.020, w * .62), (.040, w * .78), (.022, w), (-.02, w)]]).repeat(7, 0); sec[:, :, 1] *= f[:, None]
        sweep(C, N, Bn, sec, 'chest', 'gold', True, close=False, caps=True) if False else strip(C, N, Bn, sec, 'chest')
    for t, k in ((.17, .9), (.50, 1.15)): p = bez(P, t); gem(p + A(0, .052, 0), (.1, 1, .1), .046 * k, .056 * k, 'chest', depth=.8)
    # เหรียญกลมเรืองแสง
    n0 = len(OUT)
    band(MED, (0, 1, .06), .155, .155, .07, .032, 'chain2', mir=False, n=32, y=(0, 0, 1))
    band(MED + A(0, .025, 0), (0, 1, .06), .095, .095, .045, .018, 'chain2', mir=False, n=28, y=(0, 0, 1), rim=False)
    th = np.linspace(0, TAU, 24, endpoint=False)
    for rad, y0, y1, mat in ((.175, -.04, .012, 'golddk'), (.088, 0, .065, 'glow')):
        V = np.array([MED + A(rad * math.cos(a), y0, rad * math.sin(a)) for a in th] + [MED + A(rad * .7 * math.cos(a), y1, rad * .7 * math.sin(a)) for a in th]); F = [[i, (i + 1) % 24, (i + 1) % 24 + 24, i + 24] for i in range(24)] + [list(range(24, 48)), list(range(24))[::-1]]; put(V, vol(V - V.mean(0), F), mat, 'chain2', mir=False, tag='gold')
    for i in range(8):
        a = TAU * i / 8; d = A(math.sin(a), 0, math.cos(a)); spike(MED + d * .165, d, .17 if i == 4 else .10, .042, 'chain2', mir=False, flat=.45, side=np.cross(d, (0, 1, 0)), collar=False)
    grow(n0, MED, A(1.25, 1.0, 1.25))
# ---------- ปลอกแขน สนับเข่า ข้อเท้า เข็มขัด ----------
def grow(n, c, k):
    for p in OUT[n:]: p.V = c + (p.V - c) * k; p.low = None if p.low is None else (c + (p.low[0] - c) * k, p.low[1])
def limbgear():
    ax = nrm(WRI - ELB); F = lambda t: ELB + (WRI - ELB) * t
    band(F(.34), ax, .325, .325, .105, .026, 'elbow.R'); band(F(.92), ax, .385, .385, .135, .030, 'twist.R')
    for t, r in ((.34, .355), (.92, .418)):
        for d0 in ((.75, .65, 0), (.9, -.45, .0)) if t > .5 else ((.75, .65, 0),):
            n = nrm(A(*d0) - ax * (A(*d0) @ ax)); gem(F(t) + n * r, n, .048, .062, 'elbow.R', up=-ax)
    n = nrm(A(.7, .7, .1)); spike(F(.34) + nrm(A(.5, -.8, .2)) * .33, (.45, -.8, .35), .17, .05, 'elbow.R')
    ax = nrm(ANK - KNE); band(KNE + (ANK - KNE) * .86, ax, .325, .335, .12, .028, 'shin.R')
    n = nrm(A(.2, 1, .05)); gem(KNE + (ANK - KNE) * .86 + n * .355, n, .04, .048, 'shin.R')
    # สนับเข่า: โล่ปลายแหลมลง
    K = KNE + A(.03, .265, .02); O = [(-.14, -.04, .10), (0, .0, .17), (.14, -.04, .10), (.12, -.03, -.07), (0, .005, -.22), (-.12, -.03, -.07)]; V = np.array([K + A(*p) for p in O] + [K + A(p[0] * .72, p[1] + .05, p[2] * .72) for p in O] + [K + A(*p) - A(0, .05, 0) for p in O])
    F = [[i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6] for i in range(6)] + [list(range(6, 12))] + [[(i + 1) % 6, i, i + 12, (i + 1) % 6 + 12] for i in range(6)] + [list(range(12, 18))[::-1]]; put(V, vol(V - V.mean(0), F), ['gold'] * 6 + ['golddk'] + ['gold'] * 7, 'shin.R', tag='gold'); gem(K + A(0, .055, 0), (0, 1, 0), .045, .06, 'shin.R')
def belt():
    band((0, -.015, 1.455), (0, .03, 1), .525, .40, .10, .030, 'hips', mir=False, n=44)
    th = np.linspace(0, TAU, 8, endpoint=False); band((0, .425, 1.45), (0, 1, 0), .115, .115, .06, .030, 'hips', mir=False, n=8, y=(0, 0, 1)); gem((0, .448, 1.45), (0, 1, 0), .072, .085, 'hips', mir=False, bezel=False)
    for x, y in ((.36, .295), (.50, -.10)): n = nrm(A(x / .525 ** 2, y / .4 ** 2, 0)); gem(A(x, y, 1.455) + n * .035, n, .04, .048, 'hips')
def blade(pts, w, t, bone, mat='gold', mir=False):      # แผ่นยาวหน้าตัดเพชร: pts = [(y, z, ครึ่งกว้าง)]
    V = []
    for y, z, k in pts: V += [(k * w, y, z), (0, y + t, z), (-k * w, y, z), (0, y - t, z)]
    n = len(pts); F = [[i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j] for i in range(n - 1) for j in range(4)] + [[3, 2, 1, 0], [(n - 1) * 4 + j for j in range(4)]]; V = np.array(V, float); put(V, vol(V - V.mean(0), F), mat, bone, mir=mir, tag='gold')
    for s in (-1, 1):      # ขอบทอง
        for i in range(n - 1): a, b = pts[i], pts[i + 1]; rod([(s * a[2] * w, a[0], a[1]), (s * (a[2] + b[2]) * w / 2, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (s * b[2] * w, b[0], b[1])], .019, bone, mir=False, n=2, sg=5)
def backblade():
    blade([(-.44, 1.60, .55), (-.50, 1.46, .95), (-.52, 1.30, .62), (-.54, .95, .80), (-.55, .66, .55), (-.55, .36, .03)], .14, .040, 'blade1', mat='armor')
    rod([(0, -.56, 1.55), (0, -.595, 1.0), (0, -.585, .55)], .020, 'blade1', mir=False, n=8, sg=5)
    rod([(.02, -.49, 1.50), (.14, -.51, 1.54), (.24, -.47, 1.66)], .028, 'blade1', n=8)
    rod([(0, -.45, 1.55), (0, -.46, 1.95), (0, -.50, 2.10)], .030, 'chest', mir=False, n=8); gem((0, -.53, 1.50), (0, -1, 0), .06, .08, 'blade1', mir=False)
def backblade_():
    n0 = len(OUT); backblade()
    for p in OUT[n0:]: mv = lambda V: (V - A(0, -.5, 1.55)) * A(1, 1, .92) + A(0, -.66, 1.82); p.V = mv(p.V); p.low = None if p.low is None else (mv(p.low[0]), p.low[1]); p.free = True
def frontplate():      # แผ่นหินห้อยหน้า
    for i, (z, h, w, y) in enumerate(((1.245, .11, .145, .385), (1.045, .105, .12, .40), (.875, .085, .085, .40))):
        rock((0, y, z), (w, .055, h), 'front1' if i == 0 else 'front2', seed=130 + i, mir=False, bev=.016)
    band((0, .40, 1.345), (0, 0, 1), .14, .07, .05, .018, 'front1', mir=False, n=16)
def tilt(n, c, deg):      # เอนรัศมีไปข้างหลัง
    R = euler(deg, 0, 0)
    for p in OUT[n:]: p.V = (p.V - c) @ R.T + c
def build():
    OUT.clear(); crown(); halo(); pauldrons(); chain(); limbgear(); belt(); backblade_(); frontplate(); return list(OUT)
