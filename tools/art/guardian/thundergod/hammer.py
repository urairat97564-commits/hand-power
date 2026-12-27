# ค้อนสงคราม: หัวทองเข้มลบมุมใหญ่ กรอบทองสองชั้น ผลึกม่วงงอกกลางหน้าตี ลายสลัก ด้ามพันหนังเกลียว ปุ่มท้ายหนาม
# พิกัดท้องถิ่น: จุดกลางหัว = (0,0,0) · ด้ามชี้ไป -Y (ท้าย) · แกนตี = X
import math, numpy as np
from body import *
from gear import closed, vol, band, rod, spike, gem, look_R, sweep
HL, HW, HH = .50, .64, .62          # ยาวตามด้าม, กว้างตามแกนตี, สูง
GRIP_R, GRIP_L = .92, 1.30          # ระยะจากกลางหัวถึงกลางกำปั้น
POMMEL = 1.72                       # กลางหัว → ปลายท้าย
def box(c, h, bev, mat, bone='weapon', tag='hammer'):
    b = bmesh.new(); h = A(*h)
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1): b.verts.new(A(*c) + h * (x, y, z))
    bmesh.ops.convex_hull(b, input=b.verts[:]); bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); bmesh.ops.dissolve_limit(b, angle_limit=.1, verts=b.verts[:], edges=b.edges[:]); bmesh.ops.bevel(b, geom=b.edges[:], offset=bev, segments=1, affect='EDGES', profile=.5)
    b.verts.index_update(); V = [v.co[:] for v in b.verts]; F = [[v.index for v in f.verts] for f in b.faces]; b.free(); return put(V, F, mat, bone, mir=False, tag=tag, low=1.0)
def frame(x, hy, hz, r):      # กรอบสี่เหลี่ยมบนหน้าตี
    c = [A(x, -hy, -hz), A(x, hy, -hz), A(x, hy, hz), A(x, -hy, hz)]
    for i in range(4): d = nrm(c[(i + 1) % 4] - c[i]) * r * .35; rod([c[i] - d, c[(i + 1) % 4] + d], r, 'weapon', mir=False, n=1, sg=6)
    for p in c:      # ลูกบาศก์ปิดมุมกรอบ (ไม่มีรอยบาก)
        V = [p + A(i, j, k) * r * 1.02 for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]; closed(V, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], 'gold', 'weapon', False, False, 'hammer')
def mark(c, u, v, k):      # ลายสลักนามธรรมที่ออกแบบเอง (บั้ง จุด วงขาด)
    c, u, v = A(*c), A(*u), A(*v)
    sh = [[((-1, .1), (0, .9)), ((0, .9), (1, .1)), ((-1, -.7), (0, .1)), ((0, .1), (1, -.7)), ((-.14, -.75), (.14, -.75))],
          [((-.9, .8), (.9, .8)), ((.9, .8), (.9, -.2)), ((.9, -.2), (0, -.9)), ((0, -.9), (-.9, -.2)), ((-.25, .15), (.25, .15))]][k % 2]
    for a, b in sh: rod([c + u * a[0] * .05 + v * a[1] * .085, c + u * b[0] * .05 + v * b[1] * .085], .009, 'weapon', mir=False, n=1, sg=4, mat='glow')
