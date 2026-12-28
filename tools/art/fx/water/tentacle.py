# หนวดคราเคน: โคนอยู่พื้น ตั้งตรง ปลายม้วนไปหน้า · ปุ่มดูดสองแถวด้าน +Y · ปลอกทอง+โซ่ขาด · จุดเรือง
from common import *

CP = [(0, 0, 0), (0, -.34, 1.15), (0, -.02, 2.50), (0, -.24, 3.75), (0, .08, 4.85), (0, .52, 5.62), (0, .98, 5.80), (0, 1.30, 5.52), (0, 1.22, 5.14), (0, .96, 5.12)]
C = spline(CP, 600); SL = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; LEN = SL[-1]
def R(s): return np.interp(s / LEN, [0, .03, .08, .15, .23, .34, .44, .57, .72, .85, .95, 1], [.90, .70, .53, .50, .52, .345, .345, .225, .175, .105, .056, .016])
def at(s):      # จุด, ทิศ, ด้านใน (n)
    s = float(np.clip(s, 0, LEN)); c = np.array([np.interp(s, SL, C[:, j]) for j in range(3)]); i = int(np.clip(np.searchsorted(SL, s), 3, len(C) - 4)); t = nrm(C[i + 3] - C[i - 3]); return c, t, A(0, t[2], -t[1])
def skin_pt(s, th, off=0.):      # th = 0 ด้านใน (+Y) · pi = หลัง
    c, t, n = at(s); r = R(s); k = math.cos(th); ridge = 1 + .20 * max(0, 1 - s / .9) ** 2 * math.cos(th * 5 + .6) + .06 * math.sin(s * 11 + 3 * math.sin(s * 2.3) - abs(math.sin(th)) * 2) ** 2 * max(0, -k)      # รากแผ่เป็นพู + รอยย่น
    return c + (X * math.sin(th) * (r * 1.06 + off) + n * k * ((r * (.78 if k > 0 else 1.0)) * ridge + off))

# ---------- กระดูก ----------
NB = 14
_w = np.linspace(1.35, .62, NB); JS = np.r_[0, np.cumsum(_w / _w.sum() * LEN)]
BONES = {'root': (A(0, 0, -.30), A(0, 0, 0), None)}
for i in range(NB): BONES[f't{i+1:02d}'] = (at(JS[i])[0], at(JS[i + 1])[0], f't{i:02d}' if i else 'root')
NAMES = list(BONES)
def ws(s):      # น้ำหนักตามระยะโค้ง s (array) → {ชื่อ: น้ำหนัก}
    s = np.atleast_1d(s); names = ['root'] + [f't{i+1:02d}' for i in range(NB)]; prev = np.ones(len(s)); out = {}
    for i in range(NB):
        h = .5 * min(JS[i + 1] - JS[i], JS[i] - JS[i - 1] if i else .9); hi = ss(JS[i] - h, JS[i] + h, s)
        out[names[i]] = prev * (1 - hi); prev = prev * hi
    out[names[NB]] = prev; return out
def arc_of(P):
    from scipy.spatial import cKDTree
    _, i = cKDTree(C).query(P); return SL[i]
def wflex(P): return ws(arc_of(P))
def wrigid(s): return lambda P: {k: np.full(len(P), v[0]) for k, v in ws(s).items()}
def W(p, f): p.wf = f; return p

# ---------- ลาย ----------
SK, SKD, SKB, INNER = lin(.19, .12, .33), lin(.06, .05, .15), lin(.07, .30, .36), lin(.46, .34, .58)
SPOTS = []
_rng = np.random.default_rng(11); _s = .45
while _s < LEN - .5:      # จุดเรืองเป็นกระจุก ขนาด/ระยะไม่เท่ากัน
    side = 1 if _rng.random() < .5 else -1; th0 = 1.25 + .55 * _rng.random(); big = R(_s) * (.14 + .14 * _rng.random())
    SPOTS.append((skin_pt(_s, side * th0), big))
    for _k in range(int(_rng.integers(0, 4))):
        s2 = _s + (_rng.random() - .5) * R(_s) * 1.3; SPOTS.append((skin_pt(s2, side * (th0 + (_rng.random() - .5) * 1.0)), big * (.28 + .28 * _rng.random())))
    _s += .20 + .55 * _rng.random() ** 1.5
