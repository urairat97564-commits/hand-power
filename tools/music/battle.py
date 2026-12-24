# ศึกจอมเวท: D ไมเนอร์ เครื่องสายเด้งคันชัก + ไทโกะ + ทองเหลือง + คณะประสานเสียง
from syn import *
sc = Score(150, 40, 4, tail=5, seed=41); low = lambda c, m: next(p for p in range(m, m + 12) if p % 12 == c.bass)
pI = prog('Dm | Dm | Bb/D | A7/C#', 4); pA = prog('Dm | Bb | F | C | Gm | Dm/F | Bb | A7', 4); pB = prog('Dm | Bb | F | C/E | Gm | A7 | Dm | Dm', 4); pC = prog('Bb | C | Dm | Dm/C | Bb | C | F | A7', 4); pD = prog('Dm | F | C | G | Bb | F/A | Gm7 | A7', 4); pE = prog('Dm | Dm | Bb | A7', 4)
al = [(b + 4 * o, d, c) for o, p in ((0, pI), (4, pA), (12, pB), (20, pC), (28, pD), (36, pE)) for b, d, c in p]; sel = lambda a, b: [q for q in al if a <= q[0] < b]
A = 'D4:1.5 E4:.5 F4:1 A4:1 | F4:3 E4:.5 D4:.5 | C4:1.5 F4:.5 A4:1 G4:1 | E4:3 G4:1 | Bb4:1.5 A4:.5 G4:1 D4:1 | F4:1.5 G4:.5 A4:2 | D5:1.5 C5:.5 Bb4:1 G4:1 | A4:2 C#5:1 E5:1'
B = 'D5:1.5 E5:.5 F5:1 A5:1 | D6:2 C6:1 Bb5:1 | A5:1.5 G5:.5 F5:1 A5:1 | G5:2 E5:1 C5:1 | D5:1 G5:1 Bb5:1.5 A5:.5 | G5:1 E5:1 C#5:1 E5:1 | F5:1.5 E5:.5 D5:2 | D5:2.5 -:1.5'
C = 'D5:2 F5:2 | E5:2 G5:2 | F5:3 E5:.5 D5:.5 | A4:4 | D5:2 F5:2 | G5:2 E5:2 | A5:3 G5:.5 F5:.5 | E5:2 C#5:2'
D = '>F5:1 A5:1 D6:2 | C6:1.5 Bb5:.5 A5:2 | >G5:1 C6:1 E6:2 | D6:1.5 C6:.5 B5:2 | >D6:1.5 C6:.5 Bb5:1 F5:1 | C6:1.5 Bb5:.5 A5:1 F5:1 | Bb5:1.5 A5:.5 G5:1 Bb5:1 | A5:2 C#6:1 E6:1'
E = '>D5:.5 -:1 >D5:.5 -:1 >F5:1 | >D5:.5 -:1 >D5:.5 -:1 >A4:1 | >D5:.5 -:1 >D5:.5 -:1 >F5:1 | >E5:.5 -:1 >E5:.5 -:.5 C#5:.5 E5:.5 G5:.5'
# ---- ทำนอง ----
hn = sc.add('hn', lv=-19, pan=-.24, wet=-5, eq=[('hs', 2800, .7, 1)], name='hnA').mel('A3:1', 15, 100).mel(A, 16, 104, leg=.98); tA = sc.add('tb', lv=-23, pan=.25, wet=-6, eq=[('hs', 2600, .7, -2)], name='tbA').mel('A3:1', 15, 86).mel(A, 16, 92, leg=.97); vA = sc.add('vlaf', lv=-24, pan=.12, wet=-8, name='vlaA').mel(A, 16, 100)
vB = sc.add('vl1f', lv=-18.5, pan=-.36, wet=-8, eq=[('hs', 7000, .7, -1)], name='vB').mel(B, 48, 104); vB2 = sc.add('vl1s', lv=-21, pan=-.4, wet=-8, name='vBs').mel(B, 48, 100, leg=1.04); vB3 = sc.add('vl2f', lv=-22, pan=-.12, wet=-9, name='v2B').mel(B, 48, 100, tr=-12)
hB = sc.add('hn', lv=-22, pan=-.24, wet=-5, name='hnB').mel('F4:2 A4:2 | Bb4:2 F4:2 | A4:3 F4:1 | G4:2 E4:2 | G4:2 D4:2 | E4:2 G4:2 | A4:1.5 G4:.5 F4:2 | A3:1 D4:1 E4:1 F4:1', 48, 92, leg=1.0)
ch = sc.add('choir', lv=-20, pan=0, wet=-3, wid=1.3, eq=[('hp', 170)], name='chC').mel(C, 80, 104, leg=1.03).mel(C, 80, 88, tr=-12, leg=1.03); vC = sc.add('vl1s', lv=-23, pan=-.38, wet=-6, name='vC').mel(C, 80, 84, leg=1.05); ch.exp((80, .5), (94, .6), (100, .85), (111, 1)); vC.exp((80, .6), (96, .8), (111, 1))
tD = sc.add('tp', lv=-19.5, pan=.14, wet=-5, eq=[('hs', 5000, .7, -3)], name='tpD').mel(D, 112, 108, tr=-12, leg=.98); vD = sc.add('vl1f', lv=-19, pan=-.36, wet=-8, eq=[('hs', 7000, .7, -1)], name='vD').mel(D, 112, 110); vD2 = sc.add('vl1s', lv=-20.5, pan=-.4, wet=-8, name='vDs').mel(D, 112, 104, leg=1.04); hD = sc.add('hn', lv=-20.5, pan=-.24, wet=-5, name='hnD').mel('A4:2 D5:2 | C5:2 A4:2 | G4:2 C5:2 | B4:2 D5:2 | Bb4:2 D5:2 | A4:2 C5:2 | Bb4:2 G4:2 | A4:2 G4:2', 112, 100)
bE = sc.add('brs', lv=-20, pan=.1, wet=-6, eq=[('hs', 4000, .7, -3)], name='brsE').mel(E, 144, 108, leg=.8).mel(E, 144, 100, tr=-12, leg=.8); hE = sc.add('hn', lv=-22, pan=-.24, wet=-5, name='hnE').mel(E, 144, 104, leg=.9)
# ---- ประสาน: ทรอมโบน/ทูบา/คอรัส/สายยาว ----
vh = voices(al, 4, 55, 77, top=77); v3 = voices(al, 3, 46, 63); tb = sc.add('tb', lv=-23.5, pan=.32, wet=-7, eq=[('hs', 2500, .7, -3)], name='tbH'); tu = sc.add('tba', lv=-23, pan=.36, wet=-8); cD = sc.add('choir', lv=-20.5, pan=0, wet=-3, wid=1.3, eq=[('hp', 170)], name='chD').pads([q for q in vh if 112 <= q[0] < 144], v=100, leg=1.0); cB = sc.add('choir', lv=-24, pan=0, wet=-3, wid=1.3, eq=[('hp', 170)], name='chB')
for b, d, ps, c in v3:
    r = low(c, 29)
    if 48 <= b < 80 or b >= 112:
        for o, l, v in (((0, 1.4, 104), (1.5, 1.4, 92), (3, .9, 98))): [tb.note(b + o, l * .8, p, v) for p in ps]; tu.note(b + o, l * .85, r, v)
    elif b >= 80: tu.note(b, d, r, 84, .98)
