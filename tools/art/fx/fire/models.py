# ของแข็งประจำธาตุไฟ 7 ชิ้น: รูปทรง + ลายตกแต่ง · ลายประจำตระกูล = เปลวปลายแหลมม้วนเข้า + จานอาทิตย์ · ผลึกแดงถ่านไฟ
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from fxkit import *
from fxkit import _loft
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
GOLD[:] = (.95, .55, .13)      # ทองของธาตุไฟ
def _gold(o):
    P = o.D['P']; d, tone = dimple(P, .06, 7); v = fbm(P, 7, 9); o.c[:] = GOLD * (.80 + .22 * tone + .2 * (v - .5))[:, None]; o.h = .0018 * d ** 2; o.r[:] = .30 + .08 * (v - .5); o.m[:] = 1
    o.put(o.D['w'] * .85, c=A(1., .72, .26), r=.23)
MATS['gold'] = _gold

# ---------- ลายกลาง ----------
def flame_outline(h=1., wd=1., n=5):      # เส้นขอบเปลว (u ข้าง, v สูง) ปลายม้วน + ลิ้นรอง
    a = spline([(-.30, 0), (-.47, .27), (-.33, .55), (-.05, .76), (.34, 1.0)], n)
    b = spline([(.34, 1.0), (.14, .80), (.07, .62), (.17, .47)], max(3, n - 2))
    c = spline([(.17, .47), (.36, .54), (.53, .72)], max(2, n - 3))
    d = spline([(.53, .72), (.48, .40), (.28, 0)], max(3, n - 1))
    return np.vstack([a, b[1:], c[1:], d[1:]]) * (wd, h)
FL = [spline([(-.30, 0), (-.47, .27), (-.33, .55), (-.05, .76), (.34, 1.0)], 12), spline([(.34, 1.0), (.10, .72), (.12, .50), (.34, .55), (.53, .74)], 12), spline([(.53, .74), (.48, .40), (.28, .04)], 10), spline([(-.02, .06), (-.20, .28), (-.04, .46), (.10, .34), (-.01, .25)], 14)]
def flames(uv, size, width):      # เส้นลายเปลว ณ จุด uv (ฐานที่ 0,0 สูง = size)
    k = np.zeros(len(uv))
    for c in FL: k = np.maximum(k, stroke(uv, c * size, width))
    return k
def sun(uv, R, width, rays=12, ray=.55, r0=1.25):      # จานอาทิตย์ + รัศมีปลายแหลม
    r = np.linalg.norm(uv, axis=1); a = np.arctan2(uv[:, 1], uv[:, 0]); k = ss(width * 1.3, width * .7, np.abs(r - R))
    f = np.abs(((a / TAU * rays) % 1) - .5) * 2; t = (r - R * r0) / (R * ray); tri = ss(.08, -.08, (1 - f) - (1 - np.clip(t, 0, 1)) * .55)
    return np.maximum(k, tri * (t > 0) * (t < 1))
def gold_star(c, R, fr_, rays, r0, r1, th, bev, lostep=1):
    pts = []
    for i in range(rays * 2):
        a = TAU * i / (rays * 2); r = r1 if i % 2 == 0 else r0; pts.append((r * math.cos(a), r * math.sin(a)))
    return slab(pts, th, bev, 'gold', (fr_, A(*c)), lostep=lostep)
def facing(n, up=(0, 0, 1)):      # กรอบ: แกน z ท้องถิ่น = n, y = up
    z = nrm(A(*n)); y = A(*up); y = y - z * (y @ z); y = nrm(y if np.linalg.norm(y) > 1e-6 else np.cross(z, X)); return np.stack([np.cross(y, z), y, z], 1)
def bead(P, r, cls='gold', seg=5, closed=False, **kw):      # เส้นขอบนูน (ท่อเล็ก)
    P = np.asarray(P, float)
    if closed: P = np.vstack([P, P[:1]])
    rr = np.full(len(P), r); rr[0] = rr[-1] = r * .55; kw.setdefault('lo', None)
    return tube(P, rr, cls, seg, **kw)
def flame_slab(base, up, normal, h, wd, th, cls='iron', trim=0, n=5, mirror=False, lostep=3, **kw):      # ใบเปลวตั้งบนผิว
    o = flame_outline(h, wd, n)
    if mirror: o = o * (-1, 1)
    z = nrm(A(*normal)); y = nrm(A(*up) - z * (A(*up) @ z)); R = np.stack([np.cross(y, z), y, z], 1); base = A(*base)
    parts = [slab(o, th, min(th * .3, wd * .05), cls, (R, base), lostep=lostep, **kw)]
    if trim:
        P = np.c_[inset(ccw(o), trim * 2.2), np.zeros(len(o))]; P = P[P[:, 1] > h * .02]; P = P[np.r_[0:len(P) - 1:2, len(P) - 1]]
        for s in (1, -1): parts.append(bead(P @ R.T + base + z * s * th * .48, trim, seg=4))
    return parts

