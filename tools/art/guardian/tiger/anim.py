# ท่าของเสือขาวมีปีก · python anim.py = ทำ Action ใหม่ลง tiger.blend (ไม่ต้องสร้างตัวใหม่)
# ทุกท่า = ฟังก์ชันของเวลา → ชุดค่า (dict) → pose() · ขาใช้ IK ให้อุ้งเท้าติดพื้นได้
import sys, os, math, numpy as np; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from gkit import *
import rig as G_
from kit import nrm
from scipy.spatial.transform import Rotation as Rt
sn = lambda x: math.sin(TAU * x); cs = lambda x: math.cos(TAU * x); X_ = A(1, 0, 0)
def bump(t, a, b): return math.sin(math.pi * (t - a) / (b - a)) ** 2 if a < t < b else 0.
# ---------- ปีก: ท่าตั้ง = ท่าผูกกระดูก + หุบเบาๆ รอบแกนพัด (ขนอยู่ระนาบเดียว ไม่บิดรอบแกนขน) ----------
BD = {n: nrm(A(*t) - A(*h)) for n, _, h, t in G_.BONES}; UPW = A(-.6, -.2, .75)
def axrot(a, deg): return Rt.from_rotvec(nrm(a) * math.radians(deg)).as_matrix()
def fnormal(a, b): n = nrm(np.cross(BD[a], BD[b])); return n if n @ UPW > 0 else -n
NP, NS = fnormal('pri4.R', 'pri1.R'), fnormal('sec3.R', 'sec1.R')      # แนวตั้งฉากระนาบพัด
TIP = G_.WB[3] - G_.WB[0]; SB = 1 if np.cross(NP, TIP)[1] < 0 else -1      # ทิศหมุนที่ปลายปีกไปข้างหลัง
SS = 1 if (axrot(NP, 5) @ BD['pri1.R']) @ BD['pri4.R'] < BD['pri1.R'] @ BD['pri4.R'] else -1      # ทิศกางพัด
def mirM(M): S = np.diag([-1., 1, 1]); return S @ M @ S
def wings(L, P):
    c = P['w_close']
    for sd, m in (('R', 1), ('L', -1)):
        g = lambda k: P[k] + P.get(k + '_' + sd, 0.)
        up, sw, tw, el, tip, fl, fan, pit, add = (g(k) for k in ('w_up', 'w_sw', 'w_tw', 'w_el', 'w_tip', 'w_fl', 'w_fan', 'w_pit', 'w_add'))
        S = dict(wing1=rv((pit, 0, 0)) @ rv((0, 0, sw)) @ rv((0, -up - add, 0)) @ rv((tw, 0, 0)) @ axrot(NP, SB * 8 * c),
                 wing2=rv((0, -el, 0)) @ rv((tw * .35, 0, 0)) @ axrot(NP, SB * 10 * c),
                 wing3=rv((0, -tip - add * .4, 0)) @ rv((tw * .35, 0, 0)) @ axrot(NP, SB * 8 * c), scapf=np.eye(3))
        ax = g('w_ax')
        if ax: S['wing1'] = axrot(S['wing1'] @ nrm(TIP), ax) @ S['wing1']
        for k, nn, cnt in (('pri', NP, 4), ('sec', NS, 3)):
            for i in range(1, cnt + 1):
                d = BD[f'{k}{i}.R']; lag = fl * (1.2 - .2 * i) if k == 'pri' else fl * .55; lag = max(-22, min(22, lag + (add * .3 if k == 'pri' else 0)))
                a = SS * fan * (2.5 - i) * 4 - SS * c * 3.5 * (4 - i) if k == 'pri' else SS * fan * (2 - i) * 2
                S[f'{k}{i}'] = axrot(nn, a) @ axrot(np.cross(d, nn), lag)
        for n, M in S.items(): L[f'{n}.{sd}'] = M if m > 0 else mirM(M)
# ---------- ขา ----------
FC, HL = G_.FC, G_.HL
class Leg:
    def __init__(s, pts, names, sign): s.P = pts; s.N = names; s.sg = sign; e = s.elbow(pts[0], pts[2], np.linalg.norm(pts[1] - pts[0]), np.linalg.norm(pts[2] - pts[1]), X_); s.l1, s.l2 = np.linalg.norm(pts[1] - pts[0]), np.linalg.norm(pts[2] - pts[1]); s.F1 = G_.frame(e - pts[0], X_); s.F2 = G_.frame(pts[2] - e, X_)
    def elbow(s, S, W, l1, l2, lat):
        d = W - S; D = np.linalg.norm(d); u = d / D; D = min(max(D, abs(l1 - l2) + .02), l1 + l2 - .004); a = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = math.sqrt(max(l1 * l1 - a * a, 0)); p = nrm(np.cross(u, lat)) * s.sg; return S + u * a + p * h
    def solve(s, L, G, X, parent, tgt, Gm, Gp, m, clamp=1):      # tgt = จุดข้อ metacarpus→อุ้ง · Gm = ทิศรวมกระดูกข้อ, Gp = ของอุ้ง
        P = s.P; nm = s.N; S = X[nm[0]]; d1, d2 = P[1] - P[0], P[2] - P[1]; mm = A(m, 1, 1); d1, d2 = d1 * mm, d2 * mm; dm = (P[3] - P[2]) * mm; W = tgt - Gm @ dm; lat = G[parent] @ X_; goal = W.copy()
        Lm = s.l1 + s.l2; D = np.linalg.norm(W - S); a, lim = .86 * Lm, .955 * Lm
        if D > a and clamp: W = S + (W - S) / D * (a + (lim - a) * math.tanh((D - a) / (lim - a))); goal = W.copy()
        for _ in range(4):
            e = s.elbow(S, goal, s.l1, s.l2, lat); u = goal - S; D = np.linalg.norm(u)
            if D > s.l1 + s.l2 - .004: goal2 = S + u / D * (s.l1 + s.l2 - .004)
            else: goal2 = goal
            F1, F2 = s.F1, s.F2
            if m < 0: F1, F2 = G_.frame((s.F1[:, 0]) * mm, X_), G_.frame((s.F2[:, 0]) * mm, X_)
            G1 = G_.frame(e - S, lat) @ F1.T; G2 = G_.frame(goal2 - e, lat) @ F2.T; end = S + G1 @ d1 + G2 @ d2; goal = goal + (W - end)
        L[nm[0]] = G[parent].T @ G1; L[nm[1]] = G1.T @ G2; L[nm[2]] = G2.T @ Gm; L[nm[3]] = Gm.T @ Gp
