# ชุดร่วมธาตุน้ำ: ทองจมทะเล + สนิมเขียว + มุก + ปะการัง + อความารีน · ลาย = ม้วนคลื่น + เกล็ด
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from fxkit import *
import fxkit
from fxkit import _loft
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
def lin(*c): c = A(*c); return ((c + .055) / 1.055) ** 2.4
GOLDC, GOLDD, GOLDE, VERD = lin(.93, .59, .16), lin(.52, .27, .05), lin(1., .80, .36), lin(.10, .38, .34)
PEARLC, CORALC, TEAL, TEALD, WHITE = lin(.80, .86, .90), lin(.80, .22, .20), lin(.10, .75, .85), lin(.02, .22, .30), lin(.90, 1., 1.)
fxkit.HEAT[:] = [(0, lin(.01, .12, .18)), (.35, lin(.03, .42, .55)), (.65, TEAL), (1., lin(.85, 1., 1.))]
def tile(c, n): return np.broadcast_to(c, (n, 3))
def crisp(d, w): return ss(w * 1.08, w * .92, np.abs(d))      # ขอบแข็ง 1-2 จุดภาพ

# ================= รูปทรง =================
def lo_n(V, n): return (np.asarray(V[:3], float).copy(), np.zeros((max(int(n), 1), 3), int))      # ตัวเบายุบขอบเอง: บอกแค่จำนวนหน้าเป้า
def shell(Po, Pi, cls, lo=None, wrap=False, e=None, w=None, st=None, sharp=55, deco=None, boost=1.):
    """เปลือกปิดจากตารางสองผิว (nu, nv, 3) · wrap = แกน u เป็นวง · ขอบที่หนา 0 ถูกเชื่อมเอง"""
    nu, nv = Po.shape[:2]; V = np.concatenate([Po.reshape(-1, 3), Pi.reshape(-1, 3)]); o = nu * nv; F = []
    I = lambda i, j: (i % nu) * nv + j
    mu = nu if wrap else nu - 1
    for i in range(mu):
        for j in range(nv - 1):
            a, b, c, d = I(i, j), I(i + 1, j), I(i + 1, j + 1), I(i, j + 1); F += [(a, b, c), (a, c, d), (a + o, c + o, b + o), (a + o, d + o, c + o)]
    def strip(a, b): F.extend([(a, a + o, b + o), (a, b + o, b)])
    for i in range(mu): strip(I(i, 0), I(i + 1, 0)); strip(I(i + 1, nv - 1), I(i, nv - 1))
    if not wrap:
        for j in range(nv - 1): strip(I(0, j + 1), I(0, j)); strip(I(nu - 1, j), I(nu - 1, j + 1))
    F = np.array(F)
    def ex(x, d=1):
        if x is None: return None
        x = np.asarray(x, float)
        x = x.reshape((o,) if d == 1 else (o, d)); return np.concatenate([x, x])
    e, w, st = ex(e), ex(w), ex(st, 2)
    fi, F = clean(V, F); V = V[fi]; F = outward(V - V.mean(0), F)
    pick = lambda q: None if q is None else q[fi]
    return Part(V, F, cls, pick(e), pick(w), pick(st), None if lo is None else lo_n(V, lo), deco, boost, sharp)
def blade(C, wa, wb, th, cls, up=Z, lo=40, edge=1., e=None, sharp=35, deco=None, boost=1., sec=8):
    """ใบมีด/ครีบตามเส้นสัน C · wa, wb = ครึ่งกว้างสองข้าง (ข้าง = T×up) · th = ครึ่งหนาที่สัน · st = (ระยะตามยาว, ตำแหน่งขวาง -1..1)"""
    C = np.asarray(C, float); n = len(C); wa, wb, th = [np.broadcast_to(q, (n,)).astype(float) for q in (wa, wb, th)]; T = nrm(np.gradient(C, axis=0)); u = A(*up)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; rings, st, W, E = [], [], [], []
    for i in range(n):
        uu = nrm(u - T[i] * (u @ T[i])); x = np.cross(T[i], uu); a, b, h = wa[i], wb[i], th[i]
        if a + b <= 1e-5: rings.append(C[i][None]); st.append([(L[i], 0)]); W.append(np.full(1, edge)); E.append(0); continue
        q = [(a, 0), (a * .55, h * .62), (0, h), (-b * .55, h * .62), (-b, 0), (-b * .55, -h * .62), (0, -h), (a * .55, -h * .62)]
        k8 = (1, .55, 0, -.55, -1, -.55, 0, .55); pick = range(8) if sec == 8 else (0, 2, 4, 6)
        rings.append(np.array([C[i] + x * q[j][0] + uu * q[j][1] for j in pick])); st.append([(L[i], k8[j]) for j in pick])
        W.append(np.array([(edge, 0, 0, 0, edge, 0, 0, 0.)[j] for j in pick])); E.append(0 if e is None else np.broadcast_to(e, (n,))[i])
    p = loft(rings, cls, e=[np.full(len(r), v) for r, v in zip(rings, E)], w=W, st=np.concatenate(st).astype(float), lo=None, sharp=sharp, deco=deco, boost=boost)
    if lo: p.lo = lo_n(p.V, lo)
    return p
