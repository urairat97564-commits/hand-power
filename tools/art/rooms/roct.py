# โครงห้องแปดเหลี่ยมสองชั้น (กังหัน: ห้อง 4 กับ 9)
from rk import *
AP, H, GY, GZ, APEX = 3.97, 4.9, 2.9, 1.0, 6.2
HS = AP * math.tan(math.pi / 8); DIAG = AP * math.sqrt(2)
I = lambda a, b, c: (a, b, c)

def side(k):      # กรอบผนังด้านที่ k (0 = ประตู) · a ตามผนัง · o เข้าห้อง
    t = k * math.pi / 4; s, c = math.sin(t), math.cos(t)
    return lambda a, y, o: (s * (AP - o) + c * a, y, -c * (AP - o) + s * a)
def at(k, a=0.0, o=0.0):      # (x, z, มุมหันเข้าห้อง)
    p = side(k)(a, 0, o); return (p[0], p[2], k * math.pi / 4 + math.pi)
def span(x, pad=.0):
    q = min(AP, DIAG - abs(x)) + pad
    return None if q <= 0 else (-q, q)

def eyes_oct():
    o = []
    for y in (.35, 1.0, 1.7, 2.4, 3.3, 4.2):
        for r, n in ((0, 1), (1.4, 8), (2.7, 14), (3.3, 18)):
            for i in range(n):
                a = i / n * TAU + .13; p = (math.cos(a) * r, y, math.sin(a) * r)
                if not (abs(y - GY) < .35 and p[2] > GZ - .1): o.append(p)
    return o + [(0, 1.2, -4.1)]

