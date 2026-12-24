# โลโก้ "พลังมือ" ทองสลักสามมิติ: ตัวหนังสือ (ฟอนต์ Charm) → ระยะจากขอบ → สันนูน → แสงสะท้อนบนทอง + กรอบเคลือบสีคราม + ลายก้านขด
# ใช้: python3 logo.py <Charm-Bold.ttf> <out.webp> [crystal=0|1]
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
F, OUT = sys.argv[1], sys.argv[2]; CR = len(sys.argv) > 3 and sys.argv[3] == '1'
W, H, OY = 2800, 1610, 368      # OY = ตำแหน่งบรรทัดตัวอักษร
ft = ImageFont.truetype(F, 1800)      # วาดหน้ากากที่ 2 เท่า ขอบจะได้เรียบ
def glyphs():
    im = Image.new('L', (W * 2, H * 2), 0); d = ImageDraw.Draw(im)
    x = 0; parts = [('พ', 0), ('ล', -68), ('ง', -92), ('ม', -116), ('อ', -80)]; adv = []
    for s, k in parts: x += k; adv.append(x); x += d.textlength(s, font=ft)
    b0 = d.textbbox((0, 0), 'พ', font=ft)[0]; x0 = W - x / 2 - b0 / 2 - 12; y0 = (OY - 160) * 2
    for (s, _), a in zip(parts, adv): d.text((x0 + a, y0), s, font=ft, fill=255)
    # สระบน: ย่อและขยับเองให้โค้งรับกับตัวอักษร
    def mark(c, m, a, k, dx, dy):
        A = Image.new('L', im.size, 0); ImageDraw.Draw(A).text((x0 + a, y0), c + m, font=ft, fill=255); B = Image.new('L', im.size, 0); ImageDraw.Draw(B).text((x0 + a, y0), c, font=ft, fill=255)
        M = Image.fromarray(np.clip(np.asarray(A, np.int16) - np.asarray(B, np.int16), 0, 255).astype(np.uint8)); bb = M.getbbox(); G = M.crop(bb); G = G.resize((int(G.width * k), int(G.height * k)), Image.LANCZOS)
        im.paste(255, (int(bb[0] + dx * 2), int(bb[3] - G.height + dy * 2)), G)
    mark('ล', 'ั', adv[1], .80, 22, 16); mark('ม', 'ื', adv[3], .94, 10, 12)
    return np.asarray(im, np.float32) / 255