# ================= 1 ลูกแกนอาทิตย์ =================
def suncore():
    from scipy.spatial import SphericalVoronoi
    md = Model('suncore', (6000, 1500), boost=2.3); R0, R1 = .252, .188
    core = md.piece('core')
    for lod, sub in ((0, 4), (1, 3)):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); V = np.array([v.co[:] for v in b.verts]); F = np.array([[v.index for v in f.verts] for f in b.faces]); b.free()
        e, _ = cells(V * .19, 14, 2); V = V * (.166 + .016 * ss(0, .5, e) + .008 * (ns(V, 3.0, 1) - .5))[:, None]
        if lod == 0: p = Part(V, F, 'magma', sharp=60)
        else: p.lo = (V, F)
    core.add(p)
    rng = np.random.default_rng(12)
    seeds = nrm(np.array([(math.cos(a) * .82, math.sin(a) * .82, .57) for a in TAU * np.arange(4) / 4 + .3] + [(math.cos(a) * .82, math.sin(a) * .82, -.57) for a in TAU * np.arange(4) / 4 + 1.08]) + rng.normal(0, .16, (8, 3)))
    sv = SphericalVoronoi(seeds); sv.sort_vertices_of_regions()
    vd = sv.vertices; cnt = np.array([sum(i in r for r in sv.regions) for i in range(len(vd))]); tri_ = np.nonzero(cnt == 3)[0]
    S0 = vd[tri_[np.argmax(vd[tri_] @ nrm(A(.35, .75, .55)))]]      # กลางตราอาทิตย์ = จุดที่ 3 แผ่นมาชนกัน
    su = nrm(np.cross(Z, S0)); sv_ = np.cross(S0, su)
    def emblem(o, pi):
        P = o.D['P']; r = np.linalg.norm(P, axis=1); d = P / r[:, None]; out = ss(.1, .45, (nrm(o.D['N']) * d).sum(1)); inn = ss(-.1, -.45, (o.D['N'] * d).sum(1))
        c = d @ S0; ang = np.arccos(np.clip(c, -1, 1)); a = np.arctan2(d @ sv_, d @ su); uv = np.stack([np.cos(a), np.sin(a)], 1) * (ang * R0)[:, None]
        q = np.linalg.norm(uv, axis=1); th = np.arctan2(uv[:, 1], uv[:, 0]); crisp = lambda dist, half: ss(half + .0007, half - .0007, dist)      # เส้นคม
        ray = (q - .112) / .058; side_ = np.abs(((th / TAU * 14) % 1) - .5) * TAU / 14 * q; rays = crisp(side_, .0085 * np.clip(1 - ray, 0, 1)) * (ray > 0) * (ray < 1)
        k = np.maximum(np.maximum(crisp(np.abs(q - .100), .0032), crisp(np.abs(q - .074), .0018)), rays)
        FN, FC = FNs[pi], FCs[pi]; o.h = o.h * (1 - .65 * out); t = np.sort(np.maximum(d @ FN.T, .2) / FC, axis=1); ridge = ss(.012, .003, t[:, -1] - t[:, -2]); o.put(ridge * out, c=BASALT * 3.4, r=.6)
        for i_, line, fork in cracks:
            if i_ != pi: continue
            for ln_, wd, t0 in ((line, .0058, 0.), (fork, .0038, .45)):
                dist, at = crack_dist(d, ln_); w_ = wd * (1 - .75 * at) * (1 - t0 * .4); o.groove(ss(w_ * 2.1, w_ * .9, dist) * out, .004); o.glow(ss(w_, w_ * .45, dist) * out, .62 - .3 * at - .2 * t0)
        o.gold(k * out * ss(.21, .23, r), .0015)
        # ด้านในแผ่น: หินหลอมแตกเรือง · ผนังรอยแยก: ไล่ความร้อนจากในออกนอก
        e, _ = cells(P, 17, 8); vein = ss(.22, .03, e); o.put(inn * (r < .225), c=heat(.16 + .55 * vein), g=.30 + .6 * vein, r=.6, m=0)
        side = (1 - inn) * (1 - out) * ss(.236, .196, r); o.put(side, c=heat(.2 + .55 * ss(.225, .19, r)), g=np.clip(.2 + .8 * ss(.228, .19, r), 0, 1), m=0)
    gr = np.random.default_rng(3); cens = nrm(np.array([vd[g].mean(0) for g in sv.regions]))
    # ระดับความสูงของแต่ละแผ่น: แผ่นติดกันต่างกัน 1.7 ซม. ขึ้นไป
    adj = [[j for j, h in enumerate(sv.regions) if j != i and len(set(g) & set(h)) >= 2] for i, g in enumerate(sv.regions)]; level = [None] * 8
    for i in sorted(range(8), key=lambda i: -len(adj[i])):
        used = [level[j] for j in adj[i] if level[j] is not None]; free = [l for l in (0, 1, 2) if l not in used]; level[i] = free[0] if free else min((0, 1, 2), key=used.count)
    top = [R0 - .018 * l for l in level]
    FNs, FCs = [], []      # ระนาบสกัด 6-7 หน้าต่อแผ่น
    for i in range(8):
        cen = cens[i]; u = nrm(np.cross(cen, A(.3, .5, .8))); v = np.cross(cen, u); n = [cen]; c = [top[i] - .004]; a0 = gr.random() * TAU; m = 5 + i % 2
        for k in range(m):
            a = a0 + TAU * (k + .35 * (gr.random() - .5)) / m; d = nrm(cen + (u * math.cos(a) + v * math.sin(a)) * .46); nn = nrm(d + gr.normal(0, .13, 3)); n.append(nn); c.append((top[i] - .008 - .008 * gr.random()) * (d @ nn))
        FNs.append(np.array(n)); FCs.append(np.array(c))
    # รอยแตกแขนง: เส้นหยักจากขอบแผ่นเข้าหากลาง (วาดเรือง)
    cracks = []
    for i, reg in enumerate(sv.regions):
        cen = cens[i]
        for k in gr.choice(len(reg), 2, replace=False):
            p0 = nrm(vd[reg[k]] * .5 + vd[reg[(k + 1) % len(reg)]] * .5); side = nrm(np.cross(cen, p0)); line = [p0]
            for t in (.14, .28, .41, .52, .62): line.append(nrm(p0 * (1 - t) + cen * t + side * .07 * (gr.random() - .5) * 2))
            fork = [line[2], nrm(line[3] + side * .13), nrm(line[4] + side * .2)]
            cracks.append((i, np.array(line), np.array(fork)))
    def crack_dist(d, line):      # ระยะ (ม.) ถึงเส้นบนทรงกลม และตำแหน่งตามเส้น 0..1
        best = np.full(len(d), 9.); at = np.zeros(len(d))
        for k, (a_, b_) in enumerate(zip(line[:-1], line[1:])):
            ab = b_ - a_; t = np.clip((d - a_) @ ab / (ab @ ab), 0, 1); q = np.linalg.norm(d - a_ - t[:, None] * ab, axis=1) * R0; m = q < best; best[m] = q[m]; at[m] = (k + t[m]) / (len(line) - 1)
        return best, at
    plates = []
    for i, reg in enumerate(sv.regions):
        cen = nrm(vd[reg].mean(0))
        def boundary(k):
            pts = []
            for j in range(len(reg)):
                a, b = reg[j], reg[(j + 1) % len(reg)]; lo_, hi_ = min(a, b), max(a, b); va, vb = vd[lo_], vd[hi_]; side = nrm(np.cross(va, vb)); L = np.arccos(np.clip(va @ vb, -1, 1)); m = max(1, int(round(L / k)))
                seg = [nrm(va + (vb - va) * t + side * (0 if t == 0 else .075 * (hsh(lo_, hi_, int(t * 97)) - .5) * min(1, 4 * t * (1 - t) + .4))) for t in np.arange(m + 1) / m]
                seg = seg if a == lo_ else seg[::-1]; pts += seg[:-1]
            pts = np.array(pts); gap = (.0075 + .009 * ns(pts * .25, 34, 9))[:, None] / R0      # ครึ่งความกว้างร่อง
            tang = nrm(cen - pts * (pts @ cen)[:, None]); return nrm(pts + tang * gap)
        def shell(k, detail):
            B = boundary(k); m = len(B)
            def ring(t, rad):
                d = nrm(cen[None] * (1 - t) + B * t); rr = rad(d) if callable(rad) else rad; return d * np.broadcast_to(rr, (m,))[:, None]
            ro = lambda d: np.minimum(top[i], (FCs[i] / np.maximum(d @ FNs[i].T, .2)).min(-1))
            chip = .006 + .012 * np.array([hsh(*np.round(q * 40)) for q in B])
            if detail:
                rings = [cen[None] * ro(cen[None])[0], ring(.2, ro), ring(.4, ro), ring(.6, ro), ring(.77, ro), ring(.91, ro), ring(1., ro(B) - chip), ring(1., R1 + .008), ring(.92, R1), ring(.5, R1), cen[None] * R1]
                W = [0, 0, 0, 0, 0, .5, 1, .6, .2, 0, 0]
            else:
                rings = [cen[None] * ro(cen[None])[0], ring(.6, ro), ring(1., ro(B) - .008), ring(1., R1), ring(.6, R1), cen[None] * R1]; W = [0, 0, .8, .2, 0, 0]
            return rings, W
        rings, W = shell(.155, True); p = loft(rings, 'basalt', w=[A(v) for v in W], lo=None, deco=lambda o, pi=i: emblem(o, pi), sharp=24)
        lr, _ = shell(.5, False); lv, lf = _loft(lr, True); p.lo = (lv, outward(lv, lf))
        origin = p.V.mean(0); plates.append((cen, origin, p))
    plates.sort(key=lambda q: (-q[0][2], math.atan2(q[0][1], q[0][0])))
    for i, (_, o, p) in enumerate(plates): md.piece(f's{i + 1}', o).add(p)
    return md

