# แบบ 7: บ้านโพรงใต้เนินหญ้า (เดินขึ้นได้) ประตูกลม หน้าต่างกลม ซุ้มมุงแป้นเหนือประตู ต้นแอปเปิลบนเนิน สวนฟักทอง
from m_lib import *

ST7, OK = (.61, .57, .51), (.45, .27, .16)
def sm(a, b, x): t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
ZF = -1.95
def A_(x, z):
    q = ((x + .6) / 4.1) ** 2 + ((z - 1.25) / 3.9) ** 2; return 0 if q >= 1 else 3.05 * (1 - q) ** 1.2
def V_(x, z):
    q = abs(x) / 2.75; return 0 if q >= 1 else 2.72 * (1 - q ** 2.4) ** .55 * (1 - sm(-.4, 2.2, z))
def HL(x, z):
    a, v = A_(x, z), V_(x, z)
    if a <= 0 and v <= 0: return -.02
    return max(a, v) + .32 * math.exp(-abs(a - v) * 2.6) * min(1, min(a, v) * 1.5) + .05 * math.sin(x * 2.1 + z) * math.sin(z * 1.7) * min(1, max(a, v))

def mound(H):
    cx, cz, zb = -.35, .75, ZF + .16; na, nr = (64, 16) if H.hi else (26, 8)
    def rb(a):
        c, s = math.cos(a), math.sin(a); lo, hi = 0, 7
        for _ in range(18):
            m = (lo + hi) / 2; x, z = cx + c * m, cz + s * m
            if z > zb and (A_(x, z) > 0 or V_(x, z) > 0): lo = m
            else: hi = m
        return lo + (.25 if cz + s * lo > zb + .02 else 0)
    B = [rb(i / na * TAU) for i in range(na)]
    def P(i, j):
        a = i / na * TAU; d = B[i % na] * math.sin(j / nr * math.pi / 2); x = cx + math.cos(a) * d; z = max(zb - .001, cz + math.sin(a) * d); h = HL(x, z); return (x, -.35 if h <= 0 else h, z)
    for j in range(nr):
        for i in range(na):
            Q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
            p = Q[0]; n = .5 + .5 * math.sin(p[0] * .9 + math.sin(p[2] * .6) * 2) * math.sin(p[2] * .8 + p[0] * .3); n = round(n * 6) / 6
            e = .08; m = [sum(q[k] for q in Q) / 4 for k in range(3)]
            nn = vn((-(HL(m[0] + e, m[2]) - HL(m[0] - e, m[2])) / (2 * e), 1, -(HL(m[0], m[2] + e) - HL(m[0], m[2] - e)) / (2 * e)))
            H.poly(Q, nn, 21, (.20 + .11 * n, .35 + .09 * n, .105 + .02 * n), [(q[0], q[2]) for q in Q], 70, .5, 'hill')

def tuft(H, x, y, z, s, col, cell=14):
    a = H.R.random() * TAU
    for k in range(2):
        c, e = math.cos(a + k * 1.57) * s * .5, math.sin(a + k * 1.57) * s * .5
        H.leaf((x, y + s * .42, z), (c, 0, e), (0, s * .5, 0), cell, (0, 1, 0), col, .5)

def pumpkin(H, P, x, z, r, c):
    n, m = (18, 6) if H.hi else (8, 4)
    def Q(i, j):
        a = i / n * TAU; v = (clamp(j / m, .01, .99) - .5) * math.pi; rb = 1 - .13 * abs(math.cos(a * 4.5)) ** .6 * math.cos(v); q = math.cos(v) * r * rb
        y = r * .72 + math.sin(v) * r * .74 - (.16 * r * math.exp(-((math.cos(v) / .35) ** 2)) if j > m / 2 else 0); return (x + math.cos(a) * q, y, z + math.sin(a) * q)
    for j in range(m):
        for i in range(n):
            k = tuple(round(v * 20) / 20 for v in vm(c, .76 + .34 * abs(math.sin((i + .5) / n * TAU * 4.5)) ** .7))
            H.poly([Q(i, j), Q(i + 1, j), Q(i + 1, j + 1), Q(i, j + 1)], vs(Q(i + .5, j + .5), (x, r * .72, z)), 0, k, None, 80, .4)
    H.tube([(x, r * 1.22, z), (x + r * .05, r * 1.46, z), (x + r * .24, r * 1.62, z + r * .05)], lambda t: r * (.13 - .06 * t), 5, (.32, .38, .15), 8, True)
    P.cyl(x, z, r * .9, -.1, r * 1.42)

