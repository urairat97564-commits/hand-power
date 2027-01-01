"""Shared lock / clump tools for hair, beards and brows; the styles themselves are in char<n>.py. A clump = a lens-shaped S-curved lock that splits into 2-3 tapered tips
(clump()); the brows keep the simpler lock(). Every clump has its own column of the hair atlas (CLUMPS -> paint.hair_maps)."""
import math
import sys
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mesh import Piece, grid_faces, normals, MIR
from rig import A, nrm
import head

C_ = head.CF
H = A(*C_.HEAD_C)                                       # head centre for directions


def _tree():
    m = np.linspace(0, 6, 80)
    v = np.linspace(0, 12, 140)
    P = head.S(m[:, None], v[None])
    V = np.concatenate([P.reshape(-1, 3), (P * MIR).reshape(-1, 3)])
    n = P.shape[0] * P.shape[1]
    F = grid_faces(len(m), len(v))
    return BVHTree.FromPolygons(V.tolist(), np.concatenate([F, F + n]).tolist())


TREE = _tree()


def sc(az, el, off=0.0):
    """Point `off` metres above the scalp in direction az (0 front, + left) / el from the head centre."""
    a, e = math.radians(az + .07), math.radians(el)      # not along the mirror seam, a ray can slip through it
    d = A(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))
    hit = TREE.ray_cast(Vector(H + d * .4), Vector(-d))
    p = np.array(hit[0]) if hit[0] is not None else H + d * .09
    return p + d * off


def spline(P, n):
    P = np.array(P, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .7)]
    return CubicSpline(d, P, bc_type='natural')(np.linspace(0, d[-1], n))


def outward_default(C):
    d = C - np.stack([np.zeros(len(C)), np.full(len(C), .012), np.clip(C[:, 2], 1.2, 1.66)], 1)
    return d


def lock(P, width, thick, n=12, out=None, root_w=.55, peak=.3, taper=.85, twist=0.0, mat='hair', bone='Head', uv_u=0.0, ridge=.25):
    """A lock along control points P: lens section (7 verts) with a ridge, pointed tip."""
    C = spline(P, n)
    t = np.linspace(0, 1, n)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    o = outward_default(C) if out is None else np.broadcast_to(A(*out), C.shape)
    o = o - T * (o * T).sum(1, keepdims=True)
    o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
    for i in range(1, n):                               # keep the frame continuous
        if o[i] @ o[i - 1] < .3: o[i] = nrm(o[i - 1] + o[i] * .3)
    side = np.cross(T, o)
    if twist:
        a = t * math.radians(twist)
        o, side = o * np.cos(a)[:, None] + side * np.sin(a)[:, None], side * np.cos(a)[:, None] - o * np.sin(a)[:, None]
    if mat == 'hair': width, thick = width * 1.18, thick * 1.3
    w = width * np.where(t < peak, root_w + (1 - root_w) * np.sin(t / peak * math.pi / 2), np.clip((1 - t) / (1 - peak), 0, 1) ** taper)
    h = thick * np.where(t < peak, .7 + .3 * t / peak, np.clip((1 - t) / (1 - peak), 0, 1) ** .7)
    sec = [(-1, -.25), (-.62, .62), (0, 1), (.62, .62), (1, -.25), (.45, -.35), (-.45, -.35)]
    V, uv = [], []
    for i in range(n - 1):
        for k, (s, q) in enumerate(sec):
            r = ridge * (1 if k == 2 else 0)
            V.append(C[i] + side[i] * s * w[i] + o[i] * (q + r) * h[i])
            uv.append((uv_u + (.04 + .92 * (s + 1) / 2) * .25, 1 - t[i] * .98))
    V.append(C[-1])
    uv.append((uv_u + .125, .02))
    m = len(sec)
    F = grid_faces(n - 1, m, loop=True).tolist()
    tip = len(V) - 1
    for k in range(m):
        F.append(((n - 2) * m + k, (n - 2) * m + (k + 1) % m, tip))
    for k in range(1, m - 1):                           # closed root
        F.append((0, k + 1, k))
    V, F = np.array(V), np.array(F)
    vol = np.einsum('ij,ij->i', V[F[:, 0]] - C[0], np.cross(V[F[:, 1]] - C[0], V[F[:, 2]] - C[0])).sum()
    if vol < 0: F = F[:, ::-1]
    col = np.tile((0, 0, 1, 1), (len(V), 1)).astype(float)
    tt = np.r_[np.repeat(t[:-1], m), 1]
    col[:, 3] = np.clip(1 - (tt - .55) / .45 * .7, .3, 1) * .85
    N = normals(V, F)
    rad = outward_default(V)
    rad /= np.linalg.norm(rad, axis=1, keepdims=True)
    N = N * .7 + rad * .3
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    p = Piece(V, F, np.array(uv), mat, col, bone, N)
    p.along = tt
    return p



