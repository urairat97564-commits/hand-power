"""Emotes (30 fps): full body with arms and wrists, body bones only. All start and end on idle frame 0.
  import emotes; emotes.bake(rig, anim.ELDER)          # actions em_wave ... em_point; sit and dance: _in _loop _out
A pose is an anim.py pose plus: tw (hand roll), hd / wh (wrist bend: hand direction, weight), sit (0..1), pol (knee pole).
Arms are written as for the LEFT arm (x = outwards); wrist targets are in the chest's rest frame."""
import math
import numpy as np
from mathutils import Matrix
import rig, anim
from anim import A, with_, idle, key_poses

J = rig.joints()
S0, E0, W0 = J['UpperArm'], J['LowerArm'], J['Hand']
L1, L2 = np.linalg.norm(E0 - S0), np.linalg.norm(W0 - E0)
H0 = J['UpperLeg']
T1, T2 = np.linalg.norm(J['LowerLeg'] - H0), np.linalg.norm(J['Foot'] - J['LowerLeg'])
PALM0 = A(-.707, 0, -.707)                       # left palm normal in the A-pose
LOOP = ('em_sit_loop', 'em_dance_loop')
NAMES = ['em_wave', 'em_bow', 'em_think', 'em_laugh', 'em_clap', 'em_cheer', 'em_sad', 'em_angry', 'em_sit_in', 'em_sit_loop',
         'em_sit_out', 'em_dance_in', 'em_dance_loop', 'em_dance_out', 'em_point']


def base(style):
    P = idle(0, style)
    for s in 'LR':
        P['tw' + s], P['hd' + s], P['wh' + s] = np.zeros(1), rig.nrm(P['arm' + s][3:6]), np.zeros(1)
        m = 1 if s == 'L' else -1
        P['pol' + s] = A(m * .15, -1, 0)
    P['sit'] = np.zeros(1)
    return P


def arm(wrist, pole=(.6, .25, -1), palm=None, hand=None, bend=1.0, shrug=0.0, protract=0.0):
    """Two-bone IK. -> fields of one arm: u, f directions, roll that turns the palm to `palm`, wrist bend to `hand`."""
    W = np.array(wrist, float)
    d = W - S0
    dist = min(np.linalg.norm(d), (L1 + L2) * .998)
    d = rig.nrm(d)
    a = (L1 ** 2 + dist ** 2 - L2 ** 2) / (2 * dist)
    p = np.array(pole, float)
    p = rig.nrm(p - d * (p @ d))
    E = S0 + d * a + p * math.sqrt(max(L1 ** 2 - a ** 2, 0))
    u, f = rig.nrm(E - S0), rig.nrm(S0 + d * dist - E)
    tw = 0.0
    if palm is not None:
        G2 = rig.arm('L', u, f)['LowerArm_L']
        p0, w = G2 @ PALM0, np.array(palm, float)
        p0, w = rig.nrm(p0 - f * (p0 @ f)), rig.nrm(w - f * (w @ f))
        tw = math.degrees(math.atan2(f @ np.cross(p0, w), p0 @ w))
    hd = rig.nrm(np.array(hand, float)) if hand is not None else f
    return dict(arm=np.array([*u, *f, shrug, protract]), tw=np.array([tw]), hd=hd, wh=np.array([bend if hand is not None else 0.0]))


def K(P, L=None, R=None, **kw):
    """Pose = P with body changes (as anim.with_) and new arms."""
    Q = with_(P, **kw)
    for s, a in (('L', L), ('R', R)):
        if a:
            for k, v in a.items(): Q[k + s] = v.copy()
    return Q


def like(P, I):
    """The arms of pose I on pose P (return to idle)."""
    return {s: {k: I[k + s] for k in ('arm', 'tw', 'hd', 'wh')} for s in 'LR'}


