# ประกอบเสือขาวมีปีก → tiger.blend · python build.py
import sys, os, math, numpy as np; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import *
import body as B, rig as R, fur, wing as W, paint as C
M = Model('tiger', R.BONES)
M.noao = ('feather', 'fur', 'tmp')
def lowmap(lv, lf, hv, ix, uf, uv):      # ตัวเบา: หา uv จากตัวละเอียด (ยึดเกาะผิวเดียวกันทั้งหน้า)
    P = hv[ix]; T = BVHTree.FromPolygons(P.tolist(), uf.tolist()); comp = np.arange(len(P))
    while True:
        c2 = comp.copy(); mn = comp[uf].min(1); [np.minimum.at(c2, uf[:, j], mn) for j in range(3)]
        if (c2 == comp).all(): break
        comp = c2
    fc = comp[uf[:, 0]]; TR = {}; Cn = lv[lf].mean(1); O = np.zeros((len(lf), 3, 2))
    def bary(p, t): a, b, c = P[uf[t]]; v0, v1, v2 = b - a, c - a, p - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; den = d00 * d11 - d01 * d01 + 1e-18; v = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den; return (1 - v - w) * uv[uf[t, 0]] + v * uv[uf[t, 1]] + w * uv[uf[t, 2]]
    for i, f in enumerate(lf):
        k = fc[T.find_nearest(Vector(Cn[i]))[2]]
        if k not in TR: j = np.nonzero(fc == k)[0]; TR[k] = (BVHTree.FromPolygons(P.tolist(), uf[j].tolist()), j)
        t, j = TR[k]
        for q in range(3): r = t.find_nearest(Vector(lv[f[q]])); O[i, q] = bary(np.array(r[0]), j[r[2]])
    return lv[lf].reshape(-1, 3), np.arange(len(lf) * 3).reshape(-1, 3), np.clip(O.reshape(-1, 2), 0, 1)
def half(clay, n, keep=None): V, Q = clay.mesh(2); return reduce(V, Q, n, keep=keep)
def shell(name, clay, nh, nl, keep, xf, wf, width, painter):      # ผิวหลัก: คลี่ uv ของตัวเอง
    V, Q = clay.mesh(2); hv, hf = reduce(V, Q, nh, keep=keep); lv, lf = reduce(V, Q, nl, keep=keep); hv, lv = xf(hv), xf(lv); ix, uf, uv, asp = unwrap(hv, hf, res=1024); w, h = width, int(width / asp)
    print(name, len(hf), len(lf), 'rect', w, h); M.rect(name, w, h, painter); M.add(Part(hv[ix], uf, uv, name, wf(hv[ix]), N=weldn(hv, hf)[ix], tag=name), 'h')
    lp, lff, luv = lowmap(lv, lf, hv, ix, uf, uv); M.add(Part(lp, lff, luv, name, wf(lp), N=weldn(lv, lf)[lf].reshape(-1, 3), tag=name), 'l')
    return hv, hf
def only(n, b): return {b: np.ones(n)}
def jworld(v): return B.world(B.jaw_pose(v))
body = shell('body', B.clay(), 17000, 3600, lambda P: np.where((P[:, 2] < .24) | (P[:, 1] < -1.2), .3, 1.), lambda v: v, R.body_w, 1240, C.body_paint)
head = shell('head', B.head_clay(), 3400, 950, lambda P: np.where((P[:, 1] > .0) | (P[:, 2] > .2), .3, 1.), B.world, R.head_w, 760, C.head_paint)
jaw = shell('jaw', B.jaw_clay(), 700, 220, None, jworld, lambda P: only(len(P), 'jaw'), 330, lambda D: C.head_paint(D, True))
# ---------- ชิ้นเล็กของหัวและเท้า ----------
def part(name, v, f, uv, w, lods='hl', **kw): M.add(Part(v, f, uv, name, w, **kw), lods)
# เปลือกตา ขอบตา
def strips(name, P, r, off, seg=5, n=8, lods='h'):
    u = np.linspace(0, 1, n); c = bez(P, u) + A(*off); v, f, uv = tube(c, r * np.sin(.15 + u * (math.pi - .3)) ** .5, seg); v = B.world(v); part(name, v, f, uv, only(len(v), 'head'), lods)
