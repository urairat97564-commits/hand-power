# ปั้นราชาแห่งธรณี (ร่างหิน): แกนในต่อเนื่อง (ลาวา) + ก้อนหินเหลี่ยมสลัก + มือ เท้า หัว เครา
# ชิ้นส่วน = Piece(V, F, mat, bone, mir) · ทำครึ่งขวา (x>0) แล้ว mir=True กลับด้าน · mir=False = ชิ้นกลางตัว · mat ต่อหน้า
import sys, os, math, numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import Clay, reduce, bez, tube, frames, grid, nrm, A, reset, bmesh, bpy
from scipy.spatial import ConvexHull
TAU = math.tau
# ---------- สัดส่วนวัดจากภาพออกแบบ (หน้า/ข้าง/หลัง: 209 px = 1 ม.) ----------
HEIGHT = 3.6
SHO, ELB, WRI = A(.82, -.02, 2.34), A(1.17, -.07, 1.87), A(1.30, .06, 1.43)      # ข้อแขนขวา
HIP, KNE, ANK = A(.31, -.01, 1.42), A(.51, .03, .97), A(.65, -.01, .46)
HEAD = A(0, .17, 2.83)
class Piece:
    def __init__(s, V, F, mat, bone, mir=True, smooth=False, tag='', st=None, low=None, free=False, part=''):
        s.st = np.full((len(V), 2), 9.) if st is None else np.asarray(st, float); s.low, s.free, s.part = low, free, part      # st = พิกัดลายบนแถบทอง · free = พิกัดจริงแล้ว (ไม่บิดสัดส่วน)
        s.V = np.asarray(V, float); s.F = [list(map(int, f)) for f in F]; s.mat = [mat] * len(s.F) if isinstance(mat, str) else list(mat); s.bone, s.mir, s.smooth, s.tag = bone, mir, smooth, tag
    def ntri(s): return sum(len(f) - 2 for f in s.F) * (2 if s.mir else 1)
OUT = []
def put(*a, **k): p = Piece(*a, **k); OUT.append(p); return p
def look_R(z, y=(0, 1, 0)):      # เมทริกซ์ (คอลัมน์ = แกนท้องถิ่น) ให้ z ชี้ตามที่สั่ง
    z = nrm(A(*z)); y = A(*y); y = nrm(y - z * (y @ z)); return np.stack([np.cross(y, z), y, z], 1)
def euler(rx=0, ry=0, rz=0):
    a, b, c = np.radians([rx, ry, rz]); X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); return Z @ Y @ X
# ---------- ก้อนหินสลัก: ตัดกันของระนาบ (นูนเสมอ) แล้วลบมุม ----------
def poly(N, d):
    D = N / d[:, None]; h = ConvexHull(D); E = h.equations; V = E[:, :3] / -E[:, 3:4]; _, i = np.unique(np.round(V, 3), axis=0, return_index=True); return V[i]
def finish(P, bev, mat, emat):
    b = bmesh.new()
    for p in P: b.verts.new(p)
    r = bmesh.ops.convex_hull(b, input=b.verts[:]); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    bmesh.ops.dissolve_limit(b, angle_limit=.12, verts=b.verts[:], edges=b.edges[:]); new = set()
    if bev > 0: r = bmesh.ops.bevel(b, geom=b.edges[:], offset=bev, segments=1, affect='EDGES', clamp_overlap=True, profile=.5); new = set(r['faces'])
    b.verts.index_update(); V = [v.co[:] for v in b.verts]; F = [[v.index for v in f.verts] for f in b.faces]; M = [emat if f in new else mat for f in b.faces]; b.free(); return np.array(V), F, M
