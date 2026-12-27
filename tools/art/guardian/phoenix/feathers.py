# ขนคริสตัลทั้งหมด: หงอน คอ อก ต้นขา ปีก หาง · วางด้วยข้อมูล/เส้นนำ ทำข้างขวาแล้วกลับด้าน
# ใบขน = ใบมีดเหลี่ยม: ขอบ+ สันกลาง ขอบ- ท้องใบ (สองระนาบบน = อ่านเป็นน้ำแข็งเจียระไน)
import sys, os, math; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import *
import body as B
from mathutils import Vector
# ---------- สีหยาบ (เชิงเส้น) ----------
COL = dict(white=(.78, .86, .93), frost=(.50, .72, .90), pale=(.30, .60, .88), sky=(.10, .40, .84), blue=(.025, .17, .70), deep=(.006, .045, .40), cyan=(.20, .80, .95))
class Bag:      # เก็บสูตรใบขนข้างขวา (สร้างผิวทีหลังตามระดับความละเอียด)
    def __init__(s): s.L = []
W5 = ((0, .22, .50, .76, 1.), (.50, .93, 1.00, .70, 0.))
def blade(bag, part, C, n, W, cols, th=.07, prof=W5, ridge=0., tex=None, g=None):
    """C = เส้นแกนใบ · n = แนวหน้าใบ · tex = ช่องภาพ · g = ข้อมูลกลุ่มสำหรับน้ำหนักกระดูก"""
    bag.L.append(dict(kind='blade', part=part, C=np.asarray(C, float), n=A(*n), W=W, th=th, prof=prof, ridge=ridge, tex=tex or TIER[cols[0]], g=g or (part,)))
TIER = dict(white='bodyW', frost='bodyF', pale='bodyP', sky='bodyS', blue='bodyB', deep='bodyB', cyan='bodyF')
def section(r, us=None):      # หน้าตัดตามสถานี → (u, ขอบ+, สัน, ขอบ-, ท้อง)
    C = r['C']; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; u = d / d[-1]
    if us is not None: C = np.stack([np.interp(us, u, C[:, i]) for i in range(3)], 1); u = np.asarray(us, float)
    T = nrm(np.gradient(C, axis=0)); N = np.tile(nrm(r['n']), (len(C), 1)); N = nrm(N - T * (N * T).sum(1)[:, None]); S = np.cross(N, T); w = np.maximum(np.interp(u, *r['prof']) * r['W'], r['W'] * .03); th = r['th']
    return u, C + S * (w / 2)[:, None], C + N * (w * th * 1.6)[:, None] + S * (w * r['ridge'])[:, None], C - S * (w / 2)[:, None], C - N * (w * th * .6)[:, None]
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
            p, nn = h; f = nrm(t - nn * (t @ nn)); k = 1 + .05 * math.sin(j * 2.4 + r * 1.7)
            root = p - nn * .006; C_ = arc(root, root + f * L * k * .5 + nn * L * (lift + .06), root + f * L * k + nn * L * lift)
            col = colf(p, ph, r, j); mid = ph < .02 or ph > math.pi - .02
            blade(bag, part, C_, nn * A(0 if mid else 1, 1, 1), W * (1 if not mid else .95), col)
def cols(c): return dict(white=('white', 'frost', 'white', 'frost'), frost=('white', 'pale', 'frost', 'pale'), pale=('frost', 'sky', 'pale', 'sky'), sky=('pale', 'blue', 'frost', 'blue'), blue=('sky', 'deep', 'pale', 'deep'), deep=('blue', 'deep', 'sky', 'deep'))[c]
# ---------- หงอน + ขนหัว ----------
CREST = [  # โคน, คุม1, คุม2, ปลาย, กว้าง · ใบรูปตัว S: ใบกลาง + สองคู่กางออกแล้วโค้งเข้า + ใบสั้นสองคู่
    ((0, .405, 1.838), (0, .200, 2.050), (0, -.060, 1.920), (0, -.070, 2.350), .098),
    ((.026, .378, 1.840), (.150, .210, 1.975), (.250, -.090, 1.900), (.135, -.200, 2.240), .090),
    ((.046, .340, 1.826), (.170, .160, 1.850), (.290, -.110, 1.750), (.215, -.250, 2.010), .080),
    ((.048, .302, 1.795), (.090, .200, 1.800), (.120, .060, 1.705), (.150, -.075, 1.830), .050),
    ((.040, .295, 1.752), (.070, .200, 1.730), (.085, .090, 1.635), (.105, -.020, 1.700), .042)]
