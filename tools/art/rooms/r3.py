# ห้อง 3: โรงตีเหล็กอักขระ — เตาถ่านแดง ทั่ง ราวดาบคทา แผ่นรูน หุ่นเกราะ หินลับ
from rcot import eyes_rect
from rk import *
W, D, H = 8.0, 7.0, 3.6
def eyes(): return eyes_rect(W, D, H)
STN, RUNE, EMB, STEEL = (.56, .54, .56), (.35, .85, 1.0), (1.0, .44, .08), (.74, .76, .82)

def sword(R, F, u, y, L=1.1, o=.1, hilt=BRASS):      # ดาบปลายลง แขวนหน้าผนัง F(a, y, out)
    R.hexa(lambda a, b, c: F(u + (a - .5) * .085 * (min(1, b * 5) * .7 + .3), y - L + b * (L - .26), o - .012 + c * .024), .008, 13, STEEL)
    R.b(F, u - .14, u + .14, y - .275, y - .22, o - .026, o + .026, hilt, 13, .012)
    R.rod(F(u, y - .22, o), F(u, y - .03, o), .024, (.30, .14, .10), 30, 8)
    R.blob(F, (u, y, o), (.042, .042, .03), hilt, 13, 8, 5, 1)

def staff(R, F, u, y0, L, o, col, gem):
    R.path([F(u, y0, o), F(u + .015, y0 + L * .4, o), F(u - .01, y0 + L * .75, o), F(u, y0 + L, o)], .028, col, 8, 7)
    top = F(u, y0 + L, o)
    for sg in (-1, 1): R.path([F(u, y0 + L - .04, o), F(u + sg * .075, y0 + L + .06, o), F(u + sg * .045, y0 + L + .17, o)], .016, col, 8, 5)
    R.crystal(top[0], top[1] + .02, top[2], .04, .17, gem)

