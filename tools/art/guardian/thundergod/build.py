# ประกอบเทพสายฟ้า: ชิ้นส่วน → คลี่ผิวแยกกลุ่ม → ลงสี/อบ → กระดูก → ค้อนเป็นวัตถุแยกบนกระดูก weapon → thundergod.blend
# python build.py  (ต้องมี bpy numpy scipy xatlas pillow)
import sys, os, time, io, math, numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import Model, Part, unwrap, reduce, A, Vector, BVHTree, nrm, hsh, bpy
import preview as PV, body as B, paint as PT, rig as RG
from scipy.spatial import cKDTree
T0 = time.time()
P = PV.model(); bv = B.body_cache; BONES = RG.bones(); BD = {b[0]: (b[2], b[3]) for b in BONES}; SK = RG.Skinner(bv, BD)
def tris(F, M):
    T, C = [], []
    for f, m in zip(F, M):
        for k in range(1, len(f) - 1): T.append((f[0], f[k], f[k + 1])); C.append(PT.CLS.index(m))
    return np.array(T), np.array(C)
def normals(V, F, smooth, mir):      # แนวผิวต่อมุม: หักคมเมื่อเกินมุมกำหนด
    cr = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fn = nrm(cr); key = np.round(V * 2e4).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); G = inv.ravel()[F]; acc = np.zeros((G.max() + 1, 3))
    for i in range(3): np.add.at(acc, G[:, i], cr)
    N = nrm(acc)[G]
    if not smooth: hard = (N * fn[:, None]).sum(2) < .80; N = np.where(hard[..., None], fn[:, None], N)
    if mir: N = np.where((np.abs(V[F][..., 0:1]) < 1e-5) & (np.arange(3) == 0), 0, N); N = nrm(N)
    return N
def group(p):
    if p.bone == 'weapon': return 'hammer'
    if p.tag == 'body': return 'skin'
    if p.tag in ('head', 'eye', 'nail'): return 'head'
    if p.tag in ('hand', 'foot'): return 'hand'
    if p.tag in ('hair', 'beard', 'brow'): return 'hair'
    if p.tag == 'cloth': return 'cloth'
    return 'armor' if p.mat[0] == 'armor' else 'gold'
def split(p):      # แตกจุดตาม (จุด, ชนิด, แนวผิว) → V, F, N, A, src
    T, Cl = tris(p.F, p.mat); ar = np.linalg.norm(np.cross(p.V[T[:, 1]] - p.V[T[:, 0]], p.V[T[:, 2]] - p.V[T[:, 0]]), axis=1); T, Cl = T[ar > 1e-10], Cl[ar > 1e-10]
    N = normals(p.V, T, p.smooth, p.mir); key = np.c_[T.ravel(), np.repeat(Cl, 3), np.round(N.reshape(-1, 3) * 500).astype(int)]; _, fi, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); F = inv.ravel().reshape(-1, 3); src = T.ravel()[fi]
    Q = np.zeros((len(fi), 4)); Q[:, 0] = np.repeat(Cl, 3)[fi]; Q[:, 1:3] = p.st[src]; c = p.V.mean(0); d = np.linalg.norm(p.V[src] - c, axis=1); Q[:, 3] = d / max(d.max(), 1e-9)
    return dict(p=p, V=p.V[src], F=F, N=N.reshape(-1, 3)[fi], A=Q, src=src)
H = [split(p) for p in P]
for h in H: h['g'] = group(h['p']); h['W'] = SK(h['p'], h['V'])
print('pieces', len(H), 'split', round(time.time() - T0))
# ---------- คลี่ผิวทีละกลุ่ม ขนาดช่องตามพื้นที่จริง x น้ำหนักความละเอียด ----------
BOOST = dict(skin=1.0, head=3.2, hand=1.5, hair=.6, gold=.85, armor=.95, cloth=.9, hammer=1.1); groups = {}
for h in H: groups.setdefault(h['g'], []).append(h)
info = {}
for g, l in groups.items():
    n = 0; Vs, Fs = [], []
    for h in l: Vs.append(h['V']); Fs.append(h['F'] + n); n += len(h['V'])
    Vs, Fs = np.concatenate(Vs), np.concatenate(Fs); ix, uf, uv, asp = unwrap(Vs, Fs, pad=2, res=1024); assert (ix[uf] == Fs).all(); area = np.linalg.norm(np.cross(Vs[Fs[:, 1]] - Vs[Fs[:, 0]], Vs[Fs[:, 2]] - Vs[Fs[:, 0]]), axis=1).sum() / 2
    e1, e2 = uv[uf[:, 1]] - uv[uf[:, 0]], uv[uf[:, 2]] - uv[uf[:, 0]]; a_uv = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() / 2
    cnt = 0
    for h in l:
        m = len(h['F']); h['uf'] = uf[cnt:cnt + m]; h['uvc'] = uv[h['uf']]; cnt += m
    info[g] = (area * BOOST[g] / max(a_uv, .2), asp); print('unwrap', g, len(Fs), 'area %.2f fill %.2f' % (area, a_uv), round(time.time() - T0))
