# ชุดร่วมธาตุลม: หยกเขียวอ่อน + ทองอุ่น + ขนนกขาวปลายหยก + ไหมเขียวเข้ม + เรืองขาวมินต์ · ลาย = เมฆม้วน + ขนนก + จันทร์เสี้ยว
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from fxkit import *
import fxkit
from fxkit import _loft
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
def lin(*c): c = A(*c); return ((c + .055) / 1.055) ** 2.4
JADE, JADEL, JADED = lin(.36, .66, .52), lin(.68, .87, .75), lin(.09, .30, .23)
GOLDC, GOLDD, GOLDE = lin(.95, .64, .22), lin(.50, .25, .05), lin(1., .86, .50)
WHITEF, TIPF, FSHADE = lin(.91, .95, .93), lin(.34, .70, .57), lin(.62, .76, .74)
SILK, SILKL = lin(.04, .26, .26), lin(.36, .72, .66)
MINT, MINTD = lin(.60, 1., .82), lin(.14, .66, .50)
fxkit.HEAT[:] = [(0, lin(.02, .16, .12)), (.35, lin(.10, .45, .34)), (.65, lin(.30, .88, .66)), (1., lin(.82, 1., .93))]
def tile(c, n): return np.broadcast_to(c, (n, 3))
def crisp(d, w): return ss(w * 1.3, w * .7, np.abs(d))      # เส้นคมครึ่งกว้าง w

# ================= วัสดุ =================
def m_jade(o):
    P = o.D['P']; a = fbm(P, 2.0, 8, 2); b = fbm(P, 2.6, 14, 2)
    o.c[:] = mix(mix(tile(JADE, o.n), JADED, ss(.55, .36, a) * .42), JADEL, ss(.55, .74, b) * .38)
    o.r[:] = .22; o.m[:] = 0; o.put(o.D['w'], c=JADEL, r=.18)
def m_wgold(o):
    o.c[:] = GOLDC; o.r[:] = .27; o.m[:] = 1; o.put(o.D['w'], c=GOLDE, r=.2)
def m_white(o):
    o.c[:] = WHITEF; o.r[:] = .42; o.m[:] = 0
def m_silk(o):
    P = o.D['P']; v = fbm(P, 3, 31, 2); o.c[:] = SILK * (.85 + .35 * v)[:, None]; o.r[:] = .48; o.m[:] = 0
def m_mint(o):
    P = o.D['P']; v = ns(P, 22, 51); o.c[:] = mix(tile(MINTD, o.n), MINT, ss(.3, .75, v)); o.r[:] = .05; o.g[:] = .28 + .35 * ss(.4, .8, v); o.m[:] = .15
def m_string(o):
    o.c[:] = lin(.80, 1., .91); o.g[:] = .9; o.r[:] = .3; o.m[:] = 0
for _k, _f in dict(jade=m_jade, wgold=m_wgold, white=m_white, silk=m_silk, mint=m_mint, string=m_string).items(): fxkit.MATS[_k] = _f
def engrave(o, k, depth=.005): o.put(k, c=GOLDD, h=-depth, r=.42)
def inlay(o, k, h=.004): o.put(k, c=GOLDC, h=h, r=.27, m=1, g=0)
def glow(o, k, g=.85, c=None): o.put(k, c=MINT if c is None else c, g=g, m=0, r=.3)
def spiral2(R, turns=1.5, n=40, flip=1, a0=0.):
    t = np.linspace(0, 1, n); a = a0 + flip * t * turns * TAU; r = R * (1 - .78 * t); return np.c_[r * np.cos(a), r * np.sin(a)]
def cloud(uv, c, R, w, flip=1, a0=0., tail=1.):      # ลายเมฆม้วน + หางพลิ้ว (หน้ากาก 0..1) ในพิกัด 2D
    S = spiral2(R, 1.45, 36, flip, a0) + c; t0 = A(math.cos(a0), math.sin(a0)); tg = A(-math.sin(a0), math.cos(a0)) * -flip
    T = bez([S[0], S[0] + tg * R * 1.3, S[0] + tg * R * 2.1 * tail + t0 * R * .9 * tail], 10)
    return np.maximum(stroke(uv, S, w), stroke(uv, T, w * .8))

