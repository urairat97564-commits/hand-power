# หมู่บ้านกลางวัน: วอลทซ์ชนบท G เมเจอร์
from syn import *
sc = Score(114, 52, 3, tail=6, seed=21); sc.tempo((108, 114), (110.9, 104), (111, 114), (144, 112), (156, 96))
pI = prog('G | Em7 | Cmaj7 | D7', 3); pA = prog('G | Em7 | C | D | G/B | Em7 | Am7 | D7 | G | B7/D# | Em | G/D | Cmaj7 | D7 | G | G', 3); pB = prog('Em | B7/D# | Em/D | C#m7b5 | Cmaj7 | G/B | Am7 | D7sus4 D7:1 | Ebmaj7 | F | G | Em7 | C | Cm6 | G/D | D7', 3); pC = prog('G | B7/D# | Em7 | G/D | Cmaj7 | G/B | Am7 | D7 | C | D/C | Bm7 | Em7', 3); pE = prog('Cmaj7 | Cm6 | G | D7sus4', 3)
pB = [(b, d, c) for b, d, c in prog('Em | B7/D# | Em/D | C#m7b5 | Cmaj7 | G/B | Am7 | D7sus4:2 D7:1 | Ebmaj7 | F | G | Em7 | C | Cm6 | G/D | D7', 3)]
al = [(b + 3 * o, d, c) for o, p in ((0, pI), (4, pA), (20, pB), (36, pC), (48, pE)) for b, d, c in p]; sel = lambda a, b: [q for q in al if a <= q[0] < b]
A = 'G5:1 A5:.5 B5:.5 D6:1 | B5:2 A5:.5 G5:.5 | E5:1 G5:.5 C6:.5 B5:1 | A5:2 D5:1 | G5:1 A5:.5 B5:.5 D6:1 | E6:1.5 D6:.5 B5:1 | C6:1 B5:.5 A5:.5 G5:1 | A5:2 D5:1 | G5:1 A5:.5 B5:.5 D6:1 | B5:1.5 A5:.5 F#5:1 | G5:1 B5:1 E6:1 | D6:2 B5:1 | C6:1 B5:.5 A5:.5 G5:1 | F#5:1 A5:1 C6:1 | B5:1.5 A5:.5 G5:1 | G5:2 -:1'
B = 'E5:1 F#5:1 G5:1 | F#5:2 B5:1 | B5:1.5 A5:.5 G5:1 | G5:2 E5:1 | E5:1 G5:1 B5:1 | D6:2 B5:1 | C6:1 B5:1 A5:1 | G5:2 F#5:1 | G5:1 Bb5:1 D6:1 | C6:2 A5:1 | B5:2 D6:1 | E6:1.5 D6:.5 B5:1 | C6:1 D6:1 E6:1 | Eb6:2 C6:1 | D6:1.5 B5:.5 G5:1 | A5:2 D5:1'
C = 'G5:1 A5:.5 B5:.5 D6:1 | F#6:1.5 D#6:.5 B5:1 | E6:1 D6:.5 B5:.5 G5:1 | D6:2 B5:1 | C6:1 B5:.5 G5:.5 E5:1 | D6:1.5 B5:.5 G5:1 | C6:1 B5:.5 A5:.5 G5:1 | F#5:1 A5:1 D6:1 | E6:1.5 D6:.5 C6:1 | A5:1 D6:1 F#6:1 | F#6:1.5 E6:.5 D6:1 | B5:2 G5:1'
E = 'E5:1 G5:.5 B5:.5 D6:1 | C6:1.5 Eb5:.5 A5:1 | B5:1.5 A5:.5 G5:1 | G5:3'
br = lambda t, n0, n1, st=12, lo=.62: t.exp(*[(b + o, v) for b in range(n0, n1, st) for o, v in ((0, lo + .12), (st * .4, 1), (st * .7, .95), (st - .5, lo))])
fl = br(sc.add('fl', lv=-19.5, pan=-.08, wet=-8, eq=[('hp', 220)], name='flA').mel(A, 12, 80, leg=.98), 12, 60); cl = sc.add('cl', lv=-25, pan=-.2, wet=-8, name='clA').mel('B4:3 | D5:3 | C5:2 G4:1 | F#4:3 | D5:2 B4:1 | G4:2 B4:1 | A4:1 C5:1 E5:1 | F#4:2 A4:1 | B4:3 | D#5:2 B4:1 | B4:1 G4:1 B4:1 | B4:2 G4:1 | E4:2 G4:1 | A4:1 F#4:1 A4:1 | G4:1 D4:1 B3:1 | D4:2 -:1', 12, 64)
v1 = br(sc.add('vl1s', lv=-20, pan=-.4, wet=-8, eq=[('hs', 7000, .7, -2)], name='vB').mel(B, 60, 84, leg=1.05), 60, 108); v1f = sc.add('vl1f', lv=-23, pan=-.34, wet=-9, eq=[('hs', 7000, .7, -2)], name='vBf').mel(B, 60, 82).exp((60, .8), (84, .9), (104, 1), (108, .7)); ob = br(sc.add('ob', lv=-26, pan=.12, wet=-7).mel(B.split('|')[8] + '|' + '|'.join(B.split('|')[9:]), 84, 66), 84, 108)
f2 = br(sc.add('fl', lv=-21, pan=-.08, wet=-8, eq=[('hp', 220)], name='flC').mel(C, 108, 84).mel(E, 144, 74), 108, 156); pc_ = sc.add('picc', lv=-30, pan=.1, wet=-7).mel(C, 108, 56, tr=12); gk = sc.add('glock', lv=-26.5, pan=.32, wet=-7).mel(C, 108, 72, tr=12); v3 = br(sc.add('vl1s', lv=-23, pan=-.4, wet=-8, name='vC').mel(C, 108, 82, leg=1.05), 108, 144)
hn = sc.add('hn', lv=-25, pan=-.26, wet=-6, eq=[('hs', 3000, .7, -3)]).mel('G3+B3:3 | F#3+B3:3 | G3+B3:3 | G3+E4:3 | E4+G4:3 | D4+G4:3 | C4+E4:3 | C4+D4:3 | Bb3+D4:3 | C4+F4:3 | D4+G4:3 | B3+E4:3 | G4+E4:3 | Eb4+G4:3 | D4+G4:3 | C4+F#4:3', 60, 66, shape=False).mel('B3+D4:3 | B3+D#4:3 | D4+G4:3 | B3+D4:3 | E4+G4:3 | D4+G4:3 | E4+A4:3 | F#4+A4:3 | E4+G4:3 | F#4+A4:3 | F#4+D4:3 | G4+E4:3', 108, 70, shape=False).exp((60, .5), (84, .75), (104, 1), (107, .7), (108, .8), (140, .9), (143, .5))
# ปิซซิกาโต "อุ้ม-ปะ-ปะ" + ฮาร์ป + แอคคอร์เดียนเบาๆ
low = lambda c, m: next(p for p in range(m, m + 12) if p % 12 == c.bass); vo = voices(al, 3, 55, 72, top=72); cb = sc.add('cbp', lv=-23, pan=.38, wet=-9); vc = sc.add('vcp', lv=-26, pan=.3, wet=-9); va = sc.add('vlap', lv=-26, pan=.16, wet=-9); vp = sc.add('vl2p', lv=-25.5, pan=-.16, wet=-9); hp = sc.add('harp', lv=-24.5, pan=-.48, wet=-7); ac = sc.add('acc2', lv=-31, pan=.22, wet=-7, eq=[('hs', 4000, .7, -4)]); wd = sc.add('cl', lv=-30, pan=-.15, wet=-7, name='clP'); bn = sc.add('bn', lv=-28, pan=.12, wet=-7)
for i, (b, d, ps, c) in enumerate(vo):
    if d < 3 and i and vo[i - 1][1] < 3: pass
    r = low(c, 28); cb.note(b, .9, r, 84); vc.note(b, .8, r + 12, 70)
    if d >= 2:
        for k, v in ((1, 68), (2, 60)):
            if k < d: [vp.note(b + k, .4, p, v) for p in ps[1:]]; va.note(b + k, .4, ps[0], v + 4); 60 <= b < 156 and [wd.note(b + k, .3, p, v - 8) for p in ps[:2]]
    if 60 <= b < 108 or b >= 144: bn.note(b, d, r + 12 if r + 12 > 40 else r + 24, 62, .95)
    q = [p for p in range(low(c, 43), 90) if p % 12 in c.pcs]
    for k in range(int(d * 2)): hp.note(b + k / 2, 1.4, q[(0, 2, 3, 4, 3, 2)[k % 6]], (72 if k == 0 else 58) + (6 if b >= 108 else 0))
    if 12 <= b < 60 or 108 <= b: [ac.note(b + .02, d * .96, p, 54) for p in ps]
