# เครื่องทรง: มงกุฎดาวหนาม เกราะไหล่ซ้อนชั้น คอเสื้อ/แผ่นหลัง ปลอกแขน เข็มขัด สนับเข่า ขอบรองเท้า วงครีบข้อมือซ้าย
import math, numpy as np
from body import *
# ---------- ตัวช่วย ----------
def pl(t, *P):      # เส้นหักผ่านจุด (ตำแหน่ง, ค่า)
    return np.interp(t, [p[0] for p in P], [p[1] for p in P])
def shell(G, th, mat, bone, mir=True, rim=.006, rimmat='trim', ref=None, under=.004, tag='armor'):      # แผ่นเกราะจากตารางจุด G[i][j]: มีความหนา + ขอบนูน
    nu, nv = G.shape[:2]; du = np.gradient(G, axis=0); dv = np.gradient(G, axis=1); N = nrm(np.cross(du, dv))
    ref = G.reshape(-1, 3).mean(0) if ref is None else (ref(G) if callable(ref) else A(*ref))
    if ((G - ref) * N).sum() < 0: N = -N
    O, I = (G + N * th).reshape(-1, 3), (G - N * under).reshape(-1, 3); n = nu * nv; V = np.concatenate([O, I]); ix = lambda i, j: i * nv + j
    F = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            q = [ix(i, j), ix(i + 1, j), ix(i + 1, j + 1), ix(i, j + 1)]; F.append(q); F.append([v + n for v in q[::-1]])
    loop = [ix(i, 0) for i in range(nu)] + [ix(nu - 1, j) for j in range(1, nv)] + [ix(i, nv - 1) for i in range(nu - 2, -1, -1)] + [ix(0, j) for j in range(nv - 2, 0, -1)]
    for a, b in zip(loop, loop[1:] + loop[:1]): F.append([a, a + n, b + n, b])
    # หันหน้า: ผิวนอกต้องชี้ตาม N
    f = F[0]; fn = np.cross(V[f[1]] - V[f[0]], V[f[3]] - V[f[0]])
    if fn @ N[0, 0] < 0: F = [q[::-1] for q in F]
    def cum(ax):
        d = np.linalg.norm(np.diff(G, axis=ax), axis=-1); z = np.zeros([1 if i == ax else d.shape[i] for i in range(2)]); return np.concatenate([z, np.cumsum(d, axis=ax)], axis=ax)
    a0, a1 = cum(0), cum(1); st = np.stack([a0, a0[-1:] - a0, a1, a1[:, -1:] - a1], -1).reshape(-1, 4)
    put(V, F, mat, bone, mir=mir, tag=tag, st=np.concatenate([st, st])); OUT[-1].kind = 'shell'
    if rim:
        P = O[loop]; keep = [0]
        for i in range(1, len(P)):
            if np.linalg.norm(P[i] - P[keep[-1]]) > rim * .8: keep.append(i)
        wire(P[keep], rim, bone, mir, rimmat, close=True)
def wire(P, r, bone, mir=True, mat='trim', close=False, sg=4, tag='armor'):
    s0 = len(OUT)      # ลวดขอบ
    P = np.asarray(P, float); n = len(P); T = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if close else nrm(np.gradient(P, axis=0)); u = nrm(np.cross(T, A(.31, .87, .39))); w = np.cross(T, u)
    a = np.linspace(0, TAU, sg, endpoint=False); rr = np.broadcast_to(r, (n,))[:, None, None]; Q = P[:, None] + (u[:, None] * np.cos(a)[None, :, None] + w[:, None] * np.sin(a)[None, :, None]) * rr
    V = Q.reshape(-1, 3); F = []
    for i in range(n if close else n - 1):
        for j in range(sg): x, y = i * sg + j, i * sg + (j + 1) % sg; z, t = ((i + 1) % n) * sg + j, ((i + 1) % n) * sg + (j + 1) % sg; F.append([x, y, t, z])
    if not close: F += [list(range(sg))[::-1], [(n - 1) * sg + j for j in range(sg)]]
    put(V, F, mat, bone, mir=mir, tag=tag); OUT[s0].kind = 'wire'
