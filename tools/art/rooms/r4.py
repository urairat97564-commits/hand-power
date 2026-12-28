# ห้อง 4: โรงสีกังหัน — ชุดเฟืองไม้หมุน โม่หิน กระสอบแป้ง เตียงชั้นลอยกับกล้องดูดาว
from roct import *
eyes = eyes_oct
WOODM, FLOUR = (.52, .33, .17), (.93, .89, .80)

def millrunner(R, x, z):
    n = 20 if R.hi else 12
    R.turn(x, .62, z, [(1e-4, 0), (.6, .0), (.62, .03), (.62, .15), (.58, .18), (.16, .2), (.14, .18), (1e-4, .18)], (.66, .63, .60), 20, n, 30)
    for i in range(8):
        a = i / 8 * TAU; R.quad([(x + math.cos(a - .03) * .16, .804, z + math.sin(a - .03) * .16), (x + math.cos(a + .25) * .56, .804, z + math.sin(a + .25) * .56), (x + math.cos(a + .31) * .56, .804, z + math.sin(a + .31) * .56), (x + math.cos(a + .1) * .16, .804, z + math.sin(a + .1) * .16)], (0, 1, 0), (.36, .33, .31), 20) if False else None
        R.rod((x + math.cos(a) * .18, .815, z + math.sin(a) * .18), (x + math.cos(a + .35) * .55, .815, z + math.sin(a + .35) * .55), .016, (.40, .37, .35), 20, 4)
    R.turn(x, .6, z, [(.625, .06), (.645, .09), (.625, .12)], IRON2, 13, n)

