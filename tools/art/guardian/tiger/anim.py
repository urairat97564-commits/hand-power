# ท่าของเสือขาวมีปีก · python anim.py = ทำ Action ใหม่ลง tiger.blend (ไม่ต้องสร้างตัวใหม่)
# ทุกท่า = ฟังก์ชันของเวลา → ชุดค่า (dict) → pose() · ขาใช้ IK ให้อุ้งเท้าติดพื้นได้
import sys, os, math, numpy as np; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from gkit import *
import rig as G_
from kit import nrm
from scipy.spatial.transform import Rotation as Rt
sn = lambda x: math.sin(TAU * x); cs = lambda x: math.cos(TAU * x); X_ = A(1, 0, 0)
def bump(t, a, b): return math.sin(math.pi * (t - a) / (b - a)) ** 2 if a < t < b else 0.
# ---------- ปีก: ท่าตั้งต้น (ซีกขวา เทียบอก) ----------
def wingpose(hum, fore, hand, pri, sec, sca, out):      # ทิศของแต่ละส่วน → {กระดูก: เมทริกซ์รวม}
    b = {n: A(*t) - A(*h) for n, _, h, t in G_.BONES}; W_ = G_.WB; G = {}; fr = G_.frame
    def nor(n):
        d = nrm(b[n]); side = W_[3] - W_[2] if n.startswith('pri') else W_[1] - W_[2] if n.startswith('sec') else W_[1] - W_[0]; v = np.cross(nrm(side - d * (side @ d)), d); return v if v @ A(-.6, -.2, .75) > 0 else -v
    def put(n, a, f, rf): G[n] = fr(A(*a), A(*f)) @ fr(b[n + '.R'], rf).T
    put('wing1', hum, (0, -.5, -.85), b['sec3.R']); put('wing2', fore, (0, -.99, -.1), b['sec2.R']); put('wing3', hand, (0, -.95, -.3), b['pri2.R'])
    for i in range(4): put(f'pri{i + 1}', pri[i], out, nor(f'pri{i + 1}.R'))
    for i in range(3): put(f'sec{i + 1}', sec[i], out, nor(f'sec{i + 1}.R'))
    put('scapf', sca, out, nor('scapf.R')); return G
# พัก: ครึ่งหุบ ยกสูงเหมือนท่า Guard — ต้นปีกขึ้นหลัง ท่อนกลางพับไปหน้า ขนปลายรวบชี้หลังขึ้น
REST = wingpose((.62, -.42, .66), (.40, .42, .82), (.50, -.52, .69), [(.48, -.74, .47), (.47, -.80, .37), (.46, -.85, .26), (.44, -.89, .14)], [(.46, -.89, .04), (.42, -.90, -.07), (.34, -.92, -.18)], (.22, -.97, .10), (.85, .35, .38))
# วิ่ง: ลู่หลังต่ำลง พ้นสะโพก
RUN = wingpose((.62, -.55, .56), (.50, .38, .66), (.48, -.75, .46), [(.46, -.83, .32), (.45, -.87, .21), (.42, -.90, .11), (.38, -.92, .02)], [(.40, -.91, .02), (.36, -.93, -.04), (.30, -.95, -.08)], (.18, -.98, .08), (.75, 0, .66))
# ผสมกับท่าพัก: ขนเรียงต่อเนื่องแบบท่ายกปีกเดิม แต่หุบครึ่งหนึ่ง
REST = {n: Rt.from_rotvec(Rt.from_matrix(M).as_rotvec() * .48).as_matrix() for n, M in REST.items()}
WN = ['wing1', 'wing2', 'wing3', 'pri1', 'pri2', 'pri3', 'pri4', 'sec1', 'sec2', 'sec3', 'scapf']
WP = {n: ('chest' if n == 'wing1' else 'wing1' if n in ('wing2', 'scapf') else 'wing2' if n in ('wing3', 'sec1', 'sec2', 'sec3') else 'wing3') for n in WN}
def locals_(G): return {n: Rt.from_matrix((np.eye(3) if WP[n] == 'chest' else G[WP[n]].T) @ G[n]) for n in WN}
LREST, LRUN = locals_(REST), locals_(RUN)
def mirM(M): S = np.diag([-1., 1, 1]); return S @ M @ S
def wings(L, P):
    op, rn = min(1, max(0, P['w_open'])), P['w_run']
    for sd, m in (('R', 1), ('L', -1)):
        g = lambda k: P[k] + P.get(k + '_' + sd, 0.)
        up, sw, tw, el, tip, fl, fan = (g(k) for k in ('w_up', 'w_sw', 'w_tw', 'w_el', 'w_tip', 'w_fl', 'w_fan'))
        S = dict(wing1=rv((0, 0, sw)) @ rv((0, -up, 0)) @ rv((tw, 0, 0)), wing2=rv((0, -el, 0)) @ rv((tw * .35, 0, -.25 * el if el < 0 else 0)), wing3=rv((0, -tip, 0)) @ rv((tw * .35, 0, 0)))
        for i in range(1, 5): S[f'pri{i}'] = rv((tw * .2, -fl * (1.25 - .2 * i), fan * (2.5 - i) * 4))
        for i in range(1, 4): S[f'sec{i}'] = rv((tw * .2, -fl * .55, 0))
        S['scapf'] = np.eye(3)
        for n in WN:
            a = LREST[n]
            if rn > 0: a = Rt.from_rotvec(a.as_rotvec() * (1 - rn) + LRUN[n].as_rotvec() * rn)
            s = Rt.from_matrix(S[n]); d = (s * a.inv()).as_rotvec(); M = (Rt.from_rotvec(d * op) * a).as_matrix()
            # ขยับเสริมทับ (ใช้ได้ทั้งตอนหุบ): ยก ลู่ สั่น
            if n == 'wing1': M = rv((0, -g('w_add'), 0)) @ M
            if n == 'wing3': M = M @ rv((0, -g('w_add') * .5, 0))
            if n.startswith('pri'): M = M @ rv((0, -g('w_add') * .35 * (5 - int(n[-1])) / 4, 0))
            L[f'{n}.{sd}'] = M if m > 0 else mirM(M)
