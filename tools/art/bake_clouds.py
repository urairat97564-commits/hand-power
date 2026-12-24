# รวมเมฆทุกก้อนเป็นแผ่นเดียว: cloudA.webp = แสงซ้าย ขวา บน + ทึบ · cloudB.webp = แสงหน้า หลัง ล่าง
import numpy as np, subprocess, json, os, sys
from PIL import Image
from scipy.ndimage import gaussian_filter as G
D = os.path.dirname(os.path.abspath(__file__)); N = 2048
L = [(0, 2, 0, 0, 1024, 600), (0, 4, 1024, 0, 1024, 600), (1, 11, 0, 600, 1024, 440), (1, 14, 1024, 600, 1024, 440), (0, 1, 0, 1040, 512, 336), (0, 3, 512, 1040, 512, 336), (1, 12, 1024, 1040, 512, 336), (1, 13, 1536, 1040, 512, 336),
     (2, 21, 0, 1376, 512, 336), (2, 22, 512, 1376, 512, 336), (2, 23, 1024, 1376, 512, 336), (2, 24, 1536, 1376, 512, 336), (3, 31, 0, 1712, 512, 336), (3, 34, 512, 1712, 512, 336), (9, 1, 1024, 1712, 512, 336), (9, 2, 1536, 1712, 512, 336)]
def cirrus(seed, W, H):      # ริ้วเมฆบาง: เส้นใยนับพันลู่ไปตามลม ปลายงอน
    r = np.random.default_rng(seed); a = np.zeros((H, W), np.float32)
    for g in range(7):
        gx, gy, gs, an = r.uniform(0.05, 0.75) * W, r.uniform(0.22, 0.80) * H, r.uniform(0.05, 0.13) * H, r.uniform(-0.16, 0.05)
        for k in range(210):
            n = 260; t = np.linspace(0, 1, n); ln = r.uniform(0.18, 0.62) * W; x0, y0 = gx + r.normal(0, 0.09 * W), gy + r.normal(0, gs); cv = r.uniform(0.02, 0.16) * H; wv = r.uniform(0, 6.28)
            x = x0 + ln * t; y = y0 + np.tan(an) * ln * t - cv * t ** 2.2 + 3.5 * np.sin(wv + t * 7) * t; w = np.sin(np.pi * np.clip(t, 0, 1)) ** 0.8 * (1 - t) ** 0.7 * r.uniform(0.3, 1.0)
            ix, iy = x.astype(int), y.astype(int); ok = (ix > 0) & (ix < W - 1) & (iy > 0) & (iy < H - 1); np.add.at(a, (iy[ok], ix[ok]), w[ok])
    a = G(a, (0.9, 2.2)) * 1.4 + G(a, (3.2, 7)) * 1.6 + G(a, (10, 22)) * 1.8; a = 1 - np.exp(-a * 0.62); yy, xx = np.mgrid[0:H, 0:W]; e = np.clip(np.minimum(np.minimum(xx, W - 1 - xx) / (0.12 * W), np.minimum(yy, H - 1 - yy) / (0.14 * H)), 0, 1); a *= e * e * (3 - 2 * e)
    c = np.zeros((7, H, W), np.float32); c[:6] = 0.93 - 0.18 * a; c[5] *= 0.9; c[6] = a * 0.85; return c
A = np.zeros((N, N, 4), np.float32); B = np.zeros((N, N, 3), np.float32); T = []; only = sys.argv[1:] 
for i, (ty, sd, X, Y, w, h) in enumerate(L):
    f = f'{D}/cell_{ty}_{sd}.npy'
    if not os.path.exists(f):
        if ty == 9: c = cirrus(sd, w, h); box = (w, h, 0.0)
        else:
            RW, RH = (1536, 960) if w > 600 else (832, 520); subprocess.run([f'{D}/clouds', str(ty), str(sd), str(RW), str(RH), f'{D}/t.raw'], check=True); c = np.fromfile(f'{D}/t.raw', np.float32).reshape(7, RH, RW)
            ys, xs = np.where(c[6] > 0.004); m = int(RW * 0.012); x0, x1, y0, y1 = max(0, xs.min() - m), min(RW, xs.max() + m), max(0, ys.min() - m), min(RH, ys.max() + m); c = c[:, y0:y1, x0:x1]; a = c[6]; pa = [np.asarray(Image.fromarray(q * a).resize((w, h), Image.BOX if x1 - x0 > w * 1.5 else Image.LANCZOS)) for q in c[:6]]; al = np.asarray(Image.fromarray(a).resize((w, h), Image.LANCZOS)).clip(0, 1)
            fill = np.zeros((6, h, w), np.float32); wt = np.zeros((h, w), np.float32)
            for s in (0, 1.5, 4, 12, 40, 120):      # ขยายสีออกไปนอกขอบเมฆ กันขอบดำ
                ga = G(al, s) if s else al; k = np.clip(ga * 60 - 0.2, 0, 1) * (1 - wt)
                for q in range(6): fill[q] += k * ((G(pa[q], s) if s else pa[q]) / np.maximum(ga, 1e-5))
                wt += k
            fill /= np.maximum(wt, 1e-4); box = (x1 - x0, y1 - y0, 0.0); c = np.concatenate([fill, al[None]]).astype(np.float32); os.remove(f'{D}/t.raw')
        np.save(f, np.array([c, box], dtype=object), allow_pickle=True)
    c, box = np.load(f, allow_pickle=True); A[Y:Y + h, X:X + w] = np.stack([c[0], c[1], c[2], c[6]], -1); B[Y:Y + h, X:X + w] = np.stack([c[3], c[4], c[5]], -1); T.append([ty, X, Y, w, h, round(box[0] / box[1], 3)]); print(i, T[-1], flush=True)
u = lambda q: (np.clip(q, 0, 1) * 255 + 0.5).astype(np.uint8); A[..., :3] = np.clip(A[..., :3], 0, 1) ** 0.75; B = np.clip(B, 0, 1) ** 0.75      # โค้งแกมมา: เก็บรายละเอียดส่วนเงา
Image.fromarray(u(A)).save(f'{D}/cloudA.webp', quality=78, alpha_quality=85, exact=True, method=6); Image.fromarray(u(B)).save(f'{D}/cloudB.webp', quality=72, method=6); Image.fromarray(u(A[..., 3])).resize((1024, 1024)).save(f'{D}/alpha.png'); Image.fromarray(u(A[..., :3])).resize((1024, 1024)).save(f'{D}/lights.png')
json.dump(T, open(f'{D}/clouds.json', 'w')); print('A', os.path.getsize(f'{D}/cloudA.webp'), 'B', os.path.getsize(f'{D}/cloudB.webp'))
