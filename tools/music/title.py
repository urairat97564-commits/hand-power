from syn import *
sc = Score(88, 36, 4, tail=7, seed=11); bar = lambda n: n * 4; sc.tempo((104, 88), (111.9, 82), (112, 86), (120, 86), (127, 80), (136, 82), (144, 76))
pI = prog('Dadd9 | Gmaj7/D | Dadd9 | Gm6/D', 4); pA = prog('D | Bm7 | G | A | D/F# | Bm7 | Em7 | A7sus4 A', 4); pB = prog('D | F#m7 | G | D/F# | Em7 | A7 | Bb | C', 4); pC = prog('D | A/C# | Bm7 | F#m7/A | G | D/F# | Em7 | A7sus4 A7', 4); pD = prog('Bb | C | D | D', 4); pE = prog('Gmaj7 | D/F# | Gm6/A# | A7sus4', 4)
al = [(b + 4 * o, d, c) for o, p in ((0, pI), (4, pA), (12, pB), (20, pC), (28, pD), (32, pE)) for b, d, c in p]; sel = lambda a, b: [q for q in al if a <= q[0] < b]
A1 = 'D5:1.5 E5:.5 F#5:1 A5:1 | F#5:3 E5:.5 D5:.5 | B4:1.5 D5:.5 G5:1 F#5:1 | E5:3 A4:1 | D5:1.5 E5:.5 F#5:1 A5:1 | B5:2 A5:1 F#5:1 | G5:1.5 F#5:.5 E5:1 D5:1 | E5:3 A4:1'
A2 = 'D5:1.5 E5:.5 F#5:1 A5:1 | C#6:2 B5:1 A5:1 | B5:1.5 A5:.5 G5:1 F#5:1 | A5:2 F#5:1 D5:1 | G5:1.5 F#5:.5 E5:1 G5:1 | F#5:1 E5:1 C#5:1 E5:1 | D5:1.5 F5:.5 Bb5:2 | C6:1.5 D6:.5 E6:2'
B1 = '>F#6:2 E6:1 D6:1 | C#6:1.5 D6:.5 E6:2 | D6:2 B5:1 F#5:1 | A5:1.5 B5:.5 C#6:2 | B5:1.5 C#6:.5 D6:1 G6:1 | F#6:1.5 E6:.5 D6:1 A5:1 | B5:1.5 A5:.5 G5:1 B5:1 | A5:2 C#6:1 E6:1'
C1 = '>D6:1.5 C6:.5 Bb5:1 D6:1 | >E6:1.5 D6:.5 C6:1 E6:1 | >F#6:7.5 -:.5'
E1 = 'B5:1.5 A5:.5 F#5:2 | A5:1.5 F#5:.5 D5:2 | G5:1.5 E5:.5 D5:2 | E5:3 -:1'
# ---- ทำนอง: ขลุ่ยเดี่ยว → ไวโอลินทั้งหมู่ → เต็มวง → ขลุ่ยกลับมา ----
br = lambda t, n0, n1, lo=.62: t.exp(*[(b + o, v) for b in range(n0, n1, 8) for o, v in ((0, lo + .1), (3, .95), (5, 1), (7.4, lo))])      # หายใจทุก 2 ห้อง
fl = br(sc.add('fl', lv=-20, pan=-.06, wet=-6, eq=[('hp', 200)], name='fl1').mel('A4:1', 15, 72).mel(A1, 16, 80, leg=1.03), 16, 48).exp((15, .8))
ob = br(sc.add('ob', lv=-27, pan=.1, wet=-6, name='ob1').mel(A1, 16, 62, tr=0, leg=1.02), 32, 48).exp((15, 0), (31.9, 0), (32.1, .5))
cl = sc.add('cl', lv=-28, pan=-.2, wet=-7).mel(A1, 16, 62, tr=-12, leg=1.02).exp((16, .5), (32, .7), (48, .8))
v1 = br(sc.add('vl1s', lv=-20, pan=-.4, wet=-8, eq=[('hs', 7000, .7, -2)], name='vA').mel(A2, 48, 84, leg=1.07), 48, 72, .7).exp((72, .8), (79.5, 1.0)); v1f = sc.add('vl1f', lv=-22.5, pan=-.34, wet=-9, eq=[('hs', 7000, .7, -2)], name='vAf').mel(A2, 48, 84).exp((48, .8), (72, .85), (79.5, 1)); f2 = sc.add('fl', lv=-25, pan=-.1, wet=-6, name='fl2').mel(A2, 48, 78)
v3 = sc.add('vl1s', lv=-17.5, pan=-.4, wet=-8, eq=[('hs', 7500, .7, -2)], name='vB').mel(B1, 80, 100, leg=1.05).mel(C1, 112, 106, leg=1.03); v3f = sc.add('vl1f', lv=-20, pan=-.34, wet=-9, eq=[('hs', 7500, .7, -2)], name='vBf').mel(B1, 80, 102).mel(C1, 112, 108); v2 = sc.add('vl2f', lv=-21, pan=-.12, wet=-9, name='v2B').mel(B1, 80, 98, tr=-12, leg=1.03).mel(C1, 112, 104, tr=-12, leg=1.03); f3 = sc.add('fl', lv=-23, pan=-.06, wet=-6, name='fl3').mel(B1, 80, 90).mel(C1, 112, 96); tp = sc.add('tp', lv=-23, pan=.16, wet=-5, eq=[('hs', 3500, .7, -4)]).mel(B1, 80, 84, tr=-12).mel(C1, 112, 98, tr=-12)
for t in (v3, v3f, v2, f3, tp): t.exp((80, .9), (100, .92), (108, .85), (112, 1), (120, 1), (123, .75), (127.6, .06))
f4 = br(sc.add('fl', lv=-22, pan=-.06, wet=-5, eq=[('hp', 200)], name='fl4').mel(E1, 128, 72, leg=1.03), 128, 144)
cel = sc.add('cel', lv=-25, pan=.36, wet=-5).mel('-:1 A5:1 D6:.5 E6:.5 F#6:1 | -:1 B5:1 D6:.5 F#6:.5 G6:1 | -:1 A5:1 D6:.5 E6:.5 A6:1 | -:1 Bb5:1 D6:.5 E6:.5 G6:1', 0, 70)
c2 = sc.add('cel', lv=-29, pan=.36, wet=-5, name='cel2').mel('-:2 F#6:.5 A6:.5 D7:1 | -:4 | -:2 G6:.5 B6:.5 D7:1 | -:4 | -:2 A6:.5 F#6:.5 D6:1 | -:4 | -:2 E6:.5 G6:.5 B6:1 | -:4', 16, 56).mel(E1, 128, 62, tr=12)
gl = sc.add('glock', lv=-27, pan=.3, wet=-6).mel('F#6:2 -:2 | -:4 | D6:2 -:2 | -:4 | -:2 D6:1 G6:1 | F#6:1.5 -:2.5 | -:4 | -:4 | D6:1 -:3 | E6:1 -:3 | F#6:1 A6:1 D7:2', 80, 78)
# ---- ฮอร์น ----
h1 = sc.add('hn', lv=-27, pan=-.28, wet=-5, eq=[('hs', 3000, .7, -3)], name='hn1').mel('A3+D4:4 | B3+D4:4 | B3+E4:4 | A3+D4:2 A3+C#4:2', 32, 60, leg=1.02, shape=False).exp((32, .3), (40, .8), (48, .7))
h2 = br(sc.add('hn', lv=-23, pan=-.28, wet=-5, eq=[('hs', 3000, .7, -2)], name='hn2').mel('A4:2 F#4:2 | E4:2 A4:2 | G4:2 B4:2 | A4:3 F#4:1 | B4:2 G4:2 | A4:2 G4:2 | F4:2 Bb4:2 | G4:1.5 Bb4:.5 C5:2', 48, 76, leg=1.02), 48, 72).exp((72, .8), (79.5, 1))
h3 = sc.add('hn', lv=-20.5, pan=-.28, wet=-5, eq=[('hs', 3200, .7, -2)], name='hn3').mel('D4+A4:2 F#4+D5:2 | E4+A4:2 A4+C#5:2 | F#4+B4:2 B4+D5:2 | A4+C#5:3 E4+A4:1 | G4+D5:2 B4+D5:1 D5:1 | A4+D5:3 F#4+A4:1 | G4+B4:2 E4+B4:2 | E4+A4:2 G4+C#5:2', 80, 94, leg=1.02).mel('>F4+Bb4:2 Bb4+D5:2 | >G4+C5:2 C5+E5:2 | >A4+D5:4 | D4:1.5 E4:.5 F#4:1 A4:1', 112, 104, leg=1.02).exp((80, .9), (112, 1), (120, 1), (124, .55), (128, .4))
# ---- เครื่องสายประสาน ----
vo = voices(al, 3, 55, 72, top=71); low = lambda c, m: next(p for p in range(m, m + 12) if p % 12 == c.bass)
def strings(a, b, lv, v, exp, tag):
    q = [x for x in vo if a <= x[0] < b]; T_ = [sc.add('vlas', lv=lv, pan=.18, wet=-8, name='vla' + tag).pads(q, v=v, idx=(0, 1), leg=1.06), sc.add('vl2s', lv=lv - .5, pan=-.18, wet=-8, name='vl2' + tag).pads(q, v=v, idx=(2,), leg=1.06), sc.add('vcs', lv=lv + 1.5, pan=.36, wet=-9, name='vc' + tag)]
    for x in q: T_[2].note(x[0], x[1], low(x[3], 41), v + 2, 1.05)
    for t in T_: t.exp(*exp)
