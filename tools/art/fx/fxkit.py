# ชุดกลางของ "ของแข็งประจำท่า" ทุกธาตุ: ชิ้นส่วน (ลบมุม) → คลี่ผิวแผ่นเดียว → ลงสี/อบ → ตัวเบา _l → .blend · check() · แผ่นตรวจ
# แกน: หัว/ทิศพุ่ง +Y บน +Z หน่วยเมตร · สีที่ใส่ในชุดนี้เป็นค่า linear (แปลงเป็น sRGB ตอนเขียนภาพ)
# วิธีใช้กับธาตุอื่น (ดู fire/): models.py คืน Model/Piece/Part → Set(ธาตุ, โมเดล).bake() → .save() → check() · sheet()
#   สี: เติมวัสดุใน fxkit.MATS[ชื่อ] = fn(Surf) · เปลี่ยนสีความร้อนที่ขอบด้วย fxkit.HEAT[:] = [(t, สี), ...] · ลายเฉพาะชิ้น = Part.deco(Surf)
import sys, os, math, io, time, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../guardian', HERE + '/../beast']
from kit import cells, hsh, ao as _ao
from akit import fbm, ns, ss, mix, vn, raster, reset
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
TAU = math.tau
A = lambda *v: np.array(v, float)
def nrm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def rotm(axis, a): return np.array(Matrix.Rotation(a, 3, Vector(axis).normalized()))
def bez(P, n):      # เส้นโค้ง bezier (3 หรือ 4 จุดคุม) n+1 จุด
    t = np.linspace(0, 1, n + 1)[:, None]; P = [np.asarray(p, float) for p in P]
    while len(P) > 1: P = [a * (1 - t) + b * t for a, b in zip(P[:-1], P[1:])]
    return P[0]
def spline(P, n):      # Catmull-Rom ผ่านทุกจุด → n+1 จุด
    P = np.asarray(P, float); m = len(P) - 1; t = np.linspace(0, m, n + 1); i = np.minimum(t.astype(int), m - 1); f = (t - i)[:, None]
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); p0, p1, p2, p3 = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return .5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)
def interp(t, K):      # ค่าตามจุดหมุด [(t, v), ...]
    K = np.asarray(K, float); return np.interp(t, K[:, 0], K[:, 1])

# ================= ชิ้นส่วน =================
class Part:      # e = ความร้อน 0..1 (เรือง) · w = ขอบสึก (สว่างขึ้น) · st = พิกัดลายของชิ้น · lo = (จุด, หน้า) ของตัวเบา หรือ None = ตัดทิ้ง
    def __init__(s, V, F, cls, e=None, w=None, st=None, lo=None, deco=None, boost=1., sharp=50):
        s.V = np.asarray(V, float); s.F = np.asarray(F, int).reshape(-1, 3); n = len(s.V); s.cls = cls
        s.e = np.zeros(n) if e is None else np.broadcast_to(e, (n,)).astype(float).copy()
        s.w = np.zeros(n) if w is None else np.broadcast_to(w, (n,)).astype(float).copy()
        s.st = np.zeros((n, 2)) if st is None else np.asarray(st, float)
        s.lo = lo; s.deco = deco; s.boost = boost; s.sharp = sharp
    def copy(s):
        p = Part(s.V.copy(), s.F.copy(), s.cls, s.e, s.w, s.st.copy(), None if s.lo is None else (s.lo[0].copy(), s.lo[1].copy()), s.deco, s.boost, s.sharp); return p
    def xf(s, R=None, t=(0, 0, 0)):
        R = np.eye(3) if R is None else np.asarray(R, float); s.V = s.V @ R.T + t
        if s.lo is not None: s.lo = (s.lo[0] @ R.T + t, s.lo[1])
        if np.linalg.det(R) < 0: s.F = s.F[:, ::-1]; s.lo = None if s.lo is None else (s.lo[0], s.lo[1][:, ::-1])
        return s
    def mirror(s): return s.copy().xf(np.diag([-1., 1, 1]))
    def rot(s, axis, a, c=(0, 0, 0)): R = rotm(axis, a); c = np.asarray(c, float); return s.copy().xf(R, c - R @ c)

def volume(V, F): return np.einsum('ij,ij->i', V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum() / 6
def outward(V, F): return F if volume(V - V.mean(0), F) >= 0 else F[:, ::-1]
def clean(V, F):      # ตัดหน้าแบนติดศูนย์จากจุดซ้ำ แล้วเชื่อมจุด
    k = np.round(V * 1e5).astype(np.int64); _, fi, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); F = inv.ravel()[F]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; return fi, F

def _loft(rings, cap):      # rings = list ของวง (m,3) หรือจุดเดียว (1,3)
    V, off = [], []; n = 0
    for r in rings: off.append((n, len(r))); V.append(r); n += len(r)
    V = np.concatenate(V); F = []
    for (a, m), (b, k) in zip(off[:-1], off[1:]):
        M = max(m, k)
        for j in range(M):
            p, q = a + j % m, a + (j + 1) % m; r, t = b + j % k, b + (j + 1) % k
            if m == 1: F.append((p, t, r))
            elif k == 1: F.append((p, q, r))
            else: F += [(p, q, t), (p, t, r)]
    for (a, m), flip, do in ((off[0], True, cap), (off[-1], False, cap)):
        if m < 3 or not do: continue
        T = tessellate_polygon([[Vector(v) for v in V[a:a + m]]])
        # จัดทิศฝาให้เดินสวนกับผนัง
        E = set()
        for f in F:
            for i in range(3): E.add((f[i], f[(i + 1) % 3]))
        for t in T:
            t = [a + i for i in t]
            if any((t[i], t[(i + 1) % 3]) in E for i in range(3)): t = t[::-1]
            F.append(tuple(t))
    return V, np.array(F)
def loft(rings, cls, e=None, w=None, st=None, lo=(2, None), deco=None, boost=1., sharp=50, cap=True):
    """e, w: ค่าต่อจุดของวง (list ต่อวง) หรือ array (m,) ใช้ทุกวง · lo = (ข้ามวงทีละกี่วง, ดัชนีจุดในวงที่เก็บ)"""
    rings = [np.atleast_2d(np.asarray(r, float)) for r in rings]
    def expand(x):
        if x is None: return None
        out = []
        for i, r in enumerate(rings):
            v = x[i] if isinstance(x, list) else x; v = np.broadcast_to(v, (len(r),)) if np.ndim(v) == 0 or len(v) == len(r) else np.full(len(r), np.max(v)); out.append(v)
        return np.concatenate(out).astype(float)
    V, F = _loft(rings, cap); F = outward(V, F)
    if st is None:      # st = (ระยะตามยาว ม., ระยะรอบวง ม.)
        c = np.array([r.mean(0) for r in rings]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; st = []
        for i, r in enumerate(rings):
            d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(r, axis=0), axis=1))] if len(r) > 1 else A(0); st.append(np.stack([np.full(len(r), L[i]), d], 1))
        st = np.concatenate(st)
    low = None
    if lo is not None:
        step, keep = lo; idx = list(range(0, len(rings), step))
        if idx[-1] != len(rings) - 1: idx.append(len(rings) - 1)
        sub = [rings[i] if keep is None or len(rings[i]) == 1 else rings[i][list(keep)] for i in idx]; lv, lf = _loft(sub, cap); low = (lv, outward(lv, lf))
    return Part(V, F, cls, expand(e), expand(w), st, low, deco, boost, sharp)

