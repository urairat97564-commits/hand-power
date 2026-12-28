"""Paints the outfit / hat maps into the chart atlas: colour (sRGB), ilm, normal.
All patterns are drawn as distance fields in metres, so lines stay crisp at any atlas size.
ilm: R metal/gloss, G shadow bias (.5 neutral, lower = painted fold shadow), B highlight sharpness, A id."""
import math
import numpy as np

TAU = 2 * math.pi
GOLD = np.array((.82, .55, .18))
GREY = np.array((.80, .80, .80))
INDIGO = np.array((.34, .26, .60))
LIN = np.array((.36, .36, .38))
LEATHER = np.array((.085, .040, .020))
SOLE = np.array((.025, .014, .009))


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def srgb(c):
    return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)


SOFT = 1.5      # width of a gold edge in texels of the painted atlas (the phone maps are painted with 2.0)


class Canvas:
    def __init__(s, n, m, px):
        s.px = px                                        # metres per texel
        s.ivory = False                                  # gold on ivory: deeper, with a dark one-texel edge
        s.col = np.zeros((n, m, 3)) + GREY
        s.R = np.full((n, m), .04); s.G = np.full((n, m), .5); s.B = np.full((n, m), .5); s.A = np.full((n, m), .25)
        s.H = np.zeros((n, m))                            # height in metres -> normal map
        s.T = np.ones((n, m))                             # tint weight (colour alpha): 0 = gold, takes no player tint

    def fill(s, cov, col):
        s.col += (col - s.col) * cov[..., None]

    def cov(s, d):
        """Coverage of the region d < 0 (d in metres)."""
        return np.clip(.5 - d / s.px, 0, 1)

    def gold(s, d, raise_=.0007):
        """Gold where d < 0: soft edge SOFT texels wide, painted in the colour map; T falls with it (no player tint);
        the id map says "metal" a little wider (d < 1 texel), the shader takes the strength from 1 - T."""
        soft = SOFT * s.px
        c = np.clip(.5 - d / soft, 0, 1)
        wide = d < s.px
        if not wide.any() and not s.ivory: return
        if s.ivory:
            e = np.clip(.5 - (d - 1.1 * s.px) / soft, 0, 1)
            s.fill(e, np.array((.20, .085, .012)))
            s.T *= 1 - e
        s.fill(c, np.array((.66, .34, .035)) if s.ivory else GOLD)
        s.T *= 1 - c
        s.A[wide] = .5
        s.R += (.9 - s.R) * c; s.G += (.55 - s.G) * c
        s.H += raise_ * ss(s.px, -s.px * 1.5, d)

    def line(s, dist, width, raise_=.0005):
        s.gold(np.abs(dist) - width / 2, raise_)

    def shadow(s, k, g=.2):
        s.G += (np.minimum(s.G, g) - s.G) * np.clip(k, 0, 1)


def rnd(i, j, k):
    return np.modf(np.abs(np.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453))[0]


def star4(x, y, a, b):
    """Signed distance-like of a slim four-point star with half sizes a (x), b (y)."""
    r = (np.abs(x / a) ** .55 + np.abs(y / b) ** .55) ** (1 / .55)
    return (r - 1) * np.minimum(a, b) * .55


def ellipse(x, y, a, b, tilt):
    c, s = math.cos(tilt), math.sin(tilt)
    u, v = x * c + y * s, -x * s + y * c
    q = np.sqrt((u / a) ** 2 + (v / b) ** 2)
    g = np.sqrt((u / a ** 2) ** 2 + (v / b ** 2) ** 2) / np.maximum(q, 1e-6)
    return (q - 1) / np.maximum(g, 1e-6)


def scatter(cv, x, y, fade, cell=.034, seed=0.0, size=.0055):
    """Tiny four-point stars, thinning out as fade goes 1 -> 0."""
    i, j = np.floor(x / cell), np.floor(y / cell)
    cx = (i + .2 + .6 * rnd(i, j, seed)) * cell
    cy = (j + .2 + .6 * rnd(i, j, seed + 1)) * cell
    on = (rnd(i, j, seed + 2) < fade * .75) & (fade > 0)
    r = size * (.35 + .65 * rnd(i, j, seed + 3)) * (.5 + .5 * np.clip(fade, 0, 1))
    d = star4(x - cx, y - cy, r * .75, r)
    cv.gold(np.where(on, d, 1.0), .0003)


