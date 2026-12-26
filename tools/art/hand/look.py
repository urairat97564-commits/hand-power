# ภาพตัวอย่าง (Cycles)
import bpy, math
from mathutils import Vector, Matrix
def setup(w, h, smp=16, bg=(.42, .5, .4)):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = smp; s.cycles.use_denoising = True; s.cycles.max_bounces = 2; s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.view_settings.view_transform = 'Standard'
    s.world = s.world or bpy.data.worlds.new('w'); s.world.use_nodes = True; b = s.world.node_tree.nodes.get('Background') or s.world.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = (*bg, 1); b.inputs[1].default_value = .55
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 2.6; l.angle = .15; o = bpy.data.objects.new('sun', l); s.collection.objects.link(o); s['sun'] = o.name
    c = bpy.data.cameras.new('cam'); c.type = 'ORTHO'; o = bpy.data.objects.new('cam', c); s.collection.objects.link(o); s.camera = o
def clay(o, col=(.8, .52, .38), attr=None):
    m = bpy.data.materials.new('clay'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = .5
    if attr: a = m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = attr; m.node_tree.links.new(a.outputs[0], b.inputs['Base Color'])
    o.data.materials.clear(); o.data.materials.append(m)
def shot(path, d, up=(0, 1, 0), at=(0, 6, 0), size=20, light=None):
    s = bpy.context.scene; d = Vector(d).normalized(); at = Vector(at); z = d; x = Vector(up).cross(z).normalized(); y = z.cross(x); s.camera.matrix_world = Matrix(((x.x, y.x, z.x, at.x + d.x * 60), (x.y, y.y, z.y, at.y + d.y * 60), (x.z, y.z, z.z, at.z + d.z * 60), (0, 0, 0, 1))); s.camera.data.ortho_scale = size
    L = (x * -.55 + y * .65 + z * .75).normalized(); bpy.data.objects[s['sun']].rotation_mode = 'QUATERNION'; bpy.data.objects[s['sun']].rotation_quaternion = L.to_track_quat('Z', 'Y'); s.render.filepath = path; bpy.ops.render.render(write_still=True)
