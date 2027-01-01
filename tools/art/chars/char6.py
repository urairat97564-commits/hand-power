"""Character 6, the "Princess" (design sheet of four): DATA + hair, no beard.
Character 0's head and wavy hair made the princess's: pale golden hair to the hips (the hanging locks longer and fuller),
blue eyes, no hat (hair6, not the pressed set), a gold tiara on a blue hairband (built by princess.py).
Build: python build_head.py 6 save   then   python princess.py [OUT_DIR]."""
import numpy as np
from rig import A
from char0 import *
import char0 as base

N = 6
BLEND = 'head6.blend'
HAIR_COLORS = dict(base=(250, 224, 150), root=(222, 178, 98), tips=(252, 234, 172), strand=(202, 152, 82), under=(.88, .76, .62),
                   lines=2, line_k=.38, edge=.46, light=(255, 248, 210))


def paint_iris(c, x, y, r, mix, cov):
    """Blue with a violet touch: deep indigo ring, bright periwinkle lower half, big highlights."""
    ys = [-1.0, -.45, .05, .55, 1.0]
    cs = np.array([(206, 214, 255), (132, 146, 246), (84, 94, 220), (50, 54, 168), (30, 28, 112)], float)
    for i in range(3):
        c[:, i] = np.interp(y, ys, cs[:, i])
    inner = np.hypot(x, y + .08)
    c = mix(c, (150, 164, 252), cov(inner - .60) * .65)
    c = mix(c, (226, 232, 255), .9 * np.clip(1 - np.hypot(x / .55, (y + .50) / .28), 0, 1) * 1.8)
    c = mix(c, (30, 30, 104), cov(.82 - r))
    c = mix(c, (20, 18, 70), cov(np.hypot(x / .27, (y + .02) / .34) * .30 - .30))
    c = mix(c, (30, 30, 96), np.clip((y - .28) / .42, 0, 1) * .65)
    c = mix(c, (255, 255, 255), cov(np.hypot((x + .32) / 1.0, (y - .22) / 1.2) - .21))
    c = mix(c, (244, 246, 255), cov(np.hypot(x - .34, y + .36) - .10))
    return c


def long(x, y, z):
    """Her hair: everything hanging below z 1.50 one and a half times as long, and fuller towards the ends."""
    if z >= 1.50: return (x, y, z)
    d = 1.50 - z
    return (x * (1 + .85 * d), .008 + (y - .008) * (1 + .40 * d), 1.50 - d * 1.5)


_R0 = base.R


class _Fuller:
    """The hair module as character 0's hair sees it, but every lock wavier and a little wider (the sheet's big soft waves)."""
    def __init__(s, h): s._h = h

    def __getattr__(s, n): return getattr(s._h, n)

    def clump(s, P, w, th, col, tips=2, **k):
        if k.get('wave'):
            k['wave'] = k['wave'] * 1.9
            k['freq'] = k.get('freq', 1.6) * .8
        return s._h.clump(P, w * 1.12, th, col, tips, **k)


def hair_pieces(h, lod):
    base.R = lambda x, y, z: _R0(*long(x, y, z))
    try:
        out = base.hair_pieces(_Fuller(h), lod)
    finally:
        base.R = _R0
    return out


CHAIN_PTS = {k: tuple(long(*p) for p in v) if k.startswith('Hair') else v for k, v in base.CHAIN_PTS.items()}


def chains(C):
    for name, pts in CHAIN_PTS.items():
        names, parent, _, axis = C[name]
        C[name] = (names, parent, [A(*p) for p in pts], axis)
    return C
