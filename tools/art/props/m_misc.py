from kit import *
import terr
from m_tree import lamp, rail
from m_castle import rubble, crystal
from m_rock import tuft
CLOTH = (.78, .66, .48)
def wood(i, c=OAK): return tint(c, .82 + .09 * (i * 7 % 5))
# ---------- เห็ดยักษ์: กระโดดขึ้นไปยืนบนหมวกได้ ----------
def shroom(P, H, R, cap, rim, gl, sd, dots=11):
    n = P.seg(40, 14); st = R * .24; w = lambda a, z: 1 + .035 * math.sin(a * 7 + sd) + .02 * math.sin(a * 13)
    P.add(lathe([(st * 1.75, -.25), (st * 1.5, .03 * H), (st * 1.12, .16 * H), (st * .92, .42 * H), (st * .90, .66 * H), (st * 1.05, .80 * H)], P.seg(24, 10), wob=w), 0, (1.18, 1.06, .90), 'box', 80, lambda c, nn: lerp(.72, 1.05, min(1, c.z / H)))
    P.add(lathe([(st * 1.02, H * .70), (st * 1.7, H * .625), (st * 1.85, H * .575), (st * 1.6, H * .585), (st * .95, H * .645)], P.seg(28, 10), wob=lambda a, z: 1 + .06 * math.sin(a * 9 + sd)), 0, (1.2, 1.08, .92), 'box', 80)
    z0 = H * .80; h = H - z0; pr = [(R * math.sin(t), z0 + h * (math.cos(t) - math.cos(1.78)) / (1 - math.cos(1.78))) for t in [1.78 * i / P.seg(14, 6) for i in range(P.seg(14, 6) + 1)]]; m = len(pr) - 1
    wob = lambda a, z: 1 + (.03 * math.sin(a * 3 + sd) + .015 * math.sin(a * 8)) * max(0, min(1, (H - z) / h))
    b = lathe(pr, n, wob=wob); r1 = pr[-1][0]
    def cf(c, nn): t = max(0, min(1, (H - c.z) / h)); k = t ** 2.2; return tuple(lerp(1, rim[i] / cap[i], k) * (1 + .10 * noise.noise(c * 1.6)) for i in range(3))
    P.add(b, 0, cap, 'box', 80, cf); P.grid(b, .25)
    # ครีบใต้หมวก เรืองแสงอ่อนๆ ตอนกลางคืน
    g = P.seg(44, 0)
    P.add(lathe([(st * .98, z0 - H * .03), (r1 * .55, z0 + .02), (r1 * 1.0, pr[-1][1] + .004)], n, wob=lambda a, z: wob(a, pr[-1][1])), 10, tint(gl, .55), 'box', 80, None, None, 0)
    for i in range(g):
        a = TAU * i / g; c, s = math.cos(a), math.sin(a); k = wob(a, pr[-1][1]); P.add(([(st * c, st * s, z0 - H * .035), (r1 * .55 * k * c, r1 * .55 * k * s, z0 - H * .025), (r1 * .95 * k * c, r1 * .95 * k * s, pr[-1][1] - .01), (r1 * .95 * k * c, r1 * .95 * k * s, pr[-1][1] + .03), (r1 * .5 * c, r1 * .5 * s, z0 + .04), (st * c, st * s, z0 + .03)], [(0, 1, 4, 5), (1, 2, 3, 4)]), 10, gl, 'box', 10, None, None, 0, 1, False)
    for i in range(dots):      # จุดบนหมวก
        t = 1.35 * math.sqrt((i + .6) / dots); a = i * 2.39996 + sd; j = min(m - 1, t / 1.78 * m); k = int(j); r = lerp(pr[k][0], pr[k + 1][0], j - k); z = lerp(pr[k][1], pr[k + 1][1], j - k); r *= wob(a, z); nn = Vector((math.sin(t) * h / R * 1.2, 0, max(.15, math.cos(t)))).normalized(); s = R * lerp(.15, .07, t / 1.35) * P.rr(.8, 1.25); q = nn.to_track_quat('Z', 'Y').to_matrix().to_4x4(); P.add(lathe([(0, .10 + .03 / s), (.55, .085 + .03 / s), (.88, .03 + .03 / s), (1, -.10)], P.seg(12, 6), wob=lambda a, z, i=i: 1 + .12 * math.sin(a * 3 + i)), 0, (.96, .93, .84), 'box', 80, None, T_(0, 0, 0, a) @ T_(r, 0, z) @ q @ Matrix.Diagonal((s, s, s * .9, 1)), 1, 1, False)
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
        x2, y2 = C[(i + 1) % n]; beam(P, (x, y, -.14), (x2, y2, -.14), .14, .22, WOOD2, 8, .02, 0, i); k = .93; px, py = x * k, y * k; P.add(lathe([(.17, -3), (.16, -.2)], P.seg(10, 6)), 8, WOOD2, 'box', 60, None, T_(px, py, 0)); beam(P, (px, py, 0), (px, py, 2.5), .16, .16, OAK, 8, .02, 0, i); P.box(px, py, 0, .09, .09, -3, 2.5, True); qx, qy = x2 * k, y2 * k; beam(P, (px, py, 2.5), (qx, qy, 2.5), .125, .2, OAK, 8, .02, 0, i)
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
            for j in range(m + 1): a = math.pi * j / m; y = -math.cos(a); s = math.sin(a) ** .55; row.append(b.verts.new((x, y * max(.0, w * (.80 + .20 * (1 - s)) - (.045 if sgn < 0 else 0)), lerp(top, bot + (.05 if sgn < 0 else 0), s))))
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
        beam(P, (x, 0, 0), (x, 0, H + .22), .11, .11, WOOD2, 8, .01, 0, x)
        for s in (-1, 1):      # ผ้าหน้าเต็นท์ เปิดข้างหนึ่ง
            op = x > 0; y1 = W * (.62 if op else .02); P.add(([(x + .02, s * W * 1.08, .03), (x + (.32 if op else .02), s * y1, .03), (x + .02, s * .02, H - .04)], [(0, 1, 2)]), 0, tint(col, .9), 'box', 10)
    beam(P, (-L / 2 - .2, 0, H + .02), (L / 2 + .2, 0, H + .02), .08, .08, WOOD2, 8, .01, 0, 3)
    B = bmesh.new(); vs = [B.verts.new(v) for v in ((-L / 2, -W, 0), (L / 2, -W, 0), (L / 2, W, 0), (-L / 2, W, 0), (-L / 2, 0, H), (L / 2, 0, H))]; [B.faces.new([vs[i] for i in f]) for f in ((0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5))]; P.grid(B, .3)
    block(P, .1, .55, .075, 1.8, .62, .16, .03, (.30, .40, .62), 0, .06, 1, 0, 0, .02); block(P, -.62, .55, .20, .36, .5, .14, .03, (.86, .82, .74), 0, .06, 2)
    for x in (-L / 2 - .1, L / 2 + .1):
        for s in (-1, 1): beam(P, (x, 0, H), (x * 1.55, s * W * 1.35, .03), .018, .018, (.62, .50, .32), 8, 0, 0)
