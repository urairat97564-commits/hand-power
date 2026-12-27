# ท่าของฟีนิกซ์ (30 fps อยู่กับที่): fly dive spread cast land idle · build(ob) · python anim.py = ทำท่าใหม่ใส่ phoenix.blend
# ทุกท่าคือ "สถานะ" (ลำตัว คอ หัว ปีก ขา หาง) ที่เป็นฟังก์ชันเรียบของเวลา แล้วแปลงเป็นมุมกระดูก
import sys, os, math, numpy as np; HD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HD, HD + '/..']
import bpy
from mathutils import Matrix, Vector
from gkit import Rig, rv, K
import rig as R

TAU = math.tau; A = lambda *v: np.array(v, float); I3 = np.eye(3); MX = np.diag([-1., 1, 1])
def ss(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def S(x): return math.sin(TAU * x)
def C(x): return math.cos(TAU * x)
def slerp(Ga, Gb, k):
    if k <= 0: return Ga
    if k >= 1: return Gb
    a = Matrix(Ga.tolist()).to_quaternion(); b = Matrix(Gb.tolist()).to_quaternion()
    return np.array(a.slerp(b, k).to_matrix())
def between(a, b): return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())      # หมุนสั้นที่สุดจากทิศ a ไป b

# ---------- ปีก: เมทริกซ์ในแกนอก (ข้างขวา) ----------
WK = ['wing1', 'wing2', 'wing3', 'pri1', 'pri2', 'pri3', 'pri4', 'sec1', 'sec2', 'sec3']
H = {b[0]: A(*b[2]) for b in R.BONES}; T = {b[0]: A(*b[3]) for b in R.BONES}
REST = {k: R.frame(T[k + '.R'] - H[k + '.R'], R.N0).T for k in WK}
def aimed(arm, pri, sec, nn):      # nn = แนวหน้าปีก (หนึ่งเดียว หรือ 10 อัน)
    d = list(arm) + list(pri) + list(sec); n = nn if len(nn) == 10 else [nn] * 10
    return {k: R.frame(d[i], n[i]) @ REST[k] for i, k in enumerate(WK)}
SW = dict(wing1=-6, wing2=8, wing3=-9, pri1=-12, pri2=-28, pri3=-43, pri4=-57, sec1=-89, sec2=-81, sec3=-70)
def openwing(el, sw=None, tw=None):
    """el/sw/tw = dict หรือเลข: ยกปีก (องศา) · กวาดหน้า(+)/หลัง(-) เพิ่มจากท่ากาง · บิดขอบหน้าลง(+)"""
    g = lambda v, k: v.get(k, 0) if isinstance(v, dict) else (v or 0)
    out = {}
    for k in WK:
        e = g(el, k); a = math.radians(SW[k] + g(sw, k)); t = g(tw, k)
        M = rv((0, -e, 0)) @ rv((-t, 0, 0)); out[k] = R.frame(M @ A(math.cos(a), math.sin(a), 0), M @ A(0, 0, 1)) @ REST[k]
    return out
# หุบ: ศอกชี้หลัง ข้อมือดันหน้าขึ้น ใบปลายซ้อนเป็นมัดยาวแหลมแนบข้าง ปลายเชิดเหนือโคนหาง
FOLD = aimed([(.30, -.90, -.24), (.09, .90, .34), (.0, -1, -.24)],
             [(.015, -1, -.19), (.0, -1, -.23), (-.015, -1, -.27), (-.03, -1, -.31)],
             [(-.06, -1, -.33), (-.035, -1, -.34), (-.005, -1, -.34)], (1, .04, .30))
# โอบหน้า: ปีกห่อมาด้านหน้าเหมือนโล่ ปลายชี้ขึ้น
GATHER = aimed([(.90, .25, .36), (.62, .55, .56), (-.05, .62, .78)],
               [(-.42, .40, .81), (-.30, .34, .89), (-.14, .28, .95), (.04, .22, .97)],
               [(.05, -.20, -.98), (.14, -.10, -.98), (.26, .02, -.96)], [(.5, -.85, 0)] * 10)