for b, d, ps, c in [q for q in vh if 64 <= q[0] < 80]: [cB.note(b + o, .9, p, 96) for p in ps for o in (0, 1.5, 3)]
st = sc.add('vlas', lv=-26, pan=.16, wet=-9).pads([q for q in vh if 16 <= q[0]], v=84, idx=(0, 1), leg=1.03); tr = sc.add('vlat', lv=-24, pan=.1, wet=-8, name='tremC').pads([q for q in vh if 80 <= q[0] < 112 or q[0] < 16], v=90, idx=(0, 1, 2), leg=1.02); tr.exp((0, .15), (8, .35), (15.8, 1), (16, 0), (79, 0), (80, .35), (96, .5), (111.5, 1)); cs = sc.add('cbs', lv=-23.5, pan=.3, wet=-10); [cs.note(b, d, low(c, 28), 92, 1.0) for b, d, c in al]; cs.exp((0, .4), (15, .9), (16, .8), (48, 1))
# ---- เครื่องสายเด้งคันชัก + ปิซซิกาโตเสริมหัวเสียง ----
S = Bus(sc); lo = Spic(sc, S, .34, .085, True, 1); mi = Spic(sc, S, .1, .06, True, 2); hi = Spic(sc, S, -.3, .045, False, 3); pz = sc.add('vcp', lv=-25, pan=.3, wet=-9); pb = sc.add('cbp', lv=-24, pan=.36, wet=-10)
for b, d, c in al:
    r = low(c, 38); q = [r] + [p for p in range(r + 1, r + 14) if p % 12 in c.pcs]; m0 = low(c, 50); qm = [p for p in range(m0, m0 + 20) if p % 12 in c.pcs]; h0 = low(c, 62); qh = [p for p in range(h0, h0 + 20) if p % 12 in c.pcs]; calm = 80 <= b < 96; g = .55 if b < 8 else .8 if b < 16 else .6 if calm else 1
    for k in range(8): p = q[(0, 0, 2, 0, 0, 1, 0, 2)[k] % len(q)]; ac = (112, 72, 82, 104, 70, 84, 100, 78)[k]; lo.n(b + k / 2, p, ac * (.85 if g < 1 else 1) * (.8 + .2 * g)); k in (0, 3, 6) and pz.note(b + k / 2, .4, p, ac * .85); k in (0, 3, 6) and pb.note(b + k / 2, .4, p - 12 if p >= 40 else p, ac * .85)
    if b >= 8:
        for k in range(16): v = (96, 60, 70, 60, 74, 60, 92, 62, 70, 60, 74, 60, 92, 62, 78, 66)[k] * (.72 if calm else 1); mi.n(b + k / 4, qm[(0, 1, 2, 1, 3, 1, 2, 1, 0, 1, 2, 1, 3, 2, 1, 2)[k] % len(qm)], v, .12)
    if 48 <= b < 80 or b >= 104:
        for k in range(16): hi.n(b + k / 4, qh[(3, 2, 1, 2, 3, 2, 1, 0, 3, 2, 1, 2, 3, 2, 1, 2)[k] % len(qh)], (88, 56, 66, 56, 70, 56, 84, 58, 66, 56, 70, 56, 84, 58, 74, 62)[k], .11)
