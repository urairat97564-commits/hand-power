"""Character 4's outfit (`fit4`), after the "Genius Mage Girl" sheet, on the child skeleton (see mage.py):
black tights, a white dress with a lilac hem showing in the coat's front opening, a long royal-blue coat (closed over the
chest with two rows of gold buttons, opening below the belt, white and gold trim on every edge, little white stars near
the back hem), a short blue shoulder cape with white trim, blue sleeves with folded white cuffs, a blue-and-white striped
scarf with two hanging tails, a brown belt with a gold buckle and a pouch, brown knee boots with a folded cuff and straps.
outfit(B, J, CH, lod) -> list of mesh.Piece. texture(pieces, n) paints the fabrics into one atlas (material `fit_cloth`).
Reuses character 0's kit (fit2.Kit, piece, skirt weights, ellipsoid ...)."""
import math
import numpy as np
from mathutils import Vector
import mesh
import fit2
from fit2 import Kit, piece, grid, orient_out, axis_of, ellipsoid, roty, rotx, ss, _uv_local

A = lambda *v: np.array(v, float)
# linear colours
MATS = dict(fit_blue=('cloth', (.025, .093, .55)), fit_white=('cloth', (.85, .87, .97)), fit_lilac=('cloth', (.51, .55, .87)),
            fit_inner=('cloth', (.10, .20, .62)), fit_tights=('cloth', (.012, .011, .025)), fit_gold=('metal', (.83, .56, .16)),
            fit_gem=('gem', (.05, .55, .95)), fit_leather=('cloth', (.17, .065, .022)), fit_leather2=('cloth', (.33, .15, .055)),
            fit_sblue=('cloth', (.05, .20, .74)), fit_swhite=('cloth', (.86, .90, 1.0)), fit_star=('cloth', (.90, .93, 1.0)),
            fit_sole=('cloth', (.05, .025, .012)), fit_navy=('cloth', (.010, .024, .16)))
BOOT_TOP = .340
WAIST = .752


def _rings(k, zs, angs, off, flare, z_top, ky=.92, rmin=None):
    """Rows of points round the body: row i at height zs[i], angles angs[i] (deg, 0 front, + her left)."""
    r_max = max(k.outer(a, z_top) for a in (0, 45, 90, 135, 180)) + off
    V = np.zeros((len(zs), len(angs[0]), 3))
    for i, z in enumerate(zs):
        for j, a in enumerate(angs[i]):
            r_top = (k.outer(a, z_top) + off) * .6 + r_max * .4        # snug at the belt, rounder below it
            r = max(k.outer(a, z) + off, r_top + (z_top - z) * flare, rmin or 0)
            rr = r * (ky + (1 - ky) * abs(math.sin(math.radians(a))))
            V[i, j] = (math.sin(math.radians(a)) * rr, -math.cos(math.radians(a)) * rr, z)
    return V


def _shell(V, th=.004, close_rows=(), close_cols=()):
    """Outer grid V (rows x cols x 3, open) -> two-layer cloth: outer, inner (pushed in), edge strips on the given sides.
    -> VV, FF, outer mask, edge mask, row / col index per point."""
    rows, na = V.shape[:2]
    V = V.reshape(-1, 3)
    Fo = orient_out(V, grid(V, rows, na, loop=False), axis_of)
    rad = V * (1, 1, 0); rad /= np.maximum(np.linalg.norm(rad, axis=1, keepdims=True), 1e-9)
    Vi = V - rad * th
    N = len(V)
    Fi = Fo[:, ::-1] + N
    idx = lambda i, j: i * na + j
    E = []
    for i in close_rows:
        for j in range(na - 1):
            a0, a1 = idx(i, j), idx(i, j + 1)
            E += [(a0, a1, a1 + N), (a0, a1 + N, a0 + N)]
    for j in close_cols:
        for i in range(rows - 1):
            a0, a1 = idx(i, j), idx(i + 1, j)
            E += [(a0, a1, a1 + N), (a0, a1 + N, a0 + N)]
    VV = np.concatenate([V, Vi])
    FF = np.concatenate([Fo, Fi] + ([orient_out(VV, np.array(E), axis_of)] if E else []))
    outer = np.arange(len(FF)) < len(Fo)
    edge = np.arange(len(FF)) >= len(Fo) + len(Fi)
    ri = np.concatenate([np.repeat(np.arange(rows), na)] * 2)
    ci = np.concatenate([np.tile(np.arange(na), rows)] * 2)
    return VV, FF, outer, edge, ri, ci