M.rect('lid', 150, 48, lambda D: C.head_paint(D))
M.rect('rim', 40, 16, C.rim_paint)
strips('lid', B.EYEU, .0165, (0, -.004, .012)); strips('lid', B.EYED, .010, (0, -.004, -.008))
strips('rim', B.EYEU, .0085, (0, .004, -.001), lods='hl'); strips('rim', B.EYED, .0050, (0, .002, 0)); strips('rim', [(.080, .222, .042), (.070, .250, .024), (.064, .310, .022)], .007, (0, 0, 0), 4, 6)
# ตา
M.rect('eye', 120, 120, C.eye_paint)
def eye(nu, nv, lod):
    ax = nrm(A(.20, 1, -.03)); side = nrm(np.cross(ax, A(0, 0, 1))); upv = np.cross(side, ax)
    def fn(U, V): t = V * 1.9; w = U * TAU; return B.EYE + B.ER * (np.cos(t)[:, None] * ax + (np.sin(t) * np.cos(w))[:, None] * side + (np.sin(t) * np.sin(w))[:, None] * upv)
    P, F, uv = grid(nu, nv, fn); d = (P - B.EYE) / B.ER; q = np.stack([d @ side, d @ upv, d @ ax, 0 * d[:, 0]], 1); r = uv[:, 1]; w = uv[:, 0] * TAU; v = B.world(P)
    part('eye', v, orient(v, F, np.repeat(B.world(B.EYE[None]), len(v), 0)), np.stack([.5 + .5 * r * np.cos(w), .5 + .5 * r * np.sin(w)], 1), only(len(v), 'head'), lod, A=q)
eye(12, 7, 'h'); eye(7, 3, 'l')
# จมูก
V, Q = B.nose_clay().mesh(2)
for lod, n in (('h', 220), ('l', 50)):
    v, f = reduce(V, Q, n); ix, uf, uv, asp = unwrap(v, f, res=256); wv = B.world(v + A(0, .004, -.008))
    if lod == 'h': M.rect('nose', 130, int(130 / asp), C.nose_paint); part('nose', wv[ix], uf, uv, only(len(ix), 'head'), 'h', N=weldn(wv, f)[ix]); nose_ref = (wv, f, ix, uf, uv)
    else: lp, lff, luv = lowmap(wv, f, nose_ref[0], *nose_ref[2:]); part('nose', lp, lff, luv, only(len(lp), 'head'), 'l')
# ลิ้น ผนังคอ
M.rect('tongue', 110, 60, C.tongue_paint)
def tongue(nu, sg, lod):
    u = np.linspace(0, 1, nu); c = bez([(0, -.03, -.175), (0, .15, -.095), (0, .32, -.168), (0, .43, -.125)], u); v, f, uv = tube(c, np.interp(u, [0, .3, .75, .93, 1], [.070, .085, .072, .045, .006]), sg, sec=lambda w, a: 1 / np.sqrt(np.cos(w) ** 2 / .13 + np.sin(w) ** 2), half=True)
    v[np.abs(v[:, 0]) < 1e-6, 0] = 0; wv = jworld(v); t = ss(.1, .5, uv[:, 0]); part('tongue', wv, f, uv, {'tongue': t, 'jaw': 1 - t}, lod)
tongue(11, 5, 'h'); tongue(4, 2, 'l')
M.rect('mouth', 64, 40, C.mouth_paint)
P, F, uv = grid(6, 8, lambda U, V: np.stack([.165 * np.sin(U * math.pi / 2), .02 + .06 * np.cos(U * math.pi / 2) * np.sin(V * math.pi), -.135 - .10 * np.cos(V * math.pi) * np.cos(U * math.pi / 2 * .6)], 1))
wv = B.world(P); part('mouth', wv, F, uv, only(len(wv), 'head'))
# ฟัน
M.rect('tooth', 96, 32, C.tooth_paint)
def spike(name, pts, r, seg, nu, xf, bone, lods, flat=1., upv=None):
    c = bez(pts, np.linspace(0, 1, nu + 1)); rr = r * (1 - np.linspace(0, 1, nu + 1) ** 1.6) + 1e-4; v, f, uv = tube(c, rr, seg, up=upv or (0, 0, 1), sec=lambda w, a: 1 - (1 - flat) * np.sin(w) ** 2); v = xf(v); part(name, v, f, uv, only(len(v), bone), lods)
