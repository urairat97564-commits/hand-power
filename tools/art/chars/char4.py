"""Character 4, the "Genius Mage Girl" (design sheet of four): DATA + her own hair, no beard.
Her head is character 0's child head (same cage, face paint, eyes); what is hers: blue eyes, chestnut-brown hair cut at the
shoulders in separate messy locks (pointed bangs to the brows with strands between the eyes, face-framing locks to the
jaw that flick outwards, a shaggy back to the shoulders), worn under the big blue wizard hat of mage.py, round glasses.
Build: python build_head.py 4 save   then   python mage.py [OUT_DIR]."""
import numpy as np
from rig import A
from char0 import *                                        # head shape, face, brows, cap, volume ... (the child head)
import char0 as base

N = 4
BLEND = 'head4.blend'
# the wizard hat's band (mage.py fits it to the pressed hair): a little lower and flatter than the beret
HAT = dict(z=1.698, tilt=4, ax=.104, ay=.117, press=(-.004, .004), squeeze=(-.002, .006))
# chestnut brown: warm light top, dark roots and lock sides, fine strand lines
HAIR_COLORS = dict(base=(150, 94, 56), root=(98, 56, 34), tips=(170, 110, 64), strand=(80, 44, 26), under=(.70, .58, .52),
                   lines=2, line_k=.42, edge=.52, light=(226, 170, 118))
RING = dict(z=1.615, el=36, back=0.12)


def paint_iris(c, x, y, r, mix, cov):
    """Clear blue: deep navy ring, bright sky-blue lower half, big white highlights (the sheet's eyes)."""
    ys = [-1.0, -.45, .05, .55, 1.0]
    cs = np.array([(190, 236, 255), (110, 176, 250), (56, 116, 222), (32, 70, 170), (20, 38, 110)], float)
    for i in range(3):
        c[:, i] = np.interp(y, ys, cs[:, i])
    inner = np.hypot(x, y + .08)
    c = mix(c, (130, 196, 255), cov(inner - .60) * .65)
    c = mix(c, (214, 244, 255), .9 * np.clip(1 - np.hypot(x / .55, (y + .50) / .28), 0, 1) * 1.8)
    c = mix(c, (18, 36, 104), cov(.82 - r))                                          # outer ring
    c = mix(c, (12, 22, 66), cov(np.hypot(x / .27, (y + .02) / .34) * .30 - .30))    # pupil
    c = mix(c, (20, 34, 96), np.clip((y - .28) / .42, 0, 1) * .65)                   # lid shade
    c = mix(c, (255, 255, 255), cov(np.hypot((x + .32) / 1.0, (y - .22) / 1.2) - .21))
    c = mix(c, (240, 250, 255), cov(np.hypot(x - .34, y + .36) - .10))
    return c


# shoulder-length hair: short chains
CHAIN_PTS = dict(
    Hair1=((.096, -.025, 1.585), (.110, -.040, 1.555), (.118, -.050, 1.528), (.140, -.048, 1.505)),
    Hair2=((-.096, -.025, 1.585), (-.110, -.040, 1.555), (-.118, -.050, 1.528), (-.140, -.048, 1.505)),
    Hair3=((.110, .035, 1.575), (.130, .046, 1.530), (.146, .052, 1.498), (.170, .050, 1.480)),
    Hair4=((-.110, .035, 1.575), (-.130, .046, 1.530), (-.146, .052, 1.498), (-.170, .050, 1.480)),
    Hair5=((.050, .125, 1.575), (.068, .142, 1.530), (.080, .148, 1.495), (.096, .146, 1.470)),
    Hair6=((-.050, .125, 1.575), (-.068, .142, 1.530), (-.080, .148, 1.495), (-.096, .146, 1.470)),
    Beard=base.CHAIN_PTS['Beard'])


def chains(C):
    for name, pts in CHAIN_PTS.items():
        names, parent, _, axis = C[name]
        C[name] = (names, parent, [A(*bob(*p)) for p in pts], axis)
    return C


def volume(az, el):
    """Fuller at the sides and back than the child's: the bob puffs out under the hat's brim."""
    az = abs((az + 180) % 360 - 180)
    side = np.interp(az, [0, 60, 100, 140, 180], [.0120, .0250, .0300, .0290, .0280])
    k = np.clip((el - 45) / 40, 0, 1)
    return float(side * (1 - k) + .0170 * k)


base.volume = volume                                      # the cap reads it from character 0's module


def bob(x, y, z):
    """Her cut: hanging hair pulled up towards the jaw (length x0.55 below z 1.565) and flared out a little at the ends."""
    if z >= 1.565: return (x, y, z)
    d = 1.565 - z
    k = 1 + .9 * d
    return (x * k, .008 + (y - .008) * (1 + .5 * d), 1.565 - d * .55)