def tentA(P): tent(P, (.80, .70, .52), (.58, .16, .12))
def tentB(P): tent(P, (.78, .74, .64), (.13, .27, .42))
def disc_rings(P, c, d, r, sd, hot=False):      # หน้าตัดท่อนไม้: วงปีไม้ (หรือถ่านไหม้) หันไปทาง d
    d = Vector(d).normalized(); q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); n = P.seg(10, 6)
    pr = [(0, .03)] + [(r * k, .03 - .012 * k) for k in ((.3, .55, .76, .9) if P.hi else ())] + [(r * .98, .012), (r, -.01), (0, -.02)]
    if not P.hi: pr = [(0, .03), (r, .01), (0, -.02)]
    b = lathe(pr, n, wob=lambda a, z: 1 + .05 * math.sin(a * 3 + sd))
    O = Vector(c)
    def cf(co, nn):
        v = co - O; rr = (v - d * v.dot(d)).length / r
        if hot: k = .9 + .35 * max(0, noise.noise(co * 17)); return k
        k = 1.0 if rr > .97 else (.62 if int(rr * 7.5) % 2 else 1.0); return (.55, .46, .38) if rr > .86 else k
    P.add(b, 8, (.045, .035, .032) if hot else (.62, .43, .24), lambda co, nn: (co.x * .4 + .3, co.y * .4), 70, cf, Matrix.Translation(O) @ q)
