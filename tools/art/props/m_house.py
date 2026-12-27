# บ้านของหมู่บ้าน (แทนบ้านที่ JS ปั้น) · พิกัดเกม: ประตู x = 0 หันไป -z
from hk import *

WOOD, WOOD2, OAK = (.29, .175, .11), (.39, .255, .16), (.50, .32, .18)
SLAB, GOLD, IRON = (.64, .62, .60), (.95, .68, .26), (.12, .10, .11)
ROOF, SHUT, PLAS, STONE = (.50, .155, .115), (.13, .30, .36), (.90, .84, .72), (.56, .54, .54)
COPPER = (.22, .31, .28)

# กรอบผนัง: F(a, y, out) · a ไปทางขวาเมื่อมองจากข้างนอก
def Fz(z0, x0=0, sg=-1): return lambda a, y, o: (x0 - sg * a, y, z0 + sg * o)      # sg -1 = หน้า (หันไป -z) 1 = หลัง
def Fx(x0, sg): return lambda a, y, o: (x0 + sg * o, y, sg * a)                    # ผนังข้าง sg 1 ขวา -1 ซ้าย
def FT(F): return lambda x, y, z: F(x, y, z)

def timbers(H, F, holes, B, col=WOOD, e=.10):
    lo = lambda h: hLo(h, 0); hi = lambda h: hHi(h, 0)
    def R(pts, w, q):
        P = []
        for (a0, y0), (a1, y1) in zip(pts, pts[1:]):
            L = math.hypot(a1 - a0, y1 - y0); n = max(1, round(L / .85)) if H.hi else 1
            for i in range(n):
                t = i / n; P.append((mix(a0, a1, t), mix(y0, y1, t)))
        P.append(pts[-1])
        pts3 = [F(a + (H.rr(-.008, .008) if H.hi and 0 < i < len(P) - 1 else 0), y, .03 + q) for i, (a, y) in enumerate(P)]
        c = vm(col, H.rr(.86, 1.18))
        H.sweep(pts3, w, .12, c, 8, vs(F(0, 0, 1), F(0, 0, 0)), H.hi, back=False)
    def peg(a, y):
        if H.hi: H.box(F, a - .022, a + .022, y - .022, y + .022, .08, .112, 0, 8, vm(col, 1.9), ('z-',))
    posts = [b for b in B if b[0] == 'p']; rails = [b for b in B if b[0] == 'r']
    for b in B:
        if b[0] == 'p':
            _, x, y0, y1 = b[:4]; w = b[4] if len(b) > 4 else .14
            for a, c in cut(y0, y1, [(lo(h) - h.get('e', e), hi(h) + e) for h in holes if abs(x - h['x']) < hR(h) + e + w / 2 - .01]): R([(x, a), (x, c)], w, 0)
        elif b[0] == 'r':
            _, y, x0, x1 = b[:4]; w = b[4] if len(b) > 4 else .12
            for a, c in cut(x0, x1, [(h['x'] - hR(h) - e, h['x'] + hR(h) + e) for h in holes if lo(h) - h.get('e', e) - w / 2 < y < hi(h) + e + w / 2]): R([(a, y), (c, y)], w, .006)
        else:
            _, x0, y0, x1, y1 = b[:5]; w = b[5] if len(b) > 5 else .11; bw = b[6] if len(b) > 6 else 0
            n = 6 if bw and H.hi else 1; L = math.hypot(x1 - x0, y1 - y0); P = []
            for i in range(n + 1):
                t = i / n; q = bw * math.sin(math.pi * t); P.append((mix(x0, x1, t) - (y1 - y0) / L * q, mix(y0, y1, t) + (x1 - x0) / L * q))
            if any(abs(p[0] - h['x']) < hR(h) + e and lo(h) - e < p[1] < hi(h) + e for p in P for h in holes): continue
            R(P, w, -.006)
    for p in posts:      # เดือยไม้ตรงข้อต่อ
        for r in rails:
            _, x, y0, y1 = p[:4]; _, y, x0, x1 = r[:4]
            if x0 - .05 <= x <= x1 + .05 and y0 - .05 <= y <= y1 + .05 and not any(abs(x - h['x']) < hR(h) + e and lo(h) - e < y < hi(h) + e for h in holes): peg(clamp(x, x0 + .06, x1 - .06), y)

def stone(H, F, a0, a1, y0, y1, out, col, bev=.035, m=20):      # ก้อนหินหน้าผนัง: หน้าเรียบกับขอบลาดสี่ด้าน
    j = lambda: H.rr(-.018, .018)
    O = [(a0 + j(), y0 + j()), (a1 + j(), y0 + j()), (a1 + j(), y1 + j()), (a0 + j(), y1 + j())]
    b = min(bev, (a1 - a0) * .25, (y1 - y0) * .25)
    I = [(p[0] + (b if i in (0, 3) else -b) + j() * .4, p[1] + (b if i < 2 else -b) + j() * .4, out + H.rr(-.014, .02)) for i, p in enumerate(O)]
    am, ym = (a0 + a1) / 2, (y0 + y1) / 2
    c = vm(col, H.rr(.80, 1.16)); u = H.rr(0, 9); n0 = vs(F(am, ym, 1), F(am, ym, 0))
    H.poly([F(*p) for p in I], n0, m, c, [(p[0] + u, p[1]) for p in I], 50, .7)
    for i in range(4):
        k = (i + 1) % 4; g = ((O[i][0] + O[k][0]) / 2 - (a0 + a1) / 2, (O[i][1] + O[k][1]) / 2 - (y0 + y1) / 2)
        e = vn(vs(F(am + g[0], ym + g[1], math.hypot(*g) * .8), F(am, ym, 0)))
        H.poly([F(*O[i], -.01), F(*O[k], -.01), F(*I[k]), F(*I[i])], e, m, c, None, 50, .7)

def courses(H, F, a0, a1, y0, y1, holes, out, col, hh=.27, ww=.46, top=None, pad=.07):      # แถวหินก่อสลับรอยต่อ
    y = y0; row = 0
    while y < y1 - .08:
        h = min(hh * H.rr(.86, 1.12), y1 - y);
        if y1 - (y + h) < .12: h = y1 - y
        C = [(o['x'] - hR(o) - pad, o['x'] + hR(o) + pad) for o in holes if y < hHi(o, 0) + pad and y + h > hLo(o, 0) - pad]
        for s0, s1 in cut(a0, a1, C, .10):
            a = s0
            while a < s1 - .02:
                w = ww * H.rr(.65, 1.3) * (.6 if a == s0 and row & 1 else 1)
                if s1 - a - w < .18: w = s1 - a
                t = top(a + w / 2) if top else 1e9
                if y + .10 < t: stone(H, F, a + .012, a + w - .012, y + .012, min(y + h, t) - .012, out, col)
                a += w
        y += h; row += 1

