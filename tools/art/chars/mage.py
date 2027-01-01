"""Character 4, the "Genius Mage Girl": big blue wizard hat, round glasses, outfit fit4, staff, check pictures and the
Unity files. Run after `python build_head.py 4 save` (needs head4.blend).   python mage.py [OUT_DIR]
Same recipe as hat0.py (character 0): the hat is built on the head set at the elder's height, then everything goes onto
the child skeleton (body x0.72 tall, x0.80 wide, head set x1.25 about the chin), the outfit is made on that skeleton, the
hair is pushed out of the outfit, then the files:
  genius_mage_girl.blend  (rig, head4 eyes4 brows4 hair4 hair4_hat hat4 glasses4 fit4, _h and _l, staff4; maps packed)
  genius_mage_girl.glb / genius_mage_girl_phone.glb (glTFast), genius_mage_girl.fbx (Humanoid avatar, textures embedded)
  genius_mage_girl.png (whole, front, side, back, face) and genius_mage_girl_phone.png."""

import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['CHAR'] = '4'
OUT = os.path.abspath(sys.argv[1]) if sys.argv[1:] else HERE
NAME = 'genius_mage_girl'
import numpy as np, bpy
bpy.ops.wm.open_mainfile(filepath=HERE + '/head4.blend')
import toon, body, mesh, char4
from mathutils import Vector
from mathutils.bvhtree import BVHTree

toon.setup(samples=int(os.environ.get('SPP', 9)))
rg = bpy.data.objects['rig']
HAT = char4.HAT
T = math.radians(HAT['tilt'])
C0 = np.array((0, .008, HAT['z']))
EU, EV, EN = np.array((1., 0, 0)), np.array((0, math.cos(T), -math.sin(T))), np.array((0, math.sin(T), math.cos(T)))
HAIR_HAT = [o for o in bpy.data.objects if o.name.startswith('hair4_hat')]


def _band():
    """Radius of the hat's band round its axis, following the pressed hair (hair4_hat_h) all round, 2 mm off it."""
    o = bpy.data.objects['hair4_hat_h']
    V = np.array([v.co for v in o.data.vertices])
    q = V - C0
    hgt, u, v = q @ EN, q @ EU, q @ EV
    near = np.abs(hgt) < .006
    ang = np.arctan2(u[near], -v[near]) % (2 * np.pi)
    rad = np.hypot(u[near], v[near])
    nb = 72
    r = np.zeros(nb)
    for i in range(nb):
        m = np.abs(((ang - (i + .5) * 2 * np.pi / nb) + np.pi) % (2 * np.pi) - np.pi) < 2 * np.pi / nb
        r[i] = np.percentile(rad[m], 98) if m.sum() > 3 else np.nan
    ok = ~np.isnan(r)
    r = np.interp(np.arange(nb), np.nonzero(ok)[0], r[ok], period=nb)
    r = np.convolve(np.r_[r[-3:], r, r[:3]], np.ones(5) / 5, 'same')[3:-3] + .0020
    return lambda a: np.interp((np.asarray(a) % (2 * np.pi)) / (2 * np.pi) * nb - .5, np.arange(nb), r, period=nb)


RB = _band()
# brim profile (scale of the band radius, height above the band plane): underside out, round the rim, top back in
BRIM_UNDER = [(1.00, -.004), (1.14, -.007), (1.34, -.009), (1.56, -.010), (1.76, -.009), (1.90, -.006)]
BRIM_RIM = [(1.955, -.003), (1.970, .001), (1.955, .005)]
BRIM_TOP = [(1.88, .002), (1.70, -.002), (1.48, -.003), (1.26, -.001), (1.10, .004), (1.02, .010)]


def brim_under_z(k):
    ks, zs = zip(*BRIM_UNDER)
    return np.interp(k, ks, zs)


def droop(a, k):
    """The brim dips a little at the front and the back, lifts a little at the sides; more towards the rim."""
    e = np.clip((k - 1.1) / .75, 0, 1) ** 1.3
    return e * (-.006 * np.cos(2 * a) - .002)


