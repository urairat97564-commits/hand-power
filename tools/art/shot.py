# ภาพตรวจไฟล์ .blend ใดก็ได้: shot.py ไฟล์.blend ออก.png "az el dist x y z" … (POSE=1 = ลองงอกระดูก · ACT=ชื่อท่า FR=เฟรม)
import bpy, sys, math, os
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1])); S = bpy.context.scene; rg = next((o for o in S.objects if o.type == 'ARMATURE'), None)
if os.environ.get('POSE') and rg:
    for b, e in (('w_hum.R', (0, 0, .5)), ('w_hum.L', (0, 0, -.5)), ('w_fore.R', (.3, 0, 0)), ('spine03', (.25, 0, 0)), ('spine12', (.0, 0, .25)), ('spine16', (.0, 0, .3)), ('jaw', (.4, 0, 0)), ('f_low.R', (.6, 0, 0))): q = rg.pose.bones[b]; q.rotation_mode = 'XYZ'; q.rotation_euler = e
if os.environ.get('ACT') and rg: rg.animation_data_create(); rg.animation_data.action = bpy.data.actions[os.environ['ACT']]; S.frame_set(int(os.environ.get('FR', 1)))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .42, .55, 1); l = bpy.data.lights.new('s', 'SUN'); l.energy = 4; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (.7, 0, .6); S.collection.objects.link(lo)
S.render.engine = 'CYCLES'; S.cycles.samples = 12; S.cycles.use_denoising = True; W = int(os.environ.get('W', 640)); S.render.resolution_x, S.render.resolution_y = W, W * 5 // 8; S.view_settings.view_transform = 'Standard'
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co; IM = []
for i, v in enumerate(sys.argv[3:]):
    a, e, d, *t = map(float, v.split()); a, e, t = math.radians(a), math.radians(e), Vector(t); co.location = t + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * d; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler(); f = sys.argv[2] + f'.{i}.png'; S.render.filepath = os.path.abspath(f); bpy.ops.render.render(write_still=True); IM.append(f)
from PIL import Image; A = [Image.open(f).convert('RGB') for f in IM]; n = len(A); cl = min(2, n); w_, h_ = A[0].size; R = Image.new('RGB', (w_ * cl, h_ * math.ceil(n / cl)))
for i, a in enumerate(A): R.paste(a, (i % cl * w_, i // cl * h_)); os.remove(IM[i])
R.save(sys.argv[2])
