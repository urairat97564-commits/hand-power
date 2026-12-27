# ชุดปั้นร่างสถิต: ปั้นเนื้อต่อเนื่อง + ชิ้นส่วนตามสูตร (ลำตัว เกล็ด เขา ครีบ ขน) → คลี่ผิวแผ่นเดียว → อบ สี/ความนูน/แสงเรือง/ความด้าน → ใส่กระดูก → .blend
# ทำเฉพาะครึ่งขวา (x >= 0) แล้วกลับด้านเป็นข้างซ้าย: ภาพผิวละเอียดขึ้นสองเท่า · แกน: หน้า +Y บน +Z ขวา +X หน่วยเมตร
import sys, os, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, HERE + '/../beast')
import akit; from akit import nets, smooth, ns, fbm, ss, mix, vn, raster, reset, act, tri, arr, bpy, bmesh, Vector, BVHTree
TAU = math.tau; A = lambda *v: np.array(v, float)
def nrm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def hsh(*k): x = sum(np.asarray(q, float) * m for q, m in zip(k, (127.1, 311.7, 74.7, 53.3))); x = np.sin(x) * 43758.5453; return x - np.floor(x)
# ---------- ปั้นเนื้อต่อเนื่อง ----------
class Clay:
    def __init__(s, h): s.h, s.L = h, []
    def add(s, fn, lo, hi, k=.03, op='+'): s.L.append((op, fn, k, A(*lo) - k, A(*hi) + k)); return s
    def ell(s, c, r, k=.03, R=None, op='+', mir=True):      # ทรงรี (กลับด้านให้เองเมื่ออยู่ข้าง)
        c, r = A(*c), A(*r)
        def fn(P):
            q = P - c; q = q if R is None else q @ R; l = np.linalg.norm(q / r, axis=-1); g = np.linalg.norm(q / (r * r), axis=-1); return np.where(l > 1e-6, l * (l - 1) / np.maximum(g, 1e-9), -r.min())
        m = r.max() if R is not None else r; s.add(fn, c - m, c + m, k, op)
        if mir and c[0] - np.max(m) < 0 and c[0] > 1e-9: M = A(-1, 1, 1); s.add(lambda P: fn(P * M), c * M - m, c * M + m, k, op)
        return s
    def bone(s, a, b, r0, r1, k=.03, fl=None, op='+'):      # แท่งปลายมน · fl = (ทิศที่แบน, อัตรา)
        a, b = A(*a), A(*b); ba = b - a; L2 = max(ba @ ba, 1e-12)
        def fn(P):
            q = P - a; u = np.clip((q @ ba) / L2, 0, 1); d = q - u[..., None] * ba; rr = r0 + (r1 - r0) * (u * u * (3 - 2 * u) * .4 + u * .6)
            if fl is None: return np.linalg.norm(d, axis=-1) - rr
            n = nrm(A(*fl[0])); dn = d @ n; return (np.linalg.norm(d + (dn * (1 / fl[1] - 1))[..., None] * n, axis=-1) - rr) * min(1, fl[1] * 1.4)
        m = max(r0, r1) * 1.05; lo, hi = np.minimum(a, b) - m, np.maximum(a, b) + m; s.add(fn, lo, hi, k, op)
        if lo[0] < 0 and max(a[0], b[0]) > 1e-9: M = A(-1, 1, 1); s.add(lambda P: fn(P * M), A(-hi[0], lo[1], lo[2]), A(-lo[0], hi[1], hi[2]), k, op)
        return s
    def chain(s, P, r, k=.03, fl=None, op='+'):
        for i in range(len(P) - 1): s.bone(P[i], P[i + 1], r[i], r[i + 1], k, fl, op)
        return s
    def mesh(s, sm=2, half=True):      # → จุด หน้าสี่เหลี่ยม (เฉพาะ x >= 0 เมื่อ half)
        lo = np.min([x[3] for x in s.L if x[0] == '+'], 0) - 3 * s.h; hi = np.max([x[4] for x in s.L if x[0] == '+'], 0) + 3 * s.h
        if half: lo[0] = -3.5 * s.h
        n = np.ceil((hi - lo) / s.h).astype(int) + 1; ax = [lo[i] + s.h * np.arange(n[i]) for i in range(3)]; F = np.full(n, 9., np.float32)
        for op, fn, k, a, b in s.L:
            i0 = np.maximum(0, np.floor((a - lo) / s.h).astype(int) - 2); i1 = np.minimum(n, np.ceil((b - lo) / s.h).astype(int) + 3)
            if (i1 <= i0).any(): continue
            sl = tuple(slice(p, q) for p, q in zip(i0, i1)); P = np.stack(np.meshgrid(*[ax[i][sl[i]] for i in range(3)], indexing='ij'), -1); d = fn(P); f = F[sl]; k = max(k, 1e-6)
            if op == '+': e = np.maximum(k - np.abs(f - d), 0) / k; F[sl] = np.minimum(f, d) - e ** 3 * k / 6
            else: d = -d; e = np.maximum(k - np.abs(f - d), 0) / k; F[sl] = np.maximum(f, d) + e ** 3 * k / 6
        V, Q = nets(F); V = smooth(V * s.h + lo, Q, sm); return V, Q