# ---------- หลังคา: แผ่นเกล็ดดินเผาเรียงซ้อนทีละแผ่น ----------
def roof(H, R, col, group, fin=0, gut=(), barge=True, ridge=True, under=True, moss=1):
    T, P = R.T, R.P; hi = H.hi; X0, X1 = R.X0, R.X1
    nx, nt = (8, 7) if hi else (4, 3); xs = [mix(X0, X1, i / nx) for i in range(nx + 1)]; ts = [i / nt for i in range(nt + 1)]
    for s in (-1, 1):
        for i in range(nx):
            for j in range(nt):
                Q = [(xs[i], ts[j]), (xs[i + 1], ts[j]), (xs[i + 1], ts[j + 1]), (xs[i], ts[j + 1])]
                n = R.dirT(R.N(s, (xs[i] + xs[i + 1]) / 2, (ts[j] + ts[j + 1]) / 2))
                H.poly([P(s, x, t, .035) for x, t in Q], n, 0, vm(col, .52), None, 60, .6, group)      # ชั้นรองใต้กระเบื้อง
                if under: H.poly([P(s, x, t, .14) for x, t in Q], vm(n, -1), 8, vm(WOOD, 1.25), [(t * 3, x) for x, t in Q], 60, .8, group)
        # ตารางความยาวตามลาด → t
        xm = (X0 + X1) / 2; S = [0]; TT = [i / 40 for i in range(41)]
        for a, b in zip(TT, TT[1:]): S.append(S[-1] + math.dist((R.RY(xm, a), s * R.hw * a), (R.RY(xm, b), s * R.hw * b)))
        L = S[-1]
        def tat(l):
            l = clamp(l, 0, L); i = 1
            while i < 40 and S[i] < l: i += 1
            return mix(TT[i - 1], TT[i], (l - S[i - 1]) / (S[i] - S[i - 1]))
        step = .345 if hi else .68; tw = .52 if hi else .76; rows = max(2, round(L / step)); step = L / rows
        def at(x, l, lift):
            t = tat(l); n = R.N(s, x, t); p = (x, R.RY(x, t), R.zm + s * R.hw * t)
            return T(*va(p, n, lift))
        for k in range(rows):
            lo = L - k * step + (.03 if k == 0 else 0); up = max(0, lo - step * 1.45)
            off = (k & 1) * .5 + H.rr(-.08, .08); x = X0 - tw * off
            while x < X1 - .02:
                w = tw * H.rr(.9, 1.1); a, b = max(x, X0), min(x + w, X1); x += w
                if b - a < .07: continue
                a += .006; b -= .006; c = (a + b) / 2; h = (b - a) / 2
                dl = H.rr(-.018, .022); lf = .055 + H.rr(-.012, .016); tilt = H.rr(-.010, .010)
                g = H.R.random(); cc = vm(col, H.rr(.82, 1.14) * (1 + .10 * math.sin(c * 1.9 + k * .7)))
                if g < .07: cc = vm(col, .68)
                elif g > .96: cc = (col[0] * 1.12, col[1] * 1.45, col[2] * 1.15)
                if moss and k < 2 and H.R.random() < .06: cc = (.34, .20, .09)
                cc = tuple(round(v * 16) / 16 for v in cc)
                nn = R.dirT(R.N(s, c, tat(lo - step * .5))); uvo = H.rr(0, 7)
                if hi:
                    pts = [(a, up, .006), (b, up, .006), (b, lo - .085 + dl, lf - tilt), (c + h * .46, lo + dl, lf + .006), (c - h * .46, lo + dl, lf + .006), (a, lo - .085 + dl, lf + tilt)]
                else:
                    pts = [(a, up, .006), (b, up, .006), (b, lo - .09 + dl, lf - tilt), (c, lo + dl, lf), (a, lo - .09 + dl, lf + tilt)]
                Q = [at(*p) for p in pts]
                H.poly(Q, nn, 11, cc, [(p[0] + uvo, 6 + p[1]) for p in pts], 30, .5, group + 't')
                if hi:      # ความหนาขอบล่าง
                    for i in range(2, 5):
                        p, q = pts[i], pts[i + 1]; A, B = at(*p), at(*q); C, D = at(q[0], q[1], q[2] - .034), at(p[0], p[1], p[2] - .034)
                        e = R.dirT(va((0, 0, s), R.N(s, c, tat(lo)), -.2))
                        H.poly([A, B, C, D], e, 0, vm(cc, .62), None, 20, .4, group + 't')
        # ไม้ปิดเชิงชาย + จันทันโผล่
        H.sweep([T(mix(X0 + .04, X1 - .04, i / 8), R.RY(mix(X0, X1, i / 8), .985) - .10, R.zm + s * R.hw * .985) for i in range(0, 9, 1 if hi else 4)], .12, .07, WOOD, 8, R.dirT((0, 0, s)), False, None if s in gut else 0)
        if hi:
            n = max(3, round((X1 - X0) / .75))
            for i in range(n):
                x = mix(X0 + .24, X1 - .24, i / (n - 1))
                H.sweep([P(s, x, .66, .20), P(s, x, .985, .19)], .085, .10, vm(WOOD, 1.15), 8, R.dirT((1, 0, 0)), False, 0)
        if s in gut:      # รางน้ำทองแดงเขียว
            pts = [T(mix(X0 + .02, X1 - .02, i / 10), R.RY(mix(X0, X1, i / 10), 1) - .14 - .02 * i / 10, R.zm + s * (R.hw + .055)) for i in range(11)]
            H.tube(pts, .055, 6 if hi else 4, COPPER, 13, True)
            if hi:
                for p in pts[1:-1:2]: H.tube([(p[0], p[1] - .06, p[2]), (p[0], p[1] + .02, p[2] + .07 * s), (p[0], p[1] + .09, p[2])], .012, 4, IRON, 13)
    if barge:
        for x, sx in ((X0, -1), (X1, 1)):
            for s in (-1, 1):
                n = 6 if hi else 3
                g = [P(s, x + sx * .015, i / n, .075) for i in range(n + 1)]
                H.sweep(g, .25, .09, WOOD2, 8, R.dirT((1, 0, 0)))
                if hi:
                    for i in range(1, 12):      # ฟันแกะสลักใต้ปั้นลม
                        t = i / 12; y = R.RY(x, t) - .19; z = R.zm + s * R.hw * t; q = x + sx * .03
                        H.poly([T(q, y, z - .075), T(q, y, z + .075), T(q, y - .12, z)], R.dirT((sx, 0, 0)), 8, vm(WOOD2, .86), None, 20)
    if ridge:      # กระเบื้องครอบสันทีละท่อน
        n = round((X1 - X0) / .34) if hi else 6; S = 6 if hi else 3; cc = vm(col, .76)
        for i in range(n):
            a = X0 - .04 + (X1 - X0 + .08) * i / n; b = X0 - .04 + (X1 - X0 + .08) * (i + 1) / n + (.06 if hi else 0)
            ya, yb = R.RY(clamp(a, X0, X1), 0) + H.rr(-.008, .008), R.RY(clamp(b, X0, X1), 0); ra, rb = .12, .15 if hi else .13; c = vm(cc, H.rr(.86, 1.14))
            pt = lambda w, x, y, r: T(x, y - .03 + math.sin(w) * r, R.zm + math.cos(w) * r * 1.15)
            for j in range(S):
                w0, w1 = -.35 + (math.pi + .7) * j / S, -.35 + (math.pi + .7) * (j + 1) / S; wm_ = (w0 + w1) / 2
                H.poly([pt(w0, a, ya, ra), pt(w1, a, ya, ra), pt(w1, b, yb, rb), pt(w0, b, yb, rb)], R.dirT((-.05, math.sin(wm_), math.cos(wm_))), 11, c, [(a, 6 + w0 * .1), (a, 6 + w1 * .1), (b, 6 + w1 * .1), (b, 6 + w0 * .1)], 50, .4, group + 't')
            if hi: H.poly([pt(-.35 + (math.pi + .7) * j / S, b, yb, rb) for j in range(S + 1)], R.dirT((1, 0, 0)), 0, vm(c, .6), None, 10)
    if fin == 0:
        for x, sx in ((X0, -1), (X1, 1)):
            c = T(x + sx * .06, R.RY(x, 0) + .06, R.zm)
            H.lathe(c, [(.06, -.05), (.085, .05), (.04, .10), (.11, .20), (.12, .25), (.07, .32), (.022, .38), (1e-5, .56)], 8 if hi else 5, GOLD, 13)

