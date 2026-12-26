from kit import *
STN = (.56, .54, .53)
# กำแพงหินก่อ: p → q (x, y) หนา t · ช่วงความสูง H = [(ระยะเริ่ม, สูง)…] · ช่องประตู/หน้าต่าง W = [(กลาง, กว้าง, ล่าง, สูงรวมโค้ง)…]
def wall(P, p, q, t, H, W=(), z0=-1.2, col=STN, sol=True, cap=True, zb=0):
    d = Vector((q[0] - p[0], q[1] - p[1], 0)); L = d.length; a = math.atan2(d.y, d.x); m = T_(p[0], p[1], zb, a); b = bmesh.new(); ul = b.loops.layers.uv.new('u'); hy = t / 2; hh = lambda u: [h for s, h in H if s <= u + 1e-6][-1]; K = {0, L} | {s for s, _ in H if s < L}
    for c, w, lo, hi in W: K |= {round(c - w / 2 + w * i / P.seg(12, 6), 4) for i in range(P.seg(12, 6) + 1)}
    st = P.seg(1.3, 3.2); K = sorted(K); K2 = []
    for x, y in zip(K, K[1:]): n = max(1, round((y - x) / st)); K2 += [x + (y - x) * i / n for i in range(n)]
    K2.append(L)
    quad = lambda Q, uv, n: qd(b, ul, Q, uv, n)
    def face(u0, u1, a0, a1, h, s):      # ผนังด้านหน้า/หลัง แบ่งตามสูงให้เงาบังแสงละเอียด
        n = max(1, round((h - min(a0, a1)) / st))
        for i in range(n): A = [lerp(a0, h, i / n), lerp(a1, h, i / n), lerp(a1, h, (i + 1) / n), lerp(a0, h, (i + 1) / n)]; quad([(u0, s * hy, A[0]), (u1, s * hy, A[1]), (u1, s * hy, A[2]), (u0, s * hy, A[3])], [(u0, A[0]), (u1, A[1]), (u1, A[2]), (u0, A[3])], (0, s, 0))
    prev = None
    for u0, u1 in zip(K2, K2[1:]):
        if u1 - u0 < 1e-5: continue
        h = hh((u0 + u1) / 2); mid = (u0 + u1) / 2; sp = [(z0, z0, h)]
        for c, w, lo, hi in W:
            if abs(mid - c) < w / 2:
                ar = lambda u: hi - w / 2 + math.sqrt(max(0, (w / 2) ** 2 - (u - c) ** 2)); a0, a1 = ar(u0), ar(u1)
                if h > max(a0, a1): sp = [(a0, a1, h)] + ([(z0, z0, lo)] if lo > z0 else []); quad([(u0, -hy, a0), (u1, -hy, a1), (u1, hy, a1), (u0, hy, a0)], [(u0, 0), (u1, 0), (u1, t), (u0, t)], (0, 0, -1))
                if lo > z0: quad([(u0, -hy, lo), (u1, -hy, lo), (u1, hy, lo), (u0, hy, lo)], [(u0, 0), (u1, 0), (u1, t), (u0, t)], (0, 0, 1))
        for a0, a1, h1 in sp: face(u0, u1, a0, a1, h1, -1); face(u0, u1, a0, a1, h1, 1)
        quad([(u0, -hy, h), (u1, -hy, h), (u1, hy, h), (u0, hy, h)], [(u0, 0), (u1, 0), (u1, t), (u0, t)], (0, 0, 1))
        if prev is None: quad([(u0, -hy, z0), (u0, hy, z0), (u0, hy, h), (u0, -hy, h)], [(0, z0), (t, z0), (t, h), (0, h)], (-1, 0, 0))
        elif abs(prev - h) > 1e-3: x, y = sorted((prev, h)); quad([(u0, -hy, x), (u0, hy, x), (u0, hy, y), (u0, -hy, y)], [(0, x), (t, x), (t, y), (0, y)], (prev - h, 0, 0))
        prev = h
    quad([(L, -hy, z0), (L, hy, z0), (L, hy, prev), (L, -hy, prev)], [(0, z0), (t, z0), (t, prev), (0, prev)], (1, 0, 0))
    for c, w, lo, hi in W:      # ข้างช่องประตู
        for x in (c - w / 2, c + w / 2): e = hi - w / 2; quad([(x, -hy, max(lo, z0)), (x, hy, max(lo, z0)), (x, hy, e), (x, -hy, e)], [(0, lo), (t, lo), (t, e), (0, e)], (c - x, 0, 0))
        n = P.seg(9, 5); r = w / 2; e = hi - r      # หินเรียงโค้งรอบช่อง
        for i in range(n):
            g0, g1 = math.pi * i / n, math.pi * (i + 1) / n - .03; pr = []
            for s in (-1, 1):
                for g, rr in ((g0, r - .03), (g1, r - .03), (g1, r + .42), (g0, r + .42)): pr.append((c - rr * math.cos(g), s * (hy + .07), e + rr * math.sin(g)))
            P.add((pr, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]), 20, tint(SLAB, .88 + .16 * ((i * 7) % 5) / 5), 'box', 30, None, m)
        for s in (-1, 1):
            z = max(lo, 0); k = 0
            while z < e - .05: h = min(.46, e - z); wd = .50 if k & 1 else .34; block(P, *(m @ Vector((c + s * (r - .03 + wd / 2), 0, z + h / 2 - zb))).to_tuple()[:2], z + h / 2 + zb, wd, t + .14, h - .02, a, tint(SLAB, .86 + .05 * (k * 3 % 4)), 20, .03, k + s); z += h; k += 1
    P.add(b, 2, col, 'own', 'keep', None, m)
    if P.hi:      # หินนูนออกมาบางก้อน
        for i in range(int(L * 1.6)):
            u = P.rr(.5, L - .5); z = .34 * int(P.rr(0, 1) * hh(u) / .34) + .17
            if any(abs(u - c) < w / 2 + .9 for c, w, *_ in W) or z > hh(u) - .3 or z < .1: continue
            s = P.R.choice((-1, 1)); c = m @ Vector((u, s * (hy + .015), z)); block(P, c.x, c.y, c.z, P.rr(.4, .62), .12, .31, a, tint(col, P.rr(.8, 1.15)), 20, .035, i)
    if cap:
        for s, h in H:      # หินทับหลังที่ยังเหลือ
            pass
    if sol:
        E = [(s, h) for s, h in H] + [(L, 0)]; ops = sorted((c - w / 2, c + w / 2, lo, hi - w * .16) for c, w, lo, hi in W)
        for (s0, h), (s1, _) in zip(E, E[1:]):
            x = s0; seg = []
            for o0, o1, lo, hi in ops:
                if o1 <= s0 or o0 >= s1: continue
                seg += [(x, max(o0, s0), z0, h), (max(o0, s0), min(o1, s1), hi, h)] + ([(max(o0, s0), min(o1, s1), z0, lo)] if lo > 0 else []); x = min(o1, s1)
            seg.append((x, s1, z0, h))
            for x0, x1, a0, a1 in seg:
                if x1 - x0 > .02 and a1 - a0 > .02: c = m @ Vector(((x0 + x1) / 2, 0, 0)); P.box(c.x, c.y, a, (x1 - x0) / 2, hy, a0 + zb, a1 + zb)
