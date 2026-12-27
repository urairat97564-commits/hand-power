# แบบ 6: ร้านขนมปัง อิฐก่อ หน้าจั่วขั้นบันได หน้าต่างโค้งยื่น ปีกซ้ายมีแผงขนมปังใต้ผ้าใบลาย เตาอบโดมอิฐ
from m_lib import *

WHITE, TRIM, GREEN = (.93, .87, .76), (.90, .86, .78), (.17, .38, .35)

def loaf(H, x, y, z, L, w, a, c=(.74, .43, .17)):
    cs, sn = math.cos(a), math.sin(a); n, m = (6, 4) if H.hi else (4, 2)
    def P(i, j):
        u = i / n * TAU; l = (j / m) * 2 - 1; q = max(0, 1 - l * l) ** .4; X = l * L / 2; Y = math.sin(u) * w * .42 * q; Z = math.cos(u) * w / 2 * q
        return (x + X * cs - Z * sn, y + w * .36 + Y, z + X * sn + Z * cs)
    for j in range(m):
        for i in range(n):
            g = max(0, math.sin((i + .5) / n * TAU)); k = .72 + .45 * g + (.3 if j & 1 and g > .5 else 0)
            H.poly([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], vs(P(i + .5, j + .5), (x, y + w * .36, z)), 0, tuple(round(v * 12) / 12 for v in vm(c, k)), None, 70, .3)
def basket(H, x, y, z, w, d, h):
    c = (.60, .41, .22); n = 12 if H.hi else 6
    def P(i, k, yy):
        a = i / n * TAU; X, Z = math.cos(a), math.sin(a); q = (abs(X) ** 4 + abs(Z) ** 4) ** .25; return (x + X / q * w / 2 * k, y + yy, z + Z / q * d / 2 * k)
    for i in range(n):
        for k0, y0, k1, y1, cc in ((.86, 0, .93, h * .5, .88), (.93, h * .5, 1.0, h, 1.06)):
            H.poly([P(i, k0, y0), P(i + 1, k0, y0), P(i + 1, k1, y1), P(i, k1, y1)], (math.cos((i + .5) / n * TAU), .1, math.sin((i + .5) / n * TAU)), 18, vm(c, cc), [(i * .4, y0 * 4), (i * .4 + .4, y0 * 4), (i * .4 + .4, y1 * 4), (i * .4, y1 * 4)], 50, .4)
    H.tube([P(i, 1.0, h) for i in range(n + 1)], .018, 4, vm(c, 1.2), 18)
    H.poly([P(i, .9, h * .55) for i in range(n)], (0, 1, 0), 0, (.82, .76, .63), None, 10, .3)

def pretzel(G, n, H):
    m = 22 if H.hi else 10
    pts = []
    for i in range(m + 1):
        t = i / m * 2 - 1; a = t * 2.62; e = max(0, abs(t) - .72)
        pts.append(G(math.sin(a) * .18 * (1 - .10 * abs(t)) - math.copysign(e * .75, t), -.01 - math.cos(a) * .135 - e * .50, .012 + (.012 if abs(t) > .7 and t > 0 else 0)))
    H.tube(pts, .034, 6 if H.hi else 4, (.70, .39, .13), 0, True)

