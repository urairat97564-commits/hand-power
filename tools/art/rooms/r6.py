# ห้อง 6: ร้านเบเกอรี่เวทมนตร์ — เตาอิฐ ขนมปัง เค้ก เคาน์เตอร์ ไม้นวดลอย พื้นหมากรุก กระทะทองแดง
from rcot import eyes_rect
from rk import *
W, D, H = 8.5, 7.0, 3.2
def eyes(): return eyes_rect(W, D, H)
BR, BREAD, CRUST, PINK, CREAM = (.70, .34, .22), (.90, .62, .28), (.66, .38, .14), (.95, .58, .66), (.98, .92, .76)

def loaf(R, x, y, z, a, k=1.0, kind=0):
    F = Fr(x, z, a)
    if kind == 0:      # ก้อนยาว
        R.blob(F, (0, y + .065 * k, 0), (.17 * k, .075 * k, .085 * k), BREAD, 0, 14, 7, .85)
        if R.hi:
            for u in (-.07, 0, .07): R.path([F(u * k - .02 * k, y + .135 * k, -.04 * k), F(u * k + .02 * k, y + .14 * k, .04 * k)], .012 * k, CREAM, 0, 4)
    elif kind == 1: R.blob(F, (0, y + .07 * k, 0), (.11 * k, .085 * k, .11 * k), CRUST, 0, 14, 8, .9)
    else:      # ครัวซองต์
        R.path([F(-.1 * k, y + .025 * k, -.03 * k), F(-.05 * k, y + .045 * k, .02 * k), F(0, y + .055 * k, .035 * k), F(.05 * k, y + .045 * k, .02 * k), F(.1 * k, y + .025 * k, -.03 * k)], .04 * k, BREAD, 0, 8)

def cake(R, x, y, z, r, tiers, col, top, candle=False):
    R.turn(x, y, z, [(r * .4, 0), (r * .3, .03), (r * .15, .07), (r * 1.25, .085), (r * 1.25, .1), (1e-4, .1)], (.90, .86, .80), 0, 16); y += .1
    for t in range(tiers):
        q = r * (1 - .28 * t); h = q * .7
        R.turn(x, y, z, [(q, -.004), (q, h * .8), (q * .96, h), (1e-4, h + .005)], col if t % 2 == 0 else vm(col, 1.12), 0, 16, 35)
        R.turn(x, y, z, [(q + .004, h * .72), (q + .018, h * .86), (q * .9, h + .012), (1e-4, h + .018)], top, 0, 16)
        for i in range(10 if R.hi else 0):
            a = i / 10 * TAU
            R.blob(lambda u, v, w: (u, v, w), (x + math.cos(a) * q * .96, y + h * .68 - .012 * (i % 3), z + math.sin(a) * q * .96), (.018, .03, .018), top, 0, 6, 4, 1)
        y += h + .012
    if candle: R.candle(x, y, z, .08, .012, True, False)
    else:
        R.blob(lambda u, v, w: (u, v, w), (x, y + .035, z), (.035, .035, .035), (.85, .10, .14), 0, 10, 6, 1)
        R.path([(x, y + .06, z), (x + .015, y + .1, z), (x + .04, y + .11, z)], .005, (.30, .45, .15), 0, 4)

