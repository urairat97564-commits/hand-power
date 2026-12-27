# หมาใหญ่ขนยาวหูตก (โกลเด้น / บอร์เดอร์คอลลี่ / ช็อกโกแลต) มีผ้าพันคอ
from beast import *
m = A
J = dict(hipc=m(0, -.245, .500), mid=m(0, -.05, .495), chest=m(0, .13, .490), neck=m(0, .235, .555), skull=m(0, .335, .735), nose=m(0, .535, .715), jaw=m(0, .385, .690), chin=m(0, .505, .655), ear0=m(.062, .345, .775), ear1=m(.088, .368, .650), tail=[m(0, -.335, .530), m(0, -.43, .505), m(0, -.525, .455), m(0, -.615, .430), m(0, -.705, .455)],
         sho=m(.078, .170, .430), elb=m(.088, .100, .285), wri=m(.084, .135, .115), pawc=m(.084, .142, .036), toe=m(.084, .205, .022), hip=m(.074, -.230, .450), kne=m(.096, -.140, .285), hoc=m(.088, -.290, .150), hpaw=m(.088, -.272, .036), htoe=m(.088, -.205, .022))
def shape(h=.0052):
    S = Shape(h)
    # ลำตัว: อกลึก ท้องคอด สะโพกกลม
    S.ell((0, -.235, .482), (.102, .134, .108), .06); S.ell((0, -.06, .470), (.102, .18, .108), .06); S.ell((0, .105, .458), (.112, .155, .150), .05); S.ell((0, .205, .480), (.080, .085, .120), .05); S.ell((0, .245, .425), (.050, .050, .075), .04)
    S.chain([(0, .20, .53), (0, .275, .625), (0, .325, .700)], [.100, .078, .068], .05)
    # หัว: กะโหลกกว้าง หน้าผากหัก ปากยาวตรง
    S.ell((0, .345, .752), (.068, .082, .062), .03); S.ell((.040, .385, .725), (.034, .052, .042), .025, mir=True); S.ell((.026, .398, .776), (.020, .024, .014), .02, mir=True)
    S.chain([(0, .410, .728), (0, .465, .717), (0, .520, .712)], [.040, .034, .028], .022); S.bone((0, .43, .741), (0, .53, .728), .020, .016, .015); S.ell((.017, .492, .697), (.018, .036, .019), .014, mir=True)
    S.ell((0, .546, .727), (.0195, .0125, .0145), .005)
    S.chain([(0, .385, .672), (0, .450, .660), (0, .505, .655)], [.026, .020, .0165], .012)
    S.bone((0, .43, .682), (0, .555, .676), .022, .020, .005, fl=((0, 0, 1), .38), op='-')      # ปากอ้านิดๆ
    S.ell((.0415, .424, .757), (.013, .012, .011), .012, op='-', mir=True)
    for s in (1, -1): S.chain([(s * .056, .340, .787), (s * .078, .352, .755), (s * .088, .364, .705), (s * .086, .370, .655)], [.018, .030, .035, .020], .012, fl=((1, 0, .2 * s), .38))
    legs(S, J, [.064, .044, .029, .030, .078, .050, .027, .029], (.036, .042, .026), .03)
    S.chain(J['tail'], [.030, .040, .044, .036, .010], .03, fl=((1, 0, 0), .7))
    return S
