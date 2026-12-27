# ร่างผลึกเจ้าแห่งจักรวาล: ลำตัวต่อเนื่อง + มือ + รองเท้า + หน้ากากไร้หน้า · ทำครึ่งขวา (x>0) แล้วกลับด้าน
import sys, os, math, numpy as np
from scipy.spatial import ConvexHull
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import Clay, reduce, bez, tube, frames, grid, nrm, A, reset, bmesh, bpy
TAU = math.tau
# ---------- สัดส่วนวัดจากภาพหมุนรอบตัว (หน้า/ข้าง: สูง 3.0 ม. ถึงยอดมงกุฎ) ----------
HEIGHT = 3.0                                   # พื้นรองเท้า → ยอดหอกมงกุฎ
HEAD_TOP, CHIN = 2.74, 2.365                   # หัวราว 1/8 ของความสูง
HEAD_HW, HEAD_DEPTH = .122, .28                # ครึ่งกว้างหัว · ความลึกหัว
SHOULDER_HW, PAULDRON_HW = .46, .56            # ครึ่งกว้างไหล่ (กล้าม) · ปลายเกราะไหล่
CHEST_HW, WAIST_HW, HIP_HW = .280, .158, .220
CHEST_DEPTH, WAIST_DEPTH, HIP_DEPTH = .33, .23, .27      # ความลึกจากภาพด้านข้าง
SHO, ELB, WRI = A(.385, -.02, 2.17), A(.568, -.045, 1.815), A(.678, .005, 1.505)
HIP, KNE, ANK = A(.125, -.01, 1.50), A(.215, .012, .86), A(.268, -.025, .25)
TOE = A(.372, .255, .022); HAND_LEN = .30
CROWN_C, CROWN_R, CROWN_TOP = A(0, -.045, 2.655), .17, 3.0
CORE_X, CORE_Z = .012, 2.135                   # แก้วใจกลางอก
RING_C, RING_R1, RING_R2 = A(0, -.035, 2.13), .502, .466; RING_TILT, RING_LEAN = (41., 35.), (19., -12.)      # เอียงจากแนวราบ · เอนเผยหน้าวง
WRING_C, WRING_R = A(.655, .0, 1.600), .175
CAPE_TOP, CAPE_TIP = 1.60, A(.62, -.16, .30)   # ผ้าคลุม: ขอบบน · ปลายแหลม (กว้างสุดราว ±.66 ถอยหลัง .55)
CAPE_BACK = -.55
class Piece:
    def __init__(s, V, F, mat, bone, mir=True, smooth=False, tag='', st=None):
        s.V = np.asarray(V, float); s.F = [list(map(int, f)) for f in F]; s.kind = ''; s.mat = [mat] * len(s.F) if isinstance(mat, str) else list(mat); s.bone, s.mir, s.smooth, s.tag = bone, mir, smooth, tag; s.st = st
    def ntri(s): return sum(len(f) - 2 for f in s.F) * (2 if s.mir else 1)
OUT = []
def put(*a, **k): p = Piece(*a, **k); OUT.append(p); return p
def sdf(C, P):      # ระยะถึงผิวดิน (สูตรเดียวกับตอนทำตาข่าย)
    P = np.asarray(P, float); f = np.full(P.shape[:-1], 9.)
    for op, fn, k, a, b in C.L:
        d = fn(P); k = max(k, 1e-6)
        if op == '+': e = np.maximum(k - np.abs(f - d), 0) / k; f = np.minimum(f, d) - e ** 3 * k / 6
        else: d = -d; e = np.maximum(k - np.abs(f - d), 0) / k; f = np.maximum(f, d) + e ** 3 * k / 6
    return f
