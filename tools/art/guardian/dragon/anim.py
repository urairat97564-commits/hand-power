# ท่าของมังกรเพลิง → dragon.blend · python anim.py (ใช้ตัวจาก tools/art/dragon/blend/dragon.blend ไม่แตะกระดูกและตาข่าย)
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/..')
from gkit import *
bpy.ops.wm.open_mainfile(filepath=HERE + '/../../dragon/blend/dragon.blend'); R = Rig(bpy.data.objects['rig']); SP = [f'spine{i:02d}' for i in range(24)]; BS = [-R.H[n][1] for n in SP]
sn = lambda x: math.sin(TAU * x); cs = lambda x: math.cos(TAU * x)
# ลำตัว: f(ระยะจากหัว s 0..4.6) → [เงย, เอียงข้าง, หัน] องศา (ทิศรวม) · ยึดที่ข้อไหล่
def body(L, f, pos): G = [rv(f(s)) for s in BS]; l, loc = spine(R, SP, G, 'spine09', R.H['spine09'] + A(*pos)); L.update(l); L['_n'] = G[0]; return loc
def head(L, look, jaw): L['head'] = L.pop('_n').T @ rv(look); L['jaw'] = rv((-jaw, 0, 0))
# ปีก: up = ยก (องศา) · tw = บิดหน้าปีก · fold 0 กาง..1 หุบ · ben = ปลายปีกงอขึ้น(+)/ลง(-) · fo = ข้อศอกยกเพิ่ม
def wing(L, sd, up, tw, fold, ben, fo, back=0.):
    q = (lambda v: rv(v)) if sd == 'R' else (lambda v: rv(mir(v))); n = lambda k: k + '.' + sd
    L[n('w_hum')] = rv(A(0, 0, 0)) if up is None else q((0, 0, -back - 14 * fold)) @ q((0, -up, 0)) @ q((tw, 0, 0)); L[n('w_fore')] = q((0, -fo, 0)) @ q((tw * .35, 0, 44 * fold))
    for i in range(5):
        sw = (-78, -58, -38, -20, 12)[i] * fold; b = ben * (1, .95, .85, .7, .5)[i]; L[n(f'w_fin{i}_0')] = q((0, 0, sw)) @ q((0, -b * .35, 0))
        for j in (1, 2, 3): L[n(f'w_fin{i}_{j}')] = q((0, -b * (.40, .55, .3)[j - 1], 0)) @ q((0, 0, -3 * fold * j))
# ขา: a = ต้นขาไปหลัง(+) b = พับเข่า c = ข้อเท้า d = อุ้ง e = นิ้วงอ
def leg(L, k, sd, a, b, c, d, e=0, out=0): q = (lambda v: rv(v)) if sd == 'R' else (lambda v: rv(mir(v))); L[f'{k}_up.{sd}'] = q((-a, 0, 0)) @ q((0, -out, 0)); L[f'{k}_low.{sd}'] = q((b, 0, 0)); L[f'{k}_meta.{sd}'] = q((c, 0, 0)); L[f'{k}_foot.{sd}'] = q((d, 0, 0)); L[f'{k}_toe.{sd}'] = q((-e, 0, 0))
def tuck(L, sw=0., k=1.):
    for i, sd in enumerate('RL'): z = sw * (1 if i else .8); leg(L, 'f', sd, 34 * k + z, 26 * k, -30 * k, -24 * k, 26 * k); leg(L, 'h', sd, 62 * k + z * 1.3, 34 * k, -58 * k, -26 * k, 22 * k)
warp = lambda p: p + .055 * sn(p)      # กดปีกแรงและไว ยกปีกนุ่ม
# จังหวะกระพือ p (0 = ปีกบนสุด .5 = ล่างสุด): amp = ช่วง mid = กลาง
def flap(L, p, amp=44, mid=9, fo=17, ben=30, fold=.42, tw=13, asym=0.):
    for sd in 'RL':
        q = p + (asym if sd == 'L' else 0); u = warp(q); v = -sn(u)      # v < 0 = กำลังกดลง
        rise = max(0, sn(u - .04)) ; up_ = max(0, -sn(u - .05)) ; f = fold * up_ ** 1.2; wing(L, sd, mid + amp * cs(u), -tw * rise + tw * .9 * up_, f, ben * (1.0 * sn(u - .10)) - 6, fo * cs(u - .11) - 26 * f)
