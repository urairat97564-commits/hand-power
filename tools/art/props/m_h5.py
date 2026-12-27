# แบบ 5: บ้านจอมเวท ผนังกลม หลังคาหมวกแม่มดสีม่วงยอดงอ หอดูดาวข้างบ้าน กล้องดูดาว หม้อปรุงยา คริสตัลเรืองแสง
from m_lib import *

def crystal(H, p, d, r, L, col):
    z = vn(d); x = vn(vx(z, (.31, .11, .9))); y = vx(z, x); K = 6 if H.hi else 4
    P = lambda i, q, h: tuple(p[j] + (x[j] * math.cos(i / K * TAU) + y[j] * math.sin(i / K * TAU)) * q + z[j] * h for j in range(3))
    for i in range(K):
        a = (i + .5) / K * TAU; o = tuple(x[j] * math.cos(a) + y[j] * math.sin(a) for j in range(3)); c = vm(col, .62 + .62 * ((i * 3) % 5) / 4)
        H.poly([P(i, r * .8, -.1), P(i + 1, r * .8, -.1), P(i + 1, r, L * .7), P(i, r, L * .7)], o, 10, c, None, 10, 0)
        H.poly([P(i, r, L * .7), P(i + 1, r, L * .7), P(0, 0, L)], vn(va(o, z, .6)), 10, vm(c, 1.25), None, 10, 0)
def moonfin(H, p, s, star):
    x, y, z = p; n = 8 if H.hi else 5
    H.lathe(p, [(.09 * s, -.12 * s), (.10 * s, .02 * s), (.035 * s, .10 * s), (.028 * s, .34 * s), (.07 * s, .40 * s), (.012 * s, .56 * s)], n, GOLD, 13)
    cy = y + .86 * s
    if star:
        for d in (-1, 1):
            for i in range(10):
                a, b = i / 10 * TAU + math.pi / 2, (i + 1) / 10 * TAU + math.pi / 2; r0, r1 = (.12, .30) if i & 1 else (.30, .12)
                H.poly([(x, cy, z + d * .07 * s), (x + math.cos(a) * r0 * s, cy + math.sin(a) * r0 * s, z), (x + math.cos(b) * r1 * s, cy + math.sin(b) * r1 * s, z)], (math.cos((a + b) / 2) * .6, math.sin((a + b) / 2) * .6, d), 13, GOLD, None, 10, 0)
    else:
        m = 16 if H.hi else 8
        H.tube([(x + math.cos(a) * .27 * s, cy + math.sin(a) * .27 * s, z) for a in [-.62 + i / m * (math.pi + 1.24) + math.pi for i in range(m + 1)]], lambda t: s * (.012 + .07 * math.sin(math.pi * t) ** 1.3), 7 if H.hi else 4, GOLD, 13, True)

def hat(H, cx, cz, R, y0, h, bx, bz, col, group, rows, band=True):
    fl = .30
    r = lambda t: R * (max(0, t) * (1 - fl) + fl * max(0, t) ** 3.4) + .015
    y = lambda t: y0 + h * (1 - t) - .11 * h * math.sin(math.pi * clamp(t, 0, 1)) * .6
    cen = lambda t: (bx * max(0, 1 - t) ** 2.6, bz * max(0, 1 - t) ** 2.6)
    P = revroof(H, cx, cz, r, y, col, group, rows, cen, 3 if False else 11)
    n = 28 if H.hi else 10
    if band:
        for t, w, c in ((.70, .17, GOLD), (.735, .05, vm(col, .55))):
            H.sweep([(cx + cen(t)[0] + math.cos(i / n * TAU) * (r(t) + .10), y(t) + .03, cz + cen(t)[1] + math.sin(i / n * TAU) * (r(t) + .10)) for i in range(n + 1)], w, .05, c, 13 if c == GOLD else 8, (0, 1, 0), False, 0, back=True)
        if H.hi:      # ดาวบนหมวก
            for k, (u, t) in enumerate(((.70, .42), (.80, .55), (.62, .60), (.88, .36), (.73, .22))):
                q = P(u, t); o = vn(vs(q, (cx + cen(t)[0], q[1] - .7, cz + cen(t)[1]))); a_ = vn(vx(o, (0, 1, 0))); b_ = vx(a_, o); c = va(q, o, .11); s = .17 if k & 1 else .12
                for i in range(10):
                    a, b = i / 10 * TAU, (i + 1) / 10 * TAU; r0, r1 = (.42, 1) if i & 1 else (1, .42)
                    H.poly([va(c, o, .03), va(va(c, a_, math.sin(a) * r0 * s), b_, math.cos(a) * r0 * s), va(va(c, a_, math.sin(b) * r1 * s), b_, math.cos(b) * r1 * s)], o, 13, GOLD, None, 10, 0)
    tp = (cx + bx, y(0), cz + bz); return tp