def cast(C, o, d, far=.5, n=240):      # ยิงจากนอกเข้าหาแกน: จุดผิวนอกสุดตามทิศ d จาก o (หลายจุดได้)
    o = np.atleast_2d(o).astype(float); d = nrm(np.atleast_2d(d).astype(float)); o, d = np.broadcast_arrays(o, d); t = np.linspace(far, 0, n); P = o[:, None] + d[:, None] * t[None, :, None]; F = sdf(C, P); ins = F < 0; i = np.argmax(ins, 1); hit = ins.any(1); i = np.maximum(i, 1); r = np.arange(len(o)); a, b = F[r, i - 1], F[r, i]; w = np.clip(a / np.where(np.abs(a - b) < 1e-9, 1, a - b), 0, 1); tt = t[i - 1] + (t[i] - t[i - 1]) * w; tt = np.where(hit, tt, 0); return o + d * tt[:, None]
def vol(V, F):      # ให้หน้าหันออก
    s = 0; c = V.mean(0)
    for f in F:
        for k in range(1, len(f) - 1): s += np.dot(V[f[0]] - c, np.cross(V[f[k]] - c, V[f[k + 1]] - c))
    return F if s > 0 else [f[::-1] for f in F]
LINES = []      # เส้นขอบเหลี่ยมผลึก (ให้ช่างสีวาดเส้นเรือง): (จุด, ครึ่งกว้าง, ความสว่าง)
def line(P, w=.0024, g=1.):
    P = np.asarray(P, float); W = np.broadcast_to(w, (len(P),)); Q, V = [], []
    for i in range(len(P) - 1):
        n = max(2, int(np.linalg.norm(P[i + 1] - P[i]) / .0015)); t = np.linspace(0, 1, n)[:, None]; Q.append(P[i] * (1 - t) + P[i + 1] * t); V.append(W[i] * (1 - t[:, 0]) + W[i + 1] * t[:, 0])
    LINES.append((np.concatenate(Q), np.concatenate(V), g))
def clay_piece(C, sm, n, mat, bone, mir=True, tag='', floor=False):
    V, Q = C.mesh(sm, half=mir); v, f = reduce(V, Q, n, half=mir)
    if floor: v[:, 2] = np.maximum(v[:, 2], 0)
    return put(v, f, mat, bone, mir=mir, tag=tag)
# ---------- ลำตัว แขน ขา รองเท้า ----------
def bodyclay(h=.0068):
    C = Clay(h)
    def E(c, r, k=.02, **kw): C.ell(c, r, k, **kw)
    def B(a, b, r0, r1, k=.02, **kw): C.bone(a, b, r0, r1, k, **kw)
    # อกรูปตัว V เอวคอด
    E((0, -.025, 2.09), (.245, .145, .205), .06); E((0, -.04, 2.215), (.296, .125, .108), .06)
    B((0, -.008, 1.96), (0, -.012, 1.68), .155, .128, .07, fl=((0, 1, 0), .76)); E((0, -.015, 1.53), (.20, .132, .135), .06)
    E((.125, .070, 2.142), (.140, .072, .090), .03, R=rz(-13, 'y'))
    B((0, .040, 1.93), (0, .035, 1.62), .082, .068, .05)
    B((.235, -.048, 2.12), (.092, -.05, 1.76), .100, .054, .04)      # ปีกหลัง
    E((.115, -.115, 2.15), (.11, .055, .12), .03, R=rz(18, 'y'))
    E((.09, -.078, 1.50), (.108, .088, .115), .03)
    B((0, -.03, 2.22), (0, -.005, 2.47), .082, .062, .04); B((.04, -.045, 2.36), (.29, -.035, 2.245), .054, .072, .045)      # คอ บ่า
    B((.028, .030, 2.42), (.068, .034, 2.27), .024, .024, .016)
    B((.20, -.025, 2.205), SHO, .11, .092, .05)
    # แขน
    E(SHO + A(.045, 0, -.012), (.115, .112, .132), .02, R=rz(-25, 'y'))
    U = ELB - SHO
    B(SHO, ELB, .082, .060, .025); E(SHO + U * .52 + A(.004, .030, 0), (.062, .058, .13), .02, R=rz(-27, 'y')); E(SHO + U * .46 + A(-.004, -.034, 0), (.066, .060, .14), .02, R=rz(-27, 'y'))
    F = WRI - ELB
    B(ELB, WRI - F * .06, .062, .030, .018); E(ELB + F * .28 + A(.012, .004, 0), (.076, .068, .125), .02, R=rz(-20, 'y')); E(ELB + A(.004, -.04, .005), (.035, .035, .045), .012)
    # ขา
    T = KNE - HIP
    B(HIP + A(.014, 0, .02), KNE, .143, .076, .04); E(HIP + T * .36 + A(.016, .030, 0), (.104, .092, .26), .025, R=rz(-8, 'y'))
    E(HIP + T * .40 + A(.004, -.042, 0), (.108, .092, .24), .025, R=rz(-8, 'y')); E(KNE + A(0, .030, .005), (.060, .054, .085), .016)
    S = ANK - KNE
    B(KNE, ANK, .076, .055, .018); E(KNE + S * .28 + A(.008, -.036, 0), (.090, .094, .18), .022, R=rz(-5, 'y'))
    B(ANK + A(0, 0, .14), ANK + A(.0, -.005, -.12), .056, .048, .016)
    return C
