# เทพสายฟ้า: ผิวกล้ามเนื้อต่อเนื่อง + มือ เท้า หัว ผม เครา
# ชิ้นส่วน = Piece(V, F, mat, bone, mir) · ทำครึ่งขวา (x>0) แล้ว mir=True กลับด้าน · หน้า +Y บน +Z ขวา +X หน่วยเมตร
# bone = ชื่อกระดูก (ชิ้นแข็ง) หรือ 'body' 'skin' 'fist' 'openhand' 'foot' 'head' 'beard' 'hair' 'cloth_*' (rig.py คิดน้ำหนัก)
import sys, os, math, numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import Clay, reduce, bez, tube, frames, grid, nrm, A, reset, bmesh, bpy, Vector, BVHTree, vn
TAU = math.tau
# ---------- สัดส่วนวัดจากภาพออกแบบ (หน้า/ข้าง/หลัง: 230 px = 1 ม.) ----------
HEIGHT = 3.00                      # พื้น → ยอดมงกุฎ
HF = A(0, .12, -.03)               # หัวยื่นไปหน้า
HEAD = A(0, .075, 2.35) + HF       # กลางกะโหลก
SHO, ELB, WRI = A(.63, -.22, 1.95), A(.90, -.31, 1.47), A(1.01, -.20, 1.07)
GRIP = A(1.035, -.15, .85)         # กลางกำปั้นขวา (แกนด้ามค้อน)
HIP, KNE, ANK = A(.25, -.07, 1.24), A(.43, -.02, .70), A(.57, -.09, .22)
HALO_C, HALO_R, HALO_TILT = A(0, -.71, 2.14), .525, 15.      # ศูนย์, รัศมีกลางวง, องศาเอนหลัง
BELT_Z = 1.37
FIST_AXIS = nrm(A(0, 1.0, -.25))   # แกนด้ามค้อนในกำปั้น (ท้าย → หัว)
SHAFT_R = .056
class Piece:
    def __init__(s, V, F, mat, bone, mir=True, smooth=False, tag='', low=None, st=None):
        s.V = np.asarray(V, float); s.F = [list(map(int, f)) for f in F]; s.mat = [mat] * len(s.F) if isinstance(mat, str) else list(mat); s.bone, s.mir, s.smooth, s.tag, s.low = bone, mir, smooth, tag, low
        s.st = np.full((len(s.V), 2), 9.) if st is None else np.asarray(st, float)
    def ntri(s): return sum(len(f) - 2 for f in s.F) * (2 if s.mir else 1)
OUT = []
def put(*a, **k): p = Piece(*a, **k); OUT.append(p); return p
def rx(deg): a = math.radians(deg); return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
def ry(deg): a = math.radians(deg); return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
def rz(deg): a = math.radians(deg); return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
def rot(axis, ang):
    x, y, z = nrm(A(*axis)); c, s = math.cos(ang), math.sin(ang); C = 1 - c; return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
