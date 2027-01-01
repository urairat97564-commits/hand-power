"""Character 7, the "Knight": outfit fit7 (armour, tabard, red cape), sword, his skeleton, pictures, Unity files.
Run after `python build_head.py 7 save` (needs head7.blend).   python knight.py [OUT_DIR]
His skeleton: the elder's x0.95 tall, x0.98 wide, the head set moved down with the neck (not scaled).
  knight.blend, knight.glb / knight_phone.glb (glTFast), knight.fbx (Humanoid), knight.png, knight_phone.png"""

import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['CHAR'] = '7'
OUT = os.path.abspath(sys.argv[1]) if sys.argv[1:] else HERE
NAME = 'knight'
import numpy as np, bpy
bpy.ops.wm.open_mainfile(filepath=HERE + '/head7.blend')
import toon, body, mesh, char7
from mathutils import Vector
from mathutils.bvhtree import BVHTree

toon.setup(samples=int(os.environ.get('SPP', 9)))
rg = bpy.data.objects['rig']
# ---------- child proportions (as hat0.py) ----------
import rig
S, SX = .95, .98                                       # a young man, about 7 heads tall
J0 = rig.joints()
DN = J0['Neck'][2] * (1 - S) + .005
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
CH = char7.chains(rig.chains(J0))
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
        new = np.stack([P[:, 0] * HS, .008 + (P[:, 1] - .008) * HS, PV + (P[:, 2] - PV) * HS - DN], 1) if False else follow(P)
        d.foreach_set('co', new.astype('f4').ravel())
    me.update()
rg = rig.build(J=JC, chain=CH)
for o in meshes:
    o.parent = rg
    for md in o.modifiers:
        if md.type == 'ARMATURE': md.object = rg
rg['variant'] = 'adult: body x%.2f (width x%.2f), head set moved down %.3f m, x%.2f' % (S, SX, DN, HS)
print('child rig: height %.3f m, eye at z %.3f' % (JC['HeadTop'][2], JC['Eye'][2]))


# ---------- his outfit (fit7.py) ----------
import fit7
fmats = {n: toon.material(n, kind, color=col) for n, (kind, col) in fit7.MATS.items()}
FIT = {}


def pack_image(name, a):
    a = np.concatenate([np.asarray(a, np.float32) / 255, np.ones((*a.shape[:2], 1), np.float32)], 2)
    old = bpy.data.images.get(name)
    if old: bpy.data.images.remove(old)
    i = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=False)
    i.pixels.foreach_set(np.ascontiguousarray(a).ravel())
    i.pack()
    return i


for lod, tris in (('h', 5000), ('l', 1800)):
    Bk = body.Body(elder=True, J=JC, hands=False, tris=tris)     # trousers, tunic and boots are made from it
    pieces = fit7.outfit(Bk, JC, CH, lod, S)
    atlas = fit7.texture(pieces, 1024 if lod == 'h' else 512)
    fmats['fit_cloth'] = toon.material(f'fit7_cloth_{lod}', 'cloth', color=pack_image(f'fit7_color_{lod}', atlas))
    FIT[lod] = mesh.build(f'fit7_{lod}', pieces, fmats, rg)
    print('fit7_%s: %d tris' % (lod, sum(len(p.vertices) - 2 for p in FIT[lod].data.polygons)))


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


SV, SF, SM = fit7.sword('h')
STAFF = mesh.build('sword7', [mesh.Piece(SV, SF, None, SM, (0, 0, 0, 1), 'Hand_R', mesh.normals(SV, SF))], fmats, None)
STAFF['note'] = 'prop: grip at the origin along +Z (put on Hand_R in the game); stands beside him here'
STAFF.location = (-.55, .05, 1.08)
STAFF.rotation_euler = (math.pi, 0, 0)                    # point down, the hilt at hand height

for lod in 'hl':
    for nm in ('hair7_hat', 'hair7'):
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
        o.hide_render = o.hide_viewport = o.name.endswith('_l') or o.name.startswith('hair7_hat')
bpy.context.preferences.filepaths.save_version = 0
cam = bpy.data.objects.get('toon_cam')
if cam: bpy.data.objects.remove(cam)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{NAME}.blend', compress=True, copy=True)

import unity
PC = ['rig', 'head7_h', 'eyes7_h', 'brows7_h', 'hair7_h', 'fit7_h', 'sword7']
PHONE = ['rig', 'head7_l', 'eyes7_l', 'brows7_l', 'hair7_l', 'fit7_l', 'sword7']
FLAT = {n: c for n, (kind, c) in fit7.MATS.items()}
METAL = ('fit_gold', 'fit_silver', 'gold')
unity.export(f'{OUT}/{NAME}.glb', PC, rg, FLAT, METAL)
HAS_L = 'head7_l' in bpy.data.objects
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