def hat(lod):
    na = 48 if lod == 'h' else 20
    a = np.linspace(0, 2 * np.pi, na, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    rb = RB(a)
    parts = []

    def ring_at(k, h):
        return C0 + EU * (rb * k * s)[:, None] + EV * (-rb * k * c)[:, None] + EN * (h + droop(a, k))[:, None]
    # ---- brim: one closed band of rows (underside, rim, top)
    prof = BRIM_UNDER + BRIM_RIM + BRIM_TOP
    rows = [ring_at(k, h) for k, h in prof]
    V = np.concatenate(rows)
    nr = len(rows)
    F = []
    for i in range(nr - 1):
        for j in range(na):
            p, q = i * na + j, i * na + (j + 1) % na
            F += [(p, q, q + na), (p, q + na, p + na)]
    F = np.array(F)
    cen = C0 + EN * .0
    # faces point away from the brim's middle surface
    mid = lambda P: C0 + EU * ((P - C0) @ EU)[:, None] + EV * ((P - C0) @ EV)[:, None] + EN * (((P - C0) @ EN).clip(-.02, .0) * 0 - .004)[:, None]
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    fc = V[F].mean(1)
    ri = np.repeat(np.arange(nr), na)[F].min(1)
    under_row = ri < len(BRIM_UNDER) - 1
    top_row = ri >= len(BRIM_UNDER) + len(BRIM_RIM)
    want = np.where(under_row[:, None], -EN, np.where(top_row[:, None], EN, (fc - C0) * (1, 1, 0)))
    flip = (fn * want).sum(1) < 0
    F[flip] = F[flip][:, ::-1]
    gold = (ri >= len(BRIM_UNDER) - 2) & (ri <= len(BRIM_UNDER) + len(BRIM_RIM))       # the rim's gold edge
    mat = np.where(gold, 'hat_gold', np.where(under_row, 'hat_under', 'hat_blue')).tolist()
    u = np.tile(a / (2 * np.pi), nr)
    col = np.tile((0, 0, 0, 1), (len(V), 1)).astype(float)
    col[:na, 3] = .15
    parts.append(mesh.Piece(V, F, np.stack([u, np.repeat(np.linspace(0, 1, nr), na)], 1), mat, col, 'Head', mesh.normals(V, F)))
    # ---- crown: a cone along a spine that bends back and flops at the tip
    n = 17 if lod == 'h' else 9
    L = .200
    t = np.linspace(0, 1, n)
    P = [C0 + EN * .008]
    D = [EN]
    for i in range(1, n):
        th = math.radians(6 * t[i] + 135 * t[i] ** 2.3)                  # from up towards the back
        d = EN * math.cos(th) + EV * math.sin(th)
        side = EU * .10 * math.sin(math.pi * t[i] ** 2) * t[i]           # a little twist sideways near the tip
        d = d + side
        d /= np.linalg.norm(d)
        P.append(P[-1] + d * L / (n - 1))
        D.append(d)
    rows = []
    for i in range(n):
        ti = t[i]
        k = 1.03 * (1 - ti) ** .85 * (1 + .12 * math.sin(math.pi * min(1, ti * 1.5)) * (ti < .67)) + .004 * (ti > .98)
        circ = ti ** .6                                             # the band's oval turns into a round cone
        rr = (rb * (1 - circ) + rb.mean() * circ) * k
        wr = 1 + .035 * np.sin(3 * a + 9 * ti) * ti + .02 * np.sin(5 * a - 4 * ti) * ti      # soft dents, like felt
        e2 = np.cross(D[i], EU); e2 /= np.linalg.norm(e2)
        e1 = np.cross(e2, D[i])
        rows.append(P[i] + e1 * (rr * wr * s)[:, None] - e2 * (rr * wr * c)[:, None])
    V = np.concatenate(rows + [(P[-1] + D[-1] * .004)[None]])
    F = []
    for i in range(n - 1):
        for j in range(na):
            p, q = i * na + j, i * na + (j + 1) % na
            F += [(p, q, q + na), (p, q + na, p + na)]
    tip = len(V) - 1
    F += [((n - 1) * na + j, (n - 1) * na + (j + 1) % na, tip) for j in range(na)]
    F = np.array(F)
    ref = np.concatenate([np.repeat(np.array(P), na, 0), [P[-1]]])
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    flip = (fn * (V[F].mean(1) - ref[F[:, 0]])).sum(1) < 0
    F[flip] = F[flip][:, ::-1]
    ti = np.r_[np.repeat(t, na), 1][F].min(1)
    mat = np.where(ti < .018, 'hat_gold', np.where(ti < .085, 'hat_ribbon', np.where(ti < .100, 'hat_gold', 'hat_blue'))).tolist()
    col = np.tile((0, 0, 0, 1), (len(V), 1)).astype(float)
    parts.append(mesh.Piece(V, F, np.stack([np.r_[np.tile(a / (2 * np.pi), n), .5], np.r_[np.repeat(t, na), 1]], 1), mat, col, 'Head', mesh.normals(V, F)))
    # ---- the emblem on the band's front: a gold eight-pointed star round a blue diamond gem
    i_b = int(.05 * (n - 1))
    front = rows[i_b][0]
    e2 = np.cross(D[i_b], EU); e2 /= np.linalg.norm(e2)
    out = -e2                                                       # forward
    up = D[i_b]
    c0 = front + out * .0030
    pts = [c0 + out * .0050]
    for q in range(16):
        ang = q * math.pi / 8
        r = .0380 if q % 4 == 0 else (.0200 if q % 2 == 0 else .0125)
        pts.append(c0 + (EU * math.sin(ang) + up * math.cos(ang) * 1.05) * r)
    pts.append(c0 - out * .0020)
    G = np.array(pts)
    GF = [(0, 1 + q, 1 + (q + 1) % 16) for q in range(16)] + [(17, 1 + (q + 1) % 16, 1 + q) for q in range(16)]
    GF = np.array(GF)
    parts.append(mesh.Piece(G, GF, np.full((len(G), 2), .5), 'hat_gold', (0, 0, 0, .5), 'Head', mesh.normals(G, GF)))
    c1 = c0 + out * .0050
    G = np.array([c1 + EU * .0125, c1 + up * .0150, c1 - EU * .0125, c1 - up * .0150, c1 + out * .0070, c1 - out * .0030])
    GF = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)])
    parts.append(mesh.Piece(G, GF, np.full((6, 2), .5), 'hat_gem', (0, 0, 0, .5), 'Head', mesh.normals(G, GF)))
    return parts