def oven(R, x, z0):      # เตาอิฐโดมชิดผนังหลัง (z0 = ผิวผนัง)
    F = Fr(x, z0, 0); d = .85; k = 1.15
    Ff = lambda u, y, o: F(u, y, -d - o)
    hole = dict(x=0, y=.95, w=.95, h=.66, k=.8); low = dict(x=0, y=.08, w=1.0, h=.62, k=.45)
    wall(R, Ff, -k, k, 0, 1.78, [low, hole], 20, vm(BR, .55), .45, xs=(-.75, .75), ys=(.8, 1.4))
    if R.hi:
        courses(R, Ff, -k, k, .0, 1.74, [hole, low], .03, BR, .15, .3, pad=.12, gap=.008, bev=.02)
        arch_stones(R, lambda u, y, o: F(u, y, -d - .035 - o), hole, .17, .05)
    else:
        R.sweep([Ff(a, y, .03) for a, y in hLine(hole, .08, 6)], .16, .08, BR, 20, (0, 0, -1), False, back=False)
    for sx in (-1, 1): R.quad([F(sx * k, 0, -d), F(sx * k, 0, 0), F(sx * k, 1.78, 0), F(sx * k, 1.78, -d)], vs(F(sx, 0, 0), F(0, 0, 0)), vm(BR, .9), 2, [(0, 0), (d, 0), (d, 1.78), (0, 1.78)])
    # ในเตา
    for y0, ow, oh, col in ((.95, .475, 1.66, (.30, .12, .07)), (.08, .5, .75, (.12, .08, .06))):
        R.quad([F(-ow, y0, -d + .45), F(ow, y0, -d + .45), F(ow, oh, -d + .45), F(-ow, oh, -d + .45)], (0, 0, -1), col, 20)
        R.quad([F(-ow, y0, -d + .45), F(ow, y0, -d + .45), F(ow, y0, -d), F(-ow, y0, -d)], (0, 1, 0), vm(col, 1.3), 20)
    for i in range(14 if R.hi else 6):
        R.blob(F, (R.rr(-.34, .34), .975, -d + R.rr(.2, .4)), (.055, .03, .045), (1.0, .46, .09), 10, 7, 4, 1)
    loaf(R, *[F(-.16, 0, -d + .12)[0], .955, F(-.16, 0, -d + .12)[2]], .5, .9, 1); loaf(R, F(.19, 0, -d + .1)[0], .955, F(.19, 0, -d + .1)[2], 1.3, .85, 0)
    for i in range(6):      # ฟืนใต้เตา
        p, q = F(-.36 + i * .145, .15 + .02 * (i % 2), -d + .05), F(-.34 + i * .14, .16, -d + .4); R.rod(p, q, .065, vm((.40, .23, .12), .85 + .1 * (i % 3)), 8, 8)
    # หิ้งหินกับโดม ปล่อง
    R.b(F, -k - .09, k + .09, 1.78, 1.9, -d - .12, .02, (.66, .60, .54), 20, .03)
    R.b(F, -.56, .56, .86, .955, -d - .16, -d + .02, (.66, .60, .54), 20, .025)
    R.surf(lambda u, v: F(math.cos(math.pi * (1 - u)) * (k - .1) * math.cos(v * 1.15), 1.89 + math.sin(math.pi * u) * .5 * math.cos(v * 1.15) + .12 * math.sin(v * 1.15), -d + .06 + math.sin(v * 1.15) * d * .9), 16 if R.hi else 8, 6 if R.hi else 3, vm(BR, .95), 2, lambda c: (c[0] - x, c[1] - 1.6, c[2] - (z0 - .3)), uv=lambda u, v: (u * 3.4, v * 1.2))
    R.quad([F(math.cos(math.pi * (1 - i / 12)) * (k - .1), 1.89 + math.sin(math.pi * i / 12) * .5, -d + .06) for i in range(13)], (0, 0, -1), vm(BR, .85), 2)
    R.b(F, -.3, .3, 2.05, H + .01, -.55, .02, vm(BR, .9), 2, .02)
    R.b(F, -.36, .36, H - .16, H + .01, -.61, .02, (.62, .56, .5), 20, .02)
    R.flame(*F(-.12, 1.0, -d + .34), .32); R.flame(*F(.2, 1.0, -d + .36), .24)
    X, _, Z = F(0, 0, -d - .3); R.light(X, 1.3, Z, (1.55, .72, .26), 2.3, 1, 1.2)
    R.solid(x, z0 - d / 2, 0, k + .08, d / 2 + .08, 0, 1.9); R.solid(x, z0 - .3, 0, k - .1, .3, 1.9, H)
    R.fx.append(['smoke', x, 1.7, z0 - d - .1, .2])

