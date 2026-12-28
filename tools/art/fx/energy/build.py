# ประกอบธาตุพลังงาน → energy.blend   ·   python build.py [clay ออก.blend]
import sys, os, time
import numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import models as M
import share
t = time.time(); S = share.SharedSet('energy', [f() for f in M.ALL.values()])
for md in S.models:
    for l in (0, 1):
        n = sum(len(p.F) if l == 0 else (0 if p.lo is None else len(p.lo[1])) for pc in md.pieces for p in pc.parts); print(md.name, 'hl'[l], n, end='  ')
    print()
if 'clay' in sys.argv: S.save(sys.argv[-1], clay=True)
else:
    S.bake()
    # คุมงบครึ่งขนาด (1024 + ตัวเบา): เกลี่ยเฉพาะผิวรอบลายทอง/เรือง ลายคมคงเดิม
    import io; from PIL import Image; from scipy import ndimage as nd; from akit import raster
    if os.environ.get('DUMP'): np.savez(os.environ['DUMP'], uv=np.concatenate([p.uvc for _, _, p in S.parts()]), **S.tex)
    def size(sz):
        n = 0
        for a in S.tex.values():
            f = io.BytesIO(); Image.fromarray(a[::-1]).resize((sz, sz), Image.LANCZOS).save(f, 'WEBP', quality=80); n += len(f.getvalue())
        return n
    UV = np.concatenate([p.uvc for _, _, p in S.parts()]); used_ = nd.binary_dilation(raster(UV, S.T)[0] >= 0, iterations=3)
    def pull(a, w):
        if a.shape[0] <= 1: return a / np.maximum(w, 1e-6)
        sm = lambda q: q.reshape(q.shape[0] // 2, 2, q.shape[1] // 2, 2, -1).sum((1, 3))
        aa, ww = sm(a), sm(w); c = pull(aa / np.maximum(ww, 1), np.minimum(ww, 1)); up = c.repeat(2, 0).repeat(2, 1)
        up = nd.uniform_filter(up, (3, 3, 1)); return np.where(w > 0, a / np.maximum(w, 1e-6), up)
    def fill(a):
        x = a.astype(np.float32).reshape(S.T, S.T, -1); x = pull(x * used_[..., None], used_[..., None].astype(np.float32)); return np.clip(x + .5, 0, 255).astype(np.uint8).reshape(a.shape)
    # โลหะ/ด้าน เป็นค่าคงที่ตามวัสดุ (ทอง/อื่น) → ไฟล์เล็ก ภาพเหมือนเดิม · เรืองจางมากปัดเป็นศูนย์
    g_ = nd.binary_opening(S.tex['metal'] > 140, iterations=1)
    c_ = S.tex['color'].astype(np.float32); t_ = np.clip((250 - c_[..., 0]) / 140, 0, 1) * (g_ & (c_[..., 0] > c_[..., 2] + 40))
    c_[..., 1] -= 34 * t_; c_[..., 2] -= 14 * t_; S.tex['color'] = np.clip(c_ + .5, 0, 255).astype(np.uint8)
    g_ = nd.gaussian_filter(g_.astype(np.float32), .8)
    q_ = lambda x, q: np.clip((x + q / 2) // q * q, 0, 255).astype(np.uint8)
    S.tex['metal'] = q_(g_ * 255, 4); S.tex['rough'] = q_(36 + 34 * nd.gaussian_filter(g_, 3.), 2); S.tex['glow'] = np.where(S.tex['glow'] < 16, 0, S.tex['glow']).astype(np.uint8)
    n1, n2 = size(1024), size(2048); print('images 1024', n1, '2048', n2)
    orig = {k: a.astype(np.float32) for k, a in S.tex.items()}
    steps = [('normal', .6, 9), ('color', .4, 7), ('normal', 1., 10), ('glow', .5, 10), ('color', .6, 8), ('normal', 1.4, 11), ('glow', .7, 12), ('color', .75, 9), ('glow', .9, 14)]
    used = []; c_ = orig['color']; keep = nd.binary_dilation(np.abs(c_ - nd.gaussian_filter(c_, (1.5, 1.5, 0))).max(2) > 30, iterations=1)
    for k, sg, q in steps:
        if n1 <= 318000 and n2 <= 1150000: break
        a = orig[k]; ax = (sg, sg, 0)[:a.ndim]; new = np.clip((nd.gaussian_filter(a, ax) + q / 2) // q * q, 0, 255).astype(np.uint8)
        if k == 'color' and sg < .7: new[keep] = a[keep].astype(np.uint8)      # เส้นคมคงเดิมเสมอ
        if k == 'glow': gk = keep & (orig['glow'] > 150); new[gk] = a[gk].astype(np.uint8)
        S.tex[k] = fill(new); used.append(k); n1, n2 = size(1024), size(2048)
    print('images 1024', n1, '2048', n2, 'reduced', used)
    S.save(HD + '/energy.blend')
print('done', round(time.time() - t))
