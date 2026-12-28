"""Smooth adult male mannequin built from the rig joints: cloth collider and weight source, never exported.
b = Body(elder=True); b.sdf(P); b.closest(P); b.weights(P, region=None); b.object(rig_ob) -> skinned Blender mesh."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'beast')]
import akit
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import rig
from rig import A, nrm

MIR = A(-1, 1, 1)
GROUPS = ('torso', 'head', 'armL', 'armR', 'legL', 'legR')


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def smin(a, b, k):
    e = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - e ** 3 * k / 6


# ---------- primitives: each returns (fn(P)->d, lo, hi) ----------
def capsule(a, b, r0, r1, flat=None):
    """Tapered capsule; flat = (axis, ratio) squashes the section along that axis."""
    a, b = A(*a), A(*b)
    ba = b - a
    L2 = ba @ ba

    def fn(P):
        q = P - a
        u = np.clip(q @ ba / L2, 0, 1)
        d = q - u[..., None] * ba
        r = r0 + (r1 - r0) * u
        if flat is None:
            return np.linalg.norm(d, axis=-1) - r
        n = nrm(flat[0])
        dn = d @ n
        k = flat[1][0] + (flat[1][1] - flat[1][0]) * u
        return (np.linalg.norm(d + (dn * (1 / k - 1))[..., None] * n, axis=-1) - r) * np.minimum(1, k * 1.2)
    m = max(r0, r1) * 1.3
    return fn, np.minimum(a, b) - m, np.maximum(a, b) + m


def ellipsoid(c, r):
    c, r = A(*c), A(*r)

    def fn(P):
        q = P - c
        l = np.linalg.norm(q / r, axis=-1)
        g = np.linalg.norm(q / (r * r), axis=-1)
        return np.where(l > 1e-6, l * (l - 1) / np.maximum(g, 1e-9), -r.min())
    return fn, c - r, c + r


def loft(rings, power=2.3):
    """Vertical loft of superellipse sections. rings = [(z, half_x, half_y, centre_y)]."""
    R = np.array(rings, float)
    from scipy.interpolate import PchipInterpolator
    f = PchipInterpolator(R[:, 0], R[:, 1:], axis=0)

    def fn(P):
        z = P[..., 2]
        zc = np.clip(z, R[0, 0], R[-1, 0])
        S = f(zc)
        a, b, cy = S[..., 0], S[..., 1], S[..., 2]
        x, y = P[..., 0] / a, (P[..., 1] - cy) / b
        l = (np.abs(x) ** power + np.abs(y) ** power) ** (1 / power)
        d = (l - 1) * np.minimum(a, b)
        cap = np.maximum(R[0, 0] - z, z - R[-1, 0])
        k = .035                                       # rounded ends
        u, v = np.maximum(d + k, 0), np.maximum(cap + k, 0)
        return np.minimum(np.maximum(d, cap), 0) + np.sqrt(u * u + v * v) - k * ((d > -k) | (cap > -k))
    m = R[:, 1].max()
    return fn, A(-m, -.2, R[0, 0] - .01), A(m, .2, R[-1, 0] + .01)


class Body:
    def __init__(s, elder=True, J=None, girth=1.0, hands=True, h=.005, tris=24000):
        s.J = J = J or rig.joints()
        s.elder, s.g = elder, girth
        s.P = {k: [] for k in GROUPS}
        s._build(hands)
        s._mesh(h, tris)

    def add(s, group, prim, k=.02):
        s.P[group].append((prim, k))

    def _build(s, hands):
        J, g, e = s.J, s.g, 1.0 if s.elder else 0.0
        hip = J['Hips'][2]
        nz = J['Neck'][2]
        sx, sz = J['UpperArm'][0], J['UpperArm'][2]
        # torso (ribcage wide, waist slim, flat front to back)
        rings = [(hip - .10, .098, .072, .006), (hip - .04, .140, .092, .009), (hip + .02, .138, .092, .007),
                 (hip + .10, .124, .089, .000), (hip + .19, .134, .093, -.003), (hip + .29, .156, .099, -.005),
                 (hip + .36, .161, .098, -.001 + .004 * e), (hip + .41, .150, .084, .008 + .006 * e), (hip + .455, .105, .064, .013 + .006 * e)]
        s.add('torso', loft([(z, a * g, b * g, c) for z, a, b, c in rings]))
        for m in (1, -1):
            M = A(m, 1, 1)
            # trapezius slope to the shoulder point (the elder's slopes a little more)
            s.add('torso', capsule(A(.022, .016, nz + .012 - .006 * e) * M, A(sx - .035, .010, sz + .017 - .012 * e) * M, .034 * g, .030 * g), .045)
            s.add('torso', ellipsoid(A(.060, .033, hip - .042) * M, A(.072, .068, .085) * g), .05)     # seat
            s.add('torso', ellipsoid(A(.066, -.056, hip + .31) * M, A(.082, .033, .062) * g), .06)   # chest
        if e: s.add('torso', ellipsoid(A(0, .040, hip + .34), A(.11, .064, .10) * g), .06)             # upper back
        # neck + head (step 2 replaces the head; this one is only for proportion and hat/hair collision)
        s.add('head', capsule((0, .016, nz - .045), (0, .004, 1.565), .047 * g, .043 * g), .02)
        s.add('head', ellipsoid((0, .012, 1.663), (.084, .101, .109)), .025)
        s.add('head', capsule((0, -.012, 1.610), (0, -.049, 1.532), .068, .030, flat=((1, 0, 0), (1.1, 1.0))), .030)
        s.add('head', ellipsoid((0, -.082, 1.585), (.012, .016, .026)), .014)
        for m in (1, -1):
            s.add('head', ellipsoid((.084 * m, .012, 1.594), (.010, .019, .034)), .006)
        # arms
        for side, m in (('armL', 1), ('armR', -1)):
            M = A(m, 1, 1)
            S, E, W = J['UpperArm'] * M, J['LowerArm'] * M, J['Hand'] * M
            d = nrm(E - S)
            out = nrm(np.cross(d, (0, m, 0)))                 # up-outward side of the arm
            if out[2] < 0: out = -out
            s.add(side, capsule(S + d * .012 - out * .007, S + d * .13 + out * .001, .043 * g, .0315 * g), .025)    # deltoid
            s.add(side, capsule(S + d * .03, S + d * .16, .0375 * g, .0345 * g), .006)
            s.add(side, capsule(S + d * .16, E, .0345 * g, .0295 * g), .006)
            s.add(side, capsule(E, E + d * .08, .0295 * g, .0325 * g, flat=((0, 1, 0), (1.0, .94))), .006)
            s.add(side, capsule(E + d * .08, W, .0325 * g, .0240 * g, flat=((0, 1, 0), (.94, .82))), .006)
            if hands:
                T = J['HandTip'] * M
                nx = nrm(np.cross(d, (0, 1, 0)))              # palm normal (palm faces the body)
                s.add(side, capsule(W, W + d * .055, .024, .040, flat=(nx, (.80, .42))), .012)
                s.add(side, capsule(W + d * .055, W + d * .125, .040, .022, flat=(nx, (.42, .42))), .010)
                s.add(side, capsule(W + d * .015 + A(0, -.018, 0), W + d * .07 + A(0, -.042, 0), .014, .009), .012)
        # legs and feet
        for side, m in (('legL', 1), ('legR', -1)):
            M = A(m, 1, 1)
            H, K, F, T, Tip = (J[k] * M for k in ('UpperLeg', 'LowerLeg', 'Foot', 'Toes', 'ToeTip'))
            s.add(side, capsule(H + A(.002 * m, .004, -.01), H.copy() * .45 + K * .55, .065 * g, .055 * g), .006)
            s.add(side, capsule(H.copy() * .45 + K * .55, K, .055 * g, .043 * g), .006)
            c = K + (F - K) * .28 + A(.003 * m, .010, 0)
            s.add(side, capsule(K, c, .043 * g, .048 * g), .006)
            s.add(side, capsule(c, F + A(0, 0, .03), .048 * g, .028 * g), .006)
            s.add(side, capsule(F + A(0, .012, -.04), T + A(0, 0, .008), .046 * g, .038 * g, flat=((0, 0, 1), (1.0, .72))), .025)
            s.add(side, capsule(F + A(0, 0, .02), F + A(0, -.03, -.03), .032 * g, .038 * g), .03)
            s.add(side, capsule(T + A(0, 0, .002), Tip + A(0, .012, -.008), .036 * g, .022 * g, flat=((0, 0, 1), (.72, .72))), .014)

    # ---------- distance ----------
    def group_sdf(s, P, group, cull=True):
        P = np.asarray(P, float)
        d = np.full(P.shape[:-1], 9.0)
        for (fn, lo, hi), k in s.P[group]:
            if cull:
                z = np.all((P > lo - .08) & (P < hi + .08), axis=-1)
                if z.any(): d[z] = smin(d[z], fn(P[z]), k)
            else:
                d = smin(d, fn(P), k)
        return d

    def sdf(s, P, cull=False):
        """Signed distance (approximate, exact sign) of points N x 3."""
        d = {g: s.group_sdf(P, g, cull) for g in GROUPS}
        r = smin(d['torso'], d['head'], .025)
        arms = smin(r, np.minimum(d['armL'], d['armR']), .020)
        legs = smin(d['torso'], np.minimum(d['legL'], d['legR']), .028)
        r = np.minimum(np.minimum(arms, legs), r)
        return np.maximum(r, -np.asarray(P, float)[..., 2])     # nothing below the floor

    def _mesh(s, h, tris):
        lo, hi = A(-.72, -.24, -.012), A(.72, .20, 1.79)
        n = np.ceil((hi - lo) / h).astype(int) + 1
        ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]
        F = np.empty(n, np.float32)
        for i0 in range(0, n[2], 40):
            P = np.stack(np.meshgrid(ax[0], ax[1], ax[2][i0:i0 + 40], indexing='ij'), -1)
            F[:, :, i0:i0 + 40] = s.sdf(P, cull=True)
        V, Q = akit.nets(F)
        V = akit.smooth(V * h + lo, Q, 6)
        V[:, 2] = np.maximum(V[:, 2], 0)
        me = bpy.data.meshes.new('mq')
        me.from_pydata(V.tolist(), [], Q.tolist())
        o = bpy.data.objects.new('mq', me)
        bpy.context.scene.collection.objects.link(o)
        akit.decim(o, tris)
        s.V, s.F = akit.arr(o)
        bpy.data.objects.remove(o)
        nn = np.cross(s.V[s.F[:, 1]] - s.V[s.F[:, 0]], s.V[s.F[:, 2]] - s.V[s.F[:, 0]])
        if (nn * (s.V[s.F].mean(1) - A(0, 0, 1.0))).sum() < 0: s.F = s.F[:, ::-1].copy()
        s.tree = BVHTree.FromPolygons(s.V.tolist(), s.F.tolist())

    def closest(s, P):
        """-> (surface point, outward normal, signed distance) for points N x 3, from the mesh."""
        P = np.atleast_2d(np.asarray(P, float))
        Q, N, D = np.zeros_like(P), np.zeros_like(P), np.zeros(len(P))
        for i, p in enumerate(P):
            co, no, _, dist = s.tree.find_nearest(Vector(p))
            Q[i], N[i] = co, no
            D[i] = dist if (Vector(p) - co).dot(no) >= 0 else -dist
        return Q, N, D

    # ---------- weights ----------
    def regions(s, P, tau=.012):
        """Soft membership of points to the six body groups (N x 6, rows sum to 1)."""
        d = np.stack([s.group_sdf(P, g, cull=False) for g in GROUPS], 1)
        w = np.exp(-(d - d.min(1, keepdims=True)) / tau)
        return w / w.sum(1, keepdims=True)

    def bone_names(s):
        return [b[0] for b in rig.bones(s.J)]

    def weights(s, P, region=None, names=None, limit=True):
        """N x nbones weights (column order = names, default the rig's bone order).
        region: None = by the nearest body part, or 'torso' | 'head' | 'armL' | 'armR' | 'legL' | 'legR'
        to force a chain (e.g. wide sleeves, which are far from the arm: use 'armL')."""
        P = np.atleast_2d(np.asarray(P, float))
        names = names or s.bone_names()
        ix = {n: i for i, n in enumerate(names)}
        W = np.zeros((len(P), len(names)))
        R = s.regions(P) if region is None else np.eye(6)[GROUPS.index(region)][None].repeat(len(P), 0)
        J = s.J
        x, y, z = P.T

        def put(n, w): W[:, ix[n]] += w

        def chain(mult, t, stops):
            """blend along parameter t: stops = [(bone, None)] + [(bone, (a, b))] ramps in order."""
            rem = mult.copy()
            prev = stops[0][0]
            for bone, (a, b) in stops[1:]:
                k = ss(a, b, t)
                put(prev, rem * (1 - k))
                rem = rem * k
                prev = bone
            put(prev, rem)

        def torso(mult):
            hz = J['Hips'][2]
            legk = ss(hz + .005, hz - .13, z) * ss(.0, .075, np.abs(x)) * .85       # hip crease follows the leg
            for m, sd in ((1, 'L'), (-1, 'R')):
                put(f'UpperLeg_{sd}', mult * legk * ((x * m) > 0))
            rest = mult * (1 - legk)
            clav = ss(.04, .17, np.abs(x)) * ss(J['UpperArm'][2] - .11, J['UpperArm'][2] - .005, z) * .75
            for m, sd in ((1, 'L'), (-1, 'R')):
                put(f'Shoulder_{sd}', rest * clav * ((x * m) > 0))
            cz = [J[k][2] for k in ('Spine', 'Chest', 'UpperChest', 'Neck')]
            chain(rest * (1 - clav), z, [('Hips', None), ('Spine', (cz[0] - .04, cz[0] + .05)), ('Chest', (cz[1] - .05, cz[1] + .05)),
                                         ('UpperChest', (cz[2] - .05, cz[2] + .05)), ('Neck', (cz[3] - .015, cz[3] + .045))])

        def head(mult):
            chain(mult, z + .25 * y, [('UpperChest', None), ('Neck', (1.42, 1.47)), ('Head', (1.515, 1.565))])

        def arm_(mult, sd):
            m = 1 if sd == 'L' else -1
            d = rig.ARM_DIR[sd]
            S = J['UpperArm'] * A(m, 1, 1)
            t = (P - S) @ d
            U, L = rig.UPPER, rig.UPPER + rig.FORE
            root = ss(-.055, .085, t)                       # shoulder: fades into clavicle / chest
            below = ss(S[2] - .02, S[2] - .12, z) * (1 - ss(.0, .09, t))
            put(f'Shoulder_{sd}', mult * (1 - root) * (1 - below))
            put('UpperChest', mult * (1 - root) * below)
            chain(mult * root, t, [(f'UpperArm_{sd}', None), (f'UpperArmTwist_{sd}', (.07, .22)),
                                   (f'LowerArm_{sd}', (U - .045, U + .045)), (f'LowerArmTwist_{sd}', (U + .04, U + .19)),
                                   (f'Hand_{sd}', (L - .018, L + .022))])

        def leg(mult, sd):
            top = ss(J['UpperLeg'][2] - .07, J['UpperLeg'][2] + .07, z)
            put('Hips', mult * top)
            kz, fz = J['LowerLeg'][2], J['Foot'][2]
            foot = 1 - ss(fz - .01, fz + .05, z)
            toe = ss(J['Toes'][1] + .02, J['Toes'][1] - .02, y) * foot
            put(f'Toes_{sd}', mult * toe)
            chain(mult * (1 - top) * (1 - toe), -z, [(f'UpperLeg_{sd}', None), (f'LowerLeg_{sd}', (-kz - .06, -kz + .06)), (f'Foot_{sd}', (-fz - .05, -fz + .01))])

        torso(R[:, 0]); head(R[:, 1]); arm_(R[:, 2], 'L'); arm_(R[:, 3], 'R'); leg(R[:, 4], 'L'); leg(R[:, 5], 'R')
        return limit4(W) if limit else W

    def mesh_weights(s, V=None, F=None):
        """Weights of the mannequin's own vertices (regions smoothed over the surface)."""
        V, F = (s.V, s.F) if V is None else (V, F)
        W = s.weights(V, limit=False)
        return limit4(smooth_weights(W, F, 3))

    def object(s, ob=None, name='mannequin'):
        """Blender mesh of the mannequin; with the rig object: vertex groups + armature modifier."""
        old = bpy.data.objects.get(name)
        if old: bpy.data.objects.remove(old)
        me = bpy.data.meshes.new(name)
        me.from_pydata(s.V.tolist(), [], s.F.tolist())
        me.shade_smooth()
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        if ob:
            skin(o, ob, s.mesh_weights(), s.bone_names())
        return o


def smooth_weights(W, F, it=3):
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    E = np.concatenate([E, E[:, ::-1]])
    from scipy import sparse
    n = len(W)
    M = sparse.csr_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n))
    M = sparse.diags(1 / np.maximum(M.sum(1).A1, 1)) @ M
    for _ in range(it):
        W = .5 * W + .5 * (M @ W)
    return W


def limit4(W, n=4):
    """Keep the n largest weights per vertex and normalise."""
    W = np.where(W < .004, 0, W)
    if W.shape[1] > n:
        cut = -np.sort(-W, 1)[:, n - 1:n]
        W = np.where(W >= np.maximum(cut, 1e-9), W, 0)
        over = (W > 0).sum(1) > n
        for i in np.nonzero(over)[0]:
            W[i, np.argsort(-W[i])[n:]] = 0
    return W / np.maximum(W.sum(1, keepdims=True), 1e-12)


def skin(o, rg, W, names):
    """Vertex groups from W (N x nbones) + armature modifier + parent to the rig."""
    for j, n in enumerate(names):
        idx = np.nonzero(W[:, j] > 0)[0]
        if not len(idx): continue
        g = o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
        for i in idx.tolist():
            g.add([i], float(W[i, j]), 'REPLACE')
    m = o.modifiers.new('rig', 'ARMATURE')
    m.object = rg
    o.parent = rg
