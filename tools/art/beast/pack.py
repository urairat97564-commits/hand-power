# รวมสัตว์ทุกตัวเป็นไฟล์เดียว: art/beast.bin (โมเดล 2 ระดับ + ท่า) และ art/beast.webp (ภาพขนรวม)
import numpy as np, json, struct, gzip, sys, os
from PIL import Image
OUT = sys.argv[1]; NM = ['dog', 'hound', 'cat', 'deer', 'sheep', 'rabbit', 'bird', 'duck', 'hen']; FUR = dict(dog=.024, hound=.034, cat=.015, deer=.012, sheep=.030, rabbit=.016, bird=.0035, duck=.007, hen=.010); HT = dict(dog=.40, hound=.49, cat=.265, deer=.90, sheep=.56, rabbit=.115, bird=.062, duck=.15, hen=.205)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
J, B, T = [], [], []; off = 0
def put(a):
    global off; b = a.tobytes(); r = off; B.append(b); off += len(b); p = -off % 4; B.append(b'\0' * p); off += p; return r
def lay(n, h):      # มุมแนวขนบนผิว (ฐานเดียวกับในเชดเดอร์)
    if h is None: return 0
    n = n / np.linalg.norm(n, axis=1, keepdims=True); d = np.c_[h[:, 0], -h[:, 2], h[:, 1]]; ref = np.where(np.abs(n[:, 1:2]) < .9, np.array([[0, 1., 0]]), np.array([[1., 0, 0]])); t = np.cross(n, ref); t /= np.linalg.norm(t, axis=1, keepdims=True); b = np.cross(n, t); return np.round(np.arctan2((d * b).sum(1), (d * t).sum(1)) / np.pi * 127)
def short(nm, g, w):      # ขนสั้นที่หน้าและปลายขา
    k = np.array([.7 if n in ('head', 'jaw') else .7 if n[:2] in ('fa', 'pa', 'sh', 'hk') else .8 if n[:3] == 'ear' else 1. for n in nm]); return (k[g] * w).sum(1)

