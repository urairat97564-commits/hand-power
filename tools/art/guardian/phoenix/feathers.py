# ขนคริสตัลทั้งหมด: หงอน คอ อก ต้นขา ปีก หาง · วางด้วยข้อมูล/เส้นนำ ทำข้างขวาแล้วกลับด้าน
# ใบขน = ใบมีดเหลี่ยม: ขอบ+ สันกลาง ขอบ- ท้องใบ (สองระนาบบน = อ่านเป็นน้ำแข็งเจียระไน)
import sys, os, math; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import *
import body as B
from mathutils import Vector
# ---------- สีหยาบ (เชิงเส้น) ----------
COL = dict(white=(.78, .86, .93), frost=(.50, .72, .90), pale=(.30, .60, .88), sky=(.10, .40, .84), blue=(.025, .17, .70), deep=(.006, .045, .40), cyan=(.20, .80, .95))
class Bag:      # เก็บชิ้นแยกตามสี
    def __init__(s): s.d, s.n = {}, {}
    def add(s, part, col, V, F):
        if len(F): s.d.setdefault((part, col), []).append((V, F))
    def mirrored(s):
        out = {}
        for k, l in s.d.items(): out[k] = B.merge(l + [(v * A(-1, 1, 1), f[:, ::-1]) for v, f in l])
        return out
W5 = ((0, .22, .50, .76, 1.), (.50, .93, 1.00, .70, 0.))      # รูปกว้างมาตรฐาน: โคน → ปลายแหลม
def blade(bag, part, C, n, W, cols, th=.07, prof=W5, ridge=0.):
    """C = เส้นแกนใบ (k จุด) · n = แนวหน้าใบ · cols = (ครึ่งหน้า, ครึ่งหลัง, ปลาย, ท้อง)"""
    C = np.asarray(C, float); k = len(C); d = np.zeros(k); d[1:] = np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1)); u = d / d[-1]
    T = nrm(np.gradient(C, axis=0)); N = np.tile(nrm(A(*n)), (k, 1)); N = nrm(N - T * (N * T).sum(1)[:, None]); S = np.cross(N, T); w = np.interp(u, *prof) * W
    V = np.stack([C + S * (w / 2)[:, None], C + N * (w * th * 1.6)[:, None] + S * (w * ridge)[:, None], C - S * (w / 2)[:, None], C - N * (w * th * .6)[:, None]], 1).reshape(-1, 3)
    F = [[] for _ in range(4)]
    for i in range(k - 1):
        tip = i >= k - 2
        for j in range(4):
            a, b = i * 4 + j, i * 4 + (j + 1) % 4; tris = [(a, b, b + 4)] if tip else [(a, b, b + 4), (a, b + 4, a + 4)]
            if tip and j in (0, 1, 2, 3): tris = [(a, b, (k - 1) * 4)]
            g = 3 if j >= 2 else (2 if u[i + 1] > .8 else j); F[g] += tris
    F.append([(0, 3, 2), (0, 2, 1)])      # ปิดโคน
    test = np.array(F[0][:1]); a, b, c = V[test[0]]; flip = np.cross(b - a, c - a) @ N[0] < 0
    for g in range(5):
        q = np.array(F[g], int).reshape(-1, 3); bag.add(part, cols[min(g, 3)], V, q[:, ::-1] if flip else q)
def arc(p0, p1, p2, k=5, p3=None): return bez([p0, p1, p2] if p3 is None else [p0, p1, p2, p3], np.linspace(0, 1, k))
def spline(P, n):
    from scipy.interpolate import CubicSpline
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return CubicSpline(d, P, bc_type='natural')(np.linspace(0, d[-1], n))
# ---------- ผิวลำตัว: ยิงรังสีจากแกนออกไป ----------
class Surf:
    def __init__(s, meshes): V, F = B.merge(meshes); s.T = BVHTree.FromPolygons(V.tolist(), F.tolist())
    def out(s, c, d, far=.6):      # จุดผิวนอกสุดตามทิศ d จากแกน c
        h = s.T.ray_cast(Vector(c + d * far), Vector(-d), far)
        if h[0] is None: return None
        n = np.array(h[1]); n = n if n @ d > 0 else -n; return np.array(h[0]), n
