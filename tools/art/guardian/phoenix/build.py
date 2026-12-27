# ประกอบฟีนิกซ์ → phoenix.blend : ผิวปั้น + ใบขน + ภาพผิวอบ + กระดูก · python build.py
import sys, os, math, time; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import *
import body as B, feathers as FE, rig as R, paint as PT, anim as AN
from mathutils import Vector
t0 = time.time(); M = Model('phoenix', R.BONES); RX = np.diag([1., 1, 1])
def half(clay, n, keep=None): V, Q = clay.mesh(2); return reduce(V, Q, n, keep=keep)
def lowmap(lv, lf, hv, ix, uf, uv):      # ตัวเบา: หา uv จากตัวละเอียด (เกาะชิ้นผิวเดียวกันทั้งหน้า)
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
def relax(V, F, wfn, it):      # เกลี่ยน้ำหนักไปตามผิว (ท้องระหว่างขาไม่ฉีกตอนเก็บขา)
    W = wfn(V); n = list(W); X = np.stack([W[k] for k in n], 1); E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); deg = np.maximum(np.bincount(E.ravel(), minlength=len(V)), 1)[:, None]
    leg = np.array([k.split('.')[0] in ('thigh', 'shin', 'tarsus') for k in n]); fade = ss(.0, .07, np.abs(V[:, 0]))[:, None]
    for _ in range(it):
        S_ = np.zeros_like(X); np.add.at(S_, E[:, 0], X[E[:, 1]]); np.add.at(S_, E[:, 1], X[E[:, 0]]); X = .5 * X + .5 * S_ / deg
        X[:, leg] = np.minimum(X[:, leg], X[:, leg] * .5 + fade * .5); X /= X.sum(1, keepdims=True)
    low = np.array([k.split('.')[0] in ('shin', 'tarsus') for k in n]); X[:, low] *= ss(.07, .13, np.abs(V[:, 0]))[:, None]; X /= X.sum(1, keepdims=True)      # หน้าแข้งไม่ดึงผิวง่ามขา
    return {k: X[:, i] for i, k in enumerate(n)}
