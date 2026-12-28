"""Tests and pictures for fit0.blend:  python fit0test.py [views] [close] [poses] [low] [check]"""
import math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy, bmesh
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
import rig, body, toon, fit0, hat1

OUT = os.environ.get('O', '.') + '/chars/fit0'
POSES = rig.TEST_POSES + ['walk', 'kneeup', 'overhead+hang', 'forward+hang', 'walk+skirt', 'kneeup+skirt']
ROLL_MAX, SWING_MAX, SKIRT_FOLLOW = 90, 115, .6


def hang_sleeves(rg, G, roll_max=ROLL_MAX, swing_max=SWING_MAX, hips=(0, 0, 0)):
    """What the game's sleeve physics should do: the bell slides round the forearm to its under side, then swings towards
    gravity. G = global rotations of the pose; returns {side: (roll, swing)} in degrees and applies the Sleeve bones."""
    out = {}
    down = np.array((0, 0, -1.0))
    for s, m in (('L', 1), ('R', -1)):
        R0 = G['LowerArm_' + s]
        f = rig.nrm(R0 @ rig.ARM_DIR[s])
        low = rg.data.bones['Sleeve2_' + s].tail_local - rg.data.bones['Sleeve1_' + s].head_local
        r = R0 @ rig.nrm(np.array(low))
        rp, dp = r - f * (r @ f), down - f * (down @ f)
        roll = math.atan2(f @ np.cross(rp, dp), rp @ dp) * min(1, np.linalg.norm(dp) * 1.6)
        roll = max(-math.radians(roll_max), min(math.radians(roll_max), roll))
        R1 = rig.rot(f, roll)
        r = R1 @ r
        ang = math.acos(max(-1, min(1, float(r @ down))))
        swing = min(ang, math.radians(swing_max))
        R2 = rig.rot(np.cross(r, down), swing) if np.linalg.norm(np.cross(r, down)) > 1e-6 else np.eye(3)
        axis = np.cross(r, down)
        R2a = rig.rot(axis, swing * .7) if np.linalg.norm(axis) > 1e-6 else np.eye(3)
        G['Sleeve1_' + s] = R2a @ R1 @ R0                        # the upper bone lags: a curved drape, not a hinge
        G['Sleeve2_' + s] = R2 @ R1 @ R0
        out[s] = (round(math.degrees(roll)), round(math.degrees(swing)))
    rig.apply(rg, G, hips)
    return out


def follow_skirt(rg, G, k=SKIRT_FOLLOW, hips=(0, 0, 0)):
    """Stand-in for the game's skirt physics. Segment 1 follows the thigh it faces (else hangs, half with the belt);
    segments 2-3 hang towards vertical (keeping only a part of segment 1's swing); no segment curls inward."""
    Q = lambda M: Matrix(M.tolist()).to_quaternion()
    H = G.get('Hips', np.eye(3))
    fwd = H @ np.array((0, -1.0, 0))
    yaw = math.atan2(fwd[0], -fwd[1])
    Yw = np.array(Matrix.Rotation(yaw, 3, 'Z'))
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        side = 'L' if math.sin(a) > 0 else 'R'
        T = G['UpperLeg_' + side]
        flex = (H.T @ T @ np.array((0, 0, -1.0)))[1]                 # < 0: thigh swung to the front
        face = max(0.0, math.cos(a) if flex < 0 else -math.cos(a))
        w = min(1.0, face * 1.25)
        out = Yw @ np.array((math.sin(a), -math.cos(a), 0))
        belt = np.array(Q(Yw).slerp(Q(H), .4).to_matrix())
        R1 = np.array(Q(belt).slerp(Q(T), (k + .15) * w).to_matrix())
        trail = flex > 0 and w > 0                                   # a leg swung back pushes the whole back panel out
        for j, part in ((1, 1.0), (2, .85 if trail else .45), (3, .65 if trail else .22)):
            R = R1 if j == 1 else np.array(Q(Yw).slerp(Q(R1), part).to_matrix())
            b = rg.data.bones[f'Skirt{i + 1}_{j}']
            d = R @ np.array(b.tail_local - b.head_local)
            if d @ out < 0:                                         # would curl under: hang straight instead
                v = d - out * (d @ out)
                R = rig.arc(d, v) @ R
            G[f'Skirt{i + 1}_{j}'] = R
    rig.apply(rg, G, hips)


def set_pose(rg, name):
    base, _, extra = name.partition('+')
    G = rig.pose(base, rg)
    if extra == 'hang': hang_sleeves(rg, G)
    if extra == 'skirt': follow_skirt(rg, G)
    return G