FORE = {sd: Leg(FC, [f'{n}.{sd}' for n in ('upper', 'fore', 'wrist', 'paw')], 1) for sd in 'RL'}
HIND = {sd: Leg(HL, [f'{n}.{sd}' for n in ('thigh', 'shin', 'hock', 'foot')], -1) for sd in 'RL'}
# ---------- ค่าเริ่ม ----------
def base():
    P = dict(x=0, y=0, z=0, pitch=0, yaw=0, roll=0, bend=0, side=0, twist=0, breath=0, neck=0, neck_y=0, head=0, head_y=0, head_r=0, jaw=0, tongue=0, ear_R=0, ear_L=0, mane=0, mane_y=0,
             w_close=1, w_pit=0, w_ax=0, piv_y=-.10, clamp=1, rel=0, w_up=0, w_sw=0, w_tw=0, w_el=0, w_tip=0, w_fl=0, w_fan=0, w_add=0)
    for i in range(9): P[f'tp{i}'] = 0; P[f'ty{i}'] = 0
    for k in ('FR', 'FL', 'HR', 'HL'):
        for q in ('x', 'y', 'z', 'pp', 'mp', 'toe', 'spread', 'air', 'scap'): P[k + q] = 0.
    return P
PIV = A(0, -.10, 1.15)
def pose(R, P):
    L = {}; body = rv((0, 0, P['yaw'])) @ rv((P['pitch'], P['roll'], 0))
    b, sd_, tw = P['bend'], P['side'], P['twist']      # bend + = หลังโก่ง (รวบตัว)
    L['hips'] = body @ rv((b, -tw * .5, -sd_))
    for n, k in (('spine1', .2), ('spine2', .3), ('spine3', .25), ('chest', .25)): L[n] = rv((-2 * b * k + (P['breath'] if n == 'spine3' else -P['breath'] * .5 if n == 'chest' else 0), tw * k, 2 * sd_ * k))
    piv = A(0, P['piv_y'], 1.15); H = R.H['hips']; loc = piv + body @ (H - piv) - H + A(P['x'], P['y'], P['z'])
    G, X = R.fk(L, loc); gc = G['chest']
    L['neck1'] = rv((P['neck'] * .5, 0, P['neck_y'] * .45)); L['neck2'] = rv((P['neck'] * .5, 0, P['neck_y'] * .55))
    gn = gc @ L['neck1'] @ L['neck2']; want = rv((0, 0, P['head_y'] + P['yaw'])) @ rv((P['head'], P['head_r'], 0)); L['head'] = gn.T @ want
    L['jaw'] = rv((-P['jaw'], 0, 0)); L['tongue'] = rv((P['tongue'], 0, 0))
    for s, m in (('R', 1), ('L', -1)):
        L[f'ear.{s}'] = rv((P['ear_' + s], -m * P['ear_' + s] * .4, 0))
        L[f'mane.{s}'] = rv((P['mane'] * .6, 0, m * P['mane'] * .5 + P['mane_y']))
    L['mane_f'] = rv((P['mane'], 0, P['mane_y'])); L['mane_b'] = rv((P['mane'] * .7, 0, P['mane_y'] * .7))
    for i in range(9): L[f'tail{i + 1}'] = rv((P[f'tp{i}'], 0, P[f'ty{i}']))
    for s, m in (('R', 1), ('L', -1)):
        k = 'F' + s; L[f'scap.{s}'] = rv((P[k + 'scap'] + 24 * P[k + 'y'], 0, 0))      # สะบักเลื่อนตามระยะเอื้อม
    G, X = R.fk(L, loc)
    for s, m in (('R', 1), ('L', -1)):
        for pre, leg, pts, par in (('F', FORE[s], FC, 'chest'), ('H', HIND[s], HL, 'hips')):
            k = pre + s; rest = pts[3] * A(m, 1, 1); off = A(m * P[k + 'x'], P[k + 'y'], P[k + 'z']); air = P[k + 'air']
            root = f'scap.{s}' if pre == 'F' else 'hips'
            # อยู่กลางอากาศ: เป้าเกาะตามลำตัว
            anchor = R.H[leg.N[0]]
            if P['rel']: off = off + A(0, X[leg.N[0]][1] - anchor[1], 0)      # ระยะหน้าหลังวัดจากไหล่/สะโพก
            bodyT = X[leg.N[0]] + G[root] @ (rest + off - anchor); tgt = lerp(rest + off, bodyT, air)
            Ga = lerp(np.eye(3), np.eye(3), 0); follow = Rt.from_rotvec(Rt.from_matrix(G[root]).as_rotvec() * air).as_matrix()
            Gm = follow @ rv((P[k + 'mp'], 0, 0)); Gp = follow @ rv((P[k + 'pp'], 0, 0))
            low = tgt[2] + min((Gp @ A(0, y_, -.097))[2] for y_ in (-.07, .19))      # กันนิ้ว/ส้นจมพื้น
            if low < 0: tgt = tgt - A(0, 0, low)
            leg.solve(L, G, X, root, tgt, Gm, Gp, m, P['clamp'])
            t = P[k + 'toe']; sp = P[k + 'spread']
            L[f'toe_in.{s}' if pre == 'F' else 'x'] = rv((-t, 0, m * sp)); L[f'toe_out.{s}' if pre == 'F' else 'x'] = rv((-t, 0, -m * sp))
    L.pop('x', None)
    wings(L, P); return L, loc