def lerp(a, b, t): return A(*a) + (A(*b) - A(*a)) * t
def smooth01(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# ---------- ยืดความลึกลำตัว ต้นขา ----------
ZK = [0, .25, .55, .75, 1.0, 1.2, 1.38, 1.6, 1.8, 2.0, 2.15, 2.35]
KY = [1, 1.02, 1.2, 1.28, 1.30, 1.32, 1.34, 1.45, 1.48, 1.42, 1.22, 1.0]
CY = [-.08, -.08, -.03, -.04, -.05, -.06, -.03, -.09, -.11, -.13, -.11, 0]
def warp(V):
    V = np.array(V, float); z = V[:, 2]; x = np.abs(V[:, 0]); w = np.where(z > 1.2, 1 - smooth01(.50, .74, x), 1 - smooth01(.80, .95, x)); k = 1 + (np.interp(z, ZK, KY) - 1) * w; c = np.interp(z, ZK, CY); V[:, 1] = c + (V[:, 1] - c) * k; return V
# ---------- ลำตัว แขน ขา (ผิวเดียว) ----------
def body_clay(h=.0105):
    C = Clay(h); E, B = C.ell, C.bone
    E((0, -.17, 1.80), (.37, .29, .34), .09); B((0, -.06, 1.68), (0, -.05, 1.38), .25, .262, .09); E((0, -.07, 1.28), (.33, .245, .19), .08)
    B((.0, -.18, 1.90), (.40, -.18, 1.93), .25, .20, .08)
    # อกเป็นแผ่นสี่เหลี่ยม
    E((.19, .098, 1.885), (.23, .150, .145), .025, ry(-6)); B((.075, .135, 1.955), (.45, -.04, 1.98), .100, .092, .03); B((.075, .165, 1.815), (.35, .085, 1.825), .072, .062, .018); B((.07, .17, 1.95), (.07, .175, 1.82), .068, .068, .018)
    # หน้าท้องเป็นก้อน + เฉียง
    for z, y, w in ((1.668, .175, .078), (1.565, .185, .076), (1.462, .180, .072), (1.37, .155, .068)): E((.078, y, z), (w, .056, .050), .012)
    E((.215, .06, 1.47), (.095, .135, .19), .05, ry(-6)); B((.20, -.0, 1.33), (.06, .16, 1.24), .072, .05, .04)
    for i in range(3): B((.37 - .03 * i, -.04 + .03 * i, 1.72 - .085 * i), (.24 - .015 * i, .16, 1.68 - .085 * i), .030, .018, .02)
    # ปีกหลัง หลังบน บ่า คอ
    B((.41, -.23, 1.85), (.21, -.17, 1.46), .17, .10, .05); B((.38, -.13, 1.80), (.27, -.04, 1.56), .095, .07, .05)
    E((.215, -.355, 1.90), (.20, .125, .17), .03, rz(-12)); E((.33, -.34, 1.99), (.14, .10, .09), .02, ry(25)); E((.13, -.335, 1.72), (.11, .095, .20), .03)
    E((.085, -.285, 1.45), (.085, .09, .19), .03)
    B((.06, -.17, 2.20), (.46, -.19, 2.05), .155, .100, .05); B((0, -.26, 2.14), (0, -.22, 1.75), .13, .08, .06)
    B((0, -.12, 1.98), (0, .06, 2.24), .21, .165, .06); B((.05, .09, 2.20), (.11, -.02, 2.02), .052, .06, .02)
    B((.07, .08, 2.035), (.45, -.02, 2.05), .030, .028, .02)
    E((.165, -.20, 1.23), (.17, .155, .17), .04)
    # แขน: เดลตอยด์ 3 หัว ไบเซป ไตรเซป กล้ามปลายแขน ศอกกระดูก ข้อมือคอด
    E(lerp(SHO, ELB, .08) + A(.035, 0, .025), (.175, .200, .235), .035, ry(-30))
    E(SHO + A(.02, .115, -.03), (.115, .105, .165), .016, ry(-24)); E(SHO + A(.105, .0, -.05), (.12, .125, .195), .016, ry(-34)); E(SHO + A(.03, -.12, -.03), (.115, .105, .165), .016, ry(-24))
    B(SHO, ELB, .160, .112, .025); E(lerp(SHO, ELB, .60) + A(-.012, .095, 0), (.108, .105, .175), .016, ry(-28))
    E(lerp(SHO, ELB, .50) + A(.055, -.095, 0), (.10, .10, .20), .016, ry(-30)); E(lerp(SHO, ELB, .60) + A(-.05, -.085, 0), (.085, .09, .17), .016, ry(-26))
    E(ELB + A(.0, -.085, .0), (.052, .055, .062), .018); E(ELB + A(.068, -.02, -.005), (.045, .05, .06), .018)
    B(ELB, lerp(ELB, WRI, .55), .130, .122, .02); E(lerp(ELB, WRI, .16) + A(.062, .045, 0), (.098, .11, .21), .014, ry(-18)); E(lerp(ELB, WRI, .27) + A(.055, -.065, 0), (.090, .095, .19), .014, ry(-14)); E(lerp(ELB, WRI, .28) + A(-.048, .02, 0), (.098, .112, .18), .016, ry(-12))
    B(lerp(ELB, WRI, .42), WRI, .140, .112, .025); B(WRI, lerp(WRI, GRIP, .35), .108, .090, .02)
    # ขา
    B(HIP, KNE, .215, .148, .05); E(lerp(HIP, KNE, .42) + A(.02, .085, 0), (.15, .135, .29), .025, ry(-18)); E(lerp(HIP, KNE, .78) + A(-.075, .07, 0), (.082, .09, .13), .018); E(lerp(HIP, KNE, .55) + A(.085, .04, 0), (.095, .11, .23), .02, ry(-18))
    E(lerp(HIP, KNE, .45) + A(.02, -.08, 0), (.13, .12, .27), .03, ry(-18))
    E(KNE + A(0, .09, .0), (.075, .07, .095), .02)
    for t, r in ((.84, .180), (.98, .166)): B(lerp(HIP, KNE, t) + A(-.05, -.02, 0), lerp(HIP, KNE, t + .05) + A(.05, -.02, 0), r - .032, r - .038, .015)
    B(KNE, ANK, .135, .088, .035); E(lerp(KNE, ANK, .28) + A(-.035, -.09, 0), (.095, .115, .20), .02, ry(-16)); E(lerp(KNE, ANK, .26) + A(.06, -.085, 0), (.085, .11, .17), .02, ry(-16))
    B(ANK, ANK + A(.008, .01, -.07), .088, .086, .02)
    return C
# ---------- ร่องมัดกล้าม (ขุดบนผิวละเอียด และใช้ตอนลงสี) ----------
def arm_cast(t, deg, seg=0):      # ทิศรอบแกนแขน: 0 = หน้า, 90 = นอก, 180 = หลัง
    a, b = (SHO, ELB) if seg == 0 else (ELB, WRI); ax = nrm(b - a); f = A(0, 1, 0); f = nrm(f - ax * (f @ ax)); o = nrm(np.cross(ax, f)); o = o if o[0] > 0 else -o
    d = f * math.cos(math.radians(deg)) + o * math.sin(math.radians(deg)); c = a + (b - a) * t; return c + d * .6, -d
def groove_list():      # (จุดยิง, ทิศ) ต่อจุด, กว้าง, ลึก
    F = lambda *p: [(A(x, 2, z), A(0, -1, 0)) for x, z in p]; Bk = lambda *p: [(A(x, -2, z), A(0, 1, 0)) for x, z in p]; R = lambda seg, *p: [arm_cast(t, d, seg) for t, d in p]
    return [(F((0, 2.02), (0, 1.90), (0, 1.76)), .017, .022), (F((.0, 1.755), (.10, 1.742), (.24, 1.745), (.36, 1.79), (.43, 1.87)), .016, .024),
         (F((.05, 2.02), (.17, 2.035), (.33, 2.035), (.45, 2.02)), .013, .012), (F((.46, 2.01), (.43, 1.94), (.43, 1.87)), .015, .018),
         (F((0, 1.73), (0, 1.55), (0, 1.33)), .012, .016), (F((.155, 1.73), (.165, 1.56), (.15, 1.38), (.09, 1.26)), .014, .017),
         (F((0, 1.62), (.08, 1.615), (.155, 1.625)), .011, .014), (F((0, 1.515), (.08, 1.512), (.16, 1.522)), .011, .014), (F((0, 1.415), (.08, 1.41), (.155, 1.42)), .011, .013),
         (F((.33, 1.70), (.24, 1.655), (.19, 1.66)), .010, .012), (F((.34, 1.62), (.25, 1.57), (.19, 1.575)), .010, .012), (F((.33, 1.54), (.26, 1.49), (.19, 1.49)), .010, .010),
         (F((.26, 1.45), (.19, 1.33), (.08, 1.22)), .014, .014),
         (Bk((0, 2.16), (0, 1.90), (0, 1.62), (0, 1.40)), .020, .030), (Bk((.03, 2.15), (.16, 2.08), (.36, 2.02)), .013, .012), (Bk((.34, 2.00), (.19, 1.86), (.08, 1.68), (.02, 1.57)), .014, .017),
         (Bk((.44, 1.86), (.30, 1.72), (.17, 1.55), (.06, 1.45)), .014, .015), (Bk((.12, 1.94), (.22, 1.80), (.40, 1.84)), .013, .014), (Bk((.09, 1.66), (.10, 1.50), (.11, 1.36)), .016, .012),
         (R(0, (-.05, 50), (.12, 42), (.30, 55), (.46, 80)), .014, .020), (R(0, (-.05, 135), (.12, 140), (.30, 120), (.46, 90)), .014, .020),
         (R(0, (.46, 80), (.62, 85), (.82, 88), (.96, 90)), .014, .016), (R(0, (.40, 20), (.48, 60), (.46, 90), (.44, 130), (.36, 170)), .014, .014), (R(0, (.50, 180), (.66, 170), (.84, 180)), .014, .012), (R(0, (.45, -60), (.65, -55), (.90, -60)), .014, .012),
         (R(1, (-.02, 40), (.2, 30), (.45, 15), (.75, 30)), .013, .018), (R(1, (.02, 105), (.2, 115), (.45, 125), (.8, 130)), .012, .015), (R(1, (.1, 160), (.35, 155), (.65, 160), (.9, 165)), .011, .012), (R(1, (.0, -20), (.2, -45), (.5, -40), (.8, -30)), .012, .012)]
GROOVES = []      # (จุดบนผิวหลังยืด, กว้าง)
def carve(V, Q):
    tri = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); N = vn(V, tri); T = BVHTree.FromPolygons(V.tolist(), Q.tolist()); D = np.zeros(len(V)); G = []
    from scipy.spatial import cKDTree
    for pts, w, dep in groove_list():
        P = []
        for o, d in pts:
            hit = T.ray_cast(Vector(o), Vector(nrm(d)))
            if hit[0] is None: hit = T.find_nearest(Vector(o + d * .5))
            P.append(np.array(hit[0]))
        S = np.concatenate([P[i] + (P[i + 1] - P[i]) * np.linspace(0, 1, 30)[:, None] for i in range(len(P) - 1)]); S = np.array([T.find_nearest(Vector(p))[0] for p in S]); d = cKDTree(S).query(V)[0]; end = np.minimum(np.linalg.norm(V - S[0], axis=1), np.linalg.norm(V - S[-1], axis=1))
        D = np.maximum(D, 1.45 * dep * np.exp(-(d / w) ** 2) * (.35 + .65 * smooth01(0, .07, end))); G.append((S, w))
    GROOVES.clear(); GROOVES.extend((warp(S), w) for S, w in G)
    return V - N * D[:, None]
