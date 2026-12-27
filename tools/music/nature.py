# เสียงธรรมชาติสังเคราะห์: ลม/ใบไม้ · ลำธาร (โมเดลฟองอากาศ) · จิ้งหรีด = ลูปไร้รอยต่อ | นก กบ นกฮูก ระฆัง · ฝีเท้า · เสียงเมนู = ชุดคลิปสั้น
from syn import *
import sys, json
R = np.random.default_rng(77)
def pnoise(n, shape, seed): r = np.random.default_rng(seed); f = np.fft.rfftfreq(n, 1 / SR); X = (r.normal(size=len(f)) + 1j * r.normal(size=len(f))) * shape(np.maximum(f, 1)); x = np.fft.irfft(X, n); return x / np.sqrt((x ** 2).mean())      # เสียงซ่าที่วนรอบพอดี
def band(lo, hi, s=2): return lambda f: 1 / np.sqrt(1 + (lo / f) ** (4 * s)) / np.sqrt(1 + (f / hi) ** (4 * s))
def per(n, cyc, seed, lo=0, p=1.0): r = np.random.default_rng(seed); t = np.arange(n) / n * 2 * np.pi; e = sum(np.sin(c * t + r.random() * 6.28) / (1 + .25 * i) for i, c in enumerate(cyc)); e = (e - e.min()) / (e.max() - e.min()); return lo + (1 - lo) * e ** p
def wind():
    n = 16 * SR; o = np.zeros((n, 2)); g = per(n, (1, 2, 3, 5, 7), 5, .18, 1.5); g2 = np.roll(g, int(.35 * SR))
    for c in range(2):
        a = pnoise(n, lambda f: band(110, 420, 1)(f) * f ** -.35, 10 + c) * g * .8 + pnoise(n, lambda f: band(420, 1000, 1.5)(f) * f ** -.2, 20 + c) * g ** 1.6 * .38 + pnoise(n, band(950, 1250, 2), 30 + c) * per(n, (2, 3, 7, 9), 8, 0, 3) * g * .07
        fl = np.abs(pnoise(n, band(3, 14, 1), 40 + c)); lv = pnoise(n, lambda f: band(2300, 8500, 1)(f) * f ** -.25, 50 + c) * (.35 + .65 * np.minimum(1.6, fl)) * g2 ** 1.8 * .36; o[:, c] = a + lv
    return o
def river():
    n = 12 * SR; o = np.zeros((n, 2)); r = np.random.default_rng(6); m = 15000
    for i in range(m):
        big = r.random() < .05; f = np.exp(r.normal(np.log(330 if big else 950), .28 if big else .52)); f = min(f, 6000); rad = 3 / f; d = (.13 / rad + .0072 * rad ** -1.5) * (.45 if big else .8); L = int(min(.22, 6 / d) * SR); t = np.arange(L) / SR; a = r.random() ** 3 * (1.3 if big else 1) * (900 / f) ** .55; z = a * np.sin(2 * np.pi * f * t * (1 + (.09 if big else .05) * r.random() * d * t / 2) + r.random() * 6) * np.exp(-d * t) * (1 - np.exp(-t * 2500)); p = r.random(); s = r.integers(n); ix = (s + np.arange(L)) % n; o[ix, 0] += z * np.cos(p * np.pi / 2); o[ix, 1] += z * np.sin(p * np.pi / 2)
    o /= np.sqrt((o ** 2).mean()); w = per(n, (2, 3, 5, 8), 3, .7)
    for c in range(2): o[:, c] = o[:, c] * w + pnoise(n, lambda f: band(260, 1500, 1)(f) * f ** -.5, 60 + c) * .42 + pnoise(n, lambda f: band(2200, 7000, 1)(f) * f ** -.3, 62 + c) * .10
    return o
