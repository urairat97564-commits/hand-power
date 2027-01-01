"""Character 0, the child ("Magic Girl" sheet): DATA + her own hair / brows / face paint, no beard.
Honey-blonde hair in big toon clumps: thick pointed bangs to the brows with a longer centre lock, big S-curved front
locks to the chest, waist-long wavy back (9 clumps + 2 under the nape). Worn under the purple beret of hat0.py.
The head tools (head, hair, paint, keys, build_head) read everything that is hers from here; see NOTES.md "A new head".
Build: python build_head.py 0 save   then   python hat0.py   (beret, picture, glb)."""
import numpy as np
from rig import A
import char3 as base

N = 0
BLEND = 'head0.blend'


# ---------- head shape: the elder's slim cage made younger: rounder cheeks and jaw, a shorter lower face ----------
def _young(p):
    x, y, z = p
    up = .007 * np.interp(z, [1.47, 1.512, 1.600], [0, 1, 0])          # shorter lower face: chin 1.512 -> 1.519
    k = np.interp(z, [1.47, 1.50, 1.535, 1.56, 1.59, 1.615], [0, .03, .09, .10, .06, 0])   # rounder cheeks and jaw
    return (x * (1 + k), y, z + up)


POLE = base.POLE
CAGE = [[_young(p) for p in row] for row in base.CAGE]
EYE = base.EYE
ER = base.ER
EYE_PIVOT = base.EYE_PIVOT
MOUTH_Z, MOUTH_W = 1.5462, .0128
# big, round eyes
EYE_IN, EYE_OUT = (-.0172, -.0030), (.0182, .0034)
UPPER_C = [EYE_IN, (-.0125, .0098), (.0085, .0124), EYE_OUT]
LOWER_C = [EYE_IN, (-.0080, -.0100), (.0105, -.0096), EYE_OUT]
IRIS = (-.0004, .0010, .0106, .0120)
EAR = dict(dx=-.0150, size=.62, ring=False)
LASH = dict(th=[.0006, .0016, .0026, .0036, .0030], tail=((.0050, .0016), (.0044, .0016)), low=(.0001, .0004, .0002), crease=.0046)


def features(P, gauss):
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]
    front = np.clip((-y - .03) / .03, 0, 1)
    f = np.zeros_like(x)                                # + = forward (-Y)
    pz = np.interp(z, [1.561, 1.5640, 1.5670, 1.5705, 1.575, 1.588, 1.602, 1.614], [0, .0012, .0040, .0056, .0052, .0032, .0014, 0])
    f += pz * np.exp(-(x / .0042) ** 1.5)               # small button nose
    f += .0012 * gauss(x, z, 0, 1.626, .028, .008) + .0006 * gauss(x, z, .033, 1.628, .020, .006)
    f -= .0016 * gauss(x, z, .030, 1.611, .014, .009)
    f += .0022 * gauss(x, z, .045, 1.572, .020, .016)   # round cheeks
    lw = np.exp(-(x / .0105) ** 4)
    f += lw * (.0008 * np.exp(-((z - (MOUTH_Z + .0035)) / .0025) ** 2) + .0010 * np.exp(-((z - (MOUTH_Z - .0040)) / .0026) ** 2)
               - .0007 * np.exp(-((z - MOUTH_Z) / .0012) ** 2))
    f += .0010 * gauss(x, z, 0, 1.526, .012, .007)
    return f * front


# ---------- painted face ----------
SKIN = (252, 230, 216)


def paint_face(c, X, Z, g, mix, stroke):
    c = mix(c, (250, 178, 176), .42 * g(.040, 1.578, .016, .009))                    # rosy cheeks
    c = mix(c, (226, 178, 170), .40 * g(.0335, 1.6205, .018, .0042))                 # upper lid
    c = mix(c, (236, 194, 184), .18 * g(.035, 1.5970, .013, .0022))
    lip = np.exp(-(np.abs(X) / .0100) ** 4)
    c = mix(c, (236, 150, 150), .45 * lip * np.exp(-((Z - (MOUTH_Z - .0032)) / .0024) ** 4))
    c = mix(c, (170, 92, 92), stroke(X, Z, [(-.0128, MOUTH_Z + .0010), (-.006, MOUTH_Z - .0002), (0, MOUTH_Z), (.006, MOUTH_Z - .0002), (.0128, MOUTH_Z + .0010)], .0009))
    c = mix(c, (236, 182, 166), .45 * np.exp(-(((X - .0010) / .0022) ** 2 + ((Z - 1.5628) / .0008) ** 2)))   # under the nose
    c = mix(c, (255, 244, 234), .45 * np.exp(-((X / .0024) ** 2 + ((Z - 1.5720) / .0024) ** 2)))
    for s in (1, -1):                                    # a faint fold over each eye
        c = mix(c, (214, 164, 152), .28 * stroke(X, Z, [(s * a, b) for a, b in ((.018, 1.6238), (.033, 1.6262), (.049, 1.6240))], .0006))
    return c


