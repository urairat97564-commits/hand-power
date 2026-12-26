# สัดส่วนมือของตัวละครทั้ง 5 (ซม. · x ลบ = ฝั่งนิ้วโป้ง · y = ข้อมือ → ปลายนิ้ว · z บวก = ฝ่ามือ)
import numpy as np
A_ = lambda *a: np.array(a, float)
def nz(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
gs = lambda x, w: np.exp(-(np.asarray(x) / w) ** 2)
# นิ้วยาว หนา ข้อปูด อวบ เล็บยาว
CH = [dict(fl=.88, tk=1.14, jt=0, soft=1., nl=0.), dict(fl=1., tk=1.04, jt=.05, soft=.35, nl=0.), dict(fl=1.08, tk=.86, jt=0, soft=.35, nl=.42), dict(fl=1.06, tk=.93, jt=.20, soft=0, nl=.06), dict(fl=1.02, tk=.90, jt=.22, soft=0, nl=.8)]
FG = [[-3.00, 7.70, 4.90, 2.90, 2.35, 1., -.105], [-1.00, 8.35, 5.35, 3.25, 2.50, 1.04, -.025], [1.00, 7.95, 5.05, 3.00, 2.40, .98, .062], [2.88, 6.85, 4.10, 2.20, 2.05, .86, .165]]
class Digit: pass
class Hand:
    def __init__(h, c):
        k = CH[c]; h.c = c; h.k = k; h.W = .55 + .45 * k['tk']; h.D = []
        for x, y, l0, l1, l2, q, sp in FG:
            f = Digit(); f.th = False; f.A = A_(x * h.W, y, -.15); f.L = [(l0 - .6) * k['fl'] + .6, l1 * k['fl'], l2 * k['fl']]; f.k = q; f.sp = sp
            f.d = [A_(np.sin(sp), np.cos(sp), 0)] * 3; f.b = [A_(0, 0, -1)] * 3; t = q * k['tk']; f.r = [1.0 * t, .875 * t, .765 * t, (.60 + .05 * k['soft']) * q * (.35 + .65 * k['tk'])]; h.D.append(f)
        f = Digit(); f.th = True; f.k = 1; f.A = A_(-1.75 * h.W, 1.5, .5); f.d = [nz(A_(-.62, .68, .38)), nz(A_(-.47, .86, .20)), nz(A_(-.37, .92, .09))]; f.L = [4.5, 3.2 * k['fl'], 2.7 * k['fl']]; t = .3 + .7 * k['tk']; f.r = [1.40 * t, 1.12 * t, .97 * t, .72 * t]
        f.b = [nz(b - d * (b @ d)) for b, d in zip([A_(-.72, -.1, -.66), A_(-.76, 0, -.52), A_(-.78, 0, -.48)], f.d)]; h.D.append(f)
        for f in h.D:
            f.u = [nz(np.cross(b, d)) for b, d in zip(f.b, f.d)]; f.J = [f.A]; f.sJ = [0, f.L[0], f.L[0] + f.L[1], sum(f.L)]
            for d, l in zip(f.d, f.L): f.J.append(f.J[-1] + d * l)
            f.hw = [1.6 if f.th else 1.0 * f.r[0], .92 * f.r[1], .90 * f.r[2]]      # ครึ่งช่วงที่งอของแต่ละข้อ
            f.S = np.concatenate([f.sJ[j] + f.hw[j] * np.linspace(-1, 1, 5) for j in range(3)])      # จุดกระดูกย่อย 15 จุดต่อนิ้ว
    def seg(h, f, s): return (0 if s < f.sJ[1] else 1 if s < f.sJ[2] else 2)
    def at(h, f, s):      # จุดบนแกนนิ้ว + แกน d u b (โค้งนุ่มตรงข้อ)
        i = h.seg(f, s); p = f.J[i] + f.d[i] * (s - f.sJ[i]); d = f.d[0]; b = f.b[0]
        for j in (1, 2): t = ss(f.sJ[j] - .9, f.sJ[j] + .9, s); d = d + (f.d[j] - d) * t; b = b + (f.b[j] - b) * t
        d = nz(d); b = nz(b - d * (b @ d)); return p, d, nz(np.cross(b, d)), b
    def rad(h, f, s): return float(np.interp(s, f.sJ, f.r))
    def loc(h, f, P):      # จุดในฉาก → s u v ของนิ้ว (เวกเตอร์ทั้งชุด)
        best = np.full(len(P), 1e9); S = np.zeros(len(P)); X = np.zeros(len(P)); Z = np.zeros(len(P))
        for i in range(3):
            q = P - f.J[i]; t = q @ f.d[i]; tc = np.clip(t, -9 if i == 0 else 0, 9 if i == 2 else f.L[i]); e = np.linalg.norm(q - tc[:, None] * f.d[i], axis=1); m = e < best
            best[m] = e[m]; S[m] = f.sJ[i] + t[m]; X[m] = (q @ f.u[i])[m]; Z[m] = (q @ f.b[i])[m]
        return S, X, Z, best