def press_under_brim(o, clear=.003):
    """Hair under the brim stays under it: points above the brim's underside (inside its rim) are moved down along the hat axis."""
    me = o.data
    V = np.array([v.co for v in me.vertices])
    q = V - C0
    hgt, u, v = q @ EN, q @ EU, q @ EV
    ang = np.arctan2(u, -v)
    k = np.hypot(u, v) / RB(ang)
    lim = brim_under_z(np.clip(k, 1.0, 1.9)) + droop(ang, k) - clear
    hit = (k > .98) & (k < 1.9) & (hgt > lim) & (hgt < .03)
    V[hit] -= EN * (hgt[hit] - lim[hit])[:, None]
    me.vertices.foreach_set('co', V.astype('f4').ravel())
    me.update()
    return int(hit.sum())


for o in HAIR_HAT: print('hair pressed under the brim:', o.name, press_under_brim(o))
HCOL = dict(hat_blue=(.028, .105, .58), hat_under=(.012, .040, .30), hat_ribbon=(.010, .030, .22), hat_gold=(.83, .50, .11), hat_gem=(.04, .50, .95))
mats = {k: toon.material(k, 'metal' if k == 'hat_gold' else 'gem' if k == 'hat_gem' else 'cloth', color=v) for k, v in HCOL.items()}
HATS = {lod: mesh.build(f'hat4_{lod}', hat(lod), mats, rg) for lod in 'hl'}

