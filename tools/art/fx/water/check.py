# ตรวจ water.blend: python check.py  (ชุดกลาง + กระดูก/ท่า)
import sys, os
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import models as M
from common import check
B = {n: f().budget for n, f in M.ALL.items()}
check(HD + '/water.blend', B)

# ---------- กระดูกและท่า ----------
import bpy, numpy as np
ok = True; S = bpy.context.scene
def pose(arm, ac, f):
    arm.animation_data.action = ac
    if ac.slots: arm.animation_data.action_slot = ac.slots[0]
    S.frame_set(f); bpy.context.view_layer.update()
def mats(arm): return np.array([np.array(pb.matrix) for pb in arm.pose.bones])
def verts(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); v = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', v); e.to_mesh_clear(); return v.reshape(-1, 3) + np.array(o.location)
ends = {}
for model, acts in (('shark', ('swim', 'bite')), ('tentacle', ('rise', 'whip'))):
    arm = bpy.data.objects[model + '_rig']; obs = [o for o in bpy.data.objects if o.type == 'MESH' and o.get('model') == model]
    infl = max(sum(g.weight > 0 for g in v.groups) for o in obs for v in o.data.vertices); un = sum(1 for o in obs for v in o.data.vertices if not v.groups)
    print(f'{model}: bones {len(arm.data.bones)} · max influences {infl} · unweighted {un}'); ok &= len(arm.data.bones) <= 24 and infl <= 4 and not un
    rest = {}
    for o in obs:
        o.hide_viewport = False; E = np.array([e.vertices[:] for e in o.data.edges]); V = np.array([v.co[:] for v in o.data.vertices]); rest[o.name] = (E, np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1))
    for a in acts:
        ac = bpy.data.actions[f'{model}.{a}']; n = int(ac.frame_range[1]); worst, zmin, zs = 0, 9, []
        fc = [c for l in ac.layers for s in l.strips for bag in s.channelbags for c in bag.fcurves]
        bad = [c.data_path for c in fc if c.data_path.endswith('scale') or (c.data_path.endswith('location') and '"root"' not in c.data_path)]
        for f in range(1, n + 1):
            pose(arm, ac, f); m = mats(arm)
            if f in (1, n): ends[(ac.name, f == 1)] = m
            for o in obs:
                V = verts(o); E, L = rest[o.name]; long_ = L > .02; worst = max(worst, float((np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)[long_] / L[long_]).max())); zmin = min(zmin, V[:, 2].min()); zs.append(V[:, 2].min()) if o.name.endswith('_h') else None
        extra = f' · min z {zmin:+.2f} (slam frame {int(np.argmin(zs)) + 1})' if a == 'whip' else ''
        print(f'  {ac.name:14} {n} frames ({(n - 1) / 30:.2f} s) · max edge stretch {worst:.2f}{extra} · bad curves {len(bad)} · fake user {ac.use_fake_user}'); ok &= worst <= 3 and not bad and ac.use_fake_user
    arm.animation_data.action = None
for name, a, b in (('swim loop', ('shark.swim', True), ('shark.swim', False)), ('bite start = swim 1', ('shark.bite', True), ('shark.swim', True)), ('bite end = swim 1', ('shark.bite', False), ('shark.swim', True)), ('whip start = rise end', ('tentacle.whip', True), ('tentacle.rise', False)), ('whip end = whip start', ('tentacle.whip', False), ('tentacle.whip', True))):
    d = np.abs(ends[a] - ends[b]).max(); print(f'  {name}: {d:.1e}'); ok &= d < 1e-4
print('RIG', 'GREEN' if ok else 'NOT GREEN')

# ---------- หอยเปิดฝา 0..70 องศา ต้องไม่ชนฝาล่าง/ไข่มุก ----------
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
import math
for l in 'hl':
    def tree(n, deg=0):
        o = bpy.data.objects[n + '_' + l]; R = Matrix.Rotation(math.radians(deg), 3, 'X'); return BVHTree.FromPolygons([o.location + R @ v.co for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons])
    b, p = tree('pearl.bottom'), tree('pearl.pearl')
    hit = {d: (len(tree('pearl.top', d).overlap(b)), len(tree('pearl.top', d).overlap(p))) for d in (0, 2, 5, 10, 20, 35, 50, 60, 70)}
    print('clam', l, '(deg: top∩bottom, top∩pearl)', hit, '· pearl∩bottom', len(p.overlap(b)))
