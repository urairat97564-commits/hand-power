# กลางคืน: กล่องดนตรีกับเชลโลใต้ดาว
from syn import *
sc = Score(60, 22, 4, tail=9, seed=31); sc.tempo((36, 60), (39.9, 55), (40, 60), (68, 60), (71.9, 54), (72, 57), (88, 50))
pI = prog('Dmaj9 | Gmaj7/D', 4); pA = prog('Dmaj9 | Bm9 | Gmaj9 | A7sus4 | F#m7 | Bm9 | Em9 | A7sus4', 4); pB = prog('Gmaj7 | A/G | F#m7 | Bm7 | Em7 | Gm6/A# | D/F# | A7sus4', 4); pE = prog('Bbmaj7 | Cadd9 | Dmaj9 | Dmaj9', 4)
al = [(b + 4 * o, d, c) for o, p in ((0, pI), (2, pA), (10, pB), (18, pE)) for b, d, c in p]; sel = lambda a, b: [q for q in al if a <= q[0] < b]; low = lambda c, m: next(p for p in range(m, m + 12) if p % 12 == c.bass)
A = '-:1 D6:1 E6:1 F#6:1 | A6:2 F#6:2 | D6:1 B5:1 D6:2 | E6:4 | -:1 C#6:1 E6:1 A6:1 | F#6:2 D6:2 | G6:1 F#6:1 D6:1 B5:1 | E6:3 -:1'
B = 'B3:1 D4:1 G4:1.5 F#4:.5 | E4:3 C#4:1 | A3:1 C#4:1 F#4:1.5 E4:.5 | D4:3 B3:1 | G3:1 B3:1 E4:1.5 D4:.5 | Bb3:2 D4:1 E4:1 | F#4:2 D4:1 A3:1 | E4:2 D4:2'
E = 'A5:1 D6:1 F6:2 | E6:1 G6:1 D6:2 | F#6:1.5 E6:.5 A5:2 | D6:3 -:1'
mb = sc.add('mbox', lv=-21, pan=-.1, wet=-4).mel(A, 8, 82).mel(E, 72, 74); ce = sc.add('cel', lv=-25, pan=.12, wet=-4).mel(A, 8, 66).mel('-:2 D6:.5 F#6:.5 B6:1 | -:2 C#6:.5 E6:.5 A6:1 | -:2 C#6:.5 E6:.5 F#6:1 | -:2 F#6:.5 D6:.5 B5:1 | -:2 B5:.5 D6:.5 G6:1 | -:2 G6:.5 E6:.5 D6:1 | -:2 A5:.5 D6:.5 F#6:1 | -:1 E6:.5 G6:.5 A6:2', 40, 54).mel(E, 72, 60)
vc = sc.add('solovc', lv=-20.5, pan=.2, wet=-6, eq=[('hs', 3500, .7, -4), ('pk', 1100, 1, -2)]).mel(B, 40, 78, leg=1.03).exp(*[(b + o, v) for b in range(40, 72, 8) for o, v in ((0, .55), (2.5, 1), (4.5, .85), (7.6, .5))]); v2 = sc.add('vcs', lv=-26, pan=.3, wet=-7, name='vc2').mel(B, 40, 66, leg=1.05)
fl = sc.add('oca', lv=-27, pan=-.2, wet=-3).mel('A5:1 D6:1 F6:2 | E6:1 G6:1 D6:2 | F#6:1.5 E6:.5 A5:2 | D6:3 -:1', 72, 66, tr=-12, leg=1.03).exp((72, .5), (75, 1), (80, .8), (87, .3))
vo = voices(al, 4, 54, 73, top=74); wp = sc.add('warm', lv=-26, pan=0, wet=-5).pads(vo, v=66, leg=1.12); sp = sc.add('vlas', lv=-29, pan=.15, wet=-6).pads(vo, v=52, idx=(0, 1), leg=1.08); s2 = sc.add('vl2s', lv=-29.5, pan=-.2, wet=-6).pads(vo, v=52, idx=(2, 3), leg=1.08); hi = sc.add('vl1s', lv=-31, pan=-.35, wet=-4, eq=[('lp', 6000)]).pads(vo, v=46, idx=(3,), leg=1.08, tr=12)
for t in (sp, s2, hi): t.exp((0, .2), (6, .6), (8, .5), (24, .8), (39, .5), (40, .6), (60, 1), (71, .5), (74, .7), (87, .25))
oh = sc.add('ooh', lv=-28, pan=0, wet=-1, wid=1.4).pads([q for q in vo if q[0] >= 40], v=60, idx=(1, 2, 3), leg=1.1).exp((40, .3), (52, .8), (60, 1), (71, .5), (78, .8), (87, .2)); cb = sc.add('cbs', lv=-27, pan=.35, wet=-9); [cb.note(b, d, low(c, 31), 60, 1.05) for b, d, c in al]; cb.exp((0, .4), (8, .7), (60, .9), (87, .3))
hp = sc.add('harp', lv=-23.5, pan=-.42, wet=-5)
for b, d, ps, c in vo:
    q = [p for p in range(low(c, 38), 92) if p % 12 in c.pcs]
    for k in range(int(d * 2)): hp.note(b + k / 2, 2.2, q[(0, 2, 3, 4, 5, 4, 3, 2)[k % 8] if len(c.pcs) < 5 else (0, 2, 3, 5, 6, 5, 3, 2)[k % 8]], (62 if k == 0 else 50) - abs(k % 8 - 4) * 1.5)
r = np.random.default_rng(5); st_ = sc.add('glock', lv=-32, pan=.4, wet=0)      # ดาวกะพริบ
for b, d, c in al:
    for k in range(2): b0 = b + r.integers(0, 8) / 2; q = [p for p in range(86, 103) if p % 12 in c.pcs]; st_.note(b0, 1, q[r.integers(len(q))], 38 + r.integers(0, 22))
gl = sc.add('bowed', lv=-31, pan=0, wet=-2).pads([q for q in vo if q[0] < 40 or q[0] >= 72], v=56, idx=(3,), leg=1.1, tr=12)
x = Bus(sc); x.at(0, tree(3.2, n=26, vol=.012, seed=12)).at(38.2, tree(2.2, n=20, vol=.008, up=True, seed=13)).at(72, tree(3, n=24, vol=.010, seed=14))
if __name__ == '__main__':
    y, info, stems = mix(sc, 'night.wav', lufs=-19, rt=3.8, bright=.9, extra=[(x.y, -2)], air=2.0, glue=(-22, 1.5)); print('L', round(sc.L, 3), 'lufs', round(loud(y), 2), 'peak', round(20 * np.log10(abs(y).max()), 2)); print('chord fit', np.round(chroma(y, sc, al), 2)); print('bands', bands(y)); look(y, 'night.png', [sc.T(q * 4) for q in (2, 10, 18)])
    table(sc, y, stems, [(0, 8, 'intro'), (8, 40, 'A'), (40, 72, 'B'), (72, 88, 'E')]); print('clash', clash(sc, al, skip=('mbox', 'solovc', 'vc2', 'oca'))[:30])
