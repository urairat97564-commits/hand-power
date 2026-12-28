# หอคอยจอมเวท: หินก่อทรงกลมผายฐาน ซุ้มประตูหิน หน้าต่างเวียนขึ้น เชิงเทิน ป้อมยื่นข้าง หมวกแม่มดน้ำเงิน ลูกแก้วเรืองแสง
from m_lib import *
from m_h5 import hat

S1, BL = (.585, .57, .60), (.12, .23, .46)
PF = [(3.15, -.5), (2.92, .5), (2.72, 1.3), (2.55, 2.1), (2.40, 3.2), (2.30, 4.4), (2.22, 6.0), (2.17, 8.0), (2.16, 9.9)]
def Rw(y):
    i = 1
    while i < len(PF) - 1 and PF[i][1] < y: i += 1
    def g(j):
        a, b = PF[max(0, j - 1)], PF[min(len(PF) - 1, j + 1)]; return (b[0] - a[0]) / (b[1] - a[1])
    (r0, y0), (r1, y1) = PF[i - 1], PF[i]; h = y1 - y0; t = clamp((y - y0) / h, 0, 1); t2, t3 = t * t, t * t * t
    return (2 * t3 - 3 * t2 + 1) * r0 + (t3 - 2 * t2 + t) * h * g(i - 1) + (3 * t2 - 2 * t3) * r1 + (t3 - t2) * h * g(i)

