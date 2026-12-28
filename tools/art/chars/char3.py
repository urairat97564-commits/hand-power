"""Character 3, the elder archmage, version 2 (after the user's reference): DATA + his own hair / beard / brows / face paint.
The head tools (head, hair, paint, keys, build_head) read everything that is his from here; see NOTES.md "A new head"."""
import numpy as np
from rig import A

N = 3
BLEND = 'head3_v2.blend'                                # becomes head3.blend once approved

# ---------- head shape: control cage, left half, meridians front midline -> back midline, rows top -> neck ----------
POLE = (0, .008, 1.747)
CAGE = [
    # front midline (profile)
    [(0, -.042, 1.733), (0, -.068, 1.704), (0, -.079, 1.662), (0, -.0805, 1.628), (0, -.075, 1.607), (0, -.0765, 1.585), (0, -.0775, 1.563), (0, -.0755, 1.544), (0, -.076, 1.524), (0, -.0685, 1.512), (0, -.034, 1.519), (0, -.028, 1.470), (0, -.032, 1.405)],
    # through the eye
    [(.026, -.036, 1.732), (.039, -.058, 1.702), (.034, -.073, 1.662), (.031, -.0765, 1.630), (.030, -.070, 1.608), (.0305, -.0715, 1.586), (.0235, -.071, 1.563), (.0165, -.0705, 1.543), (.0105, -.071, 1.524), (.0085, -.065, 1.513), (.013, -.029, 1.521), (.023, -.020, 1.470), (.029, -.023, 1.405)],
    # outer eye / cheek
    [(.042, -.023, 1.730), (.058, -.036, 1.697), (.058, -.057, 1.660), (.056, -.0625, 1.629), (.054, -.059, 1.606), (.052, -.059, 1.585), (.0415, -.058, 1.563), (.030, -.057, 1.543), (.019, -.058, 1.525), (.0155, -.055, 1.516), (.020, -.020, 1.526), (.035, -.002, 1.470), (.040, -.004, 1.405)],
    # face side edge (cheekbone)
    [(.050, -.004, 1.729), (.067, -.008, 1.695), (.070, -.027, 1.658), (.068, -.035, 1.629), (.066, -.037, 1.606), (.065, -.036, 1.584), (.054, -.037, 1.562), (.041, -.038, 1.542), (.029, -.040, 1.527), (.024, -.038, 1.520), (.028, -.002, 1.531), (.040, .015, 1.470), (.045, .012, 1.405)],
    # ear line
    [(.052, .021, 1.728), (.071, .023, 1.696), (.074, .013, 1.657), (.0715, .010, 1.629), (.069, .010, 1.606), (.065, .007, 1.584), (.059, .002, 1.566), (.050, -.003, 1.549), (.040, -.004, 1.538), (.036, .000, 1.533), (.038, .018, 1.528), (.042, .030, 1.470), (.048, .029, 1.405)],
    # back side
    [(.038, .053, 1.727), (.057, .070, 1.696), (.061, .081, 1.655), (.059, .083, 1.628), (.055, .079, 1.605), (.048, .071, 1.584), (.040, .061, 1.566), (.033, .053, 1.553), (.030, .049, 1.541), (.030, .047, 1.534), (.029, .045, 1.528), (.030, .051, 1.470), (.035, .053, 1.405)],
    # back midline
    [(0, .066, 1.729), (0, .094, 1.699), (0, .106, 1.657), (0, .105, 1.628), (0, .099, 1.606), (0, .086, 1.584), (0, .071, 1.566), (0, .059, 1.553), (0, .055, 1.541), (0, .053, 1.534), (0, .052, 1.528), (0, .057, 1.470), (0, .060, 1.405)],
]
EYE = A(.0335, 0, 1.608)                                # eye middle (the rig's eye bone stays where it is)
ER = .045
EYE_PIVOT = (.037, -.0311, 1.605)                       # the rig's eye bone: the eyeball turns about it
MOUTH_Z, MOUTH_W = 1.5415, .0165
EYE_IN, EYE_OUT = (-.0160, -.0022), (.0172, .0030)      # outline corners (dx outward, dz)
UPPER_C = [EYE_IN, (-.0118, .0078), (.0078, .0100), EYE_OUT]
LOWER_C = [EYE_IN, (-.0075, -.0080), (.0100, -.0078), EYE_OUT]
IRIS = (-.0002, .0012, .0086, .0092)                    # centre offset, half width, half height
EAR = dict(dx=-.0115, size=.86, ring=False)
# upper lash: thickness along the lid (inner -> outer), outer tail beyond the corner
LASH = dict(th=[.0005, .0013, .0021, .0031, .0024], tail=((.0042, .0010), (.0036, .0010)), low=(.0001, .0004, .0002), crease=.0042)


