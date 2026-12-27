# ชิ้นส่วนใช้ร่วมของบ้านหลังอื่น: ขั้นบันได หินมุม ราว ลัง ม้านั่ง หลังคาหมุนรอบแกน หลังคาแผ่นลาด ผนังโค้ง ใบพัด
from m_house import *

BLUE, BROWN, PURPLE = (.13, .27, .42), (.47, .225, .095), (.29, .16, .38)
BRICK, DOORC = (.72, .38, .25), (.40, .225, .115)
ID = lambda a, b, c: (a, b, c)

def Fr(x, z, a):      # กรอบของชิ้นที่หมุน: (lx, y, lz)
    c, s = math.cos(a), math.sin(a); return lambda lx, y, lz: (x + lx * c - lz * s, y, z + lx * s + lz * c)
def arcF(cx, cz, R):      # ผนังกลม: a = ระยะโค้งจากหน้า (-z) ไปทาง +x · R(y) หรือค่าคงที่ · o = ออกนอก
    Rf = R if callable(R) else (lambda y: R); R0 = Rf(1.5)
    def F(a, y, o):
        t = a / R0; r = Rf(y) + o; return (cx + math.sin(t) * r, y, cz - math.cos(t) * r)
    F.R0 = R0; F.arc = lambda k: [-math.pi * R0 + 2 * math.pi * R0 * i / k for i in range(1, k)]
    return F
def tanF(cx, cz, r, th):      # กรอบแบนสัมผัสผนังกลมที่มุม th (ติดหน้าต่าง ประตู)
    s, c = math.sin(th), math.cos(th); return lambda a, y, o: (cx + s * (r + o) + c * a, y, cz - c * (r + o) + s * a)

def steps(H, P, L, seed=0):      # ขั้นหินหน้าประตู L = [(x0, x1, บน, z0, z1, จำนวนก้อน)] ยืนได้
    for x0, x1, yt, z0, z1, n in L:
        for i in range(n if H.hi else 1):
            a = mix(x0, x1, i / (n if H.hi else 1)); b = mix(x0, x1, (i + 1) / (n if H.hi else 1))
            H.box(ID, a + .008, b - .008, -.45, yt + H.rr(-.012, .004), z0 + H.rr(-.03, .02), z1, .045, 20, vm(SLAB, H.rr(.82, 1.04)), ('y-',), jit=.012)
        P.box((x0 + x1) / 2, (z0 + z1) / 2, 0, (x1 - x0) / 2, (z1 - z0) / 2, -.45, yt, True)
def quoins(H, x, z, sx, sz, y0, y1, n=7, col=SLAB):
    n = n if H.hi else 3; hh = (y1 - y0) / n
    for i in range(n):
        a, b = (.46, .28) if i & 1 else (.28, .46)
        H.hexa(lambda u, v, w: (x + sx * (.08 - a * u), y0 + hh * (i + .03 + .94 * v), z + sz * (.08 - b * w)), .035, 20, vm(col, .80 + .28 * ((i * 5 + (sz > 0)) % 7) / 6), (), 36, .7)
def plinth(H, F, a0, a1, door=None, top=.55, col=STONE, ww=.52):      # ฐานหินก่อสองแถว เว้นประตู
    holes = [dict(x=door, y=-.6, w=1.14, h=1.3, k=0)] if door is not None else []
    wall(H, F, a0, a1, -.5, top, holes, 20 if H.hi else 2, vm(col, .62) if H.hi else col, .12)
    if H.hi: courses(H, F, a0, a1, -.14, top - .03, holes, .035, col, .34, ww)
    for p, q in cut(a0, a1, [(door - .62, door + .62)] if door is not None else []):
        n = max(1, round((q - p) / .7)) if H.hi else 1
        for i in range(n):
            u0 = mix(p, q, i / n) + .006; u1 = mix(p, q, (i + 1) / n) - .006
            H.hexa(lambda u, v, w: F(mix(u0, u1, u), top - .03 + v * (.11 - .065 * w), mix(-.14, .06, w)), .018 if i & 1 else 0, 20, vm(SLAB, H.rr(.82, 1.02)), ('z-', 'y-'))
def planks(H, x0, x1, y, z0, z1, n, col=OAK, th=.065, axis='z'):      # พื้นกระดาน
    n = n if H.hi else 2
    for i in range(n):
        if axis == 'z': a, b = mix(z0, z1, i / n), mix(z0, z1, (i + 1) / n); H.box(ID, x0, x1, y - th, y, a + .008, b - .008, .01, 8, vm(col, .82 + .32 * ((i * 5) % 7) / 6))
        else: a, b = mix(x0, x1, i / n), mix(x0, x1, (i + 1) / n); H.box(ID, a + .008, b - .008, y - th, y, z0, z1, .01, 8, vm(col, .82 + .32 * ((i * 5) % 7) / 6))