def frame(o=(0, 0, 0), x=(1, 0, 0), y=(0, 1, 0)):      # กรอบท้องถิ่น: คืน (R, o) ; z = x × y
    x = nrm(A(*x)); y = A(*y); y = nrm(y - x * (x @ y)); return np.stack([x, y, np.cross(x, y)], 1), A(*o)
def inset(P, d):      # ร่นเส้นขอบ 2D เข้าใน (ทวนเข็ม)
    a = nrm(P - np.roll(P, 1, 0)); b = nrm(np.roll(P, -1, 0) - P); na = np.stack([-a[:, 1], a[:, 0]], 1); nb = np.stack([-b[:, 1], b[:, 0]], 1); m = na + nb
    k = 1 + (na * nb).sum(1); return P + m / np.maximum(k, .35)[:, None] * d
def ccw(P):
    P = np.asarray(P, float); x, y = P[:, 0], P[:, 1]; return P if (x * np.roll(y, -1) - np.roll(x, -1) * y).sum() > 0 else P[::-1]
def slab(outline, th, bev, cls, fr=None, dome=0., lostep=2, e=None, deco=None, boost=1., z=0., wear=1.):
    """แผ่นหนาตามเส้นขอบ 2D พร้อมลบมุมรอบ · dome = โป่งกลางหน้าบน · e(P2d) = ความร้อน"""
    P = ccw(outline); R, o = fr or frame(); I = inset(P, bev); h = th / 2
    def ring(Q, zz): return np.c_[Q, np.full(len(Q), zz + z)]
    rings = [ring(I, -h), ring(P, -h + bev), ring(P, h - bev), ring(I, h)]
    if dome: c = I.mean(0); rings.append(ring(c + (I - c) * .55, h + dome * .8)); rings.append(np.array([[c[0], c[1], h + dome + z]]))
    n = len(P); ev = np.zeros(n) if e is None else e(P); W = [wear * .0, wear, wear, wear * 0] + ([0, 0] if dome else [])
    st = np.concatenate([r[:, :2] for r in rings]); part = loft(rings, cls, e=[ev if len(r) == n else ev.mean() for r in rings], w=[np.full(len(r), v) for r, v in zip(rings, W)], st=st, lo=None, deco=deco, boost=boost)
    if lostep:
        Q = P[::lostep]; lv, lf = _loft([ring(Q, -h), ring(Q, h + dome * .5)], True); part.lo = (lv, outward(lv, lf))
    return part.xf(R, o)
def revolve(profile, n, cls, fr=None, lo=8, e=None, w=None, deco=None, boost=1., sharp=50, a0=0.):
    """หมุนหน้าตัด [(r, z), ...] รอบแกน z ท้องถิ่น · ปลายที่ r=0 ปิดเอง · หน้าตัดที่ไม่แตะแกน = วงแหวน (เส้นปิด)"""
    R, o = fr or frame(); prof = np.asarray(profile, float); closed = prof[0, 0] > 1e-9 and prof[-1, 0] > 1e-9
    def make(n, keep):
        rings = []
        for i in keep:
            r, z = prof[i]
            if r <= 1e-9: rings.append(np.array([[0, 0, z]]))
            else: a = a0 + np.arange(n) / n * TAU; rings.append(np.c_[r * np.cos(a), r * np.sin(a), np.full(n, z)])
        if closed: rings.append(rings[0])
        V, F = _loft(rings, False); fi, F = clean(V, F); V = V[fi]; return V, outward(V, F), rings, fi
    V, F, rings, fi = make(n, range(len(prof)))
    def expand(x):
        if x is None: return None
        x = list(x); x = x + x[:1] if closed else x; return np.concatenate([np.full(len(r), x[i]) for i, r in enumerate(rings)])[fi]
    st = np.stack([np.arctan2(V[:, 1], V[:, 0]) / TAU % 1, np.hypot(V[:, 0], V[:, 1])], 1)
    low = None
    if lo: keep = list(range(len(prof))); lv, lf, _, _ = make(lo, keep if len(prof) <= 5 else sorted(set(range(0, len(prof), 2)) | {len(prof) - 1})); low = (lv, lf)
    return Part(V, F, cls, expand(e), expand(w), st, low, deco, boost, sharp).xf(R, o)
def tube(C, r, cls, seg=8, flat=1., up=(0, 0, 1), e=None, w=None, lo=(3, None), deco=None, boost=1., sharp=50):
    """ท่อตามเส้น C รัศมี r ต่อจุด (0 = ปลายแหลม) · flat = บีบแนว up"""
    C = np.asarray(C, float); r = np.broadcast_to(r, (len(C),)); T = nrm(np.gradient(C, axis=0)); u = A(*up); rings = []
    a = np.arange(seg) / seg * TAU
    for i, (c, t) in enumerate(zip(C, T)):
        u = u - t * (u @ t); u = u / max(np.linalg.norm(u), 1e-9); x = np.cross(u, t)
        rings.append(c[None] if r[i] <= 1e-6 else c + r[i] * (np.cos(a)[:, None] * x + np.sin(a)[:, None] * u * flat))
    if lo is not None and lo[1] is None and seg > 5: lo = (lo[0], range(0, seg, 2))
    ee = None if e is None else [np.full(len(q), v) for q, v in zip(rings, np.broadcast_to(e, (len(C),)))]
    ww = None if w is None else [np.full(len(q), v) for q, v in zip(rings, np.broadcast_to(w, (len(C),)))]
    return loft(rings, cls, e=ee, w=ww, lo=lo, deco=deco, boost=boost, sharp=sharp)
def spike(base, tip, r, cls, bend=(0, 0, 0), seg=6, n=4, flat=1., up=None, **kw):      # เขี้ยว/หนามปลายแหลม
    base, tip = A(*base), A(*tip); d = tip - base; C = bez([base, base + d * .5 + A(*bend), tip], n); rr = r * (1 - np.linspace(0, 1, n + 1) ** 1.3); rr[-1] = 0
    kw.setdefault('lo', (n, range(0, seg, 2))); up = up if up is not None else ((0, 0, 1) if abs(nrm(d)[2]) < .9 else (0, 1, 0)); return tube(C, rr, cls, seg, flat, up, **kw)