# ================= 2 จักรสุริยะ =================
def sunwheel():
    md = Model('sunwheel', (6000, 1500), boost=1.1); body = md.piece(''); hub = md.piece('hub')
    def rim_deco(o):
        P = o.D['P']; r = np.hypot(P[:, 0], P[:, 1]); a = np.arctan2(P[:, 1], P[:, 0]); top = ss(.6, .9, np.abs(o.D['N'][:, 2])); n = 16
        u = (((a / TAU * n) % 1) - .5) * TAU / n * r; 
        k = flames(np.stack([(r - .333), u + .045], 1) * (1, 1), .085, .0036); o.gold(k * top, .0025); o.groove(ss(.0022, .001, np.abs(r - .312)) * top + ss(.0022, .001, np.abs(r - .354)) * top, .002)
    prof = [(.296, -.016), (.304, -.028), (.358, -.028), (.368, -.016), (.368, .016), (.358, .028), (.304, .028), (.296, .016)]
    body.add(revolve(prof, 44, 'iron', lo=18, w=[1, 1, 1, 1, 1, 1, 1, 1], deco=rim_deco, sharp=40))
    for s in (1, -1):
        for rr, t in ((.362, .0085), (.302, .0065)):
            body.add(revolve([(rr - t, s * .026), (rr, s * (.026 + t * .9)), (rr + t, s * .026), (rr, s * .020)], 36, 'gold', lo=0, sharp=60))
    # ใบมีดเปลว 8 ใบ กวาดทวนเข็ม: คมนอกโค้งเรือง ผิวเว้า สันหลัง
    ang = lambda r, a: A(r * math.cos(a), r * math.sin(a), 0)
    for i in range(8):
        a0 = TAU * i / 8
        lead = bez([ang(.350, a0), ang(.455, a0 + .04), ang(.515, a0 + .42), ang(.497, a0 + .98)], 12)
        back = bez([ang(.350, a0 + .56), ang(.388, a0 + .72), ang(.405, a0 + .93), ang(.497, a0 + .98)], 12)
        def blade(step, pick):
            rings, e, w = [], [], []
            for j in range(0, 13, step):
                L, T = lead[j], back[j]; t = j / 12; h = .022 * (1 - t) ** .5 + .002
                if j == 12: rings.append(L[None]); e.append(A(.92)); w.append(A(0.)); continue
                sec = [(0, 0), (.30, .28), (.70, 1.), (1., .55), (1., -.55), (.70, -1.), (.30, -.28)]
                q = np.array([L + (T - L) * u + Z * h * v for u, v in sec]); ev = A(.92, .10, 0, 0, 0, 0, .10); wv = A(0, 0, .5, .2, .2, .5, 0)
                if pick is not None: q, ev, wv = q[pick], ev[pick], wv[pick]
                rings.append(q); e.append(ev); w.append(wv)
            return rings, e, w
        rings, e, w = blade(1, None); p = loft(rings, 'iron', e=e, w=w, lo=None, sharp=40)
        lr, _, _ = blade(3, [0, 2, 3, 4, 5]); lv, lf = _loft(lr, True); p.lo = (lv, outward(lv, lf))
        def bdeco(o, a0=a0):
            P = o.D['P']; top = ss(.5, .85, np.abs(o.D['N'][:, 2])); d = seg_dist(P[:, :2], (lead[:-1] * .36 + back[:-1] * .64)[:, :2]); o.gold(ss(.0050, .0030, d) * top * ss(.49, .46, np.hypot(P[:, 0], P[:, 1])), .002)
        p.deco = bdeco; body.add(p)
        # ลิ้นเปลวเล็กม้วนเข้า ระหว่างใบ
        a = a0 + .68; body.add(flame_slab(ang(.362, a + .02), ang(.45, a + .25) - ang(.362, a), Z, .075, .048, .016, 'iron', n=4))
    # ซี่โค้ง 4 ซี่
    for i in range(4):
        a0 = TAU * i / 4 + .2
        C = bez([ang(.092, a0), ang(.19, a0 + .05), ang(.21, a0 + .55), ang(.302, a0 + .62)], 14); T = nrm(np.gradient(C, axis=0)); N = np.cross(Z, T)
        def spoke(step, pick):
            rings = []
            for j in range(0, 15, step):
                t = j / 14; wd = .026 - .012 * math.sin(math.pi * t) + .008 * t; h = .019 - .004 * math.sin(math.pi * t)
                sec = [(-1, -.4), (-1, .4), (-.45, 1), (.45, 1), (1, .4), (1, -.4), (.45, -1), (-.45, -1)]
                q = np.array([C[j] + N[j] * wd * u + Z * h * v for u, v in sec]); rings.append(q if pick is None else q[pick])
            return rings
        p = loft(spoke(1, None), 'iron', w=A(1, 1, 1, 1, 1, 1, 1, 1) * A(.8, .8, .6, .6, .8, .8, .6, .6), lo=None, sharp=40)
        lv, lf = _loft(spoke(7, [0, 2, 3, 5]), True); p.lo = (lv, outward(lv, lf))
        def sdeco(o, C=C):
            P = o.D['P']; top = ss(.6, .9, np.abs(o.D['N'][:, 2])); o.glow(ss(.0045, .0022, seg_dist(P[:, :2], C[2:-2, :2])) * top, .55)
        p.deco = sdeco; body.add(p)
    # ดุม: จานอาทิตย์ 8 แฉก + ผลึกถ่านไฟ (สองหน้า)
    def hdeco(o):
        P = o.D['P']; r = np.hypot(P[:, 0], P[:, 1]); top = ss(.6, .9, np.abs(o.D['N'][:, 2])); o.gold(ss(.003, .0018, np.abs(r - .068)) * top, .002); o.glow(ss(.0032, .0016, np.abs(r - .048)) * top, .5)
    hub.add(revolve([(0, -.040), (.062, -.040), (.088, -.030), (.104, -.020), (.104, .020), (.088, .030), (.062, .040), (0, .040)], 32, 'iron', lo=10, w=[0, 1, 1, 1, 1, 1, 1, 0], deco=hdeco, sharp=40))
    for s in (1, -1):
        Rf = np.diag([1., s, s])
        hub.add(gold_star((0, 0, s * .040), 0, Rf, 8, .050, .122, .014, .0035))
        hub.add(revolve([(.030, s * .044), (.036, s * .062), (.046, s * .060), (.052, s * .044)][::s], 20, 'gold', lo=8, sharp=40))
        hub.add(gem((0, 0, s * .058), (0, 0, s), .031, .030))
    return md

# ================= 3 ลูกดอกถ่านไฟ =================
def ember():
    md = Model('ember', (1200, 300), boost=1.5); b = md.piece(''); rng = np.random.default_rng(4)
    def coal(o):
        P = o.D['P']; e, _ = cells(P, 30, 3); y = P[:, 1]
        vein = ss(.11, .02, e); o.glow(vein * .9, .26 + .46 * ss(-.05, .09, y)); o.h -= .002 * vein
        o.put(ss(.070, .120, y), c=heat(.55 + .5 * ss(.07, .125, y)), g=ss(.065, .11, y), m=0)
    st = [(-.070, .014), (-.052, .029), (-.022, .036), (.008, .035), (.040, .024), (.072, .013), (.100, .006)]
    def body(n, rows, jit):
        rings = []
        for k, (y, r) in enumerate(rows):
            a = np.arange(n) / n * TAU + (k % 2) * math.pi / n + .2; j = 1 + jit * (rng.random(n) - .5)
            rings.append(np.c_[r * j * np.cos(a), y + jit * .016 * (rng.random(n) - .5), r * j * np.sin(a)])
        return [A(0, -.086, 0)[None]] + rings + [A(0, .128, 0)[None]]
    p = loft(body(7, st, .42), 'basalt', w=None, lo=None, deco=coal, sharp=22); lv, lf = _loft(body(6, [st[1], st[3], st[5]], .2), True); p.lo = (lv, outward(lv, lf)); b.add(p)
    # ครีบเปลว 3 ใบ กวาดหลัง
    o = np.vstack([spline([(.030, .024), (.000, .040), (-.034, .051), (-.074, .057), (-.122, .054)], 9), spline([(-.122, .054), (-.096, .045), (-.082, .036), (-.090, .030)], 5)[1:], spline([(-.090, .032), (-.106, .030), (-.120, .037)], 3)[1:], spline([(-.120, .037), (-.098, .018), (-.062, .012)], 5)[1:]])
    for i in range(3):
        a = TAU * i / 3 + math.pi / 2; rad = A(math.cos(a), 0, math.sin(a)); Rf = np.stack([Y, rad, np.cross(Y, rad)], 1)
        def fin(q, rad=rad):
            P = q.D['P']; d = P[:, 0] * rad[0] + P[:, 2] * rad[2]; uv = np.stack([P[:, 1], d], 1); q.glow(stroke(uv, spline([(.014, .026), (-.030, .036), (-.080, .044), (-.108, .046)], 16), .0022), .55)
        ev = lambda P: np.clip((P[:, 0] * -1 - .085) / .05, 0, .55)
        b.add(slab(o, .0085, .0024, 'iron', (Rf, A(0, 0, 0)), lostep=3, deco=fin))
    return md

