"""Character 6, the "Princess": tiara on a blue hairband, outfit fit6, scepter, her teen skeleton, pictures, Unity files.
Run after `python build_head.py 6 save` (needs head6.blend).   python princess.py [OUT_DIR]
As mage.py: the tiara is built on the head set at the elder's height, then everything goes onto her skeleton (the elder's
body x0.86 tall, x0.82 wide; the head set moved down, not scaled), the outfit is made on it, the hair is pushed out of it.
  princess.blend, princess.glb / princess_phone.glb (glTFast), princess.fbx (Humanoid), princess.png, princess_phone.png"""

import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['CHAR'] = '6'
OUT = os.path.abspath(sys.argv[1]) if sys.argv[1:] else HERE
NAME = 'princess'
import numpy as np, bpy
bpy.ops.wm.open_mainfile(filepath=HERE + '/head6.blend')
import toon, body, mesh, char6
from mathutils import Vector
from mathutils.bvhtree import BVHTree

toon.setup(samples=int(os.environ.get('SPP', 9)))
rg = bpy.data.objects['rig']
HC = np.array(char6.HEAD_C)


def tiara(lod):
    """A blue hairband over the head from ear to ear and, on its front, a gold tiara: a band with five points, the middle one
    tall round a blue diamond gem, small gems on the side points. Laid on the hair (hair6_h) by rays from the head's middle."""
    o = bpy.data.objects['hair6_h']
    tree = BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])

    def on_hair(az, el, off):
        a, e = math.radians(az), math.radians(el)
        d = np.array((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        hit = tree.ray_cast(Vector(HC + d * .30), Vector(-d), .30)
        r = (.30 - hit[3]) if hit[0] is not None else .11
        return HC + d * (r + off), d
    el_of = lambda az: 50 - 30 * (abs(az) / 95) ** 1.6                 # over the crown at the front, down to above the ears
    parts = []
    na = 40 if lod == 'h' else 16
    azs = np.linspace(-98, 98, na)
    # hairband: a strip 11 mm wide, 3 mm thick
    V = []
    for az in azs:
        for de, off in ((-2.6, .0030), (2.6, .0030), (2.6, .0005), (-2.6, .0005)):
            V.append(on_hair(az, el_of(az) + de, off)[0])
    V = np.array(V)
    F = mesh.grid_faces(na, 4, loop=True)
    ref = np.repeat(np.array([on_hair(az, el_of(az), .0018)[0] for az in azs]), 4, 0)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    flip = (fn * (V[F].mean(1) - ref[F[:, 0]])).sum(1) < 0
    F[flip] = F[flip][:, ::-1]
    parts.append(mesh.Piece(V, F, None, 'tia_band', (0, 0, 0, .4), 'Head', mesh.normals(V, F)))
    # gold band on the front half, with points
    nb = 28 if lod == 'h' else 12
    azg = np.linspace(-52, 52, nb)
    G = []
    for az in azg:
        base, d = on_hair(az, el_of(az) + 1.4, .0045)
        up = np.array((0, 0, 1.)) - d * d[2]; up /= np.linalg.norm(up)
        G += [base - up * .0035, base + up * .0035, base + up * .0035 + d * .0025, base - up * .0035 + d * .0025]
    G = np.array(G)
    GF = mesh.grid_faces(nb, 4, loop=True)
    refg = np.repeat(np.array([on_hair(az, el_of(az) + 1.4, .0058)[0] for az in azg]), 4, 0)
    fn = np.cross(G[GF[:, 1]] - G[GF[:, 0]], G[GF[:, 2]] - G[GF[:, 0]])
    flip = (fn * (G[GF].mean(1) - refg[GF[:, 0]])).sum(1) < 0
    GF[flip] = GF[flip][:, ::-1]
    parts.append(mesh.Piece(G, GF, None, 'tia_gold', (0, 0, 0, .4), 'Head', mesh.normals(G, GF)))
    for az, hgt, wid, gem in ((0, .056, .018, .015), (20, .032, .011, .008), (-20, .032, .011, .008), (38, .020, .008, .005), (-38, .020, .008, .005)):
        base, d = on_hair(az, el_of(az) + 2.4, .0060)
        up = np.array((0, 0, 1.)) - d * d[2] * .6; up /= np.linalg.norm(up)
        side = np.cross(up, d); side /= np.linalg.norm(side)
        # a flat pointed leaf shape, 3 mm thick, leaning back with the head
        P = [base - side * wid, base - side * wid * .8 + up * hgt * .45, base + up * hgt, base + side * wid * .8 + up * hgt * .45, base + side * wid]
        P = np.array(P)
        Q = np.concatenate([P + d * .0016, P - d * .0016])
        QF = [(0, 1, 2), (0, 2, 4), (2, 3, 4)]
        QF = QF + [(c + 5, b + 5, a + 5) for a, b, c in QF] + [(i, i + 5, (i + 1) % 5 + 5) for i in range(5)] + [(i, (i + 1) % 5 + 5, (i + 1) % 5) for i in range(5)]
        QF = np.array(QF)
        cen = P.mean(0)
        fn = np.cross(Q[QF[:, 1]] - Q[QF[:, 0]], Q[QF[:, 2]] - Q[QF[:, 0]])
        flip = (fn * (Q[QF].mean(1) - cen)).sum(1) < 0
        QF[flip] = QF[flip][:, ::-1]
        parts.append(mesh.Piece(Q, QF, None, 'tia_gold', (0, 0, 0, .4), 'Head', mesh.normals(Q, QF)))
        if gem:
            c = base + up * hgt * .38 + d * .003
            Gm = np.array([c + side * gem * .62, c + up * gem, c - side * gem * .62, c - up * gem, c + d * gem * .5, c - d * .001])
            GmF = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)])
            fn = np.cross(Gm[GmF[:, 1]] - Gm[GmF[:, 0]], Gm[GmF[:, 2]] - Gm[GmF[:, 0]])
            flip = (fn * (Gm[GmF].mean(1) - c)).sum(1) < 0
            GmF[flip] = GmF[flip][:, ::-1]
            parts.append(mesh.Piece(Gm, GmF, None, 'tia_gem', (0, 0, 0, .4), 'Head', mesh.normals(Gm, GmF)))
    return parts