def reduce(V, Q, n, half=True, keep=None):      # ลดหน้า · keep(P) = น้ำหนัก 0..1 ของจุดที่ลดได้มาก (น้อย = เก็บรายละเอียด)
    me = bpy.data.meshes.new('r'); me.from_pydata(V.tolist(), [], Q.tolist()); me.update(); o = bpy.data.objects.new('r', me); bpy.context.scene.collection.objects.link(o); act(o)
    if half:
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], dist=1e-5, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True); b.to_mesh(me); b.free()
    tri(o)
    if keep is not None:
        v, _ = arr(o); g = np.clip(keep(v), .05, 1); vg = o.vertex_groups.new(name='k')
        for a in np.arange(.05, 1.01, .05): i = np.nonzero(np.abs(g - a) <= .025)[0]; vg.add(i.tolist(), float(a), 'REPLACE') if len(i) else 0
    for _ in range(5):
        c = len(o.data.polygons)
        if c <= n * 1.03: break
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = max(.02, n / c); 
        if keep is not None: m.vertex_group = 'k'; m.vertex_group_factor = 1.
        bpy.ops.object.modifier_apply(modifier='d'); tri(o)
        if len(o.data.polygons) > c * .985: keep = None; o.vertex_groups.clear()
    if half:
        b = bmesh.new(); b.from_mesh(o.data)
        for e in b.edges:
            if e.is_boundary:
                for v in e.verts:
                    if v.co.x < .03: v.co.x = 0
        bmesh.ops.delete(b, geom=[f for f in b.faces if all(abs(v.co.x) < 1e-6 for v in f.verts)], context='FACES'); b.to_mesh(o.data); b.free()
    v, f = arr(o); bpy.data.objects.remove(o); return v, f
def unwrap(V, F, pad=3, res=512):      # xatlas → (ดัชนีจุดเดิม, หน้าใหม่, uv 0..1, สัดส่วน กว้าง/สูง)
    import xatlas; a = xatlas.Atlas(); a.add_mesh(V.astype('f4'), F.astype('u4'), vn(V, F).astype('f4')); co = xatlas.ChartOptions(); co.max_cost = 4.; co.normal_deviation_weight = 1.2; po = xatlas.PackOptions(); po.padding = pad; po.resolution = res; po.bruteForce = len(F) < 6000; a.generate(co, po); m, f, uv = a[0]; return m.astype(int), f.astype(int), uv, a.width / a.height
# ---------- ชิ้นส่วน ----------
class Part:      # A = ค่าประจำจุดให้ช่างสี (n×4) · W = {กระดูก: น้ำหนัก n} · rect = ชื่อช่องภาพ · own = อบสีเอง (False = ใช้ภาพช่องเดียวกับชิ้นอื่น)
    def __init__(s, V, F, uv, rect, W, A=None, mat='body', own=True, mir=True, N=None, tag=''):
        s.V = np.asarray(V, float); s.F = np.asarray(F, int).reshape(-1, 3); s.uv = np.asarray(uv, float); s.rect = rect; s.W = W; s.A = np.zeros((len(s.V), 4)) if A is None else np.asarray(A, float); s.mat, s.own, s.mir, s.tag = mat, own, mir, tag; s.N = N
