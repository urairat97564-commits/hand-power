from kit import *
from m_tree import lamp, rail
from m_castle import rubble, crystal
from m_rock import tuft
CLOTH = (.78, .66, .48)
def wood(i, c=OAK): return tint(c, .82 + .09 * (i * 7 % 5))
# ---------- เห็ดยักษ์: กระโดดขึ้นไปยืนบนหมวกได้ ----------
def shroom(P, H, R, cap, rim, gl, sd, dots=11):
    n = P.seg(40, 14); st = R * .24; w = lambda a, z: 1 + .035 * math.sin(a * 7 + sd) + .02 * math.sin(a * 13)
    P.add(lathe([(st * 1.75, -.25), (st * 1.5, .03 * H), (st * 1.12, .16 * H), (st * .92, .42 * H), (st * .90, .66 * H), (st * 1.05, .80 * H)], P.seg(24, 10), wob=w), 0, (1.18, 1.06, .90), 'box', 80, lambda c, nn: lerp(.72, 1.05, min(1, c.z / H)))
    P.add(lathe([(st * 1.02, H * .665), (st * 1.7, H * .60), (st * 1.85, H * .575), (st * 1.6, H * .605), (st * .95, H * .70)], P.seg(28, 10), wob=lambda a, z: 1 + .06 * math.sin(a * 9 + sd)), 0, (1.2, 1.08, .92), 'box', 80)
    z0 = H * .80; h = H - z0; pr = [(R * math.sin(t), z0 + h * (math.cos(t) - math.cos(1.78)) / (1 - math.cos(1.78))) for t in [1.78 * i / P.seg(14, 6) for i in range(P.seg(14, 6) + 1)]]; m = len(pr) - 1
    wob = lambda a, z: 1 + (.03 * math.sin(a * 3 + sd) + .015 * math.sin(a * 8)) * max(0, min(1, (H - z) / h))
    b = lathe(pr, n, wob=wob); r1 = pr[-1][0]
    def cf(c, nn): t = max(0, min(1, (H - c.z) / h)); k = t ** 2.2; return tuple(lerp(1, rim[i] / cap[i], k) * (1 + .10 * noise.noise(c * 1.6)) for i in range(3))
    P.add(b, 0, cap, 'box', 80, cf); P.grid(b, .25)
    # ครีบใต้หมวก เรืองแสงอ่อนๆ ตอนกลางคืน
    g = P.seg(44, 0)
    P.add(lathe([(st * .98, z0 - H * .03), (r1 * .55, z0 + .02), (r1 * .97, pr[-1][1] + .01)], n, wob=lambda a, z: wob(a, pr[-1][1])), 10, tint(gl, .55), 'box', 80, None, None, 0)
    for i in range(g):
        a = TAU * i / g; c, s = math.cos(a), math.sin(a); k = wob(a, pr[-1][1]); P.add(([(st * c, st * s, z0 - H * .035), (r1 * .55 * k * c, r1 * .55 * k * s, z0 - H * .025), (r1 * .95 * k * c, r1 * .95 * k * s, pr[-1][1] - .01), (r1 * .95 * k * c, r1 * .95 * k * s, pr[-1][1] + .03), (r1 * .5 * c, r1 * .5 * s, z0 + .04), (st * c, st * s, z0 + .03)], [(0, 1, 4, 5), (1, 2, 3, 4)]), 10, gl, 'box', 10, None, None, 0, 1, False)
    for i in range(dots):      # จุดบนหมวก
        t = 1.35 * math.sqrt((i + .6) / dots); a = i * 2.39996 + sd; j = min(m - 1, t / 1.78 * m); k = int(j); r = lerp(pr[k][0], pr[k + 1][0], j - k); z = lerp(pr[k][1], pr[k + 1][1], j - k); r *= wob(a, z); nn = Vector((math.sin(t) * h / R * 1.2, 0, max(.15, math.cos(t)))).normalized(); s = R * lerp(.15, .07, t / 1.35) * P.rr(.8, 1.25); q = nn.to_track_quat('Z', 'Y').to_matrix().to_4x4(); P.add(lathe([(0, .10), (.55, .085), (.88, .03), (1, -.05)], P.seg(12, 6), wob=lambda a, z, i=i: 1 + .12 * math.sin(a * 3 + i)), 0, (.96, .93, .84), 'box', 80, None, T_(0, 0, 0, a) @ T_(r, 0, z) @ q @ Matrix.Diagonal((s, s, s * .9, 1)), 1, 1, False)
    P.cyl(0, 0, st * 1.02, -.2, z0)
    for i in range(P.seg(4, 1)): a = i * 1.7 + sd; tuft(P, st * 2 * math.cos(a), st * 2 * math.sin(a), .02, P.rr(.12, .22), i)