# ---------- หน้าต่าง ----------
def shutter(H, F, h, s, col, ang=.20):
    r = hR(h); sw = r * .94; hx = h['x'] + s * (r + .12); c, n = math.cos(ang), math.sin(ang)
    S = lambda u, y, o: F(hx + s * (u * c - o * n), y, .11 + u * n + o * c)
    top = lambda u: hHi(h, r - min(1, u / sw) * r) - .02; y0 = h['y'] + .02; q = 3 if H.hi else 1
    for i in range(q):
        u0, u1 = sw * i / q + .006, sw * (i + 1) / q - .006; cc = vm(col, .84 + .13 * ((i * 7 + (s > 0) * 2) % 3))
        H.hexa(lambda u, v, w: S(mix(u0, u1, u), mix(y0, top(mix(u0, u1, u)), v), mix(-.02, .022, w)), 0, 8, cc, () if not H.hi else ('z-',), uvo=H.rr(0, 7))
    if H.hi:
        yb, yt = y0 + .13, y0 + (h['h'] - r) * .90
        for y in (yb, yt):
            H.box(S, .025, sw - .02, y - .032, y + .032, .022, .044, 0, 8, vm(col, 1.16), ('z-',))
            H.box(S, -.035, sw * .56, y - .012, y + .012, .044, .054, 0, 13, IRON, ('z-',))      # บานพับ
            H.box(S, -.05, -.01, y - .04, y + .04, .02, .06, 0, 13, IRON, ('z-',))

def window(H, F, h, sh=None, box=None, lat=0, fr=WOOD2, trim=WOOD2, tm=8, arch=True, corbel=True):
    r = hR(h); y0, y1 = hLo(h, 0), hHi(h, 0); hh = y1 - y0; out = vs(F(0, 0, 1), F(0, 0, 0)); hi = H.hi
    H.W.append((*F(h['x'], (y0 + y1) / 2, .11), out[0], out[2], 2 * r * hh))
    gc = (.75 if lat else .25, [.2, .55, .9][H.R.randrange(3)], H.R.random()); g = -.12; K = 10 if hi else 4
    if h.get('r'):
        n = 16 if hi else 8; P = [(h['x'] + math.cos(i / n * TAU) * r, h['y'] + math.sin(i / n * TAU) * r) for i in range(n)]
        H.poly([F(*p, g) for p in P], out, 19, gc, [((p[0] - h['x']) / r, .5 + .5 * (p[1] - h['y']) / r) for p in P], 10)
        ring = lambda q: [(h['x'] + math.cos(i / n * TAU) * q, h['y'] + math.sin(i / n * TAU) * q) for i in range(n + 1)]
        H.sweep([F(*p, -.085) for p in ring(r - .025)], .06, .07, fr, 8, out, False, 0, back=False)
        H.sweep([F(*p, .05) for p in ring(r + .065)], .13, .14, trim, tm, out, False, back=False)
        H.sweep([F(h['x'] - r, h['y'], -.09), F(h['x'] + r, h['y'], -.09)], .032, .04, fr, 8, out, False, 0, back=False)
        H.sweep([F(h['x'], y0, -.09), F(h['x'], y1, -.09)], .032, .04, fr, 8, out, False, 0, back=False)
        return
    for i in range(K):
        a, b = -r * math.cos(math.pi * i / K), -r * math.cos(math.pi * (i + 1) / K); ta, tb = hHi(h, a), hHi(h, b)
        H.poly([F(h['x'] + a, h['y'], g), F(h['x'] + b, h['y'], g), F(h['x'] + b, tb, g), F(h['x'] + a, ta, g)], out, 19, gc, [(a / r, 0), (b / r, 0), (b / r, (tb - h['y']) / h['h']), (a / r, (ta - h['y']) / h['h'])], 10)
    n = 6 if hi else 3
    H.sweep([F(*p, -.085) for p in hLine(h, -.028, n)], .058, .07, fr, 8, out, False, 0, back=False)
    H.sweep([F(h['x'] - r, y0 + .03, -.085), F(h['x'] + r, y0 + .03, -.085)], .064, .07, fr, 8, out, False, 0, back=False)
    if hi: H.sweep([F(h['x'], y0, -.09), F(h['x'], y1, -.09)], .044, .055, fr, 8, out, False, 0, back=False)
    if not lat:
        for t in ((.34, .66) if hh > 1 else (.5,)): H.sweep([F(h['x'] - r, y0 + hh * t, -.095), F(h['x'] + r, y0 + hh * t, -.095)], .03, .035, fr, 8, out, False, 0, back=False)
    if trim:
        H.sweep([F(*p, .05) for p in hLine(h, .052, n)], .115, .15, trim, tm, out, True, back=False)
        if arch and hi:      # คิ้วซุ้มเหนือหน้าต่าง + ลิ่มยอด
            H.sweep([F(*p, .10) for p in hLine(h, .15, n)[1:-1]], .05, .13, vm(trim, .8), tm, out, True, 0, back=False)
            H.box(F, h['x'] - .05, h['x'] + .05, y1 + .06, y1 + .24, .02, .20, 0, tm, vm(trim, 1.25), ('z-',))
    q = .15 if box is None else .07
    H.box(F, h['x'] - r - .17, h['x'] + r + .17, y0 - .09, y0 + .004, -.11, q, .022, tm, trim or WOOD2, jit=.006)
    if box is None and corbel:
        for s in (-1, 1): H.box(F, h['x'] + s * (r - .06) - .04, h['x'] + s * (r - .06) + .04, y0 - .21, y0 - .085, -.01, .11, 0, tm, vm(trim or WOOD2, .85), ('z-',))
    if sh:
        for s in (-1, 1): shutter(H, F, h, s, sh, .14 + .12 * H.R.random())
    if box is not None: flowerbox(H, F, h['x'], y0 - .10, 2 * r + .18, box)

def flowerbox(H, F, x, y, w, fl, col=OAK):      # กระบะดอกไม้ · y = ขอบบน
    x0, x1 = x - w / 2, x + w / 2; h = .21; hi = H.hi
    for i in range(2 if hi else 1):
        a = y - h + h * i / (2 if hi else 1); H.box(F, x0, x1, a + .004, a + h / (2 if hi else 1) - .004, .28, .32, 0, 8, vm(col, .9 + .18 * i))
    for a in (x0, x1 - .04): H.box(F, a, a + .04, y - h, y - .004, .03, .30, 0, 8, vm(col, .85))
    H.poly([F(x0, y - .035, .03), F(x1, y - .035, .03), F(x1, y - .035, .30), F(x0, y - .035, .30)], (0, 1, 0), 9, (.15, .095, .06))
    H.poly([F(x0, y - h + .02, .03), F(x1, y - h + .02, .03), F(x1, y - h + .02, .30), F(x0, y - h + .02, .30)], (0, -1, 0), 8, vm(col, .7))
    if hi:
        for s in (-1, 1):
            X = x + s * (w / 2 - .12); H.sweep([F(X, y - h - .19, .03), F(X, y - h - .06, .11), F(X, y - h + .01, .28)], .032, .03, IRON, 13, vs(F(1, 0, 0), F(0, 0, 0)))
        for s in (-.33, 0, .33): H.box(F, x + s * w - .016, x + s * w + .016, y - h - .006, y + .012, .32, .335, 0, 13, IRON, ('z-',))
    c = F(x, y - .035, .17); A = vs(F(w / 2 - .04, 0, 0), F(0, 0, 0)); B = vs(F(0, 0, -.115), F(0, 0, 0))
    H.posy(c, A, B, .21, fl, round(w * (8 if hi else 2)), round(w * (11 if hi else 3)), .26 if hi else 0)

