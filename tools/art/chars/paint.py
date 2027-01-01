"""Painted maps of the archmage head: face colour, face shadow threshold (sdf), eye atlas, hair."""
import numpy as np
import bpy
from scipy.ndimage import gaussian_filter
import head

C = head.CF
SKIN = C.SKIN
PRE = f'head{C.N}'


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
    c = C.paint_face(c, X, Z, g, mix, stroke)
    edge = np.clip(np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Z - z0, z1 - Z)) / .008, 0, 1)
    c = mix(np.ones((n, n, 3)) * SKIN, (0, 0, 0), 0 * X) * (1 - edge[..., None]) + c * edge[..., None]
    face = image(f'{PRE}_face_color', c)

    # shadow threshold: the light azimuth (0 front .. 1 behind) up to which a texel stays lit, light from +X
    X, Z = grid(m)
    half = np.interp(Z, *C.SDF['half'])
    d = np.clip(half - np.abs(X), 0, None)                              # distance inside the head outline
    far = np.interp(d, [0, .005, .013, .024, .040, .048, .056, .080], [.10, .22, .34, .40, .45, .47, .545, .56])
    near = np.interp(X, *C.SDF['near'])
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
    for P, val in C.SDF['lower']:
        lower(poly(P), val)
    for P, val in C.SDF['lit']:
        w = poly(P)
        T = T * (1 - w) + np.maximum(T, val) * w
    lower(poly(C.SDF['under_lip'][0]), C.SDF['under_lip'][1])
    T = gaussian_filter(T, 2.0)
    sdf = image(f'{PRE}_face_sdf', np.clip(T, 0, 1), data=True)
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
    c = C.paint_iris(c, x, y, r, mix, cov)
    a[m] = c
    return image(f'eyes{C.N}_color', a)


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
    HC = dict(dict(base=(226, 229, 240), root=(186, 186, 216), tips=(204, 209, 234), strand=(176, 180, 212), under=(.85, .84, .92)),
              **getattr(C, 'HAIR_COLORS', {}))         # a character may set its own hair colours
    c = np.ones((n, n, 3)) * HC['base']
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
            col = mix(col, SKIN, .3 * np.clip((t - .75) / .25, 0, 1))
            c[sl] = col
            continue
        col = mix(col, HC['root'], np.clip((.20 - t) / .20, 0, 1) * .8)      # root
        col = mix(col, HC['tips'], np.clip((t - .66) / .34, 0, 1) * .80)     # tips
        for x0, lo, hi, wd in ((.32, .10, .66, .045), (.68, .38, .94, .036)):
            x0, lo = x0 + rng.uniform(-.08, .08), lo + rng.uniform(-.05, .08)
            env = np.clip(1 - ((t - (lo + hi) / 2) / ((hi - lo) / 2)) ** 2, 0, 1)
            d = np.abs(s - x0 - .05 * np.sin(t * 5 + k)) - wd * env
            col = mix(col, HC['strand'], np.clip(.5 - d * w / 3.0, 0, 1) * env * .7)
        for q in range(HC.get('lines', 0)):              # a character may ask for fine strand lines and darker lock sides
            x0 = (q + .5) / HC['lines'] + rng.uniform(-.05, .05)
            d = np.abs(s - x0 - .035 * np.sin(t * 6 + k + q * 1.7))
            col = mix(col, HC['strand'], np.clip(.5 - d * w / 1.4, 0, 1) * HC.get('line_k', .6) * np.clip(t / .12, 0, 1))
            if 'light' in HC:
                d = np.abs(s - x0 - .5 / HC['lines'] - .03 * np.sin(t * 5 + k + q))
                col = mix(col, HC['light'], np.clip(.5 - d * w / 1.2, 0, 1) * .45 * np.clip((t - .08) / .2, 0, 1) * np.clip((.9 - t) / .2, 0, 1))
        if HC.get('edge'):
            col = mix(col, HC['strand'], HC['edge'] * np.clip((np.abs(s - .5) * 2 - .70) / .30, 0, 1))
        g = ilm[sl][..., 1]
        g[:] = .50 - .12 * np.clip((.16 - t) / .16, 0, 1)
        if info.get('under'):
            col = col * np.array(HC['under'])
            g[:] -= .05
        ilm[sl][..., 1] = g
        c[sl] = col
    pos, _ = raster_uv([p for p in pieces if p.mat[0] == 'hair' and getattr(p, 'col_id', 30) not in (22, 30, 31)], n)
    P = np.nan_to_num(pos, nan=0.0)
    ok = ~np.isnan(pos[..., 0])
    d = P - np.array(C.HEAD_C)
    el = np.degrees(np.arctan2(d[..., 2], np.hypot(d[..., 0], d[..., 1])))
    s = np.clip(((u * ncol) % 1 - .03) / .94 * 2 - 1, -1, 1)
    shape = np.clip(1 - s * s, 0, 1) ** .8                # pointed at both sides of the lock
    main = np.clip(.5 + (5.0 * shape - np.abs(el - C.RING['el'] - 2.5 * np.cos(np.pi * s))) / 1.4, 0, 1) * (P[..., 2] > C.RING['z']) * .65
    back = np.clip(.5 + (.012 * shape ** 2 - np.abs(P[..., 2] - 1.462 - .012 * np.cos(np.pi * s))) / .0025, 0, 1) * (P[..., 1] > .11) * C.RING.get('back', .22)
    ring = np.where(ok, np.maximum(main, back), 0) * (shape > .03)
    ilm[..., 2] = np.where(ring > 0, .85, ilm[..., 2])
    small = ilm[..., :3].reshape(n // 2, 2, n // 2, 2, 3).mean((1, 3))
    # material id (its own map): hair 128, the clasp's gold 192 and gem 255 in two spare columns
    ids = np.full((n // 2, n // 2), 128 / 255)
    for k, idv, colr in ((23, 192, (234, 186, 93)), (24, 255, (96, 224, 236))):
        c[:, k * w:(k + 1) * w] = colr
        ids[:, k * w // 2:(k + 1) * w // 2] = idv / 255
    return (image(f'hair{C.N}_color', c, rgb=True), image(f'hair{C.N}_ring', ring, data=True, rgb=True), image(f'hair{C.N}_ilm', small, data=True, rgb=True),
            image(f'hair{C.N}_id', ids, data=True, rgb=True))


def head_ilm(skin_pieces, n=512):
    """ilm of face (front projection) and of the skin parts (cylinder map): G below .5 where a soft shadow belongs."""
    face = np.empty((n, n, 4)); face[:] = (.04, .50, .40, 0)
    X = -.092 + (np.arange(n) + .5) / n * .184
    Z = 1.492 + (np.arange(n) + .5) / n * .240
    X, Z = np.meshgrid(X, Z)
    for x0, z0, rx, rz, val in C.ILM_SHADOWS:                           # under nose, under lip, chin crease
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
    return (image(f'{PRE}_ilm', face[..., :3], data=True, rgb=True), image(f'{PRE}_skin_ilm', skin, data=True, rgb=True),
            image(f'{PRE}_skin_color', col, rgb=True), image(f'{PRE}_skin_id', ids, data=True, rgb=True))