CP = ((0, .15, .34, .55, .74, .89, 1), (.42, .82, 1., .74, .46, .24, 0.))
def crest(bag):
    brow = bez([(.022, .452, 1.824), (.060, .408, 1.832), (.082, .332, 1.828), (.094, .248, 1.874)], np.linspace(0, 1, 8))
    blade(bag, 'headf', B.hs(brow), (1, .05, .80), .026, ('white',), th=.24, prof=((0, .2, .45, .75, 1), (.4, .95, 1., .62, 0)), tex='covW', g=('head',))
    blade(bag, 'headf', B.hs(arc(A(.040, .365, 1.756), A(.064, .320, 1.750), A(.082, .235, 1.750))), (1, 0, 0), .022, ('frost',), th=.18, g=('head',))
    for i, (a, b, c, e, w) in enumerate(CREST):
        C = bez([a, b, c, e], np.linspace(0, 1, 11)); d = B.hs(a) - A(*a); C = C + d * (1 - np.linspace(0, 1, 11) ** .5)[:, None]
        n = (1, 0, 0) if a[0] == 0 else (.8, .25, .55)
        blade(bag, 'crest', C, n, w, ('white',), th=.11 if a[0] else .17, prof=CP, tex='crest', g=('crest',))
def headfeathers(bag, hs):
    eye = B.EYE
    for y, ph, L, W in ((.412, 0., .085, .034), (.402, .52, .075, .030), (.366, .26, .095, .036)):      # ขนหน้าผากเหนือโคนจะงอย 5 ใบเรียบร้อย
        c = A(0, y, 1.775); h = hs.out(c, A(math.sin(ph), 0, math.cos(ph)), .25)
        if h is None: continue
        p, nn = h; f = A(0, -1, .12); f = nrm(f - nn * (f @ nn)); C = arc(p + nn * .002, p + f * L * .5 + nn * L * .16, p + f * L + nn * L * .14)
        blade(bag, 'headf', B.hs(C), nn * A(0 if ph == 0 else 1, 1, 1), W, ('white',), th=.14, g=('head',))
    for r, (y, L, W, p0, p1) in enumerate(((.352, .055, .032, .0, 1.15), (.318, .065, .040, 1.5, 2.95), (.290, .085, .046, .0, 3.14), (.265, .105, .050, .4, 3.14))):
        r += 2
        n = max(3, int((p1 - p0) * .06 / (W * .66)))
        for j in range(n + 1):
            ph = p0 + (p1 - p0) * (j + (.5 if r % 2 else 0)) / n
            if ph > p1: continue
            c = A(0, y, 1.775); e = A(math.sin(ph), 0, math.cos(ph)); h = hs.out(c, e, .25)
            if h is None: continue
            p, nn = h; f = A(0, -1, -.05 - .25 * ss(1.4, 2.8, ph)); f = nrm(f - nn * (f @ nn))
            C = arc(p - nn * .004, p + f * L * .5 + nn * L * .10, p + f * L + nn * L * .11)
            if ((C[:, 0] > .025) & (((C[:, 1] - (eye[1] - .012)) / .075) ** 2 + ((C[:, 2] - eye[2]) / .036) ** 2 < 1)).any(): continue      # เว้นรอบตา
            blade(bag, 'headf', B.hs(C), nn * A(0 if ph < .02 else 1, 1, 1), W * 1.1, ('white',) if ph < 2.3 else ('frost',), g=('head',))