def wave(s, p, a, k=.30, lag=1.55): return a * ss(1.3, 4.4, s) * sn(p - (s - 1.3) * k) if s > 1.3 else 0.
def fly(t, u):
    L = {}; p = u; bob = .13 * cs(p + .50 + .06) ; pit = 3.2 * sn(p + .06)
    def f(s):
        n = ss(1.25, 0, s); tl = ss(1.5, 4.6, s); return (4 + pit * (1 - n) + n * (10 - 6 * cs(p - .02)) - 10 * n * n * 0 + tl * (6 + 15 * sn(p - s * .27)) , 1.6 * sn(p * 1) * 0, 0)
    loc = body(L, f, (0, .03 * sn(p), bob)); head(L, (-2 + 2.5 * cs(p + .08), 0, 0), 5 + 2 * sn(p)); flap(L, p); tuck(L, 5 * sn(p - .12)); return L, loc
def glide(t, u):
    L = {}; r = 5 * sn(u); 
    def f(s): n = ss(1.25, 0, s); tl = ss(1.5, 4.6, s); return (3 + 5 * n + tl * (3 + 7 * sn(2 * u - s * .22)), r * (1 - .55 * tl) * (1 - .5 * n), 3 * n * sn(u + .1) + tl * 11 * sn(u - s * .12))
    loc = body(L, f, (.05 * sn(u - .1), 0, .035 * sn(2 * u))); head(L, (-1, r * .15, 4 * sn(u + .13)), 4)
    for sd, g in (('R', 1), ('L', -1)): w = sn(2 * u + (.0 if g > 0 else .12)); wing(L, sd, 12 + 2.5 * w + g * r * .5, 2 + 1.5 * w, .03 + .03 * w, 9 + 4 * sn(2 * u - .15) + 2 * sn(6 * u + g), 5 + 2 * w)
    tuck(L, 3 * sn(u)); return L, loc
def upright(p, k=1., hd=0.):      # ลำตัวตั้งขึ้นตอนลอยตัว
    def f(s): n = ss(1.25, 0, s); tl = ss(1.5, 4.6, s); return (k * (34 - 40 * n * n) + 3 * sn(p + .05) * (1 - n) - tl * (10 * k) + tl * 14 * sn(p - s * .25), 0, tl * 9 * sn(p * 1 - s * .12 + .3) * 1 + hd * n)
    return f
def dangle(L, p, k=1.):
    for i, sd in enumerate('RL'): z = 6 * sn(p - .15 - .07 * i); leg(L, 'f', sd, 8 + z, 12, -8 - z, -12, 14); leg(L, 'h', sd, 26 + z, 10, -18 - z, -22, 18, 4)
def hover(t, u): L = {}; p = u; loc = body(L, upright(p), (0, .05 * sn(p + .1), .16 * cs(p + .56))); head(L, (-6 + 3 * cs(p + .1), 0, 0), 6 + 3 * sn(p)); flap(L, p, 40, 14, 18, 32, .34, 20); dangle(L, p); return L, loc
def charge(t, u):      # 1.6 วิ: ดึงคอไปหลัง สูดลม อกพอง อ้าปากกว้าง ปีกกางค้างสั่น
    L = {}; p = t / .8; a = ss(.05, .85, t); b = ss(.70, 1.15, t); tr = b * (1 - ss(1.5, 1.6, t)); g = upright(p)
    def f(s): n = ss(1.25, 0, s); r = np.array(g(s)); r[0] += a * (10 * (1 - n) + 78 * math.sin(math.pi * min(1, n)) * .62 - 14 * n * n); return r
    loc = body(L, f, (0, -.16 * a + .008 * tr * math.sin(t * 95), .16 * cs(p + .56) * (1 - .6 * a) + .05 * a)); head(L, (lerp(-6, 16, a) - 8 * b + .8 * tr * math.sin(t * 80), 0, 0), lerp(6, 14, a) + 30 * b + 1.2 * tr * math.sin(t * 70))
    k = 1 - .62 * a; flap(L, p, 40 * k, 14 + 16 * a, 18 * k, 32 * k + 8 * a, .34 * k, 20 * k); dangle(L, p); 
    for sd in 'RL': z = a * 14; leg(L, 'f', sd, 8 - z, 12 + 14 * a, -8, -12 - 10 * a, 14 - 30 * a, 10 * a)
    return L, loc
