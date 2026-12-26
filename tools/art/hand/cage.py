# โครงตาข่ายมือ (retopo): วงรอบนิ้ววงละ 8 จุด ฝ่ามือวงละ 20 จุด โป้งงอกจากช่องข้างฝ่ามือ → ทาบลงบนก้อนที่ปั้น
import numpy as np, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from spec import *
from sculpt import obj, co, nr, setco
def cage(h, sc, hems, cuff=-1.6):
    k = h.k; W = h.W; P0 = co(sc); F0 = [tuple(p.vertices) for p in sc.data.polygons]; T = BVHTree.FromPolygons([tuple(p) for p in P0], F0); F = h.D[:4]; th = h.D[4]
    def ray(c, d, far=4.):
        p, n, i, l = T.ray_cast(Vector(c), Vector(d), far); return np.array(p) if p else np.asarray(c, float) + np.asarray(d, float) * .8
    V = []; Q = []; TG = []      # TG = (นิ้ว 0-4 หรือ -1, วงที่)
    def v(p, t=(-1, 0)): V.append(np.asarray(p, float)); TG.append(t); return len(V) - 1
    kx = np.array([F[0].A[0] - .62, F[0].A[0], (F[0].A[0] + F[1].A[0]) / 2, F[1].A[0], (F[1].A[0] + F[2].A[0]) / 2, F[2].A[0], (F[2].A[0] + F[3].A[0]) / 2, F[3].A[0], F[3].A[0] + .58]); mid = kx.mean()
    ky = np.array([7.2, 7.75, 8.1, 8.35, 8.2, 7.95, 7.45, 6.85, 6.35]); ys = [cuff, -.2, .85, 2.3, 3.9, 5.5, None, None]; loops = []
    def ext(y, s): return ray((mid * .2, y, .1), (s, 0, 0), 6)[0]
    for r, y in enumerate(ys):
        if y is not None:
            f = np.clip((y - 1) / 5.5, 0, 1); yy = y + (ky - 7.6) * .5 * f; x1 = ray((1.2, y, 0), (1, 0, 0), 5)[0]; x0 = -abs(x1) * 1.0 if y < 1.5 else (-2.45 - .12 * (y - 2)) * W; a, b = x0 * (.72 if y < 1.5 else 1), x1 * .74; X = a + (kx - kx[0]) / (kx[-1] - kx[0]) * (b - a); Xp = X.copy()
            if 2 <= r <= 5: p0 = {2: -1.35, 3: -.62, 4: -.75, 5: -2.0}[r] * W; Xp = p0 + (kx - kx[0]) / (kx[-1] - kx[0]) * (b - p0)
        else: X = Xp = kx.copy(); yy = ky + (0. if r == 6 else 1.)
        if r == 7:      # แนวง่ามนิ้ว
            yy = np.array([f_ for f_ in ky]); 
            for i, f in enumerate(F): yy[2 * i + 1] = f.A[1] + 1.35 * f.d[0][1]; X = X.copy(); X[2 * i + 1] = f.A[0] + 1.35 * f.d[0][0]
            for i in range(3): m = (F[i].A + F[i].d[0] * 1.45 + F[i + 1].A + F[i + 1].d[0] * (1.75 if i == 2 else 1.5)) / 2; X[2 * i + 2] = m[0]; yy[2 * i + 2] = m[1]
            X[0] = F[0].A[0] + F[0].d[0][0] * 1.2 - .62 * F[0].r[0]; yy[0] = F[0].A[1] + 1.2; X[8] = F[3].A[0] + F[3].d[0][0] * 1.2 + .66 * F[3].r[0]; yy[8] = F[3].A[1] + 1.05; Xp = X
        bk = [v(ray((X[i], yy[i], 0), (0, 0, -1))) for i in range(9)]; pm = [v(ray((Xp[i], yy[i], 0), (0, 0, 1))) for i in range(9)]
        if r == 6 or r == 7: sr = v(ray((X[8] - .3, yy[8], -.05), (1, 0, 0))); sl = v(ray((X[0] + .3, yy[0], -.05), (-1, 0, 0)))
        else: sr = v(ray((1.2, yy[8], .1), (1, 0, 0), 5)); sl = v(ray((-.8 if r < 3 else -1.6, yy[0] if r < 5 else 5.75, .15 if r < 5 else .1), (-1, 0, 0), 5))
        loops.append(bk + [sr] + pm[::-1] + [sl])
    hole = [(2, 0), (2, 19), (2, 18), (3, 18), (4, 18), (4, 19), (4, 0), (3, 0)]; r0 = 2
    for r in range(len(loops) - 1):
        for i in range(20):
            j = (i + 1) % 20
            if r in (r0, r0 + 1) and i in (18, 19): continue
            Q.append((loops[r][i], loops[r][j], loops[r + 1][j], loops[r + 1][i]))
    dead = loops[3][19]
    top = loops[7]; web = [v((V[top[2 * i + 2]] + V[top[18 - 2 * i - 2]]) / 2 + A_(0, .16, 0)) for i in range(3)]      # จุดกลางง่ามนิ้ว
    def digit(gi, f, ring, S, off=0, dr=1):      # ต่อวงนิ้วจากช่องเปิด
        prev = ring
        for si, s in enumerate(S):
            p, d, u, b = h.at(f, s); cur = []
            for q in range(8): a = (off + dr * q) * np.pi / 4; e = u * np.sin(a) + b * np.cos(a); cur.append(v(ray(p, e, 3), (gi, s)))
            for q in range(8): Q.append((prev[q], prev[(q + 1) % 8], cur[(q + 1) % 8], cur[q]))
            if gi == 4 and si == 0:      # เนินโป้ง: แทรกวงกลางทางให้ผิวไหลต่อจากฝ่ามือ
                for z in (.33, .67):
                    c2 = [v(np.array(T.find_nearest(Vector(V[ring[q]] * (1 - z) + V[cur[q]] * z))[0]), (gi, s * z)) for q in range(8)]; del Q[-8:]; m0 = prev; [Q.append((m0[q], m0[(q + 1) % 8], c2[(q + 1) % 8], c2[q])) for q in range(8)]; prev = c2; [Q.append((prev[q], prev[(q + 1) % 8], cur[(q + 1) % 8], cur[q])) for q in range(8)]
            prev = cur
        p, d, u, b = h.at(f, S[-1]); c = v(ray(p, d, 3), (gi, f.sJ[3])); [Q.append((prev[q], prev[q + 1], prev[(q + 2) % 8], c)) for q in range(0, 8, 2)]
    for i, f in enumerate(F):
        j1, j2, L = f.sJ[1:]; r = f.r; S = [2.15, (2.15 + j1 - .62) / 2, j1 - .62, j1, j1 + .60, j2 - .50, j2, j2 + .48, L - 1.0, L - .38]
        if hems and hems[i]: S[1] = hems[i]
        ring = [top[2 * i], top[2 * i + 1], top[2 * i + 2], web[i] if i < 3 else top[9], top[18 - 2 * i - 2], top[18 - 2 * i - 1], top[18 - 2 * i], web[i - 1] if i else top[19]]; digit(i, f, ring, S)
    j1, j2, L = th.sJ[1:]; S = [2.75, 3.6, j1, j1 + .75, j2 - .60, j2, j2 + .58, L - 1.05, L - .42]
    if hems and hems[4]: S[3] = hems[4]
    ring = [loops[a][b] for a, b in hole]; R = np.array([V[i] for i in ring]); p, d, u, b = h.at(th, 2.75); bst = None
    for off in np.arange(0, 8, .5):
        for dr in (1, -1): a = (off + dr * np.arange(8)) * np.pi / 4; e = p + 1.4 * (np.outer(np.sin(a), u) + np.outer(np.cos(a), b)); c = ((R - e) ** 2).sum(); bst = min(bst or (1e9,), (c, off, dr))
    digit(4, th, ring, S, bst[1], bst[2])
    keep = [i for i in range(len(V)) if i != dead]; mp = {a: b for b, a in enumerate(keep)}; o = obj('hand', [V[i] for i in keep], [[mp[i] for i in q] for q in Q]); import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); print('cage', len(keep), 'quads', len(Q), 'thumb ring', bst[1:]); return o, T