def path(P, n=24): return spline([A(*p) for p in P], n)
def keys(n, K): return interp(np.linspace(0, 1, n + 1), K)
def pipe(P, K, cls, seg=8, n=24, lo=24, flat=1., up=Z, sharp=50, **kw):      # ท่อตามจุดควบคุม รัศมีตามหมุด
    C = path(P, n); p = tube(C, keys(n, K), cls, seg, flat, up, lo=None, sharp=sharp, **kw)
    if lo: p.lo = lo_n(p.V, lo)
    return p
def curl(c, u, v, R, turns=1.25, a0=0., shrink=.75, n=30, out=0.):      # ก้นหอยในระนาบ (u,v)
    u, v = nrm(A(*u)), nrm(A(*v)); t = np.linspace(0, 1, n + 1); a = a0 + t * turns * TAU; r = R * (1 - shrink * t)
    return A(*c) + u * (r * np.cos(a))[:, None] + v * (r * np.sin(a))[:, None] + np.cross(u, v) * (out * t)[:, None]
def facing(n, up=(0, 0, 1)):
    z = nrm(A(*n)); y = A(*up); y = y - z * (y @ z); y = y if np.linalg.norm(y) > 1e-6 else np.cross(z, X); y = nrm(y); return np.stack([np.cross(y, z), y, z], 1)
def rev(prof, seg, cls, axis=Y, c=(0, 0, 0), lo=40, w=None, up=(0, 0, 1), sharp=40, **kw):
    if w is None: w = [1 if 0 < i < len(prof) - 1 else 0 for i in range(len(prof))]
    p = revolve(prof, seg, cls, (facing(axis, up), A(*c)), lo=0, w=w, sharp=sharp, **kw)
    if lo: p.lo = lo_n(p.V, lo)
    return p
def ring(c, axis, R, hr, hz, cls, seg=20, lo=30, up=(0, 0, 1), full=True, **kw):      # วงแหวนลบมุม
    b = min(hr, hz) * .45; p = [(R - hr, -hz + b), (R - hr + b, -hz), (R + hr - b, -hz), (R + hr, -hz + b), (R + hr, hz - b), (R + hr - b, hz), (R - hr + b, hz), (R - hr, hz - b), (R - hr, -hz + b)]
    if not full: p = [(R - hr, -hz * .55), (R, -hz), (R + hr, -hz * .55), (R + hr, hz * .55), (R, hz), (R - hr, hz * .55), (R - hr, -hz * .55)]
    return rev(p, seg, cls, axis, c, lo=lo, up=up, w=[.7] * len(p), **kw)
def ball(c, r, cls, sub=2, lo=20, scale=(1, 1, 1), **kw):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); V = np.array([v.co[:] for v in bm.verts]); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    V = V * r * A(*scale) + A(*c); return Part(V, F, cls, st=V[:, :2], lo=lo_n(V, lo) if lo else None, **kw)
def com(parts):      # ศูนย์กลางมวลจากปริมาตรของเปลือกปิด
    M, S = np.zeros(3), 0
    for p in parts:
        V, F = p.V, p.F; o = V.mean(0); a, b, c = V[F[:, 0]] - o, V[F[:, 1]] - o, V[F[:, 2]] - o; v = np.einsum('ij,ij->i', a, np.cross(b, c)) / 6; vol = v.sum()
        if vol > 1e-9: M += (o + ((a + b + c) / 4 * v[:, None]).sum(0) / vol) * vol; S += vol
    return M / S

# ================= ลาย (พิกัด 2D) =================
def scales(u, v, s, lw):      # เกล็ดซ้อน: คืน (เส้นขอบ, ความลึกในเกล็ด 0..1) · u = ตามยาว (เกล็ดบานไปทาง -u)
    R = .62 * s; line = np.zeros(len(u)); depth = np.zeros(len(u)); done = np.zeros(len(u), bool); i0 = np.floor(u / s).astype(int)
    for k in (-1, 0, 1):
        i = i0 + k; off = (i % 2) * .5 * s; j = np.round((v - off) / s); d = np.hypot(u - i * s, v - off - j * s); hit = ~done & (d < R + lw * 1.3)
        line = np.where(hit, crisp(d - R, lw), line); depth = np.where(hit, np.clip(d / R, 0, 1), depth); done |= hit
    return line, depth
def poly_spiral(cx, cy, R, turns=1.35, a0=0., flip=1, tail=True, n=28):      # ม้วนคลื่น + หางลากต่อ
    t = np.linspace(0, 1, n); a = a0 + flip * t * turns * TAU; r = R * (1 - .72 * t); P = np.c_[cx + r * np.cos(a), cy + r * np.sin(a)]
    if tail:
        d = A(math.sin(a0) * flip, -math.cos(a0) * flip); m = P[0] + d * R * .9 + (P[0] - A(cx, cy)) * .15; e = P[0] + d * R * 1.9 - (P[0] - A(cx, cy)) * .25
        P = np.concatenate([bez([P[0], m, e], 8)[::-1], P[1:]])
    return P

