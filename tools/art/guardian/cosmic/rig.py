# กระดูกและน้ำหนัก: ผิวใช้สูตรตามตำแหน่ง (ลำตัว มือ รองเท้าที่ซ้อนกันได้น้ำหนักเดียวกัน) ไล่ตามความยาวรยางค์
import math, numpy as np
import body as B, cloth as CL, gear as G, rings as RG
from body import A, nrm, bez
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
FN = ('index', 'mid', 'pinky', 'thumb')
def chains():      # นิ้ว: จุดข้อ 4 จุด
    if not B.FINGERS: B.handclay()
    K = [np.array([B.hp(*q) for q in k]) for k in B.FINGERS]; return dict(index=K[0], mid=K[1], pinky=(K[2] + K[3]) / 2, thumb=K[4]), K
def bones():
    L = [('root', None, A(0, 0, 0), A(0, .3, 0))]
    def add(n, p, h, t): L.append((n, p, np.asarray(h, float), np.asarray(t, float)))
    add('hips', 'root', (0, -.01, 1.50), (0, -.01, 1.66)); add('spine1', 'hips', (0, -.01, 1.66), (0, -.015, 1.86)); add('spine2', 'spine1', (0, -.015, 1.86), (0, -.02, 2.02)); add('chest', 'spine2', (0, -.02, 2.02), (0, -.025, 2.35))
    add('neck', 'chest', (0, -.025, 2.35), (0, -.01, 2.46)); add('head', 'neck', (0, -.01, 2.46), (0, -.01, 2.72)); add('jaw', 'head', (0, .03, 2.45), (0, .10, 2.38)); add('crown', 'head', G.ARC_C, G.ARC_C + A(0, 0, .2))
    def ring(k, par): c, n = RG.basis(k)[:2]; add(f'ring{k}', par, c, c + n * .15)
    ring(1, 'chest'); ring(2, 'chest')
    f = np.linspace(CL.FRONT[0], CL.FRONT[1], 4)
    for i in range(3): add(f'front{i + 1}', 'hips' if i == 0 else f'front{i}', (0, .152, f[i]), (0, .152, f[i + 1]))
    C = bez(CL.CAPE_MID, np.linspace(0, 1, 6)); R = CL.ribbon_curve(np.linspace(0, 1, 5)); ch, _ = chains()
    for sd, m in (('R', 1), ('L', -1)):
        M = A(m, 1, 1); n = lambda s: f'{s}.{sd}'
        add(n('clavicle'), 'chest', A(.07, -.02, 2.25) * M, B.SHO * M); add(n('shoulder'), n('clavicle'), B.SHO * M, B.ELB * M); tw = B.ELB + (B.WRI - B.ELB) * .5
        add(n('elbow'), n('shoulder'), B.ELB * M, tw * M); add(n('twist'), n('elbow'), tw * M, B.WRI * M); add(n('wrist'), n('twist'), B.WRI * M, B.hp(.10, 0, 0) * M)
        for f_ in FN:
            par = n('wrist'); K = ch[f_]
            for i in range(3): add(n(f'{f_}{i + 1}'), par, K[i] * M, K[i + 1] * M); par = n(f'{f_}{i + 1}')
        add(n('pauldron'), n('clavicle'), A(.36, -.02, 2.27) * M, A(.62, -.02, 2.30) * M)
        add(n('thigh'), 'hips', B.HIP * M, B.KNE * M); add(n('shin'), n('thigh'), B.KNE * M, B.ANK * M); add(n('foot'), n('shin'), B.ANK * M, A(B.ANK[0] + .05, .12, .05) * M); add(n('toe'), n('foot'), A(B.ANK[0] + .05, .12, .05) * M, B.TOE * M)
        par = 'hips'
        for i in range(5): add(n(f'cape{i + 1}'), par, C[i] * M, C[i + 1] * M); par = n(f'cape{i + 1}')
        par = 'chest'
        for i in range(4): add(n(f'ribbon{i + 1}'), par, R[i] * M, R[i + 1] * M); par = n(f'ribbon{i + 1}')
    ring(3, 'wrist.R')
    return L
def seg_s(P, pts):      # ระยะถึงเส้นหัก และระยะตามเส้น (ปลายแรก/สุดต่อออกได้)
    d = np.full(len(P), 9.); s = np.zeros(len(P)); acc = 0.
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        ab = b - a; L = np.linalg.norm(ab); t = (P - a) @ ab / (L * L); tc = np.clip(t, 0, 1); q = np.linalg.norm(P - a - tc[:, None] * ab, axis=1); te = t if 0 else np.clip(t, -9 if i == 0 else 0, 9 if i == len(pts) - 2 else 1)
        m = q < d; d = np.where(m, q, d); s = np.where(m, acc + te * L, s); acc += L
    return d, s
def chain_w(s, names, cuts, widths):      # น้ำหนักตามระยะ: ข้อต่อที่ cuts[i] กว้าง ±widths[i]
    step = [np.ones_like(s)] + [sm(c - w, c + w, s) for c, w in zip(cuts, widths)] + [np.zeros_like(s)]
    return {n: np.maximum(step[i] - step[i + 1], 0) for i, n in enumerate(names)}
def merge(W, D, k):
    for n, w in D.items(): W[n] = W.get(n, 0) + w * k