def nrmsurf(C, P):      # แนวผิวจากความชันของระยะ
    return nrm(np.stack([sdf(C, P + e) - sdf(C, P - e) for e in np.eye(3) * .004], -1))
def pf(x, z, back=False):      # จุดผิวหน้า/หลังของร่างฐาน
    return lambda C: cast(C, A(x, -.01, z), A(0, -1 if back else 1, 0))[0]
def pl_(a, b, t, ang, far=.16):      # รอบแขนขา: ang 0 = ออกข้าง, 90 = หน้า
    a, b = A(*a), A(*b); ax = nrm(b - a); e1 = A(1, 0, 0); e1 = nrm(e1 - ax * (e1 @ ax)); e2 = np.cross(ax, e1); e2 = e2 if e2[1] > 0 else -e2; r = math.radians(ang); return lambda C: cast(C, a + (b - a) * t, e1 * math.cos(r) + e2 * math.sin(r), far=far)[0]
def arm(t, ang): return pl_(SHO, ELB, t, ang, .17)
def farm(t, ang): return pl_(ELB, WRI, t, ang, .14)
def thigh(t, ang): return pl_(HIP, KNE, t, ang, .20)
def shin(t, ang): return pl_(KNE, ANK, t, ang, .18)
def PLATES():      # (เส้นรอบแผ่น, ความนูน)
    f, k = pf, lambda x, z: pf(x, z, True)
    return [
        ([f(.012, 2.215), f(.12, 2.232), f(.235, 2.185), f(.230, 2.105), f(.135, 2.048), f(.012, 2.068)], .020),
        ([f(.010, 1.985), f(.092, 2.005), f(.108, 1.945), f(.090, 1.915), f(.010, 1.910)], .016),
        ([f(.010, 1.890), f(.090, 1.896), f(.102, 1.835), f(.082, 1.808), f(.010, 1.812)], .016),
        ([f(.010, 1.792), f(.080, 1.790), f(.086, 1.725), f(.050, 1.650), f(.010, 1.645)], .016),
        ([f(.122, 2.010), f(.200, 2.050), f(.175, 1.945), f(.128, 1.925)], .012),
        ([f(.118, 1.905), f(.170, 1.930), f(.142, 1.800), f(.116, 1.822)], .012),
        ([f(.108, 1.780), f(.140, 1.775), f(.155, 1.640), f(.085, 1.590), f(.092, 1.680)], .014),
        ([k(.012, 2.335), k(.135, 2.255), k(.060, 2.150), k(.012, 2.040)], .018),
        ([k(.085, 2.175), k(.230, 2.215), k(.225, 2.100), k(.105, 2.080)], .018),
        ([k(.130, 2.060), k(.240, 2.070), k(.140, 1.900), k(.055, 1.770), k(.060, 1.940)], .016),
        ([k(.010, 2.010), k(.045, 1.950), k(.048, 1.680), k(.010, 1.640)], .013),
        ([arm(.02, 25), arm(.14, 75), arm(.34, 40), arm(.45, 0), arm(.30, -35), arm(.08, -55)], .018),
        ([arm(.30, 100), arm(.55, 130), arm(.86, 100), arm(.66, 65), arm(.42, 70)], .016),
        ([arm(.48, 5), arm(.62, 35), arm(.95, 5), arm(.70, -30)], .012),
        ([arm(.30, -100), arm(.55, -55), arm(.90, -95), arm(.62, -135)], .016),
        ([farm(.04, 30), farm(.20, 70), farm(.55, 20), farm(.22, -25)], .014),
        ([farm(.05, 110), farm(.25, 140), farm(.55, 100), farm(.25, 75)], .012),
        ([thigh(.10, 95), thigh(.34, 122), thigh(.80, 100), thigh(.88, 88), thigh(.66, 68), thigh(.26, 66)], .020),
        ([thigh(.14, 40), thigh(.30, 55), thigh(.62, 52), thigh(.90, 35), thigh(.55, -5), thigh(.22, -5)], .016),
        ([thigh(.45, 140), thigh(.66, 122), thigh(.93, 118), thigh(.86, 155), thigh(.66, 165)], .018),
        ([thigh(.16, -90), thigh(.34, -50), thigh(.88, -80), thigh(.55, -115)], .016),
        ([thigh(.20, -135), thigh(.45, -130), thigh(.86, -110), thigh(.55, -165)], .012),
        ([shin(.04, -70), shin(.22, -35), shin(.55, -82), shin(.26, -95)], .016),
        ([shin(.04, -112), shin(.26, -100), shin(.52, -105), shin(.22, -145)], .016)]
