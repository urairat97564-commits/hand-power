from kit import *
BARK = (.50, .40, .30); PL = (.52, .34, .20)
# ต้นไม้โลก: ลำต้นยักษ์ รากพูพอน กิ่งใหญ่ บันไดวน ชานไม้สองชั้น สะพานเชือก (พุ่มใบ = ต้นไม้ในเกมปลูกบนปลายกิ่ง · P.T)
ROOT = [(.2, 7.2, 1.0), (1.15, 5.6, .8), (2.05, 7.8, 1.05), (3.0, 6.0, .85), (3.95, 7.6, 1.0), (4.85, 5.8, .8), (5.6, 7.0, .95)]
def trunkR(a, z):
    r = 2.35 + 1.15 * math.exp(-z / 1.6) - .045 * z; f = math.exp(-max(z, 0) / 1.9)
    for b, L, k in ROOT: d = (a - b + math.pi) % TAU - math.pi; r += f * 1.35 * k * math.exp(-(d / .23) ** 2) + .10 * math.exp(-(d / .3) ** 2)
    if z > 11.5: r *= math.sqrt(max(.02, 1 - ((z - 11.5) / 3.6) ** 2))
    return r * (1 + .03 * math.sin(a * 5 + z * .5) + .018 * math.sin(a * 11 - z * .8)) + .10 * noise.noise(Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, z * .35)))
def ribs(k): return lambda a, t, i: 1 + .07 * math.sin(a * 5 + i * .3) + .04 * math.sin(a * 9 - i * .5 + k)
def rail(P, pts, posts=True, h=.95, sag=.12, sol=True):      # ราวเชือก: จุดตามขอบ
    for i, p in enumerate(pts):
        if posts: P.add(lathe([(.06, -.12), (.065, h - .04), (.045, h), (0, h + .02)], P.seg(8, 5)), 8, WOOD2, lambda co, n: (co.z, math.atan2(co.y, co.x) * .07), 50, None, T_(*p))
    if P.hi:
        for a, b in zip(pts, pts[1:]):
            for hh in (h - .1, h * .5): n = 6; P.add(tube([tuple(lerp(a[k], b[k], t / n) + (hh - sag * math.sin(math.pi * t / n) if k == 2 else 0) for k in range(3)) for t in range(n + 1)], .022, 5, cap=False), 8, (.62, .50, .32), 'own', 60)
def lamp(P, x, y, z, k=1.3):
    P.add(lathe([(.02, .24 * k), (.15 * k, .13 * k), (.13 * k, .11 * k), (.09 * k, .11 * k)], P.seg(8, 5)), 13, IRON, 'box', 30, None, T_(x, y, z)); P.add(lathe([(.085 * k, .11 * k), (.108 * k, 0), (.08 * k, -.12 * k)], P.seg(8, 5)), 5, (1, .72, .34), 'box', 60, None, T_(x, y, z)); P.add(lathe([(.10 * k, -.12 * k), (.10 * k, -.16 * k), (0, -.2 * k)], P.seg(8, 5)), 13, IRON, 'box', 30, None, T_(x, y, z)); P.L.append([x, z, y])
def deck(P, z, r0, r1, col=PL, n=None, hole=None):      # ชานไม้วงแหวนรอบต้น แผ่นไม้เป็นรัศมี
    n = n or P.seg(64, 20); R00 = r0
    for i in range(n):
        a = TAU * i / n
        r0 = R00
        if hole and (a - hole[0]) % TAU < hole[1]: r0 = hole[2]
        w0, w1 = TAU * r0 / n - .015, TAU * r1 / n - .02; t = .10; k = P.rr(-.05, .05) if P.hi else 0; V = [(r0, -w0 / 2, -t), (r1 + k, -w1 / 2, -t), (r1 + k, w1 / 2, -t), (r0, w0 / 2, -t), (r0, -w0 / 2, 0), (r1 + k, -w1 / 2, 0), (r1 + k, w1 / 2, 0), (r0, w0 / 2, 0)]
        b = bmesh.new(); vs = [b.verts.new(v) for v in V]; [b.faces.new([vs[j] for j in f]) for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))]; baked(P, b, 8, tint(col, .82 + .09 * (i * 7 % 5)), lambda co, n_, i=i: (co.x + i * .37, co.y + i * .29), T_(0, 0, z, a), 30)
