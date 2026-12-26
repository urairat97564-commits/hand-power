# ปั้นก้อนมือใน Blender: วางก้อนเนื้อทีละมัด → หลอมเป็นผิวเดียว (Voxel Remesh) → เกลา → กดร่องข้อ เอ็น ข้อนิ้ว
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
from spec import *
def obj(name, V, F, col=None):
    m = bpy.data.meshes.new(name); m.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F]); m.update(); o = bpy.data.objects.new(name, m); (col or bpy.context.scene.collection).objects.link(o); return o
def co(o): m = o.data; a = np.empty(len(m.vertices) * 3, 'f4'); m.vertices.foreach_get('co', a); return a.reshape(-1, 3).astype(float)
def nr(o): m = o.data; a = np.empty(len(m.vertices) * 3, 'f4'); m.vertex_normals.foreach_get('vector', a); return a.reshape(-1, 3).astype(float)
def setco(o, P): o.data.vertices.foreach_set('co', P.astype('f4').ravel()); o.data.update()
class Clay:
    def __init__(s): s.V = []; s.F = []; s.n = 0
    def add(s, V, F): s.V += [tuple(v) for v in V]; s.F += [tuple(i + s.n for i in f) for f in F]; s.n += len(V)
    def lathe(s, C, n=28):      # C = [(กลาง, แกน u, แกน b, รัศมี u, รัศมี b)]
        V = []; F = []; a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        for c, u, b, ru, rb in C: V += list(c + np.outer(np.sin(a) * ru, u) + np.outer(np.cos(a) * rb, b))
        for j in range(len(C) - 1):
            for i in range(n): k = (i + 1) % n; F.append((j * n + i, j * n + k, j * n + n + k, j * n + n + i))
        m = len(V); V += [C[0][0], C[-1][0]]; F += [(m, (i + 1) % n, i) for i in range(n)] + [(m + 1, m - n + i, m - n + (i + 1) % n) for i in range(n)]; s.add(V, F)
    def ell(s, c, R, Y=(0, 1, 0), Z=(0, 0, 1), n=28):      # ก้อนรี: R = ครึ่งยาว (ข้าง ตาม Y ตาม Z)
        Y = nz(Y); Z = nz(np.asarray(Z, float) - Y * (Y @ np.asarray(Z, float))); X = np.cross(Y, Z); t = np.linspace(-np.pi / 2 + .02, np.pi / 2 - .02, n // 2)
        s.lathe([(np.asarray(c, float) + Y * R[1] * np.sin(q), X, Z, R[0] * np.cos(q), R[2] * np.cos(q)) for q in t], n)
    def cap(s, a, b, ra, rb, fl=1, Z=(0, 0, 1)):      # แท่งปลายมน (fl = แบน)
        a = np.asarray(a, float); b = np.asarray(b, float); Y = nz(b - a); L = np.linalg.norm(b - a); Z = nz(np.asarray(Z, float) - Y * (Y @ np.asarray(Z, float))); X = np.cross(Y, Z); q = np.linspace(-np.pi / 2 + .03, 0, 8)
        C = [(a + Y * ra * np.sin(t), X, Z, ra * np.cos(t), ra * fl * np.cos(t)) for t in q] + [(b - Y * rb * np.sin(t), X, Z, rb * np.cos(t), rb * fl * np.cos(t)) for t in q[::-1]]; s.lathe(C)
def sculpt(h, vox=.055):
    k = h.k; tk = k['tk']; W = h.W; sf = 1 + .10 * k['soft']; c = Clay()
    for f in h.D:      # นิ้ว: เอวคอดระหว่างข้อ ปลายมน หลังปลายแบน
        L = f.sJ[3]; e = L - f.r[3] * .95; S = np.concatenate([np.linspace(-.2 if not f.th else .2, e, 44), e + f.r[3] * .95 * np.sin(np.linspace(.12, np.pi / 2 - .04, 9))]); C = []
        for s in S:
            p, d, u, b = h.at(f, min(s, L)); p = p + d * max(0, s - L); r = h.rad(f, min(s, e)) * (np.sqrt(max(0, 1 - ((s - e) / (f.r[3] * .97)) ** 2)) if s > e else 1)
            w = 1 - .055 * (gs(s - f.sJ[1] * .55, f.sJ[1] * .28) * (not f.th) + gs(s - (f.sJ[1] + f.sJ[2]) / 2, f.L[1] * .3)); fl = 1 - .16 * ss(f.sJ[2] + .2, L, s); C.append((p - b * r * .10 * ss(f.sJ[2], L, s), u, b, r * w * (1 + .03 * ss(f.sJ[2] + .5, L - .4, s)), r * w * fl))
        c.lathe(C)
        def pad(s, hl, ru, rb, off): p, d, u, b = h.at(f, s); c.ell(p - b * off, (ru, hl, rb), d, b)
        r = f.r; pad((f.sJ[1] + f.sJ[2]) / 2, f.L[1] * .46, r[2] * .93, r[2] * .84, r[2] * .27); pad(f.sJ[2] + f.L[2] * .47, f.L[2] * .5, r[3] * 1.05, r[3] * .92, r[3] * .30)
        if not f.th: pad(f.sJ[1] * .64, f.sJ[1] * .30, r[1] * .92, r[1] * .86, r[1] * .26)
        if k['jt']:
            for j, q in ((1, .62), (2, .46)): p, d, u, b = h.at(f, f.sJ[j]); c.ell(p + b * .06, (r[j] + k['jt'] * q, .55, r[j] + k['jt'] * q * .8), d, b)
    F = h.D[:4]; T = h.D[4]
    for i, f in enumerate(F): c.cap((f.A[0] * .60, .8, -.10), f.A + A_(0, 0, .05), 1.30 * (.4 + .6 * tk), f.r[0] * 1.04, 1.0)      # กระดูกฝ่ามือ
    for i in range(3): a, b = F[i], F[i + 1]; c.cap(a.A * .5 + b.A * .5 + A_(0, -4.6, .02), a.A * .5 + b.A * .5 + A_(0, -.2, .05), 1.15 * tk, .92 * tk); c.cap(a.A + a.d[0] * 1.15, b.A + b.d[0] * (1.55 if i == 2 else 1.35), .60 * tk, .58 * tk)      # เนื้อระหว่างกระดูก + พังผืดนิ้ว
    for x in (-1, 0, 1): c.cap((x * .80 * W, -5.4, .02), (x * .84 * W, 1.0, .04), 1.62 * (.35 + .65 * tk), 1.58 * (.35 + .65 * tk))      # ข้อมือ
    c.ell(T.A + T.d[0] * 1.95 + A_(.42 * W, -.05, .42), (1.55 * W, 3.15, 1.32 * tk * sf), T.d[0], (.35, 0, 1))      # เนินนิ้วโป้ง
    c.ell((2.22 * W, 3.3, .55), (1.34 * W, 3.8, 1.10 * tk * sf), (-.03, 1, 0), (.15, 0, 1))      # สันมือ
    for f in F: c.ell(f.A + A_(0, .05, .60 * tk) + f.d[0] * .3, (1.06 * f.k * W, 1.12, .70 * tk * sf), f.d[0])      # เนินใต้นิ้ว
    for t in np.linspace(0, 1, 6): a = T.J[0] + T.d[0] * (1.6 + 2.3 * t); b = A_(-2.75 * W, 4.0 + 1.75 * t, 0) ; c.cap(a, b, (.86 - .30 * t) * tk, (.88 - .24 * t) * tk)      # พังผืดโป้ง-ชี้
    o = obj('sculpt', c.V, c.F); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m.use_smooth_shade = True
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); o = bpy.data.objects.new('sculpt', me); bpy.context.scene.collection.objects.link(o)
    # เกลา: ฝ่ามือเกลามาก นิ้วเกลาน้อย
    P = co(o); E = np.empty(len(me.edges) * 2, 'i4'); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); n = len(P); deg = np.bincount(E.ravel(), minlength=n)[:, None]
    def near(P): return min((h.loc(f, P) for f in h.D), key=lambda q: 0)
    w = np.full(n, 1.)
    for f in h.D: s, u, v, d = h.loc(f, P); on = ss(f.sJ[1] * (.62 if f.th else .42), f.sJ[1] * (.95 if f.th else .60), s) * (d < h.rad(f, 9) + 1.0); w = np.minimum(w, 1 - .88 * on)
    def lap(P, w, it, lam=.55, mu=-.565):
        for _ in range(it):
            for q in (lam, mu):
                M = np.stack([np.bincount(E[:, 0], P[E[:, 1], a], n) + np.bincount(E[:, 1], P[E[:, 0], a], n) for a in range(3)], 1) / deg; P = P + (M - P) * (q * w[:, None])
        return P
    def soft(P, w, it):
        for _ in range(it): M = np.stack([np.bincount(E[:, 0], P[E[:, 1], a], n) + np.bincount(E[:, 1], P[E[:, 0], a], n) for a in range(3)], 1) / deg; P = P + (M - P) * (.6 * w[:, None])
        return P
    P = soft(P, w, 150); P = soft(P, w * ss(3.4, .6, P[:, 1]), 260); P = soft(P, np.full(n, 1.), 14); setco(o, P); N = nr(o)
    # รายละเอียด: ร่องข้อพับ ข้อนิ้วด้านหลัง เอ็น เส้นลายมือ
    D = np.zeros(n); G = np.zeros(n)      # G = ความลึกร่อง (ใช้ลงสีด้วย)
    for f in h.D:
        s, u, v, d = h.loc(f, P); r = np.interp(s, f.sJ, f.r); on = ss(r + .55, r + .15, d) * ss(f.sJ[1] * (.8 if f.th else .4), f.sJ[1] * (1.05 if f.th else .7), s); pal = ss(.25, -.5, v / r); bk = ss(.1, .6, v / r)
        for j, q in ((1, .055), (2, .045)): g = gs(s - f.sJ[j] + .02, .085) * pal * on; G = np.maximum(G, g); D -= q * g; D += .018 * (gs(s - f.sJ[j] - .3, .2) + gs(s - f.sJ[j] + .3, .2)) * pal * on
        if not f.th: g = gs(s - 2.25 + .25 * (u / r) ** 2, .10) * ss(.1, -.5, v / r) * (d < r + .4); G = np.maximum(G, g); D -= .06 * g
        D += (.045 * gs(s - f.sJ[1], .45) + .03 * gs(s - f.sJ[2], .35)) * bk * on
        for q in (-.17, .02, .2): g = gs(s - f.sJ[1] - q - .06 * (u / r) ** 2 * np.sign(q), .05) * bk * on * (.6 + 2 * k['jt']); G = np.maximum(G, g * .6); D -= .028 * g
    bz = ss(-.1, -.7, P[:, 2]); jt = k['jt']
    for f in F:
        s, u, v, d = h.loc(f, P); D += (.10 + .30 * jt) * gs(u, .55) * gs(s - .05, .62) * bz
        if jt > .1: xx = np.interp(P[:, 1], [.4, f.A[1]], [f.A[0] * .34, f.A[0]]); D += .55 * jt * gs(P[:, 0] - xx, .17) * ss(1.2, 3.2, P[:, 1]) * ss(f.A[1] - .1, f.A[1] - 1.4, P[:, 1]) * bz
    pz = ss(.35, .8, P[:, 2])
    def line(pts, w, a):
        nonlocal D, G
        from numpy import interp
        q = np.array(pts, float) * [W, 1]; t = np.linspace(0, len(q) - 1, 80); i = np.minimum(t.astype(int), len(q) - 2); fr = t - i; g_ = lambda k_: q[np.clip(k_, 0, len(q) - 1)]
        c0, c1, c2, c3 = g_(i - 1), g_(i), g_(i + 1), g_(i + 2); fr = fr[:, None]; C = .5 * (2 * c1 + (c2 - c0) * fr + (2 * c0 - 5 * c1 + 4 * c2 - c3) * fr ** 2 + (3 * c1 - c0 - 3 * c2 + c3) * fr ** 3); m = pz > 0; dd = np.full((m.sum(),), 1e9); tt = np.zeros(m.sum())
        for j in range(79): a0, b0 = C[j], C[j + 1]; e = b0 - a0; z = np.clip(((P[m, :2] - a0) @ e) / (e @ e), 0, 1); l = np.linalg.norm(P[m, :2] - a0 - z[:, None] * e, axis=1); b_ = l < dd; dd[b_] = l[b_]; tt[b_] = (j + z[b_]) / 79
        g = np.zeros(n); g[m] = gs(dd, w) * ss(0, .1, tt) * ss(1, .8, tt); g *= pz; D -= a * g; G = np.maximum(G, g)
    line([(-3.0, 6.0), (-1.7, 5.7), (-.62, 4.5), (-.2, 2.9), (-.5, 1.3)], .10, .09); line([(-3.0, 6.1), (-1.2, 5.65), (.8, 4.9), (2.1, 4.0)], .085, .06); line([(3.3, 5.8), (1.8, 6.25), (.1, 6.75), (-1.1, 7.7)], .085, .06)
    P = P + N * D[:, None]; setco(o, P); a = me.attributes.new('crease', 'FLOAT', 'POINT'); a.data.foreach_set('value', G.astype('f4')); print('sculpt', n, 'verts'); return o
