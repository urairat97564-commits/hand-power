# ชุดปั้นห้อง: พิกัดเกม (x, สูง, z) พื้น y = 0 · ห้องอยู่กลางจุดกำเนิด ประตูด้าน -z
import math, random
from m_lib import *

WHITE = (.90, .84, .72); DARK = (.17, .10, .065); HONEY = (.56, .36, .19); WALNUT = (.27, .15, .09)
BRASS = (.82, .60, .26); COPPER2 = (.80, .40, .22); IRON2 = (.17, .15, .17); WAX = (.95, .88, .70); FLAME = (1.0, .66, .26)
BOOKC = [(.55, .13, .12), (.13, .30, .40), (.20, .36, .18), (.62, .44, .14), (.34, .17, .42), (.72, .66, .50), (.40, .20, .10), (.10, .14, .30)]
LIQ = [(.20, .85, .55), (.90, .35, .75), (.30, .62, 1.0), (1.0, .72, .20), (.62, .35, 1.0), (.95, .30, .25), (.55, .90, .25)]
HERB = [(.30, .46, .16), (.44, .52, .22), (.55, .40, .20), (.50, .32, .55), (.66, .55, .24)]
DECK = {'B': 0.0, 'F': math.pi, 'R': -math.pi / 2, 'L': math.pi / 2}

def inw(F): return lambda a, y, z: F(a, y, -z)      # กรอบผนังห้อง (o เข้าห้อง) → กรอบชั้นวาง (หน้า = -z)

