"""Character 6's outfit (`fit6`), after the "Princess" sheet, on her teen skeleton (princess.py; body = the elder's x S):
bare legs and shoulders (skin), a white bodice with a blue front panel and gold edges rising to a high white collar with a
blue bow at the throat, a blue sash with a gold buckle and a big bow with long tails at the back, a short white pleated skirt
in two tiers, a long sheer overskirt open at the front (pale blue-white over blue, hanging in pointed petals, to the floor at
the back), blue-white puffs on the upper arms, long flowing white sleeves with blue cuffs, white heeled shoes with blue frills.
outfit(B, J, CH, lod, S) -> list of mesh.Piece; texture(pieces, n) -> atlas (material `fit_cloth`)."""
import math
import numpy as np
from mathutils import Vector
import mesh
import fit2
from fit2 import Kit, piece, grid, orient_out, axis_of, ellipsoid, roty, rotx, ss, _uv_local
from fit4 import _rings, _shell

A = lambda *v: np.array(v, float)
MATS = dict(fit_white=('cloth', (.86, .87, .97)), fit_sheer=('cloth', (.70, .76, .97)), fit_pblue=('cloth', (.16, .30, .79)),
            fit_lblue=('cloth', (.50, .62, .95)), fit_gold=('metal', (.83, .56, .16)), fit_gem=('gem', (.05, .55, .95)),
            fit_skin=('skin', (.97, .79, .69)), fit_shoe=('cloth', (.90, .90, .97)), fit_inner=('cloth', (.55, .64, .93)))
S = .86                                     # body height factor (set by outfit())


def E(z):
    """The elder's height z on her body."""
    return z * S


def skin(k):
    """The body where it shows: the legs below the skirt, the shoulders and upper arms above the bodice (not the neck)."""
    B = k.B
    z = B.V[:, 2]
    keep = (z < E(.86)) | ((z > E(1.22)) & (z < E(1.435)))
    F = B.F[keep[B.F].all(1)]
    used = np.unique(F)
    remap = -np.ones(len(B.V), int); remap[used] = np.arange(len(used))
    W = B.mesh_weights()
    q = piece(B.V[used], remap[F], 'fit_skin', {n: W[used, j] for j, n in enumerate(k.names) if W[used, j].any()}, .8)
    q.axis = 'legs'
    return q


def bodice(k):
    """White bodice from the waist to the bust, rising at the front into a yoke to the high collar; blue front panel, gold edges."""
    na = 40 if k.hi else 18
    rows = 16 if k.hi else 7
    th = np.linspace(0, 360, na, endpoint=False)
    z0, z1, zn = E(1.00), E(1.31), k.J['Neck'][2] - .012
    V = []
    for i in range(rows):
        u = i / (rows - 1)
        for a in th:
            d = abs((a + 180) % 360 - 180)
            top = z1 + (zn - z1) * np.clip(1 - (d - 8) / 26, 0, 1) ** 1.4 - .012 * (d > 120) * np.clip((d - 120) / 60, 0, 1)
            z = z0 + (top - z0) * u
            r = k.inner(a, z) + .008
            V.append(A(math.sin(math.radians(a)) * r, -math.cos(math.radians(a)) * r, z))
    V = np.array(V)
    F = orient_out(V, grid(V, rows, na), axis_of)
    ang = np.abs((np.degrees(np.arctan2(V[F, 0], -V[F, 1])) + 180) % 360 - 180)
    fi = np.repeat(np.arange(rows), na)[F]
    blue = (ang.max(1) < 11) & (fi.max(1) < rows * .72)
    gold = ((ang.min(1) < 12) & (ang.max(1) > 10) & (fi.max(1) < rows * .72)) | (fi.max(1) == rows - 1) & (ang.min(1) > 30)
    mat = np.where(gold, 'fit_gold', np.where(blue, 'fit_pblue', 'fit_white')).tolist()
    return piece(V, F, mat, k.wbody(V, 'torso'))


