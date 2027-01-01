"""Character 7's outfit (`fit7`), after the "Knight" sheet, on the adult skeleton (knight.py; the elder's body x S):
dark navy trousers and tunic with a high gold-edged collar, a silver breastplate with gold edges and a blue gem, layered silver
pauldrons with gold rims, silver vambraces, a brown belt with a gold buckle, a knee-long navy tabard (front, back and side
panels, gold trim, a red under-panel at the front), silver knee guards, dark brown boots, a long red cape with a gold hem and
a gold cross on the back (Cape chains). outfit(B, J, CH, lod, S) -> list of mesh.Piece; texture(pieces, n) -> atlas."""
import math
import numpy as np
from mathutils import Vector
import mesh
from fit2 import Kit, piece, grid, orient_out, axis_of, ellipsoid, roty, rotx, ss, _uv_local
from fit4 import _rings, _shell

A = lambda *v: np.array(v, float)
MATS = dict(fit_navy=('cloth', (.018, .022, .075)), fit_navy2=('cloth', (.030, .036, .11)), fit_silver=('metal', (.42, .47, .58)),
            fit_gold=('metal', (.83, .56, .16)), fit_gem=('gem', (.05, .55, .95)), fit_red=('cloth', (.36, .022, .032)),
            fit_red_in=('cloth', (.20, .012, .020)), fit_leather=('cloth', (.15, .065, .025)), fit_boot=('cloth', (.055, .030, .020)))
S = .95


def E(z): return z * S


def wcape(k, P, top_z):
    """Cape chains: Cape1 (his left), Cape2 (middle), Cape3 (right), by x; by height along each chain; above its top: UpperChest."""
    P = np.asarray(P, float)
    W = {'UpperChest': np.zeros(len(P))}
    xs = [k.CH[f'Cape{i}'][2][0][0] for i in (1, 2, 3)]
    order = np.argsort(xs)
    xs_s = np.array(xs)[order]
    for rank, i in enumerate(order):
        names, parent, pts, axis = k.CH[f'Cape{i + 1}']
        if rank == 0: side = np.clip(1 - (P[:, 0] - xs_s[0]) / (xs_s[1] - xs_s[0]), 0, 1); side[P[:, 0] < xs_s[0]] = 1
        elif rank == 2: side = np.clip((P[:, 0] - xs_s[1]) / (xs_s[2] - xs_s[1]), 0, 1); side[P[:, 0] > xs_s[2]] = 1
        else: side = np.clip(1 - np.abs(P[:, 0] - xs_s[1]) / np.where(P[:, 0] < xs_s[1], xs_s[1] - xs_s[0], xs_s[2] - xs_s[1]), 0, 1)
        z = P[:, 2]
        zj = [p[2] for p in pts]
        head = ss(zj[0] - .03, zj[0] + .02, z)
        rest = 1 - head
        t = np.clip((zj[0] - z) / max(zj[0] - zj[-1], 1e-6), 0, 1)
        nb = len(names)
        cs = [(j + .5) / nb for j in range(nb)]
        ws = [np.clip(1 - np.abs(t - c) / (1.0 / nb * 1.05), 0, 1) for c in cs]
        tot = np.maximum(sum(ws), 1e-9)
        W['UpperChest'] += head * side
        for n, w in zip(names, ws):
            W[n] = W.get(n, 0) + rest * side * w / tot
    return W


def body_part(k, lo, hi, mat, off=0.0, region=None):
    B = k.B
    z = B.V[:, 2]
    keep = (z >= lo) & (z <= hi)
    F = B.F[keep[B.F].all(1)]
    used = np.unique(F)
    remap = -np.ones(len(B.V), int); remap[used] = np.arange(len(used))
    N = mesh.normals(B.V, B.F)[used]
    V = B.V[used] + N * off
    W = B.mesh_weights()
    q = piece(V, remap[F], mat, {n: W[used, j] for j, n in enumerate(k.names) if W[used, j].any()})
    q.axis = 'legs'
    return q