def merlons(P, p, q, t, z, n0=0, w=.8, gap=.75, h=.72, col=STN):
    d = Vector((q[0] - p[0], q[1] - p[1])); L = d.length; a = math.atan2(d.y, d.x); u = .2; i = 0
    while u + w < L:
        if (i * 5 + n0) % 7 != 3:
            hh = h * (1 if (i * 3 + n0) % 5 else .5); x, y = p[0] + d.x / L * (u + w / 2), p[1] + d.y / L * (u + w / 2); P.add(cube(w, t, hh, .03 if P.hi else 0), 2, col, uvrand(i), 30, None, T_(x, y, z + hh / 2, a)); block(P, x, y, z + hh + .05, w + .1, t + .1, .11, a, SLAB, 20, .03, i); P.box(x, y, a, w / 2, t / 2, z, z + hh + .1, True)
        u += w + gap; i += 1
def stairs(P, x, y, a, n, w, r=.28, tr=.42, z=0, col=SLAB):      # ขั้นบันไดหินจาก (x, y) ขึ้นไปทิศ a
    c, s = math.cos(a), math.sin(a)
    for i in range(n):
        u = (i + .5) * tr; h = z + (i + 1) * r; X, Y = x + c * u, y + s * u; block(P, X, Y, h - .09, tr + .06, w + .1, .18, a, tint(col, .90 + .05 * (i * 5 % 4)), 20, .03, i); P.add(cube(tr, w, max(.1, h - z - .15 + .6)), 2, tint(STN, .92), 'box', 20, None, T_(X, Y, (h - .15 + z - .6) / 2, a)); P.box(X, Y, a, tr / 2, w / 2, z - .6, h)
