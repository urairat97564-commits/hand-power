# ท่าทั้ง 6 ของเทพสายฟ้า: ค้อนหนักมาก ตัวนำ ค้อนตามหลัง สะโพกเข่าขับ · กำหนดค้อน (จุดจับ ทิศด้าม หน้าตี) แล้วคิดแขนด้วย IK
# python anim.py = เปิด thundergod.blend สร้างท่าใหม่แล้วบันทึก (build.py เรียก build(rig) ให้อยู่แล้ว)
import os, sys, math, numpy as np, bpy
from mathutils import Matrix, Quaternion, Vector
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from gkit import Rig, K, rv, TAU, A, FPS
import body as B, rig as RG
from body import nrm, rot
from hammer import GRIP_R, GRIP_L
MX = A(-1, 1, 1); TH = 8 / 30      # เวลาค้อนถึงพื้นใน slam
ARM = lambda sd: [f'{b}.{sd}' for b in ('shoulder', 'elbow', 'twist', 'wrist', 'pauldron')]
def sm(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def body_rot(bend=0, side=0, twist=0): return rv((0, 0, twist)) @ rv((-bend, 0, 0)) @ rv((0, side, 0))      # bend + = ก้ม · twist + = ไหล่ขวาไปหน้า
def qm(M): return Matrix(np.asarray(M).tolist()).to_quaternion()
def mq(q): return np.array(q.to_matrix())
def slerp(a, b, k): return mq(qm(a).slerp(qm(b), k))
def part(M, k, cap=999.):
    ax, an = qm(M).to_axis_angle(); an = (an + math.pi) % TAU - math.pi; an = max(-math.radians(cap), min(math.radians(cap), an * k)); return np.array(Matrix.Rotation(an, 3, ax))
def frame(d, p):
    d = nrm(d); p = nrm(p - d * (p @ d)); return np.stack([d, p, np.cross(d, p)], 1)
A_ = B.FIST_AXIS; E1 = nrm((B.WRI - B.GRIP) - A_ * ((B.WRI - B.GRIP) @ A_)); X0 = nrm(A(1, 0, 0) - A_ * A_[0])
# ---------- ค่าท่า · idle เฟรมแรกคือท่าตั้งต้นของทุกท่า ----------
P0 = dict(rp=(0, 0, -.09), yaw=0., hips=(2, 0, 0), sp=(4, -2, 4), hd=(3, 0, -3), jaw=0.,
          P=(.28, .60, 1.36), D=(.90, .30, .26), Q=(.20, -.90, .30), N=(-.20, .97, -.10), gap=GRIP_L - GRIP_R,
          poR=(1, -.45, -.55), poL=(-1, -.45, -.55), clR=(0, -4, 10), clL=(0, 4, -10),
          mL=1., LQ=(-.55, -.65, .50), psi=0., psiw=0., lw=(-1.10, .10, 1.15), lr=(0, 0, 0), lc=0.,
          fR=(.01, -.09, 0), fL=(-.01, .13, 0), phR=0., phL=0., ptR=0., ptL=0.)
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
    d['rp'] = P0['rp'] + A(.035 * w(), 0, -.022 * c); d['hips'] = P0['hips'] + A(0, 1.5 * w(), 1.5 * w(.1)); d['sp'] = P0['sp'] + A(-2.5 * w(.1), -1.5 * w(.05), 2.5 * w(.15))
    d['hd'] = P0['hd'] + A(2.5 * w(.2), 0, 9 * math.sin(TAU * u) * c); d['P'] = P0['P'] + A(.02 * w(.2), .015 * w(.22), .045 * w(.22)); d['D'] = P0['D'] + A(0, .02 * w(.3), .06 * w(.32))
    d['clR'] = P0['clR'] + A(0, -3 * w(.15), 0); d['clL'] = P0['clL'] + A(0, 3 * w(.18), 0); d['jaw'] = P0['jaw'] + 2 * c; return d
SK = (.4, 11)      # ผ้าข้างตามขาไปข้างหน้า และกางออกอีกนิด กันจมต้นขา
class Body:
    def __init__(s, ob):
        s.R = Rig(ob); s.grip = RG.grip_left()
    def ik(s, L, up, lo, end, target, pole, restpole, loc, soft=.025):
        R = s.R; G, X = R.fk(L, loc); a, b, e = R.H[up], R.H[lo], R.H[end]; l1, l2 = np.linalg.norm(b - a), np.linalg.norm(e - b); S = X[up]; u = target - S; d = np.linalg.norm(u); u = u / d; k = l1 + l2 - soft * 2
        if d > k: d = k + soft * 1.9 * (1 - math.exp(-(d - k) / (soft * 1.9)))
        d = max(d, abs(l1 - l2) + .16); ca = max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))); v = nrm(pole - u * (pole @ u)); E = S + u * ca * l1 + v * math.sqrt(1 - ca * ca) * l1; W = S + u * d
        nn = np.cross(u, v); n0 = np.cross(nrm(e - a), restpole); Gu = frame(E - S, nn) @ frame(b - a, n0).T; Gl = frame(W - E, nn) @ frame(e - b, n0).T      # ใช้แนวตั้งฉากระนาบงอ ไม่พลิก
        L[up] = G[R.P[up]].T @ Gu; L[lo] = Gu.T @ Gl; return Gl
    def arm(s, L, loc, sd, W, Gh, pole):      # IK แขน + กระดูกบิดรับส่วนหนึ่งของการหมุนข้อมือ
        H = s.R.H; Gl = s.ik(L, f'shoulder.{sd}', f'elbow.{sd}', f'wrist.{sd}', W, pole, A(0, -1, 0), loc)
        rel = Gl.T @ Gh; q = qm(rel); q.negate() if q.w < 0 else None; a = nrm(H[f'wrist.{sd}'] - H[f'elbow.{sd}']); pr = A(q.x, q.y, q.z) @ a; an = 2 * math.atan2(pr, q.w); an = (an + math.pi) % TAU - math.pi; tw = rot(a, .7 * math.sin(an)); L[f'twist.{sd}'] = tw; L[f'wrist.{sd}'] = tw.T @ rel
    def pauld(s, L, loc, sd):      # เกราะไหล่ตามแขนเล็กน้อย
        G, X = s.R.fk(L, loc); d0 = nrm(s.R.H[f'elbow.{sd}'] - s.R.H[f'shoulder.{sd}']); d1 = nrm(G[f'clavicle.{sd}'].T @ (X[f'elbow.{sd}'] - X[f'shoulder.{sd}'])); L[f'pauldron.{sd}'] = part(mq(Vector(d0).rotation_difference(Vector(d1))), .16, 17)
    # ---------- ค่าท่า → มุมกระดูก ----------
    def solve(s, p):
        R = s.R; H = R.H; L = {}; loc = p['rp'].copy(); yaw = float(p['yaw']); Y = rv((0, 0, yaw)); bh, sh_, th = p['hips']; bend, side, tw = p['sp']
        L['root'] = Y; loc = Y @ loc; L['hips'] = body_rot(bh, sh_, th)
        for n in ('spine1', 'spine2', 'chest'): L[n] = body_rot(bend / 3, side / 3, tw / 3)
        hp_, hroll, hyaw = p['hd']; L['neck'] = body_rot(hp_ * .45, hroll * .45, hyaw * .45); L['head'] = body_rot(hp_ * .55, hroll * .55, hyaw * .55); L['jaw'] = rv((-float(p['jaw']), 0, 0))
        for sd, g in (('R', 1), ('L', -1)):
            ph = float(p['ph' + sd]); Rf = rv((0, 0, ph)); foot = Rf @ (H[f'foot.{sd}'] + p['f' + sd]); Gl = s.ik(L, f'thigh.{sd}', f'shin.{sd}', f'foot.{sd}', foot, Rf @ A(.22 * g, 1, 0), A(0, 1, 0), loc, .03)
            L[f'foot.{sd}'] = Gl.T @ Rf @ rv((-float(p['pt' + sd]), 0, 0)); L[f'clavicle.{sd}'] = rv(p['cl' + sd])
        # แขนขวา: ค้อนกำหนดมือ
        D = Y @ nrm(p['D']); Q = Y @ p['Q']; Gw = frame(D, Q) @ frame(A_, E1).T; Pt = Y @ p['P']; s.arm(L, loc, 'R', Pt - Gw @ (B.GRIP - B.WRI), Gw, Y @ p['poR'])
        G, X = R.fk(L, loc); Ga = G['wrist.R']; D = Ga @ A_; Pg = X['wrist.R'] + Ga @ (B.GRIP - B.WRI)
        N = Y @ p['N']; N = N - D * (N @ D); N = nrm(N) if np.linalg.norm(N) > 1e-3 else Ga @ X0; Gh = frame(D, N) @ frame(A_, X0).T; L['weapon'] = Ga.T @ Gh      # หมุนรอบแกนด้ามเท่านั้น
        s.left(L, loc, p)
        for sd in 'RL': s.pauld(L, loc, sd)
        s.hang(L, loc, p); return L, loc
    def left(s, L, loc, p):      # แขนซ้าย: จับด้าม หรือปล่อยอิสระ
        R = s.R; H = R.H; Y = rv((0, 0, float(p['yaw']))); G, X = R.fk(L, loc); Ga = G['wrist.R']; D = Ga @ A_; Pg = X['wrist.R'] + Ga @ (B.GRIP - B.WRI)
        m = float(p['mL']); eL = E1 * MX; aL = A_
        GwL = frame(D, Y @ p['LQ']) @ frame(aL, eL).T
        w_ = float(p['psiw'])
        if w_ > 0: GwL = slerp(GwL, Ga @ rot(A_, float(p['psi'])), w_)      # มือซ้ายหมุนตามมือขวา (ไม่พลิกตอนฟาด)
        G, X = R.fk(L, loc); S_ = X['shoulder.L']; reach = np.linalg.norm(H['elbow.L'] - H['shoulder.L']) + np.linalg.norm(H['wrist.L'] - H['elbow.L']) - .07; g0 = float(p['gap'])      # เอื้อมไม่ถึงก็เลื่อนมือตามด้าม
        cost = lambda g: max(0, np.linalg.norm(Pg - D * g - GwL @ ((B.GRIP - B.WRI) * MX) - S_) - reach) + .05 * (g - g0) ** 2
        gaps = np.linspace(.20, .46, 53); c_ = np.array([cost(g) for g in gaps]); w_ = np.exp(-(c_ - c_.min()) / .004); gp = float((gaps * w_).sum() / w_.sum())
        WL = Pg - D * gp - GwL @ ((B.GRIP - B.WRI) * MX)
        if m < 1:
            free = Y @ p['lw']; WL = free * (1 - m) + WL * m
            Lf = dict(L); Gl = s.ik(Lf, 'shoulder.L', 'elbow.L', 'wrist.L', WL, Y @ p['poL'], A(0, -1, 0), loc); GwL = slerp(Gl @ rv(p['lr']), GwL, m)
        s.arm(L, loc, 'L', WL, GwL, Y @ p['poL'])      # แขนซ้าย
        cu = m + (1 - m) * float(p['lc'])
        for b, M in s.grip.items(): L[b] = part(M, cu)
    def hang(s, L, loc, p):
        R = s.R; H = R.H; Y = rv((0, 0, float(p['yaw']))); bh = float(p['hips'][0]); bend = float(p['sp'][0]); hp_ = float(p['hd'][0])
        # ผ้าตามขาและแรงโน้มถ่วง
        G, X = R.fk(L, loc); Hp = (Y.T @ G['hips']); fwd, back, out, sf = 0., 0., {'R': 0., 'L': 0.}, {}; pitch = math.degrees(math.atan2(Hp[1, 2], Hp[2, 2]))
        for sd, g in (('R', 1), ('L', -1)):
            t = G['hips'].T @ nrm(X[f'shin.{sd}'] - X[f'thigh.{sd}']); t0 = nrm(H[f'shin.{sd}'] - H[f'thigh.{sd}'])
            a = math.degrees(math.atan2(t[1], -t[2]) - math.atan2(t0[1], -t0[2])); sf[sd] = a; fwd = max(fwd, a); back = max(back, -a)
            out[sd] = max(0, math.degrees(math.atan2(g * t[0], -t[2]) - math.atan2(g * t0[0], -t0[2])))
        def lift(n, ln):      # มุมขั้นต่ำให้ปลายผ้าไม่ลงต่ำกว่าพื้น
            h = X['hips'][2] + (G['hips'] @ (H[n] - H['hips']))[2]; return math.degrees(math.acos(max(0, min(1, (h - .04) / ln))))
        lean = max(0, pitch); fr = min(86, max(fwd * 1.0, lift('front1', .99) * 1.2 + lean)); L['front1'] = rv((fr + lean * .5, 0, 0)); L['front2'] = rv((-fwd * .1, 0, 0))
        bk = min(70, max(back * 1.0, lift('back1', .98) * 1.12)); L['back1'] = rv((-bk - max(0, -pitch) * .5 - .15 * fwd, 0, 0)); L['back2'] = rv((bk * .2, 0, 0))
        for sd, g in (('R', 1), ('L', -1)): L[f'side1.{sd}'] = rv((max(-30, min(60, sf[sd])) * SK[0], -g * min(75, max(out[sd] * 1.1 + .35 * max(fwd, back), lift(f'side1.{sd}', .72)) + SK[1]), 0))
        total = bh + bend + hp_; hb = max(total, 0) * .5
        for b, k in (('beard1', .6), ('beard2', .25), ('beard3', .15)): L[b] = rv((k * hb, 0, 0))
        for sd in 'RL': L[f'beardS1.{sd}'] = rv((.4 * hb, 0, 0)); L[f'beardS2.{sd}'] = rv((.3 * hb, 0, 0))
        L['hair1'] = rv((min(0, total) * .4, 0, 0))
    def limit(s, F, bones, lim, pin=()):      # ความเร่งหมุนต่อเฟรมไม่เกิน lim องศา (หัวท้ายและเฟรมตรึงไม่ขยับ)
        m = len(F)
        for b in bones:
            q = [qm(f[0].get(b, np.eye(3))) for f in F]
            for i in range(1, m):
                if q[i].dot(q[i - 1]) < 0: q[i].negate()
            def w(i): d = q[i].conjugated() @ q[i + 1]; d.negate() if d.w < 0 else None; ax, an = d.to_axis_angle(); return np.array(ax) * math.degrees(an)
            hit = False
            for it in range(600):
                W = [w(i) for i in range(m - 1)]; bad = [i for i in range(1, m - 1) if np.linalg.norm(W[i] - W[i - 1]) > lim * .93]
                if not bad: break
                hit = True
                for i in bad:
                    for j in (i - 1, i, i + 1):
                        if 0 < j < m - 1 and j not in pin: q[j] = q[j].slerp(q[j - 1].slerp(q[j + 1], .5), .5 if j == i else .25)
            if hit:
                for f, x in zip(F, q): f[0][b] = mq(x)
    def natural(s, p):      # หมุนมือซ้ายรอบด้ามให้ข้อมือบิดน้อยสุด (ธรรมชาติ และเหวี่ยงต่อเนื่อง)
        def cost(d):
            q = dict(p); q['LQ'] = rot(p['D'], d) @ p['LQ']; L, loc = s.solve(q); G, X = s.R.fk(L, loc); at = lambda b, v: X[b] + G[b] @ (v - s.R.H[b]); pr = at('wrist.R', B.GRIP); d_ = at('wrist.R', B.GRIP + A_) - pr; pl = at('wrist.L', B.GRIP * MX); u = pl - pr; return sum(min(qm(L[b]).angle, TAU - qm(L[b]).angle) for b in ('twist.L', 'wrist.L')) + 60 * max(0, np.linalg.norm(u - d_ * (u @ d_)) - .002), q
        return min((cost(d) for d in np.linspace(-math.pi, math.pi, 49)), key=lambda c: c[0])[1]
    def psi_of(s, p):
        L, loc = s.solve(p); G, X = s.R.fk(L, loc); Ga = G['wrist.R']; D = Ga @ A_; rel = Ga.T @ (frame(D, rv((0, 0, float(p['yaw']))) @ p['LQ']) @ frame(A_, E1 * MX).T); q = qm(rel); return 2 * math.atan2(A(q.x, q.y, q.z) @ A_, q.w)
    def roll(s, F, ps, n):      # หมุนมือซ้ายรอบด้าม (อิสระ) ให้ข้อมือเร่งน้อยสุดตอนฟาด: โปรแกรมพลวัตบนมุม ψ ของเฟรม 1..n-1
        bones = ('shoulder.L', 'elbow.L', 'twist.L', 'wrist.L'); base = [float(p['psi']) for p in ps]; off = np.arange(-36, 37) * math.radians(5); K_ = len(off)
        def quats(i, d):
            L, loc = F[i]; L = dict(L); p = dict(ps[i]); p['psi'] = np.float64(base[i] + d); s.left(L, loc, p); return np.array([tuple(qm(L[b])) for b in bones]), p['psi']
        C = [np.array([quats(i, off[k] if 0 < i < n else 0.)[0] for k in (range(K_) if 0 < i < n else [36])]) for i in range(n + 2)]
        def vel(a, b):      # ความเร็วเชิงมุม (องศา/เฟรม) ระหว่างทุกคู่สถานะ: [Ka, Kb, กระดูก, 3]
            w1, v1 = a[:, None, :, 0], a[:, None, :, 1:]; w2, v2 = b[None, :, :, 0], b[None, :, :, 1:]; w = w1 * w2 + (v1 * v2).sum(-1); v = w1[..., None] * v2 - w2[..., None] * v1 - np.cross(v1, v2); v = v * np.sign(w + 1e-12)[..., None]; nv = np.linalg.norm(v, axis=-1)
            return (v * (np.degrees(2 * np.arctan2(nv, np.abs(w))) / np.maximum(nv, 1e-9))[..., None]).astype(np.float32)
        V = [vel(C[i], C[i + 1]) for i in range(n + 1)]; cost = np.zeros(V[0].shape[:2]); back = []
        for i in range(1, n + 1):
            ex = np.maximum(0, np.linalg.norm(V[i][None] - V[i - 1][:, :, None], axis=-1) - 12.0); c = (ex ** 2).sum(-1) * 100 + (np.linalg.norm(V[i][None] - V[i - 1][:, :, None], axis=-1) ** 2).sum(-1) * .01
            t = cost[:, :, None] + c; back.append(t.argmin(0)); cost = t.min(0)
        j, k = np.unravel_index(cost.argmin(), cost.shape); path = [int(k), int(j)]
        for i in range(n, 0, -1): h = int(back[i - 1][j, k]); path.append(h); j, k = h, j
        path = path[::-1]
        for i in range(1, n):
            ps[i]['psi'] = np.float64(base[i] + off[path[i]]); L, loc = F[i]; s.left(L, loc, ps[i])
    # ---------- ทั้งท่า: เกลี่ยเส้นค่าท่า → IK → แกว่งตามหลังแบบสปริง ----------
    def action(s, name, T, fn, loop=False, smooth=1, over=None, pin=()):
        R = s.R; n = round(T * FPS); ts = [i / FPS for i in range(n + (0 if loop else 1))]; ps = [fn(t) for t in ts]; m = len(ps)
        for k in P0:      # เกลี่ย 1-2-1 หัวท้ายคงเดิมเป๊ะ
            x = np.array([p[k] for p in ps], float)
            for _ in range(smooth):
                if loop: x = .5 * x + .25 * (np.roll(x, 1, 0) + np.roll(x, -1, 0))
                else: x[1:-1] = .5 * x[1:-1] + .25 * (x[:-2] + x[2:])
            for p, v in zip(ps, x): p[k] = v
        F = [s.solve(p) for p in ps]
        if over: over(F, ps)
        arms = [f'{b}.{sd}' for sd in 'RL' for b in ('clavicle', 'shoulder', 'elbow', 'twist', 'wrist')] + ['weapon']
        fast = {'slam': [b for b in arms], 'spin': [b for b in arms if b.endswith(('.R', 'weapon'))]}.get(name, [])
        if not loop:
            body = ['hips', 'spine1', 'spine2', 'chest', 'neck', 'head'] + [f'{b}.{sd}' for sd in 'RL' for b in ('thigh', 'shin', 'foot')]
            for b in body + [b for b in arms if b.endswith(('.R', 'weapon'))]: s.limit(F, [b], (8.2 if name == 'slam' else 14) if b in fast else 8, pin=pin)
            for (L, loc), p in zip(F, ps): s.left(L, loc, p)
            if name == 'slam': s.roll(F, ps, 10)
            for b in [b for b in arms if b.endswith('.L')] + list(s.grip):
                if name != 'slam': s.limit(F, [b], 8)
            if name == 'slam': s.limit(F, ['wrist.L'], 14.6)      # ปัดยอดสุดท้าย (มือเลื่อนไม่ถึง 1 ซม.)
            for L, loc in F:
                for sd in 'RL': s.pauld(L, loc, sd)
        J = []; Gc = []
        for (L, loc), p in zip(F, ps):
            G, X = R.fk(L, loc); Yi = rv((0, 0, -float(p['yaw']))); J.append(Yi @ X['neck']); Gc.append(Yi @ G['chest'])
        J = np.array(J); pit = np.array([math.degrees(math.atan2(-G[1, 2], G[2, 2])) for G in Gc]); yw = np.array([float(p['yaw']) for p in ps]); tw = np.array([math.degrees(math.atan2(G[1, 0], G[0, 0])) for G in Gc])
        def d1(x): return (np.roll(x, -1) - np.roll(x, 1)) * FPS / 2 if loop else np.gradient(x) * FPS
        def d2(x):
            if loop: return (np.roll(x, -1) - 2 * x + np.roll(x, 1)) * FPS * FPS
            y = np.r_[x[:1], x, x[-1:]]; return (y[2:] - 2 * y[1:-1] + y[:-2]) * FPS * FPS
        def spring(inp, f, z):
            y = v = 0.; Yv = np.zeros(m); w = TAU * f
            for c in range(3 if loop else 1):
                for i in range(m):
                    for _ in range(4): v += (w * w * (inp[i] - y) - 2 * z * w * v) / (FPS * 4); y += v / (FPS * 4)
                    Yv[i] = y
            if not loop: Yv = Yv * np.array([sm(0, .15, t) * (1 - sm(T - .3, T, t)) for t in ts])
            return Yv
        lim = lambda x, c: c * np.tanh(x / c)
        swing = spring(lim(-1.3 * np.clip(d2(J[:, 2]) + .5 * d2(J[:, 1]), -14, 14) + .10 * np.clip(d1(pit), -150, 150), 14), 1.7, .35)      # หน้า-หลัง
        sway = spring(lim(.045 * d1(tw) + .05 * np.clip(d1(yw), -400, 400) + 3 * np.clip(d1(J[:, 0]), -3, 3), 18), 1.6, .35)      # ซ้าย-ขวา
        flare = spring(lim(.11 * np.abs(d1(yw)), 34), 1.8, .5)      # หมุนตัว: ผ้าบานออก
        lags = dict(halo=(1, .12, 0), beard1=(1, .5, .4), beard2=(2, .7, .6), beard3=(3, .8, .8), beard4=(4, .9, 1.0), hair1=(1, -.5, .5), hair2=(2, -.7, .7), hair3=(3, -.8, .9), front1=(2, .5, .25), front2=(3, .7, .4), front3=(4, .8, .5), back1=(2, -.5, .25), back2=(3, -.7, .4), back3=(4, -.8, .5))
        for sd in 'RL': lags.update({f'pauldron.{sd}': (2, .10, 0), f'beardS1.{sd}': (2, .5, .5), f'beardS2.{sd}': (3, .6, .7), f'hairS1.{sd}': (2, .35, .5), f'hairS2.{sd}': (3, .45, .7), f'side1.{sd}': (2, .25, .2), f'side2.{sd}': (3, .4, .3)})
        for b in ('front1', 'front2', 'back1', 'back2', 'side1.R', 'side1.L'): s.limit(F, [b], 7.5)
        for b in [f'pauldron.{sd}' for sd in 'RL']: s.limit(F, [b], 5)
        frames = []
        for i, (L, loc) in enumerate(F):
            L = dict(L)
            for b, (lag, g, gs) in lags.items():
                lag += b.endswith('.L'); j = (i - lag) % m if loop else max(0, i - lag); env = 1 if loop else (0 if i == m - 1 else 1)
                j0 = (-lag) % m if loop else 0; M = rv(((swing[j] - swing[j0] * loop) * g * env, (sway[j] - sway[j0] * loop) * gs * env, 0))
                if not loop and (i == 0 or i == m - 1): M = np.eye(3)
                if b.startswith(('front', 'back', 'side')) and b.split('.')[0][-1] == '1':      # บานออกรอบตัว
                    f = flare[j] * env
                    M = M @ rv((f, 0, 0) if b[0] == 'f' else (-f, 0, 0) if b[0] == 'b' else (0, -f * (1 if b.endswith('R') else -1), 0))
                L[b] = L.get(b, np.eye(3)) @ M
            frames.append((L, loc))
        R.action(name, T, lambda t, u: frames[int(round(t * FPS)) % len(frames)], loop)
