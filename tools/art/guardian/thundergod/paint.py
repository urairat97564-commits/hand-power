# ลงสี: ผิวน้ำเงินม่วง เส้นสายฟ้าเรือง ทองลายสลัก เกราะเข้ม ผ้าปัก หนัง ผลึก ผมเงิน
# ห้ามลายละเอียดเม็ดเล็ก (รูขุมขน เกรน) ในความนูน/ความด้าน เพื่อให้ไฟล์เล็ก
import math, numpy as np
from scipy.spatial import cKDTree
from kit import A, ns, fbm, ss, mix, BVHTree, Vector, nrm
import body as B
CLS = ['skin', 'lip', 'eye', 'lid', 'nail', 'trouser', 'cloth', 'leather', 'armor', 'gold', 'golddk', 'ruby', 'violet', 'glow', 'hair', 'hair_dk']
C = lambda *v: A(*v)
class Veins:      # เส้นสายฟ้าบนแขน คอ อก: จุดบนผิว + หยักแตกกิ่ง
    def __init__(s, V, F):
        T = BVHTree.FromPolygons(V.tolist(), [list(f) for f in F]); rng = np.random.default_rng(5); pts, wd = [], []
        def path(P, w, jit=.028):
            Q = [A(*P[0])]
            for a, b in zip(P[:-1], P[1:]):
                a, b = A(*a), A(*b); n = max(2, int(np.linalg.norm(b - a) / .05))
                for i in range(1, n + 1): Q.append(a + (b - a) * i / n + rng.normal(0, jit, 3) * (i < n))
            S = np.concatenate([Q[i] + (Q[i + 1] - Q[i]) * np.linspace(0, 1, 16)[:, None] for i in range(len(Q) - 1)]); S = np.array([T.find_nearest(Vector(p))[0] for p in S]); pts.append(S); wd.append(w * np.linspace(1, .35, len(S)))
        o = lambda t, x, y: B.lerp(B.ELB, B.WRI, t) + A(x, y, 0)
        path([o(.05, .08, .09), o(.3, .14, .06), o(.55, .12, .02), o(.85, .09, .0)], .0075); path([o(.3, .14, .06), o(.45, .07, .12), o(.7, .04, .10)], .005)
        path([(.55, .08, 1.95), (.72, .03, 1.88), (.80, -.05, 1.72)], .0065); path([(.14, .18, 2.14), (.20, .30, 2.02), (.33, .42, 1.95)], .006); path([(.20, .30, 2.02), (.13, .42, 1.92)], .0045)
        path([(.38, .36, 1.92), (.46, .20, 1.84)], .0045)
        s.P = np.concatenate(pts); s.w = np.concatenate(wd); s.tree = cKDTree(s.P)
    def __call__(s, P): d, i = s.tree.query(P); return d / s.w[i]
