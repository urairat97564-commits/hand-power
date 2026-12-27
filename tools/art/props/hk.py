# ชุดปั้นบ้าน: พิกัดแบบเกม (x, สูง, z · ประตูหันไป -z) → Blender (x, z, สูง) · สองรอบ: P.hi = ละเอียด / เบา
from kit import *

def va(a, b, k=1): return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)
def vs(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def vm(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def vd(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def vx(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def vn(a): l = math.sqrt(vd(a, a)) or 1; return (a[0] / l, a[1] / l, a[2] / l)
def mix(a, b, t): return a + (b - a) * t
def clamp(x, a, b): return max(a, min(b, x))
def boxuv3(p, n):
    a = max(range(3), key=lambda i: abs(n[i]))
    return (p[2], p[1]) if a == 0 else (p[0], p[2]) if a == 1 else (p[0], p[1])

class House:
    def __init__(s, P, seed=1):
        s.P, s.hi = P, P.hi; s.R = random.Random(seed); s.parts = {}; s.fo = []; s.foi = []; s.W, s.L, s.M = [], [], []; s.warp = None; s.bl = []; s.bli = []; s.tip = None
    def rr(s, a, b): return a + (b - a) * s.R.random()
    # ---------- หน้าเดียว (จุดพิกัดเกม ทิศออก n) ----------
    def poly(s, pts, n, m, col, uv=None, sm=35, ao=.45, group=''):
        key = (m, tuple(round(c, 3) for c in col), sm, ao, group)
        e = s.parts.get(key)
        if e is None: b = bmesh.new(); e = s.parts[key] = (b, b.loops.layers.uv.new('u'), {}, col)
        b, ul, vmap, _ = e; V = []; U = []
        if uv is None: uv = [boxuv3(p, n) for p in pts]
        if s.warp: pts = [s.warp(p) for p in pts]
        for p, t in zip(pts, uv):
            k = (round(p[0], 4), round(p[1], 4), round(p[2], 4)); v = vmap.get(k)
            if v is None: v = vmap[k] = b.verts.new((p[0], p[2], p[1]))
            if v not in V: V.append(v); U.append(t)
        if len(V) < 3: return
        nx = ny = nz = 0
        for i in range(len(V)):
            a, c = V[i].co, V[(i + 1) % len(V)].co; nx += (a.y - c.y) * (a.z + c.z); ny += (a.z - c.z) * (a.x + c.x); nz += (a.x - c.x) * (a.y + c.y)
        if nx * n[0] + ny * n[2] + nz * n[1] < 0: V.reverse(); U.reverse()
        try: f = b.faces.new(V)
        except ValueError: return
        for l, t in zip(f.loops, U): l[ul].uv = t
    def flush(s):
        for (m, _, sm, ao, group), (b, ul, vmap, col) in s.parts.items():
            if not b.faces: continue
            c = col if m not in (5, 10, 19) else vm(col, 1 / 1.04)
            b.normal_update(); s.P.parts.append((b, m, c, 'own', sm, None, 0 if m in (5, 10, 19) else ao, 1, m not in (5, 19)))
    def shell(s, group):   # bmesh ของกลุ่ม (ใช้ทำของแข็งจากผิวจริง)
        return [e[0] for k, e in s.parts.items() if k[4] == group]
    # ---------- ก้อนหกหน้าลบมุม: F(u,v,w) 0..1 → จุด ----------
    def hexa(s, F, c, m, col, skip=(), sm=35, ao=.45, group='', uvo=0):
        L = [math.dist(F(0, .5, .5), F(1, .5, .5)), math.dist(F(.5, 0, .5), F(.5, 1, .5)), math.dist(F(.5, .5, 0), F(.5, .5, 1))]
        e = [min(.42, c / max(l, 1e-6)) if s.hi and c else 0 for l in L]; C = F(.5, .5, .5)
        def pt(q, ax): return F(*[(1 - (0 if i == ax else e[i])) if q[i] > 0 else (0 if i == ax else e[i]) for i in range(3)])
        def out(P_):
            g = vm(va(va(P_[0], P_[1]), va(P_[2], P_[3])), .25); n = vn(vx(vs(P_[2], P_[0]), vs(P_[3], P_[1])))
            return n if vd(n, vs(g, C)) >= 0 else vm(n, -1)
        long = max(range(3), key=lambda i: L[i])
        def uvf(q, ax):
            o = [i for i in range(3) if i != ax]
            if long in o: a, b = long, [i for i in o if i != long][0]
            else: a, b = o
            return ((q[a] + 1) / 2 * L[a] + uvo, (q[b] + 1) / 2 * L[b] + uvo * .7)
        names = ['x-', 'x+', 'y-', 'y+', 'z-', 'z+']
        for ax in range(3):
            for sg in (-1, 1):
                if names[ax * 2 + (sg > 0)] in skip: continue
                u, v = (ax + 1) % 3, (ax + 2) % 3
                def q(a, b): r = [0, 0, 0]; r[ax] = sg; r[u] = a; r[v] = b; return r
                Q = [q(-1, -1), q(1, -1), q(1, 1), q(-1, 1)]; P_ = [pt(k, ax) for k in Q]
                s.poly(P_, out(P_), m, col, [uvf(k, ax) for k in Q], sm, ao, group)
        if not any(e): return
        for ax in range(3):
            for w in range(ax + 1, 3):
                x = 3 - ax - w
                for sg in (-1, 1):
                    for t in (-1, 1):
                        if names[ax * 2 + (sg > 0)] in skip or names[w * 2 + (t > 0)] in skip: continue
                        a0 = [0, 0, 0]; a0[ax] = sg; a0[w] = t; a1 = a0[:]; a0[x] = -1; a1[x] = 1
                        P_ = [pt(a0, ax), pt(a1, ax), pt(a1, w), pt(a0, w)]
                        s.poly(P_, out(P_), m, col, [uvf(a0, ax), uvf(a1, ax), uvf(a1, ax), uvf(a0, ax)], sm, ao, group)
        for i in (-1, 1):
            for j in (-1, 1):
                for k in (-1, 1):
                    q = (i, j, k)
                    if any(names[a * 2 + (q[a] > 0)] in skip for a in range(3)): continue
                    P_ = [pt(q, a) for a in range(3)]; s.poly(P_, vn(vs(vm(va(va(P_[0], P_[1]), P_[2]), 1 / 3), C)), m, col, None, sm, ao, group)
    def box(s, T, x0, x1, y0, y1, z0, z1, c, m, col, skip=(), jit=0, **kw):
        J = {}
        def F(u, v, w):
            x, y, z = mix(x0, x1, u), mix(y0, y1, v), mix(z0, z1, w)
            if jit and s.hi:
                k = (u > .5, v > .5, w > .5); d = J.get(k)
                if d is None: d = J[k] = (s.rr(-jit, jit), s.rr(-jit, jit), s.rr(-jit, jit))
                x, y, z = x + d[0], y + d[1], z + d[2]
            return T(x, y, z)
        s.hexa(F, c, m, col, skip, uvo=s.rr(0, 9), **kw)
    # ---------- คานตามแนวจุด: หน้าตัดสี่เหลี่ยมลบมุม w กว้าง d ลึกตาม ref ----------
    def sweep(s, pts, w, d, col, m=8, ref=(0, 0, 1), cap=True, ch=None, ao=.45, sm=35, back=True):
        ch = (min(w if not callable(w) else w(0), d) * .2 if ch is None else ch) if s.hi else 0
        k = len(pts); S = []; L = 0; u0 = s.rr(0, 9)
        for i, p in enumerate(pts):
            t = vn(vs(pts[min(k - 1, i + 1)], pts[max(0, i - 1)])); a = vn(vx(t, ref)); r = vn(vx(a, t))
            if i: L += math.dist(pts[i - 1], p)
            wd = (w(i / (k - 1)) if callable(w) else w) / 2; S.append((p, t, a, r, wd, L + u0))
        h = d / 2
        def pr(q):
            W = q[4]
            if not back:
                if not s.hi: return [(W, -h), (W, h), (-W, h), (-W, -h)] if max(w if not callable(w) else w(0), d) > .1 else [(W, h), (-W, h)]
                return [(W, -h), (W, h - ch), (W - ch, h), (-W + ch, h), (-W, h - ch), (-W, -h)] if ch else [(W, -h), (W, h), (-W, h), (-W, -h)]
            return [(W - ch, -h), (W, -h + ch), (W, h - ch), (W - ch, h), (-W + ch, h), (-W, h - ch), (-W, -h + ch), (-W + ch, -h)] if ch else [(W, -h), (W, h), (-W, h), (-W, -h)]
        at = lambda q, a: va(va(q[0], q[2], a[0]), q[3], a[1])
        for i in range(k - 1):
            A, B = S[i], S[i + 1]; a, b = pr(A), pr(B); n = len(a)
            for j in range(n if back else max(1, n - 1)):
                z = (j + 1) % n; e = (a[j][0] + a[z][0], a[j][1] + a[z][1]); ny = vn(va(vm(A[2], e[1 - 1] / max(A[4], 1e-4)), A[3], e[1] / h)); v0 = j * .11
                v1 = v0 + math.hypot(a[z][0] - a[j][0], a[z][1] - a[j][1])
                s.poly([at(A, a[j]), at(A, a[z]), at(B, b[z]), at(B, b[j])], ny, m, col, [(A[5], v0), (A[5], v1), (B[5], v1), (B[5], v0)], sm, ao)
        if cap:
            for q, sg in ((S[0], -1), (S[-1], 1)):
                s.poly([at(q, a) for a in pr(q)], vm(q[1], sg), m, vm(col, .8), None, sm, ao)
    def tube(s, pts, r, n, col, m=13, cap=False, ao=.45):
        k = len(pts); U = (.3, .1, 1); F = []
        for i, p in enumerate(pts):
            t = vn(vs(pts[min(k - 1, i + 1)], pts[max(0, i - 1)])); a = vn(vx(U, t)); U = vx(t, a); F.append((p, a, U, r(i / (k - 1)) if callable(r) else r))
        ring = lambda q: [va(va(q[0], q[1], math.cos(j / n * TAU) * q[3]), q[2], math.sin(j / n * TAU) * q[3]) for j in range(n)]
        R = [ring(q) for q in F]
        for i in range(k - 1):
            for j in range(n):
                z = (j + 1) % n; a = (j + .5) / n * TAU; nn = va(vm(F[i][1], math.cos(a)), F[i][2], math.sin(a))
                s.poly([R[i][j], R[i][z], R[i + 1][z], R[i + 1][j]], nn, m, col, [(i * .2, j / n), (i * .2, (j + 1) / n), ((i + 1) * .2, (j + 1) / n), ((i + 1) * .2, j / n)], 50, ao)
        if cap:
            for i, sg in ((0, -1), (k - 1, 1)): s.poly(R[i], vm(vn(vs(pts[min(k - 1, i + 1)], pts[max(0, i - 1)])), sg), m, col, None, 35, ao)
    # ทรงกลึงรอบแกนตั้ง: pr = [(r, y)] ศูนย์ (cx, cz)
    def lathe(s, c, pr, n, col, m, ao=.45, sm=40):
        P = lambda a, r, y: (c[0] + math.cos(a) * r, c[1] + y, c[2] + math.sin(a) * r)
        for (r0, y0), (r1, y1) in zip(pr, pr[1:]):
            for i in range(n):
                a, b = i / n * TAU, (i + 1) / n * TAU; q = (a + b) / 2; nr, ny = y1 - y0, r0 - r1
                s.poly([P(a, r0, y0), P(b, r0, y0), P(b, r1, y1), P(a, r1, y1)], (math.cos(q) * nr, ny, math.sin(q) * nr), m, col, [(a * max(r0, r1), y0), (b * max(r0, r1), y0), (b * max(r0, r1), y1), (a * max(r0, r1), y1)], sm, ao)
    def ball(s, c, r, col, m, n=8, sy=1):
        k = max(3, n // 2); pr = [(r * math.sin(i / k * math.pi), -r * sy * math.cos(i / k * math.pi)) for i in range(k + 1)]; pr[0] = (1e-5, pr[0][1]); pr[-1] = (1e-5, pr[-1][1])
        s.lathe(c, pr, n, col, m, sm=80)
    # ---------- ใบไม้/ดอก (ชั้นใบไม้ของเกม: ภาพใบ 16 ช่อง) ----------
    def leaf(s, c, X, Y, cell, N, col, w=1):
        u0 = (cell & 3) * .25 + 1.5 / 2048; v0 = (cell >> 2) * .25 + 1.5 / 2048; h = .125 - 1.5 / 2048; k = len(s.fo)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p = va(va(c, X, a), Y, b); n = vn(va(N, vn(vs(p, c)), .35))
            s.fo.append((*p, *n, *col, w, u0 + (a + 1) * h, v0 + (1 - b) * h))
        s.foi += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    def bloom(s, c, n, r, col, eye, k=6, cup=.32):
        n = vn(n); x = vn(vx(n, (.13, .21, 1))); y = vx(n, x); o = s.R.random() * TAU
        if not s.hi: k = 4
        P = lambda a, q, h: tuple(c[i] + (x[i] * math.cos(a) + y[i] * math.sin(a)) * q * r + n[i] * h * r for i in range(3))
        for i in range(k):
            a = o + i / k * TAU; w = math.pi / k * 1.02
            s.poly([P(a, .12, .02), P(a - w, .66, cup * .5), P(a, 1, cup), P(a + w, .66, cup * .5)], n, 0, col, None, 60, 0)
        if s.hi: s.poly([P(o + i / 5 * TAU, .28, .1) for i in range(5)], n, 0, eye, None, 60, 0)
    def posy(s, c, A, B, up, fl, nf, nl, dr=0, gc=(.27, .46, .17)):
        FLC = [((.88, .20, .34), (.98, .80, .30), 5), ((.96, .60, .74), (.98, .86, .42), 6), ((.95, .93, .90), (.96, .70, .18), 7), ((.56, .34, .86), (.98, .86, .40), 5), ((.98, .70, .16), (.52, .24, .10), 7), ((.30, .42, .92), (.96, .92, .70), 5), ((.92, .32, .16), (.96, .80, .34), 6)]
        rr = s.rr; rnd = s.R.random
        E = lambda u, v, w: (c[0] + A[0] * u + B[0] * v, c[1] + up * w, c[2] + A[2] * u + B[2] * v)
        ua, ub = vn(A), vn(B); fc, ey, k = FLC[fl % len(FLC)]
        for i in range(nl):
            t = i / (nl - 1) * 2 - 1 if nl > 1 else 0; a = rnd() * TAU; u = t * .92; v = math.cos(a) * .7; w = .15 + .55 * abs(math.sin(a)) * (1 - .35 * t * t)
            p = E(u, v, w); o = vn(va(va(vm(ua, u * .5), ub, math.cos(a)), (0, 1, 0), .35 + abs(math.sin(a)))); sz = up * rr(.52, .72)
            F = vn(va(o, (rr(-1, 1), rr(-.4, 1), rr(-1, 1)), .55)); X = vn(vx(F, (.1, 1, .05))); Y = vx(X, F); q = rnd() * TAU; cr, sr = math.cos(q) * sz, math.sin(q) * sz; g = .62 + .52 * w
            s.leaf(p, va(vm(X, cr), Y, sr), va(vm(X, -sr), Y, cr), [3, 4, 0][i % 3], o, vm(gc, g * rr(.88, 1.14)), .35)
        if dr:
            for i in range(round(nl * .5)):
                u = (i + rr(.15, .85)) / round(nl * .5) * 2 - 1; d = rr(.35, 1); p = E(u * .96, -1.02 - .12 * rnd(), 0); p = (p[0], p[1] + .03 - dr * d * .6, p[2]); sz = .10 * rr(.8, 1.15)
                s.leaf(p, vm(ua, sz * .8), va((0, -sz * 1.5, 0), ub, -sz * .15 * rnd()), 3, vn(va(vm(ub, -1), (0, .5, 0))), vm(gc, .95 - .25 * d), .6)
        for i in range(nf):
            t = (i + .5) / nf * 2 - 1; a = (i * 2.39996) % math.pi; u = clamp(t + rr(-.08, .08), -1, 1) * .95; v = -math.cos(a) * .98; w = .42 + .62 * math.sin(a) * (1 - .3 * u * u) + rr(-.08, .08)
            o = vn(va(va(vm(ua, u * .55), ub, v * 1.1), (0, 1, 0), .45 + math.sin(a) * .8)); r = min(.075, up * .33) * rr(.82, 1.12)
            s.bloom(E(u, v, w), o, r, vm(fc, rr(.9, 1.08)), ey, k)
    def ivy(s, F, path, holes, n, g=(.22, .43, .14), sp=.17):      # F(a, y, out) ผนัง · path = [(a, y)]
        rr = s.rr; L = [0]
        for i in range(1, len(path)): L.append(L[-1] + math.dist(path[i - 1], path[i]))
        def at(t):
            l = t * L[-1]; i = 1
            while i < len(path) - 1 and L[i] < l: i += 1
            q = (l - L[i - 1]) / (L[i] - L[i - 1]); return mix(path[i - 1][0], path[i][0], q), mix(path[i - 1][1], path[i][1], q)
        if s.hi:
            s.tube([F(*at(i / 14), .03 + .015 * math.sin(i * 2.1)) for i in range(15)], lambda t: .022 * (1 - .7 * t), 3, (.24, .17, .10), 8)
        else: n = round(n * .3)
        N0 = vn(vs(F(0, 0, 1), F(0, 0, 0))); O = F(0, 0, 0)
        for i in range(n):
            t = (i + s.R.random()) / n; x, y = at(t); a = s.R.random() * TAU; q = math.sqrt(s.R.random()) * sp * (1.15 - .5 * t); X = x + math.cos(a) * q; Y = y + math.sin(a) * q * .8
            sz = rr(.10, .155) * (1 if s.hi else 1.6); ro = rr(-.7, .7); tl = rr(.25, .75); c, e = math.cos(ro) * sz, math.sin(ro) * sz
            if any(abs(X - h['x']) < hR(h) + .10 + sz * .6 and hLo(h, 0) - .16 - sz * .6 < Y < hHi(h, 0) + .10 + sz * .6 for h in holes): continue
            d = .10 + .06 * s.R.random(); l = .72 + .5 * s.R.random() + .15 * t; p = F(X, Y, d + sz * .4)
            A = vs(F(c, e, 0), O); B = vs(F(-e, c, 0), O)
            s.leaf(p, A, va(B, N0, tl * sz), 3, vn(va(N0, (rr(-.3, .3), .55, 0))), vm(g, l), .35)

# ---------- ช่องผนัง: ซุ้ม {x,y,w,h,k} · กลม {x,y,r} ----------
def hR(h): return h.get('r') or h['w'] / 2
def hLo(h, X): return h['y'] - math.sqrt(max(0, h['r'] ** 2 - X * X)) if h.get('r') else h['y']
def hHi(h, X):
    r = hR(h); q = math.sqrt(max(0, r * r - X * X)); k = h.get('k', 1)
    return h['y'] + q if h.get('r') else h['y'] + h['h'] - r * k + k * q
def hLine(h, e, n):
    r = hR(h); k = h.get('k', 1); P = []
    if h.get('r'): return [(h['x'] - math.cos(math.pi * i / n) * (r + e), h['y'] + math.sin(math.pi * i / n) * (r + e)) for i in range(n * 2 + 1)]
    ys = h['y'] + h['h'] - r * k; P.append((h['x'] - r - e, h['y']))
    for i in range(n + 1): a = math.pi * (1 - i / n); P.append((h['x'] + math.cos(a) * (r + e), ys + math.sin(a) * (r * k + e)))
    P.append((h['x'] + r + e, h['y'])); return P
def cut(a, b, C, mn=.09):
    L = [(a, b)]
    for p, q in C:
        o = []
        for u, v in L:
            if q <= u or p >= v: o.append((u, v))
            else: o += [(c, d) for c, d in ((u, min(v, p)), (max(u, q), v)) if d - c > mn]
        L = o
    return L

# ผนังแบน: F(a, y, out) → จุด · เจาะช่องจริง มีขอบลึก dp
def wall(H, F, a0, a1, y0, top, holes, m, col, dp=.16, uo=0, xs=(), ao=.45, ys=()):
    K = 10 if H.hi else 4; tp = top if callable(top) else (lambda a: top)
    X = [a0, a1, *xs]
    for h in holes: X += [h['x'] - hR(h) * math.cos(math.pi * i / K) for i in range(K + 1)]
    if callable(top):
        for i in range(1, 6): X.append(mix(a0, a1, i / 6))
    X = sorted(x for x in X if a0 - 1e-6 <= x <= a1 + 1e-6)
    for i in range(len(X) - 1):
        a, b = X[i], X[i + 1]; c = (a + b) / 2
        if b - a < 1e-4: continue
        ya = yb = y0; n = vn(vs(F(c, y0, 1), F(c, y0, 0)))
        def q(a0_, b0_, a1_, b1_):
            if a1_ - a0_ < 1e-4 and b1_ - b0_ < 1e-4: return
            L_ = [(a0_, b0_), *[(v, v) for v in ys if max(a0_, b0_) < v < min(a1_, b1_)], (a1_, b1_)]
            for (p0, q0), (p1, q1) in zip(L_, L_[1:]):
                H.poly([F(a, p0, 0), F(b, q0, 0), F(b, q1, 0), F(a, p1, 0)], vn(vs(F(c, (p0 + p1) / 2, 1), F(c, (p0 + p1) / 2, 0))), m, col, [(a + uo, p0), (b + uo, q0), (b + uo, q1), (a + uo, p1)], 35, 0 if m == 11 else ao)
        for h in sorted((h for h in holes if abs(c - h['x']) < hR(h)), key=lambda h: hLo(h, 0)):
            q(ya, yb, hLo(h, a - h['x']), hLo(h, b - h['x'])); ya, yb = hHi(h, a - h['x']), hHi(h, b - h['x'])
        q(ya, yb, tp(a), tp(b))
    for h in holes:      # ขอบช่อง
        P = hLine(h, 0, K); cy = (hLo(h, 0) + hHi(h, 0)) / 2
        if not h.get('r'): P.append(P[0])
        for p, r in zip(P, P[1:]):
            if not h.get('r') and p[1] == r[1] == h['y'] and h['y'] <= y0 + .02: continue
            if p[1] > tp(p[0]) - 1e-4 and r[1] > tp(r[0]) - 1e-4: continue
            p = (p[0], min(p[1], tp(p[0]))); r = (r[0], min(r[1], tp(r[0])))
            g = ((p[0] + r[0]) / 2, (p[1] + r[1]) / 2); nn = vs(F(h['x'], cy, 0), F(g[0], g[1], 0))
            H.poly([F(*p, 0), F(*r, 0), F(*r, -dp), F(*p, -dp)], nn, m, vm(col, .93), [(p[0] + uo, p[1]), (r[0] + uo, r[1]), (r[0] + uo, r[1] - dp), (p[0] + uo, p[1] - dp)], 35, .25)

# ---------- หลังคาจั่วแอ่น (สูตรเดียวกับของเดิม) T = แปลงพิกัดของหลังคา (สันตามแกน x) ----------
class Roof:
    def __init__(s, x0, x1, z0, z1, y, h, ov, sg=.13, fl=.16, T=None, wob=0):
        s.zm = (z0 + z1) / 2; s.hw = (z1 - z0) / 2 + ov * .95; s.X0, s.X1 = x0 - ov, x1 + ov; s.y, s.h, s.sg, s.fl, s.wob = y, h, sg, fl, wob; s.T = T or (lambda a, b, c: (a, b, c)); s.sg0 = 1
    def RY(s, x, t):
        q = 2 * (x - s.X0) / (s.X1 - s.X0) - 1
        sag = s.sg * s.h * q * q * (s.sg0 if q < 0 else 1) + s.wob * math.sin(q * 4.1 + 1.3) * (1 - min(t, 1) * .6)
        return s.y + s.h + sag - (s.h + .22) * (.70 * t + .30 * (1 - (1 - t) * (1 - t))) + s.fl * s.h * t ** 3
    def P(s, side, x, t, d=0): return s.T(x, s.RY(x, t) - d, s.zm + side * s.hw * t)
    def N(s, side, x, t):      # ทิศออกของผิวหลังคา (พิกัดของหลังคา)
        a, b = max(0, t - .02), min(1, t + .02); return vn((0, s.hw, -side * (s.RY(x, b) - s.RY(x, a)) / (b - a)))
    def dirT(s, v): return vn(vs(s.T(*v), s.T(0, 0, 0)))
    def f(s, X, Z): return s.RY(X, min(1, abs(Z - s.zm) / s.hw))