# ---------- คอ อก ลำตัว ----------
def bodyfeathers(bag, surf):
    C, T, d = axis_frames([s[:3] for s in B.SPINE]); S = d[-1]
    zs = lambda z: float(d[np.argmin(np.abs(C[:, 2] - z) + (C[:, 2] < .0) * 9)])
    rows = []; s = .055
    while s < S - .01:
        L = float(np.interp(s, [0, .15, .32, .44, .60, .80, .95, S], [.135, .160, .180, .225, .260, .255, .250, .24])); W = L * float(np.interp(s, [0, .3, .5, S], [.54, .54, .52, .44]))
        lift = float(np.interp(s, [0, .3, .5, S], [.020, .018, .030, .07])); rows.append((s, L, W, lift, 0., math.pi)); s += L * (.40 if s < .62 else .37)
    def colf(p, ph, r, j):
        z = p[2]; v = ph / math.pi      # v: 0 = หลัง, 1 = หน้าท้อง
        if z > 1.36: c = 'white' if v > .3 else 'frost'
        elif z > 1.10: c = 'white' if v > .45 else 'frost' if v > .28 else 'pale'
        elif z > .96: c = 'white' if v > .82 else 'frost' if v > .6 else 'sky'
        else: c = 'pale' if v > .80 else 'sky' if v > .6 else 'blue'
        return (c,)
    tile(bag, 'bodyf', surf, C, T, d, rows, colf)
    for k, s_ in enumerate(np.arange(.035, S, .046)):      # แนวกลางคอหน้า: ใบขาวซ้อนต่อเนื่องจากคางถึงอก
        i = int(np.searchsorted(d, s_)); c, t = C[i], T[i]
        if c[2] < 1.30 and k > 4: break
        u = nrm(A(0, -1, 0) - t * (-t[1])); h = surf.out(c, -u)
        if h is None: continue
        p, nn = h; f = nrm(t - nn * (t @ nn)); L = .11 + .006 * k; W = .058 + .0035 * k; a = p + nn * .010
        blade(bag, 'bodyf', arc(a, a + f * L * .5 + nn * .020, a + f * L + nn * .014), nn * A(0, 1, 1), W, ('white',), th=.10)
    # ขนแผงต้นคอชี้ออก (เงาหยักแบบแผ่นแบบ)
    for s_, L, lf, ph in ((.05, .19, .15, .20), (.15, .23, .14, .34), (.28, .26, .15, .24), (.40, .27, .18, .45)):
        i = int(np.searchsorted(d, s_)); c, t = C[i], T[i]; back = A(0, -1, 0); u = nrm(back - t * (back @ t)); x = nrm(np.cross(u, t)); x = x if x[0] > 0 else -x
        h = surf.out(c, u * math.cos(ph) + x * math.sin(ph))
        if h is None: continue
        p, nn = h; f = nrm(t - nn * (t @ nn) * .6); blade(bag, 'bodyf', arc(p, p + f * L * .5 + nn * L * lf * .5, p + f * L + nn * L * lf + A(0, -.01, .02)), A(1, .1, 0), L * .26, ('frost',))
    # กรอบอัญมณี: ใบเหลี่ยมรอบเพชร
    g = B.GEM
    for a, L, W in ((0.55, .13, .045), (1.25, .12, .044), (2.0, .14, .048), (2.75, .19, .055)):
        dx, dz = math.sin(a), math.cos(a); p0 = g + A(dx * .040, -.012, dz * .070); p1 = g + A(dx * (.040 + L * .55), -.030 - .04 * dx, dz * (.070 + L * .7)); p2 = g + A(dx * (.04 + L * .75), -.080 - .05 * dx, dz * (.07 + L))
        blade(bag, 'bodyf', arc(p0, p1, p2), (dx * .4, 1, 0), W, ('white', 'pale', 'cyan', 'pale'), th=.12)
    blade(bag, 'bodyf', arc(g + A(0, -.012, -.080), g + A(0, -.030, -.165), g + A(0, -.095, -.270)), (0, 1, -.1), .060, ('white', 'frost', 'cyan', 'frost'), th=.14)
