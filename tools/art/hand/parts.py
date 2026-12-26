# ของบนมือ: เล็บ เส้นลายมือ ถุงมือ เกราะ แหวน กำไล · ทุกชิ้นทาบจากผิวที่ปั้นไว้
import numpy as np, bpy
from mathutils import Vector
from spec import *
from rig import weights, Mush
SLOT = 'skin nail knit knit2 leather steel gold silver silk linen bead c1 line'.split(); SL = {k: i for i, k in enumerate(SLOT)}
HEM = {0: [2.75, 2.9, 2.8, 2.45, None], 2: [2.45, 2.6, 2.5, 2.2, None], 4: [3.3, 2.6, 3.4, 2.35, None]}
class Parts:
    def __init__(s, h, T, hi): s.h = h; s.T = T; s.hi = hi; s.L = []; s.G = []
    def ray(s, c, d, far=5.):
        p, n, i, l = s.T.ray_cast(Vector(c), Vector(d), far); return np.array(p) if p else np.asarray(c, float) + np.asarray(d, float)
    def add(s, P, F, slot, bone=None, N=None, mul=1., Iw=None):
        P = np.array(P, float); F = [tuple(int(i) for i in f) for f in F]; n = len(P)
        if N is None:
            N = np.zeros((n, 3))
            for f in F:
                for k in range(len(f)): a, b, c = P[f[k]], P[f[(k + 1) % len(f)]], P[f[k - 1]]; x = np.cross(b - a, c - a); N[f[k]] += x
            N = nz(N)
        if Iw is not None: I, w = Iw
        elif bone is not None: I = np.zeros((n, 4), int); I[:, 0] = bone; w = np.zeros((n, 4)); w[:, 0] = 1
        else:
            I = np.zeros((n, 4), int); w = np.zeros((n, 4))
            for a, p in enumerate(P):
                acc = {}
                for co_, ix, ds in s.kd.find_n(Vector(p), 4):
                    for b, q in zip(s.SI[ix], s.Sw[ix]): acc[b] = acc.get(b, 0) + q / (ds + .05) ** 2
                t = sorted(acc.items(), key=lambda x: -x[1])[:4]; z = sum(x[1] for x in t)
                for k, (b, q) in enumerate(t): I[a, k] = b; w[a, k] = q / z
        s.L.append(dict(P=P, N=np.array(N), I=I, w=w, F=F, slot=SL[slot], mul=np.ones((n, 3)) * np.asarray(mul))); return s.L[-1]
    def on(s, g, a, t, off=0.):      # จุดบนผิวนิ้ว: s = a มุม t (0 = หลังนิ้ว) ลอยขึ้น off
        p, d, u, b = s.h.at(s.h.D[g], a); e = u * np.sin(t) + b * np.cos(t); q = s.ray(p, e, 3); return q + e * off
    def bone(s, g, a): f = s.h.D[g]; return g * 15 + 4 + 5 * s.h.seg(f, a)
    def grid(s, fn, nu, nv, slot, bone=None, close=False, mul=1., out=None):      # แผ่นจาก fn(u, v)
        P = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + (0 if close else 1))]; w = nu + (0 if close else 1); F = [(j * w + i, j * w + (i + 1) % w, j * w + w + (i + 1) % w, j * w + w + i) for j in range(nv) for i in range(nu)]
        L = s.add(P, F, slot, bone, mul=mul); c = np.mean(L['P'], 0) if out is None else np.asarray(out)
        if ((L['P'] - c) * L['N']).sum() < 0: L['N'] = -L['N']
        return L
    def ring(s, C, r, slot, bone=None, m=6, flat=1., Nn=None):      # ท่อปิดรอบวงจุด C
        C = np.array(C); n = len(C); t = nz(np.roll(C, -1, 0) - np.roll(C, 1, 0)); o = nz(C - C.mean(0)) if Nn is None else nz(Nn); o = nz(o - t * (o * t).sum(1, keepdims=True)); b = np.cross(t, o); a = np.linspace(0, 2 * np.pi, m, endpoint=False); P = []; N = []
        for j in range(m): e = o * np.cos(a[j]) * flat + b * np.sin(a[j]); P.append(C + e * r); N.append(nz(o * np.cos(a[j]) + b * np.sin(a[j]) * flat))
        P = np.stack(P, 1).reshape(-1, 3); N = np.stack(N, 1).reshape(-1, 3); F = [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(n) for j in range(m)]; L = s.add(C, [], slot, None, C) if bone is None else None
        if L is not None: s.L.pop(); return s.add(P, F, slot, None, N, Iw=(np.repeat(L['I'], m, 0), np.repeat(L['w'], m, 0)))
        return s.add(P, F, slot, bone, N)
    def band(s, g, a, r, slot, off=.0, flat=1., rigid=False, tilt=0.): n = 18 if s.hi else 10; t = np.linspace(0, 2 * np.pi, n, endpoint=False); return s.ring([s.on(g, a + tilt * np.cos(x), x, off) for x in t], r, slot, s.bone(g, a) if rigid else None, 6 if s.hi else 4, flat)
    def wrist(s, y, off, n): t = np.linspace(0, 2 * np.pi, n, endpoint=False); return np.array([s.ray((np.sin(x) * .9, y, .05), nz(A_(np.sin(x) * 1.25, 0, np.cos(x)))) + nz(A_(np.sin(x) * 1.0, 0, np.cos(x))) * o_ for x, o_ in zip(t, np.broadcast_to(off, n))])
    def cuff(s, prof, slot, rib=None, mul=1.):      # ปลอกข้อมือ: prof = [(y, ลอยจากผิว)]
        n = 40 if s.hi and rib else 24 if s.hi else 14; n = 26 if rib and not s.hi else n; R = [s.wrist(max(y, -1.2), o + (rib if rib and 0 < j < len(prof) - 1 else 0) * np.where(np.arange(n) % 2, .5, -.5), n) + A_(0, min(0, y + 1.2), 0) for j, (y, o) in enumerate(prof)]; m = len(prof); P = np.concatenate(R)
        F = [(j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i) for j in range(m - 1) for i in range(n)]; L = s.add(P, F, slot, 0, mul=mul); c = P.copy(); c[:, 0] = 0; c[:, 2] = 0
        if ((P - c) * L['N']).sum() < 0: L['N'] = -L['N']
        return L
    def ribbon(s, C, Nn, w, slot='line', off=.03):      # เส้นลายบางๆ บนผิว ปลายเรียว
        C = np.array(C); Nn = nz(np.array(Nn)); n = len(C); t = nz(np.gradient(C, axis=0)); b = np.cross(t, Nn); k = np.sin(np.pi * np.clip(np.linspace(.02, .98, n), 0, 1))[:, None] ** .6 * w; P = np.concatenate([C - b * k + Nn * off, C + b * k + Nn * off]); F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]; return s.add(P, F, slot, None, np.concatenate([Nn, Nn]))
    def gem(s, bone, p, n, y, r, col=0):
        if bone == 0 and s.h.c < 3: i = s.kd.find(Vector(p))[1]; s.G.append([s.SI[i].tolist(), np.round(s.Sw[i], 3).tolist(), *np.round(p, 3).tolist(), *np.round(nz(n), 3).tolist(), *np.round(nz(y), 3).tolist(), *r, col]); return
        bone = [int(bone), 0, 0, 0]; s.G.append([bone, [1, 0, 0, 0], *np.round(p, 3).tolist(), *np.round(nz(n), 3).tolist(), *np.round(nz(y), 3).tolist(), *r, col]); return