def bark_log(P, pts, rad, col, sd, cf=None, n=None):      # ท่อนไม้เปลือกโอ๊ก: ลายตามยาว สเกลเดียวทุกด้าน
    n = n or P.seg(12, 6); pts = [Vector(p) for p in pts]; b = tube(pts, rad, n, cap=True, shape=lambda a, t, i: 1 + .07 * noise.noise(Vector((math.cos(a) * 2.6 + sd, math.sin(a) * 2.6, t * 4))) + .045 * math.sin(a * 7 + sd + t * 2))
    U = b.loops.layers.uv['u']; r = max(rad) if isinstance(rad, list) else rad; per = max(1, round(TAU * r)); around = max(1, round(TAU * r / 1.3)); ln = max((pts[-1] - pts[0]).length, .1)
    for f in b.faces:
        for l in f.loops: u = l[U].uv; l[U].uv = (u.y / per * around * 256, u.x / 1.15 / .36 * 256)
    P.add(b, 22, col, 'own', 60, cf)
def campfire(P):
    T = Vector; P.aoq = 14 if P.hi else 5
    # กองขี้เถ้า + วงหินวางติดพื้น
    P.add(lathe([(0, .045), (.25, .04), (.45, .022), (.55, -.03), (0, -.04)], P.seg(20, 10), wob=lambda a, z: 1 + .08 * math.sin(a * 3) + .05 * math.sin(a * 7)), 9, (.10, .09, .09), 'box', 60)
    for i in range(11):
        a = TAU * i / 11 + .05 * math.sin(i * 5); r = .165 + .035 * ((i * 5) % 4) / 3; b = rock(P, r, i + 3, (1.15, .92, .72), 6, P.seg(2, 1)); P.add(b, 9, tint(ROCK, .98 + .08 * (i % 4)), 'box', 45, lambda co, n: .6 + .4 * min(1, max(0, (math.hypot(co.x, co.y) - .5) * 5)), T_(.66 * math.cos(a), .66 * math.sin(a), r * .36, a + math.pi / 2))
    P.cyl(0, 0, .82, -.1, .2, True)
    # ฟืนดุ้นไหม้: พิงกันเป็นกระโจม ปลายในดำเป็นถ่าน
    char = lambda co, n: (lambda k: (lerp(.24, 1, k), lerp(.2, 1, k), lerp(.2, 1, k)))(max(0, min(1, (math.hypot(co.x, co.y) - .14) / .24)))
    logs = [((.50 * math.cos(a), .50 * math.sin(a), .085), (-.07 * math.cos(a + .5), -.07 * math.sin(a + .5), .40 + .03 * (i % 3)), .070 + .008 * (i % 2)) for i, a in enumerate([TAU * i / 5 + .35 for i in range(5)])] + [((-.46, .12, .082), (.34, -.20, .10), .072), ((-.12, -.44, .09), (.16, .40, .175), .062)]
    for i, (p, q, r) in enumerate(logs):
        p, q = T(p), T(q); d = q - p; mid = (p + q) / 2 + T((0, 0, .012 * (i % 3 - 1)))
        bark_log(P, [p, p.lerp(mid, .5), mid, mid.lerp(q, .5), q][::P.seg(1, 2)], [r * 1.05, r, r * .96, r * .9, r * .8][::P.seg(1, 2)], (.34, .24, .17), i, char, P.seg(9, 5))
        disc_rings(P, p, -d, r * 1.03, i); disc_rings(P, q, d, r * .8, i, True)
    # ท่อนไม้นั่ง นอนราบบนพื้น
    for i, (a, L) in enumerate(((.5, 1.9), (2.6, 1.7), (4.5, 2.0))):
        c = T((1.9 * math.cos(a), 1.9 * math.sin(a), .19)); d = T((-math.sin(a), math.cos(a), 0)); o = T((math.cos(a), math.sin(a), 0)); nk = P.seg(8, 4); pts = [c + d * (-L / 2 + L * k / nk) + o * (.025 * math.sin(k * 1.7 + i)) for k in range(nk + 1)]; R = [.232, .224, .218, .222, .216, .212, .214, .208, .214][:nk + 1]
        bark_log(P, pts, R, (.50, .37, .25), i * 3 + 1); disc_rings(P, pts[0], -d, R[0] * 1.02, i); disc_rings(P, pts[-1], d, R[-1] * 1.02, i + 3)
        for k, up in (((2, .5), (6, -.35)) if P.hi else ()):      # ตากิ่ง
            s = pts[k] + o * (.17 * (1 if up > 0 else -1)) + T((0, 0, .11)); e = s + o * (.10 if up > 0 else -.10) + T((0, 0, .07)) + d * .05; bark_log(P, [s, e], [.075, .05], (.44, .32, .22), k, None, P.seg(8, 5)); disc_rings(P, e, e - s, .052, k)
        P.box(c.x, c.y, a + math.pi / 2, L / 2, .21, -.05, .41)
    P.L.append([0, .7, 0])
    # ถ่านคุ (วัสดุ 10) ต้องอยู่ท้ายสุด: เกมดับ/จุดได้
    P.ember0 = len(P.parts)
    for i in range(P.seg(22, 7)):
        a, q = P.rr(0, TAU), .42 * math.sqrt(P.rr(0, 1)); s = P.rr(.032, .062); P.add(rock(P, s, i, (1.1, 1, .7), 3, 1), 10, (1.35, P.rr(.22, .55), .05) if i % 3 else (.55, .09, .03), 'box', 40, None, T_(q * math.cos(a), q * math.sin(a), .05 + .03 * (1 - q / .42), a), 0)
    for i, (p, q, r) in enumerate(logs):      # รอยแตกเรืองแสงที่ปลายถ่าน
        p, q = T(p), T(q); d = (q - p).normalized(); u = d.orthogonal().normalized(); v = d.cross(u)
        for k in range(P.seg(4, 0)):
            g = k * 2.4 + i; nn = u * math.cos(g) + v * math.sin(g); s0 = q - d * P.rr(.03, .09) + nn * r * .88; side = nn.cross(d)
            P.add(tube([s0 - d * .045, s0 + side * P.rr(-.02, .02), s0 + d * P.rr(.02, .05) - nn * .008], [.004, .011, .004], 4), 10, (1.4, P.rr(.35, .6), .07), 'own', 40, occ=False)
        P.add(rock(P, r * .34, i, (1, 1, .5), 3, 1), 10, (1.3, .42, .05), 'box', 40, None, Matrix.Translation(q + d * .028) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), 0)