HCOL = dict(tia_band=(.10, .22, .72), tia_gold=(.83, .50, .11), tia_gem=(.04, .50, .95))
mats = {k: toon.material(k, 'metal' if k == 'tia_gold' else 'gem' if k == 'tia_gem' else 'cloth', color=v) for k, v in HCOL.items()}
HATS = {lod: mesh.build(f'tiara6_{lod}', tiara(lod), mats, rg) for lod in 'hl'}

# ---------- child proportions (as hat0.py) ----------
import rig
S, SX = .86, .82                                       # a slim teenager: about 6.5 heads tall
J0 = rig.joints()
DN = J0['Neck'][2] * (1 - S) + .030
HS, PV = 1.00, 1.50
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
CH = char6.chains(rig.chains(J0))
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
        new = np.stack([P[:, 0] * HS, .008 + (P[:, 1] - .008) * HS, PV + (P[:, 2] - PV) * HS - DN], 1) if o.name.startswith('tiara6') else follow(P)
        d.foreach_set('co', new.astype('f4').ravel())
    me.update()
rg = rig.build(J=JC, chain=CH)
for o in meshes:
    o.parent = rg
    for md in o.modifiers:
        if md.type == 'ARMATURE': md.object = rg
rg['variant'] = 'teen: body x%.2f (width x%.2f), head set moved down %.3f m, x%.2f' % (S, SX, DN, HS)
print('child rig: height %.3f m, eye at z %.3f' % (JC['HeadTop'][2], JC['Eye'][2]))


# ---------- her outfit (fit6.py) ----------
import fit6
fmats = {n: toon.material(n, kind, color=col) for n, (kind, col) in fit6.MATS.items()}
FIT = {}


def pack_image(name, a):
    a = np.concatenate([np.asarray(a, np.float32) / 255, np.ones((*a.shape[:2], 1), np.float32)], 2)
    old = bpy.data.images.get(name)
    if old: bpy.data.images.remove(old)
    i = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=False)
    i.pixels.foreach_set(np.ascontiguousarray(a).ravel())
    i.pack()
    return i


