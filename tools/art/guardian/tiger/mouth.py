# ช่องปากจริง: เพดาน–ลำคอ–พื้นปาก–เยื่อกระพุ้งแก้ม เป็นผิวต่อเนื่อง + ลิ้น ฟัน (ทำซีกขวา แล้วกลับด้าน)
import sys, os, math, numpy as np; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import *
import body as B
from paint import headq
def jworld(v): return B.world(B.jaw_pose(v))
YB, YC = -.045, .25      # ท้ายลำคอ, มุมปาก
def au(y): return np.interp(y, [YB, 0, .05, .12, .20, .30, .36, .42, .48, .52, .548], [.075, .14, .19, .205, .182, .176, .170, .158, .135, .105, .03])      # ครึ่งกว้างเหงือกบน
def al(y): return np.interp(y, [YB, 0, .05, .12, .18, .24, .30, .36, .42, .47, .515], [.07, .13, .20, .205, .182, .166, .146, .122, .092, .068, .02])      # ล่าง
UP_T = [(.016, .545), (.040, .540), (.063, .529), (.150, .215), (.145, .295), (.135, .372), (.116, .490)]      # โคนฟันบน (x, y)
LO_T = [(.012, .499), (.034, .494), (.055, .485), (.150, .190), (.122, .272), (.098, .345), (.080, .455)]      # โคนฟันล่าง
def bul(x, y, T): return np.max([np.exp(-((x - a) ** 2 + (y - b) ** 2) / .014 ** 2) for a, b in T], axis=0)
def cast(T, x, y, z0, dz):
    out = np.full(len(x), np.nan)
    for i in range(len(x)):
        h = T.ray_cast(Vector((max(x[i], .002), y[i], z0)), Vector((0, 0, dz)))
        if h[0] is not None: out[i] = h[0][2]
    return out
def surfaces(TH, TJ, ys, ns, nc):      # TH TJ = BVH ของหัว (พิกัดหัว) และกราม (พิกัดกรามก่อนอ้า)
    S = np.linspace(0, 1, ns); Y = np.repeat(ys[:, None], ns, 1); ny = len(ys)
    # เพดาน
    x = S[None] * au(ys)[:, None]; zg = B.lipz(Y) - .006; s = S[None] + 0 * Y
    z = zg + .006 * ss(.90, 1., s) - .012 * np.exp(-((s - .84) / .09) ** 2) * ss(.02, .12, Y) + .058 * np.clip(1 - (s / .80) ** 2, 0, None) * (.55 + .45 * ss(.55, .40, Y)) - .006 * bul(x, Y, UP_T)
    z += .0045 * np.maximum(np.sin((Y - .11) / .045 * TAU), 0) ** 2 * ss(.10, .14, Y) * ss(.50, .45, Y) * ss(.72, .55, s) * -1
    h = cast(TH, x.ravel(), Y.ravel(), -.45, 1).reshape(z.shape); h = np.where(np.isnan(h) | (h < zg - .03), 9, h); z = np.minimum(z, h - .007)
    pal = np.stack([x, Y, z], 2)
    # พื้นปาก
    x = S[None] * al(np.minimum(ys, .515))[:, None]; Yl = np.minimum(Y, .515); z = -.124 - .006 * ss(.90, 1., s) + .010 * np.exp(-((s - .84) / .09) ** 2) - .040 * np.clip(1 - (s / .76) ** 2, 0, None) * ss(.54, .30, Yl) + .006 * bul(x, Yl, LO_T)
    h = cast(TJ, x.ravel(), Yl.ravel(), .3, -1).reshape(z.shape); h = np.where(np.isnan(h) | (h > -.09), -9, h); z = np.maximum(z, h + .006)
    flo = np.stack([x, Yl, z], 2)
    return pal, flo
