"""Hat, version 2: brim dia ~.50 waving up and down with a thick gold edge, tall crumpled cone with a bent tip,
oval blue gem in a gold leaf frame, gold cord. Head opening .185 x .215 (slim head + hair) at z 1.685."""
import math
import numpy as np
from fitlib import A, unit, curve, periodic, Part

TILT = math.radians(9)
C0 = A(0, .008, 1.692)
AX, AY = .0925, .1075
SPINE = curve([(0, 0, .008, 1.692), (.28, -.004, .012, 1.820), (.50, .006, .040, 1.925), (.68, .026, .075, 2.000),
               (.82, .066, .125, 2.030), (.92, .112, .168, 2.005), (1, .150, .196, 1.945)])
CRUMPLE = ((.30, 165, .15, .065), (.50, 20, .12, .060), (.64, 200, .22, .060), (.80, 150, .24, .052))


def tilt(P):
    q = P - C0
    c, s = math.cos(TILT), math.sin(TILT)
    return C0 + np.stack([q[..., 0], q[..., 1] * c + q[..., 2] * s, -q[..., 1] * s + q[..., 2] * c], -1)


def cone(u, s):
    u, s = np.broadcast_arrays(u, s)
    a = np.radians(u)
    P = SPINE(s)
    T = unit(SPINE(np.clip(s + .01, 0, 1)) - SPINE(np.clip(s - .01, 0, 1)))
    X = unit(np.broadcast_to(A(1, 0, 0), T.shape) - T * T[..., :1])
    Y = np.cross(T, X)
    rx = curve([(0, .097), (.12, .086), (.30, .068), (.50, .048), (.70, .032), (.88, .017), (1, .002)])(s)[..., 0]
    ry = rx * (AY / AX) * (1 - .10 * s)
    k = 1.0
    for s0, au, amp, w in CRUMPLE:
        side = np.exp(-(((u - au - 40 * (s - s0) * 8 + 180) % 360 - 180) / 85) ** 2)
        d = (s - s0) / w
        k = k + amp * side * (np.exp(-(d - .9) ** 2) - .85 * np.exp(-(d + .45) ** 2))
    return P + X * (rx * k * np.sin(a))[..., None] - Y * (ry * k * np.cos(a))[..., None]


def brim(u, v):
    a = np.radians(u)
    R = periodic([(0, .247), (50, .252), (90, .258), (135, .248), (180, .258), (225, .248), (270, .258), (310, .252)])(u)[..., 0]
    inner = np.stack([AX * np.sin(a), -AY * np.cos(a), 0 * a], -1)
    outer = np.stack([R * np.sin(a), -R * np.cos(a), 0 * a], -1)
    V = v[:, None, None]
    P = C0 + inner[None] * (1 - V) + outer[None] * V
    lift = -.004 * np.cos(a) ** 8 - .012 * np.cos(a) ** 2 + .022 * np.sin(a) ** 2 + .020 * np.sin(3 * a + .6) + .008 * np.sin(5 * a)
    V = v[:, None]
    P[..., 2] += lift * V ** 1.7 + .010 * np.sin(math.pi * V)
    return P


def build(lo=False):
    part = Part(lo)
    part.tag = 'hat'
    u = np.linspace(0, 360, part.q(49, 19))[:-1]
    v = np.array(part.q([0, .25, .5, .72, .88, 1.0], [0, .55, 1.0]))
    B = tilt(brim(u, v))
    part.shell(B, 'main', 'brim', 'brim', lining='main', lin_style='main', closed=True, t=.008, ref=lambda P: P - A(0, 0, 1), lin_res=.3)
    part.tube(B[-1] - A(0, 0, .004), .0075, part.q(5, 3), 'gold', closed_path=True)            # the thick gold edge
    s = np.linspace(0, 1, part.q(24, 10))[:, None]
    U = np.linspace(0, 360, part.q(23, 11))[:-1]
    P = tilt(cone(U[None], s * .995))
    w = np.zeros(P.shape[:2])
    for s0, au, amp, wd in CRUMPLE:
        side = np.exp(-(((U[None] - au + 180) % 360 - 180) / 85) ** 2)
        d = (s - s0) / wd
        w += side * (np.exp(-(d - .9) ** 2) - .9 * np.exp(-(d + .35) ** 2))
    part.shell(P, 'main', 'cone', 'cone', inner=False, closed=True, ref=lambda P: np.broadcast_to(C0, P.shape), fields=dict(w=w))

    def on(ud, s, out=.008):
        p = cone(np.array(ud % 360.0), np.array(s))
        return tilt(p + unit(p - SPINE(np.array(s))) * out)
    for k, (s0, ph, r) in enumerate(((.085, 0, .0052), (.11, 1.8, .0036))):                      # gold cord, two turns of it
        part.tube([on(t, s0 + .012 * math.sin(math.radians(t) * 2 + ph)) for t in np.linspace(0, 360, part.q(27, 13))[:-1]],
                  r, part.q(4, 3), 'gold', closed_path=True)
    # front ornament: oval gem, gold frame, leaf points
    u0, s0 = 12, .105
    c = on(u0, s0, .010)
    ex = unit(on(u0 + 4, s0) - on(u0 - 4, s0)); ez = unit(on(u0, s0 + .03) - on(u0, s0 - .03))
    n = unit(np.cross(ex, ez))
    if n @ (c - tilt(SPINE(np.array(s0)))) < 0: n = -n
    part.ball(c + n * .006, np.array([ex * .021, ez * .030, n * .012]), 'gem', 12, 6)
    part.tube([c + n * .007 + ex * .024 * math.cos(a) + ez * .033 * math.sin(a) for a in np.linspace(0, 2 * math.pi, part.q(21, 9))[:-1]],
              .0055, 4, 'gold', closed_path=True)
    for ang, L in ((90, .082), (140, .052), (40, .052), (180, .048), (0, .048), (215, .044), (325, .044), (270, .050)):
        a = math.radians(ang)
        d = ex * math.cos(a) + ez * math.sin(a)
        p0 = c + ex * .023 * math.cos(a) + ez * .032 * math.sin(a)
        part.tube([p0, p0 + d * (L - .03) * .5 + n * .004, p0 + d * (L - .026)], [.0080, .0075, .0006], 4, 'gold')
    return part


def hat_chain(C):
    C['Hat'] = C['Hat'][:2] + ([tilt(SPINE(np.array(x))) for x in (.30, .54, .76, 1.0)], C['Hat'][3])
    return C
