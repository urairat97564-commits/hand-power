"""Heads: the character's data (char<n>.py, chosen by env CHAR) -> control cage -> smooth surface, face features, designed triangulation, eyes, lids, mouth, ears."""
import importlib
import math
import os
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline, LinearNDInterpolator
from scipy.spatial import cKDTree
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mesh import Piece, grid_faces, normals, MIR
from rig import A, nrm

CF = importlib.import_module('char' + os.environ.get('CHAR', '3'))
POLE, CAGE = CF.POLE, CF.CAGE
NR = len(CAGE[0]) + 1                                   # rows incl. the pole
NM = len(CAGE)


def _surface():
    v = np.linspace(0, NR - 1, 700)
    mer = []
    for col in CAGE:
        P = np.array([POLE] + col, float)
        C = PchipInterpolator(np.arange(NR), P, axis=0)(v)
        for _ in range(1):
            C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
        mer.append(C)
    mer = np.array(mer)
    ext = np.concatenate([mer[[2, 1]] * MIR, mer, mer[[5, 4]] * MIR])       # mirror neighbours for smooth midlines
    m = np.linspace(0, NM - 1, 361)
    G = CubicSpline(np.arange(-2, NM + 2), ext, axis=0, bc_type='natural')(m)
    G[0, :, 0] = G[-1, :, 0] = 0
    return G


G = _surface()                                          # G[m index, v index] -> xyz
GM, GV = G.shape[:2]


def S(m, v):
    """Base surface at meridian m in [0, 6] and row v in [0, NR-1] (arrays)."""
    a = np.clip(np.asarray(m, float) / (NM - 1) * (GM - 1), 0, GM - 1 - 1e-6)
    b = np.clip(np.asarray(v, float) / (NR - 1) * (GV - 1), 0, GV - 1 - 1e-6)
    i, j = a.astype(int), b.astype(int)
    fa, fb = (a - i)[..., None], (b - j)[..., None]
    return (G[i, j] * (1 - fa) * (1 - fb) + G[i + 1, j] * fa * (1 - fb) + G[i, j + 1] * (1 - fa) * fb + G[i + 1, j + 1] * fa * fb)


# ---------- face features (displacement in front projection) ----------
EYE, ER = CF.EYE, CF.ER                                  # eye middle, eyeball (sclera) radius
MOUTH_Z, MOUTH_W = CF.MOUTH_Z, CF.MOUTH_W


def gauss(x, z, cx, cz, sx, sz): return np.exp(-(((x - cx) / sx) ** 2 + ((z - cz) / sz) ** 2))


def features(P): return CF.features(P, gauss)


def shaped(P):
    Q = np.array(P, float)
    Q[..., 1] -= features(Q)
    return Q


# ---------- eye outline ----------
def bez(P, t):
    t = np.asarray(t)[..., None]
    P = [A(*p) for p in P]
    return P[0] * (1 - t) ** 3 + P[1] * 3 * t * (1 - t) ** 2 + P[2] * 3 * t * t * (1 - t) + P[3] * t ** 3


# local (dx outward, dz) of the left eye
EYE_IN, EYE_OUT, UPPER_C, LOWER_C = CF.EYE_IN, CF.EYE_OUT, CF.UPPER_C, CF.LOWER_C


def lid(curve, n=19):
    t = (1 - np.cos(np.linspace(0, math.pi, n))) / 2 * .5 + np.linspace(0, 1, n) * .5
    return bez(curve, t)


def eye_loop(off=0.0, n=19):
    """Closed outline (upper inner->outer, then lower outer->inner), pushed out by `off` metres; local coords."""
    U, L = lid(UPPER_C, n), lid(LOWER_C, n)
    P = np.concatenate([U, L[::-1][1:-1]])
    if off:
        d = np.roll(P, -1, 0) - np.roll(P, 1, 0)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        nn = np.stack([-d[:, 1], d[:, 0]], 1)
        c = P.mean(0)
        nn *= np.sign(((P - c) * nn).sum(1, keepdims=True))
        nn = (np.roll(nn, 1, 0) + 2 * nn + np.roll(nn, -1, 0)) / 4
        nn /= np.linalg.norm(nn, axis=1, keepdims=True)
        P = P + nn * off
    return P


