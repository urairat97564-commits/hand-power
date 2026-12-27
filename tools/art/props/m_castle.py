from kit import *
STN = (.56, .54, .53)
# กำแพงหินก่อ: p → q (x, y) หนา t · ช่วงความสูง H = [(ระยะเริ่ม, สูง)…] · ช่องประตู/หน้าต่าง W = [(กลาง, กว้าง, ล่าง, สูงรวมโค้ง)…]
# สันกำแพง = หินทับสันเรียงแถวเดียวต่อระดับ (ผิวบน = h) · ตัวกำแพงไม่มีฝาบน จึงไม่มีผิวซ้อนระนาบ
CH, OH, BV = .18, .09, .03      # หินทับสัน: หนา ยื่น ลบมุม
def holes(u, W):      # ช่องโหว่ที่ตำแหน่ง u (รวมช่องที่ซ้อนกันในแนวตั้ง)
    o = []
    for c, w, lo, hi in W:
        if abs(u[1] - c) < w / 2: ar = lambda x: hi - w / 2 + math.sqrt(max(0, (w / 2) ** 2 - (x - c) ** 2)); o.append((lo, ar(u[0]), ar(u[2])))
    return sorted(o)
def chip(P, x, y, z, a, sd, col=SLAB):      # หินแตกก้อนเดียววางบนสันที่ต่ำกว่า ตรงรอยหัก
    r = random.Random(sd * 131 + 7); sx, sy, sz = .34 + .1 * r.random(), .42 + .2 * r.random(), .2 + .06 * r.random()
    block(P, x, y, z + sz / 2 - .05, sx, sy, sz, a + r.uniform(-.25, .25), tint(col, .86 + .1 * r.random()), 20, .06, sd, r.uniform(-.06, .06), r.uniform(-.1, .1), .025, 1); P.box(x, y, a, sx / 2, sy / 2, z - .05, z + sz - .05, True)
