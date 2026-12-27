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
def smoothw(W, V, F, it):      # เกลี่ยน้ำหนักตามผิว (กันผิวยืดตรงรอยที่น้ำหนักกระโดด) → เหลือ 4 กระดูกต่อจุด
    n = len(V); E = np.unique(np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1), axis=0); i, j = np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]]; deg = np.maximum(np.bincount(i, minlength=n), 1)[:, None]
    ks = list(W); M0 = np.stack([W[k] * np.ones(n) for k in ks], 1); M = M0.copy(); mid = np.abs(V[:, 0]) < .025
    for _ in range(it):
        S = np.zeros_like(M); np.add.at(S, i, M[j]); M = .35 * M + .65 * S / deg; M[mid] = M0[mid]
    near = np.linalg.norm(np.abs(V[:, :1]) * 0 + np.c_[np.abs(V[:, 0]), V[:, 1:]] - A(.22, .45, .80), axis=1) < .19      # รอยอกต่อขาหน้า: เกลี่ยเพิ่มเฉพาะจุด
    for _ in range(150 if it > 10 else 12):
        S = np.zeros_like(M); np.add.at(S, i, M[j]); M[near] = .35 * M[near] + .65 * (S / deg)[near]
    for c, k in enumerate(ks):      # เกลี่ยแล้วน้ำหนักข้อปลายขาไม่ลามขึ้นอก (ตัด 4 กระดูกแล้วจะกระโดด)
        if k.startswith('wrist'): M[:, c] *= ss(.72, .52, V[:, 2])
        if k.startswith('paw'): M[:, c] *= ss(.46, .32, V[:, 2])
    dn = np.linalg.norm(np.c_[np.abs(V[:, 0]), V[:, 1:]] - A(.21, .43, .74), axis=1)      # อกติดท่อนแขนหน้า: ลดแรงดึงของปลายแขนตรงจุดนั้น
    for c, k in enumerate(ks):
        if k.startswith('fore'): M[:, c] *= (1 - .80 * ss(.16, .05, dn)) * (1 - (.5 if it <= 10 else 0) * ss(.075, .02, np.linalg.norm(np.c_[np.abs(V[:, 0]), V[:, 1:]] - A(.253, .307, .708), axis=1)))
    M[np.arange(n)[:, None], np.argsort(M, axis=1)[:, :-4]] = 0; M /= M.sum(1)[:, None]; return {k: M[:, c] for c, k in enumerate(ks)}
def shell(name, clay, nh, nl, keep, xf, wf, width, painter, sm=(0, 0)):      # ผิวหลัก: คลี่ uv ของตัวเอง
    V, Q = clay.mesh(2); hv, hf = reduce(V, Q, nh, keep=keep); lv, lf = reduce(V, Q, nl, keep=keep); hv, lv = xf(hv), xf(lv); ix, uf, uv, asp = unwrap(hv, hf, res=1024); w, h = width, int(width / asp)
    print(name, len(hf), len(lf), 'rect', w, h); M.rect(name, w, h, painter); wh = smoothw(wf(hv), hv, hf, sm[0]) if sm[0] else wf(hv); M.add(Part(hv[ix], uf, uv, name, {k: x[ix] for k, x in wh.items()}, N=weldn(hv, hf)[ix], tag=name), 'h')
    lp, lff, luv = lowmap(lv, lf, hv, ix, uf, uv); wl = smoothw(wf(lv), lv, lf, sm[1]) if sm[1] else wf(lv); M.add(Part(lp, lff, luv, name, {k: x[lf.ravel()] for k, x in wl.items()}, N=weldn(lv, lf)[lf].reshape(-1, 3), tag=name), 'l')
    return hv, hf
def only(n, b): return {b: np.ones(n)}
def jworld(v): return B.world(B.jaw_pose(v))
import mouth as MO, lip as LP
def clayvf(C): V, Q = C.mesh(2); return reduce(V, Q, 6000)
hvf, jvf = clayvf(B.head_clay()), clayvf(B.jaw_clay()); LD = LP.data(hvf, jvf); lp_ = LP.ring(LD, 220, 60)[0]; C.LIP[:] = [lp_, LP.width(LD, lp_)]
body = shell('body', B.clay(), 17000, 3600, lambda P: np.where((P[:, 2] < .24) | (P[:, 1] < -1.2), .3, 1.), lambda v: v, R.body_w, 1240, C.body_paint, (30, 6))
head = shell('head', B.head_clay(), 3400, 950, lambda P: np.where((P[:, 1] > .0) | (P[:, 2] > .2), .3, 1.), B.world, lambda P: LP.blend(LD, P, R.head_w(P), False), 760, C.head_paint)
jaw = shell('jaw', B.jaw_clay(), 700, 220, None, jworld, lambda P: LP.blend(LD, P, only(len(P), 'jaw'), True), 330, lambda D: C.head_paint(D, True))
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
# ช่องปาก ลิ้น
M.rect('mouth', 420, 300, MO.mouth_paint); M.rect('tongue', 150, 90, MO.tongue_paint)
for lod in 'hl':
    v, f, uv, w, att, col, colw = MO.cavity(hvf, jvf, lod); M.add(Part(v, f, uv, 'mouth', w, att, own=lod == 'h'), lod)
    v, f, uv, w = MO.tongue(lod); M.add(Part(v, f, uv, 'tongue', w, own=lod == 'h'), lod)
