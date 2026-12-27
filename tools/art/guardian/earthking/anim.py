# ท่าทั้ง 7 ของราชาธรณี: น้ำหนักมาก สะโพกนำ อกตาม แขน กำปั้น · เท้า/กำปั้นยันพื้นด้วย IK · ของห้อยตามทีหลัง
# python anim.py = เปิด earthking.blend สร้างท่าใหม่แล้วบันทึก (build.py เรียก build(ob) ให้อยู่แล้ว)
import os, math, numpy as np, bpy
from mathutils import Matrix, Quaternion, Vector
import sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + '/..']
from gkit import Rig, K, rv, TAU, A, FPS
HD = os.path.dirname(os.path.abspath(__file__)); TH = 8 / 30      # เวลากำปั้นถึงพื้นใน slam
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
MX = A(-1, 1, 1)
def rot(bend=0, side=0, twist=0): return rv((0, 0, twist)) @ rv((-bend, 0, 0)) @ rv((0, side, 0))      # bend + = ก้ม · twist + = ไหล่ขวาไปหน้า
def qm(M): return Matrix(np.asarray(M).tolist()).to_quaternion()
def mq(q): return np.array(q.to_matrix())
def slerp(a, b, k): return mq(qm(a).slerp(qm(b), k))
def part(M, k, cap=999.):      # หมุนบางส่วน
    ax, an = qm(M).to_axis_angle(); an = (an + math.pi) % TAU - math.pi; an = max(-math.radians(cap), min(math.radians(cap), an * k)); return np.array(Matrix.Rotation(an, 3, ax))
def frame(d, pole):
    d = d / np.linalg.norm(d); p = pole - d * (pole @ d); p /= np.linalg.norm(p); return np.stack([d, p, np.cross(d, p)], 1)
# ---------- ท่าตั้งต้น (idle เฟรมแรก) · ค่าแขนซ้ายเขียนแบบข้างขวาแล้วกลับด้านให้ ----------
P0 = dict(rp=(.035, 0, -.075), hips=(0, 0, 0), sp=(3, -1.5, 3), hd=(3, 0, -4), jaw=0.,
          hcR=(.03, .13, .04), hcL=(.0, .03, .0), hwR=(1.2, .6, 1.2), hwL=(1.2, .5, 1.2), mR=0., mL=0., pqR=0., pqL=0.,
          poR=(.55, -1, .1), poL=(.55, -1, .1), wrR=(4, 0, 0), wrL=(0, 0, 0), poG=(28, 0, 0), clR=(0, 0, 0), clL=(0, 2, 0), cuR=5., cuL=3.,
          fR=(0, 0, 0), fL=(0, 0, 0), ftR=(0, 0), ftL=(0, 0))
P0 = {k: np.asarray(v, float) for k, v in P0.items()}
def P(base=P0, **kw): d = dict(base); d.update({k: np.asarray(v, float) for k, v in kw.items()}); return d
def keys(T, start, end, *mid):      # เส้นโค้งนุ่มผ่านคีย์ (ค่าที่ไม่บอกในคีย์กลางจะไม่ถูกตรึง)
    tr = {k: [(0, start[k])] for k in P0}
    for t, d in mid:
        for k, v in d.items(): tr[k].append((t, np.asarray(v, float)))
    for k in P0: tr[k].append((T, end[k]))
    return lambda t: {k: K(t, *tr[k]) for k in P0}