def rock(c, h, bone, R=None, seed=0, jit=.09, bev=.034, sq=3.3, mir=True, mat='rock', emat='edge', floor=False, tag='rock', chip=2):
    rng = np.random.default_rng(seed + 11); h = A(*h); R = np.eye(3) if R is None else R; N = []
    for a in range(3):
        for s in (-1, 1): v = np.zeros(3); v[a] = s; N.append(v + rng.normal(0, .10, 3))
    diag = [A(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x != 0) + (y != 0) + (z != 0) >= 2]
    for i in rng.choice(len(diag), 12, replace=False): N.append(nrm(diag[i]) + rng.normal(0, .14, 3))
    N = nrm(np.array(N)); q = sq / (sq - 1); d = (np.abs(N * h) ** q).sum(1) ** (1 / q) * (1 + rng.uniform(-jit, jit, len(N)))
    d[rng.choice(np.arange(6, len(N)), chip, replace=False)] *= .86      # มุมบิ่น
    if not mir and abs(c[0]) < 1e-9: N = np.concatenate([N, N * A(-1, 1, 1)]); d = np.concatenate([d, d])      # ชิ้นกลาง: สมมาตร
    def place(V):
        V = V @ R.T + A(*c)
        if floor: V[:, 2] = np.maximum(V[:, 2], 0)
        return V
    V = place(poly(N, d)); V2, F, M = finish(V, min(bev, h.min() * .38), mat, emat)
    Lq = place(poly(N[:8], d[:8] * .94)); lv, lf, _ = finish(Lq, 0, mat, emat)
    return put(V2, F, M, bone, mir=mir, tag=tag, low=(lv, lf))
def block(c, h, bone, R=None, seed=0, p=3.4, n=4, taper=0., emat='edge'):      # ก้อนมนยาว (นิ้ว ฝ่ามือ): กล่องมน สลักบิดนิดเดียว
    rng = np.random.default_rng(seed + 31); h = A(*h); R = np.eye(3) if R is None else R
    def shape(n):
        g = np.linspace(-1, 1, n + 1); g = np.sign(g) * np.abs(g) ** .8; V, F = [], []
        for ax in range(3):
            for s in (-1, 1):
                o = len(V); i1, i2 = (ax + 1) % 3, (ax + 2) % 3
                for u in g:
                    for v in g: q = np.zeros(3); q[ax] = s; q[i1] = u; q[i2] = v; V.append(q)
                for i in range(n):
                    for j in range(n): a = o + i * (n + 1) + j; f = [a, a + n + 1, a + n + 2, a + 1]; F.append(f if s > 0 else f[::-1])
        V = np.array(V); _, ix, inv = np.unique(np.round(V, 5), axis=0, return_index=True, return_inverse=True); V = V[ix]; F = [[int(inv.ravel()[i]) for i in f] for f in F]
        V = V / ((np.abs(V) ** p).sum(1) ** (1 / p))[:, None]; return V, F
    def place(V): return (V * h * (1 + taper * V[:, 2:3] * A(1, 1, 0))) @ R.T + A(*c)
    V, F = shape(n); V = V * (1 + rng.uniform(-.045, .045, (len(V), 1))); lv, lf = shape(1); lv = lv * 1.18
    corner = (np.sort(np.abs(V / np.abs(V).max(1, keepdims=True)), axis=1)[:, 1] > .72); M = [emat if sum(corner[i] for i in f) >= 3 else 'rock' for f in F]
    return put(place(V), F, M, bone, smooth=True, tag='rock', low=(place(lv), lf))
def limb(a, b, r0, r1, bands, bone, seed, gap=.008, depth=.42, sq=3.3):      # ปลอกก้อนหินรอบแท่งแขนขา (กว้างแคบต่างกัน)
    a, b = A(*a), A(*b); ax = b - a; L = np.linalg.norm(ax); ax /= L; X = nrm(np.cross(A(0, 1, 0), ax)); Y = np.cross(ax, X); rng = np.random.default_rng(seed)
    for j, (t0, t1, k, ph) in enumerate(bands):
        w = rng.uniform(.62, 1.4, k); w *= TAU / w.sum(); th = TAU * ph / k
        for i in range(k):
            m = th + w[i] / 2; th += w[i]; e = X * math.cos(m) + Y * math.sin(m); tg = np.cross(e, ax); s0, s1 = t0 + rng.uniform(-.07, .07), t1 + rng.uniform(-.07, .07); r = r0 + (r1 - r0) * (s0 + s1) / 2; tn = math.tan(min(w[i] / 2, .75))
            c = a + ax * L * (s0 + s1) / 2 + e * r * (1 - depth / 2)
            rock(c, (r * tn * .96 - gap, r * depth / 2 + .012 + rng.uniform(-.008, .012), L * (s1 - s0) / 2 - gap), bone, R=np.stack([tg, e, ax], 1) @ euler(rng.uniform(-7, 7), rng.uniform(-11, 11), 0), seed=seed * 31 + j * 7 + i, sq=sq)
