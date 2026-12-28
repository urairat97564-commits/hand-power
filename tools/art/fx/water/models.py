# ของแข็งประจำธาตุน้ำ 6 ชิ้น: ตรีศูล ฉลาม หนวดคราเคน หอยมุก วงแหวนคลื่น ลูกดอก
from common import *
from shark import shark
from tentacle import tentacle

# ================= ตรีศูล =================
def shaft_deco(o):
    st = o.D['st']; P = o.D['P']; y = P[:, 1]; a = np.arctan2(P[:, 2], P[:, 0]) / TAU      # เกล็ดเวียนเป็นเกลียว
    r = .068; u = y + a * .34; v = a * TAU * r; line, dp = scales(u, v, TAU * r / 6, .0042)
    band = ss(.55, .25, np.abs(((y * 2.3 - a) % 1) - .5) * 2)
    o.put((1 - band), c=lin(.11, .36, .37) * 1.0, h=.0, r=.34); o.put((dp > .0) * (1 - band) * ss(.75, .98, dp), c=lin(.26, .60, .55)); o.put(line * (1 - band), c=GOLDD, h=.003, m=1)
    inlay(o, band); o.put(band * line, c=GOLDD, h=-.003); engrave(o, crisp(np.abs(((y * 2.3 - a) % 1) - .5) * 2 - .40, .045))
def collar_deco(o):
    P = o.D['P']; a = np.arctan2(P[:, 2], P[:, 0]); y = P[:, 1]; line, dp = scales(-y, a * .14, .075, .0055); engrave(o, line)
def leaf_deco(o):
    st = o.D['st']; k = st[:, 1]; s = st[:, 0]
    engrave(o, crisp(np.abs(k) - .50 - .08 * np.sin(s * 21), .05))      # เส้นคลื่นคู่ขนานคมใบ
    tline(o, crisp(k, .09) * ss(.03, .12, s))
def core_deco(o):
    st = o.D['st']; k = st[:, 1]; s = st[:, 0]
    engrave(o, crisp(np.abs(k) - .56 - .07 * np.sin(s * 24), .045)); tline(o, crisp(np.abs(k) - .30, .035) * ss(.1, .2, s) * ss(.72, .6, s), .8)