def hair_pieces(h, lod):
    sc = h.sc
    R = lambda x, y, z: base.R(*bob(x, y, z))

    def P_(s, *pts):
        q = [(p[0], p[1], float(Z(p[2])), p[3]) if p[0] == 'f' else p if p[0] == 's' else R(*p) for p in pts]
        return h.P_(s, *q)
    out = [base.cap(h, lod)]

    def C(P, w, th, col, s=1, tips=1, subs=(), **k):
        w, th = w * 1.22, th * 2.1                      # thick, rounded locks that overlap
        if lod == 'l':
            tips, w = 1, w * 1.04
        k.setdefault('freq', 1.0)
        out.append(h.clump(P, w, th, col, tips, side=s, lod=lod, **k))
        if lod == 'l': return
        P = np.array(P, float)
        n = len(P)
        for side, back, cut, ws, dph, lift in subs:      # smaller locks laid over the big one
            t = np.linspace(0, 1, n)[:, None] ** 1.3
            rad = P * (1, 1, 0) - (0, .010, 0)
            rad /= np.maximum(np.linalg.norm(rad, axis=1, keepdims=True), 1e-6)
            Q = P + t * (np.sign(P[:, :1] + 1e-9) * (side, 0, 0) + (0, back, 0) + rad * lift)
            Q = Q[:n - cut] if cut else Q
            kk = dict(k, wave=k.get('wave', 0) * .9, phase=k.get('phase', 0) + dph, under=False, line=.7, root=.3, peak=.35)
            kk.pop('split', None)
            out.append(h.clump(list(Q), w * ws, th * .55, col, 1, side=s, lod=lod, **kk))

    def wisp(P, col, s, w=.0040):
        if lod == 'h':
            out.append(h.clump(P_(s, *P), w, .0022, col, 1, side=s, lod=lod, root=.6, peak=.2, line=.9, freq=1.0))

    def s_(az, el, extra=0.0): return sc(az, el, volume(az, el) + extra)

    def top(x, y, off=.012): return base.on_top(h, x, y, off)

    # ---- bangs: pointed locks to the brows, the middle one parts and drops a strand between the eyes
    C([top(-.003, -.012), top(-.004, -.046, .013)] + P_(1, ('f', -.004, 1.684, .013), ('f', -.006, 1.655, .013), ('f', -.004, 1.628, .011), ('f', .000, 1.598, .008)),
      .009, .0070, 12, 1, root=.55, peak=.35, line=.9, bow=.10)
    for s in (1, -1):
        C([top(.011 * s, -.010), top(.016 * s, -.044, .013)] + P_(s, ('f', .018, 1.688, .013), ('f', .022, 1.664, .013), ('f', .020, 1.642, .010), ('f', .014, 1.628, .008)),
          .015, .0078, 13, s, root=.55, peak=.35, line=.9, bow=.12)
        C([top(.028 * s, -.006), top(.035 * s, -.040, .013)] + P_(s, ('f', .040, 1.686, .013), ('f', .045, 1.660, .013), ('f', .046, 1.640, .010), ('f', .042, 1.626, .008)),
          .017, .0080, 14, s, root=.55, peak=.35, line=.9, bow=.10)
        C([top(.044 * s, -.002), top(.053 * s, -.032, .012)] + P_(s, ('f', .058, 1.676, .012), ('f', .064, 1.652, .011), ('f', .066, 1.632, .009), ('f', .064, 1.618, .007)),
          .015, .0076, 16, s, root=.5, peak=.35, line=.9, bow=.10)
        # temple lock: in front of the ear to the cheek
        C(P_(s, ('s', 60, 64, .011), ('s', 66, 40, .013), (.080, -.044, 1.628), (.086, -.054, 1.598), (.088, -.062, 1.566), (.092, -.064, 1.548)),
          .013, .0066, 15, s, root=.45, peak=.35, line=.85, bow=.10)
        # face-framing lock: full at the cheek, ends at the jaw with a flick outwards
        C(P_(s, ('s', 72, 48, .012), ('s', 80, 24, .017), (.100, -.020, 1.598), (.114, -.036, 1.560), (.118, -.050, 1.530),
             (.128, -.054, 1.512), (.146, -.046, 1.502)),
          .030, .0135, 8, s, wave=.006, freq=.9, phase=.2, root=.5, peak=.25, line=.85, bow=.14,
          subs=((.010, -.006, 1, .42, .5, .006), (-.008, .004, 1, .36, -.4, .005)))
        # under it, behind: cheek volume to the jaw
        C(P_(s, ('s', 84, 46, .010), (.096, .002, 1.612), (.110, -.006, 1.580), (.122, -.012, 1.548), (.132, -.016, 1.520), (.148, -.012, 1.504), (.166, -.004, 1.498)),
          .027, .0120, 17, s, under=True, root=.35, peak=.3, line=.6, subs=((.012, -.004, 1, .45, .3, .006),))
        # crown to the temple
        C(P_(s, ('s', 14, 88, .012), ('s', 34, 76, .014), ('s', 48, 60, .015), ('s', 56, 46, .015), ('s', 60, 36, .013)),
          .034, .0110, 10, s, root=.5, peak=.5, line=.6, bow=.16)
        # crown to the side: down past the ear to the shoulder, flicking out
        C(P_(s, ('s', 12, 84, .011), ('s', 58, 72, .013), ('s', 88, 52, .015), ('s', 98, 26, .016), (.108, .012, 1.556),
             (.126, .022, 1.520), (.144, .030, 1.498), (.170, .032, 1.488)),
          .034, .0115, 1, s, wave=.004, root=.45, peak=.45, line=.7, tips=2, split=.8)
        # crown to the upper back
        C(P_(s, ('s', 40, 86, .011), ('s', 102, 76, .013), ('s', 120, 56, .015), ('s', 124, 30, .017), (.114, .092, 1.510),
             (.130, .104, 1.486), (.154, .104, 1.476)),
          .036, .0115, 2, s, wave=.004, root=.45, peak=.45, line=.7, tips=2, split=.8)
        # behind the ear: to the shoulder, tip out and up
        C(P_(s, ('s', 98, 36, .007), ('s', 104, 8, .017), (.120, .044, 1.514), (.142, .054, 1.490), (.164, .054, 1.476), (.186, .046, 1.474)),
          .034, .0125, 3, s, wave=.006, freq=.8, phase=.2, root=.35, peak=.5, line=.85, tips=2, split=.78,
          subs=((.012, .006, 1, .40, .45, .007),))
        # back, outer
        C(P_(s, ('s', 120, 48, .006), ('s', 124, 6, .017), (.118, .084, 1.508), (.136, .098, 1.484), (.154, .100, 1.468), (.174, .094, 1.464)),
          .036, .0125, 4, s, wave=.005, freq=.8, phase=.5, root=.35, peak=.55, line=.75, tips=2, split=.76,
          subs=((.012, .008, 1, .40, .25, .008),))
        # back, middle
        C(P_(s, ('s', 142, 62, .004), ('s', 144, 14, .015), (.088, .118, 1.506), (.100, .132, 1.480), (.112, .138, 1.462), (.128, .136, 1.456)),
          .038, .0130, 5, s, wave=.005, freq=.8, phase=.9, under=True, root=.35, peak=.6, line=.7, tips=2, split=.78,
          subs=((.010, .010, 1, .40, .5, .009),))
        # back, inner
        C(P_(s, ('s', 162, 72, .004), ('s', 163, 22, .013), (.048, .134, 1.510), (.056, .148, 1.482), (.064, .152, 1.464), (.078, .150, 1.458)),
          .038, .0130, 7, s, wave=.005, freq=.8, phase=1.3 if s > 0 else .6, root=.35, peak=.62, line=.7, tips=2, split=.8)
        # messy strays: out of the jaw locks and the back
        wisp(((.122, -.040, 1.548), (.142, -.044, 1.530), (.158, -.038, 1.516), (.172, -.028, 1.512)), 9, s)
        wisp(((.146, .050, 1.500), (.170, .056, 1.484), (.190, .052, 1.480)), 9, s)
        wisp(((.128, .110, 1.486), (.150, .118, 1.470), (.168, .114, 1.464)), 9, s)
        if lod == 'h':                                   # thin strands between the bang locks
            out.append(h.clump([top(.020 * s, -.020)] + P_(s, ('f', .028, 1.686, .015), ('f', .032, 1.660, .015), ('f', .031, 1.638, .012), ('f', .028, 1.622, .009)),
                               .0055, .0040, 13, 1, side=s, lod=lod, root=.5, peak=.3, line=.9))
        # nape: hides the neck
        C(P_(s, ('s', 112, -4, .003), (.068, .078, 1.504), (.084, .094, 1.484), (.100, .102, 1.470), (.116, .100, 1.466)),
          .026, .0090, 21, s, wave=.002, under=True, root=.1, line=.6)
    # the middle of the back, to the shoulders
    C([s_(180, 80), s_(180, 52), s_(180, 22), s_(180, -6)] + [A(*R(*p)) for p in ((.004, .126, 1.508), (-.006, .146, 1.482), (.006, .152, 1.464), (-.004, .150, 1.456))],
      .044, .0140, 11, 1, wave=.004, freq=.8, tips=2, split=.78, root=.4, peak=.62, line=.7,
      subs=((.014, .012, 1, .36, .2, .009), (-.014, .012, 1, .36, -.2, .009)))
    h.soften_lines(out)
    return out


def beard_pieces(h, lod):
    return []
