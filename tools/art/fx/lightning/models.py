# ของแข็งประจำธาตุสายฟ้า 7 ชิ้น: ทองขัดมัน + เหล็กพายุดำ + ผลึกม่วง · ลายตระกูล = สายฟ้าซิกแซกป่องกลาง + ลายหมุนสามหยดน้ำ + เมฆม้วน
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from fxkit import *
import fxkit
from fxkit import _loft
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
def lin(*c): c = A(*c); return ((c + .055) / 1.055) ** 2.4
GOLDC, RECESS, EDGEG, STEEL = lin(.95, .62, .18), lin(.45, .22, .06), lin(1., .84, .42), A(.040, .040, .062)
VDEEP, VIOLET, VTIP, WHITE = A(.09, .022, .30), A(.32, .09, .90), A(.62, .42, 1.), A(.88, .80, 1.)
fxkit.HEAT[:] = [(0, A(.05, .008, .18)), (.35, A(.20, .055, .72)), (.65, A(.42, .18, 1.)), (1., A(.80, .66, 1.))]
def wrap(a): return (a + math.pi) % TAU - math.pi
def tile(c, n): return np.broadcast_to(c, (n, 3))
def crisp(d, w): return ss(w * 1.25, w * .75, np.abs(d))      # เส้นคมกว้าง ±w

# ================= วัสดุ =================
def m_gold(o):
    P = o.D['P']; v = fbm(P, 5, 9, 2); o.c[:] = GOLDC * (.90 + .20 * v)[:, None]; o.r[:] = .27 + .06 * v; o.m[:] = 1
    o.put(ss(.55, .25, ns(P, 7, 17)) * .35, c=RECESS * 2.2, r=.36); o.put(o.D['w'] * .9, c=EDGEG, r=.2)
def m_steel(o):
    P = o.D['P']; v = fbm(P, 4, 3, 2); o.c[:] = STEEL * (.85 + .35 * v)[:, None]; o.r[:] = .40; o.m[:] = 1
    o.put(o.D['w'], c=STEEL * 3.4, r=.30)
def m_crystal(o):      # ผลึกม่วง: โคนเข้ม ปลายสว่าง หน้าเหลี่ยมต่างโทน
    P, N = o.D['P'], o.D['N']; t = np.clip(o.D['st'][:, 0], 0, 1)
    tone = hsh(np.round(N[:, 0] * 3.3), np.round(N[:, 1] * 3.3), np.round(N[:, 2] * 3.3), 5)
    k = np.clip(o.D['e'] * .9 + .5 * (tone - .5) + .22 * (fbm(P, 11, 4, 2) - .5) + .35, 0, 1)
    o.c[:] = mix(mix(tile(VDEEP, o.n), VIOLET, ss(.05, .55, k)), VTIP, ss(.6, 1., k)); o.r[:] = .07; o.m[:] = .15; o.g[:] = .03 + .30 * ss(.55, 1., k)
def m_plasma(o):      # แกนพลาสมา: ตาข่ายเส้นเลือดขาว
    P = o.D['P']; q = P + .03 * (ns(P, 14, 4)[:, None] - .5); e, idc = cells(q, 13, 5); v = ns(P, 9, 8)
    o.c[:] = mix(tile(VDEEP, o.n), VIOLET * .8, ss(.3, .75, v)); o.r[:] = .08; o.m[:] = .1; o.g[:] = .10 + .15 * v
    o.put(ss(.22, .02, e) * .55, c=A(.72, .45, 1.), g=.7); o.put(ss(.075, .02, e), c=WHITE, g=1.)
def m_lacquer(o):
    P = o.D['P']; v = fbm(P, 3, 13, 2); o.c[:] = A(.022, .014, .030) * (.8 + .6 * v)[:, None]; o.r[:] = .20; o.m[:] = 0
    o.put(o.D['w'], c=A(.10, .05, .12), r=.25)
def m_skin(o):
    P = o.D['P']; v = fbm(P, 4, 21, 3); o.c[:] = lin(.95, .87, .70) * (.86 + .24 * v)[:, None]; o.r[:] = .62; o.m[:] = 0
def m_rope(o):
    P = o.D['P']; v = fbm(P, 9, 31, 2); o.c[:] = A(.62, .42, .17) * (.78 + .44 * v)[:, None]; o.r[:] = .68; o.m[:] = .1
    st = o.D['st']; o.put(ss(.4, .9, np.sin(st[:, 1] * 190 + st[:, 0] * 60)) * .5, c=A(.25, .14, .05), h=-.004)
def m_stone(o):
    P = o.D['P']; d, tone = dimple(P, .14, 11); v = fbm(P, 6, 5, 2); o.c[:] = A(.075, .072, .095) * (.75 + .45 * tone + .4 * (v - .5))[:, None]; o.h = .01 * (tone - .5) * ss(.95, .55, d); o.r[:] = .55; o.m[:] = .5
    o.put(o.D['w'], c=A(.20, .19, .25), r=.45)
def m_violet_gem(o):
    P = o.D['P']; v = ns(P, 36, 51); o.c[:] = mix(tile(A(.16, .035, .55), o.n), VTIP, ss(.4, .8, v)); o.r[:] = .04; o.g[:] = .12 + .30 * ss(.4, .8, v); o.m[:] = .2
for _k, _f in dict(lgold=m_gold, steel=m_steel, crystal=m_crystal, plasma=m_plasma, lacquer=m_lacquer, skin=m_skin, rope=m_rope, stone=m_stone, vgem=m_violet_gem).items(): fxkit.MATS[_k] = _f

# ================= ลายตระกูล =================
def engrave(o, k): o.put(k, c=RECESS, h=-.0045, r=.42)
def ex(p): p.keep = p.exact = True; return p      # ตัวเบาใช้รูปทรง lo ตรงๆ (build.py ย้าย uv ให้)
def vline(o, k, g=.85): o.put(k, c=A(.40, .15, 1.), g=g * .8, m=0, r=.3)
def inlay_gold(o, k): o.put(k, c=GOLDC, h=.003, r=.28, m=1, g=0)
def zz(s, t, period, amp, w):      # สายฟ้าซิกแซกตามแนว s (หนาตรงกลางแต่ละช่วง)
    u = (s / period) % 1; y = amp * (np.abs(u * 4 - 2) - 1); th = w * (.55 + .75 * np.abs(np.sin(u * TAU)))
    return ss(th * 1.15, th * .8, np.abs(t - y) / math.sqrt(1 + (4 * amp / period) ** 2))
def comma3(u, v, R, grow=0., phase=math.pi / 2):      # ลายหมุนสามหยดน้ำ: คืนระยะมีเครื่องหมาย (ลบ = ข้างใน)
    r = np.hypot(u, v); a = np.arctan2(v, u); d = np.full(len(u), 9.)
    for k in range(3):
        th = phase + k * TAU / 3; hx, hy = .46 * R * math.cos(th), .46 * R * math.sin(th); d = np.minimum(d, np.hypot(u - hx, v - hy) - .27 * R)
        L = 2.5; da = (a - th) % TAU; t = np.clip(da / L, 0, 1); rc = R * (.46 + .48 * np.sin(t * math.pi / 2)); hw = .27 * R * (1 - t) ** 1.25
        d = np.minimum(d, np.where(da < L, np.abs(r - rc) - hw, 9))
    return d - grow
