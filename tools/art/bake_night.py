# ทางช้างเผือก + ดวงจันทร์ → night.webp (2048×768): แถว 0-511 แถบทางช้างเผือก (รอบฟ้า × ±35°) · แถว 512-767 ดวงจันทร์ 256×256
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter as G, map_coordinates as M
D = os.path.dirname(os.path.abspath(__file__)); W, H = 2048, 512; r = np.random.default_rng(11)
def fbm(w, h, fx, fy, oc, seed, wrap=True):      # นอยส์ต่อขอบแนวนอน
    q = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); am = 0.5; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for i in range(oc):
        gx, gy = fx * 2 ** i, fy * 2 ** i; g = q.random((gy + 3, gx)).astype(np.float32); X = xx / w * gx; Y = yy / h * gy; x0 = X.astype(int); y0 = Y.astype(int); u = X - x0; v = Y - y0; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v)
        a = g[y0, x0 % gx] * (1 - u) + g[y0, (x0 + 1) % gx] * u; b = g[y0 + 1, x0 % gx] * (1 - u) + g[y0 + 1, (x0 + 1) % gx] * u; o += am * (a * (1 - v) + b * v); am *= 0.5
    return o / (1 - 0.5 ** oc)
lat = (np.mgrid[0:H, 0:W][0] + 0.5) / H * 70 - 35; lon = (np.mgrid[0:H, 0:W][1] + 0.5) / W * 360 - 180
wv = (fbm(W, H, 4, 2, 5, 1) - 0.5) * 14; L = lat + wv * 0.55 + 2.5 * np.sin(np.radians(lon * 2 + 40))
core = np.exp(-(lon / 52) ** 2); wd = 7.0 + 7.5 * core; band = np.exp(-(L / wd) ** 2); halo = np.exp(-(L / (wd * 2.1)) ** 2)
n1, n2, n3 = fbm(W, H, 14, 4, 6, 2), fbm(W, H, 28, 8, 6, 3), fbm(W, H, 60, 16, 5, 4)
cl = np.clip((n1 - 0.32) * 2.2, 0, 1.6) * (0.55 + 0.9 * n2)
dust = np.exp(-((L + 1.4 * np.sin(np.radians(lon * 3)) + (n2 - 0.5) * 16) / (2.6 + 3.2 * core)) ** 2); dust = np.clip(dust * (0.35 + 1.9 * np.clip(n1 * 0.45 + n3 * 0.75 - 0.34, 0, 1)) * 1.12, 0, 1); fil = np.clip((n3 * 0.6 + n2 * 0.5 - 0.50) * 2.6, 0, 1) * np.exp(-(L / (wd * 0.85)) ** 2)
lum = (band * cl * (0.62 + 0.75 * core) + halo * 0.16 * (0.6 + n1)) * (1 - 0.86 * dust) * (1 - 0.45 * fil)
c0, c1, c2 = np.array([0.50, 0.62, 1.0]), np.array([1.0, 0.80, 0.62]), np.array([0.90, 0.42, 0.78]); mixk = np.clip(core * np.exp(-(L / (wd * 0.8)) ** 2) * 1.15, 0, 1)[..., None]
col = lum[..., None] * (c0 * (1 - mixk) + c1 * mixk); neb = np.zeros((H, W, 3), np.float32)
for i in range(26):      # เนบิวลาชมพู ฟ้าคราม
    x, y, s = r.uniform(0, W), H / 2 + r.normal(0, 30), r.uniform(7, 26); dx = (np.arange(W) - x + W / 2) % W - W / 2; g = np.exp(-((dx[None] / s) ** 2 + ((np.arange(H)[:, None] - y) / (s * r.uniform(0.5, 1.0))) ** 2)) * np.clip(n3 * 1.6 - 0.2, 0, 1.4); neb += g[..., None] * (np.array([1.0, 0.30, 0.55]) if r.random() < 0.65 else np.array([0.28, 0.62, 1.0])) * r.uniform(0.10, 0.34)
