# เครื่องมือหินสลัก: ก้อนเหลี่ยม (hull + ลบมุม) · สีหิน/ทอง · ลายสลัก (decal) · แถบทองนูน
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from fxkit import *
import fxkit
from scipy.spatial import ConvexHull
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
GRAN, BAND, FRESH = A(.0135, .0112, .0092), A(.050, .034, .020), A(.075, .054, .033)
TGOLD, AMBER = A(.82, .50, .14), A(1., .40, .045)
MOSS, MOSS2 = A(.065, .12, .025), A(.13, .22, .045)
fxkit.HEAT[:] = [(0, A(.06, .012, .001)), (.35, A(.36, .095, .004)), (.65, AMBER), (1., A(1., .72, .22))]
def flat_mat(c, r, m=0.):
    def f(o): o.c[:] = c; o.r[:] = r; o.m[:] = m
    return f
def m_amber(o):
    P = o.D['P']; e, t = cells(P, 14, 5); k = ss(.30, .03, e)
    o.c[:] = heat(.20 + .20 * ns(P, 9, 3) + .42 * k); o.g[:] = np.clip(.30 + .55 * k, 0, 1); o.r[:] = .45; o.m[:] = 0; o.h = .008 * ss(0, .3, e)
def m_jewel(o):
    P = o.D['P']; v = ns(P, 30, 51); o.c[:] = mix(np.broadcast_to(A(.45, .11, .004), (o.n, 3)), A(1., .66, .16), ss(.3, .75, v)); o.r[:] = .07; o.g[:] = .3 + .45 * ss(.45, .8, v); o.m[:] = .2
def m_leaf(o):
    P = o.D['P']; v = ns(P, 9, 8); o.c[:] = mix(np.broadcast_to(A(.075, .14, .03), (o.n, 3)), A(.25, .38, .07), ss(.25, .8, v)); o.r[:] = .8
for _k, _f in dict(stone=flat_mat(GRAN, .85), wgold=flat_mat(TGOLD, .32, 1.), amber=m_amber, jewel=m_jewel, leaf=m_leaf,
                   root=flat_mat(A(.085, .05, .028), .9), eye=lambda o: (flat_mat(A(1., .60, .15), .3)(o), o.g.__setitem__(slice(None), .95))).items(): fxkit.MATS[_k] = _f

# ---------- สีผิวเหลี่ยม: โทนต่อระนาบ + ขอบบิ่นสว่าง + ชั้นหิน ----------
def facets(planes, seed, bev, kind='stone', strata=(.12, .05, 1.), period=.23, fresh=(), moss=0., tone=1., inner=None):
    N, d = planes[:, :3], planes[:, 3]; sa = nrm(A(*strata)); rng = np.random.default_rng(seed)
    def f(o):
        P = o.D['P']; D = np.empty((len(P), len(N)), np.float32)
        for i in range(len(N)): D[:, i] = P @ N[i] - d[i]
        top = D.argmax(1); second = np.partition(D, -2, axis=1)[:, -2]
        t = hsh(top, seed, 3, 1); edge = ss(-bev * 1.25, -bev * .55, second) * (.55 + .45 * ss(.3, .7, ns(P, 3.1 / max(period, .05), seed % 97)))
        if kind == 'gold':
            v = ns(P, 9 / max(period * 3, .2), seed % 89); o.c[:] = TGOLD * ((.70 + .36 * t + .34 * (v - .5)) * tone)[:, None]; o.r[:] = .30 + .14 * (1 - t); o.m[:] = 1
            o.put(ss(.52, .72, fbm(P, 7, seed % 71)) * .55, c=A(.30, .17, .06), r=.55)
            o.put(edge * .9, c=A(1., .80, .44), r=.22); return
        w = (ns(P, .55 / period, seed % 83) - .5) * period * .7; u = (P @ sa + w) / period
        lay = np.floor(u); fr = u - lay; band = (hsh(lay, 5, 1) > .62).astype(float)
        col = mix(np.broadcast_to(GRAN, (o.n, 3)), BAND, band)
        col = col * ((.78 + .42 * t + .26 * (ns(P, 1.3 / period, seed % 61) - .5) + .12 * (hsh(lay, 9, 2) - .5)) * tone)[:, None]
        o.c[:] = col; o.r[:] = .9; o.m[:] = 0
        ln = ss(.055, .02, fr) * ss(.34, .55, ns(P, 1.1 / period, 41)); o.put(ln * .85, c=col * .45, h=-.006 * period / .23)
        o.put(ss(.055, .085, fr) * ss(.14, .09, fr) * ss(.34, .55, ns(P, 1.1 / period, 41)) * .45, c=col * 1.9)
        e2, _ = cells(P, 2.2 / period, seed % 47); o.put(ss(.055, .015, e2) * ss(.60, .72, ns(P, 1.4 / period, 17)) * .7, c=col * .4, h=-.004 * period / .23)
        for i in fresh: o.put((top == i) * .9, c=FRESH * (.8 + .4 * ns(P, 2 / period, 3))[:, None])
        o.put(edge * .85, c=np.minimum(o.c * 1.6 + A(.030, .022, .013), 1), r=.72)
        if moss:
            up = ss(.45, .82, o.D['N'][:, 2]); mk = up * ss(1 - moss - .06, 1 - moss + .06, fbm(P, 1.7 / period, 23, 3))
            o.put(mk, c=mix(np.broadcast_to(MOSS, (o.n, 3)), MOSS2, ss(.3, .7, ns(P, 4.5 / period, 29))), h=.006 * period / .23, r=.95)
        if inner is not None: inner(o, top, second)
    return f

