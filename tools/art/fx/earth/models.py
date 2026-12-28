# ของแข็งประจำธาตุดิน: หินแกรนิตดำมีชั้นสีอุ่น สลักคม + ทองวัดเก่า + แสงอำพัน · ลายตระกูล = ก้นหอยเหลี่ยม + ภูเขาขั้นบันได
from rock import *

def icoV(sub, r=1.):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=r); V = np.array([v.co[:] for v in b.verts]); F = np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); return V, outward(V, F)
def pebble(c, s, seed, R=None, **kw):      # ก้อนกรวดเหลี่ยม
    rng = np.random.default_rng(seed); V, _ = icoV(1); V = V * (1 + .45 * (rng.random(len(V)) - .5))[:, None] * s
    V = V if R is None else V @ np.asarray(R).T
    kw.setdefault('lo', .22); return chunk(V + c, min(s) * .10, seed, **kw)

# ================= 1 ลูกหินรูน =================
def runeball():      # เปลือก 8 แผ่น + เข็มขัดร่องฝังทองต่อเนื่องรอบเส้นศูนย์สูตร
    from scipy.spatial import HalfspaceIntersection
    md = Model('runeball', (6000, 1500), boost=2.3)
    Q = rot(x=34, y=22, z=12); rng = np.random.default_rng(4); DIR, _ = icoV(2); jit = 1 + .035 * (rng.random(len(DIR)) - .5) * 2
    rad = [.300, .279, .281, .302, .280, .298, .301, .278]; BW, RB = .040, .272
    dec = Decals(); pieces = []
    for k, sg in enumerate([(x, y, z) for x in (1, -1) for y in (1, -1) for z in (1, -1)]):
        sg = A(*sg); dc = nrm(Q @ sg)
        def solid(R, gap, inner, extra):
            hs = ([np.r_[d, -h * R] for d, h in zip(DIR, jit)] if R > RB else [np.r_[d, -R] for d in icoV(3)[0]]) + [np.r_[-Q[:, i] * sg[i], gap] for i in range(3)] + [np.r_[-dc, inner]] + extra
            hs = np.array(hs)
            # จุดภายใน (หาด้วย LP: ลูกบอลใหญ่สุดในรูปทรง)
            from scipy.optimize import linprog
            r = linprog([0, 0, 0, -1], A_ub=np.c_[hs[:, :3], np.linalg.norm(hs[:, :3], axis=1)], b_ub=-hs[:, 3], bounds=[(-1, 1)] * 3 + [(0, 1)])
            return None if r.status or r.x[3] < .004 else HalfspaceIntersection(hs, r.x[:3]).intersections
        p = md.piece(f's{k+1}')
        def glowin(o, top, second, sg=sg, dc=dc):      # ผนังร่อง + หน้าใน เรืองอำพัน
            N = o.D['N']; P = o.D['P']; m = ss(.9, .97, N @ -dc)
            for i in range(3): m = np.maximum(m, ss(.93, .99, N @ -(Q[:, i] * sg[i])))
            rr = np.linalg.norm(P, axis=1); hot = ss(.285, .19, rr); e, _ = cells(P, 15, 3)
            o.put(m, c=heat(.22 + .45 * hot + .2 * ss(.2, .03, e)), g=np.clip(.35 + .6 * hot, 0, 1), r=.6, m=0)
        parts = []
        for R, gap, inner, extra, seed, lo in ((rad[k], .0095, .128, [np.r_[0, 0, -1, BW]], 10, .45), (rad[k] - .001, .0095, .1283, [np.r_[0, 0, 1, BW]], 30, .45), (RB, .0103, .1291, [np.r_[0, 0, 1, -BW - .005], np.r_[0, 0, -1, -BW - .005]], 50, .3)):
            pts = solid(R, gap, inner, extra)
            if pts is None: continue
            q = chunk(pts, .0065, seed + k, lo=lo, period=.16, inner=glowin, strata=(.25, .15, 1), dis=6); p.add(q); parts.append((q, pts))
        p.origin = np.concatenate([x for _, x in parts]).mean(0); pieces.append((p, [q for q, _ in parts], dc, sg))
        # ทองฝังในร่อง: ส่วนโค้งเดียวต่อแผ่น
        ang = np.linspace(0, TAU, 721)[:-1]; d = np.stack([np.cos(ang), np.sin(ang), 0 * ang], 1); inside = ((d * RB) @ Q * sg > .0105).all(1)
        i0 = np.nonzero(inside & ~np.roll(inside, 1))[0]
        if not len(i0): continue
        n = 1
        while inside[(i0[0] + n) % 720]: n += 1
        m = max(int(n / 720 * 36), 2); aa = ang[i0[0]] + np.linspace(0, (n - 1) / 720 * TAU, m + 1); D = np.stack([np.cos(aa), np.sin(aa), 0 * aa], 1)
        p.add(bar(D * (RB + .0065), D, .027, .0065, lo=.55))
    for a in range(20):      # ขีดสลักบนแถบทอง: จุดกับขีด
        t = TAU * (a + .5) / 20; n = A(math.cos(t), math.sin(t), 0)
        dec.add('dark', n * (RB + .01), n, Z, [np.array([(-.022, 0), (-.008, 0)]), np.array([(.008, .011), (.019, 0), (.008, -.011), (-.001, 0), (.008, .011)])], .0032, depth=.05)
    runed = []
    for p, q, dc, sg in pieces:
        if sg.prod() < 0: continue
        sgn = 1 if dc[2] >= 0 else -1; n = nrm(dc + Z * sgn * max(0, .66 - abs(dc[2]))); runed.append(n)
        up = Z if abs(n[2]) < .8 else Y; lines = rune(len(runed) - 1 if len(runed) < 4 else 4, .062); idx = (0, 1, 2, 3)[len(runed) - 1]; lines = rune(idx, .062)
        dec.add('rune', n * .292, n, up, lines, .0105, depth=.08)
        S = Surface(q[:2])
        for l in lines: p.add(drape(S, (0, 0, 0), n, up, l, .0095, .0045, step=.03, lift=.0008, minr=.24))
    made = 0
    while made < 7:      # รอยร้าวอำพัน (ห่างอักขระและแถบ)
        n = nrm(A(*(rng.random(3) - .5)))
        if abs(n[2]) < .3 or max(n @ r for r in runed) > .78: continue
        dec.add('crack', n * .29, n, Z if abs(n[2]) < .8 else Y, jag((-.065, -.02), (.06, .035), 40 + made, 6, .15, 1), .0030, depth=.07); made += 1
    apply_decals(md, dec, ('stone', 'wgold'))
    c = md.piece('core'); V, F = icoV(2, .182); K = 1 + .08 * (ns(V, 14, 3) - .5) * 2; V = V * K[:, None]
    q = Part(V, F, 'amber', sharp=25, boost=.6); q.lo = (V, F[:80]); c.add(q)
    return md