def rtower(P, x, y, r, H, th=.8, door=None, col=STN, seg=None):      # หอกลม ขอบแตกตามรายการ H (สูงรอบวง)
    n = seg or P.seg(32, 14); m = len(H); hh = lambda i: H[int((i % n) / n * m)]; b = bmesh.new(); ul = b.loops.layers.uv.new('u'); st = P.seg(1.3, 4)
    quad = lambda Q, uv, n: qd(b, ul, Q, uv, n)
    for i in range(n):
        a0, a1 = TAU * i / n, TAU * (i + 1) / n; h = hh(i); am = (a0 + a1) / 2; lo = -1.2; dr = door and abs((am - door[0] + math.pi) % TAU - math.pi) < door[1]
        if dr: lo = door[2]
        for R, s in ((r, 1), (r - th, -1)):
            k = max(1, round((h - lo) / st))
            for j in range(k): z0, z1 = lerp(lo, h, j / k), lerp(lo, h, (j + 1) / k); fl = 1 + (.10 * max(0, 1 - max(z0, 0) / 1.2) if s > 0 else 0); f2 = 1 + (.10 * max(0, 1 - max(z1, 0) / 1.2) if s > 0 else 0); quad([(R * fl * math.cos(a0), R * fl * math.sin(a0), z0), (R * fl * math.cos(a1), R * fl * math.sin(a1), z0), (R * f2 * math.cos(a1), R * f2 * math.sin(a1), z1), (R * f2 * math.cos(a0), R * f2 * math.sin(a0), z1)], [(a0 * r, z0), (a1 * r, z0), (a1 * r, z1), (a0 * r, z1)], (s * math.cos(am), s * math.sin(am), 0))
        for z in ([h, lo] if dr else [h]): quad([(R * math.cos(a), R * math.sin(a), z) for R, a in ((r - th, a0), (r - th, a1), (r, a1), (r, a0))], [(a0 * r, 0), (a1 * r, 0), (a1 * r, th), (a0 * r, th)], (0, 0, 1 if z == h else -1))
        for a, h2, i2 in ((a0, hh(i - 1), i - 1), (a1, hh(i + 1), i + 1)):
            if h2 < h - 1e-3: quad([(R * math.cos(a), R * math.sin(a), z) for R, z in ((r - th, h2), (r, h2), (r, h), (r - th, h))], [(0, h2), (th, h2), (th, h), (0, h)], ((-1 if i2 < i else 1) * -math.sin(a), (-1 if i2 < i else 1) * math.cos(a), 0))
            am2 = TAU * (i2 + .5) / n
            if not dr and door and abs((am2 - door[0] + math.pi) % TAU - math.pi) < door[1]: quad([(R * math.cos(a), R * math.sin(a), z) for R, z in ((r - th, -1.2), (r, -1.2), (r, door[2]), (r - th, door[2]))], [(0, -1.2), (th, -1.2), (th, door[2]), (0, door[2])], ((-1 if i2 < i else 1) * math.sin(a), (-1 if i2 < i else 1) * -math.cos(a), 0))
        t = 2 * math.tan(math.pi / n) * (r - th / 2) / 2 + .04; c = (x + (r - th / 2) * math.cos(am), y + (r - th / 2) * math.sin(am)); P.box(*c, am, th / 2, t, lo, h)
    P.add(b, 2, col, 'own', 'keep', None, T_(x, y, 0))