def build():
    n0 = len(OUT); w, l, h = HW / 2, HL / 2, HH / 2
    box((0, 0, 0), (w * .86, l * .95, h * .95), .06, 'armor')
    for s in (-1, 1):
        box((s * w * .84, 0, 0), (w * .16, l, h), .070, 'armor')
        frame(s * w * .99, l * .84, h * .84, .046); frame(s * (w + .014), l * .55, h * .55, .028)
        frame(s * w * .66, l * .99, h * .99, .034)
        for y in (-1, 1):
            for z in (-1, 1): spike((s * (w - .035), y * l * .80, z * h * .80), (s, y * .35, z * .35), .085, .050, 'weapon', mir=False, flat=.9, side=(0, -y, z))
        band((s * (w + .016), 0, 0), (s, 0, 0), .190, .190, .055, .028, 'weapon', mir=False, n=8, y=(0, 0, 1), rim=False)
        spike((s * w * .88, 0, 0), (s, 0, 0), .20, .165, 'weapon', mir=False, mat='violet', flat=1., side=(0, 1, 0), tag='gem')
        for i, (ln, wd) in enumerate(((.17, .046), (.13, .040), (.18, .048), (.12, .036), (.15, .042))):
            a = TAU * i / 5 + (.4 if s > 0 else 1.1); spike((s * w * .98, .115 * math.cos(a), .125 * math.sin(a)), (s * .75, math.cos(a), math.sin(a)), ln * 1.0, wd * 1.35, 'weapon', mir=False, mat='violet', flat=1., tag='gem')
        for i in range(6):      # รอยแตกเรืองรอบผลึก
            a = TAU * i / 6 + .5 * s; P = [A(s * (w + .006), r_ * math.cos(a + j_), r_ * math.sin(a + j_)) for r_, j_ in ((.19, 0), (.235, .22), (.29, -.08))]
            for p0, p1 in zip(P[:-1], P[1:]): rod([p0, p1], .0065, 'weapon', mir=False, n=1, sg=4, mat='glow')
    for s in (-1, 1):
        for y in (-1, 1): rod([(-w * .68, y * l * .99, s * h * .99), (w * .68, y * l * .99, s * h * .99)], .022, 'weapon', mir=False, n=1, sg=6)
        band((0, 0, s * h * .97), (0, 0, s), .105, .105, .05, .024, 'weapon', mir=False, n=8, y=(0, 1, 0), rim=False)
        spike((0, 0, s * h * .92), (0, 0, s), .19, .072, 'weapon', mir=False, mat='violet', flat=1., side=(1, 0, 0), tag='gem')
        for x in (-.17, .17): mark((x, 0, s * h * .96), (1, 0, 0), (0, 1, 0), 0 if x < 0 else 1)
        for x in (-.15, .15): mark((x, s * l * .96, 0), (s, 0, 0), (0, 0, 1), 1 if x < 0 else 0)
        band((0, s * l * .97, 0), (0, s, 0), .085, .085, .04, .018, 'weapon', mir=False, n=8, y=(0, 0, 1), rim=False)
    spike((0, l * .83, 0), (0, 1, 0), .26, .110, 'weapon', mir=False, mat='violet', flat=1., side=(1, 0, 0), tag='gem')
    rod([(0, -l * .9, 0), (0, -POMMEL + .12, 0)], SHAFT_R - .010, 'weapon', mir=False, n=2, sg=10, mat='leather')
    n = 200; t = np.linspace(0, 1, n + 1); y0, y1 = -.72, -1.50; a = t * TAU * 17; C = np.stack([np.cos(a) * (SHAFT_R - .006), y0 + (y1 - y0) * t, np.sin(a) * (SHAFT_R - .006)], 1); N = np.stack([np.cos(a), 0 * a, np.sin(a)], 1); Y = np.broadcast_to(A(0, 1., 0), C.shape)
    sweep(C, N, Y, [(-.006, -.019), (.007, -.012), (.007, .012), (-.006, .019)], 'weapon', 'leather', False, close=False, tag='wrap')
    for y, r, wd in ((-l - .035, .095, .09), (-l - .15, .072, .05), (-.62, .086, .07), (-.71, .072, .03), (-1.18, .070, .035), (-1.52, .088, .08)):
        band((0, y, 0), (0, 1, 0), r, r, wd, .016, 'weapon', mir=False, n=12)
    band((0, -POMMEL + .12, 0), (0, 1, 0), .115, .115, .11, .030, 'weapon', mir=False, n=12)
    for s in (1, -1): gem((0, -POMMEL + .12, s * .145), (0, 0, s), .034, .042, 'weapon', mir=False, up=(0, 1, 0), mat='violet')
    spike((0, -POMMEL + .11, 0), (0, -1, 0), .17, .066, 'weapon', mir=False, flat=1., side=(1, 0, 0))
    for i in range(6):
        a = TAU * i / 6; d = A(math.cos(a), 0, math.sin(a)); spike(A(0, -POMMEL + .12, 0) + d * .12, d + A(0, -.35, 0), .11, .036, 'weapon', mir=False)
    return OUT[n0:]
def place(parts, grip, axis, side=(1, 0, 0), dist=GRIP_R):      # วางค้อน: axis = ท้าย → หัว, จุดจับอยู่ที่ grip
    a = nrm(A(*axis)); x = A(*side); x = nrm(x - a * (x @ a)); z = np.cross(x, a); R = np.stack([x, a, z], 1); o = A(*grip) + a * dist
    for p in parts: p.V = p.V @ R.T + o
    return o