def clothes_mat(V, F):      # กางเกงเข้ม (สะโพก→ใต้เข่า)
    out = []
    for f in F:
        c = V[f].mean(0); arm = c[0] > .62 + .25 * max(0, c[2] - 1.3)
        out.append('trouser' if (.44 < c[2] < 1.372 and not arm) else 'skin')
    return out
def body():
    V, Q = body_clay().mesh(1); V = warp(carve(V, Q)); v, f = reduce(V, Q, 10250)
    for z0 in (.44, 1.372): v[(np.abs(v[:, 2] - z0) < .026) & (v[:, 0] < .75), 2] = z0
    put(v, f, clothes_mat(v, f), 'body', smooth=True, tag='body')
    return v, f
# ---------- กำปั้นขวากำด้าม + มือซ้ายกึ่งแบ: 4 นิ้ว x 3 ข้อ + หัวแม่มือ ----------
FN = ('index', 'mid', 'ring', 'pinky', 'thumb')
FR = dict(index=(.047, .041, .035, .027), mid=(.049, .043, .037, .028), ring=(.047, .041, .035, .027), pinky=(.041, .036, .031, .024), thumb=(.072, .053, .042, .029))
def fist_frame():
    a = FIST_AXIS; e1 = WRI - GRIP; e1 = nrm(e1 - a * (e1 @ a)); e2 = nrm(np.cross(a, e1)); e2 = e2 if e2[0] > 0 else -e2; return a, e1, e2
