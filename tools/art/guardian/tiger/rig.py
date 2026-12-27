# กระดูกของเสือ + ฟังก์ชันน้ำหนัก + ท่าพับปีก (ใช้ต่อใน anim.py)
import sys, os, math, numpy as np; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import A, nrm, ss
import body as B
T = B.tail_curve(200); TS = np.r_[0, np.cumsum(np.linalg.norm(np.diff(T, axis=0), axis=1))]; TS /= TS[-1]
def tp(s): return np.array([np.interp(s, TS, T[:, i]) for i in range(3)])
# ปีกข้างขวา: ไหล่ ศอก ข้อมือ ปลายมือ
WB = [A(.24, .36, 1.36), A(.56, .42, 1.84), A(.84, .08, 2.42), A(1.02, -.22, 2.78)]
FC = [A(.31, .55, 1.02), A(.365, .40, .75), A(.39, .61, .25), A(.395, .69, .10), A(.395, .88, .05)]      # ขาหน้า
HL = [A(.22, -.80, 1.14), A(.31, -.55, .68), A(.32, -1.00, .39), A(.335, -.86, .10), A(.335, -.70, .05)]      # ขาหลัง
EAR = (B.hw((.262, -.150, .235)), B.hw((.300, -.165, .385)))
BONES = [('root', None, (0, 0, 0), (0, .3, 0))]
def bone(n, p, h, t): BONES.append((n, p, tuple(map(float, h)), tuple(map(float, t))))
bone('hips', 'root', (0, -.62, 1.17), (0, -1.02, 1.18))
SP = [(0, -.62, 1.17), (0, -.35, 1.18), (0, -.08, 1.18), (0, .18, 1.19), (0, .46, 1.20)]
for i, n in enumerate(('spine1', 'spine2', 'spine3', 'chest')): bone(n, 'hips' if i == 0 else BONES[-1][0], SP[i], SP[i + 1])
NECK = [A(0, .46, 1.20), A(0, .72, 1.32), B.HC + A(0, -.16, -.03), B.hw((0, .45, 0))]
bone('neck1', 'chest', NECK[0], NECK[1]); bone('neck2', 'neck1', NECK[1], NECK[2]); bone('head', 'neck2', NECK[2], NECK[3])
bone('jaw', 'head', B.world(B.HINGE[None])[0], B.world(B.jaw_pose(A((0, .45, -.19))))[0]); bone('tongue', 'jaw', B.world(B.jaw_pose(A((0, .10, -.14))))[0], B.world(B.jaw_pose(A((0, .42, -.14))))[0])
TB = np.linspace(0, 1, 10)
for i in range(9): bone(f'tail{i + 1}', 'hips' if i == 0 else f'tail{i}', tp(TB[i]), tp(TB[i + 1]))
for sd, m in (('R', 1), ('L', -1)):
    q = lambda p: A(*p) * A(m, 1, 1)
    bone(f'ear.{sd}', 'head', q(EAR[0]), q(EAR[1]))
    bone(f'scap.{sd}', 'chest', q((.20, .42, 1.34)), q(FC[0])); bone(f'upper.{sd}', f'scap.{sd}', q(FC[0]), q(FC[1])); bone(f'fore.{sd}', f'upper.{sd}', q(FC[1]), q(FC[2])); bone(f'wrist.{sd}', f'fore.{sd}', q(FC[2]), q(FC[3])); bone(f'paw.{sd}', f'wrist.{sd}', q(FC[3]), q((.395, .78, .08)))
    bone(f'toe_in.{sd}', f'paw.{sd}', q((.340, .77, .08)), q((.320, .90, .05))); bone(f'toe_out.{sd}', f'paw.{sd}', q((.450, .77, .08)), q((.480, .89, .05)))
    bone(f'thigh.{sd}', 'hips', q(HL[0]), q(HL[1])); bone(f'shin.{sd}', f'thigh.{sd}', q(HL[1]), q(HL[2])); bone(f'hock.{sd}', f'shin.{sd}', q(HL[2]), q(HL[3])); bone(f'foot.{sd}', f'hock.{sd}', q(HL[3]), q(HL[4]))
    bone(f'wing1.{sd}', 'chest', q(WB[0]), q(WB[1])); bone(f'wing2.{sd}', f'wing1.{sd}', q(WB[1]), q(WB[2])); bone(f'wing3.{sd}', f'wing2.{sd}', q(WB[2]), q(WB[3]))
    bone(f'scapf.{sd}', f'wing1.{sd}', q(WB[0] * .5 + WB[1] * .5), q(WB[0] * .5 + WB[1] * .5 + A(0, -.6, -.1)))