# ================= วัสดุ =================
def m_gold(o):
    P = o.D['P']; v = fbm(P, 6, 9, 2); o.c[:] = GOLDC * (.95 + .10 * v)[:, None]; o.r[:] = .28 + .06 * v; o.m[:] = 1
    o.put(ss(.55, .25, ns(P, 7, 17)) * .5, c=GOLDD, r=.36)      # คราบเข้มอุ่น
    o.put(ss(.66, .84, ns(P, 5, 23)) * .75, c=VERD, r=.55, m=.4)      # สนิมเขียวเป็นหย่อม
    o.put(o.D['w'] * .9, c=GOLDE, r=.2)
def engrave(o, k, h=-.004): o.put(k, c=VERD * .55, h=h, r=.5, m=.5, g=0)
def inlay(o, k, h=.003): o.put(k, c=GOLDC, h=h, r=.26, m=1, g=0)
def tline(o, k, g=.85): o.put(k, c=TEAL, g=g, m=0, r=.3)
def m_bronze(o):      # สำริดเขียวทะเลเข้ม (ด้ามตรีศูล)
    P = o.D['P']; v = fbm(P, 6, 3, 2); o.c[:] = lin(.06, .29, .33) * (.8 + .4 * v)[:, None]; o.r[:] = .36; o.m[:] = .7; o.put(o.D['w'] * .25, c=lin(.30, .62, .60), r=.3)
def m_pearl(o):      # มุก: ขาวนวลเหลือบชมพู/เขียว
    P = o.D['P']; a = ns(P, 3.2, 31); b = ns(P, 4.5, 41); o.c[:] = tile(PEARLC, o.n).copy(); o.put(ss(.45, .75, a) * .8, c=lin(.95, .73, .80)); o.put(ss(.48, .76, b) * .7, c=lin(.66, .92, .83)); o.put(ss(.55, .8, ns(P, 7, 51)) * .5, c=lin(.74, .76, .96))
    o.r[:] = .16; o.m[:] = .25; o.g[:] = .02
def m_pglow(o):      # ไข่มุกเรือง
    m_pearl(o); P, N = o.D['P'], o.D['N']; t = fbm(P, 7, 5, 2); o.c *= (.80 + .10 * t)[:, None]; o.g[:] = .05 + .08 * ss(.4, .75, t); o.put(ss(.2, -.8, N[:, 2]) * .65, c=lin(.30, .72, .80), g=.16); o.put(ss(.55, .85, ns(P, 11, 61)) * .5, c=lin(.55, .95, 1.), g=.28)
def m_coral(o):
    P = o.D['P']; v = fbm(P, 9, 13, 2); d, _ = dimple(P, .022, 3); o.c[:] = CORALC * (.75 + .45 * v)[:, None]; o.r[:] = .48; o.m[:] = 0; o.h = .0015 * np.clip(d, 0, 1)
    o.put(ss(.35, .15, d), c=lin(.98, .62, .52))
def m_aqua(o):      # อความารีน
    P, N = o.D['P'], o.D['N']; tone = hsh(np.round(N[:, 0] * 3), np.round(N[:, 1] * 3), np.round(N[:, 2] * 3), 5); k = np.clip(tone * .7 + .5 * (fbm(P, 14, 4, 2) - .3), 0, 1)
    o.c[:] = mix(mix(tile(TEALD, o.n), TEAL, ss(.1, .55, k)), WHITE, ss(.62, 1., k)); o.r[:] = .05; o.m[:] = .15; o.g[:] = .12 + .35 * ss(.35, .9, k)
def m_ivory(o):
    P = o.D['P']; t = np.clip(o.D['st'][:, 0] * 14, 0, 1); o.c[:] = lin(.93, .90, .80) * (.82 + .28 * fbm(P, 12, 2, 2))[:, None]; o.r[:] = .25; o.m[:] = 0
for _k, _f in dict(gold=m_gold, bronze=m_bronze, pearl=m_pearl, pglow=m_pglow, coral=m_coral, aqua=m_aqua, ivory=m_ivory).items(): fxkit.MATS[_k] = _f
def coral(base, dirs, r, seed=0, lo=14):      # กิ่งปะการังปลายมน: dirs = [(ปลายกิ่ง, กิ่งย่อย)]
    out = []; b = A(*base); rng = np.random.default_rng(seed)
    for tip, sub in dirs:
        t = A(*tip); m = b * .45 + t * .55 + (rng.random(3) - .5) * r * 3; out.append(pipe([b, m, t], [(0, r), (.6, r * .72), (.92, r * .6), (1, 0)], 'coral', seg=6, n=6, lo=lo))
        for s in sub:
            q = path([b, m, t], 10)[5]; s = A(*s); out.append(pipe([q, q * .4 + s * .6 + (rng.random(3) - .5) * r * 2, s], [(0, r * .62), (.9, r * .45), (1, 0)], 'coral', seg=5, n=5, lo=lo // 2))
    return out
