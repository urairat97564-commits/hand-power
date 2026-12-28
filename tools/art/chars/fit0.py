"""Outfit fit0 "grand archmage" + hat1, parametric over the Body mannequin: _h / _l meshes, atlas maps, skin weights.
  fit0.py (geometry, main build -> fit0.blend + maps) · fitlib.py · fitpaint.py (maps) · fitskin.py (weights)
  fit0test.py (poses, penetration, pictures) · fit0pack.py (packed size)
Angles th: degrees around the body, 0 = front (-Y), 90 = character's left (+X)."""
import math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy
from scipy.ndimage import gaussian_filter
import rig, body, toon
from scipy.interpolate import CubicSpline
from fitlib import A, unit, curve, periodic, samples, Part, tris, layout
import fitpaint, fitskin

WAIST, CY = 1.03, .004


class Fit:
    def __init__(s, B):
        s.B, s.J = B, B.J
        th = np.arange(0, 361, 3.0)
        z = np.arange(.80, 1.4801, .01)
        T, Z = np.meshgrid(th, z)
        d = np.stack([np.sin(np.radians(T)), -np.cos(np.radians(T))], -1)
        lo, hi = np.zeros_like(T), np.full_like(T, .34)
        for _ in range(14):
            r = (lo + hi) / 2
            P = np.stack([r * d[..., 0], CY + r * d[..., 1], Z], -1)
            v = np.minimum(B.group_sdf(P, 'torso', False), np.minimum(B.group_sdf(P, 'legL', False), B.group_sdf(P, 'legR', False)))
            lo, hi = np.where(v < 0, r, lo), np.where(v < 0, hi, r)
        R = np.maximum(lo, curve([(.8, .06), (1.40, .06), (1.48, .058)])(z)[:, 0][:, None])
        R = gaussian_filter(R, (1.6, 2.5), mode=('nearest', 'wrap'))
        from scipy.interpolate import RegularGridInterpolator as G
        s._r = G((z, th), R)

    def r(s, th, z):
        th, z = np.broadcast_arrays(np.asarray(th, float), np.asarray(z, float))
        return s._r(np.stack([np.clip(z, .80, 1.48), th % 360], -1)).reshape(th.shape)

    @staticmethod
    def polar(th, r, z):
        a = np.radians(th)
        return np.stack(np.broadcast_arrays(r * np.sin(a), CY - r * np.cos(a), z), -1)

    def clear(s, P, c, it=3):
        """Push points out of the mannequin to distance >= c."""
        P = P.copy()
        for _ in range(it):
            d = s.B.sdf(P)
            m = d < c
            if not m.any(): break
            Q = P[m]
            g = np.stack([s.B.sdf(Q + e) - s.B.sdf(Q - e) for e in np.eye(3) * .003], -1)
            P[m] = Q + unit(g) * (c - d[m])[:, None]
        return P


def smooth_grid(P, it, closed=False):
    for _ in range(it):
        Q = P.copy()
        Q[1:-1] = .5 * P[1:-1] + .25 * (P[:-2] + P[2:])
        P = Q.copy()
        if closed:
            Q = .5 * P + .25 * (np.roll(P, 1, 1) + np.roll(P, -1, 1))
        else:
            Q[:, 1:-1] = .5 * P[:, 1:-1] + .25 * (P[:, :-2] + P[:, 2:])
        P = Q
    return P


def ridges(th, spec):
    """Hand-placed folds: spec = [(angle, width, height)]; rounded crests, flatter between."""
    out = 0.0
    for c, w, h in spec:
        d = (th - c + 180) % 360 - 180
        out = out + h * np.exp(-np.abs(d / w) ** 1.6)
    return out


# ---------- designed folds ----------
def fold(u, feats):
    """feats = [(u, v)], v alternating crest (+) / valley (-): rounded crests, creased valleys."""
    f = np.array(feats, float)
    i = np.clip(np.searchsorted(f[:, 0], u, 'right') - 1, 0, len(f) - 2)
    t = np.clip((u - f[i, 0]) / (f[i + 1, 0] - f[i, 0]), 0, 1)
    a, b = f[i, 1], f[i + 1, 1]
    k = np.where(b > a, np.sin(math.pi / 2 * t), 1 - np.cos(math.pi / 2 * t))
    return a + (b - a) * k


def columns(feats, sub=(.3, .65), extra=()):
    """Grid columns that follow the folds: every crest / valley plus points between."""
    L = []
    for (a, va), (b, vb) in zip(feats[:-1], feats[1:]):
        L += [a] + [a + (b - a) * t for t in (sub if vb > va else sub[:1] and (.5,))]
    L += [feats[-1][0]] + list(extra)
    u = np.array(sorted(set(np.round(L, 4))))
    keep = [u[0]]
    for x in u[1:]:
        if x - keep[-1] > .012: keep.append(x)
    keep[-1] = u[-1]
    return np.array(keep)


smooth = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))


# ---------- coat ----------
HEM_E = periodic([(0, .275, 0), (90, .265, 0), (180, .265, 0), (270, .265, 0)])


def coat_r(F, th, z, off=0.0):
    """Coat skirt without folds (also used for the skirt bones)."""
    k = np.clip((WAIST - z) / (WAIST - .12), 0, 1)
    waist = F.r(th, WAIST) + .030
    r = waist + (HEM_E(th)[..., 0] - waist) * (k ** .85)
    hips = F.r(th, np.maximum(z, .86)) + .030
    return np.where(z > .84, np.maximum(r, hips), r) + off


def edge_th(z):
    """Half angle of the coat's front opening."""
    return curve([(.25, 58), (.55, 42), (.80, 26), (.97, 13), (1.03, 11), (1.10, 11), (1.20, 15), (1.32, 25), (1.40, 37), (1.455, 46)])(z)[..., 0]


def bodice_pt(F, th, z, extra=0.0):
    off = .019 + .006 * np.clip((z - 1.12) / .1, 0, 1) - .014 * np.clip((z - 1.40) / .05, 0, 1)
    return F.polar(th, F.r(th, z) + off + extra, z)


# tension folds: (th, z) from the sash towards chest and armpit (mirrored for the right side), back pair
PULLS = [[(15, 1.095), (32, 1.155), (66, 1.265)], [(27, 1.09), (50, 1.13), (84, 1.20)], [(19, 1.10), (23, 1.17), (33, 1.235)],
         [(168, 1.095), (148, 1.16), (120, 1.25)]]


