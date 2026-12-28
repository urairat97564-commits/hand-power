# แผ่นตรวจ: python shots.py ไฟล์.blend ออก.png sheet|low|close [ชื่อ,ชื่อ]
import sys, os, math
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import models as M
from fxkit import *
from PIL import Image, ImageDraw
src, out, mode = sys.argv[1:4]; only = sys.argv[4].split(',') if len(sys.argv) > 4 else list(M.VIEWS)
if mode == 'sheet': sheet(src, M.VIEWS, out, W=int(os.environ.get('W', 360)), only=only)
else:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src)); co = stage(12); W = int(os.environ.get('W', 520)); H = W * 3 // 4
    if mode == 'low':
        R = Image.new('RGB', (W * 2 * 2, H * math.ceil(len(only) / 2)), (24, 24, 30)); D = ImageDraw.Draw(R)
        for i, n in enumerate(only):
            v = M.VIEWS[n]
            for j, l in enumerate('hl'): x, y = i % 2 * W * 2 + j * W, i // 2 * H; R.paste(shoot(co, objs(n, l), v[0], v[1], W, H), (x, y)); D.text((x + 6, y + 4), n + '_' + l, fill=(230, 230, 230))
    else:      # close: แต่ละโมเดล 1-2 มุมใกล้
        C = dict(suncore=(62, 22), sunwheel=(55, 62), ember=(15, 30), guillotine=(90, 2), dragoncannon=(30, 8), emperorfist=(78, 16), demonclaw=(75, 38))
        R = Image.new('RGB', (W * 4, H * math.ceil(len(only) / 4)), (24, 24, 30)); D = ImageDraw.Draw(R)
        for i, n in enumerate(only):
            x, y = i % 4 * W, i // 4 * H; R.paste(shoot(co, objs(n), *C[n], W, H, zoom=1.1), (x, y)); D.text((x + 6, y + 4), n, fill=(230, 230, 230))
    R.save(out)