def wmix(a, b, k): return {n: slerp(a[n], b[n], k) for n in WK}

# ---------- สถานะ ----------
def state(**kw):
    s = dict(p=A(0, 0, 0), pit=0., roll=0., sp=0., neck=A(0, 0, 0, 0), head=A(0, 0, 0), jaw=4., cr=0., w=FOLD,
             ft=A(0, 0, 0), air=0., rel=A(0, 0, 0), fp=0., tc=0., ta=0.,
             tl=0., st=0., amp=2., ph=0., fan=0.)
    for k, v in kw.items(): assert k in s, k; s[k] = np.asarray(v, float) if k in ('p', 'neck', 'head', 'ft', 'rel') else v
    return s
def mixs(a, b, k):
    if k <= 0: return a
    if k >= 1: return b
    return {n: (wmix(a[n], b[n], k) if n == 'w' else a[n] + (b[n] - a[n]) * k) for n in a}
def smo(x): return x * x * x * (x * (6 * x - 15) + 10)
def track(t, keys):      # keys = [(เวลา, สถานะ)] · เข้าออกนุ่มทุกช่วง
    if t <= keys[0][0]: return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t < t1: x = (t - t0) / (t1 - t0); return mixs(a, b, x * x * (3 - 2 * x))
    return keys[-1][1]
def lagged(t, f, wlag=.075, tlag=.09):      # ปลายปีกและหางตามหลังลำตัว
    s = dict(f(t)); a, b, c = f(t - wlag * .35)['w'], f(t - wlag * .65)['w'], f(t - wlag)['w']
    s['w'] = {n: (s['w'][n] if n == 'wing1' else a[n] if n in ('wing2', 'sec1') else b[n] if n in ('wing3', 'sec2', 'sec3') else c[n]) for n in WK}
    q = f(t - tlag)
    for k in ('tl', 'st', 'fan', 'cr'): s[k] = q[k]
    return s

# ---------- สถานะ → มุมกระดูก ----------
CTR = A(0, -.02, 1.10)      # จุดหมุนกลางตัว
def legik(G, X, rg, sd, m, F, ta, fp, tc, bp):      # bp = องศาที่ขาเอียงตามตัว (0 = ยืนพื้น)
    hip, knee, hock, foot = (rg.H[f'{n}.{sd}'] for n in ('thigh', 'shin', 'tarsus', 'foot'))
    Hh = X['hips'] + G['hips'] @ (hip - rg.H['hips']); t0 = foot - hock; Tg = F - rv((ta + bp, 0, 0)) @ t0
    a, b = np.linalg.norm(knee - hip), np.linalg.norm(hock - knee); u = Tg - Hh; d = np.linalg.norm(u); u = u / d
    lim = (a + b) * .985; d = d if d < lim - .03 else lim - .03 * math.exp(-(d - lim + .03) / .03); d = max(d, abs(b - a) + .02)
    e = hock - hip; e = e / np.linalg.norm(e); pole0 = knee - hip; pole0 = pole0 - e * (pole0 @ e); pole0 /= np.linalg.norm(pole0)
    pw = rv((bp, 0, 0)) @ pole0; v = pw - u * (pw @ u); v /= np.linalg.norm(v); hx = np.cross(u, v); hx0 = np.cross(e, pole0); ca = (a * a + d * d - b * b) / (2 * a * d); ca = min(1, max(-1, ca))
    Kn = Hh + a * (ca * u + math.sqrt(1 - ca * ca) * v); Hk = Hh + u * d
    G[f'thigh.{sd}'] = R.frame(Kn - Hh, hx) @ R.frame(knee - hip, hx0).T      # ยึดแกนบานพับเข่า (ไม่พลิก)
    G[f'shin.{sd}'] = R.frame(Hk - Kn, hx) @ R.frame(hock - knee, hx0).T
    G[f'tarsus.{sd}'] = between(t0, F - Hk)
    G[f'foot.{sd}'] = rv((bp + fp, 0, 0)); G[f'toe.{sd}'] = rv((bp + fp - tc, 0, 0))
