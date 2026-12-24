# รวมภาพพืช/ต้นไม้/ภูเขา → WebP สองขนาด (คอม / มือถือ) · python3 pack_art.py leaf|tree|pano [prefix W]
import sys, os, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, uniform_filter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', '')
def rd(f, w, h, c=8): return np.fromfile(f, np.float32).reshape(h, w, c)
def bleed(rgb, a, it=7):      # เติมสีใต้ส่วนใส กันขอบดำ/ขาวตอนย่อภาพ
    out = rgb * a; w = a.copy(); acc = out.copy(); aw = w.copy(); s = 1.0
    for i in range(it):
        s = 2.0 ** i; g = np.stack([gaussian_filter(out[..., k], s, mode='nearest') for k in range(3)], -1); gw = gaussian_filter(w[..., 0], s, mode='nearest')[..., None]; m = aw < 0.02; f = g / np.maximum(gw, 1e-7); ok = m & (gw > 1e-4); acc = np.where(ok, f, acc); aw = np.where(ok, 1, aw)
    c = np.where(a > 0.02, rgb, acc); return c
def down(x): return (x[::2, ::2] + x[1::2, ::2] + x[::2, 1::2] + x[1::2, 1::2]) / 4
def halve(rgb, a): A = down(a); return down(rgb * np.maximum(a, 1e-4)) / np.maximum(down(np.maximum(a, 1e-4)), 1e-5), A
def save(name, rgb, a=None, q=82, aq=90, ex=False): 
    x = np.clip(rgb, 0, 1); x = np.concatenate([x, np.clip(a, 0, 1)], -1) if a is not None else x; im = Image.fromarray((x * 255 + 0.5).astype(np.uint8), 'RGBA' if a is not None else 'RGB'); im.save(OUT + name, 'WEBP', quality=q, alpha_quality=aq, method=6, exact=ex); print(name, im.size, os.path.getsize(OUT + name))
if sys.argv[1] == 'leaf':
    CELL = ['cl_oak', 'sprig0', 'fl_daisy', 'cl_small', 'cl_birch', 'cl_cherry', 'sprig1', 'sprig2', 'fern', 'fl_pink', 'fl_red', 'fl_lav', 'fl_bell', 'fl_yel', 'fl_grass', 'cl_maple']; N = 512; R = np.zeros((N * 4, N * 4, 3), np.float32); A = np.zeros((N * 4, N * 4, 1), np.float32)
    for i, k in enumerate(CELL):
        d = rd(f'b_{k}.raw', N, N); a = d[..., 3:4].copy(); ao = d[..., 7:8]; n = d[..., 4:7]; nl = np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6); up = n[..., 1:2] / nl; nz = n[..., 2:3] / nl; fl = k.startswith('fl_'); lit = (0.30 + 0.78 * ao) * (1 + 0.16 * up) if fl else (0.26 + 0.84 * ao) * (1 + 0.12 * up); c = np.clip(d[..., :3] * lit, 0, 1) ** 0.62; e = 3; m = np.zeros((N, N, 1)); m[e:-e, e:-e] = 1; 
        if fl: m[N - e:, :] = 1      # โคนกอชิดขอบล่าง
        a = a * m; c = bleed(c, a); x, y = (i & 3) * N, (i >> 2) * N; R[y:y + N, x:x + N] = c; A[y:y + N, x:x + N] = a
    save('leaf.webp', R, A, 84, 92, True); r, a = halve(R, A); save('leaf_s.webp', r, a, 82, 90, True)
