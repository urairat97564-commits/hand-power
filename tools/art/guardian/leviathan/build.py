# ปั้น Leviathan ทั้งตัว → leviathan.blend · python build.py (ต้องมี bpy numpy scipy xatlas pillow)
import sys, os; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import *
import head as H
# ---------- แนวลำตัว: s = ระยะจากจุดหมุนคอไปหาง (เมตร) ----------
LEN = 11.4; NS = 44; BS = np.concatenate([[0], np.cumsum(np.interp(np.arange(NS), [0, 8, 30, 43], [.16, .24, .29, .24]))]); BS *= LEN / BS[-1]
RS, RV = zip((0, .200), (.45, .190), (.9, .205), (1.6, .262), (2.6, .350), (3.6, .395), (4.8, .390), (6.2, .330), (7.8, .235), (9.4, .140), (10.6, .078), (11.4, .034))
from scipy.interpolate import PchipInterpolator; rad = PchipInterpolator(RS, RV)
BONES = [('root', None, (0, 0, 0), (0, .25, 0))] + [(f'spine{i:02d}', 'root' if i == 0 else f'spine{i - 1:02d}', (0, -BS[i], 0), (0, -BS[i + 1], 0)) for i in range(NS)] + [('head', 'spine00', (0, 0, 0), (0, .9, 0)), ('jaw', 'head', (0, H.HY, H.HZ), (0, .85, -.17)), ('tongue', 'jaw', (0, .30, -.14), (0, .62, -.13)), ('tongue2', 'tongue', (0, .62, -.13), (0, .84, -.10))]
def chain(nm, par, P): return [(f'{nm}{i}.{sd}', par if i == 0 else f'{nm}{i - 1}.{sd}', tuple(A(*P[i]) * A(g, 1, 1)), tuple(A(*P[i + 1]) * A(g, 1, 1))) for sd, g in (('R', 1), ('L', -1)) for i in range(len(P) - 1)]
near = lambda s: f'spine{int(np.argmin(np.abs(BS[:-1] - s))):02d}'
EAR = [(.225, -.02, .09), (.50, -.24, .20), (.78, -.52, .30)]; PEC = [(.24, -2.05, -.10), (.72, -2.38, -.24), (1.16, -2.86, -.30)]; PEL = [(.27, -6.25, -.12), (.56, -6.50, -.22), (.80, -6.80, -.26)]
WH = [(.085, .87, .02), (.22, .95, .0), (.42, .82, -.05), (.60, .52, -.08), (.70, .12, -.06), (.72, -.34, .0)]
BONES += chain('ear', 'head', EAR) + chain('pec', near(2.05), PEC) + chain('pel', near(6.25), PEL) + chain('whisk', 'head', WH)
BONES += [('fluke_up0', f'spine{NS - 3}', (0, -10.75, .03), (0, -11.35, .42)), ('fluke_up1', 'fluke_up0', (0, -11.35, .42), (0, -11.95, .80)), ('fluke_dn0', f'spine{NS - 3}', (0, -10.75, -.03), (0, -11.35, -.34)), ('fluke_dn1', 'fluke_dn0', (0, -11.35, -.34), (0, -11.9, -.62))]
M = Model('leviathan', BONES)
def wsp(s):      # น้ำหนักตามระยะ: ผสมสองข้อติดกันแบบนุ่ม
    s = np.clip(np.asarray(s, float), 0, LEN - 1e-6); c = (BS[:-1] + BS[1:]) / 2; i = np.clip(np.searchsorted(c, s) - 1, 0, NS - 2); t = np.clip((s - c[i]) / (c[i + 1] - c[i]), 0, 1); t = t * t * (3 - 2 * t); W = {}
    for j in range(NS):
        w = (i == j) * (1 - t) + (i + 1 == j) * t
        if w.any(): W[f'spine{j:02d}'] = w
    return W
def ring(s, w, lift=0.):      # ผิวลำตัว: w = มุมจากสันหลัง (0) ถึงท้อง (π) · หน้าตัดสูงกว่ากว้าง มีสันหลัง ท้องแบน
    r = rad(s); c, n = np.cos(w), np.sin(w); q = r + lift; z = q * (1.05 * c + .10 * np.exp(-(w / .32) ** 2)); z = np.where(c < 0, q * .97 * c, z); return np.stack([q * .93 * n, -s, z], -1)
