import math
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


# ---------- head shape: the elder's slim cage made a child's: bigger, rounder skull, short lower face, round cheeks ----------
# The rig's eye bones stay where they are (z 1.608): the skull grows up and out from them, the face below them shrinks.
def Z(z):
    """Height of the elder's z on her head: above the eyes x1.15, the face and the neck below them x0.66 (short, round)."""
    z = np.asarray(z, float)
    up = 1.608 + (z - 1.608) * 1.15
    lo = 1.608 - (1.608 - z) * .66
    return np.where(z >= 1.608, up, lo)


def _young(p):
    x, y, z = p
    if z < 1.49:                                         # neck: slim, a child's
        return (x * .78, .006 + (y - .006) * .82, z)
    g = 1.0 + .13 * np.interp(z, [1.52, 1.585, 1.62], [0, .35, 1])      # the skull bigger; the face itself stays small
    k = np.interp(z, [1.50, 1.525, 1.55, 1.575, 1.60, 1.63], [0, .05, .10, .10, .05, 0])   # full round cheeks
    n = np.interp(z, [1.49, 1.52], [.78, 1.0])           # blend into the slim neck
    yb = y * g
    if y < 0 and z < 1.545:                              # small chin: less forward, narrower
        yb *= 1 - .12 * np.interp(z, [1.50, 1.52, 1.545], [.5, 1, 0]) * (abs(x) < .02)
    xs = x * g * (1 + k) * n * (1 - .05 * np.interp(z, [1.50, 1.525, 1.56], [1, .6, 0]))    # a soft little chin
    return (xs, yb * (n * .5 + .5) + (.004 if y > 0 and z > 1.6 else 0), float(Z(z)))


POLE = (base.POLE[0], base.POLE[1], float(Z(base.POLE[2])))
CAGE = [[_young(p) for p in row] for row in base.CAGE]
EYE = base.EYE
ER = base.ER
EYE_PIVOT = base.EYE_PIVOT
MOUTH_Z, MOUTH_W = float(Z(1.5415)), .0095
# big, round eyes
EYE_IN, EYE_OUT = (-.0216, -.0062), (.0222, .0050)      # tall round anime eyes
UPPER_C = [EYE_IN, (-.0158, .0192), (.0108, .0232), EYE_OUT]
LOWER_C = [EYE_IN, (-.0104, -.0198), (.0132, -.0188), EYE_OUT]
IRIS = (-.0008, -.0012, .0158, .0204)
EAR = dict(dx=-.0120, size=.55, ring=False)        # hidden under the hair
LASH = dict(th=[.0010, .0026, .0038, .0048, .0042], tail=((.0062, .0022), (.0052, .0022)), low=(.0002, .0006, .0003), crease=.0060)


def features(P, gauss):
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]
    front = np.clip((-y - .03) / .03, 0, 1)
    f = np.zeros_like(x)                                # + = forward (-Y)
    pz = np.interp(z, Z([1.562, 1.5650, 1.5680, 1.5715, 1.576, 1.589, 1.602, 1.614]), [0, .0005, .0016, .0022, .0020, .0012, .0005, 0])
    f += pz * np.exp(-(x / .0032) ** 1.5)               # tiny button nose
    f += .0012 * gauss(x, z, 0, Z(1.626), .028, .008) + .0006 * gauss(x, z, .033, Z(1.628), .020, .006)
    f -= .0016 * gauss(x, z, .030, 1.611, .014, .009)
    f += .0026 * gauss(x, z, .046, Z(1.572), .022, .016)   # round cheeks
    lw = np.exp(-(x / .0095) ** 4)
    f += lw * (.0007 * np.exp(-((z - (MOUTH_Z + .0030)) / .0022) ** 2) + .0009 * np.exp(-((z - (MOUTH_Z - .0034)) / .0024) ** 2)
               - .0006 * np.exp(-((z - MOUTH_Z) / .0011) ** 2))
    f += .0008 * gauss(x, z, 0, Z(1.524), .012, .007)
    return f * front


# ---------- painted face ----------
SKIN = (252, 230, 216)