TAILN = {c: [f'tail{c}{i}' for i in range(1, 7)] for c in 'AB'}
def pose(rg, s):
    G = {'root': I3}; Gb = rv((s['pit'], s['roll'], 0)); G['hips'] = Gb
    hp = CTR + Gb @ (rg.H['hips'] - CTR) + s['p']; loc = hp - rg.H['hips']; sp = s['sp']
    G['spine1'] = G['hips'] @ rv((sp * .3, 0, 0)); G['spine2'] = G['spine1'] @ rv((sp * .35, 0, 0)); G['chest'] = G['spine2'] @ rv((sp * .35, 0, 0))
    hd = rv((s['head'][0], s['head'][1], s['head'][2]))
    for i, (n, w) in enumerate(zip(('neck1', 'neck2', 'neck3', 'neck4'), (.2, .45, .7, .9))): G[n] = slerp(G['chest'], hd, w) @ rv((s['neck'][i], 0, 0))
    G['head'] = hd; G['jaw'] = hd @ rv((R.B.GAPE - s['jaw'], 0, 0)); G['crest1'] = hd @ rv((-s['cr'], 0, 0)); G['crest2'] = G['crest1'] @ rv((-s['cr'] * .6, 0, 0))
    for k in WK:
        G[k + '.R'] = G['chest'] @ s['w'][k]; G[k + '.L'] = G['chest'] @ MX @ s['w'][k] @ MX
    # ขา
    X = {'hips': hp}
    for sd, m in (('R', 1), ('L', -1)):
        foot = rg.H['foot.' + sd]; ground = foot + s['ft'] * A(m, 1, 1)
        hip = hp + Gb @ (rg.H['thigh.' + sd] - rg.H['hips']); air = hip + Gb @ (foot - rg.H['thigh.' + sd] + s['rel'] * A(m, 1, 1))
        legik(G, X, rg, sd, m, ground + (air - ground) * s['air'], s['ta'], s['fp'], s['tc'], s['pit'] * s['air'])
    # หาง: คลื่นไล่จากโคนไปปลาย
    ph = s['ph']; G['tail'] = G['hips'] @ rv((-s['tl'] * .5 + s['amp'] * .25 * S(ph), 0, s['amp'] * .2 * S(ph + .25)))
    Xr = {}; _, Xf = rg.fk({n: (G[rg.P[n]].T @ G[n] if rg.P[n] else I3) for n in ('root', 'hips', 'tail')}, loc)
    for sd, m in (('R', 1), ('L', -1)):
        for c, off, fy in (('A', 0., 1.), ('B', .13, .45)):
            par = 'tail'; acc = G['tail']; x = Xf['tail'] + G['tail'] @ (rg.H[f'tail{c}1.{sd}'] - rg.H['tail'])
            for i, b in enumerate(TAILN[c]):
                n = f'{b}.{sd}'; q = ph - off - i * .13; k = (.45 + .13 * i)
                acc = acc @ rv((s['amp'] * k * S(q) - s['tl'] * (.16 if i < 3 else .02), 0, m * (s['amp'] * .45 * k * S(q * 1 + .3) + (s['fan'] * fy if i == 0 else s['fan'] * .06))))
                d0 = rg.T[n] - rg.H[n]; g = acc
                if s['st'] > 0:
                    tgt = G['hips'] @ A(m * (.10 if c == 'A' else .17), -.70, -.71 if c == 'A' else -.84)
                    Sg = between(d0, tgt) @ rv((s['amp'] * k * S(q), 0, m * s['amp'] * .4 * k * S(q + .3))); g = slerp(g, Sg, s['st'])
                # ไม่ให้จมพื้น: ดันปลายกระดูกขึ้นแบบนุ่ม
                d = g @ d0; l = np.linalg.norm(d); zmin = min(rg.T[n][2], .16 + .02 * i) + .012; z = x[2] + d[2]
                z2 = zmin + .035 * math.log1p(math.exp(min(60, (z - zmin) / .035)))
                if z2 - z > 1e-5:
                    dz = max(-l * .99, min(l * .99, z2 - x[2])); hz = math.hypot(d[0], d[1]) or 1e-9; hz2 = math.sqrt(l * l - dz * dz)
                    g = between(d, (d[0] * hz2 / hz, d[1] * hz2 / hz, dz)) @ g
                G[n] = g; x = x + g @ d0
    L = {n: G[rg.P[n]].T @ G[n] for n in rg.N if rg.P[n] and n in G}
    return L, loc

