"""The 13 actions of a wizard, 30 fps, baked on the body bones only (physics chains and eyes are never keyed).
  import anim; anim.bake(rg, anim.ELDER)     # or: python assemble.py
In place: the only root motion is in the Hips bone (mostly vertical). Legs are solved by analytic IK here and baked.
Loops: first frame == last frame. `SPEED` = ground speed (m/s) each locomotion loop matches (game: playback = v / SPEED).
Frames of one-shots and body motion are written as poses `P`; another character = another `style`."""
import math
import numpy as np
import bpy
from mathutils import Matrix
from scipy.interpolate import PchipInterpolator, CubicHermiteSpline
import rig

A = rig.A
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
# stoop: forward bend of the chest (deg); bounce: hip bob; stride: step length and speed; sway: side-to-side; arm: arm swing
ELDER = dict(stoop=3.0, bounce=1.0, stride=1.0, sway=1.0, arm=1.0, chin=0.0, width=1.0)
CHILD = dict(stoop=0.0, bounce=1.8, stride=1.05, sway=1.3, arm=1.6, chin=-4.0, width=1.0)
MAN = dict(stoop=0.0, bounce=1.25, stride=1.15, sway=.8, arm=1.3, chin=-2.0, width=1.1)
LADY = dict(stoop=0.0, bounce=.8, stride=.92, sway=1.25, arm=.7, chin=-3.0, width=.75)

LOOPS = dict(idle=120, walk=32, run=20, back=32, strafeL=28, strafeR=28, fall=24)
ONCE = dict(jump=14, land=18, dash=16, hit=18, win=75, lose=75)
NAMES = ['idle', 'walk', 'run', 'back', 'strafeL', 'strafeR', 'jump', 'fall', 'land', 'dash', 'hit', 'win', 'lose']
SPEED = dict(walk=1.05, run=3.8, back=.75, strafeL=.6, strafeR=.6)

J = rig.joints()
HEEL, BALL = A(0, .045, -.09), A(0, -.14, -.083)          # sole contact points seen from the ankle
ANKLE_Z = J['Foot'][2]


def Rx(d): return rig.rot(X, math.radians(d))
def Ry(d): return rig.rot(Y, math.radians(d))
def Rz(d): return rig.rot(Z, math.radians(d))
def euler(pitch, yaw, roll): return Rz(yaw) @ Rx(pitch) @ Ry(roll)        # +pitch bends forward, +yaw turns to the left


# ---------- a pose: named parameter vectors ----------
RELAXED_U, RELAXED_F = (.27, .02, -1), (.20, -.17, -1)


def P0():
    """Neutral standing pose. Arms are written as for the LEFT side: u upper arm, f forearm, then shrug, protract (deg)."""
    arm = list(RELAXED_U) + list(RELAXED_F) + [0, 0]
    return dict(hips=np.array([0, 0, -.012]), hr=np.zeros(3), ch=np.zeros(3), head=np.zeros(3),
                armL=np.array(arm, float), armR=np.array(arm, float),
                # foot: x, y of the flat ankle, lift, pitch (+ toe down), yaw (+ toe out), pivot (1 = roll on heel / ball)
                footL=np.array([.105, -.012, 0, 0, 9, 1.0]), footR=np.array([-.105, .032, 0, 0, 9, 1.0]))


def with_(P, **kw):
    Q = {k: v.copy() for k, v in P.items()}
    for k, v in kw.items():
        if isinstance(v, dict):
            names = dict(x=0, y=1, lift=2, pitch=3, yaw=4, pivot=5) if k.startswith('foot') else dict(shrug=6, protract=7)
            for n, val in v.items():
                if n == 'u': Q[k][0:3] = val
                elif n == 'f': Q[k][3:6] = val
                else: Q[k][names[n]] = val
        else:
            Q[k] = np.array(v, float)
    return Q


# ---------- solver: pose -> global rotations + hips offset ----------
def frame_of(d, hinge):
    d = rig.nrm(d)
    h = rig.nrm(hinge - d * (hinge @ d))
    return np.stack([d, h, np.cross(d, h)], 1)


