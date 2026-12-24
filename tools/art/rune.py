# วงเวทหน้าแรก: rune.svg (วงนอก อักษรรูน) + star.svg (ดาวเจ็ดแฉก) · ใช้: python3 rune.py <โฟลเดอร์ปลายทาง>
import math, random, sys
G = ['M2 0V16M2 2L8 0M2 7L8 5','M2 16V2L8 5V16','M2 0V16M2 4L7 8L2 12','M2 0V16M2 0L8 4M2 5L8 9','M2 16V0L7 4L2 8L8 16','M7 2L2 8L7 14','M1 1L9 15M9 1L1 15','M2 16V0L7 4L2 8','M2 0V16M8 0V16M2 5L8 10','M5 0V16M2 6L8 10','M6 1L2 5L6 9M5 7L9 11L5 15','M5 0V16M5 0L8 3M5 16L2 13','M5 0V16M5 7L1 1M5 7L9 1','M8 1L3 6L7 9L2 15','M5 0V16M5 0L1 5M5 0L9 5','M2 0V16M2 0L7 4L2 8L7 12L2 16','M1 16V0L5 5L9 0V16','M1 16V0L9 7M9 16V0L1 7','M5 2L9 8L5 14L1 8Z','M1 1V15L9 1V15Z','M1 16L8 7L5 2L2 7L9 16']
random.seed(7); D = sys.argv[1]; C = 200; f = lambda v: ('%.1f' % v).rstrip('0').rstrip('.')
P = lambda r, a: (C + r * math.cos(a), C + r * math.sin(a)); T = 2 * math.pi
head = lambda b: f"<svg xmlns='http://www.w3.org/2000/svg' width='800' height='800' viewBox='0 0 400 400'><defs><filter id='g' x='-10%' y='-10%' width='120%' height='120%'><feGaussianBlur stdDeviation='3.2'/></filter><g id='a' fill='none' stroke='#ffe3a3' stroke-linecap='round' stroke-linejoin='round'>{b}</g></defs><use href='#a' filter='url(#g)' opacity='.75'/><use href='#a'/></svg>"
b = "<circle cx='200' cy='200' r='190' stroke-width='2'/><circle cx='200' cy='200' r='185.500' stroke-width='.7'/><circle cx='200' cy='200' r='158' stroke-width='1.300'/>".replace('500','5').replace('300','3')
n = 28
for i in range(n):
    a = 360 * i / n; b += f"<path transform='rotate({f(a)} 200 200) translate(194.5 19.500) scale(1.08)' stroke-width='1.500' d='{random.choice(G)}'/>".replace('.500','.5')
t = ''
for i in range(112):
    a = T * i / 112; r = 150 if i % 4 else 145; x, y = P(155, a); u, v = P(r, a); t += f'M{f(x)} {f(y)}L{f(u)} {f(v)}'
b += f"<path stroke-width='.8' d='{t}'/>"
for i in range(7):
    x, y = P(190, T * i / 7 - T / 4); b += f"<circle cx='{f(x)}' cy='{f(y)}' r='6.5' stroke-width='1.400' fill='#1a1036'/><circle cx='{f(x)}' cy='{f(y)}' r='2.200' fill='#ffe3a3' stroke='none'/>".replace('.400','.4').replace('.200','.2')
open(D + '/rune.svg', 'w').write(head(b))
b = "<circle cx='200' cy='200' r='140' stroke-width='1.6'/><circle cx='200' cy='200' r='135.5' stroke-width='.6'/><circle cx='200' cy='200' r='64' stroke-width='1.2'/><circle cx='200' cy='200' r='59' stroke-width='.6'/>"
for k, w in ((3, 1.5), (2, .7)):
    p = [P(135, T * (i * k % 7) / 7 - T / 4) for i in range(7)]; b += f"<path stroke-width='{w}' d='M" + 'L'.join(f'{f(x)} {f(y)}' for x, y in p) + "Z'/>"
for i in range(7):
    a = T * i / 7 - T / 4; x, y = P(135, a); b += f"<circle cx='{f(x)}' cy='{f(y)}' r='5' stroke-width='1.2' fill='#1a1036'/>"
    x0, y0 = P(64, a + T / 14); x1, y1 = P(92, a + T / 14); xl, yl = P(74, a + T / 14 - .07); xr, yr = P(74, a + T / 14 + .07); b += f"<path stroke-width='.9' d='M{f(x0)} {f(y0)}L{f(xl)} {f(yl)}L{f(x1)} {f(y1)}L{f(xr)} {f(yr)}Z'/>"
open(D + '/star.svg', 'w').write(head(b))
