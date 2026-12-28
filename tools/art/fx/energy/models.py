# โมเดล 7 ชิ้นของธาตุพลังงาน
from shapes import *
from fxkit import _loft, inset, ccw, spline, seg_dist

# ================= สี/วัสดุ =================
GOLDC, RECESS, EDGEG, SILVER = lin(.95, .65, .21), lin(.55, .25, .03), lin(1., .82, .42), lin(.97, .88, .66)
ENAM, ENAM2 = A(.018, .032, .175), A(.048, .040, .250)
VDEEP, VIOLET, VTIP, WHITE, GLOWC, MAG = A(.022, .010, .16), A(.13, .075, .68), A(.34, .34, .96), A(.90, .92, 1.), lin(.72, .77, 1.), A(.72, .22, .90)
fxkit.HEAT[:] = [(0, A(.03, .012, .16)), (.35, A(.16, .08, .66)), (.65, A(.40, .40, 1.)), (1., A(.80, .84, 1.))]

def m_sgold(o):
    P = o.D['P']; v = fbm(P, 3.5, 9, 2); o.c[:] = GOLDC * (.95 + .10 * v)[:, None]; o.r[:] = .27 + .05 * v; o.m[:] = 1
    o.put(o.D['w'] * .55, c=EDGEG, r=.2)
def specks(o, cell, rad, k=1.):      # จุดดาวเล็กบนอีนาเมล (ดาวสี่แฉกกระจายห่างๆ)
    P = o.D['P']; q = P / cell; I = np.floor(q); h = hsh(I[:, 0], I[:, 1], I[:, 2], 7); c = I + .5 + .35 * (np.stack([hsh(I[:, 0], I[:, 1], I[:, 2], j) for j in (1, 2, 3)], 1) - .5)
    d = np.linalg.norm(q - c, axis=1) * cell; big = hsh(I[:, 0], I[:, 1], I[:, 2], 11)
    o.put(ss(rad * 1.25, rad * .75, d / (.6 + .7 * big)) * (h > .55) * k, c=GLOWC, g=.75, m=0)
def m_enamel(o):
    P = o.D['P']; sk = o.D['model'].view.get('sk', 1.); v = fbm(P / sk, 2.6, 4, 2)
    o.c[:] = mix(tile(ENAM, o.n), ENAM2, ss(.35, .80, v) * .8); o.r[:] = .16; o.m[:] = .3; specks(o, .055 * sk, .0060 * sk)
    o.put(o.D['w'], c=A(.10, .12, .42), r=.14)
def m_xtal(o):      # ผลึกดาว: โคนม่วงน้ำเงินเข้ม → ปลายสว่าง หน้าเหลี่ยมต่างโทนชัด
    N = o.D['N']; t = np.clip(o.D['st'][:, 0], 0, 1)
    tone = .5 + .5 * np.sin(N @ A(7.3, 4.1, 5.9) + 1.3)
    k = np.clip(.06 + .80 * tone + .30 * (t - .5), 0, 1)
    o.c[:] = mix(mix(tile(VDEEP, o.n), VIOLET, ss(.08, .50, k)), VTIP, ss(.55, .95, k)); o.r[:] = .07; o.m[:] = .15; o.g[:] = .02 + .13 * ss(.5, 1., k)
def m_sgem(o):
    P = o.D['P']; N = o.D['N']; tone = hsh(np.round(N[:, 0] * 3), np.round(N[:, 1] * 3), np.round(N[:, 2] * 3), 9)
    o.c[:] = mix(tile(VIOLET, o.n), VTIP, .25 + .5 * tone); o.r[:] = .04; o.g[:] = .22 + .2 * tone; o.m[:] = .2
def m_mgem(o): m_sgem(o); o.c[:] = mix(o.c, MAG, .6)
for _k, _f in dict(sgold=m_sgold, enamel=m_enamel, xtal=m_xtal, sgem=m_sgem, mgem=m_mgem).items(): fxkit.MATS[_k] = _f

# ================= ลายตระกูล =================
def star4(u, v, R, Rv=None):      # ค่า <1 = อยู่ในดาวสี่แฉกเว้า
    return np.sqrt(np.abs(u) / R) + np.sqrt(np.abs(v) / (Rv or R))
def paint_star(o, u, v, R, Rv=None, mask=1., halo=True):
    f = star4(u, v, R, Rv)
    if halo: o.put(ss(1.28, 1.0, f) * .5 * mask, c=A(.26, .24, .92), g=.28, m=0)
    o.put(ss(1.06, .94, f) * mask, c=WHITE, g=1., m=0, r=.4)
def engrave(o, k): o.put(k, c=RECESS, h=-.0045, r=.42)
def inlay(o, k, h=.002): o.put(k, c=GOLDC, h=h, r=.26, m=1, g=0)
def enam(o, k): o.put(k, c=ENAM, h=-.003, r=.16, m=.3, g=0)
def lit(o, k, g=.85, c=GLOWC): o.put(k, c=c, g=g, m=0, r=.35)
def band(d, a, b, w=.0012): return ss(a - w, a + w, d) * ss(b + w, b - w, d)      # ช่วง a..b ขอบคม

def blade(pts, h, bev, cls, fr, **kw):
    P = ccw(np.asarray(pts, float)); return plate(P, inset(P, bev), h, cls, fr, **kw)
def star_pts(R, r, n=4, rot=math.pi / 2, long=None, waist=True):      # เส้นขอบดาวเว้า
    out = []
    for i in range(n):
        a = rot + TAU * i / n; Ri = R if long is None else long[i % len(long)]; out.append((Ri * math.cos(a), Ri * math.sin(a))); b = a + math.pi / n; out.append((r * math.cos(b), r * math.sin(b)))
    return out
def star3d(c, normal, R, r, h, cls='sgold', up=(0, 0, 1), rot=math.pi / 2, n=4, long=None, e=0., lo=True, lite=False, tips=False, **kw):
    """ดาวนูนสองหน้า (สันกลาง): หน้าแบบปิระมิดจากทุกขอบเข้าหากลาง"""
    P = np.array(star_pts(R, r, n, rot, long)); m = len(P); Rm = facing(normal, up)
    def ring(k, z): return np.c_[P * k, np.full(m, z)]
    rings = [A(0, 0, -h)[None], ring(.94, -h * .22), ring(1., 0), ring(.94, h * .22), A(0, 0, h)[None]]
    ww = [1, .6, 1, .6, 1]; ee = [0, 0, e, 0, 0]
    if lite: rings = rings[::2]; ww = ww[::2]; ee = ee[::2]
    st = np.concatenate([q[:, :2] for q in rings])
    p = loft(rings, cls, e=ee, w=ww, st=st, lo=None, sharp=28, **kw)
    if lo: lv, lf = _loft([rings[0], ring(1., 0)[::2] if tips else ring(1., 0), rings[-1]], True); p.lo = (lv, outward(lv, lf))
    return p.xf(Rm, A(*c))
def sg(c, normal, r, h, cls='sgem', n=6, lo=False):      # เม็ดอัญมณีเล็ก (สองปิระมิด) สามเหลี่ยมน้อย
    z = nrm(A(*normal)); R = facing(z, Z if abs(z[2]) < .9 else Y); a = np.arange(n) / n * TAU
    ring = np.c_[r * np.cos(a), r * np.sin(a), np.zeros(n)]; rings = [A(0, 0, -h * .4)[None], ring, A(0, 0, h)[None]]
    p = loft(rings, cls, w=0, lo=(1, range(0, n, 2)) if lo else None, sharp=20, boost=1.0); return p.xf(R, A(*c))
def octa(c, d, L, r, cls='xtal', n=4, mid=.5, up=(0, 0, 1), rot=0., inner=1., e_tip=0., **kw):      # ผลึกแหลมสองปลาย
    c, d = A(*c), nrm(A(*d)); R = facing(d, up if abs(d @ nrm(A(*up))) < .95 else X); a = rot + np.arange(n) / n * TAU
    ring = np.c_[r * np.cos(a), r * np.sin(a), np.full(n, L * mid)]; rings = [A(0, 0, 0)[None], ring, A(0, 0, L)[None]]
    st = np.concatenate([np.full((1, 2), 0.), np.full((n, 2), mid), np.full((1, 2), 1.)])
    p = loft(rings, cls, e=[0, 0, e_tip], st=st, lo=(1, None), sharp=14, **kw); return p.xf(R, c)