def watchtower(P):      # หอคอยไม้ บันไดสี่เหลี่ยมรอบหอ ชานพักมีเสาตั้งบนฐานหิน
    P.aoq = 16 if P.hi else 6
    G = terr.local('watchtower', .35); H = 6.3; B, Tp = 1.75, 1.45; C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; w = lambda z: lerp(B, Tp, z / H); ex, hw = 2.75, .6; o_, i_ = ex + hw - .08, ex - hw + .08
    def foot(x, y, sz=.46, sd=0): g = G(x, y); block(P, x, y, g + .02, sz, sz, .26, sd * .3, STONE, 9, .07, sd); P.box(x, y, sd * .3, sz / 2, sz / 2, g - .11, g + .15, True); return g
    def post(x, y, top, s=.16, sd=0, sol=True):      # เสาตั้งจากฐานหินถึง top
        g = foot(x, y, .4, sd); beam(P, (x, y, g + .08), (x, y, top), s, s, WOOD2, 8, .025, 0, sd)
        if sol: P.box(x, y, 0, s / 2, s / 2, g, top, True)
        return g
    brace = lambda a, b, s=.1, sd=0: beam(P, a, b, s * .9, s, tint(WOOD2, .9), 8, .015, 0, sd)
    for i, (x, y) in enumerate(C):
        g = foot(x * w(0), y * w(0), .6, i); beam(P, (x * w(g), y * w(g), g + .05), (x * w(8.5), y * w(8.5), 8.55), .23, .23, WOOD2, 8, .03, .012, i); [P.box(x * w(z), y * w(z), 0, .12, .12, z - 1.2, z + 1.2, True) for z in (1.2, 3.6, 6.0, 7.4)]
        x2, y2 = C[(i + 1) % 4]
        for z0, z1 in ((.35, 2.95), (3.2, 5.85)):
            brace((x * w(z0), y * w(z0), z0), (x2 * w(z1), y2 * w(z1), z1), .11, i); brace((x2 * w(z0 + .05), y2 * w(z0 + .05), z0), (x * w(z1), y * w(z1), z1), .085, i + 4)
        for z, hh in ((3.08, .18), (H - .19, .18), (8.36, .14)): beam(P, (x * w(z), y * w(z), z), (x2 * w(z), y2 * w(z), z), .15, hh, WOOD2, 8, .02, 0, i)
    def plank(cx, cy, lx, ly, z, k, along='x'):      # พื้นชาน: แผ่นไม้เรียงชิด
        n = max(1, round((ly if along == 'x' else lx) / .3))
        for i in range(n):
            if along == 'x': wd = ly / n; bx, by, sx, sy = cx, cy - ly / 2 + wd * (i + .5), lx, wd - .018
            else: wd = lx / n; bx, by, sx, sy = cx - lx / 2 + wd * (i + .5), cy, wd - .018, ly
            b = cube(sx, sy, .09, .012 if P.hi else 0); baked(P, b, 8, wood(i + k, PALE), lambda c, nn, i=i, k=k: ((c.x + i * .37 + k, c.y + i * .31) if along == 'x' else (c.y + i * .37 + k, c.x + i * .31)), T_(bx, by, z - .045), 30)
        P.box(cx, cy, 0, lx / 2, ly / 2, z - .16, z)
    # บันได 4 ช่วง เริ่มจากมุม (+,-) ด้านพื้นราบ
    Q = [(ex, -ex), (ex, ex), (-ex, ex), (-ex, -ex), (ex, -ex)]; NR = 7; rise = H / 4 / NR
    for f in range(4):
        (xa, ya), (xb, yb) = Q[f], Q[f + 1]; d = Vector((xb - xa, yb - ya)).normalized(); a = math.atan2(d.y, d.x); out = Vector((d.y, -d.x)); inn = -out
        u0 = hw; u1 = 2 * ex - hw if f < 3 else .3 + ex; run = (u1 - u0) / (NR - 1 + 0.0); h0 = f * H / 4
        at = lambda u, s: (xa + d.x * u + out.x * s, ya + d.y * u + out.y * s)
        for i in range(1, NR):
            z = h0 + i * rise; u = u0 + (i - .5) * run; X, Y = at(u, 0); b = cube(min(run, .6) - .02 if run < .6 else .6, 2 * hw - .06, .085, .015 if P.hi else 0); baked(P, b, 8, wood(f * 7 + i, PALE), lambda c, nn, k=f * 7 + i: (c.y + k * .37, c.x + k * .31), T_(X, Y, z - .0425, a), 30); P.box(X, Y, a, run / 2, hw, z - .18, z)
        slope = rise / run; zc = lambda u: h0 + (u - u0) * slope + rise / 2 - .1
        for s in (-1, 1):      # แม่บันไดสองข้าง
            sv = s * (hw - .03); p0 = at(u0 - .12, sv); p1 = at(u1 + .1, sv); beam(P, (*p0, zc(u0 - .12)), (*p1, zc(u1 + .1)), .09, .27, WOOD2, 8, .015, 0, f + s)
        # ราวเชือกด้านนอก (เสาปักบนแม่บันได)
        pts = []
        for k in range(4): u = u0 + .06 + (u1 - u0 - .12) * k / 3; pts.append((*at(u, hw - .03), zc(u) + .12))
        rail(P, pts[1:3], True, .92, .0); rail(P, [(*at(u0 - .08, hw - .03), zc(u0 - .08) + .1), pts[1], pts[2], (*at(u1 + .08, hw - .03), zc(u1 + .08) + .1)], False, .92, .08)
    # ชานพักมุม + เสา + ค้ำ
    for f in range(1, 4):
        sx, sy = (1 if Q[f][0] > 0 else -1), (1 if Q[f][1] > 0 else -1); h = f * H / 4; cx, cy = sx * ex, sy * ex
        plank(cx, cy, 2 * hw, 2 * hw, h, f * 3, 'x' if f % 2 else 'y')
        po = (sx * (ex + hw - .06), sy * (ex + hw - .06)); pi = (sx * (ex - hw + .09), sy * (ex - hw + .09))
        go = post(*po, h + .98, .17, f, False); gi = post(*pi, h - .05, .16, f + 4)
        P.box(*po, 0, .085, .085, go, h + .98, True)
        for dx, dy in ((0, 1), (1, 0)):      # คานรับพื้น + ค้ำทแยงเข้าโครงหอ
            e1 = (po[0] - sx * dx * 2 * (hw - .09), po[1] - sy * dy * 2 * (hw - .09)); beam(P, (*po, h - .155), (*e1, h - .155), .1, .14, WOOD2, 8, .015, 0, f); beam(P, (*pi, h - .157), (*e1, h - .157), .098, .136, WOOD2, 8, .015, 0, f + 1)
        leg = (sx * w(h - .25), sy * w(h - .25)); beam(P, (*pi, h - .2), (*leg, h - .2), .12, .14, WOOD2, 8, .015, 0, f)
        brace((*pi, max(gi + .4, h - 1.45)), (sx * w(h - .45), sy * w(h - .45), h - .25), .1, f)
        brace((*po, max(go + .3, h - 1.5)), (po[0] - sx * .75, po[1], h - .2), .09, f); brace((*po, max(go + .3, h - 1.5)), (po[0], po[1] - sy * .75, h - .2), .085, f + 2)
        if h - max(go, gi) > 2.6: brace((*po, max(go, gi) + .3), (*pi, h - .45), .08, f); 
        # ราวชาน: สองด้านนอก
        c0 = (po[0], po[1]); rail(P, [(c0[0] - sx * 1.0, c0[1], h), (c0[0], c0[1], h), (c0[0], c0[1] - sy * 1.0, h)], True, .95, .08)
    # ชานบนสุด (ต่อเข้าพื้นหอ)
    x0, x1, y0, y1 = .3, ex + hw, -(ex + hw), -1.95; plank((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, H, 5, 'y')
    ya_ = y0 + .06
    for px in (x0 + .06, x1 - .06):
        g = post(px, ya_, H + .98, .17, int(px * 3), True); beam(P, (px, ya_, H - .153), (px, -1.7, H - .153), .12, .14, WOOD2, 8, .015, 0, 1); brace((px, ya_, H - 1.5), (px, ya_ + .8, H - .2), .09, int(px))
    beam(P, (x0 + .06, ya_, H - .156), (x1 - .06, ya_, H - .156), .1, .136, WOOD2, 8, .015, 0, 2); brace((x0 + .09, ya_, H - 1.9), (w(H - .5), -w(H - .5), H - .3), .11, 9); beam(P, (x1 - .09, ya_, max(.4, H - 3.2)), (x0 + .09, ya_, H - .5), .08, .09, WOOD2, 8, .012, 0, 3)
    beam(P, (x1 - .09, -2.02, H - .17), (w(H - .3), -w(H - .3), H - .17), .12, .14, WOOD2, 8, .015, 0, 4)
    rail(P, [(x0 + .09, -2.2, H), (x0 + .09, ya_, H), (1.5, ya_, H), (x1 - .09, ya_, H), (x1 - .09, -2.1, H)], True, .95, .08)
    plank(0, 0, 3.9, 3.9, H, 0, 'x')
    for jx in (-.62, .62): beam(P, (jx, -w(H), H - .155), (jx, w(H), H - .155), .11, .14, WOOD2, 8, .012, 0, int(jx * 5))
    e = 1.86; rail(P, [(x0 + .09, -e, H), (0, -e, H), (-e, -e, H), (-e, 0, H), (-e, e, H), (0, e, H), (e, e, H), (e, 0, H), (e, -e, H)], True, .95, .08)
    # หลังคา: ปิดมิดทั้งด้านบน ใต้ชายคา และขอบ
    b = bmesh.new(); ul = b.loops.layers.uv.new('u'); E, z0, z1 = 2.35, 8.45, 10.3
    for i in range(4):
        (xa, ya), (xb, yb) = C[i], C[(i + 1) % 4]; m = P.seg(5, 2)
        for j in range(m): t0, t1 = j / m, (j + 1) / m; f = lambda s, t: (lerp(xa, xb, s) * E * (1 - t), lerp(ya, yb, s) * E * (1 - t), lerp(z0, z1, t)); sl = math.hypot(E, z1 - z0); qd(b, ul, [f(0, t0), f(1, t0), f(1, t1), f(0, t1)], [(-E * (1 - t0) + i * 7, -t0 * sl), (E * (1 - t0) + i * 7, -t0 * sl), (E * (1 - t1) + i * 7, -t1 * sl), (-E * (1 - t1) + i * 7, -t1 * sl)], (xa + xb, ya + yb, 2))
        beam(P, (xa * E, ya * E, z0 + .03), (0, 0, z1 + .06), .12, .10, tint(OAK, .8), 8, 0, 0, i)
        beam(P, (xa * E, ya * E, z0 + .0), (xb * E, yb * E, z0 + .0), .09, .14, tint(OAK, .72), 8, .012, 0, i)      # เชิงชาย
    P.add(b, 17, (.44, .15, .10), 'own', 'keep'); P.add(([(-E, -E, z0 - .002), (E, -E, z0 - .002), (E, E, z0 - .002), (-E, E, z0 - .002)], [(3, 2, 1, 0)]), 8, tint(WOOD2, .8), lambda c, n: (c.x, c.y), 10); B2 = bmesh.new(); vs = [B2.verts.new(v) for v in ((-E, -E, z0), (E, -E, z0), (E, E, z0), (-E, E, z0), (0, 0, z1))]; [B2.faces.new([vs[i] for i in f]) for f in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0))]; P.grid(B2, .4)
    beam(P, (0, 0, 8.3), (0, 0, z0 + .02), .03, .03, IRON, 13, 0, 0); lamp(P, 0, 0, 8.1); beam(P, (0, 0, z1 - .1), (0, 0, z1 + 1.3), .06, .06, WOOD2, 8, 0, 0); b = bmesh.new(); ul = b.loops.layers.uv.new('u'); m = P.seg(8, 4)
    for j in range(m): x = lambda t: .02 + 1.1 * t; y = lambda t: .10 * math.sin(t * 6); t0, t1 = j / m, (j + 1) / m; h = lambda t: .30 * (1 - t); qd(b, ul, [(x(t0), y(t0), z1 + .95 - h(t0)), (x(t1), y(t1), z1 + .95 - h(t1)), (x(t1), y(t1), z1 + .95 + h(t1)), (x(t0), y(t0), z1 + .95 + h(t0))], [(0, 0)] * 4, (0, 1, 0))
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
    P.add(lathe([(.40, 1.77), (.38, 1.80), (.18, 1.83), (.17, 2.03), (.09, 2.23), (0, 2.29)], P.seg(16, 8), wob=lambda a, z: 1 + .04 * math.sin(a * 4)), 18, (.74, .52, .20), lambda c, n: (math.atan2(c.y, c.x) * .4, c.z * 2), 60); P.cyl(0, 0, .28, 0, 1.9, True)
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
    for i in range(P.seg(9, 4)): a = i * 2.4; q = .5 + .08 * i; P.add(lathe([(0, .0), (.10, .03), (.17, .0)], 7, wob=lambda a, z: 1 + .2 * math.cos(a * 5)), 0, (.22, .42, .14), 'box', 80, None, T_(q * math.cos(a), q * math.sin(a), .03 + .008 * (i % 3), a, .3, .2))