# ---------- idle ----------
def idle_s(t):
    u = (t / 3.2) % 1.; b = .5 - .5 * C(2 * u); t = u * 3.2
    yaw = K(t, (0, 0), (.45, 0), (.85, 30), (1.35, 34), (1.75, -20), (2.35, -24), (2.8, 0), (3.2, 0))
    tilt = K(t, (0, 0), (.45, 0), (.85, -9), (1.35, -6), (1.75, 8), (2.35, 6), (2.8, 0), (3.2, 0))
    nod = K(t, (0, 0), (.5, 2), (.9, -5), (1.4, -3), (1.8, 3), (2.4, 0), (3.2, 0))
    w = dict(FOLD)
    for k in WK[:3]: w[k] = rv((0, -1.1 * b, 0)) @ FOLD[k]
    for i, k in enumerate(WK[3:]): w[k] = rv((-.7 * S(2 * u - .1 - .01 * i) * (1 if i < 4 else .5), -.8 * b, 0)) @ FOLD[k]
    return state(p=(0, 0, -.022 * b), sp=1.8 * b, neck=(-2.2 * b, -1.5 * b, 1.5 * b, 2 * b), head=(float(nod) + 1.2 * S(2 * u - .15), float(tilt), float(yaw)), jaw=3 + 3 * ss(2.0, 2.4, t) * (1 - ss(2.5, 2.9, t)), cr=3 * S(u - .1) + 6 * ss(.5, .9, t) * (1 - ss(1.9, 2.5, t)), w=w, amp=3.0, ph=u)
def idle(t): return idle_s(t)

# ---------- fly ----------
FLYSEC = 1.3
def flapw(p, amp=1., mid=8., fold=1.):
    el, sw, tw = {}, {}, {}
    LAG = dict(wing1=0, wing2=.025, wing3=.055, pri1=.11, pri2=.095, pri3=.085, pri4=.075, sec1=.02, sec2=.04, sec3=.055)
    AM = dict(wing1=30, wing2=36, wing3=42, pri1=50, pri2=47, pri3=43, pri4=38, sec1=14, sec2=22, sec3=28)
    for k in WK:
        q = p - LAG[k]; q = q + .035 * S(q)      # กดปีกเร็วกว่ายกนิดหน่อย
        el[k] = mid + amp * AM[k] * C(q)
        up = ((1 - S(p - LAG[k] * .6 - .02)) / 2) ** 2 * fold; dn = ((1 + S(p - LAG[k] * .6)) / 2) ** 2
        sw[k] = dict(wing1=-6, wing2=20, wing3=-24, pri1=-42, pri2=-31, pri3=-20, pri4=-9, sec1=0, sec2=-3, sec3=-8)[k] * up + dict(pri1=5, pri2=3, pri3=1, wing3=4).get(k, 0) * dn
        tw[k] = dict(wing1=5, wing2=8, wing3=12, pri1=18, pri2=16, pri3=14, pri4=12, sec1=4, sec2=6, sec3=8)[k] * S(q + .02) * amp
    return openwing(el, sw, tw)
