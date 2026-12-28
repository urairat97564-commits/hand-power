"""Archmage hair, beard, moustache and brows. A clump = a lens-shaped S-curved lock that splits into 2-3 tapered tips
(clump()); the brows keep the simpler lock(). Every clump has its own column of the hair atlas (CLUMPS -> paint.hair_maps)."""
import math
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mesh import Piece, grid_faces, normals, MIR
from rig import A, nrm
import head

H = A(0, .008, 1.645)                                   # head centre for directions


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
    a, e = math.radians(az), math.radians(el)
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
        2: [(-1, .15, 1.0, -.10, 0), (.15, 1, .86, .45, .25)],
        3: [(-1, -.30, .90, -.26, .12), (-.30, .38, 1.0, .04, 0), (.38, 1, .83, .34, .24)]}


def clump(P, w, th, col, n=13, tips=3, out=None, wave=0.0, freq=1.6, phase=0.0, root=.18, peak=.3, split=.56,
          under=False, ring=1.742, side=1, bow=.22, line=.85, flare=1.0):
    """P control points, w half width, th thickness of the middle. side=-1 mirrors the tips / wave (for the right side)."""
    Cd = spline(P, 90)
    u_ = np.linspace(0, 1, 90)
    T = np.gradient(Cd, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)

    def frame(T):
        o = outward_default(Cd) if out is None else np.broadcast_to(A(*out), Cd.shape).copy()
        o = o - T * (o * T).sum(1, keepdims=True)
        o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
        for i in range(1, len(o)):
            v = o[i] * .35 + o[i - 1] * .65
            v -= T[i] * (v @ T[i])
            o[i] = nrm(v)
        return o, np.cross(T, o)
    o, sd = frame(T)
    if wave:                                            # S-curve: across the lock and a little in and out
        ph = np.pi * (2 * freq * u_ + phase)
        env = _ss(.08, .45, u_)
        Cd = Cd + sd * (side * wave * np.sin(ph) * env)[:, None] + o * (wave * .45 * np.cos(ph) * env)[:, None]
        T = np.gradient(Cd, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        o, sd = frame(T)
    # more rings where the lock bends
    bend = np.r_[0, np.linalg.norm(np.diff(T, axis=0), axis=1)]
    dens = np.cumsum(1 / 90 + bend / max(bend.sum(), 1e-6) + .02 * (u_ > .6) / 36)
    dens = (dens - dens[0]) / (dens[-1] - dens[0])
    at = lambda F, t: np.stack([np.interp(t, u_, F[:, k]) for k in range(3)], -1)
    V, F, uv, tt, outer = [], [], [], [], []
    low = n <= 8                                        # phone: three-sided section
    groups = TIPS[tips]
    for gi, (a, b, end, drift, lift) in enumerate(groups):
        if side < 0: a, b, drift = -b, -a, -drift
        c, r = (a + b) / 2, (b - a) / 2
        rings = max(6, int(round((n - 1) * (end if tips > 1 else 1)))) + 1
        t = np.interp(np.linspace(0, np.interp(end, u_, dens), rings), dens, u_)
        C, O, Sd = at(Cd, t), at(o, t), at(sd, t)
        ts = split * end if tips > 1 else peak
        k = np.clip((t - ts) / max(end - ts, 1e-6), 0, 1)
        q = 1 - k ** (2.1 if tips > 1 else 1.25)
        env = root + (1 - root) * np.sin(np.clip(t / peak, 0, 1) * np.pi / 2)
        W = w * env
        m = _ss(ts - .12, ts + .22, t) if tips > 1 else 0 * t
        ht = th * np.sin(np.clip(t / (peak * .9), 0, 1) * np.pi / 2) ** .8 * (1 - .25 * _ss(.5, 1, t))
        base = len(V)
        nr = 3 if low else 4
        if low: rings = max(4, rings - 1); t = np.interp(np.linspace(0, np.interp(end, u_, dens), rings), dens, u_); C, O, Sd = at(Cd, t), at(o, t), at(sd, t); k = np.clip((t - ts) / max(end - ts, 1e-6), 0, 1); q = 1 - k ** 1.25; env = root + (1 - root) * np.sin(np.clip(t / peak, 0, 1) * np.pi / 2); W = w * env; m = 0 * t; ht = th * np.sin(np.clip(t / (peak * .9), 0, 1) * np.pi / 2) ** .8 * (1 - .25 * _ss(.5, 1, t))
        for i in range(rings - 1):
            for u, inner in (((-1, 0), (0, 0), (1, 0)) if low else ((-1, 0), (0, 0), (1, 0), (0, 1))):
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
                tt.append(t[i])
                outer.append(not inner)
        tip = len(V)
        kk = k[-1]
        V.append(C[-1] + Sd[-1] * (c * W[-1] * q[-1] + drift * W[-1] * flare) + O[-1] * (lift * th * 1.4 - bow * w * env[-1] * c * c * .5))
        uv.append(((col + .03 + .94 * (np.clip(c, -1, 1) + 1) / 2) / NCOL, 1 - .995 * end))
        tt.append(end)
        outer.append(True)
        G = grid_faces(rings - 1, nr, loop=True) + base
        F += G.tolist()
        last = base + (rings - 2) * nr
        for j in range(nr):
            F.append((last + j, last + (j + 1) % nr, tip))
        F += [(base, base + 2, base + 1)] + ([] if low else [(base, base + 3, base + 2)])
    V, F, tt, outer = np.array(V), np.array(F), np.array(tt), np.array(outer)
    axis = at(Cd, tt)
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
    p.along, p.spine, p.col_id, p.tag = tt, Cd, col, 'hair'
    CLUMPS[col] = dict(t=u_, z=Cd[:, 2], under=under, ring=None if under else ring)
    return p


# ---------- scalp cap ----------
HAIRLINE = ([0, .012, .034, .050, .062, .071, .078], [1.7065, 1.7125, 1.7235, 1.7170, 1.6960, 1.6700, 1.6450])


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
    table = np.interp(m, [2.7, 3.0, 3.35, 3.62, 4.0, 4.3, 4.6, 4.9, 5.3, 6], [4.4, 4.9, 6.0, 3.8, 3.6, 3.8, 7.2, 7.8, 8.0, 8.2])
    k = _ss(2.4, 2.9, m)
    return lo * (1 - k) + table * k


def cap_piece(offset=.0062, nm=49, nv=13, col=30):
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
    CLUMPS[col] = dict(t=np.linspace(0, 1, 90), z=np.zeros(90), under=False, ring=None)
    a.col_id, a.tag = col, 'hair'
    b = a.mirrored(); b.col_id = col
    return [a, b]


def P_(s, *pts):
    """control points: ('s', az, el, off) on the scalp, ('f', x, z, off) on the face, or (x, y, z); s mirrors."""
    out = []
    for q in pts:
        if q[0] == 's': out.append(sc(q[1] * s, q[2], q[3]))
        elif q[0] == 'f': out.append((head.surf_xz(np.array([[q[1], q[2]]]))[0] - A(0, q[3], 0)) * A(s, 1, 1))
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
    out = cap_piece() if lod == 'h' else cap_piece(.0115, 17, 9)
    L = out.append
    s_ = 's'
    n, tp = (13, 2) if lod == 'h' else (6, 1)

    def C(P, w, th, col, s=1, n_=None, tips=tp, **k):
        if lod == 'l':
            tips, w = 1, w * 1.05
        L(clump(P, w, th, col, n_ or n, tips, side=s, **k))
    for s in (1, -1):
        r0, r1, r2 = root_el(7), root_el(25), root_el(46)
        # swept back from the hairline over the crown to the tie
        C(P_(s, (s_, 6, r0, .0008), (s_, 10, 58, .020), (s_, 24, 78, .026), (s_, 150, 74, .022), (s_, 172, 45, .018), (s_, 179, 14, .013)),
          .031, .016, 0, s, split=.66, wave=.004, freq=1.0, phase=0, root=.03)
        C(P_(s, (s_, 25, r1, .0008), (s_, 38, 56, .019), (s_, 70, 66, .023), (s_, 122, 56, .021), (s_, 156, 34, .019), (s_, 175, 8, .015)),
          .031, .016, 1, s, split=.64, wave=.005, freq=1.1, phase=.5, root=.03)
        C(P_(s, (s_, 45, r2, .0008), (s_, 60, 41, .017), (s_, 90, 43, .022), (s_, 126, 32, .022), (s_, 156, 14, .020), (s_, 174, -1, .015)),
          .027, .014, 2, s, split=.62, wave=.005, freq=1.2, phase=1.0, root=.03)
        # volume over the ears, falling behind them with a flick
        C(P_(s, (s_, 50, 44, .002), (s_, 72, 34, .020), (s_, 98, 22, .027), (s_, 118, 4, .022), (.098, .060, 1.50), (.112, .050, 1.43), (.118, .036, 1.385), (.136, .024, 1.372)),
          .030, .018, 3, s, n_=15 if lod == 'h' else 6, wave=.006, freq=1.3, phase=.2, ring=1.70)
        C(P_(s, (s_, 92, 42, .004), (s_, 114, 24, .022), (s_, 130, 2, .022), (.084, .100, 1.50), (.102, .104, 1.425), (.092, .112, 1.355), (.108, .118, 1.305), (.128, .112, 1.30)),
          .034, .019, 4, s, n_=15 if lod == 'h' else 6, wave=.008, freq=1.5, phase=1.1, ring=1.70, tips=3 if lod == 'h' else 1)
        # under layer
        C(P_(s, (s_, 130, 22, .006), (s_, 146, -2, .014), (.050, .112, 1.50), (.070, .128, 1.43), (.052, .132, 1.35), (.072, .140, 1.275)),
          .036, .014, 5, s, wave=.008, phase=.3, under=True)
        C(P_(s, (s_, 96, 24, .002), (s_, 108, 4, .012), (.074, .046, 1.525), (.078, .040, 1.46), (.070, .042, 1.40), (.084, .052, 1.355)),
          .024, .012, 6, s, n_=11 if lod == 'h' else 5, wave=.004, under=True, tips=min(tp, 2))
        # full wavy fall under the clasp
        C(P_(s, (.010, .128, 1.650), (.028, .154, 1.605), (.050, .166, 1.51), (.040, .162, 1.42), (.056, .160, 1.34), (.076, .150, 1.29)),
          .032, .019, 7, s, wave=.010, freq=1.5, phase=.4 if s > 0 else 1.2, out=(0, 1, 0), root=.35, ring=None)
        # loose strands framing the face, curled at the collarbone
        C(P_(s, (s_, 9, root_el(9), .0008), (s_, 24, 47, .019), (s_, 46, 36, .025), (.096, -.046, 1.622), (.094, -.044, 1.552), (.108, -.048, 1.488),
              (.101, -.074, 1.428), (.084, -.090, 1.408), (.076, -.084, 1.426)),
          .0165 if s > 0 else .0150, .0100, 8 if s > 0 else 9, s, n_=19 if lod == 'h' else 8, tips=2 if lod == 'h' else 1, split=.62, wave=.003, freq=1.2, bow=.1, ring=1.705, root=.03)
    for s in (1, -1):                                   # covers the side of the neck behind the ear
        C(P_(s, (s_, 92, 16, .001), (.074, .006, 1.548), (.068, .000, 1.492), (.058, .004, 1.443), (.068, .016, 1.395)),
          .023, .010, 21, s, n_=9 if lod == 'h' else 4, wave=.003, under=True, tips=1, root=.1)
    # crown lock off centre, centre of the fall, under layer at the back
    C([sc(-1, root_el(1), .0008), sc(-4, 57, .024), sc(-24, 80, .031), sc(-164, 72, .027), sc(-170, 46, .022), sc(-169, 24, .017)],
      .024, .015, 10, -1, split=.66, wave=.003, root=.03)
    C(P_(1, (0, .130, 1.650), (0, .160, 1.600), (.010, .176, 1.51), (-.008, .172, 1.40), (.008, .176, 1.32), (-.004, .170, 1.255)),
      .036, .022, 11, tips=3 if lod == 'h' else 1, wave=.008, freq=1.4, out=(0, 1, 0), root=.3, ring=None)
    C(P_(1, (0, .088, 1.63), (0, .118, 1.54), (0, .132, 1.45), (.006, .142, 1.37), (-.004, .145, 1.30)),
      .050, .012, 12, wave=.006, under=True, out=(0, 1, 0))
    # the clasp: wrapped gold band, orbit ring and a four point star
    c = A(0, .124, 1.640)
    ax = nrm((0, .42, -1))
    seg = (18, 6) if lod == 'h' else (10, 4)
    L(band(c, ax, ((-.0135, .0150), (-.0125, .0205), (-.0085, .0207), (-.0070, .0180), (.0070, .0178), (.0085, .0203), (.0122, .0200), (.0132, .0145)), 18 if lod == 'h' else 10))
    out.extend(clasp_star(c + A(0, .0195, .002), .020, lod))
    return out


def band(c, ax, profile, n=18):
    """Solid wrapped band: rings of (offset along ax, radius)."""
    u = nrm(np.cross(ax, (1, 0, 0)))
    v = np.cross(ax, u)
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    V = np.concatenate([c + ax * d + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v) * r for d, r in profile])
    F = grid_faces(len(profile), n, loop=True)
    mid = c + ax * ((V[F].mean(1) - c) @ ax)[:, None]
    if (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * (V[F].mean(1) - mid)).sum() < 0: F = F[:, ::-1]
    return Piece(V, F, None, 'gold', (0, 0, 0, .8), 'Head')