def build(R):
    R.amb = [.62, .56, .49]; R.snd = 'mill'; hi = R.hi
    wins = [(2, dict(x=.55, y=3.6, r=.5)), (6, dict(x=0, y=1.45, w=.9, h=1.1, k=.7)), (4, dict(x=0, y=1.25, w=1.1, h=1.1, k=.5)), (4, dict(x=0, y=3.95, r=.55)), (1, dict(x=0, y=1.45, w=.8, h=1.05, k=1)), (7, dict(x=0, y=1.45, w=.8, h=1.05, k=1)), (6, dict(x=0, y=3.75, r=.42))]
    oct_shell(R, (.93, .85, .66), 11, (.28, .17, .09), (.56, .38, .20), (.24, .40, .52), wins, (.46, .28, .15), curtain=(.26, .42, .56))
    # ---------- โม่กับเฟือง (ซ้าย) ----------
    mx, mz = -2.3, -.55
    R.turn(mx, 0, mz, [(.82, 0), (.82, .08), (.74, .1), (.74, .44), (.8, .46), (.8, .52)], (.58, .55, .52), 20, 8, 20)
    R.disc(mx, .52, mz, .8, (.62, .6, .57), 20, 8)
    R.turn(mx, .52, mz, [(.66, -.004), (.68, .1), (1e-4, .1)], (.56, .53, .50), 20, 20, 30)
    R.turn(mx, .5, mz, [(.69, 0), (.74, .06), (.72, .16), (.66, .16), (.66, .08)], WOODM, 8, 20)
    R.spin.append(dict(fn=lambda Q: millrunner(Q, mx, mz), c=[mx, .7, mz], ax=[0, 1, 0], w=.9, bob=0, ph=0))
    R.rod((mx, .78, mz), (mx, H - .2, mz), .085, (.34, .21, .11), 8, 10)
    R.turn(mx, 1.62, mz, [(.11, 0), (.12, .03), (.11, .06)], IRON2, 13, 10); R.turn(mx, 3.3, mz, [(.11, 0), (.12, .03), (.11, .06)], IRON2, 13, 10)
    R.cyl(mx, mz, .82, 0, .85); R.cyl(mx, mz, .12, 0, H)
    R.spin.append(dict(fn=lambda Q: gear(Q, (mx, 2.35, mz), (0, 1, 0), .98, .14, 22, WOODM, 6, .2), c=[mx, 2.35, mz], ax=[0, 1, 0], w=.45, bob=0, ph=0))
    R.spin.append(dict(fn=lambda Q: gear(Q, (mx + 1.34 * .80, 2.35, mz + 1.34 * -.60), (0, 1, 0), .34, .2, 9, vm(WOODM, .85), 4, .1), c=[mx + 1.072, 2.35, mz - .804], ax=[0, 1, 0], w=-1.1, bob=0, ph=0))
    R.rod((mx + 1.072, 2.0, mz - .804), (mx + 1.072, H - .1, mz - .804), .055, (.34, .21, .11), 8, 8)
    R.b(I, mx - .08, mx + 1.16, 1.9, 2.02, mz - .88, mz - .72, (.30, .18, .10), 8, .02) if False else None
    R.sweep([side(7)(.0, 2.0, -.02), (mx + 1.072, 2.0, mz - .804)], .13, .12, (.30, .18, .10), 8, (0, 1, 0))
    R.sweep([side(6)(.0, H - .1, -.02), (mx, H - .1, mz), (mx + 1.072, H - .1, mz - .804), side(7)(.0, H - .1, -.02)], .16, .14, (.30, .18, .10), 8, (0, 1, 0))
    # ฮอปเปอร์เติมเมล็ด
    hx, hz = mx, mz
    for y0, r0, y1, r1 in ((1.15, .17, 1.55, .46), (1.55, .46, 1.66, .46)):
        A = [(hx + math.cos(i / 4 * TAU + .785) * r0, y0, hz + math.sin(i / 4 * TAU + .785) * r0) for i in range(4)]; Bq = [(hx + math.cos(i / 4 * TAU + .785) * r1, y1, hz + math.sin(i / 4 * TAU + .785) * r1) for i in range(4)]
        for i in range(4):
            j = (i + 1) % 4; a = i / 4 * TAU + 1.57; R.quad([A[i], A[j], Bq[j], Bq[i]], (math.cos(a), 0, math.sin(a)), vm(WOODM, .9 + .12 * (i % 2)), 8)
    R.disc(hx, 1.58, hz, .3, (.90, .68, .28), 18, 12)
    for i in range(4):
        a = i / 4 * TAU + .785; R.rod((hx + math.cos(a) * .66, .66, hz + math.sin(a) * .66), (hx + math.cos(a) * .42, 1.58, hz + math.sin(a) * .42), .03, (.34, .21, .11), 8, 6)
    # รางแป้งออกกับถุง
    R.b(lambda a, b, c: (mx + .72 + a, .5 - a * .35 + b, mz + .3 + c), -.08, .42, 0, .05, -.11, .11, WOODM, 8, .01)
    R.sackr(mx + 1.2, mz + .42, .82, col=FLOUR, solid=True); R.disc(mx + 1.2, .5, mz + .42, .1, (.98, .96, .9), 0, 10)
    # เฟืองผนังซ้ายหน้า
    for (a, y, r, t, w) in ((-.35, 2.05, .55, 13, .5), (.42, 2.6, .36, 9, -.75), (.30, 1.42, .24, 7, -1.1)):
        F = side(7); c = F(a, y, .22); axis = vn(vs(F(a, y, 1), F(a, y, 0)))
        R.spin.append(dict(fn=lambda Q, c=c, axis=axis, r=r, t=t: gear(Q, c, axis, r, .09, t, vm(WOODM, 1.1), 4, .09), c=list(c), ax=list(axis), w=w, bob=0, ph=0))
        R.rod(F(a, y, -.01), F(a, y, .17), .05, (.3, .18, .1), 8, 8)
    # ---------- ใต้ชั้นลอย ----------
    for x, z, s, y in ((-1.9, 3.35, 1.1, 0), (-1.3, 3.5, 1.0, 0), (-2.45, 2.85, .95, 0), (-.75, 3.55, .9, 0), (-1.6, 3.42, .8, .52)):
        R.sackr(x, z, s, y, (.86, .76, .56) if int(x * 10) % 2 else FLOUR, y == 0)
    R.barrelr(2.2, 3.2, 1.0); R.barrelr(1.62, 3.5, .85)
    R.table(.45, 3.42, 1.6, .7, .8, 0, WOODM)
    for i, u in enumerate((-.5, -.05)): R.blob(I, (.45 + u, .88, 3.45), (.19, .09, .12), (.90, .62, .28), 0, 12, 7, .85)
    R.turn(.95, .8, 3.45, [(.09, 0), (.17, .1), (.19, .16), (.165, .16), (.12, .08), (1e-4, .05)], (.62, .36, .20), 0, 16); R.disc(.95, .9, 3.45, .14, (.96, .93, .84), 0, 12)
    R.candle(-.25, .8, 3.6, .18)
    for y in (1.25, 1.75): R.shelf(inw(side(4)), -1.4, -.72, y, .22, WOODM); R.wares(lambda u, v, w: side(4)(u, v, -w), -1.38, -.74, y, 'crock', -.11)
    for y in (1.3, 1.85): R.shelf(inw(side(3)), -1.2, 1.2, y, .24, WOODM); R.wares(lambda u, v, w: side(3)(u, v, -w), -1.15, 1.15, y, 'mix' if y > 1.5 else 'crock', -.12)
    R.lantern_hang(0, 2.1, 2.35, GY - .13, FLAME); R.light(0, 2.0, 2.35, (1.05, .72, .42), 1.8, 0, 1.0)
    R.stool(.4, 2.7, .48)
    # พาย คราด พิง
    F = side(2)
    for u in (1.15, 1.38): R.rod(F(u, .03, .3), F(u + .05, 1.7, .04), .024, HONEY, 8, 7)
    R.b(F, 1.04, 1.34, .02, .34, .27, .31, WOODM, 8, .01)
    # ---------- ชั้นลอย: เตียง กล้อง หีบ ----------
    G = lambda x, y, z: (x, y + GY, z)
    class Up:      # ยกของขึ้นชั้นลอย
        pass
    n0 = len(R.P.S)
    R.parts_before = None
    lift(R, lambda Q: Q.bed(-1.75, 2.55, -math.pi / 2, 1.1, 1.9, (.40, .22, .11), ((.24, .42, .58), (.92, .84, .62), (.62, .24, .20), (.30, .46, .30))), GY)
    lift(R, lambda Q: (Q.chest(.1, 3.5, 0, .9), Q.candle(-.1, .52, 3.5, .16), Q.book(.3, .515, 3.5, .3, .22, .28)), GY)
    lift(R, lambda Q: (Q.round_table(-.7, 3.45, .28, .55, WALNUT), Q.candle(-.7, .55, 3.45, .2)), GY)
    lift(R, lambda Q: (Q.cushion(1.0, 0, 2.1, (.66, .22, .18), .3, .3, .1), Q.cushion(1.55, 0, 2.45, (.88, .66, .24), .26, .8, .1), Q.ring_rug(.35, 2.0, .8, [(.24, .36, .52), (.90, .80, .56), (.60, .22, .18)], .022, 24, 1.3, .9), Q.cat(1.0, .2, 2.1, -2.3, (.30, .26, .28))), GY)
    lift(R, lambda Q: (Q.barrelr(2.55, 2.0, .8), Q.plant(2.55, .53, 2.0, .09, 24, .26, h=.25)), GY)
    # กล้องดูดาวชี้หน้าต่างกลม
    tx, tz = .9, 3.0
    for i in range(3):
        a = i / 3 * TAU + .6; R.rod((tx + math.cos(a) * .34, GY, tz + math.sin(a) * .34), (tx, GY + .82, tz), .022, WALNUT)
    R.tube([(tx - .12, GY + .68, tz - .5), (tx - .05, GY + .84, tz), (tx + .03, GY + 1.04, tz + .52)], lambda t: .055 + .055 * t, 12 if hi else 7, BRASS, 13, True)
    R.tube([(tx - .06, GY + .815, tz - .08), (tx - .04, GY + .865, tz + .08)], .095, 12 if hi else 7, IRON2, 13)
    R.blob(I, (tx + .032, GY + 1.043, tz + .53), (.085, .085, .02), (.55, .80, 1.0), 29, 12, 7, 1)
    R.cyl(tx, tz, .34, GY, GY + 1.1)
    # ---------- ไฟ ----------
    R.chandelier(.0, 3.95, -.6, APEX - .14, .5, 7); R.light(0, 3.95, -.6, (1.1, .80, .48), 2.8, 0, .8)
    R.lantern_hang(-1.1, 2.2, -2.3, H - .2, FLAME) if False else None
    X = side(1)(-.9, 2.0, .3); R.rod(side(1)(-.9, 2.35, -.02), X[:1] + (2.35,) + X[2:], .016, IRON2, 13)
    R.lantern_hang(X[0], 2.05, X[2], 2.36, FLAME); R.light(X[0], 2.0, X[2], (1.0, .66, .36), 1.8, 0, .9)
    R.light(mx + .4, 1.5, mz + .6, (.8, .6, .4), 1.6, 0, .6)
    R.lantern_hang(-.45, 4.2, 2.7, 5.4, FLAME); R.light(-.45, 4.15, 2.7, (1.0, .66, .38), 1.8, 0, .9)
    R.ring_rug(.3, -.9, 1.35, [(.24, .36, .52), (.90, .80, .56), (.62, .24, .18), (.90, .80, .56), (.30, .44, .56), (.86, .66, .30)], .022, 36, petals=2)
    R.basket(-3.0, 0, -1.35, .26, .3); R.cyl(-3.0, -1.35, .28, 0, .34)
    R.sackr(-1.75, -2.6, 1.0, col=FLOUR); R.sackr(-2.25, -2.2, .8, col=(.86, .76, .56))
    R.fx.append(['dust', -1.0, 1.8, -.4, 2.6])

def lift(R, fn, dy):      # ปั้นด้วยฟังก์ชันชั้นล่างแล้วยกขึ้น dy (จุด ของแข็ง ไฟ)
    old = R.warp; n = len(R.P.S); nf, nl, nb = len(R.fire), len(R.lights), len(R.bake_l)
    R.warp = lambda p: (p[0], p[1] + dy, p[2]); fn(R); R.warp = old
    for s in R.P.S[n:]:
        if s['t'] == 'c': s['v'][3] += dy; s['v'][4] += dy
        else: s['z0'] = [s['z0'][0] + dy, s['z0'][1] + dy]; s['z1'] = [s['z1'][0] + dy, s['z1'][1] + dy]
    for f in R.fire[nf:]: f[1] += dy
