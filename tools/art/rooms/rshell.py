# โครงห้องกลม (บ้านฟาง) ใช้ร่วมของห้อง 2 กับ 10
from rk import *

RR, WH, TOP = 4.25, 2.3, 3.45
def at(t, r):      # ตำแหน่งชิดผนังที่มุม t (จาก -z ไป +x) หันหน้าเข้ากลางห้อง → (x, z, a)
    return (math.sin(t) * r, -math.cos(t) * r, t + math.pi)
def circ(x):
    if abs(x) >= RR + .1: return None
    q = math.sqrt(max(0, (RR + .14) ** 2 - x * x)); return (-q, q)
def domeY(r): return WH + (TOP - WH) * math.sqrt(max(0, 1 - (r / RR) ** 2))

def round_shell(R, wallc, thatch, wood, floor, doorcol, stonec=(.55, .53, .50), windows=(-1.75, 1.75, math.pi), winc=HONEY, curtain=None, straw=True, dome_m=18, domec=None):
    hi = R.hi
    def F(a, y, o):
        th = a / RR; r = RR - o; return (math.sin(th) * r, y, -math.cos(th) * r)
    R.Fw = F
    dh = R.door_hole(0.0); holes = [dict(x=t * RR if t <= math.pi else (t - TAU) * RR, y=1.38, r=.44) for t in windows]
    n = 48 if hi else 20
    seg = lambda a0, a1: [mix(a0, a1, i / max(1, round((a1 - a0) / (TAU * RR) * n))) for i in range(1, max(1, round((a1 - a0) / (TAU * RR) * n)))]
    L = math.pi * RR
    hs = [h for h in holes if abs(h['x']) < L - .5]
    back = [h for h in holes if abs(h['x']) >= L - .5]
    a0, a1 = -L, L
    if back:      # หน้าต่างกลางผนังหลัง: เริ่มวงตรงข้ามประตูคลาดออกไป
        a0 = -L + .9; a1 = L + .9; hs = hs + [dict(back[0], x=L)]
    ys = [.55, 1.0, 1.4, 1.85]
    wall(R, F, a0, -.9, 0, WH + .1, [h for h in hs if h['x'] < -.9], 11, wallc, .25, xs=seg(a0, -.9), ys=ys)
    wall(R, F, -.9, .9, 0, WH + .1, [dh], 11, wallc, .5, xs=seg(-.9, .9), ys=ys)
    wall(R, F, .9, a1, 0, WH + .1, [h for h in hs if h['x'] > .9], 11, wallc, .25, xs=seg(.9, a1), ys=ys)
    for h in hs: R.window(F, h, .25, winc)
    R.exit_door(F, dh, doorcol)
    # ฐานหินรอบห้อง
    k = 46 if hi else 22
    for i in range(k):
        b0, b1 = -L + 2 * L * i / k, -L + 2 * L * (i + 1) / k
        if b1 > -.78 and b0 < .78: continue
        c = (b0 + b1) / 2; h_ = .12 + .035 * ((i * 7) % 3)
        R.blob(F, (c, h_ * .8, .015), ((b1 - b0) * .53, h_, .10), vm(stonec, .82 + .34 * ((i * 5) % 7) / 6), 20, 10, 6, .55)
    # คานวงแหวนกับโครงไม้
    nr = 36 if hi else 14
    R.sweep([(math.sin(i / nr * TAU) * (RR - .06), WH, -math.cos(i / nr * TAU) * (RR - .06)) for i in range(nr + 1)], .2, .18, wood, 8, (0, 1, 0), False)
    for j in range(8):
        t = TAU * (j + .5) / 8
        R.sweep([F(t * RR, 0, .06), F(t * RR, WH * .5, .065), F(t * RR, WH, .08)], .15, .13, wood, 8, (-math.sin(t), 0, math.cos(t)), False, back=False)
        R.cyl(math.sin(t) * (RR - .1), -math.cos(t) * (RR - .1), .09, 0, WH)
        m = 8 if hi else 4
        R.sweep([((RR - .1) * math.cos(i / m * 1.45) * math.sin(t), WH + (TOP - WH - .02) * math.sin(i / m * 1.45) - .05, -(RR - .1) * math.cos(i / m * 1.45) * math.cos(t)) for i in range(m + 1)], .13, .12, wood, 8, (math.cos(t), 0, math.sin(t)), False)
    # โดมฟางด้านใน
    def dome(u, v):
        a = u * TAU; e = v * math.pi / 2; r = RR * math.cos(e) + (.02 if v < .001 else 0); return (math.sin(a) * r, WH + (TOP - WH) * math.sin(e), -math.cos(a) * r)
    R.surf(dome, 40 if hi else 16, 8 if hi else 3, domec or thatch, dome_m, lambda c: (-c[0] * .3, -1, -c[2] * .3), 60, uv=lambda u, v: (u * 26, v * 4.5))
    R.turn(0, TOP - .22, 0, [(1e-4, -.02), (.2, .03), (.3, .15), (.34, .24)], wood, 8, 14)
    if hi and straw:
        for i in range(90):      # ปลายฟางย้อยตามคานวงแหวน
            t = TAU * i / 90; r = RR - .02 - .05 * (i % 3); y = WH + .12
            x, z = math.sin(t) * r, -math.cos(t) * r; tx, tz = math.cos(t), math.sin(t); l = .10 + .08 * ((i * 5) % 4) / 3
            R.quad([(x - tx * .05, y, z - tz * .05), (x + tx * .05, y, z + tz * .05), (x * .985, y - l - .1, z * .985)], (-math.sin(t), 0, math.cos(t)), vm(thatch, 1.15), 18, [(0, 0), (.3, 0), (.15, .3)])
    R.floor_planks(circ, -RR - .08, RR + .08, floor, .3)
    R.disc(0, -.035, 0, RR + .3, vm(floor, .3), 8, 40)
    # ของแข็งผนัง
    for i in range(32):
        t = TAU * (i + .5) / 32; a = t if t <= math.pi else t - TAU
        if abs(a) * RR < .95: continue
        r = RR + .2; R.solid(math.sin(t) * r, -math.cos(t) * r, t, .46, .2, -.1, WH + .3)
    for sg in (-1, 1):
        R.solid(sg * .77, -RR - .12, 0, .2, .24, -.1, WH + .3); R.solid(sg * .77, -RR - .55, 0, .2, .2, -.1, WH + .3)
    R.solid(0, -RR - .68, 0, .7, .15, -.1, WH + .3)
    R.door_pt = [0, -RR + .02, 0.0]; R.spawn = [0, round(-RR + 1.12, 3)]
    R.ceil = [[-2.4, 2.4, -2.4, 2.4, 2.9], [-RR, -2.4, -RR, RR, 2.3], [2.4, RR, -RR, RR, 2.3], [-2.4, 2.4, -RR, -2.4, 2.3], [-2.4, 2.4, 2.4, RR, 2.3]]

def eyes_round():
    o = []
    for y in (.35, 1.0, 1.7, 2.3):
        for r, n in ((0, 1), (1.4, 8), (2.7, 14), (3.6, 20)):
            for i in range(n): a = i / n * TAU + .2; o.append((math.cos(a) * r, y, math.sin(a) * r))
    return o + [(0, 1.2, -4.3), (0, 3.0, 0)]