def swirl_paint(o, u, v, R, lw, fill=True):
    d = comma3(u, v, R); ring = np.abs(np.hypot(u, v) - R * 1.1)
    if fill: o.put(ss(lw * .5, -lw * .5, d), c=VIOLET * .7, g=.3, m=0, r=.3)
    o.put(crisp(d, lw), c=WHITE, g=1., m=0)
    for k in range(3):
        th = math.pi / 2 + k * TAU / 3; e = np.hypot(u - .46 * R * math.cos(th), v - .46 * R * math.sin(th)); o.put(ss(.085 * R + lw * .4, .085 * R - lw * .4, e), c=WHITE, g=1., m=0)
    o.put(crisp(ring, lw), c=A(.40, .15, 1.), g=.6, m=0)
def spiral2(R, turns=1.6, n=40, flip=1, a0=0.):
    t = np.linspace(0, 1, n); a = a0 + flip * t * turns * TAU; r = R * (1 - .78 * t); return np.c_[r * np.cos(a), r * np.sin(a)]

# ================= รูปทรง =================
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
def curve(P, n=10): return bez([A(*p) for p in P], n)
def rescale(md, k):      # ย่อ/ขยายทั้งโมเดล (ลายคำนวณในพิกัดเดิม)
    for pc in md.pieces:
        pc.origin = pc.origin * k
        for q in pc.parts: q.deco = scaled(q.deco, k); q.xf(np.eye(3) * k)
    return md
def scaled(f, k):
    if f is None: return None
    def g(o):
        P = o.D['P']; o.D['P'] = P / k; f(o); o.D['P'] = P
    return g
def keep(p): p.keep = True; return p      # ตัวเบาห้ามยุบเกินจำนวนหน้า lo
def taper(C, keys, cls, seg=6, flat=1., up=Z, lo=(3, None), **kw):
    n = len(C) - 1; r = interp(np.linspace(0, 1, n + 1), keys); kw.setdefault('sharp', 40); return tube(C, r, cls, seg, flat, up, lo=lo, **kw)
def mitre(P, c):      # ตัดมุมเส้นหัก: จุดก่อน/หลังมุมระยะ c → ข้อต่อเนียน
    P = [A(*p) for p in P]; out = [P[0]]
    for a, b, d in zip(P[:-2], P[1:-1], P[2:]): out += [b + nrm(a - b) * c, b + nrm(d - b) * c]
    return out + [P[-1]]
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
BOLT_P = [(0, -.20), (.50, -.33), (.42, -.08), (1.0, .10), (.50, .33), (.58, .07), (0, .18)]      # ใบสายฟ้า (u 0..1)
BOLT_I = [(.05, -.08), (.40, -.19), (.33, -.02), (.82, .07), (.54, .20), (.50, .02), (.05, .07)]
def bolt(base, tip, width, h, normal, cls, flip=1, **kw):
    b, t = A(*base), A(*tip); u = t - b; L = np.linalg.norm(u); u = u / L; v = nrm(np.cross(A(*normal), u)) * flip
    S = lambda Q: [(q[0] * L, q[1] * width) for q in Q]
    return plate(S(BOLT_P), S(BOLT_I), h, cls, plane(b, u, v), **kw)
def crystal(base, tip, r, n=6, mid=.62, lo=True, seed=0, e_tip=.75, **kw):
    b, t = A(*base), A(*tip); d = t - b; L = np.linalg.norm(d); R = facing(d, Z if abs(nrm(d)[2]) < .9 else X); rng = np.random.default_rng(seed + 3)
    ang = np.arange(n) / n * TAU + rng.random() * .5; rad = 1 + .22 * (rng.random(n) - .5)
    def ring(z, s): return np.array([b + R @ A(r * s * k * math.cos(a), r * s * k * math.sin(a), L * z) for a, k in zip(ang, rad)])
    rings = [b[None], ring(.14, .78), ring(mid * .55, 1.), ring(mid, .90), t[None]]; zs = [0, .14, mid * .55, mid, 1]; ee = [-.15, 0, .15, .4, e_tip]
    st = np.concatenate([np.full((len(q), 2), z) for q, z in zip(rings, zs)])
    p = loft(rings, 'crystal', e=None, st=st, lo=None, sharp=18, **kw); p.w[:] = 0; p.e = np.concatenate([np.full(len(q), x) for q, x in zip(rings, ee)]) * 1.
    p.cls = 'crystal'
    if lo:
        lv, lf = _loft([b[None], ring(mid * .55, 1.)[::2], t[None]], True); p.lo = (lv, outward(lv, lf))
    def deco(o):      # สันเหลี่ยมสว่าง + เส้นแกนเรือง
        q = o.D['P'] - b; th = np.arctan2(q @ R[:, 1], q @ R[:, 0]); rr = np.hypot(q @ R[:, 0], q @ R[:, 1]); de = np.min([np.abs(wrap(th - a)) * rr for a in ang], axis=0)
        o.put(crisp(de, max(r * .05, .0016)) * .85, c=VTIP, g=.35); o.put(ss(.90, .995, q @ R[:, 2] / L), c=WHITE, g=.55)
    p.deco = deco; p.keep = True
    return p
def ball(c, r, cls, sub=2, **kw):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); V = np.array([v.co[:] for v in bm.verts]) + A(*c); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=max(sub - 1, 1), radius=r); lv = np.array([v.co[:] for v in bm.verts]) + A(*c); lf = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    return Part(V, F, cls, st=V[:, :2], lo=(lv, lf), **kw)
def curl(c, u, v, R, r, cls, turns=1.35, n=18, seg=6, flip=1, a0=0., lo=(3, None)):      # เมฆม้วน
    u, v = nrm(A(*u)), nrm(A(*v)); S = spiral2(R, turns, n, flip, a0); C = A(*c) + S[:, :1] * u + S[:, 1:] * v
    return taper(C, [(0, r * .25), (.2, r), (.75, r * .85), (1, r * .5)], cls, seg, 1., np.cross(u, v), lo=lo)
def moved(f, d):
    if f is None: return None
    def g(o):
        P = o.D['P']; o.D['P'] = P + d; f(o); o.D['P'] = P
    return g
def shift(md, d):      # เลื่อนทั้งโมเดล (ลายยังคำนวณในพิกัดเดิม)
    d = A(*d)
    for pc in md.pieces:
        pc.origin = pc.origin + d
        for q in pc.parts: q.deco = moved(q.deco, -d); q.xf(t=d)
    return md

