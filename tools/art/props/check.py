# ตรวจบ้าน: python check.py [-v] <โฟลเดอร์ npz> ชื่อ… → รู(มองจากในเห็นฟ้า) · หน้าในที่มองเห็นจากนอก · ชิ้นลอย · สามเหลี่ยมเข็ม · หน้าซ้อนกัน(กะพริบ)
import sys, math, random, numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
V3 = Vector
BOX = dict(house0=[(-2.35, 2.35, .3, 2.8, -1.65, 1.65), (-2.3, 2.3, 2.9, 4.0, -.6, .6), (-4.35, -2.9, .3, 1.8, -1.15, 1.15)],
    house1=[(-2.25, 2.25, .3, 2.7, -1.6, 1.65), (-2.3, 2.3, 3.0, 4.6, -1.9, 1.6), (-.8, .8, 4.6, 6.2, -1.8, 1.5)],
    house2=[(-2.4, 2.4, .3, 2.55, -1.5, 1.5), (-1.4, 1.4, 2.6, 3.9, -.8, .8), (-1.6, -1.0, 3.3, 3.8, -1.55, -1.2)],
    house3=[(-1.1, 2.4, .3, 2.7, -1.65, 1.65), (-1.1, 2.4, 2.8, 4.2, -.7, .7)],
    house4=[(-1.0, 1.0, .3, 6.3, -1.0, 1.0)],
    house5=[(-1.3, 1.3, .3, 2.8, -1.0, 1.6), (-.5, .5, 3.0, 4.6, -.2, .8), (-3.4, -2.35, .3, 5.0, .1, 1.15)],
    house6=[(-1.7, 1.7, .3, 2.7, -1.55, 1.6), (-.6, .6, 2.8, 4.4, -1.4, 1.5), (-4.2, -2.3, .3, 2.1, -.8, 1.25)],
    house7=[(-1.5, 1.5, .2, 1.4, -1.0, .2)],
    tower=[(-1.2, 1.2, .4, 9.5, -1.2, 1.2), (-1.2, 1.2, 11.6, 13.6, -1.2, 1.2), (-.6, .6, 14, 16.5, -.6, .6)])
COVER = dict(house3=[(-3.9, -1.7, 1.9, 2.1, -1.0, 1.2)])      # ใต้หลังคาโรงเปิด: มองขึ้นต้องไม่เห็นฟ้า
def load(d, k):
    Z = np.load(f'{d}/{k}.npz'); V = Z['Vh'].astype(float); I = Z['Ih'].astype(int); T = V[I, :3]
    g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(g, axis=1) / 2; ok = A > 1e-7; T, g, A, I = T[ok], g[ok], A[ok], I[ok]
    g /= np.linalg.norm(g, axis=1)[:, None]; vn = V[I, 3:6].sum(1); s = np.sign((g * vn).sum(1)); s[s == 0] = 1
    return T, g * s[:, None], A, V[I[:, 0], 9].astype(int), Z
def bvh(T): return BVHTree.FromPolygons([V3(p) for p in T.reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(T))])
def dirs(n, el0, el1, R):
    o = []
    for _ in range(n):
        a = R.random() * math.tau; e = math.asin(math.sin(el0) + (math.sin(el1) - math.sin(el0)) * R.random()); o.append(V3((math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e))))
    return o
def holes(B, k):      # รังสีจากในบ้านหลุดออกไปโดยไม่ชนอะไร (ลงดินก่อน = ไม่นับ)
    R = random.Random(1); bad = []; n = 0
    def shoot(box, m, el0, el1):
        nonlocal n
        for _ in range(m):
            p = V3((R.uniform(*box[0:2]), R.uniform(*box[2:4]), R.uniform(*box[4:6]))); d = dirs(1, el0, el1, R)[0]; n += 1
            if B.ray_cast(p, d, 30)[0] is None:
                if d.y < 0 and p.y / -d.y < 12: continue
                t = 2.0; q = p + d * t; bad.append((q, p, d))
    for box in BOX.get(k, []): shoot(box, 12000, math.radians(-70), math.radians(55))
    for box in COVER.get(k, []): shoot(box, 4000, math.radians(50), math.radians(89))
    return bad, n