def wall(P, p, q, t, H, W=(), z0=-1.2, col=STN, sol=True, c0=0, c1=0, zb=0):
    d = Vector((q[0] - p[0], q[1] - p[1], 0)); L = d.length; a = math.atan2(d.y, d.x); m = T_(p[0], p[1], zb, a); b = bmesh.new(); ul = b.loops.layers.uv.new('u'); hy = t / 2; hh = lambda u: [h for s, h in H if s <= u + 1e-6][-1]; K = {0, L} | {s for s, _ in H if 0 < s < L}
    for c, w, lo, hi in W: K |= {round(c - w / 2 + w * i / P.seg(12, 6), 4) for i in range(P.seg(12, 6) + 1)}
    st = P.seg(1.3, 3.2); K = sorted(K); K2 = []
    for x, y in zip(K, K[1:]): n = max(1, round((y - x) / st)); K2 += [x + (y - x) * i / n for i in range(n)]
    K2.append(L); top = lambda h: h - CH + .04
    quad = lambda Q, uv, n: qd(b, ul, Q, uv, n)
    def face(u0, u1, a0, a1, h0, h1, s):      # ผนังด้านหน้า/หลัง แบ่งตามสูงให้เงาบังแสงละเอียด
        n = max(1, round((max(h0, h1) - min(a0, a1)) / st))
        for i in range(n): A = [lerp(a0, h0, i / n), lerp(a1, h1, i / n), lerp(a1, h1, (i + 1) / n), lerp(a0, h0, (i + 1) / n)]; quad([(u0, s * hy, A[0]), (u1, s * hy, A[1]), (u1, s * hy, A[2]), (u0, s * hy, A[3])], [(u0, A[0]), (u1, A[1]), (u1, A[2]), (u0, A[3])], (0, s, 0))
    def cross(u, x, y, nx):
        if y - x > 1e-3: quad([(u, -hy, x), (u, hy, x), (u, hy, y), (u, -hy, y)], [(0, x), (t, x), (t, y), (0, y)], (nx, 0, 0))
    prev = None
    for u0, u1 in zip(K2, K2[1:]):
        if u1 - u0 < 1e-5: continue
        h = top(hh((u0 + u1) / 2)); lo0, lo1 = z0, z0
        for lo, a0, a1 in holes((u0, (u0 + u1) / 2, u1), W):
            if lo > max(lo0, lo1) + 1e-3:
                for s in (-1, 1): face(u0, u1, lo0, lo1, lo, lo, s)
                quad([(u0, -hy, lo), (u1, -hy, lo), (u1, hy, lo), (u0, hy, lo)], [(u0, 0), (u1, 0), (u1, t), (u0, t)], (0, 0, 1))
            quad([(u0, -hy, a0), (u1, -hy, a1), (u1, hy, a1), (u0, hy, a0)], [(u0, 0), (u1, 0), (u1, t), (u0, t)], (0, 0, -1)); lo0, lo1 = a0, a1
        for s in (-1, 1): face(u0, u1, lo0, lo1, h, h, s)
        if prev is None: cross(u0, z0, h, -1)
        elif abs(prev - h) > 1e-3: cross(u0, min(prev, h), max(prev, h), prev - h)
        prev = h
    cross(L, z0, prev, 1)
    for c, w, lo, hi in W:      # ข้างช่องประตู/หน้าต่าง + หินเรียงกรอบ
        for x in (c - w / 2, c + w / 2): e = hi - w / 2; quad([(x, -hy, max(lo, z0)), (x, hy, max(lo, z0)), (x, hy, e), (x, -hy, e)], [(0, lo), (t, lo), (t, e), (0, e)], (c - x, 0, 0))
        n = P.seg(9, 5); r = w / 2; e = hi - r      # หินเรียงโค้งรอบช่อง
        for i in range(n):
            g0, g1 = math.pi * i / n, math.pi * (i + 1) / n - .02; pr = []
            for s in (-1, 1):
                for g, rr in ((g0, r - .05), (g1, r - .05), (g1, r + .42), (g0, r + .42)): pr.append((c - rr * math.cos(g), s * (hy + .045), e + rr * math.sin(g)))
            P.add((pr, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]), 20, tint(SLAB, .88 + .16 * ((i * 7) % 5) / 5), 'box', 30, None, m)
        for s in (-1, 1):
            z = max(lo, 0); k = 0
            while z < e - .05: h = min(.46, e - z); wd = .50 if k & 1 else .34; c_ = m @ Vector((c + s * (r - .05 + wd / 2), 0, 0)); block(P, c_.x, c_.y, z + h / 2 + zb, wd, t + .20, h - .025, a, tint(SLAB, .86 + .05 * (k * 3 % 4)), 20, .03, k + s, 0, 0, .008); z += h; k += 1
        if lo > 0: c_ = m @ Vector((c, 0, 0)); block(P, c_.x, c_.y, lo - .02 + zb, w + .3, t + .24, .14, a, tint(SLAB, .92), 20, .03, 7, 0, 0, 0)      # ธรณีหน้าต่าง
    P.add(b, 2, col, 'own', 'keep', None, m)
    # หินทับสัน: แต่ละระดับเรียงก้อนชิดกัน ก้อนปลายที่สูงกว่ายื่นคลุมรอยหัก
    runs = []
    for i, (s, h) in enumerate(H):
        e = H[i + 1][0] if i + 1 < len(H) else L; s2, e2 = max(s, 0), min(e, L)
        if e2 - s2 < .05: continue
        if runs and abs(runs[-1][2] - h) < 1e-3: runs[-1][1] = e2
        else: runs.append([s2, e2, h])
    for i, (s, e, h) in enumerate(runs):
        s_, e_ = s, e
        if i == 0: s_ += c0 if c0 else -.045
        else: s_ -= .06 if runs[i - 1][2] < h else .022      # ต่ำกว่า: ปลายฝังในก้อนสูง
        if i == len(runs) - 1: e_ -= c1 if c1 else -.045
        else: e_ += .06 if runs[i + 1][2] < h else .022
        R = random.Random(int(p[0] * 71 + p[1] * 13 + s * 997 + h * 31)); n = max(1, round((e_ - s_) / P.seg(.68, 1.9))); C = [s_] + [s_ + (e_ - s_) * (j + R.uniform(-.14, .14)) / n for j in range(1, n)] + [e_]
        for j, (x, y) in enumerate(zip(C, C[1:])):
            c_ = m @ Vector(((x + y) / 2, 0, 0)); block(P, c_.x, c_.y, h - CH / 2 + zb, y - x, t + 2 * OH, CH, a, tint(SLAB, .80 + .2 * R.random()), 20, BV, j, 0, 0, 0, 1)
        for o, at, sg in ((i - 1, s, 1), (i + 1, e, -1)):      # ก้อนหินแตกตรงรอยหัก
            if P.hi and 0 <= o < len(runs) and runs[o][2] > h + .2 and e - s > .7: c_ = m @ Vector((at + sg * .3, R.uniform(-.1, .1) * t, 0)); chip(P, c_.x, c_.y, h + zb, a, int(at * 37 + h * 11))
    if P.hi:      # หินนูนออกมาบางก้อน (ไม่ให้ซ้อนกันเอง)
        used = []
        for i in range(int(L * 1.6)):
            u = P.rr(.6, L - .6); z = .34 * int(P.rr(0, 1) * hh(u) / .34) + .17; s = P.R.choice((-1, 1)); wd = P.rr(.4, .62); k = P.rr(.8, 1.15)
            if any(abs(u - c) < w / 2 + .9 for c, w, *_ in W) or z > min(hh(u - .4), hh(u + .4)) - .45 or z < .1 or any(s == o[2] and abs(u - o[0]) < .75 and abs(z - o[1]) < .36 for o in used): continue
            used.append((u, z, s)); c = m @ Vector((u, s * (hy + .015), z)); block(P, c.x, c.y, c.z, wd, .12, .29, a, tint(col, k), 20, .035, i, 0, 0, .012)
    if sol:
        U = sorted({0, L} | {s for s, _ in H if 0 < s < L} | {max(0, min(L, x)) for c, w, *_ in W for x in (c - w / 2, c + w / 2)})
        for x0, x1 in zip(U, U[1:]):
            if x1 - x0 < .02: continue
            mid = (x0 + x1) / 2; lo_ = z0; c = m @ Vector((mid, 0, 0))
            for c_, w, lo, hi in sorted((w_ for w_ in W if abs(mid - w_[0]) < w_[1] / 2), key=lambda w_: w_[2]):
                if lo - lo_ > .02: P.box(c.x, c.y, a, (x1 - x0) / 2, hy, lo_ + zb, lo + zb)
                lo_ = hi - w * .16
            if hh(mid) - lo_ > .02: P.box(c.x, c.y, a, (x1 - x0) / 2, hy, lo_ + zb, hh(mid) + zb)