def _inside(p, poly):
    x, y = p[:, 0], p[:, 1]
    res = np.zeros(len(p), bool)
    for (x0, y0), (x1, y1) in zip(poly, np.roll(poly, -1, 0)):
        if y0 == y1: continue
        c = ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
        res ^= c
    return res


# ---------- chart (m, v) <-> metres ----------
def _chart():
    m = np.linspace(0, NM - 1, 361)
    vs = np.linspace(0, NR - 1, 400)
    ring = S(m[:, None], vs[None])
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=2)[:, 70:400].mean(1))]
    mer = S(np.full(len(vs), 1.0), vs)
    b = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mer, axis=0), axis=1))]
    return (m, a), (vs, b)


(CM, CA), (CV, CB) = _chart()
to_ab = lambda m, v: np.stack([np.interp(m, CM, CA), np.interp(v, CV, CB)], -1)
from_ab = lambda ab: (np.interp(ab[..., 0], CA, CM), np.interp(ab[..., 1], CB, CV))


def _inverse():
    m, v = np.meshgrid(np.linspace(0, 3.2, 330), np.linspace(2.0, 10.0, 420), indexing='ij')
    P = shaped(S(m, v))
    ab = to_ab(m, v)
    xz, ab = P[..., [0, 2]].reshape(-1, 2), ab.reshape(-1, 2)
    return LinearNDInterpolator(xz, ab), cKDTree(xz), ab


_INV = None


def xz_to_ab(xz):
    global _INV
    if _INV is None: _INV = _inverse()
    xz = np.asarray(xz, float)
    f, tree, ab = _INV
    r = f(xz)
    out = np.isnan(r).any(1)                           # beyond the silhouette: nearest surface point
    if out.any(): r[out] = ab[tree.query(xz[out])[1]]
    return r


# ---------- head surface triangulation ----------
def _mouth_poly(off, n=9):
    """Right-open half loop around the mouth (x >= 0): from upper midline over the corner to lower midline."""
    t = np.linspace(0, 1, n)
    x = np.sin(t * math.pi / 2) * (MOUTH_W + off * 1.4)
    g = .00025 + off
    zu = MOUTH_Z + g * np.cos(t * math.pi / 2) ** .6 + .0012 * (x / MOUTH_W) ** 2
    zl = MOUTH_Z - g * np.cos(t * math.pi / 2) ** .6 + .0012 * (x / MOUTH_W) ** 2
    return np.concatenate([np.stack([x, zu], 1), np.stack([x, zl], 1)[::-1][1:]])


