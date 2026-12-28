# ฉลามวิญญาณ: ลำตัว+หัวบน (เพดานปากเว้า) · ขากรรไกรล่าง · ฟันสองแถว · ครีบขอบแหว่ง · หน้ากากทอง · ปลอกทองโคนหาง
from common import *

# ---------- โปรไฟล์ลำตัว (พิกัดก่อนย้ายจุดกำเนิด) ----------
PR = np.array([  # y, บน, ล่าง, ครึ่งกว้าง
    (-1.12, .045, -.045, .026), (-.95, .072, -.072, .046), (-.75, .112, -.110, .080), (-.50, .175, -.170, .128), (-.22, .252, -.232, .182), (.10, .305, -.272, .228),
    (.42, .298, -.272, .236), (.70, .255, -.250, .222), (.90, .205, -.212, .196), (1.06, .152, -.150, .158), (1.18, .105, -.096, .116), (1.27, .062, -.050, .072), (1.33, .018, -.012, .022)])
from scipy.interpolate import PchipInterpolator
_T, _B, _W = [PchipInterpolator(PR[:, 0], PR[:, i]) for i in (1, 2, 3)]
HINGE, MF = .66, 1.17      # บานพับ / ปลายปาก
def zm(y): return np.interp(y, [.62, .80, 1.0, 1.10, 1.20], [-.105, -.095, -.068, -.050, -.038])      # เส้นปาก
NU_, NL_ = 25, 9      # จุดผิวบน / เพดาน(ท้อง) ต่อวง
def thl(y):      # มุมจากยอดหลังถึงเส้นริมฝีปากบน (หลังบานพับค่อยๆ กลับเป็นค่าคงที่)
    y = np.asarray(y, float); yy = np.clip(y, HINGE, MF); T, B, W = _T(yy), _B(yy), _W(yy); c = (T + B) / 2; h = (T - B) / 2; k = np.clip((zm(yy) - c) / h, -1, 1)
    lip = np.arccos(np.sign(k) * np.abs(k) ** (1 / .9)); return math.pi * .72 + (lip - math.pi * .72) * ss(.25, HINGE, y)
def wm(y):      # ครึ่งกว้างที่เส้นปาก (ตรงกับขอบผิวบน)
    y = np.clip(np.asarray(y, float), .5, MF); return _W(y) * np.abs(np.sin(thl(y))) ** .9
def roof(x, y): return zm(y) + np.interp(y, [.66, .9, 1.1, 1.17], [.105, .085, .042, .006]) * np.sqrt(np.clip(1 - (x / np.maximum(wm(y), 1e-4)) ** 2, 0, 1)) ** .8
def surf(y, th, off=0.):      # th = มุมจากยอดหลัง (เรเดียน) → จุดบนผิวลำตัว
    y, th = np.broadcast_arrays(np.asarray(y, float), np.asarray(th, float)); T, B, W = _T(y), _B(y), _W(y); c = (T + B) / 2; h = (T - B) / 2
    s, k = np.sin(th), np.cos(th); x = (W + off) * np.sign(s) * np.abs(s) ** .9; z = c + (h + off) * np.sign(k) * np.abs(k) ** .9; return np.stack([x, y, z], -1)

# ---------- ลาย ----------
BACK, BACKD, BELLY, MOUTH, GUM = lin(.06, .30, .37), lin(.02, .12, .19), lin(.74, .86, .87), lin(.16, .02, .06), lin(.50, .10, .14)
RUNE = []
for i, (y, z, R, f, a) in enumerate(((.14, .045, .078, 1, 0.), (-.11, .015, .066, -1, math.pi), (-.33, .020, .054, 1, 0.), (-.53, .005, .044, -1, math.pi), (-.71, .006, .034, 1, 0.))):
    RUNE.append((poly_spiral(y, z, R, 1.35, math.pi / 2 if f > 0 else -math.pi / 2, f), .0085 - i * .0009))
    for k in range(3): RUNE.append((np.array([(y - .02 - .05 * k, z - R - .018 - .006 * k), (y - .055 - .05 * k, z - R - .040 - .006 * k)]), .0065 - i * .0007))
    RUNE.append((np.array([(y + R * .9, z + R * 1.05), (y - R * .2, z + R * 1.55), (y - R * 1.4, z + R * 1.15)]), .006 - i * .0006))