def hullfn(P):
    E = ConvexHull(P).equations
    return lambda X: (X @ E[:, :3].T + E[:, 3]).max(-1)
def crystalize(C):
    base = Clay(C.h); base.L = list(C.L); out = []; M = A(-1, 1, 1)
    for O, hgt in PLATES():
        S = np.array([f(base) for f in O]); N = nrmsurf(base, S); c = S.mean(0)
        Q = cast(base, S + (c - S) * .34 - N * .05, N, far=.11); NQ = nrmsurf(base, Q)
        mid = cast(base, c[None] - N.mean(0) * .06, N.mean(0), far=.14); P = np.concatenate([S - N * .006, Q + NQ * hgt * 1.3, mid + nrmsurf(base, mid) * hgt * 1.45, S - N * .045])
        fn = hullfn(P); lo, hi = P.min(0), P.max(0); C.add(fn, lo, hi, .007)
        if lo[0] < .02: C.add(lambda X, fn=fn: fn(X * M), A(-hi[0], lo[1], lo[2]), A(-lo[0], hi[1], hi[2]), .007)
        out.append((S, N, hgt))
    return out
def spline(P, n):      # Catmull-Rom ผ่านจุด
    P = np.asarray(P, float); Q = np.concatenate([P[:1], P, P[-1:]]); out = []
    t = np.linspace(0, len(P) - 1, n); i = np.minimum(t.astype(int), len(P) - 2); u = (t - i)[:, None]; p0, p1, p2, p3 = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return .5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - 3 * p2 + p3 - p0) * u ** 3)
def onsurf(C, P, far=.11):
    N = np.array([nrmsurf(C, p) for p in P]); Q = cast(C, P - N * .05, N, far=far, n=200); bad = np.linalg.norm(Q - P, axis=1) > .045; return np.where(bad[:, None], P, Q)
