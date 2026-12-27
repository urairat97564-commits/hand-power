# ด่านตัวเลขของท่า: python check.py [ท่า ...] · ขอบยืด พื้น ค้อนชนของประดับ มือซ้ายหลุดด้าม ความเร่งหมุน รอยต่อ ผ้าทะลุขา
import os, sys, math, numpy as np, bpy
from collections import Counter
from scipy.spatial import cKDTree
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import body as B, rig as RG
from hammer import GRIP_R, GRIP_L
NAMES = ['idle', 'windup', 'slam', 'rest', 'spin', 'raise']
bpy.ops.wm.open_mainfile(filepath=HD + '/thundergod.blend'); ob = bpy.data.objects['rig']; sc = bpy.context.scene
obs = {n: bpy.data.objects[n] for n in ('thundergod_h', 'thundergod_l', 'hammer', 'hammer_l')}
for o in obs.values(): o.hide_viewport = False
def verts(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.data; V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); M = np.array(e.matrix_world); return V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
def info(o):
    me = o.data; E = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); R = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', R); R = R.reshape(-1, 3)
    g = [x.name for x in o.vertex_groups]; dom = np.array([g[max(v.groups, key=lambda q: q.weight).group] if len(v.groups) else '' for v in me.vertices]); return E, R, dom
I = {n: info(obs[n]) for n in ('thundergod_h', 'thundergod_l')}
_, Rh, dom = I['thundergod_h']
# ของที่ค้อนห้ามชน: มงกุฎ (หัวเหนือคิ้ว) วงรัศมี เกราะไหล่ ผม
crown = (dom == 'head') & (Rh[:, 2] > 2.46); halo = dom == 'halo'; paul = np.char.startswith(dom, 'pauldron'); hair = np.char.startswith(dom, 'hair'); face = ((dom == 'head') | (dom == 'jaw') | np.char.startswith(dom, 'beard')) & ~crown
legs = np.char.startswith(dom, 'thigh') | np.char.startswith(dom, 'shin')
def play(name):
    ac = bpy.data.actions[name]; ob.animation_data.action = ac; ob.animation_data.action_slot = ac.slots[0]; return int(ac.frame_range[0]), int(ac.frame_range[1])
def pose_now(): return {pb.name: np.array(pb.matrix_basis) for pb in ob.pose.bones}
ends = {}
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def faces_of(mask):
    return [list(p.vertices) for p in obs['thundergod_h'].data.polygons if mask[list(p.vertices)].all()]
LF = faces_of(legs); cloth = np.nonzero(np.char.startswith(dom, 'front') | np.char.startswith(dom, 'back') | np.char.startswith(dom, 'side'))[0][::3]
def inside(V, skip=()):      # จุดผ้าที่จมเข้าขาลึกกว่า 3 ซม.
    T = BVHTree.FromPolygons(V.tolist(), LF); n = 0
    for i in cloth:
        h = T.find_nearest(Vector(V[i]), .12) if i not in skip else (None,)
        if h[0] is not None and (Vector(V[i]) - h[0]).dot(h[1]) < 0 and h[3] > .03: n += 1; hit_.add(i)
    return n