def fit(k):
    M = Model('thundergod', BONES)
    for g, (a, asp) in info.items():
        w = int(math.sqrt(a * k * asp)); hh = int(math.sqrt(a * k / asp))
        if w > 2040 or hh > 2040: return None
        M.rect(g, w, hh, None, pad=3)
    try: M.pack(); return M
    except AssertionError: return None
lo, hi = 1e3, 4e7
for _ in range(30):
    mid = math.sqrt(lo * hi); lo, hi = (mid, hi) if fit(mid) else (lo, mid)
M = fit(lo); paint = PT.paint_factory(PT.Veins(bv[0], bv[1]), B.GROOVES)
for g in M.R: M.paint[g] = paint
def add_part(items, g, lod):      # รวมชิ้นในกลุ่มเดียวกัน (แยกกลับด้าน/ไม่กลับ) · ทุกมุมเป็นจุดของตัวเอง
    for mir in (True, False):
        got = [h for h in items if h['p'].mir == mir]
        if not got: continue
        V, U, N, Q, W = [], [], [], [], {}; n = 0
        for h in got:
            F = h['F']; V.append(h['V'][F].reshape(-1, 3)); N.append(h['cn'].reshape(-1, 3) if 'cn' in h else h['N'][F].reshape(-1, 3)); U.append(h['uvx'].reshape(-1, 2)); Q.append(h['A'][F].reshape(-1, 4))
            for k, w in h['W'].items(): W.setdefault(k, []).append((n, np.asarray(w)[F].ravel()))
            n += len(F) * 3
        WW = {}
        for k, l in W.items():
            a = np.zeros(n)
            for o, w in l: a[o:o + len(w)] = w
            WW[k] = a
        M.add(Part(np.concatenate(V), np.arange(n).reshape(-1, 3), np.concatenate(U), g, WW, np.concatenate(Q), mir=mir, N=np.concatenate(N)), lod)
for g, l in groups.items():
    for h in l: h['uvx'] = h['uvc']
    add_part(l, g, 'h')
# ---------- ตัวเบา: รูปหยาบต่อชิ้น + uv จากผิวละเอียดของชิ้นเดียวกัน ----------
def low_mesh(h):
    p = h['p']; V, F = p.V, tris(p.F, p.mat)[0]; diag = np.linalg.norm(np.ptp(p.V, axis=0)); lw = p.low
    if isinstance(lw, tuple):
        ix, lf = lw[1], lw[2]; return V[ix], tris(lf, ['skin'] * len(lf))[0]
    if lw is None:
        fixed = dict(body=1220, head=450, hand=470, foot=200)
        if p.tag in fixed: n = fixed[p.tag]
        elif p.tag in ('hair', 'beard') and len(F) > 300: n = int(len(F) * .14)
        elif p.tag == 'eye' and p.mat[0] == 'eye': n = 10
        elif p.tag in ('gold', 'gem', 'hammer') and diag > .28 and len(F) > 60: n = max(14, int(len(F) * .085))
        else: return None
    else:
        if lw >= 1: return V, F
        n = max(12, int(len(F) * lw))
    return reduce(V, F, n, half=False)
def bary_uv(Vh, T, UV, t, q):
    a, b, c = Vh[T[t]]; v0, v1, v2 = b - a, c - a, q - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; den = d00 * d11 - d01 * d01 + 1e-18; v = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den; return (1 - v - w) * UV[t, 0] + v * UV[t, 1] + w * UV[t, 2]
def charts(uf):
    c = np.arange(uf.max() + 1)
    while True:
        mn = c[uf].min(1); c2 = c.copy(); [np.minimum.at(c2, uf[:, j], mn) for j in range(3)]; c2 = c2[c2]
        if (c2 == c).all(): return c[uf[:, 0]]
        c = c2