def organic(C, ctrl, rng, wmax=.0028, g=.95, branch=2, wob=.006):      # เส้นโค้งตามผิว กว้างไม่เท่ากัน ปลายเรียวหาย + กิ่งแตก
    L = np.linalg.norm(np.diff(ctrl, axis=0), axis=1).sum(); n = max(8, int(L / .012)); P = spline(ctrl, n); t = np.linspace(0, 1, n)
    P = P + rng.normal(0, wob * .5, P.shape) * np.sin(math.pi * t)[:, None] + np.sin(t * L * 55 + rng.uniform(0, 6))[:, None] * rng.normal(0, wob, 3) * np.sin(math.pi * t)[:, None]
    P = onsurf(C, P); w = .00015 + wmax * np.sin(math.pi * t) ** .6 * np.clip(.7 + .45 * np.sin(t * rng.uniform(7, 13) + rng.uniform(0, 6)), .25, 1.15); line(P, w, g)
    for _ in range(branch):
        i = int(rng.uniform(.15, .8) * (n - 2)); d = nrm(P[i + 1] - P[i]); nn = nrmsurf(C, P[i]); side = nrm(np.cross(nn, d)) * rng.choice([-1, 1]); B_ = [P[i]]; m = rng.integers(3, 7)
        for j in range(m): p = B_[-1] + (side * .65 + d * .6) * .013 + rng.normal(0, .0055, 3); nn = nrmsurf(C, p); B_.append(cast(C, p - nn * .04, nn, far=.09)[0])
        line(np.array(B_), np.linspace(w[i] * .6, .00012, len(B_)), g * .85)
