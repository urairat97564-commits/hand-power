# ของแข็งประจำธาตุน้ำแข็ง 7 ชิ้น: ผลึกหกเหลี่ยมเหลี่ยมคม + เงินเกาะน้ำค้างแข็ง · ลายตระกูล = ดาวหิมะหกแฉก + ซุ้มโค้งแหลมแบบโกธิก
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from fxkit import *
import fxkit
from fxkit import _loft
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
def lin(*c): c = A(*c); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
DEEP, MIDB, CORE, EDGE, CYAN = lin(.06, .20, .42), lin(.20, .46, .70), lin(.55, .80, .95), lin(.80, .95, 1.), lin(.45, .85, 1.)
SILVER, BLACK, FROST = A(.46, .54, .65), A(.040, .050, .075), lin(.86, .93, 1.)
fxkit.HEAT[:] = [(0, DEEP), (.35, lin(.16, .52, .82)), (.65, CYAN), (1., lin(.93, .99, 1.))]
def wrap(a): return (a + math.pi) % TAU - math.pi
def tile(rgb, n): return np.broadcast_to(rgb, (n, 3))

# ================= วัสดุ =================
def m_ice(o):      # สีพื้น; รายละเอียดเฉพาะผลึกอยู่ใน deco
    o.c[:] = MIDB; o.r[:] = .16; o.m[:] = 0
def m_silver(o):      # เงินเหล็กเกาะน้ำค้างแข็งจากขอบ
    P = o.D['P']; v = ns(P, 7, 3); o.c[:] = SILVER * (.93 + .14 * v)[:, None]; o.r[:] = .34; o.m[:] = 1
    o.put(o.D['w'], c=SILVER * 1.4, r=.26)
    n = fbm(P, 15, 9, 2); k = ss(.68, .75, n * .65 + fbm(P, 5, 4, 2) * .35 + o.D['w'] * .09)
    o.put(k, c=FROST, r=.72, h=.0012)
def m_black(o):
    P = o.D['P']; v = fbm(P, 8, 13); o.c[:] = BLACK * (.8 + .7 * v)[:, None]; o.r[:] = .38; o.m[:] = 1
    o.put(o.D['w'], c=BLACK * 4, r=.3)
    k = ss(.66, .76, fbm(P, 18, 2, 2) * .7 + fbm(P, 4, 6, 2) * .3 + o.D['w'] * .06); o.put(k * .8, c=FROST * .6, r=.7)
def m_snow(o):
    P = o.D['P']; v = ns(P, 8, 21); o.c[:] = mix(tile(lin(.55, .70, .86), o.n), lin(.93, .97, 1.), ss(.3, .7, v)); o.r[:] = .7; o.m[:] = 0; o.h = .006 * ns(P, 16, 5)
def m_gem(o):
    P = o.D['P']; v = ns(P, 34, 51); o.c[:] = mix(tile(lin(.04, .22, .62), o.n), lin(.45, .86, 1.), ss(.35, .75, v)); o.r[:] = .05; o.g[:] = .2 + .5 * ss(.45, .8, v); o.m[:] = .2
def m_staff(o):
    m_black(o); k = 1 - ss(.0, .2, o.c.mean(1) - .2); o.c = o.c + (A(.085, .105, .145) * k[:, None]); o.r[:] = .34
for _k, _f in dict(staff=m_staff, ice=m_ice, silver=m_silver, black=m_black, snow=m_snow, gem=m_gem).items(): fxkit.MATS[_k] = _f

# ================= ผลึก =================
def basis(a, side=None):
    a = nrm(a); s = A(*side) if side is not None else np.cross(a, Z if abs(a[2]) < .9 else X); u = nrm(s - a * (s @ a)); return a, u, np.cross(a, u)
def ice_paint(base, a, u, v, L, r, flat, ang, seed, vein=1., core=None, tipw=1., dk=0.):
    rng = np.random.default_rng(seed + 977); lw = float(np.clip(r * .055, .0016, .0075))
    planes = []
    for i in range(3):
        p = base + a * L * (.18 + .26 * i + .1 * rng.random()); n = nrm(a * rng.uniform(.5, 1.) + u * rng.uniform(-.9, .9) + v * rng.uniform(-.9, .9)); planes.append((p, n, r * rng.uniform(.6, 1.4)))
    veins = [(rng.uniform(-math.pi, math.pi), rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(.45, .85)) for _ in range(2)]
    def f(o):
        P = o.D['P']; N = o.D['N']; q = P - base; t = q @ a / L; x = q @ u; y = q @ v / flat; th = np.arctan2(y, x); rr = np.hypot(q @ u, q @ v)
        de = np.full(len(P), 9.)
        for c in ang: de = np.minimum(de, np.abs(wrap(th - c)) * rr)
        tone = hsh(np.round(N @ u * 4.3), np.round(N @ v * 4.3), np.round(N @ a * 4.3) + seed, 5)
        k = np.clip(ss(-.05, 1.0, t) * .75 + 1.05 * (tone - .5) + .4 * (ns(P, min(2.6 / max(r, .02), 22), seed) - .5) - .06 - dk, 0, 1)
        o.c[:] = mix(mix(tile(DEEP, o.n), MIDB, ss(0, .48, k)), CORE, ss(.52, 1.05, k))
        o.put(ss(r * .12, r * .6, de) * (1 - ss(.55, .95, t)) * .55, c=DEEP * .8)      # ใจกลางหน้าผลึกลึกเข้ม
        for p, n, w in planes:      # ระนาบร้าวภายใน
            s = (P - p) @ n; kk = ss(w, 0, s) * (s > 0) * ss(.35, .6, ns(P, 1.8 / max(r, .03), seed + 3)); o.put(kk * .75, c=lin(.70, .90, 1.))
            ln = ss(lw * .8, lw * .3, np.abs(s)) * ss(.42, .6, ns(P, 1.6 / max(r, .03), seed + 4)); o.put(ln, c=EDGE)
        o.put(ss(lw * 1.5, lw * .6, de) * .8, c=EDGE)      # สันเหลี่ยมสว่าง
        o.put(ss(.84, 1.02, t) * .7 * tipw, c=EDGE)
        for i, (t0, p1, p2, tl) in enumerate(veins):
            if not vein: break
            line = t0 + .45 * np.sin(t * 7 + p1) + .22 * np.sin(t * 19 + p2); d = np.abs(wrap(th - line)) * rr; fade = ss(tl * vein, tl * vein - .35, t)
            d2 = np.abs(wrap(th - line - np.clip((t - .25 - .2 * i) * 4.5, 0, 1.3))) * rr; d = np.minimum(d, np.where((t > .25 + .2 * i) & (t < .5 + .2 * i), d2, 9))      # กิ่งแยก
            o.put(ss(lw * 2.6, lw, d) * fade * .35, c=CYAN); o.put(ss(lw * 1.1, lw * .5, d) * fade, c=lin(.82, .97, 1.), g=.85)
        if core: core(o, t, q @ u, q @ v)
    return f
