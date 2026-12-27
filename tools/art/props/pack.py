# รวมทุกแบบเป็น art/props.bin (คอม: ละเอียด+เบา) กับ art/props_s.bin (มือถือ: เบา) · pack.py โฟลเดอร์ปลายทาง
# หัว 'PRP1' ความยาว JSON → จุดเรียงเป็นแผ่นต่อชนิดข้อมูล (บีบ gzip ได้ดี): xyz int16 (ผลต่าง ไบต์ต่ำ/สูงแยกกัน) ทิศผิว int8×3 สี u8×3 วัสดุ u8 uv int16×2 (ผลต่าง) · หน้า = ห่างจากจุดใหม่ล่าสุดเท่าไร (u16 หรือ u32)
import sys, json, gzip, struct, os, numpy as np
O = sys.argv[1]; K = [f[:-4] for f in sorted(os.listdir('o')) if f.endswith('.npz')]
def planes(a): a = a.astype(np.int64); d = np.diff(a, prepend=0) & 65535; return (d & 255).astype(np.uint8).tobytes() + (d >> 8).astype(np.uint8).tobytes()
def geo(V, I, S):
    M = V[:, 9].astype(int); uv = V[:, 10:12] / np.where((M > 21) & (M < 26), 256, 1)[:, None]; u = max(np.abs(uv).max() / 32000, 1 / 2048); Q = [np.round(V[:, j] / S * 32000) for j in range(3)]; N = np.round(V[:, 3:6] * 127).astype(np.int8); C = np.clip(np.round(V[:, 6:9] / 1.6 * 255), 0, 255).astype(np.uint8); T = [np.round(uv[:, j] / u) for j in range(2)]
    key = np.stack([*Q, *N.T, *C.T, M, *T], 1).astype(np.int32); U, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); f = inv[I].ravel(); seen = {}; o = np.empty(len(f), np.int64); code = np.empty(len(f), np.int64); h = 0
    for t, i in enumerate(f):
        k = seen.get(i)
        if k is None: k = seen[i] = h; h += 1; code[t] = 0
        else: code[t] = h - k
        o[t] = k
    od = np.array(list(seen.keys())); R = U[od]; B = b''.join(planes(R[:, j]) for j in range(3)) + b''.join((np.diff(R[:, j], prepend=0) & 255).astype(np.uint8).tobytes() for j in range(3, 9)) + R[:, 9].astype(np.uint8).tobytes() + b''.join(planes(R[:, j]) for j in (10, 11)); w = 4 if h > 65535 else 2
    B += b''.join(((code >> (8 * j)) & 255).astype(np.uint8).tobytes() for j in range(w)); return [h, len(f), w, float(f'{u:.6g}')], B
for nm, lods in (('props.bin', 'hl'), ('props_s.bin', 'l')):
    H = []; B = b''
    for k in K:
        E = []
        Z = np.load(f'o/{k}.npz'); J = json.loads(str(Z['J'])); S = float(np.abs(Z['Vh'][:, :3]).max()); G = []
        for l in lods:
            g, b = geo(Z['V' + l], Z['I' + l], S); G.append([*g, len(B)]); B += b
            if 'E' + l in Z:      # ถ่านคุอยู่ท้ายสุด → [จุดแรก, จำนวนจุด]
                n, w = g[1], g[2]; a = np.frombuffer(b[-n * w:], np.uint8); c = sum(a[j * n:(j + 1) * n].astype(np.int64) << 8 * j for j in range(w)); x = np.where(c == 0, np.concatenate([[0], np.cumsum(c == 0)[:-1]]), np.concatenate([[0], np.cumsum(c == 0)[:-1]]) - c); cut = n - int(Z['E' + l]) * 3; s = int(x[:cut].max()) + 1; assert x[cut:].min() >= s; E.append([s, g[0] - s])
        A = Z['Vh'][:, :3]; H.append(dict(n=k, s=round(S, 5), G=G, a=A.min(0).round(3).tolist(), b=A.max(0).round(3).tolist(), S=J['S'], L=[[round(x, 3) for x in l] for l in J['L']], T=[[round(x, 3) for x in t] for t in J['T']]))
        if E: H[-1].update(ember=E[0], emberG=E)
    J = json.dumps(H, separators=(',', ':')).encode(); J += b' ' * (-len(J) % 4); R = struct.pack('<4sI', b'PRP1', len(J)) + J + B; z = gzip.compress(R, 9, mtime=0); open(f'{O}/{nm}', 'wb').write(z); print(nm, 'raw', len(R) // 1024, 'kB gz', len(z) // 1024, 'kB · json', len(J) // 1024, 'kB', 'v', sum(g[0] for h in H for g in h['G']), 't', sum(g[1] // 3 for h in H for g in h['G']))