SDF = base.SDF
ILM_SHADOWS = ((0, 1.5690, .0055, .0026, .38), (0, 1.5395, .010, .0034, .40), (0, 1.5240, .012, .006, .45))


def paint_iris(c, x, y, r, mix, cov):
    """Violet: deep outer ring, bright inner disc, big highlights."""
    ys = [-1.0, -.45, .05, .55, 1.0]
    cs = np.array([(226, 200, 255), (176, 134, 236), (124, 84, 204), (82, 50, 156), (50, 26, 106)], float)
    for i in range(3):
        c[:, i] = np.interp(y, ys, cs[:, i])
    inner = np.hypot(x, y + .08)
    c = mix(c, (190, 152, 246), cov(inner - .60) * .70)
    c = mix(c, (238, 222, 255), .9 * np.clip(1 - np.hypot(x / .55, (y + .50) / .28), 0, 1) * 1.8)
    c = mix(c, (52, 26, 108), cov(.82 - r))                                           # outer ring
    c = mix(c, (30, 14, 70), cov(np.hypot(x / .27, (y + .02) / .34) * .30 - .30))     # pupil
    c = mix(c, (40, 20, 86), np.clip((y - .28) / .42, 0, 1) * .65)                    # lid shade
    c = mix(c, (255, 255, 255), cov(np.hypot((x + .32) / 1.0, (y - .22) / 1.2) - .21))
    c = mix(c, (246, 240, 255), cov(np.hypot(x - .34, y + .36) - .10))
    return c


# ---------- brows: thin, soft arch, mostly hidden under the bangs ----------
def brows(h, lod):
    out = []
    sf = lambda x, z, off: h.head.surf_xz(np.array([[x, z]]))[0] - A(0, off, 0)
    for s in (1, -1):
        P = [sf(.0130, 1.6300, .0012), sf(.0250, 1.6338, .0024), sf(.0380, 1.6350, .0028), sf(.0510, 1.6330, .0032), sf(.0600, 1.6295, .0034)]
        a = h.lock([p * A(s, 1, 1) for p in P], .0018, .0012, n=11 if lod == 'h' else 6, out=(.15 * s, -1, .2),
                   root_w=.5, peak=.3, taper=.9, mat='brow')
        a.tag = 'brow'
        out.append(a)
    return out


# ---------- hair ----------
HAIRLINE = ([0, .012, .028, .042, .053, .062, .068], [1.694, 1.696, 1.700, 1.694, 1.680, 1.660, 1.640])
HEAD_C = (0, .008, 1.638)
CROWN = (1, 2, 11)                                      # these get the rounder section
PAIR_F, PAIR_S, PAIR_B = ('Hair1', 'Hair2'), ('Hair3', 'Hair4'), ('Hair5', 'Hair6')
CHAINS_OF = {8: PAIR_F, 17: PAIR_F, 1: PAIR_S, 3: PAIR_S, 4: PAIR_S, 21: PAIR_S, 2: PAIR_B, 5: PAIR_B, 7: PAIR_B, 11: PAIR_B}
RING = dict(z=1.615, el=36, back=0.12)
HAT = dict(z=1.688, tilt=10, ax=.097, ay=.107)          # inner band of the beret (hat0.py)
# honey blonde: light top, amber under the locks
HAIR_COLORS = dict(base=(246, 210, 116), root=(214, 156, 64), tips=(250, 218, 132), strand=(224, 166, 74), under=(.88, .76, .62))

CHAIN_PTS = dict(
    Hair1=((.086, -.025, 1.565), (.104, -.070, 1.445), (.096, -.112, 1.360), (.132, -.110, 1.262)),
    Hair2=((-.086, -.025, 1.565), (-.104, -.070, 1.445), (-.096, -.112, 1.360), (-.132, -.110, 1.262)),
    Hair3=((.105, .035, 1.560), (.148, .062, 1.420), (.152, .078, 1.270), (.155, .070, 1.130)),
    Hair4=((-.105, .035, 1.560), (-.148, .062, 1.420), (-.152, .078, 1.270), (-.155, .070, 1.130)),
    Hair5=((.045, .125, 1.560), (.072, .160, 1.390), (.080, .165, 1.210), (.075, .140, 1.040)),
    Hair6=((-.045, .125, 1.560), (-.072, .160, 1.390), (-.080, .165, 1.210), (-.075, .140, 1.040)),
    Beard=base.CHAIN_PTS['Beard'])