PROF = ((0, 0), (.13, .84), (.70, 1.), (1, 0))
def crystal(base, tip, r, seed, flat=1., side=None, prof=PROF, cham=.13, off=.35, jit=1., vein=1., core=None, lo=True, e=None, tipw=1., dk=0., boost=1., phase=0.):
    """ผลึกหกเหลี่ยมหน้าไม่เท่ากัน · prof = [(t ตามแกน, สัดส่วนรัศมี)] ; 0 = ปลายแหลม · e = ค่าความร้อนต่อวง"""
    base, tip = A(*base), A(*tip); a, u, v = basis(tip - base, side); L = np.linalg.norm(tip - base); rng = np.random.default_rng(seed)
    ang = np.arange(6) / 6 * TAU + phase + jit * (rng.random(6) - .5) * .4; rad = r * (1 + jit * (rng.random(6) - .5) * .34); C = np.c_[np.cos(ang) * rad, np.sin(ang) * rad * flat]
    dt = jit * (rng.random((len(prof), 6)) - .5) * .09; apex = (rng.random(2) - .5) * 2 * off * r * np.array([1, flat])
    def rings(ch):
        Q = C if not ch else np.array([p for i in range(6) for p in (C[i] + (C[i - 1] - C[i]) * ch, C[i] + (C[(i + 1) % 6] - C[i]) * ch)]); out = []
        for k, (t, s) in enumerate(prof):
            if s <= 0:
                o_ = apex if k else apex * .3; out.append((base + a * L * t + u * o_[0] + v * o_[1])[None])
            else:
                d = dt[k] if 0 < k < len(prof) - 1 else np.zeros(6); d = np.repeat(d, 2 if ch else 1); out.append(base + a * L * (t + d)[:, None] + s * (Q[:, :1] * u + Q[:, 1:] * v))
        return out
    R = rings(cham); ee = None if e is None else [np.full(len(q), x) for q, x in zip(R, e)]
    ca = np.arctan2(C[:, 1] / flat, C[:, 0])
    p = loft(R, 'ice', e=ee, lo=None, sharp=16, boost=boost, deco=ice_paint(base, a, u, v, L, r, flat, ca, seed, vein, core, tipw, dk))
    if lo:      # ผลึกเล็ก: ตัวเบาเหลือสี่เหลี่ยม
        low = rings(0)
        if r < .028: low = [q if len(q) == 1 else q[[0, 1, 3, 4]] for q in low]
        lv, lf = _loft(low, True); p.lo = (lv, outward(lv, lf))
    return p

# ================= ลายตระกูล =================
def star_lines(R, br=True):      # ดาวหิมะหกแฉก (เส้น 2D)
    out = []
    for i in range(6):
        a = TAU * i / 6 + math.pi / 2; d = A(math.cos(a), math.sin(a)); out.append(np.array([d * R * .18, d * R]))
        if br:
            for t, l in ((.5, .34), (.74, .22)):
                for s in (1, -1): b = a + s * 1.0; out.append(np.array([d * R * t, d * R * t + A(math.cos(b), math.sin(b)) * R * l]))
    return out
def arch_line(w, h, n=8, k=1.6):      # ซุ้มแหลม: ฐาน y=0 กว้าง 2w สูง h
    Rr = w * k; top = math.sqrt(Rr * Rr - (Rr - w) ** 2); s = h - top; th = np.linspace(0, math.acos((Rr - w) / Rr), n + 1)
    right = np.c_[w - Rr + Rr * np.cos(th), s + Rr * np.sin(th)]; right = np.vstack([[w, 0], right])
    return np.vstack([right, right[::-1][1:] * (-1, 1)])
def lines(uv, ls, width):
    k = np.zeros(len(uv))
    for c in ls: k = np.maximum(k, stroke(uv, c, width))
    return k
def engrave(o, k): o.put(k, c=BLACK * 3, h=-.004)
def inlay(o, k, g=.7, c=CYAN): o.put(k, c=c, g=g)
def facing(n, up=(0, 0, 1)):
    z = nrm(A(*n)); y = A(*up); y = y - z * (y @ z); y = nrm(y if np.linalg.norm(y) > 1e-6 else np.cross(z, X)); return np.stack([np.cross(y, z), y, z], 1)
def star_slab(c, n, R, th, bev, up=(0, 0, 1), lostep=1, deco=None, inner=.30):
    pts = []
    for i in range(6):
        a = TAU * i / 6 + math.pi / 2
        for da, rr in ((-.52, inner), (-.10, .74), (0, 1.), (.10, .74)): pts.append((R * rr * math.cos(a + da), R * rr * math.sin(a + da)))
    def d(o):
        uv = o.D['st']; inlay(o, lines(uv, star_lines(R * .72, R > .1), max(R * .022, .0022)), .75)
    return slab(pts, th, bev, 'silver', (facing(n, up), A(*c)), lostep=lostep, deco=deco or d, dome=th * .35)
def ring_(c, n, r0, r1, h, seg=18, lo=9, deco=None, boost=1.):
    b = min(h, r1 - r0) * .28; prof = [(r0, -h / 2 + b), (r0 + b, -h / 2), (r1 - b, -h / 2), (r1, -h / 2 + b), (r1, h / 2 - b), (r1 - b, h / 2), (r0 + b, h / 2), (r0, h / 2 - b), (r0, -h / 2 + b)]
    p = revolve(prof, seg, 'silver', (facing(n), A(*c)), lo=0, w=[1, 1, 1, 1, 1, 1, 1, 1, 1], deco=deco, boost=boost, sharp=40)
    p.w[:] = .35
    if lo:
        q = revolve([(r0, -h / 2), (r1, -h / 2), (r1, h / 2), (r0, h / 2), (r0, -h / 2)], lo, 'silver', (facing(n), A(*c)), lo=0); p.lo = (q.V, q.F)
    return p
def bead(P, r, cls='silver', seg=5, lo=None, **kw):
    P = np.asarray(P, float); rr = np.full(len(P), r); rr[0] = rr[-1] = r * .5; return tube(P, rr, cls, seg, lo=lo, **kw)

def rescale(md, sx, sy, sz):      # ย่อให้ตรงขนาด (ลายยังคำนวณในพิกัดเดิม)
    k = A(sx, sy, sz)
    for pc in md.pieces:
        pc.origin = pc.origin * k
        for q in pc.parts: q.deco = scaled(q.deco, k); q.xf(np.diag(k))
    return md
def scaled(f, k):
    if f is None: return None
    def g(o):
        P, N = o.D['P'], o.D['N']; o.D['P'], o.D['N'] = P / k, nrm(N * k); f(o); o.D['P'], o.D['N'] = P, N
    return g