# ---------- solver ----------
def leg(G, hips, s, ankle, pole, foot):
    m = 1 if s == 'L' else -1
    Gh = G['Hips']
    h0, k0, f0 = (J[n] * A(m, 1, 1) for n in ('UpperLeg', 'LowerLeg', 'Foot'))
    H = J['Hips'] + hips + Gh @ (h0 - J['Hips'])
    d = ankle - H
    dist = max(min(np.linalg.norm(d), (T1 + T2) * .9995), abs(T1 - T2) + .02)
    d = rig.nrm(d)
    kn = rig.nrm(pole - d * (pole @ d))
    h = rig.nrm(np.cross(kn, d))
    a = (T1 ** 2 + dist ** 2 - T2 ** 2) / (2 * dist)
    Kn = H + d * a + kn * math.sqrt(max(T1 ** 2 - a ** 2, 0))
    G['UpperLeg_' + s] = anim.frame_of(Kn - H, h) @ anim.frame_of(k0 - h0, anim.X).T
    G['LowerLeg_' + s] = anim.frame_of(H + d * dist - Kn, h) @ anim.frame_of(f0 - k0, anim.X).T
    G['Foot_' + s] = G['Toes_' + s] = foot


def solve(P, style):
    G, hips = anim.solve(P, style)
    sit = float(P['sit'][0])
    if sit > 1e-4:                                                # on the ground: own leg IK with a knee pole
        hips = P['hips'].copy()
        for s in 'LR':
            f = P['foot' + s]
            ankle, R, toes = anim.ankle_of(f, s)
            leg(G, hips, s, ankle, rig.nrm(P['pol' + s]), R)
            G['Toes_' + s] = toes
    ch = G['UpperChest']
    for s, m in (('L', 1), ('R', -1)):
        M = A(m, 1, 1)
        a = P['arm' + s]
        u, f = rig.nrm(a[0:3] * M), rig.nrm(a[3:6] * M)
        G.update(rig.arm(s, u, f, m * float(P['tw' + s][0]), a[6], a[7], ch))
        w = float(np.clip(P['wh' + s][0], 0, 1))
        if w > 1e-4:
            h = rig.nrm(P['hd' + s] * M)
            t = rig.nrm(f * (1 - w) + h * w)
            G['Hand_' + s] = ch @ rig.arc(f, t) @ ch.T @ G['Hand_' + s]
    return G, hips