def fist_pt(s, deg, r):      # s = ตามแกนด้าม · deg = รอบด้าม (0 = ฝั่งข้อมือ, 90 = นอก, 180 = ล่าง)
    a, e1, e2 = fist_frame(); t = math.radians(deg); return GRIP + a * s + (e1 * math.cos(t) + e2 * math.sin(t)) * r
def fist_joints():
    J = {}
    for i, s in enumerate((.128, .042, -.043, -.124)): J[FN[i]] = [fist_pt(s, 108, SHAFT_R + .088), fist_pt(s * 1.03, 174, SHAFT_R + .054), fist_pt(s * 1.03, 246, SHAFT_R + .044), fist_pt(s, 318, SHAFT_R + .033)]
    J['thumb'] = [fist_pt(.10, 20, .135), fist_pt(.170, -14, SHAFT_R + .100), fist_pt(.125, -48, SHAFT_R + .108), fist_pt(.050, -70, SHAFT_R + .108)]
    return J
def open_joints():      # คลี่นิ้วออกรอบแกนด้าม + กางเล็กน้อย
    J = fist_joints(); a, e1, e2 = fist_frame(); O = {}
    d0 = J['index'][1] - J['index'][0]; sg = 1 if (rot(a, .3) @ d0) @ (GRIP - J['index'][0]) < d0 @ (GRIP - J['index'][0]) else -1
    for n, K in J.items():
        th = n == 'thumb'; phi = (12, 34, 56) if th else (40, 86, 130); splay = dict(index=6, mid=1, ring=-4, pinky=-10, thumb=0)[n]
        P = [K[0] + (0 if th else a * dict(index=.008, mid=0, ring=-.006, pinky=-.014)[n])]
        for i in range(3):
            d = rot(a, sg * math.radians(phi[i])) @ (K[i + 1] - K[i]); L = np.linalg.norm(d)
            d = nrm(d) + a * (.25 if th else math.tan(math.radians(splay)))
            if th and i: d = nrm(nrm(P[-1] - P[-2]) * .80 + nrm(d) * .20)
            P.append(P[-1] + nrm(d) * L * (.86 if th else .80))
        O[n] = P
    return O
def closed_left():      # มือซ้ายกำด้าม: ความยาวปล้องเท่านิ้วที่พักอยู่ แต่ข้อต่อวางบนวงรอบด้ามให้แนบรอบ (พิกัดฝั่งขวา)
    J, O = fist_joints(), open_joints(); a, e1, e2 = fist_frame(); C = {}
    for n in FN:
        P = [J[n][0]]; prev = None
        for i in range(3):
            q = J[n][i + 1]; s_ = (q - GRIP) @ a; v = q - GRIP - a * s_; rad = np.linalg.norm(v); d0 = math.degrees(math.atan2(v @ e2, v @ e1)); u = J[n][i] - GRIP; ua = math.degrees(math.atan2(u @ e2, u @ e1))
            sg = 1 if (d0 - ua + 180) % 360 - 180 > 0 else -1; L = np.linalg.norm(O[n][i + 1] - O[n][i]); uu = P[-1] - GRIP; p0 = math.degrees(math.atan2(uu @ e2, uu @ e1))
            cand = [fist_pt(s_, p0 + sg * t, rad) for t in np.linspace(3, 130, 260)]; P.append(min(cand, key=lambda c: abs(np.linalg.norm(c - P[-1]) - L)))
        C[n] = P
    return C
def radial(p): a, _, _ = fist_frame(); v = p - GRIP; return nrm(v - a * (v @ a))
def seg_out(J):      # ทิศหลังมือของแต่ละปล้อง (คิดจากมือกำ แล้วหมุนตามปล้อง)
    C = fist_joints(); out = {}
    for n in FN:
        out[n] = []
        for j in range(3):
            d0, d1 = nrm(C[n][j + 1] - C[n][j]), nrm(J[n][j + 1] - J[n][j]); ax = np.cross(d0, d1); s_ = np.linalg.norm(ax); o = radial((C[n][j] + C[n][j + 1]) / 2)
            o = o if s_ < 1e-6 else rot(ax, math.atan2(s_, d0 @ d1)) @ o; out[n].append(nrm(o - d1 * (o @ d1)))
    return out
