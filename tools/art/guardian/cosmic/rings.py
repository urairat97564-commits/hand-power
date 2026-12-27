# วงแหวนรูน: ring1/ring2 ไขว้อกเป็นกากบาท · ring3 รอบข้อมือขวา (จุดกำเนิด = ศูนย์กลางวง)
import math, numpy as np
from body import *
def basis(k):      # คืน (ศูนย์กลาง, แกนวง n, u ตามแนวทแยง, v, รัศมี, กว้างแถบ)
    if k == 3:
        n = nrm(A(-.45, .15, 1)); u = nrm(A(1, 0, 0) - n * n[0]); return WRING_C, n, u, np.cross(n, u), WRING_R, .034
    s = 1 if k == 1 else -1; t = math.radians(RING_TILT[k - 1]); u = A(-s * math.cos(t), 0, math.sin(t))      # ปลายบนของ ring1 อยู่ข้าง -X
    n = A(s * math.sin(t), 0, math.cos(t)); l = math.radians(RING_LEAN[k - 1]); n = nrm(n * math.cos(l) + A(0, 1, 0) * math.sin(l)); v = np.cross(n, u)
    return RING_C, n, u, v, (RING_R1 if k == 1 else RING_R2), .064
def band(k, seg=96):
    c, n, u, v, R, w = basis(k); a = np.linspace(0, TAU, seg, endpoint=False); e = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v; th = .009 if k < 3 else .007; h = w / 2
    sec = [(-th, -h, 'ring'), (th * .6, -h, 'ring_edge'), (th * 1.3, -h * .72, 'ring_edge'), (th * .45, -h * .56, 'ring_dk'), (th * .45, h * .56, 'ring_edge'), (th * 1.3, h * .72, 'ring_edge'), (th * .6, h, 'ring'), (-th, h, 'ring')]
    V = np.stack([c + e * (R + r) + n * z for r, z, _ in sec], 1).reshape(-1, 3); m = len(sec); F, M = [], []
    for i in range(seg):
        for j in range(m): F.append([i * m + j, ((i + 1) % seg) * m + j, ((i + 1) % seg) * m + (j + 1) % m, i * m + (j + 1) % m]); M.append(sec[j][2])
    f = F[m * 0]      # หันหน้าออก
    if np.cross(V[f[1]] - V[f[0]], V[f[3]] - V[f[0]]) @ (V[f[0]] - (c + e[0] * R)) < 0: F = [q[::-1] for q in F]
    st = np.c_[np.repeat(a, m) * R, np.tile([z / h for r, z, _ in sec], seg), np.full(len(V), R * TAU), np.full(len(V), h)]
    # แยกจุดวงแรกซ้ำ ให้พิกัดลายต่อเนื่องช่วงสุดท้าย
    V2 = np.concatenate([V, V[:m]]); s2 = st[:m].copy(); s2[:, 0] = R * TAU; F = [[len(V) + q if q < m and max(f) >= (seg - 1) * m else q for q in f] for f in F]
    put(V2, F, M, f'ring{k}', mir=False, tag=f'ring{k}', st=np.concatenate([st, s2])); OUT[-1].kind = 'ring'
def rings():
    for k in (1, 2, 3): band(k, 80 if k < 3 else 48)