def chains(C):
    for name, pts in CHAIN_PTS.items():
        names, parent, _, axis = C[name]
        C[name] = (names, parent, [A(*p) for p in pts], axis)
    return C


def volume(az, el):
    """Height of the hair above the skull: full and soft all round, fullest at the upper back."""
    az = abs((az + 180) % 360 - 180)
    side = np.interp(az, [0, 60, 100, 140, 180], [.0080, .0135, .0150, .0175, .0185])
    top = .0105
    k = np.clip((el - 45) / 40, 0, 1)
    return float(side * (1 - k) + top * k)


def cap(h, lod):
    """One closed shell of hair over the whole skull."""
    nm, nv = (49, 12) if lod == 'h' else (25, 8)
    az = np.linspace(-180, 180, nm)
    lo = []
    for a in az:
        b = abs(a)
        side = np.interp(b, [55, 70, 80, 90, 100, 112, 130, 180], [24, 3, 2, 10, 4, -15, -24, -28])
        lo.append(h.root_el(a, -.004) if b <= 55 else float(side))
    P = []
    for a, e0 in zip(az, lo):
        for j, u in enumerate(np.linspace(0, 1, nv)):
            el = 89.5 + (e0 - 89.5) * (1 - (1 - u) ** 1.25)
            edge = 1.0 if j < nv - 2 else (.62 if j == nv - 2 else .16)
            P.append(h.sc(a, el, max((volume(a, el) - .0030) * edge, .0016 if lod == 'h' else .0075 * min(1, edge * 1.5))))
    P = np.array(P)
    F = h.grid_faces(nm, nv)
    if (np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]) * (P[F].mean(1) - h.H)).sum() < 0: F = F[:, ::-1]
    u = np.abs((np.repeat(np.arange(nm), nv) / (nm - 1) * 9) % 2 - 1)
    uv = np.stack([(30 + .05 + .9 * u) / h.NCOL, .80 - np.tile(np.linspace(0, 1, nv), nm) * .30], 1)
    col = np.tile((0, 0, 1, .35), (len(P), 1)).astype(float)
    col[nv - 1::nv, 3] = .2
    q = h.Piece(P, F, uv, 'hair', col, 'Head', h.normals(P, F))
    q.col_id, q.tag = 30, 'hair'
    h.CLUMPS[30] = dict(under=False)
    return q


on_top = base.on_top


