# กระดูกและน้ำหนัก: ผิวร่างใช้แคปซูลแล้วเกลี่ยบนตาข่าย · นิ้วตามความยาวนิ้ว · ผ้า ผม เคราเป็นโซ่
import math, numpy as np
from scipy.spatial import cKDTree
from scipy import sparse
from body import *
from hammer import GRIP_R, GRIP_L
MX = A(-1, 1, 1); FING = ('index', 'mid', 'ring', 'thumb')
def finger_joints(side):      # ขวา = กำแล้ว · ซ้าย = กึ่งแบ (ค่าจริงของข้างซ้าย)
    J = fist_joints() if side == 'R' else {k: [p * MX for p in v] for k, v in open_joints().items()}
    J['ring'] = [(a + b) / 2 for a, b in zip(J['ring'], J['pinky'])]; return J
def closed_L(): J = {k: [p * MX for p in v] for k, v in closed_left().items()}; J['ring'] = [(a + b) / 2 for a, b in zip(J['ring'], J['pinky'])]; return J
def arc(d0, d1):      # หมุนสั้นสุดจากทิศ d0 ไป d1
    d0, d1 = nrm(d0), nrm(d1); ax = np.cross(d0, d1); s = np.linalg.norm(ax)
    return np.eye(3) if s < 1e-7 else rot(ax, math.atan2(s, d0 @ d1))
def grip_left():      # {กระดูก: หมุนเทียบแม่} ให้มือซ้ายกำ
    O, C = finger_joints('L'), closed_L(); L = {}
    for f in FING:
        G = np.eye(3)
        for i in range(3): Gi = arc(O[f][i + 1] - O[f][i], C[f][i + 1] - C[f][i]); L[f'{f}{i + 1}.L'] = G.T @ Gi; G = Gi
    return L
def bones():
    B = [('root', None, A(0, 0, 0), A(0, .3, 0))]
    def add(n, p, h, t): B.append((n, p, A(*h), A(*t)))
    add('hips', 'root', (0, -.06, 1.26), (0, -.05, 1.45)); add('spine1', 'hips', (0, -.05, 1.45), (0, -.07, 1.65)); add('spine2', 'spine1', (0, -.07, 1.65), (0, -.11, 1.87)); add('chest', 'spine2', (0, -.11, 1.87), (0, -.11, 2.12))
    add('neck', 'chest', (0, -.08, 2.12), (0, .08, 2.25)); add('head', 'neck', (0, .08, 2.25), (0, .11, 2.60)); add('jaw', 'head', (0, .18, 2.23), (0, .38, 2.16))
    P = [(0, .42, 2.13), (0, .52, 1.93), (0, .55, 1.73), (0, .55, 1.56), (0, .53, 1.40)]
    for i in range(4): add(f'beard{i + 1}', 'jaw' if i == 0 else f'beard{i}', P[i], P[i + 1])
    P = [(0, -.24, 2.34), (0, -.58, 2.15), (0, -.72, 1.86), (0, -.70, 1.50)]
    for i in range(3): add(f'hair{i + 1}', 'head' if i == 0 else f'hair{i}', P[i], P[i + 1])
    add('halo', 'chest', (0, -.68, 1.80), HALO_C)
    z = [1.31, 1.02, .72, .40]
    for i in range(3): add(f'front{i + 1}', 'hips' if i == 0 else f'front{i}', (0, .38 + .02 * (i > 0), z[i]), (0, .40, z[i + 1])); add(f'back{i + 1}', 'hips' if i == 0 else f'back{i}', (0, -.50 - .05 * (i > 0), z[i]), (0, -.56, z[i + 1]))
    for sd, m in (('R', 1), ('L', -1)):
        M = A(m, 1, 1); n = lambda s: f'{s}.{sd}'; a = lambda p: A(*p) * M
        add(n('beardS1'), 'jaw', a((.14, .38, 2.14)), a((.19, .48, 1.96))); add(n('beardS2'), n('beardS1'), a((.19, .48, 1.96)), a((.22, .48, 1.75)))
        add(n('hairS1'), 'head', a((.24, .12, 2.42)), a((.28, .14, 2.18))); add(n('hairS2'), n('hairS1'), a((.28, .14, 2.18)), a((.36, .34, 1.92)))
        tw = ELB + (WRI - ELB) * .55
        add(n('clavicle'), 'chest', a((.12, -.15, 2.08)), a(SHO)); add(n('shoulder'), n('clavicle'), a(SHO), a(ELB)); add(n('elbow'), n('shoulder'), a(ELB), a(tw)); add(n('twist'), n('elbow'), a(tw), a(WRI)); add(n('wrist'), n('twist'), a(WRI), a(lerp(WRI, GRIP, .7)))
        J = finger_joints(sd)
        for f in FING:
            par = n('wrist')
            for i in range(3): add(n(f'{f}{i + 1}'), par, J[f][i], J[f][i + 1]); par = n(f'{f}{i + 1}')
        add(n('pauldron'), n('clavicle'), a((.56, -.20, 2.24)), a((1.20, -.20, 2.24)))
        add(n('side1'), 'hips', a((.40, -.02, 1.31)), a((.52, -.05, .98))); add(n('side2'), n('side1'), a((.52, -.05, .98)), a((.56, -.08, .64)))
        add(n('thigh'), 'hips', a(HIP), a(KNE)); add(n('shin'), n('thigh'), a(KNE), a(ANK)); add(n('foot'), n('shin'), a(ANK), a((.59, .13, .08))); add(n('toe'), n('foot'), a((.59, .13, .08)), a((.62, .34, .05)))
    add('weapon', 'wrist.R', GRIP, GRIP + FIST_AXIS * .45)
    return B
