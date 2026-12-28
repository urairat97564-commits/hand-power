# ใบพวงหรีดบนบานประตู: ย้ายจากชั้นใบไม้ F เข้าเนื้อบาน (ฝั่งเกมวาดบานจาก G อย่างเดียว)
import numpy as np, glob
for f in sorted(glob.glob('h/doorleaf*.npz')):
    D = dict(np.load(f))
    for l in 'hl':
        F, G = D['F' + l], D['G' + l]
        if not len(F): continue
        V = F.copy(); V[:, 9] = 0; V[:, 10:12] = 0
        n = len(D['V' + l]); D['V' + l] = np.concatenate([D['V' + l], V]); D['I' + l] = np.concatenate([D['I' + l], G.astype(D['I' + l].dtype) + n])
        D['F' + l] = np.zeros((0, 12)); D['G' + l] = np.zeros((0, 3), np.int64); print(f, l, '+', len(G), 'tris')
    np.savez(f, **D)