# ================= 1 วัชระ =================
def vajra():
    md = Model('vajra', (6000, 1500), boost=2.0); m = md.piece()
    def grip(o):
        P = o.D['P']; y = np.abs(P[:, 1]); th = np.arctan2(P[:, 2], P[:, 0]); s = th / TAU * 6
        o.put(crisp(((y - .03) * 1.0 - (np.abs((s % 1) - .5)) * .045) - .012, .0032) * ss(.03, .035, y) * ss(.108, .1, y), c=GOLDC, m=1, r=.3, h=.002)
    m.add(rev([(0, -.135), (.052, -.135), (.052, -.120), (.040, -.105), (.031, -.055), (.038, -.028), (.038, .028), (.031, .055), (.040, .105), (.052, .120), (.052, .135), (0, .135)], 14, 'steel', lo=7, deco=grip))
    for y in (-.108, -.034, .034, .108): m.add(torus((0, y, 0), Y, .040 if abs(y) < .05 else .046, .010, .0085, 'lgold', 12, 6))
    def band(o):
        P = o.D['P']; th = np.arctan2(P[:, 2], P[:, 0]); engrave(o, zz(th * .046, P[:, 1], TAU * .046 / 8, .008, .0032) * ss(.043, .046, np.hypot(P[:, 0], P[:, 2])))
    m.add(torus((0, 0, 0), Y, .040, .012, .021, 'lgold', 16, 8, deco=band, full=True))
    for i in range(4):
        a = TAU * i / 4 + .4; d = A(math.cos(a), 0, math.sin(a)); m.add(gem(d * .0525, d, .0145, .014, 'vgem', 8))
    for s in (1, -1):
        e = []
        def disc(o):
            P = o.D['P']; th = np.arctan2(P[:, 2], P[:, 0]); r = np.hypot(P[:, 0], P[:, 2]); engrave(o, crisp(np.abs(P[:, 1]) - .164 - .006 * np.abs(np.sin(th * 8)), .0026) * ss(.06, .065, r))
        e.append(rev([(0, .130), (.062, .134), (.074, .148), (.074, .166), (.060, .176), (.048, .200), (0, .202)], 16, 'lgold', lo=8, deco=disc))
        for i in range(8):      # กลีบบัว ชั้นนอก (หุ้มโคนง่าม) + ชั้นใน (ย้อนลงด้าม)
            a = TAU * i / 8 + TAU / 16; d = A(math.cos(a), 0, math.sin(a))
            for C, keys, fl in ((curve([d * .056 + Y * .158, d * .122 + Y * .180, d * .108 + Y * .252], 6), [(0, .018), (.45, .034), (.8, .018), (1, 0)], .34),
                                (curve([d * .060 + Y * .150, d * .092 + Y * .128, d * .072 + Y * .092], 4), [(0, .016), (.45, .026), (1, 0)], .36)):
                def vein(o, d=d):
                    q = o.D['P']; x = q @ np.cross(Y, d); engrave(o, crisp(x, .0022) * ss(.075, .085, np.linalg.norm(q[:, [0, 2]], axis=1)))
                sg = 6 if len(C) > 5 else 4; e.append(taper(C, keys, 'lgold', sg, fl, d, lo=(6, (0, 2, 3, 5) if sg == 6 else None), deco=vein))
        for i in range(5):      # ง่ามโค้งหุ้มผลึก
            a = TAU * i / 5 + math.pi / 2; d = A(math.cos(a), 0, math.sin(a))
            C = curve([d * .052 + Y * .186, d * .205 + Y * .205, d * .185 + Y * .425, d * .016 + Y * .478], 12)
            def rib(o, d=d):
                q = o.D['P']; x = q @ np.cross(Y, d); y = np.abs(q[:, 1]); out = ss(.0, .02, o.D['N'] @ d - .5)
                engrave(o, crisp(x - .0075 * np.abs((y / .045) % 1 * 2 - 1) + .0037, .0024) * ss(.22, .24, y) * ss(.44, .42, y) * out)
            e.append(keep(taper(C, [(0, .024), (.25, .029), (.6, .025), (.86, .016), (1, 0)], 'lgold', 8, .72, d, lo=(3, (0, 2, 4, 6)), deco=rib))); ex(e[-1])
            p = C[6]; e.append(taper(curve([p + d * .012, p + d * .070 - Y * .002, p + d * .068 - Y * .075], 5), [(0, .019), (.4, .016), (1, 0)], 'lgold', 4, .6, np.cross(Y, d), lo=(2, None))); ex(e[-1])
        e.append(crystal((0, .192, 0), (0, .500, 0), .072, 6, mid=.55, seed=2))
        for i in range(5):
            a = TAU * i / 5 + math.pi / 2 + TAU / 10; d = A(math.cos(a), 0, math.sin(a)); e.append(crystal(d * .030 + Y * .196, d * .100 + Y * .305, .022, 5, mid=.6, seed=10 + i, lo=False))
        if s < 0:
            for q in e: q.deco = mirrored(q.deco); q.xf(np.diag([1., -1, 1]))
        m.add(e)
    return md
def mirrored(f):
    if f is None: return None
    def g(o):
        P, N = o.D['P'], o.D['N']; o.D['P'], o.D['N'] = P * (1, -1, 1), N * (1, -1, 1); f(o); o.D['P'], o.D['N'] = P, N
    return g

# ================= 2 ประกายสายฟ้า =================
def spark():
    md = Model('spark', (1200, 300), boost=3.6); m = md.piece(); fr = plane((0, 0, 0), Y, Z)
    a = math.atan2(.104, .304); ca, sa = math.cos(a), math.sin(a)
    rot = lambda Q: [(u * ca - v * sa, u * sa + v * ca) for u, v in Q]
    P = rot([(-.152, .052), (.066, .056), (.020, .006), (.152, -.052), (-.066, -.056), (-.020, -.006)])
    I = rot([(-.088, .033), (.030, .035), (-.006, -.004), (.088, -.033), (-.030, -.035), (.006, .004)])
    mid = rot([(-.11, .040), (.032, .032), (-.032, -.032), (.11, -.040)])
    def core(o):
        q = o.D['P']; o.put(crisp(seg_dist(q[:, 1:], P + P[:1]), .0048), c=WHITE, g=.95, m=0); o.put(crisp(seg_dist(q[:, 1:], mid), .0028), c=WHITE, g=1., m=0)
    m.add(plate(P, I, .024, 'crystal', fr, e_out=.25, e_in=-.6, rim=.16, deco=core))
    o8 = lambda a, b: [(-a, 0), (-a * .4, -b * .7), (0, -b), (a * .4, -b * .7), (a, 0), (a * .4, b * .7), (0, b), (-a * .4, b * .7)]
    m.add(plate(rot(o8(.015, .026)), rot(o8(.007, .015)), .031, 'lgold', fr, rim=.55))
    for s in (1, -1): m.add(gem((s * .030, 0, 0), (s, 0, 0), .0085, .009, 'vgem', 8))
    return rescale(md, .95)