def tunic(k):
    """Navy tunic over the chest and arms (the body offset), a high standing collar with gold edges."""
    out = [body_part(k, E(.95), k.J['Neck'][2] - .01, 'fit_navy', .006)]
    out[0].axis = None
    na = 32 if k.hi else 14
    nz, ny = k.J['Neck'][2], k.J['Neck'][1]
    zs = (nz - .030, nz - .026, nz + .030, nz + .036)
    V = []
    for j, z in enumerate(zs):
        for a in np.linspace(0, 2 * np.pi, na, endpoint=False):
            d = abs((math.degrees(a) + 180) % 360 - 180)
            r = .052 + .004 * (j in (1, 2)) + .010 * max(0, math.cos(a)) * (1 - j / 3) + .006 * (j == 3) * (d < 20)
            zz = z - (.020 * (d < 14) * (j == 3))                        # a small notch at the front
            V.append(A(math.sin(a) * r, ny + .004 - math.cos(a) * r, zz))
    V = np.array(V)
    F = orient_out(V, mesh.grid_faces(4, na, loop=True), lambda q: np.stack([np.zeros(len(q)), np.full(len(q), ny + .004), q[:, 2]], 1))
    fi = np.repeat(np.arange(4), na)[F].max(1)
    W = k.wbody(V, 'torso')
    for n in list(W): W[n] = W[n] * .5
    W['Neck'] = W.get('Neck', 0) + .5
    out.append(piece(V, F, np.where(fi >= 3, 'fit_gold', 'fit_navy2').tolist(), W, .7))
    return out


def trousers(k):
    return body_part(k, E(.30), E(1.00), 'fit_navy', .005)


def breastplate(k):
    """Silver plate over the chest and belly front (angles +-80 deg), a centre ridge, gold edges, a blue gem in a gold frame."""
    out = []
    na, rows = (40, 14) if k.hi else (16, 6)
    th = np.linspace(-62, 62, na)
    zs = np.linspace(E(1.17), k.J['Neck'][2] - .060, rows)
    V = np.zeros((rows, na, 3))
    for i, z in enumerate(zs):
        for j, a in enumerate(th):
            ridge = .006 * math.exp(-(a / 14) ** 2)
            r = k.inner(a, z) + .030 + ridge
            zz = z + (.018 * (abs(a) / 62) ** 2 if i == rows - 1 else 0) - (.024 * math.exp(-(a / 22) ** 2) if i == rows - 1 else 0) - (.030 * math.exp(-(a / 30) ** 2) if i == 0 else 0)
            V[i, j] = (math.sin(math.radians(a)) * r, -math.cos(math.radians(a)) * r, zz)
    VV, FF, outer, edge, ri, ci = _shell(V, .006, close_rows=(0, rows - 1), close_cols=(0, na - 1))
    fi, fix, fj, fjx = ri[FF].min(1), ri[FF].max(1), ci[FF].min(1), ci[FF].max(1)
    rim = (fi == 0) | (fix == rows - 1) | (fj == 0) | (fjx == na - 1)
    mat = np.where(edge | (rim & outer), 'fit_gold', 'fit_silver').tolist()
    out.append(piece(VV, FF, mat, k.wbody(VV, 'torso')))
    n1, n2 = (12, 6) if k.hi else (6, 3)
    zc = zs[int(rows * .45)]
    yc = -(k.inner(0, zc) + .038)
    Vg, Fg = ellipsoid(A(0, yc, zc), A(.022, .006, .026), n1, n2)
    out.append(piece(Vg, Fg, 'fit_gold', k.wbody(Vg, 'torso')))
    Vg, Fg = ellipsoid(A(0, yc - .006, zc), A(.013, .006, .017), n1, n2)
    out.append(piece(Vg, Fg, 'fit_gem', k.wbody(Vg, 'torso'), .5))
    return out


