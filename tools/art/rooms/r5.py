# ห้อง 5: หอดูดาว — ออร์เรอรีหมุน โดมดาวกลุ่มดาวเรืองแสง กล้องดูดาว แผนที่ พรมจักรราศี
import rshell
from rk import *

RR, WH, TOP = 4.05, 2.85, 4.65
NAVY, INDIGO, STAR, GOLDM = (.08, .11, .28), (.24, .24, .48), (1.0, .93, .62), (.84, .66, .30)
I = lambda a, b, c: (a, b, c)

def eyes():
    o = []
    for y in (.35, 1.0, 1.7, 2.4, 3.2):
        for r, n in ((0, 1), (1.4, 8), (2.6, 14), (3.4, 20)):
            for i in range(n): a = i / n * TAU + .2; o.append((math.cos(a) * r, y, math.sin(a) * r))
    return o + [(0, 1.2, -4.1)]

NSEG = [40, 8]

def domeP(t, e, inset=.0):
    # วางบนผิวเหลี่ยมของโดมจริง (โทรศัพท์แบ่งหยาบ ดาวจึงต้องเกาะผิวเหลี่ยมไม่ใช่ผิวกลมในอุดมคติ)
    nu, nv = NSEG; u = (t / TAU) % 1.0 * nu; v = max(0, min(nv - 1e-6, e / (math.pi / 2) * nv)); i, j = int(u), int(v); fu, fv = u - i, v - j
    def c(i, j):
        a = i / nu * TAU; q = j / nv * math.pi / 2; r = RR * math.cos(q); return (math.sin(a) * r, WH + (TOP - WH) * math.sin(q), -math.cos(a) * r)
    p = [mix(mix(c(i, j)[k], c(i + 1, j)[k], fu), mix(c(i, j + 1)[k], c(i + 1, j + 1)[k], fu), fv) for k in range(3)]
    n = vn((p[0], (p[1] - WH) * 2, p[2])); return tuple(p[k] - n[k] * inset * .6 for k in range(3))

def stardot(R, t, e, s, col):
    p = domeP(t, e, .06); n = vn((-p[0], -(p[1] - WH) * 2, -p[2])); u = vn(vx(n, (0, 1, 0.01))); v = vx(n, u)
    pt = lambda a, q: tuple(p[i] + (u[i] * math.cos(a) + v[i] * math.sin(a)) * q for i in range(3))
    for k in range(4):
        a = k * math.pi / 2; R.quad([p, pt(a - .5, s * .3), pt(a, s), pt(a + .5, s * .3)], n, col, 31)

def constellations(R):
    NSEG[:] = (40, 8) if R.hi else (16, 3)
    Rn = random.Random(21)
    for k in range(9):
        t0, e0 = k / 9 * TAU + Rn.uniform(-.2, .2), Rn.uniform(.18, .95); pts = [(t0, e0)]
        for i in range(Rn.randrange(3, 6)): t, e = pts[-1]; pts.append((t + Rn.uniform(-.2, .28), max(.1, min(1.1, e + Rn.uniform(-.2, .2)))))
        for t, e in pts: stardot(R, t, e, Rn.uniform(.055, .085), STAR)
        for a, b in zip(pts, pts[1:]):
            m = 5; L = [domeP(mix(a[0], b[0], i / m), mix(a[1], b[1], i / m), .045) for i in range(m + 1)]
            R.tube(L, .006, 3, (.42, .62, 1.0), 31)
    for i in range(150 if R.hi else 50):
        stardot(R, Rn.uniform(0, TAU), math.asin(Rn.uniform(.08, .97)), Rn.uniform(.016, .032), STAR if i % 3 else (.65, .82, 1.0))

