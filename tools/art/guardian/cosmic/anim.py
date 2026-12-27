# ท่าของเจ้าแห่งจักรวาล: ลอยไร้น้ำหนัก สง่า · สะโพก/อกนำ แขนตาม ข้อมือนิ้วมาท้ายสุด · ผ้าเป็นคลื่นตามหลัง · วงแหวนหมุน+เอียงหลบ
# python anim.py = เปิด cosmic.blend สร้างท่าใหม่แล้วบันทึก (build.py เรียก build(ob) ให้อยู่แล้ว)
import os, sys, math, numpy as np
HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import bpy
from mathutils import Matrix, Quaternion, Vector
from gkit import Rig, K, rv, TAU, A, FPS
import body as B
LEN = dict(float=4.0, gather=1.8, beam=1.6, palm=1.3, open=1.6); LOOP = ('float', 'beam')
BALL = A(0, .55, .03)
PAUL = [.18, 24.]      # เกราะไหล่ตามแขน: สัดส่วน, องศาสูงสุด      # ศูนย์ลูกพลังเทียบหัวกระดูก chest (แกนของอก)
RINGN = {}
def qm(M): return Matrix(np.asarray(M).tolist()).to_quaternion()
def mq(q): return np.array(q.to_matrix())
def nz(v): return v / np.linalg.norm(v)
def part(M, k, cap=999.):
    ax, an = qm(M).to_axis_angle(); an = (an + math.pi) % TAU - math.pi; an = max(-math.radians(cap), min(math.radians(cap), an * k)); return mq(Quaternion(ax, an))
def frame(d, pole):
    d = nz(d); p = nz(pole - d * (pole @ d)); return np.stack([d, p, np.cross(d, p)], 1)
def rot(bend=0, side=0, twist=0): return rv((0, 0, twist)) @ rv((-bend, 0, 0)) @ rv((0, side, 0))      # bend + = ก้มหน้า · twist + = ไหล่ขวาไปหน้า
# ---------- พารามิเตอร์ท่า (ข้างซ้ายเขียนแบบข้างขวา) ----------
# lg = (ยกต้นขาไปหน้า, กางออก, งอเข่า, กดปลายเท้า) · h = ตำแหน่งข้อมือเทียบอก · u = ทิศนิ้ว · p = หันฝ่ามือ · cu งอนิ้ว · sn กางนิ้ว
F0 = dict(rp=(0, 0, .13), hips=(0, -3, 4), sp=(-3, 3, -5), hd=(3, 3, 6), lgR=(3, 3, 12, 34), lgL=(24, 3, 56, 42), clR=(0, -2, 0), clL=(0, 0, 0),
          hR=(.74, .07, -.36), hL=(.64, .22, -.24), poR=(.5, -1, -.1), poL=(.6, -1, -.2), uR=(.50, .28, -.82), uL=(.42, .55, -.72), pR=(-.45, .85, .25), pL=(-.55, .65, .5), cuR=12, cuL=18, snR=7, snL=5,
          fl=14, sd=4, amp=6, rb=6, wl=38)
F0 = {k: np.asarray(v, float) for k, v in F0.items()}
def P(base=F0, **kw): d = dict(base); d.update({k: np.asarray(v, float) for k, v in kw.items()}); return d
LAG = dict(lgR=.05, lgL=.09, clR=.03, clL=.05, hR=.07, hL=.11, poR=.07, poL=.11, uR=.13, uL=.17, pR=.12, pL=.16, cuR=.18, cuL=.22, snR=.18, snL=.22, hd=.04, fl=.06, sd=.08, rb=.1, amp=.05)
def keys(T, start, end, *mid):      # คีย์กลางเลื่อนช้าตามลำดับอวัยวะ (หัวท้ายตรงเป๊ะ)
    tr = {k: [(0., start[k])] for k in F0}
    for t, d in mid:
        for k, v in d.items(): tr[k].append((min(T - .06, t + LAG.get(k, 0)), np.asarray(v, float)))
    for k in F0: tr[k].append((T, end[k]))
    return lambda t: {k: K(t, *tr[k]) for k in F0}