# ---------- ต้นขา ----------
def thighfeathers(bag, surf):
    L_ = B.LEG; P = [L_['hip'] + A(0, -.01, .03), L_['knee'], (L_['knee'] + L_['hock']) / 2, L_['hock']]
    C, T, d = axis_frames(P); rows = [(.03, .16, .065, .12, 0, TAU - .4), (.09, .16, .065, .12, 0, TAU - .4), (.16, .15, .056, .09, 0, TAU - .4), (.23, .12, .046, .09, 0, TAU - .4)]
    for r, (s, L, W, lift, p0, p1) in enumerate(rows):
        i = int(np.clip(np.searchsorted(d, s), 0, len(C) - 1)); c, t = C[i], T[i]; u = nrm(A(0, -1, 0) - t * (-t[1])); x = nrm(np.cross(u, t)); x = x if x[0] > 0 else -x; n = int(round(TAU * .075 / (W * .7)))
        for j in range(n):
            ph = TAU * (j + .5 * (r % 2)) / n; e = u * math.cos(ph) + x * math.sin(ph); h = surf.out(c, e, .13)
            if h is None: continue
            p, nn = h; f = nrm(t * .6 + A(0, -.6, -.35)); f = nrm(f - nn * (f @ nn))
            cl = ('sky',) if r < 3 else ('pale',)
            blade(bag, 'thighf', arc(p - nn * .005, p + f * L * .5 + nn * L * lift, p + f * L + nn * L * lift * .9), nn, W, cl)
    a, b = L_['hock'], L_['foot']
    for k in range(6):      # เกล็ดใบแหลมไล่ลงตามแข้ง
        p = a + (b - a) * (.05 + .14 * k)
        for dx, dy in ((0, 1), (1, .1), (-1, .1)):
            n = nrm(A(dx, dy, .1)); r = p + n * .024; blade(bag, 'thighf', arc(r, r + (b - a) * .09 + n * .016, r + (b - a) * .19 + n * .010, 4), n, .040 - .002 * k, ('white',), th=.14, prof=((0, .35, .7, 1), (.8, 1., .65, 0)), tex='bodyW')
    for off, L in ((A(.006, -.040, .012), .17), (A(.024, -.026, -.016), .12)):      # เดือยน้ำแข็งหลังข้อเท้า
        p = L_['hock'] + off; blade(bag, 'thighf', arc(p, p + A(.01, -L * .55, .0), p + A(.02, -L * .80, L * .55)), (1, 0, 0), L * .24, ('frost',), th=.12, g=('hock',))
def toescales(bag):      # เกล็ดแผ่นซ้อนหลังนิ้ว 3 แผ่นต่อนิ้ว
    for i in range(4):
        P, d = B.foot_path(i)
        for j, rr in enumerate((.024, .019, .0165)):
            a, b = P[j], P[j + 1]; up = A(0, 0, 1.)
            blade(bag, 'feet', arc(a + up * (rr * .80), (a + b) / 2 + up * (rr * 1.12), b + (b - a) * .10 + up * (rr * .92)), (0, 0, 1), rr * 1.9, ('pale',), th=.16, prof=((0, .3, .65, 1), (.8, 1., .85, .12)), tex='bodyP', g=('toe', i))
# ---------- ปีก (ครึ่งเปิด ยกขึ้น) ----------
ARM = [A(.140, .100, 1.375), A(.345, -.120, 1.610), A(.505, -.245, 2.010), A(.650, -.480, 2.335), A(.750, -.700, 2.580)]      # ไหล่ ศอก ข้อมือ กลางมือ ปลายมือ
AU = [0, .26, .58, .80, 1.]
def arm(u):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(AU, np.array(ARM))(u)
# (u โคนบนแขน, ปลายใบ, กว้าง)  บน → ล่าง · ใบยาวสลับสั้น ให้ปลายแยกเป็นแฉก
PRIM = [(1.00, (.860, -1.050, 3.080), .120), (.96, (.940, -1.240, 2.760), .130), (.92, (1.060, -1.580, 2.930), .160), (.87, (1.040, -1.400, 2.500), .140), (.82, (1.180, -1.920, 2.490), .180),
        (.77, (1.080, -1.400, 2.150), .150), (.73, (1.150, -1.690, 2.070), .180), (.69, (1.060, -1.240, 1.850), .145), (.65, (1.130, -1.530, 1.710), .175), (.61, (1.020, -1.100, 1.610), .145), (.57, (1.060, -1.320, 1.450), .170)]
SEC = [(.535, (.940, -.900, 1.450), .130), (.495, (.940, -1.110, 1.300), .160), (.455, (.820, -.750, 1.360), .125), (.415, (.800, -.930, 1.210), .150), (.375, (.670, -.600, 1.290), .120), (.335, (.660, -.770, 1.160), .145), (.295, (.540, -.470, 1.250), .115),
       (.255, (.520, -.620, 1.140), .140), (.215, (.420, -.340, 1.240), .110), (.175, (.400, -.470, 1.130), .130), (.135, (.320, -.220, 1.230), .105), (.095, (.290, -.320, 1.130), .120), (.055, (.225, -.110, 1.190), .100)]