def awning(H, x0, x1, z0, z1, y0, y1, A, B):
    n = max(4, round((x1 - x0) / .27)); f = lambda t: mix(y0, y1, t) - .07 * math.sin(math.pi * t); k = 5 if H.hi else 2
    for i in range(n):
        a, b = mix(x0, x1, i / n), mix(x0, x1, (i + 1) / n); c = A if i & 1 else B; m = (a + b) / 2
        for j in range(k):
            t, u = j / k, (j + 1) / k
            for up, col, dy in ((1, c, 0), (-1, vm(c, .65), -.012)):
                H.poly([(a, f(t) + dy, mix(z0, z1, t)), (m, f(t) + .022 * up + dy, mix(z0, z1, t)), (m, f(u) + .022 * up + dy, mix(z0, z1, u)), (a, f(u) + dy, mix(z0, z1, u))], (0, up, -.2), 0, col, None, 50, .3, 'awn')
                H.poly([(m, f(t) + .022 * up + dy, mix(z0, z1, t)), (b, f(t) + dy, mix(z0, z1, t)), (b, f(u) + dy, mix(z0, z1, u)), (m, f(u) + .022 * up + dy, mix(z0, z1, u))], (0, up, -.2), 0, col, None, 50, .3, 'awn')
        w = (b - a) / 2; K = 6 if H.hi else 3
        e = lambda v: y1 - .11 - .10 * math.sqrt(max(0, 1 - v * v))
        lo = [(m + w * (-1 + 2 * j / K), e(-1 + 2 * j / K), z1) for j in range(K + 1)]
        for s in (-1, 1): H.poly([(a, y1, z1 + .004 * s), (b, y1, z1 + .004 * s), *[(p[0], p[1], z1 + .004 * s) for p in lo[::-1]]], (0, 0, s), 0, vm(c, .94 if s < 0 else .62), None, 10, .2)
    H.tube([(x0, y1 - .01, z1 + .02), (x1, y1 - .01, z1 + .02)], .022, 5 if H.hi else 3, IRON)

def brickwork(H, F, a0, a1, y0, y1, holes, top=None, col=BRICK):
    wall(H, F, a0, a1, y0, top or y1, holes, 2, vm(col, .92) if not H.hi else (.74, .62, .50), .16)
    if H.hi: courses(H, F, a0, a1, y0 + .02, y1, holes, .024, col, .235, .50, top=top, pad=.09, gap=.006, bev=.018)

