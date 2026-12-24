# เสียงที่ชุดเครื่องดนตรีไม่มี: กระดิ่งระยิบ (mark tree) ฉาบไล่เสียง ลมวูบขึ้น เบสตก ไทโกะ
from orc import *
def st(m, p=0): a = (p + 1) * np.pi / 4; return np.stack([m * np.cos(a), m * np.sin(a)], 1)
def tree(dur=2.2, n=34, up=False, vol=.05, seed=3):      # ระฆังราวไล่จากสูงลงต่ำ
    r = np.random.default_rng(seed); L = int((dur + 3) * SR); o = np.zeros((L, 2)); t = np.arange(int(2.6 * SR)) / SR
    for i in range(n):
        q = i / (n - 1); f = 2300 * 2 ** ((q if up else 1 - q) * 2.1) * (1 + r.normal() * .006); s = int((q ** .9 * dur + abs(r.normal()) * .012) * SR); a = vol * (.55 + .45 * r.random()); z = sum(g * np.sin(2 * np.pi * f * k * t + r.random() * 6) * np.exp(-t * d) for k, g, d in ((1, 1, 2.6), (2.756, .45, 5), (5.404, .18, 11)) if f * k < 20000)
        z[:24] *= np.linspace(0, 1, 24); z = st(a * z, -.7 + 1.4 * q); e = min(L, s + len(z)); o[s:e] += z[:e - s]
    return o
def swell(dur, vol=.2, f0=900, f1=9000, tail=2.6, seed=5):      # ฉาบรัวดังขึ้นแล้วสาด
    r = np.random.default_rng(seed); n = int(dur * SR); m = int(tail * SR); t = np.arange(n + m) / SR; o = np.zeros((n + m, 2)); env = np.where(t < dur, (t / dur) ** 2.6, np.exp(-(t - dur) * 2.2))
    for c in range(2):
        z = r.normal(size=n + m); a = sosfilt(butter(2, [3000, 14000], 'band', fs=SR, output='sos'), z); b = sosfilt(butter(2, [500, 3200], 'band', fs=SR, output='sos'), z); q = np.clip(t / dur, 0, 1); mt = sum(np.sin(2 * np.pi * f * (1 + c * .0007) * t + r.random() * 6) for f in (411, 587, 823, 1187, 1601, 2213, 3121, 4177, 5209)) / 9
        o[:, c] = (a * q * 1.2 + b * .55 + mt * .25) * env * (1 + .16 * np.sin(2 * np.pi * 11 * t + c)) * vol
    return o
def rise(dur, vol=.14, f0=240, f1=5200, seed=9):      # ลมวูบไล่ขึ้นก่อนเข้าท่อนใหญ่
    r = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / n; o = np.zeros((n, 2)); h = 512
    for c in range(2):
        z = r.normal(size=n); zi = np.zeros(2); y = np.zeros(n)
        for i in range(0, n, h): b, a = bq('hp', 60) if False else bpf(f0 * (f1 / f0) ** (t[i] ** 1.4), 1.6); y[i:i + h], zi = lfilter(b, a, z[i:i + h], zi=zi)
        o[:, c] = y * t ** 2.4 * vol
    o[-int(.02 * SR):] *= np.linspace(1, 0, int(.02 * SR))[:, None]; return o
