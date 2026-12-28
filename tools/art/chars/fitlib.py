"""Garment geometry: parametric grids -> thick shells with metric UV charts, atlas layout, Blender objects."""
import math
import numpy as np
import bpy
from scipy.interpolate import PchipInterpolator, CubicSpline

A = lambda *v: np.array(v, float)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def curve(pts):
    """pts = [(x, value...)] -> monotone interpolator, clamped."""
    p = np.array(pts, float)
    f = PchipInterpolator(p[:, 0], p[:, 1:], axis=0)
    return lambda x: f(np.clip(x, p[0, 0], p[-1, 0]))


def periodic(pts):
    """pts = [(deg, value...)] over one turn -> smooth periodic function of degrees."""
    p = np.array(pts, float)
    x = np.append(p[:, 0], p[0, 0] + 360)
    f = CubicSpline(x, np.vstack([p[:, 1:], p[:1, 1:]]), bc_type='periodic')
    return lambda d: f((np.asarray(d) - p[0, 0]) % 360 + p[0, 0])


def samples(n, lo=(), hi=()):
    """0..1 parameter samples with extra edge rows: lo / hi = widths (fraction) from each end."""
    a, b = sum(lo), sum(hi)
    L = np.concatenate([[0], np.cumsum(lo)])[:-1] if len(lo) else []
    H = (1 - np.concatenate([[0], np.cumsum(hi)])[:-1])[::-1] if len(hi) else []
    return np.concatenate([L, np.linspace(a, 1 - b, n), H])


def _cum(P, axis):
    d = np.linalg.norm(np.diff(P, axis=axis), axis=-1)
    z = np.zeros_like(np.take(d, [0], axis=axis))
    return np.concatenate([z, np.cumsum(d, axis=axis)], axis=axis)