def poses():
    idle0 = idle_p(0)
    # ง้าง: บิดตัวไปขวา ถ่ายน้ำหนักขาหลัง ค้อนพาดหลังไหล่ขวา แอ่นหลัง
    wind = P(idle0, rp=(.14, -.12, -.20), hips=(-3, 2, -10), sp=(-12, 4, -30), hd=(6, -3, 30), jaw=9, P=(.62, .12, 2.66), D=(.55, -.80, .22), Q=(-.55, -.25, -.80), N=(.2, .3, 1),
             poR=(1, .1, -.55), poL=(-.7, .5, -.5), LQ=(-.8, -.2, -.5), clR=(0, -20, -6), clL=(0, 8, -16), gap=.34)
    # กระแทก: ก้าวย่อลึก หน้าค้อนคว่ำกับพื้น
    hit = P(rp=(.02, .20, -0.598), hips=(20, 0, 0), sp=(56, -4, -3), hd=(-32, 2, -8), jaw=24, P=(.17, 1.24, 0.369), D=(.02, 1, 0), Q=(.55, -.25, .80), N=(0, 0, -1),
            poR=(1, -.3, .1), poL=(-1, -.3, .1), LQ=(-.75, -.2, .60), clR=(0, 6, 22), clL=(0, -6, -22), gap=.36, fR=(.04, -.20, .002), fL=(-.04, .34, 0))
    slam_end = P(hit, rp=(.02, .18, -0.585), sp=(53, -4, -3), hd=(-27, 2, -7), jaw=8)
    # ชูฟ้า: อกผาย เงยหน้า ค้อนตั้งตรง มือซ้ายแบออกข้าง
    up = P(rp=(-.02, -.05, -.02), hips=(-4, -2, 0), sp=(-13, 4, -4), hd=(-22, -3, 6), jaw=13, P=(1.02, .22, 3.02), D=(.04, -.02, 1), Q=(-.35, -.94, 0), N=(0, 1, 0), poR=(1, -.2, -.5), clR=(0, -26, 2),
           mL=0, lw=(-1.42, .26, 1.66), poL=(-.3, -1, -.3), lr=(0, -8, 0), lc=.72, clL=(0, -2, 6))
    return idle0, wind, hit, slam_end, up
