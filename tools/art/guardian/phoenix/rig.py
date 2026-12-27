# กระดูกของฟีนิกซ์ + น้ำหนักผิว + ท่าทดสอบ (กางปีก / หุบปีก / ย่อขา) ใช้ต่อใน anim.py
import sys, os, math, numpy as np; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import A, nrm, ss
import body as B, feathers as FE
BONES = [('root', None, (0, 0, 0), (0, .25, 0))]
def bone(n, p, h, t): BONES.append((n, p, tuple(map(float, h)), tuple(map(float, t))))
SP = [(0, -.100, .850), (0, .030, .930), (0, .130, 1.020), (0, .215, 1.125), (0, .262, 1.300), (0, .215, 1.450), (0, .178, 1.570), (0, .212, 1.680), (0, .292, 1.762), tuple(B.hs((0, .415, 1.800)))]
SPN = ['hips', 'spine1', 'spine2', 'chest', 'neck1', 'neck2', 'neck3', 'neck4', 'head']
for i, n in enumerate(SPN): bone(n, 'root' if i == 0 else SPN[i - 1], SP[i], SP[i + 1])
bone('jaw', 'head', B.hs(B.HINGE), B.hs(B.jawpose(A(0, .465, 1.738))))
CR = [B.hs((0, .360, 1.845)), A(0, .130, 1.960), A(0, -.090, 2.150)]
bone('crest1', 'head', CR[0], CR[1]); bone('crest2', 'crest1', CR[1], CR[2])
L = B.LEG; FOOT = L['foot']
WB = [FE.arm(u) for u in (0, .26, .58, 1.)]      # ไหล่ ศอก ข้อมือ ปลายมือ
NR = len(FE.PRIM); PG = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (9, 10)]      # pri1 = ปลายสุด
SG = [(20, 21, 22, 23), (16, 17, 18, 19), (11, 12, 13, 14, 15)]      # sec1 = ในสุด (ติดตัว)
QW = FE.PRIM + FE.SEC
def group(ix): u = float(np.mean([QW[i][0] for i in ix])); tip = np.mean([QW[i][1] for i in ix], 0); return FE.arm(u), tip, u
GR = {f'pri{i + 1}': group(g) for i, g in enumerate(PG)} | {f'sec{i + 1}': group(g) for i, g in enumerate(SG)}
def tpath(ch):      # เส้นกระดูกหาง = เฉลี่ยพู่สองเส้น
    q = (0, 1) if ch == 'A' else (2, 3); return (FE.spline(FE.PLUMES[q[0]][0], 60) + FE.spline(FE.PLUMES[q[1]][0], 60)) / 2
TP = {c: tpath(c) for c in 'AB'}; TD = {c: np.r_[0, np.cumsum(np.linalg.norm(np.diff(TP[c], axis=0), axis=1))] / np.linalg.norm(np.diff(TP[c], axis=0), axis=1).sum() for c in 'AB'}
TK = np.linspace(.08, .92, 7)
bone('tail', 'hips', (0, -.060, .860), (0, -.200, .845))
for sd, m in (('R', 1), ('L', -1)):
    q = lambda p: np.asarray(p, float) * A(m, 1, 1)
    bone(f'thigh.{sd}', 'hips', q(L['hip']), q(L['knee'])); bone(f'shin.{sd}', f'thigh.{sd}', q(L['knee']), q(L['hock'])); bone(f'tarsus.{sd}', f'shin.{sd}', q(L['hock']), q(FOOT))
    bone(f'foot.{sd}', f'tarsus.{sd}', q(FOOT), q(FOOT + A(0, .055, -.045))); bone(f'toe.{sd}', f'foot.{sd}', q(FOOT + A(0, .055, -.045)), q(FOOT + A(0, .200, -.075)))
    for i in range(3): bone(f'wing{i + 1}.{sd}', 'chest' if i == 0 else f'wing{i}.{sd}', q(WB[i]), q(WB[i + 1]))
    for k, (r, t, u) in GR.items(): bone(f'{k}.{sd}', f'wing3.{sd}' if k[0] == 'p' else f'wing1.{sd}' if k == 'sec1' else f'wing2.{sd}', q(r), q(r + (t - r) * .75))
    for c in 'AB':
        for i in range(6):
            p = [np.array([np.interp(TK[j], TD[c], TP[c][:, a]) for a in range(3)]) for j in (i, i + 1)]; bone(f'tail{c}{i + 1}.{sd}', 'tail' if i == 0 else f'tail{c}{i}.{sd}', q(p[0]), q(p[1]))