# ---------- แถวเกล็ด (ระยะห่างแถวแปรตามรัศมี) ----------
UB = .735; NC = 9      # ท้องเริ่มที่ u=UB · NC เกล็ดต่อครึ่งวง
ROW = [.10]
while ROW[-1] < LEN - .25: ROW.append(ROW[-1] + .265 * float(rad(ROW[-1])) + .010)
ROW = np.array(ROW); NR = len(ROW); rowf = lambda s: np.interp(s, ROW, np.arange(NR))
hw = lambda y: np.where(y < .38, .80 + .20 * ss(-.1, .38, y), np.maximum(1 - (np.maximum(y - .38, 0) / .62) ** 1.7, 0) ** .72)      # ครึ่งความกว้างเกล็ด
def scales(s, u):      # ลายเกล็ดซ้อนที่จุดใดๆ → ความสูง 0..1, รหัส, ขอบ 0..1, y ในแผ่น, x
    f = rowf(s); best = np.full(len(s), -1.); idc = np.zeros(len(s)); X = np.zeros(len(s)); E = np.zeros(len(s)); cw = UB / NC; todo = np.ones(len(s), bool)
    for k in (2, 1, 0):      # แผ่นที่โคนอยู่หน้าสุดทับอยู่บนสุด
        r = np.floor(f) - k; y = (f - r) / 2.05; off = (r % 2) * .5; c = np.round(u / cw - off); c = np.maximum(c, 0); x = (u / cw - off - c) / .56; b = hw(y); ok = todo & (y >= 0) & (y <= 1) & (np.abs(x) < b) & (r >= 0); best[ok] = y[ok]; idc[ok] = hsh(r, c)[ok]; X[ok] = x[ok]; E[ok] = np.minimum((b - np.abs(x)) * .9, (1 - y) * 1.6)[ok]; todo &= ~ok
    y = np.maximum(best, 0); h = np.where(best < 0, 0, (.18 + .82 * y) * (1 - .55 * np.abs(X) ** 2.2) + .22 * np.exp(-(X / .13) ** 2) * ss(.1, .5, y)); return h, idc, np.where(best < 0, 0, np.clip(E * 4, 0, 1)), y, X
def spot(s, u):      # จุดเรืองแสงกลมไล่ขนาดเรียงข้างลำตัว (คืนความสว่าง 0..1)
    f = rowf(s); out = np.zeros(len(s)); cw = UB / NC; todo = np.ones(len(s), bool)
    for k in (2, 1, 0): r = np.floor(f) - k; y = (f - r) / 2.05; off = (r % 2) * .5; c = np.maximum(np.round(u / cw - off), 0); x = (u / cw - off - c) / .56; ok = todo & (y >= 0) & (y <= 1) & (np.abs(x) < hw(y)) & (r >= 0); z = np.choose((r % 6).astype(int), [1., .78, .60, .45, .32, 0.]) * (c == 6); hwm = .56 * cw * math.pi * rad(s); d = np.hypot(x * hwm, (y - .70) * 2.05 / np.maximum((rowf(s + .01) - rowf(s - .01)) / .02, 1e-3)); out[ok] = (ss(1., .72, d / np.maximum(.52 * z * hwm, 1e-5)) * (z > 0))[ok]; todo &= ~ok
    return out * ss(.8, 1.4, s) * ss(11., 9.6, s)
def scute(s, u):      # แผ่นท้อง
    f = rowf(s) / 1.0; q = f - np.floor(f); return q, hsh(np.floor(f), 7.)
DEEP, MID, CYAN, BELLY, IVORY = A(.040, .150, .430), A(.075, .400, .890), A(.28, .82, 1.0), A(.72, .88, .93), A(.88, .76, .50)
def skin(s, u, P, ao, scl=True):      # สีลำตัว
    n = len(s); h, i, e, y, x = scales(s, u); bl = ss(UB - .015, UB + .015, u); q, sid = scute(s, u); v = fbm(P, 2.2, 3) - .5; g = ss(.04, .62, u + v * .22)
    c = mix(mix(np.broadcast_to(DEEP, (n, 3)), MID, ss(0, .75, g)), CYAN * A(.8, .75, .8), ss(.72, 1.05, g) * .75); band = .5 + .5 * np.sin(s * 3.1 + 2.2 * v); c = c * (1 - .38 * (ss(.62, .95, band) * ss(.62, .2, u)))[:, None]      # หลังเข้ม ข้างฟ้า ลายคาดจาง
    c = c * (.70 + .52 * i)[:, None] * (.62 + .50 * ss(0, .9, y))[:, None]; c = mix(c, CYAN, .62 * ss(.45, .05, e) * ss(.35, .8, y) * (.45 + .55 * ss(.1, .5, u))); c = mix(c, DEEP * .5, .75 * (h <= 0))
    b = mix(np.broadcast_to(BELLY, (n, 3)), A(.40, .74, .92), ss(UB + .10, UB, u)) * (.80 + .22 * sid + .10 * (fbm(P, 9, 5) - .5))[:, None]; b = mix(b, A(.10, .34, .60), .8 * ss(.16, .0, q)); b = b * (.80 + .26 * ss(0, .8, q))[:, None]; c = mix(c, b, bl)
    r = rad(s); hh = np.where(bl > .5, (.10 + .90 * q ** .7) * .055 * r + .004 * r * np.sin(u * 160), h * .085 * r); hh = hh + .0012 * (fbm(P, 40, 7) - .5)
    gl = (h > 0) * spot(s, u) * (1 - bl); c = mix(c, A(.45, .95, 1.), gl * .8); gl = gl * .5; gl = np.maximum(gl, .20 * ss(.5, .05, e) * ss(.5, .9, y) * (1 - bl) * ss(.75, .35, u))      # เกล็ดเรืองแสงข้างลำตัว + ขอบเกล็ดเรืองจางๆ
    return dict(c=c, h=hh, g=gl, r=np.where(bl > .5, .42, .40 + .16 * (1 - y) + .06 * i))