# หางส่ายเป็นคลื่น: โคน → ปลาย ตามหลังกันทีละข้อ
def tail(P, u, ay, ap, lag=.09, base_p=0., curl=0.):
    for i in range(9): k = .45 + .09 * i; P[f'ty{i}'] += ay * k * sn(u - lag * i); P[f'tp{i}'] += ap * k * sn(u - lag * i + .25) + base_p * (1 if i < 3 else 0) + curl * (i > 5)
# ---------- idle ----------
STANCE = dict(FRx=.02, FRy=.10, FLx=.015, FLy=-.02, HRx=.04, HRy=-.03, HLx=.03, HLy=.09)
def idle(t):
    u = t / 3.; P = base(); P.update(STANCE); br = sn(2 * u)
    P.update(z=-.035 + .009 * sn(2 * u - .08), x=.035 * sn(u), y=.015 * sn(u + .25), roll=1.4 * sn(u - .05), yaw=1.2 * sn(u + .1), pitch=.6 * sn(2 * u - .15), side=2.0 * sn(u - .1), twist=-1.2 * sn(u - .15), breath=1.3 * br,
             neck=2.2 * sn(2 * u - .16) - 2, neck_y=6 * sn(u - .12), head=-1 + 2.0 * sn(2 * u - .28) + 2.5 * bump(t, .5, 1.5), head_y=10 * sn(u - .18), head_r=4 * bump(t, 1.7, 2.9), jaw=-5 + 2.2 * sn(2 * u - .1),
             mane=1.4 * sn(2 * u - .3), mane_y=1.0 * sn(u - .35), FRscap=1.6 * sn(u + .25), FLscap=-1.6 * sn(u + .25))
    P['ear_R'] = -16 * bump(t, 1.90, 2.12) + 9 * bump(t, 2.10, 2.36); P['ear_L'] = -12 * bump(t, .72, .98)
    sh = bump(t, 1.05, 2.0); P['w_add'] = 2.2 * sn(2 * u - .2) + 9 * bump(t, 1.12, 1.55) - 4 * bump(t, 1.5, 1.95); P['w_close'] = 1 - .5 * sh
    P['w_add_L'] = 1.2 * sn(u - .3) * bump(t, .2, 2.8); tail(P, u, 9, 2.4, .085); P['ty7'] += 7 * sn(2 * u - .7); P['ty8'] += 9 * sn(2 * u - .82)
    return P
def mixP(a, b, k): return {n: a.get(n, 0) + (b.get(n, 0) - a.get(n, 0)) * k for n in set(a) | set(b)}
# ---------- fly ----------
def warp(p): p = p % 1; return p / .45 * .5 if p < .45 else .5 + (p - .45) / .55 * .5      # กดปีก 45%
def beat(P, p, amp, mid, fold=.3, k=1.):
    q = warp(p); up = max(0, -sn(q))      # up > 0 ช่วงยกปีก
    P['w_close'] = 9 * fold * warp_up(q); P['w_up'] = mid + amp * cs(warp(p))
    P['w_el'] = k * 13 * sn(warp(p - .07) - .02); P['w_tip'] = k * 20 * sn(warp(p - .13)); P['w_fl'] = k * 17 * sn(warp(p - .19)); P['w_tw'] = k * (-11 * max(0, sn(q)) ** 2 + 13 * up ** 2); P['w_fan'] = k * 1.4 * sn(warp(p - .04))
def warp_up(q): return max(0, -sn(q - .02)) ** 2
def fly(t):
    p = t / 1.2; P = base(); beat(P, p, 46, -36)
    P.update(z=.04 - .13 * cs(p - .07), y=.03 * sn(p - .1), pitch=5 + 3.5 * sn(p - .12), bend=4 * sn(p - .2), breath=1.5 * sn(p), neck=-4 - 3.5 * sn(p - .22), head=1 + 2.5 * sn(p - .34), jaw=2 + 3 * sn(p - .4), mane=6 * sn(p - .4), ear_R=-12 + 3 * sn(p - .5), ear_L=-12 + 3 * sn(p - .55))
    for s, o in (('R', 0.), ('L', .06)):
        a = sn(p - .25 - o)
        P.update({f'F{s}air': 1, f'F{s}y': .24 + .09 * a, f'F{s}z': .40 + .07 * sn(p - .35 - o), f'F{s}x': .02, f'F{s}mp': -48 + 10 * sn(p - .4 - o), f'F{s}pp': -68 + 12 * sn(p - .48 - o), f'F{s}toe': 14, f'F{s}scap': 5 * a,
                  f'H{s}air': 1, f'H{s}y': -.46 - .09 * sn(p - .35 - o), f'H{s}z': .34 + .09 * sn(p - .45 - o), f'H{s}mp': -48 + 11 * sn(p - .5 - o), f'H{s}pp': -72 + 12 * sn(p - .58 - o)})
    for i in range(9): P[f'ty{i}'] = 6 * (.4 + .1 * i) * sn(p - .08 * i); P[f'tp{i}'] = (13 if i < 2 else 3 if i < 5 else -5) + 8 * (.35 + .1 * i) * sn(p - .2 - .095 * i)
    return P