# ================= 1 หอกน้ำแข็ง =================
def icespear():
    md = Model('icespear', (6000, 1500), boost=1.3); m = md.piece()
    def coreline(o, t, x, y):      # เส้นแกนเรืองขาวกลางใบ + ซี่ซุ้มแหลม
        fade = ss(.02, .12, t) * ss(.97, .8, t); w = .0085 * (1 - .5 * ss(.5, 1, t))
        o.put(ss(.04, .0, np.abs(x)) * fade * .5, c=CYAN, g=.3); o.put(ss(w * 1.3, w * .6, np.abs(x)) * fade, c=lin(.95, 1., 1.), g=1.)
        for t0 in (.2, .34, .48): o.put(ss(.0045, .002, np.abs((t - t0) * .8 - np.abs(x) * 1.15)) * (np.abs(x) < .06), c=EDGE, g=.55)
    m.add(crystal((0, .34, 0), (0, 1.25, 0), .158, 11, flat=.36, side=X, prof=((0, .22), (.10, .62), (.34, 1.), (.55, .80), (1, 0)), jit=.35, off=.1, vein=0, core=coreline, boost=1.35))
    for s in (1, -1):
        m.add(crystal((s * .055, .53, 0), (s * .315, .13, 0), .062, 20 + s, flat=.5, side=(1, 1 * s, 0), prof=((0, .55), (.3, 1.), (1, 0)), vein=.9))
        m.add(crystal((s * .085, .76, 0), (s * .235, .50, 0), .042, 30 + s, flat=.5, side=(1, 1 * s, 0), prof=((0, .7), (.3, 1.), (1, 0))))
    # คอ: ปลอกเงิน + ดาวหิมะเล็ก
    fy = facing(Y)
    m.add(revolve([(0, -.085), (.036, -.085), (.052, -.06), (.040, -.045), (.040, .0), (.060, .022), (.060, .05), (.038, .07), (0, .07)], 12, 'silver', (fy, A(0, .34, 0)), lo=6, w=[0, 0, 1, .2, .2, 1, 1, 0, 0]))
    for s in (1, -1): m.add(star_slab((0, .335, s * .055), (0, 0, s), .125, .016, .004, up=Y))
    for s in (1, -1): m.add(gem((0, .335, s * .066), (0, 0, s), .026))
    # ด้าม: ผลึกบิดเกลียว + ลายเงินพัน
    n = 14; ys = np.linspace(-.92, .30, n + 1); rings = []
    for i, y in enumerate(ys):
        aa = np.arange(6) / 6 * TAU + i * .30; rr = .036 * (1 + .13 * math.sin(i / n * math.pi)) * (1 + .08 * np.cos(aa * 3 + 1)); rings.append(np.c_[rr * np.cos(aa), np.full(6, y), rr * np.sin(aa)])
    def shaft(o):
        P = o.D['P']; th = np.arctan2(P[:, 2], P[:, 0]); k = hsh(np.floor(((th - (P[:, 1] + .92) / (1.22 / n) * .30) / TAU * 6) % 6), np.floor(P[:, 1] * 9), 2)
        o.c[:] = mix(tile(DEEP, o.n), CORE, np.clip(.15 + .6 * k + .5 * (fbm(P, 24, 2) - .5), 0, 1)); tw = wrap((th - (P[:, 1] + .92) * 26.4) * 6) / 6
        o.put(ss(.006, .002, np.abs(tw) * .036), c=EDGE, r=.1); o.put(ss(.004, .0018, np.abs(wrap(th - (P[:, 1]) * 14)) * .036), c=CYAN, g=.8)
    p = loft(rings, 'ice', lo=(2, (0, 2, 4)), deco=shaft, sharp=25, boost=1.25); m.add(p)
    for ph in (0, math.pi):
        yy = np.linspace(-.86, .28, 66); th = (yy + .86) * 21 + ph; rr = .047 + .004 * np.sin(yy * 40)
        C = np.c_[rr * np.cos(th), yy, rr * np.sin(th)]; C[[0, -1]] *= (.8, 1, .8)
        m.add(bead(C, .0085, seg=5, up=(0, 1, 0), lo=(5, range(0, 5, 2))))
        for y0 in (-.62, -.30, .02):      # ขอเกี่ยวน้ำแข็งบนลายพัน
            a0 = (y0 + .86) * 21 + ph; d = A(math.cos(a0), 0, math.sin(a0)); m.add(crystal(A(0, y0, 0) + d * .04, A(0, y0 - .075, 0) + d * .082, .012, int(y0 * 100) + 120, prof=((0, .8), (.3, 1), (1, 0)), cham=0, lo=False, vein=0))
    for y0, rr in ((-.90, .056), (-.30, .050), (.26, .050)):
        m.add(ring_((0, y0, 0), Y, .028, rr, .045, seg=12, lo=6))
    # หาง: หนามแหลม
    m.add(revolve([(0, -.075), (.028, -.075), (.050, -.02), (.058, .03), (.040, .045), (0, .045)], 10, 'silver', (fy, A(0, -.955, 0)), lo=5, w=[0, 0, 1, 1, .2, 0]))
    m.add(crystal((0, -.99, 0), (0, -1.15, 0), .038, 41, prof=((0, .7), (.3, 1), (1, 0)), side=X))
    for i in range(4):
        a = TAU * i / 4; d = A(math.cos(a), 0, math.sin(a)); l = 1. if i % 2 == 0 else .72
        m.add(crystal(A(0, -.93, 0) + d * .035, A(0, -.93 - .19 * l, 0) + d * (.035 + .095 * l), .024, 43 + i, flat=.55, side=np.cross(d, Y), prof=((0, .7), (.3, 1), (1, 0))))
    # origin ที่จุดศูนย์มวลโดยประมาณ (หัวหนักกว่า)
    for q in m.parts: q.deco = shifted(q.deco, A(0, .06, 0)); q.xf(t=(0, -.06, 0))
    return md
def shifted(f, d):      # ลายคำนวณในพิกัดก่อนเลื่อน
    if f is None: return None
    def g(o):
        P = o.D['P']; o.D['P'] = P + d; f(o); o.D['P'] = P
    return g

# ================= 2 เข็มน้ำแข็ง =================
def needle():
    md = Model('needle', (1200, 300), boost=2.6); m = md.piece()
    def tipc(o, t, x, y):
        o.put(ss(.66, .94, t), c=lin(.95, 1., 1.), g=.95); o.put(ss(.0035, .0012, np.abs(x)) * ss(.2, .35, t), c=CYAN, g=.75)
    m.add(crystal((0, -.165, 0), (0, .185, 0), .030, 5, side=X, flat=.75, prof=((0, 0), (.16, .72), (.38, 1.), (.62, .62), (1, 0)), jit=.4, off=.1, vein=0, core=tipc, boost=1.2, lo=False))
    q = crystal((0, -.165, 0), (0, .185, 0), .030, 5, side=X, flat=.75, prof=((0, 0), (.16, .72), (.38, 1.), (.62, .62), (1, 0)), jit=.4, off=.1, cham=0); m.parts[-1].lo = q.lo
    for i, (a, y0, s) in enumerate(((math.pi * .06, -.045, 1.), (math.pi * .86, -.075, .9), (-math.pi * .5, -.06, .75))):
        d = A(math.cos(a), 0, math.sin(a)); m.add(crystal(A(0, y0, 0) + d * .014, A(0, y0 - .095 * s, 0) + d * (.014 + .060 * s), .0135 * s, 50 + i, flat=.55, side=np.cross(d, Y), prof=((0, .55), (.35, 1), (1, 0)), cham=0, vein=0))
    return md