def idle_p(u):
    w = lambda lag=0.: math.sin(TAU * (u - lag)) - math.sin(-TAU * lag); c = (1 - math.cos(TAU * u)) / 2; d = dict(P0)
    d['rp'] = P0['rp'] + A(-.075 * c, .012 * w(.05), -.028 * w()); d['hips'] = A(0, 1.2 * c, -1.5 * c); d['sp'] = P0['sp'] + A(-3.2 * w(.08), 2.6 * c, -5 * c)
    d['hd'] = P0['hd'] + A(2.5 * w(.2), 0, 15 * math.sin(TAU * u) * (.6 + .4 * c)); d['clR'] = P0['clR'] + A(0, -5 * w(.1), 4 * w(.2)); d['clL'] = P0['clL'] + A(0, -5 * w(.18), 4 * w(.3))
    d['hcR'] = P0['hcR'] + A(.02 * w(.2), .05 * w(.25), .02 * w(.25)); d['hcL'] = P0['hcL'] + A(.02 * w(.3), .04 * w(.35), .02 * w(.35)); d['cuR'] = P0['cuR'] + 11 * sm(.15, .5, u) * (1 - sm(.65, .95, u)); d['cuL'] = P0['cuL'] + 10 * sm(.35, .7, u) * (1 - sm(.8, 1., u)); return d