def ankle_of(f, side):
    """-> ankle target, foot rotation, toes rotation."""
    m = 1 if side == 'L' else -1
    x, y, lift, pitch, yaw, pivot = f
    Y_ = Rz(m * yaw)
    R = Y_ @ Rx(pitch)
    p = BALL if pitch > 0 else HEEL
    a = A(x, y, ANKLE_Z + lift) + pivot * (Y_ @ p - R @ p)
    toes = Y_ @ Rx(pitch * (1 - pivot) * .25 if pitch > 0 else pitch)
    return a, R, toes


def solve(P, style):
    G = {}
    Gh = euler(*P['hr'])
    ch = P['ch'] + (style['stoop'], 0, 0)
    for n, k in (('Spine', .3), ('Chest', .65), ('UpperChest', 1.0)):
        G[n] = Gh @ euler(*(ch * k))
    G['Hips'] = Gh
    head = P['head'] + (style['chin'] + style['stoop'] * .15, 0, 0)
    G['Head'] = euler(*head)
    mid = (Matrix(G['UpperChest'].tolist()).to_quaternion().slerp(Matrix(G['Head'].tolist()).to_quaternion(), .45))
    G['Neck'] = np.array(mid.to_matrix())
    for s, m in (('L', 1), ('R', -1)):
        a = P['arm' + s]
        M = A(m, 1, 1)
        G.update(rig.arm(s, a[0:3] * M, a[3:6] * M, 0.0, a[6], a[7], G['UpperChest']))
    # legs: the hips come down smoothly when a foot would be out of reach
    L1 = np.linalg.norm(J['LowerLeg'] - J['UpperLeg'])
    L2 = np.linalg.norm(J['Foot'] - J['LowerLeg'])
    feet = {s: ankle_of(P['foot' + s], s) for s in 'LR'}
    hips = P['hips'].copy()
    allowed = [hips[2]]
    for s, m in (('L', 1), ('R', -1)):
        H0 = J['UpperLeg'] * A(m, 1, 1)
        H = J['Hips'] + hips * A(1, 1, 0) + Gh @ (H0 - J['Hips'])
        T = feet[s][0]
        flat = np.linalg.norm((T - H)[:2])
        allowed.append(T[2] + math.sqrt(max(((L1 + L2) * .9975) ** 2 - flat ** 2, .01)) - H[2])
    k = .006
    lo = min(allowed)
    hips[2] = lo - k * math.log(sum(math.exp(-(v - lo) / k) for v in allowed))
    for s, m in (('L', 1), ('R', -1)):
        H0, K0, F0 = (J[n] * A(m, 1, 1) for n in ('UpperLeg', 'LowerLeg', 'Foot'))
        H = J['Hips'] + hips + Gh @ (H0 - J['Hips'])
        T, Rf, Rt = feet[s]
        d = T - H
        dist = min(np.linalg.norm(d), (L1 + L2) * .9995)
        d = rig.nrm(d)
        h = Rz(m * P['foot' + s][4] * .8) @ X                  # knee hinge follows the toes: knees never go sideways
        h = rig.nrm(h - d * (h @ d))
        kn = rig.nrm(np.cross(d, h))                           # forward when the leg points down
        along = (L1 ** 2 + dist ** 2 - L2 ** 2) / (2 * dist)
        K = H + d * along + kn * math.sqrt(max(L1 ** 2 - along ** 2, 0))
        T = H + d * dist
        G['UpperLeg_' + s] = frame_of(K - H, h) @ frame_of(K0 - H0, X).T
        G['LowerLeg_' + s] = frame_of(T - K, h) @ frame_of(F0 - K0, X).T
        G['Foot_' + s], G['Toes_' + s] = Rf, Rt
    return G, hips


# ---------- locomotion ----------
def smooth_curve(pts):
    """Periodic C1 curve over phase 0..1."""
    p = np.array(pts, float)
    x = np.concatenate([p[:, 0] - 1, p[:, 0], p[:, 0] + 1])
    f = PchipInterpolator(x, np.tile(p[:, 1], 3))
    return lambda q: float(f(q % 1.0))