def floatp(t):
    u = t / LEN['float']; w = lambda lag=0.: math.sin(TAU * (u - lag)) - math.sin(-TAU * lag); d = dict(F0)
    d['rp'] = F0['rp'] + A(.010 * w(.2), .008 * w(.1), .030 * w()); d['sp'] = F0['sp'] + A(2.0 * w(.08), 1.2 * w(.3), 2.0 * w(.15)); d['hips'] = F0['hips'] + A(0, 1.0 * w(.25), 1.5 * w(.05)); d['hd'] = F0['hd'] + A(2.5 * w(.22), 1.0 * w(.3), 4 * w(.35))
    d['lgR'] = F0['lgR'] + A(2.5 * w(.18), 0, 4 * w(.24), 3 * w(.3)); d['lgL'] = F0['lgL'] + A(3 * w(.28), 0, 5 * w(.34), 3 * w(.4))
    for s, o in (('R', 0.), ('L', .12)):
        d['h' + s] = F0['h' + s] + A(.018 * w(.2 + o), .012 * w(.3 + o), .030 * w(.22 + o)); d['u' + s] = F0['u' + s] + A(.05 * w(.33 + o), .08 * w(.36 + o), 0); d['cu' + s] = F0['cu' + s] + 6 * w(.42 + o)
    return d
def poses():
    f = floatp(0)
    hold = P(f, rp=(0, .03, .12), hips=(3, 0, 0), sp=(10, 0, 0), hd=(20, -3, 0), lgR=(-8, 5, 30, 40), lgL=(26, 4, 64, 44), clR=(0, 0, 8), clL=(0, 0, 8),
             hR=(.31, .470, .115), hL=(.31, .465, -.065), poR=(1, -.45, -.35), poL=(1, -.4, -.65), uR=(.06, .8, .6), uL=(.06, .8, -.6), pR=(-.75, .66, -.15), pL=(-.75, .66, .15), cuR=7, cuL=8, snR=13, snL=12, fl=34, sd=14, amp=9, rb=30, wl=50)
    beam = P(hold, rp=(0, .03, .12), sp=(10, 0, 0), hd=(2, 0, 0), lgR=(-8, 5, 30, 40), lgL=(26, 4, 64, 44), clR=(0, -4, 16), clL=(0, -2, 16),
             hR=(.045, .650, .120), hL=(.045, .645, -.060), poR=(1, -.3, -.15), poL=(1, -.3, -.55), uR=(.05, -.02, 1), uL=(.05, .22, -.97), pR=(0, 1, .02), pL=(0, .97, .22), cuR=6, cuL=6, snR=18, snL=18, fl=34, sd=14, amp=9, rb=30, wl=90)
    wind = P(f, rp=(.03, -.06, .10), hips=(0, -2, -9), sp=(-7, 3, -26), hd=(6, -4, 22), lgR=(-12, 6, 38, 40), lgL=(30, 2, 52, 36), clR=(0, -6, -14), clL=(0, -2, 8),
             hR=(.66, -.04, -.08), hL=(.36, .50, -.04), poR=(1, -.6, .1), poL=(.9, -.5, -.6), uR=(.05, .35, .94), uL=(-.1, .95, .1), pR=(-.15, 1, -.3), pL=(-.7, .1, -.7), cuR=26, cuL=14, snR=2, snL=6, fl=10, sd=8, amp=5, rb=8)
    push = P(wind, rp=(-.01, .13, .12), hips=(7, 2, 8), sp=(13, -3, 21), hd=(-6, 3, -17), lgR=(-18, 5, 44, 46), lgL=(34, 3, 62, 42), clR=(0, -6, 24), clL=(0, 0, -16),
             hR=(.71, .65, .20), hL=(.62, -.36, -.18), poR=(1, -.3, -.5), poL=(.6, -1, .1), uR=(.06, .10, .99), uL=(.45, -.6, -.66), pR=(.48, .87, -.09), pL=(-.4, .5, -.75), cuR=-6, cuL=10, snR=19, snL=9, fl=42, sd=16, amp=10, rb=40, wl=82)
    wide = P(f, rp=(0, -.02, .20), hips=(-2, -3, 3), sp=(-20, 3, -3), hd=(-20, 3, 4), lgR=(-7, 5, 16, 46), lgL=(46, 6, 90, 46), clR=(0, 0, -8), clL=(0, 0, -8),
             hR=(.99, -.08, .57), hL=(.97, -.08, .50), poR=(.3, -.5, -1), poL=(.3, -.45, -1), uR=(.90, -.06, .42), uL=(.92, -.04, .38), pR=(-.42, .2, .89), pL=(-.40, .25, .88), cuR=-4, cuL=2, snR=19, snL=17, fl=30, sd=26, amp=9, rb=26, wl=38)
    return f, hold, beam, wind, push, wide