# ================= 2 กงล้อหินโม่ =================
def runewheel():
    md = Model('runewheel', (6000, 1500), boost=1.55); m = md.piece(); dec = Decals()
    def pol(r, a, z): return A(r * math.cos(a), r * math.sin(a), z)
    for i in range(10):
        a0 = TAU * i / 10 + .018; a1 = TAU * (i + 1) / 10 - .018; am = (a0 + a1) / 2; hz = .080 if i % 2 == 0 else .072
        pts = []
        for z, k in ((-hz, 0), (hz, 0), (-hz * .72, 1), (hz * .72, 1)):
            if k == 0:
                for a in (a0, am, a1): pts += [pol(.345, a, z), pol(.425, a, z)]
            else:
                for a in (a0, am, a1): pts.append(pol(.450, a, z))
        m.add(chunk(pts, .010, 60 + i, lo=.45, period=.16, strata=(.3, .2, 1), boost=1.6))
        tooth = [pol(r, a, s * z) for r, a, z in ((.405, a0 + .02, .062), (.405, a1 - .05, .062), (.452, a0 + .06, .056), (.425, a1, .056), (.535, a1 - .02, .020)) for s in (-1, 1)]
        m.add(chunk(tooth, .006, 80 + i, lo=.3, period=.16, fresh=(), tone=1.3))
        for s in (1, -1):
            dec.add('rune', pol(.397, am, s * hz), (0, 0, s), pol(1, am, 0), rune(i % 5, .027), .0046, depth=.035)
    # ร่องลาวา
    prof = [(.285, -.048), (.358, -.048), (.358, .034), (.338, .048), (.305, .048), (.285, .034), (.285, -.048)]
    lava = revolve(prof[:-1] + [prof[0]], 30, 'amber', lo=15, sharp=30); lava.lo = (lava.V, lava.F[:100]); m.add(lava)
    # ขอบในหิน
    prof = [(.232, -.055), (.248, -.074), (.296, -.074), (.308, -.056), (.308, .056), (.296, .074), (.248, .074), (.232, .055), (.232, -.055)]
    rim = revolve(prof, 20, 'stone', lo=10, sharp=40); rim.lo = (rim.V, rim.F[:110])
    pl = np.array([np.r_[0, 0, 1, .074], np.r_[0, 0, -1, .074]] + [np.r_[math.cos(a), math.sin(a), 0, .308] for a in np.arange(20) / 20 * TAU])
    rim.deco = facets(pl, 7, .008, period=.16, tone=1.1); m.add(rim)
    for i in range(20):
        a = TAU * (i + .5) / 20
        for s in (1, -1): dec.add('carve', pol(.270, a, s * .074), (0, 0, s), pol(1, a, 0), spiral(.022, 1, i % 2 == 0), .0036, depth=.03)
    for i in range(5):      # ซี่ล้อ 5
        a = TAU * i / 5 + math.pi / 2; u, v = pol(1, a, 0), pol(1, a + math.pi / 2, 0)
        pts = [u * r + v * (s * w) + Z * z * t for r, w, z in ((.07, .045, .068), (.16, .036, .052), (.252, .066, .064)) for s in (1, -1) for t in (1, -1)]
        pts += [u * r + Z * z * t for r, z in ((.09, .085), (.245, .082)) for t in (1, -1)]
        m.add(chunk(pts, .009, 90 + i, lo=.6, period=.16, tone=1.12))
        S = Surface([m.parts[-1]])
        for s in (1, -1):
            dec.add('gold', u * .162 + Z * s * .07, (0, 0, s), u, spiral(.022, 1, i % 2 == 0), .0036, depth=.03)
            for l in spiral(.022, 1, i % 2 == 0): m.add(drape(S, u * .162, (0, 0, s), u, l, .0042, .004, step=.05, lift=.001))
    # ดุมทอง + อัญมณี
    for s in (1, -1):
        fr = (np.diag([1., s, s]), A(0, 0, 0))
        m.add(revolve([(0, .02), (.122, .02), (.125, .082), (.106, .100), (.092, .090), (.072, .092), (.062, .112), (.048, .108), (0, .108)], 20, 'wgold', fr, lo=10, sharp=32))
        m.parts[-1].deco = (lambda o: o.put(ss(.006, .003, np.abs(np.hypot(o.D['P'][:, 0], o.D['P'][:, 1]) - .082)), c=A(.2, .1, .03), h=-.004))
        m.add(gem((0, 0, s * .118), (0, 0, s), .050, .038, cls='jewel', n=8, boost=2.))
        for i in range(5):
            a = TAU * (i + .5) / 5 + math.pi / 2; m.add(pyramid(pol(.104, a, s * .094), (math.cos(a) * .3, math.sin(a) * .3, s), .016, .022, 5 + i, lo=0))
    apply_decals(md, dec, ('stone',))
    return md

# ================= 3 ลูกดอกหินเหล็กไฟ =================
def flint(pts, bev, seed, tone=1.): return chunk(pts, bev, seed, lo=.3, period=.07, strata=(.9, .5, .4), tone=tone * .72, boost=1., dis=4)
def leaf(rows, seed, jit=.07):      # [(y, ซ้าย, ขวา, หนา)] → จุดรูปใบมีด
    rng = np.random.default_rng(seed); out = []
    for y, l, r, t in rows:
        j = lambda: 1 + jit * (rng.random() - .5) * 2
        if l == 0 and r == 0: out.append((0, y, 0)); continue
        out += [(-l * j(), y + .008 * (rng.random() - .5), 0), (r * j(), y + .008 * (rng.random() - .5), 0), (-.12 * l, y, t * j()), (.2 * r, y - .006, -t * j())]
    return np.array(out, float)
def shard_finish(md, m, S, runes, cracks):
    dec = Decals()
    for (c, idx, s) in runes:
        lines = rune(idx, s); dec.add('gold', (c[0], c[1], .04), Z, Y, lines, .0032, depth=.05)
        for l in lines: m.add(drape(S, (c[0], c[1], 0), Z, Y, l, .0040, .0030, step=.02, lift=.0008))
    for i, (a, b) in enumerate(cracks):
        for s in (1, -1): dec.add('crack', (0, 0, s * .02), (0, 0, s), Y, jag(a, b, 3 + i + (s < 0) * 7, 8, .08, 2), .0024, depth=.07)
    apply_decals(md, dec, ('stone',))
def tooth(p, out, fwd, l, w, t, seed, tone=1.15):      # ฟันเลื่อยกะเทาะที่คมข้าง
    p, out, fwd = A(*p), nrm(A(*out)), nrm(A(*fwd))
    return flint([p - out * w * .8 + fwd * w, p - out * w * .8 - fwd * w, p + out * l - fwd * w * .9, p - out * w * .2 + Z * t, p - out * w * .2 - Z * t], .0014, seed, tone)
def shardA():      # หัวธนูใบกว้าง มีเงี่ยง คมหยัก
    md = Model('shardA', (1200, 300), boost=3.2); m = md.piece()
    body = flint(leaf([(.165, 0, 0, 0), (.110, .024, .028, .020), (.055, .050, .046, .036), (.000, .058, .060, .040), (-.052, .044, .047, .042), (-.085, .020, .022, .028), (-.140, .016, .018, .014)], 2, .13), .0036, 21)
    m.add(body)
    for s in (1, -1):
        m.add(flint([(s * .016, -.004, .016), (s * .016, -.004, -.016), (s * .048, .008, .014), (s * .048, .004, -.013), (s * .098, -.108 - .014 * s, 0), (s * .016, -.068, .010), (s * .018, -.064, -.010)], .0028, 22 + s, .92))
        for k, (x, y) in enumerate(((.045, .034), (.033, .078), (.020, .114))): m.add(tooth((s * x, y - .006 * s, 0), (s, -.15, 0), (-s * .3, 1, 0), .017 - .002 * k, .014, .008, 25 + k + s))
    for y, w in ((-.098, .026), (-.118, .022)):
        m.add(bar([(x * w, y, z * w) for x, z in ((-1, 0), (-.55, .9), (.55, .9), (1, 0), (.55, -.9), (-.55, -.9))], [(x, 0, z) for x, z in ((-1, 0), (-.5, .9), (.5, .9), (1, 0), (.5, -.9), (-.5, -.9))], .0055, .004, closed=True, lo=.4))
    shard_finish(md, m, Surface([body]), [((0, .006), 1, .030)], [((-.02, .14), (.015, -.07))])
    return md
def shardB():      # หนามยาวซ้อนเงี่ยงสามชั้น (เหมือนหอกหินต่อกัน)
    md = Model('shardB', (1200, 300), boost=3.2); m = md.piece()
    def node(y0, y1, w, t, seed, barb):
        L = y1 - y0
        pts = [(0, y1, 0), (-w, y0 - barb, 0), (w, y0 - barb * .6, 0), (-w * .55, y0 + L * .28, t * .55), (w * .55, y0 + L * .28, t * .55), (-w * .55, y0 + L * .28, -t * .55), (w * .55, y0 + L * .28, -t * .55), (0, y0, t), (0, y0, -t), (0, y0 + L * .45, t * .9), (0, y0 + L * .45, -t * .8)]
        return flint(pts, .0028, seed, 1. + .12 * (seed % 2))
    a = node(.030, .172, .030, .030, 31, .020); b = node(-.052, .072, .042, .034, 32, .028); c = node(-.108, -.008, .052, .030, 33, .030); m.add(a, b, c)
    m.add(flint(secpts([(0, -.155, 0), (0, -.09, 0), (0, -.02, 0)], [(.012, .012), (.016, .016), (.020, .020)], 5, 34, .15), .0022, 34, .85))
    m.add(bar([(x * .019, -.130, z * .019) for x, z in ((-1, 0), (0, 1), (1, 0), (0, -1))], [(-1, 0, 0), (0, 0, 1), (1, 0, 0), (0, 0, -1)], .007, .004, closed=True, lo=.4))
    shard_finish(md, m, Surface([a, b]), [((0, .014), 4, .021)], [((.004, .14), (-.006, -.08))])
    return md
