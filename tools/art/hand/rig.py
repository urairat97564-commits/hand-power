# กระดูก: นิ้วละ 15 จุดย่อย (ข้อละ 5) งอเป็นโค้งนุ่ม ไม่หักพับ · สูตรเดียวกับในเกม
import numpy as np, bpy
from mathutils import Matrix, Vector
from spec import *
def qmul(a, b): w, x, y, z = a; W, X, Y, Z = b; return A_(w*W-x*X-y*Y-z*Z, w*X+x*W+y*Z-z*Y, w*Y-x*Z+y*W+z*X, w*Z+x*Y-y*X+z*W)
def qmat(q): w, x, y, z = q; return A_([1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)], [2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)], [2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)])
def mq(M): q = Matrix(M.tolist()).to_quaternion(); return A_(q.w, q.x, q.y, q.z)
def nl(a, b, t): b = b if a @ b >= 0 else -b; return nz(a + (b - a) * t)
tri = lambda d, b: np.stack([nz(np.cross(b, d)), nz(d), nz(b - nz(d) * (b @ nz(d)))], 1)
POSE = dict(grip=([[.95,1.35,.75,-.02],[1,1.4,.75,0],[1.05,1.42,.75,.02],[1.1,1.45,.75,.04]],.85), open=([[-.04,.02,.02,-.105],[-.02,.02,.02,-.025],[0,.02,.02,.062],[.03,.02,.02,.165]],0), rest=([[.32,.42,.24,0],[.4,.52,.28,0],[.48,.6,.32,0],[.55,.66,.34,.05]],.35), fist=([[1.46,1.60,1.22,.02],[1.46,1.66,1.02,0],[1.48,1.66,1.02,-.02],[1.5,1.62,1.,-.04]],1.05), peace=([[-.02,.06,.04,-.24],[0,.06,.04,.2],[1.38,1.62,1.,0],[1.42,1.6,1.,.04]],.95), point=([[.02,.1,.06,-.04],[1.3,1.6,1.,0],[1.4,1.62,1.,0],[1.44,1.6,1.,.04]],.7), cast=([[-.04,.12,.08,-.16],[-.02,.1,.08,-.03],[0,.12,.09,.1],[.03,.16,.1,.26]],0), hold=([[.24,.62,.42,-.2],[.26,.6,.42,-.05],[.28,.62,.42,.12],[.32,.66,.44,.3]],.1))
TH = [(0, [(-.66,.68,.32),(-.60,.78,.17),(-.54,.84,.08)], (-.72,0,-.65)), (.4, [(-.46,.80,.40),(-.24,.94,.24),(-.12,.97,.18)], (-.85,0,-.2)), (1.05, [(-.36,.66,.66),(.36,.52,.78),(.90,.30,.32)], (-.30,-.15,1)), (1.5, [(-.74,.36,.57),(-.26,.50,.83),(.16,.93,.33)], (-.30,-.25,1))]
def thumb(th):      # มุมโป้ง: กาง → แนบ → พาดหน้ากำปั้น
    th = min(max(th, 0), 1.5); i = 0 if th < .4 else 1 if th < 1.05 else 2; a, b = TH[i], TH[i + 1]; t = (th - a[0]) / (b[0] - a[0]); D = [nz(np.array(p) * (1 - t) + np.array(q) * t) for p, q in zip(a[1], b[1])]; n = np.array(a[2]) * (1 - t) + np.array(b[2]) * t; return D, n
def segq(h, pose):      # หมุนของทุกท่อนเทียบท่าตั้งต้น
    F, th = pose; Q = []
    for f, (m, p, d, sp) in zip(h.D[:4], F):
        g = ss(.9, 1.5, p); m, p, d = m * (1 + .04 * g), p * (1 + .10 * g), d * (1 + .12 * g)      # กำแน่น: ปลายนิ้วแตะฝ่ามือ
        at = lambda a: (A_(np.sin(sp) * np.cos(a), np.cos(sp) * np.cos(a), np.sin(a)), A_(np.sin(sp) * np.sin(a), np.cos(sp) * np.sin(a), -np.cos(a)))
        Q.append([mq(tri(*at(a)) @ tri(f.d[0], f.b[0]).T) for a in (m, m + p, m + p + d)])
    D, n = thumb(th); f = h.D[4]; Q.append([mq(tri(D[i], n) @ tri(f.d[i], f.b[i]).T) for i in range(3)]); return Q
