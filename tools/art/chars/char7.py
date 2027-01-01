"""Character 7, the "Knight" (design sheet of four): DATA + his own hair, no beard.
The slim adult head of character 3 version 2 (char3.py: cage, eyes, clean face) made a young man's: no beard, blue eyes,
straight dark brows, and short messy black hair: pointed bangs over the forehead to the eyes with a lock between them, spiky
locks round the crown and back flicking out at the nape, locks in front of the ears. Build: python build_head.py 7 save
then python knight.py [OUT_DIR]."""
import numpy as np
from rig import A
from char3 import *
import char3 as base

N = 7
BLEND = 'head7.blend'
HAIR_COLORS = dict(base=(40, 42, 62), root=(18, 18, 30), tips=(56, 60, 88), strand=(12, 12, 22), under=(.62, .62, .74),
                   lines=2, line_k=.45, edge=.55, light=(120, 134, 190))
RING = dict(z=1.668, el=52, back=0.0)
CHAINS_OF = {8: ('Hair1', 'Hair2'), 15: ('Hair1', 'Hair2'), 1: ('Hair3', 'Hair4'), 3: ('Hair3', 'Hair4'), 21: ('Hair3', 'Hair4'),
             2: ('Hair5', 'Hair6'), 4: ('Hair5', 'Hair6'), 5: ('Hair5', 'Hair6'), 7: ('Hair5', 'Hair6'), 11: ('Hair5', 'Hair6')}
CHAIN_PTS = dict(
    Hair1=((.070, -.040, 1.640), (.080, -.056, 1.610), (.084, -.062, 1.585), (.088, -.064, 1.565)),
    Hair2=((-.070, -.040, 1.640), (-.080, -.056, 1.610), (-.084, -.062, 1.585), (-.088, -.064, 1.565)),
    Hair3=((.085, .030, 1.640), (.096, .040, 1.600), (.100, .046, 1.570), (.108, .046, 1.545)),
    Hair4=((-.085, .030, 1.640), (-.096, .040, 1.600), (-.100, .046, 1.570), (-.108, .046, 1.545)),
    Hair5=((.040, .110, 1.640), (.052, .124, 1.590), (.058, .126, 1.555), (.066, .124, 1.530)),
    Hair6=((-.040, .110, 1.640), (-.052, .124, 1.590), (-.058, .126, 1.555), (-.066, .124, 1.530)),
    Beard=base.CHAIN_PTS['Beard'])


def chains(C):
    for name, pts in CHAIN_PTS.items():
        names, parent, _, axis = C[name]
        C[name] = (names, parent, [A(*p) for p in pts], axis)
    return C


def paint_iris(c, x, y, r, mix, cov):
    """Deep clear blue."""
    ys = [-1.0, -.45, .05, .55, 1.0]
    cs = np.array([(176, 220, 255), (90, 150, 240), (44, 92, 210), (26, 54, 150), (16, 28, 90)], float)
    for i in range(3):
        c[:, i] = np.interp(y, ys, cs[:, i])
    c = mix(c, (110, 170, 250), cov(np.hypot(x, y + .08) - .60) * .6)
    c = mix(c, (200, 236, 255), .8 * np.clip(1 - np.hypot(x / .55, (y + .50) / .28), 0, 1) * 1.6)
    c = mix(c, (14, 26, 80), cov(.82 - r))
    c = mix(c, (8, 14, 48), cov(np.hypot(x / .27, (y + .02) / .34) * .30 - .30))
    c = mix(c, (14, 24, 70), np.clip((y - .28) / .42, 0, 1) * .7)
    c = mix(c, (255, 255, 255), cov(np.hypot((x + .32) / 1.0, (y - .22) / 1.2) - .19))
    return c


def brows(h, lod):
    """Straight dark brows, a little low at the inner end: a calm, serious look."""
    out = []
    sf = lambda x, z, off: h.head.surf_xz(np.array([[x, z]]))[0] - A(0, off, 0)
    for s in (1, -1):
        P = [sf(.0110, 1.6238, .0014), sf(.024, 1.6272, .0028), sf(.038, 1.6292, .0032), sf(.052, 1.6290, .0036), sf(.0630, 1.6262, .0038)]
        a = h.lock([p * A(s, 1, 1) for p in P], .0030, .0020, n=11 if lod == 'h' else 6, out=(.15 * s, -1, .2),
                   root_w=.6, peak=.3, taper=.85, mat='brow')
        a.tag = 'brow'
        out.append(a)
    return out


def volume(az, el):
    """Short thick hair: full all round, fullest at the upper back where the spikes stand out."""
    az = abs((az + 180) % 360 - 180)
    side = np.interp(az, [0, 60, 100, 140, 180], [.0120, .0200, .0230, .0270, .0280])
    k = np.clip((el - 45) / 40, 0, 1)
    return float(side * (1 - k) + .0250 * k)


base.volume = volume


def beard_pieces(h, lod):
    return []