# ---------- ลำตัว ----------
def torso():
    def r(c, h, bone, e=(0, 0, 0), s=0, **k): rock(c, h, bone, R=euler(*e), seed=s, **k)
    r((.315, .27, 2.26), (.30, .17, .215), 'chest', (-6, 8, -14), 1)      # กล้ามอก
    r((.40, .17, 2.50), (.27, .18, .085), 'chest', (-20, 20, -18), 2)      # ไหปลาร้า
    r((0, .27, 2.40), (.085, .13, .13), 'chest', s=3, mir=False)
    r((.135, .325, 1.945), (.128, .105, .090), 'spine3', (0, 5, -8), 4)      # หน้าท้อง 3 แถว
    r((.122, .312, 1.755), (.116, .100, .085), 'spine2', (0, 3, -8), 5)
    r((.108, .285, 1.575), (.104, .095, .082), 'spine1', (0, 0, -8), 6)
    r((.355, .20, 1.865), (.12, .17, .125), 'spine3', (0, 24, -22), 7); r((.31, .17, 1.645), (.105, .165, .10), 'spine2', (0, 20, -22), 8)      # ชายโครง
    r((.60, .03, 2.12), (.13, .25, .22), 'chest', (0, 14, 0), 9); r((.46, -.14, 1.86), (.14, .21, .17), 'spine3', (0, 22, 0), 10)      # สีข้าง
    r((.45, -.10, 2.64), (.31, .26, .14), 'chest', (0, 22, 0), 11)      # บ่า
    r((0, -.20, 2.66), (.18, .17, .15), 'chest', s=12, mir=False)
    r((.235, -.34, 2.40), (.22, .155, .215), 'chest', (6, -6, 16), 13); r((.55, -.25, 2.30), (.19, .17, .22), 'chest', (0, 15, 34), 14)      # สะบัก
    r((.19, -.33, 2.04), (.18, .13, .15), 'spine3', (0, 8, 12), 15); r((.16, -.28, 1.79), (.15, .12, .115), 'spine2', (0, 0, 12), 16); r((.14, -.25, 1.59), (.13, .11, .09), 'spine1', s=17)
    r((.635, .17, 2.34), (.15, .17, .19), 'chest', (0, 12, -30), 23)      # อุดร่องอกกับไหล่
    r((0, -.38, 2.18), (.095, .09, .17), 'chest', s=24, mir=False); r((0, -.33, 1.83), (.08, .085, .17), 'spine3', s=25, mir=False)
    r((0, .20, 1.33), (.14, .15, .12), 'hips', s=18, mir=False)
    r((.235, .15, 1.40), (.155, .15, .11), 'hips', (0, -8, -14), 19); r((.22, -.18, 1.37), (.20, .16, .16), 'hips', (0, 0, 15), 20); r((.41, -.02, 1.44), (.12, .21, .13), 'hips', (0, -15, 0), 21)
# ---------- แขน ขา เท้า ----------
def arms():
    limb(SHO, ELB, .28, .245, [(.16, .60, 5, .1), (.60, .97, 5, .6)], 'shoulder.R', 3)
    rock((.91, -.02, 2.33), (.27, .30, .26), 'shoulder.R', R=euler(0, 30, 0), seed=40)      # ก้อนหัวไหล่
    rock(ELB + A(.02, -.07, 0), (.19, .21, .17), 'elbow.R', R=euler(15, 25, 0), seed=41)
    limb(ELB, WRI + A(0, 0, -.03), .255, .345, [(.04, .40, 6, .2), (.40, .73, 6, .7), (.73, 1.0, 7, .2)], 'elbow.R', 5)
    limb(WRI + A(0, -.01, .09), WRI + HU * .13, .275, .235, [(0, 1, 7, .5)], 'wrist.R', 13, gap=.010)