def gem(c, normal, r, h=None, cls='gem', n=8, boost=1.5):      # ผลึกเหลี่ยมเม็ด
    h = h or r * .6; z = nrm(A(*normal)); x = nrm(np.cross(A(0, 1, 0) if abs(z[1]) < .9 else A(1, 0, 0), z)); fr = (np.stack([x, np.cross(z, x), z], 1), A(*c))
    return revolve([(0, -h * .5), (r, -h * .1), (r, h * .15), (r * .6, h * .75), (0, h)], n, cls, fr, lo=4, sharp=25, boost=boost)
def rivet(c, normal, r, cls='iron'):
    z = nrm(A(*normal)); x = nrm(np.cross(A(0, 1, 0) if abs(z[1]) < .9 else A(1, 0, 0), z)); fr = (np.stack([x, np.cross(z, x), z], 1), A(*c))
    return revolve([(0, -r * .5), (r, -r * .3), (r * .75, r * .45), (0, r * .7)], 6, cls, fr, lo=0, w=[0, 1, 1, 0])

# ================= ลายประจำธาตุ (พิกัด 2D) =================
def seg_dist(P, poly, pad=.3):      # ระยะจากจุด 2D ถึงเส้นหัก
    poly = np.asarray(poly, float); d = np.full(len(P), 9.); lo, hi = poly.min(0) - pad, poly.max(0) + pad; z = np.nonzero(((P > lo) & (P < hi)).all(1))[0]; Q = P[z]
    for a, b in zip(poly[:-1], poly[1:]):
        ab = b - a; t = np.clip((Q - a) @ ab / max(ab @ ab, 1e-12), 0, 1); d[z] = np.minimum(d[z], np.linalg.norm(Q - a - t[:, None] * ab, axis=1))
    return d
def stroke(P, poly, width, soft=.35): return ss(width * (1 + soft), width * (1 - soft), seg_dist(P, poly, pad=width * 3))

# ================= ชิ้น/โมเดล =================
class Piece:
    def __init__(s, name, origin=(0, 0, 0)): s.name, s.origin, s.parts = name, A(*origin), []
    def add(s, *p):
        for q in p: s.parts += q if isinstance(q, (list, tuple)) else [q]
        return s
class Model:
    def __init__(s, name, budget, **view): s.name, s.budget, s.view, s.pieces = name, budget, view, []
    def piece(s, sub='', origin=(0, 0, 0)):
        p = Piece(s.name + ('.' + sub if sub else ''), origin); s.pieces.append(p); return p

def corner_normals(V, F, sharp):      # เฉลี่ยตามพื้นที่ เฉพาะหน้าที่หักไม่เกิน sharp องศา
    cr = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fn = nrm(cr); inc = [[] for _ in V]
    for i, f in enumerate(F):
        for v in f: inc[v].append(i)
    N = np.zeros((len(F), 3, 3)); c = math.cos(math.radians(sharp))
    for i, f in enumerate(F):
        for j, v in enumerate(f):
            q = inc[v]; q = [k for k in q if fn[k] @ fn[i] > c]; N[i, j] = cr[q].sum(0)
    return nrm(N)

# ================= สีพื้นวัสดุ =================
IRON, GOLD, BASALT, OBSID = A(.035, .030, .032), A(.95, .60, .20), A(.030, .025, .025), A(.016, .012, .016)
HEAT = [(0, A(.10, .003, .001)), (.35, A(.55, .03, .004)), (.65, A(1., .32, .05)), (1., A(1., .75, .35))]
def heat(t):
    t = np.clip(t, 0, 1); return np.stack([np.interp(t, [k for k, _ in HEAT], [v[i] for _, v in HEAT]) for i in range(3)], -1)
def dimple(P, size, seed=0):      # รอยค้อน: ระยะถึงกลางช่อง (ต่อเนื่องที่ขอบ)
    Q = P / size; I = np.floor(Q); d1 = np.full(len(P), 9.); tone = np.zeros(len(P))
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                c = I + A(x, y, z); j = np.stack([hsh(c[:, 0] + seed, c[:, 1], c[:, 2], q) for q in (1, 2, 3)], 1); d = np.linalg.norm(c + .15 + .7 * j - Q, axis=1); n = d < d1; tone = np.where(n, j[:, 0], tone); d1 = np.where(n, d, d1)
    return d1, tone
class Surf:      # ผลลัพธ์การลงสีของจุดภาพกลุ่มหนึ่ง + คำสั่งตกแต่ง
    def __init__(s, D):
        n = len(D['P']); s.D = D; s.n = n; s.c = np.zeros((n, 3)); s.h = np.zeros(n); s.g = np.zeros(n); s.r = np.full(n, .5); s.m = np.zeros(n)
    def put(s, k, c=None, h=None, g=None, r=None, m=None):      # ผสมด้วยหน้ากาก k (0..1)
        k = np.clip(k, 0, 1)
        if c is not None: s.c = s.c + (np.asarray(c) - s.c) * k[:, None]
        if h is not None: s.h = s.h + h * k
        if g is not None: s.g = s.g + (g - s.g) * k
        if r is not None: s.r = s.r + (r - s.r) * k
        if m is not None: s.m = s.m + (m - s.m) * k
    def gold(s, k, h=.004): s.put(k, c=GOLD, h=h, r=.30, m=1., g=0)
    def groove(s, k, depth=.004): s.put(k, c=s.c * .25, h=-depth, r=.6)
    def glow(s, k, t=.7): s.put(k, c=heat(np.broadcast_to(t, (s.n,))), g=np.clip(.45 + np.broadcast_to(t, (s.n,)) * .6, 0, 1), m=0, r=.5)
def m_iron(o):
    P = o.D['P']; d, tone = dimple(P, .075); v = fbm(P, 5, 3); o.c[:] = IRON * (.92 + .2 * tone + .2 * (v - .5))[:, None]; o.h = .0035 * np.clip(d, 0, .9) ** 2; o.r[:] = .44 + .08 * (v - .5); o.m[:] = 1
    o.put(o.D['w'], c=IRON * 4.2, r=.34)
def m_gold(o):
    P = o.D['P']; d, tone = dimple(P, .06, 7); v = fbm(P, 7, 9); o.c[:] = GOLD * (.72 + .28 * tone + .3 * (v - .5))[:, None]; o.h = .0018 * d ** 2; o.r[:] = .30 + .08 * (v - .5); o.m[:] = 1
    o.put(o.D['w'] * .8, c=A(1., .78, .42), r=.24)
def m_basalt(o):
    P = o.D['P']; d, tone = dimple(P, .09, 11); v = fbm(P, 9, 5); e, _ = cells(P, 14, 3)
    o.c[:] = BASALT * (.7 + .8 * tone + .7 * (v - .5))[:, None]; o.h = .012 * (tone - .5) * ss(.95, .55, d) + .006 * v - .002 * ss(.07, .0, e) * ss(.45, .6, ns(P, 6, 2)); o.r[:] = .8; o.m[:] = 0
    o.put(o.D['w'], c=BASALT * 3.6, r=.6)
