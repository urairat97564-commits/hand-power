"""The nine face shape keys as deformation fields: field(name)(V, tag) -> displacement, the same for every head piece."""
import numpy as np
import head

KEYS = ['blink', 'smile_eyes', 'angry', 'surprise', 'pain', 'mouth_A', 'mouth_O', 'mouth_smile', 'mouth_teeth']
ZM, MW = head.MOUTH_Z, head.MOUTH_W


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _lid_curves():
    U, L = head.lid(head.UPPER_C, 200), head.lid(head.LOWER_C, 200)
    return (U[:, 0], U[:, 1]), (L[:, 0], L[:, 1])


UC, LC = _lid_curves()


def lids(V, D, cu=0, cl=0, bow=0.0, du=0.0, dl=0.0, inner=0.0):
    """cu / cl: how far the upper / lower lid goes to the closing line; du / dl: plain up offsets (opening wider)."""
    x, y, z = V.T
    s = np.where(x >= 0, 1, -1)
    u, dz = np.abs(x) - head.EYE[0], z - head.EYE[2]
    a, b = head.EYE_IN, head.EYE_OUT
    zu, zl = np.interp(u, *UC), np.interp(u, *LC)
    wx = ss(a[0] - .011, a[0], u) * (1 - ss(b[0], b[0] + .011, u))
    t = np.clip((u - a[0]) / (b[0] - a[0]), 0, 1)
    zc = a[1] + (b[1] - a[1]) * t + bow * (1 - (2 * t - 1) ** 2)
    up = dz > (zu + zl) / 2
    f = np.where(up, 1 - ss(.0045, .016, dz - zu), 1 - ss(.0012, .012, zl - dz))
    k = cu + inner * (1 - t)
    move = np.where(up, (zc - zu - .00025) * k + du, (zc - zl) * cl + dl)
    move = move * f * wx * (y < -.045)
    c = head.C_EYE
    front = lambda zz: head.sphere_front(np.stack([np.abs(x), y, zz], 1), c, head.ER)
    moving = np.abs(move) > 1e-6
    D[:, 2] += move
    D[:, 1] += np.where(moving, np.clip(front(z + move) - front(z), -.006, .006), 0)


def brows(V, D, tag, inner=0.0, mid=0.0, outer=0.0):
    x, y, z = V.T
    ax = np.abs(x)
    d = (inner * np.exp(-((ax - .012) / .017) ** 2) + mid * np.exp(-((ax - .036) / .018) ** 2) + outer * np.exp(-((ax - .068) / .024) ** 2))
    if tag == 'brow': w = 1.0
    elif tag == 'skin': w = .6 * np.exp(-((z - 1.633) / .0085) ** 2) * (y < -.04)
    else: return
    D[:, 2] += d * w


def mouth(V, D, tag, open_=0.0, up=0.0, corner=0.0, wide=0.0, round_=0.0, ends=0.0, cheek=.45):
    x, y, z = V.T
    ax, sx = np.abs(x), np.sign(x)
    if tag in ('hair', 'eye', 'iris', 'static', 'brow', 'lid'): return
    if tag == 'teeth_up': return
    if tag == 'teeth_low':
        D[:, 2] -= open_ * .9
        return
    zz = np.maximum(z, 1.500) if tag == 'beard' else z
    zm = ZM + .0012 * (np.minimum(ax, MW) / MW) ** 2
    lip = np.clip(1 - (x / MW) ** 2, 0, 1) ** .7
    low = zz < zm
    spread = ss(.002, .020, zm - zz)
    jaw = lip * (1 - spread) + np.exp(-(x / .036) ** 2) * spread
    lift = lip * (1 - ss(.001, .012, zz - zm))
    gate = np.clip((-y - .015) / .035, 0, 1) * ss(1.462, 1.500, z) if tag == 'skin' else 1.0
    if tag == 'mous':                                   # follows the upper lip and the corners, not the jaw
        near = np.exp(-(ax / .040) ** 2)
        D[:, 2] += (up * 1.3 + open_ * .05) * near + corner * .8 * np.exp(-((ax - .028) / .024) ** 2)
        D[:, 2] += ends * ss(.018, .075, ax)
        D[:, 0] += sx * wide * np.exp(-((ax - .03) / .025) ** 2)
        D[:, 1] -= .0012 * (open_ > .004) * near
        return
    D[:, 2] += np.where(low, -open_ * jaw, up * lift) * gate
    c = np.exp(-(((ax - .021) / .012) ** 2 + ((zz - ZM) / .012) ** 2)) * gate
    D[:, 2] += corner * c
    D[:, 0] += sx * (abs(corner) * .5 + wide) * c
    if corner > 0:
        ch = np.exp(-(((ax - .045) / .017) ** 2 + ((z - 1.573) / .012) ** 2)) * (y < -.04)
        D[:, 2] += corner * cheek * ch
    if round_:
        r = np.exp(-((zz - ZM) / .016) ** 2 - (x / .030) ** 4) * gate
        D[:, 0] -= x * round_ * r
        D[:, 1] -= .0025 * round_ / .35 * r


SPEC = dict(
    blink=dict(lids=dict(cu=1, cl=1, bow=-.0022)),
    smile_eyes=dict(lids=dict(cu=1, cl=1, bow=.0060), brows=dict(mid=.0015, outer=.001), mouth=dict(corner=.0022)),
    angry=dict(lids=dict(cu=.12, inner=.42, cl=.12, bow=-.001), brows=dict(inner=-.0095, mid=-.0028, outer=.0025), mouth=dict(corner=-.0040)),
    surprise=dict(lids=dict(du=.0030, dl=-.0018), brows=dict(inner=.0110, mid=.0122, outer=.0090), mouth=dict(open_=.0060, up=.0008, round_=.15), iris=.10),
    pain=dict(lids=dict(cu=.93, cl=1, bow=.0015), brows=dict(inner=.0095, mid=-.0022, outer=-.0030), mouth=dict(open_=.0048, up=.0018, corner=-.0035, wide=.0015)),
    mouth_A=dict(mouth=dict(open_=.0125, up=.0012)),
    mouth_O=dict(mouth=dict(open_=.0090, up=.0018, round_=.35)),
    mouth_smile=dict(mouth=dict(corner=.0100, wide=.0018, open_=.0028, ends=.0080, cheek=.75), lids=dict(cl=.30)),
    mouth_teeth=dict(mouth=dict(open_=.0052, up=.0030, corner=.0022, wide=.0020)),
)


def field(name):
    spec = SPEC[name]

    def fn(V, tag):
        D = np.zeros_like(V)
        if tag == 'iris' and 'iris' in spec:
            c = V.mean(0)
            D[:, 0], D[:, 2] = (c[0] - V[:, 0]) * spec['iris'], (c[2] - V[:, 2]) * spec['iris']
        if tag in ('eye', 'iris', 'static', 'hair'): return D
        if 'lids' in spec and tag in ('skin', 'lid'): lids(V, D, **spec['lids'])
        if 'brows' in spec: brows(V, D, tag, **spec['brows'])
        if 'mouth' in spec: mouth(V, D, tag, **spec['mouth'])
        return D
    return fn