def clasp_star(c, R, lod='h'):
    """Orbit star, 4 cm: a tilted ring round a raised four point star with a small stone."""
    pts = []
    for i in range(8):
        a = math.pi / 4 * i
        r = R if i % 2 == 0 else R * .30
        pts.append(c + A(math.sin(a) * r * (1 if i % 4 == 0 else .8), 0, math.cos(a) * r))
    pts = np.array(pts)
    top = c + A(0, .0085, 0)
    V = np.concatenate([pts, [top]])
    F = np.array([(i, (i + 1) % 8, 8) for i in range(8)])
    if np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])[:, 1].sum() < 0: F = F[:, ::-1]
    star = Piece(V, F, None, 'gold', (0, 0, 0, .7), 'Head')
    ring = head.torus(c + A(0, .0015, 0), R * .82, .0016, (.35, 1, -.30), n=20 if lod == 'h' else 10, k=5 if lod == 'h' else 3)
    stone = head.torus(top, .0022, .0020, (0, 1, 0), n=8, k=4)
    return [star, ring, stone]


def brow_pieces(lod='h'):
    out = []
    sf = lambda x, z, off: head.surf_xz(np.array([[x, z]]))[0] - A(0, off, 0)
    for s in (1, -1):
        P = [sf(.0095, 1.6275, .0016), sf(.024, 1.6340, .0042), sf(.044, 1.6372, .0046), sf(.060, 1.6375, .0058), A(.0765, -.0725, 1.6425), A(.093, -.062, 1.6595)]
        a = lock([p * A(s, 1, 1) for p in P], .0054, .0030, n=13, out=(.15 * s, -1, .2), root_w=.45, peak=.35, taper=.8, uv_u=0, mat='brow') if lod == 'h' else lock([p * A(s, 1, 1) for p in P], .0054, .0030, n=7, out=(.15 * s, -1, .2), root_w=.45, peak=.35, mat='brow')
        P = [sf(.020, 1.6345, .0045), sf(.040, 1.6405, .0058), A(.060, -.080, 1.6405), A(.078, -.076, 1.6370)]
        b = lock([p * A(s, 1, 1) for p in P], .0034, .0022, n=8, out=(.15 * s, -1, .2), peak=.35, uv_u=.25, mat='brow')
        a.tag = b.tag = 'brow'
        out += [a, b] if lod == 'h' else [a]
    return out


