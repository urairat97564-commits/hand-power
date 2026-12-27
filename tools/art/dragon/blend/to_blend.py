# มังกรเพลิงจากไฟล์เกม → dragon.blend (ตัว + เกล็ด + กระดูก 90 ชิ้น + ภาพลาย) · to_blend.py <โฟลเดอร์โปรเจกต์> <โฟลเดอร์ dump> <ผลลัพธ์.blend>
# แกน Blender: หน้า = +Y บน = +Z ขวาของมังกร = +X (แกนเดิม x หน้า y บน z ข้าง → X=z Y=x Z=y)
import bpy, sys, json, os, numpy as np
from mathutils import Vector
R, D, OUT = sys.argv[1:4]; m = json.load(open(D + '/m.json')); T = m['rest']
dt = np.dtype([('p', '<i2', 3), ('mt', '<u2'), ('n', 'i1', 4), ('u', '<u2', 2), ('b', 'u1', 4), ('w', 'u1', 4), ('c', 'u1', 4)]); V = np.fromfile(D + '/v.raw', dt); I = np.fromfile(D + '/i.raw', '<u4').reshape(-1, 3); n0 = m['n0'] // 3
ax = lambda P: np.asarray(P, float)[..., [2, 0, 1]]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection
# ---------- กระดูก ----------
bs = T['bs']; N = [f'spine{i:02d}' for i in range(24)] + ['head', 'jaw']; SD = ['f_up', 'f_low', 'f_meta', 'f_foot', 'f_toe', 'h_up', 'h_low', 'h_meta', 'h_foot', 'h_toe', 'w_hum', 'w_fore'] + [f'w_fin{f}_{j}' for f in range(5) for j in range(4)]
B = [(N[i], None if i == 0 else N[i - 1], (-bs[i], 0, 0), (-(bs[i + 1] if i < 23 else 4.75), 0, 0)) for i in range(24)]; HS = T['HS']; hg = T['hinge']; h0 = T['HX'] * 0
B += [('head', 'spine00', (0, 0, 0), (.62, .02, 0)), ('jaw', 'head', (hg[0] * HS * T['HX'], hg[1] * HS + T['HY'], 0), (.55, -.10, 0))]
bz = lambda A, M, E, t: tuple(a * (1 - t) ** 2 + q * 2 * t * (1 - t) + e * t * t for a, q, e in zip(A, M, E))
def near(x): return N[int(np.argmin([abs(-x - s) for s in bs]))]
for sd, g in (('R', 1), ('L', -1)):
    q = lambda p: (p[0], p[1], p[2] * g); n = lambda k: SD[k] + '.' + sd
    for k, J, f, ft, tl in ((0, T['fore'], T['fk'][0], T['ff'][0], T['ftl'][0]), (5, T['hind'], T['fk'][1], T['ff'][1], T['ftl'][1])):
        toe = [f[0] + ft[0] * .10 * tl, f[1] + ft[1] * .10 * tl, f[2]]; tip = [f[0] + ft[0] * .22 * tl, f[1] + ft[1] * .22 * tl, f[2]]; P = J[:4] + [toe, tip]
        for j in range(5): B.append((n(k + j), near(J[0][0]) if j == 0 else n(k + j - 1), q(P[j]), q(P[j + 1])))
    W = T['wing']; B.append((n(10), near(W[0][0]), q(W[0]), q(W[1]))); B.append((n(11), n(10), q(W[1]), q(W[2])))
    for f in range(5):
        A = W[2] if f < 4 else W[1]; P = [bz(A, T['mid'][f], T['tip'][f], t) for t in (0, 1 / 3, 2 / 3, 1)]; e = [2 * a - .5 * b - .5 * a for a, b in zip(P[3], P[2])]; e = [a + (a - b) * .12 for a, b in zip(P[3], P[2])]; P.append(e)
        for j in range(4): B.append((n(12 + f * 4 + j), n(11 if f < 4 else 10) if j == 0 else n(12 + f * 4 + j - 1), q(P[j]), q(P[j + 1])))