def quads(nu, nv): return np.array([t for i in range(nu - 1) for j in range(nv - 1) for a in [i * nv + j] for t in ((a, a + nv, a + nv + 1), (a, a + nv + 1, a + 1))])
def cavity(head_clay_vf, jaw_clay_vf, lod):
    TH = BVHTree.FromPolygons(head_clay_vf[0].tolist(), head_clay_vf[1].tolist()); TJ = BVHTree.FromPolygons(jaw_clay_vf[0].tolist(), jaw_clay_vf[1].tolist())
    if lod == 'h': ys = np.r_[np.linspace(YB, YC, 12), np.linspace(YC, .548, 28)[1:]]; ns, nc = 11, 7
    else: ys = np.array([YB, .02, .10, YC, .30, .40, .48, .548]); ns, nc = 5, 3
    pal, flo = surfaces(TH, TJ, ys, ns, nc); P, F, U, W, At = [], [], [], [], []; n = 0
    def add(pts, wj, uv, zone, dark, s, bulge, inward):
        nonlocal n
        nu, nv = wj.shape; v = pts.reshape(-1, 3); f = quads(nu, nv); nn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); c = v[f].mean(1)
        if (nn * (inward(c) - c)).sum() < 0: f = f[:, ::-1]
        P.append(v); F.append(f + n); U.append(uv.reshape(-1, 2)); W.append(wj.ravel()); At.append(np.stack([np.full(len(v), zone), dark.ravel(), s.ravel(), bulge.ravel()], 1)); n += len(v)
    ny = len(ys); S = np.linspace(0, 1, ns); v_ = (ys - YB) / (.548 - YB)
    ax = lambda c: np.stack([0 * c[:, 0], c[:, 1], -.135 - .1 * np.clip(c[:, 1], 0, .5)], 1)      # แกนกลางปาก
    def world_surf(q, wj): return B.world(q.reshape(-1, 3) * 1).reshape(q.shape) * (1 - wj)[..., None] + jworld(q.reshape(-1, 3)).reshape(q.shape) * wj[..., None]
    dk = lambda y: ss(.22, -.035, y)
    # เพดาน = head, พื้น = jaw
    for zone, q, wv, T in ((0, pal, 0., UP_T), (1, flo, 1., LO_T)):
        uv = np.stack([np.broadcast_to((0 if zone == 0 else .5) + .49 * S, (ny, ns)), np.broadcast_to(.6 * v_[:, None], (ny, ns))], 2)
        wj = np.full((ny, ns), wv)
        add(world_surf(q, wj), wj, uv, zone, dk(q[..., 1]), np.broadcast_to(S, (ny, ns)), bul(q[..., 0], q[..., 1], T), lambda c: B.world(np.stack([0 * c[:, 0], (c[:, 1] - B.HC[1]) / B.HS, np.full(len(c), -.13)], 1)) if zone == 0 else jworld(np.stack([0 * c[:, 0], (c[:, 1] - B.HC[1]) / B.HS, np.full(len(c), -.13)], 1)))
    # กระพุ้งแก้ม: ขอบบน → ขอบล่าง พับเว้าเข้าใน
    nb = int((ys <= YC + 1e-6).sum()); v = np.linspace(0, 1, nc); U_ = B.world(pal[:nb, -1]); L_ = jworld(flo[:nb, -1])
    w = ss(0, 1, v)[None] * np.ones((nb, 1)); q = U_[:, None] * (1 - v)[None, :, None] + L_[:, None] * v[None, :, None]
    fold = np.sin(math.pi * v)[None] * ss(YB - .02, .05, ys[:nb])[:, None]; q = q + np.stack([-.040 * fold, -.030 * fold * ss(.08, YC, ys[:nb])[:, None], 0 * fold], 2)
    q[:, 0] = U_; q[:, -1] = L_; uv = np.stack([np.broadcast_to(.49 * v, (nb, nc)), np.broadcast_to(.62 + .37 * (ys[:nb, None] - YB) / (YC - YB), (nb, nc))], 2)
    mid = B.world(np.array([[0, .09, -.14]]))[0]
    add(q, v[None] * np.ones((nb, 1)), uv, 2, dk(ys[:nb, None] * np.ones((1, nc))), 0 * w + .5, 0 * w, lambda c: np.broadcast_to(mid, c.shape))
    # ผนังคอท้ายสุด: โป่งเข้าไปข้างหลัง
    U_ = B.world(pal[0]); L_ = jworld(flo[0]); q = U_[None] * (1 - v)[:, None, None] + L_[None] * v[:, None, None]; q = q + np.stack([0 * q[..., 0], -.022 * np.sin(math.pi * v)[:, None] * np.cos(S * math.pi / 2)[None], 0 * q[..., 0]], 2); q[0] = U_; q[-1] = L_
    uv = np.stack([np.broadcast_to(.5 + .49 * S, (nc, ns)), np.broadcast_to(.62 + .37 * v[:, None], (nc, ns))], 2)
    add(q, v[:, None] * np.ones((1, ns)), uv, 3, np.ones((nc, ns)), np.broadcast_to(S, (nc, ns)), np.zeros((nc, ns)), lambda c: np.broadcast_to(mid, c.shape))
    V = np.concatenate(P); wj = np.concatenate(W); return V, np.concatenate(F), np.concatenate(U), {'head': 1 - wj, 'jaw': wj}, np.concatenate(At)