# ---- กลอง ----
K = Bus(sc); T1 = [drum(f, 1.0, 1, .3, .6, .3, s) for f, s in ((58, 1), (57, 2), (59, 3), (58, 4))]; T2 = [drum(f, .6, 1, .55, .45, .35, s, p) for f, s, p in ((98, 5, -.35), (101, 6, -.3), (112, 7, .35), (109, 8, .3))]; T3 = drum(38, 1.8, 1, .15, .8, .2, 9); r = np.random.default_rng(8); P1 = 'X..x..x.X..x..x.'; P2 = '..o.o..o..o.oo.o'; P2b = 'o.oOo.oOo.oOoOoO'
for b, d, c in al:
    full = 16 <= b < 80 or b >= 112; big = b >= 112
    for k in range(16):
        g = {'X': 1, 'x': .68, '.': 0}[P1[k]] * (1 if full else .8 if b < 16 else (.45 if b < 96 else .75)); s = {'o': .38, 'O': .62, '.': 0}[(P2b if big or 72 <= b < 80 or 12 <= b < 16 or b >= 104 else P2)[k]] * (1 if full or b >= 8 else 0) * (.5 if 80 <= b < 96 else 1)
        if g: K.at(b + k / 4 + r.normal() * .008, T1[r.integers(4)], g * .20 * (.92 + .16 * r.random()))
        if s: K.at(b + k / 4 + r.normal() * .01, T2[r.integers(4)], s * .15 * (.85 + .3 * r.random()))
    if b in (16, 48, 112, 128, 80): K.at(b, T3, .26)