col += neb * (0.4 + 0.6 * band[..., None])
st = np.zeros((H, W), np.float32); n = 90000; sx = r.uniform(0, W, n).astype(int); sy = np.clip(H / 2 + r.normal(0, 1, n) * H * 0.13, 0, H - 1).astype(int); np.add.at(st, (sy, sx), r.random(n) ** 7 * 1.2); st *= (0.25 + cl * band) * (1 - 0.8 * dust); col += (G(st, 0.55) * 1.9)[..., None] * np.array([0.92, 0.95, 1.0]); e = np.clip((35 - np.abs(lat)) / 12, 0, 1)[..., None]; col *= e * e * (3 - 2 * e)
im = np.zeros((768, W, 3), np.float32); im[:H] = np.clip(col * 0.95, 0, 1) ** 0.62
# ดวงจันทร์: ทะเลมืด หลุมอุกกาบาต รัศมีเศษหิน
S = 512; y, x = np.mgrid[0:S, 0:S]; x = (x + 0.5) / S * 2 - 1; y = (y + 0.5) / S * 2 - 1; hgt = (fbm(S, S, 6, 6, 6, 21) - 0.5) * 0.05; alb = np.ones((S, S), np.float32) * 0.93 + (fbm(S, S, 5, 5, 6, 77) - 0.5) * 0.16
for cx, cy, cr, k in [(-0.34, -0.36, 0.30, 0.26), (0.20, -0.36, 0.22, 0.25), (0.34, -0.06, 0.22, 0.24), (-0.52, 0.04, 0.34, 0.22), (-0.16, 0.12, 0.17, 0.16), (0.60, -0.22, 0.12, 0.26), (0.56, 0.14, 0.15, 0.20), (-0.30, 0.42, 0.18, 0.18)]:
    d = np.hypot(x - cx, (y - cy) * 1.1) / cr + (fbm(S, S, 9, 9, 5, int(abs(cx) * 997)) - 0.5) * 1.1; alb -= k * 1.25 * (1 - np.clip((d - 0.72) / 0.45, 0, 1))
for i in range(300):
    cr = 0.006 + 0.060 * r.random() ** 7; cx, cy = r.uniform(-1, 1, 2); d = np.hypot(x - cx, y - cy) / cr; hgt += cr * 0.34 * (np.exp(-((d - 1) / 0.22) ** 2) * 0.7 - np.clip(1 - d * d, 0, 1) * 0.75); alb += 0.05 * np.exp(-(d / 1.3) ** 2) * (cr > 0.012)
for cx, cy, rr in [(-0.10, 0.74, 0.9), (-0.33, 0.08, 0.36), (-0.62, -0.12, 0.26)]:      # หลุมใหญ่มีรัศมีสว่าง
    a = np.arctan2(y - cy, x - cx); d = np.hypot(x - cx, y - cy); ray = np.zeros_like(a)
    for k in range(17): ray += np.exp(-((np.angle(np.exp(1j * (a - r.uniform(-np.pi, np.pi))))) / r.uniform(0.02, 0.07)) ** 2) * r.uniform(0.3, 1)
    alb += 0.16 * np.clip(ray, 0, 1.3) * np.exp(-d / (rr * 0.42)) + 0.22 * np.exp(-(d / 0.05) ** 2)
gy, gx = np.gradient(G(hgt, 0.8), 2 / S); sh = 1 + np.clip(gx * 0.62 + gy * 0.45, -0.5, 0.5) * 0.9; z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1)); m = np.clip(alb * sh * (0.80 + 0.20 * z), 0, 1); m = np.asarray(Image.fromarray(m.astype(np.float32)).resize((256, 256), Image.LANCZOS)); im[512:768, :256] = m[..., None]
Image.fromarray((np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f'{D}/night.webp', quality=80, method=6); Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(f'{D}/night.png'); print(os.path.getsize(f'{D}/night.webp'))