# ---------- ขา ----------
FC, HL = G_.FC, G_.HL
class Leg:
    def __init__(s, pts, names, sign): s.P = pts; s.N = names; s.sg = sign; e = s.elbow(pts[0], pts[2], np.linalg.norm(pts[1] - pts[0]), np.linalg.norm(pts[2] - pts[1]), X_); s.l1, s.l2 = np.linalg.norm(pts[1] - pts[0]), np.linalg.norm(pts[2] - pts[1]); s.F1 = G_.frame(e - pts[0], X_); s.F2 = G_.frame(pts[2] - e, X_)
    def elbow(s, S, W, l1, l2, lat):
        d = W - S; D = np.linalg.norm(d); u = d / D; D = min(max(D, abs(l1 - l2) + .02), l1 + l2 - .004); a = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = math.sqrt(max(l1 * l1 - a * a, 0)); p = nrm(np.cross(u, lat)) * s.sg; return S + u * a + p * h
    def solve(s, L, G, X, parent, tgt, Gm, Gp, m):      # tgt = จุดข้อ metacarpus→อุ้ง · Gm = ทิศรวมกระดูกข้อ, Gp = ของอุ้ง
        P = s.P; nm = s.N; S = X[nm[0]]; d1, d2 = P[1] - P[0], P[2] - P[1]; mm = A(m, 1, 1); d1, d2 = d1 * mm, d2 * mm; dm = (P[3] - P[2]) * mm; W = tgt - Gm @ dm; lat = G[parent] @ X_; goal = W.copy()
        Lm = s.l1 + s.l2; D = np.linalg.norm(W - S); a, lim = .86 * Lm, .955 * Lm
        if D > a: W = S + (W - S) / D * (a + (lim - a) * math.tanh((D - a) / (lim - a))); goal = W.copy()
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
             w_open=0, w_run=0, w_up=0, w_sw=0, w_tw=0, w_el=0, w_tip=0, w_fl=0, w_fan=0, w_add=0)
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
    H = R.H['hips']; loc = PIV + body @ (H - PIV) - H + A(P['x'], P['y'], P['z'])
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
            anchor = R.H[leg.N[0]]; bodyT = X[leg.N[0]] + G[root] @ (rest + off - anchor); tgt = lerp(rest + off, bodyT, air)
            Ga = lerp(np.eye(3), np.eye(3), 0); follow = Rt.from_rotvec(Rt.from_matrix(G[root]).as_rotvec() * air).as_matrix()
            Gm = follow @ rv((P[k + 'mp'], 0, 0)); Gp = follow @ rv((P[k + 'pp'], 0, 0))
            low = tgt[2] + min((Gp @ A(0, y_, -.097))[2] for y_ in (-.07, .19))      # กันนิ้ว/ส้นจมพื้น
            if low < 0: tgt = tgt - A(0, 0, low)
            leg.solve(L, G, X, root, tgt, Gm, Gp, m)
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
    sh = bump(t, 1.05, 2.0); P['w_add'] = 2.2 * sn(2 * u - .2) + 9 * bump(t, 1.12, 1.55) - 4 * bump(t, 1.5, 1.95); P['w_open'] = .13 * sh
    P['w_add_L'] = 1.2 * sn(u - .3) * bump(t, .2, 2.8); tail(P, u, 9, 2.4, .085); P['ty7'] += 7 * sn(2 * u - .7); P['ty8'] += 9 * sn(2 * u - .82)
    return P