def skin_base(o):
    P = o.D['P']; x, y, z = P[:, 0], P[:, 1], P[:, 2]; v = fbm(P, 5, 3, 2)
    zb = np.interp(y, [-1.1, -.5, .1, .6, 1.0, 1.33], [-.01, -.045, -.085, -.105, -.075, -.035]) + .022 * np.sin(y * 13) + .012 * np.sin(y * 31)
    back = ss(zb - .012, zb + .012, z)
    o.c[:] = mix(tile(BELLY, o.n) * (.97 + .05 * v)[:, None], mix(tile(BACK, o.n), BACKD, ss(zb + .08, zb + .22, z) * .9) * (.93 + .14 * v)[:, None], back)
    o.r[:] = .30 + .08 * v; o.m[:] = .15
    o.put(crisp(z - zb, .006) * .8, c=lin(.35, .75, .78), g=.25)      # เส้นแบ่งหลัง/ท้องเรืองอ่อน
    return zb
def m_shark(o):
    P = o.D['P']; x, y, z = P[:, 0], P[:, 1], P[:, 2]; N = o.D['N']; skin_base(o)
    Q = np.c_[y, z]; side = ss(.3, .55, np.abs(N[:, 0]))
    k = np.zeros(o.n)
    for poly, w in RUNE: k = np.maximum(k, stroke(Q, poly, w, .3))
    o.put(k * side, c=lin(.55, 1., 1.), g=1., m=0, h=-.002)
    for i in range(5):      # เหงือก 5 ร่อง โค้ง
        gy = .555 - i * .058; t = np.clip((z + .14) / .23, 0, 1); d = y - (gy - .050 * np.sin(t * math.pi) + (z + .02) * .10); win = ss(-.150, -.11, z) * ss(.11, .07 - i * .006, z) * side
        o.put(crisp(d - .012, .016) * win * .8, c=lin(.14, .46, .52), h=.006)      # ปีกเหงือกนูน
        o.put(crisp(d, .0085) * win, c=lin(.005, .02, .04), h=-.010, r=.6); o.put(crisp(d, .0030) * win, c=TEAL, g=.7)
    o.put(crisp(z - (.075 + .035 * y + .006 * np.sin(y * 40)), .0035) * side * ss(.22, .12, y) * ss(-1.0, -.9, y) * .7, c=lin(.30, .62, .66), h=.002)      # เส้นข้างลำตัว
    for s in (-1, 1):      # รูจมูก
        d = np.hypot((y - 1.215) * 1.0, (z + .005) * 2.2); o.put(ss(.020, .012, d) * (x * s > .02), c=lin(.01, .03, .05), h=-.006)
    mouth = (y > HINGE + .001) & (y < MF + .004) & (np.abs(x) < wm(y) - .004) & (z > zm(y) - .006) & (z < roof(x, y) + .006)
    mouth |= (np.abs(y - HINGE) < .012) & (N[:, 1] > .5) & (z < roof(x, y) + .008)      # ผนังคอ
    m = mouth.astype(float); edge = ss(.80, .93, np.abs(x) / np.maximum(wm(y), 1e-4))
    o.put(m, c=MOUTH, g=0, r=.35, m=0, h=0); o.put(m * edge, c=GUM * .55)
    o.put(m * crisp(((y + np.abs(x) * .4) * 22 % 1) - .5, .08) * (1 - edge) * .7, c=GUM * 1.2, h=.003)
    for j in range(3): o.put(crisp(np.hypot(x * 1.0, z - zm(y) + .03) - .045 - .040 * j, .006) * (np.abs(y - HINGE) < .012) * m, c=GUM * (.8 - .2 * j), h=.004)      # วงคอหอย
    o.put(m * ss(.82, .69, y), c=lin(.02, .10, .14)); o.put(m * ss(.73, .67, y) * ss(.09, .0, np.hypot(x, z - zm(y) + .04)), c=lin(.04, .34, .42), g=.4)
    o.put(crisp(z - zm(y) - .006, .008) * (np.abs(x) > wm(y) - .012) * (y > HINGE) * (y < MF) * (1 - m), c=lin(.015, .05, .09), g=0)      # เส้นริมฝีปาก