def curve(pts, n=400):      # Catmull-Rom ผ่านทุกจุด
    P = np.array(pts, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    m = len(P) - 3
    for i in range(m):
        t = np.linspace(0, 1, n // m, endpoint=False)[:, None]; a, b, c, d = P[i:i + 4]
        o.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(o + [P[-2][None]])
def spiral(p, ang, r, turns, sg):      # ก้านขดม้วนเข้า
    n = 260; o = []; x, y = p
    for i in range(n):
        t = i / n; rr = r * (1 - 0.86 * t) ; ds = abs(turns) * 2 * np.pi * rr / n; o.append((x, y)); x += np.cos(ang) * ds; y += np.sin(ang) * ds; ang += sg * ds / rr
    return np.array(o)
def ink(d, pts, w0, w1, bulb=0):
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        t = i / (n - 1); w = (w0 + (w1 - w0) * t) / 2; d.ellipse((x - w, y - w, x + w, y + w), fill=255)
    if bulb: x, y = pts[-1]; d.ellipse((x - bulb, y - bulb, x + bulb, y + bulb), fill=255)
def orn():
    K = 2; im = Image.new('L', (W * K, H * K), 0); d0 = ImageDraw.Draw(im); cx, cy = W / 2, OY + 1006
    class D:
        ellipse = staticmethod(lambda b, fill: d0.ellipse([v * K for v in b], fill=fill)); polygon = staticmethod(lambda p, fill: d0.polygon([(x * K, y * K) for x, y in p], fill=fill))
    d = D
    for s in (1, -1):
        M = lambda P: np.array([(cx + s * x, cy + y) for x, y in P])
        st = curve([(74, 0), (250, 10), (430, -14), (640, 8), (860, -6), (1080, 0)]); ink(d, M(st), 17, 3)
        ink(d, M(spiral((190, 6), -0.25, 78, 1.15, -1)), 14, 7, 11)
        ink(d, M(spiral((330, 0), 0.35, 62, 1.15, 1)), 13, 7, 10)
        ink(d, M(spiral((540, -4), -0.35, 58, 1.15, -1)), 12, 6, 9)
        ink(d, M(spiral((690, 6), 0.3, 44, 1.1, 1)), 10, 5, 8)
        for (x, y, a, L) in ((150, -4, -2.5, 60), (456, -12, -0.9, 62), (620, 6, 0.9, 50), (800, 0, -0.8, 44)):
            q = np.linspace(0, 1, 40); P = np.stack([x + np.cos(a) * L * q, y + np.sin(a) * L * q + 10 * np.sin(q * 3)], 1)
            for (px, py), t in zip(M(P), q): w = 9 * np.sin(np.pi * min(1, t * 1.02 + 0.02)) + 1; d.ellipse((px - w, py - w, px + w, py + w), fill=255)
        x, y = cx + s * 1112, cy; d.polygon([(x - 26, y), (x, y - 15), (x + 26, y), (x, y + 15)], fill=255)
    d.polygon([(cx - 92, cy), (cx, cy - 78), (cx + 92, cy), (cx, cy + 78)], fill=255); d.polygon([(cx - 56, cy), (cx, cy - 46), (cx + 56, cy), (cx, cy + 46)], fill=0)
    return np.asarray(im, np.float32) / 255
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def ramp(L, S):      # ความสว่าง → สี
    k = [s[0] for s in S]; return np.stack([np.interp(L, k, [s[1][c] for s in S]) for c in range(3)], -1)
GOLD = [(0, (.10, .035, .02)), (.18, (.30, .13, .035)), (.42, (.72, .42, .10)), (.68, (.97, .74, .27)), (.88, (1, .93, .62)), (1.15, (1, 1, .93))]
def shade(h, S, tilt=1.0, seed=0):      # S = None: คืนค่าความสว่างอย่างเดียว
    gy, gx = np.gradient(h); nx, ny = -gx * tilt, gy * tilt; q = 1 / np.sqrt(nx * nx + ny * ny + 1); nx, ny, nz = nx * q, ny * q, q
    rx, ry, rz = 2 * nz * nx, 2 * nz * ny, 2 * nz * nz - 1
    L = 0.30 + 0.20 * sm(-1, -0.2, -ry) * (ry < 0) + 0.62 * sm(-0.02, 0.16, ry) - 0.34 * sm(0.2, 0.75, ry) - 0.24 * sm(-0.5, -0.05, ry) * (1 - sm(-0.05, 0.05, ry))
    L += 0.75 * np.exp(-(((rx + 0.42) / 0.30) ** 2 + ((ry - 0.62) / 0.24) ** 2)) + 0.28 * np.exp(-(((rx - 0.7) / 0.22) ** 2 + ((ry + 0.35) / 0.3) ** 2))
    L = np.clip(L, 0, 1.15); return (ramp(L, S) if S else L), nx, ny, nz
def build(mask, wide, rim, gro, slope):
    inn = ndi.distance_transform_edt(mask > .5) - .5; out = ndi.distance_transform_edt(mask <= .5) - .5; sd = np.where(mask > .5, inn, -out).astype(np.float32) / 2
    sd = sd.reshape(H, 2, W, 2).mean((1, 3)); return ndi.gaussian_filter(sd, wide)
txt = glyphs(); T = (ndi.gaussian_filter(txt, 5) > .36).astype(np.float32); O = (ndi.gaussian_filter(orn(), 2.4) > .45).astype(np.float32)
sd = build(T, 2.0, 0, 0, 0); so = build(O, 1.2, 0, 0, 0)
img = np.zeros((H, W, 3)); al = np.zeros((H, W))
def over(c, a):
    global img, al
    a = np.clip(a, 0, 1); n = a + al * (1 - a); img = np.where(n[..., None] > 1e-5, (np.broadcast_to(c, img.shape) * a[..., None] + img * (al * (1 - a))[..., None]) / np.maximum(n, 1e-5)[..., None], img); al = n
yy = (np.arange(H)[:, None] - OY + 330) / 1500 * np.ones((1, W)); rng = np.random.default_rng(3)
# 1 แสงฟุ้งด้านหลัง
base = np.maximum(ndi.distance_transform_edt(sd < -40) == 0, ndi.distance_transform_edt(so < -10) == 0).astype(np.float32)
g1 = ndi.gaussian_filter(base, 46); g2 = ndi.gaussian_filter(base, 16); over(np.array((.03, .015, .10)), g1 * .62); over(np.array((.02, .01, .07)), g2 * .55)
# 2 แผ่นรองเคลือบสีคราม + เส้นทองรอบนอก
def plate(s, w, rw):
    R = w + rw; over(np.array((.035, .015, .07)), sm(-R - 7, -R - 4, s))
    rim = np.clip(1 - np.abs((s + w + rw / 2) / (rw / 2)), 0, 1); h = ndi.gaussian_filter(np.sqrt(np.clip(1 - (1 - rim) ** 2, 0, 1)) * rw * .5, .8); c, *_ = shade(h, GOLD, 1.0); over(c, sm(-R - 1, -R + 1, s))
    d = np.clip((s + w) / w, 0, 1); en = np.array((.055, .03, .16)) * (1 + 1.1 * (1 - d))[..., None] + np.array((.10, .06, .34)) * (np.exp(-((yy - .30) / .25) ** 2) * .55 * (1 - d))[..., None]; over(en, sm(-w - .5, -w + 1.5, s))
plate(sd, 24, 9); plate(so, 7, 0.01)
# 3 ตัวอักษร: ขอบทองมน → ร่อง → สันสิ่ว
r1, r2 = 9, 15; hr = np.where(sd < r1, np.sqrt(np.clip(1 - (1 - np.clip(sd, 0, r1) / (r1 * .5)) ** 2, 0, 1)) * r1 * .55, 0); inner = np.clip(sd - r2, 0, None); hi = inner * .80
hf = ndi.gaussian_filter(hr, .9) + ndi.gaussian_filter(hi, 1.6) + ndi.gaussian_filter(rng.normal(0, 1, (H, W)), (1.2, 3.5)) * .10 * (sd > r2)
cr, *_ = shade(ndi.gaussian_filter(hr, .8), GOLD); ci, nx, ny, nz = shade(ndi.gaussian_filter(hi, 1.5) + ndi.gaussian_filter(rng.normal(0, 1, (H, W)), (1.0, 5)) * .22, None if CR else GOLD, 1.0)
top = 1.10 - .34 * sm(.28, .86, yy); ci = np.clip(ci * top, 0, 1.15) / 1.15 if CR else np.clip(ci * top[..., None], 0, 1)
if not CR: ci = ci * (1 - .22 * sm(.45, .85, yy))[..., None] ** np.array((.4, 1.1, 1.8))
over(np.array((.11, .04, .03)), sm(-1.2, .8, sd)); over(cr, sm(-.8, 1.2, sd) * (1 - sm(r1 - .6, r1 + 1.2, sd)) + 0); FA = sm(r2 - 1, r2 + 1.2, sd); FC = ci
if not CR: over(ci, FA)
else: over(np.array((.03, .02, .08)), FA)
ho = ndi.gaussian_filter(np.sqrt(np.clip(1 - (1 - np.clip(so, 0, 9) / 9) ** 2, 0, 1)) * 9 * .8, 1.1); co, *_ = shade(ho, GOLD); over(co, sm(-.8, 1.2, so))
# 4 ประกายแสงบนสันตัวอักษร

def save(rgb, a, out, w, q):      # ย่อแบบคูณอัลฟา กันขอบขาว
    rgb, a = rgb[:, X0:W - X0], a[:, X0:W - X0]; f = np.dstack([np.clip(rgb, 0, 1) * a[..., None], a]).astype(np.float32); h = round(H * w / (W - 2 * X0)); f = np.dstack([np.asarray(Image.fromarray(f[..., c]).resize((w, h), Image.LANCZOS)) for c in range(4)]); a = np.clip(f[..., 3:], 0, 1)
    f[..., :3] = np.where(a > 2e-3, f[..., :3] / np.maximum(a, 2e-3), 0); f[..., 3:] = a; o = Image.fromarray((np.clip(f, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA'); print(out, o.size, o.getchannel('A').point(lambda v: 255 if v > 3 else 0).getbbox()); o.save(out, quality=q, method=6, alpha_quality=90)
SW, X0 = 920, 160; save(img, al, OUT, SW, 82)
if CR: save(np.repeat(FC[..., None], 3, 2), FA, OUT.replace('.webp', 'f.webp'), SW, 80)      # ผลึก: เก็บแค่ความสว่าง สีใส่ในเกมตามธาตุ
