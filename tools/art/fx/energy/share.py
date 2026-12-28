# ชิ้นซ้ำ "ในก้อนเดียวกัน" (อาร์กของวง กลีบ ดาว อัญมณี) ที่รูปทรงและลายเหมือนกันจริง ใช้ UV ร่วมกัน
# → ภาพเล็กลงมากโดยลายยังคม (ไม่ต้องเกลี่ยเบลอ) · ไม่แชร์ข้ามชิ้น/ข้ามโมเดล
import numpy as np, xatlas
import fxkit
from fxkit import Set, Surf, MATS, clean, corner_normals, nrm, vn, ss, heat, charts
from mathutils.bvhtree import BVHTree
from mathutils import Vector
SCALE = .90      # ย่อพื้นที่ใช้จริงในภาพ (ความละเอียดต่อเมตรยังสูงกว่าแบบไม่แชร์)
_b = np.array([(a, b, 7 - a - b) for a in range(8) for b in range(8 - a)]) / 7. * .94 + .02

def rigid(a, b):      # หมุน+เลื่อนที่พา a → b (Kabsch) คืน (R, t, ค่าคลาด)
    ca, cb = a.mean(0), b.mean(0); U, _, Vt = np.linalg.svd((a - ca).T @ (b - cb)); d = np.sign(np.linalg.det(U @ Vt)); R = U @ np.diag([1, 1, d]) @ Vt
    t = cb - ca @ R; return R, t, np.abs(a @ R + t - b).max()

def same_paint(md, pc, a, b):
    def samples(p):
        tri = p.V[p.F]; P = np.einsum('sk,fkd->fsd', _b, tri).reshape(-1, 3); N = np.repeat(nrm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])), len(_b), 0)
        f = lambda x: np.einsum('sk,fk...->fs...', _b, x[p.F]).reshape((-1,) + x.shape[1:]); return P, N, f(p.e), f(p.w), f(p.st)
    A_, B_ = samples(a), samples(b); out = []
    for p, S in ((a, A_), (b, B_)):
        P, N, e, w, st = S; D = dict(P=A_[0].copy(), N=A_[1], e=e, w=w, st=st, L=A_[0] - pc.origin, model=md, piece=pc); o = Surf(D); MATS[p.cls](o)      # วัสดุ: ใช้พิกัดของต้นแบบ
        o.D['P'] = P; o.D['N'] = N; o.D['L'] = P - pc.origin
        if p.cls != 'hot': o.put(ss(.04, .55, e), c=heat(e), g=np.clip(e * 1.15, 0, 1), m=1 - e)
        if p.deco: p.deco(o)
        out.append(o)
    x, y = out; bad = (np.abs(x.c - y.c).max(1) > .12) | (np.abs(x.g - y.g) > .15) | (np.abs(x.m - y.m) > .4)
    return bad.mean() < .006

class SharedSet(Set):
    def unwrap(s):
        reps, dup, cache = [], [], {}
        for md in s.models:
            for pc in md.pieces:
                for p in pc.parts:
                    key = (id(pc), p.cls, len(p.V), p.F.tobytes(), p.boost); hit = None
                    for r in cache.get(key, []):
                        V, F = r.raw
                        el = lambda Q: np.linalg.norm(Q[F] - Q[np.roll(F, 1, 1)], axis=2)
                        if np.abs(el(V) - el(p.V)).max() > 2e-4 or np.abs(r.raw_e - p.e).max() > .02: continue
                        R, t, err = rigid(V, p.V)
                        if err < 3e-4 and np.linalg.det(R) > 0 and same_paint(md, pc, r.rawp, p): hit = (r, R, t); break
                    p.raw = (p.V.copy(), p.F.copy())
                    if hit: dup.append((md, pc, p) + hit)
                    else: p.raw_e = p.e.copy(); p.rawp = p.copy(); cache.setdefault(key, []).append(p); reps.append((md, pc, p))
        def prep(p, fi, F):
            p.V, p.e, p.w, p.st, p.F = p.V[fi], p.e[fi], p.w[fi], p.st[fi], F; p.cn = corner_normals(p.V, p.F, p.sharp)
        for md, pc, p in reps:
            fi, F = clean(p.V, p.F); ar = np.linalg.norm(np.cross(p.V[fi][F[:, 1]] - p.V[fi][F[:, 0]], p.V[fi][F[:, 2]] - p.V[fi][F[:, 0]]), axis=1); F = F[ar > 1e-10]
            used, inv = np.unique(F, return_inverse=True); p.idx = (fi[used], inv.reshape(-1, 3)); prep(p, *p.idx)
        a = xatlas.Atlas()
        for md, pc, p in reps: a.add_mesh((p.V * p.boost * md.view.get('boost', 1.)).astype('f4'), p.F.astype('u4'), nrm(vn(p.V, p.F)).astype('f4'))
        co = xatlas.ChartOptions(); co.max_cost = 6.; co.normal_deviation_weight = 1.2; po = xatlas.PackOptions(); po.padding = 4; po.resolution = s.T; po.bruteForce = False; a.generate(co, po)
        assert a.atlas_count == 1; print('atlas', a.width, a.height, 'reps', len(reps), 'shared', len(dup))
        for i, (md, pc, p) in enumerate(reps):
            vm, f, uv = a[i]; p.uf = f.astype(int); p.uvc = np.asarray(uv)[p.uf] * SCALE
        for md, pc, p, r, R, t in dup: prep(p, *r.idx); p.uf = r.uf; p.uvc = r.uvc.copy()
        s.dups = dup
    def lows(s, R=2048):
        """ตัวเบา = รูปทรง lo ที่ออกแบบเอง (วงเป็นรูปหลายเหลี่ยมสม่ำเสมอ ไม่ยุบขอบ) ยืม uv จากชิ้นคลี่ของผิวละเอียดที่ใกล้และหันทางเดียวกัน"""
        total = 0
        for md, pc, p in s.parts():
            p.L = None
            if p.lo is None: continue
            lv, lf = p.lo; tri = p.V[p.F]; ch = charts(p.uf, p.uf.max() + 1); sub = {}; U = np.zeros((len(lf), 3, 2))
            fn = nrm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])); mid = tri.mean(1)
            for i, f in enumerate(lf):
                cen = lv[f].mean(0); nl = nrm(np.cross(lv[f[1]] - lv[f[0]], lv[f[2]] - lv[f[0]]))
                d = np.linalg.norm(mid - cen, axis=1) + 1.5 * np.linalg.norm(np.ptp(lv[f], axis=0)) * (1 - fn @ nl)
                c = ch[int(np.argmin(d))]
                if c not in sub: ids = np.nonzero(ch == c)[0]; sub[c] = (ids, BVHTree.FromPolygons(p.V.tolist(), p.F[ids].tolist()))
                ids, T = sub[c]
                for j, v in enumerate(f):
                    q, _, k, _ = T.find_nearest(Vector(lv[v] * .93 + cen * .07)); k = ids[k]; a0, a1, a2 = tri[k]; w = np.linalg.lstsq(np.c_[a1 - a0, a2 - a0], np.array(q) - a0, rcond=None)[0]
                    U[i, j] = p.uvc[k][0] * (1 - w.sum()) + p.uvc[k][1] * w[0] + p.uvc[k][2] * w[1]
            p.L = (lv, lf, U, corner_normals(lv, lf, 40)); total += len(lf)
        print('low tris', total)