st = sc.add('vlas', lv=-27, pan=.18, wet=-8).pads([q for q in vo if q[0] >= 48], v=66, idx=(0, 1), leg=1.05); s2 = sc.add('vl2s', lv=-27, pan=-.18, wet=-8).pads([q for q in vo if q[0] >= 48], v=66, idx=(2,), leg=1.05); vs = sc.add('vcs', lv=-24.5, pan=.34, wet=-9); [vs.note(b, d, low(c, 41), 70, 1.04) for b, d, c in al if b >= 60]
for t in (st, s2, vs): t.exp((48, .2), (60, .7), (84, .85), (104, 1), (107.5, .7), (108, .8), (132, 1), (144, .7), (155, .25))
cel = sc.add('cel', lv=-26, pan=.4, wet=-6).mel('B5:.5 D6:.5 G6:.5 D6:.5 B6:1 | G6:.5 D6:.5 B5:.5 D6:.5 E6:1 | E6:.5 B5:.5 G5:.5 B5:.5 G6:1 | F#6:.5 C6:.5 A5:.5 F#5:.5 D5:1', 0, 66).mel('-:2 G6:.5 B6:.5 | -:3 | -:3 | -:1 A6:.5 F#6:.5 D6:1 | -:3 | -:2 E6:.5 G6:.5 | -:3 | -:1 C7:.5 A6:.5 F#6:1', 12, 52).mel(E, 144, 60, tr=12)
gliss(sc, hp, 58.2, 60, [0, 2, 4, 6, 7, 9, 11], 52, 88, 40, 74); gliss(sc, hp, 106.4, 108, [2, 4, 6, 7, 9, 11, 0], 50, 91, 46, 88)
kt = sc.add('timp', kit=48, lv=-33, wet=-6, name='สามเหลี่ยม'); [kt.note(b, 1, 81 if b % 6 == 0 else 80, 62 if b % 6 == 0 else 48) for b in range(108, 144, 3)]; [kt.note(b, 1, 81, 54) for b in (12, 36, 60, 84)]
ti = sc.add('timp', lv=-29, wet=-7); [ti.note(b, 1.5, low(c, 38), 70) for b, d, c in sel(84, 144) if b % 6 == 0 or b < 108]; [ti.note(105 + k / 4, .3, 38, 30 + k * 5) for k in range(12)]
x = Bus(sc); x.at(0, tree(1.8, n=22, vol=.012)).at(105, swell(sc.T(108) - sc.T(105), .03)).at(108, tree(1.4, n=20, vol=.012, up=True, seed=6)); [x.at(b + k, shake(.07, .022 if k else .03, seed=int(b + k), dec=60)) for b in range(108, 144, 3) for k in (0, 1, 2)]
if __name__ == '__main__':
    y, info, stems = mix(sc, 'day.wav', lufs=-17, rt=1.9, extra=[(x.y, -6)], air=2.5, glue=(-19, 1.6)); print('L', round(sc.L, 3), 'lufs', round(loud(y), 2), 'peak', round(20 * np.log10(abs(y).max()), 2)); print('chord fit', np.round(chroma(y, sc, al), 2)); print('bands', bands(y)); look(y, 'day.png', [sc.T(q * 3) for q in (4, 20, 36, 48)])
    table(sc, y, stems, [(0, 12, 'intro'), (12, 60, 'A'), (60, 84, 'B1'), (84, 108, 'B2'), (108, 144, 'C'), (144, 156, 'out')]); print('clash', clash(sc, al, skip=('flA', 'vB', 'vBf', 'flC', 'picc', 'glock', 'vC', 'ob'))[:30])
