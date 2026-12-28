"""Wizard hat hat1 for fit0: wide waved brim, tall folded cone bending back to the left, band, ribbon."""
import math
import numpy as np
from fitlib import A, unit, curve, periodic, samples, Part

TILT = math.radians(8)
C0 = A(0, .006, 1.700)                       # centre of the head opening
AX, AY = .105, .120                          # inner ellipse half axes
# cone spine: (s, x, y, z)
SPINE = curve([(0, 0, .006, 1.700), (.30, -.004, .012, 1.828), (.52, .012, .062, 1.922), (.70, .038, .102, 1.985), (.85, .090, .170, 1.990), (1, .140, .222, 1.925)])


def tilt(P):
    """Rotate about X through C0: front goes up, back goes down."""
    q = P - C0
    c, s = math.cos(TILT), math.sin(TILT)
    y = q[..., 1] * c + q[..., 2] * s * 1.0
    z = -q[..., 1] * s + q[..., 2] * c
    return C0 + np.stack([q[..., 0], y, z], -1)


def cone(u, s):
    """u: degrees around, s: 0 base .. 1 tip."""
    u, s = np.broadcast_arrays(u, s)
    a = np.radians(u)
    P = SPINE(s)
    T = unit(SPINE(np.clip(s + .01, 0, 1)) - SPINE(np.clip(s - .01, 0, 1)))
    # frame carried along the curve (side axis stays near +X, so the drooping tip never turns over)
    X = unit(np.broadcast_to(A(1, 0, 0), T.shape) - T * T[..., :1])
    Y = np.cross(T, X)                                                # back
    rx = curve([(0, .110), (.15, .097), (.35, .074), (.55, .052), (.75, .033), (.9, .018), (1, .003)])(s)[..., 0]
    ry = rx * (AY / AX) * (1 - .12 * s)
    k = 1.0
    for s0, au, amp, w in ((.33, 170, .17, .075), (.56, 195, .21, .066), (.76, 160, .23, .055)):
        side = np.exp(-(((u - au - 40 * (s - s0) * 8 + 180) % 360 - 180) / 85) ** 2)
        d = (s - s0) / w
        k = k + amp * side * (np.exp(-(d - .9) ** 2) - .85 * np.exp(-(d + .45) ** 2))
    return P + X * (rx * k * np.sin(a))[..., None] - Y * (ry * k * np.cos(a))[..., None]


def brim(u, v):
    """u degrees, v: 0 head opening .. 1 rim."""
    a = np.radians(u)
    R = periodic([(0, .245), (50, .262), (90, .270), (140, .258), (180, .272), (225, .252), (270, .262), (315, .255)])(u)
    R = R[..., 0] if R.ndim > a.ndim else R
    inner = np.stack([AX * np.sin(a), -AY * np.cos(a), 0 * a], -1)
    outer = np.stack([R * np.sin(a), -R * 1.02 * np.cos(a), 0 * a], -1)
    V = v[:, None, None]
    P = C0 + inner[None] * (1 - V) + outer[None] * V
    c2 = np.cos(a) ** 2
    lift = -.010 * np.cos(a) ** 8 - .022 * np.cos(a) ** 2 + .020 * np.sin(a) ** 2 + .014 * np.sin(3 * a + .6) + .006 * np.sin(5 * a)
    V = v[:, None]
    P[..., 2] += lift * V ** 1.7 + .008 * np.sin(math.pi * V)
    return P


def cone_rows(n):
    """Rows spread by length and bending, so the silhouette turns evenly."""
    t = np.linspace(0, 1, 600)
    P = cone(np.array([0., 90, 180, 270])[None], t[:, None] * .995)
    d = np.diff(P, axis=0)
    ang = np.arccos(np.clip((unit(d[1:]) * unit(d[:-1])).sum(-1), -1, 1)).max(1)
    ang = np.convolve(ang, np.ones(9) / 9, mode='same')
    ln = np.linalg.norm(d, axis=-1).max(1)[1:]
    w = np.concatenate([[0], np.cumsum(ln / ln.sum() + 1.5 * ang / ang.sum())])
    return np.interp(np.linspace(0, w[-1], n), w, t[1:])


