# ช่างสี: ลายพาดจากข้อมูลเส้นโดยตรง เส้นขน ลายเปลวเรืองแสง ใบขน
import sys, os, math, numpy as np; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import *
import body as B, rig as R
WHITE, SHADE, INK = A(.90, .92, .94), A(.58, .65, .79), A(.06, .065, .08)
TEAL, PALE, PINK, GUM = A(.12, .92, .72), A(.66, 1.0, .91), A(.78, .42, .44), A(.62, .24, .30)
FL_, HL_ = R.FC, R.HL
from scipy.spatial import cKDTree
def MO_au(y): import mouth as M_; return M_.au(y)
def MO_al(y): import mouth as M_; return M_.al(y)
def arr_(v, n): return np.broadcast_to(v, (n, 3)).astype(float).copy()
def strand(a, b, sd): return ns(np.stack([a, b, 0 * a], 1), 1, sd)
def poly(q, pts, w, taper=1.05):      # ระยะมีเครื่องหมายถึงเส้นหัก 2 มิติที่เรียวปลายสองข้าง (<0 = ในลาย)
    pts = np.array(pts, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; best = np.full(len(q), 9.)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; ba = b - a; t = np.clip((q - a) @ ba / max(ba @ ba, 1e-12), 0, 1); d = np.linalg.norm(q - a - t[:, None] * ba, axis=1); u = (L[i] + t * (L[i + 1] - L[i])) / L[-1]; best = np.minimum(best, d - 1.15 * w * np.sin(math.pi * (.015 + .97 * u)) ** taper)
    return best
def smoothpts(P, n=14):      # เส้นโค้งนุ่มผ่านจุดควบคุม
    P = np.array(P, float); t = np.linspace(0, 1, len(P)); u = np.linspace(0, 1, n)
    from scipy.interpolate import CubicSpline
    return CubicSpline(t, P, bc_type='natural')(u)
def stripes(q, S, gate, sd):      # รวมหลายลาย: S = [(จุด, กว้าง)]
    for pts, w in S:
        pts = smoothpts(pts); i = np.nonzero(gate & (q[:, 0] > pts[:, 0].min() - .15) & (q[:, 0] < pts[:, 0].max() + .15) & (q[:, 1] > pts[:, 1].min() - .15) & (q[:, 1] < pts[:, 1].max() + .15))[0]
        if len(i): sd[i] = np.minimum(sd[i], poly(q[i], pts, w))
    return sd
# ลายลำตัว: พิกัดมองข้าง (y, z)
TORSO = []
for y0, top, bot, w, fork, bow in ((.36, 1.52, 1.08, .028, 0, .06), (.22, 1.55, .84, .044, 1, .12), (.07, 1.30, .98, .020, 0, .07), (-.10, 1.55, .80, .048, 1, .13), (-.27, 1.52, 1.20, .022, 0, .04),
                                   (-.42, 1.55, .86, .040, 1, .12), (-.60, 1.34, .94, .023, 0, .09), (-.75, 1.55, 1.06, .046, 0, .12), (-.94, 1.50, .92, .038, 1, .10), (-1.07, 1.42, 1.10, .020, 0, .05)):
    h = top - bot; p = lambda dy, f: (y0 + dy, top - h * f); TORSO.append(([p(-bow, -.08), p(-bow * .25, .22), p(.02, .52), p(.0, .80), p(-bow * .7, 1.10)], w))
    if fork: TORSO.append(([p(-.01, .38), p(.065, .60), p(.085, .92)], w * .6))
NECK = [([(y - .17, 1.82), (y - .06, 1.60), (y, 1.40), (y - .015, 1.20)], w) for y, w in ((.62, .030), (.78, .036), (.95, .034), (1.10, .024))]
CHEST = [([(.02, .98), (.11, 1.04), (.22, 1.16)], .026), ([(.01, .86), (.09, .91), (.19, 1.00)], .022)]      # พิกัด (x, z)
# ลายขา: พิกัด (มุมรอบขา×รัศมี, ระยะตามขา) · มุม 0 = ด้านนอก + = ด้านหน้า
def legset(L):      # L = [(s, มุมเริ่ม, มุมจบ, เอียง, กว้าง)]
    return [([(a0 * .12, s - tilt), ((a0 + a1) / 2 * .12, s), (a1 * .12, s - tilt * .4)], w) for s, a0, a1, tilt, w in L]
FORE = legset(((.36, -2.9, -.5, .07, .030), (.50, -1.3, 1.1, .06, .032), (.56, 1.6, 3.6, .05, .026), (.66, -2.8, -.2, .06, .030), (.78, -.7, 1.7, .05, .028), (.90, -2.4, .1, .04, .022), (.99, .2, 1.9, .03, .017)))
HIND = legset(((.20, -2.9, -.9, .12, .044), (.36, -1.9, .3, .12, .048), (.50, -3.1, -1.0, .10, .040), (.64, -1.1, 1.2, .08, .036), (.78, 1.2, 3.3, .05, .026), (.88, -2.3, .0, .05, .028), (1.02, -.8, 1.3, .04, .022), (1.15, -2.0, .2, .03, .018)))
def limbq(P, pts):      # → (มุม, ระยะตามขา, ระยะจากแกน)
    d, s, L = R.chain_s(P, pts); n = len(P); c = np.zeros((n, 3))
    for j in range(3): c[:, j] = np.interp(s, L, [p[j] for p in pts])
    r = P - c; th = np.arctan2(r[:, 1] + .35 * np.where(np.abs(r[:, 2]) > np.abs(r[:, 1]), 0, 0), r[:, 0]); return th, s, d
def flame(q, S, gate):      # ลายเปลว/ก้นหอย → ระยะมีเครื่องหมาย
    return stripes(q, S, gate, np.full(len(q), 9.))
def tongues(q, T, gate):      # เปลวไฟ: อ้วนที่โคน แหลมที่ปลาย → ระยะมีเครื่องหมาย
    sd = np.full(len(q), 9.)
    for pts, w in T:
        pts = smoothpts(pts, 20); i = np.nonzero(gate & (q[:, 0] > pts[:, 0].min() - .12) & (q[:, 0] < pts[:, 0].max() + .12) & (q[:, 1] > pts[:, 1].min() - .12) & (q[:, 1] < pts[:, 1].max() + .12))[0]
        if not len(i): continue
        p = q[i]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; best = np.full(len(p), 9.)
        for j in range(len(pts) - 1):
            a, b = pts[j], pts[j + 1]; ba = b - a; t = np.clip((p - a) @ ba / max(ba @ ba, 1e-12), 0, 1); d = np.linalg.norm(p - a - t[:, None] * ba, axis=1); u = (L[j] + t * (L[j + 1] - L[j])) / L[-1]; best = np.minimum(best, d - w * np.maximum(1 - u, 0) ** .75 * np.minimum(1, .45 + 2.2 * u))
        sd[i] = np.minimum(sd[i], best)
    return sd
def fire(o, k): return [([(o[0] + x * k, o[1] + z * k) for x, z in pts], w * k) for pts, w in (
    ([(.13, -.17), (.09, -.04), (-.03, .01), (-.15, .03), (-.23, .13), (-.38, .16)], .095),
    ([(.11, -.12), (.11, .02), (.02, .10), (-.03, .19), (-.02, .28), (-.11, .36)], .062),
    ([(.09, -.12), (-.03, -.11), (-.14, -.06), (-.24, -.08), (-.33, -.13), (-.42, -.10)], .052),
    ([(.12, -.15), (.19, -.05), (.17, .06), (.20, .15), (.15, .23)], .036),
    ([(-.10, .04), (-.20, .03), (-.28, .08), (-.30, .16)], .028))]
SHOULDER = fire((.56, .95), 1.02); THIGH = fire((-.74, .99), .95)
FOREARM = [([(x, s) for x, s in pts], w) for pts, w in (([(.01, .90), (-.02, .78), (-.05, .67), (.02, .57), (.02, .47), (-.05, .36)], .085), ([(.02, .87), (.10, .76), (.09, .66), (.07, .58), (.12, .48)], .048), ([(-.01, .86), (-.10, .77), (-.09, .68), (-.11, .60), (-.14, .54)], .044), ([(-.02, .65), (-.09, .56), (-.07, .46)], .026), ([(.02, .60), (.07, .52), (.05, .42)], .020))]
def body_paint(D):
    P, N, ao = D['P'], D['N'], D['ao']; n = len(P); x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    thf, sf, df = limbq(P, FL_); thh, sh, dh = limbq(P, HL_)
    fm = (z + .25 * ss(.30, .18, x) < 1.02) & (x > .13) & (y > .02) & (df < .30); hm = (z < .98) & (x > .09) & (y < -.42) & (dh < .34) & ~fm
    d, s, L = R.chain_s(P, R.T[::4]); tm = (y < -1.10) & (x < .22) & (d < .20); torso = ~(fm | hm | tm); ta = s / L[-1]
    # เส้นขน: ลำตัวลู่หลัง-ลง ขาลู่ลง
    phi = np.arctan2(x, z - 1.12); u = np.where(fm, thf * 16, np.where(hm, thh * 17, phi * 42)); v = np.where(fm, sf * 16, np.where(hm, sh * 16, y * 15 - phi * 5))
    if tm.any(): u = np.where(tm, np.arctan2(x, z - np.interp(y, R.T[:, 1][::-1], R.T[:, 2][::-1])) * 12, u); v = np.where(tm, s * 16, v)
    hf = lambda a, b: (strand(a * 2., b * 1.5, 3) - .5) + .6 * (strand(a * 4.3, b * 2.4, 9) - .5)
    fk = ss(.30, .70, N[:, 1]) * ss(.40, .60, y) * torso; hair = hf(u, v) * (1 - fk) + hf(x * 46 + z * 4, z * 15 + x * 6) * fk; jag = hair * .013 + (strand(u * 2.4, v * 5, 5) - .5) * .006
    c = mix(arr_(SHADE, n), WHITE, ss(.25, .88, ao)); c = c * (1 + .055 * hair + .04 * (fbm(P, 5, 2) - .5))[:, None]
    c = mix(c, WHITE * A(.93, .95, .98), ss(.45, .8, fbm(P, 2.2, 8)) * .35)
    sd = np.full(n, 9.); yz = np.stack([y, z], 1); ys = y + (z - 1.16) * .42 + ss(1.18, 1.45, z) * (x - .10) * .30 + (fbm(P, 7, 71) - .5) * .07; sd = stripes(np.stack([ys, z], 1), TORSO, torso & (z > .80), sd); sd = stripes(yz, NECK, torso & (y > .5), sd); sd = stripes(np.stack([x, z], 1), CHEST, torso & (y > .74), sd)
    sd = stripes(np.stack([thf * .12, sf], 1), FORE, fm, sd); sd = stripes(np.stack([thh * .12, sh], 1), HIND, hm, sd)
    # ด้านในของขา (มุมข้าม ±180)
    sd = stripes(np.stack([np.mod(thf, TAU) * .12, sf], 1), [q for q in FORE if max(p[0] for p in q[0]) > .36], fm & (thf < 0), sd); sd = stripes(np.stack([np.mod(thh, TAU) * .12, sh], 1), [q for q in HIND if max(p[0] for p in q[0]) > .36], hm & (thh < 0), sd)
    # หาง: วงถี่ขึ้นไปทางปลาย
    s_m = s; at = .14
    for i in range(12):
        w = .040 - .0017 * i; q = np.abs(s_m + .035 * np.sin(np.arctan2(x, z) * 2 + i * 2.3) - at) - w * (.75 + .25 * np.sin(x * 40 + i)); sd = np.where(tm, np.minimum(sd, q), sd); at += .165 - .0085 * i
    # ลายเปลวเรืองแสง
    fsd = tongues(yz, SHOULDER, (x > .25) & (z > .72) & ~tm); fsd = np.minimum(fsd, tongues(yz, THIGH, (x > .2) & (z > .68) & (y < -.4))); fsd = np.minimum(fsd, tongues(np.stack([thf * .12, sf], 1), FOREARM, fm & (np.abs(thf) < 1.7)))
    fsd = fsd + jag * .22; tl = ss(.82, .93, ta) * tm
    mk = ss(.005, -.004, sd + jag); c = mix(c, INK * (1 + .5 * hair)[:, None], mk)
    c = mix(c, mix(arr_(TEAL * .85, n), PALE, ss(.0, .5, hair + .2)) , tl * (1 - mk * .5)); c = mix(c, TEAL * .45, tl * mk * .6)
    edge = ss(.012, .001, fsd) * ss(-.004, .003, fsd); c = mix(c, A(.03, .34, .34), edge * .8)
    fm_ = ss(.0025, -.0025, fsd); fc = mix(arr_(TEAL * .9, n), A(.02, .55, .50), ss(-.008, .0, fsd)); fc = mix(fc, A(.80, 1., .93), ss(-.016, -.034, fsd)); c = mix(c, fc, fm_)
    pad = ss(.030, .012, z) * ss(-.5, -.8, N[:, 2]); c = mix(c, A(.52, .42, .44), pad)
    h = .0012 * hair * (1 - pad) + .0006 * fm_
    mq = (D['P'] - (A(0, 1.09, 1.49) + A(0, .11, -.14) * .85)) / A(.29, .18, .15); inm = ss(1.22, 1.10, np.linalg.norm(mq, axis=1)); c = mix(c, A(.14, .025, .04), inm); h = h * (1 - inm); fm_ = fm_ * (1 - inm); tl = tl * (1 - inm)      # ผิวคอที่เห็นในปาก = เนื้อ
    return dict(c=c, h=h, g=np.clip(fm_ * (.24 + .22 * ss(-.016, -.034, fsd)) + tl * .10, 0, 1), r=.62 - .12 * fm_)
# ---------- หัว ----------
def headq(P):      # โลก → พิกัดหัว (คืนการบีบปากกระบอก)
    q = (P - B.HC) / B.HS; y = q[:, 1]; q[:, 1] = np.where(y > .2, .2 + (y - .2) / .80, y); return q
def seg3(q, pts, r0, r1=None):
    pts = np.array(pts, float); best = np.full(len(q), 9.)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; ba = b - a; t = np.clip((q - a) @ ba / max(ba @ ba, 1e-12), 0, 1); u = (i + t) / (len(pts) - 1); r = r0 if r1 is None else r0 + (r1 - r0) * u; best = np.minimum(best, np.linalg.norm(q - a - t[:, None] * ba, axis=1) - r)
    return best
CHEEK = [([(.165, .00), (.06, -.045), (-.04, -.11), (-.07, -.20)], .024), ([(.13, .085), (.01, .065), (-.11, .0), (-.19, -.10)], .030), ([(.05, .165), (-.08, .150), (-.19, .09), (-.28, -.01)], .027), ([(.165, .110), (.09, .130), (.0, .128)], .015), ([(.02, -.13), (-.07, -.17), (-.16, -.24)], .020)]      # (y, z)
CROWN = [([(.0, .135), (.05, .150), (.105, .120), (.150, .075)], .019), ([(.0, .040), (.055, .060), (.125, .030), (.185, -.035)], .023), ([(.0, -.060), (.07, -.045), (.14, -.085), (.20, -.160)], .025), ([(.0, -.175), (.08, -.165), (.17, -.215), (.22, -.30)], .028),
         ([(.0, .215), (.0, .150)], .011), ([(.0, .020), (.0, -.20)], .013), ([(.225, .03), (.255, -.06), (.28, -.16)], .016)]      # (x, y) มองบน
BROWS = [([(.022, .235), (.040, .170), (.085, .150)], .013), ([(.015, .135), (.055, .120), (.090, .122)], .009)]      # (x, z) มองหน้า
LIP = []      # จุดตามวงริมฝีปาก (โลก) จาก build.py
def lipfade(P):      # สีริมฝีปากซึมเข้าขนราว 5 มม.
    Q = np.c_[np.abs(P[:, 0]), P[:, 1:]]; d, i = cKDTree(LIP[0]).query(Q); return ss(.0075, .0005, d - LIP[1][i])      # ไล่สีเข้าขน ~6 มม.
def inring(P):      # อยู่ด้านในวงริมฝีปาก (ไม่ทาเนื้อแดงออกไปนอกปาก)
    i = cKDTree(LIP[0][:, 1:2]).query(P[:, 1:2])[1]; return np.abs(P[:, 0]) < LIP[0][i, 0] - .012
def lip_paint(D):      # ถ่านชมพูคล้ำ · ด้านในปาก (v≈.75) ชมพูหม่น
    P = D['P']; n = len(P); v = D['uv'][:, 1]; c = mix(arr_(A(.16, .10, .115), n), A(.50, .23, .28), np.exp(-((v - .75) / .13) ** 2)); return dict(c=c * (1 + .12 * (ns(P, 90, 91) - .5))[:, None], h=.0006 * ns(P, 140, 92), r=.55)
def gum_paint(D):
    u, v = D['uv'][:, 0], D['uv'][:, 1]; P = D['P']; n = len(P); c = arr_(A(.74, .32, .39), n) * (1 + .10 * (fbm(P, 45, 93) - .5))[:, None]; c = mix(c, A(.50, .17, .23), .7 * np.exp(-((v - .16) / .11) ** 2)); c = mix(c, A(.30, .07, .10), ss(.55, .72, v)); return dict(c=c, h=.0004 * ns(P, 110, 94), r=.25 + .55 * ss(.5, .7, v))
def head_paint(D, jawm=False):
    P, N, ao = D['P'], D['N'], D['ao']; n = len(P); q = headq(P); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; q = np.stack([x, y, z], 1)
    jq = (q - B.HINGE) @ B.jawR() + B.HINGE if jawm else q
    phi = np.arctan2(z + .03, x); u = phi * 52; v = 1.4 * np.hypot(y - .62, np.hypot(x, z) * .5) * 17
    st = strand(u, v, 4); st2 = strand(u * 2.2, v * 1.7, 12); hair = (st - .5) + .6 * (st2 - .5); jag = hair * .011
    c = mix(arr_(SHADE, n), WHITE, ss(.2, .85, ao)); c = c * (1 + .05 * hair + .04 * (fbm(P, 7, 6) - .5))[:, None]
    sd = np.full(n, 9.); side = (x > .17) & (y < .22) & (not jawm); sd = stripes(np.stack([y, z], 1), CHEEK, side, sd)
    top = (z > .10) & (y < .19) & (N[:, 2] > -.1) & (not jawm); sd = stripes(np.stack([x, y], 1), CROWN, top, sd); sd = stripes(np.stack([x, z], 1), BROWS, (y > .05) & (y < .30) & (not jawm), sd)
    if jawm: sd = stripes(np.stack([jq[:, 1], jq[:, 2]], 1), [([(.16, -.19), (.07, -.21), (-.02, -.27)], .020), ([(.28, -.24), (.22, -.27), (.16, -.30)], .014)], x > .08, sd)
    mk = ss(.004, -.003, sd + jag); c = mix(c, INK * (1 + .5 * hair)[:, None], mk)
    h = .0010 * hair; r = np.full(n, .6); g = np.zeros(n)
    if not jawm:
        lid = seg3(q, B.EYEU + [], .016, .016); lid = np.minimum(lid, seg3(q, B.EYED, .010)); lid = np.minimum(lid, seg3(q, [(.082, .222, .042), (.068, .262, .018), (.066, .325, .000), (.078, .375, -.022)], .013, .004))
        c = mix(c, INK, ss(.005, -.004, lid + jag * .4))
        for i in range(3):      # จุดโคนหนวด
            for j in range(4): d = np.linalg.norm(q[:, [0, 2]] - A(.050 + .028 * j + .008 * i, -.050 - .024 * i - .004 * j * j), axis=1); c = mix(c, A(.22, .22, .27), ss(.0075, .0035, d) * ss(.36, .42, y))
        c = mix(c, A(.72, .72, .80), ss(.010, .002, x) * ss(.45, .52, y) * ss(.04, -.06, z) * .8)
        e = np.linalg.norm((q - A(.280, -.115, .285)) / A(.060, .085, .072), axis=1); ear = ss(.20, .24, z) * ss(.17, .22, x)
        front = ss(.0, .45, N[:, 1]); c = mix(c, A(.86, .64, .66), ss(1.15, .5, e) * front * .7 * ear); c = mix(c, INK * 1.6, ss(.0, -.35, N[:, 1]) * ear * ss(.25, .31, z))
        lz = B.lipz(y)
        inn = (N[:, 2] < -.7) & (np.abs(z - lz) < .011) & (y > -.04) & (y < .55) & inring(P); inn = inn | (np.linalg.norm(np.stack([x / .10, (y - .27) / .27, (z + .11) / .06], 1), axis=1) < 1.2) | (np.linalg.norm(np.stack([x / .13, y / .09, (z + .125) / .07], 1), axis=1) < 1.2); inn = inn | ((np.hypot(x / .14, (z + .125) / .08) < 1) & (y < .10) & (y > -.11)); 
        c = np.where(inn[:, None], mix(arr_(A(.10, .02, .03), n), A(.66, .27, .33), ss(-.03, .22, y)), c); h = np.where(inn, 0, h); r = np.where(inn, .22, r)
    else:
        jn = N @ B.jawR(); inn = (jq[:, 2] > -.147) & (jq[:, 2] < -.08) & (jq[:, 1] > -.06) & (jn[:, 2] > .5) & inring(P)
        inn = inn | ((np.hypot(jq[:, 0] / .14, (jq[:, 2] + .14) / .07) < 1) & (jq[:, 1] < .11) & (jq[:, 1] > -.09)) | ((jq[:, 2] > -.155) & (jq[:, 1] < .12) & (np.abs(jq[:, 0]) < .24))
        c = np.where(inn[:, None], mix(arr_(A(.10, .02, .03), n), A(.66, .27, .33), ss(-.03, .22, jq[:, 1])), c); h = np.where(inn, 0, h); r = np.where(inn, .22, r)
    lf = lipfade(P); c = mix(c, A(.18, .12, .135), lf * .92); h = h * (1 - lf)
    return dict(c=c, h=h, g=g, r=r)
def neck_striped(p): return poly(np.array([[p[1], p[2]]]), smoothpts(NECK[0][0]), .05)[0] < 0 or any(poly(np.array([[p[1], p[2]]]), smoothpts(s), w + .03)[0] < 0 for s, w in NECK + TORSO[:2])
# ---------- แถบภาพใบขน/ปอยขน (u ขวาง, v โคน→ปลาย) ----------
def lock_paint(kind):
    def f(D):
        u, v = D['uv'][:, 0], D['uv'][:, 1]; n = len(u); a = strand(u * 16 + .6 * v, v * 2.2, 21); b = strand(u * 40 + 1.5 * v, v * 5, 22); hair = (a - .5) + .6 * (b - .5)
        c = mix(arr_(SHADE * 1.25, n), WHITE, ss(-.14, .32, v + hair * .25)); c = c * (1 + .09 * hair)[:, None] * (1 - .07 * ss(.25, .5, np.abs(u - .5)))[:, None]; g = np.zeros(n)
        if kind == 's':
            w = .12 * np.sin(np.clip((v - .14) / .82, 0, 1) * math.pi) ** .8; m = ss(.03, -.03, np.abs(u - .5 - .22 * (v - .55)) - w + hair * .10); c = mix(c, INK, m * (w > .005))
        if kind == 't':
            m = ss(.42, .80, v + hair * .22); c = mix(c, mix(arr_(TEAL * .9, n), PALE, ss(.80, 1., v)), m); g = .30 * m * ss(.55, 1., v)
        return dict(c=c, h=.0018 * hair + .0015 * np.exp(-((u - .5) / .10) ** 2), g=g, r=.6)
    return f
def vane_paint(u, v, kind):
    n = len(u); ax = np.abs(u - .5) * 2; bar = strand((v - ax * .09) * 130, u * 2, 31) - .5; a = strand(u * 24, v * 6, 33) - .5
    shaft = ss(.055, .022, np.abs(u - .5) * (1 + v * .8)) * ss(.99, .9, v)
    split = np.zeros(n)
    for v0, sd in ((.34, 1), (.57, -1), (.72, 1)):
        split = np.maximum(split, ss(.010, .003, np.abs(v - v0 - ax * .08)) * ss(.45, .65, ax) * ((u - .5) * sd > 0))
    c = mix(arr_(SHADE * 1.12, n), WHITE, ss(-.14, .28, v + a * .2)); g = np.zeros(n)
    if kind == 'sec': m = ss(.20, .62, v + a * .18 + ax * .05); c = mix(c, A(.20, .80, .66), m); c = mix(c, TEAL, ss(.55, .78, v) * m); c = mix(c, PALE * 1.02, ss(.82, .99, v + ax * .14 + a * .2)); g = .22 * ss(.72, .98, v + ax * .2)
    if kind == 'pri': m = ss(.42, .72, v + a * .18 + ax * .05); c = mix(c, A(.18, .78, .66), m); c = mix(c, TEAL, ss(.66, .84, v) * m); c = mix(c, PALE, ss(.86, 1., v + ax * .12 + a * .2)); g = .24 * ss(.78, 1., v + ax * .15)
    if kind == 'out': m = ss(.15, .65, (u - .5) * 2 * 1.0 + a * .3) * ss(.35, .65, v); c = mix(c, A(.20, .84, .70), m); c = mix(c, PALE, ss(.9, 1., v)); g = .18 * m
    c = c * (1 + .10 * bar + .08 * a)[:, None]
    if kind == 'cov':
        barb = strand((v - ax * .22) * 55, u * 1.5, 35) - .5; c = c * (1 + .20 * barb * ss(.06, .25, ax))[:, None]; c = mix(c, A(.58, .66, .79), .50 * np.maximum(ss(.70, .97, ax), ss(.90, .99, v))); c = mix(c, A(.45, .52, .66), .55 * ss(.16, .09, np.abs(u - .5)) * ss(.035, .07, np.abs(u - .5)) * ss(.9, .7, v)); shaft = ss(.075, .035, np.abs(u - .5) * (1 + v * .6)) * ss(.93, .8, v)
    c = mix(c, A(.98, .99, 1.), shaft * .8); c = c * (1 - .30 * split)[:, None] * (1 - .22 * ss(.82, 1., ax))[:, None]
    c = mix(c, A(.97, .99, 1.), .45 * ss(.62, .80, ax) * ss(.95, .80, ax) * (u < .5))
    return dict(c=c, h=.0030 * shaft + .0012 * bar - .002 * split + (.0015 if kind == 'cov' else .004) * (1 - ax ** 2), g=g, r=.55)
# ลายก้นหอยบนขนคลุมปีก (พิกัดบนระนาบแขนปีก)
def swirl(P):
    o = R.WB[1] * .45 + R.WB[2] * .55 + A(.05, -.17, -.09); e1 = nrm(R.WB[2] - R.WB[1]); e2 = A(0, -1, .1); e2 = nrm(e2 - e1 * (e2 @ e1)); d = P - o
    q = np.stack([d @ e1, d @ e2], 1); t = np.linspace(0, 1, 48); ang = t * TAU * 1.35 - .6; r = .035 + .28 * t ** 1.1; sp = np.stack([r * np.cos(ang), r * np.sin(ang)], 1)
    T = [(sp[::-1][::3], .060), (np.array([sp[-1], sp[-1] * 1.02 + A(-.14, .06), sp[-1] + A(-.30, .02)]), .030), (np.array([sp[36], sp[36] * 1.35 + A(-.06, 0), sp[36] * 1.45 + A(-.18, .0)]), .024), (np.array([sp[28], sp[28] * 1.6, sp[28] * 1.7 + A(.10, .06)]), .022)]
    return tongues(q, T, np.ones(len(q), bool))
def top_paint(D):      # ขนคลุมด้านบน: มีช่องของตัวเอง (A = uv ในใบ)
    u, v = D['A'][:, 0], D['A'][:, 1]; r = vane_paint(u, v, 'cov'); sd = swirl(D['P']); m = ss(.005, -.004, sd); c = mix(r['c'], mix(arr_(A(.02, .72, .60), len(u)), A(.75, 1., .92), ss(-.008, -.024, sd)), m); c = mix(c, A(.04, .36, .42), ss(.016, .003, sd) * (1 - m) * .85); r['c'] = c; r['g'] = .55 * m; return r
def smoothwhite(n, v): return mix(arr_(SHADE * 1.12, n), WHITE * .97, ss(-.30, .22, v))      # ขาวเรียบ สว่างเท่าขนคลุมแถวอื่น
def lead_paint(D):      # ขนคลุมขอบหน้าปีก: ขาว เส้นก้านจางๆ เท่านั้น
    u, v = D['uv'][:, 0], D['uv'][:, 1]; n = len(u); c = smoothwhite(n, v) * (1 + .03 * (strand(u * 18, v * 3, 43) - .5))[:, None]; shaft = ss(.05, .02, np.abs(u - .5) * (1 + v * .8)) * ss(.95, .75, v)
    c = c * (1 - .15 * ss(.50, .05, v) - .10 * ss(.33, .50, np.abs(u - .5)))[:, None]      # โคน/ขอบใบเทาอ่อน ให้เห็นรูปใบ
    c = c * (1 - .07 * ss(.05, .09, np.abs(u - .5)) * ss(.15, .10, np.abs(u - .5)) * ss(.9, .6, v))[:, None]; c = mix(c, A(.98, .99, 1.), shaft * .6); return dict(c=c, h=.0005 * shaft, r=.6)
def arm_paint(D):      # ท่อขอบหน้าปีก: สีเดียวกับขนคลุมแถวหน้า มีเส้นขนจางตามแนวยาว
    u, v = D['uv'][:, 0], D['uv'][:, 1]; n = len(u); a = strand(v * 60, u * 3, 41) - .5; c = smoothwhite(n, .25 + 0 * v) * (1 + .04 * a)[:, None]
    return dict(c=c, h=.0004 * a, r=.6)
def claw_paint(D): u = D['uv'][:, 0]; return dict(c=mix(arr_(A(.16, .15, .17), len(u)), A(.018, .018, .024), ss(.05, .35, u)) * (1 + .15 * (strand(D['uv'][:, 1] * 20, u * 3, 51) - .5))[:, None], h=.0006 * strand(D['uv'][:, 1] * 30, u * 4, 52), r=.20)
def tooth_paint(D): u = D['uv'][:, 0]; return dict(c=mix(arr_(A(.68, .55, .40), len(u)), A(.97, .95, .86), ss(.02, .45, u)), h=0 * u, r=.22)
def nose_paint(D):
    P, ao = D['P'], D['ao']; n = len(P); c = arr_(PINK, n) * (.70 + .34 * ao)[:, None] * (1 + .14 * (fbm(P, 90, 61) - .5))[:, None]; q = headq(P); c = mix(c, A(.20, .07, .09), ss(.55, .30, ao)); c = mix(c, A(.30, .12, .15), ss(.010, .004, np.abs(q[:, 0])) * ss(.05, .02, q[:, 2])); return dict(c=c, h=.0012 * fbm(P, 130, 62), r=.25)
def eye_paint(D):
    q = D['A']; x, y, f = q[:, 0], q[:, 1], q[:, 2]; r = np.hypot(x, y); a = np.arctan2(y, x); n = len(x)
    c = mix(arr_(A(.62, 1.0, .82), n), A(.04, .78, .56), ss(.15, .55, r) + .18 * np.sin(a * 23 + 2 * np.sin(a * 5)) * ss(.2, .5, r)); c = mix(c, A(.01, .22, .20), ss(.66, .84, r)); c = mix(c, A(.01, .03, .04), ss(.84, .93, r))
    p = np.hypot(x / .17, y / .62); c = mix(c, A(.003, .006, .008), ss(1.12, .92, p)); c = mix(c, A(1, 1, 1), ss(.10, .06, np.hypot(x + .24, y - .30))); c = np.where((f < 0)[:, None], A(.02, .03, .03), c)
    return dict(c=c, g=np.clip(.62 * ss(.84, .6, r) * ss(.95, 1.25, p) * (f > 0), 0, 1), r=.12)
def rim_paint(D): n = len(D['uv']); return dict(c=arr_(A(.035, .04, .055), n), h=np.zeros(n), r=.4)