def mixP(a, b, k): return {n: a.get(n, 0) + (b.get(n, 0) - a.get(n, 0)) * k for n in set(a) | set(b)}
# ---------- fly ----------
def warp(p): p = p % 1; return p / .45 * .5 if p < .45 else .5 + (p - .45) / .55 * .5      # กดปีก 45%
def beat(P, p, amp, mid, fold=.3, k=1.):
    q = warp(p); up = max(0, -sn(q))      # up > 0 ช่วงยกปีก
    P['w_open'] = 1 - fold * warp_up(q); P['w_up'] = mid + amp * cs(warp(p))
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
    P = base(); beat(P, u, 30, -28, .2, .7)
    P.update(pitch=30, z=.24 - .07 * cs(u - .07), y=-.04, bend=-3, neck=-12, head=-4, jaw=3, ear_R=-8, ear_L=-8)
    for s, o in (('R', 0.), ('L', .08)): P.update({f'F{s}air': 1, f'F{s}y': .10 + .05 * sn(u - .3 - o), f'F{s}z': .22 + .04 * sn(u - .4 - o), f'F{s}mp': -30, f'F{s}pp': -45, f'F{s}toe': 8, f'H{s}air': 1, f'H{s}y': .02 + .05 * sn(u - .45 - o), f'H{s}z': .20, f'H{s}mp': -12 + 6 * sn(u - .5 - o), f'H{s}pp': -30 + 8 * sn(u - .6 - o)})
    for i in range(9): P[f'tp{i}'] = (-12 if i < 3 else -2) + 6 * (.4 + .1 * i) * sn(u - .1 * i); P[f'ty{i}'] = 7 * (.4 + .1 * i) * sn(u - .09 * i - .2)
    return P