def cricket():
    T_ = 12; n = T_ * SR; o = np.zeros((n, 2)); r = np.random.default_rng(12); specs = [(4350, 30, 4, .55, -.6, 0), (4720, 26, 3, .42, .55, .1), (4180, 34, 3, .34, .1, .4), (4960, 28, 4, .22, -.2, .5), (4530, 32, 3, .2, .85, .5), (5200, 24, 5, .13, -.9, .6)]
    for f, cyc, np_, a, p, far in specs:
        for k in range(cyc):
            if r.random() < .12: continue
            t0 = (k + r.normal() * .05) / cyc * T_
            for j in range(np_):
                L = int(.017 * SR); t = np.arange(L) / SR; z = np.sin(2 * np.pi * f * (1 - .012 * t / .017) * t) * np.sin(np.pi * t / .017) ** 1.3 * a * (.7 + .3 * j / np_) * (1 + r.normal() * .08); z += .12 * np.sin(4 * np.pi * f * t) * np.sin(np.pi * t / .017) * a; s = int((t0 + j * .0235) * SR); ix = (s + np.arange(L)) % n; q = (p + 1) * np.pi / 4; o[ix, 0] += z * np.cos(q); o[ix, 1] += z * np.sin(q)
    for c in range(2):      # ฝูงไกลๆ ซ้อนเป็นม่านเสียง
        am = .55 + .45 * np.sin(2 * np.pi * 38 * T_ * np.arange(n) / n + c); o[:, c] += pnoise(n, band(4050, 4500, 5), 70 + c) * am * .028 + pnoise(n, band(6300, 7300, 4), 72 + c) * (.5 + .5 * np.sin(2 * np.pi * 17 * T_ * np.arange(n) / n)) * .016
    ir = forest(.5); w = np.stack([np.fft.irfft(np.fft.rfft(o[:, c]) * np.fft.rfft(ir[:, c], n), n) for c in range(2)], 1); return o + w * .5
