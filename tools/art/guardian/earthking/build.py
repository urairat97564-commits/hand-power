# ปั้นราชาแห่งธรณีทั้งตัว: ชิ้นส่วน → คลี่ผิวแผ่นเดียว → ลงสี (เส้นลาวา หินสลัก ทองลายสลัก) → อบ → กระดูก → earthking.blend
# python build.py  (ต้องมี bpy numpy scipy xatlas pillow)
import sys, os, time, math, numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import Model, Part, unwrap, cells, vn, ns, fbm, ss, mix, reduce, reset, A, Vector, BVHTree, nrm, hsh
import model as MD, body as B
T0 = time.time()
CLS = ['rock', 'edge', 'face', 'faceedge', 'core', 'gold', 'golddk', 'armor', 'beard', 'beard_dk', 'mous', 'mous_dk', 'ruby', 'eye', 'glow']
def tris(F, M):      # แตกหลายเหลี่ยมเป็นสามเหลี่ยม
    T, C = [], []
    for f, m in zip(F, M):
        for k in range(1, len(f) - 1): T.append((f[0], f[k], f[k + 1])); C.append(CLS.index(m))
    return np.array(T), np.array(C)
def normals(V, F, smooth):      # แนวผิวต่อมุม: หน้าใหญ่แบน ขอบลบมุมไล่มน · หักคมเมื่อเกิน 50°
    cr = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(cr, axis=1); fn = cr / np.maximum(ar, 1e-12)[:, None]; acc = np.zeros_like(V); w = fn * (ar if smooth else ar ** 2)[:, None]
    for i in range(3): np.add.at(acc, F[:, i], w)
    N = nrm(acc)[F]
    if not smooth: hard = (N * fn[:, None]).sum(2) < .64; N = np.where(hard[..., None], fn[:, None], N)
    return N
def corner_data(p, T, C):      # คุณสมบัติต่อมุม: [ชนิด, s, t, สุ่มประจำชิ้น, ระยะถึงแกนลาวา (หน้าด้านข้างเท่านั้น)]
    n = len(T); Q = np.zeros((n, 3, 5)); Q[:, :, 0] = C[:, None]; Q[:, :, 1:3] = p.st[T]; Q[:, :, 3] = float(hsh(*p.V.mean(0), 5.)); Q[:, :, 4] = 1.
    if p.tag == 'rock' and not p.free and not p.bone.startswith('front'):
        V0 = p.V0; d = np.full(len(V0), 9.); g = np.zeros((len(V0), 3))
        for Cl in B.CORE.values():
            q = B.dist(Cl.L, V0); gr = np.stack([B.dist(Cl.L, V0 + e) - q for e in np.eye(3) * .01], 1); m = q < d; d = np.where(m, q, d); g[m] = gr[m]
        cr = nrm(np.cross(V0[T[:, 1]] - V0[T[:, 0]], V0[T[:, 2]] - V0[T[:, 0]])); side = (nrm(g[T].sum(1)) * cr).sum(1) < .55; Q[:, :, 4] = np.where(side[:, None], d[T], 1.)
    return Q
# ---------- รวมผิวละเอียด ----------
P = MD.pieces(); BONES = MD.bones(); BD = {b[0]: (np.asarray(b[2], float), np.asarray(b[3], float)) for b in BONES}
M = Model('earthking', BONES); H = []
for p in P:
    T, C = tris(p.F, p.mat); ar = np.linalg.norm(np.cross(p.V[T[:, 1]] - p.V[T[:, 0]], p.V[T[:, 2]] - p.V[T[:, 0]]), axis=1); T, C = T[ar > 1e-9], C[ar > 1e-9]
    H.append(dict(p=p, T=T, N=normals(p.V, T, p.smooth), Q=corner_data(p, T, C), W=MD.weights(p, p.V, BD)))
# คลี่ผิว: ขยายชิ้นที่ต้องการความละเอียด (หัว ทอง) หดแกนใน
VS, FS = [], []; n = 0
for h in H:
    p = h['p']; k = 1.7 if p.g == 'head' else .45 if p.tag == 'core' else 1.15 if p.tag in ('gold', 'gem') else 1.
    VS.append(p.V * k); FS.append(h['T'] + n); n += len(p.V)
