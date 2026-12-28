"""Checks of the baked actions in char3.blend (run: python animcheck.py [action ...]), and `dress()`, the stand-in for the
game's physics (skirt follows 60 % of the thighs, sleeves hang, cloth lies on the floor) used by the checks and pictures."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import rig, body, anim, fit0test

A = rig.A
CHAINS = ('Sleeve', 'Skirt', 'Cape', 'Hair', 'Beard', 'Hat', 'Eye')
FLARE = dict(walk=7, run=38, back=-3, strafeL=4, strafeR=4, dash=48, fall=14, jump=8, land=12, hit=-7)     # cape trailing, deg


def flare(name, f):
    """-> (angle, ripple phase). One-shots swell and die with the motion; loops ripple with the stride."""
    a = FLARE.get(name, 0.0)
    if name == 'idle' or name in ('win', 'lose'): return 0.0, 0.0
    if name in ('jump', 'land', 'dash', 'hit'):
        x = f / anim.ONCE[name]
        env = math.sin(math.pi * min(1, x * 1.15)) ** .7 if x * 1.15 < 1 else 0.0
        if name == 'jump': env = x                                   # hands over to the fall
        if name == 'jump': a = FLARE['fall']
        if name == 'land': env, a = 1 - min(1, x * 1.4), FLARE['fall']
        return a * env, x * 2 * math.pi
    return a, 2 * math.pi * f / anim.LOOPS[name] * (2 if name in ('walk', 'run') else 1)


class Rig:
    def __init__(s, rg):
        s.ob, s.order = rg, rig.order(rg)
        s.par = {b.name: b.parent.name if b.parent else None for b in rg.data.bones}
        s.head = {b.name: np.array(b.head_local) for b in rg.data.bones}
        s.tail = {b.name: np.array(b.tail_local) for b in rg.data.bones}

    def fk(s, G, hips, upto):
        """World head position of bone `upto` and the global rotation of its parent."""
        chain = [upto]
        while s.par[chain[-1]]: chain.append(s.par[chain[-1]])
        R, p = np.eye(3), s.head[chain[-1]] + hips
        for i in range(len(chain) - 1, 0, -1):
            R = G.get(chain[i], R)
            p = p + R @ (s.head[chain[i - 1]] - s.head[chain[i]])
        return p, R


def drape(r, G, hips, names, floor=.025):
    """A chain bone that would go under the floor lies on it instead, pointing away from the body."""
    for n in names:
        p, R = r.fk(G, hips, n)
        v = r.tail[n] - r.head[n]
        L = np.linalg.norm(v)
        Rn = G.get(n, R)
        d = Rn @ v
        if p[2] + d[2] < floor:
            out = (p + d - hips - r.head['Hips']) * A(1, 1, 0)
            out = rig.nrm(out if np.linalg.norm(out) > .03 else d * A(1, 1, 0))
            dz = max(floor - p[2], -L)
            new = out * math.sqrt(max(L * L - dz * dz, 0)) + A(0, 0, dz)
            G[n] = rig.arc(d, new) @ Rn
        else:
            G[n] = Rn


def follow_beard(rg, G):
    """The beard keeps lying on the chest when the head turns or nods (otherwise it goes into the collar and mantle):
    it takes back 60 % of the head's yaw against the chest and swings forward 1.2 x the nod (+10 when turned), max 40."""
    def full(n):
        b = rg.data.bones[n]
        while b is not None and G.get(b.name) is None: b = b.parent
        return np.eye(3) if b is None else np.asarray(G[b.name])
    rel = full('UpperChest').T @ full('Head')
    yaw = math.atan2(rel[1, 0], rel[0, 0])
    f = -rel[:, 1]                                             # where the face points, seen from the chest
    nod = math.atan2(-f[2], math.hypot(f[0], f[1]))
    fwd = min(math.radians(40), 1.2 * max(0.0, nod) + math.radians(10) * min(1.0, abs(yaw) / math.radians(40)))
    q = full('UpperChest') @ rig.rot((0, 0, 1), .4 * yaw) @ rig.rot((1, 0, 0), max(0.0, nod) - fwd)
    for i in (1, 2, 3): G[f'Beard_{i}'] = q
    return G