NCOL = 32
CLUMPS = {}                                             # column -> dict(t, z, under, ring) for the painter


def _ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


TIPS = {1: [(-1, 1, 1.0, 0, 0)],
        2: [(-1, .15, 1.0, -.10, 0), (.15, 1, .86, .45, .25)]}
TURN = dict(h=10.0, l=22.3)                             # degrees a lock may turn per segment (limits asked: 12 / 25)


def turning(C):
    """Angle (rad) between successive segments of a polyline."""
    T = np.diff(C, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-12)
    return np.arccos(np.clip((T[1:] * T[:-1]).sum(1), -1, 1))


def smooth_spine(P, n=240, sigma=6.0):
    """Natural spline through the control points, then low-passed so that no bend is sharp; the ends stay."""
    from scipy.ndimage import gaussian_filter1d
    C = spline(P, n)
    ext = np.concatenate([2 * C[0] - C[40:0:-1], C, 2 * C[-1] - C[-2:-42:-1]])
    return gaussian_filter1d(ext, sigma, axis=0)[40:-40]


MAX_TURN = dict(h=0.0, l=0.0)                           # worst turning angle built, for the report


def clump(P, w, th, col, tips=2, out=None, wave=0.0, freq=1.6, phase=0.0, root=.18, peak=.3, split=.56,
          under=False, side=1, bow=.22, line=.85, flare=1.0, lod='h', seg=.030, mat_col=None):
    """A lock: smooth spine through P, lens section, 1 or 2 tips; rings are spaced by curvature.
    w half width, th thickness of the middle. side=-1 mirrors the tips / wave (for the right side)."""
    N0 = 240
    u_ = np.linspace(0, 1, N0)
    Cd = smooth_spine(P, N0)

    def frame(C):
        T = np.gradient(C, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        o = outward_default(C) if out is None else np.broadcast_to(A(*out), C.shape).copy()
        o = o - T * (o * T).sum(1, keepdims=True)
        o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
        for i in range(1, len(o)):
            v = o[i] * .2 + o[i - 1] * .8
            v -= T[i] * (v @ T[i])
            o[i] = nrm(v)
        return o, np.cross(T, o)
    o, sd = frame(Cd)
    if wave:                                            # S-curve: across the lock and a little in and out
        ph = np.pi * (2 * freq * u_ + phase)
        env = _ss(.08, .45, u_)
        Cd = Cd + sd * (side * wave * np.sin(ph) * env)[:, None] + o * (wave * .45 * np.cos(ph) * env)[:, None]
        o, sd = frame(Cd)
    at = lambda F, t: np.stack([np.interp(t, u_, F[:, k]) for k in range(3)], -1)
    low = lod == 'l'
    V, F, uv, tt, outer, sideu = [], [], [], [], [], []
    for gi, (a, b, end, drift, lift) in enumerate(TIPS[tips]):
        if side < 0: a, b, drift = -b, -a, -drift
        c, r = (a + b) / 2, (b - a) / 2
        ts = split * end if tips > 1 else peak

        def shape(t):
            k = np.clip((t - ts) / max(end - ts, 1e-6), 0, 1)
            q = np.clip(1 - k ** (2.0 if tips > 1 else 1.6), 0, 1)
            env = root + (1 - root) * np.sin(np.clip(t / peak, 0, 1) * np.pi / 2)
            if tips == 1: env = env * 1.0
            W = w * env
            m = _ss(ts - .12, ts + .22, t) if tips > 1 else 0 * t
            ht = th * np.sin(np.clip(t / (peak * .9), 0, 1) * np.pi / 2) ** .8 * (1 - .25 * _ss(.5, 1, t))
            return k, q, env, W, m, ht

        def centre(t):
            k, q, env, W, m, ht = shape(t)
            return (at(Cd, t) + at(sd, t) * (c * W + drift * W * flare * k ** 1.6)[:, None]
                    + at(o, t) * (lift * th * 1.4 * k ** 1.5 - bow * w * env * c * c * .5)[:, None])
        td = np.linspace(0, end, 400)
        Pc = centre(td)
        ang = np.r_[0, turning(Pc), 0]
        ds = np.r_[0, np.linalg.norm(np.diff(Pc, axis=0), axis=1)]
        cost = np.cumsum(ang / math.radians(TURN[lod]) + ds / (seg * (3.2 if low else 1)))
        nseg = max(4, int(math.ceil(cost[-1])))
        while True:
            t = np.interp(np.linspace(0, cost[-1], nseg + 1), cost, td)
            t[0], t[-1] = 0, end
            worst = turning(centre(t)).max()
            if math.degrees(worst) <= TURN[lod] * 1.12 or nseg > 40: break
            nseg += 1
        MAX_TURN[lod] = max(MAX_TURN[lod], math.degrees(worst))
        t = t[:-1]                                       # the last ring is the tip point
        rings = len(t)
        C, O, Sd = at(Cd, t), at(o, t), at(sd, t)
        k, q, env, W, m, ht = shape(t)
        base = len(V)
        sec = ((-1, 0), (0, 0), (1, 0)) if low else ((-1, 0), (0, 0), (1, 0), (0, 1))
        if col in C_.CROWN:                          # crown locks: rounder section, they make the outline
            sec = ((-1, 0), (-.5, 0), (0, 0), (.5, 0), (1, 0), (0, 1)) if not low else ((-1, 0), (-.45, 0), (.45, 0), (1, 0))
        nr = len(sec)
        for i in range(rings):
            for u, inner in sec:
                s0 = c + u * r                          # place in the whole lens
                s = c + u * r * q[i]
                lat = s * W[i] + drift * W[i] * flare * k[i] ** 1.6
                hc = max(0, 1 - (s0 * q[i] + c * (1 - q[i])) ** 2) ** .75
                ho = (1 - u * u) ** .75 if tips > 1 else 0
                h = ht[i] * q[i] ** .6 * (hc * (1 - m[i]) + ho * .8 * m[i] if tips > 1 else (1 - u * u) ** .75)
                z = -.30 * h if inner else h * .9
                z += lift * th * 1.4 * k[i] ** 1.5 - bow * w * env[i] * s * s * .5
                V.append(C[i] + Sd[i] * lat + O[i] * z)
                uv.append(((col + .03 + .94 * (np.clip(s, -1, 1) + 1) / 2) / NCOL, 1 - .995 * t[i]))
                tt.append(t[i]); outer.append(not inner); sideu.append(u)
        tip = len(V)
        V.append(centre(np.array([end]))[0])
        uv.append(((col + .03 + .94 * (np.clip(c, -1, 1) + 1) / 2) / NCOL, 1 - .995 * end))
        tt.append(end); outer.append(True); sideu.append(0)
        G = grid_faces(rings, nr, loop=True) + base
        F += G.tolist()
        last = base + (rings - 1) * nr
        for j in range(nr):
            F.append((last + j, last + (j + 1) % nr, tip))
        F += [(base, base + j + 2, base + j + 1) for j in range(nr - 2)]
    V, F, tt, outer, sideu = np.array(V), np.array(F), np.array(tt), np.array(outer), np.array(sideu)
    vol = np.einsum('ij,ij->i', V[F[:, 0]] - V[0], np.cross(V[F[:, 1]] - V[0], V[F[:, 2]] - V[0])).sum()
    if vol < 0: F = F[:, ::-1]
    # shading normals: one smooth surface for the outer side of all tips, the inner side on its own
    fo = outer[F].sum(1) >= 2
    No, Ni = normals(V, F[fo]), normals(V, F[~fo]) if (~fo).any() else 0
    N = np.where(outer[:, None], No, Ni)
    rad = outward_default(V)
    rad /= np.linalg.norm(rad, axis=1, keepdims=True)
    N = np.where(outer[:, None], N * .72 + rad * .28, N)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    color = np.tile((0, 0, 1, 1), (len(V), 1)).astype(float)
    color[:, 3] = line * np.clip(1 - (tt - .6) / .4 * .6, .4, 1) * np.clip(tt / .12, 0, 1)
    p = Piece(V, F, np.array(uv), 'hair', color, 'Head', N)
    p.along, p.spine, p.col_id, p.tag, p.side_u = tt, Cd, col, 'hair', sideu
    CLUMPS[col] = dict(under=under)
    return p


def soften_lines(pieces):
    """No outline on a lock side that lies against a neighbouring lock."""
    trees = [BVHTree.FromPolygons(p.V.tolist(), p.F.tolist()) if hasattr(p, 'side_u') else None for p in pieces]
    for i, p in enumerate(pieces):
        if trees[i] is None: continue
        col = np.array(p.col, float)
        for v in np.nonzero(p.side_u != 0)[0]:
            co = Vector(p.V[v])
            for j, t in enumerate(trees):
                if j != i and t is not None and t.find_nearest(co, .0045)[0] is not None:
                    col[v, 3] *= .1
                    break
        p.col = col


# ---------- scalp cap ----------
HAIRLINE = C_.HAIRLINE


def hairline_z(x):
    from scipy.interpolate import PchipInterpolator
    xs, zs = HAIRLINE
    return PchipInterpolator(np.r_[-np.array(xs[:0:-1]), xs], np.r_[zs[:0:-1], zs])(np.clip(np.abs(x), 0, xs[-1]))


def hairline_v(m):
    """Row of the soft M shaped hairline along meridian m."""
    lo, hi = np.full(len(m), 1.0), np.full(len(m), 8.0)
    for _ in range(24):
        mid = (lo + hi) / 2
        p = head.S(m, mid)
        above = p[:, 2] > hairline_z(p[:, 0])
        lo, hi = np.where(above, mid, lo), np.where(above, hi, mid)
    table = np.interp(m, [2.7, 3.0, 3.35, 3.62, 4.0, 4.3, 4.6, 4.9, 5.3, 6], [4.4, 4.9, 6.0, 3.8, 3.6, 3.8, 7.2, 8.0, 9.0, 9.6])
    k = _ss(2.4, 2.9, m)
    return lo * (1 - k) + table * k


def cap_piece(offset=.0064, nm=35, nv=12, col=30):
    """Scalp shell in hair colour down to the hairline."""
    m = np.linspace(0, 6, nm)
    vh = hairline_v(m)
    u = 1 - (1 - np.linspace(0, 1, nv)) ** 1.35
    M = np.repeat(m[:, None], nv, 1)
    V_ = .12 + (vh[:, None] - .12) * u[None]
    P = head.S(M, V_)
    e = 1e-3
    du = head.S(M + e * 3, V_) - head.S(M - e * 3, V_)
    dv = head.S(M, V_ + e) - head.S(M, np.maximum(V_ - e, 0))
    N = np.cross(dv, du)
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    N *= np.sign((N * (P - H)).sum(2, keepdims=True))
    for end, nxt in ((0, 1), (-1, -2)):                 # the mirror seam: derivatives there are one-sided, take the neighbour's
        N[end] = N[nxt] * (0, 1, 1)
        N[end] /= np.maximum(np.linalg.norm(N[end], axis=1, keepdims=True), 1e-12)
    off = offset * np.interp(u, [0, .7, .9, 1], [1.5, 1.15, .7, .17])[None, :, None]
    P = (P + N * off).reshape(-1, 3)
    P[:nv, 0] = 0
    P[-nv:, 0] = 0
    F = grid_faces(nm, nv)
    if (np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]) * (P[F].mean(1) - H)).sum() < 0: F = F[:, ::-1]
    uv = np.stack([(col + .03 + .94 * np.abs((M.ravel() * 2.3) % 2 - 1)) / NCOL, 1 - u[None].repeat(nm, 0).ravel() * .45], 1)
    color = np.tile((0, 0, 1, .55), (len(P), 1)).astype(float)
    color[nv - 1::nv, 3] = .3
    a = Piece(P, F, uv, 'hair', color, 'Head', N.reshape(-1, 3))
    CLUMPS[col] = dict(under=False)
    a.col_id, a.tag = col, 'hair'
    b = a.mirrored(); b.col_id = col
    return [a, b]


