# ประกอบร่าง: ชิ้นส่วน body+gold → บิดสัดส่วนตามแบบ (ลำตัวหนา ขายาว หลังค่อม หัวยื่นหน้า) → กระดูกและน้ำหนัก
import math, numpy as np
import body as B, gold as G
from body import A, Piece, nrm, euler, rock
from mathutils import Vector
from mathutils.bvhtree import BVHTree
LEG = ('thigh', 'shin', 'foot', 'toe'); ARM = ('shoulder', 'elbow', 'twist', 'wrist', 'index', 'mid', 'ring', 'thumb'); HEADG = ('head', 'jaw', 'beard', 'hair')
def group(bone):
    if bone.startswith(LEG): return 'leg'
    if bone.startswith(ARM): return 'arm'
    if bone.startswith('pauldron'): return 'pauld'
    if bone.startswith(HEADG): return 'head'
    if bone == 'chain2': return 'med'
    return 'torso'
def warp(P, g):      # พิกัดปั้น → พิกัดจริง
    P = np.atleast_2d(np.asarray(P, float)); x, y, z = P[:, 0], P[:, 1], P[:, 2]; Q = P.copy()
    if g == 'leg':
        Q[:, 2] = np.interp(z, [-1, 0, .46, .97, 1.42, 2.42], [-1, 0, .50, 1.14, 1.68, 2.55]); Q[:, 0] = x + .075 * np.clip(x / .25, -1, 1); Q[:, 1] = y * np.interp(z, [0, .46, 1.0, 1.42], [1.08, 1.15, 1.30, 1.34]); return Q
    Q[:, 2] = 1.68 + (z - 1.42) * .87; Q[:, 0] = x * .94
    if g == 'torso': Q[:, 1] = y * np.interp(z, [1.2, 1.5, 1.95], [1.28, 1.32, 1.50])
    elif g == 'arm': Q[:, 1] = y * 1.22
    elif g == 'pauld': Q[:, 1] = y * 1.40
    elif g == 'head': Q[:, 1] = y + .27
    elif g == 'med': Q[:, 1] = y + .29
    return Q
def pieces():
    body = B.build(); gold = G.build(); P = body + gold
    for p in P:
        g = p.part if p.part else group(p.bone); g = {'torso': 'torso', 'arm': 'arm', 'leg': 'leg'}.get(g, g); p.g = g
        p.V0 = p.V.copy()
        if not p.free:
            p.V = warp(p.V, g)
            if p.low is not None: p.low = (warp(p.low[0], g), p.low[1])
        elif p.low is not None:      # ชิ้นพิกัดจริง: ตัวเบาตามการย้ายเดียวกัน (หาการแปลงจากจุดเดิม)
            pass
    # หลังค่อม + ไหล่หลังหนา (พิกัดจริง)
    B.OUT.clear()
    rock((.27, -.56, 2.66), (.27, .22, .22), 'chest', R=euler(14, 8, 10), seed=140); rock((.52, -.43, 2.57), (.22, .22, .17), 'chest', R=euler(0, 24, 30), seed=141)
    rock((0, -.60, 2.50), (.15, .17, .20), 'chest', seed=142, mir=False); rock((0, -.52, 2.78), (.20, .17, .13), 'chest', seed=143, mir=False)
    rock((.22, -.52, 2.36), (.21, .14, .17), 'chest', R=euler(-10, 0, 14), seed=144)
    for i, (c, h, e) in enumerate((((.27, -.02, 2.74), (.14, .19, .13), (0, 24, 0)), ((.20, -.26, 2.82), (.15, .13, .14), (12, 10, 30)), ((0, -.33, 2.86), (.17, .12, .14), (14, 0, 0)))):      # ปกคอหิน (หันหัวแล้วไม่เห็นแกน)
        rock(c, h, 'chest', R=euler(*e), seed=150 + i, mir=i < 2)
    for p in B.OUT: p.g = 'torso'; p.free = True
    return P + list(B.OUT)