# กลุ่มขนปีก: (โคน, ปลาย) · pri1 = ปลายสุด
def path(pts, t): return np.array([np.interp(t, np.linspace(0, 1, len(pts)), [p[c] for p in pts]) for c in range(3)])
HAND = [WB[2], (WB[2] + WB[3]) / 2, WB[3]]; FORE = [WB[2], (WB[2] + WB[1]) / 2 + A(0, -.03, 0), WB[1]]
PD = [nrm(A(*v)) for v in ((.55, -.40, .74), (.68, -.62, .40), (.62, -.77, .17), (.52, -.85, .02))]
SD = [nrm(A(*v)) for v in ((.60, -.80, .04), (.45, -.87, -.20), (.10, -.92, -.38))]
for sd, m in (('R', 1), ('L', -1)):
    q = lambda p: A(*p) * A(m, 1, 1)
    for i in range(4): u = (i + .5) / 4; r = path(HAND, 1 - u); bone(f'pri{i + 1}.{sd}', f'wing3.{sd}', q(r), q(r + nrm(path(PD, u)) * 1.2))
    for i in range(3): u = (i + .5) / 3; r = path(FORE, u); bone(f'sec{i + 1}.{sd}', f'wing2.{sd}', q(r), q(r + nrm(path(SD, u)) * .8))
for n, p, h, t in (('mane_f', 'neck2', B.hw((0, -.05, .22)), B.hw((0, -.30, .40))), ('mane_b', 'neck1', (0, .80, 1.62), (0, .50, 1.72)), ('mane.R', 'neck2', (.24, .98, 1.38), (.30, .70, 1.28)), ('mane.L', 'neck2', (-.24, .98, 1.38), (-.30, .70, 1.28))): bone(n, p, h, t)
assert len(BONES) <= 90
# ---------- น้ำหนัก ----------
def seg(P, a, b): ba = b - a; t = np.clip((P - a) @ ba / (ba @ ba), 0, 1); return np.linalg.norm(P - a - t[:, None] * ba, axis=1), t
def chainw(s, knots, names, soft):      # น้ำหนักตามระยะ s บนโซ่ (knots = จุดต่อ) · soft = ครึ่งช่วงผสม
    W = {}
    for i, n in enumerate(names):
        a = 1 if i == 0 else ss(knots[i] - soft[i], knots[i] + soft[i], s); b = 0 if i == len(names) - 1 else ss(knots[i + 1] - soft[i + 1], knots[i + 1] + soft[i + 1], s); W[n] = W.get(n, 0) + np.clip(a - b, 0, 1) * np.ones(len(s))
    return W
def chain_s(P, pts):      # ระยะสะสมของจุดใกล้สุดบนเส้นหัก
    L = np.r_[0, np.cumsum([np.linalg.norm(pts[i + 1] - pts[i]) for i in range(len(pts) - 1)])]; best = np.full(len(P), 9.); s = np.zeros(len(P))
    for i in range(len(pts) - 1):
        d, t = seg(P, pts[i], pts[i + 1]); m = d < best; best = np.where(m, d, best); s = np.where(m, L[i] + t * (L[i + 1] - L[i]), s)
    return best, s, L
def mixw(*pairs):
    W = {}
    for w, m in pairs:
        for k, v in w.items(): W[k] = W.get(k, 0) + v * m
    return W
def norm_w(W):
    s = sum(W.values()); return {k: v / np.maximum(s, 1e-9) for k, v in W.items()}
def torso_w(P): return chainw(-P[:, 1], [-9, .35, .08, -.18, -.46, -.72, 9], ['neck1', 'chest', 'spine3', 'spine2', 'spine1', 'hips'], [0, .14, .12, .12, .12, .14, 0])
def body_w(P):      # ผิวครึ่งขวา (x>=0)
    x, y, z = P.T; W = torso_w(P)
    nk = ss(.62, .85, y) * ss(.95, 1.15, z); W = mixw((W, 1 - nk), (chainw(y, [-9, .80, 9], ['neck1', 'neck2'], [0, .12, 0]), nk))
    # ขาหน้า
