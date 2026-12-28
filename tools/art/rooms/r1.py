# ห้อง 1: หอสมุดสองชั้น — ผนังหนังสือ บันไดขึ้นระเบียง บันไดพาด ลูกโลก เก้าอี้อ่าน หนังสือลอย แผนที่ดาว โคมเทียน
from rk import *
W, D, H, GY, GZ = 8.0, 7.0, 5.6, 3.0, 1.3
hw, hd = W / 2, D / 2
TEAL, MAHO, BURG = (.20, .42, .44), (.38, .16, .11), (.50, .10, .14)
I = lambda a, b, c: (a, b, c)
def eyes():
    o = []
    for y in (.35, 1.0, 1.7, 2.4):
        for i in range(5):
            for j in range(4): o.append((-hw + .7 + (W - 1.4) * i / 4, y, -hd + .7 + (D - 1.4) * j / 3))
    for y in (3.3, 4.0, 4.9):
        for i in range(5):
            for j in range(4): o.append((-hw + .7 + (W - 1.4) * i / 4, y, -hd + .7 + (D - 1.4) * j / 3))
    return o + [(0, 1.2, -hd - .2)]

def globe(R, x, z):
    R.turn(x, 0, z, [(.26, 0), (.24, .05), (.05, .1), (.035, .42), (.07, .5), (.03, .56)], MAHO, 8, 12)
    c = (x, .93, z); r = .3
    R.blob(lambda a, b, cc: (a, b, cc), c, (r, r, r), (.20, .42, .62), 29, 24, 16, 1.0)
    Rn = random.Random(8)
    for k in range(9):      # ทวีปสมมติ
        lat, lon = Rn.uniform(-.9, .9), Rn.uniform(0, TAU); s_ = Rn.uniform(.16, .34); n = 9
        def pt(la, lo, q=1.012): return (x + math.cos(la) * math.cos(lo) * r * q, c[1] + math.sin(la) * r * q, z + math.cos(la) * math.sin(lo) * r * q)
        P = [pt(lat + math.sin(i / n * TAU) * s_ * Rn.uniform(.5, 1), lon + math.cos(i / n * TAU) * s_ * Rn.uniform(.6, 1.2) / max(.4, math.cos(lat)), 1.045) for i in range(n)]
        m = pt(lat, lon, 1.06)
        for i in range(n): R.quad([m, P[i], P[(i + 1) % n]], vs(m, c), (.62, .60, .26) if k % 3 else (.40, .56, .24))
    R.sweep([(x + math.cos(i / 24 * TAU) * .345, .93 + math.sin(i / 24 * TAU) * .345, z) for i in range(25)], .03, .025, BRASS, 13, (0, 0, 1), False, 0)
    R.rod((x, .56, z), (x, .6, z), .03, BRASS, 13)
    for s in (-1, 1): R.blob(lambda a, b, cc: (a, b, cc), (x, .93 + s * .37, z), (.03, .035, .03), BRASS, 13, 8, 5, 1)
    R.cyl(x, z, .36, 0, 1.3)

def pile(R, x, y, z, n, seed):
    Rn = random.Random(seed)
    for i in range(n): R.book(x + Rn.uniform(-.03, .03), y + i * .065, z + Rn.uniform(-.03, .03), Rn.uniform(-.5, .5), .22 - .008 * i, .3 - .012 * i, BOOKC[(seed + i * 3) % 8], .065)