VS, FS = np.concatenate(VS), np.concatenate(FS); print('unwrap', len(FS), round(time.time() - T0))
ix, uf, uv, asp = unwrap(VS, FS, pad=2, res=2048); assert (ix[uf] == FS).all(); UVc = uv[uf]; print('uv', asp, len(uv), round(time.time() - T0))
i = 0
for h in H: h['uv'] = UVc[i:i + len(h['T'])]; i += len(h['T'])
def part(items, lod):
    for mir in (True, False):
        V, U, N, Q, W = [], [], [], [], {}; n = 0; got = [h for h in items if h['p'].mir == mir]
        for h in got:
            T = h['T']; m = len(T) * 3; V.append(h['V' if 'V' in h else 'p'][T].reshape(-1, 3) if 'V' in h else h['p'].V[T].reshape(-1, 3)); U.append(h['uv'].reshape(-1, 2)); N.append(h['N'].reshape(-1, 3)); Q.append(h['Q'].reshape(-1, 5))
            for k, w in h['W'].items(): W.setdefault(k, []).append((n, np.asarray(w)[T].ravel()))
            n += m
        WW = {}
        for k, l in W.items():
            a = np.zeros(n)
            for o, w in l: a[o:o + len(w)] = w
            WW[k] = a
        M.add(Part(np.concatenate(V), np.arange(n).reshape(-1, 3), np.concatenate(U), 'all', WW, np.concatenate(Q), mir=mir, N=np.concatenate(N)), lod)
part(H, 'h')
# ---------- ตัวเบา: รูปหยาบของแต่ละชิ้น + uv จากผิวละเอียดของชิ้นเดียวกัน ----------
def bary_uv(Vh, T, UV, t, q):
    a, b, c = Vh[T[t]]; v0, v1, v2 = b - a, c - a, q - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; den = d00 * d11 - d01 * d01 + 1e-18; v = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den; return (1 - v - w) * UV[t, 0] + v * UV[t, 1] + w * UV[t, 2]
def charts(T, UV):      # หน้าไหนอยู่แผ่นคลี่เดียวกัน (ใช้มุมร่วมที่ uv ตรงกัน)
    key = np.c_[T.ravel(), np.round(UV.reshape(-1, 2) * 1e5)]; _, inv = np.unique(key, axis=0, return_inverse=True); F = inv.ravel().reshape(-1, 3); c = np.arange(F.max() + 1)
    while True:
        mn = c[F].min(1); c2 = c.copy(); [np.minimum.at(c2, F[:, j], mn) for j in range(3)]; c2 = c2[c2]
        if (c2 == c).all(): return c[F[:, 0]]
        c = c2
L = []
for h in H:
    p = h['p']; Vh, T = p.V, h['T']; diag = np.linalg.norm(np.ptp(Vh, axis=0))
    if p.tag == 'head' and p.smooth is False and diag < .2 and p.mat[0] == 'face': continue      # เปลือกตา/ก้อนเล็ก ตัวเบาไม่ต้องมี
    if p.low is not None: lv, lf = p.low; lf, _ = tris(lf, ['rock'] * len(lf)); lv = np.asarray(lv)
    elif len(T) > 24: lv, lf = reduce(Vh, T, max(10, int(len(T) * (.14 if len(T) > 300 else .28))), half=False)
    else: lv, lf = Vh, T
    cr = np.linalg.norm(np.cross(lv[lf[:, 1]] - lv[lf[:, 0]], lv[lf[:, 2]] - lv[lf[:, 0]]), axis=1); lf = lf[cr > 1e-9]
    ch = charts(T, h['uv']); tree = BVHTree.FromPolygons(Vh.tolist(), T.tolist()); sub = {}; U = np.zeros((len(lf), 3, 2))
    for i, f in enumerate(lf):
        k = ch[tree.find_nearest(Vector(lv[f].mean(0)))[2]]
        if k not in sub: j = np.nonzero(ch == k)[0]; sub[k] = (BVHTree.FromPolygons(Vh.tolist(), T[j].tolist()), j)
        t, j = sub[k]
        for q in range(3): r = t.find_nearest(Vector(lv[f[q]])); U[i, q] = bary_uv(Vh, T, h['uv'], j[r[2]], np.array(r[0]))
    L.append(dict(p=p, V=lv, T=lf, uv=np.clip(U, 0, 1), N=normals(lv, lf, p.smooth), Q=np.zeros((len(lf), 3, 5)), W=MD.weights(p, lv, BD)))