def lantern(H, F, a, y, out, k=1):
    pos = F(a, y, out); n = vs(F(0, 0, 1), F(0, 0, 0)); H.W.append(pos); H.L.append((*pos, n[0], n[2])); hi = H.hi; Y = y + .27 * k
    H.tube([F(a, Y + .02, -.02), F(a, Y + .11, out * .45), F(a, Y + .09, out * .9), F(a, Y - .02, out)], .017, 5 if hi else 3, IRON)
    if hi:
        H.tube([F(a, Y - .16, .0), F(a, Y - .11, out * .32), F(a, Y + .08, out * .5)], .012, 4, IRON)
        H.tube([F(a, Y - .08 + .035 * math.sin(i / 8 * TAU), out * .26 + .035 * math.cos(i / 8 * TAU)) for i in range(9)], .008, 4, IRON)
        H.box(F, a - .045, a + .045, Y - .22, Y + .09, -.01, .03, .012, 13, IRON, ('z-',))
    seg = 6 if hi else 4
    H.lathe(pos, [(.02 * k, .24 * k), (.155 * k, .125 * k), (.13 * k, .105 * k), (.08 * k, .105 * k)], seg, IRON, 13, sm=20)
    H.lathe(pos, [(.08 * k, .105 * k), (.105 * k, 0), (.075 * k, -.12 * k)], seg, (1, .72, .34), 5)
    H.lathe(pos, [(.095 * k, -.12 * k), (.10 * k, -.155 * k), (1e-5, -.21 * k)], seg, IRON, 13, sm=20)
    if hi:
        for i in range(seg):
            c, s = math.cos(i / seg * TAU), math.sin(i / seg * TAU)
            H.sweep([(pos[0] + c * r * k, pos[1] + q * k, pos[2] + s * r * k) for r, q in ((.085, .105), (.112, 0), (.08, -.125))], .014, .014, IRON, 13, (c, 0, s), False, 0)

# ---------- ประตูแผ่นไม้ ----------
def door(H, F, h, col=(.40, .225, .115), glass=True, wreath=True):
    r = h['w'] / 2; k = h.get('k', 1); g = -.15; hi = H.hi; n = 5 if hi else 3; sp = h['h'] - r * k; out = vs(F(0, 0, 1), F(0, 0, 0))
    P = hLine(h, 0, 10 if hi else 4); H.poly([F(*p, g - .02) for p in P], out, 0, (.05, .03, .02), None, 10)
    for i in range(n):
        a = h['x'] - r + h['w'] * i / n; b = a + h['w'] / n; q = 3 if hi else 2
        for j in range(q):
            u0 = mix(a + .006, b - .006, j / q); u1 = mix(a + .006, b - .006, (j + 1) / q)
            H.hexa(lambda u, v, w: F(mix(u0, u1, u), mix(h['y'] + .02, hHi(h, mix(u0, u1, u) - h['x']) - .004, v), mix(g, g + .06 + .008 * (i & 1), w)), .006, 8, vm(col, .84 + .30 * ((i * 5 + 2) % 7) / 6), ('z-',) + (('x-',) if j else ()) + (('x+',) if j < q - 1 else ()), uvo=i * 1.7)
    zz = g + .078; s = -1
    for y in (h['y'] + .36, h['y'] + min(sp - .02, h['h'] * .62)):
        e = h['x'] + s * r; Ln = 1.42 * r
        H.sweep([F(e, y, zz), F(e - s * Ln * .5, y, zz), F(e - s * Ln * .86, y, zz)], lambda t: .10 - .055 * t, .028, IRON, 13, out)
        if hi:
            x1 = e - s * Ln
            H.ball(F(x1 + s * .02, y, zz), .036, IRON, 13, 6)
            for u in (-1, 1): H.tube([F(e - s * Ln * a, y + u * b, zz + .006) for a, b in ((.34, 0), (.46, .03), (.60, .085), (.655, .145), (.60, .185), (.535, .165), (.545, .125))], .011, 4, IRON)
            for a in (.10, .36, .72): H.ball(F(e - s * Ln * a, y, zz + .016), .018, (.35, .30, .28), 13, 5)
    if hi:
        for y in (h['y'] + .12,):
            for i in range(n): H.ball(F(h['x'] - r + h['w'] * (i + .5) / n, y, g + .066), .016, IRON, 13, 4)
    x, y = h['x'] + r * .62, h['y'] + .98
    H.box(F, x - .042, x + .042, y - .12, y + .10, g + .05, g + .084, .008, 13, IRON, ('z-',))
    if hi:
        H.tube([F(x + math.cos(i / 10 * TAU + math.pi / 2) * .062, y - .035 + math.sin(i / 10 * TAU + math.pi / 2) * .062, g + .098 + .012 * math.sin(i / 10 * TAU + math.pi / 2)) for i in range(11)], .011, 5, GOLD)
        H.ball(F(x, y + .028, g + .09), .022, GOLD, 13, 6)
    if hi and glass:
        wy = h['y'] + min(1.58, sp + .02); q = .115
        P = [(h['x'] + math.cos(i / 14 * TAU) * q, wy + math.sin(i / 14 * TAU) * q) for i in range(14)]
        H.poly([F(*p, g + .072) for p in P], out, 19, (.75, .2, .4), [((p[0] - h['x']) / q, .5 + .5 * (p[1] - wy) / q) for p in P], 10)
        H.sweep([F(*p, g + .075) for p in P + P[:1]], .035, .035, IRON, 13, out, False)
        for i in (-1, 0, 1): H.sweep([F(h['x'] + i * .06, wy - .1, g + .08), F(h['x'] + i * .06, wy + .1, g + .08)], .012, .012, IRON, 13, out, False, 0)
    if hi and wreath:
        # พวงหรีดดอกไม้บนบาน
        wy = h['y'] + 1.30
        for i in range(26):
            a = i / 26 * TAU; p = F(h['x'] + math.cos(a) * .17, wy + math.sin(a) * .17, g + .10)
            A = vs(F(-math.sin(a) * .085, math.cos(a) * .085, 0), F(0, 0, 0)); B = vs(F(math.cos(a) * .05, math.sin(a) * .05, .01 * (i % 3)), F(0, 0, 0))
            H.leaf(p, A, B, 3, out, vm((.24, .42, .14), H.rr(.8, 1.2)), .05)
        for i, a in enumerate((-2.2, -1.75, -1.35, -.9, .6, 2.5)):
            H.bloom(F(h['x'] + math.cos(a) * .17, wy + math.sin(a) * .17, g + .125), out, .042, (.92, .9, .86) if i % 3 else (.86, .18, .22), (.96, .72, .2), 5)