def build(lo=False):
    part = Part(lo)
    part.tag = 'hat'
    u = np.linspace(0, 360, part.q(45, 17))[:-1]
    v = np.array(part.q([0, .33, .66, .87, 1.0], [0, .55, 1.0]))
    B = tilt(brim(u, v))
    ref = lambda P: P - A(0, 0, 1)
    part.shell(B, 'main', 'brim', 'brim', lining='main', lin_style='main', closed=True, t=.007, ref=ref, lin_res=.3)
    s = cone_rows(part.q(23, 9))[:, None]
    U = np.linspace(0, 360, part.q(23, 11))[:-1]
    P = tilt(cone(U[None], s * .995))
    w = np.zeros(P.shape[:2])
    for s0, au in ((.33, 170), (.56, 195), (.76, 160)):
        side = np.exp(-(((U[None] - au + 180) % 360 - 180) / 85) ** 2)
        d = (s - s0) / .06
        w += side * (np.exp(-(d - .9) ** 2) - .9 * np.exp(-(d + .35) ** 2))
    part.shell(P, 'main', 'cone', 'cone', inner=False, closed=True, ref=lambda P: np.broadcast_to(C0, P.shape), fields=dict(w=w))
    # embroidered band (painted), with a little thickness
    s = np.array([.108, .060, .006])[:, None] if not lo else np.array([.108, .006])[:, None]
    P = cone(U[None], s)
    c = SPINE(s + 0 * U[None])
    part.shell(tilt(P + unit(P - c) * .0048), 'second', 'hatband', 'hatband', inner=False, closed=True, ref=lambda P: np.broadcast_to(C0, P.shape), res=2.4)

    def on(ud, s, out=.011):
        p = cone(np.array(ud % 360.0), np.array(s))
        return tilt(p + unit(p - SPINE(np.array(s))) * out)
    u0, s0 = 38, .068
    c = on(u0, s0)
    ex = unit(on(u0 + 4, s0) - on(u0 - 4, s0)); ez = unit(on(u0, s0 + .02) - on(u0, s0 - .02))
    n = unit(np.cross(ex, ez))
    if n @ (c - tilt(SPINE(np.array(s0)))) < 0: n = -n
    part.star(c + n * .006, ex, ez, n)
    # two ribbon tails at the back
    for m, L, dx, name in ((1, 1.0, .030, 'ribbonL'), (-1, .82, -.014, 'ribbonR')):
        p0 = on(180 - m * 9, .06, .006)
        t = np.array(part.q([0, .11, .22, .33, .44, .55, .66, .77, .88, .95, 1], [0, .25, .55, .8, 1]), float)[:, None]
        u_ = np.array([0, .5, 1.0])
        path = curve([(0, p0[0], p0[1], p0[2]), (.18, p0[0] + dx * .5, .165, 1.690), (.45, p0[0] + dx, .188, 1.585), (.75, p0[0] + dx * 1.8, .190, 1.475), (1, p0[0] + dx * 2.6, .212, 1.375)])(t[:, 0] * L)
        wd = .017 + .016 * t
        P = path[:, None, :] + A(1, 0, 0) * (wd * (2 * u_ - 1))[..., None]
        P[..., 1] += .010 * np.sin(t * 7 + m) * (2 * u_ - 1) * t + (.004 if m > 0 else 0)
        P[-1, :, 2] -= .035 * np.abs(2 * u_ - 1)
        part.shell(P, 'main', name, 'ribbon', lin_style='second', ref=lambda P: P - A(0, 1, 0), lin_res=.3)
    return part


def hat_chain(C):
    s = [.30, .54, .76, 1.0]
    C['Hat'] = C['Hat'][:2] + ([tilt(SPINE(np.array(x))) for x in s], C['Hat'][3])
    return C