def features(P, gauss):
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]
    front = np.clip((-y - .03) / .03, 0, 1)
    f = np.zeros_like(x)                                # + = forward (-Y)
    pz = np.interp(z, [1.5575, 1.5608, 1.5640, 1.5675, 1.572, 1.586, 1.601, 1.614], [0, .0022, .0078, .0108, .0098, .0060, .0030, 0])
    sx = np.interp(z, [1.56, 1.568, 1.58, 1.60], [.0045, .0045, .0034, .0034])
    f += pz * np.exp(-(x / sx) ** 1.5)                  # small sharp nose
    f += .0012 * gauss(x, z, .0062, 1.5645, .0032, .0028)
    f += .0010 * gauss(x, z, 0, 1.626, .028, .008) + .0008 * gauss(x, z, .033, 1.628, .020, .006)
    f -= .0020 * gauss(x, z, .030, 1.611, .014, .009)
    f += .0012 * gauss(x, z, .049, 1.585, .015, .011)
    lw = np.exp(-(x / .0130) ** 4)
    f += lw * (.0013 * np.exp(-((z - 1.5455) / .0027) ** 2) + .0014 * np.exp(-((z - 1.5370) / .0028) ** 2) - .0009 * np.exp(-((z - MOUTH_Z) / .0013) ** 2))
    f -= .0010 * gauss(x, z, 0, 1.530, .010, .004)
    f += .0010 * gauss(x, z, 0, 1.518, .009, .006)
    return f * front


# ---------- painted face ----------
SKIN = (245, 214, 190)


def paint_face(c, X, Z, g, mix, stroke):
    c = mix(c, (238, 178, 160), .34 * g(.041, 1.579, .016, .008))                    # cheeks
    c = mix(c, (234, 176, 160), .28 * np.exp(-((X / .006) ** 2 + ((Z - 1.566) / .005) ** 2)))
    c = mix(c, (214, 166, 158), .50 * g(.0335, 1.6185, .017, .0042))                 # upper lid
    c = mix(c, (228, 182, 166), .22 * g(.035, 1.5975, .013, .0022))
    c = mix(c, (224, 172, 154), .22 * g(.014, 1.612, .0035, .006))
    lip = np.exp(-(np.abs(X) / .0128) ** 4)
    c = mix(c, (208, 138, 128), .62 * lip * np.exp(-((Z - 1.5440) / .0026) ** 4))
    c = mix(c, (216, 148, 136), .52 * lip * np.exp(-((Z - 1.5385) / .0028) ** 4))
    c = mix(c, (146, 82, 78), stroke(X, Z, [(-.0165, 1.5424), (-.007, 1.5414), (0, 1.5417), (.007, 1.5414), (.0165, 1.5424)], .0010))
    c = mix(c, (208, 146, 128), .65 * np.exp(-(((X - .0016) / .0028) ** 2 + ((Z - 1.5596) / .0009) ** 2)))   # under the nose
    c = mix(c, (255, 234, 218), .40 * np.exp(-((X / .0024) ** 2 + ((Z - 1.5690) / .0024) ** 2)))
    for s in (1, -1):                                    # one soft fold line over each eye, nothing else
        c = mix(c, (200, 146, 134), .40 * stroke(X, Z, [(s * a, b) for a, b in ((.019, 1.6212), (.033, 1.6236), (.048, 1.6215))], .0007))
    return c