def paint_factory(veins, grooves):
    G = np.concatenate([g for g, _ in grooves]); GW = np.concatenate([np.full(len(g), w) for g, w in grooves]); GT = cKDTree(G)
    def paint(D):
        P, N, Q, ao = D['P'], D['N'], D['A'], D['ao']; n = len(P); k = np.round(Q[:, 0]).astype(int); s, t, r4 = Q[:, 1], Q[:, 2], Q[:, 3]
        c = np.zeros((n, 3)); h = np.zeros(n); g = np.zeros(n); r = np.full(n, .55); m = np.zeros(n)
        z = k == CLS.index('skin')
        if z.any():
            p = P[z]; d, i = GT.query(p); w = GW[i]; gr = np.exp(-(d / (w * 1.6)) ** 2); top = ss(.020, .075, d); v = fbm(p, 3.0, 1)
            base = mix(np.broadcast_to(C(.165, .140, .50), (len(p), 3)), C(.185, .165, .56), ss(.3, .7, v)); base = mix(base, C(.31, .28, .78), np.clip(.70 * top * ss(.30, .65, ns(p, 5.5, 2)) + .30 * top, 0, 1))
            base = mix(base, C(.085, .030, .22), np.clip(1.05 * gr, 0, .95))
            base = mix(base, C(.24, .20, .56), .5 * ss(.82, 1.0, np.abs(p[:, 0])) * ss(1.1, .9, p[:, 2]))      # มือ
            base = mix(base, C(.11, .06, .24), ss(.04, .0, np.hypot(np.abs(p[:, 0]) - .068, p[:, 2] - 2.312)) * ss(.2, .3, p[:, 1]))      # รอบดวงตา
            u = veins(p * np.array([1, 1, 1]) * np.stack([np.sign(p[:, 0]) + (p[:, 0] == 0), np.ones(len(p)), np.ones(len(p))], 1)); core = ss(1.0, .25, u); halo = ss(2.8, .8, u)
            base = mix(base, C(.42, .26, .86), .55 * halo); base = mix(base, C(.84, .72, 1.0), core)
            c[z] = base; h[z] = .0022 * ss(1.6, .3, u) - .0075 * np.exp(-(d / (w * 1.15)) ** 2); g[z] = np.maximum(.75 * core, .14 * halo); r[z] = .60
        z = k == CLS.index('lip'); c[z] = C(.17, .075, .31); r[z] = .36
        z = k == CLS.index('lid'); c[z] = C(.075, .040, .19); r[z] = .5
        z = k == CLS.index('eye'); v = ss(.0, .03, np.abs(np.abs(P[z][:, 0]) - .066)); c[z] = mix(np.broadcast_to(C(.97, .95, 1.), (z.sum(), 3)), C(.62, .45, 1.), v); g[z] = 1.; r[z] = .2
        z = k == CLS.index('nail'); c[z] = C(.36, .32, .63); r[z] = .28
        z = k == CLS.index('trouser')
        if z.any():
            p = P[z]; fold = np.sin(p[:, 2] * 46 + 5 * fbm(p, 4, 7) + 7 * p[:, 0]); v = fbm(p, 5, 8)
            c[z] = mix(np.broadcast_to(C(.065, .068, .150), (len(p), 3)), C(.11, .11, .24), ss(.2, .8, v))* (1 + .16 * fold * ss(1.05, .7, p[:, 2]))[:, None]; h[z] = .004 * fold * ss(1.05, .7, p[:, 2]); r[z] = .78
        z = k == CLS.index('cloth')
        if z.any():
            p = P[z]; vv, uu = s[z], t[z]; au = np.abs(uu); fold = np.sin(uu * 9 + 3 * vv + 1.5 * ns(p, 4, 9)); base = mix(np.broadcast_to(C(.060, .062, .165), (len(p), 3)), C(.10, .085, .23), ss(-.6, .8, fold))
            band = ((au > .62) & (au < .86)) | ((vv > .74) & (vv < .86)); cell = np.abs(((vv * 13) % 1) - .5) + np.abs(((au - .74) / .24)); motif = band & (np.abs(cell - .42) < .13); line = (np.abs(au - .60) < .025) | (np.abs(au - .89) < .025) | (np.abs(vv - .73) < .008) | (np.abs(vv - .87) < .008)
            gold = (motif | line) & (au < .95); base[gold] = C(.80, .56, .17); c[z] = base; h[z] = .0035 * fold + .0018 * gold; r[z] = np.where(gold, .4, .82); m[z] = np.where(gold, .8, 0)
        z = k == CLS.index('leather')
        if z.any():
            p = P[z]; v = fbm(p, 9, 11); c[z] = mix(np.broadcast_to(C(.17, .085, .055), (len(p), 3)), C(.33, .18, .10), ss(.25, .75, v)); r[z] = .62; h[z] = .0012 * ss(.3, .7, ns(p, 30, 12))
        z = k == CLS.index('armor')
        if z.any():
            p = P[z]; q = p * A(1, 1, 1); q[:, 0] = np.abs(q[:, 0]); v = fbm(q, 3, 13); a1 = ns(q, 8.5, 14); eng = ss(.050, .022, np.abs(a1 - .5)); inlay = eng * ss(.50, .62, ns(q, 4, 15))
            base = mix(np.broadcast_to(C(.095, .068, .115), (len(p), 3)), C(.175, .115, .185), ss(.3, .75, v)); base = mix(base, C(.045, .028, .06), eng); base = mix(base, C(.62, .42, .13), inlay)
            c[z] = base; h[z] = -.0030 * eng; r[z] = .40; m[z] = .35 + .55 * inlay
        z = np.isin(k, [CLS.index('gold'), CLS.index('golddk')])
        if z.any():
            p = P[z]; q = p.copy(); ss_, tt = s[z], t[z]; dk = k[z] == CLS.index('golddk'); band = np.abs(tt) <= 1.001; v = fbm(q, 4, 31); at = np.abs(tt)
            base = mix(np.broadcast_to(C(.97, .65, .18), (len(p), 3)), C(1., .80, .32), ss(.3, .75, v)); base[dk] = mix(np.broadcast_to(C(.66, .42, .11), (dk.sum(), 3)), C(.80, .53, .15), ss(.3, .75, v[dk]))
            line = ss(.11, .05, np.abs(at - .52)); u = (ss_ / .11) % 1; curl = ss(.14, .06, np.abs(np.hypot((u - .5) * 2.2, tt / .42) - .72))
            scroll = ss(.055, .022, np.abs(ns(q, 10, 36) - .5)) * ss(.42, .60, ns(q, 5, 37)); eng = np.where(band, np.maximum(line, curl * ss(.46, .36, at)), .85 * scroll)
            edge = np.where(band, ss(.72, .95, at), 0); base = mix(base, C(.36, .17, .03), .75 * eng); base = mix(base, C(1., .88, .52), .72 * edge); base = mix(base, C(.66, .38, .08), .4 * ss(.62, .80, ns(q, 6, 38)) * (1 - edge))
            c[z] = base; h[z] = -.0032 * eng; r[z] = .36 + .18 * eng; m[z] = .86
        z = k == CLS.index('ruby'); v = ns(P[z], 24, 51); c[z] = mix(np.broadcast_to(C(.46, .0, .03), (z.sum(), 3)), C(.99, .13, .10), ss(.3, .75, v)); r[z] = .08; g[z] = .08 + .22 * ss(.5, .8, v)
        z = k == CLS.index('violet')
        if z.any():
            p = P[z]; v = ns(p, 16, 52); core = ss(.80, .25, r4[z] + .35 * (v - .5)); c[z] = mix(mix(np.broadcast_to(C(.24, .05, .60), (len(p), 3)), C(.55, .24, .98), ss(.1, .6, core)), C(.93, .82, 1.), ss(.6, 1., core)); g[z] = .28 + .70 * core; r[z] = .10; h[z] = .002 * ss(.4, .6, v)
        z = k == CLS.index('glow'); c[z] = C(.52, .17, .97); g[z] = .80; r[z] = .35
        z = k == CLS.index('hair')
        if z.any():
            p = P[z]; ll, tt = s[z], t[z]; groove = ss(.25, .95, .5 - .5 * np.cos(tt * math.pi)); v = ns(p, 7, 41)
            base = mix(np.broadcast_to(C(.84, .83, .88), (len(p), 3)), C(.97, .96, .98), ss(.3, .7, v)); base = mix(base, C(.47, .50, .70), .78 * groove); base = mix(base, C(.55, .55, .74), .45 * ss(.10, .0, ll))
            c[z] = base; h[z] = -.0028 * groove; r[z] = .62
        z = k == CLS.index('hair_dk')
        if z.any():
            p = P[z]; w = np.sin(p[:, 0] * 120 + 3 * ns(p, 6, 43) + p[:, 2] * 14); groove = ss(.1, .9, w); c[z] = mix(np.broadcast_to(C(.74, .73, .82), (len(p), 3)), C(.44, .47, .66), groove); h[z] = -.0025 * groove; r[z] = .66
        fac = .5 + .5 * np.clip(ao, 0, 1) ** 1.1; lit = np.clip(g * 1.6, 0, 1); c = np.clip(c / (1 + (fac - 1) * lit)[:, None], 0, 1)
        return dict(c=c, h=h, g=g, r=np.clip(r, .03, 1), m=m)
    return paint