LENS = ((0, .14, .36, .58, .76, .90, 1), (.46, .80, 1.0, .94, .72, .42, 0.))
def wing(bag):
    Q = PRIM + SEC; U = np.array([q[0] for q in Q]); TIP = np.array([q[1] for q in Q], float); ROOT = arm(U); long_ = np.r_[[1.15 if i in (2, 4, 6, 8, 10) else 1.07 if i < 11 else 1. for i in range(len(Q))]]; TIP = ROOT + (TIP - ROOT) * long_[:, None]; LEN = np.linalg.norm(TIP - ROOT, axis=1); D = (TIP - ROOT) / LEN[:, None]
    o = np.argsort(U)
    def dirlen(u): return nrm(np.array([np.interp(u, U[o], D[o, c]) for c in range(3)])), float(np.interp(u, U[o], LEN[o]))
    def normal(u, d):
        tg = nrm(arm(min(u + .04, 1)) - arm(max(u - .04, 0))); n = nrm(np.cross(tg, d)); return n if n @ A(.6, .7, .1) > 0 else -n
    def lead(u, d): tg = nrm(arm(min(u + .04, 1)) - arm(max(u - .04, 0))); return nrm(tg - d * (tg @ d))
    for i, (u, tip, w) in enumerate(Q):      # ขนปลายปีก + ขนโคนปีก
        r, t = ROOT[i], TIP[i]; d = D[i]; L = LEN[i]; n = normal(u, d); n_ = n * (.010 if i % 2 else -.010)
        C = arc(r - d * .05 + n_, r + d * L * .36 + n_ + A(0, 0, -.045 * L), r + d * L * .72 + n_ + A(0, 0, -.050 * L), 8, t)
        blade(bag, 'wing', C, n, w * 1.25, ('sky',), th=.05, prof=LENS, ridge=.08, tex='covP' if i < 2 else f'rem{(i % 3)}', g=('rem', i))
    for side, frac, num, off, wd, pal in ((1, .64, 17, .026, .135, ('blue', 'deep', 'sky', 'deep')), (1, .43, 18, .046, .112, ('sky', 'blue', 'pale', 'sky')), (1, .24, 20, .064, .090, ('pale', 'sky', 'frost', 'pale')),
                                          (-1, .54, 17, .026, .130, ('sky', 'blue', 'pale', 'blue')), (-1, .27, 19, .048, .095, ('frost', 'pale', 'white', 'frost')), (-1, .17, 22, .066, .080, ('white',) * 4)):
        for j in range(num):
            u = .02 + .96 * (j + (.5 if frac in (.43, .27) else 0)) / num; d, L = dirlen(u); n = normal(u, d) * side; r = arm(u) + n * off - d * .03; k = L * frac * (1 + .20 * math.sin(j * 2.3 + frac * 9))
            C = arc(r, r + d * k * .5 + n * .012, r + d * k - n * off * .35 + A(0, 0, -.02 * k), 5); p = list(pal)
            blade(bag, 'wing', C, n, wd * 1.2 * (.75 if u > .93 else 1), ('sky',), th=.08, prof=((0, .2, .46, .70, .87, 1), (.55, .92, 1., .78, .48, 0.)), tex='covB' if frac > .4 else 'covP', g=('cov', u, frac))
    for j in range(30):      # ขนหุ้มขอบหน้าปีก (ขาว) สองด้าน ปิดแขน
        u = j / 30 * .98; d, L = dirlen(u); p = arm(u); tg = nrm(arm(min(u + .04, 1)) - arm(max(u - .04, 0))); ld = lead(u, d)
        if ld @ (arm(1) - arm(0)) < 0: ld = -ld
        fw = nrm(-d + A(0, 0, 0)); R = float(np.interp(u, [0, .3, .7, 1], [.072, .052, .040, .012])); k = float(np.interp(u, [0, .2, .8, 1], [.22, .33, .31, .20])) * (1 + .28 * math.sin(j * 2.6))
        dd = nrm(tg * .75 + d * .55)
        for side in (1, -1):
            n = normal(u, d) * side; a = p + fw * R * .55 + n * R * .45 + tg * (.012 if side < 0 else 0)
            blade(bag, 'wing', arc(a, a + dd * k * .5 + n * R * .65, a + dd * k + n * R * (.50 + .5 * (j % 3 == 0)) - d * .01), n * .9 + fw * .45, .100 + R * .50, ('white',), th=.12, tex='covW', g=('cov', u, .15))
    for j in range(24):      # ขนเล็กหุ้มท้องแขน (เฉพาะตัวละเอียด)
        u = .01 + .95 * j / 24; d, L = dirlen(u); p = arm(u); R = float(np.interp(u, [0, .3, .7, 1], [.040, .032, .022, .008])); n = normal(u, d); fw = nrm(-d - n * (-d @ n))
        for q, ang in enumerate((-.9, 0., .9, 2.3)):
            ov = -n * math.cos(ang) + fw * math.sin(ang); a = p + ov * R * 1.08 - d * .02 + nrm(arm(min(u + .04, 1)) - arm(max(u - .04, 0))) * .018 * (q % 2)
            blade(bag, 'wing', arc(a, a + d * .06 + ov * .012, a + d * .125 + ov * .006), ov, .070 - .02 * u, ('frost',), th=.08, tex='covW' if ang > 0 else 'covP', g=('cov', u, .12, 'hi'))
    for u, L, lf in ((.14, .26, .12), (.27, .30, .13), (.40, .26, .10), (.52, .32, .12), (.63, .30, .11), (.75, .28, .09), (.87, .24, .07)):      # ใบยกตามขอบหน้า
        d, _ = dirlen(u); tg = nrm(arm(min(u + .04, 1)) - arm(max(u - .04, 0))); p = arm(u) - d * .045; e = nrm(tg * .85 - d * .25)
        blade(bag, 'wing', arc(p, p + e * L * .5 - d * lf * .5, p + e * L - d * lf * .5 + d * .06), normal(u, d), .068, ('white',), th=.12, tex='covW', g=('cov', u, .15))
    bag.L.append(dict(kind='arm', part='wing', tex='arm', g=('arm',)))
    for i, (u, tip, w) in enumerate((( .05, (.20, -.26, 1.29), .10), (.11, (.33, -.36, 1.36), .11), (.17, (.44, -.52, 1.40), .10), (.02, (.11, -.22, 1.22), .08))):      # ขนสะบักคลุมโคนปีก
        r = arm(u) + A(.02, -.02, 0); t = A(*tip); t = r + (t - r) * 1.18; blade(bag, 'wing', arc(r, (r + t) / 2 + A(.06, 0, .04), t, 6), A(.7, .5, .4), w * 1.45, ('pale',), th=.09, tex='covP', g=('scap',))