def shardC():      # ใบมีดหินเหล็กไฟโค้งคม: ปลายงุ้ม คมหยัก เงี่ยงหลังเดียว ด้ามพันทอง
    md = Model('shardC', (1200, 300), boost=3.2); m = md.piece()
    def blade(rows, seed, tone):      # [(y, x สันหลัง, x คม, หนา)] สันกลางสูง → หน้าตัดข้าวหลามตัดคม
        pts = []
        for y, l, r, t in rows:
            if not t: pts.append((l, y, 0)); continue
            c = l + (r - l) * .38; pts += [(l, y, 0), (r, y + .004, 0), (c, y, t), (c, y - .004, -t)]
        return flint(pts, .0022, seed, tone)
    a = blade(((-.062, -.022, .026, .020), (-.022, -.034, .052, .030), (.030, -.026, .058, .028), (.070, -.006, .060, .021)), 41, 1.0)
    b = blade(((.022, -.027, .050, .026), (.070, -.008, .061, .022), (.112, .022, .074, .013), (.168, .090, .090, 0)), 42, 1.2)
    t = flint(secpts([(-.004, -.150, 0), (0, -.100, 0), (0, -.052, 0)], [(.011, .009), (.015, .012), (.020, .017)], 6, 43, .08), .0022, 43, .8)
    m.add(a, b, t)
    m.add(blade(((-.070, -.070, -.070, 0), (-.030, -.046, -.010, .012), (.012, -.030, .000, .012)), 44, .95))
    for k, (x, y) in enumerate(((.046, -.026), (.053, .012), (.055, .050))): m.add(tooth((x, y, 0), (1, -.6, 0), (.15, 1, 0), .020, .017, .007, 45 + k, 1.2))
    for y in (-.122, -.100, -.078):
        w = .0145 + (y + .122) * .09
        m.add(bar([(x * w, y + x * .004, z * w * .85) for x, z in ((-1, 0), (-.55, .9), (.55, .9), (1, 0), (.55, -.9), (-.55, -.9))], [(x, 0, z) for x, z in ((-1, 0), (-.5, .9), (.5, .9), (1, 0), (.5, -.9), (-.5, -.9))], .0048, .0036, closed=True, lo=.4))
    shard_finish(md, m, Surface([a, b]), [((.012, .004), 2, .020)], [((.066, .13), (.008, .048))])
    return md

# ================= 4 หมัดยักษ์ราชาหิน =================
def titanfist():      # หลังมือ +X · นิ้วโป้งอยู่บน · หมัดพุ่ง +Y
    md = Model('titanfist', (6000, 1500), boost=.95); m = md.piece(); dec = Decals()
    zs = [.385, .130, -.128, -.373]; hh = [.122, .126, .122, .108]; yk = [.64, .69, .66, .585]
    def sg(a, b, w0, t0, w1, t1, up=(0, 0, 1), bev=.022, seed=0, bulge=.08, n=8, **kw):
        a, b = A(*a), A(*b); kw.setdefault('lo', .24); kw.setdefault('period', .38)
        return limb([a, a + (b - a) * .14, (a + b) / 2, a + (b - a) * .86, b], [(w0 * .80, t0 * .80), (w0, t0), ((w0 + w1) / 2 * (1 + bulge), (t0 + t1) / 2 * (1 + bulge)), (w1, t1), (w1 * .78, t1 * .78)], bev, seed, n, .07, up, **kw)
    # เสา w = แนว z (ตาม up), t = แนวตั้งฉาก
    def finger(i):
        z, h, y = zs[i], hh[i], yk[i]
        m.add(sg((.09, -.20, z * .66), (.22, y - .22, z), h * .80, .17, h * .95, .17, seed=100 + i))      # ฝ่ามือ-สันมือ
        m.add(sg((.20, y - .27, z), (.20, y + .02, z), h * .98, .20, h * 1.0, .19, seed=110 + i, bulge=.12, tone=1.08))      # ข้อโคน
        m.add(sg((.29, y - .075, z), (-.15, y - .030, z), h * .98, .155, h * .95, .145, seed=120 + i, tone=1.14))      # ปล้องต้น: ลงหน้าหมัด
        m.add(sg((-.175, y - .005, z), (-.215, y - .34, z), h * .95, .135, h * .90, .125, seed=130 + i))      # ปล้องกลาง: พับกลับ
        m.add(sg((-.235, y - .315, z * .98), (-.02, y - .365, z * .96), h * .86, .095, h * .72, .075, seed=140 + i))      # ปลายนิ้วเข้าอุ้งมือ
    for i in range(4): finger(i)
    m.add(sg((-.02, -.27, -.04), (.00, .38, -.05), .44, .235, .49, .245, seed=150, bulge=.02, bev=.035))      # อุ้งมือ (อุดด้านใน)
    m.add(sg((-.15, -.24, .20), (-.30, .12, .36), .17, .17, .15, .15, seed=151, bulge=.18))      # โคนนิ้วโป้ง
    # นิ้วหัวแม่มือ: แนบพาดปล้องกลางของนิ้วชี้และกลาง
    T0, T1, T2, T3 = A(-.20, -.10, .43), A(-.385, .31, .405), A(-.355, .50, .215), A(-.320, .535, -.075)
    m.add(sg(T0, T1 + A(-.01, .05, -.01), .185, .175, .160, .150, up=(0, 0, 1), seed=160, bulge=.12, bev=.028))
    m.add(sg(T1 + A(0, -.035, .02), T2, .150, .135, .135, .120, up=(1, 0, 0), seed=161, tone=1.14))
    m.add(sg(T2 + A(.004, -.012, .04), T3, .128, .110, .086, .080, up=(0, 1, 0), seed=162, tone=1.1))
    m.add(sg(T3 + A(-.045, .02, .14), T3 + A(-.040, .012, -.01), .072, .035, .060, .030, up=(0, 1, 0), seed=163, bev=.010, n=6, tone=1.5, lo=0))      # เล็บหิน
    # สนับทองคาดสันหมัด + หมุดพีระมิด 4
    for i in range(4):
        z, h, y = zs[i], hh[i], yk[i]; c = A(.335, y - .045, z); nn = nrm(A(.72, .69, 0)); u = Z; v = np.cross(nn, u)
        pts = [c + v * a + u * b + nn * d for a, b, d in ((-.135, -h * .98, -.07), (.135, -h * .98, -.07), (-.135, h * .98, -.07), (.135, h * .98, -.07), (-.105, -h * .80, .040), (.105, -h * .80, .040), (-.105, h * .80, .040), (.105, h * .80, .040))]
        m.add(chunk(pts, .016, 170 + i, 'wgold', period=.3, lo=.3, boost=1.3))
        m.add(pyramid(c + nn * .040, nn, .100, .165, 180 + i, up=(0, 0, 1), lo=.5, bev=.008))
        dec.add('dark', c + nn * .04, nn, Z, [np.array([(-.075, -.085), (.075, -.085), (.085, .075), (-.085, .085), (-.075, -.085)]) * (1, .98)], .007, depth=.05)
    # แผ่นหินหลังมือ + ตราภูเขา
    def hexpts(x0, x1, ry, rz, k=.72):
        o = [(-ry, 0), (-ry * .55, -rz), (ry * .45, -rz * .92), (ry, -rz * .25), (ry, rz * .25), (ry * .45, rz * .92), (-ry * .55, rz)]
        return [A(x0, .09 + y, z) for y, z in o] + [A(x1, .09 + y * k, z * k) for y, z in o]
    m.add(chunk(hexpts(.27, .405, .30, .47, .80), .022, 190, lo=.3, period=.38, tone=1.05))
    m.add(chunk(hexpts(.38, .455, .215, .30, .80), .016, 191, 'wgold', period=.3, lo=.4, boost=1.4))
    for s_ in (1, -1):
        m.add(chunk(boxpts((.30, -.19, s_ * .25), (.09, .13, .17), rot(x=s_ * 14, z=8), (.8, .8), .5, 40 + s_, .25), .02, 192 + s_, lo=.3, period=.38, tone=1.2))
    dec.add('dark', (.45, .09, 0), (1, 0, 0), (0, 1, 0), mountain(.135), .011, depth=.05); dec.add('rune', (.45, .09, -.0), (1, 0, 0), (0, 1, 0), [np.array([(-.02, .02), (0, .055), (.02, .02)])], .011, depth=.05)
    # ข้อมือ + สายรัดทอง
    ax = lambda y, x=0, z=0: A(x, y, z)
    def ring(y0, y1, w, t, seed, bev=.02, n=10, **kw):
        return limb([ax(y0), ax(y1)], [(w, t), (w, t)], bev, seed, n, .0, (0, 0, 1), **kw)
    m.add(sg((0, -.50, 0), (0, -.16, -.01), .40, .29, .47, .29, seed=200, bulge=.0, bev=.03))
    band = [limb([ax(-.60), ax(-.54), ax(-.33), ax(-.27)], [(.455, .335), (.505, .380), (.505, .380), (.455, .335)], .016, 201, 10, .0, cls='wgold', period=.35, lo=.3, boost=1.25)]
    m.add(band); m.add(ring(-.65, -.585, .500, .375, 202, cls='wgold', period=.35, lo=.25)); m.add(ring(-.285, -.225, .490, .366, 203, cls='wgold', period=.35, lo=.25))
    S = Surface(band)
    for i, a in enumerate(np.arange(8) / 8 * TAU + TAU / 16):
        n = nrm(A(math.cos(a) / .38, 0, math.sin(a) / .505)); r = S.hit(A(0, -.435, 0), n)
        if r is None: continue
        n = r[1]
        if i % 2: dec.add('dark', r[0], n, Y, spiral(.085, 2, i % 4 == 1), .011, depth=.06)
        else: dec.add('rune', r[0], n, Y, mountain(.092), .011, depth=.06)
    for i, a in enumerate((0, math.pi / 2, math.pi, -math.pi / 2)):
        p = A(math.cos(a) * .50, -.255, math.sin(a) * .375); m.add(pyramid(p, (math.cos(a), 0, math.sin(a)), .055, .08, 210 + i, up=(0, 1, 0), lo=0))
    # ท่อนแขน: มัดกล้ามหินระนาบใหญ่
    m.add(limb([ax(-.56), ax(-.80), ax(-1.15), ax(-1.42)], [(.34, .27), (.43, .35), (.46, .38), (.34, .30)], .04, 220, 9, .12, period=.5, lo=.25))
    for k, (x, z, w, t, y0, y1) in enumerate(((.27, .20, .20, .17, -.62, -1.38), (-.20, .29, .22, .16, -.66, -1.46), (-.30, -.15, .20, .19, -.60, -1.33), (.17, -.27, .24, .17, -.68, -1.50), (.36, -.06, .17, .13, -.90, -1.60))):
        m.add(limb([A(x * .75, y0, z * .75), A(x, y0 - .22, z), A(x * 1.08, (y0 + y1) / 2 - .1, z * 1.08), A(x * .92, y1, z * .92)], [(w * .55, t * .55), (w, t), (w * 1.05, t * 1.05), (w * .5, t * .5)], .032, 221 + k, 7, .16, period=.5, lo=.25, tone=1.05 + .1 * (k % 2)))
    # ปลายแขนหักขรุขระ
    rng = np.random.default_rng(12)
    for k in range(9):
        a = TAU * k / 8 + .3; rr = .24 if k < 8 else 0; base = A(math.cos(a) * rr, -1.30, math.sin(a) * rr * .8); ln = .34 + .30 * rng.random() + (.12 if k == 8 else 0)
        tip = base + A(math.cos(a) * rr * .3, -ln, math.sin(a) * rr * .3)
        pts = [base + A(*((rng.random(3) - .5) * .09)) + A(math.cos(b) * .15, 0, math.sin(b) * .14) for b in np.arange(5) / 5 * TAU] + [tip, (base + tip) / 2 + A(math.cos(a) * .10, 0, math.sin(a) * .08)]
        def hot(o, top, second, y0=-1.30): P = o.D['P']; k_ = ss(.55, .9, -o.D['N'][:, 1]) * ss(-1.33, -1.60, P[:, 1]); o.put(k_ * ss(.45, .72, ns(P, 7, 3)), c=heat(.3 + .45 * ns(P, 11, 2)), g=.75)
        m.add(chunk(pts, .016, 230 + k, lo=.3, period=.45, fresh=(1, 4), inner=hot, tone=.95))
    # รอยร้าวอำพัน
    for i, (c, n, up, a, b, w) in enumerate((((.45, -1.0, .14), (1, 0, .3), (0, 0, 1), (-.45, -.15), (.40, .12), .013), ((.0, -1.05, .50), (0, 0, 1), (1, 0, 0), (-.50, -.10), (.45, .14), .013),
            ((-.46, -.95, -.05), (-1, 0, 0), (0, 0, 1), (-.45, .10), (.40, -.18), .013), ((.05, -.98, -.46), (0, 0, -1), (1, 0, 0), (-.45, .12), (.40, -.08), .013),
            ((.41, .09, .0), (1, 0, 0), (0, 0, 1), (-.26, .27), (-.45, .43), .010), ((.41, .09, 0), (1, 0, 0), (0, 0, 1), (.20, -.27), (.42, -.44), .010), ((.05, -.02, .52), (0, 0, 1), (1, 0, 0), (-.18, -.20), (.22, .14), .010))):
        dec.add('crack', c, n, up, jag(a, b, 70 + i, 9, .12, 3), w * .68, depth=.22)
    for i in range(4): dec.add('crack', (.30, yk[i] - .26, zs[i] - .128 * (i < 4)), (1, 0, 0), (0, 0, 1), jag((-.10, 0), (.10, 0), 90 + i, 5, .1, 0), .005, depth=.14)
    apply_decals(md, dec)
    return shift(md, -centroid(md))

