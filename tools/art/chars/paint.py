"""Painted maps of the archmage head: face colour, face shadow threshold (sdf), eye atlas, hair."""
import numpy as np
import bpy
from scipy.ndimage import gaussian_filter
import head

SKIN = (243, 209, 184)


def lin(c): return tuple((v / 255) ** 2.2 for v in c)


def image(name, a, data=False, rgb=False):
    """uint8 / 0..1 array (h, w, 3|4), row 0 = bottom (v = 0)."""
    a = np.asarray(a, np.float32)
    if a.max() > 1.5: a = a / 255
    if a.ndim == 2: a = np.repeat(a[..., None], 3, 2)
    if a.shape[2] == 3: a = np.concatenate([a, np.ones((*a.shape[:2], 1), np.float32)], 2)
    old = bpy.data.images.get(name)
    if old: bpy.data.images.remove(old)
    i = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=not rgb)
    if data: i.colorspace_settings.name = 'Non-Color'
    i.alpha_mode = 'CHANNEL_PACKED'
    i.pixels.foreach_set(np.ascontiguousarray(a, np.float32).ravel())
    i.pack()
    return i


def mix(img, col, w):
    w = np.clip(w, 0, 1)[..., None]
    return img * (1 - w) + np.array(col, float) * w


def stroke(X, Z, pts, width, taper=True):
    """Coverage of a smooth tapered line through pts (metres)."""
    from scipy.interpolate import CubicSpline
    P = np.array(pts, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    C = CubicSpline(d, P, bc_type='natural')(np.linspace(0, d[-1], 240))
    best = np.zeros_like(X)
    px = X[0, 1] - X[0, 0]
    for i, (x, z) in enumerate(C):
        t = i / 239
        w = width * (np.sin(np.pi * (.08 + .84 * t)) ** .8 if taper else 1)
        r = np.hypot(X - x, Z - z)
        best = np.maximum(best, np.clip((w / 2 - r) / (px * 1.2) + .5, 0, 1))
    return best


def face_maps(n=1024, m=512):
    x0, z0, x1, z1 = head.FACE_BOX
    def grid(n):
        return np.meshgrid(x0 + (np.arange(n) + .5) / n * (x1 - x0), z0 + (np.arange(n) + .5) / n * (z1 - z0))
    X, Z = grid(n)
    A_ = np.abs(X)
    g = lambda cx, cz, sx, sz: np.exp(-(((A_ - cx) / sx) ** 2 + ((Z - cz) / sz) ** 2))
    c = np.ones((n, n, 3)) * SKIN
    c = mix(c, (236, 172, 152), .45 * g(.047, 1.578, .019, .009))                    # cheeks
    c = mix(c, (232, 168, 150), .40 * np.exp(-((X / .008) ** 2 + ((Z - 1.568) / .006) ** 2)))   # nose tip
    c = mix(c, (222, 168, 150), .55 * g(.037, 1.6205, .021, .0062))                  # hooded upper lid
    c = mix(c, (226, 176, 160), .35 * g(.040, 1.5905, .017, .0030))                  # under the eye
    c = mix(c, (222, 166, 148), .25 * g(.015, 1.611, .004, .006))                    # inner corner
    lip = np.exp(-(A_ / .0165) ** 4)
    c = mix(c, (204, 128, 116), .80 * lip * np.exp(-((Z - 1.5455) / .0030) ** 4))
    c = mix(c, (214, 140, 128), .72 * lip * np.exp(-((Z - 1.5385) / .0033) ** 4))
    c = mix(c, (255, 226, 205), .5 * np.exp(-((X / .006) ** 2 + ((Z - 1.5368) / .0014) ** 2)))
    c = mix(c, (132, 70, 66), stroke(X, Z, [(-.0205, 1.5437), (-.009, 1.5424), (0, 1.5427), (.009, 1.5424), (.0205, 1.5437)], .0013))
    line = (192, 130, 112)
    for s in (1, -1):
        S = lambda pts: [(s * a, b) for a, b in pts]
        c = mix(c, line, .85 * stroke(X, Z, S([(.0605, 1.6065), (.066, 1.6082), (.0712, 1.6115)]), .0010))      # crow's feet
        c = mix(c, line, .80 * stroke(X, Z, S([(.0605, 1.6008), (.066, 1.5988), (.0705, 1.5955)]), .0010))
        c = mix(c, line, .75 * stroke(X, Z, S([(.0135, 1.5700), (.0205, 1.5590), (.0270, 1.5470), (.0295, 1.5395)]), .0013))   # nasolabial
        c = mix(c, line, .50 * stroke(X, Z, S([(.0250, 1.5915), (.0400, 1.5875), (.0540, 1.5920)]), .0008))      # under-eye
        c = mix(c, line, .65 * stroke(X, Z, S([(.0045, 1.6235), (.0062, 1.6300), (.0058, 1.6380)]), .0009))      # frown line
    c = mix(c, line, .55 * stroke(X, Z, [(-.040, 1.6665), (-.020, 1.6690), (0, 1.6668), (.020, 1.6690), (.040, 1.6665)], .0011))  # brow line
    c = mix(c, (205, 140, 122), .7 * np.exp(-(((X - .0020) / .0036) ** 2 + ((Z - 1.5610) / .0011) ** 2)))   # under the nose
    c = mix(c, (255, 232, 214), .45 * np.exp(-((X / .0030) ** 2 + ((Z - 1.5720) / .0028) ** 2)))
    edge = np.clip(np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Z - z0, z1 - Z)) / .008, 0, 1)
    c = mix(np.ones((n, n, 3)) * SKIN, (0, 0, 0), 0 * X) * (1 - edge[..., None]) + c * edge[..., None]
    face = image('head3_face_color', c)

    # shadow threshold: the light azimuth (0 front .. 1 behind) up to which a texel stays lit, light from +X
    X, Z = grid(m)
    half = np.interp(Z, [1.49, 1.51, 1.53, 1.55, 1.58, 1.62, 1.66, 1.70, 1.73], [.012, .035, .055, .067, .077, .079, .080, .075, .060])
    d = np.clip(half - np.abs(X), 0, None)                              # distance inside the head outline
    far = np.interp(d, [0, .005, .013, .024, .040, .048, .056, .080], [.10, .22, .34, .40, .45, .47, .545, .56])
    near = np.interp(X, [0, .02, .045, .065, .085], [.52, .60, .72, .82, .92])
    T = np.where(X > 0, near, far)
    soft = lambda a, s=1.6: gaussian_filter(a.astype(float), s)

    def poly(P):
        P = np.array(P, float)
        inside = np.zeros(X.shape, bool)
        for (ax, az), (bx, bz) in zip(P, np.roll(P, -1, 0)):
            if az == bz: continue
            cond = ((az > Z) != (bz > Z)) & (X < (bx - ax) * (Z - az) / (bz - az) + ax)
            inside ^= cond
        return soft(inside)

    def lower(w, v): 
        nonlocal T
        T = T * (1 - w) + np.minimum(T, v) * w
    lower(poly([(-.0045, 1.584), (-.009, 1.5715), (-.0125, 1.5615), (-.007, 1.5585), (-.0045, 1.566)]), .15)   # nose side
    lower(poly([(-.007, 1.5625), (.0065, 1.5625), (.001, 1.5575), (-.009, 1.5575)]), .17)                                                  # under nose
    lower(poly([(-.056, 1.606), (-.092, 1.62), (-.092, 1.50), (-.016, 1.50), (-.020, 1.532), (-.033, 1.552), (-.047, 1.566), (-.058, 1.586)]), .30)   # cheek plane
    tri = poly([(-.031, 1.590), (-.050, 1.589), (-.043, 1.573), (-.036, 1.575)])
    T = T * (1 - tri) + np.maximum(T, .42) * tri
    lower(poly([(-.010, 1.5335), (.010, 1.5335), (0, 1.529)]), .20)
    T = gaussian_filter(T, 2.0)
    sdf = image('head3_face_sdf', np.clip(T, 0, 1), data=True)
    return face, sdf