def fit(h, o, T, sc, lv):      # แบ่งย่อย lv ชั้น แล้วทาบผิวที่ปั้น + เก็บแนวตั้งฉากกับร่องจากก้อนละเอียด
    if lv: m = o.modifiers.new('s', 'SUBSURF'); m.levels = lv; m.subdivision_type = 'CATMULL_CLARK'; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new('hand%d' % lv, me); bpy.context.scene.collection.objects.link(q)
    else: q = o
    P = co(q); E = np.array([tuple(e.vertices) for e in q.data.edges]); n = len(P); dg_ = np.bincount(E.ravel(), minlength=n)[:, None]; t_ = h.D[4]; ls, lu, lv_, ld = h.loc(t_, P); fs = np.min([np.where(h.loc(f, P)[0] > 1.0, 1, 0) for f in h.D[:4]], 0); wt = (ss(-1.6, -.4, ls) * ss(4.6, 3.6, ls) * ss(3.6, 2.6, ld) * (1 - ss(6.4, 7.2, P[:, 1])))[:, None]
    for _ in range(10 if lv else 3):      # เกลาตาข่ายรอบโคนโป้งให้ช่องเท่ากัน แล้วทาบกลับลงผิว
        M = np.stack([np.bincount(E[:, 0], P[E[:, 1], a], n) + np.bincount(E[:, 1], P[E[:, 0], a], n) for a in range(3)], 1) / dg_; P = P + (M - P) * .6 * wt; ix = np.nonzero(wt[:, 0] > .01)[0]
        for i in ix: P[i] = T.find_nearest(Vector(P[i]))[0]
    N0 = nr(sc); me = sc.data; cr = np.empty(len(me.vertices), 'f4'); me.attributes['crease'].data.foreach_get('value', cr); tri = [tuple(p.vertices) for p in me.polygons]; PS = co(sc); N = []; C = []
    for i, p in enumerate(P):
        l, n, f, d = T.find_nearest(Vector(p)); P[i] = l; t = list(tri[f]); w = 1 / (np.linalg.norm(PS[t] - np.array(l), axis=1) + 1e-4); w /= w.sum(); N.append((N0[t] * w[:, None]).sum(0)); C.append((cr[t] * w).sum())
    setco(q, P); return q, nz(np.array(N)), np.array(C)