def params():
    f, hold, beam, wind, push, wide = poses()
    g = keys(1.8, f, hold,
        (.34, dict(rp=(0, -.01, .16), sp=(-9, 0, 0), hd=(-6, 0, 0), hR=(.80, .10, -.02), hL=(.78, .14, -.08), uR=(.9, .3, -.2), uL=(.9, .35, -.3), pR=(-.3, .95, 0), pL=(-.3, .95, 0), cuR=0, cuL=2, snR=14, snL=13, fl=24, sd=16)),
        (.86, dict(rp=(0, .01, .14), sp=(2, 0, 0), clR=(0, 0, 0), clL=(0, 0, 0), hR=(.66, .48, .06), hL=(.64, .48, 0), uR=(.3, .95, .1), uL=(.3, .95, -.1), pR=(-1, .2, 0), pL=(-1, .2, 0))),
        (1.34, dict(rp=(0, .025, .115), sp=(11.5, 0, 0), hd=(22, -3, 0), hR=(.43, .43, .085), hL=(.43, .42, -.035))))
    def bm(t):
        u = t / LEN['beam']; d = dict(beam); j = math.sin(TAU * 12 * u); j2 = math.sin(TAU * 11 * u + 1); br = math.sin(TAU * u)
        d['rp'] = beam['rp'] + A(0, .006 * j2, .012 * br); d['sp'] = beam['sp'] + A(.5 * j, 0, .35 * j2); d['hR'] = beam['hR'] + A(.003 * j2, .004 * j, .004 * j); d['hL'] = beam['hL'] + A(.003 * j, .004 * j2, -.004 * j)
        d['lgR'] = beam['lgR'] + A(2 * br, 0, 3 * br, 0); d['lgL'] = beam['lgL'] + A(-2 * br, 0, -3 * br, 0); return d
    pm = keys(1.3, f, f,
        (.24, {k: wind[k] for k in F0}),
        (.50, {k: push[k] for k in F0}),
        (.68, dict({k: push[k] for k in F0}, rp=A(-.01, .15, .12), sp=A(14.5, -3, 23), hR=A(.715, .655, .19))),
        (.98, dict(rp=(0, .04, .125), sp=(2, 1, 2), hR=(.55, .42, -.08), hL=(.66, .06, -.26), uR=(.2, .8, .1), pR=(-.3, .9, -.2))))
    op = keys(1.6, f, wide,
        (.26, dict(rp=(0, .02, .09), sp=(8, 0, -3), hd=(14, 0, 3), hR=(.52, .30, -.28), hL=(.48, .34, -.22), cuR=26, cuL=28, snR=0, snL=0, fl=12, sd=2)),
        (.78, dict(rp=(0, -.01, .18), sp=(-10, 2, -3), hd=(-10, 3, 4), clR=(0, 0, -8), clL=(0, 0, -8))),
        (.90, dict(hR=(1.02, .06, .24), hL=(1.0, .08, .18), clR=(0, 0, -8), clL=(0, 0, -8))),
        (1.20, dict(clR=(0, 0, -8), clL=(0, 0, -8), sp=(-22, 3, -3), hd=(-22, 3, 4), rp=(0, -.025, .215), hR=(1.00, -.08, .58), hL=(.98, -.08, .51))))
    return dict(float=floatp, gather=g, beam=bm, palm=pm, open=op)