def arm(R, c, r, ang, y, size, col, moon=False, ring=False):
    x, z = c[0] + math.cos(ang) * r, c[1] + math.sin(ang) * r
    R.path([(c[0], y - .24, c[1]), (c[0] + math.cos(ang) * r * .6, y - .26, c[1] + math.sin(ang) * r * .6), (x, y - .23, z), (x, y - size, z)], .011, BRASS, 13, 6)
    R.turn(c[0], y - .275, c[1], [(.05, 0), (.062, .03), (.05, .065)], BRASS, 13, 12)
    R.blob(I, (x, y, z), (size, size, size), col, 29, 18, 12, 1)
    for k in (-.45, .25): R.turn(x, y, z, [(size * math.cos(k) + .004, size * math.sin(k) - .012), (size * math.cos(k + .12) + .008, size * math.sin(k + .12))], vm(col, 1.45), 29, 18)
    if ring: R.sweep([(x + math.cos(i / 20 * TAU) * size * 1.6, y + math.cos(i / 20 * TAU) * size * .4, z + math.sin(i / 20 * TAU) * size * 1.6) for i in range(21)], .035, .008, (.92, .80, .50), 13, (0, 1, 0), False, 0)
    if moon:
        mx, mz = x + .13, z + .05; R.rod((x, y - size * .7, z), (mx, y - .03, mz), .005, BRASS, 13, 4); R.blob(I, (mx, y, mz), (.032, .032, .032), (.86, .86, .9), 29, 10, 7, 1)

def orrery(R, x, z):
    R.turn(x, 0, z, [(.46, 0), (.44, .07), (.3, .1), (.1, .2), (.07, .55), (.13, .68), (.06, .8), (.04, 1.7)], (.34, .17, .12), 8, 16)
    R.turn(x, .1, z, [(.47, -.02), (.48, .02), (.44, .03)], BRASS, 13, 20)
    R.turn(x, .68, z, [(.135, -.02), (.15, 0), (.135, .02)], BRASS, 13, 16)
    R.rod((x, 1.68, z), (x, 2.35, z), .022, BRASS, 13, 8)
    R.blob(I, (x, 2.52, z), (.2, .2, .2), (1.0, .76, .24), 31, 22, 14, 1)
    for i in range(10):
        a = i / 10 * TAU; R.tube([(x + math.cos(a) * .22, 2.52 + math.sin(a) * .22, z), (x + math.cos(a) * .31, 2.52 + math.sin(a) * .31, z)], lambda t: .018 * (1 - .9 * t), 4, (1.0, .84, .36), 31)
    R.cyl(x, z, .48, 0, 2.0)
    data = ((.36, 2.18, .045, (.70, .60, .52), 1.3, False, False), (.55, 2.34, .065, (.94, .68, .34), .9, False, False), (.76, 2.12, .075, (.26, .52, .86), .62, True, False), (.97, 2.42, .058, (.86, .34, .22), .48, False, False), (1.22, 2.22, .12, (.86, .66, .48), .3, False, False), (1.48, 2.46, .095, (.84, .74, .46), .2, False, True))
    for i, (r, y, s, col, w, moon, ring) in enumerate(data):
        a = i * 2.3
        R.spin.append(dict(fn=lambda Q, r=r, a=a, y=y, s=s, col=col, moon=moon, ring=ring: arm(Q, (x, z), r, a, y, s, col, moon, ring), c=[x, y, z], ax=[0, 1, 0], w=w * .6, bob=0, ph=0))
    R.glow(x, 2.3, z, (1.3, 1.0, .5), 1.8, .9)