def hand_clay(J, closed, h=.0050):
    C = Clay(h); a, e1, e2 = fist_frame(); O = seg_out(J); w0 = lerp(WRI, GRIP, -.06)
    C.bone(w0, fist_pt(0, 22, .132), .100, .090, .025)
    for i, (s, w) in enumerate(((.11, 1.), (.037, 1.03), (-.037, 1.0), (-.11, .9))): C.bone(fist_pt(s * .7, 28, .123), J[FN[i]][0] + nrm(GRIP - J[FN[i]][0]) * .018, .056 * w, .042 * w, .022)
    C.ell(fist_pt(.075, 48, .138), (.066,) * 3, .03); C.ell(fist_pt(-.075, 45, .138), (.056,) * 3, .03)
    for i, n in enumerate(FN):
        K, r = J[n], FR[n] if closed else tuple(v * 1.12 for v in FR[n])
        if n == 'thumb':
            C.chain(K, list(r), .010); C.ell(K[1], (r[1] * 1.10,) * 3, .004); C.ell(K[2], (r[2] * 1.10,) * 3, .003); continue
        for j in range(3): C.bone(K[j], K[j + 1], r[j] * (.96 if j else 1), r[j + 1] * .96, .003)
        o0 = radial(K[0]); C.ell(K[0] + o0 * .009, (r[0] * .86,) * 3, .022)      # สันหมัด
        C.ell(K[1], (r[1] * 1.02,) * 3, .006); C.ell(K[2], (r[2] * 1.01,) * 3, .006)
        C.bone(lerp(WRI, GRIP, .05) + radial(K[0]) * .050, K[0] + o0 * .030, .013, .019, .010)      # เอ็นหลังมือ
    for n in FN[:4]:      # รอยพับข้อนิ้ว
        K, r = J[n], FR[n]
        for j, t in ((0, .72), (1, .76), (1, .24)):
            d = nrm(K[j + 1] - K[j]); o = O[n][j]; p = lerp(K[j], K[j + 1], t) + o * (r[j + 1] + .004); x = nrm(np.cross(d, o)) * r[j] * .7
            C.bone(p - x, p + x, .0042, .0042, .004, op='-')
    if closed:
        for s in (.085, .0, -.084):
            for d0, d1, q0, q1 in ((95, 135, .148, .140), (135, 180, .140, .110), (180, 250, .110, .094), (250, 318, .094, .082)): C.bone(fist_pt(s, d0, SHAFT_R + q0 - .006), fist_pt(s, d1, SHAFT_R + q1 - .006), .008, .008, .006, op='-')
        C.bone(fist_pt(-.3, 0, 0), fist_pt(.3, 0, 0), SHAFT_R - .003, SHAFT_R - .003, .004, op='-')
    return C
def finger_nails(J, bone, mx):
    O = seg_out(J)
    for n in FN:
        K, r = J[n], FR[n] if mx > 0 else tuple(v * 1.12 for v in FR[n]); d = nrm(K[3] - K[2]); o = O[n][2]; p = lerp(K[2], K[3], .70) + o * ((r[2] * .28 + r[3] * .68) + .0016)
        nail(p, d, o, r[3] * .72, r[3] * .98, bone, False); q = OUT[-1]
        if mx < 0: q.V = q.V * A(-1, 1, 1); q.F = [f[::-1] for f in q.F]
def nail(p, d, up, w, l, bone, mir, mat='nail'):      # แผ่นเล็บโค้ง
    d = nrm(A(*d)); up = A(*up); up = nrm(up - d * (up @ d)); x = np.cross(d, up)
    ring = [(math.cos(t), math.sin(t)) for t in np.linspace(0, TAU, 8, endpoint=False)]
    V = np.array([p + x * w * s + d * l * c - up * w * .35 * s * s for c, s in ring] + [p + up * w * .35])
    F = [[i, (i + 1) % 8, 8] for i in range(8)]
    if np.cross(V[1] - V[0], V[8] - V[0]) @ up < 0: F = [f[::-1] for f in F]
    put(V, F, mat, bone, mir=mir, tag='nail')
def hands():
    J, O = fist_joints(), open_joints()
    V, Q = hand_clay(J, True).mesh(1, half=False); v, f = reduce(V, Q, 3200, half=False); put(v, f, 'skin', 'fist', mir=False, smooth=True, tag='hand'); finger_nails(J, 'fist', 1)
    V, Q = hand_clay(O, False).mesh(1, half=False); v, f = reduce(V, Q, 3300, half=False); put(v * A(-1, 1, 1), f[:, ::-1], 'skin', 'openhand', mir=False, smooth=True, tag='hand'); finger_nails(O, 'openhand', -1)