def beard_base(lod='h'):
    """Soft volume from sideburns, cheeks and chin under the beard locks; its upper edge is one smooth line."""
    sf = lambda x, z, off: head.surf_xz(np.array([[x, z]]))[0] - A(0, off, 0)
    top = [sf(0, 1.5295, .0012), sf(.015, 1.5305, .0012), sf(.028, 1.5385, .0012), sf(.043, 1.5455, .0012), sf(.058, 1.5555, .0012), sf(.069, 1.5725, .0010), sf(.0735, 1.5990, .0006)]
    low = [
        [(0, -.098, 1.495), (0, -.118, 1.43), (0, -.122, 1.36), (0, -.122, 1.285)],
        [(.014, -.097, 1.492), (.022, -.116, 1.43), (.022, -.120, 1.36), (.008, -.122, 1.290)],
        [(.028, -.090, 1.492), (.040, -.110, 1.43), (.038, -.114, 1.36), (.014, -.120, 1.300)],
        [(.042, -.078, 1.495), (.056, -.097, 1.437), (.052, -.104, 1.37), (.022, -.116, 1.310)],
        [(.056, -.060, 1.505), (.066, -.078, 1.450), (.060, -.092, 1.385), (.028, -.108, 1.325)],
        [(.067, -.042, 1.525), (.070, -.058, 1.47), (.062, -.078, 1.40), (.032, -.098, 1.34)],
        [(.074, -.022, 1.555), (.072, -.036, 1.50), (.063, -.060, 1.43), (.034, -.088, 1.36)],
    ]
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
    uv = np.stack([(31 + .03 + .94 * np.abs((U.ravel() * 5) % 2 - 1)) / NCOL, 1 - .08 - V.ravel() * .8], 1)
    CLUMPS[31] = dict(t=np.linspace(0, 1, 90), z=np.zeros(90), under=True, ring=None)
    col = np.tile((0, 0, 1, .6), (len(P), 1)).astype(float)
    col[::k, 3] = .35
    a = Piece(P, F, uv, 'hair', col, 'Head')
    a.tag = 'beard'
    return [a, a.mirrored()]