# ---------- ลำตัว: 4 แถบภาพ ----------
CUT = [0, 2.75, 5.5, 8.35, LEN]; BW = 2040
for k in range(4):
    a, b = CUT[k], CUT[k + 1]; M.rect(f'body{k}', BW, (212, 236, 200, 132)[k], lambda D, a=a, b=b: skin(D['A'][:, 0], D['A'][:, 1], D['P'], D['ao']), pad=2)
    for lod, (ds, seg) in dict(h=(.085, 14), l=(.24, 6)).items():
        n = max(4, round((b - a) / ds)); S0 = []
        def fn(U, V): s = a + (b - a) * U; w = V * math.pi; return ring(s, w, -.004)
        P, F, uv = grid(n, seg, fn); s = a + (b - a) * uv[:, 0]; F = orient(P, F, np.stack([0 * s, -s, 0 * s], 1)); keep = np.ones(len(F), bool)
        M.add(Part(P, F, uv, f'body{k}', wsp(s), np.stack([s, uv[:, 1], 0 * s, 0 * s], 1), tag='body'), lod)
tipc = np.array([[0, -LEN + 0., 0]])
# แผ่นเกล็ด 3 มิติ: ใช้ภาพตำแหน่งเดียวกับผิวลำตัว
def plates():
    YS = np.array([0, .36, .70, 1.]); XS = np.array([-1, 0, 1.]); V, F, UVk, SS, KK = [], [], [], [], []; n = [0] * 4; VV = [[] for _ in range(4)]; cw = UB / NC
    for r in range(NR - 3):
        for c in range(NC + 1):
            off = (r % 2) * .5; uc = (c + off) * cw
            if uc > UB - .2 * cw: continue
            if c == 0 and off == 0: xs = np.array([0, .5, 1.])      # แผ่นกลางหลัง: ครึ่งเดียว
            else: xs = XS
            f = r + YS * 2.05; s = np.interp(f, np.arange(NR), ROW); 
            if s[-1] > LEN - .3: continue
            y, x = np.meshgrid(YS, xs, indexing='ij'); u = uc + x * hw(np.minimum(y, .965)) * .56 * cw; sg = s[:, None] + 0 * x; rr = float(rad(s[0])); jit = .75 + .5 * float(hsh(r, c, 3)); lift = rr * (.012 + (.135 * jit * y ** 1.25) + .055 * (1 - np.abs(x)) * ss(0, .3, y)) - rr * .035 * np.abs(x) * ss(.0, .4, y); lift[0] = -.02 * rr; k = min(3, int(np.searchsorted(CUT, s[0], 'right') - 1)); VV[k].append((sg.ravel(), u.ravel(), lift.ravel()))
    fq = []
    for i in range(3):
        for j in range(2): a = i * 3 + j; fq += [[a, a + 1, a + 4], [a, a + 4, a + 3]]
    fq = np.array(fq)
    for k in range(4):
        if not VV[k]: continue
        s, u, l = [np.concatenate(z) for z in zip(*VV[k])]; m = len(s) // 12; P = ring(s, u * math.pi, l); F = (fq[None] + np.arange(m)[:, None, None] * 12).reshape(-1, 3); F = orient(P, F, np.stack([0 * s, -s, 0 * s], 1)); a, b = CUT[k], CUT[k + 1]
        n1 = weldn(P, F, False); out = nrm(ring(s, u * math.pi, .05) - ring(s, u * math.pi, 0)); N = nrm(n1 * .55 + out * .6); M.add(Part(P, F, np.stack([(s - a) / (b - a), u], 1), f'body{k}', wsp(s), own=False, N=N, tag='plate'), 'h'); print('plates', k, m)
