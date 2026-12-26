# รวมภาพช่อใบ 16 ช่อง + โมเดลต้นไม้ 13 แบบ เป็นไฟล์ของเกม: pack.py [atlas|bin|all]
import sys, os, struct, gzip, numpy as np
from PIL import Image
OUT = os.environ.get('OUT', '../../../art') + '/'; what = sys.argv[1] if len(sys.argv) > 1 else 'all'
CELL = ['oa', 'ob', 'ma', 'ba', 'xa', 'ga', 'ca', 'cb', 'sl', 'sm', 'wa', 'za', 'ha', 'cc', 'oc', 'mb']
KIND = ['oak1', 'oak2', 'maple', 'birch', 'cher1', 'cher2', 'pine1', 'pine2', 'pine3', 'bush1', 'bush2', 'bush3', 'bush4']
UB, Q, RN, RW, RH = 0.60, 3500.0, 28, 1.76, 0.36
if what in ('atlas', 'all'):
    from scipy.ndimage import gaussian_filter
    def bleed(rgb, a, it=7):
        out = rgb * a; acc = out.copy(); aw = a.copy()
        for i in range(it):
            s = 2.0 ** i; g = np.stack([gaussian_filter(out[..., k], s, mode='nearest') for k in range(3)], -1); gw = gaussian_filter(a[..., 0], s, mode='nearest')[..., None]; m = (aw < 0.02) & (gw > 1e-4); acc = np.where(m, g / np.maximum(gw, 1e-7), acc); aw = np.where(m, 1, aw)
        return np.where(a > 0.02, rgb, acc)
    N = 512; R = np.zeros((N * 4, N * 4, 3), np.float32); A = np.zeros((N * 4, N * 4, 1), np.float32)
    for i, k in enumerate(CELL):
        d = np.fromfile(f'o/l_{k}.raw', np.float32).reshape(N, N, 8); a = d[..., 3:4].copy(); ao = d[..., 7:8]; n = d[..., 4:7]; nl = np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6); c = np.clip(d[..., :3] * (0.24 + 0.86 * ao) * (1 + 0.13 * n[..., 1:2] / nl), 0, 1) ** 0.62; m = np.zeros((N, N, 1)); m[4:-4, 4:-4] = 1; a = a * m; x, y = (i & 3) * N, (i >> 2) * N; R[y:y + N, x:x + N] = bleed(c, a); A[y:y + N, x:x + N] = a
    down = lambda x: (x[::2, ::2] + x[1::2, ::2] + x[::2, 1::2] + x[1::2, 1::2]) / 4
    def save(name, r, a, q, aq): x = np.concatenate([np.clip(r, 0, 1), np.clip(a, 0, 1)], -1); Image.fromarray((x * 255 + 0.5).astype(np.uint8), 'RGBA').save(OUT + name, 'WEBP', quality=q, alpha_quality=aq, method=6, exact=True); print(name, x.shape, os.path.getsize(OUT + name))
    save('tleaf.webp', R, A, 82, 88); w = np.maximum(A, 1e-4); save('tleaf_s.webp', down(R * w) / np.maximum(down(w), 1e-5), down(A), 82, 88)
if what in ('bark', 'all'):      # เปลือกไม้ 4 แบบเรียงกัน (โอ๊ก ซากุระ เบิร์ช สน): rgb = √(สี/2) a = ความสูง
    B = np.concatenate([np.fromfile(f'o/bk{k}.raw', np.uint8).reshape(1024, 512, 4) for k in range(4)], 1); Image.fromarray(B, 'RGBA').save(OUT + 'bark.webp', 'WEBP', quality=80, alpha_quality=70, method=6, exact=True); f = B.astype(np.float64); f[..., :3] **= 2; f = (f[::2, ::2] + f[1::2, ::2] + f[::2, 1::2] + f[1::2, 1::2]) / 4; f[..., :3] **= .5; Image.fromarray(np.round(f).astype(np.uint8), 'RGBA').save(OUT + 'bark_s.webp', 'WEBP', quality=66, alpha_quality=50, method=6, exact=True); print('bark', os.path.getsize(OUT + 'bark.webp'), os.path.getsize(OUT + 'bark_s.webp'))
