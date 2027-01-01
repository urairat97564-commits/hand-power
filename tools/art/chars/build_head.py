"""Build the head set of character <n> (head, eyes, brows, beard, hair, hair_hat; _h and _l), save its .blend, render.
python build_head.py [n] [save | pass1 | heads | faces | hat | low | hair ...]   (several words allowed; n from char<n>.py)
env: LODS=h (only the high set), NOCULL=1 (keep unseen faces, much faster)."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
if sys.argv[1:] and sys.argv[1].isdigit():
    os.environ['CHAR'] = sys.argv.pop(1)
LODS = os.environ.get('LODS', 'hl')
import numpy as np, bpy
import rig, body, toon, mesh, head, hair, paint, keys, cull

OUT = os.environ.get('O', '.') + '/chars/head'
t0 = time.time()
C = head.CF
NM = lambda s: s.replace('3', str(C.N))               # object names of this character: head<n>, hair<n> ...
bpy.ops.wm.read_factory_settings(use_empty=True)
toon.setup(samples=int(os.environ.get('SPP', 9)))
CH = rig.chains(rig.joints())
if hasattr(head.CF, 'chains'):
    CH = head.CF.chains(CH)
rg = rig.build(chain=CH)
face, sdf = paint.face_maps()
eyes = paint.eye_atlas()
sets = {}
for lod in LODS:
    hp, ep = head.head_pieces(lod)
    for p in ep:                                        # the mirrored iris keeps its highlight on the same side
        if 'Eye_R' in p.W:
            x0, y0, x1, y1 = head.ATLAS['iris']
            p.uv[:, 0] = x0 + x1 - p.uv[:, 0]
    hr, br, hat = hair.hair_pieces(lod), hair.beard_pieces(lod), hair.hair_pieces(lod)
    hair.flatten_for_hat(hat)
    for q in (hr, br, hat): hair.chain_weights(q, CH)
    sets[lod] = dict(head3=hp, eyes3=ep, brows3=hair.brow_pieces(lod), beard3=br, hair3=hr, hair3_hat=hat)
hmap, ring, hilm, hid = paint.hair_maps(hair.CLUMPS, sets['h']['hair3'] + sets['h']['beard3'])
film, silm, skin_img, sid = paint.head_ilm([p for p in sets['h']['head3'] if 'skin' in p.mat])


def flat(name, rgb):
    return paint.image(name, np.broadcast_to(np.array(rgb, np.float32), (8, 8, 3)).copy(), data=True, rgb=True)


# ilm RGB at half size: R gloss, G shadow bias, B highlight sharpness. Material id: a map (`_id`) or the property mat_id.
eilm = flat(NM('eyes3_ilm'), (.6, .5, .9))
mats = dict(face=toon.material('face', 'face', color=face, sdf=sdf),
            skin=toon.material('skin', 'skin', color=skin_img, rim_k=0),
            eye=toon.material('eye', 'eye', color=eyes),
            brow=toon.material('brow', 'hair', color=hmap, rim_k=.25),
            hair=toon.material('hair', 'hair', color=hmap, hairmask=ring, ilm=hilm, rim_k=.18),
            gold=toon.material('gold', 'metal', color=(.83, .50, .11)),
            gem=toon.material('gem', 'gem'))
for m, img, lab in (('face', film, 'ilm'), ('skin', silm, 'ilm'), ('eye', eilm, 'ilm'), ('brow', hilm, 'ilm'),
                    ('skin', sid, 'id'), ('hair', hid, 'id'), ('gold', hid, 'id'), ('gem', hid, 'id')):
    n = mats[m].node_tree.nodes.new('ShaderNodeTexImage')          # travels with the material
    n.image, n.label, n.name = img, lab, lab
MAT_ID = dict(eyes3=0, brows3=128, beard3=128)                      # pieces of one material: no id map


def outline_normals(o):
    """Smoothed normals for the game's outline: corner attribute `outline_n` (object space) + UV `outline` (octahedral, tangent space)."""
    me = o.data
    V = np.array([v.co for v in me.vertices])
    F = np.array([p.vertices[:] for p in me.polygons])
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    _, weld = np.unique(np.round(V, 5), axis=0, return_inverse=True)        # one normal per position, across UV/piece seams
    weld = weld.ravel()
    acc = np.zeros((weld.max() + 1, 3))
    for c in range(3): np.add.at(acc, weld[F[:, c]], fn)
    N = (acc / np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), 1e-12))[weld]
    me.calc_tangents(uvmap='UVMap')
    nl = len(me.loops)
    T, Nl, sg, vi = np.zeros(nl * 3, 'f4'), np.zeros(nl * 3, 'f4'), np.zeros(nl, 'f4'), np.zeros(nl, 'i4')
    me.loops.foreach_get('tangent', T); me.loops.foreach_get('normal', Nl); me.loops.foreach_get('bitangent_sign', sg); me.loops.foreach_get('vertex_index', vi)
    T, Nl = T.reshape(-1, 3).astype(float), Nl.reshape(-1, 3).astype(float)
    bad = np.linalg.norm(T, axis=1) < .5
    T[bad] = np.cross(Nl[bad], (0, 0, 1))
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    B = sg[:, None] * np.cross(Nl, T)
    n = N[vi]
    flat = np.linalg.norm(n, axis=1) < .5
    n[flat] = Nl[flat]
    attr = n.copy()
    t = np.stack([(n * T).sum(1), (n * B).sum(1), (n * Nl).sum(1)], 1)
    t /= np.maximum(np.abs(t).sum(1, keepdims=True), 1e-9)
    xy = t[:, :2].copy()
    low = t[:, 2] < 0
    xy[low] = (1 - np.abs(t[low][:, 1::-1])) * np.where(t[low][:, :2] >= 0, 1, -1)
    me.free_tangents()
    me.attributes.new('outline_n', 'FLOAT_VECTOR', 'CORNER').data.foreach_set('vector', attr.astype('f4').ravel())     # corner domain, as the clothes do
    lay = me.uv_layers.new(name='outline', do_init=False)
    lay.data.foreach_set('uv', (xy * .5 + .5).astype('f4').ravel())
    me.uv_layers['UVMap'].active = True
    me.uv_layers['UVMap'].active_render = True