def pan(R, F, u, y, r, col=(.86, .46, .24)):      # กระทะทองแดงแขวน (ผนังที่ o = 0)
    n = 14 if R.hi else 8
    ring = lambda q, o: [F(u + math.cos(i / n * TAU) * q, y + math.sin(i / n * TAU) * q, o) for i in range(n)]
    A, B_ = ring(r, .13), ring(r * .8, .07)
    for i in range(n):
        j = (i + 1) % n; a = (i + .5) / n * TAU
        R.quad([A[i], A[j], B_[j], B_[i]], vs(F(math.cos(a), math.sin(a), 0), F(0, 0, 0)), col, 13)
    R.quad(B_, vs(F(0, 0, 1), F(0, 0, 0)), vm(col, .9), 13)
    R.sweep([F(u + math.cos(i / n * TAU) * r, y + math.sin(i / n * TAU) * r, .135) for i in range(n + 1)], .02, .02, vm(col, 1.2), 13, vs(F(0, 0, 1), F(0, 0, 0)), False, 0)
    R.path([F(u, y + r * .9, .11), F(u, y + r + .12, .09), F(u, y + r + .24, .07)], .018, IRON2, 13, 6)
    R.rod(F(u, y + r + .22, -.0), F(u, y + r + .22, .09), .01, IRON2, 13, 5)

def whisk(R, x, y, z):
    R.rod((x, y + .14, z), (x, y + .42, z), .026, (.62, .16, .16), 8, 8)
    R.turn(x, y, z, [(.02, .1), (.035, .14), (.02, .16)], BRASS, 13, 9)
    for i in range(6 if R.hi else 4):
        a = i / (6 if R.hi else 4) * math.pi
        R.path([(x + math.cos(a) * .022, y + .13, z + math.sin(a) * .022), (x + math.cos(a) * .085, y + .02, z + math.sin(a) * .085), (x + math.cos(a) * .065, y - .09, z + math.sin(a) * .065), (x, y - .13, z), (x - math.cos(a) * .065, y - .09, z - math.sin(a) * .065), (x - math.cos(a) * .085, y + .02, z - math.sin(a) * .085), (x - math.cos(a) * .022, y + .13, z - math.sin(a) * .022)], .006, (.84, .82, .86), 13, 4)

def rollpin(R, x, y, z):
    R.rod((x - .2, y, z), (x + .2, y, z), .055, (.80, .58, .32), 8, 12)
    for sx in (-1, 1):
        R.rod((x + sx * .2, y, z), (x + sx * .3, y, z), .022, (.62, .40, .20), 8, 8); R.blob(lambda a, b, c: (a, b, c), (x + sx * .31, y, z), (.032, .032, .032), (.62, .40, .20), 8, 8, 5, 1)