# ---------- child proportions (as hat0.py) ----------
import rig
S, SX = .72, .80
J0 = rig.joints()
DN = J0['Neck'][2] * (1 - S) + .060
HS, PV = 1.10, 1.50                                   # this sheet's girl is less chibi than character 0 (5 heads tall)
HEAD_J = ('Head', 'HeadTop', 'HeadCentre', 'Eye')
body_pt = lambda p: rig.A(p[0] * SX, p[1] * SX, p[2] * S)
head_pt = lambda p: rig.A(p[0] * HS, .008 + (p[1] - .008) * HS, PV + (p[2] - PV) * HS - DN)


def follow(P):
    P = np.atleast_2d(np.asarray(P, float))
    t = np.clip((1.56 - P[:, 2]) / .30, 0, 1)
    t = (t * t * (3 - 2 * t))[:, None]
    hd = np.stack([P[:, 0] * HS, .008 + (P[:, 1] - .008) * HS, PV + (P[:, 2] - PV) * HS - DN], 1)
    bd = P * (.98, .96, S)
    return hd * (1 - t) + bd * t


JC = {k: head_pt(v) if k in HEAD_J else body_pt(v) for k, v in J0.items()}
CH = char4.chains(rig.chains(J0))
for n, (names, parent, pts, axis) in list(CH.items()):
    CH[n] = (names, parent, [rig.A(*follow(p)[0]) if parent == 'Head' else body_pt(p) for p in pts], axis)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
for o in meshes:
    me = o.data
    blocks = list(me.shape_keys.key_blocks) if me.shape_keys else []
    for d in [me.vertices] + [b.data for b in blocks]:
        co = np.zeros(len(me.vertices) * 3, 'f4')
        d.foreach_get('co', co)
        # the hat is rigid on the head: it moves with the head's scale only (no blend into the body below the chin)
        P = co.reshape(-1, 3)
        new = np.stack([P[:, 0] * HS, .008 + (P[:, 1] - .008) * HS, PV + (P[:, 2] - PV) * HS - DN], 1) if o.name.startswith('hat4') else follow(P)
        d.foreach_set('co', new.astype('f4').ravel())
    me.update()
rg = rig.build(J=JC, chain=CH)
for o in meshes:
    o.parent = rg
    for md in o.modifiers:
        if md.type == 'ARMATURE': md.object = rg
rg['variant'] = 'child: body x%.2f (width x%.2f), head set moved down %.3f m, x%.2f' % (S, SX, DN, HS)
print('child rig: height %.3f m, eye at z %.3f' % (JC['HeadTop'][2], JC['Eye'][2]))