def spike(base, d, L, w, bone, mir=True, flat=.45, side=None, mat='gold', tag='armor', wide=.28):      # ใบมีด/หนามผลึกหน้าตัดข้าวหลามตัด
    base, d = A(*base), nrm(A(*d)); s = A(*side) if side is not None else np.cross(d, A(0, 1, 0)); s = nrm(s - d * (s @ d)); u = np.cross(d, s); P = []
    for t, k in ((0, .45), (wide, 1.0)): P += [base + d * L * t + s * w * k, base + d * L * t + u * w * k * flat, base + d * L * t - s * w * k, base + d * L * t - u * w * k * flat]
    P.append(base + d * L); F = [[j, (j + 1) % 4, (j + 1) % 4 + 4, j + 4] for j in range(4)] + [[4 + j, 4 + (j + 1) % 4, 8] for j in range(4)] + [[3, 2, 1, 0]]
    V = np.array(P); put(V, vol(V, F), mat, bone, mir=mir, tag=tag)
def gem(c, n, rx, ry, bone, mir=True, up=(0, 0, 1), depth=.7, mat='gem', k=10, bezel='trim'):      # อัญมณีโดม + กรอบ
    n = nrm(A(*n)); v = A(*up); v = nrm(v - n * (v @ n)); u = np.cross(v, n); c = A(*c); a = np.arange(k) / k * TAU + (0 if k == 4 else math.pi / k); e = np.cos(a)[:, None] * u * rx + np.sin(a)[:, None] * v * ry
    V = np.concatenate([c + e, c + e * .55 + n * min(rx, ry) * depth, [c - n * .01]]); F = [[i, (i + 1) % k, (i + 1) % k + k, i + k] for i in range(k)] + [list(range(k, 2 * k))] + [[(i + 1) % k, i, 2 * k] for i in range(k)]
    put(V, vol(V, F), mat, bone, mir=mir, tag='gem', st=np.c_[(V - c) @ u / rx, (V - c) @ v / ry, 0 * V[:, 0], 0 * V[:, 0]]); OUT[-1].kind = 'gem'
    if bezel: wire(c + e * 1.12, min(rx, ry) * .17, bone, mir, bezel, close=True)
def front(x, z, off=.01, back=False, y0=-.01):      # จุดบนผิวลำตัว (ด้านหน้า/หลัง) ยกออก off
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); o = np.stack([x, np.full(x.shape, y0), z], -1).reshape(-1, 3); d = A(0, -1 if back else 1, 0); P = cast(BODY['C'], o, d, far=.4); return (P + d * off).reshape(*x.shape, 3)
def around(ctr, e1, e2, phi, off=.012, far=.3):      # ยิงเข้าหาแกน: ctr (…,3), phi มุมรอบ
    ctr = np.asarray(ctr, float); d = np.cos(phi)[..., None] * e1 + np.sin(phi)[..., None] * e2; P = cast(BODY['C'], ctr.reshape(-1, 3), d.reshape(-1, 3), far=far).reshape(d.shape)
    miss = np.linalg.norm(P - ctr, axis=-1) < .02; P = np.where(miss[..., None], ctr + d * .08, P); return P + d * off
# ---------- มงกุฎ + แผ่นหมวก ----------
ARC_C, ARC_R = A(0, -.115, 2.66), .235
def star4(a, b, w, mir=True):      # หนามดาวเรียว 4 หน้าตัด a → b
    a, b = A(*a), A(*b); d = nrm(b - a); spike(a, d, np.linalg.norm(b - a), w, 'crown', mir=mir, flat=.62, side=nrm(np.cross(d, A(0, 1, 0))), mat='crown', tag='crown', wide=.5)