def collar(k):
    """High white collar band round the neck, blue edge, a small blue bow with a gem at the throat."""
    out = []
    na = 32 if k.hi else 14
    nz, ny = k.J['Neck'][2], k.J['Neck'][1]
    zs = (nz - .016, nz - .014, nz + .020, nz + .024)
    V = []
    for j, z in enumerate(zs):
        for a in np.linspace(0, 2 * np.pi, na, endpoint=False):
            r = .031 + .003 * (j in (1, 2)) + .005 * max(0, math.cos(a)) * (1 - j / 3)
            V.append(A(math.sin(a) * r, ny + .004 - math.cos(a) * r * 1.08, z))
    V = np.array(V)
    F = orient_out(V, mesh.grid_faces(4, na, loop=True), lambda q: np.stack([np.zeros(len(q)), np.full(len(q), ny + .004), q[:, 2]], 1))
    fi = np.repeat(np.arange(4), na)[F].max(1)
    W = k.wbody(V, 'torso')
    for n in list(W): W[n] = W[n] * .5
    W['Neck'] = W.get('Neck', 0) + .5
    out.append(piece(V, F, np.where(fi >= 3, 'fit_pblue', 'fit_white').tolist(), W, .6))
    n1, n2 = (10, 5) if k.hi else (6, 3)
    c = A(0, ny + .004 - .040, nz - .014)
    for s in (1, -1):
        Vb, Fb = ellipsoid(c + A(s * .020, -.002, .002), A(.020, .007, .011), n1, n2, roty(-s * .3))
        out.append(piece(Vb, Fb, 'fit_pblue', k.wbody(Vb, 'torso'), .6))
        T = np.array([c + A(s * .004, 0, -.004), c + A(s * .014, -.002, -.030), c + A(s * .022, -.002, -.026)])
        T = np.concatenate([T, T + A(0, .002, 0)])
        out.append(piece(T, np.array([(0, 1, 2), (3, 5, 4)]), 'fit_pblue', k.wbody(T, 'torso'), .4))
    Vg, Fg = ellipsoid(c + A(0, -.006, 0), A(.007, .005, .008), n1, n2)
    out.append(piece(Vg, Fg, 'fit_gem', k.wbody(Vg, 'torso'), .4))
    return out


def sash_and_bow(k):
    out = []
    na = 44 if k.hi else 18
    zw = E(1.005)
    zs = (zw - .026, zw - .024, zw + .020, zw + .024)
    V = []
    for j, z in enumerate(zs):
        for a in np.linspace(0, 360, na, endpoint=False):
            r = k.inner(a, z) + (.016 if j in (1, 2) else .011)
            V.append(A(math.sin(math.radians(a)) * r, -math.cos(math.radians(a)) * r, z))
    V = np.array(V)
    F = orient_out(V, grid(V, 4, na), axis_of)
    fi = np.repeat(np.arange(4), na)[F]
    mat = np.where((fi.min(1) == 0) | (fi.max(1) == 3), 'fit_gold', 'fit_pblue').tolist()
    out.append(piece(V, F, mat, k.wbody(V, 'torso')))
    n1, n2 = (12, 6) if k.hi else (6, 3)
    yf = -(k.inner(0, zw) + .020)
    Vg, Fg = ellipsoid(A(0, yf, zw), A(.020, .006, .018), n1, n2)
    out.append(piece(Vg, Fg, 'fit_gold', k.wbody(Vg, 'torso')))
    Vg, Fg = ellipsoid(A(0, yf - .005, zw), A(.010, .005, .011), n1, n2)
    out.append(piece(Vg, Fg, 'fit_gem', k.wbody(Vg, 'torso'), .5))
    # big bow at the back with long tails
    yb = k.inner(180, zw) + .018
    cb = A(0, yb, zw + .004)
    for s in (1, -1):
        Vb, Fb = ellipsoid(cb + A(s * .060, .010, .010), A(.062, .020, .040), n1, n2, roty(-s * .22))
        out.append(piece(Vb, Fb, 'fit_pblue', k.wbody(Vb, 'torso')))
        P = [cb + A(s * .012, .014, -.010), cb + A(s * .040, .030, -.140), cb + A(s * .055, .060, -.300), cb + A(s * .060, .090, -.440)]
        T = []
        for i, p in enumerate(P):
            w = .026 * (1 - i / 4 * .25)
            T += [p + A(-w, 0, 0), p + A(w, 0, 0)]
        T.append(P[-1] + A(s * .018, .004, -.040))
        T = np.array(T)
        Ft = np.array([(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4), (4, 5, 7), (4, 7, 6), (6, 7, 8)])
        T2 = np.concatenate([T, T + A(0, .002, 0)])
        Ft2 = np.concatenate([Ft, Ft[:, ::-1] + len(T)])
        out.append(piece(T2, Ft2, 'fit_pblue', k.wskirt(T2, zw)))
    Vk, Fk = ellipsoid(cb + A(0, .014, .006), A(.022, .016, .024), n1, n2)
    out.append(piece(Vk, Fk, 'fit_lblue', k.wbody(Vk, 'torso')))
    Vg, Fg = ellipsoid(cb + A(0, .030, .006), A(.010, .005, .012), n1, n2)
    out.append(piece(Vg, Fg, 'fit_gem', k.wbody(Vg, 'torso'), .5))
    return out


