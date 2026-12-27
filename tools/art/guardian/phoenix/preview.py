# ดูแบบขั้น 1: ร่างปั้น + ขนครบ สีเรียบหยาบตามชิ้น → $O/phoenix/stage1.png
# python preview.py [cmp|parts|all]
import sys, os, math, time; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import *
import body as B, feathers as FE
from mathutils import Vector
def meshes():      # [(ชิ้น, จุด, หน้า, สี, เหลี่ยม)]
    bd, hd, ft = B.body(), B.head(), B.feet(); bag = FE.build(bd, hd, ft); rim, iris, pup = B.eyes()
    M = [('body', *bd, (.16, .42, .75), False), ('head', *hd, (.66, .76, .88), True), ('feet', *ft, (.30, .58, .84), True),
         ('beak', *B.beak(), (.62, .78, .92), True), ('beak', *B.jaw(), (.44, .62, .86), True), ('tongue', *B.tongue(), (.03, .06, .25), False),
         ('eye', *rim, (.004, .012, .09), False), ('eye', *iris, (.02, .75, 1.0), False), ('eye', *pup, (.001, .01, .05), False), ('claw', *B.claws(), (.72, .86, .96), False), ('gem', *B.gem(), (.01, .65, 1.0), True)]
    M += [(part, V, F, FE.COL[c], True) for (part, c), (V, F) in bag.mirrored().items()]
    return M
def count(M):
    n = {}
    for p, V, F, c, fl in M: n[p] = n.get(p, 0) + len(F)
    g = dict(body_sculpt=('body',), body_feathers=('bodyf', 'thighf'), wings=('wing',), tail=('tail',), head_legs=('head', 'headf', 'crest', 'feet', 'beak', 'tongue', 'eye', 'claw', 'gem'))
    print('tris', {k: sum(n.get(p, 0) for p in v) for k, v in g.items()}, 'total', sum(n.values()))
EMIT = {(.02, .75, 1.0): 1.2, (.01, .65, 1.0): .9, (.20, .80, .95): .18}
def show(M, out, views, spp=10, bg=(8, 14, 34)):      # views = [(az, el, dist, เป้า, กว้าง, สูง, ortho หรือ None)]
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; mats = {}
    for part, V, F, c, flat in M:
        if flat: V = V[F].reshape(-1, 3); F = np.arange(len(V)).reshape(-1, 3)
        me = bpy.data.meshes.new('m'); me.from_pydata(V.tolist(), [], F.tolist()); me.shade_flat() if flat else me.shade_smooth(); o = bpy.data.objects.new('m', me); S.collection.objects.link(o)
        if c not in mats:
            mt = mats[c] = bpy.data.materials.new('m'); mt.use_nodes = True; p = mt.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = .38
            p.inputs['Emission Color'].default_value = (*c, 1); p.inputs['Emission Strength'].default_value = EMIT.get(c, .06)
        me.materials.append(mats[c])
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.30, .40, .60, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
    for e, rz, rx in ((2.4, -.7, .85), (.8, 2.4, 1.2)): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (rx, 0, rz); S.collection.objects.link(lo); lights = lo
    suns = [o for o in S.objects if o.type == 'LIGHT']
    S.render.engine = 'CYCLES'; S.cycles.samples = spp; S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.view_settings.view_transform = 'Standard'; S.render.film_transparent = True
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); S.collection.objects.link(co); S.camera = co
    import tempfile; T = tempfile.mkdtemp(); I = []
    from PIL import Image
    for i, (az, el, dist, tg, W, H, ortho) in enumerate(views):
        z, e, t = math.radians(az), math.radians(el), Vector(tg); co.location = t + Vector((math.cos(z) * math.cos(e), math.sin(z) * math.cos(e), math.sin(e))) * dist; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler()
        cam.type = 'ORTHO' if ortho else 'PERSP'; cam.lens = 85
        if ortho: cam.ortho_scale = ortho
        for k, lo in enumerate(suns): lo.rotation_euler = ((.85, 1.2)[k], 0, z + math.pi / 2 + (-.65, 2.6)[k])      # ไฟหมุนตามกล้อง
        S.render.resolution_x, S.render.resolution_y = W, H; S.render.filepath = f'{T}/{i}.png'; bpy.ops.render.render(write_still=True)
        a = Image.open(S.render.filepath).convert('RGBA'); b = Image.new('RGBA', a.size, (*bg, 255)); b.alpha_composite(a); I.append(b.convert('RGB'))
    return I
