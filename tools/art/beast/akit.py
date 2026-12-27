# ชุดปั้นสัตว์: รูปทรงเนื้อต่อเนื่อง (ระยะถึงผิว + รวมแบบนุ่ม) → Blender (ลดหน้า, คลี่ UV, ใส่กระดูกและน้ำหนักอัตโนมัติ) → อบสีขน/เงา
# แกนแบบ Blender: หน้า = +y บน = +z (ในเกม x เท่าเดิม y=z z=y)
import bpy, bmesh, math, numpy as np, os, sys
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
TAU = math.tau
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
A = lambda *v: np.array(v, dtype=np.float64)
def rot(ax, a):
    c, s = math.cos(a), math.sin(a); x, y, z = np.array(ax, float) / np.linalg.norm(ax); return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s], [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])
# ---------- รูปทรงพื้นฐาน (คืนระยะถึงผิวโดยประมาณ) ----------
class Shape:
    def __init__(s, h=.008): s.h, s.L = h, []
    # แท่งปลายมนสองรัศมี a→b · fl = (ด้านแบน เวกเตอร์, อัตรา) ทำให้แบนในทิศนั้น
    def bone(s, a, b, r0, r1, k=.02, fl=None, op='+', mir=False):
        a, b = A(*a), A(*b); m = max(r0, r1) * 1.05 + k; s.L.append((op, 'b', (a, b, r0, r1, fl), k, np.minimum(a, b) - m, np.maximum(a, b) + m))
        if mir: q = A(-1, 1, 1); s.bone(a * q, b * q, r0, r1, k, None if fl is None else (A(*fl[0]) * q, fl[1]), op)
    # ทรงรี c รัศมี r หมุน R
    def ell(s, c, r, k=.02, R=None, op='+', mir=False):
        c, r = A(*c), A(*r); m = r.max() + k; s.L.append((op, 'e', (c, r, R), k, c - m, c + m))
        if mir: q = np.diag([-1., 1, 1]); s.ell(c * A(-1, 1, 1), r, k, None if R is None else q @ R @ q, op)
    def chain(s, P, r, k=.02, fl=None, op='+', mir=False):
        for i in range(len(P) - 1): s.bone(P[i], P[i + 1], r[i], r[i + 1], k, fl, op, mir)
    def ev(s, pr, P):
        t = pr[1]
        if t == 'e':
            c, r, R = pr[2]; q = P - c
            if R is not None: q = q @ R
            l = np.linalg.norm(q / r, axis=-1); g = np.linalg.norm(q / (r * r), axis=-1); return np.where(l > 1e-6, l * (l - 1) / np.maximum(g, 1e-9), -r.min())
        a, b, r0, r1, fl = pr[2]; q = P - a; ba = b - a
        if fl is not None: n = A(*fl[0]) / np.linalg.norm(fl[0]); e = (q @ n)[..., None] * n; u = np.clip((q @ ba) / max(ba @ ba, 1e-12), 0, 1); d = q - u[..., None] * ba; dn = (d @ n); d2 = d + (dn * (1 / fl[1] - 1))[..., None] * n; return (np.linalg.norm(d2, axis=-1) - (r0 + (r1 - r0) * u)) * min(1, fl[1] * 1.3)
        u = np.clip((q @ ba) / max(ba @ ba, 1e-12), 0, 1); return np.linalg.norm(q - u[..., None] * ba, axis=-1) - (r0 + (r1 - r0) * u)
    def field(s, extra=None):
        lo = np.min([x[4] for x in s.L if x[0] == '+'], 0) - 3 * s.h; hi = np.max([x[5] for x in s.L if x[0] == '+'], 0) + 3 * s.h; n = np.ceil((hi - lo) / s.h).astype(int) + 1; ax = [lo[i] + s.h * np.arange(n[i]) for i in range(3)]; F = np.full(n, 9., np.float32)
        for x in s.L:
            i0 = np.maximum(0, np.floor((x[4] - lo) / s.h).astype(int) - 2); i1 = np.minimum(n, np.ceil((x[5] - lo) / s.h).astype(int) + 3); 
            if (i1 <= i0).any(): continue
            sl = tuple(slice(p, q) for p, q in zip(i0, i1)); P = np.stack(np.meshgrid(*[ax[i][sl[i]] for i in range(3)], indexing='ij'), -1); d = s.ev(x, P); f = F[sl]; k = max(x[3], 1e-6)
            if x[0] == '+': e = np.maximum(k - np.abs(f - d), 0) / k; F[sl] = np.minimum(f, d) - e ** 3 * k / 6
            else: d = -d; e = np.maximum(k - np.abs(f - d), 0) / k; F[sl] = np.maximum(f, d) + e ** 3 * k / 6
        return F, lo
    def mesh(s, sm=2):
        F, lo = s.field(); V, Q = nets(F); V = V * s.h + lo; return smooth(V, Q, sm), Q
