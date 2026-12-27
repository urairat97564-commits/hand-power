# ท่าเคลื่อนไหวของสัตว์ทุกตัว: กำหนดตำแหน่งเท้า + ลำตัว แล้วแก้ข้อขาให้เท้าแตะพื้นพอดี (IK) → ควอเทอร์เนียนต่อกระดูกต่อเฟรม
# ใช้: clips.py ชื่อ… → o/<ชื่อ>_clips.npz และใส่เป็น Action ในไฟล์ .blend ด้วย (แก้ต่อใน Blender ได้)
from akit import *; import sys
FPS = 24
def Rx(a): return rot((1, 0, 0), a)      # + = เงยขึ้น (หน้า +y ยก)
def Ry(a): return rot((0, 1, 0), a)
def Rz(a): return rot((0, 0, 1), a)      # + = หันซ้าย (มองจากบนทวนเข็ม)
def quat(M): q = Matrix(M.tolist()).to_quaternion(); return np.array([q.w, q.x, q.y, q.z])
class Rig:
    def __init__(s, name): Z = np.load(f'o/{name}.npz', allow_pickle=True); s.n = [str(x) for x in Z['names']]; s.i = {k: j for j, k in enumerate(s.n)}; s.par, s.H, s.T = Z['par'], Z['head'], Z['tail']; s.name = name; s.V, s.G, s.W = Z['v0'][:, :3], Z['g0'].astype(int), Z['w0']; s.D = s.G[np.arange(len(s.G)), s.W.argmax(1)]
    def low(s, r, pre=None):      # จุดต่ำสุดของผิวในท่านี้ (เลือกกระดูกด้วยอักษรนำหน้าได้)
        Q, P = s.fk({k: np.array(Quaternion(r[0][j]).to_matrix()) for j, k in enumerate(s.n)}, r[1]); m = np.ones(len(s.V), bool) if pre is None else np.isin(s.D, [i for i, k in enumerate(s.n) if k.startswith(pre)]); V, G, W = s.V[m], s.G[m], s.W[m]; R = np.array([Q[k] for k in s.n]); T = np.array([P[k] for k in s.n]); return sum(W[:, a] * (np.einsum('vj,vj->v', R[G[:, a], 2], V - s.H[G[:, a]]) + T[G[:, a], 2]) for a in range(4)).min()
    def fk(s, L, root):      # L = {ชื่อ: เมทริกซ์ในกรอบแม่}
        Q, P = {}, {}
        for j, k in enumerate(s.n):
            l = L.get(k, np.eye(3)); p = s.par[j]
            if p < 0: Q[k] = l; P[k] = s.H[j] + root
            else: pk = s.n[p]; Q[k] = Q[pk] @ l; P[k] = P[pk] + Q[pk] @ (s.H[j] - s.H[p])
        return Q, P
    # ขาหนึ่งข้าง: a b c = กระดูกสามท่อน · foot = จุดปลายเท้า (โลก) · pit = มุมของท่อนล่างสุดเทียบกับท่ายืน (+ = ส้นยก)
    def leg(s, L, root, a, b, c, foot, pit, bend):
        Q, P = s.fk(L, root); pa = s.n[s.par[s.i[a]]]; Qp = Q[pa]; R = Rx(-pit); ia, ib, ic = s.i[a], s.i[b], s.i[c]; ank = foot - R @ (s.T[ic] - s.H[ic]); hip = P[pa] + Qp @ (s.H[ia] - s.H[s.par[ia]]); d = Qp.T @ (ank - hip); l0 = s.H[ib] - s.H[ia]; l1 = s.H[ic] - s.H[ib]; A0, A1 = math.hypot(l0[1], l0[2]), math.hypot(l1[1], l1[2]); D = min(max(math.hypot(d[1], d[2]), abs(A0 - A1) * 1.02 + 1e-4), (A0 + A1) * .998); th = math.atan2(d[2], d[1]); c0 = (A0 * A0 + D * D - A1 * A1) / (2 * A0 * D); g = math.acos(max(-1, min(1, c0))); t0 = th + bend * g; kx, kz = A0 * math.cos(t0), A0 * math.sin(t0); t1 = math.atan2(D * math.sin(th) - kz, D * math.cos(th) - kx); r0 = t0 - math.atan2(l0[2], l0[1]); r1 = t1 - math.atan2(l1[2], l1[1]); out = math.atan2(d[0] - l0[0] - l1[0], max(D, 1e-3)); L[a] = Ry(-out * .9) @ Rx(r0); L[b] = Rx(r1 - r0); Qs = Qp @ L[a] @ L[b]; L[c] = Qs.T @ R
