# เดินหลายชั้น: ตัวรัศมี .27 ก้าวขึ้นได้ .36 สูง 1.5 · รายงานความสูงที่ไปถึงและพื้นที่ต่อระดับ
import sys, json, gzip, struct, math
C, RAD, STEP = .1, .27, .36
for i in sys.argv[1:]:
    r = gzip.open(f'../out/room{i}.bin').read(); n = struct.unpack('<I', r[4:8])[0]; J = json.loads(r[8:8 + n])[0]; S = J['S']
    G = {}
    for s in S:
        if s[0] == 'c': _, x, z, rr, y0, y1 = s[:6]; ex = ez = rr
        else: _, x, z, a, hx, hz = s[:6]; ex = abs(math.cos(a)) * hx + abs(math.sin(a)) * hz; ez = abs(math.sin(a)) * hx + abs(math.cos(a)) * hz
        for gx in range(int(math.floor(x - ex - .4)), int(math.floor(x + ex + .4)) + 1):
            for gz in range(int(math.floor(z - ez - .4)), int(math.floor(z + ez + .4)) + 1): G.setdefault((gx, gz), []).append(s)
    def dist(s, x, z):
        if s[0] == 'c': return math.hypot(x - s[1], z - s[2]) - s[3], s[4], s[5]
        _, cx, cz, a, hx, hz, z00, z01, z10, z11 = s[:10]
        dx, dz = x - cx, z - cz; u = dx * math.cos(a) + dz * math.sin(a); v = -dx * math.sin(a) + dz * math.cos(a)
        t = max(0, min(1, (u + hx) / (2 * hx)))
        return math.hypot(max(0, abs(u) - hx), max(0, abs(v) - hz)), z00 + (z01 - z00) * t, z10 + (z11 - z10) * t
    def stand(x, z, y):
        L = [dist(s, x, z) for s in G.get((int(math.floor(x)), int(math.floor(z))), [])]
        sup = 0.0 if y <= STEP else -99
        for d, y0, y1 in L:
            if d <= .16 and y1 <= y + STEP and y1 > sup: sup = y1      # FOOT ของเกม = .16
        if sup < -90: return None
        for d, y0, y1 in L:
            if d < RAD and y1 > sup + STEP and y0 < sup + 1.5: return None
        return sup
    sx, sz = J['spawn']; st = [(round(sx / C), round(sz / C), 0.0)]; seen = {(st[0][0], st[0][1], 0)}
    lv = {}; far = False
    while st:
        a, b, y = st.pop(); k = round(y / .5) * .5; lv[k] = lv.get(k, 0) + C * C
        if max(abs(a), abs(b)) > 80: far = True; continue
        for p, q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
            h = stand(p * C, q * C, y)
            if h is None: continue
            key = (p, q, round(h / .2))
            if key not in seen: seen.add(key); st.append((p, q, h))
    top = max(seen, key=lambda k: k[2]); print('  highest', round(top[0]*C,2), round(top[1]*C,2), round(top[2]*.2,2))
    print(f'room{i} max y {max(lv):.1f} escape {far} · m2 per level', {k: round(v, 1) for k, v in sorted(lv.items()) if v > 2})
