"""Character 0's outfit (`fit2`), after the Magic Girl sheet, on her child skeleton (see hat0.py):
white tights (the body itself), dark purple bodice with gold edges and a big blue brooch, white frilled skirt to above the
knee, open purple over-skirt with gold trim and pointed side tips, lilac puffed shoulders, wide purple bell sleeves with
white cuffs, a fluffy golden fur collar over the neck, a purple bow with a gem at the back, purple boots with gold cuffs.
outfit(B, J, CH, lod) -> list of mesh.Piece (materials by name, see MATS; weights from the body or the physics chains).
Flat colours per material for now (no texture maps)."""
import math
import numpy as np
from mathutils import Vector
import mesh

A = lambda *v: np.array(v, float)
# linear colours
MATS = dict(fit_white=('cloth', (.86, .85, .95)), fit_dark=('cloth', (.065, .032, .20)), fit_purple=('cloth', (.32, .18, .78)),
            fit_lilac=('cloth', (.62, .52, .95)), fit_inner=('cloth', (.50, .40, .86)), fit_gold=('metal', (.83, .56, .16)),
            fit_gem=('gem', (.05, .55, .95)), fit_fur=('cloth', (.96, .70, .22)), fit_fur_sh=('cloth', (.80, .50, .13)), fit_star=('cloth', (1.0, .80, .26)), fit_boot=('cloth', (.20, .11, .52)))


