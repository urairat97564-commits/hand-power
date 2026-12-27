from kit import *
import terr
def barkuv(b, r, tu=2.6, tv=2.6):      # ลายเปลือก: รอบท่อนเป็นจำนวนเต็ม ตามยาวสเกลเดียวกับลำต้น (เชดเดอร์คูณ .36 ในแกนยาว)
    U = b.loops.layers.uv['u']; per = max(1, round(TAU * r)); ar = max(1, round(TAU * r / tu))
    for f in b.faces:
        for l in f.loops: u = l[U].uv; l[U].uv = (u.y / per * ar * 256, u.x / tv / .36 * 256)
BARK = (.50, .40, .30); PL = (.52, .34, .20)
# ต้นไม้โลก: ลำต้นยักษ์ รากพูพอน กิ่งใหญ่ บันไดวน ชานไม้สองชั้น สะพานเชือก (พุ่มใบ = ต้นไม้ในเกมปลูกบนปลายกิ่ง · P.T)
ROOT = [(.2, 7.2, 1.0), (1.15, 5.6, .8), (2.05, 7.8, 1.05), (3.0, 6.0, .85), (3.95, 7.6, 1.0), (4.85, 5.8, .8), (5.6, 7.0, .95)]
def trunkR(a, z):
    r = 2.35 + 1.15 * math.exp(-z / 1.6) - .045 * z; f = math.exp(-max(z, 0) / 1.9)
    for b, L, k in ROOT: d = (a - b + math.pi) % TAU - math.pi; r += f * 1.35 * k * math.exp(-(d / .23) ** 2) + .10 * math.exp(-(d / .3) ** 2)
    if z > 11.5: r *= math.sqrt(max(.02, 1 - ((z - 11.5) / 3.6) ** 2))
    return r * (1 + .03 * math.sin(a * 5 + z * .5) + .018 * math.sin(a * 11 - z * .8)) + .10 * noise.noise(Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, z * .35)))
