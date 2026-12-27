# เจ้าแห่งจักรวาล: ชิ้นส่วน → คลี่ผิว → ลงสี (เนบิวลา ดาว เส้นขอบเรือง ทองสลัก ผ้าไล่สี) → อบ → กระดูก → cosmic.blend
# python build.py  (ต้องมี bpy numpy scipy xatlas pillow)
import sys, os, time, math, numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import Model, Part, unwrap, ns, fbm, ss, mix, reduce, reset, A, Vector, BVHTree, nrm, hsh
import body as B, gear, rings, cloth, rig as R, anim, bpy
from scipy.spatial import cKDTree
T0 = time.time()
CLS = ['crystal', 'crystal_hi', 'greave', 'mask', 'mask_edge', 'crown', 'crown_glow', 'glow', 'core', 'glow_soft', 'ridge', 'star', 'gold', 'gold_dk', 'trim', 'gem', 'ring', 'ring_dk', 'ring_edge', 'rune', 'thin_top', 'thin_mid', 'thin_low', 'thin_front', 'thin_rib1', 'thin_rib2', 'thin_rib3']
THIN = dict(thin_top=.55, thin_mid=.65, thin_low=.76, thin_front=.92, thin_rib1=.50, thin_rib2=.30, thin_rib3=.14)
B.OUT.clear(); bpy.ops.wm.read_factory_settings(use_empty=True); B.body(); B.head(); B.hands(); gear.gear(); rings.rings(); cloth.cloth(); P = list(B.OUT); BONES = R.bones(); print('parts', len(P), 'lines', len(B.LINES), round(time.time() - T0))
def normals(V, F, lim):      # แนวผิวต่อมุม: เรียบ แต่หักคมเมื่อหน้าเอียงเกิน lim องศา
    cr = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(cr, axis=1); fn = cr / np.maximum(ar, 1e-12)[:, None]; acc = np.zeros_like(V)
    for i in range(3): np.add.at(acc, F[:, i], fn * ar[:, None])
    N = nrm(acc)[F]; hard = (N * fn[:, None]).sum(2) < math.cos(math.radians(lim)); return np.where(hard[..., None], fn[:, None], N)
def lim(p): return 1 if p.mat[0] in ('mask', 'gem', 'crown') or p.tag in ('gem', 'crown', 'head') else 17 if p.tag in ('body', 'hand') else 80 if p.tag == 'cloth' or p.kind in ('wire', 'ring') and p.kind != 'ring' else 32
def tris(F, M):
    T, C, src = [], [], []
    for f, m in zip(F, M):
        for k in range(1, len(f) - 1): T.append((f[0], f[k], f[k + 1])); C.append(CLS.index(m))
    return np.array(T), np.array(C)
def wt(p, V, u=None):
    if p.tag == 'cloth': return R.cloth_w(p, V, u)
    return R.weights(p, V)
H = []
for p in P:
    T, C = tris(p.F, p.mat); ar = np.linalg.norm(np.cross(p.V[T[:, 1]] - p.V[T[:, 0]], p.V[T[:, 2]] - p.V[T[:, 0]]), axis=1); T, C = T[ar > 1e-10], C[ar > 1e-10]
    st = p.st if p.st is not None and p.kind in ('shell', 'gem', 'ring', 'cape', 'ribbon', 'front', 'back') else np.full((len(p.V), 4), 9.)
    Q = np.zeros((len(T), 3, 6)); Q[:, :, 0] = C[:, None]; Q[:, :, 1:5] = st[T]; Q[:, :, 5] = float(hsh(*p.V.mean(0), 5.))
    H.append(dict(p=p, T=T, C=C, N=normals(p.V, T, lim(p)), Q=Q, W=wt(p, p.V, p.st[:, 0] if p.tag == 'cloth' else None)))
# คลี่ผิว: ขยายชิ้นที่ต้องการความละเอียด
VS, FS = [], []; n = 0
for h in H:
    p = h['p']; k = 1.7 if p.tag == 'head' else 1.3 if p.tag in ('hand', 'gem', 'core') else .62 if p.tag == 'cloth' else .7 if p.kind == 'wire' else .85 if p.kind == 'ring' else 1.
    VS.append(p.V * k); FS.append(h['T'] + n); n += len(p.V)
