# ดูร่างแบบสีแบน: python preview.py → stage1.png (หน้า ข้าง หลัง 3/4 หัว กำปั้น และภาพเล็กระยะไกล)
import sys, os, math, tempfile, numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import model as MD
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw
OUTDIR = os.environ.get('O', '.') + '/earthking'
# สี (เชิงเส้น), โลหะ, ด้าน, เรือง
MAT = dict(rock=((.058, .036, .024), 0, .66, 0), edge=((.27, .15, .072), 0, .55, 0), face=((.085, .054, .037), 0, .6, 0), faceedge=((.30, .17, .085), 0, .5, 0),
    core=((1., .34, .012), 0, .8, 1.8), gold=((1.0, .60, .08), .8, .28, .16), golddk=((.55, .28, .04), .8, .4, .05), armor=((.050, .032, .023), .2, .45, 0),
    seam=((.80, .17, .006), 0, .6, .9), beard=((.60, .43, .23), 0, .75, 0), beard_dk=((.30, .21, .12), 0, .8, 0), mous=((.50, .37, .23), 0, .75, 0), mous_dk=((.27, .19, .11), 0, .8, 0),
    ruby=((.60, .012, .008), .1, .08, .35), eye=((1., .80, .28), 0, .3, 5.), glow=((1., .62, .10), 0, .3, 2.2))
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
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; bg.inputs[0].default_value = (.20, .18, .19, 1); bg.inputs[1].default_value = 1.
    lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.20, .18, .19, 1); mx.inputs[7].default_value = (.012, .010, .012, 1); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(mx.outputs[2], bg.inputs[0])
    for rot, e, col in (((.85, 0, 2.6), 3.6, (1, .95, .88)), ((1.2, 0, 4.4), 1.6, (1, .72, .45)), ((1.0, 0, .5), 2.0, (.8, .85, 1))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = col; o = bpy.data.objects.new('s', l); o.rotation_euler = rot; S.collection.objects.link(o)
    S.render.engine = 'CYCLES'; S.cycles.samples = 12; S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.view_settings.view_transform = 'Standard'; S.render.threads_mode = 'FIXED'; S.render.threads = 2
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co
    return S, co, c, tris
def shot(S, co, c, az, el, t, size, w, h, T, ortho=True):
    z, e, t = math.radians(az), math.radians(el), Vector(t); d = 12 if ortho else size; co.location = t + Vector((math.cos(z) * math.cos(e), math.sin(z) * math.cos(e), math.sin(e))) * d; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler()
    c.type = 'ORTHO' if ortho else 'PERSP'; c.ortho_scale = size; c.lens = 50; S.render.resolution_x, S.render.resolution_y = w, h; f = f'{T}/{len(os.listdir(T))}.png'; S.render.filepath = f; bpy.ops.render.render(write_still=True); return Image.open(f).convert('RGB')
def main():
    P = MD.pieces(); S, co, c, tris = scene(P); T = tempfile.mkdtemp(); R = Image.new('RGB', (1600, 940), (12, 10, 12))
    for i, (az, el) in enumerate(((90, 3), (180, 3), (270, 3), (58, 10))): R.paste(shot(S, co, c, az, el, (0, 0, 1.88), 4.35, 400, 470, T), (i * 400, 0))
    R.paste(shot(S, co, c, 80, 0, (0, .2, 2.99), 1.55, 520, 470, T), (0, 470))
    R.paste(shot(S, co, c, 40, 4, (1.25, .15, 1.28), 1.35, 520, 470, T), (520, 470))
    R.paste(shot(S, co, c, 68, -6, (0, 0, 1.9), 7.6, 400, 470, T, False), (1040, 470))
    tiny = shot(S, co, c, 90, 0, (0, 0, 1.8), 4.0, 140, 140, T); R.paste(tiny, (1450, 600)); R.paste(tiny.resize((70, 70), Image.LANCZOS), (1490, 760))
    os.makedirs(OUTDIR, exist_ok=True); R.save(OUTDIR + '/stage1.png')
    ref = os.environ.get('REF')      # ภาพเทียบ (เก็บนอก repo เท่านั้น)
    if ref:
        a = Image.open(ref).convert('RGB').crop((575, 0, 1135, 275)).resize((1200, 589), Image.LANCZOS); Q = Image.new('RGB', (1600, 589 + 470), (12, 10, 12)); Q.paste(a, (0, 0)); Q.paste(R.crop((0, 0, 1600, 470)), (0, 589)); Q.save(OUTDIR + '/compare.png')
    V = np.concatenate([p.V for p in P]); print('tris', tris, 'total', sum(tris.values()), 'zmin %.3f zmax %.3f xmax %.3f' % (V[:, 2].min(), V[:, 2].max(), V[:, 0].max()))
if __name__ == '__main__': main()
