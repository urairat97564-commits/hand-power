# ชุดปั้นของในแผนที่ด้วย Blender (bpy) → ข้อมูลของ art/props*.bin
# หน่วยเมตร แกน z ขึ้น (ในเกม: x เท่าเดิม y = z ของ Blender z = y ของ Blender) · ปั้นสองรอบ: P.hi = ละเอียด / เบา
# ของแข็ง (เดินชน ยืนบน) ประกาศไปพร้อมกับชิ้นที่ปั้น: P.S
import bpy, bmesh, math, random, numpy as np
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
TAU = math.tau
# วัสดุของเกม: 0 เรียบ 2 หินก่อ 3 กระเบื้อง 4 พุ่มใบทึบ 5 โคม 8 ไม้ 9 หินธรรมชาติ 10 เรืองแสง 12 ธง 13 โลหะ 17 แป้นไม้ 18 ฟาง 20 หินสกัด 21 หญ้าเนิน 22 เปลือกโอ๊ก
WOOD, WOOD2, OAK = (.20, .115, .075), (.30, .19, .12), (.44, .27, .15); STONE, SLAB, ROCK = (.50, .485, .50), (.64, .62, .60), (.47, .46, .47); GOLD, IRON = (.95, .68, .26), (.12, .10, .11); PALE = (.60, .43, .27); HAY = (.86, .64, .27); GRASS = (.26, .46, .12)
def tint(c, k): return tuple(v * k for v in c)
def lerp(a, b, t): return a + (b - a) * t
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def outward(bm):      # recalc_face_normals พลาดได้ (กลับในนอกทั้งก้อน): ก้อนปิดที่ปริมาตรติดลบให้กลับหน้า
    bm.normal_update(); seen = set()
    for f0 in bm.faces:
        if f0 in seen: continue
        isl = [f0]; seen.add(f0); closed = True
        for f in isl:
            for e in f.edges:
                if len(e.link_faces) != 2: closed = False
                for g in e.link_faces:
                    if g not in seen: seen.add(g); isl.append(g)
        if not closed: continue
        c = isl[0].verts[0].co; vol = 0.0
        for f in isl:
            L = [v.co - c for v in f.verts]
            for i in range(1, len(L) - 1): vol += L[0].dot(L[i].cross(L[i + 1]))
        if vol < 0: bmesh.ops.reverse_faces(bm, faces=isl)
    bm.normal_update()
class Prop:
    def __init__(s, name, hi=True): s.name, s.hi, s.parts, s.S, s.L, s.T = name, hi, [], [], [], []; s.R = random.Random(sum(map(ord, name)) * 77); s.occ = []
    def rr(s, a, b): return a + (b - a) * s.R.random()
    def seg(s, h, l): return h if s.hi else l
    # ใส่ชิ้น (bmesh หรือ (จุด, หน้า)): วัสดุ สี · uv: 'box' ฉายตามระนาบ (เมตร) | ฟังก์ชัน (co, n) → (u, v) | รายการ uv ต่อมุม · sm = มุมที่ถือว่าโค้งเรียบ (องศา) · cf = ฟังก์ชันคูณสีตามจุด · up = ไม่นับเป็นตัวบังแสง
    def add(s, bm, M, col, uv='box', sm=40, cf=None, xf=None, ao=1.0, us=1.0, occ=True):
        if isinstance(bm, tuple): v, f = bm; b = bmesh.new(); V = [b.verts.new(p) for p in v]; [b.faces.new([V[i] for i in q]) for q in f if len(set(q)) > 2]; bm = b
        if xf is not None: bm.transform(xf)
        if sm != 'keep': bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if sm != 'keep': outward(bm)
        bm.normal_update(); s.parts.append((bm, M, col, uv, 40 if sm == 'keep' else sm, cf, ao, us, occ)); return bm
    # ---------- ของแข็ง (หน่วยเมตรในกรอบของชิ้น: a = x, e = y ของ Blender) ----------
    def cyl(s, x, y, r, z0, z1, nc=False, ri=0): s.S.append(dict(t='c', v=[x, y, r, z0, z1, ri], nc=int(nc)))
    # กล่องหมุนรอบแกนตั้ง: ศูนย์ x y มุม a (หมุนแบบ Blender ทวนเข็มมองจากบน) ครึ่งกว้าง hx hy · บน z1 หรือ [z ที่ -hx, z ที่ +hx] (ลาดตามแกน x ของกล่อง)
    def box(s, x, y, a, hx, hy, z0, z1, nc=False): s.S.append(dict(t='b', v=[x, y, a, hx, hy], z0=z0 if isinstance(z0, (list, tuple)) else [z0, z0], z1=z1 if isinstance(z1, (list, tuple)) else [z1, z1], nc=int(nc)))
    # แนวยาวกว้าง w: จาก p ถึง q (จุด 3 มิติ = ผิวบน) หนา h
    def bar(s, p, q, w, h, nc=False): d = Vector(q) - Vector(p); L = math.hypot(d.x, d.y); s.box((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, math.atan2(d.y, d.x), L / 2, w / 2, [p[2] - h, q[2] - h], [p[2], q[2]], nc)
    # รูปทรงอิสระ: อ่านผิวบน/ผิวล่างจากโมเดลจริงเป็นตาราง (ช่องละ h เมตร) · obs = bmesh หรือรายการ bmesh
    def grid(s, obs, h=.3, nc=False): s.S.append(dict(t='g', ob=obs if isinstance(obs, list) else [obs], h=h, nc=int(nc)))
# ---------- รูปทรง ----------
def cube(sx, sy, sz, bv=0.0, seg=1, c=(0, 0, 0)):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=(sx, sy, sz), verts=b.verts); bmesh.ops.translate(b, vec=c, verts=b.verts)
    if bv > 0: bmesh.ops.bevel(b, geom=b.edges[:] + b.verts[:], offset=min(bv, min(sx, sy, sz) * .45), segments=seg, profile=.5, affect='EDGES')
    return b