def m_tent(o):
    P = o.D['P']; st = o.D['st']; s, th = st[:, 0], st[:, 1]; v = fbm(P, 3, 11, 2); d, tone = dimple(P, .085, 3)
    k = np.cos(th); o.c[:] = mix(tile(SK, o.n), SKB, ss(.42, .72, v)) ; o.r[:] = .40; o.m[:] = .12
    o.put(ss(.2, -.9, k), c=SKD); o.put(ss(.55, .62, ns(P, 2.6, 4)) * ss(-.1, -.5, k), c=SKB * .7)
    wr = np.sin(s * 11 + 3 * np.sin(s * 2.3) - np.abs(np.sin(th)) * 2); o.put(crisp(wr, .16) * ss(.5, .1, k), c=SKD * .4, h=-.014); o.put(crisp(np.abs(wr) - .34, .09) * ss(.4, -.1, k), c=SKB * 1.25, h=.006)      # รอยย่นขวางคม
    wr2 = np.sin(s * 31 + 5 * np.sin(th * 3 + s)); o.put(crisp(wr2, .14) * ss(.2, -.3, k) * ss(.2, .5, np.abs(wr)), c=SKD * .7, h=-.005)
    inner = ss(.42, .60, k); o.put(inner, c=INNER, h=0, r=.32); o.put(inner * crisp(((s * 9.5 + .35 * np.sin(th * 7)) % 1) - .5, .07), c=INNER * .5, h=-.004)
    o.put(crisp(k - .46, .028), c=TEAL, g=.75)      # เส้นเรืองขอบท้อง
    q = P
    for c, r in SPOTS:
        z = np.nonzero((np.abs(q - c) < r * 1.6).all(1))[0]
        if not len(z): continue
        dd = np.linalg.norm(q[z] - c, axis=1) / r; a = ss(1.05, .80, dd); ring_ = crisp(dd - 1.38, .16)
        o.c[z] = mix(o.c[z], mix(tile(lin(.85, 1., 1.), len(z)), TEAL, ss(.3, .85, dd)), a[:, None] * np.ones((1, 3))) if False else o.c[z] + (mix(tile(lin(.9, 1., 1.), len(z)), TEAL, ss(.25, .8, dd)) - o.c[z]) * a[:, None]
        o.g[z] = o.g[z] + (.95 - o.g[z]) * a; o.c[z] += (SKD * .6 - o.c[z]) * ring_[:, None]
def m_sucker(o):
    st = o.D['st']; d = st[:, 0]; k = st[:, 1]      # d = รัศมีสัมพัทธ์, k = ระดับ
    o.c[:] = mix(tile(lin(.62, .45, .68), o.n), lin(.90, .80, .84), ss(.2, .7, k)); o.r[:] = .28; o.m[:] = .05
    o.put(ss(.72, .95, k), c=lin(.97, .93, .84), r=.2)      # ฟันขอบ
    o.put(ss(.68, .55, d), c=lin(.24, .08, .30)); o.put(crisp(d - .46, .055), c=TEAL, g=.65); o.put(ss(.24, .14, d), c=lin(.55, 1., 1.), g=.85)
def clasp_deco(o):
    st = o.D['st']; v, th = st[:, 0], st[:, 1]; line, dp = scales(v * .30, th * .30, .085, .0065); mid = np.abs(v - .5)
    engrave(o, line * ss(.30, .26, mid)); engrave(o, crisp(mid - .36, .030)); tline(o, crisp(mid, .030), .9)
for _k, _f in dict(tskin=m_tent, sucker=m_sucker).items(): fxkit.MATS[_k] = _f

# ---------- รูปทรง ----------
def body():
    ss_ = [0.]
    while ss_[-1] < LEN - .03: ss_.append(ss_[-1] + np.clip(R(ss_[-1]) * .55, .09, .20))
    ss_[-1] = LEN - .02; th = np.linspace(0, TAU, 19)[:-1]; rings = [np.array([skin_pt(s, a) for a in th]) for s in ss_]
    st = [np.c_[np.full(len(th), s), np.where(th > math.pi, th - TAU, th)] for s in ss_]
    for r_ in rings: r_[:, 2] = np.maximum(r_[:, 2], -.05)      # โคนแผ่แบนบนพื้น
    rings = [A(0, 0, -.06)[None]] + rings + [at(LEN)[0][None]]; st = [np.array([[0, math.pi]])] + st + [np.array([[LEN, math.pi]])]
    p = loft(rings, 'tskin', st=np.concatenate(st), lo=None, sharp=55); p.lo = lo_n(p.V, 960); p.boost = .72
    return W(p, wflex)