class Quad(Rig):
    def __init__(s, name, **k):
        super().__init__(name); s.F = {('F', 'L'): ('uaL', 'faL', 'paL'), ('F', 'R'): ('uaR', 'faR', 'paR'), ('H', 'L'): ('thL', 'shL', 'hkL'), ('H', 'R'): ('thR', 'shR', 'hkR')}; s.ht = s.H[s.i['pelvis']][2]; s.ll = s.H[s.i['uaL']][2]; s.k = dict(neck=0, bob=1, tail=1, **k); s.C = {}
        for (f, d), (a, b, c) in s.F.items():      # ด้านงอของข้อ: ศอกไปหลัง เข่าไปหน้า (อ่านจากท่ายืน)
            ha, hb, hc = s.H[s.i[a]], s.H[s.i[b]], s.H[s.i[c]]; u, v = hb - ha, hc - ha; s.F[(f, d)] = (a, b, c, 1 if v[1] * u[2] - v[2] * u[1] > 0 else -1)
    def pose(s, o):
        if 'nose' in o:
            o = dict(o); tg = o.pop('nose'); n0, h0 = o['neck'], o['head']
            def nz(m): o['neck'] = (m, n0[1]); q, r = s.pose(o); Q, P = s.fk({k: np.array(Quaternion(q[j]).to_matrix()) for j, k in enumerate(s.n)}, r); return (P['head'] + Q['head'] @ (s.T[s.i['head']] - s.H[s.i['head']]))[2] / s.ht
            ms = np.arange(.2, -2.0, -.08); hs = [nz(m) for m in ms]; j = next((j for j, h in enumerate(hs) if h < tg), int(np.argmin(hs))); m = ms[j] if j == 0 or hs[j] > tg else ms[j - 1] + (ms[j] - ms[j - 1]) * (hs[j - 1] - tg) / (hs[j - 1] - hs[j]); o['neck'] = (m, n0[1])
            return s.pose(o)
        L = {}; g = o.get; root = A(*g('root', (0, 0, 0))) * s.ht; L['pelvis'] = Rz(g('yaw', 0)) @ Rx(g('pit', 0)) @ Ry(g('rol', 0)); sp, sy = g('sp', 0), g('sy', 0); L['spine'] = Rz(sy) @ Rx(sp); L['chest'] = Rz(sy) @ Rx(g('cp', sp)) @ Ry(g('cr', 0)); n = g('neck', (0, 0)); L['neck'] = Rz(n[1] * .5) @ Rx(n[0]); h = g('head', (0, 0, 0)); L['head'] = Rz(h[1]) @ Rx(h[0]) @ Ry(h[2]); L['jaw'] = Rx(-g('jaw', 0)); e = g('ear', (0, 0)); L['earL'] = Rx(e[0]); L['earR'] = Rx(e[1]); t = g('tail', [(0, 0)] * 4)
        for i in range(4): L[f'tail{i}'] = Rz(t[i][1]) @ Rx(-t[i][0])
        s._root = root
        for k, q in s.F.items():
            f = o['foot'].get(k)
            if isinstance(f, dict) and 'd' in f: s.dirs(L, q, f['d']); continue
            if isinstance(f, dict): [L.__setitem__(n, Rx(v)) for n, v in zip(q[:3], f['r'])]; continue      # กำหนดมุมข้อเอง
            rest = s.T[s.i[q[2]]]; dx, dy, dz, pt = f; s.leg(L, root, *q[:3], rest + A(dx, dy, dz) * s.ht, pt, q[3])
        return A(*[quat(L.get(k, np.eye(3))) for k in s.n]), root
    def dirs(s, L, q, d):      # ตั้งทิศของกระดูกขาในโลกตรงๆ (องศา: 0 = ไปหน้า 90 = ขึ้น) · None ของท่อนแรก = เอียงให้ปลายท่อนอยู่สูง h จากพื้น
        par = s.n[s.par[s.i[q[0]]]]; Q, P = s.fk(L, s._root); base = math.atan2(Q[par][2, 1], Q[par][1, 1]); rest = [math.atan2(*(s.H[s.i[q[i + 1]]] - s.H[s.i[q[i]]])[[2, 1]]) if i < 2 else math.atan2(*(s.T[s.i[q[2]]] - s.H[s.i[q[2]]])[[2, 1]]) for i in range(3)]; d = list(d); ia = s.i[q[0]]; z = (P[par] + Q[par] @ (s.H[ia] - s.H[s.par[ia]]))[2]
        for i in (0, 1):      # (สูง, ไปหลังไหม) = ให้ปลายท่อนนี้อยู่สูงจากพื้นเท่านี้
            ln = np.linalg.norm((s.H[s.i[q[i + 1]]] - s.H[s.i[q[i]]])[1:])
            if isinstance(d[i], tuple): h, bk = d[i]; a = math.asin(max(-1, min(1, (h * s.ht - z) / ln))); d[i] = math.degrees(math.pi - a if bk else a)
            z += ln * math.sin(math.radians(d[i]))
        for i in range(3): w = math.radians(d[i]); L[q[i]] = Rx(w - rest[i] - base); base = w - rest[i]
    def clip(s, name, dur, fn, loop=True, stride=0):
        n = max(2, round(dur * FPS) + 1); R = [s.pose(fn(i / (n - 1))) for i in range(n)]; q = np.array([r[0] for r in R])
        for i in range(1, n): f = (q[i] * q[i - 1]).sum(1) < 0; q[i][f] *= -1
        rr = np.array([r[1] for r in R])
        if name in ('lie', 'sleep') and s.name == 'rabbit': rr[:, 2] -= min(s.low(x) for x in R[::12]) + .002      # นอนแนบพื้นพอดี
        s.C[name] = (q, rr, dur, stride * s.ht, loop)