# ================= 3 วงแหวนพายุ =================
def stormring():
    md = Model('stormring', (6000, 1500), boost=1.7); m = md.piece()
    def face(o):
        P = o.D['P']; r = np.hypot(P[:, 0], P[:, 1]); th = np.arctan2(P[:, 1], P[:, 0])
        engrave(o, crisp(r - .375, .0035) + crisp(r - .288, .0035))
        engrave(o, zz(th * .33, r - .332, TAU * .33 / 36, .020, .0055) * ss(.07, .05, np.abs(o.D['N'][:, 2]) * -1 + 1))
    m.add(rev([(.262, -.020), (.282, -.042), (.300, -.042), (.308, -.030), (.358, -.030), (.366, -.042), (.388, -.042), (.404, -.022), (.404, .022), (.388, .042), (.366, .042), (.358, .030), (.308, .030), (.300, .042), (.282, .042), (.262, .020), (.262, -.020)],
              36, 'lgold', Z, lo=0, w=[.8] * 17, deco=face, sharp=35))
    q = rev([(.2645, 0), (.290, -.042), (.388, -.042), (.404, 0), (.388, .042), (.290, .042), (.2645, 0)], 20, 'lgold', Z, lo=0); m.parts[-1].lo = (q.V, q.F); ex(m.parts[-1])      # ตัวเบา: วงกลมเรียบ ไม่เบี้ยว
    m.add(torus((0, 0, 0), Z, .258, .012, .015, 'steel', 20, 0))
    for i in range(6):
        a = TAU * i / 6 + TAU / 12; d = A(math.cos(a), math.sin(a), 0); t = np.cross(Z, d); c = d * .345
        m.add(crystal(c - Z * .112, c + Z * .112, .046, 6, mid=.66, seed=i, e_tip=.8))
        for s in (1, -1):
            m.add(torus(c + Z * s * .040, Z, .047, .012, .012, 'lgold', 10, 6))
            for j in range(2):
                b = TAU * j / 2 + a + math.pi / 2; dd = A(math.cos(b), math.sin(b), 0)
                m.add(taper(curve([c + dd * .052 + Z * s * .030, c + dd * .072 + Z * s * .078, c + dd * .022 + Z * s * .098], 3), [(0, .014), (.5, .011), (1, 0)], 'lgold', 4, 1., Z, lo=None))
    for i in range(6):      # เมฆม้วนนูนสองหน้า + ฐานรับหนาม
        a = TAU * i / 6; d = A(math.cos(a), math.sin(a), 0); t = np.cross(Z, d)
        for s in (1, -1):
            for k in (1, -1):
                m.add(curl(d * .330 + t * k * .060 + Z * s * .035, t * k, d, .043, .0105, 'lgold', 1.2, 8, 4, flip=1, a0=-math.pi / 2, lo=(4, None)))
        m.add(rev([(0, -.046), (.042, -.046), (.056, -.030), (.056, .006), (.040, .020), (0, .020)], 8, 'steel', d, d * .415, lo=4, up=Z))
    for i in range(6):
        a = TAU * i / 6; d = A(math.cos(a), math.sin(a), 0); t = np.cross(Z, d); s = md.piece(f'p{i+1}', d * .430)
        def core(o, d=d, t=t):
            q = o.D['P']; u = q @ d - .43; v = q @ t
            x = seg_dist(np.c_[u, v], [(.02, -.004), (.105, -.038), (.102, .016), (.21, .018)]); o.put(crisp(x, .0048) * ss(.3, .6, np.abs(o.D['N'][:, 2])), c=WHITE, g=1., m=0); o.put(ss(.013, .006, x) * ss(.3, .6, np.abs(o.D['N'][:, 2])) * (1 - crisp(x, .0048)), c=VIOLET, g=.55, m=0)
        s.add(bolt(d * .428, d * .690, .235, .028, Z, 'lgold', e_out=0., deco=core))
        s.add(rev([(0, -.004), (.034, -.004), (.046, .012), (.040, .030), (0, .030)], 8, 'lgold', d, d * .436, lo=4, up=Z))
    return rescale(md, .80)

# ================= 4 กรงพลาสมา =================
def plasmacage():
    md = Model('plasmacage', (6000, 1500), boost=2.2); m = md.piece()
    k = md.piece('core'); core = ball((0, 0, 0), .118, 'plasma', 2, sharp=20); core.boost = 1.2; core.lo = (core.V.copy(), core.F.copy()); k.add(keep(core))
    for i, d in enumerate(((.6, .3, .74), (-.72, -.1, .68), (.2, -.93, .3), (-.3, .8, .52), (.85, -.4, -.33), (-.55, -.55, -.62), (.1, .55, -.83), (-.9, .42, -.08))):
        d = nrm(A(*d)); k.add(crystal(d * .085, d * .140, .026, 5, mid=.55, seed=20 + i, lo=False))
    ph = np.linspace(.15, math.pi - .15, 17)
    for i in range(6):
        a = TAU * i / 6 + .26; d = A(math.cos(a), math.sin(a), 0); t = np.cross(Z, d)
        C = np.array([d * math.sin(p) * (.284 + .012 * math.sin(p) ** 6) + Z * math.cos(p) * .290 for p in ph])
        def rib(o, d=d, t=t):
            q = o.D['P']; x = q @ t; r = np.linalg.norm(q, axis=1); z = q[:, 2]; out = ss(.2, .5, np.einsum('ij,j->i', o.D['N'], d) + .3 * np.abs(o.D['N'][:, 2]))
            vline(o, crisp(x, .0032) * out * ss(.045, .06, np.abs(z)) * ss(.24, .21, np.abs(z)), .8); engrave(o, crisp(np.abs(x) - .0105, .0022) * out)
        w = interp(np.linspace(0, 1, 17), [(0, .019), (.2, .022), (.5, .030), (.8, .022), (1, .019)])
        rb = bar(C, w, .017, 'lgold', up=d, ch=.45, lo=2, deco=rib); rb.keep = True; m.add(rb)      # keep = ตัวเบาห้ามยุบเกิน (กันซี่กินเข้าวงไจโร)
        m.add(gem(d * .312, d, .020, .022, 'vgem', 8))
        for s in (1, -1):      # หนามสายฟ้าโค้งออกจากซี่
            p = d * .262 + Z * s * .118
            m.add(bolt(p, d * .345 + Z * s * .215, .085, .009, t, 'lgold', flip=s, lo=True))
    for s in (1, -1):
        def cap(o, s=s):
            q = o.D['P']; th = np.arctan2(q[:, 1], q[:, 0]); r = np.hypot(q[:, 0], q[:, 1]); engrave(o, crisp(r - .058 - .010 * np.abs(np.sin(th * 6)), .0028) * ss(.0, .1, o.D['N'][:, 2] * s))
        m.add(rev([(0, .266), (.050, .266), (.092, .274), (.096, .288), (.074, .300), (.040, .310), (.030, .324), (0, .326)], 12, 'lgold', Z * s, lo=6, up=X, deco=cap))
        m.add(crystal((0, 0, s * .310), (0, 0, s * .400), .030, 6, mid=.5, seed=40 + s))
        for i in range(6):
            a = TAU * i / 6 + .26 + TAU / 12; d = A(math.cos(a), math.sin(a), 0)
            m.add(taper(curve([d * .060 + Z * s * .288, d * .135 + Z * s * .300, d * .140 + Z * s * .352], 5), [(0, .016), (.4, .013), (1, 0)], 'lgold', 5, .55, Z, lo=(5, (0, 2, 4))))
    # วงไจโร: อยู่คนละเปลือกทรงกลม จึงหมุนรอบแกนใดก็ได้โดยไม่ชน (ตรวจใน check.py)
    for nm, R, hr, hz, axis in (('r1', .169, .011, .013, nrm(A(.55, .15, .82))), ('r2', .2245, .012, .015, nrm(A(-.35, -.75, .56)))):
        p = md.piece(nm); fr = facing(axis); u, v = fr[:, 0], fr[:, 1]
        def ring(o, u=u, v=v, R=R, n=axis, hz=hz):
            q = o.D['P']; th = np.arctan2(q @ v, q @ u); h = q @ n; rr = np.hypot(q @ u, q @ v)
            vline(o, zz(th * R, h, TAU * R / 24, hz * .42, .0028) * ss(.0, .006, rr - R - .004), .75); engrave(o, crisp(rr - R, .0022) * ss(hz * .8, hz * .9, np.abs(h)))
        p.add(keep(torus((0, 0, 0), axis, R, hr, hz, 'lgold', 32, 12, deco=ring)))
        for i in range(4):
            d = u * math.cos(TAU * i / 4) + v * math.sin(TAU * i / 4)
            p.add(rev([(0, -.017), (.011, -.011), (.015, 0), (.011, .011), (0, .017)], 6, 'steel', d, d * R, lo=4, up=axis)); p.add(gem(d * (R + .016), d, .0085, .008, 'vgem', 6))
    return rescale(md, .86)

