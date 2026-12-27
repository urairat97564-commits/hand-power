# ช่างสี: ลายพาดจากข้อมูลเส้นโดยตรง เส้นขน ลายเปลวเรืองแสง ใบขน
import sys, os, math, numpy as np; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
from kit import *
import body as B, rig as R
WHITE, SHADE, INK = A(.90, .92, .94), A(.58, .65, .79), A(.06, .065, .08)
TEAL, PALE, PINK, GUM = A(.12, .92, .72), A(.66, 1.0, .91), A(.78, .42, .44), A(.62, .24, .30)
FL_, HL_ = R.FC, R.HL
def arr_(v, n): return np.broadcast_to(v, (n, 3)).astype(float).copy()
def strand(a, b, sd): return ns(np.stack([a, b, 0 * a], 1), 1, sd)
def poly(q, pts, w, taper=.62):      # ระยะมีเครื่องหมายถึงเส้นหัก 2 มิติที่เรียวปลายสองข้าง (<0 = ในลาย)
    pts = np.array(pts, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; best = np.full(len(q), 9.)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; ba = b - a; t = np.clip((q - a) @ ba / max(ba @ ba, 1e-12), 0, 1); d = np.linalg.norm(q - a - t[:, None] * ba, axis=1); u = (L[i] + t * (L[i + 1] - L[i])) / L[-1]; best = np.minimum(best, d - w * np.sin(math.pi * (.04 + .92 * u)) ** taper)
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
for y0, top, bot, w, fork in ((.34, 1.52, 1.04, .032, 0), (.20, 1.52, .90, .040, 1), (.07, 1.50, 1.12, .026, 0), (-.06, 1.52, .88, .042, 1), (-.20, 1.48, 1.08, .030, 0), (-.33, 1.52, .90, .040, 1), (-.47, 1.46, 1.10, .028, 0),
                              (-.60, 1.52, .94, .042, 1), (-.75, 1.48, 1.14, .030, 0), (-.88, 1.50, .98, .040, 1), (-1.02, 1.42, 1.06, .030, 0)):
    h = top - bot; p = lambda dy, f: (y0 + dy, top - h * f); TORSO.append(([p(-.085, -.08), p(-.04, .22), p(.0, .5), p(-.005, .75), p(-.05, 1.0)], w))
    if fork: TORSO.append(([p(-.02, .40), p(.045, .58), p(.075, .80)], w * .62))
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
def scurl(o, sx, sz, k=1.):      # ลายเปลวตัว S มีแฉก: o = กลาง · sx = ทิศ (+1 หน้า)
    f = lambda pts, w: ([(o[0] + x * sx * k, o[1] + z * sz * k) for x, z in pts], w * k)
    return [f([(.20, -.20), (.09, -.15), (.06, -.04), (-.03, .03), (-.14, .05), (-.25, .13)], .040), f([(.07, -.09), (-.02, -.13), (-.11, -.09), (-.18, -.01)], .026), f([(.03, .0), (.07, .08), (.03, .16), (-.05, .17), (-.08, .12), (-.04, .09)], .024), f([(-.08, .045), (-.12, .13), (-.20, .19), (-.29, .22)], .020), f([(.12, -.16), (.14, -.06), (.11, .02)], .018)]
SHOULDER = scurl((.54, 1.04), 1, 1, 1.0); THIGH = scurl((-.76, .99), -1, 1, .95)
FOREARM = [([(x, s) for x, s in pts], w) for pts, w in (([(.10, .80), (.02, .72), (-.03, .64), (.02, .55), (.07, .48), (.03, .40)], .030), ([(-.01, .68), (-.09, .61), (-.11, .52)], .018), ([(.03, .57), (.11, .60), (.12, .68), (.07, .70)], .016))]
def body_paint(D):
    P, N, ao = D['P'], D['N'], D['ao']; n = len(P); x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    thf, sf, df = limbq(P, FL_); thh, sh, dh = limbq(P, HL_)
    fm = (z + .25 * ss(.30, .18, x) < 1.02) & (x > .13) & (y > .02) & (df < .30); hm = (z < .98) & (x > .09) & (y < -.42) & (dh < .34) & ~fm
    d, s, L = R.chain_s(P, R.T[::4]); tm = (y < -1.10) & (x < .22) & (d < .20); torso = ~(fm | hm | tm); ta = s / L[-1]
    # เส้นขน: ลำตัวลู่หลัง-ลง ขาลู่ลง
    phi = np.arctan2(x, z - 1.12); u = np.where(fm, thf * 16, np.where(hm, thh * 17, phi * 42)); v = np.where(fm, sf * 16, np.where(hm, sh * 16, y * 15 - phi * 5))
    if tm.any(): u = np.where(tm, np.arctan2(x, z - np.interp(y, R.T[:, 1][::-1], R.T[:, 2][::-1])) * 12, u); v = np.where(tm, s * 16, v)
    st = strand(u, v, 3); st2 = strand(u * 2.3, v * 1.6, 9); hair = (st - .5) + .6 * (st2 - .5); jag = hair * .024 + (strand(u * .8, v * 3, 5) - .5) * .008
    c = mix(arr_(SHADE, n), WHITE, ss(.25, .88, ao)); c = c * (1 + .11 * hair + .05 * (fbm(P, 5, 2) - .5))[:, None]
    c = mix(c, WHITE * A(.93, .95, .98), ss(.45, .8, fbm(P, 2.2, 8)) * .35)
    sd = np.full(n, 9.); yz = np.stack([y, z], 1); sd = stripes(yz, TORSO, torso & (z > .80), sd); sd = stripes(yz, NECK, torso & (y > .5), sd); sd = stripes(np.stack([x, z], 1), CHEST, torso & (y > .74), sd)
    sd = stripes(np.stack([thf * .12, sf], 1), FORE, fm, sd); sd = stripes(np.stack([thh * .12, sh], 1), HIND, hm, sd)
    # ด้านในของขา (มุมข้าม ±180)
    sd = stripes(np.stack([np.mod(thf, TAU) * .12, sf], 1), [q for q in FORE if max(p[0] for p in q[0]) > .36], fm & (thf < 0), sd); sd = stripes(np.stack([np.mod(thh, TAU) * .12, sh], 1), [q for q in HIND if max(p[0] for p in q[0]) > .36], hm & (thh < 0), sd)
    # หาง: วงถี่ขึ้นไปทางปลาย
    s_m = s; at = .14
    for i in range(12):
        w = .040 - .0017 * i; q = np.abs(s_m + .035 * np.sin(np.arctan2(x, z) * 2 + i * 2.3) - at) - w * (.75 + .25 * np.sin(x * 40 + i)); sd = np.where(tm, np.minimum(sd, q), sd); at += .165 - .0085 * i
    # ลายเปลวเรืองแสง
    fsd = flame(yz, SHOULDER, (x > .25) & (z > .72) & ~tm); fsd = np.minimum(fsd, flame(yz, THIGH, (x > .2) & (z > .68) & (y < -.4))); fsd = np.minimum(fsd, flame(np.stack([thf * .12, sf], 1), FOREARM, fm & (np.abs(thf) < 1.7)))
    fsd = fsd + jag * .35; tl = ss(.70, .80, ta) * tm
    mk = ss(.005, -.004, sd + jag); c = mix(c, INK * (1 + .5 * hair)[:, None], mk)
    c = mix(c, mix(arr_(TEAL * .85, n), PALE, ss(.0, .5, hair + .2)) , tl * (1 - mk * .5)); c = mix(c, TEAL * .45, tl * mk * .6)
    edge = ss(.014, .002, fsd) * ss(-.004, .004, fsd); c = mix(c, A(.05, .45, .42), edge * .75)
    fm_ = ss(.004, -.003, fsd); fc = mix(arr_(TEAL, n), PALE, ss(-.014, -.002, fsd)); c = mix(c, fc, fm_)
    pad = ss(.030, .012, z) * ss(-.5, -.8, N[:, 2]); c = mix(c, A(.52, .42, .44), pad)
    h = .0030 * hair * (1 - pad) + .0006 * fm_
    return dict(c=c, h=h, g=np.clip(fm_ * .42 + tl * .12, 0, 1), r=.62 - .12 * fm_)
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
def head_paint(D, jawm=False):
    P, N, ao = D['P'], D['N'], D['ao']; n = len(P); q = headq(P); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; q = np.stack([x, y, z], 1)
    jq = (q - B.HINGE) @ B.jawR() + B.HINGE if jawm else q
    phi = np.arctan2(z + .03, x); u = phi * 26; v = np.hypot(y - .62, np.hypot(x, z) * .5) * 17
    st = strand(u, v, 4); st2 = strand(u * 2.4, v * 1.7, 12); hair = (st - .5) + .6 * (st2 - .5); jag = hair * .019
    c = mix(arr_(SHADE, n), WHITE, ss(.2, .85, ao)); c = c * (1 + .10 * hair + .05 * (fbm(P, 7, 6) - .5))[:, None]
    sd = np.full(n, 9.); side = (x > .17) & (y < .22) & (not jawm); sd = stripes(np.stack([y, z], 1), CHEEK, side, sd)
    top = (z > .10) & (y < .19) & (N[:, 2] > -.1) & (not jawm); sd = stripes(np.stack([x, y], 1), CROWN, top, sd); sd = stripes(np.stack([x, z], 1), BROWS, (y > .05) & (y < .30) & (not jawm), sd)
    if jawm: sd = stripes(np.stack([jq[:, 1], jq[:, 2]], 1), [([(.16, -.19), (.07, -.21), (-.02, -.27)], .020), ([(.28, -.24), (.22, -.27), (.16, -.30)], .014)], x > .08, sd)
    mk = ss(.004, -.003, sd + jag); c = mix(c, INK * (1 + .5 * hair)[:, None], mk)
    h = .0024 * hair; r = np.full(n, .6); g = np.zeros(n)
    if not jawm:
        lid = seg3(q, B.EYEU + [], .016, .016); lid = np.minimum(lid, seg3(q, B.EYED, .010)); lid = np.minimum(lid, seg3(q, [(.082, .222, .042), (.068, .262, .018), (.066, .325, .000), (.078, .375, -.022)], .013, .004))
        c = mix(c, INK, ss(.005, -.004, lid + jag * .4))
        for i in range(3):      # จุดโคนหนวด
            for j in range(4): d = np.linalg.norm(q[:, [0, 2]] - A(.050 + .028 * j + .008 * i, -.050 - .024 * i - .004 * j * j), axis=1); c = mix(c, A(.22, .22, .27), ss(.0075, .0035, d) * ss(.36, .42, y))
        c = mix(c, A(.72, .72, .80), ss(.010, .002, x) * ss(.45, .52, y) * ss(.04, -.06, z) * .8)
        e = np.linalg.norm((q - A(.280, -.115, .285)) / A(.060, .085, .072), axis=1); ear = ss(.20, .24, z) * ss(.17, .22, x)
        front = ss(.0, .45, N[:, 1]); c = mix(c, A(.86, .64, .66), ss(1.15, .5, e) * front * .7 * ear); c = mix(c, INK * 1.6, ss(.0, -.35, N[:, 1]) * ear * ss(.25, .31, z))
        lz = B.lipz(y); lip = ss(.016, .006, np.abs(z - lz - .004)) * ss(.02, .10, y) * ss(.60, .54, y); c = mix(c, A(.16, .08, .10), lip)
        inn = (N[:, 2] < -.35) & (z < lz + .02) & (z > lz - .06) & (x < .14) & (y > .0) & (y < .54); c = np.where(inn[:, None], mix(arr_(GUM * .55, n), GUM, ss(.2, .5, y)) * (.75 + .25 * np.sin(y * 120))[:, None], c); h = np.where(inn, .002 * np.sin(y * 120), h); r = np.where(inn, .3, r)
    else:
        lip = ss(.020, .008, np.abs(jq[:, 2] + .132)) * ss(.02, .10, jq[:, 1]); c = mix(c, A(.16, .08, .10), lip)
        inn = (jq[:, 2] > -.20) & (jq[:, 2] < -.10) & (np.abs(jq[:, 0]) < .085 - .03 * ss(.3, .45, jq[:, 1])) & (jq[:, 1] > -.02) & (jq[:, 1] < .47) & (N[:, 2] > .2)
        c = np.where(inn[:, None], mix(arr_(GUM * .5, n), GUM, ss(.15, .45, jq[:, 1])), c); h = np.where(inn, 0, h); r = np.where(inn, .28, r)
    return dict(c=c, h=h, g=g, r=r)
def neck_striped(p): return poly(np.array([[p[1], p[2]]]), smoothpts(NECK[0][0]), .05)[0] < 0 or any(poly(np.array([[p[1], p[2]]]), smoothpts(s), w + .03)[0] < 0 for s, w in NECK + TORSO[:2])
# ---------- แถบภาพใบขน/ปอยขน (u ขวาง, v โคน→ปลาย) ----------
def lock_paint(kind):
    def f(D):
        u, v = D['uv'][:, 0], D['uv'][:, 1]; n = len(u); a = strand(u * 16 + .6 * v, v * 2.2, 21); b = strand(u * 40 + 1.5 * v, v * 5, 22); hair = (a - .5) + .6 * (b - .5)
        c = mix(arr_(SHADE * 1.06, n), WHITE, ss(.0, .48, v + hair * .25)); c = c * (1 + .13 * hair)[:, None] * (1 - .07 * ss(.25, .5, np.abs(u - .5)))[:, None]; g = np.zeros(n)
        if kind == 's':
            w = .15 * np.sin(np.clip((v - .14) / .82, 0, 1) * math.pi) ** .8; m = ss(.03, -.03, np.abs(u - .5 - .22 * (v - .55)) - w + hair * .10); c = mix(c, INK, m * (w > .005))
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
    c = mix(arr_(SHADE * 1.04, n), WHITE, ss(.02, .42, v + a * .2)); g = np.zeros(n)
    if kind == 'sec': m = ss(.20, .62, v + a * .18 + ax * .05); c = mix(c, A(.20, .80, .66), m); c = mix(c, TEAL, ss(.55, .78, v) * m); c = mix(c, PALE * 1.02, ss(.82, .99, v + ax * .14 + a * .2)); g = .22 * ss(.72, .98, v + ax * .2)
    if kind == 'pri': m = ss(.42, .72, v + a * .18 + ax * .05); c = mix(c, A(.18, .78, .66), m); c = mix(c, TEAL, ss(.66, .84, v) * m); c = mix(c, PALE, ss(.86, 1., v + ax * .12 + a * .2)); g = .24 * ss(.78, 1., v + ax * .15)
    if kind == 'out': m = ss(.15, .65, (u - .5) * 2 * 1.0 + a * .3) * ss(.35, .65, v); c = mix(c, A(.20, .84, .70), m); c = mix(c, PALE, ss(.9, 1., v)); g = .18 * m
    c = c * (1 + .10 * bar + .08 * a)[:, None]; c = mix(c, A(.96, .98, 1.), shaft * .65); c = c * (1 - .30 * split)[:, None] * (1 - .22 * ss(.82, 1., ax))[:, None]
    c = mix(c, A(.97, .99, 1.), .45 * ss(.62, .80, ax) * ss(.95, .80, ax) * (u < .5))
    return dict(c=c, h=.0030 * shaft + .0012 * bar - .002 * split + .004 * (1 - ax ** 2), g=g, r=.55)
# ลายก้นหอยบนขนคลุมปีก (พิกัดบนระนาบแขนปีก)
def swirl(P):
    o = R.WB[1] * .45 + R.WB[2] * .55 + A(.04, -.26, -.16); e1 = nrm(R.WB[2] - R.WB[1]); e2 = A(0, -1, .1); e2 = nrm(e2 - e1 * (e2 @ e1)); d = P - o; a = np.abs(P[:, 0]) if False else None
    q = np.stack([d @ e1, d @ e2], 1); t = np.linspace(0, 1, 40); ang = t * TAU * 1.55 - 1.2; r = .025 + .21 * t ** 1.15; sp = np.stack([r * np.cos(ang), r * np.sin(ang)], 1)
    sd = poly(q, sp, .034, .5)
    for tail in ([sp[-1], sp[-1] + A(-.10, .08), sp[-1] + A(-.24, .09)], [sp[30], sp[30] * 1.45, sp[30] * 1.55 + A(-.12, .02)], [sp[22], sp[22] * 1.7 + A(.05, .05), sp[22] * 1.9 + A(.14, .05)]): sd = np.minimum(sd, poly(q, smoothpts(tail, 10), .026, .7))
    return sd
def top_paint(D):      # ขนคลุมด้านบน: มีช่องของตัวเอง (A = uv ในใบ)
    u, v = D['A'][:, 0], D['A'][:, 1]; r = vane_paint(u, v, 'cov'); sd = swirl(D['P']); m = ss(.006, -.004, sd); c = mix(r['c'], mix(arr_(TEAL, len(u)), PALE, ss(-.016, -.002, sd)), m); c = mix(c, A(.05, .45, .42), ss(.016, .003, sd) * (1 - m) * .6); r['c'] = c; r['g'] = .38 * m; return r
def arm_paint(D):      # ขอบหน้าปีก: เกล็ดขนเล็กซ้อน
    u, v = D['uv'][:, 0], D['uv'][:, 1]; n = len(u); a = strand(u * 200, v * 30, 41) - .5
    row = u * 30; col = v * 14; k = np.floor(row); col = col + (k % 2) * .5; fx = col - np.floor(col) - .5; fy = row - k
    y = np.mod(fy + 1.6 * fx * fx, 1.0); c = mix(arr_(SHADE * 1.1, n), WHITE, ss(.0, .55, y + a * .3)); c = c * (1 - .16 * ss(.88, 1., y) - .10 * ss(.38, .5, np.abs(fx)))[:, None] * (1 + .08 * a)[:, None]
    return dict(c=c, h=.005 * y * (1 - 1.5 * fx * fx) + .001 * a, r=.6)
# ---------- ชิ้นเล็ก ----------
def claw_paint(D): u = D['uv'][:, 0]; return dict(c=mix(arr_(A(.16, .15, .17), len(u)), A(.018, .018, .024), ss(.05, .35, u)) * (1 + .15 * (strand(D['uv'][:, 1] * 20, u * 3, 51) - .5))[:, None], h=.0006 * strand(D['uv'][:, 1] * 30, u * 4, 52), r=.20)
def tooth_paint(D): u = D['uv'][:, 0]; return dict(c=mix(arr_(A(.68, .55, .40), len(u)), A(.97, .95, .86), ss(.02, .45, u)), h=0 * u, r=.22)
def nose_paint(D):
    P, ao = D['P'], D['ao']; n = len(P); c = arr_(PINK, n) * (.70 + .34 * ao)[:, None] * (1 + .14 * (fbm(P, 90, 61) - .5))[:, None]; q = headq(P); c = mix(c, A(.20, .07, .09), ss(.55, .30, ao)); c = mix(c, A(.30, .12, .15), ss(.010, .004, np.abs(q[:, 0])) * ss(.05, .02, q[:, 2])); return dict(c=c, h=.0012 * fbm(P, 130, 62), r=.25)
def tongue_paint(D): u, v = D['uv'][:, 0], D['uv'][:, 1]; n = len(u); c = mix(arr_(A(.50, .12, .20), n), A(.86, .42, .48), ss(.15, .8, u)) * (.85 + .3 * ns(D['P'], 90))[:, None]; mid = ss(.03, .005, np.abs(v - .5)) * .0 + ss(.03, .005, np.minimum(v, 1 - v)); c = c * (1 - .3 * mid)[:, None]; return dict(c=c, h=.002 * ns(D['P'], 120) - .002 * mid, r=.3)
def mouth_paint(D): n = len(D['P']); return dict(c=arr_(A(.20, .035, .06), n) * (.6 + .6 * ns(D['P'], 30))[:, None], h=np.zeros(n), r=.4)
def eye_paint(D):
    q = D['A']; x, y, f = q[:, 0], q[:, 1], q[:, 2]; r = np.hypot(x, y); a = np.arctan2(y, x); n = len(x)
    c = mix(arr_(A(.62, 1.0, .82), n), A(.04, .78, .56), ss(.15, .55, r) + .18 * np.sin(a * 23 + 2 * np.sin(a * 5)) * ss(.2, .5, r)); c = mix(c, A(.01, .22, .20), ss(.66, .84, r)); c = mix(c, A(.01, .03, .04), ss(.84, .93, r))
    p = np.hypot(x / .17, y / .62); c = mix(c, A(.003, .006, .008), ss(1.12, .92, p)); c = mix(c, A(1, 1, 1), ss(.10, .06, np.hypot(x + .24, y - .30))); c = np.where((f < 0)[:, None], A(.02, .03, .03), c)
    return dict(c=c, g=np.clip(.62 * ss(.84, .6, r) * ss(.95, 1.25, p) * (f > 0), 0, 1), r=.12)
def rim_paint(D): n = len(D['uv']); return dict(c=arr_(A(.035, .04, .055), n), h=np.zeros(n), r=.4)