def shard(a, b, w, wide=.3, mir=True):      # ผลึกเรียว a → b พร้อมเส้นเรืองตามสันและปลาย
    a, b = A(*a), A(*b); L = np.linalg.norm(b - a); d = (b - a) / L; s = nrm(np.cross(d, A(0, 1, 0))) if abs(d[1]) < .9 else A(1, 0, 0); u = np.cross(d, s)
    spike(a, d, L, w, 'crown', mir=mir, flat=.62, side=s, mat='crown', tag='crown', wide=wide)
    m = a + d * L * wide
    for o in (s * w, -s * w, u * w * .62): line([a + o * .45, m + o, b], [.0012, .0022, .0034], .9)
def cluster(p, d, k, mir=True):      # กระจุกผลึกที่โคน
    d = nrm(A(*d)); q = nrm(np.cross(d, A(0, 1, 0)))
    for t, l, y in ((.75, .058, .010), (-.75, .050, .010), (.38, .040, -.014), (-.40, .046, -.012)):
        e = nrm(d + q * t + A(0, y * 20, 0)); shard(p - d * .012, p - d * .012 + e * l * k, .0075 * k, .35, mir)
def crown():
    c = ARC_C; n0 = len(OUT); l0 = len(LINES)
    a = np.radians(np.linspace(-24, 90, 34)); U = np.stack([np.cos(a), 0 * a, np.sin(a)], 1); tp = np.interp(a, [a[0], a[0] + .5, a[-1]], [.12, 1, 1])
    wire(c + U * ARC_R, .0068 * tp, 'crown', True, 'crown', sg=6, tag='crown'); wire(c + U * (ARC_R - .0068), .0028 * tp, 'crown', True, 'crown_glow', sg=4, tag='crown')
    # หอกกลาง ยาวสุด
    b0 = c + A(0, 0, ARC_R - .045); shard(b0, (0, c[1], CROWN_TOP + .07), .023, .26, False); shard(b0 + A(0, 0, .02), b0 + A(0, 0, -.16), .018, .15, False); cluster(c + A(0, 0, ARC_R), (0, 0, 1), 1.15, False)
    for k in (1,): shard(c + A(0, 0, ARC_R + .065), c + A(.052, 0, ARC_R + .125), .0085, .3)
    # 3 ผลึกต่อข้าง งอกจากโค้ง ปลายเป็นง่ามดาว
    for deg, r1, w, sp in ((50, .405, .0135, .058), (4, .418, .0135, .056), (-22, .330, .0105, .036)):
        t = math.radians(deg); d = A(math.cos(t), 0, math.sin(t)); q = A(-math.sin(t), 0, math.cos(t)); base = c + d * (ARC_R - .014); tip = c + d * r1; shard(base, tip, w, .4)
        m = base + d * (r1 - ARC_R) * .66
        for k in (1, -1): shard(m - d * .012, m + q * k * sp * .62 + d * sp * .55, w * .55)
        cluster(c + d * ARC_R, d, 1.)
    # เอนหลัง 12 องศา
    th = math.radians(12); R = np.array([[1, 0, 0], [0, math.cos(th), -math.sin(th)], [0, math.sin(th), math.cos(th)]]); tilt = lambda V: c + (V - c) @ R.T
    for p in OUT[n0:]: p.V = tilt(p.V)
    LINES[l0:] = [(tilt(q), w, g) for q, w, g in LINES[l0:]]
    # แผ่นหมวกปัดหลัง: คิ้วรูป V, ขมับ, กราม — ปลายแหลมพ้นกะโหลก
    u = np.linspace(0, 1, 9); v = np.linspace(0, 1, 3)
    def fin(E0, E1, ridge=.008):
        a_, b_ = bez([tuple(hx(p)) for p in E0], u), bez([tuple(hx(p)) for p in E1], u); G = a_[:, None] + (b_ - a_)[:, None] * v[None, :, None]; G[:, 1] += nrm(A(.55, .5, .65)) * (ridge * np.sin(u * math.pi * .85 + .25))[:, None]
        shell(G, .0045, 'mask_edge', 'head', rim=0, ref=(0, -.02, 2.55), under=.003, tag='head'); M_ = G[:, 1]; ax_ = np.stack([0 * u, M_[:, 1] - .012, M_[:, 2] - .012], 1); In = M_ + (ax_ - M_) * (.66 * (1 - np.clip((u - .45) / .45, 0, 1)))[:, None]; shell(np.stack([M_, (M_ + In) / 2, In], 1), .004, 'mask', 'head', rim=0, ref=(0, .2, 2.6), under=.004, tag='head'); line(G[:, 0] + A(.003, .004, .001), .0022, 1.); line(G[:, -1] + A(.003, .003, 0), .0018, .8)
    fin([(.006, .122, 2.652), (.060, .112, 2.690), (.098, .02, 2.730), (.128, -.16, 2.835)], [(.012, .122, 2.622), (.082, .095, 2.642), (.112, -.01, 2.672), (.128, -.16, 2.835)])
    fin([(.076, .090, 2.618), (.108, .04, 2.636), (.122, -.05, 2.650), (.146, -.215, 2.702)], [(.080, .082, 2.575), (.102, .03, 2.564), (.108, -.06, 2.585), (.146, -.215, 2.702)])
    fin([(.072, .082, 2.532), (.100, .03, 2.524), (.108, -.04, 2.516), (.126, -.165, 2.515)], [(.056, .082, 2.482), (.076, .03, 2.466), (.086, -.04, 2.466), (.126, -.165, 2.515)])
    fin([(.004, .02, 2.760), (.030, -.03, 2.772), (.050, -.09, 2.77), (.055, -.20, 2.800)], [(.030, .02, 2.738), (.058, -.04, 2.732), (.070, -.10, 2.71), (.055, -.20, 2.800)])