def weld_stretch(rig, passes=10):      # ขอบสั้นที่ยังยืดเกินเกณฑ์ในท่าจริง: เฉลี่ยน้ำหนักสองปลายให้ใกล้กัน
    for o in [c for c in rig.children if c.name.startswith('thundergod_')]:
        hv = o.hide_viewport; o.hide_viewport = False; me = o.data; n = len(me.vertices); E = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); R = np.zeros(n * 3); me.vertices.foreach_get('co', R); R = R.reshape(-1, 3); a = np.linalg.norm(R[E[:, 0]] - R[E[:, 1]], axis=1)
        _, same = np.unique(np.round(R * 2e4).astype(np.int64), axis=0, return_inverse=True); same = same.ravel(); gr = o.vertex_groups
        for it in range(passes):
            bad = set()
            for ac in bpy.data.actions:
                rig.animation_data.action = ac; rig.animation_data.action_slot = ac.slots[0]; f0, f1 = map(int, ac.frame_range)
                for f in range(f0, f1 + 1):
                    bpy.context.scene.frame_set(f); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); V = np.zeros(n * 3); ev.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); b = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); bad |= set(np.nonzero((b > 3.85 * a) & (b > .0385))[0].tolist())
            print('weld', o.name, it, len(bad), flush=True)
            if not bad: break
            for j in bad:
                i, k = int(E[j, 0]), int(E[j, 1]); wi = {g.group: g.weight for g in me.vertices[i].groups}; wk = {g.group: g.weight for g in me.vertices[k].groups}
                for v, own, oth in ((i, wi, wk), (k, wk, wi)):
                    w = {g: .65 * own.get(g, 0) + .35 * oth.get(g, 0) for g in set(own) | set(oth)}; top = sorted(w.items(), key=lambda q: -q[1])[:4]; t = sum(x for _, x in top)
                    for u in np.nonzero(same == same[v])[0]:
                        u = int(u)
                        for g in [g.group for g in me.vertices[u].groups]: gr[g].remove([u])
                        for g, x in top: gr[g].add([u], x / t, 'REPLACE')
            me.update()
        o.hide_viewport = hv