# ---------- pieces ----------
def tights(k):
    """The body's legs, black, from inside the boots to under the dress."""
    B = k.B
    keep = (B.V[:, 2] < .64) & (B.V[:, 2] > BOOT_TOP - .05)
    F = B.F[keep[B.F].all(1)]
    used = np.unique(F)
    remap = -np.ones(len(B.V), int); remap[used] = np.arange(len(used))
    W = B.mesh_weights()
    q = piece(B.V[used], remap[F], 'fit_tights', {n: W[used, j] for j, n in enumerate(k.names) if W[used, j].any()}, .8)
    q.axis = 'legs'
    return q


def dress(k):
    """White dress with a lilac frilled hem, to the knee; only its front shows in the coat's opening."""
    na = 36 if k.hi else 14
    th = np.linspace(0, 360, na, endpoint=False)
    zs = np.linspace(WAIST - .010, .420, 8 if k.hi else 4)
    V = _rings(k, zs, [th] * len(zs), .004, .30, WAIST - .010).reshape(-1, 3)     # always inside the coat skirt
    V[-na:, 2] += .008 * np.cos(np.radians(th) * 12)
    n = len(zs)
    for i in range(n):                                       # pleats, deeper at the hem
        row = V[i * na:(i + 1) * na]
        rad = row * (1, 1, 0); rad /= np.linalg.norm(rad, axis=1, keepdims=True)
        row += rad * (.004 * (i / (n - 1)) ** 1.3 * np.cos(np.radians(th) * 12))[:, None]
    F = orient_out(V, grid(V, n, na), axis_of)
    i_of = np.repeat(np.arange(n), na)[F].min(1)
    zf = V[F, 2].min(1)
    mat = np.where(zf < .515, 'fit_navy', np.where(zf < .545, 'fit_lilac', 'fit_white')).tolist()
    return piece(V, F, mat, k.wskirt(V, WAIST))


def coat_top(k):
    """The coat over the chest: blue, closed, a white placket down the front edged with gold, two rows of gold buttons."""
    na = 36 if k.hi else 16
    zs = np.linspace(WAIST - .02, 1.040, 14 if k.hi else 6)
    th = np.linspace(0, 360, na, endpoint=False)
    V = np.array([[0, 0, z] + A(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0) * (k.inner(a, z) + .010) for z in zs for a in th])
    F = orient_out(V, grid(V, len(zs), na), axis_of)
    ang = np.abs((np.degrees(np.arctan2(V[F, 0], -V[F, 1])) + 180) % 360 - 180)
    mx, mn = ang.max(1), ang.min(1)
    white = mx <= 7
    gold = (mn < 9) & (mx > 6)
    back_seam = (mn < 180) & (mx > 176)
    mat = np.where(gold, 'fit_gold', 'fit_blue')
    out = [piece(V, F, mat.tolist(), k.wbody(V, 'torso'))]
    # gold buttons, two rows
    n1, n2 = (10, 5) if k.hi else (6, 3)
    for z in (.82, .88, .94):
        for s in (1, -1):
            a = s * 17
            r = k.inner(a, z) + .0125
            c = A(math.sin(math.radians(a)) * r, -math.cos(math.radians(a)) * r, z)
            Vb, Fb = ellipsoid(c, A(.0085, .0045, .0085), n1, n2)
            out.append(piece(Vb, Fb, 'fit_gold', k.wbody(Vb, 'torso'), .5))
    return out