# ---------- เกราะไหล่ซ้อน 3 ชั้น ----------
def pauldrons():
    s = np.linspace(-1, 1, 21); v = np.linspace(0, 1, 9); S, V = np.meshgrid(s, v, indexing='ij'); aS = np.abs(S)
    def layer(x0, tip, zc, ry, rh, drop, up, th, mat, wid, under_=.004):
        x1 = tip - .17 * aS ** 1.6; X = x0 + (x1 - x0) * V; ang = S * wid; k = 1 - .26 * V ** 2
        Z = zc + np.cos(ang) * rh * k - drop * np.sin(V * math.pi * .5) ** 2 + up * V ** 2.6 * (1 - .7 * aS ** 2); Y = -.018 + np.sin(ang) * ry * (1 - .38 * V ** 1.6)
        shell(np.stack([X, Y, Z], -1), th, mat, 'pauldron.R', rim=.0095, ref=(x0 - .02, -.015, zc - .16), under=under_)
    layer(.385, .640, 2.095, .162, .120, .050, .055, .011, 'gold_dk', 1.50)
    layer(.262, .628, 2.180, .158, .160, .100, .150, .014, 'gold', 1.36)
    t = np.linspace(0, 1, 12); C = bez([(.335, -.045, 2.325), (.345, -.08, 2.43), (.44, -.11, 2.47), (.545, -.14, 2.485)], t); wire(C, .026 * (1 - t) ** .8 + .001, 'pauldron.R', True, 'gold', sg=6)
    g = A(.335, .156, 2.232); gem(g + A(0, .008, 0), (.18, 1, .12), .040, .040, 'pauldron.R', k=12, mat='gem', depth=.8, bezel=None)
    for rr, r, mat in ((.050, .012, 'trim'), (.068, .010, 'gold')): wire([g + (math.cos(a) * rr, -.002, math.sin(a) * rr) for a in np.linspace(0, TAU, 20, endpoint=False)], r, 'pauldron.R', True, mat, close=True, sg=5)