# ---------- พารามิเตอร์ → มุมกระดูก ----------
class Body:
    def __init__(s, ob):
        s.ob = ob; s.R = Rig(ob)
    def ik(s, L, up, lo, end, target, pole, loc, soft=.08):
        R = s.R; G, X = R.fk(L, loc); a, b, e = R.H[up], R.H[lo], R.H[end]; l1, l2 = np.linalg.norm(b - a), np.linalg.norm(e - b); S = X[up]; u = target - S; d = np.linalg.norm(u); u = u / d; k = l1 + l2 - soft * 2
        if d > k: d = k + soft * 1.9 * (1 - math.exp(-(d - k) / (soft * 1.9)))
        d = d if d > .42 else .30 + .12 * math.exp((d - .42) / .12); ca = max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))); v = nz(pole - u * (pole @ u)); E = S + u * ca * l1 + v * math.sqrt(1 - ca * ca) * l1; W = S + u * d
        nn = np.cross(u, v); n0 = np.cross(nz(e - a), A(0, -1, 0)); Gu = frame(E - S, nn) @ frame(b - a, n0).T; Gl = frame(W - E, nn) @ frame(e - b, n0).T; L[up] = G[R.P[up]].T @ Gu; L[lo] = Gu.T @ Gl; return Gl
    def solve(s, p, ph, amp_t=1.):      # ph = เฟสคลื่นผ้า (เรเดียน)
        R = s.R; H = R.H; L = {}; loc = p['rp'] + A(0, 0, .03); L['hips'] = rot(*p['hips']); bend, side, tw = p['sp']
        for n in ('spine1', 'spine2', 'chest'): L[n] = rot(bend / 3, side / 3, tw / 3)
        hp_, hroll, hyaw = p['hd']; L['neck'] = rot(hp_ * .4, hroll * .4, hyaw * .4); L['head'] = rot(hp_ * .6, hroll * .6, hyaw * .6)
        legs = {}
        for sd, g in (('R', 1), ('L', -1)):
            n = lambda q: f'{q}.{sd}'; M = A(g, 1, 1); mr = lambda v: A(v[0], v[1] * g, v[2] * g)
            pitch, out, knee, toe = p['lg' + sd]; L[n('thigh')] = rv((pitch, -out * g, 0)); L[n('shin')] = rv((-knee, 0, 0)); L[n('foot')] = rv((-toe * .72, 0, 0)); L[n('toe')] = rv((-toe * .28, 0, 0)); legs[sd] = (pitch, knee)
            L[n('clavicle')] = rv(mr(p['cl' + sd])); G, X = R.fk(L, loc)
            tgt = X['chest'] + G['chest'] @ (p['h' + sd] * M); pole = G['chest'] @ (nz(p['po' + sd]) * M)
            Gl = s.ik(L, n('shoulder'), n('elbow'), n('wrist'), tgt, pole, loc); L[n('twist')] = np.eye(3); L[n('wrist')] = np.eye(3)
            u = G['chest'] @ (nz(p['u' + sd]) * M); q = G['chest'] @ (nz(p['p' + sd]) * M); Gh = frame(u, q) @ frame(B.HU * M, B.HPn * M).T
            rel = Gl.T @ Gh; qq = qm(rel)
            if qq.w < 0: qq.negate()
            a = nz(H[n('wrist')] - H[n('elbow')]); pr = A(qq.x, qq.y, qq.z) @ a; tq = Quaternion((qq.w, *(a * pr))); tq.normalize(); ax, an = tq.to_axis_angle(); an = (an + math.pi) % TAU - math.pi; sgn = 1 if np.dot(ax, a) >= 0 else -1; an *= sgn
            sw = mq(Quaternion(Vector(a), an)).T @ rel      # ส่วนงอข้อมือ (ไม่รวมบิด) จำกัดไว้ไม่ให้พับ
            sw = part(sw, 1., float(p['wl'])); tw_ = max(-math.radians(150), min(math.radians(150), an)); L[n('elbow')] = L[n('elbow')] @ mq(Quaternion(Vector(a), tw_ * .22)); L[n('twist')] = mq(Quaternion(Vector(a), tw_ * .43)); L[n('wrist')] = mq(Quaternion(Vector(a), tw_ * .35)) @ sw
            # นิ้ว
            hu, hn, hs = B.HU * M, B.HPn * M, B.HS * M; curl = nz(np.cross(hu, hn)); spr = nz(np.cross(hu, hs)); cu, sn = float(p['cu' + sd]), float(p['sn' + sd])
            for fn, k, c in (('index', .9, .75), ('mid', .15, 1.0), ('pinky', -1.0, 1.25)):
                L[n(fn + '1')] = rv(spr * sn * k) @ rv(curl * cu * c * .6); L[n(fn + '2')] = rv(curl * cu * c * .9); L[n(fn + '3')] = rv(curl * cu * c * .8)
            L[n('thumb1')] = rv(spr * sn * .5) @ rv(curl * cu * .2); L[n('thumb2')] = rv(curl * cu * .4); L[n('thumb3')] = rv(curl * cu * .45)
            G, X = R.fk(L, loc); d0 = nz(H[n('elbow')] - H[n('shoulder')]); d1 = nz(G[n('clavicle')].T @ (X[n('elbow')] - X[n('shoulder')])); L[n('pauldron')] = part(mq(Vector(d0).rotation_difference(Vector(d1))), PAUL[0], PAUL[1])
        # ผ้า: บานหลัง + คลื่นหน่วงตามข้อ
        fl, spd, amp, rb = float(p['fl']), float(p['sd']), float(p['amp']), float(p['rb']); back = max(0., max(k - t for t, k in legs.values())); hipb = p['hips'][0]
        fl = fl + .28 * back + .6 * max(0, hipb); tot = bend + p['hips'][0]
        for sd, g, o in (('R', 1, 0.), ('L', -1, .9)):
            for i, k in enumerate((.42, .26, .15, .11, .06)):
                w = math.sin(ph - i * .95 - o) ; w2 = math.sin(ph - i * .8 - o * 2 + 1.7)
                L[f'cape{i + 1}.{sd}'] = rv((-(fl * k + amp * (.25 + .17 * i) * w * (.4 if i == 0 else 1)), -g * (spd * (.5 if i == 0 else .18) + amp * .28 * w2), g * amp * .25 * w2))
            for i, k in enumerate((.5, .25, .15, .1)):
                w = math.sin(ph - i * 1.15 - o - 1.0); w2 = math.sin(ph - i * 1.0 - o + .8)
                L[f'ribbon{i + 1}.{sd}'] = rv((-((rb + max(0, -tot) * 1.3) * k + amp * (.35 + .25 * i) * w), -g * (spd * .35 * k + amp * (.3 + .2 * i) * w2), 0))
        fr = max(0., max(t for t, k in legs.values())) * .75
        L['front1'] = rv((fr + .15 * amp * math.sin(ph), 0, 0)); L['front2'] = rv((-fr * .35 + .35 * amp * math.sin(ph - 1.1), 0, 0)); L['front3'] = rv((-fr * .2 + .5 * amp * math.sin(ph - 2.2), 0, 0))
        L['crown'] = rv((1.2 * math.sin(ph - .6), 0, 0))
        return L, loc