# ---------- ก้อนเหลี่ยม ----------
def hullmesh(pts, bev, dis=15):
    pts = np.asarray(pts, float); H = ConvexHull(pts)
    bm = bmesh.new(); used = np.unique(H.simplices); vm = {i: bm.verts.new(pts[i]) for i in used}
    cen = pts[used].mean(0)
    for s, eq in zip(H.simplices, H.equations):
        a, b, c = pts[s]; s = list(s)
        if np.cross(b - a, c - a) @ eq[:3] < 0: s = s[::-1]
        bm.faces.new([vm[i] for i in s])
    bm.normal_update()
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(dis), verts=bm.verts, edges=bm.edges)
    bm.normal_update()
    planes = []
    for f in bm.faces:
        n = np.array(f.normal); planes.append(np.r_[n, max(np.array(v.co) @ n for v in f.verts)])
    if bev > 0: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > math.radians(30) and e.calc_length() > bev * 5], offset=bev, segments=1, profile=.5, affect='EDGES', clamp_overlap=True)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.index_update(); V = np.array([v.co[:] for v in bm.verts]); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    fi, F = clean(V, F); V = V[fi]; used, inv = np.unique(F, return_inverse=True); V = V[used]; F = inv.reshape(-1, 3)
    return V, outward(V, F), np.array(planes)
def chunk(pts, bev, seed=0, cls='stone', lo=.25, kind=None, boost=1., sharp=38, dis=15, **paint):
    V, F, pl = hullmesh(pts, bev, dis)
    p = Part(V, F, cls, boost=boost, sharp=sharp)
    if cls in ('stone', 'wgold'): p.deco = facets(pl, seed, bev, kind or ('gold' if cls == 'wgold' else 'stone'), **paint)
    p.lo = None if not lo else (p.V.copy(), p.F[:max(int(len(p.F) * lo), 8)].copy()); p.planes = pl
    return p
def boxpts(c, h, R=None, taper=(1, 1), chip=0., seed=0, jit=0.):
    """กล่องถูกบิ่นมุม · h = ครึ่งขนาด · taper = สเกลหน้าบน (x,y) · chip = สัดส่วนบิ่นมุม"""
    rng = np.random.default_rng(seed); h = A(*h); R = np.eye(3) if R is None else np.asarray(R, float); out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                k = A(taper[0], taper[1], 1) if sz > 0 else A(1, 1, 1); v = A(sx, sy, sz) * h * k * (1 + jit * (rng.random(3) - .5))
                if chip:
                    m = h.min() * chip * (.5 + rng.random(3))
                    for a in range(3): q = v.copy(); q[a] -= (sx, sy, sz)[a] * m[a]; out.append(q)
                else: out.append(v)
    return np.array(out) @ R.T + A(*c)
def box(c, h, seed=0, bev=None, R=None, taper=(1, 1), chip=.25, jit=.06, **kw):
    bev = min(h) * .16 if bev is None else bev; return chunk(boxpts(c, h, R, taper, chip, seed, jit), bev, seed, **kw)