def coat(F, part):
    u = np.linspace(0, 1, part.q(27, 11))
    v = np.linspace(0, 1, part.q(10, 4))[:, None]
    z = .99 + (1.452 - .99) * v * np.ones_like(u)
    e = edge_th(z)
    th = e + (360 - 2 * e) * u
    part.tag = 'torso'
    part.shell(F.clear(bodice_pt(F, th, z), .011), 'main', 'bodice', 'bodice', inner=False, res=.85)
    # skirt: four swallow-tailed panels, each with two deep pipe folds; the grid columns run down the folds
    PAN = (('FL', None, 100, .24, .27, .10, .010, 0, .052, [(0, .2), (.12, .7), (.27, -1), (.46, 1), (.63, -1), (.81, .9), (1, -.5)]),
           ('BL', 91, 184, .76, .10, .17, 0, None, .030, [(0, -.3), (.16, 1), (.34, -1), (.55, .9), (.72, -1), (.87, .7), (1, -.3)]),
           ('BR', 176, 269, .28, .14, .14, .004, None, .030, [(0, -.3), (.13, .7), (.28, -1), (.45, .9), (.66, -1), (.84, 1), (1, -.3)]),
           ('FR', 260, None, .76, .31, .09, .013, 1, .052, [(0, -.5), (.19, .9), (.37, -1), (.54, 1), (.73, -1), (.88, .7), (1, .2)]))
    part.tag = 'skirt'
    for name, a0, a1, ut, zt, rise, lay, front, amp, feats in PAN:
        u = columns(feats, part.q((.5,), ()), part.q((.035, .075, .925, .965), (.06, .94)))
        v = (part.q(np.array([0, .11, .23, .36, .50, .63, .76, .86, .94, 1]), np.array([0, .25, .52, .78, 1])))[:, None]
        w = fold(u, feats)
        corner = .030 * (np.clip(1 - u / .08, 0, 1) ** 2 + np.clip(1 - (1 - u) / .08, 0, 1) ** 2)
        hz = zt + rise * (np.abs(u - ut) / max(ut, 1 - ut)) ** .85 - .022 * w + corner
        z = 1.02 + (hz - 1.02) * v * np.ones_like(u)
        e = edge_th(z)
        t0 = e if a0 is None else a0 + 0 * z
        t1 = 360 - e if a1 is None else a1 + 0 * z
        th = t0 + (t1 - t0) * u
        k = np.clip((1.0 - z) / .72, 0, 1)
        r = coat_r(F, th, z, lay) + amp * k ** .9 * w + .006 * np.clip(k * 9, 0, 1) * w
        flare = np.clip((.95 - z) / .7, 0, 1)
        if front == 0: r = r + .022 * flare * np.exp(-(u / .14) ** 2)
        if front == 1: r = r + .022 * flare * np.exp(-((1 - u) / .14) ** 2)
        r = np.where(z > .86, np.maximum(r, F.r(th, np.maximum(z, .86)) + .024 + lay), r)
        part.shell(F.polar(th, r, z), 'main', 'coat_' + name, 'coat', lin_style='coatlin', t=.005,
                   inner=lambda j, v=v: v[j + 1, 0] > .3, fields=dict(w=w[None]), lin_res=.25)


def inner(F, part):
    u = np.linspace(0, 1, part.q(9, 5))
    v = np.linspace(0, 1, part.q(8, 4))[:, None]
    th = (-52 + 104 * u) % 360 * np.ones((len(v), 1))
    z = 1.448 + (.99 - 1.448) * v * np.ones_like(u)
    part.tag = 'torso'
    part.shell(F.clear(F.polar(th, F.r(th, z) + .009 - .004 * np.clip((z - 1.40) / .05, 0, 1), z), .007, 2), 'second', 'inner_top', 'inner_top', inner=False, res=.8)
    # long skirt of the robe to mid shin, slit in the centre front so the boots flash when walking
    part.tag = 'skirt'
    for m, zend, lay, name in ((1, .27, .0, 'L'), (-1, .295, .003, 'R')):
        feats = [(0, .15), (.24, .8), (.46, -1), (.68, 1), (.84, -1), (1, .3)]
        u = columns(feats, part.q((.5,), ()), part.q((.09,), ()))
        v = part.q(np.array([0, .13, .28, .43, .58, .72, .84, .93, 1]), np.array([0, .3, .6, .82, 1]))[:, None]
        w = fold(u, feats)
        corner = .025 * np.clip(1 - u / .1, 0, 1) ** 2
        hz = zend + .055 * u ** 1.5 - .014 * w + corner
        z = 1.02 + (hz - 1.02) * v * np.ones_like(u)
        slit = 13 * np.clip((.70 - z) / .42, 0, 1) ** 1.2 - .4
        th = m * (slit + (76 - slit) * u)
        k = np.clip((1.0 - z) / .65, 0, 1)
        r = np.maximum(F.r(th, np.maximum(z, .86)), F.r(th, .93) - .02) + .012 + lay + .040 * k + .022 * k * w
        part.shell(F.polar(th % 360, r, z), 'second', 'robe_' + name, 'inner_skirt', lin_style='second', res=1.6,
                   inner=lambda j, v=v: v[j, 0] > .45, fields=dict(w=w[None]), lin_res=.25)

    # standing collar: high at sides and back, two wings folded open beside the beard
    u = np.linspace(0, 1, part.q(27, 11))
    v = np.linspace(0, 1, part.q(4, 2))[:, None]
    th = 30 + 300 * u
    top = curve([(30, 1.512), (48, 1.490), (80, 1.496), (130, 1.504), (180, 1.508), (230, 1.504), (280, 1.496), (312, 1.490), (330, 1.512)])(th)[:, 0]
    z = 1.42 + (top - 1.42) * v
    wing = np.exp(-((th - 30) / 34) ** 2) + np.exp(-((330 - th) / 34) ** 2)
    th = th * np.ones((len(v), 1))
    rr = .064 + .004 * np.sin(np.radians(th / 2)) + .014 * np.clip(-np.cos(np.radians(th)), 0, 1) * (1 - v) + (.012 + .040 * wing) * v ** 2
    P = np.stack([rr * np.sin(np.radians(th)), .010 - rr * 1.04 * np.cos(np.radians(th)), z * np.ones_like(th)], -1)
    part.tag = 'collar'
    part.shell(P, 'main', 'collar', 'collar', lin_style='second', ref=lambda P: P * A(0, 0, 1) + A(0, .01, 0), res=1.3, lin_res=.6)
    part.tube([(-.034, -.062, 1.447), (-.017, -.071, 1.437), (0, -.074, 1.433), (.017, -.071, 1.437), (.034, -.062, 1.447)], .0032, 4)
    for m in (1, -1):
        part.ball((.036 * m, -.062, 1.448), np.diag((.009, .006, .011)), 'gold', 6, 4)


# ---------- shoulder mantle ----------
def pointed(tips, sag):
    """Mantle edge: tips = [(deg, x, y, z)], runs between them sag up into sharp points."""
    T = np.array(tips + [(tips[0][0] + 360,) + tuple(tips[0][1:])], float)

    def f(d):
        d = (np.asarray(d, float) - T[0, 0]) % 360 + T[0, 0]
        i = np.clip(np.searchsorted(T[:, 0], d, 'right') - 1, 0, len(T) - 2)
        k = ((d - T[i, 0]) / (T[i + 1, 0] - T[i, 0]))[..., None]
        P = T[i, 1:] * (1 - k) + T[i + 1, 1:] * k
        bulge = 4 * k * (1 - k)
        P[..., :2] *= 1 + .06 * bulge
        P[..., 2] += sag * bulge[..., 0] ** 1.4
        return P
    return f