CYC = dict(float=2, gather=1, beam=2, palm=1, open=1); SPIN = dict(float=(1, -1, 2), gather=(1, -1, 1), beam=(1, -1, 1), palm=(1, -1, 1), open=(1, -1, 1))
def ease(F, loop, lim=6.5):      # เกลี่ยเฉพาะช่วงที่ความเร็วหมุนเปลี่ยนกระชาก (หัวท้ายตรึง)
    m = len(F)
    for b in list(F[0][0]):
        Q = [qm(F[i][0][b]) for i in range(m)]
        for i in range(1, m):
            if Q[i].dot(Q[i - 1]) < 0: Q[i].negate()
        q = np.array([x[:] for x in Q]); changed = False
        for it in range(400):
            v = []
            for i in range(m if loop else m - 1):
                r = Quaternion(q[i]).inverted() @ Quaternion(q[(i + 1) % m])
                if r.w < 0: r.negate()
                ax, an = r.to_axis_angle(); v.append(np.array(ax) * math.degrees(an))
            v = np.array(v); acc = np.linalg.norm(v - np.roll(v, 1, 0), axis=1)
            if not loop: acc[0] = 0
            bad = np.nonzero(acc > lim)[0]
            if not len(bad): break
            idx = {(i + d) % len(q) for i in bad for d in (-1, 0, 1)}; old = q.copy(); changed = True
            for i in idx:
                if not loop and (i <= 0 or i >= m - 1): continue
                t = old[(i - 1) % m] * (1 if old[(i - 1) % m] @ old[i] > 0 else -1) + 2 * old[i] + old[(i + 1) % m] * (1 if old[(i + 1) % m] @ old[i] > 0 else -1); q[i] = t / np.linalg.norm(t)
        if changed:
            for i in range(m): F[i][0][b] = mq(Quaternion(q[i]))