# ================= รูปทรง =================
PROF = {12: [(-1, 0), (-.74, .60), (-.26, 1.), (0, .66), (.26, 1.), (.74, .60), (1, 0), (.74, -.60), (.26, -1.), (0, -.66), (-.26, -1.), (-.74, -.60)],
        8: [(-1, 0), (-.55, .80), (0, 1.), (.55, .80), (1, 0), (.55, -.80), (0, -1.), (-.55, -.80)],
        6: [(-1, 0), (-.45, .9), (.45, .9), (1, 0), (.45, -.9), (-.45, -.9)], 4: [(-1, 0), (0, 1), (1, 0), (0, -1)]}
def blade(C, wa, wb, th, cls, up=Z, sec=8, lo=4, lsec=4, deco=None, boost=1., sharp=40, wear=0.):
    """ใบหนาคมตามเส้น C · up = ทิศความหนา · wa/wb = ครึ่งกว้างฝั่ง +/- (T×up) · th = ครึ่งหนา · st = (ระยะตามยาว ม., -1..1)
    lo = ข้ามวงกี่วง (0 = ตัดทิ้งในตัวเบา)"""
    C = np.asarray(C, float); n = len(C); wa, wb, th = [np.broadcast_to(q, (n,)).astype(float) for q in (wa, wb, th)]
    T = nrm(np.gradient(C, axis=0)); U = np.broadcast_to(np.asarray(up, float), (n, 3)); N = nrm(U - T * (U * T).sum(1)[:, None]); B = np.cross(T, N)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    def rings(idx, prof):
        R, st, W = [], [], []
        for i in idx:
            if wa[i] + wb[i] <= 1e-6 or th[i] <= 1e-6: R.append(C[i][None]); st.append([(L[i], 0)]); W.append(np.zeros(1)); continue
            R.append(np.array([C[i] + B[i] * u * (wa[i] if u > 0 else wb[i]) + N[i] * h * th[i] for u, h in prof])); st.append([(L[i], u) for u, h in prof]); W.append(np.array([wear * (abs(u) == 1) for u, h in prof], float))
        return R, np.concatenate([np.array(q, float) for q in st]), W
    R, st, W = rings(range(n), PROF[sec]); p = loft(R, cls, w=W, st=st, lo=None, deco=deco, boost=boost, sharp=sharp)
    if lo:
        idx = list(range(0, n, lo))
        if idx[-1] != n - 1: idx.append(n - 1)
        if len(idx) < 3: idx = [0, n // 2, n - 1]      # กันตัวเบากลายเป็นศูนย์หน้า
        lv, lf = _loft(rings(idx, PROF[lsec])[0], True); p.lo = (lv, outward(lv, lf)); p.exact = True
    p.L_ = L[-1]; return p
def cum(C): return np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
def ex(p): p.exact = p.keep = True; return p
def facing(n, up=(0, 0, 1)):
    z = nrm(A(*n)); y = A(*up); y = y - z * (y @ z); y = y if np.linalg.norm(y) > 1e-6 else np.cross(z, X); y = nrm(y); return np.stack([np.cross(y, z), y, z], 1)
def rev(prof, seg, cls, axis=Y, c=(0, 0, 0), lo=8, w=None, up=(0, 0, 1), **kw):
    if w is None: w = [1 if 0 < i < len(prof) - 1 else 0 for i in range(len(prof))]
    kw.setdefault('sharp', 40); return revolve(prof, seg, cls, (facing(axis, up), A(*c)), lo=lo, w=w, **kw)
def torus(c, axis, R, hr, hz, cls, seg=24, lo=10, **kw):
    b = min(hr, hz) * .45; p = [(R - hr, -hz + b), (R - hr + b, -hz), (R + hr - b, -hz), (R + hr, -hz + b), (R + hr, hz - b), (R + hr - b, hz), (R - hr + b, hz), (R - hr, hz - b), (R - hr, -hz + b)]
    q = rev(p, seg, cls, axis, c, lo=0, w=[.7] * len(p), **kw)
    if lo: l = rev([(R - hr, 0), (R, -hz), (R + hr, 0), (R, hz), (R - hr, 0)], lo, cls, axis, c, lo=0); q.lo = (l.V, l.F)
    return q
def taper(C, keys, cls, seg=6, flat=1., up=Z, lo=(3, None), **kw):
    C = np.asarray(C, float); r = interp(np.linspace(0, 1, len(C)), keys); kw.setdefault('sharp', 40); return tube(C, r, cls, seg, flat, up, lo=lo, **kw)
def curve(P, n=10): return bez([A(*p) for p in P], n)
def curl(c, u, v, R, r, cls, turns=1.3, n=16, seg=6, flip=1, a0=0., lo=(4, None), tail=True):      # เมฆม้วนนูน
    u, v = nrm(A(*u)), nrm(A(*v)); S = spiral2(R, turns, n, flip, a0); C = A(*c) + S[:, :1] * u + S[:, 1:] * v
    keys = [(0, r * .15 if tail else r), (.2, r), (.75, r * .85), (1, r * .55)]
    return taper(C, keys, cls, seg, 1., np.cross(u, v), lo=lo)
def scroll(C, r, cls, seg=8, up=X, lo=(3, None), flat=1., **kw):      # เส้นนูนตามเส้นกำหนดเอง
    return taper(C, r, cls, seg, flat, up, lo=lo, **kw)
def warp(part, f):      # บิด/ดัดทั้งชิ้น
    part.V = f(part.V)
    if part.lo is not None: part.lo = (f(part.lo[0]), part.lo[1])
    return part
def shift(md, d):      # เลื่อนรูปทรงเทียบจุดกำเนิด (จัดจุดศูนย์ถ่วง · ลายยังคำนวณในพิกัดเดิม)
    d = A(*d)
    def moved(f):
        if f is None: return None
        def g(o):
            P = o.D['P']; o.D['P'] = P - d; f(o); o.D['P'] = P
        return g
    for pc in md.pieces:
        for q in pc.parts: q.deco = moved(q.deco); q.xf(t=d)
    return md
def rescale(md, k):      # ย่อ/ขยายทั้งโมเดลรอบจุดกำเนิด (ลายยังคำนวณในพิกัดเดิม)
    def scaled(f):
        if f is None: return None
        def g(o):
            P = o.D['P']; o.D['P'] = P / k; f(o); o.D['P'] = P
        return g
    for pc in md.pieces:
        pc.origin = pc.origin * k
        for q in pc.parts: q.deco = scaled(q.deco); q.xf(np.eye(3) * k)
    return md

# ================= ขนนก (ใช้ทุกชิ้น) =================
def feather(base, tip, w, th, up=Y, bend=(0, 0, 0), n=10, sec=8, lo=3, kind='white', quill=0., barb=.055, asym=.72, deco=None, boost=1., tipw=.30, lsec=4, side=None, lw=.0040):
    """ขนนกใบเดี่ยว: โคนเรียว อ้วนกลาง ปลายแหลมคม · asym = ฝั่งแคบ/ฝั่งกว้าง · kind: white (ขาวปลายหยก) | gold | jade | silk"""
    b, t = A(*base), A(*tip); d = t - b; C = bez([b, b + d * .34 + A(*bend) * .9, b + d * .70 + A(*bend) * .8, t], n)
    x = np.linspace(0, 1, n + 1); W = w * interp(x, [(0, .22), (.12, .66), (.36, 1.), (.66, .95), (.83, .68), (.94, tipw), (1, 0)]); W[-1] = 0
    H = th * interp(x, [(0, .9), (.3, 1.), (.75, .75), (1, 0)])
    Wa, Wb = W * 1.0, W * asym
    if side is not None:      # ฝั่งกว้างชี้ไปทาง side
        T = nrm(C[-1] - C[0]); Bn = np.cross(T, nrm(A(*up) - T * (A(*up) @ T)))
        if Bn @ A(*side) < 0: Wa, Wb = Wb, Wa
    p = blade(C, Wa, Wb, H, dict(white='white', gold='wgold', jade='jade', silk='silk')[kind], up=up, sec=sec, lo=lo, lsec=lsec, boost=boost, wear=1. if kind in ('gold', 'jade') else 0.)
    L = p.L_; S = cum(C); Wm = (Wa + Wb) / 2
    def paint(o):
        s, u = o.D['st'][:, 0], o.D['st'][:, 1]; k = s / L; ww = np.interp(s, S, Wm); dd = np.abs(u) * ww
        groove = crisp(((s - dd * 1.15) / (barb * 1.6) % 1 - .5) * barb * 1.6, lw) * ss(.07, .13, dd / np.maximum(ww, 1e-6) * ww / max(w, 1e-6)) * ss(.10, .2, k) * ss(.97, .88, k) * ss(.93, .80, np.abs(u))
        rach = crisp(dd, lw * 1.5 * (1.25 - k)) * ss(.93, .86, k)
        if kind == 'white':
            edge = np.abs(u); tj = ss(.46, .86, k + .10 * np.abs(u) - .03)
            o.c[:] = mix(tile(WHITEF, o.n), TIPF, tj); o.put(ss(.90, 1., k + .05) * .8, c=JADED * 1.4); o.put(ss(.16, .02, k) * .6, c=FSHADE)
            o.put(groove, c=mix(tile(FSHADE * .8, o.n), JADED * 1.6, tj), h=-.004)
            o.put(ss(.80, .93, edge) * ss(.45, .7, k), c=JADEL, g=.10)
            if quill: glow(o, rach, quill)
            else: o.put(rach, c=JADE, h=.003)
        elif kind == 'gold':
            o.put(rach, c=GOLDE, h=.004, r=.2); engrave(o, crisp(np.abs(u) - .60, .055) * ss(.1, .2, k) * ss(.9, .8, k), .004); o.put(ss(.80, .92, np.abs(u)), c=GOLDE, r=.2)
            if quill: glow(o, crisp(dd, lw * 1.2) * ss(.1, .2, k) * ss(.8, .7, k), quill)
        elif kind == 'jade':
            o.put(groove, c=JADED, h=-.004); o.put(ss(.78, .93, np.abs(u)) * .9, c=JADEL); o.put(rach, c=GOLDC, m=1, r=.3, h=.003); o.put(ss(.55, .95, k) * .45, c=JADEL)
            if quill: glow(o, crisp(np.abs(u) - .93, .08) * ss(.3, .5, k), quill)
        else:
            o.put(ss(.55, 1., k) * .8, c=MINTD * .55); o.put(groove * .8, c=SILKL * .8); o.put(crisp(np.abs(u) - .80, .07) * ss(.08, .2, k), c=GOLDC, m=1, r=.3); o.put(ss(.88, .96, np.abs(u)), c=SILKL)
        if deco: deco(o)
    p.deco = paint; return p
def gembox(c, n, r, depth=None, seg=8, bez_=True, boost=2.0):      # อัญมณีมินต์ + ขอบทอง
    n = nrm(A(*n)); out = [gem(A(*c) + n * r * .18, n, r, depth or r * .75, 'mint', seg, boost=boost)]
    if bez_: out.append(rev([(r * .86, -r * .30), (r * 1.34, -r * .22), (r * 1.26, r * .26), (r * .96, r * .36), (r * .86, -r * .30)], max(seg, 8), 'wgold', n, c, lo=6))
    return out
