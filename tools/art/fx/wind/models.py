# ของแข็งประจำธาตุลม 7 ชิ้น
from common import *
from fxkit import _loft

# ================= 1 ดาบหยก =================
def jadeblade():
    md = Model('jadeblade', (6000, 1500), boost=1.3); m = md.piece()
    ys = np.r_[np.linspace(-.40, .80, 19), .84, .88, .92, .955, .98, 1.0]
    zc = lambda y: .050 * np.clip((y + .4) / 1.4, 0, 1) ** 2.2
    C = np.c_[0 * ys, ys, zc(ys)]
    W = interp(ys, [(-.40, .095), (-.28, .078), (0, .090), (.35, .120), (.62, .142), (.80, .118), (.92, .066), (.98, .024), (1.0, 0)]); W[-1] = 0
    H = interp(ys, [(-.4, .034), (.4, .030), (.85, .022), (1.0, 0)])
    bl = blade(C, W, W, H, 'jade', up=X, sec=12, lo=2, lsec=6, sharp=28, boost=1.2)
    def paint(o):
        y, u = o.D['P'][:, 1], o.D['st'][:, 1]; ww = np.interp(y, ys, W); v = u * ww
        o.put(ss(.60, .74, np.abs(u)), c=JADEL, r=.12); glow(o, ss(.80, .92, np.abs(u)), .8)
        engrave(o, crisp(np.abs(u) - .62, .045) * ss(-.34, -.3, y) * ss(.93, .86, y), .004)
        uv = np.c_[y, v]; mid = ss(.60, .50, np.abs(u))
        lv = lambda q: .017 * np.sin((q + .30) * TAU / .52)      # ลายเมฆเส้นเดียวไหลตามร่องดาบ
        q = np.linspace(-.30, .78, 60); line = stroke(uv, np.c_[q, lv(q)], .0052)
        for y0 in (-.17, .09, .35, .61):
            s_ = 1 if lv(y0) > 0 else -1; R_ = .031; S_ = spiral2(R_, 1.05, 30, -s_, -s_ * math.pi / 2) + (y0, lv(y0) + s_ * R_)
            line = np.maximum(line, stroke(uv, S_, .0034))
        glow(o, line * mid, .75); o.put((stroke(uv, np.c_[q, lv(q)], .0125) - line).clip(0, 1) * mid, c=JADED)
        o.put(crisp(seg_dist(uv, [(.80, 0), (.85, .022), (.92, 0), (.85, -.022), (.80, 0)]), .0045) * mid, c=GOLDC, m=1, r=.3, g=0)
    bl.deco = paint; m.add(bl)
    # เกราะโคนดาบทอง + อัญมณี
    m.add(feather((0, -.45, 0), (0, -.11, zc(-.11)), .058, .050, up=X, kind='gold', n=8, lo=2, asym=1.))
    for s in (1, -1): m.add(gembox((s * .048, -.335, 0), (s, 0, 0), .034, .026))
    # การ์ดปีกเมฆ
    def collar(o):
        P = o.D['P']; th = np.arctan2(P[:, 2], P[:, 0]); engrave(o, crisp(P[:, 1] + .445 - .018 * np.abs(np.sin(th * 4)), .0036))
    m.add(rev([(0, -.525), (.052, -.515), (.076, -.470), (.070, -.425), (.048, -.385), (0, -.378)], 12, 'wgold', Y, lo=8, deco=collar))
    for s in (1, -1):
        base = A(0, -.465, s * .050)
        for i, (tip, w, bd, dx) in enumerate((((0, -.265, s * .405), .058, (0, -.15, s * .02), 0), ((0, -.465, s * .385), .052, (0, -.085, s * .03), .010), ((0, -.585, s * .300), .046, (0, -.045, s * .035), -.010))):
            m.add(feather(base + A(dx, -.012 * i, 0), tip, w, .030 - .003 * i, up=X, bend=bd, kind='gold', n=9, lo=2, lsec=6, asym=.8, side=(0, -1, 0), quill=.7 if i == 0 else 0))
        m.add(curl((0, -.475, s * .130), (0, 0, s), (0, 1, 0), .062, .017, 'wgold', 1.25, 16, 6, flip=1, a0=-math.pi / 2, lo=(3, None)))
        for sx in (1, -1): m.add(gembox((sx * .062, -.458, 0), (sx, 0, 0), .030, .022) if s > 0 else [])
    # ด้ามพันไหม
    def wrap_(o):
        P = o.D['P']; y = P[:, 1]; th = np.arctan2(P[:, 2], P[:, 0]); s = th / TAU * 6; d = np.abs((s % 1) - .5) * .09; y2 = ((y - d) / .062) % 1; y3 = ((y + d) / .062) % 1
        o.put(np.maximum(ss(.12, .06, np.abs(y2 - .5)), ss(.12, .06, np.abs(y3 - .5))), c=SILKL, h=.004, r=.45)
        o.put(np.maximum(ss(.035, .015, np.abs(y2 - .5)), ss(.035, .015, np.abs(y3 - .5))), c=GOLDC, m=1, r=.3)
    m.add(rev([(0, -.735), (.036, -.735), (.042, -.66), (.040, -.60), (.044, -.52), (0, -.52)], 12, 'silk', Y, lo=6, w=[0] * 6, deco=wrap_))
    for y, r in ((-.73, .046), (-.625, .046), (-.525, .052)): m.add(torus((0, y, 0), Y, r, .010, .014, 'wgold', 12, 6))
    # ห่วงท้าย
    def ring_(o):
        P = o.D['P']; a = np.arctan2(P[:, 2], P[:, 1] + .815); engrave(o, crisp(np.hypot(P[:, 2], P[:, 1] + .815) - .068 - .006 * np.sin(a * 10), .0034))
    m.add(torus((0, -.815, 0), X, .068, .022, .018, 'wgold', 20, 10, deco=ring_))
    m.add(gembox((0, -.743, 0), (1, 0, 0), .020, .016, 6, False)); m.add(gembox((0, -.743, 0), (-1, 0, 0), .020, .016, 6, False))
    for s in (1, -1):      # พู่ไหมสองสาย
        C = spline([(0, -.865, s * .030), (0, -.93, s * .105), (0, -.99, s * .10), (0, -1.06, s * .17), (0, -1.14, s * .215)], 16)
        Wt = interp(np.linspace(0, 1, 17), [(0, .016), (.2, .036), (.6, .048), (.85, .056), (1, 0)]); Wt[-1] = 0
        r = blade(C + A(s * .010, 0, 0), Wt, Wt * .8, .013, 'silk', up=X, sec=6, lo=2, sharp=40)
        def silk(o, s=s):
            u, sl = o.D['st'][:, 1], o.D['st'][:, 0]; o.put(crisp(np.abs(u) - .72, .09), c=GOLDC, m=1, r=.3); o.put(ss(.86, .96, np.abs(u)), c=SILKL); o.put(crisp(u, .07) * .8, c=SILKL); o.put(crisp(sl - .23, .006), c=GOLDC, m=1, r=.3)
        r.deco = silk; m.add(r)
        m.add(rev([(0, -.022), (.017, -.010), (.017, .010), (0, .022)], 8, 'wgold', nrm(A(0, -1, s * .6)), (s * .010, -.885, s * .052), lo=5))
    return shift(md, (0, .145, 0))