def tag(h, P):      # จุดผิวเป็นของนิ้วไหน ยาวเท่าไร
    L = [h.loc(f, P) for f in h.D]; D = np.stack([l[3] / np.interp(l[0], f.sJ, f.r) for l, f in zip(L, h.D)], 1); S = np.stack([l[0] for l in L], 1); lim = np.array([2.0, 2.0, 2.0, 1.95, 2.6]); D = np.where(S > lim - .25, D, 9); g = D.argmin(1); ok = D.min(1) < 1.55; return np.where(ok, g, -1), S[np.arange(len(P)), g]
def build(h, o, T, N, C, hi):
    P = np.array([tuple(v.co) for v in o.data.vertices]); E = np.array([tuple(e.vertices) for e in o.data.edges]); F = [tuple(f.vertices) for f in o.data.polygons]; I, w = weights(h, P, E); s = Parts(h, T, hi); from mathutils.kdtree import KDTree; s.kd = KDTree(len(P)); [s.kd.insert(p, i) for i, p in enumerate(P)]; s.kd.balance(); s.SI = I; s.Sw = w; c = h.c; from mathutils.bvhtree import BVHTree; T2 = BVHTree.FromPolygons([tuple(p) for p in P], F); g, S = tag(h, P); FL = h.D; tL = FL[4].sJ
    hem = np.array([(HEM.get(c) or [9] * 5)[i] or 0 for i in range(5)] + [99.]); hem[4] = tL[1] + .75
    # สีผิว: ปลายนิ้วกับข้ออมชมพู ร่องเข้ม
    mul = np.ones((len(P), 3)); L = np.array([f.sJ[3] for f in FL] + [0.])[g]; on = g >= 0; tip = np.where(on, ss(L - 1.3, L - .2, S), 0); kn = np.where(on, np.max([gs(S - np.array([f.sJ[j] for f in FL] + [0.])[g], .5) for j in (1, 2)], 0) * ss(-.1, -.5, N[:, 2]), 0); pal = ss(.2, .8, N[:, 2]) * .35
    for a, col in ((tip * .75, (1.02, .86, .84)), (kn * .5, (1., .84, .82)), (pal * .6, (1.02, .93, .92)), (C * .45, (.90, .66, .62))): mul = mul * (1 + (np.array(col) - 1) * a[:, None])
    glove = c in (0, 1, 2, 4); inn = np.ones(len(P), bool) if c == 1 else (np.where(g >= 0, S <= hem[g] + .18, True) if glove else np.zeros(len(P), bool)); GF = [f for f in F if all(inn[list(f)])]; SF = [f for f in F if not all(inn[list(f)])]
    # แสงเงาสองโทนขยายรอยนูนเล็กๆ เป็นจุดด่าง: ทิศผิวที่ใช้ลงแสงเกลาให้กลมมน (ฝ่ามือมาก นิ้วน้อย) ส่วนรอยพับยังอยู่ในสี
    dg = np.maximum(np.bincount(E.ravel(), minlength=len(P)), 1)[:, None]; NS = N.copy(); q_ = np.where(g >= 0, .25, .75)[:, None]
    for _ in range(24 if hi else 6): M_ = np.stack([np.bincount(E[:, 0], NS[E[:, 1], a_], len(P)) + np.bincount(E[:, 1], NS[E[:, 0], a_], len(P)) for a_ in range(3)], 1) / dg; NS = nz(NS + (M_ - NS) * q_)
    def comp(FF, off, slot, m=1.):      # ผิวชุดหนึ่ง (ถุงมือลอยจากผิว)
        u = np.unique(np.array([i for f in FF for i in f])); mp = {a: b for b, a in enumerate(u)}; o_ = off[u][:, None] if hasattr(off, '__len__') else off; s.add(P[u] + N[u] * o_, [[mp[i] for i in f] for f in FF], slot, None, NS[u], m[u] if hasattr(m, 'shape') else m, (I[u], w[u])); L = s.L[-1]; Fa = np.array(L['F']); L['mush'] = Mush(h, L['P'], np.unique(np.sort(np.concatenate([Fa[:, [k, (k + 1) % 4]] for k in range(4)]), 1), axis=0), Fa); L['src'] = u; return L, u
    P = P.copy(); wy = ss(1.2, -.2, P[:, 1]) * (.10 if hi else .22); P[:, 0] *= 1 - wy * .6; P[:, 2] *= 1 - wy      # ใต้ปลอกแขน: ผิวหดเข้าเล็กน้อยกันโผล่
    if SF: comp(SF, 0., 'skin', mul)
    if glove:
        ed = {}; [ed.setdefault(tuple(sorted((f[k], f[(k + 1) % len(f)]))), []).append(1) for f in GF for k in range(len(f))]; rim = {i for e, q in ed.items() if len(q) == 1 for i in e if P[i][1] > 1}
        if c == 1: comp(GF, .07, 'leather', 1 - .30 * C[:, None])
        if c == 0: b = .06 * np.sin(P[:, 1] * 9); comp(GF, .15, 'knit', 1 - .10 * (np.sin(np.where(g >= 0, S, P[:, 1]) * 7.5)[:, None] > .2))
        if c == 2: comp(GF, .055, 'silk', 1 - .10 * C[:, None])
        if c == 4: comp(GF, .08, 'linen', 1 - .18 * C[:, None])
    # เล็บ
    if c != 1:
        for i, f in enumerate(FL):
            L_ = f.sJ[3]; r = f.r[3]; nl = h.k['nl'] * (.8 if i == 3 else 1.05 if i == 4 else 1); s0 = L_ - .62 * f.L[2] * .82; s1 = L_ - (.10 if nl > .2 else .20) + nl; nu, nv = (6, 6) if hi else (4, 3)
            def nf(u, v, f=f, L_=L_, r=r, s0=s0, s1=s1, nl=nl):
                a = s0 + (s1 - s0) * v; q = u * 2 - 1; p, d, U, B = h.at(f, min(a, L_)); rd = np.sqrt(max(0, 1 - max(0, .30 - v) ** 2 / .09 * .55)); tp = 1 - (.80 if nl > .6 else .50 if nl > .2 else .16) * ss(.45 if nl > .2 else .7, 1.05, v); W = r * (.80 if nl > .2 else .70) * rd * tp; x = q * W; base = L_ - .45; A = min(a, base); p0, _, _, _ = h.at(f, A); top = float((s.ray(p0, B, 3) - p0) @ B); z = top + (.05 if nl > .2 else .035) - (r * .9 - np.sqrt(max((r * .9) ** 2 - x * x, 0))) * .95 - .05 * abs(q) ** 4 - .30 * max(0, a - base) ** 2 * (1 if nl < .2 else .45) - (.05 if v == 0 else 0); z += .045 * ss(1.0, .3, v); return h.at(f, base)[0] + d * (a - base) + U * x + B * z
            s.grid(nf, nu, nv, 'nail', s.bone(i, L_ - .1), out=h.at(f, L_ - .6)[0], mul=np.array([1 + .10 * (v > .9 * nv or v == 0) for v in range(nv + 1) for _ in range(nu + 1)])[:, None])
    # เส้นลายมือกับรอยพับข้อ (วาดคมแบบอนิเมะ)
    if c in (3,):
        for q, wd in (([(-3.0, 6.0), (-1.7, 5.7), (-.62, 4.5), (-.2, 2.9), (-.5, 1.3)], .055), ([(-3.0, 6.1), (-1.2, 5.65), (.8, 4.9), (2.1, 4.0)], .045), ([(3.2, 5.8), (1.8, 6.25), (.1, 6.75), (-1.0, 7.6)], .045)):
            q = np.array(q) * [h.W, 1]; t = np.linspace(0, len(q) - 1, 18 if hi else 9); i = np.minimum(t.astype(int), len(q) - 2); fr = (t - i)[:, None]; k_ = lambda k: q[np.clip(k, 0, len(q) - 1)]; a, b, d, e = k_(i - 1), k_(i), k_(i + 1), k_(i + 2); X = .5 * (2 * b + (d - a) * fr + (2 * a - 5 * b + 4 * d - e) * fr ** 2 + (3 * b - a - 3 * d + e) * fr ** 3); s.T = T2; C_ = [s.ray((x, y, 0), (0, 0, 1)) for x, y in X]; s.T = T; NN = [np.array(T.find_nearest(Vector(p))[1]) for p in C_]; s.ribbon(C_, NN, wd, off=.035)
    s.T = T2
    for i, f in enumerate(FL):
        for j in (1, 2):
            a = f.sJ[j]
            if c == 1 or (glove and a < hem[i] + .3): continue
            t = np.linspace(np.pi - 1.0, np.pi + 1.0, 9 if hi else 5); C_ = [s.on(i, a - .02, x) for x in t]; p, d, U, B = h.at(f, a); s.ribbon(C_, [U * np.sin(x) + B * np.cos(x) for x in t], .035, off=.03)
            if hi and c in (3, 4):
                for z in (-.16, .10): t = np.linspace(-.65, .65, 7); C_ = [s.on(i, a + z + .10 * abs(x) * np.sign(z + .02), x) for x in t]; s.ribbon(C_, [U * np.sin(x) + B * np.cos(x) for x in t], .028, off=.035)
    s.T = T; n_ = lambda a, b: a if hi else b
    if glove and c != 1:      # ขอบถุงมือที่นิ้ว
        for i in range(5): s.band(i, hem[i], {0: .20, 2: .075, 4: .10}[c], {0: 'knit2', 2: 'gold', 4: 'linen'}[c], {0: .10, 2: .06, 4: .08}[c], 1. if c else 1.)
    top = lambda x, y: s.ray((x, y, 0), (0, 0, -1))
    if c == 0:
        s.cuff([(-2.6, .20), (-2.2, .30), (-1.2, .30), (-.2, .32), (.55, .34), (.85, .30), (.9, .10)], 'knit2', .12)['mul'][1::2] = .84; y0 = 4.9; Pn = []; m = 10
        for k in range(m): a = k * np.pi / 5; r = 1.35 if k % 2 == 0 else .62; Pn.append((np.sin(a) * r, y0 + np.cos(a) * r))
        V = [top(x, y) + A_(0, 0, -.26) for x, y in Pn] + [top(0, y0) + A_(0, 0, -.62)]; L = s.add(V, [(k, (k + 1) % m, m) for k in range(m)], 'gold'); L['N'] = nz(np.array([nz(A_(x * .55, (y - y0) * .55, -1)) for x, y in Pn] + [A_(0, 0, -1)])); s.gem(0, top(0, y0) + A_(0, 0, -.58), (0, 0, -1), (0, 1, 0), (.36, .36, .26))
    elif c == 1:
        for i, f in enumerate(FL):
            j1, j2, L_ = f.sJ[1:]
            for k, (a, b) in enumerate(((1.75 if i < 4 else 3.1, j1 - .18), (j1 - .02, j2 - .14), (j2 + .02, L_ + .10))):
                W = 1.30 if k < 2 else 1.15
                def pf(u, v, i=i, a=a, b=b, k=k, W=W, f=f, L_=L_):
                    e = min(u, 1 - u, v, 1 - v); t = (u * 2 - 1) * W * (1 - (.42 * ss(.5, 1, v) if k == 2 else 0)); z = a + (b - a) * v + (.16 * (1 - (u * 2 - 1) ** 2) * (1 if v > .5 else -.35) if k < 2 else 0); q = s.on(i, min(z, L_ - .25), t, 0); pp, d, U, B = h.at(f, min(z, L_ - .25)); n = U * np.sin(t) + B * np.cos(t); lift = (.10 if e == 0 else .25) + .06 * np.cos(t) ** 6 * (e > 0) + .06 * (k < 2) * v - (.18 * max(0, z - L_ + .25) if k == 2 else 0); return q + n * lift + d * max(0, z - L_ + .25)
                s.grid(pf, n_(8, 5), n_(5, 3), 'steel', s.bone(i, (a + b) / 2), out=h.at(f, (a + b) / 2)[0] - h.at(f, (a + b) / 2)[3] * .6)
            p, d, U, B = h.at(f, j1); q = s.on(i, j1 - .1, 0, .24); r = f.r[1] * .52; s.grid(lambda u, v: q + (U * np.sin(u * 2 * np.pi) * .95 + d * np.cos(u * 2 * np.pi)) * r * np.cos(v * np.pi / 2) + B * .20 * np.sin(v * np.pi / 2), n_(12, 8), n_(3, 2), 'gold', s.bone(i, j1 - .3), True, out=q - B)
        hw = lambda y: np.interp(y, [1.0, 3.5, 6.9], [1.75, 2.55, 3.15]) * h.W
        def bp(u, v): e = min(u, 1 - u, v, 1 - v); y = 1.15 + (6.55 + .34 * np.cos((u * 2 - 1) * 3 * np.pi + np.pi) - .5 * (u * 2 - 1) ** 2 - .35 * (u > .5) * (u * 2 - 1) - 1.15) * v; x = (u * 2 - 1) * hw(y) + .05; return top(x, y) + A_(0, 0, -(.10 if e == 0 else .28 + .10 * np.cos((u * 2 - 1) * 1.5) ** 4))
        s.grid(bp, n_(14, 8), n_(8, 5), 'steel', None, out=(0, 4, 0)); B_ = [(i / 24, 0) for i in range(24)] + [(1, i / 16) for i in range(16)] + [(1 - i / 24, 1) for i in range(24)] + [(0, 1 - i / 16) for i in range(16)]; B_ = B_[::n_(2, 4)]; C_ = np.array([bp(*b) for b in B_]) + A_(0, 0, -.10); s.ring(C_, .085, 'gold', None, n_(5, 4), Nn=np.tile(A_(0, 0, -1), (len(C_), 1)))
        a = np.linspace(0, 2 * np.pi, n_(18, 10), endpoint=False); s.ring([top(np.sin(x) * .80, 4.3 + np.cos(x) * .95) + A_(0, 0, -.42) for x in a], .13, 'gold', None, n_(6, 4), Nn=np.tile(A_(0, 0, -1), (len(a), 1))); s.gem(0, top(0, 4.3) + A_(0, 0, -.42), (0, 0, -1), (0, 1, 0), (.68, .82, .34))
        s.cuff([(-2.6, .75), (-1.6, .55), (-.4, .42), (.35, .50), (.72, .66), (.80, .50), (.78, .1)], 'steel'); s.ring(s.wrist(.74, .62, n_(24, 14)), .13, 'gold', 0, n_(6, 4)); s.ring(s.wrist(-.45, .46, n_(24, 14)), .09, 'gold', 0, n_(6, 4))
    elif c == 2:
        s.ring(s.wrist(-.15, .12, n_(24, 14)), .13, 'gold', 0, n_(6, 4)); s.cuff([(-2.6, .16), (-1.4, .14), (-.3, .12), (-.1, .06)], 'silk'); a = np.linspace(0, 2 * np.pi, n_(18, 10), endpoint=False); y0 = 4.5
        s.ring([top(np.sin(x) * .62, y0 + np.cos(x) * .78) + A_(0, 0, -.12) for x in a], .085, 'gold', None, n_(6, 4), Nn=np.tile(A_(0, 0, -1), (len(a), 1))); s.gem(0, top(0, y0) + A_(0, 0, -.12), (0, 0, -1), (0, 1, 0), (.52, .68, .26))
        for sg in (-1, 1):      # ลายทองม้วนบนหลังมือ
            for q in ([(0, 5.4), (.55 * sg, 6.0), (1.3 * sg, 6.1), (1.5 * sg, 5.5), (1.05 * sg, 5.35)], [(0, 3.6), (.6 * sg, 2.9), (1.25 * sg, 2.8), (1.4 * sg, 3.4), (1.0 * sg, 3.5)], [(.75 * sg, 4.5), (1.5 * sg, 4.7), (2.1 * sg, 4.4)]):
                q = np.array(q); t = np.linspace(0, len(q) - 1, n_(12, 6)); X = np.stack([np.interp(t, np.arange(len(q)), q[:, k]) for k in (0, 1)], 1); X[1:-1] = (X[:-2] + 2 * X[1:-1] + X[2:]) / 4; C_ = [top(x, y) for x, y in X]; s.ribbon(C_, [np.array(T.find_nearest(Vector(p))[1]) for p in C_], .075, 'gold', .10)
        s.band(2, 3.35, .075, 'gold', .035, rigid=True); f = FL[2]; p, d, U, B = h.at(f, 3.35); s.gem(s.bone(2, 3.35), s.on(2, 3.35, 0, .10), B, d, (.24, .30, .20))
    elif c == 3:
        L = s.cuff([(-2.6, .30), (-1.4, .26), (-.2, .24), (.55, .30), (.95, .34), (1.0, .22), (.9, .02)], 'c1'); s.ring(s.wrist(.95, .28, n_(24, 14)), .12, 'gold', 0, n_(6, 4))
        for i, a, m, col in ((0, 2.85, 'gold', 0), (2, 3.0, 'silver', 1)):
            s.band(i, a, .12, m, .03, 1., True); f = FL[i]; p, d, U, B = h.at(f, a); q = s.on(i, a, 0, .10); s.gem(s.bone(i, a), q + B * .08, B, d, (.40, .50, .26), col); t = np.linspace(0, 2 * np.pi, n_(12, 8), endpoint=False); s.ring([q + U * np.sin(x) * .42 + d * np.cos(x) * .52 for x in t], .075, m, s.bone(i, a), 4, Nn=np.tile(B, (len(t), 1)))
    else:
        s.T = T2      # ขอบผ้าพันเฉียงทับกันทีละรอบ
        for y0 in (1.5, 2.65, 3.8, 4.95, 6.1):
            for sg in (-1, 1):
                x = np.linspace(-2.5 if sg < 0 else (-.9 if y0 < 3 else -.3 if y0 < 4.5 else -2.2), 2.9, n_(14, 8)) * h.W; C_ = [s.ray((X, y0 + .20 * X * sg * -1 + (.25 if sg > 0 else 0), 0), (0, 0, sg)) for X in x]; NN = [np.array(T.find_nearest(Vector(p))[1]) for p in C_]; L = s.ribbon(C_, NN, .10, 'linen', .15); L['mul'][:] = .70; L['mul'][len(x):] = .86
        for i in range(5):
            for a in ((2.35, 2.9) if i in (0, 2) else (2.3,) if i < 4 else (3.6, 4.3, 5.0)): s.band(i, a, .05, 'linen', .085, tilt=.12)['mul'][:] = .74
        s.T = T
        s.cuff([(-2.6, .20), (-1.9, .28), (-1.85, .16), (-1.1, .26), (-1.05, .14), (-.3, .24), (-.25, .10), (.6, .20)], 'linen', mul=1.); R = s.wrist(-.35, .30, 12); m = n_(8, 6)
        for k, p in enumerate(R):
            if k % 4 == 0: s.gem(0, p, nz(p * [1, 0, 1]), (0, 1, 0), (.42, .42, .42)); continue
            s.grid(lambda u, v, p=p: p + .42 * A_(np.sin(u * 2 * np.pi) * np.sin(v * np.pi), np.cos(v * np.pi), np.cos(u * 2 * np.pi) * np.sin(v * np.pi)), m, m // 2, 'bead', 0, True)
        a = FL[0].sJ[1] + 1.0; s.band(0, a, .085, 'gold', .03, rigid=True)
    return s
RGB = dict(skin=[(246,200,170),(236,188,158),(248,204,180),(226,178,150),(232,186,160)], nail=[(252,212,198),0,(240,120,150),(236,202,178),(122,60,140)], knit=(70,92,170), knit2=(222,214,198), leather=(62,54,60), steel=(178,186,206), gold=(236,186,84), silver=(196,202,214), silk=(222,216,238), linen=(198,178,142), bead=(134,74,40), c1=(60,64,120), line=None)
def color(c, sl):
    n = SLOT[sl]; k = RGB[n]; k = k[c] if isinstance(k, list) else k
    if n == 'line': k = tuple(np.array(RGB['skin'][c]) * [.80, .60, .56])
    return np.array(k) / 255
def mesh(name, s, h, O=None):      # รวมทุกชิ้นเป็นวัตถุเดียว + สีจุด
    V = []; F = []; col = []; n = 0
    for k, L in enumerate(s.L): V.append(L['P'] if O is None else O[k][0]); F += [tuple(i + n for i in f) for f in L['F']]; col.append(np.clip(color(h.c, L['slot']) * L['mul'], 0, 1)); n += len(L['P'])
    from sculpt import obj; o = obj(name, np.concatenate(V), F); a = o.data.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); C = np.concatenate(col) ** 2.2; a.data.foreach_set('color', np.concatenate([C, np.ones((n, 1))], 1).astype('f4').ravel()); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o