# ---------- เท้าเปล่า: ส้น อุ้ง ตาตุ่ม 5 นิ้ว + เล็บ ----------
TOES = ((.452, .320, .058), (.545, .345, .045), (.622, .335, .041), (.694, .308, .038), (.760, .265, .035))
def foot_clay(h=.0065):
    C = Clay(h); E, B = C.ell, C.bone
    B(ANK + A(.0, .0, .06), (.575, -.07, .15), .086, .10, .03); E((.515, -.085, .215), (.045, .055, .055), .02); E((.645, -.11, .19), (.042, .055, .06), .02)
    E((.578, -.165, .085), (.095, .105, .095), .04); B((.578, -.11, .12), (.595, .09, .095), .098, .085, .045)
    B((.545, -.06, .07), (.50, .17, .062), .062, .060, .03); B((.62, -.07, .065), (.70, .16, .055), .060, .050, .03); B((.50, .17, .07), (.70, .155, .060), .066, .050, .035)
    for i, (x, y, r) in enumerate(TOES):
        base = A(.51 + .052 * i, .165 - .012 * i, .068); tip = A(x, y, r * .95); mid = lerp(base, tip, .60) + A(0, 0, .022 if i == 0 else .028)
        C.chain([base, mid, tip], [r * 1.0, r * .90, r * .88], .007)
    for x in (.502, .583, .657, .725): C.bone((x, .42, .06), (x - .02, .19, .09), .010, .007, .006, op='-')
    E((.49, .02, .0), (.045, .11, .055), .04, op='-')
    C.add(lambda P: P[..., 2] - .004, (.3, -.4, -.2), (.95, .5, .004), .010, '-')
    return C
def feet():
    V, Q = foot_clay().mesh(1, half=False); v, f = reduce(V, Q, 1500, half=False); put(v, f, 'skin', 'foot', smooth=True, tag='foot')
    for x, y, r in TOES: nail(A(x, y + r * .25, r * 1.78), (0, 1, -.35), (0, .3, 1), r * .52, r * .62, 'toe.R', True)
# ---------- หัว ----------
def H(x, y, z): return A(x, y, z) + HF
def head_clay(h=.0055):
    C = Clay(h); E, B = C.ell, C.bone
    E((0, .035, 2.385), (.170, .190, .195), .035); E((0, .10, 2.305), (.132, .135, .172), .035); E((0, .155, 2.188), (.092, .088, .066), .025); B((.128, .05, 2.26), (.070, .17, 2.178), .045, .036, .02); B((.070, .17, 2.178), (0, .215, 2.170), .036, .038, .02)
    B((0, -.06, 2.04), (0, .025, 2.27), .155, .12, .04)
    B((.075, .190, 2.305), (.140, .115, 2.325), .030, .022, .016); E((.098, .178, 2.300), (.040, .040, .022), .016)
    B((.012, .248, 2.362), (.062, .246, 2.386), .030, .032, .014); B((.062, .246, 2.386), (.115, .205, 2.392), .032, .022, .016); B((.115, .205, 2.392), (.148, .140, 2.372), .022, .012, .02)
    B((.012, .283, 2.366), (.024, .268, 2.425), .0045, .0045, .008, op='-'); B((.02, .262, 2.425), (.09, .235, 2.440), .004, .003, .012, op='-')
    E((.068, .250, 2.338), (.050, .048, .020), .012, ry(-16), op='-')
    B((0, .252, 2.362), (0, .298, 2.275), .020, .022, .012); E((0, .298, 2.266), (.023, .023, .020), .008); E((.027, .270, 2.258), (.022, .022, .017), .007)
    E((.015, .288, 2.246), (.010, .016, .0055), .003, op='-')
    B((.018, .292, 2.262), (.040, .262, 2.243), .0025, .0025, .004, op='-')
    B((0, .248, 2.218), (.032, .242, 2.212), .010, .009, .008); B((.032, .242, 2.212), (.066, .212, 2.198), .009, .006, .008)
    B((0, .238, 2.190), (.030, .234, 2.190), .012, .011, .008); B((.030, .234, 2.190), (.060, .212, 2.194), .011, .006, .008)
    B((0, .268, 2.203), (.035, .258, 2.203), .004, .004, .003, op='-'); B((.035, .258, 2.203), (.074, .218, 2.192), .004, .002, .003, op='-')
    B((.038, .264, 2.268), (.088, .220, 2.205), .005, .003, .012, op='-')
    E((.170, .03, 2.32), (.028, .045, .062), .012); E((.182, .045, 2.322), (.010, .022, .034), .006, op='-')
    return C
def head():
    V, Q = head_clay().mesh(1); v, f = reduce(V, Q, 3000, keep=lambda P: np.where((P[:, 1] > .15) & (P[:, 2] > 2.16) & (P[:, 2] < 2.45), .2, 1.))
    mats = []
    for q in f:
        c = v[q].mean(0); l = (c[0] / .066) ** 2 + ((c[2] - 2.202 + 1.2 * c[0] ** 2) / .025) ** 2
        mats.append('lip' if l < 1 and c[1] > .215 else 'skin')
    put(v + HF, f, mats, 'head', smooth=True, tag='head')
    R = ry(-16); c = H(.066, .217, 2.339); nu = 12; th = np.linspace(0, TAU, nu, endpoint=False); P = [c + R @ A(0, .022, 0)]
    for k in (.55, 1.0): P += [c + R @ A(.040 * k * math.cos(t), .022 * math.sqrt(max(0, 1 - .9 * k * k)), .0125 * k * math.sin(t) * (1 - .25 * abs(math.cos(t)))) for t in th]
    F = [[0, 1 + i, 1 + (i + 1) % nu] for i in range(nu)] + [[1 + i, 1 + nu + i, 1 + nu + (i + 1) % nu, 1 + (i + 1) % nu] for i in range(nu)]
    V = np.array(P)
    if np.cross(V[F[0][1]] - V[0], V[F[0][2]] - V[0])[1] < 0: F = [f_[::-1] for f_ in F]
    put(V, F, 'eye', 'head', smooth=True, tag='eye')
    for sg_, rr, lift in ((1, .0062, .0115), (-1, .0042, .0105)):
        pts = [c + R @ A(.043 * u, .020 - .012 * u * u, sg_ * lift * (1 - u * u) + .001) for u in np.linspace(-1, 1, 9)]
        P_, F_, uv = tube(np.array(pts), np.r_[.002, np.full(7, rr), .002], 6, up=(0, 1, 0)); put(P_, F_, 'lid', 'head', smooth=True, tag='eye')