# ================= 3 ดาวเกล็ดหิมะ =================
def froststar():
    md = Model('froststar', (6000, 1500), boost=1.5); m = md.piece()
    AP = ((0, .50), (.22, .46), (.66, 1.), (1, 0))
    for i in range(6):
        a = TAU * i / 6 + math.pi / 2; d = A(math.cos(a), math.sin(a), 0); s = A(-d[1], d[0], 0); r0, r1 = .07, .50; hw, fl = .075, .46
        def midrib(o, t, x, y): o.put(ss(.0038, .0018, np.abs(x)) * ss(.55, .65, t) * ss(.95, .85, t), c=lin(.93, 1., 1.), g=.9)
        m.add(crystal(d * r0, d * r1, hw, 100 + i, flat=fl, side=s, prof=AP, jit=.22, off=.12, core=midrib, vein=.8))
        for t, ln, w in ((.36, .165, .034), (.60, .12, .027)):
            for k in (1, -1):
                b = a + k * math.radians(58); e = A(math.cos(b), math.sin(b), 0); p0 = d * (r0 + (r1 - r0) * t)
                m.add(crystal(p0, p0 + e * ln, w, 110 + i * 4 + int(t * 10) + k, flat=.44, side=(-e[1], e[0], 0), prof=((0, .45), (.62, 1.), (1, 0)), jit=.4, cham=.14, vein=.7))
        # สันเงินหน้า-หลัง
        for sg in (1, -1):
            ts = np.array([0, .12, .30, .50, .66]); zz = .866 * hw * fl * interp(ts, AP) + .002
            C = np.array([d * (r0 + (r1 - r0) * t) + Z * sg * z for t, z in zip(ts, zz)]); C = np.vstack([C, d * (r0 + (r1 - r0) * .80) + Z * sg * .025])
            m.add(tube(C, [.017, .010, .012, .013, .017, 0], 'silver', 6, flat=.55, up=(0, 0, sg), lo=(2, (0, 2, 4)) if sg > 0 else None, w=[.2, .2, .2, .4, .8, 1]))
            for t in (.36, .60):
                c = d * (r0 + (r1 - r0) * t) + Z * sg * (.866 * hw * fl * float(interp(t, AP)) + .006)
                m.add(tube([c - s * .028 - d * .016, c + d * .016, c + s * .028 - d * .016], [0, .009, 0], 'silver', 4, flat=.6, lo=None))
        b = a + TAU / 12; e = A(math.cos(b), math.sin(b), 0); m.add(crystal(e * .07, e * .245, .026, 140 + i, flat=.5, side=(-e[1], e[0], 0), prof=((0, .6), (.55, 1), (1, 0))))
    def hub(o):
        uv = o.D['P'][:, :2]; inlay(o, lines(uv, star_lines(.07, False), .003), .6)
    m.add(revolve([(0, -.050), (.072, -.050), (.096, -.030), (.096, .030), (.072, .050), (0, .050)], 6, 'silver', (np.eye(3), A(0, 0, 0)), lo=6, w=[0, 1, .3, .3, 1, 0], sharp=25, a0=math.pi / 2, deco=hub))
    m.add(gem((0, 0, -.052), (0, 0, -1), .045))
    # วงใน (หมุนสวน)
    r = md.piece('ring')
    def arches(o):
        P = o.D['P']; rad = np.hypot(P[:, 0], P[:, 1]); th = np.arctan2(P[:, 1], P[:, 0]); top = ss(.3, .7, np.abs(o.D['N'][:, 2]))
        u = ((th / TAU * 12) % 1 - .5) * (TAU * .172 / 12); uv = np.stack([u, rad - .150], 1)
        band = ss(.150, .153, rad) * ss(.196, .193, rad) * top; o.put(band, c=DEEP * .55, g=0)
        k = np.maximum(lines(uv, [arch_line(.022, .050, 8, 2.8), arch_line(.009, .028, 8, 2.8)], .0021), lines(uv, [np.array([(-.045, .0), (.045, .0)])], .0026))
        inlay(o, k * top, .7, lin(.70, .94, 1.)); engrave(o, ss(.0030, .0016, np.abs(rad - .198)) * top)
    r.add(ring_((0, 0, .066), Z, .140, .205, .026, seg=24, lo=20, deco=arches, boost=1.4))
    for i in range(6):
        a = TAU * i / 6 + math.pi / 2; d = A(math.cos(a), math.sin(a), 0)
        r.add(tube([d * .03 + Z * .066, d * .09 + Z * .072, d * .146 + Z * .066], [.011, .006, .010], 'silver', 5, lo=(2, (0, 2, 3))))
        r.add(crystal(d * .195 + Z * .066, d * .252 + Z * .066, .017, 160 + i, flat=.6, side=(-d[1], d[0], 0), prof=((0, .7), (.3, 1), (1, 0)), cham=0, vein=0))
    r.add(ring_((0, 0, .072), Z, .030, .058, .030, seg=12, lo=6)); r.add(gem((0, 0, .080), Z, .040, .042))
    return md

# ================= 4 แกนน้ำแข็ง =================
def icecore():
    md = Model('icecore', (6000, 1500), boost=2.0); c = md.piece('core')
    for lod, sub in ((0, 3), (1, 2)):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); V = np.array([v.co[:] for v in b.verts]); F = np.array([[v.index for v in f.verts] for f in b.faces]); b.free()
        V = V * (.118 + .034 * (ns(V, 2.6, 4) - .5) + .016 * (hsh(*np.round(V.T * 50)) - .5))[:, None]; F = outward(V, F)
        if lod: p.lo = (V, F)
        else:
            def veins(o):
                P = o.D['P']; e, idc = cells(P + .02 * (ns(P, 18, 3)[:, None] - .5), 17, 6); v = fbm(P, 16, 8)
                o.c[:] = mix(tile(DEEP, o.n), MIDB * 1.2, np.clip(idc + v - .5, 0, 1)); o.g[:] = .1
                o.put(ss(.15, .03, e), c=CYAN, g=.7); o.put(ss(.055, .012, e), c=lin(.93, 1., 1.), g=1.)
            p = Part(V, F, 'ice', sharp=12, deco=veins, boost=1.1)
    c.add(p)
    rng = np.random.default_rng(8)
    dirs = [nrm(A(*d)) for d in ((.15, .95, .28), (-.85, .42, .30), (.80, .30, -.55), (-.25, .35, -.90), (.92, -.12, .38), (-.78, -.40, -.45), (.05, -.30, .95), (.02, -1., -.12))]
    for i, d in enumerate(dirs):
        p = md.piece(f's{i + 1}'); _, u, v = basis(d); back = ss(.2, -1., d[1]); Ln = .140 + .025 * rng.random() + .215 * back; rr = .044 + .008 * rng.random()
        def inner(o):      # ด้านในที่หันเข้าแกนเรือง
            P = o.D['P']; rad = np.linalg.norm(P, axis=1); inn = ss(.1, -.5, (o.D['N'] * P).sum(1) / rad)
            k = ss(.175, .132, rad) * (.35 + .65 * inn); e, idc = cells(P + .012 * (ns(P, 30, 3)[:, None] - .5), 34, 9)
            o.put(k, c=mix(tile(DEEP, o.n), MIDB, idc), g=.12); o.put(k * ss(.20, .05, e), c=CYAN, g=.7); o.put(k * ss(.08, .02, e), c=lin(.93, 1., 1.), g=1.)
        lean = nrm(d * 1. + A(0, -1, 0) * (.55 * back + .12)) if i != 7 else d
        parts = [crystal(d * .128, d * .128 + lean * Ln, rr, 200 + i * 5, prof=((0, .55), (.2, .9), (.68, 1.), (1, 0)), vein=.9, dk=.05)]
        for k in range(3 + (i % 3 != 1)):
            a = k * 1.75 + i * 1.3; off = u * math.cos(a) + v * math.sin(a); b0 = d * .130 + off * .036; dd = nrm(lean + off * .5)
            parts.append(crystal(b0, b0 + dd * Ln * (.70 - .09 * k), rr * (.68 - .07 * k), 201 + i * 5 + k, prof=((0, .65), (.66, 1.), (1, 0)), vein=.7 if k == 0 else 0))
        for q in parts:
            f0 = q.deco
            q.deco = lambda o, f0=f0: (f0(o), inner(o))
        p.add(parts); allv = np.concatenate([q.V for q in parts]); p.origin = (allv.max(0) + allv.min(0)) / 2
    return md

# ================= 5 เคียว =================
def runes(o):      # เส้นอักขระฟ้าตามด้าม (สองข้าง ±X) + ขีดบั้ง
    P = o.D['P']; x = np.abs(P[:, 0]); y = P[:, 1]; z = P[:, 2]; side = ss(.6, .85, np.abs(o.D['N'][:, 0]))
    u = (z % .13) - .065
    k = np.maximum(ss(.011, .006, np.abs(y)), ss(.009, .005, np.abs(np.abs(u) - np.abs(y) * .9 - .012)) * ss(.040, .032, np.abs(y)))
    o.put(k * side, c=lin(.62, .95, 1.), g=.95)
def bend(z):      # ด้ามโค้งตัว S เบาๆ · ศูนย์ที่ด้ามจับและหัวเคียว
    return .085 * np.sin(math.pi * z / .95) * (1 - ss(.55, .92, z))
def bent(q):
    q.V[:, 1] += bend(q.V[:, 2])
    if q.lo is not None: q.lo[0][:, 1] += bend(q.lo[0][:, 2])
    f = q.deco
    if f:
        def g(o, f=f):
            P = o.D['P']; Q = P.copy(); Q[:, 1] -= bend(P[:, 2]); o.D['P'] = Q; f(o); o.D['P'] = P
        q.deco = g