def shroomA(P): shroom(P, 4.3, 2.9, (.74, .10, .12), (.96, .34, .20), (.20, .62, .58), 1, 15)
def shroomB(P): shroom(P, 3.2, 2.2, (.36, .15, .62), (.62, .38, .90), (.45, .30, .85), 4, 12)
def shroomC(P): shroom(P, 2.1, 1.75, (.06, .42, .56), (.26, .78, .78), (.16, .70, .60), 2, 10)
def shroomD(P): shroom(P, 1.05, 1.15, (.88, .44, .08), (.98, .72, .28), (.80, .52, .16), 5, 8)
# ---------- ริมทะเลสาบ ----------
def pier(P):      # สะพานท่า ยาวตาม +x จาก 0 ถึง 13 ผิวบน z = 0
    L = 13; n = P.seg(38, 13)
    for i in range(n): w = L / n; x = w * (i + .5); b = cube(w - .02, 1.9 + (P.rr(-.08, .08) if P.hi else 0), .09, .015 if P.hi else 0); baked(P, b, 8, wood(i, PALE), lambda c, nn, i=i: (c.y + i * .37, c.x + i * .31), T_(x, 0, -.045, P.rr(-.012, .012)), 30)
    P.box(L / 2, 0, 0, L / 2, .95, -.12, 0)
    for s in (-1, 1): beam(P, (0, s * .72, -.18), (L, s * .72, -.18), .14, .18, WOOD2, 8, .02, .01, s + 2)
    for i in range(6):
        x = .3 + i * 2.48
        for s in (-1, 1):
            h = .62 if i % 2 == 1 or i == 5 else .12; P.add(lathe([(.13, -3.2), (.125, -.5), (.12, h), (.09, h + .05), (0, h + .06)], P.seg(10, 6)), 8, tint(WOOD2, .9), lambda c, nn: (c.z, math.atan2(c.y, c.x) * .12), 50, None, T_(x, s * 1.02, 0)); P.cyl(x, s * 1.02, .12, -3, h + .05, True)
    if P.hi:
        for s in (-1, 1):
            q = [(.3 + 2.48 * i, s * 1.02, .5) for i in (1, 3, 5)]
            for a, b in zip(q, q[1:]): P.add(tube([(lerp(a[0], b[0], t / 10), a[1], .5 - .26 * math.sin(math.pi * t / 10)) for t in range(11)], .028, 6, cap=False), 8, (.62, .50, .32), 'own', 60)
    P.add(lathe([(.06, 0), (.05, 2.1)], P.seg(8, 5)), 8, WOOD2, 'box', 60, None, T_(12.6, .98, 0)); beam(P, (12.6, .98, 2.05), (12.6, .5, 2.05), .06, .06, WOOD2, 8, 0, 0); lamp(P, 12.6, .55, 1.72)
def gazebo(P):      # ศาลาแปดเหลี่ยมกลางน้ำ พื้นที่ z = 0
    n = 8; R = 3.0; am = [TAU * (i + .5) / n for i in range(n)]
    for i in range(P.seg(24, 10)):
        m = P.seg(24, 10); y = -R + 2 * R * (i + .5) / m; hw = min(R, (R * math.cos(math.pi / 8) * 1.082 - 0) if abs(y) < R * .414 else R * 1.414 * 1.0 - abs(y)); hw = min(R * .985, hw); w = 2 * R / m
        if hw > .1: b = cube(hw * 2, w - .02, .09, .012 if P.hi else 0); baked(P, b, 8, wood(i, PALE), lambda c, nn, i=i: (c.x + i * .37, c.y + i * .31), T_(0, y, -.045), 30)
    P.box(0, 0, 0, R * .98, R * .41, -.14, 0); P.box(0, 0, 0, R * .41, R * .98, -.14, 0); P.box(0, 0, math.pi / 4, R * .98, R * .41, -.14, 0); P.box(0, 0, -math.pi / 4, R * .98, R * .41, -.14, 0)
    ap = R * .985; rv = ap / math.cos(math.pi / 8); C = [(rv * math.cos(a), rv * math.sin(a)) for a in am]
    for i, (x, y) in enumerate(C):
        x2, y2 = C[(i + 1) % n]; beam(P, (x, y, -.14), (x2, y2, -.14), .14, .22, WOOD2, 8, .02, 0, i); k = .93; px, py = x * k, y * k; P.add(lathe([(.17, -3), (.16, -.2)], P.seg(10, 6)), 8, WOOD2, 'box', 60, None, T_(px, py, 0)); beam(P, (px, py, 0), (px, py, 2.5), .16, .16, OAK, 8, .02, 0, i); P.box(px, py, 0, .09, .09, -3, 2.5, True); qx, qy = x2 * k, y2 * k; beam(P, (px, py, 2.5), (qx, qy, 2.5), .16, .2, OAK, 8, .02, 0, i)
        for s, (ax, ay, bx, by) in enumerate(((px, py, qx, qy), (qx, qy, px, py))): beam(P, (ax, ay, 2.0), (lerp(ax, bx, .2), lerp(ay, by, .2), 2.42), .07, .09, OAK, 8, .01, 0, s)
        if i != 3:      # ราวรอบ เว้นทางเข้า (ด้าน -x)
            for z in (.86, .42): beam(P, (px, py, z), (qx, qy, z), .07, .08, OAK, 8, .01, 0, i)
            for j in range(1, P.seg(6, 3)): t = j / P.seg(6, 3); X, Y = lerp(px, qx, t), lerp(py, qy, t); beam(P, (X, Y, 0), (X, Y, .84), .045, .045, tint(OAK, .9), 8, 0, 0, j)
            P.bar((px, py, .9), (qx, qy, .9), .1, .9, True)
    # หลังคาแป้นไม้แปดเหลี่ยม โค้งงอนชายคา
    b = bmesh.new(); ul = b.loops.layers.uv.new('u'); pr = [(3.62, 2.52), (2.9, 2.86), (2.1, 3.32), (1.3, 3.92), (.55, 4.66), (.06, 5.3)]; col = (.10, .30, .36); L = [0]
    for p, q in zip(pr, pr[1:]): L.append(L[-1] + math.hypot(p[0] - q[0], p[1] - q[1]))
    for i in range(n):
        a0, a1 = am[i], am[(i + 1) % n]; am_ = a0 + math.pi / 8
        for j in range(len(pr) - 1):
            (r0, z0), (r1, z1) = pr[j], pr[j + 1]; u0, u1 = L[j], L[j + 1]
            for k in range(2): f0, f1 = k / 2, (k + 1) / 2; pt = lambda r, z, f: (lerp(r * math.cos(a0), r * math.cos(a1), f), lerp(r * math.sin(a0), r * math.sin(a1), f), z - (.10 * (1 - abs(2 * f - 1)) if j == 0 and z == pr[0][1] else 0)); w = lambda r: r * 2 * math.sin(math.pi / 8); qd(b, ul, [pt(r0, z0, f0), pt(r0, z0, f1), pt(r1, z1, f1), pt(r1, z1, f0)], [((f0 - .5) * w(r0) + i * 3, -u0), ((f1 - .5) * w(r0) + i * 3, -u0), ((f1 - .5) * w(r1) + i * 3, -u1), ((f0 - .5) * w(r1) + i * 3, -u1)], (math.cos(am_) * .5, math.sin(am_) * .5, 1))
        for (r0, z0), (r1, z1) in zip(pr, pr[1:]): beam(P, (r0 * math.cos(a0), r0 * math.sin(a0), z0 + .03), (r1 * math.cos(a0), r1 * math.sin(a0), z1 + .03), .10, .08, tint(OAK, .8), 8, 0, 0, i)
    P.add(b, 17, col, 'own', 'keep'); 
    b2 = lathe([(3.5, 2.44), (2.85, 2.66), (2.05, 3.08), (1.25, 3.66), (.5, 4.38), (.05, 4.9)], 8); P.add(b2, 8, WOOD2, 'box', 10, None, T_(0, 0, 0, math.pi / 8)); G = lathe(pr + [(0, 5.3)], 8); G.transform(T_(0, 0, 0, math.pi / 8)); H = lathe([(3.55, 2.46), (0, 2.5)], 8); H.transform(T_(0, 0, 0, math.pi / 8)); P.grid([G, H], .3)
    P.add(lathe([(.10, 5.2), (.16, 5.36), (.05, 5.5), (.12, 5.66), (0, 5.95)], P.seg(12, 6)), 13, GOLD, 'box', 60); lamp(P, 0, 0, 2.55, 1.6)
    for i in (0, 1, 5, 6): a = am[i] + math.pi / 8; r = 2.42; block(P, r * math.cos(a), r * math.sin(a), .42, .42, 1.7, .07, a, wood(i), 8, .015, i, 0, 0, .004); P.box(r * math.cos(a), r * math.sin(a), a, .21, .85, 0, .455); [block(P, r * math.cos(a) - s * .6 * math.sin(a), r * math.sin(a) + s * .6 * math.cos(a), .19, .34, .08, .38, a, WOOD2, 8, .01, i) for s in (-1, 1)]