def trident():
    md = Model('trident', (6000, 1500)); b = md.piece()
    # ด้าม + ที่จับ + ห่วง
    C = np.c_[np.zeros(15), np.linspace(-.90, .62, 15), np.zeros(15)]; p = tube(C, .068, 'bronze', 12, lo=None, deco=shaft_deco); p.lo = lo_n(p.V, 70); b.add(p)
    for y, R, hz in ((-.90, .092, .045), (-.76, .078, .018), (-.34, .086, .030), (-.26, .078, .014), (.20, .080, .018), (.55, .098, .045)):
        b.add(ring((0, y, 0), Y, R - .018, .018, hz, 'gold', 12, lo=16 if hz > .02 else 0, full=False))
    # ท้าย: กระเปาะ + ครีบคลื่น 3 แฉก + ไข่มุกปลาย
    b.add(rev([(0, -.15), (.055, -.13), (.102, -.06), (.108, -.01), (.072, .04), (.062, .07), (0, .085)], 11, 'gold', Y, (0, -.97, 0), lo=36))
    for k in range(3):
        a = math.pi / 2 + k * TAU / 3; d = A(math.cos(a), 0, math.sin(a)); n = np.cross(d, Y)
        S = path([d * .06 + Y * -.91, d * .21 + Y * -1.03, d * .28 + Y * -1.19, d * .21 + Y * -1.33, d * .11 + Y * -1.31], 12)
        w = keys(12, [(0, .065), (.3, .095), (.62, .06), (1, 0)]); b.add(blade(S, w, w, keys(12, [(0, .026), (.7, .015), (1, 0)]), 'gold', up=n, lo=30, deco=leaf_deco))
    b.add(ball((0, -1.16, 0), .082, 'pglow', 2, lo=24)); b.add(rev([(0, -.02), (.048, 0), (.06, .06), (.042, .11), (0, .12)], 9, 'gold', Y, (0, -1.16, 0), lo=14))
    head = len(b.parts)
    # ปลอกหัว
    b.add(rev([(0, -.10), (.05, -.10), (.085, -.07), (.092, -.02), (.075, .02), (.088, .06), (.140, .12), (.165, .19), (.145, .245), (.10, .28), (.115, .30), (.10, .34), (0, .36)], 15, 'gold', Y, (0, .66, 0), lo=110, deco=collar_deco))
    for a in np.arange(6) * TAU / 6:
        d = A(math.cos(a), 0, math.sin(a)); 
        if abs(d[2]) < .2: continue
        b.add(ball(d * .160 + Y * .85, .042, 'pglow', 1, lo=10)); b.add(ring(d * .158 + Y * .85, d, .045, .014, .013, 'gold', 8, lo=0, full=False))
    # ม้วนคลื่นสองข้างคอ
    for s in (-1, 1):
        S = curl((s * .215, .79, 0), (-s, 0, 0), (0, 1, 0), .145, 1.12, a0=-.2, shrink=.68, n=22)
        S = np.concatenate([path([(s * .02, .62, 0), (s * .12, .60, 0), tuple(S[0] * .4 + A(s * .15, .66, 0) * .6)], 6), S[1:]])
        b.add(blade(S, keys(len(S) - 1, [(0, .05), (.25, .062), (1, 0)]), keys(len(S) - 1, [(0, .05), (.25, .062), (1, 0)]), keys(len(S) - 1, [(0, .055), (.5, .042), (1, .012)]), 'gold', lo=60, deco=leaf_deco))
        # ง่ามข้าง: ใบโค้งดั่งคลื่น + เงี่ยง
        S = path([(s * .09, .84, 0), (s * .27, .97, 0), (s * .38, 1.15, 0), (s * .37, 1.36, 0), (s * .33, 1.56, 0), (s * .37, 1.80, 0)], 24)
        inner = keys(24, [(0, .048), (.3, .050), (.55, .065), (.68, .110), (.85, .072), (1, 0)]); outer = keys(24, [(0, .048), (.3, .058), (.55, .078), (.68, .100), (.85, .060), (1, 0)])
        wa, wb = (outer, inner) if s > 0 else (inner, outer); b.add(blade(S, wa, wb, keys(24, [(0, .050), (.6, .038), (1, 0)]), 'gold', lo=80, deco=leaf_deco))
        H = path([(s * .41, 1.36, 0), (s * .52, 1.31, 0), (s * .565, 1.19, 0), (s * .55, 1.04, 0)], 10); w = keys(10, [(0, .062), (.35, .052), (1, 0)]); b.add(blade(H, w, w, keys(10, [(0, .030), (1, 0)]), 'gold', lo=20))
    # ง่ามกลาง: ใบใหญ่ + ผลึกอความารีน
    S = np.c_[np.zeros(23), np.linspace(.96, 2.02, 23), np.zeros(23)]
    w = keys(22, [(0, .050), (.10, .050), (.28, .105), (.46, .165), (.56, .150), (.585, .100), (.66, .110), (.85, .062), (1, 0)])
    b.add(blade(S, w, w, keys(22, [(0, .055), (.45, .052), (1, 0)]), 'gold', lo=80, deco=core_deco))
    for s in (-1, 1):
        H = path([(s * .11, 1.52, 0), (s * .22, 1.45, 0), (s * .25, 1.31, 0)], 8); w2 = keys(8, [(0, .050), (1, 0)]); b.add(blade(H, w2, w2, keys(8, [(0, .026), (1, 0)]), 'gold', lo=14))
    b.add(rev([(0, -.21), (.045, -.11), (.078, .015), (.056, .12), (0, .22)], 6, 'aqua', Y, (0, 1.42, 0), lo=12, sharp=20, boost=1.6, w=[0] * 5))
    for y in (1.19, 1.65):
        b.add(rev([(0, -.03), (.052, -.012), (.05, .012), (0, .03)], 10, 'gold', Y, (0, y, 0), lo=12))
    # ปะการังรอบคอ
    b.add(coral((.06, .60, .05), [((.20, .47, .17), [(.14, .55, .22)]), ((.23, .60, .10), [])], .026, 1))
    b.add(coral((-.05, .58, .06), [((-.15, .40, .19), [(-.22, .50, .13)]), ((-.08, .50, .22), [])], .026, 2))
    b.add(coral((-.01, .60, -.065), [((.11, .45, -.19), [])], .026, 3))
    for q in b.parts[head:]:
        k = 1.25; t_ = A(0, .6 * (1 - k), 0); q.deco = scaled_(q.deco, k, t_); q.xf(np.eye(3) * k, t_)
    for q in b.parts: q.deco = scaled_(q.deco, .965, A(0, 0, 0)); q.xf(np.eye(3) * .965)
    c = com([q for q in b.parts if q.cls in ('gold', 'bronze')])
    for q in b.parts:
        q.deco = shifted(q.deco, -c); q.xf(None, -c)
    md.com = c
    return md