def beard_pieces(lod='h'):
    out = beard_base(lod)
    L = out.append
    n, tp = (12, 2) if lod == 'h' else (6, 1)
    fr = (0, -1, .10)

    def C(P, w, th, col, s=1, n_=None, tips=tp, **k):
        if lod == 'l':
            tips, w = 1, w * 1.08
        k.setdefault('ring', None)
        L(clump(P, w, th, col, n_ or n, tips, side=s, **k))
    C(P_(1, ('f', 0, 1.5265, .003), (0, -.110, 1.47), (0, -.122, 1.40), (0, -.128, 1.32), (0, -.127, 1.245)),
      .034, .014, 13, out=fr, under=True, wave=.003)
    for s in (1, -1):
        C(P_(s, ('f', .007, 1.5262, .002), (.013, -.113, 1.475), (.012, -.138, 1.385), (.024, -.135, 1.285), (.017, -.142, 1.185)),
          .025, .019, 14, s, n_=14 if lod == 'h' else 6, out=fr, wave=.006, freq=1.3, phase=.1, root=.25, peak=.45)
        C(P_(s, ('f', .022, 1.5300, .0015), (.040, -.106, 1.472), (.050, -.124, 1.388), (.037, -.128, 1.31), (.050, -.130, 1.232)),
          .025, .017, 15, s, out=(.3 * s, -1, .1), wave=.006, freq=1.4, phase=.9, root=.2, peak=.45)
        C(P_(s, ('f', .040, 1.5415, .0012), ('f', .048, 1.5250, .007), (.064, -.082, 1.465), (.074, -.090, 1.388), (.055, -.104, 1.322), (.062, -.104, 1.272)),
          .022, .015, 16, s, out=(.65 * s, -.8, .05), wave=.005, freq=1.3, phase=.4, root=.12, peak=.45)
        # cheeks: tufts that grow out of the sideburn and lie along the jaw
        C(P_(s, ('f', .0755, 1.6000, .0004), ('f', .0735, 1.5700, .0035), ('f', .066, 1.5470, .007), (.066, -.070, 1.492), (.068, -.078, 1.435), (.052, -.092, 1.385)),
          .0155, .0095, 17, s, out=(1 * s, -.55, 0), wave=.003, root=.1, peak=.4, line=.6)
        C(P_(s, ('f', .066, 1.5665, .0004), ('f', .052, 1.5450, .0045), (.048, -.084, 1.502), (.052, -.100, 1.452)),
          .0125, .0070, 18, s, n_=9 if lod == 'h' else 4, tips=min(tp, 2), out=(.5 * s, -1, 0), root=.1, peak=.45, line=.5)
        # moustache: two separate locks a side, sweeping down and out, tips turned up
        C(P_(s, ('f', .0012, 1.5518, .0030), (.017, -.0945, 1.5490), (.033, -.0925, 1.5370), (.047, -.0930, 1.5085), (.063, -.0970, 1.4890), (.079, -.0950, 1.4935), (.086, -.0920, 1.5060)),
          .0088, .0072, 19, s, n_=16 if lod == 'h' else 7, tips=1, out=(0, -1, .3), root=.6, peak=.22, bow=.05, line=.9)
        if lod == 'h':
            C(P_(s, ('f', .0045, 1.5478, .0034), (.017, -.0925, 1.5420), (.027, -.0920, 1.5260), (.033, -.0955, 1.5030), (.042, -.0985, 1.4870), (.052, -.0970, 1.4880)),
              .0052, .0048, 20, s, n_=11, tips=1, out=(0, -1, .2), root=.5, peak=.25, bow=.05, line=.9)
    for p in out:
        p.tag = 'mous' if getattr(p, 'col_id', 0) in (19, 20) else 'beard'
    return out