class Room(House):
    def __init__(s, P, seed=1):
        super().__init__(P, seed)
        s.lights, s.bake_l, s.fire, s.fx, s.ceil, s.spin, s.win = [], [], [], [], [], [], []
        s.door_pt, s.spawn, s.amb, s.snd = [0, 0, 0], [0, 0], [.6, .53, .48], 'fire'
    # ---------- ของใช้พื้นฐาน ----------
    def light(s, x, y, z, col, r, fl=0, bake=1.0):
        s.lights.append([x, y, z, *col, r, fl]); s.bake_l.append((x, y, z, col, r, bake))
    def glow(s, x, y, z, col, r, k=1.0): s.bake_l.append((x, y, z, col, r, k))      # แสงอบเฉยๆ (ไม่ส่งให้เกม)
    def flame(s, x, y, z, sz): s.fire.append([x, y, z, sz])
    def cyl(s, x, z, r, y0, y1, nc=False): s.P.cyl(x, z, r, y0, y1, nc)
    def solid(s, x, z, a, hx, hz, y0, y1, nc=False): s.P.box(x, z, a, hx, hz, y0, y1, nc)
    def b(s, F, x0, x1, y0, y1, z0, z1, col, m=8, c=.015, skip=(), jit=0, sm=35):
        s.box(F, x0, x1, y0, y1, z0, z1, c, m, col, skip, jit, sm=sm)
    def quad(s, pts, n, col, m=0, uv=None, sm=20): s.poly(pts, n, m, col, uv, sm)
    def surf(s, fn, nu, nv, col, m, nf, sm=60, uv=None, group=''):      # ผิวตาราง fn(u, v) · nf(จุด) = ทิศที่หันหน้า
        G = [[fn(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]
        for i in range(nu):
            for j in range(nv):
                q = [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]]
                c = tuple(sum(p[k] for p in q) / 4 for k in range(3))
                U = [uv(i / nu, j / nv), uv((i + 1) / nu, j / nv), uv((i + 1) / nu, (j + 1) / nv), uv(i / nu, (j + 1) / nv)] if uv else None
                cc = col(i, j) if callable(col) else col
                s.poly(q, nf(c), m, cc, U, sm, .45, group)
    def blob(s, F, c, r, col, m=0, n=10, k=6, p=.65, sm=70):      # ก้อนมน (หมอน ขนมปัง แมว กระสอบ)
        q = max(r)
        if q < .022: n, k = min(n, 6), min(k, 3)
        elif q < .06: n, k = min(n, 8), min(k, 5)
        elif q < .13: n, k = min(n, 11), min(k, 7)
        if not s.hi: n, k = max(5, n * 6 // 10), max(3, k * 3 // 5 if q >= .2 else k // 2)
        sp = lambda t, e: math.copysign(abs(t) ** e, t)
        def pt(i, j):
            a = i / n * TAU; t = -math.pi / 2 + j / k * math.pi; ct = sp(math.cos(t), p)
            return F(c[0] + r[0] * ct * sp(math.cos(a), p), c[1] + r[1] * sp(math.sin(t), p), c[2] + r[2] * ct * sp(math.sin(a), p))
        C = F(*c)
        for i in range(n):
            for j in range(k):
                q = [pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1)]
                g = tuple(sum(v[e] for v in q) / 4 - C[e] for e in range(3))
                s.poly(q, (g[0] / r[0], g[1] / r[1], g[2] / r[2]), m, col, None, sm)
    def turn(s, x, y, z, pr, col, m=0, n=10, sm=45):
        q = max(p[0] for p in pr)
        if q < .05: n = min(n, 8)
        if not s.hi:
            n = max(5, n * 6 // 10)
            if q < .09 and len(pr) > 4: pr = pr[::2] + ([pr[-1]] if len(pr) % 2 == 0 else [])
        s.lathe((x, y, z), pr, n, col, m, sm=sm)
    def disc(s, x, y, z, r, col, m=8, n=16, up=1):
        if not s.hi: n = max(6, n // 2)
        s.poly([(x + math.cos(i / n * TAU) * r, y, z + math.sin(i / n * TAU) * r) for i in range(n)], (0, up, 0), m, col, None, 20)
    def rod(s, p, q, r, col, m=8, n=6, cap=True):
        s.tube([p, q], r, n if s.hi else max(3, n - 2), col, m, cap)
    def path(s, pts, r, col, m=8, n=5):
        if not s.hi: pts = pts[::2] + ([pts[-1]] if len(pts) % 2 == 0 else [])
        s.tube(pts, r, n if s.hi else 3, col, m, True)

    # ---------- เปลวเทียน ตะเกียง ----------
    def candle(s, x, y, z, h=.16, r=.028, lit=True, holder=True):
        if holder: s.turn(x, y, z, [(1e-4, 0), (.06, .0), (.065, .018), (.03, .03)], BRASS, 13, 8); y += .025
        s.turn(x, y, z, [(r, -.004), (r * .95, h), (1e-4, h + .006)], WAX, 0, 7)
        if lit:
            s.blob(lambda a, b, c: (a, b, c), (x, y + h + .04, z), (.014, .032, .014), (1.0, .80, .42), 5, 6, 4, 1.0)
            s.flame(x, y + h + .015, z, .07)
    def lantern_hang(s, x, y, z, ytop, col=FLAME, k=1.0):
        s.rod((x, y + .17 * k, z), (x, ytop, z), .008, IRON2, 13, 4)
        s.turn(x, y, z, [(1e-4, .19 * k), (.13 * k, .11 * k), (.08 * k, .095 * k)], IRON2, 13, 8, 20)
        s.turn(x, y, z, [(.075 * k, .095 * k), (.11 * k, 0), (.075 * k, -.10 * k)], col, 5, 8)
        s.turn(x, y, z, [(.09 * k, -.10 * k), (.095 * k, -.13 * k), (1e-4, -.17 * k)], IRON2, 13, 8, 20)
        if s.hi:
            for i in range(4):
                c, sn = math.cos(i / 4 * TAU + .4), math.sin(i / 4 * TAU + .4)
                s.path([(x + c * r * k, y + q * k, z + sn * r * k) for r, q in ((.08, .097), (.117, 0), (.08, -.103))], .008, IRON2, 13, 4)
    def chandelier(s, x, y, z, ytop, r=.55, n=8):
        s.rod((x, y + .1, z), (x, ytop, z), .014, IRON2, 13, 5)
        m = 20 if s.hi else 10
        s.tube([(x + math.cos(i / m * TAU) * r, y, z + math.sin(i / m * TAU) * r) for i in range(m + 1)], .028, 5 if s.hi else 3, IRON2, 13)
        for i in range(4):
            a = i / 4 * TAU + .3; s.rod((x + math.cos(a) * r, y, z + math.sin(a) * r), (x, y + .45, z), .008, IRON2, 13, 4)
        for i in range(n):
            a = i / n * TAU; s.candle(x + math.cos(a) * r, y + .02, z + math.sin(a) * r, .13, .025, True, s.hi)
        s.turn(x, y + .4, z, [(1e-4, -.02), (.06, .03), (.02, .1), (1e-4, .12)], BRASS, 13)

    # ---------- โต๊ะ เก้าอี้ ----------
    def table(s, x, z, w, d, h=.76, a=0, col=HONEY, cloth=None, solid=True):
        F = Fr(x, z, a); k, j = w / 2, d / 2
        n = max(2, round(d / .22)) if s.hi else 1
        for i in range(n): s.b(F, -k, k, h - .06, h, -j + d * i / n + .003, -j + d * (i + 1) / n - .003, vm(col, .9 + .2 * ((i * 3) % 4) / 3), c=.014)
        for sx in (-1, 1):
            for sz in (-1, 1):
                px, pz = sx * (k - .09), sz * (j - .09)
                if s.hi: s.turn(F(px, 0, pz)[0], 0, F(px, 0, pz)[2], [(.035, 0), (.048, .08), (.028, .2), (.042, h * .55), (.03, h - .2), (.05, h - .14), (.05, h - .05)], vm(col, .8), 8, 8)
                else: s.b(F, px - .04, px + .04, 0, h - .05, pz - .04, pz + .04, vm(col, .8), c=0, skip=('y-',))
        for sz in (-1, 1): s.b(F, -k + .09, k - .09, h - .16, h - .06, sz * (j - .09) - .02, sz * (j - .09) + .02, vm(col, .72), c=.006)
        if cloth: s.runner(F, -k * .45, k * .45, h + .018, j, cloth)
        if solid: s.solid(x, z, a, k, j, 0, h)
    def runner(s, F, x0, x1, y, j, col):
        s.quad([F(x0, y, -j - .02), F(x1, y, -j - .02), F(x1, y, j + .02), F(x0, y, j + .02)], (0, 1, 0), col, 30, [(x0, -j), (x1, -j), (x1, j), (x0, j)])
        for sz in (-1, 1):
            s.quad([F(x0, y, sz * (j + .02)), F(x1, y, sz * (j + .02)), F(x1, y - .2, sz * (j + .035)), F(x0, y - .2, sz * (j + .035))], vs(F(0, 0, sz), F(0, 0, 0)), col, 30, [(x0, 0), (x1, 0), (x1, .2), (x0, .2)])
            for i in range(5 if s.hi else 0):
                u = x0 + (x1 - x0) * (i + .5) / 5
                s.quad([F(u - .025, y - .2, sz * (j + .035)), F(u + .025, y - .2, sz * (j + .035)), F(u, y - .27, sz * (j + .038))], vs(F(0, 0, sz), F(0, 0, 0)), BRASS, 30)
    def round_table(s, x, z, r, h=.74, col=HONEY, cloth=None, solid=True):
        s.turn(x, 0, z, [(r * .6, 0), (r * .55, .05), (.09, .12), (.07, h * .5), (.11, h - .12), (.09, h - .05)], vm(col, .75), 8, 12)
        s.turn(x, 0, z, [(.09, h - .055), (r - .02, h - .055), (r, h - .03), (r - .015, h), (1e-4, h)], col, 8, 22, 30)
        if cloth:
            s.turn(x, 0, z, [(r + .03, h - .2), (r + .018, h + .006), (r * .9, h + .018), (1e-4, h + .018)], cloth, 30, 22)
            s.turn(x, 0, z, [(r + .033, h - .2), (r + .031, h - .165)], BRASS, 30, 22)
        if solid: s.cyl(x, z, r, 0, h)
    def stool(s, x, z, h=.46, col=WALNUT, seat=(.62, .16, .13)):
        for i in range(3):
            a = i / 3 * TAU + .5; s.rod((x + math.cos(a) * .17, -.0, z + math.sin(a) * .17), (x + math.cos(a) * .08, h - .05, z + math.sin(a) * .08), .022, col, 8, 6)
        s.turn(x, 0, z, [(1e-4, h - .07), (.17, h - .06), (.18, h - .02), (.14, h)], col, 8, 12)
        if seat: s.turn(x, 0, z, [(.15, h - .005), (.14, h + .03), (.08, h + .048), (1e-4, h + .052)], seat, 30, 12)
        s.cyl(x, z, .18, 0, h)
    def chair(s, x, z, a, col=WALNUT, seat=(.50, .20, .14)):      # หันหน้าไป -z ของตัวเอง (a=0)
        F = Fr(x, z, a)
        for sx in (-1, 1):
            s.rod(F(sx * .19, 0, -.19), F(sx * .18, .44, -.18), .026, col)
            s.path([F(sx * .19, 0, .20), F(sx * .18, .46, .18), F(sx * .185, .78, .235), F(sx * .17, 1.02, .28)], .028, col)
        s.b(F, -.22, .22, .41, .465, -.22, .22, col, c=.02)
        s.blob(F, (0, .48, -.01), (.19, .035, .19), seat, 30, 10, 4)
        s.b(F, -.17, .17, .86, .99, .235, .285, vm(col, 1.1), c=.02)
        for u in (-.07, .07): s.b(F, u - .022, u + .022, .45, .88, .22, .245, col, c=.006)
        s.solid(x, z, a, .22, .22, 0, .47)
    def armchair(s, x, z, a, col=(.56, .17, .15), wood=WALNUT):
        F = Fr(x, z, a)
        for sx in (-1, 1):
            for sz in (-1, 1): s.turn(F(sx * .34, 0, sz * .30)[0], 0, F(sx * .34, 0, sz * .30)[2], [(.028, 0), (.052, .05), (.035, .13)], wood, 8, 8)
        s.blob(F, (0, .22, 0), (.42, .13, .38), col, 30, 16, 6, .45)
        s.blob(F, (0, .40, -.04), (.29, .085, .31), vm(col, 1.22), 30, 14, 6, .5)
        s.blob(F, (0, .72, .31), (.38, .42, .12), col, 30, 16, 8, .55)
        for sx in (-1, 1):
            s.blob(F, (sx * .37, .44, 0), (.085, .17, .37), col, 30, 12, 6, .5)
            s.rod(F(sx * .37, .61, -.36), F(sx * .37, .61, .27), .062, vm(col, 1.08), 30, 10)
            s.blob(F, (sx * .36, 1.06, .31), (.075, .09, .10), col, 30, 8, 5, .8)
        s.solid(x, z, a, .45, .40, 0, .47); s.solid(F(0, 0, .31)[0], F(0, 0, .31)[2], a, .40, .12, 0, 1.12)
    def cushion(s, x, y, z, col, r=.22, a=0, h=.085, tassel=True):
        F = Fr(x, z, a)
        s.blob(F, (0, y + h, 0), (r, h, r), col, 30, 12, 6, .55)
        if s.hi and tassel:
            s.blob(F, (0, y + h * 2 + .004, 0), (.025, .014, .025), BRASS, 30, 6, 3, 1)
            for sx in (-1, 1):
                for sz in (-1, 1): s.blob(F, (sx * r * .9, y + h * .8, sz * r * .9), (.028, .024, .028), BRASS, 30, 6, 3, 1)

    # ---------- ชั้นวาง หนังสือ ขวด ----------
    def books(s, F, x0, x1, y, zf, hmax=.26, lean=True):      # แถวหนังสือ สันอยู่ที่ z = zf หันไป -z
        x = x0
        while x < x1 - .03:
            w = s.rr(.048, .092) * (1 if s.hi else 2.1); w = min(w, x1 - x)
            if w < .025: break
            if s.hi and s.R.random() < .045 and x + .14 < x1: x += s.rr(.05, .12); continue
            h = hmax * s.rr(.68, 1.0); c = vm(BOOKC[s.R.randrange(len(BOOKC))], s.rr(.85, 1.15)); z0 = zf + s.rr(0, .03); z1 = zf + .2
            a, e = x + .002, x + w - .002; top = y + h
            front = vs(F(0, 0, -1), F(0, 0, 0))
            if s.hi:
                for p, q, cc in ((y, y + h * .16, c), (y + h * .16, y + h * .25, BRASS), (y + h * .25, top, c)):
                    s.quad([F(a, p, z0), F(e, p, z0), F(e, q, z0), F(a, q, z0)], front, cc, 30 if cc != BRASS else 13)
            else: s.quad([F(a, y, z0), F(e, y, z0), F(e, top, z0), F(a, top, z0)], front, c, 30)
            s.quad([F(a, top, z0), F(e, top, z0), F(e, top, z1), F(a, top, z1)], (0, 1, 0), (.86, .80, .64), 0)
            for sx, u in (((-1, a), (1, e)) if s.hi else ()): s.quad([F(u, y, z0), F(u, top, z0), F(u, top, z1), F(u, y, z1)], vs(F(sx, 0, 0), F(0, 0, 0)), vm(c, .75), 30)
            x += w
    def book(s, x, y, z, a, w=.22, d=.3, col=None, th=.055):      # เล่มวางนอน
        F = Fr(x, z, a); col = col or BOOKC[s.R.randrange(len(BOOKC))]
        s.b(F, -w / 2, w / 2, y, y + .012, -d / 2, d / 2, col, 30, .003)
        s.b(F, -w / 2 + .012, w / 2 - .012, y + .012, y + th - .012, -d / 2 + .012, d / 2 - .014, (.90, .84, .68), 0, 0)
        s.b(F, -w / 2, w / 2, y + th - .012, y + th, -d / 2, d / 2, col, 30, .003)
        s.b(F, -w / 2, -w / 2 + .012, y + .012, y + th - .012, -d / 2, d / 2, col, 30, 0)
    def openbook(s, x, y, z, a, k=1.0, col=(.45, .12, .12), tilt=0.0):
        F = Fr(x, z, a)
        for sx in (-1, 1):
            Y = lambda u: y + tilt * 0 + math.sin(u * math.pi) * .035 * k + .018
            n = 4 if s.hi else 2
            for i in range(n):
                u0, u1 = i / n, (i + 1) / n
                s.quad([F(sx * u0 * .17 * k, Y(u0), -.12 * k), F(sx * u1 * .17 * k, Y(u1), -.12 * k), F(sx * u1 * .17 * k, Y(u1), .12 * k), F(sx * u0 * .17 * k, Y(u0), .12 * k)], (0, 1, 0), (.95, .90, .74), 0)
                if s.hi and 0 < i < n:
                    for r in (-.06, 0, .06): s.quad([F(sx * u0 * .17 * k, Y(u0) + .02, (r - .007) * k), F(sx * u1 * .17 * k, Y(u1) + .02, (r - .007) * k), F(sx * u1 * .17 * k, Y(u1) + .02, (r + .007) * k), F(sx * u0 * .17 * k, Y(u0) + .02, (r + .007) * k)], (0, 1, 0), (.36, .24, .18), 0)
            s.b(F, min(0, sx * .19 * k), max(0, sx * .19 * k), y - .012, y + .004, -.135 * k, .135 * k, col, 30, .004)
    def jar(s, x, y, z, r, h, col, lid=(.55, .36, .18), label=True):
        s.turn(x, y, z, [(r * .7, 0), (r, h * .12), (r, h * .68), (r * .62, h * .84), (r * .6, h * .9)], col, 29, 9)
        s.turn(x, y, z, [(r * .7, h * .88), (r * .72, h), (1e-4, h * 1.02)], lid, 8, 9, 25)
        if label and s.hi: s.turn(x, y, z, [(r + .018, h * .3), (r + .018, h * .54)], (.88, .80, .60), 0, 9)
    def bottle(s, x, y, z, r, h, col, round_=False):
        pr = [(r * .5, 0), (r, r * .5), (r, r * 1.3), (r * .5, r * 1.9), (r * .25, h * .75), (r * .25, h * .92)] if round_ else [(r * .8, 0), (r, h * .08), (r, h * .55), (r * .34, h * .72), (r * .3, h * .92)]
        s.turn(x, y, z, pr, col, 29, 8)
        s.turn(x, y, z, [(r * .42, h * .9), (r * .36, h), (1e-4, h * 1.01)], (.50, .32, .18), 8, 7, 25)
    def pot(s, x, y, z, r, col=(.66, .32, .18)):
        s.turn(x, y, z, [(r * .62, 0), (r * .9, r * .9), (r, r * 1.35), (r * 1.14, r * 1.45), (r * 1.12, r * 1.7), (r * .9, r * 1.7), (r * .85, r * 1.45)], col, 0, 11)
        s.disc(x, y + r * 1.5, z, r * .88, (.18, .11, .07), 9, 9)
    def leafq(s, c, d, side, L, W, col):      # ใบรูปเพชรพับกลาง
        up = vn(vx(side, d))
        if up[1] < 0: up = vm(up, -1)
        tip = va(c, d, L); mid = va(c, d, L * .45)
        for sg in (-1, 1):
            s.poly([c, va(va(mid, side, sg * W), up, W * .35), tip], up, 0, col, None, 60, 0)
    def plant(s, x, y, z, r=.1, n=26, spread=.2, col=(.26, .50, .18), pot=True, flower=None, h=.2):
        if pot: s.pot(x, y, z, r); y += r * 1.55
        for i in range(n if s.hi else n // 3):
            a = i * 2.4 + s.rr(-.3, .3); up = s.rr(.15, 1.0); d = vn((math.cos(a) * (1.1 - up * .5), up, math.sin(a) * (1.1 - up * .5)))
            q = s.rr(.2, .85); base = (x + d[0] * spread * q * .7, y + d[1] * h * q, z + d[2] * spread * q * .7)
            side = vn(vx(d, (0, 1, 0))); L = spread * s.rr(.45, .75) * (1 if s.hi else 1.4)
            if i % (3 if s.hi else 1) == 0: s.path([(x, y - .02, z), base], .006, (.20, .30, .10), 0, 3)
            s.leafq(base, d, side, L, L * .34, vm(col, s.rr(.75, 1.35)))
            if flower and i % 5 == 0:
                for k in range(5):
                    a2 = k / 5 * TAU; s.leafq(va(base, d, L * .9), vn((math.cos(a2), .35, math.sin(a2))), vn((-math.sin(a2), 0, math.cos(a2))), .045, .022, flower)
    def herbbunch(s, x, ytop, z, col, L=.34, string=.14):
        s.rod((x, ytop - string, z), (x, ytop + .02, z), .006, (.62, .50, .30), 0, 3)
        y = ytop - string
        s.turn(x, y, z, [(.012, -.075), (.028, -.04), (.012, .012)], (.70, .55, .28), 18, 7)
        for i in range(16 if s.hi else 5):
            a = i * 2.4; spr = s.rr(.04, .11); e = (x + math.cos(a) * spr, y - L * s.rr(.6, 1.0), z + math.sin(a) * spr)
            d = vn(vs(e, (x, y, z)))
            if i % 2 == 0 or not s.hi: s.rod((x, y - .03, z), e, .004, (.34, .36, .14), 0, 3, False)
            side = vn(vx(d, (.3, 0, 1)))
            s.leafq(va((x, y - .04, z), d, L * .35), d, side, L * .55 * s.rr(.7, 1.1), .03 if s.hi else .06, vm(col, s.rr(.8, 1.3)))
    def shelf(s, F, x0, x1, y, depth=.26, col=WALNUT, brackets=True):      # แผ่นชั้นติดผนัง (ผนังอยู่ที่ z=0 ของกรอบ ด้านหน้า -z)
        s.b(F, x0, x1, y - .04, y, -depth, .02, col, c=.01)
        if brackets:
            for u in (x0 + .12, x1 - .12):
                s.b(F, u - .022, u + .022, y - .22, y - .038, -.045, .02, vm(col, .8), c=.006)
                s.rod(F(u, y - .2, -.03), F(u, y - .045, -depth + .06), .018, vm(col, .8))
    def wares(s, F, x0, x1, y, kind, z=-.13):      # ของบนชั้น: 'jar' 'bottle' 'pot' 'mix' 'book' 'cloth' 'crock'
        x = x0 + .06
        while x < x1 - .06:
            k = kind if kind != 'mix' else ['jar', 'jar', 'bottle', 'pot', 'crock', 'stack'][s.R.randrange(6)]
            c = LIQ[s.R.randrange(len(LIQ))]; r = s.rr(.045, .068); X, _, Z = F(x, 0, z + s.rr(-.03, .03))
            if k == 'jar': s.jar(X, y, Z, r, s.rr(.13, .22), vm(c, .85))
            elif k == 'bottle': r *= .85; s.bottle(X, y, Z, r, s.rr(.2, .3), c, s.R.random() < .4)
            elif k == 'pot': s.pot(X, y, Z, r * .9)
            elif k == 'crock': r *= 1.15; s.turn(X, y, Z, [(r * .7, 0), (r, .05), (r * .95, .13), (r * .6, .16), (r * .75, .18), (1e-4, .2)], vm((.80, .66, .46), s.rr(.7, 1.1)), 0, 10)
            else:
                for i in range(s.R.randrange(2, 4)): s.book(X, y + i * .048, Z, F(1, 0, 0)[2] - F(0, 0, 0)[2], .15, .17, th=.045); r = .09
            x += r * 2 + s.rr(.025, .07)
    def bookcase(s, x, z, a, w=1.4, h=2.2, d=.32, col=WALNUT, rows=5, top=True):      # หลังตู้ชิดผนัง: (x,z) = กลางด้านหลัง
        F = Fr(x, z, a); k = w / 2
        for sx in (-1, 1): s.b(F, sx * k - .035, sx * k + .035, 0, h, -d, -.015, col, c=.012, skip=('y-',))
        s.quad([F(-k, 0, -.025), F(k, 0, -.025), F(k, h, -.025), F(-k, h, -.025)], vs(F(0, 0, -1), F(0, 0, 0)), vm(col, .5), 8)
        step = (h - .14) / rows
        for i in range(rows + 1):
            y = .1 + i * step
            s.b(F, -k + .02, k - .02, y - .035, y, -d + .02, -.02, vm(col, 1.1), c=.006, skip=('x-', 'x+'))
            if i < rows: s.books(F, -k + .045, k - .045, y, -d + .05, step - .075)
        s.b(F, -k, k, 0, .065, -d, -d + .03, vm(col, .8), c=.006, skip=('y-',))
        if top:
            s.b(F, -k - .07, k + .07, h, h + .06, -d - .06, -.015, vm(col, 1.15), c=.02)
            s.b(F, -k - .03, k + .03, h + .06, h + .1, -d - .02, -.015, vm(col, .95), c=.012)
        s.solid(F(0, 0, -d / 2)[0], F(0, 0, -d / 2)[2], a, k + .05, d / 2, 0, h + .1)
    def chest(s, x, z, a, w=.8, col=WALNUT, band=BRASS):
        F = Fr(x, z, a); k = w / 2; h = .38
        n = 4 if s.hi else 1
        for i in range(n): s.b(F, -k, k, .04 + i * (h - .04) / n, .04 + (i + 1) * (h - .04) / n - .006, -.23, .23, vm(col, .9 + .2 * (i % 2)), c=.012)
        m = 7 if s.hi else 4
        for i in range(m):
            a0, a1 = math.pi * i / m, math.pi * (i + 1) / m; P = lambda an, u: F(u, h + math.sin(an) * .16, -math.cos(an) * .23)
            s.quad([P(a0, -k), P(a0, k), P(a1, k), P(a1, -k)], vs(F(0, math.sin((a0 + a1) / 2), -math.cos((a0 + a1) / 2)), F(0, 0, 0)), vm(col, 1.05 + .15 * (i % 2)), 8, [(-k, i * .1), (k, i * .1), (k, i * .1 + .1), (-k, i * .1 + .1)], 50)
        for u, sg in ((-k, -1), (k, 1)): s.quad([F(u, h + math.sin(math.pi * i / m) * .16, -math.cos(math.pi * i / m) * .23) for i in range(m + 1)], vs(F(sg, 0, 0), F(0, 0, 0)), vm(col, .8), 8)
        for u in (-k * .62, k * .62):
            s.path([F(u, .06, -.249), F(u, h, -.249)] + [F(u, h + math.sin(math.pi * i / 8) * .178, -math.cos(math.pi * i / 8) * .249) for i in range(1, 8)] + [F(u, h, .249), F(u, .06, .249)], .017, band, 13, 4)
        s.b(F, -.055, .055, h - .09, h + .03, -.262, -.232, band, 13, .008)
        for sx in (-1, 1):
            for sz in (-1, 1): s.b(F, sx * (k - .07) - .05, sx * (k - .07) + .05, 0, .05, sz * .19 - .04, sz * .19 + .04, vm(col, .7), c=.008)
        s.solid(x, z, a, k, .25, 0, h + .13)
    def barrelr(s, x, z, sc=1.0, y=0, solid=True):
        pr = [(.21, 0), (.265, .14), (.29, .34), (.265, .54), (.215, .68), (.19, .68), (.185, .63)]
        s.turn(x, y, z, [(r * sc, q * sc) for r, q in pr], vm(HONEY, .82), 8, 14)
        s.disc(x, y + .635 * sc, z, .187 * sc, vm(HONEY, .7), 8, 12)
        for q, r in ((.09, .262), (.26, .298), (.43, .298), (.6, .258)):
            s.turn(x, y, z, [(r * sc, (q - .022) * sc), ((r + .014) * sc, q * sc), (r * sc, (q + .022) * sc)], IRON2, 13, 14)
        if solid: s.cyl(x, z, .29 * sc, y, y + .68 * sc)
    def sackr(s, x, z, sc=1.0, y=0, col=(.80, .68, .46), solid=True):
        s.turn(x, y, z, [(.20 * sc, 0), (.27 * sc, .09 * sc), (.25 * sc, .32 * sc), (.16 * sc, .48 * sc), (.075 * sc, .55 * sc), (.13 * sc, .66 * sc), (.08 * sc, .66 * sc), (1e-4, .6 * sc)], col, 18, 11)
        s.turn(x, y, z, [(.083 * sc, .53 * sc), (.10 * sc, .555 * sc), (.086 * sc, .58 * sc)], (.50, .22, .16), 30, 9)
        if solid: s.cyl(x, z, .26 * sc, y, y + .55 * sc)
    def basket(s, x, y, z, r, h, col=(.72, .52, .26)):
        s.turn(x, y, z, [(r * .7, 0), (r * .92, h * .5), (r, h), (r * 1.08, h * 1.08), (r * .94, h * 1.1), (r * .86, h * .8)], col, 18, 14)
        if s.hi:
            for q in (h * .28, h * .62): s.turn(x, y, z, [(r * (.78 + .22 * q / h) + .012, q - .016), (r * (.78 + .22 * q / h) + .026, q), (r * (.78 + .22 * q / h) + .012, q + .016)], vm(col, .72), 8, 14)
        s.disc(x, y + h * .45, z, r * .9, vm(col, .6), 18, 12)
    def cat(s, x, y, z, a, col=(.88, .55, .22)):      # แมวขดนอนหลับ
        F = Fr(x, z, a); l = lambda F_: F_
        s.blob(F, (0, y + .09, .01), (.19, .095, .15), col, 0, 14, 8, .9)
        s.blob(F, (-.13, y + .11, -.085), (.085, .075, .08), vm(col, 1.08), 0, 12, 7, 1)
        for sx in (-1, 1):
            c = F(-.13 + sx * .05, y + .175, -.085)
            s.turn(c[0], c[1] - .012, c[2], [(.032, 0), (.014, .035), (1e-4, .055)], vm(col, .85), 0, 6)
        for u in (-.165, -.105): s.path([F(u - .018, y + .12, -.163), F(u, y + .11, -.168), F(u + .018, y + .12, -.163)], .005, DARK, 0, 3)
        s.blob(F, (-.135, y + .09, -.166), (.011, .009, .008), (.85, .45, .42), 0, 6, 4, 1)
        s.path([F(.15, y + .07, .08), F(.19, y + .05, -.04), F(.11, y + .04, -.13), F(-.01, y + .035, -.155)], .034, vm(col, .9), 0, 7)
        if s.hi:
            for u in (-.04, .03, .10): s.path([F(u, y + .17 - abs(u) * .2, -.07), F(u + .005, y + .19 - abs(u) * .2, .02), F(u, y + .17 - abs(u) * .2, .11)], .009, vm(col, .62), 0, 4)
    def mushroom(s, x, y, z, r=.09, h=.16, col=(.80, .16, .12), dots=True, glow=False):
        s.turn(x, y, z, [(r * .42, 0), (r * .3, h * .5), (r * .34, h)], (.92, .86, .68), 10 if glow else 0, 8)
        s.turn(x, y, z, [(r * .25, h * .86), (r, h * .9), (r * .9, h * 1.2), (r * .55, h * 1.45), (1e-4, h * 1.55)], col, 31 if glow else 0, 11)
        if dots and s.hi:
            for i in range(6):
                a = i * 2.4; q = .42 + .4 * (i % 2)
                s.blob(lambda a_, b_, c_: (a_, b_, c_), (x + math.cos(a) * r * q, y + h * (1.5 - .42 * q), z + math.sin(a) * r * q), (r * .12, r * .08, r * .12), (.96, .92, .80), 31 if glow else 0, 6, 3, 1)
    def crystal(s, x, y, z, r, h, col, tilt=(0, 0), m=31):
        top = (x + tilt[0], y + h, z + tilt[1]); n = 6
        R0 = [(x + math.cos(i / n * TAU) * r * .6, y, z + math.sin(i / n * TAU) * r * .6) for i in range(n)]
        R1 = [(x + tilt[0] * .72 + math.cos(i / n * TAU) * r, y + h * .72, z + tilt[1] * .72 + math.sin(i / n * TAU) * r) for i in range(n)]
        for i in range(n):
            j = (i + 1) % n; a = (i + .5) / n * TAU; nn = (math.cos(a), .15, math.sin(a)); k = .7 + .45 * ((i * 2) % 3) / 2
            s.poly([R0[i], R0[j], R1[j], R1[i]], nn, m, vm(col, k), None, 10)
            s.poly([R1[i], R1[j], top], (nn[0], .8, nn[2]), m, vm(col, k * 1.2), None, 10)
    def rune(s, F, u, y, z, k, col, seed):      # อักขระสมมติ (ไม่ใช่ตัวอักษรจริง) บนระนาบ z หันหน้า -z
        R = random.Random(seed); n = vs(F(0, 0, -1), F(0, 0, 0))
        def bar(x0, y0, x1, y1, w=.011):
            dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1; px, py = -dy / L * w * k, dx / L * w * k
            s.quad([F(u + x0 * k + px, y + y0 * k + py, z), F(u + x1 * k + px, y + y1 * k + py, z), F(u + x1 * k - px, y + y1 * k - py, z), F(u + x0 * k - px, y + y0 * k - py, z)], n, col, 31)
        bar(0, -.09, 0, .09)
        t = R.randrange(4)
        if t == 0: bar(.011, .03, .06, .085); bar(-.011, -.02, -.06, -.07)
        elif t == 1: bar(.011, .08, .065, .03); bar(.065, .01, .011, -.04)
        elif t == 2: bar(-.065, .05, -.011, .05); bar(.011, -.05, .065, -.05)
        else: bar(.011, -.02, .065, .06); bar(-.011, .02, -.065, -.06)
    def ring_rug(s, x, z, r, cols, y=.022, n=36, sx=1.0, sz=1.0, fringe=False, petals=None):      # พรมกลม/รี เป็นวง
        if not s.hi: n = 20
        k = len(cols); radii = [r * (1 - i / k) for i in range(k + 1)]; radii[-1] = 0
        P = lambda a, q: (x + math.cos(a) * q * sx, y, z + math.sin(a) * q * sz)
        for i in range(k):
            for j in range(n):
                a, b = j / n * TAU, (j + 1) / n * TAU; q0, q1 = radii[i], radii[i + 1]
                c = cols[i]
                if petals and i == petals and j % 2: c = vm(c, 1.35)
                pts = [P(a, q0), P(b, q0), P(b, q1), P(a, q1)] if q1 else [P(a, q0), P(b, q0), P(0, 0)]
                s.quad(pts, (0, 1, 0), c, 30, [(p[0], p[2]) for p in pts], 20)
    def rug(s, x, z, w, d, border, field, inner, y=.022, a=0, fringe=(.90, .82, .60)):
        F = Fr(x, z, a); k, j = w / 2, d / 2
        nx, nz = max(6, round(w / .22)) if s.hi else 6, max(6, round(d / .22)) if s.hi else 6
        for i in range(nx):
            for q in range(nz):
                u0, u1 = -k + w * i / nx, -k + w * (i + 1) / nx; v0, v1 = -j + d * q / nz, -j + d * (q + 1) / nz
                e = min(i, q, nx - 1 - i, nz - 1 - q)
                c = border if e == 0 else (inner if (i + q) % 2 else vm(border, 1.5)) if e == 1 else field
                if e > 1:
                    dm = abs((i + .5) / nx - .5) * 2 + abs((q + .5) / nz - .5) * 2
                    c = inner if dm < .38 else vm(field, 1.3) if .6 < dm < .85 else border if dm < .18 else field
                s.quad([F(u0, y, v0), F(u1, y, v0), F(u1, y, v1), F(u0, y, v1)], (0, 1, 0), c, 30, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 20)
        if fringe and s.hi:
            for sg in (-1, 1):
                for i in range(int(w / .09)):
                    u = -k + .03 + i * .09
                    s.quad([F(u, y - .006, sg * j), F(u + .035, y - .006, sg * j), F(u + .018, y - .012, sg * (j + .09))], (0, 1, 0), fringe, 30)

    # ---------- เตาผิง ----------
    def fireplace(s, x, z, a, H=3.2, w=1.5, col=(.56, .52, .50), mantel=WALNUT, big=1.0):      # (x,z) กลางด้านหลังชิดผนัง หน้า -z
        F = Fr(x, z, a); k = w / 2; d = .42; ow, oh = k - .26, .92
        hole = dict(x=0, y=.10, w=ow * 2, h=oh, k=.55)
        Ff = lambda u, y, o: F(u, y, -d - o)
        wall(s, Ff, -k, k, 0, 1.34, [hole], 20, vm(col, .72), .30, xs=(-k + .13, k - .13), ys=(.5, 1.0))
        if s.hi:
            courses(s, Ff, -k + .0, k - .0, .0, 1.33, [hole], .028, col, .22, .34, pad=.12)
            arch_stones(s, lambda u, y, o: F(u, y, -d - .03 - o), hole, .15, .06)
        for sx in (-1, 1):
            s.quad([F(sx * k, 0, -d), F(sx * k, 0, 0), F(sx * k, 1.34, 0), F(sx * k, 1.34, -d)], vs(F(sx, 0, 0), F(0, 0, 0)), col, 20)
        s.quad([F(-ow, .10, -d + .30), F(ow, .10, -d + .30), F(ow, oh + .14, -d + .30), F(-ow, oh + .14, -d + .30)], vs(F(0, 0, -1), F(0, 0, 0)), (.10, .06, .05), 20)
        s.quad([F(-ow, .10, -d + .30), F(ow, .10, -d + .30), F(ow, .10, -d), F(-ow, .10, -d)], (0, 1, 0), (.18, .13, .11), 20)
        s.b(F, -k - .05, k + .05, -.0, .08, -d - .34, -d + .02, vm(col, 1.1), 20, .025, ('y-',))
        s.b(F, -k - .1, k + .1, 1.33, 1.44, -d - .14, .02, mantel, 8, .025)
        hw = k - .16
        if H > 1.6:
            ny = 3 if s.hi else 1
            for i in range(ny):
                y0, y1 = 1.44 + (H - 1.44) * i / ny, 1.44 + (H - 1.44) * (i + 1) / ny; t0, t1 = 1 - .3 * i / ny, 1 - .3 * (i + 1) / ny
                s.quad([F(-hw * t0, y0, -d * t0), F(hw * t0, y0, -d * t0), F(hw * t1, y1, -d * t1), F(-hw * t1, y1, -d * t1)], vs(F(0, 0, -1), F(0, 0, 0)), vm(col, .92), 11)
                for sx in (-1, 1): s.quad([F(sx * hw * t0, y0, -d * t0), F(sx * hw * t1, y1, -d * t1), F(sx * hw * t1, y1, 0), F(sx * hw * t0, y0, 0)], vs(F(sx, 0, 0), F(0, 0, 0)), vm(col, .8), 11)
        for i, (u, dz, an) in enumerate(((-.12, -.15, .35), (.13, -.17, -.3), (0, -.10, 1.57))):
            s.rod(F(u - math.cos(an) * .2, .15 + i * .035, -d + .14 + dz * .2 - math.sin(an) * .1), F(u + math.cos(an) * .2, .15 + i * .035, -d + .14 + dz * .2 + math.sin(an) * .1), .05, (.24, .13, .07), 22 if False else 8, 7)
        for i in range(9 if s.hi else 4):
            s.blob(F, (s.rr(-ow * .75, ow * .75), .115, -d + s.rr(.06, .24)), (.05, .025, .045), (1.0, .42, .08), 10, 7, 3, 1)
        for sx in (-1, 1):
            s.rod(F(sx * ow * .55, .10, -d + .02), F(sx * ow * .55, .30, -d + .02), .016, IRON2, 13)
            s.blob(F, (sx * ow * .55, .33, -d + .02), (.034, .034, .034), BRASS, 13, 8, 5, 1)
        X, _, Z = F(0, 0, -d + .14); s.flame(X, .16, Z, .42 * big)
        X, _, Z = F(0, 0, -d - .25); s.light(X, .6, Z, (1.55, .72, .28), 2.4, 1, 1.2)
        s.solid(F(0, 0, -(d + .1) / 2)[0], F(0, 0, -(d + .1) / 2)[2], a, k + .08, (d + .1) / 2, 0, 1.44)
        s.solid(F(0, 0, -d - .2)[0], F(0, 0, -d - .2)[2], a, k + .05, .15, 0, .08)
        return F

    # ---------- เตียง ----------
    def bed(s, x, z, a, w=1.15, L=2.0, wood=WALNUT, q=((.62, .16, .14), (.86, .66, .24), (.20, .36, .40), (.88, .80, .62)), pil=(.94, .90, .80)):      # หัวเตียงอยู่ +z ของกรอบ
        F = Fr(x, z, a); k, j = w / 2, L / 2
        for sx in (-1, 1):
            for sz, h in ((-1, .62), (1, 1.02)):
                px, pz = sx * k, sz * j
                s.b(F, px - .05, px + .05, 0, h, pz - .05, pz + .05, wood, c=.018, skip=('y-',))
                X, _, Z = F(px, 0, pz); s.turn(X, h, Z, [(.05, -.01), (.07, .04), (.045, .085), (1e-4, .11)], vm(wood, 1.2), 8, 8)
        for sx in (-1, 1): s.b(F, sx * k - .03, sx * k + .03, .2, .36, -j, j, wood, c=.012)
        s.b(F, -k, k, .2, .5, -j - .03, -j + .03, wood, c=.012)
        n = 6 if s.hi else 3
        for i in range(n):
            u0, u1 = -k + w * i / n, -k + w * (i + 1) / n; top = .72 + .2 * math.sin(math.pi * (i + .5) / n)
            s.b(F, u0 + .006, u1 - .006, .3, top, j - .025, j + .025, vm(wood, .9 + .2 * (i % 2)), c=.01)
        s.blob(F, (0, .37, 0), (k - .03, .11, j - .04), (.88, .84, .74), 0, 16, 6, .3)
        nx, nz = 5, 8
        def top(u, v):
            y = .50 + .028 * math.sin(u * 17 + 1) * math.sin(v * 13) - .02 * max(0, abs(u * 2 - 1) - .7) / .3
            return F(-k - .005 + (w + .01) * u, y, -j + .06 + (L * .68) * v)
        mx = nx * (2 if s.hi else 1); mz = nz * (2 if s.hi else 1)
        s.surf(top, mx, mz, lambda i, jj: q[((i // (2 if s.hi else 1)) * 3 + (jj // (2 if s.hi else 1)) * 1 + ((i // 2) * (jj // 2)) % 3) % len(q)], 30, lambda c: (0, 1, 0), 60, uv=lambda u, v: (u * w, v * L))
        for sx in (-1, 1):
            s.surf(lambda u, v: F(sx * (k + .012 + .02 * v), .505 - .24 * v, -j + .06 + L * .68 * u), 8 if s.hi else 3, 2, lambda i, jj: vm(q[(i // 2) % len(q)], .9), 30, lambda c: vs(F(sx, 0, 0), F(0, 0, 0)), uv=lambda u, v: (u * L, v * .3))
        s.b(F, -k - .01, k + .01, .47, .545, -j + L * .68 + .03, -j + L * .68 + .17, pil, 30, .03)
        for sx in ((-.5, .5) if w > 1.0 else (0,)):
            s.blob(F, (sx * k, .56, j - .28), (k * .42 if w > 1.0 else k * .7, .09, .19), pil, 30, 14, 7, .6)
        s.solid(x, z, a, k + .05, j + .05, 0, .52); s.solid(F(0, 0, j)[0], F(0, 0, j)[2], a, k, .05, 0, .95)

    # ---------- พื้น เพดาน ----------
    def floor_planks(s, shape, x0, x1, col=HONEY, w=.27, y=0.0):      # shape(x) → (z0, z1) หรือ None · แผ่นยาวตามแกน z
        n = max(1, round((x1 - x0) / (w if s.hi else w * 3)))
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            za, zb = shape(a + .001), shape(b - .001)
            if za is None or zb is None: za = zb = za or zb
            if za is None: continue
            L = max(za[1], zb[1]) - min(za[0], zb[0]); m = max(1, round(L / (.7 if s.hi else 2.5))); off = (i * .37) % 1
            cuts = [0] + [(k + off) / m for k in range(m)] + [1]; cuts = sorted(set(c for c in cuts if 0 <= c <= 1))
            tone = .82 + .34 * ((i * 5) % 7) / 6
            seg = 0
            for t0, t1 in zip(cuts, cuts[1:]):
                if t1 - t0 < .03: continue
                if (t0 * m - off) % 3 < 1: seg += 1
                c = vm(col, tone * (1 + .09 * ((seg + i) % 3 - 1)))
                pa = lambda t: (a + .006, y, mix(za[0], za[1], t)); pb = lambda t: (b - .006, y, mix(zb[0], zb[1], t))
                s.poly([pa(t0), pb(t0), pb(t1), pa(t1)], (0, 1, 0), 8, c, [(mix(za[0], za[1], t0) + i, a), (mix(zb[0], zb[1], t0) + i, b), (mix(zb[0], zb[1], t1) + i, b), (mix(za[0], za[1], t1) + i, a)], 20)
            s.poly([(a, y - .016, za[0] - .03), (b, y - .016, zb[0] - .03), (b, y - .016, zb[1] + .03), (a, y - .016, za[1] + .03)], (0, 1, 0), 8, vm(col, .3), None, 20)
    def floor_tiles(s, x0, x1, z0, z1, t, c1, c2, m=20):
        t = t if s.hi else t * 2; nx, nz = round((x1 - x0) / t), round((z1 - z0) / t); dx, dz = (x1 - x0) / nx, (z1 - z0) / nz
        for i in range(nx):
            for j in range(nz):
                a, b, c, d = x0 + i * dx, x0 + (i + 1) * dx, z0 + j * dz, z0 + (j + 1) * dz; g = .008
                col = vm(c1 if (i + j) % 2 else c2, .9 + .18 * ((i * 7 + j * 3) % 5) / 4)
                s.quad([(a + g, 0, c + g), (b - g, 0, c + g), (b - g, 0, d - g), (a + g, 0, d - g)], (0, 1, 0), col, m)
        s.quad([(x0 - .03, -.016, z0 - .03), (x1 + .03, -.016, z0 - .03), (x1 + .03, -.016, z1 + .03), (x0 - .03, -.016, z1 + .03)], (0, 1, 0), (.22, .17, .14), 20)
    def plane(s, x0, x1, z0, z1, y, col, m, up=-1, step=.8, uvk=1.0):
        nx = max(1, round((x1 - x0) / (step if s.hi else step * 2.5))); nz = max(1, round((z1 - z0) / (step if s.hi else step * 2.5)))
        for i in range(nx):
            for j in range(nz):
                a, b, c, d = mix(x0, x1, i / nx), mix(x0, x1, (i + 1) / nx), mix(z0, z1, j / nz), mix(z0, z1, (j + 1) / nz)
                s.quad([(a, y, c), (b, y, c), (b, y, d), (a, y, d)], (0, up, 0), col, m, [(c * uvk, a), (c * uvk, b), (d * uvk, b), (d * uvk, a)])

    # ---------- หน้าต่าง ประตู (ผนังด้านใน F(a, y, out) · out = เข้าห้อง) ----------
    def window(s, F, h, dp=.22, frame=HONEY, curtain=None, sill=True, pots=False, shutters=False):
        r = hR(h); y0, y1 = hLo(h, 0), hHi(h, 0); n = vs(F(h['x'], y0, 1), F(h['x'], y0, 0)); hi = s.hi
        cen = F(h['x'], (y0 + y1) / 2, -dp + .02); s.win.append([*cen, n[0], n[2], 2 * r * (y1 - y0)])
        s.glow(*F(h['x'], (y0 + y1) / 2 + .2, .35), (.95, 1.02, 1.15), 1.5, .85)
        gc = (.75, .0, round(s.R.random(), 2))
        P = hLine(h, 0, 10 if hi else 5)
        if h.get('r'):
            P = P + [(h['x'] + math.cos(-math.pi * i / (10 if hi else 5)) * r, h['y'] + math.sin(-math.pi * i / (10 if hi else 5)) * r) for i in range((10 if hi else 5) - 1, 0, -1)]
            P = [(h['x'] + math.cos(i / (20 if hi else 10) * TAU) * r, h['y'] + math.sin(i / (20 if hi else 10) * TAU) * r) for i in range(20 if hi else 10)]
        hh = y1 - y0
        G_ = ([(h['x'] + (a - h['x']) * (1 + .04 / r), h['y'] + (y - h['y']) * (1 + .04 / r)) for a, y in P] if h.get('r') else [(a, y if y > h['y'] + .001 else y - .02) for a, y in hLine(h, .035, 10 if hi else 5)])
        s.poly([F(a, y, -dp) for a, y in G_], n, 19, gc, [((a - h['x']) / r, (y - y0) / hh) for a, y in G_], 10)
        loop = P + [P[0]]
        s.sweep([F(a, y, -dp + .035) for a, y in loop], .075, .06, frame, 8, n, False, back=False)
        s.sweep([F(h['x'], y0, -dp + .03), F(h['x'], y1, -dp + .03)], .045, .045, frame, 8, n, False, 0, back=False)
        ym = h['y'] if h.get('r') else y0 + (y1 - y0) * .55
        s.sweep([F(h['x'] - r, ym, -dp + .03), F(h['x'] + r, ym, -dp + .03)], .045, .045, frame, 8, n, False, 0, back=False)
        s.sweep([F(a, y, .03) for a, y in (loop if h.get('r') else P)], .11, .08, vm(frame, .9), 8, n, True, back=False)
        if not h.get('r'):
            if sill: s.b(lambda u, v, w: F(u, v, w), h['x'] - r - .13, h['x'] + r + .13, y0 - .07, y0 + .004, -dp + .06, .20, vm(frame, 1.08), 8, .018)
            if pots:
                for i, u in enumerate((-.55, .0, .55)):
                    X, Y_, Z = F(h['x'] + u * r, y0, .05); s.plant(X, y0 + .004, Z, .055, 12, .1, flower=[(.9, .4, .6), None, (.95, .85, .4)][i], h=.11)
        if curtain:
            top = y1 + .2
            s.rod(F(h['x'] - r - .34, top, .13), F(h['x'] + r + .34, top, .13), .018, IRON2, 13)
            for sg in (-1, 1):
                def fold(u, v, sg=sg):
                    wide = .30 - .13 * math.sin(math.pi * min(1, v / .72) * .5) + (.06 * max(0, v - .72) / .28)
                    a = h['x'] + sg * (r + .28 - wide * u); y = mix(top - .02, max(.05, y0 - .3), v)
                    return F(a, y, .12 + .045 * math.sin(u * 17) * (1 - .4 * math.sin(math.pi * v)))
                s.surf(fold, 8 if hi else 3, 8 if hi else 3, lambda i, j: vm(curtain, 1.0 + .06 * (i % 2)), 30, lambda c: n, 60, uv=lambda u, v: (u * .4, v * 1.5))
                vt = y0 + (top - y0) * .28
                s.path([F(h['x'] + sg * (r + .1), vt, .18), F(h['x'] + sg * (r + .2), vt - .03, .2), F(h['x'] + sg * (r + .32), vt, .14)], .016, BRASS, 13, 5)
    def door_hole(s, a=0.0): return dict(x=a, y=0, w=1.14, h=2.18, k=.55)
    def exit_door(s, F, h, col=(.40, .225, .115), leaf=True, round_=False, stone_frame=False):      # ช่องออก: ซุ้มลึก .5 บานเปิดแนบผนัง
        r = hR(h); n = vs(F(h['x'], 1, 1), F(h['x'], 1, 0)); hi = s.hi; y0 = max(0, hLo(h, 0))
        P = hLine(h, 0, 10 if hi else 5)
        if h.get('r'): P = [(h['x'] + math.cos(i / 24 * TAU) * r, h['y'] + math.sin(i / 24 * TAU) * r) for i in range(24)]; P = [(a, max(0, y)) for a, y in P]
        hh = hHi(h, 0)
        G_ = P if h.get('r') else [(a, y) for a, y in hLine(h, .035, 10 if hi else 5)]
        s.poly([F(a, y, -.5) for a, y in G_], n, 19, (.25, .0, .5), [((a - h['x']) / r, y / hh) for a, y in G_], 10)
        s.glow(*F(h['x'], 1.6, .45), (1.25, 1.02, .70), 1.3, .8)
        s.quad([F(h['x'] - r, 0, 0), F(h['x'] + r, 0, 0), F(h['x'] + r, 0, -.5), F(h['x'] - r, 0, -.5)], (0, 1, 0), (.55, .52, .50), 20)
        s.b(F, h['x'] - r - .05, h['x'] + r + .05, -.05, .018, -.02, .16, (.60, .57, .54), 20, .015, ('y-',))
        loop = [F(a, y, .035) for a, y in (P + [P[0]] if h.get('r') else P)]
        s.sweep(loop, .17, .10, vm(col, .85), 8, n, True, back=False)
        if hi and not h.get('r'):
            s.sweep([F(a, y, .09) for a, y in hLine(h, .11, 10)], .05, .07, vm(col, 1.3), 8, n, True, back=False)
            s.b(F, h['x'] - .09, h['x'] + .09, hh + .02, hh + .24, .03, .12, BRASS, 13, .02)
        if leaf:      # บานที่เปิดแนบผนังด้านขวาของคนที่หันออก
            W = r * 2 - .04; e = h['x'] - r - .12
            if h.get('r'):
                cx, cy = e - r - .02, h['y']; m = 24 if hi else 12
                Q = [(cx + math.cos(i / m * TAU) * (r - .03), max(.03, cy + math.sin(i / m * TAU) * (r - .03))) for i in range(m)]
                s.poly([F(a, y, .13) for a, y in Q], n, 8, col, [(y, a) for a, y in Q], 20)
                for i in range(m): p, q = Q[i], Q[(i + 1) % m]; s.quad([F(*p, .13), F(*q, .13), F(*q, .07), F(*p, .07)], vs(F((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0), F(cx, cy, 0)), vm(col, .7), 8)
                s.sweep([F(a, y, .15) for a, y in Q + Q[:1]], .08, .04, vm(col, .7), 8, n, False, back=False)
                for k_ in (-.45, -.15, .15, .45): s.sweep([F(cx + k_, cy - .7, .142), F(cx + k_, cy + .7, .142)], .012, .012, vm(col, .45), 8, n, False, 0, back=False)
                s.blob(lambda a_, b_, c_: F(a_, b_, c_), (cx + .0, cy, .18), (.06, .06, .05), BRASS, 13, 10, 6, 1)
                s.solid(F(cx, 0, .1)[0], F(cx, 0, .1)[2], math.atan2(F(1, 0, 0)[2] - F(0, 0, 0)[2], F(1, 0, 0)[0] - F(0, 0, 0)[0]), r, .05, 0, 2.0, True)
            else:
                k = h.get('k', 1); sp = h['h'] - r * k; m = 5 if hi else 2
                top = lambda u: sp + r * k * math.sqrt(max(0, 1 - ((u * W - r) / r) ** 2))
                for i in range(m):
                    u0, u1 = i / m, (i + 1) / m; q = 3 if hi else 1
                    for jj in range(q):
                        p0, p1 = mix(u0, u1, jj / q), mix(u0, u1, (jj + 1) / q); a0, a1 = e - W * p0, e - W * p1
                        s.quad([F(a0 - (.005 if jj == 0 else 0), .02, .11), F(a1 + (.005 if jj == q - 1 else 0), .02, .11), F(a1 + (.005 if jj == q - 1 else 0), top(p1), .11), F(a0 - (.005 if jj == 0 else 0), top(p0), .11)], n, vm(col, .85 + .3 * ((i * 5 + 2) % 7) / 6), 8, [(.02 + i, a0), (.02 + i, a1), (top(p1) + i, a1), (top(p0) + i, a0)], 35)
                outline = [(e, .02)] + [(e - W * i / 8, top(i / 8)) for i in range(9)] + [(e - W, .02)]
                s.quad([F(a, y, .06) for a, y in outline], n, vm(col, .4), 8)
                for p, q in zip(outline, outline[1:] + outline[:1]):
                    s.quad([F(*p, .11), F(*q, .11), F(*q, .06), F(*p, .06)], vs(F((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0), F(e - W / 2, 1, 0)), vm(col, .65), 8)
                for y in (.42, 1.42):
                    s.b(F, e - W * .86, e + .01, y - .04, y + .04, .10, .132, IRON2, 13, .008)
                X = e - W * .84
                s.tube([F(X + math.cos(i / 10 * TAU) * .065, 1.02 + math.sin(i / 10 * TAU) * .065, .14) for i in range(11)], .012, 5 if hi else 3, BRASS, 13)
                s.b(F, X - .03, X + .03, 1.06, 1.14, .105, .135, BRASS, 13, .008)
                s.solid(F(e - W / 2, 0, .09)[0], F(e - W / 2, 0, .09)[2], math.atan2(F(1, 0, 0)[2] - F(0, 0, 0)[2], F(1, 0, 0)[0] - F(0, 0, 0)[0]), W / 2, .045, 0, 2.0, True)

    # ---------- โครงห้องสี่เหลี่ยม ----------
    def rect_shell(s, W, D, H, wallc, wallm=11, holes=None, door_a=0.0, wains=None, stone_base=False, posts=None, doorcol=(.40, .225, .115)):
        holes = holes or {}; hw, hd = W / 2, D / 2
        FF = dict(B=lambda a, y, o: (a, y, hd - o), F=lambda a, y, o: (a, y, -hd + o), R=lambda a, y, o: (hw - o, y, a), L=lambda a, y, o: (-hw + o, y, a))
        dh = s.door_hole(door_a); t = .3
        for side, F in FF.items():
            span = hw if side in 'BF' else hd
            hs = list(holes.get(side, [])) + ([dh] if side == 'F' else [])
            xs = [-span + 2 * span * i / max(1, round(2 * span / (.6 if s.hi else 1.6))) for i in range(1, max(1, round(2 * span / (.6 if s.hi else 1.6))))]
            y1 = H + .02
            ys = [H * i / 5 for i in range(1, 5)] if s.hi else [H * .5]
            if side == 'F':
                wall(s, F, -span, door_a - .9, 0, y1, [h for h in hs if h is not dh and h['x'] < door_a - .9], wallm, wallc, .22, xs=[x for x in xs if x < door_a - .9], ys=ys)
                wall(s, F, door_a - .9, door_a + .9, 0, y1, [h for h in hs if h is dh or door_a - .9 <= h['x'] <= door_a + .9], wallm, wallc, .5, xs=[x for x in xs if abs(x - door_a) < .9], ys=ys)
                wall(s, F, door_a + .9, span, 0, y1, [h for h in hs if h is not dh and h['x'] > door_a + .9], wallm, wallc, .22, xs=[x for x in xs if x > door_a + .9], ys=ys)
            else: wall(s, F, -span, span, 0, y1, hs, wallm, wallc, .22, xs=xs, ys=ys)
        s.exit_door(FF['F'], dh, doorcol)
        # ของแข็ง: ผนังหนา .3 นอกแนว เว้นช่องประตู
        s.solid(0, hd + t / 2, 0, hw + t, t / 2, -.1, H + .3); s.solid(hw + t / 2, 0, 0, t / 2, hd + t, -.1, H + .3); s.solid(-hw - t / 2, 0, 0, t / 2, hd + t, -.1, H + .3)
        r = dh['w'] / 2
        for x0, x1 in ((-hw - t, door_a - r), (door_a + r, hw + t)): s.solid((x0 + x1) / 2, -hd - .3, 0, (x1 - x0) / 2, .3, -.1, H + .3)
        s.solid(door_a, -hd - .65, 0, r + .1, .15, -.1, H + .3)
        s.door_pt = [round(door_a, 3), -hd, 0.0]; s.spawn = [round(door_a, 3), round(-hd + 1.1, 3)]
        s.FF = FF; s.W_, s.D_, s.H_ = W, D, H
        return FF
    def skirting(s, FF, spans, col=WALNUT, h=.14, gaps=()):
        for side, F in FF.items():
            sp = spans[0] if side in 'BF' else spans[1]
            iv = cut(-sp, sp, [(g[1], g[2]) for g in gaps if g[0] == side] + ([(-.66, .66)] if side == 'F' else []))
            for a, b in iv:
                s.b(F, a, b, -.01, h, -.01, .035, col, 8, .012, ('z-', 'y-'))
    def beams(s, W, D, H, n=4, col=DARK, along='x', main=True, step=None):
        hw, hd = W / 2, D / 2
        for i in range(n):
            if along == 'x':
                z = -hd + D * (i + .5) / n; s.b(lambda a, b, c: (a, b, c), -hw - .02, hw + .02, H - .17, H + .01, z - .08, z + .08, col, 8, .025, jit=.008)
            else:
                x = -hw + W * (i + .5) / n; s.b(lambda a, b, c: (a, b, c), x - .08, x + .08, H - .17, H + .01, -hd - .02, hd + .02, col, 8, .025, jit=.008)
    def braces(s, F, us, H, col=DARK, side=1):      # เสาชิดผนังกับค้ำโค้ง
        for u in us:
            s.b(F, u - .07, u + .07, 0, H, -.01, .09, col, 8, .02, ('z-', 'y-'), .006)
            if s.hi:
                for sg in (-1, 1):
                    s.sweep([F(u + sg * .06, H - .62, .06), F(u + sg * .22, H - .34, .06), F(u + sg * .52, H - .20, .06)], .09, .08, vm(col, 1.15), 8, vs(F(0, 0, 1), F(0, 0, 0)), False, back=False)

    # ---------- ตู้ชั้นของ นกฮูก ----------
    def cabinet(s, x, z, a, w=1.0, h=1.95, d=.32, col=WALNUT, kinds=('jar', 'bottle', 'crock', 'mix'), doors=True):
        F = Fr(x, z, a); k = w / 2
        for sx in (-1, 1): s.b(F, sx * k - .035, sx * k + .035, 0, h, -d, .0, col, c=.012, skip=('y-',))
        s.quad([F(-k, 0, -.02), F(k, 0, -.02), F(k, h, -.02), F(-k, h, -.02)], vs(F(0, 0, -1), F(0, 0, 0)), vm(col, .55), 8)
        y0 = .62 if doors else .1
        if doors:
            for sx in (-1, 1):
                s.b(F, min(0, sx * k) + .012, max(0, sx * k) - .012, .08, y0 - .06, -d - .01, -d + .02, vm(col, 1.15), c=.012)
                s.b(F, min(0, sx * k) + .09, max(0, sx * k) - .09, .15, y0 - .13, -d - .032, -d + .0, vm(col, .92), c=.01)
                s.blob(F, (sx * .06, y0 * .55, -d - .05), (.022, .022, .022), BRASS, 13, 8, 5, 1)
        n = 3 if h > 1.6 else 2; step = (h - y0) / n
        for i in range(n + 1):
            y = y0 + i * step
            s.b(F, -k + .02, k - .02, y - .04, y, -d, -.02, vm(col, 1.1), c=.008)
            if i < n: s.wares(F, -k + .05, k - .05, y - .004, kinds[i % len(kinds)], -d / 2 - .02)
        s.b(F, -k - .07, k + .07, h, h + .07, -d - .05, .0, vm(col, 1.15), c=.022)
        s.solid(F(0, 0, -d / 2)[0], F(0, 0, -d / 2)[2], a, k + .05, d / 2 + .02, 0, h + .07)
    def owl(s, x, y, z, a, col=(.56, .40, .24)):
        F = Fr(x, z, a)
        s.blob(F, (0, y + .15, 0), (.11, .15, .10), col, 0, 14, 9, 1)
        s.blob(F, (0, y + .13, -.045), (.072, .10, .062), (.86, .72, .50), 0, 12, 8, 1)
        s.blob(F, (0, y + .33, -.01), (.105, .09, .09), vm(col, 1.1), 0, 14, 9, .9)
        for sx in (-1, 1):
            s.blob(F, (sx * .044, y + .34, -.082), (.038, .040, .016), (.92, .84, .64), 0, 10, 6, 1)
            s.blob(F, (sx * .044, y + .34, -.098), (.017, .019, .010), (1.0, .72, .12), 5, 8, 5, 1)
            s.blob(F, (sx * .044, y + .34, -.108), (.007, .009, .005), DARK, 0, 6, 4, 1)
            X, _, Z = F(sx * .07, 0, -.01); s.turn(X, y + .385, Z, [(.028, 0), (.012, .035), (1e-4, .06)], vm(col, .8), 0, 6)
            s.blob(F, (sx * .105, y + .15, .012), (.028, .12, .068), vm(col, .75), 0, 10, 7, 1)
            s.path([F(sx * .04, y + .03, -.02), F(sx * .04, y + .005, -.055), F(sx * .04, y - .02, -.07)], .011, (.90, .62, .20), 0, 4)
        X, _, Z = F(0, 0, -.108); s.blob(F, (0, y + .30, -.105), (.015, .025, .018), (.92, .62, .18), 0, 6, 4, 1)
    def perch(s, x, z, a, h=1.25):
        F = Fr(x, z, a)
        for i in range(3):
            t = i / 3 * TAU; s.path([(x + math.cos(t) * .22, .015, z + math.sin(t) * .22), (x + math.cos(t) * .07, .1, z + math.sin(t) * .07), (x, .16, z)], .026, WALNUT)
        s.turn(x, 0, z, [(.04, .12), (.028, .4), (.045, .5), (.028, .65), (.028, h - .04), (.04, h)], WALNUT, 8, 9)
        s.rod(F(-.2, h, 0), F(.2, h, 0), .025, HONEY)
        for sx in (-1, 1): s.blob(F, (sx * .21, h, 0), (.035, .035, .035), BRASS, 13, 8, 5, 1)
        s.owl(x, h + .03, z, a)
        s.cyl(x, z, .2, 0, h + .45)