# ---------- หาง ----------
PLUMES = [  # จุดผ่าน, กว้างสูงสุด, ปลายม้วน
    ([(.030, -.130, .880), (.070, -.420, .900), (.116, -.740, .815), (.160, -1.020, .725), (.223, -1.215, .775), (.230, -1.265, .905), (.216, -1.185, .980), (.208, -1.110, .930)], .200, True),
    ([(.055, -.140, .870), (.135, -.470, .790), (.300, -.860, .565), (.486, -1.240, .425), (.581, -1.560, .470), (.610, -1.820, .580)], .270, False),
    ([(.055, -.135, .835), (.158, -.420, .640), (.404, -.800, .350), (.716, -1.230, .165), (.932, -1.690, .145), (1.046, -2.040, .280), (1.040, -2.170, .470), (.999, -2.090, .560)], .255, True),
    ([(.030, -.120, .810), (.066, -.250, .545), (.130, -.430, .270), (.216, -.720, .110), (.324, -1.200, .085), (.419, -1.750, .095), (.510, -2.240, .200)], .270, False)]
PPC = ((0, .08, .25, .45, .65, .82, .93, 1), (.30, .55, .90, 1.0, .82, .62, .40, 0.))
PPL = ((0, .10, .28, .48, .64, .74, .85, .93, 1), (.30, .62, .98, .90, .66, .48, .30, .15, 0.))
def tail(bag):
    for pi, (P, W, curl) in enumerate(PLUMES):
        C = spline(P, 34); roll = 1.0 - .08 * pi; ch = 'A' if pi < 2 else 'B'; G = ('tail', ch)
        T = nrm(np.gradient(C, axis=0)); n = nrm(np.cross(T, A(1, 0, 0))); n = np.where(n[:, 2:3] < 0, -n, n)
        for i in range(1, 34):
            if n[i] @ n[i - 1] < 0: n[i] = -n[i]
        N = nrm(A(1, 0, 0) * math.sin(roll) + n * math.cos(roll)); N = nrm(N - T * (N * T).sum(1)[:, None]); S = np.cross(N, T); w = np.interp(np.linspace(0, 1, 34), *(PPC if curl else PPL)) * W
        bag.L.append(dict(kind='ribbon', part='tail', tex=f'ribbon{pi % 2}', g=G + (0., 1.), C=C, N=N, S=S, w=w))
        LEAF = ((0, .2, .46, .70, .87, 1), (.45, .95, 1., .66, .30, 0))
        for j, t in enumerate(np.linspace(.04, .66, 8)):      # ใบเปลวซ้อนสองข้างก้าน
            i = int(t * 33); side = 1 if j % 2 else -1; L = float(np.interp(t, [0, .3, .7], [.46, .55, .36])) * (1 + .15 * math.sin(j * 2.1 + pi)); p = C[i] + S[i] * side * w[i] * .22 + N[i] * .012 * (1 + j % 3)
            i2 = min(33, int((t + L * .55 / 2.3) * 33)); i3 = min(33, int((t + L / 2.3) * 33)); out = S[i] * side
            p1 = C[i2] + out * (w[i] * .42 + L * .10) + N[i2] * .030; p2 = C[i3] + out * (w[i] * .28 + L * .18) + N[i3] * .050 + A(0, 0, .03)
            blade(bag, 'tail', arc(p, p1, p2, 6), N[i], .130 * (1 - .32 * t), ('sky',), th=.08, prof=LEAF, ridge=.06, tex='tailA' if (j + pi) % 2 else 'tailB', g=G + (t, min(1., t + L / 2.3)))
        if curl:
            for j, t in enumerate((.58, .76)):
                i = int(t * 33); side = 1 if (j + pi) % 2 else -1; p = C[i]; i3 = min(33, i + 6); out = S[i] * side
                blade(bag, 'tail', arc(p, C[i + 3] + out * .09, C[i3] + out * .15 + A(0, 0, .09), 6), N[i], .065, ('white',), th=.1, prof=LEAF, tex='tailA', g=G + (t, i3 / 33))
        for j, (dx, dz, stop, wd) in enumerate(((.055, .055, .76, .070), (-.015, -.060, .62, .080))):
            m = 14; i = np.linspace(2, stop * 33, m).astype(int); g = np.linspace(0, 1, m)
            C2 = C[i] + A(dx, 0, dz) * (g ** .8)[:, None] + A(0, 0, 1) * (.045 * np.sin(g * 7 + pi + j * 2) * g)[:, None]
            blade(bag, 'tail', C2, (1, 0, .2), wd, ('white',), th=.10, prof=((0, .2, .52, .76, .9, 1), (.5, .85, 1., .82, .50, 0)), tex='tailB' if j else 'tailA', g=G + (2 / 33, stop))
    for j, (x, z, dx, dy, dz, L) in enumerate(((.02, .945, .03, -1, .06, .34), (.07, .925, .16, -1, -.05, .40), (.11, .885, .28, -1, -.22, .42), (.125, .835, .34, -1, -.45, .42), (.11, .785, .28, -1, -.75, .46),
                                              (.07, .755, .18, -.8, -1, .50), (.02, .745, .03, -.65, -1, .46), (.02, .920, .03, -1, -.30, .55), (.06, .870, .14, -1, -.55, .60), (.04, .815, .08, -1, -.95, .62),
                                              (.09, .905, .25, -1, .12, .36), (.05, .960, .10, -1, .22, .28))):
        p = A(x, -.085, z); d = nrm(A(dx, dy, dz)); n = nrm(A(1, 0, 0) + np.cross(d, A(1, 0, 0)) * (.8 if d[1] < 0 else -.8)); n = n if n[0] > 0 else -n
        blade(bag, 'tail', arc(p, p + d * L * .5 + A(0, 0, .06), p + d * L + A(0, -.03, .01), 7), n, .10 + .04 * L, ('sky',), th=.08, ridge=.08, prof=((0, .22, .5, .74, .9, 1), (.5, .93, 1., .76, .45, 0.)), tex='bodyS' if j % 3 else 'bodyP', g=('tail', 'A'))
def build(body, head, feet):
    bag = Bag(); hs = Surf([head]); bs = Surf([body])
    crest(bag); headfeathers(bag, hs); bodyfeathers(bag, bs); thighfeathers(bag, bs); toescales(bag); wing(bag); tail(bag)
    return bag