def starmap(R, F, u, y, r):
    n = 36 if R.hi else 18; nn = vs(F(0, 0, 1), F(0, 0, 0))
    def disc(q, o, col, m=0, n0=0):
        R.quad([F(u + math.cos(i / n * TAU) * q, y + math.sin(i / n * TAU) * q, o) for i in range(n)], nn, col, m)
    R.b(F, u - r - .14, u + r + .14, y - r - .14, y + r + .14, -.01, .04, MAHO, 8, .03, ('z-',))
    def ring(q0, q1, o, col, m):
        for i in range(n):
            a, b = i / n * TAU, (i + 1) / n * TAU; P = lambda t, q: F(u + math.cos(t) * q, y + math.sin(t) * q, o)
            R.quad([P(a, q0), P(b, q0), P(b, q1), P(a, q1)] if q1 else [P(a, q0), P(b, q0), P(0, 0)], nn, col, m)
    ring(r + .08, r, .075, BRASS, 13); ring(r, r * .68, .06, (.07, .10, .28), 0); ring(r * .68, r * .655, .06, (.75, .62, .28), 13); ring(r * .655, 0, .06, (.09, .13, .34), 0)
    Rn = random.Random(12); pts = []
    for k in range(34):
        a, q = Rn.uniform(0, TAU), math.sqrt(Rn.uniform(.02, .9)) * r; s_ = Rn.uniform(.012, .03); px, py = u + math.cos(a) * q, y + math.sin(a) * q
        if abs(q - r * .67) < .06: continue
        R.quad([F(px - s_, py, .079), F(px, py - s_, .079), F(px + s_, py, .079), F(px, py + s_, .079)], nn, (1.0, .92, .55) if k % 3 else (.6, .85, 1.0), 31); pts.append((px, py))
    for a, b in zip(pts[::2], pts[1::2]):
        if math.dist(a, b) < r * .8:
            d = (b[0] - a[0], b[1] - a[1]); l = math.hypot(*d) or 1; p = (-d[1] / l * .006, d[0] / l * .006)
            R.quad([F(a[0] + p[0], a[1] + p[1], .0785), F(b[0] + p[0], b[1] + p[1], .0785), F(b[0] - p[0], b[1] - p[1], .0785), F(a[0] - p[0], a[1] - p[1], .0785)], nn, (.35, .55, .8), 31) if False else None

def ladder(R, x, z, top, lean):      # พาดผนังขวา (+x)
    for dz in (-.24, .24): R.rod((x - lean, 0, z + dz), (x, top, z + dz), .032, HONEY, 8, 8)
    n = 9
    for i in range(1, n):
        t = i / n; R.rod((x - lean * (1 - t), top * t, z - .24), (x - lean * (1 - t), top * t, z + .24), .022, vm(HONEY, .85), 8, 7)
    R.solid(x - lean / 2, z, 0, lean / 2, .28, 0, top * .5, True)