# ================= 4 ดาบประหาร: จันทร์เสี้ยวตกจากฟ้า (สมมาตร) จุดกำเนิด = จุดต่ำสุดของคม =================
def guillotine():
    md = Model('guillotine', (6000, 1500), boost=.66); b = md.piece(''); W = 1.5
    ze = lambda x: .74 * (np.abs(x) / W) ** 2.5      # คม: ปลายสองข้างกวาดออกและขึ้นถึง .74
    zt = lambda x: spline_top(np.abs(x))
    K = np.array([(0, 1.22), (.20, 1.20), (.42, 1.08), (.62, .86), (.82, .60), (1.02, .49), (1.22, .55), (1.38, .65), (1.5, .74)])
    spline_top = lambda ax: np.interp(ax, K[:, 0], K[:, 1])
    bev = lambda x: np.minimum(.30, (zt(x) - ze(x)) * .6)
    cz = .72
    def section(x, pick=None):
        a, t = ze(x), zt(x); hh = bev(x); u = abs(x) / W; k = 1 - .62 * ss(.45, 1., u); m = min(.035, (t - a - hh) * .4)
        sec = [(0, a), (.022, a + hh * .50), (.082, a + hh), (.074, a + hh + m * .5), (.074, t - m), (.046, t), (-.046, t), (-.074, t - m), (-.074, a + hh + m * .5), (-.082, a + hh), (-.022, a + hh * .50)]
        q = np.array([(x, y * k, z) for y, z in sec]); return q if pick is None else q[pick]
    xs = W * np.sin(np.linspace(-math.pi / 2, math.pi / 2, 35))[1:-1] * .5 + .5 * np.linspace(-W, W, 35)[1:-1]
    E = A(1, .2, 0, 0, 0, 0, 0, 0, 0, 0, .2); Wv = A(0, 0, 1, .2, .3, 1, 1, .3, .2, 1, 0)
    rings = [A(-W, 0, .74)[None]] + [section(x) for x in xs] + [A(W, 0, .74)[None]]
    def body(o):
        P = o.D['P']; x, z = P[:, 0], P[:, 2]; ax = np.abs(x); face = ss(.6, .9, np.abs(o.D['N'][:, 1])); a = ze(x); hh = bev(x); gl = a + hh; top = zt(x)
        uv = np.stack([x, z - cz], 1); r = np.linalg.norm(uv, axis=1); th = np.arctan2(uv[:, 1], uv[:, 0]); inb = face * ss(.035, .05, z - gl) * ss(.07, .09, top - z)
        ray = ss(.05, .03, np.abs(((th / TAU * 24) % 1) - .5)) * ss(.42, .44, r) * ss(.72, .66, r); o.groove(ray * inb * ss(.82, .74, ax), .005)
        k = flames(np.stack([ax - .60, z - (.42 + .0 * ax)], 1), .34, .010); o.gold(k * inb, .003)
        o.gold(ss(.0065, .0045, np.abs(z - (gl + .045))) * face * ss(1.34, 1.28, ax), .003)
        edge = z - a; wave = (.062 + .022 * ns(P * (1, .2, .2), 7, 3) + .014 * np.abs(np.sin(x * 12))) * (1 - .35 * ss(1.0, 1.45, ax))
        k = ss(wave + .010, wave - .016, edge); o.put(k, c=heat(1.05 - edge / wave * .75), g=np.clip(1.15 - edge / wave * .65, 0, 1), r=.4, m=0)
        o.put(ss(.006, .003, np.abs(edge - wave - .03)) * face, c=heat(.4), g=.6)
        tip = ss(1.30, 1.50, ax); o.put(tip, c=heat(.3 + .6 * tip), g=tip, m=1 - tip)
    p = loft(rings, 'iron', e=[A(.9)] + [E] * len(xs) + [A(.9)], w=[A(0)] + [Wv] * len(xs) + [A(0)], lo=None, deco=body, sharp=38)
    lr = [rings[0]] + [section(x, [0, 2, 5, 6, 9]) for x in (-1.34, -1.1, -.85, -.62, -.4, -.2, 0, .2, .4, .62, .85, 1.1, 1.34)] + [rings[-1]]; lv, lf = _loft(lr, True); p.lo = (lv, outward(lv, lf)); b.add(p)
    # สันหลังดาบ
    def bar(xx, pick):
        rings = []
        for i, x in enumerate(xx):
            c = zt(x) - .005; k = .6 if i in (0, len(xx) - 1) else 1
            sec = [(-.095, -.04), (-.105, .0), (-.085, .042), (-.05, .056), (.05, .056), (.085, .042), (.105, .0), (.095, -.04), (.07, -.056), (-.07, -.056)]
            q = np.array([(x, y * k, c + z * k) for y, z in sec]); rings.append(q if pick is None else q[pick])
        return rings
    def bdeco(o):
        P = o.D['P']; z = P[:, 2] - zt(P[:, 0]); face = ss(.5, .8, np.abs(o.D['N'][:, 1])); o.gold(ss(.008, .005, np.abs(z)) * face, .004)
    p = loft(bar((-.80, -.72, -.62, -.52, -.42, -.31, -.20, -.10, 0, .10, .20, .31, .42, .52, .62, .72, .80), None), 'iron', w=A(.4, .9, .9, .9, .9, .9, .9, .4, 0, 0), lo=None, deco=bdeco, sharp=40); lv, lf = _loft(bar((-.80, -.42, 0, .42, .80), [0, 2, 4, 5, 7]), True); p.lo = (lv, outward(lv, lf)); b.add(p)
    for x in (.14, .40, .66):
        for sx in (-1, 1):
            for s in (1, -1): b.add(rivet((sx * x, s * .103, zt(x) - .005), (0, s, 0), .022, 'gold'))
    # หงอนเปลว 5 อัน สูงขึ้นเข้าหากลาง
    def crest(o):
        P = o.D['P']; x = P[:, 0]; h = P[:, 2] - zt(x); face = ss(.6, .9, np.abs(o.D['N'][:, 1])); t = ss(.22, .55, h); o.put(t, c=heat(.12 + .6 * t), g=t * .85, m=1 - t)
    half = spline([(.17, 0), (.21, .14), (.155, .23), (.20, .36), (.19, .41)], 10); half2 = spline([(.19, .41), (.085, .32), (.075, .43), (0, .62)], 10)
    o = np.vstack([half, half2[1:], half2[::-1][1:] * (-1, 1), half[::-1][1:] * (-1, 1)])
    Rf = np.stack([X, Z, -Y], 1)
    def stand(o2, x, lean, th):
        base = A(x, 0, zt(x) + .01); R = rotm((0, 1, 0), lean) @ Rf
        b.add(slab(o2, th, .022, 'iron', (R, base), lostep=3, deco=crest))
        P = np.c_[inset(ccw(o2), .032), np.zeros(len(o2))]; P = P[P[:, 1] > .035]
        cut = int(P[:, 1].argmax())      # เส้นทองแยกสองข้างจากยอด
        tail_ = P[cut:].copy(); tail_[0] += (tail_[1] - tail_[0]) * .12      # ปลายเส้นสองข้างไม่ซ้อนระนาบกันที่ยอด
        for seg_ in (P[:cut + 1], tail_):
            seg_ = seg_[np.r_[0:len(seg_) - 1:3, len(seg_) - 1]]
            for k in (1, -1): b.add(bead(seg_ @ R.T + base + Y * k * th * .5, .011, seg=4))
    stand(o, 0, 0, .10)
    for x, hh, wd, lean in ((.33, .46, .34, .14), (.62, .34, .27, .34)):
        fo = flame_outline(hh, wd, 6)
        for sx in (1, -1): stand(fo * (sx, 1), sx * x, sx * lean, .085 if x < .5 else .066)
    # ห่วงโซ่เล็กแนบสัน
    for sx in (-1, 1):
        c = A(sx * .79, 0, zt(.79) + .085)
        b.add(revolve([(.036, 0), (.054, -.018), (.072, 0), (.054, .018)], 14, 'iron', (facing((0, 1, 0)), c), lo=8, w=[0, 1, 0, 1], sharp=55))
    # อาทิตย์ทองใหญ่ สองหน้า
    for s in (1, -1):
        c = A(0, s * .082, cz); Rf2 = facing((0, s, 0))
        b.add(gold_star(c, 0, Rf2, 16, .24, .40, .030, .008))
        b.add(revolve([(0, -.02), (.255, -.012), (.255, .026), (.21, .048), (0, .048)], 28, 'iron', (Rf2, c), lo=10, w=[0, 1, 1, 1, 0], sharp=40))
        b.add(revolve([(.165, .044), (.182, .072), (.212, .068), (.225, .040)], 28, 'gold', (Rf2, c), lo=10, sharp=45))
        b.add(gold_star(c + A(0, s * .055, 0), 0, Rf2, 8, .085, .155, .018, .004))
        b.add(gem(c + A(0, s * .072, 0), (0, s, 0), .085, .065))
        for k in (-1, 1): b.add(bead([(k * t, s * .086 * (1 - .62 * ss(.45, 1., t / W)) , ze(t) + bev(t) + .004) for t in np.linspace(.04, 1.30, 16)], .012, seg=4))
    return md