# ---------- กระดูก ----------
def w1(p, g): return warp(p, g)[0]
def bones():
    L = [('root', None, A(0, 0, 0), A(0, .3, 0))]
    def add(n, par, h, t): L.append((n, par, h, t))
    z = lambda a, g='torso': w1(a, g)
    add('hips', 'root', z((0, 0, 1.36)), z((0, 0, 1.55))); add('spine1', 'hips', z((0, 0, 1.55)), z((0, -.02, 1.75))); add('spine2', 'spine1', z((0, -.02, 1.75)), z((0, -.02, 1.96))); add('spine3', 'spine2', z((0, -.02, 1.96)), z((0, -.02, 2.16))); add('chest', 'spine3', z((0, -.02, 2.16)), z((0, -.02, 2.55)))
    add('neck', 'chest', z((0, .02, 2.55)), z((0, -.14, 2.74), 'head')); add('head', 'neck', z((0, -.14, 2.74), 'head'), z((0, .14, 3.1), 'head')); add('jaw', 'head', z((0, .18, 2.74), 'head'), z((0, .46, 2.68), 'head'))
    B3 = [(0, .38, 2.72), (0, .50, 2.52), (0, .55, 2.34), (0, .58, 2.10)]
    for i in range(3): add(f'beard{i + 1}', 'jaw' if i == 0 else f'beard{i}', z(B3[i], 'head'), z(B3[i + 1], 'head'))
    add('halo', 'chest', A(0, -.62, 2.35), G.HC)
    add('chain1', 'chest', z((0, .50, 2.18)), z((0, .55, 2.02))); add('chain2', 'chain1', z((0, .55, 2.02), 'med'), z((0, .57, 1.80), 'med'))
    bz = lambda y, zz: (A(0, y, zz) - A(0, -.5, 1.55)) * A(1, 1, .92) + A(0, -.66, 1.82)
    add('blade1', 'hips', bz(-.47, 1.55), bz(-.54, .95)); add('blade2', 'blade1', bz(-.54, .95), bz(-.55, .36))
    add('front1', 'hips', z((0, .38, 1.37)), z((0, .40, 1.13))); add('front2', 'front1', z((0, .40, 1.13)), z((0, .40, .79)))
    for sd, m in (('R', 1), ('L', -1)):
        M = lambda p: p * A(m, 1, 1); a = lambda p, g='arm': M(w1(p, g)); n = lambda s: f'{s}.{sd}'
        add(n('beardS1'), 'jaw', a((.14, .36, 2.72), 'head'), a((.19, .48, 2.50), 'head')); add(n('beardS2'), n('beardS1'), a((.19, .48, 2.50), 'head'), a((.24, .52, 2.30), 'head'))
        add(n('hair'), 'head', a((.21, .08, 3.0), 'head'), a((.27, .06, 2.44), 'head'))
        add(n('clavicle'), 'chest', a((.20, -.02, 2.42), 'torso'), a(B.SHO)); add(n('shoulder'), n('clavicle'), a(B.SHO), a(B.ELB)); tw = B.ELB + (B.WRI - B.ELB) * .55
        add(n('elbow'), n('shoulder'), a(B.ELB), a(tw)); add(n('twist'), n('elbow'), a(tw), a(B.WRI)); add(n('wrist'), n('twist'), a(B.WRI), a(B.hp(.34, 0, -.05)))
        K = B.FINGERS
        for nm, k in (('index', K[0]), ('mid', K[1]), ('ring', (tuple((np.array(K[2]) + np.array(K[3])) / 2))), ('thumb', K[4])):
            par = n('wrist')
            for i in range(3): add(n(f'{nm}{i + 1}'), par, a(B.hp(*k[i])), a(B.hp(*k[i + 1]))); par = n(f'{nm}{i + 1}')
        add(n('pauldron'), n('clavicle'), a((.72, -.02, 2.40), 'pauld'), a((1.20, -.03, 2.62), 'pauld'))
        l = lambda p: M(w1(p, 'leg'))
        add(n('thigh'), 'hips', l(B.HIP), l(B.KNE)); add(n('shin'), n('thigh'), l(B.KNE), l(B.ANK)); add(n('foot'), n('shin'), l(B.ANK), l((.66, .26, .14))); add(n('toe'), n('foot'), l((.66, .26, .14)), l((.70, .56, .10)))
    return L
# ---------- น้ำหนัก: หินแข็งติดกระดูกเดียว · แกนในเนียน ----------
def segdist(P, a, b):
    ab = b - a; u = np.clip((P - a) @ ab / (ab @ ab), 0, 1); return np.linalg.norm(P - a - u[:, None] * ab, axis=1)
def weights(p, V, BD):      # BD = {ชื่อ: (หัว, หาง)} · คืน {กระดูก: น้ำหนักต่อจุด}
    n = len(V); one = lambda k: {k: np.ones(n)}
    if p.tag == 'core':
        if p.part == 'torso':
            names = ['hips', 'spine1', 'spine2', 'spine3', 'chest']; zc = [(BD[k][0][2] + BD[k][1][2]) / 2 for k in names]; z = V[:, 2]
            return {k: np.interp(z, zc, [1 if j == i else 0 for j in range(5)]) for i, k in enumerate(names)}
        names = ['chest', 'shoulder.R', 'elbow.R', 'twist.R', 'wrist.R'] + [f'{a}{i}.R' for a in ('index', 'mid', 'ring', 'thumb') for i in (1, 2, 3)] if p.part == 'arm' else ['hips', 'thigh.R', 'shin.R', 'foot.R', 'toe.R']
        D = np.stack([segdist(V, *BD[k]) for k in names], 1); W = 1 / (D + .015) ** 7
        if p.part == 'arm': W[:, 0] = 1 / (segdist(V, BD['clavicle.R'][0], BD['clavicle.R'][1]) + .10) ** 7
        o = np.argsort(-W, 1)[:, 3:]; np.put_along_axis(W, o, 0, 1); W /= W.sum(1, keepdims=True); return {k: W[:, i] for i, k in enumerate(names) if W[:, i].max() > .002}
    b = p.bone; c = V.mean(0)
    if b.startswith('beard') or (p.tag == 'beard' and b != 'jaw' and b != 'hair'):
        z = V[:, 2]; side = 'R' if c[0] > 0 else 'L'
        if b.startswith('beardS') or (abs(c[0]) > .13):
            t = np.clip((BD['beardS2.R'][0][2] + .08 - z) / .16, 0, 1); return {f'beardS1.{side}': 1 - t, f'beardS2.{side}': t}
        zc = [(BD[f'beard{i}'][0][2] + BD[f'beard{i}'][1][2]) / 2 for i in (3, 2, 1)]
        return {f'beard{i}': np.interp(z, zc, [1 if j == i else 0 for j in (3, 2, 1)]) for i in (1, 2, 3)}
    if b == 'hair':
        t = np.clip((BD['hair.R'][0][2] - .08 - V[:, 2]) / .3, 0, 1); return {'head': 1 - t, f'hair.{"R" if c[0] > 0 else "L"}': t}
    if b == 'elbow.R' and p.tag != 'core':
        a, e = BD['elbow.R'][0], BD['twist.R'][1]; t = (c - a) @ (e - a) / ((e - a) @ (e - a))
        if t > .62: return one('twist.R')
    if b == 'blade1':
        t = np.clip((BD['blade2'][0][2] + .2 - V[:, 2]) / .4, 0, 1); return {'blade1': 1 - t, 'blade2': t}
    if b == 'chain1.R': b = 'chain1'
    return one(b)