def m_jaw(o):
    P = o.D['P']; x, y, z = P[:, 0], P[:, 1], P[:, 2]; N = o.D['N']; skin_base(o)
    w = np.maximum(wm(y), 1e-4); floor = zm(y) - .006 - .040 * np.sqrt(np.clip(1 - (x / w) ** 2, 0, 1)) ** .8
    m = ((z > floor - .008) & (N[:, 2] > .05) & (np.abs(x) < w * .985)).astype(float); edge = ss(.76, .80, np.abs(x) / w)
    o.put(m, c=MOUTH, g=0, r=.35, m=0, h=0); o.put(m * edge, c=GUM * .55)
    tongue = ss(.55, .40, np.abs(x) / w) * ss(.98, .9, y)
    o.put(m * tongue, c=lin(.42, .08, .16)); o.put(m * crisp(x, .006) * ss(.98, .9, y), c=MOUTH, h=-.004); o.put(m * ss(.84, .70, y), c=lin(.02, .10, .14)); o.put(m * ss(.76, .69, y) * ss(.09, .03, np.abs(x)), c=TEAL, g=.5)
def m_fin(o):
    P = o.D['P']; st = o.D['st']; s, u = st[:, 0], st[:, 1]; v = fbm(P, 6, 8, 2)
    o.c[:] = mix(tile(BACK, o.n), BACKD, ss(.2, .7, s)) * (.85 + .3 * v)[:, None]; o.r[:] = .34; o.m[:] = .15
    rays = crisp(((u + .25 * s * s) * 7 % 1) - .5, .07) * ss(.3, .55, u) * ss(.1, .3, s)
    o.put(rays * .8, c=lin(.18, .55, .60), h=-.003)
    o.put(ss(.80, .97, u) * ss(.12, .3, s), c=lin(.20, .72, .78), g=.45)
    o.put(crisp(u - .20 - .25 * s, .022) * ss(.08, .2, s) * ss(.9, .65, s), c=lin(.55, 1., 1.), g=.95, m=0)      # เส้นคลื่นเรือง
    o.put(crisp(u - .33 - .22 * s - .05 * np.sin(s * 19), .016) * ss(.08, .2, s) * ss(.75, .5, s), c=TEAL, g=.8, m=0)
def m_eye(o):
    P = o.D['P']; st = o.D['st']; o.c[:] = lin(.55, 1., 1.); o.g[:] = .95; o.r[:] = .05; o.m[:] = 0
    r = np.hypot(st[:, 0] * 3.2, st[:, 1]); o.put(ss(.55, .9, np.hypot(st[:, 0], st[:, 1])), c=TEAL, g=.7); o.put(ss(.42, .30, r), c=lin(.0, .05, .08), g=0)
def m_tooth(o):
    st = o.D['st']; o.c[:] = mix(tile(lin(.72, .66, .50), o.n), lin(.97, .98, .95), ss(.1, .45, st[:, 0])); o.r[:] = .2; o.m[:] = 0; o.g[:] = .06 * ss(.6, 1, st[:, 0])
def mask_deco(o):
    st = o.D['st']; y, th = st[:, 0], st[:, 1]; P = o.D['P']; a = np.abs(th)
    line, dp = scales(-y, th * .16, .052, .0042); field = ss(.20, .30, a) * ss(1.16, 1.10, y)
    engrave(o, line * field); o.put(field * ss(.75, .98, dp), c=VERD, m=.6)
    k = np.zeros(o.n); Q = np.c_[y, a * .19]
    for poly in (poly_spiral(1.19, .085, .045, 1.3, math.pi / 2, -1), poly_spiral(.965, .165, .036, 1.3, 0., 1)): k = np.maximum(k, stroke(Q, poly, .007, .3))
    engrave(o, k); tline(o, crisp(a * .19 - .013, .0038) * ss(.9, .95, y) * ss(1.24, 1.19, y))
    inlay(o, ss(.06, .025, o.D['e']) * 0)
def band_deco(o):
    st = o.D['st']; y, th = st[:, 0], st[:, 1]; line, dp = scales(y, th * .10, .05, .0042); mid = np.abs(y + .895)
    engrave(o, line * ss(.050, .040, mid)); engrave(o, crisp(mid - .056, .005)); tline(o, crisp(y + .895, .006) * 1., .9)