def tongue(lod):      # ลิ้นกว้างเต็มพื้นปาก ร่องกลาง ปลายยกงอ
    nu, na = (18, 11) if lod == 'h' else (6, 5); u = np.linspace(0, 1, nu); th = np.linspace(0, math.pi, na); U, T = np.meshgrid(u, th, indexing='ij')
    y = .005 + .485 * U; w = np.interp(U, [0, .25, .55, .78, .92, 1], [.075, .112, .104, .078, .052, .006]) * np.minimum(1, al(y) / .09 + .15)
    top = np.interp(U, [0, .3, .65, .85, 1], [-.158, -.130, -.136, -.130, -.110]); thick = np.interp(U, [0, .5, .85, 1], [.040, .040, .026, .006])
    x = w * np.sin(T) ** .8; c = np.cos(T); z = top - thick / 2 + thick / 2 * np.sign(c) * np.abs(c) ** .55 - .010 * np.exp(-(x / .014) ** 2) * (c > 0) * ss(1., .8, U)
    x[:, 0] = x[:, -1] = 0; q = np.stack([x, y, z], 2); v = jworld(q.reshape(-1, 3)); f = quads(nu, na); cen = jworld(np.stack([0 * u, .005 + .485 * u, np.interp(u, [0, .3, .65, .85, 1], [-.178, -.150, -.156, -.143, -.113])], 1))
    if (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * (v[f].mean(1) - np.repeat(cen, na, 0)[f].mean(1))).sum() < 0: f = f[:, ::-1]
    uv = np.stack([U, T / math.pi], 2).reshape(-1, 2); t = ss(.2, .75, U).ravel(); return v, f, uv, {'tongue': t, 'jaw': 1 - t}
def mouth_paint(D):
    A_, uv = D['A'], D['uv']; n = len(A_); zone, dark, s, bu = np.rint(A_[:, 0]).astype(int), A_[:, 1], A_[:, 2], np.clip(A_[:, 3], 0, 1); P = D['P']; q = headq(P); y = q[:, 1]
    base = lambda v: np.broadcast_to(A(*v), (n, 3)).astype(float).copy()
    c = base((.62, .24, .30)); c[zone == 2] = A(.44, .12, .17); c[zone == 3] = A(.20, .035, .055)
    rg = np.maximum(np.sin((y - .11) / .045 * TAU), 0) ** 2 * ss(.10, .14, y) * ss(.50, .45, y) * ss(.74, .56, s) * (zone == 0); c = mix(c, A(.42, .12, .18), rg * .9)
    c = mix(c, A(.44, .13, .19), (zone == 1) * ss(.72, .45, s)); c = mix(c, A(.80, .44, .48), bu * .75 * (zone < 2))
    c = c * (1 + .16 * (fbm(P, 45, 81) - .5) + .08 * (ns(P, 130, 82) - .5))[:, None]
    fold = (zone == 2) * np.sin(uv[:, 0] / .49 * math.pi * 3) ** 2; c = c * (1 - .12 * fold)[:, None]
    c = mix(c, A(.06, .01, .015), ss(.12, .95, dark) * np.where(zone == 2, .85, 1.))
    lip = ss(.925, .965, s) * (zone < 2) * ss(.10, .22, y); c = mix(c, A(.14, .06, .08), lip)
    return dict(c=np.clip(c * 1.28, 0, 1), h=.0005 * ns(P, 110, 83), g=np.zeros(n), r=.22 + .5 * ss(.3, .9, dark))
def tongue_paint(D):
    u, v = D['uv'][:, 0], D['uv'][:, 1]; n = len(u); P = D['P']; c = np.broadcast_to(A(.90, .46, .52), (n, 3)).astype(float).copy()
    c = mix(c, A(.50, .14, .22), ss(.35, .0, u)); c = mix(c, A(.62, .20, .28), ss(.40, .62, v)); c = c * (1 + .22 * (ns(P, 140, 84) - .5))[:, None]; mid = ss(.035, .008, v) * ss(1., .8, u); c = c * (1 - .28 * mid)[:, None]
    return dict(c=np.clip(c * 1.18, 0, 1), h=.0022 * ns(P, 150, 85) - .002 * mid, r=.24)