def plate_lines(C, plates):      # ขอบกล้ามเนื้อ: โค้งสองช่วงต่อแผ่น ไม่ปิดเป็นกรอบ
    rng = np.random.default_rng(11)
    for S, N, hgt in plates:
        S = np.asarray(S); n = len(S); start = rng.integers(n)
        for k0, ln in ((start, max(2, n // 2)), (start + n // 2 + 1, max(1, n // 3))):
            ctrl = [S[(k0 + j) % n] for j in range(ln + 1)]
            mid = [ctrl[0]]
            for p, q in zip(ctrl[:-1], ctrl[1:]): mid += [(p + q) / 2 + rng.normal(0, .007, 3), q]
            organic(C, np.array(mid), rng, rng.uniform(.0017, .0030), .92, branch=int(rng.integers(0, 3)), wob=.004)
def rz(deg, ax='z'):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    if ax == 'x': return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if ax == 'y': return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
# ---------- มือ: ฝ่ามือ + 4 นิ้ว + หัวแม่มือ (แบเปิดอย่างสง่า) ----------
HANDK = 1.13
HU = nrm(A(.10, .085, -1.)); HPn = A(-1, .12, 0); HPn = nrm(HPn - HU * (HPn @ HU)); HS = nrm(A(0, 1, 0) - HU * HU[1] - HPn * HPn[1])      # ตามนิ้ว · หันฝ่ามือ · ไปทางหัวแม่มือ
def hp(u, s, p): return WRI + (HU * u + HS * s + HPn * p) * HANDK
FINGERS = []
def handclay():
    C = Clay(.0036); FINGERS.clear()
    def seg(a, b, r0, r1, k=.006, **kw): C.bone(hp(*a), hp(*b), r0 * HANDK, r1 * HANDK, k, **kw)
    seg((-.035, 0, 0), (.02, 0, 0), .029, .031, .012)
    for s, l in ((.033, .96), (.011, 1.07), (-.012, 1.01), (-.035, .82)):
        K0 = (.096, s, -.002); K1 = (.096 + .074 * l, s * 1.45, .004); K2 = (.096 + .132 * l, s * 1.72, .016); K3 = (.096 + .185 * l, s * 1.90, .037)
        C.bone(hp(.012, s * .5, 0), hp(*K0), .022, .0145, .010)
        seg(K0, K1, .0128, .0098, .003); seg(K1, K2, .0107, .0083, .0015); seg(K2, K3, .0090, .0022, .0015)
        for q, r in ((K0, .0142), (K1, .0122), (K2, .0102)): C.ell(hp(*q), (r * HANDK,) * 3, .002, mir=False)
        FINGERS.append((K0, K1, K2, K3))
    T0, T1, T2, T3 = (.025, .030, .008), (.080, .072, .018), (.128, .090, .030), (.172, .099, .046)
    seg(T0, T1, .027, .0145, .012); seg(T1, T2, .0138, .0103, .003); seg(T2, T3, .0102, .0024, .0015); FINGERS.append((T0, T1, T2, T3))
    for q, r in ((T1, .0158), (T2, .012)): C.ell(hp(*q), (r * HANDK,) * 3, .002, mir=False)
    return C
# ---------- หน้ากากผลึกไร้หน้า: ระนาบเหลี่ยมวางเอง · คางยาวแหลม สันกลาง ร่องตาเฉียง ----------
MV = dict(a=(0, -.050, 2.752), b=(0, .045, 2.748), d=(0, .100, 2.698), s=(0, .122, 2.628), g=(0, .114, 2.580), n=(0, .122, 2.500), m=(0, .112, 2.445), q=(0, .094, 2.345), u=(0, .035, 2.405), y=(0, -.055, 2.43), x=(0, -.125, 2.56), w=(0, -.135, 2.675),
    B=(.040, .036, 2.742), E=(.038, .092, 2.674), H=(.018, .111, 2.553), J=(.078, .083, 2.600), Jb=(.078, .083, 2.5975), Ei=(.0435, .0992, 2.567), I=(.082, .074, 2.636), L=(.056, .090, 2.492), P=(.020, .100, 2.412),
    C=(.074, -.012, 2.712), F=(.092, .040, 2.655), K=(.090, .038, 2.535), O=(.046, .064, 2.425), R=(.098, -.036, 2.625), S=(.085, -.022, 2.515), T=(.055, -.012, 2.442), U=(.070, -.100, 2.678), V=(.066, -.100, 2.545), Cb=(.052, -.075, 2.732))
MF = 'abB aBCb CbBC bdEB BEF BFC dsE sIE EIF sgH sHI HJI HJEi.g JJbEi.g gHn HEiL HLn EiJbL JbKL IJF JKF JJbK nmP nPL mqP PqO POL LOK CFR CRU CUCb FKR KSR KOT KTS aCbw CbUw URV UVx wUx RSV STV VTy xVy quO OuT uyT'
def names(t):
    out, i = [], 0
    while i < len(t):
        k = t[i:i + 2] if t[i:i + 2] in MV else t[i]; out.append(k); i += len(k)
    return out
def front_y(C, pts):      # (x, z) → จุดผิวด้านหน้า
    o = np.array([(x, 0, z) for x, z in pts], float); return cast(C, o, A(0, 1, 0))
def star(c, n, r_up, r_side, r_dn, th, mat, bone, mir=False, up=(0, 0, 1), waist=.16):      # ดาวสี่แฉกนูน
    c = A(*c); n = nrm(A(*n)); v = A(*up); v = nrm(v - n * (v @ n)); u = np.cross(v, n); m = min(r_up, r_side)
    O = [v * r_up, (u + v) * m * waist, u * r_side, (u - v) * m * waist, -v * r_dn, (-u - v) * m * waist, -u * r_side, (-u + v) * m * waist]
    V = np.array([c + o for o in O] + [c + n * th, c - n * th * .4]); F = [[i, (i + 1) % 8, 8] for i in range(8)] + [[(i + 1) % 8, i, 9] for i in range(8)]
    return put(V, vol(V, F), mat, bone, mir=mir, tag='glow')
HPIV, HK = A(0, 0, 2.40), .93
def hx(p): return HPIV + (np.asarray(p, float) - HPIV) * HK
def head():
    n0 = len(OUT); K = list(MV); V = np.array([MV[k] for k in K], float); F, M = [], []; c = A(0, -.01, 2.57)
    for t in MF.split():
        glow = t.endswith('.g'); f = [K.index(k) for k in names(t.split('.')[0])]
        for i in range(1, len(f) - 1): F.append([f[0], f[i], f[i + 1]]); M.append('glow' if glow else 'mask')
    b = bmesh.new(); bv = [b.verts.new(v) for v in V]
    for q, m in zip(F, M): b.faces.new([bv[i] for i in q]).material_index = m == 'glow'
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); b.verts.index_update(); F = [[v.index for v in f.verts] for f in b.faces]; M = ['glow' if f.material_index else 'mask' for f in b.faces]; b.free()
    if sum(np.dot(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]), V[f].mean(0) - c) for f in F) < 0: F = [f[::-1] for f in F]
    put(V, F, M, 'head', tag='head')
    for path, w, g in ((('q', 'O', 'K', 'F'), .0022, .8), (('s', 'I', 'F', 'C'), .0022, .8), (('n', 'm', 'q'), .0018, .7), (('Jb', 'L', 'P', 'q'), .0018, .8), (('b', 'd', 's'), .002, .7), (('H', 'n'), .0014, .6), (('K', 'S', 'T', 'O'), .0018, .5), (('C', 'R', 'S'), .0018, .5), (('a', 'w', 'x', 'y'), .002, .5)):
        line(hx([MV[k] for k in path]), w, g)
    for p in OUT[n0:]: p.V = hx(p.V)