for _k, _f in dict(shark=m_shark, sjaw=m_jaw, sfin=m_fin, seye=m_eye, tooth=m_tooth).items(): fxkit.MATS[_k] = _f

# ---------- น้ำหนักกระดูก ----------
BONES = {      # ชื่อ: (หัว, ท้าย, แม่)
    'root': ((0, .46, 0), (0, .16, 0), None), 'head': ((0, .56, .0), (0, 1.30, .0), 'root'), 'jaw': ((0, HINGE, -.11), (0, MF, -.09), 'head'),
    's1': ((0, .16, 0), (0, -.16, 0), 'root'), 's2': ((0, -.16, 0), (0, -.46, 0), 's1'), 's3': ((0, -.46, 0), (0, -.72, 0), 's2'), 's4': ((0, -.72, 0), (0, -.94, 0), 's3'), 's5': ((0, -.94, 0), (0, -1.16, 0), 's4'),
    'tail_up': ((0, -1.12, .04), (0, -1.50, .48), 's5'), 'tail_lo': ((0, -1.12, -.03), (0, -1.36, -.28), 's5'), 'dorsal': ((0, .14, .29), (0, -.10, .62), 'root'),
    'pec.L': ((-.18, .40, -.16), (-.62, .06, -.36), 'root'), 'pec.R': ((.18, .40, -.16), (.62, .06, -.36), 'root')}
def wbody(P):
    y = P[:, 1]; st = lambda a, b: ss(a, b, y); out = {}
    out['head'] = st(.44, .72); rest = 1 - out['head']
    cuts = [.16, -.16, -.46, -.72, -.94]; names = ['root', 's1', 's2', 's3', 's4', 's5']; prev = np.ones(len(y))
    for i, c in enumerate(cuts):
        below = ss(c + .13, c - .13, y); out[names[i]] = rest * (prev - below * prev); prev = prev * below
    out['s5'] = rest * prev
    return out
def wsolid(bone): return lambda P: {bone: np.ones(len(P))}
def wfin(bone, root, tip, a=.05, b=.45):
    root, tip = A(*root), A(*tip); d = tip - root
    def f(P):
        k = ss(a, b, (P - root) @ d / (d @ d)); W = {n: v * (1 - k) for n, v in wbody(P).items()}; W[bone] = W.get(bone, 0) + k; return W
    return f
def W(p, f): p.wf = f; return p

# ---------- รูปทรง ----------
def body():
    ys = np.r_[np.linspace(-1.12, -.5, 9)[:-1], np.linspace(-.5, .40, 10)[:-1], np.linspace(.40, HINGE - .004, 7), np.linspace(HINGE + .002, MF, 15), 1.21, 1.25, 1.29, 1.33]
    q = np.arange(1, NL_ + 1) / (NL_ + 1); rings = []
    for y in ys:
        t = float(thl(y)); up = surf(y, np.linspace(-t, t, NU_))
        if HINGE < y < MF + 1e-6:
            x = up[-1, 0] * (1 - 2 * q); lowr = np.c_[x, np.full(NL_, y), roof(x, y)]
        else: lowr = surf(y, t + q * (TAU - 2 * t))
        rings.append(np.concatenate([up, lowr]))
    rings = [A(0, -1.16, 0)[None]] + rings + [A(0, 1.35, .004)[None]]
    p = loft(rings, 'shark', lo=None, sharp=48); p.lo = lo_n(p.V, 900); p.boost = 1.15; return W(p, wbody)
def jaw():
    ys = np.r_[.585, .62, .665, np.linspace(.71, 1.09, 11), 1.12, 1.14]; nl, nf = 17, 9; q = np.arange(1, nf + 1) / (nf + 1); rings = []
    for y in ys:
        k = float(np.interp(y, [.585, .62, .665, 1.09, 1.12, 1.14], [.70, .89, .985, .972, .88, .62])); yy = min(y, MF); t = float(thl(yy))
        low = surf(yy, np.linspace(t, TAU - t, nl)); xl = low[0, 0] * k; z0 = float(zm(yy)) - .004
        low = np.c_[low[:, 0] * k, np.full(nl, y), z0 + (low[:, 2] - low[0, 2]) * (.5 + .5 * k)]
        x = xl * (2 * q - 1); fl = np.c_[x, np.full(nf, y), z0 - .040 * np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)) ** .8 * np.interp(y, [.585, .62, 1.05, 1.17], [.2, 1, .8, .15])]
        rings.append(np.concatenate([low, fl]))
    rings = [A(0, .56, -.16)[None]] + rings + [A(0, 1.15, float(zm(MF)) - .022)[None]]
    p = loft(rings, 'sjaw', lo=None, sharp=42); p.lo = lo_n(p.V, 250); p.boost = 1.2; return W(p, wsolid('jaw'))