def inside(B, T, N, k):      # จากตาข้างนอก ชนหน้าจากด้านหลัง = เห็นข้างในเปลือก
    R = random.Random(2); lo = T.reshape(-1, 3).min(0); hi = T.reshape(-1, 3).max(0); c = (lo + hi) / 2; rad = max(hi[0] - lo[0], hi[2] - lo[2]) / 2
    C = T.mean(1); hit = {}; n = 0
    pick = R.sample(range(len(T)), min(2500, len(T)))
    for yy in (.3, 1.6, 3.0, 6.0, 9.0):
        for ex in (1.0, 4.0, 9.0):
            for j in range(16):
                a = (j + .5 * R.random()) / 16 * math.tau; e = V3((c[0] + math.cos(a) * (rad + ex), yy, c[2] + math.sin(a) * (rad + ex)))
                for i in R.sample(pick, 60):
                    d = V3(C[i]) - e; L = d.length; d.normalize(); loc, _, f, dist = B.ray_cast(e, d, L + 1); n += 1
                    if f is not None and d.dot(V3(N[f])) > .25: hit[f] = hit.get(f, 0) + 1
    return hit, n
def floats(T, cell=.04):      # กลุ่มชิ้นที่ไม่ต่อถึงพื้น (ห่างกันเกิน ~4-8 ซม.)
    cells = {}
    for i, (a, b, c) in enumerate(T):
        m = max(1, int(math.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / (cell * .7))))
        u, v = np.meshgrid(np.arange(m + 1), np.arange(m + 1)); s = (u + v) <= m; u, v = u[s] / m, v[s] / m
        P = a + np.outer(u, b - a) + np.outer(v, c - a)
        for q in set(map(tuple, np.floor(P / cell).astype(int))): cells.setdefault(q, i)
    seen = set(); out = []
    N26 = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z]
    for s in cells:
        if s in seen: continue
        seen.add(s); st = [s]; comp = [s]; low = s[1]
        while st:
            p = st.pop()
            for d in N26:
                q = (p[0] + d[0], p[1] + d[1], p[2] + d[2])
                if q in cells and q not in seen: seen.add(q); st.append(q); comp.append(q); low = min(low, q[1])
        if low * cell > .03: A = np.array(comp) * cell; out.append((len(comp), A.min(0).round(2).tolist(), A.max(0).round(2).tolist()))
    return out
def slivers(T):
    out = []
    for t in T:
        L = max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[1]), np.linalg.norm(t[0] - t[2]))
        if L > 1.5 and np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) / 2 / L < .02: out.append(t.mean(0).round(2).tolist())
    return out