# ================= 2 จันทร์เสี้ยว =================
def crescent():
    md = Model('crescent', (6000, 1500), boost=2.0); m = md.piece()
    a0, a1 = math.radians(-35), math.radians(215); n = 44
    t = .5 - .5 * np.cos(np.linspace(0, 1, n + 1) * math.pi) * .6 - .2 * (1 - 2 * np.linspace(0, 1, n + 1)); th = a0 + (a1 - a0) * t
    wd = lambda t: .200 * np.sin(np.clip(t, 0, 1) * math.pi) ** .78
    W = wd(t); W[0] = W[-1] = 0; Ro = .455 + .030 * np.sin(t * math.pi); rc = Ro - W / 2
    C = np.c_[rc * np.cos(th), rc * np.sin(th), 0 * th]
    H = .040 * np.sin(np.clip(t, .0, 1) * math.pi) ** .45; H[0] = H[-1] = 0
    bl = blade(C, W / 2, W / 2, H, 'jade', up=Z, sec=12, lo=2, lsec=6, sharp=28)
    def paint(o):
        P, u = o.D['P'], o.D['st'][:, 1]; r = np.hypot(P[:, 0], P[:, 1]); a = (np.arctan2(P[:, 1], P[:, 0]) - a0) % TAU; tt = a / (a1 - a0)
        o.put(ss(.55, .72, np.abs(u)), c=JADEL, r=.12); glow(o, ss(.76, .90, np.abs(u)), .85)
        engrave(o, crisp(np.abs(u) - .56, .05) * ss(.05, .1, tt) * ss(.95, .9, tt), .004)
        uv = np.c_[tt * 1.1, (r - np.interp(tt, t, rc))]
        k = 0
        for i, x in enumerate((.20, .42, .68, .88)): k = np.maximum(k, cloud(uv, (x, -.014), .030, .0046, flip=1 if i % 2 else -1, a0=math.pi / 2, tail=1.2))
        glow(o, k * ss(.55, .45, np.abs(u)), .5)
    bl.deco = paint; m.add(bl)
    # สันหลังเกล็ดขนนกทอง (เรียงซ้อนไปทางเดียวกัน)
    nf = 9
    for i in range(nf):
        k = .10 + .80 * i / (nf - 1); k1 = min(k + .15, .975)
        def pt(k, off, z): a = a0 + (a1 - a0) * k; r = .455 + .030 * math.sin(k * math.pi) - wd(k) / 2 + wd(k) * off; return A(r * math.cos(a), r * math.sin(a), z)
        hz = lambda k: .040 * math.sin(k * math.pi) ** .45
        for s in (1, -1):
            f = feather(pt(k, .08, s * (hz(k) - .006)), pt(k1, .62, s * (hz(k1) + .012)), .040 * (.55 + .45 * math.sin(k * math.pi)), .014, up=(0, 0, s), kind='gold', n=6, lo=3, asym=.9, tipw=.34)
            m.add(f)
        a = a0 + (a1 - a0) * (k + .06); ro = .455 + .030 * math.sin((k + .06) * math.pi)
        rr = lambda da, dr: A((ro + dr) * math.cos(a + da), (ro + dr) * math.sin(a + da), 0)      # หนามขนนกโผล่พ้นขอบนอก
        if 0 < i < nf - 1: m.add(taper(curve([rr(-.10, -.030), rr(0, .004), rr(.13, .040)], 6), [(0, .018), (.4, .014), (1, 0)], 'wgold', 5, .7, Z, lo=(3, (0, 2, 4))))
    # สะพานอัญมณีผ่านแกนหมุน
    def inner(deg): k = (math.radians(deg) - a0) / (a1 - a0); a = math.radians(deg); r = .455 + .030 * math.sin(k * math.pi) - wd(k) * .75; return A(r * math.cos(a), r * math.sin(a), 0)
    for d0 in (4, 176):
        P0 = inner(d0); r0 = np.linalg.norm(P0); a = math.radians(d0); Q = lambda da, k: A(r0 * k * math.cos(a + da), r0 * k * math.sin(a + da), 0)
        C = bez([P0, Q(.55, .80), Q(1.20, .40), Q(.95, .06)], 14)
        def br(o): P = o.D['P']; o.put(crisp(ns(P, 30, 3) - .5, .05) * .5, c=GOLDD)
        m.add(ex(taper(C, [(0, .030), (.2, .024), (.6, .015), (1, .024)], 'wgold', 8, .8, Z, lo=(2, (0, 2, 4, 6)), deco=br)))
        m.add(curl(Q(.20, .66), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), .052, .012, 'wgold', 1.2, 14, 5, flip=1, a0=math.pi, lo=(3, None)))
    m.add(torus((0, 0, 0), Z, .058, .016, .022, 'wgold', 20, 10))
    for s in (1, -1): m.add(gem((0, 0, s * .014), (0, 0, s), .048, .040, 'mint', 10, boost=2.0))
    return md

