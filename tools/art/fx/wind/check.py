# ตรวจ wind.blend: python check.py [ไฟล์]
import sys, os, math
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import models as M
from fxkit import check, _coplanar
B = {n: f().budget for n, f in M.ALL.items()}
path = sys.argv[1] if len(sys.argv) > 1 else HD + '/wind.blend'
check(path, B)      # บรรทัด bones ของชุดกลางพิมพ์ 0 เสมอ: ตรวจกระดูกจริงด้านล่าง
import bpy, numpy as np
from mathutils import Matrix, Vector
# ---- ซี่พัด: หมุนรอบแกน Y จากหุบ (ทุกซี่ 90°) ถึงกาง 150° ต้องไม่มีหน้าระนาบซ้อน ----
def mesh(o): return np.array([o.matrix_world @ v.co for v in o.data.vertices]), np.array([p.vertices[:] for p in o.data.polygons])
for l in 'hl':
    R = [bpy.data.objects[f'fan.r{k+1}_{l}'] for k in range(9)]; res = []
    for f in (0, .02, .1, .25, .5, .75, 1.):
        VV, FF, n = [], [], 0
        for k, o in enumerate(R):
            V, F = mesh(o); phi = math.radians(15 + 18.75 * k); a = (math.pi / 2 - phi) * (1 - f); c, s = math.cos(a), math.sin(a)
            x, z = V[:, 0].copy(), V[:, 2].copy(); V[:, 0] = x * c - z * s; V[:, 2] = x * s + z * c; VV.append(V); FF.append(F + n); n += len(V)
        res.append(_coplanar(np.concatenate(VV), np.concatenate(FF)))
    yr = [mesh(o)[0][:, 1] for o in R]; gap = min(yr[k + 1].min() - yr[k].max() for k in range(8))
    print('fan', l, 'coplanar at open 0/2/10/25/50/75/100 %:', res, '· min y gap between ribs %.4f m' % gap)
# ---- กระดูกปีก ----
arm = bpy.data.objects.get('seraph_rig')
if arm is None: print('NO RIG'); sys.exit()
ac = bpy.data.actions['seraph.beat']; names = [b.name for b in arm.data.bones]
print('bones', len(names), '· action frames', tuple(ac.frame_range), 'fps', bpy.context.scene.render.fps, 'fake user', ac.use_fake_user)
for l in 'hl':
    o = bpy.data.objects['seraph_' + l]; G = [g.name for g in o.vertex_groups]; mx = 0; bad = 0
    for v in o.data.vertices:
        w = [g.weight for g in v.groups if g.weight > 1e-4]; mx = max(mx, len(w)); bad += abs(sum(w) - 1) > .01
    print('weights', l, 'max per vertex', mx, '· not normalised', bad, '· groups not bones', [g for g in G if g not in names], '· modifier', [m.object.name for m in o.modifiers if m.type == 'ARMATURE'])
def pose(fr):
    bpy.context.scene.frame_set(fr); bpy.context.view_layer.update(); return {b: np.array(arm.pose.bones[b].matrix) for b in names}
a, b = [int(x) for x in ac.frame_range]; P0, P1 = pose(a), pose(b); print('first == last: max diff %.2e' % max(np.abs(P0[n] - P1[n]).max() for n in names))
def deformed(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh(); V = np.array([v.co[:] for v in me.vertices]); e.to_mesh_clear(); return V
for l in 'hl':
    o = bpy.data.objects['seraph_' + l]; o.hide_viewport = False; V0 = np.array([v.co[:] for v in o.data.vertices]); E = np.array([e.vertices[:] for e in o.data.edges]); L0 = np.linalg.norm(V0[E[:, 0]] - V0[E[:, 1]], axis=1); worst = 0
    for fr in range(a, b + 1):
        pose(fr); V = deformed(o); L = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); worst = max(worst, float((np.abs(L - L0))[L0 > 1e-4].max()))
    print('max edge stretch', l, '%.3f m' % worst)
curves = [c for lay in ac.layers for st in lay.strips for bag in st.channelbags for c in bag.fcurves]; print('scale keys', sum('scale' in c.data_path for c in curves))