# ---------- ปอยผม/เครา: ท่อแบนมีร่องแกะ ปลายแหลม ----------
def curve(P, n):      # Catmull-Rom ผ่านทุกจุด
    P = [A(*p) for p in P]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; m = len(P) - 3; out = []
    for t in np.linspace(0, m, n + 1):
        i = min(int(t), m - 1); u = t - i; a, b, c, d = P[i:i + 4]; out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out)
def strand(pts, w, bone, mat='hair', n=12, sg=10, wave=.020, ph=0., flat=.50, up=(0, 1, 0), mir=False, mx=1, root=.55, tag='hair'):
    t = np.linspace(0, 1, n + 1); c = curve(pts, n); s_ = np.sin(t * TAU * 1.15 + ph) * np.minimum(t * 3, 1) * (1 - .4 * t); c[:, 0] += wave * s_
    r = w * (root + (1 - root) * np.minimum(t * 4, 1)) * np.clip(1 - t ** (1.7 if tag == 'hair' else 2.2), 0, 1) ** .8 + .0022
    P, F, uv = tube(c, r, sg, up=up, sec=lambda a, b: 1 + .17 * np.where(np.round(a / TAU * sg) % 2 == 0, 1, -1) * (1 - .5 * b))
    T, U, X = frames(c, up); i = np.round(uv[:, 0] * n).astype(int); d = P - c[i]; P = P - U[i] * ((d * U[i]).sum(1) * (1 - flat))[:, None]
    P = P * A(mx, 1, 1); F = F if mx > 0 else F[:, ::-1]
    L = np.linalg.norm(np.diff(c, axis=0), axis=1).sum(); st = np.stack([uv[:, 0] * L, uv[:, 1] * sg], 1)
    rows = sorted({*range(0, n + 1, 4), n}); cols = [round(sg * k / 3) for k in range(4)]; ix = [a * (sg + 1) + b for a in rows for b in cols]; m = len(cols); lf = []
    for a in range(len(rows) - 1):
        for b in range(m - 1): q = a * m + b; lf.append([q, q + 1, q + m + 1, q + m])
    Pl = P[ix]; cc = np.repeat((c * A(mx, 1, 1))[rows], m, axis=0)
    if sum(np.cross(Pl[f[1]] - Pl[f[0]], Pl[f[3]] - Pl[f[0]]) @ (Pl[f].mean(0) - cc[f].mean(0)) for f in lf) < 0: lf = [f[::-1] for f in lf]
    put(P, F, mat, bone, mir=mir, smooth=True, tag=tag, st=st, low=('sub', ix, lf))
def beard():
    C = Clay(.011); fl = ((0, 1, 0), .5); h = lambda x, y, z: tuple(A(x, y, z) + HF + A(0, .03, 0) * min(1, max(0, (2.2 - z) / .3)))
    C.bone(h(0, .175, 2.17), h(0, .29, 1.98), .105, .120, .04, fl=fl); C.bone(h(0, .29, 1.98), h(0, .32, 1.76), .120, .072, .04, fl=fl); C.bone(h(0, .32, 1.76), h(0, .31, 1.60), .072, .012, .03, fl=fl)
    C.bone(h(.11, .11, 2.25), h(.085, .25, 2.06), .045, .058, .03)
    V, Q = C.mesh(1); v, f = reduce(V, Q, 350); put(v, f, 'hair_dk', 'beard', smooth=True, tag='beard')
    S = [(0.000, .212, 2.170, .000, 1.43, .062, .405), (.045, .208, 2.182, .085, 1.56, .056, .400), (.075, .195, 2.195, .040, 1.73, .062, .435), (.098, .180, 2.215, .180, 1.70, .054, .385), (.120, .155, 2.232, .115, 1.91, .058, .420), (.136, .125, 2.265, .240, 1.89, .046, .340), (.147, .092, 2.305, .215, 2.04, .040, .300)]
    for i, (x0, y0, z0, x1, z1, r, ym) in enumerate(S):
        for m in ((1,) if i == 0 else (1, -1)):
            zm = z0 - (z0 - z1) * .45
            strand([h(x0, y0, z0), h(x0 * 1.3, ym - .045, z0 - (z0 - z1) * .22), h(x1 * .82 + .025, ym, zm), h(x1 * 1.02, ym - .025, z1 + (z0 - z1) * .18), h(x1 * .94 + .012, ym - .05, z1)], r, 'beard', ph=i * 2.1 + (m < 0) * 2.6, mx=m, n=12, tag='beard')
    for m in (1, -1):
        strand([h(.008, .288, 2.240), h(.078, .314, 2.224), h(.150, .292, 2.170), h(.172, .345, 2.05), h(.165, .37, 1.93), h(.215, .35, 1.84)], .046, 'jaw', n=14, wave=.006, mx=m, flat=.72, tag='beard', root=.55)
        strand([h(.012, .282, 2.224), h(.070, .315, 2.175), h(.082, .35, 2.06), h(.060, .39, 1.94), h(.090, .38, 1.82)], .033, 'jaw', n=11, wave=.010, mx=m, flat=.7, tag='beard', root=.7)
        strand([h(.012, .248, 2.170), h(.020, .31, 2.07), h(.035, .425, 1.90), h(.012, .41, 1.70)], .042, 'beard', n=10, mx=m, tag='beard')
        strand([h(.012, .275, 2.372), h(.062, .280, 2.412), h(.115, .240, 2.430), h(.178, .150, 2.462)], .020, 'head', n=8, sg=6, wave=0, mx=m, flat=.65, tag='brow', root=.8)