def m_obsid(o):
    P = o.D['P']; d, tone = dimple(P, .085, 13); v = fbm(P, 6, 8); o.c[:] = OBSID * (.7 + 1.2 * tone)[:, None]; o.h = .006 * d ** 2 + .0007 * np.sin(d * 16) ; o.r[:] = .16 + .06 * v; o.m[:] = .15
    o.put(o.D["w"], c=A(.09, .055, .075), r=.12)
def m_magma(o):
    P = o.D['P']; e, idc = cells(P + .03 * (ns(P, 12, 4)[:, None] - .5), 11, 5); v = fbm(P, 11, 6); vein = ss(.30, .02, e); o.c[:] = mix(np.broadcast_to(A(.05, .008, .004), (o.n, 3)), A(.22, .025, .006), ss(.35, .75, v)); o.h = .012 * ss(.0, .35, e) + .004 * v; o.r[:] = .65
    o.g[:] = .22 * ss(.5, .8, v); o.put(ss(.0, .55, vein), c=heat(.3 + .7 * vein), g=np.clip(.4 + .6 * vein, 0, 1))
def m_gem(o):
    P = o.D['P']; v = ns(P, 40, 51); o.c[:] = mix(np.broadcast_to(A(.22, .002, .004), (o.n, 3)), A(.85, .045, .012), ss(.3, .75, v)); o.r[:] = .06; o.g[:] = .25 + .45 * ss(.45, .8, v); o.m[:] = .2
def m_hot(o):
    P = o.D['P']; t = np.clip(.55 + .45 * o.D['e'] + .25 * (fbm(P, 14, 12) - .5), 0, 1); o.c[:] = heat(t); o.g[:] = np.clip(.5 + .5 * t, 0, 1); o.r[:] = .5
MATS = dict(iron=m_iron, gold=m_gold, basalt=m_basalt, obsid=m_obsid, magma=m_magma, gem=m_gem, hot=m_hot)

# ================= รวม คลี่ อบ บันทึก =================
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - .055)
def charts(F, n):
    c = np.arange(n)
    while True:
        mn = c[F].min(1); c2 = c.copy(); [np.minimum.at(c2, F[:, j], mn) for j in range(3)]; c2 = c2[c2]
        if (c2 == c).all(): return c[F[:, 0]]
        c = c2