# ---------- ผิวปั้น (ครึ่งขวา) ----------
def sculpted(name, clay, nh, nl, width, paint, wfn, keep=None, keepl=None, smooth_=0):
    reset(); V, Q = clay.mesh(2); hv, hf = reduce(V, Q, nh, keep=keep); lv, lf = reduce(V, Q, nl, keep=keepl)
    if smooth_: hw, lw = relax(hv, hf, wfn, smooth_), relax(lv, lf, wfn, smooth_ // 2)
    else: hw, lw = wfn(hv), wfn(lv)
    ix, uf, uv, asp = unwrap(hv, hf, res=1024)
    M.rect(name, width, int(width / asp), paint); M.add(Part(hv[ix], uf, uv, name, {k: v[ix] for k, v in hw.items()}, N=weldn(hv, hf)[ix], tag='sculpt'), 'h')
    lp, lff, luv = lowmap(lv, lf, hv, ix, uf, uv); M.add(Part(lp, lff, luv, name, {k: v[lf].reshape(-1) for k, v in lw.items()}, N=weldn(lv, lf)[lf].reshape(-1, 3), tag='sculpt'), 'l'); return hv, hf
bv, bf = sculpted('body', B.clay(), 6200, 1500, 760, PT.skin, R.W_body, smooth_=36)
reset(); V, Q = B.head_clay().mesh(2); hv, hf = reduce(V, Q, 1900, keep=lambda P: np.where(np.linalg.norm(P - B.EYE, axis=1) < .06, .3, 1.)); lv, lf = reduce(V, Q, 420); hv, lv = B.hs(hv), B.hs(lv); ix, uf, uv, asp = unwrap(hv, hf, res=1024)
M.rect('head', 640, int(640 / asp), PT.head); M.add(Part(hv[ix], uf, uv, 'head', R.W_one('head', len(ix)), N=weldn(hv, hf)[ix], tag='sculpt'), 'h'); lp, lff, luv = lowmap(lv, lf, hv, ix, uf, uv); M.add(Part(lp, lff, luv, 'head', R.W_one('head', len(lp)), N=weldn(lv, lf)[lf].reshape(-1, 3), tag='sculpt'), 'l')
fv, ff = sculpted('feet', B.foot_clay(), 1800, 440, 460, PT.feet, R.W_leg)
print('sculpt', int(time.time() - t0))
# ---------- จะงอย ลิ้น ตา เล็บ เพชร ----------
def facet(V, F, uvf):      # แยกหน้า (เหลี่ยมคม) · uvf: จุด → uv
    P = V[F].reshape(-1, 3); G = np.arange(len(P)).reshape(-1, 3); n = nrm(np.cross(P[G[:, 1]] - P[G[:, 0]], P[G[:, 2]] - P[G[:, 0]])); return P, G, uvf[F].reshape(-1, 2), np.repeat(n, 3, 0)
def loftuv(nst, m, v0, v1):      # uv ของจะงอย: u ตามสถานี, v รอบวง
    u = np.arange(nst) / (nst - 1); t = np.abs(np.arange(m) / m * 2 - 1); return np.stack([np.repeat(u, m), v0 + (v1 - v0) * np.tile(t, nst)], 1)
M.rect('beak', 384, 200, PT.horn); M.rect('mouth', 128, 64, PT.mouth); M.rect('tongue', 128, 48, PT.tongue)
BV = []
for (V, F), v0, v1, inner in ((B.beak(), 0., .6, (3, 4)), (B.jaw(), .62, 1., (7, 0))):      # หน้าด้านในปากใช้ภาพน้ำเงินเข้ม
    bn = 'head' if v0 == 0 else 'jaw'; BV.append(V); nst = len(V) // 8; fid = np.arange(len(F)); inn = (fid < (nst - 1) * 16) & np.isin((fid // 2) % 8, inner)
    for sel, rk, a, b in ((~inn, 'beak', v0, v1), (inn, 'mouth', 0., 1.)):
        P, G, uv, N = facet(V, F[sel], loftuv(nst, 8, a, b)); M.add(Part(P, G, uv, rk, R.W_one(bn, len(P)), N=N, mir=False), 'hl')
def film(rows, wj, depth):      # เยื่อในปากสองหน้า · rows = [บน, กลาง, ล่าง] · wj = สัดส่วนน้ำหนักขากรรไกรของแต่ละจุด
    V = np.concatenate(rows); m = len(rows[0]); F = np.array([t for i in range(len(rows) - 1) for j in range(m - 1) for a in [i * m + j] for t in ((a, a + m, a + m + 1), (a, a + m + 1, a + 1))])
    F = F[np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) > 1e-9]; uv = np.stack([np.full(len(V), depth), np.tile(np.linspace(0, 1, m), len(rows))], 1); w = np.concatenate(wj)
    for s, FF in ((1, F), (-1, F[:, ::-1])):
        n = np.cross(V[FF[:, 1]] - V[FF[:, 0]], V[FF[:, 2]] - V[FF[:, 0]]); N = np.zeros_like(V); [np.add.at(N, FF[:, q], n) for q in range(3)]
        M.add(Part(V + nrm(N + 1e-12) * .0004, FF, uv, 'mouth', {'head': 1 - w, 'jaw': w}, N=nrm(N + 1e-12), mir=False), 'hl')
bk, jw = BV[0].reshape(-1, 8, 3), BV[1].reshape(-1, 8, 3)
for bi, ji in ((3, 1), (5, 7)):      # เยื่อมุมปาก
    up = np.array([jw[0, ji], bk[0, bi], bk[0, bi] * .45 + bk[1, bi] * .55]); dn = np.array([jw[0, ji], jw[1, ji], jw[1, ji] * .45 + jw[2, ji] * .55])
    film([up, (up + dn) / 2 * A(.90, 1, 1), dn], [A(.5, 0, 0), A(.6, .5, .5), A(.8, 1, 1)], .30)