def forest(rt=.9, seed=4): r = np.random.default_rng(seed); n = int(rt * 1.4 * SR); t = np.arange(n) / SR; h = np.stack([sosfilt(butter(1, [300, 5200], 'band', fs=SR, output='sos'), r.normal(size=n) * (r.random(n) < .02 + .2 * np.minimum(1, t / .2))) * 10 ** (-3 * t / rt) * np.minimum(1, t / .03) for _ in range(2)], 1); return h / np.sqrt((h ** 2).sum() / 2)
def tone(pts, dur, vol=1, harm=(1, .12, .03), at=.008, rl=.03, vib=0, vf=30, br=0, seed=0):      # เสียงนกหนึ่งพยางค์: เส้นความถี่ + ซองเสียง
    n = int(dur * SR); t = np.arange(n) / SR; q = np.linspace(0, 1, len(pts)); f = np.exp(np.interp(t / dur, q, np.log(pts))); k = int(.012 * SR); f = np.convolve(np.pad(f, k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid'); f = f * (1 + vib * np.sin(2 * np.pi * vf * t)); ph = 2 * np.pi * np.cumsum(f) / SR; z = sum(a * np.sin(ph * (i + 1)) for i, a in enumerate(harm)); e = np.minimum(1, t / at) * np.minimum(1, (dur - t) / rl); e = e ** 1.4
    if br: z = z * (1 - br) + br * sosfilt(butter(2, [pts[0] * .7, min(20000, pts[0] * 2.2)], 'band', fs=SR, output='sos'), np.random.default_rng(seed).normal(size=n)) * 2
    return z * e * vol
def seq(L):      # [(เวลา, พยางค์)] → คลิป
    n = max(int(a * SR) + len(z) for a, z in L); o = np.zeros(n); [o.__setitem__(slice(int(a * SR), int(a * SR) + len(z)), o[int(a * SR):int(a * SR) + len(z)] + z) for a, z in L]; return o
def fauna():
    r = np.random.default_rng(21); C = []
    def add(name, z, wet=.35, rt=1.1): m = st(z) if z.ndim == 1 else z; ir = forest(rt); n = len(m) + len(ir); w = np.stack([fftconvolve(m[:, c], ir[:, c], 'full') for c in range(2)], 1); y = np.pad(m, ((0, len(w) - len(m)), (0, 0))) + w * wet; y /= abs(y).max(); C.append((name, y))
    L, t = [], 0      # 1 โรบิน: ผิวปากใสๆ เป็นประโยค
    for i in range(8): b = r.uniform(2300, 3700); d = r.uniform(.09, .2); u = r.choice([1.25, .78, 1.12, .9]); L.append((t, tone([b, b * u, b * u * r.uniform(.9, 1.1)], d, r.uniform(.6, 1), vib=.012, vf=r.uniform(22, 38)))); t += d + r.uniform(.03, .11)
    add('robin', seq(L)); L, t = [], 0      # 2 ชาฟฟินช์: ไล่ลงเร็วขึ้น จบสะบัด
    for i in range(9): f = 4600 * .925 ** i; d = .1 - .005 * i; L.append((t, tone([f * 1.12, f, f * .84], d * .8, .55 + .05 * i))); t += d * 1.12
    L += [(t + .02, tone([2300, 3400, 2100], .14, 1)), (t + .17, tone([3900, 2900, 3300], .12, .8))]; add('finch', seq(L)); L = []      # 3 นกติ๊ดใหญ่: ที-เชอร์ สลับสองเสียง
    for i in range(5): L += [(i * .29, tone([4300, 4180], .09, .9)), (i * .29 + .12, tone([3350, 3250], .13, 1))]
    add('tit', seq(L)); add('bee', seq([(0, tone([3850, 3780], .36, .9, rl=.06)), (.44, tone([3260, 3200], .42, 1, rl=.09))])); L, t = [], 0      # 5 วาร์เบลอร์: รัวไล่ขึ้น
    for i in range(16): f = 2900 * 1.028 ** i; L.append((t, tone([f * 1.18, f * .92], .042, .35 + .04 * i, rl=.012))); t += .062 - .0012 * i
    add('warble', seq(L)); add('cuckoo', seq([(i * 1.25 + o, tone([f, f * .985], d, 1, harm=(1, .16, .05), at=.03, rl=.1, br=.05, seed=i)) for i in range(2) for o, f, d in ((0, 668, .24), (.36, 545, .36))]), .6, 1.6)
    add('dove', seq([(o, tone([f * .94, f, f * .92], d, v, harm=(1, .22, .05), at=.06, rl=.12, br=.1, vib=.012, vf=17, seed=int(o * 9))) for o, f, d, v in ((0, 455, .28, .6), (.34, 505, .62, 1), (1.05, 470, .34, .8), (1.55, 445, .3, .6), (1.92, 440, .3, .55))]), .4)
    k = np.arange(int(.05 * SR)) / SR; add('peck', seq([(sum(.062 - .0014 * j for j in range(i)), (np.sin(2 * np.pi * 1150 * k) * .7 + np.sin(2 * np.pi * 1720 * k) * .4 + np.sin(2 * np.pi * 640 * k) * .6) * np.exp(-k * 150) * (.45 + .55 * np.sin(np.pi * (i + 1.5) / 17))) for i in range(15)]), .7, 1.5); L, t = [], 0      # นกนางแอ่น จ้อกแจ้ก
    for i in range(18): f = r.uniform(3200, 6200); d = r.uniform(.025, .07); L.append((t, tone([f, f * r.uniform(.7, 1.35)], d, r.uniform(.35, 1), rl=.015))); t += d + r.uniform(.012, .06)
    add('swallow', seq(L)); add('owl', seq([(o, tone([f * .96, f, f * .97, f * .9], d, v, harm=(1, .2, .06), at=.05, rl=.14, br=.08, vib=.006, vf=6, seed=int(o * 7))) for o, f, d, v in ((0, 372, .34, .75), (.62, 384, .2, .65), (.9, 384, .2, .7), (1.24, 392, .72, 1))]), .8, 2.2)
    def croak(f, rate, d, v, dep=.9, seed=0): n = int(d * SR); t = np.arange(n) / SR; ph = (t * rate) % 1; e = np.exp(-ph * 5.5) * np.minimum(1, ph / .06); s = sum(a * np.sin(2 * np.pi * f * h * t * (1 + .05 * np.sin(np.pi * t / d)) + h) for h, a in ((1, 1), (1.5, .35), (2, .55), (3, .3), (4, .12))); return s * (1 - dep + dep * e) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .5 * v
    add('frogA', seq([(0, croak(980, 46, .24, .9)), (.36, croak(1040, 48, .28, 1)), (.76, croak(960, 45, .26, .8))]), .3, .7); add('frogB', seq([(0, croak(310, 27, .34, 1)), (.42, croak(355, 31, .22, .8))]), .3, .7)
    n = int(3.1 * SR); add('howl', seq([(0, tone([330, 470, 590, 612, 600, 560, 455, 380], 2.9, 1, harm=(1, .42, .2, .08), at=.3, rl=.7, vib=.008, vf=5.2, br=.03))]), 1.6, 3.2)
    sc = Score(60, 2, 4, tail=5); sc.add('cbell', tune=False).note(0, 7, P('E4'), 96); b = sc.tr[0].render(901); add('bell', eq(b[:int(6 * SR)] * (np.minimum(1, (6 - np.arange(int(6 * SR)) / SR) / 1.5) ** 1.5)[:, None], [('lp', 2600), ('hp', 160)]), .9, 2.4)
    return C
def steps():
    r = np.random.default_rng(31); C = []; bp = lambda z, a, b, o=2: sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), z)
    for i in range(5):      # หญ้า: ใบเสียดสี ส้นแล้วปลายเท้า
        n = int(.3 * SR); t = np.arange(n) / SR; e = np.exp(-((t - .035) / .022) ** 2) * .8 + np.exp(-((t - .125 - r.random() * .02) / .035) ** 2) * .6; g = np.abs(bp(r.normal(size=n), 20, 160, 1)); g = .3 + g / g.std() * .5; z = bp(r.normal(size=n), 1500, 6800, 1) * e * g * .5 + bp(r.normal(size=n), 90, 330) * np.exp(-((t - .03) / .02) ** 2) * 1.1; C.append(('g', z))
    for i in range(5):      # ทางหิน: ส้นกระทบ + กรวดเล็ก
        n = int(.24 * SR); t = np.arange(n) / SR; f = r.uniform(150, 190); z = np.sin(2 * np.pi * f * t * (1 - t)) * np.exp(-t * 42) * .8 + bp(r.normal(size=n), 900, 3600) * np.exp(-t * 110) * .7 + np.roll(bp(r.normal(size=n), 700, 2800) * np.exp(-t * 90) * .35, int(.085 * SR)) * (t > .085); d = np.zeros(n)
        for _ in range(9): s = r.integers(int(.01 * SR), int(.17 * SR)); L = 160; d[s:s + L] += r.normal(size=L) * np.exp(-np.arange(L) / 34) * r.random() * .5
        C.append(('s', z + bp(d, 1500, 7500) * .8))
    for i in range(5):      # น้ำ: จ๋อม + ฟอง
        n = int(.5 * SR); t = np.arange(n) / SR; z = bp(r.normal(size=n), 500, 4200, 1) * (np.exp(-((t - .05) / .035) ** 2) + .35 * np.exp(-((t - .2) / .09) ** 2)) * .55
        for _ in range(26): f = np.exp(r.normal(np.log(800), .45)); s = int((.03 + r.random() ** 1.5 * .33) * SR); L = int(.05 * SR); q = np.arange(L) / SR; z[s:s + L] += (np.sin(2 * np.pi * f * q * (1 + 4 * q)) * np.exp(-q * f * .075) * r.random() * .5)[:max(0, n - s)]
        C.append(('w', z))
    for i in range(5):      # หิมะ/น้ำแข็ง: กรอบแกรบ
        n = int(.32 * SR); t = np.arange(n) / SR; d = np.zeros(n)
        for _ in range(130): s = int(np.clip(r.normal(.085, .042), .005, .27) * SR); L = 90; d[s:s + L] += r.normal(size=L) * np.exp(-np.arange(L) / 16) * r.random() ** 2
        C.append(('i', bp(d, 1100, 8200, 1) * 1.6 + bp(r.normal(size=n), 160, 420) * np.exp(-((t - .05) / .03) ** 2) * .5))
    return [(k, st(z / abs(z).max())) for k, z in C]