# กรอบภาพด้านข้างของแผ่นแบบ (พิกเซลตาราง → เมตร)
PX = 2.3 / 975; CROP = (-40, -140, 1140, 1190)
def sideview(W=900):
    x0, y0, x1, y1 = CROP; yw = (260 - (x0 + x1) / 2) * PX; zw = (1160 - (y0 + y1) / 2) * PX; H = round(W * (y1 - y0) / (x1 - x0))
    return (180, 0, 12, (0, yw, zw), W, H, max(x1 - x0, y1 - y0) * PX)
def refside(W, H):
    from PIL import Image
    x0, y0, x1, y1 = CROP; return Image.open(os.environ['SP'] + '/ref/phoenix.jpg').convert('RGB').resize((W, H), 3, box=(815 + x0 / 6, 55 + y0 / 6, 815 + x1 / 6, 55 + y1 / 6))
def hjoin(L):
    from PIL import Image
    R = Image.new('RGB', (sum(i.width for i in L), max(i.height for i in L)), (8, 14, 34)); x = 0
    for i in L: R.paste(i, (x, 0)); x += i.width
    return R
def vjoin(L):
    from PIL import Image
    R = Image.new('RGB', (max(i.width for i in L), sum(i.height for i in L)), (8, 14, 34)); y = 0
    for i in L: R.paste(i, (0, y)); y += i.height
    return R
def label(im, t):
    from PIL import ImageDraw
    ImageDraw.Draw(im).text((8, 6), t, fill=(255, 230, 90)); return im
if __name__ == '__main__':
    t = time.time(); mode = sys.argv[1] if len(sys.argv) > 1 else 'all'; o = os.environ['O'] + '/phoenix'; os.makedirs(o, exist_ok=True); M = meshes(); count(M)
    lo = np.min([m[1].min(0) for m in M], 0); hi = np.max([m[1].max(0) for m in M], 0); print('bbox', lo.round(2), hi.round(2), 'build', int(time.time() - t), 's')
    ctr = (0, -.55, 1.50)
    if mode == 'cmp':
        v = sideview(); a = show(M, o, [v])[0]; hjoin([refside(*a.size), a]).save(o + '/cmp.png')
        hjoin(show(M, o, [(90, 2, 11, (0, 0, 1.50), 700, 800, 3.4), (50, 8, 11, (0, -.55, 1.45), 800, 800, 3.6), (270, 8, 11, (0, -.55, 1.50), 700, 800, 3.4)])).save(o + '/cmp3.png')
    elif mode == 'parts':
        hjoin(show(M, o, [(180, 2, 3.0, (0, .30, 1.82), 800, 700, .66), (135, 12, 3.0, (0, .34, 1.80), 700, 700, .62), (150, 14, 3.0, (.1, .08, .14), 700, 700, .66), (180, 0, 6, (0, .15, 1.20), 700, 700, 1.30)])).save(o + '/parts.png')
    else:
        r1 = show(M, o, [(90, 2, 11, (0, 0, 1.55), 700, 860, 3.45), sideview(760), (270, 4, 11, (0, -.3, 1.55), 700, 860, 3.45), (48, 8, 11, (0, -.55, 1.50), 860, 860, 3.6)], spp=14)
        h = r1[1].height; r1 = [i if i.height == h else i.resize((round(i.width * h / i.height), h), 3) for i in r1]
        r2 = show(M, o, [(175, 4, 3.0, (0, .30, 1.84), 860, 700, .70), (148, 14, 3.0, (.08, .07, .15), 700, 700, .66), (185, 26, 8, (0, -1.15, .65), 1000, 700, 2.55), (140, 6, 24, (0, -.55, 1.45), 220, 165, None)], spp=14)
        far = r2[3]
        from PIL import Image
        box = Image.new('RGB', (460, 700), (8, 14, 34)); box.paste(far, (120, 100)); box.paste(far.resize((440, 330), 0), (10, 320)); r2[3] = box
        for i, n in zip(r1 + r2, ('front', 'side', 'back', '3/4', 'head', 'claw', 'tail', 'far W=220 (and x2)')): label(i, n)
        vjoin([hjoin(r1), hjoin(r2)]).save(o + '/stage1.png'); v = sideview(); a = show(M, o, [v])[0]; hjoin([refside(*a.size), a]).save(o + '/cmp.png')
    print('done', int(time.time() - t), 's')