def anvil(R, x, z, a):
    F = Fr(x, z, a)
    R.turn(x, 0, z, [(.33, 0), (.29, .08), (.27, .44), (.29, .48)], (.40, .25, .14), 22 if False else 8, 14); R.disc(x, .48, z, .29, (.66, .48, .28), 8, 14)
    for q in (.1, .38): R.turn(x, 0, z, [(.285, q - .025), (.30, q), (.282, q + .025)], IRON2, 13, 14)
    iron = (.24, .23, .27)
    R.b(F, -.2, .2, .478, .56, -.13, .13, iron, 13, .025)
    R.b(F, -.12, .12, .55, .70, -.08, .08, iron, 13, .03)
    R.b(F, -.27, .25, .69, .83, -.13, .13, iron, 13, .03)
    n = 12 if R.hi else 7
    tip = F(-.55, .80, 0)
    ring = [F(-.265, .76 + math.cos(i / n * TAU) * .065, math.sin(i / n * TAU) * .11) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n; a_ = (i + .5) / n * TAU; R.poly([ring[i], ring[j], tip], vs(F(-.4, math.cos(a_), math.sin(a_)), F(0, 0, 0)), 13, iron, None, 40)
    # ดาบบนทั่ง เรืองร้อน
    R.b(F, -.18, .22, .828, .852, -.03, .03, (1.0, .52, .14), 31, .006)
    R.b(F, .22, .27, .826, .866, -.06, .06, BRASS, 13, .008); R.rod(F(.26, .846, 0), F(.40, .846, 0), .018, (.3, .14, .1), 30)
    # ค้อนพิง
    R.rod(F(.38, .02, -.16), F(.30, .66, -.135), .026, HONEY, 8, 8)
    R.b(F, .2, .42, .62, .74, -.2, -.085, (.3, .29, .33), 13, .02)
    R.fx.append(['sparkle', x, .9, z, .3])
    R.cyl(x, z, .34, 0, .83)

def forge(R, x, z0):      # เตาหลอมชิดผนังหลัง มีปล่องดูดควัน
    F = Fr(x, z0, 0); d = 1.05; k = 1.1
    Ff = lambda u, y, o: F(u, y, -d - o)
    hole = dict(x=0, y=.1, w=.8, h=.55, k=.6)
    wall(R, Ff, -k, k, 0, .84, [hole], 20, vm(STN, .75), .5, xs=(-.6, .6))
    if R.hi: courses(R, Ff, -k, k, 0, .82, [hole], .03, STN, .2, .36, pad=.09); arch_stones(R, lambda u, y, o: F(u, y, -d - .035 - o), hole, .13, .05)
    for sx in (-1, 1): R.quad([F(sx * k, 0, -d), F(sx * k, 0, 0), F(sx * k, .84, 0), F(sx * k, .84, -d)], vs(F(sx, 0, 0), F(0, 0, 0)), STN, 2, [(0, 0), (d, 0), (d, .84), (0, .84)])
    R.quad([F(-.4, .1, -d + .5), F(.4, .1, -d + .5), F(.4, .7, -d + .5), F(-.4, .7, -d + .5)], (0, 0, -1), (.1, .06, .05), 20)
    R.quad([F(-.4, .1, -d + .5), F(.4, .1, -d + .5), F(.4, .1, -d), F(-.4, .1, -d)], (0, 1, 0), (.14, .1, .09), 20)
    for i in range(5): R.blob(F, (-.24 + i * .12, .14, -d + .3 + .05 * (i % 2)), (.075, .05, .065), (.16, .13, .13), 20, 7, 4, .8)
    # ขอบอ่างถ่าน
    for u0, u1, v0, v1 in ((-k - .06, k + .06, -d - .08, -d + .14), (-k - .06, -k + .18, -d + .14, .02), (k - .18, k + .06, -d + .14, .02), (-k + .18, k - .18, -.2, .02)):
        R.b(F, u0, u1, .84, .99, v0, v1, (.62, .58, .56), 20, .03)
    R.quad([F(-k + .15, .88, -d + .1), F(k - .15, .88, -d + .1), F(k - .15, .88, -.16), F(-k + .15, .88, -.16)], (0, 1, 0), (.55, .16, .04), 10)
    Rn = random.Random(4)
    for i in range(60 if R.hi else 20):
        u, v = Rn.uniform(-.8, .8), Rn.uniform(-.86, -.28); q = math.exp(-((u / .5) ** 2 + ((v + .57) / .3) ** 2)); hot = Rn.random() < .25 + q * .5
        R.blob(F, (u, .905 + q * .07, v), (Rn.uniform(.05, .085), .042, Rn.uniform(.05, .08)), (1.0, .45 + .3 * q, .10) if hot else (.14, .11, .11), 10 if hot else 20, 7, 4, .8)
    # ปล่องดูดควันทองแดงดำ
    hood = lambda y, t: [(-k * t, y, -d * t), (k * t, y, -d * t)]
    for i, (y0, t0, y1, t1) in enumerate(((1.95, 1.05, 2.2, 1.0), (2.2, 1.0, 3.0, .48), (3.0, .48, H + .02, .44))):
        c = [(.50, .26, .16), (.30, .27, .30), (.34, .30, .34)][i]
        R.quad([F(-k * t0, y0, -d * t0), F(k * t0, y0, -d * t0), F(k * t1, y1, -d * t1), F(-k * t1, y1, -d * t1)], (0, .4, -1), c, 13)
        for sx in (-1, 1): R.quad([F(sx * k * t0, y0, -d * t0), F(sx * k * t1, y1, -d * t1), F(sx * k * t1, y1, 0), F(sx * k * t0, y0, 0)], vs(F(sx, .3, 0), F(0, 0, 0)), vm(c, .8), 13)
    R.quad([F(-k * 1.05, 1.95, -d * 1.05), F(k * 1.05, 1.95, -d * 1.05), F(k * 1.05, 1.95, 0), F(-k * 1.05, 1.95, 0)], (0, -1, 0), (.12, .09, .08), 13)
    R.sweep([F(-k * 1.07, 2.2, 0), F(-k * 1.03, 2.2, -d * 1.02), F(k * 1.03, 2.2, -d * 1.02), F(k * 1.07, 2.2, 0)], .08, .05, BRASS, 13, (0, 1, 0), False, 0)
    for i in range(3): R.rune(Fr(x, z0 - d * 1.05 - .03, 0), -.6 + i * .6, 2.075, 0, .9, RUNE, 11 + i)
    for sx in (-1, 1): R.rod(F(sx * (k + .02), .98, -d - .03), F(sx * (k + .02), 1.97, -d - .03), .032, IRON2, 13, 7)
    X, _, Z = F(0, 0, -.55); R.flame(X - .18, .94, Z, .34); R.flame(X + .22, .93, Z - .05, .27); R.flame(X, .96, Z + .08, .42)
    X, _, Z = F(0, 0, -d - .15); R.light(X, 1.45, Z, (1.7, .66, .2), 2.6, 1, 1.3)
    R.solid(x, z0 - d / 2, 0, k + .08, d / 2 + .08, 0, 1.0); R.solid(x, z0 - d / 2, 0, k + .06, d / 2 + .06, 1.95, H)
    R.fx.append(['smoke', x, 1.3, z0 - .55, .45])

def bellows(R, x, z, a):
    F = Fr(x, z, a)
    for sz in (-1, 1): R.rod(F(sz * .2, 0, .1), F(sz * .2, .55, .1), .04, WALNUT, 8, 7)
    def pear(y, k=1.0): return [F(math.cos(i / 16 * TAU) * .3 * k * (.6 + .4 * (1 - math.cos(i / 16 * TAU)) / 2 + .2), y, math.sin(i / 16 * TAU) * .24 * k * (.75 + .25 * math.cos(i / 16 * TAU) * -1)) for i in range(16)]
    lv = [(.55, 1.0, HONEY, 8), (.61, 1.0, HONEY, 8), (.66, .82, (.42, .2, .14), 30), (.71, .98, (.5, .24, .16), 30), (.76, .82, (.42, .2, .14), 30), (.81, 1.0, HONEY, 8), (.87, 1.0, HONEY, 8)]
    for (y0, k0, c, m), (y1, k1, *_) in zip(lv, lv[1:]):
        A, B_ = pear(y0, k0), pear(y1, k1)
        for i in range(16):
            j = (i + 1) % 16; R.quad([A[i], A[j], B_[j], B_[i]], vs(F(math.cos((i + .5) / 16 * TAU), 0, math.sin((i + .5) / 16 * TAU)), F(0, 0, 0)), c, m)
    R.quad(pear(.87), (0, 1, 0), vm(HONEY, 1.15), 8)
    R.rod(F(-.25, .68, 0), F(-.55, .78, 0), .032, BRASS, 13, 8)
    R.rod(F(.3, .86, 0), F(.55, 1.02, 0), .024, WALNUT, 8, 7)
    R.solid(x, z, a, .36, .26, 0, .88)

def armor(R, x, z, a):
    F = Fr(x, z, a); st = (.66, .68, .76)
    R.turn(x, 0, z, [(.3, 0), (.27, .07), (.06, .1), (.045, .7)], WALNUT, 8, 12)
    for sx in (-1, 1):
        R.path([F(sx * .12, .09, 0), F(sx * .11, .5, -.01), F(sx * .1, .78, 0)], .07, st, 13, 9)
        R.blob(F, (sx * .11, .47, -.04), (.08, .075, .08), BRASS, 13, 9, 6, 1)
        R.blob(F, (sx * .12, .11, -.06), (.085, .055, .14), vm(st, .8), 13, 10, 6, .8)
        R.blob(F, (sx * .29, 1.38, 0), (.14, .11, .13), st, 13, 12, 7, .9)
        R.path([F(sx * .3, 1.34, 0), F(sx * .36, 1.08, -.01), F(sx * .34, .86, -.06)], .055, vm(st, .92), 13, 8)
        R.blob(F, (sx * .34, .82, -.07), (.065, .075, .065), vm(st, .75), 13, 8, 5, 1)
    R.turn(x, 0, z, [(.24, .74), (.19, .88), (.16, .96)], vm(st, .85), 13, 14)
    R.turn(x, 0, z, [(.17, .93), (.185, .98), (.17, 1.0)], BRASS, 13, 14)
    R.blob(F, (0, 1.2, 0), (.245, .26, .16), st, 13, 16, 10, .8)
    R.crystal(*F(0, 1.18, -.19), .035, .11, RUNE)
    R.turn(x, 0, z, [(.09, 1.42), (.075, 1.49)], vm(st, .8), 13, 10)
    R.blob(F, (0, 1.63, 0), (.14, .16, .15), st, 13, 14, 9, .9)
    R.b(F, -.09, .09, 1.615, 1.645, -.165, -.13, (.08, .06, .08), 0, 0)
    R.path([F(0, 1.77, .06), F(0, 1.90, .02), F(0, 1.88, -.09), F(0, 1.80, -.15)], .032, (.68, .14, .14), 30, 8)
    R.cyl(x, z, .32, 0, 1.75)

def grind(R, x, z, a):
    F = Fr(x, z, a)
    for sx in (-1, 1):
        for sz in (-1, 1): R.rod(F(sx * .26, 0, sz * .26), F(sx * .14, .62, sz * .04), .035, WALNUT, 8, 7)
        R.rod(F(sx * .2, .25, -.16), F(sx * .2, .25, .16), .022, WALNUT)
    n = 22 if R.hi else 12; r = .34
    for sx in (-1, 1):
        R.quad([F(sx * .07, .68 + math.sin(i / n * TAU) * r, math.cos(i / n * TAU) * r) for i in range(n)], vs(F(sx, 0, 0), F(0, 0, 0)), (.70, .66, .60), 20)
    for i in range(n):
        p, q = i / n * TAU, (i + 1) / n * TAU
        R.quad([F(-.07, .68 + math.sin(p) * r, math.cos(p) * r), F(.07, .68 + math.sin(p) * r, math.cos(p) * r), F(.07, .68 + math.sin(q) * r, math.cos(q) * r), F(-.07, .68 + math.sin(q) * r, math.cos(q) * r)], vs(F(0, math.sin((p + q) / 2), math.cos((p + q) / 2)), F(0, 0, 0)), (.62, .58, .52), 20)
    R.rod(F(-.2, .68, 0), F(.2, .68, 0), .028, IRON2, 13, 8)
    R.rod(F(.19, .68, 0), F(.19, .82, .06), .018, IRON2, 13); R.rod(F(.19, .82, .06), F(.3, .82, .06), .024, HONEY, 8, 8)
    R.b(F, -.16, .16, .18, .3, -.2, .2, vm(HONEY, .8), 8, .02); R.quad([F(-.12, .302, -.16), F(.12, .302, -.16), F(.12, .302, .16), F(-.12, .302, .16)], (0, 1, 0), (.3, .5, .65), 29) if False else None
    R.solid(x, z, a, .3, .38, 0, 1.0)

def plate(R, F, u, y, w, h, seed, col=(.34, .34, .40)):      # แผ่นหินสลักอักขระบนผนัง
    R.b(F, u - w / 2, u + w / 2, y - h / 2, y + h / 2, -.01, .06, col, 20, .035, ('z-',))
    G = lambda a, b, c: F(a, b, .078)
    loop = [(u - w / 2 + .05, y - h / 2 + .05), (u + w / 2 - .05, y - h / 2 + .05), (u + w / 2 - .05, y + h / 2 - .05), (u - w / 2 + .05, y + h / 2 - .05)]
    for p, q in zip(loop, loop[1:] + loop[:1]):
        dx, dy = q[0] - p[0], q[1] - p[1]; l = math.hypot(dx, dy); px, py = -dy / l * .012, dx / l * .012
        R.quad([F(p[0], p[1], .078), F(q[0], q[1], .078), F(q[0] + px, q[1] + py, .078), F(p[0] + px, p[1] + py, .078)], vs(F(0, 0, 1), F(0, 0, 0)), RUNE, 31)
    n = max(1, int(h / .28))
    for i in range(n):
        yy = y - h / 2 + h * (i + .5) / n; yw, zz = F(u, yy, .078), 0
        R.quad_ = None
        Rn = random.Random(seed * 7 + i); G = lambda a, b, c: F(2 * u - a, b, -c)
        R.rune(G, u, yy, -.078, 1.05, RUNE, seed * 7 + i)

def build(R):
    R.amb = [.55, .48, .46]; R.snd = 'forge'
    holes = dict(F=[dict(x=-2.5, y=1.3, w=.95, h=1.1, k=1), dict(x=2.5, y=1.3, w=.95, h=1.1, k=1)], R=[dict(x=-.2, y=1.7, w=1.0, h=1.05, k=1)])
    FF = R.rect_shell(W, D, H, (.56, .53, .55), 2 if not R.hi else 20, holes, doorcol=(.34, .20, .14))
    for side in ('F', 'R'):
        for h in holes[side]: R.window(FF[side], h, .3, (.24, .16, .12), sill=True)
    if R.hi:      # หินก่อเป็นก้อน ช่วงล่างและเสามุม
        for side, F in FF.items():
            span = W / 2 if side in 'BF' else D / 2
            hs = holes.get(side, []) + ([R.door_hole(0)] if side == 'F' else []) + ([dict(x=.0, y=0, w=2.4, h=3.6, k=0)] if side == 'B' else [])
            courses(R, F, -span, span, .02, 1.25, hs, .045, (.60, .57, .58), .31, .56, pad=.2)
            R.b(F, -span, -.75 if side == 'F' else span, 1.25, 1.34, -.01, .085, (.64, .60, .58), 20, .022, ('z-',))
            if side == 'F': R.b(F, .75, span, 1.25, 1.34, -.01, .085, (.64, .60, .58), 20, .022, ('z-',))
    for cx in (-1, 1):
        for cz in (-1, 1):
            for i in range(10 if R.hi else 3):
                n = 10 if R.hi else 3; y0, y1 = H * i / n, H * (i + 1) / n; a, b = (.3, .2) if i % 2 else (.2, .3)
                R.b(lambda u, v, w: (cx * (W / 2 - u), v, cz * (D / 2 - w)), -.01, a, y0 + .008, y1 - .008, -.01, b, vm((.66, .62, .60), .86 + .2 * (i % 3) / 2), 20, .03)
    for i in range(10):
        for j in range(8):
            a, b, c, d = -W / 2 + W * i / 10, -W / 2 + W * (i + 1) / 10, -D / 2 + D * j / 8, -D / 2 + D * (j + 1) / 8
            R.quad([(a + .012, 0, c + .012), (b - .012, 0, c + .012), (b - .012, 0, d - .012), (a + .012, 0, d - .012)], (0, 1, 0), vm((.50, .46, .44), .8 + .34 * ((i * 7 + j * 5) % 9) / 8), 20)
    R.quad([(-W / 2 - .03, -.016, -D / 2 - .03), (W / 2 + .03, -.016, -D / 2 - .03), (W / 2 + .03, -.016, D / 2 + .03), (-W / 2 - .03, -.016, D / 2 + .03)], (0, 1, 0), (.2, .17, .16), 20)
    R.plane(-W / 2, W / 2, -D / 2, D / 2, H + .012, (.36, .24, .16), 8)
    R.beams(W, D, H, 4, (.22, .13, .08), 'x')
    for z in (-1.75, 1.75): R.b(lambda a, b, c: (a, b, c), -.12, .12, H - .32, H - .15, z - .3, z + .3, (.26, .16, .10), 8, .03) if False else None
    R.ceil = [[-W / 2, W / 2, -D / 2, D / 2, H - .22]]
    forge(R, .55, D / 2)
    bellows(R, 2.35, 2.55, 0)
    anvil(R, .15, .95, .25)
    # ถังน้ำชุบ
    R.barrelr(-1.05, 1.95, .95); R.disc(-1.05, .62, 1.95, .17, (.35, .62, .80), 29, 14); R.fx.append(['smoke', -1.05, .75, 1.95, .15])
    # ราวดาบคทา ผนังซ้าย
    FL = FF['L']
    for y in (.95, 2.2): R.b(FL, -1.95, .75, y - .06, y + .06, -.01, .09, WALNUT, 8, .022, ('z-',))
    for i, (u, L) in enumerate(((-1.65, 1.35), (-1.2, 1.15), (-.75, 1.45), (-.3, 1.2))):
        sword(R, FL, u, 2.42, L, .125, BRASS if i % 2 == 0 else STEEL)
    for u, c, g in ((.12, (.5, .3, .15), RUNE), (.45, (.3, .18, .12), (.8, .45, 1.0))): staff(R, FL, u, .75, 1.55, .14, c, g)
    R.solid(-W / 2 + .1, -.6, 0, .12, 1.4, .6, 2.6)
    # คทาตั้งในถัง
    R.barrelr(-3.55, 1.5, .8)
    for i, (dx, dz, g) in enumerate(((-.07, .03, (1.0, .6, .25)), (.08, -.04, RUNE), (.0, .09, (.5, 1.0, .5)))):
        G = lambda a, y, o, dx=dx, dz=dz: (-3.55 + a + dx * (y / 1.2), y, 1.5 + dz * (y / 1.2))
        staff(R, G, 0, .3, 1.15 + .15 * i, 0, (.45, .28, .16), g)
    # แผ่นรูน
    plate(R, FF['B'], -2.85, 2.0, .62, 1.5, 3); plate(R, FF['B'], -1.9, 2.0, .62, 1.5, 9)
    plate(R, FF['R'], 1.9, 1.95, .75, 1.6, 5)
    # โต๊ะสลักรูน
    R.table(-2.45, 2.95, 1.9, .72, .86, 0, (.40, .25, .14))
    for i, u in enumerate((-.66, -.22, .2)):
        R.b(lambda a, b, c: (a, b, c), -2.45 + u - .15, -2.45 + u + .15, .858, .92, 2.78, 3.12, (.38, .38, .44), 20, .025)
        R.rune(lambda a, y, z, u=u: (a, .938, 2.95 + (y - .935) * 1.0), -2.45 + u, .935, 0, 1.2, [RUNE, (1.0, .62, .2), (.7, .45, 1.0)][i], 30 + i)
    R.candle(-1.68, .86, 3.1, .18); R.rod((-2.1, .875, 2.72), (-1.8, .875, 2.8), .014, STEEL, 13); R.stool(-2.45, 2.2, .5, WALNUT, (.45, .2, .12))
    for u in (-3.05, -2.35): R.basket(u, 0, 3.05, .24, .28)
    armor(R, 3.35, -2.1, -.95 + math.pi / 2 + math.pi / 2 - math.pi)
    armor(R, -3.4, -2.85, math.pi * .78)
    grind(R, 2.7, .25, .15)
    # โต๊ะเครื่องมือผนังขวา
    R.table(3.5, 1.55, 1.3, .66, .84, -math.pi / 2, (.46, .30, .17))
    for i, z in enumerate((1.1, 1.35, 1.62)):
        R.rod((3.25, .862, z), (3.68, .862, z + .08), .016, HONEY); R.b(lambda a, b, c: (a, b, c), 3.2, 3.3, .838, .915, z - .06, z + .06, (.3, .29, .33), 13, .014)
    R.lantern_hang(3.45, 1.075, 2.0, 1.1) if False else R.candle(3.6, .84, 2.02, .16)
    F = FF['R']
    R.rod(F(.6, 2.35, .08), F(2.3, 2.35, .08), .02, IRON2, 13, 6) if False else None
    for i, x in enumerate((-2.7, -2.25, -1.8)):      # โซ่กับตะขอ
        n = 7 + i % 2 * 2
        for k in range(n):
            y = H - .2 - k * .085; a = math.pi / 2 * (k % 2)
            R.tube([(x + math.cos(t / 8 * TAU) * .032 * math.cos(a), y + math.sin(t / 8 * TAU) * .055, -.9 + math.cos(t / 8 * TAU) * .032 * math.sin(a)) for t in range(9 if R.hi else 5)] if R.hi else [(x, y + .05, -.9), (x, y - .05, -.9)], .009, 4 if R.hi else 3, IRON2, 13)
        y = H - .2 - n * .085
        R.path([(x, y + .05, -.9), (x, y - .08, -.9), (x + .06, y - .12, -.9), (x + .1, y - .06, -.9)], .014, IRON2, 13, 6)
    # พรมหนังกับถังถ่าน
    R.basket(2.45, 0, 1.55, .3, .34, (.45, .3, .16))
    for i in range(14 if R.hi else 6): R.blob(lambda a, b, c: (a, b, c), (2.45 + math.cos(i * 2.4) * .03 * (i % 6), .24 + .018 * (i % 4), 1.55 + math.sin(i * 2.4) * .03 * (i % 6)), (.07, .055, .065), (.13, .11, .12), 20, 7, 4, .7)
    R.cyl(2.45, 1.55, .32, 0, .42)
    R.ring_rug(0, -2.3, .8, [(.45, .18, .12), (.75, .55, .25), (.25, .28, .40), (.45, .18, .12)], .02, 24, 1.3, .85)
    # คบไฟ
    for side, u in (('F', -1.25), ('F', 1.25), ('L', 1.8)):
        F = FF[side]; R.path([F(u, 1.75, -.01), F(u, 1.82, .12), F(u, 2.02, .16)], .022, IRON2, 13, 6); R.turn(F(u, 0, .16)[0], 2.0, F(u, 0, .16)[2], [(.025, 0), (.065, .09), (.055, .1)], IRON2, 13, 9)
        X, _, Z = F(u, 0, .16); R.flame(X, 2.09, Z, .2); R.blob(lambda a, b, c: (a, b, c), (X, 2.12, Z), (.035, .055, .035), (1.0, .55, .12), 10, 7, 5, 1)
        R.glow(X, 2.2, Z, (1.3, .7, .3), 1.3, .8)
    R.light(0, 2.7, -.6, (.95, .72, .52), 2.6, 0, .6)
    R.light(-2.45, 1.45, 2.6, (.35, .75, 1.2), 1.4, 0, 1.0)
    X = FF['F'](-1.25, 2.2, .4); R.light(X[0], X[1], X[2], (1.3, .66, .28), 1.5, 1, .3)
    X = FF['F'](1.25, 2.2, .4); R.light(X[0], X[1], X[2], (1.3, .66, .28), 1.5, 1, .3)
    R.fx.append(['rune', -2.4, 2.0, 3.2, .8])
    # โล่ เกือกม้า แท่งโลหะ ลังผลึก วงอักขระบนพื้น
    def shield(F, u, y, r, c1, c2, seed):
        n = 20 if R.hi else 10
        for q0, q1, o0, o1, c, m in ((r, r * .84, .05, .085, (.62, .60, .66), 13), (r * .84, r * .45, .085, .11, c1, 30), (r * .45, 1e-3, .11, .125, c2, 30)):
            for i in range(n):
                a, b = i / n * TAU, (i + 1) / n * TAU; P = lambda t, q, o: F(u + math.cos(t) * q, y + math.sin(t) * q, o)
                R.quad([P(a, q0, o0), P(b, q0, o0), P(b, q1, o1), P(a, q1, o1)] if q1 > .01 else [P(a, q0, o0), P(b, q0, o0), P(0, 0, o1)], vs(F(0, 0, 1), F(0, 0, 0)), vm(c, .9 + .2 * ((i // (n // 4)) % 2)), m)
        for i in range(n):
            a, b = i / n * TAU, (i + 1) / n * TAU; P = lambda t, o: F(u + math.cos(t) * r, y + math.sin(t) * r, o)
            R.quad([P(a, -.01), P(b, -.01), P(b, .05), P(a, .05)], vs(F(math.cos(a), math.sin(a), 0), F(0, 0, 0)), (.4, .38, .42), 13)
        R.blob(F, (u, y, .13), (r * .14, r * .14, .045), BRASS, 13, 10, 6, 1)
    shield(FF['F'], -1.25 - .0, 1.2, .3, (.55, .14, .14), (.90, .72, .30), 1) if False else None
    shield(FF['F'], 1.65, 1.0, .34, (.16, .28, .50), (.90, .72, .30), 2) if False else None
    shield(FF['B'], 2.65, 2.45, .42, (.55, .14, .14), (.90, .72, .30), 1)
    shield(FF['B'], 3.45, 1.8, .34, (.16, .30, .52), (.82, .82, .9), 2)
    shield(FF['L'], 2.45, 2.35, .4, (.18, .40, .24), (.90, .72, .30), 3)
    for i in range(7 if R.hi else 5):      # เกือกม้า
        u = -3.0 + i * .3 + (0 if i < 7 else 0); y = 2.55 + .05 * (i % 2); F = FF['R']
        R.path([F(u + math.cos(t) * .085, y + math.sin(t) * .1, .03) for t in [(-.3 + 3.74 * k / 8) for k in range(9)]], .02, (.34, .32, .36), 13, 5)
        R.rod(F(u, y + .1, -.01), F(u, y + .1, .05), .012, IRON2, 13)
    for row, n in enumerate((4, 3, 2)):
        for i in range(n):
            x = 1.35 + i * .2 + row * .1; y = .0 + row * .085
            R.hexa(lambda u, v, w: (x + (u - .5) * (.18 - .04 * v), y + v * .085, 3.05 + (w - .5) * (.34 - .05 * v)), .012, 13, [(.95, .68, .26), (.74, .76, .82), (.86, .48, .28)][(row + i) % 3], ('y-',) if row == 0 else ())
    R.solid(1.66, 3.05, 0, .42, .2, 0, .26)
    crate(R, R.P, -3.45, -.4, .6, .5, .15)
    for i in range(7): R.crystal(-3.45 + math.cos(i * 2.4) * .16 * (i % 3) / 2, .47, -.4 + math.sin(i * 2.4) * .16 * (i % 3) / 2, .05, .17 + .03 * (i % 3), [RUNE, (.75, .45, 1.0), (.45, 1.0, .65)][i % 3], (math.cos(i) * .05, math.sin(i) * .05))
    R.glow(-3.45, .9, -.4, (.5, .7, 1.1), .8, .8)
    n = 32 if R.hi else 16
    for r0, r1 in ((.95, .985), (.70, .72)):
        for i in range(n):
            a, b = i / n * TAU, (i + 1) / n * TAU; P = lambda t, q: (.15 + math.cos(t) * q, .02, -.4 + math.sin(t) * q)
            R.quad([P(a, r0), P(b, r0), P(b, r1), P(a, r1)], (0, 1, 0), (.20, .55, .75), 31)
    for i in range(8):
        a = i / 8 * TAU; cx, cz = .15 + math.cos(a) * .835, -.4 + math.sin(a) * .835
        R.rune(lambda u, y, z, cx=cx, cz=cz: (cx + (u - cx), .02, cz + (y - .02)), cx, .02, 0, .75, (.25, .65, .85), 50 + i)