def jit(b, k, sd=0, f=1.0):      # ขยับผิวเล็กน้อย ไม่ให้เหลี่ยมเป๊ะ
    for v in b.verts: v.co += Vector(noise.noise_vector(v.co * f + Vector((sd * 1.7, sd * .9, sd * 2.3)))) * k
    return b
def lathe(pr, n, ang=TAU, wob=None):      # pr = [(r, z)…]
    b = bmesh.new(); full = abs(ang - TAU) < 1e-6; R = []; m = n if full else n + 1
    for r, z in pr:
        if r < 1e-5: v = b.verts.new((0, 0, z)); R.append([v] * m)
        else: R.append([b.verts.new((r * (wob(a, z) if wob else 1) * math.cos(a), r * (wob(a, z) if wob else 1) * math.sin(a), z)) for a in [ang * i / n for i in range(m)]])
    for p, q in zip(R, R[1:]):
        for i in range(n):
            j = (i + 1) % m; f = []
            for v in (p[i], p[j], q[j], q[i]):
                if v not in f: f.append(v)
            if len(f) > 2:
                try: b.faces.new(f)
                except ValueError: pass
    return b
def rock(P, r, sd, sz=(1, 1, 1), cuts=7, sub=None, k=.22):      # ก้อนหิน: ทรงกลมถี่ ดันผิวด้วยนอยส์ ตัดหน้าเรียบแบบหินแตก
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub or P.seg(4, 2), radius=1); R = random.Random(sd * 991 + 5); o = Vector((R.random() * 50, R.random() * 50, R.random() * 50)); C = []
    for i in range(cuts): n = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .8) + (.5 if i == 0 else 0))).normalized(); C.append((n, .72 + .22 * R.random()))
    for v in b.verts:
        d = v.co.normalized(); q = d * (1 + k * noise.noise(d * 1.6 + o) + k * .5 * noise.noise(d * 3.7 + o))
        for n, h in C:
            t = q.dot(n)
            if t > h: q -= n * (t - h) * .88
        q *= 1 + .035 * noise.noise(d * 9 + o); v.co = Vector((q.x * sz[0], q.y * sz[1], q.z * sz[2])) * r
    return b
def tube(pts, rad, n, uv0=0, twist=0, cap=True, shape=None):      # ท่อตามเส้น: คืน bmesh + uv ต่อหน้า (รอบ, ยาว)
    b = bmesh.new(); uvl = b.loops.layers.uv.new('u'); P = [Vector(p) for p in pts]; m = len(P); T = [(P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized() for i in range(m)]; s = T[0].orthogonal().normalized(); R = []; L = [0]
    for i in range(1, m): L.append(L[-1] + (P[i] - P[i - 1]).length)
    rmax = max(rad) if isinstance(rad, (list, tuple)) else rad; per = max(1, round(TAU * rmax))
    for i in range(m):
        s = (s - T[i] * s.dot(T[i])).normalized(); t = T[i].cross(s); r = rad[i] if isinstance(rad, (list, tuple)) else rad; R.append([b.verts.new(P[i] + (s * math.cos(a + twist * L[i]) + t * math.sin(a + twist * L[i])) * r * (shape(a, L[i] / max(L[-1], 1e-6), i) if shape else 1)) for a in [TAU * j / n for j in range(n)]])
    for i in range(m - 1):
        for j in range(n):
            k = (j + 1) % n; f = b.faces.new((R[i][j], R[i][k], R[i + 1][k], R[i + 1][j]))
            for l, (u, v) in zip(f.loops, ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))): l[uvl].uv = (uv0 + L[v], u / n * per)
    if cap:
        for r_ in (R[0], R[-1]):
            f = b.faces.new(r_)
            for l in f.loops: l[uvl].uv = (l.vert.co.x, l.vert.co.y)
    return b