def coat_skirt(k):
    """Long coat skirt from the belt to mid-shin: closed at the back and sides, opening at the front in an upside-down V,
    two layers (blue out, lighter blue lining in), a white band and gold line along the front edges and the hem."""
    na = 52 if k.hi else 20
    rows = 14 if k.hi else 6
    zs = np.linspace(WAIST, .345, rows)
    opn = lambda u: 6 + 34 * u ** 1.15                       # half-opening at the front, deg
    angs = [np.linspace(opn(u), 360 - opn(u), na) for u in np.linspace(0, 1, rows)]
    V = _rings(k, zs, angs, .020, .40, WAIST)
    # the hem: a little longer at the back, soft waves; long folds deeper towards the hem
    for i in range(rows):
        u = i / (rows - 1)
        a = np.radians(angs[i])
        rad = V[i] * (1, 1, 0); rad /= np.linalg.norm(rad, axis=1, keepdims=True)
        V[i] += rad * (.011 * u ** 1.4 * np.cos(a * 8 + .6))[:, None]
        V[i, :, 2] -= .025 * u * (1 - np.cos(a)) / 2
    G = V.copy()
    VV, FF, outer, edge, ri, ci = _shell(V, .004, close_rows=(rows - 1,), close_cols=(0, na - 1))
    fi, fj, fjx = ri[FF].min(1), ci[FF].min(1), ci[FF].max(1)
    pip = (fi >= rows - 2) | (fj < 1) | (fjx > na - 2)                 # gold piping on the hem and the front edges
    navy = (fi >= rows - 5) & (fi < rows - 2)                          # a dark band above the hem
    gline = (fi == rows - 6)                                           # with a gold line over it
    mat = np.where(edge | (pip & outer), 'fit_gold', np.where(outer & navy, 'fit_navy', np.where(outer & gline, 'fit_gold', np.where(outer, 'fit_blue', 'fit_inner'))))
    out = [piece(VV, FF, mat.tolist(), k.wskirt(VV, WAIST))]
    # small white four-pointed stars scattered near the back and side hem
    SV, SF = [], []
    rng = np.random.default_rng(4)
    spots = [(.86 + .03 * ((q * 7) % 3 - 1), a) for q, a in enumerate(range(48, 320, 17))]
    for u, a in spots:
        fi_ = u * (rows - 1)
        i0 = int(fi_); i1 = min(i0 + 1, rows - 1)
        fj_ = np.interp(a, angs[i0], np.arange(na))
        j0 = int(fj_); j1 = min(j0 + 1, na - 1)
        p = G[i0, j0] * (1 - fi_ + i0) + G[i1, j0] * (fi_ - i0)
        t1 = G[i0, j1] - G[i0, max(j0 - 1, 0)]; t1 /= np.linalg.norm(t1)
        t2 = G[i1, j0] - G[max(i0 - 1, 0), j0] if i1 != i0 else G[i0, j0] - G[i0 - 1, j0]; t2 /= np.linalg.norm(t2)
        n = np.cross(t1, t2); n /= np.linalg.norm(n)
        if n @ (p * (1, 1, 0)) < 0: n = -n
        t2 = np.cross(n, t1)
        big = .006 + .003 * rng.random()
        base = len(SV)
        SV.append(p + n * .0030)
        for q in range(8):
            ang = q * math.pi / 4
            r = big * (1 if q % 2 == 0 else .75)
            SV.append(p + n * .0030 + (t1 * math.cos(ang) + t2 * math.sin(ang)) * r)
        SF += [(base, base + 1 + q, base + 1 + (q + 1) % 8) for q in range(8)]
    SV, SF = np.array(SV), orient_out(np.array(SV), np.array(SF), axis_of)
    out.append(piece(SV, SF, 'fit_gold', k.wskirt(SV, WAIST), .15))
    return out


def shoulder_cape(k):
    """Short blue shoulder cape to the upper arm, open at the front under the scarf, white band and gold line at the hem."""
    na, rows = (52, 8) if k.hi else (20, 4)
    th = np.linspace(16, 344, na)
    zs = np.linspace(1.020, .880, rows)
    V = np.zeros((rows, na, 3))
    for i, z in enumerate(zs):
        u = i / (rows - 1)
        for j, a in enumerate(th):
            sa = abs(math.sin(math.radians(a)))
            r = min(k.inner(a, zs[0]) + .024, .17) + u ** .85 * (.036 + .070 * sa) + .010 * math.sin(math.pi * min(1, u * 1.1))
            zz = z - (.006 * (.5 + .5 * math.cos(math.radians(a) * 7)) if i == rows - 1 else 0)
            V[i, j] = (math.sin(math.radians(a)) * r, -math.cos(math.radians(a)) * r, zz)
    VV, FF, outer, edge, ri, ci = _shell(V, .003, close_rows=(rows - 1,), close_cols=(0, na - 1))
    fi, fj, fjx = ri[FF].min(1), ci[FF].min(1), ci[FF].max(1)
    band = (fi >= rows - 2) | (fj < 1) | (fjx > na - 2)
    gline = (fi == rows - 3)
    mat = np.where(edge | ((fi >= rows - 2) | (fj < 1) | (fjx > na - 2)) & outer, 'fit_gold', np.where(outer, 'fit_blue', 'fit_inner'))
    return piece(VV, FF, mat.tolist(), k.wbody(VV))


