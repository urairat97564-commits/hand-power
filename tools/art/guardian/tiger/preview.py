# ดูรูปปั้นสีเดียว: ตัว + ปีก/แผงคอแบบดินง่ายๆ (ของจริงทำในขั้นต่อไป) → $O/tiger/stage1.png
import sys, os, math, pickle; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import *
import body as B
from scipy.spatial import cKDTree
rng = np.random.default_rng(5)
# ---------- ปอยขนแผง: ใบหน้าตัดเลนส์ 6 จุด โค้งตัว S ปลายแหลม ----------
LT = np.array([0, .16, .33, .52, .72, .87]); LW = np.array([.62, .95, 1., .84, .54, .28]); LX = np.array([[1, 0], [.45, 1], [-.45, 1], [-1, 0], [-.45, -.8], [.45, -.8]], float)
def lock(p, n, d, L, W, lift=.18, curl=.10):      # → จุด หน้า (66 สามเหลี่ยม; หน้า 24 อันท้าย = ปลาย)
    d = nrm(d); s = nrm(np.cross(n, d)); u = np.cross(d, s); u = u if u @ n > 0 else -u; t = np.r_[LT, 1.]
    C = p - n * .025 + d * (L * t)[:, None] + u * (L * (lift * np.sin(t * math.pi * .75) - .09 * np.sin(t * TAU) * (t > .0)))[:, None] + s * (L * curl * t * t)[:, None]
    T = nrm(np.gradient(C, axis=0)); X = nrm(np.cross(T, u)); U = np.cross(X, T)
    V = [C[i] + X[i] * (LX[:, 0:1] * W * LW[i] / 2) + U[i] * (LX[:, 1:] * W * LW[i] * .19) for i in range(6)]; V = np.concatenate(V + [C[6:]])
    F = []
    for i in range(5):
        for j in range(6): a, b = i * 6 + j, i * 6 + (j + 1) % 6; F += [(a, b, b + 6), (a, b + 6, a + 6)]
    F += [(30 + j, 30 + (j + 1) % 6, 36) for j in range(6)]; F = np.array(F)
    if np.einsum('ij,ij->i', np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), V[F].mean(1) - C[np.minimum(F[:, 0] // 6, 6)]).sum() < 0: F = F[:, ::-1]
    return V, F
def sample(V, F, n):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; cr = np.cross(b - a, c - a); ar = np.linalg.norm(cr, axis=1); i = rng.choice(len(F), n, p=ar / ar.sum()); u, v = rng.random((2, n)); s = u + v > 1; u[s], v[s] = 1 - u[s], 1 - v[s]
    return a[i] + (b - a)[i] * u[:, None] + (c - a)[i] * v[:, None], nrm(cr[i])
# ปอยรอบหัว (พิกัดหัว ข้างขวา): โคน, ทิศ, ยาว, กว้าง, ปลายเขียว
CHEEK = [((.33, -.05, .02), (.45, -.89, .08), .28, .11, 0), ((.34, -.05, -.09), (.62, -.75, -.22), .36, .12, 0), ((.30, -.04, -.18), (.55, -.66, -.52), .32, .11, 0), ((.23, -.02, -.24), (.32, -.62, -.72), .22, .09, 0),
         ((.28, -.16, .10), (.40, -.88, .26), .36, .14, 0), ((.33, -.17, -.02), (.55, -.83, .0), .47, .17, 1), ((.29, -.18, -.16), (.62, -.66, -.43), .46, .16, 0), ((.19, -.14, -.27), (.36, -.62, -.70), .36, .14, 0),
         ((.22, -.30, .15), (.40, -.87, .30), .46, .16, 1), ((.27, -.30, .0), (.55, -.83, -.05), .56, .19, 0), ((.21, -.32, -.16), (.40, -.80, -.45), .52, .18, 0),
         ((.19, -.27, .24), (.40, -.83, .40), .36, .12, 0), ((.09, -.10, .34), (.18, -.84, .52), .24, .09, 0), ((.10, -.26, .31), (.18, -.85, .48), .34, .12, 0), ((.11, -.42, .23), (.22, -.90, .36), .42, .15, 0)]
CREST = [((0, -.01, .33), (0, -.45, .89), .19, .08, 0), ((0, -.11, .35), (0, -.62, .78), .29, .11, 0), ((0, -.22, .32), (0, -.70, .71), .40, .13, 1), ((0, -.34, .27), (0, -.80, .60), .44, .15, 0), ((0, -.48, .20), (0, -.86, .50), .46, .15, 1)]
def mane_meshes(surf):      # surf = [หัว, ตัว] (จุด, หน้า) → [(จุด, หน้า, สี)] ขาว + ปลายเขียว
    white, teal = [], []
    def put(q, tip): white.append((q[0], q[1][:42]) if tip else q); teal.append((q[0], q[1][42:])) if tip else 0
    HV, HF = surf[0]; hn = vn(HV, HF); ht = cKDTree(HV)
    for tab, sides in ((CHEEK, (1, -1)), (CREST, (1,))):
        for p, d, L, W, tip in tab:
            for m in sides:
                q = B.world(np.array([p], float) * A(m, 1, 1))[0]; i = ht.query(q)[1]; k = rng.uniform(.9, 1.1)
                up = tab is CREST; put(lock(HV[i], A(1, 0, 0) if up else hn[i], A(d[0] * m, d[1], d[2]), L * B.HS * k, W * B.HS * 1.1, 0 if up else .14, .02 if up else .08 * m * rng.uniform(-.4, 1.4)), tip)
    V, F = surf[1]; P, N = sample(V, F, 40000); x, y, z = P.T; ax = np.abs(x); L = np.zeros(len(P)); W = L.copy(); flow = np.tile(A(0, -1, -.25), (len(P), 1))
    def zone(m, l, w, fl):
        m = m & (L == 0); L[m] = l; W[m] = w; flow[m] = fl[m] if np.ndim(fl) == 2 else fl
    out = np.stack([np.sign(x) * .35, -np.ones(len(x)), -.3 * np.ones(len(x))], 1)
    neck = (y > .45) & (y < 1.12) & (z > .82)
    zone(neck & (z > 1.50) & (ax < .15), .32, .11, A(0, -1, .20))
    zone(neck & (z > 1.14) & (y > .60), .28, .09, out)
    zone((y > .66) & (z > .76) & (z <= 1.22) & (ax < .24) & (y < 1.14), .19, .075, A(0, -.3, -1))
    zone((np.linalg.norm(np.stack([ax - B.FL['elbow'][0], y - B.FL['elbow'][1], z - B.FL['elbow'][2]], 1), axis=1) < .14) & (y < .36), .17, .055, A(0, -1, -.45))
    zone((np.linalg.norm(np.stack([y - B.HL['hock'][1], z - B.HL['hock'][2]], 1), axis=1) < .12) & (y < -1.01) & (ax > .2), .13, .045, A(0, -.7, -.7))
    zone((z < .97) & (z > .70) & (y > -.40) & (y < .25) & (ax < .16) & (N[:, 2] < -.5), .14, .055, A(0, -1, -.25))
    zone((np.linalg.norm(np.stack([y - .36, z - 1.40], 1), axis=1) < .22) & (ax > .13) & (ax < .34), .22, .085, A(0, -1, .08))
    idx = np.nonzero(L > 0)[0]; rng.shuffle(idx); tree = cKDTree(P[idx]); dead = np.zeros(len(idx), bool); n = 0
    for j, i in enumerate(idx):
        if dead[j]: continue
        for k in tree.query_ball_point(P[i], L[i] * .39 + .012): dead[k] = True
        big = rng.random() > .25; k = rng.uniform(1.0, 1.3) if big else rng.uniform(.6, .8)
        up = z[i] > 1.50 and ax[i] < .15 and y[i] > .45; put(lock(P[i], A(1, 0, 0) if up else N[i], flow[i] + rng.normal(0, .10, 3) + (A(0, 0, .35) if up else 0), L[i] * k, W[i] * k * 1.1, 0 if up else .12, rng.uniform(-.14, .14) * (0 if up else 1)), L[i] > .25 and rng.random() < .10)
    T = B.tail_curve(60); Td = nrm(np.gradient(T, axis=0))      # พู่ปลายหางตามแนวโค้ง
    for s_, a, L_, W_ in ((48, 0, .32, .16), (48, 2.1, .32, .16), (48, 4.2, .32, .16), (53, 1.0, .36, .17), (53, 3.1, .36, .17), (53, 5.2, .36, .17), (58, 0, .34, .15), (58, 3.1, .28, .13)):
        e = nrm(np.cross(Td[s_], A(1, 0, 0))); nn = e * math.cos(a) + np.cross(Td[s_], e) * math.sin(a); put(lock(T[s_] + nn * .050, nn, Td[s_] - nn * .04, L_, W_, .13, .06), True)
    w = B.merge(white); t = B.merge(teal)
    return [(*w, (.52, .53, .53)), (*t, (.07, .46, .34))]
# ---------- ปีก (ข้างขวา แล้วกลับด้าน) ----------
WB = [A(.24, .36, 1.36), A(.56, .42, 1.84), A(.84, .08, 2.42), A(1.02, -.22, 2.78)]      # ไหล่ ศอก ข้อมือ ปลายมือ
def lerpv(a, b, t): return a * (1 - t) + b * t
def feather(root, d, side, L, W, lift=0., camber=.05, tipfrom=.6, notch=True, bend=0.):      # ใบขนโค้ง · side = แนวกว้าง
    d = nrm(d); s = nrm(side - d * (side @ d)); n = nrm(np.cross(s, d)); n = n if n @ A(-.6, -.2, .75) > 0 else -n; t = np.linspace(0, 1, 9)
    w = W * np.interp(t, [0, .12, .45, .75, .9, 1], [.35, .8, 1., .80, .50, .02]); C = root + d * (t * L)[:, None] + n * (lift + camber * L * np.sin(math.pi * t) * .6 + .05 * L * t * t)[:, None] + nrm(A(0, 0, -1) + d * d[2]) * (bend * L * t * t)[:, None]
    V = np.stack([C + s * (w * .5)[:, None] - n * (w * .10)[:, None], C + n * .008, C - s * (w * .5)[:, None] - n * (w * .10)[:, None]], 1).reshape(-1, 3)
    F = np.array([f for i in range(8) for j in range(2) for a in [i * 3 + j] for f in ((a, a + 1, a + 4), (a, a + 4, a + 3))]); k = int(round(tipfrom * 8)) * 4
    return (V, F[:k]), (V, F[k:])
def wing():
    S, E, Wr, H = WB; white, teal = [], []
    def put(q, allw=False): white.append(q[0]); (white if allw else teal).append(q[1])
    white.append((lambda v: v[:2])(tube(bez([S, E + (E - S) * .12, lerpv(E, Wr, .5)], np.linspace(0, 1, 12)), np.linspace(.12, .060, 12), 10)))
    white.append((lambda v: v[:2])(tube(bez([lerpv(E, Wr, .4), Wr + A(.04, .06, .03), H], np.linspace(0, 1, 12)), np.linspace(.075, .015, 12), 10)))
    path = lambda pts, t: np.array([np.interp(t, np.linspace(0, 1, len(pts)), [p[c] for p in pts]) for c in range(3)])
    hand = [Wr, lerpv(Wr, H, .5), H]; fore = [Wr, lerpv(Wr, E, .5) + A(0, -.03, 0), E]
    D = [nrm(A(*v)) for v in ((.55, -.40, .74), (.68, -.62, .40), (.62, -.77, .17), (.52, -.85, .02))]
    def pdir(u): return nrm(path(D, u))
    for i in range(10):      # ขนปลายปีก 10
        u = i / 9; root = path(hand, 1 - u); L = np.interp(u, [0, .2, .45, 1], [.95, 1.45, 1.60, 1.22]) * (1.07 if i % 2 else .93) * rng.uniform(.97, 1.03); put(feather(root, pdir(u), H - Wr + A(0, 0, .001), L, .175, lift=-.004 * i, tipfrom=.38, bend=.13))
    for i in range(12):      # ขนโคนปีก 12
        u = (i + .5) / 12; root = path(fore, u); d = nrm(path([A(.60, -.80, .04), A(.45, -.87, -.20), A(.10, -.92, -.38)], u)); L = np.interp(u, [0, .5, 1], [1.08, .88, .62]); put(feather(root, d, E - Wr, L, .185, lift=-.045 - .003 * i, tipfrom=.45, bend=.05))
    for i, (u, L) in enumerate(((.25, .80), (.55, .70), (.85, .55))): put(feather(lerpv(E, S, u), A(-.06 * i, -1, -.12 - .1 * i), E - S, L, .19, lift=-.02, tipfrom=.65))
    arm = [S, E, lerpv(E, Wr, .5) + A(0, -.03, 0), Wr, lerpv(Wr, H, .55), H]; back = [A(.02, -.95, -.30), A(.40, -.89, -.20), A(.56, -.82, .02), A(.66, -.73, .20), A(.66, -.62, .42), A(.48, -.45, .75)]
    for side in (1, -1):
        for row, (frac, n, off) in enumerate(((.55, 20, .030), (.37, 20, .058), (.22, 18, .085))):
            if side < 0 and row == 0: continue
            for i in range(n):
                u = (i + .3 * row) / (n - 1 + .6); root = path(arm, u); d = nrm(path(back, u)); Lf = np.interp(u, [0, .2, .45, .65, .85, 1], [.90, 1.15, 1.10, 1.20, 1.0, .55]); tg = nrm(path(arm, min(u + .08, 1)) - path(arm, max(u - .08, 0))); nn = nrm(np.cross(tg, d)); nn = nn if nn @ A(-.6, -.2, .75) > 0 else -nn
                put(feather(root + nn * side * off - d * .03, d, tg, Lf * frac, .14 - .022 * row, camber=.04, tipfrom=.75), allw=True)
    for i in range(30):      # ขนเล็กหุ้มขอบหน้าปีก จากบนลงล่าง
        u = i / 29 * .93; a = path(arm, u); tg = nrm(path(arm, min(u + .06, 1)) - path(arm, max(u - .06, 0))); d = nrm(path(back, u)); d = nrm(d - tg * (d @ tg) * .5); ld = -nrm(d - tg * (d @ tg)); nn = nrm(np.cross(tg, d)); nn = nn if nn @ A(-.6, -.2, .75) > 0 else -nn; R = np.interp(u, [0, .3, .6, 1], [.135, .085, .07, .02])
        for side, ph in ((1, 0), (-1, .5)):
            a2 = a + tg * ph * .015; C = bez([a + ld * (R + .025), a2 + ld * R * .7 + nn * side * R * 1.75, a2 + d * (.10 + R) + nn * side * (R + .045), a2 + d * (.20 + R) + nn * side * (R * .6 + .04) + tg * .05], np.linspace(0, 1, 7))
            w = .145 * np.array([.75, 1., 1., .9, .7, .42, .03]); X = tg; V = np.stack([C + X * (w / 2)[:, None], C + nn * side * .016, C - X * (w / 2)[:, None]], 1).reshape(-1, 3)
            white.append((V, np.array([f for k in range(6) for j in range(2) for q in [k * 3 + j] for f in ((q, q + 1, q + 4), (q, q + 4, q + 3))])))
    out = B.both(white), B.both(teal); return out
def whiskers():
    out = []
    for i, (z, dx, dz) in enumerate(((-.03, .20, .03), (-.045, .22, -.01), (-.06, .19, -.06), (-.035, .16, .075))):
        P = [A(.17, .48 - i * .02, z * 1.6), A(.17 + dx * 1.2, .50, z * 1.6 + dz + .03), A(.17 + dx * 2, .34, z * 1.6 + dz * 2 - .06)]; C = bez(P, np.linspace(0, 1, 9)); out.append(tube(B.world(C), np.linspace(.0028, .0004, 9), 4)[:2])
    return B.both(out)
def meshes(wings=True):
    bd, hd, jw = B.body(), B.head(), B.jaw(); up, lo = B.teeth(); ew, ep = B.eyes(); mm = mane_meshes([hd, bd]); ww, wt = wing() if wings else ((np.zeros((3, 3)), np.array([[0, 1, 2]])),) * 2
    white, teal, black, tooth, pink, dark = (.52, .53, .53), (.07, .46, .34), (.012, .012, .016), (.72, .66, .50), (.48, .13, .17), (.07, .015, .025)
    return [(*bd, white), (*hd, white), (*jw, white), *mm, (*ww, (.58, .60, .60)), (*wt, teal), (*B.claws(), black), (*up, tooth), (*lo, tooth), (*B.tongue(), pink), (*B.mouth_back(), dark), (*B.nose(), (.45, .12, .15)), (*ew, (.02, .65, .40)), (*ep, black), (*B.lids(), white), (*B.rims(), black), (*whiskers(), (.75, .75, .75))]
FULL = ['90 4 9 0 .3 1.65', '0 4 8.2 0 -.45 1.65', '40 12 8.8 0 -.35 1.6']
def views():
    c = B.hw((0, .0, 0)); t = f'{c[0]} {c[1]} {c[2]}'; return [f'90 2 3.3 {t}', f'45 6 3.3 {t}', f'0 2 3.3 {t}', f'90 80 3.6 {t}']
if __name__ == '__main__':
    import look, time; t = time.time(); M = meshes(); o = os.environ['O'] + '/tiger'; os.makedirs(o, exist_ok=True)
    print('tris', [len(m[1]) for m in M], time.time() - t)
    look.show(M, o + '/stage1b_body.png', FULL, W=800, spp=10, cols=3); look.show(meshes(False), o + '/stage1b_head.png', views(), W=600, spp=10, cols=4)
    from PIL import Image
    a, b = Image.open(o + '/stage1b_body.png'), Image.open(o + '/stage1b_head.png'); R = Image.new('RGB', (2400, a.height + b.height)); R.paste(a, (0, 0)); R.paste(b, (0, a.height)); R.save(o + '/stage1b.png'); print(time.time() - t)