def grid(nu, nv, fn):      # ตาราง (nu+1)×(nv+1): fn(U, V) → จุด · คืน จุด หน้า uv
    U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); U, V = U.ravel(), V.ravel(); P = fn(U, V); i = np.arange(nu)[:, None] * (nv + 1) + np.arange(nv)[None]; i = i.ravel(); q = np.stack([i, i + nv + 1, i + nv + 2, i + 1], 1); return P, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), np.stack([U, V], 1)
def bez(P, t): t = np.asarray(t)[..., None]; P = [A(*p) for p in P]; return P[0] * (1 - t) ** 2 + P[1] * 2 * t * (1 - t) + P[2] * t * t if len(P) == 3 else P[0] * (1 - t) ** 3 + P[1] * 3 * t * (1 - t) ** 2 + P[2] * 3 * t * t * (1 - t) + P[3] * t ** 3
def frames(C, up=(0, 0, 1)):      # กรอบตามเส้น ไม่บิด → T, U(บน), X(ข้าง)
    T = nrm(np.gradient(C, axis=0)); u = A(*up); U = []
    for t in T: u = u - t * (u @ t); u = u / max(np.linalg.norm(u), 1e-9); U.append(u)
    U = np.array(U); return T, U, np.cross(T, U)
def tube(C, r, seg, up=(0, 0, 1), half=False, sec=None):      # ท่อปลายแหลมตามเส้น C · uv = (ตามยาว, รอบวง) · half = ครึ่งวงขวา · sec(มุม, ตามยาว) = คูณรัศมี
    C = np.asarray(C, float); n = len(C) - 1; T, U, X = frames(C, up); r = np.asarray(r, float); X = X * (1 if (X[:, 0].sum() >= 0 or not half) else -1)
    def fn(a, b):
        i = np.round(a * n).astype(int); w = b * (math.pi if half else TAU); q = r[i] * (1 if sec is None else sec(w, a)); return C[i] + U[i] * (np.cos(w) * q)[:, None] + X[i] * (np.sin(w) * q)[:, None]
    P, F, uv = grid(n, seg, fn); return P, orient(P, F, C[np.round(uv[:, 0] * n).astype(int)]), uv