def shifted(f, t):      # ลายคำนวณในพิกัดเดิม
    if f is None: return None
    def g(o):
        P = o.D['P']; o.D['P'] = P - t; f(o); o.D['P'] = P
    return g

def scaled_(f, k, t):      # ลายคำนวณในพิกัดก่อนขยาย
    if f is None: return None
    def g(o):
        P = o.D['P']; o.D['P'] = (P - t) / k; f(o); o.D['P'] = P
    return g
# ================= วงแหวนคลื่น =================
def crest_deco(o):
    st = o.D['st']; k = st[:, 1]; s = st[:, 0]; P = o.D['P']
    edge = ss(.66, .69, k)      # คมนอกเว้าตื้น = ทองอ่อนเงา ส่วนใน = มุก-เขียวน้ำ
    body = ss(.50, .47, k) * ss(.05, .065, s)
    o.put(body, c=mix(tile(lin(.03, .19, .25), o.n), lin(.11, .52, .54), ss(-.11, -.08, k)), r=.3, m=.7)
    inlay(o, body * crisp(k - .02 - .10 * np.sin(s * 26), .07)); inlay(o, body * crisp(k + .48 - .07 * np.sin(s * 26 + 1.6), .06))
    o.put(edge, c=GOLDE, r=.18, m=1); engrave(o, crisp(k - .57, .045)); tline(o, crisp(k - .46, .028) * ss(.03, .1, s) * ss(.50, .42, s), .8)
def ringband_deco(o):
    P = o.D['P']; a = np.arctan2(P[:, 1], P[:, 0]); r = np.hypot(P[:, 0], P[:, 1]); st_ = TAU * .285 / 12; u = (a * .285) % st_ - st_ / 2; Q = np.c_[u, r - .285]
    band = np.abs(r - .285) < .048; o.put(band.astype(float), c=mix(tile(lin(.04, .24, .28), o.n), VERD, ss(-.0015, .0015, r - .285)), m=.7, r=.34)
    k = stroke(Q, poly_spiral(.008, -.002, .034, 1.25, -math.pi / 2, 1), .0072, .08); inlay(o, k * band); inlay(o, crisp(np.abs(r - .285) - .044, .006))
    tline(o, crisp(r - .232, .004), .9)