def tower(P):
    H = House(P, 83); hi = H.hi; R0, PI = 2.35, math.pi
    F = arcF(0, 0, Rw)
    F = (lambda a, y, o: (math.sin(a / R0) * (Rw(y) + o), y, -math.cos(a / R0) * (Rw(y) + o)))
    WS = [dict(x=a * R0, y=y, w=.52, h=.98, k=1) for a, y in ((-1.42, 3.45), (-.70, 4.05), (0, 5.35), (1.38, 4.70), (2.05, 5.85), (2.75, 7.0), (-1.05, 7.55), (1.42, 7.75), (0, 8.05))]
    xs = [-PI * R0 + 2 * PI * R0 * i / (36 if hi else 16) for i in range(1, 36 if hi else 16)]
    wall(H, F, -PI * R0, PI * R0, -.5, 9.9, WS, 20 if hi else 2, vm(S1, .60) if hi else S1, .20, xs=xs, ys=(.5, 1.3, 2.1, 3.2, 4.4, 6.0, 8.0))
    if hi:
        courses(H, F, -PI * R0, PI * R0, .34, 2.60, WS, .045, S1, .375, .66, pad=.13)
        courses(H, F, -PI * R0, PI * R0, 2.90, 9.82, WS, .04, S1, .42, .74, pad=.13)
    for y, c in ((.9, 2.98), (2.0, 2.68), (4.0, 2.42), (9.0, 2.20)): pass
    for a, b, r in ((-.6, .9, 2.98), (.9, 2.2, 2.70), (2.2, 4.4, 2.46), (4.4, 11.4, 2.28)): P.cyl(0, 0, r, a, b)
    n = 44 if hi else 18
    H.lathe((0, 0, 0), [(Rw(2.62), 2.60), (Rw(2.7) + .13, 2.66), (Rw(2.8) + .13, 2.84), (Rw(2.9), 2.93)], n, SLAB, 20, sm=30)
    H.lathe((0, 0, 0), [(Rw(-.4) + .14, -.5), (Rw(.2) + .15, .22), (Rw(.36) + .02, .36)], n, vm(S1, .84), 2, sm=30)
    for w in WS:
        y = w['y'] + .45; G = tanF(0, 0, Rw(y) + .045, w['x'] / R0)
        window(H, G, dict(w, x=0), trim=SLAB, tm=20, lat=1, corbel=hi)
    # ---------- ซุ้มประตูหินยื่น ----------
    zp = -3.34; dr = dict(x=0, y=.30, w=1.46, h=2.40)
    R = Roof(zp, -2.0, -1.32, 1.32, 3.12, 1.42, .30, sg=.10, fl=.22, T=lambda a, b, c: (c, b, a))
    tx = lambda x: R.RY(zp, min(1, abs(x) / R.hw)) - .12
    Ff = Fz(zp); wall(H, Ff, -1.32, 1.32, -.5, tx, [dr], 20 if hi else 2, vm(S1, .62) if hi else S1, .30, xs=(-.66, 0, .66))
    for s in (-1, 1):
        G = Fx(1.32 * s, s); a0, a1 = (zp, -1.9) if s > 0 else (1.9, -zp); wall(H, G, a0, a1, -.5, 3.20, [], 20 if hi else 2, vm(S1, .62) if hi else S1, .1, 5)
        if hi: courses(H, G, a0 + .1, a1 - .05, -.02, 3.15, [], .035, S1, .34, .55)
    if hi: courses(H, Ff, -1.06, 1.06, -.02, 3.86, [dict(x=0, y=.30, w=1.98, h=2.74), dict(x=0, y=3.42, r=.30)], .04, S1, .32, .48, top=lambda a: tx(a) - .02, pad=.04)
    for s in (-1, 1): quoins(H, 1.32 * s, zp, s, -1, -.02, 3.0, 8)
    roof(H, R, BL, 'porch', fin=0, under=True, moss=0)
    arch_stones(H, Ff, dr, .26, .14); door(H, Ff, dr, (.40, .22, .11), glass=False, wreath=False)
    __import__('hdoor').CUR['leaf'].sweep([(0, .34, zp + .07), (0, 2.66, zp + .07)], .07, .06, IRON, 13, (0, 0, 1))      # แถบเหล็กกลางอยู่กับบาน
    n_ = 20 if hi else 10
    H.sweep([(math.cos(i / n_ * TAU) * .25, 3.62 + math.sin(i / n_ * TAU) * .25, zp - .09) for i in range(n_ + 1)], .07, .07, GOLD, 13, (0, 0, 1), False, back=False)
    H.poly([(math.cos(i / n_ * TAU) * .23, 3.62 + math.sin(i / n_ * TAU) * .23, zp - .065) for i in range(n_)], (0, 0, -1), 0, (.10, .16, .38), None, 10)
    for i in range(10):
        a, b = i / 10 * TAU + PI / 2, (i + 1) / 10 * TAU + PI / 2; r0, r1 = (.07, .19) if i & 1 else (.19, .07)
        H.poly([(0, 3.62, zp - .14), (math.cos(a) * r0, 3.62 + math.sin(a) * r0, zp - .08), (math.cos(b) * r1, 3.62 + math.sin(b) * r1, zp - .08)], (math.cos((a + b) / 2) * .6, math.sin((a + b) / 2) * .6, -1), 13, GOLD, None, 10, 0)
    steps(H, P, [(-1.18, 1.18, .295, -4.18, -3.22, 4), (-1.45, 1.45, .145, -4.66, -4.12, 5)])
    H.box(ID, -.80, .80, -.45, .292, zp - .02, zp + .30, 0, 20, vm(SLAB, .72), ('y-', 'z+'))
    P.box(0, (zp - .03 - 2.2) / 2, 0, 1.35, (-2.2 - zp + .03) / 2, -.5, 3.0); P.grid(H.shell('porch'), .24, True)
    for s in (-1, 1): lantern(H, tanF(0, 0, Rw(2.5), s * .66), 0, 2.18, .36, 1.05)
    # ---------- ป้อมยื่นข้างบน (เอกลักษณ์) ----------
    th = -1.98; rc = 2.42; cx, cz = math.sin(th) * rc, -math.cos(th) * rc; rt = .82
    U = arcF(cx, cz, rt)
    H.lathe((cx, 0, cz), [(1e-5, 4.35), (.16, 4.50), (.26, 4.80), (.44, 5.00), (.54, 5.30), (.74, 5.50), (.84, 5.75), (rt + .10, 5.90), (rt + .10, 6.04), (rt - .02, 6.08)], 18 if hi else 9, SLAB, 20, sm=35)
    TW = [dict(x=(th + d) * rt, y=6.55, w=.40, h=.80, k=1) for d in (-.85, .10, 1.0)]
    TW = [w for w in TW if abs(w['x']) < PI * rt - .25]
    wall(H, U, -PI * rt, PI * rt, 6.05, 8.45, TW, 11, (.88, .82, .74), .12, xs=U.arc(20 if hi else 10))
    for w in TW: window(H, tanF(cx, cz, rt + .03, w['x'] / rt), dict(w, x=0), trim=WOOD2, corbel=False)
    for i in range(8):
        a = i / 8 * TAU + .15; H.sweep([(cx + math.sin(a) * (rt + .02), 6.06, cz - math.cos(a) * (rt + .02)), (cx + math.sin(a) * (rt + .02), 8.42, cz - math.cos(a) * (rt + .02))], .10, .08, WOOD, 8, (math.sin(a), 0, -math.cos(a)), False, back=False)
    q3 = hat(H, cx, cz, 1.22, 8.34, 2.30, -.34, -.10, BL, 'tur', 8, band=False)
    H.lathe((q3[0], q3[1] - .1, q3[2]), [(.07, 0), (.11, .10), (.03, .20), (.09, .30), (1e-5, .55)], 6, GOLD, 13)
    P.cyl(cx, cz, rt + .08, 4.5, 8.5); P.grid(H.shell('tur'), .25)
    # ---------- เชิงเทิน ----------
    n = 40 if hi else 18
    H.lathe((0, 0, 0), [(2.16, 9.80), (2.30, 10.3), (2.55, 10.55), (2.90, 10.92), (2.97, 11.10), (2.97, 11.35), (2.05, 11.35)], n, SLAB, 20, sm=25)
    m = 16 if hi else 10
    for i in range(m):
        a = i / m * TAU; Q = lambda x, y, z, a=a: (math.cos(a) * z + math.sin(a) * x, y, math.sin(a) * z - math.cos(a) * x)
        H.hexa(lambda u, v, w: Q(mix(-.27, .27, u) * (.95 + .05 * w), mix(11.33, 11.96, v), mix(2.64, 3.00, w)), .045, 20, vm(S1, .92 + .16 * ((i * 5) % 4) / 3))
        H.box(Q, -.33, .33, 11.95, 12.10, 2.60, 3.05, .04, 20, SLAB)
        if hi: H.sweep([Q(0, 9.95, 2.14), Q(0, 10.25, 2.48), Q(0, 10.62, 2.62), Q(0, 10.95, 2.88)], .22, .22, vm(SLAB, .86), 20, Q(1, 0, 0))
    P.cyl(0, 0, 2.97, 10.8, 11.35)
    for i in range(16):
        a = i / 16 * TAU; P.box(math.cos(a) * 2.82, math.sin(a) * 2.82, a, .28, .17, 11.2, 12.05)
    # ---------- ห้องบนยอด ----------
    R2 = 2.05; V = arcF(0, 0, R2)
    W8 = [dict(x=((i + .5) / 8 * 2 - 1) * PI * R2, y=12.0, w=.68, h=1.34, k=1) for i in range(8)]
    wall(H, V, -PI * R2, PI * R2, 11.3, 14.66, W8, 11, (.88, .83, .76), .16, xs=V.arc(32 if hi else 14))
    for w in W8:
        window(H, tanF(0, 0, R2 + .045, w['x'] / R2), dict(w, x=0), trim=WOOD2, corbel=hi)
        a = (w['x'] + PI * R2 / 8) / R2; s, e = math.sin(a), -math.cos(a)
        H.sweep([(s * (R2 + .03), 11.35, e * (R2 + .03)), (s * (R2 + .03), 14.55, e * (R2 + .03))], .17, .12, WOOD, 8, (s, 0, e), False, back=False)
        if hi:
            for d in (-1, 1):
                G = tanF(0, 0, R2, a + d * .02); H.sweep([G(d * .02, 13.30, .06), G(d * .14, 13.62, .10), G(d * .36, 13.86, .10)], .09, .08, WOOD, 8, vs(G(0, 0, 1), G(0, 0, 0)), False, back=False)
    P.cyl(0, 0, R2 + .05, 11.3, 14.0)
    q = hat(H, 0, 0, 2.95, 13.66, 7.55, 1.10, 0, BL, 'main', 22)
    H.lathe((0, 0, 0), [(2.20, 13.93), (2.34, 14.05), (2.20, 14.16)], 32 if hi else 14, WOOD2, 8, sm=35)
    P.grid(H.shell('main'), .4)
    H.lathe((q[0], q[1] - .15, q[2]), [(.13, 0), (.19, .12), (.07, .25), (.05, .80)], 10 if hi else 6, GOLD, 13)
    tip = (q[0], q[1] + 1.02, q[2]); H.tip = tip
    H.ball(tip, .33, (.38, .80, 1.12), 10, 16 if hi else 9)
    for i in range(3):
        a = i / 3 * TAU; H.tube([(tip[0] + math.cos(a) * (.42 * math.sin(j / 8 * PI) + .03), tip[1] - .44 * math.cos(j / 8 * PI), tip[2] + math.sin(a) * (.42 * math.sin(j / 8 * PI) + .03)) for j in range(9)], .028, 5 if hi else 3, GOLD, 13)
    # ธงผืนยาวสองผืน หางแฉก
    for s in (-1, 1):
        a = s * .62; G = lambda x, y, z, a=a: (math.sin(a) * -z + math.cos(a) * x, y, math.cos(a) * z + math.sin(a) * x)
        nx, ny = (4, 10) if hi else (2, 4)
        def B(u, v): X = (u - .5) * .98; return G(X, 10.2 - 4.4 * v - (.45 * (1 - abs(u - .5) * 2) if v > .99 else 0), -2.70 + .20 * v)
        for i in range(nx):
            for j in range(ny):
                u0, u1, v0, v1 = i / nx, (i + 1) / nx, j / ny, (j + 1) / ny; edge = i == 0 or i == nx - 1
                c = (.72, .54, .18) if edge and hi else (.17, .14, .48)
                for sd, dz in ((1, 0),):      # แผ่นเดียว (การ์ดจอวาดสองหน้า): สองแผ่นจะโบกสวนกันจนกระพริบ
                    H.poly([va(B(u0, v0), G(0, 0, 1), dz), va(B(u1, v0), G(0, 0, 1), dz), va(B(u1, v1), G(0, 0, 1), dz), va(B(u0, v1), G(0, 0, 1), dz)], G(0, 0, -sd), 12, c if sd > 0 else vm(c, .7), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 60, 0)
        H.sweep([G(-.62, 10.25, -2.70), G(.62, 10.25, -2.70)], .08, .08, GOLD, 13, (0, 1, 0))
        for e in (-1, 1):
            if hi: H.ball(G(e * .64, 10.25, -2.70), .075, GOLD, 13, 7)
    H.ivy(tanF(0, 0, Rw(1.6), -1.18), [(0, .05), (.12, 1.0), (-.12, 2.0), (.08, 3.1), (-.02, 4.3)], [], 80, (.22, .42, .16), .20)
    H.ivy(tanF(0, 0, Rw(1.6), 2.45), [(0, .05), (-.14, 1.0), (.1, 2.1), (-.05, 3.4)], [], 60, (.22, .42, .16), .20)
    H.flush()
    return H