def axis_frames(P, m=200):
    C = spline(P, m); T = nrm(np.gradient(C, axis=0)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; return C, T, d
def tile(bag, part, surf, C, T, d, rows, colf, back=A(0, -1, 0)):
    """ปูขนเป็นแถวซ้อนแบบกระเบื้องรอบแกน C · rows = [(ระยะตามแกน, ยาว, กว้าง, ยก, มุมเริ่ม, มุมจบ)]"""
    for r, (s, L, W, lift, p0, p1) in enumerate(rows):
        i = int(np.clip(np.searchsorted(d, s), 0, len(C) - 1)); c, t = C[i], T[i]
        u = nrm(back - t * (back @ t)); x = nrm(np.cross(u, t)); x = x if x[0] > 0 else -x
        h = surf.out(c, nrm(u + x)); rr = .1 if h is None else np.linalg.norm(h[0] - c)
        n = max(2, int(round((p1 - p0) * (rr + .015) / (W * .66)))); step = (p1 - p0) / n
        for j in range(n + 1):
            ph = p0 + step * (j + (.5 if r % 2 else 0))
            if ph > p1 + 1e-6 or ph > math.pi - .03 and r % 2: continue
            e = u * math.cos(ph) + x * math.sin(ph); h = surf.out(c, e)
            if h is None: continue
            p, nn = h; f = nrm(t - nn * (t @ nn)); k = 1 + .10 * math.sin(j * 2.4 + r * 1.7)
            root = p - nn * .006; C_ = arc(root, root + f * L * k * .5 + nn * L * (lift + .06), root + f * L * k + nn * L * lift)
            col = colf(p, ph, r, j); mid = ph < .02 or ph > math.pi - .02
            blade(bag, part, C_, nn * A(0 if mid else 1, 1, 1), W * (1 if not mid else .95), col)
def cols(c): return dict(white=('white', 'frost', 'white', 'frost'), frost=('white', 'pale', 'frost', 'pale'), pale=('frost', 'sky', 'pale', 'sky'), sky=('pale', 'blue', 'frost', 'blue'), blue=('sky', 'deep', 'pale', 'deep'), deep=('blue', 'deep', 'sky', 'deep'))[c]
# ---------- หงอน + ขนหัว ----------
CREST = [  # โคน, คุม1, คุม2, ปลาย, กว้าง
    ((0, .412, 1.832), (0, .300, 1.975), (0, .070, 1.985), (0, .030, 2.310), .064),
    ((.022, .385, 1.838), (.055, .250, 1.960), (.110, .000, 1.950), (.125, -.095, 2.205), .058),
    ((0, .355, 1.845), (0, .220, 1.930), (0, .010, 1.855), (0, -.130, 2.085), .066),
    ((.034, .345, 1.832), (.080, .210, 1.895), (.120, .040, 1.825), (.160, -.105, 1.975), .054),
    ((.046, .315, 1.818), (.085, .190, 1.840), (.105, .050, 1.765), (.130, -.085, 1.850), .048),
    ((0, .305, 1.840), (0, .190, 1.880), (0, .040, 1.780), (0, -.090, 1.860), .052),
    ((.044, .300, 1.790), (.075, .190, 1.795), (.090, .080, 1.700), (.115, -.040, 1.750), .046),
    ((.036, .300, 1.752), (.060, .215, 1.740), (.070, .120, 1.655), (.085, .030, 1.665), .038),
    ((.018, .405, 1.835), (.042, .360, 1.895), (.062, .275, 1.885), (.074, .225, 1.990), .030)]
def crest(bag):
    for i, (a, b, c, e, w) in enumerate(CREST):
        C = bez([a, b, c, e], np.linspace(0, 1, 9)); n = A(1, .15, .1) if a[0] > 0 else A(1, 0, 0)
        cl = ('white', 'pale', 'cyan', 'pale') if i % 2 == 0 else ('frost', 'sky', 'cyan', 'sky')
        blade(bag, 'crest', C, n, w, cl, th=.09, prof=((0, .25, .55, .80, 1), (.55, 1., .80, .45, 0.)))
        C2 = bez([a, A(*b) + A(.004, 0, -.028), A(*c) + A(.006, 0, -.045), A(*a) + (A(*e) - A(*a)) * .66 + A(.008, 0, -.040)], np.linspace(0, 1, 6)); blade(bag, 'crest', C2, n, w * .62, ('white', 'frost', 'pale', 'frost'), th=.09)
def headfeathers(bag, hs):
    c0, c1 = A(0, .405, 1.782), A(0, .285, 1.765)
    for r, (y, L, W, p0, p1) in enumerate(((.428, .050, .022, 0, 1.0), (.405, .058, .026, 0, 1.1), (.352, .075, .030, .0, 1.25), (.330, .085, .034, .0, 2.95), (.300, .105, .040, .0, 3.14), (.272, .115, .042, .1, 3.14))):
        n = max(3, int((p1 - p0) * .06 / (W * .62)))
        for j in range(n + 1):
            ph = p0 + (p1 - p0) * (j + (.5 if r % 2 else 0)) / n
            if ph > p1: continue
            c = A(0, y, 1.775); e = A(math.sin(ph), 0, math.cos(ph)); h = hs.out(c, e, .25)
            if h is None: continue
            p, nn = h; f = A(0, -1, -.05 - .25 * ss(1.4, 2.8, ph)); f = nrm(f - nn * (f @ nn))
            cl = ('white', 'frost', 'pale', 'frost') if (ph < .5 and r % 2) else ('white', 'frost', 'white', 'frost')
            blade(bag, 'headf', arc(p - nn * .004, p + f * L * .5 + nn * L * .14, p + f * L + nn * L * .16), nn * A(0 if ph < .02 else 1, 1, 1), W, cl)
# ---------- คอ อก ลำตัว ----------
def bodyfeathers(bag, surf):
    C, T, d = axis_frames([s[:3] for s in B.SPINE]); S = d[-1]
    zs = lambda z: float(d[np.argmin(np.abs(C[:, 2] - z) + (C[:, 2] < .0) * 9)])
    rows = []; s = .055
    while s < S - .01:
        L = float(np.interp(s, [0, .15, .32, .44, .60, .80, .95, S], [.078, .095, .115, .185, .220, .235, .245, .24])); W = L * float(np.interp(s, [0, .3, .5, S], [.40, .40, .46, .44]))
        lift = float(np.interp(s, [0, .3, .5, S], [.11, .09, .10, .13])); rows.append((s, L, W, lift, 0., math.pi)); s += L * .36
    def colf(p, ph, r, j):
        z = p[2]; v = ph / math.pi      # v: 0 = หลัง, 1 = หน้าท้อง
        if z > 1.36: return cols('white' if (r + j) % 3 else 'frost')
        if z > 1.14: return cols('white' if v > .72 and (j + r) % 2 else 'frost' if v > .5 else 'pale' if (j + r) % 2 else 'sky')
        if z > .98: return cols('frost' if v > .78 else 'pale' if v > .6 and j % 2 else 'sky' if (j + r) % 2 else 'blue')
        return cols('pale' if v > .80 and j % 2 else 'sky' if v > .6 else 'blue' if (j + r) % 3 else 'deep')
    tile(bag, 'bodyf', surf, C, T, d, rows, colf)
    # ขนแผงต้นคอชี้ออก (เงาหยักแบบแผ่นแบบ)
    for s_, L, lf, ph in ((.035, .15, .34, .16), (.085, .17, .36, .42), (.14, .17, .34, .12), (.20, .18, .32, .48), (.27, .19, .30, .20), (.35, .21, .28, .55), (.42, .23, .28, .25), (.50, .26, .26, .60)):
        i = int(np.searchsorted(d, s_)); c, t = C[i], T[i]; back = A(0, -1, 0); u = nrm(back - t * (back @ t)); x = nrm(np.cross(u, t)); x = x if x[0] > 0 else -x
        h = surf.out(c, u * math.cos(ph) + x * math.sin(ph))
        if h is None: continue
        p, nn = h; f = nrm(t - nn * (t @ nn) * .6); blade(bag, 'bodyf', arc(p, p + f * L * .5 + nn * L * lf * .5, p + f * L + nn * L * lf + A(0, -.01, .02)), A(1, .1, 0), L * .24, ('white', 'frost', 'cyan', 'frost'))
    # กรอบอัญมณี: ใบเหลี่ยมรอบเพชร
    g = B.GEM
    for a, L, W in ((0.55, .13, .045), (1.25, .12, .044), (2.0, .14, .048), (2.75, .19, .055)):
        dx, dz = math.sin(a), math.cos(a); p0 = g + A(dx * .040, -.012, dz * .070); p1 = g + A(dx * (.040 + L * .55), -.030 - .04 * dx, dz * (.070 + L * .7)); p2 = g + A(dx * (.04 + L * .75), -.080 - .05 * dx, dz * (.07 + L))
        blade(bag, 'bodyf', arc(p0, p1, p2), (dx * .4, 1, 0), W, ('white', 'pale', 'cyan', 'pale'), th=.12)
    blade(bag, 'bodyf', arc(g + A(0, -.012, -.080), g + A(0, -.030, -.165), g + A(0, -.095, -.270)), (0, 1, -.1), .060, ('white', 'frost', 'cyan', 'frost'), th=.14)
# ---------- ต้นขา ----------
def thighfeathers(bag, surf):
    L_ = B.LEG; P = [L_['hip'] + A(0, -.01, .03), L_['knee'], (L_['knee'] + L_['hock']) / 2, L_['hock']]
    C, T, d = axis_frames(P); rows = [(.03, .16, .055, .16, 0, TAU - .4), (.085, .17, .055, .16, 0, TAU - .4), (.14, .17, .052, .15, 0, TAU - .4), (.21, .15, .046, .12, 0, TAU - .4), (.28, .14, .040, .14, 0, 2.6)]
    tmp = Bag()
    for r, (s, L, W, lift, p0, p1) in enumerate(rows):
        i = int(np.clip(np.searchsorted(d, s), 0, len(C) - 1)); c, t = C[i], T[i]; u = nrm(A(0, -1, 0) - t * (-t[1])); x = nrm(np.cross(u, t)); x = x if x[0] > 0 else -x; n = int(round(TAU * .075 / (W * .7)))
        for j in range(n):
            ph = TAU * (j + .5 * (r % 2)) / n; e = u * math.cos(ph) + x * math.sin(ph); h = surf.out(c, e, .13)
            if h is None: continue
            p, nn = h; f = nrm(t * .6 + A(0, -.6, -.35)); f = nrm(f - nn * (f @ nn))
            tmp.add if False else None
            cl = cols(('sky', 'blue', 'pale', 'blue')[(j + r) % 4] if r < 3 else ('frost', 'pale')[j % 2])
            blade(bag, 'thighf', arc(p - nn * .005, p + f * L * .5 + nn * L * lift, p + f * L + nn * L * lift * .9), nn, W, cl)
    for off, L in ((A(.010, -.030, .015), .17), (A(.026, -.012, -.02), .12), (A(-.008, -.030, -.055), .10)):      # เดือยน้ำแข็งหลังข้อเท้า
        p = L_['hock'] + off; blade(bag, 'thighf', arc(p, p + A(.01, -L * .55, .0), p + A(.02, -L * .80, L * .55)), (1, 0, 0), L * .22, ('white', 'frost', 'cyan', 'frost'), th=.12)
# ---------- ปีก (ครึ่งเปิด ยกขึ้น) ----------
ARM = [A(.140, .100, 1.375), A(.345, -.120, 1.610), A(.505, -.245, 2.010), A(.650, -.480, 2.335), A(.750, -.700, 2.580)]      # ไหล่ ศอก ข้อมือ กลางมือ ปลายมือ
AU = [0, .26, .58, .80, 1.]
def arm(u):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(AU, np.array(ARM))(u)
# (u โคนบนแขน, ปลายใบ, กว้าง)  บน → ล่าง · ใบยาวสลับสั้น ให้ปลายแยกเป็นแฉก
PRIM = [(1.00, (.860, -1.050, 3.080), .120), (.96, (.940, -1.240, 2.760), .130), (.92, (1.060, -1.580, 2.930), .160), (.87, (1.040, -1.400, 2.500), .140), (.82, (1.180, -1.920, 2.490), .180),
        (.77, (1.080, -1.400, 2.150), .150), (.73, (1.150, -1.690, 2.070), .180), (.69, (1.060, -1.240, 1.850), .145), (.65, (1.130, -1.530, 1.710), .175), (.61, (1.020, -1.100, 1.610), .145), (.57, (1.060, -1.320, 1.450), .170)]
SEC = [(.535, (.940, -.900, 1.450), .130), (.495, (.940, -1.110, 1.300), .160), (.455, (.820, -.750, 1.350), .125), (.415, (.800, -.930, 1.190), .150), (.375, (.670, -.600, 1.260), .120), (.335, (.660, -.770, 1.110), .145), (.295, (.540, -.470, 1.180), .115),
       (.255, (.520, -.620, 1.050), .140), (.215, (.420, -.340, 1.130), .110), (.175, (.400, -.470, 1.000), .130), (.135, (.320, -.220, 1.080), .105), (.095, (.290, -.320, .960), .120), (.055, (.225, -.110, 1.010), .100)]
def wing(bag):
    Q = PRIM + SEC; U = np.array([q[0] for q in Q]); TIP = np.array([q[1] for q in Q], float); ROOT = arm(U); LEN = np.linalg.norm(TIP - ROOT, axis=1); D = (TIP - ROOT) / LEN[:, None]
    o = np.argsort(U)
    def dirlen(u): return nrm(np.array([np.interp(u, U[o], D[o, c]) for c in range(3)])), float(np.interp(u, U[o], LEN[o]))
    def normal(u, d):
        tg = nrm(arm(min(u + .04, 1)) - arm(max(u - .04, 0))); n = nrm(np.cross(tg, d)); return n if n @ A(.6, .7, .1) > 0 else -n
    def lead(u, d): tg = nrm(arm(min(u + .04, 1)) - arm(max(u - .04, 0))); return nrm(tg - d * (tg @ d))
    for i, (u, tip, w) in enumerate(Q):      # ขนปลายปีก + ขนโคนปีก
        r, t = ROOT[i], TIP[i]; d = D[i]; L = LEN[i]; n = normal(u, d); n_ = n * (.010 if i % 2 else -.010)
        C = arc(r - d * .05 + n_, r + d * L * .36 + n_ + A(0, 0, -.045 * L), r + d * L * .72 + n_ + A(0, 0, -.050 * L), 8, t)
        cl = ('pale', 'sky', 'frost', 'sky') if (i % 2 == 0) == (i < 11) else ('sky', 'blue', 'cyan', 'blue')
        blade(bag, 'wing', C, n, w, cl, th=.06, prof=((0, .15, .42, .64, .84, 1), (.45, .80, 1.0, .78, .40, 0.)), ridge=.12)
    for side, frac, num, off, wd, pal in ((1, .64, 17, .026, .135, ('blue', 'deep', 'sky', 'deep')), (1, .43, 18, .046, .112, ('sky', 'blue', 'pale', 'sky')), (1, .24, 20, .064, .090, ('pale', 'sky', 'frost', 'pale')),
                                          (-1, .54, 17, .026, .130, ('sky', 'blue', 'pale', 'blue')), (-1, .27, 19, .048, .095, ('frost', 'pale', 'white', 'frost'))):
        for j in range(num):
            u = .02 + .96 * (j + (.5 if frac in (.43, .27) else 0)) / num; d, L = dirlen(u); n = normal(u, d) * side; r = arm(u) + n * off - d * .03; k = L * frac * (1 + .20 * math.sin(j * 2.3 + frac * 9))
            C = arc(r, r + d * k * .5 + n * .012, r + d * k - n * off * .35 + A(0, 0, -.02 * k), 5); p = list(pal)
            if j % 3 == 0 and frac > .4: p = [p[1], p[0], 'pale', p[3]]
            blade(bag, 'wing', C, n, wd * (.75 if u > .93 else 1), p, th=.09, prof=((0, .2, .48, .74, 1), (.55, .92, 1., .60, 0.)))
    for j in range(24):      # ขนหุ้มขอบหน้าปีก (ขาว) สองด้าน ปิดแขน
        u = j / 24 * .98; d, L = dirlen(u); p = arm(u); tg = nrm(arm(min(u + .04, 1)) - arm(max(u - .04, 0))); ld = lead(u, d)
        if ld @ (arm(1) - arm(0)) < 0: ld = -ld
        fw = nrm(-d + A(0, 0, 0)); R = float(np.interp(u, [0, .3, .7, 1], [.072, .052, .040, .012])); k = float(np.interp(u, [0, .2, .8, 1], [.22, .33, .31, .20])) * (1 + .28 * math.sin(j * 2.6))
        dd = nrm(tg * .75 + d * .55)
        for side in (1, -1):
            n = normal(u, d) * side; a = p + fw * R * .55 + n * R * .45 + tg * (.012 if side < 0 else 0)
            blade(bag, 'wing', arc(a, a + dd * k * .5 + n * R * .65, a + dd * k + n * R * (.50 + .5 * (j % 3 == 0)) - d * .01), n * .9 + fw * .45, .066 + R * .40, ('white', 'frost', 'white' if j % 4 else 'cyan', 'frost'), th=.14)
    for u, L, lf in ((.14, .26, .12), (.27, .30, .13), (.40, .26, .10), (.52, .32, .12), (.63, .30, .11), (.75, .28, .09), (.87, .24, .07)):      # ใบยกตามขอบหน้า
        d, _ = dirlen(u); tg = nrm(arm(min(u + .04, 1)) - arm(max(u - .04, 0))); p = arm(u) - d * .045; e = nrm(tg * .85 - d * .25)
        blade(bag, 'wing', arc(p, p + e * L * .5 - d * lf * .5, p + e * L - d * lf * .5 + d * .06), normal(u, d), .055, ('white', 'frost', 'white', 'frost'), th=.12)
    us = np.linspace(0, .97, 14); C = arm(us); v, f, _ = tube(C, np.interp(us, [0, .3, .6, 1], [.068, .045, .032, .006]), 7); bag.add('wing', 'frost', v, f)
    for i, (u, tip, w) in enumerate((( .05, (.20, -.30, 1.17), .11), (.11, (.33, -.38, 1.26), .11), (.17, (.44, -.52, 1.33), .10), (.02, (.11, -.27, 1.08), .09))):      # ขนสะบักคลุมโคนปีก
        r = arm(u) + A(.02, -.02, 0); t = A(*tip); blade(bag, 'wing', arc(r, (r + t) / 2 + A(.06, 0, .04), t, 6), A(.7, .5, .4), w, ('pale', 'sky', 'cyan', 'sky'), th=.09)
# ---------- หาง ----------
PLUMES = [  # จุดผ่าน, กว้างสูงสุด, สี
    ([(.030, -.130, .900), (.070, -.420, .965), (.110, -.740, .895), (.140, -1.020, .800), (.165, -1.215, .845), (.170, -1.265, .975), (.160, -1.185, 1.050), (.155, -1.110, 1.000)], .170, 'a'),
    ([(.055, -.140, .870), (.130, -.470, .790), (.245, -.860, .565), (.360, -1.240, .425), (.430, -1.560, .465), (.455, -1.720, .630), (.445, -1.665, .775), (.435, -1.560, .760)], .210, 'b'),
    ([(.055, -.135, .835), (.150, -.420, .640), (.320, -.800, .350), (.530, -1.230, .165), (.690, -1.680, .145), (.775, -2.040, .280), (.770, -2.170, .470), (.740, -2.090, .560)], .220, 'a'),
    ([(.030, -.120, .810), (.065, -.250, .545), (.120, -.430, .270), (.175, -.720, .085), (.240, -1.200, .050), (.310, -1.750, .065), (.375, -2.130, .175), (.385, -2.250, .355), (.370, -2.150, .430)], .215, 'b')]
PP = ((0, .08, .25, .45, .65, .82, .93, 1), (.30, .55, .88, 1.0, .76, .44, .22, 0.))
def ribbon(bag, C, W, cl, roll=0.):
    T = nrm(np.gradient(C, axis=0)); n = nrm(np.cross(T, A(1, 0, 0))); n = np.where(n[:, 2:3] < 0, -n, n)
    for i in range(1, len(n)):
        if n[i] @ n[i - 1] < 0: n[i] = -n[i]
    N = nrm(A(1, 0, 0) * math.sin(roll) + n * math.cos(roll)); N = nrm(N - T * (N * T).sum(1)[:, None]); S = np.cross(N, T); k = len(C); u = np.linspace(0, 1, k); w = np.interp(u, *PP) * W
    V = np.stack([C + S * (w / 2)[:, None], C + S * (w * .17)[:, None] + N * (w * .09)[:, None], C + N * (w * .24)[:, None], C - S * (w * .17)[:, None] + N * (w * .09)[:, None], C - S * (w / 2)[:, None], C - N * (w * .05)[:, None]], 1).reshape(-1, 3)
    G = [[] for _ in range(6)]
    for i in range(k - 1):
        for j in range(6): a, b = i * 6 + j, i * 6 + (j + 1) % 6; G[j] += [(a, b, b + 6), (a, b + 6, a + 6)]
    a0, b0, c0 = V[list(G[0][0])]; flip = np.cross(b0 - a0, c0 - a0) @ N[0] < 0
    for j in range(6):
        q = np.array(G[j]); bag.add('tail', cl[j], V, q[:, ::-1] if flip else q)
    return T, N, S, w
def tail(bag):
    for pi, (P, W, kind) in enumerate(PLUMES):
        C = spline(P, 34); cl = ('cyan', 'sky', 'frost', 'blue', 'white', 'deep') if kind == 'a' else ('white', 'blue', 'pale', 'sky', 'cyan', 'deep'); roll = 1.0 - .08 * pi
        T, N, S, w = ribbon(bag, C, W, cl, roll)
        LEAF = ((0, .2, .46, .74, 1), (.45, .95, 1., .60, 0))
        for j, t in enumerate(np.linspace(.04, .70, 9)):      # ใบเปลวซ้อนสองข้างก้าน ปลายตวัดออก
            i = int(t * 33); side = 1 if j % 2 else -1; L = float(np.interp(t, [0, .3, .7], [.46, .55, .34])) * (1 + .15 * math.sin(j * 2.1 + pi)); p = C[i] + S[i] * side * w[i] * .22 + N[i] * .012 * (1 + j % 3)
            i2 = min(33, int((t + L * .55 / 2.3) * 33)); i3 = min(33, int((t + L / 2.3) * 33)); out = S[i] * side
            p1 = C[i2] + out * (w[i] * .42 + L * .10) + N[i2] * .030; p2 = C[i3] + out * (w[i] * .30 + L * .20) + N[i3] * .050 + A(0, 0, .03)
            blade(bag, 'tail', arc(p, p1, p2, 6), N[i], .105 * (1 - .35 * t), (('pale', 'sky', 'frost', 'blue'), ('sky', 'deep', 'cyan', 'deep'), ('frost', 'pale', 'white', 'sky'), ('blue', 'sky', 'pale', 'deep'))[(j + pi) % 4], th=.09, prof=LEAF, ridge=.08)
        for j, t in enumerate((.50, .68, .82)):      # แฉกเรียวปลายหาง
            i = int(t * 33); side = 1 if (j + pi) % 2 else -1; p = C[i]; i3 = min(33, i + 6); out = S[i] * side
            blade(bag, 'tail', arc(p, C[i + 3] + out * .09, C[i3] + out * .15 + A(0, 0, .09), 6), N[i], .040, ('white', 'pale', 'cyan', 'sky'), th=.11, prof=LEAF)
        for j, (dx, dz, stop, wd) in enumerate(((.055, .055, .80, .042), (-.015, -.060, .66, .050))):      # เส้นขนเรียวคู่ขนาน
            m = 20; i = np.linspace(2, stop * 33, m).astype(int); g = np.linspace(0, 1, m)
            C2 = C[i] + A(dx, 0, dz) * (g ** .8)[:, None] + A(0, 0, 1) * (.045 * np.sin(g * 7 + pi + j * 2) * g)[:, None]
            blade(bag, 'tail', C2, A(1, 0, .2), wd, ('white', 'pale', 'cyan', 'sky') if j == 0 else ('sky', 'deep', 'frost', 'blue'), th=.12, prof=((0, .2, .55, .82, 1), (.5, 1., .80, .42, 0)))
    for j, (x, z, dx, dy, dz, L, c) in enumerate(((.02, .945, .03, -1, .06, .34, 'sky'), (.07, .925, .16, -1, -.05, .40, 'blue'), (.11, .885, .28, -1, -.22, .42, 'sky'), (.125, .835, .34, -1, -.45, .42, 'blue'), (.11, .785, .28, -1, -.75, .46, 'pale'),
                                                   (.07, .755, .18, -.8, -1, .50, 'sky'), (.02, .745, .03, -.65, -1, .46, 'frost'), (.02, .920, .03, -1, -.30, .55, 'pale'), (.06, .870, .14, -1, -.55, .60, 'deep'), (.04, .815, .08, -1, -.95, .62, 'blue'),
                                                   (.09, .905, .25, -1, .12, .36, 'frost'), (.05, .960, .10, -1, .22, .28, 'white'))):
        p = A(x, -.085, z); d = nrm(A(dx, dy, dz)); n = nrm(A(1, 0, 0) + np.cross(d, A(1, 0, 0)) * (.8 if d[1] < 0 else -.8)); n = n if n[0] > 0 else -n
        blade(bag, 'tail', arc(p, p + d * L * .5 + A(0, 0, .06), p + d * L + A(0, -.03, .01), 7), n, .085 + .04 * L, cols(c), th=.08, ridge=.08)
def build(body, head, feet):
    bag = Bag(); hs = Surf([head]); bs = Surf([body])
    crest(bag); headfeathers(bag, hs); bodyfeathers(bag, bs); thighfeathers(bag, bs); wing(bag); tail(bag)
    return bag