# ---------- คอเสื้อ + แผ่นหลังรูป V ----------
def collar():
    u = np.linspace(-1, 1, 15); au = np.abs(u); x = u * .205; v = np.linspace(0, 1, 5)
    top = pl(au, (0, 2.305), (.3, 2.345), (.6, 2.29), (1, 2.33)); bot = pl(au, (0, 2.015), (.25, 2.12), (.6, 2.17), (1, 2.27))
    G = front(x[:, None], bot[:, None] + (top - bot)[:, None] * v[None], .016, back=True); shell(G, .012, 'gold', 'chest', mir=False, rim=.008, ref=(0, .2, 2.2))
    gem(front(0, 2.175, .034, back=True), (0, -1, 0), .034, .058, 'chest', mir=False, k=4, bezel='gold', depth=.8)
    for i, (z, w) in enumerate(((1.975, .085), (1.885, .072), (1.800, .060), (1.72, .050))):      # บั้งสันหลัง
        xx = u * w; b = z - .045 + .045 * au; G = front(xx[:, None], b[:, None] + (.028 + .0 * au)[:, None] * v[None, :3] * 2, .008, back=True); shell(G, .008, 'gold_dk', 'spine2' if i else 'chest', mir=False, rim=.0045, ref=(0, .2, z))
    a = np.linspace(.62 * math.pi, 1.38 * math.pi, 11); z = 2.405 - .03 * np.cos(a - math.pi) ** 8; C = np.stack([0 * z, np.full(11, -.012), z], -1); G = np.stack([around(C + A(0, 0, d), A(0, 1, 0), A(1, 0, 0), a, .008, .11) for d in (-.028 * 1, .0, .028)], 1); shell(G, .008, 'gold_dk', 'neck', mir=False, rim=.0045, ref=(0, 0, 2.4))
    # สายคอด้านหน้า: แถบบางจากต้นคอไปใต้เกราะไหล่
    t = np.linspace(0, 1, 9); xx = .045 + .20 * t; zz = 2.345 - .045 * t - .03 * np.sin(t * math.pi); G = front(xx[:, None], zz[:, None] + np.linspace(-.016, .016, 3)[None], .006, y0=-.02); shell(G, .008, 'gold', 'chest', rim=.0045, ref=(.1, -.2, 2.2))