def orient(P, F, Cn):      # หันหน้าออกจากแกน
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); d = (n * (P[F] - Cn[F]).sum(1)).sum(); return F if d >= 0 else F[:, ::-1]
# ---------- รวมชิ้น คลี่ อบ ----------
class Model:
    def __init__(s, name, bones, T=2048): s.name, s.B, s.T = name, bones, T; s.BN = [b[0] for b in bones]; s.R = {}; s.P = {'h': [], 'l': []}; s.paint = {}; assert len(bones) <= 90 and s.BN[0] == 'root'
    noao = ('plate', 'scute', 'feather', 'tmp')
    def rect(s, k, w, h, paint, pad=3): s.R[k] = [w, h, None, pad]; s.paint[k] = paint
    def pack(s):      # จัดช่องภาพ: วางชิดล่างซ้ายทีละชิ้น จากสูงไปเตี้ย
        T = s.T; sky = np.zeros(T // 4, int); G = 4
        for k in sorted(s.R, key=lambda k: (-s.R[k][1], -s.R[k][0])):
            w, h, _, p = s.R[k]; gw, gh = math.ceil((w + 2 * p) / G), math.ceil((h + 2 * p) / G); b = None
            for x in range(0, T // G - gw + 1): y = sky[x:x + gw].max(); b = (y, x) if b is None or y < b[0] else b
            assert b and b[0] + gh <= T // G, ('atlas full', k, b, gh); sky[b[1]:b[1] + gw] = b[0] + gh; s.R[k][2] = (b[1] * G + p, b[0] * G + p)
        print('atlas used rows', sky.max() * G, 'of', T)
    def add(s, part, lod='hl'):
        for l in lod: s.P[l].append(part)
    def join(s, l):
        V, F, N, U, At, G, WW, O, M, RI = [], [], [], [], [], [], [], [], [], []; n = 0; rk = list(s.R); mats = []
        for p in s.P[l]:
            if p.mat not in mats: mats.append(p.mat)
        nb = len(s.B); ix = {k: i for i, k in enumerate(s.BN)}
        for p in s.P[l]:
            w, h, (x, y), _ = s.R[p.rect]; u = (A(x, y) + np.clip(p.uv, 0, 1) * A(w, h)) / s.T; W = np.zeros((len(p.V), nb), np.float32)
            for k, q in p.W.items(): W[:, ix[k]] += q
            nn = p.N if p.N is not None else weldn(p.V, p.F, p.mir)
            for m in ((1, -1) if p.mir else (1,)):
                a = A(m, 1, 1); ww = W
                if m < 0: ww = W[:, [ix[k[:-1] + 'L'] if k.endswith('.R') else ix[k[:-1] + 'R'] if k.endswith('.L') else i for i, k in enumerate(s.BN)]]
                V.append(p.V * a); N.append(nn * a); F.append((p.F if m > 0 else p.F[:, ::-1]) + n); U.append(u); At.append(p.A); WW.append(ww); O.append(np.full(len(p.F), int(p.own and m > 0))); M.append(np.full(len(p.F), mats.index(p.mat))); RI.append(np.full(len(p.F), rk.index(p.rect))); n += len(p.V)
        r = [np.concatenate(q) for q in (V, F, N, U, At, WW, O, M, RI)]; return r + [mats, rk]
    def bake(s, aorays=40, aofar=.5, aomin=.35, cavk=.22):
        s.pack(); V, F, N, U, At, W, O, M, RI, mats, rk = J = s.join('h'); s.J = {'h': J, 'l': s.join('l')}; print('h', len(V), 'v', len(F), 't · l', len(s.J['l'][0]), 'v', len(s.J['l'][1]), 't')
        T = s.T; own = np.nonzero(O)[0]; vo = np.unique(F[own]); s.ao = np.ones(len(V)); tg = np.concatenate([np.full(len(p.F) * (2 if p.mir else 1), p.tag in s.noao) for p in s.P['h']]); s.ao[vo] = ao(V, F[~tg], N, vo, aorays, aofar)      # เกล็ด/ขนที่ปูทับไม่ทำให้ผิวใต้มันดำ
        ID, bc = raster(U[F[own]], T); m = ID >= 0; f = own[ID[m]]; b = np.clip(bc[m], 0, 1).astype(np.float32); b /= b.sum(1, keepdims=True); fv = F[f]; at = lambda X: (X[fv] * b[..., None] if X.ndim > 1 else X[fv] * b).sum(1)
        P, Nn, Q, Ao, uv = at(V.astype(np.float32)), nrm(at(N.astype(np.float32))), at(At.astype(np.float32)), at(s.ao.astype(np.float32)), at(U.astype(np.float32)); ri = RI[f]; n = len(f); rgb = np.zeros((n, 3), np.float32); H = np.zeros(n, np.float32); gl = np.zeros(n, np.float32); ro = np.full(n, .5, np.float32); mt = np.zeros(n, np.float32)
        for i, k in enumerate(rk):
            z = ri == i
            if not z.any(): continue
            w, h, (x, y), _ = s.R[k]; r = s.paint[k](dict(P=P[z].astype(float), N=Nn[z].astype(float), A=Q[z].astype(float), ao=Ao[z].astype(float), uv=((uv[z] * T - A(x, y)) / A(w, h)))); rgb[z] = r['c']; H[z] = r.get('h', 0); gl[z] = r.get('g', 0); ro[z] = r.get('r', .5); mt[z] = r.get('m', 0)
        # ความนูน → แนวผิว: ความชันเทียบระยะจริงบนผิว (ไม่ข้ามรอยต่อ)
        full = lambda a, d=0: (lambda q: (q.__setitem__(m, a), q)[1])(np.full((T, T) + a.shape[1:], d, np.float32)); Hi, Pi = full(H), full(P.astype(np.float32)); Ri = np.full((T, T), -1); Ri[m] = f * 0 + ri
        def dif(ax):
            a, bb = np.roll(Hi, -1, ax), np.roll(Hi, 1, ax); pa, pb = np.roll(Pi, -1, ax), np.roll(Pi, 1, ax); ga = (np.roll(Ri, -1, ax) == Ri) & m; gb = (np.roll(Ri, 1, ax) == Ri) & m; da, db = np.linalg.norm(pa - Pi, axis=2), np.linalg.norm(pb - Pi, axis=2); md = np.median(da[ga]); ga &= da < md * 8; gb &= db < md * 8; sa = np.where(ga, (a - Hi) / np.maximum(da, 1e-7), 0); sb = np.where(gb, (Hi - bb) / np.maximum(db, 1e-7), 0); return np.where(ga & gb, (sa + sb) / 2, sa + sb)
        sx, sy = np.clip(dif(1), -2.5, 2.5), np.clip(dif(0), -2.5, 2.5); nm = nrm(np.stack([-sx, -sy, np.ones_like(sx)], 2))
        from scipy import ndimage as nd
        bl = lambda a, q: nd.gaussian_filter(np.where(m, a, 0), q) / np.maximum(nd.gaussian_filter(m.astype(np.float32), q), 1e-3); cav = np.clip((Hi - bl(Hi, 5)) / (np.abs(Hi - bl(Hi, 5))[m].std() * 2.2 + 1e-9), -1, 1); c = full(rgb); Aof = full(Ao.astype(np.float32)); c = c * (aomin + (1 - aomin) * Aof[..., None] ** 1.1) * (1 + cavk * cav[..., None])
        ix = nd.distance_transform_edt(~m, return_distances=False, return_indices=True); g8 = lambda a: np.clip(a[ix[0], ix[1]] * 255 + .5, 0, 255).astype(np.uint8); s.tex = dict(color=g8(c), normal=g8(nm * .5 + .5), glow=g8(full(gl)), rough=g8(full(ro)))
        if (mt > 0).any(): s.tex['metal'] = g8(full(mt))
    def save(s, path, actions=None):
        reset(); sc = bpy.context.scene; C = sc.collection; ad = bpy.data.armatures.new('rig'); ao_ = bpy.data.objects.new('rig', ad); C.objects.link(ao_); bpy.context.view_layer.objects.active = ao_; bpy.ops.object.mode_set(mode='EDIT')
        for k, p, h, t in s.B: b = ad.edit_bones.new(k); b.head, b.tail = Vector(h), Vector(t); b.parent = ad.edit_bones[p] if p else None
        bpy.ops.object.mode_set(mode='OBJECT'); ad.display_type = 'STICK'; ao_.show_in_front = True; IM = {}
        for k, a in s.tex.items():
            i = bpy.data.images.new(f'{s.name}_{k}', s.T, s.T, alpha=False); i.colorspace_settings.name = 'sRGB' if k == 'color' else 'Non-Color'; a = a if a.ndim == 3 else np.repeat(a[..., None], 3, 2); i.pixels.foreach_set(np.concatenate([a / 255, np.ones((*a.shape[:2], 1))], 2).astype(np.float32).ravel()); i.update(); i.pack(); i.use_fake_user = True; IM[k] = i
        def mat(k):
            M = bpy.data.materials.get(k)
            if M: return M
            M = bpy.data.materials.new(k); M.use_nodes = True; t = M.node_tree; L = t.links.new; P = t.nodes['Principled BSDF']; X = {}
            for j, q in enumerate(IM): x = X[q] = t.nodes.new('ShaderNodeTexImage'); x.image = IM[q]; x.location = (-700, 500 - 290 * j)
            L(X['color'].outputs[0], P.inputs['Base Color']); n = t.nodes.new('ShaderNodeNormalMap'); L(X['normal'].outputs[0], n.inputs['Color']); L(n.outputs[0], P.inputs['Normal']); L(X['rough'].outputs[0], P.inputs['Roughness']); mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (0, 0, 0, 1); L(X['color'].outputs[0], mx.inputs[7]); L(X['glow'].outputs[0], mx.inputs[0]); L(mx.outputs[2], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = 2.2
            if 'metal' in X: L(X['metal'].outputs[0], P.inputs['Metallic'])
            if k.startswith('thin_'): P.inputs['Transmission Weight'].default_value = 0; P.inputs['Alpha'].default_value = .86; P.inputs['Subsurface Weight'].default_value = .25
            return M
        for l in 'hl':
            V, F, N, U, At, W, O, M, RI, mats, rk = s.J[l]; pid = np.zeros(len(V), int); key = np.c_[np.round(V * 2e4).astype(np.int64), np.round(W.argmax(1)[:, None])]; _, fi, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); v2 = V[fi]; f2 = inv[F]; good = (f2[:, 0] != f2[:, 1]) & (f2[:, 1] != f2[:, 2]) & (f2[:, 0] != f2[:, 2]); srt = np.sort(f2, 1); _, uq = np.unique(srt, axis=0, return_index=True); k = np.zeros(len(F), bool); k[uq] = True; good &= k; Fg = F[good]; f2 = f2[good]
            me = bpy.data.meshes.new(f'{s.name}_{l}'); me.from_pydata(v2.tolist(), [], f2.tolist()); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', U[Fg.ravel()].astype('f4').ravel()); me.shade_smooth(); me.normals_split_custom_set(N[Fg.ravel()].tolist()); o = bpy.data.objects.new(f'{s.name}_{l}', me); C.objects.link(o)
            for k in mats: me.materials.append(mat(k))
            me.polygons.foreach_set('material_index', M[good].astype('i4')); w = W[fi]; g = np.argsort(-w, 1)[:, :4]; gw = np.take_along_axis(w, g, 1); gw[gw < .004] = 0; gw /= gw.sum(1, keepdims=True); VG = [o.vertex_groups.new(name=b) for b in s.BN]
            for j in range(4):
                for b in np.unique(g[:, j]):
                    q = np.nonzero((g[:, j] == b) & (gw[:, j] > 0))[0]
                    if len(q): ws = np.round(gw[q, j], 3); [VG[b].add(q[ws == z].tolist(), float(z), 'REPLACE') for z in np.unique(ws)]
            m = o.modifiers.new('rig', 'ARMATURE'); m.object = ao_; o.parent = ao_
            if l == 'l': o.hide_viewport = o.hide_render = True
            print(o.name, len(v2), 'v', len(f2), 't')
        if actions: actions(ao_)
        sc.render.fps = 30; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path), compress=True); print('saved', os.path.getsize(path) // 1024, 'KB')
def weldn(V, F, mir=True):      # แนวผิวเนียนข้ามรอยคลี่ · ขอบกลางตัว (x=0) เนียนเข้าหาอีกครึ่ง
    k = np.round(V * 2e4).astype(np.int64); _, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel(); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); r = np.zeros((inv.max() + 1, 3))
    for i in range(3): np.add.at(r, inv[F[:, i]], n)
    r = r[inv]
    if mir: r[np.abs(V[:, 0]) < 1e-5, 0] = 0
    return nrm(r)