def teeth():
    out = []
    ys = np.linspace(.735, MF - .012, 40); side = np.c_[wm(ys), ys]; fx = float(wm(MF - .012))
    front = np.c_[fx * np.cos(np.linspace(0, math.pi / 2, 12))[1:], MF - .012 + .012 * np.sin(np.linspace(0, math.pi / 2, 12))[1:]]
    half = np.concatenate([side, front]); line = np.concatenate([half, (half * A(-1, 1))[::-1][1:]])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    def arc(t, k): s = t * L[-1]; x, y = np.interp(s, L, line[:, 0]), np.interp(s, L, line[:, 1]); return float(x * k), float(y - (1 - k) * .03)
    for upper in (True, False):
        for row, (n, k, ln_, r) in enumerate(((21, 1.0, .052, .0205), (15, .76, .036, .014)) if upper else ((18, .80, .048, .0145), (11, .62, .034, .012))):
            for i in range(n):
                t = (i + .5) / n; x, y = arc(t, k); big = .80 + .35 * math.sin(math.pi * t) ** .7
                if not upper: y = .735 + (y - .735) * .86      # ฟันล่างไม่เลยปลายคาง
                if upper:
                    z = float(zm(y)) + .016 if row == 0 else float(roof(x, y)) + .008; base = A(x * .985, y, z); tip = A(x * (1.012 if row == 0 else .98), y - .008, float(zm(y)) - (.046 * big if row == 0 else .012))
                else:
                    w = max(float(wm(y)), 1e-4); z = float(zm(y)) - .006 - .040 * math.sqrt(max(1 - (x / w) ** 2, 0)) ** .8; base = A(x, y, z - .001); tip = A(x, y - .01, z + ln_ * big)
                d = tip - base; dl = np.linalg.norm(d); C = np.array([base, base + d * .5, tip]); tang = nrm(A(*np.subtract(arc(min(t + .02, 1), k), arc(max(t - .02, 0), k)), 0))      # ฟันแบนตามแนวริมฝีปาก
                p = tube(C, [r * big, r * big * .62, 0], 'tooth', 4, .42, nrm(np.cross(nrm(d), tang)), lo=None, sharp=30); p.st = np.c_[np.clip((p.V - base) @ d / dl ** 2, 0, 1), p.V[:, 0]]
                p.lo = lo_n(p.V, 6 if upper else 4) if row == 0 else None
                out.append(W(p, wsolid('head' if upper else 'jaw')))
    return out
def fin(lead, trail, tip, th, ns_, nu, torn, bone, wroot, wtip, lo, ctl=(None, None), seed=0, wab=(.05, .45)):
    lead, trail, tip = A(*lead), A(*trail), A(*tip)
    cl = A(*ctl[0]) if ctl[0] is not None else (lead + tip) / 2; ct = A(*ctl[1]) if ctl[1] is not None else (trail + tip) / 2
    s = np.linspace(0, 1, ns_); L = bez([lead, cl, tip], ns_ - 1); T = bez([trail, ct, tip], ns_ - 1)
    n = nrm(np.cross(nrm(trail - lead), nrm(tip - lead)))
    tear = np.ones(ns_)
    for c, w, d in torn: tear -= d * np.clip(1 - np.where(s < c, (c - s) / (w * 2.2), (s - c) / (w * .45)), 0, 1)      # แหว่งเป็นฟันเลื่อยโค้ง
    u = np.linspace(0, 1, nu); S, U = np.meshgrid(s, u, indexing='ij'); base = L[:, None, :] + (T - L)[:, None, :] * (U * tear[:, None])[..., None]
    t = th * ((1 - S) ** .7 * .85 + .15 * (1 - S)) * (np.sin(np.clip(U, 0, 1) ** .55 * math.pi) ** .8 + .06 * (1 - U))
    t[:, 0] = 0; t[:, -1] = 0; t[-1] = 0
    st = np.stack([S, U], 2)
    p = shell(base + n * t[..., None], base - n * t[..., None], 'sfin', lo=lo, st=st, sharp=50, boost=1.0)
    return W(p, wfin(bone, wroot, wtip, *wab) if bone else wbody)