class Body:
    def __init__(s, ob):
        s.R = R = Rig(ob); H = R.H; me = next(o for o in ob.children if o.name.endswith('_h')); g = {x.index: x.name for x in me.vertex_groups}
        V = np.array([v.co[:] for v in me.data.vertices]); dom = [g[max(v.groups, key=lambda q: q.weight).group] for v in me.data.vertices]
        s.hv = {sd: {f'{b}.{sd}': V[[d == f'{b}.{sd}' for d in dom]] - H[f'{b}.{sd}'] for b in ['wrist'] + [f'{f}{i}' for f in ('index', 'mid', 'ring') for i in (1, 2, 3)] + ['thumb1', 'thumb2']} for sd in 'RL'}
        s.ax = {}
        for sd in 'RL':
            u = R.T[f'wrist.{sd}'] - H[f'wrist.{sd}']; u /= np.linalg.norm(u); sv = H[f'index1.{sd}'] - H[f'ring1.{sd}']; sv = sv - u * (sv @ u); sv /= np.linalg.norm(sv); p = np.cross(sv, u) if sd == 'R' else np.cross(u, sv); s.ax[sd] = (u, sv, p / np.linalg.norm(p))
    def palmdown(s, sd):      # ฝ่ามือคว่ำกับพื้น นิ้วชี้ไปหน้า
        u, sv, p = s.ax[sd]; return frame(A(0, 1, -.12), A(0, 0, -1)) @ frame(u, p).T
    def ik(s, L, up, lo, end, target, pole, restpole, loc, soft=.06):
        R = s.R; G, X = R.fk(L, loc); a, b, e = R.H[up], R.H[lo], R.H[end]; l1, l2 = np.linalg.norm(b - a), np.linalg.norm(e - b); S = X[up]; u = target - S; d = np.linalg.norm(u); u = u / d; full = l1 + l2
        k = full - soft * 2
        if d > k: d = k + soft * 1.9 * (1 - math.exp(-(d - k) / (soft * 1.9)))
        d = max(d, abs(l1 - l2) + .12); ca = max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))); v = pole - u * (pole @ u); v /= np.linalg.norm(v); E = S + u * ca * l1 + v * math.sqrt(1 - ca * ca) * l1; W = S + u * d
        nn = np.cross(u, v); n0 = np.cross((e - a) / np.linalg.norm(e - a), restpole); Gu = frame(E - S, nn) @ frame(b - a, n0).T; Gl = frame(W - E, nn) @ frame(e - b, n0).T;      # ใช้แนวตั้งฉากระนาบงอ ไม่พลิก
        L[up] = G[R.P[up]].T @ Gu; L[lo] = Gu.T @ Gl; return Gl, E, S
    # ---------- พารามิเตอร์ท่า → มุมกระดูก ----------
    def solve(s, p):
        R = s.R; H = R.H; L = {}; loc = p['rp'].copy(); crouch = max(0, -loc[2]); bh, sh_, th = p['hips']; bend, side, tw = p['sp']
        L['hips'] = rot(bh, sh_, th)
        for n in ('spine1', 'spine2', 'spine3', 'chest'): L[n] = rot(bend / 4, side / 4, tw / 4)
        hp_, hroll, hyaw = p['hd']; L['neck'] = rot(hp_ * .4, hroll * .4, hyaw * .4); L['head'] = rot(hp_ * .6, hroll * .6, hyaw * .6); L['jaw'] = rv((-p['jaw'], 0, 0))
        for sd, g in (('R', 1), ('L', -1)):
            M = A(g, 1, 1); n = lambda q: f'{q}.{sd}'; mr = lambda v: A(v[0], v[1] * g, v[2] * g)
            f = p['f' + sd] * M; pitch, yaw = p['ft' + sd]; foot = H[n('foot')] + f; Gl, _, _ = s.ik(L, n('thigh'), n('shin'), n('foot'), foot, A(.32 * g, 1, .9), A(0, 1, 0), loc, .11); L[n('foot')] = Gl.T @ rv((-pitch, 0, 0)) @ rv((0, 0, yaw * g))
            L[n('clavicle')] = rv(mr(p['cl' + sd])); G, X = R.fk(L, loc)
            hc = p['hc' + sd] * M; cw = X['chest'] + G['chest'] @ (H[n('wrist')] + hc - H['chest']); m = float(p['m' + sd]); pq = float(p['pq' + sd]); tgt = cw * (1 - m) + p['hw' + sd] * M * m
            sv = s.ax[sd][1]; u_, _, pv = s.ax[sd]; curl = np.cross(u_, pv); curl /= np.linalg.norm(curl); cu = float(p['cu' + sd])
            for fn in ('index', 'mid', 'ring'):
                for i, k in enumerate((.45, .8, .9)): L[n(f'{fn}{i + 1}')] = rv(curl * cu * k)
            L[n('thumb1')] = rv(curl * cu * .25); L[n('thumb2')] = rv(curl * cu * .4)
            V = s.hv[sd]; pts = [V[n('wrist')]]      # รูปมือหลังงอนิ้วแล้ว (พิกัดข้อมือ) ใช้วางกำปั้นให้แตะพื้นพอดี
            for fn, cnt in (('index', 3), ('mid', 3), ('ring', 3), ('thumb', 2)):
                G_, pos, prev = np.eye(3), H[n(fn + '1')] - H[n('wrist')], None
                for q in range(cnt):
                    bn = n(f'{fn}{q + 1}')
                    if prev: pos = pos + G_ @ (H[bn] - H[prev])
                    G_ = G_ @ L[bn]; prev = bn; pts.append(V[bn] @ G_.T + pos)
            pts = np.concatenate(pts)
            Gp = rv(mr(p['poG'])) ; pole = p['po' + sd] * M; wr = rv(mr(p['wr' + sd]))
            for it in range(2):      # รอบแรกหาทิศแขน รอบสองตั้งความสูงกำปั้นจากทิศมือจริง
                Gl, E, S = s.ik(L, n('shoulder'), n('elbow'), n('wrist'), tgt, pole, A(0, -1, 0), loc); Gh = slerp(Gl @ wr, Gp, pq) if pq > 0 else Gl @ wr
                zmin = -(pts @ Gh.T)[:, 2].min(); z = tgt[2]
                if pq > 0: z = z * (1 - pq) + zmin * pq
                dz = z - zmin; kk = .06
                if dz < kk: z = zmin + (0 if dz < -kk else (dz + kk) ** 2 / (4 * kk))
                tgt = A(tgt[0], tgt[1], z)
            Gl, E, S = s.ik(L, n('shoulder'), n('elbow'), n('wrist'), tgt, pole, A(0, -1, 0), loc); Gh = slerp(Gl @ wr, Gp, pq) if pq > 0 else Gl @ wr
            # แบ่งการบิดข้อมือครึ่งหนึ่งให้ท่อนแขนล่าง
            rel = Gl.T @ Gh; q = qm(rel); q.negate() if q.w < 0 else None; a = H[n('wrist')] - H[n('elbow')]; a /= np.linalg.norm(a); pr = A(q.x, q.y, q.z) @ a; tq = Quaternion((q.w, *(a * pr))); tq.normalize(); htw = mq(Quaternion().slerp(tq, .5)); L[n('twist')] = htw; L[n('wrist')] = htw.T @ rel
            # เกราะไหล่ตามแขนราว 40%
            G, X = R.fk(L, loc); d0 = H[n('elbow')] - H[n('shoulder')]; d1 = G[n('clavicle')].T @ (X[n('elbow')] - X[n('shoulder')]); d0 = d0 / np.linalg.norm(d0); d1 = d1 / np.linalg.norm(d1); L[n('pauldron')] = part(mq(Vector(d0).rotation_difference(Vector(d1))), .34, 40)
        # ของห้อยตามท่า
        total = bh + bend; hpitch = total + hp_; hb = max(hpitch, 0) + .15 * min(hpitch, 0); lift = max(0, float(p['fR'][2]), float(p['fL'][2]))
        L['beard1'] = rv((.38 * hb, 0, 0)); L['beard2'] = rv((.22 * hb, 0, 0)); L['beard3'] = rv((.12 * hb, 0, 0))
        for sd in 'RL': L[f'beardS1.{sd}'] = rv((.3 * hb, 0, 0)); L[f'beardS2.{sd}'] = rv((.2 * hb, 0, 0)); L[f'hair.{sd}'] = rv((.3 * hb, 0, 0))
        L['chain1'] = rv((.25 * max(total, 0), 0, 0)); L['chain2'] = rv((.35 * max(total, 0), 0, 0))
        back = min(72, .55 * max(total, 0) + 62 * min(crouch, .8) + 30 * min(lift, .5) - bh); L['blade1'] = rv((-back, 0, 0)); L['blade2'] = rv((-back * .25, 0, 0))
        fr = min(75, 42 * min(crouch, 1.) + 70 * lift + max(bh, 0)); L['front1'] = rv((fr, 0, 0)); L['front2'] = rv((fr * .35, 0, 0))
        return L, loc
    # ---------- ทั้งท่า: ท่าหลัก + แกว่งตามหลังแบบสปริง ----------
    def action(s, name, T, fn, loop=False, over=None):
        R = s.R; n = round(T * FPS); ts = [i / FPS for i in range(n + (0 if loop else 1))]; F = [s.solve(fn(t)) for t in ts]
        if over: F = [(over(t, L), loc) for t, (L, loc) in zip(ts, F)]
        J = np.array([R.fk(L, loc)[1]['neck'] for L, loc in F]); Gc = [R.fk(L, loc)[0]['chest'] for L, loc in F]; pit = np.array([math.degrees(math.atan2(G[1, 2], G[2, 2])) for G in Gc]); m = len(F)
        def d2(x):
            if loop: return (np.roll(x, -1) - 2 * x + np.roll(x, 1)) * FPS * FPS
            y = np.r_[x[:1], x, x[-1:]]; return (y[2:] - 2 * y[1:-1] + y[:-2]) * FPS * FPS
        az = np.clip(d2(J[:, 2]) + .4 * d2(J[:, 1]), -14, 14); inp = -1.0 * az + .012 * np.clip(d2(pit), -600, 600)
        y = v = 0.; Y = np.zeros(m); w = TAU * 1.7; z = .32
        for c in range(3 if loop else 1):
            for i in range(m):
                for _ in range(4): v += (-w * w * y - 2 * z * w * v + w * w * .55 * inp[i]) / (FPS * 4); y += v / (FPS * 4)
                Y[i] = y
        Y = 9 * np.tanh(Y / 9)
        if loop: Y = Y - Y[0]
        else: Y = Y * np.array([sm(0, .2, t) * (1 - sm(T - .25, T, t)) for t in ts])
        at = lambda i, lag: Y[(i - lag) % m] if loop else Y[max(0, i - lag)] * (1 if i < m - 1 else 0)
        lags = dict(halo=(1, .12), beard1=(1, .6), beard2=(2, .8), beard3=(3, 1.0), chain1=(2, .5), chain2=(3, .8), blade1=(3, -.8), blade2=(4, -.6), front1=(2, .7), front2=(3, .8))
        for sd in 'RL': lags.update({f'pauldron.{sd}': (2, .25), f'beardS1.{sd}': (2, .5), f'beardS2.{sd}': (3, .7), f'hair.{sd}': (3, .5)})
        frames = []
        for i, (L, loc) in enumerate(F):
            L = dict(L)
            for b, (lag, g) in lags.items():
                lag += b.endswith('.L'); a = (at(i, lag) - (at(0, lag) if loop else 0)) * g
                L[b] = L.get(b, np.eye(3)) @ rv((a, 0, 0))
            frames.append((L, loc))
        R.action(name, T, lambda t, u: frames[int(round(t * FPS)) % len(frames)], loop)