DA = 2.55      # ทิศประตูที่โคนต้น
def in_door(z0, z1, j, n): return z0 >= .09 and z1 <= 2.71 and abs((TAU * (j + .5) / n - DA + math.pi) % TAU - math.pi) < .3
def door(P, H, G, n, uvs):      # โพรงจริง: กรอบโค้งแกะสลัก ประตูไม้แง้ม ชั้นวางของ บันไดในโพรง แสงอุ่นอมเขียวลึกข้างใน
    c, sn = math.cos(DA), math.sin(DA); W3 = lambda r, t, z: Vector((r * c - t * sn, r * sn + t * c, z))
    def surf(t, z, push=0.0):      # จุดบนผิวลำต้นที่ระยะข้าง t
        g = DA + math.atan2(t, trunkR(DA, z))
        for _ in range(3): R = trunkR(g % TAU, z); g = DA + math.asin(max(-.9, min(.9, t / R)))
        return Vector(((R + push) * math.cos(g) + .25 * math.sin(z * .22), (R + push) * math.sin(g), z)), g
    A = [(-.7, .1), (-.7, .55), (-.7, .95)] + [(-.7 * math.cos(math.pi * i / 16), 1.35 + .7 * math.sin(math.pi * i / 16)) for i in range(17)] + [(.7, .95), (.7, .55), (.7, .1)]
    S = [surf(t, z) for t, z in A]; B = [W3(1.95, t * .93, z if z < .2 else z - .03) for t, z in A]
    # ผิวเปลือกระหว่างช่องที่เจาะกับซุ้มโค้ง
    rows = [i for i, z in enumerate(H) if .09 <= z <= 2.71]; cols = [j for j in range(n) if in_door(.1, 2.7, j, n)]; j0, j1 = min(cols), max(cols) + 1
    O = [(G[i][j0].co.copy(), uvs(j0, H[i])) for i in rows] + [(G[rows[-1]][j % n].co.copy(), uvs(j, H[rows[-1]])) for j in range(j0 + 1, j1)] + [(G[i][j1 % n].co.copy(), uvs(j1, H[i])) for i in rows[::-1]]
    I = [(p, uvs(g / TAU * n, p.z)) for p, g in S]
    def arclen(L):
        d = [0]
        for x, y in zip(L, L[1:]): d.append(d[-1] + (y[0] - x[0]).length)
        return [v / d[-1] for v in d]
    lo, li = arclen(O), arclen(I); b = bmesh.new(); ul = b.loops.layers.uv.new('u'); i = k = 0
    def tri(a, bb, cc):
        if (a[0] - bb[0]).length < 1e-4 or (cc[0] - bb[0]).length < 1e-4 or (a[0] - cc[0]).length < 1e-4: return
        T = [a, bb, cc]; nn = (bb[0] - a[0]).cross(cc[0] - a[0])
        if nn.dot(W3(1, 0, 0)) < 0: T = T[::-1]
        f = b.faces.new([b.verts.new(p) for p, _ in T])
        for l, (_, u) in zip(f.loops, T): l[ul].uv = u
    while i < len(O) - 1 or k < len(I) - 1:
        if k >= len(I) - 1 or (i < len(O) - 1 and lo[i + 1] <= li[k + 1]): tri(O[i], O[i + 1], I[k]); i += 1
        else: tri(O[i], I[k + 1], I[k]); k += 1
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); P.add(b, 22, BARK, 'own', 'keep')
    # ผนังโพรง พื้น ผนังลึก
    b = bmesh.new(); ul = b.loops.layers.uv.new('u'); axis = W3(2.5, 0, 1.1)
    for k in range(len(A) - 1):
        Q = [S[k][0], S[k + 1][0], B[k + 1], B[k]]; mid = sum(Q, Vector()) / 4; qd(b, ul, Q, [(k * .2, 0), ((k + 1) * .2, 0), ((k + 1) * .2, 1.3), (k * .2, 1.3)], axis - mid)
    qd(b, ul, [S[0][0], S[-1][0], B[-1], B[0]], [(0, 0), (1.4, 0), (1.4, 1.3), (0, 1.3)], (0, 0, 1))
    P.add(b, 8, (.34, .20, .11), 'own', 'keep', lambda co, nn: .35 + .65 * min(1, max(0, (co.x * c + co.y * sn - 1.95) / 1.0)))
    b = bmesh.new(); f = b.faces.new([b.verts.new(p) for p in B]); b.normal_update()
    if f.normal.dot(W3(1, 0, 0)) < 0: f.normal_flip()
    P.add(b, 10, (.06, .30, .26), 'box', 'keep')
    # กรอบซุ้ม: รากพันรอบ + ขอบไม้แกะ
    arch = cat([surf(t * 1.07, z + (.09 if z > 1 else 0), .07)[0] for t, z in A], P.seg(2, 1)); arch = [arch[0] - Vector((0, 0, .35))] + arch + [arch[-1] - Vector((0, 0, .35))]
    b = tube(arch, .16, P.seg(10, 6), shape=ribs(1)); barkuv(b, .16); P.add(b, 22, (.72, .56, .40), 'own', 80)
    P.add(tube([surf(t * .98, z, -.075)[0] for t, z in A], .07, P.seg(8, 5)), 8, (.52, .34, .18), 'own', 60)
    block(P, *W3(surf(0, .1)[0].xy.length - .05, 0, .02)[:2], -.035, .5, 1.6, .18, DA, STONE, 9, .05, 4)      # ธรณีประตู
    # บานประตูหัวมน แง้มเข้าใน (บานพับซ้าย)
    hr = surf(-.68, 1.0)[0].xy.length - .16; hinge = W3(hr, -.66, 0); ang = math.radians(50)
    d = W3(-math.sin(ang), math.cos(ang), 0); nn = Vector((-d.y, d.x, 0)); m = Matrix(((d.x, nn.x, 0, hinge.x), (d.y, nn.y, 0, hinge.y), (0, 0, 1, 0), (0, 0, 0, 1)))
    top = lambda x: 1.33 + math.sqrt(max(0, .66 ** 2 - (x - .66) ** 2))
    for k in range(5):
        x0, x1 = .264 * k, .264 * (k + 1) - .008; pr = [(x0, .13), (x1, .13)] + [(x, top(x)) for x in [x1 - (x1 - x0) * q / 3 for q in range(4)]]; q = len(pr)
        V = [(x, -.04, z) for x, z in pr] + [(x, .04, z) for x, z in pr]; F = [tuple(range(q)), tuple(range(2 * q - 1, q - 1, -1))] + [(i, i + q, (i + 1) % q + q, (i + 1) % q) for i in range(q)]
        P.add((V, F), 8, tint((.40, .23, .12), .85 + .08 * (k * 3 % 4)), lambda co, n_: (co.z, (co.x + co.y) * 2), 30, None, m)
    for z in (.45, 1.35):
        for s in (-.025, .025): block(P, *(m @ Vector((.6, s, 0))).to_tuple()[:2], z, 1.16, .07, .09, math.atan2(d.y, d.x), IRON, 13, .008, 1, 0, 0, 0)
    P.add(lathe([(.05, -.012), (.07, 0), (.05, .012), (.035, 0), (.05, -.012)], P.seg(12, 8)), 13, GOLD, 'box', 60, None, m @ T_(1.08, -.055, .95, 0, math.pi / 2))
    # ในโพรง: ชั้นวางของ ขวดเรืองแสง บันไดวน โคมอุ่น
    for z, t0, t1 in ((.95, -.6, .05), (1.45, -.5, .15)):
        beam(P, W3(2.08, t0, z), W3(2.08, t1, z), .26, .05, OAK, 8, .008, 0, int(z * 9))
        for k in range(3): q = W3(2.08, t0 + .12 + .2 * k, z + .02); P.add(lathe([(0, 0), (.055, .005), (.06, .09), (.025, .13), (.022, .18), (0, .18)], P.seg(10, 6)), 10 if k != 1 else 0, ((.08, .55, .48) if z > 1 else (.75, .42, .12)) if k != 1 else (.45, .2, .14), 'box', 60, None, T_(*q))
    for k in range(4):
        h = .2 * (k + 1); q = W3(2.16, .02 + .17 * k, .1 + h / 2); P.add(cube(.42, .17, h, .01 if P.hi else 0), 8, tint(PL, .8 + .08 * (k % 3)), uvrand(k), 30, None, T_(q.x, q.y, q.z, DA))
    lamp(P, *W3(2.55, 0, 1.78), .7); beam(P, W3(2.55, 0, 1.9), W3(2.55, 0, 2.08), .025, .025, IRON, 13, 0, 0)