def crate(P):
    for i, (x, y, z, s, a) in enumerate(((0, 0, 0, .8, .1), (.95, .2, 0, .7, -.25), (.38, .1, .8, .62, .5))):
        P.add(cube(s * .94, s * .94, s * .94), 8, wood(i, PALE), 'box', 20, None, T_(x, y, z + s / 2, a)); P.box(x, y, a, s / 2, s / 2, z - .1, z + s); h = s / 2 - .04
        for u in (-1, 1):
            for v in (-1, 1):
                m = T_(x, y, z + s / 2, a); f = lambda p: tuple(m @ Vector(p)); g = h - .04; beam(P, f((-s / 2, u * h, v * h)), f((s / 2, u * h, v * h)), .09, .09, OAK, 8, .012, 0, i); beam(P, f((u * h, -g, v * h)), f((u * h, g, v * h)), .09, .09, OAK, 8, .012, 0, i); beam(P, f((u * h, v * h, -g)), f((u * h, v * h, g)), .09, .09, OAK, 8, .012, 0, i)
def signpost(P):
    beam(P, (0, 0, -.4), (0, 0, 2.5), .14, .14, WOOD2, 8, .03, .012); P.cyl(0, 0, .11, -.3, 2.5, True); P.add(lathe([(0, 2.46), (.12, 2.47), (.14, 2.54), (0, 2.72)], 4), 8, WOOD, 'box', 20, None, T_(0, 0, 0, math.pi / 4))
    for i, (z, a, c) in enumerate(((2.15, .25, PALE), (1.78, 2.5, tint(PALE, .9)), (1.41, -1.3, tint(PALE, 1.06)))):
        V = [(.02, 0, -.14), (.95, 0, -.14), (1.15, 0, 0), (.95, 0, .14), (.02, 0, .14)]; b = bmesh.new(); f = b.faces.new([b.verts.new((x, -.03, zz)) for x, _, zz in V]); e = bmesh.ops.extrude_face_region(b, geom=[f]); bmesh.ops.translate(b, vec=(0, .06, 0), verts=[v for v in e['geom'] if isinstance(v, bmesh.types.BMVert)]); baked(P, b, 8, c, lambda co, n, i=i: (co.x + i, co.z + i * .4), T_(0, 0, z, a) @ T_(-.12, .09, 0), 30)
        if P.hi: [beam(P, tuple(T_(0, 0, z, a) @ Vector((.14 + .13 * k, .13, -.05))), tuple(T_(0, 0, z, a) @ Vector((.14 + .13 * k + .05 * (k % 2), .13, .06))), .02, .02, (.16, .09, .05), 0, 0, 0) for k in range(5)]