def frames(bd):
    out = {}
    for name, fn in params().items():
        T = LEN[name]; n = round(T * FPS); m = n if name in LOOP else n + 1; F = []
        for i in range(m):
            t = i / FPS; u = t / T; F.append(bd.solve(fn(t), TAU * CYC[name] * u))
        ease(F, name in LOOP); out[name] = F
    return out
# ---------- วงแหวน: หาแนวเอียงต่อเฟรมให้ห่างตัว ≥ 1 ซม. แบบต่อเนื่อง ----------
class Skin:
    def __init__(s, ob):
        me = bpy.data.objects['cosmic_h']; g = {x.index: x.name for x in me.vertex_groups}; n = len(me.data.vertices); V = np.zeros(n * 3); me.data.vertices.foreach_get('co', V); s.V = V.reshape(-1, 3)
        thin = np.zeros(n, bool)
        for p in me.data.polygons:
            if me.data.materials[p.material_index].name.startswith('thin'): thin[list(p.vertices)] = True
        s.W = {}
        for v in me.data.vertices:
            for q in v.groups: s.W.setdefault(g[q.group], np.zeros(n))[v.index] = q.weight
        s.thin = thin
    def pose(s, R, L, loc, mask):
        G, X = R.fk(L, loc); out = np.zeros((mask.sum(), 3)); V = s.V[mask]
        for b, w in s.W.items():
            w = w[mask]; j = w > 0
            if j.any(): out[j] += w[j, None] * ((V[j] - R.H[b]) @ G[b].T + X[b])
        return out, G, X
def ringdim(k):      # ศูนย์กลาง แกน รัศมีใน/นอก ครึ่งกว้างตามแกน
    o = bpy.data.objects[f'ring{k}']; V = np.array([v.co[:] for v in o.data.vertices]); _, _, vt = np.linalg.svd(V - V.mean(0)); n = vt[2]
    b = bpy.data.objects['rig'].data.bones[f'ring{k}']; bn = nz(np.array(b.tail_local) - np.array(b.head_local)); n = n if n @ bn > 0 else -n; h = V @ n; r = np.linalg.norm(V - h[:, None] * n, axis=1)
    return np.array(b.head_local), bn, r.min(), r.max(), np.abs(h).max()
def clear(Q, N, rin, rout, hw):      # ระยะต่ำสุดจากจุด Q (เทียบศูนย์วง) ถึงแถบวงแหวนแกน N (หลายแกนได้)
    N = np.atleast_2d(N)
    if not len(Q): return np.full(len(N), 9.)
    r2 = (Q * Q).sum(1); out = []
    for c in range(0, len(N), 200):
        h = Q @ N[c:c + 200].T; rho = np.sqrt(np.maximum(r2[:, None] - h * h, 0)); dr = np.maximum(np.maximum(rin - rho, rho - rout), 0); dh = np.maximum(np.abs(h) - hw, 0); out.append(np.sqrt(dr * dr + dh * dh).min(0))
    return np.concatenate(out)