def clip(P, Q):      # พื้นที่ซ้อนของสามเหลี่ยม 2 มิติ
    def area(p): return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2
    if area(Q) < 0: Q = Q[::-1]
    out = list(P)
    for i in range(3):
        a, b = Q[i], Q[(i + 1) % 3]; inp, out = out, []
        side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        for j in range(len(inp)):
            p, q = inp[j], inp[(j + 1) % len(inp)]; sp, sq = side(p), side(q)
            if sp >= 0: out.append(p)
            if (sp >= 0) != (sq >= 0): t = sp / (sp - sq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        if len(out) < 3: return 0, None
    A = abs(area(out)); return A, (sum(p[0] for p in out) / len(out), sum(p[1] for p in out) / len(out))
ESC = dirs(48, math.radians(-5), math.radians(80), random.Random(5))
def seen(B, p, n):      # จุดบนผิวมองเห็นจากข้างนอกไหม (หน้าใดหน้าหนึ่ง)
    for s in (1, -1):
        o = p + n * (.004 * s)
        for d in ESC:
            if d.dot(n) * s > .2 and B.ray_cast(o, d, 7)[0] is None: return True
    return False
def coplanar(B, T, N, A, lim=.0145, amin=.002):
    big = np.where(A > amin)[0]; grid = {}; C = .5
    lo, hi = T.min(1), T.max(1)
    for i in big:
        for x in range(int(lo[i][0] // C), int(hi[i][0] // C) + 1):
            for y in range(int(lo[i][1] // C), int(hi[i][1] // C) + 1):
                for z in range(int(lo[i][2] // C), int(hi[i][2] // C) + 1): grid.setdefault((x, y, z), []).append(i)
    done = set(); pairs = []
    for L in grid.values():
        if len(L) < 2: continue
        L = np.array(L); n = N[L]; D = np.abs(n @ n.T) > .995
        for a, b in zip(*np.nonzero(np.triu(D, 1))):
            i, j = int(L[a]), int(L[b])
            if (i, j) in done: continue
            done.add((i, j))
            if (lo[i] > hi[j] + lim).any() or (lo[j] > hi[i] + lim).any(): continue
            d = (T[j] - T[i][0]) @ N[i]
            if np.abs(d).max() > lim: continue
            if N[i] @ N[j] < 0 and d.mean() > .001: continue      # หันหน้าเข้าหากันข้ามร่องแคบ: ไม่เคยเห็นทับกัน
            u = T[i][1] - T[i][0]; u /= np.linalg.norm(u); v = np.cross(N[i], u)
            P = [(float((p - T[i][0]) @ u), float((p - T[i][0]) @ v)) for p in T[i]]; Q = [(float((p - T[i][0]) @ u), float((p - T[i][0]) @ v)) for p in T[j]]
            if (P[1][0] * P[2][1] - P[1][1] * P[2][0]) < 0: P = P[::-1]
            ar, c = clip(P, Q)
            if ar < .002: continue
            p = V3(T[i][0] + u * c[0] + v * c[1])
            if seen(B, p, V3(N[i])) or seen(B, p + V3(N[i]) * float(d.mean()), V3(N[i])): pairs.append((ar, i, j, [round(x, 2) for x in p], float(d.mean())))
    return pairs
if __name__ == '__main__':
    args = sys.argv[1:]; verb = args[0] == '-v'; args = args[verb:]; d, names = args[0], args[1:]
    for k in names:
        T, N, A, M, Z = load(d, k); B = bvh(T)
        F = Z['Fh']; G = Z['Gh']; Bf = bvh(np.concatenate([T, F[G.astype(int), :3]])) if len(G) else B
        h, hn = holes(B, k); ins, inn = inside(B, T, N, k); fl = floats(np.concatenate([T, F[G.astype(int), :3]]) if len(G) else T); sl = slivers(T); cp = coplanar(B, T, N, A)
        print(k, f'| holes {len(h)}/{hn} | inside-faces hits {sum(ins.values())}/{inn} tris {len(ins)} | floating {len(fl)} | slivers {len(sl)} | flicker pairs {len(cp)} area {sum(p[0] for p in cp):.2f} m2', flush=True)
        if verb:
            from collections import Counter
            def key(q): return tuple(int(math.floor(x / .8)) for x in q)
            c = Counter(key(q) for q, p, dd in h); print('  holes at', [([round((a + .5) * .8, 1) for a in kk], n) for kk, n in c.most_common(8)])
            c = Counter((int(M[f]),) + key(T[f].mean(0)) for f in ins); print('  inside at (mat,pos)', [(kk[0], [round((a + .5) * .8, 1) for a in kk[1:]], n) for kk, n in c.most_common(10)])
            print('  floating', sorted(fl, reverse=True)[:10]); print('  slivers', sl[:8])
            c = Counter((int(M[i]), int(M[j])) + key(q) for a, i, j, q, dd in cp); print('  flicker (matA,matB,pos)', [(kk[:2], [round((a + .5) * .8, 1) for a in kk[2:]], n) for kk, n in c.most_common(12)])

def blades(Z, l='h'):      # ใบพัด: ตรวจในพิกัดของใบ (ข้าง, รัศมี, ลึกตามแกน) แยกตามดุม
    W = Z['B' + l]; I = Z['BI' + l].astype(int); out = 0; area = 0
    if not len(W): return 0, 0
    L = np.stack([W[:, 10], W[:, 11], W[:, 4] / 2], 1); hub = W[:, :3]
    for h in np.unique(hub, axis=0):
        T = L[I[(hub[I[:, 0]] == h).all(1)]]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(g, axis=1) / 2; T, g, A = T[A > 1e-7], g[A > 1e-7], A[A > 1e-7]
        g /= np.linalg.norm(g, axis=1)[:, None]; cp = coplanar(bvh(T), T, g, A); out += len(cp); area += sum(p[0] for p in cp)
    return out, area