# ================= 5 ปืนใหญ่มังกร =================
def dragoncannon():
    md = Model('dragoncannon', (6000, 1500), boost=1.35); HINGE = A(0, -.17, -.035); h = md.piece(''); j = md.piece('jaw', HINGE)
    #      y     w    top   lip   palate
    K = [(-.27, .150, .175, -.010, .045), (-.17, .200, .210, -.020, .052), (-.04, .222, .232, -.022, .060), (.07, .215, .228, -.022, .060), (.15, .150, .160, -.020, .052), (.27, .116, .128, -.016, .052), (.40, .112, .118, -.012, .050), (.50, .136, .150, -.008, .054), (.60, .132, .158, -.004, .054), (.68, .100, .112, .004, .050), (.725, .055, .066, .018, .040)]
    K = np.array(K); col = lambda y, i: np.interp(y, K[:, 0], K[:, i])
    def upper(ys, pick=None):
        rings = []
        for y in ys:
            w, T, L, P = (col(y, i) for i in (1, 2, 3, 4))
            half = [(0, T), (.34 * w, T * .97), (.55 * w, T * .80), (.88 * w, T * .66), (1.0 * w, T * .30), (.90 * w, L + .030), (1.0 * w, L + .012), (.95 * w, L), (.74 * w, L + .004), (.56 * w, P), (0, P + .014)]
            ring = [(x, y, z) for x, z in half] + [(-x, y, z) for x, z in half[-2:0:-1]]; r = np.array(ring); rings.append(r if pick is None else r[pick])
        return rings
    def skin(o):
        P = o.D['P']; x, y, z = P[:, 0], P[:, 1], P[:, 2]; ax = np.abs(x); N = o.D['N']; T = col(y, 2); Pz = col(y, 4); L = col(y, 3); w = col(y, 1)
        inner = ss(.015, .004, z - Pz - .012) * (ax < w * .78) * ss(.05, -.2, N[:, 2]) * ss(-.3, -.26, y)
        # เพดานปาก: สันขวางร้อนแดง
        rib = np.abs(((y / .055) % 1) - .5) * 2; o.put(inner, c=heat(.12 + .28 * ss(.35, .0, y) + .12 * (rib > .6)), g=np.clip(.22 + .55 * ss(.3, -.15, y), 0, 1), r=.45, m=0); o.h += inner * .007 * ss(.3, .9, rib)
        out = 1 - inner
        side = ss(.35, .7, np.abs(N[:, 0])) * out
        k = flames(np.stack([z - .07, .10 - y], 1), .25, .0062); o.gold(k * side * ss(.11, .09, y), .003)
        uvs = np.stack([y, z], 1); o.glow(stroke(uvs, spline([(.17, .030), (.28, .052), (.40, .040), (.52, .066), (.60, .052)], 24), .0038) * side, .5)
        o.gold(ss(.0065, .004, np.abs(z - L - .022)) * side * ss(-.2, -.15, y), .003)
        top = ss(.5, .8, N[:, 2]) * out
        o.gold(ss(.0058, .0035, np.abs(ax - w * .20)) * top * ss(.18, .22, y) * ss(.66, .62, y), .003)
        for yy in (.24, .31, .38, .45): o.groove(ss(.006, .003, np.abs(y - yy - ax * .35)) * top * (ax < w * .7), .005)
    ys = [-.27, -.20, -.12, -.04, .03, .08, .12, .17, .24, .32, .40, .47, .54, .61, .665, .70, .725]
    p = loft(upper(ys), 'iron', w=None, lo=None, deco=skin, sharp=36)
    p.w = np.zeros(len(p.V)); 
    for i, v in enumerate(p.V): p.w[i] = 0
    pick = [0, 3, 4, 7, 9, 10, 11, 13, 16, 17]; lv, lf = _loft(upper([-.27, -.11, .07, .15, .34, .55, .68, .725], pick), True); p.lo = (lv, outward(lv, lf)); h.add(p)
    # ---- ขากรรไกรล่าง ----
    J = np.array([(-.185, .120, -.075), (-.14, .150, -.150), (-.05, .172, -.175), (.08, .150, -.150), (.20, .100, -.128), (.34, .088, -.112), (.48, .096, -.108), (.58, .086, -.102), (.645, .055, -.080)])
    jc = lambda y, i: np.interp(y, J[:, 0], J[:, i])
    def lower(ys, pick=None):
        rings = []
        for y in ys:
            w, B = jc(y, 1), jc(y, 2); L = -.040 - (.0 if y > -.12 else .015); F = -.070 if y > -.14 else -.062
            half = [(0, F), (.50 * w, F - .004), (.74 * w, L - .002), (.90 * w, L + .002), (w, L - .014), (.97 * w, B * .62), (.62 * w, B * .94), (0, B)]
            ring = [(x, y, z) for x, z in half] + [(-x, y, z) for x, z in half[-2:0:-1]]; r = np.array(ring); rings.append(r if pick is None else r[pick])
        return rings
    def jskin(o):
        P = o.D['P']; x, y, z = P[:, 0], P[:, 1], P[:, 2]; ax = np.abs(x); N = o.D['N']; w = jc(y, 1)
        inner = ss(-.2, .25, N[:, 2]) * ss(-.085, -.072, z) * (ax < w * .8)
        rib = np.abs(((y / .06) % 1) - .5) * 2; o.put(inner, c=heat(.14 + .3 * ss(.35, -.05, y)), g=np.clip(.2 + .55 * ss(.35, -.1, y), 0, 1), r=.45, m=0); o.h += inner * .005 * ss(.3, .9, rib)
        side = ss(.4, .7, np.abs(N[:, 0])) * (1 - inner); o.gold(ss(.0058, .0035, np.abs(z - (-.063 - .012 * np.sin(y * 17)))) * side * ss(-.14, -.1, y), .003)
        o.gold(flames(np.stack([z + .115, -.02 - y], 1) * (1, 1), .13, .0046) * side, .003)
        bot = ss(-.5, -.8, N[:, 2])
        for yy in (-.04, .06, .16, .26, .36, .46): o.groove(ss(.006, .003, np.abs(y - yy + ax * .5)) * bot, .006)
    p = loft(lower([-.185, -.165, -.13, -.06, .01, .08, .16, .24, .33, .42, .50, .575, .62, .645]), 'iron', lo=None, deco=jskin, sharp=36)
    lv, lf = _loft(lower([-.185, -.09, .08, .24, .48, .645], [0, 2, 3, 4, 6, 7, 8, 10, 11, 12]), True); p.lo = (lv, outward(lv, lf)); j.add(p)
    # ลิ้นเปลว
    tong = [(0, -.14), (.050, -.06), (.040, .08), (.060, .17), (.022, .27), (.040, .36), (-.004, .43), (.002, .32), (-.045, .20), (-.035, .06), (-.050, -.06)]
    def tdeco(o): P = o.D['P']; o.put(np.ones(o.n), c=heat(.22 + .25 * ss(.3, -.1, P[:, 1])), g=.45, m=0); o.glow(stroke(P[:, :2], spline([(0, -.12), (.008, .05), (-.012, .22), (.004, .36)], 20), .007), .75)
    j.add(slab([(x, y) for x, y in tong], .014, .004, 'iron', (np.eye(3), A(0, 0, -.064)), lostep=2, deco=tdeco))
    # ---- เขี้ยวทอง ----
    for s in (1, -1):
        for y, ln, lay in ((.655, .125, 1), (.570, .058, 1), (.455, .085, 1), (.335, .048, 1), (.215, .070, 1), (.120, .040, 0)):
            w, L = col(y, 1), col(y, 3); x = .905 * w; h.add(spike((s * x, y, L + .012), (s * (x + .010), y - ln * .22, L - ln), .017 if lay else .012, 'gold', bend=(s * .006, .010, 0), seg=4, n=3, lo=(3, (0, 1, 3)) if lay else None))
        for y, ln in ((.595, .080), (.40, .055), (.27, .038), (.14, .046)):
            x = .66 * jc(y, 1); j.add(spike((s * x, y, -.052), (s * (x - .006), y - ln * .15, -.048 + ln), .0135, 'gold', bend=(0, .008, 0), seg=4, n=3, lo=(3, (0, 1, 3)) if ln > .045 else None))
    # คอเรือง + ลิ้นไก่
    h.add(revolve([(0, -.04), (.135, -.02), (.11, .012), (.06, .02), (0, .022)], 16, 'hot', (facing((0, 1, 0)), A(0, -.262, -.012)), lo=8, e=[.2, .0, .35, .7, 1.], sharp=60))
    # ---- คิ้ว ตา แผ่นเกราะ เขา ----
    for s in (1, -1):
        C = spline([(s * .060, .185, .150), (s * .150, .140, .196), (s * .214, .030, .212), (s * .235, -.085, .222), (s * .280, -.21, .275)], 12)
        h.add(tube(C, [.022, .040, .052, .057, .058, .056, .052, .046, .040, .030, .022, .011, 0], 'iron', 6, .62, w=[.2, .4, .6, .6, .7, .7, .7, .7, .8, .8, .8, .8, .8], lo=(4, range(0, 6, 2))))
        h.add(bead(C[1:-3] + A(s * .012, .004, .028), .0095, seg=4, lo=(3, (0, 1, 3))))
        ec = A(s * .166, .100, .128); n = nrm(A(s * .86, .46, .10))
        h.add(revolve([(0, -.02), (.036, -.006), (.028, .014), (0, .024)], 10, 'hot', (facing(n) @ np.diag([1.45, .72, 1.]), ec), lo=6, e=[0, .2, .7, 1], sharp=50))
        h.add(bead([ec + facing(n) @ A(.064 * math.cos(a), .033 * math.sin(a), .006) for a in np.linspace(0, TAU, 9)], .0085, 'iron', seg=4, lo=None))
        # เขาหลักกวาดหลัง
        C = bez([(s * .120, -.10, .185), (s * .24, -.27, .345), (s * .25, -.50, .300), (s * .215, -.650, .440)], 14)
        r = np.array([.062 * (1 - t) ** .8 * (1 + .10 * math.cos(t * 44)) for t in np.linspace(0, 1, 15)]); r[-1] = 0
        def horn(o, C=C):
            P = o.D['P']; tip = ss(-.52, -.66, P[:, 1]); o.put(tip, c=heat(.2 + .5 * tip), g=tip * .7, m=1 - tip)
        h.add(tube(C, r, 'iron', 8, .85, w=np.clip(.5 * np.cos(np.linspace(0, 1, 15) * 44), 0, 1), lo=(3, range(0, 8, 2)), deco=horn, sharp=45))
        h.add(revolve([(.062, -.018), (.078, -.006), (.078, .012), (.060, .024)], 10, 'gold', (facing(C[3] - C[1]), C[2]), lo=8, sharp=45))
        C2 = bez([(s * .16, -.14, .075), (s * .30, -.28, .07), (s * .31, -.45, .12)], 9)
        h.add(tube(C2, .036 * (1 - np.linspace(0, 1, 10) ** 1.4), 'iron', 6, .7, lo=(3, range(0, 6, 2))))
        # แผ่นแก้มลายเปลว
        h.add(flame_slab((s * .205, .035, .050), (s * .12, -1, .28), (s, .12, .05), .29, .125, .026, 'iron', trim=.007, mirror=(s < 0), n=4))
        # รูจมูก
        h.add(revolve([(.012, -.006), (.020, .020), (.034, .016), (.040, -.010)], 10, 'iron', (facing((s * .45, .55, .70)), A(s * .070, .625, .118)), lo=6, w=[0, 1, 1, 0], sharp=45))
        h.add(revolve([(0, -.004), (.014, 0), (0, .006)], 8, 'hot', (facing((s * .45, .55, .70)), A(s * .070, .625, .120)), lo=0, e=[.3, .3, .5]))
    # สันหน้าผาก: แผ่นเกล็ดซ้อน + เขาจมูก
    for y, z, ln, wd in ((-.04, .232, .22, .095), (-.14, .212, .22, .09), (.06, .230, .19, .085)):
        o = [(0, ln * .5), (wd * .55, ln * .16), (wd * .42, -ln * .30), (wd * .12, -ln * .24), (0, -ln * .5), (-wd * .12, -ln * .24), (-wd * .42, -ln * .30), (-wd * .55, ln * .16)]
        a = -.20 if y < -.1 else (-.08 if y < 0 else .12); Rf = rotm((1, 0, 0), a)
        h.add(slab([(x, -v) for x, v in o], .026, .008, 'iron', (Rf, A(0, y, z + .006)), dome=.012, lostep=2))
    for y, ln in ((.625, .145), (.245, .095), (.35, .07)):
        h.add(spike((0, y, col(y, 2) - .008), (0, y - ln * .75, col(y, 2) + ln), ln * .24, 'gold' if y > .5 else 'iron', bend=(0, .02, .012), seg=6, n=4))
    # ---- ปลอกปืนใหญ่ ----
    def collar(o):
        P = o.D['P']; y = P[:, 1]; a = np.arctan2(P[:, 2] - .045, P[:, 0]); r = np.hypot(P[:, 0], P[:, 2] - .045)
        mid = ss(-.53, -.515, y) * ss(-.405, -.42, y)
        u = (((a / TAU * 8) % 1) - .5) * TAU / 8 * .17; o.gold(flames(np.stack([u, y + .525], 1), .11, .0048) * mid * (r > .15), .003)
        for yy in (-.585, -.375): o.groove(ss(.004, .002, np.abs(y - yy)) * (r > .19), .004)
        o.put(ss(.155, .12, r) * ss(-.60, -.63, y), c=heat(.3 + .5 * ss(.12, .0, r)), g=np.clip(.35 + .5 * ss(.12, .0, r), 0, 1), m=0)
    prof = [(0, -.625), (.125, -.625), (.140, -.650), (.195, -.650), (.215, -.628), (.215, -.570), (.180, -.548), (.168, -.405), (.212, -.392), (.232, -.370), (.232, -.320), (.205, -.300), (.175, -.262), (0, -.262)]
    Rb = facing((0, 1, 0)); h.add(revolve(prof, 20, 'iron', (Rb, A(0, 0, .045)), lo=10, w=[0, 0, 1, 1, 1, 1, .2, .2, 1, 1, 1, 1, .2, 0], deco=collar, sharp=40))
    for yy, r in ((-.560, .200), (-.386, .226), (-.302, .212)): h.add(revolve([(r - .010, -.015), (r + .012, -.007), (r + .012, .007), (r - .010, .015)], 18, 'gold', (Rb, A(0, yy, .045)), lo=10, sharp=45))
    for i in range(5):
        a = TAU * (i + .5) / 5 + .3; d = A(math.cos(a), 0, math.sin(a))
        for yy, r in ((-.345, .232),): h.add(rivet(A(0, yy, .045) + d * r, d, .020, 'gold'))
    for i, a in enumerate((math.pi * .5, math.pi * .17, math.pi * .83, -.22 * math.pi, 1.22 * math.pi)):      # แผงคอเปลว
        d = A(math.cos(a), 0, math.sin(a)); ln = .27 if i == 0 else .23
        h.add(flame_slab(A(0, -.355, .045) + d * .222, -Y + d * .38, d * .93 + Y * .36, ln, ln * .50, .024, 'iron', trim=.0065 if i == 0 else 0, mirror=False, n=4))
    off = A(0, -.015, -.045)
    for pc in md.pieces:
        pc.origin = pc.origin + off
        for p in pc.parts:
            p.xf(None, off)
    return md