def bpf(f, q): w = 2 * np.pi * min(f, 20000) / SR; al = np.sin(w) / 2 / q; a = np.array([1 + al, -2 * np.cos(w), 1 - al]); return np.array([al, 0, -al]) / a[0], a / a[0]
def drop(f0=95, f1=30, dur=2.6, vol=.5):      # เบสตก
    t = np.arange(int(dur * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-t * 5); p = 2 * np.pi * np.cumsum(f) / SR; z = np.tanh(1.6 * np.sin(p)) * np.exp(-t * 1.7) * vol; z[:96] *= np.linspace(0, 1, 96); return st(z)
def drum(f=62, dur=1.1, vol=.6, click=.35, bend=.55, noise=.3, seed=1, p=0):      # กลองใหญ่ไทโกะ: หนังหลายโหมด + เสียงไม้กระทบ
    r = np.random.default_rng(seed); t = np.arange(int(dur * SR)) / SR; z = 0
    for k, g, d in ((1, 1, 4.6), (1.594, .55, 7.5), (2.136, .36, 10), (2.653, .24, 13), (3.155, .16, 17), (4.06, .08, 22)): ph = 2 * np.pi * np.cumsum(f * k * (1 + bend * np.exp(-t * 38)) * (1 + r.normal() * .004)) / SR; z = z + g * np.sin(ph + r.random()) * np.exp(-t * d)
    n = r.normal(size=len(t)); z = z / 1.7 + noise * sosfilt(butter(2, [180, 1500], 'band', fs=SR, output='sos'), n) * np.exp(-t * 34) * 2 + click * sosfilt(butter(2, [1800, 6500], 'band', fs=SR, output='sos'), n) * np.exp(-t * 190) * 2.2; z = np.tanh(z * 1.25) / 1.1; z[:20] *= np.linspace(0, 1, 20); return st(z * vol, p)
def shake(dur=.09, vol=.1, f=(6000, 13000), seed=2, p=.35, dec=48): r = np.random.default_rng(seed); t = np.arange(int(dur * 2 * SR)) / SR; z = sosfilt(butter(2, f, 'band', fs=SR, output='sos'), r.normal(size=len(t))) * (np.exp(-t * dec) - np.exp(-t * 260)); return st(z * vol, p)
def gliss(sc, tr, b0, b1, scale, lo, hi, v0=46, v1=84, down=False):      # ฮาร์ปรูดสาย
    ps = [p for p in range(lo, hi + 1) if p % 12 in scale]; ps = ps[::-1] if down else ps; n = len(ps)
    for i, p in enumerate(ps): b = b0 + (b1 - b0) * i / n; tr.note(b, 1.6, p, v0 + (v1 - v0) * i / n)
class Bus:      # วางเสียงสังเคราะห์ตามจังหวะ
    def __init__(s, sc): s.sc, s.y = sc, np.zeros((int((sc.L + sc.tail) * SR), 2))
    def at(s, b, x, g=1.0, end=False):
        i = int(s.sc.T(b) * SR) - (len(x) if end else 0); a = max(0, i); e = min(len(s.y), i + len(x))
        if e > a: s.y[a:e] += x[a - i:e - i] * g
        return s
def look(y, f, T=None, hmax=12000):      # ภาพสเปกโตรแกรม + ความดัง (ไว้ตรวจด้วยตา)
    from PIL import Image, ImageDraw
    m = y.mean(1); w = 4096; h = max(256, len(m) // 1500); fr = np.lib.stride_tricks.sliding_window_view(m, w)[::h] * np.hanning(w); X = 20 * np.log10(np.abs(np.fft.rfft(fr, axis=1)) + 1e-6); fq = np.fft.rfftfreq(w, 1 / SR); q = np.geomspace(40, hmax, 420); ix = np.searchsorted(fq, q); Z = X[:, ix].T[::-1]; Z = np.clip((Z + 30) / 75, 0, 1); im = np.stack([Z ** 1.2, Z ** 2.2, .35 * Z + .3 * (1 - Z) * Z * 2], 2); im = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); l = loud(y, gate=False); W = im.width; px = [(i * W / len(l), 418 - (v + 45) * 5) for i, v in enumerate(l)]; d.line(px, fill=(120, 255, 160), width=2)
    for b in T or []: x = b / (len(m) / SR) * W; d.line([(x, 0), (x, 420)], fill=(90, 90, 140))
    im.save(f)
_sp = {}
def spic(p, v=90, seed=0, dur=.17, cel=True):      # เครื่องสายสั้นๆ แบบเด้งคันชัก (6 คันชักเพี้ยนกันนิด + เนื้อไม้ + เสียงยางสน)
    k = (p, v // 10, seed % 5, dur, cel)
    if k in _sp: return _sp[k]
    r = np.random.default_rng(p * 31 + (seed % 5) * 7 + v // 10); f0 = 440 * 2 ** ((p - 69) / 12); n = int((dur + .12) * SR); t = np.arange(n) / SR; o = np.zeros((n, 2))
    for i in range(7):
        f = f0 * 2 ** (r.normal() * 7 / 1200) * (1 + .006 * np.exp(-t * 60)); ph = (np.cumsum(f) / SR + r.random()) % 1; dt = f0 / SR; s = 2 * ph - 1; m = ph < dt; q = ph[m] / dt; s[m] -= q + q - q * q - 1; m = ph > 1 - dt; q = (ph[m] - 1) / dt; s[m] -= q * q + q + q + 1; d = int(r.random() * .007 * SR); s = np.concatenate([np.zeros(d), s[:n - d]]); a = (i / 6 * 1.4 - .7 + 1) * np.pi / 4; o[:, 0] += s * np.cos(a); o[:, 1] += s * np.sin(a)
    cut = min(9000, f0 * 3 + 900 + v * 22); o = eq(o / 7, [('lp', cut, .8), ('lp', cut * 1.7, .6), ('hp', max(40, f0 * .8), .7), ('pk', 280 if cel else 460, 1.4, 4), ('pk', 720 if cel else 1150, 1.6, 3), ('pk', 2600, 1.2, 3)]); e = (1 - np.exp(-t / .006)) * np.where(t < dur * .4, 1, np.exp(-(t - dur * .4) / (dur * .34))); ns = sosfilt(butter(2, [1400, 7000], 'band', fs=SR, output='sos'), r.normal(size=n)) * np.exp(-t * 75) * .16 * (v / 100); o = o * e[:, None] + ns[:, None]; o *= (v / 100) ** 1.6 * (1.25 if f0 < 130 else 1); o[-240:] *= np.linspace(1, 0, 240)[:, None]; _sp[k] = o; return o
def braam(f=36.7, dur=2.4, vol=.3, seed=3):      # แตรคำรามต่ำแบบหนังมหากาพย์
    r = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR; o = np.zeros((n, 2))
    for i in range(9):
        k = (1, 2, 2, 3, 4, 1, 2, 3, 4)[i]; ph = (np.cumsum(f * k * 2 ** (r.normal() * 9 / 1200) * (1 - .02 * np.exp(-t * 9))) / SR + r.random()) % 1; s = (2 * ph - 1) / k ** .6; a = (i / 8 * 1.6 - .8 + 1) * np.pi / 4; o[:, 0] += s * np.cos(a); o[:, 1] += s * np.sin(a)
    h = 512; zi = [np.zeros((2, 2)) for _ in range(2)]; y = np.zeros_like(o)
    for i in range(0, n, h):
        c = 160 + 2400 * np.exp(-((t[i] - .16) / .5) ** 2 if t[i] > .16 else -((t[i] - .16) / .09) ** 2) + 500 * np.exp(-t[i] * 1.2); z = o[i:i + h]
        for j in range(2): b, a = bq('lp', c, .9); z, zi[j] = lfilter(b, a, z, axis=0, zi=zi[j])
        y[i:i + h] = z
    e = (1 - np.exp(-t / .03)) * np.exp(-t * 1.25); y = np.tanh(y * e[:, None] * 1.1); y[-2400:] *= np.linspace(1, 0, 2400)[:, None]; return y * vol
class Spic:      # แนวเครื่องสายสั้น
    def __init__(s, sc, bus, p=0, g=.1, cel=True, seed=1): s.sc, s.b, s.p, s.g, s.cel, s.r = sc, bus, p, g, cel, np.random.default_rng(seed)
    def n(s, b, p, v=90, dur=.17): x = spic(int(p), int(np.clip(v + s.r.normal(0, 5), 20, 127)), int(s.r.integers(0, 5)), dur, s.cel); i = max(0, int((s.sc.T(b) + s.r.normal(0, .004)) * SR)); e = min(len(s.b.y), i + len(x)); s.b.y[i:e] += pan(x, s.p)[:e - i] * s.g
