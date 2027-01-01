"""Outfit and hat, version 2 (slim elegant elder). Reuses the fit0 tools (Fit, shells, maps, skin, skirt rules).
   python fit0v2.py  ->  fit0_v2.blend (objects fit0_h/_l, hat1_h/_l; maps fit0v2_* / hat1v2_*).  fit0.blend stays."""
import math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy
import rig, body, toon
import fit0, fitpaint, fitskin, hat1v2
from fit0 import A, unit, curve, periodic, columns, fold, smooth, WAIST, CY
from fitlib import Part, tris

TRI = lambda u, tips, w: np.max([np.clip(1 - np.abs(u - p) / w, 0, 1) ** 1.7 for p in tips], axis=0)      # sharp points, concave sides


# ---------- coat: slim waist, long skirt flaring into points ----------
HEM = .29
ROBE_R = .285                                             # hem radius (the design sheet of four: fuller and longer, see elder.py)
LONG = 0.0                                                # extra length of the coat panels and cream petals (m)


def coat_r(F, th, z, off=0.0):
    k = np.clip((WAIST - z) / (WAIST - .12), 0, 1)
    waist = F.r(th, WAIST) + .018
    r = waist + (ROBE_R - waist) * (k ** 1.05)
    hips = F.r(th, np.maximum(z, .86)) + .022
    return np.where(z > .84, np.maximum(r, hips), r) + off


def edge_th(z):
    return curve([(.02, 66), (.25, 62), (.55, 46), (.80, 30), (.97, 16), (1.03, 12), (1.10, 12), (1.20, 16), (1.32, 24), (1.40, 34), (1.455, 44)])(z)[..., 0]


def bodice_pt(F, th, z, extra=0.0):
    off = .012 + .004 * np.clip((z - 1.12) / .1, 0, 1) - .008 * np.clip((z - 1.40) / .05, 0, 1)
    return F.polar(th, F.r(th, z) + off + extra, z)


def coat(F, part):
    u = np.linspace(0, 1, part.q(27, 11))
    v = np.linspace(0, 1, part.q(10, 4))[:, None]
    z = .99 + (1.452 - .99) * v * np.ones_like(u)
    e = edge_th(z)
    part.tag = 'torso'
    part.shell(F.clear(bodice_pt(F, e + (360 - 2 * e) * u, z), .009), 'main', 'bodice', 'bodice', inner=False, res=.85)
    #      name  th0   th1   hem   tips (u)      depth  lay    amp
    PAN = (('FL', None, 100, .30, (.06, .72), .13, .010, .034, [(0, .2), (.14, .7), (.30, -1), (.50, 1), (.68, -1), (.84, .8), (1, -.4)]),
           ('BL', 92, 184, .27, (.52,), .12, 0, .022, [(0, -.3), (.2, 1), (.42, -.8), (.62, .9), (.82, -.8), (1, -.3)]),
           ('BR', 176, 268, .27, (.48,), .12, .004, .022, [(0, -.3), (.18, .8), (.38, -1), (.58, .9), (.80, -.8), (1, -.3)]),
           ('FR', 260, None, .30, (.28, .94), .13, .013, .034, [(0, -.4), (.16, .8), (.32, -1), (.50, 1), (.70, -1), (.86, .7), (1, .2)]))
    part.tag = 'skirt'
    for name, a0, a1, zt, tips, depth, lay, amp, feats in PAN:
        u = columns(feats, part.q((.5,), ()), part.q(tuple(np.clip([p + d for p in tips for d in (-.08, 0, .08)], 0, 1)), tips))
        v = (part.q(np.array([0, .11, .23, .36, .50, .63, .76, .86, .94, 1]), np.array([0, .25, .52, .78, 1])))[:, None]
        w = fold(u, feats)
        hz = zt - LONG - depth * TRI(u, tips, .34) + .05 - .010 * w
        z = 1.02 + (hz - 1.02) * v * np.ones_like(u)
        e = edge_th(z)
        t0 = e if a0 is None else a0 + 0 * z
        t1 = 360 - e if a1 is None else a1 + 0 * z
        th = t0 + (t1 - t0) * u
        k = np.clip((1.0 - z) / .72, 0, 1)
        r = coat_r(F, th, z, lay) + amp * k ** .9 * w
        r = np.where(z > .86, np.maximum(r, F.r(th, np.maximum(z, .86)) + .018 + lay), r)
        part.shell(F.polar(th, r, z), 'main', 'coat_' + name, 'coat2', lin_style='coatlin', t=.005,
                   inner=lambda j, v=v: v[j + 1, 0] > .3, fields=dict(w=w[None]), lin_res=.25)