# ================= 6 หมัดจักรพรรดิ =================
def _seg(a, b, up, w0, h0, w1, h1, cls='iron', n=10, deco=None, bulge=.06, cap=.022):      # ปล้องเกราะ: หน้าตัดมนเหลี่ยม ปลายลบมุม
    a, b = A(*a), A(*b); d = nrm(b - a); u = nrm(A(*up) - d * (A(*up) @ d)); v = np.cross(d, u); L = np.linalg.norm(b - a)
    def rings(n, ts):
        out = []
        for t, k in ts:
            ang = np.arange(n) / n * TAU + math.pi / n; c, s = np.cos(ang), np.sin(ang); e = .78
            w = (w0 + (w1 - w0) * t) * k * (1 + bulge * math.sin(math.pi * t)); h = (h0 + (h1 - h0) * t) * k * (1 + bulge * math.sin(math.pi * t))
            out.append(a + d * L * t + np.outer(np.sign(c) * np.abs(c) ** e * w / 2, u) + np.outer(np.sign(s) * np.abs(s) ** e * h / 2, v))
        return out
    c = cap / L
    r = rings(n, [(0, .72), (c * 1.2, .99), (.5, 1.0), (1 - c * 2.6, 1.03), (1 - c, 1.12), (1, .74)])
    p = loft(r, cls, w=[A(v) for v in (0, 1, 0, .2, 1, 0)], lo=None, deco=deco, sharp=42)
    lv, lf = _loft(rings(5, [(0, .9), (.5, 1.04), (1, .95)]), True); p.lo = (lv, outward(lv, lf)); return p
def _lame(p0, p1, out, w, h=.030, t=.012, lift=.008, low=True):      # แผ่นเกราะปลายแหลม มีสันนูน ขอบทองบาง
    p0, p1 = A(*p0), A(*p1); d = nrm(p1 - p0); L = np.linalg.norm(p1 - p0); o_ = A(*out); o_ = nrm(o_ - d * (o_ @ d)); side = np.cross(d, o_)
    sec = [(-.50, -.004), (-.30, h * .62), (0, h), (.30, h * .62), (.50, -.004), (0, -t)]; rings, st = [], []
    for u, k in ((0, .90), (.56, 1.0), (.80, .70)):
        rings.append(np.array([p0 + d * L * u + side * a * w * k + o_ * (b + lift * u) for a, b in sec])); st += [(u, a) for a, _ in sec]
    rings.append((p0 + d * L + o_ * (h * .75 + lift))[None]); st.append((1., 0.))
    def deco(q):
        u, v = q.D['st'][:, 0], q.D['st'][:, 1]; rim = np.maximum(ss(.385, .425, np.abs(v)), ss(.45, .49, np.abs(v) + np.clip(u - .56, 0, 1) * 1.05)); q.gold(rim, .002); q.groove(ss(.345, .36, np.abs(v)) * ss(.385, .37, np.abs(v)), .002)
    p = loft(rings, 'iron', w=[A(0, .15, 1, .15, 0, 0)] * 3 + [A(.6)], st=np.array(st, float), lo=(2, (0, 2, 4, 5)) if low else None, deco=deco, sharp=34); return p
