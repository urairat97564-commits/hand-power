# ราชาเวท: C ไมเนอร์ จังหวะสาม (12/8) ออร์แกนโบสถ์ + คณะประสานเสียง + วงเต็ม
from syn import *
sc = Score(126, 36, 4, tail=6, seed=51); low = lambda c, m: next(p for p in range(m, m + 12) if p % 12 == c.bass); T3 = 1 / 3
pI = prog('Cm | Cm | Ab | G7', 4); pA = prog('Cm | Ab | Fm | G | Cm | Eb | Ab | G7', 4); pB = prog('Fm | Bb | Eb | Ab | Dm7b5 | G7 | Cm | C7/E', 4); pC = prog('Cm | Bb | Ab | G | Fm | Cm/Eb | Dm7b5 | G7', 4); pD = prog('C# | C# | Fm/C | G7/B', 4); pE = prog('Cm | Ab | Fm | G7', 4)
al = [(b + 4 * o, d, c) for o, p in ((0, pI), (4, pA), (12, pB), (20, pC), (28, pD), (32, pE)) for b, d, c in p]
q = lambda s: s.replace('*', '.6666667').replace('^', '.3333333')
A = q('C5:1.6666667 D5:^ Eb5:1 G5:1 | Eb5:3 D5:* C5:^ | Ab4:1.6666667 C5:^ F5:1 Eb5:1 | D5:3 G4:1 | C5:1.6666667 D5:^ Eb5:1 G5:1 | Bb5:2 G5:1 Eb5:1 | C6:1.6666667 Bb5:^ Ab5:1 C5:1 | D5:2 F5:1 B4:1')
B = q('C5:2 F5:1 Ab5:1 | G5:1.6666667 F5:^ D5:2 | Eb5:2 G5:1 Bb5:1 | Ab5:1.6666667 G5:^ Eb5:2 | F5:2 Ab5:1 C6:1 | B5:1.6666667 Ab5:^ G5:2 | C6:2 G5:1 Eb5:1 | E5:2 G5:1 Bb5:1')
C = q('>C6:1.6666667 D6:^ Eb6:1 G6:1 | F6:1.6666667 Eb6:^ D6:1 Bb5:1 | >Eb6:1.6666667 D6:^ C6:1 Ab5:1 | D6:2 B5:1 G5:1 | >Ab5:1.6666667 C6:^ F6:1 Ab6:1 | G6:1.6666667 F6:^ Eb6:1 C6:1 | >D6:1 F6:1 Ab6:1 F6:1 | G6:2 F6:1 D6:1')
D = q('>F5:4 | Ab5:2 C#6:2 | C6:3 Ab5:1 | B5:2 G5:2'); E = q('>C6:3 G5:1 | >Eb6:3 C6:1 | >Ab5:3 F5:1 | >G5:2 B5:1 D6:1')
# ทำนอง
c1 = sc.add('choir', lv=-18.5, pan=0, wet=-3, wid=1.3, eq=[('hp', 170)], name='chA').mel('G4:1', 15, 96).mel(A, 16, 108, leg=1.02); h1 = sc.add('hn', lv=-20, pan=-.24, wet=-5, eq=[('hs', 2800, .7, 1)], name='hnA').mel('G4:1', 15, 96, tr=0).mel(A, 16, 104, tr=-12, leg=.99); t1 = sc.add('tb', lv=-23, pan=.25, wet=-6, name='tbA').mel(A, 16, 96, tr=-12, leg=.97)
v1 = sc.add('vl1s', lv=-19.5, pan=-.4, wet=-8, eq=[('hs', 7000, .7, -1)], name='vB').mel(B, 48, 104, leg=1.04); v1f = sc.add('vl1f', lv=-20.5, pan=-.36, wet=-8, eq=[('hs', 7000, .7, -1)], name='vBf').mel(B, 48, 106); v1l = sc.add('vl2f', lv=-22, pan=-.12, wet=-9, name='v2B').mel(B, 48, 100, tr=-12); hB = sc.add('hn', lv=-22.5, pan=-.24, wet=-5, name='hnB').mel('Ab4:2 C5:2 | Bb4:2 F4:2 | G4:2 Bb4:2 | C5:2 Ab4:2 | Ab4:2 F4:2 | G4:2 D4:2 | Eb4:2 G4:2 | G4:2 Bb4:2', 48, 92)
vC = sc.add('vl1f', lv=-18.5, pan=-.36, wet=-8, eq=[('hs', 7000, .7, -1)], name='vC').mel(C, 80, 112); vCs = sc.add('vl1s', lv=-20, pan=-.4, wet=-8, name='vCs').mel(C, 80, 106, leg=1.04); tC = sc.add('tp', lv=-20, pan=.14, wet=-5, eq=[('hs', 5000, .7, -3)], name='tpC').mel(C, 80, 108, tr=-12, leg=.98); hC = sc.add('hn', lv=-21, pan=-.24, wet=-5, name='hnC').mel(C, 80, 104, tr=-12)
cD = sc.add('choir', lv=-19, pan=0, wet=-3, wid=1.3, eq=[('hp', 170)], name='chD').mel(D, 112, 108, leg=1.03).mel(E, 128, 112, leg=1.02).exp((112, .5), (120, .75), (127, 1), (144, 1)); vE = sc.add('vl1f', lv=-19.5, pan=-.36, wet=-8, name='vE').mel(D, 112, 100).mel(E, 128, 110); tE = sc.add('tp', lv=-21, pan=.14, wet=-5, eq=[('hs', 5000, .7, -3)], name='tpE').mel(E, 128, 106, tr=-12)
# ประสาน
vh = voices(al, 4, 55, 77, top=77); v3 = voices(al, 3, 46, 63); ch = sc.add('choir', lv=-21, pan=0, wet=-3, wid=1.3, eq=[('hp', 170)], name='chH').pads([x for x in vh if 48 <= x[0] < 112], v=100, leg=1.02).exp((48, .5), (64, .7), (79, 1), (112, 1)); st = sc.add('vlas', lv=-25, pan=.16, wet=-9).pads([x for x in vh if x[0] >= 16], v=88, idx=(0, 1), leg=1.03); tr = sc.add('vlat', lv=-23, pan=.1, wet=-8, name='trem').pads([x for x in vh if x[0] < 16 or 112 <= x[0] < 128], v=96, idx=(0, 1, 2), leg=1.02).exp((0, .15), (8, .4), (15.8, 1), (112, .4), (127.8, 1))
tb = sc.add('tb', lv=-23, pan=.32, wet=-7, eq=[('hs', 2500, .7, -3)], name='tbH'); tu = sc.add('tba', lv=-22.5, pan=.36, wet=-8); cs = sc.add('cbs', lv=-23, pan=.3, wet=-10); og = sc.add('organ', lv=-22, pan=0, wet=-4, wid=1.2, name='organ'); op = sc.add('organ', lv=-23, pan=0, wet=-5, name='pedal'); oa = sc.add('organ', lv=-23.5, pan=-.1, wet=-4, name='orgArp')
for b, d, ps, c in v3:
    r = low(c, 29); cs.note(b, d, low(c, 28), 96, 1.0); op.note(b, d, low(c, 36), 96, .99); op.note(b, d, low(c, 36) - 12, 96, .99) if low(c, 36) - 12 >= 24 else 0
    if b >= 16 and not 112 <= b < 120:
        for o, l in ((0, 1.3), (1 + 2 * T3, .9), (2 + 2 * T3, 1.1)): tu.note(b + o, l * .85, r, 104); [tb.note(b + o, l * .8, p, 100) for p in ps] if b >= 48 else 0