def poses():
    idle0 = idle_p(0)
    # ยกหมัดขวาสูงข้ามไหล่ บิดลำตัว ถ่ายน้ำหนักขาหลัง
    wind = P(idle0, rp=(.15, -.17, -.20), hips=(-2, 0, -8), sp=(-6, 7, -24), hd=(12, -4, 24), jaw=7, hcR=(.14, .34, 1.76), poR=(.6, -.3, -1), clR=(0, -18, -10), wrR=(12, 0, 0), cuR=14,
             hcL=(-.12, .66, .50), poL=(.8, -.8, -.5), clL=(0, -4, 8), cuL=10, hwR=(1.12, -.58, 3.15), hwL=(1.0, .7, 1.8))
    hit = dict(rp=(.20, .24, -.74), hips=(17, -3, 6), sp=(37, -7, 20), hd=(-30, 4, -18), jaw=22, hwR=(.60, 1.46, .4), mR=1, pqR=1, poR=(1, -.5, .45), clR=(0, 15, 20), cuR=18,
               hcL=(.28, -.42, .42), poL=(.9, -.7, .5), clL=(0, -10, -10), cuL=16)
    slam_end = P(wind, **{**hit, 'rp': (.20, .22, -.73), 'sp': (35, -6, 20), 'hd': (-27, 3, -17), 'jaw': 8, 'hcL': (.24, -.36, .36)})
    up = P(rp=(.0, -.04, .0), hips=(-2, 0, 0), sp=(-11, -2, 4), hd=(-20, 2, -5), jaw=10, hcR=(.08, .44, 1.74), hcL=(.10, .34, 1.58), poR=(1, -.5, -.6), poL=(1, -.55, -.5), clR=(0, -20, 0), clL=(0, -16, 0), wrR=(40, 0, 0), wrL=(36, 0, 0), cuR=10, cuL=8)
    return idle0, wind, hit, slam_end, up