# ================= 3 ขนนกคม =================
def plume():
    md = Model('plume', (1200, 300), boost=3.4); m = md.piece()
    ry = np.linspace(-.25, .20, 9)
    m.add(tube(np.c_[0 * ry, ry, 0 * ry], interp(ry, [(-.25, .0), (-.232, .011), (-.14, .0105), (.2, .0035)]), 'wgold', 6, 1., Z, lo=(3, (0, 2, 4))))
    # แผ่นขนผืนเดียว ฝั่งกว้าง/แคบ มีรอยแหวกเฉียง
    K = np.array([(-.165, .006, .006), (-.135, .036, .022), (-.085, .056, .032), (-.040, .061, .035), (-.022, .062, .036), (-.014, .026, .036), (-.004, .060, .036), (.030, .060, .035),
                  (.044, .058, .014), (.054, .057, .033), (.082, .054, .031), (.092, .022, .030), (.100, .048, .029), (.150, .037, .023), (.205, .020, .013), (.265, 0, 0)])
    ys = K[:, 0]; wa, wb = K[:, 1], K[:, 2]; cx = -.012 * np.clip((ys - .05) / .215, 0, 1) ** 2
    vane = blade(np.c_[cx, ys, 0 * ys], wa, wb, interp(ys, [(-.165, .006), (-.08, .0085), (.15, .0065), (.265, 0)]), 'white', up=Z, sec=8, lo=1, lsec=4, sharp=40)
    def vp(o):
        P = o.D['P']; y = P[:, 1]; u = o.D['st'][:, 1]; x = P[:, 0] - np.interp(y, ys, cx); ax = np.abs(x); k = ss(-.16, .25, y)
        o.c[:] = mix(tile(WHITEF * .72, o.n), TIPF * .85, ss(.45, .92, k + .12 * np.abs(u))); o.put(ss(-.08, -.16, y) * .6, c=FSHADE * .8); o.put(ss(.84, 1., k) * .7, c=JADED * 1.4)
        o.put(crisp((y - ax * .9) / .034 % 1 * .034 - .017, .0024) * ss(.008, .014, ax) * ss(.95, .8, np.abs(u)), c=JADED * 1.8, h=-.003)
        o.put(ss(.78, .92, np.abs(u)), c=JADEL, g=.12); o.put(crisp(x, .0062) * ss(.23, .18, y), c=GOLDC, m=1, r=.3); glow(o, crisp(np.abs(x) - .0105, .0024) * ss(-.02, .06, y) * ss(.21, .16, y), .85)
    vane.deco = vp
    def sweep(q):      # เฉียงขอบไปทางปลาย → รอยแหวกเป็นตัว V
        def f(V): V = V.copy(); V[:, 1] += .55 * np.abs(V[:, 0]) * np.clip((.265 - V[:, 1]) / .12, 0, 1); return V
        return warp(q, f)
    m.add(sweep(vane))
    for s in (1, -1): m.add(feather((s * .002, -.150, s * .002), (s * .050, -.092, 0), .014, .006, up=Z, bend=(s * .016, -.004, 0), kind='white', n=5, sec=6, lo=2, barb=.028, asym=.8, lw=.0022, tipw=.3))
    for s in (1, -1): m.add(feather((0, -.15, s * .007), (0, .10, s * .007), .0085, .0055, up=Z, kind='gold', n=6, sec=4, lo=0, quill=.9, asym=1., lw=.0022, tipw=.2))
    for s in (1, -1): m.add(feather((s * .004, -.170, 0), (s * .046, -.232, 0), .012, .006, up=Z, bend=(s * .022, .005, 0), kind='gold', n=5, sec=6, lo=0, asym=.9, lw=.0022))
    m.add(rev([(0, -.020), (.018, -.012), (.020, .008), (0, .022)], 8, 'wgold', Y, (0, -.172, 0), lo=5))
    for s in (1, -1): m.add(gem((0, -.172, s * .015), (0, 0, s), .011, .009, 'mint', 6, boost=2.0))
    def tone(q):      # ใบเดี่ยวบังเงากันน้อย: กดสีขาวลงและเติมหยกให้ไม่จ้า
        f = q.deco
        def g(o):
            f(o)
            if q.cls == 'white' and q is not vane: y = o.D['P'][:, 1]; o.c = o.c * (.80 + 0 * y)[:, None]; o.put(ss(-.02, .24, y) * .45, c=TIPF); o.put(ss(-.08, -.19, y) * .5, c=FSHADE * .8)
        if f: q.deco = g
    for q in m.parts: tone(q)
    def bend(V):
        V = V.copy(); k = V[:, 1] / .25; a = math.radians(22) * k; x, z = V[:, 0].copy(), V[:, 2].copy(); V[:, 0] = x * np.cos(a) + z * np.sin(a) + .040 * (k * k - .35); V[:, 2] = -x * np.sin(a) + z * np.cos(a) + .010 * k * k; return V
    for q in m.parts: warp(q, bend)
    return shift(md, (0, .029, 0))

# ================= 4 ปีกเทวทูต (ขวา) =================
SH, EL, WR, HN = A(0, 0, 0), A(.60, 0, .52), A(1.28, 0, .92), A(2.02, 0, .76)
def pol(base, L, deg, y): a = math.radians(deg); return A(base[0] + L * math.cos(a), y, base[2] + L * math.sin(a))
def seraph_layout():
    """คืนรายการขนหลัก: (ชื่อกระดูก, โคน, ปลาย, ครึ่งกว้าง)"""
    out = []
    for i, (bx, tip) in enumerate(((1.98, (3.00, .98)), (1.90, (2.99, .50)), (1.82, (2.84, .06)), (1.72, (2.63, -.32)), (1.62, (2.36, -.54)), (1.52, (2.07, -.68)), (1.43, (1.76, -.74)), (1.34, (1.48, -.72)))):
        y = -.016 - .013 * i; bz = np.interp(bx, [WR[0], HN[0]], [WR[2], HN[2]]) - .05
        out.append((f'p{i+1}', A(bx - .06, y, bz), A(tip[0], y - .03, tip[1]), .118 - .003 * i))
    for i in range(6):
        k = i / 5; b = WR + (EL - WR) * (k * .96) + A(0, -.020 - .012 * i, -.07)
        out.append((f's{i+1}', b, pol(b, 1.06 - .22 * k, -76 - 17 * k, b[1] - .025), .125))
    for i in range(3):
        k = i / 3 + .08; b = EL + (SH - EL) * k + A(0, -.040 - .014 * i, -.07)
        out.append((f't{min(i+1, 2)}', b, pol(b, .76 - .17 * i, -96 - 9 * i, b[1] - .02), .105 - .008 * i))
    return out