def estep():      # ฝีเท้าบนรอยพลังแต่ละธาตุ: a เถ้าไฟ · c หญ้าน้ำแข็ง · p แอ่งน้ำ · k ตอหญ้าที่ลมตัด · e ดินแตก · z พื้นอัดไฟฟ้า · q หญ้าพลังงาน
    r = np.random.default_rng(57); C = []; bp = lambda z, a, b, o=2: sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), z); ax = lambda d: np.arange(int(d * SR)) / SR; g = lambda t, m, w: np.exp(-((t - m) / w) ** 2)
    def grains(n, k, m, w, L, dec, p=2, hi=.29):      # เม็ดเสียงแตกกรอบ
        d = np.zeros(n + L)
        for _ in range(k): s = int(np.clip(r.normal(m, w), .004, hi) * SR); d[s:s + L] += r.normal(size=L) * np.exp(-np.arange(L) / dec) * r.random() ** p
        return d[:n]
    for i in range(5):      # ไฟ: ถ่านกรอบ + เถ้านุ่ม + ประกายปะทุ
        t = ax(.42); n = len(t); z = bp(grains(n, 46, .09, .05, 420, 70, 2, .32), 420, 3200, 1) * 1.5 + bp(r.normal(size=n), 110, 460) * g(t, .05, .035) * .9 + bp(r.normal(size=n), 2400, 9000, 1) * g(t, .12, .06) * .16
        for _ in range(4): s = int(r.uniform(.12, .36) * SR); L = 260; z[s:s + L] += (r.normal(size=L) * np.exp(-np.arange(L) / 22) * r.uniform(.25, .7))[:max(0, n - s)]
        C.append(('a', z))
    for i in range(5):      # น้ำแข็ง: ใบหญ้าแข็งหักเป็นแก้ว
        t = ax(.45); n = len(t); z = bp(grains(n, 95, .08, .045, 90, 15, 2), 1800, 11000, 1) * 1.2 + bp(r.normal(size=n), 180, 480) * g(t, .05, .03) * .4
        for _ in range(9): s = int(np.clip(r.normal(.10, .06), .01, .3) * SR); f = np.exp(r.normal(np.log(4200), .28)); q = np.arange(n - s) / SR; z[s:] += (np.sin(2 * np.pi * f * q) + .5 * np.sin(2 * np.pi * f * 1.52 * q)) * np.exp(-q * r.uniform(38, 80)) * r.random() ** 1.5 * .42
        C.append(('c', z))
    for i in range(5):      # น้ำ: ย่ำพื้นแฉะ ดูดเท้าขึ้น
        t = ax(.52); n = len(t); z = bp(r.normal(size=n), 350, 2600, 1) * (g(t, .05, .03) + .5 * g(t, .21, .05)) * .55 + bp(r.normal(size=n), 2500, 8000, 1) * g(t, .07, .03) * .2
        for _ in range(16): f = np.exp(r.normal(np.log(520), .4)); s = int((.03 + r.random() ** 1.3 * .3) * SR); q = np.arange(min(int(.07 * SR), n - s)) / SR; z[s:s + len(q)] += np.sin(2 * np.pi * f * q * (1 + 6 * q)) * np.exp(-q * f * .06) * r.random() * .55
        C.append(('p', z))
    for i in range(5):      # ลม: ตอหญ้าสั้นแห้ง ครูดเบาๆ กับลมวูบ
        t = ax(.36); n = len(t); z = bp(grains(n, 60, .07, .04, 130, 26, 2), 2400, 9500, 1) * 1.1 + bp(r.normal(size=n), 900, 2600, 1) * g(t, .12, .05) * .30 + bp(r.normal(size=n), 100, 300) * g(t, .035, .02) * .9; C.append(('k', z))
    for i in range(5):      # ดิน: กรวดร่วนถล่ม
        t = ax(.46); n = len(t); z = bp(grains(n, 60, .13, .08, 900, 130, 2.5, .36), 260, 2400, 1) * 1.7 + bp(r.normal(size=n), 60, 210) * g(t, .04, .03) * 1.6 + bp(grains(n, 40, .2, .08, 200, 40, 2, .4), 1500, 5500, 1) * .6; C.append(('e', z))
    for i in range(5):      # สายฟ้า: ถ่านกรอบ + ไฟฟ้าสถิตเปรี๊ยะ
        t = ax(.40); n = len(t); z = bp(grains(n, 34, .07, .04, 300, 55), 500, 3000, 1) * 1.1; b = np.sign(np.sin(2 * np.pi * r.uniform(95, 140) * t + 3 * np.cumsum(r.normal(size=n)) / np.sqrt(SR) * 4)); w = bp(b * r.normal(1, .5, n), 1600, 9000, 1); e = np.zeros(n)
        for _ in range(5): s = r.uniform(.04, .30); e += np.exp(-np.maximum(0, t - s) * r.uniform(60, 130)) * (t > s) * r.uniform(.4, 1)
        C.append(('z', z + w * e * .55))
    for i in range(5):      # พลังงาน: หญ้านุ่ม + ระฆังแก้วไล่เสียง
        t = ax(.62); n = len(t); z = bp(r.normal(size=n), 1500, 6000, 1) * (g(t, .035, .025) + .6 * g(t, .13, .035)) * .22 + bp(r.normal(size=n), 90, 300) * g(t, .03, .02) * .5; f = 880 * 2 ** ([0, 2, 4, 7, 9][i] / 12)
        for h, a, d in ((1, .30, 9), (2.0, .16, 13), (2.99, .09, 18), (4.2, .05, 26)): z += np.sin(2 * np.pi * f * h * t) * a * np.exp(-t * d) * np.minimum(1, t / .012)
        C.append(('q', z * np.minimum(1, (.62 - t) / .1)))
    return [(k, st(z / abs(z).max())) for k, z in C]
