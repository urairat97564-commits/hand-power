# ประกอบธาตุสายฟ้า → lightning.blend   ·   python build.py [clay ออก.blend]
import sys, os, time
import numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import models as M
from fxkit import Set
t = time.time(); S = Set('lightning', [f() for f in M.ALL.values()])
for md in S.models:
    for l in (0, 1):
        n = sum(len(p.F) if l == 0 else (0 if p.lo is None else len(p.lo[1])) for pc in md.pieces for p in pc.parts); print(md.name, 'hl'[l], n, end='  ')
    print()
if 'clay' in sys.argv: S.save(sys.argv[-1], clay=True)
else:
    S.bake()
    # ตัวเบาแบบกำหนดรูปเอง (Part.exact): ใช้ lo ตรงๆ แล้วย้าย uv จากผิวละเอียดชิ้นคลี่เดียวกัน
    from fxkit import charts, corner_normals
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    for _, _, p in S.parts():
        if not getattr(p, 'exact', False) or p.lo is None: continue
        lv, lf = p.lo; tri = p.V[p.F]; ch = charts(p.uf, p.uf.max() + 1); whole = BVHTree.FromPolygons(p.V.tolist(), p.F.tolist()); sub = {}; U = np.zeros((len(lf), 3, 2))
        for i, f in enumerate(lf):
            c = ch[whole.find_nearest(Vector(lv[f].mean(0)))[2]]
            if c not in sub: ids = np.nonzero(ch == c)[0]; sub[c] = (ids, BVHTree.FromPolygons(p.V.tolist(), p.F[ids].tolist()))
            ids, T = sub[c]
            for j, v in enumerate(f):
                q, _, k, _ = T.find_nearest(Vector(lv[v])); k = ids[k]; a0, a1, a2 = tri[k]; w = np.linalg.lstsq(np.c_[a1 - a0, a2 - a0], np.array(q) - a0, rcond=None)[0]
                U[i, j] = p.uvc[k][0] * (1 - w.sum()) + p.uvc[k][1] * w[0] + p.uvc[k][2] * w[1]
        p.L = (lv, lf, U, corner_normals(lv, lf, 40))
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
    steps = [('rough', 2., 32), ('metal', .6, 48), ('normal', .5, 7), ('glow', .4, 10), ('rough', 4., 48), ('metal', 1., 64), ('normal', 1., 9), ('color', .3, 7), ('glow', .6, 14), ('rough', 8., 64), ('metal', 1.6, 85), ('color', .45, 8), ('normal', 1.8, 12), ('color', .6, 9), ('glow', .8, 16), ('metal', 2.4, 128), ('color', .7, 10), ('rough', 10., 85), ('glow', 1.1, 20), ('normal', 2.4, 16), ('metal', 3., 128), ('glow', 1.4, 24), ('color', .8, 10), ('glow', 1.7, 28), ('color', .9, 11)]
    orig = {k: a.astype(np.float32) for k, a in S.tex.items()}; used = []
    for k, sg, q in steps:
        if n <= 348000: break
        ax = (sg, sg, 0)[:orig[k].ndim]; S.tex[k] = np.clip((nd.gaussian_filter(orig[k], ax) + q / 2) // q * q, 0, 255).astype(np.uint8); S.tex[k] = fill(S.tex[k]); used.append(k); n = half()
    print('half images', n, 'reduced', used)
    S.save(HD + '/lightning.blend')
print('done', round(time.time() - t))
