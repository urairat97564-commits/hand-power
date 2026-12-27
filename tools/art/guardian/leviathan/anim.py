# ท่าของ Leviathan · z = 0 คือผิวน้ำ (rise roar strike sway: ตัวท่อนล่างอยู่ใต้น้ำ) · swim ว่ายไปทาง +Y · coil ขดบนพื้น
from gkit import *
SP = [f'spine{i:02d}' for i in range(44)]; sn = lambda x: math.sin(TAU * x); cs = lambda x: math.cos(TAU * x)
def build(ob):
    R = Rig(ob); BS = [-R.H[n][1] for n in SP]
    def face(L, G0, look, jaw, tg=0.): L['head'] = G0.T @ rv(look); L['jaw'] = rv((-jaw, 0, 0)); L['tongue'] = rv((tg, 0, 0)); L['tongue2'] = rv((tg * 1.4, 0, 0))
    def fins(L, p, ear=0., pec=0., amp=1., wh=1., drag=0.):      # ear > 0 = กางครีบหู · pec = ครีบอกลู่หลัง
        for sd, g, o in (('R', 1, 0), ('L', -1, .07)):
            m = (lambda v: rv(v)) if g > 0 else (lambda v: rv(mir(v))); e = 5 * amp * sn(p + o)
            L[f'ear0.{sd}'] = m((0, -.35 * ear, .9 * ear + e)); L[f'ear1.{sd}'] = m((0, -.2 * ear, .55 * ear + 1.5 * 5 * amp * sn(p + o - .14)))
            a = sn(p + o * .5 + .1); L[f'pec0.{sd}'] = m((9 * amp * cs(p + .1), -24 * amp * a, -pec)); L[f'pec1.{sd}'] = m((6 * amp * cs(p), -24 * amp * sn(p - .08), -pec * .5)); L[f'pel0.{sd}'] = m((0, -18 * amp * sn(p - .3), -pec * .6)); L[f'pel1.{sd}'] = m((0, -18 * amp * sn(p - .42), -pec * .3))
            for i in range(5): L[f'whisk{i}.{sd}'] = m((7 * wh * sn(p - .13 * i + o) - drag * (.6 if i else .2), 0, 6 * wh * sn(p * 1 - .15 * i + .3 + o)))
    def fluke(L, p, a=12, lat=0.):
        for k in ('up', 'dn'): L[f'fluke_{k}0'] = rv((0, 0, a * sn(p))); L[f'fluke_{k}1'] = rv((0, 0, a * 1.3 * sn(p - .12)))
    def swim(t, u):
        L = {}; wv = lambda s, k, o: sn(u - s * k + o)
        def f(s): a = 12 + 32 * ss(.2, 3.5, s); return rv((0, 0, a * wv(s, .165, 0))) @ rv((9 * ss(0, 2, s) * wv(s, .15, .28), 0, 0)) @ rv((0, -9 * wv(s, .165, .24), 0))
        G = [f(s) for s in BS]; l, loc = spine(R, SP, G, 'spine09', R.H['spine09'] + A(0, 0, .05 * sn(u + .3))); L.update(l); face(L, G[0], (2 * sn(u + .2), 4 * sn(u), 5 * sn(u + .05)), 5 + 3 * sn(u)); fins(L, 2 * u, -6, 18, 1., .8); fluke(L, u - LENF * .165, 16); return L, loc
    LENF = BS[-1]
    # ---------- ท่าชูคอ: จุดคุมจากหัวลงไปใต้น้ำ ----------
    UP = A((0, 1.35, 4.15), (0, .62, 4.22), (0, -.12, 3.72), (0, -.34, 2.75), (0, .02, 1.75), (0, .10, .65), (0, -.55, -.55), (0, -1.8, -1.7), (0, -3.4, -2.5), (0, -5.6, -2.9), (0, -8.2, -3.0), (0, -10.5, -3.0))
    BACK = A((0, .10, 4.55), (0, -.62, 4.50), (0, -1.35, 3.95), (0, -1.45, 2.95), (0, -.75, 1.95), (0, -.05, .85), (0, -.45, -.50), (0, -1.7, -1.7), (0, -3.3, -2.5), (0, -5.5, -2.9), (0, -8.1, -3.0), (0, -10.4, -3.0))
    FORE = A((0, 2.35, 3.55), (0, 1.66, 3.80), (0, .85, 3.78), (0, .18, 3.05), (0, .05, 1.95), (0, .10, .75), (0, -.45, -.50), (0, -1.7, -1.7), (0, -3.3, -2.5), (0, -5.5, -2.9), (0, -8.1, -3.0), (0, -10.4, -3.0))
    HIT = A((0, 5.60, .70), (0, 4.85, .98), (0, 3.90, 1.45), (0, 2.80, 1.85), (0, 1.65, 1.75), (0, .65, .95), (0, -.25, -.45), (0, -1.5, -1.7), (0, -3.1, -2.5), (0, -5.3, -2.9), (0, -7.9, -3.0), (0, -10.2, -3.0))
    def sway(P, p, k=1.):      # เอนไหวเบาๆ ช่วงบน
        P = P.copy()
        for i in range(min(8, len(P))): w = max(0, 1 - i / 7.); P[i] += A(.24 * k * w * sn(p - i * .09), .07 * k * w * sn(2 * p - i * .1), .09 * k * w * cs(2 * p - i * .1))
        return P
    wantB = lambda i, t, x: A(0, -1, .35)
    def stand(L, P, look, jaw, p, ear=0., pec=0., amp=.7, wh=1., tg=0., drag=0.): l, loc, G = lay(R, SP, crv(P), (0, -.3, 1), wantB, .5); L.update(l); face(L, G[0], look, jaw, tg); fins(L, p, ear, pec, amp, wh, drag); fluke(L, p); return L, loc
    def swayA(t, u): return stand({}, sway(UP, u), (-6 + 2 * sn(2 * u + .1), 3 * sn(u), -4 * sn(u - .05)), 7 + 3 * sn(2 * u), u, 4 * sn(2 * u), 4)
    def rise(t, u):      # 2 วิ: พุ่งตั้งขึ้นจากน้ำตามแนวตัว เลยขึ้นไปแล้วโน้มลงมาเชิดหน้า
        s0 = 5.2 * max(0, 1 - t / 1.2) ** 2.4; up = .16 * ss(.55, 1.05, t) * (1 - ss(1.05, 1.9, t)); b = ss(.55, 1.55, t); P = sway(lerp(BACK * A(1, .55, 1.06), UP, b), 0, 0); C = crv(P, 220); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
        if s0 > 0: q = np.linspace(s0, d[-1], 200); C = np.stack([np.interp(q, d, C[:, j]) for j in range(3)], 1); e = C[-1] + A(0, -1, 0) * np.linspace(.05, s0 + 1, 12)[:, None]; C = np.r_[C, e]
        C = C + A(0, 0, up)
        x = .16 * math.sin(t * 7.5) * (1 - ss(.4, 1.9, t)) * ss(0, .3, t); C = C + np.stack([x * np.exp(-np.linspace(0, 6, len(C)) * .5) * 1, 0 * C[:, 0], 0 * C[:, 0]], 1)
        L = {}; l, loc, G = lay(R, SP, C, lerp(A(0, -1, .3), A(0, -.3, 1), ss(.5, 1.2, t)), wantB, .5); L.update(l); fr = ss(.35, 1.45, t); g = G[0]; tgt = rv((-6, 0, 0)); L['head'] = _sl(np.eye(3), g.T @ tgt, fr); L['jaw'] = rv((-(4 + 24 * math.sin(math.pi * ss(.5, 1.7, t)) + 3 * fr), 0, 0)); fins(L, t * .9, -34 * (1 - ss(.55, 1.1, t)) + 16 * math.sin(math.pi * ss(.7, 1.9, t)), 46 * (1 - ss(.6, 1.3, t)) + 4, .7, .8, 16 * (1 - ss(.7, 1.6, t))); fluke(L, t * .9); return L, loc
    def roar(t, u):
        a = ss(0, .42, t) * (1 - ss(.45, .68, t)); b = ss(.45, .68, t) * (1 - ss(1.08, 1.5, t)); o = ss(.44, .62, t) * (1 - ss(1.12, 1.42, t)); z = o * math.sin(t * 62); P = UP + (BACK - UP) * .85 * a + (FORE - UP) * b; P[:3] += A(.018 * z, 0, .02 * o * math.sin(t * 51)); return stand({}, P, (-6 + 14 * a + 9 * o + 1.2 * z, 0, 7 * o * math.sin(t * 7)), 7 - 4 * a + 47 * o + 2 * z, t * .7, -14 * a + 30 * o + 3 * z, 4 - 10 * o, .7, 1., 8 * o, -10 * o)
    def strike(t, u):
        a = ss(0, .36, t) * (1 - ss(.33, .60, t)); b = ss(.36, .60, t) * (1 - ss(.74, 1.2, t)); P = UP + (BACK - UP) * 1.05 * a + (HIT - UP) * b; j = 7 + 40 * ss(.28, .46, t) * (1 - ss(.50, .65, t)) + 4 * ss(.8, 1.2, t) - 5 * ss(.50, .65, t) * (1 - ss(.8, 1.2, t)); sh = ss(.60, .64, t) * (1 - ss(.82, .95, t)); P[:3] += A(.16 * sh * math.sin(t * 34), 0, 0); return stand({}, P, (-6 + 12 * a - 22 * b, 0, -14 * sh * math.sin(t * 34 + .5)), j, t * .6, 10 * a - 34 * b, 4 + 36 * b, .5, .8, 0, 14 * b)
    # ---------- ขด: วงซ้อนบนพื้น คอชูกลางวง ----------
    def coil(t, u):
        neck = sway(A((.0, 1.30, 2.55), (0, .62, 2.62), (0, .0, 2.15), (.05, -.25, 1.45), (.35, -.62, .95)), u, .7); q = np.linspace(0, 1, 60); th = math.radians(-62) + q * TAU * 1.30 + .10 * sn(u - .1); r = (.92 + .62 * q + .05 * np.sin(TAU * (u - q * 3))) * (1 + .035 * sn(u)); z = .86 * (1 - ss_(0, .62, q)) + .27 + 1.0 * ss_(.58, .92, q) + .03 * np.sin(TAU * (u - q * 2)); rt = np.stack([r * np.cos(th), r * np.sin(th), z], 1)
        C = np.r_[neck, rt[3:]]; L = {}; l, loc, G = lay(R, SP, crv(C, 400), (0, -.3, 1), lambda i, t_, x: A(0, -1, .35) if i < 9 else A(0, 0, 1), .45); L.update(l); face(L, G[0], (-5 + 2 * sn(2 * u), 2 * sn(u), -5 * sn(u - .05)), 6 + 3 * sn(u + .2)); fins(L, u, 5 * sn(u), 30, .5)
        for sd, g in (('R', 1), ('L', -1)):
            for k, z in (('pec', 1), ('pel', .8)): v = A(0, (-34 - 3 * sn(u)) * z, -52 * z); L[f'{k}0.{sd}'] = rv(v if g > 0 else mir(v)); v = A(0, -8, -16); L[f'{k}1.{sd}'] = rv(v if g > 0 else mir(v))
        fluke(L, u, 10); return L, loc
    ss_ = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    for k, d, f, lp in (('swim', 2.4, swim, True), ('rise', 2., rise, False), ('roar', 1.5, roar, False), ('strike', 1.2, strike, False), ('coil', 4., coil, True), ('sway', 3., swayA, True)): R.action(k, d, f, lp)
    ob.animation_data.action = bpy.data.actions['swim']; ob.animation_data.action_slot = bpy.data.actions['swim'].slots[0]; bpy.context.scene.frame_end = 73
def _sl(a, b, k): return np.array(Matrix(a.tolist()).to_quaternion().slerp(Matrix(b.tolist()).to_quaternion(), k).to_matrix())