def tidering():
    md = Model('tidering', (6000, 1500), boost=1.7); b = md.piece()
    b.add(ring((0, 0, 0), Z, .285, .060, .026, 'gold', 56, lo=380, deco=ringband_deco))
    for k in range(6):
        a0 = k * TAU / 6; R = lambda r, a: (r * math.cos(a0 + a), r * math.sin(a0 + a), 0)
        S = path([R(.315, -.24), R(.390, -.04), R(.465, .17), R(.528, .42), R(.552, .68), R(.535, .89), R(.488, 1.01), R(.452, .95)], 28)
        out = keys(28, [(0, .012), (.18, .050), (.42, .076), (.62, .062), (.85, .026), (1, 0)]); inn = keys(28, [(0, .012), (.18, .044), (.42, .040), (.55, .030), (.8, .016), (1, 0)])
        # ด้าน -x ของ T×up คือด้านในวง เมื่อเดินทวนเข็ม: +x = ออกนอกวง
        b.add(blade(S, out, inn, keys(28, [(0, .016), (.3, .025), (.8, .014), (1, .002)]), 'gold', lo=110, deco=crest_deco))
        H = path([R(.335, .24), R(.385, .38), R(.425, .52), R(.432, .66)], 12); w = keys(12, [(0, .022), (.3, .028), (1, 0)]); b.add(blade(H, w, w, keys(12, [(0, .018), (1, .003)]), 'gold', sec=4, lo=30, deco=crest_deco))
        a = a0 - .34; c = (.338 * math.cos(a), .338 * math.sin(a), 0); b.add(ball(c, .037, 'pglow', 2, lo=28))
    k = .84
    for q in b.parts: q.deco = scaled_(q.deco, k, A(0, 0, 0)); q.xf(np.eye(3) * k)
    return md

# ================= ลูกดอก =================
def dartb_deco(o):
    st = o.D['st']; k = st[:, 1]; s = st[:, 0]
    tline(o, crisp(k, .15) * ss(.008, .03, s) * ss(.135, .11, s), 1.); engrave(o, crisp(np.abs(k) - .45, .08), -.0008); o.put(ss(.86, .885, np.abs(k)), c=GOLDE, r=.2)

def dart():
    md = Model('dart', (1200, 300), boost=2.8); b = md.piece()
    S = np.c_[np.zeros(15), np.linspace(-.005, .15, 15), np.zeros(15)]; w = keys(14, [(0, .010), (.12, .020), (.36, .038), (.62, .028), (1, 0)])
    b.add(blade(S, w, w, keys(14, [(0, .011), (.4, .010), (1, 0)]), 'gold', lo=36, deco=dartb_deco))
    for s in (-1, 1):
        H = path([(s * .018, .05, 0), (s * .050, .026, 0), (s * .060, -.022, 0)], 7); w = keys(7, [(0, .016), (1, 0)]); b.add(blade(H, w, w, keys(7, [(0, .006), (1, 0)]), 'gold', lo=10))
        F = path([(s * .008, -.070, 0), (s * .030, -.100, 0), (s * .042, -.140, 0), (s * .044, -.178, 0)], 10); w = keys(10, [(0, .010), (.4, .020), (1, 0)])
        b.add(blade(F, w, w, keys(10, [(0, .006), (1, 0)]), 'gold', lo=20, deco=dartb_deco))
    b.add(rev([(0, -.15), (.012, -.142), (.010, -.128), (.0125, -.11), (.0125, -.03), (.019, -.022), (.019, -.008), (.012, .004), (0, .012)], 9, 'bronze', Y, (0, 0, 0), lo=36))
    for y, r in ((-.020, .019), (-.105, .016)): b.add(ring((0, y, 0), Y, r - .003, .0042, .007, 'gold', 9, lo=12, full=False))
    b.add(ball((0, -.012, .0), .013, 'aqua', 1, lo=12, scale=(1, 1.3, 1.45)))
    c = com(b.parts)
    for q in b.parts: q.deco = shifted(q.deco, -c); q.xf(None, -c)
    return md

