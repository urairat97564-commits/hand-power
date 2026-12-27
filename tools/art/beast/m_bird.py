# นก: ลำตัว หัว หาง ขา ปีกหุบ (กระดูก fold) และปีกกางสองท่อน — เกมสลับด้วยขนาดกระดูก
from beast import *
def m(*v): return A(*v)
NB = ['body', 'neck', 'head', 'jaw', 'tail', 'fold', 'wL1', 'wL2', 'wR1', 'wR2', 'legL', 'legR', 'footL', 'footR']; PB = [None, 'body', 'neck', 'head', 'body', 'body', 'body', 'wL1', 'body', 'wR1', 'body', 'body', 'legL', 'legR']
def bones(p):      # p: จุดหลักของนกแต่ละแบบ
    f = lambda v: A(-v[0], v[1], v[2]); H = dict(body=(p['b0'], p['b1']), neck=(p['b1'], p['hd']), head=(p['hd'], p['bk']), jaw=(p['hd'] * .4 + p['bk'] * .6 - A(0, 0, .002), p['bk'] - A(0, 0, .002)), tail=(p['t0'], p['t1']), fold=(p['b0'] + A(0, 0, .5 * (p['t0'][2] - p['b0'][2])), p['t0']))
    H['wL1'] = (p['w0'], p['w1']); H['wL2'] = (p['w1'], p['w2']); H['wR1'] = (f(p['w0']), f(p['w1'])); H['wR2'] = (f(p['w1']), f(p['w2'])); H['legL'] = (p['l0'], p['l1']); H['legR'] = (f(p['l0']), f(p['l1'])); H['footL'] = (p['l1'], p['l2']); H['footR'] = (f(p['l1']), f(p['l2']))
    return [(n, q, A(*H[n][0]), A(*H[n][1])) for n, q in zip(NB, PB)]
def part(S, sm, n): V, Q = S.mesh(sm); reset(); o = obj('p', V, Q); decim(o, n); v, f = arr(o); return v, f, vn(V, np.concatenate([Q[:, :3], Q[:, [0, 2, 3]]])), V
def wing(p, sg, th, n=(6, 12)):      # ปีกกาง: ผิวโค้งบนล่าง ขอบหลังหยักเป็นขนปีก
    w0, w1, w2 = p['w0'], p['w1'], p['w2']; nu, nv = 18, 4; pts = []; L = np.linalg.norm(w1 - w0); T = L + np.linalg.norm(w2 - w1); ch = p['chord']
    for i in range(nu + 1):
        u = i / nu; d = u * T; c = w0 + (w1 - w0) * (d / L) if d < L else w1 + (w2 - w1) * ((d - L) / (T - L)); k = ch * (1 - .15 * u) * (1 - ss(.62, 1.0, u) * .72); ed = .10 * ch * abs(((u * 9) % 1) - .5) * (.4 + u); lead = .24 * ch * (1 - u)
        for j in range(nv + 1): v = j / nv; pts.append(c + A(0, lead - v * k - (ed if j == nv else 0) - .25 * ch * u * u, .10 * ch * math.sin(math.pi * min(1, v * 1.4 + .08)) * (1 - .5 * u)))
    P = np.array(pts); id = lambda i, j: i * (nv + 1) + j; F = [];
    for i in range(nu):
        for j in range(nv): a, b, c, d = id(i, j), id(i + 1, j), id(i + 1, j + 1), id(i, j + 1); F += [(a, d, c), (a, c, b)]
    F = np.array(F); n0 = len(P); th_ = np.array([th * (1 - j / nv) for i in range(nu + 1) for j in range(nv + 1)]); Pb = P - np.c_[np.zeros((n0, 2)), th_ + .0006]; V = np.concatenate([P, Pb]); F = np.concatenate([F, F[:, ::-1] + n0]); W = np.zeros((len(V), len(NB))); a = np.tile([ss(.36, .56, i / nu) for i in range(nu + 1) for j in range(nv + 1)], 2); s = 'L' if sg > 0 else 'R'; W[:, NB.index('w' + s + '1')] = 1 - a; W[:, NB.index('w' + s + '2')] = a
    if n0 and np.cross(P[id(1, 0)] - P[0], P[id(0, 1)] - P[0])[2] > 0: F = F[:, ::-1]
    if sg < 0: V = V * A(-1, 1, 1); F = F[:, ::-1]
    return V, F, W