def qd(b, ul, Q, uv, n):      # สี่เหลี่ยมหนึ่งแผ่น หันหน้าไปทาง n เสมอ
    a = (Vector(Q[1]) - Vector(Q[0])).cross(Vector(Q[2]) - Vector(Q[0])) + (Vector(Q[2]) - Vector(Q[0])).cross(Vector(Q[3]) - Vector(Q[0]))
    if a.dot(Vector(n)) < 0: Q = Q[::-1]; uv = uv[::-1]
    f = b.faces.new([b.verts.new(p) for p in Q])
    for l, u in zip(f.loops, uv): l[ul].uv = u
def cat(pts, n):      # เส้นโค้งผ่านทุกจุด (Catmull-Rom)
    P = [Vector(p) for p in pts]; o = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(n): t = j / n; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-1]]
def T_(x=0, y=0, z=0, a=0, rx=0, ry=0, s=1): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Scale(s, 4)
def beam(P, p, q, w, h, col=WOOD2, M=8, bv=.02, jk=.012, sd=0):      # ไม้เหลี่ยมจาก p ถึง q (ยาวตามแกน x ของชิ้น)
    p, q = Vector(p), Vector(q); d = q - p; L = d.length; b = cube(L, w, h, bv if P.hi else 0); 
    if P.hi and L > 1 and jk: bmesh.ops.subdivide_edges(b, edges=[e for e in b.edges if e.calc_length() > L * .8], cuts=max(1, int(L / .8)), use_grid_fill=True); jit(b, jk, sd + L)
    uv = lambda co, n, w=w: (co.x + sd * .37, (co.y if abs(n.z) > .5 else co.z) + sd * .61); X = d.normalized(); up = Vector((0, 0, 1)); Y = up.cross(X); Y = Y.normalized() if Y.length > 1e-4 else Vector((0, 1, 0)); Z = X.cross(Y); m = Matrix((( *[X[0], Y[0], Z[0]], (p.x + q.x) / 2), (X[1], Y[1], Z[1], (p.y + q.y) / 2), (X[2], Y[2], Z[2], (p.z + q.z) / 2), (0, 0, 0, 1)))
    baked(P, b, M, col, uv, m, 35)
def baked(P, b, M, col, uv, m, sm=40, cf=None, us=1, ao=1):      # คิด uv ในกรอบของชิ้นก่อน แล้วค่อยย้ายที่
    b.normal_update(); l_ = b.loops.layers.uv.get('u') or b.loops.layers.uv.new('u')
    for f in b.faces:
        for l in f.loops: l[l_].uv = uv(l.vert.co, f.normal)
    P.add(b, M, col, 'own', sm, cf, m, ao, us)
def boxuv(co, n): a = max(range(3), key=lambda i: abs(n[i])); return (co.y, co.z) if a == 0 else (co.x, co.z) if a == 1 else (co.x, co.y)
def uvrand(sd): o = (sd * 3.17 % 7, sd * 1.93 % 5); return lambda co, n: tuple(a + b for a, b in zip(boxuv(co, n), o))
def block(P, x, y, z, sx, sy, sz, a=0, col=STONE, M=20, bv=.05, sd=0, rx=0, ry=0, jk=.03, bs=0):      # หินสกัดก้อนเดียว
    b = cube(sx, sy, sz, bv * (1 if P.hi else 0), bs or (2 if P.hi else 1))
    if P.hi and jk: jit(b, jk, sd, 2.0)
    P.add(b, M, col, uvrand(sd), 35, None, T_(x, y, z, a, rx, ry))
# ---------- ส่งออก ----------
AOD = None
def aodirs(n=28):
    o = []
    for i in range(n): z = math.sqrt((i + .5) / n); r = math.sqrt(1 - z * z); a = i * 2.39996; o.append(Vector((r * math.cos(a), r * math.sin(a), z)))
    return o