# ================= หอยมุกยักษ์ =================
HY, HZ = -.50, .30      # แกนบานพับ (แกน X)
NR = 7      # ร่องพัด
def clam_half(top):
    nu, nv = 43, 11; u = np.linspace(-1, 1, nu); v = np.linspace(0, 1, nv); U, V = np.meshgrid(u, v, indexing='ij'); ang = U * 1.22
    # พัด: จุดยอดที่บานพับ ขอบหน้าเป็นลอน
    rim = (1.05 - .10 * np.abs(U) ** 2 + .075 * np.cos(U * NR * math.pi)) * (1 - .30 * ss(.75, 1.0, np.abs(U)))
    x = V * rim * np.sin(ang) * .66; y = HY + .035 + V * rim * np.cos(ang) * .99 + (1 - V) * 0
    x = x + np.sin(ang) * .10 * np.sin(V * math.pi) ** .7 * (V < 1.1)
    x = x * 1.0 + U * .07 * (1 - V)      # บานพับกว้าง
    y = np.maximum(y, HY + .035)
    rib = (np.abs(np.sin((U * NR + 1) * math.pi / 2)) ** .6)      # สันพัดนูน
    lip = .045 * np.cos(U * NR * math.pi) * ss(.55, 1., V)      # ขอบปากเป็นคลื่นขบกัน
    dome = np.sin(np.clip(V, 0, 1) ** .72 * math.pi) ** .8 * (.33 if top else .255) * (1 - .35 * np.abs(U) ** 3)
    step = .012 * ss(.0, .5, np.abs(((V * 4.2) % 1) - .5) - .25) * np.sin(V * math.pi)      # ชั้นเติบโต
    s = 1 if top else -1
    out = dome + (rib * .095 - .045) * np.sin(V * math.pi * .92) ** .6 + step
    zo = HZ + s * (.030 + out) + lip; zi = HZ + s * (.012 + dome * .80 * np.sin(V * math.pi) ** .15) + lip
    zi = np.where(V > .985, HZ + s * .012 + lip, zi); zo = np.where(V > .985, HZ + s * .034 + lip, zo)
    return U, V, np.stack([x, y, zo], 2), np.stack([x, y, zi], 2)
def clam_deco_out(top):
    def f(o):
        st = o.D['st']; U, V = st[:, 0], st[:, 1]
        rib = np.abs(np.sin((U * NR + 1) * math.pi / 2))
        gl = ss(.22, .06, rib) * ss(.12, .22, V)      # ร่องพัดฝังทอง
        base = o.D['P']; k = fbm(base, 7, 3, 2)
        o.c[:] = mix(tile(lin(.08, .30, .34), o.n), lin(.30, .56, .56), ss(.35, .7, k + .35 * (rib - .5)))
        o.r[:] = .36; o.m[:] = .35; o.g[:] = 0
        o.put(crisp(((V * 8.4 + .10 * np.cos(U * NR * math.pi)) % 1) - .5, .07) * .8, c=lin(.62, .80, .78), h=-.004)      # เส้นคลื่นเติบโต
        o.put(ss(.55, .95, rib) * ss(.55, .9, V) * .5, c=PEARLC, m=.3)
        inlay(o, gl); engrave(o, crisp(rib - .27, .055) * ss(.12, .22, V))
        inlay(o, ss(.90, .93, V)); engrave(o, crisp(V - .90, .006))
        kc = np.zeros(o.n)
        for i in range(1, NR):      # หยดน้ำทองใต้ยอดลอน
            uu = -1 + 2 * i / NR; z = np.nonzero((np.abs(U - uu) < .16) & (V > .58) & (V < .91))[0]
            if len(z):      # หยดน้ำทองปลายแหลมชี้บานพับ
                x = np.abs((U[z] - uu) * .60); t = np.clip((V[z] - .60) / .29, 0, 1); w = .052 * np.sin(math.pi * t ** 1.7)
                kc[z] = np.maximum(kc[z], np.maximum(crisp(x - w, .008), crisp(x, .006) * (t > .30) * (t < .82)) * (t > .02) * (t < .985))
        inlay(o, kc, .004)
        inlay(o, ss(.20, .17, V))      # ปลอกบานพับทอง
        P2 = np.c_[U * 3.0, V * 9]; k2 = np.zeros(o.n)
        for c in range(-3, 4): k2 = np.maximum(k2, stroke(np.c_[P2[:, 0], P2[:, 1]], poly_spiral(c * .86, 1.05, .36, 1.3, math.pi), .055))
        engrave(o, k2 * (V < .18))
    return f
def clam_deco_in(o):
    st = o.D['st']; U, V = st[:, 0], st[:, 1]; m_pearl(o)
    o.put(crisp(((V * 5 + .12 * np.cos(U * NR * math.pi)) % 1) - .5, .03) * ss(.15, .3, V) * .5, c=lin(.95, .85, .90), h=-.002)
    o.put(ss(.35, 0, V), c=lin(.20, .62, .68)); o.g[:] = .02 + .25 * ss(.32, 0, V)
    tline(o, crisp(V - .87, .008), .75); inlay(o, ss(.915, .935, V))