strings(0, 16, -28, 64, ((0, .15), (6, .8), (12, .6), (15.5, .9)), '0'); strings(16, 48, -27, 66, ((16, .6), (20, .8), (24, .6), (30, .8), (32, .65), (40, .9), (47.5, .6)), '1'); strings(48, 80, -25.5, 72, ((48, .6), (56, .8), (64, .75), (72, .8), (79.8, 1)), '2'); strings(80, 128, -23, 92, ((80, .9), (112, 1), (121, 1), (127.6, .1)), '3'); strings(128, 144, -29, 62, ((128, .5), (134, .8), (143.5, .3)), '4')
vm = br(sc.add('vcf', lv=-22.5, pan=.3, wet=-8, name='vcM').mel('F#3:2 A3:2 | C#4:3 B3:1 | D4:2 B3:2 | A3:4 | B3:2 E4:2 | C#4:2 E4:2 | D4:2 F4:2 | E4:2 G4:2', 48, 78, leg=1.04), 48, 80)
cb = sc.add('cbs', lv=-24, pan=.4, wet=-10); cb0 = sc.add('cbs', lv=-30, pan=.4, wet=-9, name='cb0')
for b, d, c in al: (cb if 64 <= b < 128 else cb0).note(b, d, low(c, 28), 82 if 64 <= b < 128 else 60, 1.02) if b < 16 or b >= 64 else None
cb.exp((64, .6), (79.5, 1), (121, 1), (127.6, .1))
cp = sc.add('cbp', lv=-25.5, pan=.4, wet=-9); vp = sc.add('vcp', lv=-29, pan=.3, wet=-8)
for b, d, c in sel(16, 64):
    for k in np.arange(0, d, 2): p = low(c, 28); cp.note(b + k, .9, p if k == 0 else (p + 7 if (p + 7) % 12 in c.pcs else p), 80 - 10 * (k > 0)); vp.note(b + k + 1, .7, p + 12 + (7 if (p + 7) % 12 in c.pcs else 12), 60)