def flap(t):
    P = hoverP(t / .8); w = K(t, (0, 0), (.22, 1), (1.12, 1), (1.56, 0))      # น้ำหนักช่วงท่าใหญ่
    d = lambda lag, *k: float(K(t - lag, *k))
    T = dict(P)
    T['w_open'] = 1
    T['w_up'] = d(0, (.0, -5), (.30, -10), (.62, 26), (.74, 14), (.97, -64), (1.12, -72), (1.34, -40), (1.6, -5))
    T['w_sw'] = d(0, (.0, 0), (.30, -8), (.62, -30), (.74, -18), (.94, 48), (1.10, 56), (1.36, 14), (1.56, 0))
    T['w_el'] = d(.03, (.0, 0), (.30, -10), (.62, 10), (.80, -16), (.98, 4), (1.14, 22), (1.34, -8), (1.52, 0))
    T['w_tip'] = d(.06, (.0, 0), (.30, -14), (.62, 8), (.80, -28), (.98, 0), (1.14, 30), (1.34, -10), (1.5, 0))
    T['w_fl'] = d(.09, (.0, 0), (.32, -8), (.62, 6), (.80, -24), (.98, 4), (1.14, 24), (1.32, -8), (1.48, 0))
    T['w_tw'] = d(0, (.0, 0), (.45, 10), (.62, 6), (.84, -22), (1.10, -6), (1.36, 12), (1.56, 0))
    T['w_fan'] = d(0, (.0, 0), (.62, 1.5), (.94, 1.8), (1.4, 0))
    T['pitch'] = d(0, (0, 30), (.24, 26), (.62, 48), (.74, 45), (.94, 18), (1.16, 22), (1.6, 30))
    T['y'] = d(0, (0, -.04), (.62, -.22), (.95, .14), (1.2, .08), (1.6, -.04))
    T['z'] = d(0, (0, P['z']), (.26, .10), (.64, .34), (.96, .14), (1.2, .08), (1.6, P['z']))
    T['bend'] = d(0, (0, -3), (.62, -10), (.94, 10), (1.2, 5), (1.6, -3))
    T['neck'] = d(.04, (0, -12), (.28, -20), (.62, -6), (.74, -10), (.94, -26), (1.16, -18), (1.52, -12))
    T['head'] = d(.07, (0, -4), (.28, -14), (.62, 14), (.94, -12), (1.16, 0), (1.5, -4))
    T['jaw'] = d(.02, (0, 3), (.45, 0), (.70, 8), (.90, 36), (1.16, 30), (1.48, 3))
    T['mane'] = d(.10, (0, 0), (.62, -8), (.94, 12), (1.18, -5), (1.46, 0))
    T['ear_R'] = T['ear_L'] = d(0, (0, -8), (.62, 4), (.9, -30), (1.2, -20), (1.56, -8))
    for s, o in (('R', 0.), ('L', .05)):
        T[f'F{s}y'] = d(o, (0, .10), (.62, -.06), (.94, .34), (1.18, .24), (1.5, .10)); T[f'F{s}z'] = d(o, (0, .22), (.62, .46), (.94, .20), (1.2, .20), (1.5, .22)); T[f'F{s}mp'] = d(o, (0, -30), (.62, -62), (.94, 8), (1.2, -10), (1.5, -30)); T[f'F{s}pp'] = d(o + .03, (0, -45), (.62, -74), (.94, 14), (1.2, -10), (1.46, -45)); T[f'F{s}toe'] = d(o, (0, 8), (.62, 20), (.92, -16), (1.3, 0), (1.5, 8)); T[f'F{s}spread'] = d(o, (.6, 0), (.92, 9), (1.3, 0)); T[f'F{s}x'] = d(o, (0, 0), (.62, .10), (.94, .05), (1.5, 0))
        T[f'H{s}y'] = d(o + .08, (0, .02), (.62, .24), (.96, -.20), (1.2, -.08), (1.46, .02))
    for i in range(9): T[f'tp{i}'] += d(.035 * i, (.2, 0), (.6, -5), (.86, 12), (1.06, -6), (1.24, 0))
    out = mixP(P, T, float(w)); return out
