# แบบ 4: กังหันลมแปดเหลี่ยม ฐานหินก่อ ผนังแป้นไม้ ระเบียงเดินได้ หมวกทรงหัวหอม ใบพัดหมุน กังหันหางหมุนด้านหลัง
from m_lib import *

def house4(P):
    H = House(P, 41); hi = H.hi
    ap = lambda y: 2.22 - .118 * y
    SH, ST, TR, CAP = (.55, .45, .36), (.60, .57, .54), (.92, .89, .82), (.50, .20, .14)
    y1, yT, tq = 2.42, 6.75, math.tan(math.pi / 8)
    def face(k):
        th = k * math.pi / 4; s, c = math.sin(th), math.cos(th)
        return lambda a, y, o: (c * a + s * (ap(y) + o), y, s * a - c * (ap(y) + o))
    def scaled(F, yref): return lambda a, y, o: F(a * ap(y) / ap(yref), y, o)
    w1 = dict(x=0, y=3.30, w=.66, h=.94, k=.5); w2 = dict(x=0, y=5.10, w=.56, h=.80, k=.5)
    HF = {0: [w1, w2], 1: [], 2: [w2], 3: [w2], 4: [w1], 5: [w2], 6: [w1], 7: []}
    dr = dict(x=0, y=.24, w=.98, h=1.86)
    for k in range(8):
        F = face(k); G = scaled(F, 0); h = ap(0) * tq
        holes = [dr] if k == 0 else []
        wall(H, G, -h, h, -.5, y1, holes, 20 if hi else 2, vm(ST, .6) if hi else ST, .14, k * 2, ys=(.6, 1.5))
        if hi:
            y = -.14; row = 0
            while y < y1 - .1:
                hh = min(.32, y1 - y); hw = ap(y + hh / 2) * tq
                C = [(-.56, .56)] if k == 0 and y < 2.2 else []
                for s0, s1 in cut(-hw + .03, hw - .03, C, .1):
                    n = max(1, round((s1 - s0) / .52)); off = [.0, .12, -.12][row % 3] if n > 1 else 0
                    cuts = [s0, *[s0 + (s1 - s0) * i / n + off for i in range(1, n)], s1]
                    for a, b in zip(cuts, cuts[1:]): stone(H, F, a + .012, b - .012, y + .012, y + hh - .012, .04, ST)
                y += hh; row += 1
        # ผนังบน
        yref = 3.77 if w1 in HF[k] else 5.5; G = scaled(F, yref); h = ap(yref) * tq
        wall(H, G, -h, h, y1, yT, HF[k], 8, vm(SH, .62), .16, k * 2, ys=(4.6,))
        rows = 14 if hi else 6; rh = (yT - y1 - .12) / rows
        for r in range(rows):
            yb = y1 + .08 + r * rh; yt = yb + rh * 1.18; hw = ap(yb) * tq - .03
            C = [(w['x'] - hR(w) - .09, w['x'] + hR(w) + .09) for w in HF[k] if yb < hHi(w, 0) + .1 and yb + rh > w['y'] - .12]
            for s0, s1 in cut(-hw, hw, C, .08):
                n = max(1, round((s1 - s0) / (.30 if hi else 1.0))); off = .5 if r & 1 and n > 1 else 0
                for i in range(n + (1 if off else 0)):
                    a = max(s0, s0 + (s1 - s0) * (i - off) / n) + .006; b = min(s1, s0 + (s1 - s0) * (i + 1 - off) / n) - .006
                    if b - a < .05: continue
                    cc = tuple(round(v * 16) / 16 for v in vm(SH, H.rr(.80, 1.16) * (1 + .08 * math.sin(r * 1.7 + k))))
                    d = H.rr(-.02, .02)
                    Q = [F(a, yt, .008), F(b, yt, .008), F(b, yb + d, .055), F(a, yb + d, .055)]
                    n0 = vn(vs(F((a + b) / 2, yb, 1), F((a + b) / 2, yb, 0)))
                    H.poly(Q, n0, 8, cc, [(yt, a), (yt, b), (yb, b), (yb, a)], 30, .5)
                    if hi: H.poly([Q[3], Q[2], F(b, yb + d, .006), F(a, yb + d, .006)], (0, -1, 0), 8, vm(cc, .6), None, 20, .4)
        for w in HF[k]: window(H, F, w, trim=TR, box=1 if w is w1 and k == 0 else None, corbel=hi)
        # สันมุมแปดเหลี่ยม
        q = (k + .5) * math.pi / 4
        corner = lambda y, e: (math.sin(q) * (ap(y) + e) / math.cos(math.pi / 8), y, -math.cos(q) * (ap(y) + e) / math.cos(math.pi / 8))
        H.sweep([corner(y1, .02), corner((y1 + yT) / 2, .02), corner(yT, .02)], .17, .13, vm(TR, .92), 8, (math.sin(q), 0, -math.cos(q)), False, back=False)
    def ring8(y, e, w, d, col, m=8):
        H.sweep([(math.sin((k + .5) * math.pi / 4) * (ap(y) + e) / math.cos(math.pi / 8), y, -math.cos((k + .5) * math.pi / 4) * (ap(y) + e) / math.cos(math.pi / 8)) for k in range(9)], w, d, col, m, (0, 1, 0), False, back=True)
    ring8(4.60, .03, .11, .17, vm(TR, .92)); ring8(yT - .06, .06, .17, .24, WOOD); ring8(y1 - .02, .03, .2, .2, vm(SLAB, .92), 20)
    for a, b in ((-.5, .6), (.6, 1.5), (1.5, 2.5), (2.5, 3.4), (3.4, 4.5), (4.5, yT)):      # เหนือระเบียงเป็นชิ้นเดียว ไม่เกิดหิ้งให้ปีน
        r = ap(max(0, mix(a, b, .4))) + .03
        for k in range(4): P.box(0, 0, k * math.pi / 4, r * tq, r, a, b)
    F0 = face(0)
    arch_stones(H, F0, dr, .22, .14); door(H, F0, dr, (.24, .40, .52), wreath=False)
    steps(H, P, [(-.80, .80, .235, -2.84, -1.95, 3), (-1.0, 1.0, .115, -3.10, -2.78, 4)])
    H.box(ID, -.56, .56, -.35, .232, -2.22, -1.90, 0, 20, vm(SLAB, .72), ('y-', 'z+'))
    lantern(H, F0, .86, 1.62, .25, .72)
    # ---------- ระเบียงรอบ ----------
    RG, dk = 3.18, y1 + .13
    V = lambda k, r: (math.sin((k + .5) * math.pi / 4) * r / math.cos(math.pi / 8), -math.cos((k + .5) * math.pi / 4) * r / math.cos(math.pi / 8))
    for k in range(8):
        a, b, c, d = V(k - 1, RG), V(k, RG), V(k, ap(y1) - .05), V(k - 1, ap(y1) - .05)
        n = 6 if hi else 1
        L = lambda p, q, t: (mix(p[0], q[0], t), mix(p[1], q[1], t))
        for i in range(n):
            u, v = i / n + .006, (i + 1) / n - .006
            A, B, C, E = L(a, d, u), L(b, c, u), L(b, c, v), L(a, d, v); cc = vm(OAK, .80 + .28 * ((i * 5 + k * 3) % 7) / 6)
            H.poly([(A[0], dk, A[1]), (B[0], dk, B[1]), (C[0], dk, C[1]), (E[0], dk, E[1])], (0, 1, 0), 8, cc, [(0, u), (2.4, u), (2.4, v), (0, v)], 20, .5)
        H.poly([(p[0], dk - .09, p[1]) for p in (a, b, c, d)], (0, -1, 0), 16, WOOD2, None, 20, .7)
        H.sweep([(a[0], dk - .06, a[1]), (b[0], dk - .06, b[1])], .09, .17, WOOD, 8, (0, 1, 0))
        q = (k + .5) * math.pi / 4; s, co = math.sin(q), -math.cos(q); w = lambda r: r / math.cos(math.pi / 8)
        br = lambda r, y: (s * w(r), y, co * w(r))
        H.sweep([br(ap(1.40), 1.40), br(ap(1.7) + .12, 1.86), br(RG - .55, 2.16), br(RG - .10, dk - .10)], .13, .13, WOOD, 8, (co, 0, -s))
        if hi: H.sweep([br(ap(2.3), 2.20), br(ap(2.2) + .36, 2.28), br(RG - .8, 2.06)], .07, .07, WOOD2, 8, (co, 0, -s))
        th = k * math.pi / 4; rm = (RG + ap(y1) - .2) / 2
        P.box(math.sin(th) * rm, -math.cos(th) * rm, th, RG * tq, (RG - ap(y1) + .2) / 2, dk - .14, dk)
        if k != 6: balus(H, P, a, b, dk, .86, post=(1 if k == 7 else 0, 1), sp=.27)
    # บันไดซ้าย
    n, x0, x1 = 9, -5.42, -RG - .02
    for i in range(n):
        x = mix(x0, x1, i / n); y = dk * (i + 1) / n; w = (x1 - x0) / n
        H.box(ID, x, x + w + .035, y - .06, y, -.52, .52, .014, 8, vm(OAK, .85 + .2 * ((i * 3) % 5) / 4))
        if hi: H.box(ID, x + w - .03, x + w, y - .06, y + dk / n - .06, -.50, .50, 0, 8, vm(OAK, .6), ('x-', 'x+', 'y-', 'y+'))
        P.box(x + w / 2, 0, 0, w / 2, .55, -.3, y, True)
    sl = lambda x: (x - x0) / (x1 - x0) * dk
    for z in (-.55, .55):
        H.sweep([(x0 - .02, .0, z), (x1 + .02, dk - .02, z)], .22, .07, WOOD2, 8, (0, 0, 1))
        H.sweep([(x0 + .08, sl(x0 + .08) + .95, z), (x1, dk + .86, z)], .09, .08, vm(WOOD2, 1.15), 8, (0, 0, 1))
        for t in (.02, .34, .67):
            x = mix(x0, x1, t); H.sweep([(x, dk * t - .12, z), (x, dk * t + 1.0, z)], .10, .10, WOOD2, 8, (0, 0, 1)); H.ball((x, dk * t + 1.07, z), .06, OAK, 8, 6 if hi else 4)
        P.box((x0 + x1) / 2, z, 0, (x1 - x0) / 2, .05, [-.2, dk - .2], [.95, dk + .95], True)
    for z in (-.50, .50):      # เสารับหัวบันไดบนฐานหิน ค้ำยันถึงคานระเบียง
        xp = x1 - .03; H.sweep([(xp, -.3, z), (xp, dk - .05, z)], .13, .13, WOOD, 8, (1, 0, 0)); H.box(ID, xp - .15, xp + .15, -.2, .09, z - .15, z + .15, .035, 20, SLAB)
        if hi: H.sweep([(xp, dk - .80, z), (xp + .55, dk - .09, z)], .10, .10, WOOD2, 8, (0, 0, 1))
    H.sweep([(x1 - .03, dk - .62, -.50), (x1 - .03, dk - .62, .50)], .09, .09, WOOD2, 8, (0, 1, 0))
    zc = RG * tq
    for s in (-1, 1): balus(H, P, (-RG + .02, s * zc), (-RG + .02, s * .60), dk, .86, post=(0, 1), sp=.27)
    # ---------- หมวกกังหัน ----------
    r = lambda t: 1.90 * math.sin(clamp(t, 0, 1) * math.pi / 2) ** 1.15 * (1 + .10 * math.sin(clamp(t, 0, 1) * math.pi)) + .02
    y = lambda t: yT + .02 + 2.02 * max(0, 1 - t) ** 1.45
    revroof(H, 0, 0, r, y, CAP, 'cap', 8, sz=1.14, eave=False)
    H.lathe((0, yT, 0), [(1.62, -.04), (1.90, -.04), (1.96, .05), (1.88, .12)], 20 if hi else 10, WOOD, 8, sm=35)
    H.lathe((0, yT + 2.0, 0), [(.16, -.05), (.10, .10), (.13, .14), (.045, .22), (.11, .32), (.045, .42), (1e-5, .72)], 8 if hi else 5, GOLD, 13)
    hy, hz = yT + .66, -2.42
    H.box(ID, -.46, .46, yT + .05, yT + 1.14, -2.0, -1.2, .06, 8, (.44, .27, .17))
    rf = Roof(-2.14, -1.2, -.46, .46, yT + 1.12, .42, .12, sg=.1, fl=.1, T=lambda a, b, c: (c, b, a))
    roof(H, rf, CAP, 'cap', fin=2, ridge=True, under=True, moss=0, barge=True)
    H.tube([(0, hy, -1.3), (0, hy, -2.32)], .17, 10 if hi else 6, WOOD2, 8, True)
    H.tube([(0, hy, -2.28), (0, hy, -2.48), (0, hy, -2.60), (0, hy, -2.72)], lambda t: .27 * (1 - t * t * .9), 12 if hi else 7, vm(IRON, 1.8), 13, True)
    P.box(0, -1.60, 0, .48, .42, yT, yT + 1.1)
    sails(H, (0, hy, hz), 3.18, .76, (.95, .91, .80))
    # กังหันหางหลังหมวก
    tz, ty = 2.85, yT + .95
    H.sweep([(0, yT + .55, 1.7), (0, ty, tz - .05)], .14, .14, WOOD, 8, (1, 0, 0)); H.sweep([(0, yT + .08, 1.9), (0, ty - .2, tz - .25)], .09, .09, WOOD2, 8, (1, 0, 0))
    for s in (-1, 1): H.sweep([(s * .5, yT + .15, 1.55), (s * .06, ty - .06, tz - .2)], .08, .08, WOOD2)
    H.tube([(-.20, ty, tz), (.30, ty, tz)], .07, 7 if hi else 5, IRON, 13, True)
    sails(H, (.20, ty, tz), .95, .30, (.80, .18, .14), ax=(1, 0))
    P.grid(H.shell('cap'), .28)
    # รอกยกกระสอบ
    if hi:
        H.sweep([(.80, 6.45, .80), (2.25, 6.45, 2.25)], .14, .14, WOOD, 8, (0, 1, 0)); H.tube([(2.15, 6.38, 2.15), (2.15, 4.35, 2.15)], .016, 4, (.62, .52, .34), 0)
        sack(H, 2.15, 2.15, .9, 3.8)
    # กระสอบ โม่หิน ถัง
    for x, z, s, yy in ((1.72, -2.32, 1, 0), (2.12, -1.98, .92, 0), (1.95, -2.20, .85, .5)):
        sack(H, x, z, s, yy); P.cyl(x, z, .22, yy - .1, yy + .58 * s)
    mr = 2.30; mx, mz = -.7071 * mr, -.7071 * mr; lean = .25
    seg = 18 if hi else 7
    nm = (-.7071, -.7071); tg = (.7071, -.7071)
    def pt(i, r, o):
        c, s_ = math.cos(i / seg * TAU) * r, math.sin(i / seg * TAU) * r; d = -s_ * lean + o * .97
        return (mx + tg[0] * c + nm[0] * d, .42 + s_ * .97 + o * lean, mz + tg[1] * c + nm[1] * d)
    for i in range(seg):
        for (r0, o0), (r1, o1), col in (((.085, -.08), (.53, -.07), .9), ((.53, -.07), (.53, .07), 1.0), ((.53, .07), (.085, .08), .82)):
            a = i + .5; s_ = o0 + o1 if o0 + o1 else o0; ca, sa = math.cos(a / seg * TAU), math.sin(a / seg * TAU); n = (tg[0] * ca, sa, tg[1] * ca) if r0 == r1 else (nm[0] * s_, 0, nm[1] * s_)
            H.poly([pt(i, r0, o0), pt(i + 1, r0, o0), pt(i + 1, r1, o1), pt(i, r1, o1)], n, 20, vm((.68, .65, .60), col), None, 30, .5)
    P.box(mx, mz, -math.pi / 4, .52, .22, -.1, 1.0)
    barrel(H, 2.62, .75, .95); P.cyl(2.62, .75, .32, -.3, .77, True)
    H.ivy(face(1), [(-.5, .1), (-.2, .8), (-.45, 1.5), (-.15, 2.2)], [], 34)
    H.flush()
    return H
