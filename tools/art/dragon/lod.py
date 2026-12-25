# ลดเหลี่ยม: ตาข่ายละเอียด → ตาข่ายเกม (ครึ่งขวา ขอบอยู่บน z = 0) · lod.py in.ply out.npz faces [full]
import sys, numpy as np, pymeshlab as ml
src, out, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); full = len(sys.argv) > 4
ms = ml.MeshSet(); ms.load_new_mesh(src); m = ms.current_mesh()
if full:      # ต่อเป็นสองซีกก่อนลด แล้วค่อยตัดกลางตัวกลับ (ขอบจึงไม่เพี้ยน)
    v = m.vertex_matrix(); f = m.face_matrix(); f = f[(v[f][:, :, 2] > 1e-6).any(1)]; q = m.vertex_scalar_array(); k = np.arange(len(v)); off = v[:, 2] > 1e-6; mp = k.copy(); mp[off] = len(v) + np.arange(off.sum()); v2 = np.concatenate([v, v[off] * [1, 1, -1]]); f2 = np.concatenate([f, mp[f][:, ::-1]]); q2 = np.concatenate([q, q[off]]); import fast_simplification as fs; pv, pf = fs.simplify(v2.astype(np.float32), f2.astype(np.int32), target_count=n * 2, agg=3.0); ms.add_mesh(ml.Mesh(vertex_matrix=pv.astype(np.float64), face_matrix=pf.astype(np.int32))); m = ms.current_mesh()
o = dict(preserveboundary=False, boundaryweight=20, preservenormal=True, optimalplacement=True, autoclean=True)
if m.face_number() > 260000: ms.meshing_decimation_quadric_edge_collapse(targetfacenum=200000, qualitythr=0.3, planarquadric=False, qualityweight=False, **o)
if not full: ms.meshing_decimation_quadric_edge_collapse(targetfacenum=n, qualitythr=0.35, planarquadric=True, planarweight=0.0015, qualityweight=True, **o)
m = ms.current_mesh(); v = m.vertex_matrix().astype(np.float64); f = m.face_matrix().astype(np.int64)
if full:      # ตัดที่ z = 0
    v[np.abs(v[:, 2]) < .0012, 2] = 0; V = list(map(tuple, v)); cut = {}; F = []
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in cut: t = v[a, 2] / (v[a, 2] - v[b, 2]); p = v[a] + (v[b] - v[a]) * t; p[2] = 0; cut[k] = len(V); V.append(tuple(p))
        return cut[k]
    for t in f:
        z = v[t, 2]
        if (z >= 0).all():
            if (z > 0).any(): F.append(tuple(t))
            continue
        if (z <= 0).all(): continue
        P = []
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            if v[a, 2] >= 0: P.append(a)
            if v[a, 2] * v[b, 2] < 0: P.append(mid(a, b))
        for i in range(1, len(P) - 1): F.append((P[0], P[i], P[i + 1]))
    v = np.array(V); f = np.array(F); u, inv = np.unique(f, return_inverse=True); v = v[u]; f = inv.reshape(-1, 3)
e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); b = np.unique(u[c == 1]); off = np.abs(v[b, 2]); ok = b[off < .006]; v[ok, 2] = 0
print(src.split('/')[-1], 'v', len(v), 't', len(f), 'boundary', len(b), 'off-plane', int((off >= .006).sum())); v[:, 2] = np.maximum(v[:, 2], 0); np.savez(out, v=v.astype(np.float32), f=f.astype(np.int32), b=ok)