def paint_face(c, X, Z_, g, mix, stroke):
    c = mix(c, (250, 176, 174), .46 * g(.042, float(Z(1.577)), .018, .010))           # rosy cheeks
    c = mix(c, (226, 178, 170), .40 * g(.0335, 1.6330, .021, .0044))                 # upper lid
    c = mix(c, (236, 194, 184), .18 * g(.035, 1.5955, .013, .0022))
    # an open happy smile: D-shaped, corners up, dark inside, pink tongue at the bottom
    xm = np.clip(X / .0100, -1, 1)
    zt = MOUTH_Z + .0006 + .0024 * xm ** 2                                          # upper edge, a smile curve
    zb = MOUTH_Z + .0006 - .0078 * np.sqrt(np.clip(1 - (X / .0094) ** 2, 0, 1))      # rounded lower edge
    inside = np.clip(np.minimum(Z_ - zb, zt - Z_) / .0005, 0, 1) * (np.abs(X) < .0100)
    c = mix(c, (128, 42, 60), .97 * inside)
    tongue = np.clip(1 - ((X / .0056) ** 2 + ((Z_ - (zb + .0016)) / .0026) ** 2), 0, 1) ** .5
    c = mix(c, (236, 128, 140), .92 * tongue * inside)
    c = mix(c, (112, 40, 54), stroke(X, Z_, [(-.0108, MOUTH_Z + .0034), (-.0060, MOUTH_Z + .0014), (0, MOUTH_Z + .0006), (.0060, MOUTH_Z + .0014), (.0108, MOUTH_Z + .0034)], .0007))
    nz = float(Z(1.5630))
    c = mix(c, (232, 176, 164), .30 * np.exp(-(((X - .0006) / .0012) ** 2 + ((Z_ - nz) / .0006) ** 2)))   # the nose: a tiny shade
    
    for s in (1, -1):                                    # a faint fold over each eye
        c = mix(c, (214, 164, 152), .26 * stroke(X, Z_, [(s * a, b) for a, b in ((.016, 1.6350), (.033, 1.6382), (.052, 1.6354))], .0006))
    return c


SDF = base.SDF
ILM_SHADOWS = ((0, float(Z(1.5675)), .0050, .0024, .40), (0, MOUTH_Z - .0070, .0095, .0032, .42), (0, float(Z(1.5230)), .012, .006, .46))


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
        P = [sf(.0140, 1.6425, .0012), sf(.0270, 1.6462, .0024), sf(.0410, 1.6474, .0028), sf(.0555, 1.6454, .0032), sf(.0655, 1.6418, .0034)]
        a = h.lock([p * A(s, 1, 1) for p in P], .0018, .0012, n=11 if lod == 'h' else 6, out=(.15 * s, -1, .2),
                   root_w=.5, peak=.3, taper=.9, mat='brow')
        a.tag = 'brow'
        out.append(a)
    return out


# ---------- hair ----------
HAIRLINE = ([0, .014, .032, .047, .060, .070, .077], [1.707, 1.709, 1.714, 1.707, 1.691, 1.668, 1.645])
HEAD_C = (0, .008, 1.645)
CROWN = (1, 2, 10, 11)                                      # these get the rounder section
PAIR_F, PAIR_S, PAIR_B = ('Hair1', 'Hair2'), ('Hair3', 'Hair4'), ('Hair5', 'Hair6')
CHAINS_OF = {9: PAIR_S, 8: PAIR_F, 17: PAIR_F, 1: PAIR_S, 3: PAIR_S, 4: PAIR_S, 21: PAIR_S, 2: PAIR_B, 5: PAIR_B, 7: PAIR_B, 11: PAIR_B}
RING = dict(z=1.615, el=36, back=0.12)
HAT = dict(z=1.704, tilt=15, ax=.102, ay=.115, press=(-.004, .004), squeeze=(-.002, .006))   # beret band; hat0.py fits it to the hair
# honey blonde: light top, amber under the locks
HAIR_COLORS = dict(base=(246, 210, 116), root=(214, 156, 64), tips=(250, 218, 132), strand=(196, 132, 52), under=(.86, .72, .58),
                   lines=2, line_k=.40, edge=.50, light=(255, 240, 186))   # separate strands: fine lines, darker lock sides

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
    side = np.interp(az, [0, 60, 100, 140, 180], [.0120, .0240, .0280, .0270, .0260])
    top = .0170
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


def R(x, y, z):
    """A point placed round the elder's head, moved to hers (bigger skull; below z 1.45 unchanged)."""
    g = 1 + .13 * float(np.interp(z, [1.45, 1.52, 1.60], [0, .7, 1]))
    wide = 1 + float(np.interp(z, [1.0, 1.45, 1.53], [.05, .07, 0]))   # the hanging hair a little wider than her shoulders
    wide += .07 * math.exp(-((z - 1.535) / .045) ** 2) if z < 1.60 else 0          # round volume at the cheeks
    wide += .20 * math.exp(-((z - 1.17) / .11) ** 2)                                  # locks curl outwards at the shoulders
    return (x * g * wide, .008 + (y - .008) * g, float(Z(z)) if z > 1.608 else z)