def P_(s, *pts):
    """control points: ('s', az, el, off) on the scalp, ('f', x, z, off) on the face, or (x, y, z); s mirrors."""
    out = []
    for q in pts:
        if q[0] == 's': out.append(sc(q[1] * s, q[2], q[3]))
        elif q[0] == 'f':                                # the face is known on his left; negative x mirrors
            sx = s if q[1] >= 0 else -s
            out.append((head.surf_xz(np.array([[abs(q[1]), q[2]]]))[0] - A(0, q[3], 0)) * A(sx, 1, 1))
        else: out.append(A(q[0] * s, q[1], q[2]))
    return out


def root_el(az, lift=0.0):
    """Elevation on the scalp at azimuth az where the hairline runs."""
    els = np.linspace(20, 70, 101)
    for el in els:
        p = sc(az, el)
        if p[2] >= hairline_z(p[0]) + .004 + lift: return float(el)
    return 45.0


def hair_pieces(lod='h'):
    return C_.hair_pieces(sys.modules[__name__], lod)


def brow_pieces(lod='h'):
    return C_.brows(sys.modules[__name__], lod)


def beard_shell(top, low, lod='h'):
    """Soft volume under the beard locks: `top` = 7 points from the chin midline to the sideburn (its upper edge),
    `low` = for each of them the control points downwards."""
    C = np.array([spline([t] + [A(*p) for p in c], 9) for t, c in zip(top, low)])   # 7 x 9 x 3
    ext = np.concatenate([C[[2, 1]] * MIR, C])
    s = np.linspace(0, 6, 17 if lod == 'h' else 7)
    G = CubicSpline(np.arange(-2, 7), ext, axis=0)(s)
    G[0, :, 0] = 0
    if lod == 'l': G = G[:, [0, 1, 3, 6, 8]]
    n, k = G.shape[:2]
    P = G.reshape(-1, 3)
    F = grid_faces(n, k)
    axis = np.stack([0 * P[:, 0], np.full(len(P), -.02), P[:, 2]], 1)
    if (np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]) * (P[F].mean(1) - axis[F].mean(1))).sum() < 0: F = F[:, ::-1]
    U, V = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k), indexing='ij')
    uv = np.stack([(31 + .03 + .94 * np.abs((U.ravel() * 5) % 2 - 1)) / NCOL, 1 - .24 - V.ravel() * .42], 1)
    CLUMPS[31] = dict(under=False)
    col = np.tile((0, 0, 1, .6), (len(P), 1)).astype(float)
    col[::k, 3] = .35
    a = Piece(P, F, uv, 'hair', col, 'Head')
    a.tag = 'beard'
    return [a, a.mirrored()]


