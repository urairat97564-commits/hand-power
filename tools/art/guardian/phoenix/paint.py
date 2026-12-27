# ช่างสี: น้ำแข็งเจียระไน (ค่าสีเป็น sRGB) · ใบขนทาสีตาม uv: u ตามยาว, v ข้าม (.5 = สัน) · ผิวปั้นทาตามตำแหน่ง
import sys, os, math, numpy as np; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import A, ss, mix, hsh, fbm, cells, smooth
import body as B
DEEP, MID, PALE, ICE = A(.05, .20, .72), A(.16, .50, .98), A(.70, .92, 1.0), A(.88, .95, 1.0)
SKY, CYAN, NAVY = A(.34, .68, 1.0), A(.45, .93, 1.0), A(.012, .03, .14)
WHITE, SHADE = A(.90, .96, 1.0), A(.56, .88, 1.0)      # ขาวน้ำแข็ง + ฟ้าอมเขียวในร่อง
WHITES = ('bodyW', 'bodyF', 'crest', 'covW')
def C_(c, n): return np.broadcast_to(c, (n, 3))
def grad(u, stops): x = [s for s, _ in stops]; return np.stack([np.interp(u, x, [c[i] for _, c in stops]) for i in range(3)], 1)
# สูตรต่อชนิด: สีตามยาว, สีขอบ, ขอบเริ่ม, ปลายซีด, จำนวนรอยแตก
KIND = dict(
    rem0=([(0, DEEP), (.18, DEEP), (.46, MID), (.78, SKY), (1, ICE)], PALE, .60, .72, 5), rem1=([(0, DEEP), (.12, DEEP), (.36, MID), (.66, SKY), (1, ICE)], PALE, .58, .76, 6), rem2=([(0, DEEP), (.26, DEEP), (.55, MID), (.85, PALE), (1, ICE)], PALE, .62, .70, 4),
    covB=([(0, DEEP), (.45, DEEP), (.80, MID), (1, PALE)], PALE, .60, .70, 4), covP=([(0, DEEP), (.30, MID), (.75, SKY), (1, ICE)], ICE, .55, .65, 3), covW=([(0, MID), (.14, PALE), (.32, WHITE), (.55, WHITE), (1, WHITE)], WHITE, .60, .55, 3),
    bodyW=([(0, SHADE), (.30, WHITE), (1, A(.96, 1., 1.))], A(.97, 1., 1.), .65, .70, 3), bodyF=([(0, A(.40, .80, 1.)), (.40, A(.82, .94, 1.)), (1, WHITE)], WHITE, .60, .65, 3), bodyP=([(0, MID), (.45, SKY), (1, ICE)], PALE, .60, .68, 3),
    bodyS=([(0, DEEP), (.45, MID), (1, PALE)], PALE, .60, .70, 3), bodyB=([(0, DEEP), (.60, DEEP), (1, MID)], SKY, .62, .76, 3),
    crest=([(0, WHITE), (.30, WHITE), (.52, A(.62, .93, 1.)), (.76, A(.30, .88, 1.)), (1, A(.16, .78, 1.))], WHITE, .55, .75, 5),
    tailA=([(0, DEEP), (.20, MID), (.55, SKY), (1, ICE)], PALE, .55, .68, 5), tailB=([(0, DEEP), (.45, DEEP), (.75, MID), (1, PALE)], PALE, .60, .72, 5),
    ribbon0=([(0, DEEP), (.20, DEEP), (.45, MID), (.75, SKY), (1, ICE)], PALE, .62, .84, 6), ribbon1=([(0, DEEP), (.25, MID), (.55, DEEP), (.82, MID), (1, PALE)], CYAN, .62, .84, 6))