def tessellate(face_h=.0079, back_h=.0180, lod='h'):
    pts, edges, holes = [], [], []

    def add(P, closed=False, chain=True):
        n0 = len(pts)
        pts.extend(P.tolist())
        if chain:
            k = len(P)
            edges.extend((n0 + i, n0 + (i + 1) % k) for i in range(k if closed else k - 1))
    a_max, b_max = CA[-1], CB[-1]
    keep_out = []                                      # polygons (in chart) that take no grid points
    # eye loops
    ne = 19 if lod == 'h' else 9
    for off in ((0, .0022, .0052, .0095) if lod == 'h' else (0, .0050)):
        L = eye_loop(off, ne) + EYE[[0, 2]]
        ab = xz_to_ab(L)
        add(ab, closed=True)
        if off == 0: holes.append(ab)
    keep_out.append(xz_to_ab(eye_loop(.0135) + EYE[[0, 2]]))
    # mouth loops (half, ends on the midline)
    for off in ((0, .0026, .0062) if lod == 'h' else (0, .0055)):
        L = _mouth_poly(off, 9 if lod == 'h' else 5)
        ab = xz_to_ab(L)
        ab[0, 0] = ab[-1, 0] = 0
        add(ab)
        if off == 0: holes.append(ab)
    mo = xz_to_ab(_mouth_poly(.0100))
    mo[0, 0] = mo[-1, 0] = 0
    keep_out.append(mo)
    # nose: rows of points following the bridge and the tip
    nose = []
    for z, xs in ((1.6010, (0, .0050)), (1.5860, (0, .0048, .0100)), (1.5750, (0, .0050, .0100)), (1.5690, (0, .0040, .0084)),
                  (1.5650, (0, .0046, .0092, .0135)), (1.5610, (0, .0046, .0096))):
        if lod == 'h' or z in (1.6010, 1.5750, 1.5650):
            nose += [(x, z) for x in xs[:None if lod == 'h' else 2]]
    nab = xz_to_ab(np.array(nose, float))
    nab[np.array(nose)[:, 0] == 0, 0] = 0
    add(nab, chain=False)
    keep_nose = xz_to_ab(np.array([(0, 1.604), (.011, 1.59), (.016, 1.564), (.012, 1.556), (0, 1.557)], float))
    keep_nose[[0, -1], 0] = 0
    keep_out.append(keep_nose)
    # midline + outer borders
    b0 = CB[-1]
    bs = [0.0]
    mouth_b = [p[1] for p in pts if p[0] == 0]
    while bs[-1] < b0:
        bs.append(bs[-1] + (.0085 if lod == 'h' else .018))
    bs[-1] = b0
    mid = [b for b in bs if all(abs(b - c) > .0045 for c in mouth_b)]
    add(np.array([(0, b) for b in mid]), chain=False)
    add(np.array([(a_max, b) for b in np.linspace(0, b0, int(b0 / back_h) + 1)]), chain=False)
    add(np.array([(a, b0) for a in np.linspace(0, a_max, 24 if lod == 'h' else 11)[1:-1]]), chain=False)
    add(np.array([(a, 0) for a in np.linspace(0, a_max, 8)[1:-1]]), chain=False)
    # fill: hexagonal grid, finer on the face
    fixed = np.array(pts)
    tree = cKDTree(fixed)
    face_a = np.interp(3.5, CM, CA)
    for region, h in (((0, face_a), face_h), ((face_a, a_max), back_h)):
        b, k = h * .6, 0
        while b < b0 - h * .4:
            a = np.arange(region[0] + (k % 2) * h / 2 + h * .5, region[1], h)
            P = np.stack([a, np.full(len(a), b)], 1)
            ok = tree.query(P)[0] > h * .62
            for poly in keep_out:
                ok &= ~_inside(P, poly)
            pts.extend(P[ok].tolist())
            b += h * .866
            k += 1
    V2 = np.array(pts)
    res = delaunay_2d_cdt([Vector(p) for p in V2], edges, [], 0, 1e-6)
    V2 = np.array([tuple(p) for p in res[0]])
    F = np.array([f for f in res[2] if len(f) == 3])
    C = V2[F].mean(1)
    bad = np.zeros(len(F), bool)
    for poly in holes:
        bad |= _inside(C, poly)
    F = F[~bad]
    m, v = from_ab(V2)
    m[np.abs(V2[:, 0]) < 1e-7] = 0
    m[np.abs(V2[:, 0] - a_max) < 1e-7] = NM - 1
    P = shaped(S(m, v))
    P[(m == 0) | (m == NM - 1), 0] = 0
    return V2, P, F, m, v


def sphere_front(P, c, r):
    """y of the front of the sphere (centre c, radius r) at the x/z of P."""
    d = (P[:, 0] - c[0]) ** 2 + (P[:, 2] - c[2]) ** 2
    return c[1] - np.sqrt(np.maximum(r * r - d, 0))


def eye_centre():
    xz = eye_loop(0) + EYE[[0, 2]]
    m, v = from_ab(xz_to_ab(xz))
    y = shaped(S(m, v))[:, 1]
    return A(EYE[0], np.median(y) + ER + .0015, EYE[2])