GAIT = dict(
    walk=dict(dir=(0, -1), duty=.62, lift=.085, width=.085, centre=(0, 0), yaw=7,
              pitch=[(0, -15), (.11, 0), (.34, 0), (.50, 11), (.62, 36), (.74, 24), (.88, -8)]),
    run=dict(dir=(0, -1), duty=.30, lift=.40, width=.075, centre=(0, .035), yaw=5,
             pitch=[(0, -4), (.07, 0), (.16, 10), (.30, 55), (.45, 72), (.66, 28), (.86, -6)]),
    back=dict(dir=(0, 1), duty=.62, lift=.065, width=.10, centre=(0, .015), yaw=10,
              pitch=[(0, 18), (.13, 0), (.42, 0), (.55, -6), (.62, -12), (.78, 2), (.9, 16)]),
    strafeL=dict(dir=(1, 0), duty=.60, lift=.070, width=.175, centre=(0, 0), yaw=8,
                 pitch=[(0, 5), (.10, 0), (.48, 0), (.62, 10), (.8, 6)]),
    strafeR=dict(dir=(-1, 0), duty=.60, lift=.070, width=.175, centre=(0, 0), yaw=8,
                 pitch=[(0, 5), (.10, 0), (.48, 0), (.62, 10), (.8, 6)]),
)


def foot_track(name, side, f, style):
    g = GAIT[name]
    m = 1 if side == 'L' else -1
    lead = 'R' if name == 'strafeR' else 'L'                 # this foot starts its stance at frame 0
    p = (f - (0 if side == lead else .5)) % 1.0
    T = LOOPS[name] / 30
    v = SPEED[name] * style['stride']
    duty, travel = g['duty'], v * T
    s0 = travel * duty / 2
    pivot = 1.0
    if p <= duty:
        s, lift = s0 - travel * p, 0.0
    elif name == 'run':                                       # flight: heel up to knee height behind, knee drives, foot paws back
        q = (p - duty) / (1 - duty)
        s1, slope = s0 - travel * duty, -travel * (1 - duty)
        qs = [0, .20, .43, .66, .84, 1]
        ss_ = [s1, s1 - .10, -.16, .17, .35, s0]
        d_ = PchipInterpolator(qs, ss_).derivative()(qs)
        d_[0] = d_[-1] = slope
        s = float(CubicHermiteSpline(qs, ss_, d_)(q))
        lift = max(0.0, float(PchipInterpolator([0, .20, .40, .66, .86, 1], [0, .30, .40, .22, .06, 0])(q)))
        pivot = max(0.0, 1 - q / .22) + max(0.0, (q - .80) / .20)        # in the air the foot turns about the ankle
    else:
        q = (p - duty) / (1 - duty)
        s1, slope = s0 - travel * duty, -travel * (1 - duty)     # leaves and lands at ground speed
        h00, h10, h01, h11 = 2 * q**3 - 3 * q**2 + 1, q**3 - 2 * q**2 + q, -2 * q**3 + 3 * q**2, q**3 - q**2
        s = h00 * s1 + h10 * slope + h01 * s0 + h11 * slope
        lift = g['lift'] * math.sin(math.pi * q) ** 2
    d = A(*g['dir'], 0)
    pos = A(m * g['width'], g['centre'][1], 0) + d * s
    if name.startswith('strafe'):
        trail = side != lead                              # the trailing foot passes a little behind: feet never collide
        pos += A(0, .055 if trail else -.050, 0)
    pitch = smooth_curve(g['pitch'])(p)
    return [pos[0], pos[1], lift, pitch, g['yaw'], pivot]


