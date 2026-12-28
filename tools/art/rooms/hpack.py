# python hpack.py <โฟลเดอร์ art> : รวม h/*.npz → <โฟลเดอร์>/house.bin (ละเอียด+เบา) house_s.bin (เบา) · หัว 'PRP1' แบบเดียวกับ props + ชั้นใบไม้ F
import sys, json, gzip, struct, os, numpy as np
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pack.py')).read()
a, b = src.index('def planes'), src.index("for nm, lods in"); exec(src[a:b])      # ใช้ตัวอัดจุดชุดเดียวกับของในแผนที่
def slim(V):      # ปัดค่าให้ไฟล์เล็กลง: ตำแหน่ง 4 มม. ทิศผิว สี uv · วัสดุที่ไม่ใช้ uv ตัดทิ้ง
    V = V.copy(); V[:, :3] = np.round(V[:, :3] / .004) * .004; V[:, 3:6] = np.round(V[:, 3:6] * 24) / 24; V[:, 6:9] = np.round(V[:, 6:9] * 80) / 80
    V[:, 10:12] = np.round(V[:, 10:12] * 64) / 64; V[np.isin(V[:, 9], (0, 5, 10, 13, 20)), 10:12] = 0; return V
O = sys.argv[1]; K = sorted(f[:-4] for f in os.listdir('h') if f.endswith('.npz'))
def fgeo(F, I, S):      # ใบไม้: คอลัมน์ 9 = น้ำหนักลม × 100 (ไม่ใช่เลขวัสดุ)
    if not len(F): return [0, 0, 2, 0.000488281], b''
    V = F.copy(); V[:, 9] = np.round(F[:, 9] * 100)
    g, B = geo(V, I, S); return g, B
for nm, lods in (('house.bin', 'hl'), ('house_s.bin', 'l')):
    H = []; B = b''
    for k in K:
        Z = np.load(f'h/{k}.npz'); J = json.loads(str(Z['J'])); S = float(max(np.abs(Z['Vh'][:, :3]).max(), np.abs(Z['Fh'][:, :3]).max() if len(Z['Fh']) else 0)); G, F = [], []
        for l in lods:
            V, I = slim(Z['V' + l]), Z['I' + l]
            if len(Z['B' + l]): V, I = np.concatenate([V, Z['B' + l]]), np.concatenate([I, Z['BI' + l] + len(V)])      # ใบพัด: ค่าไม่ปัด (ดุมเดียวกัน)
            g, b = geo(V, I, S); G.append([*g, len(B)]); B += b
            g, b = fgeo(Z['F' + l], Z['G' + l], S); F.append([*g, len(B)]); B += b
        A = np.concatenate([Z['Vh'][:, :3], Z['Fh'][:, :3]])
        if len(Z['Bh']):      # กรอบต้องครอบรอบวงใบพัด
            W = Z['Bh']; r = np.hypot(W[:, 10], W[:, 11]).max(); h = W[0, :3]; A = np.concatenate([A, [h - (r, r, .5), h + (r, r, .5)]])
        H.append(dict(n=k, s=round(S, 5), G=G, F=F, a=A.min(0).round(3).tolist(), b=A.max(0).round(3).tolist(), S=J['S'], W=J['W'], L=J['L'], M=J['M'], **({'tip': J['tip']} if J.get('tip') else {}), **({'at': J['at']} if J.get('at') else {})))
    J = json.dumps(H, separators=(',', ':')).encode(); J += b' ' * (-len(J) % 4); R = struct.pack('<4sI', b'PRP1', len(J)) + J + B; z = gzip.compress(R, 9, mtime=0); open(f'{O}/{nm}', 'wb').write(z); print(nm, 'raw', len(R) // 1024, 'kB gz', len(z) // 1024, 'kB · json', len(J) // 1024, 'kB')