def merlons(P, p, q, t, z, n0=0, w=.8, gap=.75, h=.72, col=STN):
    d = Vector((q[0] - p[0], q[1] - p[1])); L = d.length; a = math.atan2(d.y, d.x); u = .06; i = 0
    while u + w <= L - .04:
        if (i * 5 + n0) % 7 != 3:
            brk = not (i * 3 + n0) % 5; hh = h * (.5 if brk else 1); x, y = p[0] + d.x / L * (u + w / 2), p[1] + d.y / L * (u + w / 2)
            P.add(cube(w, t, hh + .03, .025 if P.hi else 0), 2, col, uvrand(i), 30, None, T_(x, y, z + (hh - .03) / 2, a))
            if brk: chip(P, x, y, z + hh, a, i + n0 * 9, SLAB)
            else: block(P, x, y, z + hh + .025, w + .1, t + .1, .17, a, SLAB, 20, .035, i, 0, 0, 0)
            P.box(x, y, a, w / 2, t / 2, z, z + hh + .1, True)
        u += w + gap; i += 1
def stairs(P, x, y, a, n, w, r=.28, tr=.42, z=0, col=SLAB):      # ขั้นบันไดหินจาก (x, y) ขึ้นไปทิศ a
    c, s = math.cos(a), math.sin(a)
    for i in range(n):
        u = (i + .5) * tr; h = z + (i + 1) * r; X, Y = x + c * u, y + s * u; block(P, X, Y, h - .09, tr + .06, w + .1, .18, a, tint(col, .90 + .05 * (i * 5 % 4)), 20, .03, i); P.add(cube(tr, w, max(.1, h - z - .15 + .6)), 2, tint(STN, .92), 'box', 20, None, T_(X, Y, (h - .15 + z - .6) / 2, a)); P.box(X, Y, a, tr / 2, w / 2, z - .6, h)
def arcstone(P, x, y, r0, r1, a0, a1, z0, z1, col, bv=BV, M=20, sd=0):      # หินโค้งหนึ่งก้อน (ปิดรอบ)
    V = [(rr * math.cos(g), rr * math.sin(g), z) for z in (z0, z1) for rr, g in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
    b = bmesh.new(); vs = [b.verts.new(v) for v in V]; [b.faces.new([vs[i] for i in f]) for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))]
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    if P.hi and bv: bmesh.ops.bevel(b, geom=b.edges[:] + b.verts[:], offset=bv, segments=1, profile=.5, affect='EDGES')
    P.add(b, M, col, uvrand(sd), 35, None, T_(x, y, 0))