def fly_s(t):
    p = (t / FLYSEC) % 1.; z = .085 * C(p - .58); pit = -36 + 3.5 * S(p - .12)
    return state(p=(0, .02 * S(p), .12 + z), pit=pit, sp=2.5 * S(p - .2), neck=(-8 - 55 * z, -12 - 25 * z, 4 + 30 * z, 10 + 40 * z), head=(-4 + 2 * S(p - .3), 0, 0), jaw=7 + 2 * S(p), cr=-4 + 4 * S(p - .3),
                 w=flapw(p), air=1., rel=(0, -.40 + .02 * S(p - .2), .38 + .02 * S(p - .3)), fp=-30 + 5 * S(p - .25), tc=52, ta=-45 + 4 * S(p - .3), tl=-4, st=.55, amp=8.5, ph=p, fan=2 + 2 * S(p - .3))
def fly(t): return fly_s(t)

# ---------- spread: ลอยตัว รวบปีกหน้าอก แล้วกางสุด ----------
def vw(el1, el2, sw=0, tw=0):      # ปีกกางยกเป็นตัว V
    el = dict(wing1=el1, wing2=(el1 + el2) / 2, wing3=el2, pri1=el2 + 8, pri2=el2 + 3, pri3=el2 - 3, pri4=el2 - 9, sec1=el1 * .5, sec2=el1 * .75, sec3=el1)
    s_ = dict(wing1=0, wing2=0, wing3=0, pri1=4, pri2=3, pri3=1, pri4=0)
    return openwing(el, {k: sw + s_.get(k, 0) for k in WK}, {k: tw for k in WK})
AIR = dict(air=1., rel=(.01, .03, .07), fp=-22, tc=30, ta=-6)
GATH = state(p=(0, -.06, -.02), pit=-6, sp=-9, neck=(-6, -10, -4, 2), head=(-24, 0, 0), jaw=2, cr=-10, w=GATHER, tl=-6, st=0, amp=5, ph=.45, fan=-6, **AIR)
BURST = state(p=(0, .02, .13), pit=15, sp=10, neck=(10, 8, -6, -10), head=(17, 0, 0), jaw=31, cr=27, w=vw(30, 46, 4, -68), tl=12, st=0, amp=6, ph=.95, fan=21, air=1., rel=(.02, .06, .10), fp=-30, tc=14, ta=-10)
HOLD = state(p=(0, 0, .06), pit=9, sp=6, neck=(6, 5, -3, -6), head=(7, 0, 0), jaw=14, cr=18, w=vw(22, 38, 0, -60), tl=7, st=0, amp=5, ph=1.6, fan=15, **AIR)
OPENING = state(p=(0, -.02, .08), pit=5, sp=1, neck=(2, 0, -6, -5), head=(-2, 0, 0), jaw=14, cr=10, w=vw(52, 72, 34, -40), tl=4, amp=6, ph=.7, fan=8, **AIR)
def spread_k(t):
    if .68 < t < 1.22: k = smo((t - .68) / .54); s = mixs(mixs(GATH, OPENING, k), mixs(OPENING, BURST, k), k)      # โค้งผ่านท่ากลางโดยไม่หยุด
    else: s = track(t, [(0, fly_s(0)), (.60, GATH), (.68, GATH), (1.22, BURST), (1.55, HOLD), (3, HOLD)])
    s = dict(s); s['ph'] = t * .9      # คลื่นหางเดินต่อเนื่อง
    return s