# ---------- round glasses, in front of the eyes, on the Head bone ----------
def glasses(lod):
    E = bpy.data.objects['eyes4_h']
    V = np.array([v.co for v in E.data.vertices])
    Hd = bpy.data.objects['head4_h']
    tree = BVHTree.FromPolygons([v.co[:] for v in Hd.data.vertices], [p.vertices[:] for p in Hd.data.polygons])
    nu, nv = (28, 6) if lod == 'h' else (14, 4)
    VV, FF, MM = [], [], []
    inner = {}
    for s in (1, -1):
        e = V[(V[:, 0] * s) > .004]
        cx, cz = (e[:, 0].max() + e[:, 0].min()) / 2, (e[:, 2].max() + e[:, 2].min()) / 2 - .002
        r = max(e[:, 0].max() - e[:, 0].min(), e[:, 2].max() - e[:, 2].min()) / 2 * 1.02 + .006
        ys = [e[:, 1].min()]                                  # the eye sockets are open: sample the brow, cheek and outer corner
        for dx, dz in ((0, r + .004), (0, -r - .004), (s * (r + .004), 0)):
            hit = tree.ray_cast(Vector((cx + dx, -.5, cz + dz)), Vector((0, 1, 0)))
            if hit[0] is not None and hit[0][1] < 0: ys.append(hit[0][1])
        y = min(ys) - .006
        c = np.array((cx, y, cz))
        inner[s] = (c, r)
        base = len(VV)
        for u in np.linspace(0, 2 * np.pi, nu, endpoint=False):
            d = np.array((math.sin(u), 0, math.cos(u)))
            for w in np.linspace(0, 2 * np.pi, nv, endpoint=False):
                tube = .0024
                VV.append(c + d * (r + math.cos(w) * tube) + np.array((0, math.sin(w) * tube * 1.3, 0)))
        G = mesh.grid_faces(nu, nv, loop=True).tolist()
        for j in range(nv):                                    # close the ring
            a0, a1 = base + (nu - 1) * nv + j, base + (nu - 1) * nv + (j + 1) % nv
            G += [(a0 - base, j, (j + 1) % nv), (a0 - base, (j + 1) % nv, a1 - base)]
        FF += [(base + f[0], base + f[1], base + f[2]) for f in G]
        MM += ['glass_frame'] * len(G)
        # the arm: from the ring's outer side straight back towards the ear (into the hair)
        p0 = c + np.array((s * r, .002, .003))
        p1 = p0 + np.array((s * .010, .070, .004))
        b = len(VV)
        for p in (p0, p1):
            for w in np.linspace(0, 2 * np.pi, 4, endpoint=False):
                VV.append(p + np.array((math.cos(w) * .0018, 0, math.sin(w) * .0018)))
        FF += [(b + i, b + (i + 1) % 4, b + 4 + (i + 1) % 4) for i in range(4)] + [(b + i, b + 4 + (i + 1) % 4, b + 4 + i) for i in range(4)]
        MM += ['glass_frame'] * 8
    # the bridge: a low arch between the rings
    (cl, rl), (cr, rr_) = inner[1], inner[-1]
    a, b_ = cl + np.array((-rl, 0, .002)), cr + np.array((rr_, 0, .002))
    m = 8 if lod == 'h' else 4
    base = len(VV)
    for i in range(m + 1):
        tt = i / m
        p = a * (1 - tt) + b_ * tt + np.array((0, -.002 * math.sin(math.pi * tt), .005 * math.sin(math.pi * tt)))
        for w in np.linspace(0, 2 * np.pi, 4, endpoint=False):
            VV.append(p + np.array((0, math.cos(w) * .0016, math.sin(w) * .0016)))
    FF += [(base + i * 4 + j, base + i * 4 + (j + 1) % 4, base + (i + 1) * 4 + (j + 1) % 4) for i in range(m) for j in range(4)]
    FF += [(base + i * 4 + j, base + (i + 1) * 4 + (j + 1) % 4, base + (i + 1) * 4 + j) for i in range(m) for j in range(4)]
    MM += ['glass_frame'] * (m * 8)
    VV, FF = np.array(VV), np.array(FF)
    # faces outward from their own local middles: flip by the normal test against the nearest ring/arm centre line
    fn = np.cross(VV[FF[:, 1]] - VV[FF[:, 0]], VV[FF[:, 2]] - VV[FF[:, 0]])
    fc = VV[FF].mean(1)
    ref = np.zeros_like(fc)
    for i, f in enumerate(FF):
        ref[i] = VV[f].mean(0)
    # ring tubes: use the ring's circle point nearest the face
    for s in (1, -1):
        c, r = inner[s]
        d = fc - c
        d[:, 1] = 0
        on = np.abs(np.linalg.norm(d, axis=1) - r) < .004
        ref[on] = c + d[on] / np.maximum(np.linalg.norm(d[on], axis=1, keepdims=True), 1e-9) * r
    flip = (fn * (fc - ref)).sum(1) < 0
    FF[flip] = FF[flip][:, ::-1]
    return mesh.Piece(VV, FF, None, MM, (0, 0, 0, .35), 'Head', mesh.normals(VV, FF))


gmats = dict(glass_frame=toon.material('glass_frame', 'metal', color=(.16, .07, .03)))
GLASSES = {lod: mesh.build(f'glasses4_{lod}', [glasses(lod)], gmats, rg) for lod in 'hl'}

# ---------- her outfit (fit4.py) on the child skeleton ----------
import fit4
fmats = {n: toon.material(n, kind, color=col) for n, (kind, col) in fit4.MATS.items()}
FIT = {}


