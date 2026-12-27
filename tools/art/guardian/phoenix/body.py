# ปั้นตัวฟีนิกซ์น้ำแข็ง: หัว คอ ลำตัว ขา นิ้ว (ดินปั้น) + จะงอย ลิ้น ตา เล็บ อัญมณี · หน้า +Y บน +Z เมตร พื้นเท้า z=0
# สัดส่วนวัดจากภาพด้านข้างในแผ่นแบบ: S = 2.3/975 เมตรต่อพิกเซล (พื้น→ยอดหงอน) แกน y=0 กลางเท้า/ตัว
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from kit import *
from akit import rot
# ---------- จุดอ้างอิง (ใช้ต่อตอนใส่กระดูก) ----------
SPINE = [(.000, .305, 1.770, .050), (.000, .240, 1.705, .046), (.000, .197, 1.610, .050), (.000, .200, 1.505, .062), (.000, .240, 1.405, .090), (.000, .275, 1.290, .140),
         (.000, .250, 1.165, .170), (.000, .165, 1.035, .168), (.000, .045, .915, .142), (.000, -.075, .845, .100), (.000, -.165, .820, .055)]      # x, y, z, รัศมี: โคนหัว → ก้น
LEG = dict(hip=A(.085, -.01, .93), knee=A(.125, .035, .755), hock=A(.140, -.135, .575), foot=A(.150, .040, .115))
TOES = [(-32, .215), (2, .250), (36, .210), (188, .150)]      # มุมจากหน้า (องศา), ยาวนิ้ว (ม.) · ตัวสุดท้าย = นิ้วหลัง
HINGE = A(0, .355, 1.758); GAPE = 17.
EYE = A(.0545, .381, 1.789)
GEM = A(0, .462, 1.175)
def mirror(v, f):
    V = np.concatenate([v, v * A(-1, 1, 1)]); F = np.concatenate([f, f[:, ::-1] + len(v)]); _, i, inv = np.unique(np.round(V * 2e4).astype(np.int64), axis=0, return_index=True, return_inverse=True); return V[i], inv.ravel()[F]
def merge(parts):
    n, V, F = 0, [], []
    for v, f in parts: V.append(v); F.append(f + n); n += len(v)
    return np.concatenate(V), np.concatenate(F)