# ================= 5 ทวารบาลหิน =================
def guardian():
    md = Model('guardian', (6000, 1500), boost=.66); m = md.piece(); dec = Decals()
    def add(p): m.add(p); return p
    def st(pts, seed, bev=.025, **kw): kw.setdefault('period', .42); kw.setdefault('lo', .22); return add(chunk(pts, bev, seed, **kw))
    def bx(c, h, seed, bev=None, R=None, taper=(1, 1), chip=0, **kw): return st(boxpts(c, h, R, taper, chip, seed, .04), seed, min(h) * .16 if bev is None else bev, **kw)
    def gd(c, h, seed, bev=None, R=None, taper=(1, 1), chip=0, **kw): kw.setdefault('lo', .3); return add(chunk(boxpts(c, h, R, taper, chip, seed, .0), min(h) * .3 if bev is None else bev, seed, 'wgold', period=.35, boost=1.15, **kw))
    def both(f): f(1); f(-1)
    # ฐานขั้น
    bx((0, 0, .11), (.98, .74, .11), 1, .03, chip=.35, moss=.45)
    bx((0, 0, .34), (.84, .62, .13), 2, .03, chip=.3, moss=.38)
    for i in range(-4, 5): dec.add('carve', (i * .175, .62, .34), (0, 1, 0), Z, spiral(.072, 2, i % 2 == 0), .010, depth=.08)
    for s in (1, -1):
        for i in range(-2, 3): dec.add('carve', (s * .84, i * .22, .34), (s, 0, 0), Z, spiral(.075, 2, i % 2 == 0), .010, depth=.08)
    # กระโปรงหินยาว: แกนสอบ + แผงหน้า + แผ่นข้าง
    st([(x, y, z) for z, w, d in ((.40, .70, .44), (1.05, .55, .36), (1.93, .47, .30)) for x, y in ((-w, -d * .7), (-w * .7, -d), (w * .7, -d), (w, -d * .7), (w, d * .7), (w * .7, d), (-w * .7, d), (-w, d * .7))], 3, .03, moss=0)
    def side(s):
        st([(s * x, y, z) for x, y, z in ((.40, .47, .42), (.83, .40, .42), (.90, -.28, .42), (.62, -.50, .42), (.30, .38, 1.88), (.60, .30, 1.82), (.64, -.22, 1.82), (.40, -.36, 1.88), (.52, .46, .44), (.44, .37, 1.86))], 10 + s, .03, tone=1.1)
        for k, z in enumerate((.66, 1.08, 1.50)):      # เกราะแผ่นสี่เหลี่ยมซ้อนชั้น
            w = .235 - k * .022; x = s * (.62 - k * .075); y = .475 - k * .042
            R = rot(x=-7, z=-s * 9)
            bx((x, y, z), (w, .055, .20), 20 + k * 2 + s, .016, R, (.9, 1), 0, tone=1.18)
            gd(A(x, y, z - .185) + R @ A(0, .02, 0), (w * .98, .052, .032), 26 + k * 2 + s, .012, R)
            dec.add('carve', A(x, y + .065, z + .025), R @ Y, Z, spiral(.092, 2, s < 0), .012, depth=.07)
    both(side)
    st([(x, y, z) for x, y, z in ((-.26, .40, .47), (.26, .40, .47), (-.20, .46, 1.90), (.20, .46, 1.90), (-.24, .52, .60), (.24, .52, .60), (0, .50, .42), (-.21, .48, 1.80), (.21, .48, 1.80), (-.2, .2, .5), (.2, .2, .5), (-.2, .2, 1.9), (.2, .2, 1.9))], 4, .022, tone=1.12)
    # เข็มขัดทอง + หัวเข็มขัด
    add(limb([(0, 0, 1.86), (0, 0, 2.10)], [(.56, .385), (.54, .37)], .035, 5, 12, .0, (1, 0, 0), cls='wgold', period=.4, lo=.3))
    for i in range(-3, 4):
        if i: dec.add('dark', (i * .13, .39, 1.98), (nrm(A(i * .22, 1, 0))), Z, spiral(.055, 2, i < 0), .008, depth=.14)
    gd((0, .40, 1.98), (.17, .07, .17), 6, .04, taper=(.85, .9)); add(gem((0, .475, 1.98), (0, 1, 0), .085, .06, cls='jewel', boost=1.6))
    # อก
    st([(x, y, z) for x, y, z in ((-.46, -.30, 2.05), (.46, -.30, 2.05), (-.44, .32, 2.05), (.44, .32, 2.05), (-.80, -.34, 2.78), (.80, -.34, 2.78), (-.76, .26, 2.80), (.76, .26, 2.80), (-.30, .46, 2.55), (.30, .46, 2.55), (-.45, -.34, 3.03), (.45, -.34, 3.03), (-.42, .20, 3.03), (.42, .20, 3.03))], 7, .05, moss=.3)
    def pec(s):
        R = rot(x=6, z=-s * 12); bx((s * .34, .40, 2.62), (.29, .09, .23), 30 + s, .025, R, (1.06, 1), 0, tone=1.16)
        dec.add('gold', (s * .34, .50, 2.62), R @ Y, Z, spiral(.135, 2, s < 0), .016, depth=.10)
        bx((s * .25, .40, 2.25), (.21, .06, .115), 32 + s, .02, rot(x=-6, z=-s * 8), tone=1.1)
    both(pec)
    gd((0, .34, 2.91), (.40, .10, .055), 8, .022, taper=(.8, .8))
    # บ่า: แผ่นขั้นบันไดซ้อน
    def shoulder(s):
        R = rot(y=s * 14)
        bx((s * .93, -.02, 2.76), (.36, .44, .15), 40 + s, .035, R, (.92, .92), 0, moss=.42)
        bx((s * .90, -.02, 2.98), (.27, .35, .10), 42 + s, .028, R, (.88, .9), 0, moss=.45, tone=1.15)
        bx((s * .85, -.02, 3.13), (.17, .24, .08), 44 + s, .022, R, (.8, .85), 0, moss=.4)
        gd(A(s * .95, -.02, 2.595), (.36, .455, .048), 46 + s, .016, R)
        dec.add('rune', A(s * .93, .43, 2.77), (0, 1, 0), Z, mountain(.14), .015, depth=.12)
        dec.add('carve', A(s * 1.29, -.02, 2.72), (s, 0, -.25), Z, mountain(.16), .016, depth=.12)
        add(pyramid((s * 1.27, -.02, 2.80), (s, 0, .25), .10, .17, 48 + s, up=(0, 0, 1), lo=.4))
        # แขน: ต้นแขน → ศอกกาง → ปลายแขนเข้าหาด้ามดาบ
        st(secpts([(s * .84, -.03, 2.66), (s * .99, .02, 2.38), (s * .98, .10, 2.02)], [(.19, .19), (.215, .215), (.165, .165)], 8, 50 + s, .08, (0, 1, 0)), 50 + s, .03)
        e, h = A(s * .97, .08, 2.07), A(s * .24, .62, 2.30)
        st(secpts([e, e * .62 + h * .38, h], [(.19, .19), (.215, .20), (.135, .13)], 8, 52 + s, .06, (0, 0, 1)), 52 + s, .03, tone=1.12)
        d = h - e; add(limb([e + d * .48, e + d * .80], [(.228, .215), (.185, .175)], .018, 54 + s, 8, .0, (0, 0, 1), cls='wgold', period=.35, lo=.3))
        dec.add('dark', e + d * .63 + A(0, .0, .22), (0, 0, 1), d, spiral(.095, 2, s < 0), .013, depth=.16)
        # มือกำพักบนหัวดาบ: หลังมือ + นิ้วพับ + โป้ง
        st(boxpts((s * .175, .635, 2.335), (.105, .125, .085), rot(y=s * 22), (.85, .9), .4, 56 + s, .04), 56 + s, .025, tone=1.18)
        for k in range(4):
            y = .535 + k * .068
            st(secpts([(s * .135, y, 2.405), (s * .045, y + .004, 2.415), (s * .012, y + .006, 2.33)], [(.033, .042), (.033, .042), (.027, .030)], 6, 60 + k, .04, (0, 1, 0)), 60 + k * 2 + (s > 0), .010, tone=1.3 - .06 * (k % 2), lo=.2)
        st(secpts([(s * .19, .545, 2.27), (s * .11, .70, 2.225), (s * .02, .755, 2.25)], [(.055, .055), (.045, .045), (.032, .032)], 6, 70, .05), 70 + s, .012, tone=1.2)
    both(shoulder)
    # ดาบใหญ่ปักฐาน
    def blade(o, top, second):
        P = o.D['P']; x = np.abs(P[:, 0]); front = ss(.3, .7, o.D['N'][:, 1])
        o.put(ss(.050, .036, x) * ss(.62, .70, P[:, 2]) * front, c=TGOLD * .9, m=1., r=.32, h=.004)
        o.put(ss(.010, .004, np.abs(x - .105)) * front * ss(.62, .72, P[:, 2]), c=o.c * .3, h=-.007)
    bz = ((.44, .03, .02), (.66, .155, .055), (1.00, .175, .065), (1.66, .21, .072), (1.82, .17, .072))
    st([p for z, w, d in bz for p in ((-w, .635, z), (w, .635, z), (0, .635 + d, z), (0, .635 - d, z))], 80, .014, lo=.8, tone=1.45, inner=blade, strata=(0, 0, 1), period=.9, boost=1.5)
    for i, z in enumerate((.92, 1.22, 1.52)): dec.add('rune', (0, .71, z), (0, 1, 0), Z, rune((0, 3, 2)[i], .072), .012, depth=.07)
    gd((0, .635, 1.88), (.26, .095, .075), 81, .025)
    for s in (1, -1): gd((s * .36, .635, 1.855), (.115, .08, .058), 82 + s, .02, rot(y=s * 24), (1, 1), lo=.4); gd((s * .45, .635, 1.93), (.052, .07, .075), 84 + s, .018, lo=.3)
    add(limb([(0, .635, 1.94), (0, .635, 2.30)], [(.062, .062), (.062, .062)], .008, 86, 8, .0, (0, 1, 0), cls='wgold', period=.3, lo=.3))
    add(limb([(0, .635, 2.27), (0, .635, 2.33), (0, .635, 2.40)], [(.07, .07), (.115, .115), (.05, .05)], .012, 87, 8, .0, (0, 1, 0), cls='wgold', period=.3, lo=.3))
    add(gem((0, .715, 1.88), (0, 1, 0), .06, .045, cls='jewel', boost=1.6))
    # คอ + หน้ากากหมวก
    bx((0, -.02, 3.04), (.23, .22, .09), 90, .025)
    st([(x, y, z) for x, y, z in ((-.25, -.22, 3.06), (.25, -.22, 3.06), (-.27, -.20, 3.55), (.27, -.20, 3.55), (-.26, .17, 3.50), (.26, .17, 3.50), (-.13, .25, 3.08), (.13, .25, 3.08), (-.22, .20, 3.24), (.22, .20, 3.24))], 91, .025, tone=.95)
    # แผ่นหน้า: แก้ม คาง จมูก คิ้ว
    def face(s):
        st([(s * x, y, z) for x, y, z in ((.035, .285, 3.34), (.245, .19, 3.36), (.245, .17, 3.22), (.14, .26, 3.14), (.035, .30, 3.18), (.035, .18, 3.34), (.23, .10, 3.36), (.12, .14, 3.14))], 92 + s, .012, tone=1.42, lo=.3)
        st([(s * x, y, z) for x, y, z in ((.012, .345, 3.385), (.012, .345, 3.45), (.29, .235, 3.455), (.29, .235, 3.525), (.012, .20, 3.385), (.012, .20, 3.47), (.27, .10, 3.455), (.27, .10, 3.54))], 94 + s, .012, tone=1.55, lo=.3)
        # ตาเรือง
        pts = [A(s * x, y, z) for x, y, z in ((.052, .268, 3.345), (.20, .215, 3.385), (.20, .215, 3.428), (.052, .268, 3.385))]
        eye = chunk([p + Y * d for p in pts for d in (-.03, .014)], .004, 96 + s, 'eye', lo=.5, boost=2.5); add(eye)
        gd((s * .295, .06, 3.33), (.05, .10, .17), 98 + s, .018, rot(y=s * -6), (.8, .9))
        dec.add('dark', (s * .15, .26, 3.26), (s * .35, 1, 0), Z, [np.array([(-.07, .02), (.0, -.02), (.07, .0)]) * (s, 1)], .009, depth=.10)
    both(face)
    st([(x, y, z) for x, y, z in ((-.022, .31, 3.44), (.022, .31, 3.44), (-.052, .345, 3.245), (.052, .345, 3.245), (0, .375, 3.265), (-.03, .22, 3.44), (.03, .22, 3.44), (-.05, .24, 3.25), (.05, .24, 3.25))], 100, .009, tone=1.6)
    st([(x, y, z) for x, y, z in ((-.13, .29, 3.17), (.13, .29, 3.17), (-.085, .325, 3.03), (.085, .325, 3.03), (-.13, .15, 3.18), (.13, .15, 3.18), (-.07, .17, 3.01), (.07, .17, 3.01), (0, .34, 3.02))], 101, .015, tone=1.3)
    dec.add('dark', (0, .32, 3.125), (0, 1, .2), Z, [np.array([(-.085, -.012), (-.05, .012), (.05, .012), (.085, -.012)])], .011, depth=.07)
    # มงกุฎขั้นบันได
    gd((0, .02, 3.575), (.36, .27, .055), 102, .02)
    for i in (-2, 0, 2): add(pyramid((i * .13, .29, 3.575), (0, 1, 0), .038, .05, 110 + i, lo=0))
    bx((0, -.02, 3.70), (.30, .22, .085), 103, .022, taper=(.9, .9), chip=.12, tone=1.15)
    bx((0, -.03, 3.845), (.20, .17, .072), 104, .02, taper=(.85, .85), chip=.12)
    bx((0, -.04, 3.955), (.105, .11, .05), 105, .016, taper=(.6, .6), chip=.1, tone=1.15)
    gd((0, .205, 3.74), (.10, .035, .14), 106, .018, taper=(.5, 1)); add(gem((0, .245, 3.72), (0, 1, 0), .055, .04, cls='jewel', boost=2.))
    for i in (-1, 1): dec.add('carve', (i * .20, .19, 3.70), (0, 1, 0), Z, spiral(.062, 1, i < 0), .010, depth=.08)
    def wing(s):      # ปีกมงกุฎเป็นขั้นกางออก
        for k, (x, z, hx, hz) in enumerate(((.39, 3.56, .085, .11), (.49, 3.65, .075, .13), (.585, 3.755, .065, .14))):
            bx((s * x, -.03 - .02 * k, z), (hx, .075, hz), 120 + k * 2 + s, .018, None, (.85, .9), 0, tone=1.1 + .1 * (k % 2), lo=.3)
            gd((s * x, -.03 - .02 * k, z + hz + .012), (hx * .95, .09, .024), 126 + k * 2 + s, .01, lo=.3)
    both(wing)
    # ด้านหลัง: ผ้าคลุมหิน + ตราภูเขา
    st([(x, y, z) for x, y, z in ((-.66, -.36, 2.82), (.66, -.36, 2.82), (-.40, -.42, 1.90), (.40, -.42, 1.90), (-.60, -.54, .45), (.60, -.54, .45), (-.55, -.42, .45), (.55, -.42, .45), (-.6, -.26, 2.78), (.6, -.26, 2.78), (-.35, -.3, 1.9), (.35, -.3, 1.9), (0, -.56, 1.3))], 9, .03, moss=0, tone=.95)
    dec.add('carve', (0, -.47, 2.35), (0, -1, .08), Z, mountain(.30), .022, depth=.14); dec.add('rune', (0, -.55, 1.25), (0, -1, 0), Z, rune(0, .2), .022, depth=.16)
    # เศษหินโคน + รอยร้าว
    rng = np.random.default_rng(3)
    for i in range(5):
        a = TAU * i / 5 + .4; s = .08 + .08 * rng.random(); c = A(math.cos(a) * 1.02, math.sin(a) * .78, s * .5)
        p = pebble(c, A(s * 1.3, s, s * .8), 130 + i, period=.3, moss=.5, lo=.2); p.V[:, 2] = np.maximum(p.V[:, 2], 0); add(p)
    for i, (c, n, up, a, b) in enumerate((((-.62, .48, 1.2), (-.2, 1, 0), Z, (.20, .55), (-.12, -.45)), ((.44, .34, 2.30), (.3, 1, 0), Z, (.20, .14), (-.06, -.12)), ((.6, .74, .11), (0, 1, 0), Z, (-.2, -.1), (.25, .1)), ((.90, .43, 2.80), (0, 1, 0), Z, (-.22, .16), (.2, -.1)))):
        dec.add('crack', c, n, up, jag(a, b, 140 + i, 9, .12, 2), .0085, depth=.16)
    apply_decals(md, dec)
    basecut(md); return md