def house6(P):
    H = House(P, 61); hi = H.hi; X, zf, zb = 2.05, -1.9, 1.95
    dr = dict(x=0, y=.24, w=1.0, h=2.02); wl = dict(x=-1.32, y=1.06, w=.70, h=1.10, k=.35); bo = dict(x=1.32, y=.90, w=1.14, h=1.34, k=.01)
    ga = dict(x=0, y=3.42, w=.80, h=1.10); wr = dict(x=-1.05, y=1.06, w=.70, h=1.10, k=.35); b1 = dict(x=-.95, y=1.06, w=.72, h=1.10, k=.35); b2 = dict(b1, x=.95); gb = dict(x=0, y=3.70, r=.30); oc = dict(x=0, y=5.12, r=.21)
    R = Roof(zf + .73, zb, -X, X, 2.78, 2.78, .46, sg=.18, fl=.20, wob=.04, T=lambda a, b, c: (c, b, a)); R.sg0 = 0
    front, right, back, left = Fz(zf), Fx(X, 1), Fz(zb, 0, 1), Fx(-X, -1)
    ux = lambda x, z: R.RY(z, min(1, abs(x) / R.hw)) - .12
    brickwork(H, front, -X, X, .40, 2.86, [dr, wl, bo])
    brickwork(H, back, -X, X, .40, 2.86, [b1, b2])
    brickwork(H, right, zf, zb, .40, 2.90, [wr])
    brickwork(H, left, -zb, -zf, .40, 2.90, [])
    for F_, a0, a1, s in ((right, zf, zb, 1), (left, -zb, -zf, -1)):      # ปูนคาดใต้ชายคา
        wall(H, F_, a0, a1, 2.90, lambda a: max(2.90, ux(X, s * a)), [], 11, WHITE, .1, 4, [a0 + (a1 - a0) * i / 6 for i in range(1, 6)])
        H.sweep([F_(a0, 2.92, .04), F_((a0 + a1) / 2, 2.91, .04), F_(a1, 2.92, .04)], .17, .13, WOOD, 8, vs(F_(0, 0, 1), F_(0, 0, 0)))
    wall(H, back, -X, X, 2.86, lambda a: ux(a, zb), [gb], 11, WHITE, .14, 3, (-1.6, -1.0, -.5, 0, .5, 1.0, 1.6))
    timbers(H, back, [gb], [('r', 2.90, -X - .05, X + .05, .20), ('p', -.60, 3.0, 4.2, .12), ('p', .60, 3.0, 4.2, .12), ('r', 4.24, -.98, .98, .13), ('p', 0, 4.3, 5.24, .11), ('b', -1.66, 3.0, -.68, 4.0, .11, .12), ('b', 1.66, 3.0, .68, 4.0, .11, -.12)])
    window(H, back, gb, trim=TRIM)
    # หน้าจั่วอิฐขั้นบันได
    ST_ = [(2.16, 3.42), (1.72, 3.98), (1.29, 4.54), (.86, 5.10), (.44, 5.66), (0, 6.18)]
    def stop(a):
        t = abs(a)
        for (x0_, y0_), (x1_, y1_) in zip(ST_, ST_[1:]):
            if t > x1_: return y0_
        return ST_[-1][1]
    edges = sorted({s * x for x, _ in ST_ for s in (-1, 1)} | {0})
    for a0, a1 in zip(edges, edges[1:]):
        h = stop((a0 + a1) / 2); hs = [o for o in (ga, oc) if a0 < o['x'] + hR(o) and a1 > o['x'] - hR(o)]
        for F, s in ((front, 1), (Fz(zf + .28, 0, 1), -1)):
            wall(H, F, *((a0, a1) if s > 0 else (-a1, -a0)), 2.86, h, hs if s > 0 else [], 2, (.74, .62, .50) if hi else BRICK, .16, a0)
    if hi:
        for y0_, y1_, w_ in ((2.86, 3.42, 2.14), (3.42, 3.98, 1.70), (3.98, 4.54, 1.27), (4.54, 5.10, .84), (5.10, 5.66, .42)):
            courses(H, front, -w_, w_, y0_, y1_, [ga, oc], .03, BRICK, .28, .52, pad=.11)
    for (x0_, y0_), (x1_, y1_) in zip(ST_, ST_[1:]):      # หินปิดหัวขั้น
        for s in (-1, 1):
            a, b = sorted((s * (x1_ - .02), s * (x0_ + .07)))
            H.box(ID, a, b, y0_ - .01, y0_ + .12, zf - .09, zf + .34, .035, 20, vm(SLAB, H.rr(.86, 1.05)))
            H.box(ID, *sorted((s * (x1_ + .005), s * (x1_ - .06 if x1_ else .0))), y0_ + .12, y1_, zf + .0, zf + .28, 0, 2, BRICK, ('y-', 'y+'))
    H.box(ID, -.46, .46, 6.17, 6.32, zf - .10, zf + .36, .045, 20, SLAB)
    H.lathe((0, 6.32, zf + .13), [(.10, 0), (.12, .08), (.04, .14), (.10, .24), (1e-5, .46)], 8 if hi else 5, GOLD, 13)
    for s in (-1, 1):      # บ่าหน้าจั่ว บังหัวหลังคา
        a, b = sorted((s * (X - .02), s * 2.56)); H.box(ID, a, b, 2.80, 3.42, zf - .04, zf + .30, .03, 2, BRICK); H.box(ID, *sorted((s * 2.12, s * 2.62)), 3.41, 3.53, zf - .09, zf + .34, .035, 20, vm(SLAB, .95))
    H.sweep([(-X - .1, 2.92, zf - .06), (0, 2.90, zf - .06), (X + .1, 2.92, zf - .06)], .20, .12, WOOD, 8, (0, 0, -1))
    window(H, front, ga, sh=GREEN, box=1, trim=TRIM, arch=False); window(H, front, oc, trim=TRIM)
    plinth(H, Fz(zf - .10), -X - .1, X + .1, 0, .46); plinth(H, Fz(zb + .10, 0, 1), -X - .1, X + .1, None, .46); plinth(H, Fx(X + .10, 1), zf - .1, zb + .1, None, .46)
    for x in (-1, 1):
        for z in (zf, zb): quoins(H, X * x, z, x, 1 if z > 0 else -1, .48, 2.80, 7)
    roof(H, R, BROWN, 'main', fin=0, gut=(-1,), barge='back', under=True, moss=1)
    # ประตู หน้าต่าง
    arch_stones(H, front, dr, .21, .17); door(H, front, dr, GREEN, wreath=False)
    steps(H, P, [(-.80, .80, .235, -2.58, -1.80, 3), (-1.02, 1.02, .115, -3.02, -2.53, 4)])
    H.box(ID, -.56, .56, -.35, .232, -1.92, -1.66, 0, 20, vm(SLAB, .72), ('y-', 'z+'))
    window(H, front, wl, trim=TRIM, box=0, sh=GREEN); window(H, right, wr, trim=TRIM, sh=GREEN); window(H, back, b1, trim=TRIM, sh=GREEN); window(H, back, b2, trim=TRIM, sh=GREEN)
    lantern(H, front, -.84, 1.96, .27, .74)
    # หน้าต่างโค้งยื่นสามด้าน
    A = [(.68, zf), (.92, zf - .50), (1.72, zf - .50), (1.96, zf)]
    for i in range(3):
        a, b = A[i], A[i + 1]; L = math.dist(a, b); c, s = (b[0] - a[0]) / L, (b[1] - a[1]) / L; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        Q = (lambda a_, y, o, c=c, s=s, m=m: (m[0] + a_ * c + o * s, y, m[1] + a_ * s - o * c))
        w = .66 if i == 1 else .34; h = dict(x=0, y=1.0, w=w, h=1.12, k=.3 if i == 1 else .5)
        brickwork(H, Q, -L / 2, L / 2, -.5, .90, [])
        wall(H, Q, -L / 2, L / 2, .90, 2.34, [h], 8, TRIM, .10, i)
        window(H, Q, h, trim=None, lat=1, fr=(.62, .58, .50))
        H.box(Q, -L / 2 - .03, L / 2 + .03, .86, .96, -.08, .09, .02, 20, vm(SLAB, .96))
        H.box(Q, -L / 2 - .02, L / 2 + .02, 2.24, 2.37, -.05, .06, .02, 8, TRIM)
        if i == 1 and hi:
            for k_, x_ in enumerate((-.24, 0, .24)):
                p = Q(x_, .96, .05); loaf(H, p[0], p[1], p[2], .22, .11, .3 - .3 * k_)
    E = [(.54, zf), (.83, zf - .68), (1.81, zf - .68), (2.10, zf)]; I_ = [(.80, zf - .01), (1.02, zf - .01), (1.62, zf - .01), (1.84, zf - .01)]
    for i in range(3):
        a, b, p, q = E[i], E[i + 1], I_[i], I_[i + 1]
        Pt = lambda u, t: (mix(mix(p[0], q[0], u), mix(a[0], b[0], u), t), 2.86 - .52 * t + .06 * t * t, mix(mix(p[1], q[1], u), mix(a[1], b[1], u), t))
        tiles(H, Pt, BROWN, 'bay', 4, lambda t, L=math.dist(a, b): max(.3, L * t), out=lambda u, t: (1.32, 0, zf + .3), under=False)
    H.poly([(E[0][0], 2.34, zf), (E[1][0], 2.34, E[1][1]), (E[2][0], 2.34, E[2][1]), (E[3][0], 2.34, zf)], (0, -1, 0), 8, WOOD2)
    H.sweep([(e[0], 2.33, e[1]) for e in E], .06, .07, WOOD2, 8, (0, 1, 0))
    P.box(1.32, zf - .28, 0, .50, .30, -.5, 2.36); P.box(1.32, zf - .15, 0, .60, .15, -.5, 2.36); P.grid(H.shell('bay'), .18, True)
    # ---------- ปีกซ้าย ----------
    x0, x1 = -4.55, -X
    q = Roof(x0, x1 - .12, -1.15, 1.60, 2.36, 1.55, .34, sg=.10, fl=.18, wob=.03)
    roof(H, q, BROWN, 'wing', fin=2, barge=True, under=True, moss=1)
    wq = dict(x=-3.32, y=1.14, w=1.30, h=.96, k=.2); vq = dict(x=-.2, y=1.15, w=.60, h=.90, k=.35); Hh = 2.44
    f = lambda x: q.RY(x, abs(-1.15 - q.zm) / q.hw) - .12; g_ = lambda x: q.RY(x, abs(1.60 - q.zm) / q.hw) - .12
    Wf, Wb, Wl = Fz(-1.15), Fz(1.60, 0, 1), Fx(x0, -1)
    brickwork(H, Wf, x0, x1, .38, min(Hh, f(-3)), [wq]); brickwork(H, Wb, -x1, -x0, .38, min(Hh, g_(-3)), []); brickwork(H, Wl, -1.60, 1.15, .38, Hh, [vq])
    wall(H, Wl, -1.60, 1.15, Hh, lambda a: q.RY(x0, min(1, abs(-a - q.zm) / q.hw)) - .10, [], 11, WHITE, .14, 5, (-.225,))
    timbers(H, Wl, [], [('r', Hh + .04, -1.58, 1.13, .16), ('p', -.225, Hh, 3.72, .11), ('b', -1.22, Hh + .1, -.31, 3.1, .10, .06), ('b', .77, Hh + .1, -.14, 3.1, .10, -.06)])
    for z, sz in ((-1.15, -1), (1.60, 1)): quoins(H, x0, z, -1, sz, .42, 2.36, 6)
    plinth(H, Fz(-1.24), x0 - .09, x1, None, .42); plinth(H, Fz(1.69, 0, 1), -x1, -x0 + .09, None, .42); plinth(H, Fx(x0 - .09, -1), -1.69, 1.24, None, .42)
    window(H, Wf, wq, trim=TRIM, lat=1, arch=False); window(H, Wl, vq, trim=TRIM, box=6)
    # แผงขนมปัง + ผ้าใบ
    ax0, ax1, za, ze = -4.42, -2.18, -1.17, -2.62
    awning(H, ax0, ax1, za, ze, 2.40, 1.98, (.76, .18, .14), (.96, .92, .82))
    for x in (ax0 + .05, ax1 - .05):
        H.sweep([(x, -.2, ze + .06), (x, 1.98, ze + .06)], .09, .09, TRIM); P.cyl(x, ze + .06, .06, -.2, 1.95)
        H.ball((x, 2.02, ze + .06), .065, TRIM, 8, 6 if hi else 4); H.sweep([(x, 1.99, ze + .08), (x, 2.38, za)], .05, .05, WOOD2)
    P.box((ax0 + ax1) / 2, (za + ze) / 2, -math.pi / 2, (za - ze) / 2, (ax1 - ax0) / 2, [2.32, 1.86], [2.42, 1.98], True)
    cz0, cz1 = -2.34, -1.66
    n = 9 if hi else 1
    for i in range(n): H.box(ID, mix(ax0 + .14, ax1 - .14, i / n) + .006, mix(ax0 + .14, ax1 - .14, (i + 1) / n) - .006, .0, .84, cz0, cz0 + .05, .01, 8, vm(GREEN, .88 + .28 * ((i * 3) % 4) / 3))
    for x in (ax0 + .14, ax1 - .19): H.box(ID, x, x + .05, 0, .84, cz0 + .05, cz1, .012, 8, vm(GREEN, .85))
    H.box(ID, ax0 + .06, ax1 - .06, .84, .90, cz0 - .07, cz1, .018, 8, OAK)
    if hi: H.box(ID, ax0 + .12, ax1 - .12, .40, .46, cz0 - .015, cz0, 0, 8, vm(OAK, 1.1), ('z+',))
    P.box((ax0 + ax1) / 2, (cz0 - .07 + cz1) / 2, 0, (ax1 - ax0) / 2 - .06, (cz1 - cz0 + .07) / 2, -.1, .90, True)
    y = .90
    basket(H, -3.98, y, -2.02, .66, .52, .16)
    for a_, b_, r_ in ((-.14, -.10, .3), (.14, -.08, -.2), (-.10, .12, -.5), (.16, .13, .4)): loaf(H, -3.98 + a_, y + .09, -2.02 + b_, .30, .17, r_)
    loaf(H, -3.97, y + .19, -2.01, .30, .17, .9)
    basket(H, -3.30, y, -2.02, .44, .50, .30)
    for i in range(6 if hi else 3):
        a = i * 1.05; bx, bz = -3.30 + math.cos(a) * .11, -2.02 + math.sin(a) * .11
        H.tube([(bx, y + .16, bz), (bx + math.cos(a) * .05, y + .38, bz + math.sin(a) * .05), (bx + math.cos(a) * .12, y + .62, bz + math.sin(a) * .12)], lambda t: .026 + .024 * math.sin(math.pi * t), 6 if hi else 4, (.76, .46, .19), 0, True)
    basket(H, -2.66, y, -2.02, .62, .52, .15)
    for i in range(13 if hi else 6):
        a = i * 2.4; r_ = .055 + .16 * math.sqrt(i / 13); H.ball((-2.66 + math.cos(a) * r_, y + .10 + .08 * (1 - i / 13), -2.02 + math.sin(a) * r_ * .85), .068, (.46, .64, .16) if i % 4 == 1 else (.80, .12, .09), 0, 7 if hi else 5)
    if hi:      # ราวแขวนขนมปังใต้ผ้าใบ
        H.sweep([(ax0 + .08, 1.93, -2.36), (ax1 - .08, 1.93, -2.36)], .035, .035, IRON, 13, (0, 1, 0))
        for i, x in enumerate((-3.95, -3.55, -3.05, -2.62)):
            H.tube([(x, 1.92, -2.36), (x, 1.76, -2.36)], .006, 3, (.6, .5, .3), 0)
            H.tube([(x + math.cos(a) * .085, 1.68 + math.sin(a) * .085, -2.36) for a in [j / 10 * TAU for j in range(11)]], .028, 5, (.72, .42, .15), 0)
    P.box(-3.33, -1.0, 0, 1.3, .16, -.5, 2.4)
    P.box((x0 + x1) / 2, .225, 0, (x1 - x0) / 2 + .04, 1.42, -.5, 2.30)
    P.grid(H.shell('wing'), .3); P.grid(H.shell('awn'), .24, True)
    # ---------- เตาอบโดมอิฐ ----------
    ox, oz, r = X + .42, .72, .80
    H.box(ID, X - .05, ox + .74, -.3, .62, oz - .92, oz + .86, 0, 2, (.58, .48, .40) if hi else BRICK, ('y-',))
    if hi:
        courses(H, Fz(oz - .92), X - .02, ox + .73, -.1, .60, [], .03, BRICK, .23, .42); courses(H, Fx(ox + .74, 1), oz - .90, oz + .84, -.1, .60, [], .03, BRICK, .23, .42); courses(H, Fz(oz + .86, 0, 1), -ox - .73, -X + .02, -.1, .60, [], .03, BRICK, .23, .42)
    H.box(ID, X - .05, ox + .80, .61, .71, oz - .98, oz + .92, .028, 20, SLAB)
    seg, rows = (20, 7) if hi else (10, 4)
    def Pd(i, j):
        a = i / seg * TAU; v = j / rows * math.pi / 2 * .999; q_ = math.cos(v) * (1 + .04 * math.sin(v * 2)); return (ox + math.cos(a) * r * q_, .69 + .94 * math.sin(v), oz + math.sin(a) * r * q_)
    for j in range(rows):
        for i in range(seg):
            o_ = .5 * (j & 1); Q_ = [Pd(i + o_, j), Pd(i + 1 + o_, j), Pd(i + 1 + o_, j + 1), Pd(i + o_, j + 1)]
            H.poly(Q_, vs(Pd(i + .5 + o_, j + .5), (ox, .6, oz)), 2, vm(BRICK, H.rr(.90, 1.14)), [(i * .4, j * .26), (i * .4 + .4, j * .26), (i * .4 + .4, j * .26 + .26), (i * .4, j * .26 + .26)], 45, .5)
    Fm = Fz(oz - .90, ox + .16)
    wall(H, Fm, -.36, .36, .70, 1.32, [dict(x=0, y=.72, w=.52, h=.48, k=1)], 2, vm(BRICK, .92), .20)
    for s in (-1, 1): H.poly([(ox + .16 + s * .36, .70, oz - .90), (ox + .16 + s * .36, .70, oz - .45), (ox + .16 + s * .36, 1.32, oz - .45), (ox + .16 + s * .36, 1.32, oz - .90)], (s, 0, 0), 2, vm(BRICK, .85))
    H.box(ID, ox - .24, ox + .56, 1.30, 1.40, oz - .97, oz - .42, .025, 20, SLAB)
    zz = oz - .72; k = 8 if hi else 4
    H.poly([(ox - .12, .72, zz), (ox + .44, .72, zz), (ox + .44, 1.22, zz), (ox - .12, 1.22, zz)], (0, 0, -1), 0, (.05, .03, .02), None, 10, 0)
    for i in range(k):
        a, b = -.24 + .48 * i / k, -.24 + .48 * (i + 1) / k; h_ = lambda v: .76 + .26 * math.sqrt(max(0, 1 - (v / .26) ** 2)) * (.7 + .3 * math.sin(v * 40))
        H.poly([(ox + .16 + a, .73, zz - .01), (ox + .16 + b, .73, zz - .01), (ox + .16 + b, h_(b), zz - .01), (ox + .16 + a, h_(a), zz - .01)], (0, 0, -1), 10, (1.35, .46, .09), None, 10, 0)
    arch_stones(H, Fm, dict(x=0, y=.72, w=.52, h=.48), .13, .05)
    H.W.append((ox + .16, .95, oz - 1.02)); H.L.append((ox + .16, .9, oz - 1.06, 0, 0))
    P.box((X + ox + .80) / 2, oz - .03, 0, (ox + .80 - X) / 2, .95, -.3, .71); P.box(ox, oz, 0, r * .72, r * .72, .6, 1.40); P.box(ox, oz, 0, r * .42, r * .42, 1.3, 1.62); P.box(ox + .16, oz - .66, 0, .36, .26, .6, 1.40)
    H.warp = lambda p: (p[0] + max(0, p[1] - 3.4) * .012, p[1], p[2])
    chimney(H, X + .76, oz + .70, .29, .31, -.4, 5.55, 'main'); H.warp = None; H.M[-1] = (X + .79, 6.3, oz + .70)
    P.box(X + .77, oz + .70, 0, .34, .36, -.3, 5.75)
    signboard(H, -.90, 2.62, front, .55, .66, .56, (.93, .88, .76), icon=lambda G, n: pretzel(G, n, H))
    pot(H, .98, -2.86, .80, 0, 4); P.cyl(.98, -2.86, .16, -.05, .45)
    for x, z, s in ((-1.66, -2.28, 1), (-1.36, -2.42, .85)): sack(H, x, z, s); P.cyl(x, z, .22 * s, -.1, .58 * s)
    H.ivy(left, [(.2, .1), (-.1, 1.0), (.1, 1.9)], [], 0)
    H.flush()
    P.box(0, .025, 0, X + .05, 1.93, -.5, 2.9); P.grid(H.shell('main'), .3)
    P.box(0, zf + .13, 0, 1.3, .16, 2.9, 4.5)
    return H