# ---------- เข็มขัดรูป V ซ้อนชั้น + แผ่นสะโพกปลายแหลม ----------
def belt():
    phi = np.linspace(0, math.pi, 25); d = np.degrees(phi); v = np.linspace(0, 1, 4)
    def ring(top, bot, off, th, mat, rim):
        Z = bot[:, None] + (top - bot)[:, None] * v[None]; C = np.stack([0 * Z, np.full(Z.shape, -.012), Z], -1); P = around(C, A(0, 1, 0), A(1, 0, 0), phi[:, None] * np.ones((1, len(v))), off, .34)
        # ใต้เป้ายิงพลาดได้: บังคับรัศมีไม่ต่ำกว่าสะโพก
        rel = P - C; r = np.linalg.norm(rel, axis=-1); lim = np.minimum(.225, .17 + .0 * r); floor = 1 / np.sqrt((np.sin(phi)[:, None] / .19) ** 2 + (np.cos(phi)[:, None] / .135) ** 2); P = C + rel * (np.maximum(r, floor + off) / np.maximum(r, 1e-6))[..., None]
        shell(P, th, mat, 'hips', rim=rim, ref=(0, -.012, float(Z.mean())))
    ring(pl(d, (0, 1.625), (30, 1.672), (70, 1.695), (120, 1.66), (180, 1.70)), pl(d, (0, 1.455), (28, 1.565), (70, 1.615), (130, 1.585), (180, 1.525)), .012, .012, 'gold', .007)
    ring(pl(d, (0, 1.54), (30, 1.60), (80, 1.63), (180, 1.58)), pl(d, (0, 1.385), (28, 1.50), (60, 1.555), (110, 1.53), (180, 1.445)), .006, .009, 'gold_dk', .0055)
    # กรอบเพชรกลาง
    y = front(0, 1.575, .03)[1]
    gem((0, y + .012, 1.570), (0, 1, 0), .050, .082, 'hips', mir=False, k=4, bezel='gold', depth=.75)
    for s, z, L in ((1, 1.66, .11), (-1, 1.475, .12)): spike((0, y + .004, z), (0, .06, s), L, .032, 'hips', mir=False, flat=.35, side=(1, 0, 0))
    for a, b, L in (((.05, y, 1.545), (1, -.1, .8), .15), ((.045, y - .005, 1.50), (1, -.15, .25), .13)): spike(a, b, L, .024, 'hips', flat=.35, side=np.cross(nrm(A(*b)), A(0, 1, 0)))
    # แผ่นสะโพกโค้งยาว ขอบทองสัมฤทธิ์ ข้างละหนึ่ง
    u = np.linspace(0, 1, 15); v = np.linspace(0, 1, 6)
    def tasset(Ei, Eo, th, mat, bulge=.028, rim=.010):
        a, b = bez(Ei, u), bez(Eo, u); G = a[:, None] + (b - a)[:, None] * v[None, :, None]; G[:, :, 1] += np.sin(v * math.pi)[None] * bulge; shell(G, th, mat, 'hips', rim=rim, ref=(0, -.05, 1.4))
    tasset([(.100, .152, 1.585), (.190, .182, 1.43), (.140, .175, 1.27), (.285, .150, 1.075)], [(.245, .085, 1.665), (.375, .070, 1.50), (.290, .112, 1.30), (.292, .146, 1.085)], .011, 'gold_dk')
    tasset([(.150, .178, 1.53), (.215, .200, 1.43), (.190, .196, 1.33), (.262, .178, 1.19)], [(.232, .140, 1.60), (.315, .134, 1.49), (.270, .165, 1.37), (.268, .174, 1.195)], .007, 'greave', .012, .0065)
    tasset([(.235, .075, 1.66), (.30, .02, 1.52), (.30, .01, 1.42), (.365, -.02, 1.20)], [(.215, -.095, 1.66), (.34, -.115, 1.50), (.33, -.08, 1.38), (.372, -.028, 1.205)], .010, 'gold_dk', 0)
    gem((.232, .218, 1.425), (.12, 1, .05), .024, .085, 'hips', k=4, mat='gem', up=(-.12, 0, 1), depth=.6, bezel='trim')
# ---------- ปลอกแขนมีครีบ ----------
def bracers():
    ax = nrm(WRI - ELB); e1 = A(1, 0, 0); e1 = nrm(e1 - ax * (e1 @ ax)); e2 = np.cross(ax, e1); e2 = e2 if e2[1] > 0 else -e2
    phi = np.linspace(-math.pi, math.pi, 17); v = np.linspace(0, 1, 7); c = np.clip(np.cos(phi), 0, 1)
    top = .36 - .30 * c ** 4 - .06 * np.clip(-np.cos(phi), 0, 1) ** 4; bot = 1.0 - .07 * np.abs(np.sin(phi * 2))
    t = top[:, None] + (bot - top)[:, None] * v[None]; C = ELB + (WRI - ELB) * t[..., None]
    P = around(C, e1, e2, phi[:, None] * np.ones((1, len(v))), .009, .13); r = np.linalg.norm(P - C, axis=-1); d = (P - C) / r[..., None]; r = np.maximum(r, pl(t, (0, .03), (.3, .072), (.6, .060), (1, .044))); r = r + .022 * np.clip((.36 - t) / .3, 0, 1); P = C + d * r[..., None]
    shell(P, .010, 'gold', 'elbow.R', rim=.0065, ref=lambda G: ELB + ax * .2)
    for tt, rr in ((.62, .066), (.93, .052)):
        a = np.linspace(0, TAU, 18, endpoint=False); wire(ELB + (WRI - ELB) * tt + (np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2) * rr, .009, 'elbow.R', True, 'gold_dk', close=True)
    spike(ELB + (WRI - ELB) * .30 + e1 * .072, (.50, -.30, .85), .215, .048, 'elbow.R', flat=.22, side=nrm(np.cross(A(.5, -.3, .85), A(0, 1, 0))))      # ครีบศอก
    spike(ELB + (WRI - ELB) * .48 + e1 * .068, (.68, -.25, .42), .12, .034, 'elbow.R', flat=.22)
    spike(ELB + (WRI - ELB) * .20 - e2 * .06, (.1, -.8, .75), .13, .03, 'elbow.R', flat=.3)
    g = ELB + (WRI - ELB) * .60 + nrm(e1 + e2 * .9) * .078; gem(g, e1 + e2 * .9, .022, .045, 'elbow.R', k=4, up=-ax)