def column(P, x, y, h, r=.42, brk=False, sd=0):
    n = P.seg(20, 10); fl = (lambda a, z: 1 - .055 * abs(math.sin(a * 6))) if P.hi else None; P.add(lathe([(r * 1.02, .30), (r * .98, h * .33), (r * .93, h * .66), (r * .88, h)] + ([] if brk else []), 72 if P.hi else 10, wob=fl), 20, SLAB, 'box', 50, None, T_(x, y, 0)); block(P, x, y, .06, r * 2.9, r * 2.9, .36, sd, SLAB, 20, .05, sd); P.add(lathe([(r * 1.32, .22), (r * 1.36, .28), (r * 1.3, .36), (r * 1.06, .42), (r, .44)], n), 20, SLAB, 'box', 60, None, T_(x, y, 0))
    if brk: b = rock(P, r * .92, sd, (1, 1, .55), 5, P.seg(3, 1)); P.add(b, 20, SLAB, 'box', 40, None, T_(x, y, h)); P.cyl(x, y, r, -.1, h + r * .4)
    else: P.add(lathe([(r * .9, h - .02), (r * 1.0, h + .04), (r * 1.25, h + .2), (r * 1.28, h + .26), (0, h + .26)], n), 20, SLAB, 'box', 50, None, T_(x, y, 0)); block(P, x, y, h + .34, r * 2.8, r * 2.8, .18, 0, SLAB, 20, .04, sd); P.cyl(x, y, r, -.1, h + .43)
