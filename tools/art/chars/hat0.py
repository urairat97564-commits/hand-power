"""Character 0's purple beret (`hat0`), fitted to the hair, plus the check picture and the .glb.
Run after `python build_head.py 0 save` (needs head0.blend). python hat0.py [OUT_DIR]
Beret: soft pouf tilted back (char0.HAT), raised band over the brow, small stalk on top, gold-framed blue gem at the front.
The band sits on `hair0_hat` (hair pressed under the band by build_head), so below it the hair puffs out all round.
Writes into OUT_DIR (default .): magic_girl.blend (rig, head0 eyes0 brows0 hair0 hair0_hat hat0 fit2, _h and _l),
magic_girl.glb (rig + the _h set: head, hair with the beret, outfit), magic_girl.png (whole, front, side, back, face)."""

import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['CHAR'] = '0'
OUT = os.path.abspath(sys.argv[1]) if sys.argv[1:] else HERE
import numpy as np, bpy
bpy.ops.wm.open_mainfile(filepath=HERE + '/head0.blend')
import toon, body, mesh, char0
from mathutils import Vector
from mathutils.bvhtree import BVHTree

toon.setup(samples=int(os.environ.get('SPP', 9)))
rg = bpy.data.objects['rig']
HAT = char0.HAT
T = math.radians(HAT['tilt'])
C0 = np.array((0, .008, HAT['z']))
EU, EV, EN = np.array((1., 0, 0)), np.array((0, math.cos(T), -math.sin(T))), np.array((0, math.sin(T), math.cos(T)))

# the band follows the hair (hair0_hat, pressed under the band's plane by build_head) all round, 1.5 mm off it
def _band():
    o = bpy.data.objects['hair0_hat_h']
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
    r = np.convolve(np.r_[r[-3:], r, r[:3]], np.ones(5) / 5, 'same')[3:-3] + .0015
    return lambda a: np.interp((np.asarray(a) % (2 * np.pi)) / (2 * np.pi) * nb - .5, np.arange(nb), r, period=nb)


RB = _band()

# profile: (scale of the band, height above the band, shift backwards); closed at the top. Soft and puffy, overhanging at the back.
PROF = [(1.00, -.007, 0), (1.040, -.007, 0), (1.052, .002, 0), (1.040, .012, 0),       # the band
        (1.10, .019, .010), (1.22, .027, .022), (1.32, .037, .033), (1.37, .050, .041),  # pouf underside to the rounded rim
        (1.35, .064, .045), (1.24, .079, .045), (1.02, .093, .042), (.70, .102, .038), (.34, .106, .035), (0, .107, .034)]


def ring(a, r, h, d, wob=0.0):
    c, s = np.cos(a), np.sin(a)
    rb = RB(a)
    k = r * (1 + wob * np.sin(3 * a + .6) * min(1, r))    # a little soft unevenness in the pouf
    droop = -.006 * max(0, r - 1.15) / .35 * (1 - c) / 2    # the rim hangs lower at the back
    return C0 + EU * (rb * k * s)[:, None] + EV * (-rb * k * c + d)[:, None] + EN * (h + droop)[:, None]