# ---------- flap: ลอยตั้งตัว → ง้างสุด → กวาดปีกมหึมาไปข้างหน้า → กลับ ----------
def hoverP(u):
    P = base(); beat(P, u, 30, -28, .08, .7)
    P.update(pitch=30, z=.24 - .07 * cs(u - .07), y=-.04, bend=-3, neck=-12, head=-4, jaw=3, ear_R=-8, ear_L=-8)
    for s, o in (('R', 0.), ('L', .08)): P.update({f'F{s}air': 1, f'F{s}y': .10 + .05 * sn(u - .3 - o), f'F{s}z': .22 + .04 * sn(u - .4 - o), f'F{s}mp': -30, f'F{s}pp': -45, f'F{s}toe': 8, f'H{s}air': 1, f'H{s}y': .02 + .05 * sn(u - .45 - o), f'H{s}z': .20, f'H{s}mp': -12 + 6 * sn(u - .5 - o), f'H{s}pp': -30 + 8 * sn(u - .6 - o)})
    for i in range(9): P[f'tp{i}'] = (-12 if i < 3 else -2) + 6 * (.4 + .1 * i) * sn(u - .1 * i); P[f'ty{i}'] = 7 * (.4 + .1 * i) * sn(u - .09 * i - .2)
    return P
def keys(f, *k): return float(K(f, *k))      # f = เลขเฟรม
def flap(t):
    f = t * 30; P = hoverP(0.); H0 = dict(P)
    def k(n, lag, *kk): P[n] = keys(f - lag, (0, H0[n]), *kk, (48 - lag, H0[n]))
    k('w_up', 0, (8, -26), (19, 22), (22, 20), (27, -30), (31, -62), (35, -64), (42, -22))
    k('w_pit', 0, (8, 0), (19, -54), (22, -50), (29, -6), (36, 0)); k('w_ax', 0, (8, 0), (19, 30), (23, 28), (32, 0))
    k('w_sw', 0, (8, 4), (20, -16), (23, -14), (31, 40), (35, 40), (42, 10))
    k('w_el', 1, (8, -6), (20, 6), (27, 15), (33, -4), (40, -6))
    k('w_tip', 2, (9, 10), (20, -12), (28, 24), (33, 22), (39, -12))
    k('w_fl', 3, (10, 8), (20, -10), (28, 20), (33, 17), (39, -10))
    k('w_fan', 0, (8, .2), (20, 1.6), (31, 1.7), (40, .4)); k('w_close', 0, (8, 1.2), (18, 0), (36, 0))
    k('w_tw', 0, (10, 8), (20, 4), (27, -18), (33, -6), (40, 8))
    k('pitch', 0, (8, 25), (21, 47), (24, 45), (31, 19), (36, 22))
    k('y', 0, (8, -.08), (21, -.22), (31, .14), (37, .08)); k('z', 0, (9, .12), (21, .36), (31, .13), (38, .20))
    k('bend', 0, (20, -10), (31, 10), (38, 4)); k('neck', 1, (8, -20), (21, -6), (24, -8), (31, -27), (38, -17))
    k('head', 2, (8, -13), (21, 12), (31, -12), (38, -1)); k('jaw', 1, (12, 0), (22, 9), (29, 38), (36, 32), (44, 4))
    k('mane', 3, (20, -8), (31, 12), (38, -5)); k('ear_R', 0, (20, 3), (29, -30), (38, -20)); P['ear_L'] = P['ear_R']
    for s_, o in (('R', 0), ('L', 1)):
        k(f'F{s_}y', o, (20, -.06), (31, .34), (37, .24)); k(f'F{s_}z', o, (20, .46), (31, .20), (38, .20)); k(f'F{s_}mp', o, (20, -62), (31, 8), (38, -10)); k(f'F{s_}pp', o + 1, (20, -74), (31, 14), (38, -10))
        k(f'F{s_}toe', o, (20, 20), (29, -16), (39, 0)); k(f'F{s_}spread', o, (18, 0), (29, 9), (40, 0)); k(f'F{s_}x', o, (20, .10), (31, .05)); k(f'H{s_}y', o + 2, (20, .24), (31, -.20), (37, -.08))
    for i in range(9): P[f'tp{i}'] += keys(f - i, (0, 0), (6, 0), (19, -6), (27, 12), (33, -6), (39, 0))
    return P