def loco(name, f, style):
    """Pose at phase f (0..1) of a locomotion loop."""
    w = 2 * math.pi * f
    c, s = math.cos(w), math.sin(w)
    bob = lambda at: math.cos(2 * (w - 2 * math.pi * at))     # twice a cycle, +1 at phase `at`
    b, sw, am = style['bounce'], style['sway'], style['arm']
    P = P0()
    P['footL'] = np.array(foot_track(name, 'L', f, style))
    P['footR'] = np.array(foot_track(name, 'R', f, style))
    u, fo = np.array(RELAXED_U, float), np.array(RELAXED_F, float)

    def arms(su, sf, base_u=u, base_f=fo, lag=.04):
        cl = math.cos(w - 2 * math.pi * lag)
        cf = math.cos(w - 2 * math.pi * (lag + .05))          # the forearm trails the upper arm
        for side, m in (('L', 1), ('R', -1)):
            P['arm' + side][0:3] = base_u + A(0, m * su * am * cl, 0)
            P['arm' + side][3:6] = base_f + A(0, m * sf * am * cf, 0)

    if name == 'walk':
        P['hips'] = A(.020 * sw * math.sin(w - .1), 0, -.040 + .017 * b * bob(.31))
        P['hr'] = A(1.5, -6.0 * c, -3.0 * sw * s)
        P['ch'] = A(4.5 + .8 * bob(.40), 5.0 * math.cos(w - .35), 1.8 * sw * math.sin(w - .35))
        P['head'] = A(1.0 + 1.3 * bob(.46), -1.0 * math.cos(w - .7), .4 * s)
        arms(.17, .27)
    elif name == 'run':
        P['hips'] = A(.012 * sw * math.sin(w - .1), -.055, -.070 - .029 * b * bob(.15))     # low on contact, high in flight
        P['hr'] = A(9, -9.0 * c, -3.0 * sw * s)                                             # the lean: the body is ahead of the feet
        P['ch'] = A(5 + 1.5 * bob(.22), 17.0 * math.cos(w - .25), 1.5 * s)
        P['head'] = A(3 + 2.0 * bob(.30), 0, 0)
        arms(.55, .50, A(.30, .14, -.95), A(.12, -.72, -.62))
    elif name == 'back':
        P['hips'] = A(.022 * sw * math.sin(w - .1), 0, -.042 + .012 * b * bob(.31))
        P['hr'] = A(0, 4.0 * c, -2.5 * sw * s)
        P['ch'] = A(1.0 + .8 * bob(.4), -3.5 * math.cos(w - .35), 1.5 * math.sin(w - .35))
        P['head'] = A(2.0 + 1.0 * bob(.46), 0, 0)
        arms(-.09, -.14, A(.34, .02, -1), A(.28, -.26, -.95))
    else:
        d = 1 if name == 'strafeL' else -1
        lead = 0 if d > 0 else 0.0
        P['hips'] = A(d * .022 * sw * math.sin(w - .3), 0, -.055 + .013 * b * bob(.30 + lead))
        P['hr'] = A(3, d * (3 + 3 * c), d * (-2.0 + 2.5 * s))
        P['ch'] = A(5 + .8 * bob(.4), -d * (3 + 3 * math.cos(w - .3)), d * (2.0 - 1.5 * math.sin(w - .4)))
        P['head'] = A(1.0 + bob(.46), 0, 0)
        cl = math.cos(w - .5)
        for side, m in (('L', 1), ('R', -1)):
            P['arm' + side][0:3] = A(.38 + .06 * am * cl, -.03, -1)
            P['arm' + side][3:6] = A(.34 + .08 * am * cl, -.28, -.92)
    return P


def idle(f, style):
    w = 2 * math.pi * f
    br = .5 - .5 * math.cos(2 * w)                            # two breaths in 4 s
    sh = math.sin(w)                                          # one slow weight shift
    sw = style['sway']
    P = P0()
    P['hips'] = A(.017 * sw * sh, 0, -.013 - .004 * (1 - math.cos(2 * w)) * .5 + .002 * br)
    P['hr'] = A(0, 2.0 * sh, -1.6 * sw * sh)
    P['ch'] = A(-1.6 * br, -1.6 * math.sin(w - .3), 1.3 * sw * math.sin(w - .25))
    P['head'] = A(1.0 + 1.4 * math.sin(2 * w - .9), 3.5 * (math.sin(w + .9) - math.sin(.9)), -.8 * math.sin(w - .5))
    for side, m in (('L', 1), ('R', -1)):
        P['arm' + side][6] = 2.2 * style['bounce'] * br
        P['arm' + side][0:3] = A(.27 + .015 * br, .02, -1)
        P['arm' + side][3:6] = A(.20, -.17 - .03 * math.sin(2 * w - 1.2), -1)
    return P