def spread(t):
    s = lagged(t, spread_k); m = ss(1.3, 1.6, t); q = (t - 1.8) / .9
    s['p'] = s['p'] + A(0, 0, .022 * m * S(q + .1)); s['sp'] = s['sp'] + 1.2 * m * S(q); s['neck'] = s['neck'] + A(1, .6, -.6, -1) * (1.2 * m * S(q - .1))
    w = {k: rv((0, -(3.4 if k[0] != 's' else 1.6) * m * S(q - .02 * i), 0)) @ s['w'][k] for i, k in enumerate(WK)}; s['w'] = w; s['cr'] = s['cr'] + 2 * m * S(q - .2)
    return s
ENDS = None
def end():
    global ENDS
    if ENDS is None: ENDS = spread(1.8)
    return ENDS

# ---------- cast: ดึงปีกไปหลัง → ฟาดไปหน้า (ขว้างหอก) → กลับท่ากาง ----------
def cast(t):
    E = end()
    def var(**kw): s = dict(E); s.update({k: (np.asarray(v, float) if k in ('p', 'neck', 'head', 'rel') else v) for k, v in kw.items()}); return s
    PULL = var(p=(0, -.11, .13), pit=20, sp=13, neck=(14, 10, -8, -10), head=(8, 0, 0), jaw=8, cr=26, w=vw(34, 52, -22, -72), tl=4, fan=18, rel=(.02, .06, .11))
    THROW = var(p=(0, .15, .0), pit=-9, sp=-8, neck=(-24, -18, 6, 14), head=(-6, 0, 0), jaw=36, cr=8, w=vw(20, 14, 50, -52), tl=14, fan=10, rel=(.01, -.05, .07))
    FOLLOW = var(p=(0, .12, -.04), pit=-7, sp=-6, neck=(-18, -13, 5, 11), head=(-5, 0, 0), jaw=30, cr=6, w=vw(-6, -14, 54, -24), tl=16, fan=8, rel=(.01, -.02, .07))
    def f(t): return track(t, [(0, E), (.33, PULL), (.66, THROW), (.84, FOLLOW), (1.14, E)])
    s = lagged(t, f, .055, .055); s['ph'] = E['ph'] + smo(min(1, max(0, t / 1.2)))
    return s

# ---------- dive: ลู่ปีก ปักหัวลง ----------
BK, UPV = A(0, -.66, -.75), A(0, -.75, .66)      # แกนลำตัวไปหลัง / ทิศหลังลำตัว (ในแกนอก)
def bl(x, b, u): return A(x, 0, 0) + BK * b + UPV * u
DIVE = state(p=(0, .02, .08), pit=-101, sp=-3, neck=(-2, -4, 0, 2), head=(-49, 0, 0), jaw=12, cr=-14,
             w=aimed([bl(.92, .42, .10), bl(.72, .70, .08), bl(.55, .83, .04)], [bl(.46, .89, .04), bl(.36, .93, .0), bl(.27, .96, -.03), bl(.18, .98, -.06)], [bl(.03, 1, -.04), bl(.10, .99, -.02), bl(.20, .98, 0)], bl(.05, -.25, 1)),
             air=1., rel=(0, -.46, .40), fp=-30, tc=62, ta=-48, tl=0, st=.95, amp=2.5, ph=0, fan=0)
def dive(t):
    E = end()
    UP = dict(E); UP.update(p=A(0, -.04, .16), pit=16., sp=8., head=A(-4, 0, 0), jaw=24., w=vw(38, 60, -8, -8), cr=20.)
    def f(t): return track(t, [(0, E), (.22, UP), (.70, DIVE), (2, DIVE)])
    s = lagged(t, f, .08, .08); m = ss(.45, .75, t); s['ph'] = E['ph'] + 2.2 * t; s['amp'] = s['amp'] + 2.5 * ss(.2, .5, t) * (1 - ss(.5, .9, t))
    w = {k: rv((1.1 * m * S(t * 6.5 - .09 * i), -(1.3 if i > 2 else .5) * m * S(t * 6 - .11 * i), 0)) @ s['w'][k] for i, k in enumerate(WK)}; s['w'] = w
    return s