def dress(r, G, hips, flare=(0.0, 0.0)):
    """Physics stand-in on top of a body pose; applies it to the armature. -> full G."""
    G = dict(G)
    rg = r.ob
    fit0test.follow_skirt(rg, G, hips=hips)
    for i in range(8):
        back = max(0.0, -math.cos(math.radians(22.5 + 45 * i)) + .4)           # back and side panels stream behind when moving fast
        for j, part in ((2, 1.1), (3, 2.0)):
            a = max(0.0, flare[0] - 18) * part * min(1.0, back)
            G[f'Skirt{i + 1}_{j}'] = rig.rot((1, 0, 0), math.radians(a)) @ G[f'Skirt{i + 1}_{j}']
        drape(r, G, hips, [f'Skirt{i + 1}_{j}' for j in (1, 2, 3)])
    qc = Matrix(G['UpperChest'].tolist()).to_quaternion()
    for c in (1, 2, 3):
        for j in (1, 2, 3, 4):
            w = (.15, .60, .90, 1.0)[j - 1]                      # the cape hangs: further down it follows the chest less
            base = np.array(qc.slerp(Matrix.Identity(3).to_quaternion(), w).to_matrix())
            a = flare[0] * (.12, .60, 1.05, 1.5)[j - 1] + flare[0] * .2 * (j - 1) / 3 * math.sin(flare[1] - 1.2 * j - .6 * c)
            G[f'Cape{c}_{j}'] = rig.rot((1, 0, 0), math.radians(a)) @ base
        drape(r, G, hips, [f'Cape{c}_{j}' for j in (1, 2, 3, 4)])
    fit0test.hang_sleeves(rg, G, hips=hips)
    follow_beard(rg, G)
    return G


# ---------- reading the baked result ----------
def play(rg, act):
    ad = rg.animation_data or rg.animation_data_create()
    ad.action = act
    ad.action_slot = act.slots[0]
    return range(int(act.frame_end) + 1)


def at(rg, f):
    bpy.context.scene.frame_set(f)
    bpy.context.view_layer.update()


def bone_state(rg):
    """{bone: (head, global rotation relative to rest)}"""
    out = {}
    for p in rg.pose.bones:
        out[p.name] = (np.array(p.head), np.array((p.matrix @ p.bone.matrix_local.inverted()).to_3x3()))
    return out


def fcurve_paths(act):
    return [fc.data_path for l in act.layers for st in l.strips for bag in st.channelbags for fc in bag.fcurves]