def eye_atlas(n=512):
    a = np.zeros((n, n, 3))
    u, v = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n)

    def box(k):
        x0, y0, x1, y1 = head.ATLAS[k]
        m = (u >= x0) & (u < x1) & (v >= y0) & (v < y1)
        return m, (u[m] - x0) / (x1 - x0), (v[m] - y0) / (y1 - y0)
    flat = dict(ear=(214, 140, 122), lash=(44, 36, 52), mouth=(92, 36, 40), teeth=(236, 228, 220), tongue=(176, 88, 90), brow=(166, 110, 104))
    for k, c in flat.items():
        m, _, _ = box(k)
        a[m] = c
    m, p, q = box('sclera')
    c = np.ones((len(p), 3)) * (238, 236, 240)
    c = mix(c, (168, 166, 192), np.clip((q - .56) / .12, 0, 1))
    c = mix(c, (228, 196, 190), np.clip((np.abs(p - .5) - .30) / .14, 0, 1))
    a[m] = c
    m, p, q = box('iris')
    x, y = (p - .04) / .92 * 2 - 1, (q - .04) / .92 * 2 - 1
    r = np.hypot(x, y)
    px = 2.4 / (n * .5)
    cov = lambda d: np.clip(.5 - d / px, 0, 1)
    c = np.zeros((len(p), 3))
    for y0, col in ((-1.0, (170, 240, 244)), (-.45, (92, 190, 222)), (.05, (52, 118, 176)), (.55, (30, 62, 112)), (1.0, (18, 30, 66))):
        pass
    ys = [-1.0, -.45, .05, .55, 1.0]
    cs = np.array([(186, 244, 244), (104, 196, 224), (58, 122, 178), (30, 60, 110), (16, 28, 62)], float)
    for i in range(3):
        c[:, i] = np.interp(y, ys, cs[:, i])
    c = mix(c, (214, 255, 250), .8 * np.clip(1 - np.hypot(x / .62, (y + .60) / .30), 0, 1) * 1.6)     # bottom glow
    spokes = (np.cos(np.arctan2(y, x) * 28) > .55) & (r > .46) & (r < .78)
    c = mix(c, (150, 225, 240), .28 * spokes)
    c = mix(c, (20, 42, 84), cov(.80 - r) * .95)                                      # outer ring
    c = mix(c, (44, 92, 150), cov(np.abs(r - .76) - .025) * .6)
    ang = np.abs(x) ** .5 + np.abs(y - .02) ** .5                                      # four-point star
    c = mix(c, (168, 232, 244), cov((ang - .86) * .35) * .85)
    c = mix(c, (10, 16, 40), cov(np.hypot(x / .25, (y - .02) / .30) * .27 - .27))      # pupil
    c = mix(c, (14, 20, 46), np.clip((y - .30) / .45, 0, 1) * .65)                     # lid shade
    c = mix(c, (255, 255, 255), cov(np.hypot((x + .33) / 1.0, (y - .30) / 1.25) - .21))
    c = mix(c, (240, 252, 255), cov(np.hypot(x - .34, y + .36) - .10))
    a[m] = c
    return image('eyes3_color', a)