def frames(h, pose):      # → ตำแหน่ง + หมุน ของจุดย่อยทุกจุด [5 นิ้ว × 15]
    out = []
    for f, Q in zip(h.D, segq(h, pose)):
        q0 = A_(1, 0, 0, 0); C = [h.at_(f, s) for s in f.S]; R = []
        for k in range(15): j, t = divmod(k, 5); a = q0 if j == 0 else Q[j - 1]; R.append(nl(a, Q[j], SM[t]))
        p = C[0].copy(); P = [p]
        for k in range(14): p = p + qmat(nz(R[k] + (R[k + 1] if R[k] @ R[k + 1] > 0 else -R[k + 1]))) @ (C[k + 1] - C[k]); P.append(p)
        out.append((np.array(C), np.array(P), np.array([qmat(q) for q in R])))
    return out
import os; NS = int(os.environ.get('NS', 60)); M0 = float(os.environ.get('M0', 2.8)); S0 = float(os.environ.get('S0', -1.)); S1 = float(os.environ.get('S1', 3.5))
SM = [0, .2, .5, .8, 1]
Hand.at_ = lambda h, f, s: f.J[min(2, max(0, sum(s > x for x in f.sJ[1:3])))] + f.d[min(2, sum(s > x for x in f.sJ[1:3]))] * (s - f.sJ[min(2, sum(s > x for x in f.sJ[1:3]))])
def weights(h, P, E=None):      # น้ำหนักจุด: ไม่เกิน 4 กระดูก · เลขกระดูก = นิ้ว*15 + จุดย่อย
    n = len(P); W = np.zeros((n, 75)); L = [h.loc(f, P) for f in h.D]; s, u, v, d = L[4]; T = h.D[4]; r = np.interp(s, T.sJ, T.r)
    fs = np.stack([L[i][0] for i in range(4)], 1); fd = np.stack([L[i][3] for i in range(4)], 1); own = (fs[np.arange(n), fd.argmin(1)] > 1.9) & (fd.min(1) < 1.6) & (d > fd.min(1) * .9 + .0)
    m = ss(r + M0, r + .1, d) * ss(S0, S1, s); m = np.where((s > 5.2) & (d < r + .5), 1, m); far = ss(5.6, 4.2, s); m = np.where(d > r + .6, m * far, m); m[own] = 0; m = m * ss(-.9, .9, P[:, 1])
    g = np.stack([np.exp(-(L[i][1] / (.85 if i != 3 else .85)) ** 2 * 1.1) for i in range(4)], 1) + 1e-6; e = np.eye(4)[fd.argmin(1)]; k = ss(1.35, 2.0, fs[np.arange(n), fd.argmin(1)])[:, None]; g = g / g.sum(1, keepdims=True) * (1 - k) + e * k; g[own] = e[own]
    def spread(i, s, w):
        S = h.D[i].S; x = np.clip(np.interp(s, S, np.arange(15)), 0, 14); a = np.minimum(x.astype(int), 13); t = x - a; np.add.at(W, (np.arange(n), i * 15 + a), w * (1 - t)); np.add.at(W, (np.arange(n), i * 15 + a + 1), w * t)
    spread(4, s, m); [spread(i, L[i][0], (1 - m) * g[:, i]) for i in range(4)]
    if E is not None:      # เกลาน้ำหนักรอบโคนโป้งและง่ามนิ้วให้ผิวยืดเรียบ
        dg = np.bincount(E.ravel(), minlength=n)[:, None]; q = (ss(4.4, 3.2, s) * (fs.max(1) < 2.6))[:, None] * .5
        ns = max(3, round(NS * min(1, (.36 / np.median(np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1))) ** 2)))
        q = q * ss(-.8, 1.2, P[:, 1])[:, None]
        for _ in range(ns): M = np.zeros_like(W); np.add.at(M, E[:, 0], W[E[:, 1]]); np.add.at(M, E[:, 1], W[E[:, 0]]); W = W + (M / dg - W) * q
    root = W[:, [0, 15, 30, 45, 60]].sum(1); W[:, [0, 15, 30, 45, 60]] = 0; W[:, 0] = root      # จุดแรกของทุกนิ้ว = ฝ่ามือ
    I = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, I, 1); w /= w.sum(1, keepdims=True); return I, w