if what in ('bin', 'all'):
    def cards(k, frac):
        d = open(f'm/{k}.cd', 'rb').read(); n = struct.unpack('i', d[:4])[0]; C = np.frombuffer(d, np.dtype([('p', 'f4', 3), ('n', 'f4', 3), ('g', 'f4', 3), ('s', 'f4'), ('ao', 'f4'), ('hue', 'f4'), ('cell', 'i4'), ('lobe', 'i4')]), n, 4); m = max(1, int(np.ceil(n * frac))); g = C['g'].copy(); ub = np.where((C['cell'] == 8) | (C['cell'] == 9), UB * .58, UB); g[:, 1] += np.where(g[:, 1] >= -0.05, ub, -ub); g /= np.linalg.norm(g, axis=1, keepdims=True)
        o = np.zeros(m, np.dtype([('p', 'i2', 4), ('n', 'i1', 4), ('g', 'i1', 4), ('cell', 'u1'), ('c', 'u1'), ('rk', 'u2')])); s8 = lambda v: np.clip(np.round(v * 127), -127, 127).astype(np.int8)
        o['p'][:, :3] = np.round(C['p'][:m] * Q); o['p'][:, 3] = np.round(C['s'][:m] * Q); o['n'][:, :3] = s8(C['n'][:m]); o['n'][:, 3] = s8(C['ao'][:m] * 2 - 1); o['g'][:, :3] = s8(g[:m]); o['g'][:, 3] = s8(C['hue'][:m] * 2 - 1); o['cell'] = C['cell'][:m]; o['rk'] = np.minimum(65535, (np.arange(m) + 0.5) / n * 65536).astype(np.uint16); assert o.itemsize == 20; return o, n
    def wood(k, lod):
        d = open(f'm/{k}_{lod}.wd', 'rb').read(); nv, ni = struct.unpack('ii', d[:8]); W = np.frombuffer(d, np.float32, nv * 13, 8).reshape(nv, 13); I = np.frombuffer(d, np.int32, ni, 8 + nv * 52); o = np.zeros(nv, np.dtype([('p', 'i2', 4), ('n', 'i1', 4), ('c', 'u1', 4), ('uv', 'i2', 2)])); o['p'][:, :3] = np.round(W[:, :3] * [Q, -Q, Q]); o['n'][:, :3] = np.clip(np.round(W[:, 3:6] * [127, -127, 127]), -127, 127); ao = 0.26 + 0.74 * W[:, 6:7]; o['c'][:, :3] = np.clip(np.round(W[:, 10:13] * ao / 1.6 * 255), 0, 255); o['c'][:, 3] = W[:, 9]; o['uv'] = np.clip(np.round(W[:, 7:9] * 256), -32767, 32767); assert o.itemsize == 20; return o, I
    def rootmap(k):      # ความสูงของรากเหนือดินโคนต้น (0.36 ม. = ขั้นที่ก้าวขึ้นได้)
        o, I = wood(k, 0); P = o['p'][:, :3] / Q; P[:, 1] *= -1; T = P[I.reshape(-1, 3)]; T = T[(T[..., 1].min(1) < RH) & (T[..., 1].max(1) > 0) & (np.abs(T[..., 0]).min(1) < RW) & (np.abs(T[..., 2]).min(1) < RW)]; S = 4; n = RN * S; H = np.zeros((n, n)); g = (np.arange(n) + 0.5) / n * 2 * RW - RW
        for a, b, c in T:
            x0, x1 = min(a[0], b[0], c[0]), max(a[0], b[0], c[0]); z0, z1 = min(a[2], b[2], c[2]), max(a[2], b[2], c[2]); D = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
            if abs(D) < 1e-9: continue
            i0, i1 = np.searchsorted(g, [x0, x1]); j0, j1 = np.searchsorted(g, [z0, z1])
            if i1 <= i0 or j1 <= j0: continue
            X, Z = np.meshgrid(g[i0:i1], g[j0:j1]); u = ((X - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (Z - a[2])) / D; v = ((b[0] - a[0]) * (Z - a[2]) - (X - a[0]) * (b[2] - a[2])) / D; m = (u >= 0) & (v >= 0) & (u + v <= 1); y = a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1]); H[j0:j1, i0:i1] = np.where(m, np.maximum(H[j0:j1, i0:i1], np.minimum(y, RH)), H[j0:j1, i0:i1])
        H = H.reshape(RN, S, RN, S).transpose(0, 2, 1, 3).reshape(RN, RN, -1); H = np.where((H > 0.01).mean(-1) > 0.35, np.sort(H, -1)[..., -5:].mean(-1), 0); return np.round(H / RH * 255).astype(np.uint8)
    RM = [rootmap(k) for k in KIND[:9]]
    def build(frac, near):
        cs, ws, ix, hd, nc, nv, ni = [], [], [], [], 0, 0, 0
        for k in KIND:
            c, full = cards(k, frac); row = [nc, len(c), full]; nc += len(c); cs.append(c)
            for l in ([0, 1] if near and not k.startswith('bush') else [1]): w, i = wood(k, l); ws.append(w); ix.append((i + nv).astype(np.uint16)); row += [ni, len(i)]; nv += len(w); ni += len(i); assert nv < 65536
            hd.append(row + row[3:5] if len(row) < 7 else row)
        I = np.concatenate(ix); I = np.concatenate([I, np.zeros(len(I) & 1, np.uint16)]); print('cards', nc, 'verts', nv, 'idx', ni); return np.array([0x45455254, len(KIND), nc, nv, len(I), RN], np.int32).tobytes() + np.array(hd, np.int32).tobytes() + np.concatenate(cs).tobytes() + np.concatenate(ws).tobytes() + I.tobytes() + np.array(RM, np.uint8).tobytes()
    a = build(1, True); b = build(0.37, False); open(OUT + 'trees.bin', 'wb').write(gzip.compress(a, 9, mtime=0)); open(OUT + 'trees_s.bin', 'wb').write(b); print('trees.bin', len(a), '->', os.path.getsize(OUT + 'trees.bin'), 'trees_s.bin', len(b))