def nets(F):      # ผิวจากตารางระยะ (surface nets)
    S = F < 0; n = np.array(F.shape); c = np.zeros(n - 1, np.int8)
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1): c += S[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k]
    act = (c > 0) & (c < 8); ix = -np.ones(n - 1, np.int64); W = np.argwhere(act); ix[act] = np.arange(len(W)); sm = np.zeros((len(W), 3)); m = np.zeros(len(W)); O = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for a in O:
        for ax in range(3):
            if a[ax]: continue
            b = list(a); b[ax] = 1; fa = F[tuple((W + a).T)]; fb = F[tuple((W + b).T)]; x = (fa < 0) != (fb < 0); t = np.where(x, fa / np.where(x, fa - fb, 1), 0); p = np.tile(A(*a), (len(W), 1)); p[:, ax] += t; sm += p * x[:, None]; m += x
    V = W + sm / m[:, None]; Q = []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3; sl0 = [slice(1, -1)] * 3; sl0[ax] = slice(0, -1); sl1 = list(sl0); sl1[ax] = slice(1, None); a = S[tuple(sl0)]; b = S[tuple(sl1)]; E = np.argwhere(a != b); o = np.ones(3, int); o[ax] = 0; E = E + o; fl = a[tuple((E - o).T)]; du = np.eye(3, dtype=int)[u]; dv = np.eye(3, dtype=int)[v]; q = np.stack([ix[tuple((E - du - dv).T)], ix[tuple((E - dv).T)], ix[tuple(E.T)], ix[tuple((E - du).T)]], 1); q[~fl] = q[~fl][:, ::-1]; Q.append(q)
    return V, np.concatenate(Q)
def smooth(V, Q, it, lam=.5, mu=-.52):
    E = np.concatenate([Q[:, [i, (i + 1) % Q.shape[1]]] for i in range(Q.shape[1])]); E = np.concatenate([E, E[:, ::-1]]); cnt = np.bincount(E[:, 0], minlength=len(V))[:, None]
    for i in range(it * 2): s = np.stack([np.bincount(E[:, 0], V[E[:, 1], j], len(V)) for j in range(3)], 1) / np.maximum(cnt, 1); V = V + (s - V) * (lam if i % 2 == 0 else mu)
    return V
# ---------- นอยส์ 3 มิติแบบเวกเตอร์ ----------
def h3(i, sd): x = np.sin(i @ A(127.1, 311.7, 74.7) + sd * 17.3) * 43758.5453; return x - np.floor(x)
def ns(P, f=1, sd=0):
    P = P * f; i = np.floor(P); t = P - i; t = t * t * (3 - 2 * t); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + h3(i + A(a, b, c), sd) * (t[:, 0] if a else 1 - t[:, 0]) * (t[:, 1] if b else 1 - t[:, 1]) * (t[:, 2] if c else 1 - t[:, 2])
    return r
def fbm(P, f, sd=0, o=3): return sum(ns(P, f * 2 ** i, sd + i) * .5 ** i for i in range(o)) / sum(.5 ** i for i in range(o))
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def mix(a, b, t): t = np.asarray(t)[..., None] if np.ndim(t) else t; return np.asarray(a) * (1 - t) + np.asarray(b) * t
# ---------- Blender ----------
def obj(name, V, F, link=True):
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist() if isinstance(F, np.ndarray) else F); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def act(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def tri(o): b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(o.data); b.free()
def decim(o, n):
    act(o); tri(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, n / len(o.data.polygons)); bpy.ops.object.modifier_apply(modifier='d'); tri(o)
def arr(o): me = o.data; V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); F = np.zeros(len(me.polygons) * 3, np.int32); me.polygons.foreach_get('vertices', F); return V.reshape(-1, 3), F.reshape(-1, 3)
def vn(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); r = np.zeros_like(V)
    for i in range(3): np.add.at(r, F[:, i], n)
    return r / np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-12)