def fall(f, style):
    w = 2 * math.pi * f
    s, c = math.sin(w), math.cos(w)
    P = P0()
    P = with_(P, hips=(0, 0, .0), hr=(6, 0, 0), ch=(4 + 1.5 * s, 0, 0), head=(5 - 1.0 * s, 0, 0),
              footL=dict(x=.105, y=-.10, lift=.17 + .015 * s, pitch=16 + 3 * c, pivot=0),
              footR=dict(x=-.105, y=.11, lift=.25 - .015 * s, pitch=34 - 3 * c, pivot=0),
              armL=dict(u=(.80, -.02, -.60), f=(.78, -.30 + .05 * s, -.40 + .06 * c), shrug=4),
              armR=dict(u=(.80, -.02, -.60), f=(.78, -.30 - .05 * s, -.40 - .06 * c), shrug=4))
    return P


# ---------- one-shots: key poses, interpolated with flat ends ----------
def key_poses(keys):
    """[(frame, pose)] -> function frame -> pose (C1, monotone between keys, at rest at both ends)."""
    x = np.array([k for k, _ in keys], float)
    names = list(keys[0][1])
    cut = np.cumsum([len(keys[0][1][n]) for n in names])[:-1]
    V = np.array([np.concatenate([p[n] for n in names]) for _, p in keys])
    d = PchipInterpolator(x, V, axis=0).derivative()(x)
    d[0] = d[-1] = 0
    f = CubicHermiteSpline(x, V, d, axis=0)
    return lambda t: dict(zip(names, np.split(f(t), cut)))