for b, d, ps, c in vh:
    [og.note(b, d, p, 96, .97) for p in ps] if b < 16 or 80 <= b else 0; m0 = low(c, 60); Q = [p for p in range(m0, m0 + 26) if p % 12 in c.pcs]
    if b < 48 or b >= 80:
        for k in range(12): oa.note(b + k * T3, .3, Q[(0, 1, 2, 3, 2, 1, 2, 3, 4, 3, 2, 1)[k] % len(Q)], 92 if k % 3 == 0 else 78)
hp = sc.add('harp', lv=-25, pan=-.48, wet=-7)
for b, d, ps, c in vh:
    if 48 <= b < 80 or 112 <= b < 128:
        m0 = low(c, 43); Q = [p for p in range(m0, m0 + 38) if p % 12 in c.pcs]
        for k in range(12): hp.note(b + k * T3, .8, Q[(0, 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1)[k] % len(Q)], 92 if k % 3 == 0 else 76)
bl = sc.add('cbell', lv=-24, wet=-3, pan=.2, tune=False); [bl.note(b, 6, P(p), v) for b, p, v in ((0, 'C4', 110), (8, 'Ab3', 96), (12, 'G3', 100), (16, 'C4', 104), (48, 'F4', 92), (80, 'C4', 112), (96, 'F4', 92), (112, 'C#4', 104), (128, 'C4', 112))]
# เครื่องสายเด้ง + กลอง
S = Bus(sc); lo = Spic(sc, S, .34, .085, True, 1); mi = Spic(sc, S, .1, .06, True, 2); hi = Spic(sc, S, -.3, .05, False, 3); pz = sc.add('vcp', lv=-25, pan=.3, wet=-9); K = Bus(sc); r = np.random.default_rng(18); T1 = [drum(f, 1.1, 1, .3, .6, .3, s) for f, s in ((54, 1), (53, 2), (55, 3), (54, 4))]; T2 = [drum(f, .6, 1, .55, .45, .35, s, p) for f, s, p in ((96, 5, -.35), (99, 6, -.3), (110, 7, .35), (107, 8, .3))]; T0 = drum(36, 2.0, 1, .15, .8, .2, 9)
for b, d, c in al:
    m = low(c, 38); Q = [m] + [p for p in range(m + 1, m + 14) if p % 12 in c.pcs]; m1 = low(c, 55); Q1 = [p for p in range(m1, m1 + 20) if p % 12 in c.pcs]; quiet = b < 8 or 112 <= b < 120; full = 16 <= b < 112 or b >= 128
    for k in range(12):
        v = (116, 74, 84, 104, 72, 84, 110, 74, 84, 104, 76, 92)[k] * (.75 if quiet else 1); lo.n(b + k * T3, Q[(0, 0, 1, 0, 0, 2, 0, 0, 1, 0, 2, 1)[k] % len(Q)], v, .19); k % 3 == 0 and pz.note(b + k * T3, .4, Q[0], v * .85)
        if b >= 48 and not quiet: (hi if b >= 80 else mi).n(b + k * T3, Q1[(3, 2, 1, 2, 1, 0, 3, 2, 1, 2, 1, 2)[k] % len(Q1)] + (0 if b < 80 else 0), v * .8, .15)
        g = (1, 0, 0, 0, 0, .7, .95, 0, 0, .75, 0, .6)[k] * (1 if full else .75 if not quiet else 0 if k else .8); s = (0, 0, .45, .6, 0, .4, 0, .4, .45, .6, .4, .5)[k] * (1 if full else .5 if not quiet else 0) * (1.2 if 80 <= b < 112 or b >= 128 else 1)
        if g: K.at(b + k * T3 + r.normal() * .008, T1[r.integers(4)], g * .20 * (.92 + .16 * r.random()))
        if s: K.at(b + k * T3 + r.normal() * .01, T2[r.integers(4)], s * .13 * (.85 + .3 * r.random()))
    if b in (16, 48, 80, 96, 128): K.at(b, T0, .27)