# face shadow threshold (light azimuth 0 front .. 1 behind up to which a texel stays lit, light from +X)
SDF = dict(
    half=([1.50, 1.512, 1.525, 1.545, 1.57, 1.61, 1.65, 1.69, 1.72], [.008, .020, .034, .048, .063, .067, .068, .062, .048]),
    near=([0, .018, .038, .055, .072], [.52, .60, .72, .82, .92]),
    lower=[([(-.0035, 1.584), (-.007, 1.572), (-.0095, 1.5625), (-.0055, 1.5595), (-.0035, 1.567)], .15),    # nose side
           ([(-.0055, 1.5612), (.0048, 1.5612), (.0008, 1.5572), (-.007, 1.5572)], .17),                     # under the nose
           ([(-.047, 1.606), (-.080, 1.62), (-.080, 1.505), (-.008, 1.505), (-.012, 1.530), (-.025, 1.548), (-.040, 1.566), (-.050, 1.588)], .30)],
    lit=[([(-.027, 1.591), (-.044, 1.590), (-.037, 1.575), (-.031, 1.577)], .42)],                           # the cheek triangle
    under_lip=([(-.007, 1.534), (.007, 1.534), (0, 1.530)], .20))
ILM_SHADOWS = ((0, 1.5665, .0065, .0030, .36), (0, 1.5348, .012, .0038, .38), (0, 1.5160, .012, .006, .44))


def paint_iris(c, x, y, r, mix, cov):
    """Two clear layers: deep outer ring, bright inner disc, big highlights."""
    ys = [-1.0, -.45, .05, .55, 1.0]
    cs = np.array([(150, 214, 246), (86, 160, 224), (46, 100, 182), (28, 56, 122), (18, 32, 78)], float)
    for i in range(3):
        c[:, i] = np.interp(y, ys, cs[:, i])
    inner = np.hypot(x, y + .08)
    c = mix(c, (112, 190, 244), cov(inner - .60) * .75)
    c = mix(c, (196, 240, 255), .9 * np.clip(1 - np.hypot(x / .55, (y + .50) / .28), 0, 1) * 1.8)
    c = mix(c, (20, 40, 92), cov(.82 - r))                                            # outer ring
    c = mix(c, (12, 22, 56), cov(np.hypot(x / .27, (y + .02) / .34) * .30 - .30))     # pupil
    c = mix(c, (16, 24, 60), np.clip((y - .28) / .42, 0, 1) * .72)                    # lid shade
    c = mix(c, (255, 255, 255), cov(np.hypot((x + .32) / 1.0, (y - .22) / 1.2) - .19))
    c = mix(c, (236, 250, 255), cov(np.hypot(x - .34, y + .36) - .09))
    return c


# ---------- brows: straight, slim, tapering ----------
def brows(h, lod):
    out = []
    sf = lambda x, z, off: h.head.surf_xz(np.array([[x, z]]))[0] - A(0, off, 0)
    for s in (1, -1):
        P = [sf(.0115, 1.6262, .0012), sf(.024, 1.6296, .0026), sf(.038, 1.6312, .0030), sf(.052, 1.6306, .0034), sf(.0625, 1.6275, .0036)]
        a = h.lock([p * A(s, 1, 1) for p in P], .0026, .0018, n=11 if lod == 'h' else 6, out=(.15 * s, -1, .2),
                   root_w=.5, peak=.3, taper=.9, mat='brow')
        a.tag = 'brow'
        out.append(a)
    return out


# ---------- hair: loose to the waist, parted on his left, two long front locks, ends flicking outwards ----------
HAIRLINE = ([0, .012, .028, .042, .053, .062, .068], [1.692, 1.695, 1.700, 1.694, 1.680, 1.660, 1.640])
HEAD_C = (0, .008, 1.638)
CROWN = (0, 1, 2, 10, 11)                               # these get the rounder section
CHAINS_OF = {8: 'Hair1', 9: 'Hair2', 1: ('Hair3', 'Hair4'), 2: ('Hair3', 'Hair4'), 3: ('Hair3', 'Hair4'), 21: ('Hair3', 'Hair4'),
             0: ('Hair5', 'Hair6'), 5: ('Hair5', 'Hair6'), 7: ('Hair5', 'Hair6'), 10: ('Hair5', 'Hair6'), 11: ('Hair5', 'Hair6')}
RING = dict(z=1.658, el=50, back=0.0)
PART = .030                                             # x of the parting line (his left)
HAT = dict(z=1.686, tilt=9, ax=.0905, ay=.105)          # inner band of hat1 version 2