# ---------- land ----------
def land(t):
    F = fly(0.); I = idle(0.); P = dict(I)
    d = lambda lag, *k: float(K(t - lag, *k))
    P['z'] = d(0, (0, .95), (.18, .55), (.36, .10), (.50, -.06), (.62, -.24), (.82, .01), (1.0, I['z']))
    P['y'] = d(0, (0, -.06), (.3, -.14), (.62, .06), (.82, .0), (1.0, I['y']))
    P['pitch'] = d(0, (0, 8), (.20, 26), (.38, 18), (.52, 0), (.64, -7), (.82, 2), (1.0, I['pitch']))
    P['bend'] = d(0, (0, 0), (.3, -4), (.62, 11), (.82, -2), (.98, 0))
    P['neck'] = d(.05, (0, -6), (.2, -16), (.42, -4), (.62, -22), (.80, 4), (.93, I['neck']))
    P['head'] = d(.08, (0, 0), (.2, -10), (.42, -2), (.60, -14), (.78, 6), (.90, I['head']))
    P['jaw'] = d(.02, (0, 4), (.3, 14), (.62, 18), (.94, I['jaw']))
    P['mane'] = d(.11, (0, 2), (.3, 10), (.52, -4), (.66, 12), (.80, -4), (.88, I['mane']))
    P['ear_R'] = d(0, (0, -12), (.6, -22), (.96, I['ear_R'])); P['ear_L'] = d(.03, (0, -12), (.6, -22), (.92, I['ear_L']))
    # ปีก: กางเบรกไปข้างหน้า → กดพยุง → หุบ
    P['w_open'] = d(0, (0, F['w_open']), (.16, 1), (.62, 1), (.80, .45), (.98, 0))
    P['w_up'] = d(0, (0, F['w_up']), (.16, 16), (.34, -46), (.46, -8), (.62, -52), (.80, -22), (.98, 0))
    P['w_sw'] = d(0, (0, 0), (.18, 30), (.40, 38), (.62, 10), (.82, -5), (.98, 0))
    P['w_tw'] = d(0, (0, 0), (.18, 20), (.34, -8), (.46, 14), (.62, -6), (.90, 0))
    P['w_el'] = d(.03, (0, F['w_el']), (.16, 8), (.34, -12), (.46, 8), (.62, -14), (.78, 6), (.92, 0))
    P['w_tip'] = d(.06, (0, F['w_tip']), (.16, 10), (.34, -22), (.46, 14), (.62, -20), (.78, 8), (.90, 0))
    P['w_fl'] = d(.09, (0, F['w_fl']), (.16, 8), (.34, -16), (.46, 10), (.62, -16), (.76, 6), (.88, 0))
    P['w_fan'] = d(0, (0, 0), (.18, 1.8), (.62, 1.2), (.9, 0))
    P['w_add'] = I['w_add'] + d(0, (.6, 0), (.76, -8), (.90, 3), (1.0, 0)); P['w_add_L'] = I.get('w_add_L', 0)
    for s, m, o in (('R', 1, 0.), ('L', -1, .045)):
        for pre, touch in (('H', .34), ('F', .48)):
            k = pre + s; tc = touch + o; a = 1 - ss(tc - .22, tc - .02, t)
            gy = I[k + 'y'] ; air_y = F[k + 'y'] if pre == 'H' else F[k + 'y']
            P[k + 'air'] = a
            P[k + 'y'] = float(K(t, (0, air_y), (tc - .22, (gy + .14) if pre == 'F' else (gy + .08)), (tc, gy), (1.0, gy)))
            P[k + 'z'] = float(K(t, (0, F[k + 'z']), (tc - .2, .34), (tc - .08, .14), (tc, 0), (1.0, 0)))
            P[k + 'x'] = float(K(t, (0, F[k + 'x']), (tc, I[k + 'x']), (1.0, I[k + 'x'])))
            for q in ('mp', 'pp'): P[k + q] = float(K(t, (0, F[k + q]), (tc - .18, -14 if pre == 'F' else 10), (tc - .06, -12 if (pre == 'F' and q == 'pp') else 0), (tc + .02, 0), (1.0, 0)))
            P[k + 'toe'] = float(K(t, (0, F[k + 'toe']), (tc - .1, -16), (tc + .03, 0), (1.0, 0))); P[k + 'spread'] = float(K(t, (tc - .25, 0), (tc - .06, 9), (tc + .12, 0)))
        P[f'F{s}scap'] = I[f'F{s}scap'] + d(o, (.45, 0), (.62, -9), (.86, 0))
    for i in range(9):
        k = ss(.55 + .02 * i, .80 + .022 * i, t); P[f'ty{i}'] = lerp(F[f'ty{i}'], I[f'ty{i}'], k); P[f'tp{i}'] = lerp(F[f'tp{i}'], I[f'tp{i}'], k) + d(.035 * i, (0, 0), (.2, -13), (.46, -4), (.64, 9), (.66, 9), (.70, 0)) * (1 - ss(.9, 1.0, t))
    return P
# ---------- run: ควบแบบแมวใหญ่ (หลัง-หลัง-ลอย-หน้า-หน้า-ลอย) ----------
def gait(f, st, R_, lift):      # → (y, z, ช่วงแกว่ง 0..1)
    f %= 1
    if f < st: return R_ - 2 * R_ * f / st, 0., 0.
    w = (f - st) / (1 - st); m = -2 * R_ / st * (1 - st) * .55
    y = -R_ * (2 * w ** 3 - 3 * w * w + 1) + m * (w ** 3 - 2 * w * w + w) + R_ * (3 * w * w - 2 * w ** 3) + m * (w ** 3 - w * w)
    return y, lift * math.sin(math.pi * w ** .85) ** 1.4, w