def build(R):
    R.amb = [.56, .48, .46]; R.snd = 'clock'; hi = R.hi
    holes = dict(F=[dict(x=-2.7, y=1.0, w=.95, h=1.6, k=.8), dict(x=2.7, y=1.0, w=.95, h=1.6, k=.8), dict(x=0, y=4.0, r=.72)], R=[dict(x=-2.1, y=3.5, w=.95, h=1.55, k=1), dict(x=.2, y=3.5, w=.95, h=1.55, k=1)], L=[dict(x=-2.45, y=3.3, w=.95, h=1.55, k=1)], B=[dict(x=0, y=3.75, w=1.1, h=1.45, k=1)])
    FF = R.rect_shell(W, D, H, TEAL, 11, holes, doorcol=(.45, .14, .12))
    for side, L_ in holes.items():
        for h in L_: R.window(FF[side], h, .24, MAHO, curtain=BURG if h['y'] < 2 else None, sill=True)
    R.floor_planks(lambda x: (-hd, hd), -hw, hw, (.46, .27, .16), .25)
    R.plane(-hw, hw, -hd, hd, H + .012, (.42, .24, .14), 8)
    R.beams(W, D, H, 5, (.20, .10, .07), 'x')
    R.b(I, -.12, .12, H - .3, H - .15, -hd - .02, hd + .02, (.24, .12, .08), 8, .03)
    for side, F in FF.items():
        span = hw if side in 'BF' else hd
        R.b(F, -span, span, H - .42, H - .3, -.01, .08, MAHO, 8, .025, ('z-',))
        for a, b in cut(-span, span, [(-.72, .72)] if side == 'F' else []): R.b(F, a, b, -.01, .16, -.01, .045, MAHO, 8, .014, ('z-', 'y-'))
    # ---------- ระเบียงชั้นบน ----------
    R.floor_planks(lambda x: (GZ, hd), -hw, hw, (.50, .30, .17), .25, GY)
    R.plane(-hw, hw, GZ + .02, hd, GY - .17, (.36, .20, .12), 8, -1)
    R.b(I, -hw - .02, hw + .02, GY - .22, GY + .004, GZ - .06, GZ + .09, MAHO, 8, .03)
    for x in (-1.9, 0.0, 1.9): R.b(I, x - .07, x + .07, GY - .3, GY - .172, GZ + .06, hd + .01, (.24, .12, .08), 8, .02) if False else R.b(I, x - .07, x + .07, GY - .30, GY - .165, GZ + .07, hd + .01, (.24, .12, .08), 8, .02)
    R.solid(0, (GZ + hd) / 2, 0, hw, (hd - GZ) / 2, GY - .2, GY)
    for x in (-3.0, -1.45, 2.05, 3.88):
        R.turn(x, 0, GZ + .02, [(.13, 0), (.12, .12), (.075, .2), (.065, 1.4), (.085, 1.5), (.065, 1.6), (.06, 2.62), (.12, 2.78)], MAHO, 8, 12)
        R.cyl(x, GZ + .02, .11, 0, GY - .2)
        if hi:
            for sg in (-1, 1): R.sweep([(x + sg * .05, 2.3, GZ + .02), (x + sg * .2, 2.62, GZ + .02), (x + sg * .5, 2.8, GZ + .02)], .09, .08, MAHO, 8, (0, 0, 1), False, back=False)
    balus(R, R.P, (-3.0, GZ), (hw - .03, GZ), GY, .92, MAHO, (1, 1), .26)
    # ---------- บันได ----------
    n = 15; z0 = -1.95; tr = (GZ - z0) / n; rise = GY / n; x0, x1 = -hw, -3.05
    for i in range(n):
        za, zb, top = z0 + i * tr, z0 + (i + 1) * tr, (i + 1) * rise
        R.b(I, x0 - .01, x1 + .04, top - .055, top, za - .035, zb, (.52, .31, .17), 8, .012, ('x-',))
        R.quad([(x0, top - rise, za), (x1, top - rise, za), (x1, top - .05, za), (x0, top - .05, za)], (0, 0, -1), vm(MAHO, .9), 8)
        R.quad([(x1, 0, za), (x1, 0, zb), (x1, top - .05, zb), (x1, top - .05, za)], (1, 0, 0), vm(MAHO, 1.05), 8, [(za, 0), (zb, 0), (zb, top), (za, top)])
        R.solid((x0 + x1) / 2, (za + zb) / 2, 0, (x1 - x0) / 2, tr / 2, 0, top)
        if hi: R.lathe((x1 - .05, top, (za + zb) / 2), [(.026, 0), (.024, .1), (.045, .3), (.02, .55), (.024, .9)], 5, vm(MAHO, 1.2), 8, sm=50)
        elif i % 2 == 0: R.rod((x1 - .05, top, (za + zb) / 2), (x1 - .05, top + .9, (za + zb) / 2), .028, MAHO, 8, 4, False)
    R.sweep([(x1 - .05, rise + .9, z0 + tr / 2), (x1 - .05, GY + .9, GZ - tr / 2), (x1 - .05, GY + .92, GZ + .02)], .1, .09, vm(MAHO, 1.3), 8, (1, 0, 0))
    R.sweep([(x1 - .05, -.02, z0 + .05), (x1 - .05, rise + .97, z0 + .05)], .13, .13, MAHO, 8, (0, 0, 1)); R.blob(I, (x1 - .05, rise + 1.05, z0 + .05), (.085, .085, .085), BRASS, 13, 12, 8, 1)
    for i in range(0, n, 3): R.solid(x1 - .03, z0 + (i + 1.5) * tr, 0, .05, tr * 1.5, (i + 1) * rise, (i + 3) * rise + .9, True)
    R.ceil = [[-hw, hw, -hd, GZ, H - .3], [-hw, hw, GZ, hd, GY - .25], [-hw, hw, GZ, hd, H - .3]]
    # ---------- หนังสือ ----------
    for x in (-2.15, -.62, .91, 2.44): R.bookcase(x, hd - .01, 0, 1.45, 2.68, .34, (.30, .13, .09), 6 if hi else 5, False)
    R.bookcase(3.6, hd - .01, 0, .78, 2.68, .34, (.30, .13, .09), 6, False)
    for z in (-1.95, -.5, .95, 2.4): R.bookcase(hw - .01, z, -math.pi / 2, 1.38, 2.55, .34, (.34, .15, .10), 6, True)
    # ชั้นบนระเบียง
    for x in (-3.3, -1.85, 1.85, 3.3):
        F = Fr(x, hd - .01, 0)
        R.bookcase(x, hd - .01, 0, 1.38, 1.7, .3, (.34, .15, .10), 0, False) if False else None
        G = lambda a, b, c, F=F: F(a, GY + b, c)
        for sx in (-1, 1): R.b(G, sx * .69 - .035, sx * .69 + .035, 0, 1.95, -.3, -.005, MAHO, 8, .012, ('y-',))
        for k in range(5):
            y = .06 + k * .46
            R.b(G, -.67, .67, y - .035, y, -.29, -.005, vm(MAHO, 1.15), 8, .006, ('x-', 'x+'))
            if k < 4: R.books(G, -.64, .64, y, -.26, .36)
        R.b(G, -.76, .76, 1.93, 2.02, -.36, -.005, vm(MAHO, 1.2), 8, .022)
        R.solid(x, hd - .16, 0, .72, .16, GY, GY + 2.0)
    F = Fr(hw - .01, 2.4, -math.pi / 2)      # ตู้หนังสือบนระเบียงผนังขวา
    G = lambda a, b, c: F(a, GY + b, c)
    for sx in (-1, 1): R.b(G, sx * .69 - .035, sx * .69 + .035, 0, 1.5, -.3, -.005, MAHO, 8, .012, ('y-',))
    for k in range(4):
        y = .06 + k * .46
        R.b(G, -.67, .67, y - .035, y, -.29, -.005, vm(MAHO, 1.15), 8, .006, ('x-', 'x+'))
        if k < 3: R.books(G, -.64, .64, y, -.26, .36)
    R.solid(hw - .16, 2.4, 0, .16, .72, GY, GY + 1.5)
    ladder(R, hw - .36, .28, 2.75, .55)
    # แผนที่ดาว
    starmap(R, FF['L'], .1, 4.0, .78)
    # กองหนังสือ
    pile(R, -3.5, 0, -2.9, 8, 1); pile(R, -3.05, 0, -3.1, 4, 2); pile(R, 1.5, 0, 2.75, 6, 3); pile(R, -3.6, GY, 2.0, 5, 4); pile(R, 3.55, 0, -3.05, 5, 5)
    for x, z, h in ((-3.5, -2.9, .52), (-3.05, -3.1, .26), (1.5, 2.75, .39), (3.55, -3.05, .33)): R.cyl(x, z, .17, 0, h)
    # มุมอ่านหนังสือใต้ระเบียง
    R.armchair(2.55, 1.95, .62, (.55, .12, .15)); R.cushion(2.55, .47, 1.93, (.92, .74, .34), .17, .62, .06, False)
    R.round_table(1.55, 2.2, .34, .62, MAHO, TEAL)
    teap = (1.62, 2.14)
    R.turn(teap[0], .638, teap[1], [(.04, 0), (.06, .075), (.05, .078), (.038, .03)], (.88, .86, .80), 0, 12)
    R.book(1.46, .638, 2.25, .5, .2, .26); R.candle(1.42, .705, 2.26, .14)
    R.rug(2.0, 1.75, 2.1, 1.7, BURG, (.80, .62, .34), (.16, .22, .42))
    # โต๊ะเขียนใต้ระเบียงซ้าย
    R.table(-1.9, 2.55, 1.6, .75, .78, 0, MAHO, (.22, .36, .26))
    R.openbook(-2.0, .815, 2.45, 0, 1.3); pile(R, -1.3, .78, 2.68, 3, 9); R.candle(-2.6, .78, 2.66, .2); R.candle(-2.48, .78, 2.74, .12)
    R.turn(-1.55, .80, 2.35, [(.035, 0), (.045, .06), (.02, .08), (.022, .1)], (.14, .14, .34), 29, 10)
    R.path([(-1.55, .88, 2.35), (-1.50, 1.0, 2.34), (-1.43, 1.12, 2.31)], .006, (.92, .90, .85), 0, 4); R.leafq((-1.53, .93, 2.345), vn((.5, .9, -.15)), vn((.8, -.45, 0)), .2, .04, (.94, .92, .88))
    R.chair(-1.9, 1.85, math.pi, MAHO, (.22, .36, .26))
    globe(R, 2.65, -1.7)
    R.rug(0, -.95, 3.2, 2.7, (.16, .18, .40), (.62, .14, .16), (.86, .68, .32))
    # กล้องส่องทางไกลบนระเบียง
    R.round_table(2.7, 2.15, .28, .0, MAHO) if False else None
    for i in range(3):
        a = i / 3 * TAU; R.rod((2.7 + math.cos(a) * .3, GY, 2.0 + math.sin(a) * .3), (2.7, GY + .95, 2.0), .02, MAHO)
    R.tube([(2.45, GY + .86, 1.95), (2.72, GY + .99, 2.0), (3.15, GY + 1.2, 2.08)], lambda t: .05 + .035 * t, 10 if hi else 6, BRASS, 13, True)
    R.cyl(2.7, 2.0, .3, GY, GY + 1.2)
    R.armchair(-1.0, 2.55, .2 - .5, (.16, .26, .46)) if False else R.stool(0.55, 2.35, .46, MAHO, BURG)
    R.cushion(-.75, GY, 2.5, (.16, .30, .50), .3, .3, .1); R.cushion(-.2, GY, 2.65, BURG, .26, -.2, .1)
    R.cat(-.75, GY + .2, 2.5, .4, (.90, .88, .84))
    R.cabinet(-hw + .02, 2.55, math.pi / 2, 1.0, 2.2, .34, (.30, .13, .09), ('jar', 'stack', 'bottle'))
    # ---------- ของลอย โคม ----------
    R.chandelier(0, 4.25, -1.0, H + .02, .7, 10)
    R.light(0, 4.25, -1.0, (1.15, .82, .50), 3.0, 0, .9)
    R.lantern_hang(.3, 2.28, 2.2, GY - .15, FLAME); R.light(.3, 2.2, 2.2, (1.0, .70, .40), 1.8, 0, .9)
    R.light(-1.9, 1.3, 2.4, (.9, .6, .32), 1.3, 1, .7)
    R.light(0, 4.3, 2.3, (.75, .66, .75), 2.0, 0, .6)
    for i, (x, y, z, k) in enumerate(((-1.35, 2.35, -.1, 1.5), (1.5, 3.1, -.6, 1.6), (.4, 3.8, .3, 1.3), (-2.0, 3.6, -1.9, 1.4))):
        R.spin.append(dict(fn=lambda Q, x=x, y=y, z=z, k=k, i=i: Q.openbook(x, y, z, .5 + i, k, [(.45, .12, .12), (.14, .26, .44), (.18, .36, .20), (.44, .22, .44)][i]), c=[x, y, z], ax=[0, 1, 0], w=[.35, -.28, .42, -.3][i], bob=.08, ph=i * 1.6))
        R.fx.append(['sparkle', x, y, z, .3])
    for x, z in ((-.9, -2.2), (1.0, .4)):
        for k in range(3): R.crystal(x + .18 * k, 3.3 + .1 * k, z, .03, .14, (.55, .80, 1.0)) if False else None
    R.fx.append(['dust', 0, 3.0, 0, 3.2])