class Set:
    def __init__(s, element, models, T=2048): s.el, s.models, s.T = element, models, T; s.tex = None
    def parts(s): return [(m, pc, p) for m in s.models for pc in m.pieces for p in pc.parts]
    def unwrap(s):
        import xatlas
        for m, pc, p in s.parts():
            fi, F = clean(p.V, p.F); ar = np.linalg.norm(np.cross(p.V[fi][F[:, 1]] - p.V[fi][F[:, 0]], p.V[fi][F[:, 2]] - p.V[fi][F[:, 0]]), axis=1); F = F[ar > 1e-10]
            used, inv = np.unique(F, return_inverse=True); fi = fi[used]; F = inv.reshape(-1, 3)
            p.V, p.e, p.w, p.st, p.F = p.V[fi], p.e[fi], p.w[fi], p.st[fi], F; p.cn = corner_normals(p.V, p.F, p.sharp)
        a = xatlas.Atlas(); P = s.parts()
        for m, pc, p in P: a.add_mesh((p.V * p.boost * m.view.get('boost', 1.)).astype('f4'), p.F.astype('u4'), nrm(vn(p.V, p.F)).astype('f4'))
        co = xatlas.ChartOptions(); co.max_cost = 6.; co.normal_deviation_weight = 1.2; po = xatlas.PackOptions(); po.padding = 3; po.resolution = s.T; po.bruteForce = False; a.generate(co, po)
        assert a.atlas_count == 1, ('atlases', a.atlas_count); print('atlas', a.width, a.height, 'fill', np.round(a.utilization, 2) if hasattr(a, 'utilization') else '?')
        for i, (m, pc, p) in enumerate(P):
            vm, f, uv = a[i]; p.uf = f.astype(int); p.uvc = np.asarray(uv)[p.uf]
    def lows(s, R=2048):
        """ตัวเบา = ยุบขอบจากผิวละเอียดเอง (จุดเดิมคง uv เดิม) → สามเหลี่ยมไม่มีทางคร่อมสองชิ้นคลี่
        ชิ้นที่ lo=None ถูกตัดทิ้ง · จำนวนหน้าเป้าหมาย = ผลรวมหน้าของ lo ในโมเดล (ไม่เกินงบ)"""
        import heapq
        from scipy import ndimage as nd
        P = s.parts(); CH, o = [], 0
        for _, _, p in P: ch = charts(p.uf, p.uf.max() + 1); CH.append(np.unique(ch, return_inverse=True)[1].ravel() + o); o = int(CH[-1].max()) + 1
        ID, _ = raster(np.concatenate([p.uvc for _, _, p in P]), R); chm = np.where(ID >= 0, np.concatenate(CH)[np.maximum(ID, 0)], -1)
        dd, ix = nd.distance_transform_edt(ID < 0, return_indices=True); chm = np.where(dd <= 3.5, chm[ix[0], ix[1]], -1)
        SB = np.array([(a, b, 6 - a - b) for a in range(7) for b in range(7 - a)]) / 6. * .92 + .08 / 3
        def cross(a, b, c): return np.array(((b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]), (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]), (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])))
        def area2(t): return (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[2][0] - t[0][0]) * (t[1][1] - t[0][1])
        total = 0
        for md in s.models:
            Ws, heap = [], []; want = sum(len(p.lo[1]) for m, _, p in P if m is md and p.lo is not None); scale = max(1., min(md.budget[1], 260) / max(want, 1))
            for i, (m, pc, p) in enumerate(P):
                if m is not md: continue
                p.L = None
                if p.lo is None: continue
                V = p.V; F = p.F.tolist(); W = dict(p=p, V=V, F=F, ch=CH[i], uv=[[tuple(x) for x in t] for t in np.round(p.uvc, 6).tolist()], alive=[True] * len(F), vf=[set() for _ in V], Q=[np.zeros((4, 4)) for _ in V], ver=[0] * len(V))
                edge = {}
                for k, f in enumerate(F):
                    n = cross(V[f[0]], V[f[1]], V[f[2]]); ln = np.linalg.norm(n); n = n / max(ln, 1e-12); pl = np.r_[n, -n @ V[f[0]]]
                    for c, v in enumerate(f): W['vf'][v].add(k); W['Q'][v] += np.outer(pl, pl) * ln / 2; edge.setdefault(frozenset((v, f[(c + 1) % 3])), []).append((k, n))
                for E, l in edge.items():      # ขอบรอยคลี่/สันคม: กันไม่ให้เส้นเบี้ยว
                    a, b = tuple(E)
                    if len(l) != 2: continue
                    (k1, n1), (k2, n2) = l; seam = W['uv'][k1][F[k1].index(a)] != W['uv'][k2][F[k2].index(a)]
                    if not seam and n1 @ n2 > .75: continue
                    d = V[b] - V[a]; L2 = d @ d
                    for n in (n1, n2):
                        q = np.cross(n, d); q = q / max(np.linalg.norm(q), 1e-12); pl = np.r_[q, -q @ V[a]]; K = np.outer(pl, pl) * L2; W['Q'][a] += K; W['Q'][b] += K
                W['n'] = len(F); W['goal'] = int(len(p.lo[1]) * scale); Ws.append(W)      # แต่ละชิ้นยุบลงถึงจำนวนหน้าของ lo ของตัวเอง
            def push(j, u, v):
                W = Ws[j]; h = np.r_[W['V'][v], 1.]; d = W['V'][v] - W['V'][u]
                heapq.heappush(heap, (float(h @ (W['Q'][u] + W['Q'][v]) @ h) + 1e-6 * float(d @ d), j, u, v, W['ver'][u], W['ver'][v]))
            def around(W, v): return {x for k in W['vf'][v] for x in W['F'][k]} - {v}
            for _round in range(8):      # ถ้ายังเกินงบ (บางชิ้นติดขอบรอยคลี่) ให้ชิ้นอื่นยุบเพิ่ม
                if _round:
                    if sum(W['n'] for W in Ws) <= md.budget[1]: break
                    for W in Ws:
                        if not getattr(W['p'], 'keep', False): W['goal'] = max(4, int(min(W['goal'], W['n']) * .86))      # Part.keep (ทางเลือก) = ไม่ยุบเพิ่ม
                for j, W in enumerate(Ws):
                    for u in range(len(W['V'])):
                        for v in around(W, u): push(j, u, v)
                while heap:
                    _, j, u, v, a, b = heapq.heappop(heap); W = Ws[j]
                    if W['ver'][u] != a or W['ver'][v] != b or not W['vf'][u] or W['n'] <= W['goal']: continue
                    F, V, UV = W['F'], W['V'], W['uv']; shared = W['vf'][u] & W['vf'][v]
                    if len(shared) != 2 or len(around(W, u) & around(W, v)) != 2: continue
                    wmap, ok = {}, True      # uv ของ u (แต่ละฝั่งรอยคลี่) → uv ของ v ฝั่งเดียวกัน
                    for k in shared:
                        wu = UV[k][F[k].index(u)]; wv = UV[k][F[k].index(v)]; ok &= wmap.setdefault(wu, wv) == wv
                    new = []
                    for k in W['vf'][u] - shared:
                        f = F[k]; c = f.index(u); wu = UV[k][c]
                        if not ok or wu not in wmap: ok = False; break
                        g = f.copy(); g[c] = v; t = list(UV[k]); t[c] = wmap[wu]; n0 = cross(V[f[0]], V[f[1]], V[f[2]]); n1 = cross(V[g[0]], V[g[1]], V[g[2]]); l1 = np.linalg.norm(n1)
                        if l1 < 1e-9 or n0 @ n1 < .25 * np.linalg.norm(n0) * l1: ok = False; break
                        A0, A1 = area2(UV[k]), area2(t)
                        if abs(A0) > 1e-9 and A0 * A1 <= 0: ok = False; break
                        px = np.clip((SB @ np.array(t) * R).astype(int), 0, R - 1)
                        if (chm[px[:, 1], px[:, 0]] != W['ch'][k]).mean() > .03: ok = False; break      # ห้ามข้ามชิ้นคลี่
                        new.append((k, g, t))
                    if not ok: continue
                    for k in shared:
                        W['alive'][k] = False
                        for x in F[k]: W['vf'][x].discard(k)
                    for k, g, t in new: F[k] = g; UV[k] = t; W['vf'][v].add(k)
                    W['vf'][u] = set(); W['Q'][v] = W['Q'][v] + W['Q'][u]; W['n'] -= 2
                    ring = around(W, v); W['ver'][u] += 1; W['ver'][v] += 1
                    for x in ring: W['ver'][x] += 1
                    for x in ring | {v}:
                        for y in around(W, x): push(j, x, y); push(j, y, x)
            for W in Ws:
                p = W['p']; keep = [k for k, al in enumerate(W['alive']) if al]; F = np.array([W['F'][k] for k in keep]); U = np.array([W['uv'][k] for k in keep]); used, inv = np.unique(F, return_inverse=True); lv = W['V'][used]; lf = inv.reshape(-1, 3)
                hn = [[] for _ in W['V']]
                for f, n in zip(p.F, p.cn):
                    for c in range(3): hn[f[c]].append(n[c])
                ch = charts(lf, len(lv)); flat_ = [k for k in np.unique(ch) if volume(lv - lv[lf[ch == k][0, 0]], lf[ch == k]) <= 1e-12]      # เปลือกจิ๋วที่ยุบจนแบน: ตัดทิ้ง
                if flat_:
                    good = ~np.isin(ch, flat_); F, U = F[good], U[good]; used, inv = np.unique(F, return_inverse=True); lv = W['V'][used]; lf = inv.reshape(-1, 3)
                fn = nrm(np.cross(lv[lf[:, 1]] - lv[lf[:, 0]], lv[lf[:, 2]] - lv[lf[:, 0]])); N = np.zeros((len(lf), 3, 3))      # แนวผิวยืมจากผิวละเอียด
                for i, f in enumerate(F):
                    for c in range(3):
                        q = np.array(hn[f[c]]); d = q @ fn[i]; b = int(d.argmax()); N[i, c] = q[b] if d[b] > .5 else fn[i]
                p.L = (lv, lf, U, N); total += len(lf)
        print('low tris', total)
    def bake(s, rays=20, step=4):
        from scipy import ndimage as nd
        t0 = time.time(); s.unwrap(); T = s.T; P = s.parts(); print('unwrap', round(time.time() - t0))
        UV = np.concatenate([p.uvc for _, _, p in P]); PI = np.concatenate([np.full(len(p.F), i) for i, (_, _, p) in enumerate(P)]); FI = np.concatenate([np.arange(len(p.F)) for _, _, p in P])
        flat = UV.reshape(-1, 2); ID, bc = raster(UV, T); m = ID >= 0; fid = ID[m]; b = np.clip(bc[m], 0, 1).astype(np.float32); b /= b.sum(1, keepdims=True); n = len(fid); pid = PI[fid]; print('raster', n, round(time.time() - t0))
        Pt = np.zeros((n, 3), np.float32); Nt = Pt.copy(); e = np.zeros(n, np.float32); w = e.copy(); st = np.zeros((n, 2), np.float32)
        order = np.argsort(pid, kind='stable'); bounds = np.searchsorted(pid[order], np.arange(len(P) + 1))
        for i, (md, pc, p) in enumerate(P):
            z = order[bounds[i]:bounds[i + 1]]
            if not len(z): continue
            f = FI[fid[z]]; bb = b[z]; V = p.F[f]; Pt[z] = (p.V[V] * bb[..., None]).sum(1); Nt[z] = (p.cn[f] * bb[..., None]).sum(1); e[z] = (p.e[V] * bb).sum(1); w[z] = (p.w[V] * bb).sum(1); st[z] = (p.st[V] * bb[..., None]).sum(1)
        Nt = nrm(Nt)
        # AO ต่อจุดภาพแบบห่างๆ แล้วเกลี่ย · บังกันเฉพาะในชิ้นเดียวกัน
        ys, xs = np.nonzero(m); samp = (ys % step == 0) & (xs % step == 0); aoS = np.ones(n, np.float32); pcs = [(md, pc) for md in s.models for pc in md.pieces]; pco = np.array([pcs.index((md, pc)) for md, pc, p in P])[pid]
        for k, (md, pc) in enumerate(pcs):
            VV, FF, o = [], [], 0
            for p in pc.parts: VV.append(p.V); FF.append(p.F + o); o += len(p.V)
            VV, FF = np.concatenate(VV), np.concatenate(FF); z = np.nonzero(samp & (pco == k))[0]
            if not len(z): continue
            size = np.linalg.norm(np.ptp(VV, axis=0)); V2 = np.concatenate([VV, Pt[z]]); N2 = np.concatenate([nrm(vn(VV, FF)), Nt[z]]); aoS[z] = _ao(V2, FF, N2, np.arange(len(VV), len(V2)), rays, size * .2)
        full = lambda a, d=0: (lambda q: (q.__setitem__(m, a), q)[1])(np.full((T, T) + a.shape[1:], d, np.float32))
        SM = np.zeros((T, T), bool); SM[ys[samp], xs[samp]] = True; _, ix = nd.distance_transform_edt(~SM, return_indices=True); Aim = full(aoS)[ix[0], ix[1]]
        bl = lambda a, q: nd.gaussian_filter(np.where(m, a, 0), q) / np.maximum(nd.gaussian_filter(m.astype(np.float32), q), 1e-3)
        aoT = bl(Aim, 4.)[m]; print('ao', round(time.time() - t0))
        col = np.zeros((n, 3), np.float32); H = np.zeros(n, np.float32); G = H.copy(); Ro = H.copy(); Mt = H.copy()
        for i, (md, pc, p) in enumerate(P):
            z = order[bounds[i]:bounds[i + 1]]
            if not len(z): continue
            D = dict(P=Pt[z].astype(float), N=Nt[z].astype(float), e=e[z].astype(float), w=w[z].astype(float), st=st[z].astype(float), L=Pt[z] - pc.origin, model=md, piece=pc)
            o = Surf(D); MATS[p.cls](o)
            if p.cls != 'hot': x = D['e']; o.put(ss(.04, .55, x), c=heat(x), g=np.clip(x * 1.15, 0, 1), r=.45, m=1 - x)
            if p.deco: p.deco(o)
            col[z] = o.c; H[z] = o.h; G[z] = o.g; Ro[z] = o.r; Mt[z] = o.m
        print('paint', round(time.time() - t0))
        Hi, Pi = full(H), full(Pt); Ri = np.full((T, T), -1); Ri[m] = pid
        def dif(ax):
            a, bb = np.roll(Hi, -1, ax), np.roll(Hi, 1, ax); pa, pb = np.roll(Pi, -1, ax), np.roll(Pi, 1, ax); ga = (np.roll(Ri, -1, ax) == Ri) & m; gb = (np.roll(Ri, 1, ax) == Ri) & m; da, db = np.linalg.norm(pa - Pi, axis=2), np.linalg.norm(pb - Pi, axis=2); md = np.median(da[ga]); ga &= da < md * 8; gb &= db < md * 8; sa = np.where(ga, (a - Hi) / np.maximum(da, 1e-7), 0); sb = np.where(gb, (Hi - bb) / np.maximum(db, 1e-7), 0); return np.where(ga & gb, (sa + sb) / 2, sa + sb)
        sx, sy = np.clip(dif(1), -1.6, 1.6), np.clip(dif(0), -1.6, 1.6); sx = bl(sx, .8); sy = bl(sy, .8); nm = nrm(np.stack([-sx, -sy, np.ones_like(sx)], 2))
        hb = bl(Hi, 4); cv = Hi - hb; cav = np.clip(cv / (np.abs(cv)[m].std() * 2.5 + 1e-9), -1, 1)[m]
        fac = (.35 + .65 * np.clip(aoT, 0, 1) ** 1.2) * (1 + .18 * cav); lit = np.clip(G * 1.5, 0, 1); col = col * (fac + (1 - fac) * lit)[:, None]
        ix = nd.distance_transform_edt(~m, return_distances=False, return_indices=True); g8 = lambda a: np.clip(a[ix[0], ix[1]] * 255 + .5, 0, 255).astype(np.uint8)
        nmf = nm.copy(); nmf[~m] = (0, 0, 1)
        s.tex = dict(color=g8(full(srgb(col).astype(np.float32))), normal=g8(nmf * .5 + .5), glow=g8(full(G)), rough=g8(full(Ro)), metal=g8(full(Mt)))
        for k, a in s.tex.items():      # ตัดบิตท้ายให้ไฟล์เล็ก
            a = nd.gaussian_filter(a.astype(np.float32), dict(color=.75, normal=.6, rough=2.4, glow=.8, metal=1.1)[k], axes=(0, 1)) + .5; q = dict(normal=5, color=7, rough=24, glow=8, metal=32)[k]; s.tex[k] = np.clip((a.astype(int) + q // 2) // q * q, 0, 255).astype(np.uint8)
        s.lows(); print('baked', round(time.time() - t0))
    def material(s, IM, clay=False):
        M = bpy.data.materials.new('clay' if clay else s.el); M.use_nodes = True; t = M.node_tree; L = t.links.new; P = t.nodes['Principled BSDF']
        if clay: P.inputs['Base Color'].default_value = (.32, .30, .29, 1); P.inputs['Roughness'].default_value = .42; P.inputs['Metallic'].default_value = .3; return M
        X = {}
        for j, q in enumerate(IM): x = X[q] = t.nodes.new('ShaderNodeTexImage'); x.image = IM[q]; x.location = (-700, 500 - 290 * j)
        L(X['color'].outputs[0], P.inputs['Base Color']); nn = t.nodes.new('ShaderNodeNormalMap'); L(X['normal'].outputs[0], nn.inputs['Color']); L(nn.outputs[0], P.inputs['Normal']); L(X['rough'].outputs[0], P.inputs['Roughness']); L(X['metal'].outputs[0], P.inputs['Metallic'])
        mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (0, 0, 0, 1); L(X['color'].outputs[0], mx.inputs[7]); L(X['glow'].outputs[0], mx.inputs[0]); L(mx.outputs[2], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = 2.2
        return M
    def save(s, path, clay=False):
        reset(); sc = bpy.context.scene; IM = {}
        if not clay:
            for k, a in s.tex.items():
                i = bpy.data.images.new(f'{s.el}_{k}', s.T, s.T, alpha=False); i.colorspace_settings.name = 'sRGB' if k == 'color' else 'Non-Color'; a = a if a.ndim == 3 else np.repeat(a[..., None], 3, 2); i.pixels.foreach_set(np.concatenate([a / 255, np.ones((*a.shape[:2], 1))], 2).astype(np.float32).ravel()); i.update(); i.pack(); i.use_fake_user = True; IM[k] = i
        mat = s.material(IM, clay); extra = {}
        def mat_of(pc):      # ทางเลือก: pc.mat = ชื่อวัสดุแยก (thin_* = โปร่ง ใช้ภาพชุดเดียวกัน)
            n = getattr(pc, 'mat', None)
            if not n: return mat
            if n not in extra:
                m2 = extra[n] = mat.copy(); m2.name = n
                if n.startswith('thin_'): m2.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = getattr(pc, 'alpha', .8); m2.surface_render_method = 'BLENDED'
            return extra[n]
        for md in s.models:
            for pc in md.pieces:
                for lod in ('h', 'l'):
                    V, F, U, N = [], [], [], []; o = 0
                    for p in pc.parts:
                        if clay:
                            if lod == 'l': continue
                            fi, f = clean(p.V, p.F); v = p.V[fi]; u = np.zeros((len(f), 3, 2)); nn = corner_normals(v, f, p.sharp)
                        elif lod == 'h': v, f, u, nn = p.V, p.F, p.uvc, p.cn
                        elif p.L is None: continue
                        else: v, f, u, nn = p.L
                        V.append(v - pc.origin); F.append(f + o); U.append(u.reshape(-1, 2)); N.append(nn.reshape(-1, 3)); o += len(v)
                    if not V: continue
                    V, F, U, N = [np.concatenate(q) for q in (V, F, U, N)]; name = f'{pc.name}_{lod}'; me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv', U.astype('f4').ravel()); me.shade_smooth(); me.normals_split_custom_set(N.tolist()); me.materials.append(mat_of(pc))
                    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.location = pc.origin; ob['model'] = md.name
        bpy.context.view_layer.update()      # ให้ matrix_world ของตัวเบาถูกก่อนซ่อน
        for ob in sc.objects:
            if ob.name.endswith('_l'): ob.hide_viewport = ob.hide_render = True
        sc.render.fps = 30; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path), compress=True); print('saved', path, os.path.getsize(path) // 1024, 'KB')

# ================= ตรวจ =================
def _coplanar(V, F):      # คู่หน้าระนาบเดียวกันที่ซ้อนทับกันจริง
    T = BVHTree.FromPolygons(V.tolist(), F.tolist()); tri = V[F]; n = nrm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])); bad = 0
    for i, j in T.overlap(T):
        if i >= j or abs(n[i] @ n[j]) < .9995 or np.abs((tri[j] - tri[i][0]) @ n[i]).max() > 2e-4: continue
        x = nrm(tri[i][1] - tri[i][0]); y = np.cross(n[i], x); a = np.c_[tri[i] @ x, tri[i] @ y]; b = np.c_[tri[j] @ x, tri[j] @ y]; a = a.mean(0) + (a - a.mean(0)) * .97; b = b.mean(0) + (b - b.mean(0)) * .97; sep = False
        for t in (a, b):
            for k in range(3):
                e = t[(k + 1) % 3] - t[k]; ax = A(-e[1], e[0]); pa, pb = a @ ax, b @ ax
                if pa.max() <= pb.min() + 1e-7 or pb.max() <= pa.min() + 1e-7: sep = True
        bad += not sep
    return bad