def one(n, k): W = np.zeros((n, len(NB))); W[:, NB.index(k)] = 1; return W
def tube(P, r, n=5):
    V, F = [], []; P = [A(*q) for q in P]
    for i, q in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); a = np.cross(d, [1., 0, 0]) if abs(d[0]) < .9 else np.cross(d, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(d, a); V += [q + r[i] * (a * math.cos(TAU * j / n) + b * math.sin(TAU * j / n)) for j in range(n)]
    for i in range(len(P) - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; F += [(a, b, b + n), (a, b + n, a + n)]
    V.append(P[-1] + d * r[-1] * .5); e = len(V) - 1; F += [((len(P) - 1) * n + j, (len(P) - 1) * n + (j + 1) % n, e) for j in range(n)]; return np.array(V), np.array(F)
def legsv(p, r, web=False, up=True):      # ขาและนิ้วเท้า (หน้า 3 หลัง 1)
    R = []
    for s in ('L', 'R'):
        q = (lambda v: A(*v)) if s == 'L' else (lambda v: A(-v[0], v[1], v[2])); a, b, c = q(p['l0']), q(p['l1']), q(p['l2']); v, f = tube([a, a * .5 + b * .5, b], [r * 1.5, r, r]); R.append((v, f, one(len(v), 'leg' + s))); l = np.linalg.norm(A(*p['l2']) - A(*p['l1']))
        for an in (-.55, 0, .55, math.pi): d = A(math.sin(an), math.cos(an), 0) * l * (1 if an < 3 else .6); v, f = tube([b, b + d * .55 + A(0, 0, r * .15), b + d], [r, r * .85, r * .5], 4); R.append((v, f, one(len(v), 'foot' + s)))
        if web: d = [b + A(math.sin(an), math.cos(an), 0) * l * .96 for an in (-.55, -.2, 0, .2, .55)]; d[1] = d[1] * .88 + b * .12; d[3] = d[3] * .88 + b * .12; v = np.array([b] + d); f = np.array([(0, i, i + 1) for i in range(1, 5)]); v2 = np.concatenate([v, v - A(0, 0, .0008)]); R.append((v2, np.concatenate([f[:, ::-1], f + 6]), one(12, 'foot' + s)))
    return R
def build(name, p, body, fold, tail, col, coats, tris, legr, eye, web=False, far=300, tex=256, wings=True):
    B = bones(p); ex = []
    for S, bn, n in ((fold, 'fold', tris[1]), (tail, 'tail', tris[2])):
        v, f, *_ = part(S, 1, n); ex.append((v, f, one(len(v), bn)))
    if wings: ex += [(*wing(p, 1, .004 * p['sz'] / .1),), (*wing(p, -1, .004 * p['sz'] / .1),)]
    ex += legsv(p, legr, web); V, Q = body.mesh(2)
    # น้ำหนัก: ลำตัว-คอ-หัว ไล่ตามแนวคอ (ไม่ใช้แบบอัตโนมัติ)
    import beast; ax = p['hd'] - p['b1']; L = np.linalg.norm(ax); bk = A(*p['bk'])
    def w(o, B_): v = arr(o)[0]; t = (v - p['b1']) @ ax / (L * L); W = np.zeros((len(v), len(NB))); a = ss(-.45, .25, t); b = ss(.45, 1.0, t); W[:, 0] = 1 - a; W[:, 1] = a * (1 - b); W[:, 2] = a * b; ad = bpy.data.armatures.new('rig'); ao = bpy.data.objects.new('rig', ad); bpy.context.scene.collection.objects.link(ao); act(ao); bpy.ops.object.mode_set(mode='EDIT'); [ (lambda e: (setattr(e, 'head', Vector(h)), setattr(e, 'tail', Vector(t_)), setattr(e, 'parent', ad.edit_bones[q] if q else None)))(ad.edit_bones.new(n)) for n, q, h, t_ in B_]; bpy.ops.object.mode_set(mode='OBJECT'); return W, ao
    beast.autow = w; beast.finish(name, V, Q, B, eye, (tris[0], far), col, coats, p['sz'] * .10, p['sz'] * .014, tex, ex)