def beret(lod):
    na = 64 if lod == 'h' else 28
    a = np.linspace(0, 2 * np.pi, na, endpoint=False)
    rows = [ring(a, r, h, d, wob=.025 if i > 4 else 0) for i, (r, h, d) in enumerate(PROF[:-1])]
    V = np.concatenate(rows + [(C0 + EN * PROF[-1][1] + EV * PROF[-1][2])[None]])
    nr = len(rows)
    F = []
    for i in range(nr - 1):
        for j in range(na):
            p, q = i * na + j, i * na + (j + 1) % na
            F += [(p, q, q + na), (p, q + na, p + na)]
    tip = len(V) - 1
    F += [((nr - 1) * na + j, (nr - 1) * na + (j + 1) % na, tip) for j in range(na)]
    F = np.array(F)
    if (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * (V[F].mean(1) - (C0 + EN * .03))).sum() < 0: F = F[:, ::-1]
    u = np.r_[np.repeat(np.arange(nr), na) / (nr - 1), 1]
    uv = np.stack([np.r_[np.tile(a, nr) / (2 * np.pi), .5], u], 1)
    col = np.tile((0, 0, 0, 1), (len(V), 1)).astype(float)     # black = keep the map colour (the purple)
    col[:na, 3] = .2                                            # no outline on the band's lower edge
    parts = [mesh.Piece(V, F, uv, 'beret', col, 'Head', mesh.normals(V, F))]
    # small stalk on top
    top = C0 + EN * .1060 + EV * .035
    b = np.linspace(0, 2 * np.pi, 8 if lod == 'h' else 5, endpoint=False)
    S = np.concatenate([top + EN * z + EU * (r * np.cos(b))[:, None] + EV * (r * np.sin(b))[:, None] for z, r in ((-.002, .0045), (.007, .0035))] + [(top + EN * .010)[None]])
    m = len(b)
    SF = [(j, (j + 1) % m, (j + 1) % m + m) for j in range(m)] + [(j, (j + 1) % m + m, j + m) for j in range(m)] + [(m + j, m + (j + 1) % m, 2 * m) for j in range(m)]
    parts.append(mesh.Piece(S, SF, np.full((len(S), 2), .5), 'beret', (0, 0, 0, .6), 'Head', mesh.normals(S, np.array(SF))))
    # gold diamond frame + blue gem at the front of the band
    front = ring(np.array([0.0]), 1.055, .003, 0)[0]
    out = np.cross(EU, EN)                                   # forward (-Y), a little up
    out = out / np.linalg.norm(out)
    for hw, hh, depth, fwd, mat in ((.0105, .0125, .0030, .0010, 'gold'), (.0068, .0084, .0030, .0038, 'gem')):
        c = front + out * fwd
        G = np.array([c + EU * hw, c + EN * hh, c - EU * hw, c - EN * hh, c + out * depth, c - out * .002])
        GF = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)])
        parts.append(mesh.Piece(G, GF, np.full((6, 2), .5), mat, (0, 0, 0, .5), 'Head', mesh.normals(G, GF)))
    return parts


mats = dict(beret=toon.material('beret', 'cloth', color=(.40, .25, .88)), gold=toon.material('gold', 'metal', color=(.83, .50, .11)), gem=toon.material('gem', 'gem', color=(.04, .50, .95)))
HATS = {lod: mesh.build(f'hat0_{lod}', beret(lod), mats, rg) for lod in 'hl'}
HATS['h']['mat_id'] = 0

# ---------- child proportions: her own skeleton (rig.joints "other ages: copy and edit") ----------
# The head tools work at the elder's height, so the head set is built there and then moved down DN with the head bones;
# the body below the neck is the elder's scaled (height S, width SX): about 5.5 heads tall, short neck.
import rig
S, SX = .72, .80
J0 = rig.joints()
DN = J0['Neck'][2] * (1 - S) + .060                   # her short neck: the head sits lower on the collar
HS, PV = 1.25, 1.50                                    # and the head set is 25 % bigger (about the chin): a chibi child's head
HEAD_J = ('Head', 'HeadTop', 'HeadCentre', 'Eye')
body_pt = lambda p: rig.A(p[0] * SX, p[1] * SX, p[2] * S)
head_pt = lambda p: rig.A(p[0] * HS, .008 + (p[1] - .008) * HS, PV + (p[2] - PV) * HS - DN)


def follow(P):
    """Head set points (elder height) -> hers: moved down with the head, what hangs below the chin follows the smaller body."""
    P = np.atleast_2d(np.asarray(P, float))
    t = np.clip((1.56 - P[:, 2]) / .30, 0, 1)            # a long, soft change from the head's scale to the body's
    t = (t * t * (3 - 2 * t))[:, None]
    hd = np.stack([P[:, 0] * HS, .008 + (P[:, 1] - .008) * HS, PV + (P[:, 2] - PV) * HS - DN], 1)
    bd = P * (.98, .96, S)                                # hanging locks keep their width and depth: full hair over the shoulders
    return hd * (1 - t) + bd * t
JC = {k: head_pt(v) if k in HEAD_J else body_pt(v) for k, v in J0.items()}
CH = char0.chains(rig.chains(J0))
for n, (names, parent, pts, axis) in list(CH.items()):
    CH[n] = (names, parent, [rig.A(*follow(p)[0]) if parent == 'Head' else body_pt(p) for p in pts], axis)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