def mesh_bytes(me):      # ขนาดเมื่อส่งเข้าเกม: แยกจุดตาม (uv, แนว) → ตัวเลขย่อ → zlib
    import zlib
    nl = len(me.loops); vi = np.zeros(nl, np.int32); me.loops.foreach_get('vertex_index', vi); uv = np.zeros(nl * 2); me.uv_layers[0].data.foreach_get('uv', uv); nn = np.zeros(nl * 3); me.corner_normals.foreach_get('vector', nn); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    P = np.round((co - co.min(0)) / max(np.ptp(co, axis=0).max(), 1e-9) * 16383).astype(np.int32)[vi]; key = np.c_[P, np.round(uv.reshape(-1, 2) * 8191), np.round(nn.reshape(-1, 3) * 127)].astype(np.int16); u, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel()
    _, first = np.unique(inv, return_index=True); order = np.argsort(first); rank = np.argsort(order); idx = rank[inv]; u = u[order]
    return len(zlib.compress(np.diff(u, axis=0, prepend=0).astype(np.int16).T.tobytes(), 9)) + len(zlib.compress(np.diff(idx, prepend=0).astype(np.int16).tobytes(), 9))
def check(path, budgets, webp=True):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path)); ok = True; O = [o for o in bpy.data.objects if o.type == 'MESH']; uvmask = {}; meshB = dict(h=0, l=0)
    print(f"{'model':14}{'tris h/l':>13}{'size m':>18}  open cop bad")
    for name, bud in budgets.items():
        res = {}
        for lod in 'hl':
            obs = [o for o in O if o.get('model') == name and o.name.endswith('_' + lod)]; tris = opn = cop = inv = 0; pts = []
            for o in obs:
                me = o.data; V = np.array([v.co[:] for v in me.vertices]); F = np.array([p.vertices[:] for p in me.polygons]); tris += len(F); pts.append(V + np.array(o.location)); meshB[lod] += mesh_bytes(me)
                E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1); _, c = np.unique(E, axis=0, return_counts=True); opn += int((c != 2).sum()); opn += len(V) - len(np.unique(F))
                ch = charts(F, len(V))
                for k in np.unique(ch): inv += volume(V - V[F[ch == k][0, 0]], F[ch == k]) <= 0
                cop += _coplanar(V, F)
                if lod == 'h':
                    u = np.zeros(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', u); ID, _ = raster_exact(u.reshape(-1, 3, 2), 1024); uvmask[o.name] = ID
            P = np.concatenate(pts) if pts else np.zeros((1, 3)); res[lod] = (tris, np.ptp(P, axis=0), opn, cop, inv, P.min(0), P.max(0))
        h, l = res['h'], res['l']; good = h[0] <= bud[0] and l[0] <= bud[1] and h[2] == l[2] == 0 and h[3] == 0 and h[4] == l[4] == 0 and l[0] > 0; ok &= good
        print(f"{name:14}{h[0]:>6}/{l[0]:<6}{'x'.join(f'{v:.2f}' for v in h[1]):>18}  {h[2]+l[2]:>4} {h[3]:>3} {h[4]+l[4]:>3}  y {h[5][1]:+.2f}..{h[6][1]:+.2f} z {h[5][2]:+.2f}..{h[6][2]:+.2f} {'ok' if good else 'FAIL'}")
    cnt = sum(uvmask.values()) if uvmask else 0; ov = int((cnt > 1).sum()); used = int((cnt > 0).sum()); ok &= ov < used * .001
    print('uv overlap between pieces (texels@1024):', ov, 'of', used, '· bones 0 · objects', len(O))
    if webp:
        from PIL import Image
        tot = meshB['h']; half = meshB['l']
        for im in bpy.data.images:
            if not im.packed_file: continue
            w, h = im.size; a = np.zeros(w * h * 4, np.float32); im.pixels.foreach_get(a); a = (a.reshape(h, w, 4)[::-1, :, :3] * 255 + .5).astype(np.uint8); pim = Image.fromarray(a)
            if im.name.split('_')[-1] in ('glow', 'rough', 'metal'): pim = pim.convert('L')
            for sz in (w, w // 2):
                bf = io.BytesIO(); pim.resize((sz, sz), Image.LANCZOS).save(bf, 'WEBP', quality=80); n = len(bf.getvalue()); tot, half = (tot + n, half) if sz == w else (tot, half + n)
                if sz == w: print(f'  {im.name:14} {w}x{h} webp {n/1e6:.2f} MB')
                else: print(f'     @{sz} {n/1e3:.0f} KB')
        print(f"meshes (quantized+zlib) h {meshB['h']/1e6:.2f} l {meshB['l']/1e6:.2f} MB · PC (2048 + h) {tot/1e6:.2f} MB · half (1024 + l) {half/1e6:.3f} MB"); ok &= tot <= 1.6e6 and half <= .5e6
    print('CHECK', 'GREEN' if ok else 'NOT GREEN'); return ok
def raster_exact(uv, n):      # เฉพาะจุดกลางภาพที่อยู่ในหน้าจริง
    M = np.zeros((n, n), np.int16); U = uv * n
    for a, b, c in U:
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, n), min(y1, n)
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if x1 <= x0 or y1 <= y0 or abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); l1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; l2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d
        M[y0:y1, x0:x1] |= ((l1 > .02) & (l2 > .02) & (l1 + l2 < .98)).astype(np.int16)
    return M, None

