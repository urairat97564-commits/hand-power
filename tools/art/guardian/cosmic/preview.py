# ดูร่างแบบสีแบน: python preview.py [ชื่อรอบ] → sheet (เทียบภาพออกแบบ) · python preview.py final → stage1.png compare.png
import sys, os, math, tempfile, time, numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import body as B, gear, rings, cloth
import bpy
from mathutils import Vector
from PIL import Image
OUT = os.environ.get('O', '.') + '/cosmic'; REF = os.environ.get('REF')
# สี (เชิงเส้น), โลหะ, ด้าน, เรือง, ทึบ
MAT = dict(thin_rib1=(.3, .5, .8), thin_rib2=(.4, .4, .8), thin_rib3=(.7, .4, .7), crystal=((.065, .028, .22), .1, .46, .10, 1), crystal_hi=((.16, .10, .45), .1, .25, .2, 1), mask=((.085, .045, .28), .2, .25, .08, 1), mask_edge=((.22, .20, .62), .2, .25, .25, 1),
    crown=((.20, .17, .68), .15, .18, .28, 1), glow=((.62, .80, 1.), 0, .3, 2.6, 1), core=((.90, .82, 1.), 0, .3, 3.2, 1), glow_soft=((.55, .38, 1.), 0, .3, 1.5, 1),
    gold=((.24, .16, .070), .85, .36, 0, 1), gold_dk=((.085, .058, .040), .8, .42, 0, 1), trim=((.50, .36, .18), .9, .28, .03, 1), gem=((.08, .42, .95), 0, .08, 1.1, 1),
    ring=((.30, .22, .13), .8, .35, 0, 1), ring_dk=((.10, .07, .04), .8, .45, 0, 1), ring_edge=((.52, .38, .18), .9, .3, 0, 1), rune=((.50, .42, .95), 0, .4, .8, 1),
    thin_top=((.06, .34, .52), 0, .35, .2, .72), thin_mid=((.18, .17, .55), 0, .35, .22, .72), thin_low=((.55, .18, .48), 0, .35, .3, .76), thin_front=((.42, .52, .66), 0, .45, .10, .96),
    greave=((.16, .13, .50), .25, .18, .1, 1), ridge=((.45, .65, 1.), 0, .3, .9, 1), crown_glow=((.40, .45, 1.), 0, .3, 1.4, 1), star=((.80, .90, 1.), 0, .3, 3., 1))
def pieces():
    t = time.time(); B.OUT.clear(); bpy.ops.wm.read_factory_settings(use_empty=True)
    B.body(); B.head(); B.hands(); gear.gear(); rings.rings(); cloth.cloth(); print('built', round(time.time() - t)); return list(B.OUT)
def normals(V, F, lim):      # เรียบ แต่หักคมตรงเหลี่ยมผลึก
    pass