for a, e, v in ((14, 16, .13), (46, 48, .1), (78, 80, .13), (124, 128, .16), (142, 144, .1)):
    n = int(round((e - a) * 6))
    for k in range(n): K.at(a + k / 6, T2[k % 4], v * (.35 + .65 * (k / n) ** 1.6)); k % 3 == 0 and K.at(a + k / 6, T1[k % 4], v * .9 * (.3 + .7 * k / n))
ti = sc.add('timp', lv=-23, pan=.05, wet=-6)
for b, d, c in al:
    if b >= 16 and not 112 <= b < 120: p = low(c, 38); ti.note(b, 1, p, 104); ti.note(b + 1 + 2 * T3, .5, p, 80); ti.note(b + 2, .8, p, 92); ti.note(b + 3 + T3, .4, p, 74); ti.note(b + 3 + 2 * T3, .4, p, 80)
[ti.note(12 + k / 6, .3, 43, 34 + k * 3.4) for k in range(24)]; [ti.note(124 + k / 6, .3, 43, 34 + k * 3.8) for k in range(24)]
cy = sc.add('timp', kit=48, lv=-24, wet=-5, name='ฉาบ'); [cy.note(b, 4, 57 if v > 95 else 59, v) for b, v in ((16, 108), (32, 84), (48, 100), (64, 84), (80, 118), (96, 104), (112, 90), (128, 116), (136, 96))]
x = Bus(sc); x.at(0, braam(32.7, 3, .28)).at(8, braam(25.96 * 1, 3, .22, seed=4)).at(80, braam(32.7, 2.6, .2)).at(112, braam(34.65, 3.4, .28, seed=5)).at(128, braam(32.7, 2.6, .24)).at(12.5, swell(sc.T(16) - sc.T(12.5), .08)).at(76, swell(sc.T(80) - sc.T(76), .09)).at(76, rise(sc.T(80) - sc.T(76), .05)).at(123, swell(sc.T(128) - sc.T(123), .09)).at(141, swell(sc.T(144) - sc.T(141), .04)).at(112, drop(70, 32, 3, .2))
if __name__ == '__main__':
    y, info, stems = mix(sc, 'boss.wav', lufs=-14.3, rt=2.6, extra=[(S.y, -9, -20.5, '~spic'), (K.y, -6, -20, '~กลอง'), (x.y, -5, -25, '~fx')], air=2.5, glue=(-16, 2.2)); print('L', round(sc.L, 3), 'lufs', round(loud(y), 2), 'peak', round(20 * np.log10(abs(y).max()), 2)); print('chord fit', np.round(chroma(y, sc, al), 2)); print('bands', bands(y)); look(y, 'boss.png', [sc.T(q * 4) for q in (4, 12, 20, 28, 32)])
    table(sc, y, stems, [(0, 16, 'intro'), (16, 48, 'A'), (48, 80, 'B'), (80, 112, 'C'), (112, 128, 'D'), (128, 144, 'E')]); print('clash', clash(sc, al, skip=('chA', 'hnA', 'tbA', 'vB', 'vBf', 'v2B', 'vC', 'vCs', 'tpC', 'hnC', 'chD', 'vE', 'tpE'))[:30])