assert len(B) == 90
ad = bpy.data.armatures.new('rig'); ao = bpy.data.objects.new('rig', ad); C.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
for nm, p, h, t in B: b = ad.edit_bones.new(nm); b.head, b.tail = Vector(ax(h)), Vector(ax(t)); b.parent = ad.edit_bones[p] if p else None
bpy.ops.object.mode_set(mode='OBJECT'); ad.display_type = 'STICK'; ao.show_in_front = True
# ---------- วัสดุ ----------
def img(k, cs): i = bpy.data.images.load(os.path.abspath(f'{R}/art/dragon_h{k}.webp')); i.colorspace_settings.name = cs; i.pack(); return i
IM = {k: img(k, 'sRGB' if k == 'c' else 'Non-Color') for k in 'cxyek'}
def mat(name, vc=False, emis=2.5, met=0.):
    M = bpy.data.materials.new(name); M.use_nodes = True; t = M.node_tree; L = t.links.new; bs_ = t.nodes['Principled BSDF']; tx = {}
    for j, k in enumerate('cxyek'): x = tx[k] = t.nodes.new('ShaderNodeTexImage'); x.image = IM[k]; x.label = dict(c='colour', x='normal X', y='normal Y', e='fire glow', k='cavity')[k]; x.location = (-900, 500 - j * 290)
    col = tx['c'].outputs[0]
    if vc: a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'tint'; mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(col, mx.inputs[6]); L(a.outputs[0], mx.inputs[7]); col = mx.outputs[2]
    L(col, bs_.inputs['Base Color']); cb = t.nodes.new('ShaderNodeCombineColor'); cb.inputs[2].default_value = 1; L(tx['x'].outputs[0], cb.inputs[0]); L(tx['y'].outputs[0], cb.inputs[1]); nm = t.nodes.new('ShaderNodeNormalMap'); L(cb.outputs[0], nm.inputs['Color']); L(nm.outputs[0], bs_.inputs['Normal'])
    rp = t.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[1].color = (1, .22, .02, 1); L(tx['e'].outputs[0], rp.inputs[0]); L(rp.outputs[0], bs_.inputs['Emission Color']); bs_.inputs['Emission Strength'].default_value = emis; bs_.inputs['Roughness'].default_value = .45; bs_.inputs['Metallic'].default_value = met; return M
NMAT = {0: 'skin', 1: 'horn', 2: 'membrane', 3: 'tongue', 4: 'eye', 5: 'scale', 6: 'scute', 7: 'claw_tooth', 8: 'fin', 9: 'frill'}
# ---------- ตาข่าย ----------
def mesh(name, F, vc):
    u, inv = np.unique(F, return_inverse=True); F = inv.reshape(-1, 3); v = V[u]; P = ax(v['p'] / 32767 * 5.4); me = bpy.data.meshes.new(name)
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); vn = ax(v['n'][:, :3]); flip = (fn * vn[F].sum(1)).sum(1) < 0; F[flip] = F[flip][:, ::-1]
    me.from_pydata(P.tolist(), [], F.tolist()); uv = me.uv_layers.new(name='UVMap'); li = np.zeros(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', li); UV = v['u'] / 65535; uv.data.foreach_set('uv', np.c_[UV[li, 0], 1 - UV[li, 1]].astype('f4').ravel())
    me.shade_smooth(); ob = bpy.data.objects.new(name, me); C.objects.link(ob); k = (v['mt'] >> 8).astype(int); ids = sorted(set(k[F[:, 0]].tolist()))
    for i in ids: me.materials.append(mat(('scale' if vc else NMAT.get(i, f'm{i}')) + '_mat', vc))
    me.polygons.foreach_set('material_index', np.array([ids.index(x) for x in k[F[:, 0]]], 'i4'))
    if vc: ca = me.color_attributes.new('tint', 'BYTE_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[v['c'][:, :3] / 255, np.ones(len(v))].astype('f4').ravel())
    nz = ob.vertex_groups; G = [nz.new(name=b[0]) for b in B]; w = v['w'] / 255
    for j in range(4):
        for b in range(90):
            q = np.where((v['b'][:, j] == b) & (w[:, j] > .003))[0]
            if len(q):
                for val in np.unique(w[q, j]): G[b].add(q[w[q, j] == val].tolist(), float(val), 'ADD')
    md = ob.modifiers.new('rig', 'ARMATURE'); md.object = ao; ob.parent = ao; print(name, len(P), len(F), ids); return ob
mesh('dragon_body', I[:n0].copy(), False); mesh('dragon_scales', I[n0:].copy(), True); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT), compress=True); print('size', os.path.getsize(OUT))