assert len(BONES) <= 90, len(BONES)
# ---------- น้ำหนัก ----------
H = {b[0]: A(*b[2]) for b in BONES}; T = {b[0]: A(*b[3]) for b in BONES}
def segdist(P, a, b): ab = b - a; t = np.clip((P - a) @ ab / max(ab @ ab, 1e-12), 0, 1); return np.linalg.norm(P - a - t[:, None] * ab, axis=1)
RAD = dict(hips=.13, spine1=.15, spine2=.17, chest=.17, neck1=.11, neck2=.065, neck3=.052, neck4=.050, head=.085, jaw=.02, **{'thigh.R': .085, 'shin.R': .048, 'tarsus.R': .033, 'foot.R': .030, 'toe.R': .030})
def bydist(P, names, soft=.030):      # ระยะจากผิวโดยประมาณของแต่ละกระดูก → น้ำหนักนุ่ม
    D = np.stack([np.maximum(segdist(P, H[n], T[n]) - RAD.get(n, .03), 0) for n in names], 1); C = np.stack([segdist(P, H[n], T[n]) / RAD.get(n, .03) for n in names], 1); D = D + .015 * np.minimum(C, 3); w = np.exp(-((D - D.min(1, keepdims=True)) / soft) ** 2); w /= w.sum(1, keepdims=True); return {n: w[:, i] for i, n in enumerate(names) if w[:, i].max() > .01}
BODY = SPN[:-1] + ['head']; LEGS = ['thigh.R', 'shin.R', 'tarsus.R', 'foot.R', 'toe.R']
def W_body(P): return bydist(P, BODY + ['thigh.R', 'shin.R', 'tarsus.R'])
def W_leg(P): return bydist(P, ['hips'] + LEGS, .015)
def W_one(n, m): return {n: np.ones(m)}
def mixw(*parts):      # [(น้ำหนักรวม n, {กระดูก: ...})]
    out = {}
    for k, W in parts:
        for b, w in W.items(): out[b] = out.get(b, 0) + k * w
    return out
def lin(x, pts, names):      # ไล่น้ำหนักระหว่างข้อที่ติดกันตามค่า x
    x = np.clip(np.asarray(x, float), pts[0], pts[-1]); out = {}
    for i, n in enumerate(names): out[n] = out.get(n, 0) + np.interp(x, pts, np.eye(len(names))[i])      # ชื่อซ้ำต้องบวกกัน
    return out
def W_arm(u): return lin(u, [0, .20, .32, .52, .64, 1.], ['wing1.R', 'wing1.R', 'wing2.R', 'wing2.R', 'wing3.R', 'wing3.R'])
def W_remex(i):      # กลุ่มของใบ + ผสมกับกลุ่มข้างเคียง
    G = [(k, g) for k, g in zip(['pri1', 'pri2', 'pri3', 'pri4'], PG)] + [(k, g) for k, g in zip(['sec3', 'sec2', 'sec1'], SG[::-1])]
    c = [np.mean(g) for _, g in G]; w = lin(np.array([float(i)]), c, [k + '.R' for k, _ in G]); return {k: float(v[0]) for k, v in w.items() if v[0] > 0}
def W_tail(P, c):
    d = np.linalg.norm(P[:, None] - TP[c][None], axis=2); s = TD[c][d.argmin(1)]; mid = (TK[:-1] + TK[1:]) / 2
    return lin(s, np.r_[TK[0] - .05, mid], ['tail'] + [f'tail{c}{i + 1}.R' for i in range(6)])