def oct_shell(R, wallc, wallm, wood, floor, doorcol, windows, winframe, curtain=None, rail=None, stair_c=None, roofc=None):
    hi = R.hi; rail = rail or wood; stair_c = stair_c or floor; roofc = roofc or vm(floor, 1.05)
    dh = R.door_hole(0)
    for k in range(8):
        F = side(k); holes = [dict(h) for kk, h in windows if kk == k] + ([dh] if k == 0 else [])
        xs = [-HS + 2 * HS * i / 5 for i in range(1, 5)] if hi else [0]
        ys = [.6, 1.2, 1.8, 2.4, 3.0, 3.6, 4.2] if hi else [1.4, GY]
        wall(R, F, -HS - .02, HS + .02, 0, H + .04, holes, wallm, wallc, .5 if k == 0 else .26, xs=xs, ys=ys, uo=k * 3.3)
        for h in holes:
            if h.get('x') == 0 and h.get('y') == 0 and k == 0: continue
            R.window(F, h, .26, winframe, curtain=curtain if h['y'] < 2 else None)
        # เสามุม
        t = (k + .5) * math.pi / 4; rc = AP / math.cos(math.pi / 8) - .08; px, pz = math.sin(t) * rc, -math.cos(t) * rc
        R.sweep([(px, 0, pz), (px, H * .5, pz), (px, H + .02, pz)], .22, .2, wood, 8, (math.cos(t), 0, math.sin(t)), False)
        R.cyl(px, pz, .14, 0, H)
        # คานรอบบน กับจันทันกรวย
        R.sweep([F(-HS, H - .06, .07), F(HS, H - .06, .07)], .2, .14, wood, 8, (0, 1, 0), False)
        R.sweep([(px * .99, H - .08, pz * .99), (px * .55, H + (APEX - H) * .45 - .1, pz * .55), (px * .06, APEX - .16, pz * .06)], .16, .15, wood, 8, (math.cos(t), 0, math.sin(t)), False)
        a_, b_ = F(-HS - .02, H, -.02), F(HS + .02, H, -.02); apex = (0, APEX, 0)
        n = 4 if hi else 2
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            P = lambda p, q: tuple(mix(p[e], apex[e], q) for e in range(3))
            pts = [P(a_, t0), P(b_, t0)] + ([P(b_, t1), P(a_, t1)] if t1 < 1 else [apex])
            nn = (-math.sin(k * math.pi / 4), -1.5, math.cos(k * math.pi / 4))
            R.quad(pts, nn, vm(roofc, .9 + .2 * ((i + k) % 2)), 8, [(p[0] * math.cos(k * math.pi / 4) + p[2] * math.sin(k * math.pi / 4), i * .9 + (.9 if j > 1 else 0)) for j, p in enumerate(pts)])
    R.turn(0, APEX - .36, 0, [(1e-4, -.02), (.16, .04), (.26, .18), (.3, .34)], wood, 8, 16)
    R.exit_door(side(0), dh, doorcol)
    R.floor_planks(lambda x: span(x, .06), -AP - .04, AP + .04, floor, .29)
    for k in range(8):
        F = side(k)
        for a, b in cut(-HS, HS, [(-.72, .72)] if k == 0 else []): R.b(F, a, b, -.02, .14, -.02, .04, vm(wood, 1.3), 8, .012, ('z-', 'y-'))
    # ---------- ชั้นลอย ----------
    R.floor_planks(lambda x: (lambda q: None if q is None or q[1] <= GZ else (GZ, q[1]))(span(x, .03)), -AP, AP, vm(floor, 1.06), .27, GY)
    for i in range(14):
        a, b = -AP + 2 * AP * i / 14, -AP + 2 * AP * (i + 1) / 14
        za, zb = min(AP, DIAG - abs(a)), min(AP, DIAG - abs(b))
        R.quad([(a, GY - .15, GZ), (b, GY - .15, GZ), (b, GY - .15, zb + .02), (a, GY - .15, za + .02)], (0, -1, 0), vm(floor, .75), 8, [(GZ, a), (GZ, b), (zb, b), (za, a)])
    R.b(I, -AP - .02, AP + .02, GY - .24, GY + .004, GZ - .07, GZ + .1, wood, 8, .03)
    for x in (-2.4, -.8, .8, 2.4): R.b(I, x - .07, x + .07, GY - .32, GY - .14, GZ + .08, min(AP, DIAG - abs(x)) + .02, vm(wood, 1.1), 8, .022)
    R.b(I, -AP, AP, GY - .38, GY - .2, 2.45, 2.62, vm(wood, .95), 8, .025)
    R.solid(0, (GZ + DIAG - AP) / 2, 0, AP, (DIAG - AP - GZ) / 2, GY - .2, GY)
    for sg in (-1, 1): R.solid(sg * (AP - 1.0), (GZ + AP) / 2, 0, .55, (AP - GZ) / 2 - .35, GY - .2, GY)
    R.solid(0, (DIAG - AP + AP) / 2, 0, DIAG - AP, AP - (DIAG - AP) / 2 - (DIAG - AP) / 2, GY - .2, GY)
    for x in (-1.9, 1.7):
        R.turn(x, 0, GZ + .02, [(.14, 0), (.13, .12), (.085, .2), (.08, 1.3), (.1, 1.4), (.08, 1.5), (.075, 2.5), (.13, 2.68)], wood, 8, 12); R.cyl(x, GZ + .02, .12, 0, GY - .2)
    balus(R, R.P, (-AP + .03, GZ), (2.68, GZ), GY, .92, rail, (1, 1), .27)
    # บันไดขวา
    n = 15; z0 = -1.70; tr = (GZ - z0) / n; rise = GY / n; x0, x1 = 2.72, 3.62
    for i in range(n):
        za, zb, top = z0 + i * tr, z0 + (i + 1) * tr, (i + 1) * rise
        R.b(I, x0 - .04, x1 + .02, top - .055, top, za - .035, zb, stair_c, 8, .012)
        R.quad([(x0, top - rise, za), (x1, top - rise, za), (x1, top - .05, za), (x0, top - .05, za)], (0, 0, -1), vm(wood, 1.3), 8)
        for x, sg in ((x0, -1), (x1, 1)): R.quad([(x, 0, za), (x, 0, zb), (x, top - .05, zb), (x, top - .05, za)], (sg, 0, 0), vm(wood, 1.5), 8, [(za, 0), (zb, 0), (zb, top), (za, top)])
        R.solid((x0 + x1) / 2, (za + zb) / 2, 0, (x1 - x0) / 2, tr / 2, 0, top)
        if i % (1 if hi else 3) == 0: R.rod((x0 + .05, top - .02, (za + zb) / 2), (x0 + .05, top + .86, (za + zb) / 2), .024, rail, 8, 6, False)
    R.sweep([(x0 + .05, rise + .86, z0 + tr / 2), (x0 + .05, GY + .86, GZ - tr / 2), (x0 + .05, GY + .9, GZ + .03)], .1, .085, vm(rail, 1.3), 8, (1, 0, 0))
    R.sweep([(x0 + .05, -.02, z0 + .05), (x0 + .05, rise + .93, z0 + .05)], .12, .12, wood, 8, (0, 0, 1)); R.blob(I, (x0 + .05, rise + 1.0, z0 + .05), (.08, .08, .08), BRASS, 13, 12, 8, 1)
    for i in range(0, n, 3): R.solid(x0 + .03, z0 + (i + 1.5) * tr, 0, .05, tr * 1.5, (i + 1) * rise, (i + 3) * rise + .86, True)
    R.ceil = [[-AP, AP, -AP, GZ, 5.0], [-AP, AP, GZ, AP, GY - .3], [-AP, AP, GZ, AP, 5.0]]
    # ของแข็งผนัง
    for k in range(1, 8):
        x, z, _ = at(k, 0, -.15); R.solid(x, z, k * math.pi / 4, HS + .08, .15, -.1, H + .2)
    for sg in (-1, 1): R.solid(sg * (HS + .57) / 2, -AP - .3, 0, (HS - .57) / 2 + .1, .3, -.1, H + .2)
    R.solid(0, -AP - .65, 0, .65, .15, -.1, H + .2)
    R.door_pt = [0, -AP, 0.0]; R.spawn = [0, round(-AP + 1.1, 3)]