def short_skirt(k):
    """Short white pleated skirt, two tiers: the under tier pale blue and a little longer."""
    out = []
    zw = E(1.005) - .018
    for tier, (hem, off, mat, fl) in enumerate(((E(.775), .006, 'fit_lblue', .55), (E(.80), .014, 'fit_white', .60))):
        na = 48 if k.hi else 20
        rows = 7 if k.hi else 4
        th = np.linspace(0, 360, na, endpoint=False)
        zs = np.linspace(zw, hem, rows)
        V = _rings(k, zs, [th] * rows, off, fl, zw).reshape(-1, 3)
        for i in range(rows):
            u = i / (rows - 1)
            row = V[i * na:(i + 1) * na]
            rad = row * (1, 1, 0); rad /= np.linalg.norm(rad, axis=1, keepdims=True)
            row += rad * ((.004 + .010 * u) * np.sign(np.cos(np.radians(th) * 15)) * np.abs(np.cos(np.radians(th) * 15)) ** .5)[:, None] * (u > 0)
        V[-na:, 2] += .006 * np.cos(np.radians(th) * 15)
        F = orient_out(V, grid(V, rows, na), axis_of)
        out.append(piece(V, F, mat, k.wskirt(V, zw)))
    return out


def overskirt(k):
    """Long sheer overskirt from the sash, open at the front, pointed petals at the hem, floor-long at the back:
    an inner blue layer and an outer pale layer (shorter, more open), both two-sided."""
    out = []
    zw = E(1.005) - .020
    for lay, (opn0, opn1, back_hem, side_hem, off, flare, mat_o, mat_i, tips) in enumerate((
            (26, 58, .030, .12, .020, .30, 'fit_pblue', 'fit_inner', 9),
            (32, 70, .080, .20, .030, .34, 'fit_sheer', 'fit_white', 11))):
        na = 48 if k.hi else 20
        rows = 12 if k.hi else 5
        opn = lambda u: opn0 + (opn1 - opn0) * u ** 1.2
        us = np.linspace(0, 1, rows)
        angs = [np.linspace(opn(u), 360 - opn(u), na) for u in us]
        # hem height round the skirt: short at the open front, long at the back; pointed petals
        zs = np.linspace(zw, .0, rows)
        V = _rings(k, zs, angs, off, flare, zw)
        for i in range(rows):
            a = np.radians(angs[i])
            d = np.abs((angs[i] + 180) % 360 - 180)
            hem = back_hem + (side_hem - back_hem) * np.clip((180 - d) / 110, 0, 1) ** 1.5 + .32 * np.clip((100 - d) / 70, 0, 1) ** 1.6
            t = np.linspace(0, 1, na)
            pet = (.06 + .03 * np.sin(t * 17.0 + lay)) * (np.abs(np.sin(t * math.pi * tips)) ** .7)
            hz = hem + pet
            u = us[i]
            z = zw + (hz - zw) * u
            rad = V[i] * (1, 1, 0); r = np.linalg.norm(rad, axis=1)
            r2 = r + np.maximum(0, zs[i] - z) * flare * .8
            V[i, :, :2] = rad[:, :2] / r[:, None] * r2[:, None]
            V[i, :, 2] = z
            rad = V[i] * (1, 1, 0); rad /= np.linalg.norm(rad, axis=1, keepdims=True)
            V[i] += rad * (.022 * u ** 1.3 * np.cos(a * 11 + lay + .6 * np.sin(a * 3)))[:, None]
        VV, FF, outer, edge, ri, ci = _shell(V, .003, close_rows=(rows - 1,), close_cols=(0, na - 1))
        fi = ri[FF].min(1)
        mat = np.where(edge | ((fi >= rows - 2) & outer), 'fit_lblue' if lay == 0 else 'fit_white', np.where(outer, mat_o, mat_i))
        out.append(piece(VV, FF, mat.tolist(), k.wskirt(VV, zw)))
    return out