def balus(H, P, p, q, y, h=.92, col=WOOD2, post=(1, 1), sp=.24):      # ราวลูกกรงกลึง (กันเดินตก)
    L = math.dist(p, q); d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); at = lambda t: (p[0] + d[0] * t, p[1] + d[1] * t)
    for k, t in ((0, 0), (1, L)):
        if post[k]:
            x, z = at(t); H.sweep([(x, y - .12, z), (x, y + h + .07, z)], .13, .13, col, 8, (0, 0, 1) if abs(d[0]) > abs(d[1]) else (1, 0, 0))
            H.ball((x, y + h + .14, z), .07, vm(col, 1.25), 8, 6 if H.hi else 4)
    a, b = at(0), at(L)
    H.sweep([(a[0], y + h, a[1]), (b[0], y + h, b[1])], .10, .09, vm(col, 1.15), 8, (0, 1, 0))
    n = max(1, round(L / (sp if H.hi else sp * 3.6)))
    for i in range(n):
        x, z = at((i + .5) * L / n)
        if H.hi: H.lathe((x, y, z), [(.032, 0), (.03, .10), (.055, .28), (.022, .48), (.03, h - .04)], 5, vm(col, .95), 8, sm=50)
        else: H.sweep([(x, y, z), (x, y + h, z)], .06, .05, col, 8, (0, 0, 1), False, 0, back=False)
    P.box((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, math.atan2(d[1], d[0]), L / 2, .06, y - .12, y + h + .02)
def crate(H, P, x, z, w=.55, h=.5, a=0, y=0, col=OAK):
    F = Fr(x, z, a); k = w / 2
    H.box(F, -k + .025, k - .025, y + .02, y + h - .025, -k + .025, k - .025, .01, 8, vm(col, .82), ('y-',))
    if H.hi:
        for sx in (-1, 1):
            for sz in (-1, 1): H.box(F, sx * k - .04, sx * k + .04, y, y + h, sz * k - .04, sz * k + .04, .012, 8, vm(col, .66), ('y-',))
        for yy in (y + .06, y + h - .06):
            for s in (-1, 1): H.box(F, -k, k, yy - .035, yy + .035, s * k - .025, s * k + .025, 0, 8, col, ('y-',)); H.box(F, s * k - .025, s * k + .025, yy - .035, yy + .035, -k, k, 0, 8, col, ('y-',))
    else: H.box(F, -k, k, y + h - .1, y + h, -k, k, 0, 8, col, ('y-',))
    if y < .3: P.box(x, z, a, k, k, y - .1, y + h, True)
def bench(H, P, x, z, w=1.3, a=0, col=OAK):      # ม้านั่งมีพนัก หันหน้าไป -z ของตัวเอง
    F = Fr(x, z, a); k = w / 2
    for i in (0, 1): H.box(F, -k, k, .40, .455, -.18 + i * .17, -.03 + i * .17, .012, 8, vm(col, 1 + .1 * i))
    for s in (-1, 1):
        H.sweep([F(s * (k - .09), -.05, -.13), F(s * (k - .09), .42, -.12)], .07, .07, WOOD2)
        H.sweep([F(s * (k - .09), -.05, .14), F(s * (k - .09), .42, .13), F(s * (k - .09), .92, .24)], .07, .07, WOOD2)
    H.sweep([F(-k, .80, .20), F(k, .80, .20)], .16, .04, vm(col, 1.05), 8, (0, 0, 1))
    P.box(x, z, a, k, .2, -.1, .455)
def sack(H, x, z, s=1, y=0, col=(.78, .66, .44)):
    H.lathe((x, y, z), [(.19 * s, -.02), (.27 * s, .10 * s), (.26 * s, .32 * s), (.17 * s, .50 * s), (.08 * s, .57 * s), (.12 * s, .66 * s), (1e-5, .62 * s)], 9 if H.hi else 5, col, 18, sm=60)
    if H.hi: H.lathe((x, y, z), [(.09 * s, .545 * s), (.10 * s, .57 * s), (.088 * s, .595 * s)], 8, vm(col, .45), 8)
def signboard(H, a, y, F, out=.55, w=.66, hh=.6, col=(.16, .26, .20), icon=None):      # ป้ายแขวนบนแขนเหล็ก ยื่นตั้งฉากผนัง
    G = lambda u, v, t: F(a + t, y + v, out * .5 + .08 + u)      # u = ตามแขน t = ความหนา
    H.sweep([F(a, y + hh / 2 + .16, 0), F(a, y + hh / 2 + .16, out + w * .5)], .035, .035, IRON, 13, vs(F(1, 0, 0), F(0, 0, 0)))
    H.tube([F(a, y + hh / 2 - .22, .01), F(a, y + hh / 2 + .05, out * .3), F(a, y + hh / 2 + .14, out * .75)], .018, 4, IRON)
    for u in (-w * .35, w * .35): H.tube([G(u, hh / 2 + .16, 0), G(u, hh / 2 - .02, 0)], .01, 3, IRON)
    H.hexa(lambda u_, v, t: G(mix(-w / 2, w / 2, u_), mix(-hh / 2, hh / 2, v), mix(-.035, .035, t)), .02, 8, vm(WOOD2, 1.1))
    for s in (-1, 1):
        H.poly([G(u, v, s * .037) for u, v in ((-w / 2 + .06, -hh / 2 + .06), (w / 2 - .06, -hh / 2 + .06), (w / 2 - .06, hh / 2 - .06), (-w / 2 + .06, hh / 2 - .06))], vs(G(0, 0, s), G(0, 0, 0)), 0, col, None, 10, 0)
        if icon: icon(lambda u, v, t=0, s=s: G(u * s, v, s * (.045 + t)), vs(G(0, 0, s), G(0, 0, 0)))

# ---------- แผ่นหลังคาเรียงบนผิวใดๆ: P(u, t) u 0..1 ตามแนวชายคา t 0 สัน 1 ชาย ----------
def tiles(H, P, col, group, rows, wid, m=11, out=None, thick=.03, lift=.05, wrap=False, moss=0, under=True):
    hi = H.hi
    def N(u, t):
        a = vs(P(u + .004, t), P(u - .004, t)); b = vs(P(u, t + .01), P(u, t - .01)); n = vn(vx(b, a))
        return vm(n, -1) if out and vd(n, vs(P(u, t), out(u, t))) < 0 else n
    def at(u, t, l): return va(P(u, t), N(u, t), l)
    K = max(4, round(wid(.6) / (.6 if hi else 1.2)))
    for k in range(K):
        for j in range(3 if hi else 2):
            u0, u1 = k / K, (k + 1) / K; t0, t1 = max(.02, j / (3 if hi else 2)), (j + 1) / (3 if hi else 2)
            Q = [P(u0, t0), P(u1, t0), P(u1, t1), P(u0, t1)]; n = N((u0 + u1) / 2, (t0 + t1) / 2)
            H.poly(Q, n, 0, vm(col, .52), None, 60, .6, group)
            if under: H.poly([at(u0, t0, -.11), at(u1, t0, -.11), at(u1, t1, -.11), at(u0, t1, -.11)], vm(n, -1), 8, vm(WOOD, 1.1), None, 60, .7, group)
    R = rows if hi else max(2, round(rows * .5))
    for r in range(R):
        lo = 1 - r / R; up = max(0, lo - 1.5 / R); W = wid(lo); n = max(3, round(W / (.44 if hi else .85))); off = (r & 1) * .5
        for i in range(n if wrap else n + 1):
            a, b = (i - off) / n, (i + 1 - off) / n
            if not wrap: a, b = max(0, a), min(1, b)
            if b - a < .25 / n: continue
            e = (b - a) * .025; a += e; b -= e; c = (a + b) / 2; h = (b - a) / 2
            g = H.R.random(); cc = vm(col, H.rr(.82, 1.14))
            if g < .07: cc = vm(col, .68)
            elif g > .96: cc = (col[0] * 1.12, col[1] * 1.3, col[2] * 1.12)
            if moss and r < 2 and H.R.random() < .06: cc = (.30, .24, .10)
            cc = tuple(round(v * 16) / 16 for v in cc)
            dl = H.rr(-.014, .018) * (10 / R); L = lift + H.rr(-.01, .014); d = .22 / R; nn = N(c, lo - .5 / R)
            pts = [(a, up, .006), (b, up, .006), (b, lo - d + dl, L), (c + h * .46, lo + dl, L + .006), (c - h * .46, lo + dl, L + .006), (a, lo - d + dl, L)] if hi else [(a, up, .006), (b, up, .006), (b, lo - d + dl, L), (c, lo + dl, L), (a, lo - d + dl, L)]
            H.poly([at(*p) for p in pts], nn, m, cc, [(p[0] * W, 6 + p[1] * 4) for p in pts], 30, .5, group + 't')
            if hi and thick:
                for k in range(2, 5):
                    p, q = pts[k], pts[k + 1]; A, B = at(*p), at(*q); C, D = at(q[0], q[1], q[2] - thick), at(p[0], p[1], p[2] - thick)
                    H.poly([A, B, C, D], va(vs(P(c, min(1.02, lo + .05)), P(c, lo - .02)), nn, .2), 0, vm(cc, .62), None, 20, .4, group + 't')
# หลังคาหมุนรอบแกนตั้ง (กรวยหมวกแม่มด โดมกังหัน): r(t) y(t) ศูนย์เอียง c(t)
def revroof(H, cx, cz, r, y, col, group, rows, cen=None, m=11, sz=1.0, eave=True, trim=GOLD, under=True, moss=0):
    cen = cen or (lambda t: (0, 0))
    def P(u, t):
        a = u * TAU; ox, oz = cen(t); q = max(.004, r(t)); return (cx + ox + math.cos(a) * q, y(t), cz + oz + math.sin(a) * q * sz)
    out = lambda u, t: (cx + cen(t)[0], y(t) - .6, cz + cen(t)[1])
    tiles(H, P, col, group, rows, lambda t: TAU * max(.12, r(t)), m, out, wrap=True, under=under, moss=moss)
    n = 24 if H.hi else 10
    if eave:
        H.sweep([va(P(i / n, 1), (0, -.07, 0)) for i in range(n + 1)], .15, .09, WOOD2, 8, (0, 1, 0), False, 0)
        if trim and H.hi: H.sweep([P(i / n, 1.006) for i in range(n + 1)], .035, .05, trim, 13, (0, 1, 0), False, 0, back=False)
    return P

# ---------- ใบพัดกังหัน: จุดเก็บดุมกับพิกัดในระนาบใบ เชดเดอร์ของเกมหมุนให้ (วัสดุ 15) · e = ลึกตามแกน ----------
def sails(H, hub, L, w, cloth, ax=(0, -1)):      # ax = แกนหมุน (x, z)
    def quad(P, col):
        k = len(H.bl)
        for x, r, e in P: H.bl.append((*hub, ax[0], 2 * clamp(e, -.49, .49), ax[1], *col, 15, x, r))
        H.bli.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
    for s in range(4):
        a = s * math.pi / 2 + .35; cs, sn = math.cos(a), math.sin(a); Q = lambda x, r, e: (x * cs - r * sn, x * sn + r * cs, e)
        tw = lambda x: -.16 * max(0, x) / w
        def bx(x0, x1, r0, r1, e0, e1, col):
            f = lambda x, r, e: Q(x, r, e + tw(x))
            quad([f(x0, r0, e1), f(x1, r0, e1), f(x1, r1, e1), f(x0, r1, e1)], col); quad([f(x0, r0, e0), f(x1, r0, e0), f(x1, r1, e0), f(x0, r1, e0)], vm(col, .65))
            for x in (x0, x1): quad([f(x, r0, e0), f(x, r0, e1), f(x, r1, e1), f(x, r1, e0)], vm(col, .8))
            for r in (r0, r1): quad([f(x0, r, e0), f(x1, r, e0), f(x1, r, e1), f(x0, r, e1)], vm(col, .85))
        bx(-.085, .085, .12, L + .045, -.075, .06, WOOD2); r0 = L * .22; m = 10 if H.hi else 4
        for i in range(m + 1):
            r = mix(r0, L * .985, i / m); bx(-.14, w, r - .022, r + .022, -.02, .02, OAK)
        for x in ((-.14, w * .34, w * .67, w) if H.hi else (w,)): bx(x - .024, x + .024, r0 - .02, L * .985 + .02, -.05, -.004, OAK)
        n = 5 if H.hi else 2; full = 1.0 if s & 1 else .68      # ใบคู่หนึ่งม้วนผ้าครึ่งหนึ่ง
        for i in range(n):
            g0, g1 = mix(r0 + .08, L * .97, i / n), mix(r0 + .08, L * .97, (i + 1) / n); f = lambda x, r: Q(x, r, -.07 + tw(x) - .06 * math.sin(math.pi * clamp(x / w, 0, 1)) - .01 * (i & 1))
            for j in range(2): quad([f(.10 + (w * full - .10) * j / 2, g0), f(.10 + (w * full - .10) * (j + 1) / 2, g0), f(.10 + (w * full - .10) * (j + 1) / 2, g1), f(.10 + (w * full - .10) * j / 2, g1)], vm(cloth, .93 + .1 * (i & 1)))