def fins():
    o = []
    o.append(fin((0, .40, .255), (0, -.04, .235), (0, -.20, .70), .040, 17, 7, ((.34, .07, .22), (.60, .06, .25), (.16, .05, .12)), 'dorsal', (0, .14, .27), (0, -.14, .66), 90, ((0, .20, .66), (0, -.02, .42))))
    for s in (-1, 1):
        o.append(fin((s * .16, .52, -.13), (s * .17, .24, -.17), (s * .78, -.02, -.40), .030, 15, 7, ((.42, .07, .22), (.66, .06, .24)), 'pec.L' if s < 0 else 'pec.R', (s * .17, .38, -.15), (s * .72, .02, -.38), 80, ((s * .55, .44, -.24), (s * .40, .06, -.30))))
        o.append(fin((s * .09, -.34, -.175), (s * .08, -.50, -.150), (s * .24, -.62, -.29), .016, 7, 4, ((.5, .1, .2),), None, (0, 0, 0), (0, 0, 1), 16))
    o.append(fin((0, -1.00, .045), (0, -1.14, -.010), (0, -1.60, .56), .034, 17, 6, ((.45, .06, .25), (.66, .05, .28), (.28, .05, .16)), 'tail_up', (0, -1.08, .02), (0, -1.50, .48), 60, ((0, -1.27, .40), (0, -1.24, .10))))
    o.append(fin((0, -1.00, -.045), (0, -1.14, .012), (0, -1.40, -.36), .030, 11, 5, ((.5, .07, .22),), 'tail_lo', (0, -1.08, -.02), (0, -1.36, -.30), 36, ((0, -1.12, -.25), (0, -1.20, -.11))))
    o.append(fin((0, -.55, .150), (0, -.72, .112), (0, -.82, .27), .013, 7, 4, (), None, (0, 0, 0), (0, 0, 1), 14))
    o.append(fin((0, -.62, -.138), (0, -.78, -.103), (0, -.86, -.25), .013, 7, 4, (), None, (0, 0, 0), (0, 0, 1), 14))
    return o
def shellgrid(yf, tha, thb, off, offin, nu, nv, cls, lo, deco, wrap=False, **kw):      # เปลือกเกาะผิว: yf(th) = (y0, y1)
    th = np.linspace(tha, thb, nu + 1)[:(nu if wrap else nu + 1)]; v = np.linspace(0, 1, nv)
    y0, y1 = yf(th); Y_ = y0[:, None] + (y1 - y0)[:, None] * v[None]; TH = np.repeat(th[:, None], nv, 1)
    o = np.asarray(off(TH, Y_) if callable(off) else np.full(TH.shape, off))
    edge = np.ones(TH.shape); edge[:, 0] = edge[:, -1] = 0
    if not wrap: edge[0] = edge[-1] = 0
    Po = surf(Y_, TH, o * (.45 + .55 * edge)); Pi = surf(Y_, TH, offin)
    return shell(Po, Pi, cls, lo=lo, wrap=wrap, st=np.stack([Y_, TH], 2), w=1 - edge, sharp=40, deco=deco, **kw)
