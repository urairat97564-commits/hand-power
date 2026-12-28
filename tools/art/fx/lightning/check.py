# ตรวจ lightning.blend: python check.py
import sys, os
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import models as M
from fxkit import check
B = {n: f().budget for n, f in M.ALL.items()}
check(HD + '/lightning.blend', B)
# วงไจโรของกรงพลาสมา: แต่ละชั้นอยู่คนละเปลือกทรงกลมรอบจุดกำเนิด → หมุนรอบแกนใดก็ได้โดยไม่ชน
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
def shell(name):
    o = bpy.data.objects[name]; V = [o.location + v.co for v in o.data.vertices]; T = BVHTree.FromPolygons(V, [list(p.vertices) for p in o.data.polygons])
    return T.find_nearest((0, 0, 0))[3], max(v.length for v in V)
for l in 'hl':
    S = [(n, *shell(n + '_' + l)) for n in ('plasmacage.core', 'plasmacage.r1', 'plasmacage.r2', 'plasmacage')]
    print('shells', l, ' | '.join(f'{n} {a:.3f}..{b:.3f}' for n, a, b in S), '->', 'ok' if all(S[i][2] + .003 < S[i + 1][1] for i in range(3)) else 'FAIL')
