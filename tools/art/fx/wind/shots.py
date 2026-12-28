# แผ่นตรวจ: python shots.py ไฟล์.blend ออก.png sheet|low|close|view [ชื่อ,ชื่อ]
import sys, os, math
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import models as M
from common import *
from PIL import Image, ImageDraw
import fxkit
_shoot = fxkit.shoot
def shoot(*a, **k):      # ภาพโมเดลใช้ท่าพัก (กระดูกไม่เล่นท่า)
    for r in bpy.data.armatures: r.pose_position = 'REST'
    return _shoot(*a, **k)
fxkit.shoot = shoot
src, out, mode = sys.argv[1:4]; only = sys.argv[4].split(',') if len(sys.argv) > 4 else list(M.VIEWS)
if mode == 'sheet': sheet(src, M.VIEWS, out, W=int(os.environ.get('W', 360)), only=only, samples=int(os.environ.get('SP_', 10)))
else:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src)); co = stage(12); W = int(os.environ.get('W', 520)); H = W * 3 // 4
    if mode == 'low':
        R = Image.new('RGB', (W * 4, H * math.ceil(len(only) / 2)), (24, 24, 30)); D = ImageDraw.Draw(R)
        for i, n in enumerate(only):
            v = M.VIEWS[n]
            for j, l in enumerate('hl'): x, y = i % 2 * W * 2 + j * W, i // 2 * H; R.paste(shoot(co, objs(n, l), v[0], v[1], W, H), (x, y)); D.text((x + 6, y + 4), n + '_' + l, fill=(230, 230, 230))
    else:
        cols = min(int(os.environ.get('COLS', 4)), len(only)); R = Image.new('RGB', (W * cols, H * math.ceil(len(only) / cols)), (24, 24, 30)); D = ImageDraw.Draw(R)
        for i, n in enumerate(only):
            x, y = i % cols * W, i // cols * H; R.paste(shoot(co, objs(n), *M.CLOSE[n], W, H, zoom=1.0), (x, y)); D.text((x + 6, y + 4), n, fill=(230, 230, 230))
    R.save(out)