def pauldrons(k):
    """Three overlapping silver shoulder plates per side: caps of a sphere round the shoulder joint, facing up and out, each
    lower one a little bigger, with gold rims."""
    out = []
    nu, nv = (20, 6) if k.hi else (10, 4)
    for s, side in ((1, 'L'), (-1, 'R')):
        sh = k.J['UpperArm'] * A(s, 1, 1)
        for layer, (dz, dx, R, cap) in enumerate(((.034, .000, .098, 60), (.008, .014, .108, 64), (-.020, .028, .116, 68))):
            c = sh + A(s * dx, 0, dz)
            d0 = A(s * .55, 0, .84); d0 /= np.linalg.norm(d0)
            e1 = A(0, 1, 0)
            e2 = np.cross(d0, e1); e2 /= np.linalg.norm(e2)
            V = []
            for v in np.linspace(0, 1, nv):
                pol = math.radians(cap * v)
                for u in np.linspace(0, 2 * np.pi, nu, endpoint=False):
                    d = d0 * math.cos(pol) + (e1 * math.cos(u) * 1.12 + e2 * math.sin(u)) * math.sin(pol)
                    V.append(c + d * R)
            V = np.array(V + [c + d0 * R])
            F = mesh.grid_faces(nv, nu, loop=True).tolist()
            tip = len(V) - 1
            F += [(tip, j, (j + 1) % nu) for j in range(nu)]
            F = np.array(F)
            Vi = c + (V - c) * (1 - .06)                           # a thin second skin underneath
            VV = np.concatenate([V, Vi])
            FF = np.concatenate([F, F[:, ::-1] + len(V)])
            last = (nv - 1) * nu
            Ecl = []
            for j in range(nu):
                a0, a1 = last + j, last + (j + 1) % nu
                Ecl += [(a0, a1, a1 + len(V)), (a0, a1 + len(V), a0 + len(V))]
            FF = np.concatenate([FF, Ecl])
            fn = np.cross(VV[FF[:, 1]] - VV[FF[:, 0]], VV[FF[:, 2]] - VV[FF[:, 0]])
            fc = VV[FF].mean(1)
            isin = np.r_[np.zeros(len(F), bool), np.ones(len(F), bool), np.zeros(len(Ecl), bool)]
            want = np.where(isin[:, None], c - fc, fc - c)
            flip = (fn * want).sum(1) < 0
            FF[flip] = FF[flip][:, ::-1]
            vi = np.r_[np.repeat(np.arange(nv), nu), nv, np.repeat(np.arange(nv), nu), nv][FF].max(1)
            mat = np.where((vi >= nv - 1) & (vi < nv), 'fit_gold', 'fit_silver').tolist()
            W = k.wbody(VV, 'arm' + side)
            tor = k.wbody(VV, 'torso')
            for n in set(W) | set(tor):
                W[n] = np.asarray(W.get(n, 0), float) * .5 + np.asarray(tor.get(n, 0), float) * .5
            out.append(piece(VV, FF, mat, W))
    return out


def vambraces(k):
    """Silver forearm guards with gold rims, flaring a little at the wrist."""
    out = []
    nr = 18 if k.hi else 8
    for s, side in ((1, 'L'), (-1, 'R')):
        M = A(s, 1, 1)
        p0, p1, p2 = k.J['UpperArm'] * M, k.J['LowerArm'] * M, k.J['Hand'] * M
        ax = p2 - p1
        L = np.linalg.norm(ax); ax /= L
        up = np.cross(ax, A(0, 1, 0)); up /= np.linalg.norm(up)
        fw = np.cross(up, ax)
        ts = np.linspace(.30, 1.02, 6 if k.hi else 3)
        pr = np.interp(ts, [.30, .80, 1.02], [.048, .044, .052])
        V = []
        for t, r in zip(ts, pr):
            for b in np.linspace(0, 2 * np.pi, nr, endpoint=False):
                V.append(p1 + ax * L * t + (up * math.cos(b) + fw * math.sin(b)) * r)
        V = np.array(V)
        cen = lambda q: p1 + ((q - p1) @ ax)[:, None] * ax
        F = orient_out(V, grid(V, len(ts), nr), cen)
        Vi = V - (V - cen(V)) / np.linalg.norm(V - cen(V), axis=1, keepdims=True) * .003
        VV = np.concatenate([V, Vi])
        FF = np.concatenate([F, F[:, ::-1] + len(V)])
        ring = np.concatenate([np.repeat(np.arange(len(ts)), nr)] * 2)[FF]
        mat = np.where((ring.min(1) == 0) | (ring.max(1) == len(ts) - 1), 'fit_gold', 'fit_silver').tolist()
        out.append(piece(VV, FF, mat, k.wbody(VV, 'arm' + side)))
        out[-1].axis = (p1, ax)
    return out