def vert_joint(z, s=1.):      # ข้อกระดูกสันหลัง
    prof = [(0, -.062), (.034, -.062), (.050, -.047), (.036, -.024), (.033, .008), (.046, .030), (.053, .048), (.034, .062), (0, .062)]
    out = [revolve([(r * s, h) for r, h in prof], 8, 'staff', (np.eye(3), A(0, 0, z)), lo=4, w=[0, .3, 1, 0, 0, .5, 1, 0, 0], sharp=40, deco=runes)]
    out.append(tube([(0, -.028 * s, z + .012), (0, -.070 * s, z + .022), (0, -.098 * s, z - .016)], [.017 * s, .012 * s, 0], 'staff', 5, lo=(2, range(0, 5, 2)), w=[0, .6, 1]))
    return out
def blade_paint(o):
    st = o.D['st']; s, v = st[:, 0], st[:, 1]; P = o.D['P']; uv = np.stack([s, v * .24], 1); rng = np.random.default_rng(3)
    tone = fbm(P, 9, 14); o.c[:] = mix(mix(tile(DEEP, o.n), MIDB, ss(.15, .55, tone + .25 * (1 - v) - .1)), CORE, ss(.55, .8, tone + .45 * ss(.6, .1, v)))
    o.put(ss(.52, .62, v) * ss(1., .7, v) * .5, c=DEEP * .8)
    for i in range(13):      # ระนาบร้าว
        p = A(.1 + i * .135 + rng.uniform(-.04, .04), rng.uniform(.02, .2)); a = rng.uniform(.5, 1.3) * (1 if i % 3 else -1); n = A(math.cos(a), math.sin(a)); d = (uv - p) @ n; tg = (uv - p) @ A(-n[1], n[0]); m = ss(.13, .07, np.abs(tg))
        o.put(ss(.055, .0, d) * (d > 0) * m * .75, c=lin(.72, .92, 1.), r=.22); o.put(ss(.0035, .0015, np.abs(d)) * m, c=EDGE, g=.2)
    o.put(ss(.006, .002, np.abs(v - .68) * .24), c=EDGE, r=.1)
    vein = .46 + .07 * np.sin(s * 11) + .04 * np.sin(s * 29 + 2); d = np.abs(v - vein) * .24
    br = np.where(((s * 2.6) % 1 < .3), np.abs(v - vein - ((s * 2.6) % 1) * .8) * .24, 9); d = np.minimum(d, br); fade = ss(1.75, 1.2, s)
    o.put(ss(.011, .003, d) * fade * .3, c=CYAN); o.put(ss(.0036, .0016, d) * fade, c=lin(.80, .96, 1.), g=.75)
    k = ss(.22, .08, v + .05 * (ns(P, 13, 4) - .5)); o.put(k, c=CYAN, g=.8); o.put(ss(.10, .03, v), c=lin(.96, 1., 1.), g=1.)
def scythe_blade():
    S = spline([(0, -.02, 1.15), (0, .42, 1.36), (0, .92, 1.26), (0, 1.30, .93), (0, 1.52, .24)], 40)
    E = spline([(0, .02, .74), (0, .40, .90), (0, .80, .83), (0, 1.16, .58), (0, 1.52, .24)], 40)
    V_ = np.array([0, .22, .50, .68, 1.]); TH = np.array([.0015, .016, .010, .034, .013])
    def make(idx, sec):
        rings, st, es = [], [], []; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff((S + E) / 2, axis=0), axis=1))]
        for k, i in enumerate(idx):
            t = i / 40; th = TH * (1 - .6 * t)
            if k == len(idx) - 1: rings.append(S[-1][None]); st.append([(L[i], .5)]); es.append(np.zeros(1) + .5); continue
            pts = [E[i] + (S[i] - E[i]) * V_[j] for j in range(5)]; loop = [(j, 1) for j in sec] + [(j, -1) for j in sec[::-1] if j]
            jag = .006 * (hsh(k, 3) - .5)
            rings.append(np.array([pts[j] + X * sg * th[j] * (0 if j == 0 else 1) + Z * (jag if j in (2, 3) else 0) for j, sg in loop])); st.append([(L[i], V_[j]) for j, _ in loop]); es.append(np.zeros(len(loop)))
        V, F = _loft(rings, True); return V, outward(V, F), np.concatenate([np.array(s) for s in st])
    V, F, st = make([0, 3, 7, 10, 14, 18, 21, 25, 29, 32, 35, 38, 40], [0, 1, 2, 3, 4]); lv, lf, _ = make([0, 7, 14, 21, 29, 35, 40], [0, 2, 3, 4])
    p = Part(V, F, 'ice', st=st, lo=(lv, lf), deco=blade_paint, sharp=20, boost=1.25)
    return p, S, E
def scythe():
    md = Model('scythe', (6000, 1500), boost=1.0); m = md.piece()
    # ด้าม
    zs = [-1.72, -1.30, -.88, -.45, -.20, .20, .45, .70, .92]
    m.add(tube([(0, 0, z) for z in np.linspace(-1.74, 1.0, 25)], .064, 'staff', 8, up=Y, lo=(4, range(0, 8, 2)), deco=runes))
    for z in (-1.52, -1.09, -.66, .34, .58, .81):
        m.add(vert_joint(z, 1.55 if z < 0 else 1.65))
    for z in (-1.72, -1.30, -.88, -.45, .20, .46, .70):
        m.add(ring_((0, 0, z), Z, .048, .092, .040, seg=10, lo=5))
    # ด้ามจับ: เงินลายซุ้มแหลม
    def grip(o):
        P = o.D['P']; th = np.arctan2(P[:, 1], P[:, 0]); u = ((th / TAU * 6) % 1 - .5) * (TAU * .060 / 6); uv = np.stack([u, P[:, 2] + .17], 1)
        k = np.maximum(lines(uv, [arch_line(.015, .085)], .0028), lines(uv - (0, .125), [c for c in star_lines(.02, False)], .0025))
        uv2 = np.stack([u, .17 - P[:, 2]], 1); k = np.maximum(k, lines(uv2, [arch_line(.015, .085)], .0028)); inlay(o, k, .55)
    m.add(revolve([(0, -.21), (.067, -.21), (.080, -.185), (.060, -.165), (.060, .165), (.080, .185), (.067, .21), (0, .21)], 12, 'silver', (np.eye(3), A(0, 0, 0)), lo=6, w=[0, .5, 1, 0, 0, 1, .5, 0], deco=grip, boost=1.3))
    # ปลายด้าม
    m.add(revolve([(0, -.07), (.042, -.07), (.092, .0), (.064, .05), (0, .05)], 8, 'silver', (np.eye(3), A(0, 0, -1.76)), lo=4, w=[0, .3, 1, .3, 0], sharp=30))
    m.add(crystal((0, 0, -1.80), (0, 0, -2.0), .045, 301, prof=((0, .75), (.3, 1), (1, 0)), side=X))
    for i, a in enumerate((math.pi / 2, -math.pi / 2)):
        d = A(math.cos(a), math.sin(a), 0); m.add(crystal(A(0, 0, -1.75) + d * .035, A(0, 0, -1.90) + d * .12, .025, 302 + i, side=np.cross(d, Z), flat=.6, prof=((0, .7), (.3, 1), (1, 0))))
    for q in m.parts: bent(q)
    # ใบมีด + หนามหลัง
    blade, S, E = scythe_blade(); m.add(blade)
    for k, (i, l) in enumerate(((7, .20), (12, .26), (17, .19), (22, .21), (26, .15), (30, .14), (34, .09))):
        t = nrm(S[i + 1] - S[i - 1]); n = A(0, -t[2], t[1]); n = n if n @ (S[i] - E[i]) > 0 else -n; b = S[i] - n * .025
        m.add(crystal(b, b + nrm(n * .8 - t * .75) * l, .022 + .05 * l, 320 + k, flat=.55, side=X, prof=((0, .7), (.25, 1), (1, 0)), vein=0))
    m.add(bead(S[1:35:3] + A(0, 0, .004), .014, seg=6, up=X, lo=(3, range(0, 6, 2))))
    # ข้อต่อ: ปลอก มงกุฎเหมันต์ อัญมณี
    c = A(0, 0, 1.02)
    def collar(o):
        P = o.D['P']; th = np.arctan2(P[:, 1], P[:, 0]); u = ((th / TAU * 8) % 1 - .5) * (TAU * .085 / 8); uv = np.stack([u, P[:, 2] - .90], 1)
        inlay(o, lines(uv, [arch_line(.026, .10), arch_line(.010, .055)], .0032), .7); engrave(o, ss(.004, .002, np.abs(P[:, 2] - 1.14)) + ss(.004, .002, np.abs(P[:, 2] - .885)))
    m.add(revolve([(0, -.19), (.070, -.19), (.092, -.14), (.096, -.12), (.082, .10), (.108, .13), (.104, .175), (.060, .19), (0, .19)], 12, 'silver', (np.eye(3), c), lo=6, w=[0, 0, 1, .3, .3, 1, 1, 0, 0], deco=collar, boost=1.3))
    for k, (a, l) in enumerate(((-1.57, .25), (-.55, .17), (.6, .10), (2.55, .17), (3.65, .12), (1.57, .08))):      # มงกุฎ: แฉกหลังสูงสุด
        d = A(math.cos(a), math.sin(a), 0); b = c + d * .08 + Z * .15
        m.add(crystal(b, b + nrm(d * .45 + Z) * l * 1.3, .028 + .07 * l, 340 + k, side=np.cross(d, Z), flat=.6, prof=((0, .7), (.45, 1), (1, 0))))
    m.add(crystal(c + Z * .17, c + Z * .46 + Y * -.04, .045, 350, prof=((0, .7), (.55, 1), (1, 0))))
    for s in (1, -1):
        m.add(star_slab((s * .100, 0, 1.01), (s, 0, 0), .15, .020, .005)); m.add(gem((s * .118, 0, 1.01), (s, 0, 0), .048))
    # เขี้ยวถ่วงหลัง
    m.add(crystal((0, -.05, 1.04), (0, -.46, .87), .062, 360, flat=.55, side=X, prof=((0, .7), (.25, 1), (.6, .55), (1, 0))))
    m.add(crystal((0, -.05, 1.10), (0, -.27, 1.20), .030, 361, flat=.6, side=X, prof=((0, .7), (.3, 1), (1, 0))))
    # หยาดน้ำแข็งห้อย
    k = 0
    for y, z, l, r in ((-.15, .97, .17, .017), (-.27, .93, .11, .013), (.085, .90, .24, .020), (.17, .91, .11, .014), (0.0, .85, .10, .018), (-.07, .86, .15, .013)):
        k += 1; m.add(crystal((0, y, z + .02), (0, y, z - l), r, 370 + k, prof=((0, .8), (.2, 1), (1, 0)), cham=0, side=X, vein=0, tipw=1.2, lo=l > .14))
    return rescale(md, .91, .91, .91)