# physics chains of version 2 (same names and counts): Hair1/2 front locks to the chest, Hair3..6 to the waist, Beard to z 1.12
CHAIN_PTS = dict(
    Hair1=((.080, -.050, 1.565), (.088, -.085, 1.445), (.086, -.128, 1.335), (.120, -.130, 1.220)),
    Hair2=((-.080, -.050, 1.565), (-.088, -.085, 1.445), (-.086, -.128, 1.335), (-.120, -.130, 1.220)),
    Hair3=((.095, .030, 1.565), (.132, .048, 1.425), (.146, .085, 1.280), (.165, .100, 1.130)),
    Hair4=((-.095, .030, 1.565), (-.132, .048, 1.425), (-.146, .085, 1.280), (-.165, .100, 1.130)),
    Hair5=((.045, .128, 1.560), (.062, .160, 1.390), (.070, .178, 1.210), (.080, .184, 1.030)),
    Hair6=((-.045, .128, 1.560), (-.062, .160, 1.390), (-.070, .178, 1.210), (-.080, .184, 1.030)),
    Beard=((0, -.100, 1.500), (0, -.128, 1.385), (0, -.137, 1.255), (0, -.134, 1.120)))


def chains(C):
    """Put the version 2 hair / beard points into a chain dict (rig.chains(J) or any that contains it). Returns it."""
    for name, pts in CHAIN_PTS.items():
        names, parent, _, axis = C[name]
        C[name] = (names, parent, [A(*p) for p in pts], axis)
    return C


def volume(az, el):
    """Height of the hair above the skull: thin at the top, roundest at the upper back."""
    az = abs((az + 180) % 360 - 180)
    side = np.interp(az, [0, 60, 100, 140, 180], [.0060, .0110, .0125, .0155, .0170])
    top = .0075
    k = np.clip((el - 45) / 40, 0, 1)
    return float(side * (1 - k) + top * k)


def cap(h, lod):
    """One closed shell of hair over the whole skull: no daylight anywhere under the locks."""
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
            P.append(h.sc(a, el, max((volume(a, el) - .0022) * edge, .0016 if lod == 'h' else .0075 * min(1, edge * 1.5))))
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


def parting(h, lod):
    """The parting: a shadowed line on the cap, from the forehead to the crown, between the clump roots."""
    n = 11 if lod == 'h' else 6
    y = np.linspace(-.064, .034, n)
    w = .0022 * np.sin(np.linspace(.2, .93, n) * np.pi)
    lift = .0064 if lod == 'h' else .0105
    P = np.array([on_top(h, PART + s * wi, yi, lift) for yi, wi in zip(y, w) for s in (-1, 1)])
    F = h.grid_faces(n, 2)
    if (np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]) * (P[F].mean(1) - h.H)).sum() < 0: F = F[:, ::-1]
    uv = np.tile(((30 + .5) / h.NCOL, .995), (len(P), 1))
    q = h.Piece(P, F, uv, 'hair', (0, 0, 1, 0), 'Head', np.tile((-.95, .1, .3), (len(P), 1)))
    q.col_id, q.tag = 30, 'hair'
    return q


def on_top(h, x, y, off):
    """Point `off` above the skull, straight above (x, y)."""
    hit = h.TREE.ray_cast(h.Vector((x, y, 2.0)), h.Vector((0, 0, -1)))
    p = np.array(hit[0])
    d = p - h.H
    return p + d / np.linalg.norm(d) * off