# ---------- เฟือง: แกน ax ผ่านจุด c ----------
def gear(R, c, ax, r, th, teeth, col, spokes=6, hub=.14):
    ax = vn(ax); u = vn(vx(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0))); v = vx(ax, u)
    P = lambda a, q, h: tuple(c[i] + (u[i] * math.cos(a) + v[i] * math.sin(a)) * q + ax[i] * h for i in range(3))
    n = max(16, teeth * 2) if R.hi else max(12, teeth)
    for i in range(n):      # วงนอก
        a, b = i / n * TAU, (i + 1) / n * TAU; m = (a + b) / 2; out = tuple(u[e] * math.cos(m) + v[e] * math.sin(m) for e in range(3))
        cc = vm(col, .9 + .2 * ((i // 2) % 2))
        for sg in (-1, 1): R.quad([P(a, r * .8, sg * th / 2), P(b, r * .8, sg * th / 2), P(b, r, sg * th / 2), P(a, r, sg * th / 2)], vm(ax, sg), cc, 8)
        R.quad([P(a, r, -th / 2), P(b, r, -th / 2), P(b, r, th / 2), P(a, r, th / 2)], out, vm(col, .85), 8)
        R.quad([P(a, r * .8, -th / 2), P(b, r * .8, -th / 2), P(b, r * .8, th / 2), P(a, r * .8, th / 2)], vm(out, -1), vm(col, .7), 8)
    for i in range(teeth):      # ฟัน
        a = i / teeth * TAU; w0, w1 = math.pi / teeth * .62, math.pi / teeth * .40; r1 = r + min(.12, r * .16); d = th * .42
        Q = [(a - w0, r - .012), (a + w0, r - .012), (a + w1, r1), (a - w1, r1)]
        for sg in (-1, 1): R.quad([P(t, q, sg * d) for t, q in Q], vm(ax, sg), vm(col, 1.15), 8)
        for k in (1, 2, 3):
            (t0, q0), (t1, q1) = Q[k], Q[(k + 1) % 4]; m = (t0 + t1) / 2 - a
            tang = tuple(-u[e] * math.sin(a) + v[e] * math.cos(a) for e in range(3)); out = tuple(u[e] * math.cos(a) + v[e] * math.sin(a) for e in range(3))
            R.quad([P(t0, q0, -d), P(t1, q1, -d), P(t1, q1, d), P(t0, q0, d)], out if k == 2 else (tang if k == 1 else vm(tang, -1)), col, 8)
    for i in range(spokes):
        a = i / spokes * TAU + .2
        R.sweep([P(a, hub * .6, 0), P(a, r * .84, 0)], r * .1 + .02, th * .7, vm(col, .95), 8, ax)
    R.rod(P(0, 0, -th * .8), P(0, 0, th * .8), hub, vm(col, .7), 8, 12)
    R.rod(P(0, 0, -th * .92), P(0, 0, th * .92), hub * .4, IRON2, 13, 8)
