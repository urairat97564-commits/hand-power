# พิสูจน์เชิงตัวเลขว่าชิ้นที่หมุน/เลื่อนไม่ชนกัน: python anim.py
import sys, os, numpy as np, bpy
from mathutils.bvhtree import BVHTree
HD = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=HD + '/energy.blend')
def get(n):
    o = bpy.data.objects[n]; V = np.array([v.co[:] for v in o.data.vertices]) + np.array(o.location); return V, [list(p.vertices) for p in o.data.polygons]
def radial(V, F, c, axis=None):
    """ช่วงระยะจากจุด (axis=None) หรือจากแกน axis ของ 'ผิว' (ไม่ใช่แค่จุด)"""
    V = V - c
    if axis is not None: V = V.copy(); V[:, axis] = 0
    T = BVHTree.FromPolygons(V.tolist(), F); return T.find_nearest((0, 0, 0))[3], np.linalg.norm(V, axis=1).max()
ok = True
for l in 'hl':
    # ไจโร: เปลือกทรงกลมซ้อนรอบจุดกำเนิด → หมุนรอบแกนใดก็ได้
    S = [(n, *radial(*get(f'gyro.{n}_{l}'), np.zeros(3))) for n in ('core', 'r1', 'r2', 'r3')]
    g = [S[i + 1][1] - S[i][2] for i in range(1, 3)] + [S[1][1] - S[0][2]]
    print('gyro', l, ' | '.join(f'{n} {a:.3f}..{b:.3f}' for n, a, b in S), f'gap min {min(g):.3f}', 'ok' if min(g) > .003 else 'FAIL'); ok &= min(g) > .003
    # จักร: วงแหวนรอบแกน Y คนละช่วงรัศมี → หมุนสวนกันได้ทุกมุม
    Z = [(n, *radial(*get(f'zodiac.{n}_{l}'), np.zeros(3), 1)) for n in ('r3', 'r2', 'r1')]
    g = [Z[i + 1][1] - Z[i][2] for i in range(2)]
    print('zodiac', l, ' | '.join(f'{n} {a:.3f}..{b:.3f}' for n, a, b in Z), f'gaps {g[0]:.3f} {g[1]:.3f}', 'ok' if min(g) > .02 else 'FAIL'); ok &= min(g) > .02
    # คราส: จันทร์เลื่อน/หมุนในระนาบ XZ อยู่หน้าอาทิตย์ (แกน Y) ตลอด
    s, m = get('eclipse.sun_' + l)[0], get('eclipse.moon_' + l)[0]; gap = m[:, 1].min() - s[:, 1].max()
    print('eclipse', l, f'sun y<={s[:, 1].max():.3f}  moon y>={m[:, 1].min():.3f}  gap {gap:.3f}', 'ok' if gap > .01 else 'FAIL'); ok &= gap > .01
print('ANIM', 'GREEN' if ok else 'NOT GREEN')