def boat(P):      # เรือพาย ยาวตาม x · z = 0 คือผิวน้ำ
    n = P.seg(20, 9); m = P.seg(8, 5); hull = lambda t: (.72 * math.sin(math.pi * min(1, t * .94 + .06)) ** .62, .10 + .34 * abs(2 * t - 1) ** 2.4)
    for sgn, k in ((1, 1.0), (-1, .93)):
        b = bmesh.new(); ul = b.loops.layers.uv.new('u'); G = []
        for i in range(n + 1):
            t = i / n; w, sh = hull(t); x = (t - .5) * 3.9 * (1 if sgn > 0 else .965); top = .36 + sh; bot = -.24 + .30 * abs(2 * t - 1) ** 3; row = []
            for j in range(m + 1): a = math.pi * j / m; y = -math.cos(a); s = math.sin(a) ** .55; row.append(b.verts.new((x, y * w * k * (.80 + .20 * (1 - s)), lerp(top, bot + (.05 if sgn < 0 else 0), s))))
            G.append(row)
        for i in range(n):
            for j in range(m):
                f = b.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]))
                for l, (u, v) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[ul].uv = (u / n * 4, v / m * 1.9)
        P.add(b, 8, (.50, .20, .12) if sgn > 0 else PALE, 'own', 70)
    V = [((i / 12 - .5) * 3.5, s * hull((i / 12 - .5) * 3.5 / 3.9 + .5)[0] * .86, .06) for i in range(13) for s in (-1, 1)]; P.add((V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(12)]), 8, tint(PALE, .8), 'box', 20)
    for s in (-1, 1): P.add(tube([((i / 16 - .5) * 3.92, s * hull(i / 16)[0] * .985, .36 + hull(i / 16)[1]) for i in range(17)], .045, P.seg(6, 4)), 8, tint(OAK, 1.1), 'own', 60)
    for x in (-1.0, 0, 1.0): w = hull(x / 3.9 + .5)[0]; block(P, x, 0, .27, .30, w * 1.62, .05, 0, PALE, 8, .012, x, 0, 0, 0)
    for s in (-1, 1):
        beam(P, (.35 * s, -.6 * s, .52), (.55 * s, 1.15 * s, .62), .05, .05, PALE, 8, .01, 0, s); block(P, .57 * s, 1.42 * s, .63, .16, .62, .03, -.11 * s, PALE, 8, .01, s, 0, 0, 0)
    P.box(0, 0, 0, 1.55, .58, -.2, .12); 
    for s in (-1, 1): P.box(0, s * .66, 0, 1.45, .06, -.2, .5, True)
    P.box(1.85, 0, 0, .12, .3, -.2, .8, True); P.box(-1.85, 0, 0, .12, .3, -.2, .8, True)