LOW = {}
for h in H:
    got = low_mesh(h)
    if got is None: continue
    lv, lf = got; lv = np.asarray(lv, float); lf = np.asarray(lf)
    if not len(lf): continue
    lf = lf[np.linalg.norm(np.cross(lv[lf[:, 1]] - lv[lf[:, 0]], lv[lf[:, 2]] - lv[lf[:, 0]]), axis=1) > 1e-9]
    Vh, T = h['V'], h['F']; ch = charts(h['uf']); tree = BVHTree.FromPolygons(Vh.tolist(), T.tolist()); sub = {}; U = np.zeros((len(lf), 3, 2)); cls = np.zeros(len(lf))
    for i, f in enumerate(lf):
        near = tree.find_nearest(Vector(lv[f].mean(0)))[2]; k = ch[near]
        if k not in sub: j = np.nonzero(ch == k)[0]; sub[k] = (BVHTree.FromPolygons(Vh.tolist(), T[j].tolist()), j)
        t, j = sub[k]
        for q in range(3): r = t.find_nearest(Vector(lv[f[q]])); U[i, q] = bary_uv(Vh, T, h['uvc'], j[r[2]], np.array(r[0]))
        cls[i] = h['A'][T[near, 0], 0]
    used, inv = np.unique(lf, return_inverse=True); lv = lv[used]; lf = inv.reshape(-1, 3); Q = np.zeros((len(lv), 4))
    LOW.setdefault(h['g'], []).append(dict(p=h['p'], V=lv, F=lf, uvx=np.clip(U, 0, 1), A=Q, cn=normals(lv, lf, h['p'].smooth, h['p'].mir), W=SK(h['p'], lv)))
cnt = lambda L: sum(len(h['F']) * (2 if h['p'].mir else 1) for h in L)
print('low tris', {g: cnt(l) for g, l in LOW.items()}, sum(cnt(l) for l in LOW.values()), 'high', cnt(H), round(time.time() - T0))
for g, l in LOW.items(): add_part(l, g, 'l')
M.bake(aorays=32, aofar=.35, aomin=.52, cavk=.14); print('baked', round(time.time() - T0))
from PIL import Image
for k, a in M.tex.items():      # ตัดบิตท้ายให้ไฟล์เล็ก
    q = dict(normal=3, color=2, rough=6, glow=3, metal=8).get(k, 1); M.tex[k] = np.clip((a.astype(int) + q // 2) // q * q, 0, 255).astype(np.uint8)
    b = io.BytesIO(); Image.fromarray(M.tex[k][::-1]).save(b, 'WEBP', quality=80); print('webp', k, '%.2f MB' % (len(b.getvalue()) / 1e6))
def hammer_split(rig):      # แยกค้อนเป็นวัตถุของตัวเอง ผูกกับกระดูก weapon
    from mathutils import Matrix
    for src, name in (('thundergod_h', 'hammer'), ('thundergod_l', 'hammer_l')):
        o = bpy.data.objects[src]; gi = o.vertex_groups['weapon'].index; vw = np.array([any(g.group == gi and g.weight > .99 for g in v.groups) for v in o.data.vertices])
        hv = o.hide_viewport; o.hide_viewport = False; bpy.context.view_layer.objects.active = o
        for ob in bpy.context.selected_objects: ob.select_set(False)
        o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT'); o.data.vertices.foreach_set('select', vw)
        o.data.polygons.foreach_set('select', np.array([all(vw[i] for i in p.vertices) for p in o.data.polygons])); o.data.edges.foreach_set('select', np.array([all(vw[i] for i in e.vertices) for e in o.data.edges]))
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
        n = [ob for ob in bpy.context.selected_objects if ob != o][0]; n.name = n.data.name = name; n.modifiers.clear(); n.vertex_groups.clear()
        b = rig.data.bones['weapon']; n.parent = rig; n.parent_type = 'BONE'; n.parent_bone = 'weapon'; n.matrix_parent_inverse = (rig.matrix_world @ b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
        o.hide_viewport = hv; n.hide_viewport = n.hide_render = src.endswith('_l')
        print(name, 'tris', len(n.data.polygons), '·', src, len(o.data.polygons))
import anim
def finish(rig): hammer_split(rig); anim.build(rig)
M.save(HD + '/thundergod.blend', actions=finish); print('done', round(time.time() - T0))
