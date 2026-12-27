# ดูร่างแบบสีแบน: python preview.py [ชื่อรอบ] → stage1.png (หน้า ข้าง หลัง 3/4 หัว มือจับค้อน ภาพเล็กระยะไกล) + compare.png เมื่อมี REF
import sys, os, math, tempfile, numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import body as B, gear as G, hammer as H
import bpy
from mathutils import Vector
from PIL import Image
OUTDIR = os.environ.get('O', '.') + '/thundergod'
# สี (เชิงเส้น), โลหะ, ด้าน, เรือง
MAT = dict(skin=((.050, .038, .27), 0, .48, 0), lip=((.055, .028, .17), 0, .4, 0), lid=((.04, .02, .14), 0, .4, 0), nail=((.16, .13, .36), 0, .3, 0), eye=((.75, .60, 1.), 0, .3, 3.5), trouser=((.014, .014, .034), 0, .75, 0), cloth=((.018, .018, .048), 0, .8, 0),
    leather=((.045, .022, .016), 0, .6, 0), armor=((.052, .034, .045), .5, .4, 0), gold=((1.0, .58, .09), .85, .28, .05), golddk=((.34, .18, .035), .85, .36, 0),
    ruby=((.55, .012, .012), .1, .1, .35), violet=((.36, .08, 1.), 0, .1, 1.6), glow=((.55, .22, 1.), 0, .3, 3.),
    hair=((.58, .57, .62), 0, .65, 0), hair_dk=((.34, .33, .42), 0, .7, 0))
def model():
    P, bv = B.build(); G.build(bv); n = len(B.OUT); H.build(); ham = B.OUT[n:]; print('hammer tris', sum(q.ntri() for q in ham)); H.place(ham, B.GRIP, B.FIST_AXIS); return list(B.OUT)
def scene(P):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; M = {}
    for k, (c, mt, ro, em) in MAT.items():
        m = bpy.data.materials.new(k); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Metallic'].default_value = mt; p.inputs['Roughness'].default_value = ro; p.inputs['Emission Color'].default_value = (*c, 1); p.inputs['Emission Strength'].default_value = em; M[k] = m
    tris = {}
    for p in P:
        for s in ((1, -1) if p.mir else (1,)):
            V = p.V * np.array([s, 1, 1]); F = p.F if s > 0 else [f[::-1] for f in p.F]
            me = bpy.data.meshes.new('m'); me.from_pydata(V.tolist(), [], F)
            if p.smooth: me.shade_smooth()
            names = sorted(set(p.mat))
            for n in names: me.materials.append(M[n])
            me.polygons.foreach_set('material_index', np.array([names.index(n) for n in p.mat], 'i4')); S.collection.objects.link(bpy.data.objects.new('m', me))
        tris[p.tag] = tris.get(p.tag, 0) + p.ntri()
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
    lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.24, .22, .26, 1); mx.inputs[7].default_value = (.010, .009, .014, 1); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(mx.outputs[2], bg.inputs[0])
    for rot, e, col in (((.85, 0, 2.6), 3.4, (1, .95, .90)), ((1.2, 0, 4.4), 1.7, (.75, .60, 1.)), ((1.0, 0, .5), 2.2, (.85, .88, 1))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = col; o = bpy.data.objects.new('s', l); o.rotation_euler = rot; S.collection.objects.link(o)
    S.render.engine = 'CYCLES'; S.cycles.samples = 12; S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.view_settings.view_transform = 'Standard'; S.render.threads_mode = 'FIXED'; S.render.threads = 2
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co
    return S, co, c, tris
T = tempfile.mkdtemp()
def shot(S, co, c, az, el, t, size, w, h, ortho=True):
    z, e, t = math.radians(az), math.radians(el), Vector(t); d = 12 if ortho else size; co.location = t + Vector((math.cos(z) * math.cos(e), math.sin(z) * math.cos(e), math.sin(e))) * d; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler()
    c.type = 'ORTHO' if ortho else 'PERSP'; c.ortho_scale = size; c.lens = 50; S.render.resolution_x, S.render.resolution_y = w, h; f = f'{T}/{len(os.listdir(T))}.png'; S.render.filepath = f; bpy.ops.render.render(write_still=True); return Image.open(f).convert('RGB')
def main():
    P = model(); S, co, c, tris = scene(P); R = Image.new('RGB', (1600, 940), (14, 12, 18)); sz = 3.45; t = (0, -.2, 1.55)
    for i, (az, el) in enumerate(((90, 2), (0, 2), (270, 2), (55, 8))):
        im = shot(S, co, c, az, el, t, sz, 400, 470)
        if i == 1: im = im.transpose(Image.FLIP_LEFT_RIGHT)      # ด้านข้างหันซ้ายเหมือนแบบ
        R.paste(im, (i * 400, 0))
    R.paste(shot(S, co, c, 72, 2, (0, .1, 2.33), 1.20, 520, 470), (0, 470))
    R.paste(shot(S, co, c, 30, -14, (1.03, -.12, .85), .80, 520, 470), (520, 470))
    R.paste(shot(S, co, c, 66, -4, (0, -.2, 1.6), 6.4, 400, 470, False), (1040, 470))
    tiny = shot(S, co, c, 90, 0, t, sz, 140, 140); R.paste(tiny, (1450, 560)); R.paste(tiny.resize((70, 70), Image.LANCZOS), (1490, 740))
    os.makedirs(OUTDIR, exist_ok=True); R.save(OUTDIR + '/stage1.png')
    ref = os.environ.get('REF')      # ภาพเทียบ (เก็บนอก repo เท่านั้น)
    if ref:
        a = Image.open(ref).convert('RGB').crop((570, 15, 1135, 260)).resize((1600, 694), Image.LANCZOS); Q = Image.new('RGB', (1600, 694 + 640), (14, 12, 18)); Q.paste(a, (0, 0))
        xs = (0, 533, 1066)
        for i, az in enumerate((90, 0, 270)):
            im = shot(S, co, c, az, 2, t, 3.25, 533, 640)
            if i == 1: im = im.transpose(Image.FLIP_LEFT_RIGHT)
            Q.paste(im, (xs[i], 694))
        Q.save(OUTDIR + '/compare.png')
    V = np.concatenate([p.V for p in P]); print('tris', tris, 'total', sum(tris.values()), 'zmin %.3f zmax %.3f xmax %.3f' % (V[:, 2].min(), V[:, 2].max(), V[:, 0].max()))
if __name__ == '__main__': main()
