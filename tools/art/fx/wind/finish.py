# เก็บงานภาพ: ด้าน/โลหะเรียบตามวัสดุ · ทองสว่างอุ่น · เกลี่ยเฉพาะผิวเรียบ (เส้นสลัก/ขอบสี/ทอง/เรือง คงคม) จนครึ่งขนาดอยู่ในงบ
import numpy as np
from scipy import ndimage as nd
def finish(T, fill, size, lim):
    q_ = lambda x, sg, q: np.clip((nd.gaussian_filter(x.astype(np.float32), sg) + q / 2) // q * q, 0, 255).astype(np.uint8)
    gold = nd.binary_opening(T['metal'] > 110, iterations=1)
    col = T['color'].astype(np.float32); warm = gold & (col[..., 0] > 135) & (col[..., 0] > col[..., 2] + 50)      # ร่องลึก (แดง < 135) คงเข้ม
    k = np.clip(238. / np.maximum(col[..., 0], 1), 1., 1.4); col[warm] *= k[warm][:, None]; T['color'] = np.clip(col + .5, 0, 255).astype(np.uint8)
    T['metal'] = fill(q_(gold * 205., 1.0, 8)); T['rough'] = fill(q_(92. - 20. * gold, 6., 2))
    T['glow'] = np.where(T['glow'] < 20, 0, T['glow']).astype(np.uint8)
    def edges(a, thr):
        x = nd.gaussian_filter(a.astype(np.float32), (.7, .7, 0)); g = np.hypot(nd.sobel(x, 0), nd.sobel(x, 1)).max(2) / 4; return g > thr
    for n_ in ('color', 'normal'): T[n_] = fill(T[n_])      # เติมช่องว่างก่อนหาขอบ (ขอบในช่องว่างไม่นับ)
    keepC = nd.binary_dilation(edges(T['color'], 11) | (T['glow'] > 60) | (gold ^ nd.binary_erosion(gold, iterations=2)), iterations=1)
    keepN = nd.binary_dilation(edges(T['normal'], 9), iterations=1)
    for n_ in list(T): T[n_] = fill(T[n_])
    N = {n_: size(n_) for n_ in T}; print('half images', sum(N.values()), N, 'kept color %.2f normal %.2f' % (keepC.mean(), keepN.mean()))
    orig = {n_: a.astype(np.float32) for n_, a in T.items()}; sg = dict(color=0., normal=0., glow=0.); inner = 0.
    gm = T['metal'].astype(np.float32)
    def put(n_):
        a = orig[n_] if n_ in orig else None
        if n_ == 'metal': T[n_] = fill(q_(gm, msg, 8)); return
        if n_ == 'glow': T[n_] = fill(q_(a, sg[n_], 1)) if sg[n_] else fill(a.astype(np.uint8)); return
        keep = keepC if n_ == 'color' else keepN
        base = q_(a, (inner, inner, 0), 1) if inner and n_ == 'color' else a.astype(np.uint8).copy()
        sm = q_(a, (sg[n_], sg[n_], 0), 1); sm[keep] = base[keep]; T[n_] = fill(sm)
    steps = [('normal', 1.), ('metal', 1.2), ('color', 1.), ('glow', .5), ('metal', 1.8), ('normal', 2.), ('color', 2.), ('glow', .8), ('metal', 2.6), ('color', 3.5), ('normal', 3.5), ('metal', 3.5), ('glow', 1.1), ('color', 5.), ('glow', 1.5), ('inner', .35), ('inner', .5), ('inner', .65), ('inner', .8)]
    used = {}; msg = 0.
    for n_, s_ in steps:
        if sum(N.values()) <= lim: break
        used[n_] = s_
        if n_ == 'metal': msg = s_
        elif n_ == 'inner': inner = s_; n_ = 'color'
        else: sg[n_] = s_
        put(n_); N[n_] = size(n_)
    print('half images', sum(N.values()), N, 'reduced', used)