def load():
    bpy.ops.wm.open_mainfile(filepath=HERE + '/fit0.blend')
    toon.setup(samples=int(os.environ.get('SPP', 6)))
    for mat in list(bpy.data.materials):                       # the colour-preview bookkeeping lives in Python
        if mat.name.endswith('_cloth'):
            p = mat.name[:-6]
            fit0.materials(p, [bpy.data.images[f'{p}_{k}'] for k in ('color', 'ilm', 'normal', 'id')])
    toon.material('gem', 'gem')
    B = body.Body(elder=True)
    rg = bpy.data.objects['rig']
    m = B.object(rg)
    skin = toon.material('mannequin', 'skin', color=(.55, .36, .27))
    m.data.materials.append(skin)
    return B, rg, m


def dressed_mannequin(m):
    """Pictures: only what the game would show of the body (head, neck, hands as a stand-in)."""
    d = m.copy(); d.data = m.data.copy(); d.name = 'bare'
    bpy.context.scene.collection.objects.link(d)
    J = rig.joints()
    bm = bmesh.new(); bm.from_mesh(d.data)

    def keep(p):
        if p.z > 1.45 and abs(p.x) < .14: return True
        for s, sd in ((1, 'L'), (-1, 'R')):
            if (np.array(p) - J['Hand'] * np.array((s, 1, 1))) @ rig.ARM_DIR[sd] > -.012 and p.x * s > .4: return True
        return False
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v.co)], context='VERTS')
    bm.to_mesh(d.data); bm.free()
    return d


def scene(lod):
    for o in bpy.context.scene.collection.objects:
        if o.type == 'MESH':
            base = o.name.replace('.line', '')
            o.hide_render = base == 'mannequin' or base.endswith('_' + ('l' if lod == 'h' else 'h'))


def mesh_of(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    V = np.zeros(len(e.vertices) * 3); e.vertices.foreach_get('co', V)
    return V.reshape(-1, 3)


def check(B, rg, m):
    """Per pose: mannequin penetration, edge stretch > 1.8 and flipped triangles round shoulder / elbow / wrist, max stretch."""
    J = rig.joints()
    bm_f = [list(p.vertices) for p in m.data.polygons]
    res = {}
    for name in ('fit0_h', 'fit0_l'):
        o = bpy.data.objects[name]
        me = o.data
        tags = o['tags'].split(',')
        tag = np.zeros(len(me.vertices), int); me.attributes['tag'].data.foreach_get('value', tag)
        me.calc_loop_triangles()
        T = np.array([t.vertices[:] for t in me.loop_triangles])
        rig.pose('apose', rg)
        V0 = mesh_of(o)
        E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
        L0 = np.linalg.norm(V0[E[:, 0]] - V0[E[:, 1]], axis=1)
        E, L0 = E[L0 > .006], L0[L0 > .006]
        names = [g.name for g in o.vertex_groups]
        W = np.zeros((len(V0), len(names)))
        for v in me.vertices:
            for g in v.groups: W[v.index, g.group] = g.weight
        n0 = np.cross(V0[T[:, 1]] - V0[T[:, 0]], V0[T[:, 2]] - V0[T[:, 0]])
        area = np.linalg.norm(n0, axis=1)
        for p in ['apose'] + POSES:
            G = set_pose(rg, p)
            V = mesh_of(o)
            tree = BVHTree.FromPolygons(mesh_of(m).tolist(), bm_f)
            depth = np.zeros(len(V))
            for i, q in enumerate(V):
                co, no, _, d = tree.find_nearest(Vector(q))
                if d < .08 and (Vector(q) - co).dot(no) < 0: depth[i] = d
            ratio = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1) / L0
            Gm = np.stack([G.get(n, np.eye(3)) for n in names])
            R = np.einsum('vb,bij->vij', W, Gm)
            ne = np.einsum('fij,fj->fi', R[T].mean(1), n0)
            n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
            flip = ((n * ne).sum(1) < 0) & (area > 4e-5)
            joints = {}
            posed = rig.posed(rg)
            for jn, bone in (('shoulder', 'UpperArm'), ('elbow', 'LowerArm'), ('wrist', 'Hand')):
                near0 = np.zeros(len(V0), bool)
                for s in (1, -1): near0 |= np.linalg.norm(V0 - J[bone] * np.array((s, 1, 1)), axis=1) < (.11 if jn != 'wrist' else .07)
                ee = near0[E].any(1); tt = near0[T].any(1)
                joints[jn] = (100 * (ratio[ee] > 1.8).mean(), 100 * flip[tt].mean())
            vis = np.array([tags[t] not in ('leg_L', 'leg_R') for t in tag])
            res[name, p] = dict(pen=100 * (depth[vis] > .006).mean(), maxpen=1000 * depth[vis].max(),
                                legpen=100 * (depth[np.array([tags[t] in ('skirt', 'tail') for t in tag])] > .006).mean(),
                                j=joints, worst=np.percentile(ratio, 99.5))
    rig.pose('apose', rg)
    for p in ('overhead', 'forward', 'crossed', 'bend', 'twist', 'behind', 'tpose'):
        print('hang', p, hang_sleeves(rg, rig.pose(p, rg)))
    rig.pose('apose', rg)
    print('lod    pose      pen%  maxmm skirt%  | stretch>1.8 % / flipped % : shoulder      elbow        wrist    | p99.5 stretch')
    for (name, p), r in res.items():
        print(f"{name:7s}{p:14s}{r['pen']:5.2f} {r['maxpen']:5.0f} {r['legpen']:5.2f}   | " +
              '   '.join(f"{a:4.1f}/{b:4.1f}" for a, b in r['j'].values()) + f"   | {r['worst']:.2f}")