def sphere(n=2600):
    i = np.arange(n) + .5; z = 1 - 2 * i / n; a = i * 2.39996323; r = np.sqrt(1 - z * z); return np.stack([r * np.cos(a), r * np.sin(a), z], 1)
def rings(bd, out):
    R = bd.R; sk = Skin(bd.ob); S0 = sphere(); tilt = {}; info = {}
    for k in (1, 2, 3):
        c, n0, rin, rout, hw = ringdim(k); RINGN[k] = n0; par = R.P[f'ring{k}']
        S = np.concatenate([n0[None], S0]); ang = np.arccos(np.clip(S @ n0, -1, 1)); cosm = S @ S.T; near = cosm > math.cos(math.radians(13)); K_ = near.sum(1).max(); NB = np.argsort(-cosm, 1)[:, :K_]; step = np.arccos(np.clip(np.take_along_axis(cosm, NB, 1), -1, 1)); okn = np.take_along_axis(near, NB, 1)
        trans = np.where(okn, (step / .05) ** 2 * .06, 1e9); data = {}
        for name, F in out.items():
            m = len(F); Qs = []; C = np.zeros((m, len(S)))
            for i, (L, loc) in enumerate(F):
                V, G, X = sk.pose(R, L, loc, ~sk.thin); ctr = X[par] + G[par] @ (c - R.H[par]); Q = (V - ctr) @ G[par]; d = np.linalg.norm(Q, axis=1); Q = Q[(d > rin - .05) & (d < np.hypot(rout, hw) + .05)]; Qs.append(Q); C[i] = clear(Q, S, rin, rout, hw)
            data[name] = (Qs, C, np.where(C >= .0135, (ang * (.35 if k < 3 else 1.0)) ** 2 + .9 * np.clip((.035 - C) / .02, 0, 1), 60 + (.0135 - C) * 3000))
        def forward(cost, a=None):
            m = len(cost); acc = cost[0].copy(); back = np.zeros((m, len(S)), int)
            if a is not None: acc = np.full(len(S), 1e12); acc[a] = 0
            for i in range(1, m):
                cand = acc[NB] + trans; j = cand.argmin(1); back[i] = NB[np.arange(len(S)), j]; acc = cand[np.arange(len(S)), j] + cost[i]
            return acc, back
        def viterbi(cost, a=None, b=None):
            acc, back = forward(cost, a); path = [int(acc.argmin()) if b is None else b]
            for i in range(len(cost) - 1, 0, -1): path.append(int(back[i, path[-1]]))
            return np.array(path[::-1])
        cb = data['beam'][2]; p3 = viterbi(np.concatenate([cb, cb, cb])); mb = len(cb); paths = {'beam': viterbi(np.concatenate([cb, cb[:1]]), p3[mb], p3[mb])[:mb]}; beam0 = S[paths['beam'][0]]
        cg = data['gather'][2].copy(); cg[-1] += 30 * np.arccos(np.clip(S @ beam0, -1, 1)) ** 2
        V_ = data['float'][2][0] * 8
        for cost in (cg, data['open'][2], data['palm'][2]): V_ = V_ + forward(cost[::-1])[0]
        cp = data['palm'][2]
        def loopcost(a):
            acc = forward(cp, a)[0]; return acc[a]
        cand_ = np.argsort(V_)[:60]; s0 = int(min(cand_, key=lambda a: V_[a] + 3 * loopcost(a))); cf = data['float'][2]; paths['float'] = viterbi(np.concatenate([cf, cf[:1]]), s0, s0)[:len(cf)]
        paths['gather'] = viterbi(cg, s0); paths['open'] = viterbi(data['open'][2], s0); paths['palm'] = viterbi(data['palm'][2], s0, s0)
        for name in LEN:
            F = out[name]; m = len(F); loop = name in LOOP; Qs, C, _ = data[name]; path = paths[name]; N = S[path].copy()
            pins = {} if loop else {0: S[s0]}
            if name == 'palm': pins[m - 1] = S[s0]
            # เกลี่ยให้นุ่ม โดยยังรักษาระยะ
            if name == 'float': pins = {0: S[s0]}
            for i_, v_ in pins.items(): N[i_] = v_
            fixed = np.array([i in pins for i in range(m)])
            for it in range(160):
                for par_ in (0, 1):
                    ix = np.arange(par_, m, 2); ix = ix[~fixed[ix]]
                    if not loop: ix = ix[(ix > 0)]
                    prv = N[(ix - 1) % m]; nxt = N[(ix + 1) % m] if loop else N[np.minimum(ix + 1, m - 1)]; T = prv + nxt + .25 * N[ix] + .012 * n0; T /= np.linalg.norm(T, axis=1)[:, None]
                    for i, t in zip(ix, T):
                        cl = clear(Qs[i], t, rin, rout, hw)[0]
                        if cl >= .0125 or cl >= clear(Qs[i], N[i], rin, rout, hw)[0]: N[i] = t
            # เกลี่ยความเร่ง (ผลต่างอันดับสอง) โดยไม่ให้ชน
            for it in range(500):
                i = None
                for i in range(0 if loop else 1, m if loop else m - 1):
                    if fixed[i]: continue
                    g_ = lambda j: N[j % m] if loop else N[min(max(j, 0), m - 1)]
                    t = nz((4 * (g_(i - 1) + g_(i + 1)) - g_(i - 2) - g_(i + 2)) / 6); t = nz(N[i] + .9 * (t - N[i])); cl = clear(Qs[i], t, rin, rout, hw)[0]
                    if cl >= .0122 or cl >= clear(Qs[i], N[i], rin, rout, hw)[0]: N[i] = t
                if it % 25 == 24:
                    w_ = np.arccos(np.clip((N * np.roll(N, -1, 0)).sum(1), -1, 1)); a_ = np.linalg.norm(np.diff(N, 2, axis=0), axis=1).max() if m > 2 else 0
                    if np.degrees(a_) < 5: break
            mcs = [clear(Qs[i], N[i], rin, rout, hw)[0] for i in range(m)]; mc = min(mcs)
            if mc < .01: print('ring', k, name, 'blocked frames', [i for i in range(m) if mcs[i] < .012], 'no dir', [i for i in range(m) if (C[i] < .0135).all()], 'path raw', int((C[np.arange(m), path] < .0135).sum()))
            info[k, name] = (round(float(mc) * 100, 2), round(float(np.degrees(np.arccos(np.clip(N @ n0, -1, 1))).max())))
            tilt[k, name] = N
        for name in LEN:
            N = tilt[k, name]; F = out[name]; m = len(F); T = LEN[name]
            for i, (L, loc) in enumerate(F):
                q = Vector(n0).rotation_difference(Vector(N[i])); spin = TAU * SPIN[name][k - 1] * (i / round(T * FPS)); L[f'ring{k}'] = mq(q @ Quaternion(Vector(n0), spin))
    for kk, v in sorted(info.items(), key=lambda x: (x[0][1], x[0][0])): print('ring', kk[0], kk[1], 'clear %.2f cm' % v[0], 'tilt max', v[1])
def build(ob):
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    bd = Body(ob); out = frames(bd); rings(bd, out)
    for name, F in out.items(): bd.R.action(name, LEN[name], lambda t, u: F[int(round(t * FPS)) % len(F)], name in LOOP)
    ac = bpy.data.actions['float']; ob.animation_data.action = ac; ob.animation_data.action_slot = ac.slots[0]; bpy.context.scene.render.fps = FPS; bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, int(ac.frame_end); bpy.context.scene.frame_set(1)
if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=HD + '/cosmic.blend'); ob = bpy.data.objects['rig']
    if ob.animation_data: ob.animation_data.action = None
    for pb in ob.pose.bones: pb.matrix_basis.identity()
    build(ob); bpy.ops.wm.save_as_mainfile(filepath=HD + '/cosmic.blend', compress=True); print('saved', os.path.getsize(HD + '/cosmic.blend') // 1024, 'KB')