def both(parts): return merge(parts + [(v * A(-1, 1, 1), f[:, ::-1]) for v, f in parts])
def sculpt(c, n, keep=None):
    V, Q = c.mesh(2); v, f = reduce(V, Q, n // 2, keep=keep); return mirror(v, f)
def down(P): return P[..., 2]
# ---------- ลำตัว + คอ + ต้นขา + แข้ง ----------
def clay(h=.0065):
    C = Clay(h); S = np.array(SPINE)
    for a, b in zip(S[:-1], S[1:]): C.bone(a[:3], b[:3], a[3], b[3], .045, fl=((1, 0, 0), .90))
    C.ell((.085, .185, 1.265), (.075, .135, .125), .05)      # ไหล่ (โคนปีก)
    C.ell((0, .325, 1.17), (.105, .100, .135), .06)      # อกหน้า
    L = LEG
    C.bone(L['hip'], L['knee'], .082, .056, .045); C.bone(L['knee'], L['hock'], .050, .027, .025)      # ต้นขา แข้งบน
    C.ell(L['hock'], (.031, .034, .036), .012)
    C.bone(L['hock'], L['foot'], .030, .029, .010, fl=((0, 1, .0), 1.15))      # แข้งเกล็ด
    for k in range(7):      # เกล็ดแผ่นหน้าแข้ง
        p = L['hock'] + (L['foot'] - L['hock']) * (.14 + .12 * k); C.ell(p + A(0, .016, .004), (.026, .020, .022), .004)
    return C
def foot_path(i):      # ข้อนิ้ว: โคน → ข้อ1 → ข้อ2 → โคนเล็บ
    a, ln = TOES[i]; a = math.radians(a); d = A(math.sin(a), math.cos(a), 0); o = A(LEG['foot'][0], LEG['foot'][1], 0); back = i == 3
    r = ln - .055
    return [o + A(0, 0, .100), o + d * r * .36 + A(0, 0, .082 if not back else .070), o + d * r * .70 + A(0, 0, .056), o + d * r + A(0, 0, .046)], d
def foot_clay(h=.0042):
    C = Clay(h); o = LEG['foot']
    C.ell(o + A(0, .006, -.012), (.036, .045, .032), .02); C.bone(o + A(0, 0, .09), o + A(0, 0, -.01), .024, .030, .015)
    for i in range(4):
        P, d = foot_path(i)
        for j, (r0, r1) in enumerate(((.032, .026), (.025, .023), (.022, .018))): C.bone(P[j], P[j + 1], r0, r1, .006)
        for j, r in ((1, .030), (2, .026), (3, .021)): C.ell(P[j] + A(0, 0, .002), (r, r, r), .004, mir=False)      # ปุ่มข้อ
        for j, t in ((0, .55), (1, .5), (2, .45)): p = P[j] + (P[j + 1] - P[j]) * t; C.ell(p + A(0, 0, .013), (.012, .012, .011), .004, mir=False)      # เกล็ดหลังนิ้ว
    C.add(down, (-.1, -.3, -.1), (.5, .5, .002), .004, '-')
    return C
# ---------- หัว ----------
def head_clay(h=.0036):
    C = Clay(h)
    C.ell((0, .330, 1.788), (.056, .082, .060), .03); C.ell((0, .372, 1.797), (.046, .058, .047), .03)      # กะโหลก หน้าผาก
    C.ell((.028, .345, 1.758), (.034, .060, .036), .025)      # แก้ม
    C.bone((0, .315, 1.775), (0, .245, 1.715), .050, .046, .03)      # ต้นคอ
    C.bone((.030, .355, 1.740), (.014, .420, 1.742), .020, .012, .016)      # แก้มใต้ตาถึงมุมปาก
    C.ell(EYE + A(.010, 0, -.001), (.020, .036, .022), .006, op='-')      # เบ้าตา
    C.bone((.014, .448, 1.817), (.052, .398, 1.819), .010, .016, .010); C.bone((.052, .398, 1.819), (.060, .335, 1.815), .016, .012, .012); C.bone((.060, .335, 1.815), (.050, .275, 1.822), .012, .003, .012)      # สันคิ้วดุ
    return C
def _loft(R, close=True):      # หน้าตัดเป็นวงหลายสถานี → ผิวเหลี่ยม
    n, m = len(R), len(R[0]); V = np.concatenate(R); F = []
    for i in range(n - 1):
        for j in range(m): a, b = i * m + j, i * m + (j + 1) % m; F += [(a, a + m, b + m), (a, b + m, b)]
    if close:
        for j in range(1, m - 1): F += [(0, j, j + 1), ((n - 1) * m, (n - 1) * m + j + 1, (n - 1) * m + j)]
    F = np.array(F); c = V.mean(0); vol = np.einsum('ij,ij->i', V[F[:, 0]] - c, np.cross(V[F[:, 1]] - c, V[F[:, 2]] - c)).sum(); return V, F if vol > 0 else F[:, ::-1]
def beak():      # จะงอยบนงุ้ม: (y, บน, ล่าง, ครึ่งกว้าง)
    S = [(.385, 1.826, 1.746, .042), (.420, 1.827, 1.753, .034), (.455, 1.821, 1.754, .027), (.492, 1.806, 1.750, .021), (.524, 1.784, 1.741, .015), (.548, 1.758, 1.724, .010), (.561, 1.728, 1.705, .006), (.559, 1.698, 1.688, .002)]
    R = []
    for k, (y, t, b, w) in enumerate(S):
        h = t - b; dy = 0 if k < 5 else (k - 4) * .001
        R.append(np.array([(0, y + dy, t), (w * .62, y, t - h * .22), (w, y - .004, b + h * .38), (w * .80, y - .006, b), (0, y - .004, b + h * .14), (-w * .80, y - .006, b), (-w, y - .004, b + h * .38), (-w * .62, y, t - h * .22)]))
    R.append(np.tile(A(0, .551, 1.668), (8, 1)) + (R[-1] - R[-1].mean(0)) * .08); return _loft(R)
def jawpose(v, deg=GAPE): return (v - HINGE) @ rot((1, 0, 0), -math.radians(deg)).T + HINGE
def jaw():
    S = [(.350, 1.752, 1.712, .036), (.395, 1.748, 1.716, .030), (.440, 1.748, 1.722, .022), (.485, 1.747, 1.727, .015), (.515, 1.748, 1.733, .009), (.536, 1.752, 1.746, .002)]
    R = []
    for y, t, b, w in S: h = t - b; R.append(np.array([(0, y, t - h * .25), (w * .9, y, t), (w, y, t - h * .45), (w * .5, y, b + h * .10), (0, y, b), (-w * .5, y, b + h * .10), (-w, y, t - h * .45), (-w * .9, y, t)]))
    v, f = _loft(R); return jawpose(v), f
def tongue():
    P = bez([(0, .365, 1.738), (0, .430, 1.734), (0, .470, 1.744)], np.linspace(0, 1, 8)); v, f, _ = tube(P, [.012, .012, .011, .010, .008, .006, .004, .0008], 6, sec=lambda w, a: 1 - .55 * np.abs(np.cos(w))); return jawpose(v, GAPE * .72), f
def almond(c, ra, rb, dome, tilt=.20, n=14, side=1):      # แผ่นทรงเมล็ดอัลมอนด์ หันออกข้าง (+x)
    a = A(0, math.cos(tilt), -math.sin(tilt)); b = A(0, math.sin(tilt), math.cos(tilt)); t = np.linspace(0, TAU, n, endpoint=False)
    V = [c + a * ra * math.cos(q) + b * rb * math.sin(q) * abs(math.sin(q)) ** .25 - A(.55 * (ra * math.cos(q)) ** 2 / .05, 0, 0) for q in t] + [c + A(dome, 0, 0)]
    F = [(j, (j + 1) % n, n) for j in range(n)]; V = np.array(V); F = np.array(F)
    if np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]])[0] < 0: F = F[:, ::-1]
    return V, F