def seraph():
    md = Model('seraph', (9000, 2500), boost=1.25); m = md.piece()
    def bw(q, fn): q.bw = fn; return q
    def rigid(bone, root, par, base, tip):      # โคนขนผสมกับกระดูกแม่ ปลายตามกระดูกของตัวเอง
        d = tip - base; d2 = d @ d
        def f(V):
            k = np.clip(((V - base) @ d / d2) / .16, 0, 1); k = .35 + .65 * k; return {bone: k, par: 1 - k}
        return f
    def armw(V):      # ผิวตามแขน: ผสมต้นแขน/ปลายแขน/มือ ตามแนว x
        x = V[:, 0]; a = ss(EL[0] - .13, EL[0] + .13, x); b = ss(WR[0] - .13, WR[0] + .13, x); return dict(arm1=1 - a, arm2=a * (1 - b), hand=a * b)
    def rooted(base):      # ขนคลุม: ทั้งใบตามแขนที่จุดโคน
        def f(V): w = armw(A(*base)[None]); return {k: np.full(len(V), v[0]) for k, v in w.items()}
        return f
    F = seraph_layout()
    for name, b, t, w in F:
        par = dict(p='hand', s='arm2', t='arm1')[name[0]]; long_ = name[0] == 'p'
        side = (0, 0, -1) if long_ else (-1, 0, 0)
        f = feather(b, t, w, .019 if long_ else .017, up=Y, bend=(0, 0, -.13) if long_ else (-.05, 0, -.02), n=11 if long_ else 9, lo=2 if long_ else 3, lsec=6 if long_ else 4,
                    quill=.8, barb=.085, asym=.60 if long_ else .85, side=None if not long_ else (0, 0, -1), tipw=.34 if long_ else .50, lw=.0055, boost=1.1)
        m.add(bw(f, rigid(name, None, par, b, t)))
    # แนวทิศขนตามตำแหน่ง x (ให้ขนคลุมไหลตามขนใหญ่)
    xs = [-.05, .15, .60, 1.28, 1.55, 1.80, 2.02]; degs = [-110, -104, -92, -74, -48, -22, 6]
    lead = spline([SH, (.30, 0, .31), EL, (.95, 0, .77), WR, (1.66, 0, .92), HN, (2.28, 0, .78)], 56)
    def at(x): return A(x, 0, np.interp(x, lead[:, 0], lead[:, 2]))
    for i, x in enumerate(np.linspace(2.00, .06, 17)):      # ขนคลุมใหญ่ (ขาว)
        L = np.interp(x, [0, .6, 1.3, 2.0], [.36, .56, .60, .42]); b = at(x) + A(0, .030 + .006 * (i % 2), -.05); t = pol(b, L, np.interp(x, xs, degs) + 3, .020 + .006 * (i % 2))
        m.add(bw(feather(b, t, .094, .016, up=Y, n=6, sec=6, lo=3, barb=.08, asym=.85, tipw=.55, lw=.005, bend=(0, .02, -.02)), rooted(b)))
    for i, x in enumerate(np.linspace(2.06, .04, 18)):      # ขนคลุมเล็ก (หยกสลัก)
        L = np.interp(x, [0, .6, 1.3, 2.0], [.21, .31, .31, .21]); b = at(x) + A(0, .072 + .007 * (i % 2), -.015); t = pol(b, L, np.interp(x, xs, degs) - 4, .060 + .007 * (i % 2))
        m.add(bw(feather(b, t, .074, .020, up=Y, kind='jade', n=5, sec=6, lo=3, barb=.07, asym=.9, tipw=.55, lw=.0048), rooted(b)))
    # ขอบหน้าเกราะทอง
    kl = cum(lead) / cum(lead)[-1]; wl = interp(kl, [(0, .070), (.25, .060), (.58, .058), (.8, .040), (1, .012)])
    def edge(o):
        P = o.D['P']; z = np.interp(P[:, 0], lead[:, 0], lead[:, 2]); dz = P[:, 2] - z; fr = ss(.3, .7, o.D['N'][:, 1])
        engrave(o, crisp(np.abs(dz) - .024, .0042) * fr); glow(o, crisp(dz, .0055) * fr * ss(.1, .2, P[:, 0]) * ss(2.15, 2.0, P[:, 0]), .75)
        engrave(o, crisp(((P[:, 0] - np.abs(dz) * .9) / .16 % 1 - .5) * .16, .0045) * ss(.02, .03, np.abs(dz)))
    a = tube(lead + A(0, .072, 0), wl, 'wgold', 8, .72, Y, lo=(4, (0, 2, 4, 6)), deco=edge, sharp=40); a.exact = True; m.add(bw(a, armw))
    for i, x in enumerate((.10, .38, .80, 1.04, 1.48, 1.74)):      # เกล็ดเกราะซ้อนชี้ออกปลายปีก
        b = at(x) + A(0, .105, .030); t = at(x + .34) + A(0, .122, .052)
        m.add(bw(feather(b, t, .056 - .004 * i, .022, up=Y, kind='gold', n=6, sec=8, lo=3, asym=.9, bend=(0, .02, .03)), rooted(b + A(.12, 0, 0))))
    for x, L, ang, w in ((1.24, .72, 38, .078), (1.46, .46, 24, .056)):      # เขาเมฆ/ปีกจิ๋วที่ข้อ
        b = at(x) + A(-.05, .070, .020); t = pol(b, L, ang, .075)
        m.add(bw(feather(b, t, w, .024, up=Y, kind='gold', n=9, sec=8, lo=3, asym=.8, bend=(-.06, 0, .10), side=(0, 0, -1), quill=.7), rooted(b)))
    for x, r in ((.07, .096), (.60, .066), (1.28, .082), (1.80, .046)):
        c = at(x) + A(0, .128, -.005); g = gembox(c, (0, 1, 0), r * .82, r * .6, 8, True, 1.8)
        for q in g: m.add(bw(q, rooted(c)))
    for c, R, fl, a0 in (((.20, .14, .05), .095, 1, 2.6), ((1.16, .14, .80), .080, -1, -.3), ((.44, .13, .34), .062, -1, .2)):
        m.add(bw(curl(c, (1, 0, 0), (0, 0, 1), R, R * .24, 'wgold', 1.3, 18, 6, flip=fl, a0=a0), rooted(c)))
    return md