HL = [A(.22, -.80, 1.14), A(.31, -.55, .68), A(.32, -1.00, .39), A(.335, -.86, .10), A(.335, -.70, .05)]      # ขาหลัง
EAR = (B.hw((.262, -.150, .235)), B.hw((.300, -.165, .385)))
BONES = [('root', None, (0, 0, 0), (0, .3, 0))]
def bone(n, p, h, t): BONES.append((n, p, tuple(map(float, h)), tuple(map(float, t))))
bone('hips', 'root', (0, -.62, 1.17), (0, -1.02, 1.18))
SP = [(0, -.62, 1.17), (0, -.35, 1.18), (0, -.08, 1.18), (0, .18, 1.19), (0, .46, 1.20)]
for i, n in enumerate(('spine1', 'spine2', 'spine3', 'chest')): bone(n, 'hips' if i == 0 else BONES[-1][0], SP[i], SP[i + 1])
NECK = [A(0, .46, 1.20), A(0, .72, 1.32), B.HC + A(0, -.16, -.03), B.hw((0, .45, 0))]
bone('neck1', 'chest', NECK[0], NECK[1]); bone('neck2', 'neck1', NECK[1], NECK[2]); bone('head', 'neck2', NECK[2], NECK[3])
bone('jaw', 'head', B.world(B.HINGE[None])[0], B.world(B.jaw_pose(A((0, .45, -.19))))[0]); bone('tongue', 'jaw', B.world(B.jaw_pose(A((0, .10, -.14))))[0], B.world(B.jaw_pose(A((0, .42, -.14))))[0])
TB = np.linspace(0, 1, 10)
for i in range(9): bone(f'tail{i + 1}', 'hips' if i == 0 else f'tail{i}', tp(TB[i]), tp(TB[i + 1]))
for sd, m in (('R', 1), ('L', -1)):
    q = lambda p: A(*p) * A(m, 1, 1)
    bone(f'ear.{sd}', 'head', q(EAR[0]), q(EAR[1]))
    bone(f'scap.{sd}', 'chest', q((.20, .42, 1.34)), q(FC[0])); bone(f'upper.{sd}', f'scap.{sd}', q(FC[0]), q(FC[1])); bone(f'fore.{sd}', f'upper.{sd}', q(FC[1]), q(FC[2])); bone(f'wrist.{sd}', f'fore.{sd}', q(FC[2]), q(FC[3])); bone(f'paw.{sd}', f'wrist.{sd}', q(FC[3]), q((.395, .78, .08)))
    bone(f'toe_in.{sd}', f'paw.{sd}', q((.340, .77, .08)), q((.320, .90, .05))); bone(f'toe_out.{sd}', f'paw.{sd}', q((.450, .77, .08)), q((.480, .89, .05)))
    bone(f'thigh.{sd}', 'hips', q(HL[0]), q(HL[1])); bone(f'shin.{sd}', f'thigh.{sd}', q(HL[1]), q(HL[2])); bone(f'hock.{sd}', f'shin.{sd}', q(HL[2]), q(HL[3])); bone(f'foot.{sd}', f'hock.{sd}', q(HL[3]), q(HL[4]))
    bone(f'wing1.{sd}', 'chest', q(WB[0]), q(WB[1])); bone(f'wing2.{sd}', f'wing1.{sd}', q(WB[1]), q(WB[2])); bone(f'wing3.{sd}', f'wing2.{sd}', q(WB[2]), q(WB[3]))
    bone(f'scapf.{sd}', f'wing1.{sd}', q(WB[0] * .5 + WB[1] * .5), q(WB[0] * .5 + WB[1] * .5 + A(0, -.6, -.1)))
# กลุ่มขนปีก: (โคน, ปลาย) · pri1 = ปลายสุด
def path(pts, t): return np.array([np.interp(t, np.linspace(0, 1, len(pts)), [p[c] for p in pts]) for c in range(3)])
HAND = [WB[2], (WB[2] + WB[3]) / 2, WB[3]]; FORE = [WB[2], (WB[2] + WB[1]) / 2 + A(0, -.03, 0), WB[1]]
PD = [nrm(A(*v)) for v in ((.55, -.40, .74), (.68, -.62, .40), (.62, -.77, .17), (.52, -.85, .02))]
SD = [nrm(A(*v)) for v in ((.60, -.80, .04), (.45, -.87, -.20), (.10, -.92, -.38))]
for sd, m in (('R', 1), ('L', -1)):
    q = lambda p: A(*p) * A(m, 1, 1)
    for i in range(4): u = (i + .5) / 4; r = path(HAND, 1 - u); bone(f'pri{i + 1}.{sd}', f'wing3.{sd}', q(r), q(r + nrm(path(PD, u)) * 1.2))
    for i in range(3): u = (i + .5) / 3; r = path(FORE, u); bone(f'sec{i + 1}.{sd}', f'wing2.{sd}', q(r), q(r + nrm(path(SD, u)) * .8))