def figure(lod, azs, size=2.2, z=1.05, h=900, w=640, el=0):
    scene(lod)
    return [toon.shot(a, el, (0, 0, z), size, w, h) for a in azs]


def main():
    what = sys.argv[1:] or ['views', 'close', 'poses', 'low', 'check']
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    B, rg, m = load()
    if 'check' in what:
        check(B, rg, m)
        print('check', round(time.time() - t0), 's')
    if set(what) == {'check'}: return
    bare = dressed_mannequin(m)
    beard = fit0.beard_proxy()
    for o in [bpy.data.objects[n] for n in ('fit0_h', 'fit0_l', 'hat1_h', 'hat1_l')] + [bare, beard]:
        toon.outline(o)
    if 'views' in what:
        toon.sheet(figure('h', (0, 35, 90, 180)), 4, OUT + '/pass2.png', ['front', '3/4', 'left side', 'back'])
    if 'low' in what:
        toon.sheet(figure('l', (0, 35, 90, 180), h=640, w=460), 4, OUT + '/pass2_low.png', ['low front', '3/4', 'side', 'back'])
    if 'close' in what:
        scene('h')
        S = lambda az, el, t, sz: toon.shot(az, el, t, sz, 640, 640)
        ims = [S(20, 6, (0, 0, 1.33), .80), S(0, 6, (0, 0, .98), .60), S(38, 6, (0, -.05, .30), .72), S(25, 12, (0, 0, 1.82), .66)]
        ims += [S(8, 0, (.27, 0, .42), .50), S(180, 0, (0, 0, .85), 1.35)]
        # sleeve inside (arm forward, seen into the opening) and cape lining (cape alone would be hidden by the coat)
        rig.pose('forward', rg)
        hand = np.array(rg.pose.bones['Hand_L'].head)
        ims.append(S(20, -8, tuple(hand + (0, .03, -.05)), .55))
        rig.pose('apose', rg)
        o = bpy.data.objects['fit0_h']
        tags = o['tags'].split(',')
        tag = np.zeros(len(o.data.vertices), int); o.data.attributes['tag'].data.foreach_get('value', tag)
        cape = o.copy(); cape.data = o.data.copy(); bpy.context.scene.collection.objects.link(cape); cape.name = 'capeonly'
        bm = bmesh.new(); bm.from_mesh(cape.data); bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(tag != tags.index('cape'))[0]], context='VERTS')
        bm.to_mesh(cape.data); bm.free()
        toon.outline(cape)
        for x in bpy.context.scene.collection.objects:
            if x.type == 'MESH': x.hide_render = not x.name.startswith('capeonly')
        ims.append(S(0, 0, (0, 0, .75), 1.35))
        toon.sheet(ims, 4, OUT + '/pass2_close.png', ['chest', 'waist', 'boots', 'hat', 'hem embroidery', 'cape back', 'sleeve inside', 'cape inside'])
        for x in (cape, bpy.data.objects['capeonly.line']): bpy.data.objects.remove(x)
    if 'poses' in what:
        scene('h')
        ims, lab = [], []
        for az, el in ((0, 4), (60, 10)):
            for p in POSES:
                rig.pose(p, rg)
                if p in ('walk', 'kneeup'): ims.append(toon.shot(az, el, (0, -.05, .80), 1.75, 380, 500))
                else: ims.append(toon.shot(az, el, (0, -.03, 1.33), 1.55, 380, 500))
                lab.append(p + (' 60' if az else ''))
        rig.pose('apose', rg)
        toon.sheet(ims, 9, OUT + '/pass2_poses.png', lab)
    print('done', round(time.time() - t0), 's')


if __name__ == '__main__':
    main()