# ================= 6 หนามหินพุ่งจากพื้น =================
def ground_glow(dec, pts, seed, h=.75):      # รอยร้าวอำพันไต่ขึ้นจากพื้น
    for i, (x, y, nx, ny, ln, w) in enumerate(pts): dec.add('crack', (x, y, ln * .5), (nx, ny, 0), Z, jag((0, -ln * .55), ((i % 3 - 1) * .10, ln * .5), seed + i, 10, .09, 3), w * 1.05, depth=.3)
def basecut(md):      # ตัดฐานที่พื้น (เหลื่อมกันเล็กน้อย กันหน้าซ้อนระนาบ)
    for pc in md.pieces:
        for i, p in enumerate(pc.parts): p.V[:, 2] = np.maximum(p.V[:, 2], .0006 * (i % 13))
def rubble(m, n, rx, ry, s0, seed):
    rng = np.random.default_rng(seed)
    for i in range(n):
        a = TAU * i / n + rng.random() * .5; s = s0 * (.6 + .8 * rng.random()); c = A(math.cos(a) * rx * (.76 + .22 * rng.random()), math.sin(a) * ry * (.76 + .22 * rng.random()), s * .25)
        d = A(math.cos(a), math.sin(a), 0)
        k = 1. if i % 3 else 1.35; m.add(pebble(c + d * 0, A(s * k, s * k, s * .75), seed * 20 + i, period=.22, lo=.2))
