# แผ่นตรวจ: python shots.py ไฟล์.blend ออก.png sheet|low|close [ชื่อ,ชื่อ]   (หอยมุกภาพที่สอง = เปิดฝา)
import sys, os, math
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import models as M
from common import *
from PIL import Image, ImageDraw
src, out, mode = sys.argv[1:4]; only = sys.argv[4].split(',') if len(sys.argv) > 4 else list(M.VIEWS)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src)); co = stage(int(os.environ.get('SM', 10)))
W = int(os.environ.get('W', dict(sheet=360, low=400, close=530)[mode])); H = W * 3 // 4
def shot(n, az, el, lod='h', zoom=1., open_=0):
    obs = objs(n, lod); R_ = Matrix.Rotation(math.radians(open_), 4, 'X'); tops = [o for o in obs if o.name.startswith('pearl.top')] if open_ else []
    for o in tops: o.data.transform(R_)
    im = shoot(co, obs, az, el, W, H, zoom)
    for o in tops: o.data.transform(R_.inverted())
    return im
if mode == 'sheet':
    cw = W * 2 + 80; cols = 2 if len(only) > 1 else 1; R_ = Image.new('RGB', (cw * cols, H * math.ceil(len(only) / cols)), (24, 24, 30)); D = ImageDraw.Draw(R_)
    for i, n in enumerate(only):
        v = M.VIEWS[n]; x, y = i % cols * cw, i // cols * H; a = shot(n, v[0], v[1]); b = shot(n, v[2], v[3]) if n != 'pearl' else shot(n, 40, 22, open_=55)
        R_.paste(a, (x, y)); R_.paste(b, (x + W, y)); R_.paste((b if n == 'pearl' else a).resize((80, 60), Image.LANCZOS), (x + 2 * W, y + H // 2 - 30)); D.text((x + 6, y + 4), n, fill=(230, 230, 230))
elif mode == 'low':
    R_ = Image.new('RGB', (W * 4, H * math.ceil(len(only) / 2)), (24, 24, 30)); D = ImageDraw.Draw(R_)
    for i, n in enumerate(only):
        v = M.VIEWS[n]
        for j, l in enumerate('hl'): x, y = i % 2 * W * 2 + j * W, i // 2 * H; R_.paste(shot(n, v[0], v[1], l), (x, y)); D.text((x + 6, y + 4), n + '_' + l, fill=(230, 230, 230))
else:
    R_ = Image.new('RGB', (W * 3, H * math.ceil(len(only) / 3)), (24, 24, 30)); D = ImageDraw.Draw(R_)
    for i, n in enumerate(only):
        x, y = i % 3 * W, i // 3 * H; R_.paste(shot(n, *M.CLOSE[n], zoom=float(os.environ.get('Z', 1.15)), open_=50 if n == 'pearl' else 0), (x, y)); D.text((x + 6, y + 4), n, fill=(230, 230, 230))
R_.save(out)