print('low tris', sum(len(h['T']) * (2 if h['p'].mir else 1) for h in L), 'high', sum(len(h['T']) * (2 if h['p'].mir else 1) for h in H), round(time.time() - T0))
part(L, 'l')
# ---------- สี ----------
C = lambda *v: A(*v); n3 = lambda P, f, s: np.stack([ns(P, f, s), ns(P, f, s + 1), ns(P, f, s + 2)], 1) - .5
def veins(P):      # เส้นลาวายาวไหลลื่น แตกกิ่ง 1-2 ครั้ง → (แกนร้อน, ขอบส้ม, รอยไหม้)
    q = P + .16 * n3(P, 2.6, 11) + .022 * n3(P, 11, 21); e1, _ = cells(q * A(1, 1, .72), 2.15, 3); d1 = e1 / 4.0; e2, _ = cells(q * A(1, 1, .8), 4.6, 9); d2 = e2 / 8.5
    leg = ss(1.75, 1.55, P[:, 2]) * ss(1.15, .95, np.abs(P[:, 0])); foot = ss(.60, .45, P[:, 2]); bb = .10 * ss(-.30, -.42, P[:, 1]) - .010 * leg - .02 * foot + .045
    g1 = ss(.47 - bb, .58 - bb, ns(P, 1.9, 8)); w1 = (.0055 + .0065 * ns(P, 6, 13)) * g1; g2 = ss(.085, .03, d1) * g1 * ss(.52 + .08 * leg, .68 + .08 * leg, ns(P, 4.5, 17)); w2 = .0036 * g2
    r = np.minimum(d1 / np.maximum(w1, 1e-5), d2 / np.maximum(w2, 1e-5))
    # สันหลัง: เส้นใหญ่กลางสะบัก กิ่งเฉียง 3 คู่
    bk = ss(-.30, -.42, P[:, 1]) * ss(1.55, 1.75, P[:, 2]) * ss(3.05, 2.90, P[:, 2]); x = P[:, 0] + .045 * (ns(P, 5, 18) - .5) + .016 * (ns(P, 17, 19) - .5); ax = np.abs(x); sp = ax / (.024 - .004 * ns(P, 9, 20))
    for z0, sl, ln in ((2.62, .75, .42), (2.34, .60, .36), (2.00, .55, .30)): sp = np.minimum(sp, np.where(ax < ln, np.abs(P[:, 2] - z0 - sl * ax - .06 * (ns(P, 7, 22) - .5)) / np.maximum(.012 * (1 - ax / ln), 1e-4), 9))
    r = np.where(bk > .5, np.minimum(r, sp), r); return ss(.75, .25, r), ss(1.55, .75, r), ss(3.4, 1.2, r)