def tooth(pts, r, bone, seg=4, nu=3, lods='h'): spike('tooth', pts, r, seg, nu, B.world if bone == 'head' else jworld, bone, lods, upv=(0, 1, 0))
tooth([(.112, .490, -.115), (.128, .510, -.185), (.112, .492, -.272)], .030, 'head', 7, 6); tooth([(.112, .490, -.115), (.128, .510, -.185), (.112, .492, -.272)], .030, 'head', 4, 2, 'l')
tooth([(.078, .455, -.155), (.096, .485, -.095), (.084, .462, -.028)], .025, 'jaw', 7, 6); tooth([(.078, .455, -.155), (.096, .485, -.095), (.084, .462, -.028)], .025, 'jaw', 4, 2, 'l')
for x in (.018, .050): tooth([(x, .565 - x * x * 5, -.115), (x, .569 - x * x * 5, -.131), (x, .566 - x * x * 5, -.147)], .012, 'head')
for y in (.37, .29): tooth([(.130, y, -.115), (.136, y, -.140), (.130, y + .006, -.163)], .017, 'head')
for x in (.012, .038): tooth([(x, .500 - x * x * 5, -.148), (x, .504 - x * x * 5, -.133), (x, .502 - x * x * 5, -.119)], .011, 'jaw')
for y in (.33, .24): tooth([(.098, y, -.145), (.104, y, -.122), (.099, y, -.102)], .015, 'jaw')
# หนวด
M.rect('whisk', 64, 8, lambda D: dict(c=np.broadcast_to(A(.93, .95, .97), (len(D['uv']), 3)), r=.4))
for i, (z, dx, dz) in enumerate(((-.03, .20, .03), (-.045, .22, -.01), (-.06, .19, -.06), (-.035, .16, .075))):
    c = bez([A(.17, .48 - i * .02, z * 1.6), A(.17 + dx * 1.2, .50, z * 1.6 + dz + .03), A(.17 + dx * 2, .34, z * 1.6 + dz * 2 - .06)], np.linspace(0, 1, 8)); v, f, uv = tube(B.world(c), np.linspace(.0030, .0005, 8), 3); part('whisk', v, f, uv, only(len(v), 'head'), 'h')
# เล็บ
M.rect('claw', 128, 48, C.claw_paint)
for j, (px, py, k) in enumerate(B.PAWS):
    for i in range(4):
        t, a = B.toe(px, py, k, i); d = A(math.sin(a), math.cos(a), 0); p = lambda u, z: t + d * u * k + A(0, 0, z * k)
        bone = ('toe_in.R' if i < 2 else 'toe_out.R') if j == 0 else 'foot.R'
        pts = [p(.022, .085), p(.080, .100), p(.108, .068), p(.102, .006)]
        spike('claw', pts, .027 * k, 7, 8, lambda v: v, bone, 'h', flat=.72, upv=(0, 0, 1)); spike('claw', pts, .027 * k, 3, 2, lambda v: v, bone, 'l', upv=(0, 0, 1))
# ---------- แถบภาพใบขน/ปอย: อบจากชิ้นต้นแบบที่วางไกลๆ ----------
STRIPS = dict(f_cov=(96, 256, C.lock_paint('w')), f_sec=(120, 512, None), f_pri=(128, 700, None), f_out=(128, 700, None), f_sca=(96, 320, None), f_arm=(420, 200, C.arm_paint), k_w=(72, 320, C.lock_paint('w')), k_s=(72, 320, C.lock_paint('s')), k_t=(72, 320, C.lock_paint('t')))
for k in ('cov', 'sec', 'pri', 'out', 'sca'): STRIPS['f_' + k] = (*STRIPS['f_' + k][:2], (lambda k: lambda D: C.vane_paint(D['uv'][:, 0], D['uv'][:, 1], 'cov' if k == 'sca' else k))(k))
for i, (k, (w, h, f)) in enumerate(STRIPS.items()):
    M.rect(k, w, h, f); P, F, uv = grid(4, 4, lambda U, V: np.stack([U * .1 + i, V * .1, 0 * U], 1)); M.add(Part(P + A(30, 0, 40), F, uv, k, {'root': np.ones(len(P))}, tag='tmp', mir=False), 'h')