def run(t):
    p = t / .65; P = base(); g = cs(p - .86)      # g = 1 ตัวรวบ (หลังโก่ง), -1 ยืดสุด
    P.update(z=-.12 - .055 * cs(2 * (p - .14)) + .03 * cs(p - .40), pitch=5.5 * sn(p - .02), bend=15 * g, y=.04 * sn(p - .3), twist=2.5 * sn(p), side=1.5 * sn(p - .1), neck=-12 - 5 * sn(p - .10) + 5 * g, head=-3 + 2.5 * sn(p - .2), jaw=8 + 5 * sn(p - .35), tongue=2 * sn(p - .45),
             ear_R=-18 + 4 * sn(2 * p - .2), ear_L=-18 + 4 * sn(2 * p - .35), mane=8 * sn(2 * p - .45))
    P.update(w_open=.72, w_up=-24 + 5 * sn(2 * p - .42), w_sw=-30, w_el=-6 + 5 * sn(2 * p - .6), w_tip=-4 + 7 * sn(2 * p - .75), w_fl=6 * sn(2 * p - .9), w_add=3 * sn(p - .2))
    for k, ph, st, R_, lift, yc in (('HL', .00, .30, .44, .30, .08), ('HR', .10, .30, .44, .30, .08), ('FL', .46, .28, .33, .36, .04), ('FR', .57, .28, .33, .36, .04)):
        y, z, w = gait(p - ph, st, R_, lift); sw = math.sin(math.pi * w) ** 2; f = (p - ph) % 1; push = bump(f, st - .12, st + .22)
        P[k + 'y'] = y + yc; P[k + 'z'] = z + .05 * push + .035 * bump(f, st - .07, st + .07); P[k + 'x'] = -.02
        if k[0] == 'F': P[k + 'mp'] = -70 * bump(f, st, .93); P[k + 'pp'] = -62 * bump(f, st, .90) + 8 * bump(f, .82, 1); P[k + 'toe'] = 18 * sw - 10 * bump(f, .78, 1); P[k + 'scap'] = 10 * sn(p - ph + .2)
        else: P[k + 'mp'] = -40 * bump(f, st - .02, .74) + 14 * bump(f, .64, 1.); P[k + 'pp'] = -58 * bump(f, st, .76) + 8 * bump(f, .74, 1)
    fb = max(0, 1 - ((((p - .93 + .5) % 1) - .5) / .11) ** 2) ** 2; P['z'] += .10 * fb      # ช่วงลอยตัว
    for k in ('FR', 'FL', 'HR', 'HL'): P[k + 'z'] += .09 * fb
    for i in range(9): P[f'tp{i}'] = (-12 if i < 2 else -3 if i < 4 else -4 if i > 5 else 0) + 9 * (.4 + .08 * i) * sn(p - .30 - .085 * i); P[f'ty{i}'] = 4 * sn(p - .09 * i)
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
    d('w_open', 0, (.30, -0.0), (.44, .15), (.70, .88), (1.05, .80), (1.44, 0))
    P['w_up'] = float(K(t, (0, 0), (.42, -14), (.70, 6), (1.05, -2), (1.44, 0))); P['w_sw'] = float(K(t, (0, 0), (.42, -10), (.72, 16), (1.08, 12), (1.44, 0)))
    P['w_tip'] = float(K(t - .06, (0, 0), (.42, -14), (.66, -20), (.86, 12), (1.10, -4), (1.40, 0))); P['w_fl'] = float(K(t - .10, (0, 0), (.42, -8), (.66, -16), (.88, 10), (1.12, -4), (1.40, 0))); P['w_fan'] = float(K(t, (0, 0), (.70, 1.6), (1.1, 1.2), (1.44, 0)))
    d('w_add', 0, (.38, -7), (.66, 6), (1.1, 2), (1.44, 0))
    tr = ss(.62, .76, t) * (1 - ss(1.04, 1.24, t)); z = math.sin(t * TAU * 9.5); z2 = math.sin(t * TAU * 8.2 + 1.3)
    P['head'] += .9 * tr * z; P['head_r'] += .8 * tr * z2; P['jaw'] += 1.0 * tr * z2; P['breath'] += .5 * tr * z; P['w_add'] += .5 * tr * z2; P['mane'] += 1.0 * tr * z2; P['z'] += .004 * tr * z
    for i in range(9): P[f'tp{i}'] += float(K(t - .032 * i, (0, 0), (.38, 7), (.66, -12), (.90, 2), (1.10, -3), (1.34, 0))); P[f'ty{i}'] += float(K(t - .04 * i, (0, 0), (.40, -7), (.70, 10), (.95, -8), (1.14, 0)))
    return P