# ================= 5 กลองศึก =================
def drum():
    md = Model('drum', (6000, 1500), boost=1.25); m = md.piece()
    def body(o):
        P = o.D['P']; th = np.arctan2(P[:, 2], P[:, 0]); r = np.hypot(P[:, 0], P[:, 2]); y = P[:, 1]; s = th * .49; per = TAU * .49 / 6
        u = ((s / per) % 1 - .5) * per; k = 0
        for fl in (1, -1): k = np.maximum(k, stroke(np.c_[u * fl, y * fl], spiral2(.062, 1.5, 44, 1, math.pi) + (.072, 0), .0062))
        inlay_gold(o, k * ss(.45, .46, r))
    body_ = keep(rev([(0, -.245), (.415, -.245), (.455, -.205), (.492, -.10), (.502, 0), (.492, .10), (.455, .205), (.415, .245), (0, .245)], 28, 'lacquer', Y, lo=12, deco=body, w=[0, .6, 0, 0, 0, 0, 0, .6, 0])); q = rev([(0, -.245), (.415, -.245), (.502, 0), (.415, .245), (0, .245)], 16, 'lacquer', Y, lo=0); body_.lo = (q.V, q.F); m.add(ex(body_))
    def skin(o):
        P = o.D['P']; x, z = -P[:, 0], P[:, 2]; r = np.hypot(x, z); front = P[:, 1] > 0
        o.put(ss(.31, .40, r) * .55, c=lin(.66, .42, .20))
        d = comma3(x, z, .215); o.put(ss(.012, .007, d), c=lin(.20, .07, .42), r=.35); swirl_paint(o, x, z, .215, .0045)
        o.put(crisp(r - .272, .014), c=GOLDC, m=1, r=.26, h=.004); o.put(crisp(np.abs(r - .272) - .017, .0032), c=RECESS)
        o.put(crisp(r - .342, .008), c=GOLDC, m=1, r=.3); o.put(zz(np.arctan2(z, x) * .30, r - .300, TAU * .30 / 18, .017, .0055), c=GOLDC, m=1, r=.3)
    for s in (1, -1):
        f = rev([(0, .0), (.385, .0), (.385, .016), (.20, .030), (0, .034)], 24, 'skin', Y * s, (0, s * .246, 0), lo=12, deco=skin, w=[0] * 5); f.boost = 1.5 if s > 0 else .7; m.add(f)
        def rim(o, s=s):
            P = o.D['P']; th = np.arctan2(P[:, 2], P[:, 0]); r = np.hypot(P[:, 0], P[:, 2]); engrave(o, zz(th * .41, r - .412, TAU * .41 / 30, .010, .0045) * ss(.5, .8, o.D['N'][:, 1] * s))
        rm = torus((0, s * .258, 0), Y, .412, .034, .030, 'lgold', 24, 10, deco=rim, full=True); q = rev([(.378, 0), (.412, -.030), (.446, 0), (.412, .030), (.378, 0)], 16, 'lgold', Y, (0, s * .258, 0), lo=0); rm.lo = (q.V, q.F); m.add(ex(rm))
        m.add(torus((0, s * .196, 0), Y, .458, .016, .036, 'lgold', 20, 0))
        for i in range(14):
            a = TAU * (i + .5) / 14; d = A(math.cos(a), 0, math.sin(a)); m.add(rivet(d * .470 + Y * s * .198, d + Y * s * .18, .031, 'lgold'))
    m.add(torus((0, 0, 0), Y, .502, .012, .022, 'lgold', 24, 12))
    # รัศมีด้านหลัง: โค้ง + ใบสายฟ้า/เปลว
    ang = np.linspace(-.20, math.pi + .20, 23)
    C = np.array([(math.cos(a) * .595, -.20, math.sin(a) * .595) for a in ang])
    def arc(o):
        P = o.D['P']; th = np.arctan2(P[:, 2], P[:, 0]); r = np.hypot(P[:, 0], P[:, 2]); vline(o, zz(th * .595, r - .595, .16, .016, .0055) * ss(.5, .8, np.abs(o.D['N'][:, 1])))
    m.add(bar(C, .022, .036, 'lgold', up=Y, lo=4, deco=arc))
    for i, a in enumerate(np.linspace(0, math.pi, 7)):
        d = A(math.cos(a), 0, math.sin(a)); big = i % 2 == 1 or i == 3; L = .27 if i == 3 else .235 if big else .18; flip = 1 if a <= math.pi / 2 + .01 else -1
        def fl(o, d=d):
            P = o.D['P']; u = P @ d - .60; x = P @ np.cross(Y, d); vline(o, crisp(seg_dist(np.c_[u, x], [(.0, .0), (.08, -.022), (.085, .016), (.19, .008)]), .0058), .95)
        m.add(bolt(d * .600 - Y * .20, d * (.60 + L * 1.22) - Y * .20, .27 if big else .20, .024, Y, 'lgold', flip=flip, deco=fl))
    for s in (1, -1):
        d = A(s * math.cos(-.2), 0, math.sin(-.2)); m.add(curl(d * .60 - Y * .20 + A(s * .030, 0, -.055), (s, 0, 0), (0, 0, 1), .075, .022, 'lgold', 1.4, 13, 5, a0=math.pi / 2, flip=-1))
        m.add(bar([d * .46 - Y * .14, d * .60 - Y * .20], .022, .030, 'lgold', up=Y, lo=1))
    m.add(bar([A(0, -.21, .47), A(0, -.20, .60)], .030, .022, 'lgold', up=Y, lo=1))
    # ขาตั้งเมฆม้วน
    for s in (1, -1):
        m.add(taper(curve([(s * .02, 0, -.515), (s * .18, .01, -.62), (s * .26, .02, -.47), (s * .37, .0, -.355)], 10), [(0, .048), (.5, .044), (1, .020)], 'lgold', 7, .8, Y, lo=(4, (0, 2, 4, 6))))
        m.add(curl((s * .275, .01, -.650), (s, 0, 0), (0, 0, 1), .125, .042, 'lgold', 1.35, 12, 6, a0=math.pi * .72, flip=-1, lo=(4, None)))
        m.add(curl((s * .465, .0, -.700), (s, 0, 0), (0, 0, 1), .072, .028, 'lgold', 1.2, 8, 5, a0=math.pi, flip=-1, lo=(4, None)))
        m.add(taper(curve([(s * .03, .0, -.60), (s * .15, .02, -.78), (s * .46, 0, -.770)], 7), [(0, .040), (.6, .034), (1, .024)], 'lgold', 6, .8, Y, lo=(5, (0, 2, 4))))
    m.add(rev([(0, -.06), (.05, -.05), (.082, 0), (.05, .05), (0, .06)], 10, 'steel', Z, (0, .01, -.575), lo=5, up=Y)); m.add(gem((0, .085, -.575), Y, .042, .03, 'vgem', 8))
    m.add(bar([A(-.50, 0, -.785), A(.50, 0, -.785)], .10, .030, 'steel', up=Z, ch=.5, lo=1))
    for s in (1, -1):      # พู่เชือกทอง
        x = s * .515
        m.add(torus((x, .12, .11), Y, .042, .010, .010, 'lgold', 10, 6))
        for ph_ in (0, math.pi):
            t = np.linspace(0, 1, 11); C = np.c_[x + s * .05 * np.sin(t * 2.6) + .013 * np.cos(t * 22 + ph_), .12 + .013 * np.sin(t * 22 + ph_) + .02 * t, .08 - t * .33]
            m.add(taper(C, [(0, .014), (1, .014)], 'rope', 5, 1., X, lo=(8, (0, 2, 4))))
        end = A(x + s * .05 * math.sin(2.6), .14, -.25)
        m.add(rev([(0, .02), (.026, .012), (.032, -.014), (.022, -.030), (0, -.030)], 8, 'lgold', Z, end, lo=4, up=Y))
        m.add(rev([(0, -.028), (.026, -.028), (.052, -.150), (.040, -.158), (0, -.120)], 10, 'rope', Z, end, lo=5, up=Y))
    return rescale(md, .80)

