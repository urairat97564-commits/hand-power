# ชุดทำท่าของร่างสถิต: กำหนดมุมกระดูกเป็นแกนของตัวละคร (X ขวา Y หน้า Z บน) แล้วเขียนเป็น Action 30 เฟรม/วินาที
import bpy, math, numpy as np
from mathutils import Vector, Matrix, Quaternion
TAU = math.tau; FPS = 30; A = lambda *v: np.array(v, float); D2R = math.pi / 180
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
def lerp(a, b, k): return a + (b - a) * k
def rv(v):      # เวกเตอร์หมุน (องศา) → เมทริกซ์
    v = np.asarray(v, float) * D2R; a = np.linalg.norm(v)
    if a < 1e-9: return np.eye(3)
    x, y, z = v / a; c, s = math.cos(a), math.sin(a); C = 1 - c; return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
def K(t, *P):      # เส้นโค้งผ่านจุด (เวลา, ค่า) แบบไม่เลยเป้า · ค่าเป็นเลขหรือเวกเตอร์
    T = [p[0] for p in P]; V = [np.asarray(p[1], float) for p in P]
    if t <= T[0]: return V[0]
    if t >= T[-1]: return V[-1]
    i = next(j for j in range(len(T) - 1) if t < T[j + 1]); d = lambda j: (V[j + 1] - V[j]) / (T[j + 1] - T[j])
    def m(j):
        if j == 0 or j == len(T) - 1: return V[0] * 0
        a, b = d(j - 1), d(j); return np.where(a * b > 0, 2 * a * b / np.where(np.abs(a + b) < 1e-9, 1, a + b), 0)
    h = T[i + 1] - T[i]; u = (t - T[i]) / h; return V[i] * (2 * u ** 3 - 3 * u * u + 1) + m(i) * h * (u ** 3 - 2 * u * u + u) + V[i + 1] * (3 * u * u - 2 * u ** 3) + m(i + 1) * h * (u ** 3 - u * u)
class Rig:
    def __init__(s, ob):
        s.ob = ob; b = ob.data.bones; s.N = []; q = [x for x in b if x.parent is None]
        while q: x = q.pop(0); s.N.append(x.name); q += list(x.children)
        s.P = {n: (b[n].parent.name if b[n].parent else None) for n in s.N}; s.H = {n: np.array(b[n].head_local) for n in s.N}; s.T = {n: np.array(b[n].tail_local) for n in s.N}; s.B = {n: np.array(b[n].matrix_local.to_3x3()) for n in s.N}; s.root = s.N[0]
    # L = {กระดูก: เมทริกซ์หมุนเทียบแม่ ในแกนตัวละคร} → หมุนรวมและตำแหน่งข้อ
    def fk(s, L, loc=(0, 0, 0)):
        G, X = {}, {}
        for n in s.N:
            l = L.get(n); p = s.P[n]; l = np.eye(3) if l is None else l
            if p is None: G[n] = l; X[n] = s.H[n] + np.asarray(loc)
            else: G[n] = G[p] @ l; X[n] = X[p] + G[p] @ (s.H[n] - s.H[p])
        return G, X
    def tip(s, G, X, n): return X[n] + G[n] @ (s.T[n] - s.H[n])
    # f(t วินาที, เฟรม) → (L, ตำแหน่ง root) · loop: เฟรมสุดท้าย = เฟรมแรก
    def action(s, name, sec, f, loop=False):
        n = max(2, round(sec * FPS)); F = [f(i / FPS, i / n) for i in range(n + (0 if loop else 1))]
        if loop: F.append(F[0])
        old = bpy.data.actions.get(name)
        if old: bpy.data.actions.remove(old)
        ac = bpy.data.actions.new(name); ac.use_fake_user = True; ob = s.ob; ob.animation_data_create(); ob.animation_data.action = ac; m = len(F); fr = np.arange(1, m + 1, dtype=float)
        def curve(path, idx, v, grp): c = ac.fcurve_ensure_for_datablock(ob, path, index=idx, group_name=grp); c.keyframe_points.add(m - len(c.keyframe_points)); c.keyframe_points.foreach_set('co', np.c_[fr, v].ravel()); c.keyframe_points.foreach_set('interpolation', np.ones(m, int)); c.update()
        used = set().union(*[set(x[0]) for x in F])
        for b in s.N:
            pb = ob.pose.bones[b]; pb.rotation_mode = 'QUATERNION'
            if b not in used and b != s.root: continue
            Q = np.zeros((m, 4)); last = None
            for i, (L, loc) in enumerate(F):
                l = L.get(b); q = Quaternion() if l is None else Matrix((s.B[b].T @ l @ s.B[b]).tolist()).to_quaternion()
                if last is not None and q.dot(last) < 0: q.negate()
                last = q; Q[i] = q[:]
            for j in range(4): curve(f'pose.bones["{b}"].rotation_quaternion', j, Q[:, j], b)
            if b == s.root:
                Z = np.array([s.B[b].T @ np.asarray(loc, float) for _, loc in F])
                for j in range(3): curve(f'pose.bones["{b}"].location', j, Z[:, j], b)
        ac.use_frame_range = True; ac.frame_start, ac.frame_end = 1, m; ac.use_cyclic = loop; return ac
# กระดูกสันหลังยาว: G(i) = ทิศรวมของข้อ i, ยึดข้อ anchor ไว้ที่ตำแหน่ง pos → มุมเทียบแม่ + ตำแหน่ง root
def spine(rig, names, G, anchor, pos):
    L, p = {}, None
    for i, n in enumerate(names): L[n] = G[i] if p is None else p.T @ G[i]; p = G[i]
    k = names.index(anchor); x = np.asarray(pos, float)
    for i in range(k, 0, -1): x = x - G[i - 1] @ (rig.H[names[i]] - rig.H[names[i - 1]])
    return L, x - rig.H[names[0]]
def mir(v): return A(v[0], -v[1], -v[2])
def both(L, n, v, vl=None): L[n + '.R'] = rv(v); L[n + '.L'] = rv(mir(v) if vl is None else mir(vl))
# วางตัวยาวบนเส้นทาง: C = จุดตามเส้นจากหัวไปหาง (ระยะรวมต้องยาวพอ) · up0 = ทิศหลังที่หัว · want(i) = ทิศหลังที่อยากได้ แรงดึง k
def lay(rig, names, C, up0, want, k=.25, tail=None):
    C = np.asarray(C, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; H_ = [rig.H[n] for n in names] + [rig.T[names[-1]]]; x = C[0].copy(); s = 0; G = []; u = np.asarray(up0, float); at = lambda q: np.array([np.interp(q, d, C[:, j]) for j in range(3)]); P0 = x.copy()
    for i in range(len(names)):
        l = np.linalg.norm(H_[i + 1] - H_[i]); s2 = s + l
        for _ in range(4): p = at(s2); s2 += l - np.linalg.norm(p - x)
        t = p - x; t /= np.linalg.norm(t); w = np.asarray(want(i, t, x), float); u = u - t * (u @ t); u = u / np.linalg.norm(u) + w * k; u = u - t * (u @ t); u /= np.linalg.norm(u); y = -t; G.append(np.stack([np.cross(y, u), y, u], 1)); x = x + t * l; s = s2
    L, p = {}, None
    for n, g in zip(names, G): L[n] = g if p is None else p.T @ g; p = g
    return L, P0 - rig.H[names[0]], G
def crv(P, n=160):      # เส้นโค้งนุ่มผ่านจุด
    from scipy.interpolate import CubicSpline
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .5)]; return CubicSpline(d, P)(np.linspace(0, d[-1], n))
