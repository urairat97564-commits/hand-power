# ตรวจท่าจาก cosmic.blend ที่บันทึกแล้ว (python check.py)
import sys, os, math, numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import bpy, anim
from scipy.spatial import cKDTree
bpy.ops.wm.open_mainfile(filepath=HD + '/cosmic.blend'); S = bpy.context.scene; ob = bpy.data.objects['rig']; me = bpy.data.objects['cosmic_h']
for o in bpy.data.objects: o.hide_viewport = o.name.endswith('_l')
def verts(o):
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; V = np.zeros(len(ev.vertices) * 3); ev.vertices.foreach_get('co', V); M = np.array(o.matrix_world); return V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
g = {x.index: x.name for x in me.vertex_groups}; dom = np.array([g[max(v.groups, key=lambda q: q.weight).group] for v in me.data.vertices]); base = np.array([d.split('.')[0] for d in dom])
thin = np.zeros(len(dom), bool)
for p in me.data.polygons:
    if me.data.materials[p.material_index].name.startswith('thin'): thin[list(p.vertices)] = True
E = np.array([e.vertices[:] for e in me.data.edges]); R0 = np.array([v.co[:] for v in me.data.vertices]); l0 = np.linalg.norm(R0[E[:, 0]] - R0[E[:, 1]], axis=1)
HAND = {sd: np.array([d.endswith('.' + sd) and d.split('.')[0].rstrip('123') in ('wrist', 'index', 'mid', 'pinky', 'thumb') for d in dom]) for sd in 'RL'}
free = thin & np.isin(base, ['cape2', 'cape3', 'cape4', 'cape5', 'ribbon2', 'ribbon3', 'ribbon4'])
dims = {k: anim.ringdim(k) for k in (1, 2, 3)}
# วงครีบข้อมือซ้าย (อยู่ในตาข่ายตัว) ต้องไม่ตัดมือ/ปลอกแขนอีกข้าง และมือตัวเอง
import gear
wc = gear.WRING_C * np.array([-1, 1, 1]); wn = np.array([.45, .15, 1.]); wn[0] = .45; wn /= np.linalg.norm(wn); q_ = R0 - wc; h_ = q_ @ wn; rr = np.linalg.norm(q_ - h_[:, None] * wn, axis=1)
LR = (np.abs(h_) < .02) & (rr > gear.WRING_R - .035) & (rr < gear.WRING_R + .03) & (base == 'twist')
RARM = np.array([d.endswith('.R') and d.split('.')[0].rstrip('123') in ('elbow', 'twist', 'wrist', 'index', 'mid', 'pinky', 'thumb') for d in dom]); LH = HAND['L']
print('left ring verts', int(LR.sum()))
CAPS = [(a, b, r) for sd in 'RL' for a, b, r in ((f'thigh.{sd}', f'shin.{sd}', .075), (f'shin.{sd}', f'foot.{sd}', .055), (f'shoulder.{sd}', f'elbow.{sd}', .06), (f'elbow.{sd}', f'wrist.{sd}', .045))]
R = anim.Rig(ob); first, last, fail = {}, {}, []
def paths(ac): return [c for l in ac.layers for s in l.strips for cb in s.channelbags for c in cb.fcurves]
for name, T in anim.LEN.items():
    ac = bpy.data.actions[name]; ob.animation_data.action = ac; ob.animation_data.action_slot = ac.slots[0]; loop = name in anim.LOOP
    for c in paths(ac):
        if c.data_path.endswith('scale') or (c.data_path.endswith('location') and '"root"' not in c.data_path): fail.append((name, 'bad curve', c.data_path))
    n = int(ac.frame_end); Q = []; stretch = 0; zmin = 9; clr = {1: 9., 2: 9., 3: 9.}; pen = 0; hands = []; lr = 9.
    for f in range(1, n + 1):
        S.frame_set(f); V = verts(me); l = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); stretch += 0; bad = int(((l > 4 * l0) & (l > .04)).sum()); stretch = max(stretch, bad)
        q = np.array([ob.pose.bones[b].rotation_quaternion[:] for b in R.N]); Q.append(q)
        rv_ = [verts(bpy.data.objects[f'ring{k}']) for k in (1, 2, 3)]; zmin = min(zmin, V[:, 2].min(), *[v[:, 2].min() for v in rv_])
        if True:
            body = V[~thin]
            for k in (1, 2, 3):
                o = bpy.data.objects[f'ring{k}']; M = np.array(o.matrix_world); c, n0, rin, rout, hw = dims[k]; A3 = M[:3, :3]; q_ = (body - M[:3, 3]) @ A3; d = np.linalg.norm(q_, axis=1); q_ = q_[(d > rin - .06) & (d < rout + .08)]
                clr[k] = min(clr[k], float(anim.clear(q_, n0, rin, rout, hw)[0]))
            fv = V[free]; X = {b: np.array(ob.matrix_world @ ob.pose.bones[b].head) for c_ in CAPS for b in c_[:2]}
            for a, b, r in CAPS:
                ab = X[b] - X[a]; t = np.clip((fv - X[a]) @ ab / (ab @ ab), .08, .95); pen = max(pen, int((np.linalg.norm(fv - X[a] - t[:, None] * ab, axis=1) < r - .012).sum()))
            lr = min(lr, float(cKDTree(V[LR]).query(V[RARM | LH])[0].min()))
            hands.append(float(cKDTree(V[HAND['R']]).query(V[HAND['L']])[0].min()))
        if f == 1: first[name] = V
        if f == n: last[name] = V
    Q = np.array(Q); seq = np.concatenate([Q[-2:-1], Q, Q[1:2]]) if loop else Q
    # ความเร็วเชิงมุมต่อเฟรม (เวกเตอร์) → การเปลี่ยนความเร็ว
    a, b = seq[:-1], seq[1:]; rel = np.stack([a[..., 0] * b[..., 0] + (a[..., 1:] * b[..., 1:]).sum(-1), *np.moveaxis(a[..., :1] * b[..., 1:] - b[..., :1] * a[..., 1:] - np.cross(a[..., 1:], b[..., 1:]), -1, 0)], -1)
    rel = np.where(rel[..., :1] < 0, -rel, rel); s = np.linalg.norm(rel[..., 1:], axis=-1); w = rel[..., 1:] / np.maximum(s, 1e-12)[..., None] * np.degrees(2 * np.arctan2(s, rel[..., 0]))[..., None]; acc = np.linalg.norm(np.diff(w, axis=0), axis=-1); j = np.unravel_index(acc.argmax(), acc.shape)
    print(name, 'frames', n, 'bad edges', stretch, 'zmin %.3f' % zmin, 'ring cm', [round(clr[k] * 100, 2) for k in (1, 2, 3)], 'accel %.1f' % acc.max(), R.N[j[1]], 'f%d' % (j[0] + 1), 'cloth in limbs', pen, 'hand gap min %.3f end %.3f' % (min(hands), hands[-1]), 'left ring cm %.2f' % (lr * 100))
    if stretch or zmin < 0 or lr < .006 or min(clr.values()) < .01 or acc.max() > 8: fail.append((name, 'limit'))
d = lambda a, b: round(float(np.linalg.norm(a - b, axis=1).max()), 4)
for k in ('gather', 'palm', 'open'): print('join float f1 =', k, 'f1', d(first['float'], first[k]))
print('join palm last = float f1', d(last['palm'], first['float']), '· loop float', d(first['float'], last['float']), 'beam', d(first['beam'], last['beam']), '· gather last → beam f1 max', d(last['gather'], first['beam']))
print('RESULT', fail or 'PASS')
