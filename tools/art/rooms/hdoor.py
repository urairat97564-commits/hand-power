# แยกบานประตูบ้านออกเป็นแบบ doorleaf<i> · วงกบ/ซุ้มหินอยู่กับบ้าน · หลังบานเป็นโพรงตื้น .5 ม. สีอุ่น
from kit import *; import m_house, m_more, hk
from hk import *
CUR = {}      # ระหว่างปั้นบ้านหนึ่งหลัง: leaf = House ของบานประตู, at = จุดบานพับ
ORIG = m_house.door

def niche(H, F, h, deep=-.48, g=-.12):
    n = 12 if H.hi else 6
    if h.get('r'):
        r = h['r'] - .006; m = n * 2 + 4
        P = [(h['x'] + math.cos(i / m * TAU) * r, max(.14, h['y'] + math.sin(i / m * TAU) * r)) for i in range(m)]
        base = .14
    else:
        P = hLine(h, -.006, n); base = h['y'] + .004; P = [(a, max(base, y)) for a, y in P]
    cx = h['x']; cy = sum(y for _, y in P) / len(P); top = max(y for _, y in P)
    def warm(y): t = clamp((y - base) / (top - base), 0, 1); return (mix(.62, .20, t), mix(.36, .11, t), mix(.15, .06, t))
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]
        if math.dist(p, q) < .01: continue
        m_ = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        inw = vs(F(cx, cy, 0), F(m_[0], m_[1], 0))
        H.quad([F(*p, g), F(*q, g), F(*q, deep), F(*p, deep)], inw, vm(warm(m_[1]), .62), 5) if hasattr(H, 'quad') else H.poly([F(*p, g), F(*q, g), F(*q, deep), F(*p, deep)], inw, 5, vm(warm(m_[1]), .62), None, 10)
    out = vs(F(cx, cy, 1), F(cx, cy, 0))
    ys = [base + (top - base) * k / 4 for k in range(5)]
    def clip(poly, y0, y1):
        for lim, sg in ((y0, 1), (y1, -1)):
            o = []
            for i in range(len(poly)):
                a, b = poly[i], poly[(i + 1) % len(poly)]; ia, ib = (a[1] - lim) * sg >= -1e-9, (b[1] - lim) * sg >= -1e-9
                if ia: o.append(a)
                if ia != ib: t = (lim - a[1]) / (b[1] - a[1]); o.append((a[0] + (b[0] - a[0]) * t, lim))
            poly = o
        return poly
    for y0, y1 in zip(ys, ys[1:]):
        Q = clip(P, y0, y1)
        Q = [q for i, q in enumerate(Q) if math.dist(q, Q[i - 1]) > 1e-4]
        if len(Q) > 2: H.poly([F(*q, deep) for q in Q], out, 5, warm((y0 + y1) / 2), None, 10)

def leafhouse(H):
    P = Prop(H.P.name + '_leaf', H.hi); P.aoq = 20
    L = House(P, 5); CUR['leaf'] = L; return L

def door(H, F, h, col=(.40, .225, .115), glass=True, wreath=True):
    if 'leaf' in CUR: return ORIG(H, F, h, col, glass, wreath)      # ประตูที่สอง (ชั้นบนบ้าน 1) อยู่กับบ้าน
    L = leafhouse(H); op = L.poly; first = [True]
    def poly(*a, **k):
        if first[0]: first[0] = False; return      # แผ่นมืดหลังบานเดิม
        return op(*a, **k)
    L.poly = poly; ORIG(L, F, h, col, glass, wreath); L.poly = op
    out = vs(F(h['x'], 1, 1), F(h['x'], 1, 0))
    L.poly([F(a, max(y, h['y'] + .02), -.153) for a, y in hLine(h, -.008, 10 if H.hi else 4)], vs((0, 0, 0), out), 8, vm(col, .75), None, 10)
    CUR['at'] = F(h['x'] - h['w'] / 2, h['y'], -.12)
    niche(H, F, h, -.32 if h['w'] == 1.46 else -.48)      # หอคอย: ฐานหินวงกลมยื่นเข้ามาหลังประตู โพรงจึงต้องตื้นกว่า

import importlib
for nm in ('m_house', 'm_h1', 'm_h2', 'm_h3', 'm_h4', 'm_h5', 'm_h6', 'm_h7', 'm_tower'):
    mod = importlib.import_module(nm)
    if hasattr(mod, 'door'): mod.door = door