# ---------- inner robe: top, collar, cream petals ----------
#        th, half angle, end z, layer
PETALS = ((0, 19, .25, .011), (27, 18, .36, .006), (-27, 18, .36, .008), (53, 18, .30, .002), (-53, 18, .30, .004))


def inner(F, part):
    u = np.linspace(0, 1, part.q(9, 5))
    v = np.linspace(0, 1, part.q(8, 4))[:, None]
    th = (-52 + 104 * u) % 360 * np.ones((len(v), 1))
    z = 1.448 + (.99 - 1.448) * v * np.ones_like(u)
    part.tag = 'torso'
    part.shell(F.clear(F.polar(th, F.r(th, z) + .006 - .003 * np.clip((z - 1.40) / .05, 0, 1), z), .005, 2), 'second', 'inner_top', 'inner_top', inner=False, res=.8)
    part.tag = 'skirt'
    for n, (tc, hw, zend, lay) in enumerate(PETALS):
        u = np.array(part.q([-1, -.6, 0, .6, 1], [-1, 0, 1]), float)
        v = np.array(part.q([0, .18, .36, .54, .70, .83, .93, 1], [0, .4, .75, 1]), float)[:, None]
        width = hw * (.80 + .35 * np.sin(math.pi * np.clip(v, 0, 1)) ** 2) * (1 - np.clip((v - .52) / .48, 0, 1) ** 1.5)
        z = 1.01 + (zend - LONG - 1.01) * v * np.ones_like(u)
        th = tc + width * u + .0 * z
        k = np.clip((1.0 - z) / .70, 0, 1)
        r = np.maximum(F.r(th, np.maximum(z, .86)), F.r(th, .93) - .02) + .008 + lay + (.058 + (ROBE_R - .285) * .8) * k + .006 * (u * u) * k
        part.shell(F.polar(th % 360, r, z), 'second', f'petal{n}', 'petal', lin_style='second', res=1.5,
                   inner=lambda j, v=v: v[j, 0] > .5, lin_res=.2)
    # standing collar, close to the slim neck
    u = np.linspace(0, 1, part.q(27, 11))
    v = np.linspace(0, 1, part.q(4, 2))[:, None]
    th = 30 + 300 * u
    top = curve([(30, 1.500), (48, 1.482), (80, 1.490), (130, 1.500), (180, 1.506), (230, 1.500), (280, 1.490), (312, 1.482), (330, 1.500)])(th)[:, 0]
    z = 1.42 + (top - 1.42) * v
    wing = np.exp(-((th - 30) / 30) ** 2) + np.exp(-((330 - th) / 30) ** 2)
    th = th * np.ones((len(v), 1))
    rr = .056 + .003 * np.sin(np.radians(th / 2)) + .012 * np.clip(-np.cos(np.radians(th)), 0, 1) * (1 - v) + (.008 + .028 * wing) * v ** 2
    P = np.stack([rr * np.sin(np.radians(th)), .010 - rr * 1.05 * np.cos(np.radians(th)), z * np.ones_like(th)], -1)
    part.tag = 'collar'
    part.shell(P, 'main', 'collar', 'collar', lin_style='second', ref=lambda P: P * A(0, 0, 1) + A(0, .01, 0), res=1.3, lin_res=.6)


