# ผ้าผลึกโปร่ง (thin_): ผ้าหน้า ผ้าหลัง ผ้าคลุมผ่าสองแผ่น ริบบิ้นจากไหล่ · แผ่นหนา 0 มีรอยจีบจริง
import math, numpy as np
from body import *
def lerpc(u, P):      # ไล่สีตามความยาว: ฟ้า → ม่วง → ชมพู
    return np.stack([np.interp(u, [p[0] for p in P], [p[1][k] for p in P]) for k in range(3)], -1)
GRAD = [(0, (.10, .32, .62)), (.42, (.13, .34, .62)), (.66, (.22, .15, .55)), (.86, (.50, .17, .50)), (1, (.72, .24, .52))]
def sheet(P, mats, bone, mir=True, kind='cape'):      # P[i][j]: i = บน→ล่าง, j = ข้าม · st = (u, v, ระยะถึงขอบข้าง ม., ระยะถึงชาย ม.)
    nu, nv = P.shape[:2]; F, M = [], []
    for i in range(nu - 1):
        for j in range(nv - 1): F.append([i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1]); M.append(mats((i + .5) / (nu - 1), (j + .5) / (nv - 1)))
    U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); dv = np.linalg.norm(np.diff(P, axis=1), axis=-1); a = np.concatenate([np.zeros((nu, 1)), np.cumsum(dv, 1)], 1); du = np.linalg.norm(np.diff(P, axis=0), axis=-1); b = np.concatenate([np.zeros((1, nv)), np.cumsum(du, 0)], 0)
    st = np.stack([U, V, np.minimum(a, a[:, -1:] - a), b[-1:] - b], -1).reshape(-1, 4)
    put(P.reshape(-1, 3), F, M, bone, mir=mir, smooth=True, tag='cloth', st=st); OUT[-1].kind = kind; OUT[-1].grid = (nu, nv)
def grade(u, v): return 'thin_top' if u < .36 else 'thin_mid' if u < .68 else 'thin_low'
CAPE_MID = [(.180, -.158, CAPE_TOP + .01), (.29, -.36, 1.22), (.36, -.66, .84), (.56, -.66, .50)]
def cape():
    u = np.linspace(0, 1, 25); v = np.linspace(0, 1, 37); U, V = np.meshgrid(u, v, indexing='ij')
    E0 = bez([(.252, .045, CAPE_TOP), (.38, .03, 1.14), (.68, -.11, .66), CAPE_TIP + A(.055, -.04, .0)], u)
    Em = bez(CAPE_MID, u)
    E1 = bez([(.050, -.182, CAPE_TOP - .01), (.075, -.25, 1.20), (.12, -.40, .94), (.23, -.45, .68)], u)
    w = np.clip(V * 2, 0, 1)[..., None]; w2 = np.clip(V * 2 - 1, 0, 1)[..., None]
    P = E0[:, None] * (1 - w) + Em[:, None] * (w - w2) + E1[:, None] * w2
    out = nrm(np.stack([np.cos(1.15 * math.pi / 2 * V + .25) + 0 * U, -np.sin(1.15 * math.pi / 2 * V + .25), 0 * U], -1))
    # จีบนุ่ม 6 ร่อง ลึกไม่เท่ากัน
    q = V + .035 * np.sin(V * 9 + 1.) + .02 * U * np.sin(V * 4); depth = np.interp(V, [0, .12, .28, .45, .6, .76, .9, 1], [.45, 1.25, .65, 1.35, .7, 1.2, .8, .4])
    P = P + out * (.050 * U ** .65 * depth * np.sin(q * TAU * 6 + .4))[..., None]
    P[..., 1] += .045 * U ** 3 * np.sin(V * 7 + U * 6); P[..., 0] += .022 * U ** 3 * np.sin(V * 6 + 1.3)
    # ชายเป็นคลื่น จบด้วยปลายแหลมยาว
    P[..., 2] += .14 * U ** 4 * np.sin(V * math.pi) ** 2 * (V < .55) + .09 * U ** 4 * np.sin(np.clip((V - .5) * 2, 0, 1) * math.pi)
    tips = np.zeros_like(V)
    for c_, h_ in ((.0, .03), (.28, .17), (.56, .20), (.80, .13), (1.0, .08)): tips = np.maximum(tips, h_ * np.clip(1 - np.abs(V - c_) / .17, 0, 1) ** 2)
    P[..., 2] = np.maximum(P[..., 2] - tips * U ** 5, .06)
    sheet(P, grade, 'cape1.R')
FRONT = (1.555, .86)
def front_panel():
    u = np.linspace(0, 1, 19); v = np.linspace(-1, 1, 13); U, V = np.meshgrid(u, v, indexing='ij')
    for back, w0, z0, z1, y0, y1 in ((False, .112, FRONT[0], FRONT[1], .152, .150), (True, .135, 1.58, .82, -.172, -.195)):
        W = w0 * np.interp(u, [0, .18, .34, .55, .75, 1], [1, .80, .92, .66, .42, .0])[:, None]; X = W * V
        Z = z0 + (z1 - z0) * U + .08 * U * np.abs(V) ** 1.5
        s = -1 if back else 1
        Y = y0 + (y1 - y0) * U + s * (.032 * np.sin(U * math.pi) + .011 * np.sin(V * 9) * U ** .6) - s * .028 * np.abs(V) ** 2
        sheet(np.stack([X, Y, Z], -1), lambda a, b: 'thin_front', 'front1', mir=False, kind='back' if back else 'front')
RIB = [(.185, -.14, 2.215), (.58, -.34, 1.66), (.36, -.38, 1.05), (.84, -.40, .80)]
def ribbon_curve(t):
    C = bez(RIB, t).copy(); C[:, 0] += .050 * np.sin(t * TAU * 2.4 + .3) * t; C[:, 1] += .045 * np.sin(t * TAU * 1.9) * t; return C
def ribbons():      # ข้างละหนึ่งเส้น พลิ้วเหมือนควัน เรียวจนหาย
    n = 44; t = np.linspace(0, 1, n); C = ribbon_curve(t)
    T = nrm(np.gradient(C, axis=0)); s = nrm(np.cross(T, A(0, 1, 0))); b = np.cross(T, s); ang = np.sin(t * 5.0 * math.pi + .2) * 1.15
    d = s * np.cos(ang)[:, None] + b * np.sin(ang)[:, None]; w = .058 * np.interp(t, [0, .1, .35, .6, .82, 1], [.45, .85, 1, .50, .16, .0]) + .0008; v = np.linspace(-1, 1, 5)
    P = C[:, None] + d[:, None] * (w[:, None] * v[None])[..., None]; P += b[:, None] * (w[:, None] * .35 * (v[None] ** 2))[..., None]
    sheet(P, lambda a, c: 'thin_rib1' if a < .42 else 'thin_rib2' if a < .72 else 'thin_rib3', 'ribbon1.R', kind='ribbon')
def cloth(): cape(); front_panel(); ribbons()
