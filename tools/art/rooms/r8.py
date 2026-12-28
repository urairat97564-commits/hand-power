# ห้อง 8: หอคอยพ่อมดสามชั้น — โถงแท่นธาตุกับธงเจ็ดผืน · ห้องทดลองคริสตัลลอย · ห้องนอนดูดาวกับโครงมังกรแขวน
from rk import *
N16, AP = 16, 5.0
YF = (0.0, 3.6, 7.2); WTOP, APEX = 10.3, 12.6
HS = AP * math.tan(math.pi / N16)
C = TAU / 48
FLIGHT = ((8 * C, 18 * C, 11 * C), (29 * C, 39 * C, 32 * C))      # (เริ่ม, จบ, เริ่มช่องพื้น)
NS, RI, RO = 16, 3.72, 4.98
STONE, STONE2, WOOD, WD2, GOLD, IVORY = (.58, .53, .62), (.44, .40, .50), (.42, .25, .14), (.28, .16, .10), (.90, .70, .30), (.93, .89, .76)
I = lambda a, b, c: (a, b, c)

def roofy(x, z): return WTOP + (APEX - WTOP) * max(0, 1 - math.hypot(x, z) / AP) + .12
def pol(t, r, y=0): return (math.sin(t) * r, y, -math.cos(t) * r)
def side(k):
    t = k * TAU / N16; s, c = math.sin(t), math.cos(t)
    return lambda a, y, o: (s * (AP - o) + c * a, y, -c * (AP - o) + s * a)

def eyes():
    o = []
    for lv, y0 in enumerate(YF):
        for y in (.35, 1.1, 1.8, 2.5) + ((3.4,) if lv == 2 else ()):
            for r, n in ((0, 1), (1.5, 8), (2.8, 14), (4.0, 22)):
                for i in range(n):
                    t = i / n * TAU + .11
                    if r > 3.5 and any(a - .1 < t < b + .1 for a, b, _ in FLIGHT): continue
                    o.append(pol(t, r, y0 + y))
    return o + [(0, 1.2, -5.1)]

def in_hole(t, lv):
    a, b, h = FLIGHT[lv - 1]; return h - 1e-6 < t % TAU < b - 1e-6