def slabseg(rows, seed, bev=.016, **kw):      # ชั้นหินแผ่น: [(z, cx, cy, ครึ่งกว้าง, ครึ่งหนา)]
    rng = np.random.default_rng(seed); pts = []
    for z, cx, cy, w, t in rows:
        for x, y in ((-w, -t * .35), (-w * .55, -t), (w * .6, -t * .9), (w, -t * .1), (w * .5, t), (-w * .6, t * .85)):
            pts.append((cx + x * (1 + .2 * (rng.random() - .5)), cy + y * (1 + .25 * (rng.random() - .5)), z + .035 * (rng.random() - .5)))
    kw.setdefault('period', .24); kw.setdefault('lo', .3); return chunk(pts, bev, seed, **kw)
def spikeA():      # ใบมีดหินแผ่นเดียวเอียง
    md = Model('spikeA', (2000, 500), boost=1.25); m = md.piece(); dec = Decals()
    m.add(slabseg([(-.02, -.06, 0, .36, .17), (.45, .00, .00, .33, .15), (.60, .03, 0, .27, .13)], 1, .024, tone=.92))
    m.add(slabseg([(.50, -.01, -.01, .325, .13), (.95, .10, -.02, .27, .11), (1.16, .12, -.02, .21, .09)], 2, .020, tone=1.08))
    m.add(chunk([(-.155, -.09, 1.02), (.34, -.07, 1.06), (.02, .085, 1.0), (.26, -.11, 1.0), (.06, .05, 1.42), (.33, -.05, 1.46), (.37, -.04, 1.80), (-.03, -.04, 1.22)], .016, 3, period=.24, lo=.35, fresh=(0, 3)))
    m.add(slabseg([(-.02, -.30, .07, .15, .11), (.50, -.33, .08, .09, .07), (.78, -.37, .09, .012, .012)], 4, .014, tone=1.15, fresh=(1,)))
    m.add(slabseg([(-.02, .27, -.09, .13, .10), (.34, .34, -.10, .08, .06), (.55, .40, -.11, .012, .012)], 5, .012, tone=.95, fresh=(2,)))
    rubble(m, 8, .46, .28, .085, 6)
    ground_glow(dec, ((-.05, .16, 0, 1, .95, .011), (.12, -.16, 0, -1, .85, .011), (-.34, .14, -.3, 1, .45, .009)), 30)
    dec.add('crack', (.12, .10, 1.05), (0, 1, 0), Z, jag((-.05, -.35), (.12, .30), 8, 9, .08, 2), .006, depth=.16)
    apply_decals(md, dec); basecut(md); return md