def ribs(k): return lambda a, t, i: 1 + .07 * math.sin(a * 5 + i * .3) + .04 * math.sin(a * 9 - i * .5 + k)
def rail(P, pts, posts=True, h=.95, sag=.12, sol=True):      # ราวเชือก: จุดตามขอบ
    for i, p in enumerate(pts):
        if posts and not (i and (Vector(p) - Vector(pts[0])).length < .05): P.add(lathe([(.06, -.12), (.065, h - .04), (.045, h), (0, h + .02)], P.seg(8, 5)), 8, WOOD2, lambda co, n: (co.z, math.atan2(co.y, co.x) * .07), 50, None, T_(*p))
    if P.hi:
        for a, b in zip(pts, pts[1:]):
            for hh in (h - .1, h * .5): n = 6; P.add(tube([tuple(lerp(a[k], b[k], t / n) + (hh - sag * math.sin(math.pi * t / n) if k == 2 else 0) for k in range(3)) for t in range(n + 1)], .022, 5, cap=False), 8, (.62, .50, .32), 'own', 60)
def lamp(P, x, y, z, k=1.3):
    P.add(lathe([(.02, .24 * k), (.15 * k, .13 * k), (.13 * k, .11 * k), (.09 * k, .11 * k)], P.seg(8, 5)), 13, IRON, 'box', 30, None, T_(x, y, z)); P.add(lathe([(.085 * k, .11 * k), (.108 * k, 0), (.08 * k, -.12 * k)], P.seg(8, 5)), 10, (.92, .55, .18), 'box', 60, None, T_(x, y, z)); P.add(lathe([(.07 * k, -.11 * k), (.10 * k, -.12 * k), (.10 * k, -.16 * k), (0, -.2 * k)], P.seg(8, 5)), 13, IRON, 'box', 30, None, T_(x, y, z)); P.L.append([x, z, y])