def weights(g, C, P, u):
    """g = กลุ่มของใบ · C = เส้นแกน · P = จุดผิว · u = ตำแหน่งตามใบของแต่ละจุด"""
    n = len(P); k = g[0]; root = np.tile(C[0], (n, 1))
    if k == 'bodyf': return W_body(root)
    if k == 'thighf': return bydist(root, ['hips', 'thigh.R', 'shin.R', 'tarsus.R'], .02)
    if k == 'hock': return W_one('tarsus.R', n)
    if k == 'toe': return W_one('foot.R' if g[1] == 3 else 'toe.R', n)
    if k == 'head': return W_one('head', n)
    if k == 'crest': a = ss(.12, .40, u); b = ss(.45, .80, u); return {'head': 1 - a, 'crest1': a * (1 - b), 'crest2': a * b}
    if k == 'rem':
        a = ss(.02, .28, u); arm = W_arm(np.full(n, QW[g[1]][0])); return mixw((1 - a, arm), (a, {b: np.full(n, v) for b, v in W_remex(g[1]).items()}))
    if k == 'cov':
        uu, frac = g[1], g[2]; near = int(np.argmin([abs(q[0] - uu) for q in QW])); a = ss(0, 1, u) * min(1, frac * 1.5)
        return mixw((1 - a, W_arm(np.full(n, uu))), (a, {b: np.full(n, v) for b, v in W_remex(near).items()}))
    if k == 'arm': d = [segdist(P, WB[i], WB[i + 1]) for i in range(3)]; D = np.stack(d, 1); w = np.exp(-((D - D.min(1, keepdims=True)) / .025) ** 2); w /= w.sum(1, keepdims=True); return {f'wing{i + 1}.R': w[:, i] for i in range(3)}
    if k == 'scap': a = ss(0, .6, u); return {'wing1.R': .35 - .25 * a, 'chest': .65 + .25 * a}
    if k == 'tail': return W_tail(P, g[1])
    return W_body(root)
# ---------- ท่า: เล็งกระดูกไปตามทิศในแกนตัวละคร ----------
def frame(d, n): d = nrm(np.asarray(d, float)); n = np.asarray(n, float); n = nrm(n - d * (n @ d)); return np.stack([d, n, np.cross(d, n)], 1)
def pose(rig, aims, drop=0.):
    """aims = {กระดูก: (ทิศใหม่, แนวหน้าใหม่, แนวหน้าเดิม)} หรือเมทริกซ์หมุนเทียบแม่ · .L กลับด้านจาก .R เอง → (L, ตำแหน่ง root)"""
    mir = lambda v: np.asarray(v, float) * A(-1, 1, 1)
    full = dict(aims)
    for k, v in aims.items():
        if k.endswith('.R') and k[:-1] + 'L' not in aims: full[k[:-1] + 'L'] = tuple(mir(q) for q in v) if isinstance(v, tuple) else np.diag([-1, 1, 1]) @ v @ np.diag([-1, 1, 1])
    L_, G = {}, {}
    for n in rig.N:
        p = rig.P[n]; Gp = G[p] if p else np.eye(3); v = full.get(n)
        if v is None: G[n] = Gp; continue
        if isinstance(v, tuple): d, nn, n0 = v; G[n] = frame(d, nn) @ frame(rig.T[n] - rig.H[n], n0).T
        else: G[n] = Gp @ v
        L_[n] = Gp.T @ G[n]
    return L_, (0, 0, -drop)
N0 = (.55, .80, .05)      # แนวหน้าปีกในท่าพัก (ขวา)
def wingpose(arm, pri, sec, nn):
    d = {f'wing{i + 1}.R': (arm[i], nn, N0) for i in range(3)}
    for i in range(4): d[f'pri{i + 1}.R'] = (pri[i], nn, N0)
    for i in range(3): d[f'sec{i + 1}.R'] = (sec[i], nn, N0)
    return d
OPEN = wingpose([(1, -.10, .28), (1, .12, .12), (1, -.16, .05)], [(1, -.22, .06), (.94, -.50, 0), (.78, -.72, -.02), (.58, -.90, -.04)], [(.04, -1, -.08), (.15, -1, -.04), (.34, -1, 0)], (0, .05, 1))
FOLD = wingpose([(.34, -.88, -.20), (.10, .88, .40), (0, -1, -.16)], [(.05, -1, -.12), (.03, -1, -.20), (.0, -1, -.29), (-.02, -1, -.37)], [(-.10, -1, -.40), (-.02, -1, -.40), (.02, -1, -.36)], (1, .02, .22))
def crouch(rig):
    d = pose(rig, {'thigh.R': ((.12, .92, -.38), (1, 0, 0), (1, 0, 0)), 'shin.R': ((.02, -.88, -.48), (1, 0, 0), (1, 0, 0)), 'tarsus.R': ((0, .80, -.60), (1, 0, 0), (1, 0, 0)), 'foot.R': ((0, .77, -.63), (1, 0, 0), (1, 0, 0)), 'toe.R': ((0, .99, -.16), (1, 0, 0), (1, 0, 0))})[0]
    G, X = rig.fk(d); return d, (0, 0, float(rig.H['foot.R'][2] - X['foot.R'][2]))
def tests(rig): return dict(rest=({}, (0, 0, 0)), open=pose(rig, OPEN), fold=pose(rig, FOLD), crouch=crouch(rig))