KEYS = [('F', 'L'), ('F', 'R'), ('H', 'L'), ('H', 'R')]
S1 = lambda x: math.sin(TAU * x); C1 = lambda x: math.cos(TAU * x)
stand = lambda: {k: (0, 0, 0, 0) for k in KEYS}
def step(ph, duty, st, lift, cen=0, roll=.5, fold=.8):      # เท้าหนึ่งก้าว: แตะพื้น (ถอยหลังความเร็วคงที่) → ยก → เหวี่ยงไปหน้า
    ph %= 1; T = st * duty
    if ph < duty: u = ph / duty; return 0, cen + T * (.5 - u), 0, roll * max(0, (u - .72) / .28) ** 2
    u = (ph - duty) / (1 - duty); e = u * u * (3 - 2 * u); y = cen + T * (-.5 + e) - T * .10 * math.sin(math.pi * u) * (1 - u); z = lift * math.sin(math.pi * min(1, u * 1.02)) ** 1.0 * (1 - .25 * u); p = roll * (1 - u) ** 2 + fold * math.sin(math.pi * min(1, u * 1.15)) * (1 - u) - .22 * roll * math.sin(math.pi * u) * u; return 0, y, max(0, z), p
def tail(f, up=0, sw=0, k=.35, n=1): return [(up * (1 if i == 0 else .4) + .04 * S1(n * f - .10 * i), sw * S1(n * f - k * .3 * i)) for i in range(4)]
def quad(name, kind):
    R = Quad(name); hoof = kind in ('deer', 'sheep'); cat = kind == 'cat'; rab = kind == 'rabbit'; up = {'dog': 0, 'hound': .15, 'cat': 0, 'deer': 0, 'sheep': 0, 'rabbit': 0}[kind]; X = {'dog': 1.05, 'hound': 1.05, 'cat': .95, 'deer': .85, 'sheep': .75, 'rabbit': .8}[kind]
    ft = lambda f, off, du, st, li, **k: {q: step(f + o, du, st, li * (1 if q[0] == 'F' else .85), **k) for q, o in zip(KEYS, off)}
    R.clip('idle', 4, lambda f: dict(root=(.006 * S1(f), 0, .005 * S1(2 * f) - .004), rol=.010 * S1(f), sp=.012 * S1(2 * f), foot=stand(), neck=(.03 * S1(f), .10 * S1(f + .1)), head=(-.02 * S1(2 * f + .2), .10 * S1(f + .15), .03 * S1(f + .3)), ear=(.10 * max(0, S1(3 * f)) ** 8, .10 * max(0, S1(3 * f + .4)) ** 8), tail=tail(f, up, .12 if cat else .06)))
    if not rab:
        sw = X; R.clip('walk', 1.0, lambda f: dict(root=(.012 * S1(f + .1), .008 * S1(2 * f), .010 * C1(2 * f + .12) - .012), rol=.035 * S1(f + .05), yaw=.045 * S1(f + .20), sy=-.045 * S1(f + .20), sp=.012 * S1(2 * f), cr=-.03 * S1(f + .05), foot=ft(f, (.25, .75, 0, .5), .62, sw, .10 if not hoof else .13, roll=.55, fold=.75), neck=(.05 * C1(2 * f + .30) - (.10 if cat else .02), 0), head=(-.05 * C1(2 * f + .38) + (.06 if cat else 0), .0, 0), tail=tail(f, up + .06, .14, .6)), stride=sw)
        tr = X * 1.75; R.clip('trot', .60, lambda f: dict(root=(0, .006 * S1(2 * f), .034 * C1(2 * f - .28) - .015), rol=.02 * S1(f), yaw=.03 * S1(f), sy=-.03 * S1(f), sp=.02 * S1(2 * f), foot=ft(f, (0, .5, .5, 0), .42, tr, .20, roll=.8, fold=1.15), neck=(.04 * C1(2 * f + .1) + .04, 0), head=(-.05 * C1(2 * f + .18), 0, 0), ear=(.12 * C1(2 * f), .12 * C1(2 * f)), tail=tail(f, up + .1, .10, .5, 2)), stride=tr)
        rn = X * 3.4; bd = .26 if cat or kind == 'dog' else .20
        def run(f): b = S1(f); return dict(root=(0, 0, .075 * C1(f - .62) - .01), pit=-.13 * C1(f - .02), sp=bd * C1(f - .18) * -.9, cp=bd * C1(f - .16) * -.9, foot={**{q: step(f + o, .26, rn, .34, cen=.10, roll=.9, fold=1.5) for q, o in (((('F', 'L'), .0)), (('F', 'R'), .10))}, **{q: step(f + o, .27, rn, .24, cen=.05, roll=.9, fold=1.2) for q, o in ((('H', 'L'), .50), (('H', 'R'), .60))}}, neck=(.16 * C1(f - .05) - .16, 0), head=(-.10 * C1(f + .0) + .10, 0, 0), ear=(.45 + .2 * C1(f), .45 + .2 * C1(f)), tail=[(up + .2 + .18 * C1(f - .1 * i) if i == 0 else .10 * C1(f - .12 * i), 0) for i in range(4)])
        R.clip('run', .44 if not hoof else .52, run, stride=rn)
        gr = {'dog': (-.62, -.72), 'hound': (-.62, -.70), 'cat': (-.60, -.80), 'deer': (-1.10, -.62), 'sheep': (-.62, -.62)}[kind]      # ก้มกิน / ดม
        R.clip('eat', 2.4, lambda f: dict(nose=.075 + .02 * S1(2 * f), root=(0, .02, -.05), pit=-.12, sp=-.10, foot={('F', 'L'): (0, .16, 0, 0), ('F', 'R'): (0, -.10, 0, 0), ('H', 'L'): (0, 0, 0, 0), ('H', 'R'): (0, 0, 0, 0)}, cp=-.42, neck=(gr[0] + .03 * S1(2 * f), .10 * S1(f)), head=(.05 + .05 * S1(4 * f), .08 * S1(f + .2), .05 * S1(2 * f)), jaw=.10 * max(0, S1(5 * f)), ear=(.08 * S1(f), -.08 * S1(f)), tail=tail(f, up, .10)))
        # นอนหมอบ
        zl = .45; tz = -1.0; hk = {'dog': (.085, .058, .30, .058), 'hound': (.085, .062, .30, .062), 'cat': (.085, .058, .30, .058), 'deer': (.062, .050, .20, .048), 'sheep': (.085, .065, .26, .065)}[kind]
        def ly(f, hd):
            fr = lambda e: dict(d=((hk[0], 1), (hk[1], 0), 0) if not hoof else ((hk[0], 1), (hk[1], 0), 180 + e)); hd_ = lambda e: dict(d=((hk[2] + e, 0), (hk[3], 1), 0))
            return dict(root=(0, 0, -zl + .008 * S1(f)), pit=.02, sp=-.02 + .01 * S1(f), foot={('F', 'L'): fr(3), ('F', 'R'): fr(-1), ('H', 'L'): hd_(0), ('H', 'R'): hd_(-.03)}, neck=(hd[0] + .02 * S1(f), hd[2]), head=(hd[1], hd[2] * .6, 0), ear=(.05 * S1(f), 0), tail=[(tz, .35), (.10, .5), (0, .5), (0, .4)])
        lie0 = lambda: R.pose(ly(.75, (0, 0, 0)))
        while zl < .9 and R.low(lie0(), ('pelvis', 'spine', 'chest')) > .002: zl += .01
        while tz < 1 and R.low(lie0(), 'tail') < .002: tz += .04
        hk = list(hk)
        for i, b in ((0, ('uaL', 'faL')), (1, 'paL'), (3, 'hkL'), (2, ('thL', 'shL'))):      # ยกข้อจนผิวแตะพื้นพอดี
            for _ in range(40):
                if R.low(lie0(), b) > -.006: break
                hk[i] += .006
        print(name, 'lie', round(zl, 2), 'tail', round(tz, 2))
        R.clip('lie', 4, lambda f: ly(f, (.0, .0, .12 * S1(f)))); R.clip('sleep', 4.6, lambda f: dict(ly(f, (0, .30 if not hoof else -.1, .30)), nose=.11 if not hoof else .10))
    if kind in ('dog', 'hound', 'cat'):
        zs = .50 if not cat else .44; pt = .72 if not cat else .80; tu = 0
        def sit(f, hd=(0, 0, 0), fl=None, tl=.35, br=1): return dict(root=(0, -.02, -zs + .004 * br * S1(f)), pit=pt, sp=-.06 + .012 * S1(f), cp=-.10, foot={('F', 'L'): (0, -.18, 0, .05), ('F', 'R'): (0, -.18, 0, .05), ('H', 'L'): (.07, .34, .0, 0), ('H', 'R'): (-.07, .34, .0, 0), **(fl or {})}, neck=(-.16 + hd[0], hd[1] * .5), head=(-.36 + hd[0], hd[1], hd[2]), ear=(.10 * max(0, S1(2 * f)) ** 6, 0), tail=[(-pt - .30 + tu, tl * (.6 + .4 * S1(f))), (.10, tl), (0, tl), (0, tl)])
        while pt > .3 and R.low(R.pose(sit(.25)), ('paL', 'paR')) > .003: pt -= .02      # ก้มลำตัวลงจนเท้าหน้าแตะพื้น
        for _ in range(40):
            if R.low(R.pose(sit(.25)), ('pelvis', 'th', 'spine')) < 0: zs -= .01
        while tu < 1.8 and min(R.low(R.pose(sit(f, tl=t)), 'tail') for f in (.25, .75) for t in (.1, .15, .45)) < .002: tu += .04
        print(name, 'sit pit', round(pt, 2), 'zs', round(zs, 2), 'tail', round(tu, 2))
        R.clip('sit', 4, lambda f: sit(f, (.03 * S1(f), .16 * S1(f), .05 * S1(f + .3)), tl=.45 if cat else .15))
        if cat:      # เลียอุ้งเท้าแล้วเช็ดหน้า
            def lick(f): u = .5 - .5 * math.cos(TAU * f); l = max(0, S1(6 * f)); return sit(f, (-.22 - .10 * l, .22, .12), {('F', 'L'): dict(r=(1.25 + .06 * S1(6 * f), -1.55 - .12 * l, 1.0))}, .5)
            R.clip('groom', 3, lick)
        else:      # เกาหู
            def scr(f): v = S1(12 * f); return sit(f, (-.10 + .02 * v, .35, .38), {('H', 'L'): dict(r=(1.35 + .10 * v, -1.15 + .26 * v, .55 + .16 * v))}, .1)
            R.clip('groom', 2, scr)
        def stre(f):      # ยืดตัว ก้นโด่ง
            u = ss(0, .28, f) - ss(.72, 1, f); return dict(root=(0, -.10 * u, -.02 * u), pit=-.42 * u, sp=-.10 * u, cp=.10 * u, foot={('F', 'L'): (0, .42 * u, 0, -.55 * u * 0), ('F', 'R'): (0, .42 * u, 0, 0), ('H', 'L'): (0, 0, 0, 0), ('H', 'R'): (0, 0, 0, 0)}, neck=(.30 * u, 0), head=(.22 * u, 0, 0), jaw=.35 * (ss(.35, .5, f) - ss(.62, .72, f)), tail=[(.35 * u + .05 * S1(3 * f) * u, 0), (.05, 0), (0, 0), (0, 0)])
        R.clip('stretch', 2.8, stre, loop=False)
        R.clip('happy', .8, lambda f: dict(root=(.015 * S1(f), 0, .03 * abs(S1(f)) - .01), rol=.03 * S1(f), yaw=.09 * S1(f), sy=-.07 * S1(f), foot={('F', 'L'): (0, 0, .07 * max(0, S1(f)), .3 * max(0, S1(f))), ('F', 'R'): (0, 0, .07 * max(0, -S1(f)), .3 * max(0, -S1(f))), ('H', 'L'): (0, 0, 0, 0), ('H', 'R'): (0, 0, 0, 0)}, neck=(.12, .05 * S1(f)), head=(.12, .06 * S1(f), .10 * S1(f)), jaw=.16 if not cat else 0, ear=(.25, .25), tail=[(up + .12, .45 * S1(2 * f)), (0, .40 * S1(2 * f - .08)), (0, .35 * S1(2 * f - .16)), (0, .3 * S1(2 * f - .24))]))
    if rab:
        hp = 2.6
        def hop(f): return dict(root=(0, 0, .42 * max(0, math.sin(math.pi * min(1, max(0, (f - .12) / .70)))) ** 1.15), pit=.24 * S1(f - .02), sp=-.22 * C1(f - .32), cp=-.18 * C1(f - .32), foot={**{q: step(f + o, .30, hp, .42, cen=.05, roll=.5, fold=.9) for q, o in ((('F', 'L'), .18), (('F', 'R'), .22))}, **{q: step(f + .76, .34, hp, .30, cen=.18, roll=1.0, fold=.5) for q in (('H', 'L'), ('H', 'R'))}}, neck=(.05 - .1 * S1(f), 0), head=(.12 * S1(f + .05), 0, 0), ear=(.30 + .30 * S1(f - .1), .32 + .30 * S1(f - .13)), tail=[(.1, 0)] * 4)
        R.clip('walk', .52, hop, stride=hp); R.clip('run', .36, hop, stride=hp * 1.35)
        # สไตรด์ของวิ่งยาวกว่า ขาจึงต้องก้าวตาม
        def hop2(f): d = hop(f); d['foot'] = {**{q: step(f + o, .24, hp * 1.35, .50, cen=.05, roll=.5, fold=1) for q, o in ((('F', 'L'), .14), (('F', 'R'), .19))}, **{q: step(f + .74, .28, hp * 1.35, .36, cen=.20, roll=1.0, fold=.6) for q in (('H', 'L'), ('H', 'R'))}}; return d
        R.clip('run', .36, hop2, stride=hp * 1.35); R.C['trot'] = R.C['walk']
        R.clip('eat', 1.6, lambda f: dict(foot=stand(), root=(0, .03, -.05), pit=-.05, cp=-.12, neck=(-.35 + .03 * S1(3 * f), 0), head=(-.30 + .05 * S1(6 * f), .05 * S1(f), 0), jaw=.10 * max(0, S1(6 * f)), ear=(-.05 + .08 * S1(f), -.05), tail=[(0, 0)] * 4))
        R.clip('sit', 3, lambda f: dict(foot={('F', 'L'): dict(r=(.95 + .03 * S1(f), -.75, -.5)), ('F', 'R'): dict(r=(.90 + .03 * S1(f), -.70, -.5)), ('H', 'L'): (0, .05, 0, 0), ('H', 'R'): (0, .05, 0, 0)}, root=(0, -.05, .06), pit=.85, sp=.10, cp=.05, neck=(-.35 + .02 * S1(f), .2 * S1(f)), head=(-.55 + .02 * S1(4 * f), .25 * S1(f), 0), ear=(.08 * S1(2 * f), .12 * S1(f)), tail=[(-.6, 0)] * 1 + [(0, 0)] * 3))
        R.clip('lie', 4, lambda f: dict(foot=stand(), root=(0, 0, -.18 + .015 * S1(2 * f)), sp=.01 * S1(2 * f), neck=(-.05, 0), head=(.02 * S1(8 * f) * .3, .05 * S1(f), 0), ear=(.75, .75), tail=[(0, 0)] * 4)); R.C['sleep'] = R.C['lie']
    return R