def hair_pieces(h, lod):
    sc, P_ = h.sc, h.P_
    out = [base.cap(h, lod)]

    def C(P, w, th, col, s=1, tips=1, **k):
        w, th = w * 1.15, th * 1.9
        if lod == 'l':
            tips, w = 1, w * 1.05
        k.setdefault('freq', 1.0)
        out.append(h.clump(P, w, th, col, tips, side=s, lod=lod, **k))

    def s_(az, el, extra=0.0): return sc(az, el, volume(az, el) + extra)

    def top(x, y, off=.010): return base.on_top(h, x, y, off)

    # ---- bangs: pointed locks from the crown down over the forehead to the eyes, the middle one between the eyes
    C([top(-.002, .000), top(-.003, -.040, .012)] + P_(1, ('f', -.003, 1.690, .012), ('f', -.004, 1.660, .012), ('f', .000, 1.632, .010), ('f', .004, 1.604, .007)),
      .010, .0070, 12, 1, root=.55, peak=.35, line=.9, bow=.10)
    for s in (1, -1):
        C([top(.012 * s, .002), top(.018 * s, -.038, .012)] + P_(s, ('f', .020, 1.690, .012), ('f', .024, 1.662, .012), ('f', .022, 1.638, .009), ('f', .016, 1.620, .007)),
          .014, .0074, 13, s, root=.55, peak=.35, line=.9, bow=.12)
        C([top(.028 * s, .006), top(.036 * s, -.034, .012)] + P_(s, ('f', .040, 1.688, .012), ('f', .046, 1.660, .012), ('f', .048, 1.636, .009), ('f', .046, 1.620, .007)),
          .015, .0076, 14, s, root=.55, peak=.35, line=.9, bow=.10)
        C([top(.044 * s, .010), top(.052 * s, -.026, .011)] + P_(s, ('f', .058, 1.676, .011), ('f', .064, 1.652, .010), ('f', .066, 1.630, .008), ('f', .066, 1.614, .006)),
          .013, .0072, 16, s, root=.5, peak=.35, line=.9, bow=.10)
        # in front of the ear: down to the cheekbone, tip out
        C(P_(s, ('s', 62, 62, .010), ('s', 70, 38, .012), (.074, -.036, 1.628), (.078, -.044, 1.606), (.082, -.046, 1.592), (.088, -.044, 1.584)),
          .013, .0066, 15, s, root=.45, peak=.35, line=.85, bow=.10)
        # over the ear: a lock that ends at the earlobe, flicking out
        C(P_(s, ('s', 40, 80, .012), ('s', 78, 56, .016), ('s', 90, 34, .018), (.090, .008, 1.612), (.096, .010, 1.585), (.106, .006, 1.566)),
          .022, .0100, 8, s, root=.45, peak=.4, line=.8, tips=2, split=.78)
        # spikes round the crown and the back: each from near the crown out and down, the tip standing out
        for i, (az, el_end, ln, col, w) in enumerate(((110, 6, .030, 1, .026), (136, 0, .034, 3, .028), (158, -4, .036, 4, .028), (96, 18, .026, 2, .022))):
            C(P_(s, ('s', az * .5, 86, .012), ('s', az * .85, 70, .016), ('s', az, 44, .020), ('s', az + 4, 22, .022), ('s', az + 6, el_end, .022 + ln * .25),
                 ('s', az + 8, el_end - 8, .026 + ln * .35)),
              w, .0115, col, s, root=.45, peak=.5, line=.75, tips=2, split=.76)
        # nape: short locks over the neck, tips out
        C(P_(s, ('s', 150, 24, .010), ('s', 152, -4, .016), (.040, .112, 1.560), (.044, .120, 1.540), (.054, .126, 1.528)),
          .030, .0100, 21, s, root=.3, line=.6, under=True, tips=2, split=.8)
        C(P_(s, ('s', 124, 26, .012), ('s', 126, 0, .018), (.078, .092, 1.566), (.086, .100, 1.548), (.098, .104, 1.540)),
          .026, .0100, 7, s, root=.3, line=.6, tips=2, split=.8)
        # messy strays
        if lod == 'h':
            out.append(h.clump(P_(s, ('s', 120, 30, .022), ('s', 124, 18, .034), ('s', 128, 10, .044)), .0050, .0030, 9, 1, side=s, lod=lod, root=.6, peak=.2, line=.9))
            out.append(h.clump([top(.026 * s, -.016)] + P_(s, ('f', .032, 1.688, .014), ('f', .036, 1.662, .014), ('f', .034, 1.640, .011), ('f', .030, 1.624, .008)),
                               .0050, .0036, 13, 1, side=s, lod=lod, root=.5, peak=.3, line=.9))
    # the middle of the back: a spike down to the nape
    C([s_(180, 84), s_(180, 60), s_(180, 30), s_(180, 6), s_(180, -16, .008), s_(180, -30, .016)],
      .042, .0120, 11, 1, root=.4, peak=.6, line=.7, tips=2, split=.78)
    # two tufts standing up at the crown
    for s, az in ((1, 150), (-1, 200)):
        C([top(.010 * s, .060, .006), top(.016 * s, .080, .020), top(.020 * s, .094, .034), top(.022 * s, .104, .044)], .010, .0070, 10, s,
          root=.6, peak=.3, line=.9)
    h.soften_lines(out)
    return out
