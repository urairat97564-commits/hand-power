# จัดแผ่นคลี่ (UV): ผิวตัวแยกเป็นแผ่น + ช่องสี่เหลี่ยมของชิ้นส่วน → ภาพเดียว · uv.py in.geo out.atl size
import sys, numpy as np, xatlas
GV = np.dtype([('p', 'f4', 3), ('n', 'f4', 3), ('uv', 'f4', 2), ('reg', 'i4'), ('b', 'i4', 4), ('w', 'f4', 4), ('ao', 'f4'), ('fx', 'f4')])
src, out, R = sys.argv[1], sys.argv[2], int(sys.argv[3]); k = R / 2048
d = open(src, 'rb').read(); nG, nT, nS, sz = np.frombuffer(d, 'i4', 4); assert sz == GV.itemsize; G = np.frombuffer(d, GV, nG, 16); T = np.frombuffer(d, 'i4', nT * 3, 16 + nG * sz).reshape(-1, 3)
sk = G['reg'][T[:, 0]] == 0; Ts = T[sk]; jaw = G['fx'][Ts[:, 0]] < 0
def bw(bs): return sum((G['w'] * (G['b'] == b)).sum(1) for b in bs)
hd = bw([24])[Ts].mean(1) > .55; ft = bw([28, 29, 30, 33, 34, 35])[Ts].mean(1) > .55; tail = (-G['p'][:, 0])[Ts].mean(1) > 2.9; nk = (-G['p'][:, 0])[Ts].mean(1) < .95
lm = bw([26, 27, 31, 32, 36, 37])[Ts].mean(1) > .5; grp = np.where(jaw, 1, np.where(hd, 0, np.where(ft, 2, np.where(lm, 6, np.where(tail, 4, np.where(nk, 5, 3)))))); dens = [2.10, 1.90, 1.20, .62, .52, .72, .86] if R > 1024 else [1.95, 1.75, 1.05, .80, .66, .90, .88]
RECT = { 1: (96, 256), 2: (64, 128), 3: (64, 128), 4: (48, 64), 5: (64, 144), 6: (112, 112), 8: (416, 640), 9: (416, 608), 10: (384, 576), 11: (384, 512), 12: (224, 96), 13: (64, 224), 14: (96, 96), 15: (160, 96), 16: (112, 160), 17: (352, 448), 18: (160, 160) }
def build(tpu):
    A = xatlas.Atlas(); maps = []
    for g, dn in enumerate(dens):
        t = Ts[grp == g]
        if not len(t): maps.append(None); continue
        u, inv = np.unique(t, return_inverse=True); A.add_mesh((G['p'][u] * dn).astype('f4'), inv.reshape(-1, 3).astype('u4'), G['n'][u].astype('f4')); maps.append(u)
    for r, (w, h) in RECT.items(): a, b = w * k / tpu, h * k / tpu; A.add_mesh(np.array([[0, 0, 0], [a, 0, 0], [a, b, 0], [0, b, 0]], 'f4'), np.array([[0, 1, 2], [0, 2, 3]], 'u4'))
    co, po = xatlas.ChartOptions(), xatlas.PackOptions(); co.max_cost = 7; co.max_iterations = 3; co.normal_deviation_weight = 1.6; co.straightness_weight = 4; po.resolution = R; po.texels_per_unit = tpu; po.padding = max(2, int(round(6 * k))); po.bruteForce = R <= 1024; po.bilinear = True; A.generate(co, po); return A, maps
lo, hi, best = 120 * k, 900 * k, None
for _ in range(9):
    m = (lo + hi) / 2; A, mp = build(m)
    if A.atlas_count == 1 and A.width <= R and A.height <= R: best = (A, mp, m); lo = m
    else: hi = m
A, mp, tpu = best; W, H = A.width, A.height; print('tpu', round(tpu, 1), 'size', W, H, 'charts', A.chart_count, 'util', A.utilization)
P, N, U, AO, FX, SRC, F, n0 = [], [], [], [], [], [], [], 0; i = 0
for g in range(len(dens)):
    if mp[g] is None: continue
    vm, idx, uv = A[i]; i += 1; s = mp[g][vm]; P.append(G['p'][s]); N.append(G['n'][s]); U.append(uv * [W, H]); AO.append(G['ao'][s]); FX.append(G['fx'][s]); SRC.append(s); F.append(idx.astype('i4') + n0); n0 += len(s)
P, N, U, AO, FX, SRC, F = [np.concatenate(x) for x in (P, N, U, AO, FX, SRC, F)]; rc = np.zeros((19, 7), 'f4')
for r, (w, h) in RECT.items():
    vm, idx, uv = A[i]; i += 1; c = np.zeros((4, 2)); c[vm] = uv * [W, H]; rc[r] = [1, *c[0], *(c[1] - c[0]), *(c[3] - c[0])]
f = open(out, 'wb'); f.write(np.array([len(P), len(F), R, 0], 'i4').tobytes()); f.write(np.concatenate([P, N, U, AO[:, None], FX[:, None]], 1).astype('f4').tobytes()); f.write(F.astype('i4').tobytes()); f.write(rc.tobytes()); f.write(SRC.astype('i4').tobytes()); f.close(); print('skin verts', len(np.unique(SRC)), '→', len(P), 'tris', len(F))