def pack_image(name, a):
    a = np.concatenate([np.asarray(a, np.float32) / 255, np.ones((*a.shape[:2], 1), np.float32)], 2)
    old = bpy.data.images.get(name)
    if old: bpy.data.images.remove(old)
    i = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=False)
    i.pixels.foreach_set(np.ascontiguousarray(a).ravel())
    i.pack()
    return i


for lod, tris in (('h', 8000), ('l', 2400)):
    Bk = body.Body(elder=False, J=JC, hands=False, tris=tris)    # tights and boots are made from it
    pieces = fit4.outfit(Bk, JC, CH, lod)
    atlas = fit4.texture(pieces, 1024 if lod == 'h' else 512)
    fmats['fit_cloth'] = toon.material(f'fit4_cloth_{lod}', 'cloth', color=pack_image(f'fit4_color_{lod}', atlas))
    FIT[lod] = mesh.build(f'fit4_{lod}', pieces, fmats, rg)
    print('fit4_%s: %d tris' % (lod, sum(len(p.vertices) - 2 for p in FIT[lod].data.polygons)))


def clear_hair(hair, cloth, gap=.007):
    """Push hair points inside the outfit out past it, spreading the move over their neighbours (as hat0.py)."""
    dg = bpy.context.evaluated_depsgraph_get()
    e = cloth.evaluated_get(dg)
    tr = BVHTree.FromPolygons([v.co[:] for v in e.data.vertices], [p.vertices[:] for p in e.data.polygons])
    me = hair.data
    V = np.array([v.co for v in me.vertices])
    D = np.zeros_like(V)
    hit = np.zeros(len(V), bool)
    for i, p in enumerate(V):
        co, no, _, d = tr.find_nearest(Vector(p), .05)
        if co is not None and (Vector(p) - co).dot(no) < gap:
            D[i] = np.array(co + no * gap) - p
            hit[i] = True
    E = np.array([ed.vertices[:] for ed in me.edges])
    for _ in range(6):
        acc, cnt = np.zeros_like(V), np.zeros(len(V))
        np.add.at(acc, E[:, 0], D[E[:, 1]]); np.add.at(acc, E[:, 1], D[E[:, 0]])
        np.add.at(cnt, E[:, 0], 1); np.add.at(cnt, E[:, 1], 1)
        avg = acc / np.maximum(cnt, 1)[:, None]
        D = np.where(hit[:, None], D, np.where(np.linalg.norm(avg, axis=1, keepdims=True) > np.linalg.norm(D, axis=1, keepdims=True), avg * .8, D))
    me.vertices.foreach_set('co', (V + D).astype('f4').ravel())
    me.update()
    return int(hit.sum())


SV, SF, SM = fit4.staff('h')
STAFF = mesh.build('staff4', [mesh.Piece(SV, SF, None, SM, (0, 0, 0, 1), 'Hand_R', mesh.normals(SV, SF))], fmats, None)
STAFF['note'] = 'prop: grip at z .50 (put on Hand_R in the game); stands beside her here'
STAFF.location = (-.42, .05, 0)

for lod in 'hl':
    for nm in ('hair4_hat', 'hair4'):
        o = bpy.data.objects.get(f'{nm}_{lod}')
        if o: print('hair points pushed out of the outfit:', nm, lod, clear_hair(o, FIT[lod]))


# ---------- checks by numbers ----------
def world(o):
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg)
    return np.array([o.matrix_world @ v.co for v in e.data.vertices]), [p.vertices[:] for p in e.data.polygons]


Vh, _ = world(bpy.data.objects['hair4_hat_h'])
Vb, Fb = world(HATS['h'])
tree = BVHTree.FromPolygons(Vb.tolist(), Fb)
H = follow(np.array(char4.HEAD_C))[0]
out_n = 0
for p in Vh:
    d = p - H
    r = np.linalg.norm(d)
    hit = tree.ray_cast(Vector(H), Vector(d / r), 1.0)
    if hit[0] is not None and hit[3] < r - .0005 and p[2] > H[2]: out_n += 1