def band(cv, s, h, length, k=1.0, stars=True, fade=.24):
    """Embroidered hem border. s = metres along the edge, h = metres above it, length = edge length, k = motif scale.
    Edge piping, two hair lines, leaf wave, orbit rings with four-point stars, tiny stars fading upward."""
    cv.gold(h - .0055 * max(k, .7), .0012)                                     # slim edge piping
    n = max(1, round(length / (.125 * k)))
    P = length / n
    lw = max(.0027 * k, cv.px * 1.6)
    lo, hi, mid = .015 * k, .084 * k, .049 * k
    cv.line(h - lo, lw)
    cv.line(h - hi, lw)
    cv.line(h - hi - .007 * k, lw * .7)
    x = (s % P) - P / 2                                                       # ring at the period centre
    y = h - mid
    for tl in (.52, -.52):
        cv.line(ellipse(x, y, .030 * k, .0115 * k, tl), lw * .9)
    cv.gold(star4(x, y, .0105 * k, .027 * k), .0009)
    # leaf wave between the rings
    q = ((s % P) / P + .5) % 1 - .5                                           # 0 midway between rings
    xx = q * P
    half = P / 2 - .034 * k
    inside = np.abs(xx) < half
    wy = .013 * k * np.sin(math.pi * xx / np.maximum(half, 1e-4))
    slope = .013 * k * math.pi / half * np.cos(math.pi * xx / half)
    cv.line(np.where(inside, (y - wy) / np.sqrt(1 + slope ** 2), 1.0), lw)
    for px_, side in ((-.55, 1), (.55, -1), (-.2, -1), (.2, 1)):
        x0 = px_ * half
        y0 = .013 * k * math.sin(math.pi * px_) + side * .0075 * k
        cv.gold(ellipse(xx - x0, y - y0, .0095 * k, .0034 * k, side * (.75 if px_ < 0 else -.75) + .0), .0006)
    for dx in (-1, 1):
        cv.gold(star4(x - dx * .0, y - dx * .030 * k, .0035 * k, .0035 * k), .0004)
    if stars:
        scatter(cv, s, h, np.where(h > hi + .02 * k, 1 - (h - hi - .02 * k) / (fade * k), 0.0), cell=.033 * k, size=.0062 * k)


def gradient(cv, t):
    """t 0 (hem, dark indigo) .. 1 plain."""
    m = INDIGO + (1 - INDIGO) * ss(0, 1, t)[..., None]
    cv.col = cv.col * m


def wedge(cv, f, start=.18, g=.17):
    """Painted fold shadow from the fold profile: a tapering wedge, thin at the top, on one flank of each valley."""
    w, v = f['w'], f['v']
    t = ss(start, 1.0, v)
    cv.shadow(ss(-.02, .10, -w - (1.02 - .78 * t)) * ss(start, start + .12, v), g)
    cv.H += .006 * w * ss(start * .5, .6, v)


# ---------- painters by chart style ----------
def p_coat(cv, f, c):
    gradient(cv, (f['P'][..., 2] - .14) / .66)
    wedge(cv, f, .22)
    band(cv, f['s'], f['dh'], c['W'])
    edge = np.minimum(f['dl'], f['dr'])
    cv.gold(edge - .0055, .001)
    cv.line(np.where(f['dh'] > .086, edge - .015, 1.0), .0018)


def p_bodice(cv, f, c):
    cv.gold(np.minimum(f['dl'], f['dr']) - .0075, .001)
    cv.line(np.minimum(f['dl'], f['dr']) - .017, .0018)
    P = f['P']
    th = np.degrees(np.arctan2(P[..., 0], -P[..., 1]))
    z = P[..., 2]
    # soft tension folds from the sash towards chest and armpits
    for (t0, z0), (t1, z1), w in (((14, 1.09), (62, 1.27), .016), ((28, 1.09), (84, 1.21), .012), ((18, 1.10), (32, 1.24), .012),
                                  ((168, 1.09), (125, 1.26), .016), ((176, 1.10), (158, 1.23), .010)):
        for m in (1, -1):
            a = np.radians(th - m * t0) * .15, z - z0
            b = math.radians(m * t1 - m * t0) * .15, z1 - z0
            L2 = b[0] ** 2 + b[1] ** 2
            u = np.clip((a[0] * b[0] + a[1] * b[1]) / L2, 0, 1)
            side = (a[0] * b[1] - a[1] * b[0]) / math.sqrt(L2)
            d = np.hypot(a[0] - b[0] * u, a[1] - b[1] * u)
            wd = w * (1 - u) ** .8
            cv.shadow(ss(wd, wd * .55, d) * (side * m > -.002) * (u < .97), .26)
            cv.H -= .0030 * np.exp(-(d / (w * .7)) ** 2) * (1 - u)