# three smooth rings from the neck over the shoulder ball; the edge falls over the upper arm to a point
RING0 = periodic([(0, 0, -.062, 1.436), (90, .070, .008, 1.468), (180, 0, .082, 1.482), (270, -.070, .008, 1.468)])
RING1 = periodic([(0, 0, -.100, 1.410), (45, .100, -.092, 1.432), (90, .165, .006, 1.468), (135, .105, .092, 1.440), (180, 0, .112, 1.425),
                  (225, -.105, .092, 1.438), (270, -.160, .006, 1.466), (315, -.098, -.090, 1.432)])
RING2 = periodic([(0, 0, -.128, 1.365), (45, .160, -.130, 1.370), (90, .285, .000, 1.420), (135, .170, .130, 1.375), (180, 0, .150, 1.335),
                  (225, -.165, .130, 1.375), (270, -.265, .000, 1.418), (315, -.150, -.122, 1.375)])
M_FEATS = [(7, .3), (25, -1), (44, 1), (66, -1), (90, .7), (114, -1), (138, .9), (159, -1), (180, 1), (201, -1), (222, .9), (246, -1), (270, .7), (294, -1), (318, 1), (338, -1), (353, .3)]


TIPS = [(0, 0, -.140, 1.318), (44, .160, -.160, 1.235), (90, .408, -.004, 1.262), (138, .175, .160, 1.255), (180, 0, .178, 1.168),
        (222, -.165, .155, 1.265), (270, -.362, -.004, 1.286), (318, -.130, -.145, 1.272)]
EDGE = pointed(TIPS, .024)
UNDER = periodic([(0, 0, -.146, 1.272), (44, .175, -.170, 1.190), (90, .440, -.004, 1.228), (138, .190, .172, 1.208), (180, 0, .190, 1.120),
                  (222, -.180, .168, 1.218), (270, -.394, -.004, 1.252), (318, -.142, -.155, 1.227)])


def off_sleeve(F, P, gap):
    """Keep points outside the sleeve tube round the upper arm (the source of the notch at the shoulder tips)."""
    for m, side in ((1, 'L'), (-1, 'R')):
        S = F.J['UpperArm'] * A(m, 1, 1)
        d = rig.ARM_DIR[side]
        t = (P - S) @ d
        rad = P - S - t[..., None] * d
        rho = np.linalg.norm(rad, axis=-1)
        need = (.052 + gap) * smooth((t + .07) / .07)
        push = np.where((t < .32) & (P[..., 0] * m > .10), np.clip(need - rho, 0, None), 0)
        P = P + unit(rad) * push[..., None]
    return P


def mantle_surf(F, th, s, c=.038, under=False):
    """th 1-D degrees, s 1-D (0 neck .. 1 edge). under: the ivory layer, with its own smooth edge."""
    K = np.stack([RING0(th), RING1(th), RING2(th), (UNDER if under else EDGE)(th)])
    f = CubicSpline([0, .30, .64, 1], K, axis=0, bc_type='natural')
    s = np.asarray(s, float)
    P = f(s)
    n = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
    n *= np.where((n * (P - A(0, 0, 1.15))).sum(-1, keepdims=True) < 0, -1, 1)
    w = fold(th, M_FEATS)
    P = P + n * (.015 * np.clip((s - .12) / .88, 0, 1) ** 1.1)[:, None, None] * (w[None, :, None] + .35)
    if under: P = P - n * .019                # well inside: the ivory never pokes through the navy
    gap = .010 if under else .024
    P = off_sleeve(F, F.clear(P, c), gap)
    P = F.clear(smooth_grid(P, 2), c - .002)
    return off_sleeve(F, smooth_grid(off_sleeve(F, P, gap), 1), gap)


def mantle(F, part):
    feats = [((a - 7) / 346, v) for a, v in M_FEATS]
    u = columns(feats, part.q((.5,), ()), part.q(np.linspace(0, 1, 48), ()))
    th = 7 + 346 * u
    w = fold(th, M_FEATS)
    part.tag = 'mantle'
    for under, s_, c, key, name in ((False, part.q([0, .08, .16, .25, .35, .46, .58, .70, .81, .90, .96, 1.0], [0, .18, .4, .65, .88, 1.0]), .043, 'main', 'mantle'),
                                    (True, part.q([.66, .76, .86, .93, 1.0], [.7, 1.0]), .028, 'second', 'mantle_under')):
        s_ = np.array(s_, float)
        P = mantle_surf(F, th, s_, c, under)
        part.shell(P, key, name, 'under' if under else 'mantle', lin_style='second', t=.005, res=.75 if under else 1.0, lin_res=.25,
                   inner=lambda j, s_=s_: s_[j + 1] > (.9 if under else .82), ref=lambda P: P * A(.3, .3, 0) + A(0, 0, 1.15),
                   fields=dict(w=w[None]), sides=True)
    # brooch with the element gem on the left collar bone (clear of the beard)
    G = mantle_surf(F, np.array([33.0, 36, 39]), np.linspace(0, 1, 21))
    part.tag = f'rigid|mantle|{G[14, 1, 0]:.3f}|{G[14, 1, 1]:.3f}|{G[14, 1, 2]:.3f}'
    j = 14
    p = G[j, 1]
    n = unit(np.cross(G[j, 2] - G[j, 0], G[j + 1, 1] - G[j - 1, 1]))
    if n[1] > 0: n = -n
    x = unit(np.cross(A(0, 0, 1), n)); y = np.cross(n, x)
    p = p + n * .009
    part.ball(p, np.array([x * .033, y * .033, n * .007]), 'gold', part.q(16, 8), 4)
    part.tube([p + n * .007 + (x * math.cos(a) + y * math.sin(a)) * .027 for a in np.linspace(0, 2 * math.pi, part.q(19, 9))[:-1]], .0045, 4, 'gold', closed_path=True)
    part.ball(p + n * .008, np.array([x * .0225, y * .0225, n * .016]), 'gem', 10, 6)
    for k_ in range(4):
        a = math.pi / 2 * k_
        d = x * math.cos(a) + y * math.sin(a)
        part.tube([p + d * .028, p + d * .040, p + d * (.062 if k_ == 3 else .048)], [.0085, .0055, .0006], 4, 'gold')
    G = mantle_surf(F, np.array([320.0, 322, 324]), np.linspace(0, 1, 11))
    q = G[7, 1] + unit(np.cross(G[7, 2] - G[7, 0], G[8, 1] - G[6, 1]) * -1) * .0
    q = q + unit(q - A(0, 0, 1.2)) * .012
    t = np.linspace(0, 1, part.q(14, 6))[:, None]
    part.tag = 'chain'                  # skinned like the mantle, but never tucked
    part.tube(F.clear(p * (1 - t) + q * t - A(0, 0, .070) * np.sin(math.pi * t), .066, 4), .0032, 4, 'gold')
    part.ball(q, np.diag((.015, .012, .015)), 'gold', 8, 4)