def wristring():      # วงครีบข้อมือซ้าย (ติดกับตัว ไม่หมุน) · ฝั่งขวาเป็น ring3
    c = WRING_C * A(-1, 1, 1); n = nrm(A(.45, .15, 1)); u = nrm(A(1, 0, 0) - n * n[0]); v = np.cross(n, u); a = np.linspace(0, TAU, 40, endpoint=False); e = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v
    P = np.stack([c + e * (WRING_R - .022) + n * .006, c + e * (WRING_R + .016) + n * .006, c + e * (WRING_R + .016) - n * .006, c + e * (WRING_R - .022) - n * .006], 1); V = P.reshape(-1, 3); F = [[i * 4 + j, ((i + 1) % 40) * 4 + j, ((i + 1) % 40) * 4 + (j + 1) % 4, i * 4 + (j + 1) % 4] for i in range(40) for j in range(4)]
    put(V, vol(V, F) if False else F, 'gold', 'wrist.L', mir=False, tag='armor')
    for k in (WRING_R - .022, WRING_R + .016): wire(c + e * k, .006, 'wrist.L', False, 'trim', close=True)
    for d in (u * -1, u, v, -v): spike(c + d * (WRING_R + .01), d, .055 if d[0] != -u[0] else .10, .018, 'wrist.L', mir=False, flat=.35, side=np.cross(n, d))
# ---------- สนับเข่า + ขอบรองเท้า ----------
def legaxis(z): return np.stack([np.interp(z, [ANK[2], KNE[2], HIP[2]], [ANK[0], KNE[0], HIP[0]]), np.interp(z, [ANK[2], KNE[2], HIP[2]], [ANK[1], KNE[1], HIP[1]]), z], -1)
def legplate(top, bot, phi, off, th, mat, rim=.0065, bone='shin.R', rmin=0, nv=9):
    v = np.linspace(0, 1, nv); Z = bot[:, None] + (top - bot)[:, None] * v[None]; C = legaxis(Z); P = around(C, A(0, 1, 0), A(1, 0, 0), phi[:, None] * np.ones((1, nv)), off, .14)
    rel = P - C; r = np.linalg.norm(rel, axis=-1); P = C + rel * (np.maximum(r, rmin) / r)[..., None]; shell(P, th, mat, bone, rim=rim, ref=lambda G: C.reshape(-1, 3).mean(0))