def raster_uv(pieces, n):
    """World position and normal of the surface at every atlas pixel (nan where nothing maps there)."""
    pos, nor = np.full((n, n, 3), np.nan), np.zeros((n, n, 3))
    for p in pieces:
        if p.uv is None: continue
        for f in p.F:
            a = p.uv[f] * n - .5
            lo, hi = np.floor(a.min(0)).astype(int) - 1, np.ceil(a.max(0)).astype(int) + 1
            lo, hi = np.clip(lo, 0, n - 1), np.clip(hi, 0, n - 1)
            x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
            d = (a[1, 1] - a[2, 1]) * (a[0, 0] - a[2, 0]) + (a[2, 0] - a[1, 0]) * (a[0, 1] - a[2, 1])
            if abs(d) < 1e-9: continue
            w0 = ((a[1, 1] - a[2, 1]) * (x - a[2, 0]) + (a[2, 0] - a[1, 0]) * (y - a[2, 1])) / d
            w1 = ((a[2, 1] - a[0, 1]) * (x - a[2, 0]) + (a[0, 0] - a[2, 0]) * (y - a[2, 1])) / d
            W = np.stack([w0, w1, 1 - w0 - w1], -1)
            m = (W > -.04).all(-1)
            pos[y[m], x[m]] = W[m] @ p.V[f]
            if p.N is not None: nor[y[m], x[m]] = W[m] @ p.N[f]
    return pos, nor