def zodiac(R, x, z):
    R.ring_rug(x, z, 1.42, [GOLDM, NAVY, NAVY, GOLDM, (.24, .20, .48)], .022, 48)
    Rn = random.Random(5)
    for i in range(12):
        a = i / 12 * TAU; cx, cz = x + math.cos(a) * .99, z + math.sin(a) * .99
        def bar(p, q, w=.016):
            d = (q[0] - p[0], q[1] - p[1]); l = math.hypot(*d) or 1; n = (-d[1] / l * w, d[0] / l * w)
            R.quad([(cx + p[0] + n[0], .041, cz + p[1] + n[1]), (cx + q[0] + n[0], .041, cz + q[1] + n[1]), (cx + q[0] - n[0], .041, cz + q[1] - n[1]), (cx + p[0] - n[0], .041, cz + p[1] - n[1])], (0, 1, 0), (.96, .82, .42), 30)
        pts = [(Rn.uniform(-.12, .12), Rn.uniform(-.12, .12)) for _ in range(3)]
        bar(pts[0], pts[1]); bar(pts[1], pts[2], .014)
        for p in pts: R.disc(cx + p[0], .06, cz + p[1], .028, (1.0, .95, .72), 30, 6)
    for k in range(8):
        a = k / 8 * TAU; q = .56 if k % 2 == 0 else .3
        R.quad([(x, .041, z), (x + math.cos(a - .3) * .14, .041, z + math.sin(a - .3) * .14), (x + math.cos(a) * q, .041, z + math.sin(a) * q), (x + math.cos(a + .3) * .14, .041, z + math.sin(a + .3) * .14)], (0, 1, 0), (1.0, .80, .36) if k % 2 == 0 else (.62, .74, 1.0), 30)

def telescope(R, x, z, to):
    d = vn((to[0] - x, to[1] - 1.35, to[2] - z)); base = (x, 1.3, z)
    for i in range(3):
        a = i / 3 * TAU + .3; R.rod((x + math.cos(a) * .46, 0, z + math.sin(a) * .46), (x, 1.24, z), .032, (.34, .17, .12))
    R.blob(I, (x, 1.28, z), (.085, .085, .085), BRASS, 13, 12, 8, 1)
    p = lambda s: tuple(base[i] + d[i] * s + (.08 if i == 1 else 0) for i in range(3))
    R.rod(p(-.55), p(.35), .085, BRASS, 13, 14); R.rod(p(.3), p(.95), .115, (.20, .18, .40), 13, 14)
    for s, r in ((-.55, .095), (.33, .13), (.93, .128)): R.rod(p(s - .025), p(s + .025), r, BRASS, 13, 14)
    R.rod(p(-.75), p(-.52), .042, IRON2, 13, 10); R.blob(I, p(.99), (.095, .095, .095), (.55, .80, 1.0), 29, 14, 9, 1) if False else None
    R.cyl(x, z, .46, 0, 1.5)