def arch_stones(H, F, h, th=.25, out=.11):      # ซุ้มหินเรียงก้อนรอบประตู
    r = h['w'] / 2 - .014; k = h.get('k', 1); sp = h['y'] + h['h'] - h['w'] / 2 * k; rk = h['w'] / 2 * k - .014; nv = 11 if H.hi else 5
    q = lambda i: vm(SLAB, .82 + .32 * ((i * 37 + 11) % 17) / 16)
    nj = max(1, round((sp - h['y']) / .40)); jh = (sp - h['y']) / nj; i = 0
    for j in range(nj):
        for s in (-1, 1):
            w = th * (1.36 if (j + (s > 0)) & 1 else .96); a = h['x'] + s * r; e = .008 * ((j * 3 + i) % 3)
            H.hexa(lambda u, v, t: F(a + s * w * u, h['y'] + j * jh + .007 + (jh - .014) * v, mix(-.14, out + e, t)), .03, 20, q(i * 3 + j), ('z-',), 36, .7); i += 1
    g = .008 / r
    for j in range(nv):
        a0 = math.pi * (1 - j / nv) - g; a1 = math.pi * (1 - (j + 1) / nv) + g; ks = j == (nv - 1) // 2
        w = th * (1.45 if ks else 1.12 if j & 1 else .96); e = .05 if ks else .007 * (j % 3)
        def G(u, v, t, a0=a0, a1=a1, w=w, e=e):
            a = mix(a0, a1, u); R_ = v * w; return F(h['x'] + math.cos(a) * (r + R_), sp + math.sin(a) * (rk + R_), mix(-.14, out + e, t))
        H.hexa(G, .03, 20, q(j * 5 + 2), ('z-',), 36, .7)

def chimney(H, x, z, w, d, y0, y1, group):
    I = lambda a, b, c: (a, b, c); hi = H.hi; col = (.55, .46, .42)
    H.box(I, x - w + .03, x + w - .03, y0, y1 - .02, z - d + .03, z + d - .03, 0, 20, vm(col, .6), ('y-',))
    if hi:
        y = y1 - .34; row = 0
        faces = [(Fz(z - d + .03, x), w), (Fz(z + d - .03, x, 1), w), (lambda a, yy, o: (x + w - .03 + o, yy, z + a), d), (lambda a, yy, o: (x - w + .03 - o, yy, z - a), d)]
        while y > y0 + .1:
            h = .22
            for F, hw in faces:
                m = 0 if row & 1 else .14
                cuts = [-hw - .0, m - .04 if row & 1 == 0 else .06, hw]
                for a, b in zip(cuts, cuts[1:]): stone(H, F, a + .01, b - .01, y - h + .012, y - .012, .035, vm(col, 1.0 + .12 * H.rr(-1, 1)), .025)
            y -= h; row += 1
    H.box(I, x - w - .06, x + w + .06, y1 - .34, y1 - .22, z - d - .06, z + d + .06, .035, 20, vm(SLAB, .92), jit=.008)
    H.box(I, x - w - .02, x + w + .02, y1 - .22, y1, z - d - .02, z + d + .02, .03, 20, vm(col, 1.05))
    H.box(I, x - w - .10, x + w + .10, y1 - .01, y1 + .13, z - d - .10, z + d + .10, .05, 20, SLAB, jit=.012)
    for i, (dx, hh) in enumerate(((-.15, .46), (.16, .34))):
        H.lathe((x + dx, y1 + .12, z + (.02 if i else -.03)), [(.14, 0), (.11, .09), (.10, hh - .06), (.14, hh - .03), (.14, hh + .02), (.095, hh + .02), (.085, hh - .10)], 10 if hi else 5, (.56, .27, .17), 0, sm=35)
    H.M.append((x, y1 + .75, z))

def barrel(H, x, z, s=1):
    n = 10 if H.hi else 5; c = (x, 0, z); C = vm(WOOD2, 1.15)
    pr = [(.262, -.02), (.318, .16), (.345, .34), (.350, .42), (.345, .50), (.318, .68), (.276, .82), (.262, .84), (.236, .84), (.232, .775)] if H.hi else [(.262, -.02), (.348, .42), (.264, .84)]
    for i in range(n):      # แผ่นไม้ข้างถัง สีสลับ
        a, b = i / n * TAU, (i + 1) / n * TAU
        for (r0, y0), (r1, y1) in zip(pr, pr[1:]):
            P = lambda a, r, y: (x + math.cos(a) * r * s, y * s, z + math.sin(a) * r * s)
            H.poly([P(a, r0, y0), P(b, r0, y0), P(b, r1, y1), P(a, r1, y1)], (math.cos((a + b) / 2), 0, math.sin((a + b) / 2)), 8, vm(C, .86 + .26 * ((i * 5) % 7) / 6), [(y0, i * .3), (y0, i * .3 + .2), (y1, i * .3 + .2), (y1, i * .3)], 40)
    H.lathe(c, [(1e-5, .76 * s), (.232 * s, .775 * s)], n, vm(C, .7), 8)
    for y, w in (((.075, .298), (.235, .336), (.60, .336), (.735, .306)) if H.hi else ((.235, .345), (.60, .345))):
        H.lathe(c, [((w - .002) * s, (y - .026) * s), ((w + .02) * s, (y - .02) * s), ((w + .02) * s, (y + .02) * s), ((w - .004) * s, (y + .026) * s)], n, IRON, 13, sm=25)

def pot(H, x, z, s, kd, fl=0):
    n = 9 if H.hi else 5; c = (x, 0, z); col = (.62, .29, .17)
    pr = [(.115, 0), (.135, .02), (.175, .24), (.182, .27), (.205, .275), (.21, .335), (.195, .35), (.172, .345), (.17, .30), (1e-5, .30)] if H.hi else [(.115, 0), (.18, .27), (.207, .345), (1e-5, .30)]
    H.lathe(c, [(r * s, y * s) for r, y in pr], n, col, 0, sm=35)
    if kd == 0: H.posy((x, .32 * s, z), (.20 * s, 0, 0), (0, 0, .20 * s), .27 * s, fl, 12 if H.hi else 4, 15 if H.hi else 7)
    else:
        H.sweep([(x, .3 * s, z), (x + .02, .72 * s, z)], .035, .035, WOOD2)
        R_ = .27 * s
        for i in range(70 if H.hi else 14):
            y = 1 - 2 * (i + .5) / (70 if H.hi else 14); a = i * 2.39996; q = math.sqrt(1 - y * y); d = (math.cos(a) * q, y, math.sin(a) * q)
            p = va((x + .02, .74 * s, z), d, R_ * .78); X = vn(vx(d, (.1, 1, .05))); Y = vx(X, d); sz = R_ * (.45 if H.hi else .8)
            H.leaf(p, vm(X, sz), vm(Y, sz), 3, d, vm((.25, .46, .16), .7 + .5 * (y + 1) / 2), .4)
        if H.hi:
            for i in range(7):
                a = i * 2.4; e = .9 - i * .21; q = math.sqrt(1 - e * e); d = (math.cos(a) * q, e, math.sin(a) * q)
                H.bloom(va((x + .02, .74 * s, z), d, R_ * .96), d, .05 * s, (.96, .60, .74), (.98, .86, .42), 5)

# ---------- ของบนม้านั่ง ----------
def basket(H, p, r):      # ตะกร้าสานมีหูหิ้ว ใส่แอปเปิล
    x, y, z = p; n = 10 if H.hi else 6; C = (.66, .47, .24)
    for i in range(4 if H.hi else 2):
        k = 4 if H.hi else 2; y0 = i / k * r; y1 = (i + 1) / k * r; q = lambda v: r * (.72 + .28 * v / r)
        H.lathe(p, [(q(y0), y0), (q((y0 + y1) / 2) + .012, (y0 + y1) / 2), (q(y1), y1)], n, vm(C, .82 + .30 * (i & 1)), 8, sm=30)
    H.lathe(p, [(r + .012, r - .015), (r + .02, r + .01), (r - .02, r + .012), (1e-5, r - .05)], n, vm(C, 1.1), 8)
    H.tube([(x - math.cos(i / 8 * math.pi) * r, y + r + math.sin(i / 8 * math.pi) * r * .95, z) for i in range(9)], .014, 4, vm(C, .8), 8)
    for i in range(4 if H.hi else 2): a = i * 1.7; H.ball((x + math.cos(a) * r * .42, y + r - .01, z + math.sin(a) * r * .42), .055, (.74, .16, .10) if i % 3 else (.55, .62, .18), 0, 6)