# ================= 6 โทริอิ =================
def torii():
    md = Model('torii', (6000, 1500), boost=.85); m = md.piece()
    px = lambda z: 1.22 - .10 * z / 2.95
    for s in (1, -1):
        def pil(o, s=s):
            P = o.D['P']; z = P[:, 2]; th = np.arctan2(P[:, 1], P[:, 0] - s * px(z)); rr = .205
            u = wrap(th * s - (z - .6) * TAU / 1.15 - math.pi / 2) * rr; tri = np.abs((z / .30) % 1 * 4 - 2) - 1
            d = np.abs(u - .055 * tri) * .8; f = ss(.60, .68, z) * ss(2.14, 2.06, z)
            vline(o, ss(.060, .040, d) * f, .9); o.put(ss(.020, .012, d) * f, c=WHITE, g=.85, m=0); o.put(crisp(d - .078, .010) * f, c=GOLDC, m=1, r=.3, g=0)
        rad = [.230, .216, .198, .184]; zs = (.30, 1.0, 1.9, 2.95)
        m.add(tube(np.array([(s * px(z), 0, z) for z in zs]), rad, 'steel', 12, 1., (0, 1, 0), lo=(3, (0, 2, 4, 6, 8, 10)), sharp=50, deco=pil))
        m.add(bar([A(s * (px(z) + np.interp(z, zs, rad) + .004), 0, z) for z in (.55, 1.4, 2.2, 2.78)], .034, .024, 'lgold', up=(s, 0, 0), ch=.5, lo=3))      # เส้นสันทองตามเสา
        for z, r in ((.52, .244), (2.22, .221), (2.80, .209)):
            def bd(o, s=s, z=z):
                P = o.D['P']; th = np.arctan2(P[:, 1], P[:, 0] - s * px(z)); engrave(o, zz(th * .17, P[:, 2] - z, TAU * .17 / 10, .022, .0090))
            m.add(torus((s * px(z), 0, z), Z, r, .028, .058, 'lgold', 12, 8, up=Y, deco=bd))
        m.add(rev([(0, 0), (.345, 0), (.345, .10), (.300, .14), (.288, .26), (.238, .34), (0, .34)], 8, 'stone', Z, (s * 1.22, 0, 0), lo=8, up=Y, sharp=25))
        m.add(torus((s * 1.215, 0, .335), Z, .272, .030, .032, 'lgold', 12, 8, up=Y))
        for i in range(5):      # กลีบบัวทองหุ้มโคนเสา
            a = TAU * i / 5 + TAU / 12; d = A(math.cos(a), math.sin(a), 0); c = A(s * 1.215, 0, 0)
            m.add(taper(curve([c + d * .2245 + Z * .33, c + d * .286 + Z * .40, c + d * .228 + Z * .50], 4), [(0, .050), (.4, .058), (1, 0)], 'lgold', 4, .3, d, lo=None))
        for j, (dx, dy, h, r, lean) in enumerate(((.27, .16, .46, .085, .10), (.24, -.17, .34, .072, .12))):
            b = A(s * (1.22 + dx), dy, .0); m.add(crystal(b, b + A(s * lean, dy * .25, h), r, 6, mid=.68, seed=60 + j))
    # คานบน (คาซางิ) โค้งปลายงอน
    xs = np.linspace(-1.68, 1.68, 14); zc = lambda x: 3.02 + .30 * np.abs(x / 1.68) ** 2.6
    def top(o):
        P = o.D['P']; x, y = P[:, 0], P[:, 2] - zc(P[:, 0]); f = ss(.6, .85, np.abs(o.D['N'][:, 1]))
        inlay_gold(o, zz(x, y - .0, .26, .028, .011) * f * ss(1.55, 1.50, np.abs(x)) * ss(.30, .34, np.abs(x)))
    m.add(bar(np.array([(x, 0, zc(x)) for x in xs]), .165, interp(np.abs(xs), [(0, .095), (1.2, .10), (1.68, .12)]), 'steel', up=Z, lo=3, deco=top))
    xr = np.linspace(-1.80, 1.80, 19)
    def roof(o):
        P = o.D['P']; x, y = P[:, 0], P[:, 1]; engrave(o, zz(x, y, .30, .075, .012) * ss(.6, .9, o.D['N'][:, 2])); engrave(o, crisp(np.abs(P[:, 2] - zc(x) - .15) - .022, .007) * ss(.6, .9, np.abs(o.D['N'][:, 1])))
    m.add(bar(np.array([(x, 0, zc(x) + .145) for x in xr]), interp(np.abs(xr), [(0, .215), (1.5, .215), (1.8, .17)]), interp(np.abs(xr), [(0, .058), (1.4, .055), (1.8, .035)]), 'lgold', up=Z, lo=4, deco=roof))
    for s in (1, -1):
        e = A(s * 1.80, 0, zc(1.8) + .145)
        m.add(curl(e + A(-s * .02, 0, .085), (s, 0, 0), (0, 0, 1), .120, .040, 'lgold', 1.3, 14, 6, a0=-math.pi / 2, flip=1, lo=(4, None)))
        for j, (dx, h, r, lean) in enumerate(((-.20, .48, .092, .09), (-.38, .30, .062, -.02), (-.05, .30, .060, .22))):
            x = s * (1.80 + dx); m.add(crystal((x, 0, zc(x) + .17), (x + s * lean, (j - 1) * .04, zc(x) + .17 + h), r, 6, mid=.66, seed=70 + j))
        m.add(rev([(0, -.02), (.11, -.02), (.135, .02), (.10, .055), (0, .06)], 8, 'lgold', (s, 0, .2), (s * 1.665, 0, zc(1.665)), lo=4, up=Z))
        m.add(crystal((s * 1.70, 0, zc(1.70) - .03), (s * 1.80, 0, zc(1.70) - .33), .048, 6, mid=.6, seed=80))
    # คานล่าง (นูกิ) + ลิ่มทอง
    def nuki(o):
        P = o.D['P']; x, z = P[:, 0], P[:, 2] - 2.50; f = ss(.6, .85, np.abs(o.D['N'][:, 1])); inlay_gold(o, crisp(np.abs(z) - .062, .010) * f); vline(o, zz(x, z, .24, .026, .010) * f * ss(.30, .36, np.abs(x)) * ss(1.0, .94, np.abs(x)), .7)
    m.add(bar(np.array([(x, 0, 2.50) for x in (-1.55, -.5, .5, 1.55)]), .085, .095, 'steel', up=Z, lo=1, deco=nuki))
    for s in (1, -1):
        m.add(rev([(0, -.05), (.125, -.05), (.140, -.02), (.140, .02), (.095, .07), (0, .11)], 4, 'lgold', (s, 0, 0), (s * 1.56, 0, 2.50), lo=4, up=(0, 1, 1), sharp=25))
        for t in (1, -1): m.add(gem((s * px(2.5), t * .172, 2.50), (0, t, 0), .065, .05, 'vgem', 6))
    # ป้ายกลาง + ลายหมุน
    def plq(o):
        P = o.D['P']; x, z = P[:, 0] * np.sign(P[:, 1]) * -1, P[:, 2] - 2.77; f = ss(.6, .85, np.abs(o.D['N'][:, 1])); swirl_paint(o, x, z, .175, .011)
    oct_ = lambda a, b, k: [(-a + k, -b), (a - k, -b), (a, -b + k), (a, b - k), (a - k, b), (-a + k, b), (-a, b - k), (-a, -b + k)]
    m.add(plate(oct_(.31, .255, .10), oct_(.275, .225, .09), .165, 'steel', plane((0, 0, 2.765), X, Z), rim=.85, deco=plq))
    for s in (1, -1):
        fr = [(.0, -.235), (.30, -.235), (.326, 0), (.30, .235), (-.30, .235), (-.326, 0), (-.30, -.235), (.03, -.235)]      # กรอบเส้นเดียว ไม่มีรอยต่อ
        C = [A(x, s * .172, 2.765 + z) for x, z in mitre(fr, .03)]; k_ = np.ones(len(C)); k_[-1] = .86
        m.add(bar(C, .030 * k_, .022 * k_, 'lgold', up=(0, s, 0), ch=.5, lo=1))
        for x in (-.30, .30):
            for z in (-.235, .235): m.add(gem((x, s * .200, 2.765 + z), (0, s, 0), .033, .028, 'vgem', 6))
    # เชือกใหญ่ + สายสายฟ้าโลหะ
    t = np.linspace(0, 1, 25); xx = -1.10 + 2.20 * t; zr = 2.31 - .26 * np.sin(math.pi * t); rad = .030 + .030 * np.sin(math.pi * t)
    for ph_ in (0, TAU / 3, 2 * TAU / 3):
        a = t * TAU * 7 + ph_; C = np.c_[xx, .19 + rad * .85 * np.cos(a), zr + rad * .85 * np.sin(a)]
        m.add(tube(C, rad, 'rope', 5, 1., (0, 1, 0), lo=(4, (0, 2, 4))))
    for s in (1, -1): m.add(torus((s * px(2.31), 0, 2.31), Z, .228, .032, .048, 'rope', 12, 8, up=Y))
    for i, tt in enumerate((.17, .35, .65, .83)):
        x = -1.10 + 2.20 * tt; z = 2.31 - .26 * math.sin(math.pi * tt) - .05
        L = .50 if i in (1, 2) else .40
        def sv(o, x=x, z=z, L=L):
            P = o.D['P']; u = z - P[:, 2]; v = P[:, 0] - x; vline(o, crisp(seg_dist(np.c_[u, v], [(.03, 0), (L * .45, -.040), (L * .46, .030), (L * .85, .018)]), .0095), .9)
        m.add(bolt((x, .20, z), (x, .20, z - L * 1.12), .38, .030, Y, 'lgold', deco=sv))
        m.add(torus((x, .19, z + .035), X, .058, .018, .030, 'lgold', 8, 6))
    return rescale(md, A(.914, .95, .872))