KM = int(os.environ.get('KM', 6))
class Mush:      # เกลาผิวรอบโคนโป้งหลังดัด (เก็บรายละเอียดเดิมไว้): กันผิวพับซ้อน
    def __init__(s, h, P, E, F, it=None):
        n = len(P); ls, lu, lv, ld = h.loc(h.D[4], P); s.E = E; s.F = F; s.n = n; s.it = max(1, round(KM * min(1, (.36 / np.median(np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1))) ** 2))); s.dg = np.maximum(np.bincount(E.ravel(), minlength=n), 1)[:, None]; s.k = (ss(-1.2, .2, ls) * ss(5.0, 4.0, ls) * ss(3.4, 2.4, ld) * (1 - ss(6.6, 7.4, P[:, 1])) * ss(-.6, .8, P[:, 1]))[:, None]
        b = np.zeros(n); q = {}; [q.__setitem__(e, q.get(e, 0) + 1) for f in F for e in [tuple(sorted((f[i], f[i - 1]))) for i in range(len(f))]]; b[[i for e, c in q.items() if c == 1 for i in e]] = 1; s.k *= 1 - b[:, None]; d = P - s.go(P); lim = .10; s.d = d * np.minimum(1, lim / np.maximum(np.linalg.norm(d, axis=1), 1e-6))[:, None] * (1 - .7 * s.k); s.r = (d - s.d)[:, :]
    def go(s, P):
        for _ in range(s.it): M = np.stack([np.bincount(s.E[:, 0], P[s.E[:, 1], a], s.n) + np.bincount(s.E[:, 1], P[s.E[:, 0], a], s.n) for a in range(3)], 1) / s.dg; P = P + (M - P) * .75 * s.k
        return P
    def fix(s, O, D, M):
        O = s.go(O) + D; N = np.zeros_like(O)
        for k in range(4): a, b, c = O[s.F[:, k]], O[s.F[:, (k + 1) % 4]], O[s.F[:, k - 1]]; np.add.at(N, s.F[:, k], np.cross(b - a, c - a))
        N = nz(N); N *= np.sign((N * M).sum(1).sum()); return O, nz(M + (N - M) * s.k)
def skin(h, P, N, I, w, pose, mush=None):
    fr = frames(h, pose); C = np.concatenate([f[0] for f in fr]); T = np.concatenate([f[1] for f in fr]); R = np.concatenate([f[2] for f in fr]); R[0] = np.eye(3); T[0] = C[0]
    O = np.zeros_like(P); M = np.zeros_like(P)
    for k in range(4): i = I[:, k]; O += w[:, k:k+1] * (T[i] + np.einsum('nab,nb->na', R[i], P - C[i])); M += w[:, k:k+1] * np.einsum('nab,nb->na', R[i], N)
    if mush:
        D = sum(w[:, k:k+1] * np.einsum('nab,nb->na', R[I[:, k]], mush.d) for k in range(4)); return mush.fix(O, D, nz(M))
    return O, nz(M)
def armature(h, o, I, w):      # กระดูกจริงใน Blender + น้ำหนัก (เปิดไฟล์ .blend แล้วดัดได้)
    a = bpy.data.armatures.new('rig'); r = bpy.data.objects.new('rig', a); bpy.context.scene.collection.objects.link(r); bpy.context.view_layer.objects.active = r; bpy.ops.object.mode_set(mode='EDIT'); names = []
    pb = a.edit_bones.new('palm'); pb.head = (0, 0, 0); pb.tail = (0, 5, 0)
    for i, f in enumerate(h.D):
        prev = pb
        for k in range(15):
            nm = f"{'index middle ring little thumb'.split()[i]}_{k:02d}"; names.append(nm); b = a.edit_bones.new(nm); b.head = h.at_(f, f.S[k]); b.tail = h.at_(f, f.S[k + 1]) if k < 14 else h.at_(f, f.sJ[3]); b.parent = prev; b.align_roll(Vector(f.b[k // 5])); prev = b
    bpy.ops.object.mode_set(mode='OBJECT')
    for x in o if isinstance(o, list) else [(o, I, w)]:
        ob, I_, w_ = x; G = [ob.vertex_groups.new(name=n) for n in names]
        for v in range(len(I_)):
            for b, q in zip(I_[v], w_[v]):
                if q > 1e-4: G[b].add([v], float(q), 'REPLACE')
        m = ob.modifiers.new('rig', 'ARMATURE'); m.object = r; ob.parent = r
    return r, names
def key(h, r, names, poses):      # ท่าทั้งหมดเป็นคีย์เฟรม ท่าละ 10 เฟรม
    for t, (nm, p) in enumerate(poses.items()):
        fr = frames(h, p); bpy.context.scene.frame_set(t * 10 + 1); bpy.context.scene.timeline_markers.new(nm, frame=t * 10 + 1)
        for i in range(5):
            C, T, R = fr[i]
            for k in range(15): b = r.pose.bones[names[i * 15 + k]]; M = Matrix.Identity(4); X = Matrix(R[k].tolist()).to_4x4(); X.translation = Vector(T[k]) - X.to_3x3() @ Vector(C[k]); b.rotation_mode = 'QUATERNION'; b.matrix = X @ b.bone.matrix_local; bpy.context.view_layer.update(); b.keyframe_insert('rotation_quaternion'); b.keyframe_insert('location')