def rot(x=0, y=0, z=0): return rotm(Z, math.radians(z)) @ rotm(Y, math.radians(y)) @ rotm(X, math.radians(x))
def secpts(path, secs, n=7, seed=0, jit=.14, up=(0, 0, 1), ang0=None):
    """จุดรอบหน้าตัดตามเส้น: path = จุดกลาง [k,3] · secs = [(ครึ่งกว้าง, ครึ่งหนา)]"""
    rng = np.random.default_rng(seed); P = np.asarray(path, float); T = nrm(np.gradient(P, axis=0)); u = A(*up); out = []
    a0 = math.pi / n if ang0 is None else ang0; aj = (rng.random(n) - .5) * .5
    for c, t, (w, th) in zip(P, T, secs):
        v = nrm(u - t * (u @ t)); x = np.cross(v, t)
        a = a0 + np.arange(n) / n * TAU + aj; r = 1 + jit * (rng.random(n) - .5) * 2
        out.append(c + (np.cos(a) * w * r)[:, None] * x + (np.sin(a) * th * r)[:, None] * v + t * ((rng.random(n) - .5) * jit * min(w, th))[:, None])
    return np.concatenate(out)
def limb(path, secs, bev, seed=0, n=7, jit=.12, up=(0, 0, 1), **kw): return chunk(secpts(path, secs, n, seed, jit, up), bev, seed, **kw)

# ---------- ลาย ----------
def spiral(s=1., turns=2, mirror=False):      # ก้นหอยเหลี่ยม (meander)
    k = 2 * turns + 1; st = 2. / k; x0, y0, x1, y1 = -1., -1., 1., 1.; P = [(x0, y0)]
    for i in range(turns + 1):
        P += [(x0, y1), (x1, y1), (x1, y0 + 0 * st)]
        x0n = x0 + st; P += [(x0n, y0)]; x0 = x0n; y0 += st; y1 -= st; x1 -= st
        if x1 - x0 < st * .5 or y1 - y0 < st * .5: break
        P += [(x0, y0)] if False else []
    P = np.array(P, float) * s; P = P[np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6 * s]]
    if mirror: P[:, 0] *= -1
    return [P]
def mountain(s=1.):      # ภูเขาขั้นบันได + ฐาน
    a = np.array([(-1, -.6), (-.7, -.6), (-.7, -.2), (-.4, -.2), (-.4, .2), (-.14, .2), (-.14, .65), (.14, .65), (.14, .2), (.4, .2), (.4, -.2), (.7, -.2), (.7, -.6), (1, -.6)]) * s
    return [a, np.array([(-.28, -.6), (-.28, -.25), (.28, -.25), (.28, -.6)]) * s]
def _dia(x, y, r): return [(x, y + r), (x + r, y), (x, y - r), (x - r, y), (x, y + r)]
RUNES = [      # ลายคิดขึ้นเอง สมมาตรซ้ายขวาหรือเป็นก้นหอยเดี่ยว: ภูเขาขั้น · ก้นหอยเหลี่ยม · จ่าคู่ · ข้าวหลามตัดผ่า · จุดกับขีด
    [[(-.85, -.6), (-.55, -.6), (-.55, -.05), (-.25, -.05), (-.25, .6), (.25, .6), (.25, -.05), (.55, -.05), (.55, -.6), (.85, -.6)], [(-.85, -.95), (.85, -.95)]],
    [[(-.75, -.85), (-.75, .85), (.75, .85), (.75, -.85), (-.25, -.85), (-.25, .35), (.25, .35), (.25, -.3)]],
    [[(-.7, .05), (0, .75), (.7, .05)], [(-.7, -.7), (0, 0), (.7, -.7)]],
    [[(-.18, .9), (-.75, 0), (-.18, -.9), (-.18, .9)], [(.18, .9), (.75, 0), (.18, -.9), (.18, .9)]],
    [_dia(0, .55, .3), [(-.7, -.2), (.7, -.2)], [(-.4, -.75), (.4, -.75)]]]
def rune(i, s=1.): return [np.array(l, float) * s for l in RUNES[i % len(RUNES)]]
def jag(a, b, seed, n=7, amp=.12, branch=2):      # รอยร้าวหยัก + กิ่ง
    rng = np.random.default_rng(seed); a, b = A(*a), A(*b); d = b - a; q = A(-d[1], d[0]); t = np.linspace(0, 1, n + 1)
    P = a + d * t[:, None] + q * (np.r_[0, (rng.random(n - 1) - .5) * 2 * amp, 0])[:, None]; out = [P]
    for k in range(branch):
        i = rng.integers(1, n - 1); e = P[i] + d * (.12 + .14 * rng.random()) + q * (.18 + .15 * rng.random()) * (1 if k % 2 else -1); m = (P[i] + e) / 2 + q * (rng.random() - .5) * amp; out.append(np.array([P[i], m, e]))
    return out
