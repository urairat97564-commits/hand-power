# คลิปตัวอย่างของทุกท่า: clip.py ไฟล์.blend ออก.mp4 "az el dist x y z" ท่า[*รอบ],… (W SPP STEP=ข้ามเฟรม PART=i/n แบ่งงาน GROUND)
import bpy, sys, math, os
from mathutils import Vector
E = os.environ.get; out = sys.argv[2]; D = out + '.d'; os.makedirs(D, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1])); S = bpy.context.scene; rg = next(o for o in S.objects if o.type == 'ARMATURE')
for o in S.objects:
    if o.type == 'MESH' and o.name.endswith('_l'): o.hide_render = True
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.20, .26, .38, 1); l = bpy.data.lights.new('s', 'SUN'); l.energy = 4.5; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (.7, 0, .6); S.collection.objects.link(lo)
W = int(E('W', 640)); S.render.engine = 'CYCLES'; S.cycles.samples = int(E('SPP', 4)); S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.render.resolution_x, S.render.resolution_y = W, W * 9 // 16; S.view_settings.view_transform = 'Standard'; S.render.threads_mode = 'FIXED'; S.render.threads = int(E('TH', 2)); S.render.use_persistent_data = True
if E('GROUND'): bpy.ops.mesh.primitive_plane_add(size=60); m = bpy.data.materials.new('g'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.10, .13, .12, 1); bpy.context.object.data.materials.append(m)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co; z, e, d, *t = map(float, sys.argv[3].split()); z, e, t = math.radians(z), math.radians(e), Vector(t); co.location = t + Vector((math.cos(z) * math.cos(e), math.sin(z) * math.cos(e), math.sin(e))) * d; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler()
st = int(E('STEP', 2)); pi, pn = map(int, E('PART', '0/1').split('/')); rg.animation_data_create(); i = 0; done = {}
import shutil
for a in sys.argv[4].split(','):
    a, _, r = a.partition('*'); ac = bpy.data.actions[a]; n = int(ac.frame_end) - (1 if ac.use_cyclic else 0)
    for q in range(int(r or 1)):
        for f in range(1, n + 1, st):
            p = f'{D}/{i:04d}.png'; k = (a, f)
            if k in done: open(p + '.dup', 'w').write(done[k])
            elif i % pn == pi: rg.animation_data.action = ac; rg.animation_data.action_slot = ac.slots[0]; S.frame_set(f); S.render.filepath = p; bpy.ops.render.render(write_still=True)
            done.setdefault(k, p); i += 1