# ================= 5 คันธนูลม =================
LIMB = [(0, .00, .20), (0, .11, .52), (0, .07, .95), (0, -.13, 1.36), (0, -.40, 1.68), (0, -.58, 1.90), (0, -.52, 2.00)]
STRY = -.80
def windbow():
    md = Model('windbow', (6000, 1500), boost=1.15); m = md.piece()
    for s in (1, -1):
        S = np.array([(1, 1, s)]); C = spline(LIMB, 20) * S; k = np.linspace(0, 1, 21)
        W = interp(k, [(0, .115), (.16, .185), (.5, .170), (.75, .130), (.9, .085), (1, 0)]); W[-1] = 0; H = interp(k, [(0, .075), (.5, .060), (.85, .040), (1, 0)])
        bl = blade(C, W, W, H, 'jade', up=X, sec=12, lo=2, lsec=6, sharp=28, boost=1.15)
        def lp(o, C=C, W=W):
            u, sl = o.D['st'][:, 1], o.D['st'][:, 0]; ww = np.interp(sl, cum(C), W); uv = np.c_[sl, u * ww]
            o.put(ss(.60, .70, np.abs(u)), c=JADEL); glow(o, ss(.78, .86, np.abs(u)), .9); engrave(o, crisp(np.abs(u) - .66, .04), .004)
            q = np.linspace(.1, 1.75, 90); line = stroke(uv, np.c_[q, .030 * np.sin(q * TAU / .50)], .0085)
            for x in (.22, .47, .72, .97, 1.22):
                sg = 1 if math.sin(x * TAU / .5) > 0 else -1; line = np.maximum(line, stroke(uv, spiral2(.038, 1.2, 28, -sg, -sg * math.pi / 2) + (x, .030 * math.sin(x * TAU / .5) + sg * .038), .0070))
            o.put(line * ss(.6, .5, np.abs(u)), c=JADED, h=-.004)
        bl.deco = lp; m.add(bl)
        P = lambda z: A(0, np.interp(z, C[:, 2] * s, C[:, 1]), s * z)
        # ชั้นขนหลัก: ยาวขึ้นไปทางปลายคัน (ปีกกวาด) แผ่ออกด้านข้างสลับซ้ายขวา
        for i, (z, L, ang, w) in enumerate(((.40, .52, 33, .105), (.60, .68, 32, .122), (.80, .84, 30, .136), (1.00, 1.00, 27, .148), (1.18, 1.16, 23, .152), (1.34, 1.28, 21, .150), (1.48, 1.24, 27, .136), (1.60, 1.04, 36, .118), (1.70, .76, 52, .094))):
            a = math.radians(ang); d = A(0, math.cos(a), s * math.sin(a)); sx = 1 if i % 2 else -1; b = P(z) + A(sx * (.014 + .0045 * i), .09, 0)
            L = min(L, (2.13 - z) / max(math.sin(a), .1))
            m.add(feather(b, b + d * L + A(sx * (.06 + .02 * i), 0, 0), w, .022, up=(1, -.0, 0), bend=(sx * .02, -.02, s * .11), n=6, lo=2, lsec=4, quill=.85 if i % 2 == 0 else 0, barb=.09, asym=.62, side=(0, 1, -s), tipw=.36, lw=.0070))
        # ชั้นขนคลุม: สั้นกว่า ซ้อนทับโคน สองหน้า
        for sx in (1, -1):
            for i, (z, L, ang) in enumerate(((.42, .34, 42), (.68, .46, 40), (.94, .58, 37), (1.20, .70, 32), (1.44, .74, 34))):
                a = math.radians(ang); d = A(0, math.cos(a), s * math.sin(a)); b = P(z) + A(sx * (.066 + .005 * i), .03, 0)
                m.add(feather(b, b + d * L + A(sx * .035, 0, 0), .098, .016, up=(sx, 0, 0), bend=(0, -.012, s * .05), kind='jade' if i % 2 == 0 else 'white', n=4, sec=6, lo=4 if sx > 0 else 0, barb=.08, asym=.8, tipw=.5, lw=.006))
        # สันทอง + หัวคันรับสาย
        C2 = C[:17].copy(); C2[0] -= nrm(C2[1] - C2[0]) * .004      # โคนสันทองจมลงในด้าม ไม่ให้ฝาระนาบเดียวกับคันหยก
        for sx in (1, -1):
            m.add(tube(C2 + A(sx * .001, 0, 0) + X * sx * np.interp(np.linspace(0, 1, 17), [0, .2, .7, 1], [.062, .060, .046, .018])[:, None], interp(np.linspace(0, 1, 17), [(0, .030), (.6, .026), (1, .0)]), 'wgold', 5, .75, X, lo=(4, (0, 2, 3)) if sx > 0 else None))
        nock = A(0, STRY, s * 1.88)
        m.add(feather(P(1.86) + A(0, -.02, 0), nock + A(0, -.07, s * .15), .070, .036, up=X, bend=(0, -.02, -s * .05), kind='gold', n=7, lo=2, asym=.9))
        m.add(rev([(0, -.055), (.046, -.030), (.052, .012), (.028, .052), (0, .060)], 6, 'wgold', nrm(A(0, -.4, s)), nock, lo=3))
    # ด้ามจับ: เมฆม้วนทองใหญ่ + อัญมณีใหญ่
    def grip(o):
        P = o.D['P']; z = P[:, 2]; th = np.arctan2(P[:, 1], P[:, 0]); d = np.abs((th / TAU * 6) % 1 - .5) * .08; k = 0
        for q in (z - d, z + d): k = np.maximum(k, ss(.015, .009, np.abs((q / .085) % 1 - .5) * .085))
        o.put(k * ss(.23, .21, np.abs(z)), c=SILKL, h=.004)
    m.add(rev([(0, -.27), (.095, -.26), (.078, -.13), (.098, 0), (.078, .13), (.095, .26), (0, .27)], 12, 'silk', Z, lo=8, w=[0] * 7, deco=grip))
    for z in (-.255, .255): m.add(torus((0, 0, z), Z, .100, .024, .032, 'wgold', 12, 6))
    for s in (1, -1):
        m.add(curl((0, -.11, s * .30), (0, -1, 0), (0, 0, s), .150, .046, 'wgold', 1.25, 16, 6, flip=1, a0=-math.pi / 2, lo=(5, None)))
        m.add(curl((0, .17, s * .25), (0, 1, 0), (0, 0, s), .100, .032, 'wgold', 1.2, 12, 5, flip=1, a0=-math.pi / 2, lo=(4, None)))
    for sx in (1, -1): m.add(gembox((sx * .095, 0, 0), (sx, 0, 0), .112, .085, 8, True, 2.2))
    st = md.piece('string', (0, STRY, 0)); sl = tube(np.array([(0, STRY, -1.89), (0, STRY, 0), (0, STRY, 1.89)]), .019, 'string', 6, 1., Y, lo=(2, (0, 2, 4))); sl.boost = .5; sl.exact = True; st.add(sl)
    return rescale(md, .938)