def arc(R, a0, a1, prof, cls, n, nlo, fr, tri=False, lp=None, **kw):
    """ส่วนโค้งหน้าตัด prof = [(dr, dz)...] รอบแกน z ท้องถิ่น จากมุม a0..a1 · ตัวเบารูปหลายเหลี่ยมสม่ำเสมอ"""
    prof = np.asarray(prof, float); Rm, o = fr; lp0 = lp
    def rings(n, pr): return [np.c_[(R + pr[:, 0]) * math.cos(a), (R + pr[:, 0]) * math.sin(a), pr[:, 1]] for a in np.linspace(a0, a1, n + 1)]
    rr = rings(n, prof); st = np.concatenate([np.stack([np.full(len(prof), a * R), np.arange(len(prof)) * .01], 1) for a in np.linspace(a0, a1, n + 1)])
    p = loft(rr, cls, st=st, lo=None, sharp=35, w=.45, **kw)
    lp = prof if len(prof) <= 4 else prof[[0, len(prof) // 4, len(prof) // 2, 3 * len(prof) // 4]]
    if lp0 is not None: lp = np.asarray(lp0, float)
    elif tri: lp = prof[[0, len(prof) // 3, 2 * len(prof) // 3]] if len(prof) != 4 else prof[[0, 1, 3]]
    lv, lf = _loft(rings(nlo, lp), True); p.lo = (lv, outward(lv, lf)); return p.xf(Rm, o)
def diamond(hr, hz, b=.35):      # หน้าตัดแปดเหลี่ยมลบมุม
    return [(-hr, -hz * (1 - b)), (-hr * (1 - b), -hz), (hr * (1 - b), -hz), (hr, -hz * (1 - b)), (hr, hz * (1 - b)), (hr * (1 - b), hz), (-hr * (1 - b), hz), (-hr, hz * (1 - b))]
def hexprof(hr, hz): return [(-hr, 0), (-hr * .5, -hz), (hr * .5, -hz), (hr, 0), (hr * .5, hz), (-hr * .5, hz)]
def quad(hr, hz): return [(-hr, 0), (0, -hz), (hr, 0), (0, hz)]
def cut(o, d, u, v):      # เหลี่ยมเจียระไนภายใน: ชั้นข้าวหลามตัดซ้อน สลับโทน
    k = np.floor(np.clip(d, 0, 3.9) * 1.35).astype(int) * 2 + (u > 0) + (v > 0)
    o.c = o.c * (np.array([1.5, .40, .95, 1.7, .55, 1.25, .45, 1.55, .75, 1.15, .50, 1.35, .70])[k % 13])[:, None]; o.g = o.g * np.array([1.2, .5, 1., .7, 1.3, .6, 1.1])[k % 7]
def constel(o, u, v, pts, lines, dot, lw, mask=1.):      # กลุ่มดาว: เส้นบาง + จุดดาวสี่แฉก
    Q = np.stack([u, v], 1)
    for a, b in lines:
        d = seg_dist(Q, [pts[a], pts[b]], pad=lw * 4); o.put(crisp(d, lw) * mask, c=A(.42, .50, 1.), g=.7, m=0)
    for i, (x, y) in enumerate(pts):
        k = dot * (1.45 if i == 0 else 1.); paint_star(o, u - x, v - y, k * 1.9, mask=mask, halo=False)
        o.put(ss(k * .55, k * .40, np.hypot(u - x, v - y)) * mask, c=WHITE, g=1., m=0)
def uvw(P, fr):      # พิกัดท้องถิ่นของกรอบ (R, o)
    return (P - fr[1]) @ fr[0]

# ================= 1 หอกดารา =================
def astrolance():
    md = Model('astrolance', (6000, 1500), boost=1.25); m = md.piece()
    # หัวผลึกสี่เหลี่ยม (สันเด่น 4 ด้าน)
    def head_ring(y, r): w = r * .56; return np.array([(a * .92, y, b * .92) for a, b in ((r, -w), (r, w), (w, r), (-w, r), (-r, w), (-r, -w), (-w, -r), (w, -r))])      # สี่หน้ากว้าง + ลบมุม
    stn = [(.40, .036), (.50, .078), (.76, .153), (.93, .135), (1.48, 0)]
    rings = [head_ring(y, r) if r else A(0, y, 0)[None] for y, r in stn]; rings = [A(0, .38, 0)[None]] + rings
    st = np.concatenate([np.full((len(q), 2), (q[0][1] - .4) / 1.08) for q in rings])
    def inner(o):
        P = o.D['P']; x, y, z = P[:, 0], P[:, 1], P[:, 2]; s = np.where(np.abs(x) > np.abs(z), np.abs(x), np.abs(z)); side = np.where(np.abs(x) > np.abs(z), z, x)
        o.put(ss(1., .15, np.hypot(side / .066, (y - .80) / .30)) * .75, c=A(.55, .55, 1.), g=.8)
        o.put(crisp(side, .0050) * band(y, .52, 1.38), c=WHITE, g=1.)      # แกนแสง
        cut(o, np.abs(side) / .06 + np.abs(y - .76) / .26, side, y - .76)
        paint_star(o, side, y - .80, .085, .34)
        for yy, k in ((1.17, .034), (1.28, .022)): paint_star(o, side, y - yy, k, k * 2, halo=False)
        o.put(ss(1.36, 1.47, y) * .6, c=VTIP, g=.5)
    h = loft(rings, 'xtal', st=st, lo=(1, None), sharp=14, deco=inner, boost=1.2); m.add(keep(h))
    # กรอบใบดาวไขว้สองระนาบ
    OUT = [(.00, .030), (.075, .120), (.085, .205), (.020, .330), (.165, .250), (.300, .215), (.520, .200), (.690, .130), (.860, .030), (.665, .085), (.500, .135), (.300, .140), (.180, .125), (.120, .070), (.060, .022)]
    for i in range(4):
        d = (X, Z, -X, -Z)[i]; fr = plane(A(0, .34, 0), Y, d); k = 1. if i % 2 == 0 else .90
        def bd(o, fr=fr, k=k):
            q = uvw(o.D['P'], fr); u, v = q[:, 0] / 1.1, q[:, 1] / k / 1.5; Q = np.stack([u, v], 1)
            mid = [(.075, .075), (.125, .150), (.180, .185), (.300, .176), (.505, .168), (.670, .110), (.77, .070)]
            dd = seg_dist(Q, mid, pad=.1); inlay(o, ss(.0225, .0205, dd), .001); enam(o, ss(.0165, .0150, dd) * ss(.10, .14, u)); lit(o, crisp(dd, .0042) * band(u, .14, .70, .008))
            paint_star(o, u - .10, v - .165, .026, .048, halo=False)
        m.add(blade([(u * 1.1, v * k * 1.5) for u, v in OUT], .017, .011, 'sgold', fr, deco=bd, e_out=0.))
    # ปลอกคอ
    m.add(rev([(0, .285), (.050, .292), (.070, .310), (.058, .330), (.088, .352), (.095, .385), (.070, .405), (.082, .432), (.055, .455), (0, .470)], 16, 'sgold', Y, lo=8))
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4; d = A(math.cos(a), 0, math.sin(a)); m.add(gem(d * .092 + Y * .370, d, .026, .024, 'sgem', 6))
    # วงโคจรรอบคอ (เอียง) + เสายึด
    axis = nrm(A(.22, 1, .42)); Rm = facing(axis, Z); c = A(0, .37, 0)
    def ticks(o, Rm=Rm, c=c):
        q = (o.D['P'] - c) @ Rm; th = np.arctan2(q[:, 1], q[:, 0]); s = th / TAU * 40; engrave(o, crisp(((s % 1) - .5) * TAU * .25 / 40, .0045) * ss(.006, .004, np.abs(q[:, 2])))
    for i in range(4):
        m.add(arc(.25, TAU * i / 4 + .112, TAU * (i + 1) / 4 + .088, hexprof(.018, .012), 'sgold', 12, 3, (Rm, c), deco=ticks))
    for i in range(4):
        a = TAU * i / 4 + .1; d = Rm @ A(math.cos(a), math.sin(a), 0); m.add(star3d(c + d * .25, axis, .062, .018, .024, up=d, rot=math.pi / 2))
        if i % 2 == 0: m.add(gem(c + d * .25 + axis * .021, axis, .016, .016, 'mgem', 6))
        m.add(taper(np.linspace(c + d * .06, c + d * .25, 4), [(0, .017), (1, .011)], 'sgold', 6, 1., axis, lo=(3, (0, 2, 4))))
    # ด้ามอีนาเมลเรียว + ลายกลุ่มดาว
    def shaft_deco(o):
        P = o.D['P']; y = P[:, 1]; th = np.arctan2(P[:, 2], P[:, 0]); s = th * .048
        for j in range(4):
            yc = .14 - j * .27; u = wrap(th - (j % 2) * math.pi / 4) ; uu = (np.angle(np.exp(2j * u)) / 2) * .078
            paint_star(o, uu, y - yc, .028, .085)
            o.put(crisp(uu - .016 * np.sin((y - yc) / .27 * TAU), .0028) * band(y, yc - .21, yc - .065), c=A(.42, .50, 1.), g=.7)
    m.add(rev([(0, -.90), (.064, -.89), (.076, -.60), (.083, -.20), (.077, .20), (.064, .30), (0, .31)], 14, 'enamel', Y, lo=8, deco=shaft_deco, w=[0] * 7))
    for y, r in ((.245, .086), (.005, .090), (-.265, .090), (-.535, .086), (-.80, .080)):
        m.add(torus((0, y, 0), Y, r - .002, .016, .022, 'sgold', 14, 6))
        if y in (.005, -.535): m.parts[-1].lo = None
    # หางปีกดาว
    WING = [(.00, .030), (.085, .095), (.055, .190), (-.045, .285), (-.285, .385), (-.165, .235), (-.150, .175), (-.275, .215), (-.155, .085), (-.085, .030)]
    for i, d in enumerate((X, Z, -X, -Z)):
        k = 1. if i % 2 == 0 else .50; fr = plane(A(0, -.90, 0), Y, d)
        def wd(o, fr=fr, k=k):
            q = uvw(o.D['P'], fr); u, v = q[:, 0], q[:, 1] / k / 1.2; Q = np.stack([u, v], 1)
            for i_, ln in enumerate(([(.02, .085), (-.04, .200), (-.215, .330)], [(-.03, .070), (-.11, .130), (-.225, .178)])):
                dd = seg_dist(Q, ln, pad=.08); enam(o, ss(.0165, .0145, dd)); lit(o, crisp(dd, .0036))
        m.add(blade([(u, v * k * 1.2) for u, v in WING], .016, .009, 'sgold', fr, deco=wd))
    m.add(rev([(0, -1.00), (.052, -.985), (.072, -.940), (.055, -.900), (.064, -.875), (.040, -.85), (0, -.84)], 14, 'sgold', Y, lo=7))
    for d in (X, -X, Z, -Z): m.add(gem(d * .066 + Y * -.938, d, .024, .022, 'sgem', 6))
    m.add(star3d((0, -1.13, 0), Z, .19, .040, .034, up=Y, long=[.13, .11, .19, .11]))
    m.add(star3d((0, -1.13, 0), X, .19, .040, .034, up=Y, long=[.13, .08, .19, .08]))
    m.add(gem((0, -1.13, .032), Z, .034, .028, 'mgem', 8), gem((0, -1.13, -.032), -Z, .034, .028, 'mgem', 8))
    return md

# ================= 2 ลูกดอกดาว =================
def starbolt():
    md = Model('starbolt', (1200, 300), boost=2.6, sk=.25); m = md.piece()
    P = [(0, .180), (.017, .060), (.030, .014), (.108, -.062), (.040, -.034), (.015, -.052), (0, -.130), (-.015, -.052), (-.040, -.034), (-.108, -.062), (-.030, .014), (-.017, .060)]
    P = ccw(np.array(P, float)); I = np.array([(x * .30, y * .42) for x, y in P])
    def face(o):
        q = o.D['P']; x, y = q[:, 0], q[:, 1]
        for a, b in (((0, .0), (0, .15)), ((0, .01), (.082, -.047)), ((0, .01), (-.082, -.047)), ((0, 0), (0, -.10))):
            d = seg_dist(q[:, :2], [a, b], pad=.02); o.put(crisp(d, .0016), c=WHITE, g=.95)
        d = seg_dist(q[:, :2], np.r_[P, P[:1]], pad=.02); lit(o, ss(.0028, .0018, d), .7)
    m.add(keep(plate(P, I, .019, 'xtal', (np.eye(3), A(0, 0, 0)), rim=.16, deco=face, boost=1.2)))
    V = ccw(np.array([(.145, 0), (.035, .020), (-.015, .052), (-.035, .018), (-.100, 0), (-.035, -.018), (-.015, -.052), (.035, -.020)], float))
    def fin(o): q = o.D['P']; lit(o, ss(.0032, .0022, seg_dist(q[:, [1, 2]], np.r_[V, V[:1]], pad=.02)), .9)
    m.add(plate(V, V * (.45, .30), .009, 'xtal', plane(A(0, 0, 0), Y, Z), rim=.2, deco=fin))
    for s in (1, -1):      # สันทองบน/ล่าง
        C = np.array([(0, .150, s * .006), (0, .095, s * .0165), (0, .030, s * .024), (0, -.040, s * .022), (0, -.135, s * .004)])
        m.add(bar(C, [.0015, .0065, .010, .0085, .0015], [.0015, .005, .007, .006, .0015], 'sgold', Z * s, lo=1))
        def bd(o):
            q = o.D['P']; paint_star(o, q[:, 0], q[:, 1] - .005, .016, .030, halo=False)
        m.add(star3d((0, .005, s * .025), Z, .052, .013, .0095, up=Y, long=[.070, .040, .058, .040]))
        m.add(gem((0, .005, s * .032), Z * s, .0125, .011, 'mgem', 6))
    return md

# ================= 3 ไจโรดารา =================
RINGS = [('r1', .150, .010, .019, A(.55, .75, .35)), ('r2', .199, .012, .025, A(-.70, .20, .68)), ('r3', .262, .013, .026, A(.15, .93, -.22))]
def gyro():
    md = Model('gyro', (6000, 1500), boost=2.2, sk=.4); c = md.piece('core')
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); V = np.array([v.co[:] for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
    turn = rotm((1, .4, .2), .35); V = V @ turn.T
    def core_deco(o):
        P = o.D['P']; r = np.linalg.norm(P, axis=1); o.put(ss(.072, .040, r), c=WHITE, g=1.); o.put(ss(.092, .118, r) * .9, c=WHITE, g=.9)
    for v in V: c.add(octa((0, 0, 0), v, .122, .030, n=5, mid=.34, deco=core_deco))
    for f in F:
        d = nrm(V[f].sum(0)); c.add(octa((0, 0, 0), d, .082, .022, n=3, mid=.52, deco=core_deco))
    c.add(ball((0, 0, 0), .046, 'sgem', 2)); c.parts[-1].lo = None      # ซ่อนอยู่ในหนาม
    for name, R, hr, hz, ax in RINGS:
        pc = md.piece(name); ax = nrm(ax); Rm = facing(ax, Z); idx = int(name[1])
        nt = {1: 24, 2: 36, 3: 48}[idx]
        def rd(o, Rm=Rm, R=R, hr=hr, hz=hz, nt=nt, idx=idx):
            q = o.D['P'] @ Rm; r = np.hypot(q[:, 0], q[:, 1]); th = np.arctan2(q[:, 1], q[:, 0]); z = q[:, 2]
            out = ss(R + hr * .55, R + hr * .8, r); side = ss(hz * .7, hz * .85, np.abs(z))
            s = th / TAU * nt; u = ((s % 1) - .5) * TAU * R / nt; big = (np.floor(s) % (nt // 8 if nt >= 16 else 2)) == 0
            enam(o, band(np.abs(z), -.001, hz * .50, .0008) * out)
            inlay(o, crisp(u, .0016) * band(np.abs(z), -.001, np.where(big, hz * .42, hz * .22), .0008) * out, .001)
            s8 = th / TAU * 8; u8 = ((s8 % 1) - .5) * TAU * R / 8      # ดาว + เส้นโคจรหน้าข้าง
            paint_star(o, u8 * 1., z, hz * .62, hz * .45, mask=out, halo=False)
            enam(o, side * band(r, R - hr * .45, R + hr * .45, .0008)); lit(o, side * crisp(r - R, .0016) * ss(.16, .2, np.abs((s8 % 1) - .5)))
        seg = {1: 40, 2: 52, 3: 64}[idx]
        for i in range(4): pc.add(arc(R, TAU * i / 4, TAU * (i + 1) / 4, diamond(hr, hz, .3), 'sgold', seg // 4, {1: 4, 2: 5, 3: 6}[idx], (Rm, A(0, 0, 0)), deco=rd))
        for i in range(4):
            a = TAU * i / 4; d = Rm @ A(math.cos(a), math.sin(a), 0); t = np.cross(ax, d)
            if idx == 3:      # ดาวแฉกยาวบนวงนอก (อยู่ในเปลือกของตัวเอง)
                pc.add(star3d(d * (R + .008), d, .040, .010, .016, up=ax, long=[.052, .034]))
                pc.add(octa(d * (R + .008), d, .036 if i % 2 == 0 else .030, .012, 'xtal', 4, .3, e_tip=.9))
            else:
                S = .030 if idx == 1 else .040
                pc.add(star3d(d * (R + hr * .7), d, S, S * .26, .009, up=ax))
                pc.add(gem(d * (R + hr * .7 + .006), d, S * .24, S * .24, 'mgem' if idx == 1 else 'sgem', 6))
            d2 = Rm @ A(math.cos(a + math.pi / 4), math.sin(a + math.pi / 4), 0)
            pc.add(gem(d2 * (R + hr * .9), d2, .0085, .009, 'sgem', 6))
    return md

# ================= 4 รัศมีดาว =================
def halo():
    md = Model('halo', (6000, 1500), boost=1.7, sk=.6); m = md.piece()
    def moon_ring(o):
        P = o.D['P']; x, y = P[:, 0], P[:, 1]; r = np.hypot(x, y); th = np.arctan2(y, x); top = ss(.012, .018, np.abs(P[:, 2]))
        enam(o, band(r, .213, .287) * top)
        k = np.round((th - math.pi / 2) / TAU * 8).astype(int) % 8; a = math.pi / 2 + np.round((th - math.pi / 2) / TAU * 8) / 8 * TAU
        u = -(x * -np.sin(a) + y * np.cos(a)); v = r - .250; R = .026; d = np.hypot(u, v)
        disc = ss(R + .0012, R - .0012, d)
        sh = np.array([9, -1.7, -1.0, -.45, 0, .45, 1.0, 1.7])[k] * R      # ข้างขึ้นข้างแรม: วงกลมเงาเลื่อน
        litm = disc * np.where(k == 0, 0., np.where(k == 4, 1., ss(R - .0012, R + .0012, np.hypot(u + np.sign(sh) * (2 * R - np.abs(sh)), v))))
        litm = np.where(np.isin(k, [1, 7]), disc * ss(R - .0012, R + .0012, np.hypot(u + np.where(k == 1, 1, -1) * R * .55, v)), np.where(np.isin(k, [2, 6]), disc * ss(-.001, .001, np.where(k == 2, u, -u)), np.where(np.isin(k, [3, 5]), disc * (1 - ss(R + .001, R - .001, np.hypot(u + np.where(k == 3, 1, -1) * R * .55, v)) * ss(.001, -.001, np.where(k == 3, u, -u)) * 1.), disc * (k == 4))))
        inlay(o, crisp(d - R - .0042, .0024) * top, .001); lit(o, litm * top, .9)
        a2 = a + TAU / 16 * np.sign(wrap(th - a)); u2 = x * -np.sin(a2) + y * np.cos(a2); paint_star(o, u2, r - .250, .016, .024, mask=top, halo=False)
    m.add(rev([(.205, -.016), (.214, -.028), (.286, -.028), (.295, -.016), (.295, .016), (.286, .028), (.214, .028), (.205, .016), (.205, -.016)], 48, 'sgold', Z, lo=0, w=[1] * 9, deco=moon_ring, up=Y))
    q = m.parts[-1]; l = rev([(.205, 0), (.214, -.028), (.295, -.016), (.295, .016), (.214, .028), (.205, 0)], 20, 'sgold', Z, lo=0, up=Y); q.lo = (l.V, l.F)
    for r in (.213, .287):
        for i in range(6): m.add(arc(r, TAU * i / 6, TAU * (i + 1) / 6 , quad(.0085, .0085), 'sgold', 8, 2, (np.eye(3), A(0, 0, .028 )))); m.parts[-1].lo = None
        for i in range(6): m.add(arc(r, TAU * i / 6, TAU * (i + 1) / 6, quad(.0085, .0085), 'sgold', 8, 2, (np.eye(3), A(0, 0, -.028)))); m.parts[-1].lo = None
    for i in range(12):
        a = math.pi / 2 + TAU * i / 12; d = A(math.cos(a), math.sin(a), 0); t = A(-math.sin(a), math.cos(a), 0); long = i % 2 == 0
        fr = plane(d * .285, d, t)
        if long:
            OUT = [(0, -.040), (.040, -.076), (.088, -.052), (.140, -.022), (.232, 0), (.140, .022), (.088, .052), (.040, .076), (0, .040)]
            KI = [(.020, 0), (.056, -.042), (.172, 0), (.056, .042)]
        else:
            OUT = [(0, -.036), (.028, -.056), (.058, -.040), (.122, 0), (.058, .040), (.028, .056), (0, .036)]
            KI = [(.016, 0), (.035, -.026), (.095, 0), (.035, .026)]
        def pd(o, fr=fr, long=long, KI=KI, OUT=OUT):
            q = uvw(o.D['P'], fr); u, v = q[:, 0], q[:, 1]; Q = np.stack([u, v], 1); d = seg_dist(Q, KI + KI[:1], pad=.03); enam(o, ss(.0125, .0110, d)); lit(o, crisp(d - .0062, .0022), .8)
            lit(o, ss(.0046, .0032, seg_dist(Q, OUT, pad=.03)) * ss(.012, .02, u), .7)
        m.add(blade(OUT, .015, .010, 'sgold', fr, deco=pd, rim=.22))
        L = KI[2][0] - KI[0][0]
        def xd(o, fr=fr, KI=KI):
            q = uvw(o.D['P'], fr); o.c = o.c * .72; o.g = o.g * .6; o.put(crisp(q[:, 1], .0018) * band(q[:, 0], KI[0][0] + .02, KI[2][0] - .012, .003), c=WHITE, g=.9)
        for s in (1, -1):
            P = np.array(KI); c = np.array(((KI[1][0]), 0.))
            rings = [np.c_[P, np.full(4, s * .012)], np.r_[c, s * (.038 if long else .032)][None]]
            st = np.concatenate([np.full((4, 2), .5), np.full((1, 2), 1.)])
            p = loft(rings, 'xtal', st=st, lo=(1, None), sharp=14, deco=xd); m.add(keep(p.xf(*fr)))
    # วงโคจรหลังกลีบ (กรอบชั้นสอง)
    for i in range(6): m.add(arc(.345, TAU * i / 6, TAU * (i + 1) / 6, hexprof(.008, .008), 'sgold', 10, 4, (np.eye(3), A(0, 0, 0))))
    for i in range(12):
        a = math.pi / 2 + TAU * (i + .5) / 12; d = A(math.cos(a), math.sin(a), 0); m.add(star3d(d * .345, Z, .034, .009, .013, up=d))
    def cs(o):
        P = o.D['P']; x, y = P[:, 0], P[:, 1]; top = ss(.004, .008, np.abs(P[:, 2]))
        f = star4(x, y, .165); enam(o, ss(1.04, .96, f) * top); lit(o, ss(1.04, .96, star4(x, y, .10)) * top, .9, WHITE)
    m.add(star3d((0, 0, 0), Z, .212, .056, .026, up=Y, deco=cs))
    m.add(gem((0, 0, .022), Z, .034, .032, 'sgem', 8), gem((0, 0, -.022), -Z, .034, .032, 'sgem', 8))
    return md

# ================= 5 จักรดารา =================
def wheel(P):      # (รัศมี, มุม, ความลึก) ของวงล้อในระนาบ XZ (หันหน้า +Y)
    return np.hypot(P[:, 0], P[:, 2]), np.arctan2(P[:, 2], P[:, 0]), P[:, 1]
def pol(r, a, y=0.): return A(r * math.cos(a), y, r * math.sin(a))
WR = np.stack([X, Z, -Y], 1)      # กรอบ: x,y ท้องถิ่น = X,Z
def rail(pc, R, hr, hz, y, n, seg=12, lo=3, cls='sgold', deco=None, off=0., tri=True):
    for i in range(n): pc.add(arc(R, off + TAU * i / n, off + TAU * (i + 1) / n, quad(hr * 1.15, hz * 1.15), cls, seg, lo, (WR, A(0, y, 0)), deco=deco, tri=tri))
# กลุ่มดาวของเราเอง 12 แบบ (พิกัดในแผ่น -1..1)
CONS = [
 ([(-.6, -.3), (-.2, .1), (.15, -.05), (.55, .45), (.35, -.5)], [(0, 1), (1, 2), (2, 3), (2, 4)]),
 ([(0, .65), (-.5, .15), (-.25, -.5), (.35, -.4), (.55, .2)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]),
 ([(-.65, .25), (-.3, -.35), (0, .2), (.3, -.35), (.65, .25)], [(0, 1), (1, 2), (2, 3), (3, 4)]),
 ([(.1, .6), (.1, .1), (-.45, -.35), (.55, -.45), (-.55, .3)], [(0, 1), (1, 2), (1, 3), (4, 2)]),
 ([(-.55, -.45), (-.45, .2), (.05, .55), (.5, .25), (.15, -.1), (.55, -.5)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]),
 ([(0, -.65), (-.15, -.15), (-.55, .35), (.2, .2), (.45, .55)], [(0, 1), (1, 2), (1, 3), (3, 4)]),
 ([(-.65, -.05), (-.2, .45), (.25, .15), (-.15, -.4), (.65, -.3)], [(0, 1), (1, 2), (2, 3), (3, 0), (2, 4)]),
 ([(.55, .45), (.0, .55), (-.45, .2), (-.45, -.3), (.0, -.6), (.45, -.35)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]),
 ([(-.5, .5), (-.2, .05), (-.55, -.45), (.25, .0), (.6, .35), (.5, -.4)], [(0, 1), (1, 2), (1, 3), (3, 4), (3, 5)]),
 ([(0, .68), (-.3, .2), (.3, .2), (0, -.2), (0, -.65)], [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4)]),
 ([(-.6, .1), (-.25, .5), (.1, .15), (.35, -.25), (.65, -.05), (-.1, -.55)], [(0, 1), (1, 2), (2, 3), (3, 4), (3, 5)]),
 ([(-.35, -.55), (-.55, .05), (-.1, .35), (.4, .55), (.55, -.05), (.2, -.4)], [(0, 1), (1, 2), (2, 3), (2, 4), (4, 5)])]
def zodiac():
    md = Model('zodiac', (6000, 1500), boost=1.0, sk=2.2)
    quadp = lambda hr, hz: [(-hr, -hz), (hr, -hz), (hr, hz), (-hr, hz)]
    def bandp(hr, hz, c=.018): return [(-hr, -hz + c), (-hr + c, -hz), (hr - c, -hz), (hr, -hz + c), (hr, hz - c), (hr - c, hz), (-hr + c, hz), (-hr, hz - c)]
    def arcs(pc, R, prof, lp, gap, seg, nlo, deco, y=0., off=math.pi / 2):
        for i in range(12): pc.add(arc(R, off + TAU * i / 12 + gap, off + TAU * (i + 1) / 12 - gap, prof, 'sgold', seg, nlo, (WR, A(0, y, 0)), lp=lp, deco=deco))
    # ---- r1 วงนอก: แถบอีนาเมลกว้าง ขอบทองนูน + 12 แผ่นกลุ่มดาวใหญ่ ----
    r1 = md.piece('r1'); R1, HW = 2.205, .225
    def band1(o):
        r, th, y = wheel(o.D['P']); d = r - R1; front = ss(.014, .020, np.abs(y + .04))
        enam(o, ss(.160, .156, np.abs(d)) * front); specks(o, .11, .010, ss(.14, .13, np.abs(d)) * front)
        inlay(o, crisp(np.abs(d) - .132, .006) * front, .001)
        s = ((th - math.pi / 2) / TAU * 12) % 1; u = (s - .5) * TAU / 12 * R1
        paint_star(o, u, d, .060, .105, mask=front, halo=False)
        for sx in (-1, 1):
            paint_star(o, u - sx * .17, d - sx * .055, .030, .036, mask=front, halo=False)
            lit(o, crisp(seg_dist(np.stack([u, d], 1), [(sx * .17, sx * .055), (sx * .27, -sx * .03)], pad=.05), .0045) * front, .8)
    arcs(r1, R1, bandp(HW, .030), quadp(HW, .030), .02, 4, 3, band1, -.04)
    for dr in (-.198, .198): arcs(r1, R1 + dr, quad(.030, .048), None, .032, 3, 1, None, -.04)
    for p in r1.parts[12:]: p.lo = None
    for i in range(12):
        a = math.pi / 2 - TAU * i / 12; c = pol(R1, a, -.04); er = pol(1, a); et = pol(1, a - math.pi / 2); pts, ln = CONS[i]
        def pd(o, c=c, er=er, et=et, pts=pts, ln=ln):
            q = o.D['P'] - c; u, v = q @ et, q @ er; d = np.hypot(u, v); front = ss(.030, .040, np.abs(q[:, 1]))
            enam(o, ss(.196, .192, d) * front); specks(o, .09, .008, ss(.185, .175, d) * front)
            inlay(o, ss(.194, .198, d) * front, .001)
            u2 = u * np.sign(q[:, 1] + 1e-9) * -1
            constel(o, u2 / .170, v / .170, pts, ln, .095, .040, front * ss(.180, .173, d))
        p = rev([(0, -.050), (.218, -.050), (.246, -.074), (.275, 0), (.246, .074), (.218, .050), (0, .050)], 14, 'sgold', Y, c, lo=0, up=pol(1, a), deco=pd, w=[0, 0, 1, .5, 1, 0, 0], boost=1.3)
        l = rev([(0, -.07), (.275, 0), (0, .07)], 10, 'sgold', Y, c, lo=0, up=pol(1, a)); p.lo = (l.V, l.F); r1.add(p)
        r1.add(sg(c + pol(.250, a, 0) + A(0, .055, 0), Y, .034, .030, 'mgem' if i % 3 == 0 else 'sgem'))
        b = a - TAU / 24
        r1.add(star3d(pol(R1, b, -.04), Y, .150, .030, .062, up=pol(1, b), long=[.150, .085, .150, .085], lite=True))
        r1.parts[-1].lo = None
        big = i % 3 == 0; r1.add(octa(pol(2.40, b, -.04), pol(1, b), .17 if big else .12, .055 if big else .042, 'xtal', 4, .25, up=(0, 1, 0), e_tip=.9))
    # ---- r2 วงกลาง: แถบขีดกว้าง + 12 ใบดาวชี้เข้า ----
    r2 = md.piece('r2'); R2, H2 = 1.70, .140
    def band2(o):
        r, th, y = wheel(o.D['P']); d = r - R2; front = ss(.014, .020, np.abs(y))
        enam(o, ss(.100, .096, np.abs(d)) * front); inlay(o, crisp(np.abs(d) - .118, .005) * front, .001)
        s = th / TAU * 72; u = ((s % 1) - .5) * TAU * R2 / 72; big = (np.floor(s) % 3) == 0
        inlay(o, crisp(u, np.where(big, .016, .009)) * band(d, np.where(big, -.085, -.010), .085, .002) * front, .001)
        lit(o, crisp(u, .0055) * band(d, -.070, .070, .002) * front * big, .9)
    arcs(r2, R2, bandp(H2, .032), quadp(H2, .032), .004, 4, 3, band2)
    for i in range(12):
        a = math.pi / 2 + TAU * i / 12; er = pol(1, a); et = pol(1, a + math.pi / 2); long = i % 2 == 0
        tip, sh, w = (1.22, 1.50, .105) if long else (1.36, 1.54, .085)
        def bl(o, a=a, er=er, et=et, tip=tip):
            q = o.D['P']; r = q @ er; u = q @ et; front = ss(.008, .014, np.abs(q[:, 1]))
            lit(o, crisp(u, .007) * band(r, tip + .07, 1.56, .004) * front, .9, WHITE)
        sect = [pol(sh, a) - et * w, pol(sh, a) + A(0, .055, 0), pol(sh, a) + et * w, pol(sh, a) - A(0, .055, 0)]
        rings = [pol(tip, a)[None], np.array(sect), pol(1.80, a)[None]]
        p = loft(rings, 'sgold', w=[np.ones(1), A(1, 0, 1, 0), np.ones(1)], st=np.zeros((6, 2)), lo=(1, None), sharp=25, deco=bl); r2.add(p)
        r2.add(sg(pol(1.70, a, .058), Y, .048 if long else .038, .040, 'mgem' if i % 3 == 0 else 'sgem', 8), sg(pol(1.70, a, -.058), -Y, .048 if long else .038, .040, 'sgem', 8))
    # ---- r3 ใน: ดาวสุริยะหลายแฉก (ยาวสลับสั้น) + วงโคจรเสี้ยว ----
    r3 = md.piece('r3'); Y3 = .06
    for i in range(16):
        a = math.pi / 2 + TAU * i / 16; er = pol(1, a); et = pol(1, a + math.pi / 2); long = i % 2 == 0
        tip, sh, w, h = (1.14, .50, .135, .058) if long else (.74, .42, .085, .046)
        def rd(o, er=er, et=et, tip=tip, long=long):
            q = o.D['P'] - A(0, Y3, 0); r = q @ er; u = q @ et; front = ss(.006, .012, np.abs(q[:, 1]))
            o.put((u > 0) * .5 * front, c=RECESS * 1.6)      # สันสองโทน
            lit(o, crisp(u, .0075 if long else .006) * band(r, .36, tip - .09, .004) * front, .9)
        sect = [pol(sh, a, Y3) - et * w, pol(sh, a, Y3) + A(0, h, 0), pol(sh, a, Y3) + et * w, pol(sh, a, Y3) - A(0, h, 0)]
        rings = [pol(.20, a, Y3)[None], np.array(sect), pol(tip, a, Y3)[None]]
        r3.add(loft(rings, 'sgold', w=[np.zeros(1), A(1, 0, 1, 0), np.ones(1)], st=np.zeros((6, 2)), lo=(1, None), sharp=25, deco=rd))
    # เสี้ยววงโคจร: หนาด้านล่าง ปลายแหลมสองข้างบน
    N = 36; t = np.linspace(0, 1, N + 1); ang = -math.pi / 2 + (t - .5) * math.radians(290); wid = .105 * np.sin(math.pi * t) ** .8; mid = .93
    rings = []
    for a, w in zip(ang, wid):
        rings.append(pol(mid, a, Y3)[None] if w < 1e-4 else np.array([pol(mid - w, a, Y3), pol(mid, a, Y3 + .040), pol(mid + w, a, Y3), pol(mid, a, Y3 - .040)]))
    def cres(o):
        r, th, y = wheel(o.D['P']); front = ss(.005, .010, np.abs(y - Y3)); tt = (((th + math.pi / 2 + math.pi) % TAU) - math.pi) / math.radians(290) + .5
        w = .105 * np.sin(math.pi * np.clip(tt, 0, 1)) ** .8; d = r - mid
        enam(o, ss(w * .62, w * .55, np.abs(d)) * front); s = tt * 16; u = ((s % 1) - .5) * math.radians(290) / 16 * mid
        lit(o, ss(.019, .014, np.hypot(u, d)) * front * ss(.02, .08, tt) * ss(.98, .92, tt), .9)
    p = loft(rings, 'sgold', w=[np.ones(len(q)) if len(q) == 1 else A(1, 0, 1, 0) for q in rings], st=np.zeros((sum(map(len, rings)), 2)), lo=None, sharp=30, deco=cres)
    lv, lf = _loft([rings[k] for k in range(0, N + 1, 3)], True); p.lo = (lv, outward(lv, lf)); r3.add(p)
    def sun(o):
        q = o.D['P'] - A(0, Y3, 0); x, z = q[:, 0], q[:, 2]; r = np.hypot(x, z); front = ss(.03, .045, np.abs(q[:, 1])); th = np.arctan2(z, x)
        enam(o, band(r, .185, .290, .002) * front); inlay(o, crisp(r - .238, .004) * front, .001)
        s = th / TAU * 16; paint_star(o, ((s % 1) - .5) * TAU * .238 / 16, r - .238, .024, .038, mask=front, halo=False)
        lit(o, crisp(r - .165, .008) * front, .9)
    p = rev([(0, -.085), (.15, -.082), (.29, -.072), (.33, -.04), (.33, .04), (.29, .072), (.15, .082), (0, .085)], 16, 'sgold', Y, (0, Y3, 0), lo=0, deco=sun, w=[0, 0, .5, 1, 1, .5, 0, 0])
    l = rev([(0, -.085), (.33, 0), (0, .085)], 10, 'sgold', Y, (0, Y3, 0), lo=0); p.lo = (l.V, l.F); r3.add(p)
    for k in (1, -1): r3.add(sg((0, Y3 + k * .082, 0), Y * k, .130, .090, 'sgem', 8, lo=True))
    return md

# ================= 6 คราส =================
def eclipse():
    md = Model('eclipse', (6000, 1500), boost=1.45); s = md.piece('sun'); SR = .46
    def face(o):
        x, z, y = o.D['P'][:, 0], o.D['P'][:, 2], o.D['P'][:, 1]; r = np.hypot(x, z); th = np.arctan2(z, x); front = ss(.02, .03, np.abs(y))
        for R in (.405, .300, .130): engrave(o, crisp(r - R, .0048) * front)
        lit(o, crisp(r - .437, .0055) * front, .95)
        k = th / TAU * 24; u = ((k % 1) - .5) * TAU * .352 / 24; v = r - .352
        engrave(o, crisp(np.abs(v) - .030 * np.clip(1 - (np.abs(u) / .040) ** 2, 0, 1), .0034) * ss(.046, .040, np.abs(u)) * front)      # กลีบรัศมี
        lit(o, ss(.0105, .0085, np.hypot(u - np.sign(u) * TAU * .352 / 48, v)) * front, .85)
        for j in range(8):      # คลื่นวนสงบ
            a = TAU * j / 8; t = np.linspace(0, 1, 26); ang = a + t * 1.55; rr = .145 + .135 * np.sin(t * math.pi * .5); arm = np.c_[rr * np.cos(ang), rr * np.sin(ang)]
            hook = np.c_[arm[-1, 0] + .035 * np.cos(ang[-1] + np.linspace(0, 4.2, 14)) - .035 * math.cos(ang[-1]), arm[-1, 1] + .035 * np.sin(ang[-1] + np.linspace(0, 4.2, 14)) - .035 * math.sin(ang[-1])]
            d = seg_dist(np.stack([x, z], 1), np.r_[arm, hook[1:]], pad=.03); engrave(o, crisp(d, .0050) * front)
        paint_star(o, x, z, .105, mask=front)
    s.add(rev([(0, -.062), (.130, -.060), (.300, -.050), (.415, -.045), (.428, -.066), (.462, -.052), (.475, 0), (.462, .052), (.428, .066), (.415, .045), (.300, .050), (.130, .060), (0, .062)], 48, 'sgold', Y, lo=0, deco=face, w=[0, 0, 0, 0, 1, 1, .6, 1, 1, 0, 0, 0, 0], boost=1.25))
    q = s.parts[-1]; l = rev([(0, -.062), (.415, -.05), (.475, 0), (.415, .05), (0, .062)], 24, 'sgold', Y, lo=0); q.lo = (l.V, l.F)
    for i in range(16):      # รัศมีคลื่น 16 เส้น ยาวสลับสั้น
        a = math.pi / 2 + TAU * i / 16; d = pol(1, a); t = pol(1, a + math.pi / 2); long = i % 2 == 0
        L = .345 if long else .235; w0 = .066 if long else .052; amp = .030 if long else .017; n = 14 if long else 10
        u = np.linspace(0, 1, n + 1); side = amp * np.sin(u * TAU * (1.0 if long else .75)) * (1 if i % 4 < 2 else 1)
        C = np.array([d * (.455 + L * k) + t * q_ for k, q_ in zip(u, side)])
        def rd(o, C=C):
            y = o.D['P'][:, 1]; d_ = seg_dist(o.D['P'][:, [0, 2]], C[1:-3][:, [0, 2]], pad=.03); front = ss(.004, .008, np.abs(y))
            engrave(o, ss(.0110, .0095, d_) * front); lit(o, crisp(d_, .0036) * front, .95)
        ww = w0 * (1 - u ** 1.5) * (1 + .12 * np.sin(u * math.pi)); ww[-1] = 0; hh = .032 * (1 - u ** 2.5); hh[-1] = 0
        rings = []
        for c_, t_, a_, b_ in zip(C, nrm(np.gradient(C, axis=0)), ww, hh):
            x_ = np.cross(Y, t_)
            rings.append(c_[None] if a_ < 1e-6 else np.array([c_ + x_ * a_, c_ + x_ * a_ * .55 + Y * b_ * .8, c_ + Y * b_, c_ - x_ * a_ * .55 + Y * b_ * .8, c_ - x_ * a_, c_ - x_ * a_ * .55 - Y * b_ * .8, c_ - Y * b_, c_ + x_ * a_ * .55 - Y * b_ * .8]))
        s.add(loft(rings, 'sgold', w=[np.full(len(r), .5) for r in rings], lo=(3 if long else 3, (0, 2, 4, 6)), deco=rd, sharp=38))
        if long: s.add(gem(d * .455 + A(0, .05, 0), Y, .026, .024, 'sgem', 6))
    s.add(gem((0, .056, 0), Y, .050, .040, 'sgem', 8), gem((0, -.056, 0), -Y, .050, .040, 'sgem', 8))
    # ---- จันทร์เสี้ยว ----
    mc = A(.20, .18, .03); m = md.piece('moon', mc); R = .50; off = A(-.215, .12); r2 = .40
    d0 = np.linalg.norm(off); x0 = (R * R - r2 * r2 + d0 * d0) / (2 * d0); h0 = math.sqrt(R * R - x0 * x0); base = math.atan2(off[1], off[0]); half = math.atan2(h0, x0)
    outer = lambda a: np.c_[R * np.cos(a), R * np.sin(a)]
    horn = [outer(A(base + half))[0], outer(A(base - half))[0]]
    bi = [math.atan2(*(p - off)[::-1]) for p in horn]
    N = 30; ao_ = np.linspace(base + half, base + TAU - half, N + 1); PO = outer(ao_)
    am = base + math.pi; w_ = abs((bi[0] - am + math.pi) % TAU - math.pi); ai = np.linspace(am - w_, am + w_, N + 1)
    PI_ = off + r2 * np.c_[np.cos(ai), np.sin(ai)]
    fr = np.stack([X, Z, -Y], 1)
    def sect(k):      # หน้าตัดของเสี้ยวที่สถานี k
        o_, i_ = PO[k], PI_[k]
        if k in (0, N): return A(mc[0] + o_[0], mc[1], mc[2] + o_[1])[None]
        w = o_ - i_; L = np.linalg.norm(w); e = w / max(L, 1e-9); b = min(.042, L * .28); b2 = min(.062, L * .40)
        pts = [(i_, 0), (i_ + e * b * .35, .030), (i_ + e * b, .030), (i_ + e * b2, .020), (o_ - e * b2, .020), (o_ - e * b, .036), (o_ - e * b * .35, .036), (o_, 0)]
        ring = [(p, h) for p, h in pts] + [(p, -h) for p, h in pts[-2:0:-1]]
        return np.array([(mc[0] + p[0], mc[1] + h * min(1, .35 + L * 6), mc[2] + p[1]) for p, h in ring])
    def md_(o):
        q = o.D['P'] - mc; u, v = q[:, 0], q[:, 2]; y = q[:, 1]; front = ss(.008, .013, np.abs(y))
        d_o = R - np.hypot(u, v); d_i = np.hypot(u - off[0], v - off[1]) - r2; dmin = np.minimum(d_o, d_i)
        body = ss(.036, .040, dmin) * front
        enam(o, body); specks(o, .060, .0075, body)
        inlay(o, crisp(dmin - .054, .0042) * front, .001)
        lit(o, crisp(dmin - .0175, .0050) * front, .95)
        inlay(o, ss(.017, .012, dmin), .0); o.put(ss(.012, .008, dmin), c=SILVER, m=1, r=.2, g=0)
        pts = [(.20, -.36), (.33, -.19), (.37, .02), (.30, .22), (.12, -.40), (.40, -.10)]
        constel(o, u, v, [(.315, -.175), (.205, -.345), (.375, .035), (.305, .215), (.045, -.385)], [(1, 0), (0, 2), (2, 3), (1, 4)], .011, .0036, body)
    rings = [sect(k) for k in range(N + 1)]
    p = loft(rings, 'sgold', st=np.concatenate([np.full((len(q), 2), k / N) for k, q in enumerate(rings)]), lo=None, w=[np.zeros(len(q)) for q in rings], deco=md_, sharp=35, boost=1.35)
    lr = [r if len(r) == 1 else r[[0, 2, 5, 7, 9, 12]] for r in rings[::3]]; lv, lf = _loft(lr, True); p.lo = (lv, outward(lv, lf)); m.add(p)
    for k, L in ((0, .10), (N, .085)):      # ดาวที่ปลายเสี้ยว
        c = A(mc[0] + PO[k][0], mc[1], mc[2] + PO[k][1]); m.add(star3d(c, Y, L, L * .22, .028, long=[L, L * .7, L, L * .7]))
        m.add(gem(c + A(0, .022, 0), Y, L * .18, .02, 'mgem', 6))
    return md

# ================= 7 ปริซึมพิพากษา =================
def prism():
    md = Model('prism', (6000, 1500), boost=1.15, sk=1.3); m = md.piece()
    FA = math.pi / 2 + np.arange(6) * TAU / 6      # หกหน้าหลัก
    ZS, AS = [.30, .66, 1.30, 1.94, 2.48], [0, .112, .142, .175, 0]      # ความสูง / ระยะถึงหน้า
    def ap(z): return np.interp(z, ZS, AS)
    def cring(z, a):
        w = a * .46; return np.array([(a * math.cos(t) - k * w * math.sin(t), a * math.sin(t) + k * w * math.cos(t), z) for t in FA for k in (-1, 1)])
    rings = [A(0, 0, ZS[0])[None]] + [cring(z, a) for z, a in zip(ZS[1:-1], AS[1:-1])] + [A(0, 0, ZS[-1])[None]]
    st = np.concatenate([np.full((len(q), 2), (q[0][2] - .3) / 2.18) for q in rings])
    PAL = [(0, A(.016, .006, .11)), (.35, A(.085, .040, .48)), (.65, A(.22, .19, .90)), (1., A(.60, .63, 1.))]
    def inner(o):
        P = o.D['P']; x, y, z = P[:, 0], P[:, 1], P[:, 2]
        k = np.argmax(np.stack([x * math.cos(t) + y * math.sin(t) for t in FA], 1), 1); t = FA[k]
        s = -x * np.sin(t) + y * np.cos(t); a = np.maximum(ap(z), .01); hw = a * .46
        seg = np.digitize(z, [.66, 1.30, 1.94])      # โทนต่างกันชัดต่อหน้า/ต่อชั้น
        tone = np.array([[.20, .78, .34, .92, .12, .58], [.34, .92, .14, .66, .28, .80], [.14, .62, .30, .84, .08, .48], [.55, .98, .24, .80, .40, .90]])[seg, k]
        tone = np.where(np.abs(s) > hw, np.minimum(tone + .22, 1), tone)      # มุมตัด
        o.c = np.stack([np.interp(tone, [p for p, _ in PAL], [c[i] for _, c in PAL]) for i in range(3)], 1); o.g = .02 + .10 * ss(.6, 1., tone)
        o.put(ss(1., .2, np.hypot(s / .052, (z - 1.52) / .30)) * .45, c=A(.42, .36, 1.), g=.45)
        paint_star(o, s, z - 1.52, .058, .34, halo=False)
        for zz_, rr in ((2.03, .022), (.98, .026)): paint_star(o, s, z - zz_, rr, rr * 2.8, halo=False)
        o.put(crisp(s, .0042) * band(z, .55, 2.22, .01), c=WHITE, g=.95)
    m.add(keep(loft(rings, 'xtal', st=st, lo=(1, None), sharp=14, deco=inner, boost=1.25)))
    def sword(i, t, z0, z1, rs, w, h, flare, deco_line=True, lo=True, cls='sgold'):
        """ใบดาบตรง หน้าตัดเพชร: rs(z) = ระยะผิวด้านใน · ร่องเรืองกลางสันนอก"""
        er = A(math.cos(t), math.sin(t), 0); et = A(-math.sin(t), math.cos(t), 0); L = z1 - z0
        U = [0, .10, .22, .36, .50, .64, .77, .88, 1.]; rr = []
        for u in U:
            z = z0 + L * u; wd = w * interp(u, [(0, .72), (.14, 1.), (.55, .80), (.66, .98), (.80, .62), (1, 0)]); hd = h * (1 - .55 * u)
            c = er * (rs(z) + flare * max(u - .7, 0) / .3) + Z * z
            if u >= 1: rr.append((c + er * hd)[None]); continue
            rr.append(np.array([c - et * wd * .55, c + et * wd * .55, c + et * wd + er * hd * .7, c + et * wd * .30 + er * hd * 1.7, c + et * wd * .10 + er * hd * 1.45,
                                c - et * wd * .10 + er * hd * 1.45, c - et * wd * .30 + er * hd * 1.7, c - et * wd + er * hd * .7]))
        def dl(o, er=er, et=et):
            q = o.D['P']; u = q @ et; zz_ = q[:, 2]; out = ss(.3, .7, o.D['N'] @ er)
            k = band(zz_, z0 + L * .12, z0 + L * .86, .004) * out
            engrave(o, crisp(np.abs(u) - w * .42, .0040) * k); enam(o, ss(w * .20, w * .17, np.abs(u)) * k); lit(o, crisp(u, .0062) * k, .95)
            paint_star(o, u, zz_ - (z0 + L * .22), w * .36, w * .9, mask=out, halo=False)
        st = np.concatenate([np.stack([np.full(len(q), u), np.arange(len(q)) * .02], 1) for u, q in zip(U, rr)])
        p = loft(rr, cls, st=st, w=[np.full(len(q), .0) if len(q) == 1 else A(0, 0, 1, .6, 0, 0, .6, 1) for q in rr], lo=None, sharp=28, deco=dl if deco_line else None)
        if lo:
            lv, lf = _loft([q if len(q) == 1 else q[[0, 1, 2, 7]][[0, 1, 2, 3]] for q in (rr[0], rr[1], rr[5], rr[-1])], True); p.lo = (lv, outward(lv, lf))
        return p
    # ---- ฐาน: เบ้าดาวเหลี่ยม + ดาบ 6 เล่ม + เดือยแหลมถึงจุดกำเนิด ----
    def hexrev(prof, cls='sgold', n=6, lo=6, deco=None, a0=math.pi / 3):
        w_ = [1 if 0 < i < len(prof) - 1 else 0 for i in range(len(prof))]; return revolve(prof, n, cls, None, lo=lo, w=w_, sharp=24, deco=deco, a0=a0)
    def cdeco(o):
        z = o.D['P'][:, 2]; lit(o, crisp(z - .455, .0075), .9); engrave(o, crisp(z - .425, .004) + crisp(z - .485, .004))
    m.add(hexrev([(0, .30), (.085, .315), (.135, .355), (.120, .375), (.185, .40), (.200, .43), (.200, .48), (.180, .51), (.140, .525), (.150, .545), (.115, .575), (0, .575)], deco=cdeco))
    for i, t in enumerate(FA):
        long = i % 2 == 0; z1 = 1.20 if long else .76
        m.add(sword(i, t, .47, z1, lambda z: max(ap(z) + .012, .160 - (z - .47) * .25), .100 if long else .084, .027, .062))
        d = A(math.cos(t), math.sin(t), 0); m.add(gem(d * .176 + Z * .455, d, .030, .026, 'sgem' if long else 'mgem', 8))
    def sdeco(o):
        q = o.D['P']; th = np.arctan2(q[:, 1], q[:, 0]); u = (((th - math.pi / 2) / (TAU / 6) + .5) % 1 - .5) * TAU / 6 * np.hypot(q[:, 0], q[:, 1])
        lit(o, crisp(u, .0055) * band(q[:, 2], .06, .27, .006), .9)
    m.add(revolve([(0, 0), (.022, .075), (.050, .175), (.092, .245), (.040, .262), (.060, .285), (.105, .315), (0, .345)], 6, 'sgold', None, lo=6, w=[1, .3, .3, 1, 0, .5, 1, 0], sharp=24, deco=sdeco, a0=math.pi / 2))
    # ---- ปลอกดาวที่บ่า + ใบสั้นชี้ขึ้น ----
    zc = 2.00; a_ = float(ap(zc)) / math.cos(math.pi / 6)
    def nd_(o): z = o.D['P'][:, 2]; lit(o, crisp(z - zc, .0065), .9)
    prof = [(a_ - .030, zc - .060), (a_ + .030, zc - .040), (a_ + .052, zc - .012), (a_ + .052, zc + .012), (a_ + .026, zc + .040), (a_ - .050, zc + .050), (a_ - .030, zc - .060)]
    m.add(revolve(prof, 6, 'sgold', None, lo=6, w=[0, 1, 1, 1, 1, 0, 0], sharp=24, deco=nd_, a0=math.pi / 3))
    for i, t in enumerate(FA):
        m.add(sword(i, t, 2.00, 2.30, lambda z: ap(2.0) + .012 - (z - 2.0) * .12, .044, .015, .018, deco_line=True))
        v = t + math.pi / 6; d = A(math.cos(v), math.sin(v), 0)
        m.add(spike(d * (a_ + .02) + Z * zc, d * (a_ + .105) + Z * (zc - .085), .024, 'sgold', seg=6, n=3, up=(-d[1], d[0], 0)))
        m.add(sg(d * (a_ + .052) + Z * zc, d, .024, .022, 'sgem', 6))
    # ---- ผลึกบริวาร 6 แท่ง งอกจากเบ้าฐาน เอนออกเหมือนกลีบ (ข้างสูง หน้า/หลังเตี้ย) ----
    for i in range(6):
        t = FA[i] + math.pi / 6; d = A(math.cos(t), math.sin(t), 0); e = A(-math.sin(t), math.cos(t), 0)
        side = abs(math.sin(t)) < .5
        p0 = d * .125 + Z * .40; p1 = (d * .60 + Z * 1.62) if side else (d * .55 + Z * 1.18); r = .092 if side else .078
        L = np.linalg.norm(p1 - p0); ax = (p1 - p0) / L; n_ = np.cross(e, ax); n_ = n_ if n_ @ d > 0 else -n_
        def ring(u, k, p0=p0, ax=ax, L=L, n_=n_, e=e, r=r): return np.array([p0 + ax * (L * u) + n_ * (r * k * math.cos(q)) + e * (r * k * math.sin(q)) for q in np.arange(6) / 6 * TAU])
        us = (0, .16, .56, .72, 1.); rr = [p0[None], ring(.16, .62), ring(.56, 1.), ring(.72, .88), p1[None]]
        def sd(o, p0=p0, ax=ax, e=e, L=L, i=i):
            q = o.D['P'] - p0; u = q @ e; z = q @ ax
            o.put(crisp(u, .0046) * band(z, L * .22, L * .88, .006), c=WHITE, g=.9); paint_star(o, u, z - L * .60, .034, .13, halo=False)
        st = np.concatenate([np.full((len(q), 2), u) for u, q in zip(us, rr)])
        m.add(keep(loft(rr, 'xtal', st=st, lo=(1, None), sharp=14, deco=sd)))
        for k_, (dz, sc) in enumerate(((.10, .42), (-.10, .34))):      # ผลึกลูกข้างโคน
            q0 = p0 + e * dz * .5 + Z * .02; q1 = q0 + (ax + e * dz * 3.2) * L * sc
            m.add(spike(q0, q1, .034, 'xtal', seg=5, n=3, up=e))
    # ---- มงกุฎดาว (บางลง) ----
    m.add(hexrev([(0, 2.37), (.050, 2.39), (.066, 2.42), (.045, 2.445), (.058, 2.46), (.030, 2.50), (0, 2.51)]))
    for i in range(6):
        a = math.pi / 2 + TAU * i / 6; d = A(math.cos(a), math.sin(a), 0); big = i % 2 == 0
        m.add(spike(d * .045 + Z * 2.43, d * (.175 if big else .125) + Z * (2.65 if big else 2.56), .020 if big else .016, 'sgold', bend=d * .045, seg=6, n=4, up=(-d[1], d[0], 0)))
    m.add(star3d((0, 0, 2.63), Y, .17, .024, .028, long=[.19, .11, .17, .11]), star3d((0, 0, 2.63), X, .17, .024, .028, up=Z, long=[.19, .11, .17, .11]))
    m.add(gem((0, .026, 2.63), Y, .028, .028, 'mgem', 8), gem((0, -.026, 2.63), -Y, .028, .028, 'mgem', 8))
    return md

def gem(c, normal, r, h=None, cls='sgem', n=6):
    p = fxkit.gem(c, normal, r, h, cls, n); p.boost = 1.0; return p
ALL = dict(astrolance=astrolance, starbolt=starbolt, gyro=gyro, halo=halo, zodiac=zodiac, eclipse=eclipse, prism=prism)
VIEWS = dict(astrolance=(38, 24, 0, 6), starbolt=(55, 42, 90, 80), gyro=(70, 20, 0, 4), halo=(75, 58, 90, 88), zodiac=(68, 12, 90, 0), eclipse=(62, 14, 90, 0), prism=(68, 14, 0, 4))

# มุมใกล้: (ชื่อ, az, el, ซูม, จุดเล็ง)
CLOSE = [('astrolance', 50, 28, 2.2, (0, .65, 0)), ('astrolance', 40, 30, 2.6, (0, -1.0, 0)), ('starbolt', 62, 55, 1.15, None), ('gyro', 70, 20, 1.5, None),
         ('halo', 80, 65, 1.6, (0, .2, 0)), ('eclipse', 90, 0, 1.45, None), ('zodiac', 90, 0, 3.6, (.8, 0, 1.7)), ('prism', 68, 8, 1.7, (0, 0, 1.3))]