def build(ob):
    b = Body(ob); idle0, wind, hit, slam_end, up = poses()
    wind, hit = b.natural(wind), b.natural(hit); slam_end = P(hit, **{k: slam_end[k] for k in ('rp', 'sp', 'hd', 'jaw')})
    b.action('idle', 3.5, lambda t: idle_p(t / 3.5), True, smooth=0)
    b.action('windup', 1.2, keys(1.2, idle0, wind,
        (.26, dict(rp=(-.02, .03, -.24), sp=(9, -2, 9), hips=(5, 0, 3), hd=(8, 0, 0), P=(.34, .62, 1.36), D=(.75, .35, .32))),      # ย่อเก็บแรงก่อน
        (.55, dict(P=(.74, .55, 1.98), D=(.60, .10, .80), Q=(-.15, -.90, -.30), rp=(.08, -.04, -.14), sp=(-2, 2, -12), gap=.36, poR=(1, -.3, -.6))),
        (.82, dict(P=(.78, .30, 2.55), D=(.45, -.38, .80), Q=(-.45, -.55, -.70), sp=(-10, 4, -27))),
        (1.02, dict(P=(.62, .08, 2.70), D=(.54, -.82, .16), sp=(-14, 4, -33), rp=(.155, -.14, -.21)))), smooth=2)
    A0, A1 = b.solve(wind)[0], b.solve(hit)[0]; PR = (0, .027, .107, .238, .41, .595, .767, .91, 1.0)
    swingb = ['spine1', 'spine2', 'chest', 'neck', 'head', 'clavicle.R', 'shoulder.R', 'elbow.R', 'twist.R', 'wrist.R', 'weapon']
    s0, s1 = b.psi_of(wind), b.psi_of(hit); s1 = s0 + (s1 - s0 + math.pi) % TAU - math.pi
    def over(F, ps):
        for i, p in enumerate(ps): p['psiw'] = np.float64(1); p['psi'] = np.float64(s0 + (s1 - s0) * PR[min(i, 8)])
        for i in range(9):
            for k in swingb: F[i][0][k] = slerp(A0[k], A1[k], PR[i])
    b.action('slam', 1.0, keys(1.0, wind, slam_end,
        (.067, dict(rp=(.13, -.08, -.22), sp=(-10, 4, -24), hips=(0, 1, -3), fL=(-.03, .24, .14))),      # สะโพกและเท้านำ ค้อนยังค้าง
        (.135, dict(P=(.50, .66, 2.56), D=(.22, .05, .98), Q=(.25, -.95, -.15), N=(0, 1, -.1), rp=(.07, .06, -.30), sp=(6, 1, -6), hips=(8, 0, 2), fL=(-.04, .32, .10), fR=(.03, -.16, .0))),
        (.20, dict(P=(.28, 1.14, 1.86), D=(.06, .90, .44), Q=(.55, -.55, .62), N=(0, .45, -.9), sp=(24, -2, 6), rp=(.03, .16, -.46), fL=(-.04, .34, 0), poR=(1, -.3, -.2), poL=(-1, -.3, -.2), LQ=(-.8, -.4, .1))),
        (TH, hit),
        (.37, dict(rp=(.02, .21, -0.670), sp=(60, -5, -2), hd=(-24, 3, -9), P=(.17, 1.24, .40), D=(.02, 1, 0), N=(0, 0, -1))),
        (.48, dict(rp=(.02, .19, -0.555), sp=(51, -3, -3), P=(.17, 1.24, .37), D=(.02, 1, 0))),      # เด้งกลับ
        (.62, dict(rp=(.02, .19, -0.615), sp=(55, -4, -3), P=(.17, 1.24, .369), D=(.02, 1, 0)))), smooth=0, over=over, pin=(8,))
    b.action('rest', 1.4, keys(1.4, slam_end, idle0,
        (.22, dict(rp=(.0, .12, -.66), sp=(33, -4, -3), hips=(17, 0, 0), hd=(-18, 0, -4), P=(.17, 1.24, 0.369), D=(.02, 1, 0), N=(0, 0, -1))),
        (.52, dict(rp=(.08, .02, -.42), sp=(8, -6, -6), hips=(6, -3, -4), hd=(-6, 0, 2), P=(.28, .94, 1.0), D=(.28, .92, -.22), Q=(.45, -.70, .55), N=(-.3, 0, -.95), gap=.37)),      # ตัวเอนหลังดึง ค้อนตามมา
        (.86, dict(N=(-.45, .7, -.55), rp=(.04, -.05, -.12), sp=(-7, -5, -2), hips=(-2, -1, 0), P=(.36, .76, 1.38), D=(.64, .50, .36), fL=(-.04, .34, 0), fR=(.04, -.20, 0), poR=(1, -.45, -.55), poL=(-1, -.45, -.55), LQ=(-.6, -.65, .45))),
        (1.00, dict(fL=(-.025, .24, .10), jaw=4)),
        (1.12, dict(fL=(-.01, .13, 0), fR=(.02, -.14, .07), rp=(-.01, .01, -.13), sp=(6, -1, 5), P=(.29, .54, 1.46), D=(.76, .20, .48))),
        (1.24, dict(fR=(.01, -.09, 0)))), smooth=2)
    # หมุนตัว: เร่ง คงที่ ผ่อน · เท้าก้าวตามทีละข้าง
    T = 1.4; a0, a1, a2, a3 = .10, .48, .90, 1.34
    def yawf(t):
        ts = np.linspace(0, T, 601); v = np.array([sm(a0, a1, x) * (1 - sm(a2, a3, x)) for x in ts]); c = np.cumsum(v); return float(np.interp(t, ts, c / c[-1] * 360))
    def step(y, per=180., plant=.22):      # มุมเท้าตามมุมตัว: ยืนนิ่งช่วงหนึ่ง แล้วก้าว
        k = math.floor((y / per) + .5); u = y / per - k; h = plant / 2
        if abs(u) <= h: return k * per, 0.
        sg = 1 if u > 0 else -1; w = (abs(u) - h) / (1 - plant)      # 0..1 ของการก้าว
        x = w - math.sin(TAU * w) / TAU; return (k + sg * x) * per, math.sin(math.pi * w) ** 2
    mid = P(idle0, rp=(-.10, -.02, -.22), hips=(5, -6, 0), sp=(2, -16, -6), hd=(4, 8, 8), jaw=14, P=(1.58, .30, 1.82), D=(.995, .02, .06), Q=(-.05, -1, .05), N=(0, .1, 1), poR=(0, -.4, -1), clR=(0, -4, 16),
            mL=0, lw=(-1.30, .14, 1.62), poL=(-.4, -1, -.5), lc=.55, clL=(0, -6, -6), fR=(.05, -.05, 0), fL=(-.05, .09, 0))
    sk = keys(T, idle0, idle0,
        (.22, dict(rp=(.03, 0, -.22), sp=(6, 4, 10), P=(.86, .76, 1.55), D=(.88, .40, .18), N=(0, .5, .8), mL=.55, Q=(.05, -1, .15))),
        (.42, {k: mid[k] for k in ('rp', 'hips', 'sp', 'hd', 'jaw', 'P', 'D', 'Q', 'N', 'poR', 'clR', 'mL', 'lw', 'poL', 'lc', 'clL', 'fR', 'fL')}),
        (.96, {k: mid[k] for k in ('rp', 'hips', 'sp', 'hd', 'jaw', 'P', 'D', 'Q', 'N', 'poR', 'clR', 'mL', 'lw', 'poL', 'lc', 'clL', 'fR', 'fL')}),
        (1.20, dict(rp=(.06, 0, -.20), sp=(6, -5, 8), P=(.78, .80, 1.52), D=(.86, .44, .25), mL=.3, Q=(.1, -1, .2))))
    def spin(t):
        p = sk(t); y = yawf(t); p['yaw'] = np.float64(y); env = sm(0, .2, t) * (1 - sm(T - .2, T, t))
        for sd, off in (('R', 0.), ('L', 90.)):
            ph, lift = step(y + off); ph -= step(off)[0]; p['ph' + sd] = np.float64(ph); p['f' + sd] = p['f' + sd] + A(0, 0, .13 * lift * env)
        return p
    b.action('spin', T, spin, smooth=1)
    b.action('raise', 1.6, keys(1.6, idle0, up,
        (.28, dict(rp=(.02, .0, -.30), sp=(14, -3, 6), hips=(7, 0, 0), hd=(12, 0, 0), P=(.55, .66, 1.20), D=(.62, .50, .10), mL=1)),      # ย่อรวบแรง
        (.55, dict(mL=.95, P=(.90, .72, 1.66), D=(.45, .60, .66), Q=(-.2, -.95, -.1))),
        (.75, dict(mL=.2, lw=(-.95, .50, 1.40), P=(1.14, .62, 2.35), D=(.20, .28, .94), rp=(.0, -.03, -.12), sp=(-4, 2, -2), Q=(-.3, -.95, 0))),
        (.90, dict(mL=0, lw=(-1.25, .36, 1.55))),
        (1.10, dict(P=(1.02, .22, 3.06), D=(.02, -.06, 1), sp=(-16, 5, -5), hd=(-26, -3, 7), rp=(-.02, -.06, .01))),
        (1.35, dict(P=(1.02, .22, 3.00), sp=(-12, 4, -4)))), smooth=2)
    weld_stretch(ob)
    ob.animation_data.action = bpy.data.actions['idle']; ob.animation_data.action_slot = bpy.data.actions['idle'].slots[0]; sc = bpy.context.scene; sc.render.fps = 30; sc.frame_start, sc.frame_end = 1, 105
if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=HD + '/thundergod.blend'); ob = bpy.data.objects['rig']
    if ob.animation_data: ob.animation_data.action = None
    for pb in ob.pose.bones: pb.matrix_basis.identity()
    build(ob); bpy.context.scene.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=HD + '/thundergod.blend', compress=True); print('saved', os.path.getsize(HD + '/thundergod.blend') // 1024, 'KB')