def sleeves(k):
    """A blue-white puff round each upper arm (off the shoulder) and a long flowing white sleeve from it past the wrist,
    wide and hanging low, with a blue cuff band."""
    out = []
    nr, nl = (14, 11) if k.hi else (8, 5)
    for s, side in ((1, 'L'), (-1, 'R')):
        M = A(s, 1, 1)
        p0, p2 = k.J['UpperArm'] * M, k.J['Hand'] * M
        ax = p2 - p0
        L = np.linalg.norm(ax); ax /= L
        up = np.cross(ax, A(0, 1, 0)); up /= np.linalg.norm(up)
        fw = np.cross(up, ax)
        cen = lambda c: p0 + np.clip(((c - p0) @ ax), 0, None)[:, None] * ax
        # puff: a fat ring round the upper arm
        nu, nv = (20, 8) if k.hi else (10, 4)
        c0 = p0 + ax * L * .16
        Vp = []
        for u in np.linspace(0, 2 * np.pi, nu, endpoint=False):
            d = up * math.cos(u) + fw * math.sin(u)
            for v in np.linspace(0, 2 * np.pi, nv, endpoint=False):
                Vp.append(c0 + d * (.050 + .026 * math.cos(v)) * (1 + .08 * math.cos(6 * u)) + ax * .034 * math.sin(v))
        Vp = np.array(Vp)
        Fp = grid(Vp, nu, nv)
        Fp = orient_out(Vp, Fp, lambda q: c0 + ((q - c0) - ((q - c0) @ ax)[:, None] * ax) / np.maximum(np.linalg.norm((q - c0) - ((q - c0) @ ax)[:, None] * ax, axis=1, keepdims=True), 1e-9) * .050)
        vi = np.tile(np.arange(nv), nu)[Fp].min(1)
        out.append(piece(Vp, Fp, np.where((vi < 2) | (vi > nv - 3), 'fit_lblue', 'fit_white').tolist(), k.wbody(Vp, 'arm' + side), .6))
        out[-1].axis = (p0, ax)
        # the long sleeve
        t = np.linspace(.22, 1.22, nl)
        prof = np.interp(t, [.22, .45, .70, .95, 1.22], [.044, .046, .058, .085, .105])
        V = []
        for ti, r in zip(t, prof):
            c = p0 + ax * L * ti
            for b in np.linspace(0, 2 * np.pi, nr, endpoint=False):
                d = up * math.cos(b) + fw * math.sin(b)
                droop = 1 + 1.5 * max(0, -d[2]) * ss(.50, 1.2, ti)
                fold = 1 + .07 * math.cos(7 * b + .5) * ss(.5, 1.1, ti)
                V.append(c + d * r * droop * fold)
        V = np.array(V)
        Fo = orient_out(V, grid(V, nl, nr), cen)
        Vi = V - (V - cen(V)) / np.linalg.norm(V - cen(V), axis=1, keepdims=True) * .003
        Fi = Fo[:, ::-1] + len(V)
        N = len(V)
        last = (nl - 1) * nr
        Ecl = []
        for j in range(nr):
            a0, a1 = last + j, last + (j + 1) % nr
            Ecl += [(a0, a1, a1 + N), (a0, a1 + N, a0 + N)]
        VV = np.concatenate([V, Vi])
        FF = np.concatenate([Fo, Fi, orient_out(VV, np.array(Ecl), cen)])
        ti_of = np.concatenate([np.repeat(t, nr)] * 2)
        ft = ti_of[FF].min(1)
        outer = np.arange(len(FF)) < len(Fo)
        mat = np.where((ft > 1.08) & outer, 'fit_pblue', np.where(outer, 'fit_white', 'fit_sheer'))
        mat[len(Fo) + len(Fi):] = 'fit_pblue'
        W = k.wbody(VV, 'arm' + side)
        bell = ss(.75, 1.22, ti_of)
        for n in list(W): W[n] = W[n] * (1 - bell)
        W[f'Sleeve1_{side}'] = bell * (1 - ss(1.0, 1.22, ti_of))
        W[f'Sleeve2_{side}'] = bell * ss(1.0, 1.22, ti_of)
        out.append(piece(VV, FF, mat.tolist(), W))
        out[-1].axis = (p0, ax)
    return out