# ---------- land ----------
def land(t):
    f = t * 30; F = fly(0.); I = idle(0.); P = dict(I)
    def k(n, lag, *kk): P[n] = keys(f - lag, *kk)
    k('z', 0, (0, .95), (5, .55), (10, .16), (14, -.04), (19, -.205), (25, .0), (30, I['z']))
    k('y', 0, (0, -.06), (9, -.14), (18, .05), (24, -.01), (30, I['y']))
    k('pitch', 0, (0, 18), (5, 30), (10, 28), (14, 10), (18, -5), (24, 3), (30, I['pitch']))
    k('bend', 0, (0, 0), (9, -4), (18, 10), (24, -3), (30, 0))
    k('neck', 1, (0, -6), (6, -18), (12, -8), (19, -22), (25, 4), (29, I['neck']))
    k('head', 2, (0, 0), (6, -12), (12, -4), (18, -12), (23, 6), (27, I['head']))
    k('jaw', 1, (0, 4), (9, 14), (18, 16), (28, I['jaw'])); k('mane', 3, (0, 2), (9, 9), (15, -4), (20, 11), (24, -4), (27, I['mane']))
    k('ear_R', 0, (0, -12), (18, -22), (28, I['ear_R'])); k('ear_L', 1, (0, -12), (18, -22), (28, I['ear_L']))
    # ปีก: กางกว้างออกข้าง หน้าท้องปีกหันหน้า ปลายขึ้น · ตบเบรกสั้นๆ สองครั้ง ไม่เลยไปหน้าจมูก
    k('w_close', 0, (0, F['w_close']), (5, 0), (20, 0), (29, 1))
    k('w_up', 0, (0, F['w_up']), (4, 2), (8, -28), (12, 0), (16, -28), (20, -8), (25, 3), (29, 0))
    k('w_pit', 0, (0, 0), (5, -18), (10, -18), (15, -6), (20, 0), (29, 0)); k('w_ax', 0, (0, 0), (5, 48), (16, 44), (22, 16), (28, 0)); k('w_sw', 0, (0, 0), (5, -4), (8, 6), (12, -6), (16, 6), (21, -3), (29, 0))
    k('w_el', 1, (0, F['w_el']), (5, 6), (9, -10), (13, 8), (17, -10), (22, 5), (28, 0))
    k('w_tip', 2, (0, F['w_tip']), (5, -8), (9, 16), (13, -10), (17, 14), (22, -6), (27, 0))
    k('w_fl', 3, (0, F['w_fl']), (5, -6), (9, 14), (13, -10), (17, 12), (21, -5), (26, 0))
    k('w_fan', 0, (0, F['w_fan']), (5, 1.6), (18, 1.2), (27, 0))
    P['w_add'] = I['w_add']; P['w_add_L'] = I.get('w_add_L', 0); P['w_tw'] = keys(f, (0, F['w_tw']), (6, 0))
    for sd, o in (('R', 0), ('L', 1)):
        for pre, tc in (('H', 10), ('F', 15)):
            n = pre + sd; tc += o; gy = I[n + 'y']
            P[n + 'air'] = 1 - ss(tc - 7, tc, f)
            P[n + 'y'] = keys(f, (0, F[n + 'y']), (tc - 5, gy + (.12 if pre == 'F' else .08)), (tc, gy), (30, gy))
            P[n + 'z'] = keys(f, (0, F[n + 'z']), (tc - 6, .36), (tc - 3, .20), (tc, 0), (30, 0))
            P[n + 'x'] = keys(f, (0, F[n + 'x']), (tc, I[n + 'x']), (30, I[n + 'x']))
            for q in ('mp', 'pp'): P[n + q] = keys(f, (0, F[n + q]), (tc - 5, -8 if pre == 'F' else 0), (tc, 0), (30, 0))
            P[n + 'toe'] = keys(f, (0, F[n + 'toe']), (tc - 3, -16), (tc + 2, 0), (30, 0)); P[n + 'spread'] = keys(f, (tc - 6, 0), (tc - 2, 9), (tc + 5, 0))
        P[f'F{sd}scap'] = I[f'F{sd}scap'] + keys(f - o, (13, 0), (18, -9), (26, 0))
    for i in range(9):
        w = ss(17 + .5 * i, 25 + .6 * i, f); P[f'ty{i}'] = lerp(F[f'ty{i}'], I[f'ty{i}'], w); P[f'tp{i}'] = lerp(F[f'tp{i}'], I[f'tp{i}'], w) + keys(f - i, (0, 0), (7, -13), (14, -4), (19, 9), (23, 0)) * (1 - ss(27, 30, f))
    return P
# ---------- run: ควบจริง 20 เฟรม · ทางเดินอุ้งเท้าเป็นวงปิด (สไปลน์คาบ) เทียบไหล่/สะโพก ----------
from scipy.interpolate import CubicSpline
def loopspline(pts):      # pts = [(u 0..1, y, z, mp, pp)]
    q = np.array(pts, float); q = np.r_[q, q[:1] + [1, 0, 0, 0, 0]]; c = CubicSpline(q[:, 0], q[:, 1:], bc_type='periodic'); u = np.arange(200) / 200; v = c(u); k = np.fft.rfftfreq(200, 1 / 200)
    v = np.fft.irfft(np.fft.rfft(v, axis=0) * np.exp(-(k / 5.0) ** 4)[:, None], 200, axis=0); v = np.r_[v, v[:1]]; return lambda x: np.array([np.interp(x, np.r_[u, 1], v[:, j]) for j in range(4)])
# u = เวลาหลังแตะพื้น · y เทียบข้อต้นขา · z = ความสูงอุ้งจากพื้น
HPATH = loopspline([(0, .48, 0, 8, 0), (.11, -.04, 0, -6, 0), (.21, -.56, .0, -28, -8), (.31, -.86, .22, -50, -52), (.40, -.96, .46, -54, -64), (.53, -.55, .42, -30, -40), (.68, -.02, .30, -6, -14), (.82, .46, .26, 14, 4), (.92, .60, .13, 14, 8)])
FPATH = loopspline([(0, .42, 0, 12, 0), (.11, -.01, 0, -8, 0), (.23, -.48, .0, -42, -6), (.33, -.48, .16, -68, -60), (.45, -.28, .20, -48, -48), (.58, .02, .28, -26, -26), (.71, .36, .42, 6, -6), (.84, .66, .48, 34, 14), (.93, .63, .22, 30, 12)])
RPAW = dict(F=.14, H=-.06)      # ตำแหน่งอุ้งท่าพักเทียบข้อต้นขา
def run(t):
    p = t / (20 / 30); P = base(); g = cs(p - .87)      # g = 1 ลอยรวบตัว · -1 ลอยเหยียดสุด (p≈.37)
    P.update(clamp=0, rel=1, pitch=2.5 * g, bend=11.5 * g, z=-.185 + .06 * cs(p - .36) + .012 * cs(2 * (p - .36)), twist=2.0 * sn(p - .05), side=1.2 * sn(p - .15), neck=-12 + 8 * g, head=-4 + 1.5 * sn(p - .3), jaw=9 + 4 * sn(p - .4), tongue=2 * sn(p - .5),
             ear_R=-18 + 4 * sn(p - .5), ear_L=-18 + 4 * sn(p - .58), mane=7 * sn(p - .55))
    lag = 3 / 20; a = p - lag
    P.update(w_close=1.0, w_pit=12, w_sw=-22, w_up=10 + 8 * sn(a - .1), w_el=4 * sn(a - .22), w_tip=6 * sn(a - .3), w_fl=8 * sn(a - .38))
    for k, ph, path in (('HR', .00, HPATH), ('HL', .08, HPATH), ('FR', .42, FPATH), ('FL', .52, FPATH)):
        u = (p - ph) % 1; y, z, mp, pp = path(u); P[k + 'y'] = y - RPAW[k[0]]; P[k + 'z'] = .5 * (z + math.sqrt(z * z + .0004)) - .01; P[k + 'mp'] = mp; P[k + 'pp'] = pp; P[k + 'x'] = -.02
        P[k + 'toe'] = -9 * bump((u + .1) % 1, 0, .22) + 20 * bump(u, .2, .55); P[k + 'spread'] = 7 * bump((u + .12) % 1, 0, .3)
        if k[0] == 'F': P[k + 'scap'] = 6 * sn(u + .2)
    for i in range(9): P[f'tp{i}'] = (-13 if i < 2 else -4 if i < 4 else -2) + 11 * (.4 + .08 * i) * sn(p - .35 - .09 * i); P[f'ty{i}'] = 4 * sn(p - .09 * i)
    return P