def breath(t, u):      # วน: คอยืดไปหน้า พ่นไฟ หัวส่ายช้าๆ ตัวถูกแรงไฟดันสั่น
    L = {}; p = 2 * u; g = upright(p, .82); sh = .7 * sn(12 * u) + .4 * sn(19 * u)
    def f(s): n = ss(1.25, 0, s); r = np.array(g(s)); r[0] += -16 * n * math.sin(math.pi * min(1, n * .9)) + sh * n * .6; r[2] += 9 * n * sn(u); return r
    loc = body(L, f, (0, -.03 + .012 * sn(12 * u), .12 * cs(p + .56))); head(L, (-13 + 2 * sn(2 * u) + sh, 3 * sn(u + .1), 13 * sn(u + .06)), 41 + 2.2 * sn(12 * u)); flap(L, p, 34, 16, 16, 28, .30, 20); dangle(L, p); return L, loc
def claw(t, u):      # 1.4 วิ: เงื้อขาหน้าขวาสูง ตัวบิด → ฟาดลงเฉียง → คืนท่า
    L = {}; p = t / .7; a = ss(.05, .48, t) * (1 - ss(.50, .68, t)); b = ss(.50, .66, t) * (1 - ss(.92, 1.38, t)); g = upright(p, 1)
    def f(s): n = ss(1.25, 0, s); tl = ss(1.5, 4.6, s); r = np.array(g(s)); r += A(10 * a - 34 * b * (1 - .4 * tl), (12 * a - 16 * b) * (1 - tl), (-16 * a + 22 * b) * (1 - tl) + tl * (22 * K(t - s * .05, (0, 0), (.4, 1), (.7, -1.2), (1.1, 0)))); r[0] += n * 14 * b; return r
    loc = body(L, f, (0, .10 * b - .10 * a, .14 * cs(p + .56) + .16 * a - .30 * b)); head(L, (-8 + 6 * a - 12 * b, 0, 8 * a - 10 * b), 6 + 26 * ss(.35, .55, t) * (1 - ss(.9, 1.2, t))); flap(L, p, 40, 16 + 14 * a - 6 * b, 18, 32, .30, 20); dangle(L, p)
    fa = lambda k, w: lerp(8, 0, 0) - 82 * a * w + 40 * b * w; leg(L, 'f', 'R', fa(0, 1), 12 - 26 * a - 10 * b, -8 + 14 * a, -12 + 40 * a - 14 * b, 14 - 40 * a + 16 * b, 30 * a - 10 * b); leg(L, 'f', 'L', fa(0, .35), 12 + 30 * a, -8, -12, 14 - 14 * a, 6 * a); return L, loc
def dive(t, u):      # 1.2 วิ: พับปีกแนบ พุ่งหัวลง แล้วค้างลู่ลมไว้
    L = {}; a = ss(0, .55, t); r = ss(.5, .7, t); fl = lambda f, o=0: r * math.sin(t * f + o)
    def f(s): n = ss(1.25, 0, s); tl = ss(1.5, 4.6, s); return (lerp(5, -58, a) + 26 * math.sin(math.pi * ss(0, .5, t)) * n * (1 - a) - 6 * a * n + tl * (10 * a + 3 * fl(17, -s * 2.2)), fl(9) * 1.2, tl * 2.5 * fl(13, -s * 2))
    loc = body(L, f, (0, 0, .10 * math.sin(math.pi * ss(0, .4, t)))); head(L, (lerp(-2, -56, a), 0, 0), 5 + 14 * ss(.6, .9, t)); x = K(t, (0, 46), (.22, 56), (.62, 16), (1.2, 14))
    for i, sd in enumerate('RL'): wing(L, sd, float(x) + 1.0 * fl(21, i), -4 * a, .86 * ss(.18, .62, t), lerp(-6, 4, a) + 3.0 * fl(27, i * 2), 12 * (1 - a) - 10 * a, 34 * a)
    tuck(L, 10 * a + 2 * fl(15)); return L, loc
CL = dict(fly=(1.2, fly, True), glide=(4., glide, True), hover=(1.0, hover, True), charge=(1.6, charge, False), breath=(2., breath, True), claw=(1.4, claw, False), dive=(1.2, dive, False))
if __name__ == '__main__':
    for k, (d, f, lp) in CL.items(): R.action(k, d, f, lp)
    R.ob.animation_data.action = bpy.data.actions['fly']; bpy.context.scene.render.fps = 30; bpy.context.scene.frame_end = 37; bpy.ops.wm.save_as_mainfile(filepath=HERE + '/dragon.blend', compress=True); print('ok', os.path.getsize(HERE + '/dragon.blend'))