for n, p, h, t in (('mane_f', 'neck2', B.hw((0, -.05, .22)), B.hw((0, -.30, .40))), ('mane_b', 'neck1', (0, .80, 1.62), (0, .50, 1.72)), ('mane.R', 'neck2', (.24, .98, 1.38), (.30, .70, 1.28)), ('mane.L', 'neck2', (-.24, .98, 1.38), (-.30, .70, 1.28))): bone(n, p, h, t)
assert len(BONES) <= 90
# ---------- น้ำหนัก ----------
def seg(P, a, b): ba = b - a; t = np.clip((P - a) @ ba / (ba @ ba), 0, 1); return np.linalg.norm(P - a - t[:, None] * ba, axis=1), t
def chainw(s, knots, names, soft):      # น้ำหนักตามระยะ s บนโซ่ (knots = จุดต่อ) · soft = ครึ่งช่วงผสม
    W = {}
    for i, n in enumerate(names):
        a = 1 if i == 0 else ss(knots[i] - soft[i], knots[i] + soft[i], s); b = 0 if i == len(names) - 1 else ss(knots[i + 1] - soft[i + 1], knots[i + 1] + soft[i + 1], s); W[n] = W.get(n, 0) + np.clip(a - b, 0, 1) * np.ones(len(s))
    return W
def chain_s(P, pts):      # ระยะสะสมของจุดใกล้สุดบนเส้นหัก
    L = np.r_[0, np.cumsum([np.linalg.norm(pts[i + 1] - pts[i]) for i in range(len(pts) - 1)])]; best = np.full(len(P), 9.); s = np.zeros(len(P))
    for i in range(len(pts) - 1):
        d, t = seg(P, pts[i], pts[i + 1]); m = d < best; best = np.where(m, d, best); s = np.where(m, L[i] + t * (L[i + 1] - L[i]), s)
    return best, s, L
def mixw(*pairs):
    W = {}
    for w, m in pairs:
        for k, v in w.items(): W[k] = W.get(k, 0) + v * m
    return W
def norm_w(W):
    s = sum(W.values()); return {k: v / np.maximum(s, 1e-9) for k, v in W.items()}
def torso_w(P): return chainw(-P[:, 1], [-9, .35, .08, -.18, -.46, -.72, 9], ['neck1', 'chest', 'spine3', 'spine2', 'spine1', 'hips'], [0, .14, .12, .12, .12, .14, 0])
def body_w(P):      # ผิวครึ่งขวา (x>=0)
    x, y, z = P.T; W = torso_w(P)
    nk = ss(.62, .85, y) * ss(.95, 1.15, z); W = mixw((W, 1 - nk), (chainw(y, [-9, .80, 9], ['neck1', 'neck2'], [0, .12, 0]), nk))
    # หาง
    d, s, L = chain_s(P, T[::8]); tm = ss(-1.02, -1.16, y) * ss(.30, .18, d); W = mixw((W, 1 - tm), (chainw(s / L[-1], list(TB[:-1]) + [9], [f'tail{i}' for i in range(1, 10)], [.05] * 10), tm))
    # ขาหน้า
    d, s, L = chain_s(P, FC); fm = ss(1.14, .86, z + .25 * ss(.32, .18, x)) * ss(.10, .24, x) * ss(-.05, .15, y)
    n_ = nrm(nrm(FC[3] - FC[2]) + nrm(FC[4] - FC[3])); k = ss(.34, .24, np.linalg.norm(P - FC[3], axis=1)); s = s * (1 - k) + (L[3] + (P - FC[3]) @ n_) * k      # ข้อเท้าแบ่งด้วยระนาบ ไม่ให้น้ำหนักกระโดด
    lw = chainw(s, [-9, L[1], L[2], L[3], 9], ['upper.R', 'fore.R', 'wrist.R', 'paw.R'], [0, .09, .07, .075, 0])
    toe = ss(.76, .83, y) * ss(.22, .14, z) * ss(.15, .22, x); o = ss(.34, .45, x); lw = mixw((lw, 1 - toe), ({'toe_in.R': 1 - o, 'toe_out.R': o}, toe))
    sm = np.exp(-(((P - A(.30, .52, 1.14)) / A(.16, .22, .24)) ** 2).sum(1)) * .75 * ss(.10, .24, x) * (1 - fm)
    um = np.exp(-(((P - A(.33, .55, .98)) / A(.14, .18, .18)) ** 2).sum(1)) * .6 * ss(.14, .26, x) * (1 - fm)
    W = mixw((W, (1 - fm) * (1 - sm) * (1 - um)), (lw, fm), ({'scap.R': 1.}, sm * (1 - um)), ({'upper.R': 1.}, um))
    # ขาหลัง
    d, s, L = chain_s(P, HL); hm = ss(1.14, .80, z) * ss(.06, .22, x) * ss(-.30, -.50, y)
    lw = chainw(s, [-9, L[1], L[2], L[3], 9], ['thigh.R', 'shin.R', 'hock.R', 'foot.R'], [0, .11, .08, .05, 0])
    th = np.exp(-(((P - A(.26, -.76, 1.04)) / A(.16, .24, .24)) ** 2).sum(1)) * .8 * ss(.08, .22, x) * (1 - hm)
    W = mixw((W, (1 - hm) * (1 - th)), (lw, hm), ({'thigh.R': 1.}, th))
    # หาง: ทับท้ายสุด ให้น้ำหนักตามระยะตามแนวกลางหางล้วนๆ (ขาหลังจะได้ไม่แย่งน้ำหนักหางที่โค้งลงมา)
    W = norm_w(W); tm, tw = tail_w(P); return norm_w(mixw((W, 1 - tm), (tw, tm)))