def eyes():      # คืน (ขอบน้ำเงินเข้ม, ม่านตาเรือง, รูม่านตา) สองข้าง
    return both([almond(EYE + A(.0015, 0, 0), .034, .0175, .004)]), both([almond(EYE + A(.0050, .004, -.0010), .0205, .0108, .0075)]), both([almond(EYE + A(.0118, .007, -.0010), .0040, .0080, .0012, tilt=.05, n=8)])
def claws():
    out = []
    for i in range(4):
        P, d = foot_path(i); p = P[3]; e = p + d * (.092 if i < 3 else .085); e[2] = .000
        C = bez([p - d * .012, p + d * .052 + A(0, 0, .042), p + d * .110 + A(0, 0, .014), e], np.linspace(0, 1, 9)); side = A(d[1], -d[0], 0)
        r = np.array([.0205, .0210, .0190, .0162, .0134, .0103, .0072, .0040, .0005]); v, f, _ = tube(C, r, 6, sec=lambda w, a: 1 - .30 * np.abs(np.sin(w))); out.append((v, f))
    return both(out)
def gem():      # เพชรกลางอก
    c = GEM; rx, ry, rz = .048, .034, .090; V = np.array([c + A(0, ry, 0), c + A(0, 0, rz), c + A(rx, 0, .006), c + A(0, 0, -rz * 1.15), c + A(-rx, 0, .006), c + A(0, -ry, 0)])
    F = np.array([(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)]); return V, F
# ---------- รวม ----------
def body(n=12500): return sculpt(clay(), n, keep=lambda P: np.where((P[:, 2] < .66) | (P[:, 2] > 1.55), .35, 1.))
def feet(n=3600): return sculpt(foot_clay(), n)
def head(n=3200): return sculpt(head_clay(), n, keep=lambda P: np.where(np.linalg.norm(P * np.where(P[:, :1] < 0, A(-1, 1, 1), 1) - EYE, axis=1) < .06, .25, 1.))