def mesh_co(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    V = np.zeros(len(e.vertices) * 3); e.vertices.foreach_get('co', V)
    return V.reshape(-1, 3)


def load():
    bpy.ops.wm.open_mainfile(filepath=HERE + '/char3.blend')
    rg = bpy.data.objects['rig']
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name != 'fit0_h': o.hide_viewport = True
    return rg


def main():
    rg = load()
    r = Rig(rg)
    o = bpy.data.objects['fit0_h']
    names = [g.name for g in o.vertex_groups]
    V0 = np.array([v.co for v in o.data.vertices])
    foot = np.zeros(len(V0), bool)
    for v in o.data.vertices:
        if v.groups and names[max(v.groups, key=lambda g: g.weight).group].split('_')[0] in ('Foot', 'Toes'): foot[v.index] = True
    tags = o['tags'].split(',')
    tag = np.zeros(len(V0), int); o.data.attributes['tag'].data.foreach_get('value', tag)
    skirt = np.isin(tag, [i for i, t in enumerate(tags) if t in ('skirt', 'tail')])
    legs = np.isin(tag, [i for i, t in enumerate(tags) if t.startswith('leg')]) & (V0[:, 2] > .46) & (V0[:, 2] < .80)
    o.data.calc_loop_triangles()
    T = [t.vertices[:] for t in o.data.loop_triangles]
    cloth_T = [t for t in T if not any(tags[tag[i]].startswith('leg') for i in t)]
    B = body.Body(elder=True)
    man = B.object(rg)
    mf = [list(p.vertices) for p in man.data.polygons]

    def covered(V):
        """share of thigh / knee vertices seen from the front (no cloth before them)."""
        tree = BVHTree.FromPolygons(V.tolist(), cloth_T)
        pts = V[legs]
        return 100 * np.mean([tree.ray_cast(Vector(p), Vector((0, -1, 0)), 2)[0] is None for p in pts])

    rg.animation_data_clear()
    rig.apply(rg, {})
    seen0 = covered(mesh_co(o))
    print(f'rest: thigh/knee seen from the front {seen0:.1f} % ; feet lowest {1000 * mesh_co(o)[foot, 2].min():.1f} mm')
    for name in (sys.argv[1:] or anim.NAMES):
        act = bpy.data.actions[name]
        chains = sorted({p.split('"')[1] for p in fcurve_paths(act) if p.split('"')[1].startswith(CHAINS)})
        frames = play(rg, act)
        N = len(frames) - 1
        st, low, ang, flex = [], [], 0.0, []
        for f in frames:
            at(rg, f)
            st.append(bone_state(rg))
            low.append(1000 * mesh_co(o)[foot, 2].min())
        P = anim.poses(name)
        fl = {}
        for s in 'LR':
            series = []
            for q in st:
                H, K, F = (q[n + '_' + s][0] for n in ('UpperLeg', 'LowerLeg', 'Foot'))
                axis = rig.nrm(F - H)
                bend = (K - H) - axis * ((K - H) @ axis)
                fwd = q['Foot_' + s][1] @ A(0, -1, 0)
                c = math.degrees(math.acos(np.clip(rig.nrm(K - H) @ rig.nrm(F - K), -1, 1)))
                series.append(c)
                if np.linalg.norm(bend) > .025:
                    d = rig.nrm(bend - axis * (bend @ axis))
                    fwd = rig.nrm(fwd - axis * (fwd @ axis))
                    ang = max(ang, math.degrees(math.acos(np.clip(d @ fwd, -1, 1))))
            fl[s] = np.array(series)
        dflex = max(np.abs(np.diff(fl[s])).max() for s in 'LR')
        minflex = min(fl[s].min() for s in 'LR')
        # sliding of the sole contact points
        slide = 0.0
        g = anim.GAIT.get(name)
        for s in 'LR':
            pts, on = [], []
            for f, q in enumerate(st):
                pitch = P[f]['foot' + s][3]
                pt = anim.BALL if pitch > 0 else anim.HEEL
                pts.append((q['Foot_' + s][0] + q['Foot_' + s][1] @ pt, pitch))
                if g:
                    lead = 'R' if name == 'strafeR' else 'L'
                    ph = (f / N - (0 if s == lead else .5)) % 1.0
                    on.append(ph <= g['duty'] + 1e-6)
                else:
                    on.append(P[f]['foot' + s][2] < .004 and P[f]['foot' + s][5] > .5)
            v = np.array((*g['dir'], 0)) * anim.SPEED[name] / 30 if g else np.zeros(3)
            for f in range(N):
                if on[f] and on[f + 1]:
                    a, b = pts[f][1], pts[f + 1][1]
                    pa = st[f]['Foot_' + s][0] + st[f]['Foot_' + s][1] @ (anim.BALL if a + b > 0 else anim.HEEL)
                    pb = st[f + 1]['Foot_' + s][0] + st[f + 1]['Foot_' + s][1] @ (anim.BALL if a + b > 0 else anim.HEEL)
                    slide = max(slide, 1000 * np.linalg.norm((pb - pa + v)[:2]))
        seam = ''
        if name in anim.LOOPS:
            X = np.array([[q[b][0] for b in q] + [q[b][0] + q[b][1] @ A(0, .1, -.1) for b in q] for q in st])
            gap = 1000 * np.linalg.norm(X[0] - X[N], axis=1).max()
            acc = np.linalg.norm(X[2:] - 2 * X[1:-1] + X[:-2], axis=2).max(1)
            at_seam = 1000 * np.linalg.norm(X[1] - 2 * X[0] + X[N - 1], axis=1).max()
            seam = f'seam gap {gap:.2f} mm, accel at seam {at_seam:.1f} (max inside {1000 * acc.max():.1f}) mm/f2'
        else:
            d0 = max(np.linalg.norm(st[0][b][0] - st[0][b][0]) for b in st[0])
        # cloth with the physics stand-in, every 3rd frame
        solved = anim.solved(name)
        pen, maxd, seen = 0.0, 0.0, 0.0
        rg.animation_data_clear()
        for f in range(0, N + 1, 3):
            G, hips = solved[f]
            dress(r, G, hips, flare(name, f))
            V = mesh_co(o)
            tree = BVHTree.FromPolygons(mesh_co(man).tolist(), mf)
            depth = []
            for q in V[skirt]:
                co, no, _, d = tree.find_nearest(Vector(q))
                depth.append(d if d < .09 and (Vector(q) - co).dot(no) < 0 else 0)
            depth = np.array(depth)
            pen = max(pen, 100 * (depth > .008).mean()); maxd = max(maxd, 1000 * depth.max())
            seen = max(seen, covered(V))
        print(f'{name:8s} {N:3d} f | feet lowest {min(low):6.1f} mm | slide {slide:4.1f} mm/f | knee off-plane {ang:4.1f} deg, '
              f'max flex step {dflex:4.1f} deg/f, min flex {minflex:4.1f} | chains keyed {len(chains)} | leg in skirt {pen:4.1f}% {maxd:3.0f} mm, '
              f'knee seen +{max(0, seen - seen0):4.1f}% | {seam}')


def ends():
    """Do one-shots start / end on the idle pose (or the next action)?"""
    S = {n: anim.solved(n) for n in ('idle', 'fall', 'jump', 'land', 'dash', 'hit', 'win', 'lose')}

    def diff(a, b):
        G, h = a
        H, k = b
        ang = max(math.degrees(math.acos(np.clip((np.trace(G[n].T @ H[n]) - 1) / 2, -1, 1))) for n in G)
        return f'{ang:.1f} deg {1000 * np.linalg.norm(h - k):.0f} mm'
    I, F = S['idle'][0], S['fall'][0]
    print('jump: idle->start', diff(I, S['jump'][0]), '| end->fall', diff(S['jump'][-1], F), '| land: fall->start', diff(F, S['land'][0]), '| end->idle', diff(S['land'][-1], I))
    print('dash/hit: ', ' / '.join(f'{n} {diff(I, S[n][0])}; {diff(S[n][-1], I)}' for n in ('dash', 'hit')), '| win, lose start', diff(I, S['win'][0]), diff(I, S['lose'][0]))


if __name__ == '__main__':
    main()
    ends()