def hair_pieces(h, lod):
    sc, P_ = h.sc, h.P_
    out = [cap(h, lod)]

    def C(P, w, th, col, s=1, tips=1, **k):
        if lod == 'l':
            tips, w = 1, w * 1.04
        k.setdefault('freq', 1.0)
        out.append(h.clump(P, w, th, col, tips, side=s, lod=lod, **k))

    def s_(az, el, extra=0.0): return sc(az, el, volume(az, el) + extra)

    def part(y, dx, extra=0.0): return on_top(h, PART + dx, y, .0065 + extra)
    # ---- his right (the big side): three clumps from the parting; the first one is the long front lock
    C([part(-.046, -.012, -.007)] + P_(1, ('f', -.022, 1.691, .0095), ('f', -.038, 1.678, .011), ('f', -.058, 1.660, .012), ('f', -.069, 1.620, .012))
      + [(-.085, -.038, 1.555), (-.088, -.062, 1.480), (-.092, -.108, 1.405), (-.082, -.132, 1.320), (-.092, -.135, 1.245), (-.124, -.128, 1.215)],
      .023, .0095, 9, -1, wave=.003, root=.35, peak=.2, line=.9, bow=.12)
    C([part(-.024, -.012, -.007), s_(-8, 74), s_(-52, 57), s_(-72, 36), s_(-86, 12), (-.100, .006, 1.555), (-.128, .022, 1.430),
       (-.142, .014, 1.345), (-.176, -.002, 1.300)],
      .038, .0105, 1, -1, wave=.005, root=.45, peak=.42, line=.75)
    C([part(.010, -.012, -.007), s_(-70, 78), s_(-108, 55), s_(-134, 32), s_(-148, 8), s_(-152, -16), (-.056, .128, 1.480),
       (-.096, .150, 1.385), (-.092, .160, 1.290), (-.104, .162, 1.215), (-.142, .158, 1.180)],
      .040, .0105, 0, -1, wave=.006, root=.45, peak=.55, line=.6)
    # ---- his left (the small side)
    C([part(-.046, .012, -.007)] + P_(1, ('f', .044, 1.688, .009), ('f', .062, 1.664, .011), ('f', .071, 1.622, .011))
      + [(.085, -.038, 1.555), (.088, -.062, 1.480), (.092, -.108, 1.405), (.082, -.132, 1.320), (.092, -.135, 1.245), (.124, -.128, 1.215)],
      .021, .0095, 8, 1, wave=.003, root=.35, peak=.2, line=.9, bow=.12)
    C([part(-.024, .012, -.007), s_(60, 58),  s_(72, 39), s_(86, 12), (.100, .008, 1.555), (.126, .024, 1.430),
       (.140, .016, 1.345), (.174, .000, 1.300)],
      .035, .0105, 2, 1, wave=.005, root=.45, peak=.42, line=.75)
    C([part(.012, .012, -.007), s_(92, 64), s_(122, 46), s_(140, 22), s_(152, -12), (.058, .130, 1.480),
       (.098, .148, 1.390), (.096, .160, 1.295), (.108, .164, 1.220), (.146, .156, 1.188)],
      .038, .0105, 10, 1, wave=.006, root=.45, peak=.55, line=.6)
    # ---- the crown's end falls down the middle of the back, to the waist
    C([part(.034, 0, -.007), s_(165, 74), s_(180, 48), s_(180, 20), s_(180, -8), (.006, .130, 1.500),
       (-.014, .166, 1.400), (.012, .178, 1.300), (-.012, .184, 1.200), (.008, .182, 1.110), (-.012, .176, 1.015)],
      .050, .013, 11, 1, wave=.006, tips=2, split=.76, root=.4, peak=.62, line=.7)
    for s in (1, -1):
        # behind the ears, long side fall with a flick
        C(P_(s, ('s', 96, 30, .006), ('s', 112, 8, .016), ('s', 114, -12, .022), (.108, .070, 1.470), (.136, .088, 1.375),
             (.142, .104, 1.280), (.128, .116, 1.190), (.166, .108, 1.135)),
          .038, .013, 3, s, wave=.008, phase=.2 if s > 0 else 1.0, root=.3, peak=.55, line=.85, tips=2, split=.74)
        # nape side: hides the neck behind the ear
        C(P_(s, ('s', 94, 14, .001), (.068, .016, 1.545), (.072, .020, 1.485), (.082, .030, 1.420), (.104, .040, 1.345), (.138, .038, 1.305)),
          .024, .009, 21, s, wave=.003, under=True, root=.1, line=.6)
        # the two outer waves of the back, growing out from under the crown
        C(P_(s, ('s', 136, 16, .002), ('s', 146, -8, .010), (.056, .114, 1.475), (.080, .138, 1.385), (.070, .150, 1.285),
             (.086, .156, 1.180), (.082, .158, 1.105), (.112, .160, 1.070)),
          .046, .012, 5, s, wave=.008, phase=.3, under=True, root=.35, peak=.6, line=.6)
        C(P_(s, ('s', 156, 24, .004), ('s', 158, -4, .016), (.046, .140, 1.490), (.050, .160, 1.390), (.074, .174, 1.285),
             (.062, .181, 1.180), (.052, .178, 1.105), (.086, .186, 1.055)),
          .040, .013, 7, s, wave=.007, phase=.4 if s > 0 else 1.3, out=(0, 1, 0), root=.35, peak=.62, tips=2, split=.76, line=.7)
    h.soften_lines(out)
    out.append(parting(h, lod))
    return out