# ================= 6 กระจกซุ้มโกธิก =================
AW, SP_, AK = .70, 2.12, 1.6      # ครึ่งกว้างช่องกระจก, ความสูงจุดตั้งโค้ง
APEX = SP_ + AW * math.sqrt(AK * AK - (AK - 1) ** 2)
def arch_path(z0, n=12, aw=AW):      # เส้นขอบในของกรอบ (x, z) ซ้าย→ยอด→ขวา
    R = aw * AK; th = np.linspace(0, math.acos((R - aw) / R), n + 1); right = np.c_[aw - R + R * np.cos(th), SP_ + R * np.sin(th)]; right[-1, 0] = 0
    left = right * (-1, 1); zz = np.linspace(z0, SP_, 5)[:-1]
    return np.vstack([np.c_[np.full(4, -aw), zz], left, right[::-1][1:], np.c_[np.full(4, aw), zz[::-1]]])
def path_frames(P):      # แนวตั้งฉากออกนอก (พร้อมมุมตัด) ต่อจุด
    e = nrm(np.diff(P, axis=0)); ne = np.c_[-e[:, 1], e[:, 0]]; n = np.vstack([ne[:1], ne[:-1] + ne[1:], ne[-1:]]); n[1:-1] /= np.maximum(1 + (ne[:-1] * ne[1:]).sum(1), .4)[:, None]; return n