# ---------- mantle: small, close to the body, blue over cream, V point at the back ----------
RINGS = dict(
    RING0=periodic([(0, 0, -.058, 1.434), (90, .062, .008, 1.464), (180, 0, .076, 1.478), (270, -.062, .008, 1.464)]),
    RING1=periodic([(0, 0, -.092, 1.406), (45, .090, -.082, 1.428), (90, .150, .006, 1.458), (135, .095, .084, 1.436), (180, 0, .100, 1.418),
                    (225, -.095, .084, 1.434), (270, -.148, .006, 1.456), (315, -.088, -.080, 1.428)]),
    RING2=periodic([(0, 0, -.110, 1.366), (45, .130, -.108, 1.375), (90, .228, .000, 1.405), (135, .135, .110, 1.360), (180, 0, .128, 1.300),
                    (225, -.132, .110, 1.360), (270, -.214, .000, 1.404), (315, -.122, -.104, 1.378)]),
    M_FEATS=[(7, .15), (25, -.4), (44, .5), (66, -.4), (90, .3), (114, -.45), (138, .4), (159, -.5), (180, .5), (201, -.5), (222, .4), (246, -.45), (270, .3), (294, -.4), (318, .5), (338, -.4), (353, .15)])
TIPS = [(0, 0, -.122, 1.322), (45, .140, -.128, 1.285), (90, .292, -.002, 1.292), (138, .150, .118, 1.270), (180, 0, .142, 1.120),
        (222, -.145, .118, 1.270), (270, -.270, -.002, 1.306), (315, -.122, -.112, 1.300)]
RINGS['EDGE'] = fit0.pointed(TIPS, .014)
RINGS['UNDER'] = periodic([(0, 0, -.128, 1.285), (45, .152, -.135, 1.246), (90, .312, -.002, 1.256), (138, .160, .128, 1.228), (180, 0, .150, 1.068),
                           (222, -.156, .128, 1.228), (270, -.292, -.002, 1.270), (315, -.134, -.122, 1.262)])


def mantle(F, part):
    feats = [((a - 7) / 346, v) for a, v in fit0.M_FEATS]
    u = columns(feats, part.q((.5,), ()), part.q(np.linspace(0, 1, 46), np.linspace(0, 1, 6)))
    th = 7 + 346 * u
    w = fold(th, fit0.M_FEATS)
    part.tag = 'mantle'
    for under, s_, c, key, name in ((False, part.q([0, .06, .12, .18, .25, .32, .40, .48, .56, .64, .72, .81, .90, .96, 1.0], [0, .12, .25, .38, .52, .66, .78, .89, 1.0]), .026, 'main', 'mantle'),
                                    (True, part.q([.66, .76, .86, .93, 1.0], [.7, 1.0]), .016, 'second', 'mantle_under')):
        s_ = np.array(s_, float)
        P = fit0.mantle_surf(F, th, s_, c, under)
        part.shell(P, key, name, 'under' if under else 'mantle', lin_style='second', t=.005, res=.8 if under else 1.0, lin_res=.25,
                   inner=lambda j, s_=s_: s_[j + 1] > (.9 if under else .86), ref=lambda P: P * A(.3, .3, 0) + A(0, 0, 1.15),
                   fields=dict(w=w[None]), sides=True)
    p = A(0, -.128, 1.335)                                                        # small clasp at the throat
    part.tag = 'rigid|mantle|0|-0.128|1.335'
    part.ball(p, np.array([(.016, 0, 0), (0, .006, 0), (0, 0, .016)]), 'gold', 10, 4)
    part.ball(p - A(0, .006, 0), np.array([(.008, 0, 0), (0, .005, 0), (0, 0, .010)]), 'gem', 8, 4)


# ---------- back drape (emblem) on the Cape chains ----------
def cape_surf(F, side, u, v):
    U, V = np.meshgrid(u, v)
    half = curve([(0, .095), (.12, .135), (.4, .15), (.7, .185), (1, .235)])(V)[..., 0]
    split = .030 * np.clip((V - .70) / .30, 0, 1) ** 1.3 - .003 * (1 - np.clip((V - .6) / .1, 0, 1))
    X = side * (split + (half - split) * U)
    w = fold(U, fit0.C_FEATS) * (1.0 if side > 0 else .9)
    hz = .22 - .13 * TRI(U, (.45,), .5) + .03 * U ** 3
    Z = 1.37 + (hz - 1.37) * V
    Y = curve([(.08, .372), (.40, .322), (.74, .248), (.95, .208), (1.10, .158), (1.25, .140), (1.33, .124), (1.37, .108)])(Z)[..., 0]
    Y = Y - .075 * U ** 2.2 * (1 - .55 * V) + (.004 if side > 0 else 0)
    Y = Y + w * (.024 * np.clip(V * 1.35, 0, 1) ** .9)
    return np.stack([X, Y, Z], -1)


