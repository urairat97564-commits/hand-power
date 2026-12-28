# ประกอบธาตุลม → wind.blend   ·   python build.py [clay ออก.blend]
import sys, os, time
import numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import models as M
from common import *
import rig
from finish import finish
t = time.time(); S = Set('wind', [f() for n, f in M.ALL.items() if n in os.environ.get('ONLY', ','.join(M.ALL)).split(',')])
for md in S.models:
    for l in (0, 1):
        n = sum(len(p.F) if l == 0 else (0 if p.lo is None else len(p.lo[1])) for pc in md.pieces for p in pc.parts); print(md.name, 'hl'[l], n, end='  ')
    print()
if 'clay' in sys.argv: S.save(sys.argv[-1], clay=True); rig.attach(sys.argv[-1], S, True)
else:
    S.bake()
    # ตัวเบากำหนดรูปเอง (Part.exact): ใช้ lo ตรงๆ แล้วย้าย uv จากผิวละเอียดชิ้นคลี่เดียวกัน (เลือกหน้าที่หันทางเดียวกัน)
    from fxkit import charts, corner_normals
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    for _, _, p in S.parts():
        if not getattr(p, 'exact', False) or p.lo is None: continue
        lv, lf = p.lo; tri = p.V[p.F]; ch = charts(p.uf, p.uf.max() + 1); ctr = tri.mean(1); fn = nrm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])); sub = {}; U = np.zeros((len(lf), 3, 2))
        for i, f in enumerate(lf):
            c_ = lv[f].mean(0); n_ = nrm(np.cross(lv[f[1]] - lv[f[0]], lv[f[2]] - lv[f[0]])); best = int(np.argmin(np.linalg.norm(ctr - c_, axis=1) + 10. * (fn @ n_ < .35)))
            c = ch[best]
            if c not in sub: ids = np.nonzero(ch == c)[0]; sub[c] = (ids, BVHTree.FromPolygons(p.V.tolist(), p.F[ids].tolist()))
            ids, T = sub[c]
            for j, v in enumerate(f):
                q, _, k, _ = T.find_nearest(Vector(lv[v])); k = ids[k]; a0, a1, a2 = tri[k]; w = np.linalg.lstsq(np.c_[a1 - a0, a2 - a0], np.array(q) - a0, rcond=None)[0]
                U[i, j] = p.uvc[k][0] * (1 - w.sum()) + p.uvc[k][1] * w[0] + p.uvc[k][2] * w[1]
        p.L = (lv, lf, U, corner_normals(lv, lf, 40))
    # คุมงบครึ่งขนาด (1024 + ตัวเบา <= 0.5 MB): ช่องว่างระหว่างเกาะ UV ไล่สีเรียบ แล้วลดรายละเอียดทีละน้อย
    import io; from PIL import Image; from scipy import ndimage as nd
    from akit import raster
    UV = np.concatenate([p.uvc for _, _, p in S.parts()]); used_ = nd.binary_dilation(raster(UV, S.T)[0] >= 0, iterations=3)
    def pull(a, w):
        if a.shape[0] <= 1: return a / np.maximum(w, 1e-6)
        sm = lambda q: q.reshape(q.shape[0] // 2, 2, q.shape[1] // 2, 2, -1).sum((1, 3))
        aa, ww = sm(a), sm(w); c = pull(aa / np.maximum(ww, 1), np.minimum(ww, 1)); up = nd.zoom(c, (2, 2, 1), order=1, mode='nearest', grid_mode=True); return np.where(w > 0, a / np.maximum(w, 1e-6), up)
    def fill(a):
        x = a.astype(np.float32).reshape(S.T, S.T, -1); x = pull(x * used_[..., None], used_[..., None].astype(np.float32)); return np.clip(x + .5, 0, 255).astype(np.uint8).reshape(a.shape)
    def size(k):
        f = io.BytesIO(); im = Image.fromarray(S.tex[k][::-1]); (im.convert('L') if k in ('glow', 'rough', 'metal') else im).resize((1024, 1024), Image.LANCZOS).save(f, 'WEBP', quality=80); return len(f.getvalue())
    if os.environ.get('DUMP'): np.savez(os.environ['DUMP'], used=used_, **S.tex)
    finish(S.tex, fill, size, int(os.environ.get('LIM', 372000)))
    out = os.environ.get('OUT', HD + '/wind.blend')
    S.save(out); rig.attach(out, S, False)
print('done', round(time.time() - t))