mo = sc.add('vlaf', lv=-25, pan=.1, wet=-10, lead=.5, name='vlaR'); mo2 = sc.add('vl2p', lv=-27, pan=-.1, wet=-8)
for b, d, ps, c in voices(sel(80, 120), 4, 57, 76):
    for k in range(int(d * 2)): p = ps[(0, 2, 1, 3, 2, 3, 1, 2)[k % 8]]; mo.note(b + k / 2, .46, p, 84 + 10 * (k % 4 == 0)); mo2.note(b + k / 2, .4, p, 80 + 14 * (k % 4 == 0))
# ---- ฮาร์ป ----
H = {k: sc.add('harp', lv=l, pan=-.48, wet=-6, name='hp' + k) for k, l in (('0', -24), ('1', -25.5), ('2', -25), ('3', -25), ('4', -26))}
def arp(t, b, d, c, v, step=.5, lo=43):
    ps = [p for p in range(lo, lo + 40) if p % 12 in c.pcs]; i0 = next(i for i, p in enumerate(ps) if p % 12 == c.bass) if c.bass in c.pcs else 0; sq = ps[i0:i0 + 5]
    for k in range(int(d / step)): t.note(b + k * step, 1.6, sq[(0, 1, 2, 3, 4, 3, 2, 1)[k % 8] % len(sq)], v + (12 if k == 0 else 4 if k % 4 == 0 else 0) - abs(k % 8 - 4))