COATS = [dict(a=(.82, .57, .32), b=(.94, .82, .63), d=(.64, .39, .18), sc=(.70, .06, .07)), dict(a=(.075, .07, .08), b=(.92, .90, .87), d=(.04, .04, .045), collie=1, sc=(.10, .28, .62)), dict(a=(.30, .165, .095), b=(.46, .29, .18), d=(.19, .10, .06), sc=(.12, .42, .24))]
nk0, nk1 = A(0, .205, .560), A(0, .300, .655); nka = (nk1 - nk0) / np.linalg.norm(nk1 - nk0)
def along(P): return (P - nk0) @ nka / np.linalg.norm(nk1 - nk0)
def band(P): t = along(P); fr = ss(.0, .07, P[:, 1] - .235); return t, np.abs(P[:, 0])
def scarf(P, N): t, x = band(P); lo = .50 - 1.55 * np.clip(1 - x / .098, 0, 1) * (P[:, 1] > .24 - .3 * (P[:, 2] - .5)) * (N[:, 1] > -.1); return (t < .74) & (t > lo) & (np.linalg.norm(P * A(1, 0, 0), axis=1) < .13) & (P[:, 2] < .72) & (P[:, 2] > .40)
def fur(P, N, W, B):
    w = lambda *k: sum(W[:, B.index(i)] for i in k); y, z = P[:, 1], P[:, 2]; f = np.ones(len(P)); f *= 1 - .72 * w('head', 'jaw'); er = w('earL', 'earR'); f = mix(f[:, None], np.full((len(P), 1), .62), er)[:, 0]
    back = N[:, 1] < -.1; lg = w('uaL', 'uaR', 'faL', 'faR'); hl = w('thL', 'thR', 'shL', 'shR'); f = np.where((lg > .4) & back, 1.25, f * (1 - .55 * lg)); f = np.where((hl > .5) & back & (z > .2), 1.3, f * (1 - .3 * hl)); f *= .16 + .84 * ss(.055, .16, z); f = f * (1 + .55 * w('tail1', 'tail2', 'tail3') * ss(.5, -.3, N[:, 2])); f *= 1 + .35 * ss(.0, -.7, N[:, 2]) * w('chest', 'spine')
    t, x = band(P); f *= 1 - .9 * scarf(P, N) * 1.; f *= .15 + .85 * ss(.0, .03, np.abs(t - .62) * .13 - .012); mp = (y > .47) * w('head', 'jaw'); f *= 1 - .6 * np.clip(mp, 0, 1); f *= ss(1.0, 1.9, np.linalg.norm((P - A(0, .546, .727)) / A(.0195, .02, .0145), axis=1)); return f * np.where(np.abs(z - .678) < .010, np.where((y > .43) & (w('head', 'jaw') > .5), 0, 1), 1)