def hair(skin):
    T = BVHTree.FromPolygons(skin[0].tolist(), skin[1].tolist())
    def back(x, z, off):
        hit = T.ray_cast(Vector((max(x, .004), -2, z)), Vector((0, 1, 0))); y = hit[0][1] if hit[0] is not None else -.45; return (x, y - off, z)
    def top(x, y, off=.045):
        hit = T.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1))); return (x, y, (hit[0][2] if hit[0] is not None else 2.12) + off)
    C = Clay(.013); h = lambda x, y, z: tuple(H(x, y, z))
    C.ell(h(0, .005, 2.40), (.188, .198, .195), .03); C.bone(h(0, -.08, 2.38), h(0, -.19, 2.18), .17, .16, .04)
    C.bone(h(0, -.19, 2.18), back(0, 2.17, .03), .15, .15, .04); C.bone(back(0, 2.17, .03), back(0, 2.02, .06), .15, .15, .04, fl=((0, 1, 0), .5)); C.bone(back(0, 2.02, .05), back(0, 1.93, .045), .14, .04, .04, fl=((0, 1, 0), .35))
    C.ell(h(0, .25, 2.33), (.175, .16, .185), .02, op='-'); C.ell(h(0, .17, 2.19), (.14, .17, .15), .02, op='-')
    V, Q = C.mesh(1); v, f = reduce(V, Q, 800); put(v, f, 'hair_dk', 'hair', smooth=True, tag='hair')
    for m in (1, -1):
        strand([h(.085, .170, 2.488), h(.163, .150, 2.40), h(.182, .125, 2.24), h(.218, .17, 2.07), h(.262, .20, 1.93)], .036, 'head', mx=m, up=(1, .5, 0), ph=1)
        strand([h(.120, .105, 2.508), h(.192, .065, 2.39), h(.212, .030, 2.23), h(.240, .03, 2.13), top(.27, .20, .04), (.29, .36, 1.90)], .043, 'hair', mx=m, up=(1, .2, .3), ph=2.5)
        strand([h(.110, .040, 2.532), h(.198, -.035, 2.41), h(.220, -.11, 2.23), top(.22, -.20, .035), top(.23, -.32), back(.27, 1.92, .08)], .054, 'hair', mx=m, up=(1, 0, .4), ph=4)
        for i, (x0, x1, z1, r) in enumerate(((.050, .040, 1.84, .075), (.095, .150, 1.90, .072), (.140, .110, 1.98, .068), (.160, .230, 1.98, .062))):
            strand([h(x0 * .8, -.06, 2.556), h(x0 * 1.05, -.20, 2.41), back(x0 * 1.1 + .02, 2.30, .09), back(x0 * 1.15 + .03, 2.19, .11), back((x0 + x1) * .7 + .02, 2.04, .11), back(x1, z1 + .16, .08), back(x1 * 1.04, z1, .06)], r, 'hair', mx=m, up=(0, -1, .5), ph=i * 2 + (m < 0), n=14)
        strand([h(.02, .09, 2.558), h(.11, .075, 2.528), h(.168, .045, 2.43), h(.19, -.04, 2.29)], .050, 'head', mx=m, up=(1, 0, 1), wave=0)
    strand([h(0, -.05, 2.562), h(0, -.22, 2.42), back(0, 2.33, .11), back(0, 2.20, .13), back(0, 2.08, .12), back(0, 1.95, .09), back(0, 1.82, .07)], .085, 'hair', up=(0, -1, .5), n=16)
body_cache = None
def build():
    global body_cache
    OUT.clear(); reset(); bv = body_cache = body(); hands(); feet(); head(); beard(); V = np.concatenate([bv[0], bv[0] * A(-1, 1, 1)]); F = np.concatenate([bv[1], bv[1][:, ::-1] + len(bv[0])]); hair((V, F)); return list(OUT), bv