if hasattr(CF, 'EYE_PIVOT'):
    C_EYE = A(*CF.EYE_PIVOT)
    _xz = eye_loop(0) + EYE[[0, 2]]
    _d = (_xz[:, 0] - C_EYE[0]) ** 2 + (_xz[:, 1] - C_EYE[2]) ** 2
    ER = float(np.median(np.sqrt((C_EYE[1] - shaped(S(*from_ab(xz_to_ab(_xz))))[:, 1] - .0015) ** 2 + _d)))
else:
    C_EYE = eye_centre()


def lid_fit(P):
    """Make the skin around the left and right eye wrap the eyeball."""
    Q = P.copy()
    for s in (1, -1):
        c = C_EYE * A(s, 1, 1)
        u = (P[:, 0] - EYE[0] * s) * s
        dz = P[:, 2] - EYE[2]
        loop = eye_loop(0)
        d = np.sqrt(((np.stack([u, dz], 1)[:, None] - loop[None]) ** 2).sum(2)).min(1)
        d = np.where(_inside(np.stack([u, dz], 1), loop), 0, d)
        near = (d < .014) & (P[:, 1] < 0)
        front = sphere_front(P, c, ER) - .0022
        w = np.clip(1 - np.clip(d - .002, 0, None) / .011, 0, 1) ** 1.3
        push = np.maximum(P[:, 1] - front, 0)                  # skin behind the eyeball: bring it forward
        pull = np.maximum(front - .0016 - P[:, 1], 0) * .6     # skin far in front (deep rim): draw it in
        Q[near, 1] += ((pull - push) * w)[near]
    return Q


def head_piece(lod='h'):
    V2, P, F, m, v = tessellate() if lod == 'h' else tessellate(.0195, .045, 'l')
    Pn = lid_fit(P)
    # outward orientation
    N = normals(Pn, F)
    if (N * (Pn - A(0, .01, 1.62))).sum(1).mean() < 0:
        F = F[:, ::-1]
    n = len(Pn)
    uv = face_uv(Pn)
    front = (m < 3.05) & (v > 2.0) & (v < 10.2)
    mat = ['face' if front[f].all() else 'skin' for f in F]
    half = Piece(Pn, F, uv, mat, (0, 0, 0, 1), head_weights(Pn), tag='skin')
    return half


def head_weights(P):
    w = np.clip((P[:, 2] + .25 * np.clip(P[:, 1], -.02, .05) - 1.490) / .05, 0, 1)
    w = w * w * (3 - 2 * w)
    low = np.clip((P[:, 2] - 1.41) / .05, 0, 1)
    return {'Head': w, 'Neck': (1 - w) * low, 'UpperChest': (1 - w) * (1 - low)}


FACE_BOX = (-.092, 1.492, .092, 1.732)


def face_uv(P):
    x0, z0, x1, z1 = FACE_BOX
    return np.stack([(P[:, 0] - x0) / (x1 - x0), (P[:, 2] - z0) / (z1 - z0)], 1)


def smooth_normals(V, F, it=2):
    """Shading normals of a mesh, relaxed a little (cleaner cel bands)."""
    N = normals(V, F)
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    E = np.concatenate([E, E[:, ::-1]])
    for _ in range(it):
        R = N.copy()
        np.add.at(R, E[:, 0], N[E[:, 1]] * .5)
        N = R / np.linalg.norm(R, axis=1, keepdims=True)
    N[np.abs(V[:, 0]) < 1e-6, 0] = 0
    return N / np.linalg.norm(N, axis=1, keepdims=True)


# ---------- eyes ----------
def eye_surface(u, dz, c=None, r=None):
    """Point on the left eyeball at local outward u, height dz."""
    c = C_EYE if c is None else c
    r = ER if r is None else r
    P = np.stack([EYE[0] + u, np.zeros_like(u), EYE[2] + dz], -1)
    P[..., 1] = sphere_front(P.reshape(-1, 3), c, r).reshape(u.shape)
    return P