def lighten(p, f):
    c = np.array([p.V[q].mean(0) for q in p.F]); p.mat = ['crystal_hi' if f(x) else 'crystal' for x in c]
def hands(): p = clay_piece(handclay(), 1, 3400, 'crystal', 'hand.R', tag='hand'); p.mat = ['crystal_hi'] * len(p.F)
# รองเท้าเกราะ: หน้าตัดเหลี่ยมเรียงจากส้นถึงปลายแหลม (ปลายเท้ากางออก)
def loft(R, mat, bone, mir=True, tag='body', capa=True, capb=True):
    R = np.asarray(R, float); n, m = R.shape[:2]; V = R.reshape(-1, 3); F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)]
    if capa: F.append(list(range(m))[::-1])
    if capb: F.append([(n - 1) * m + j for j in range(m)])
    return put(V, vol(V, F), mat, bone, mir=mir, tag=tag)
def boots():
    R = []
    # (y, ครึ่งกว้าง, ล่าง, สูง, เยื้อง x)
    for y, w, z0, z1, dx in ((-.118, .012, .012, .045, -.004), (-.095, .048, .0, .135, -.004), (-.035, .066, .0, .225, 0), (.035, .068, .0, .165, .016), (.105, .074, .0, .105, .042), (.165, .066, .0, .078, .066), (.235, .030, .006, .046, .092), (.305, .001, .026, .030, .118)):
        x = ANK[0] + dx; h = z1 - z0
        R.append([(x - w * .72, y, z0), (x + w * .72, y, z0), (x + w, y, z0 + h * .34), (x + w * .60, y, z0 + h * .76), (x, y, z1), (x - w * .60, y, z0 + h * .76), (x - w, y, z0 + h * .34)])
    loft(R, 'crystal_hi', 'foot.R')
    R0 = np.array(R); from gear import shell
    for i0, i1, lift in ((2, 4, .010), (4, 6, .008)):      # แผ่นเกราะซ้อนหลังเท้า ขอบทอง
        Q = R0[i0:i1 + 1][:, [2, 3, 4, 5, 6]].copy(); c = R0[i0:i1 + 1].mean(1, keepdims=True); Q = Q + nrm(Q - c) * lift
        shell(Q, .006, 'greave', 'foot.R', rim=.0048, ref=lambda G, c=c: c.reshape(-1, 3).mean(0) - A(0, 0, .05), tag='armor')
    from gear import wire
    R = np.array(R)
    for j in (2, 6): wire(R[1:, j], .0065, 'foot.R', True, 'trim', tag='armor')
