# แบบ 2: กระท่อมมุมมน หลังคาฟางหนาเป็นชั้น สันแอ่น หน้าต่างกลมใต้คิ้วฟาง เพิงฟืน ซุ้มกุหลาบ รั้วไม้ขาว
from m_lib import *

THATCH, WHITE = (.62, .46, .22), (.90, .84, .72)

def sm(a, b, x): t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def thatch(H, group):
    L, X, Z, yr, ye, th, n = 1.45, 3.37, 2.47, 5.22, 2.42, .34, 2.5
    BR = [(-1.42, .30, .72, -1), (1.42, .30, .72, -1), (0, .50, .66, -1), (-1.25, .26, .70, 1), (1.25, .26, .70, 1)]
    def tOf(x, z):
        q = max(0, abs(x) - L) / (X - L); w = abs(z) / Z; return (q ** n + w ** n) ** (1 / n)
    def pf(t): s = math.sqrt(t * t + .012) - .11; return yr - (yr - ye) * (1.10 * s - .10 * s * s)
    def top(x, z):
        t = tOf(x, z); h = sum(a * math.exp(-(((x - bx) / w) ** 2) * 1.2) * sm(.30, 1, t) for bx, a, w, sd in BR if z * sd > 0)
        sag = -.26 * max(0, 1 - (x / (L + .5)) ** 2) * max(0, 1 - t * 1.4) + .10 * sm(1.0, 2.3, abs(x)) * max(0, 1 - t * 1.5)
        return pf(t) + h + sag
    E = []; k1, k2 = (16, 14) if H.hi else (6, 6)
    for s in (-1, 1):
        for i in range(k1): x = mix(-L, L, i / k1) * -s; E.append((x, Z * s, x))
        for i in range(k2):
            a = i / k2 * math.pi; c, d = math.sin(a), math.cos(a)
            E.append((-s * (L + (X - L) * abs(c) ** (2 / n)), s * math.copysign(abs(d) ** (2 / n), d) * Z, -s * L))
    N = len(E); A = [0]
    for i in range(N): A.append(A[-1] + math.dist(E[i][:2], E[(i + 1) % N][:2]))
    Hs = math.hypot(yr - ye, Z)
    def at(i, t):
        a = E[i % N]; return (mix(a[2], a[0], t), mix(0, a[1], t))
    rows = 7 if H.hi else 3; cen = (0, ye - 1.5, 0)
    def P(i, t, lift=0, dy=0):
        x, z = at(i, t); return (x, top(x, z) + lift + dy, z)
    def nrm(p): x, y, z = p; return vn((x * .25, 1, z * .8))
    for r in range(rows):      # ชั้นฟางซ้อน ขอบล่างแต่ละชั้นยกและแหว่ง
        t0, t1 = max(.015, r / rows), (r + 1) / rows
        for i in range(N):
            j = lambda k: .022 * math.sin(k * 2.7 + r * 1.9) if H.hi and r < rows - 1 else 0
            u0, u1 = A[i], A[i + 1] if i + 1 < N + 1 else A[-1]
            a, b = P(i, t0), P(i + 1, t0); c, d = P(i + 1, t1 + j(i + 1), .10 if r < rows - 1 else 0), P(i, t1 + j(i), .10 if r < rows - 1 else 0)
            sh = vm(THATCH, H.rr(.90, 1.10))
            sh = tuple(round(v * 20) / 20 for v in sh)
            H.poly([a, b, c, d], nrm(c), 18, sh, [(u0, t0 * Hs), (u1, t0 * Hs), (u1, t1 * Hs), (u0, t1 * Hs)], 45, .5, group)
            if r < rows - 1:
                e, f = P(i + 1, t1 + j(i + 1), -.01), P(i, t1 + j(i), -.01)
                H.poly([d, c, e, f], vn((c[0] * .5, -.2, c[2])), 18, vm(sh, .66), [(u0, 0), (u1, 0), (u1, .1), (u0, .1)], 30, .5, group)
    lip = [(1.0, 0), (1.015, -.11), (1.008, -.23), (.982, -th), (.94, -th - .05), (.78, -th + .04)]
    for k in range(len(lip) - 1):
        (ta, da), (tb, db) = lip[k], lip[k + 1]
        for i in range(N):
            def Q(i, t, d):
                x, z = at(i, min(t, 1)); q = t if t > 1 else 1; return (x * q, top(x, z) + d, z * q)
            g = .9 - .11 * k if k < 3 else .34
            H.poly([Q(i, ta, da), Q(i + 1, ta, da), Q(i + 1, tb, db), Q(i, tb, db)], vn((E[i][0] * .4, -.3 if k > 2 else .3, E[i][1])) if k < 4 else (0, -1, 0), 18, vm(THATCH, g), [(A[i], Hs + k * .12), (A[i + 1], Hs + k * .12), (A[i + 1], Hs + k * .12 + .12), (A[i], Hs + k * .12 + .12)], 50, .6)
    if H.hi:      # ปลายฟางห้อยที่ชาย
        for i in range(N):
            for f in (.25, .75):
                x0, z0 = at(i, 1); x1, z1 = at(i + 1, 1); x, z = mix(x0, x1, f), mix(z0, z1, f); o = vn((x0 - E[i][2], 0, z0)); y = top(x, z) - th + .02
                a = (mix(x0, x1, f - .2), y, mix(z0, z1, f - .2)); b = (mix(x0, x1, f + .2), y, mix(z0, z1, f + .2))
                H.poly([va(a, o, -.02), va(b, o, -.02), (x * 1.0 + o[0] * .01, y - H.rr(.07, .17), z + o[2] * .01)], o, 18, vm(THATCH, H.rr(.62, .85)), [(0, 0), (.1, 0), (.05, .14)], 30, .4)
    # ครอบสันถักขอบหยัก + ไม้ตรึงไขว้
    RX = L + .45; k = 26 if H.hi else 8; rc = vm(THATCH, .80)
    wv = lambda x: .30 + .06 * math.cos(x * TAU / .46)
    rt = lambda x, z: top(clamp(x, -L - .42, L + .42), z)
    for s in (-1, 1):
        for i in range(k):
            a, b = mix(-RX, RX, i / k), mix(-RX, RX, (i + 1) / k)
            pts = lambda x: [(x, rt(x, 0) + .16, 0), (x, rt(x, s * wv(x) * .6) + .15, s * wv(x) * .6), (x, rt(x, s * wv(x)) + .09, s * wv(x)), (x, rt(x, s * wv(x) * 1.05) + .0, s * wv(x) * 1.05)]
            p, q = pts(a), pts(b)
            for m in range(3): H.poly([p[m], q[m], q[m + 1], p[m + 1]], (0, .5 if m == 2 else 1, s * (1 if m == 2 else .3)), 18, vm(rc, .7 if m == 2 else 1), [(a, m * .2), (b, m * .2), (b, m * .2 + .2), (a, m * .2 + .2)], 50, .5)
        if H.hi:
            n_ = 11
            for i in range(n_):
                x = mix(-RX + .25, RX - .25, i / (n_ - 1))
                for d in (-1, 1): H.sweep([(x - .16 * d, rt(x, s * .06) + .175, s * .05), (x + .16 * d, rt(x, s * .27) + .165, s * .26)], .026, .022, WOOD2, 8, (0, 1, 0), False, 0, back=False)
    for s in (-1, 1):
        x = s * RX; H.lathe((x, rt(x, 0) - .02, 0), [(.20, -.05), (.17, .14), (.09, .30), (.11, .36), (1e-5, .56)], 8 if H.hi else 5, vm(THATCH, .75), 18)
    f = lambda x, z: top(x, z) if tOf(x, z) <= 1.001 else -1e3
    return top, f