def ui():
    C = []
    def cl(name, f, d, v=1.0):
        sc = Score(120, 2, 4, tail=3, seed=5); sc.tr = []; x = Bus(sc); f(sc, x); y = sum((t.render(910 + i) * 10 ** (t.lv / 20) for i, t in enumerate(sc.tr)), np.zeros_like(x.y)) + x.y; ir = hall(1.3, .008); y = y + .3 * np.stack([fftconvolve(y[:, c], ir[:, c])[:len(y)] for c in range(2)], 1); n = int(d * SR); y = y[:n] * (np.minimum(1, (n - np.arange(n)) / (n * .4)) ** 1.5)[:, None]; C.append((name, y / abs(y).max() * v))
    k = lambda sc, i, lv, L, v=90: [sc.add(i, lv=lv, tune=False).note(b, 2, P(p), v) for b, p in L]
    cl('hover', lambda s, x: k(s, 'cel', -8, [(0, 'A6')], 60), .35, .5); cl('click', lambda s, x: (k(s, 'cel', 0, [(0, 'D6'), (.12, 'A6')]), k(s, 'harp', 2, [(0, 'D5')], 80)), .7, .9); cl('back', lambda s, x: (k(s, 'cel', 0, [(0, 'A6'), (.12, 'D6')], 74), k(s, 'harp', 0, [(.12, 'D5')], 70)), .7, .75)
    cl('open', lambda s, x: (k(s, 'harp', 0, [(i * .07, p) for i, p in enumerate(('D5', 'F#5', 'A5', 'D6', 'E6', 'A6'))], 76), k(s, 'cel', -4, [(.42, 'F#6'), (.5, 'A6')], 70), x.at(0, tree(.7, n=12, vol=.02, up=True))), 1.4, .8)
    cl('start', lambda s, x: (k(s, 'harp', 0, [(i * .055, p) for i, p in enumerate(('D4', 'F#4', 'A4', 'D5', 'E5', 'F#5', 'A5', 'D6', 'E6', 'F#6', 'A6', 'D7'))], 88), k(s, 'glock', -5, [(.66, 'D6'), (.8, 'F#6'), (.95, 'A6')], 74), k(s, 'choir', 4, [(.1, 'D4'), (.1, 'A4'), (.1, 'D5'), (.1, 'F#5')], 76), x.at(.1, tree(1.2, n=20, vol=.03, up=True)).at(.6, drum(50, 1.2, .25))), 3.0, 1)
    cl('gem', lambda s, x: k(s, 'glock', 0, [(0, 'E6'), (.09, 'B6')], 64), .8, .7); cl('page', lambda s, x: x.at(0, rise(.28, .5, 900, 5200, seed=3)) and k(s, 'cel', -8, [(.2, 'E6')], 60), .6, .6)
    return C