def rtower(P, x, y, r, H, th=.8, door=None, col=STN, seg=None):      # หอกลม ขอบแตกตามรายการ H (สูงรอบวง) · door = (มุม, ครึ่งกว้างเชิงมุม, สูง)
    n = seg or P.seg(32, 14); m = len(H); hh = lambda i: H[int((i % n) / n * m)]; b = bmesh.new(); ul = b.loops.layers.uv.new('u'); st = P.seg(1.3, 4); R_ = random.Random(int(x * 91 + y * 17))
    quad = lambda Q, uv, n: qd(b, ul, Q, uv, n); isd = lambda i: door and abs((TAU * (i + .5) / n - door[0] + math.pi) % TAU - math.pi) < door[1]; fl = lambda z, s: 1 + (.10 * max(0, 1 - max(z, 0) / 1.2) if s > 0 else 0)
    def radial(a, z0, z1, sg):
        if z1 - z0 < 1e-3: return
        K = [z0] + [z for z in (0, .6, 1.2) if z0 < z < z1] + [z1]
        for za, zb in zip(K, K[1:]): quad([(R * fl(z, s) * math.cos(a), R * fl(z, s) * math.sin(a), z) for R, z, s in ((r - th, za, -1), (r, za, 1), (r, zb, 1), (r - th, zb, -1))], [(0, za), (th, za), (th, zb), (0, zb)], (-sg * math.sin(a), sg * math.cos(a), 0))
    for i in range(n):
        a0, a1 = TAU * i / n, TAU * (i + 1) / n; h = hh(i) - CH + .04; am = (a0 + a1) / 2; dr = isd(i); lo = door[2] if dr else -1.2
        for R, s in ((r, 1), (r - th, -1)):
            K = [lo] + [z for z in (0, .6, 1.2) if lo < z < h]; k = max(1, round((h - K[-1]) / st)); K += [lerp(K[-1], h, (j + 1) / k) for j in range(k)]
            for z0, z1 in zip(K, K[1:]): f1, f2 = fl(z0, s), fl(z1, s); quad([(R * f1 * math.cos(a0), R * f1 * math.sin(a0), z0), (R * f1 * math.cos(a1), R * f1 * math.sin(a1), z0), (R * f2 * math.cos(a1), R * f2 * math.sin(a1), z1), (R * f2 * math.cos(a0), R * f2 * math.sin(a0), z1)], [(a0 * r, z0), (a1 * r, z0), (a1 * r, z1), (a0 * r, z1)], (s * math.cos(am), s * math.sin(am), 0))
        if dr: quad([(R * math.cos(g), R * math.sin(g), lo) for R, g in ((r - th, a0), (r - th, a1), (r, a1), (r, a0))], [(a0 * r, 0), (a1 * r, 0), (a1 * r, th), (a0 * r, th)], (0, 0, -1))
        # รอยต่อกับช่องถัดไป (หินหักต่างระดับ / ข้างประตู)
        j = i + 1; h2 = hh(j) - CH + .04; lo2 = door[2] if isd(j) else -1.2
        if abs(h - h2) > 1e-3: radial(a1, min(h, h2), max(h, h2), 1 if h > h2 else -1)
        if abs(lo - lo2) > 1e-3: radial(a1, min(lo, lo2), max(lo, lo2), 1 if lo < lo2 else -1)
        # หินทับสัน
        top = hh(i); arcstone(P, x, y, r - th - OH, r + OH, a0 - (.04 / r if abs(hh(i - 1) - top) > 1e-3 else 0), a1 + (.04 / r if abs(hh(i + 1) - top) > 1e-3 else 0), top - CH, top, tint(SLAB, .80 + .2 * R_.random()), sd=i)
        for o, ang, sg in ((i - 1, a0, 1), (i + 1, a1, -1)):
            if P.hi and hh(o) > top + .2: g = ang + sg * .17; chip(P, x + (r - th / 2) * math.cos(g), y + (r - th / 2) * math.sin(g), top, g + math.pi / 2, i * 7 + int(sg))
        t = 2 * math.tan(math.pi / n) * (r - th / 2) / 2 + .04; c = (x + (r - th / 2) * math.cos(am), y + (r - th / 2) * math.sin(am)); P.box(*c, am, th / 2, t, lo, hh(i))
    if door:      # กรอบประตู: ทับหลังหินก้อนใหญ่กับหินเสาข้าง
        ids = [i for i in range(n) if isd(i)]; g0, g1 = TAU * ids[0] / n, TAU * (ids[-1] + 1) / n
        arcstone(P, x, y, r - th - .09, r + .09, g0 - .14, g1 + .14, door[2] - .06, door[2] + .34, tint(SLAB, .9), sd=3)
        for g, sg in ((g0, -1), (g1, 1)):
            z = 0; k = 0
            while z < door[2] - .1: hgt = min(.46, door[2] - .06 - z); wd = .24 if k & 1 else .17; aa, bb = sorted((g - sg * .025, g + sg * wd / r)); arcstone(P, x, y, r - th - .07, r * fl(z + .2, 1) + .09, aa, bb, z, z + hgt - .02, tint(SLAB, .84 + .05 * (k % 3)), sd=k); z += hgt; k += 1
    P.add(b, 2, col, 'own', 'keep', None, T_(x, y, 0))