def legs():
    limb(HIP, KNE, .275, .245, [(.00, .53, 6, .0), (.53, .97, 5, .5)], 'thigh.R', 7)
    rock(KNE + A(.0, .13, .0), (.17, .14, .17), 'shin.R', R=euler(0, -15, 0), seed=42)
    limb(KNE, ANK, .245, .285, [(.05, .50, 5, .5), (.50, 1.05, 6, .0)], 'shin.R', 9)
    # เท้าเป็นกลุ่มก้อนหินมน บานที่ปลายเท้า
    rock((.66, -.03, .24), (.29, .28, .22), 'foot.R', R=euler(0, 0, -10), seed=50, floor=True, sq=2.6)
    for i, (x, y, w, h) in enumerate(((.43, .34, .15, .15), (.73, .45, .18, .17), (1.01, .30, .145, .14))): rock((x, y, h * .93), (w, .19, h), 'toe.R', R=euler(0, 0, 4 - 14 * i), seed=51 + i, floor=True, sq=2.7)
    rock((.60, -.35, .15), (.20, .16, .16), 'foot.R', seed=55, floor=True, sq=2.6)
    rock((.645, .15, .40), (.22, .20, .12), 'foot.R', R=euler(-18, 0, -10), seed=56, sq=2.8)
    rock((.98, -.06, .17), (.12, .21, .16), 'foot.R', R=euler(0, 14, -10), seed=57, floor=True, sq=2.6)
    rock((.37, -.06, .16), (.10, .19, .14), 'foot.R', R=euler(0, -12, -6), seed=58, floor=True, sq=2.6)
# ---------- มือ: ฝ่ามือ + 4 นิ้ว x 3 ท่อน + หัวแม่มือ (กำหลวม) ----------
HU = nrm(A(.04, .10, -1.)); HPn = nrm(A(-.97, -.22, 0) - HU * (A(-.97, -.22, 0) @ HU)); HS = np.cross(HU, HPn)      # ลงนิ้ว · ฝ่ามือ · ไปทางนิ้วชี้
HSC = 1.15
def hp(u, s, p): return WRI + (HU * u + HS * s + HPn * p) * HSC
def seg(a, b, w, t, bone, seed, gap=.012):      # ท่อนนิ้วยาวมน เว้นร่องระหว่างข้อ
    a, b = hp(*a), hp(*b); ax = b - a; L = np.linalg.norm(ax); ax /= L; X = nrm(HS - ax * (HS @ ax)); Y = np.cross(ax, X)
    block((a + b) / 2, (w * HSC, t * HSC, L / 2 - gap + .014), bone, R=np.stack([X, Y, ax], 1), seed=seed)
FINGERS = []
def hands():
    R = np.stack([HS, HPn, HU], 1)
    block(hp(.140, -.004, -.050), (.305 * HSC, .112 * HSC, .165 * HSC), 'wrist.R', R=R, seed=60, p=4., n=6, taper=.06)      # หลังมือก้อนเดียว
    block(hp(.170, -.01, .060), (.255 * HSC, .070 * HSC, .135 * HSC), 'wrist.R', R=R, seed=62)      # ฝ่ามือ
    for i, (s, l) in enumerate(((.232, .97), (.078, 1.06), (-.078, 1.02), (-.232, .88))):
        nm = ('index', 'mid', 'ring', 'ring')[i]; K0 = (.305, s, -.095); K1 = (.305 + .205 * l, s * 1.02, -.085); K2 = (.305 + .320 * l, s * 1.01, .045); K3 = (.305 + .270 * l, s, .190 * l); w = .061 if i < 3 else .055
        seg(K0, K1, w, .083, nm + '1.R', 70 + i); seg(K1, K2, w * .97, .075, nm + '2.R', 80 + i); seg(K2, K3, w * .92, .064, nm + '3.R', 90 + i)
        block(hp(.296, s, -.135), (w * 1.04 * HSC, .072, .078), 'wrist.R', R=R, seed=65 + i, p=2.6)      # สันข้อนิ้ว 4 ก้อน
        FINGERS.append((K0, K1, K2, K3))
    T0, T1, T2, T3 = (.06, .290, .00), (.290, .395, .105), (.490, .265, .180), (.53, .15, .19); seg(T0, T1, .095, .098, 'thumb1.R', 95); seg(T1, T2, .082, .084, 'thumb2.R', 96, gap=.006)
    FINGERS.append((T0, T1, T2, T3))