def feather(kind, asp):      # asp = ยาว/กว้าง ของใบแม่แบบ
    stops, edge, e0, tip0, nline = KIND[kind]; seed = sum(map(ord, kind)) * 7 % 101; rng = np.random.default_rng(seed)
    LINES = []
    for side in (0, 1):
        q = np.sort((np.arange(nline) + rng.uniform(.25, .75, nline)) / (nline + .35)) * 1.05
        LINES.append((q, rng.uniform(-1, 1, nline + 1), rng.uniform(.6, 1.6, nline) * .9 / asp * 2.2, rng.uniform(-1, 1, nline + 1)))
    SP = rng.random((7, 2)) * A(.75, .7) + A(.15, .15)
    def paint(D):
        u, v = D['uv'][:, 0].clip(0, 1), D['uv'][:, 1].clip(0, 1); n = len(u); x = v * 2 - 1; ax = np.abs(x); c = grad(u, stops)
        c = mix(c, edge, ss(e0 - .08, .98, ax) * (.35 + .65 * ss(.05, .45, u))); c = mix(c, PALE if kind not in ('bodyB',) else SKY, ss(tip0, .99, u) * (.85 if kind != 'crest' else 0))
        val = np.zeros(n); h = np.zeros(n); line = np.zeros(n)
        for side, m in enumerate((x < 0, x >= 0)):
            q_, shade, slope, ht = LINES[side]; q = u - ax * float(np.mean(slope)) * .5      # รอยแตกเฉียงจากสันออกขอบไปทางปลาย
            j = np.searchsorted(q_, q); val = np.where(m, shade[j] * .08, val)
            kn = np.r_[-.3, q_, 1.3]; hv = np.r_[ht[0], (ht[:-1] + ht[1:]) / 2, ht[-1]]; h = np.where(m, np.interp(q, kn, hv), h)
            dq = np.min(np.abs(q[:, None] - q_[None]), 1); line = np.where(m, ss(.011, .002, dq) * ss(.04, .12, ax) * ss(.97, .7, ax), line)
        if kind in WHITES: c = mix(c, SHADE, np.clip(-val * 4 + .10 * (x < 0), 0, .5) * (.3 if kind == 'crest' else 1))      # ใบขาว: เงาเป็นฟ้าไม่ใช่เทา
        else: c = c * (1 + val)[:, None] * (1 - .05 * (x < 0))[:, None]
        c = mix(c, ICE, line * .45)
        ridge = np.exp(-(x / .075) ** 2) * ss(.03, .14, u) * ss(.99, .80, u); c = mix(c, ICE, ridge * .62)
        rim = ss(.76, .95, ax) * ss(.04, .22, u); rim = np.maximum(rim, ss(.955, .995, u)); c = mix(c, A(.82, .97, 1.), rim * .8)
        sp = np.zeros(n)
        for su, sv in SP:
            du, dv = np.abs(u - su) * asp, np.abs(v - sv); sp = np.maximum(sp, ss(.035, .0, du + dv * 3.5 * (du > .0) * 1) + ss(.09, .0, dv + du * 12) * .0)
        c = mix(c, A(1, 1, 1), np.clip(sp, 0, 1))
        g = np.maximum.reduce([rim * .55, ridge * .25, ss(.80, 1.0, u) * .5 * (.3 + .7 * ss(.2, .9, ax)), ss(.22, .0, u) * .10, np.clip(sp, 0, 1) * .9, line * .12])
        if kind == 'bodyB': g = g * .6
        if kind.startswith('body') or kind == 'covW': g = g * .7
        if kind in WHITES: g = np.maximum(g, .07 if kind != 'crest' else .09 + .12 * ss(.5, 1., u))
        hgt = .0042 * h * (1 - .4 * ax) + .0045 * (1 - ax) + .0006 * line
        return dict(c=np.clip(c, 0, 1), h=hgt, g=np.clip(g, 0, 1), r=np.clip(.17 + .05 * val / .08 - .04 * rim + .04 * line, .12, .25))
    return paint
# ---------- ผิวปั้น ----------
def facets(P, f, sd):      # เหลี่ยมเจียระไน: ช่อง Worley → ค่าสี ความสูงแบบระนาบ ขอบ
    ed, cid = cells(P, f, sd); tilt = np.stack([hsh(cid * 91.3, k) - .5 for k in (1, 2, 3)], 1); Q = P * f; h = ((Q - np.floor(Q) - .5) * tilt).sum(1); return ed, cid, h
