# ประกอบธาตุน้ำ → water.blend   ·   python build.py [clay ออก.blend]
import sys, os, time
import numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import models as M
from common import *
import anim
t = time.time(); S = Set('water', [f() for n, f in M.ALL.items() if n in os.environ.get('ONLY', ','.join(M.ALL)).split(',')])
for md in S.models:
    for l in (0, 1):
        n = sum(len(p.F) if l == 0 else (0 if p.lo is None else len(p.lo[1])) for pc in md.pieces for p in pc.parts); print(md.name, 'hl'[l], n, end='  ')
    print()
if 'clay' in sys.argv: S.save(sys.argv[-1], clay=True)
else:
    S.bake()
    # คุมงบครึ่งขนาด (1024 + ตัวเบา <= 0.5 MB)
    import io; from PIL import Image; from scipy import ndimage as nd
    from akit import raster
    UV = np.concatenate([p.uvc for _, _, p in S.parts()]); used_ = nd.binary_dilation(raster(UV, S.T)[0] >= 0, iterations=3)
    def pull(a, w):
        if a.shape[0] <= 1: return a / np.maximum(w, 1e-6)
        sm = lambda q: q.reshape(q.shape[0] // 2, 2, q.shape[1] // 2, 2, -1).sum((1, 3))
        aa, ww = sm(a), sm(w); c = pull(aa / np.maximum(ww, 1), np.minimum(ww, 1)); up = c.repeat(2, 0).repeat(2, 1); up = nd.uniform_filter(up, (3, 3, 1)); return np.where(w > 0, a / np.maximum(w, 1e-6), up)
    def fill(a):
        x = a.astype(np.float32).reshape(S.T, S.T, -1); x = pull(x * used_[..., None], used_[..., None].astype(np.float32)); return np.clip(x + .5, 0, 255).astype(np.uint8).reshape(a.shape)
    def half():
        n = 0
        for a in S.tex.values():
            f = io.BytesIO(); Image.fromarray(a[::-1]).resize((1024, 1024), Image.LANCZOS).save(f, 'WEBP', quality=80); n += len(f.getvalue())
        return n
    gold_ = S.tex['metal'] > 128; keep = nd.binary_dilation(gold_ & (S.tex['color'][..., 0].astype(int) > S.tex['color'][..., 2].astype(int) + 40) | (S.tex['glow'] > 40), iterations=2)      # ทอง/เรือง คงคม
    q_ = lambda x, sg, q: np.clip((nd.gaussian_filter(x.astype(np.float32), sg) + q / 2) // q * q, 0, 255).astype(np.uint8)
    mb_ = nd.binary_opening(S.tex['metal'] > 110, iterations=2); S.tex['metal'] = fill(q_(mb_ * 255., 2.5, 16)); S.tex['rough'] = fill(q_(96. - 24. * mb_, 10., 2))      # ด้าน/โลหะ เรียบตามวัสดุ
    S.tex['glow'] = np.where(S.tex['glow'] < 20, 0, S.tex['glow']).astype(np.uint8)
    for k in list(S.tex): S.tex[k] = fill(S.tex[k])
    n = half(); print('half images', n)
    steps = [('normal', .6, 8), ('color', .7, 8), ('glow', .3, 16), ('color', 1.2, 8), ('normal', 1., 10), ('color', 1.8, 9), ('normal', 1.4, 11), ('color', 2.4, 10), ('glow', .5, 24), ('normal', 1.8, 12), ('color', 3.2, 11), ('normal', 2.4, 16), ('color', 4., 12), ('color', 5., 14), ('glow', 1., 32), ('color', 6., 16)]
    orig = {k: a.astype(np.float32) for k, a in S.tex.items()}; used = []
    LIM = int(os.environ.get('LIM', 342000))
    for k, sg, q in steps:
        if n <= LIM: break
        ax = (sg, sg, 0)[:orig[k].ndim]; a_ = q_(orig[k], ax, q)
        if k == 'color': a_[keep] = orig[k][keep].astype(np.uint8)
        S.tex[k] = fill(a_); used.append((k, sg)); n = half()
    print('half images', n, 'reduced', used)
    S.save(HD + '/water.blend')
    anim.rig_all(HD + '/water.blend', S.models)
print('done', round(time.time() - t))
