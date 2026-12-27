# ดูเนื้อปั้นดิบเร็วๆ (สีเดียว): look.show([(V, F, สี)], ออก.png, ["az el dist x y z", …])
import bpy, math, os, tempfile
from mathutils import Vector
def show(M, out, views, W=520, spp=8, cols=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    for i, (V, F, c) in enumerate(M):
        me = bpy.data.meshes.new('m'); me.from_pydata(V.tolist(), [], F.tolist()); me.shade_smooth(); o = bpy.data.objects.new('m', me); S.collection.objects.link(o); mt = bpy.data.materials.new('m'); mt.use_nodes = True; p = mt.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (*c, 1); p.inputs['Roughness'].default_value = .45; me.materials.append(mt)
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .42, .55, 1); l = bpy.data.lights.new('s', 'SUN'); l.energy = 4; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (.7, 0, .6); S.collection.objects.link(lo); S.render.engine = 'CYCLES'; S.cycles.samples = spp; S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.render.resolution_x, S.render.resolution_y = W, W * 3 // 4; S.view_settings.view_transform = 'Standard'; c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co; T = tempfile.mkdtemp(); I = []
    for v in views: z, e, d, *t = map(float, v.split()); z, e, t = math.radians(z), math.radians(e), Vector(t); co.location = t + Vector((math.cos(z) * math.cos(e), math.sin(z) * math.cos(e), math.sin(e))) * d; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = f'{T}/{len(I)}.png'; bpy.ops.render.render(write_still=True); I.append(S.render.filepath)
    from PIL import Image; n = len(I); cl = cols or min(3, n); R = Image.new('RGB', (W * cl, W * 3 // 4 * math.ceil(n / cl))); [R.paste(Image.open(p).convert('RGB'), (i % cl * W, i // cl * (W * 3 // 4))) for i, p in enumerate(I)]; R.save(out)
