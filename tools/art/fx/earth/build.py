# ประกอบธาตุดิน → earth.blend   ·   python build.py [clay ออก.blend]
import sys, os, time
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import models as M
from fxkit import Set
t = time.time(); S = Set('earth', [f() for f in M.ALL.values()])
for md in S.models:
    for l in (0, 1):
        n = sum(len(p.F) if l == 0 else (0 if p.lo is None else len(p.lo[1])) for pc in md.pieces for p in pc.parts); print(md.name, 'hl'[l], n, end='  ')
    print()
if 'clay' in sys.argv: S.save(sys.argv[-1], clay=True)
else:
    S.bake()
    if os.environ.get('DUMP'): import numpy as np_; np_.savez(os.environ['DUMP'], uv=np_.concatenate([p.uvc for _, _, p in S.parts()]), **S.tex)
    # คุมงบครึ่งขนาด (1024 + ตัวเบา <= 0.5 MB): เกลี่ยภาพสีเพิ่มทีละน้อยจนพอดี
    import io, numpy as np; from PIL import Image; from scipy import ndimage as nd
    def half():
        n = 0
        for a in S.tex.values():
            f = io.BytesIO(); Image.fromarray(a[::-1]).resize((1024, 1024), Image.LANCZOS).save(f, 'WEBP', quality=80); n += len(f.getvalue())
        return n
    # ช่องว่างระหว่างเกาะ UV: ไล่สีเรียบ (บีบอัดเล็กลง ตาไม่เห็น)
    from akit import raster
    UV = np.concatenate([p.uvc for _, _, p in S.parts()]); used_ = nd.binary_dilation(raster(UV, S.T)[0] >= 0, iterations=3)
    def pull(a, w):
        if a.shape[0] <= 1: return a / np.maximum(w, 1e-6)
        sm = lambda q: q.reshape(q.shape[0] // 2, 2, q.shape[1] // 2, 2, -1).sum((1, 3))
        aa, ww = sm(a), sm(w); c = pull(aa / np.maximum(ww, 1), np.minimum(ww, 1)); up = c.repeat(2, 0).repeat(2, 1)
        up = nd.uniform_filter(up, (3, 3, 1)); return np.where(w > 0, a / np.maximum(w, 1e-6), up)
    def fill(a):
        x = a.astype(np.float32).reshape(S.T, S.T, -1); x = pull(x * used_[..., None], used_[..., None].astype(np.float32)); return np.clip(x + .5, 0, 255).astype(np.uint8).reshape(a.shape)
    for k in list(S.tex): S.tex[k] = fill(S.tex[k])
    n = half()
    # ลดด้าน/โลหะ/เรือง/แนวก่อน ภาพสีแตะน้อยมากเพื่อให้เส้นคม
    steps = [('normal', .6, 9), ('color', .4, 6), ('normal', 1., 10), ('color', .8, 7), ('color', 1.2, 8), ('normal', 1.4, 11), ('color', 1.8, 9), ('color', 2.4, 10), ('glow', .5, 8), ('color', 3.2, 11), ('glow', .8, 12), ('color', 4., 12)]
    orig = {k: a.astype(np.float32) for k, a in S.tex.items()}; used = []
    # ลายเรือง/ทองคงคมไว้เสมอ: เกลี่ยเฉพาะผิวหินรอบๆ
    keep = nd.binary_dilation((S.tex['glow'] > 24) | (S.tex['metal'] > 128), iterations=3)
    # ด้าน/โลหะ เป็นค่าคงที่ตามวัสดุ (ไฟล์เล็กมาก ภาพเหมือนเดิม)
    g_ = nd.binary_dilation((S.tex['metal'] > 110) & used_, iterations=2).astype(np.float32)
    q_ = lambda x, sg, q: np.clip((nd.gaussian_filter(x, sg) + q / 2) // q * q, 0, 255).astype(np.uint8)
    S.tex['metal'] = q_(g_ * 255, 1.8, 2); S.tex['rough'] = q_(228 - 148 * g_, 6., 2)
    S.tex['glow'] = np.where(S.tex['glow'] < 16, 0, S.tex['glow']).astype(np.uint8); n = half()
    for k, sg, q in steps:
        if n <= 306000: break
        ax = (sg, sg, 0)[:orig[k].ndim]; a_ = np.clip((nd.gaussian_filter(orig[k], ax) + q / 2) // q * q, 0, 255).astype(np.uint8)
        if k == 'color': a_[keep] = orig[k][keep].astype(np.uint8)
        S.tex[k] = fill(a_); used.append(k); n = half()
    print('half images', n, 'reduced', used)
    S.save(HD + '/earth.blend')
print('done', round(time.time() - t))