def belt(k):
    out = []
    na = 48 if k.hi else 18
    zw = E(1.00)
    zs = (zw - .022, zw - .020, zw + .020, zw + .022)
    V = []
    for j, z in enumerate(zs):
        for a in np.linspace(0, 360, na, endpoint=False):
            r = k.outer(a, z) + (.028 if j in (1, 2) else .024)
            V.append(A(math.sin(math.radians(a)) * r, -math.cos(math.radians(a)) * r, z))
    V = np.array(V)
    F = orient_out(V, grid(V, 4, na), axis_of)
    out.append(piece(V, F, 'fit_leather', k.wbody(V, 'torso')))
    n1, n2 = (12, 6) if k.hi else (6, 3)
    yf = -(k.outer(0, zw) + .032)
    Vg, Fg = ellipsoid(A(0, yf, zw), A(.026, .007, .022), 6, n2)
    out.append(piece(Vg, Fg, 'fit_gold', k.wbody(Vg, 'torso')))
    Vg, Fg = ellipsoid(A(0, yf - .006, zw), A(.013, .006, .012), n1, n2)
    out.append(piece(Vg, Fg, 'fit_gem', k.wbody(Vg, 'torso'), .5))
    return out


def tabard(k):
    """Knee-long panels from the belt: front (with a red under-panel showing in a slit), back, and one at each side; navy with
    gold trim, two-sided."""
    out = []
    zw = E(1.00) - .018
    hem = E(.50)
    for name, a0, a1, off, fl, mo in (('front_l', 6, 44, .030, .10, 'fit_navy2'), ('front_r', -44, -6, .030, .10, 'fit_navy2'),
                                      ('side_l', 48, 132, .026, .16, 'fit_navy2'), ('side_r', -132, -48, .026, .16, 'fit_navy2'),
                                      ('back', 136, 224, .030, .12, 'fit_navy2'), ('red', -12, 12, .018, .06, 'fit_red')):
        na = (14 if k.hi else 5) if name != 'red' else (6 if k.hi else 3)
        rows = 10 if k.hi else 4
        zs = np.linspace(zw, hem - (.02 if name == 'red' else 0) + (.04 if name.startswith('side') else 0), rows)
        angs = [np.linspace(a0, a1, na)] * rows
        V = _rings(k, zs, angs, off, fl, zw)
        VV, FF, outer, edge, ri, ci = _shell(V, .003, close_rows=(rows - 1,), close_cols=(0, na - 1))
        fix, fj, fjx = ri[FF].max(1), ci[FF].min(1), ci[FF].max(1)
        trim = (fix >= rows - 1) | (fj == 0) | (fjx == na - 1)
        inner = 'fit_red_in' if name == 'red' else 'fit_navy'
        mat = np.where(edge | (trim & outer & (name != 'red')), 'fit_gold', np.where(outer, mo, inner)).tolist()
        out.append(piece(VV, FF, mat, k.wskirt(VV, zw)))
    return out


def knees_and_boots(k):
    out = []
    B = k.B
    top = E(.40)
    keep = B.V[:, 2] < top
    F = B.F[keep[B.F].all(1)]
    used = np.unique(F)
    remap = -np.ones(len(B.V), int); remap[used] = np.arange(len(used))
    N = mesh.normals(B.V, B.F)[used]
    V = B.V[used] + N * .009
    V[:, 2] = np.maximum(V[:, 2], 0.0)
    W = B.mesh_weights()
    q = piece(V, remap[F], 'fit_boot', {n: W[used, j] for j, n in enumerate(k.names) if W[used, j].any()})
    q.axis = 'legs'
    out.append(q)
    n1, n2 = (14, 7) if k.hi else (6, 3)
    for s, side in ((1, 'L'), (-1, 'R')):
        kn = k.J['LowerLeg'] * A(s, 1, 1)
        hit = B.tree.ray_cast(Vector((kn[0], -.3, kn[2])), Vector((0, 1, 0)), .5)
        yf = (hit[0][1] if hit[0] is not None else kn[1] - .05)
        Vk, Fk = ellipsoid(A(kn[0], yf - .006, kn[2] + .006), A(.050, .030, .058), n1, n2)
        Vk[:, 1] = np.minimum(Vk[:, 1], yf + .012)
        out.append(piece(Vk, Fk, 'fit_silver', k.wbody(Vk, 'leg' + side)))
        Vg, Fg = ellipsoid(A(kn[0], yf - .034, kn[2] + .006), A(.016, .006, .018), 6, 3)
        out.append(piece(Vg, Fg, 'fit_gold', k.wbody(Vg, 'leg' + side), .5))
        # boot cuff
        x0 = kn[0]
        zs = (top - .030, top - .026, top + .004, top + .010)
        na = 24 if k.hi else 10
        Vc = []
        for j, z in enumerate(zs):
            for a in np.linspace(0, 2 * np.pi, na, endpoint=False):
                d = Vector((math.sin(a), -math.cos(a), 0))
                o = Vector((x0, .01, z)) + d * .2
                h = B.tree.ray_cast(o, -d, .2)
                r = (.2 - h[3]) if h[0] is not None else .05
                r += .016 if j in (1, 2) else .011
                Vc.append(A(x0 + math.sin(a) * r, .01 - math.cos(a) * r, z))
        Vc = np.array(Vc)
        Fc = orient_out(Vc, mesh.grid_faces(4, na, loop=True), lambda q: np.stack([np.full(len(q), x0), np.full(len(q), .01), q[:, 2]], 1))
        out.append(piece(Vc, Fc, 'fit_leather', k.wbody(Vc, 'leg' + side)))
    return out