def clam_shell(top):
    U, V, Po, Pi = clam_half(top); st = np.stack([U, V], 2)
    a = shell(Po, Pi, 'pearl', lo=520, st=st, sharp=45, boost=1.)
    # แยกผิวนอก/ใน ตามความใกล้กับตาราง
    from mathutils.kdtree import KDTree
    n = Po.shape[0] * Po.shape[1]; kd = KDTree(2 * n)
    for i, q in enumerate(np.concatenate([Po.reshape(-1, 3), Pi.reshape(-1, 3)])): kd.insert(q, i)
    kd.balance(); out_ = clam_deco_out(top)
    def deco(o):
        P = o.D['P']; isin = np.array([kd.find(p)[1] >= n for p in P[::1]]) if False else None
        zi = HZ; s = 1 if top else -1
        d_o = np.zeros(len(P), bool); D = o.D['N'][:, 2] * s; d_o = D > -.05
        q = Surf(o.D); clam_deco_in(q); out_(o)
        for k in ('c', 'h', 'g', 'r', 'm'):
            a_ = getattr(o, k); b_ = getattr(q, k); setattr(o, k, np.where((d_o[:, None] if a_.ndim == 2 else d_o), a_, b_))
    a.deco = deco
    return a, U, V, Po
def pearl():
    md = Model('pearl', (6000, 1500), boost=1.05)
    for name, top in (('top', True), ('bottom', False)):
        pc = md.piece(name, (0, HY, HZ)); s = 1 if top else -1
        a, U, V, Po = clam_shell(top); pc.add(a)
        # ขอบทองม้วนคลื่นตามปาก
        j = -1; C = (Po[:, j] + Po[:, j - 1] * 0).copy(); C[:, 2] = HZ + s * .040 + .045 * np.cos(U[:, j] * NR * math.pi)
        C = np.concatenate([Po[0, -4::-3][:0], C]); r = keys(len(C) - 1, [(0, .010), (.08, .023), (.92, .023), (1, .010)])
        p = tube(C, r, 'gold', 6, lo=None); p.lo = lo_n(p.V, 130); pc.add(p)
        # ข้อบานพับ
        for x in ((-.17, .17) if top else (0.,)):
            pc.add(rev([(0, -.066), (.022, -.064), (.030, -.038), (.030, .038), (.022, .064), (0, .066)], 8, 'gold', X, (x, HY + .005, HZ), lo=16))
            pc.add(pipe([(x, HY + .004, HZ + s * .020), (x, HY + .022, HZ + s * .085), (x * .9, HY + .075, HZ + s * .140)], [(0, .03), (1, .018)], 'gold', seg=6, n=5, lo=10))
        if not top:
            for k, (x, y) in enumerate(((-.30, -.06), (.30, -.06), (0, .30))):      # ฐานปะการัง
                pc.add(coral((x * .95, y * .95, .040), [((x * 1.38, y * 1.32 - .02, .018), [(x * 1.62, y * 1.2, .072)])], .030, 4 + k, lo=12))
    pl = md.piece('pearl', (0, -.08, .275))
    pl.add(rev([(0, -.155)] + [(.155 * math.sin(a), -.155 * math.cos(a)) for a in np.linspace(.3, math.pi - .3, 9)] + [(0, .155)], 14, 'pglow', Z, (0, -.08, .275), lo=80, w=[0] * 11, sharp=60))
    return md

ALL = dict(trident=trident, shark=shark, tentacle=tentacle, pearl=pearl, tidering=tidering, dart=dart)
VIEWS = dict(trident=(32, 52, 0, 89), shark=(38, 14, 0, 4), tentacle=(58, 10, 0, 4), pearl=(42, 36, 0, 8), tidering=(30, 55, 0, 89), dart=(35, 50, 0, 89))
CLOSE = dict(trident=(30, 55), shark=(48, 8), tentacle=(70, 8), pearl=(75, 40), tidering=(20, 62), dart=(30, 60))