def sphere(c, r, n=12, m=8): b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=n, v_segments=m, radius=1); bmesh.ops.triangulate(b, faces=b.faces); V = np.array([v.co[:] for v in b.verts]); F = np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); return V * A(*np.broadcast_to(r, 3)) + A(*c), F
def uvs(o, margin=.004):
    act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=margin, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    me = o.data; u = np.zeros(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', u); return u.reshape(-1, 3, 2)
def autow(o, bones):      # น้ำหนักกระดูกอัตโนมัติของ Blender · bones = [(ชื่อ, แม่, หัว, ปลาย)]
    ad = bpy.data.armatures.new('rig'); ao = bpy.data.objects.new('rig', ad); bpy.context.scene.collection.objects.link(ao); act(ao); bpy.ops.object.mode_set(mode='EDIT')
    for n, p, h, t, *_ in bones: b = ad.edit_bones.new(n); b.head, b.tail = Vector(h), Vector(t); b.parent = ad.edit_bones[p] if p else None; b.roll = 0
    bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    W = np.zeros((len(o.data.vertices), len(bones))); gi = {g.index: [b[0] for b in bones].index(g.name) for g in o.vertex_groups}
    for v in o.data.vertices:
        for g in v.groups: W[v.index, gi[g.group]] = g.weight
    z = W.sum(1) < 1e-3
    if z.any():      # จุดที่ Blender หาไม่ได้: ใช้กระดูกใกล้สุด
        V = arr(o)[0][z]; D = np.stack([sd_seg(V, A(*b[2]), A(*b[3])) for b in bones], 1); W[np.where(z)[0], D.argmin(1)] = 1
    return W / W.sum(1, keepdims=True), ao
def sd_seg(P, a, b): ba = b - a; u = np.clip((P - a) @ ba / max(ba @ ba, 1e-12), 0, 1); return np.linalg.norm(P - a - u[:, None] * ba, axis=1)
def aov(V, F, N, P, n=40, far=.5):      # เงาซอกของจุด P,N จากโมเดล V,F
    T = BVHTree.FromPolygons(V.tolist(), F.tolist()); g = [(math.sqrt((i + .5) / n), i * 2.39996) for i in range(n)]; D = np.array([[r * math.cos(a), r * math.sin(a), math.sqrt(1 - r * r)] for r, a in g]); o = np.zeros(len(P))
    for i, (p, m) in enumerate(zip(P, N)):
        t = np.cross(m, [0, 0, 1.] if abs(m[2]) < .9 else [1., 0, 0]); t /= np.linalg.norm(t); b = np.cross(m, t); q = Vector(p + m * .004); s = 0
        for d in D:
            h = T.ray_cast(q, Vector(d[0] * t + d[1] * b + d[2] * m), far)
            if h[0] is not None: s += 1 - h[3] / far
        o[i] = 1 - s / n
    return o
def raster(uv, n):      # ช่องภาพ → หน้าไหน พิกัดในหน้า (ขยายขอบ)
    ID = -np.ones((n, n), np.int32); B = np.zeros((n, n, 3), np.float32); U = uv * n
    for pad in (1.6, 0):
        for f, t in enumerate(U):
            a, b, c = t; x0, y0 = np.floor(t.min(0) - pad - .5).astype(int); x1, y1 = np.ceil(t.max(0) + pad + .5).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, n), min(y1, n)
            if x1 <= x0 or y1 <= y0: continue
            d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(d) < 1e-9: continue
            X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); w1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d; w0 = 1 - w1 - w2; e = pad * max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / abs(d) if pad else 1e-6
            m = (w0 >= -e) & (w1 >= -e) & (w2 >= -e); s = (slice(y0, y1), slice(x0, x1)); m = m & (ID[s] < 0) if pad else m; ID[s] = np.where(m, f, ID[s]); W = np.stack([w0, w1, w2], -1); B[s] = np.where(m[..., None], W, B[s])
    return ID, B
