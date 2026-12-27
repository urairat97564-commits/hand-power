# แผ่นตรวจท่า: sheet.py ไฟล์.blend ออก.png ท่า "az el dist x y z" เฟรม,เฟรม,… (W=ความกว้างช่อง COLS=คอลัมน์ HIDE=ชื่อวัตถุที่ซ่อน)
import bpy, sys, math, os, tempfile
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1])); S = bpy.context.scene; rg = next(o for o in S.objects if o.type == 'ARMATURE'); E = os.environ.get
for o in S.objects:
    if o.type == 'MESH' and o.name.endswith('_l'): o.hide_render = False
    if o.name in E('HIDE', '').split(',') or (o.type == 'MESH' and o.name.endswith('_l') and o.name[:-1] + 'h' not in E('HIDE', '')): o.hide_render = True
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .42, .55, 1); l = bpy.data.lights.new('s', 'SUN'); l.energy = 4; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (.7, 0, .6); S.collection.objects.link(lo)
W = int(E('W', 400)); S.render.engine = 'CYCLES'; S.cycles.samples = int(E('SPP', 6)); S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.render.resolution_x, S.render.resolution_y = W, W * 3 // 4; S.view_settings.view_transform = 'Standard'
if E('GROUND'): bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); m = bpy.data.materials.new('g'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.12, .16, .12, 1); bpy.context.object.data.materials.append(m)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co; T = tempfile.mkdtemp(); IM = []; rg.animation_data_create()
for a in sys.argv[3].split(','):
    if a != '-':
        rg.animation_data.action = bpy.data.actions[a]
        if bpy.data.actions[a].slots: rg.animation_data.action_slot = bpy.data.actions[a].slots[0]
    for v in sys.argv[4].split(';'):
        z, e, d, *t = map(float, v.split()); z, e, t = math.radians(z), math.radians(e), Vector(t); co.location = t + Vector((math.cos(z) * math.cos(e), math.sin(z) * math.cos(e), math.sin(e))) * d; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler()
        for f in sys.argv[5].split(','): S.frame_set(int(f)); p = f'{T}/{len(IM)}.png'; S.render.filepath = p; bpy.ops.render.render(write_still=True); IM.append(p)
from PIL import Image; n = len(IM); cl = int(E('COLS', min(4, n))); R = Image.new('RGB', (W * cl, W * 3 // 4 * math.ceil(n / cl)))
for i, p in enumerate(IM): R.paste(Image.open(p).convert('RGB'), (i % cl * W, i // cl * (W * 3 // 4)))
R.save(sys.argv[2])