def mask():
    def yf(th):
        a = np.abs(th) / 1.38; y0 = .945 - .15 * np.cos(a * math.pi * 2.5) ** 2 * (1 - a * .35) - .02 + .10 * ss(.66, 1., a); y1 = 1.305 - .10 * ss(.35, 1., a); return y0, y1
    out = [W(shellgrid(yf, -1.38, 1.38, lambda th, y: .020 + .016 * ss(.14, .0, np.abs(th)) + .010 * ss(.95, .88, y), -.006, 24, 8, 'gold', 130, mask_deco, boost=1.4), wsolid('head'))]
    for s in (-1, 1):
        C = surf(np.array([1.20, 1.13, 1.04, .95, .86, .76]), s * np.array([1.00, .96, .92, .90, .84, .68]), np.array([.018, .040, .052, .048, .052, .060]))
        S = path(C.tolist(), 12); w = keys(12, [(0, .008), (.3, .034), (.7, .032), (1, 0)]); out.append(W(blade(S, w, w, keys(12, [(0, .008), (.4, .026), (1, .002)]), 'gold', up=nrm(A(s, 0, .7)), lo=26), wsolid('head')))
        C = surf(np.array([.99, .90, .80, .69]), s * np.array([1.50, 1.52, 1.44, 1.30]), np.array([.010, .022, .030, .040]))      # เดือยแก้ม
        S = path(C.tolist(), 8); w = keys(8, [(0, .020), (.3, .034), (1, 0)]); out.append(W(blade(S, w, w, keys(8, [(0, .014), (1, .002)]), 'gold', up=A(s, 0, .1), lo=12, sec=4), wsolid('head')))
    # สันคลื่นบนหน้าผาก
    S = path([(0, 1.24, .10), (0, 1.11, .175), (0, .97, .245), (0, .83, .31), (0, .70, .36), (0, .64, .345), (0, .68, .315)], 20)
    w = keys(20, [(0, .006), (.25, .030), (.55, .048), (.8, .022), (1, 0)]); out.append(W(blade(S, w, w, keys(20, [(0, .008), (.3, .020), (.8, .012), (1, .002)]), 'gold', up=X, lo=40), wsolid('head')))
    return out
def eyes():
    out = []
    for s in (-1, 1):
        c = surf(1.035, s * 1.42, -.016); n = nrm(A(s * 1.0, .28, .12)); R = facing(n, Z); p = ball((0, 0, 0), .043, 'seye', 2, lo=44, scale=(1.3, 1, .62)); p.st = np.c_[p.V[:, 0] / .056, p.V[:, 1] / .043]; p.xf(R, c); p.boost = 2.
        out.append(W(p, wsolid('head')))
        C = [c + R @ A(x, y, z) for x, y, z in ((-.072, .006, .006), (-.028, .046, .026), (.026, .044, .030), (.070, .014, .010))]
        S = path([q.tolist() for q in C], 8); w = keys(8, [(0, 0), (.45, .022), (1, 0)]); out.append(W(blade(S, w, w, keys(8, [(0, .002), (.5, .018), (1, .002)]), 'gold', up=n, lo=12, sec=4), wsolid('head')))
    return out
def band():
    def yf(th): k = .022 * np.cos(th * 6); return -.965 + k, -.820 + k
    out = [W(shellgrid(yf, 0, TAU, .020, -.008, 26, 5, 'gold', 110, band_deco, wrap=True, boost=1.3), wbody)]
    for th in (0, math.pi):
        d = 1 if th == 0 else -1; S = path([tuple(surf(-.86, th, .016)), (0, -.93, d * .135), (0, -1.02, d * .140), (0, -1.05, d * .115)], 6); w = keys(6, [(0, .018), (1, 0)])
        out.append(W(blade(S, w, w, keys(6, [(0, .014), (1, .002)]), 'gold', up=X, lo=10, sec=4), wbody))
    return out

def shark():
    md = Model('shark', (9000, 2500), boost=1.25); b = md.piece()
    b.add(body(), jaw(), teeth(), fins(), mask(), eyes(), band())
    c = A(0, .06, 0); md.com = c
    for q in b.parts:
        q.deco = _sh(q.deco, -c); q.cls = _mat(q.cls, -c); q.xf(None, -c)
    md.bones = {n: (A(*h) - c, A(*t) - c, p) for n, (h, t, p) in BONES.items()}
    return md
def _sh(f, t):
    if f is None: return None
    def g(o):
        P = o.D['P']; o.D['P'] = P - t; f(o); o.D['P'] = P
    return g
def _mat(cls, t):      # วัสดุที่คิดในพิกัดก่อนย้าย
    name = cls + '@s'
    if name not in fxkit.MATS:
        base = fxkit.MATS[cls]; fxkit.MATS[name] = _sh(base, t)
    return name