def hair_pieces(h, lod):
    sc = h.sc

    def P_(s, *pts):
        q = [(p[0], p[1], float(Z(p[2])), p[3]) if p[0] == 'f' else p if p[0] == 's' else R(*p) for p in pts]
        return h.P_(s, *q)
    out = [cap(h, lod)]

    def C(P, w, th, col, s=1, tips=1, subs=(), **k):
        w, th = w * 1.22, th * 2.1                      # thick, rounded locks that overlap
        if lod == 'l':
            tips, w = 1, w * 1.04
        k.setdefault('freq', 1.0)
        if k.get('wave', 0) >= .015:                    # one big S-bend per long lock
            k['wave'], k['freq'] = k['wave'] * 1.7, k['freq'] * .75
        if col in (12, 13, 14, 16):                     # bangs curve and part over the forehead
            k['bow'] = .20
        out.append(h.clump(P, w, th, col, tips, side=s, lod=lod, **k))
        if lod == 'l': return
        # smaller locks laid over the big one: same root, drifting sideways / outwards, shorter, their own wave
        P = np.array(P, float)
        n = len(P)
        for side, back, cut, ws, dph, lift in subs:
            t = np.linspace(0, 1, n)[:, None] ** 1.3
            rad = P * (1, 1, 0) - (0, .010, 0)
            rad /= np.maximum(np.linalg.norm(rad, axis=1, keepdims=True), 1e-6)
            Q = P + t * (np.sign(P[:, :1] + 1e-9) * (side, 0, 0) + (0, back, 0) + rad * lift)
            Q = Q[:n - cut] if cut else Q
            kk = dict(k, wave=k.get('wave', 0) * .9, phase=k.get('phase', 0) + dph, under=False, line=.7, root=.3, peak=.35)
            kk.pop('split', None)
            out.append(h.clump(list(Q), w * ws, th * .55, col, 1, side=s, lod=lod, **kk))

    def wisp(P, col, s):
        """A thin stray strand leaving the mass (not on the phone set)."""
        if lod == 'h':
            out.append(h.clump(P_(s, *P), .0040, .0022, col, 1, side=s, lod=lod, root=.6, peak=.2, line=.9, freq=1.0))

    def s_(az, el, extra=0.0): return sc(az, el, volume(az, el) + extra)

    def top(x, y, off=.012): return on_top(h, x, y, off)

    # ---- bangs: thick, to the brows, big pointed locks crossing a little; the centre lock is longer, on her right
    C([top(-.003, -.012), top(-.005, -.046, .013)] + P_(1, ('f', -.005, 1.684, .013), ('f', -.007, 1.655, .013), ('f', -.009, 1.628, .011), ('f', -.011, 1.606, .008)),
      .011, .0080, 12, 1, root=.55, peak=.35, line=.9, bow=.10)
    for s in (1, -1):
        C([top(.011 * s, -.010), top(.016 * s, -.044, .013)] + P_(s, ('f', .019, 1.688, .013), ('f', .021, 1.664, .013), ('f', .017, 1.646, .010), ('f', .011, 1.637, .008)),
          .016, .0080, 13, s, root=.55, peak=.35, line=.9, bow=.10)
        C([top(.028 * s, -.006), top(.035 * s, -.040, .013)] + P_(s, ('f', .040, 1.686, .013), ('f', .043, 1.662, .013), ('f', .041, 1.645, .010), ('f', .036, 1.636, .008)),
          .017, .0080, 14, s, root=.55, peak=.35, line=.9, bow=.10)
        C([top(.044 * s, -.002), top(.053 * s, -.032, .012)] + P_(s, ('f', .057, 1.676, .012), ('f', .062, 1.654, .011), ('f', .062, 1.638, .009), ('f', .059, 1.628, .007)),
          .015, .0076, 16, s, root=.5, peak=.35, line=.9, bow=.10)
        # temple lock: frames the face down to the cheekbone, in front of the ear
        C(P_(s, ('s', 60, 64, .011), ('s', 66, 40, .013), (.080, -.044, 1.630), (.084, -.054, 1.605), (.082, -.062, 1.580)),
          .013, .0066, 15, s, root=.45, peak=.35, line=.85, bow=.10)
        # big front side lock: puffs wide at cheek and chin, S-curve over the shoulder down to the chest, tip flicks out
        C(P_(s, ('s', 72, 48, .012), ('s', 80, 24, .017), (.098, -.020, 1.600), (.124, -.034, 1.552), (.128, -.080, 1.500),
             (.118, -.118, 1.445), (.102, -.132, 1.380), (.112, -.136, 1.318), (.136, -.126, 1.270), (.156, -.112, 1.250)),
          .036, .0150, 8, s, wave=.016, freq=1.3, phase=.3, root=.5, peak=.22, line=.85, bow=.14,
          subs=((.010, -.006, 1, .42, .5, .006), (-.008, .004, 2, .36, -.4, .005)))
        # under it: more volume at the cheek, ends on the shoulder
        C(P_(s, ('s', 84, 46, .010), (.094, .002, 1.612), (.106, -.004, 1.582), (.118, -.012, 1.545), (.126, -.024, 1.505), (.126, -.040, 1.458), (.136, -.056, 1.414), (.152, -.058, 1.392)),
          .027, .0120, 17, s, under=True, root=.35, peak=.3, line=.6,
          subs=((.012, -.004, 1, .45, .3, .006),))
        # crown over the top towards the temple: the round top of the head
        C(P_(s, ('s', 14, 88, .012), ('s', 34, 76, .014), ('s', 48, 60, .015), ('s', 56, 46, .015), ('s', 60, 36, .013)),
          .034, .0110, 10, s, root=.5, peak=.5, line=.6, bow=.16)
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
          .036, .0125, 3, s, wave=.020, freq=1.8, phase=.2 if s > 0 else 1.0, root=.35, peak=.5, line=.85, tips=2, split=.82,
          subs=((.012, .006, 1, .40, .45, .007), (-.004, -.010, 2, .34, -.5, .006)))
        # back, outer
        C(P_(s, ('s', 120, 48, .006), ('s', 124, 6, .017), (.116, .084, 1.500), (.146, .104, 1.410), (.142, .118, 1.300),
             (.152, .108, 1.200), (.132, .098, 1.120), (.154, .088, 1.090)),
          .038, .0125, 4, s, wave=.018, freq=1.9, phase=.5, root=.35, peak=.55, line=.75, tips=2, split=.78,
          subs=((.012, .008, 1, .40, .25, .008),))
        # back, middle
        C(P_(s, ('s', 142, 62, .004), ('s', 144, 14, .015), (.086, .118, 1.510), (.108, .143, 1.420), (.100, .153, 1.310),
             (.116, .143, 1.200), (.098, .130, 1.110), (.118, .118, 1.062)),
          .040, .0130, 5, s, wave=.018, freq=1.8, phase=.9, under=True, root=.35, peak=.6, line=.7, tips=2, split=.8,
          subs=((.010, .010, 1, .40, .5, .009),))
        # back, inner
        C(P_(s, ('s', 162, 72, .004), ('s', 163, 22, .013), (.046, .134, 1.520), (.062, .160, 1.420), (.052, .170, 1.310),
             (.068, .167, 1.200), (.056, .152, 1.100), (.072, .137, 1.040)),
          .040, .0130, 7, s, wave=.018, freq=1.9, phase=1.3 if s > 0 else .6, root=.35, peak=.62, line=.7,
          subs=((.010, .012, 1, .40, .2, .009),))
        # stray strands: out of the cheek mass and the side fall
        wisp(((.118, -.030, 1.540), (.140, -.034, 1.515), (.156, -.026, 1.488), (.166, -.016, 1.470)), 9, s)
        wisp(((.140, .060, 1.420), (.166, .066, 1.392), (.182, .060, 1.362), (.190, .050, 1.340)), 9, s)
        wisp(((.150, .104, 1.300), (.176, .112, 1.270), (.188, .104, 1.238)), 9, s)
        # thin strands between the bang locks
        if lod == 'h':
            out.append(h.clump([top(.020 * s, -.020)] + P_(s, ('f', .028, 1.686, .015), ('f', .031, 1.662, .015), ('f', .027, 1.646, .012), ('f', .024, 1.638, .009)),
                               .0060, .0040, 13, 1, side=s, lod=lod, root=.5, peak=.3, line=.9))
        # nape: hides the neck behind the ear
        C(P_(s, ('s', 112, -4, .003), (.066, .076, 1.500), (.082, .092, 1.430), (.102, .102, 1.360), (.126, .097, 1.322)),
          .026, .0090, 21, s, wave=.003, under=True, root=.1, line=.6)
    # the crown's end falls down the middle of the back to the waist
    C([s_(180, 80), s_(180, 52), s_(180, 22), s_(180, -6)] + [A(*R(*p)) for p in ((.004, .126, 1.510), (-.012, .160, 1.420), (.012, .172, 1.310),
       (-.010, .172, 1.200), (.010, .157, 1.100), (-.004, .140, 1.030))],
      .046, .0140, 11, 1, wave=.015, freq=1.8, tips=2, split=.80, root=.4, peak=.62, line=.7,
      subs=((.014, .012, 1, .36, .2, .009), (-.014, .012, 1, .36, -.2, .009)))
    h.soften_lines(out)
    return out


def beard_pieces(h, lod):
    return []