def scene(P):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; M = {}
    for k, (c, mt, ro, em, al) in MAT.items():
        m = bpy.data.materials.new(k); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Metallic'].default_value = mt; p.inputs['Roughness'].default_value = ro; p.inputs['Emission Color'].default_value = (*c, 1); p.inputs['Emission Strength'].default_value = em; p.inputs['Alpha'].default_value = al; M[k] = m
    tris = {}
    for p in P:
        for s in ((1, -1) if p.mir else (1,)):
            V = p.V * np.array([s, 1, 1]); F = p.F if s > 0 else [f[::-1] for f in p.F]
            me = bpy.data.meshes.new('m'); me.from_pydata(V.tolist(), [], F)
            if p.smooth or p.tag in ('body', 'hand', 'head'):
                me.shade_smooth()
                if not p.smooth: me.set_sharp_from_angle(angle=math.radians(14))
            names = sorted(set(p.mat))
            for n in names: me.materials.append(M[n])
            me.polygons.foreach_set('material_index', np.array([names.index(n) for n in p.mat], 'i4')); S.collection.objects.link(bpy.data.objects.new('m', me))
        g = dict(body='body', hand='body', core='body', head='head+crown', crown='head+crown', glow='head+crown', armor='armor', gem='armor', cloth='cloth').get(p.tag, 'rings'); tris[g] = tris.get(g, 0) + p.ntri()
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
    lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.16, .17, .24, 1); mx.inputs[7].default_value = (.016, .019, .027, 1); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(mx.outputs[2], bg.inputs[0])
    for rot, e, col in (((.85, 0, 2.6), 2.8, (1, .96, .92)), ((1.2, 0, 4.4), 1.5, (.75, .7, 1)), ((1.0, 0, .5), 1.7, (.7, .85, 1)), ((1.35, 0, 3.6), 1.0, (.8, .9, 1))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = col; o = bpy.data.objects.new('s', l); o.rotation_euler = rot; S.collection.objects.link(o)
    S.render.engine = 'CYCLES'; S.cycles.samples = 12; S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.cycles.transparent_max_bounces = 16; S.view_settings.view_transform = 'Standard'; S.render.threads_mode = 'FIXED'; S.render.threads = 2
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co
    return S, co, c, tris
T = tempfile.mkdtemp()
def shot(S, co, c, az, el, t, size, w, h):
    z, e, t = math.radians(az), math.radians(el), Vector(t); co.location = t + Vector((math.cos(z) * math.cos(e), math.sin(z) * math.cos(e), math.sin(e))) * 12; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler()
    c.type = 'ORTHO'; c.ortho_scale = size; S.render.resolution_x, S.render.resolution_y = w, h; f = f'{T}/{len(os.listdir(T))}.png'; S.render.filepath = f; bpy.ops.render.render(write_still=True); return Image.open(f).convert('RGB')
BG = (33, 37, 47)
VIEWS = ((90, 0), (0, 0), (270, 0), (122, 4))
def refrow():
    a = Image.open(REF).convert('RGB'); R = Image.new('RGB', (1600, 800), BG)
    for i, (x0, x1) in enumerate(((766, 965), (963, 1133), (1125, 1325), (1310, 1495))):
        h = 390; k = 800 / h; q = a.crop((x0, 22, x1, 412)); q = q.resize((round(q.width * k), 800), Image.BICUBIC); R.paste(q, (i * 400 + 200 - q.width // 2, 0))
    return R
def views(S, co, c):      # กรอบเดียวกับภาพออกแบบ: พื้น y=398 ยอด y=32.5 ของช่วง 22..412
    mpp = 3.0 / 365.5; h = 390 * mpp; cz = (398 - 217) * mpp; R = Image.new('RGB', (1600, 800), BG)
    for i, (az, el) in enumerate(VIEWS): R.paste(shot(S, co, c, az, el, (0, 0, cz), h, 400, 800), (i * 400, 0))
    return R
def main():
    P = pieces(); S, co, c, tris = scene(P); os.makedirs(OUT, exist_ok=True); name = (sys.argv[1:] or ['round'])[0]
    V = np.concatenate([p.V for p in P]); print('tris', tris, 'total', sum(tris.values()), 'zmin %.3f zmax %.3f xmax %.3f ymin %.3f' % (V[:, 2].min(), V[:, 2].max(), np.abs(V[:, 0]).max(), V[:, 1].min()))
    if name == 'close':
        R = Image.new('RGB', (1600, 600), BG)
        for i, (az, el, t, sz) in enumerate(((90, 0, (0, 0, 2.68), .9), (30, 5, (0, 0, 2.66), .9), (60, 5, (.66, .03, 1.38), .55), (90, 5, (0, 0, 2.05), 1.25))): R.paste(shot(S, co, c, az, el, t, sz, 400, 600), (i * 400, 0))
        R.save(OUT + '/close.png'); return
    row = views(S, co, c)
    if name != 'final':
        Q = Image.new('RGB', (1600, 1600), BG); Q.paste(refrow(), (0, 0)); Q.paste(row, (0, 800)); Q.save(f'{OUT}/{name}.png'); return
    Q = Image.new('RGB', (1600, 1600), BG); Q.paste(refrow(), (0, 0)); Q.paste(row, (0, 800)); Q.save(OUT + '/compare.png')
    R = Image.new('RGB', (1600, 1400), BG); R.paste(row, (0, 0))
    R.paste(shot(S, co, c, 90, 0, (0, 0, 2.66), .92, 600, 600), (0, 800)); R.paste(shot(S, co, c, 40, 8, (.66, .03, 1.37), .50, 600, 600), (600, 800))
    tiny = shot(S, co, c, 90, 0, (0, 0, 1.52), 3.3, 220, 220); R.paste(tiny, (1290, 850)); R.paste(tiny.resize((110, 110), Image.LANCZOS), (1345, 1150)); R.save(OUT + '/stage1.png')
if __name__ == '__main__': main()
