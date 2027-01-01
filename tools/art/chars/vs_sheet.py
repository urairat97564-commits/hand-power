"""Side-by-side check picture: a box of the design sheet (kept outside the repo) next to the first panels of a render sheet.
python vs_sheet.py SHEET.png x0,y0,x1,y1 RENDER.png N_PANELS OUT.png [face_box RENDER_FACE_PANEL]
The sheet box is scaled to the render's height; the renders' first N panels (equal widths) follow it."""
import sys
from PIL import Image, ImageDraw

sheet, box, render, n, out = sys.argv[1], tuple(int(v) for v in sys.argv[2].split(',')), sys.argv[3], int(sys.argv[4]), sys.argv[5]
S = Image.open(sheet).convert('RGB').crop(box)
R = Image.open(render).convert('RGB')
cols = int(sys.argv[7]) if sys.argv[7:] else None
H = R.height
pw = R.width // (cols or n)
S = S.resize((int(S.width * H / S.height), H), Image.LANCZOS)
parts = [S] + [R.crop((i * pw, 0, (i + 1) * pw, H)) for i in range(n)]
if sys.argv[6:]:                                  # a face box of the sheet and the render's face panel index
    fb = tuple(int(v) for v in sys.argv[6].split(','))
    F = Image.open(sheet).convert('RGB').crop(fb)
    F = F.resize((int(F.width * H / F.height), H), Image.LANCZOS)
    parts.append(F)
    fi = int(sys.argv[8]) if sys.argv[8:] else n
    parts.append(R.crop((fi * pw, 0, (fi + 1) * pw, H)))
W = sum(p.width for p in parts) + 8 * (len(parts) - 1)
O = Image.new('RGB', (W, H), (30, 34, 48))
x = 0
for p in parts:
    O.paste(p, (x, 0)); x += p.width + 8
d = ImageDraw.Draw(O)
d.text((8, 8), 'sheet', fill=(255, 255, 255))
d.text((S.width + 16, 8), 'model', fill=(255, 255, 255))
O.save(out)
print(out, O.size)