def stump(P):
    w = lambda a, z: 1 + .06 * math.sin(a * 5) + .04 * math.sin(a * 9 + 1) + .5 * math.exp(-max(z, 0) / .16) * max(0, math.sin(a * 5)) ** 2; b = lathe([(.52, -.15), (.47, .06), (.43, .2), (.41, .42), (.40, .46)], P.seg(40, 14), wob=w); ul = b.loops.layers.uv.new('u'); P.add(b, 22, BARK_, lambda c, n: (math.atan2(c.y, c.x) * 163, c.z * 256), 70); P.add(lathe([(.40, .455), (.36, .47), (.3, .468), (.2, .472), (.1, .468), (0, .47)], P.seg(40, 14), wob=lambda a, z: 1 + .06 * math.sin(a * 5) + .04 * math.sin(a * 9 + 1)), 8, (.80, .60, .38), lambda c, n: (math.hypot(c.x, c.y) * 6, .1), 40, lambda c, n: .8 + .25 * math.sin(math.hypot(c.x, c.y) * 60)); P.cyl(0, 0, .42, -.2, .47); tuft(P, .5, .2, .02, .14, 1)
BARK_ = (.52, .43, .33)
MODELS = {f.__name__: (f, g) for f, g in ((shroomA, 0), (shroomB, 0), (shroomC, 0), (shroomD, 0), (pier, None), (gazebo, None), (boat, None), (lily, None), (tentA, 0), (tentB, 0), (campfire, 0), (watchtower, 0), (haybale, 0), (haystack, 0), (fence, 0), (scarecrow, 0), (cart, 0), (pumpkins, 0), (crate, 0), (signpost, 0), (stump, 0))}