def lily(P):      # ใบบัวยักษ์กับดอกบัว · z = 0 คือผิวน้ำ · เหยียบได้
    def pad(x, y, r, a, c, sd):
        n = P.seg(40, 14); V = [(x, y, .03)]; g = .16; rr = [.45, .85, 1.0]; F = []
        for j, q in enumerate(rr):
            for i in range(n + 1): t = a + g + (TAU - 2 * g) * i / n; k = r * q * (1 + .02 * math.sin(t * 9)); V.append((x + k * math.cos(t), y + k * math.sin(t), .035 + (.10 if j == 2 else .015 if j == 1 else 0) + .008 * math.sin(t * 7 + sd)))
        for i in range(n): F.append((0, 1 + i, 2 + i))
        for j in range(2):
            for i in range(n): p = 1 + j * (n + 1) + i; F.append((p, p + n + 1, p + n + 2, p + 1))
        P.add((V, F), 0, c, 'box', 70, lambda co, nn: (.80 + .25 * abs(math.sin(math.atan2(co.y - y, co.x - x) * 9))) * (1.12 if math.hypot(co.x - x, co.y - y) > r * .9 else 1), None, .4); P.cyl(x, y, r * .97, -.25, .05)
    pad(0, 0, 1.25, .4, (.17, .42, .15), 1); pad(1.95, .75, .85, 2.4, (.22, .48, .16), 2); pad(-1.2, 1.55, .95, 4.4, (.15, .38, .14), 3); pad(.5, -1.75, .7, 1.2, (.24, .50, .18), 4)
    for x, y, s, c in ((1.15, 1.75, .42, (1.0, .56, .74)), (-1.35, -.55, .34, (1.0, .93, .90))):
        for ring, (k, tl, nn) in enumerate(((1, .35, 9), (.82, .8, 8), (.6, 1.15, 6))):
            for i in range(nn if P.hi else nn // 2 + 1):
                a = TAU * (i + ring * .5) / (nn if P.hi else nn // 2 + 1); w = .24 * k * s * (1 if P.hi else 1.7); L = k * s; pt = [(0, 0, 0), (.45 * L, w, .02), (.45 * L, -w, .02), (.8 * L, w * .7, .06 * L), (.8 * L, -w * .7, .06 * L), (L, 0, .14 * L)]; P.add((pt, [(0, 1, 2), (1, 3, 4, 2), (3, 5, 4)]), 0, tint(c, .9 + .1 * ring), 'box', 80, lambda co, nn_: 1, T_(x, y, .05, a, 0, -tl), .5)
        P.add(rock(P, s * .16, 3, (1, 1, .8), 0, 2, .02), 0, (.98, .78, .22), 'box', 80, None, T_(x, y, .05 + s * .16))
# ---------- ค่ายพักนักเดินทาง ----------
def tent(P, col, st):
    n = P.seg(12, 5); m = P.seg(8, 4); L, W, H = 3.0, 1.55, 1.95
    for s in (-1, 1):
        for k in range(6):
            b = bmesh.new(); ul = b.loops.layers.uv.new('u'); x0, x1 = -L / 2 + L * k / 6, -L / 2 + L * (k + 1) / 6; nk = 3 if P.hi else 1; G = [[b.verts.new((lerp(x0, x1, i / nk), s * W * (t := j / m) * (1 + .10 * t), H * (1 - t) + .05 - .13 * math.sin(math.pi * t) - .10 * math.sin(math.pi * (lerp(x0, x1, i / nk) + L / 2) / L) * (1 - t * .6))) for j in range(m + 1)] for i in range(nk + 1)]
            for i in range(nk):
                for j in range(m):
                    f = b.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]))
                    for l, (u, v) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[ul].uv = (k + u / nk, v / m * 2.4)
            P.add(b, 0, st if k & 1 else col, 'own', 80, lambda c, nn: 1 + .06 * math.sin(c.x * 9 + c.z * 5))
        P.box(0, s * W * .62, 0, L / 2, .5, 0, .75, True) if False else None
    for x in (-L / 2, L / 2):
        beam(P, (x, 0, 0), (x, 0, H + .22), .07, .07, WOOD2, 8, .01, 0, x)
        for s in (-1, 1):      # ผ้าหน้าเต็นท์ เปิดข้างหนึ่ง
            op = x > 0; y1 = W * (.62 if op else .02); P.add(([(x + .02, s * W * 1.08, .03), (x + (.32 if op else .02), s * y1, .03), (x + .02, s * .02, H - .04)], [(0, 1, 2)]), 0, tint(col, .9), 'box', 10)
    beam(P, (-L / 2 - .2, 0, H + .02), (L / 2 + .2, 0, H + .02), .08, .08, WOOD2, 8, .01, 0, 3)
    B = bmesh.new(); vs = [B.verts.new(v) for v in ((-L / 2, -W, 0), (L / 2, -W, 0), (L / 2, W, 0), (-L / 2, W, 0), (-L / 2, 0, H), (L / 2, 0, H))]; [B.faces.new([vs[i] for i in f]) for f in ((0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5))]; P.grid(B, .3)
    block(P, .1, .55, .10, 1.8, .62, .16, .03, (.30, .40, .62), 0, .06, 1, 0, 0, .02); block(P, -.62, .55, .23, .36, .5, .14, .03, (.86, .82, .74), 0, .06, 2)
    for x in (-L / 2 - .1, L / 2 + .1):
        for s in (-1, 1): beam(P, (x, 0, H), (x * 1.55, s * W * 1.35, .03), .018, .018, (.62, .50, .32), 8, 0, 0)