def strata_spike(m, path, radii, seed, nlay, n=6, fresh=(1,), lofrac=.3):      # แท่งหินหลายชั้น มีขั้นบ่าแตก
    rng = np.random.default_rng(seed); path = np.asarray(path, float); radii = np.asarray(radii, float); u = np.linspace(0, 1, len(path))
    at = lambda t: (np.array([np.interp(t, u, path[:, i]) for i in range(3)]), np.array([np.interp(t, u, radii[:, i]) for i in range(2)]))
    for i in range(nlay):
        t0, t1 = max(i / nlay - .05, 0), (i + 1) / nlay; (p0, r0), (p1, r1) = at(t0), at(t1); (pm, rm) = at((t0 + t1) / 2)
        off = A(*(rng.random(3) - .5)) * A(1, 1, 0) * r0[0] * .46; k = 1.0 + .32 * rng.random()
        top = i == nlay - 1; r1_ = r1 if top else r1 * k * .80
        m.add(limb([p0 + off * (i > 0), pm + off, p1 + off * (0 if top else .7)], [r0 * k * (1.0 if i else 1.06), rm * k * .98, r1_], min(r0) * .09, seed * 10 + i, n, .27, (1, 0, 0), period=.24, lo=lofrac, tone=.86 + .34 * rng.random(), fresh=fresh if (i % 2 or top) else ()))
def spikeB():      # กลุ่มสามแท่ง
    md = Model('spikeB', (2000, 500), boost=1.25); m = md.piece(); dec = Decals()
    strata_spike(m, [(0, -.04, -.03), (.04, -.07, .9), (.09, -.10, 1.80)], [(.30, .24), (.21, .17), (.045, .025)], 10, 4)
    strata_spike(m, [(-.24, .06, -.03), (-.42, .10, .6), (-.62, .14, 1.22)], [(.22, .17), (.15, .12), (.035, .02)], 12, 3)
    strata_spike(m, [(.24, .10, -.03), (.38, .20, .45), (.56, .30, .90)], [(.19, .15), (.13, .10), (.035, .02)], 14, 2, fresh=(2,))
    rubble(m, 8, .55, .38, .09, 7)
    ground_glow(dec, ((-.03, .20, 0, 1, .80, .011), (.02, -.28, 0, -1, .95, .011), (-.34, .22, -.4, 1, .60, .009), (.34, .24, .4, 1, .55, .009)), 40)
    apply_decals(md, dec); basecut(md); return md
def spikeC():      # เขี้ยวงุ้ม
    md = Model('spikeC', (2000, 500), boost=1.25); m = md.piece(); dec = Decals()
    path = [A(-.04, -.24, -.04), A(-.02, -.33, .52), A(0, -.25, 1.08), A(.01, -.02, 1.53), A(.02, .32, 1.74), A(.02, .66, 1.52)]
    rad = [(.34, .33), (.27, .29), (.205, .245), (.145, .19), (.085, .12), (.006, .006)]
    for i in range(5):
        a, b = path[i], path[i + 1]; (w0, t0), (w1, t1) = rad[i], rad[i + 1]; d = b - a
        m.add(limb([a - d * (.09 if i else 0), a + d * .45 + A(.012 * (-1) ** i, -.015, .01), b + d * .03], [(w0 * 1.08, t0 * 1.08), ((w0 + w1) / 2 * 1.04, (t0 + t1) / 2 * 1.04), (max(w1 * .84, .006), max(t1 * .84, .006))], min(w0, t0) * .085, 20 + i, 7, .17, (1, 0, 0), period=.24, lo=.3, tone=.86 + .09 * i, fresh=(1,) if i % 2 else ()))
        if i < 3:      # สันหินแตกบนหลังเขี้ยว
            td = nrm(d); out = nrm(np.cross(X, td)); out = out if out[1] < 0 else -out
            c = a + d * .62 + out * t0 * .70; h = 1.55 - .08 * i
            m.add(chunk([c + X * w0 * .50, c - X * w0 * .50, c - td * w0 * 1.0, c + td * w0 * .5, c - out * t0 * .3, c + out * t0 * (h - .75) + td * w0 * .75 + X * w0 * .12, c + out * t0 * (h - .9) - td * w0 * .1 - X * w0 * .15], w0 * .05, 30 + i, period=.24, lo=.35, fresh=(0, 2), tone=1.12))
    strata_spike(m, [(.24, -.20, -.03), (.40, -.04, .36), (.48, .10, .68)], [(.16, .13), (.10, .08), (.006, .006)], 36, 2)
    strata_spike(m, [(-.28, -.14, -.03), (-.40, -.02, .28), (-.46, .10, .50)], [(.14, .12), (.09, .07), (.006, .006)], 37, 2)
    rubble(m, 7, .54, .46, .09, 9)
    ground_glow(dec, ((.22, -.30, 1, 0, .95, .011), (-.24, -.30, -1, 0, .90, .011), (0, -.02, 0, 1, .75, .011)), 50)
    apply_decals(md, dec); basecut(md); return md