class Part:
    """Geometry being assembled. Face keys give the tint mask: main second gold leather gem sole dark.
    Every face corner has (chart, x, y) with x, y in 0..1 of the chart; every vertex has a skin tag."""

    def __init__(s, lo=False):
        s.lo = lo
        s.V, s.F, s.K, s.C, s.T, s.n = [], [], [], [], [], 0
        s.charts = {}
        s.tag = 'torso'

    def q(s, hi, lo):
        return lo if s.lo else hi

    def add(s, V, F, K, corners=None, tag=None):
        V = np.asarray(V, float).reshape(-1, 3)
        s.V.append(V)
        K = [K] * len(F) if isinstance(K, str) else list(K)
        s.K += K
        for n, f in enumerate(F):
            s.F.append(tuple(int(i) + s.n for i in f))
            if corners is None:
                sw = 'sw_' + K[n]
                if sw not in s.charts: s.charts[sw] = dict(W=.02, H=.02, style='swatch', key=K[n], res=1.0)
                s.C.append([(sw, .5, .5)] * len(f))
            else:
                s.C.append(corners[n])
        s.T += [tag or s.tag] * len(V)
        s.n += len(V)

    def shell(s, P, key, chart=None, style=None, lining='second', lin_style='lining', rim='gold', t=.004, closed=False,
              ref=None, inner=True, caps=(True, True), fields=None, res=1.0, lin_res=.35, sides=True, tag=None):
        """P[nv, nu, 3] outer surface (v: top -> hem). inner: True | False | fn(j) -> include lining row j."""
        P = np.asarray(P, float)
        nv, nu = P.shape[:2]
        du = np.roll(P, -1, 1) - np.roll(P, 1, 1) if closed else np.gradient(P, axis=1)
        dv = np.gradient(P, axis=0)
        N = unit(np.cross(du, dv))
        C = ref(P) if ref else np.concatenate([np.zeros((nv, nu, 2)), P[..., 2:]], -1)
        sign = 1 if ((N * (P - C)).sum(-1)).sum() > 0 else -1
        N = N * sign
        Q = P - N * t
        idx = np.arange(nv * nu).reshape(nv, nu)
        m = nu if closed else nu - 1
        fields = dict(fields or {})
        # metric chart data (closed grids get a wrap column)
        wrap = lambda a: np.concatenate([a, a[:, :1]], 1) if closed else a
        G = wrap(P)
        cu, cv = _cum(G, 1), _cum(G, 0)
        W, H = max(cu[:, -1].max(), 1e-4), max(cv[-1].max(), 1e-4)
        xs = cu[np.argmax(cu[:, -1])] / W
        ys = cv[:, np.argmax(cv[-1])] / H
        for a in (xs, ys):
            a[:] = np.maximum.accumulate(a + np.arange(len(a)) * 1e-7)
            a /= a[-1]
        info = dict(W=W, H=H, style=style or key, key=key, res=res, xs=xs, ys=ys,
                    f=dict(P=G, dh=cv[-1:] - cv, dt=cv, dl=cu, dr=cu[:, -1:] - cu, s=np.broadcast_to(cu[-1:], cu.shape),
                           stop=np.broadcast_to(cu[:1], cu.shape), v=np.broadcast_to(ys[:, None], cu.shape),
                           **{k: wrap(np.broadcast_to(a, (nv, nu))) for k, a in fields.items()}))
        name = chart or f'c{len(s.charts)}'
        s.charts.setdefault(name, info)
        lname = name + '~in'
        F, K, UV = [], [], []
        o = nv * nu

        def quad(ids, k, uv):
            for tri in ((0, 1, 2), (0, 2, 3)):      # fixed diagonal, so lining and outside never cross
                t_, u_ = [ids[q] for q in tri], [uv[q] for q in tri]
                if sign < 0: t_, u_ = t_[::-1], u_[::-1]
                F.append(tuple(t_)); K.append(k); UV.append(u_)

        def gold():
            sw = 'sw_' + rim
            if sw not in s.charts: s.charts[sw] = dict(W=.02, H=.02, style='swatch', key=rim, res=1.0)
            return [(sw, .5, .5)] * 4
        k_of = key if callable(key) else (lambda i, j: key)
        inc = inner if callable(inner) else (lambda j: inner)
        for j in range(nv - 1):
            for i in range(m):
                i2 = (i + 1) % nu
                a, b, c, d = idx[j, i], idx[j, i2], idx[j + 1, i2], idx[j + 1, i]
                uv = [(xs[i], ys[j]), (xs[i + 1], ys[j]), (xs[i + 1], ys[j + 1]), (xs[i], ys[j + 1])]
                k = k_of(i, j)
                if k is None: continue
                quad((a, b, c, d), k, [(name,) + q for q in uv])
                if inc(j):
                    if lname not in s.charts: s.charts[lname] = dict(info, style=lin_style, res=lin_res, key=lining)
                    quad((c + o, b + o, a + o, d + o), lining, [(lname,) + uv[q] for q in (2, 1, 0, 3)])
        if rim and not s.lo:
            for i in range(m):
                i2 = (i + 1) % nu
                if caps[0] and inc(0): quad((idx[0, i2], idx[0, i], idx[0, i] + o, idx[0, i2] + o), rim, gold())
                if caps[1] and inc(nv - 2): quad((idx[-1, i], idx[-1, i2], idx[-1, i2] + o, idx[-1, i] + o), rim, gold())
            if not closed and sides:
                for j in range(nv - 1):
                    if not inc(j): continue
                    quad((idx[j, 0], idx[j + 1, 0], idx[j + 1, 0] + o, idx[j, 0] + o), rim, gold())
                    quad((idx[j + 1, -1], idx[j, -1], idx[j, -1] + o, idx[j + 1, -1] + o), rim, gold())
        V = np.concatenate([P.reshape(-1, 3), Q.reshape(-1, 3)])
        used = np.unique(np.array([i for f in F for i in f]))
        rm = np.zeros(len(V), int); rm[used] = np.arange(len(used))
        s.add(V[used], [tuple(rm[list(f)]) for f in F], K, UV, tag)

    def tube(s, path, radii, n=6, key='gold', cap=True, closed_path=False, tag=None):
        path = np.asarray(path, float)
        m = len(path)
        r = np.broadcast_to(np.asarray(radii, float), (m,))
        T = unit(np.roll(path, -1, 0) - np.roll(path, 1, 0)) if closed_path else unit(np.gradient(path, axis=0))
        ref = A(0, 0, 1) if abs(T[0] @ A(0, 0, 1)) < .9 else A(1, 0, 0)
        U = []
        for t in T:
            ref = ref - t * (ref @ t)
            ref = ref / np.linalg.norm(ref)
            U.append(ref)
        U = np.array(U)
        W = np.cross(T, U)
        if s.lo: n = min(n, 3)
        a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        V = path[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W[:, None])
        F = []
        for j in range(m if closed_path else m - 1):
            j2 = (j + 1) % m
            for i in range(n):
                i2 = (i + 1) % n
                F.append((j * n + i, j * n + i2, j2 * n + i2, j2 * n + i))
        if cap and not closed_path:
            for i in range(1, n - 1):
                F.append((0, i + 1, i))
                F.append(((m - 1) * n, (m - 1) * n + i, (m - 1) * n + i + 1))
        s.add(V.reshape(-1, 3), F, key, tag=tag)

    def ball(s, c, axes, key, n=10, m=6, power=1.0, tag=None):
        c, X = np.asarray(c, float), np.asarray(axes, float)
        if np.linalg.det(X) < 0: X = X * A(-1, 1, 1)[:, None]
        sp = lambda v: np.sign(v) * np.abs(v) ** power
        if s.lo: n, m = min(n, 5), min(m, 3)
        V = []
        for j in range(1, m):
            e = -math.pi / 2 + math.pi * j / m
            for i in range(n):
                a = 2 * math.pi * i / n
                V.append(c + sp(math.cos(e)) * (sp(math.cos(a)) * X[0] + sp(math.sin(a)) * X[1]) + sp(math.sin(e)) * X[2])
        V += [c - X[2], c + X[2]]
        S, N = len(V) - 2, len(V) - 1
        F = []
        for j in range(m - 2):
            for i in range(n):
                i2 = (i + 1) % n
                F.append((j * n + i, j * n + i2, (j + 1) * n + i2, (j + 1) * n + i))
        for i in range(n):
            i2 = (i + 1) % n
            F.append((S, i2, i))
            F.append((N, (m - 2) * n + i, (m - 2) * n + i2))
        s.add(V, F, key, tag=tag)

    def star(s, c, ex, ez, n, k=1.0, gem=True, tag=None):
        """The set's ornament: four-point star in two tilted orbit rings (hat, belt buckle)."""
        for i in range(4):
            a = math.pi / 2 * i
            L = (.040, .066, .040, .044)[i] * k
            d = ex * math.cos(a) + ez * math.sin(a)
            s.tube([c, c + d * L * .3, c + d * L], [.010 * k, .0055 * k, .0005], 4, 'gold', tag=tag)
        for tl in (30, -30):
            t = math.radians(tl)
            e1, e2 = ex * math.cos(t) + ez * math.sin(t), -ex * math.sin(t) + ez * math.cos(t)
            s.tube([c + (e1 * .046 * math.cos(a) + e2 * .017 * math.sin(a)) * k - n * .006 * k * math.cos(a) ** 2
                    for a in np.linspace(0, 2 * math.pi, s.q(19, 9))[:-1]], .0030 * k, s.q(4, 3), 'gold', closed_path=True, tag=tag)
        s.ball(c + n * .004, np.array([ex * .012 * k, ez * .012 * k, n * .009 * k]), 'gem' if gem else 'gold', 8, 4, tag=tag)

    def verts(s):
        return np.concatenate(s.V)

    def build(s, name, mats, atlas):
        """-> Blender object with materials, 'Col' masks and 'UVMap' in the atlas."""
        V = s.verts()
        me = bpy.data.meshes.new(name)
        me.from_pydata(V.tolist(), [], s.F)
        me.shade_smooth()
        order = [mats['cloth'], mats['gem']]
        for m in order: me.materials.append(m)
        me.polygons.foreach_set('material_index', np.array([1 if k == 'gem' else 0 for k in s.K], 'i4'))
        col, uv = [], []
        for f, k, c in zip(s.F, s.K, s.C):
            col += [MASK[k]] * len(f)
            for ch, x, y in c:
                r = atlas[ch]
                uv.append((r[0] + x * r[2], r[1] + y * r[3]))
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        ca.data.foreach_set('color', np.array(col, 'f4').ravel())
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(uv, 'f4').ravel())
        me.set_sharp_from_angle(angle=math.radians(55))
        old = bpy.data.objects.get(name)
        if old: bpy.data.objects.remove(old)
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        return o