# ---------- sash, ornament, hanging cloth, cord and tassel, front panels ----------
def waist(F, part):
    TH = np.linspace(0, 360, part.q(49, 15))[:-1]

    def phase(th, v):
        d = ((th + 180) % 360 - 180) / 180
        return np.sin((v * 2.4 + 1.7 * np.abs(d) - .9 * d) * math.pi)

    def sash_r(th, z):
        v = np.clip((z - .975) / .12, 0, 1)
        return F.r(th, z) + .019 + .003 * phase(th, v) * np.sin(math.pi * np.clip(v, .04, .96)) + .003 * np.sin(math.pi * v)
    v = np.linspace(0, 1, part.q(7, 3))[:, None]
    th = TH * np.ones((len(v), 1))
    z = 1.100 - .115 * v + .006 * np.sin(np.radians(th)) * (1 - v) + 0 * th
    part.tag = 'torso'
    part.shell(F.polar(th, sash_r(th, z), z), 'second', 'sash', 'sash', closed=True, inner=False, fields=dict(cr=phase(th, 1 - v)))
    z2 = np.array([1.052, 1.036])[:, None] + 0 * TH
    part.shell(F.polar(TH + 0 * z2, sash_r(TH + 0 * z2, z2) + .006, z2), 'main', 'cord', 'collar', closed=True, inner=False, t=.004)
    # central ornament: oval gem, gold frame, four leaf points
    c = A(0, CY - (F.r(0, 1.044) + .036).item(), 1.044)
    part.tag = f'rigid|torso|0|{c[1]:.3f}|1.044'
    ex, ez, n = A(1, 0, 0), A(0, 0, 1), A(0, -1, 0)
    part.ball(c, np.array([ex * .022, ez * .028, n * .010]), 'gem', 10, 6)
    part.tube([c + n * .002 + ex * .026 * math.cos(a) + ez * .032 * math.sin(a) for a in np.linspace(0, 2 * math.pi, part.q(19, 9))[:-1]], .005, 4, 'gold', closed_path=True)
    for d, L in ((ex, .058), (-ex, .058), (ez, .050), (-ez, .062)):
        p0 = c + d * (.026 if d[0] else .032)
        part.tube([p0, p0 + d * L * .35, p0 + d * L * .75], [.0085, .006, .0005], 4, 'gold')
    # hanging cloth with a gold end on the left hip
    part.tag = 'tail'
    u = np.array(part.q([0, .25, .5, .75, 1], [0, .5, 1]), float)
    v = np.array(part.q([0, .14, .3, .48, .66, .82, .92, 1], [0, .5, .85, 1]), float)[:, None]
    hz = .60 - .07 * TRI(u, (.5,), .55)
    z = 1.015 + (hz - 1.015) * v
    kk = np.clip((1.025 - z) / .36, 0, 1)
    th = 52 + (10 + 12 * kk) * (u - .5)
    r = np.maximum(coat_r(F, th, z, .050), F.r(th, np.maximum(z, .9)) + .052) + .012 + .008 * fold(u, [(0, -.3), (.3, 1), (.62, -1), (.85, .8), (1, -.3)]) * np.clip(kk * 3, 0, 1)
    part.shell(F.polar(th, r, z), 'second', 'hang', 'hang', lin_style='second', res=1.6, lin_res=.2)
    # braided cord with a cream tassel on the right hip
    a = -50.0
    t = np.linspace(0, 1, part.q(20, 7))
    z = 1.04 - .40 * t
    core = F.polar(a - 4 * t, np.maximum(coat_r(F, a + 0 * z, z, .046), F.r(a + 0 * z, np.maximum(z, .9)) + .040), z)
    out = unit(F.polar(a, 1, 0) - F.polar(a, 0, 0)); tan = unit(F.polar(a + 90, 1, 0) - F.polar(a + 90, 0, 0))
    for ph in ((0, math.pi) if not part.lo else (0,)):
        P = core + (out * np.cos(t * 26 + ph)[:, None] + tan * np.sin(t * 26 + ph)[:, None]) * .0055
        part.tube(P, .0048 if not part.lo else .007, part.q(5, 3), 'gold')
    e = core[-1]
    part.ball(e + A(0, 0, -.012), np.diag((.015, .015, .015)), 'gold', 8, 5)
    part.tube([e + A(0, 0, -.022), e + A(0, 0, -.05), e + A(0, 0, -.13)], [.010, .017, .026], 10, 'second')
    # two blue front panels with pointed ends
    for m, zend, name in ((1, .50, 'L'), (-1, .50, 'R')):
        u = np.array(part.q([0, .25, .5, .75, 1], [0, .5, 1]), float)
        v = np.array(part.q([0, .12, .27, .43, .60, .76, .9, 1], [0, .4, .75, 1]), float)[:, None]
        hz = zend - .085 * TRI(u, (.5,), .55)
        z = .995 + (hz - .995) * v
        k = np.clip((.995 - z) / (.995 - .42), 0, 1)
        half = .022 + .014 * k ** 1.3
        x = m * (.040 + .052 * k) + half * (2 * u - 1)
        yb = F.r(x * 0 + m * 18, np.maximum(z, .86)) + .012 + .080 * np.clip((1.02 - z) / .65, 0, 1)
        y = CY - yb - .016 + .010 * np.clip((z - .955) / .035, 0, 1) + (x - m * .06) ** 2 * 4
        P = np.stack([x, y, z * np.ones_like(x)], -1)
        part.shell(P, 'main', 'panel_' + name, 'panel', lin_style='second', ref=lambda P: P + A(0, 1, 0), res=1.5, lin_res=.3)