def skin(D):      # ลำตัว: ขาวบน → ฟ้า → น้ำเงินที่ท้องล่าง/ต้นขา
    P, ao = D['P'], D['ao']; z, y = P[:, 2], P[:, 1]; ed, cid, h = facets(P * A(1, .8, .65), 24, 3); v = fbm(P, 5, 2) - .5
    c = grad(z + v * .05, [(.50, DEEP), (.80, DEEP), (.95, MID), (1.10, SKY), (1.22, PALE), (1.34, ICE), (2.0, ICE)])
    fr = ss(.0, .25, y) * ss(1.0, 1.2, z); c = mix(c, WHITE, fr * .7); hi = ss(1.20, 1.36, z); c = c * (1 - (1 - (.90 + .16 * cid) * (.72 + .28 * ao)) * (1 - hi))[:, None]; c = mix(c, SHADE, hi * np.clip((1 - ao) * .8 + (.5 - cid) * .3, 0, .7)); e = ss(.10, .02, ed); c = mix(c, PALE, e * .4)
    nk = ss(1.28, 1.40, z); c = mix(c, WHITE, nk * .9)      # คอขาว ร่องไหนก็ไม่เห็นเทา
    leg = ss(.62, .54, z); c = mix(c, grad(z, [(.10, ICE), (.30, PALE), (.45, ICE), (.60, PALE)]) * (.88 + .16 * cid)[:, None], leg); c = mix(c, SKY, leg * e * .45)      # แข้งน้ำแข็งซีด
    return dict(c=c, h=.006 * h, g=e * .25 * ss(1.3, 1.0, z) * (1 - nk) + .04 + .04 * ss(1.2, 1.36, z) + .05 * nk, r=np.full(len(z), .2))
def head(D):
    P, ao = D['P'], D['ao']; q = P.copy(); q = B.HP + (q - B.HP) / B.HK; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; ed, cid, h = facets(P * A(1, .6, 1), 46, 5)
    c = grad(z, [(1.66, SHADE), (1.74, A(.80, .94, 1.)), (1.78, WHITE), (1.90, A(.96, 1., 1.))]); c = mix(c, SHADE, np.clip((1 - ao) * .9 + (.5 - cid) * .25, 0, .75)); e = ss(.09, .02, ed); c = mix(c, SHADE, e * .45)
    d = np.linalg.norm((np.stack([x, y, z], 1) - B.EYE) * A(1, .62, 1.5), axis=1); k = ss(.042, .028, d); c = mix(c, NAVY, k)
    st = np.abs(z - (1.789 + (B.EYE[1] - y) * .12)) ; tail = ss(.0055, .0015, st) * ss(.352, .335, y) * ss(.27, .31, y); c = mix(c, NAVY * 1.6, tail)      # หางตาเข้มลากหลัง
    mouth = ss(.010, .003, np.abs(z - 1.741)) * ss(.375, .40, y); c = mix(c, NAVY, mouth * .8)
    throat = ss(.362, .388, y) * ss(1.750, 1.742, z) * ss(1.742 - (y - .35) * .55 - .022, 1.742 - (y - .35) * .55 - .008, z) * ss(.040, .030, x); c = mix(c, A(.012, .035, .16), throat); k = np.maximum(k, throat)      # ในปาก
    return dict(c=c, h=.0030 * h * (1 - k), g=np.maximum(e * .10, .07) * (1 - k), r=np.full(len(z), .18))
def feet(D):
    P, ao = D['P'], D['ao']; z = P[:, 2]; ed, cid, h = facets(P * A(1, 1, .8), 55, 9)
    c = grad(z, [(0, PALE), (.09, ICE), (.20, PALE), (.40, PALE), (.62, SKY)]); c = c * (.88 + .2 * cid)[:, None] * (.68 + .32 * ao)[:, None]; e = ss(.08, .02, ed); c = mix(c, SKY, e * .35)
    return dict(c=c, h=.0030 * h + .0012 * ss(.0, .2, ed), g=ss(.75, 1, cid) * .12, r=np.full(len(z), .2))