for lod, tris in (('h', 7000), ('l', 2400)):
    Bk = body.Body(elder=False, J=JC, hands=False, tris=tris)    # tights and boots are made from it
    pieces = fit6.outfit(Bk, JC, CH, lod, S)
    atlas = fit6.texture(pieces, 1024 if lod == 'h' else 512)
    fmats['fit_cloth'] = toon.material(f'fit6_cloth_{lod}', 'cloth', color=pack_image(f'fit6_color_{lod}', atlas))
    FIT[lod] = mesh.build(f'fit6_{lod}', pieces, fmats, rg)
    print('fit6_%s: %d tris' % (lod, sum(len(p.vertices) - 2 for p in FIT[lod].data.polygons)))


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


SV, SF, SM = fit6.scepter('h')
STAFF = mesh.build('scepter6', [mesh.Piece(SV, SF, None, SM, (0, 0, 0, 1), 'Hand_R', mesh.normals(SV, SF))], fmats, None)
STAFF['note'] = 'prop: grip at z .30 (put on Hand_R in the game); stands beside her here'
STAFF.location = (-.46, .05, .35)

for lod in 'hl':
    for nm in ('hair6_hat', 'hair6'):
        o = bpy.data.objects.get(f'{nm}_{lod}')
        if o: print('hair points pushed out of the outfit:', nm, lod, clear_hair(o, FIT[lod]))


# ---------- checks by numbers ----------
def world(o):
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg)
    return np.array([o.matrix_world @ v.co for v in e.data.vertices]), [p.vertices[:] for p in e.data.polygons]


# ---------- files ----------
os.makedirs(OUT, exist_ok=True)
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.hide_render = o.hide_viewport = o.name.endswith('_l') or o.name.startswith('hair6_hat')
bpy.context.preferences.filepaths.save_version = 0
cam = bpy.data.objects.get('toon_cam')
if cam: bpy.data.objects.remove(cam)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{NAME}.blend', compress=True, copy=True)

import unity
PC = ['rig', 'head6_h', 'eyes6_h', 'brows6_h', 'hair6_h', 'tiara6_h', 'fit6_h', 'scepter6']
PHONE = ['rig', 'head6_l', 'eyes6_l', 'brows6_l', 'hair6_l', 'tiara6_l', 'fit6_l', 'scepter6']
FLAT = dict(HCOL, **{n: c for n, (kind, c) in fit6.MATS.items()})
METAL = ('tia_gold', 'fit_gold', 'gold')
unity.export(f'{OUT}/{NAME}.glb', PC, rg, FLAT, METAL)
HAS_L = 'head6_l' in bpy.data.objects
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
        toon.outline(o, .8 if o.name.startswith('head') else 1.0)
top = JC['HeadTop'][2] + .10
mid = top / 2
shots = [toon.shot(0, 0, (0, .01, mid), top * 1.04, 600, 800)]
shots += [toon.shot(a, 0, (0, .01, mid), top * 1.04, 600, 800) for a in (90, 180)]
shots.append(toon.shot(30, 0, (0, .01, mid), top * 1.04, 600, 800))
fz = JC['Eye'][2] + .01
shots.append(toon.shot(8, 0, (0, -.03, fz), .34, 600, 800))
shots.append(toon.shot(20, 0, (0, -.03, JC['Neck'][2] - .22), .55, 600, 800))
toon.sheet(shots, 6, f'{OUT}/{NAME}.png', ['front', 'side', 'back', '3/4', 'face', 'chest'])
if HAS_L:
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.endswith('.line')]:
        o.hide_render = o.name not in PHONE
        if o.name in PHONE and o.name.endswith('_l') and not o.name.startswith('eyes') and o.name + '.line' not in bpy.data.objects:
            toon.outline(o, .8 if o.name.startswith('head') else 1.0)
    for o in bpy.data.objects:
        if o.name.endswith('.line'): o.hide_render = o.name[:-5] not in PHONE
    shots = [toon.shot(a, 0, (0, .01, mid), top * 1.04, 600, 800) for a in (0, 90, 180)]
    toon.sheet(shots, 3, f'{OUT}/{NAME}_phone.png', ['phone: front', 'side', 'back'])
print('picture', f'{OUT}/{NAME}.png')