def one_shot(name, style):
    I = idle(0, style)
    F = fall(0, style)
    both = lambda **kw: dict(armL=kw, armR=dict(kw))
    if name == 'jump':
        crouch = with_(I, hips=(0, .025, -.17), hr=(10, 0, 0), ch=(15, 0, 0), head=(2, 0, 0), **both(u=(.33, .42, -.86), f=(.22, .12, -.98), shrug=-2))
        push = with_(I, hips=(0, -.015, .0), hr=(4, 0, 0), ch=(0, 0, 0), head=(-6, 0, 0), footL=dict(pitch=34), footR=dict(pitch=34),
                     **both(u=(.55, -.20, -.82), f=(.48, -.55, -.68), shrug=9))
        return key_poses([(0, I), (5, with_(crouch, hips=(0, .022, -.15))), (8, crouch), (11, push), (14, F)])
    if name == 'land':
        touch = with_(F, hips=(0, 0, -.06), hr=(7, 0, 0), ch=(9, 0, 0), head=(6, 0, 0), **both(u=(.62, -.10, -.78), f=(.50, -.38, -.78), shrug=2))
        touch.update(footL=I['footL'].copy(), footR=I['footR'].copy())
        deep = with_(touch, hips=(0, .03, -.23), hr=(13, 0, 0), ch=(20, 0, 0), head=(9, 0, 0), **both(u=(.45, -.18, -.90), f=(.26, -.45, -.86), shrug=-3))
        up = with_(I, hips=(0, .008, -.06), ch=(6, 0, 0), head=(-1, 0, 0))
        return key_poses([(0, F), (3, touch), (7, deep), (12, up), (17, I), (18, I)])
    if name == 'dash':
        glide = with_(I, hips=(0, -.06, -.345), hr=(27, -8, 0), ch=(18, 5, 0), head=(6, 2, 0),
                      footL=dict(x=.10, y=-.45, lift=.035, pitch=-6, yaw=4, pivot=0), footR=dict(x=-.10, y=.66, lift=.125, pitch=62, yaw=10, pivot=0),
                      armL=dict(u=(.42, .55, -.72), f=(.34, .62, -.70), shrug=2), armR=dict(u=(.34, .66, -.67), f=(.26, .70, -.66), shrug=2))
        late = with_(glide, hips=(0, -.07, -.36), ch=(20, 5, 0), head=(4, 2, 0), footL=dict(y=-.46), footR=dict(y=.68))
        out = with_(I, hips=(0, .012, -.055), ch=(-2, 0, 0), head=(3, 0, 0))
        return key_poses([(0, I), (4, glide), (9, late), (13, out), (16, I)])
    if name == 'hit':
        jolt = with_(I, hips=(0, .045, -.03), hr=(-4, 6, 0), ch=(-15, 10, -3), head=(-19, -6, 4), footR=dict(x=-.12, y=.12, lift=.055, pitch=18),
                     armL=dict(u=(.52, -.26, -.82), f=(.45, -.70, -.55), shrug=9), armR=dict(u=(.48, .10, -.87), f=(.55, -.35, -.76), shrug=9))
        back = with_(I, hips=(0, .085, -.075), hr=(2, 9, 0), ch=(9, 7, -2), head=(10, -3, 2), footR=dict(x=-.13, y=.24, lift=0, pitch=0, yaw=16),
                     armL=dict(u=(.38, -.20, -.90), f=(.22, -.55, -.80), shrug=3), armR=dict(u=(.40, .12, -.91), f=(.36, -.20, -.91), shrug=3))
        gather = with_(I, hips=(0, .035, -.045), ch=(3, 2, 0), head=(-2, 0, 0), footR=dict(x=-.115, y=.13, lift=.045, pitch=12))
        return key_poses([(0, I), (3, jolt), (6, back), (10, with_(back, ch=(6, 4, 0), head=(2, 0, 0))), (13, gather), (17, I), (18, I)])
    if name == 'win':
        dip = with_(I, hips=(0, 0, -.045), ch=(6, 0, 0), head=(9, 0, 0))
        proud = with_(I, hips=(-.012, .004, -.008), hr=(-1, -4, 1.0), ch=(-6, -3, 0), head=(-11, 5, -2),
                      footL=dict(x=.12, y=-.075, yaw=16),
                      armR=dict(u=(.16, -.30, -.94), f=(-.66, -.30, .69), protract=4), armL=dict(u=(.24, .16, -.96), f=(-.04, .24, -.97), protract=-4))
        half = with_(dip, armR=dict(u=(.24, -.28, -.93), f=(-.10, -.85, -.10)), head=(2, 2, 0), ch=(0, -1, 0))
        nod = with_(proud, head=(9, 3, -1), ch=(-3, -3, 0))
        lift = with_(proud, head=(-12, 6, -2), ch=(-7, -3, 0))
        end = with_(proud, head=(-7, 7, -2), ch=(-5, -3, 0))
        planted = dict(footL=proud['footL'])
        stepping = with_(half, footL=dict(x=.113, y=-.045, lift=.035, yaw=13))
        return key_poses([(0, I), (8, dip), (11, with_(dip, footL=dict(lift=.012))), (15, stepping), (19, with_(half, **planted)), (24, proud), (36, proud), (45, nod), (55, lift), (64, end), (75, end)])
    if name == 'lose':
        sag = with_(I, hips=(0, .035, -.07), ch=(10, 0, 0), head=(12, 0, 0), **both(u=(.30, -.05, -.95), f=(.20, -.25, -.95), shrug=-4))
        step = with_(sag, hips=(.02, .045, -.11), hr=(4, -5, 0), footR=dict(x=-.11, y=.19, lift=.11, pitch=35), footL=dict(lift=0))
        down = with_(sag, hips=(.005, .05, -.30), hr=(8, -8, 0), ch=(13, 4, 0), head=(14, 0, 0),
                     footL=dict(x=.12, y=-.17, yaw=11), footR=dict(x=-.11, y=.37, lift=.110, pitch=62, yaw=4, pivot=0),
                     armL=dict(u=(.28, -.40, -.87), f=(-.02, -.80, -.60)), armR=dict(u=(.40, -.02, -.92), f=(.34, -.24, -.91)))
        knee = with_(down, hips=(.0, .055, -.455), hr=(9, -9, 0), ch=(20, 5, 0), head=(25, -3, 3),
                     footR=dict(x=-.11, y=.36, lift=.104, pitch=66),
                     armL=dict(u=(.22, -.52, -.83), f=(-.22, -.90, -.38), shrug=-2), armR=dict(u=(.34, -.06, -.94), f=(.20, -.22, -.96), shrug=-6))
        settle = with_(knee, hips=(0, .055, -.470), ch=(23, 5, 0), head=(31, -4, 3))
        over = with_(step, hips=(.02, .05, -.20), footL=dict(x=.115, y=-.09, lift=.05, yaw=10), footR=dict(y=.30, lift=.115, pitch=52))
        return key_poses([(0, I), (10, sag), (13, with_(sag, footR=dict(lift=.03))), (20, step), (26, over), (33, down), (46, knee), (56, with_(knee, hips=(0, .055, -.448), ch=(17, 5, 0))),
                          (66, settle), (75, settle)])
    raise KeyError(name)