for o in meshes:
    me = o.data
    blocks = list(me.shape_keys.key_blocks) if me.shape_keys else []
    for d in [me.vertices] + [b.data for b in blocks]:
        co = np.zeros(len(me.vertices) * 3, 'f4')
        d.foreach_get('co', co)
        d.foreach_set('co', follow(co.reshape(-1, 3)).astype('f4').ravel())
    me.update()
rg = rig.build(J=JC, chain=CH)
for o in meshes:
    o.parent = rg
    for md in o.modifiers:
        if md.type == 'ARMATURE': md.object = rg
rg['variant'] = 'child: body x%.2f (width x%.2f), head set moved down %.3f m' % (S, SX, DN)
print('child rig: height %.3f m, eye at z %.3f, neck bone %.3f m' % (JC['HeadTop'][2], JC['Eye'][2], JC['Head'][2] - JC['Neck'][2]))

# ---------- her outfit (fit2.py) on the child skeleton ----------
import fit2
fmats = {n: toon.material(n, kind, color=col) for n, (kind, col) in fit2.MATS.items()}
FIT = {}


def pack_image(name, a):
    """0..255 RGB array (row 0 = bottom) -> packed sRGB image."""
    a = np.concatenate([np.asarray(a, np.float32) / 255, np.ones((*a.shape[:2], 1), np.float32)], 2)
    old = bpy.data.images.get(name)
    if old: bpy.data.images.remove(old)
    i = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=False)
    i.pixels.foreach_set(np.ascontiguousarray(a).ravel())
    i.pack()
    return i


for lod, tris in (('h', 11000), ('l', 3800)):
    Bk = body.Body(elder=False, J=JC, hands=False, tris=tris)
    pieces = fit2.outfit(Bk, JC, CH, lod)
    atlas = fit2.texture(pieces, 1024 if lod == 'h' else 512)
    fmats['fit_cloth'] = toon.material(f'fit2_cloth_{lod}', 'cloth', color=pack_image(f'fit2_color_{lod}', atlas))
    FIT[lod] = mesh.build(f'fit2_{lod}', pieces, fmats, rg)
    print('fit2_%s: %d tris' % (lod, sum(len(p.vertices) - 2 for p in FIT[lod].data.polygons)))


def clear_hair(hair, cloth, gap=.007):
    """Push hair points that are inside the outfit out past its surface and its outline shell (the collar, shoulders,
    over-skirt), then spread the move over their neighbours so no face folds over."""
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
    for _ in range(6):                                       # neighbours follow, fading out
        acc, cnt = np.zeros_like(V), np.zeros(len(V))
        np.add.at(acc, E[:, 0], D[E[:, 1]]); np.add.at(acc, E[:, 1], D[E[:, 0]])
        np.add.at(cnt, E[:, 0], 1); np.add.at(cnt, E[:, 1], 1)
        avg = acc / np.maximum(cnt, 1)[:, None]
        D = np.where(hit[:, None], D, np.where(np.linalg.norm(avg, axis=1, keepdims=True) > np.linalg.norm(D, axis=1, keepdims=True), avg * .8, D))
    me.vertices.foreach_set('co', (V + D).astype('f4').ravel())
    me.update()
    return int(hit.sum())


SV, SF, SM = fit2.staff('h')
STAFF = mesh.build('staff0', [mesh.Piece(SV, SF, None, SM, (0, 0, 0, 1), 'Hand_R', mesh.normals(SV, SF))], fmats, None)
STAFF['note'] = 'prop: grip at z .50 (put on Hand_R in the game); stands beside her here'
STAFF.location = (-.42, .05, 0)
print('staff0: %d tris' % len(SF))

for lod in 'hl':
    for nm in ('hair0_hat', 'hair0'):
        o = bpy.data.objects.get(f'{nm}_{lod}')
        if o: print('hair points pushed out of the outfit:', nm, lod, clear_hair(o, FIT[lod]))

# ---------- checks by numbers ----------
def world(o):
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg)
    return np.array([o.matrix_world @ v.co for v in e.data.vertices]), [p.vertices[:] for p in e.data.polygons]