# ---------- sleeves ----------
S_PHI = [(0, 0), (55, .35), (82, -.6), (108, 1), (134, -1), (158, .7), (180, .35), (202, .7), (226, -1), (252, 1), (278, -.6), (305, .35), (360, 0)]
S_T = [-.015, .035, .095, .155, .205, .238, .258, .275, .292, .312, .340]
S_W = [.17, .35, .53, .69, .81, .91, 1.0]               # rows below the elbow
S_T_LO, S_W_LO = [-.015, .09, .23, .30, .34], [.33, .66, 1.0]


def sleeve_surf(F, m, v, phi, S_T=S_T, S_W=S_W):
    """v 0 shoulder .. 1 opening (rows of S_T then S_W), phi = base angle: 0 outer/upper side, 180 lower."""
    J = F.J
    S = J['UpperArm'] * A(m, 1, 1)
    d = rig.ARM_DIR['L' if m > 0 else 'R']
    up, hang, yv = A(m, 0, 1) / math.sqrt(2), unit(A(-.36 * m, 0, -1)), A(0, 1, 0)
    phi = np.asarray(phi, float)
    n0, n1 = len(S_T), len(S_W)
    k_ = (1 - np.cos(np.radians(phi))) / 2
    end0 = .497 + .022 * k_ + .034 * k_ ** 7                  # the lowest point of the rim draws out into a soft tip
    rows = [np.full(len(phi), t) for t in S_T] + [S_T[-1] + (end0 - S_T[-1]) * w for w in S_W]
    T = np.array(rows)
    T = np.stack([np.interp(v, np.linspace(0, 1, n0 + n1), T[:, i]) for i in range(len(phi))], 1)
    end = end0[None]
    s = np.clip((T - .235) / (end - .235), 0, 1)
    base = phi[None] + 34 * (1 - s) * np.sin(np.radians(phi[None] - 180))       # drag folds converge on the low point
    a = np.radians(base)
    ca, sa = np.cos(a), np.sin(a)
    r0 = curve([(-.02, .049), (.05, .051), (.15, .050), (.25, .052), (.30, .052), (.36, .048), (.55, .047)])(T)[..., 0]
    top, bot, wid = r0 + .022 * s ** 1.8, r0 + .198 * s ** 1.8, r0 + .060 * s ** 1.5
    w = fold(phi, S_PHI)[None]
    fk = 1 + .15 * w * smooth(s * 1.6) * (1 - smooth((s - .40) / .45)) * (.35 + .65 * (1 - ca) / 2)       # folds die out before the rim
    te = T + .012 * sa
    crease = fold(te, [(.215, 0), (.238, 1), (.258, -1), (.275, 1), (.292, -1), (.312, .8), (.34, 0)])
    crease = .0028 * crease * (.25 + .75 * np.clip(np.maximum(-sa, -ca), 0, 1)) * (T > .215) * (T < .34)
    lower, upper = np.where(ca < 0, -ca, 0) ** 1.45, np.where(ca > 0, ca, 0)
    wid = wid * (1 - .28 * lower ** 1.5 * s)
    drag = .005 * w * smooth((T - .10) / .2) * (ca < .3) * (1 - smooth((s - .4) / .45))
    P = S + d * T[..., None] + up * (upper * (top + crease + drag) * fk)[..., None] + hang * (lower * (bot + crease + drag) * fk)[..., None] \
        + yv * (np.sign(sa) * np.abs(sa) ** .9 * (wid * fk + crease + drag))[..., None]
    w2 = np.broadcast_to(w, T.shape)
    return P, dict(s=s, w=w2, sb=s * (.35 + .65 * (1 - ca) / 2), te=te, ca=ca, sa=sa, grad=1 - .95 * smooth((s - .15) / .8), T=T)


def sleeves(F, part):
    phi = np.array(part.q(sorted(set(np.linspace(0, 360, 28)[:-1]) | {172., 188.}), [0, 45, 90, 135, 165, 180, 195, 225, 270, 315]), float)
    S_T_, S_W_ = (S_T_LO, S_W_LO) if part.lo else (S_T, S_W)
    for m, side in ((1, 'L'), (-1, 'R')):
        nv = len(S_T_) + len(S_W_)
        P, f = sleeve_surf(F, m, np.linspace(0, 1, nv), phi, S_T_, S_W_)
        S = F.J['UpperArm'] * A(m, 1, 1)
        d = rig.ARM_DIR[side]
        ref = lambda P, S=S, d=d: S + d * ((P - S) @ d)[..., None]
        part.tag = 'sleeve_' + side
        T = f.pop('T'); f.pop('s')
        part.shell(P, 'main', 'sleeve', 'sleeve', lin_style='sleevelin', closed=True, t=.0045, ref=ref, caps=(False, True),
                   inner=lambda j, T=T: T[j, 0] > .28, fields=f, lin_res=.8)
        e1 = unit(np.cross(d, A(0, 1, 0))); e2 = np.cross(d, e1)
        part.tag = 'under_' + side
        for t0, t1, r0, r1, key_, name, style, nvv, n in ((.24, .49, .040, .0305, 'second', 'under', 'second', part.q(7, 4), part.q(9, 6)),
                                                         (.470, .536, .0345, .0335, 'gold', 'cuff', 'cuffgold', 2, part.q(13, 7))):
            t = np.linspace(t0, t1, nvv)[:, None, None]
            a = np.linspace(0, 2 * math.pi, n, endpoint=False)[None, :, None]
            rr = r0 + (r1 - r0) * (t - t0) / (t1 - t0)
            part.shell(S + d * t + rr * (e1 * np.cos(a) + e2 * np.sin(a) * .86), key_, name, style, lining=key_, lin_style=style,
                       closed=True, t=.0025, ref=ref, inner=lambda j, n_=nvv, g=(key_ == 'gold'): g or j == n_ - 2, rim=None if key_ == 'second' else 'gold')


# ---------- cape ----------
C_FEATS = [(0, -.2), (.13, .9), (.29, -1), (.48, 1), (.66, -1), (.84, 1), (1, -.4)]


def cape_surf(F, side, u, v):
    """side +-1 half; u 0 centre .. 1 outer edge; v 0 top .. 1 hem."""
    U, V = np.meshgrid(u, v)
    half = curve([(0, .125), (.12, .17), (.4, .175), (.7, .195), (1, .238)])(V)[..., 0]
    split = .040 * np.clip((V - .62) / .38, 0, 1) ** 1.3 - .004 * (1 - np.clip((V - .55) / .1, 0, 1))
    X = side * (split + (half - split) * U)
    w = fold(U, C_FEATS) * (1.0 if side > 0 else .9)
    hz = np.interp(U, [0, .14, .48, .84, 1], [.20, .25, .10, .17, .15]) - .022 * w
    Z = 1.385 + (hz - 1.385) * V
    Y = curve([(.08, .385), (.40, .335), (.74, .262), (.95, .222), (1.10, .178), (1.25, .162), (1.33, .138), (1.385, .118)])(Z)[..., 0]
    Y = Y - .080 * U ** 2.2 * (1 - .55 * V) + (.004 if side > 0 else 0)
    Y = Y + w * (.046 * np.clip(V * 1.35, 0, 1) ** .9)
    return np.stack([X, Y, Z], -1)