BODY = {}
def body():
    LINES.clear(); C = bodyclay(); BODY['plates'] = crystalize(C); BODY['C'] = C; lighten(clay_piece(C, 1, 11500, 'crystal', 'auto', tag='body'), lambda c: c[2] < .34)
    boots()
    plate_lines(C, BODY['plates'])
    # แก้วใจกลางอก: ดวงกลางสว่าง วงบาง 2 ชั้น รัศมี 8 เส้น แล้วแตกเป็นรอยร้าว
    from gear import wire
    s = front_y(C, [(CORE_X, CORE_Z)])[0]; BODY['core'] = s; s = s + A(0, .006, 0)
    n = 12; a = np.linspace(0, TAU, n, endpoint=False); e = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
    for rad, y0, y1, mat, kk in ((.058, -.025, .004, 'crystal_hi', .80), (.034, 0, .028, 'core', .40)):
        V = np.concatenate([s + e * rad + A(0, y0, 0), s + e * rad * kk + A(0, y1, 0)]); F = [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)] + [list(range(n, 2 * n)), list(range(n))[::-1]]
        put(V, vol(V, F), mat, 'chest', mir=False, tag='core')
    for rad, r in ((.052, .0042), (.078, .0032)):
        a = np.linspace(0, TAU, 24, endpoint=False); P = front_y(C, list(zip(CORE_X + np.cos(a) * rad, CORE_Z + np.sin(a) * rad))) + A(0, .006, 0); P[:, 1] = np.maximum(P[:, 1], s[1] - .012); wire(P, r, 'chest', False, 'glow_soft', close=True, tag='core')
    for i in range(8):
        an = TAU * i / 8 + math.pi / 2; d = A(math.cos(an), 0, math.sin(an)); L = .125 if i % 2 == 0 else .085; t = np.linspace(.045, .045 + L, 6); P = front_y(C, [(CORE_X + d[0] * q, CORE_Z + d[2] * q) for q in t]) + A(0, .006, 0); P[0, 1] = max(P[0, 1], s[1])
        wire(P, np.linspace(.0062, .0008, 6), 'chest', False, 'glow_soft', tag='core')
    cracks(C)
    return C
def cracks(C):      # รอยร้าวเรืองแตกกิ่งจากแก้วอกไป อก ไหล่ ท้อง แขน ต้นขา
    rng = np.random.default_rng(7); f, k = pf, lambda x, z: pf(x, z, True)
    T = [[f(.04, 2.19), f(.12, 2.215), f(.215, 2.20), arm(.10, 55), arm(.35, 70), arm(.62, 40), arm(.95, 55), farm(.2, 45), farm(.5, 70)],
         [f(.05, 2.09), f(.11, 2.04), f(.16, 1.97), f(.15, 1.87), f(.175, 1.78)], [f(.008, 2.05), f(.012, 1.93), f(.006, 1.80), f(.02, 1.68)],
         [f(.10, 1.60), thigh(.18, 110), thigh(.38, 92), thigh(.55, 105), thigh(.78, 75), thigh(.92, 90)], [thigh(.25, 30), thigh(.45, 20), thigh(.68, 40)], [k(.02, 2.20), k(.09, 2.09), k(.16, 1.98), k(.12, 1.85)]]
    for t in T: organic(C, np.array([q(C) for q in t]), rng, .0030, 1., branch=5, wob=.009)
    for t in ([arm(.05, 8), arm(.35, -8), arm(.7, 12), arm(.95, -4)], [farm(.1, -5), farm(.45, 14), farm(.8, -6)], [thigh(.12, 4), thigh(.4, -10), thigh(.65, 8), thigh(.9, -4)], [arm(.2, 110), arm(.55, 80), arm(.85, 105)]):
        organic(C, np.array([q(C) for q in t]), rng, .0024, .8, branch=2, wob=.006)