def sleeves(k):
    """Blue sleeves, a little wider at the wrist, with a folded white cuff edged in gold and a gold button."""
    out = []
    nr, nl = (16, 10) if k.hi else (8, 5)
    for s, side in ((1, 'L'), (-1, 'R')):
        M = A(s, 1, 1)
        p0, p1, p2 = k.J['UpperArm'] * M, k.J['LowerArm'] * M, k.J['Hand'] * M
        ax = p2 - p0
        L = np.linalg.norm(ax); ax /= L
        up = np.cross(ax, A(0, 1, 0)); up /= np.linalg.norm(up)
        fw = np.cross(up, ax)
        t = np.linspace(-.02, .98, nl)
        prof = np.interp(t, [-.02, .35, .55, .80, .98], [.044, .041, .041, .046, .050])
        V = []
        for ti, r in zip(t, prof):
            c = p0 + ax * L * ti
            for b in np.linspace(0, 2 * np.pi, nr, endpoint=False):
                d = up * math.cos(b) + fw * math.sin(b)
                fold = 1 + .05 * math.cos(5 * b + .5) * ss(.45, .9, ti)
                V.append(c + d * r * fold)
        V = np.array(V)
        cen = lambda c: p0 + np.clip(((c - p0) @ ax), 0, None)[:, None] * ax
        Fo = orient_out(V, grid(V, nl, nr), cen)
        ti_of = np.repeat(t, nr)
        mat = ['fit_blue'] * len(Fo)
        W = k.wbody(V, 'arm' + side)
        out.append(piece(V, Fo, mat, W))
        out[-1].axis = (p0, ax)
        # folded cuff: a short wide ring at the wrist, white with gold edges
        tc = np.linspace(.80, 1.01, 6 if k.hi else 3)
        pc = np.interp(tc, [.80, .84, .97, 1.01], [.050, .060, .064, .058])
        Vc = np.array([p0 + ax * L * ti + (up * math.cos(b) + fw * math.sin(b)) * r for ti, r in zip(tc, pc) for b in np.linspace(0, 2 * np.pi, nr, endpoint=False)])
        Fc = orient_out(Vc, grid(Vc, len(tc), nr), cen)
        Vb = Vc - (Vc - cen(Vc)) / np.linalg.norm(Vc - cen(Vc), axis=1, keepdims=True) * .002
        Vc2 = np.concatenate([Vc, Vb])
        Fc2 = np.concatenate([Fc, Fc[:, ::-1] + len(Vc)])
        ring = np.concatenate([np.repeat(np.arange(len(tc)), nr)] * 2)[Fc2].min(1)
        cm = np.where((ring == 0) | (ring == len(tc) - 2), 'fit_gold', 'fit_blue').tolist()
        out.append(piece(Vc2, Fc2, cm, k.wbody(Vc2, 'arm' + side), .6))
        out[-1].axis = (p0, ax)
        # a gold button on the cuff's outer side
        c = p0 + ax * L * .90 + up * .066
        Vg, Fg = ellipsoid(c, A(.007, .007, .007), 8 if k.hi else 5, 4 if k.hi else 3)
        out.append(piece(Vg, Fg, 'fit_gold', k.wbody(Vg, 'arm' + side), .4))
    return out