def tentA(P): tent(P, (.80, .70, .52), (.58, .16, .12))
def tentB(P): tent(P, (.78, .74, .64), (.13, .27, .42))
def campfire(P):
    for i in range(9): a = TAU * i / 9; b = rock(P, .19, i, (1.1, .9, .75), 5, P.seg(3, 1)); P.add(b, 9, ROCK, 'box', 50, None, T_(.62 * math.cos(a), .62 * math.sin(a), .07))
    P.cyl(0, 0, .8, -.1, .2, True)
    for i in range(5): a = TAU * i / 5 + .3; beam(P, (.42 * math.cos(a), .42 * math.sin(a), .05), (-.08 * math.cos(a), -.08 * math.sin(a), .46), .11, .11, (.13, .085, .065), 8, .02, .01, i)
    for i in range(P.seg(22, 8)): a, q = P.rr(0, TAU), .40 * math.sqrt(P.rr(0, 1)); P.add(rock(P, P.rr(.04, .075), i, (1, 1, .8), 0, 1), 10 if i % 3 else 9, (1.35, P.rr(.25, .5), .06) if i % 3 else (.09, .075, .075), 'box', 50, None, T_(q * math.cos(a), q * math.sin(a), .07), 0)
    for i, (r, h, c) in enumerate(((.20, .82, (1.5, .50, .06)), (.13, .58, (1.6, 1.0, .30)))):      # เปลวไฟ
        for k in range(3): a = TAU * k / 3 + i; P.add(lathe([(.02, 0), (r, h * .22), (r * .8, h * .45), (r * .35, h * .75), (0, h)], P.seg(10, 6), wob=lambda a, z: 1 + .15 * math.sin(a * 2 + z * 8)), 10, c, 'box', 80, None, T_(.10 * math.cos(a), .10 * math.sin(a), .10, a, 0, .10), 0, 1, False)
    P.L.append([0, .7, 0])
    for a, L in ((.5, 1.9), (2.6, 1.7), (4.5, 2.0)): x, y = 1.9 * math.cos(a), 1.9 * math.sin(a); b = tube([(-L / 2 + L * i / 6, .03 * math.sin(i * 2), 0) for i in range(7)], [.24, .235, .23, .235, .23, .225, .22], P.seg(14, 7), shape=lambda a, t, i: 1 + .05 * math.sin(a * 5 + i)); U = b.loops.layers.uv['u']; [setattr(l[U], 'uv', (l[U].uv.y * 200, l[U].uv.x * 200)) for f in b.faces for l in f.loops]; P.add(b, 22, (.62, .58, .52), 'own', 50, None, T_(x, y, .2, a + math.pi / 2)); P.box(x, y, a + math.pi / 2, L / 2, .20, -.05, .42)