def cape(F, part):
    u = columns(C_FEATS, part.q((.5,), ()), part.q((.05,), ()))
    v = np.array(part.q([0, .12, .23, .33, .42, .51, .60, .69, .77, .84, .90, .95, 1], [0, .2, .45, .7, .87, 1]), float)
    part.tag = 'cape'
    for side, name in ((1, 'L'), (-1, 'R')):
        P = cape_surf(F, side, u, v)
        corner = np.clip(1 - (1 - u) / .09, 0, 1) ** 2
        P[..., 2] += .030 * corner * (v ** 8)[:, None]
        w = fold(u, C_FEATS)
        part.shell(P, 'main', 'cape', 'cape', lining='lining', lin_style='cape_in', t=.005, ref=lambda P: P - A(0, 1, 0),
                   fields=dict(w=np.broadcast_to(w, (len(v), len(u)))), lin_res=.62, sides=True)


# ---------- sash, belt, tabards, book, vials ----------
def waist(F, part):
    TH = np.linspace(0, 360, part.q(49, 15))[:-1]

    def phase(th, v):
        d = ((th + 180) % 360 - 180) / 180                    # -1 .. 1, 0 = front
        return np.sin((v * 2.2 + 1.7 * np.abs(d) - .9 * d) * math.pi)

    def sash_r(th, z):
        v = np.clip((z - .975) / .13, 0, 1)
        return F.r(th, z) + .027 + .0036 * phase(th, v) * np.sin(math.pi * np.clip(v, .04, .96)) + .004 * np.sin(math.pi * v)
    v = np.linspace(0, 1, part.q(7, 3))[:, None]
    th = TH * np.ones((len(v), 1))
    z = 1.105 - .130 * v + .008 * np.sin(np.radians(th)) * (1 - v) + 0 * th
    part.tag = 'torso'
    part.shell(F.polar(th, sash_r(th, z), z), 'second', 'sash', 'sash', closed=True, inner=False, fields=dict(cr=phase(th, 1 - v)), res=1.0)

    def band(z0, z1, off, name, slope=0.0, over=False):
        z = np.array([z1, z0])[:, None] + slope * np.sin(np.radians(TH))
        r = coat_r(F, TH + 0 * z, z, off) if over else F.r(TH + 0 * z, z) + off
        part.shell(F.polar(TH + 0 * z, r, z), 'leather', name, 'belt', closed=True, inner=False, t=.005)
    band(1.012, 1.044, .040, 'belt')
    band(.926, .954, .023, 'belt2', slope=.050, over=True)
    # buckle: the set's orbit-ring star
    c = A(0, CY - (F.r(0, 1.028) + .050).item(), 1.028)
    part.tag = f'rigid|torso|0|{c[1]:.3f}|1.028'
    part.ball(c + A(0, .004, 0), np.array([(.026, 0, 0), (0, .004, 0), (0, 0, .024)]), 'gold', 10, 4)
    part.star(c - A(0, .004, 0), A(1, 0, 0), A(0, 0, 1), A(0, -1, 0), .82)
    # sash knot on the left hip: two loops folded flat and a small band round the middle
    a = 62.0
    k0 = F.polar(a, F.r(a, 1.04) + .056, 1.040)
    out = unit(F.polar(a, 1, 0) - F.polar(a, 0, 0)); tan = unit(F.polar(a + 90, 1, 0) - F.polar(a + 90, 0, 0)); up = A(0, 0, 1)
    part.tag = f'rigid|torso|{k0[0]:.3f}|{k0[1]:.3f}|{k0[2]:.3f}'
    for n_, (m, tilt, L) in enumerate(((1, .44, .100), (-1, -.20, .090))):
        ex = tan * m * math.cos(tilt) + up * math.sin(tilt); ez = unit(np.cross(out, ex)) * m
        u = np.array(part.q([0, .13, .3, .5, .7, .85, .95, 1.0], [0, .5, .85, 1.0]), float)
        v = np.array(part.q([-1, -.6, -.28, 0, .28, .6, 1], [-1, 0, 1]), float)[:, None]
        half = .011 + .027 * smooth(u / .72)                                             # narrow at the knot, broad at the fold
        half = half * np.sqrt(np.clip(1 - np.clip((u - .72) / .28, 0, 1) ** 2 * .80, 0, 1))
        bulge = .007 + .017 * np.sin(math.pi * np.clip(u * .85 + .05, 0, 1))
        fr = fold(v[:, 0], [(-1, -.3), (-.6, .9), (-.28, -1), (0, .8), (.28, -1), (.6, .9), (1, -.3)])[:, None]
        P = k0 + ex * (L * u)[None, :, None] + ez * (half * v)[..., None] + out * (bulge * (1 - .55 * v ** 4) + .0065 * fr * np.sin(math.pi * np.clip(u * .9, 0, 1)))[..., None] - out * .004
        part.shell(P, 'second', f'knot{n_}', 'knot', rim='gold', t=.009, ref=lambda P: P - out, inner=False,
                   fields=dict(cr=np.broadcast_to(fr, (len(v), len(u)))), res=1.6)
    t = np.linspace(0, 2 * math.pi, part.q(13, 7))
    ring = k0 + out * (.022 * np.cos(t))[:, None] + tan * (.013 * np.sin(t))[:, None]
    part.shell(np.stack([ring + up * .019, ring + out * .004, ring - up * .019]), 'second', 'knotband', 'knot', inner=False, rim='gold',
               ref=lambda P: np.broadcast_to(k0, P.shape), res=1.6, fields=dict(cr=np.zeros((3, len(t)))))
    part.tag = 'tail'
    for n_, (da, zend, lift) in enumerate(((-5, .70, 0.0), (9, .62, .006))):
        u = np.array(part.q([0, .25, .5, .75, 1], [0, .5, 1]), float)
        v = np.array(part.q([0, .14, .3, .48, .66, .84, 1], [0, .5, 1]), float)[:, None]
        hz = zend + .05 * np.abs(2 * u - 1)
        z = 1.025 + (hz - 1.025) * v
        kk = np.clip((1.025 - z) / .36, 0, 1)
        th = a + da * np.minimum(v * 3, 1) + (6 + 7 * kk) * (u - .5)
        r = np.maximum(coat_r(F, th, z, .058), F.r(th, np.maximum(z, .9)) + .050) + lift + .010 * fold(u, [(0, -.3), (.3, 1), (.62, -1), (.85, .8), (1, -.3)]) * np.clip(kk * 3, 0, 1)
        part.shell(F.polar(th, r, z), 'second', f'tail{n_}', 'tail', lin_style='second', res=1.8, lin_res=.2)
    # two tabard ribbons with gold end pieces and slim ivory-gold tassels
    for m, zend, name in ((1, .47, 'L'), (-1, .55, 'R')):
        part.tag = 'tail'
        u = np.array([0, .5, 1.0])
        v = np.array(part.q([0, .14, .3, .48, .68, .88, 1], [0, .4, .75, 1]), float)[:, None]
        hz = zend + .045 * np.abs(2 * u - 1)
        z = .99 + (hz - .99) * v
        k = (.99 - z) / (.99 - zend)
        half = .024 + .013 * k ** 1.5
        x = m * (.046 + .030 * k) + half * (2 * u - 1)
        yb = F.r(x * 0 + m * 18, np.maximum(z, .86)) + .012 + .062 * np.clip((1.02 - z) / .65, 0, 1)
        y = CY - yb - .022 + .014 * np.clip((z - .955) / .035, 0, 1) - .008 * np.sin(k * 5.0 + m) * k + (x - m * .06) ** 2 * 5
        P = np.stack([x, y, z * np.ones_like(x)], -1)
        part.shell(P, 'main', 'tabard_' + name, 'tabard', lin_style='second', ref=lambda P: P + A(0, 1, 0), res=1.3, lin_res=.3)
        tip = P[-1, len(u) // 2] + A(0, -.004, 0)
        part.ball(tip + A(0, 0, -.008), np.diag((.011, .006, .017)), 'gold', 4, 4)
        if not part.lo:
            part.tube([tip + A(0, 0, -.022), tip + A(0, 0, -.038)], .0018, 3)
            part.ball(tip + A(0, 0, -.042), np.diag((.006, .006, .007)), 'gold', 6, 4)
        part.tube([tip + A(0, 0, -.046), tip + A(0, 0, -.066), tip + A(0, 0, -.100)], [.0042, .0062, .0090], 6, 'second')

    def frame_at(th, z, out):
        a = math.radians(th)
        n = A(math.sin(a), -math.cos(a), 0)
        return F.polar(th, F.r(th, z) + out, z), n, A(math.cos(a), math.sin(a), 0)
    z_ = A(0, 0, 1)
    part.tag = 'hip'
    # spell book, closed: two covers, round spine, page block, gold corners and one clasp
    p, n, x = frame_at(283, .862, .085)
    part.ball(p + x * .003, np.array([x * .043, n * .014, z_ * .056]), 'second', 8, 6, power=.12)
    for s_ in (1, -1):
        part.ball(p + n * .0165 * s_, np.array([x * .048, n * .0045, z_ * .062]), 'leather', 8, 6, power=.12)
    part.ball(p - x * .046, np.array([x * .007, n * .021, z_ * .062]), 'leather', 8, 4, power=.3)
    f = p + n * .022
    for sx in (1, -1):
        for sz in (1, -1):
            q = f + x * .048 * sx + z_ * .062 * sz
            part.add([q, q - x * .022 * sx, q - z_ * .022 * sz], [(0, 1, 2) if np.cross(-x * sx, -z_ * sz) @ n > 0 else (0, 2, 1)], 'gold')
    part.ball(f, np.array([x * .010, n * .003, z_ * .016]), 'gold', 4, 4)
    part.ball(f + x * .034, np.array([x * .016, n * .004, z_ * .006]), 'gold', 6, 4, power=.4)
    for dx in (-.024, .024):
        q = F.polar(283, F.r(283, 1.030) + .042, 1.030) + x * dx
        q2 = F.polar(283, F.r(283, .965) + .052, .965) + x * dx
        part.tube([q, q2, p + x * dx + z_ * .064 + n * .022, p + x * dx + z_ * .03 + n * .024], .0060, 4, 'leather')
    for th, z in (() if part.lo else ((316, .912), (329, .922))):
        p, n, x = frame_at(th, z, .082)
        part.ball(p, np.array([x * .0105, n * .0105, z_ * .020]), 'gem', 8, 6, power=.75)
        part.tube([p + z_ * .017, p + z_ * .031], .0052, 6, 'gold')
        part.ball(p + z_ * .034, np.diag((.0063, .0063, .0056)), 'leather', 6, 4)
        part.tube([p - z_ * .015, p - z_ * .024], [.007, .003], 6, 'gold')
        part.tube([p + z_ * .03, F.polar(th, F.r(th, .975) + .052, .975), F.polar(th, F.r(th, 1.028) + .042, 1.028)], .0026, 3, 'leather')


# ---------- trousers + boots ----------
def legs(F, part):
    J = F.J
    for m, side in ((1, 'L'), (-1, 'R')):
        H, K, Ft = (J[k] * A(m, 1, 1) for k in ('UpperLeg', 'LowerLeg', 'Foot'))
        axis = curve([(.0, m * .090, .022), (.09, Ft[0], .022), (.20, m * .090, .022), (.38, m * .090, .012), (.50, K[0], .000), (.92, H[0], .004), (1.0, H[0] * .9, .004)])
        a = np.linspace(0, 360, part.q(15, 9))[:-1]
        t_ = np.radians(a)
        na = len(a)
        ref = lambda P, ax=axis: np.concatenate([ax(P[..., 2]), P[..., 2:]], -1)
        part.tag = 'leg_' + side

        def ring(z, r):
            c = axis(z)
            return np.stack([c[..., 0] + r * np.sin(t_), c[..., 1] - r * np.cos(t_), np.broadcast_to(z, r.shape)], -1)
        z = np.array(part.q([.68, .54, .45], [.68, .52, .45]))[:, None] + 0 * t_
        r = curve([(.45, .047), (.52, .050), (.62, .060), (.74, .070), (.86, .078), (.965, .076)])(z)[..., 0]
        part.shell(ring(z, r), 'dark', 'trousers', 'dark', inner=False, closed=True, ref=ref, res=.12)
        # slim boot: defined ankle with three soft rolls (the rows tilt with the rolls), full calf, narrow under the knee
        zz = np.array(part.q([.475, .40, .30, .212, .182, .170, .156, .142, .129, .116, .100, .062], [.475, .38, .26, .17, .11, .062]))[:, None] + 0 * t_
        tilt = .012 * np.sin(t_ + 1.1 * m) * ((zz > .09) & (zz < .2))
        z_ = zz + tilt
        base = curve([(.06, .040), (.10, .0358), (.14, .0352), (.20, .0378), (.27, .047), (.35, .0545), (.41, .054), (.475, .049)])(z_)[..., 0]
        for z0 in (.116, .142, .170):
            base = base + .0032 * np.exp(-((zz - z0) / .0085) ** 2)
        c = axis(z_)
        P = np.stack([c[..., 0] + base * np.sin(t_), c[..., 1] - base * np.cos(t_), z_], -1)
        front = np.clip(np.cos(t_) * 3 - 1.5, 0, 1)
        part.shell(P, 'leather', 'boot', 'boot', inner=False, closed=True, ref=ref,
                   fields=dict(x=base * np.sin(t_), front=np.broadcast_to(front, P.shape[:2]), tilt=tilt, ca=np.broadcast_to(np.cos(t_), P.shape[:2]),
                               sa=np.broadcast_to(np.sin(t_), P.shape[:2])))
        # cuff turned over below the knee, dipping to a point in front
        dip = np.maximum(np.cos(t_), 0) ** 6
        sd = np.maximum(-np.cos(t_), 0) ** 6
        v = np.array(part.q([0, .5, 1.0], [0, 1.0]))[:, None]
        z = .508 + .012 * sd + (.445 - .050 * dip - .508 - .012 * sd) * v
        r = curve([(.39, .0545), (.45, .0545), (.475, .0495), (.52, .050)])(z)[..., 0] + .005 + .009 * v
        part.shell(ring(z, r), 'leather', 'bootcuff', 'cuff', lin_style='cuff', inner=lambda j, n_=len(v): j == n_ - 2, closed=True, ref=ref, res=1.2)
        if not part.lo:
            # slim gold-edged shin guard
            u = np.array([0, .25, .5, .75, 1.0])
            v = np.array([1.0, .75, .5, .25, 0])[:, None]
            th = -34 + 68 * u
            top = .400 - .050 * np.abs(2 * u - 1) ** 1.2
            bot = .205 + .055 * np.abs(2 * u - 1) ** 1.2
            z = bot + (top - bot) * v
            r = curve([(.20, .0378), (.27, .047), (.35, .0545), (.41, .054)])(z)[..., 0] + .006 + .003 * np.exp(-((2 * u - 1) / .25) ** 2)
            c = axis(z)
            tt = np.radians(th)
            P = np.stack([c[..., 0] + r * np.sin(tt), c[..., 1] - r * np.cos(tt), z], -1)
            part.shell(P, 'main', 'guard', 'guard', inner=False, ref=ref, t=.004, res=1.2)
        # foot: narrow pointed toe slightly raised, small heel
        sec = curve([(-.238, .002, .0025, .058), (-.222, .0085, .0075, .046), (-.195, .021, .016, .034), (-.150, .033, .022, .033), (-.085, .040, .030, .041),
                     (-.035, .040, .038, .055), (.005, .039, .046, .066), (.040, .038, .046, .068), (.066, .032, .038, .063), (.080, .014, .020, .057)])
        y = np.array(part.q([-.238, -.229, -.217, -.204, -.19, -.17, -.14, -.11, -.08, -.05, -.02, .01, .04, .065, .080], [-.238, -.20, -.13, -.05, .02, .08]))
        S = sec(y)
        P = np.stack([m * .091 + S[:, 0, None] * np.sin(t_), y[:, None] * np.ones_like(t_), S[:, 2, None] + S[:, 1, None] * np.cos(t_)], -1)
        part.shell(P, 'leather', 'foot', 'foot', inner=False, closed=True, ref=lambda P, sec=sec: np.stack([0 * P[..., 0] + m * .091, P[..., 1], sec(P[..., 1])[..., 2]], -1),
                   fields=dict(zmin=np.broadcast_to((S[:, 2] - S[:, 1])[:, None], P.shape[:2]), ca=np.broadcast_to(np.cos(t_), P.shape[:2])), res=1.2)
        part.ball(A(m * .091, .048, .0125), np.diag((.029, .030, .0125)), 'sole', 8, 4, power=.4)     # heel
        if not part.lo: part.ball(A(m * .091, .081, .058), np.diag((.014, .006, .021)), 'leather', 6, 4)


GARMENTS = (('inner', inner), ('coat', coat), ('mantle', mantle), ('sleeves', sleeves), ('cape', cape), ('waist', waist), ('legs', legs))


def fit0_chains(J, F, C=None):
    """Refit the Skirt / Cape / Sleeve chains to this garment (names and counts unchanged)."""
    C = C or rig.chains(J)
    for i in range(8):
        k = f'Skirt{i + 1}'
        th = 22.5 + 45 * i
        z = np.array([.96, .70, .44, .20])
        P = F.polar(th, coat_r(F, th + 0 * z, z, -.01), z)
        C[k] = C[k][:2] + (list(P), C[k][3])
    zs = np.array([1.34, 1.06, .78, .50, .22])
    for c, (side, u) in enumerate(((1, .62), (1, 0.02), (-1, .62))):
        g = cape_surf(F, side, np.array([u]), np.linspace(0, 1, 200))[:, 0]
        pts = [g[np.argmin(np.abs(g[:, 2] - z))] for z in zs]
        if c == 1: pts = [p * A(0, 1, 1) for p in pts]
        k = f'Cape{c + 1}'
        C[k] = C[k][:2] + (pts, C[k][3])
    for i in range(8):
        k = f'Skirt{i + 1}'
        C[k] = C[k][:2] + (list(straighten_front(np.array(C[k][2]))), C[k][3])
    for s, m in (('L', 1), ('R', -1)):
        S = J['UpperArm'] * A(m, 1, 1)
        p0 = S + rig.ARM_DIR[s] * .385
        low = sleeve_surf(F, m, np.array([.93]), np.array([180.0]))[0][0, 0]
        k = f'Sleeve_{s}'
        C[k] = C[k][:2] + ([p0, p0 * .45 + low * .55, low], C[k][3])
    return C


def straighten_front(P):
    """Keep the front of the skirts within 3 cm of the straight line belt -> shin (no belly over the knees)."""
    P = np.array(P, float)
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    line = -.060 - .106 * np.clip((z - .30) / .70, 0, 1)
    lim = line - .030
    k = smooth((.96 - z) / .08) * smooth((.24 - np.abs(x)) / .08)
    over = np.where(y < lim, lim - y, 0)
    P[..., 1] = y + over * .88 * k                          # a remainder keeps the layer order
    return P


def build_parts(F, lo=False):
    out = []
    for name, fn in GARMENTS:
        part = Part(lo)
        fn(F, part)
        if name in ('inner', 'coat', 'waist'):
            part.V = [straighten_front(V) for V in part.V]
        out.append((name, part))
    return out


def merge(parts, lo=False):
    M = Part(lo)
    for _, p in parts:
        for V in p.V: M.V.append(V)
        M.F += [tuple(i + M.n for i in f) for f in p.F]
        M.K += p.K; M.C += p.C; M.T += p.T; M.n += p.n
        for k, c in p.charts.items(): M.charts.setdefault(k, c)
    return M


def ntris(p):
    return sum(len(f) - 2 for f in p.F)


def half(a):
    return (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4


def id_plane(A, gem):
    """Painted alpha (.25 cloth, .5 gold, 1 leather) -> exact steps 0 / 64 / 192 / 255."""
    v = np.where(A > .75, 64, np.where(A > .375, 192, 0))
    v[gem] = 255
    out = np.ones(A.shape + (4,), 'f4'); out[..., :3] = (v / 255)[..., None]
    return out


def make_maps(name, hi, lo, size):
    """Atlas from the _h charts, painted once; -> layout and the three images (also saved as PNG next to the script)."""
    charts = dict(hi.charts)
    for k, c in lo.charts.items(): charts.setdefault(k, c)
    atlas, px, ppm = layout(charts, size)
    col, ilm, nor = fitpaint.paint(charts, px, size)
    gem = np.zeros(ilm.shape[:2], bool)
    for k, c in charts.items():
        if c['style'] == 'swatch' and c['key'] == 'gem':
            x0, y0, w, h = px[k]; gem[max(y0 - 4, 0):y0 + h + 4, max(x0 - 4, 0):x0 + w + 4] = True
    idm = id_plane(ilm[..., 3], gem)
    ilm = half(ilm); ilm[..., 3] = 1
    nor = half(nor)
    n3 = nor[..., :3] * 2 - 1
    nor[..., :3] = n3 / np.maximum(np.linalg.norm(n3, axis=-1, keepdims=True), 1e-6) * .5 + .5
    imgs = []
    for tag, a, data in (('color', col, False), ('ilm', ilm, True), ('normal', nor, True), ('id', idm, True)):
        size = a.shape[0]
        im = bpy.data.images.new(f'{name}_{tag}', size, size, alpha=True, is_data=data)
        im.alpha_mode = 'CHANNEL_PACKED'
        if tag == 'color': im['tint_alpha'] = 1               # alpha = tint weight (toon._base)
        im.pixels.foreach_set(np.asarray(a, 'f4').ravel())
        im.filepath_raw = f'{HERE}/{name}_{tag}.png'
        im.file_format = 'PNG'
        im.save()
        im.pack()
        imgs.append(im)
    if name == 'fit0':                                     # phone maps: colour half, ilm quarter, id half, bolder emblem
        fitpaint.BOLD, fitpaint.SOFT = 1.5, 2.0
        c2, i2, _ = fitpaint.paint(charts, px, size)
        fitpaint.BOLD, fitpaint.SOFT = 1.0, 1.5
        metal = half((np.abs(i2[..., 3] - .5) < .125).astype('f4'))
        pid = id_plane(i2[0::2, 0::2, 3], gem[0::2, 0::2])
        pid[..., :3] = np.where((metal > 0)[..., None], 192 / 255, pid[..., :3])
        small = half(half(i2)); small[..., 3] = 1
        for tag, a, data in (('color', half(c2), False), ('ilm', small, True), ('id', pid, True)):
            n = a.shape[0]
            im = bpy.data.images.new(f'{name}_{tag}_l', n, n, alpha=True, is_data=data)
            im.alpha_mode = 'CHANNEL_PACKED'
            if tag == 'color': im['tint_alpha'] = 1
            im.pixels.foreach_set(np.asarray(a, 'f4').ravel())
            im.filepath_raw = f'{HERE}/{name}_{tag}_l.png'
            im.file_format = 'PNG'
            im.save(); im.pack(); im.use_fake_user = True
    print(name, 'atlas', size, 'px/m', round(ppm), 'charts', len(charts))
    return atlas, imgs


def materials(name, imgs):
    cloth = toon.material(name + '_cloth', 'cloth', color=imgs[0], ilm=imgs[1], normal=imgs[2], idmap=imgs[3])
    gem = bpy.data.materials.get('gem') or toon.material('gem', 'gem')
    return dict(cloth=cloth, gem=gem)


def outline_normals(o):
    """Smoothed outline normals: corner attribute outline_n (object space) + UV 'outline' (octahedral, tangent space)."""
    me = o.data
    me.calc_tangents(uvmap='UVMap')
    n = len(me.loops)
    T, N, S = np.zeros(n * 3), np.zeros(n * 3), np.zeros(n)
    me.loops.foreach_get('tangent', T); me.loops.foreach_get('normal', N); me.loops.foreach_get('bitangent_sign', S)
    T, N = T.reshape(-1, 3), N.reshape(-1, 3)
    V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    li = np.zeros(n, np.int32); me.loops.foreach_get('vertex_index', li)
    _, key = np.unique(np.round(V[li] * 2000).astype(int), axis=0, return_inverse=True)
    Sm = np.zeros((key.max() + 1, 3))
    np.add.at(Sm, key.ravel(), N)
    Sm = unit(Sm[key.ravel()])
    Sm = np.where((Sm * N).sum(1, keepdims=True) < .2, N, Sm)
    B = np.cross(N, T) * S[:, None]
    t = np.stack([(Sm * T).sum(1), (Sm * B).sum(1), (Sm * N).sum(1)], -1)
    t /= np.abs(t).sum(1, keepdims=True)
    oct_ = np.where(t[:, 2:] >= 0, t[:, :2], (1 - np.abs(t[:, 1::-1])) * np.sign(t[:, :2] + 1e-12))
    me.free_tangents()
    me.uv_layers.new(name='outline').data.foreach_set('uv', (oct_ * .5 + .5).astype('f4').ravel())
    me.attributes.new('outline_n', 'FLOAT_VECTOR', 'CORNER').data.foreach_set('vector', Sm.astype('f4').ravel())
    me.uv_layers.active = me.uv_layers['UVMap']


def beard_proxy():
    """Stand-in for the head agent's beard (pictures only, never saved)."""
    p = Part()
    p.tube([(0, -.070, 1.545), (0, -.115, 1.47), (0, -.142, 1.37), (0, -.150, 1.27), (0, -.150, 1.175)], [.045, .066, .060, .036, .002], 14, 'second')
    atlas = {k: (0, 0, 1, 1) for k in p.charts}
    m = toon.material('beard', 'hair', color=(.8, .82, .88))
    o = p.build('proxy_beard', dict(cloth=m, gem=m), atlas)
    a = o.data.color_attributes['Col']
    a.data.foreach_set('color', np.tile(np.array((0, 0, 0, 1), 'f4'), len(a.data)))
    return o


def main():
    import hat1
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    toon.setup()
    B = body.Body(elder=True)
    F = Fit(B)
    C = hat1.hat_chain(fit0_chains(B.J, F))
    rg = rig.build(J=B.J, chain=C)
    outfit = {lod: build_parts(F, lod == 'l') for lod in 'hl'}
    hats = {lod: [('hat', hat1.build(lod == 'l'))] for lod in 'hl'}
    for piece, sets, size in (('fit0', outfit, 2048), ('hat1', hats, 1024)):
        M = {lod: merge(sets[lod], lod == 'l') for lod in 'hl'}
        atlas, imgs = make_maps(piece, M['h'], M['l'], size)
        mats = materials(piece, imgs)
        for lod in 'hl':
            o = M[lod].build(f'{piece}_{lod}', mats, atlas)
            fitskin.apply(o, rg, B, C, M[lod])
            outline_normals(o)
            print(o.name, 'tris', tris(o), 'verts', len(o.data.vertices), {n: ntris(p) for n, p in sets[lod]})
    bpy.ops.wm.save_as_mainfile(filepath=HERE + '/fit0.blend', compress=True)
    print('done', round(time.time() - t0), 's')


if __name__ == '__main__':
    main()