Vh, _ = world(bpy.data.objects['hair0_hat_h'])
above = Vh[:, 2] - (PV + (HAT['z'] - PV) * HS - DN - (Vh[:, 1] - .008) * math.tan(T))
Vb, Fb = world(HATS['h'])
from scipy.spatial import cKDTree
band = Vb[:64 * 2]                                          # the band's two lowest rows
dist = cKDTree(Vh).query(band)[0]
print('band to hair: median %.1f mm, worst %.1f mm' % (np.median(dist) * 1000, dist.max() * 1000))
tree = BVHTree.FromPolygons(Vb.tolist(), Fb)
H = follow(np.array(char0.HEAD_C))[0]
pierce = 0
for p in Vh[above > .003]:
    d = p - H
    r = np.linalg.norm(d)
    hit = tree.ray_cast(Vector(H), Vector(d / r), 1.0)
    if hit[0] is not None and hit[3] < r - .0005: pierce += 1
print('hair points above the band outside the beret:', pierce, 'of', int((above > .003).sum()))
Vs, _ = world(bpy.data.objects['head0_h'])
gap = min(tree.find_nearest(Vector(p))[3] for p in Vs[Vs[:, 2] > follow(np.array((0, 0, 1.69)))[0][2]])
print('closest skin under the beret: %.1f mm' % (gap * 1000))

# ---------- files ----------
os.makedirs(OUT, exist_ok=True)
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.hide_render = o.hide_viewport = o.name.endswith('_l') or o.name == 'hair0_h'
bpy.context.preferences.filepaths.save_version = 0
cam = bpy.data.objects.get('toon_cam')
if cam: bpy.data.objects.remove(cam)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/magic_girl.blend', compress=True, copy=True)
# ---------- .glb for Unity (glTFast): standard PBR materials with the colour maps embedded ----------
# The toon node materials do not travel through glTF, so for the export each slot gets a plain Principled material with
# the same colour map (or colour). The vertex colour `Col` (tint masks, outline width) is left out: glTFast multiplies
# vertex colours into the colour and the model would turn black. The .blend keeps everything.
FLAT = dict(beret=(.40, .25, .88), gold=(.83, .50, .11), gem=(.05, .70, .90), **{n: c for n, (kind, c) in fit2.MATS.items()})
METAL = ('gold', 'fit_gold')


def colour_map(m):
    if not m.node_tree: return None
    for nd in m.node_tree.nodes:
        if nd.type == 'TEX_IMAGE' and nd.image and nd.label not in ('ilm', 'id') and nd.image.colorspace_settings.name != 'Non-Color' \
                and not any(nd.image.name.endswith(x) for x in ('_sdf', '_ring', '_ilm', '_id')):
            return nd.image
    return None


def unity_material(m):
    name = m.name + '_pbr'
    u = bpy.data.materials.get(name)
    if u: return u
    u = bpy.data.materials.new(name)
    u.use_nodes = True
    u.use_backface_culling = True                          # closed meshes: single sided in Unity
    nt = u.node_tree
    bs = nt.nodes.get('Principled BSDF')
    img = colour_map(m)
    if img is not None:
        tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
        nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
    else:
        c = FLAT.get(m.name.replace('.001', ''), (.7, .7, .7))
        bs.inputs['Base Color'].default_value = (*c, 1)
    bs.inputs['Roughness'].default_value = .35 if m.name in METAL or m.name.startswith('gem') else .85
    bs.inputs['Metallic'].default_value = .8 if m.name in METAL else 0.0
    return u


