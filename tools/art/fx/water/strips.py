# แถบ 8 เฟรมต่อท่า (ข้าง + 3/4): python strips.py water.blend ออก.png [ท่า,ท่า]
import sys, os, math
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from common import *
from PIL import Image, ImageDraw
src, out = sys.argv[1:3]; acts = sys.argv[3].split(',') if len(sys.argv) > 3 else ['shark.swim', 'shark.bite', 'tentacle.rise', 'tentacle.whip']
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src)); cam = stage(int(os.environ.get('SM', 5))); S = bpy.context.scene
W = int(os.environ.get('W', 260)); rows = []
for name in acts:
    model = name.split('.')[0]; arm = bpy.data.objects[model + '_rig']; ac = bpy.data.actions[name]; arm.animation_data.action = ac
    if ac.slots: arm.animation_data.action_slot = ac.slots[0]
    obs = objs(model, os.environ.get('LOD', 'h')); n = int(ac.frame_range[1]); loop = name.endswith('swim')
    fr = [1 + round(i * (n - 1) / (8 if loop else 7)) for i in range(8)]
    for o in S.objects:
        if o.type == 'MESH': o.hide_render = o not in obs; o.hide_viewport = False
    pts = []
    for f in fr:
        S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for o in obs:
            e = o.evaluated_get(dg); me = e.to_mesh(); v = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', v); pts.append(v.reshape(-1, 3)[::3]); e.to_mesh_clear()
    P = np.concatenate(pts); Hh = W if model == 'tentacle' else W * 3 // 4
    for az, el in (((0, 2), (50, 14)) if model == 'tentacle' else ((0, 3), (45, 22))):
        a, e = math.radians(az), math.radians(el); d = A(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)); q = Vector(-d).to_track_quat('-Z', 'Y'); R_ = np.array(q.to_matrix()); L = P @ R_; cen = R_ @ ((L.min(0) + L.max(0)) / 2)
        tx = 18 / 85 * (1 if W >= Hh else W / Hh); ty = 18 / 85 * (1 if Hh >= W else Hh / W); Lc = (P - cen) @ R_; dist = max((np.abs(Lc[:, 0]) / tx + Lc[:, 2]).max(), (np.abs(Lc[:, 1]) / ty + Lc[:, 2]).max()) * 1.03
        cam.location = Vector(cen + d * dist); cam.rotation_euler = q.to_euler(); S.render.resolution_x, S.render.resolution_y = W, Hh
        row = Image.new('RGB', (W * 8, Hh), (24, 24, 30)); D = ImageDraw.Draw(row)
        for i, f in enumerate(fr):
            S.frame_set(f); p = tempfile.mktemp(suffix='.png'); S.render.filepath = p; bpy.ops.render.render(write_still=True); im = Image.open(p).convert('RGBA'); bg = Image.new('RGBA', im.size, (24, 24, 30, 255)); bg.alpha_composite(im); os.remove(p); row.paste(bg.convert('RGB'), (i * W, 0)); D.text((i * W + 4, 3), f'{name if i == 0 else ""} f{f}', fill=(200, 200, 200))
        if model == 'tentacle':      # เส้นพื้น z=0
            up = R_[:, 1]; fwd = d; gp = A(0, 0, 0) - cen; zc = gp @ (-R_[:, 2]) + dist; py = Hh / 2 - (gp @ up) / (zc * ty) * Hh / 2; D.line([(0, py), (W * 8, py)], fill=(90, 70, 60))
        rows.append(row)
R_ = Image.new('RGB', (W * 8, sum(r.height for r in rows)), (24, 24, 30)); y = 0
for r in rows: R_.paste(r, (0, y)); y += r.height
R_.save(out)