def build(ob):
    b = Body(ob); idle0, wind, hit, slam_end, up = poses()
    b.action('idle', 4.0, lambda t: idle_p(t / 4.0), True)
    b.action('windup', 1.2, keys(1.2, idle0, wind,
        (.30, dict(rp=(.02, .03, -.22), sp=(10, 0, 6), hcR=(.14, .26, .10), hd=(8, 0, 0))),
        (.68, dict(hcR=(.38, .40, .98), rp=(.12, -.12, -.17), sp=(-3, 6, -17), poR=(.7, -.6, -.8))),
        (1.0, dict(hcR=(.15, .32, 1.82), sp=(-7, 7, -26), rp=(.16, -.18, -.19)))))
    sk = keys(1.0, wind, slam_end,
        (.10, dict(rp=(.155, -.12, -.38), sp=(-5, 5, -18), hd=(8, -2, 20))),
        (.18, dict(rp=(.175, .06, -.53), sp=(12, -2, 2))),
        (TH, hit),
        (.36, dict(rp=(.20, .25, -.80), sp=(40, -7, 21), hd=(-22, 4, -18), mR=1, pqR=1, hwR=(.60, 1.46, .4), hcL=(.34, -.50, .48))),
        (.46, dict(rp=(.215, .23, -.70), sp=(33, -6, 20))), (.55, dict(rp=(.19, .225, -.75), sp=(36, -6, 20))), (.66, dict(rp=(.202, .22, -.725), sp=(35, -6, 20), mR=1, pqR=1, hwR=(.60, 1.46, .4))))
    A0, A1 = b.solve(wind)[0], b.solve(sk(TH))[0]; PR = (0, .02, .08, .20, .38, .59, .79, .94, 1.0)      # แขนชก: ไล่มุมข้อต่อโดยตรง เร่งแล้วกระแทก ไม่พลิก
    arm = [k for k in A0 if k.endswith('.R') and k.startswith(('shoulder', 'elbow', 'twist', 'wrist', 'pauldron', 'index', 'mid', 'ring', 'thumb'))]
    def over(t, L):
        i = int(round(t * FPS))
        if i < 8:
            for k in arm: L[k] = slerp(A0[k], A1[k], PR[i])
        return L
    b.action('slam', 1.0, sk, over=over)
    b.action('stand', 1.4, keys(1.4, slam_end, idle0,
        (.28, dict(rp=(.18, .20, -.78), sp=(36, -5, 16), mR=1, pqR=1, hwR=(.60, 1.46, .4), hd=(-18, 2, -10), poR=(1, -.5, .45))),
        (.60, dict(rp=(.06, .08, -.40), hips=(8, 0, 2), sp=(18, -2, 8), mR=.55, pqR=.3, hwR=(.78, 1.15, .85), hcR=(.05, .42, .30), hcL=(.06, .10, .10))),
        (.98, dict(rp=(.01, -.03, .0), hips=(-1, 0, 0), sp=(-9, 0, -2), hd=(-19, 0, -3), mR=0, pqR=0, clR=(0, -8, -8), clL=(0, -6, -8), hcR=(.12, .12, .16), hcL=(.10, .06, .12), cuR=18, cuL=16, jaw=14)),
        (1.18, dict(rp=(.04, .0, -.10), sp=(5, -1.5, 3), hd=(-6, 0, -4)))))
    b.action('lift', 1.6, keys(1.6, idle0, up,
        (.20, dict(rp=(-.02, -.02, -.12), sp=(2, 0, 0), hcR=(.10, -.02, .0))),
        (.52, dict(rp=(-.03, .08, -.54), hips=(11, 0, 0), sp=(30, 2, 4), hd=(2, 0, 2), mR=1, mL=1, hwR=(1.12, 1.02, .72), hwL=(1.16, .92, .80), wrR=(36, 0, 0), wrL=(34, 0, 0), cuR=0, cuL=0, clR=(0, 8, 10), clL=(0, 8, 10))),
        (.78, dict(rp=(.04, .02, -.40), sp=(16, 1, 3), mR=1, mL=1, hwR=(1.30, 1.02, 1.45), hwL=(1.32, .96, 1.38), cuR=12, cuL=10, poR=(1, -.5, -.1), poL=(1, -.5, -.1))),
        (1.02, dict(mR=.2, mL=.3, rp=(.02, -.03, -.08), sp=(-5, -1, 4), hcR=(.26, .60, 1.10), hcL=(.26, .50, .92), hwR=(1.42, .9, 2.7), hwL=(1.42, .8, 2.55))),
        (1.24, dict(mR=0, mL=0, rp=(.0, -.05, .025), sp=(-13, -2, 4), hd=(-23, 2, -5), hcR=(.08, .44, 1.86), hcL=(.10, .34, 1.70), clR=(0, -23, 0), clL=(0, -19, 0)))))
    b.action('stomp', 1.2, keys(1.2, idle0, idle0,
        (.18, dict(rp=(-.17, -.01, -.20), sp=(8, -5, 0), hd=(8, 0, 4), hcR=(.05, .18, .05), hcL=(.04, -.02, .0))),
        (.36, dict(rp=(-.20, -.04, -.02), hips=(-4, -5, 0), sp=(-7, -8, -7), fR=(.08, .16, .70), ftR=(-14, 6), hd=(6, 3, 6), hcR=(.26, .06, .46), hcL=(.30, .12, .36), cuR=14, cuL=14, poR=(1, -.8, .1), fL=(0, 0, 0))),
        (.40, dict(fR=(.09, .18, .66), rp=(-.19, -.03, -.02))),
        (.50, dict(fR=(.07, .13, .40))),
        (.56, dict(fR=(.06, .10, .14))),
        (.63, dict(fR=(.05, .08, .0), ftR=(0, 6), rp=(.02, .02, -.27), sp=(8, 1, 2))),
        (.74, dict(rp=(.09, .05, -.40), hips=(7, 4, 0), sp=(18, 4, 5), hd=(10, -3, -6), jaw=16, hcR=(.20, .16, -.08), hcL=(.24, .06, -.02), fR=(.05, .08, .0), ftR=(0, 6))),
        (.94, dict(rp=(.05, .01, -.08), sp=(0, -1, 3), fR=(.03, .05, .0), jaw=3))))
    rise0 = P(rp=(0, -.12, -3.02), hips=(0, 0, 0), sp=(14, 0, 0), hd=(-14, 0, 0), mR=1, mL=1, hwR=(1.12, .66, .3), hwL=(1.22, .50, .3), pqR=1, pqL=1, poG=(52, 0, 0), poR=(1, -.3, .3), poL=(1, -.3, .3), cuR=-8, cuL=-8, fR=(0, 0, -3.0), fL=(0, 0, -3.0), clR=(0, -14, 0), clL=(0, -14, 0))
    b.action('rise', 2.0, keys(2.0, rise0, idle0,
        (.28, dict(rp=(.02, -.12, -2.92), sp=(17, 3, 3), mR=1, mL=1, pqR=1, pqL=1, hwR=(1.12, .66, .3), hwL=(1.22, .50, .3))),
        (.68, dict(rp=(.08, -.05, -2.05), sp=(30, 5, 8), hd=(-24, -3, -6), mR=1, mL=1, pqR=1, pqL=1, hwR=(1.12, .72, .3), hwL=(1.22, .56, .3), fR=(0, 0, -2.1), fL=(0, 0, -2.6), clR=(0, 6, 6), clL=(0, 6, 6))),
        (1.00, dict(rp=(-.08, .08, -1.18), sp=(34, -4, -6), hips=(10, 0, 0), mR=1, mL=1, pqR=1, pqL=.8, hwR=(1.14, .80, .3), hwL=(1.24, .70, .5), fR=(.02, .12, -.72), fL=(0, 0, -1.5), cuR=2, cuL=4)),
        (1.24, dict(fR=(0, 0, 0), mL=.52, pqL=.35)),
        (1.34, dict(rp=(.07, .06, -.66), sp=(24, 3, 6), hips=(7, 0, 0), mR=.2, pqR=.1, mL=.14, pqL=.04, fL=(.02, .16, .08), hcR=(.08, .30, .16), hcL=(.10, .24, .20), hd=(-4, 0, 4), poG=(28, 0, 0), poR=(.7, -1, .1), poL=(.7, -1, .1))),
        (1.52, dict(fL=(0, 0, 0), mR=0, pqR=0, rp=(.01, 0, -.22), sp=(4, 0, 4))),
        (1.70, dict(rp=(.01, -.03, .01), sp=(-10, -1, 2), hd=(-18, 0, -2), jaw=20, hcR=(.20, .10, .20), hcL=(.18, .06, .16), cuR=18, cuL=18, clR=(0, -6, -10), clL=(0, -6, -10), fR=(0, 0, 0))),
        (1.85, dict(rp=(.03, 0, -.09), sp=(2, -1.5, 3), hd=(-4, 0, -4), jaw=6, fR=(0, 0, 0), fL=(0, 0, 0)))))
    ob.animation_data.action = bpy.data.actions['idle']; ob.animation_data.action_slot = bpy.data.actions['idle'].slots[0]; bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 121
if __name__ == '__main__':
    import sys
    bpy.ops.wm.open_mainfile(filepath=HD + '/earthking.blend'); ob = bpy.data.objects['rig']
    if ob.animation_data: ob.animation_data.action = None
    for pb in ob.pose.bones: pb.matrix_basis.identity()
    build(ob); bpy.context.scene.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=HD + '/earthking.blend', compress=True); print('saved', os.path.getsize(HD + '/earthking.blend') // 1024, 'KB')