def picket(H, P, pts, h=.72, col=(.80, .76, .68)):
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); n = max(1, round(L / (.19 if H.hi else .5))); ang = math.atan2(b[1] - a[1], b[0] - a[0]); F = Fr(a[0], a[1], ang)
        for y in (.20, h - .20): H.box(F, 0, L, y - .03, y + .03, -.012, .018, 0, 8, vm(col, .86), ('y-',) if H.hi else ('y-', 'x-', 'x+'))
        for j in range(n):
            x = (j + .5) * L / n; w = .042 if H.hi else .07; e = h * H.rr(.93, 1.06)
            for s in (-1, 1): H.poly([F(x - w, -.05, s * .02 - .03), F(x + w, -.05, s * .02 - .03), F(x + w, e - .08, s * .02 - .03), F(x, e, s * .02 - .03), F(x - w, e - .08, s * .02 - .03)], vs(F(0, 0, s), F(0, 0, 0)), 8, vm(col, H.rr(.86, 1.05) * (1 if s < 0 else .85)), None, 10, .4)
        P.box((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ang, L / 2, .05, -.2, h)
    for p in pts:
        H.sweep([(p[0], -.1, p[1]), (p[0], h + .10, p[1])], .10, .10, vm(col, .8)); H.ball((p[0], h + .15, p[1]), .062, col, 8, 6 if H.hi else 4)
def bed(H, x0, x1, z0, z1, n, kinds):
    cz = (z0 + z1) / 2
    H.hexa(lambda u, v, w: (mix(x0, x1, u) + (.05 if v else 0) * (1 - 2 * u), -.04 + v * .12, mix(z0, z1, w) + (.05 if v else 0) * (1 - 2 * w)), 0, 9, (.19, .12, .08), ('y-',))
    if H.hi:
        for i in range(int((x1 - x0) / .24)):
            for z in (z0, z1): H.ball((x0 + .12 + i * .24, .02, z), H.rr(.07, .10), vm(STONE, H.rr(.85, 1.2)), 9, 5, .7)
    for i in range(n):
        x = mix(x0, x1, (i + .5) / n); s = min((z1 - z0) * .4, (x1 - x0) / n * .55); H.posy((x, .06, cz), (s, 0, 0), (0, 0, (z1 - z0) * .36), H.rr(.26, .36), kinds[i % len(kinds)], 7 if H.hi else 2, 9 if H.hi else 4)
def logs(H, F, a0, a1, h, out=.5):
    woodpile(H, F, a0, a1, h, out)

def house2(P):
    H = House(P, 23); hi = H.hi; X, Z, r = 2.75, 1.85, .62; ST = (.62, .57, .50)
    dr = dict(x=0, y=.24, w=.98, h=1.98); wA = dict(x=-1.42, y=1.02, w=.74, h=1.0, k=.75); wB = dict(wA, x=1.42); wR = dict(x=0, y=1.02, w=.78, h=1.0, k=.75); b1 = dict(wA, x=-1.25, w=.72); b2 = dict(b1, x=1.25)
    top, f = thatch(H, 'main'); TR = (.40, .245, .15)
    H.warp = lambda p: (p[0], p[1], p[2])
    H.warp = None
    ey = 2.62
    faces = [(Fz(-Z), -(X - r), X - r, [dr, wA, wB], 0), (Fx(X, 1), -(Z - r), Z - r, [wR], 7), (Fz(Z, 0, 1), -(X - r), X - r, [b1, b2], 14), (Fx(-X, -1), -(Z - r), Z - r, [], 21)]
    for F, a0, a1, holes, uo in faces: wall(H, F, a0, a1, .5, ey, holes, 11, WHITE, .18, uo)
    for cx, cz, th in ((X - r, -(Z - r), 0), (X - r, Z - r, math.pi / 2), (-(X - r), Z - r, math.pi), (-(X - r), -(Z - r), -math.pi / 2)):
        C = lambda rr, cx=cx, cz=cz, th=th: (lambda a, y, o: (cx + math.sin(th + a / r) * (rr + o), y, cz - math.cos(th + a / r) * (rr + o)))
        arc = r * math.pi / 2; wall(H, C(r), 0, arc, .5, ey, [], 11, WHITE, xs=[arc * i / (5 if hi else 2) for i in range(6 if hi else 3)])
        # ฐานหินตรงมุม
        wall(H, C(r + .09), 0, arc, -.5, .58, [], 20 if hi else 2, vm(ST, .62) if hi else ST, xs=[arc * i / (5 if hi else 2) for i in range(6 if hi else 3)])
        if hi:
            courses(H, C(r + .09), 0, arc, -.14, .55, [], .035, ST, .33, .46)
            for i in range(3): H.hexa(lambda u, v, w: C(r + .09)(arc * (i + u * .97) / 3, .55 + v * (.11 - .06 * w), mix(-.14, .06, w)), .015, 20, vm(SLAB, H.rr(.82, 1.02)), ('z-', 'y-'))
        P.cyl(cx, cz, r + .08, -.5, 2.7)
    for F, a0, a1, d in ((Fz(-Z - .09), -(X - r), X - r, 0), (Fx(X + .09, 1), -(Z - r), Z - r, None), (Fz(Z + .09, 0, 1), -(X - r), X - r, None), (Fx(-X - .09, -1), -(Z - r), Z - r, None)): plinth(H, F, a0, a1, d, .58, ST, .48)
    for F, hw in ((faces[0][0], X - r), (faces[2][0], X - r)):      # เสาไม้โค้งแบบบ้านเก่า
        for a in (-hw + .03, hw - .03): H.sweep([F(a, .66, .03), F(a + (.04 if a < 0 else -.04), 1.6, .03), F(a, 2.55, .03)], .13, .12, WOOD, 8, vs(F(0, 0, 1), F(0, 0, 0)), False, back=False)
    front, right, back = faces[0][0], faces[1][0], faces[2][0]
    H.sweep([front(a, y, .09) for a, y in hLine(dr, .10, 9 if hi else 3)], .20, .20, TR, 8, (0, 0, -1), back=False)
    door(H, front, dr, (.24, .40, .31)); steps(H, P, [(-.86, .86, .235, -2.56, -1.80, 3), (-.70, .70, .10, -3.02, -2.52, 3)])
    H.box(ID, -.56, .56, -.35, .232, -1.92, -1.62, 0, 20, vm(SLAB, .72), ('y-', 'z+'))
    lantern(H, front, .80, 1.87, .27, .76)
    window(H, front, wA, lat=1, box=1, trim=TR, arch=False); window(H, front, wB, lat=1, box=3, trim=TR, arch=False); window(H, right, wR, lat=1, box=4, trim=TR)
    window(H, back, b1, lat=1, trim=TR); window(H, back, b2, lat=1, trim=TR)
    # หน้าต่างกลมในหลังคา มีคิ้วฟางของตัวเอง
    dx, zw, yc = -1.30, -1.72, 3.62
    F = Fz(zw, dx); ow = dict(x=0, y=yc, r=.30)
    wall(H, F, -.46, .46, 3.05, lambda a: yc + math.sqrt(max(0, .46 ** 2 - a * a)), [ow], 11, WHITE, .12, 3, (-.3, -.15, 0, .15, .3))
    for s in (-1, 1): H.poly([(dx + s * .46, 3.05, zw), (dx + s * .46, 3.05, -.9), (dx + s * .46, yc, -.9), (dx + s * .46, yc, zw)], (s, 0, 0), 11, vm(WHITE, .9))
    window(H, F, ow, trim=TR)
    k = 10 if hi else 5
    for i in range(k):
        a0, a1 = math.pi * (-.08 + 1.16 * i / k), math.pi * (-.08 + 1.16 * (i + 1) / k)
        pr = [(.44, zw + .06), (.60, zw - .22), (.70, zw - .16), (.76, zw + .10), (.66, -1.0), (.50, -.45)]
        Pt = lambda a, q: (dx - math.cos(a) * pr[q][0] * 1.08, yc + math.sin(a) * pr[q][0] + (.22 if q == 4 else .36 if q == 5 else 0), pr[q][1])
        for q in range(5): H.poly([Pt(a0, q), Pt(a1, q), Pt(a1, q + 1), Pt(a0, q + 1)], (-math.cos(a0) * (0 if q < 2 else 1), 1 if q > 1 else .2, -1 if q < 3 else 0) if q else (0, -1, 0), 18, vm(THATCH, (.45, .72, .9, 1.02, .95)[q]), [(a0, q * .2), (a1, q * .2), (a1, q * .2 + .2), (a0, q * .2 + .2)], 55, .5)
    # ปล่องหินเอียง
    H.warp = lambda p: (p[0] + max(0, p[1] - 4.3) * .11, p[1], p[2])
    chimney(H, 1.30, 0, .30, .30, 4.1, 5.92, 'main'); H.warp = None; H.M[-1] = (1.46, 6.6, 0)
    P.box(1.38, 0, 0, .46, .42, 4.0, 6.05)
    # ซุ้มกุหลาบหน้ารั้ว
    zg = -3.0
    for s in (-1, 1):
        for dz in (-.20, .20): H.sweep([(s * 1.12, -.1, zg + dz), (s * 1.12, 2.05, zg + dz)], .08, .08, (.84, .80, .72))
        P.cyl(s * 1.12, zg, .09, -.2, 2.1)
        if hi:
            for y in (.5, .95, 1.4, 1.85): H.sweep([(s * 1.12, y, zg - .2), (s * 1.12, y, zg + .2)], .035, .03, (.84, .80, .72), 8, (s, 0, 0))
    for dz in (-.20, .20): H.sweep([(-math.cos(math.pi * i / 10) * 1.12, 2.02 + math.sin(math.pi * i / 10) * .68, zg + dz) for i in range(11)], .08, .08, (.84, .80, .72))
    for i in range(70 if hi else 16):
        a = math.pi * (i + H.R.random()) / (70 if hi else 16); x, y = -math.cos(a) * 1.13, 2.05 + math.sin(a) * .70
        if i % 3 == 0: x, y = math.copysign(1.13, x or 1), H.rr(.2, 2.0)
        p = (x + H.rr(-.08, .08), y + H.rr(-.06, .07), zg + H.rr(-.26, .26)); ro = H.rr(0, TAU); sz = H.rr(.11, .17)
        H.leaf(p, (math.cos(ro) * sz, math.sin(ro) * sz, 0), (-math.sin(ro) * sz, math.cos(ro) * sz, sz * .5), 3, (0, .4, -1), vm((.22, .42, .16), H.rr(.75, 1.2)), .35)
        if i % 3 != 1: H.bloom(va(p, (0, .02, -.09)), (H.rr(-.4, .4), H.rr(0, .6), -1), H.rr(.055, .08), (.93, .24, .38) if i % 4 else (.98, .72, .80), (.98, .84, .40), 6, .5)
    picket(H, P, [(1.12, zg), (2.96, zg), (2.96, -1.6)]); picket(H, P, [(-1.12, zg), (-2.96, zg), (-2.96, -1.9)])
    bed(H, .98, 2.62, -2.68, -2.16, 4, [1, 2, 3, 0]); bed(H, -2.62, -.98, -2.68, -2.16, 4, [4, 0, 5, 2])
    # เพิงฟืนซ้าย
    for z in (-1.0, 1.0): H.sweep([(-4.55, -.3, z), (-4.55, 1.86, z)], .13, .13, WOOD); P.cyl(-4.55, z, .08, -.3, 1.86)
    H.sweep([(-4.55, 1.88, -1.16), (-4.55, 1.88, 1.16)], .13, .13, WOOD, 8, (1, 0, 0))
    ys = lambda x: mix(1.98, 2.62, (x + 4.85) / 2.1)
    Ps = lambda u, t: (mix(-2.74, -4.85, t), ys(mix(-2.74, -4.85, t)), mix(-1.35, 1.35, u))
    tiles(H, Ps, (.46, .33, .22), 'shed', 6, lambda t: 2.7, out=lambda u, t: (Ps(u, t)[0], 0, Ps(u, t)[2]))
    for z in (-1.35, 1.35): H.sweep([(-2.78, ys(-2.78) - .08, z), (-4.88, ys(-4.88) - .08, z)], .13, .06, WOOD2, 8, (0, 0, 1))
    woodpile(H, Fx(-3.75, -1), -.95, .95, 1.15, .42); P.box(-3.95, 0, 0, .25, .98, -.2, 1.15, True)
    crate(H, P, -3.55, -.55, .46, .42, .25); barrel(H, -3.5, .62, .9); P.cyl(-3.5, .62, .30, -.33, .73, True)
    # รังผึ้งฟาง
    H.lathe((-3.9, .34, -1.55), [(.30, 0), (.32, .10), (.29, .22), (.30, .26), (.24, .38), (.25, .42), (.15, .54), (1e-5, .62)], 10 if hi else 6, (.80, .62, .28), 18, sm=30)
    H.box(ID, -4.25, -3.55, .22, .34, -1.87, -1.23, .02, 8, WOOD2)
    for x in (-4.18, -3.62):
        for z in (-1.8, -1.3): H.sweep([(x, -.05, z), (x, .24, z)], .07, .07, WOOD)
    P.box(-3.9, -1.55, 0, .36, .33, -.1, .92)
    pot(H, .98, -1.98, .62, 0, 2); P.cyl(.98, -1.98, .13, -.05, .5)
    H.ivy(right, [(.95, .1), (.85, .9), (.98, 1.7), (.7, 2.3)], [wR], 26)
    H.flush()
    P.box(0, 0, 0, X, Z - .35, -.5, 2.7); P.box(0, 0, 0, X - .35, Z, -.5, 2.7)
    P.grid(H.shell('main'), .28); P.grid(H.shell('shed'), .3, True)
    return H