for a, e, v in ((14, 16, .13), (46, 48, .10), (78, 80, .12), (108, 112, .16), (158, 160, .10)):      # รัวกลองไล่ขึ้น
    n = int((e - a) * 4)
    for k in range(n): K.at(a + k / 4, T2[k % 4], v * (.35 + .65 * (k / n) ** 1.6)); k % 2 == 0 and K.at(a + k / 4, T1[k % 4], v * .9 * (.3 + .7 * k / n))
sn = sc.add('timp', kit=48, lv=-28, wet=-7, name='แต๊ก')
for b in range(96, 144, 4): [sn.note(b + k / 4, .2, 38, (92 if k % 4 == 0 else 50 if k % 2 == 0 else 36) * (min(1, (b - 88) / 24)) + 6) for k in range(16) if k % 4 != 1]
ti = sc.add('timp', lv=-23.5, pan=.05, wet=-6)
for b, d, c in al:
    p = low(c, 38)
    if b >= 16 and not 80 <= b < 96: ti.note(b, 1, p, 100); ti.note(b + 1.5, .6, p, 78); ti.note(b + 3, .5, p, 86); ti.note(b + 3.5, .5, p, 74)
[ti.note(108 + k / 4, .3, 45, 40 + k * 5) for k in range(16)]; [ti.note(12 + k / 4, .3, 45, 36 + k * 4.5) for k in range(16)]
cy = sc.add('timp', kit=48, lv=-24, wet=-5, name='ฉาบ'); [cy.note(b, 4, 57 if v > 95 else 59, v) for b, v in ((16, 104), (48, 108), (64, 84), (80, 90), (112, 116), (120, 84), (128, 104), (136, 84), (144, 100))]
x = Bus(sc); x.at(12.5, swell(sc.T(16) - sc.T(12.5), .075)).at(45, swell(sc.T(48) - sc.T(45), .055)).at(107, swell(sc.T(112) - sc.T(107), .09)).at(107, rise(sc.T(112) - sc.T(107), .05)).at(157, swell(sc.T(160) - sc.T(157), .04)).at(80, drop(80, 34, 2.4, .16)).at(112, drop(80, 36, 2, .15)).at(0, drop(73, 36.7, 2, .12))
if __name__ == '__main__':
    y, info, stems = mix(sc, 'battle.wav', lufs=-14.5, rt=1.9, extra=[(S.y, -9, -20, '~spic'), (K.y, -7, -20, '~กลอง'), (x.y, -5, -28, '~fx')], air=2.5, glue=(-16, 2.2)); print('L', round(sc.L, 3), 'lufs', round(loud(y), 2), 'peak', round(20 * np.log10(abs(y).max()), 2)); print('chord fit', np.round(chroma(y, sc, al), 2)); print('bands', bands(y)); look(y, 'battle.png', [sc.T(q * 4) for q in (4, 12, 20, 28, 36)])
    table(sc, y, stems, [(0, 16, 'intro'), (16, 48, 'A'), (48, 80, 'B'), (80, 112, 'C'), (112, 144, 'D'), (144, 160, 'E')]); print('clash', clash(sc, al, skip=('hnA', 'tbA', 'vlaA', 'vB', 'vBs', 'v2B', 'chC', 'vC', 'tpD', 'vD', 'vDs', 'brsE', 'hnE'))[:30])