def build(R):
    R.amb = [.52, .50, .62]; R.snd = 'clock'; hi = R.hi
    old = (rshell.RR, rshell.WH, rshell.TOP); rshell.RR, rshell.WH, rshell.TOP = RR, WH, TOP
    rshell.round_shell(R, INDIGO, NAVY, (.30, .17, .13), (.36, .24, .24), (.20, .22, .52), (.50, .50, .62), windows=(-1.62, 1.62, math.pi), winc=GOLDM, straw=False, dome_m=11, domec=(.06, .08, .22))
    at = rshell.at
    rshell.RR, rshell.WH, rshell.TOP = old
    R.Fw = lambda a, y, o: (math.sin(a / RR) * (RR - o), y, -math.cos(a / RR) * (RR - o))      # รัศมีของห้องนี้เอง
    R.ceil = [[-2.4, 2.4, -2.4, 2.4, 3.9], [-RR, -2.4, -RR, RR, 2.85], [2.4, RR, -RR, RR, 2.85], [-2.4, 2.4, -RR, -2.4, 2.85], [-2.4, 2.4, 2.4, RR, 2.85]]
    constellations(R)
    R.sweep([(math.sin(i / 40 * TAU) * (RR - .1), WH - .14, -math.cos(i / 40 * TAU) * (RR - .1)) for i in range(41)], .05, .04, BRASS, 13, (0, 1, 0), False, 0)
    orrery(R, 0, 1.1)
    zodiac(R, 0, -1.0)
    telescope(R, -2.45, .55, (-RR * .999, 3.2, .2))
    R.fx += [['sparkle', 0, 2.5, 1.1, 1.4], ['dust', 0, 2.6, 0, 2.8]]
    # ตู้หนังสือโค้งตามผนัง
    for t in (.78, -.82):
        x, z, a = at(t, RR - .06); R.bookcase(x, z, a, 1.3, 2.3, .34, (.30, .16, .12), 5)
        X, _, Z = Fr(x, z, a)(-.3, 0, -.19); globe_small(R, X, 2.4, Z)
        X, _, Z = Fr(x, z, a)(.3, 0, -.19); R.candle(X, 2.4, Z, .16)
    # โต๊ะแผนที่ดาว
    x, z, a = at(2.3, RR - .62); F = Fr(x, z, a)
    R.table(x, z, 1.7, .85, .8, a, (.44, .24, .14))
    X = lambda u, v: F(u, .822, v)
    R.quad([X(-.55, -.3), X(.3, -.33), X(.32, .28), X(-.52, .3)], (0, 1, 0), (.90, .82, .62), 0)
    Rn = random.Random(3)
    for i in range(12):
        p = X(Rn.uniform(-.46, .24), Rn.uniform(-.26, .22)); R.disc(p[0], .842, p[2], .018, (.24, .20, .44), 0, 6)
    for q in (.2,):
        R.sweep([F(-.1 + math.cos(i / 20 * TAU) * q, .84, math.sin(i / 20 * TAU) * q) for i in range(21)], .008, .006, (.45, .30, .20), 8, (0, 1, 0), False, 0, back=False)
    for k, u in enumerate((.52, .66)): R.rod(F(u, .84, -.3), F(u - .05, .84, .28), .032, (.90, .82, .62), 0, 9)
    X_ = F(.55, .8, .25); R.candle(X_[0], .822, X_[2], .18)
    globe_small(R, *[F(-.68, 0, .2)[0], .8, F(-.68, 0, .2)[2]], 1.4)
    R.chair(F(0, 0, -.75)[0], F(0, 0, -.75)[2], a + math.pi, (.34, .18, .12), (.24, .26, .56))
    # แผนภูมิบนผนัง
    Fw = R.Fw
    for t, seed in ((2.05, 1), (2.55, 2), (-2.3, 3)):
        chart(R, Fw, t * RR, 1.85, .78, seed)
    # เก้าอี้นอนดูดาว กองหนังสือ
    x, z, a = at(-2.28, RR - .75); R.armchair(x, z, a, (.20, .24, .54)); F = Fr(x, z, a); R.cushion(F(0, 0, -.02)[0], .47, F(0, 0, -.02)[2], (.92, .76, .34), .18, a, .065, False)
    x, z, a = at(-2.72, RR - .55); R.round_table(x, z, .3, .6, (.34, .18, .12)); R.openbook(x, .63, z, a, .95, (.16, .2, .46)); 
    x, z, a = at(-1.92, RR - .42)
    for i in range(6): R.book(x + .012 * (i % 3), i * .062, z, a + (i * .31) % .6 - .3, .26 - .01 * i, .34 - .012 * i, BOOKC[i % 8], .062)
    R.cyl(x, z, .2, 0, .36)
    x, z, a = at(1.95, RR - .38); R.chest(x, z, a, .8, (.24, .18, .36), GOLDM)
    x, z, a = at(1.2, RR - .45); R.barrelr(x, z, .72)
    for i in range(4): R.rod((x + math.cos(i * 1.6) * .08, .4, z + math.sin(i * 1.6) * .08), (x + math.cos(i * 1.6) * .17, 1.05 + .08 * i, z + math.sin(i * 1.6) * .17), .033, (.90, .82, .62), 0, 9)
    x, z, a = at(-.38, RR - .35); R.cushion(x, 0, z, (.22, .24, .54), .28, a, .1); R.cat(x, .19, z, a, (.20, .18, .26))
    R.cyl(x, z, .28, 0, .2)
    # ดวงดาวแขวน
    for i, (t, r, y, c) in enumerate(((-.5, 2.9, 2.55, STAR), (.45, 3.0, 2.35, (.65, .82, 1.0)), (2.75, 2.6, 2.7, STAR), (-2.7, 2.5, 2.6, (1.0, .7, .85)), (1.5, 3.0, 2.5, STAR))):
        px, pz = math.sin(t) * r, -math.cos(t) * r; top = WH + (TOP - WH) * math.sqrt(max(0, 1 - (r / RR) ** 2))
        R.rod((px, y + .1, pz), (px, top + .04, pz), .004, BRASS, 13, 3, False)
        hang_star(R, px, y, pz, .13, c, t)
    for x, z, y in ((-1.7, -1.5, 2.6), (1.75, -1.45, 2.6)):
        top = WH + (TOP - WH) * math.sqrt(max(0, 1 - (math.hypot(x, z) / RR) ** 2))
        R.lantern_hang(x, y, z, top + .04, (1.0, .80, .48)); R.light(x, y - .05, z, (1.1, .82, .52), 2.0, 0, .9)
    R.light(0, 2.5, 1.1, (1.15, .85, .40), 2.2, 0, .6)
    R.light(-3.0, 1.9, .4, (.45, .60, 1.2), 1.8, 0, .9)
    R.light(1.6, 1.4, 2.6, (.9, .6, .35), 1.3, 1, .7)