plates()
# แผ่นท้อง 3 มิติ
for k in range(4):
    a, b = CUT[k], CUT[k + 1]; S_, U_, L_, F_ = [], [], [], []; n = 0
    for r in range(NR - 3):
        if not a <= ROW[r] < b: continue
        s = np.array([ROW[r] - .02 * rad(ROW[r]), ROW[r + 1] + .05 * rad(ROW[r])]); u = np.linspace(UB + .012, 1, 5); sg, ug = np.meshgrid(s, u, indexing='ij'); l = np.array([0., .075])[:, None] * rad(ROW[r]) * (1 - .5 * ss(.82, UB, ug)); S_.append(np.minimum(sg, b).ravel()); U_.append(ug.ravel()); L_.append(l.ravel()); F_ += [[n + j, n + j + 1, n + j + 6] for j in range(4)] + [[n + j, n + j + 6, n + j + 5] for j in range(4)]; n += 10
    s, u, l = map(np.concatenate, (S_, U_, L_)); P = ring(s, u * math.pi, l); F = orient(P, np.array(F_), np.stack([0 * s, -s, 0 * s], 1)); rs = np.tile(np.r_[np.full(5, .04), np.full(5, .96)], len(s) // 10); f = np.repeat(rowf((s.reshape(-1, 10)[:, :1] + .03 * rad(s.reshape(-1, 10)[:, :1])).ravel()).round(), 10); st = np.interp(f + rs, np.arange(NR), ROW)
    M.add(Part(P, F, np.stack([np.clip((st - a) / (b - a), 0, 1), u], 1), f'body{k}', wsp(s), own=False, tag='scute'), 'h')
# ---------- หัว ----------
reset(); V, Q = H.clay(.0062).mesh(2); keep = lambda P: 1 - .75 * ss(.20, .07, np.linalg.norm(P - H.EYE, axis=1)) - .3 * ss(.35, .5, P[:, 1]); HW = lambda P: (lambda j, nk: {'jaw': j * (1 - nk), 'head': (1 - j) * (1 - nk), **{k: v * nk for k, v in wsp(np.maximum(-P[:, 1], 0)).items()}})(H.wjaw(P), ss(.02, -.16, P[:, 1]))
hv, hf = reduce(V, Q, 9500, keep=keep); hv, hf = hv, hf; c = hv[hf].mean(1); hf = hf[c[:, 1] > -.335]; ix, uf, uv, asp = unwrap(hv, hf); lvv, lf = reduce(V, Q, 1500, keep=keep); print('head', len(hf), len(lf), 'asp', asp)
TT = BVHTree.FromPolygons(hv.tolist(), hf.tolist())
def headpaint(D):
    P, N, a = D['P'], D['N'], D['ao']; n = len(P); y, z = P[:, 1], P[:, 2]; ax = np.abs(P[:, 0]); inn = (np.abs(z - H.mouthz(y)) < .085) & (y > .33) & (ax < .105 - .045 * ss(.6, .9, y)) & (a < .62); nk = ss(.02, -.10, y); ed, cid = cells(P * A(1, .62, 1), 27, 2); ed2, cid2 = cells(P * A(1, .7, 1), 58, 5); t = ss(.22, .52, y); e = mix(ed[:, None], ed2[:, None], t)[:, 0]; i = np.where(t > .5, cid2, cid); v = fbm(P, 6, 3) - .5
    up = ss(-.45, .75, N[:, 2] + v * .5); g = ss(.16, -.02, z + v * .06); c = mix(mix(np.broadcast_to(DEEP * 1.1, (n, 3)), MID, ss(.0, .7, g)), CYAN * A(.7, .72, .8), .55 * ss(.6, 1., g)); under = ss(-.10, -.75, N[:, 2]) * ss(-.13, -.19, z); c = mix(c, BELLY * .9, under); c = c * (.66 + .50 * i)[:, None]; c = mix(c, DEEP * .55, .8 * ss(.17, .03, e)); c = mix(c, CYAN, .22 * ss(.18, .30, e) * ss(.45, .2, e) * (1 - under)); hh = .0085 * ss(.0, .32, e) * (1 - .45 * t) + .002 * (fbm(P, 30, 4) - .5)
    br = ss(.075, .02, np.abs(z - (.235 - .20 * (y - .27))) + .5 * np.maximum(.13 - ax, 0)) * ss(.60, .5, y) * ss(-.1, .1, y); c = mix(c, DEEP * .7, .7 * br)      # คิ้วเข้ม
    lip = ss(.034, .012, np.abs(np.abs(z - H.mouthz(y)) - .045)) * ss(.30, .36, y); c = mix(c, A(.02, .05, .13), .75 * lip * (~inn)); d = np.linalg.norm((P - H.EYE) * A(1, .8, 1.25), axis=1); c = mix(c, A(.008, .015, .035), ss(.085, .052, d)); gl = .55 * ss(.105, .075, d) * ss(.066, .078, d) * 0
    st = np.abs(z - (.10 - .32 * (y - .55)) - .012 * np.sin(y * 30)) ; mk = ss(.011, .003, st) * ss(.50, .54, y) * ss(.80, .70, y) * (ax > .07); mk = np.maximum(mk, ss(.010, .003, np.abs(z - (.0 - .35 * (.30 - y) + .010 * np.sin(y * 40)))) * ss(.02, .08, y) * ss(.34, .28, y) * (ax > .15)); c = mix(c, A(.5, .95, 1.), mk * .85); gl = np.maximum(gl, mk)      # ลายเรืองแสงข้างแก้ม
    m = mix(np.broadcast_to(A(.30, .045, .075), (n, 3)), A(.60, .16, .20), ss(.2, .8, fbm(P, 14, 9))) * (.35 + .8 * ss(.30, .75, y))[:, None]; c = np.where(inn[:, None], m, c); hh = np.where(inn, .004 * np.sin(y * 130) * ss(.02, .05, ax), hh); no = np.linalg.norm((P - A(.088, .925, .082)) / A(.022, .036, .020), axis=1); c = mix(c, A(.005, .008, .02), ss(1.1, .6, no))
    s = np.maximum(-y, 0); w = np.arccos(np.clip(z / np.maximum(np.hypot(z, ax), 1e-6), -1, 1)) / math.pi; B = skin(s, w, P, a); c = mix(c, B['c'], nk); return dict(c=c, h=hh * (1 - nk) + B['h'] * nk, g=gl * (1 - nk), r=np.where(inn, .22, .36 + .12 * (1 - i)))
hw_, hh_ = 700, int(700 / asp); M.rect('head', hw_, hh_, headpaint); M.add(Part(hv[ix], uf, uv, 'head', HW(hv[ix]), N=weldn(hv, hf)[ix], tag='head'), 'h')
def lowmap(lv, lf, hv, ix, uf, uv):      # ตัวเบา: แยกจุดตามหน้า หา uv จากตัวละเอียด (ยึดเกาะผิวเดียวกันทั้งหน้า)
    P = hv[ix]; T = BVHTree.FromPolygons(P.tolist(), uf.tolist()); comp = np.arange(len(P))
    while True:
        c2 = comp.copy(); mn = comp[uf].min(1); [np.minimum.at(c2, uf[:, j], mn) for j in range(3)]
        if (c2 == comp).all(): break
        comp = c2
    fc = comp[uf[:, 0]]; TR = {}; C = lv[lf].mean(1); O = np.zeros((len(lf), 3, 2))
    def bary(p, t): a, b, c = P[uf[t]]; v0, v1, v2 = b - a, c - a, p - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; den = d00 * d11 - d01 * d01 + 1e-18; v = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den; return (1 - v - w) * uv[uf[t, 0]] + v * uv[uf[t, 1]] + w * uv[uf[t, 2]]
    for i, f in enumerate(lf):
        k = fc[T.find_nearest(Vector(C[i]))[2]]
        if k not in TR: j = np.nonzero(fc == k)[0]; TR[k] = (BVHTree.FromPolygons(P.tolist(), uf[j].tolist()), j)
        t, j = TR[k]
        for q in range(3): r = t.find_nearest(Vector(lv[f[q]])); O[i, q] = bary(np.array(r[0]), j[r[2]])
    return lv[lf].reshape(-1, 3), np.arange(len(lf) * 3).reshape(-1, 3), np.clip(O.reshape(-1, 2), 0, 1)
kk = lvv[lf].mean(1)[:, 1] > -.33; lp, lff, luv = lowmap(lvv, lf[kk], hv, ix, uf, uv); M.add(Part(lp, lff, luv, 'head', HW(lp), N=weldn(lvv, lf[kk])[lf[kk]].reshape(-1, 3), tag='head'), 'l')
# เบ้าตา
def eyepaint(D):
    q = D['A']; x, y, f = q[:, 0], q[:, 1], q[:, 2]; r = np.hypot(x, y); a = np.arctan2(y, x); c = mix(np.broadcast_to(A(1., .72, .14), (len(x), 3)), A(.95, .28, .02), ss(.35, .80, r) + .25 * np.sin(a * 21 + 2 * np.sin(a * 5)) * ss(.2, .5, r)); c = mix(c, A(.05, .02, .01), ss(.82, .92, r)); p = np.hypot(x / .20, y / .78); c = mix(c, A(.004, .004, .008), ss(1.12, .95, p)); c = np.where((f < 0)[:, None], A(.03, .02, .03), c); return dict(c=c, g=.55 * ss(.86, .7, r) * ss(1., 1.2, p) * (f > 0), r=.10)
M.rect('eye', 88, 88, eyepaint); ax_ = nrm(A(.92, .36, .10)); 
def eye(nu, nv):
    side = nrm(np.cross(A(0, 0, 1), ax_)); upv = np.cross(ax_, side); 
    def fn(U, V): t = V * 1.75; w = U * TAU; return H.EYE + H.ER * (np.cos(t)[:, None] * ax_ + (np.sin(t) * np.cos(w))[:, None] * side + (np.sin(t) * np.sin(w))[:, None] * upv)
    P, F, uv = grid(nu, nv, fn); d = (P - H.EYE) / H.ER; q = np.stack([d @ side, d @ upv, d @ ax_, 0 * d[:, 0]], 1); r = uv[:, 1]; w = uv[:, 0] * TAU; return Part(P, orient(P, F, np.repeat(H.EYE[None], len(P), 0)), np.stack([.5 + .5 * r * np.cos(w), .5 + .5 * r * np.sin(w)], 1), 'eye', {'head': np.ones(len(P))}, q, tag='eye')
M.add(eye(16, 7), 'h'); M.add(eye(8, 3), 'l')
# ---------- เขา หนาม ฟัน ----------
def hornpaint(D):
    u, v = D['uv'][:, 0], D['uv'][:, 1]; n = len(u); r = (u * 24 + .15 * np.sin(v * TAU)) % 1; k = ss(.0, .75, r) * ss(1., .9, r); c = mix(mix(np.broadcast_to(DEEP * 1.6 + .02, (n, 3)), IVORY, ss(.05, .42, u)), A(.97, .93, .80), ss(.55, 1., u)); fl = ns(np.stack([u * 6, v * 26, 0 * u], 1), 1, 3); c = c * (.70 + .30 * k + .22 * (fl - .5))[:, None]; return dict(c=c, h=.010 * k * ss(1, .5, u) + .002 * fl, r=.34 + .2 * (1 - k))
M.rect('horn', 480, 96, hornpaint)
def horn(C, r0, bone, nl=16, seg=9, half=False, lods='hl', w=None, rect='horn', pw=.8, mir=True):
    for l in lods:
        n, g = (nl, seg) if l == 'h' else (max(4, nl // 3), max(4, seg // 2)); t = np.linspace(0, 1, n + 1); c = bez(C, t); r = r0 * np.maximum(1 - t, 0) ** pw + .0008; rr = r * (1 + .07 * np.sin(t * 24 * TAU / 2) * (l == 'h')); P, F, uv = tube(c, rr, g, half=half); M.add(Part(P, F, uv, rect, {bone: np.ones(len(P))} if w is None else w(P), mir=mir, tag='horn'), l)
for C, r, n, g in (([(.080, .20, .160), (.12, -.38, .52), (.25, -1.15, .62), (.27, -1.95, 1.04)], .082, 30, 11), ([(.145, .16, .160), (.23, -.26, .42), (.44, -.86, .44), (.52, -1.50, .74)], .064, 24, 10), ([(.185, .12, .105), (.30, -.20, .24), (.44, -.66, .22), (.52, -1.14, .42)], .050, 18, 8), ([(.215, .08, .035), (.32, -.18, .03), (.41, -.56, -.02), (.42, -.90, .08)], .038, 14, 7)): horn(C, r, 'head', n, g)      # เขายาวลู่หลัง 4 คู่ไล่ขนาด
horn([(.170, .08, -.215), (.25, -.10, -.28), (.32, -.34, -.38), (.31, -.62, -.36)], .034, 'jaw', 12, 7)
for i, (y, z, l) in enumerate(((.52, .205, .075), (.40, .225, .11), (.27, .235, .15), (.13, .232, .21), (-.01, .215, .26))): horn([(0, y, z), (0, y - l * .35, z + l * .7), (0, y - l * 1.1, z + l * .95)], .016 + .06 * l, 'head', 6, 5, half=True)      # สันหนามกลางหัว
def toothpaint(D): u = D['uv'][:, 0]; return dict(c=mix(np.broadcast_to(A(.62, .50, .32), (len(u), 3)), A(.96, .94, .86), ss(.05, .45, u)), h=.001 * np.sin(D['uv'][:, 1] * TAU * 4), r=.18)
M.rect('tooth', 64, 32, toothpaint); T2 = BVHTree.FromPolygons(V.tolist(), Q.tolist())
def tooth(y, up, l, r, lean=.0):      # หาแนวเหงือกจากผิวจริง
    zm = H.mouthz(y) + .018 * math.sin(min(1, max(0, (y - .34) / .52)) * TAU); xs = np.interp(y, [.36, .62, .80, .90], [.142, .108, .080, .050]) - (.008 if up else .016); h = T2.ray_cast(Vector((xs, y, zm)), Vector((0, 0, 1 if up else -1)), .12)
    if h[0] is None: return
    p = np.array(h[0]); s = 1 if up else -1; tip = p + A(.10 * l + lean, .06 * l - .10 * l, -s * l); C = [p + A(0, 0, s * .014), p + (tip - p) * .5 + A(.012 * l / .05, .10 * l, 0), tip]; b = 'head' if up else 'jaw'; horn(C, r, b, 5, 6, rect='tooth', pw=.75, lods='h' if l < .05 else 'hl')
for y, l in ((.395, .030), (.445, .036), (.495, .044), (.545, .038), (.600, .056), (.655, .042), (.705, .060), (.760, .098), (.815, .058), (.862, .070), (.898, .044)): tooth(y, 1, l * (1.6 if y > .74 else 1.35), .011 + .095 * l)
for y, l in ((.42, .028), (.47, .036), (.525, .042), (.575, .036), (.630, .050), (.680, .040), (.735, .052), (.790, .076), (.835, .092), (.880, .046)): tooth(y, 0, l * (1.6 if y > .74 else 1.35), .010 + .095 * l)
# ลิ้น
def tongue(nu, nv):
    def fn(U, V): y = .30 + .50 * U; w = .062 * (1 - .75 * U ** 2.5) * np.sin(np.minimum(1, (1.02 - U) * 5) * math.pi / 2); a = V * math.pi; zc = -.125 + .012 * np.sin(U * 5) + .030 * U; return np.stack([w * np.sin(a), y, zc + .020 * np.cos(a) * (1 - .4 * U) - .010 * np.exp(-(a / .5) ** 2)], 1)
    P, F, uv = grid(nu, nv, fn); t = ss(.35, .75, uv[:, 0]); return Part(P, orient(P, F, np.stack([0 * uv[:, 0], P[:, 1], np.full(len(P), -.12)], 1)), uv, 'tongue', {'tongue': (1 - t) * ss(-.05, .2, uv[:, 0]), 'jaw': 1 - ss(-.05, .2, uv[:, 0]), 'tongue2': t * ss(-.05, .2, uv[:, 0])}, tag='tongue')
M.rect('tongue', 96, 40, lambda D: dict(c=mix(np.broadcast_to(A(.45, .07, .12), (len(D['uv']), 3)), A(.20, .10, .42), ss(.3, 1, D['uv'][:, 0])) * (.8 + .4 * ns(D['P'], 90))[:, None], h=.002 * ns(D['P'], 90), r=.2)); M.add(tongue(10, 6), 'h'); M.add(tongue(4, 3), 'l')
# ---------- ครีบ: ก้านหลายซี่ + พังผืดบางขอบหยัก ----------
def finpaint(D):
    x, v, e = D['A'][:, 0], D['A'][:, 1], D['A'][:, 2]; n = len(x); fr = np.abs(x - np.round(x)); P = np.stack([x * 1.5, v * 6, 0 * x], 1); w = fbm(P, 2, 11); c = mix(mix(np.broadcast_to(DEEP * 1.5, (n, 3)), MID * 1.05, ss(.08, .5, v + (w - .5) * .3)), A(.30, .88, 1.), ss(.52, 1.02, v + (w - .5) * .35)); vein = ss(.10, .0, np.abs(((x * 5 + 1.4 * v + .3 * np.sin(v * 9)) % 1) - .5)) * ss(.1, .4, v); c = c * (1 - .35 * vein)[:, None] * (.75 + .5 * w)[:, None]; rim = ss(.90, .985, v); c = mix(c, A(.75, .98, 1.), .7 * rim); return dict(c=c, h=.004 * vein + .010 * ss(.12, 0, fr), g=np.clip(.75 * rim + .22 * ss(.55, 1., v) + .10 * vein * ss(.5, .9, v), 0, 1), r=.28)
def raypaint(D): u = D['uv'][:, 0]; r = (u * 14) % 1; return dict(c=mix(mix(np.broadcast_to(DEEP * 1.3, (len(u), 3)), MID, ss(.0, .5, u)), A(.72, .92, .96), ss(.5, 1, u)) * (.75 + .3 * r)[:, None], h=.003 * r, g=.5 * ss(.8, 1, u), r=.35)
M.rect('ray', 256, 40, raypaint); M.rect('fin', 640, 250, finpaint)
def fan(R, r0, wt, nf=3, nv=8, sc=.16, depth=0., mir=True, web=.93, lods='hl', part=(0, 1)):      # R = ก้าน [จุดเบซิเยร์] · wt(P, i, v) = น้ำหนัก · sc = หยักขอบ · web = พังผืดยาวถึงไหนของก้าน
    m = len(R)
    for l in lods:
        f, g, ns_, sg = (nf, nv, 9, 5) if l == 'h' else (1, 3, 3, 3)
        for i in range(m): t = np.linspace(0, 1, ns_ + 1); c = bez(R[i], t); P, F, uv = tube(c, r0[i] * (1 - .92 * t ** .9), sg); M.add(Part(P, F, uv, 'ray', wt(P, np.full(len(P), float(i)), uv[:, 0]), mir=mir, tag='ray'), l)
        def fn(U, V):
            x = U * (m - 1); i = np.minimum(x.astype(int), m - 2); q = x - i; tt = V * web * (1 - sc * np.sin(math.pi * q)); T_ = np.array([[bez(R[a], z) for z in np.linspace(0, 1, 41)] for a in range(m)]); smp = lambda a, z: (lambda j, k: T_[a, j] * (1 - k)[:, None] + T_[a, np.minimum(j + 1, 40)] * k[:, None])(np.minimum((z * 40).astype(int), 39), z * 40 - np.minimum((z * 40).astype(int), 39)); p = smp(i, tt) * (1 - q)[:, None] + smp(i + 1, tt) * q[:, None]; return p
        P, F, uv = grid((m - 1) * f, g, fn); x = uv[:, 0] * (m - 1); M.add(Part(P, F, np.stack([part[0] + (part[1] - part[0]) * uv[:, 0], uv[:, 1]], 1), 'fin', wt(P, x, uv[:, 1]), np.stack([x, uv[:, 1], 0 * x, 0 * x], 1), mat='thin_fin', own=False, mir=mir, tag='fin'), l)
# ช่องครีบอบจากผืนต้นแบบเรียบ
P, F, uv = grid(8, 4, lambda U, V: np.stack([U * 1.6, V * .7, 0 * U], 1)); FM = Part(P + A(5, 0, 50), F, uv, 'fin', {'root': np.ones(len(P))}, np.stack([uv[:, 0] * 8, uv[:, 1], 0 * uv[:, 0], 0 * uv[:, 0]], 1), tag='tmp'); M.add(FM, 'h')
def limb(nm, J, base):      # น้ำหนักครีบคู่: โคน → กลาง → ปลาย ตามระยะบนแนวกระดูก
    J = [A(*p) for p in J]; ax = nrm(J[2] - J[0]); L = (J[2] - J[0]) @ ax; m = ((J[1] - J[0]) @ ax) / L
    def f(P, i, v): t = np.clip((P - J[0]) @ ax / L, -.2, 2); a = ss(m - .30, m + .30, t); b = ss(-.05, .16, t); return {**base(P, 1 - b), f'{nm}0.R': b * (1 - a), f'{nm}1.R': b * a}
    return f
hb = lambda P, w: {'head': w}
def sb(P, w): return {k: v * w for k, v in wsp(-P[:, 1]).items()}
def rays(o, dirs, bend, sp): return [[A(*o) + A(*s), A(*o) + A(*s) + A(*d) * .5 + A(*bend) * np.linalg.norm(d), A(*o) + A(*s) + A(*d)] for d, s in zip(dirs, sp)]
fan(rays((.215, .0, .06), [(.40, -.62, .66), (.62, -.72, .44), (.74, -.78, .18), (.70, -.78, -.10), (.54, -.68, -.34), (.34, -.52, -.46)], (.10, .06, .02), [(-.03, .02, .11), (0, .01, .07), (.01, 0, .03), (.01, 0, -.02), (0, .01, -.07), (-.02, .02, -.12)]), [.024, .026, .026, .024, .020, .016], limb('ear', EAR, hb), sc=.20)      # ครีบหูใหญ่
fan(rays((.22, -2.00, -.10), [(1.18, -.62, -.10), (1.14, -.98, -.18), (.96, -1.22, -.24), (.70, -1.30, -.24), (.42, -1.16, -.18), (.20, -.86, -.08)], (.06, .10, .06), [(0, .08, .02), (0, .02, .01), (0, -.05, 0), (0, -.12, -.01), (0, -.20, -.01), (-.01, -.28, 0)]), [.040, .036, .030, .026, .022, .018], limb('pec', PEC, sb), sc=.15)      # ครีบอก
fan(rays((.25, -6.20, -.13), [(.62, -.42, -.10), (.56, -.66, -.16), (.40, -.78, -.16), (.20, -.70, -.10)], (.04, .05, .03), [(0, .05, .02), (0, -.02, 0), (0, -.10, 0), (-.01, -.18, 0)]), [.026, .022, .018, .015], limb('pel', PEL, sb), sc=.15, nv=6)
# กระโดงหลัง: หนามยาวเอนหลัง มีพังผืดเชื่อมโคน
sd = [.52]
while sd[-1] < 10.5: sd.append(sd[-1] + .20 + .20 * float(rad(sd[-1])))
hgt = lambda s: float(np.interp(s, [0, .5, 1.2, 2.6, 4.5, 7, 9.5, 11], [.20, .26, .46, .56, .50, .40, .30, .20])); RR = []
for i, s in enumerate(sd): z = float(ring(np.array(s), np.array(0.))[2]) - .03; h = hgt(s) * (1.12 if i % 2 == 0 else .86); RR.append([A(0, -s, z), A(0, -s - .20 * h, z + .62 * h), A(0, -s - .80 * h, z + .98 * h)])
def dw(P, i, v): return wsp(np.interp(i, np.arange(len(sd)), sd))
for a in range(0, len(sd) - 1, 8): R_ = RR[a:a + 9]; fan(R_, [.055 * hgt(sd[a + j]) + .008 for j in range(len(R_))], lambda P, i, v, a=a: dw(P, i + a, v), mir=False, sc=.30, web=.70, nf=2, nv=5, part=(0, (len(R_) - 1) / 8))
# หางครีบใหญ่
tb = lambda nm: (lambda P, i, v: (lambda t, b: {**{k: q * (1 - b) for k, q in wsp(np.minimum(-P[:, 1], LEN - .01)).items()}, f'{nm}0': b * (1 - t), f'{nm}1': b * t})(ss(.42, .78, v), ss(.04, .30, v)))
fan([[A(0, -10.45, .07), A(0, -10.75, .50), A(0, -11.25, .92)], [A(0, -10.68, .06), A(0, -11.10, .46), A(0, -11.78, 1.08)], [A(0, -10.88, .05), A(0, -11.38, .36), A(0, -12.12, .92)], [A(0, -11.06, .04), A(0, -11.58, .22), A(0, -12.24, .58)], [A(0, -11.22, .02), A(0, -11.68, .08), A(0, -12.16, .20)]], [.030, .032, .028, .024, .018], tb('fluke_up'), mir=False, sc=.18, nf=3)
fan([[A(0, -10.45, -.07), A(0, -10.75, -.40), A(0, -11.22, -.70)], [A(0, -10.68, -.06), A(0, -11.10, -.36), A(0, -11.70, -.82)], [A(0, -10.88, -.05), A(0, -11.38, -.28), A(0, -12.02, -.70)], [A(0, -11.06, -.04), A(0, -11.58, -.16), A(0, -12.16, -.40)], [A(0, -11.22, -.02), A(0, -11.68, -.02), A(0, -12.16, .20)]], [.026, .028, .024, .020, .016], tb('fluke_dn'), mir=False, sc=.18, nf=3)
# หนวดยาว
wp = np.array(WH)
for l, (n, g) in dict(h=(26, 6), l=(8, 3)).items():
    from scipy.interpolate import CubicSpline; k = np.linspace(0, 1, len(wp)); cs = CubicSpline(k, wp); t = np.linspace(0, 1, n + 1); P, F, uv = tube(cs(t), .021 * (1 - .93 * t ** .8), g); q = uv[:, 0] * 5 - .5; j = np.clip(np.floor(q), 0, 3).astype(int); z = np.clip(q - j, 0, 1); M.add(Part(P, F, uv, 'ray', {f'whisk{i}.R': (j == i) * (1 - z) + (j + 1 == i) * z for i in range(5)}, tag='whisk'), l)
if __name__ == '__main__':
    P, F, uv = grid(4, 4, lambda U, V: np.stack([U * .8, V * .12, 0 * U], 1))
    for r in ('horn', 'ray', 'tooth'): P, F, uv = grid(4, 4, lambda U, V: np.stack([U * dict(horn=1.2, ray=.8, tooth=.06)[r], V * dict(horn=.24, ray=.10, tooth=.03)[r], 0 * U], 1)); M.add(Part(P + A(5, 0, 50), F, uv, r, {'root': np.ones(len(P))}, tag='tmp'), 'h')
    for p in M.P['h']:
        if p.rect in ('horn', 'ray', 'tooth') and p.tag != 'tmp': p.own = False
    M.bake(aorays=28); M.P['h'] = [p for p in M.P['h'] if p.tag != 'tmp']; M.J['h'] = M.join('h')
    acts = None
    try: import anim; acts = anim.build
    except ImportError as e: print('no anim', e)
    M.save(HD + '/leviathan.blend', actions=acts)