# ---------- weights for the physics chains ----------
CHAINS_OF = {8: 'Hair1', 9: 'Hair2', 3: ('Hair3', 'Hair4'), 4: ('Hair3', 'Hair4'), 6: ('Hair3', 'Hair4'), 21: ('Hair3', 'Hair4'),
             5: ('Hair5', 'Hair6'), 7: ('Hair5', 'Hair6'), 11: ('Hair5', 'Hair6'), 12: ('Hair5', 'Hair6')}


def _along(z, joints):
    """Head / bone 1..3 weights for heights z of a chain whose joints are at `joints` (top to tip)."""
    w = [_ss(joints[0] - .045, joints[0] + .015, z)]
    rest = 1 - w[0]
    for zj in joints[1:3]:
        k = 1 - _ss(zj - .030, zj + .030, z)
        w.append(rest * (1 - k))
        rest = rest * k
    w.append(rest)
    return w


def chain_weights(pieces, chains):
    """Give the hanging parts of hair and beard to the Hair1..6 / Beard chains (by height); the rest stays on Head."""
    for p in pieces:
        col = getattr(p, 'col_id', None)
        x, z = p.V[:, 0], p.V[:, 2]
        if p.tag == 'beard':
            names, pts = chains['Beard'][0], chains['Beard'][2]
            w = _along(z, [q[2] for q in pts])
            side = _ss(.048, .075, np.abs(x))           # sideburns stay with the head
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
def band_z(y):
    """Height of the hat's inner band (ellipse 21 x 24 cm at z 1.70, tilted back 8 deg)."""
    return 1.700 - (y - .006) * math.tan(math.radians(8))


def flatten_for_hat(pieces):
    """Press everything above the hat band close to the skull, so that no lock pierces the hat."""
    for p in pieces:
        V = p.V.copy()
        above = V[:, 2] - band_z(V[:, 1])
        k = _ss(-.030, -.004, above)
        for i in np.nonzero(k > 0)[0]:
            d = V[i] - H
            r = np.linalg.norm(d)
            d /= r
            hit = TREE.ray_cast(Vector(H + d * .4), Vector(-d))
            if hit[0] is None: continue
            rs = np.linalg.norm(np.array(hit[0]) - H)
            extra = max(r - rs, 0)
            target = rs + min(extra, .0035 + extra * .12)
            if r > target:
                V[i] = H + d * (r + (target - r) * k[i])
        # stay inside the band's ellipse from just below it upwards
        e = np.sqrt((V[:, 0] / .1010) ** 2 + ((V[:, 1] - .006) / .1160) ** 2)
        k2 = _ss(-.022, -.002, V[:, 2] - band_z(V[:, 1]))
        f = 1 + (1 / np.maximum(e, 1) - 1) * k2
        V[:, 0] *= f
        V[:, 1] = .006 + (V[:, 1] - .006) * f
        p.V = V
    return pieces