for b, d, c in al: k, v, s, lo = ('0', 62, .5, 38) if b < 16 else ('1', 62, .5, 38) if b < 48 else ('2', 70, .5 if b < 64 else .25, 38 if b < 64 else 45) if b < 80 else ('3', 84, .25, 45) if b < 120 else ('4', 60, .5, 45); arp(H[k], b, d, c, v, s, lo)
D_ = [2, 4, 6, 7, 9, 11, 1]; gliss(sc, H['2'], 77.6, 80, [0, 2, 4, 7, 9], 48, 90, 44, 100); gliss(sc, H['3'], 118.6, 120, D_, 50, 93, 50, 104); gliss(sc, H['1'], 46.4, 48, D_, 50, 81, 34, 66)
# ---- คณะประสานเสียง ----
vh = voices(al, 4, 57, 78, top=78); ch = sc.add('choir', lv=-21.5, pan=0, wet=-3, wid=1.3, eq=[('hp', 160)]).pads([q for q in vh if 80 <= q[0] < 128], v=92, leg=1.04).exp((80, .9), (112, 1), (121, 1), (127.6, .06)); ch0 = sc.add('choir', lv=-26, pan=0, wet=-2, wid=1.3, eq=[('hp', 160)], name='ch2').pads([q for q in vh if 64 <= q[0] < 80], v=76, leg=1.05).exp((63.9, .1), (68, .5), (79.8, 1))
oh = sc.add('ooh', lv=-30, pan=0, wet=-1, wid=1.3).pads([q for q in vo if q[0] < 16 or q[0] >= 128], v=60, leg=1.1).exp((0, .2), (8, .8), (15, .5), (16, 0), (128, .3), (136, .8), (143, .3)); wp = sc.add('warm', lv=-30, pan=0, wet=-4).pads([q for q in vo if q[0] < 48 or q[0] >= 120], v=60, leg=1.1)
# ---- ทองเหลืองต่ำ + กระทบ ----
tb = sc.add('tb', lv=-24, pan=.32, wet=-6, eq=[('hs', 2500, .7, -3)]); tu = sc.add('tba', lv=-25, pan=.38, wet=-7)
for b, d, ps, c in voices(sel(80, 128), 3, 46, 62): [tb.note(b, d, p, 88, .97) for p in ps]; tu.note(b, d, low(c, 29), 90, .97)
for t in (tb, tu): t.exp((80, .85), (108, .8), (112, 1), (121, .95), (127.6, .06))
ti = sc.add('timp', lv=-23, pan=.05, wet=-6)
for k in range(28): ti.note(76.5 + k / 8, .3, 45, 26 + k * 2.6)
for b, d, c in sel(80, 122):
    p = low(c, 38); ti.note(b, 1.5, p, 102)
    if b >= 112: ti.note(b + 1.5, .5, p, 76); ti.note(b + 2, 1, p, 90)
    elif d == 4: ti.note(b + 2.5, .4, p, 66); ti.note(b + 3, .8, p, 80)
for k in range(16): ti.note(108 + k / 4, .3, 45, 40 + k * 3.4)
kt = sc.add('timp', kit=48, lv=-26, wet=-5, name='ฉาบ'); [kt.note(b, 4, 57 if b != 96 else 59, v) for b, v in ((80, 100), (96, 72), (112, 100), (116, 86), (120, 112))]
bl = sc.add('tbell', lv=-29, wet=-4, pan=.25, tune=False); [bl.note(b, 6, P(p), 80) for b, p in ((80, 'D5'), (120, 'D5'), (124, 'A4'))]
x = Bus(sc); x.at(0, tree(2.4, vol=.02)).at(76.4, swell(sc.T(80) - sc.T(76.4), .07)).at(109, swell(sc.T(112) - sc.T(109), .055)).at(120, tree(2.6, up=True, vol=.018, seed=8)).at(128, tree(2.2, vol=.012, seed=4)).at(80, drum(48, 1.6, .16)).at(112, drum(48, 1.6, .17)).at(120, drum(44, 2, .2))
if __name__ == '__main__':
    y, info, stems = mix(sc, 'title.wav', lufs=-16, rt=2.7, extra=[(x.y, -4)], air=2.5); print('L', round(sc.L, 3), 'lufs', round(loud(y), 2), 'peak', round(20 * np.log10(abs(y).max()), 2)); print('chord fit', np.round(chroma(y, sc, al), 2)); print('bands', bands(y)); look(y, 'title.png', [sc.T(q * 4) for q in (4, 12, 20, 28, 32)])
    table(sc, y, stems, [(0, 16, 'intro'), (16, 48, 'A1'), (48, 80, 'A2'), (80, 112, 'B'), (112, 128, 'C'), (128, 144, 'out')]); print('clash', clash(sc, al, skip=('fl1', 'fl2', 'fl3', 'ob1', 'cl', 'vA', 'vAf', 'vB', 'vBf', 'v2B', 'tp', 'fl4', 'cel2')))