def build(R):
    R.amb = [.66, .57, .50]; R.snd = 'fire'
    holes = dict(F=[dict(x=-2.6, y=1.0, w=1.5, h=1.35, k=.35), dict(x=2.6, y=1.0, w=1.5, h=1.35, k=.35)], R=[dict(x=1.6, y=1.5, w=.8, h=1.0, k=.6)], L=[dict(x=-1.8, y=1.5, w=.8, h=1.0, k=.6)])
    wallc = (.96, .80, .70)
    FF = R.rect_shell(W, D, H, wallc, 11, holes, doorcol=(.62, .20, .24))
    for side in ('F', 'R', 'L'):
        for h in holes[side]: R.window(FF[side], h, .24, (.46, .24, .16), curtain=(.90, .46, .52), pots=side == 'F')
    R.floor_tiles(-W / 2, W / 2, -D / 2, D / 2, .5, (.92, .84, .68), (.50, .22, .18))
    R.plane(-W / 2, W / 2, -D / 2, D / 2, H + .012, (.95, .86, .70), 11)
    R.beams(W, D, H, 5, (.34, .18, .10), 'z')
    # บัวกับผนังล่างกระเบื้องไม้
    for side, F in FF.items():
        span = W / 2 if side in 'BF' else D / 2
        for a, b in cut(-span, span, [(-.72, .72)] if side == 'F' else [(.0, 2.4)] if side == 'B' else []):
            n = max(1, round((b - a) / (.22 if R.hi else .9)))
            for i in range(n):
                p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                R.b(F, p + .006, q - .006, 0, .82, -.01, .03, vm((.56, .34, .20), .88 + .24 * ((i * 3) % 4) / 3), 8, .008, ('z-', 'y-'))
            R.b(F, a, b, .82, .89, -.01, .06, (.40, .22, .12), 8, .016, ('z-',))
    oven(R, 1.2, D / 2)
    # พลั่วเตา
    F = FF['B']; R.rod(F(2.62, .06, .28), F(2.72, 1.85, .06), .022, HONEY, 8, 8); R.b(lambda u, v, w: F(2.62 + u, v, .28 - v * .1 + w), -.15, .15, .03, .42, -.012, .014, (.66, .46, .24), 8, .008)
    # ชั้นขนมปังหลังซ้าย
    for y in (.45, .95, 1.45, 1.95):
        R.shelf(inw(FF['B']), -3.95, -1.45, y, .38, (.46, .26, .14), brackets=False)
        x = -3.78; i = int(y * 7)
        while x < -1.55:
            k = i % 3; loaf(R, x, y - .004, D / 2 - .2, R.rr(-.4, .4) + (math.pi / 2 if k == 0 else 0), R.rr(.85, 1.1), k); x += .26 + .03 * (i % 2); i += 1
    for u in (-3.98, -2.7, -1.42): R.b(FF['B'], u - .04, u + .04, 0, 2.0, -.01, .4, (.38, .20, .11), 8, .015, ('z-', 'y-'))
    R.solid(-2.7, D / 2 - .2, 0, 1.32, .2, 0, 2.0)
    R.basket(3.0, 0, D / 2 - .45, .3, .42)
    for i in range(6): p = (3.0 + math.cos(i * 2.4) * .13, D / 2 - .45 + math.sin(i * 2.4) * .13); R.path([(p[0], .2, p[1]), (p[0] + math.cos(i * 2.4) * .1, .82, p[1] + math.sin(i * 2.4) * .1)], .042, BREAD, 0, 8)
    R.cyl(3.0, D / 2 - .45, .32, 0, .6)
    # เคาน์เตอร์ซ้าย
    cx = -2.75; F = Fr(cx, -.1, math.pi / 2)      # หน้าเคาน์เตอร์หันเข้ากลางห้อง (+x)
    F = Fr(cx, -.1, -math.pi / 2 + math.pi)
    G = lambda u, v, d: (cx + d, v, -.1 + u)      # u ตามยาว (z) · d ออกหน้า (+x)
    n = 8 if R.hi else 3
    for i in range(n): R.b(G, -1.4 + 2.8 * i / n + .008, -1.4 + 2.8 * (i + 1) / n - .008, .08, .86, -.02, .3, vm((.62, .30, .24), .9 + .2 * (i % 2)), 8, .012)
    R.b(G, -1.38, 1.38, .0, .09, -.28, .26, (.32, .18, .11), 8, .012, ('y-',))
    R.b(G, -1.4, 1.4, .08, .86, -.3, -.02, (.55, .30, .20), 8, .012)
    R.b(G, -1.52, 1.52, .86, .93, -.4, .42, (.90, .80, .64), 20, .025)
    for u in (-.93, 0, .93):
        R.sweep([G(u + math.cos(i / 12 * TAU) * .16, .47 + math.sin(i / 12 * TAU) * .16, .315) for i in range(13)], .03, .025, BRASS, 13, (1, 0, 0), False, 0)
        R.blob(G, (u, .47, .31), (.07, .07, .02), CREAM, 0, 10, 5, 1)
    R.solid(cx + .01, -.1, 0, .42, 1.52, 0, .93)
    cake(R, cx + .02, .93, -1.15, .17, 3, CREAM, PINK); cake(R, cx - .05, .93, -.55, .15, 1, (.45, .24, .14), (.30, .14, .08)); cake(R, cx + .05, .93, .05, .14, 2, PINK, CREAM, True)
    R.turn(cx, .93, .65, [(.22, 0), (.25, .03), (.2, .035)], (.80, .62, .36), 8, 16)
    for i in range(6): a = i / 6 * TAU; loaf(R, cx + math.cos(a) * .12, .945, .65 + math.sin(a) * .12, a, .62, 2)
    for i, z in enumerate((1.0, 1.18)): R.jar(cx + .05 - .1 * i, .93, z, .08, .24, [(.95, .70, .25), (.80, .25, .30)][i])
    for z in (-1.1, -.4, .3): R.stool(cx + .85, z, .5, (.40, .22, .12), (.85, .35, .40))
    # ชั้นขวดหลังเคาน์เตอร์ (ผนังซ้าย)
    for y in (1.35, 1.8):
        R.shelf(inw(FF['L']), -.6, 1.55, y, .24, (.46, .26, .14)); R.wares(lambda u, v, w: FF['L'](u, v, -w), -.55, 1.5, y, 'jar' if y < 1.5 else 'mix', -.12)
    # กระทะทองแดงผนังขวา
    Fr_ = FF['R']
    R.rod(Fr_(-1.9, 2.42, .09), Fr_(.6, 2.42, .09), .022, IRON2, 13, 8)
    for u, r in ((-1.6, .24), (-1.0, .2), (-.45, .16), (.1, .26)):
        pan(R, Fr_, u, 2.05 - r * .5, r)
    # โต๊ะนวดแป้งขวาหน้า
    R.table(2.85, -1.0, 1.7, .85, .82, math.pi / 2, (.66, .44, .24))
    R.blob(lambda a, b, c: (a, b, c), (2.85, .875, -1.2), (.17, .07, .15), (.96, .88, .68), 0, 14, 7, .9)
    R.disc(2.85, .825, -.75, .24, (.92, .90, .84), 0, 18)
    R.turn(3.0, .82, -.45, [(.09, 0), (.15, .09), (.165, .14), (.145, .14), (.1, .05), (1e-4, .04)], (.36, .52, .66), 0, 16)
    for i in range(3): R.blob(lambda a, b, c: (a, b, c), (2.6 + .07 * i, .857, -1.62 + .02 * (i % 2)), (.035, .044, .035), (.96, .84, .62), 0, 9, 6, 1)
    cake(R, 2.9, .82, -1.68, .1, 1, PINK, CREAM)
    # กระสอบแป้ง
    R.sackr(3.7, -2.95, 1.1, col=(.92, .86, .70)); R.sackr(3.15, -3.05, .9, col=(.86, .76, .56)); R.sackr(3.72, -2.35, .85, col=(.92, .86, .70))
    R.sackr(3.6, 2.2, 1.0, col=(.86, .76, .56)); R.barrelr(3.72, 1.45, .85)
    # โต๊ะชาเล็กหน้าซ้าย
    R.round_table(-3.2, -2.5, .46, .72, (.46, .26, .14), (.95, .72, .72))
    cake(R, -3.2, .74, -2.5, .11, 2, (.60, .80, .66), CREAM)
    for dx, dz in ((-.25, .14), (.22, -.2)): R.turn(-3.2 + dx, .758, -2.5 + dz, [(.03, 0), (.05, .07), (.042, .072), (.032, .03)], (.92, .92, .96), 0, 10)
    R.chair(-2.42, -2.55, math.pi / 2, (.46, .26, .14), (.80, .30, .36))
    # ธงราวผ้า
    for z in (-2.05, -.65):
        pts = [(-W / 2 + W * i / 16, H - .28 - .22 * math.sin(math.pi * i / 16), z) for i in range(17)]
        R.path(pts, .008, (.70, .55, .34), 0, 4)
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            R.quad([p, q, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - .19, z)], (0, 0, -1), [PINK, (.98, .78, .34), (.50, .76, .70), (.72, .56, .86)][i % 4], 30)
    R.ring_rug(0, -2.75, .55, [(.62, .2, .24), (.96, .80, .72), (.50, .70, .64), (.96, .80, .72)], .02, 24, 1.3, .75)
    # ตะเกียง
    for x in (-1.3, 1.3):
        R.lantern_hang(x, 2.5, -.2, H + .02, FLAME); R.light(x, 2.45, -.2, (1.0, .72, .44), 2.0, 0, .8)
    R.light(-2.6, 1.7, -.1, (.95, .66, .42), 1.5, 0, .6)
    for i, (x, y, z) in enumerate(((-1.25, 1.75, 1.3), (-.35, 2.05, 1.8), (.55, 1.65, .9))):
        fn = [lambda Q, x=x, y=y, z=z: whisk(Q, x, y, z), lambda Q, x=x, y=y, z=z: rollpin(Q, x, y, z), lambda Q, x=x, y=y, z=z: (loaf(Q, x, y - .07, z, .3, 1.0, 2), loaf(Q, x + .24, y + .08, z + .1, 1.9, .8, 2))][i]
        R.spin.append(dict(fn=fn, c=[x, y, z], ax=[0, 1, 0], w=[1.6, -.7, .9][i], bob=.09, ph=i * 2.1))
        R.fx.append(['sparkle', x, y, z, .25])
