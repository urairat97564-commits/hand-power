# ปอยขน: แผ่นบางแคบปลายคม แนบผิว ลู่ไปข้างหลังและลง · ทำเฉพาะข้างขวา (mir=True) กับแนวกลาง (mir=False)
import sys, os, math, numpy as np; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import *
import body as B
from scipy.spatial import cKDTree
LT = np.array([0, .16, .33, .52, .72, .87]); LW = np.array([.60, .95, 1., .80, .50, .25]); LX = np.array([[1, 0], [.45, 1], [-.45, 1], [-1, 0], [-.45, -.75], [.45, -.75]], float)
def lockmesh(C, W, up):      # C = 7 จุดตามแนว · up = ด้านนอก → จุด หน้า (66) uv
    T = nrm(np.gradient(C, axis=0)); u = up - T * (T * up).sum(1)[:, None]; u = nrm(u); X = nrm(np.cross(T, u))
    V = [C[i] + X[i] * (LX[:, :1] * W * LW[i] / 2) + u[i] * (LX[:, 1:] * W * LW[i] * .072) for i in range(6)]; V = np.concatenate(V + [C[6:]])
    F = []
    for i in range(5):
        for j in range(6): a, b = i * 6 + j, i * 6 + (j + 1) % 6; F += [(a, b, b + 6), (a, b + 6, a + 6)]
    F += [(30 + j, 30 + (j + 1) % 6, 36) for j in range(6)]; F = np.array(F)
    if np.einsum('ij,ij->i', np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), V[F].mean(1) - C[np.minimum(F[:, 0] // 6, 6)]).sum() < 0: F = F[:, ::-1]
    t = np.r_[LT, 1.]; uv = np.r_[np.array([[(LX[j, 0] + 1) / 2, t[i]] for i in range(6) for j in range(6)]), [[.5, 1.]]]
    return V, F, uv
def softn(C, up):      # แนวผิวมนนุ่ม (ไม่ให้ดูเป็นแถบกระดาษ)
    T = nrm(np.gradient(C, axis=0)); u = nrm(up - T * (T * up).sum(1)[:, None]); X = nrm(np.cross(T, u))
    V = [nrm(u[i] * (LX[:, 1:] + .12) + X[i] * LX[:, :1] * .8) for i in range(6)]; return np.concatenate(V + [u[6:]])
def lowlock(C, W, up):      # ตัวเบา: 5 สามเหลี่ยม คงรูปโค้งและปลายแหลม
    T = nrm(np.gradient(C, axis=0)); X = nrm(np.cross(T, up)); V = np.array([C[i] + X[i] * W * w * m for i, w in ((0, .36), (2, .52), (4, .30)) for m in (-1, 1)] + [C[6]]); F = np.array([[0, 1, 3], [0, 3, 2], [2, 3, 5], [2, 5, 4], [4, 5, 6]])
    if np.cross(V[1] - V[0], V[3] - V[0]) @ up[1] < 0: F = F[:, ::-1]
    return V, F, np.array([[0, 0], [1, 0], [0, .33], [1, .33], [0, .72], [1, .72], [.5, 1.]])
class Skin:
    def __init__(s, parts):      # [(จุด, หน้า)]
        V, F = B.merge(parts); s.V, s.F = V, F; s.T = BVHTree.FromPolygons(V.tolist(), F.tolist()); n = vn(V, F); s.N = n; a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; s.fn = nrm(np.cross(b - a, c - a))
    def near(s, p): h = s.T.find_nearest(Vector(p)); return np.array(h[0]), np.array(h[1])
    def ray(s, o, d):
        h = s.T.ray_cast(Vector(o), Vector(d)); return None if h[0] is None else np.array(h[0])
def make(out, sk, root, d, L, W, strip, lift=16., mir=True, up=None, curl=0., group='skin', free=False):      # ปอยหนึ่ง · free = ไม่ดูดเข้าผิว
    p, n = sk.near(root); n = nrm(n); d = nrm(A(*d)); d = nrm(d - n * (d @ n) * (.0 if free else .8)); side = nrm(np.cross(n, d)); t = np.r_[LT, 1.]; sa = math.sin(math.radians(lift))
    C = []; off = -.012
    for i, u in enumerate(t):
        q = p + d * L * u + side * L * curl * math.sin(u * TAU) * .5
        if free: C.append(q + n * (-.012 + .012 * min(1, u * 8)))
        else: s_, m = sk.near(q); C.append(s_ + nrm(m) * (-.012 + (.012 + W * .06) * min(1, u * 4) + L * sa * u ** 1.6))
    C = np.array(C); U = np.tile(n if up is None else A(*up), (7, 1))
    out.append(dict(h=lockmesh(C, W, U), l=lowlock(C, W, U), n=softn(C, U), strip=strip, mir=mir, root=p, mid=C[3], group=group))
def locks(head, jaw, body):
    rng = np.random.default_rng(7); out = []; sk = Skin([head, body]); hsk = Skin([head]); w = lambda p: B.world(np.array([p], float))[0]
    # แก้ม: 5 ปอยหลังมุมกราม
    for p, d, L, W in (((.31, -.10, .07), (.10, -1, .08), .27, .085), ((.33, -.05, -.02), (.16, -1, -.16), .30, .095), ((.30, -.06, -.11), (.14, -1, -.40), .32, .095), ((.26, -.07, -.18), (.08, -.8, -.62), .27, .085), ((.22, -.08, -.23), (.02, -.6, -.82), .20, .070)):
        make(out, hsk, w(p), d, L, W, 'w', 14, group='head')
    for p, d, L, W in (((.24, -.20, .14), (.12, -1, .12), .30, .095), ((.28, -.24, .0), (.10, -1, -.10), .34, .105), ((.23, -.24, -.13), (.08, -1, -.34), .32, .10), ((.14, -.20, .24), (.05, -1, .15), .28, .085)):
        make(out, hsk, w(p), d, L, W, 's', 14, group='head')
    # หงอนท้ายทอย: ยืน ~35 องศา ปลายเขียว (แนวกลาง)
    for y, L, W in ((-.01, .17, .060), (-.09, .24, .075), (-.18, .31, .085), (-.27, .36, .095), (-.37, .38, .10), (-.48, .36, .095)):
        r = sk.ray(w((0, y, .9)), (0, 0, -1))
        if r is not None: make(out, sk, r, (0, -math.cos(.61), math.sin(.61)), L, W, 't', mir=False, up=(1, 0, 0), group='mane', free=True)
    for y, L in ((-.12, .22), (-.30, .30)):
        r = sk.ray(w((.07, y, .9)), (0, 0, -1))
        if r is not None: make(out, sk, r, (.12, -.85, .50), L, .07, 't', up=(1, 0, .2), group='mane', free=True)
    # คอ: โรยแบบเว้นระยะ
    V, F = body; a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); i = rng.choice(len(F), 30000, p=ar / ar.sum()); u, v = rng.random((2, 30000)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; P = a[i] + (b - a)[i] * u[:, None] + (c - a)[i] * v[:, None]; x, y, z = P.T
    zones = [((x > .03) & (y > .52) & (y < 1.02) & (z > 1.14), .25, .075, (0, -1, -.32)),
             ((x > .12) & (y > .44) & (y <= .66) & (z > .96) & (z <= 1.16), .22, .065, (0, -1, -.55))]
    pts, info = [], []
    for m, L, W, d in zones:
        for q in P[m]:
            if not pts or np.min(np.linalg.norm(np.array(pts) - q, axis=1) / np.array([k[0] for k in info])) > .34: pts.append(q); info.append((L * rng.uniform(.85, 1.25), W * rng.uniform(.85, 1.2), d))
    for q, (L, W, d) in zip(pts, info): make(out, sk, q, A(*d) + rng.normal(0, .06, 3), L, W, 'w', rng.uniform(10, 22), curl=rng.uniform(-.1, .1), group='neck')
    # อกรูปตัว V ซ้อนชั้น
    for z, xs, L, W in ((1.24, (0, .09, .18, .25), .22, .085), (1.12, (.045, .13, .21), .23, .085), (1.00, (0, .085, .165), .23, .085), (.90, (.04, .11), .22, .080), (.81, (0, .055), .20, .075), (.73, (0,), .18, .065)):
        for x0 in xs:
            r = sk.ray((x0, 2.6, z), (0, -1, 0))
            if r is not None and r[1] > .5: make(out, sk, r, (x0 * .25, -.10, -1), L, W, 'w', 14, mir=x0 > 0, group='neck')
    # ไหล่/โคนปีก: ปอยใหญ่ทรงเปลว สีเขียว
    for p, d, L, W, lf in (((.40, .62, 1.20), (.30, -1, .10), .46, .14, 24), ((.42, .55, 1.09), (.26, -1, -.16), .42, .125, 22), ((.34, .58, 1.32), (.20, -1, .34), .44, .13, 24), ((.42, .48, .99), (.20, -1, -.36), .32, .095, 18), ((.28, .42, 1.42), (.10, -1, .25), .34, .10, 20)):
        make(out, sk, p, d, L, W, 't', lf, curl=.16, group='skin')
    # หน้าไหล่ (ระหว่างอกกับขาหน้า)
    for z, x0, L, W in ((1.16, .29, .24, .085), (1.05, .24, .22, .080), (1.04, .34, .20, .072), (.95, .29, .19, .068), (.92, .20, .18, .065)):
        r = sk.ray((x0, 2.6, z), (0, -1, 0))
        if r is not None and r[1] > .4: make(out, sk, r, (x0 * .3, -.35, -1), L, W, 'w', 12, curl=.06, group='neck')
    # ศอก ข้อเท้าหลัง ใต้ท้อง
    for p, d, L, W in (((.37, .28, .80), (.05, -1, -.3), .18, .055), ((.38, .29, .73), (.02, -1, -.5), .20, .060), ((.34, .28, .68), (0, -.8, -.7), .15, .048), ((.32, -1.08, .44), (.0, -.8, -.5), .13, .045), ((.34, -1.07, .38), (.05, -.7, -.7), .11, .038)):
        make(out, sk, p, d, L, W, 'w', 20, group='skin')
    for y in (.20, .06, -.08, -.22, -.34): make(out, sk, (.10, y, .72), (0, -1, -.3), .15, .05, 'w', 16, group='skin')
    # พู่หาง: 6 ปอยโอบแนวหางแล้วรวมเป็นปลายเปลวเดียว
    T = B.tail_curve(200); Td = nrm(np.gradient(T, axis=0)); i0 = 172; end = T[-1] + nrm(Td[-1] + A(0, .25, -.05)) * .36
    e1 = nrm(np.cross(Td[i0], A(1, 0, 0))); e2 = np.cross(Td[i0], e1); t = np.r_[LT, 1.]
    for k in range(6):
        a = k * TAU / 6 + .3; e = e1 * math.cos(a) + e2 * math.sin(a); i1 = i0 - (k % 2) * 10; r = T[i1] + e * .045
        C = bez([r, T[190] + e * .26 + Td[190] * .02, T[-1] + Td[-1] * .12 + e * .14, end + e * (.12 + .12 * (k % 2)) - Td[-1] * .14 * (k % 2)], t); W = .115; U = np.tile(e, (7, 1))
        out.append(dict(h=lockmesh(C, W, U), l=lowlock(C, W, U), n=softn(C, U), strip='t', mir=False, root=r, mid=C[3], group='tail'))
    return out