class Bird(Rig):
    def __init__(s, name): super().__init__(name); s.C = {}; s.ht = s.H[0][2]
    def pose(s, o):
        L = {}; g = o.get; root = A(*g('root', (0, 0, 0))) * s.ht; L['body'] = Rz(g('yaw', 0)) @ Rx(g('pit', 0)) @ Ry(g('rol', 0)); n = g('neck', (0, 0)); L['neck'] = Rz(n[1] * .4) @ Rx(n[0]); h = g('head', (0, 0, 0)); L['head'] = Rz(h[1]) @ Rx(h[0]) @ Ry(h[2]); L['jaw'] = Rx(-g('jaw', 0)); L['tail'] = Rx(-g('tail', 0)); w = g('wing', (0, 0, 0))
        L['wL1'] = Rx(w[2]) @ Ry(-w[0]); L['wL2'] = Ry(-w[1]); L['wR1'] = Rx(w[2]) @ Ry(w[0]); L['wR2'] = Ry(w[1]); lg = g('leg', ((0, 0), (0, 0)))
        for k, q in zip('LR', lg): L['leg' + k] = L['body'].T @ Rx(q[0]); L['foot' + k] = Rx(-q[0] + q[1])
        L['fold'] = Ry(0); return A(*[quat(L.get(k, np.eye(3))) for k in s.n]), root
    clip = Quad.clip