def col(C, c):
    P, N, W, B = C['P'], C['N'], C['W'], C['B']; w = lambda *k: sum(W[:, B.index(x)] for x in k); x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; n = fbm(P, 20, 9) - .5; Q = np.stack([x, y, z], 1); n2 = fbm(P * A(1, .35, 1), 46, 19) - .5
    r = mix(np.broadcast_to(A(*c['a']), P.shape), A(*c['d']), np.clip(ss(.1, .9, N[:, 2] + n) * .40 + n2 * .35, 0, 1)); hd = w('head', 'jaw') > .5; er = w('earL', 'earR'); back = N[:, 1] < -.05
    lite = ss(.0, -.6, N[:, 2] + n * .5) * w('pelvis', 'spine', 'chest', 'neck') * .8; lite = np.maximum(lite, w('tail1', 'tail2', 'tail3') * ss(.1, -.7, N[:, 2] + n)); lite = np.maximum(lite, ss(.22, .27, y) * ss(.60, .50, z) * .7); lite = np.maximum(lite, (w('uaL', 'uaR', 'faL', 'faR', 'thL', 'thR', 'shL', 'shR') * back) * .7); lite = np.maximum(lite, ss(.20, .08, z) * .75); mz = ss(.44, .50, y + n * .03) * ss(.76, .70, z)
    if 'collie' in c:
        L = w('neck') * ss(.70, .62, z + n * .05); L = np.maximum(L, ss(.20, .25, y + n * .05) * ss(.66, .56, z)); L = np.maximum(L, ss(.27, .20, z + n * .08)); L = np.maximum(L, ss(.022, .012, x + n * .012 - .03 * (y - .42)) * hd * (y > .36)); L = np.maximum(L, mz * hd); L = np.maximum(L, w('tail3') * ss(.3, .7, w('tail3'))); lite = L
    else: lite = np.maximum(lite, np.maximum(mz * .75, ss(.03, .012, np.hypot(x - .03, (z - .785) * 1.4)) * .45) * hd); r = mix(r, A(*c['d']), er * (.55 - n))
    r = mix(r, A(*c['b']), ss(.25, .85, lite + n2 * .3))
    ins = ss(.0, .5, w('head', 'jaw')) * (y > .425) * ss(.0150, .0105, np.abs(z - .679 - (x > 0) * 0)) * ss(.030, .024, x); lip = hd * (y > .40) * ss(.0165, .0115, np.abs(z - (.679 + .10 * (.44 - y).clip(0)))); r = mix(r, A(.045, .035, .035), lip * .92); r = mix(r, A(.30, .09, .10), ins * (np.abs(N[:, 2]) > .45))
    ns_ = np.linalg.norm((P - A(0, .5465, .727)) / A(.0205, .0165, .0155), axis=1); r = mix(r, A(.030, .026, .030), ss(1.18, 1.0, ns_)); nst = np.hypot((x - .0098) / .0048, (z - .7255) / .0036); r = mix(r, A(.004, .003, .004), ss(1.1, .7, nst) * (y > .545)); r = mix(r, A(.22, .22, .24), .55 * ss(1.0, .5, np.hypot(x / .010, (z - .7355) / .0035)) * (ns_ < 1.05)); r = mix(r, A(.05, .04, .04), ss(.0016, .0006, x) * (y > .53) * (z < .722) * (z > .690))
    e = np.linalg.norm((Q - C['eyes'][0][0]) , axis=1); r = mix(r, r * .42, ss(.0235, .0150, e)); k = (z < .030) & (N[:, 1] > .72) & (np.abs(np.sin(x * 88 + (0 if True else 0))) > .0); toe = (z < .020) & (N[:, 1] > .80); r = np.where(toe[:, None], A(.10, .085, .08), r)
    r = eyes2(C, r, (.235, .115, .048), .0112, .0088, .0096, .0046, tilt=.12)
    t = C['t']; f1 = np.clip((ns(P, 62, 5) - .60) * 9, 0, 1); f2 = np.clip((ns(P, 74, 25) - .64) * 9, 0, 1); cl = np.broadcast_to(A(*c['sc']), P.shape) * (.72 + .5 * fbm(P, 30, 3))[:, None]; cl = mix(cl, A(.95, .88, .70), f1 * .9); cl = mix(cl, A(.14, .42, .20), f2 * .85); r = np.where((t == 100)[:, None], cl, r); r = np.where((t == 101)[:, None], A(*c['sc']) * .42, r); r = np.where((t == 102)[:, None], A(.86, .66, .26), r); tg = np.broadcast_to(A(.86, .36, .38), P.shape) * (.75 + .25 * ss(0, .006, x))[:, None]; return np.where((t == 103)[:, None], tg, r)
def bw(**k): return lambda v: np.tile(A(*[k.get(b, 0.) for b in BN]), (len(v), 1))
def nw(v): t = np.clip(along(v), 0, 1); a = np.zeros((len(v), len(BN))); a[:, 2] = .62 - .45 * t; a[:, 3] = 1 - a[:, 2]; return a
def tongue():
    S = Shape(.0035); S.chain([(0, .445, .672), (0, .505, .674), (0, .546, .668), (0, .562, .650), (0, .566, .628)], [.015, .0165, .017, .016, .010], .004, fl=((0, .25, 1), .30)); v, q = S.mesh(2); o = obj('t', v, q); decim(o, 220); v, f = arr(o); bpy.data.objects.remove(o); return v, f, bw(jaw=1.)(v)
if __name__ == '__main__':
    reset(); V, Q = shape().mesh(2); EY = [seat(V, Q, .0395, .7575, .0160, .0062, yaw=.58)]; X = [patch(V, Q, scarf, .017, 420, nw), patch(V, Q, lambda c, n: (np.abs(along(c) - .70) < .10) & (c[:, 2] < .73) & (c[:, 2] > .5) & (np.abs(c[:, 0]) < .10), .020, 260, nw, .005)]; v, f = sphere((0, .357, .560), (.012, .003, .014), 10, 6); X += [(v, f, nw(v)), tongue()]
    finish('hound', V, Q, J, EY, (7600, 1000), col, COATS, extra=X, fur=fur, stroke=.0030)