# ================= แผ่นภาพ =================
def stage(samples=12):
    S = bpy.context.scene; w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']
    tc = t.nodes.new('ShaderNodeTexCoord'); sep = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Generated'], sep.inputs[0]); mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value, mr.inputs[2].default_value = -1, 1; t.links.new(sep.outputs['Z'], mr.inputs[0])
    rp = t.nodes.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements; e[0].position, e[0].color = .2, (.03, .03, .035, 1); e[1].position, e[1].color = .95, (.9, .92, .95, 1); e2 = rp.color_ramp.elements.new(.55); e2.color = (.16, .17, .2, 1); t.links.new(mr.outputs[0], rp.inputs[0]); t.links.new(rp.outputs[0], bg.inputs[0])
    for d, en in (((.5, .6, .65), 3.2), ((-.8, .35, .2), 1.1), ((-.25, -.85, .45), 3.5)):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = en; l.angle = .2; o = bpy.data.objects.new('s', l); o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); S.collection.objects.link(o)
    S.render.engine = 'CYCLES'; S.cycles.samples = samples; S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.view_settings.view_transform = 'Standard'; S.render.film_transparent = True
    c = bpy.data.cameras.new('c'); c.lens = 85; c.sensor_fit = 'AUTO'; co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co; return co
def shoot(co, obs, az, el, W, Hh, zoom=1., target=None):
    """กล้องมองชุดวัตถุ obs จากมุม az (องศา จาก +X ทวนเข็ม) el แล้วจัดให้พอดีกรอบ"""
    from PIL import Image
    S = bpy.context.scene
    for o in S.objects:
        if o.type == 'MESH': o.hide_render = o not in obs; o.hide_viewport = False
    P = np.concatenate([np.array([v.co[:] for v in o.data.vertices]) + np.array(o.location) for o in obs]); a, e = math.radians(az), math.radians(el); d = A(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))
    q = Vector(-d).to_track_quat('-Z', 'Y'); R = np.array(q.to_matrix()); L = P @ R; c = (L.min(0) + L.max(0)) / 2; cen = R @ c if target is None else A(*target)
    tanx = 18 / 85 * (1 if W >= Hh else W / Hh); tany = 18 / 85 * (1 if Hh >= W else Hh / W); Lc = (P - cen) @ R
    dist = max((np.abs(Lc[:, 0]) / tanx + Lc[:, 2]).max(), (np.abs(Lc[:, 1]) / tany + Lc[:, 2]).max()) * 1.06 / zoom
    co.location = Vector(cen + d * dist); co.rotation_euler = q.to_euler(); S.render.resolution_x, S.render.resolution_y = W, Hh
    f = tempfile.mktemp(suffix='.png'); S.render.filepath = f; bpy.ops.render.render(write_still=True); im = Image.open(f).convert('RGBA'); bg = Image.new('RGBA', im.size, (24, 24, 30, 255)); bg.alpha_composite(im); os.remove(f); return bg.convert('RGB')
def objs(model, lod='h'): return [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.get('model') == model and o.name.endswith('_' + lod)]
def sheet(path, views, out, W=400, samples=10, only=None):
    """views = {model: (az, el, az_side, el_side)} → แถวละ 2 โมเดล: ภาพ 3/4 + ด้านข้าง + 60px"""
    from PIL import Image, ImageDraw
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path)); co = stage(samples); names = [n for n in views if only is None or n in only]; Hh = W * 3 // 4; cw = W * 2 + 80; cols = 2 if len(names) > 1 else 1
    R = Image.new('RGB', (cw * cols, Hh * math.ceil(len(names) / cols)), (24, 24, 30)); D = ImageDraw.Draw(R)
    for i, n in enumerate(names):
        v = views[n]; x, y = i % cols * cw, i // cols * Hh; a = shoot(co, objs(n), v[0], v[1], W, Hh); b = shoot(co, objs(n), v[2], v[3], W, Hh)
        R.paste(a, (x, y)); R.paste(b, (x + W, y)); R.paste(a.resize((80, 60), Image.LANCZOS), (x + 2 * W, y + Hh // 2 - 30)); D.text((x + 6, y + 4), n, fill=(230, 230, 230))
    R.save(out)