# ================= 6 สว่านพายุ =================
def galedrill():
    md = Model('galedrill', (6000, 1500), boost=1.3); m = md.piece()
    RP = [(-.72, .17), (-.50, .215), (-.20, .185), (.35, .135), (.80, .085), (1.08, .060)]
    R = lambda y: np.interp(y, [p[0] for p in RP], [p[1] for p in RP])
    NF = 9      # ร่องเหลี่ยมตามยาว
    def ring(y, r): a = np.arange(NF * 2) / (NF * 2) * TAU; rr = r * np.where(np.arange(NF * 2) % 2, .80, 1.); return np.c_[rr * np.cos(a), np.full(NF * 2, y), rr * np.sin(a)]
    rings = [ring(y, r) for y, r in RP]; core = loft(rings, 'jade', w=None, lo=None, sharp=20)
    lv, lf = _loft([ring(y, r) for y, r in RP[::2] + [RP[-1]]], True); core.lo = (lv, outward(lv, lf)); core.exact = True
    def cp(o):
        P = o.D['P']; th = np.arctan2(P[:, 2], P[:, 0]); y = P[:, 1]; ph = (th / TAU * NF) % 1; dr = np.abs(ph - .5) * 2      # 1 = สัน 0 = ร่อง
        half_ = ss(.48, .52, ph); o.c[:] = mix(tile(JADEL * .9, o.n), JADED * 1.25, half_)
        o.put(ss(.90, .96, dr), c=lin(.86, .98, .90)); glow(o, ss(.10, .05, dr) * ss(-.45, -.35, y), .7)
        o.put(crisp(y - .12 - .05 * dr, .010), c=GOLDC, m=1, r=.28, h=.003); o.put(crisp(y + .24 - .05 * dr, .010), c=GOLDC, m=1, r=.28, h=.003)
    core.deco = cp; m.add(core)
    y0, y1 = -.58, 1.04
    ang = lambda y: TAU * (.80 * np.clip((y - y0) / (y1 - y0), -.3, 1.2) + 1.15 * np.clip((y - y0) / (y1 - y0), 0, 1.2) ** 2)
    n = 36
    for k in range(3):      # ใบสว่าน: หน้าตัดลิ่ม ขอบนอกคม
        t = np.linspace(0, 1, n + 1); y = y0 + (y1 - y0) * t ** .9; a = ang(y) + k * TAU / 3
        h = interp(t, [(0, .02), (.10, .25), (.32, .265), (.65, .185), (.88, .11), (1, 0)]); th_ = interp(t, [(0, .030), (.5, .030), (.9, .018), (1, .004)])
        sec, st, W, low = [], [], [], []
        for i in range(n + 1):
            rad = A(math.cos(a[i]), 0, math.sin(a[i])); r = R(y[i]) * .86 - .012; hh = h[i] + .02
            c = rad * r + Y * y[i]; j = min(i + 1, n); jj = max(i - 1, 0)
            Ta = nrm((np.array((math.cos(a[j]) * R(y[j]), y[j], math.sin(a[j]) * R(y[j]))) - np.array((math.cos(a[jj]) * R(y[jj]), y[jj], math.sin(a[jj]) * R(y[jj])))))
            N = nrm(np.cross(rad, Ta)); q = [c - N * th_[i], c + rad * hh * .62 - N * th_[i] * .55, c + rad * hh, c + rad * hh * .62 + N * th_[i] * .55, c + N * th_[i]]
            sec.append(np.array(q)); st.append([(i / n, u) for u in (0, .62, 1, .62, 0)]); W.append(np.array([0, 0, 0, 0, 0.]))
            if i % 3 == 0: low.append(np.array([q[0], q[2], q[4]]))
        b = loft(sec, 'wgold', st=np.array(st).reshape(-1, 2), lo=None, sharp=25)
        lv, lf = _loft(low, True); b.lo = (lv, outward(lv, lf)); b.exact = True
        def sp(o):
            sl, u = o.D['st'][:, 0], o.D['st'][:, 1]; o.put(ss(.66, .70, u), c=lin(1., .90, .58), r=.18); engrave(o, crisp(u - .60, .035) * ss(.05, .1, sl), .005)
            glow(o, crisp(u - .30, .045) * ss(.08, .14, sl) * ss(.92, .86, sl), .75)
        b.deco = sp; m.add(b)
    for k in range(3):      # ครีบท้ายกวาดหลัง ใหญ่
        a = TAU * k / 3 + math.radians(62); d = A(math.cos(a), 0, math.sin(a)); tg = np.cross(d, Y)
        P = lambda r, y: d * r + Y * y
        C = curve([P(.15, -.40), P(.64, -.62), P(.92, -1.30)], 14); w = interp(np.linspace(0, 1, 15), [(0, .17), (.3, .185), (.7, .105), (1, 0)]); w[-1] = 0
        f = blade(C, w, w, interp(np.linspace(0, 1, 15), [(0, .034), (.7, .024), (1, 0)]), 'wgold', up=tg, sec=8, lo=2, lsec=4, wear=1.)
        def fp(o):
            u, sl = o.D['st'][:, 1], o.D['st'][:, 0]; engrave(o, crisp(np.abs(u) - .62, .05), .004); o.put(ss(.80, .92, np.abs(u)), c=GOLDE, r=.2)
        f.deco = fp; m.add(f)
        for sd in (1, -1):
            m.add(feather(P(.22, -.50) + tg * sd * .032, P(.82, -1.14) + tg * sd * .030, .072, .016, up=tg * sd, bend=d * .07 + Y * .05, kind='jade', n=8, sec=6, lo=4, quill=.85, asym=1.))
    def col(o):
        P = o.D['P']; th = np.arctan2(P[:, 2], P[:, 0]); engrave(o, crisp(P[:, 1] + .60 - .028 * np.abs(np.sin(th * 6)), .0055))
    m.add(torus((0, -.60, 0), Y, .232, .042, .065, 'wgold', 24, 12, deco=col))
    for i in range(6):
        a = TAU * i / 6 + math.radians(2); d = A(math.cos(a), 0, math.sin(a)); m.add(gembox(d * .276 - Y * .60, d, .038, .030, 6))
    m.add(rev([(0, -.90), (.09, -.90), (.14, -.84), (.11, -.79), (.17, -.73), (.175, -.68), (0, -.68)], 14, 'wgold', Y, lo=8))
    m.add(gem((0, -.895, 0), -Y, .070, .065, 'mint', 10, boost=1.8))
    # หัวแหลมเหลี่ยมยาว: ผลึกหยกเรือง + กลีบทอง
    m.add(torus((0, 1.07, 0), Y, .074, .020, .034, 'wgold', 14, 7))
    tip = rev([(0, 1.05), (.070, 1.09), (.112, 1.20), (0, 1.80)], 6, 'mint', Y, lo=6, sharp=20); tip.boost = 1.6
    def tp(o):
        P = o.D['P']; th = np.arctan2(P[:, 2], P[:, 0]); y = P[:, 1]; f = np.floor((th / TAU * 6) % 6)
        o.c[:] = np.where((f % 2 == 0)[:, None], MINT, MINTD * 1.3); o.g[:] = np.where(f % 2 == 0, .55, .28); o.put(crisp(y - 1.205, .009), c=GOLDC, m=1, r=.25, g=0)
    tip.deco = tp; m.add(tip)
    for i in range(3):
        a = TAU * i / 3 + .5; d = A(math.cos(a), 0, math.sin(a))
        m.add(taper(curve([d * .068 + Y * 1.06, d * .150 + Y * 1.20, d * .060 + Y * 1.47], 8), [(0, .022), (.45, .020), (1, 0)], 'wgold', 4, .6, d, lo=(4, (0, 1, 2, 3))))
    return rescale(shift(md, (0, .175, 0)), .79)