def segdist(P, a, b):
    ab = b - a; u = np.clip((P - a) @ ab / (ab @ ab), 0, 1); return np.linalg.norm(P - a - u[:, None] * ab, axis=1)
def top4(W):      # เหลือ 4 กระดูกแบบต่อเนื่อง: ลบค่าอันดับ 5 ออกจากทุกตัว (ตัดดื้อ ๆ ทำให้ผิวฉีก)
    if W.shape[1] > 4: W = np.maximum(W - np.partition(W, -5, axis=1)[:, -5:-4], 0)
    return W / np.maximum(W.sum(1, keepdims=True), 1e-9)
def body_weights(V, F):      # ครึ่งขวา
    cap = [('hips', (0, -.06, 1.20), (0, -.05, 1.36), .34), ('spine1', (0, -.05, 1.46), (0, -.06, 1.60), .34), ('spine2', (0, -.08, 1.68), (0, -.10, 1.80), .37), ('chest', (0, -.12, 1.92), (.28, -.14, 1.94), .40),
           ('neck', (0, -.05, 2.18), (0, .08, 2.26), .17), ('clavicle.R', (.22, -.18, 2.10), (.48, -.22, 2.08), .21), ('shoulder.R', SHO, ELB, .20), ('elbow.R', ELB, ELB + (WRI - ELB) * .55, .15), ('twist.R', ELB + (WRI - ELB) * .55, lerp(WRI, GRIP, .3), .12),
           ('thigh.R', lerp(HIP, KNE, .10), KNE, .23), ('shin.R', KNE, ANK + (0, 0, -.08), .14)]
    names = [c[0] for c in cap]; x, z = V[:, 0], V[:, 2]; arm = ((x > .62) & (z < 1.75) | (x > .80)) & (z > .72)
    S = np.stack([segdist(V, A(*a), A(*b)) - r for _, a, b, r in cap], 1)
    for i, n in enumerate(names):
        if n.startswith(('shoulder', 'elbow', 'twist')): S[:, i] += np.where((x < .44) | (z < .72), 9, 0)
        elif n.startswith(('thigh', 'shin')): S[:, i] += np.where((z > 1.36) | arm, 9, 0)
        else: S[:, i] += np.where(arm, 9, 0)
    W = np.eye(len(names))[np.argmin(S, 1)]
    E = np.array(sorted({tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in F for i in range(len(f))})); n = len(V); M = sparse.coo_matrix((np.ones(len(E) * 2), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); M = sparse.diags(1 / np.maximum(np.asarray(M.sum(1)).ravel(), 1)) @ M
    for _ in range(14): W = .35 * W + .65 * (M @ W)
    mk = .7 * smooth01(.70, .40, np.linalg.norm((V - SHO) * A(1, .8, 1), axis=1))[:, None]
    for _ in range(160): W = W + mk * (M @ W - W)
    side = np.array([k.endswith('.R') for k in names]); W[:, side] *= smooth01(.0, .09, x)[:, None]
    for bn in ('shoulder.R', 'thigh.R', 'shin.R'):
        j_ = names.index(bn); o = W[:, j_].copy(); u = o.copy(); ln = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); lim = np.maximum(.018, 2.3 * ln)
        for _ in range(600):      # จำกัดความชันน้ำหนักไหล่ต่อเมตร รักแร้จะได้ไม่ฉีกตอนยกแขนสุด
            d = u[E[:, 1]] - u[E[:, 0]]; ex = np.sign(d) * np.maximum(np.abs(d) - lim, 0)
            if np.abs(ex).max() < 1e-3: break
            acc = np.zeros(n); cnt = np.zeros(n); np.add.at(acc, E[:, 0], ex * .5); np.add.at(acc, E[:, 1], -ex * .5); np.add.at(cnt, E[:, 0], ex != 0); np.add.at(cnt, E[:, 1], ex != 0); u += acc / np.maximum(cnt, 1)
        rest = W.sum(1) - W[:, j_]; W *= ((1 - u) / np.maximum(rest, 1e-9))[:, None]; W[:, j_] = u; W[rest < 1e-6, names.index('chest')] += 1 - u[rest < 1e-6]
    W = top4(W)
    return {k: W[:, i] for i, k in enumerate(names) if W[:, i].max() > .002}