def bird(name):
    R = Bird(name); hen = name == 'hen'; duck = name == 'duck'
    R.clip('idle', 3, lambda f: dict(root=(0, 0, .02 * S1(f) - .02), neck=(.03 * S1(f), 0), head=(.03 * S1(2 * f), .45 * math.tanh(2.5 * S1(f)), .12 * S1(f + .2)), tail=.10 * max(0, S1(3 * f)) ** 3))
    def lw(f): a, b = .55 * S1(f), .55 * S1(f + .5); return ((a, .5 * max(0, C1(f))), (b, .5 * max(0, C1(f + .5))))
    st = 1.0 if hen or duck else .9
    R.clip('walk', .55 if not name == 'bird' else .34, lambda f: dict(root=(.02 * S1(f), 0, .03 * abs(C1(f)) - .03), rol=(.14 if duck else .04) * S1(f), leg=lw(f), neck=((.16 * S1(2 * f) if hen else .03 * S1(2 * f)), 0), head=((-.16 * S1(2 * f) if hen else 0), 0, -(.10 if duck else 0) * S1(f)), tail=.05 * S1(2 * f), yaw=(.10 if duck else 0) * S1(f)), stride=st)
    pk = {'bird': (-1.05, -.9), 'hen': (-1.35, -1.0), 'duck': (-1.2, -.6)}[name]
    def peck(f): u = max(0, S1(2 * f)) ** .7; return dict(pit=-.42 * u, root=(0, 0, -.06 * u), neck=(pk[0] * u, 0), head=(pk[1] * u * .6, .25 * (1 - u) * S1(f), 0), jaw=.25 * max(0, S1(8 * f)) * u, tail=-.25 * u)
    R.clip('eat', 1.8, peck)
    am = {'bird': 1.0, 'hen': .8, 'duck': .85}[name]
    R.clip('fly', {'bird': .20, 'duck': .30, 'hen': .24}[name], lambda f: dict(root=(0, 0, -.16 * S1(f)), pit=.10, wing=(am * S1(f) + .10, .55 * am * S1(f - .16), .18 * C1(f)), leg=((-1.15, .9), (-1.15, .9)), neck=(-.15 if duck else 0, 0), head=(.05, 0, 0), tail=.05 * S1(f)))
    R.clip('glide', 2, lambda f: dict(root=(0, 0, .03 * S1(f)), wing=(.16 + .03 * S1(f), .06 * S1(f + .2), 0), rol=.05 * S1(f), leg=((-1.15, .9), (-1.15, .9)), neck=(-.15 if duck else 0, 0), head=(0, .15 * S1(f), 0)))
    if duck: R.clip('swim', 1.4, lambda f: dict(root=(0, 0, .02 * S1(f)), rol=.03 * S1(f), pit=.02 * S1(f + .2), leg=((.7 * S1(f), .4), (.7 * S1(f + .5), .4)), neck=(.05 * S1(f), 0), head=(-.04 * S1(f), .12 * S1(f * 1), 0), tail=.06 * S1(2 * f)), stride=1.6)
    return R