# ================= 7 ก้อนหน้าผา =================
def cliff():
    md = Model('cliff', (6000, 1500), boost=.78); m = md.piece(); dec = Decals(); rng = np.random.default_rng(5)
    def ringpts(z, rx, ry, n, seed, jit=.16, cx=0., cy=0., dz=.05):
        r = np.random.default_rng(seed); a = np.arange(n) / n * TAU + r.random() * .5
        k = 1 + jit * (r.random(n) - .5) * 2; return [(cx + math.cos(t) * rx * q, cy + math.sin(t) * ry * q, z + dz * (r.random() - .5) * 2) for t, q in zip(a, k)]
    # แกนหินหลายชั้น
    m.add(chunk(ringpts(.16, 1.03, .84, 11, 1) + ringpts(-.20, .98, .80, 10, 2), .045, 1, period=.3, lo=.65))
    m.add(chunk(ringpts(-.10, .78, .64, 9, 3) + ringpts(-.55, .70, .55, 9, 4, cx=.06), .04, 2, period=.3, lo=.3, tone=.95))
    m.add(chunk(ringpts(-.45, .52, .42, 8, 5, cx=-.04) + ringpts(-.92, .33, .28, 7, 6, cx=.02) , .035, 3, period=.3, lo=.3))
    m.add(chunk(ringpts(-.80, .29, .25, 7, 7) + [(.10, -.03, -1.42), (-.03, .06, -1.25)], .028, 4, period=.3, lo=.3, tone=.9))
    for i in range(13):      # ก้อนข้างผนังเป็นชั้น
        a = TAU * i / 13 * 1.0 + rng.random() * .3; lv = i % 3; z = (-.06, -.33, -.60)[lv]; rx, ry = ((.90, .72), (.72, .57), (.48, .39))[lv]
        c = A(math.cos(a) * rx, math.sin(a) * ry, z); d = nrm(A(math.cos(a), math.sin(a), 0)); R = np.stack([np.cross(d, Z), d, Z], 1)
        m.add(chunk(boxpts(c, (.21 - .03 * lv, .13, .17 + .05 * rng.random()), R, (1.08, 1.1), .55, 20 + i, .3), .025, 20 + i, period=.3, lo=.25, tone=.92 + .25 * rng.random()))
    for i in range(6):      # เขี้ยวใต้ท้อง
        a = TAU * i / 6 + .5; c = A(math.cos(a) * .48, math.sin(a) * .40, -.48); ln = .42 + .35 * rng.random()
        tip = c + A(math.cos(a) * .03, math.sin(a) * .03, -ln)
        m.add(limb([c, (c + tip) / 2 + A(*((rng.random(3) - .5) * .06)), tip], [(.19, .16), (.10, .085), (.006, .006)], .018, 40 + i, 5, .2, (0, 1, 0), period=.3, lo=.25, fresh=(1,) if i % 2 else ()))
    # ผืนดินหญ้าห้อยขอบ
    def sod(o, top, second):
        P = o.D['P']; N = o.D['N']; z = P[:, 2]
        e = ss(.20, .24, z + .10 * (ns(P, 7, 6) - .5) * 2)
        soil = mix(np.broadcast_to(A(.075, .047, .027), (o.n, 3)), A(.14, .09, .045), ss(.35, .7, ns(P, 8, 9)))
        g = mix(np.broadcast_to(MOSS, (o.n, 3)), MOSS2, ss(.47, .55, fbm(P, 3.2, 2, 3)))
        g = g * (.35 + .65 * ss(-.2, .5, N[:, 2]))[:, None]
        o.c[:] = mix(soil, g, e); o.r[:] = .93; o.h = .012 * ns(P, 14, 5) * e
    core = ringpts(.14, 1.10, .91, 14, 11, .10) + ringpts(.29, 1.12, .93, 14, 11, .10, dz=.03) + ringpts(.40, .80, .66, 9, 12, .12) + [(.1, 0, .46)]
    q = chunk(core, .04, 50, period=.3, lo=.75, inner=sod); m.add(q)
    S = Surface([q])
    for i in range(16):      # กอดินห้อยเป็นติ่ง
        a = TAU * i / 16 + rng.random() * .2; d = A(math.cos(a), math.sin(a), 0); c = d * A(1.06, .88, 0) + Z * .24; v = np.cross(d, Z); w = .10 + .07 * rng.random(); ln = .10 + .17 * rng.random()
        m.add(chunk([c - v * w + Z * .03, c + v * w + Z * .03, c - d * .13 + Z * .08, c + d * .09, c + d * .03 - Z * .05 + v * w * .5, c + d * .03 - Z * .05 - v * w * .5, c - Z * ln + d * .03], .016, 60 + i, period=.3, lo=.2, inner=sod))
    def tuft(c, s, seed):
        r = np.random.default_rng(seed)
        for k in range(5):
            a = TAU * k / 5 + r.random(); d = A(math.cos(a), math.sin(a), 0); b = c + d * s * .18; tip = b + d * s * (.35 + .4 * r.random()) + Z * s * (.8 + .5 * r.random()); v = np.cross(d, Z)
            V = np.array([b + v * s * .10, b - v * s * .10, b + d * s * .07, b + (tip - b) * .55 + v * s * .05 + Z * s * .12, b + (tip - b) * .55 - v * s * .05 + Z * s * .12, tip])
            F = np.array([(0, 1, 2), (0, 2, 3), (2, 1, 4), (2, 4, 3), (1, 0, 3), (1, 3, 4), (3, 4, 5), (4, 3, 5)]) if False else None
            m.add(chunk(V, 0, seed, 'leaf', lo=.4 if k < 2 else 0, sharp=50))
    for i in range(26):
        a = TAU * i / 26 + rng.random() * .15; rr = .93 - .10 * rng.random() if i % 4 else .35 + .3 * rng.random(); x, y = math.cos(a) * rr * 1.04, math.sin(a) * rr * .86
        h = S.hit(A(x, y, .3), Z)
        if h is None: continue
        tuft(h[0] - Z * .015, .09 + .07 * rng.random(), 200 + i)
    for i, (x, y, s) in enumerate(((.42, .22, .17), (.60, .05, .09), (-.45, -.30, .13), (-.25, .40, .08), (.05, -.45, .07))):      # หินบนยอด
        h = S.hit(A(x, y, .3), Z); m.add(pebble(h[0] + Z * s * .4, A(s * 1.2, s, s * .85), 80 + i, period=.3, moss=.5, lo=.2))
    # โขดหินแตกบนยอด (อักขระหนึ่งตัว)
    m.add(chunk([(-.50, -.14, .36), (-.02, -.20, .36), (.08, .16, .36), (-.42, .24, .36), (-.44, -.05, .70), (-.30, .12, .86), (-.20, -.06, .98), (-.12, .10, .74), (-.06, -.08, .62)], .025, 85, period=.3, lo=.45, tone=1.15, moss=.35, boost=2.2))
    m.add(chunk([(-.02, -.02, .36), (.28, .06, .36), (.12, .34, .36), (.08, .08, .66), (.20, .14, .56), (-.04, .18, .52)], .02, 86, period=.3, lo=.3, tone=.95, moss=.3))
    dec.add('rune', (-.24, .14, .60), (-.1, 1, .25), Z, rune(0, .11), .015, depth=.14); dec.add('rune', (-.28, -.12, .60), (0, -1, .25), Z, rune(2, .10), .015, depth=.14)
    # รากห้อย
    def rootf(o): P = o.D['P']; o.put(np.ones(o.n), c=A(.11, .062, .032) * (.7 + .6 * ns(P, 12, 3))[:, None], r=.9)
    for i in range(9):
        a = TAU * i / 9 + .25; d = A(math.cos(a), math.sin(a), 0); p0 = d * A(.80, .66, 0) + Z * .08; L = .65 + .6 * rng.random(); v = np.cross(d, Z)
        C = spline([p0, p0 + d * .24 + Z * -.12, p0 + d * .17 - Z * L * .5 + v * .10 * (rng.random() - .5) * 3, p0 + d * .10 - Z * L * .75 - v * .08, p0 + d * .19 - Z * L + v * .06], 9)
        r = np.linspace(.040, .004, 10); r[-1] = 0
        q = tube(C, r, 'root', 4, up=(1, 0, 0), lo=(3, None)); q.deco = None; m.add(q)
        k = 4; q2 = tube(spline([C[k], C[k] + v * .10 - Z * .08, C[k] + v * .13 - Z * .26], 5), [.018, .016, .013, .010, .007, 0], 'root', 3, up=(1, 0, 0), lo=None); m.add(q2)
    for i in range(7):      # ร่องอำพัน
        a = TAU * i / 7 + .2; n = A(math.cos(a), math.sin(a), -.15); c = A(math.cos(a) * .80, math.sin(a) * .66, -.24)
        dec.add('crack', c, n, Z, jag((-.22, .22), (.16, -.42), 90 + i, 10, .11, 3), .011, depth=.35)
    apply_decals(md, dec, ('stone',))
    return shift(md, -centroid(md))

ALL = dict(runeball=runeball, runewheel=runewheel, shardA=shardA, shardB=shardB, shardC=shardC, titanfist=titanfist, guardian=guardian, spikeA=spikeA, spikeB=spikeB, spikeC=spikeC, cliff=cliff)
# มุมภาพตรวจ: (az, el, az ด้านข้าง, el)
VIEWS = dict(runeball=(52, 30, 0, 4), runewheel=(62, 52, 90, 89), shardA=(30, 55, 0, 89), shardB=(30, 45, 0, 20), shardC=(40, 55, 0, 89), titanfist=(124, 28, 0, 3), guardian=(68, 12, 90, 3),
             spikeA=(68, 12, 0, 6), spikeB=(68, 14, 0, 6), spikeC=(32, 12, 0, 4), cliff=(60, 12, 0, 2))
CLOSE = dict(runeball=(70, 40), runewheel=(80, 60), shardA=(10, 70), shardB=(60, 50), shardC=(20, 75), titanfist=(125, 18), guardian=(90, 8), spikeA=(100, 14), spikeB=(80, 25), spikeC=(120, 14), cliff=(95, 24))