def column(P, x, y, h, r=.42, brk=False, sd=0):
    n = P.seg(20, 10); fl = (lambda a, z: 1 - .055 * abs(math.sin(a * 6))) if P.hi else None; P.add(lathe([(r * 1.02, .30), (r * .98, h * .33), (r * .93, h * .66), (r * .88, h)] + ([] if brk else []), 72 if P.hi else 10, wob=fl), 20, SLAB, 'box', 50, None, T_(x, y, 0)); block(P, x, y, .06, r * 2.9, r * 2.9, .36, sd, SLAB, 20, .05, sd); P.add(lathe([(r * 1.32, .22), (r * 1.36, .28), (r * 1.3, .36), (r * 1.06, .42), (r, .44)], n), 20, SLAB, 'box', 60, None, T_(x, y, 0))
    if brk: b = rock(P, r * (.92 if P.hi else 1.12), sd, (1, 1, .55), 5, P.seg(3, 1)); P.add(b, 20, SLAB, 'box', 40, None, T_(x, y, h)); P.cyl(x, y, r, -.1, h + r * .4)
    else: P.add(lathe([(r * .9, h - .02), (r * 1.0, h + .04), (r * 1.25, h + .2), (r * 1.28, h + .26), (0, h + .26)], n), 20, SLAB, 'box', 50, None, T_(x, y, 0)); block(P, x, y, h + .34, r * 2.8, r * 2.8, .18, 0, SLAB, 20, .04, sd); P.cyl(x, y, r, -.1, h + .43)