def sucker(s, th, rs, n):
    c = skin_pt(s, th, 0); e = .03; u = nrm(skin_pt(s + e, th) - skin_pt(s - e, th)); v = nrm(skin_pt(s, th + .1) - skin_pt(s, th - .1)); z = nrm(np.cross(v, u))
    if z @ (c - at(s)[0]) < 0: z = -z
    x = nrm(np.cross(u, z)); fr = np.stack([x, np.cross(z, x), z], 1)
    prof = [(1.04, -.40, .15), (1.16, .08, .25), (.96, .40, .60), (.50, .12, .30)]; a = np.arange(n * 2) / (n * 2) * TAU; rings = [A(0, 0, -.5)[None]]; st = [np.array([[1, 0.]])]; big = n >= 5
    for i, (r, h, k) in enumerate(prof):
        tooth = np.where(np.arange(n * 2) % 2 == 0, 1., 0.) if i == 2 and big else np.zeros(n * 2)
        rr = r + .06 * tooth; hh = h + .34 * tooth
        rings.append(np.c_[rr * np.cos(a), rr * np.sin(a), hh]); st.append(np.c_[np.full(n * 2, min(r, 1.)), k + .42 * tooth])
    rings.append(A(0, 0, .14)[None]); st.append(np.array([[0, .2]]))
    rings = [r_ * rs for r_ in rings]
    p = loft(rings, 'sucker', st=np.concatenate(st), lo=None, sharp=35); p.lo = lo_n(p.V, 14); p.xf(fr, c); p.boost = 1.25
    return W(p, wrigid(s))
def suckers():
    out = []
    for side in (1, -1):
        s = .42 + (.0 if side > 0 else .16); i = 0
        while s < LEN * .965:
            rs = R(s) * .34 + .008; th = side * .50
            if rs > .042: out.append(sucker(s, th, rs, 5 if rs > .12 else 4))
            s += max(rs * 2.65, .17)
    return out
def m_plate(o):      # เกล็ดเกราะหลัง: โคนเข้ม ขอบท้ายสว่างคม
    st = o.D['st']; v, a = st[:, 0], st[:, 1]; o.c[:] = tile(SKD * 1.4, o.n); o.r[:] = .30; o.m[:] = .12
    o.put(ss(.40, .44, v), c=SKB * .9); o.put(ss(.80, .83, v), c=lin(.50, .42, .70)); o.put(crisp(v - .62, .035), c=SKD * .5, h=-.006); o.put(crisp(a, .06) * ss(.2, .24, v), c=lin(.42, .72, .76), h=.005)
    o.put(crisp(v - .93, .03), c=TEAL, g=.6)
fxkit.MATS['tplate'] = m_plate
def ridges():      # แผ่นเกล็ดหลังซ้อนกัน ปลายงอนแหลม
    out = []; s = .50; i = 0
    while s < LEN * .84:
        r = R(s); ln_ = r * 1.35 + .10; a = np.linspace(-1.12, 1.12, 9); v = np.linspace(0, 1, 5); Po = np.zeros((9, 5, 3)); Pi = np.zeros((9, 5, 3))
        for j, q in enumerate(a):
            u = q / 1.12; end = ln_ * (1 - .55 * u * u)
            for k_, w_ in enumerate(v):
                ss_ = min(s + end * w_, LEN * .97); edge = (abs(u) > .99) or k_ == 0
                lift = 0 if edge else r * (.06 + .30 * w_ ** 2.2 * (1 - abs(u)) ** .7 + .05 * (i % 2 == 0))
                Po[j, k_] = skin_pt(ss_, math.pi + q, lift); Pi[j, k_] = skin_pt(ss_, math.pi + q, -.035 * min(1, r * 4))
        V_, U_ = np.meshgrid(v, a); p = shell(Po, Pi, 'tplate', lo=12, st=np.stack([V_, U_], 2), sharp=45)
        out.append(W(p, wflex)); s += ln_ * .86; i += 1
    return out
def clasp(s0, h, teeth_, lo):
    th = np.linspace(0, TAU, 25)[:-1]; v = np.linspace(0, 1, 7); TH, V = np.meshgrid(th, v, indexing='ij')
    def pts(off):
        out = np.zeros((len(th), len(v), 3))
        for i, a in enumerate(th):
            for j, q in enumerate(v):
                wave = .05 * math.cos(a * teeth_); s = s0 + (q - .5) * h + wave * (1 if True else 0); out[i, j] = skin_pt(s, a, off[j])
        return out
    Po = pts([.020, .075, .058, .072, .058, .075, .020]); Pi = pts([-.02] * 7)
    w = np.zeros((len(th), len(v))); w[:, 1] = w[:, 5] = w[:, 3] = 1
    p = shell(Po, Pi, 'gold', lo=lo, wrap=True, st=np.stack([V, np.where(TH > math.pi, TH - TAU, TH)], 2), w=w, sharp=40, deco=clasp_deco, boost=1.2)
    return W(p, wrigid(s0))
def tentacle():
    md = Model('tentacle', (9000, 2500), boost=.75); b = md.piece()
    b.add(body(), suckers(), ridges(), clasp(1.95, .34, 6, 120), clasp(2.95, .22, 5, 90))
    md.bones = BONES; md.com = A(0, 0, 0)
    return md