def cape(k):
    """Long red cape from under the pauldrons down the back to above the ankles, wrapping to the sides, soft folds, a gold
    hem band, a gold cross on the back. Two-sided (red outside, darker red inside)."""
    out = []
    na, rows = (36, 18) if k.hi else (14, 7)
    th = np.linspace(100, 260, na)
    top = k.J['Neck'][2] - .050
    zs = np.linspace(top, E(.10), rows)
    V = np.zeros((rows, na, 3))
    for i, z in enumerate(zs):
        u = i / (rows - 1)
        for j, a in enumerate(th):
            sa = abs(math.sin(math.radians(a)))
            r_back = k.outer(a, min(max(z, E(1.20)), top), R0=.5) + .030 + .040 * sa         # over the shoulder blades
            r = r_back + u ** 1.2 * .15 + .030 * u ** .8 * math.cos(math.radians(a) * 9)
            if z > E(1.0): r = max(r, k.outer(a, z, R0=.5) + .028)
            x = math.sin(math.radians(a)) * r * (1 + .25 * u)
            V[i, j] = (x, -math.cos(math.radians(a)) * r, z - .012 * u * sa)
    VV, FF, outer, edge, ri, ci = _shell(V, .004, close_rows=(rows - 1,), close_cols=(0, na - 1))
    fix = ri[FF].max(1)
    mat = np.where(edge | ((fix >= rows - 1) & outer), 'fit_gold', np.where(outer, 'fit_red', 'fit_red_in')).tolist()
    out.append(piece(VV, FF, mat, wcape(k, VV, top)))
    # gold cross on the back, at about shoulder-blade height
    i0 = int(rows * .28)
    j0 = na // 2
    p = V[i0, j0 - 1:j0 + 2].max(0) * (0, 1, 0) + V[i0, j0] * (1, 0, 1)        # on the outermost of the folds there
    nrm = p * (1, 1, 0); nrm /= np.linalg.norm(nrm)
    t1, t2 = A(1, 0, 0), A(0, 0, 1)
    pts = []
    for (x, z) in ((0, .09), (.012, .02), (.05, .008), (.012, -.004), (0, -.10), (-.012, -.004), (-.05, .008), (-.012, .02)):
        pts.append(p + nrm * .016 + t1 * x + t2 * z)
    Vx = np.array([p + nrm * .016] + pts)
    Fx = np.array([(0, 1 + q, 1 + (q + 1) % 8) for q in range(8)])
    Fx = orient_out(Vx, Fx, axis_of)
    out.append(piece(Vx, Fx, 'fit_gold', wcape(k, Vx, top), .2))
    return out


def outfit(B, J, CH, lod='h', s=.95):
    global S
    S = s
    k = Kit(B, J, CH, lod)
    return (tunic(k) + [trousers(k)] + breastplate(k) + pauldrons(k) + vambraces(k) + belt(k) + tabard(k) + knees_and_boots(k) + cape(k))