def p_mantle(cv, f, c):
    w, v = f['w'], f['v']
    cv.shadow(ss(-.03, .10, -w - (1.05 - .80 * ss(.12, .95, v))) * ss(.12, .30, v), .22)     # wedges opening from the collar
    cv.H += .0045 * w * ss(.1, .5, v)
    band(cv, f['s'], f['dh'], c['W'], k=.55, stars=True, fade=.10)
    cv.gold(np.minimum(f['dl'], f['dr']) - .005, .001)


def p_under(cv, f, c):
    cv.gold(f['dh'] - .006, .0012)
    cv.line(f['dh'] - .014, .0016)


def p_cape(cv, f, c):
    P = f['P']
    gradient(cv, (P[..., 2] - .14) / .75)
    wedge(cv, f, .14)
    band(cv, f['s'], f['dh'], c['W'], k=1.05)
    cv.gold(f['dr'] - .0055, .001)
    cv.line(np.where(f['dh'] > .09, f['dr'] - .015, 1.0), .0018)
    emblem(cv, P[..., 0], P[..., 2] - .90)


BOLD = 1.0      # line width of the emblem (the phone map is painted with 1.5)


def emblem(cv, x, y):
    """Large fine-line orbit / constellation figure on the back of the cape (mirror symmetric: the halves share a chart)."""
    x = np.abs(x)
    r = np.hypot(x, y)
    lw = max(.0022, cv.px * 1.3) * BOLD
    cv.line(np.where(np.abs(x) < .2, r - .150, 1.0), lw)
    cv.line(np.where(np.abs(x) < .2, r - .139, 1.0), lw * .6)
    cv.line(np.where(np.abs(x) < .2, r - .062, 1.0), lw * .8)
    for tl in (.45, -.45, math.pi / 2):
        cv.line(np.where(r < .2, ellipse(x, y, .172 if tl < 1 else .19, .052, tl), 1.0), lw)
    cv.gold(star4(x, y, .045, .118), .0012)
    cv.gold(star4((x + y) * .7071, (x - y) * .7071, .026, .026), .0009)
    cv.gold(star4((x - y) * .7071, (x + y) * .7071, .026, .026), .0009)
    cv.gold(star4(x, y + .235, .016, .045), .0009)
    cv.gold(star4(x, y - .215, .012, .032), .0009)
    pts = [(-.155, .185), (-.095, .235), (-.020, .215), (.060, .262), (.135, .200), (.170, .120)]
    for low in (1, -1):
        Q = [(a_, b_ * low - (.02 if low < 0 else 0)) for a_, b_ in pts]
        for (a, b), (c_, d_) in zip(Q[:-1], Q[1:]):
            vx, vy = c_ - a, d_ - b
            t = np.clip(((x - a) * vx + (y - b) * vy) / (vx * vx + vy * vy), .12, .88)
            cv.line(np.hypot(x - a - vx * t, y - b - vy * t), lw * .55)
        for i, (a, b) in enumerate(Q):
            cv.gold(star4(x - a, y - b, .0085 + .004 * (i % 2), .0105 + .005 * (i % 2)), .0007)