ATLAS = dict(iris=(0, 0, .5, .5), sclera=(.5, 0, 1, .5), lash=(.5, .5, .65, .65), mouth=(.65, .5, .8, .65), teeth=(.8, .5, .95, .65),
             tongue=(.5, .65, .65, .8), brow=(.65, .65, .8, .8), ear=(.8, .65, .95, .8))
IRIS = CF.IRIS                                           # centre offset in the eye, half width, half height


def cell(name, u, v):
    x0, y0, x1, y1 = ATLAS[name]
    return np.stack([x0 + (x1 - x0) * (.04 + .92 * u), y0 + (y1 - y0) * (.04 + .92 * v)], -1)


def sclera_piece(lod='h'):
    nu, nv = (8, 6) if lod == 'h' else (5, 4)
    lo, hi = eye_loop(0).min(0) - (.0028, .0036), eye_loop(0).max(0) + (.0016, .0044)
    u, dz = np.meshgrid(np.linspace(lo[0], hi[0], nu), np.linspace(lo[1], hi[1], nv), indexing='ij')
    P = eye_surface(u, dz).reshape(-1, 3)
    loop = eye_loop(.0006)
    q = np.stack([u.ravel(), dz.ravel()], 1)
    out = ~_inside(q, loop)
    P[out, 1] += .0035                                  # hidden part sits well behind the lids
    F = grid_faces(nu, nv)
    if normals(P, F)[:, 1].mean() > 0: F = F[:, ::-1]
    uv = cell('sclera', (u.ravel() - lo[0]) / (hi[0] - lo[0]), (dz.ravel() - lo[1]) / (hi[1] - lo[1]))
    return Piece(P, F, uv, 'eye', (0, 0, 0, 0), 'Head', tag='eye')


def iris_piece(nr=3, na=26):
    cx, cz, rx, rz = IRIS
    r = np.linspace(0, 1, nr + 1)[1:]
    a = np.linspace(0, 2 * math.pi, na, endpoint=False)
    R, An = np.meshgrid(r, a, indexing='ij')
    u = np.r_[0, (np.cos(An) * R).ravel()]
    w = np.r_[0, (np.sin(An) * R).ravel()]
    dish = .0005 + .0002 * (u * u + w * w)              # slightly concave
    P = eye_surface(cx + u * rx, cz + w * rz)
    P[:, 1] -= dish
    F = [(0, 1 + j, 1 + (j + 1) % na) for j in range(na)]
    F += (grid_faces(nr, na, loop=True) + 1).tolist()
    F = np.array(F)
    if normals(P, F)[:, 1].mean() > 0: F = F[:, ::-1]
    uv = cell('iris', .5 + u * .5, .5 + w * .5)
    return Piece(P, F, uv, 'eye', (0, 0, 0, 0), 'Eye_L', tag='eye')


def rim_front(loop_local):
    """3D points of the lid margin for local outline points (left eye)."""
    xz = loop_local + EYE[[0, 2]]
    m, v = from_ab(xz_to_ab(xz))
    return lid_fit(shaped(S(m, v)))


def strip(rows, uvcell, mat='eye', col=(0, 0, 0, 0), bone='Head'):
    """rows = list of equally long point rows -> ribbon surface facing front."""
    P = np.stack(rows)
    nr, n = P.shape[:2]
    F = grid_faces(nr, n)
    P = P.reshape(-1, 3)
    if normals(P, F)[:, 1].mean() > 0: F = F[:, ::-1]
    U, V = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, nr))
    return Piece(P, F, cell(uvcell, U.ravel(), V.ravel()), mat, col, bone)


