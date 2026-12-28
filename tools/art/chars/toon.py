"""Anime cel preview (Cycles + emission shaders, CPU). Typical use:
  toon.setup(); m = toon.material('coat', 'cloth', color=(..linear..) | image, ilm=img, normal=img)
  obj.data.materials.append(m); toon.outline(obj); img = toon.shot(az, el, target, size, w, h)
  toon.sheet([...], cols, out, labels) | toon.full_figure() | toon.face_close() | toon.pose_sheet(rg)
Camera az: 0 = front, +90 = from the character's left, 180 = back. The light follows the camera (+35 deg)."""
import math, os, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
import rig

TINT = dict(main=(.035, .055, .16), second=(.80, .72, .58), hair=(.80, .82, .88), gem=(.05, .75, .85))
SHADOW = dict(cloth=(.62, .60, .78), hair=(.62, .60, .78), skin=(.86, .62, .58), face=(.86, .62, .58), leather=(.55, .52, .68), metal=(.62, .55, .55))
LINE = dict(cloth=(.28, .24, .34), hair=(.34, .32, .46), skin=(.42, .20, .17), face=(.42, .20, .17), leather=(.25, .2, .25), metal=(.30, .18, .08), gem=(.15, .25, .35))
KIND_ID = dict(skin=0, face=0, cloth=.25, metal=.5, hair=.75, leather=1.0)
BG = ((150, 166, 190), (203, 212, 226))      # top, bottom (sRGB)
OUTLINE_PX = 1.5
_tmp = tempfile.mkdtemp(prefix='toon')
_n = [0]


def setup(samples=10, threads=2):
    """Configure the current scene (keeps its objects)."""
    S = bpy.context.scene
    S.render.engine = 'CYCLES'
    c = S.cycles
    c.samples, c.use_denoising, c.use_adaptive_sampling = samples, False, False
    c.max_bounces, c.transparent_max_bounces, c.filter_width = 1, 48, 1.3
    S.render.film_transparent = True
    S.view_settings.view_transform = 'Standard'
    S.render.threads_mode, S.render.threads = 'FIXED', threads
    S.render.image_settings.file_format, S.render.image_settings.color_mode = 'PNG', 'RGBA'
    S.render.dither_intensity = 0
    if not S.world: S.world = bpy.data.worlds.new('w')
    cam = bpy.data.objects.get('toon_cam')
    if not cam:
        cam = bpy.data.objects.new('toon_cam', bpy.data.cameras.new('toon_cam'))
        S.collection.objects.link(cam)
    S.camera = cam
    return S


def _globals():
    g = bpy.data.node_groups.get('ToonG')
    if g: return g
    g = bpy.data.node_groups.new('ToonG', 'ShaderNodeTree')
    for k, t in (('L', 'NodeSocketVector'), ('Rim', 'NodeSocketVector'), ('FaceA', 'NodeSocketFloat'), ('Mirror', 'NodeSocketFloat')):
        g.interface.new_socket(k, in_out='OUTPUT', socket_type=t)
    out = g.nodes.new('NodeGroupOutput')
    for k in ('L', 'Rim'):
        n = g.nodes.new('ShaderNodeCombineXYZ'); n.name = k
        g.links.new(n.outputs[0], out.inputs[k])
    for k in ('FaceA', 'Mirror'):
        n = g.nodes.new('ShaderNodeValue'); n.name = k
        g.links.new(n.outputs[0], out.inputs[k])
    return g


def set_light(az, el=28, cam_az=0):
    """World light direction from azimuth/elevation (same convention as the camera)."""
    g = _globals()
    a, e = math.radians(az), math.radians(el)
    L = (math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))
    r = math.radians(cam_az)
    right = np.array([math.cos(r), math.sin(r), 0])
    side = 1 if np.dot(right, L) >= 0 else -1
    rim = right * side + np.array([0, 0, .25])
    for i in range(3):
        g.nodes['L'].inputs[i].default_value = L[i]
        g.nodes['Rim'].inputs[i].default_value = float(rim[i])
    rel = (az + 180) % 360 - 180                       # relative to the head, which faces -Y
    g.nodes['FaceA'].outputs[0].default_value = abs(rel) / 180
    g.nodes['Mirror'].outputs[0].default_value = 0.0 if rel >= 0 else 1.0