def blanket(H, F, a, y, o, w):      # ผ้าห่มพับ ลายคาด
    for k in range(3):
        for i, (u0, u1) in enumerate(((0, .18), (.18, .30), (.30, .70), (.70, .82), (.82, 1))):
            H.box(F, a - w / 2 + w * u0 + k * .008, a - w / 2 + w * u1 + k * .008, y + k * .045, y + .042 + k * .045, o + k * .012, o + .28 - k * .012, 0, 0, (.93, .86, .68) if i & 1 else (.70, .17, .14), ('y-',) + (('x-',) if i else ()) + (('x+',) if i < 4 else ()))
            if not H.hi: break
        if not H.hi: break
def can(H, p, k=1):      # บัวรดน้ำสังกะสี
    x, y, z = p; C = (.42, .52, .55); n = 10 if H.hi else 6
    H.lathe(p, [(.11 * k, 0), (.12 * k, .02), (.112 * k, .21 * k), (.122 * k, .23 * k), (.10 * k, .235 * k), (1e-5, .20 * k)], n, C, 13, sm=30)
    H.tube([(x, y + .06 * k, z + .09 * k), (x, y + .17 * k, z + .21 * k), (x, y + .27 * k, z + .30 * k)], lambda t: (.032 - .014 * t) * k, 5, C, 13)
    H.lathe((x, y + .28 * k, z + .31 * k), [(1e-5, -.02), (.04 * k, 0), (1e-5, .012)], 6, vm(C, .8), 13)
    H.tube([(x, y + .22 * k, z + .05 * k), (x, y + .33 * k, z - .01 * k), (x, y + .30 * k, z - .12 * k), (x, y + .14 * k, z - .13 * k), (x, y + .08 * k, z - .09 * k)], .013 * k, 4, C, 13)

def herbs(H, x, y, z, n=3):      # ช่อสมุนไพรตากแห้ง
    for k in range(n):
        X = x + (k - (n - 1) / 2) * .17; L = .16 + .06 * (k % 2)
        H.tube([(X, y, z), (X, y - .10, z)], .006, 3, (.55, .42, .25), 0)
        col = [(.36, .42, .16), (.50, .34, .55), (.62, .46, .20)][k % 3]
        for i in range(14 if H.hi else 4):
            a = i * 2.4; d = (math.cos(a) * .35, -1, math.sin(a) * .35); d = vn(d); Y = vm(d, L * .5); X_ = vn(vx(d, (.3, .1, 1)))
            H.leaf(va((X, y - .10, z), Y), vm(X_, .045), Y, 3, (0, .3, -1), vm(col, H.rr(.8, 1.2)), .25)

def weathervane(H, x, y, z):      # เสาเหล็ก ลูกศรยาว หัวกับหางชุบทอง
    H.sweep([(x, y - .1, z), (x, y + .80, z)], .035, .035, IRON, 13)
    for a, b in (((-.18, .26, 0), (.18, .26, 0)), ((0, .26, -.18), (0, .26, .18))):
        H.sweep([va((x, y, z), a), va((x, y, z), b)], .018, .018, IRON, 13, (0, 1, 0))
        if H.hi:
            for p in (a, b): H.ball(va((x, y, z), p), .028, GOLD, 13, 6)
    Y = y + .66
    H.sweep([(x - .46, Y, z), (x + .40, Y, z)], .026, .026, IRON, 13, (0, 1, 0))
    for poly in ([(.36, -.11), (.60, 0), (.36, .11), (.41, 0)], [(-.34, 0), (-.48, .14), (-.62, .14), (-.50, 0), (-.62, -.14), (-.48, -.14)]):
        for s in (-1, 1): H.poly([(x + u, Y + v, z + s * .012) for u, v in poly], (0, 0, s), 13, GOLD, None, 10, 0)
    H.ball((x, y + .84, z), .05, GOLD, 13, 8)

# ---------- เพิงหน้าประตู: จั่วเล็กมุงกระเบื้อง บนค้ำยันแกะสลักสองตัว ----------
def hood(H, P, z0, top, hw, dep, col, brk=WOOD2, sc=1):
    D3 = lambda a, b, c: (c, b, a); zf = z0 - dep
    Q = Roof(zf, z0 + .12, -hw + .12, hw - .12, top - .42, .40, .13, sg=.10, fl=.10, T=D3)
    if H.hi: roof(H, Q, col, 'hood', fin=2, ridge=True, under=True, moss=0, barge=False)
    for s in (-1, 1):
        for t in ((0, .5), (.5, 1)) if not H.hi else ():
            H.poly([Q.P(s, x, v) for x, v in ((Q.X0, t[0]), (Q.X1, t[0]), (Q.X1, t[1]), (Q.X0, t[1]))], Q.dirT(Q.N(s, 0, .5)), 11, col, [(0, 6), (1, 6), (1, 7), (0, 7)], 40, .5, 'hood')
        H.sweep([Q.P(s, Q.X0, i / 2, .06) for i in range(3)], .13, .07, WOOD2, 8, Q.dirT((1, 0, 0)), False, 0)
    ye = Q.RY(zf, 1) - .16
    for s in (-1, 1):
        x = s * (hw - .12)
        H.sweep([(x, ye, z0), (x, ye, zf + .02)], .09, .10, brk, 8, (0, 1, 0))
        H.sweep([(x, ye - .66, z0 - .05), (x, ye - .38, z0 - .10), (x, ye - .17, z0 - .30), (x, ye - .06, z0 - .56), (x, ye - .04, zf + .12)], lambda t: .12 - .04 * t, .09, brk, 8, (1, 0, 0))
        H.sweep([(x, ye - .80, z0 - .03), (x, ye + .02, z0 - .03)], .09, .10, brk, 8, (0, 0, 1))
        if H.hi:      # ม้วนแกะสลักในช่องค้ำ
            H.tube([(x, ye - .25 + math.sin(t) * (.12 - .012 * t), z0 - .20 - math.cos(t) * (.12 - .012 * t)) for t in [i * .55 for i in range(10)]], .02, 4, brk, 8)
    H.sweep([(-hw + .12, ye + .02, zf + .03), (hw - .12, ye + .02, zf + .03)], .09, .09, brk, 8, (0, 1, 0))
    H.lathe((0, Q.RY(zf, 0) + .10, zf - .12), [(.035, -.05), (.06, .03), (.022, .08), (.05, .13), (1e-5, .26)], 6, GOLD, 13)
    P.grid(H.shell('hood'), .2, True)

def woodpile(H, F, a0, a1, h, out=.42):
    r = .11 if H.hi else .175; n = int((a1 - a0) / (2 * r)); m = int(h / (r * 1.75)); o = vs(F(0, 0, 1), F(0, 0, 0))
    for j in range(m):
        for i in range(n - (j & 1)):
            a = a0 + r * (2 * i + 1 + (j & 1)); y = r + j * r * 1.75; q = r * H.rr(.84, 1.0); e = out + H.rr(-.05, .03); k = 6 if H.hi else 4; c = vm(WOOD2, H.rr(.75, 1.2))
            P = lambda t, z, rr_=q: F(a + math.cos(t) * rr_, y + math.sin(t) * rr_, z)
            for l in range(k):
                t0, t1 = l / k * TAU, (l + 1) / k * TAU
                H.poly([P(t0, .02), P(t1, .02), P(t1, e), P(t0, e)], vs(P((t0 + t1) / 2, 0), F(a, y, 0)), 8, c, [(0, t0 * q), (0, t1 * q), (e, t1 * q), (e, t0 * q)], 50)
            col = vm((.95, .72, .45), H.rr(.8, 1.12))
            H.poly([P(l / k * TAU, e) for l in range(k)], o, 0, vm(c, .9), None, 10, .2)
            H.poly([P(l / k * TAU + .5, e + .004, q * .76) for l in range(k if H.hi else 0)], o, 0, col, None, 10, 0)