def out(R):
    d = {}; 
    for k, (q, r, dur, st, lp) in R.C.items(): d[k] = q; d[k + '_r'] = r; d[k + '_m'] = A(dur, st, lp)
    np.savez(f'o/{R.name}_clips.npz', **d); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f'o/{R.name}.blend')); ao = bpy.data.objects['rig']; S = bpy.context.scene; S.render.fps = FPS; act(ao)
    for pb in ao.pose.bones: pb.rotation_mode = 'QUATERNION'
    ao.animation_data_create(); B = [ao.data.bones[n].matrix_local.to_3x3() for n in R.n]
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    for k, (q, r, *_) in R.C.items():
        ac = bpy.data.actions.new(k); ac.use_fake_user = True; ao.animation_data.action = ac
        for f in range(0, len(q), 2 if len(q) > 16 else 1):
            for j, n in enumerate(R.n):
                pb = ao.pose.bones[n]; pb.rotation_quaternion = (B[j].inverted() @ Quaternion(q[f][j]).to_matrix() @ B[j]).to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=f + 1)
                if j == 0: pb.location = B[j].inverted() @ Vector(r[f]); pb.keyframe_insert('location', frame=f + 1)
    S.frame_end = 97; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'o/{R.name}.blend'), compress=True); print(R.name, {k: (len(v[0]), round(v[3], 2)) for k, v in R.C.items()})
if __name__ == '__main__':
    for n in sys.argv[1:]: out(bird(n) if n in ('bird', 'duck', 'hen') else quad(n, n))