def shoes(k):
    """White heeled shoes (the feet offset, the heel raised under the ankle) with a blue frill round the ankle."""
    B = k.B
    top = E(.095)
    keep = B.V[:, 2] < top
    F = B.F[keep[B.F].all(1)]
    used = np.unique(F)
    remap = -np.ones(len(B.V), int); remap[used] = np.arange(len(used))
    N = mesh.normals(B.V, B.F)[used]
    V = B.V[used] + N * .004
    V[:, 2] = np.maximum(V[:, 2], 0.0)
    W = B.mesh_weights()
    Wd = {n: W[used, j] for j, n in enumerate(k.names) if W[used, j].any()}
    out = [piece(V, remap[F], 'fit_shoe', Wd)]
    out[0].axis = 'legs'
    na = 24 if k.hi else 10
    n1, n2 = (8, 4) if k.hi else (5, 3)
    for s, side in ((1, 'L'), (-1, 'R')):
        x0 = k.J['Foot'][0] * s if 'Foot' in k.J else k.J['LowerLeg'][0] * s
        yc = float(np.mean(V[(np.sign(V[:, 0]) == s) & (V[:, 2] > top - .02), 1])) if np.any((np.sign(V[:, 0]) == s) & (V[:, 2] > top - .02)) else .01
        # frill: a wavy ring at the ankle
        zs = (top - .010, top + .004, top + .016)
        Vf = []
        for j, z in enumerate(zs):
            for a in np.linspace(0, 2 * np.pi, na, endpoint=False):
                r = (.034 + .010 * j) * (1 + (.10 * math.cos(8 * a) if j == 2 else 0))
                Vf.append(A(x0 + math.sin(a) * r, yc - math.cos(a) * r, z))
        Vf = np.array(Vf)
        Ff = mesh.grid_faces(3, na, loop=True)
        Ff = np.concatenate([Ff, Ff[:, ::-1]])
        out.append(piece(Vf, Ff, 'fit_lblue', k.wbody(Vf, 'leg' + side), .4))
        # heel: a short tapered post under the heel
        hz = np.array([[x0, yc + .035, 0], [x0, yc + .032, .035]])
        Vh = []
        for p, r in zip(hz, (.007, .012)):
            for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):
                Vh.append(p + A(math.cos(a) * r, math.sin(a) * r, 0))
        Vh = np.array(Vh)
        Fh = orient_out(Vh, mesh.grid_faces(2, 8, loop=True), lambda q: np.stack([np.full(len(q), x0), np.full(len(q), yc + .034), q[:, 2]], 1))
        out.append(piece(Vh, Fh, 'fit_shoe', k.wbody(Vh, 'leg' + side), .5))
        Vg, Fg = ellipsoid(A(x0, yc - .048, top - .004), A(.009, .005, .009), n1, n2)
        out.append(piece(Vg, Fg, 'fit_pblue', k.wbody(Vg, 'leg' + side), .4))
    return out