if sys.argv[1] == 'tree':
    TW = [('oak1', 0, 0, 512), ('oak2', 512, 0, 512), ('birch', 1024, 0, 512), ('maple', 1536, 0, 512), ('cherry', 0, 512, 512), ('sA1', 512, 512, 256), ('sA2', 768, 512, 256), ('sB1', 1024, 512, 256), ('sB2', 1280, 512, 256), ('sC1', 1536, 512, 256), ('sC2', 1792, 512, 256)]; R = np.zeros((1024, 2048, 3), np.float32); A = np.zeros((1024, 2048, 1), np.float32); B = np.zeros((1024, 2048, 3), np.float32); B[..., :2] = 0.5; B[..., 2] = 0.5
    for k, x, y, w in TW:
        d = rd(f'tr_{k}.raw', w, 512); a = d[..., 3:4].copy(); a[:, :3] = 0; a[:, -3:] = 0; a[:3] = 0; c = np.clip(d[..., :3], 0, 1) ** 0.5; n = d[..., 4:7]; n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6); b = np.concatenate([n[..., :2] * 0.5 + 0.5, d[..., 7:8]], -1); R[y:y + 512, x:x + w] = bleed(c, a); B[y:y + 512, x:x + w] = bleed(b, a); A[y:y + 512, x:x + w] = a
    save('tree.webp', R, A, 84, 92, True); save('treen.webp', B, None, 84); r, a = halve(R, A); save('tree_s.webp', r, a, 82, 90, True); save('treen_s.webp', down(B), None, 82)
if sys.argv[1] == 'pano':
    p, HW = sys.argv[2], int(sys.argv[3]); W = HW * 2; H = [384, 288, 224]; rows = []; rb = []
    for L in range(3):
        a = rd(f'{p}_{L}_a.f32', W, H[L], 4); b = rd(f'{p}_{L}_b.f32', W, H[L], 4); al = a[..., 3:4].copy(); al[0] = 0; c = np.clip(a[..., :3], 0, 1) ** 0.5; l = np.clip(b[..., :3] / 1.25, 0, 1) ** 0.5; r = np.clip((b[..., 3:4] - 120) / 640, 0, 1); c = bleed(c, al, 5); l = bleed(l, al, 5); r = bleed(np.repeat(r, 3, -1), al, 5)[..., :1]
        for h in range(2): rows.append(np.concatenate([c, al], -1)[:, h * HW:(h + 1) * HW]); rb.append(np.concatenate([l, r], -1)[:, h * HW:(h + 1) * HW])
    R = np.concatenate(rows); B = np.concatenate(rb); pad = 2048 * HW // 4096 - R.shape[0] if HW == 4096 else 0
    if pad > 0: R = np.concatenate([R, np.zeros((pad, HW, 4), np.float32)]); B = np.concatenate([B, np.zeros((pad, HW, 4), np.float32)])
    print(R.shape); q = int(sys.argv[4]) if len(sys.argv) > 4 else 80; save('pano.webp', R[..., :3], R[..., 3:], q, 88, True); save('panol.webp', B[..., :3], None, q - 6); im = B[..., 3:]; d2 = down(im); save('panor.webp', np.repeat(d2, 3, -1), None, 70)
    r, a = halve(R[..., :3], R[..., 3:]); save('pano_s.webp', r, a, q - 2, 86, True); save('panol_s.webp', down(B[..., :3]), None, q - 8)

if sys.argv[1] == 'castle':
    p, S = sys.argv[2], int(sys.argv[3]); a = rd(p + '_a.f32', S, S, 4); b = rd(p + '_b.f32', S, S, 4); al = a[..., 3:4].copy(); al[:2] = 0; al[-1:] = 0; al[:, :2] = 0; al[:, -2:] = 0; c = bleed(np.clip(a[..., :3], 0, 1) ** 0.5, al, 6); l = bleed(np.clip(b[..., :3] / 1.25, 0, 1) ** 0.5, al, 6); e = 1 - np.clip(b[..., 3:4], 0, 1) * 0.94
    save('castle.webp', c, al, 84, 92, True); save('castlel.webp', l, e, 78, 95, True); r, A = halve(c, al); save('castle_s.webp', r, A, 82, 90, True); save('castlel_s.webp', down(l), down(e), 76, 92, True)