# ---------- the emotes: [(frame, pose)] ----------
def keys(name, style):
    I = base(style)
    back = like(I, I)
    amp, bounce = style.get('arm', 1.0), style.get('bounce', 1.0)
    end = lambda P: K(P, back['L'], back['R'])

    if name == 'em_wave':                                # a warm greeting with the right hand beside the hat
        low = arm((.33, -.06, 1.03), (.7, .5, -1), palm=(-1, -.2, 0))
        up = lambda x, tilt: arm((x, -.17, 1.60), (.8, .1, -1), palm=(-.1, -1, 0), hand=(tilt, -.15, 1), shrug=6)
        rest = arm((.16, -.20, 1.08), (.8, .2, -.6), palm=(0, 1, 0), hand=(-.8, -.1, -.3))
        B = K(I, ch=(-3, -6, -3), head=(-3, -8, -7), hips=(-.02, 0, -.012))
        return [(0, I), (7, K(I, R=low, ch=(4, 4, 0), head=(5, 0, 0), hips=(.0, 0, -.035))),
                (17, K(B, L=rest, R=up(.46, .25))), (24, K(B, L=rest, R=up(.38, -.55), head=(-2, -8, -10))),
                (31, K(B, L=rest, R=up(.52, .60))), (38, K(B, L=rest, R=up(.38, -.55), head=(2, -8, -10))),
                (45, K(B, L=rest, R=up(.52, .60))), (53, K(B, L=rest, R=up(.45, .1), head=(8, -4, -4), ch=(2, -4, -2))),
                (64, K(end(I), ch=(3, 0, 0), head=(5, 0, 0))), (72, I)]
    if name == 'em_bow':                                 # right hand to the heart, left arm swept back, a deep slow bow
        heart = arm((-.15, -.30, 1.17), (1, -.1, -.7), palm=(0, 1, 0), hand=(-.35, .05, .94), shrug=2)
        sweep = arm((.50, .10, 1.10), (.2, 1, -.3), palm=(-.2, -1, .1), hand=(1, .3, -.2))
        opening = arm((.50, -.24, 1.24), (.6, .3, -1), palm=(0, -.5, 1))
        deep = K(I, L=sweep, R=heart, hips=(0, .09, -.05), hr=(16, 0, 0), ch=(34, -4, 0), head=(30, 0, 0))
        deep = K(deep, R=arm((-.16, -.24, 1.10), (1, -.1, -.7), palm=(0, 1, 0), hand=(-.6, .1, .8), shrug=2))
        return [(0, I), (9, K(I, L=opening, ch=(-6, 0, 0), head=(-5, 0, 0))), (19, K(I, L=sweep, R=heart, ch=(-3, 0, 0), head=(-2, 0, 0))),
                (33, deep), (44, K(deep, ch=(36, -4, 0), head=(33, 0, 0))), (55, K(I, L=sweep, R=heart, ch=(-2, 0, 0), head=(4, 0, 0))), (66, I)]
    if name == 'em_think':                               # one arm under the other elbow, the hand strokes the beard twice
        beard = style.get('beard', True)
        hold = arm((-.03, -.27, 1.09), (.8, .3, -.8), palm=(0, 0, 1), hand=(-1, -.1, 0))
        def stroke(z, y=-.325):
            if not beard: return arm((-.0, -.22, 1.40), (.7, -.4, -1), palm=(-.4, .9, 0), hand=(-.6, .2, .75))
            return arm((.055, y, z), (1, -.1, -.7), palm=(-.3, 1, 0), hand=(-.9, .25, .25))
        T = K(I, L=hold, ch=(2, -5, 2), head=(-9, 10, 8), hips=(-.025, 0, -.014))
        return [(0, I), (6, K(I, ch=(3, 0, 0), head=(6, 0, 0))), (19, K(T, R=stroke(1.39))), (31, K(T, R=stroke(1.14, -.315), head=(4, 4, 6))),
                (40, K(T, R=stroke(1.39), head=(-4, 6, 7))), (52, K(T, R=stroke(1.13, -.315), head=(6, 2, 5))),
                (61, K(T, R=stroke(1.25), head=(-13, 14, 9))), (71, K(T, R=stroke(1.27), head=(11, 0, 0))), (84, I)]
    if name == 'em_laugh':                               # head back, shoulders shaking, a hand on the belly
        belly = lambda dz=0.0: arm((.02, -.31, 1.05 + dz), (1, .1, -.5), palm=(0, 1, 0), hand=(-1, .05, .1), shrug=5)
        open_ = lambda dz=0.0: arm((.52, -.16, 1.26 + dz), (.6, .5, -.8), palm=(-.3, -.3, 1), hand=(1, -.3, .45), shrug=6)
        out = [(0, I), (8, K(I, ch=(9, 0, 0), head=(12, 0, 0), hips=(0, .01, -.04)))]
        for i in range(6):
            hi = i % 2 == 0
            d = 1 - i * .09
            out.append((17 + i * 7, K(I, L=open_(.04 * d if hi else 0), R=belly(.02 * d if hi else -.005),
                                       hips=(0, .025, -.015 - (0 if hi else .028 * bounce * d)), hr=(-4, 0, 0),
                                       ch=((-21 if hi else -4) * d, (5 if i % 4 < 2 else -5), (2 if i % 4 < 2 else -2)), head=((-27 if hi else -6) * d, (8 if i % 4 < 2 else -7), (6 if i % 4 < 2 else -6)))))
        out += [(63, K(I, R=belly(), ch=(5, 0, 0), head=(9, 0, 4), hips=(0, 0, -.025))), (75, I)]
        return out
    if name == 'em_clap':                                # four measured claps in front, pleased nods
        hands = lambda gap, z=1.28: arm((gap, -.42, z), (1, .15, -.75), palm=(-1, 0, .05), hand=(-.18, -.62, .76), protract=10)
        B = K(I, ch=(4, 0, 0), head=(3, 0, 0), hips=(0, 0, -.02))
        out = [(0, I), (10, K(B, hands(.22), hands(.22), ch=(-4, 0, 0), head=(-6, 0, 0)))]
        for i in range(4):
            t = 14 + i * 9
            out += [(t, K(B, hands(.030), hands(.030), head=(9, 6 if i % 2 else -6, 4 if i % 2 else -4), hips=(0, 0, -.033))),
                    (t + 5, K(B, hands(.19, 1.33), hands(.19, 1.33), head=(-3, 4 if i % 2 else -4, 0), hips=(0, 0, -.014)))]
        out += [(49, K(B, hands(.035, 1.30), hands(.035, 1.30), head=(13, 0, 0), ch=(9, 0, 0))), (60, I)]
        return out
    if name == 'em_cheer':                               # crouch, a small hop, both arms up in a wide V
        ready = arm((.30, -.16, 1.02), (.6, .6, -1), palm=(-1, 0, 0))
        V = lambda x=.52, z=1.80, y=-.06: arm((x * min(1.0, amp + .0), y, z), (1, .2, -.35), palm=(-.35, -1, 0), hand=(.25, 0, 1), shrug=12)
        crouch = K(I, ready, ready, hips=(0, .02, -.17), hr=(8, 0, 0), ch=(14, 0, 0), head=(8, 0, 0))
        hop = .11 * bounce
        air = K(I, V(), V(), hips=(0, -.01, hop - .02), ch=(-9, 0, 0), head=(-14, 0, 0),
                footL=dict(lift=hop + .03, pitch=26, x=.14, y=.03), footR=dict(lift=hop - .01, pitch=34, x=-.14, y=.09))
        down = K(I, V(.50, 1.72), V(.50, 1.72), hips=(0, 0, -.11), ch=(2, 0, 0), head=(-6, 0, 0), footL=dict(x=.14, y=-.01), footR=dict(x=-.14, y=.04))
        tall = K(down, V(), V(), hips=(0, 0, -.012), ch=(-8, 0, 0), head=(-12, 4, 0))
        return [(0, I), (9, crouch), (12, K(I, V(.46, 1.45, -.2), V(.46, 1.45, -.2), hips=(0, -.01, .0), footL=dict(pitch=32), footR=dict(pitch=32))),
                (18, air), (25, down), (33, tall), (39, K(tall, V(.55, 1.72), V(.55, 1.72), head=(-4, -5, 0))), (46, K(tall, head=(-12, 5, 0))),
                (56, K(I, ready, ready, footL=dict(x=.14, y=-.01), footR=dict(x=-.14, y=.04), ch=(5, 0, 0), head=(7, 0, 0))),
                (61, K(end(I), footL=dict(x=.12, lift=.025), footR=dict(x=-.105))), (66, I)]
    if name == 'em_sad':                                 # shoulders sink, head down, one hand covers the eyes
        limp = arm((.285, -.07, .87), (.8, .6, -.3), palm=(-1, .3, 0), shrug=-6, protract=8)
        eyes = arm((.065, -.24, 1.53), (.75, -.75, -1), palm=(-.2, 1, -.1), hand=(-.55, .28, .80), shrug=-3, protract=8)
        S = K(I, L=limp, R=limp, hips=(0, .025, -.055), ch=(16, 0, 0), head=(20, 0, 3))
        W = K(S, R=eyes, ch=(17, 3, 2), head=(19, -5, 5))
        return [(0, I), (9, K(I, ch=(-4, 0, 0), head=(-7, 0, 0))), (25, S), (33, K(S, R=arm((.27, -.36, 1.22), (.9, -.2, -1), palm=(-.6, .8, 0)), ch=(17, 2, 1))), (43, W), (50, K(W, head=(22, 5, 4), ch=(19, 3, 2))),
                (60, K(W, head=(18, -7, 5))), (68, K(W, ch=(13, 0, 0), head=(15, 0, 3))), (74, K(S, R=arm((.27, -.34, 1.20), (.9, .1, -.8), palm=(-1, .3, 0)), head=(12, 0, 2))),
                (81, K(S, head=(8, 0, 0), ch=(8, 0, 0))), (90, I)]
    if name == 'em_angry':                               # arms crossed, chin up and turned away, the foot taps
        la = arm((-.09, -.29, 1.18), (1, .15, -.3), palm=(0, 1, -.2), hand=(-.55, .75, .1), protract=10)
        ra = arm((-.095, -.35, 1.26), (1, .1, -.3), palm=(0, 1, -.2), hand=(-.6, .7, .0), protract=12)
        C = K(I, la, ra, ch=(-8, 0, 0), head=(-14, 26, -5), hips=(.025, .01, -.016), footR=dict(x=-.15, y=-.09, yaw=20))
        out = [(0, I), (6, K(I, arm((.36, -.20, 1.10)), arm((.36, -.20, 1.10)), ch=(8, 0, 0), head=(10, 0, 0))),
               (11, K(I, arm((.20, -.36, 1.22), (1, .2, -.5)), arm((.22, -.38, 1.26), (1, .2, -.5)), head=(-4, 8, 0), footR=dict(x=-.13, y=-.05, lift=.05, yaw=18))),
               (17, C)]
        for i in range(4):
            out += [(22 + i * 9, K(C, footR=dict(pitch=-26), head=(-15, 28, -5))), (26 + i * 9, K(C, footR=dict(pitch=0), head=(-13, 25, -5)))]
        out += [(59, K(C, head=(-2, -8, 0), ch=(-2, 0, 0))), (65, K(C, head=(4, 0, 0), ch=(9, 0, 0))),
                (70, K(end(I), head=(4, 0, 0), footR=dict(x=-.12, y=.0, lift=.035, yaw=13))), (75, I)]
        return out
    if name.startswith('em_sit'):
        knee = arm((.335, -.20, 1.035), (.8, .5, -.2), palm=(0, .1, -1), hand=(.35, -.9, -.15))
        S = K(I, knee, knee, hips=(0, .02, -.815), hr=(-4, 0, 0), ch=(10, 0, 0), head=(0, 0, 0))
        S['footL'], S['footR'] = A(-.125, -.315, -.015, 0, 70, 0), A(.135, -.215, -.02, 0, 70, 0)
        S['polL'], S['polR'], S['sit'] = A(1, -.25, .02), A(-1, -.25, .02), np.ones(1)
        if name == 'em_sit_loop':
            br = K(S, ch=(6.5, 0, 0), head=(-3, 0, 0))
            for s in 'LR': br['arm' + s][6] = 3
            return [(0, S), (22, br), (45, K(S, head=(3, 9, 2))), (68, K(br, head=(-3, -7, -2))), (90, S)]
        mid = K(I, arm((.36, -.28, 1.02), (.8, .5, -.5), palm=(0, 0, -1)), arm((.36, -.28, 1.02), (.8, .5, -.5), palm=(0, 0, -1)),
                hips=(0, .10, -.40), hr=(18, 0, 0), ch=(26, 0, 0), head=(-6, 0, 0))
        mid['footL'], mid['footR'] = A(.16, -.13, 0, 0, 22, 1), A(-.16, .08, 0, 0, 22, 1)
        mid['polL'], mid['polR'] = A(.5, -1, 0), A(-.5, -1, 0)
        low = K(S, hips=(0, .07, -.70), ch=(22, 0, 0), head=(-4, 0, 0))
        low['sit'] = np.ones(1)
        low['footL'], low['footR'] = A(-.03, -.30, .05, 0, 55, 0), A(.12, -.12, .0, 0, 55, 0)
        low['polL'], low['polR'] = A(.9, -.6, .15), A(-.9, -.6, .15)
        mid2 = K(mid); mid2['sit'] = A(1)
        seq = [(0, I), (8, K(I, ch=(-3, 0, 0), head=(-4, 0, 0))), (22, mid), (26, mid2), (40, low), (52, S), (60, S)]
        if name == 'em_sit_in': return seq
        return [(0, S), (8, K(S, ch=(2, 0, 0))), (20, low), (34, mid2), (38, mid), (52, K(I, ch=(-4, 0, 0), head=(3, 0, 0))), (60, I)]
    if name.startswith('em_dance'):                      # side-together steps, the arms wave high in turn
        hi = arm((.47, -.14, 1.66), (1, .2, -.5), palm=(-.2, -1, 0), hand=(-.35, -.1, 1), shrug=7)
        hi2 = arm((.40, -.20, 1.72), (1, .2, -.5), palm=(-.2, -1, 0), hand=(.45, -.1, 1), shrug=9)
        lo = arm((.40, -.20, 1.10), (.9, .5, -.6), palm=(0, -.3, 1), hand=(1, -.3, .2))
        def beat(x, xl, xr, L, R, lean, bob=-.02, ll=0.0, lr=0.0):
            return K(I, L, R, hips=(x, 0, bob * bounce), hr=(0, 0, -lean * .5), ch=(-3, lean * .6, lean), head=(-4, -lean, -lean * 1.2),
                     footL=dict(x=xl, y=-.02, lift=ll, pitch=ll * 250, yaw=14, pivot=0.0 if ll else 1.0),
                     footR=dict(x=xr, y=-.02, lift=lr, pitch=lr * 250, yaw=14, pivot=0.0 if lr else 1.0))
        a, b = .11, -.11
        stand = beat(0, a, b, hi, lo, 0, -.02)
        if name == 'em_dance_loop':
            seq = [stand,
                   beat(.05, .18, b, hi2, lo, 7, .004, ll=.055), beat(.11, .25, b, hi, lo, 8, -.07),       # L steps out
                   beat(.17, .25, -.06, hi, lo, 3, -.01, lr=.06), beat(.15, .25, .04, lo, hi2, -6, -.045),     # R closes
                   beat(.09, .25, -.04, lo, hi, -8, .0, lr=.055), beat(.07, .25, b, lo, hi, -6, -.07),        # R back
                   beat(.02, .18, b, lo, hi2, -2, -.01, ll=.06), beat(0, a, b, lo, hi, 0, -.02),              # L closes: centre
                   beat(-.05, a, -.18, lo, hi2, -7, .004, lr=.055), beat(-.11, a, -.25, lo, hi, -8, -.07),
                   beat(-.17, .06, -.25, lo, hi, -3, -.01, ll=.06), beat(-.15, -.04, -.25, hi2, lo, 6, -.045),
                   beat(-.09, .04, -.25, hi, lo, 8, .0, ll=.055), beat(-.07, a, -.25, hi, lo, 6, -.07),
                   beat(-.02, a, -.18, hi2, lo, 2, -.01, lr=.06), stand]
            return [(int(round(i * 4.5)), p) for i, p in enumerate(seq)]
        ready = K(I, arm((.36, -.28, 1.10)), arm((.36, -.28, 1.10)), hips=(0, 0, -.07), ch=(6, 0, 0), head=(6, 0, 0))
        if name == 'em_dance_in': return [(0, I), (10, ready), (22, K(ready, arm((.45, -.2, 1.40)), lo, hips=(0, 0, .0), ch=(-4, 0, 0), head=(-8, 0, 0))), (36, stand), (45, stand)]
        flourish = K(I, hi2, hi2, ch=(-7, 0, 0), head=(-12, 0, 0))
        return [(0, stand), (9, flourish), (16, K(flourish, head=(-9, 6, 0))), (29, ready), (45, I)]
    if name == 'em_point':                               # wind up, then a commanding thrust at the opponent
        wind = arm((.44, -.02, 1.42), (.9, .6, -.5), palm=(-1, 0, 0), hand=(0, -.2, 1), shrug=6)
        aim = arm((.37, -.50, 1.47), (1, .3, -.4), palm=(-.3, 0, -1), hand=(.25, -1, .06), shrug=4, protract=14)
        behind = arm((.36, .16, 1.02), (.3, 1, -.2), palm=(-.4, -1, 0), hand=(.4, .5, -.8))
        W = K(I, behind, wind, hips=(0, .05, -.04), ch=(-9, -16, 0), head=(-4, 8, 0), footL=dict(x=.12, y=-.06, lift=.04))
        P = K(I, behind, aim, hips=(0, -.075, -.085), hr=(5, 8, 0), ch=(9, 14, 0), head=(2, -18, 0), footL=dict(x=.13, y=-.25, yaw=10), footR=dict(x=-.12, y=.07, yaw=24))
        return [(0, I), (10, W), (14, K(W, ch=(-11, -18, 0))), (19, K(P, ch=(13, 17, 0))), (23, P), (35, K(P, head=(-5, -17, 0), ch=(7, 13, 0))),
                (43, K(P, head=(-4, -16, 0))), (49, K(end(I), hips=(0, -.01, -.04), footL=dict(x=.11, y=-.10, lift=.04))), (54, I)]
    raise KeyError(name)


def poses(name, style=anim.ELDER):
    k = keys(name, style)
    f = key_poses(k)
    out = [f(i) for i in range(k[-1][0] + 1)]
    for s in 'LR':                                            # a standing foot that travels is picked up: no sliding
        xy = np.array([P['foot' + s][:2] for P in out])
        v = np.linalg.norm(np.diff(xy, axis=0), axis=1)
        v = np.maximum(np.concatenate([[0], v]), np.concatenate([v, [0]]))
        for P, speed in zip(out[1:-1], v[1:-1]):              # ends stay exactly on their key pose
            if P['sit'][0] < .5: P['foot' + s][2] = max(P['foot' + s][2], 0.0, min(.022, 2.5 * speed) if speed > .0005 else 0.0)
    return out


def solved(name, style=anim.ELDER):
    return [solve(P, style) for P in poses(name, style)]


def bake(rg, style=anim.ELDER, names=NAMES):
    anim.bake(rg, style, names, solver=solved, loops=LOOP)
