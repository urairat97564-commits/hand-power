# ห้อง 10: แม่มดทะเล/ชาวประมง (โครงบ้านฟางกลม) — อวน เปลือกหอย ตู้ปลาเรืองแสง แสงน้ำเงิน
from rshell import *
eyes = eyes_round
SEA, DEEP, AQUA, SAND, CORAL, DRIFT = (.24, .52, .66), (.10, .20, .42), (.30, .92, .88), (.90, .78, .54), (.96, .44, .40), (.52, .42, .32)
I = lambda a, b, c: (a, b, c)

def fish(R, x, y, z, k, col, d=1):
    R.blob(I, (x, y, z), (.075 * k, .042 * k, .026 * k), col, 31, 14, 8, .9)
    R.quad([(x - d * .06 * k, y, z), (x - d * .125 * k, y + .05 * k, z), (x - d * .11 * k, y, z), (x - d * .125 * k, y - .05 * k, z)], (0, 0, -1), vm(col, .8), 31)
    R.quad([(x - .02 * k, y + .035 * k, z), (x - d * .035 * k, y + .085 * k, z), (x + d * .025 * k, y + .038 * k, z)], (0, 0, -1), vm(col, .8), 31)
    R.blob(I, (x + d * .046 * k, y + .01 * k, z - .025 * k), (.009 * k, .009 * k, .006 * k), DARK, 0, 6, 4, 1)

def aquarium(R, x, z0):      # ตู้ปลาชิดผนังหลัง (z0 = ด้านหลังตู้)
    F = Fr(x, z0, 0); k = 1.45; d = .64; y0, y1 = .70, 2.14
    R.b(F, -k - .06, k + .06, .1, y0, -d - .02, .02, (.34, .22, .18), 8, .03)
    for i in range(5):
        u = -k + .30 + i * (2 * k - .6) / 4
        R.b(F, u - .17, u + .17, .18, y0 - .09, -d - .048, -d - .01, (.46, .32, .24), 8, .016)
        shell(R, *[F(u, 0, -d - .07)[0], .42, F(u, 0, -d - .07)[2]], .055, SAND if i % 2 else CORAL, True)
    for sx in (-1, 1): R.b(F, sx * k - .09, sx * k + .09, 0, .12, -d - .04, .02, (.26, .16, .12), 8, .025, ('y-',))
    for u in (-k, k):
        for dd in (-d, -.04): R.b(F, u - .035, u + .035, y0 - .01, y1, dd - .035, dd + .035, BRASS, 13, .012)
    for v0, v1 in ((y0 - .01, y0 + .06), (y1 - .05, y1 + .02)):
        R.b(F, -k, k, v0, v1, -d - .034, -d + .03, BRASS, 13, .012)
        for u in (-k, k): R.b(F, u - .03, u + .03, v0, v1, -d, -.04, BRASS, 13, .01)
    # ฉากน้ำเรือง (ด้านหลังและข้าง)
    n = 6
    for j in range(n):
        a, b = mix(y0, y1 - .02, j / n), mix(y0, y1 - .02, (j + 1) / n); c = tuple(mix(p, q, (j + .5) / n) for p, q in zip((.05, .16, .36), (.14, .50, .66)))
        R.quad([F(-k, a, -.06), F(k, a, -.06), F(k, b, -.06), F(-k, b, -.06)], (0, 0, -1), c, 31)
        for sx in (-1, 1): R.quad([F(sx * k, a, -d), F(sx * k, a, -.06), F(sx * k, b, -.06), F(sx * k, b, -d)], (-sx, 0, 0), vm(c, .85), 31) if False else None
    R.quad([F(-k, y0 + .07, -d), F(k, y0 + .07, -d), F(k, y0 + .07, -.06), F(-k, y0 + .07, -.06)], (0, 1, 0), vm(SAND, .9), 9)
    Rn = random.Random(6)
    for i in range(26 if R.hi else 10): R.blob(F, (Rn.uniform(-k + .1, k - .1), y0 + .085, Rn.uniform(-d + .08, -.14)), (.05, .03, .045), vm((.62, .58, .56), Rn.uniform(.8, 1.4)), 20, 7, 4, .8)
    for i, u in enumerate((-1.22, -.98, -.14, .8, 1.1, 1.26)):
        base = (u, y0 + .08, -.18 - .06 * (i % 2)); h = .35 + .13 * ((i * 3) % 4)
        for j in (-1, 1): R.path([F(*base), F(u + .05 * j, y0 + h * .4, base[2]), F(u - .03 * j, y0 + h * .7, base[2]), F(u + .04 * j, y0 + .08 + h, base[2])], .014, (.20, .62, .34), 31, 5)
    for u, c in ((-.6, CORAL), (.42, (.78, .44, .92))):
        for j in range(5):
            a = (j - 2) * .5; R.path([F(u, y0 + .08, -.2), F(u + math.sin(a) * .09, y0 + .22, -.2), F(u + math.sin(a) * .17, y0 + .3 + .05 * (j % 2), -.2)], .02, c, 31, 6)
    for i, (u, v, kk, c, dr) in enumerate(((-.82, 1.55, 1.7, (1.0, .62, .18), 1), (-.08, 1.28, 1.35, (1.0, .42, .55), -1), (.72, 1.72, 1.55, (.45, .95, .70), 1), (.38, 1.08, 1.0, (1.0, .9, .35), 1), (-.4, 1.86, .9, (.65, .60, 1.0), -1), (1.0, 1.32, 1.15, (1.0, .55, .22), -1))):
        p = F(u, v, -.34 - .08 * (i % 2))
        R.spin.append(dict(fn=lambda Q, p=p, kk=kk, c=c, dr=dr: fish(Q, p[0], p[1], p[2], kk, c, dr), c=list(p), ax=[0, 1, 0], w=0, bob=.05, ph=i * 1.3))
    R.b(F, -k - .08, k + .08, y1 + .02, y1 + .12, -d - .08, .02, (.34, .22, .18), 8, .03)
    for u in (-.8, -.3, .35, .85):
        p = F(u, y1 + .12, -.3)
        if abs(u) > .5: R.bottle(p[0], p[1], p[2], .07, .3, (.30, .80, .90), True)
        else: shell(R, p[0], p[1] + .05, p[2], .1, SAND)
    R.solid(F(0, 0, -d / 2)[0], F(0, 0, -d / 2)[2], 0, k + .1, d / 2 + .06, 0, y1 + .12)
    X, _, Z = F(0, 0, -d - .5); R.light(X, 1.35, Z, (.30, .90, 1.15), 2.2, 0, 1.2)
    R.fx.append(['bubbles', x + .4, y0 + .2, z0 - .3, .5])

