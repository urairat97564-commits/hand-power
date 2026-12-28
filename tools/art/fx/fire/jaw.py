# ตรวจว่าขากรรไกรปืนใหญ่มังกรอ้า 0..35° โดยไม่ทะลุหัว (นับคู่หน้าที่ตัดกัน): python jaw.py
import sys, os, math
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import models as M
from fxkit import *
md = M.dragoncannon(); head, jaw = md.pieces
def tree(V, F): return BVHTree.FromPolygons(V.tolist(), F.tolist())
H = [(i, p, tree(p.V, p.F)) for i, p in enumerate(head.parts)]
for deg in (0, 9, 18, 27, 35):
    R = rotm((1, 0, 0), -math.radians(deg)); bad = []
    for j, q in enumerate(jaw.parts):
        V = (q.V - jaw.origin) @ R.T + jaw.origin; t = tree(V, q.F)
        for i, p, th in H:
            n = len(th.overlap(t))
            if n: bad.append((i, p.cls, j, q.cls, n, V[q.F[[b for a, b in th.overlap(t)]]].mean((0, 1)).round(3).tolist()))
    print(deg, 'deg · intersecting pairs', len(bad), bad[:12], ' lowest tip z', round(float(min(((q.V - jaw.origin) @ R.T + jaw.origin)[:, 2].min() for q in jaw.parts)), 3))
