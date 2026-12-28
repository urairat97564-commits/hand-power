# ประกอบธาตุไฟ → fire.blend   ·   python build.py [clay ออก.blend]
import sys, os, time
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import models as M
from fxkit import Set
t = time.time(); S = Set('fire', [f() for f in M.ALL.values()])
for md in S.models:
    for l in (0, 1):
        n = sum(len(p.F) if l == 0 else (0 if p.lo is None else len(p.lo[1])) for pc in md.pieces for p in pc.parts); print(md.name, 'hl'[l], n, end='  ')
    print()
if 'clay' in sys.argv: S.save(sys.argv[-1], clay=True)
else:
    S.bake()
    # คุมงบครึ่งขนาด (1024 + ตัวเบา <= 0.5 MB): เกลี่ยภาพสีเพิ่มทีละน้อยจนพอดี
    import io, numpy as np; from PIL import Image; from scipy import ndimage as nd
    def half():
        n = 0
        for a in S.tex.values():
            f = io.BytesIO(); Image.fromarray(a[::-1]).resize((1024, 1024), Image.LANCZOS).save(f, 'WEBP', quality=80); n += len(f.getvalue())
        return n
    # ลดภาพที่ตาไม่จับก่อน (ด้าน โลหะ เรือง แนว) ภาพสีแตะน้อยสุดเพื่อให้เส้นลายคม
    n = half()
    steps = [('rough', 2., 32), ('metal', .8, 48), ('glow', .5, 12), ('normal', .5, 7), ('rough', 4., 40), ('metal', 1.4, 64), ('color', .3, 8), ('normal', .9, 8), ('color', .5, 9), ('glow', 1., 16), ('color', .7, 10), ('rough', 6., 48), ('metal', 2.2, 80), ('glow', 1.3, 20)]
    orig = {k: a.astype(np.float32) for k, a in S.tex.items()}; used = []
    for k, sg, q in steps:
        if n <= 380000: break
        ax = (sg, sg, 0)[:orig[k].ndim]; S.tex[k] = np.clip((nd.gaussian_filter(orig[k], ax) + q / 2) // q * q, 0, 255).astype(np.uint8); used.append(k); n = half()
    print('half images', n, 'reduced', used)
    S.save(HD + '/fire.blend')
print('done', round(time.time() - t))