# ================= 7 ปืนใหญ่สายฟ้า =================
def railgun():
    md = Model('railgun', (6000, 1500), boost=.95); m = md.piece(); X0 = .128
    def plates(o):
        P = o.D['P']; y, z = P[:, 1], P[:, 2]; f = ss(.6, .85, np.abs(o.D['N'][:, 0]))
        engrave(o, zz(y, z, .30, .055, .016) * f); engrave(o, crisp(np.abs(z) - .10, .009) * f)
        t = ss(.6, .85, np.abs(o.D['N'][:, 2])); engrave(o, zz(y, np.abs(P[:, 0]) - .23, .20, .026, .010) * t)
    for s, nm in ((1, 'railR'), (-1, 'railL')):
        r = md.piece(nm, (s * .235, -.20, 0))
        def strip(o, s=s):
            P = o.D['P']; y, z = P[:, 1], P[:, 2]; f = ss(.5, .8, -o.D['N'][:, 0] * s)
            vline(o, f, .9); o.put(zz(y, z, .24, .040, .013) * f, c=WHITE, g=1., m=0)
        r.add(ex(bar([A(s * (X0 + .004), y, 0) for y in (-.19, 1.0, 2.30)], .016, [.105, .090, .075], 'steel', up=Z, lo=1, deco=strip)))
        r.add(ex(bar([A(s * (X0 + .05), y, 0) for y in (-.20, 1.1, 2.34)], .040, [.20, .15, .12], 'steel', up=Z, lo=1)))      # แกนเหล็กระหว่างบล็อก
        for y0, y1, w, h in ((-.17, .50, .115, .315), (.55, 1.14, .100, .265), (1.19, 1.72, .086, .222), (1.77, 2.28, .074, .185)):      # เกราะขั้นบันได
            C = [A(s * (X0 + w * k), y, 0) for y, k in ((y0, .78), (y0 + .07, 1.), (y1 - .07, 1.), (y1, .78))]
            r.add(ex(bar(C, [w * .78, w, w, w * .78], [h * .84, h, h * .96, h * .80], 'lgold', up=Z, ch=.42, lo=1, deco=plates)))
            for t in (1, -1): q = bar([A(s * (X0 + w), y, t * (h + .004)) for y in (y0 + .10, y1 - .10)], w * .42, .030, 'steel', up=Z, ch=.5, lo=1); q.lo = None; r.add(q)
        for t in (1, -1):      # เขี้ยวสายฟ้าปากกระบอก
            def fd(o, t=t):
                P = o.D['P']; u = P[:, 1] - 2.22; v = np.abs(P[:, 2]) - .10; vline(o, crisp(seg_dist(np.c_[u, v], [(.04, .01), (.27, .035), (.28, .095), (.50, .17)]), .011), .9)
            r.add(ex(bolt((s * (X0 + .075), 2.22, t * .095), (s * (X0 + .15), 2.82, t * .30), .30, .055, (1, 0, 0), 'lgold', flip=t * 1, deco=fd)))
        for j, (y, W_, H) in enumerate(((.525, .50, .48), (1.165, .45, .42), (1.745, .40, .37))):      # กรอบเบรกเหลี่ยมครึ่งวง
            path = mitre([(s * .030, y, H), (s * W_, y, H), (s * W_, y, -H), (s * .030, y, -H)], .09)
            def fr_(o, y=y):
                P = o.D['P']; f = ss(.6, .85, np.abs(o.D['N'][:, 1])); vline(o, zz(np.where(np.abs(P[:, 2]) > np.abs(P[:, 0]), P[:, 0], P[:, 2]), P[:, 1] * 0, .2, .012, .012) * 0, .7)
                engrave(o, zz(P[:, 2] + P[:, 0], P[:, 1] - y, .16, .020, .009) * (1 - f))
            r.add(ex(bar(path, .058, .062, 'lgold', up=Y, ch=.42, lo=1, deco=fr_)))
            q = bar([A(s * (X0 + .06), y, 0), A(s * (W_ - .01), y, 0)], .050, .070, 'steel', up=Z, lo=1); q.lo = None; r.add(q)
            q = crystal((s * (W_ + .02), y, 0), (s * (W_ + .17), y - .09, 0), .060, 6, mid=.55, seed=90 + j); q.lo = None; r.add(q)
        r.add(ex(rev([(0, -.06), (.17, -.06), (.20, -.025), (.20, .025), (.15, .07), (0, .08)], 8, 'lgold', Y, (s * .245, -.208, 0), lo=0, up=Z, sharp=25)))
    # เตาปฏิกรณ์: ฝาหน้า-หลัง + กรงทอง เห็นแกนผลึก
    def cap(o):
        P = o.D['P']; th = np.arctan2(P[:, 2], P[:, 0]); rr = np.hypot(P[:, 0], P[:, 2]); vline(o, zz(th * .50, rr - .50, TAU * .50 / 16, .030, .011) * ss(.6, .85, np.abs(o.D['N'][:, 1])), .8)
    for y0, y1 in ((-.48, -.28), (-1.20, -1.00)):
        q = ex(rev([(0, y0), (.52, y0), (.60, y0 + .05), (.60, y1 - .05), (.52, y1), (0, y1)], 20, 'steel', Y, lo=8, deco=cap)); m.add(q)
        yy = (y0 + y1) / 2
        def hoop(o, yy=yy):
            P = o.D['P']; th = np.arctan2(P[:, 2], P[:, 0]); engrave(o, zz(th * .62, P[:, 1] - yy, TAU * .62 / 24, .032, .013))
        m.add(ex(torus((0, yy, 0), Y, .615, .055, .075, 'lgold', 24, 12, deco=hoop)))
    core = ball((0, 0, 0), .40, 'plasma', 2, sharp=20); core.xf(np.diag([1., .82, 1]), (0, -.74, 0)); core.lo = (core.V.copy(), core.F.copy()); m.add(ex(core))
    for i in range(8):
        a = TAU * i / 8 + TAU / 16; d = A(math.cos(a), 0, math.sin(a))
        m.add(ex(bar([d * .52 + Y * -1.02, d * .60 + Y * -.90, d * .62 + Y * -.74, d * .60 + Y * -.58, d * .52 + Y * -.46], [.030, .036, .050, .036, .030], .026, 'lgold', up=d, ch=.45, lo=4)))
        if i % 2 == 0: q = gem(d * .645 + Y * -.74, d, .042, .040, 'vgem', 6); q.lo = None; m.add(q)
    m.add(torus((0, -.335, 0), Y, .185, .036, .034, 'lgold', 16, 8)); m.add(crystal((0, -.34, 0), (0, -.02, 0), .085, 6, mid=.55, seed=5, lo=False))
    m.add(torus((0, -1.22, 0), Y, .33, .055, .045, 'lgold', 24, 10))
    m.add(crystal((0, -1.16, 0), (0, -1.66, 0), .25, 8, mid=.55, seed=6))
    for i in range(6):
        a = TAU * i / 6; d = A(math.cos(a), 0, math.sin(a)); m.add(taper(curve([d * .36 - Y * 1.19, d * .41 - Y * 1.42, d * .16 - Y * 1.56], 5), [(0, .060), (.4, .045), (1, 0)], 'lgold', 5, .6, d, lo=(5, (0, 2, 4))))
    for i in range(4):      # ครีบสี่ด้าน
        a = TAU * i / 4 + TAU / 8; d = A(math.cos(a), 0, math.sin(a))
        q = [(-.50, .56), (-.78, .74), (-1.58, 1.00), (-1.28, .80), (-1.42, .72), (-1.12, .56)]
        inn = [(-.64, .62), (-.84, .72), (-1.40, .91), (-1.19, .78), (-1.26, .70), (-1.08, .62)]
        def fn(o, d=d):
            P = o.D['P']; u, v = P[:, 1], P @ d; vline(o, crisp(seg_dist(np.c_[u, v], [(-.70, .64), (-1.02, .72), (-.99, .79), (-1.42, .91)]), .015), .9)
        m.add(plate(q, inn, .055, 'lgold', plane((0, 0, 0), Y, d), rim=.3, deco=fn))
    for s in (1, -1):      # ปีกข้าง: สั้น กว้าง
        for j, (y0, z0, L, dz, w) in enumerate(((-.42, .20, 1.02, .66, .62), (-.62, -.02, .92, .28, .50), (-.80, -.22, .76, -.08, .40))):
            b = A(s * (.56 + .012 * j), y0, z0); t = A(s * (.56 + L * .38), y0 - L * .84, z0 + dz)
            u = nrm(t - b); v = A(s * .55, 0, .83); v = nrm(v - u * (u @ v)); Ln = np.linalg.norm(t - b)
            O_ = [(0, -.55), (.55, -.62), (.66, -.25), (.80, -.48), (1.0, .42), (.60, .36), (.25, .60), (0, .55)]
            I_ = [(.04, -.20), (.52, -.26), (.64, -.02), (.79, -.14), (.92, .30), (.58, .10), (.26, .24), (.04, .20)]
            fr = plane(b, u, v)
            def fe(o, fr=fr, Ln=Ln, w=w):
                q = o.D['P'] - fr[1]; uu = q @ fr[0][:, 0]; vv = q @ fr[0][:, 1]
                vline(o, crisp(seg_dist(np.c_[uu, vv], [(.05, 0), (Ln * .34, -w * .22), (Ln * .36, w * .14), (Ln * .66, -w * .05), (Ln * .92, w * .26)]), .018), .9)
                engrave(o, crisp(seg_dist(np.c_[uu, vv], [(Ln * .08, w * .30), (Ln * .55, w * .22), (Ln * .88, w * .34)]), .012))
            m.add(plate([(a_ * Ln, b_ * w) for a_, b_ in O_], [(a_ * Ln, b_ * w) for a_, b_ in I_], .045, 'lgold', fr, rim=.3, deco=fe))
            q = bar([b + u * .012, b + u * Ln * .5, b + u * Ln * .80 + fr[0][:, 1] * w * .02], [.050, .038, .004], [.065, .050, .006], 'steel', up=fr[0][:, 1], lo=1); q.lo = None; m.add(q)
        m.add(rev([(0, -.05), (.20, -.04), (.23, .02), (.15, .09), (0, .10)], 8, 'lgold', (s, 0, 0), (s * .595, -.74, 0), lo=4, up=Z, sharp=25))
        m.add(gem((s * .715, -.74, 0), (s, 0, 0), .11, .08, 'vgem', 8))
    return rescale(shift(md, (0, -.22, 0)), 1.005)

ALL = dict(vajra=vajra, spark=spark, stormring=stormring, plasmacage=plasmacage, drum=drum, torii=torii, railgun=railgun)
VIEWS = dict(vajra=(20, 22, 0, 4), spark=(20, 18, 0, 0), stormring=(60, 48, 90, 89.9), plasmacage=(55, 18, 0, 0), drum=(68, 10, 90, 0), torii=(65, 8, 90, 0), railgun=(38, 24, 0, 0))
CLOSE = dict(vajra=(12, 14), spark=(10, 10), stormring=(75, 55), plasmacage=(40, 22), drum=(82, 8), torii=(80, 4), railgun=(52, 30))