def emperorfist():      # หมัดกำ: หลังมือ +X นิ้วโป้งอยู่บน พับพาดหน้านิ้วชี้+กลาง
    md = Model('emperorfist', (6000, 1500), boost=1.2); b = md.piece('')
    zs = [.222, .074, -.074, -.214]; hs = [.146, .148, .142, .128]; reach = [.445, .475, .455, .405]
    for i, (z, hh, yk) in enumerate(zip(zs, hs, reach)):
        def top(o, z=z, yk=yk):
            P = o.D['P']; f = ss(.55, .85, o.D['N'][:, 0]); o.gold(flames(np.stack([P[:, 2] - z, P[:, 1] - (yk - .175)], 1), .10, .0050) * f, .003)
        k_, pip_ = A(.165, yk - .215, z), A(.140, yk - .020, z); wz = hh * .90
        b.add(_seg((.115, -.14, z * .72), (.165, yk - .235, z), (0, 0, 1), hh * .80, .115, wz, .128, bulge=.0, n=8, deco=top))      # กระดูกฝ่ามือ
        b.add(_seg(k_ - Y * .060, k_ + Y * .045, (0, 0, 1), wz * 1.04, .160, wz, .140, bulge=.16, n=8))      # สันหมัด (ข้อโคน)
        b.add(_seg(k_ + Y * .040, pip_ + Y * .005, (0, 0, 1), wz * .92, .118, wz * .92, .116, bulge=.0, n=8))      # ปล้องต้น: ชี้หน้า
        b.add(_seg((.168, yk - .062, z), (-.110, yk - .048, z), (0, 0, 1), wz * .94, .108, wz * .90, .100, bulge=.0, n=8))      # ปล้องกลาง: พับลงตรง
        b.add(_seg((-.108, yk - .045, z), (-.030, yk - .175, z * .94), (0, 0, 1), wz * .84, .090, wz * .66, .060, bulge=.0, n=8))      # ปลายนิ้วม้วนเข้าอุ้งมือ
        # เกล็ดซ้อน: ปล้องต้น (หันข้าง +X) ปล้องกลาง (หันหน้า +Y) ปลายนิ้ว (หันเข้า)
        b.add(_lame((.214, yk - .170, z), (.206, yk - .075, z), X, wz * .98, lift=.004))
        b.add(_lame((.202, yk - .098, z), (.178, yk + .022, z), (1, .25, 0), wz * .94, lift=.012, low=False))
        b.add(_lame((.162, yk - .000, z), (.022, yk + .006, z), Y, wz * .98, lift=.004))
        b.add(_lame((.050, yk + .006, z), (-.135, yk - .022, z), Y, wz * .92, lift=.012))
        b.add(_lame((-.150, yk - .030, z), (-.085, yk - .150, z * .95), (-1, -.4, 0), wz * .74, h=.022, lift=.0, low=False))
        fo = flame_outline(.105, .150, 4); up = nrm(A(.66, .75, 0)); Rf = np.stack([Z, up, np.cross(Z, up)], 1)
        def spk(o, z=z, yk=yk, up=up):
            P = o.D['P']; h = (P - A(.165, yk - .215, z)) @ up; o.gold(ss(.125, .145, h), .002); o.gold(ss(.0055, .0035, np.abs(h - .092)), .002)
        b.add(slab(fo - (.03, 0), .052, .012, 'iron', (Rf, k_ + up * .070), lostep=3, deco=spk, wear=.5))
    # แกนหลอมข้างใน (แสงลอดตามร่องเกราะ)
    def inner(o): P = o.D['P']; e, _ = cells(P, 13, 4); o.put(np.ones(o.n), c=heat(.28 + .5 * ss(.3, .03, e)), g=np.clip(.4 + .55 * ss(.3, .03, e), 0, 1), m=0, r=.6)
    def core(c, r, cls='magma'):
        def rings(n, m):
            out = [A(c[0], c[1] - r[1], c[2])[None]]
            for k in range(1, m):
                t = -math.pi / 2 + math.pi * k / m; a = np.arange(n) / n * TAU; cy, sy = math.cos(t), math.sin(t); q = lambda v: np.sign(v) * np.abs(v) ** .5
                out.append(np.c_[c[0] + r[0] * q(np.cos(a)) * cy ** .5, np.full(n, c[1] + r[1] * q(sy)), c[2] + r[2] * q(np.sin(a)) * cy ** .5])
            return out + [A(c[0], c[1] + r[1], c[2])[None]]
        p = loft(rings(10, 6), cls, lo=None, deco=inner); lv, lf = _loft(rings(8, 4), True); p.lo = (lv, outward(lv, lf)); return p
    b.add(core((.020, .135, .0), (.130, .235, .245)))
    # ฝ่ามือ/สันฝ่ามือ
    b.add(_seg((-.055, -.14, -.075), (-.085, .185, -.085), (0, 0, 1), .34, .13, .37, .15, n=10, bulge=.08))
    # แผ่นหลังมือซ้อนชั้น + อาทิตย์ใหญ่
    for k, (y0, y1, x, hz) in enumerate(((-.160, .095, .252, .268), (-.045, .200, .232, .262))):
        o = [(-hz * .62, y0), (0, y0 - .03), (hz * .62, y0), (hz * .95, y0 + .06), (hz, y1 - .03), (hz * .74, y1), (hz * .48, y1 - .018), (hz * .25, y1 + .022), (0, y1 + .002), (-hz * .25, y1 + .022), (-hz * .48, y1 - .018), (-hz * .74, y1), (-hz, y1 - .03), (-hz * .95, y0 + .06)]
        def lame(q, y1=y1): P = q.D['P']; f = ss(.6, .9, q.D['N'][:, 0]); q.gold(ss(.006, .004, np.abs(P[:, 1] - (y1 - .045) + .25 * np.abs(P[:, 2]) - .03)) * f, .003)
        Rf = np.stack([-Z, Y, X], 1)
        p = slab(o, .034, .012, 'iron', (Rf, A(x, 0, 0)), lostep=3, deco=lame)
        for V in (p.V, p.lo[0]): V[:, 0] -= .95 * V[:, 2] ** 2      # โค้งรับหลังมือ
        b.add(p)
    c = A(.268, -.015, 0); Rf = facing((1, 0, 0), (0, 1, 0))
    b.add(gold_star(c, 0, Rf, 12, .100, .185, .022, .0055)); b.add(revolve([(0, -.004), (.108, 0), (.104, .026), (.080, .034), (0, .034)], 20, 'iron', (Rf, c), lo=8, w=[0, 1, 1, 0, 0]))
    b.add(revolve([(.062, .030), (.072, .056), (.092, .052), (.100, .028)], 20, 'gold', (Rf, c), lo=8, sharp=45)); b.add(gem(c + X * .044, X, .066, .050))
    # นิ้วหัวแม่มือ: สั้น หนา แนบพาดบนปล้องนิ้วชี้และกลาง
    T0, T1, T2, T3 = A(-.030, -.105, .215), A(-.158, .275, .255), A(-.085, .528, .208), A(.075, .540, .130)
    b.add(_seg(T0, T1 + (T1 - T0) * .05, (0, 0, 1), .170, .185, .150, .160, bulge=.14))
    b.add(_seg(T1, T2, (0, 0, 1), .158, .155, .146, .135, bulge=.06))
    b.add(_seg(T2 + (T3 - T2) * .02, T3, (0, 0, 1), .146, .118, .104, .086, bulge=.04))
    b.add(_lame(T1 + A(-.070, .015, .012), T2 + A(-.040, .030, .006), (-1, .45, .15), .135, h=.030))
    b.add(_lame(T2 + A(-.020, .060, .004), T3 + A(.012, .040, .0), (0, 1, .1), .130, h=.030))
    b.add(_lame(T0 + A(-.02, .05, .085), T1 + A(.0, -.01, .080), (-.25, 0, 1), .130, h=.028, low=False))
    # ข้อมือ + ปลอกแขนบาน
    def cuff(o):
        P = o.D['P']; y = P[:, 1]; a = np.arctan2(P[:, 2], P[:, 0] * 1.28); r = np.hypot(P[:, 0] * 1.28, P[:, 2]); out = ss(.3, .6, (o.D['N'] * nrm(P * (1, 0, 1))).sum(1))
        u = (((a / TAU * 10) % 1) - .5) * TAU / 10 * .30; o.gold(flames(np.stack([u, -(y + .275)], 1), .17, .0068) * out * ss(-.45, -.43, y) * ss(-.25, -.27, y), .004)
        for yy in (-.255, -.465): o.groove(ss(.005, .002, np.abs(y - yy)) * out, .005)
        ins = ss(-.50, -.47, y) * (r < .25) * (o.D['N'][:, 1] < -.5); o.put(ins, c=heat(.3 + .55 * ss(.22, .0, r)), g=np.clip(.35 + .6 * ss(.22, .0, r), 0, 1), m=0)
    prof = [(0, -.47), (.215, -.47), (.272, -.548), (.312, -.548), (.330, -.522), (.318, -.495), (.292, -.480), (.262, -.385), (.245, -.270), (.238, -.215), (.262, -.195), (.262, -.165), (.232, -.140), (.200, -.095), (0, -.095)]
    ov = np.diag([.78, 1., 1.]) @ facing((0, 1, 0))
    b.add(revolve(prof, 17, 'iron', (ov, A(0, 0, 0)), lo=10, w=[0, 0, 1, 1, 1, 1, .2, 0, 0, .2, 1, 1, .2, 0, 0], deco=cuff, sharp=40))
    for yy, r, t in ((-.522, .328, .016), (-.180, .262, .019), (-.462, .286, .010)):
        b.add(revolve([(r - t, -t), (r + t * .6, -t * .5), (r + t * .6, t * .5), (r - t, t)], 18, 'gold', (ov, A(0, yy, 0)), lo=0 if t < .018 else 8, sharp=45))
    for i, a in enumerate(np.arange(7) * TAU / 7 + TAU / 4 - TAU * 3 / 7):
        d = A(math.cos(a) * .78, 0, math.sin(a)); ln = .20 if math.sin(a) > -.2 else .17
        b.add(flame_slab(A(0, -.385, 0) + d * .268, -Y * .9 + nrm(d) * .46, nrm(d) * .9 + Y * .46, ln, ln * .58, .026, 'iron', trim=0, mirror=i % 2 == 1, n=4, lostep=4))
    return md