def watchtower(P):      # หอคอยไม้ บันไดเวียนสี่เหลี่ยม ขึ้นชั้นบนได้
    H = 6.3; B, T = 1.75, 1.45; C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; w = lambda z: lerp(B, T, z / H)
    for i, (x, y) in enumerate(C):
        beam(P, (x * w(-.6), y * w(-.6), -.6), (x * w(8.5), y * w(8.5), 8.6), .22, .22, WOOD2, 8, .03, .012, i); [P.box(x * w(z), y * w(z), 0, .12, .12, z - 1.2, z + 1.2, True) for z in (.6, 3, 5.4, 7.4)]; block(P, x * B, y * B, .06, .6, .6, .4, i * .3, STONE, 9, .08, i)
        x2, y2 = C[(i + 1) % 4]
        for z0, z1 in ((.4, 3.0), (3.2, 5.8)):
            if i == 3 and z0 < 1: continue
            beam(P, (x * w(z0), y * w(z0), z0), (x2 * w(z1), y2 * w(z1), z1), .09, .12, tint(WOOD2, .9), 8, .015, 0, i); beam(P, (x2 * w(z0), y2 * w(z0), z0), (x * w(z1), y * w(z1), z1), .09, .12, tint(WOOD2, .9), 8, .015, 0, i + 4)
        for z in (3.1, 5.95): beam(P, (x * w(z), y * w(z), z), (x2 * w(z), y2 * w(z), z), .14, .18, WOOD2, 8, .02, 0, i)
    # บันไดรอบนอก 4 ช่วง
    ex = 2.75; r = H / 24; z = 0; hw = .62; corners = [(-ex, -ex), (ex, -ex), (ex, ex), (-ex, ex)]; N = 24; k = 0
    for f in range(4):
        (xa, ya), (xb, yb) = corners[f], corners[(f + 1) % 4]; d = Vector((xb - xa, yb - ya)).normalized(); a = math.atan2(d.y, d.x)
        for i in range(6):
            k += 1; h = k * r; u = .85 + i * .64; X, Y = xa + d.x * u, ya + d.y * u; b = cube(.68, hw * 2, .09, .015 if P.hi else 0); baked(P, b, 8, wood(k, PALE), lambda c, nn, k=k: (c.y + k * .37, c.x + k * .31), T_(X, Y, h - .045, a), 30); P.box(X, Y, a, .34, hw, h - .18, h)
        h = k * r
        if f < 3: b = cube(1.5, 1.5, .09, .015 if P.hi else 0); baked(P, b, 8, wood(k + 2, PALE), None or (lambda c, nn: (c.x, c.y)), T_(xb, yb, h - .045), 30); P.box(xb, yb, 0, .75, .75, h - .14, h); beam(P, (xb + math.copysign(.6, xb), yb + math.copysign(.6, yb), -.5), (xb + math.copysign(.6, xb), yb + math.copysign(.6, yb), h + .95), .13, .13, WOOD2, 8, .02, 0, f)
        o = Vector((d.y, -d.x)) * (hw - .06); p0 = (xa + d.x * .6 + o.x, ya + d.y * .6 + o.y, h - 6 * r + r); p1 = (xa + d.x * 4.4 + o.x, ya + d.y * 4.4 + o.y, h); rail(P, [tuple(lerp(p0[j], p1[j], t / 3) for j in range(3)) for t in range(4)])
        i_ = Vector((-d.y, d.x)) * (hw - .1); beam(P, (xa + d.x * .5 + i_.x, ya + d.y * .5 + i_.y, h - 6 * r - .1), (xa + d.x * 4.5 + i_.x, ya + d.y * 4.5 + i_.y, h - .16), .08, .2, WOOD2, 8, .01, 0, f); beam(P, (xa + d.x * .5 - i_.x, ya + d.y * .5 - i_.y, h - 6 * r - .1), (xa + d.x * 4.5 - i_.x, ya + d.y * 4.5 - i_.y, h - .16), .08, .2, WOOD2, 8, .01, 0, f)
    for i in range(P.seg(14, 6)): m = P.seg(14, 6); w_ = 3.9 / m; b = cube(3.9, w_ - .02, .1, .012 if P.hi else 0); baked(P, b, 8, wood(i, PALE), lambda c, nn, i=i: (c.x + i * .37, c.y + i * .31), T_(0, -1.95 + w_ * (i + .5), H - .05), 30)
    P.box(0, 0, 0, 1.95, 1.95, H - .14, H); block(P, -2.35, 1.9, H - .05, .9, 1.3, .1, 0, PALE, 8, .01, 3, 0, 0, 0); P.box(-2.35, 1.9, 0, .45, .65, H - .14, H)
    e = 1.86; rail(P, [(-e, .9, H), (-e, 0, H), (-e, -e, H), (0, -e, H), (e, -e, H), (e, 0, H), (e, e, H), (0, e, H), (-.9, e, H)])
    b = bmesh.new(); ul = b.loops.layers.uv.new('u'); E, z0, z1 = 2.35, 8.45, 10.3
    for i in range(4):
        (xa, ya), (xb, yb) = C[i], C[(i + 1) % 4]; m = P.seg(5, 2)
        for j in range(m): t0, t1 = j / m, (j + 1) / m; f = lambda s, t: (lerp(xa, xb, s) * E * (1 - t), lerp(ya, yb, s) * E * (1 - t), lerp(z0, z1, t)); sl = math.hypot(E, z1 - z0); qd(b, ul, [f(0, t0), f(1, t0), f(1, t1), f(0, t1)], [(-E * (1 - t0) + i * 7, -t0 * sl), (E * (1 - t0) + i * 7, -t0 * sl), (E * (1 - t1) + i * 7, -t1 * sl), (-E * (1 - t1) + i * 7, -t1 * sl)], (xa + xb, ya + yb, 2))
        beam(P, (xa * E, ya * E, z0 + .03), (0, 0, z1 + .06), .12, .10, tint(OAK, .8), 8, 0, 0, i)
    P.add(b, 17, (.44, .15, .10), 'own', 'keep'); P.add(([(-E + .05, -E + .05, z0 - .05), (E - .05, -E + .05, z0 - .05), (E - .05, E - .05, z0 - .05), (-E + .05, E - .05, z0 - .05), (0, 0, z1 - .15)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]), 8, WOOD2, 'box', 10); B2 = bmesh.new(); vs = [B2.verts.new(v) for v in ((-E, -E, z0), (E, -E, z0), (E, E, z0), (-E, E, z0), (0, 0, z1))]; [B2.faces.new([vs[i] for i in f]) for f in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0))]; P.grid(B2, .4)
    lamp(P, 0, 0, 8.1); beam(P, (0, 0, z1 - .1), (0, 0, z1 + 1.3), .06, .06, WOOD2, 8, 0, 0); b = bmesh.new(); ul = b.loops.layers.uv.new('u'); m = P.seg(8, 4)
    for j in range(m): x = lambda t: .03 + 1.1 * t; y = lambda t: .10 * math.sin(t * 6); t0, t1 = j / m, (j + 1) / m; h = lambda t: .30 * (1 - t); qd(b, ul, [(x(t0), y(t0), z1 + .95 - h(t0)), (x(t1), y(t1), z1 + .95 - h(t1)), (x(t1), y(t1), z1 + .95 + h(t1)), (x(t0), y(t0), z1 + .95 + h(t0))], [(0, 0)] * 4, (0, 1, 0))
    P.add(b, 0, (.62, .12, .14), 'own', 60)
# ---------- ฟาร์ม ----------
def haybale(P):
    b = lathe([(0, -.62), (.70, -.62), (.76, -.55), (.78, 0), (.76, .55), (.70, .62), (0, .62)], P.seg(28, 12), wob=lambda a, z: 1 + .015 * math.sin(a * 9 + z * 6)); P.add(b, 18, HAY, lambda c, n: (math.atan2(c.y, c.x) * .78, c.z) if abs(n.z) < .7 else (math.hypot(c.x, c.y) * 2, math.atan2(c.y, c.x)), 50, None, T_(0, 0, .74, 0, math.pi / 2)); g = b; P.grid(g, .2)
    for s in (-.3, .3): P.add(lathe([(.785, s - .02), (.80, s), (.785, s + .02)], P.seg(28, 12)), 8, (.50, .36, .20), 'box', 80, None, T_(0, 0, .74, 0, math.pi / 2))