def rubble(P, x, y, R, n, s0=.16, s1=.45, col=STN, z=0):
    for i in range(n if P.hi else n // 3):
        a, q = P.rr(0, TAU), R * math.sqrt(P.rr(0, 1)); s = P.rr(s0, s1); X, Y = x + q * math.cos(a), y + q * math.sin(a); h = s * P.rr(.55, .8); block(P, X, Y, z + h * .36, s * P.rr(1.1, 1.7), s, h, P.rr(0, 3), tint(col, P.rr(.85, 1.12)), 20, .06, i, P.rr(-.25, .25), P.rr(-.25, .25), .05)
        if s > .3: P.box(X, Y, 0, s * .6, s * .5, z - .1, z + h * .8, True)
def crystal(P, x, y, z, h, r, col, a=0, tl=0, M=10):
    P.add(lathe([(0, -.1 * h), (r * .8, 0), (r, h * .55), (r * .55, h * .82), (0, h)], 6), M, col, 'box', 10, lambda c, n: .55 + .75 * max(0, n.z * .5 + .5), T_(x, y, z, a, tl))
def castle(P):
    # ลานในปราสาท
    n = P.seg(10, 5); W_, D_ = 22, 18
    for i in range(n):
        for j in range(P.seg(8, 4)):
            nx, ny = W_ / n, D_ / P.seg(8, 4)
            if (i * 7 + j * 5) % 9 < (6 if P.hi else 7): block(P, -11 + nx * (i + .5), -9 + ny * (j + .5), -.03, nx - .08, ny - .08, .14, 0, tint(SLAB, .72 + .06 * ((i * 3 + j * 7) % 5)), 20, .05, i + j * 11, P.rr(-.012, .012), P.rr(-.012, .012))
    # กำแพงหน้า (ประตูโค้ง) ซ้าย ขวา หลัง
    wall(P, (-11, -9), (11, -9), 1.5, [(0, 3.74), (5, 4.08), (7.6, 5.1), (14.4, 4.08), (17.6, 3.74), (18.6, 3.06), (19.4, 2.38), (20.2, 1.7), (21, 1.36)], [(11, 3.2, -1, 3.9)]); merlons(P, (-10, -9.55), (-3.6, -9.55), .36, 3.74); merlons(P, (3.6, -9.55), (6.4, -9.55), .36, 4.08, 2); merlons(P, (-3.3, -9.55), (3.4, -9.55), .36, 5.1, 1)
    wall(P, (-11, -9), (-11, 9), 1.5, [(0, 3.74), (9.4, 3.4), (10.2, 2.72), (11, 2.04), (11.9, 1.36), (12.6, .68), (15, 1.02), (16, 1.7), (17, 2.38)]); merlons(P, (-11.55, -8), (-11.55, 0), .36, 3.74, 3)
    wall(P, (11, -9), (11, 9), 1.5, [(0, 1.36), (1, .68), (2.2, .34), (3.4, .68), (4.2, 1.36), (5, 2.04), (5.8, 2.72), (6.6, 3.4), (7.4, 3.74)], [(14, 1.7, 1, 2.9)]); merlons(P, (11.55, -1.4), (11.55, 8), .36, 3.74, 4)
    wall(P, (-11, 9), (11, 9), 1.5, [(0, 2.72), (2, 3.4), (4, 3.74), (18, 3.74)]); 
    # บันไดขึ้นสันกำแพง: ริมกำแพงหน้าด้านใน และริมกำแพงขวา
    stairs(P, -2.9, -7.65, math.pi, 13, 1.3, .285); P.add(cube(1.9, 1.3, 4.9), 2, STN, 'box', 20, None, T_(-9.3, -7.65, 1.25)); block(P, -9.3, -7.65, 3.66, 1.95, 1.4, .18, 0, SLAB, 20, .03, 3); P.box(-9.3, -7.65, 0, .97, .65, -1, 3.74)
    # หอกลมมุมซ้ายหน้า (สูง มีหลังคาพัง) กับมุมขวาหลัง
    rtower(P, -11.6, -9.6, 2.5, [7.8, 7.8, 7.5, 7.1, 6.5, 5.8, 5.4, 5.8, 6.5, 7.1, 7.8, 7.8], .7, (math.radians(45), .32, 0)); rtower(P, 11.4, 9.4, 2.7, [6.8, 6.8, 6.1, 5.4, 4.76, 4.08, 4.76, 5.4, 6.1, 6.8, 6.8, 6.8], .75)
    for x, y, r, h in ((-11.6, -9.6, 1.86, 3.74), (11.4, 9.4, 2.0, 3.74)): P.add(lathe([(0, h), (r, h), (r, h - .22), (0, h - .22)], P.seg(20, 10)), 8, WOOD2, 'box', 20, None, T_(x, y, 0)); P.cyl(x, y, r, h - .22, h)
    for h, R in ((3.0, 2.62), (6.2, 2.62)):
        if P.hi or h > 4: P.add(lathe([(R - .12, h), (R + .06, h + .05), (R + .06, h + .2), (R - .12, h + .26)], P.seg(32, 14), math.radians(215)), 20, SLAB, 'box', 40, None, T_(-11.6, -9.6, 0, math.radians(140)))
    # หอใหญ่ด้านหลัง สองชั้น ผนังพังไปมุมหนึ่ง
    x0, x1, y0, y1 = -6.2, 2.6, 2.4, 9; U = 4.42
    wall(P, (x0, y0), (x1, y0), .9, [(0, 9.86), (1.4, 9.18), (2.6, 8.5), (3.4, 7.82), (5.2, 7.14), (6.2, 6.12), (7.2, 5.1), (8, 4.42)], [(4.4, 2.0, -1, 3.2), (2, 1.0, 5.5, 7.3), (5.6, 1.0, 5.2, 6.6)])
    wall(P, (x0, y0), (x0, y1), .9, [(0, 9.86), (4, 10.2), (6, 9.86)], [(3.3, 1.1, 5.4, 7.5), (3.3, .9, 1.5, 2.9)]); wall(P, (x1, y0), (x1, y1), .9, [(0, 4.42), (1.2, 4.76), (2.4, 5.44), (3.4, 6.12), (4.4, 7.14), (5.4, 8.16)], [(3.6, 1.0, 1.4, 2.8)])
    wall(P, (x0, y1), (x1, y1), .92, [(0, 9.86), (3, 10.2), (5.4, 9.86), (7, 8.84), (8, 8.16)], [(2.6, 1.1, 5.4, 7.5), (6, 1.1, 5.4, 7.5)])
    xl, xh, yl, yh = x0 + .45, x1 - .45, y0 + .45, y1 - .46      # พื้นชั้นสองไม้ เว้นช่องบันได
    for i in range(P.seg(18, 6)):
        nn = P.seg(18, 6); w = (xh - xl) / nn; a = xl + w * (i + .5); hole = a > xh - 1.55; L0 = yl; L1 = yh if not hole else yl + 1.15
        beam(P, (a, L0, U - .06), (a, L1, U - .06), w - .02, .12, tint(WOOD2, .85 + .08 * (i * 7 % 5)), 8, .012, .006, i)
    P.box((xl + xh - 1.55) / 2, (yl + yh) / 2, 0, (xh - 1.55 - xl) / 2, (yh - yl) / 2, U - .14, U); P.box(xh - .775, yl + .575, 0, .775, .575, U - .14, U)
    for y in (yl + .9, (yl + yh) / 2, yh - .9): beam(P, (xl, y, U - .28), (xh - 1.55, y, U - .28), .26, .3, WOOD, 8, .03, .01, y)
    n = 13; r = (U) / (n + 0.0)      # บันไดไม้ขึ้นชั้นสอง แนบผนังขวา เดินจากหลังมาหน้า
    ns = 14; rs = U / ns
    for i in range(ns):
        y = yh - .1 - (i + .5) * .32; z = (i + 1) * rs; w = 1.3; block(P, xh - .75, y, z - .06, w, .36, .1, 0, tint(OAK, .85 + .1 * (i % 3) / 2), 8, .015, i, 0, 0, .005); P.box(xh - .75, y, 0, w / 2, .17, z - .3, z)
    for x in (xh - 1.38, xh - .12): beam(P, (x, yh - .1, .1), (x, yh - .1 - ns * .32, U - .12), .08, .26, WOOD, 8, .015, 0, x)
    # ซากเสากับซุ้มในลาน แท่นคริสตัลโบราณ
    for i, (x, y, h, k) in enumerate(((5.2, -4.6, 3.6, 0), (8.2, -4.6, 3.6, 0), (5.2, 0, 2.1, 1), (8.2, 0, 3.6, 0), (5.2, 4.6, 1.2, 1), (8.2, 4.6, 2.8, 1))): column(P, x, y, h, .40, bool(k), i + 3)
    block(P, 6.7, -4.6, 4.24, 4.1, .9, .42, 0, SLAB, 20, .06, 5); P.box(6.7, -4.6, 0, 2.05, .45, 4.03, 4.45); block(P, 8.2, -2.3, 4.24, .84, 3.9, .40, 0, tint(SLAB, .94), 20, .06, 8); P.box(8.2, -2.3, 0, .42, 1.95, 4.04, 4.44)
    b = lathe([(.42, 0), (.40, 2.3)], 64 if P.hi else 10, wob=(lambda a, z: 1 - .055 * abs(math.sin(a * 6))) if P.hi else None); P.add(b, 20, SLAB, 'box', 50, None, T_(3.0, 3.4 - 5.2, .38, .5, math.pi / 2)); P.bar((3.0 , -1.8, .74), (3.0 + 2.3 * math.sin(.5), -1.8 - 2.3 * math.cos(.5), .74), .56, .8)
    for i, (r, z) in enumerate(((1.9, .24), (1.45, .48), (1.0, .72))): P.add(lathe([(0, z), (r - .05, z), (r, z - .05), (r, z - .5)], P.seg(8, 8)), 20, tint(SLAB, .9 + .07 * i), 'box', 25, None, T_(-3.4, -3.0, 0, math.pi / 8)); P.cyl(-3.4, -3.0, r * .96, -.3, z)
    P.add(lathe([(.86, .725), (.92, .725), (.92, .74), (.86, .74)], P.seg(32, 12)), 10, (.10, .62, .95), 'box', 20, None, T_(-3.4, -3.0, 0)); crystal(P, -3.4, -3.0, 1.35, 1.5, .34, (.12, .62, 1.05)); P.cyl(-3.4, -3.0, .3, .7, 2.8, True)
    for i in range(5): a = i * TAU / 5; crystal(P, -3.4 + .62 * math.cos(a), -3.0 + .62 * math.sin(a), .7, P.rr(.35, .55), .10, (.10, .50, .95), a, .35)
    P.L.append([-3.4, 2.0, -3.0])
    # ธงเก่า โคมประตู เศษหิน
    for x, y, z, a in ((-2.55, -9.86, 3.6, 0), (2.55, -9.86, 3.6, 0)):
        b = bmesh.new(); ul = b.loops.layers.uv.new('u'); m = P.seg(8, 3); G = [[b.verts.new((x + (i - .5) * .9, y - .05 - .05 * math.sin(j / m * 5), z - j / m * 2.3)) for i in range(2)] for j in range(m + 1)]
        for j in range(m):
            f = b.faces.new((G[j][0], G[j][1], G[j + 1][1], G[j + 1][0]))
            for l, u in zip(f.loops, ((0, j / m), (1, j / m), (1, (j + 1) / m), (0, (j + 1) / m))): l[ul].uv = u
        P.add(b, 12, (.36, .10, .42), 'own', 60); beam(P, (x - .6, y - .05, z + .02), (x + .6, y - .05, z + .02), .07, .07, IRON, 13, 0, 0)
    for x in (-2.2, 2.2):
        P.add(lathe([(.03, .34), (.16, .2), (.15, .18), (.1, .18)], P.seg(8, 6)), 13, IRON, 'box', 30, None, T_(x, -10.05, 2.5)); P.add(lathe([(.09, .18), (.115, 0), (.08, -.16)], P.seg(8, 6)), 5, (1, .72, .34), 'box', 60, None, T_(x, -10.05, 2.5)); P.add(lathe([(.11, -.16), (.11, -.2), (0, -.26)], P.seg(8, 6)), 13, IRON, 'box', 30, None, T_(x, -10.05, 2.5)); beam(P, (x, -9.7, 2.95), (x, -10.1, 2.95), .05, .05, IRON, 13, 0, 0); P.L.append([x, 2.5, -10.05])
    rubble(P, 9.6, -7.2, 2.0, 26, .2, .6); rubble(P, -9.4, 4.2, 1.7, 22, .2, .55); rubble(P, 1.2, 1.2, 1.6, 18, .18, .5); rubble(P, 13, -6, 1.8, 12, .2, .5); rubble(P, -13, 4.5, 1.6, 12, .2, .5)
MODELS = dict(castle=(castle, 0))