for k in NM:
    Z = np.load(f'o/{k}.npz', allow_pickle=True); C = np.load(f'o/{k}_clips.npz'); nm = [str(x) for x in Z['names']]; m = dict(n=k, nb=len(nm), par=Z['par'].tolist(), h=put(Z['head'].astype('<f4')), g=[], c={}, ht=HT[k], coats=[], fur=FUR[k], names=nm); bb = np.abs(Z['v0'][:, :3]).max(0); m['b'] = [float(x) for x in Z['v0'][:, :3].min(0)] + [float(x) for x in Z['v0'][:, :3].max(0)]
    for l in (0, 1):
        v, g, w, f = Z[f'v{l}'], Z[f'g{l}'], Z[f'w{l}'], Z[f'f{l}']; P = v[:, :3]; X = np.c_[np.abs(P[:, 0]), P[:, 1:]]; W = np.zeros((len(v), len(nm))); np.add.at(W, (np.arange(len(v))[:, None].repeat(4, 1), g), w); wt = lambda *n: sum(W[:, nm.index(q)] for q in n if q in nm); hd = Z['tail'][nm.index('head')]; F = np.ones(len(v)); hz = HT[k]
        EY = Z['eye'][0]
        F *= ss(1.25, 2.6, np.linalg.norm(X - np.array(EY[:3]), axis=1) / EY[3]); F *= ss(.5, 2.2, np.linalg.norm(P - hd, axis=1) / (EY[3] * 1.4)); mz = wt('head', 'jaw'); F *= 1 - .55 * mz; F *= 1 - .75 * wt('earL', 'earR')
        if len(nm) > 20: F *= .25 + .75 * ss(.05, .45, P[:, 2] / hz); F *= 1 + .5 * wt('tail1', 'tail2') * (k != 'cat')
        else: F *= wt('body', 'neck', 'head') * ss(.35, .5, P[:, 2] / hz)
        if k == 'deer': F *= (P[:, 2] < 1.36) | (wt('earL', 'earR') > .3)
        if k in ('deer', 'sheep'): F *= ss(.085, .13, P[:, 2] / hz)
        if k == 'sheep': F *= .1 + .9 * np.maximum(ss(.30, .36, P[:, 2]) * ss(.40, .36, P[:, 1]), ss(.765, .785, P[:, 2]))
        # แกนเกม: x เท่าเดิม, y ลง = -z, z = y
        G = np.c_[v[:, 0], -v[:, 2], v[:, 1]]; N = np.c_[v[:, 3], -v[:, 5], v[:, 4]]; s = float(np.abs(G).max()); w8 = np.round(w * 255).astype(int); w8[:, 0] += 255 - w8.sum(1); u = np.clip(np.round(v[:, 6:8] * 65535), 0, 65535).astype('<u2')
        D = np.zeros(len(v), dtype=[('p', '<i2', 3), ('f', '<u2'), ('n', 'i1', 4), ('u', '<u2', 2), ('g', 'u1', 4), ('w', 'u1', 4)]); D['p'] = np.round(G / s * 32767); D['f'] = np.clip((Z[f'h{l}'][:, 3] if 'own' in Z.files and int(Z['own']) else F * short(nm, g, w)), 0, 1.6) / 1.6 * 32767; D['n'][:, :3] = np.round(N * 127); D['u'] = u; D['g'] = g; D['w'] = w8; D['n'][:, 3] = lay(D['n'][:, :3] / 127., Z.get(f'h{l}')); f = f[:, ::-1]; m['g'].append([len(v), f.size, s, put(D), put(f.astype('<u2').ravel())])
    for c in C.files:
        if c.endswith('_r') or c.endswith('_m'): continue
        q, r, (du, st, lp) = C[c], C[c + '_r'], C[c + '_m']; q = q / np.linalg.norm(q, axis=2, keepdims=True); m['c'][c] = [len(q), round(float(du), 3), round(float(st), 4), int(lp), put(np.round(q * 32767).astype('<i2')), put(r.astype('<f4'))]
    for t in Z['tex']: m['coats'].append(len(T)); T.append(t)
    J.append(m)
# ภาพรวม 2048×2048: ตัวใหญ่ 512 (นก 256)
A = None; R = []; x = y = 0; big = [i for i, t in enumerate(T) if len(t) > 256]; small = [i for i, t in enumerate(T) if len(t) <= 256]; at = {}
for j, i in enumerate(big): at[i] = (j % 4 * 512, j // 4 * 512, 512)
b0 = len(big)
if b0 * 1 + (len(small) + 3) // 4 > 16: print('OVER', b0, len(small)); 
SZ = 512
H = ((b0 * 4 + len(small)) + 15) // 16
A = Image.new('RGB', (2048, 512 * H))
for j, i in enumerate(small): c = b0 * 4 + j; cell = c // 4; at[i] = (cell % 4 * 512 + c % 2 * 256, cell // 4 * 512 + c % 4 // 2 * 256, 256)
for i, (X, Y, s) in at.items(): A.paste(Image.fromarray(T[i]), (X, Y))
for m in J: m['coats'] = [[v / d for v, d in zip((at[i][0], at[i][1], at[i][2], at[i][2]), (2048, A.height, 2048, A.height))] for i in m['coats']]
A.save(f'{OUT}/beast.webp', quality=86, method=6); A.resize((1024, A.height // 2), Image.LANCZOS).save(f'{OUT}/beast_s.webp', quality=84, method=6)
js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); raw = struct.pack('<4sI', b'ANI1', len(js)) + js + b''.join(B); open(f'{OUT}/beast.bin', 'wb').write(gzip.compress(raw, 9, mtime=0)); print('atlas', A.size, 'raw', len(raw), {f: os.path.getsize(f'{OUT}/{f}') for f in ('beast.bin', 'beast.webp', 'beast_s.webp')})