# ================= 7 กรงเล็บปีศาจ =================
def demonclaw():
    md = Model('demonclaw', (6000, 1500), boost=1.15); b = md.piece('')
    spec = [(-1, [(-.215, -.215, .085), (-.315, .12, .30), (-.375, .50, .17), (-.385, .655, -.315)], .92), (0, [(0, -.185, .125), (0, .18, .42), (0, .62, .29), (0, .775, -.36)], 1.06), (1, [(.215, -.215, .085), (.315, .12, .30), (.375, .50, .17), (.385, .655, -.315)], .92)]
    for s, P4, k in spec:
        C = bez(P4, 30); T = nrm(np.gradient(C, axis=0)); side = nrm(A(1, -s * .08, 0) - T * (T @ A(1, -s * .08, 0))[:, None])
        inn = np.cross(T, side); inn = inn if inn[15] @ (-Z) > 0 else -inn
        def blade(step, pick, serr):
            rings, E, W = [], [], []
            for j in range(0, 31, step):
                t = j / 30
                if j == 30: rings.append(C[j][None]); E.append(A(.8)); W.append(A(0)); continue
                h = .150 * k * (1 - t ** 2.2) ** .9 + .012; wd = .060 * k * (1 - t ** 1.8) + .006
                saw = (((j % 3) / 3.0) if serr else .33) * (.16 if .08 < t < .82 else 0); edge = .62 - .10 + saw * 1.15
                sec = [(0, -.44), (.62, -.34), (1., -.06), (.42, .16), (.16, .34), (0, edge), (-.16, .34), (-.42, .16), (-1., -.06), (-.62, -.34)]
                q = np.array([C[j] + side[j] * wd * u + inn[j] * h * v for u, v in sec]); ev = A(0, 0, 0, 0, .25, .85, .25, 0, 0, 0); wv = A(.8, .1, 0, 0, 0, 0, 0, 0, 0, .1)
                if pick is not None: q, ev, wv = q[pick], ev[pick], wv[pick]
                rings.append(q); E.append(ev); W.append(wv)
            return rings, E, W
        def vein(o, C=C, inn=inn, side=side, k=k):
            P = o.D['P']; st = o.D['st']
            from scipy.spatial import cKDTree
            D = np.stack([np.interp(np.linspace(0, 30, 601), np.arange(31), C[:, i]) for i in range(3)], 1); j2 = cKDTree(D).query(P)[1]; t = j2 / 600; j = np.round(t * 30).astype(int)
            q = P - D[j2]; v = (q * inn[j]).sum(1) / (.150 * k * np.clip(1 - t ** 2.2, 0, 1) ** .9 + .012); u = t; sf = ss(.55, .8, np.abs((o.D['N'] * side[j]).sum(1)))
            main = np.abs(v - (.02 + .09 * np.sin(u * 19 + 1.3) + .06 * np.sin(u * 47))) ; vv = ss(.050, .022, main) * ss(.93, .72, t)
            br = 0
            for t0, sl in ((.14, -1.6), (.30, 1.5), (.45, -1.4), (.60, 1.3), (.72, -1.2)):
                dv = v - .02; br = np.maximum(br, ss(.040, .016, np.abs(dv - (t - t0) * sl * 6)) * (t > t0) * (np.abs(dv) < .34) * (np.sign(dv) == np.sign(sl)))
            o.glow(np.maximum(vv, br * .85) * sf, .62 - .22 * t)
            tip = ss(.86, 1.0, t); o.put(tip, c=heat(.25 + .7 * tip), g=tip * .9, m=0)
        rings, E, W = blade(1, None, True); p = loft(rings, 'obsid', e=E, w=W, lo=None, deco=vein, sharp=34)
        lr, _, _ = blade(5, [0, 2, 5, 8], False); lv, lf = _loft(lr, True); p.lo = (lv, outward(lv, lf)); b.add(p)
        # ปลอกเหล็กวงทอง
        ax = nrm(C[3] - C[0]); Rf = facing(ax, (0, 0, 1)); c = C[2]
        b.add(revolve([(0, -.11), (.088 * k, -.11), (.128 * k, -.07), (.128 * k, .03), (.112 * k, .075), (.078 * k, .09), (0, .06)], 14, 'iron', (Rf @ np.diag([.82, 1.1, 1.]), c), lo=8, w=[0, 1, 1, 1, 1, .6, 0], sharp=40))
        for zz, r in ((-.055, .132), (.034, .130)):
            b.add(revolve([(r * k - .012, zz - .016), (r * k + .010, zz - .006), (r * k + .010, zz + .006), (r * k - .012, zz + .016)], 16, 'gold', (Rf @ np.diag([.82, 1.1, 1.]), c), lo=8, sharp=45))
        for a in np.arange(5) * TAU / 5 + .3:      # เขี้ยวเปลวรอบปลอก
            d = Rf @ A(math.cos(a) * .82, math.sin(a) * 1.1, 0); b.add(spike(c + d * .105 * k + ax * .04, c + d * .15 * k + ax * .175, .030 * k, 'iron', bend=d * .03, seg=5, n=3, lo=None))
    # สนับหลังมือ
    def guard(n, pick):
        rings = []
        K = [(-.62, .17, .085, .015), (-.585, .215, .12, .02), (-.50, .255, .14, .035), (-.40, .34, .155, .06), (-.31, .365, .165, .085), (-.245, .355, .165, .095), (-.205, .31, .13, .095), (-.19, .25, .09, .095)]
        for y, w, hh, zc in K:
            sec = [(-1, -.15), (-.90, .45), (-.55, .82), (-.20, .92), (0, 1.08), (.20, .92), (.55, .82), (.90, .45), (1, -.15), (.75, -.55), (0, -.68), (-.75, -.55)]
            q = np.array([(u * w, y - .05 * (1 - abs(u)) * (y > -.22), zc + v * hh) for u, v in sec]); rings.append(q if pick is None else q[pick])
        return rings
    def gdeco(o):
        P = o.D['P']; x, y = P[:, 0], P[:, 1]; top = ss(.45, .75, o.D['N'][:, 2])
        for s in (-1, 1): o.gold(flames(np.stack([x * s - .19, y + .56], 1), .29, .008) * top, .004)
        o.gold(ss(.008, .005, np.abs(y + .235 + np.abs(x) * .14)) * top, .004); o.gold(ss(.008, .005, np.abs(y + .545 - np.abs(x) * .10)) * top, .004)
        for xx in (.105,): o.glow(ss(.006, .003, np.abs(np.abs(x) - xx)) * top * ss(-.54, -.50, y) * ss(-.25, -.28, y), .55)
        back = ss(-.6, -.9, o.D['N'][:, 1]); r = np.hypot(x, P[:, 2] - .02); o.put(back, c=heat(.3 + .5 * ss(.1, .0, r)), g=np.clip(.3 + .6 * ss(.1, .0, r), 0, 1), m=0)
    p = loft(guard(12, None), 'iron', w=A(.3, .5, .8, .3, 1, .3, .8, .5, .3, .2, 0, .2), lo=None, deco=gdeco, sharp=36); lv, lf = _loft(guard(6, [0, 2, 4, 6, 8, 10]), True); p.lo = (lv, outward(lv, lf)); b.add(p)
    c = A(0, -.385, .238); Rf = facing((0, -.14, 1), (0, 1, 0))
    b.add(gold_star(c, 0, Rf, 10, .082, .145, .022, .005)); b.add(revolve([(.052, .006), (.060, .036), (.082, .034), (.092, .006)], 20, 'gold', (Rf, c), lo=8, sharp=45)); b.add(gem(c + Rf[:, 2] * .026, Rf[:, 2], .056, .046))
    for s in (-1, 1):
        b.add(flame_slab((s * .29, -.40, .11), (s * .55, -1, .30), (s * .35, .1, 1), .34, .18, .034, 'iron', trim=.0085, mirror=s < 0))
        b.add(flame_slab((s * .30, -.42, .015), (s * .75, -1, -.20), (s * .3, 0, 1), .25, .13, .028, 'iron', mirror=s < 0))
        for y, x, z in ((-.29, .30, .175), (-.47, .21, .155), (-.57, .14, .11)): b.add(rivet((s * x, y, z), (s * .45, 0, 1), .028, 'gold'))
    for y, ln in ((-.27, .14), (-.50, .11)):
        b.add(spike((0, y, .25 if y > -.4 else .17), (0, y - ln, (.25 if y > -.4 else .17) + ln * .7), .040, 'iron', bend=(0, -.01, .035), seg=6, n=5))
    for p in b.parts: p.xf(np.eye(3) * .925)
    return md

ALL = dict(suncore=suncore, sunwheel=sunwheel, ember=ember, guillotine=guillotine, dragoncannon=dragoncannon, emperorfist=emperorfist, demonclaw=demonclaw)
# มุมกล้อง: (az, el, az ข้าง, el ข้าง)
VIEWS = dict(suncore=(62, 22, 0, 0), sunwheel=(55, 48, 90, 89), ember=(38, 22, 0, 0), guillotine=(72, 6, 90, 0), dragoncannon=(48, 14, 0, 0), emperorfist=(62, 20, 0, 0), demonclaw=(42, 24, 0, 0))