def house5(P):
    H = House(P, 53); hi = H.hi
    col, W_, ST, R0, TR = (.33, .17, .43), (.87, .80, .78), (.52, .51, .58), 2.20, (.46, .28, .36)
    F = arcF(0, .30, R0); PI = math.pi
    dr = dict(x=0, y=.24, w=1.0, h=1.98); wa = dict(x=-1.66, y=1.16, w=.70, h=.98, k=1); wb = dict(wa, x=1.66); wc = dict(x=3.45, y=1.66, r=.34); wd = dict(x=5.25, y=1.16, w=.70, h=.98, k=1); we = dict(wd, x=-5.35)
    HL = [dr, wa, wb, wc, wd, we]
    wall(H, F, -PI * R0, PI * R0, .50, 2.98, HL, 11, W_, .18, xs=F.arc(32 if hi else 14))
    B = arcF(0, .30, R0 + .11); k = (R0 + .11) / R0; bdr = dict(x=0, y=-.6, w=1.14, h=1.3, k=0)
    wall(H, B, -PI * (R0 + .11), PI * (R0 + .11), -.5, .60, [bdr], 20 if hi else 2, vm(ST, .62) if hi else ST, .12, xs=B.arc(32 if hi else 14))
    if hi:
        courses(H, B, -PI * (R0 + .11), PI * (R0 + .11), -.14, .57, [bdr], .035, ST, .34, .50)
        a0 = .62; a1 = 2 * PI * (R0 + .11) - .62
        for i in range(24): H.hexa(lambda u, v, w: B(mix(a0, a1, (i + u * .96) / 24), .57 + v * (.11 - .06 * w), mix(-.15, .06, w)), .016 if i & 1 else 0, 20, vm(SLAB, H.rr(.82, 1.02)), ('z-', 'y-'))
    ringpts = lambda r, y, n: [(math.sin(i / n * TAU) * r, y, .30 - math.cos(i / n * TAU) * r) for i in range(n + 1)]
    H.sweep(ringpts(R0 + .02, 2.82, 36 if hi else 14), .19, .10, WOOD, 8, (0, 1, 0), False, back=True)
    for th in (-2.02, -.40, .40, 1.10, 2.02, 2.72, -2.72):
        G = tanF(0, .30, R0, th); H.sweep([G(0, .66, .03), G(0, 1.7, .03), G(0, 2.76, .03)], .13, .10, WOOD, 8, vs(G(0, 0, 1), G(0, 0, 0)), False, back=False)
        if hi and abs(th) > 1:
            for s in (-1, 1): H.sweep([G(s * .05, 2.20, .04), G(s * .20, 2.56, .05), G(s * .44, 2.74, .05)], .08, .08, WOOD, 8, vs(G(0, 0, 1), G(0, 0, 0)), False, back=False)
    q = hat(H, 0, .30, 2.76, 2.88, 3.75, .95, -.20, col, 'main', 13)
    moonfin(H, q, .95, False)
    # ประตู หน้าต่าง
    D = tanF(0, .30, R0 + .03, 0)
    arch_stones(H, D, dr, .22, .16); door(H, D, dr, (.36, .20, .44), wreath=False)
    steps(H, P, [(-.82, .82, .235, -2.64, -1.72, 3), (-1.02, 1.02, .115, -3.04, -2.58, 4)])
    H.box(ID, -.56, .56, -.35, .232, -2.0, -1.66, 0, 20, vm(SLAB, .72), ('y-', 'z+'))
    lantern(H, tanF(0, .30, R0, .46), 0, 1.86, .25, .74)
    for w in HL[1:]:
        G = tanF(0, .30, R0 + .045, w['x'] / R0)
        window(H, G, dict(w, x=0), lat=0 if w.get('r') else 1, trim=TR, fr=TR, box=3 if w is wa else 1 if w is wb else 5 if w is we else None, corbel=hi)
    P.cyl(0, .30, R0 + .12, -.5, 2.95)
    P.grid(H.shell('main'), .3)
    # ---------- หอดูดาว ----------
    cx, cz, R1, R2 = -2.86, .62, 1.12, 1.30
    U = arcF(cx, cz, R1); V = arcF(cx, cz, R2)
    t1 = dict(x=.10, y=1.30, w=.52, h=.86, k=1); t2 = dict(x=-.95, y=2.55, r=.24); TW = [dict(x=x, y=4.02, w=.56, h=.86, k=1) for x in (-2.05, -1.02, 0, 1.02)]
    wall(H, U, -PI * R1, PI * R1, -.5, 3.62, [t1, t2], 20 if hi else 2, vm(ST, .6) if hi else ST, .16, xs=U.arc(20 if hi else 10))
    if hi: courses(H, U, -PI * R1, PI * R1, -.12, 3.50, [t1, t2], .04, ST, .34, .54)
    H.lathe((cx, 0, cz), [(R1 + .02, 3.50), (R1 + .09, 3.60), (R2 + .07, 3.78), (R2 + .07, 3.90), (R2 - .02, 3.93)], 28 if hi else 12, SLAB, 20, sm=30)
    wall(H, V, -PI * R2, PI * R2, 3.90, 5.10, TW, 11, W_, .14, xs=V.arc(24 if hi else 10))
    for i in range(9 if hi else 0):
        G = tanF(cx, cz, R1, i / 9 * TAU + .2); H.sweep([G(0, 3.08, .02), G(0, 3.32, .09), G(0, 3.62, .21)], .13, .13, WOOD, 8, vs(G(1, 0, 0), G(0, 0, 0)))
    for x in (-3.05, -1.54, -.51, .51, 1.54, 3.05) if hi else (-.51, .51):
        G = tanF(cx, cz, R2, x / R2); H.sweep([G(0, 3.93, .02), G(0, 5.02, .02)], .11, .09, WOOD, 8, vs(G(0, 0, 1), G(0, 0, 0)), False, back=False)
    for w, Rr in ((t1, R1), (t2, R1)): window(H, tanF(cx, cz, Rr + .05, w['x'] / Rr), dict(w, x=0), trim=SLAB, tm=20, lat=0 if w.get('r') else 1)
    for w in TW: window(H, tanF(cx, cz, R2 + .03, w['x'] / R2), dict(w, x=0), trim=TR, fr=TR, corbel=False)
    q2 = hat(H, cx, cz, 1.80, 4.92, 2.85, -.62, .14, col, 'tow', 10, band=False)
    moonfin(H, q2, .85, True)
    H.sweep([(cx + math.cos(i / 20 * TAU) * 1.73, 4.90, cz + math.sin(i / 20 * TAU) * 1.73) for i in range(21)], .06, .05, GOLD, 13, (0, 1, 0), False, 0, back=False)
    P.cyl(cx, cz, R1 + .06, -.5, 3.6); P.cyl(cx, cz, R2 + .09, 3.5, 5.1); P.grid(H.shell('tow'), .25)
    # กล้องดูดาวทองเหลือง
    BR = (.88, .62, .27); x, z, a = -3.05, -1.92, .62; dy, dz = math.sin(a), -math.cos(a)
    for i in range(3):
        w = i / 3 * TAU + .5; H.sweep([(x + math.sin(w) * .07, 1.16, z + math.cos(w) * .07), (x + math.sin(w) * .42, -.06, z + math.cos(w) * .42)], .055, .055, WOOD2)
    H.lathe((x, 0, z), [(.09, 1.12), (.11, 1.16), (.05, 1.27)], 10 if hi else 6, BR, 13)
    A = lambda l: (x, 1.30 + dy * l, z + dz * l)
    for l0, l1, r0, r1 in ((-.46, -.34, .035, .048), (-.34, .10, .062, .064), (.10, .58, .088, .092), (.58, .74, .110, .112)):
        H.tube([A(l0), A((l0 + l1) / 2), A(l1)], lambda t, r0=r0, r1=r1: mix(r0, r1, t), 12 if hi else 7, BR, 13, True)
    for l in (-.34, .10, .58): H.tube([A(l - .02), A(l + .02)], .118 if l > 0 else .075, 12 if hi else 6, vm(GOLD, 1.1), 13, True)
    H.tube([A(.742), A(.748)], .09, 10 if hi else 6, (.20, .35, .55), 0, True)
    P.cyl(x, z, .24, -.1, 1.25); P.box(x, -2.19, 0, .12, .34, 1.25, 1.75)
    # หม้อปรุงยา
    x, z, G_ = 1.92, -2.45, (.16, .95, .42); seg = 16 if hi else 9
    H.lathe((x, 0, z), [(1e-5, .16), (.16, .17), (.30, .28), (.36, .44), (.31, .60), (.27, .66), (.34, .70), (.32, .735), (.27, .72), (.25, .62)], seg, (.17, .16, .20), 13, sm=50)
    H.lathe((x, 0, z), [(.265, .635), (1e-5, .655)], seg, G_, 10)
    for a_, b_, r in ((.08, .05, .06), (-.10, .02, .045), (.02, -.12, .04), (-.04, .13, .035), (.05, -.02, .09)) if hi else ():
        H.ball((x + a_, .655 + (.22 if r > .08 else 0), z + b_), r * (.5 if r > .08 else 1), vm(G_, 1.25), 10, 6)
    for i in range(3):
        a_ = i / 3 * TAU + .3; H.sweep([(x + math.cos(a_) * .22, .26, z + math.sin(a_) * .22), (x + math.cos(a_) * .31, -.03, z + math.sin(a_) * .31)], .055, .055, IRON, 13)
    for i in range(6 if hi else 3):
        a_ = i / (6 if hi else 3) * TAU; H.tube([(x + math.cos(a_) * .05, .06, z + math.sin(a_) * .05), (x + math.cos(a_) * .42, .035, z + math.sin(a_) * .42)], .042, 6 if hi else 4, WOOD, 8, True)
    for i in range(7 if hi else 0):
        a_ = i / 7 * TAU; H.ball((x + math.cos(a_) * .48, .02, z + math.sin(a_) * .48), .08, vm(STONE, H.rr(.8, 1.15)), 9, 6, .8)
    H.sweep([(x - .1, .66, z + .02), (x + .14, .9, z - .05), (x + .46, 1.12, z - .1)], .04, .04, OAK)
    P.cyl(x, z, .36, -.1, .72); H.L.append((x, .9, z, 0, 0))
    # คริสตัล
    for cxx, czz, k, C in ((-1.62, -2.42, 1, (.44, .30, .98)), (2.62, -1.30, .8, (.24, .57, 1.0))):
        Lc = [(0, 0, 0, 1, 0, .15, .86), (.17, .05, .42, 1, .12, .10, .56), (-.18, .03, -.45, 1, .1, .105, .60), (.05, -.16, .12, 1, -.5, .085, .44), (-.05, .17, -.1, 1, .55, .09, .48), (.24, -.10, .75, 1, -.3, .06, .32), (-.22, -.12, -.7, 1, -.4, .06, .30)]
        for a_, b_, dx, dy_, dzz, r, l in (Lc if hi else Lc[:5]): crystal(H, (cxx + a_ * k, 0, czz + b_ * k), (dx, dy_, dzz), r * k, l * k, C)
        for i in range(8 if hi else 4):
            a_ = i / (8 if hi else 4) * TAU + H.rr(-.2, .2); H.ball((cxx + math.cos(a_) * .34 * k, .01, czz + math.sin(a_) * .34 * k), H.rr(.08, .13) * k, vm(ST, H.rr(.8, 1.15)), 9, 6, .75)
        P.cyl(cxx, czz, .24 * k, -.1, .62 * k)
    H.ivy(tanF(cx, cz, R1, .55), [(.0, .05), (-.08, .8), (.06, 1.6), (-.08, 2.4), (.02, 3.1)], [], 40, (.24, .42, .20), .15); H.ivy(tanF(0, .30, R0, 1.98), [(0, .05), (-.2, .8), (.02, 1.6), (-.1, 2.3)], [], 30, (.24, .42, .20), .16)
    H.flush()
    return H