# ---------- beard and moustache: smooth, long, slim, pointed; grows from the sideburns along the jaw ----------
def moustache(h, lod):
    """One flowing form: the two halves meet softly under the nose, sweep out past the mouth corners into the beard."""
    half = h.P_(1, ('f', 0, 1.5537, .0036), ('f', .0080, 1.5550, .0054), ('f', .0180, 1.5510, .0058), ('f', .0272, 1.5402, .0054),
                (.0405, -.0815, 1.512), (.0455, -.101, 1.474), (.0405, -.121, 1.428), (.028, -.133, 1.378))
    pts = [p * A(-1, 1, 1) for p in half[:0:-1]] + half
    n = 57 if lod == 'h' else 25
    from scipy.ndimage import gaussian_filter1d
    C = gaussian_filter1d(h.spline(pts, 601), 7, axis=0, mode='nearest')
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    q = np.linspace(-1, 1, n)
    q = np.sign(q) * np.abs(q) ** .9
    C = np.stack([np.interp((q + 1) / 2 * d[-1], d, C[:, k]) for k in range(3)], 1)
    t = np.abs(q)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    o = np.tile((0, -1, .25), (n, 1)).astype(float)
    o -= T * (o * T).sum(1, keepdims=True)
    o /= np.linalg.norm(o, axis=1, keepdims=True)
    side = np.cross(T, o)                                # his right -> left: side points down
    w = np.interp(t, [0, .10, .26, .50, .75, .92, 1], [.0056, .0080, .0092, .0078, .0052, .0028, 0])
    th = np.interp(t, [0, .2, .6, 1], [.0030, .0050, .0038, 0])
    sec = ((-1, 0), (-.4, .85), (.45, .85), (1, 0), (0, -.35))
    V, uv, tt = [], [], []
    for i in range(1, n - 1):
        for u, k in sec:
            V.append(C[i] + side[i] * u * w[i] + o[i] * k * th[i])
            uv.append(((19 + .03 + .94 * (u + 1) / 2) / h.NCOL, 1 - .995 * t[i])); tt.append(t[i])
    V += [C[0], C[-1]]
    uv += [((19 + .5) / h.NCOL, .005)] * 2
    tt += [1, 1]
    V, tt, m = np.array(V), np.array(tt), len(sec)
    F = h.grid_faces(n - 2, m, loop=True).tolist()
    a, b, last = len(V) - 2, len(V) - 1, (n - 3) * m
    for j in range(m):
        F += [(a, (j + 1) % m, j), (b, last + j, last + (j + 1) % m)]
    F = np.array(F)
    vol = np.einsum('ij,ij->i', V[F[:, 0]] - C[n // 2], np.cross(V[F[:, 1]] - C[n // 2], V[F[:, 2]] - C[n // 2]))
    if np.einsum('ij,j->', np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * (np.array([u[1] for u in sec])[:, None].mean()), np.zeros(3)) != 0: pass
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    mid = V[F].mean(1)
    ci = np.argmin(((mid[:, None] - C[None]) ** 2).sum(2), 1)
    if (fn * (mid - C[ci])).sum() < 0: F = F[:, ::-1]
    col = np.tile((0, 0, 1, .9), (len(V), 1)).astype(float)
    col[:, 3] *= np.clip(1 - (tt - .55) / .45 * .7, .3, 1)
    p = h.Piece(V, F, np.array(uv), 'hair', col, 'Head', h.normals(V, F))
    p.along, p.spine, p.col_id, p.tag = tt, h.spline(half, 240), 19, 'mous'
    h.CLUMPS[19] = dict(under=False)
    return p


def beard_base(h, lod):
    sf = lambda x, z, off: h.head.surf_xz(np.array([[x, z]]))[0] - A(0, off, 0)
    top = [sf(0, 1.5318, .0024), sf(.012, 1.5322, .0024), sf(.022, 1.5356, .0024), sf(.032, 1.5435, .0024), sf(.0420, 1.5565, .0022),
           sf(.0505, 1.5730, .0018), sf(.0585, 1.5960, .0008)]
    low = [
        [(0, -.094, 1.490), (0, -.116, 1.42), (0, -.124, 1.34), (0, -.126, 1.25)],
        [(.010, -.093, 1.490), (.016, -.114, 1.42), (.014, -.122, 1.34), (.006, -.125, 1.255)],
        [(.020, -.088, 1.491), (.029, -.108, 1.425), (.024, -.117, 1.35), (.011, -.122, 1.265)],
        [(.030, -.078, 1.494), (.040, -.096, 1.432), (.033, -.108, 1.36), (.016, -.117, 1.285)],
        [(.040, -.062, 1.503), (.048, -.079, 1.445), (.040, -.096, 1.375), (.020, -.111, 1.305)],
        [(.049, -.044, 1.520), (.052, -.062, 1.465), (.044, -.080, 1.395), (.023, -.100, 1.325)],
        [(.056, -.024, 1.555), (.054, -.040, 1.500), (.045, -.060, 1.430), (.026, -.088, 1.350)],
    ]
    return h.beard_shell(top, low, lod)


def beard_pieces(h, lod):
    out = beard_base(h, lod)
    for p in out: p.col_id = 31
    locks = []
    P_ = h.P_

    def C(P, w, th, col, s=1, **k):
        if lod == 'l':
            w = w * 1.06
        k.setdefault('tips', 1)
        k.setdefault('freq', 1.0)
        p = h.clump(P, w, th, col, side=s, lod=lod, seg=.030, **k)
        out.append(p); locks.append(p)
    fr = (0, -1, .10)
    C(P_(1, ('f', 0, 1.519, -.004), (0, -.100, 1.474), (.007, -.130, 1.395), (-.008, -.138, 1.300), (.007, -.138, 1.205), (-.001, -.134, 1.095)),
      .031, .020, 14, out=fr, root=.5, peak=.34, line=.7, wave=.002)
    for s in (1, -1):
        C(P_(s, ('f', .013, 1.520, -.004), (.022, -.095, 1.474), (.033, -.120, 1.395), (.022, -.128, 1.310), (.022, -.131, 1.230), (.006, -.134, 1.150)),
          .026, .016, 15, s, out=fr, root=.45, peak=.34, line=.6, wave=.003)
        C(P_(s, ('f', .027, 1.530, -.004), (.042, -.088, 1.476), (.049, -.110, 1.405), (.035, -.118, 1.335), (.034, -.123, 1.270), (.018, -.126, 1.205)),
          .023, .014, 16, s, out=(.3 * s, -1, .1), root=.45, peak=.34, line=.8, wave=.003)
        # from the sideburn along the jaw, melting into the sides of the beard
        C(P_(s, ('f', .0645, 1.628, .0006), ('f', .0600, 1.598, .0030), ('f', .0525, 1.574, .0042), ('f', .044, 1.558, .0050),
             (.045, -.072, 1.500), (.050, -.090, 1.440), (.041, -.102, 1.380), (.030, -.110, 1.315)),
          .0105, .0070, 18, s, out=(1 * s, -.7, 0), root=.35, peak=.4, line=.6)
    h.soften_lines(locks)
    for x0, x1, z1, w in ((0, 0, 1.462, .0105), (.010, .022, 1.478, .0085), (-.010, -.022, 1.478, .0085)):   # soft tufts under the lip
        out.append(h.clump(P_(1, ('f', x0, 1.5306, -.0004), ('f', x0 * 1.2, 1.518, .0052), (x1 * .8, -.101, 1.495), (x1, -.116, z1)),
                           w, .0050, 22, 1, lod=lod, out=(0, -1, .2), root=.8, peak=.35, bow=.05, line=.18, seg=.02))
    out.append(moustache(h, lod))
    for p in out:
        p.tag = 'mous' if getattr(p, 'col_id', 0) == 19 else 'beard'
    return out