def skin(V, side='R'):
    V = np.asarray(V, float); P = V * A(1, 1, 1); P[:, 0] = np.abs(P[:, 0]); x, y, z = P.T; n = len(P); W = {}
    # แขน
    L1, L2 = np.linalg.norm(B.ELB - B.SHO), np.linalg.norm(B.WRI - B.ELB); d, s = seg_s(P, [B.SHO, B.ELB, B.WRI, B.hp(.34, 0, 0)])
    a = sm(-.09, .13, s) * sm(.27, .42, x) * sm(.26, .16, d); a = np.maximum(a, sm(.46, .60, x) * sm(.24, .17, d) * sm(1.0, 1.1, z))
    # ขา
    l = sm(1.62, 1.38, z) * sm(.0, .075, x) * (1 - a)
    t = 1 - a - l
    cl = sm(.14, .34, x) * sm(2.02, 2.20, z) * sm(2.46, 2.36, z) * .65
    merge(W, {f'clavicle.{side}': cl}, t)
    merge(W, chain_w(z, ['hips', 'spine1', 'spine2', 'chest', 'neck', 'head'], [1.66, 1.86, 2.03, 2.36, 2.465], [.09, .08, .08, .05, .035]), t * (1 - cl))
    sh = sm(.10, -.06, s) * .4      # โคนแขนแบ่งให้ไหปลาร้า
    A_ = chain_w(s, [f'shoulder.{side}', f'elbow.{side}', f'twist.{side}', f'wrist.{side}'], [L1, L1 + L2 * .5, L1 + L2], [.07, .09, .035])
    A_[f'clavicle.{side}'] = A_[f'shoulder.{side}'] * sh; A_[f'shoulder.{side}'] = A_[f'shoulder.{side}'] * (1 - sh); merge(W, A_, a)
    # ขา: ต้นขา → แข้ง → เท้า → ปลายเท้า
    lz = chain_w(-z, [f'thigh.{side}', f'shin.{side}', f'foot.{side}'], [-B.KNE[2], -B.ANK[2] + .0], [.085, .05]); toe = sm(.10, .17, y) * sm(.2, .12, z); ft = lz[f'foot.{side}']
    lz[f'toe.{side}'] = ft * toe; lz[f'foot.{side}'] = ft * (1 - toe); merge(W, lz, l)
    return W
def hand_w(V):
    W = skin(V); ch, K = chains(); names = ['index', 'mid', 'pinky', 'pinky', 'thumb']; D = [seg_s(V, list(k)) for k in K]; dd = np.stack([q[0] for q in D], 1); j = dd.argmin(1)
    tot = np.zeros(len(V)); F = {}
    for i, k in enumerate(K):
        d, s = D[i]; L = np.linalg.norm(np.diff(k, axis=0), axis=1); th = i == 4; m = (j == i) * sm(.040 if th else .026, .028 if th else .018, d)
        base = m * sm(-.022 if th else -.012, .020 if th else .012, s); w = chain_w(s, [f'{names[i]}{q}.R' for q in (1, 2, 3)], [L[0], L[0] + L[1]], [.011, .009])
        for n, v in w.items(): F[n] = F.get(n, 0) + v * base
        tot += base
    tot = np.clip(tot, 0, 1); W = {k: v * (1 - tot) for k, v in W.items()}
    for n, v in F.items(): W[n] = W.get(n, 0) + v
    return W
def weights(p, V):      # p = ชิ้นส่วน · V = จุด → {กระดูก: น้ำหนัก}
    n = len(V); one = lambda k: {k: np.ones(n)}; b = p.bone
    if p.tag == 'hand': return hand_w(V)
    if p.tag == 'cloth' or (p.tag == 'armor' and False):
        u = p.u if len(p.V) == n else None
    if b in ('auto', 'foot.R', 'chest', 'spine2', 'neck') and p.tag != 'cloth': return skin(V)
    if b == 'elbow.R':      # ปลอกแขน/ครีบ: แข็งตามแขนท่อนล่างเท่านั้น
        L1, L2 = np.linalg.norm(B.ELB - B.SHO), np.linalg.norm(B.WRI - B.ELB); P = V * A(1, 1, 1); t = (P - B.ELB) @ nrm(B.WRI - B.ELB); t = sm(L2 * .5 - .09, L2 * .5 + .09, t); return {'elbow.R': 1 - t, 'twist.R': t}
    if b == 'hips' and p.tag != 'cloth':
        t = sm(1.52, 1.12, V[:, 2]) * sm(.06, .2, np.abs(V[:, 0])) * .75; return {'hips': 1 - t, 'thigh.R': t}
    return one(b)
def cloth_w(p, V, u):      # u = ระยะตามยาวของผ้า 0..1 ต่อจุด
    n = len(V)
    if p.kind == 'front':
        z = V[:, 2]; f = np.linspace(CL.FRONT[0], CL.FRONT[1], 4); return chain_w(-z, ['hips', 'front1', 'front2', 'front3'], [-(f[0] - .04), -f[1], -f[2]], [.04, .09, .09])
    if p.kind == 'ribbon':
        W = chain_w(u, ['chest', 'ribbon1.R', 'ribbon2.R', 'ribbon3.R', 'ribbon4.R'], [.05, .25, .50, .75], [.05, .12, .12, .12]); return W
    W = chain_w(u, ['hips', 'cape1.R', 'cape2.R', 'cape3.R', 'cape4.R', 'cape5.R'], [.07, .2, .4, .6, .8], [.07, .1, .1, .1, .1])
    if p.kind == 'back':
        r = sm(-.10, .10, V[:, 0]); out = {'hips': W.pop('hips')}
        for k, v in W.items(): out[k] = v * r; out[k[:-1] + 'L'] = v * (1 - r)
        return out
    return W