def export_glb(path, names, fbx=False):
    swapped, parents = [], []
    for n in names:
        o = bpy.data.objects[n]
        if o.type != 'MESH': continue
        if o.parent:                                       # skinned meshes at the root (glTF: their node transform is ignored)
            parents.append((o, o.parent)); mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        for sl in o.material_slots:
            swapped.append((sl, sl.material))
            sl.material = unity_material(sl.material)
    bpy.ops.object.select_all(action='DESELECT')
    for n in names:
        o = bpy.data.objects[n]
        o.hide_viewport = False
        o.select_set(True)
    bpy.context.view_layer.objects.active = rg
    if fbx:                                                # FBX for a Unity Humanoid avatar: textures embedded
        for sl, m in swapped: pass
        for o, p in parents: mw = o.matrix_world.copy(); o.parent = p; o.matrix_world = mw     # FBX wants the rig as parent
        parents = []
        bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y',
                                 add_leaf_bones=False, bake_anim=False, path_mode='COPY', embed_textures=True, mesh_smooth_type='FACE',
                                 use_armature_deform_only=False, primary_bone_axis='Y', secondary_bone_axis='X')
        for sl, m in swapped: sl.material = m
        print('fbx', os.path.basename(path), os.path.getsize(path) // 1024, 'KB')
        return
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_skins=True, export_morph=True,
              export_apply=False, export_yup=True, export_image_format='AUTO')
    props = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    if 'export_vertex_color' in props: kw['export_vertex_color'] = 'NONE'
    kw = {k: v for k, v in kw.items() if k in props or k == 'filepath'}
    bpy.ops.export_scene.gltf(**kw)
    for sl, m in swapped: sl.material = m
    for o, p in parents: mw = o.matrix_world.copy(); o.parent = p; o.matrix_world = mw
    print('glb', os.path.basename(path), os.path.getsize(path) // 1024, 'KB')


export_glb(OUT + '/magic_girl.glb', ['rig', 'head0_h', 'eyes0_h', 'brows0_h', 'hair0_hat_h', 'hat0_h', 'fit2_h', 'staff0'])
HAS_L = 'head0_l' in bpy.data.objects                    # a quick build (LODS=h) has no phone set
if HAS_L: export_glb(OUT + '/magic_girl_phone.glb', ['rig', 'head0_l', 'eyes0_l', 'brows0_l', 'hair0_hat_l', 'hat0_l', 'fit2_l', 'staff0'])
export_glb(OUT + '/magic_girl.fbx', ['rig', 'head0_h', 'eyes0_h', 'brows0_h', 'hair0_hat_h', 'hat0_h', 'fit2_h', 'staff0'], fbx=True)
for m in [m for m in bpy.data.materials if m.name.endswith('_pbr')]: bpy.data.materials.remove(m)

# ---------- picture: front, side, back, face ----------
toon.setup(samples=int(os.environ.get('SPP', 9)))
SHOW = ['head0_h', 'eyes0_h', 'brows0_h', 'hair0_hat_h', 'hat0_h', 'fit2_h', 'staff0']
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    o.hide_render = o.name not in SHOW
    o.hide_viewport = False
    if o.name in SHOW and not o.name.startswith('eyes'):
        toon.outline(o, .8 if o.name.startswith('head') else 1.0)
top = JC['HeadTop'][2] + .10
shots = [toon.shot(0, 0, (0, .01, top / 2), top * 1.04, 600, 800)]                          # whole figure: proportions
shots += [toon.shot(a, 0, (0, .01, top - .33), .78, 600, 800) for a in (0, 90, 180)]
shots.append(toon.shot(10, 0, (0, -.03, PV + (1.625 - PV) * HS - DN), .36, 600, 800))
toon.sheet(shots, 5, OUT + '/magic_girl.png', ['whole', 'front', 'side', 'back', 'face'])
# the phone set, same views
PHONE = [] if not HAS_L else ['head0_l', 'eyes0_l', 'brows0_l', 'hair0_hat_l', 'hat0_l', 'fit2_l', 'staff0']
for o in [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.endswith('.line')]:
    o.hide_render = o.name not in PHONE
    if o.name in PHONE and o.name.endswith('_l') and not o.name.startswith('eyes') and o.name + '.line' not in bpy.data.objects:
        toon.outline(o, .8 if o.name.startswith('head') else 1.0)
for o in bpy.data.objects:
    if o.name.endswith('.line'): o.hide_render = o.name[:-5] not in PHONE
shots = [toon.shot(0, 0, (0, .01, top / 2), top * 1.04, 600, 800)] + [toon.shot(a, 0, (0, .01, top - .33), .78, 600, 800) for a in (0, 90, 180)]
if HAS_L: toon.sheet(shots, 4, OUT + '/magic_girl_phone.png', ['phone: whole', 'front', 'side', 'back'])
print('picture', OUT + '/magic_girl.png')