def globe_small(R, x, y, z, k=1.0):
    R.turn(x, y, z, [(.08 * k, 0), (.02 * k, .03 * k), (.015 * k, .06 * k)], BRASS, 13, 10)
    R.blob(I, (x, y + .16 * k, z), (.1 * k, .1 * k, .1 * k), (.18, .34, .64), 29, 14, 9, 1)
    R.sweep([(x + math.cos(i / 16 * TAU) * .12 * k, y + .16 * k + math.sin(i / 16 * TAU) * .12 * k, z) for i in range(17)], .012, .01, BRASS, 13, (0, 0, 1), False, 0)

def chart(R, F, u, y, w, seed):
    h = w * 1.25; n = vs(F(u, y, 1), F(u, y, 0)); Rn = random.Random(seed)
    G = lambda a, b, o: F(u + a, y + b, o)
    for i in range(3):
        a0, a1 = -w / 2 + w * i / 3, -w / 2 + w * (i + 1) / 3
        R.quad([G(a0, -h / 2, .045), G(a1, -h / 2, .045), G(a1, h / 2, .045), G(a0, h / 2, .045)], n, (.88, .80, .60), 0)
    for sg in (-1, 1):
        R.rod(G(-w / 2 - .06, sg * h / 2, .055), G(w / 2 + .06, sg * h / 2, .055), .026, (.34, .18, .12), 8, 8)
        for e in (-1, 1): R.rod(G(e * w * .4, sg * h / 2, -.06), G(e * w * .4, sg * h / 2, .05), .014, BRASS, 13, 5)
    def ring(q, wd):
        m = 20
        for i in range(m):
            a, b = i / m * TAU, (i + 1) / m * TAU
            R.quad([G(math.cos(a) * q, math.sin(a) * q, .063), G(math.cos(b) * q, math.sin(b) * q, .063), G(math.cos(b) * (q - wd), math.sin(b) * (q - wd), .063), G(math.cos(a) * (q - wd), math.sin(a) * (q - wd), .063)], n, (.24, .22, .46), 0)
    ring(w * .4, .02); ring(w * .24, .014)
    for i in range(7):
        a, q = Rn.uniform(0, TAU), Rn.uniform(.03, w * .38); s = Rn.uniform(.016, .03); px, py = math.cos(a) * q, math.sin(a) * q
        R.quad([G(px - s, py, .082), G(px, py - s, .082), G(px + s, py, .082), G(px, py + s, .082)], n, (.70, .30, .18) if i == 0 else (.14, .16, .38), 0)

def hang_star(R, x, y, z, r, c, a):
    F = Fr(x, z, a); pts = [(math.sin(i / 10 * TAU) * (r if i % 2 == 0 else r * .45), math.cos(i / 10 * TAU) * (r if i % 2 == 0 else r * .45)) for i in range(10)]
    for sg in (-1, 1):
        for i in range(10): R.quad([F(0, y, sg * r * .22), F(pts[i][0], y + pts[i][1], 0), F(pts[(i + 1) % 10][0], y + pts[(i + 1) % 10][1], 0)], vs(F(0, 0, sg), F(0, 0, 0)), c, 31)