CLOTH = ['fit_navy', 'fit_navy2', 'fit_red', 'fit_red_in', 'fit_leather', 'fit_boot']
CELL = {m: (i % 3, i // 3) for i, m in enumerate(CLOTH)}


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
    cw, ch = n // 3, n // 2
    img = np.zeros((n, n, 3))
    yy, xx = np.mgrid[0:ch, 0:cw]
    U, Vv = (xx + .5) / cw, 1 - (yy + .5) / ch
    def lerp(a, b, t): return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * np.asarray(t)[..., None]
    fold = .5 + .5 * np.cos(U * 2 * np.pi * 8)
    grain = np.random.default_rng(3).random((ch, cw))
    t = {}
    t['fit_navy'] = lerp(lerp((44, 48, 86), (30, 32, 62), Vv), (58, 64, 110), .25 * np.clip(np.cos(U * 2 * np.pi), 0, 1) ** 6)
    t['fit_navy2'] = lerp(lerp((56, 62, 112), (36, 40, 80), Vv), (26, 28, 58), .2 * fold * Vv)
    t['fit_red'] = lerp(lerp((170, 40, 48), (126, 22, 32), Vv), (96, 14, 24), .35 * fold ** 2 * (.4 + .6 * Vv))
    t['fit_red_in'] = lerp((118, 22, 32), (90, 14, 24), Vv)
    t['fit_leather'] = lerp(lerp((120, 72, 40), (88, 50, 28), Vv), (66, 36, 20), .25 * grain)
    t['fit_boot'] = lerp(lerp((86, 56, 40), (52, 32, 22), Vv), (110, 76, 56), .4 * np.clip(np.cos(U * 2 * np.pi), 0, 1) ** 6)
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
            uv[vi] = ((cx + .02 + .96 * u[vi]) / 3, 1 - (cy + .02 + .96 * v[vi]) / 2)
        p.uv = uv
        p.mat = ['fit_cloth' if m in CELL else m for m in mats]
    return img[::-1]


def sword(lod='h'):
    """His sword (prop): a long silver blade with a fuller, a gold crossguard with a blue gem, a dark grip, a gold pommel.
    Grip centre at z 0 along +Z; -> (V, F, mats)."""
    V, F, M = [], [], []

    def box_loft(prof, mat, n=4):
        base = len(V)
        for z, w, t in prof:
            V.extend([A(-w, -t, z), A(0, -t * 1.4, z), A(w, -t, z), A(w, t, z), A(0, t * 1.4, z), A(-w, t, z)])
        m = 6
        G = mesh.grid_faces(len(prof), m, loop=True) + base
        F.extend(G.tolist()); M.extend([mat] * len(G))
    # blade: from the guard (z .07) to the tip (z .95)
    box_loft([(.070, .024, .004), (.80, .022, .004), (.90, .014, .003), (.955, .001, .001)], 'fit_silver')
    # grip
    nr = 10 if lod == 'h' else 6
    base = len(V)
    for z, r in ((-.115, .016), (-.105, .022), (-.095, .014), (.040, .013), (.050, .013)):
        for b in np.linspace(0, 2 * np.pi, nr, endpoint=False):
            V.append(A(math.cos(b) * r, math.sin(b) * r, z))
    G = mesh.grid_faces(5, nr, loop=True) + base
    F.extend(G.tolist()); M.extend(['fit_gold'] * nr * 2 + ['fit_gold'] * nr * 2 + ['fit_boot'] * nr * 2 + ['fit_gold'] * nr * 2)
    # crossguard: a bar with pointed ends
    b = len(V)
    for x, w in ((-.11, .002), (-.08, .010), (0, .016), (.08, .010), (.11, .002)):
        V.extend([A(x, -.010, .055 - w), A(x, -.010, .055 + w), A(x, .010, .055 + w), A(x, .010, .055 - w)])
    G = (mesh.grid_faces(5, 4, loop=True) + b).tolist()
    F.extend(G); M.extend(['fit_gold'] * len(G))
    V_, F_ = ellipsoid(A(0, -.010, .058), A(.012, .006, .014), 8, 4)
    F.extend((F_ + len(V)).tolist()); V.extend(list(V_)); M.extend(['fit_gem'] * len(F_))
    V, F = np.array(V), np.array(F)
    c = V[F].mean(1)
    ax = np.stack([np.zeros(len(c)), np.zeros(len(c)), c[:, 2]], 1)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    ref = ax.copy()
    gem = np.array([m == 'fit_gem' for m in M])
    ref[gem] = A(0, -.010, .058)
    guard = np.array([i >= 0 for i in range(len(F))]) & (np.abs(c[:, 2] - .055) < .02) & (np.abs(c[:, 0]) > .02)
    ref[guard] = np.stack([c[guard, 0], np.zeros(guard.sum()), np.full(guard.sum(), .055)], 1)
    flip = (fn * (c - ref)).sum(1) < 0
    F[flip] = F[flip][:, ::-1]
    return V, F, M