def hair_maps(clumps, pieces, n=1024, ncol=32):
    """Hair atlas (one column per lock): root / tip gradient and at most two soft tapering strands; one angel ring
    round the crown (and a weaker one on the back fall), cut into a pointed facet per lock; ilm at half size."""
    u, v = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n)
    c = np.ones((n, n, 3)) * (226, 229, 240)
    ilm = np.empty((n, n, 4)); ilm[:] = (.30, .50, .45, .75)
    rng = np.random.default_rng(7)
    w = n // ncol
    for k in range(ncol):
        sl = (slice(None), slice(k * w, (k + 1) * w))
        s = (u[sl] * ncol) % 1
        t = 1 - v[sl]
        info = clumps.get(k) or {}
        col = c[sl]
        if info.get('skin'):                              # cheek tufts: hair at the base, melting into the skin
            col = mix(col, SKIN, .6 * np.clip((t - .72) / .28, 0, 1))
            c[sl] = col
            continue
        col = mix(col, (186, 186, 216), np.clip((.20 - t) / .20, 0, 1) * .8)      # root
        col = mix(col, (204, 209, 234), np.clip((t - .66) / .34, 0, 1) * .80)     # tips
        for x0, lo, hi, wd in ((.32, .10, .66, .045), (.68, .38, .94, .036)):
            x0, lo = x0 + rng.uniform(-.08, .08), lo + rng.uniform(-.05, .08)
            env = np.clip(1 - ((t - (lo + hi) / 2) / ((hi - lo) / 2)) ** 2, 0, 1)
            d = np.abs(s - x0 - .05 * np.sin(t * 5 + k)) - wd * env
            col = mix(col, (176, 180, 212), np.clip(.5 - d * w / 3.0, 0, 1) * env * .7)
        g = ilm[sl][..., 1]
        g[:] = .50 - .12 * np.clip((.16 - t) / .16, 0, 1)
        if info.get('under'):
            col = col * np.array((.85, .84, .92))
            g[:] -= .05
        ilm[sl][..., 1] = g
        c[sl] = col
    pos, _ = raster_uv([p for p in pieces if p.mat[0] == 'hair' and getattr(p, 'col_id', 30) not in (22, 30, 31)], n)
    P = np.nan_to_num(pos, nan=0.0)
    ok = ~np.isnan(pos[..., 0])
    d = P - np.array((0, .008, 1.645))
    el = np.degrees(np.arctan2(d[..., 2], np.hypot(d[..., 0], d[..., 1])))
    s = np.clip(((u * ncol) % 1 - .03) / .94 * 2 - 1, -1, 1)
    shape = np.clip(1 - s * s, 0, 1) ** .8                # pointed at both sides of the lock
    main = np.clip(.5 + (5.0 * shape - np.abs(el - 50 - 2.5 * np.cos(np.pi * s))) / 1.4, 0, 1) * (P[..., 2] > 1.665) * .65
    back = np.clip(.5 + (.012 * shape ** 2 - np.abs(P[..., 2] - 1.462 - .012 * np.cos(np.pi * s))) / .0025, 0, 1) * (P[..., 1] > .11) * .22
    ring = np.where(ok, np.maximum(main, back), 0) * (shape > .03)
    ilm[..., 2] = np.where(ring > 0, .85, ilm[..., 2])
    small = ilm[..., :3].reshape(n // 2, 2, n // 2, 2, 3).mean((1, 3))
    # material id (its own map): hair 128, the clasp's gold 192 and gem 255 in two spare columns
    ids = np.full((n // 2, n // 2), 128 / 255)
    for k, idv, colr in ((23, 192, (234, 186, 93)), (24, 255, (96, 224, 236))):
        c[:, k * w:(k + 1) * w] = colr
        ids[:, k * w // 2:(k + 1) * w // 2] = idv / 255
    return (image('hair3_color', c, rgb=True), image('hair3_ring', ring, data=True, rgb=True), image('hair3_ilm', small, data=True, rgb=True),
            image('hair3_id', ids, data=True, rgb=True))


def head_ilm(skin_pieces, n=512):
    """ilm of face (front projection) and of the skin parts (cylinder map): G below .5 where a soft shadow belongs."""
    face = np.empty((n, n, 4)); face[:] = (.04, .50, .40, 0)
    X = -.092 + (np.arange(n) + .5) / n * .184
    Z = 1.492 + (np.arange(n) + .5) / n * .240
    X, Z = np.meshgrid(X, Z)
    for x0, z0, rx, rz, val in ((0, 1.5665, .0085, .0035, .36), (0, 1.5345, .017, .0045, .38), (0, 1.5135, .022, .007, .44)):   # under nose, under lip, chin crease
        k = np.clip(1.6 - np.hypot((X - x0) / rx, (Z - z0) / rz) * 1.6 + .2, 0, 1)
        face[..., 1] = np.minimum(face[..., 1], .5 + (val - .5) * k)
    skin = np.empty((n, n, 4)); skin[:] = (.04, .50, .40, 0)
    pos, _ = raster_uv(skin_pieces, n)
    P = np.nan_to_num(pos, nan=9.0)
    ear = (np.abs(P[..., 0]) > .074) & (P[..., 2] > 1.55) & (P[..., 2] < 1.64)
    bowl = np.clip(1.4 - np.hypot((P[..., 1] - .006) / .011, (P[..., 2] - 1.596) / .022), 0, 1)
    skin[..., 1] = np.where(ear, .5 - .14 * bowl, .5)
    skin[..., 1] = np.where((P[..., 2] < 1.50), .42, skin[..., 1])          # neck under the jaw
    skin = skin[..., :3].reshape(n // 2, 2, n // 2, 2, 3).mean((1, 3))
    # skin atlas: colour, and the id map (skin 0, the earring's gold 192 in the unused top corner)
    col = np.ones((64, 64, 3)) * SKIN
    col[60:, :4] = (234, 186, 93)
    ids = np.zeros((64, 64))
    ids[60:, :4] = 192 / 255
    return (image('head3_ilm', face[..., :3], data=True, rgb=True), image('head3_skin_ilm', skin, data=True, rgb=True),
            image('head3_skin_color', col, rgb=True), image('head3_skin_id', ids, data=True, rgb=True))