# ================= 7 พัดศึกเทพเวหา =================
FAN_STEP = .024
def fan():
    md = Model('fan', (6000, 1500), boost=1.25)
    for k in range(9):
        p = md.piece(f'r{k+1}'); phi = math.radians(15 + 18.75 * k); d = A(math.cos(phi), 0, math.sin(phi)); y = (k - 4) * FAN_STEP; P = lambda r, dy=0: d * r + Y * (y + dy)
        r = np.array([.06, .25, .55, .80, .98]); st = bar_(np.array([P(q) for q in r]), [.016, .020, .024, .022, .004], [.0075] * 5, 'jade', up=Y)
        def sp(o, d=d):
            x = o.D['P'] @ np.cross(Y, d); rr = o.D['P'] @ d; inlay(o, crisp(x, .0045) * ss(.14, .17, rr) * ss(.60, .55, rr), .002); o.put(crisp(np.abs(x) - .012, .0032), c=JADED)
        st.deco = sp; p.add(st)
        rs = np.array([.60, .70, .82, .96, 1.10, 1.22, 1.32, 1.39, 1.45])
        W = interp(rs, [(.60, .030), (.70, .095), (1.0, .168), (1.22, .215), (1.32, .220), (1.39, .150), (1.45, 0)]); W[-1] = 0
        e_ = np.cross(Y, d)
        seg = blade(np.array([P(q, -.003) for q in rs]), W, W, .0068, 'white', up=Y, sec=8, lo=2, lsec=4, sharp=40)
        def paint(o, d=d, phi=phi):
            Q = o.D['P']; x, z = Q[:, 0], Q[:, 2]; r = np.hypot(x, z); a = np.arctan2(z, x); u = o.D['st'][:, 1]
            o.c[:] = mix(tile(WHITEF * .93, o.n), TIPF, ss(1.22, 1.42, r))
            o.put(ss(.80, .66, r), c=SILK); o.put(crisp(r - .815, .016), c=GOLDC, m=1, r=.28, h=.003)
            s = -(a - math.pi / 2) * 1.12; rc = 1.085 + .060 * np.sin(s * TAU / .92)      # แถบเมฆเส้นเดียวไหลข้ามทุกซี่
            puff = np.abs(np.sin(s * math.pi / .23)); dd = r - rc; up_ = .040 + .060 * puff ** .6; dn = -.050 - .020 * np.sin(s * TAU / .46)
            inside = ss(-.004, .004, up_ - dd) * ss(-.004, .004, dd - dn)
            o.put(inside, c=JADED * 1.15, r=.3)
            curls = 0; uv = np.c_[s, dd]
            for i in range(-6, 6):
                x0 = (i + .5) * .23; curls = np.maximum(curls, stroke(uv, spiral2(.040, 1.35, 30, -1, math.pi) + (x0, .030), .0085))
            o.put(curls * inside, c=JADEL); o.put(crisp(dd - .004, .007) * inside * (1 - curls), c=JADE)
            o.put(np.maximum(crisp(dd - up_, .0115), crisp(dd - dn, .0105)), c=GOLDC, m=1, r=.28, h=.003)
            o.put(crisp(r - 1.34, .0085), c=GOLDC, m=1, r=.3, h=.003); o.put(ss(.86, .95, np.abs(u)) * ss(1.25, 1.34, r), c=JADEL, g=.15)
        seg.deco = paint; p.add(seg)
        # ปลายซี่: ใบมีดขนนกเรียว กวาดทางเดียวกัน สันทอง
        p.add(feather(P(1.16, .0055), P(1.70, .0055) + e_ * .12, .108, .0048, up=Y, bend=-e_ * .030, kind='jade', n=7, sec=8, lo=2, barb=.075, asym=.55, side=-e_, quill=0, tipw=.30, lw=.0050,
                      deco=lambda o: (glow(o, ss(.86, .95, np.abs(o.D['st'][:, 1])), .75), o.put(crisp(np.abs(o.D['st'][:, 1]), .10) * ss(.50, .40, o.D['st'][:, 0]), c=GOLDC, m=1, r=.28, h=.003))))
        p.add(feather(P(.36, .006), P(.90, .006), .045, .0042, up=Y, n=7, sec=6, lo=0, barb=.055, asym=1., tipw=.4, lw=.004))
        if k in (0, 8):      # ก้านการ์ดทองหนา
            s = -1 if k == 0 else 1
            rg = np.array([.05, .20, .45, .75, 1.05, 1.35, 1.52, 1.66])
            g = bar_(np.array([P(q, s * .008) for q in rg]), [.030, .045, .036, .034, .040, .046, .036, .003], [.019] * 7 + [.006], 'wgold', up=Y, lo=1)
            def gp(o, d=d):
                x = o.D['P'] @ np.cross(Y, d); rr = o.D['P'] @ d; engrave(o, crisp(np.abs(x) - .022, .004)); glow(o, crisp(x - .010 * np.sin(rr * 22), .0050) * ss(.3, .36, rr) * ss(1.45, 1.38, rr), .8)
            g.deco = gp; p.add(g)
            for q, rad in ((.22, .030), (1.38, .034)):
                p.add(gembox(P(q, s * .030), (0, s, 0), rad, .024, 8))
            e = np.cross(Y, d) * (-1 if k == 0 else 1)      # เมฆม้วนหัวการ์ด
            p.add(curl(P(1.50, s * .008) + e * .050, d, e, .060, .015, 'wgold', 1.2, 16, 5, flip=1, a0=math.pi))
    q = md.piece('pin')
    q.add(rev([(0, -.150), (.028, -.146), (.028, .146), (0, .150)], 8, 'wgold', Y, lo=5))
    for s in (1, -1):
        def cp(o, s=s):
            P = o.D['P']; a = np.arctan2(P[:, 2], P[:, 0]); rr = np.hypot(P[:, 0], P[:, 2]); engrave(o, crisp(rr - .076 - .008 * np.abs(np.sin(a * 4)), .0038))
        q.add(rev([(0, .128), (.104, .130), (.112, .146), (.086, .162), (0, .164)], 16, 'wgold', Y * s, lo=8, deco=cp))
        q.add(gem((0, s * .164, 0), (0, s, 0), .060, .046, 'mint', 10, boost=2.2))
    y = .172      # พู่ห้อย
    q.add(tube(np.array([(0, .150, -.070), (.005, y, -.12), (0, y, -.19)]), .011, 'silk', 6, 1., Y, lo=(1, (0, 2, 4))))
    q.add(rev([(0, -.035), (.028, -.022), (.034, .004), (.024, .030), (0, .036)], 10, 'wgold', Z, (0, y, -.20), lo=5, up=Y))
    for i, (dx, L, dy) in enumerate(((-.050, .22, -.006), (0, .27, .008), (.050, .21, -.004))):
        q.add(feather((dx * .2, y + dy, -.215), (dx * 1.7, y + dy, -.215 - L), .034, .009, up=Y, bend=(dx * .3, 0, 0), kind='silk', n=6, sec=6, lo=3, asym=1.))
    return md
