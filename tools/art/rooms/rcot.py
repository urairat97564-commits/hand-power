# โครงกระท่อมไม้ซุง 8 x 6.5 (ห้อง 0 กับ 11)
from rk import *
W, D, H = 8.0, 6.5, 3.2

def eyes_rect(W=W, D=D, H=H, extra=()):
    o = []
    for y in (.35, 1.0, 1.7, 2.4, H - .3):
        for i in range(5):
            for j in range(4): o.append((-W / 2 + .7 + (W - 1.4) * i / 4, y, -D / 2 + .7 + (D - 1.4) * j / 3))
    return o + [(0, 1.2, -D / 2 - .2)] + list(extra)

def cottage(R, wallc, beam, floor, doorcol, curtain, winframe, big=True, sides=True):
    holes = dict(B=[dict(x=-1.0, y=1.02, w=1.7, h=1.38, k=.35)], L=[dict(x=-1.9, y=1.1, w=.8, h=1.05, k=.6)], F=[dict(x=-2.45, y=1.1, w=.82, h=1.1, k=.6), dict(x=2.45, y=1.1, w=.82, h=1.1, k=.6)])
    FF = R.rect_shell(W, D, H, wallc, 11, holes, doorcol=doorcol)
    R.window(FF['B'], holes['B'][0], .24, winframe, curtain=curtain, pots=True)
    R.window(FF['L'], holes['L'][0], .24, winframe, curtain=curtain)
    for h in holes['F']: R.window(FF['F'], h, .24, winframe, curtain=curtain, pots=True)
    R.floor_planks(lambda x: (-D / 2, D / 2), -W / 2, W / 2, floor, .28)
    R.plane(-W / 2, W / 2, -D / 2, D / 2, H + .012, vm(floor, 1.12), 8, -1, 1.0)
    R.beams(W, D, H, 4, beam, 'x')
    R.b(lambda a, b, c: (a, b, c), -.11, .11, H - .28, H - .15, -D / 2 - .02, D / 2 + .02, vm(beam, .9), 8, .03)
    R.skirting(FF, (W / 2, D / 2), vm(beam, 1.5))
    # เสาไม้ชิดผนังกับค้ำ
    for side, us in (('B', (-2.45, .42, 3.92, -3.92)), ('L', (-3.17, -.95, 3.17)), ('R', (-3.17, -1.05, 1.75, 3.17)), ('F', (-3.92, -1.28, 1.28, 3.92))):
        R.braces(FF[side], us, H - .1, beam)
        span = W / 2 if side in 'BF' else D / 2
        R.b(FF[side], -span, span, H - .2, H - .08, -.01, .07, beam, 8, .02, ('z-',))
    R.ceil = [[-W / 2, W / 2, -D / 2, D / 2, H - .3]]
    return FF