VS, FS = np.concatenate(VS), np.concatenate(FS); print('unwrap', len(FS), round(time.time() - T0))
ix, uf, uv, asp = unwrap(VS, FS, pad=2, res=2048); assert (ix[uf] == FS).all(); UVc = uv[uf]; print('uv', asp, len(uv), round(time.time() - T0))
i = 0
for h in H: h['uv'] = UVc[i:i + len(h['T'])]; i += len(h['T'])
def part(items, lod):
    keys = sorted({(h['p'].mir, int(c)) for h in items for c in [0]})
    for mir in (True, False):
        for mat in ('body',) + tuple(THIN):
            V, U, N, Q, W = [], [], [], [], {}; n = 0
            for h in items:
                if h['p'].mir != mir: continue
                name = np.array([CLS[c] if CLS[c] in THIN else 'body' for c in h['C']]); z = name == mat
                if not z.any(): continue
                T = h['T'][z]; m = len(T) * 3; V.append(h.get('V', h['p'].V)[T].reshape(-1, 3)); U.append(h['uv'][z].reshape(-1, 2)); N.append(h['N'][z].reshape(-1, 3)); Q.append(h['Q'][z].reshape(-1, 6))
                for k, w in h['W'].items(): W.setdefault(k, []).append((n, np.broadcast_to(w, (len(h.get('V', h['p'].V)),))[T].ravel()))
                n += m
            if not n: continue
            WW = {}
            for k, l in W.items():
                a = np.zeros(n)
                for o, w in l: a[o:o + len(w)] = w
                WW[k] = a
            M.add(Part(np.concatenate(V), np.arange(n).reshape(-1, 3), np.concatenate(U), 'all', WW, np.concatenate(Q), mat=mat, mir=mir, N=np.concatenate(N)), lod)
M = Model('cosmic', BONES); part(H, 'h')
# ---------- ตัวเบา ----------
def bary_uv(Vh, T, UV, t, q):
    a, b, c = Vh[T[t]]; v0, v1, v2 = b - a, c - a, q - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; den = d00 * d11 - d01 * d01 + 1e-18; v = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den; return (1 - v - w) * UV[t, 0] + v * UV[t, 1] + w * UV[t, 2]
def charts(T, UV):
    key = np.c_[T.ravel(), np.round(UV.reshape(-1, 2) * 1e5)]; _, inv = np.unique(key, axis=0, return_inverse=True); F = inv.ravel().reshape(-1, 3); c = np.arange(F.max() + 1)
    while True:
        mn = c[F].min(1); c2 = c.copy(); [np.minimum.at(c2, F[:, j], mn) for j in range(3)]; c2 = c2[c2]
        if (c2 == c).all(): return c[F[:, 0]]
        c = c2