up = np.array([bk[0, 3], bk[0, 4], bk[0, 5]]); dn = np.array([jw[1, 1], jw[1, 0], jw[1, 7]]); mid = (up + dn) / 2 + A(0, -.022, 0)      # ผนังคอด้านใน
film([up, mid, dn], [np.zeros(3), np.full(3, .5), np.ones(3)], .04)
for lod, n in (('h', 8), ('l', 4)):
    V, F = B.tongue(n); uv = np.stack([np.repeat(np.linspace(0, 1, n), 6), np.tile(np.linspace(0, 1, 6), n)], 1); P, G, uvp, N = facet(V, F, uv); M.add(Part(P, G, uvp, 'tongue', R.W_one('jaw', len(P)), N=N, mir=False, own=lod == 'h'), lod)
def planar(V): a, b = V[:, 1], V[:, 2]; return np.stack([(a - a.min()) / np.ptp(a), (b - b.min()) / np.ptp(b)], 1)
M.rect('eyerim', 64, 48, PT.solid((.012, .04, .20), .05, .15)); M.rect('iris', 128, 96, PT.iris); M.rect('pupil', 32, 32, PT.solid((.01, .03, .12), 0, .12))
for (V, F), rk in zip(B.eyes(), ('eyerim', 'iris', 'pupil')): M.add(Part(V, F, planar(V), rk, R.W_one('head', len(V)), N=np.tile(A(1, 0, 0), (len(V), 1)) * .5 + weldn(V, F, False) * .5), 'hl')
nv, nf = B.nostril(); n2 = len(nv) // 2; M.add(Part(nv[:n2], nf[:len(nf) // 2], np.full((n2, 2), .5), 'pupil', R.W_one('head', n2), own=False), 'h')
M.rect('claw', 256, 64, lambda D: PT.horn(dict(D, dark=True)))
V, F = B.claws(); V, F = V[:len(V) // 2], F[:len(F) // 2]; per = len(V) // 4
for i in range(4):
    v = V[i * per:(i + 1) * per]; f = F[(F[:, 0] >= i * per) & (F[:, 0] < (i + 1) * per)] - i * per; uv = np.stack([np.repeat(np.linspace(0, 1, 9), 7), np.tile(np.linspace(0, 1, 7), 9)], 1); assert len(uv) == per, per
    M.add(Part(v, f, uv, 'claw', R.W_one('foot.R' if i == 3 else 'toe.R', per), own=i == 0), 'hl')
M.rect('gem', 96, 128, PT.gem)
V, F = B.gem(); uvg = np.zeros((len(F) * 3, 2)); 
for i, f in enumerate(F): uvg[i * 3:i * 3 + 3] = np.clip([(i / 8 + .02 + .1 * k / 3, .05 + .9 * (B.GEM[2] + .09 - V[f[k]][2]) / .2) for k in range(3)], 0, 1)
P = V[F].reshape(-1, 3); G = np.arange(len(P)).reshape(-1, 3); n = nrm(np.cross(P[G[:, 1]] - P[G[:, 0]], P[G[:, 2]] - P[G[:, 0]])); n = n * np.sign((n * (P[G].mean(1) - B.GEM)).sum(1))[:, None]; G = np.where(((np.cross(P[G[:, 1]] - P[G[:, 0]], P[G[:, 2]] - P[G[:, 0]]) * n).sum(1) < 0)[:, None], G[:, ::-1], G)
M.add(Part(P, G, uvg, 'gem', R.W_one('chest', len(P)), N=np.repeat(n, 3, 0), mir=False), 'hl')
# ---------- ใบขน ----------
SIZE = dict(rem0=(1024, 136), rem1=(1024, 136), rem2=(1024, 136), covB=(512, 104), covP=(512, 104), covW=(512, 112), bodyW=(256, 112), bodyF=(256, 112), bodyP=(256, 112), bodyS=(256, 112), bodyB=(256, 112),
            crest=(768, 112), tailA=(768, 120), tailB=(768, 120), ribbon0=(1536, 176), ribbon1=(1536, 176))
THIN = dict(rem0='thin_feather', rem1='thin_feather', rem2='thin_feather', tailA='thin_tail', tailB='thin_tail', ribbon0='thin_tail', ribbon1='thin_tail')
def bladegeo(r, us):
    u, L_, Rg, Rr, K = FE.section(r, us); k = len(u); strips = ((L_, Rg, 0., .5), (Rg, Rr, .5, 1.), (Rr, K, 1., .5), (K, L_, .5, 0.)); out = []
    for a, b, va, vb in strips:
        V = np.stack([a, b], 1).reshape(-1, 3); uv = np.stack([np.repeat(u, 2), np.tile([va, vb], k)], 1); F = np.array([t for i in range(k - 1) for q in [i * 2] for t in ((q, q + 1, q + 3), (q, q + 3, q + 2))]); out.append((V, F, uv, np.repeat(u, 2)))
    return out
def orientN(V, F, ref):      # หันหน้าออก แล้วเฉลี่ยแนวผิวในแถบเดียวกัน
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if (fn * (V[F].mean(1) - ref)).sum() < 0: F = F[:, ::-1]; fn = -fn
    N = np.zeros_like(V)
    for j in range(3): np.add.at(N, F[:, j], fn)
    return F, nrm(N + 1e-12)
def centre(r): return np.abs(r['C'][:, 0]).max() < 1e-4 and abs(r['n'][0]) < 1e-6
def add_blade(r, us, lod, own, low=False):
    S = bladegeo(r, us); C = r['C']
    if low: (V0, F0, uv0, u0), (V1, F1, uv1, u1) = S[0], S[1]; u, L_, Rg, Rr, K = FE.section(r, us); V = np.stack([Rr, L_], 1).reshape(-1, 3); uvb = np.stack([np.repeat(u, 2), np.tile([1., 0.], len(u))], 1); S = [S[0], S[1], (V, F0, uvb, np.repeat(u, 2))]
    ax = np.stack([np.interp(np.linspace(0, 1, len(us if us is not None else C)), np.linspace(0, 1, len(C)), C[:, i]) for i in range(3)], 1)
    for j, (V, F, uv, u) in enumerate(S):
        if r['part'] == 'tail': V = np.c_[V[:, :2], np.maximum(V[:, 2], .004)]      # ไม่ให้หางจมพื้น
        ref = ax[np.minimum(F[:, 0] // 2, len(ax) - 1)]; F, N = orientN(V, F, ref)
        keep = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) > 1e-9; F = F[keep]
        M.add(Part(V, F, uv, r['tex'], R.weights(r['g'], C, V, u), mat=THIN.get(r['tex'], 'body'), own=own and j < 2, mir=not centre(r), N=N, tag='feather'), lod)
def ribbon(r, idx, lod, own, cols):
    C, N, S, w = [r[k][idx] for k in ('C', 'N', 'S', 'w')]; w = np.maximum(w, .004); k = len(C); u = idx / 33
    a = C + S * (w / 2)[:, None]; b = C + S * (w * .17)[:, None] + N * (w * .09)[:, None]; m = C + N * (w * .24)[:, None]; d = C - S * (w * .17)[:, None] + N * (w * .09)[:, None]; e = C - S * (w / 2)[:, None]; kl = C - N * (w * .05)[:, None]
    strips = ((a, b, 0, .33), (b, m, .33, .5), (m, d, .5, .67), (d, e, .67, 1), (e, kl, 1, .5), (kl, a, .5, 0)) if cols == 6 else ((a, m, 0, .5), (m, e, .5, 1), (e, a, 1, 0))
    for j, (p, q, va, vb) in enumerate(strips):
        V = np.stack([p, q], 1).reshape(-1, 3); V[:, 2] = np.maximum(V[:, 2], .004); uv = np.stack([np.repeat(u, 2), np.tile([va, vb], k)], 1); F = np.array([t for i in range(k - 1) for s in [i * 2] for t in ((s, s + 1, s + 3), (s, s + 3, s + 2))]); F, Nn = orientN(V, F, C[np.minimum(F[:, 0] // 2, k - 1)])
        M.add(Part(V, F, uv, r['tex'], R.weights(r['g'], C, V, np.repeat(u, 2)), mat='thin_tail', own=own and j < cols - 2, N=Nn, tag='feather'), lod)
bag = FE.build(*[B.mirror(*q) for q in ((bv, bf), (hv, hf), (fv, ff))])
def area(r): C = r['C']; return np.linalg.norm(np.diff(C, axis=0), axis=1).sum(), r['W'] if r['kind'] == 'blade' else float(r['w'].max())
TPL = {}
for i, r in enumerate(bag.L):
    if r['kind'] != 'arm':
        L_, W = area(r)
        if r['tex'] not in TPL or L_ * W > TPL[r['tex']][0]: TPL[r['tex']] = (L_ * W, i, L_ / W)
for k, (_, i, asp) in TPL.items(): M.rect(k, *SIZE[k], PT.feather(k, asp))
M.rect('arm', 512, 96, PT.arm)
cnt = dict(bodyf=0, headf=0, thighf=0, cov=0)
for i, r in enumerate(bag.L):
    if r['kind'] == 'arm':
        us = np.linspace(0, .97, 14); C = FE.arm(us); rad = np.interp(us, [0, .3, .6, 1], [.038, .030, .022, .005])
        for lod, st, seg in (('h', 1, 7), ('l', 3, 4)):
            V, F, uv = tube(C[::st] if st == 1 else C[[0, 3, 6, 9, 13]], rad if st == 1 else rad[[0, 3, 6, 9, 13]], seg); M.add(Part(V, F, uv, 'arm', R.weights(r['g'], None if False else C, V, uv[:, 0]), tag='feather', own=lod == 'h'), lod)
        continue
    own = TPL[r['tex']][1] == i
    if r['kind'] == 'ribbon':
        ribbon(r, np.arange(34), 'h', own, 6); ribbon(r, np.array([0, 4, 8, 12, 16, 20, 23, 26, 29, 31, 33]), 'l', False, 3); continue
    add_blade(r, None, 'h', own)
    if r['g'][-1] == 'hi': continue
    # ตัวเบา: ตัดสถานี · ขนเล็กบนตัวเว้นหนึ่งใบแล้วขยาย
    p = r['part']; L_, W = area(r); q = dict(r)
    if p in ('bodyf', 'headf', 'thighf') and r['tex'] != 'covW' or (p == 'wing' and r['g'][0] == 'cov'):
        k = 'cov' if p == 'wing' else p; cnt[k] += 1
        if cnt[k] % (3 if p in ('bodyf', 'headf') else 2): continue
        q['W'] = r['W'] * (1.8 if p in ('bodyf', 'headf') else 1.45)
    if p == 'feet': continue
    us = None
    if p == 'crest': us = np.array([0, .25, .5, .72, .9, 1.])
    elif p == 'wing' and r['g'][0] == 'rem': us = np.array([0, .36, .72, 1.])
    elif p == 'tail' and L_ > .5: us = np.array([0, .25, .55, .82, 1.])
    elif p == 'tail' or p == 'wing' and L_ > .28: us = np.array([0, .45, 1.])
    else: us = np.array([0, .45, 1.]); q['prof'] = ((0, .45, 1), (.05, 1., 0))
    q['C'] = np.stack([np.interp(us, np.r_[0, np.cumsum(np.linalg.norm(np.diff(r['C'], axis=0), axis=1))] / L_, r['C'][:, j]) for j in range(3)], 1)
    add_blade(q, None, 'l', False, low=True)
print('parts', int(time.time() - t0))
def alpha(ob):
    for k, a in (('thin_feather', .82), ('thin_tail', .74)):
        m = bpy.data.materials.get(k); m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a; m.surface_render_method = 'DITHERED'
M.bake(aorays=16, aomin=1.0); print('bake', int(time.time() - t0))
bpy.context.preferences.filepaths.save_version = 0
M.save(os.path.join(HD, 'phoenix.blend'), actions=lambda ob: (alpha(ob), AN.build(ob))); print('done', int(time.time() - t0))