MASK = dict(main=(1, 0, 0, 1), second=(0, 1, 0, 1), lining=(0, 1, 0, 1), dark=(1, 0, 0, 1), gold=(0, 0, 0, .7), leather=(0, 0, 0, 1), gem=(0, 0, 0, .7), sole=(0, 0, 0, 1))


def layout(charts, size, pad=5):
    """Shelf-pack the charts into a size x size atlas at the highest texel density that fits.
    -> ({name: (u, v, w, h) in 0..1}, {name: pixel rect}, pixels per metre)."""
    def pack(ppm):
        R = {}
        it = []
        for n, c in charts.items():
            w, h = (8, 8) if c['style'] == 'swatch' else (max(8, int(c['W'] * ppm * c['res'])), max(8, int(c['H'] * ppm * c['res'])))
            it.append((n, w, h))
        sky = np.zeros(size, int)                        # skyline: lowest, then leftmost position
        for n, w, h in sorted(it, key=lambda t: (-t[2] * (t[1] > size // 8), -t[1] * t[2], t[0])):
            W, H = w + 2 * pad, h + 2 * pad
            if W > size: return None
            from scipy.ndimage import maximum_filter1d
            top = maximum_filter1d(sky, W, origin=-(W // 2), mode='constant', cval=size * 2)[:size - W + 1]
            x = int(np.argmin(top))
            y = int(top[x])
            if y + H > size: return None
            sky[x:x + W] = y + H
            R[n] = (x + pad, y + pad, w, h)
        return R
    lo, hi = 50.0, 4000.0
    for _ in range(24):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if pack(mid) else (lo, mid)
    px = pack(lo)
    return {n: tuple(np.array(r, float) / size) for n, r in px.items()}, px, lo


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)