def floor(R, lv, cols, m, under=None):
    y = YF[lv]; n = 48 if R.hi else 48
    rings = [0, .9, 1.8, 2.75, RI, AP + .12] if R.hi else [0, 2.2, RI, AP + .12]
    Rn = random.Random(31 + lv)
    for i in range(n):
        t0, t1 = i * C, (i + 1) * C
        for j, (r0, r1) in enumerate(zip(rings, rings[1:])):
            if lv and r0 >= RI - .01 and in_hole((t0 + t1) / 2, lv): continue
            if r0 == 0 and i % 4: continue
            if r0 == 0: pts = [(0, y, 0)] + [pol(k * C, r1, y) for k in range(i, i + 5)]
            else: pts = [pol(t0, r0, y), pol(t0, r1, y), pol(t1, r1, y), pol(t1, r0, y)]
            c = vm(cols[(j + i // 2) % len(cols)], Rn.uniform(.88, 1.12))
            R.quad(pts, (0, 1, 0), c, m, [(p[2] * 1.0 + j, p[0]) for p in pts] if m == 8 else [(p[0], p[2]) for p in pts])
            if lv:
                q = [(p[0], y - .24, p[2]) for p in pts]
                R.quad(q, (0, -1, 0), vm(under, .9 + .2 * ((i // 2) % 2)), 8, [(p[2] + j, p[0]) for p in q])
    if lv:
        a, b, h = FLIGHT[lv - 1]
        # ขอบช่องบันได
        for k in range(round(h / C), round(b / C)):
            p, q = pol(k * C, RI, y), pol((k + 1) * C, RI, y)
            R.quad([(p[0], y - .24, p[2]), (q[0], y - .24, q[2]), q, p], (p[0], 0, p[2]), vm(WOOD, 1.1), 8)
        for t, sg in ((h, 1), (b, -1)):
            p, q = pol(t, RI, y), pol(t, AP + .1, y)
            R.quad([(p[0], y - .24, p[2]), (q[0], y - .24, q[2]), q, p], (math.cos(t) * sg, 0, math.sin(t) * sg), vm(WOOD, 1.1), 8)
        # ราวกันตกรอบช่อง
        k0, k1 = round(h / C), round(b / C); m_ = 3
        P = [pol(mix(h, b, i / m_), RI - .06) for i in range(m_ + 1)]
        for i in range(m_):
            balus(R, R.P, (P[i][0], P[i][2]), (P[i + 1][0], P[i + 1][2]), y, .92, WOOD, (1, 1 if i == m_ - 1 else 0), .26)
        a_, b_ = pol(h - .02, RI - .06), pol(h - .02, AP - .08)
        balus(R, R.P, (a_[0], a_[2]), (b_[0], b_[2]), y, .92, WOOD, (0, 1), .24)
        # ของแข็งพื้น
        for a3 in (0, TAU / 6, TAU / 3): R.solid(0, 0, a3, 3.2, 1.86, y - .24, y)
        for k in range(24):
            t = (k + .5) * TAU / 24
            if in_hole(t, lv): continue
            hw = .66 / 4.27 + .003          # ปลายพื้นชิดช่องบันได = ต้องไม่ยื่นเข้าไปในช่อง (เดิมกันขั้นรองสุดท้าย)
            if in_hole(t + hw, lv): t -= hw - (h - t % TAU)
            elif in_hole(t - hw, lv): t += hw - (t % TAU - b)
            p = pol(t, 4.27); R.solid(p[0], p[2], t, .66, .78, y - .24, y)
        # คานใต้พื้น
        for k in range(8):
            t = k * TAU / 8 + .2
            r1 = RI - .1 if in_hole(t, lv) or in_hole(t + .08, lv) or in_hole(t - .08, lv) else AP + .02
            R.sweep([pol(t, .3, y - .3), pol(t, r1, y - .3)], .13, .15, WD2, 8, (0, 1, 0), False)
        R.turn(0, y - .42, 0, [(1e-4, 0), (.22, .04), (.34, .18)], WD2, 8, 16)

def stair(R, lv):
    a, b, _ = FLIGHT[lv]; y0 = YF[lv]; rise = (YF[lv + 1] - y0) / NS; d = (b - a) / NS
    for i in range(NS):
        t0, t1 = a + i * d, a + (i + 1) * d; top = y0 + (i + 1) * rise; tm = (t0 + t1) / 2
        T = [pol(t0 - .012, RI - .04, top), pol(t0 - .012, RO + .02, top), pol(t1, RO + .02, top), pol(t1, RI - .04, top)]
        c = vm(WOOD, 1.18 if i % 2 else 1.05)
        R.quad(T, (0, 1, 0), c, 8, [(p[0] * 3, p[2] * 3) for p in T])
        lo = [(p[0], top - .06, p[2]) for p in T]
        for k in range(4):
            j = (k + 1) % 4; m = ((T[k][0] + T[j][0]) / 2, (T[k][2] + T[j][2]) / 2); cc = pol(tm, (RI + RO) / 2)
            if k == 1: continue
            R.quad([lo[k], lo[j], T[j], T[k]], (m[0] - cc[0], 0, m[1] - cc[2]), vm(c, .8), 8)
        # หน้าลูกตั้ง กับแผงปิดด้านใน
        p, q = pol(t0, RI, top), pol(t0, RO, top)
        R.quad([(p[0], top - rise - (.0), p[2]), (q[0], top - rise, q[2]), (q[0], top - .05, q[2]), (p[0], top - .05, p[2])], (-math.cos(t0), 0, -math.sin(t0)), vm(WOOD, .82), 8)
        p, q = pol(t0, RI, 0), pol(t1, RI, 0)
        R.quad([(p[0], y0, p[2]), (q[0], y0, q[2]), (q[0], top - .05, q[2]), (p[0], top - .05, p[2])], (-math.sin(tm), 0, math.cos(tm)), vm(WD2, 1.15 if i % 2 else 1.3), 8, [(t0 * 4, y0), (t1 * 4, y0), (t1 * 4, top), (t0 * 4, top)])
        s = pol(tm, (RI + RO) / 2); R.solid(s[0], s[2], tm, (RO * d) / 2 + .01, (RO - RI) / 2 + .03, y0, top)
        p = pol(tm, RI + .07)
        if R.hi: R.lathe((p[0], top, p[2]), [(.026, 0), (.024, .1), (.046, .3), (.02, .55), (.024, .9)], 5, vm(WOOD, 1.2), 8, sm=50)
        elif i % 3 == 1: R.rod((p[0], top, p[2]), (p[0], top + .9, p[2]), .028, WOOD, 8, 4, False)
    R.quad([pol(b, RI, y0), pol(b, RO, y0), pol(b, RO, YF[lv + 1] - .24), pol(b, RI, YF[lv + 1] - .24)], (math.cos(b), 0, math.sin(b)), vm(WD2, 1.1), 8)
    rail = [pol(a + (i + .5) * d, RI + .07, y0 + (i + 1) * rise + .9) for i in range(NS)]
    R.sweep(rail + [pol(b + .02, RI + .0, YF[lv + 1] + .9)], .1, .085, vm(WOOD, 1.4), 8, (0, 1, 0))
    p = pol(a + .02, RI + .07)
    R.sweep([(p[0], y0 - .02, p[2]), (p[0], y0 + rise + .95, p[2])], .13, .13, WD2, 8, (0, 0, 1)); R.blob(I, (p[0], y0 + rise + 1.02, p[2]), (.085, .085, .085), GOLD, 13, 12, 8, 1)
    for i in range(1, NS, 2):
        t = a + (i + 1) * d; s = pol(t, RI + .04)
        R.solid(s[0], s[2], t, (RI * d) + .02, .05, y0 + (i + 1) * rise, y0 + (i + 1) * rise + .9, True)

def shell(R):
    hi = R.hi; dh = R.door_hole(0)
    arch = lambda y, w=.85, h=1.45: dict(x=0, y=y, w=w, h=h, k=1)
    wins = {2: [arch(5.0)], 3: [arch(1.5), arch(8.5)], 6: [arch(5.0)], 8: [dict(x=0, y=8.9, r=.9), arch(1.9, .8, 1.3)], 10: [arch(1.6), arch(8.5)], 12: [dict(x=0, y=5.6, r=.55)], 13: [arch(2.0, .75, 1.3), arch(8.7, .75, 1.2)], 14: [dict(x=0, y=5.7, r=.5)]}
    for k in range(N16):
        F = side(k); holes = [dict(h) for h in wins.get(k, [])] + ([dh] if k == 0 else [])
        xs = [-HS * .33, HS * .33] if hi else []
        ys = [.55, 1.2, 2.0, 2.8, 3.36, 4.2, 5.0, 6.0, 6.96, 7.9, 8.8, 9.6] if hi else [1.6, 3.36, 6.96]
        wall(R, F, -HS - .02, HS + .02, 0, WTOP + .04, holes, 2, STONE if k % 2 else vm(STONE, 1.05), .5 if k == 0 else .28, xs=xs, ys=ys, uo=k * 2.0)
        for h in holes:
            if k == 0 and h.get('y') == 0: continue
            big = h.get('r', 0) > .7
            R.window(F, h, .28, GOLD if big else WD2, curtain=(.34, .18, .48) if (k in (3, 10) and h['y'] > 8) else None)
        t = (k + .5) * TAU / N16; rc = AP / math.cos(math.pi / N16) - .09; p = pol(t, rc)
        R.sweep([(p[0], 0, p[2]), (p[0], WTOP * .5, p[2]), (p[0], WTOP + .02, p[2])], .2, .18, STONE2, 20, (math.cos(t), 0, math.sin(t)), False)
        R.sweep([F(-HS, WTOP - .08, .08), F(HS, WTOP - .08, .08)], .2, .16, WD2, 8, (0, 1, 0), False)
        for a, b in cut(-HS, HS, [(-.75, .75)] if k == 0 else []): R.b(F, a, b, -.02, .16, -.02, .05, STONE2, 20, .015, ('z-', 'y-'))
        # กรวยหลังคา
        a_, b_ = F(-HS - .02, WTOP, -.02), F(HS + .02, WTOP, -.02); apex = (0, APEX, 0); n = 3 if hi else 2
        nn = (-math.sin(k * TAU / N16), -1.4, math.cos(k * TAU / N16))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            P = lambda q, s: tuple(mix(q[e], apex[e], s) for e in range(3))
            pts = [P(a_, t0), P(b_, t0)] + ([P(b_, t1), P(a_, t1)] if t1 < 1 else [apex])
            R.quad(pts, nn, vm((.16, .17, .36), .9 + .2 * ((i + k) % 2)), 11, [(v[0], v[2]) for v in pts])
        if k % 2 == 0:
            R.sweep([(p[0] * .99, WTOP - .1, p[2] * .99), (p[0] * .5, mix(WTOP, APEX, .5) - .1, p[2] * .5), (p[0] * .05, APEX - .14, p[2] * .05)], .15, .14, WD2, 8, (math.cos(t), 0, math.sin(t)), False)
        if k:
            c = F(0, 0, -.15); R.solid(c[0], c[2], k * TAU / N16, HS + .08, .15, -.1, WTOP)
    for sg in (-1, 1): R.solid(sg * (HS + .57) / 2, -AP - .3, 0, (HS - .57) / 2 + .1, .3, -.1, WTOP)
    R.solid(0, -AP - .65, 0, .65, .15, -.1, WTOP)
    R.turn(0, APEX - .34, 0, [(1e-4, -.02), (.16, .04), (.28, .18), (.32, .32)], WD2, 8, 16)
    # ดาวบนเพดาน
    Rn = random.Random(4)
    for i in range(90 if hi else 14):
        t, s = Rn.uniform(0, TAU), Rn.uniform(.1, .85); r = (AP - .012) / math.cos((t + math.pi / N16) % (TAU / N16) - math.pi / N16) * (1 - s); y = mix(WTOP, APEX, s) - .012; q = Rn.uniform(.025, .05)
        p = pol(t, r, y); u = (math.cos(t), 0, math.sin(t)); v = vn(pol(t, -(AP), APEX - WTOP))
        R.quad([tuple(p[e] + u[e] * q for e in range(3)), tuple(p[e] + v[e] * q for e in range(3)), tuple(p[e] - u[e] * q for e in range(3)), tuple(p[e] - v[e] * q for e in range(3))], (-p[0], -3, -p[2]), (1.0, .92, .62) if i % 4 else (.65, .82, 1.0), 31)
    # ประตู: บานเปิดเข้าห้อง
    F = side(0); R.exit_door(F, dh, (.40, .22, .12), leaf=False)
    H0 = (-.66, .05); H1 = (-.84, 1.12)      # (a, o) บานเปิดกางเข้าห้อง
    d = (H1[0] - H0[0], H1[1] - H0[1]); l = math.hypot(*d); u = (d[0] / l, d[1] / l); nn_ = (-u[1], u[0])
    G = lambda s, y, q: F(H0[0] + u[0] * s + nn_[0] * q, y, H0[1] + u[1] * s + nn_[1] * q)
    for i in range(5):
        s0, s1 = i * l / 5, (i + 1) * l / 5; top = 2.16 - .42 * ((s0 + s1) / 2 / l - .5) ** 2 * 2
        R.b(G, s0 + .003, s1 - .003, .02, top, -.035, .035, vm((.40, .22, .12), .88 + .1 * (i % 3)), 8, .01)
    for y in (.45, 1.55):
        for q in (-.045, .045): R.b(G, 0, l * .82, y, y + .09, q - .012, q + .012, IRON2, 13, .006)
    for q in (-.07, .07): R.blob(G, (l * .84, 1.05, q), (.045, .045, .03), GOLD, 13, 10, 6, 1)
    c = F((H0[0] + H1[0]) / 2, 0, (H0[1] + H1[1]) / 2); R.solid(c[0], c[2], math.atan2(F(*((H1[0], 0, H1[1])))[2] - F(H0[0], 0, H0[1])[2], F(H1[0], 0, H1[1])[0] - F(H0[0], 0, H0[1])[0]), l / 2, .05, 0, 2.15)
    R.door_pt = [0, -AP, 0.0]; R.spawn = [0, round(-AP + 1.15, 3)]

def banner(R, k, col, em, y1=3.05):
    F = side(k); n = vs(F(0, 0, 1), F(0, 0, 0)); w, L = .39, 1.75
    R.rod(F(-w - .1, y1, .09), F(w + .1, y1, .09), .024, GOLD, 13)
    for s in (-1, 1): R.blob(F, (s * (w + .12), y1, .09), (.04, .04, .04), GOLD, 13, 8, 5, 1); R.rod(F(s * (w + .02), y1, -.01), F(s * (w + .02), y1, .09), .012, IRON2, 13)
    nv = 6 if R.hi else 3
    def Q(u, v): return F(u * w, y1 - v * L - (.22 * (1 - abs(u)) if v >= 1 else 0), .085 + .025 * math.sin(v * 5 + u * 3) * v)
    for j in range(nv):
        for u0, u1 in ((-1, -.78), (-.78, 0), (0, .78), (.78, 1)):
            edge = abs(u0 + u1) > 1.5
            R.quad([Q(u0, j / nv), Q(u1, j / nv), Q(u1, (j + 1) / nv), Q(u0, (j + 1) / nv)], n, GOLD if edge else col, 30, [(u0 * w, j / nv * L), (u1 * w, j / nv * L), (u1 * w, (j + 1) / nv * L), (u0 * w, (j + 1) / nv * L)])
    cy = y1 - .72
    P = lambda a, b: F(a, cy + b, .125)
    def star(n_, r0, r1, rot=0, c=GOLD, o=0):
        for i in range(n_ * 2):
            a, b = i / (n_ * 2) * TAU + rot, (i + 1) / (n_ * 2) * TAU + rot; q0, q1 = (r0, r1) if i % 2 == 0 else (r1, r0)
            R.quad([F(0, cy, .132 + o), P(math.sin(a) * q0, math.cos(a) * q0), P(math.sin(b) * q1, math.cos(b) * q1)], n, c, 13)
    if em == 0: star(8, .26, .11)
    elif em == 1: star(3, .27, .14)
    elif em == 2: star(4, .28, .09, math.pi / 4)
    elif em == 3: star(12, .24, .22); star(12, .13, .12, 0, col, .004)
    elif em == 4: star(5, .27, .11)
    elif em == 5: star(6, .26, .15)
    else: star(2, .3, .1); star(12, .09, .09, 0, (.55, .9, 1.0), .005)

def brazier(R, x, z, y=0, col=(1.0, .7, .35)):
    R.turn(x, y, z, [(.24, 0), (.2, .06), (.07, .14), (.05, .78), (.1, .86), (.26, .98), (.28, 1.06), (.24, 1.06), (.2, 1.0)], (.34, .30, .36), 13, 14)
    R.disc(x, y + 1.0, z, .22, (1.0, .45, .12), 31, 12)
    R.flame(x, y + 1.02, z, .36); R.cyl(x, z, .27, y, y + 1.1)

def altar(R, x, z):
    R.turn(x, 0, z, [(1.05, 0), (1.05, .12), (.92, .14), (.9, .2)], STONE2, 20, 8, 20); R.disc(x, .2, z, .9, vm(STONE, 1.1), 20, 8)
    R.turn(x, .2, z, [(.42, 0), (.3, .1), (.24, .55), (.34, .7), (.52, .82), (.55, .92), (.46, .92), (.4, .84)], (.64, .58, .70), 20, 16)
    R.turn(x, .2, z, [(.555, .86), (.585, .9), (.555, .94)], GOLD, 13, 20); R.turn(x, .2, z, [(.25, .3), (.275, .34), (.25, .38)], GOLD, 13, 16)
    R.disc(x, 1.06, z, .42, (.45, .85, 1.0), 31, 20)
    R.cyl(x, z, .58, 0, 1.2); R.solid(x, z, 0, .72, .72, 0, .2); R.solid(x, z, TAU / 8, .72, .72, 0, .2)
    R.glow(x, 1.5, z, (.6, .9, 1.4), 1.8, 1.0); R.fx += [['rune', x, .22, z, 1.0], ['sparkle', x, 1.6, z, .7]]
    for i, col in enumerate(((1.0, .42, .18), (.30, .65, 1.0), (.45, .92, .40), (.92, .90, 1.0))):
        a = i * TAU / 4 + .4; R.turn(x + math.cos(a) * .78, .2, z + math.sin(a) * .78, [(.09, 0), (.07, .04), (.05, .34), (.1, .42), (.07, .42)], STONE2, 20, 8)
        R.crystal(x + math.cos(a) * .78, .62, z + math.sin(a) * .78, .045, .17, col)
    def orbit(Q):
        for i, col in enumerate(((1.0, .42, .18), (.30, .65, 1.0), (.45, .92, .40), (.92, .90, 1.0))):
            a = i * TAU / 4; px, pz = x + math.cos(a) * .62, z + math.sin(a) * .62
            Q.crystal(px, 1.55, pz, .1, .34, col); Q.crystal(px, 1.89, pz, .1, -.18, col) if False else None
            Q.crystal(px, 1.55, pz, .1, -.18, col)
            for k in range(3 if Q.hi else 0): Q.blob(I, (x + math.cos(a + .25 + .2 * k) * .62, 1.6 - .02 * k, z + math.sin(a + .25 + .2 * k) * .62), (.028 - .006 * k,) * 3, col, 31, 6, 4, 1)
    R.spin.append(dict(fn=orbit, c=[x, 1.6, z], ax=[0, 1, 0], w=.6, bob=.07, ph=0))
    R.spin.append(dict(fn=lambda Q: (Q.crystal(x, 2.2, z, .14, .46, (.80, .62, 1.0)), Q.crystal(x, 2.2, z, .14, -.3, (.80, .62, 1.0))), c=[x, 2.2, z], ax=[0, 1, 0], w=-.8, bob=.1, ph=2))

def bench(R, x, z, a, col):
    F = Fr(x, z, a); R.b(F, -.7, .7, .38, .46, -.22, .22, WOOD, 8, .025)
    for s in (-.58, .58): R.b(F, s - .05, s + .05, 0, .39, -.18, .18, WD2, 8, .016, ('y-',))
    R.b(F, -.64, .64, .46, .53, -.19, .19, col, 30, .032)
    R.solid(x, z, a, .72, .24, 0, .5)

def pile(R, x, y, z, n, seed):
    Rn = random.Random(seed)
    for i in range(n): R.book(x + Rn.uniform(-.03, .03), y + i * .064, z + Rn.uniform(-.03, .03), Rn.uniform(-.5, .5), .22 - .008 * i, .3 - .012 * i, BOOKC[(seed + i * 3) % 8], .064)

def scroll(R, x, y, z, a, L=.34):
    F = Fr(x, z, a); R.rod(F(-L / 2, y + .03, 0), F(L / 2, y + .03, 0), .03, (.90, .83, .62), 0, 8); R.rod(F(-.02, y + .03, 0), F(.02, y + .03, 0), .034, (.60, .16, .16), 0, 8)

def cauldron(R, x, y, z, col=(.45, 1.0, .55)):
    R.turn(x, y, z, [(.2, .1), (.36, .2), (.42, .38), (.36, .56), (.31, .62), (.36, .66), (.3, .67), (.28, .6)], (.22, .20, .26), 13, 18)
    R.disc(x, y + .6, z, .3, col, 31, 16)
    for i in range(3):
        a = i / 3 * TAU; R.rod((x + math.cos(a) * .24, y + .24, z + math.sin(a) * .24), (x + math.cos(a) * .34, y, z + math.sin(a) * .34), .035, IRON2, 13)
    for i in range(5): R.blob(I, (x + math.cos(i * 2.4) * .15, y + .61, z + math.sin(i * 2.4) * .15), (.05 - .005 * i,) * 3, vm(col, 1.15), 31, 8, 5, 1)
    R.cyl(x, z, .42, y, y + .7); R.glow(x, y + 1.0, z, vm(col, .9), 1.2, .9); R.fx += [['bubbles', x, y + .62, z, .28], ['smoke', x, y + .8, z, .2]]

def alembic(R, x, y, z):
    R.turn(x, y, z, [(.07, 0), (.11, .08), (.085, .16), (.025, .2), (.022, .3)], (.45, .80, 1.0), 29, 14)
    R.path([(x, y + .3, z), (x + .09, y + .36, z), (x + .24, y + .25, z), (x + .3, y + .12, z)], .016, (.75, .90, .95), 29, 7)
    R.turn(x + .32, y, z, [(.06, 0), (.07, .09), (.03, .13), (.035, .15)], (.90, .50, .85), 29, 12)

def skull(R, x, y, z):
    R.blob(I, (x, y + .065, z), (.07, .065, .075), IVORY, 0, 12, 8, .9)
    R.blob(I, (x, y + .025, z - .045), (.045, .028, .04), vm(IVORY, .92), 0, 8, 5, .8)
    for s in (-1, 1): R.blob(I, (x + s * .028, y + .075, z - .07), (.018, .02, .012), DARK, 0, 6, 4, 1)

def dragon(R, cx, cy, cz):      # โครงมังกรแขวน หัวไปทาง -x
    hi = R.hi; BN = IVORY
    spine = [(cx - 2.1, cy + .1, cz), (cx - 1.65, cy + .32, cz), (cx - 1.1, cy + .2, cz), (cx - .4, cy + .12, cz), (cx + .4, cy + .16, cz), (cx + 1.05, cy + .02, cz), (cx + 1.65, cy - .08, cz + .12), (cx + 2.2, cy + .05, cz + .28), (cx + 2.55, cy + .3, cz + .34)]
    R.tube(spine, lambda t: .022 + .05 * math.sin(math.pi * min(1, t * 1.25)) ** 2 * (1 - .4 * t), 7 if hi else 4, BN, 0, True)
    def along(t):
        k = t * (len(spine) - 1); i = min(int(k), len(spine) - 2); f = k - i
        return tuple(mix(spine[i][e], spine[i + 1][e], f) for e in range(3))
    for i in range(30 if hi else 8):      # ปุ่มกระดูกสันหลัง
        t = i / (30 if hi else 8) * .95 + .02; p = along(t); r = .05 * (1 - t * .5)
        R.blob(I, (p[0], p[1] + .02, p[2]), (r, r * 1.25, r * 1.2), vm(BN, .93), 0, 6, 4, 1)
    for i in range(8):      # ซี่โครง
        t = .3 + i * .045; p = along(t); w = .42 * math.sin(math.pi * (i + 1.2) / 10) + .08; h = w * 1.35
        for s in (-1, 1):
            R.tube([p, (p[0] + .02, p[1] - h * .2, p[2] + s * w * .8), (p[0] + .06, p[1] - h * .65, p[2] + s * w), (p[0] + .09, p[1] - h, p[2] + s * w * .45)], lambda u: .026 - .017 * u, 5 if hi else 3, BN, 0, True)
    hx, hy = cx - 2.32, cy + .04      # กะโหลก
    R.blob(I, (hx + .12, hy + .07, cz), (.2, .15, .16), BN, 0, 14, 9, .8)
    R.tube([(hx + .05, hy + .07, cz), (hx - .22, hy + .04, cz), (hx - .46, hy - .01, cz)], lambda u: .11 - .05 * u, 8 if hi else 5, BN, 0, True)
    R.tube([(hx + .1, hy - .05, cz), (hx - .18, hy - .15, cz), (hx - .42, hy - .15, cz)], lambda u: .045 - .02 * u, 6 if hi else 4, vm(BN, .92), 0, True)
    for s in (-1, 1):
        R.blob(I, (hx + .02, hy + .12, cz + s * .13), (.05, .045, .03), (.30, 1.0, .75), 31, 8, 5, 1)
        R.tube([(hx + .2, hy + .17, cz + s * .09), (hx + .44, hy + .32, cz + s * .16), (hx + .68, hy + .34, cz + s * .2)], lambda u: .042 * (1 - .9 * u), 6 if hi else 4, vm(BN, .84), 0, True)
        for k in range(5):
            u = hx - .1 - k * .075
            for yy, dy in ((hy - .045, -.07), (hy - .12, .055)):
                R.tube([(u, yy, cz + s * .055), (u - .005, yy + dy, cz + s * .058)], lambda q: .015 * (1 - .95 * q), 4, (.99, .96, .86), 0)
    for s in (-1, 1):      # ปีก
        sh = along(.34); el = (sh[0] + .2, sh[1] + .55, sh[2] + s * .8); wr = (sh[0] - .25, sh[1] + .42, sh[2] + s * 1.55)
        R.tube([sh, el, wr], lambda u: .05 - .02 * u, 6 if hi else 4, BN, 0, True)
        R.blob(I, el, (.055, .055, .055), BN, 0, 8, 5, 1); R.blob(I, wr, (.045, .045, .045), BN, 0, 8, 5, 1)
        tips = [(sh[0] - .85, sh[1] + .18, sh[2] + s * 2.15), (sh[0] - .05, sh[1] + .02, sh[2] + s * 2.3), (sh[0] + .65, sh[1] + .02, sh[2] + s * 1.9), (sh[0] + 1.05, sh[1] + .1, sh[2] + s * 1.15)]
        for tp in tips:
            m = tuple((wr[e] + tp[e]) / 2 + (0, .14, 0)[e] for e in range(3))
            R.tube([wr, m, tp], lambda u: .026 - .021 * u, 5 if hi else 3, BN, 0, True)
        R.tube([wr, (wr[0] - .28, wr[1] + .08, wr[2] + s * .04), (wr[0] - .38, wr[1] - .06, wr[2] + s * .05)], lambda u: .022 * (1 - .9 * u), 4, vm(BN, .84), 0, True)
        for t in (.34, .66):      # ขา
            p = along(t); k = (p[0] - .12, p[1] - .42, p[2] + s * .42); f = (p[0] - .3, p[1] - .68, p[2] + s * .34)
            R.tube([p, k, f], lambda u: .045 - .022 * u, 5 if hi else 3, BN, 0, True); R.blob(I, k, (.048, .048, .048), BN, 0, 8, 5, 1)
            for dz in ((-.07, 0, .07) if hi else (0,)):
                R.tube([f, (f[0] - .12, f[1] - .08, f[2] + dz), (f[0] - .19, f[1] - .16, f[2] + dz * 1.4)], lambda u: .018 * (1 - .9 * u), 4, vm(BN, .86), 0, True)
    for t in (.1, .42, .78):      # โซ่แขวน
        p = along(t); top = mix(WTOP, APEX, max(0, 1 - math.hypot(p[0], p[2]) / AP))
        R.tube([(p[0], p[1] + .02, p[2]), (p[0], top + .1, p[2])], .009, 4, IRON2, 13)

def build(R):
    R.amb = [.56, .50, .62]; R.snd = 'wind'; hi = R.hi
    shell(R)
    floor(R, 0, ((.56, .50, .58), (.66, .58, .60), (.48, .44, .55)), 20)
    floor(R, 1, ((.52, .32, .18), (.58, .36, .20)), 8, (.34, .20, .12))
    floor(R, 2, ((.40, .24, .20), (.46, .28, .22)), 8, (.30, .18, .12))
    stair(R, 0); stair(R, 1)
    R.ceil = [[-AP, AP, -AP, AP, YF[1] - .42], [-AP, AP, -AP, AP, YF[2] - .42], [-2.0, 2.0, -2.0, 2.0, 9.6], [-AP, AP, -AP, AP, WTOP]]
    # ================= ชั้นล่าง: โถงธาตุ =================
    altar(R, 0, 1.5)
    R.ring_rug(0, -1.7, 1.15, [GOLD, (.34, .16, .46), (.20, .24, .56), GOLD, (.34, .16, .46), (.55, .18, .28)], .022, 40, petals=1)
    for k, col, em in ((1, (.66, .12, .14), 0), (2, (.90, .46, .12), 1), (15, (.52, .18, .56), 5), (14, (.14, .42, .72), 2), (11, (.16, .50, .28), 3), (9, (.20, .20, .50), 4), (7, (.86, .82, .90), 6)):
        banner(R, k, col if em != 6 else (.30, .48, .60), em)
    brazier(R, -2.3, 3.4); brazier(R, 2.3, 3.4)
    R.light(0, 2.0, 1.5, (.60, .85, 1.35), 2.4, 0, .9)
    R.chandelier(0, 2.65, -1.2, YF[1] - .2, .6, 9); R.light(0, 2.6, -1.2, (1.2, .84, .50), 3.0, 0, .9)
    R.glow(-2.3, 1.5, 3.4, (1.2, .7, .35), 1.4, 1.0); R.glow(2.3, 1.5, 3.4, (1.2, .7, .35), 1.4, 1.0)
    for t in (-1.55, -2.55):
        p = pol(t, AP - .45); bench(R, p[0], p[2], t, (.44, .16, .52))
    p = pol(2.75, AP - .55); R.chest(p[0], p[2], 2.75 + math.pi, .9, (.34, .20, .40), GOLD)
    p = pol(.55, AP - .5); R.barrelr(p[0], p[2], .95); R.plant(p[0], .64, p[2], .11, 30, .3, h=.4, flower=(.80, .55, 1.0))
    p = pol(-.55, AP - .5); R.barrelr(p[0], p[2], .95); R.plant(p[0], .64, p[2], .11, 30, .3, h=.4, flower=(1.0, .80, .45))
    for t in (.32, -.32):
        p = pol(t, AP - .28); R.turn(p[0], 0, p[2], [(.14, 0), (.1, .08), (.07, .9), (.13, 1.0), (.15, 1.05)], STONE2, 20, 8); R.candle(p[0], 1.05, p[2], .22); R.cyl(p[0], p[2], .15, 0, 1.1)
    # ================= ชั้นสอง: ห้องทดลอง =================
    y = YF[1]
    def lift(fn, dy):
        old = R.warp; n, nf = len(R.P.S), len(R.fire)
        R.warp = lambda p: (p[0], p[1] + dy, p[2]); fn(); R.warp = old
        for s in R.P.S[n:]:
            if s['t'] == 'c': s['v'][3] += dy; s['v'][4] += dy
            else: s['z0'] = [s['z0'][0] + dy, s['z0'][1] + dy]; s['z1'] = [s['z1'][0] + dy, s['z1'][1] + dy]
        for f in R.fire[nf:]: f[1] += dy
    def workshop():
        R.table(.0, 1.7, 2.3, .95, .82, 0, WOOD, (.20, .30, .50))
        alembic(R, -.8, .845, 1.75); R.openbook(.05, .85, 1.55, 0, 1.3); skull(R, .72, .845, 1.95)
        for i, c in enumerate(((1.0, .35, .35), (.4, .9, .5), (.55, .5, 1.0))): R.bottle(.45 + i * .18, .845, 1.55 + .09 * (i % 2), .05, .24, c, i == 1)
        R.candle(-.98, .845, 1.4, .2); R.candle(-.86, .845, 1.33, .13)
        scroll(R, .9, .845, 1.55, .5); scroll(R, -.45, .845, 2.02, -.2)
        R.stool(-.7, .85, .5, WOOD, (.55, .2, .5)); R.stool(.75, .85, .5, WOOD, (.2, .3, .6))
        cauldron(R, -2.45, 0, -1.4)
        for t in (2.95, 3.4):
            p = pol(t, AP - .24); R.bookcase(p[0], p[2], t + math.pi, 1.45, 2.3, .34, (.30, .16, .12), 5)
        for t in (-.62, .62):
            p = pol(t, AP - .24); R.cabinet(p[0], p[2], t + math.pi, 1.3, 2.1, .34, (.34, .18, .12), ('jar', 'bottle', 'jar', 'crock'))
        F = side(4)
        for yy in (1.35, 1.95):
            R.shelf(inw(F), -.85, .85, yy, .24, WOOD); R.wares(lambda u, v, w: F(u, v, -w), -.8, .8, yy, 'mix', -.12)
        p = pol(-1.65, AP - .6); R.round_table(p[0], p[2], .42, .7, WOOD, (.44, .16, .52))
        R.blob(I, (p[0], .98, p[2]), (.16, .16, .16), (.55, .72, 1.0), 31, 18, 12, 1); R.turn(p[0], .72, p[2], [(.14, 0), (.07, .04), (.1, .11)], GOLD, 13, 14)
        R.glow(p[0], 1.3, p[2], (.6, .75, 1.3), 1.0, .9)
        p = pol(2.6, AP - .5); R.barrelr(p[0], p[2], .9)
        for i in range(4): R.rod((p[0] + math.cos(i * 1.6) * .09, .5, p[2] + math.sin(i * 1.6) * .09), (p[0] + math.cos(i * 1.6) * .2, 1.5 + .1 * i, p[2] + math.sin(i * 1.6) * .2), .025, WD2 if i % 2 else HONEY, 8, 7); R.blob(I, (p[0] + math.cos(i * 1.6) * .2, 1.55 + .1 * i, p[2] + math.sin(i * 1.6) * .2), (.05, .06, .05), BOOKC[i * 2 % 8], 29, 8, 6, 1)
        pile(R, 1.6, 0, 2.4, 6, 2); pile(R, -1.7, 0, 2.3, 4, 5); R.cyl(1.6, 2.4, .17, 0, .39); R.cyl(-1.7, 2.3, .17, 0, .26)
        R.ring_rug(0, -.9, 1.3, [(.20, .24, .56), GOLD, (.55, .18, .28), (.20, .24, .56), GOLD], .022, 40, petals=2)
        R.cat(1.9, 0, -2.4, -.8, (.18, .16, .22))
    lift(workshop, y)
    for i, (cx, cz, r, h, col) in enumerate(((-1.5, -.2, .11, .42, (.55, .80, 1.0)), (1.7, .3, .09, .36, (.95, .55, 1.0)), (.2, -1.7, .08, .3, (.55, 1.0, .75)), (-.3, .9, .07, .26, (1.0, .80, .45)), (2.3, -1.3, .1, .38, (.55, .80, 1.0)), (-2.4, 1.3, .08, .3, (.95, .55, 1.0)))):
        R.spin.append(dict(fn=lambda Q, cx=cx, cz=cz, r=r, h=h, col=col, y=y: (Q.crystal(cx, y + 2.25, cz, r, h, col), Q.crystal(cx, y + 2.25, cz, r, -h * .6, col)), c=[cx, y + 2.25, cz], ax=[0, 1, 0], w=.5 if i % 2 else -.4, bob=.11, ph=i * 1.1))
        R.glow(cx, y + 2.2, cz, vm(col, .7), .9, .8)
    for i, (bx, by, bz, k) in enumerate(((-.9, 1.75, 1.2, 1.3), (1.0, 2.05, -.4, 1.5), (-2.0, 1.9, -.9, 1.2))):
        R.spin.append(dict(fn=lambda Q, bx=bx, by=by, bz=bz, k=k, i=i, y=y: Q.openbook(bx, y + by, bz, .7 + 2 * i, k, [(.45, .12, .12), (.14, .26, .44), (.18, .36, .20)][i]), c=[bx, y + by, bz], ax=[0, 1, 0], w=[.3, -.35, .25][i], bob=.09, ph=i * 2.0))
        R.fx.append(['sparkle', bx, y + by, bz, .3])
    R.lantern_hang(0, y + 2.45, .4, YF[2] - .2, FLAME); R.light(0, y + 2.4, .4, (1.2, .86, .52), 3.0, 0, .95)
    R.light(-2.45, y + 1.3, -1.4, (.55, 1.15, .65), 1.7, 0, .7)
    R.glow(2.6, y + 2.2, 1.6, (1.0, .72, .45), 1.8, 1.0); R.lantern_hang(2.6, y + 2.35, 1.6, YF[2] - .2, FLAME)
    R.fx.append(['dust', 0, y + 1.6, 0, 3.0])
    # ================= ชั้นสาม: ห้องนอนดูดาว =================
    y = YF[2]
    def bedroom():
        R.bed(2.55, 1.9, math.pi / 2, 1.3, 2.05, (.36, .20, .12), ((.24, .20, .56), (.92, .86, .70), (.56, .20, .46), (.20, .34, .62)))
        R.round_table(3.15, .65, .3, .58, WOOD, (.34, .18, .48)); R.candle(3.15, .58, .65, .22); R.book(3.02, .58, .55, .3, .16, .22)
        p = pol(2.45, AP - .5); R.chest(p[0], p[2], 2.45 + math.pi, .95, (.24, .20, .46), GOLD)
        # กล้องดูดาวตัวใหญ่ชี้ช่องกลม
        tx, tz = -.2, 3.5
        for i in range(3):
            a = i / 3 * TAU + .5; R.rod((tx + math.cos(a) * .5, 0, tz + math.sin(a) * .5), (tx, 1.3, tz), .035, WD2)
        R.tube([(tx - .25, 1.08, tz - .75), (tx - .1, 1.34, tz), (tx, 1.52, tz + .4)], .1, 14 if hi else 8, GOLD, 13, True)
        R.tube([(tx, 1.51, tz + .36), (tx + .12, 1.73, tz + .92)], .14, 14 if hi else 8, (.20, .18, .42), 13, True)
        R.tube([(tx + .11, 1.71, tz + .88), (tx + .135, 1.755, tz + .97)], .155, 14 if hi else 8, GOLD, 13, True)
        R.blob(I, (tx, 1.31, tz), (.09, .09, .09), GOLD, 13, 12, 8, 1); R.cyl(tx, tz, .5, 0, 1.6)
        R.stool(-.9, 2.8, .48, WOOD, (.56, .2, .46))
        x_, z_ = -2.6, 2.1; R.table(x_, z_, 1.5, .8, .8, -math.pi / 4 - .1 if False else .9, WOOD, (.20, .34, .46))
        F = Fr(x_, z_, .9); p = F(-.3, 0, 0); R.openbook(p[0], .83, p[2], .9, 1.1, (.18, .2, .46))
        p = F(.35, 0, .05); R.blob(I, (p[0], .98, p[2]), (.14, .14, .14), (.20, .40, .70), 29, 16, 10, 1); R.turn(p[0], .822, p[2], [(.1, 0), (.03, .02), (.025, .06)], GOLD, 13, 12)
        R.sweep([(p[0] + math.cos(i / 20 * TAU) * .165, .98 + math.sin(i / 20 * TAU) * .165, p[2]) for i in range(21)], .014, .012, GOLD, 13, (0, 0, 1), False, 0)
        p = F(.62, 0, -.22); R.candle(p[0], .822, p[2], .18)
        p = F(0, 0, -.72); R.chair(p[0], p[2], .9 + math.pi, WOOD, (.56, .2, .46))
        for t in (-.75, .75):
            p = pol(t, AP - .24); R.bookcase(p[0], p[2], t + math.pi, 1.35, 1.8, .34, (.30, .16, .12), 4)
        p = pol(-2.9 + TAU, AP - .65); R.armchair(p[0], p[2], 3.38 + math.pi, (.44, .18, .50))
        R.ring_rug(.2, .3, 1.55, [(.56, .20, .46), GOLD, (.20, .22, .52), (.90, .84, .70), (.20, .22, .52), GOLD, (.56, .20, .46)], .022, 44, petals=2)
        for cx, cz, c, s in ((-1.6, -2.0, (.90, .70, .30), .3), (-1.05, -2.45, (.56, .2, .46), .27), (-2.25, -1.65, (.20, .34, .62), .26)):
            R.cushion(cx, 0, cz, c, s, cx, .11)
        R.cat(-1.6, .21, -2.0, 1.3, (.92, .90, .86))
        pile(R, 1.5, 0, 3.6, 6, 4); pile(R, 1.9, 0, 3.4, 4, 7); R.cyl(1.5, 3.6, .17, 0, .39); R.cyl(1.9, 3.4, .17, 0, .26)
        p = pol(.3, AP - .45); R.barrelr(p[0], p[2], .8); R.plant(p[0], .54, p[2], .1, 26, .28, h=.3, flower=(.62, .80, 1.0))
    lift(bedroom, y)
    dragon(R, .1, 10.15, -.2)
    R.lantern_hang(2.4, y + 2.3, -1.6, roofy(2.4, -1.6), (.75, .72, 1.0)); R.light(2.4, y + 2.2, -1.6, (.85, .72, 1.25), 2.4, 0, .9)
    R.lantern_hang(-1.6, y + 2.35, 1.0, roofy(-1.6, 1.0), FLAME); R.light(-1.6, y + 2.3, 1.0, (1.2, .84, .52), 2.8, 0, .95)
    R.glow(0, 9.6, 3.8, (.55, .72, 1.3), 2.0, 1.0); R.glow(.1, 9.4, -.2, (.9, .8, .7), 1.8, .8); R.glow(1.2, y + 1.6, -1.0, (.95, .72, .55), 1.8, .8)
    R.fx += [['dust', 0, y + 1.8, 0, 3.0], ['sparkle', .1, 9.9, -.2, 1.6], ['sparkle', 0, 9.3, 4.4, .8]]