def rubble(P, x, y, R, n, s0=.16, s1=.45, col=STN, z=0):      # ก้อนร่วง: ไม่ทับกันเอง
    put = P.__dict__.setdefault('rub', [])
    for i in range(n if P.hi else n // 3):
        s = P.rr(s0, s1)
        for _ in range(12):
            a, q = P.rr(0, TAU), R * math.sqrt(P.rr(0, 1)); X, Y = x + q * math.cos(a), y + q * math.sin(a)
            if all(math.hypot(X - u, Y - v) > (s + w) * .8 for u, v, w in put): break
        else: continue
        put.append((X, Y, s)); h = s * P.rr(.55, .8); block(P, X, Y, z + h * .36, s * P.rr(1.1, 1.7), s, h, P.rr(0, 3), tint(col, P.rr(.85, 1.12)), 20, .06, i, P.rr(-.25, .25), P.rr(-.25, .25), .05)
        if s > .3: P.box(X, Y, 0, s * .6, s * .5, z - .1, z + h * .8, True)
def crystal(P, x, y, z, h, r, col, a=0, tl=0, M=10):
    P.add(lathe([(0, -.1 * h), (r * .8, 0), (r, h * .55), (r * .55, h * .82), (0, h)], 6), M, col, 'box', 10, lambda c, n: .55 + .75 * max(0, n.z * .5 + .5), T_(x, y, z, a, tl))
def castle(P):
    P.aoq = 20 if P.hi else 6
    # ลานในปราสาท
    n = P.seg(10, 5); W_, D_ = 22, 18
    for i in range(n):
        for j in range(P.seg(8, 4)):
            nx, ny = W_ / n, D_ / P.seg(8, 4)
            if (i * 7 + j * 5) % 9 < (6 if P.hi else 7): block(P, -11 + nx * (i + .5), -9 + ny * (j + .5), -.03, nx - .08, ny - .08, .14, 0, tint(SLAB, .72 + .06 * ((i * 3 + j * 7) % 5)), 20, .05, i + j * 11, P.rr(-.012, .012), P.rr(-.012, .012))
    # กำแพงรอบ: หน้า/หลังกินมุม กำแพงข้างจบที่หน้าในของกำแพงหน้า/หลัง ไม่ซ้อนกัน · ปลายที่ชนหอจบในเนื้อหอ
    def shift(H, W, d): return [(0, [h for s_, h in H if s_ <= d + 1e-6][-1] if d > 0 else H[0][1])] + [(s_ - d, h) for s_, h in H if s_ - d > 0], [(c - d, w, lo, hi) for c, w, lo, hi in W]
    def W2(p, q, t, H, W=(), d=0, **k): H2, W_2 = shift(H, W, d); wall(P, p, q, t, H2, W_2, **k)
    W2((-9.86, -9), (11.75, -9), 1.5, [(0, 3.74), (5, 4.08), (7.6, 5.1), (14.4, 4.08), (17.6, 3.74), (18.6, 3.06), (19.4, 2.38), (20.2, 1.7), (21, 1.36)], [(11, 3.2, -1, 3.9)], 1.14)
    merlons(P, (-9.0, -9.55), (-6.08, -9.55), .36, 3.74); merlons(P, (-5.95, -9.55), (-3.45, -9.55), .36, 4.08, 2); merlons(P, (-3.35, -9.55), (3.35, -9.55), .36, 5.1, 1); merlons(P, (3.5, -9.55), (6.55, -9.55), .36, 4.08, 2)
    W2((-11, -7.86), (-11, 8.25), 1.5, [(0, 3.74), (9.4, 3.4), (10.2, 2.72), (11, 2.04), (11.9, 1.36), (12.6, .68), (15, 1.02), (16, 1.7), (17, 2.38)], (), 1.14); merlons(P, (-11.55, -6.9), (-11.55, 0), .36, 3.74, 3)
    W2((11, -8.25), (11, 7.36), 1.5, [(0, 1.36), (1, .68), (2.2, .34), (3.4, .68), (4.2, 1.36), (5, 2.04), (5.8, 2.72), (6.6, 3.4), (7.4, 3.74)], [(14, 1.7, 1, 2.9)], .75, c0=OH); merlons(P, (11.55, -1.4), (11.55, 7.0), .36, 3.74, 4)
    W2((-11.75, 9), (9.36, 9), 1.5, [(0, 2.72), (2.75, 3.4), (4.75, 3.74)], ())
    # บันไดขึ้นสันกำแพง: ริมกำแพงหน้าด้านใน
    stairs(P, -2.9, -7.5, math.pi, 13, 1.2, .285); P.add(cube(1.92, 1.4, 4.79), 2, STN, 'box', 20, None, T_(-9.3, -7.55, 1.195)); block(P, -9.245, -7.48, 3.65, 1.83, 1.3, .18, 0, SLAB, 20, .03, 3, 0, 0, 0); P.box(-9.3, -7.55, 0, .97, .7, -1, 3.74)
    # หอกลมมุมซ้ายหน้า (สูง มีหลังคาพัง) กับมุมขวาหลัง
    T1 = [7.8, 7.8, 7.5, 7.1, 6.5, 5.8, 5.4, 5.8, 6.5, 7.1, 7.8, 7.8]
    rtower(P, -11.6, -9.6, 2.5, T1, .7, (math.radians(255), .32, 2.35)); rtower(P, 11.4, 9.4, 2.7, [6.8, 6.8, 6.1, 5.4, 4.76, 4.08, 4.76, 5.4, 6.1, 6.8, 6.8, 6.8], .75)
    for x, y, r, h in ((-11.6, -9.6, 1.82, 3.7), (11.4, 9.4, 1.98, 3.7)): P.add(lathe([(0, h - .22), (r, h - .22), (r, h), (0, h)], P.seg(32, 14)), 8, WOOD2, 'box', 20, None, T_(x, y, 0)); P.cyl(x, y, r, h - .22, h)
    for h, R in ((3.0, 2.62), (6.2, 2.62)):      # คิ้วหินรอบหอ เฉพาะช่วงที่ผนังยังสูงถึง
        if P.hi or h > 4:
            ns = P.seg(32, 14)
            for i in range(ns):
                g0, g1 = TAU * i / ns, TAU * (i + 1) / ns; d = (math.degrees((g0 + g1) / 2) - 140) % 360
                if d < 215 and min(T1[int(i / ns * 12)], T1[int((i + .99) / ns * 12)]) > h + .7: arcstone(P, -11.6, -9.6, 2.42, R + .07, g0, g1, h, h + .24, tint(SLAB, .88 + .04 * (i % 3)), .025, sd=i)
    # หอใหญ่ด้านหลัง สองชั้น ผนังพังไปมุมหนึ่ง
    x0, x1, y0, y1 = -6.2, 2.6, 2.4, 9; U = 4.38
    W2((x0 - .45, y0), (x1 + .45, y0), .9, [(0, 9.86), (1.85, 9.18), (3.05, 8.5), (3.85, 7.82), (5.65, 7.14), (6.65, 6.12), (7.65, 5.1), (8.45, 4.42)], [(4.85, 2.0, -1, 3.2), (2.45, 1.0, 5.5, 7.3), (6.05, 1.0, 5.05, 6.45)])
    W2((x0, y0 + .45), (x0, y1 - .46), .9, [(0, 9.86), (4, 10.2), (6, 9.86)], [(3.3, 1.1, 5.4, 7.5), (3.3, .9, 1.5, 2.9)], .45, c0=OH, c1=OH)
    W2((x1, y0 + .45), (x1, y1 - .46), .9, [(0, 4.42), (1.2, 4.76), (2.4, 5.44), (3.4, 6.12), (4.4, 7.14), (5.4, 8.16)], [(3.6, 1.0, 1.4, 2.8)], .45, c0=OH, c1=OH)
    W2((x0 - .45, y1), (x1 + .45, y1), .92, [(0, 9.86), (3.45, 10.2), (5.85, 9.86), (7.45, 8.84), (8.45, 8.16)], [(3.05, 1.1, 5.4, 7.5), (6.45, 1.1, 5.4, 7.5)])
    xl, xh, yl, yh = x0 + .45, x1 - .45, y0 + .45, y1 - .46      # พื้นชั้นสองไม้ เว้นช่องบันได
    for i in range(P.seg(18, 6)):
        nn = P.seg(18, 6); w = (xh - xl) / nn; a = xl + w * (i + .5); hole = a > xh - 1.55; L0 = yl; L1 = yh if not hole else yl + 1.15
        beam(P, (a, L0, U - .06), (a, L1, U - .06), w - .02, .12, tint(WOOD2, .85 + .08 * (i * 7 % 5)), 8, .012, 0, i)
    P.box((xl + xh - 1.55) / 2, (yl + yh) / 2, 0, (xh - 1.55 - xl) / 2, (yh - yl) / 2, U - .14, U); P.box(xh - .775, yl + .575, 0, .775, .575, U - .14, U)
    for y in (yl + .9, (yl + yh) / 2, yh - .9): beam(P, (xl, y, U - .26), (xh - 1.55, y, U - .26), .26, .3, WOOD, 8, .03, .01, y)
    ns = 14; rs = (U - .04) / ns      # บันไดไม้ขึ้นชั้นสอง แนบผนังขวา เดินจากหลังมาหน้า
    for i in range(ns):
        y = yh - .1 - (i + .5) * .32; z = (i + 1) * rs; w = 1.3; block(P, xh - .75, y, z - .06, w, .36, .1, 0, tint(OAK, .85 + .1 * (i % 3) / 2), 8, .015, i, 0, 0, .005); P.box(xh - .75, y, 0, w / 2, .17, z - .3, z)
    for x in (xh - 1.2, xh - .3): beam(P, (x, yh - .1, .1), (x, yh - .1 - ns * .32, U - .12), .08, .26, WOOD, 8, .015, 0, x)
    # ซากเสากับซุ้มในลาน แท่นคริสตัลโบราณ
    for i, (x, y, h, k) in enumerate(((5.2, -4.6, 3.6, 0), (8.2, -4.6, 3.6, 0), (5.2, 0, 2.1, 1), (8.2, 0, 3.6, 0), (5.2, 4.6, 1.2, 1), (8.2, 4.6, 2.8, 1))): column(P, x, y, h, .40, bool(k), i + 3)
    block(P, 6.7, -4.6, 4.24, 4.1, .9, .42, 0, SLAB, 20, .06, 5); P.box(6.7, -4.6, 0, 2.05, .45, 4.03, 4.45); block(P, 8.2, -2.21, 4.23, .84, 3.82, .40, 0, tint(SLAB, .94), 20, .06, 8); P.box(8.2, -2.21, 0, .42, 1.91, 4.03, 4.43)
    b = lathe([(.42, 0), (.40, 2.3)], 64 if P.hi else 10, wob=(lambda a, z: 1 - .055 * abs(math.sin(a * 6))) if P.hi else None); P.add(b, 20, SLAB, 'box', 50, None, T_(3.0, 3.4 - 5.2, .38, .5, math.pi / 2)); P.bar((3.0 , -1.8, .74), (3.0 + 2.3 * math.sin(.5), -1.8 - 2.3 * math.cos(.5), .74), .56, .8)
    for i, (r, z) in enumerate(((1.9, .24), (1.45, .48), (1.0, .72))): P.add(lathe([(0, z), (r - .05, z), (r, z - .05), (r, z - .5)], P.seg(8, 8)), 20, tint(SLAB, .9 + .07 * i), 'box', 25, None, T_(-3.4, -3.0, 0, math.pi / 8)); P.cyl(-3.4, -3.0, r * .96, -.3, z)
    P.add(lathe([(.84, .70), (.94, .70), (.94, .765), (.84, .765), (.84, .70)], P.seg(32, 12)), 10, (.10, .62, .95), 'box', 20, None, T_(-3.4, -3.0, 0)); crystal(P, -3.4, -3.0, 1.35, 1.5, .34, (.12, .62, 1.05)); P.cyl(-3.4, -3.0, .3, .7, 2.8, True)
    for i in range(5): a = i * TAU / 5; crystal(P, -3.4 + .62 * math.cos(a), -3.0 + .62 * math.sin(a), .7, P.rr(.35, .55), .10, (.10, .50, .95), a, .35)
    P.L.append([-3.4, 2.0, -3.0])
    # ธงเก่า โคมประตู เศษหิน
    for x, y, z, a in ((-2.55, -9.89, 3.6, 0), (2.55, -9.89, 3.6, 0)):
        b = bmesh.new(); ul = b.loops.layers.uv.new('u'); m = P.seg(8, 3); G = [[b.verts.new((x + (i - .5) * .9, y - .1 - .05 * math.sin(j / m * 5), z - j / m * 2.3)) for i in range(2)] for j in range(m + 1)]
        for j in range(m):
            f = b.faces.new((G[j][0], G[j][1], G[j + 1][1], G[j + 1][0]))
            for l, u in zip(f.loops, ((0, j / m), (1, j / m), (1, (j + 1) / m), (0, (j + 1) / m))): l[ul].uv = u
        P.add(b, 12, (.36, .10, .42), 'own', 60); beam(P, (x - .6, y - .1, z + .02), (x + .6, y - .1, z + .02), .07, .07, IRON, 13, 0, 0)
    for x in (-2.2, 2.2):
        P.add(lathe([(.03, .34), (.16, .2), (.15, .18), (.1, .18)], P.seg(8, 6)), 13, IRON, 'box', 30, None, T_(x, -10.05, 2.5)); P.add(lathe([(.09, .18), (.115, 0), (.08, -.16)], P.seg(8, 6)), 5, (1, .72, .34), 'box', 60, None, T_(x, -10.05, 2.5)); P.add(lathe([(.11, -.16), (.11, -.2), (0, -.26)], P.seg(8, 6)), 13, IRON, 'box', 30, None, T_(x, -10.05, 2.5)); beam(P, (x, -9.7, 2.95), (x, -10.1, 2.95), .05, .05, IRON, 13, 0, 0); P.L.append([x, 2.5, -10.05])
    rubble(P, 9.6, -7.2, 2.0, 26, .2, .6); rubble(P, -9.4, 4.2, 1.7, 22, .2, .55); rubble(P, 1.2, 1.2, 1.6, 18, .18, .5); rubble(P, 13, -6, 1.8, 12, .2, .5); rubble(P, -13, 4.5, 1.6, 12, .2, .5)
MODELS = dict(castle=(castle, 0))