def ao(V, F, N, idx, n=40, far=.5):
    T = BVHTree.FromPolygons(V.tolist(), F.tolist()); g = [(math.sqrt((i + .5) / n), i * 2.39996) for i in range(n)]; D = np.array([[r * math.cos(a), r * math.sin(a), math.sqrt(1 - r * r)] for r, a in g]); o = np.zeros(len(idx)); rc = T.ray_cast
    nn = N[idx]; t = nrm(np.cross(nn, np.where(np.abs(nn[:, 2:3]) < .9, A(0, 0, 1.), A(1., 0, 0)))); b = np.cross(nn, t); O = V[idx] + nn * .006
    for i in range(len(idx)):
        q = Vector(O[i]); s = 0; E = D[:, :1] * t[i] + D[:, 1:2] * b[i] + D[:, 2:] * nn[i]
        for d in E:
            h = rc(q, d, far)
            if h[0] is not None: s += 1 - h[3] / far
        o[i] = 1 - s / n
    return o
def cells(P, f, sd=0):      # ช่องเกล็ดเล็กบนผิวใดๆ (Worley): ระยะถึงขอบ, รหัสช่อง
    P = P * f; I = np.floor(P); d1 = np.full(len(P), 9.); d2 = d1.copy(); idc = np.zeros(len(P))
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                c = I + A(x, y, z); h = np.stack([hsh(c[:, 0] + sd, c[:, 1], c[:, 2], q) for q in (1, 2, 3)], 1); d = np.linalg.norm(c + .15 + .7 * h - P, axis=1); n = d < d1; d2 = np.where(n, d1, np.minimum(d2, d)); idc = np.where(n, h[:, 0], idc); d1 = np.where(n, d, d1)
    return d2 - d1, idc
