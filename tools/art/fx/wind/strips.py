# แถบภาพท่า seraph.beat 8 เฟรม (หน้าตรง + 3/4): python strips.py ไฟล์.blend ออก.png [h|l]
import sys, os, math
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import numpy as np
from common import *
from PIL import Image, ImageDraw
src, out = sys.argv[1:3]; lod = sys.argv[3] if len(sys.argv) > 3 else 'h'
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src)); co = stage(8); S = bpy.context.scene; ob = bpy.data.objects['seraph_' + lod]; W, H = 300, 300
frames = [1, 5, 9, 13, 17, 22, 27, 32]; R = Image.new('RGB', (W * 8, H * 2), (24, 24, 30)); D = ImageDraw.Draw(R)
for o in S.objects:
    if o.type == 'MESH': o.hide_render = o is not ob; o.hide_viewport = False
for j, (az, el) in enumerate(((90, 0), (48, 16))):
    a, e = math.radians(az), math.radians(el); d = A(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)); cen = A(1.40, 0, .22); co.location = Vector(cen + d * 12.0); co.rotation_euler = Vector(-d).to_track_quat('-Z', 'Y').to_euler(); S.render.resolution_x, S.render.resolution_y = W, H
    for i, fr in enumerate(frames):
        S.frame_set(fr); f = tempfile.mktemp(suffix='.png'); S.render.filepath = f; bpy.ops.render.render(write_still=True); im = Image.open(f).convert('RGBA'); bg = Image.new('RGBA', im.size, (24, 24, 30, 255)); bg.alpha_composite(im); os.remove(f); R.paste(bg.convert('RGB'), (i * W, j * H)); D.text((i * W + 4, j * H + 4), str(fr), fill=(230, 230, 230))
R.save(out)
