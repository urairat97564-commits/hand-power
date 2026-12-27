# ตัดหน้าที่ซ้อนระนาบเดียวกัน (กะพริบ): ผิวที่ถูกบังโดยอีกผิว ตัดส่วนที่ซ้อนออก ค่าสี/uv/ทิศผิว คำนวณตามจุดตัด
import numpy as np
import math, random
from check import bvh, coplanar, V3, ESC, dirs
def _clip(poly, a, b):      # แบ่งรูปนูนด้วยเส้น ab → (ส่วนนอก, ส่วนใน)  จุด = (x, y)
    side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    inn, out = [], []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]; sp, sq = side(p), side(q)
        (inn if sp >= 0 else out).append(p)
        if (sp >= 0) != (sq >= 0): t = sp / (sp - sq); m = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); inn.append(m); out.append(m)
    return out, inn
def _area(p): return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2
def _vis(B, p, n):
    for d in ESC:
        if d.dot(n) > .2 and B.ray_cast(p + n * .004, d, 7)[0] is None: return True
    return False
def once(V, I, lim):
    T = V[I, :3]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(g, axis=1) / 2
    ok = A > 2e-7; I, T, g, A = I[ok], T[ok], g[ok], A[ok]; g = g / np.linalg.norm(g, axis=1)[:, None]
    s = np.sign((g * V[I, 3:6].sum(1)).sum(1)); s[s == 0] = 1; N = g * s[:, None]; B = bvh(T)
    pairs = coplanar(B, T, N, A, lim, .0004)
    cuts = {}; won = set(); mp = 4e-5 if lim < .03 else .0025      # รอบเดียวกัน: ผิวที่ชนะแล้วไม่ถูกตัด ผิวที่ถูกตัดไม่ชนะใคร (กันตัดวนจนเป็นรู)
    for ar, i, j, p, d in sorted(pairs, reverse=True):
        same = float(N[i] @ N[j]) > 0; p = V3(p); n = V3(N[i]); p2 = p + n * d
        if same:
            up = _vis(B, p, n) or _vis(B, p2, n)
            if abs(d) > .0015: win = (j if (d > 0) == up else i)
            else: win = i if A[i] < A[j] else j
        else:
            vi, vj = _vis(B, p, n), _vis(B, p2, V3(N[j]))
            win = i if vi and not vj else j if vj and not vi else (i if A[i] < A[j] else j)
        los = j if win == i else i
        if win in cuts or los in won: continue
        cuts.setdefault(los, []).append(win); won.add(win)
    newV = [V]; keep = np.ones(len(I), bool); newI = []; base = len(V)
    for l, W in cuts.items():
        o = T[l][0]; u = T[l][1] - o; u /= np.linalg.norm(u); v = np.cross(g[l], u)
        to2 = lambda P: [(float((q - o) @ u), float((q - o) @ v)) for q in P]
        tri = to2(T[l]); pieces = [tri]; changed = False
        for w in set(W):
            Q = to2(T[w]); Q = Q if _area(Q) > 0 else Q[::-1]
            if abs(_area(Q)) < 1e-7: continue
            nxt = []
            for P in pieces:
                rest = P; outs = []
                for k in range(3):
                    out, rest = _clip(rest, Q[k], Q[(k + 1) % 3])
                    if len(out) >= 3 and _area(out) > mp: outs.append(out)
                    if len(rest) < 3: break
                if len(rest) >= 3 and _area(rest) > 4e-4: nxt += outs; changed = True
                else: nxt.append(P)
            pieces = nxt
        if not changed: continue
        keep[l] = False
        M = np.array([[tri[1][0] - tri[0][0], tri[2][0] - tri[0][0]], [tri[1][1] - tri[0][1], tri[2][1] - tri[0][1]]]); Mi = np.linalg.inv(M); att = V[I[l]]
        for P in pieces:
            uvw = [Mi @ (np.array(q) - tri[0]) for q in P]
            vs = np.array([att[0] * (1 - a - b) + att[1] * a + att[2] * b for a, b in uvw]); vs[:, 9] = att[0, 9]
            newV.append(vs); newI += [(base, base + k, base + k + 1) for k in range(1, len(P) - 1)]; base += len(P)
    V2 = np.concatenate(newV).astype(V.dtype); I2 = np.concatenate([I[keep], np.array(newI, I.dtype).reshape(-1, 3)])
    return V2, I2, len(pairs)
def fix(V, I, lim):
    for k in range(14):
        V, I, n = once(V, I, lim)
        if not n: break
    used = np.unique(I); R = np.zeros(len(V), np.int64); R[used] = np.arange(len(used)); V = V[used]; I = R[I].astype(I.dtype)
    u, inv = np.unique(V, axis=0, return_inverse=True)      # รวมจุดซ้ำ
    return u, inv.ravel()[I].astype(I.dtype)

def cull(V, I, step=1):      # ระดับต่ำ: ทิ้งสามเหลี่ยมที่ถูกปิดมิดทั้งสองหน้า (ไม่มีมุมมองจากข้างนอกเลย)
    T = V[I, :3]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(g, axis=1); n = g / np.maximum(L, 1e-12)[:, None]; B = bvh(T)
    rnd = random.Random(9); D = dirs(220, math.radians(-75), math.radians(89), rnd)
    W = [(1 / 3, 1 / 3, 1 / 3), (.9, .05, .05), (.05, .9, .05), (.05, .05, .9), (.48, .48, .04), (.04, .48, .48), (.48, .04, .48)]
    keep = np.ones(len(I), bool)
    for t in range(len(I)):
        if L[t] < 1e-7: keep[t] = False; continue
        nn = V3(n[t]); vis = False
        for w in W:
            p = V3(w[0] * T[t][0] + w[1] * T[t][1] + w[2] * T[t][2])
            for s in (1, -1):
                o = p + nn * (.003 * s)
                for d in D:
                    if d.dot(nn) * s > .08 and B.ray_cast(o, d, 9)[0] is None: vis = True; break
                if vis: break
            if vis: break
        keep[t] = vis
    I = I[keep]; used = np.unique(I); R = np.zeros(len(V), np.int64); R[used] = np.arange(len(used))
    return V[used], R[I].astype(I.dtype)