def tuft(pts, width, col, offset, lod='h'):
    """A soft curved pointed tuft lying on the face: pts = (x, z) base inside the beard, bend, point."""
    n = 9 if lod == 'h' else 5
    m = 3
    t = np.linspace(0, 1, n)[:, None]
    a, b, c = np.array(pts, float)
    b = 2 * b - (a + c) / 2                                # the curve goes through the middle point
    C = (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t ** 2 * c
    T = 2 * (1 - t) * (b - a) + 2 * t * (c - b)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    side = np.stack([-T[:, 1], T[:, 0]], 1)
    hw = width * (1 - t ** 1.7)
    XZ = np.concatenate([np.stack([C - side * hw, C, C + side * hw], 1)[:-1].reshape(-1, 2), C[-1:]])
    tt = np.r_[np.repeat(t[:-1, 0], m), 1]
    V = head.surf_xz(XZ)
    V[:, 1] -= offset * (1 - .6 * tt)
    uv = np.stack([(col + .5 + np.r_[np.tile((-.4, 0, .4), n - 1), 0]) / NCOL, 1 - .995 * tt], 1)
    last = (n - 2) * m
    F = grid_faces(n - 1, m).tolist() + [(last, last + 1, len(V) - 1), (last + 1, last + 2, len(V) - 1)]
    F = np.array(F)
    nn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    F = np.where(nn[:, 1:2] > 0, F[:, ::-1], F)
    color = np.tile((0, 0, 1, 0), (len(V), 1)).astype(float)
    color[:, 2] = 1 - .6 * _ss(.72, 1.0, tt)              # the hair tint fades with the painted tip
    p = Piece(V, F, uv, 'hair', color, 'Head', head.smooth_normals(V, F))
    p.col_id, p.tag = col, 'beard'
    CLUMPS[col] = dict(under=False, skin=True)
    return [p, p.mirrored()]


def beard_pieces(lod='h'):
    return C_.beard_pieces(sys.modules[__name__], lod)


# ---------- weights for the physics chains ----------
CHAINS_OF = C_.CHAINS_OF


def _along(z, joints, soft=.030):
    """Head / bone 1..3 weights for heights z of a chain whose joints are at `joints` (top to tip)."""
    w = [_ss(joints[0] - .045, joints[0] + .015, z)]
    rest = 1 - w[0]
    for zj in joints[1:3]:
        k = 1 - _ss(zj - soft, zj + soft, z)
        w.append(rest * (1 - k))
        rest = rest * k
    w.append(rest)
    return w


def chain_weights(pieces, chains):
    """Give the hanging parts of hair and beard to the Hair1..6 / Beard chains (by height); the rest stays on Head."""
    for p in pieces:
        col = getattr(p, 'col_id', None)
        x, z = p.V[:, 0], p.V[:, 2]
        if hasattr(p, 'spine'):
            i = np.clip((p.along * (len(p.spine) - 1)).round().astype(int), 0, len(p.spine) - 1)
            z = p.spine[i, 2]
            if p.tag in ('beard', 'mous'): x = np.full(len(z), np.median(p.spine[:, 0]))
        if p.tag in ('beard', 'mous'):
            names, pts = chains['Beard'][0], chains['Beard'][2]
            w = _along(z, [q[2] for q in pts], .045)
            side = _ss(.050, .085, np.abs(x))           # sideburns stay with the head
            p.W = {'Head': w[0] + (1 - w[0]) * side}
            for n, q in zip(names, w[1:]): p.W[n] = q * (1 - side)
        elif p.tag == 'hair' and col in CHAINS_OF:
            key = CHAINS_OF[col]
            if isinstance(key, str):
                names, pts = chains[key][0], chains[key][2]
                w = _along(z, [q[2] for q in pts])
                p.W = {'Head': w[0]}
                for n, q in zip(names, w[1:]): p.W[n] = q
            else:                                       # left / right pair, blended across the middle
                left = _ss(-.02, .02, x)
                p.W = {}
                for k, side in zip(key, (left, 1 - left)):
                    names, pts = chains[k][0], chains[k][2]
                    w = _along(z, [q[2] for q in pts])
                    p.W['Head'] = p.W.get('Head', 0) + w[0] * side
                    for n, q in zip(names, w[1:]): p.W[n] = q * side


# ---------- hair under the hat ----------
HAT = getattr(C_, 'HAT', dict(z=1.700, tilt=8, ax=.1010, ay=.1160))


def band_z(y):
    """Height of the hat's inner band (ellipse 21 x 24 cm at z 1.70, tilted back 8 deg)."""
    return HAT['z'] - (y - .008) * math.tan(math.radians(HAT['tilt']))


def flatten_for_hat(pieces):
    """Press everything above the hat band close to the skull, so that no lock pierces the hat."""
    for p in pieces:
        if getattr(p, 'clasp', False): continue
        V = p.V.copy()
        above = V[:, 2] - band_z(V[:, 1])
        k = _ss(*HAT.get('press', (-.030, -.004)), above)          # where the pressing starts and is full, from the band
        for i in np.nonzero(k > 0)[0]:
            d = V[i] - H
            r = np.linalg.norm(d)
            d /= r
            hit = TREE.ray_cast(Vector(H + d * .4), Vector(-d))
            if hit[0] is None: continue
            rs = np.linalg.norm(np.array(hit[0]) - H)
            extra = max(r - rs, 0)
            target = rs + min(extra, .0035 + extra * .12 if getattr(p, 'col_id', 0) != 30 else .0068)     # coarse cap: chords must clear the skull
            if r > target:
                V[i] = H + d * (r + (target - r) * k[i])
        # stay inside the band's ellipse from just below it upwards
        e = np.sqrt((V[:, 0] / HAT['ax']) ** 2 + ((V[:, 1] - .008) / HAT['ay']) ** 2)
        k2 = _ss(*HAT.get('squeeze', (-.034, -.010)), V[:, 2] - band_z(V[:, 1]))
        f = 1 + (1 / np.maximum(e, 1) - 1) * k2
        V[:, 0] *= f
        V[:, 1] = .008 + (V[:, 1] - .008) * f
        p.V = V
    # a narrow strip over the seam of the cap above the clasp, where the pressed-down locks part
    if not getattr(C_, 'HAT_STRIP', False): return pieces
    az, el = np.linspace(169, 191, 4), np.linspace(-6, 36, 9)
    P = np.array([sc(a, e, .0062) for a in az for e in el])
    F = grid_faces(len(az), len(el))
    if (np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]) * (P[F].mean(1) - H)).sum() < 0: F = F[:, ::-1]
    uv = np.array([((30 + .2 + .6 * i / 3) / NCOL, .75 - .3 * j / 8) for i in range(4) for j in range(9)])
    N = P - H
    q = Piece(P, F, uv, 'hair', (0, 0, 1, 0), 'Head', N / np.linalg.norm(N, axis=1, keepdims=True))
    q.col_id, q.tag = 30, 'hair'
    pieces.append(q)
    return pieces