def horn(D):      # จะงอย เล็บ: น้ำแข็งซีด โคนฟ้าเข้ม · uv u: โคน → ปลาย
    u, v = D['uv'][:, 0], D['uv'][:, 1]; n = len(u); c = grad(u, [(0, SKY), (.22, PALE), (.55, ICE), (1, A(.96, 1., 1.))]) if D.get('dark') else grad(u, [(0, SKY), (.18, PALE), (.45, ICE), (1, A(.96, 1., 1.))]); fl = np.abs(np.sin(v * math.pi * 8 + u * 5)); c = c * (.95 + .07 * fl)[:, None]; li = ss(.012, .002, np.abs((u * 3.7 + np.sin(v * 17) * .12) % 1 - .5)); c = mix(c, ICE, li * .35)
    return dict(c=c, h=.0008 * fl, g=ss(.82, 1, u) * .3 + li * .08, r=np.full(n, .2))
def solid(col, g=0., r=.15):
    return lambda D: dict(c=np.tile(A(*col), (len(D['uv']), 1)), g=np.full(len(D['uv']), g), r=np.full(len(D['uv']), r))
def iris(D):
    u, v = D['uv'][:, 0] * 2 - 1, D['uv'][:, 1] * 2 - 1; r = np.hypot(u, v); a = np.arctan2(v, u); c = mix(C_(A(.75, 1., 1.), len(r)), A(.05, .72, 1.), ss(.1, .65, r)); c = mix(c, A(.02, .25, .75), ss(.7, 1., r)); c = c * (.9 + .15 * np.sign(np.sin(a * 6)))[:, None]; c = mix(c, A(1, 1, 1), ss(.16, .05, np.hypot(u - .3, v - .35)))
    return dict(c=np.clip(c, 0, 1), g=ss(1.05, .7, r) * .85 + .1, r=np.full(len(r), .12))
def gem(D):
    u, v = D['uv'][:, 0], D['uv'][:, 1]; k = (u * 8).astype(int) % 8; c = grad(v, [(0, A(.95, 1., 1.)), (.45, CYAN), (1, A(.08, .50, 1.))]); c = c * (.8 + .3 * hsh(k, 3))[:, None]
    return dict(c=np.clip(c, 0, 1), g=np.ones(len(u)), r=np.full(len(u), .12))
def mouth(D):      # ด้านในจะงอย: น้ำเงินเข้ม ลึกเข้าไปเป็นน้ำเงินเกือบดำ · uv u: โคน → ปลาย
    u = D['uv'][:, 0]; c = grad(u, [(0, A(.006, .016, .08)), (.3, A(.02, .06, .24)), (.65, A(.05, .14, .45)), (1, A(.10, .30, .70))]); return dict(c=c, g=.03 * u, r=np.full(len(u), .3))
def tongue(D):      # ลิ้นฟ้าเรือง ร่องกลางเข้ม
    u, v = D['uv'][:, 0], D['uv'][:, 1]; gr = ss(.10, .0, np.abs(v - .4)); c = grad(u, [(0, A(.03, .18, .55)), (.4, A(.10, .62, .95)), (1, A(.55, 1., 1.))]); c = mix(c, A(.02, .16, .50), gr * .8); return dict(c=c, g=np.clip(.25 + .4 * u - .2 * gr, 0, 1), r=np.full(len(u), .2))
def arm(D):      # ท่อนแขนปีก: ลายขนเกล็ดซ้อน · uv u: ตามแขน, v รอบแขน
    u, v = D['uv'][:, 0], D['uv'][:, 1]; y = v * 7; j = np.floor(y); fy = y - j - .5; x = u * 22 - 1.6 * fy ** 2 + .5 * (j % 2); f = x - np.floor(x)
    c = grad(f, [(0, A(.10, .30, .80)), (.35, A(.34, .66, 1.)), (.8, A(.70, .90, 1.)), (1, A(.94, .99, 1.))]); ln = ss(.07, .0, np.abs(fy)); c = mix(c, A(.90, .97, 1.), ln * .5); e = ss(.40, .5, np.abs(fy)); c = mix(c, A(.12, .36, .84), e * .5)
    return dict(c=c, h=.004 * f + .001 * ln, g=.05 + .2 * ss(.85, 1., f), r=np.full(len(u), .18))