class _NT:
    def __init__(s, mat):
        mat.use_nodes = True
        s.t = mat.node_tree
        s.t.nodes.clear()
        s.out = s.t.nodes.new('ShaderNodeOutputMaterial')

    def node(s, kind, **kw):
        n = s.t.nodes.new(kind)
        for k, v in kw.items(): setattr(n, k, v)
        return n

    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif isinstance(v, (tuple, list)): sock.default_value = tuple(v)[:len(sock.default_value)] + (1,) * (len(sock.default_value) - len(v))
        else:
            try: sock.default_value = v
            except (TypeError, ValueError): sock.default_value = [v] * len(sock.default_value)

    def m(s, op, a, b=None, c=None):
        n = s.node('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b, c)):
            if v is not None: s.put(n.inputs[i], v)
        return n.outputs[0]

    def v(s, op, a, b=None):
        n = s.node('ShaderNodeVectorMath', operation=op)
        for i, x in enumerate((a, b)):
            if x is not None:
                if op == 'SCALE' and i == 1: s.put(n.inputs['Scale'], x)
                else: s.put(n.inputs[i], x)
        return n.outputs['Value' if op in ('DOT_PRODUCT', 'LENGTH') else 'Vector']

    def mix(s, k, a, b):
        return s.v('ADD', a, s.v('SCALE', s.v('SUBTRACT', b, a), k))

    def step(s, a, b, x):
        n = s.node('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        for i, val in ((0, x), (1, a), (2, b), (3, 0.0), (4, 1.0)): s.put(n.inputs[i], val)
        return n.outputs[0]

    def ramp(s, x, stops, interp='LINEAR'):
        n = s.node('ShaderNodeValToRGB')
        r = n.color_ramp
        r.interpolation = interp
        while len(r.elements) < len(stops): r.elements.new(.5)
        for e, (p, c) in zip(r.elements, stops):
            e.position = p
            e.color = (*c, 1)
        s.put(n.inputs[0], x)
        return n.outputs[0]

    def tex(s, img, uv=None, data=False):
        n = s.node('ShaderNodeTexImage', image=img, extension='EXTEND')
        if data: img.colorspace_settings.name = 'Non-Color'; img.alpha_mode = 'CHANNEL_PACKED'
        if uv is None: uv = s.node('ShaderNodeUVMap', uv_map='UVMap').outputs[0]
        s.put(n.inputs[0], uv)
        return n

    def sep(s, vec):
        n = s.node('ShaderNodeSeparateXYZ')
        s.put(n.inputs[0], vec)
        return n.outputs

    def emit(s, col, alpha=None):
        e = s.node('ShaderNodeEmission')
        s.put(e.inputs[0], col)
        sh = e.outputs[0]
        if alpha is not None:
            tr = s.node('ShaderNodeBsdfTransparent')
            mx = s.node('ShaderNodeMixShader')
            s.put(mx.inputs[0], alpha)
            s.t.links.new(tr.outputs[0], mx.inputs[1])
            s.t.links.new(sh, mx.inputs[2])
            sh = mx.outputs[0]
        s.t.links.new(sh, s.out.inputs[0])


def _tint_weight(t, color):
    """Colour maps marked `tint_alpha`: alpha = how much of the player tint a texel takes (soft, linear filtered)."""
    if isinstance(color, bpy.types.Image) and color.get('tint_alpha'):
        return t.tex(color).outputs['Alpha']
    return None


def _base(t, color, tint, gold_from=None):
    """local colour (image or linear rgb) x player tint through vertex colour 'Col' (R main, G second, B hair)."""
    col = t.tex(color).outputs[0] if isinstance(color, bpy.types.Image) else tuple(color)
    at = t.node('ShaderNodeAttribute', attribute_name='Col')
    rgb = t.sep(at.outputs['Color'])
    weight = _tint_weight(t, color)
    col = t.v('ADD', col, (0, 0, 0))
    for i, k in enumerate(('main', 'second', 'hair')):
        if weight is not None: w = t.m('MULTIPLY', rgb[i], weight)
        else: w = rgb[i] if gold_from is None else t.m('MULTIPLY', rgb[i], t.m('SUBTRACT', 1, gold_from))
        col = t.mix(w, col, t.v('MULTIPLY', col, tint[k]))
    return col


def material(name, kind='cloth', color=(.6, .6, .6), ilm=None, sdf=None, normal=None, hairmask=None, tint=None, untint_metal=False, rim_k=1.0, idmap=None):
    """kind: skin face eye hair cloth leather metal gem. color: linear rgb or bpy image (sRGB).
    ilm: R gloss/metal, G shadow bias (.5 neutral), B highlight sharpness, A material id (metal .5 -> gold bands).
    sdf: face shadow threshold map (face UV). hairmask: angel-ring mask (grey image)."""
    tint = dict(TINT, **(tint or {}))
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    t = _NT(mat)
    mat['toon_kind'] = kind
    gold_from = None                                        # painted gold: ilm alpha .5 ignores the player tint
    idv = None
    if idmap is not None:                                   # `<piece>_id`: 0 skin/cloth, 64 leather, 128 hair, 192 metal, 255 gem; read nearest
        tn = t.tex(idmap, data=True)
        tn.interpolation = 'Closest'
        idv = t.sep(tn.outputs[0])[0]
        gold_from = t.m('GREATER_THAN', idv, 160 / 255)     # tint is ignored where id >= 160
    elif untint_metal and ilm is not None:
        a = t.tex(ilm, data=True).outputs['Alpha']
        gold_from = t.m('LESS_THAN', t.m('ABSOLUTE', t.m('SUBTRACT', a, .5)), .12)
    base = tint['gem'] if kind == 'gem' else _base(t, color, tint, gold_from)
    mat.diffuse_color = (.5, .5, .5, 1)
    _color_of[mat.name] = (color, tint)
    if kind == 'eye':
        t.emit(base); return mat
    g = t.node('ShaderNodeGroup', node_tree=_globals())
    geo = t.node('ShaderNodeNewGeometry')
    N = geo.outputs['Normal']
    if normal is not None:
        nm = t.node('ShaderNodeNormalMap', uv_map='UVMap')
        t.put(nm.inputs['Color'], t.tex(normal, data=True).outputs[0])
        N = nm.outputs[0]
    nv = t.m('ABSOLUTE', t.v('DOT_PRODUCT', N, geo.outputs['Incoming']))
    ndl = t.v('DOT_PRODUCT', N, g.outputs['L'])
    G, R, metal, ids = .5, 0.0, 0.0, KIND_ID.get(kind, .25)
    if ilm is not None:
        im = t.tex(ilm, data=True)
        ch = t.sep(im.outputs[0])
        R, G, B = ch[0], ch[1], ch[2]
        ids = im.outputs['Alpha']
        metal = t.m('MAXIMUM', t.m('LESS_THAN', t.m('ABSOLUTE', t.m('SUBTRACT', ids, .5)), .08), t.m('GREATER_THAN', R, .72))
    if idv is not None:                                     # new format: the ilm map is RGB only
        ids = KIND_ID.get(kind, .25)
        metal = t.m('MAXIMUM', t.m('LESS_THAN', t.m('ABSOLUTE', t.m('SUBTRACT', idv, 192 / 255)), .08), t.m('GREATER_THAN', R, .72))
    weight = _tint_weight(t, color)
    if idv is not None and weight is not None:              # id only says "metal here"; the soft gold edge gives the amount
        metal = t.m('MULTIPLY', t.m('LESS_THAN', t.m('ABSOLUTE', t.m('SUBTRACT', idv, 192 / 255)), .08), t.m('SUBTRACT', 1, weight))
    lit = t.step(-.04, .03, t.m('MULTIPLY_ADD', t.m('SUBTRACT', G, .5), 1.6, t.m('SUBTRACT', ndl, .06)))
    if kind == 'face' and sdf is not None:
        uv = t.sep(t.node('ShaderNodeUVMap', uv_map='UVMap').outputs[0])
        u = t.m('MULTIPLY_ADD', g.outputs['Mirror'], t.m('MULTIPLY_ADD', uv[0], -2.0, 1.0), uv[0])
        xyz = t.node('ShaderNodeCombineXYZ'); t.put(xyz.inputs[0], u); t.put(xyz.inputs[1], uv[1])
        s = t.sep(t.tex(sdf, xyz.outputs[0], data=True).outputs[0])[0]
        lit = t.step(-.015, .015, t.m('SUBTRACT', s, g.outputs['FaceA']))
    lit = t.m('MULTIPLY', lit, t.step(.06, .2, G))
    sh = SHADOW.get(kind, SHADOW['cloth'])
    if ilm is not None:                                     # skin ids get the warm shadow
        sk = t.m('LESS_THAN', ids, .1)
        sh = t.mix(sk, sh, SHADOW['skin'])
    shade = t.mix(lit, sh, (1, 1, 1))
    if kind in ('skin', 'face'):                            # warm edge at the terminator
        band = t.m('MULTIPLY', t.m('MULTIPLY', lit, t.m('SUBTRACT', 1, lit)), 4)
        shade = t.mix(band, shade, (1.02, .70, .62))
    col = t.v('MULTIPLY', base, shade)
    if kind == 'hair' and hairmask is not None:
        h = t.sep(t.tex(hairmask, data=True).outputs[0])[0]
        h = t.m('MULTIPLY', h, t.step(.35, .8, nv))
        col = t.mix(h, col, t.v('ADD', t.v('SCALE', col, 1.35), (.12, .13, .17)))
    if kind == 'gem':
        col = t.v('MULTIPLY', base, t.ramp(nv, [(0, (.25, .25, .35)), (.45, (.5, .5, .65)), (.75, (1.1, 1.1, 1.1)), (1, (.7, .7, .8))]))
        spot = t.step(.955, .975, t.v('DOT_PRODUCT', N, t.v('NORMALIZE', t.v('ADD', g.outputs['L'], geo.outputs['Incoming']))))
        col = t.mix(spot, col, (1, 1, 1))
    else:
        rim = t.m('MULTIPLY', t.step(.66, .74, t.m('SUBTRACT', 1, nv)), t.step(0, .2, t.v('DOT_PRODUCT', N, g.outputs['Rim'])))
        col = t.v('ADD', col, t.v('SCALE', t.v('ADD', t.v('SCALE', base, .55), (.07, .08, .11)), t.m('MULTIPLY', rim, rim_k * (.7 if kind not in ('skin', 'face') else .35))))
    # gold: matcap-like bands in camera space, warm and bright
    if kind == 'metal' or ilm is not None:
        vt = t.node('ShaderNodeVectorTransform', vector_type='NORMAL', convert_from='WORLD', convert_to='CAMERA')
        t.put(vt.inputs[0], N)
        nc = t.sep(vt.outputs[0])
        x = t.m('ADD', t.m('MULTIPLY_ADD', nc[1], .50, .5), t.m('MULTIPLY', nc[0], .28))
        band = t.ramp(x, [(0, (.62, .42, .30)), (.22, (.55, .36, .22)), (.34, (1.05, .92, .70)), (.48, (.95, .80, .55)), (.56, (.62, .42, .24)),
                          (.66, (1.10, 1.02, .85)), (.74, (1.55, 1.60, 1.90)), (.82, (1.12, 1.05, .85)), (1, (.90, .72, .48))])
        gold = t.v('MULTIPLY', t.v('MULTIPLY', base, band), t.mix(lit, (.78, .70, .66), (1.06, 1.06, 1.06)))
        col = gold if kind == 'metal' else t.mix(metal, col, gold)
    t.emit(col)
    return mat


_color_of = {}


def _line_material(mat):
    name = mat.name + '.line'
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    t = _NT(m)
    kind = mat.get('toon_kind', 'cloth')
    color, tint = _color_of.get(mat.name, ((.5, .5, .5), TINT))
    base = tint['gem'] if kind == 'gem' else _base(t, color, tint)
    col = t.v('ADD', t.v('MULTIPLY', base, LINE.get(kind, LINE['cloth'])), (.004, .004, .008))
    geo = t.node('ShaderNodeNewGeometry')
    t.emit(col, t.m('SUBTRACT', 1, geo.outputs['Backfacing']))
    return m


def outline(o, width=1.0):
    """Inverted hull: a flipped copy of `o` (same skin / shape keys) pushed out along the normals.
    Per-vertex width = alpha of vertex colour 'Col' (if present) x width. Call after materials are set."""
    me = o.data.copy()
    h = bpy.data.objects.new(o.name + '.line', me)
    bpy.context.scene.collection.objects.link(h)
    h.parent, h.matrix_world = o.parent, o.matrix_world.copy()
    for g in o.vertex_groups:
        h.vertex_groups.new(name=g.name)
    for i, m in enumerate(me.materials):
        me.materials[i] = _line_material(m)
    for m in o.modifiers:
        if m.type == 'ARMATURE': h.modifiers.new('rig', 'ARMATURE').object = m.object
    n = len(me.vertices)
    w = np.ones(n)
    ca = me.color_attributes.get('Col')
    if ca:
        buf = np.zeros(len(ca.data) * 4); ca.data.foreach_get('color', buf)
        a = buf.reshape(-1, 4)[:, 3]
        if ca.domain == 'CORNER':
            li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li)
            w[li] = a
        else:
            w = a
    vg = h.vertex_groups.new(name='_line')
    for i in range(n):
        vg.add([i], float(w[i]), 'REPLACE')
    if (w <= .001).any():                              # width 0: no hull at all (coincident faces hide the surface)
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
        dead = [f for f in bm.faces if all(w[v.index] <= .001 for v in f.verts)]
        bmesh.ops.delete(bm, geom=dead, context='FACES_ONLY')
        bm.to_mesh(me); bm.free()
    smooth_n = me.attributes.get('outline_n')                  # stored smoothed normals, as the game will use them
    if smooth_n:
        sn = np.zeros(len(me.loops) * 3); smooth_n.data.foreach_get('vector', sn)
        me.normals_split_custom_set(sn.reshape(-1, 3).tolist())
    me.flip_normals()
    d = h.modifiers.new('push', 'DISPLACE')
    d.mid_level, d.strength, d.vertex_group, d.direction = 0.0, -.002, '_line', 'CUSTOM_NORMAL' if smooth_n else 'NORMAL'
    h['line_width'] = width
    return h


def _line_widths(mpp):
    for h in bpy.context.scene.objects:
        if 'line_width' in h:
            h.modifiers['push'].strength = -min(.0035, max(.0006, OUTLINE_PX * mpp)) * h['line_width']
            src = bpy.data.objects.get(h.name[:-5])              # the hull has its own copy of the shape keys: follow the piece
            if src and src.data.shape_keys and h.data.shape_keys:
                for k in src.data.shape_keys.key_blocks[1:]:
                    if k.name in h.data.shape_keys.key_blocks: h.data.shape_keys.key_blocks[k.name].value = k.value


def shot(az, el, target, size, w, h, light=None, bg=True):
    """Orthographic render; size = metres covered by the LONGER image side. -> PIL image."""
    S = bpy.context.scene
    cam = S.camera
    a, e = math.radians(az), math.radians(el)
    t = Vector(target)
    cam.location = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * 8
    cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type, cam.data.ortho_scale = 'ORTHO', size
    set_light(*(light if light else (az + 35, 28)), cam_az=az)
    _line_widths(size / max(w, h))
    S.render.resolution_x, S.render.resolution_y = w, h
    _n[0] += 1
    S.render.filepath = f'{_tmp}/{_n[0]}.png'
    bpy.ops.render.render(write_still=True)
    im = Image.open(S.render.filepath).convert('RGBA')
    return background(im) if bg else im


def background(im):
    w, h = im.size
    k = np.linspace(0, 1, h)[:, None, None]
    y, x = np.mgrid[0:h, 0:w]
    glow = np.exp(-(((x - w / 2) / (w * .55)) ** 2 + ((y - h * .42) / (h * .45)) ** 2))[..., None] * 16
    g = np.array(BG[0]) * (1 - k) + np.array(BG[1]) * k + glow
    base = Image.fromarray(np.clip(np.broadcast_to(g, (h, w, 3)), 0, 255).astype(np.uint8)).convert('RGBA')
    base.alpha_composite(im)
    return base


def sheet(images, cols, out=None, labels=None):
    """Grid of PIL images (row height = tallest in the row); optional labels; saves to `out`."""
    rows = [images[i:i + cols] for i in range(0, len(images), cols)]
    W = max(sum(i.width for i in r) + 4 * (len(r) - 1) for r in rows)
    H = sum(max(i.height for i in r) for r in rows) + 4 * (len(rows) - 1)
    R = Image.new('RGB', (W, H), (40, 46, 60))
    y, k = 0, 0
    try: font = ImageFont.truetype('DejaVuSans.ttf', 18)
    except OSError: font = ImageFont.load_default()
    d = ImageDraw.Draw(R)
    for r in rows:
        x = 0
        for im in r:
            R.paste(im.convert('RGB'), (x, y))
            if labels and k < len(labels): d.text((x + 8, y + 6), labels[k], fill=(20, 24, 40), font=font)
            x += im.width + 4
            k += 1
        y += max(i.height for i in r) + 4
    if out: R.save(out)
    return R


# ---------- sheets ----------
def full_figure(azs=(0, 35, 90, 180), h=900, w=None, size=2.2, centre=1.04):
    """Front / 3-4 / side / back of the whole figure, 900 px high."""
    w = w or int(h * .62)
    return [shot(a, 0, (0, 0, centre), size, w, h) for a in azs]


def face_close(azs=(0, 35, 90), px=900, size=.40, z=1.62):
    return [shot(a, 0, (0, 0, z), size, px, px) for a in azs]


def pose_sheet(rg, names=None, az=30, h=560, w=520, size=1.9, centre=1.12):
    """One picture per arm pose; leaves the rig in the A-pose."""
    out = []
    for n in names or rig.TEST_POSES:
        rig.pose(n, rg)
        out.append(shot(az, 8, (0, 0, centre), size, w, h))
    rig.pose('apose', rg)
    return out


# ---------- bone overlay ----------
BONE_COL = (('Twist', (1.0, .45, .05)), ('Sleeve', (.9, .1, .5)), ('Skirt', (.05, .6, .25)), ('Cape', (.55, .1, .8)),
            ('Hair', (.1, .5, .9)), ('Beard', (.9, .9, .9)), ('Hat', (.95, .75, .05)), ('Eye', (.05, .9, .9)), ('', (.95, .12, .05)))


def bone_mesh(rg, names=None, r=.012):
    """Octahedron mesh of the posed bones, one flat colour per family."""
    old = bpy.data.objects.get('bones')
    if old: bpy.data.objects.remove(old)
    bpy.context.view_layer.update()
    V, F, M, mats = [], [], [], []
    for pb in rg.pose.bones:
        if names and pb.name not in names: continue
        a, b = np.array(pb.head), np.array(pb.tail)
        d = b - a
        L = np.linalg.norm(d)
        d = d / L
        u = rig.nrm(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)))
        v = np.cross(d, u)
        rr = min(r, L * .22) * (.6 if 'Twist' in pb.name else 1)
        n = len(V)
        mid = a + d * L * .2
        V += [a, mid + u * rr, mid + v * rr, mid - u * rr, mid - v * rr, b]
        fam = next(i for i, (k, _) in enumerate(BONE_COL) if k in pb.name)
        for i in range(4):
            p, q = 1 + i, 1 + (i + 1) % 4
            F += [(n, n + q, n + p), (n + 5, n + p, n + q)]
            M += [fam, fam]
    me = bpy.data.meshes.new('bones')
    me.from_pydata([list(v) for v in V], [], F)
    for k, c in BONE_COL:
        name = 'bone_' + (k or 'body')
        m = bpy.data.materials.get(name)
        if not m:
            m = bpy.data.materials.new(name)
            t = _NT(m)
            geo = t.node('ShaderNodeNewGeometry')
            sh = t.m('MULTIPLY_ADD', t.m('ABSOLUTE', t.v('DOT_PRODUCT', geo.outputs['Normal'], geo.outputs['Incoming'])), .7, .35)
            t.emit(t.v('SCALE', c, sh))
        me.materials.append(m)
    me.polygons.foreach_set('material_index', np.array(M, 'i4'))
    o = bpy.data.objects.new('bones', me)
    bpy.context.scene.collection.objects.link(o)
    return o


def shot_bones(rg, az, el, target, size, w, h, names=None, alpha=.92):
    """Render the scene, then the posed bones on top of it (x-ray)."""
    S = bpy.context.scene
    bm = bpy.data.objects.get('bones')
    if bm: bpy.data.objects.remove(bm)
    base = shot(az, el, target, size, w, h)
    bm = bone_mesh(rg, names)
    hidden = [o for o in S.objects if o.type == 'MESH' and o != bm and not o.hide_render]
    for o in hidden: o.hide_render = True
    top = shot(az, el, target, size, w, h, bg=False)
    for o in hidden: o.hide_render = False
    bpy.data.objects.remove(bm)
    a = np.array(top)
    a[..., 3] = (a[..., 3] * alpha).astype(np.uint8)
    base.alpha_composite(Image.fromarray(a))
    return base
