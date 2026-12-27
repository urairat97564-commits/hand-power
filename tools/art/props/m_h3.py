# แบบ 3: โรงตีเหล็ก บ้านหินจั่วสูงชัน + โรงเปิดซ้าย เตาถ่านแดง ปล่องหินรัดเหล็กสูงใหญ่ ทั่ง หินลับ สูบลม เกือกม้า
from m_lib import *

SHINGLE, ST, FST = (.30, .22, .17), (.55, .52, .51), (.53, .42, .37)

def anvil(H, P, x, z, a):
    F = Fr(x, z, a); M = (.24, .25, .29)
    H.lathe((x, 0, z), [(.27, -.05), (.25, .10), (.235, .46), (.225, .48), (1e-5, .48)], 12 if H.hi else 7, WOOD2, 8, sm=35)
    if H.hi:
        for y in (.10, .38): H.lathe((x, y, z), [(.247, -.025), (.262, 0), (.243, .025)], 12, IRON, 13)
    H.box(F, -.18, .18, .48, .55, -.13, .13, .02, 13, M); H.box(F, -.10, .10, .55, .68, -.07, .07, .03, 13, vm(M, .9), ('y-', 'y+')); H.box(F, -.25, .19, .68, .81, -.085, .085, .018, 13, vm(M, 1.3))
    H.tube([F(.19 + .28 * i / 5, .750 + .032 * i / 5, 0) for i in range(6)], lambda t: .062 * (1 - .92 * t * t), 7 if H.hi else 4, vm(M, 1.25), 13, True)
    if H.hi:
        H.sweep([F(-.10, .83, -.04), F(.24, .91, .12)], .03, .03, WOOD2); H.box(F, -.17, -.05, .81, .89, -.08, -.01, .01, 13, (.36, .36, .39))
    P.cyl(x, z, .26, -.2, .82)

def horseshoe(G, n, H):
    def ring(cx, cy, r, w, c):
        k = 8
        for i in range(k):
            a, b = -.9 + (math.pi + 1.8) * i / k, -.9 + (math.pi + 1.8) * (i + 1) / k
            H.poly([G(cx + math.cos(t) * q, cy + math.sin(t) * q, .006) for t, q in ((a, r), (b, r), (b, r + w), (a, r + w))], n, 13, c, None, 10, 0)
    ring(0, 0, .09, .06, (.78, .80, .86))