print('hair points above the head outside the hat:', out_n)
Vs, _ = world(bpy.data.objects['head4_h'])
gap = min(tree.find_nearest(Vector(p))[3] for p in Vs[Vs[:, 2] > H[2] + .03])
print('closest skin under the hat: %.1f mm' % (gap * 1000))

# ---------- files ----------
os.makedirs(OUT, exist_ok=True)
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.hide_render = o.hide_viewport = o.name.endswith('_l') or o.name == 'hair4_h'
bpy.context.preferences.filepaths.save_version = 0
cam = bpy.data.objects.get('toon_cam')
if cam: bpy.data.objects.remove(cam)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{NAME}.blend', compress=True, copy=True)

import unity
PC = ['rig', 'head4_h', 'eyes4_h', 'brows4_h', 'hair4_hat_h', 'hat4_h', 'glasses4_h', 'fit4_h', 'staff4']
PHONE = ['rig', 'head4_l', 'eyes4_l', 'brows4_l', 'hair4_hat_l', 'hat4_l', 'glasses4_l', 'fit4_l', 'staff4']
FLAT = dict(HCOL, glass_frame=(.16, .07, .03), **{n: c for n, (kind, c) in fit4.MATS.items()})
METAL = ('hat_gold', 'fit_gold', 'glass_frame', 'gold')
unity.export(f'{OUT}/{NAME}.glb', PC, rg, FLAT, METAL)
HAS_L = 'head4_l' in bpy.data.objects
if HAS_L: unity.export(f'{OUT}/{NAME}_phone.glb', PHONE, rg, FLAT, METAL)
unity.export(f'{OUT}/{NAME}.fbx', PC, rg, FLAT, METAL, fbx=True)
for nm, names in (('PC', PC), ('phone', PHONE if HAS_L else [])):
    tri = {n: sum(len(p.vertices) - 2 for p in bpy.data.objects[n].data.polygons) for n in names if n != 'rig' and n in bpy.data.objects}
    if tri: print('tris %s: %d  %s' % (nm, sum(tri.values()), tri))

# ---------- pictures ----------
toon.setup(samples=int(os.environ.get('SPP', 9)))
SHOW = PC[1:]
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    o.hide_render = o.name not in SHOW
    o.hide_viewport = False
    if o.name in SHOW and not o.name.startswith('eyes'):
        toon.outline(o, .8 if o.name.startswith(('head', 'glasses')) else 1.0)
top = max(JC['HeadTop'][2] + .10, Vb[:, 2].max() + .02)
mid = top / 2
shots = [toon.shot(0, 0, (0, .01, mid), top * 1.04, 600, 800)]
shots += [toon.shot(a, 0, (0, .01, mid), top * 1.04, 600, 800) for a in (90, 180)]
shots.append(toon.shot(30, 0, (0, .01, mid), top * 1.04, 600, 800))
fz = JC['Eye'][2] + .01
shots.append(toon.shot(8, 0, (0, -.03, fz), .34, 600, 800))
shots.append(toon.shot(20, 0, (0, -.03, .86), .50, 600, 800))
toon.sheet(shots, 6, f'{OUT}/{NAME}.png', ['front', 'side', 'back', '3/4', 'face', 'chest'])
if HAS_L:
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.endswith('.line')]:
        o.hide_render = o.name not in PHONE
        if o.name in PHONE and o.name.endswith('_l') and not o.name.startswith('eyes') and o.name + '.line' not in bpy.data.objects:
            toon.outline(o, .8 if o.name.startswith(('head', 'glasses')) else 1.0)
    for o in bpy.data.objects:
        if o.name.endswith('.line'): o.hide_render = o.name[:-5] not in PHONE
    shots = [toon.shot(a, 0, (0, .01, mid), top * 1.04, 600, 800) for a in (0, 90, 180)]
    toon.sheet(shots, 3, f'{OUT}/{NAME}_phone.png', ['phone: front', 'side', 'back'])
print('picture', f'{OUT}/{NAME}.png')
