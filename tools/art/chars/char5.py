"""The "Elderly Witch" head (design sheet of four): character 3 version 2 (char3.py) with the sheet's older, sterner face:
thick bushy brows that dip towards the nose, painted lines (forehead, frown, crow's feet, under the eyes, beside the nose).
Same object names as character 3 (head3 ...), its own file: python build_head.py 5 save -> head3_witch.blend (used by elder.py)."""
import numpy as np
from rig import A
from char3 import *
import char3 as base

N = 3
BLEND = 'head3_witch.blend'
LINE = (190, 132, 120)


def paint_face(c, X, Z, g, mix, stroke):
    c = base.paint_face(c, X, Z, g, mix, stroke)
    for s in (1, -1):
        P = lambda pts: [(s * a, b) for a, b in pts]
        c = mix(c, LINE, .55 * stroke(X, Z, P([(.004, 1.6150), (.0058, 1.6230), (.0070, 1.6300)]), .0007))           # frown lines
        c = mix(c, LINE, .45 * stroke(X, Z, P([(.010, 1.6552), (.024, 1.6580), (.040, 1.6560)]), .0006))            # forehead
        c = mix(c, LINE, .35 * stroke(X, Z, P([(.006, 1.6650), (.022, 1.6680), (.036, 1.6662)]), .0006))
        for dz in (.006, 0, -.006):                                                                                 # crow's feet
            c = mix(c, LINE, .45 * stroke(X, Z, P([(.0600, 1.6090 + dz * .4), (.0680, 1.6090 + dz)]), .0005))
        c = mix(c, LINE, .45 * stroke(X, Z, P([(.018, 1.5955), (.031, 1.5915), (.045, 1.5935)]), .0006))             # under the eyes
        c = mix(c, LINE, .40 * stroke(X, Z, P([(.0140, 1.5720), (.0185, 1.5600), (.0230, 1.5480)]), .0007))          # beside the nose
        c = mix(c, (226, 170, 154), .25 * g(.046, 1.576, .010, .012))                                                # hollow cheeks
    return c


def brows(h, lod):
    """Thick, bushy white brows, low and dipping at the inner end (a stern look), a few hairs sticking out at the outer end."""
    out = []
    sf = lambda x, z, off: h.head.surf_xz(np.array([[x, z]]))[0] - A(0, off, 0)
    for s in (1, -1):
        P = [sf(.0095, 1.6205, .0016), sf(.022, 1.6262, .0032), sf(.036, 1.6300, .0040), sf(.051, 1.6310, .0044), sf(.066, 1.6282, .0046)]
        a = h.lock([p * A(s, 1, 1) for p in P], .0044, .0032, n=13 if lod == 'h' else 6, out=(.15 * s, -1, .3),
                   root_w=.7, peak=.35, taper=.75, mat='brow')
        a.tag = 'brow'
        out.append(a)
        if lod == 'h':                                      # tufts at the outer end
            for dz, dx in ((.0030, .004), (-.0010, .006)):
                Q = [sf(.058, 1.6300 + dz * .5, .0046), sf(.068, 1.6290 + dz, .0048), sf(.075 + dx * .2, 1.6262 + dz, .0050)]
                b = h.lock([p * A(s, 1, 1) for p in Q], .0018, .0014, n=6, out=(.15 * s, -1, .3), root_w=.6, peak=.3, taper=.9, mat='brow')
                b.tag = 'brow'
                out.append(b)
    return out