class Skinner:
    def __init__(s, bv, BD):
        v, f = bv; s.BD = BD; s.body = body_weights(v, f); P = np.concatenate([v, v * MX]); s.tree = cKDTree(P); s.keys = sorted({k for k in s.body} | {k[:-1] + 'L' for k in s.body if k.endswith('.R')}); W = np.zeros((len(P), len(s.keys))); n = len(v)
        for k, w in s.body.items():
            W[:n, s.keys.index(k)] += w; W[n:, s.keys.index(k[:-1] + 'L' if k.endswith('.R') else k)] += w
        s.W = W
    def chain(s, V, names, zs, top=None):      # ไล่น้ำหนักตามความสูง · zs = z ของข้อแต่ละท่อน (บน→ล่าง)
        z = V[:, 2]; mids = [(zs[i] + zs[i + 1]) / 2 for i in range(len(names))]; out = {n: np.interp(z, mids[::-1], [1 if j == i else 0 for j in range(len(names))][::-1]) for i, n in enumerate(names)}
        if top: k, z0, z1 = top; t = smooth01(z0, z1, z); out = {n: w * (1 - t) for n, w in out.items()}; out[k] = out.get(k, 0) + t
        return out
    def hand(s, V, side):
        J = fist_joints() if side == 'R' else {k: [p * MX for p in v] for k, v in open_joints().items()}
        D, S, L = [], [], []
        for f in FN:
            K = J[f]; lens = [np.linalg.norm(K[i + 1] - K[i]) for i in range(3)]; cum = np.r_[0, np.cumsum(lens)]; best = np.full(len(V), 9.); sp = np.zeros(len(V))
            for i in range(3):
                ab = K[i + 1] - K[i]; u = (V - K[i]) @ ab / (ab @ ab); uc = np.clip(u, 0, 1); d = np.linalg.norm(V - K[i] - uc[:, None] * ab, axis=1); m = d < best; best = np.where(m, d, best)
                uu = np.where((i == 0) & (u < 0), u, uc) if i == 0 else uc; sp = np.where(m, cum[i] + uu * lens[i], sp)
            D.append(best - FR[f][1]); S.append(sp); L.append(cum)
        D, S = np.stack(D, 1), np.stack(S, 1); j = np.argmin(D, 1); W = {}
        def put_(k, w): W[k] = W.get(k, 0) + w
        onf = D[np.arange(len(V)), j] < .030
        for i, f in enumerate(FN):
            m = (j == i) & onf; sp = S[:, i]; c = L[i]; t1 = smooth01(-.035, .03, sp); t2 = smooth01(c[1] - .025, c[1] + .025, sp); t3 = smooth01(c[2] - .022, c[2] + .022, sp); fb = 'ring' if f == 'pinky' else f
            put_(f'{fb}1.{side}', m * t1 * (1 - t2)); put_(f'{fb}2.{side}', m * t2 * (1 - t3)); put_(f'{fb}3.{side}', m * t3); put_(f'wrist.{side}', m * (1 - t1))
        put_(f'wrist.{side}', (~onf) * 1.)
        M = MX if side == 'L' else A(1, 1, 1); ax = nrm((WRI - ELB) * M); t = smooth01(-.05, .03, (V - WRI * M) @ ax); W = {k: w * t for k, w in W.items()}; W[f'twist.{side}'] = 1 - t
        return {k: w for k, w in W.items() if np.max(w) > .002}
    def __call__(s, p, V):
        n = len(V); one = lambda k: {k: np.ones(n)}; b = p.bone; x, y, z = V[:, 0], V[:, 1], V[:, 2]; side = 'R' if V[:, 0].mean() >= 0 or p.mir else 'L'
        if b == 'body':
            _, i = s.tree.query(V); return {k: s.W[i, j] for j, k in enumerate(s.keys) if s.W[i, j].max() > .002}
        if b == 'skin':
            d, i = s.tree.query(V, k=4); w = 1 / (d + .01) ** 2; W = top4((s.W[i] * w[..., None]).sum(1) / w.sum(1)[:, None]); return {k: W[:, j] for j, k in enumerate(s.keys) if W[:, j].max() > .002}
        if b == 'fist': return s.hand(V, 'R')
        if b == 'openhand': return s.hand(V, 'L')
        if b == 'foot':
            sh = smooth01(.19, .28, z); to = smooth01(.11, .19, y) * (1 - sh); return {'shin.R': sh, 'toe.R': to, 'foot.R': np.clip(1 - sh - to, 0, 1)}
        if p.tag == 'head':
            nk = smooth01(2.17, 2.06, z) * smooth01(.20, .10, y) if False else (1 - smooth01(2.06, 2.17, z)) * (1 - smooth01(.10, .20, y)); jw = (1 - smooth01(2.16, 2.20, z)) * smooth01(.19, .26, y) * (1 - nk); return {'neck': nk, 'jaw': jw, 'head': 1 - nk - jw}
        if b == 'beard':
            mid = s.chain(V, ['beard1', 'beard2', 'beard3', 'beard4'], [2.13, 1.93, 1.73, 1.56, 1.40], top=('jaw', 2.06, 2.18)); sd = smooth01(.09, .17, np.abs(x)); out = {k: w * (1 - sd) for k, w in mid.items()}
            for sg_, nm in ((1, 'R'), (-1, 'L')):
                m = sd * (x * sg_ > 0)
                for k, w in s.chain(V, [f'beardS1.{nm}', f'beardS2.{nm}'], [2.14, 1.96, 1.75], top=('jaw', 2.06, 2.18)).items(): out[k] = out.get(k, 0) + w * m
            return out
        if b == 'hair':
            bk = smooth01(-.02, -.20, y) if False else 1 - smooth01(-.20, -.02, y); out = {k: w * bk for k, w in s.chain(V, ['hair1', 'hair2', 'hair3'], [2.34, 2.12, 1.86, 1.50], top=('head', 2.28, 2.46)).items()}
            for sg_, nm in ((1, 'R'), (-1, 'L')):
                m = (1 - bk) * np.where(sg_ > 0, x >= 0, x < 0)
                for k, w in s.chain(V, [f'hairS1.{nm}', f'hairS2.{nm}'], [2.42, 2.18, 1.92], top=('head', 2.30, 2.46)).items(): out[k] = out.get(k, 0) + w * m
            return out
        if b.startswith(('front', 'back')):
            nm = 'front' if b[0] == 'f' else 'back'; return s.chain(V, [f'{nm}1', f'{nm}2', f'{nm}3'], [1.31, 1.02, .72, .40], top=('hips', 1.22, 1.33))
        if b.startswith('side'): return s.chain(V, [f'side1.{b[-1]}', f'side2.{b[-1]}'], [1.31, .98, .64], top=('hips', 1.20, 1.33))
        return one(b)