def ss(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Kit:
    def __init__(s, B, J, CH, lod):
        s.B, s.J, s.CH, s.lod = B, J, CH, lod
        s.names = B.bone_names()
        s.hi = lod == 'h'

    def wbody(s, P, region=None):
        W = s.B.weights(np.asarray(P, float), region=region)
        return {n: W[:, j] for j, n in enumerate(s.names) if W[:, j].any()}

    def wskirt(s, P, top_z):
        """Hips + Skirt1..8 chains by angle round the hips and by height (like the elder's robe)."""
        P = np.asarray(P, float)
        ang = np.degrees(np.arctan2(P[:, 0], -P[:, 1])) % 360        # 0 front, + her left
        # chain i (1 = front left, counter-clockwise from above) sits at 22.5 + 45 (i-1) deg measured from the front towards her left
        W = {'Hips': np.zeros(len(P))}
        for i in range(8):
            a = 22.5 + 45 * i
            d = np.abs((ang - a + 180) % 360 - 180)
            side = np.clip(1 - d / 45, 0, 1)
            names, parent, pts, axis = s.CH[f'Skirt{i + 1}']
            z = P[:, 2]
            zj = [p[2] for p in pts]
            head = ss(zj[0] - .02, zj[0] + .02, z)                     # above the chain's top: the hips
            rest = 1 - head
            # simple split of the hanging part between the three bones by height
            t = np.clip((zj[0] - z) / max(zj[0] - zj[3], 1e-6), 0, 1)
            w1, w2, w3 = np.clip(1 - np.abs(t - .17) / .34, 0, 1), np.clip(1 - np.abs(t - .5) / .34, 0, 1), np.clip(1 - np.abs(t - .83) / .34, 0, 1)
            tot = np.maximum(w1 + w2 + w3, 1e-9)
            W['Hips'] += head * side
            for n, w in zip(names, (w1, w2, w3)):
                W[n] = W.get(n, 0) + rest * side * w / tot
        return W

    def outer(s, th, z, cy=0.0, R0=.30):
        """Distance from the axis (0, cy, z) to the body's outer surface in direction th (deg, 0 front, + her left)."""
        a = math.radians(th)
        d = Vector((math.sin(a), -math.cos(a), 0))
        o = Vector((0, cy, z)) + d * R0
        hit = s.B.tree.ray_cast(o, -d, R0)
        return R0 - hit[3] if hit[0] is not None else 0.0

    def inner(s, th, z, cy=0.0):
        """Torso surface from the inside (arms are never hit)."""
        a = math.radians(th)
        d = Vector((math.sin(a), -math.cos(a), 0))
        hit = s.B.tree.ray_cast(Vector((0, cy, z)), d, .4)
        return hit[3] if hit[0] is not None else 0.0


def grid(V, n, m, loop=True):
    return mesh.grid_faces(n, m, loop=loop)


def piece(V, F, mat, W, line=1.0):
    V = np.asarray(V, float)
    F = np.asarray(F, int)
    if isinstance(W, dict) and len(W) > 4:                    # at most 4 bones per point, normalised (Unity skins 4)
        names = list(W)
        M = np.stack([np.broadcast_to(np.asarray(W[n], float), (len(V),)) for n in names], 1)
        cut = -np.sort(-M, 1)[:, 3:4]
        M = np.where(M >= np.maximum(cut, 1e-9), M, 0)
        for i in np.nonzero((M > 0).sum(1) > 4)[0]: M[i, np.argsort(-M[i])[4:]] = 0
        M /= np.maximum(M.sum(1, keepdims=True), 1e-9)
        W = {n: M[:, j] for j, n in enumerate(names) if M[:, j].any()}
    return mesh.Piece(V, F, None, mat, (0, 0, 0, line), W, mesh.normals(V, F))


def orient_out(V, F, centre_fn):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    c = V[F].mean(1)
    if (n * (c - centre_fn(c))).sum() < 0: F = F[:, ::-1]
    return F


def axis_of(c):
    return np.stack([np.zeros(len(c)), np.zeros(len(c)), c[:, 2]], 1)


# ---------- pieces ----------
def tights(k):
    """The body itself, white: only the legs between the boots and the skirt show (the rest is always covered)."""
    B = k.B
    keep = (B.V[:, 2] < .475) & (B.V[:, 2] > .225)
    F = B.F[keep[B.F].all(1)]
    used = np.unique(F)
    remap = -np.ones(len(B.V), int); remap[used] = np.arange(len(used))
    V = B.V[used]
    W = B.mesh_weights()
    Wd = {n: W[used, j] for j, n in enumerate(k.names) if W[used, j].any()}
    q = piece(V, remap[F], 'fit_white', Wd, .8)
    q.axis = 'legs'
    return q


def bodice(k):
    na = 36 if k.hi else 20
    zs = np.linspace(.700, 1.035, 18 if k.hi else 8)
    th = np.linspace(0, 360, na, endpoint=False)
    V = np.array([[0, 0, z] + A(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0) * (k.inner(a, z) + .007) for z in zs for a in th])
    F = orient_out(V, grid(V, len(zs), na), axis_of)
    zt = V[F, 2]
    ang = np.abs(np.degrees(np.arctan2(V[F, 0], -V[F, 1])))                  # 0 = front
    gold = (zt.max(1) < .722) | ((ang.min(1) < 21) & (ang.max(1) > 15) & (zt.max(1) < .95))   # edges stop under the scarf         # gold waist line and the vest's front edges
    white = ang.max(1) <= 17                                                    # the white panel down the front
    mat = np.where(gold, 'fit_gold', np.where(white, 'fit_white', 'fit_dark')).tolist()
    return piece(V, F, mat, k.wbody(V, 'torso'))


def skirt_rings(k, z_top, z_hem, off, flare, th, ky=.90, hem_wave=0.0, hem_n=12, rows=14):
    zs = np.linspace(z_top, z_hem, rows)
    r_top = max(k.outer(a, z_top) for a in (0, 45, 90, 135, 180)) + off
    R = []
    for i, z in enumerate(zs):
        for a in th:
            r = max(k.outer(a, z) + off, r_top + (z_top - z) * flare)
            R.append((a, z, r))
    V = []
    for a, z, r in R:
        rr = r * (ky + (1 - ky) * abs(math.sin(math.radians(a))))
        zz = z
        if hem_wave and z == z_hem:
            zz += hem_wave * math.cos(math.radians(a) * hem_n)
        V.append(A(math.sin(math.radians(a)) * rr, -math.cos(math.radians(a)) * rr, zz))
    return np.array(V), zs


def skirt(k):
    na = 56 if k.hi else 24
    th = np.linspace(0, 360, na, endpoint=False)
    V, zs = skirt_rings(k, .745, .430, .012, .42, th, hem_wave=.010, hem_n=14, rows=12 if k.hi else 6)
    n = len(zs)
    for i in range(n):                                       # soft pleats, deeper towards the hem
        row = V[i * na:(i + 1) * na]
        rad = row * (1, 1, 0)
        rad /= np.linalg.norm(rad, axis=1, keepdims=True)
        row += rad * (.007 * (i / (n - 1)) ** 1.3 * np.cos(np.radians(th) * 10 + .3))[:, None]
    # ruffled hem: the last rows wave in and out
    for i in range(n - 3, n):
        row = V[i * na:(i + 1) * na]
        rad = row * (1, 1, 0)
        rad /= np.linalg.norm(rad, axis=1, keepdims=True)
        row += rad * (.006 * (i - n + 4) / 3 * np.cos(np.radians(th) * 14))[:, None]
    F = orient_out(V, grid(V, n, na), axis_of)
    i_of = np.repeat(np.arange(n), na)[F].min(1)
    mat = np.where(i_of >= n - 2, 'fit_lilac', 'fit_white').tolist()     # the ruffled hem rows
    return piece(V, F, mat, k.wskirt(V, .745))


def overskirt(k):
    """Open at the front (|angle| < 34 deg), two layers (purple out, lilac in), gold trim on the hem and front edges,
    pointed tips at the front corners and the sides."""
    na = 64 if k.hi else 22
    th = np.linspace(34, 326, na)
    rows = 16 if k.hi else 7
    V, zs = skirt_rings(k, .752, .430, .026, .48, th, rows=rows)
    V = V.reshape(rows, na, 3)
    # hem: long, pointed at the front corners (+-40 deg) and at the sides (+-100), shorter at the back
    a = np.radians(th)
    # the sheet: front edges end about the knee, the sides fall to pointed tails near the ankles, the back a little shorter
    side = np.exp(-((np.abs((th + 180) % 360 - 180) - 96) / 16) ** 2)
    hem = .34 - .19 * np.clip((np.abs((th + 180) % 360 - 180) - 34) / 50, 0, 1) ** .8 - .07 * side + .05 * np.clip((np.abs((th + 180) % 360 - 180) - 130) / 50, 0, 1)
    top = .752
    for i in range(rows):
        u = i / (rows - 1)
        z = top + (hem - top) * u
        rad = V[i] * (1, 1, 0)
        r = np.linalg.norm(rad, axis=1)
        r_full = r + np.maximum(0, (zs[i] - z)) * .48            # the longer parts keep flaring
        V[i, :, :2] = rad[:, :2] / r[:, None] * r_full[:, None]
        V[i, :, 2] = z
    for i in range(rows):                                    # long soft folds, deeper towards the hem
        rad = V[i] * (1, 1, 0)
        rad /= np.linalg.norm(rad, axis=1, keepdims=True)
        V[i] += rad * (.010 * (i / (rows - 1)) ** 1.4 * np.cos(np.radians(th) * 7 + .8))[:, None]
    G = V.copy()                                             # outer grid, for the gold stars below
    V = V.reshape(-1, 3)
    Fo = orient_out(V, grid(V, rows, na, loop=False), axis_of)
    Vi = V.copy()
    rad = Vi * (1, 1, 0); rad /= np.linalg.norm(rad, axis=1, keepdims=True)
    Vi -= rad * .004
    Fi = Fo[:, ::-1] + len(V)
    # close the edges (front edges and hem) with a strip
    E = []
    N = len(V)
    idx = lambda i, j: i * na + j
    for j in range(na - 1):                                  # hem
        a0, a1 = idx(rows - 1, j), idx(rows - 1, j + 1)
        E += [(a0, a1, a1 + N), (a0, a1 + N, a0 + N)]
    for i in range(rows - 1):                                # the two front edges
        for j in (0, na - 1):
            a0, a1 = idx(i, j), idx(i + 1, j)
            E += [(a0, a1 + N, a1), (a0, a0 + N, a1 + N)] if j == 0 else [(a0, a1, a1 + N), (a0, a1 + N, a0 + N)]
    VV = np.concatenate([V, Vi])
    FF = np.concatenate([Fo, Fi, np.array(E)])
    c = VV[FF].mean(1)
    i_of = np.concatenate([np.repeat(np.arange(rows), na)] * 2)
    j_of = np.concatenate([np.tile(np.arange(na), rows)] * 2)
    fi, fj, fjx = i_of[FF].min(1), j_of[FF].min(1), j_of[FF].max(1)
    edge = (fi >= rows - 2) | (fj < 1) | (fjx > na - 2)
    outer = np.arange(len(FF)) < len(Fo)
    mat = np.where(edge, 'fit_gold', np.where(outer, 'fit_purple', 'fit_inner'))
    mat[len(Fo) + len(Fi):] = 'fit_gold'
    out = [piece(VV, FF, mat.tolist(), k.wskirt(VV, .752))]
    # gold four-pointed stars with small diagonal points, spread over the panels (the sheet's motifs)
    SV, SF = [], []
    for u, a in ((.48, 62), (.70, 80), (.52, 128), (.78, 150), (.50, 180), (.78, 210), (.52, 232), (.70, 280), (.48, 298), (.30, 100), (.30, 260)):
        fi = u * (rows - 1)
        fj = np.interp(a, th, np.arange(na))
        i0, j0 = int(fi), int(fj)
        i1, j1 = min(i0 + 1, rows - 1), min(j0 + 1, na - 1)
        p = G[i0, j0] * (1 - fi + i0) * (1 - fj + j0) + G[i1, j0] * (fi - i0) * (1 - fj + j0) + G[i0, j1] * (1 - fi + i0) * (fj - j0) + G[i1, j1] * (fi - i0) * (fj - j0)
        t1 = G[i0, j1] - G[i0, max(j0 - 1, 0) if j1 == j0 else j0]; t1 /= np.linalg.norm(t1)
        t2 = G[i1, j0] - G[max(i0 - 1, 0) if i1 == i0 else i0, j0]; t2 /= np.linalg.norm(t2)
        n = np.cross(t1, t2); n /= np.linalg.norm(n)
        if (n @ (p * (1, 1, 0))) < 0: n = -n
        t2 = np.cross(n, t1)
        big = .062 if u > .6 else .046
        base = len(SV)
        SV.append(p + n * .0022)
        pts = []
        for q in range(16):
            ang = q * math.pi / 8
            r = big if q % 4 == 0 else (big * .45 if q % 4 == 2 else big * .16)
            pts.append(p + n * .0022 + (t1 * math.cos(ang) + t2 * math.sin(ang)) * r)
        SV += pts
        SF += [(base, base + 1 + q, base + 1 + (q + 1) % 16) for q in range(16)]
    SV, SF = np.array(SV), np.array(SF)
    SF = orient_out(SV, SF, axis_of)
    out.append(piece(SV, SF, 'fit_star', k.wskirt(SV, .752), .3))
    return out


def sleeves(k):
    out = []
    nr, nl = (18, 13) if k.hi else (9, 7)
    for s, side in ((1, 'L'), (-1, 'R')):
        M = A(s, 1, 1)
        p0, p1, p2 = k.J['UpperArm'] * M, k.J['LowerArm'] * M, k.J['Hand'] * M
        ax = p2 - p0
        L = np.linalg.norm(ax); ax /= L
        up = np.cross(ax, A(0, 1, 0)); up /= np.linalg.norm(up)
        fw = np.cross(up, ax)
        t = np.linspace(-.02, 1.05, nl)
        prof = np.interp(t, [-.02, .35, .55, .75, .95, 1.05], [.044, .042, .045, .056, .072, .078])
        V = []
        for ti, r in zip(t, prof):
            c = p0 + ax * L * ti
            for b in np.linspace(0, 2 * np.pi, nr, endpoint=False):
                d = up * math.cos(b) + fw * math.sin(b)
                droop = 1 + .45 * max(0, -d[2]) * ss(.55, 1.0, ti)          # the bell hangs lower underneath
                fold = 1 + .06 * math.cos(6 * b + .5) * ss(.6, 1.05, ti)             # soft folds in the bell
                V.append(c + d * r * droop * fold)
        V = np.array(V)
        Fo = grid(V, nl, nr)
        cen = lambda c: p0 + np.clip(((c - p0) @ ax), 0, None)[:, None] * ax
        Fo = orient_out(V, Fo, cen)
        Vi = V - (V - cen(V)) / np.linalg.norm(V - cen(V), axis=1, keepdims=True) * .004
        Fi = Fo[:, ::-1] + len(V)
        N = len(V)
        last = (nl - 1) * nr
        E = []
        for j in range(nr):
            a0, a1 = last + j, last + (j + 1) % nr
            E += [(a0, a1, a1 + N), (a0, a1 + N, a0 + N)]
        VV = np.concatenate([V, Vi])
        FF = np.concatenate([Fo, Fi, orient_out(VV, np.array(E), cen)])
        ti_of = np.concatenate([np.repeat(t, nr)] * 2)
        ft = ti_of[FF].min(1)                                  # per quad: the ring it starts on
        outer = np.arange(len(FF)) < len(Fo)
        mat = np.where((ft > .90) & (ft < .98) & outer, 'fit_gold', np.where(outer, 'fit_purple', 'fit_inner'))
        mat[len(Fo) + len(Fi):] = 'fit_gold'
        W = k.wbody(VV, 'arm' + side)
        tt = ti_of
        bell = ss(.70, 1.05, tt)
        for n in list(W): W[n] = W[n] * (1 - bell)
        W[f'Sleeve1_{side}'] = bell * (1 - ss(.9, 1.08, tt))
        W[f'Sleeve2_{side}'] = bell * ss(.9, 1.08, tt)
        out.append(piece(VV, FF, mat.tolist(), W))
        out[-1].axis = (p0, ax)
        # white cuff frill inside the bell, past the wrist
        tc = np.linspace(.70, 1.06, 6 if k.hi else 3)
        pc = np.interp(tc, [.70, 1.0, 1.06], [.037, .044, .058])
        Vc = np.array([p0 + ax * L * ti + (up * math.cos(b) + fw * math.sin(b)) * r * (1 + .12 * math.cos(8 * b) * (ti > 1.0))
                       for ti, r in zip(tc, pc) for b in np.linspace(0, 2 * np.pi, nr, endpoint=False)])
        Fc = orient_out(Vc, grid(Vc, len(tc), nr), cen)
        Vb = Vc - (Vc - cen(Vc)) / np.linalg.norm(Vc - cen(Vc), axis=1, keepdims=True) * .0015
        Vc2 = np.concatenate([Vc, Vb])
        Fc2 = np.concatenate([Fc, Fc[:, ::-1] + len(Vc)])                # seen from inside too
        out.append(piece(Vc2, Fc2, 'fit_white', k.wbody(Vc2, 'arm' + side), .6))
        out[-1].axis = (p0, ax)
    return out


def collar(k):
    """Thick round fluffy scarf wrapped round the neck, sitting on the shoulders: a smooth soft tube with gentle bumps."""
    nu, nv = (36, 12) if k.hi else (16, 8)
    c = A(0, k.J['Neck'][1] + .002, k.J['Neck'][2] + .004)
    V = []
    for u in np.linspace(0, 2 * np.pi, nu, endpoint=False):
        front = max(0, math.cos(u))
        R = A(.088 * math.sin(u), -(.080 + .010 * front) * math.cos(u), -.006 * front)
        Rd = R * (1, 1, 0) / np.linalg.norm(R * (1, 1, 0))
        for v in np.linspace(0, 2 * np.pi, nv, endpoint=False):
            tr = .048 * (1 + .12 * front) * (1 + .07 * math.sin(6 * u + .5) * math.cos(v) + .04 * math.cos(11 * u + 1.3))
            V.append(c + R + Rd * (math.cos(v) * tr) + A(0, 0, math.sin(v) * tr * 1.05))
    V = np.array(V)
    F = grid(V, nu, nv)
    F = orient_out(V, F, lambda q: c + (q - c) * (1, 1, 0) / np.maximum(np.linalg.norm((q - c) * (1, 1, 0), axis=1, keepdims=True), 1e-9) * .086)
    W = k.wbody(V, 'torso')
    up = ss(k.J['Neck'][2] - .02, k.J['Neck'][2] + .03, V[:, 2])
    for n in list(W): W[n] = W[n] * (1 - .5 * up)
    W['Neck'] = W.get('Neck', 0) + .5 * up
    vv = np.tile(np.linspace(0, 2 * np.pi, nv, endpoint=False), nu)
    fv = np.sin(vv)[F].mean(1)                      # -1 underside .. 1 top of the tube
    mat = np.where(fv < -.35, 'fit_fur_sh', 'fit_fur').tolist()   # soft shade under the roll: reads as a round tube
    return piece(V, F, mat, W, .6)


def capelet(k):
    """Puffy lilac off-shoulder capelet round the shoulders and upper arms, open at the front, gold scalloped hem."""
    na, rows = (48, 9) if k.hi else (20, 5)
    th = np.linspace(26, 334, na)
    zs = np.linspace(.992, .868, rows)
    V = []
    for i, z in enumerate(zs):
        u = i / (rows - 1)
        for a in th:
            sa = abs(math.sin(math.radians(a)))
            r = (min(k.inner(a, zs[0]) + .030, .185) + u ** .8 * (.035 + .070 * sa)   # bell: off the shoulders, flares over the arms
                 + (.020 + .026 * sa) * math.sin(math.pi * min(1, u * 1.1)))            # puffy
            zz = z - (.010 * (.5 + .5 * math.cos(math.radians(a) * 9)) if i == rows - 1 else 0)
            V.append(A(math.sin(math.radians(a)) * r, -math.cos(math.radians(a)) * r, zz))
    V = np.array(V)
    Fo = orient_out(V, grid(V, rows, na, loop=False), axis_of)
    rad = V * (1, 1, 0); rad /= np.linalg.norm(rad, axis=1, keepdims=True)
    Vi = V - rad * .003
    N = len(V)
    Fi = Fo[:, ::-1] + N
    E = []
    last = (rows - 1) * na
    for j in range(na - 1):
        a0, a1 = last + j, last + j + 1
        E += [(a0, a1, a1 + N), (a0, a1 + N, a0 + N)]
    VV = np.concatenate([V, Vi])
    FF = np.concatenate([Fo, Fi, orient_out(VV, np.array(E), axis_of)])
    i_of = np.concatenate([np.repeat(np.arange(rows), na)] * 2)
    fi = i_of[FF].min(1)
    outer = np.arange(len(FF)) < len(Fo)
    mat = np.where((fi >= rows - 2) & outer, 'fit_gold', np.where(outer, 'fit_lilac', 'fit_inner'))
    mat[len(Fo) + len(Fi):] = 'fit_gold'
    return piece(VV, FF, mat.tolist(), k.wbody(VV))


def ellipsoid(c, r, n1, n2, rot=np.eye(3)):
    V = []
    for v in np.linspace(.06, .94, n2) * np.pi:
        for b in np.linspace(0, 2 * np.pi, n1, endpoint=False):
            V.append(c + rot @ (A(math.cos(b) * math.sin(v), math.sin(b) * math.sin(v), math.cos(v)) * r))
    V = np.array(V + [c + rot @ A(0, 0, r[2]), c - rot @ A(0, 0, r[2])])
    F = mesh.grid_faces(n2, n1, loop=True).tolist()
    top, bot, last = len(V) - 2, len(V) - 1, (n2 - 1) * n1
    F += [(top, (j + 1) % n1, j) for j in range(n1)] + [(bot, last + j, last + (j + 1) % n1) for j in range(n1)]
    F = np.array(F)
    return V, orient_out(V, F, lambda q: np.broadcast_to(c, q.shape))


def roty(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rotx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def brooch_and_bow(k):
    out = []
    n1, n2 = (16, 8) if k.hi else (8, 4)
    nz = k.J['Neck'][2]
    c = A(0, k.J['Neck'][1] - .090 - .050, nz - .022)                             # on the front of the scarf
    V, F = ellipsoid(c + A(0, .004, 0), A(.032, .011, .036), n1, n2)             # gold frame
    out.append(piece(V, F, 'fit_gold', k.wbody(V, 'torso')))
    V, F = ellipsoid(c + A(0, -.004, 0), A(.023, .010, .027), n1, n2)            # blue gem
    out.append(piece(V, F, 'fit_gem', k.wbody(V, 'torso'), .5))
    # bow at the back of the waist
    yb = k.inner(180, .760) + .016
    cb = A(0, yb, .768)
    for s in (1, -1):
        V, F = ellipsoid(cb + A(s * .044, .006, .006), A(.046, .016, .028), n1, n2, roty(-s * .25))
        out.append(piece(V, F, 'fit_purple', k.wbody(V, 'torso')))
        # tails
        P = [cb + A(s * .010, .010, -.010), cb + A(s * .030, .016, -.070), cb + A(s * .036, .020, -.140)]
        T = []
        for i, p in enumerate(P):
            w = .018 * (1 - i / 3 * .3)
            T += [p + A(-w, 0, 0), p + A(w, 0, 0)]
        T.append(P[-1] + A(s * .014, .002, -.024))
        T = np.array(T)
        Ft = [(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4), (4, 5, 6)]
        Ft = np.array(Ft)
        T = np.concatenate([T, T + A(0, -.002, 0)])
        Ft = np.concatenate([Ft, Ft[:, ::-1] + 7])
        out.append(piece(T, Ft, 'fit_purple', k.wskirt(T, .76)))
    V, F = ellipsoid(cb + A(0, .010, .004), A(.018, .014, .020), n1, n2)
    out.append(piece(V, F, 'fit_lilac', k.wbody(V, 'torso')))
    V, F = ellipsoid(cb + A(0, .024, .004), A(.010, .005, .013), n1, n2)
    out.append(piece(V, F, 'fit_gem', k.wbody(V, 'torso'), .5))
    return out


def boots(k):
    """Offset copy of the legs below the boot top, purple, with a gold cuff and a gem in front."""
    B = k.B
    top = .255
    keep = B.V[:, 2] < top
    F = B.F[keep[B.F].all(1)]
    used = np.unique(F)
    remap = -np.ones(len(B.V), int); remap[used] = np.arange(len(used))
    V0 = B.V[used]
    N = mesh.normals(B.V, B.F)[used]
    V = V0 + N * .0055
    V[:, 2] = np.maximum(V[:, 2], 0.0)
    F = remap[F]
    mat = 'fit_boot'
    W = B.mesh_weights()
    Wd = {n: W[used, j] for j, n in enumerate(k.names) if W[used, j].any()}
    out = [piece(V, F, mat, Wd)]
    out[0].axis = 'legs'
    n1, n2 = (10, 5) if k.hi else (6, 3)
    na = 28 if k.hi else 12
    for s, side in ((1, 'L'), (-1, 'R')):
        # gold cuff band round the boot top
        x0 = k.J['LowerLeg'][0] * s
        zs = (top - .034, top - .030, top - .004, top + .002)
        Vc = []
        for j, z in enumerate(zs):
            for a in np.linspace(0, 2 * np.pi, na, endpoint=False):
                d = Vector((math.sin(a), -math.cos(a), 0))
                o = Vector((x0, .008, z)) + d * .2
                hit = B.tree.ray_cast(o, -d, .2)
                r = (.2 - hit[3]) if hit[0] is not None else .04
                r += .0075 if j in (1, 2) else .0045
                Vc.append(A(x0 + math.sin(a) * r, .008 - math.cos(a) * r, z))
        Vc = np.array(Vc)
        Fc = mesh.grid_faces(len(zs), na, loop=True)
        Fc = orient_out(Vc, Fc, lambda q: np.stack([np.full(len(q), x0), np.full(len(q), .008), q[:, 2]], 1))
        out.append(piece(Vc, Fc, 'fit_gold', k.wbody(Vc, 'leg' + side)))
        x = k.J['LowerLeg'][0] * s
        hit = B.tree.ray_cast(Vector((x, -.2, top - .016)), Vector((0, 1, 0)), .3)     # the leg's front at the cuff
        yf = hit[0][1] - .010 if hit[0] is not None else -.05
        Vg, Fg = ellipsoid(A(x, yf - .004, top - .016), A(.010, .005, .013), n1, n2)
        out.append(piece(Vg, Fg, 'fit_gem', k.wbody(Vg, 'leg' + side), .5))
    return out


# ---------- painted cloth: one atlas, a cell per fabric, cylinder UVs round the body / arm / leg ----------
CLOTH = ['fit_purple', 'fit_dark', 'fit_white', 'fit_lilac', 'fit_inner', 'fit_boot']
CELL = {m: (i % 3, i // 3) for i, m in enumerate(CLOTH)}     # 3 x 2 cells


def _uv_local(p):
    V = p.V
    ax = getattr(p, 'axis', None)
    if ax is None:
        c = np.zeros_like(V); c[:, 2] = V[:, 2]
        up = A(0, 0, 1)
        d = V - c
        u = np.arctan2(d[:, 0], -d[:, 1])
        h = V[:, 2]
    elif ax == 'legs':
        c = np.stack([np.sign(V[:, 0]) * .072, np.full(len(V), .008), V[:, 2]], 1)
        d = V - c
        u = np.arctan2(d[:, 0] * np.sign(V[:, 0] + 1e-9), -d[:, 1])
        h = V[:, 2]
    else:
        p0, a = ax
        t = (V - p0) @ a
        c = p0 + t[:, None] * a
        e1 = np.cross(a, A(0, 1, 0)); e1 /= np.linalg.norm(e1)
        e2 = np.cross(e1, a)
        d = V - c
        u = np.arctan2(d @ e2, d @ e1)
        h = -t
    u = (u / (2 * np.pi)) % 1.0
    v = (h.max() - h) / max(h.max() - h.min(), 1e-6)     # 0 top .. 1 bottom
    return u, v


def texture(pieces, n=1024):
    """Paint the fabrics (folds, gradients, lattice, piping) into one atlas; give the cloth faces UVs into their cell and
    the single material `fit_cloth`. Gold, gems, fur and stars keep their own flat materials."""
    cw, ch = n // 3, n // 2
    img = np.zeros((n, n, 3))
    yy, xx = np.mgrid[0:ch, 0:cw]
    U, Vv = (xx + .5) / cw, 1 - (yy + .5) / ch               # image rows: v = 0 at the top of the fabric
    def lerp(a, b, t): return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * np.asarray(t)[..., None]
    fold = .5 + .5 * np.cos(U * 2 * np.pi * 8)
    lat = np.minimum(np.abs(((U * 16 + Vv * 10) % 1) - .5), np.abs(((U * 16 - Vv * 10) % 1) - .5))
    tiles = {}
    tiles['fit_purple'] = lerp(lerp((156, 118, 232), (112, 76, 198), Vv), (184, 150, 244), np.clip(.5 - lat * 18, 0, 1) * .35 * (1 - Vv * .5))
    tiles['fit_purple'] = lerp(tiles['fit_purple'], (86, 56, 170), (.18 * fold * Vv + .35 * np.clip((Vv - .9) / .1, 0, 1)))
    pip = np.clip(1 - np.abs(((U * 6) % 1) - .5) * 30, 0, 1)
    tiles['fit_dark'] = lerp(lerp((74, 44, 138), (46, 24, 104), Vv), (104, 72, 184), pip * .55)
    tiles['fit_white'] = lerp(lerp((244, 242, 252), (222, 216, 246), Vv), (200, 190, 238), .35 * fold ** 2 * (.3 + .7 * Vv))
    tiles['fit_lilac'] = lerp(lerp((206, 190, 250), (168, 148, 234), Vv), (226, 214, 255), .4 * np.clip(1 - Vv * 3, 0, 1))
    tiles['fit_inner'] = lerp((150, 126, 222), (188, 170, 244), Vv)
    tiles['fit_boot'] = lerp(lerp((118, 82, 204), (74, 44, 156), Vv), (150, 118, 232), .5 * np.clip(np.cos(U * 2 * np.pi), 0, 1) ** 4)
    for m, (cx, cy) in CELL.items():
        img[cy * ch:(cy + 1) * ch, cx * cw:(cx + 1) * cw] = tiles[m]
    for p in pieces:
        mats = list(p.mat)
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
            uv[vi] = ((cx + .02 + .96 * u[vi]) / 3, 1 - (cy + .02 + .96 * v[vi]) / 2)
        p.uv = uv
        p.mat = ['fit_cloth' if m in CELL else m for m in mats]
    return img[::-1]                                          # row 0 = bottom for the image


def outfit(B, J, CH, lod='h'):
    k = Kit(B, J, CH, lod)
    P = [tights(k), bodice(k), skirt(k)] + overskirt(k) + [collar(k), capelet(k)] + sleeves(k) + brooch_and_bow(k) + boots(k)
    return P


def staff(lod='h'):
    """Her staff (a prop, not skinned): gold shaft with rings, a pointed foot, at the top a gold ring with four points round
    a big blue gem. Stands on the floor, grip at z .50; -> (V, F, mats per face)."""
    n = 16 if lod == 'h' else 8
    V, F, M = [], [], []

    def lathe(prof, mat, cx=0.0, cy=0.0):
        base = len(V)
        for z, r in prof:
            for b in np.linspace(0, 2 * np.pi, n, endpoint=False):
                V.append(A(cx + r * math.cos(b), cy + r * math.sin(b), z))
        m = len(prof)
        G = mesh.grid_faces(m, n, loop=True) + base
        F.extend(G.tolist()); M.extend([mat] * len(G))
    lathe([(.0, .0005), (.05, .006), (.08, .010), (.09, .014), (.10, .010), (.45, .009), (.46, .013), (.48, .013), (.49, .009),
           (.74, .010), (.76, .016), (.79, .018), (.81, .012), (.83, .006)], 'fit_gold')
    # the ring at the top, in the front plane, with a gem inside
    c = A(0, 0, .885)
    nu, nv = (32, 8) if lod == 'h' else (16, 4)
    base = len(V)
    for uu in np.linspace(0, 2 * np.pi, nu, endpoint=False):
        R = A(math.sin(uu) * .052, 0, math.cos(uu) * .060)
        d = R / np.linalg.norm(R)
        for vv in np.linspace(0, 2 * np.pi, nv, endpoint=False):
            V.append(c + R + d * math.cos(vv) * .007 + A(0, 1, 0) * math.sin(vv) * .007)
    G = mesh.grid_faces(nu, nv, loop=True) + base
    Gl = G.tolist()
    Gl += [(base + (nu - 1) * nv + j, base + j, base + (j + 1) % nv) for j in range(0)]
    F.extend([(a, b, cc) for a, b, cc in Gl]); M.extend(['fit_gold'] * len(Gl))
    # close the ring tube in u (last ring to first)
    for j in range(nv):
        a0, a1 = base + (nu - 1) * nv + j, base + (nu - 1) * nv + (j + 1) % nv
        b0, b1 = base + j, base + (j + 1) % nv
        F += [(a0, b0, b1), (a0, b1, a1)]; M += ['fit_gold'] * 2
    # four points on the ring
    for ang, L in ((0, .045), (math.pi / 2, .030), (math.pi, .020), (3 * math.pi / 2, .030)):
        d = A(math.sin(ang), 0, math.cos(ang))
        p0 = c + A(math.sin(ang) * .052, 0, math.cos(ang) * .060)
        side = np.cross(d, A(0, 1, 0))
        b = len(V)
        V += [p0 + side * .009, p0 + A(0, .006, 0), p0 - side * .009, p0 - A(0, .006, 0), p0 + d * L]
        F += [(b, b + 1, b + 4), (b + 1, b + 2, b + 4), (b + 2, b + 3, b + 4), (b + 3, b, b + 4)]; M += ['fit_gold'] * 4
    # the gem: a long diamond
    b = len(V)
    V += [c + A(0, 0, .046), c + A(.026, 0, 0), c + A(0, -.014, 0), c + A(-.026, 0, 0), c + A(0, .014, 0), c + A(0, 0, -.046)]
    F += [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)]
    F[-8:] = [tuple(b + i for i in f) for f in F[-8:]]
    M += ['fit_gem'] * 8
    V, F = np.array(V), np.array(F)
    # outward faces: shaft from its axis, ring from its tube's core, points and gem from their own middles
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    cen = V[F].mean(1)
    q = (cen - c) * (1, 0, 1)
    e = q / np.maximum(np.linalg.norm(q / (.052, 1, .060), axis=1, keepdims=True), 1e-9)      # on the ring's middle line
    ref = np.stack([np.zeros(len(cen)), np.zeros(len(cen)), cen[:, 2]], 1)
    nshaft = 26 * n                                     # the shaft's faces come first
    idx = np.arange(len(F))
    ring = (idx >= nshaft) & (idx < nshaft + nu * nv + nv)
    ref[ring] = c + e[ring]
    rest = idx >= nshaft + nu * nv + nv
    ref[rest] = np.array([V[f].mean(0) for f in F[rest]]) * 0 + np.array([V[F[i]].mean(0) for i in idx[rest]])
    # points: their base middle; gem: its centre
    for i in idx[rest]:
        ref[i] = c if M[i] == 'fit_gem' else V[F[i]].mean(0) - (V[F[i]].mean(0) - c) * .3
    flip = (fn * (cen - ref)).sum(1) < 0
    F[flip] = F[flip][:, ::-1]
    return V, F, M