def legs():
    phi = np.linspace(-1.35, 1.35, 13); a = np.abs(phi)
    # สนับเข่า: โล่แหลมบน-ล่าง มีเพชรสี่แฉก
    legplate(pl(a, (0, 1.045), (.45, .93), (.9, .915), (1.35, .965)), pl(a, (0, .565), (.4, .70), (.9, .775), (1.35, .87)), phi, .012, .012, 'gold')
    p = front(KNE[0], .862, .03, y0=KNE[1]); star(p + A(0, .014, 0), (0, 1, 0), .085, .046, .085, .022, 'ridge', 'shin.R', mir=True, waist=.3)
    wire([p + A(math.cos(t) * .052, .002, math.sin(t) * .09) for t in np.linspace(0, TAU, 4, endpoint=False) + math.pi / 2], .008, 'shin.R', True, 'trim', close=True)
    # สนับแข้งผลึกรอบหน้าแข้ง สันนูน ครีบข้าง ขอบทองรูป V
    phi = np.linspace(-math.pi, math.pi, 25); a = np.abs(phi)
    top = pl(a, (0, .80), (.6, .73), (1.3, .79), (2.2, .66), (math.pi, .72)); bot = pl(a, (0, .235), (.8, .27), (math.pi, .25))
    v = np.linspace(0, 1, 11); Z = bot[:, None] + (top - bot)[:, None] * v[None]; C = legaxis(Z); P = around(C, A(0, 1, 0), A(1, 0, 0), phi[:, None] * np.ones((1, len(v))), 0., .15)
    ZS, RM = [.24, .34, .55, .72, .82], [.066, .060, .086, .088, .070]
    rel = P - C; r = np.linalg.norm(rel, axis=-1); P = C + rel / r[..., None] * (np.maximum(r, np.interp(Z, ZS, RM)) + .006)[..., None]
    shell(P, .006, 'greave', 'shin.R', rim=.0062, rimmat='trim', ref=lambda G: C.reshape(-1, 3).mean(0), tag='armor')
    def at(ph, vv):      # จุดบนแผ่นแข้งจาก (มุม, ความสูง 0..1)
        i = np.clip((ph + math.pi) / TAU * 24, 0, 23.999); j = np.clip(vv * 10, 0, 9.999); i0, j0 = i.astype(int), j.astype(int); fi, fj = (i - i0)[:, None], (j - j0)[:, None]
        q = (P[i0, j0] * (1 - fi) + P[i0 + 1, j0] * fi) * (1 - fj) + (P[i0, j0 + 1] * (1 - fi) + P[i0 + 1, j0 + 1] * fi) * fj
        return q + nrm((q - legaxis(q[:, 2])) * A(1, 1, 0)) * .008
    t = np.linspace(0, 1, 40); s_ = np.sin(math.pi * t)
    for ph, vv, w in ((-.55 + .75 * s_ + .25 * t, .06 + .88 * t, .0030), (.75 - .55 * np.sin(math.pi * t * 1.25), .12 + .70 * t, .0024), (1.55 + .45 * np.sin(TAU * t), .05 + .85 * t, .0022), (-1.6 + .35 * np.sin(TAU * t * .8), .10 + .75 * t, .0022)):
        line(at(ph, vv), .0002 + w * s_ ** .6, 1.)
    ph = np.linspace(-math.pi, math.pi, 60)
    for vv in (.945, .055): line(at(ph, 0 * ph + vv), .0017, .8)
    for z0 in (.665, .385):      # คิ้วทองรูป V
        ph = np.linspace(-1.5, 1.5, 17); zz = z0 - .085 * np.clip(1 - np.abs(ph) / 1.3, 0, 1); Cc = legaxis(zz); q = around(Cc, A(0, 1, 0), A(1, 0, 0), ph, 0, .15); rr = np.linalg.norm(q - Cc, axis=-1); q = Cc + (q - Cc) / rr[:, None] * (np.maximum(rr, np.interp(zz, ZS, RM)) + .018)[:, None]
        wire(q, .011 * np.sin(np.linspace(.2, math.pi - .2, 17)) + .002, 'shin.R', True, 'gold', sg=5)
    for base, d, L, w, bone in (((ANK[0] + .068, -.035, .62), (.75, -.45, .75), .16, .030, 'shin.R'), ((ANK[0] + .060, -.040, .36), (.65, -.55, .55), .115, .024, 'foot.R'), ((ANK[0] + .005, -.092, .30), (.02, -1, .6), .085, .022, 'foot.R')):
        d = nrm(A(*d)); spike(base, d, L, w, bone, flat=.25, mat='greave', side=nrm(np.cross(d, A(0, 1, 0))))
def gear(): crown(); pauldrons(); collar(); belt(); bracers(); wristring(); legs()