def paint(D):
    P, N, Q, ao = D['P'], D['N'], D['A'], D['ao']; n = len(P); k = np.round(Q[:, 0]).astype(int); s, t, rnd, cd = Q[:, 1], Q[:, 2], Q[:, 3], Q[:, 4]
    c = np.zeros((n, 3)); h = np.zeros(n); g = np.zeros(n); r = np.full(n, .6); m = np.zeros(n); is_ = lambda *q: np.isin(k, [CLS.index(x) for x in q])
    # หินสลัก
    z = is_('rock', 'edge', 'face', 'faceedge', 'armor')
    if z.any():
        p = P[z]; kk = k[z]; ed = np.isin(kk, [1, 3]); face = np.isin(kk, [2, 3]); v = fbm(p, 3.5, 1); st = ns(p @ np.array([[.8, -.6, 0], [.36, .48, -.8], [.48, .64, .6]]).T * A(34, 34, 7), 1, 2); gr = ns(p, 110, 4); fe, fid = cells(p, 10, 5)
        base = mix(np.broadcast_to(C(.170, .108, .072), (len(p), 3)), C(.245, .155, .096), ss(.35, .75, v)) * (.78 + .46 * rnd[z] + .22 * (fid - .5) + .28 * (st - .5) + .20 * (gr - .5))[:, None]
        base[face] = base[face] * 1.12; base *= (1 + .22 * ss(.98, 1.1, np.abs(p[:, 0])) * ss(1.75, 1.6, p[:, 2]))[:, None]; base[kk == 7] *= .85      # มือสว่างขึ้นนิดให้อ่านนิ้วออก
        lite = mix(np.broadcast_to(C(.38, .25, .155), (len(p), 3)), C(.52, .36, .22), ns(p, 23, 6)); base = np.where(ed[:, None], mix(base, lite, .35 + .65 * ss(.3, .7, ns(p, 14, 7))), base)
        base = mix(base, C(.42, .28, .17), .5 * ss(.05, .0, fe) * ss(.55, .75, ns(p, 9, 12)))      # รอยบิ่นจางๆ
        hh = .0045 * ss(0, .4, fe) + .004 * st + .0016 * gr + .006 * fbm(p, 12, 9)
        core, orng, burn = veins(p); hand = ss(.95, 1.08, np.abs(p[:, 0])) * ss(1.75, 1.6, p[:, 2]); mk = np.where(face, 0, 1 - .88 * hand); core, orng, burn = core * mk, orng * mk, burn * mk
        base = mix(base, C(.035, .016, .010), .85 * burn); base = mix(base, C(1., .40, .02), orng); base = mix(base, C(1., .86, .36), core); hh = hh - .007 * orng
        gg = np.maximum(.62 * orng, .95 * core)
        # ขอบรอยต่อ: เรืองแคบๆ เฉพาะส่วนลึก
        d = cd[z] + .012 * (ns(p, 18, 14) - .5); sm = ss(.028, .000, d) * (.34 + .66 * ss(.42, .68, ns(p, 13, 16))) * (1 - .35 * hand); base = mix(base, C(.05, .018, .008), .8 * ss(.075, .03, d) * (1 - orng)); base = mix(base, mix(np.broadcast_to(C(.85, .20, .01), (len(p), 3)), C(1., .55, .05), ss(.02, -.01, d)), sm); gg = np.maximum(gg, .62 * sm * (.55 + .45 * ns(p, 8, 15)))
        c[z] = base; h[z] = hh; g[z] = gg; r[z] = np.where(ed, .48, .66) - .08 * gr
    z = is_('core')
    if z.any():
        p = P[z]; q = p + .05 * n3(p, 9, 41); e, _ = cells(q, 8, 23); net = ss(.11, .02, e); deep = ss(.80, .35, ao[z]); v = ns(p, 7, 24)
        gg = np.clip(.03 + .32 * deep * ss(.3, .7, v) + .55 * net * (.4 + .6 * v), 0, 1) * (1 - .85 * ss(2.45, 2.65, p[:, 2])) * (1 - .6 * ss(.95, 1.1, np.abs(p[:, 0])) * ss(1.95, 1.75, p[:, 2])); c[z] = mix(mix(np.broadcast_to(C(.075, .025, .012), (len(p), 3)), C(.80, .20, .01), ss(.05, .45, gg)), C(1., .66, .10), ss(.55, .95, gg)); g[z] = gg * .85; h[z] = .006 * ss(0, .4, e); r[z] = .7
    z = is_('gold', 'golddk')
    if z.any():
        p = P[z]; ss_, tt = s[z], t[z]; dk = k[z] == 6; v = fbm(p, 6, 31); gr = ns(p, 90, 32); band = np.abs(tt) <= 1.001
        base = mix(np.broadcast_to(C(.98, .64, .14), (len(p), 3)), C(1., .80, .30), ss(.3, .75, v)); base[dk] = C(.55, .30, .06)
        at = np.abs(tt); line = ss(.085, .035, np.abs(at - .56)); u = (ss_ / .10) % 1; wave = ss(.13, .05, np.abs(tt - .27 * np.sin(u * math.tau))); curl = ss(.10, .04, np.abs(np.hypot((u - .25) * .10 / .05, (tt + .13) / .42) - .42)) + ss(.10, .04, np.abs(np.hypot((u - .75) * .10 / .05, (tt - .13) / .42) - .42))
        eng = np.where(band, np.maximum(line, np.clip(wave + curl, 0, 1) * ss(.50, .42, at)), 0)
        fe, _ = cells(p, 16, 33); scroll = ss(.07, .02, np.abs(ns(p, 17, 36) - .5)) * ss(.45, .65, ns(p, 7, 37)); eng = np.where(band, eng, .7 * scroll)
        dent = ss(.74, .86, ns(p, 34, 34)); edge = np.where(band, ss(.80, .95, at), 0); scratch = ss(.035, .0, fe) * ss(.6, .75, ns(p, 11, 35))
        base = mix(base, C(.36, .17, .025), .78 * eng); base = mix(base, C(1., .86, .48), np.maximum(.75 * edge, .6 * scratch)); base = base * (1 - .14 * dent + .12 * (gr - .5))[:, None]
        c[z] = base; h[z] = -.0045 * eng - .0025 * dent + .0007 * gr; r[z] = .32 + .24 * eng + .12 * dent + .1 * (v - .5); m[z] = .9
        g[z] = .06 * edge + .07 * (1 - eng)
    back = is_('face', 'faceedge') & (P[:, 1] < .36) & (P[:, 2] > 2.62); c[back] = 0
    z = is_('beard', 'beard_dk', 'mous', 'mous_dk') | back
    if z.any():
        p = P[z]; kk = np.where(back[z], CLS.index('mous'), k[z]); free = (np.abs(t[z]) > 1.5) | back[z]; ss_ = np.where(free, p[:, 2], s[z]); tt = np.where(free, np.arctan2(p[:, 0], p[:, 1] - .42) * .55, t[z]); v = ns(p, 12, 41); w = tt * 17 + 1.3 * ns(p, 9, 42) + ss_ * np.where(free, .6, 2.2); groove = ss(.55, .97, np.cos(w * math.tau)); fine = ns(p @ np.eye(3) * A(130, 130, 18), 1, 43)
        base = np.where((kk % 2 == 1)[:, None], C(.70, .56, .39), C(.90, .77, .58)); base[kk >= 10] *= .97; base = base * (.86 + .28 * v + .16 * (fine - .5))[:, None]; base = mix(base, C(.32, .21, .11), .68 * groove); base = mix(base, C(.40, .27, .16), .45 * ss(2.85, 3.05, p[:, 2]))
        c[z] = base; h[z] = -.0035 * groove + .0012 * fine; r[z] = .68
    z = is_('ruby'); v = ns(P[z], 45, 51); c[z] = mix(np.broadcast_to(C(.55, .0, .02), (z.sum(), 3)), C(.98, .10, .08), ss(.3, .75, v)); r[z] = .06; g[z] = .10 + .20 * ss(.45, .8, v)
    z = is_('eye'); c[z] = C(1., .78, .42); g[z] = .32; r[z] = .3
    z = is_('glow'); c[z] = mix(np.broadcast_to(C(1., .62, .08), (z.sum(), 3)), C(1., .90, .45), ns(P[z], 16, 52)); g[z] = .72; r[z] = .35
    # ชดเชยเงาอบให้ส่วนเรืองแสงไม่หม่น
    fac = .45 + .55 * np.clip(ao, 0, 1) ** 1.1; lit = np.clip(g * 1.6, 0, 1); c = np.clip(c / (1 + (fac - 1) * lit)[:, None], 0, 1)
    return dict(c=c, h=h, g=g, r=np.clip(r, .03, 1), m=m)
M.rect('all', 2040, 2040, paint, pad=2)
M.bake(aorays=32, aofar=.35, aomin=.55, cavk=.16); print('baked', round(time.time() - T0))
for k, a in M.tex.items():      # ลดรายละเอียดสุ่มระดับบิตท้าย ให้ไฟล์เล็กลง
    q = dict(normal=4, color=3, rough=5, glow=3).get(k, 1); M.tex[k] = np.clip((a.astype(int) + q // 2) // q * q, 0, 255).astype(np.uint8)
import anim
M.save(HD + '/earthking.blend', actions=anim.build); print('done', round(time.time() - T0))