# ---------- roar ----------
def roar(t):
    P = idle(0.)
    def d(k, lag, *keys): P[k] = P.get(k, 0) + float(K(t - lag, (0, 0), *keys))
    d('y', 0, (.38, -.15), (.64, .07), (.90, .05), (1.15, .04), (1.42, 0))
    d('z', 0, (.38, -.13), (.64, -.04), (.9, -.06), (1.18, -.05), (1.44, 0))
    d('pitch', 0, (.38, -3), (.64, 4), (1.1, 3), (1.42, 0))
    d('bend', 0, (.38, 8), (.64, -4), (1.1, -2), (1.42, 0))
    d('neck', .02, (.36, -28), (.62, 17), (.78, 13), (1.10, 13), (1.44, 0))
    d('head', .05, (.34, -12), (.60, 26), (.74, 19), (1.10, 20), (1.30, -5), (1.46, 0))
    d('jaw', .02, (.20, -4), (.38, 4), (.62, 47), (.80, 43), (1.08, 44), (1.34, -2), (1.46, 0))
    d('tongue', .08, (.62, 9), (1.1, 6), (1.4, 0))
    for s, o in (('R', 0.), ('L', .05)):
        d('ear_' + s, o, (.36, -10), (.62, -30), (1.15, -26), (1.42, 0))
        d(f'F{s}scap', o, (.38, -9), (.62, 7), (1.1, 4), (1.40, 0))
        d(f'F{s}toe', o, (.45, 0), (.64, 0), (1.45, 0))
    d('mane', .10, (.36, -7), (.66, 14), (.90, 6), (1.12, 9), (1.34, -5), (1.48, 0))
    d('w_close', 0, (.30, 0), (.44, -.2), (.70, -1), (1.05, -.9), (1.44, 0))
    P['w_up'] = float(K(t, (0, 0), (.42, -14), (.70, 6), (1.05, -2), (1.44, 0))); P['w_sw'] = float(K(t, (0, 0), (.42, -10), (.72, 16), (1.08, 12), (1.44, 0)))
    P['w_tip'] = float(K(t - .06, (0, 0), (.42, -14), (.66, -20), (.86, 12), (1.10, -4), (1.40, 0))); P['w_fl'] = float(K(t - .10, (0, 0), (.42, -8), (.66, -16), (.88, 10), (1.12, -4), (1.40, 0))); P['w_fan'] = float(K(t, (0, 0), (.70, 1.6), (1.1, 1.2), (1.44, 0)))
    d('w_add', 0, (.38, -7), (.66, 6), (1.1, 2), (1.44, 0))
    tr = ss(.62, .76, t) * (1 - ss(1.04, 1.24, t)); z = math.sin(t * TAU * 9.5); z2 = math.sin(t * TAU * 8.2 + 1.3)
    P['head'] += .9 * tr * z; P['head_r'] += .8 * tr * z2; P['jaw'] += 1.0 * tr * z2; P['breath'] += .5 * tr * z; P['w_add'] += .5 * tr * z2; P['mane'] += 1.0 * tr * z2; P['z'] += .004 * tr * z
    for i in range(9): P[f'tp{i}'] += float(K(t - .032 * i, (0, 0), (.38, 7), (.66, -12), (.90, 2), (1.10, -3), (1.34, 0))); P[f'ty{i}'] += float(K(t - .04 * i, (0, 0), (.40, -7), (.70, 10), (.95, -8), (1.14, 0)))
    return P