class Decals:      # ลายฉายลงผิวในระนาบท้องถิ่น
    def __init__(s): s.L = []
    def add(s, kind, c, n, up, lines, width, depth=None):
        n = nrm(A(*n)); v = A(*up); v = nrm(v - n * (v @ n)); u = np.cross(v, n)
        ext = max(np.abs(l).max() for l in lines) + width * 4; s.L.append((kind, A(*c), n, u, v, lines, width, depth or max(ext * .6, .05), ext))
        return s
    def __call__(s, o):
        P = o.D['P']; N = o.D['N']
        for kind, c, n, u, v, lines, width, depth, ext in s.L:
            q = P - c; uv = np.stack([q @ u, q @ v], 1); m = (np.abs(q @ n) < depth) & (N @ n > .35) & (np.abs(uv).max(1) < ext); z = np.nonzero(m)[0]
            if not len(z): continue
            d = np.full(len(z), 9.)
            if kind == 'crack':      # d = ระยะ / ความกว้างตรงจุดนั้น
                Q = uv[z]
                for i, l in enumerate(lines):
                    l = np.asarray(l, float); ab = np.diff(l, axis=0); ln = np.linalg.norm(ab, axis=1); acc = np.r_[0, np.cumsum(ln)]
                    for j in range(len(ab)):
                        t = np.clip((Q - l[j]) @ ab[j] / max(ln[j] ** 2, 1e-12), 0, 1); dd = np.linalg.norm(Q - l[j] - t[:, None] * ab[j], axis=1); u_ = (acc[j] + t * ln[j]) / acc[-1]
                        w_ = .45 + .65 * np.sin(math.pi * (.06 + .88 * u_)) ** .7 if i == 0 else .55 * (1 - u_) + .32
                        d = np.minimum(d, dd / (width * w_))
                k_ = np.zeros(o.n); 
                def R_(lim, soft): k = np.zeros(o.n); k[z] = ss(lim + soft, lim - soft, d); return k
                o.put(R_(1.9, .2), c=o.c * .25, h=-width * .6); o.put(R_(.85, .16), c=heat(np.full(o.n, .47)), g=.85, m=0, r=.5); o.put(R_(.36, .12), c=heat(np.full(o.n, .80)), g=1.)
                continue
            for l in lines: d = np.minimum(d, seg_dist(uv[z], l, pad=width * 4))
            def K(w, soft=.1): k = np.zeros(o.n); k[z] = ss(w * (1 + soft), w * (1 - soft), d); return k
            if kind == 'carve':
                o.put(K(width * 1.9) * (1 - K(width)), c=np.minimum(o.c * 1.7, 1)); o.put(K(width), c=o.c * .28, h=-width * .9)
            elif kind == 'gold':
                o.put(K(width * 1.75), c=o.c * .3, h=-width * .5); o.put(K(width), c=TGOLD, h=width * .7, r=.3, m=1., g=0)
            elif kind == 'rune':
                o.put(K(width * 1.7), c=o.c * .25, h=-width * .5); o.put(K(width), c=TGOLD, h=width * .4, r=.3, m=1.); o.put(K(width * .48, .12), c=heat(np.full(o.n, .58)), g=.8, m=0, r=.45)
            elif kind == 'dark':
                o.put(K(width), c=o.c * .2, h=-width * .25)
def apply_decals(md, dec, classes=('stone', 'wgold')):
    for pc in md.pieces:
        for p in pc.parts:
            if p.cls in classes:
                f0 = p.deco; p.deco = (lambda o, f0=f0: (f0 and f0(o), dec(o)))

# ---------- แถบทองนูนตามผิว ----------
class Surface:
    def __init__(s, parts):
        V, F, o = [], [], 0
        for p in parts: V.append(p.V); F.append(p.F + o); o += len(p.V)
        s.T = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist())
    def hit(s, q, n):
        h = s.T.ray_cast(Vector(q + n * .8), Vector(-n), 1.6)
        return None if h[0] is None else (np.array(h[0]), np.array(h[1]))
