"""Remove the faces nobody can see: rays from many directions, in every expression and with the hair / beard chains bent."""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import rig, keys
from mesh import Piece

CHAINS = ('Hair1', 'Hair2', 'Hair3', 'Hair4', 'Hair5', 'Hair6', 'Beard')
# (axis, degrees): side = outwards, x + = tips go back, - = forward
POSES = [('x', 0), ('side', 25), ('x', 25), ('x', -25), ('x', -40)]


def _dirs(n=170, low=-45):
    i = np.arange(n) + .5
    z = 1 - 2 * i / n
    a = i * math.pi * (3 - 5 ** .5)
    d = np.stack([np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z], 1)
    d = d[z > math.sin(math.radians(low))]
    return d[np.argsort(d[:, 1] + .3 * np.abs(d[:, 2]))]           # front-ish first: visible faces leave early


DIRS = _dirs()


def chain_matrices(rg, CH, axis, deg):
    """{bone: 4x4 skin matrix} for one test pose of the physics chains."""
    G = {}
    for name in CHAINS:
        left = name in ('Hair1', 'Hair3', 'Hair5', 'Beard')
        for b in CH[name][0]:
            G[b] = (rig.rot((0, 1, 0), math.radians(-deg if left else deg)) if axis == 'side'
                    else rig.rot((1, 0, 0), math.radians(deg)))
    rig.apply(rg, G)
    M = {b: np.array(rg.pose.bones[b].matrix @ rg.data.bones[b].matrix_local.inverted()) for b in G}
    rig.apply(rg, {})
    return M


def _posed(p, V, M):
    out = V.copy()
    h = np.concatenate([V, np.ones((len(V), 1))], 1)
    for b, w in p.W.items():
        if b in M:
            out += w[:, None] * ((h @ M[b].T)[:, :3] - V)
    return out


def visibility(pieces, rg, CH, names):
    """Boolean per face per piece: seen from somewhere in some pose."""
    seen = [np.zeros(len(p.F), bool) for p in pieces]
    two = [np.array([m == 'eye' for m in p.mat]) for p in pieces]          # mouth, lashes: winding not guaranteed
    configs = [(None, pose) for pose in POSES] + [(k, ('x', 0)) for k in names]
    for key, (axis, deg) in configs:
        M = chain_matrices(rg, CH, axis, deg)
        Vs = [_posed(p, p.V + (keys.field(key)(p.V, p.tag) if key else 0), M) for p in pieces]
        off = np.cumsum([0] + [len(v) for v in Vs])
        tree = BVHTree.FromPolygons(np.concatenate(Vs).tolist(), np.concatenate([p.F + off[i] for i, p in enumerate(pieces)]).tolist())
        for i, p in enumerate(pieces):
            T = Vs[i][p.F]
            n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
            area = np.linalg.norm(n, axis=1)
            n /= np.maximum(area, 1e-12)[:, None]
            c = T.mean(1)
            samples = [c] + [T[:, k] * .8 + c * .2 for k in range(3)]
            dots = n @ DIRS.T
            for f in np.nonzero(~seen[i] & (area > 1e-10))[0]:
                sides = (1, -1) if two[i][f] else (1,)
                for side in sides:
                    for d in np.nonzero(dots[f] * side > .03)[0]:
                        dv = Vector(DIRS[d])
                        o = n[f] * (2e-4 * side)
                        if any(tree.ray_cast(Vector(s[f] + o), dv)[0] is None for s in samples):
                            seen[i][f] = True
                            break
                    if seen[i][f]: break
    return seen


def apply(p, keep):
    """The piece without the faces where keep is False (vertices compacted)."""
    F = p.F[keep]
    used = np.unique(F)
    new = np.zeros(len(p.V), int)
    new[used] = np.arange(len(used))
    q = Piece(p.V[used], new[F], p.uv[used], [m for m, k in zip(p.mat, keep) if k], p.col[used],
              {b: w[used] for b, w in p.W.items()}, None if p.N is None else p.N[used], p.tag)
    for a in ('col_id', 'clasp'):
        if hasattr(p, a): setattr(q, a, getattr(p, a))
    return q


def cull_set(S, rg, CH, names):
    """S = dict(head3, eyes3, brows3, beard3, hair3, hair3_hat) of piece lists; culls head3, beard3 and both hairs in place."""
    base = S['head3'] + S['eyes3'] + S['brows3'] + S['beard3']
    a = visibility(base + S['hair3'], rg, CH, names)
    b = visibility(base + S['hair3_hat'], rg, CH, names)
    n = len(base)
    nh = len(S['head3'])
    i0 = len(S['head3']) + len(S['eyes3']) + len(S['brows3'])
    head = []
    for i, p in enumerate(S['head3']):
        keep = a[i] | b[i]
        skin = np.array([m == 'skin' for m in p.mat])
        keep &= ~(skin & (p.V[p.F][:, :, 2].max(1) < 1.44))                  # under the collar
        head.append(apply(p, keep))
    beard = [p if getattr(p, 'col_id', 0) == 22 else apply(p, a[i0 + i] | b[i0 + i]) for i, p in enumerate(S['beard3'])]     # tufts hug the skin: keep
    for name, seen in (('hair3', a), ('hair3_hat', b)):
        S[name] = [p if getattr(p, 'clasp', False) else apply(p, seen[n + i]) for i, p in enumerate(S[name])]
    S['head3'] = [p for p in head if len(p.F)]
    S['beard3'] = [p for p in beard if len(p.F)]
    for k in ('hair3', 'hair3_hat'):
        S[k] = [p for p in S[k] if len(p.F)]