def legs(F, part):
    fit0.legs(F, part)
    for i, c in enumerate(part.C):                               # shin guards in leather, not the blue of the coat
        if c[0][0] == 'guard': part.K[i] = 'leather'
    for V in part.V:                                              # curled-up toes
        m = (V[:, 2] < .12) & (V[:, 1] < -.17)
        k = np.clip((-.17 - V[m, 1]) / .068, 0, 1)
        V[m, 2] += .055 * k ** 2.2
        V[m, 1] += .014 * k ** 4


def sleeves(F, part):
    fit0.sleeves(F, part)
    for i, c in enumerate(part.C):                               # dark wrist cuffs with a gold pattern
        if c[0][0].startswith('cuff'): part.K[i] = 'main'
    part.charts['cuff'].update(style='wrist', key='main', res=2.0)


GARMENTS = (('inner', inner), ('coat', coat), ('mantle', mantle), ('sleeves', sleeves), ('cape', fit0.cape), ('waist', waist), ('legs', legs))


# ---------- painting: flat colours and the main ornaments ----------
def p_coat2(cv, f, c):
    fitpaint.gradient(cv, (f['P'][..., 2] - .10) / .60)
    fitpaint.band(cv, f['s'], f['dh'], c['W'], stars=False)
    cv.gold(np.minimum(f['dl'], f['dr']) - .006, .001)


def p_guard2(cv, f, c):
    cv.col[:] = fitpaint.LEATHER * 1.2
    cv.R[:] = .3
    cv.gold(np.minimum(np.minimum(f['dl'], f['dr']), np.minimum(f['dh'], f['dt'])) - .0055, .001)


def p_wrist(cv, f, c):
    cv.col *= .45
    for h in (f['dh'] - .007, f['dt'] - .007):
        cv.gold(h - .0045, .001)
    xx = (f['s'] % .034) - .017
    y = (f['dh'] - f['dt']) / 2
    cv.gold(fitpaint.star4(xx, y, .007, .012), .0005)
    cv.line(np.where(np.abs(xx) > .009, y - .004 * np.sin(f['s'] / .034 * 2 * math.pi), 1.0), .0016)