def lowmesh(h):      # → (จุด, หน้า, u ของผ้า) หรือ None = ตัดทิ้ง
    p, T = h['p'], h['T']; V = p.V
    if p.kind == 'wire':
        if p.mat[0] not in ('crown_glow', 'glow_soft', 'gold') or np.ptp(V, axis=0).max() < .1: return None
        v, f = reduce(V, T, max(12, int(len(T) * .3)), half=False); return v, f, None
    if p.kind == 'ring':
        if p.mat[0] == 'rune': return None
        m = 8; seg = (len(V) - m) // m; G = V[:seg * m].reshape(seg, m, 3)[::2][:, [0, 2, 5, 7]]; a, k = G.shape[:2]; F = []
        for i in range(a):
            for j in range(k): q = [i * k + j, ((i + 1) % a) * k + j, ((i + 1) % a) * k + (j + 1) % k, i * k + (j + 1) % k]; F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
        return G.reshape(-1, 3), np.array(F), None
    if p.tag == 'cloth':
        nu, nv = p.grid; iu = np.unique(np.round(np.linspace(0, nu - 1, max(7, nu // 2))).astype(int)); iv = np.unique(np.round(np.linspace(0, nv - 1, 19 if p.kind == 'cape' else 3 if p.kind == 'ribbon' else 5)).astype(int)); G = V.reshape(nu, nv, 3)[iu][:, iv]; a, k = G.shape[:2]; F = []
        for i in range(a - 1):
            for j in range(k - 1): q = i * k + j; F += [[q, q + k, q + k + 1], [q, q + k + 1, q + 1]]
        return G.reshape(-1, 3), np.array(F), p.st.reshape(nu, nv, 4)[iu][:, iv][..., 0].ravel()
    if p.tag == 'gem' and len(T) > 16 and np.ptp(V, axis=0).max() < .05: return None
    r = dict(body=.21, hand=.22, armor=.17, head=.6, crown=.7).get(p.tag, .35)
    if len(T) <= 24: return V, T, None
    v, f = reduce(V, T, max(10, int(len(T) * r)), half=False); return v, f, None
L = []
for h in H:
    p = h['p']; got = lowmesh(h)
    if got is None: continue
    lv, lf, lu = got; Vh, T = p.V, h['T']; cr = np.linalg.norm(np.cross(lv[lf[:, 1]] - lv[lf[:, 0]], lv[lf[:, 2]] - lv[lf[:, 0]]), axis=1); lf = lf[cr > 1e-10]
    ch = charts(T, h['uv']); tree = BVHTree.FromPolygons(Vh.tolist(), T.tolist()); sub = {}; U = np.zeros((len(lf), 3, 2)); C = np.zeros(len(lf), int)
    for i, f in enumerate(lf):
        t0 = tree.find_nearest(Vector(lv[f].mean(0)))[2]; k = ch[t0]; C[i] = h['C'][t0]
        if k not in sub: j = np.nonzero(ch == k)[0]; sub[k] = (BVHTree.FromPolygons(Vh.tolist(), T[j].tolist()), j)
        t, j = sub[k]
        for q in range(3): r = t.find_nearest(Vector(lv[f[q]])); U[i, q] = bary_uv(Vh, T, h['uv'], j[r[2]], np.array(r[0]))
    L.append(dict(p=p, V=lv, T=lf, C=C, uv=np.clip(U, 0, 1), N=normals(lv, lf, lim(p)), Q=np.zeros((len(lf), 3, 6)), W=wt(p, lv, lu)))
tc = lambda X: sum(len(h['T']) * (2 if h['p'].mir else 1) for h in X); by = {}
for h in L: k = h['p'].kind or h['p'].tag; k = h['p'].tag if k in ('shell', 'wire') else k; by[k] = by.get(k, 0) + len(h['T']) * (2 if h['p'].mir else 1)
print('low tris', tc(L), by, 'high', tc(H), round(time.time() - T0))
part(L, 'l')
# ---------- สี ----------
C = lambda *v: A(*v)
LP = np.concatenate([q[0] for q in B.LINES]); LW = np.concatenate([q[1] for q in B.LINES]); LG = np.concatenate([np.full(len(q[0]), q[2]) for q in B.LINES]); LT = cKDTree(LP)
def stars(p, f, prob, r):      # จุดดาว: ช่องละหนึ่งจุด (บางช่อง) รัศมี r เมตร
    q = p * f; I = np.floor(q); h = [hsh(I[:, 0], I[:, 1], I[:, 2], k) for k in (1, 2, 3, 4)]; c = I + .2 + .6 * np.stack(h[:3], 1); d = np.linalg.norm(q - c, axis=1) / f; return ss(r, r * .4, d) * (h[3] < prob) * (.55 + .45 * h[0])
def seg2(x, y, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay; t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1); return np.hypot(x - ax - t * dx, y - ay - t * dy)
def glyphs(x, idx):      # อักขระรูนสมมติ: x,y ใน -1..1 ต่อช่อง → ระยะถึงเส้น
    px, y = x; h = lambda k: hsh(idx, k, 3.); kind = (h(1) * 4).astype(int); d = np.full(len(px), 9.)
    r = np.hypot(px, y); circ = np.minimum(np.abs(r - .72), np.where(h(2) < .5, r - .10, seg2(px, y, (0, -.4), (0, .4)))); circ = np.minimum(circ, np.where(h(3) < .5, seg2(px, y, (-.35, 0), (.35, 0)), 9))
    pts = [(-.6, -.75), (.6, -.75), (.6, .75), (-.6, .75), (0, .75), (0, -.75), (-.6, 0), (.6, 0), (0, 0)]; st = d.copy()
    for k in range(3):
        ia = (h(10 + k) * 9).astype(int); ib = (ia + 1 + (h(20 + k) * 8).astype(int)) % 9; P_ = np.array(pts)
        a, b = P_[ia], P_[ib]; dx, dy = (b - a).T; t = np.clip(((px - a[:, 0]) * dx + (y - a[:, 1]) * dy) / (dx * dx + dy * dy), 0, 1); st = np.minimum(st, np.hypot(px - a[:, 0] - t * dx, y - a[:, 1] - t * dy))
    return np.where(kind == 0, circ, st)
def paint(D):
    p, N, Q, ao = D['P'], D['N'], D['A'], D['ao']; n = len(p); k = np.round(Q[:, 0]).astype(int); s0, s1, s2, s3, rnd = Q[:, 1], Q[:, 2], Q[:, 3], Q[:, 4], Q[:, 5]
    c = np.zeros((n, 3)); h = np.zeros(n); g = np.zeros(n); r = np.full(n, .45); m = np.zeros(n); is_ = lambda *q: np.isin(k, [CLS.index(x) for x in q]); fill = lambda v, z: np.broadcast_to(C(*v), (int(z.sum()), 3))
    d, j = LT.query(p, k=6, distance_upper_bound=.03); j = np.minimum(j, len(LP) - 1); w = LW[j]; core_ = (ss(1.55, .65, d / w) * LG[j]).max(1); halo = (ss(.020, .002, d) * LG[j]).max(1); d0 = d[:, 0]; soft = (np.exp(-(d / .0105) ** 2) * LG[j] * ss(.0002, .0016, w)).max(1)
    # ผลึก
    z = is_('crystal', 'crystal_hi', 'greave', 'mask', 'mask_edge')
    if z.any():
        q = p[z]; kk = k[z]; N_ = len(q)
        base = np.tile(C(.165, .085, .38), (N_, 1)); base[kk == 1] = C(.33, .26, .68); base[kk == 2] = C(.16, .13, .46); base[kk == 3] = C(.12, .07, .31); base[kk == 4] = C(.27, .25, .68)
        reg = np.clip(ss(.30, .08, np.abs(q[:, 2] - 1.20) - .12) + ss(.22, .05, np.abs(q[:, 2] - 2.12)) + ss(.36, .5, q[:, 0]) * ss(1.4, 1.7, q[:, 2]), 0, 1)      # ต้นขา อก แขน
        wp = q + .10 * np.stack([ns(q, 5, 60) - .5, ns(q, 5, 61) - .5, ns(q, 5, 62) - .5], 1); cloud = np.zeros(N_); dim = np.where(kk == 3, .45, 1.)
        for f, sd, col, core, lo, amt in ((2.6, 11, (.20, .30, .85), (.45, .60, 1.), .46, .92), (4.6, 23, (.55, .15, .60), (.85, .45, .92), .49, .9), (9., 37, (.42, .25, .80), (.70, .60, 1.), .54, .65), (6.5, 41, (.03, .01, .14), None, .52, .65)):
            v = fbm(wp, f, sd); a_ = amt * ss(lo, lo + .20, v) * (1 if sd == 41 else (.6 + .4 * reg) * dim); base = mix(base, C(*col), a_)
            if core: cc = ss(lo + .14, lo + .30, v) * a_; base = mix(base, C(*core), .7 * cc); cloud = np.maximum(cloud, .55 * a_ + .6 * cc)
        fine = stars(q, 34, .30, .0038); big = stars(q, 13, .14, .0070); st = np.maximum(fine, big) * np.where(kk == 3, .4, 1)
        rim = ss(.74, .97, np.abs(N[z][:, 0])) * ss(.10, .20, np.abs(q[:, 0])) * (kk != 3); base = mix(base, C(.42, .50, 1.), .34 * rim)
        sf = soft[z]; base = mix(base, C(.48, .24, .92), .62 * sf); li = core_[z]; base = mix(base, C(.82, .91, 1.), li); base = mix(base, C(.92, .94, 1.), st)
        gg = np.maximum(.68 * li, .75 * st); gg = np.maximum(gg, .12 * sf); gg = np.maximum(gg, .17 * np.clip(cloud, 0, 1)); gg = np.maximum(gg, .14 * rim); gg[kk == 4] = np.maximum(gg[kk == 4], .16)
        c[z] = base; g[z] = gg; h[z] = -.0018 * ss(.016, .004, d0[z]) + .0014 * ss(.0045, .001, d0[z]); r[z] = .34
        # ดาวสี่แฉกกลางหน้าผาก: แกนสว่าง ฟุ้งนุ่ม รัศมีล่างจางลงกลางหน้า
        fz = (k == CLS.index('mask')) | (k == CLS.index('mask_edge')) | is_('glow'); fz &= (p[:, 1] > .03) & (N[:, 1] > .12) & (np.abs(p[:, 2] - 2.61) < .2)
        if fz.any():
            dx, dz = np.abs(p[fz, 0]), p[fz, 2] - 2.612; ray = lambda along, across, L, W: np.clip(1 - along / L, 0, 1) * ss(1.25, .35, across / (W * np.clip(1 - along / L, .06, 1)))
            up = ray(np.abs(dz), dx, .115, .011) * (dz >= 0); dn = ray(np.abs(dz), dx, .15, .011) ** .55 * (dz < 0); side = ray(dx, np.abs(dz), .070, .010); rad = np.hypot(dx, dz)
            star_ = np.clip(np.maximum(np.maximum(up, dn), side) * 1.6 + ss(.020, .007, rad), 0, 1); glo = np.exp(-(rad / .034) ** 2)
            c[fz] = mix(mix(c[fz], C(.56, .55, 1.), .8 * glo), C(.97, .99, 1.), star_); g[fz] = np.maximum(np.maximum(g[fz], .34 * glo), star_); h[fz] *= (1 - star_)
    z = is_('crown')
    if z.any():
        q = p[z]; v = ss(.10, .42, np.hypot(q[:, 0], q[:, 2] - gear.ARC_C[2])); base = mix(fill((.24, .13, .58), z), C(.50, .42, .92), v); sp = stars(q, 40, .04, .0030); li = core_[z]; base = mix(mix(base, C(.55, .62, 1.), .5 * halo[z]), C(.85, .93, 1.), np.maximum(li, sp)); c[z] = base; g[z] = np.maximum(np.maximum(.14 + .34 * ss(.6, 1., v), .7 * sp), np.maximum(.85 * li, .3 * halo[z])); r[z] = .16
    for name, col, gv in (('crown_glow', (.62, .68, 1.), .70), ('glow', (.80, .90, 1.), .85), ('star', (.93, .96, 1.), 1.), ('core', (.97, .93, 1.), 1.), ('glow_soft', (.80, .68, 1.), .72), ('ridge', (.62, .80, 1.), .62)):
        z = is_(name); c[z] = C(*col); g[z] = gv; r[z] = .3
    # ทองสัมฤทธิ์
    z = is_('gold', 'gold_dk', 'trim')
    if z.any():
        q = p[z]; kk = k[z]; base = np.tile(C(.43, .33, .25), (len(q), 1)); base[kk == CLS.index('gold_dk')] = C(.28, .22, .175); base[kk == CLS.index('trim')] = C(.60, .50, .36)
        base = base * (.84 + .32 * fbm(q, 7, 70))[:, None]; e = np.minimum(np.minimum(s0[z], s1[z]), np.minimum(s2[z], s3[z])); sh = e < 5
        line = np.where(sh, ss(.0040, .0017, np.abs(e - .019)), 0); along = np.where(s0[z] < s2[z], s2[z], s0[z]); scroll = np.where(sh, ss(.0040, .0017, np.abs(e - .034 - .007 * np.sin(along * 95))) * ss(.0, .02, e - .022), 0); wr = ss(.0028, .001, np.abs(ns(q, 14, 71) - .5) * .05) * (~sh)
        eng = np.clip(line + scroll + .7 * wr, 0, 1); worn = np.where(sh, ss(.007, .002, e), ss(.62, .80, ns(q, 16, 72)) * .5)
        base = mix(base, C(.13, .085, .06), .85 * eng); base = mix(base, C(.88, .79, .62), .85 * worn); c[z] = base; h[z] = -.0024 * eng; r[z] = .30 + .2 * eng; m[z] = .88; g[z] = .05 * worn
    z = is_('gem')
    if z.any():
        a, b = s0[z], s1[z]; rad = np.hypot(a, b); base = mix(fill((.55, .85, 1.), z), C(.03, .17, .62), ss(.1, 1.0, rad))
        st = np.maximum(ss(.16, .03, np.abs(a)) * ss(.95, .1, np.abs(b)), ss(.16, .03, np.abs(b)) * ss(.95, .1, np.abs(a))); st = np.maximum(st, ss(.30, .08, rad)); c[z] = mix(base, C(.96, .99, 1.), st); g[z] = np.maximum(.30, .92 * st); r[z] = .06
    z = is_('ring', 'ring_dk', 'ring_edge', 'rune')
    if z.any():
        q = p[z]; kk = k[z]; base = np.tile(C(.42, .33, .23), (len(q), 1)); base[kk == CLS.index('ring_dk')] = C(.15, .11, .10); base[kk == CLS.index('ring_edge')] = C(.64, .52, .34); base = base * (.86 + .28 * fbm(q, 9, 80))[:, None]
        gv = np.zeros(len(q)); hh = np.zeros(len(q)); gz = kk == CLS.index('ring_dk')
        if gz.any():
            arc, ac, tot = s0[z][gz], s1[z][gz], s2[z][gz]; num = np.round(tot / .034); u = arc / tot * num; idx = np.floor(u); gx = (u - idx - .5) * 2 / .72; gy = ac / .42; dist = glyphs((gx, gy), idx + np.round(tot * 100) * 37)
            ink = ss(.20, .09, dist) * (np.abs(gx) < 1.15) * (np.abs(gy) < 1.15); rail = ss(.07, .03, np.abs(np.abs(ac) - .52)); sel = np.nonzero(gz)[0]
            base[sel] = mix(mix(base[sel], C(.60, .50, .32), rail), C(.76, .70, 1.), ink); gv[sel] = .62 * ink; hh[sel] = -.0012 * ink
        c[z] = base; g[z] = gv; h[z] = hh; r[z] = .32; m[z] = np.where(gv > .2, .2, .82)
    # ผ้าผลึก
    z = is_('thin_top', 'thin_mid', 'thin_low', 'thin_front', 'thin_rib1', 'thin_rib2', 'thin_rib3')
    if z.any():
        q = p[z]; u, v, ed, hem = s0[z], s1[z], s2[z], s3[z]; front = k[z] == CLS.index('thin_front'); G_ = ((0, (.10, .48, .60)), (.24, (.20, .55, .80)), (.48, (.24, .34, .76)), (.68, (.42, .27, .70)), (.86, (.72, .38, .72)), (1, (.95, .55, .76)))
        uu = u + .09 * (fbm(q, 4, 90) - .5); base = np.stack([np.interp(uu, [a for a, _ in G_], [b[i] for _, b in G_]) for i in range(3)], 1)
        base[front] = mix(fill((.72, .80, .92), front), C(.42, .52, .76), ss(.2, 1., u[front]))
        fold = ss(.90, 1., np.sin(v * 37 + 2.2 * np.sin(v * 9 + u * 3) + u * 2)) * ss(.05, .3, u); shade = .5 + .5 * np.sin(v * math.tau * 6 + .4 + 2.)
        base = base * np.where(front, 1, .80 + .34 * shade)[:, None]; base = mix(base, C(.72, .86, 1.), .45 * fold)
        hd = np.minimum(np.where(ed < 5, ed, 9), np.where(u > .5, hem, 9)); rib = k[z] >= CLS.index('thin_rib1'); line = ss(.0075, .0030, hd) * np.where(rib, .22, 1); near = ss(.06, .0, hd); sp = np.maximum(stars(q, 30, .10, .0042), stars(q, 55, .22, .0030) * ss(.55, .95, u)) * (~front | (u > .7))
        base = mix(base, C(.84, .90, 1.), np.maximum(line, sp)); base = mix(base, C(.95, .72, .95), .3 * near * ss(.5, .9, u))
        base = mix(base, C(.62, .78, 1.), np.where(rib, .34, 0)); c[z] = base; g[z] = np.maximum(np.maximum(np.maximum(.66 * line, .8 * sp), np.where(rib, .20, 0)), np.where(front, .04, .11) + .10 * fold); h[z] = .0016 * fold; r[z] = .36
    fac = .5 + .5 * np.clip(ao, 0, 1) ** 1.1; lit = np.clip(g * 1.6, 0, 1); c = np.clip(c / (1 + (fac - 1) * lit)[:, None], 0, 1)
    return dict(c=c, h=h, g=g, r=np.clip(r, .03, 1), m=m)
M.noao = ('cloth', 'tmp')
M.rect('all', 2040, 2040, paint, pad=2)
M.bake(aorays=28, aofar=.30, aomin=.5, cavk=.10); print('baked', round(time.time() - T0))
from scipy import ndimage as nd
M.tex['normal'] = np.stack([nd.gaussian_filter(M.tex['normal'][..., i].astype(np.float32), .9) for i in range(3)], 2).round().astype(np.uint8)
M.tex['rough'] = np.clip(nd.median_filter(M.tex['rough'], 3).astype(int) // 8 * 8 + 4, 0, 255).astype(np.uint8)
for k, q in dict(normal=3, color=3, glow=4, metal=8).items(): M.tex[k] = np.clip((M.tex[k].astype(int) + q // 2) // q * q, 0, 255).astype(np.uint8)
def finish(ob):      # ความโปร่งของผ้า + แยกวงแหวนเป็นวัตถุของตัวเอง ผูกกระดูก ring1..3
    for k, a in THIN.items():
        m = bpy.data.materials.get(k)
        if m: m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a
    for lod in 'hl':
        src = bpy.data.objects[f'cosmic_{lod}']; hidden = src.hide_viewport; src.hide_viewport = False
        for k in (1, 2, 3):
            gi = src.vertex_groups[f'ring{k}'].index; sel = np.array([any(g.group == gi and g.weight > .5 for g in v.groups) for v in src.data.vertices])
            o = src.copy(); o.data = src.data.copy(); o.name = f'ring{k}' + ('' if lod == 'h' else '_l'); o.data.name = o.name; bpy.context.scene.collection.objects.link(o)
            def cut(obj, keep):
                import bmesh; bm = bmesh.new(); bm.from_mesh(obj.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(~keep)[0]], context='VERTS'); bm.to_mesh(obj.data); bm.free()
            cut(o, sel); cut(src, ~sel)
            o.modifiers.clear(); o.vertex_groups.clear(); c = Vector(tuple(float(x) for x in rings.basis(k)[0])); o.data.transform(__import__('mathutils').Matrix.Translation(-c))
            b = ob.data.bones[f'ring{k}']; o.parent = ob; o.parent_type = 'BONE'; o.parent_bone = f'ring{k}'; bpy.context.view_layer.update()
            o.matrix_world = __import__('mathutils').Matrix.Translation(c); o.hide_viewport = o.hide_render = lod == 'l'
        src.hide_viewport = hidden
    bpy.context.view_layer.update()
    anim.build(ob)
    for o in bpy.data.objects:
        if o.type == 'MESH': o.data.calc_loop_triangles(); print(o.name, len(o.data.loop_triangles), 't', [round(x, 3) for x in o.matrix_world.translation])
M.save(HD + '/cosmic.blend', actions=finish); print('done', round(time.time() - T0))
# ขนาดภาพเมื่อแพ็กเป็น WebP คุณภาพ 80
import io
from PIL import Image
for k, a in M.tex.items():
    b = io.BytesIO(); Image.fromarray(a[::-1]).save(b, 'WEBP', quality=80, method=6); print('webp', k, round(len(b.getvalue()) / 1e6, 2), 'MB')