def hair_pieces(h, lod):
    sc, P_ = h.sc, h.P_
    out = [cap(h, lod)]

    def C(P, w, th, col, s=1, tips=1, **k):
        if lod == 'l':
            tips, w = 1, w * 1.04
        k.setdefault('freq', 1.0)
        out.append(h.clump(P, w, th, col, tips, side=s, lod=lod, **k))

    def s_(az, el, extra=0.0): return sc(az, el, volume(az, el) + extra)

    def top(x, y, off=.012): return on_top(h, x, y, off)

    # ---- bangs: thick, to the brows, big pointed locks crossing a little; the centre lock is longer, on her right
    C([top(-.003, -.012), top(-.005, -.046, .013)] + P_(1, ('f', -.005, 1.684, .013), ('f', -.007, 1.655, .013), ('f', -.009, 1.626, .011), ('f', -.011, 1.599, .008)),
      .013, .0080, 12, 1, root=.55, peak=.35, line=.9, bow=.10)
    for s in (1, -1):
        C([top(.011 * s, -.010), top(.016 * s, -.044, .013)] + P_(s, ('f', .019, 1.684, .013), ('f', .021, 1.655, .013), ('f', .017, 1.633, .010), ('f', .010, 1.622, .008)),
          .016, .0080, 13, s, root=.55, peak=.35, line=.9, bow=.10)
        C([top(.028 * s, -.006), top(.035 * s, -.040, .013)] + P_(s, ('f', .040, 1.682, .013), ('f', .043, 1.652, .013), ('f', .041, 1.632, .010), ('f', .035, 1.621, .008)),
          .017, .0080, 14, s, root=.55, peak=.35, line=.9, bow=.10)
        C([top(.044 * s, -.002), top(.053 * s, -.032, .012)] + P_(s, ('f', .057, 1.670, .012), ('f', .061, 1.643, .011), ('f', .058, 1.624, .009), ('f', .052, 1.612, .007)),
          .015, .0076, 16, s, root=.5, peak=.35, line=.9, bow=.10)
        # temple lock: frames the face down to the cheekbone, in front of the ear
        C(P_(s, ('s', 60, 64, .011), ('s', 66, 40, .013), (.073, -.040, 1.630), (.076, -.050, 1.605), (.073, -.058, 1.582)),
          .012, .0066, 15, s, root=.45, peak=.35, line=.85, bow=.10)
        # big front side lock: puffs wide at cheek and chin, S-curve over the shoulder down to the chest, tip flicks out
        C(P_(s, ('s', 72, 48, .012), ('s', 80, 24, .017), (.088, -.022, 1.600), (.103, -.030, 1.550), (.110, -.044, 1.500),
             (.110, -.076, 1.440), (.094, -.110, 1.375), (.106, -.121, 1.312), (.132, -.113, 1.266), (.152, -.100, 1.248)),
          .032, .0150, 8, s, wave=.008, root=.5, peak=.22, line=.85, bow=.14)
        # under it: more volume at the cheek, ends on the shoulder
        C(P_(s, ('s', 84, 46, .010), (.098, -.004, 1.612), (.108, -.010, 1.566), (.118, -.020, 1.512), (.126, -.040, 1.458), (.136, -.056, 1.414), (.152, -.058, 1.392)),
          .027, .0120, 17, s, under=True, root=.35, peak=.3, line=.6)
        # crown to the side, behind the front lock
        C(P_(s, ('s', 12, 84, .011), ('s', 58, 72, .013), ('s', 88, 52, .015), ('s', 98, 26, .016), (.104, .012, 1.560),
             (.120, .024, 1.500), (.134, .034, 1.455), (.148, .036, 1.430)),
          .034, .0110, 1, s, wave=.003, root=.45, peak=.45, line=.7)
        # crown to the upper back
        C(P_(s, ('s', 40, 86, .011), ('s', 102, 76, .013), ('s', 120, 56, .015), ('s', 124, 30, .017), (.112, .092, 1.510),
             (.124, .108, 1.455), (.134, .116, 1.420)),
          .036, .0110, 2, s, wave=.003, root=.45, peak=.45, line=.7)
        # behind the ear: long side fall
        C(P_(s, ('s', 98, 36, .007), ('s', 104, 8, .017), (.114, .044, 1.500), (.152, .064, 1.410), (.156, .078, 1.310),
             (.162, .072, 1.220), (.152, .064, 1.160), (.174, .052, 1.136)),
          .036, .0125, 3, s, wave=.009, freq=1.1, phase=.2 if s > 0 else 1.0, root=.35, peak=.5, line=.85, tips=2, split=.76)
        # back, outer
        C(P_(s, ('s', 120, 48, .006), ('s', 124, 6, .017), (.116, .084, 1.500), (.146, .104, 1.410), (.142, .118, 1.300),
             (.152, .108, 1.200), (.132, .098, 1.120), (.154, .088, 1.090)),
          .038, .0125, 4, s, wave=.010, freq=1.1, phase=.5, root=.35, peak=.55, line=.75, tips=2, split=.78)
        # back, middle
        C(P_(s, ('s', 142, 62, .004), ('s', 144, 14, .015), (.086, .118, 1.510), (.108, .143, 1.420), (.100, .153, 1.310),
             (.116, .143, 1.200), (.098, .130, 1.110), (.118, .118, 1.062)),
          .040, .0130, 5, s, wave=.010, freq=1.1, phase=.9, under=True, root=.35, peak=.6, line=.7)
        # back, inner
        C(P_(s, ('s', 162, 72, .004), ('s', 163, 22, .013), (.046, .134, 1.520), (.062, .160, 1.420), (.052, .170, 1.310),
             (.068, .167, 1.200), (.056, .152, 1.100), (.072, .137, 1.040)),
          .040, .0130, 7, s, wave=.010, freq=1.1, phase=1.3 if s > 0 else .6, root=.35, peak=.62, line=.7, tips=2, split=.78)
        # nape: hides the neck behind the ear
        C(P_(s, ('s', 112, -4, .003), (.066, .076, 1.500), (.082, .092, 1.430), (.102, .102, 1.360), (.126, .097, 1.322)),
          .026, .0090, 21, s, wave=.003, under=True, root=.1, line=.6)
    # the crown's end falls down the middle of the back to the waist
    C([s_(180, 80), s_(180, 52), s_(180, 22), s_(180, -6), (.004, .126, 1.510), (-.012, .160, 1.420), (.012, .172, 1.310),
       (-.010, .172, 1.200), (.010, .157, 1.100), (-.004, .140, 1.030)],
      .046, .0140, 11, 1, wave=.008, freq=1.1, tips=2, split=.80, root=.4, peak=.62, line=.7)
    h.soften_lines(out)
    return out


def beard_pieces(h, lod):
    return []