def haystack(P):
    b = lathe([(1.55, -.05), (1.66, .5), (1.5, 1.2), (1.05, 1.95), (.5, 2.5), (.12, 2.78), (0, 2.8)], P.seg(32, 12), wob=lambda a, z: 1 + .03 * math.sin(a * 5 + z * 2) + .02 * math.sin(a * 11)); P.add(b, 18, HAY, lambda c, n: (math.atan2(c.y, c.x) * 1.3, -c.z * 1.2), 80); P.grid(b, .25); P.add(lathe([(.06, 2.6), (.05, 3.3), (0, 3.32)], 6), 8, WOOD2, 'box', 60)
def fence(P):      # รั้วไม้ ยาว 4 ม. ตาม x
    for i, x in enumerate((-1.95, 0, 1.95)): beam(P, (x, 0, -.4), (x, 0, 1.08), .13, .13, WOOD2, 8, .02, .01, i); P.box(x, 0, 0, .07, .07, -.3, 1.08, True)
    for z, d in ((.86, .03), (.48, -.03)): beam(P, (-2.05, .085, z + d), (2.05, .085, z - d), .055, .13, PALE, 8, .015, .015, z * 5)
    P.box(0, .05, 0, 2.0, .08, -.1, .92, True)
def scarecrow(P):
    beam(P, (0, 0, -.4), (0, 0, 1.75), .09, .09, WOOD2, 8, .015, 0); beam(P, (0, -.85, 1.38), (0, .85, 1.38), .07, .07, WOOD2, 8, .015, 0); P.add(lathe([(.30, .62), (.33, .8), (.27, 1.1), (.24, 1.42), (.12, 1.52), (0, 1.52)], P.seg(16, 8), wob=lambda a, z: 1 + .06 * math.sin(a * 5 + z * 3)), 0, (.16, .28, .46), 'box', 70); P.add(rock(P, .21, 2, (1, 1, 1.05), 0, P.seg(3, 2), .06), 18, (.92, .76, .48), 'box', 80, None, T_(0, 0, 1.70))
    for s in (-1, 1): P.add(tube([(0, s * .2, 1.42), (0, s * .5, 1.36), (0, s * .74, 1.33)], [.12, .13, .15], P.seg(12, 6)), 0, (.62, .22, .14), 'own', 60); [beam(P, (0, s * .74, 1.33), (.05 * math.cos(i * 1.6), s * .94, 1.33 + .06 * math.sin(i * 1.6)), .02, .02, HAY, 18, 0, 0) for i in range(P.seg(4, 2))]; P.add(rock(P, .026, 1, (1, 1, 1), 0, 1), 0, (.05, .04, .04), 'box', 80, None, T_(.20, s * .075, 1.75))
    P.add(lathe([(.40, 1.84), (.38, 1.87), (.20, 1.90), (.17, 2.1), (.09, 2.3), (0, 2.36)], P.seg(16, 8), wob=lambda a, z: 1 + .04 * math.sin(a * 4)), 18, (.74, .52, .20), lambda c, n: (math.atan2(c.y, c.x) * .4, c.z * 2), 60); P.cyl(0, 0, .28, 0, 1.9, True)
def cart(P):
    for i in range(5): b = cube(2.3, .25, .06, .012 if P.hi else 0); baked(P, b, 8, wood(i, PALE), lambda c, n, i=i: (c.x + i * .4, c.y + i * .3), T_(0, -.52 + .26 * i, .82), 30)
    for s in (-1, 1):
        for z in (.98, 1.20): beam(P, (-1.15, s * .66, z), (1.15, s * .66, z), .05, .17, wood(int(z * 9), OAK), 8, .012, 0, z)
        for x in (-1.1, 0, 1.1): beam(P, (x, s * .70, .78), (x, s * .72, 1.34), .07, .07, WOOD2, 8, .01, 0, x)
        beam(P, (1.1, s * .45, .78), (2.9, s * .38, .22), .08, .08, WOOD2, 8, .015, 0, s); y = s * .84; n = P.seg(28, 12)      # ล้อ
        P.add(lathe([(.60, -.05), (.70, -.05), (.71, 0), (.70, .05), (.60, .05), (.60, -.05)], n), 8, OAK, lambda c, nn: (math.atan2(c.y, c.x) * .65, c.z), 40, None, T_(-.25, y, .66, 0, math.pi / 2)); P.add(lathe([(.705, -.045), (.725, -.04), (.725, .04), (.705, .045)], n), 13, IRON, 'box', 40, None, T_(-.25, y, .66, 0, math.pi / 2)); P.add(lathe([(0, -.12), (.11, -.11), (.13, 0), (.11, .11), (0, .12)], P.seg(12, 6)), 8, WOOD2, 'box', 60, None, T_(-.25, y, .66, 0, math.pi / 2))
        for i in range(8): a = TAU * i / 8; beam(P, (-.25 + .1 * math.cos(a), y, .66 + .1 * math.sin(a)), (-.25 + .62 * math.cos(a), y, .66 + .62 * math.sin(a)), .05, .05, OAK, 8, 0, 0, i)
    beam(P, (-1.17, -.62, 1.08), (-1.17, .62, 1.08), .05, .34, OAK, 8, .01, 0)
    G = [rock(P, r, i, (1.15, 1, .75), 0, P.seg(3, 1), .16) for i, r in enumerate((.62, .55, .5))]
    for g, (x, y, z) in zip(G, ((-.45, .05, 1.12), (.35, -.12, 1.10), (.1, .3, 1.2))): P.add(g, 18, HAY, 'box', 80, None, T_(x, y, z))
    P.box(0, 0, 0, 1.18, .72, .45, 1.5); P.box(-.25, 0, 0, .55, .9, 0, .9); P.box(2.0, 0, 0, .9, .45, .1, .6, True)