def bar(C, N, w, h, cls='wgold', seed=1, closed=False, lo=0.):
    """แถบสี่เหลี่ยมคางหมูตามจุด C แนวผิว N · มุมหักต่อแบบ miter · ปลายเรียว"""
    C = np.asarray(C, float); N = nrm(np.asarray(N, float)); m = len(C); rings = []
    for i in range(m):
        a = C[i] - C[i - 1] if (i or closed) else C[1] - C[0]; b = C[(i + 1) % m] - C[i] if (i < m - 1 or closed) else C[i] - C[i - 1]
        a, b = nrm(a), nrm(b); n = N[i]; sa, sb = nrm(np.cross(a, n)), nrm(np.cross(b, n)); s = nrm(sa + sb); k = 1 / max(s @ sa, .45)
        e = 1. if closed or 0 < i < m - 1 else .8
        rings.append(np.array([C[i] - s * w * k * e - n * h * 1.2, C[i] + s * w * k * e - n * h * 1.2, C[i] + s * w * .62 * k * e + n * h * e, C[i] - s * w * .62 * k * e + n * h * e]))
    if closed: rings.append(rings[0])
    V, F = fxkit._loft(rings, not closed)
    if closed: fi, F = clean(V, F); V = V[fi]
    p = Part(V, outward(V, F), cls, boost=1.3, sharp=35)
    p.deco = lambda o: o.put(np.ones(o.n), c=TGOLD * (.8 + .35 * ns(o.D['P'], 14, 3))[:, None], r=.3, m=1.)
    p.lo = None if not lo else (p.V.copy(), p.F[:max(int(len(p.F) * lo), 8)].copy()); return p
def drape(surf, c, n, up, line, w, h, step=.04, lift=0., glow=False, minr=0., **kw):
    """วางเส้น 2D (ม.) ลงผิว → แถบทองนูน"""
    n = nrm(A(*n)); v = A(*up); v = nrm(v - n * (v @ n)); u = np.cross(v, n); c = A(*c); line = np.asarray(line, float)
    pts = [line[0]]
    for a, b in zip(line[:-1], line[1:]):
        k = max(int(np.ceil(np.linalg.norm(b - a) / step)), 1); pts += [a + (b - a) * (i + 1) / k for i in range(k)]
    C, N = [], []
    for p in pts:
        r = surf.hit(c + u * p[0] + v * p[1], n)
        if r is None or np.linalg.norm(r[0]) < minr: continue
        C.append(r[0] + r[1] * lift); N.append(nrm(r[1] + n * .6))
    drape.k = (getattr(drape, 'k', 0) + 1) % 7; h = h * (1 + .09 * drape.k)
    closed = len(C) > 3 and np.linalg.norm(line[0] - line[-1]) < 1e-6
    if closed: C, N = C[:-1], N[:-1]
    return bar(C, N, w, h, closed=closed, **kw) if len(C) > 1 else []
def pyramid(c, n, r, h, seed=0, sides=4, cls='wgold', up=(0, 0, 1), lo=.5, bev=None):
    n = nrm(A(*n)); u = A(*up); u = nrm(u - n * (u @ n)); v = np.cross(n, u); c = A(*c)
    pts = [c + (u * math.cos(TAU * i / sides) + v * math.sin(TAU * i / sides)) * r - n * r * .3 for i in range(sides)] + [c + (u * math.cos(TAU * i / sides) + v * math.sin(TAU * i / sides)) * r + n * r * .12 for i in range(sides)] + [c + n * h]
    return chunk(pts, r * .09 if bev is None else bev, seed, cls, lo=lo)
def shift(md, t):      # เลื่อนทั้งโมเดล (ลายยังคำนวณในพิกัดเดิม)
    t = A(*t)
    for pc in md.pieces:
        pc.origin = pc.origin + t
        for p in pc.parts:
            f = p.deco
            def g(o, f=f):
                P = o.D['P']; o.D['P'] = P - t; f(o); o.D['P'] = P
            p.deco = None if f is None else g
            p.V = p.V + t
            if p.lo is not None: p.lo = (p.lo[0] + t, p.lo[1])
    return md
def centroid(md):
    tot, c = 0., np.zeros(3)
    for pc in md.pieces:
        for p in pc.parts:
            V = p.V; T = V[p.F]; vol = np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2])) / 6; tot += vol.sum(); c += (T.sum(1) / 4 * vol[:, None]).sum(0)
    return c / tot