# ---------- แกนในต่อเนื่อง (ลาวาใต้รอยแยก) ----------
def dist(L, P):
    d = np.full(len(P), 9.)
    for op, fn, k, a, b in L: d = np.minimum(d, fn(P))
    return d
CORE = {}
def core():
    T, R, L = Clay(.028), Clay(.026), Clay(.028)      # ลำตัว แขน+มือ ขา
    T.ell((0, .02, 2.26), (.62, .385, .39), .12).ell((.32, .02, 2.34), (.36, .35, .30), .12).ell((0, .015, 1.82), (.415, .365, .38), .12).ell((0, -.005, 1.42), (.435, .32, .21), .10)
    T.bone((0, 0, 2.5), (0, .12, 2.76), .24, .15, .10); T.bone((0, -.04, 2.56), (.72, -.02, 2.38), .22, .20, .10)
    R.chain([SHO, ELB, WRI], [.245, .215, .24], .05); R.bone(ELB + (WRI - ELB) * .25, ELB + (WRI - ELB) * .78, .235, .275, .08); R.ell(hp(.19, 0, .0), (.14, .14, .14), .05)
    for n, K in enumerate(FINGERS):
        for i in range(3): R.bone(hp(*K[i]), hp(*K[i + 1]), .036, .032, .02)
    L.chain([HIP, KNE, ANK, A(.65, .01, .22)], [.242, .218, .25, .18], .05); L.bone((.65, -.2, .15), (.70, .30, .13), .12, .11, .05); L.ell((.20, 0, 1.40), (.27, .28, .20), .08)
    CORE.clear()
    for nm, C, n in (('torso', T, 1500), ('arm', R, 1300), ('leg', L, 900)):
        V, Q = C.mesh(1, half=True); v, f = reduce(V, Q, n); lv, lf = reduce(V, Q, n // 5); CORE[nm] = C; put(v, f, 'core', 'auto', smooth=True, tag='core', part=nm, low=(lv, [list(x) for x in lf]))
# ---------- หัว ----------
def headclay():
    C = Clay(.011)
    C.ell((0, .13, 2.88), (.205, .225, .235), .05); C.ell((0, .20, 2.72), (.175, .185, .135), .06); C.ell((.115, .27, 2.775), (.085, .10, .07), .04)      # กะโหลก คาง โหนกแก้ม
    C.bone((0, .345, 2.915), (.17, .305, 2.95), .058, .045, .03); C.bone((0, .355, 2.965), (0, .32, 3.02), .07, .05, .04)      # สันคิ้ว
    C.ell((.092, .40, 2.852), (.078, .075, .040), .022, op='-')
    return C
def stone_tri(pts, mat, bone, bev=.006, mir=True, emat=None):
    V, F, M = finish(A(*pts) if False else np.array(pts, float), bev, mat, emat or mat); return put(V, F, M, bone, mir=mir, tag='head')
def head():
    V, Q = headclay().mesh(2); v, f = reduce(V, Q, 1300); put(v, f, 'face', 'head', tag='head')
    rock((0, .355, 2.705), (.125, .075, .075), 'jaw', seed=115, mat='face', emat='face', mir=False, tag='head', chip=0)      # หินปิดหลังหนวด
    # จมูกเหลี่ยม
    stone_tri([(-.028, .36, 2.905), (.028, .36, 2.905), (-.075, .39, 2.755), (.075, .39, 2.755), (-.038, .545, 2.772), (.038, .545, 2.772), (0, .555, 2.81), (0, .41, 2.73), (-.022, .415, 2.89), (.022, .415, 2.89)], 'face', 'head', .008, mir=False, emat='faceedge')
    # คิ้วหนักขมวด: หัวคิ้วต่ำ หางเชิด
    rock((.105, .385, 2.935), (.108, .062, .036), 'head', R=euler(-10, -18, -16), seed=100, mat='face', emat='faceedge', bev=.012, tag='head')
    rock((.062, .355, 2.975), (.062, .055, .04), 'head', R=euler(-20, -30, -5), seed=101, mat='face', emat='faceedge', bev=.012, tag='head')
    rock((.160, .345, 2.795), (.082, .085, .055), 'head', R=euler(0, 25, -30), seed=102, mat='face', emat='faceedge', bev=.012, tag='head')
    # ตาเฉียงเรืองแสง
    E = [(.028, .398, 2.838), (.075, .412, 2.877), (.150, .372, 2.888), (.105, .405, 2.840), (.080, .420, 2.855), (.08, .385, 2.856)]
    V, F, M = finish(np.array(E), 0, 'eye', 'eye'); V = (V - A(.09, .40, 2.86)) * A(1.0, 1, .95) + A(.092, .408, 2.858); put(V, F, M, 'head', tag='eye')
    for i, (c, h, e) in enumerate((((.085, .405, 2.901), (.082, .030, .019), (0, -24, -14)), ((.105, .400, 2.818), (.070, .028, .017), (0, -20, -16)))): rock(c, h, 'head', R=euler(*e), seed=110 + i, mat='face', emat='faceedge', bev=.010, tag='head', chip=0)      # เปลือกตาบน ล่าง
def strand(C, r0, bone, mat='beard', n=12, sg=12, wave=.014, ph=0., flat=.62, mir=False, mx=1):      # ปอยเคราสลักเป็นร่อง
    t = np.linspace(0, 1, n + 1); c = bez(C, t).copy(); c[:, 0] += wave * np.sin(t * TAU * 1.5 + ph) * np.minimum(t * 3, 1); r = r0 * np.clip(1 - t ** 2.2, 0, 1) ** .7 * (.75 + .25 * np.minimum(t * 5, 1)) + .004
    P, F, uv = tube(c, r, sg, up=(0, 1, 0), sec=lambda w, a: 1 + .15 * np.cos(w * 4) + (.075 * np.cos(w * 9 + a * 5) if sg > 9 else 0))
    T, U, X = frames(c, (0, 1, 0)); i = np.round(uv[:, 0] * n).astype(int); d = P - c[i]; P = P - U[i] * ((d * U[i]).sum(1) * (1 - flat))[:, None]
    P = P * A(mx, 1, 1); F = F if mx > 0 else F[:, ::-1]; M = [mat if (int(math.floor(uv[f, 1].mean() * sg)) % 2 == 0) else mat + '_dk' for f in F]
    G = P.reshape(n + 1, sg + 1, 3); G = G[sorted({*range(0, n + 1, 3), n})][:, sorted({*range(0, sg + 1, 3), sg})]; a_, b_ = G.shape[:2]; lF = []      # ตัวเบา: ใช้จุดเดิมของตัวละเอียด
    for i in range(a_ - 1):
        for j in range(b_ - 1): q = i * b_ + j; lF += [[q, q + b_, q + b_ + 1], [q, q + b_ + 1, q + 1]]
    lP = G.reshape(-1, 3); Cn = np.repeat(G[:, :-1].mean(1), b_, axis=0); lF = np.array(lF)
    if (np.cross(lP[lF[:, 1]] - lP[lF[:, 0]], lP[lF[:, 2]] - lP[lF[:, 0]]) * (lP - Cn)[lF].sum(1)).sum() < 0: lF = lF[:, ::-1]
    put(P, F, M, bone, mir=mir, tag='beard', st=np.stack([uv[:, 0] * np.linalg.norm(np.diff(c, axis=0), axis=1).sum(), uv[:, 1]], 1), low=(lP, [list(map(int, x)) for x in lF]))
def beard():
    C = Clay(.014); C.bone((0, .36, 2.72), (0, .43, 2.45), .17, .14, .05, fl=((0, 1, 0), .55)); C.bone((0, .43, 2.45), (0, .48, 2.20), .14, .035, .05, fl=((0, 1, 0), .55)); C.bone((.14, .28, 2.76), (.19, .34, 2.48), .09, .05, .05)
    V, Q = C.mesh(1); v, f = reduce(V, Q, 700, half=True); put(v, f, 'beard_dk', 'beard1', tag='beard')
    # ชั้นหน้า: 11 ปอย (กลางยาวสุด)
    S = [(0.0, 2.73, .0, 2.07, .070, .60), (.062, 2.735, .105, 2.15, .064, .585), (.125, 2.75, .200, 2.27, .060, .545), (.170, 2.765, .275, 2.40, .052, .48), (.195, 2.80, .300, 2.56, .042, .40)]
    for i, (x0, z0, x1, z1, r, y1) in enumerate(S):
        for m in ((1,) if i == 0 else (1, -1)):
            strand([(x0, .40 - .2 * x0, z0), (x0 * 1.25, .60 - .35 * x0, z0 - .12), (x1 * .92, y1 - .02, z1 + .22), (x1, y1, z1)], r, 'beard1' if x0 < .1 else 'beardS.R' if m > 0 else 'beardS.L', ph=i * 1.9 + (m < 0), n=12, mx=m)
    for i, (x0, x1, z1) in enumerate(((.033, .055, 2.22), (.095, .15, 2.33))):      # ชั้นแทรก
        for m in (1, -1): strand([(x0, .42, 2.66), (x0 * 1.3, .57, 2.54), (x1, .55, z1 + .16), (x1, .57 - .2 * x1, z1)], .048, 'beard2', ph=4 + i, n=10, mx=m, mat='beard')
    for m in (1, -1):      # หนวดโค้งลง
        strand([(.016, .505, 2.712), (.13, .575, 2.722), (.21, .53, 2.63), (.30, .46, 2.44)], .044, 'jaw', mat='mous', n=12, wave=.008, mx=m, flat=.8)
        strand([(.028, .49, 2.678), (.09, .59, 2.65), (.13, .565, 2.56), (.175, .535, 2.40)], .036, 'jaw', mat='mous', n=10, wave=.01, mx=m, flat=.8)
        # ผมข้างและหลัง
        for i, (a, b, c, r) in enumerate((((.175, .22, 2.99), (.29, .22, 2.84), (.29, .25, 2.46), .060), ((.19, .10, 3.00), (.33, .06, 2.80), (.31, .05, 2.45), .068), ((.15, -.03, 3.01), (.27, -.14, 2.80), (.25, -.13, 2.42), .070), ((.06, -.08, 3.02), (.09, -.23, 2.82), (.10, -.21, 2.42), .075), ((.185, .16, 2.98), (.30, .14, 2.80), (.29, .16, 2.44), .062), ((.175, .04, 3.00), (.31, -.05, 2.80), (.29, -.04, 2.42), .066), ((.11, -.06, 3.01), (.18, -.20, 2.80), (.18, -.18, 2.40), .072), ((.02, -.09, 3.02), (.02, -.24, 2.80), (.03, -.22, 2.38), .070))):
            strand([a, b, c], r * 1.3, 'hair', n=9, ph=i, mat='mous', mx=m, flat=.55, sg=9)
HPIV, HK, BK = A(0, .17, 2.70), 1.15, A(1.38, 1.14, 1.12)
LONG = 1.17      # เครายาวขึ้น (ไม่รวมผม หนวด)
def build():
    OUT.clear(); FINGERS.clear(); reset(); torso(); arms(); legs(); hands(); core(); n = len(OUT); head(); m = len(OUT); beard()
    for i, p in enumerate(OUT[n:], n): k = HK if i < m else (BK * A(1, 1, LONG) if p.bone.startswith('beard') else BK); p.V = HPIV + (p.V - HPIV) * k; p.low = None if p.low is None else (HPIV + (p.low[0] - HPIV) * k, p.low[1])
    for p in OUT[m:]:
        if p.bone.startswith('beard'):
            fwd = lambda V: V + A(0, 1., 0) * (.085 * np.clip((2.55 - V[:, 2]) / .45, 0, 1))[:, None]; p.V = fwd(p.V); p.low = None if p.low is None else (fwd(p.low[0]), p.low[1])
    return list(OUT)