def shell(R, x, y, z, r, col, flat=False):      # หอยพัด
    n = 9 if R.hi else 5
    for i in range(n):
        a, b = math.pi * (.08 + .84 * i / n), math.pi * (.08 + .84 * (i + 1) / n); m = (a + b) / 2
        if flat: P = lambda t, q, o: (x - math.cos(t) * q, y - r * .35 + math.sin(t) * q, z - o)
        else: P = lambda t, q, o: (x - math.cos(t) * q, y - r * .4 + o, z + r * .35 - math.sin(t) * q)
        c = vm(col, 1.12 if i % 2 else .86); nn = (0, 0, -1) if flat else (0, 1, 0)
        R.quad([P(0, 0, r * .12), P(a, r, 0), P(m, r * 1.06, r * .14)], nn, c, 0); R.quad([P(0, 0, r * .12), P(m, r * 1.06, r * .14), P(b, r, 0)], nn, c, 0)

def conch(R, x, y, z, k, col):
    pts = [(x + math.cos(t) * .045 * k * (1 - t / 14), y + .045 * k + t * .009 * k, z + math.sin(t) * .045 * k * (1 - t / 14)) for t in [i * .7 for i in range(14)]]
    R.tube(pts, lambda t: .045 * k * (1 - .85 * t), 7 if R.hi else 4, col, 0, True)

def starfish(R, F, u, y, o, r, col, rot=0):
    c = F(u, y, o + r * .28); n = vs(F(0, 0, 1), F(0, 0, 0))
    for i in range(5):
        a = i / 5 * TAU + rot; p = F(u + math.cos(a) * r, y + math.sin(a) * r, o + .02)
        for da in (-.62, .62):
            q = F(u + math.cos(a + da) * r * .4, y + math.sin(a + da) * r * .4, o); R.quad([c, q, p], vs(c, F(u, y, 0)) if False else n, vm(col, 1.0 + .15 * (da > 0)), 0)