def poses(name, style=ELDER):
    """-> list of pose dicts, one per frame 0..N."""
    if name in LOOPS:
        N = LOOPS[name]
        fn = idle if name == 'idle' else fall if name == 'fall' else (lambda f, st: loco(name, f, st))
        return [fn((i % N) / N, style) for i in range(N + 1)]
    f = one_shot(name, style)
    return [f(i) for i in range(ONCE[name] + 1)]


def solved(name, style=ELDER):
    return [solve(P, style) for P in poses(name, style)]


KEYED = None


def bake(rg, style=ELDER, names=NAMES, solver=None, loops=LOOPS):
    """Write the actions onto `rg` (fake users). Bones: the body only; chains and eyes stay free for the game."""
    rest = {b.name: np.array(b.matrix_local.to_3x3()) for b in rg.data.bones}
    par = {b.name: b.parent.name if b.parent else None for b in rg.data.bones}
    order = rig.order(rg)
    rg.animation_data_clear()
    for pb in rg.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion, pb.location = (1, 0, 0, 0), (0, 0, 0)
    for name in names:
        frames = (solver or solved)(name, style)
        old = bpy.data.actions.get(name)
        if old: bpy.data.actions.remove(old)
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        slot = act.slots.new(id_type='OBJECT', name='rig')
        bag = act.layers.new('layer').strips.new(type='KEYFRAME').channelbag(slot, ensure=True)
        keyed = [b for b in order if b in frames[0][0]]
        Q = {b: [] for b in keyed}
        L = []
        for G, hips in frames:
            full = {}
            for b in order:
                p = full[par[b]] if par[b] else np.eye(3)
                full[b] = G.get(b, p)
                if b in Q:
                    B = rest[b]
                    q = Matrix((B.T @ p.T @ full[b] @ B).tolist()).to_quaternion()
                    if Q[b] and q.dot(Q[b][-1]) < 0: q.negate()
                    Q[b].append(q)
            L.append(rest['Hips'].T @ hips)
        n = len(frames)

        def curve(path, i, vals):
            fc = bag.fcurves.new(path, index=i)
            fc.keyframe_points.add(n)
            co = np.zeros((n, 2), 'f4'); co[:, 0] = np.arange(n); co[:, 1] = vals
            fc.keyframe_points.foreach_set('co', co.ravel())
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
            fc.update()
        for b in keyed:
            for i in range(4): curve(f'pose.bones["{b}"].rotation_quaternion', i, [q[i] for q in Q[b]])
        for i in range(3): curve('pose.bones["Hips"].location', i, [v[i] for v in L])
        act.use_frame_range = True
        act.frame_start, act.frame_end = 0, n - 1
        act.use_cyclic = name in loops
        if name in SPEED: act['speed_mps'] = round(SPEED[name] * style['stride'], 3)
    for pb in rg.pose.bones:
        pb.rotation_quaternion, pb.location = (1, 0, 0, 0), (0, 0, 0)
    print('baked', len(names), 'actions', {n: int(bpy.data.actions[n].frame_end) for n in names})