# ---------- claw ----------
def claw(t):
    f = t * 30; P = idle(0.); I = dict(P)
    def d(n, lag, *kk): P[n] = I.get(n, 0) + keys(f - lag, (0, 0), *kk)
    P['piv_y'] = keys(f, (0, -.10), (7, .32), (32, .32), (40, -.10))
    d('pitch', 0, (10, 14), (13, 15), (18, -3), (22, -8), (28, -2), (33, 1), (39, 0))
    d('bend', 0, (10, -8), (13, -9), (18, 5), (22, 8), (28, 1), (37, 0))
    d('z', 0, (10, -.07), (13, -.07), (18, -.12), (22, -.22), (27, -.13), (33, -.08), (39, 0))
    d('y', 0, (10, -.17), (13, -.19), (18, .08), (22, .17), (28, .08), (33, .03), (39, 0))
    d('x', 0, (9, -.09), (13, -.09), (19, -.02), (23, -.09), (29, .08), (34, .03), (39, 0))
    d('side', 0, (10, -7), (13, -8), (18, 9), (22, 10), (27, -4), (31, -6), (38, 0))
    d('yaw', 0, (10, -4), (13, -5), (18, 5), (23, 5), (29, -4), (38, 0))
    d('twist', 1, (10, -8), (13, -9), (18, 8), (23, 6), (29, -6), (38, 0))
    d('neck', 1, (10, -20), (13, -21), (19, -16), (23, -20), (29, -8), (38, 0))
    d('neck_y', 1, (10, 10), (13, 12), (19, 14), (23, 10), (29, -6), (38, 0))
    d('head', 1, (10, 0), (13, 2), (19, -10), (23, -14), (29, -2), (38, 0))
    d('head_y', 0, (9, 20), (13, 24), (18, 24), (23, 16), (29, -10), (32, -8), (38, 0))
    d('jaw', 1, (5, 4), (11, 28), (17, 38), (22, 14), (28, 30), (38, 0))
    d('mane', 3, (10, -7), (18, 12), (23, -6), (29, 9), (36, 0))
    d('ear_R', 0, (9, -24), (30, -20), (39, 0)); d('ear_L', 1, (9, -24), (30, -20), (38, 0))
    def paw(n, sgn, pts, mp, pp):      # ทางอุ้งเท้าในพิกัดโลก (จุดข้อ metacarpus→อุ้ง)
        rx = .395 * sgn; home = (rx + sgn * I[n + 'x'], .69 + I[n + 'y'], .10); P_ = [(0, home)] + [(a, home if b is None else b) for a, b in pts] + [(40, home)]
        v = K(f, *P_); P[n + 'x'] = sgn * (v[0] - rx); P[n + 'y'] = v[1] - .69; P[n + 'z'] = max(0., v[2] - .10)
        P[n + 'mp'] = keys(f, (0, 0), *mp, (40, 0)); P[n + 'pp'] = keys(f, (0, 0), *pp, (40, 0))
    paw('FR', 1, [(2, None), (6, (.55, .90, .80)), (10, (.56, .72, 1.98)), (13, (.58, .66, 2.08)), (15.5, (.42, 1.30, 1.28)), (18, (.0, 1.34, .52)), (21, (.06, 1.20, .10)), (31, (.06, 1.20, .10)), (34, (.30, 1.04, .34)), (37, None)],
        [(3, 0), (6, 30), (10, 112), (13, 124), (15.5, 70), (18, 10), (21, 0), (31, 0), (34, -22), (37, 0)], [(3, 0), (10, 70), (13, 88), (15.5, 30), (18, -26), (21, 0), (31, 0), (34, -20), (37, 0)])
    paw('FL', -1, [(23, None), (26.5, (-.60, 1.14, .62)), (29, (-.24, 1.28, .94)), (31.5, (.08, 1.14, .80)), (34, (-.20, .90, .34)), (36, None)],
        [(23, 0), (26, 40), (28.5, 55), (31, 20), (34, -10), (36, 0)], [(23, 0), (26, 20), (28.5, 10), (31, -25), (34, -20), (36, 0)])
    P['FRtoe'] = keys(f, (0, 0), (5, 0), (10, -24), (15, -20), (19, 8), (23, 0), (40, 0)); P['FRspread'] = keys(f, (0, 0), (5, 0), (10, 13), (16, 12), (22, 0), (40, 0))
    P['FLtoe'] = keys(f, (0, 0), (23, 0), (27, -20), (31, 6), (35, 0), (40, 0)); P['FLspread'] = keys(f, (0, 0), (23, 0), (27, 11), (34, 0), (40, 0))
    d('FRscap', 0, (10, 12), (13, 14), (18, -8), (23, -4), (30, 0)); d('FLscap', 0, (23, 0), (27, 10), (31, -6), (36, 0))
    d('w_close', 0, (10, -.6), (13, -.8), (16, -1), (24, -.6), (34, 0))
    d('w_up', 0, (9, 6), (13, 10), (17, 16), (22, 6), (28, -4), (32, -10), (39, 0))
    d('w_sw', 0, (10, -12), (13, -13), (17, -4), (24, -8), (38, 0)); d('w_fan', 0, (13, .4), (17, 1.6), (24, .8), (36, 0))
    d('w_el', 1, (10, 5), (17, -10), (22, 6), (30, -3), (37, 0)); d('w_tip', 2, (10, 8), (17, -18), (22, 12), (28, -8), (35, 0)); d('w_fl', 3, (10, 6), (17, -16), (22, 10), (28, -7), (35, 0))
    for i in range(9): P[f'ty{i}'] += keys(f - i, (0, 0), (10, 11), (18, -15), (24, 7), (29, -5), (31, 0)); P[f'tp{i}'] += keys(f - i, (0, 0), (10, -7), (18, 9), (25, -4), (31, 0))
    return P
# ยกหางไม่ให้จมพื้น (แตะเฉพาะกระดูกหาง): ท่า → (องศาต่อท่อน tail2..4, จุดคุมตามเฟรม)
TAILUP = dict(land=(12.5, ((8, 0), (15, .55), (19, 1.), (22, .92), (25, .25), (29, 0))), roar=(2.6, ((3, 0), (10, 1.), (13, 1.), (20, 0))))
def liftTail(F, k):
    if k not in TAILUP: return
    deg, pts = TAILUP[k]
    for i, (L, loc) in enumerate(F):
        w = keys(i, (0, 0), *pts, (len(F) - 1, 0))
        for b in ('tail2', 'tail3', 'tail4'): L[b] = np.array(rv((-deg * float(w), 0, 0))) @ np.array(L[b])