def _stripes(n_along, period, first_white=False):
    """Material per segment index along a scarf: blue and white bands."""
    return ['fit_swhite' if ((i // period) % 2 == 0) == first_white else 'fit_sblue' for i in range(n_along)]


def _torus(c, Rx, Ry, tube, zk, nu, nv, front_drop=0.0, wob=.05, seed=0.0):
    V = []
    for u in np.linspace(0, 2 * np.pi, nu, endpoint=False):
        front = max(0, math.cos(u))
        R = A(Rx * math.sin(u), -(Ry + .008 * front) * math.cos(u), -front_drop * front)
        Rd = R * (1, 1, 0) / np.linalg.norm(R * (1, 1, 0))
        for v in np.linspace(0, 2 * np.pi, nv, endpoint=False):
            tr = tube * (1 + .12 * front) * (1 + wob * math.sin(5 * u + seed) * math.cos(v))
            V.append(c + R + Rd * (math.cos(v) * tr * 1.05) + A(0, 0, math.sin(v) * tr * zk))
    V = np.array(V)
    F = grid(V, nu, nv)
    mid = (Rx + Ry) / 2
    F = orient_out(V, F, lambda q: c + (q - c) * (1, 1, 0) / np.maximum(np.linalg.norm((q - c) * (1, 1, 0), axis=1, keepdims=True), 1e-9) * mid)
    return V, F


def scarf(k, front=None):
    """Chunky blue-and-white striped scarf: two thick rolls wrapped round the neck up to the chin, one long wide tail
    hanging down her left side to the hip with a white fringe. Stripes are whole faces in two flat materials."""
    out = []
    nu, nv = (40, 10) if k.hi else (14, 5)
    nz = k.J['Neck'][2]
    cy = k.J['Neck'][1] + .004
    W0 = None
    for (dz, Rx, Ry, tube, zk, drop, per, seed) in ((-.012, .080, .074, .037, 1.0, .012, 2, .4), (.022, .068, .062, .030, .92, .020, 2, 1.9)):
        c = A(0, cy, nz + dz)
        V, F = _torus(c, Rx, Ry, tube, zk, nu, nv, drop, seed=seed)
        seg = np.repeat(np.arange(nu), nv)[F].min(1)
        period = per if k.hi else 1
        mat = ['fit_swhite' if (i // period) % 2 == 0 else 'fit_sblue' for i in seg]
        W = k.wbody(V, 'torso')
        up = ss(nz - .02, nz + .04, V[:, 2])
        for n in list(W): W[n] = W[n] * (1 - .6 * up)
        W['Neck'] = W.get('Neck', 0) + .6 * up
        out.append(piece(V, F, mat, W, .6))
    # the tail: leaves the lower roll at the front of her left shoulder, a wide soft ribbon down to the hip
    n = 24 if k.hi else 10
    t = np.linspace(0, 1, n)
    root_a = math.radians(38)
    root = A(0, cy, nz - .012) + A(math.sin(root_a) * .080, -math.cos(root_a) * .090, -.030)
    L = root[2] - .690
    spine = []
    for ti in t:
        z = root[2] - L * ti
        x = root[0] + .008 * math.sin(ti * math.pi * 1.5) + .018 * ti
        y_body = front(x, z) - .012 if front else -(k.inner(24, min(max(z, .70), 1.03)) + .09)   # lies on the cape, coat and belt
        k0 = ss(0, .22, ti)                                  # from the roll's front into the hanging line
        y = min(root[1] * (1 - k0) + y_body * k0, y_body)
        if spine: y = min(y, spine[-1][1] + .0045)            # cloth hangs: it comes back to the body only slowly
        spine.append(A(x, y, z))
    spine = np.array(spine)
    Vt = []
    for i, p in enumerate(spine):
        w = .036 * (1 + .15 * ss(0, .25, t[i]))
        tw = .2 * math.sin(t[i] * math.pi)
        e = A(math.cos(tw), math.sin(tw) * .4, 0)
        for dx, dy in ((-w, 0), (w, 0), (w, .010), (-w, .010)):
            Vt.append(p + e * dx + A(0, dy, 0) + A(0, 0, 0))
    Vt = np.array(Vt)
    Ft = grid(Vt, n, 4)
    end = len(Vt) - 4
    Ft = np.concatenate([Ft, [(end, end + 1, end + 2), (end, end + 2, end + 3)]])
    cen = np.repeat(spine + A(0, .005, 0), 4, 0)
    fn = np.cross(Vt[Ft[:, 1]] - Vt[Ft[:, 0]], Vt[Ft[:, 2]] - Vt[Ft[:, 0]])
    flip = (fn * (Vt[Ft].mean(1) - cen[Ft[:, 0]])).sum(1) < 0
    Ft[flip] = Ft[flip][:, ::-1]
    si = np.concatenate([np.repeat(np.arange(n), 4)[Ft[:-2]].min(1), [n - 1, n - 1]])
    per = 3 if k.hi else 2
    tm = ['fit_swhite' if (i // per) % 2 == 0 else 'fit_sblue' for i in si]
    out.append(piece(Vt, Ft, tm, k.wbody(Vt, 'torso'), .6))
    if k.hi:                                                  # fringe
        p = spine[-1]
        FV, FFr = [], []
        for q in np.linspace(-.034, .034, 8):
            b = len(FV)
            FV += [p + A(q - .004, .003, 0), p + A(q + .004, .003, 0), p + A(q * 1.08, .005, -.026)]
            FFr += [(b, b + 1, b + 2), (b, b + 2, b + 1)]
        FV = np.array(FV)
        out.append(piece(FV, np.array(FFr), 'fit_swhite', k.wbody(FV, 'torso'), .3))
    return out


def belt(k):
    """Brown leather belt at the waist with a square gold buckle and blue gem, a pouch on her right hip."""
    out = []
    na = 48 if k.hi else 20
    zs = (WAIST - .016, WAIST - .014, WAIST + .012, WAIST + .014)
    Vb = []
    for j, z in enumerate(zs):
        for a in np.linspace(0, 360, na, endpoint=False):
            r = (k.outer(a, WAIST) + .020) * .6 + (max(k.outer(b, WAIST) for b in (0, 45, 90, 135, 180)) + .020) * .4 + (.0085 if j in (1, 2) else .0045)
            Vb.append(A(math.sin(math.radians(a)) * r, -math.cos(math.radians(a)) * r, z))
    Vb = np.array(Vb)
    Fb = orient_out(Vb, grid(Vb, len(zs), na), axis_of)
    out.append(piece(Vb, Fb, 'fit_leather', k.wbody(Vb, 'torso')))
    y0 = -((k.outer(0, WAIST) + .020) * .6 + (max(k.outer(b, WAIST) for b in (0, 45, 90, 135, 180)) + .020) * .4 + .010)
    n1, n2 = (12, 6) if k.hi else (6, 3)
    # buckle: a six-sided gold frame with a blue gem
    c = A(0, y0, WAIST - .001)
    Vg, Fg = ellipsoid(c, A(.026, .007, .022), 6, n2 if k.hi else 3, rotx(math.pi / 2) @ np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]]) if False else np.eye(3))
    out.append(piece(Vg, Fg, 'fit_gold', k.wbody(Vg, 'torso')))
    Vg, Fg = ellipsoid(c + A(0, -.006, 0), A(.013, .006, .012), n1, n2)
    out.append(piece(Vg, Fg, 'fit_gem', k.wbody(Vg, 'torso'), .5))
    # pouch on her right hip: a rounded box with a flap and a gold clasp
    a = -100
    r = k.outer(a, WAIST - .06) + .030
    pc = A(math.sin(math.radians(a)) * r, -math.cos(math.radians(a)) * r + .010, WAIST - .062)
    rot = np.array([[math.cos(math.radians(a + 90)), -math.sin(math.radians(a + 90)), 0], [math.sin(math.radians(a + 90)), math.cos(math.radians(a + 90)), 0], [0, 0, 1]])
    Vp, Fp = ellipsoid(pc, A(.040, .018, .036), n1, n2, rot)
    Vp = pc + (Vp - pc) * (1, 1, 1)
    d = Vp - pc
    Vp = pc + np.sign(d) * np.abs(d) ** 1 * 1.0                        # keep the ellipsoid, it reads as a soft leather bag
    out.append(piece(Vp, Fp, 'fit_leather2', k.wskirt(Vp, WAIST) if False else k.wbody(Vp, 'torso')))
    Vf, Ff = ellipsoid(pc + A(0, 0, .022) + rot @ A(0, -.004, 0), A(.042, .021, .014), n1, n2, rot)
    out.append(piece(Vf, Ff, 'fit_leather', k.wbody(Vf, 'torso')))
    Vc, Fc = ellipsoid(pc + A(0, 0, .010) + rot @ A(0, -.020, 0), A(.007, .004, .007), 8, 4, rot)
    out.append(piece(Vc, Fc, 'fit_gold', k.wbody(Vc, 'torso'), .4))
    return out


def boots(k):
    """Brown knee boots: an offset of the legs below the top, darker soles, a wide folded cuff in lighter leather,
    two straps with gold buckles round the ankle and shin."""
    B = k.B
    top = BOOT_TOP
    keep = B.V[:, 2] < top
    F = B.F[keep[B.F].all(1)]
    used = np.unique(F)
    remap = -np.ones(len(B.V), int); remap[used] = np.arange(len(used))
    N = mesh.normals(B.V, B.F)[used]
    V = B.V[used] + N * .0065
    V[:, 2] = np.maximum(V[:, 2], 0.0)
    F = remap[F]
    zf = V[F, 2].max(1)
    mat = np.where(zf < .012, 'fit_sole', 'fit_leather').tolist()
    W = B.mesh_weights()
    Wd = {n: W[used, j] for j, n in enumerate(k.names) if W[used, j].any()}
    out = [piece(V, F, mat, Wd)]
    out[0].axis = 'legs'
    na = 28 if k.hi else 12
    n1, n2 = (8, 4) if k.hi else (5, 3)

    def band(x0, zlo, zhi, extra, mat, side, flare=0.0):
        zs = (zlo, zlo + .003, zhi - .003, zhi)
        Vc = []
        for j, z in enumerate(zs):
            for a in np.linspace(0, 2 * np.pi, na, endpoint=False):
                d = Vector((math.sin(a), -math.cos(a), 0))
                o = Vector((x0, .008, z)) + d * .2
                hit = B.tree.ray_cast(o, -d, .2)
                r = (.2 - hit[3]) if hit[0] is not None else .04
                r += (extra + flare * j / 3) if j in (1, 2) else extra - .003
                Vc.append(A(x0 + math.sin(a) * r, .008 - math.cos(a) * r, z))
        Vc = np.array(Vc)
        Fc = orient_out(Vc, mesh.grid_faces(len(zs), na, loop=True), lambda q: np.stack([np.full(len(q), x0), np.full(len(q), .008), q[:, 2]], 1))
        return piece(Vc, Fc, mat, k.wbody(Vc, 'leg' + side))
    for s, side in ((1, 'L'), (-1, 'R')):
        x0 = k.J['LowerLeg'][0] * s
        out.append(band(x0, top - .058, top + .010, .0135, 'fit_leather2', side, flare=.006))      # folded cuff
        for z in (top - .150, top - .235):
            out.append(band(x0, z - .009, z + .009, .0105, 'fit_leather', side))
            hit = B.tree.ray_cast(Vector((x0 + s * .030, -.2, z)), Vector((0, 1, 0)), .3)
            yf = hit[0][1] - .012 if hit[0] is not None else -.05
            Vg, Fg = ellipsoid(A(x0 + s * .028, yf, z), A(.008, .004, .009), n1, n2)
            out.append(piece(Vg, Fg, 'fit_gold', k.wbody(Vg, 'leg' + side), .4))
    return out


def outfit(B, J, CH, lod='h'):
    k = Kit(B, J, CH, lod)
    P = [tights(k), dress(k)] + coat_top(k) + coat_skirt(k) + [shoulder_cape(k)] + sleeves(k) + belt(k) + boots(k)
    from mathutils.bvhtree import BVHTree
    V, F = mesh.merge(P)[:2]
    tree = BVHTree.FromPolygons(V.tolist(), F.tolist())

    def front(x, z):
        hit = tree.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))
        return hit[0][1] if hit[0] is not None else -.10
    return P + scarf(k, front)


# ---------- painted cloth ----------
CLOTH = ['fit_blue', 'fit_inner', 'fit_white', 'fit_lilac', 'fit_leather', 'fit_leather2', 'fit_tights', 'fit_navy']
CELL = {m: (i % 4, i // 4) for i, m in enumerate(CLOTH)}      # 4 x 2 cells (the scarf stripes are flat colours)


def split_by_cell(p):
    """Give every fabric its own copy of the points it shares with another fabric, so a face never spans two atlas cells."""
    key = np.array([CLOTH.index(m) if m in CELL else -1 for m in p.mat])
    pairs = np.stack([p.F.ravel(), np.repeat(key, 3)], 1)
    uniq, inv = np.unique(pairs, axis=0, return_inverse=True)
    if len(uniq) == len(p.V): return
    src = uniq[:, 0]
    p.F = inv.reshape(-1, 3)
    p.V, p.uv, p.col = p.V[src], p.uv[src], p.col[src]
    if p.N is not None: p.N = p.N[src]
    p.W = {n: np.broadcast_to(np.asarray(w, float), (len(src) and len(p.col) and int(src.max()) + 1,))[src] if np.ndim(w) == 0 else np.asarray(w, float)[src] for n, w in p.W.items()}


def texture(pieces, n=1024):
    cw, ch = n // 4, n // 2
    img = np.zeros((n, n, 3))
    yy, xx = np.mgrid[0:ch, 0:cw]
    U, Vv = (xx + .5) / cw, 1 - (yy + .5) / ch
    def lerp(a, b, t): return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * np.asarray(t)[..., None]
    fold = .5 + .5 * np.cos(U * 2 * np.pi * 8)
    twill = .5 + .5 * np.sin((U * 90 + Vv * 60) * 2 * np.pi)
    grain = np.random.default_rng(7).random((ch, cw))
    t = {}
    t['fit_blue'] = lerp(lerp((62, 112, 222), (36, 70, 180), Vv), (30, 56, 150), .22 * fold * Vv + .30 * np.clip((Vv - .9) / .1, 0, 1))
    t['fit_blue'] = lerp(t['fit_blue'], (78, 128, 232), .06 * twill)
    t['fit_inner'] = lerp((118, 160, 236), (86, 128, 220), Vv)
    t['fit_white'] = lerp(lerp((246, 247, 255), (222, 226, 248), Vv), (196, 204, 240), .30 * fold ** 2 * (.3 + .7 * Vv))
    t['fit_lilac'] = lerp(lerp((214, 216, 252), (176, 182, 238), Vv), (230, 232, 255), .4 * np.clip(1 - Vv * 3, 0, 1))
    t['fit_leather'] = lerp(lerp((134, 80, 46), (96, 54, 30), Vv), (70, 38, 20), .25 * grain)
    t['fit_leather'] = lerp(t['fit_leather'], (160, 104, 60), .45 * np.clip(np.cos(U * 2 * np.pi), 0, 1) ** 6)
    t['fit_leather2'] = lerp(lerp((176, 118, 66), (138, 86, 46), Vv), (112, 66, 34), .2 * grain)
    t['fit_tights'] = lerp((40, 38, 58), (26, 24, 40), Vv)
    t['fit_tights'] = lerp(t['fit_tights'], (74, 72, 100), .35 * np.clip(np.cos(U * 2 * np.pi), 0, 1) ** 8)
    t['fit_navy'] = lerp(lerp((40, 56, 130), (24, 34, 96), Vv), (56, 74, 150), .35 * fold)
    for m, (cx, cy) in CELL.items():
        img[cy * ch:(cy + 1) * ch, cx * cw:(cx + 1) * cw] = t[m]
    for p in pieces:
        split_by_cell(p)
        mats = list(p.mat) if not isinstance(p.mat, str) else [p.mat] * len(p.F)
        cloth = [i for i, m in enumerate(mats) if m in CELL]
        if not cloth: continue
        u, v = _uv_local(p)
        reg = {}
        for i in cloth:
            for vi in p.F[i]: reg.setdefault(vi, mats[i])
        uv = np.zeros((len(p.V), 2))
        for vi in range(len(p.V)):
            m = reg.get(vi)
            if m is None: continue
            cx, cy = CELL[m]
            uv[vi] = ((cx + .02 + .96 * u[vi]) / 4, 1 - (cy + .02 + .96 * v[vi]) / 2)
        p.uv = uv
        p.mat = ['fit_cloth' if m in CELL else m for m in mats]
    return img[::-1]


def staff(lod='h'):
    """Her staff: character 0's gold staff (ring with four points round a long blue gem)."""
    return fit2.staff(lod)