# ====================== แบบ 0: กระท่อมโครงไม้ มีปีกหิน หลังคาเกล็ดแดง ======================
def house0(P):
    H = House(P, 7); hi = H.hi; I = lambda a, b, c: (a, b, c)
    dr = dict(x=0, y=.30, w=1.0, h=2.08); wA = dict(x=-1.78, y=1.20, w=.72, h=1.08); wB = dict(wA, x=1.78); wR = dict(x=.1, y=1.20, w=.74, h=1.08)
    wk = dict(x=-1.1, y=1.24, w=.70, h=1.0); wk2 = dict(wk, x=1.25); gw = dict(x=0, y=4.22, r=.25)
    R = Roof(-2.6, 2.6, -1.9, 1.9, 2.95, 2.35, .50, sg=.27, fl=.27, wob=.075)
    ux = lambda x: R.RY(x, abs(1.9 - R.zm) / R.hw) - .12; uz = lambda a, X: R.RY(X, min(1, abs(a - R.zm) / R.hw)) - .12
    front, back, right, left = Fz(-1.9), Fz(1.9, 0, 1), Fx(2.6, 1), Fx(-2.6, -1)
    wall(H, front, -2.6, 2.6, .55, lambda a: ux(a), [dr, wA, wB], 11, PLAS)
    wall(H, back, -2.6, 2.6, .55, lambda a: ux(-a), [wk, wk2], 11, PLAS, uo=7)
    wall(H, right, -1.9, 1.9, .55, lambda a: uz(a, 2.6), [wR, gw], 11, PLAS, uo=13, xs=(0,))
    wall(H, left, -1.9, 1.9, .55, lambda a: uz(-a, -2.6), [], 11, PLAS, uo=19, xs=(0,))
    # ฐานหินรอบบ้าน
    for F, a0, a1, holes in ((Fz(-2.01), -2.71, 2.71, [dr]), (Fz(2.01, 0, 1), -2.71, 2.71, []), (Fx(2.71, 1), -2.01, 2.01, []), (Fx(-2.71, -1), -2.01, 2.01, [])):
        wall(H, F, a0, a1, -.5, .60, [dict(x=0, y=-.6, w=1.12, h=1.3, k=0)] if holes else [], 20, vm(STONE, .62) if hi else STONE, .11) if hi else wall(H, F, a0, a1, -.5, .60, [dict(x=0, y=-.6, w=1.12, h=1.3, k=0)] if holes else [], 2, STONE, .11)
        if hi: courses(H, F, a0, a1, -.14, .57, holes, .035, STONE, .36, .52)
        for p, q in cut(a0, a1, [(-.62, .62)] if holes else []):      # หินขอบบนลาด
            n = max(1, round((q - p) / .55)) if hi else 1
            for i in range(n):
                u0 = mix(p, q, i / n) + .006; u1 = mix(p, q, (i + 1) / n) - .006
                H.hexa(lambda u, v, w: F(mix(u0, u1, u), .57 + v * (.11 - .065 * w), mix(-.14, .06, w)), .018 if i & 1 else 0, 20, vm(SLAB, H.rr(.82, 1.02)), ('z-', 'y-'))
    for x in (-2.6, 2.6):      # เสามุม
        for z in (-1.9, 1.9):
            H.sweep([(x, .62, z), (x + H.rr(-.01, .01), 1.8, z), (x, 2.98, z)], .22, .22, WOOD, 8, (0, 0, 1))
    y0, y1 = .74, 2.90
    timbers(H, front, [dr, wA, wB], [('r', y0, -2.52, 2.52, .18), ('r', y1, -2.52, 2.52, .19), ('p', -.93, y0, y1, .13), ('p', .93, y0, y1, .13), ('p', -2.36, y0, y1, .11), ('p', 2.36, y0, y1, .11), ('p', 0, y0, y1, .11), ('b', -2.34, 2.34, -1.86, 2.84, .09, .10), ('b', 2.34, 2.34, 1.86, 2.84, .09, -.10)])
    timbers(H, right, [wR, gw], [('r', y0, -1.82, 1.82, .18), ('r', y1, -1.82, 1.82, .18), ('p', -.86, y0, y1, .13), ('p', 1.06, y0, y1, .13), ('r', 1.62, -1.82, -.86, .11), ('r', 1.62, 1.06, 1.82, .11), ('b', -1.78, 2.10, -.94, 2.82, .11, .12), ('b', 1.14, 2.82, 1.78, 2.10, .11, .10), ('p', .1, y0, y1, .11), ('r', 3.74, -1.24, 1.24, .13), ('p', 0, y1, 5.00, .12), ('b', -1.66, 2.98, -.95, 3.70, .11, .10), ('b', .95, 3.70, 1.66, 2.98, .11, .10)])
    timbers(H, back, [wk, wk2], [('r', y0, -2.52, 2.52, .18), ('r', y1, -2.52, 2.52, .18), ('p', -1.95, y0, y1, .13), ('p', -.25, y0, y1, .13), ('p', .42, y0, y1, .13), ('p', 2.08, y0, y1, .13), ('b', -.18, .82, .35, 2.82, .11, 0)])
    timbers(H, left, [], [('r', y1, -1.82, 1.82, .18), ('p', -1.5, y0, y1, .13), ('p', 1.5, y0, y1, .13), ('r', 4.06, -.92, .92, .13), ('p', 0, 4.06, 5.00, .12)])
    window(H, right, gw)
    roof(H, R, ROOF, 'main', fin=0, gut=(1,))
    for x in (R.X0 + .03, R.X1 - .03):      # หัวแปโผล่ใต้ปั้นลม
        for t in (0, .5, .9):
            for s in ((1,) if t == 0 else (-1, 1)):
                y = R.RY(x, t) - .22; z = R.zm + s * R.hw * t; H.sweep([(x - math.copysign(.6, x), y, z), (x, y, z)], .12, .13, vm(WOOD, 1.2), 8, (0, 0, 1))
    weathervane(H, -.9, R.RY(-.9, 0) + .14, 0)
    # ประตู
    arch_stones(H, front, dr, out=.13); door(H, front, dr)
    for x0, x1, yt, z0, z1, n in ((-.80, .80, .295, -2.60, -1.80, 3), (-1.02, 1.02, .145, -3.02, -2.55, 4)):
        for i in range(n if hi else 1):
            a = mix(x0, x1, i / (n if hi else 1)); b = mix(x0, x1, (i + 1) / (n if hi else 1))
            H.box(I, a + .008, b - .008, -.35, yt + H.rr(-.012, .006), z0 + H.rr(-.03, .02), z1, .045, 20, vm(SLAB, H.rr(.84, 1.04)), ('y-',), jit=.012)
    H.box(I, -.56, .56, -.35, .292, -1.90, -1.70, 0, 20, vm(SLAB, .72), ('y-', 'z+'))
    lantern(H, front, .92, 2.10, .34, .85)
    herbs(H, -.93, 2.76, -2.07, 3)
    window(H, front, wA, sh=SHUT, box=1); window(H, front, wB, sh=SHUT, box=0); window(H, right, wR, sh=SHUT, box=4); window(H, back, wk, sh=SHUT); window(H, back, wk2, sh=SHUT, box=3)
    # หน้าต่างบนหลังคา
    zf = -1.74; D3 = lambda a, b, c: (c, b, a); w = dict(x=0, y=3.44, w=.58, h=.80)
    Q = Roof(zf - .02, .30, -.62, .62, 4.36, .82, .22, T=D3, sg=.10)
    roof(H, Q, ROOF, 'dorm', fin=2, ridge=True, under=True, moss=0)
    H.lathe((0, Q.RY(zf - .24, 0) + .08, zf - .26), [(.04, -.04), (.07, .04), (.03, .09), (.08, .16), (.02, .26), (1e-5, .36)], 6, GOLD, 13)
    F = Fz(zf); wall(H, F, -.62, .62, 3.10, lambda a: Q.RY(zf, abs(a) / Q.hw) - .10, [w], 11, PLAS, .12, 3, (0,))
    for s in (-1, 1):
        Fs = Fx(.62 * s, s); a0, a1 = (zf, .2) if s > 0 else (-.2, -zf); wall(H, Fs, a0, a1, 3.10, 4.42, [], 11, PLAS, .12, 5)
    for x in (-.62, .62): H.sweep([(x, 3.12, zf), (x, 4.38, zf)], .13, .13, WOOD, 8, (0, 0, 1))
    timbers(H, F, [w], [('r', 4.40, -.56, .56, .10), ('p', 0, 4.38, 4.98, .09), ('b', -.50, 4.46, -.06, 4.86, .07, .06), ('b', .50, 4.46, .06, 4.86, .07, -.06)])
    window(H, F, w, arch=False)
    H.warp = lambda p: (p[0] + max(0, p[1] - 3.7) * .085, p[1], p[2] - max(0, p[1] - 3.7) * .035)      # ปล่องเอียงนิดๆ
    chimney(H, 1.8, .80, .35, .33, 2.9, 5.72, 'main'); H.warp = None; H.M[-1] = (H.M[-1][0] + .2, H.M[-1][1], H.M[-1][2] - .08)
    hood(H, P, -1.9, 3.10, 1.02, .78, ROOF)
    # ---------- ปีกหิน ----------
    w = dict(x=-3.62, y=.98, w=.64, h=.88); w2 = dict(x=.15, y=1.05, w=.44, h=.62); sc = (.58, .55, .54)
    q = Roof(-4.6, -2.75, -1.4, 1.4, 1.98, 1.42, .32, wob=.03)
    roof(H, q, ROOF, 'wing', fin=2, gut=(), moss=1)
    vx_ = lambda x: q.RY(x, abs(1.4) / q.hw) - .12
    Ff, Fb, Fl = Fz(-1.4), Fz(1.4, 0, 1), Fx(-4.6, -1)
    mort = vm(sc, .58) if hi else sc; mm = 20 if hi else 2
    wall(H, Ff, -4.6, -2.55, -.5, lambda a: min(2.08, vx_(a)), [w], mm, mort)
    wall(H, Fb, 2.55, 4.6, -.5, lambda a: min(2.08, vx_(-a)), [], mm, mort)
    wall(H, Fl, -1.4, 1.4, -.5, 2.08, [w2], mm, mort)
    if hi:
        courses(H, Ff, -4.56, -2.72, -.12, 1.97, [w], .045, sc, .28, .50, pad=.10)
        courses(H, Fb, 2.72, 4.56, -.12, 1.97, [], .045, sc, .30, .58)
        courses(H, Fl, -1.36, 1.36, -.12, 2.02, [w2], .045, sc, .28, .52, pad=.12)
    wall(H, Fl, -1.4, 1.4, 2.04, lambda a: q.RY(-4.6, min(1, abs(-a - q.zm) / q.hw)) - .10, [], 11, PLAS, .14, 5, (0,))
    timbers(H, Fl, [], [('r', 2.12, -1.36, 1.36, .17), ('p', 0, 2.1, 3.15, .12), ('b', -1.02, 2.20, -.10, 2.78, .10, .05), ('b', .10, 2.78, 1.02, 2.20, .10, .05)])
    # หินมุมปีก
    for sz in (-1, 1):
        n = 7 if hi else 3; y = -.4; hh = 2.36 / n
        for i in range(n):
            a, b = (.42, .26) if i & 1 else (.26, .42); x, z = -4.6, 1.4 * sz
            H.hexa(lambda u, v, w_: (x - (.075 - a * u), y + hh * (i + .03 + .94 * v), z + sz * (.075 - b * w_)), .035, 20, vm(SLAB, .82 + .26 * ((i * 5 + (sz > 0)) % 7) / 6), (), 36, .7)
    window(H, Ff, w, sh=SHUT, box=5, trim=SLAB, tm=20); window(H, Fl, w2, trim=SLAB, tm=20)
    # ---------- ของรอบบ้าน ----------
    pot(H, -1.12, -2.42, .95, 1, 1); pot(H, 1.16, -2.46, .80, 0, 2);
    barrel(H, -5.02, .6); barrel(H, 2.92, 1.72, .92)
    # ท่อน้ำลงถังมุมหลังขวา
    ye = R.RY(2.98, 1) - .17; H.tube([(2.98, ye, R.hw + .055), (2.90, ye - .25, 2.20), (2.86, ye - .55, 2.06), (2.86, 1.25, 2.06), (2.90, .98, 1.86)], .045, 6 if hi else 4, COPPER, 13, True)
    woodpile(H, Fz(1.4, -3.6, 1), -.85, .80, .90, .40)
    # ม้านั่งชิดผนังขวา + แมวนอน
    Fr = Fx(2.71, 1)
    for k in (0, 1): H.box(Fr, -1.55, -.35, .40, .455, .02 + k * .17, .17 + k * .17, .012, 8, vm(OAK, 1 + .1 * k), jit=.006)
    for a in (-1.45, -.45):
        H.sweep([Fr(a, -.03, .04), Fr(a, .41, .10)], .07, .07, WOOD2); H.sweep([Fr(a, -.03, .38), Fr(a, .41, .28)], .07, .07, WOOD2)
    if hi: basket(H, Fr(-1.22, .455, .20), .17); blanket(H, Fr, -.93, .455, .06, .38); can(H, Fr(-.55, .455, .20), 1.0)
    H.ivy(front, [(-2.50, .1), (-2.42, .9), (-2.52, 1.7), (-2.36, 2.5), (-1.9, 2.72)], [wA, wB, dr], 40)
    H.ivy(Fl, [(-.9, .05), (-.7, .8), (-.95, 1.6), (-.7, 2.2)], [w2], 40)
    H.flush()
    # ---------- ของแข็ง (เดินชน ยืนบน) ----------
    S = P
    S.box(0, 0, 0, 2.70, 2.00, -.5, 3.0)
    for g in ('main', 'wing', 'dorm'): S.grid(H.shell(g), .3 if g != 'dorm' else .22)
    S.box(-3.655, 0, 0, .945, 1.40, -.5, 2.0)
    S.box(0, -2.20, 0, .80, .40, -.35, .295, True); S.box(0, -2.785, 0, 1.02, .235, -.35, .145, True)
    S.box(1.88, .77, 0, .42, .42, 2.8, 5.90); S.cyl(1.96, .74, .19, 5.8, 6.30)
    S.cyl(-1.12, -2.42, .20, -.05, .95); S.cyl(1.16, -2.46, .17, -.05, .45)
    S.cyl(-5.02, .6, .33, -.3, .81, True); S.cyl(2.92, 1.72, .30, -.3, .75, True)
    S.box(-3.62, 1.64, 0, .84, .22, -.2, 1.0, True)
    S.box(2.91, -.95, 0, .19, .60, .36, .455)
    return H

MODELS = {'house0': house0}
