# ภาพตรวจจาก phoenix.blend → $O/phoenix/final_look.png, final_low.png, final_<ท่า>.png · python preview.py [look|low|fly ...]
import sys, os, math, tempfile
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw
HD = os.path.dirname(os.path.abspath(__file__)); O = os.environ['O'] + '/phoenix'; os.makedirs(O, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=HD + '/phoenix.blend'); S = bpy.context.scene; rg = bpy.data.objects['rig']; BG = (8, 14, 34)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.20, .27, .42, 1); b.inputs[1].default_value = .8
suns = []
for e in (2.0, .8): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; lo = bpy.data.objects.new('s', l); S.collection.objects.link(lo); suns.append(lo)
S.render.engine = 'CYCLES'; S.cycles.samples = 8; S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.cycles.transparent_max_bounces = 24; S.view_settings.view_transform = 'Standard'; S.render.film_transparent = True; S.render.use_persistent_data = True
S.render.threads_mode = 'FIXED'; S.render.threads = 2
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co; T = tempfile.mkdtemp(); rg.animation_data_create()
def shot(label, act, f, az, el, scale, tg, W, H, low=False):
    bpy.data.objects['phoenix_h'].hide_render = low; bpy.data.objects['phoenix_l'].hide_render = not low; bpy.data.objects['phoenix_l'].hide_viewport = False
    ac = bpy.data.actions[act]; rg.animation_data.action = ac; rg.animation_data.action_slot = ac.slots[0]; S.frame_set(f)
    z, e, t = math.radians(az), math.radians(el), Vector(tg); co.location = t + Vector((math.cos(z) * math.cos(e), math.sin(z) * math.cos(e), math.sin(e))) * 14; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler(); c.ortho_scale = scale
    for k, lo in enumerate(suns): lo.rotation_euler = ((.85, 1.2)[k], 0, z + math.pi / 2 + (-.65, 2.6)[k])
    S.render.resolution_x, S.render.resolution_y = W, H; S.render.filepath = T + '/a.png'; bpy.ops.render.render(write_still=True)
    bg = Image.new('RGBA', (W, H), (*BG, 255)); bg.alpha_composite(Image.open(S.render.filepath).convert('RGBA')); bg = bg.convert('RGB'); ImageDraw.Draw(bg).text((4, 3), label, fill=(255, 200, 40)); return bg
def head(label, act, f, az, el, sc, W, H, dz=0.):      # กล้องตามหัว
    ac = bpy.data.actions[act]; rg.animation_data.action = ac; rg.animation_data.action_slot = ac.slots[0]; S.frame_set(f); p = rg.matrix_world @ rg.pose.bones['head'].head
    return shot(label, act, f, az, el, sc, (p.x, p.y + .07, p.z + dz), W, H)
def sheet(rows, name):
    W = max(sum(i.width for i in r) for r in rows); R = Image.new('RGB', (W, sum(r[0].height for r in rows)), BG); y = 0
    for r in rows:
        x = 0
        for i in r: R.paste(i, (x, y)); x += i.width
        y += r[0].height
    R.save(f'{O}/{name}.png'); print(name, R.size)
args = sys.argv[1:] or ['look', 'low', 'fly', 'dive', 'spread', 'cast', 'land', 'idle']
for a in args:
    if a == 'look':
        ctr = (0, -.75, 1.3)
        r1 = [shot('idle front', 'idle', 1, 90, 2, 3.6, (0, 0, 1.2), 300, 420), shot('idle side', 'idle', 1, 180, 2, 3.4, ctr, 440, 420), shot('idle 3/4', 'idle', 1, 48, 10, 3.9, (0, -.7, 1.2), 440, 420), shot('head', 'idle', 1, 165, 5, 1.1, (0, .36, 1.8), 220, 420)]
        r2 = [shot('spread front', 'spread', 55, 90, 3, 5.6, (0, 0, 1.45), 700, 520), shot('spread 3/4', 'spread', 55, 48, 8, 5.2, (0, -.5, 1.4), 700, 520)]
        r3 = [shot('spread gather', 'spread', 21, 75, 6, 4.2, (0, -.3, 1.45), 420, 460), shot('cast throw', 'cast', 23, 130, 8, 5.0, (0, -.5, 1.3), 520, 460), shot('neck', 'spread', 55, 120, 6, 1.3, (0, .25, 1.6), 460, 460)]
        r4 = [head('head front', 'cast', 24, 90, 0, .75, 420, 420), head('head 3/4, beak open', 'cast', 24, 122, -8, .55, 420, 420, -.02), shot('under wing', 'cast', 24, 75, -22, 2.2, (.6, .1, 1.5), 560, 420)]
        sheet([r1, r2, r3, r4], 'final_look')
    elif a == 'low':
        sheet([[shot('LOW idle', 'idle', 1, 130, 12, 3.6, (0, -.7, 1.2), 460, 420, True), shot('LOW spread', 'spread', 55, 70, 6, 5.6, (0, -.2, 1.45), 700, 420, True), shot('far W=220', 'spread', 55, 90, 6, 9.0, (0, -.3, 1.4), 220, 420, True)]], 'final_low')
    else:
        ac = bpy.data.actions[a]; last = int(ac.frame_end); n = 8; fr = [round(1 + (last - 1) * i / (n - (0 if ac.use_cyclic else 1))) for i in range(n)]
        sheet([[shot(f'{a} {f}', a, f, az, el, sc, tg, 175, 170) for f in fr] for az, el, sc, tg in ((48, 8, 5.6, (0, -.5, 1.4)), (180, 2, 5.0, (0, -.7, 1.4)))], 'final_' + a)