# ---------- claw ----------
def claw(t):
    P = idle(0.)
    def d(k, lag, *keys): P[k] = P.get(k, 0) + float(K(t - lag, (0, 0), *keys))
    d('y', 0, (.32, -.17), (.42, -.14), (.56, .17), (.72, .16), (.90, .08), (1.00, .15), (1.24, 0))
    d('x', 0, (.30, -.10), (.46, -.08), (.68, .03), (.86, .09), (1.02, -.02), (1.22, 0))
    d('z', 0, (.30, -.08), (.45, .0), (.58, -.12), (.72, -.10), (.86, -.05), (1.0, -.10), (1.22, 0))
    d('pitch', 0, (.34, 12), (.45, 13), (.58, -7), (.74, -4), (.90, 1), (1.02, -4), (1.22, 0))
    d('yaw', 0, (.32, -9), (.43, -10), (.58, 9), (.72, 7), (.88, -5), (1.02, 7), (1.24, 0))
    d('twist', .02, (.34, -9), (.45, -10), (.58, 9), (.74, 5), (.90, -6), (1.03, 6), (1.22, 0))
    d('side', 0, (.34, -4), (.58, 6), (.90, -4), (1.05, 3), (1.22, 0))
    d('neck', .04, (.32, -14), (.58, -16), (.76, -6), (1.0, -10), (1.22, 0))
    d('neck_y', .03, (.32, -8), (.58, 10), (.90, -6), (1.04, 6), (1.22, 0))
    d('head', .06, (.30, 8), (.56, -8), (.80, 4), (1.0, -4), (1.20, 0))
    d('head_y', .01, (.30, 6), (.56, -3), (.88, -6), (1.04, 4), (1.22, 0))
    d('jaw', .02, (.20, 2), (.42, 30), (.56, 38), (.72, 14), (.96, 28), (1.20, 0))
    d('mane', .10, (.34, -7), (.58, 13), (.76, -6), (.98, 9), (1.18, 0))
    d('ear_R', 0, (.3, -24), (1.0, -20), (1.22, 0)); d('ear_L', .03, (.3, -24), (1.0, -20), (1.2, 0))
    # ขาหน้าขวา: ยกสูง → ฟาดเฉียง → เหยียบ → กลับ
    y0, x0 = P['FRy'], P['FRx']
    P['FRx'] = float(K(t, (0, x0), (.10, x0), (.30, .36), (.43, .46), (.55, -.30), (.62, -.36), (.74, -.10), (1.02, -.10), (1.13, -.04), (1.24, x0)))
    P['FRy'] = float(K(t, (0, y0), (.10, y0), (.30, .30), (.43, .42), (.55, .76), (.63, .62), (.74, .40), (1.02, .40), (1.13, .28), (1.24, y0)))
    P['FRz'] = float(K(t, (0, 0), (.10, 0), (.30, 1.05), (.43, 1.30), (.55, .66), (.63, .24), (.74, 0), (1.02, 0), (1.13, .17), (1.24, 0)))
    P['FRmp'] = float(K(t, (0, 0), (.12, 0), (.30, -34), (.43, -46), (.55, -52), (.66, -20), (.76, 0), (1.02, 0), (1.12, -24), (1.24, 0)))
    P['FRpp'] = float(K(t, (0, 0), (.12, 0), (.32, -10), (.44, 20), (.53, -34), (.63, -16), (.72, 0), (1.02, 0), (1.12, -30), (1.24, 0)))
    P['FRtoe'] = float(K(t, (0, 0), (.14, 0), (.36, -24), (.52, -20), (.63, 2), (.76, 0))); P['FRspread'] = float(K(t, (0, 0), (.14, 0), (.36, 13), (.58, 12), (.74, 0)))
    d('FRscap', 0, (.40, 14), (.56, -8), (.76, -4), (1.0, 0))
    # ขาหน้าซ้าย: ตบสั้นตาม
    y1, x1 = P['FLy'], P['FLx']
    P['FLx'] = float(K(t, (0, x1), (.66, x1), (.86, .18), (.99, -.22), (1.16, x1)))
    P['FLy'] = float(K(t, (0, y1), (.66, y1), (.86, .24), (.99, .46), (1.14, y1 + .05), (1.24, y1)))
    P['FLz'] = float(K(t, (0, 0), (.66, 0), (.86, .46), (.99, .32), (1.16, 0)))
    P['FLmp'] = float(K(t, (0, 0), (.66, 0), (.86, -34), (.99, -34), (1.18, 0))); P['FLpp'] = float(K(t, (0, 0), (.66, 0), (.86, 0), (.99, -22), (1.18, 0)))
    P['FLtoe'] = float(K(t, (0, 0), (.68, 0), (.86, -20), (1.02, 6), (1.18, 0))); P['FLspread'] = float(K(t, (0, 0), (.68, 0), (.88, 11), (1.16, 0)))
    d('FLscap', 0, (.72, 0), (.86, 10), (.98, -6), (1.15, 0))
    d('w_open', 0, (.14, 0), (.40, .62), (.60, .45), (.82, .30), (1.0, .36), (1.24, 0))
    P['w_up'] = float(K(t, (0, 0), (.40, 10), (.58, -22), (.80, -4), (1.0, -16), (1.22, 0))); P['w_sw'] = float(K(t, (0, 0), (.40, -16), (.60, 6), (.82, 0), (1.22, 0)))
    P['w_tip'] = float(K(t - .06, (0, 0), (.40, 10), (.58, -22), (.76, 12), (.98, -10), (1.14, 0))); P['w_fl'] = float(K(t - .09, (0, 0), (.40, 8), (.58, -18), (.76, 10), (.98, -8), (1.14, 0)))
    d('w_add', 0, (.34, 8), (.60, -10), (.84, 4), (1.02, -5), (1.24, 0))
    for i in range(9): P[f'ty{i}'] += float(K(t - .036 * i, (0, 0), (.32, 11), (.58, -15), (.80, 7), (.96, -5), (1.0, 0))); P[f'tp{i}'] += float(K(t - .032 * i, (0, 0), (.34, -7), (.60, 9), (.84, -4), (1.0, 0)))
    return P