def outfit(B, J, CH, lod='h', s=.86):
    global S
    S = s
    k = Kit(B, J, CH, lod)
    return [skin(k), bodice(k)] + collar(k) + sash_and_bow(k) + short_skirt(k) + overskirt(k) + sleeves(k) + shoes(k)


# ---------- painted cloth ----------
CLOTH = ['fit_white', 'fit_sheer', 'fit_pblue', 'fit_lblue', 'fit_inner', 'fit_shoe', 'fit_skin']
CELL = {m: (i % 4, i // 4) for i, m in enumerate(CLOTH)}


def split_by_cell(p):
    key = np.array([CLOTH.index(m) if m in CELL else -1 for m in p.mat])
    pairs = np.stack([p.F.ravel(), np.repeat(key, 3)], 1)
    uniq, inv = np.unique(pairs, axis=0, return_inverse=True)
    if len(uniq) == len(p.V): return
    src = uniq[:, 0]
    p.F = inv.reshape(-1, 3)
    p.V, p.uv, p.col = p.V[src], p.uv[src], p.col[src]
    if p.N is not None: p.N = p.N[src]
    p.W = {n: np.asarray(w, float)[src] for n, w in p.W.items()}


def texture(pieces, n=1024):
    cw, ch = n // 4, n // 2
    img = np.zeros((n, n, 3))
    yy, xx = np.mgrid[0:ch, 0:cw]
    U, Vv = (xx + .5) / cw, 1 - (yy + .5) / ch
    def lerp(a, b, t): return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * np.asarray(t)[..., None]
    fold = .5 + .5 * np.cos(U * 2 * np.pi * 9)
    lace = np.clip(1 - np.abs(((U * 24) % 1) - .5) * 8, 0, 1) * np.clip(1 - np.abs(((Vv * 30) % 1) - .5) * 8, 0, 1)
    t = {}
    t['fit_white'] = lerp(lerp((250, 250, 255), (228, 232, 252), Vv), (206, 214, 246), .30 * fold ** 2 * (.3 + .7 * Vv))
    t['fit_sheer'] = lerp(lerp((226, 234, 255), (190, 206, 250), Vv), (244, 248, 255), .35 * fold ** 3)
    t['fit_sheer'] = lerp(t['fit_sheer'], (255, 255, 255), .25 * lace)
    t['fit_pblue'] = lerp(lerp((122, 160, 240), (86, 124, 226), Vv), (150, 184, 248), .30 * fold ** 2)
    t['fit_lblue'] = lerp((190, 210, 255), (156, 182, 246), Vv)
    t['fit_inner'] = lerp((170, 190, 246), (134, 160, 236), Vv)
    t['fit_shoe'] = lerp((250, 250, 255), (214, 220, 246), Vv)
    t['fit_skin'] = lerp((252, 232, 220), (246, 214, 200), np.clip(np.cos(U * 2 * np.pi), 0, 1) * .4)
    for m, (cx, cy) in CELL.items():
        img[cy * ch:(cy + 1) * ch, cx * cw:(cx + 1) * cw] = t[m]
    for p in pieces:
        split_by_cell(p)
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
            uv[vi] = ((cx + .02 + .96 * u[vi]) / 4, 1 - (cy + .02 + .96 * v[vi]) / 2)
        p.uv = uv
        p.mat = ['fit_cloth' if m in CELL else m for m in mats]
    return img[::-1]


def scepter(lod='h'):
    """Her scepter: character 0's staff shortened to a wand (shaft x0.62), the gem ring on top."""
    V, F, M = fit2.staff(lod)
    V = V.copy()
    low = V[:, 2] < .74
    V[low, 2] = V[low, 2] * .62 + .0
    V[~low, 2] = V[~low, 2] - .74 * .38
    return V, F, M