def net(R, t0, t1, ytop, depth, seed):      # อวนแขวนโค้งตามผนัง
    nu, nv = (12, 7) if R.hi else (6, 4); col = (.72, .62, .42); Fw = R.Fw
    def P(u, v):
        t = mix(t0, t1, u); sag = math.sin(u * math.pi) * .35
        return Fw(t * RR, ytop - v * (depth * (.55 + .45 * math.sin(u * math.pi))) - sag * .3 - .02 * math.sin(u * 19) * v, .06 + .05 * math.sin(v * math.pi) * math.sin(u * 7 + seed))
    for i in range(nu + 1): R.tube([P(i / nu, j / nv) for j in range(nv + 1)], .006, 3, col, 0)
    for j in range(nv + 1): R.tube([P(i / nu, j / nv) for i in range(nu + 1)], .006 if j else .014, 3, col, 0)
    Rn = random.Random(seed)
    for i in range(1, nu, 2):
        p = P(i / nu, 1.0); R.blob(I, (p[0], p[1], p[2]), (.05, .055, .05), [(.90, .34, .20), (.30, .72, .80), (.96, .80, .30)][i % 3], 29, 10, 7, 1)
    for k in range(4):
        u, v = Rn.uniform(.15, .85), Rn.uniform(.2, .75); p = P(u, v); t = mix(t0, t1, u)
        G = lambda a, b, o, t=t: Fw(t * RR + a, b, o + .02)
        starfish(R, G, 0, p[1], .085, .09, CORAL if k % 2 else (.96, .70, .28), k)
    for u in (0, 1):
        p = P(u, 0); R.blob(I, p, (.035, .035, .035), BRASS, 13, 8, 5, 1)

def wheel(R, F, u, y, r):
    for q, w in ((r, .06), (r * .28, .05)):
        R.sweep([F(u + math.cos(i / 20 * TAU) * q, y + math.sin(i / 20 * TAU) * q, .09) for i in range(21)], w, .06, (.50, .30, .16), 8, vs(F(0, 0, 1), F(0, 0, 0)), False)
    for i in range(8):
        a = i / 8 * TAU; R.rod(F(u, y, .09), F(u + math.cos(a) * r * 1.28, y + math.sin(a) * r * 1.28, .09), .022, (.56, .34, .18))
    R.blob(F, (u, y, .14), (.06, .06, .05), BRASS, 13, 10, 6, 1); R.rod(F(u, y, -.02), F(u, y, .09), .04, IRON2, 13)

def clam(R, x, y, z, a):
    F = Fr(x, z, a); n = 11 if R.hi else 7
    for sg, tilt, base in ((-1, 0.05, .0), (1, 1.15, .05)):
        for i in range(n):
            a0, a1 = math.pi * i / n - math.pi, math.pi * (i + 1) / n - math.pi
            def P(t, q, h): 
                X, Zc = math.cos(t) * q, math.sin(t) * q + .24
                return F(X, y + base + h * sg + (-(Zc - .24)) * math.sin(tilt) * (1 if sg > 0 else 0) + (.0 if sg > 0 else .0), .24 + (Zc - .24) * math.cos(tilt) - .08)
            m = (a0 + a1) / 2
            for (p, q_, r_) in (((a0, .32, .02), (m, .35, .045), None), ((m, .35, .045), (a1, .32, .02), None)):
                R.quad([P(0, 0, .085 * (1 if sg < 0 else .7)), P(*p), P(*q_)], (0, 1, -.3 * sg), vm((.72, .62, .80), 1.15 if i % 2 else .88), 0)
    R.blob(F, (0, y + .12, .02), (.085, .085, .085), (.82, .92, 1.0), 31, 16, 10, 1)
    R.glow(x, y + .4, z, (.6, .75, 1.1), .9, .9)