# ริมฝีปาก เหงือก มุมปาก หนังแก้ม
M.rect('lip', 256, 48, C.lip_paint); M.rect('gum', 256, 64, C.gum_paint); M.rect('cheek', 200, 128, C.head_paint)
for lod in 'hl':
    own = lod == 'h'; col, colw = MO.cavity(hvf, jvf, lod)[5:]
    for nm, q, bk in (('lip', LP.lips(LD, lod), True), ('gum', LP.gums(LD, False, lod), True), ('gum', LP.gums(LD, True, lod), False)): M.add(Part(q[0], q[1], q[2], nm, q[3], own=own and bk), lod)      # เหงือกบนเป็นชิ้นที่อบภาพ 'gum'
    q = LP.web(LD, col, colw, lod); M.add(Part(q[0], q[1], q[2] * A(1, .25) + A(0, .72), 'gum', q[3], own=False), lod)
    q = LP.cheek(LD, lod); M.add(Part(q[0], q[1], q[2], 'cheek', q[3], own=own), lod); M.add(Part(q[0] - A(.005, 0, 0) * np.sign(q[0][:, :1]), q[1][:, ::-1], q[2] * A(1, .25) + A(0, .7), 'gum', q[3], own=False), lod)
    if lod == 'h': CHK = q[4], q[5]
# ฟัน: ฟันหน้า 6 เขี้ยว ฟันกราม 3 คู่ โคนฝังในเหงือก
M.rect('tooth', 96, 32, C.tooth_paint)
def spike(name, pts, r, seg, nu, xf, bone, lods, flat=1., upv=None):
    c = bez(pts, np.linspace(0, 1, nu + 1)); rr = r * (1 - np.linspace(0, 1, nu + 1) ** 1.6) + 1e-4; v, f, uv = tube(c, rr, seg, up=upv or (0, 0, 1), sec=lambda w, a: 1 - (1 - flat) * np.sin(w) ** 2); v = xf(v); part(name, v, f, uv, only(len(v), bone), lods)
def tooth(pts, r, bone, seg=4, nu=3, lods='h', flat=1.): spike('tooth', pts, r, seg, nu, B.world if bone == 'head' else jworld, bone, lods, flat, upv=(0, 1, 0))
up_c = [(.112, .490, -.115), (.128, .510, -.185), (.112, .492, -.272)]; lo_c = [(.078, .455, -.160), (.096, .485, -.095), (.084, .462, -.028)]
tooth(up_c, .030, 'head', 7, 6); tooth(up_c, .030, 'head', 4, 2, 'l'); tooth(lo_c, .025, 'jaw', 7, 6); tooth(lo_c, .025, 'jaw', 4, 2, 'l')
for x, y in MO.UP_T[:3]: tooth([(x, y, -.108), (x, y + .004, -.130), (x, y + .001, -.156)], .0115, 'head', 5); tooth([(x, y, -.108), (x, y + .004, -.130), (x, y + .001, -.156)], .0115, 'head', 3, 1, 'l')
for x, y in MO.LO_T[:3]: tooth([(x, y, -.146), (x, y + .004, -.124), (x, y + .002, -.098)], .0105, 'jaw', 5); tooth([(x, y, -.146), (x, y + .004, -.124), (x, y + .002, -.098)], .0105, 'jaw', 3, 1, 'l')
def blade(x, y, z, w, hh, sg, out, bone, two, lod):      # ฟันใบมีด: แบนด้านข้าง กว้างตามแนวกราม โคนเข้ม (sg -1 = ฟันบนชี้ลง)
    pl = [(-.5, 0), (-.36, .50), (-.22, .92), (-.02, .48), (.18, 1.), (.36, .48), (.5, 0)] if two else [(-.5, 0), (-.30, .45), (.02, 1.), (.22, .52), (.5, 0)]
    if lod == 'l': pl = [(-.5, 0), (0, 1.), (.5, 0)]
    pl = [(a, b - (0 if b else .22)) for a, b in pl]; o = np.array([(x + out * max(b, 0), y + a * w, z + sg * b * hh) for a, b in pl]); m = len(pl); t = min(w * .17, .013)
    c = np.array([(x + t, y, z + sg * .22 * hh), (x - t, y, z + sg * .22 * hh)]); v = np.vstack([o, c]); f = []
    for i in range(m): a, b = i, (i + 1) % m; f += [(a, b, m), (b, a, m + 1)]
    f = np.array(f); v = (B.world if bone == 'head' else jworld)(v); cen = v[m:].mean(0); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    if (n * (v[f].mean(1) - cen)).sum() < 0: f = f[:, ::-1]
    uv = np.r_[np.array([[max(b, 0), a + .5] for a, b in pl]), [[.45, .5], [.45, .5]]]; part('tooth', v, f, uv, only(len(v), bone), lod)