def bake(P, ground=None, dist=2.2, scale=1.0):
    D = aodirs(P.seg(28, 14)); VV = []; FF = []; n = 0; BM = []
    for bm, M, col, uv, sm, cf, ao, us, occ in P.parts:
        bm.verts.ensure_lookup_table()
        if occ: VV += [v.co.copy() for v in bm.verts]; idx = {v: i for i, v in enumerate(bm.verts)}; FF += [[idx[v] + n for v in f.verts] for f in bm.faces]; n += len(bm.verts)
    if ground is not None: k = len(VV); g = 40; VV += [Vector((-g, -g, ground)), Vector((g, -g, ground)), Vector((g, g, ground)), Vector((-g, g, ground))]; FF.append([k, k + 1, k + 2, k + 3])
    tree = BVHTree.FromPolygons(VV, FF); out = {}; cnt = 0; V = []; I = []; cache = {}
    for pi, (bm, M, col, uv, sm, cf, aok, us, occ) in enumerate(P.parts):
        ul = bm.loops.layers.uv.get('u'); cs = math.cos(math.radians(sm)); fa = {f: max(f.calc_area(), 1e-9) for f in bm.faces}
        for f in bm.faces:
            fn = f.normal; ids = []
            for l in f.loops:
                v = l.vert; N = Vector((0, 0, 0))
                for g in v.link_faces:
                    if g.normal.dot(fn) > cs: N += g.normal * fa[g]
                N = N.normalized() if N.length > 1e-9 else fn; co = v.co; t = l[ul].uv if uv == 'own' or uv is None else uv(co, fn) if callable(uv) else boxuv(co, fn)
                key = (pi, v.index if v.index >= 0 else id(v), round(N.x, 2), round(N.y, 2), round(N.z, 2), round(t[0] * us, 3), round(t[1] * us, 3)); i = out.get(key)
                if i is None:
                    k2 = (pi, id(v), round(N.x, 1), round(N.y, 1), round(N.z, 1)); a = cache.get(k2)
                    if a is None:
                        q = N.to_track_quat('Z', 'Y').to_matrix(); o = co + N * .012 * scale; s = 0
                        for d in D:
                            h = tree.ray_cast(o, q @ d, dist * scale)
                            if h[0] is not None: s += 1 - (h[3] / (dist * scale)) ** .7 * .9
                        a = 1 - s / len(D); a = max(.12, a) ** 1.15; q_ = getattr(P, 'aoq', 0); a = round(a * q_) / q_ if q_ else a; cache[k2] = a
                    a = 1 - (1 - a) * aok; c = [x * (.30 + .74 * a) for x in col] if M not in (5, 10) else list(col)
                    if cf: r = cf(co, N); c = [x * y for x, y in zip(c, r if isinstance(r, tuple) else (r, r, r))]
                    i = out[key] = len(V); V.append((co.x, co.z, co.y, N.x, N.z, N.y, *c, M, t[0] * us, t[1] * us))
                ids.append(i)
            for k in range(1, len(ids) - 1): I.append((ids[0], ids[k], ids[k + 1]))
    V = np.array(V, np.float64); I = np.array(I, np.int64)
    if P.hi: P.sol = solids(P, tree)
    return V, I
def solids(P, tree):
    o = []
    for s in P.S:
        r = lambda L: [round(float(x), 4) for x in L]
        if s['t'] == 'c': o.append(['c', *r(s['v']), s['nc']])
        elif s['t'] == 'b': o.append(['b', *r(s['v']), *r(s['z0']), *r(s['z1']), s['nc']])
        else:
            V, F, n = [], [], 0
            for bm in s['ob']: bm.verts.index_update(); V += [v.co.copy() for v in bm.verts]; F += [[v.index + n for v in f.verts] for f in bm.faces]; n += len(bm.verts)
            bt = BVHTree.FromPolygons(V, F); h = s['h']; A = np.array(V); lo, hi = A.min(0), A.max(0); x0, y0 = lo[0] - h * .5, lo[1] - h * .5; nx, ny = int(math.ceil((hi[0] - x0) / h)) + 2, int(math.ceil((hi[1] - y0) / h)) + 2; U, D = [], []
            for j in range(ny):
                for i in range(nx): p = (x0 + i * h, y0 + j * h); a = bt.ray_cast(Vector((*p, hi[2] + 1)), Vector((0, 0, -1))); b = bt.ray_cast(Vector((*p, lo[2] - 1)), Vector((0, 0, 1))); U.append(-9999 if a[0] is None else round(a[0].z * 100)); D.append(9999 if b[0] is None else round(b[0].z * 100))
            o.append(['g', *r([x0, y0, h]), nx, ny, s['nc'], U, D])
    return o
# ตรวจ: ผิวบนของโมเดลกับของแข็งตรงกันไหม (สุ่มจุดในรัศมี R)
def blend(P, path):
    for i, (bm, M, col, *_) in enumerate(P.parts):
        me = bpy.data.meshes.new(f'{P.name}_{i}'); bm.to_mesh(me); ob = bpy.data.objects.new(f'{P.name}_{i:03d}_m{M}', me); bpy.context.scene.collection.objects.link(ob); k = f'm{M}_{"_".join(f"{c:.2f}" for c in col)}'; m = bpy.data.materials.get(k) or bpy.data.materials.new(k); m.diffuse_color = (*[min(c, 1) for c in col], 1); m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF')
        if b: b.inputs['Base Color'].default_value = (*[min(c, 1) for c in col], 1); b.inputs['Roughness'].default_value = .85
        me.materials.append(m)
        for p in me.polygons: p.use_smooth = True
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