def tail_w(P):      # → (เป็นหางแค่ไหน, น้ำหนักกระดูกหางตามระยะโค้ง)
    d = np.full(len(P), 9.); s = np.zeros(len(P))
    for i in range(len(T) - 1):
        di, t = seg(P, T[i], T[i + 1]); m = di < d; d = np.where(m, di, d); s = np.where(m, TS[i] + t * (TS[i + 1] - TS[i]), s)
    rad = np.interp(s, [0, .1, .3, .92, 1], [.150, .112, .090, .086, .055]); inside = ss(.11, .045, d - rad); tm = inside * ss(-1.04, -1.22, P[:, 1])
    tm = np.maximum(tm, ss(.14, .22, s) * ss(.16, .10, d - rad))
    return tm, chainw(s, list(TB[:-1]) + [9], [f'tail{i}' for i in range(1, 10)], [.05] * 10)
def ear_m(P): d, t = seg(P, *EAR); return ss(.17, .08, d) * ss(.02, .30, t)
def head_w(P):
    q = (P - B.HC) / B.HS; nk = ss(-.14, -.40, q[:, 1]); e = ear_m(P) * ss(.20, .27, q[:, 2])
    return norm_w({'head': (1 - nk) * (1 - e), 'neck2': nk * (1 - e), 'ear.R': e})
def frame(a, b): x = nrm(a); z = nrm(np.cross(a, b)); return np.stack([x, np.cross(z, x), z], 1)
def fold(rig, k=1.):      # → {กระดูก: ทิศหมุนรวม} ของปีกพับแนบสีข้าง (k = 0 ปีกตามท่าพัก, 1 = พับสุด)
    from gkit import rv
    G = {}; b = lambda n: rig.T[n] - rig.H[n]
    def put(n, a, f, ra, rf): M = frame(A(*a), A(*f)) @ frame(ra, rf).T; G[n] = M
    for sd, m in (('R', 1), ('L', -1)):
        q = A(m, 1, 1); qq = lambda p: A(*p) * q
        def nor(n):      # แนวตั้งฉากแผ่นขนตอนพัก (คิดแบบเดียวกับ wing.vane)
            d = nrm(b(n)); W_ = [p * q for p in WB]; side = W_[3] - W_[2] if n.startswith('pri') else W_[1] - W_[2] if n.startswith('sec') else W_[1] - W_[0]
            v = np.cross(nrm(side - d * (side @ d)), d); return v if v @ (A(-.6, -.2, .75) * q) > 0 else -v
        def flat(n, a):      # ขนหุบ: ชี้ตาม a แผ่นแนบสีข้าง หลังขนหันออก
            put(n, qq(a), qq((1, 0, .12)), b(n), nor(n))
        put(f'wing1.{sd}', qq((.36, -.93, -.04)), qq((0, -.30, -.95)), b(f'wing1.{sd}'), b(f'sec3.{sd}'))
        put(f'wing2.{sd}', qq((.10, .86, .40)), qq((0, -.99, -.10)), b(f'wing2.{sd}'), b(f'sec2.{sd}'))
        put(f'wing3.{sd}', qq((.02, -.98, .02)), qq((0, -.99, -.14)), b(f'wing3.{sd}'), b(f'pri2.{sd}'))
        for i in range(1, 5): flat(f'pri{i}.{sd}', (.12 + .006 * i, -1, -.02 - .045 * i))
        for i in range(1, 4): flat(f'sec{i}.{sd}', (.17, -1, -.16 - .07 * i))
        flat(f'scapf.{sd}', (.0, -1, -.10))
    if k < 1:
        from scipy.spatial.transform import Rotation as Rt
        G = {n: Rt.from_rotvec(Rt.from_matrix(M).as_rotvec() * k).as_matrix() for n, M in G.items()}
    return G