# ฟันข้าง: ใบมีดเดี่ยว 3 ซี่ต่อข้าง เว้นร่องชัด ซี่ล่างเยื้องมาอยู่ใต้ร่องฟันบน
for (x, y), w, hh in zip(MO.UP_T[3:6], (.048, .042, .036), (.078, .062, .048)):
    for lod in 'hl': blade(x, y, -.108, w, hh, -1, .008, 'head', False, lod)
for (x, y), w, hh, dy in zip(MO.LO_T[3:6], (.040, .036, .032), (.086, .070, .057), (-.016, -.017, -.010)):
    for lod in 'hl': blade(x, y + dy, -.138, w, hh, 1, .006, 'jaw', False, lod)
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
STRIPS = dict(f_cov=(96, 256, C.lock_paint('w')), f_sec=(120, 512, None), f_pri=(128, 700, None), f_out=(128, 700, None), f_sca=(96, 320, None), f_arm=(420, 200, C.arm_paint), f_lead=(96, 256, C.lead_paint), k_w=(72, 320, C.lock_paint('w')), k_s=(72, 320, C.lock_paint('s')), k_t=(72, 320, C.lock_paint('t')))
for k in ('cov', 'sec', 'pri', 'out', 'sca'): STRIPS['f_' + k] = (*STRIPS['f_' + k][:2], (lambda k: lambda D: C.vane_paint(D['uv'][:, 0], D['uv'][:, 1], 'cov' if k == 'sca' else k))(k))
for i, (k, (w, h, f)) in enumerate(STRIPS.items()):
    M.rect(k, w, h, f); P, F, uv = grid(4, 4, lambda U, V: np.stack([U * .1 + i, V * .1, 0 * U], 1)); M.add(Part(P + A(30, 0, 40), F, uv, k, {'root': np.ones(len(P))}, tag='tmp', mir=False), 'h')
for i, j, L, Wd, dz in ((5, 1, .13, .050, -.1), (6, 3, .15, .055, -.25), (7, 5, .14, .052, -.45), (8, 7, .11, .045, -.7)):      # ปอยแก้มหลังมุมปาก
    p = CHK[0][i, j]; c = bez([p + A(.004, 0, 0), p + A(.03, -L * .5, dz * L * .3), p + A(.035, -L, dz * L)], np.linspace(0, 1, 7)); v, f, uv = fur.lockmesh(c, Wd, A(1, 0, .15) + 0 * c)
    for lod in 'hl': M.add(Part(v, f, uv, 'k_w', {'head': np.full(len(v), 1 - CHK[1][i, j]), 'jaw': np.full(len(v), CHK[1][i, j])}, own=False, tag='fur'), lod)
# ---------- ปีก ----------
ARMB = dict(sec='wing2.R', pri='wing3.R', out='wing3.R', sca='wing1.R')
def rootw(strip, w, uv):      # โคนขนยึดกับแขนปีก ปลายตามกลุ่มขน → พับแล้วโคนไม่หลุด
    n = len(uv)
    if strip not in ARMB: return {k: np.full(n, x) for k, x in w.items()}
    k = ss(.02, .42, uv[:, 1]); out = {b: x * k for b, x in w.items()}; out[ARMB[strip]] = out.get(ARMB[strip], 0) + (1 - k); return out
WG = W.wing(); tops = [q for q in WG if q['strip'] == 'top']; CW, CH, NC = 40, 150, 20; nr = math.ceil(len(tops) / NC)
M.rect('f_top', NC * CW, nr * CH, C.top_paint); it = 0
for q in WG:
    v, f, uv = q['h'] or q['l']; thin = q['strip'] in ('sec', 'pri', 'out', 'sca'); w = q['w'] if q.get('vert') else rootw(q['strip'], q['w'], uv)
    rect = q.get('rect') or 'f_' + q['strip']
    if q['h'] is None: pass
    elif q.get('rect'): M.add(Part(v, f, uv, rect, {k: np.full(len(v), x) for k, x in q['w'].items()}, own=False, tag='fur', N=q['n']), 'h')
    elif q['strip'] == 'top':
        col, row = it % NC, it // NC; it += 1; u2 = (A(col, row) + A(1 / CW, 1 / CH) + uv * A(1 - 2 / CW, 1 - 2 / CH)) / A(NC, nr); att = np.c_[uv, 0 * uv]; M.add(Part(v, f, u2, 'f_top', w, att, tag='feather'), 'h'); rect = 'f_cov'; own = False
    else: M.add(Part(v, f, uv, rect, w, mat='thin_feather' if thin else 'body', own=False, tag='feather', N=q.get('n')), 'h')
    if q['l'] is not None:
        lv, lf, luv = q['l']; wl = q['wl'] if q.get('vert') else rootw(q['strip'], q['w'], luv); M.add(Part(lv, lf, luv, rect, wl, mat='thin_feather' if thin else 'body', own=False, tag='feather', N=q.get('ln')), 'l')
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
        if g == 'tail': w = R.tail_w(v)[1]      # ตามระยะโค้งของหางต่อจุด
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