# ---------- land: เบรก ยื่นขา แตะพื้น ย่อ หุบปีก ----------
def land(t):
    I = idle_s(0)
    BRAKE = state(p=(0, -.05, .58), pit=14, sp=7, neck=(8, 6, -6, -9), head=(-14, 0, 0), jaw=14, cr=16, w=vw(34, 50, 6, -58), air=1., rel=(.02, .06, .12), fp=-18, tc=40, ta=8, tl=8, amp=7, ph=-1.0, fan=20)
    REACH = state(p=(0, -.03, .22), pit=12, sp=6, neck=(7, 5, -5, -8), head=(-16, 0, 0), jaw=12, cr=14, w=vw(-6, -10, 34, -36), air=1., rel=(.02, .08, .06), fp=14, tc=-4, ta=14, tl=12, amp=6, ph=-.7, fan=22)
    TOUCH = state(p=(0, 0, .015), pit=5, sp=1, neck=(1, 1, -2, -3), head=(-9, 0, 0), jaw=9, cr=10, w=vw(30, 44, 10, -4), tl=13, amp=5, ph=-.5, fan=18)
    DOWN = state(p=(0, .01, -.14), pit=-6, sp=-7, neck=(-10, -9, 5, 11), head=(-8, 0, 0), jaw=6, cr=2, w=vw(16, 12, 12, 8), tl=18, amp=4, ph=-.3, fan=14)
    HALF = state(p=(0, 0, -.06), pit=-2, sp=-2, neck=(-4, -3, 2, 4), head=(-2, 0, 0), jaw=4, cr=3, w=wmix(vw(6, -18, -34, 6), FOLD, .45), tl=9, amp=3.5, ph=-.15, fan=7)
    def f(t):
        s = dict(mixs(mixs(DOWN, HALF, k), mixs(HALF, I, k), k) if (k := ss(.76, 1.11, t)) > 0 else track(t, [(0, BRAKE), (.22, REACH), (.50, TOUCH), (.76, DOWN)]))
        if t > .62: k = ss(.62, 1.11, t); s['w'] = wmix(wmix(DOWN['w'], HALF['w'], k), wmix(HALF['w'], I['w'], k), k)      # ปีกเริ่มหุบก่อนตัว ไม่หยุดกลางทาง
        else: s['w'] = track(t, [(0, BRAKE), (.22, REACH), (.44, TOUCH), (.62, DOWN)])['w']
        return s
    s = lagged(t, f, .07, .09); s['ph'] = -1.2 + 1.2 * min(1, t / 1.2) if t < 1.2 else 0.
    x = min(1, max(0, (t - .0) / .57)); s['air'] = 1 - x * x * (3 - 2 * x)      # เท้าลงหาพื้นอย่างนุ่ม แตะที่ .5 วิ
    if t >= .57: s['fp'] = 0.; s['tc'] = 0.
    return s

CLIPS = dict(fly=(FLYSEC, fly, True), dive=(1.0, dive, False), spread=(1.8, spread, False), cast=(1.2, cast, False), land=(1.2, land, False), idle=(3.2, idle, True))
def build(ob):
    global ENDS; ENDS = None; rg = Rig(ob)
    for name, (sec, f, loop) in CLIPS.items(): rg.action(name, sec, lambda t, u, f=f: pose(rg, f(t)), loop)
    bpy.context.scene.render.fps = 30; ob.animation_data.action = bpy.data.actions['idle']
    if bpy.data.actions['idle'].slots: ob.animation_data.action_slot = bpy.data.actions['idle'].slots[0]
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 97; bpy.context.scene.frame_set(1)
if __name__ == '__main__':
    P = HD + '/phoenix.blend'; bpy.ops.wm.open_mainfile(filepath=P); bpy.context.preferences.filepaths.save_version = 0
    build(bpy.data.objects['rig']); bpy.ops.wm.save_as_mainfile(filepath=P, compress=True); print('ok', os.path.getsize(P))