hit_ = set(); print('cloth inside legs at rest pose:', inside(I['thundergod_h'][1])); REST = set(hit_)      # เกราะผ้าซ้อนขาตั้งแต่ท่าพัก: นับเฉพาะจุดที่จมเพิ่ม
# ข้อยกเว้นเดียว: ผลึกหน้าตีจมดินได้ (slam เฟรม 9–31 และต้น rest ≤ เฟรม 12) กรอบทองต้องวางบนพื้น
play('slam'); sc.frame_set(9); bpy.context.view_layer.update(); CZ = (ob.matrix_world @ ob.pose.bones['weapon'].matrix @ Vector((0, .92, 0))).z
CRY = {n: verts(obs[n])[:, 2] < CZ - .366 for n in ('hammer', 'hammer_l')}
fz = {}
for f in range(9, 32): sc.frame_set(f); bpy.context.view_layer.update(); fz[f] = float(verts(obs['hammer'])[~CRY['hammer'], 2].min())
sc.frame_set(9); bpy.context.view_layer.update()
print('== impact: head centre z %.3f · frame z at f9 %+.4f · frame z f9-31 %+.4f..%+.4f · crystal lowest %.3f' % (CZ, fz[9], min(fz.values()), max(fz.values()), verts(obs['hammer'])[:, 2].min()))
for name in (sys.argv[1:] or NAMES):
    f0, f1 = play(name); rot_ = {}; bad = Counter(); zmin = (9, 0, ''); near = {}; gap = []; thru = (0, 0); grow = 0; where = Counter()
    for f in range(f0, f1 + 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        for pb in ob.pose.bones: rot_.setdefault(pb.name, []).append(pb.matrix_basis.to_quaternion())
        V = {n: verts(o) for n, o in obs.items()}
        for n in obs:
            zs = V[n][:, 2]
            if n in CRY and ((name == 'slam' and f >= 9) or (name == 'rest' and f <= 12)): zs = np.where(CRY[n], 9, zs)
            z = zs.min()
            if z < zmin[0]: zmin = (z, f, n + (' ' + I[n][2][zs.argmin()] if n in I else ''))
        for n in ('thundergod_h', 'thundergod_l'):
            E, R, d_ = I[n]; a = np.linalg.norm(R[E[:, 0]] - R[E[:, 1]], axis=1); b = np.linalg.norm(V[n][E[:, 0]] - V[n][E[:, 1]], axis=1); m = (b > 4 * a) & (b > .04)
            if m.any(): bad[n] = max(bad[n], int(m.sum())); where.update(Counter(d_[E[m, 0]].tolist()))
        if (f - f0) % 2 == 0:      # หัวค้อนเทียบของประดับ
            c_ = inside(V['thundergod_h'], REST); thru = max(thru, (c_, f))
            H = V['hammer']; w = ob.matrix_world @ ob.pose.bones['weapon'].matrix; rest = ob.data.bones['weapon'].matrix_local; Mi = np.array((w @ rest.inverted()).inverted()); loc = H @ Mi[:3, :3].T + Mi[:3, 3]; head = H[(loc - B.GRIP) @ B.FIST_AXIS > GRIP_R - .36]; T = cKDTree(head)
            for k, m in (('crown', crown), ('halo', halo), ('pauldron', paul), ('hair', hair), ('face', face)):
                d = T.query(V['thundergod_h'][m])[0].min()
                if d < near.get(k, (9, 0))[0]: near[k] = (d, f)
        G = ob.pose.bones
        if name != 'spin' and name != 'raise':      # สองมือ: จุดจับซ้ายต้องอยู่บนด้าม
            def at(bone, p): M = G[bone].matrix @ ob.data.bones[bone].matrix_local.inverted(); return np.array(M)[:3, :3] @ p + np.array(M)[:3, 3]
            pr = at('wrist.R', B.GRIP); d = at('wrist.R', B.GRIP + B.FIST_AXIS) - pr; pl = at('wrist.L', (B.GRIP - B.WRI) * (-1, 1, 1) + B.WRI * (-1, 1, 1)); u = (pl - pr) @ d; gap.append((np.linalg.norm(pl - pr - d * u), -u, f))
        if f in (f0, f1): ends[(name, 'a' if f == f0 else 'b')] = pose_now()
    acc = {}
    for bn, q in rot_.items():
        w = []
        for a, b in zip(q[:-1], q[1:]):
            d = a.conjugated() @ b
            if d.w < 0: d.negate()
            ax, an = d.to_axis_angle(); w.append(np.array(ax) * math.degrees(an))
        if name == 'idle': w.append(w[0])
        if len(w) > 1: k = np.linalg.norm(np.diff(np.array(w), axis=0), axis=1); acc[bn] = (float(k.max()), int(k.argmax()) + 2)
    arm = lambda b: b.split('.')[0] in ('shoulder', 'elbow', 'twist', 'wrist', 'weapon', 'clavicle') or b == 'weapon'
    hit = {'slam': ('.R', '.L', 'weapon'), 'spin': ('.R', 'weapon')}.get(name, ())
    arm = lambda b: b.split('.')[0] in ('shoulder', 'elbow', 'twist', 'wrist', 'weapon', 'clavicle') and b.endswith(hit) if hit else False
    over = {b: v for b, v in acc.items() if v[0] > (14 if arm(b) else 8)}
    print('   new cloth verts >3 cm inside legs (vs rest): max %d of %d (f%d)' % (thru[0], len(cloth), thru[1]))
    print(f'== {name} frames {f1 - f0 + 1} · zmin {zmin[0]:.4f} (f{zmin[1]} {zmin[2]}) · stretched', dict(bad), where.most_common(4))
    print('   hammer head gap (cm, frame):', {k: (round(v[0] * 100, 1), v[1]) for k, v in near.items()})
    if gap: g = np.array(gap); print('   left hand off axis max %.3f cm · along-shaft %.3f..%.3f m' % (g[:, 0].max() * 100, g[:, 1].min(), g[:, 1].max()), 'frames>1cm', [int(x) for x in g[g[:, 0] > .01, 2]])
    top = sorted(acc.items(), key=lambda kv: -kv[1][0] / (14 if arm(kv[0]) else 8))[:3]
    print('   accel top', [(b, round(v[0], 1), v[1]) for b, v in top], 'OVER', len(over), sorted(over)[:10])
def same(a, b): return max(np.abs(ends[a][k] - ends[b][k]).max() for k in ends[a])
J = [(('idle', 'a'), ('windup', 'a')), (('windup', 'b'), ('slam', 'a')), (('slam', 'b'), ('rest', 'a')), (('rest', 'b'), ('idle', 'a')), (('spin', 'a'), ('idle', 'a')), (('spin', 'b'), ('idle', 'a')), (('raise', 'a'), ('idle', 'a'))]
for a, b in J:
    if a in ends and b in ends: print('join', a, b, '%.5f' % same(a, b))
print('location fcurve bones:', sorted({c.data_path.split('"')[1] for n in NAMES for l in bpy.data.actions[n].layers for s in l.strips for bag in s.channelbags for c in bag.fcurves if c.data_path.endswith(('location', 'scale'))}))