def sweep_frame(P, sec, lsec, cls, deco=None, boost=1.):
    n = path_frames(P); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    def make(sec, idx):
        rings = [np.array([(P[i, 0] + n[i, 0] * o, y, P[i, 1] + n[i, 1] * o) for o, y in sec]) for i in idx]; V, F = _loft(rings, True); return V, outward(V, F)
    V, F = make(sec, range(len(P))); st = np.array([(L[i], o) for i in range(len(P)) for o, _ in sec])
    idx = sorted(set(list(range(0, 4, 4)) + list(range(4, len(P) - 4, 3)) + [len(P) // 2, len(P) - 5, len(P) - 1])); lv, lf = make(lsec, idx)
    w = np.tile([1. if abs(y) > .06 else .2 for _, y in sec], len(P))
    return Part(V, F, cls, w=w, st=st, lo=(lv, lf), deco=deco, boost=boost, sharp=40)
def ferns(seed=4):      # เฟิร์นน้ำแข็งเลื้อยจากมุมกระจก
    rng = np.random.default_rng(seed); out = []
    def grow(p, a, ln, depth):
        pts = [p]; n = 7
        for i in range(n):
            a += rng.uniform(-.08, .16) * (1 if depth % 2 else -1); p = p + A(math.cos(a), math.sin(a)) * ln / n; pts.append(p)
            if depth < 2 and i in (1, 2, 3, 4, 5):
                for s in (1, -1): grow(p, a + s * rng.uniform(.7, 1.0), ln * (.40 - .045 * i), depth + 1)
        out.append((np.array(pts), depth))
    for x, z, a, ln in ((-AW, .42, .9, .80), (-AW, .42, 1.45, .62), (-AW, .42, .25, .55), (AW, .42, 2.3, .66), (AW, .42, 1.75, .45), (AW, 2.0, -2.2, .55), (-AW, 2.15, -.75, .36), (AW, .42, 2.95, .35)):
        grow(A(x, z), a, ln, 0)
    return out
def mirror():
    md = Model('mirror', (6000, 1500), boost=.62); m = md.piece(); z0 = .34
    P = arch_path(z0, 13)
    sec = [(-.012, -.048), (-.012, .048), (.018, .085), (.048, .085), (.066, .058), (.150, .058), (.168, .098), (.200, .098), (.224, .066), (.224, -.066), (.200, -.098), (.168, -.098), (.150, -.058), (.066, -.058), (.048, -.085), (.018, -.085)]
    lsec = [(-.012, -.05), (-.012, .08), (.224, .08), (.224, -.08)]
    def band(o):
        st = o.D['st']; s, off = st[:, 0], st[:, 1]; front = ss(.5, .9, np.abs(o.D['N'][:, 1])); per = .19
        u = (s % per) - per / 2; uv = np.stack([u, off - .072], 1)
        k = lines(uv, [arch_line(.050, .070), arch_line(.026, .045)], .0055)
        uv2 = np.stack([((s + per / 2) % per) - per / 2, off - .108], 1); k = np.maximum(k, lines(uv2, star_lines(.030, False), .0048))
        inlay(o, k * front * (off > .066) * (off < .150), .28, MIDB)
        engrave(o, (ss(.006, .003, np.abs(off - .076)) + ss(.006, .003, np.abs(off - .140))) * front)
    m.add(sweep_frame(P, sec, lsec, 'silver', band, boost=1.25))
    # ใบประดับผลึกตามซุ้ม (crockets)
    n = path_frames(P); i0 = 5; i1 = len(P) - 6
    for k, i in enumerate(range(5, len(P) - 4, 3)):
        if abs(P[i, 0]) < .12: continue
        nv = nrm(A(n[i, 0], 0, n[i, 1])); b = A(P[i, 0], 0, P[i, 1]) + nv * .20; up = nrm(nv * .55 + Z * .85); tip = b + up * .20
        m.add(tube([b - nv * .02, b + nv * .075 + Z * .03, b + nv * .085 + Z * .11, b + nv * .045 + Z * .145], [.030, .027, .017, 0], 'silver', 6, up=Y, lo=None))
        m.add(crystal(b + nv * .055 + Z * .05, b + nv * .17 + Z * .16, .032, 400 + k, side=Y, flat=.7, prof=((0, .6), (.45, 1), (1, 0)), vein=.8))
    # ยอด: จานดาวหิมะ + อัญมณี + ยอดผลึก
    ay = APEX + .045
    m.add(ring_((0, 0, ay + .01), Y, .15, .215, .150, seg=20, lo=8))
    for s in (1, -1):
        m.add(star_slab((0, s * .055, ay + .01), (0, s, 0), .245, .036, .009, inner=.26)); m.add(gem((0, s * .095, ay + .01), (0, s, 0), .062))
    m.add(revolve([(0, -.11), (.030, -.11), (.062, -.04), (.040, .02), (0, .02)], 8, 'silver', (np.eye(3), A(0, 0, ay + .28)), lo=4, w=[0, .3, 1, .3, 0]))
    m.add(crystal((0, 0, ay + .28), (0, 0, 3.66), .055, 420, side=X, prof=((0, .6), (.4, 1), (1, 0))))
    # ลายฉลุน้ำแข็งในหัวซุ้ม
    def tr(pts, r=.020, seg=6, lo=(5, range(0, 6, 2))): m.add(bead([(x, .020, z) for x, z in pts], r, seg=seg, up=Y, lo=lo))
    for s in (1, -1):
        a = arch_line(AW / 2, .50, 8, 1.6) + (s * (AW / 2 + .006), SP_ - .16); tr(a[1:-1])
        a = arch_line(AW / 4, .23, 5, 1.6) + (s * AW / 2, SP_ - .16); tr(a[1:-1], .011, 5, None)
    th = np.linspace(0, TAU, 19); cz = SP_ + .52; tr(np.c_[.215 * np.cos(th), cz + .215 * np.sin(th)], .019, lo=(1, range(0, 6, 2)))
    for i in range(6):
        a = TAU * i / 6 + math.pi / 2; d = A(math.cos(a), 0, math.sin(a)); c0 = A(0, .022, cz)
        m.add(crystal(c0 + d * .025, c0 + d * .215, .028, 430 + i, side=Y, flat=.8, prof=((0, .5), (.6, 1), (1, 0)), vein=0, tipw=1.2, lo=False))
    m.add(gem((0, .040, cz), Y, .042))
    tr([(0, cz + .21), (0, APEX + .01)], .018)
    # หยาดน้ำแข็งใต้จุดตั้งโค้งของลายฉลุ
    for k, (x, l) in enumerate(((-.62, .13), (-.50, .08), (0, .22), (.08, .11), (.55, .10), (.63, .17))):
        zz = SP_ - .15; m.add(crystal((x, .02, zz + .015), (x, .02, zz - l), .018, 440 + k, side=X, prof=((0, .8), (.2, 1), (1, 0)), cham=0, vein=0, tipw=1.3, lo=l > .12))
    # เสาคู่
    def col(o):
        P = o.D['P']; ax = np.sign(P[:, 0]) * .985; th = np.arctan2(P[:, 1], P[:, 0] - ax); tw = wrap((th - P[:, 2] * 9 * np.sign(P[:, 0])) * 3) / 3
        inlay(o, ss(.007, .003, np.abs(tw) * .055) * ss(.55, .65, P[:, 2]) * ss(1.95, 1.85, P[:, 2]), .55)
    for s in (1, -1):
        x = s * .985
        m.add(revolve([(0, .28), (.105, .28), (.105, .36), (.070, .40), (.088, .45), (.055, .50), (.055, 1.18), (.082, 1.22), (.055, 1.26), (.055, 1.98), (.072, 2.02), (.100, 2.16), (.110, 2.22), (.070, 2.26), (.070, 2.42), (.092, 2.45), (0, 2.45)], 8, 'silver', (np.eye(3), A(x, 0, 0)), lo=4, w=[0, .3, 1, 0, 1, 0, 0, 1, 0, 0, .2, 1, 1, 0, 0, 1, 0], deco=col, sharp=35))
        m.add(revolve([(0, 2.44), (.075, 2.45), (.040, 2.62), (0, 2.90)], 6, 'silver', (np.eye(3), A(x, 0, 0)), lo=4, w=[0, 1, .4, 1], sharp=30))
        m.add(crystal((x, 0, 2.70), (x, 0, 3.07), .045, 450 + s, side=X, lo=True, prof=((0, .4), (.35, 1), (1, 0))))
        for k in range(4):
            a = TAU * k / 4; d = A(math.cos(a), math.sin(a), 0); b = A(x, 0, 2.44) + d * .065; m.add(crystal(b, b + d * .045 + Z * .24, .022, 460 + k, side=np.cross(d, Z), prof=((0, .7), (.45, 1), (1, 0)), cham=0, vein=0, lo=False))
        for k, z in enumerate((2.14, .9, 1.7)):      # ค้ำยันไปกรอบ
            m.add(tube([(s * .93, 0, z), (s * .86, 0, z + .04), (s * .80, 0, z)], [.028, .020, .028], 'silver', 6, up=Y, lo=(2, range(0, 6, 2))))
    # ฐาน
    def plinth(o):
        P = o.D['P']; front = ss(.6, .9, np.abs(o.D['N'][:, 1])); u = (P[:, 0] % .26) - .13; uv = np.stack([u, P[:, 2] - .135], 1)
        inlay(o, lines(uv, [arch_line(.060, .125), arch_line(.030, .078)], .0060) * front, .28, MIDB)
    for zc, hw, hd, h, dc in ((.055, 1.16, .30, .11, None), (.20, 1.10, .23, .18, plinth), (.32, 1.15, .27, .07, None)):
        c = .05; o_ = [(-hw, -h / 2 + c), (-hw + c, -h / 2), (hw - c, -h / 2), (hw, -h / 2 + c), (hw, h / 2 - c), (hw - c, h / 2), (-hw + c, h / 2), (-hw, h / 2 - c)]
        q = slab(o_, hd * 2, .022, 'silver', (np.stack([X, Z, -Y], 1), A(0, 0, zc)), lostep=1, deco=dc, boost=1.1); m.add(q)
        bv = np.array([(x, y, z_) for z_ in (zc - h / 2, zc + h / 2) for y in (-hd, hd) for x in (-hw, hw)])      # ตัวเบา = กล่อง 12 หน้า
        bf = np.array([(0, 2, 3), (0, 3, 1), (4, 5, 7), (4, 7, 6), (0, 1, 5), (0, 5, 4), (2, 6, 7), (2, 7, 3), (0, 4, 6), (0, 6, 2), (1, 3, 7), (1, 7, 5)]); q.lo = (bv, outward(bv, bf))
    k = 0
    for s in (1, -1):
        for dx, dy, tx, l, r in ((1.02, .22, .10, .42, .065), (.90, .28, -.03, .25, .045), (1.12, .12, .16, .28, .045), (.78, .27, -.06, .15, .032), (1.0, -.22, .08, .30, .050)):
            k += 1; b = A(s * dx, dy, .06); m.add(crystal(b, b + A(s * tx, dy * .35, l), r, 470 + k, side=X, prof=((0, .8), (.62, 1), (1, 0)), lo=l > .2))
    # บานกระจก
    pn = md.piece('pane', (0, 0, 1.6)); pn.mat = 'thin_pane'
    pp = arch_path(.33, 12, AW + .004); outline = pp[::-1]
    FE = ferns()
    def pane(o):
        P = o.D['P']; uv = P[:, [0, 2]]; dx = np.clip((AW - np.abs(P[:, 0])) / AW, 0, 1); v = fbm(P, 2.2, 31)
        g = np.clip(ss(.3, 3.2, P[:, 2]) * .7 + (v - .5) * .5, 0, 1); o.c[:] = mix(tile(DEEP * .55, o.n), MIDB * .95, g); o.r[:] = .07; o.m[:] = .1
        for x0, z0_, ang, w in ((-.2, .9, 1.0, .10), (.15, 1.5, 1.0, .035), (.3, 2.3, 1.0, .07)):      # ระนาบน้ำแข็งภายใน
            n = A(math.cos(ang + 1.25), math.sin(ang + 1.25)); d = (uv - A(x0, z0_)) @ n; o.put(ss(w, 0, d) * (d > 0) * ss(.3, .65, v) * .5, c=CORE, r=.1)
        edge = np.minimum(AW - np.abs(P[:, 0]), P[:, 2] - .33); edge = np.minimum(edge, np.where(P[:, 2] > SP_, AW * AK - np.hypot(np.abs(P[:, 0]) + AW * (AK - 1), P[:, 2] - SP_), 9.))
        corner = np.maximum(ss(.95, .1, np.hypot(np.abs(P[:, 0]) - AW, P[:, 2] - .33)), ss(.55, .05, np.hypot(np.abs(P[:, 0]) - AW, P[:, 2] - SP_)))
        fr = ss(.10, .0, edge - .09 * (fbm(P, 9, 2) - .5) - .09 * corner); o.put(fr * .85, c=FROST, r=.6)
        o.put(corner * ss(.45, .7, fbm(P, 16, 7)) * .5, c=lin(.66, .84, .98), r=.45)
        for pts, depth in FE:
            w = (.0085, .0058, .0042)[depth]; k = stroke(uv, pts, w); o.put(k * (1 - .15 * depth), c=FROST, r=.6, g=.22 if depth == 0 else 0)
    q = slab(outline, .045, .016, 'ice', (np.stack([X, Z, -Y], 1), A(0, -.026, 0)), lostep=2, deco=pane, boost=1.15); q.w[:] = 0; pn.add(q)
    return rescale(md, .862, .9, .929)

# ================= 7 กลุ่มผลึก =================
def cluster():
    md = Model('cluster', (6000, 1500), boost=.95); m = md.piece()
    def ground(o):
        P = o.D['P']; o.put(ss(.34, .02, P[:, 2]) * .65, c=CYAN, g=.35); o.put(ss(.14, .03, P[:, 2] - .05 * (fbm(P, 14, 3) - .5)), c=FROST, r=.6, g=.1)
    spec = [  # ฐาน (x,y), ปลาย (x,y,z), รัศมี
        ((-.06, -.02), (.26, .20, 1.66), .185),
        ((-.18, .02), (-.66, .10, 1.02), .115), ((.14, -.06), (.74, -.06, .86), .105), ((-.04, -.18), (-.20, -.52, .90), .095),
        ((.16, .12), (.52, .46, .56), .070), ((-.26, -.10), (-.66, -.30, .44), .062), ((-.16, .18), (-.38, .46, .62), .068), ((.28, -.02), (.70, .12, .38), .052),
        ((.02, .22), (.08, .52, .34), .048), ((-.34, .08), (-.70, .18, .28), .045), ((.18, -.24), (.40, -.55, .42), .056), ((.10, .16), (.20, .32, .74), .055)]
    for i, (b, t, r) in enumerate(spec):
        base = A(b[0], b[1], -.02); tip = A(*t)
        q = crystal(base, tip, r, 500 + i, prof=((0, .92), (.12, 1.), (.74, .86), (1, 0)) if i else ((0, .90), (.20, 1.), (.55, .93), (.78, .80), (1, 0)), off=.45, vein=1. if i < 7 else .8)
        q.V[:, 2] = np.maximum(q.V[:, 2], 0.); q.lo[0][:, 2] = np.maximum(q.lo[0][:, 2], 0.); f0 = q.deco; q.deco = lambda o, f0=f0: (f0(o), ground(o)); m.add(q)
    for i, (dx, t0, l, r) in enumerate(((1, .50, .34, .055), (-1, .36, .26, .048))):      # ผลึกงอกข้างแท่งหลัก
        a = A(-.06, -.02, 0); d = A(.26, .20, 1.66) - a; p0 = a + d * t0 + A(dx * .10, .03, 0); m.add(crystal(p0, p0 + nrm(A(dx * .6, .25, .75)) * l, r, 530 + i, prof=((0, .7), (.6, 1), (1, 0))))
    rng = np.random.default_rng(6)
    for i in range(17):      # ก้อนหิมะ/เศษน้ำแข็งโคน
        a = TAU * i / 17 + rng.uniform(-.2, .2); rad = rng.uniform(.30, .52) if i % 3 else min(rng.uniform(.52, .70), .55); s = rng.uniform(.06, .12) * (1.25 if i % 3 else .7); c = A(math.cos(a) * rad, math.sin(a) * rad * .85, s * .25)
        if i % 4 == 2:
            d = A(math.cos(a), math.sin(a), 0); c = d * min(rad, .40) * A(1, .85, 0); q = crystal(c, c + d * s * 2.0 + Z * s * .7, s * .42, 540 + i, prof=((0, 0), (.3, 1), (1, 0)), cham=0, vein=0); q.V[:, 2] = np.maximum(q.V[:, 2], 0); q.lo[0][:, 2] = np.maximum(q.lo[0][:, 2], 0); m.add(q); continue
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1); V = np.array([v.co[:] for v in b.verts]); F = np.array([[v.index for v in f.verts] for f in b.faces]); b.free()
        K = 1 + .55 * (ns(V, 1.7, i) - .5) + .2 * (hsh(*np.round(V.T * 30 + i)) - .5); W = V * K[:, None] * (s, s, s * .72) + c; W[:, 2] = np.maximum(W[:, 2], 0)
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=1.02); v1 = np.array([v.co[:] for v in b.verts]); f1 = np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); v1 = v1 * (s, s, s * .72) + c; v1[:, 2] = np.maximum(v1[:, 2], 0)
        m.add(Part(W, outward(W, F), 'snow', lo=(v1, f1) if s > .08 else None, sharp=35))
    def bed(o):
        P = o.D['P']; e, _ = cells(P + .03 * (ns(P, 9, 2)[:, None] - .5), 7, 9); r = np.hypot(P[:, 0], P[:, 1]); o.put(ss(.09, .02, e) * ss(.62, .2, r), c=CYAN, g=.75)
    q = revolve([(0, 0), (.52, 0), (.44, .045), (.26, .10), (0, .12)], 14, 'snow', lo=7, deco=bed, sharp=40); k = 1 + .22 * (ns(q.V, 5, 4) - .5) * 2; q.V[:, :2] *= k[:, None]; q.lo = (q.lo[0] * np.c_[np.ones((len(q.lo[0]), 2)) * 1.0, np.ones(len(q.lo[0]))], q.lo[1]); m.add(q)
    return rescale(md, .964, .964, .964)

ALL = dict(icespear=icespear, needle=needle, froststar=froststar, icecore=icecore, scythe=scythe, mirror=mirror, cluster=cluster)
# มุมภาพตรวจ: (az, el, az ด้านข้าง, el)
VIEWS = dict(icespear=(32, 38, 0, 62), needle=(25, 30, 0, 8), froststar=(70, 58, 90, 88), icecore=(40, 18, 0, 5), scythe=(22, 10, 0, 0), mirror=(68, 8, 90, 2), cluster=(70, 18, 0, 6))
CLOSE = dict(icespear=(20, 52), needle=(15, 35), froststar=(75, 55), icecore=(55, 20), scythe=(12, 4), mirror=(80, 5), cluster=(95, 14))