CL = dict(idle=(3.0, idle, True), fly=(1.2, fly, True), flap=(1.6, flap, False), land=(1.0, land, False), run=(.65, run, True), roar=(1.6, roar, False), claw=(1.3, claw, False))
# เกลี่ยข้อขาเฉพาะช่วงอุ้งเท้าลอย (ช่วงติดพื้นไม่แตะ จึงไม่ลื่นไม่จม)
LEGB = dict(F=('upper', 'fore', 'wrist', 'paw'), H=('thigh', 'shin', 'hock', 'foot'))
def bake(R, d, f, lp, it=9):
    n = round(d * 30); Ps = [f(i / 30) for i in range(n + (0 if lp else 1))]; F = [pose(R, P) for P in Ps]; m = len(F)
    for k in ('FR', 'FL', 'HR', 'HL'):
        w = np.array([max(ss(0, .10, P[k + 'z']), P[k + 'air']) for P in Ps]); w = np.maximum(w, .45 * np.maximum(np.roll(w, 1), np.roll(w, -1)))
        if not lp: w[0] = w[-1] = 0
        for b in LEGB[k[0]]:
            nm = f'{b}.{k[1]}'; q = Rt.from_matrix(np.array([x[0][nm] for x in F]))
            for _ in range(it):
                a, c = q[np.arange(m) - 1], q[(np.arange(m) + 1) % m]; mid = a * Rt.from_rotvec((a.inv() * c).as_rotvec() * .5); q = q * Rt.from_rotvec((q.inv() * mid).as_rotvec() * (.6 * w)[:, None])
            for x, M in zip(F, q.as_matrix()): x[0][nm] = M
    return F
def build(ob):
    R = Rig(ob)
    for k, (d, f, lp) in CL.items():
        F = bake(R, d, f, lp); R.action(k, d, lambda t, u: F[round(t * 30) % (len(F) if lp else 10 ** 6)], lp)
    ob.animation_data.action = bpy.data.actions['idle']; bpy.context.scene.render.fps = 30; bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 91
if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=HD + '/tiger.blend'); build(bpy.data.objects['rig']); bpy.ops.wm.save_as_mainfile(filepath=HD + '/tiger.blend', compress=True); print('ok', os.path.getsize(HD + '/tiger.blend'))