CL = dict(idle=(3.0, idle, True), fly=(1.2, fly, True), flap=(1.6, flap, False), land=(1.0, land, False), run=(20 / 30, run, True), roar=(1.6, roar, False), claw=(40 / 30, claw, False))
# เกลี่ยค่าท่าตามเวลาเล็กน้อย (เฉพาะท่าครั้งเดียว) ให้ความเร่งนุ่ม · เฟรมต้น/ท้ายคงเดิม
def bake(R, d, f, lp, k_=''):
    n = round(d * 30); Ps = [f(i / 30) for i in range(n + (0 if lp else 1))]
    if not lp:
        m = len(Ps); Q = []
        for i in range(m): Q.append(Ps[i] if i in (0, m - 1) else {k: sum(Ps[min(max(i + j, 0), m - 1)].get(k, 0) * w for j, w in ((-2, .08), (-1, .22), (0, .40), (1, .22), (2, .08))) for k in Ps[i]})
        Ps = Q
    def make(Ps):
        F = [pose(R, P) for P in Ps]
        if k_ == 'land':      # ก่อนแตะพื้น: ไล่มุมข้อจากท่าบินไปท่าแตะพื้นตรงๆ (นุ่มกว่า IK)
            for k, tc in (('HR', 10), ('HL', 11), ('FR', 15), ('FL', 16)):
                for b in LEGB[k[0]]:
                    nm = f'{b}.{k[1]}'; q = Rt.from_matrix(np.array([F[0][0][nm], F[tc][0][nm], F[tc + 1][0][nm]])); d_ = (q[0].inv() * q[1]).as_rotvec(); v_ = (q[1].inv() * q[2]).as_rotvec() * tc
                    for i in range(1, tc): x = i / tc; F[i][0][nm] = (q[0] * Rt.from_rotvec(d_ * (3 - 2 * x) * x * x + v_ * (x - 1) * x * x)).as_matrix()      # เข้าจุดแตะด้วยความเร็วต่อเนื่อง
        limit(F, lp, k_); return F
    F = make(Ps)
    Ps = [dict(P) for P in Ps]
    for _ in range(6):      # ยกอุ้งที่จมพื้นแล้วทำท่าใหม่
        need = np.array([[under(R, L, loc, k, .05 * min(1, max(0, P[k + 'z'] - .02) / .05)) for k in PAWK] for (L, loc), P in zip(F, Ps)])
        if not lp: need[0] = need[-1] = 0
        if need.max() < .006: break
        need = np.maximum(need, .6 * np.maximum(np.roll(need, 1, 0), np.roll(need, -1, 0)))
        if not lp: need[0] = need[-1] = 0
        for P, q in zip(Ps, need):
            for k, v in zip(PAWK, q): P[k + 'z'] += float(v)
        F = make(Ps)
    return F
PAWK = ('FR', 'FL', 'HR', 'HL')
LEGB = dict(F=('upper', 'fore', 'wrist', 'paw'), H=('thigh', 'shin', 'hock', 'foot'))
def under(R, L, loc, k, marg=0.):      # อุ้ง/นิ้วจมพื้นลึกเท่าไร
    G, X = R.fk(L, loc); s = k[1]; m = 1 if s == 'R' else -1; paw = ('paw.' if k[0] == 'F' else 'foot.') + s; low = [X[paw][2] + (G[paw] @ A(0, y, -.095))[2] for y in (-.07, .19)]
    if k[0] == 'F': low += [X[b][2] + (G[b] @ (A(0, .93, .012) * 1 + A(m * x, 0, 0) - R.H[b]))[2] for b, x in ((f'toe_in.{s}', .32), (f'toe_out.{s}', .48))]
    return max(0., marg - min(low))
# กันข้อขากระตุก: เฟรมที่ความเร็วหมุนเปลี่ยนเกินกำหนด ดึงเข้าหาค่ากลางของเฟรมข้างเคียง
def limit(F, lp, act):
    m = len(F)
    for b in ('upper', 'fore', 'wrist', 'paw', 'thigh', 'shin', 'hock', 'foot', 'scap'):
        for sd in 'RL':
            nm = f'{b}.{sd}'; lim = 12.5 if (act == 'claw' and sd == 'R' and b in ('upper', 'fore', 'wrist', 'paw')) else 7.2
            q = Rt.from_matrix(np.array([x[0].get(nm, np.eye(3)) for x in F]))
            for _ in range(400):
                nx = q[(np.arange(m) + 1) % m]; th = (q.inv() * nx).magnitude() * 180 / math.pi
                if not lp: th = th[:-1]
                j = np.abs(np.diff(np.r_[th, th[:1]] if lp else th)); bad = np.nonzero(j > lim)[0]
                if not len(bad): break
                w = np.zeros(m)
                for i in bad: w[(i + 1) % m] = .5; w[i % m] = max(w[i % m], .2); w[(i + 2) % m] = max(w[(i + 2) % m], .2)
                if not lp: w[0] = w[-1] = 0
                a, c = q[np.arange(m) - 1], q[(np.arange(m) + 1) % m]; mid = a * Rt.from_rotvec((a.inv() * c).as_rotvec() * .5); q = q * Rt.from_rotvec((q.inv() * mid).as_rotvec() * w[:, None])
            for x, M in zip(F, q.as_matrix()): x[0][nm] = M
def build(ob):
    R = Rig(ob)
    for k, (d, f, lp) in CL.items():
        F = bake(R, d, f, lp, k); liftTail(F, k); R.action(k, d, lambda t, u: F[round(t * 30) % (len(F) if lp else 10 ** 6)], lp)
    ob.animation_data.action = bpy.data.actions['idle']; bpy.context.scene.render.fps = 30; bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 91
if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=HD + '/tiger.blend'); build(bpy.data.objects['rig']); bpy.ops.wm.save_as_mainfile(filepath=HD + '/tiger.blend', compress=True); print('ok', os.path.getsize(HD + '/tiger.blend'))