def bar_(C, w, h, cls, up=Y, lo=2, wear=1., **kw):      # คานหน้าตัดแปดเหลี่ยม
    C = np.asarray(C, float); n = len(C); T = nrm(np.gradient(C, axis=0)); u = A(*up); rings = []
    for c, t, a, b in zip(C, T, w, h):
        uu = nrm(u - t * (u @ t)); x = np.cross(uu, t); k = .42 * min(a, b)
        rings.append(np.array([c + x * i + uu * j for i, j in [(a, -b + k), (a, b - k), (a - k, b), (-a + k, b), (-a, b - k), (-a, -b + k), (-a + k, -b), (a - k, -b)]]))
    p = loft(rings, cls, w=[np.full(8, wear * .6) for r in rings], lo=(lo if lo > 1 else 3, (0, 2, 4, 6)), sharp=38, **kw); p.exact = True; return p

ALL = dict(jadeblade=jadeblade, crescent=crescent, plume=plume, seraph=seraph, windbow=windbow, galedrill=galedrill, fan=fan)
VIEWS = dict(jadeblade=(28, 16, 0, 0), crescent=(-60, 52, -90, 89.9), plume=(30, 55, -90, 89.9), seraph=(68, 8, 90, 0), windbow=(28, 12, 0, 0), galedrill=(30, 20, 0, 0), fan=(68, 8, 90, 0))
CLOSE = dict(jadeblade=(8, 6), crescent=(-75, 60), plume=(-90, 70), seraph=(75, 10), windbow=(12, 8), galedrill=(18, 22), fan=(82, 6))
