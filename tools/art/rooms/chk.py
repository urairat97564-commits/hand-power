# python chk.py [-v] ห้อง… : รู · หน้าซ้อน(กะพริบ) · ชิ้นลอย · สามเหลี่ยมเข็ม · ทางเดิน
import sys, math, random, json, numpy as np, importlib
sys.path.insert(0, '.')
import bpy
from mathutils import Vector
import check, rx
V3 = Vector
verb = '-v' in sys.argv
def holes(B, eyes):
    R = random.Random(1); bad = []; n = 0
    for e in eyes:
        for d in check.dirs(int(60000 / len(eyes)) + 1, math.radians(-89), math.radians(89), R):
            n += 1
            if B.ray_cast(V3(e), d, 30)[0] is None: bad.append((e, [round(x, 2) for x in d]))
    return bad, n
def walk(J, rad=.27):      # ตารางพื้นที่เดินได้ (ตัวรัศมี .27 สูง .4–1.6)
    C = .1; boxes = []
    def blocked(x, z):
        for s in J['S']:
            if s[0] == 'c':
                _, cx, cz, r, z0, z1, ri, nc = s
                if z1 > .36 and z0 < 1.5 and math.hypot(x - cx, z - cz) < r + rad and not (ri and math.hypot(x - cx, z - cz) < ri - rad): return True
            elif s[0] == 'b':
                _, cx, cz, a, hx, hz, z00, z01, z10, z11, nc = s
                if max(z10, z11) <= .36 or min(z00, z01) >= 1.5: continue
                dx, dz = x - cx, z - cz; u = dx * math.cos(a) + dz * math.sin(a); v = -dx * math.sin(a) + dz * math.cos(a)
                if math.hypot(u - max(-hx, min(hx, u)), v - max(-hz, min(hz, v))) < rad: return True
        return False
    sx, sz = J['spawn']; free = set(); st = [(round(sx / C), round(sz / C))]; seen = set(st)
    while st:
        i, j = st.pop()
        if blocked(i * C, j * C) or abs(i * C) > 9 or abs(j * C) > 9: continue
        free.add((i, j))
        for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if q not in seen: seen.add(q); st.append(q)
    # วงกลมว่างใหญ่สุดใกล้กลางห้อง (รวมรัศมีตัว)
    bl = set((i, j) for i in range(-60, 61) for j in range(-60, 61) if (i, j) not in free)
    best = 0
    for i in range(-12, 13, 2):
        for j in range(-18, 13, 2):
            if (i, j) not in free: continue
            r = 0
            while r < 30 and all((i + int(round((r + 1) * math.cos(a))), j + int(round((r + 1) * math.sin(a)))) in free for a in np.linspace(0, math.tau, 40)): r += 1
            best = max(best, r * C + rad)
    escape = any(abs(i) > 80 or abs(j) > 80 for i, j in free)
    return len(free) * C * C, 2 * best, escape, (round(sx / C), round(sz / C)) in free, free
for a in sys.argv[1:]:
    if a == '-v': continue
    i = int(a); Z = np.load(f'npz/room{i}.npz'); J = json.loads(str(Z['J'])); eyes = [tuple(map(float, e)) for e in Z['eye']]
    for l in 'hl':
        V = Z['V' + l].astype(float); I = Z['I' + l].astype(int); T = V[I, :3]
        g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(g, axis=1) / 2; ok = A > 1e-7; T, g, A, I = T[ok], g[ok], A[ok], I[ok]
        g /= np.linalg.norm(g, axis=1)[:, None]; s = np.sign((g * V[I, 3:6].sum(1)).sum(1)); s[s == 0] = 1; N = g * s[:, None]; B = check.bvh(T)
        h, hn = holes(B, eyes); cp = check.coplanar(B, T, N, A, .0147 if l == 'h' else .024); fl = check.floats(T); sl = check.slivers(T)
        print(f'room{i} {l} | holes {len(h)}/{hn} | flicker {len(cp)} pairs {sum(p[0] for p in cp):.3f} m2 | floating {len(fl)} | slivers {len(sl)}', flush=True)
        if verb:
            if h: print('  holes', h[:6])
            if fl: print('  floating', sorted(fl, reverse=True)[:12])
            if cp: print('  flick', [(round(p[0], 3), p[3]) for p in sorted(cp, reverse=True)[:8]])
    area, circ_, esc, sp, _ = walk(J)
    print(f'room{i} walk area {area:.1f} m2 · free circle {circ_:.2f} m · escape {esc} · spawn free {sp}')