def build(R):
    R.amb = [.48, .56, .66]; R.snd = 'wind'; hi = R.hi
    round_shell(R, (.62, .78, .80), (.46, .46, .40), (.26, .22, .22), (.46, .36, .28), (.16, .34, .50), (.52, .60, .62), windows=(-1.62, 1.62), winc=(.62, .50, .36), domec=(.20, .30, .36))
    aquarium(R, 0, math.sqrt(RR * RR - 1.53 ** 2) - .02)
    net(R, -.95, -.28, 2.12, .95, 2)
    net(R, 1.82, 2.62, 2.15, 1.0, 5)
    Fw = R.Fw
    wheel(R, Fw, .78 * RR, 1.45, .34)
    for t, y, r, c in ((.34, 1.5, .13, CORAL), (.42, 1.9, .09, (.96, .72, .30)), (-.35, 1.75, .11, CORAL), (2.9, 1.5, .12, (.96, .72, .30))):
        starfish(R, lambda a, b, o, t=t: Fw(t * RR + a, b, o), 0, y, .012, r, c, t * 3)
    # ชั้นเปลือกหอยรูปเรือ
    x, z, a = at(1.05, RR - .12); F = Fr(x, z, a)
    R.b(F, -.72, .72, 0, .1, -.34, -.06, (.3, .2, .16), 8, .02, ('y-',))
    for sx in (-1, 1): R.path([F(sx * .3, .06, -.2), F(sx * .62, .4, -.16), F(sx * .72, 1.0, -.12), F(sx * .5, 1.75, -.08), F(0, 2.02, -.06)], .05, DRIFT, 8, 8)
    for y, w in ((.5, .64), (.95, .70), (1.4, .60)):
        R.b(F, -w, w, y - .04, y, -.32, .02, vm(DRIFT, 1.15), 8, .012)
    for i in range(5):
        u = -.46 + i * .23; p = F(u, .5, -.17)
        if i % 2: conch(R, p[0], .496, p[2], 1.3, [SAND, CORAL, (.82, .70, .86)][i % 3])
        else: R.jar(p[0], .496, p[2], .075, .2, [(.20, .70, .85), (.35, .90, .70)][i // 2 % 2])
    for i in range(5):
        u = -.5 + i * .25; p = F(u, .95, -.17)
        if i % 2 == 0: shell(R, p[0], .99, p[2], .1, [CORAL, SAND, (.90, .66, .70)][i % 3])
        else: R.bottle(p[0], .946, p[2], .05, .28, [(.25, .60, .95), (.30, .85, .65)][i // 2], i == 1)
    for i in range(3):
        p = F(-.3 + i * .3, 1.4, -.16)
        if i == 1: shipbottle(R, p[0], 1.396, p[2], a)
        else: conch(R, p[0], 1.396, p[2], 1.5, SAND if i else (.90, .60, .52))
    R.solid(F(0, 0, -.18)[0], F(0, 0, -.18)[2], a, .76, .2, 0, 1.5)
    # เปลญวน
    pa, pb = at(-2.02, RR - .5), at(-2.66, RR - .5)
    A, B_ = (pa[0], 1.25, pa[1]), (pb[0], 1.25, pb[1])
    for p, t in ((A, -2.02), (B_, -2.66)):
        R.turn(p[0], 0, p[2], [(.14, 0), (.1, .1), (.06, .2), (.055, 1.2), (.08, 1.27), (1e-4, 1.36)], DRIFT, 8, 10); R.cyl(p[0], p[2], .1, 0, 1.36)
    d = vn(vs(B_, A)); side_ = vn(vx((0, 1, 0), d))
    def bed_(u, v):
        s = math.sin(u * math.pi); wide = .06 + .32 * s ** .6
        p = [mix(A[i], B_[i], u) for i in range(3)]; p[1] = 1.22 - .66 * s ** .8 + .16 * s * (v * 2 - 1) ** 2
        return tuple(p[i] + side_[i] * wide * (v * 2 - 1) for i in range(3))
    R.surf(bed_, 14 if hi else 7, 6 if hi else 3, lambda i, j: (.90, .84, .66) if j % 2 else (.20, .44, .62), 30, lambda c: (0, 1, 0), 60, uv=lambda u, v: (u * 2, v * .8))
    m = bed_(.3, .5); R.blob(I, (m[0], m[1] + .08, m[2]), (.2, .09, .17), CORAL, 30, 12, 8, .6)
    mm = bed_(.55, .5); R.cat(mm[0], mm[1] + .0, mm[2], 1.0, (.80, .80, .84))
    R.solid((A[0] + B_[0]) / 2, (A[2] + B_[2]) / 2, math.atan2(B_[2] - A[2], B_[0] - A[0]), .9, .34, 0, .75)
    # โต๊ะหอยมุกใหญ่
    x, z, a = at(2.3, RR - .95); R.round_table(x, z, .5, .6, DRIFT, DEEP); clam(R, x, .63, z, a)
    for i, t in enumerate((2.0, 2.62)): p = at(t, RR - 1.3); R.stool(p[0], p[1], .42, DRIFT, (.20, .46, .60))
    # ถัง คันเบ็ด ตะกร้าปลา สมอ
    x, z, a = at(-1.08, RR - .55); R.barrelr(x, z, 1.0)
    for i, dt in enumerate((-.09, .0, .11)):
        top = (x + dt * 2 - .1, 2.05 + .1 * i, z + dt + .05)
        R.path([(x + dt * .6, .45, z + dt * .3), (x + dt * 1.3 - .05, 1.3, z + dt * .7), top], .016 - .002 * i, HONEY, 8, 6)
        R.tube([top, (top[0] + .08, top[1] - .5, top[2] + .03), (top[0] + .09, top[1] - .8, top[2] + .03)], .0035, 3, (.9, .92, .95), 0)
        R.blob(I, (top[0] + .09, top[1] - .84, top[2] + .03), (.032, .05, .032), CORAL if i % 2 == 0 else (.96, .8, .3), 29, 8, 6, 1)
    x, z, a = at(-1.3, RR - .5); R.basket(x, 0, z, .27, .32)
    for i in range(4):
        fx_, fz = x + math.cos(i * 1.9) * .09, z + math.sin(i * 1.9) * .09
        R.blob(Fr(fx_, fz, i * 1.3), (0, .26 + .03 * i, 0), (.17, .04, .06), [(.62, .72, .84), (.90, .62, .42)][i % 2], 29, 12, 7, .9)
    R.cyl(x, z, .28, 0, .42)
    anchor(R, *at(.62, RR - .2))
    x, z, a = at(-.62, RR - .42); R.chest(x, z, a, .82, (.20, .32, .42), BRASS); p = Fr(x, z, a)(0, 0, 0); shipbottle(R, p[0], .545, p[2], a)
    x, z, a = at(2.95, RR - .5); R.barrelr(x, z, .8); R.candle(x, .535, z, .16)
    x, z, a = at(-2.95, RR - .48); R.sackr(x, z, .9)
    # สาหร่ายกับพวงหอยแขวน
    Rn = random.Random(9)
    for i, t in enumerate((-1.35, -.45, .5, 1.35, 2.6, -2.35)):
        x, z, _ = at(t, RR - .14); y = 2.24
        for j in range(3):
            xx, zz = x + math.cos(t) * (j - 1) * .12, z + math.sin(t) * (j - 1) * .12; L = Rn.uniform(.25, .55)
            R.tube([(xx, y + .03, zz), (xx * .995, y - L, zz * .995)], .004, 3, (.72, .62, .42), 0)
            for k in range(int(L / .13)):
                yy = y - .08 - k * .13
                if (j + k) % 3 == 0: shell(R, xx * .99, yy, zz * .99, .06, [SAND, CORAL, (.82, .72, .9)][k % 3], True)
                else: R.blob(I, (xx * (1 - .005 * k / 3), yy, zz * (1 - .005 * k / 3)), (.028, .034, .028), [(.30, .80, .84), (.90, .92, 1.0), (.96, .74, .34)][(j + k) % 3], 29, 8, 6, 1)
    for x, z, y, c, lc in ((-1.75, -.8, 2.2, (.45, .80, 1.0), (.45, .80, 1.25)), (1.8, -.6, 2.3, (.50, 1.0, .85), (.40, 1.05, .90)), (.0, .5, 2.55, FLAME, (1.15, .82, .52))):
        R.lantern_hang(x, y, z, domeY(math.hypot(x, z)) + .06, c); R.light(x, y - .05, z, lc, 2.0, 0, .85)
    R.light(1.8, 1.3, 2.3, (.6, .7, 1.1), 1.4, 0, .6)
    R.ring_rug(0, -.7, 1.45, [SAND, (.14, .34, .56), (.34, .66, .74), (.90, .90, .84), (.14, .34, .56), (.34, .66, .74)], .022, 40, petals=2)
    starfish(R, lambda a, b, o: (a, .024 + o, -.7 + b), 0, 0, 0, .3, (.96, .66, .34), .3)
    for i, (x, y, z, k, c) in enumerate(((-1.25, 2.55, 1.15, 1.25, (.55, .85, 1.0)), (1.3, 2.75, .9, 1.0, (1.0, .62, .85)), (.55, 2.95, -.9, .8, (.62, 1.0, .85)), (-1.9, 2.4, -1.6, .75, (.80, .66, 1.0)))):
        R.spin.append(dict(fn=lambda Q, x=x, y=y, z=z, k=k, c=c: jelly(Q, x, y, z, k, c), c=[x, y, z], ax=[0, 1, 0], w=.25 if i % 2 else -.2, bob=.14, ph=i * 1.7))
        R.glow(x, y, z, vm(c, .7), .9, .8); R.fx.append(['sparkle', x, y - .2, z, .4])
    R.fx.append(['dust', 0, 1.6, 0, 2.8])

def jelly(R, x, y, z, k, c):      # แมงกะพรุนเรืองแสงลอย
    R.turn(x, y, z, [(.17 * k, -.01), (.19 * k, .03 * k), (.16 * k, .11 * k), (.09 * k, .16 * k), (1e-4, .18 * k)], c, 31, 14)
    R.turn(x, y, z, [(1e-4, .04 * k), (.165 * k, -.008)], vm(c, .65), 31, 14)
    for i in range(12):
        a = i / 12 * TAU; q = .15 * k
        R.blob(I, (x + math.cos(a) * q * 1.12, y, z + math.sin(a) * q * 1.12), (.026 * k,) * 3, vm(c, 1.15), 31, 6, 4, 1)
    for i in range(7):
        a = i / 7 * TAU + .2; q = (.05 + .06 * (i % 2)) * k; L = (.32 + .14 * (i % 3)) * k
        pts = [(x + math.cos(a) * (q + .025 * math.sin(j * 1.9 + i)), y - L * j / 5 + .02, z + math.sin(a) * (q + .025 * math.sin(j * 1.9 + i))) for j in range(6)]
        R.tube(pts, lambda t: (.014 - .01 * t) * k, 4 if R.hi else 3, vm(c, .9), 31)

def shipbottle(R, x, y, z, a):
    F = Fr(x, z, a)
    for u in (-.07, .07): R.b(F, u - .015, u + .015, y, y + .035, -.05, .05, WALNUT, 8, .006)
    R.tube([F(-.15, y + .1, 0), F(.09, y + .1, 0), F(.13, y + .1, 0), F(.19, y + .1, 0)], lambda t: .075 if t < .4 else .045 if t < .7 else .026, 10 if R.hi else 6, (.62, .86, .92), 29, True)
    R.rod(F(.19, y + .1, 0), F(.215, y + .1, 0), .03, (.5, .32, .18), 8)
    R.b(F, -.08, .05, y + .165, y + .185, -.02, .02, (.56, .28, .14), 8, .006) if False else None
    for u, h in ((-.05, .11), (.02, .09)):
        R.rod(F(u, y + .17, 0), F(u, y + .17 + h, 0), .004, WALNUT, 8, 3)
        R.quad([F(u + .004, y + .19, -.004), F(u + .06, y + .2, -.004), F(u + .004, y + .17 + h, -.004)], vs(F(0, 0, -1), F(0, 0, 0)), (.96, .93, .84), 0)

def anchor(R, x, z, a):
    F = Fr(x, z, a); c = (.30, .30, .36)
    R.rod(F(0, .14, -.02), F(0, 1.25, .08), .045, c, 13, 9)
    R.path([F(-.36, .48, 0), F(-.28, .2, -.04), F(0, .08, -.06), F(.28, .2, -.04), F(.36, .48, 0)], .045, c, 13, 8)
    for sx in (-1, 1): R.blob(F, (sx * .37, .52, 0), (.085, .08, .035), c, 13, 8, 5, 1)
    R.rod(F(-.24, 1.02, .05), F(.24, 1.02, .05), .03, DRIFT)
    R.tube([F(math.cos(i / 12 * TAU) * .09, 1.33 + math.sin(i / 12 * TAU) * .09, .08) for i in range(13)], .022, 6, c, 13)
    R.cyl(F(0, 0, -.03)[0], F(0, 0, -.03)[2], .2, 0, 1.3)
