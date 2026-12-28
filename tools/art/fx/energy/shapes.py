# ของแข็งประจำธาตุพลังงาน (แสงดาว) 7 ชิ้น: ทองแสงดาว + อีนาเมลน้ำเงินเที่ยงคืน + ผลึกดาว · ลายตระกูล = ดาวสี่แฉก + วงโคจร + เส้นกลุ่มดาวของเราเอง
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from fxkit import *
import fxkit
from fxkit import _loft, inset, ccw
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
def lin(*c): c = A(*c); return ((c + .055) / 1.055) ** 2.4
# ---- เครื่องมือรูปทรง (ยกจากชุดสายฟ้า) ----
def wrap(a): return (a + math.pi) % TAU - math.pi
def tile(c, n): return np.broadcast_to(c, (n, 3))
def crisp(d, w): return ss(w * 1.25, w * .75, np.abs(d))      # เส้นคมกว้าง ±w
def facing(n, up=(0, 0, 1)):      # กรอบ: z ท้องถิ่น = n
    z = nrm(A(*n)); y = A(*up); y = y - z * (y @ z); y = y if np.linalg.norm(y) > 1e-6 else np.cross(z, X); y = nrm(y); return np.stack([np.cross(y, z), y, z], 1)
def rev(prof, seg, cls, axis=Y, c=(0, 0, 0), lo=8, w=None, up=(0, 0, 1), **kw):
    if w is None: w = [1 if 0 < i < len(prof) - 1 else 0 for i in range(len(prof))]
    kw.setdefault('sharp', 40); return revolve(prof, seg, cls, (facing(axis, up), A(*c)), lo=lo, w=w, **kw)
def torus(c, axis, R, hr, hz, cls, seg=24, lo=10, up=(0, 0, 1), full=False, **kw):      # วงแหวนหน้าตัดลบมุม
    b = min(hr, hz) * .45; p = [(R - hr, -hz + b), (R - hr + b, -hz), (R + hr - b, -hz), (R + hr, -hz + b), (R + hr, hz - b), (R + hr - b, hz), (R - hr + b, hz), (R - hr, hz - b), (R - hr, -hz + b)]
    if not full: p = [(R - hr, -hz * .55), (R, -hz), (R + hr, -hz * .55), (R + hr, hz * .55), (R, hz), (R - hr, hz * .55), (R - hr, -hz * .55)]
    q = rev(p, seg, cls, axis, c, lo=0, up=up, w=[.7] * len(p), **kw)
    if lo:
        l = rev([(R - hr, 0), (R, -hz), (R + hr, 0), (R, hz), (R - hr, 0)], lo, cls, axis, c, lo=0, up=up); q.lo = (l.V, l.F)
    return q
def plate(pts, inner, h, cls, fr, e_out=0., e_in=0., rim=.18, lo=True, **kw):
    """แผ่นสันนูน: เส้นขอบ + เส้นในที่กำหนดเอง (คู่กันจุดต่อจุด) → หน้าตัดเพชรลบมุม"""
    P = np.asarray(pts, float); I = np.asarray(inner, float)
    if ((P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum() < 0): P, I = P[::-1], I[::-1]
    R, o = fr; n = len(P)
    def ring(Q, z): return np.c_[Q, np.full(n, z)]
    ed = h * rim; rings = [ring(I, -h), ring(P, -ed), ring(P, ed), ring(I, h)]; st = np.concatenate([r[:, :2] for r in rings])
    p = loft(rings, cls, e=[np.full(n, e_in), np.full(n, e_out), np.full(n, e_out), np.full(n, e_in)], w=[np.zeros(n), np.ones(n), np.ones(n), np.zeros(n)], st=st, lo=None, sharp=30, **kw)
    if lo:
        lv, lf = _loft([ring(I, -h), ring(P, 0), ring(I, h)], True); p.lo = (lv, outward(lv, lf))
    return p.xf(R, o)
def plane(o, u, v):      # กรอบแผ่น: แกน x = u, y = v
    u = nrm(A(*u)); v = A(*v); v = nrm(v - u * (u @ v)); return np.stack([u, v, np.cross(u, v)], 1), A(*o)
def taper(C, keys, cls, seg=6, flat=1., up=Z, lo=(3, None), **kw):
    n = len(C) - 1; r = interp(np.linspace(0, 1, n + 1), keys); kw.setdefault('sharp', 40); return tube(C, r, cls, seg, flat, up, lo=lo, **kw)
def bar(C, w, h, cls, up=Z, ch=.3, lo=2, wear=1., **kw):
    """คานหน้าตัดสี่เหลี่ยมลบมุมตามเส้น C · w = ครึ่งกว้าง (ข้าง) h = ครึ่งสูง (ตาม up) ต่อจุดได้ · 0 = ปลายแหลม"""
    C = np.asarray(C, float); n = len(C); w = np.broadcast_to(w, (n,)); h = np.broadcast_to(h, (n,)); T = nrm(np.gradient(C, axis=0)); u = A(*up); rings = []
    for c, t, a, b in zip(C, T, w, h):
        uu = nrm(u - t * (u @ t)); x = np.cross(uu, t)
        if a <= 1e-6 or b <= 1e-6: rings.append(c[None]); continue
        k = ch * min(a, b); q = [(a, -b + k), (a, b - k), (a - k, b), (-a + k, b), (-a, b - k), (-a, -b + k), (-a + k, -b), (a - k, -b)]
        rings.append(np.array([c + x * i + uu * j for i, j in q]))
    kw.setdefault('sharp', 38)
    return loft(rings, cls, w=[np.full(len(r), wear * .6) for r in rings], lo=(lo, (0, 2, 4, 6)), **kw)
def ball(c, r, cls, sub=2, **kw):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); V = np.array([v.co[:] for v in bm.verts]) + A(*c); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=max(sub - 1, 1), radius=r); lv = np.array([v.co[:] for v in bm.verts]) + A(*c); lf = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    return Part(V, F, cls, st=V[:, :2], lo=(lv, lf), **kw)
def keep(p): p.keep = True; return p      # ตัวเบาห้ามยุบเกินจำนวนหน้า lo