def lid_pieces(lod='h'):
    """Inner lid wall, upper lash strip, lower lash line and crease of the left eye."""
    out = []
    ne = 19 if lod == 'h' else 9
    loop = eye_loop(0, ne)
    rim = rim_front(loop)
    back = eye_surface(loop[:, 0] * 1.04, loop[:, 1] * 1.08)
    back[:, 1] += .0004
    n = len(loop)
    P = np.concatenate([rim, back])
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [(i, j, n + j), (i, n + j, n + i)]
    F = np.array(F)
    C = eye_surface(np.array([0.0]), np.array([0.0]))[0] + A(0, -.004, 0)
    nn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    if (nn * (C - P[F].mean(1))).sum() < 0: F = F[:, ::-1]
    out.append(Piece(P, F, cell('mouth', np.full(2 * n, .5), np.full(2 * n, .2)), 'face_flat', (0, 0, 0, 0)))
    out[-1].uv = face_uv(P)
    out[-1].mat = ['face'] * len(F)
    # upper lash: thick, thicker outward with a short flick
    U = lid(UPPER_C, ne)
    t = np.linspace(0, 1, len(U))
    th = np.interp(t, [0, .12, .5, .82, 1], CF.LASH['th'])
    low = U - np.stack([0 * t, np.interp(t, [0, .5, 1], [.0001, .0008, .0006])], 1)
    top = U + np.stack([np.interp(t, [0, .8, 1], [0, .0003, CF.LASH['tail'][0][0]]), th], 1)
    top[-1] = U[-1] + CF.LASH['tail'][1]
    mid = (low + top) / 2
    Pl, Pm, Pt = (rim_front_free(q) for q in (low, mid, top))
    Pl[:, 1] -= .0016
    Pm[:, 1] -= .0022
    Pt[:, 1] -= .0009
    out.append(strip([Pl, Pm, Pt], 'lash'))
    # lower line, outer two thirds
    L = lid(LOWER_C, ne)[ne * 7 // 19:]
    t = np.linspace(0, 1, len(L))
    a = rim_front_free(L + np.stack([0 * t, -np.interp(t, [0, .7, 1], [.0001, .0006, .0003])], 1))
    b = rim_front_free(L + np.stack([0 * t, np.interp(t, [0, .7, 1], [.0002, .0006, .0004])], 1))
    a[:, 1] -= .0008
    b[:, 1] -= .0012
    out.append(strip([a, b], 'lash'))
    # crease of the hooded lid
    if lod == 'l':
        return out
    Cr = lid(UPPER_C, 19)[2:18] + (0, CF.LASH['crease'])
    t = np.linspace(0, 1, len(Cr))
    Cr[:, 1] -= .0018 * t ** 3
    w = .00075 * np.sin(np.clip(t * .92 + .04, 0, 1) * math.pi)
    a = rim_front_free(Cr - np.stack([0 * t, w], 1))
    b = rim_front_free(Cr + np.stack([0 * t, w], 1))
    a[:, 1] -= .0009
    b[:, 1] -= .0009
    out.append(strip([a, b], 'brow'))
    return out


def rim_front_free(local):
    return surf_xz(local + EYE[[0, 2]])


def surf_xz(xz):
    """Skin point (lids wrapped) at front-projection positions."""
    m, v = from_ab(xz_to_ab(xz))
    return lid_fit(shaped(S(m, v)))


# ---------- mouth ----------
def mouth_pieces(lod='h'):
    """Cavity bag, teeth and tongue behind the lips (left half; mirrored by the caller)."""
    n = 9 if lod == 'h' else 5
    rim = _mouth_poly(0, n)
    P0 = surf_xz(rim)
    rows = [P0]
    c = A(0, P0[:, 1].mean() + .012, MOUTH_Z - .002)
    for k, dy, sz in ((1, .004, (1.02, 3.0)), (2, .012, (.95, 7.0)), (3, .022, (.55, 6.0))):
        q = P0.copy()
        q[:, 0] *= sz[0]
        zm = MOUTH_Z + .0012 * (np.minimum(np.abs(rim[:, 0]), MOUTH_W) / MOUTH_W) ** 2
        q[:, 2] = zm + np.clip((rim[:, 1] - zm) / .00025, -1, 1) * .0016 * sz[1] / 3     # upper wall stays above, lower below
        q[:, 1] = P0[:, 1] + dy
        rows.append(q)
    P = np.concatenate(rows + [np.array([[0, P0[0, 1] + .026, MOUTH_Z - .002]])])
    m = len(P0)
    F = []
    for r in range(3):
        for i in range(m - 1):
            a, b = r * m + i, r * m + i + 1
            F += [(a, b, b + m), (a, b + m, a + m)]
    for i in range(m - 1):
        F.append((3 * m + i, 3 * m + i + 1, len(P) - 1))
    F = np.array(F)
    nn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    if (nn * (A(0, c[1], c[2]) - P[F].mean(1))).sum() < 0: F = F[:, ::-1]
    cav = Piece(P, F, cell('mouth', np.full(len(P), .5), np.full(len(P), .5)), 'eye', (0, 0, 0, 0))
    cav.tag = 'mouth'
    out = [cav]
    if lod == 'l':
        return out
    x = np.linspace(0, .0150, 5)
    y = surf_xz(np.stack([x, np.full(5, MOUTH_Z + .001)], 1))[:, 1] + .0016 + .0035 * (x / .015) ** 2
    for z0, z1, c_ in ((MOUTH_Z + .0046, MOUTH_Z - .0011, 'teeth'), (MOUTH_Z - .0022, MOUTH_Z - .0062, 'teeth')):
        out.append(strip([np.stack([x, y, np.full(5, z0)], 1), np.stack([x, y - .0006, np.full(5, z1)], 1)], c_))
        out[-1].tag = 'teeth_up' if z0 > MOUTH_Z else 'teeth_low'
    out.append(strip([np.stack([x * .9, y + .009, np.full(5, MOUTH_Z - .0055)], 1), np.stack([x * .9, y + .002, np.full(5, MOUTH_Z - .0065)], 1)], 'tongue'))
    out[-1].tag = 'teeth_low'
    return out


# ---------- ears ----------
def ear_piece(n=24, size=.9, lod='h'):
    """Left ear (shifted in by CF.EAR dx): outline in (y, z) with a softly pointed lobe, raised rim, hollow bowl."""
    pts = np.array([(-.010, 1.612), (.000, 1.627), (.014, 1.630), (.024, 1.618), (.0225, 1.600), (.014, 1.584), (.006, 1.567), (.000, 1.556),
                    (-.006, 1.565), (-.010, 1.580), (-.011, 1.596)])
    q = np.concatenate([pts, pts[:1]])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    cs = CubicSpline(d, q, bc_type='periodic')
    c = A(.004, 1.596)
    O = c + (cs(np.linspace(0, d[-1], n, endpoint=False)) - c) * size
    # radial rings: (scale, outward x offset)
    rings = [(.55, .000), (.95, .004), (1.0, .0105), (.90, .0135), (.74, .0125), (.62, .0075), (.34, .0055), (0.0, .0065)]
    y0 = (O - c)[:, 0]
    rows = []
    for k, dx in rings:
        p = c + (O - c) * k
        x = .0775 + dx * np.ones(n) + np.clip(p[:, 0] - c[0], 0, None) * .34 * (k ** 2) + (p[:, 1] - 1.6) * .05
        rows.append(np.stack([x, p[:, 0] + .004, p[:, 1]], 1))
    if lod == 'l':
        rows = [rows[i] for i in (0, 2, 3, 5, 7)]
    P = np.concatenate(rows)
    F = grid_faces(len(rows), n, loop=True)
    mid = A(.075, c[0] + .004, c[1])
    nn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    outer = F[n * 4:n * 4 + 2 * n] if lod == 'h' else F[n * 2:n * 4]
    if np.cross(P[outer[:, 1]] - P[outer[:, 0]], P[outer[:, 2]] - P[outer[:, 0]])[:, 0].sum() < 0: F = F[:, ::-1]
    return Piece(P, F, np.tile((.5, .5), (len(P), 1)), 'skin', (0, 0, 0, 1))


def torus(c, R, r, ax, n=16, k=6, mat='gold', col=(0, 0, 0, 1), bone='Head'):
    ax = nrm(ax)
    u = nrm(np.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0)))
    v = np.cross(ax, u)
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    b = np.linspace(0, 2 * math.pi, k, endpoint=False)
    A_, B_ = np.meshgrid(a, b, indexing='ij')
    d = np.cos(A_)[..., None] * u + np.sin(A_)[..., None] * v
    P = (A(*c) + d * (R + r * np.cos(B_))[..., None] + ax * (r * np.sin(B_))[..., None]).reshape(-1, 3)
    F = []
    for i in range(n):
        for j in range(k):
            p, q, s, t = i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k
            F += [(p, q, s), (p, s, t)]
    return Piece(P, F, None, mat, col, bone)