def p_cape_in(cv, f, c):
    cv.col[:] = LIN
    P = f['P']
    x, y = P[..., 0], P[..., 2] - .72
    r, a = np.hypot(x, y), np.arctan2(x, y)
    lw = max(.0036, cv.px * 1.7)
    cv.fill(cv.cov(r - .232), LIN * .45)                    # darker field so the gold circle reads
    cv.line(r - .232, lw)
    for R, w in ((.215, 1), (.200, .6), (.150, 1), (.066, 1), (.052, .6)):
        cv.line(r - R, lw * w)
    n = 36                                                  # rune ticks: little arcs, dots and bars between the outer rings
    k = np.floor((a / TAU + .5) * n)
    u = ((a / TAU + .5) * n - k - .5) * TAU / n * r
    v = r - .175
    for i in range(3):
        sel = (k + (k // 3)) % 3 == i
        d = (np.abs(np.hypot(u, v) - .008), np.hypot(u, v) - .0042, np.minimum(np.abs(u) + np.maximum(np.abs(v) - .011, 0), np.abs(v) + np.maximum(np.abs(u) - .007, 0)))[i]
        cv.gold(np.where(sel, d - (lw * .35 if i != 1 else 0), 1.0), .0004)
    for i in range(7):                                      # seven overlapping arcs
        t = TAU * i / 7
        cv.line(np.where(r < .149, np.hypot(x - .075 * math.sin(t), y - .075 * math.cos(t)) - .074, 1.0), lw * .7)
    for i in range(8):
        t = TAU * i / 8
        cx, cy = .108 * math.sin(t), .108 * math.cos(t)
        cv.gold(star4(x - cx, y - cy, .010, .016), .0006)
    cv.gold(star4(x, y, .020, .048), .001)
    cv.gold(star4(x, y, .048, .014), .001)
    scatter(cv, x + 3, y + 3, np.where((r > .25) & (P[..., 2] > .2), .5, 0.0), cell=.06, seed=9, size=.007)
    cv.gold(f['dh'] - .006, .001)


def p_lining(cv, f, c):
    cv.col[:] = LIN
    scatter(cv, f['s'] + 2, f['dh'], np.where(f['dh'] > .03, .45, 0.0), cell=.07, seed=4, size=.007)
    cv.gold(f['dh'] - .006, .001)


def p_lining_plain(cv, f, c):
    cv.col[:] = LIN


def p_sleeve(cv, f, c):
    gradient(cv, f['grad'])
    dh = f['dh']
    w = f['w']
    cv.shadow(ss(-.03, .12, -w - (1.0 - .6 * f['sb'])) * ss(.25, .5, f['sb']), .24)
    cv.H += .005 * w * f['sb']
    # compression folds in the crook of the elbow: soft short wedges
    ang = np.arctan2(f['sa'], f['ca'])
    for t0, a0, L, wd in ((.246, 1.0, 1.3, .010), (.279, -.3, 1.5, .012), (.312, .6, 1.1, .009)):
        d = f['te'] - t0 - .010 * f['sa']
        k = np.clip(1 - np.abs(np.angle(np.exp(1j * (ang - 4.0 - a0 * .25)))) / L, 0, 1)
        cv.shadow(ss(wd * k, wd * k * .4, np.abs(d)) * (k > .05), .24)
        cv.H -= .0035 * np.exp(-(d / .012) ** 2) * k
    cv.col = np.where((dh < .100)[..., None], GREY, cv.col)             # broad ivory border (mask: second)
    band(cv, f['s'], dh, c['W'], k=.78, stars=False)
    cv.line(dh - .100, .0035)
    scatter(cv, f['s'], dh, np.where(dh > .112, 1 - (dh - .112) / .13, 0.0), cell=.03, seed=2, size=.0055)


def p_inner_top(cv, f, c):
    x = f['P'][..., 0]
    for x0 in (-.012, .012):
        cv.line(x - x0, .0032)
    cv.gold(np.minimum(f['dl'], f['dr']) - .004)


def p_inner_skirt(cv, f, c):
    gold_on_ivory(cv, f, c)


def gold_on_ivory(cv, f, c):
    wedge(cv, f, .25, .24)
    band(cv, f['s'], f['dh'], c['W'], k=.72, fade=.16)
    cv.gold(f['dl'] - .0055, .001)
    cv.line(np.where(f['dh'] > .075, f['dl'] - .016, 1.0), .0018)


def p_tabard(cv, f, c):
    cv.gold(np.minimum(np.minimum(f['dl'], f['dr']), f['dh']) - .0042, .001)
    cv.line(np.minimum(f['dl'], f['dr']) - .0095, .0014)
    x = (f['dl'] - f['dr']) / 2
    h = f['dh'] - .060
    for tl in (.55, -.55):
        cv.line(ellipse(x, h, .0145, .0058, tl), .0016)
    cv.gold(star4(x, h, .006, .019), .0006)
    for y0, k in ((.105, .8), (.135, .6), (.160, .45)):
        cv.gold(star4(x, f['dh'] - y0, .0042 * k, .0085 * k), .0004)
    cv.line(np.where((f['dh'] > .17) & (f['dt'] > .02), x - .004 * np.sin(f['dh'] * 70), 1.0), .0015)


def p_tail(cv, f, c):
    cv.gold(np.minimum(np.minimum(f['dl'], f['dr']), f['dh']) - .0035)
    band(cv, f['dl'], f['dh'] - .012, c['W'], k=.40, stars=False)


def p_sash(cv, f, c):
    v = f['dt'] / np.maximum(f['dt'] + f['dh'], 1e-4)
    a = f['cr']                                            # soft fold phase from the geometry
    cv.shadow(ss(-.55, -.9, a) * ss(0, .2, v) * ss(1, .8, v), .25)
    cv.H += .003 * a
    cv.line(f['dh'] - .008, .002)
    cv.line(f['dt'] - .008, .002)


def p_collar(cv, f, c):
    cv.gold(np.minimum(np.minimum(f['dl'], f['dr']), f['dh']) - .006, .001)
    cv.line(f['dh'] - .012, .0015)
    P_ = .05
    xx = (f['dl'] % P_) - P_ / 2
    cv.gold(star4(xx, f['dh'] - .026, .0045, .0085), .0005)
    cv.line(np.where(np.abs(xx) > .011, f['dh'] - .026 - .004 * np.sin(f['dl'] / P_ * TAU), 1.0), .0014)


def p_boot(cv, f, c):
    cv.col[:] = LEATHER
    cv.R[:] = .3; cv.A[:] = 1.0; cv.B[:] = .6
    for off in (.006, -.006):                              # two stitched seams down the front and one at the back
        d = np.abs(f['x'] - off)
        dash = (np.sin(f['dt'] / .011 * TAU) > -.2)
        cv.fill(cv.cov(d - .0009) * dash * f['front'], LEATHER * 2.6)
        cv.H -= .0005 * np.exp(-(d / .0016) ** 2) * f['front']
    for z0 in (.116, .142, .170):
        d = f['P'][..., 2] - z0 - f['tilt'] + .012
        cv.shadow(ss(.006, .002, np.abs(d)) * ss(-.2, .6, -(f['ca'] * .825 + f['sa'] * .565)), .27)
        cv.H -= .0018 * np.exp(-(d / .006) ** 2)


def p_cuff(cv, f, c):
    cv.col[:] = LEATHER * 1.25
    cv.R[:] = .3; cv.A[:] = 1.0
    cv.gold(f['dh'] - .0075, .0012)
    d = np.abs(f['dh'] - .013)
    cv.fill(cv.cov(d - .001) * (np.sin(f['s'] / .011 * TAU) > -.2), LEATHER * 2.8)


def p_foot(cv, f, c):
    cv.col[:] = LEATHER
    cv.R[:] = .35; cv.A[:] = 1.0; cv.B[:] = .65
    P = f['P']
    y, z = P[..., 1], P[..., 2]
    sole = z - f['zmin'] - .009
    cv.fill(cv.cov(sole), SOLE)
    d = np.abs(sole - .006)
    cv.fill(cv.cov(d - .001) * (np.sin(y / .010 * TAU) > -.3) * (y > -.19), LEATHER * 2.8)
    cv.H -= .0006 * np.exp(-(d / .0018) ** 2)
    cv.gold(y + .212 + .004 * f['ca'], .001)
    cv.line(y + .204 + .006 * f['ca'], .0018)


def p_guard(cv, f, c):
    gradient(cv, np.full(f['dh'].shape, .8))
    e = np.minimum(np.minimum(f['dl'], f['dr']), np.minimum(f['dh'], f['dt']))
    cv.gold(e - .0055, .001)
    x = (f['dl'] - f['dr']) / 2
    cv.gold(star4(x, f['dt'] - .055, .010, .030), .0008)
    cv.line(np.where(f['dt'] > .09, x, 1.0), .0018)


def p_dark(cv, f, c):
    cv.col[:] = .45


def p_cuffgold(cv, f, c):
    cv.col[:] = GOLD
    cv.R[:] = .9; cv.A[:] = .5; cv.T[:] = 0
    for h in (.006, .026):
        cv.fill(cv.cov(np.abs(f['dh'] - h) - .001), GOLD * .45)
        cv.H -= .0006 * np.exp(-((f['dh'] - h) / .0015) ** 2)
    xx = (f['s'] % .03) - .015
    cv.H += .0006 * ss(.001, -.001, star4(xx, f['dh'] - .016, .004, .007))


def p_sleevelin(cv, f, c):
    d = f['dh']                                             # distance from the rim, inwards
    cv.col = GREY * (1 - ss(.025, .26, d)[..., None] * (1 - np.array((.34, .28, .48))))
    cv.gold(d - .006, .001)
    cv.line(d - .022, max(.0024, cv.px * 1.4))
    cv.line(d - .029, max(.0014, cv.px))
    P_ = .046
    xx = (f['s'] % P_) - P_ / 2
    cv.gold(star4(xx, d - .042, .006, .010), .0005)
    cv.line(np.where(np.abs(xx) > .010, d - .042 - .004 * np.cos(f['s'] / P_ * TAU), 1.0), max(.0015, cv.px))


def p_knot(cv, f, c):
    inner = ss(.004, .014, f['dl'])
    cv.shadow(ss(-.25, -.75, f['cr']) * inner * (1 - ss(.055, .085, f['dl'])), .2)        # creases gathered into the knot
    cv.col *= (1 - .22 * ss(-.3, -.9, f['cr']) * inner * (1 - ss(.04, .09, f['dl'])))[..., None]
    cv.H += .004 * f['cr']
    edge = np.minimum(np.minimum(f['dt'], f['dh']), f['dr'])
    cv.line(edge - .0055, max(.0022, cv.px * 1.3))


def p_second(cv, f, c):
    pass


def p_main(cv, f, c):
    pass


def p_belt(cv, f, c):
    cv.col[:] = LEATHER
    cv.A[:] = 1.0; cv.R[:] = .3
    for d in (np.abs(f['dt'] - .006), np.abs(f['dh'] - .006)):
        cv.fill(cv.cov(d - .0009) * (np.sin(f['s'] / .011 * TAU) > -.2), LEATHER * 2.8)
    xx = (f['s'] % .045) - .0225
    cv.gold(star4(xx, (f['dt'] - f['dh']) / 2, .004, .008), .0005)


def p_coatlin(cv, f, c):
    scatter(cv, f['s'] + 5, f['dh'], np.where(f['dh'] > .02, .55 * np.clip(1 - f['dh'] / .7, 0, 1) + .1, 0.0), cell=.06, seed=7, size=.008)
    cv.gold(f['dh'] - .006, .001)


# hat
def p_cone(cv, f, c):
    wedge_h = f['w']
    cv.shadow(ss(.05, -.2, wedge_h), .24)
    cv.H += .004 * wedge_h
    z = f['P'][..., 2]
    scatter(cv, f['dl'], f['dt'], np.where(z > 1.77, np.clip(1 - (z - 1.77) / .16, 0, 1) * .8, 0.0), cell=.032, seed=5, size=.006)


def p_hatband(cv, f, c):
    k = .62
    x = f['dl']
    h = (f['dt'] + 0) * 0 + f['dh']
    H = c['H']
    cv.gold(f['dh'] - .0065, .0012)
    cv.gold(f['dt'] - .0065, .0012)
    n = max(1, round(c['W'] / .085))
    P = c['W'] / n
    xx = (x % P) - P / 2
    y = h - H / 2
    for tl in (.52, -.52):
        cv.line(ellipse(xx, y, .022, .0085, tl), .0018)
    cv.gold(star4(xx, y, .0075, .019), .0008)
    q = ((x % P) / P + .5) % 1 - .5
    cv.line(np.where(np.abs(q * P) < P / 2 - .024, y - .009 * np.sin(q * P / (P / 2 - .024) * math.pi), 1.0), .0017)
    for a in (-.45, .45):
        cv.gold(ellipse(q * P - a * (P / 2 - .024), y - .009 * math.sin(a * math.pi) - (.006 if a > 0 else -.006), .0068, .0026, -.7 if a > 0 else .7), .0004)


def p_brim(cv, f, c):
    band(cv, f['s'], f['dh'], c['W'], k=.55, stars=True, fade=.12)


def p_ribbon(cv, f, c):
    cv.gold(np.minimum(np.minimum(f['dl'], f['dr']), f['dh']) - .0035)
    x = (f['dl'] - f['dr']) / 2
    for y0 in (.035, .075, .11):
        cv.gold(star4(x, f['dh'] - y0, .004, .009), .0004)


PAINT = {k[2:]: v for k, v in globals().items() if k.startswith('p_')}


def swatch(cv, key):
    cv.col[:] = dict(main=GREY, second=GREY, gold=GOLD, leather=LEATHER, sole=SOLE, dark=GREY * .56, gem=GREY)[key]
    if key == 'gold': cv.R[:] = .9; cv.A[:] = .5; cv.T[:] = 0
    if key in ('leather', 'sole'): cv.A[:] = 1.0; cv.R[:] = .25


def bilinear(a, fi, fj):
    i0 = np.minimum(fi.astype(int), a.shape[1] - 2)
    j0 = np.minimum(fj.astype(int), a.shape[0] - 2)
    tx, ty = (fi - i0), (fj - j0)
    if a.ndim == 3: tx, ty = tx[..., None], ty[..., None]
    return (a[j0, i0] * (1 - tx) + a[j0, i0 + 1] * tx) * (1 - ty) + (a[j0 + 1, i0] * (1 - tx) + a[j0 + 1, i0 + 1] * tx) * ty


def paint(charts, px, size, pad=4):
    """-> colour, ilm, normal (size x size x 4 floats, row 0 = v 0)."""
    col = np.zeros((size, size, 4)); col[..., :3] = srgb(GREY); col[..., 3] = 1
    ilm = np.zeros((size, size, 4)) + (.04, .5, .5, .25)
    nor = np.zeros((size, size, 4)) + (.5, .5, 1, 1)
    for name, c in charts.items():
        x0, y0, w, h = px[name]
        X0, Y0, X1, Y1 = max(x0 - pad, 0), max(y0 - pad, 0), min(x0 + w + pad, size), min(y0 + h + pad, size)
        nx = np.clip((np.arange(X0, X1) + .5 - x0) / w, 0, 1)
        ny = np.clip((np.arange(Y0, Y1) + .5 - y0) / h, 0, 1)
        mpp = c['W'] / w
        cv = Canvas(len(ny), len(nx), max(mpp, c['H'] / h) if c['style'] != 'swatch' else 1.0)
        cv.ivory = c['style'] in ('inner_skirt', 'hatband', 'tail', 'sleevelin', 'knot')
        if c['style'] == 'swatch':
            swatch(cv, c['key'])
        else:
            fi = np.interp(nx, c['xs'], np.arange(len(c['xs'])))
            fj = np.interp(ny, c['ys'], np.arange(len(c['ys'])))
            FI, FJ = np.meshgrid(fi, fj)
            f = {k: bilinear(np.asarray(a, float), FI, FJ) for k, a in c['f'].items()}
            if c['key'] == 'dark': cv.col[:] = .45
            PAINT[c['style']](cv, f, c)
        col[Y0:Y1, X0:X1, :3] = srgb(np.clip(cv.col, 0, 1))
        col[Y0:Y1, X0:X1, 3] = np.clip(cv.T, 4 / 255, 1)          # never 0: tools then keep the RGB under it
        ilm[Y0:Y1, X0:X1] = np.stack([cv.R, cv.G, cv.B, cv.A], -1)
        if c['style'] != 'swatch':
            gx = np.gradient(cv.H, axis=1) / (c['W'] / w)
            gy = np.gradient(cv.H, axis=0) / (c['H'] / h)
            n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
            n /= np.linalg.norm(n, axis=-1, keepdims=True)
            nor[Y0:Y1, X0:X1, :3] = n * .5 + .5
    return col, ilm, nor
