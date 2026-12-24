# รวมเมฆทุกก้อนเป็นแผ่นเดียว: cloudA.webp = แสงซ้าย ขวา บน + ทึบ · cloudB.webp = แสงหน้า หลัง ล่าง
import numpy as np, subprocess, json, os, sys
from PIL import Image
from scipy.ndimage import gaussian_filter as G
D = os.path.dirname(os.path.abspath(__file__)); N = 2048
L = [(0, 2, 0, 0, 1024, 600), (0, 4, 1024, 0, 1024, 600), (1, 11, 0, 600, 1024, 440), (1, 14, 1024, 600, 1024, 440), (0, 1, 0, 1040, 512, 336), (0, 3, 512, 1040, 512, 336), (1, 12, 1024, 1040, 512, 336), (1, 13, 1536, 1040, 512, 336),
     (2, 21, 0, 1376, 512, 336), (2, 22, 512, 1376, 512, 336), (2, 23, 1024, 1376, 512, 336), (2, 24, 1536, 1376, 512, 336), (3, 31, 0, 1712, 512, 336), (3, 34, 512, 1712, 512, 336), (9, 1, 1024, 1712, 512, 336), (9, 2, 1536, 1712, 512, 336)]
def cirrus(seed, W, H):      # ริ้วเมฆบางแบบขนหางม้า: เส้นใยละเอียดลู่ตามลม หัวงอน ปลายจางหาย (ลากนอยส์ไปตามกระแสลม)
    S = 2; w, h = W * S, H * S; r = np.random.default_rng(seed * 77 + 5); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = xx / w, yy / h
    def nz(sy, sx): a = G(r.standard_normal((h, w)).astype(np.float32), (sy * h, sx * w), mode='wrap'); return (a - a.mean()) / a.std()
    sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    A = (-0.10 if seed == 1 else 0.06) + 0.13 * nz(0.22, 0.20) + 0.05 * nz(0.07, 0.10) + (0.34 * (0.5 - u) if seed == 1 else 0.20 * (u - 0.5)); vx, vy = np.cos(A), np.sin(A)
    def lics(Q, st=1.6):      # เกลี่ยหลายชั้นไปตามเส้นลมพร้อมกัน: Q = [(นอยส์, ความยาวเส้น), ...]
        out = [q.copy() for q, _ in Q]; tw = [1.0] * len(Q); mx = max(L for _, L in Q)
        def at(p, q, *F):
            x0 = np.floor(p).astype(np.int32); y0 = np.floor(q).astype(np.int32); fx, fy = p - x0, q - y0; i = [(y0 + j) % h * w + (x0 + k) % w for j in (0, 1) for k in (0, 1)]; g = [(1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy]; return [sum(f.ravel()[i[n]] * g[n] for n in range(4)) for f in F]
        for d in (1, -1):
            px, py = xx.copy(), yy.copy()
            for i in range(1, int(mx / st) + 1):
                xi, yi = np.clip(px, 0, w - 1).astype(np.int32), np.clip(py, 0, h - 1).astype(np.int32); px += d * st * vx[yi, xi]; py += d * st * vy[yi, xi]; on = [j for j, (_, L) in enumerate(Q) if i * st < L]; V = at(px, py, *[Q[j][0] for j in on])
                for j, val in zip(on, V): k = np.cos(np.pi / 2 * i * st / Q[j][1]) ** 2; out[j] += k * val; tw[j] += k
        return [o / t for o, t in zip(out, tw)]
    def n01(a, lo=2, hi=98): p, q = np.percentile(a, (lo, hi)); return np.clip((a - p) / (q - p), 0, 1)
    d = np.zeros((h, w), np.float32); n = 15 if seed == 1 else 13
    for i in range(n):      # หางม้าแต่ละเส้น: หัวหนา ลากยาว บานออก
        q = (i + 0.5) / n; hx, hy = r.uniform(0.06, 0.52), 0.17 + 0.66 * ((q * 1.618 * n) % 1); l = r.uniform(0.26, 0.60); t = r.uniform(0.010, 0.040); s = (u - hx) / l; yc = hy + (-0.10 if seed == 1 else 0.05) * s + 0.10 * r.uniform(-1, 1) * s * s - 0.05 * np.exp(-np.clip(s, 0, 9) * 9); x = (v - yc) / (t * (0.7 + 2.6 * np.clip(s, 0, 1)))
        d += r.uniform(0.55, 1.1) * sm(-0.02, 0.10, s) * np.clip(1 - s, 0, 1) ** 1.3 * np.exp(-x * x)
    N = lambda q: G(r.standard_normal((h, w)).astype(np.float32), q, mode='wrap'); f1, f2, f3, d = lics([(N(1.1), 140), (N(2.8), 200), (N(9), 230), (d * (0.45 + 0.75 * n01(nz(0.035, 0.05))), 70)]); f1, f2, f3 = n01(f1), n01(f2), n01(f3); ve = 0.24 * sm(0.30, 0.85, f3) * sm(0.55, 0.05, np.hypot((u - 0.5) * 1.05, (v - 0.5) * 1.25))      # ม่านบางๆ รองพื้น
    a = (1 - np.exp(-1.9 * d)) * (0.18 + 0.50 * f2 + 0.42 * f1) + 0.42 * sm(0.05, 0.5, d) * f1 ** 3 + ve * (0.35 + 0.65 * f1)
    e = np.minimum(np.minimum(u, 1 - u) / 0.16, np.minimum(v, 1 - v) / 0.18); e = np.clip(e, 0, 1); a = np.clip(a, 0, 0.92) * e * e * (3 - 2 * e)
    a = np.asarray(Image.fromarray(a).resize((W, H), Image.BOX)); c = np.zeros((7, H, W), np.float32); c[:6] = 0.96 - 0.14 * a; c[5] *= 0.92; c[6] = a; return c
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