def deck(P, z, r0, r1, col=PL, n=None, hole=None):      # ชานไม้วงแหวนรอบต้น แผ่นไม้เป็นรัศมี
    n = n or P.seg(64, 20); R00 = r0
    for i in range(n):
        a = TAU * i / n
        r0 = R00
        if hole and (a - hole[0]) % TAU < hole[1]: r0 = hole[2]
        w0, w1 = 2 * r0 * math.sin(math.pi / n) - .005, 2 * r1 * math.sin(math.pi / n) - .006; t = .10; k = P.rr(-.02, .02) if P.hi else 0; V = [(r0, -w0 / 2, -t), (r1 + k, -w1 / 2, -t), (r1 + k, w1 / 2, -t), (r0, w0 / 2, -t), (r0, -w0 / 2, 0), (r1 + k, -w1 / 2, 0), (r1 + k, w1 / 2, 0), (r0, w0 / 2, 0)]
        b = bmesh.new(); vs = [b.verts.new(v) for v in V]; [b.faces.new([vs[j] for j in f]) for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))]; baked(P, b, 8, tint(col, .82 + .09 * (i * 7 % 5)), lambda co, n_, i=i: (co.x + i * .37, co.y + i * .29), T_(0, 0, z, a), 30)
def worldtree(P):
    P.aoq = 20 if P.hi else 6
    n, H = P.seg(112, 36), [-.8, -.2, .1, .35, .6, .9, 1.25, 1.65, 2.1, 2.7, 3.5, 4.5, 5.6, 6.8, 8, 9.2, 10.4, 11.6, 12.6, 13.5, 14.3, 15] if P.hi else [-.8, .1, .8, 1.8, 2.7, 3.5, 6, 9, 12, 13.5, 15]
    b = bmesh.new(); ul = b.loops.layers.uv.new('u'); G = [[b.verts.new((trunkR(TAU * j / n, z) * math.cos(TAU * j / n) + .25 * math.sin(z * .22), trunkR(TAU * j / n, z) * math.sin(TAU * j / n), z)) for j in range(n)] for z in H]
    uvs = lambda j, z: (j / n * 5 * 256, z / .36 * 256 * .34)
    for i in range(len(H) - 1):
        for j in range(n):
            if in_door(H[i], H[i + 1], j, n): continue
            f = b.faces.new((G[i][j], G[i][(j + 1) % n], G[i + 1][(j + 1) % n], G[i + 1][j]))
            for l, (u, v) in zip(f.loops, ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))): l[ul].uv = uvs(u, H[v])
    b.faces.new(G[-1])
    moss = lambda c, nn: (lerp(1, .62, m), lerp(1, 1.02, m), lerp(1, .42, m)) if (m := max(0, min(1, (nn.z * .9 + .25) * (1.2 - c.z / 5)))) > 0 else 1.0
    P.add(b, 22, BARK, 'own', 80, moss)
    for z0, z1 in ((-1, 1.2), (1.2, 2.6), (2.6, 5), (5, 9), (9, 15)):
        zm = z0 + (z1 - z0) * .4; r = sum(trunkR(TAU * i / 40, max(zm, .2)) for i in range(40)) / 40 * (.93 if z0 < 1 else .98)
        if z0 > 2: P.cyl(.25 * math.sin(zm * .22), 0, r, z0, z1); continue
        for i in range(24):      # เว้นโพรงประตู: เข้าไปยืนได้
            g = TAU * (i + .5) / 24
            if abs((g - DA + math.pi) % TAU - math.pi) < .42: continue
            P.box(r / 2 * math.cos(g), r / 2 * math.sin(g), g, r / 2, r * math.tan(math.pi / 24), z0, z1)
        c, sn = math.cos(DA), math.sin(DA); R = trunkR(DA, max(zm, .2))
        Rj = math.sqrt(R * R - 1.0)
        for t in (-.95, .95): P.box(Rj / 2 * c - t * sn, Rj / 2 * sn + t * c, DA, Rj / 2, .27, z0, z1)
        P.box(.97 * c, .97 * sn, DA, .97, .7, z0, z1)
    P.box(2.6 * math.cos(DA), 2.6 * math.sin(DA), DA, .75, .7, -.8, .1)
    # รากใหญ่เลื้อยบนดิน (เดินไต่ได้)
    Gd = terr.local('worldtree', .6)
    for k, (a, L, w) in enumerate(ROOT):
        pts = []; m = 11
        for i in range(m):
            t = i / (m - 1); r = 2.9 + (L - 2.2) * t; g = a + .30 * math.sin(t * 3 + k * 1.7) * t; x, y = r * math.cos(g), r * math.sin(g); rr = w * lerp(.62, .04, t ** .9)
            pts.append((x, y, lerp(1.0 * w, min(Gd(x, y), .35) + rr * .45, min(1, t * 1.6) ** .8) - .06 - (rr * .9 + .14) * max(0, (t - .55) / .45) ** 1.5))
        c = cat(pts, P.seg(4, 1)); rads = [w * lerp(.62, .03, (i / (len(c) - 1)) ** .9) for i in range(len(c))]; b = tube(c, rads, P.seg(12, 6), cap=False, shape=ribs(k))
        barkuv(b, max(rads)); P.add(b, 22, BARK, 'own', 80, moss); P.grid(b, .25)
    # กิ่งยักษ์
    B = [(0.35, 8.2, 15.2, .95, 2.15, 0), (1.35, 7.4, 17.6, .85, 2.0, 1), (2.3, 8.6, 14.6, .95, 2.2, 0), (3.35, 7.6, 17.2, .85, 2.0, 1), (4.25, 8.4, 15.4, .95, 2.15, 1), (5.35, 7.8, 17.0, .85, 2.0, 0), (0.9, 2.6, 19.4, .9, 2.2, 0)]
    for k, (a, L, z, w, s, d) in enumerate(B):
        pts = [(1.0 * math.cos(a), 1.0 * math.sin(a), 12.0), ((1.2 + L * .28) * math.cos(a), (1.2 + L * .28) * math.sin(a), lerp(12.2, z, .42)), ((1 + L * .62) * math.cos(a + .10), (1 + L * .62) * math.sin(a + .10), lerp(12, z, .78)), (L * math.cos(a), L * math.sin(a), z + .3)]
        c = cat(pts, P.seg(6, 2)); b = tube(c, [w * lerp(1.15, .46, (i / (len(c) - 1)) ** .7) for i in range(len(c))], P.seg(16, 7), shape=ribs(k)); barkuv(b, w * 1.15)
        P.add(b, 22, BARK, 'own', 80, moss); P.T.append([d, L * math.cos(a), z + .3 - 3.1 * s, L * math.sin(a), s, a * 1.7])
        for i in range(len(pts) - 1): p, q = Vector(pts[i]), Vector(pts[i + 1]); P.bar((p.x, p.y, p.z + w * .75), (q.x, q.y, q.z + w * .6), w * 1.5, w * 1.5)
        for sgn, t in ((1, .5), (-1, .68)):      # กิ่งแยก
            i = int(t * (len(c) - 1)); o = c[i]; g = a + sgn * .75; e = o + Vector((math.cos(g) * 3.2, math.sin(g) * 3.2, 1.7)); mid = (o + e) / 2 + Vector((0, 0, -.25)); cc = cat([o, mid, e], P.seg(4, 2)); b = tube(cc, [w * lerp(.5, .2, j / (len(cc) - 1)) for j in range(len(cc))], P.seg(9, 5), shape=ribs(k + 3)); barkuv(b, w * .5)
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
    def surf(a, z): return trunkR(a % TAU, z)
    def collar(z, a0, a1):      # ปลอกไม้รัดลำต้น รับปลายค้ำยัน
        n = max(3, int((a1 - a0) / TAU * P.seg(40, 18))); full = a1 - a0 >= TAU - .01
        V = []; F = []
        for i in range(n + 1):
            g = a0 + (a1 - a0) * i / n; c, sn = math.cos(g), math.sin(g); R = surf(g, z); ox = .25 * math.sin(z * .22)
            for rr, zz in ((R - .2, z - .24), (R + .16, z - .2), (R + .2, z + .14), (R - .2, z + .2)): V.append((rr * c + ox, rr * sn, zz))
        for i in range(n):
            for j in range(4): q = (j + 1) % 4; F.append((i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + q, i * 4 + q))
        if not full: F += [(0, 1, 2, 3), (n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4)]
        else:      # ครบรอบ: ต่อหัวท้าย
            V = V[:n * 4]; F = [tuple(v % (n * 4) for v in f) for f in F]
        P.add((V, F), 8, tint(WOOD, 1.1), lambda co, n_: (math.atan2(co.y, co.x) * 2.3, co.z), 40)
    collar(6.2, 0, TAU); joists = []
    for i in range(12):
        a = TAU * i / 12
        if (a - ho + .12) % TAU < hw + .24: continue
        c, sn = math.cos(a), math.sin(a); R = surf(a, 6.2)
        beam(P, (5.05 * c, 5.05 * sn, 8.0), ((R + .08) * c + .25 * math.sin(6.2 * .22), (R + .08) * sn, 6.2), .2, .22, WOOD2, 8, .025, 0, i); beam(P, (1.8 * c, 1.8 * sn, 8.21), (5.5 * c, 5.5 * sn, 8.21), .16, .18, WOOD, 8, .02, 0, i); joists.append(a)
    m = P.seg(30, 16); a0 = ho + hw + .02; sp = TAU - hw - .04      # คานวงใต้ชาน
    for i in range(m): g0, g1 = a0 + sp * i / m, a0 + sp * (i + 1) / m; beam(P, (5.07 * math.cos(g0), 5.07 * math.sin(g0), 8.04 + .006 * (i % 2)), (5.07 * math.cos(g1), 5.07 * math.sin(g1), 8.04 + .006 * (i % 2)), .2, .19, WOOD, 8, .015, 0, i)
    # ช่องที่บันไดขึ้นมาถึง: เปิดราวไว้
    ar = [TAU * i / 20 for i in range(21)]; op = a1 % TAU; P.S = P.S; run = []
    for a in ar + [None]:
        if a is None or False:
            if len(run) > 1: rail(P, run)
            run = []
        else: run.append((5.42 * math.cos(a), 5.42 * math.sin(a), 8.4))
    # กระท่อมเล็กบนชาน + โคม + ม้านั่ง
    a2 = spiral(8.4, 12.04, a1 + 1.25, 1, 2.05, 1.35); 
    def wedge(g0, g1, r0, r1, z, i):      # แผ่นพื้นรูปลิ่ม ชิดกันพอดี
        V = [(rr * math.cos(g), rr * math.sin(g), zz) for zz in (z - .1, z) for rr, g in ((r0, g0), (r1, g0), (r1, g1), (r0, g1))]
        P.add((V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]), 8, tint(PL, .82 + .09 * (i * 7 % 5)), lambda co, n_, i=i: (math.hypot(co.x, co.y) + i * .37, math.atan2(co.y, co.x) * 3.3 + i * .29), 30)
    g_, sp = a2 - .08, 2.66; nn = P.seg(30, 12)
    for i in range(nn): wedge(g_ + sp * i / nn + .0015, g_ + sp * (i + 1) / nn - .0015, 2.05, 4.6 + (P.rr(-.02, .02) if P.hi else 0), 12.04, i)
    for i in range(12): a = g_ + sp * (i + .5) / 12; P.box(3.33 * math.cos(a), 3.33 * math.sin(a), a, 1.27, 3.33 * sp / 24 + .03, 11.92, 12.04)
    collar(10.3, a2 + .15, a2 + 2.65)
    for i in range(4):
        a = a2 + .4 + 2.0 * i / 3; R = surf(a, 10.3); c, sn = math.cos(a), math.sin(a)
        beam(P, (4.3 * c, 4.3 * sn, 11.74), ((R + .08) * c + .25 * math.sin(10.3 * .22), (R + .08) * sn, 10.3), .18, .2, WOOD2, 8, .025, 0, i); beam(P, (1.7 * c, 1.7 * sn, 11.855), (4.55 * c, 4.55 * sn, 11.855), .15, .14, WOOD, 8, .02, 0, i)
    for i in range(P.seg(12, 6)): m = P.seg(12, 6); g0, g1 = a2 + .3 + 2.2 * i / m, a2 + .3 + 2.2 * (i + 1) / m; beam(P, (4.34 * math.cos(g0), 4.34 * math.sin(g0), 11.745 + .006 * (i % 2)), (4.34 * math.cos(g1), 4.34 * math.sin(g1), 11.745 + .006 * (i % 2)), .18, .17, WOOD, 8, .015, 0, i)
    rail(P, [(4.5 * math.cos(a), 4.5 * math.sin(a), 12.04) for a in [a2 + .3 + 2.2 * i / 6 for i in range(7)]])
    for a, r, z in ((a1 + .7, 5.3, 9.75), (a1 + 2.8, 5.3, 9.75), (a1 + 4.6, 5.3, 9.75), (a2 + 1.4, 4.4, 13.4), (-1.3, 5.25, 2.3)):
        x, y = r * math.cos(a), r * math.sin(a); z0 = z - 1.35 if z > 3 else Gd(x, y) + .12
        if z <= 3: block(P, x, y, z0 - .07, .5, .5, .26, a, STONE, 9, .07, 3); P.box(x, y, a, .25, .25, z0 - .3, z0 + .06)
        P.add(lathe([(.07, 0), (.055, z - z0 + .45)], P.seg(8, 5)), 8, WOOD2, 'box', 60, None, T_(x, y, z0)); beam(P, (x, y, z + .4), (x + .42 * math.cos(a), y + .42 * math.sin(a), z + .4), .06, .06, WOOD2, 8, 0, 0); lamp(P, x + .38 * math.cos(a), y + .38 * math.sin(a), z + .06)
    for i, a in enumerate((a1 + 3.4, a1 + 3.95)): x, y = 4.75 * math.cos(a), 4.75 * math.sin(a); block(P, x, y, 8.82, .42, 1.6, .08, a, PL, 8, .015, i, 0, 0, .004); [block(P, x + s * .6 * -math.sin(a), y + s * .6 * math.cos(a), 8.6, .34, .1, .4, a, WOOD2, 8, .01, i) for s in (-1, 1)]; P.box(x, y, a, .21, .8, 8.4, 8.86)
    door(P, H, G, n, uvs)
MODELS = dict(worldtree=(worldtree, 0))