for lod in LODS:
    if not os.environ.get('NOCULL'): cull.cull_set(sets[lod], rg, CH, [k for k in keys.KEYS if k not in ('blink_L', 'blink_R', 'brow_down')])
KEYF = {k: keys.field(k) for k in keys.KEYS}
OBJ = {}
for lod in LODS:
    for name, pieces in sets[lod].items():
        if not pieces: continue                             # e.g. no beard
        k = KEYF if name in ('head3', 'brows3', 'beard3') else ({'surprise': KEYF['surprise']} if name == 'eyes3' else None)
        o = mesh.build(NM(f'{name}_{lod}'), pieces, mats, rg, keys=k)
        outline_normals(o)
        if name in MAT_ID: o['mat_id'] = MAT_ID[name]
        OBJ[name + '_' + lod] = o
        o.hide_render = o.hide_viewport = True
    total = sum(len(OBJ[f'{n}_{lod}'].data.polygons) for n in sets[lod] if n != 'hair3_hat' and sets[lod][n])
    print('max turn', lod, round(hair.MAX_TURN[lod], 1))
    print(lod, ' '.join(f"{n} {len(OBJ[f'{n}_{lod}'].data.polygons)}" for n in sets[lod] if sets[lod][n]), '| set', total)
words = sys.argv[1:] or ['save']
if 'save' in words:
    for o in OBJ.values():
        o.hide_render = o.hide_viewport = o.name.endswith('_l') or 'hat' in o.name
    bpy.context.scene.render.fps = 30
    for i in list(bpy.data.images):
        if not i.users: bpy.data.images.remove(i)
    cam = bpy.data.objects.get('toon_cam')                    # the file holds only the rig and the pieces
    if cam:
        bpy.context.scene.collection.objects.unlink(cam)
    for c in list(bpy.data.objects):
        if c.name == 'toon_cam': c.use_fake_user = False
    keep = cam.data if cam else None
    if cam: bpy.data.objects.remove(cam)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=HERE + '/' + C.BLEND, compress=True)
    if keep:
        cam = bpy.data.objects.new('toon_cam', keep)
        bpy.context.scene.collection.objects.link(cam)
        bpy.context.scene.camera = cam
    print(C.BLEND, os.path.getsize(HERE + '/' + C.BLEND) // 1024, 'KB; images packed',
          {i.name: (i.size[0], i.packed_file.size // 1024) for i in bpy.data.images if i.packed_file})

# ---------- pictures ----------
LINES = {}
for n, o in OBJ.items():
    o.hide_viewport = False
    if not n.startswith('eyes3'):
        LINES[n] = toon.outline(o, .8 if n.startswith('head3') else 1.0)


def show(*names):
    for n, o in OBJ.items():
        o.hide_render = n not in names
        if n in LINES: LINES[n].hide_render = o.hide_render


SET_H = ['head3_h', 'eyes3_h', 'brows3_h', 'beard3_h', 'hair3_h']
B = body.Body(hands=False, tris=16000)
mo = B.object(rg)
import bmesh
bm = bmesh.new(); bm.from_mesh(mo.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 1.452], context='VERTS')
bm.to_mesh(mo.data); bm.free()
mo.data.materials.append(toon.material('robe', 'cloth', color=(.04, .06, .17)))
toon.outline(mo)
show(*SET_H)


def setkey(name=None, value=1.0):
    for o in list(OBJ.values()) + list(LINES.values()):
        sk = o.data.shape_keys
        if sk:
            for b in sk.key_blocks[1:]: b.value = value if b.name == name else 0


def views(azs, z=1.52, size=.66, w=600, h=760):
    return [toon.shot(a, 0, (0, 0, z), size, w, h) for a in azs]


for what in words:
    if what == 'pass1':
        out = views((0, 35, 90, 180), z=1.415, size=.86, w=600, h=800)
        out += [toon.shot(a, 0, (0, 0, .90), 1.80, 600, 800) for a in (0, 35)]
        out += [toon.shot(a, 0, (0, -.04, 1.585), .30, 600, 800) for a in (0, 30)]
        toon.sheet(out, 4, OUT + '/v2_pass1.png', ['front', '3/4', 'side', 'back', 'full', 'full 3/4', 'face', 'face 3/4'])
    elif what == 'top':
        toon.sheet([toon.shot(a, e, (0, 0, 1.69), .24, 600, 600) for a, e in ((0, 35), (0, 80), (60, 30), (180, 35))], 4, OUT + '/top.png')
    elif what == 'keys':
        def mix(vals):
            for o in list(OBJ.values()) + list(LINES.values()):
                sk = o.data.shape_keys
                if sk:
                    for b in sk.key_blocks[1:]: b.value = vals.get(b.name, 0)
        cam = lambda: toon.shot(8, 0, (0, -.04, 1.578), .20, 400, 400)
        out, lab = [], []
        for k in [None] + keys.KEYS:
            mix({k: 1} if k else {}); out.append(cam()); lab.append(k or 'neutral')
        toon.sheet(out, 4, OUT + '/v2_keys.png', lab)
        out, lab = [], []
        for a, b in (('blink', 'smile_eyes'), ('mouth_A', 'mouth_smile'), ('mouth_A', 'mouth_pucker'), ('brow_up', 'mouth_A'), ('angry', 'mouth_teeth'), ('blink_L', 'mouth_frown')):
            for v in (.5, 1.0):
                k = .5 if a == 'blink' else 1.0             # the game clamps blink + smile_eyes to 1 in total
                vals = {a: v * k, b: v * k}
                mix(vals); out.append(cam()); lab.append(f'{a}+{b} {v}')
        mix({})
        toon.sheet(out, 4, OUT + '/v2_mixes.png', lab)
    elif what == 'hair':
        toon.sheet(views((0, 35, 90, 180)), 4, OUT + '/hair4.png')
        b = [toon.shot(az, el, (0, 0, z), sz, 700, 700) for az, el, z, sz in ((0, 0, 1.62, .27), (40, 0, 1.58, .30), (145, 12, 1.62, .34))]
        toon.sheet(b, 3, OUT + '/hairc.png')
    elif what == 'zoom':
        out = [toon.shot(a, 0, (x, 0, z), sz, 600, 600) for a, x, z, sz in ((0, 0, 1.56, .17), (35, .03, 1.57, .12), (70, .05, 1.57, .12), (0, 0, 1.53, .07))]
        setkey('mouth_A')
        out.append(toon.shot(0, 0, (0, 0, 1.53), .09, 600, 600))
        setkey()
        toon.sheet(out, 5, OUT + '/zoom.png')
    elif what == 'heads':
        toon.sheet(views((0, 35, 90, 180)), 4, OUT + '/heads4.png', ['front', '3/4', 'side', 'back'])
        toon.sheet([toon.shot(a, 0, (0, -.03, 1.585), .27, 900, 850) for a in (0, 32)], 2, OUT + '/face.png')
    elif what == 'faces':
        out, lab = [], ['neutral'] + keys.KEYS
        for k in [None] + keys.KEYS:
            setkey(k)
            out.append(toon.shot(12, 0, (0, -.03, 1.575), .235, 520, 520))
        setkey()
        toon.sheet(out, 5, OUT + '/expressions.png', lab)
        out = []
        for yaw, pitch in ((-10, 0), (10, 0), (0, 8), (0, -8)):
            G = rig.rot((0, 0, 1), np.radians(yaw)) @ rig.rot((1, 0, 0), np.radians(pitch))
            rig.apply(rg, {'Eye_L': G, 'Eye_R': G})
            out.append(toon.shot(0, 0, (0, -.03, 1.605), .15, 620, 330))
        rig.apply(rg, {})
        toon.sheet(out, 2, OUT + '/gaze.png', ['eyes to his right', 'eyes to his left', 'down', 'up'])
    elif what == 'hat':
        with bpy.data.libraries.load(HERE + '/fit0_v2.blend', link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n == 'hat1' or n.startswith('hat1_h')][:1]
        hats = [o for o in dst.objects if o]
        for o in hats:
            bpy.context.scene.collection.objects.link(o)
            o.parent = None
            o.modifiers.clear()
        print('hat', [o.name for o in hats])
        show(*[n for n in SET_H if n != 'hair3_h'], 'hair3_hat_h')
        bare = [toon.shot(a, 0, (0, 0, 1.40), .92, 600, 700) for a in (0, 90)]
        for o in hats: o.hide_render = True
        bare += [toon.shot(a, e, (0, 0, 1.60), .46, 600, 700) for a, e in ((35, 8), (180, 8))]
        for o in hats: o.hide_render = False
        worn = [toon.shot(a, e, (0, .02, 1.62), 1.10, 600, 700) for a, e in ((0, 0), (35, 6), (90, 0), (180, 0))]
        toon.sheet(worn + bare, 4, OUT + '/hat_hair.png')
        if os.environ.get('HATONLY'):
            for o in OBJ.values(): o.hide_render = True
            for o in LINES.values(): o.hide_render = True
            mo.hide_render = True
            toon.shot(180, 0, (0, .02, 1.74), .50, 600, 500).save(OUT + '/hatonly.png')
            mo.hide_render = False
        for o in hats: bpy.data.objects.remove(o)
        show(*SET_H)
    elif what == 'ear':
        toon.sheet([toon.shot(a, e, (.05, 0, 1.56), .20, 600, 600) for a, e in ((32, 0), (70, 0), (100, 0), (135, 5))], 4, OUT + '/ear.png')
    elif what == 'key4':
        out = []
        for k in (None, 'mouth_smile', 'surprise', 'mouth_teeth'):
            setkey(k)
            out.append(toon.shot(10, 0, (0, -.03, 1.575), .25, 640, 640))
        setkey()
        toon.sheet(out, 4, OUT + '/face4.png', ['neutral', 'mouth_smile', 'surprise', 'mouth_teeth'])
    elif what == 'test':
        out, lab = [], []
        chains = {n: CH[n][0] for n in ('Hair1', 'Hair2', 'Hair3', 'Hair4', 'Hair5', 'Hair6', 'Beard')}

        def bend(axis, deg, per_joint=False):
            G = {}
            for name, bones in chains.items():
                left = name in ('Hair1', 'Hair3', 'Hair5', 'Beard')
                for i, b in enumerate(bones):
                    d = deg * (i + 1 if per_joint else 1)
                    if axis == 'side': G[b] = rig.rot((0, 1, 0), np.radians(-d if left else d))     # outwards
                    else: G[b] = rig.rot((1, 0, 0), np.radians(d))                                  # tips go back
            rig.apply(rg, G)
        for axis, deg, per, az, name in (('side', 25, False, 0, 'chains 25 side'), ('back', 25, False, 90, 'chains 25 back'),
                                         ('back', -25, False, 0, 'chains 25 forward'), ('back', -25, False, 90, 'chains 25 forward, side')):
            bend(axis, deg, per)
            out.append(toon.shot(az, 0, (0, 0, 1.38), .92, 500, 620)); lab.append(name)
        rig.apply(rg, {})
        for yaw, pitch, name in ((-12, 0, 'gaze right 12'), (12, 0, 'gaze left 12'), (0, 9, 'gaze down 9'), (0, -9, 'gaze up 9')):
            G = rig.rot((0, 0, 1), np.radians(yaw)) @ rig.rot((1, 0, 0), np.radians(pitch))
            rig.apply(rg, {'Eye_L': G, 'Eye_R': G})
            out.append(toon.shot(0, 0, (0, -.03, 1.605), .15, 500, 620)); lab.append(name)
        rig.apply(rg, {})
        for az in (30, 60, 90, -60):
            out.append(toon.shot(0, 0, (0, -.03, 1.575), .25, 500, 620, light=(az, 25))); lab.append(f'light {"left" if az > 0 else "right"} {abs(az)}')
        toon.sheet(out, 4, OUT + '/test.png', lab)
    elif what == 'low':
        out = []
        for sel in (SET_H, [n[:-1] + 'l' for n in SET_H]):
            show(*sel)
            out += views((0, 35, 90, 180), w=480, h=640)
        setkey('mouth_A')
        out.append(toon.shot(15, 0, (0, -.03, 1.57), .25, 480, 640))
        setkey('blink')
        out.append(toon.shot(15, 0, (0, -.03, 1.57), .25, 480, 640))
        setkey()
        toon.sheet(out, 4, OUT + '/low.png', ['high'] * 4 + ['low'] * 4 + ['low mouth_A', 'low blink'])
        show(*SET_H)
print('done', round(time.time() - t0, 1), 's')