def house3(P):
    H = House(P, 31); hi = H.hi; x0, x1 = -1.35, 2.65
    W_ = (.86, .79, .66)
    dr = dict(x=0, y=.24, w=1.02, h=2.04); wA = dict(x=1.74, y=1.10, w=.84, h=1.02, k=.45); wR = dict(x=0, y=1.10, w=.80, h=1.02, k=.45); gw = dict(x=0, y=3.42, w=.58, h=.84); b1 = dict(x=-1.5, y=1.10, w=.80, h=1.02, k=.45); b2 = dict(b1, x=.3)
    R = Roof(x0, x1, -1.9, 1.9, 2.82, 2.66, .46, sg=.20, fl=.22, wob=.05)
    ux = lambda x: R.RY(x, 1.9 / R.hw) - .12; uz = lambda a: R.RY(x1, min(1, abs(a) / R.hw)) - .12
    front, back, right, left = Fz(-1.9), Fz(1.9, 0, 1), Fx(x1, 1), Fx(x0, -1)
    mm = 20 if hi else 2; mort = vm(ST, .6) if hi else ST
    for F, a0, a1, holes, top in ((front, x0, x1, [dr, wA], lambda a: min(2.84, ux(a))), (back, -x1, -x0, [b1, b2], lambda a: min(2.84, ux(-a))), (right, -1.9, 1.9, [wR], 2.84), (left, -1.9, 1.9, [], 2.84)):
        wall(H, F, a0, a1, .42, top, holes, mm, mort)
        if hi: courses(H, F, a0 + (.3 if F is not left else .02), a1 - (.3 if F is not left else .02), .52, 2.80, holes, .04, ST, .33, .58)
    for F, a0, a1, d in ((Fz(-2.0), x0 - .1, x1 + .1, 0), (Fz(2.0, 0, 1), -x1 - .1, -x0 + .1, None), (Fx(x1 + .1, 1), -2.0, 2.0, None)): plinth(H, F, a0, a1, d, .52)
    for F, a0, a1, top in ((front, x0 - .06, x1 + .06, ux), (back, -x1 - .06, -x0 + .06, lambda a: ux(-a))):      # ปูนคาดใต้ชายคา ปิดช่องถึงหลังคา
        wall(H, F, a0, a1, 2.84, lambda a: max(2.84, top(a)), [], 11, W_, .1, 4, [a0 + (a1 - a0) * i / 8 for i in range(1, 8)])
        H.sweep([F(a0 - .04, 2.88, .04), F((a0 + a1) / 2, 2.87, .04), F(a1 + .04, 2.88, .04)], .18, .14, WOOD, 8, vs(F(0, 0, 1), F(0, 0, 0)))
        for i in range(1, 6): H.sweep([F(a0 + (a1 - a0) * i / 6, 2.9, .03), F(a0 + (a1 - a0) * i / 6, max(2.95, top(a0 + (a1 - a0) * i / 6)) + .02, .03)], .11, .08, WOOD, 8, vs(F(0, 0, 1), F(0, 0, 0)), False, back=False)
    plinth(H, Fx(x0 - .1, -1), -2.0, 2.0, None, .52)
    for x in (x0, x1):
        for z in (-1.9, 1.9): quoins(H, x, z, math.copysign(1, x - .5), math.copysign(1, z), .5, 2.78, 6)
    # หน้าจั่วปูนโครงไม้
    Gr, Gl = Fx(x1 + .06, 1), Fx(x0 - .06, -1)
    for xa, xb in ((x0 - .06, x0), (x1, x1 + .06)): H.poly([(xa, 2.84, -1.9), (xb, 2.84, -1.9), (xb, 2.84, 1.9), (xa, 2.84, 1.9)], (0, -1, 0), 8, WOOD2)
    wall(H, Gr, -1.9, 1.9, 2.84, uz, [gw], 11, W_, .16, 3, (0,))
    wall(H, Gl, -1.9, 1.9, 2.84, lambda a: R.RY(x0, min(1, abs(a) / R.hw)) - .12, [], 11, W_, .16, 9, (0,))
    for F, holes in ((Gr, [gw]), (Gl, [])):
        timbers(H, F, holes, [('r', 2.92, -1.90, 1.90, .22), ('p', 0, 2.95, 5.30, .13), ('r', 4.42, -.72, .72, .13), ('b', -1.55, 3.0, -.44, 4.30, .12, .14), ('b', 1.55, 3.0, .44, 4.30, .12, -.14)])
    window(H, Gr, gw)
    roof(H, R, SHINGLE, 'main', fin=2, gut=(), moss=1)
    for x, s in ((R.X0, -1), (R.X1, 1)):      # ไม้ไขว้หัวจั่ว
        y = R.RY(x, 0) + .02
        for d in (-1, 1): H.sweep([(x + s * .07, y - .30, d * .26), (x + s * .07, y + .06, -d * .02), (x + s * .07, y + .46, -d * .34)], lambda t: .11 - .06 * t, .07, WOOD2, 8, (1, 0, 0))
    arch_stones(H, front, dr, .22, .18); door(H, front, dr, (.36, .21, .12), wreath=False)
    steps(H, P, [(-.80, .80, .235, -2.58, -1.80, 3), (-1.02, 1.02, .115, -3.02, -2.53, 4)])
    H.box(ID, -.58, .58, -.35, .232, -1.92, -1.66, 0, 20, vm(SLAB, .72), ('y-', 'z+'))
    lantern(H, front, .98, 1.92, .27, .8)
    window(H, front, wA, lat=1, trim=SLAB, tm=20, box=4, arch=False); window(H, right, wR, lat=1, trim=SLAB, tm=20, arch=False)
    window(H, back, b1, lat=1, trim=SLAB, tm=20, arch=False); window(H, back, b2, lat=1, trim=SLAB, tm=20, arch=False)
    # ---------- โรงเปิด ----------
    Q = Roof(-4.50, x0 - .20, -1.55, 1.75, 2.22, 1.30, .30, sg=.08, fl=.20, wob=.04)
    roof(H, Q, SHINGLE, 'shed', fin=2, under=True, moss=1, barge=True)
    zm = Q.zm
    for z in (-1.45, 1.65):
        for x in ((-4.42, -2.95) if z < 0 else (-4.42,)):
            H.sweep([(x, .02, z), (x, 1.2, z), (x, 2.30, z)], .21, .21, WOOD, 8, (0, 0, 1)); H.box(ID, x - .18, x + .18, -.2, .13, z - .18, z + .18, .035, 20, SLAB); P.cyl(x, z, .13, -.3, 2.3)
            for e in (-1, 1):
                if x + e > -4.9: H.sweep([(x, 1.70, z), (x + e * .40, 2.02, z), (x + e * .52, 2.28, z)], .11, .11, WOOD, 8, (0, 0, 1))
        H.sweep([(-4.66, 2.34, z), (-3.0, 2.34, z), (x0, 2.34, z)], .20, .18, WOOD, 8, (0, 0, 1))
    H.sweep([(-4.42, 2.34, -1.55), (-4.42, 2.34, 1.75)], .18, .18, WOOD, 8, (1, 0, 0)); H.sweep([(-4.42, 2.38, zm), (-4.42, 3.45, zm)], .13, .13, WOOD, 8, (1, 0, 0))
    for s in (-1, 1): H.sweep([(-4.42, 2.42, zm + s * 1.1), (-4.42, 3.05, zm + s * .06)], .10, .10, WOOD, 8, (1, 0, 0))
    # พื้นหิน กำแพงหลัง
    n = (5, 5) if hi else (1, 1)
    for i in range(n[0]):
        for j in range(n[1]):
            a, b = mix(-4.62, x0, (i + (j & 1) * .3 * (i > 0)) / n[0]), mix(-4.62, x0, min(1, (i + 1 + (j & 1) * .3 * (i < n[0] - 1)) / n[0])); c, d = mix(-1.6, 1.8, j / n[1]), mix(-1.6, 1.8, (j + 1) / n[1])
            H.box(ID, a + .008, b - .008, -.3, .055 + H.rr(-.006, .004), c + .008, d - .008, .012, 20, vm(ST, H.rr(.72, 1.0)), ('y-',))
    P.box(-2.985, .10, 0, 1.635, 1.70, -.3, .055, True)
    Bf = Fz(1.66)
    wall(H, Bf, -4.545, x0, 0, 2.30, [], mm, mort); wall(H, Fz(1.9, 0, 1), -x0, 4.545, -.3, 2.30, [], mm, mort); wall(H, Fx(-4.545, -1), -1.90, -1.66, -.3, 2.30, [], mm, mort)
    H.box(ID, -4.55, x0, 2.26, 2.34, 1.64, 1.92, .02, 20, SLAB)
    if hi: courses(H, Bf, -4.5, -1.42, .06, 2.24, [], .035, ST, .34, .56); courses(H, Fz(1.9, 0, 1), 1.42, 4.5, -.1, 2.24, [], .035, ST, .40, .72)
    P.box(-2.945, 1.78, 0, 1.60, .12, -.3, 2.34)
    # เตา
    fx, fz = -3.55, .98; C = (.52, .40, .35)
    H.box(ID, fx - .70, fx + .70, .02, .80, fz - .52, fz + .52, 0, mm, vm(C, .65))
    if hi:
        courses(H, Fz(fz - .52, fx), -.72, .72, .06, .80, [], .04, C, .25, .40); courses(H, Fx(fx - .70, -1), -fz - .52, -fz + .52, .06, .80, [], .035, C, .25, .40); courses(H, Fx(fx + .70, 1), fz - .52, fz + .52, .06, .80, [], .035, C, .25, .40)
    for a, b, c, d in ((-.78, .78, -.62, -.42), (-.78, -.58, -.42, .56), (.58, .78, -.42, .56)): H.box(ID, fx + a, fx + b, .79, .93, fz + c, fz + d, .03, 20, SLAB)
    P.box(fx, fz - .02, 0, .80, .62, 0, .93)
    for i in range(46 if hi else 8):      # ถ่านแดง
        a, b = fx + H.rr(-.52, .52), fz + H.rr(-.38, .42); e = 1 - math.hypot((a - fx) / .62, (b - fz) / .5); hot = H.R.random() < .35 + .5 * e
        H.ball((a, .82 + .13 * max(0, e) + H.rr(0, .04), b), H.rr(.05, .09) * (1 if hi else 1.6), (1.45, [.3, .45, .6][H.R.randrange(3)], .07) if hot else (.10, .08, .08), 10 if hot else 0, 5 if hi else 4, .8)
    H.poly([(fx - .58, .825, fz - .42), (fx + .58, .825, fz - .42), (fx + .58, .825, fz + .48), (fx - .58, .825, fz + .48)], (0, 1, 0), 10, (1.0, .22, .04), None, 10, 0)
    H.W.append((fx, 1.05, fz)); H.L.append((fx, .95, fz - .1, 0, 0))
    k = lambda v: v * v * (3 - 2 * v)
    def hood_(u, v, w, v0, v1):
        t = mix(v0, v1, v); q = k(t); return (fx + (u - .5) * mix(1.55, .84, q), 1.66 + t * 1.3, fz + (w - .5) * mix(1.12, .80, q) + .04)
    for i in range(4 if hi else 1):
        n_ = 4 if hi else 1; H.hexa(lambda u, v, w, i=i: hood_(u, v, w, i / n_ + .004, (i + 1) / n_ - .004), .03, 20, vm(FST, 1.0 + .12 * (i & 1)))
    H.box(ID, fx - .82, fx + .82, 1.54, 1.70, fz - .58, fz + .64, .03, 13, vm(IRON, 2.0))
    for s in (-1, 1): H.box(ID, fx + s * .66 - .09, fx + s * .66 + .09, .9, 1.56, fz + .30, fz + .56, .02, 20, C)
    P.box(fx, fz + .02, 0, .80, .60, 1.54, 2.4)
    # ปล่องสูง รัดเหล็ก
    chimney(H, fx, fz + .04, .42, .40, 2.9, 5.86, 'shed'); H.M[-1] = (fx, 6.55, fz + .04)
    for y in (3.9, 4.9):
        H.box(ID, fx - .46, fx + .46, y, y + .09, fz - .40, fz + .48, 0, 13, vm(IRON, 1.6))
    P.box(fx, fz + .04, 0, .46, .44, 2.0, 6.05)
    # สูบลมข้างเตา
    bx, bz = fx + 1.12, fz + .12
    for y, c, m in ((.62, WOOD2, 8), (.90, WOOD2, 8)):
        H.hexa(lambda u, v, w: (bx - .36 + .72 * u, y + v * .05 + (.08 * u if y > .8 else 0), bz + (w - .5) * (.20 + .34 * math.sin(math.pi * (.2 + .75 * u)))), .012, m, c)
    for i in range(3): H.box(ID, bx - .30 + .03 * i, bx + .30, .67 + .075 * i, .75 + .075 * i, bz - .20 + .02 * (i & 1), bz + .20 - .02 * (i & 1), .035, 0, (.30, .17, .10))
    H.sweep([(bx + .34, .95, bz), (bx + .52, 1.06, bz)], .05, .05, WOOD); H.tube([(bx - .36, .66, bz), (fx + .72, .70, bz)], .035, 5, IRON)
    for s in (-.2, .2): H.sweep([(bx + s, 0, bz), (bx + s, .63, bz)], .09, .09, WOOD)
    P.box(bx, bz, 0, .42, .28, -.1, 1.0)
    anvil(H, P, -2.35, -.42, .5); barrel(H, -1.80, 1.12, .95); P.cyl(-1.80, 1.12, .32, -.3, .77, True)
    # เครื่องมือบนผนังหลัง
    zt = 1.58
    H.sweep([(-2.85, 1.90, zt), (-1.55, 1.90, zt)], .09, .04, WOOD2)
    for i in range(5):
        x = -2.76 + i * .27; l = .40 + .08 * (i % 3); H.sweep([(x, 1.90, zt - .05), (x, 1.90 - l, zt - .05)], .028, .024, OAK, 8, (0, 0, 1), False, 0)
        if i % 2: H.box(ID, x - .08, x + .08, 1.82 - l, 1.91 - l, zt - .09, zt - .02, .012, 13, (.36, .36, .39))
        else:
            for s in (-1, 1): H.sweep([(x, 1.90 - l, zt - .05), (x + s * .06, 1.74 - l, zt - .05)], .022, .022, (.36, .36, .39), 13, (0, 0, 1), False, 0)
    if hi:
        for i in range(3):
            cx = -2.62 + i * .40; H.tube([(cx + math.cos(a) * .085, 2.14 + math.sin(a) * .095, zt - .02) for a in [-.72 + j / 9 * (math.pi + 1.44) for j in range(10)]], .016, 4, (.45, .45, .48))
    # หินลับมีด
    gx, gz = -2.35, -2.35
    for s in (-1, 1):
        for e in (-1, 1): H.sweep([(gx + e * .32, -.05, gz + s * .17), (gx + e * .05, .60, gz + s * .14)], .075, .075, WOOD2)
    seg = 14 if hi else 8
    for i in range(seg):
        a, b = i / seg * TAU, (i + 1) / seg * TAU; p = lambda t, z, r=.31: (gx + math.cos(t) * r, .66 + math.sin(t) * r, gz + z)
        H.poly([p(a, -.06), p(b, -.06), p(b, .06), p(a, .06)], (math.cos((a + b) / 2), math.sin((a + b) / 2), 0), 9, (.64, .60, .55))
        for s in (-1, 1): H.poly([(gx, .66, gz + s * .065), p(a, s * .06), p(b, s * .06)], (0, 0, s), 9, (.58, .55, .51))
    H.tube([(gx, .66, gz - .24), (gx, .66, gz + .24), (gx + .12, .78, gz + .24), (gx + .12, .78, gz + .38)], .022, 5, IRON)
    P.box(gx, gz, 0, .34, .23, -.1, .98)
    # รางน้ำชุบเหล็ก
    bx, bz = -3.72, -1.98
    for s in (-1, 1):
        H.box(ID, bx - .50, bx + .50, .02, .50, bz + s * .22 - .03, bz + s * .22 + .03, .012, 8, vm(OAK, .8)); H.box(ID, bx + s * .47 - .03, bx + s * .47 + .03, .02, .48, bz - .19, bz + .19, .012, 8, vm(OAK, .72))
    H.poly([(bx - .45, .42, bz - .19), (bx + .45, .42, bz - .19), (bx + .45, .42, bz + .19), (bx - .45, .42, bz + .19)], (0, 1, 0), 0, (.10, .18, .24), None, 10, 0)
    for y in (.12, .38): H.box(ID, bx - .53, bx + .53, y - .02, y + .02, bz - .27, bz + .27, 0, 13, IRON, ('y-',))
    P.box(bx, bz, 0, .53, .27, -.1, .50, True)
    # ดาบพิงผนัง
    if hi:
        for i in range(3):
            z = -1.34 + i * .28; a = .16 + i * .04; G = lambda y, p=0, z=z, a=a: (x0 - .13 - (1.0 - y) * a, .055 + y, z - p)
            H.sweep([G(0), G(.45), G(.78)], lambda t: .03 + .03 * t, .016, (.66, .68, .74), 13, (1, 0, 0)); H.sweep([G(.80, -.11), G(.80, .11)], .035, .035, GOLD, 13, (1, 0, 0)); H.sweep([G(.80), G(.98)], .032, .032, (.38, .17, .10), 8, (1, 0, 0)); H.ball(G(1.01), .03, GOLD, 13, 5)
    P.box(-1.55, -1.06, 0, .14, .40, 0, 1.0, True)
    signboard(H, -.95, 2.50, front, .55, .66, .56, (.20, .16, .15), icon=lambda G, n: horseshoe(G, n, H))
    crate(H, P, 2.05, -2.42, .62, .56, .2); pot(H, 1.24, -2.40, .85, 2); P.cyl(1.24, -2.40, .17, -.05, .45)
    woodpile(H, Fz(1.9, 0, 1), -2.5, -.9, 1.0, .42); P.box(1.7, 2.14, 0, .82, .22, -.2, 1.0, True)
    H.ivy(right, [(1.6, .1), (1.45, 1.0), (1.65, 1.9), (1.4, 2.7), (1.05, 3.2)], [wR, gw], 34)
    H.flush()
    P.box((x0 + x1) / 2, 0, 0, (x1 - x0) / 2 + .05, 1.95, -.5, 2.86)
    P.grid(H.shell('main'), .3); P.grid(H.shell('shed'), .3, True)
    return H