def p_petal(cv, f, c):
    cv.ivory = True
    e = np.minimum(f['dl'], f['dr'])
    cv.gold(e - .0042, .001)
    cv.line(np.where(f['dh'] > .02, e - .012, 1.0), .0018)
    x = (f['dl'] - f['dr']) / 2
    cv.line(np.where((f['dh'] > .11) & (f['dt'] > .05), x, 1.0), .0016)
    cv.gold(fitpaint.star4(x, f['dh'] - .075, .011, .030), .0006)
    for tl in (.6, -.6):
        cv.line(fitpaint.ellipse(x, f['dh'] - .075, .020, .007, tl), .0014)


def p_panel(cv, f, c):
    cv.gold(np.minimum(np.minimum(f['dl'], f['dr']), f['dh']) - .0048, .001)
    cv.line(np.minimum(f['dl'], f['dr']) - .011, .0016)
    x = (f['dl'] - f['dr']) / 2
    for h, k in ((.075, 1.0), (.17, .65), (.24, .45), (.30, .3)):
        cv.gold(fitpaint.star4(x, f['dh'] - h, .012 * k, .030 * k), .0006)
    cv.line(np.where((f['dh'] > .10) & (f['dt'] > .03), x, 1.0), .0012)
    fitpaint.scatter(cv, f['s'] + 1, f['dh'], np.where((f['dh'] > .04) & (np.abs(x) < .022), .45, 0.0), cell=.026, seed=8, size=.005)


def p_hang(cv, f, c):
    cv.ivory = True
    cv.gold(f['dh'] - .045, .001)
    cv.line(f['dh'] - .062, .004)
    cv.line(np.minimum(f['dl'], f['dr']) - .006, .002)


_emblem = fitpaint.emblem


def emblem(cv, x, y):
    _emblem(cv, x, y + .09)                                   # below the waist-long hair
    lw = max(.0022, cv.px * 1.3) * fitpaint.BOLD
    cv.line(np.where((y < -.31) & (y > -.50), np.abs(x), 1.0), lw * .7)
    for h, k in ((-.37, .8), (-.43, .6), (-.50, 1.2)):
        cv.gold(fitpaint.star4(x, y - h, .011 * k, .020 * k), .0006)


def install():
    """Point the fit0 / fitpaint tools at the version 2 shapes (chains follow coat_r and cape_surf)."""
    fit0.coat_r, fit0.cape_surf = coat_r, cape_surf
    for k, v in RINGS.items(): setattr(fit0, k, v)
    fit0.GARMENTS = GARMENTS
    fitpaint.emblem = emblem
    fitpaint.PAINT.update(coat2=p_coat2, petal=p_petal, panel=p_panel, hang=p_hang, wrist=p_wrist,
                          guard=p_guard2, cape_in=fitpaint.p_lining_plain)


def main(path=HERE + '/fit0_v2.blend'):
    t0 = time.time()
    install()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    toon.setup()
    B = body.Body(elder=True)
    F = fit0.Fit(B)
    C = hat1v2.hat_chain(fit0.fit0_chains(B.J, F))
    rg = rig.build(J=B.J, chain=C)
    outfit = {lod: fit0.build_parts(F, lod == 'l') for lod in 'hl'}
    hats = {lod: [('hat', hat1v2.build(lod == 'l'))] for lod in 'hl'}
    for piece, sets, size in (('fit0', outfit, 2048), ('hat1', hats, 1024)):
        M = {lod: fit0.merge(sets[lod], lod == 'l') for lod in 'hl'}
        atlas, imgs = fit0.make_maps(piece + 'v2', M['h'], M['l'], size)
        mats = fit0.materials(piece + 'v2', imgs)
        for lod in 'hl':
            o = M[lod].build(f'{piece}_{lod}', mats, atlas)
            fitskin.apply(o, rg, B, C, M[lod])
            fit0.outline_normals(o)
            print(o.name, 'tris', tris(o), {n: fit0.ntris(p) for n, p in sets[lod]})
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    print('done', round(time.time() - t0), 's')


if __name__ == '__main__':
    main()