def pumpkins(P):
    for i, (x, y, r, c) in enumerate(((0, 0, .36, (.92, .40, .06)), (.75, .35, .26, (.96, .50, .08)), (-.62, .45, .30, (.88, .34, .05)), (.35, -.72, .22, (.94, .60, .16)))):
        b = lathe([(0, .02 * r), (.55 * r, .0), (.95 * r, .32 * r), (1.0 * r, .72 * r), (.78 * r, 1.16 * r), (.35 * r, 1.34 * r), (0, 1.22 * r)], 48 if P.hi else 16, wob=lambda a, z: 1 - .10 * abs(math.cos(a * 4)) ** 6); P.add(b, 0, c, 'box', 80, None, T_(x, y, -.03, i)); P.grid([b], .12, True); P.add(tube([(0, 0, 1.1 * r), (.02, .01, 1.45 * r), (.09, .02, 1.65 * r)], [.05, .04, .045], 6), 8, (.36, .40, .16), 'own', 60, None, T_(x, y, 0, i))
    for i in range(P.seg(9, 4)): a = i * 2.4; q = .5 + .08 * i; P.add(lathe([(0, .0), (.10, .03), (.17, .0)], 7, wob=lambda a, z: 1 + .2 * math.cos(a * 5)), 0, (.22, .42, .14), 'box', 80, None, T_(q * math.cos(a), q * math.sin(a), .12 + .05 * (i % 3), a, .3, .2))
def crate(P):
    for i, (x, y, z, s, a) in enumerate(((0, 0, 0, .8, .1), (.95, .2, 0, .7, -.25), (.38, .1, .8, .62, .5))):
        P.add(cube(s * .94, s * .94, s * .94), 8, wood(i, PALE), 'box', 20, None, T_(x, y, z + s / 2, a)); P.box(x, y, a, s / 2, s / 2, z - .1, z + s); h = s / 2 - .04
        for u in (-1, 1):
            for v in (-1, 1):
                m = T_(x, y, z + s / 2, a); f = lambda p: tuple(m @ Vector(p)); beam(P, f((-s / 2, u * h, v * h)), f((s / 2, u * h, v * h)), .09, .09, OAK, 8, .012, 0, i); beam(P, f((u * h, -s / 2, v * h)), f((u * h, s / 2, v * h)), .088, .088, OAK, 8, .012, 0, i); beam(P, f((u * h, v * h, -s / 2)), f((u * h, v * h, s / 2)), .086, .086, OAK, 8, .012, 0, i)
def signpost(P):
    beam(P, (0, 0, -.4), (0, 0, 2.5), .14, .14, WOOD2, 8, .03, .012); P.cyl(0, 0, .11, -.3, 2.5, True); P.add(lathe([(.12, 2.48), (.14, 2.54), (0, 2.72)], 4), 8, WOOD, 'box', 20, None, T_(0, 0, 0, math.pi / 4))
    for i, (z, a, c) in enumerate(((2.15, .25, PALE), (1.78, 2.5, tint(PALE, .9)), (1.41, -1.3, tint(PALE, 1.06)))):
        V = [(.02, 0, -.14), (.95, 0, -.14), (1.15, 0, 0), (.95, 0, .14), (.02, 0, .14)]; b = bmesh.new(); f = b.faces.new([b.verts.new((x, -.03, zz)) for x, _, zz in V]); e = bmesh.ops.extrude_face_region(b, geom=[f]); bmesh.ops.translate(b, vec=(0, .06, 0), verts=[v for v in e['geom'] if isinstance(v, bmesh.types.BMVert)]); baked(P, b, 8, c, lambda co, n, i=i: (co.x + i, co.z + i * .4), T_(0, 0, z, a) @ T_(-.12, .09, 0), 30)
        if P.hi: [beam(P, tuple(T_(0, 0, z, a) @ Vector((.14 + .13 * k, .13, -.05))), tuple(T_(0, 0, z, a) @ Vector((.14 + .13 * k + .05 * (k % 2), .13, .06))), .02, .02, (.16, .09, .05), 0, 0, 0) for k in range(5)]
def stump(P):
    w = lambda a, z: 1 + .06 * math.sin(a * 5) + .04 * math.sin(a * 9 + 1) + .5 * math.exp(-max(z, 0) / .16) * max(0, math.sin(a * 5)) ** 2; b = lathe([(.52, -.15), (.47, .06), (.43, .2), (.41, .42), (.40, .46)], P.seg(40, 14), wob=w); ul = b.loops.layers.uv.new('u'); P.add(b, 22, BARK_, lambda c, n: (math.atan2(c.y, c.x) * 163, c.z * 256), 70); P.add(lathe([(.40, .455), (.36, .47), (.3, .468), (.2, .472), (.1, .468), (0, .47)], P.seg(40, 14), wob=lambda a, z: 1 + .06 * math.sin(a * 5) + .04 * math.sin(a * 9 + 1)), 8, (.80, .60, .38), lambda c, n: (math.hypot(c.x, c.y) * 6, .1), 40, lambda c, n: .8 + .25 * math.sin(math.hypot(c.x, c.y) * 60)); P.cyl(0, 0, .42, -.2, .47); tuft(P, .5, .2, .02, .14, 1)
BARK_ = (.52, .43, .33)
MODELS = {f.__name__: (f, g) for f, g in ((shroomA, 0), (shroomB, 0), (shroomC, 0), (shroomD, 0), (pier, None), (gazebo, None), (boat, None), (lily, None), (tentA, 0), (tentB, 0), (campfire, 0), (watchtower, 0), (haybale, 0), (haystack, 0), (fence, 0), (scarecrow, 0), (cart, 0), (pumpkins, 0), (crate, 0), (signpost, 0), (stump, 0))}