def sprite(C, f, lv=None, gap=.05):      # ต่อคลิปเป็นไฟล์เดียว + ตารางเวลา
    o, T, t = [], {}, 0.0
    for k, z in C: T.setdefault(k, []).append([round(t, 3), round(len(z) / SR, 3)]); o += [z, np.zeros((int(gap * SR), 2))]; t = round(sum(len(q) for q in o) / SR, 6)
    y = np.concatenate(o); y = y / abs(y).max() * .89; wavfile.write(f, SR, (y * 32767).astype(np.int16)); return T, len(y) / SR
if __name__ == '__main__':
    w = sys.argv[1]
    if w in ('wind', 'river', 'cricket'): y = globals()[w](); y *= 10 ** ((-23 - loud(y)) / 20); m = abs(y).max(); y = y if m < .9 else limit(np.concatenate([y, y]))[len(y):]; wavfile.write(w + '.wav', SR, (y * 32767).astype(np.int16)); print(w, len(y) / SR, 'peak', round(20 * np.log10(abs(y).max()), 1), bands(y), 'seam', round(float(abs(y[0] - y[-1]).max()), 4), 'typ', round(float(abs(np.diff(y[:9600], axis=0)).mean()), 4)); look(y, w + '.png', hmax=16000)
    else: T, d = sprite(globals()[w](), w + '.wav'); print(w, round(d, 2), json.dumps(T).replace(' ', '')); json.dump(T, open(w + '.json', 'w')); _, y = wavfile.read(w + '.wav'); look(y / 32768, w + '.png', hmax=16000)