# ---------- ปีก ----------
ARMB = dict(sec='wing2.R', pri='wing3.R', out='wing3.R', sca='wing1.R')
def rootw(strip, w, uv):      # โคนขนยึดกับแขนปีก ปลายตามกลุ่มขน → พับแล้วโคนไม่หลุด
    n = len(uv)
    if strip not in ARMB: return {k: np.full(n, x) for k, x in w.items()}
    k = ss(.02, .42, uv[:, 1]); out = {b: x * k for b, x in w.items()}; out[ARMB[strip]] = out.get(ARMB[strip], 0) + (1 - k); return out
WG = W.wing(); tops = [q for q in WG if q['strip'] == 'top']; CW, CH, NC = 40, 150, 20; nr = math.ceil(len(tops) / NC)
M.rect('f_top', NC * CW, nr * CH, C.top_paint); it = 0
for q in WG:
    v, f, uv = q['h']; thin = q['strip'] in ('sec', 'pri', 'out', 'sca'); w = q['w'] if q.get('vert') else rootw(q['strip'], q['w'], uv)
    if q['strip'] == 'top':
        col, row = it % NC, it // NC; it += 1; u2 = (A(col, row) + A(1 / CW, 1 / CH) + uv * A(1 - 2 / CW, 1 - 2 / CH)) / A(NC, nr); att = np.c_[uv, 0 * uv]; M.add(Part(v, f, u2, 'f_top', w, att, tag='feather'), 'h'); rect = 'f_cov'; own = False
    else: rect = 'f_' + q['strip']; M.add(Part(v, f, uv, rect, w, mat='thin_feather' if thin else 'body', own=False, tag='feather'), 'h')
    if q['l'] is not None:
        lv, lf, luv = q['l']; wl = q['wl'] if q.get('vert') else rootw(q['strip'], q['w'], luv); M.add(Part(lv, lf, luv, rect, wl, mat='thin_feather' if thin else 'body', own=False, tag='feather'), 'l')
# ---------- ปอยขน ----------
LK = fur.locks((head[0], head[1]), jaw, body)
def mane_bone(p, group):
    if group == 'mane': return 'mane_f' if p[1] > .9 else 'mane_b'
    return 'mane.R'
for i, q in enumerate(LK):
    g, root, mid = q['group'], q['root'], q['mid']; st = q['strip']
    if st == 'w' and g == 'neck' and C.neck_striped(mid): st = 's'
    base = R.head_w(root[None]) if g in ('head', 'mane') else R.body_w(A(abs(root[0]), root[1], root[2])[None])
    mb = None if g in ('skin', 'tail') else mane_bone(root, g)
    if g == 'mane' and not q['mir']: base = {'head': np.ones(1)} if root[1] > .95 else {'neck2': np.ones(1)}
    for lod, key in (('h', 'h'), ('l', 'l')):
        v, f, uv = q[key]; t = uv[:, 1]
        if g == 'tail': w = R.chainw(np.interp(t, [0, 1], [.89, 1.]), list(R.TB[:-1]) + [9], [f'tail{k}' for k in range(1, 10)], [.05] * 10)
        else:
            k = 0 if mb is None else .7 * ss(.15, .85, t); w = {b: x[0] * (1 - k) * np.ones(len(v)) for b, x in base.items()}
            if mb is not None: w[mb] = w.get(mb, 0) + k * np.ones(len(v))
        M.add(Part(v, f, uv, 'k_' + st, w, own=False, mir=q['mir'], tag='fur', N=q['n'] if lod == 'h' else None), lod)
M.bake(aorays=28, aomin=.62, cavk=.07)
M.P['h'] = [p for p in M.P['h'] if p.tag != 'tmp']; M.J['h'] = M.join('h')
acts = None
try: import anim; acts = anim.build
except ImportError as e: print('no anim', e)
M.save(HD + '/tiger.blend', actions=acts)
