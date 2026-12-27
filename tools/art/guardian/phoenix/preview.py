# แผ่นตรวจจาก phoenix.blend (มีภาพผิวและกระดูก) → $O/phoenix/stage2.png (พื้นเข้ม) + stage2_light.png
# python preview.py [all|quick]
import sys, os, math, tempfile; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import bpy, numpy as np
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw
import gkit, rig as R
O = os.environ['O'] + '/phoenix'; os.makedirs(O, exist_ok=True); mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
bpy.ops.wm.open_mainfile(filepath=HD + '/phoenix.blend'); S = bpy.context.scene; ob = bpy.data.objects['rig']; rg = gkit.Rig(ob); POSE = R.tests(rg)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.20, .27, .42, 1); bg.inputs[1].default_value = .8
suns = []
for e in (2.0, .8): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; lo = bpy.data.objects.new('s', l); S.collection.objects.link(lo); suns.append(lo)
S.render.engine = 'CYCLES'; S.cycles.samples = 10; S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.cycles.transparent_max_bounces = 24; S.view_settings.view_transform = 'Standard'; S.render.film_transparent = True
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); S.collection.objects.link(co); S.camera = co; T = tempfile.mkdtemp(); ob.hide_render = True
def setpose(name):
    L, loc = POSE[name]
    for n in rg.N:
        pb = ob.pose.bones[n]; pb.rotation_mode = 'QUATERNION'; l = L.get(n); pb.rotation_quaternion = (1, 0, 0, 0) if l is None else Matrix((rg.B[n].T @ l @ rg.B[n]).tolist()).to_quaternion()
        if n == 'root': pb.location = (rg.B[n].T @ np.asarray(loc, float)).tolist()
    bpy.context.view_layer.update()
def shot(i, az, el, tg, ortho, W, H, pose='rest', low=False, up=None):
    setpose(pose); bpy.data.objects['phoenix_h'].hide_render = low; bpy.data.objects['phoenix_l'].hide_render = not low
    z, e, t = math.radians(az), math.radians(el), Vector(tg); co.location = t + Vector((math.cos(z) * math.cos(e), math.sin(z) * math.cos(e), math.sin(e))) * 14; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler(); cam.type = 'ORTHO'; cam.ortho_scale = ortho
    for k, lo in enumerate(suns): lo.rotation_euler = ((.85, 1.2)[k], 0, z + math.pi / 2 + (-.65, 2.6)[k])
    if el < -60: suns[0].rotation_euler = (math.pi - .5, .3, 0)
    S.render.resolution_x, S.render.resolution_y = W, H; S.render.filepath = f'{T}/{i}.png'; bpy.ops.render.render(write_still=True); return Image.open(S.render.filepath).convert('RGBA')
def bbox(pose):
    setpose(pose); o = bpy.data.objects['phoenix_h']; bpy.data.objects['phoenix_h'].hide_viewport = False; d = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(d).to_mesh(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); return v.reshape(-1, 3)
for p in ('rest', 'open', 'fold', 'crouch'):
    v = bbox(p); sh = R.WB[0]; print(p, 'bbox', v.min(0).round(2), v.max(0).round(2), *(['span shoulder-tip', round(float(np.linalg.norm(v[v[:, 0] > .5] - sh, axis=1).max()), 2)] if p == 'open' else []))
def sheet(rows, name):
    for col, suf in (((8, 14, 34), ''), ((214, 224, 236), '_light')):
        out = []
        for r in rows:
            ims = []
            for t, im in r: b = Image.new('RGBA', im.size, (*col, 255)); b.alpha_composite(im); b = b.convert('RGB'); ImageDraw.Draw(b).text((8, 6), t, fill=(255, 200, 40) if not suf else (20, 30, 60)); ims.append(b)
            R_ = Image.new('RGB', (sum(i.width for i in ims), max(i.height for i in ims)), col); x = 0
            for i in ims: R_.paste(i, (x, 0)); x += i.width
            out.append(R_.resize((1600, round(R_.height * 1600 / R_.width)), 3))
        A_ = Image.new('RGB', (1600, sum(i.height for i in out)), col); y = 0
        for i in out: A_.paste(i, (0, y)); y += i.height
        A_.save(f'{O}/{name}{suf}.png')
ctr = (0, -.84, 1.52)
if mode == 'quick':
    sheet([[('side', shot(0, 180, 0, ctr, 3.34, 700, 750)), ('front', shot(1, 90, 2, (0, 0, 1.55), 3.4, 640, 750))],
           [('head', shot(2, 172, 4, (0, .22, 1.92), .92, 700, 600)), ('3/4', shot(3, 48, 8, (0, -.62, 1.52), 3.75, 640, 600))]], 'quick')
else:
    r1 = [('front', shot(0, 90, 2, (0, 0, 1.55), 3.4, 640, 800)), ('side', shot(1, 180, 0, ctr, 3.34, 760, 800)), ('back', shot(2, 270, 4, (0, -.3, 1.55), 3.4, 640, 800)), ('3/4', shot(3, 48, 8, (0, -.62, 1.52), 3.75, 800, 800))]
    r2 = [('head', shot(4, 172, 4, (0, .24, 1.92), .92, 700, 640)), ('head 3/4', shot(5, 125, 10, (0, .28, 1.88), .80, 620, 640)), ('claw', shot(6, 150, 14, (.08, .07, .17), .72, 620, 640)), ('crouch', shot(7, 180, 0, (0, -.2, .9), 2.3, 760, 640, 'crouch'))]
    r3 = [('wings open, front', shot(8, 90, 0, (0, 0, 1.55), 6.4, 1100, 640, 'open')), ('open, top', shot(9, 90, 89.5, (0, -.5, 1.5), 6.4, 1100, 640, 'open')), ('open, under', shot(10, 90, -89.5, (0, -.5, 1.5), 6.4, 1100, 640, 'open'))]
    far = shot(14, 140, 6, (0, -.55, 1.45), 4.6, 220, 165); box = Image.new('RGBA', (460, 700), (0, 0, 0, 0)); box.paste(far, (120, 60)); box.paste(far.resize((440, 330), 0), (10, 300))
    r4 = [('folded side', shot(11, 180, 0, ctr, 3.34, 760, 700, 'fold')), ('folded 3/4', shot(12, 48, 10, (0, -.6, 1.2), 3.2, 760, 700, 'fold')), ('LOW 3/4', shot(13, 48, 8, (0, -.62, 1.52), 3.75, 700, 700, low=True)), ('far W=220 (x2)', box)]
    sheet([r1, r2, r3, r4], 'stage2')