def ear_fold(n=14, size=.9):
    """The inner fold of the left ear, painted as its cel shadow."""
    c = A(.004, 1.596)
    path = c + (np.array([(-.005, 1.606), (.001, 1.619), (.012, 1.621), (.017, 1.611), (.012, 1.598), (.005, 1.589), (.001, 1.582), (-.002, 1.583)]) - c) * size
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    C = CubicSpline(d, path)(np.linspace(0, d[-1], n))
    t = np.linspace(0, 1, n)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    side = np.stack([-T[:, 1], T[:, 0]], 1) * (.0024 * np.sin(np.clip(t * .9 + .05, 0, 1) * math.pi))[:, None]
    rows = []
    for q in (C - side, C + side):
        x = .0775 + .0155 + np.clip(q[:, 0] - c[0], 0, None) * .20 + (q[:, 1] - 1.6) * .05
        rows.append(np.stack([x, q[:, 0] + .004, q[:, 1]], 1))
    P = np.concatenate(rows)
    F = grid_faces(2, n)
    if np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])[:, 0].sum() < 0: F = F[:, ::-1]
    return Piece(P, F, cell('ear', np.full(len(P), .5), np.full(len(P), .5)), 'eye', (0, 0, 0, 0))


def head_pieces(lod='h'):
    """-> (head3 pieces, eyes3 pieces), both sides."""
    half = head_piece(lod)
    full = [half, half.mirrored()]
    N = smooth_normals(np.concatenate([p.V for p in full]), np.concatenate([full[0].F, full[1].F + len(half.V)]))
    full[0].N, full[1].N = N[:len(half.V)], N[len(half.V):]
    lids = lid_pieces(lod)
    for p in lids: p.tag = 'lid'
    mouth = mouth_pieces(lod)
    h = lod == 'h'
    ear = ear_piece(24 if h else 12, CF.EAR['size'], lod=lod)
    fold = ear_fold(14 if h else 7, CF.EAR['size'])
    ear.V[:, 0] += CF.EAR['dx']
    fold.V[:, 0] += CF.EAR['dx']
    ring = torus((.0815, .0052, 1.5505), .0070, .0016, (1, .25, 0), 16 if h else 8, 6 if h else 3)
    for p in (ear, fold, ring): p.tag = 'static'
    ring.uv = np.tile((.03, .97), (len(ring.V), 1))          # gold cell of the skin atlas
    head = full + lids + [p.mirrored() for p in lids] + mouth + [p.mirrored() for p in mouth] + [ear, ear.mirrored(), fold, fold.mirrored()]
    for p in head:
        if p.mat[0] == 'face': p.uv = face_uv(p.V)
        elif p.mat[0] == 'skin': p.uv = skin_uv(p.V)
    for p in head:
        if 'face' in p.mat and 'skin' in p.mat:          # one vertex set, two materials
            p.uv = face_uv(p.V)
    if CF.EAR['ring']: head.append(ring)
    s, i = sclera_piece(lod), iris_piece(3, 26) if h else iris_piece(1, 12)
    i.tag = 'iris'
    return head, [s, s.mirrored(), i, i.mirrored()]


def skin_uv(P):
    """Cylindrical map of the flat skin parts (neck, back of the head, ears)."""
    return np.stack([.5 + np.arctan2(P[:, 0], -(P[:, 1] - .01)) / (2.02 * math.pi), np.clip((P[:, 2] - 1.39) / .40, 0, 1)], 1)