def shroom(H, x, y, z, s):
    n = 9 if H.hi else 5
    H.lathe((x, y, z), [(.05 * s, 0), (.035 * s, .14 * s)], n, (.92, .88, .78), 0)
    H.lathe((x, y + .12 * s, z), [(.035 * s, 0), (.13 * s, -.01 * s), (.11 * s, .05 * s), (.06 * s, .095 * s), (1e-5, .11 * s)], n, (.80, .14, .10), 0, sm=60)
    if H.hi:
        for i in range(5): a = i * 2.4; H.ball((x + math.cos(a) * .075 * s, y + .12 * s + .07 * s, z + math.sin(a) * .075 * s), .016 * s, (.97, .95, .88), 0, 5)

def house7(P):
    H = House(P, 71); hi = H.hi; R, cy = .95, 1.14
    GRN = (.19, .43, .24); wa = dict(x=-1.76, y=1.30, r=.34); wb = dict(wa, x=1.76); dr = dict(x=0, y=cy, r=R)
    mound(H)
    tp = lambda x: max(.10, HL(x, ZF + .17) + .10)
    x0, x1 = -3.75, 2.85; F = Fz(ZF)
    wall(H, F, x0, x1, -.5, tp, [dr, wa, wb], 20 if hi else 2, vm(ST7, .6) if hi else ST7, .22, 0, [x0 + (x1 - x0) * i / (30 if hi else 14) for i in range(31 if hi else 15)])
    if hi: courses(H, F, x0 + .02, x1 - .02, -.08, 3.1, [dict(x=0, y=cy, r=R + .30), wa, wb], .045, ST7, .33, .50, top=lambda a: tp(a) - .04, pad=.10)
    for s, x in ((-1, x0), (1, x1)): H.poly([(x, -.5, ZF), (x, tp(x), ZF), (x, tp(x), ZF + .4), (x, -.5, ZF + .4)], (s, 0, 0), 2, ST7)
    # หินทับหลัง
    m = 60 if hi else 24; Pp = [(mix(x0 - .04, x1 + .04, i / m), tp(mix(x0 - .04, x1 + .04, i / m)) + .02) for i in range(m + 1)]
    L = [0]
    for a, b in zip(Pp, Pp[1:]): L.append(L[-1] + math.dist(a, b))
    def at(l):
        i = 1
        while i < m and L[i] < l: i += 1
        t = clamp((l - L[i - 1]) / (L[i] - L[i - 1]), 0, 1); a, b = Pp[i - 1], Pp[i]; return mix(a[0], b[0], t), mix(a[1], b[1], t), math.atan2(b[1] - a[1], b[0] - a[0])
    n = round(L[m] / (.38 if hi else .75))
    for i in range(n):
        a, b = at(L[m] * i / n + .008), at(L[m] * (i + 1) / n - .008); h = .17 + .04 * ((i * 5) % 3) / 2
        def G(u, v, w, a=a, b=b, h=h):
            ex = mix(a[0] - math.sin(a[2]) * (v * h - .05), b[0] - math.sin(b[2]) * (v * h - .05), u); ey = mix(a[1] + math.cos(a[2]) * (v * h - .05), b[1] + math.cos(b[2]) * (v * h - .05), u)
            return (ex, ey, mix(ZF - .12 - .012 * (i % 3), ZF + .36, w))
        H.hexa(G, .032, 20, vm(SLAB, .84 + .26 * ((i * 7 + 2) % 9) / 8), ('y-',) if not hi else ())
    # ประตูกลม
    g = ZF + .12; seg = 28 if hi else 12
    import hdoor
    Hm, H = H, hdoor.leafhouse(H)
    H.poly([(math.cos(i / seg * TAU) * (R - .02), max(.14, cy + math.sin(i / seg * TAU) * (R - .02)), g - .046) for i in range(seg)], (0, 0, 1), 8, vm(GRN, .7), None, 10)
    hdoor.CUR['at'] = (-R, .14, g - .04)
    np_ = 9 if hi else 4
    for i in range(np_):
        a, b = -R + 2 * R * i / np_ + .007, -R + 2 * R * (i + 1) / np_ - .007; k = 4 if hi else 2; cc = vm(GRN, .82 + .34 * ((i * 5 + 2) % 7) / 6)
        for j in range(k):
            u, v = mix(a, b, j / k), mix(a, b, (j + 1) / k); h = lambda X: math.sqrt(max(0, (R - .02) ** 2 - clamp(X, -R + .02, R - .02) ** 2))
            zz = g - .05 - .01 * (i & 1)
            H.poly([(u, max(.14, cy - h(u)), zz), (v, max(.14, cy - h(v)), zz), (v, cy + h(v), zz), (u, cy + h(u), zz)], (0, 0, -1), 8, cc, [(cy - h(u), u), (cy - h(v), v), (cy + h(v), v), (cy + h(u), u)], 20, .5)
        if hi:
            for X, s in ((a, -1), (b, 1)):
                h = math.sqrt(max(0, (R - .02) ** 2 - X * X)); H.poly([(X, max(.14, cy - h), g - .05 - .01 * (i & 1)), (X, cy + h, g - .05 - .01 * (i & 1)), (X, cy + h, g), (X, max(.14, cy - h), g)], (s, 0, 0), 8, vm(cc, .6), None, 20)
    ring = lambda r, z, n: [(math.cos(i / n * TAU) * r, cy + math.sin(i / n * TAU) * r, z) for i in range(n + 1)]
    H.sweep(ring(R - .07, g - .075, 30 if hi else 14), .075, .035, vm(IRON, 1.8), 13, (0, 0, -1), False, 0, back=False)
    for y in (cy - .42, cy + .42):
        h = math.sqrt((R - .05) ** 2 - .42 ** 2); H.sweep([(-h, y, g - .078), (0, y, g - .078), (h * .35, y, g - .078)], lambda t: .10 - .05 * t, .03, IRON, 13, (0, 0, -1), back=False)
        if hi:
            for i in range(-3, 4): H.ball((i * h * .26 - .1, y, g - .095), .022, (.34, .31, .30), 13, 4)
            for u in (-1, 1): H.tube([(h * .35 + a, y + u * b, g - .08) for a, b in ((0, 0), (.09, .03), (.18, .09), (.21, .15), (.15, .18), (.10, .14))], .012, 4, IRON)
    H.ball((0, cy, g - .09), .10, vm(IRON, 1.6), 13, 8); H.ball((0, cy, g - .17), .068, GOLD, 13, 10 if hi else 5)
    H = Hm
    hdoor.niche(H, lambda a, y, o: (a, y, ZF - o), dr, deep=-(g - ZF) - .36, g=-(g - ZF) + .02)
    H.sweep(ring(R + .055, ZF - .045, 36 if hi else 16), .14, .15, OK, 8, (0, 0, -1), False, back=False)
    mm = 19 if hi else 9
    for i in range(mm):
        a0, a1 = i / mm * TAU + .008, (i + 1) / mm * TAU - .008; w = .25 if i & 1 else .19; r0 = R + .125
        if cy + math.sin((a0 + a1) / 2) * r0 < .06: continue
        def G(u, v, t, a0=a0, a1=a1, w=w, i=i):
            a = mix(a0, a1, u); q = r0 + v * w; return (math.cos(a) * q, cy + math.sin(a) * q, mix(ZF - .11 - .012 * (i % 3), ZF + .05, t))
        H.hexa(G, .026, 20, vm(SLAB, .80 + .32 * ((i * 11 + 3) % 13) / 12), ('z+',))
    # ซุ้มโค้งมุงแป้นเหนือประตู บนค้ำแกะสลัก
    Rh = R + .46
    def Ph(u, t):
        a = mix(.47, math.pi - .47, u); r = Rh + .05 * t; return (-math.cos(a) * r, cy + math.sin(a) * r * .92 - .20 * t + .06 * t * t, ZF + .02 - .66 * t)
    tiles(H, Ph, (.47, .30, .17), 'porch', 4, lambda t: 3.9, out=lambda u, t: (0, cy, ZF + .02 - .66 * t))
    for t in (1.0,):
        H.sweep([va(Ph(i / 16, t), (0, -.06, 0)) for i in range(17)], .13, .09, WOOD2, 8, (0, 0, 1))
    for s in (-1, 1):
        a = Ph(0 if s < 0 else 1, .95); x = a[0] - s * .05
        H.sweep([(x, a[1] - .62, ZF - .02), (x, a[1] - .34, ZF - .08), (x, a[1] - .19, ZF - .30), (x, a[1] - .08, ZF - .56)], lambda t: .12 - .03 * t, .10, WOOD2, 8, (1, 0, 0))
        H.sweep([(x, a[1] - .74, ZF - .04), (x, a[1] - .02, ZF - .04)], .11, .10, WOOD2, 8, (0, 0, 1))
        H.sweep([(x, a[1] - .08, ZF), (x, a[1] - .08, ZF - .60)], .10, .10, WOOD2, 8, (1, 0, 0))
    P.grid(H.shell('porch'), .2, True)
    steps(H, P, [(-.84, .84, .185, -2.72, -1.86, 3), (-1.0, 1.0, .08, -3.06, -2.67, 4)])
    H.box(ID, -.56, .56, -.35, .18, -1.94, -1.76, 0, 20, vm(SLAB, .72), ('y-', 'z+'))
    for w in (wa, wb): window(H, F, w, trim=OK, fr=OK)
    for s in (-1, 1): lantern(H, F, s * 1.30, 1.92, .25, .66)
    # ปล่องเอียงบนเนิน
    H.warp = lambda p: (p[0] - max(0, p[1] - 2.8) * .14, p[1], p[2])
    chimney(H, -1.35, 1.25, .26, .26, 2.2, 4.25, 'chim'); H.warp = None; H.M[-1] = (-1.54, 5.0, 1.25)
    P.box(-1.45, 1.25, 0, .42, .36, 2.0, 4.4)
    # ต้นแอปเปิลคดบนยอดเนิน
    tx, tz = .85, 1.55; ty = HL(tx, tz) - .15
    trunk = [(tx, ty, tz), (tx - .10, ty + .55, tz + .02), (tx + .06, ty + 1.05, tz - .04), (tx - .02, ty + 1.55, tz)]
    H.tube(trunk, lambda t: .17 - .08 * t, 9 if hi else 5, (.36, .23, .14), 8, True)
    CR = [(-.02, 2.15, 0, .80), (-.72, 1.72, .12, .52), (.70, 1.82, -.10, .55), (.10, 1.78, .55, .50), (-.05, 1.75, -.55, .48)]
    for dx, dy, dz, r in CR[1:]: H.tube([(tx + .02, ty + 1.0, tz), (tx + dx * .5, ty + dy * .72, tz + dz * .5), (tx + dx * .85, ty + dy * .93, tz + dz * .85)], lambda t: .07 - .05 * t, 5 if hi else 3, (.36, .23, .14), 8)
    for dx, dy, dz, r in CR:
        c = (tx + dx, ty + dy, tz + dz); n = int(r * r * (150 if hi else 36))
        for i in range(n):
            y = 1 - 2 * (i + .5) / n; a = i * 2.39996; q = math.sqrt(1 - y * y); d = (math.cos(a) * q, y * .82, math.sin(a) * q)
            p = va(c, d, r * H.rr(.72, 1.0)); X = vn(vx(d, (.1, 1, .05))); Y = vx(X, d); ro = H.rr(0, TAU); sz = r * (.24 if hi else .42)
            H.leaf(p, va(vm(X, math.cos(ro) * sz), Y, math.sin(ro) * sz), va(vm(X, -math.sin(ro) * sz), Y, math.cos(ro) * sz), 3, d, vm((.27, .50, .16), .70 + .55 * (y + 1) / 2), .6)
        for i in range(int(r * 16) if hi else 3):
            a = H.rr(0, TAU); y = H.rr(-.7, .4); q = math.sqrt(1 - y * y); H.ball(va(c, (math.cos(a) * q, y * .82, math.sin(a) * q), r * .97), .062, (.90, .13, .09), 0, 6 if hi else 4)
    P.cyl(tx, tz, .18, ty - .2, ty + 1.8)
    # หญ้า ดอกไม้ เห็ด บนเนิน
    n = 150 if hi else 13
    for i in range(n):
        a = i * 2.39996; q = math.sqrt((i + .5) / n); x, z = -.6 + math.cos(a) * q * 3.9, 1.25 + math.sin(a) * q * 3.7
        h = HL(x, z)
        if z < ZF + .45 or h < .08 or math.hypot(x + 1.35, z - 1.25) < .62 or math.hypot(x - tx, z - tz) < .3: continue
        if i % 7 == 1: H.posy((x, h - .02, z), (.24, 0, 0), (0, 0, .24), .22, [2, 1, 4, 6][(i // 7) % 4], 7 if hi else 2, 7 if hi else 3)
        else: tuft(H, x, h - .04, z, H.rr(.20, .34) * (1 if hi else 1.5), vm((.62, .72, .54), H.rr(.85, 1.1)))
    for x, z, s in ((-2.3, -.6, 1.3), (-2.05, -.45, .8), (-2.5, -.35, .7), (2.0, .2, 1.1), (2.2, .42, .75), (-3.6, -2.2, .9)): shroom(H, x, max(0, HL(x, z)) - .02, z, s)
    for i in range(12 if hi else 6):      # เถาห้อยหน้าหินทับหลัง
        x = mix(-2.5, 2.5, (i + .5) / (12 if hi else 6))
        if abs(x) < .4: continue
        y = tp(x) + .12; e = (tp(x + .1) - tp(x - .1))
        H.posy((x, y, ZF - .03), (.20, e, 0), (0, 0, .10), .14, 2, 3 if i % 3 == 1 and hi else 0, 8 if hi else 5, H.rr(.3, .6) if hi else .2, (.25, .43, .15))
    # ---------- สวนหน้าบ้าน ----------
    bed_ = [(1.12, 2.50, [1, 3, 0]), (-2.50, -1.12, [4, 2, 6])]
    for a, b, kinds in bed_:
        H.box(ID, a, b, -.04, .08, -2.50, -2.06, 0, 9, (.19, .12, .08), ('y-',))
        for i in range(3):
            x = mix(a, b, (i + .5) / 3); H.posy((x, .06, -2.28), (.24, 0, 0), (0, 0, .15), .30, kinds[i], 7 if hi else 2, 9 if hi else 4)
    for x, z, r in ((-3.45, -3.05, .32), (-2.75, -3.20, .25), (-3.30, -2.42, .22)): pumpkin(H, P, x, z, r, vm((.90, .42, .09), .9 + r * .4))
    nx, nz = (12, 6) if hi else (2, 2)
    for i in range(nx):
        for j in range(nz):
            a, b, c, d = mix(-3.95, -1.95, i / nx), mix(-3.95, -1.95, (i + 1) / nx), mix(-3.55, -2.72, j / nz), mix(-3.55, -2.72, (j + 1) / nz)
            h = lambda jj: .015 + .06 * (jj & 1)
            H.poly([(a, h(j), c), (b, h(j), c), (b, h(j + 1), d), (a, h(j + 1), d)], (0, 1, 0), 9, (.21, .13, .085), None, 50, .5)
    if hi:
        for i in range(6):
            x, z = -2.2 - (i % 3) * .30, -3.42 + .34 * (i // 3)
            for k in range(7):
                a = k / 7 * TAU; H.leaf((x + math.cos(a) * .07, .10, z + math.sin(a) * .07), (-math.sin(a) * .09, 0, math.cos(a) * .09), (math.cos(a) * .10, .07, math.sin(a) * .10), 3, (0, 1, 0), (.44, .60, .32), .2)
            H.ball((x, .11, z), .07, (.52, .70, .38), 0, 7)
    def picket(a, b, h=.55, col=(.62, .43, .27)):
        L = math.dist(a, b); n = max(1, round(L / (.24 if hi else .6))); ang = math.atan2(b[1] - a[1], b[0] - a[0]); G = Fr(a[0], a[1], ang)
        for y in (.18, h - .14): H.box(G, 0, L, y - .028, y + .028, -.012, .02, 0, 8, vm(col, .86), ('y-',))
        for j in range(n):
            x = (j + .5) * L / n; w = .045 if hi else .08; e = h * H.rr(.9, 1.08)
            for s in (-1, 1): H.poly([G(x - w, -.05, s * .02 - .03), G(x + w, -.05, s * .02 - .03), G(x + w, e - .07, s * .02 - .03), G(x, e, s * .02 - .03), G(x - w, e - .07, s * .02 - .03)], vs(G(0, 0, s), G(0, 0, 0)), 8, vm(col, H.rr(.84, 1.08)), None, 10, .4)
        for p in (a, b): H.sweep([(p[0], -.1, p[1]), (p[0], h + .12, p[1])], .11, .11, vm(col, .8))
        P.box((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ang, L / 2, .05, -.2, h)
    picket((-1.72, -3.62), (-4.12, -3.62)); picket((-4.12, -3.62), (-4.12, -2.35))
    x, z = 1.52, -3.25
    H.sweep([(x, -.3, z), (x, 2.02, z)], .13, .13, WOOD2); H.sweep([(x - .04, 1.92, z), (x + .46, 1.98, z)], .085, .085, WOOD2, 8, (0, 1, 0)); H.sweep([(x, 1.55, z), (x + .30, 1.93, z)], .065, .065, WOOD2)
    H.lathe((x, 2.0, z), [(.10, 0), (.09, .03), (1e-5, .13)], 6, WOOD2, 8); H.tube([(x + .40, 1.95, z), (x + .40, 1.82, z)], .008, 3, IRON)
    lantern(H, lambda a, y, o: (x + .40 + a, y, z - o + .25), 0, 1.53, .25, .9); P.cyl(x, z, .08, -.3, 2.0)
    bench(H, P, 2.42, -2.92, 1.1, -.35)
    H.flush()
    # ---------- ของแข็ง ----------
    b = bmesh.new(); V = [b.verts.new(p) for p in ((-4.9, -1.79, -.5), (3.7, -1.79, -.5), (3.7, 5.3, -.5), (-4.9, 5.3, -.5))]; b.faces.new(V)
    P.grid([*H.shell('hill'), b], .3)
    P.box((x0 + x1) / 2, ZF + .17, 0, (x1 - x0) / 2, .19, -.5, .9)
    for i in range(12):
        a, c = mix(x0, x1, i / 12), mix(x0, x1, (i + 1) / 12); P.box((a + c) / 2, ZF + .17, 0, (c - a) / 2, .19, .8, min(tp(a), tp(c)) + .12)
    return H