def worldtree(P):
    n, H = P.seg(112, 36), [-.8, -.2, .1, .35, .6, .9, 1.25, 1.65, 2.1, 2.7, 3.5, 4.5, 5.6, 6.8, 8, 9.2, 10.4, 11.6, 12.6, 13.5, 14.3, 15] if P.hi else [-.8, .1, .8, 1.8, 3.5, 6, 9, 12, 13.5, 15]
    b = bmesh.new(); ul = b.loops.layers.uv.new('u'); G = [[b.verts.new((trunkR(TAU * j / n, z) * math.cos(TAU * j / n) + .25 * math.sin(z * .22), trunkR(TAU * j / n, z) * math.sin(TAU * j / n), z)) for j in range(n)] for z in H]
    for i in range(len(H) - 1):
        for j in range(n):
            f = b.faces.new((G[i][j], G[i][(j + 1) % n], G[i + 1][(j + 1) % n], G[i + 1][j]))
            for l, (u, v) in zip(f.loops, ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))): l[ul].uv = (u / n * 5 * 256, H[v] / .36 * 256 * .34)
    b.faces.new(G[-1])
    moss = lambda c, nn: (lerp(1, .62, m), lerp(1, 1.02, m), lerp(1, .42, m)) if (m := max(0, min(1, (nn.z * .9 + .25) * (1.2 - c.z / 5)))) > 0 else 1.0
    P.add(b, 22, BARK, 'own', 80, moss)
    for z0, z1 in ((-1, 1.2), (1.2, 2.6), (2.6, 5), (5, 9), (9, 15)): zm = z0 + (z1 - z0) * .4; r = sum(trunkR(TAU * i / 40, max(zm, .2)) for i in range(40)) / 40 * (.93 if z0 < 1 else .98); P.cyl(.25 * math.sin(zm * .22), 0, r, z0, z1)
    # รากใหญ่เลื้อยบนดิน (เดินไต่ได้)
    for k, (a, L, w) in enumerate(ROOT):
        pts = []; m = 9
        for i in range(m): t = i / (m - 1); r = 2.9 + (L - 2.4) * t; g = a + .30 * math.sin(t * 3 + k * 1.7) * t; pts.append((r * math.cos(g), r * math.sin(g), 1.05 * w * (1 - t) ** 1.7 - .06 - .42 * t * t))
        c = cat(pts, P.seg(4, 1)); b = tube(c, [w * lerp(.62, .16, (i / (len(c) - 1)) ** .8) for i in range(len(c))], P.seg(12, 6), shape=ribs(k)); 
        U = b.loops.layers.uv['u']
        for f in b.faces:
            for l in f.loops: u = l[U].uv; l[U].uv = (u.y * 256, u.x * 180)
        P.add(b, 22, BARK, 'own', 80, moss); P.grid(b, .25)
    # กิ่งยักษ์
    B = [(0.35, 8.2, 15.2, .95, 2.15, 0), (1.35, 7.4, 17.6, .85, 2.0, 1), (2.3, 8.6, 14.6, .95, 2.2, 0), (3.35, 7.6, 17.2, .85, 2.0, 1), (4.25, 8.4, 15.4, .95, 2.15, 1), (5.35, 7.8, 17.0, .85, 2.0, 0), (0.9, 2.6, 19.4, .9, 2.2, 0)]
    for k, (a, L, z, w, s, d) in enumerate(B):
        pts = [(1.0 * math.cos(a), 1.0 * math.sin(a), 12.0), ((1.2 + L * .28) * math.cos(a), (1.2 + L * .28) * math.sin(a), lerp(12.2, z, .42)), ((1 + L * .62) * math.cos(a + .10), (1 + L * .62) * math.sin(a + .10), lerp(12, z, .78)), (L * math.cos(a), L * math.sin(a), z + .3)]
        c = cat(pts, P.seg(6, 2)); b = tube(c, [w * lerp(1.15, .46, (i / (len(c) - 1)) ** .7) for i in range(len(c))], P.seg(16, 7), shape=ribs(k)); U = b.loops.layers.uv['u']
        for f in b.faces:
            for l in f.loops: u = l[U].uv; l[U].uv = (u.y * 256, u.x * 180)
        P.add(b, 22, BARK, 'own', 80, moss); P.T.append([d, L * math.cos(a), z + .3 - 3.1 * s, L * math.sin(a), s, a * 1.7])
        for i in range(len(pts) - 1): p, q = Vector(pts[i]), Vector(pts[i + 1]); P.bar((p.x, p.y, p.z + w * .75), (q.x, q.y, q.z + w * .6), w * 1.5, w * 1.5)
        for sgn, t in ((1, .5), (-1, .68)):      # กิ่งแยก
            i = int(t * (len(c) - 1)); o = c[i]; g = a + sgn * .75; e = o + Vector((math.cos(g) * 3.2, math.sin(g) * 3.2, 1.7)); mid = (o + e) / 2 + Vector((0, 0, -.25)); cc = cat([o, mid, e], P.seg(4, 2)); b = tube(cc, [w * lerp(.5, .2, j / (len(cc) - 1)) for j in range(len(cc))], P.seg(9, 5), shape=ribs(k + 3)); U = b.loops.layers.uv['u']
            for f in b.faces:
                for l in f.loops: u = l[U].uv; l[U].uv = (u.y * 256, u.x * 180)
            P.add(b, 22, BARK, 'own', 80, moss)
            if k < 6: P.T.append([1 if d == 0 else 0, e.x, e.z - 3.0 * 1.25, e.y, 1.25, g])
    # บันไดวนรอบต้น: พื้น → ชานล่าง (8.4) → ชานบน (12.0)
    def spiral(z0, z1, a0, dirn, r0, w, rise=.28):
        N = round((z1 - z0) / rise); rs = (z1 - z0) / N; pts = []; a = a0
        for i in range(N):
            z = z0 + (i + 1) * rs; R0 = max(r0, trunkR(a % TAU, z) - .15); rm = R0 + w / 2; da = .60 / rm; X, Y = rm * math.cos(a), rm * math.sin(a); b = cube(w, .66, .11, .02 if P.hi else 0); jit(b, .012, i, 2) if P.hi else None
            baked(P, b, 8, tint(PL, .84 + .08 * (i * 5 % 4)), lambda co, nn, i=i: (co.x + i * .41, co.y + i * .3), T_(X, Y, z - .055, a), 30); P.box(X, Y, a, w / 2, .33, z - .16, z)
            if P.hi or i % 2: beam(P, ((R0 + w - .15) * math.cos(a), (R0 + w - .15) * math.sin(a), z - .12), ((R0 - .3) * math.cos(a), (R0 - .3) * math.sin(a), z - 1.0), .11, .11, WOOD2, 8, .015, 0, i)
            if i % 3 == 1 or i == N - 1: pts.append(((R0 + w - .07) * math.cos(a), (R0 + w - .07) * math.sin(a), z))
            a += dirn * da
        rail(P, pts); return a
    a1 = spiral(.12, 8.4, -.9, 1, 2.2, 1.5)
    hw = 1.55; ho = a1 - hw; deck(P, 8.4, 1.9, 5.6, hole=(ho, hw, 4.05)); P.cyl(0, 0, 5.5, 8.28, 8.4, ri=4.05); m = 20
    for i in range(m): a = a1 + (TAU - hw) * (i + .5) / m; P.box(3.05 * math.cos(a), 3.05 * math.sin(a), a, 1.05, (TAU - hw) / m * 4.1 / 2 + .02, 8.28, 8.4)
    rail(P, [(4.12 * math.cos(ho + hw * i / 4), 4.12 * math.sin(ho + hw * i / 4), 8.4) for i in range(4)])
    for i in range(12):
        a = TAU * i / 12
        if (a - ho + .12) % TAU < hw + .24: continue
        beam(P, (5.1 * math.cos(a), 5.1 * math.sin(a), 8.24), (1.9 * math.cos(a), 1.9 * math.sin(a), 6.2), .2, .24, WOOD2, 8, .03, .01, i); beam(P, (1.8 * math.cos(a), 1.8 * math.sin(a), 8.2), (5.45 * math.cos(a), 5.45 * math.sin(a), 8.2), .16, .18, WOOD, 8, .02, 0, i)
    # ช่องที่บันไดขึ้นมาถึง: เปิดราวไว้
    ar = [TAU * i / 20 for i in range(21)]; op = a1 % TAU; P.S = P.S; run = []
    for a in ar + [None]:
        if a is None or False:
            if len(run) > 1: rail(P, run)
            run = []
        else: run.append((5.42 * math.cos(a), 5.42 * math.sin(a), 8.4))
    # กระท่อมเล็กบนชาน + โคม + ม้านั่ง
    a2 = spiral(8.4, 12.04, a1 + 1.25, 1, 2.05, 1.35); 
    for i in range(P.seg(26, 9)):
        nn = P.seg(26, 9); a = a2 + .25 + 2.3 * (i + .5) / nn; w = 2.3 * 3.6 / nn; b = cube(2.5, w - .02, .1, .012 if P.hi else 0); baked(P, b, 8, tint(PL, .82 + .09 * (i * 7 % 5)), lambda co, nn_, i=i: (co.x + i * .37, co.y + i * .29), T_(3.35 * math.cos(a), 3.35 * math.sin(a), 11.99, a), 30); 
    for i in range(10): a = a2 + .25 + 2.3 * (i + .5) / 10; P.box(3.35 * math.cos(a), 3.35 * math.sin(a), a, 1.25, .56, 11.92, 12.04)
    for i in range(4): a = a2 + .4 + 2.0 * i / 3; beam(P, (4.4 * math.cos(a), 4.4 * math.sin(a), 11.9), (1.9 * math.cos(a), 1.9 * math.sin(a), 10.3), .18, .2, WOOD2, 8, .03, .01, i)
    rail(P, [(4.5 * math.cos(a), 4.5 * math.sin(a), 12.04) for a in [a2 + .3 + 2.2 * i / 6 for i in range(7)]])
    for a, r, z in ((a1 + .7, 5.3, 9.75), (a1 + 2.8, 5.3, 9.75), (a1 + 4.6, 5.3, 9.75), (a2 + 1.4, 4.4, 13.4), (-.95, 4.6, 2.5)):
        x, y = r * math.cos(a), r * math.sin(a); z0 = z - 1.35 if z > 3 else 0; P.add(lathe([(.07, 0), (.055, z - z0 + .45)], P.seg(8, 5)), 8, WOOD2, 'box', 60, None, T_(x, y, z0)); beam(P, (x, y, z + .4), (x + .42 * math.cos(a), y + .42 * math.sin(a), z + .4), .06, .06, WOOD2, 8, 0, 0); lamp(P, x + .38 * math.cos(a), y + .38 * math.sin(a), z + .06)
    for i, a in enumerate((a1 + 3.4, a1 + 3.95)): x, y = 4.75 * math.cos(a), 4.75 * math.sin(a); block(P, x, y, 8.82, .42, 1.6, .08, a, PL, 8, .015, i, 0, 0, .004); [block(P, x + s * .6 * -math.sin(a), y + s * .6 * math.cos(a), 8.6, .34, .1, .4, a, WOOD2, 8, .01, i) for s in (-1, 1)]; P.box(x, y, a, .21, .8, 8.4, 8.86)
    # ประตูวิเศษที่โคนต้น: ซุ้มรากเรืองแสง
    a = 2.55; R = trunkR(a, 1.2) + .02; m = T_(R * math.cos(a), R * math.sin(a), 0, a); 
    b = bmesh.new(); vs = [b.verts.new((0.02, .62 * math.cos(t), max(0, 1.25 + .85 * math.sin(t))) if 0 <= t <= math.pi else (0, 0, 0)) for t in [math.pi * i / 12 for i in range(13)]] + [b.verts.new((0.35, -.62, 0)), b.verts.new((.35, .62, 0))]; b.faces.new(vs); P.add(b, 10, (.05, .42, .38), 'box', 20, None, m, 0)
    P.add(tube([(.12 + (.33 if z < .1 else .12 * (z < 1)), y, z) for y, z in [(-.78, 0), (-.76, .6), (-.74, 1.25), (-.55, 1.85), (0, 2.22), (.55, 1.85), (.74, 1.25), (.76, .6), (.78, 0)]], .15, P.seg(9, 5), shape=ribs(1)), 22, BARK, lambda co, n: (co.y * 256, co.z * 256), 80, None, m)
MODELS = dict(worldtree=(worldtree, 0))
