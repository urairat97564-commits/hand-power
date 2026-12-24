# วงออร์เคสตราเล็กๆ: เขียนโน้ตเป็นข้อความ → FluidSynth (MuseScore General SoundFont, MIT) → มิกซ์ + ห้องเสียง + ลูปไร้รอยต่อ
import numpy as np, mido, subprocess, os, re, json, warnings, itertools, zlib
from scipy.io import wavfile
from scipy.ndimage import minimum_filter1d
from scipy.signal import fftconvolve, sosfilt, butter, lfilter, resample_poly
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore'); SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); SF = '/usr/share/sounds/sf2/MuseScore_General_Full.sf2'
PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def pc(s): return (PC[s[0]] + (1 if '#' in s else 0) - (1 if s[1:2] == 'b' else 0)) % 12
def P(s): m = re.match(r'^([A-G])(#|b)?(-?\d)$', s); return 12 * (int(m[3]) + 1) + PC[m[1]] + {'#': 1, 'b': -1, None: 0}[m[2]]
QUAL = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'maj7': (0, 4, 7, 11), 'sus4': (0, 5, 7), '7sus4': (0, 5, 7, 10), 'add9': (0, 4, 7, 14), 'madd9': (0, 3, 7, 14), 'maj9': (0, 4, 7, 11, 14), 'm9': (0, 3, 7, 10, 14), '6': (0, 4, 7, 9), 'm6': (0, 3, 7, 9), 'dim': (0, 3, 6), 'dim7': (0, 3, 6, 9), 'm7b5': (0, 3, 6, 10), 'aug': (0, 4, 8), '9': (0, 4, 7, 10, 14), '5': (0, 7), 'mmaj7': (0, 3, 7, 11), 'sus2': (0, 2, 7), '7b9': (0, 4, 7, 10, 13), '6/9': (0, 4, 7, 9, 14), 'maj7#11': (0, 4, 7, 11, 18)}
class Ch:      # คอร์ด 'Dm7/F'
    def __init__(s, t):
        m = re.match(r'^([A-G](?:#|b)?)((?:maj7#11|6/9|[a-z0-9#]*))(?:/([A-G](?:#|b)?))?$', t); assert m, t; s.t = t; s.root = pc(m[1]); s.q = QUAL[m[2]]; s.bass = pc(m[3]) if m[3] else s.root; s.pcs = [(s.root + i) % 12 for i in s.q]
def prog(t, beats):      # 'D:4 Bm7:2 A:2' หรือ 'D | Bm7 A |' (แบ่งห้องเท่ากัน) → [(จังหวะ, ยาว, Ch)]
    out, b = [], 0.0
    for bar in [x.strip() for x in t.split('|') if x.strip()]:
        toks = bar.split(); n = len(toks)
        for k in toks:
            if ':' in k: k, d = k.split(':'); d = float(d)
            else: d = beats / n
            if k == '%': out[-1] = (out[-1][0], out[-1][1] + d, out[-1][2])
            else: out.append((b, d, Ch(k)))
            b += d
    return out
def voices(pr, n, lo, hi, top=None, gap=12):      # แยกเสียงประสาน n แนว เดินน้อยที่สุดจากคอร์ดก่อน
    prev, out = None, []
    for b, d, c in pr:
        need = list(dict.fromkeys(c.pcs)); cand = [p for p in range(lo, hi + 1) if p % 12 in need]; best = None
        for co in itertools.combinations(cand, n):
            pcs = {p % 12 for p in co}; miss = len([x for x in need[:4] if x not in pcs]); third = 0 if (len(need) < 3 or need[1] in pcs) else 6
            sp = sum(max(0, co[i + 1] - co[i] - gap) * 2 + (4 if co[i + 1] - co[i] < 2 else 0) + (3 if co[0] < 52 and co[1] - co[0] < 5 else 0) for i in range(n - 1))
            mv = sum(abs(a - q) for a, q in zip(co, prev)) if prev else abs(sum(co) / n - (lo + hi) / 2) * 2
            s = mv + 5 * miss + third * 2 + sp + (max(0, co[-1] - top) * 3 if top else 0)
            if best is None or s < best[0]: best = (s, co)
        prev = best[1]; out.append((b, d, list(prev), c))
    return out
def mel(t):      # 'A4:1 | D5:1.5 E5:.5 -:1' → [(จังหวะ, ยาว, โน้ต, เน้น)] ('>' ข้างหน้า = เน้น, '~' = เบา)
    out, b = [], 0.0
    for k in t.replace('|', ' ').split():
        p, d = k.split(':'); d = float(d); ac = 0
        while p[0] in '>~': ac += 1 if p[0] == '>' else -1; p = p[1:]
        if p != '-':
            for q in p.split('+'): out.append((b, d, P(q), ac))
        b += d
    out.append((b, 0, None, 0)); return out
I = json.load(open(HERE + '/inst.json'))
def presets():
    s = open(HERE + '/probe.py').read(); a = s.index('I={'); b = s.index('}\ndef run'); return eval(s[a + 2:b + 1])
PRE = presets()
class Score:
    def __init__(s, bpm, bars, beats=4, tail=6.0, seed=1):
        s.bpm, s.bars, s.beats, s.tail = bpm, bars, beats, tail; s.tr = []; s.rng = np.random.default_rng(seed); s.map = [(0.0, bpm)]
    def tempo(s, *m): s.map = [(0.0, s.bpm)] + list(m)      # (จังหวะ, bpm) ไล่ความเร็วเป็นเส้นตรงระหว่างจุด
    def T(s, b):      # จังหวะ → วินาที
        t, i = 0.0, 0; M = s.map
        while True:
            b0, v0 = M[i]; last = i + 1 >= len(M); b1, v1 = (1e9, v0) if last else M[i + 1]; e = min(b, b1); x = e - b0
            if last or v1 == v0: t += x * 60 / v0
            else: k = (v1 - v0) / (b1 - b0); t += 60 / k * np.log((v0 + k * x) / v0)
            if b <= b1: return t
            i += 1
    @property
    def L(s): return s.T(s.bars * s.beats)
    def add(s, inst, **k): t = Track(s, inst, **k); s.tr.append(t); return t
class Track:
    def __init__(s, sc, inst, lv=-24, pan=0, wet=-9, eq=(), hum=.007, lead=.75, name=None, wid=1.0, kit=None, tune=True):
        s.sc, s.inst, s.lv, s.pan, s.wet, s.eq, s.hum, s.lead, s.name, s.wid, s.kit = sc, inst, lv, pan, wet, eq, hum, lead, name or inst, wid, kit; s.n = []; s.x = []; s.cents = 0 if kit or not tune or abs(I[inst]['cents']) > 60 else -I[inst]['cents']
    def note(s, b, d, p, v=80, leg=1.0): s.n.append((b, d * leg, p, v)); return s
    def mel(s, t, at=0, v=80, tr=0, leg=1.0, ac=12, shape=True):      # ทำนอง: เน้นจังหวะแรก โน้ตสูงดังขึ้นนิด (หายใจแบบคนเล่น)
        ns = mel(t) if isinstance(t, str) else t; ps = [q[2] for q in ns if q[2]]; m = sum(ps) / max(1, len(ps)) if ps else 60
        for b, d, p, a in ns:
            if p is None: continue
            s.note(at + b, d, p + tr, v + a * ac + (np.clip((p - m) * .8, -8, 8) + (3 if abs(b % s.sc.beats) < .01 else 0) if shape else 0), leg)
        return s
    def pads(s, vo, at=0, v=70, idx=None, leg=1.02, tr=0):
        for b, d, ps, c in vo:
            for i, p in enumerate(ps):
                if idx is None or i in idx: s.note(at + b, d, p + tr, v, leg)
        return s
    def exp(s, *pts): s.x += list(pts); return s      # (จังหวะ, ความดัง 0..1)
    def render(s, i):
        sc = s.sc; b, pr, _ = PRE[s.inst] if not s.kit else (0, s.kit, 0); ch = 9 if s.kit else 0; ev = []; lat = 0 if s.kit else min(.24, I[s.inst]['att'] / 1000) * s.lead
        for bb, d, p, v in s.n:
            j = sc.rng.normal(0, s.hum); t0 = max(0.0, sc.T(bb) + .5 - lat + j); t1 = max(t0 + .03, sc.T(bb + d) + .5 - lat * .6 + j); vv = int(np.clip(v + sc.rng.normal(0, 3), 8, 127)); ev += [(t0, 1, p, vv), (t1, 0, p, 0)]
        m = mido.MidiFile(ticks_per_beat=9600); t = mido.MidiTrack(); m.tracks.append(t); t.append(mido.MetaMessage('set_tempo', tempo=500000, time=0)); al = []
        al += [(0, -3, mido.Message('control_change', channel=ch, control=0, value=b)), (0, -2, mido.Message('program_change', channel=ch, program=pr))]
        if abs(s.cents) > .5: al.append((0, -1, mido.Message('pitchwheel', channel=ch, pitch=int(np.clip(s.cents / 200 * 8192, -8191, 8191)))))
        if s.x:
            xs = sorted(s.x); T = [sc.T(q[0]) + .5 for q in xs]; V = [q[1] for q in xs]; al += [(max(0, q), -1, mido.Message('control_change', channel=ch, control=11, value=int(np.clip(127 * np.sqrt(np.interp(q, T, V)), 0, 127)))) for q in np.arange(0, sc.L + .6, .03)]
        for tt, on, p, v in ev: al.append((tt, on, mido.Message('note_on' if on else 'note_off', channel=ch, note=int(p), velocity=v)))
        al.sort(key=lambda q: (round(q[0], 5), q[1])); last = 0
        for tt, _, msg in al: k = int(round(tt * 19200)); t.append(msg.copy(time=max(0, k - last))); last = max(last, k)
        t.append(mido.MetaMessage('end_of_track', time=int(sc.tail * 19200))); f = f'{HERE}/_r{os.getpid()}_{i}'; m.save(f + '.mid')
        subprocess.run(['fluidsynth', '-ni', '-q', '-F', f + '.wav', '-r', str(SR), '-O', 'float', '-R', '0', '-C', '0', '-g', '1.0', '-o', 'synth.polyphony=512', '-o', 'synth.dynamic-sample-loading=1', SF, f + '.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        _, x = wavfile.read(f + '.wav'); os.remove(f + '.wav'); os.remove(f + '.mid'); x = x.astype(np.float64); x = np.stack([x, x], 1) if x.ndim == 1 else x; x = x[int(.5 * SR):] if True else x; n = int((sc.L + sc.tail) * SR); x = x[:n]; return np.pad(x, ((0, n - len(x)), (0, 0)))
def bq(kind, f, q=.707, db=0):
    A = 10 ** (db / 40); w = 2 * np.pi * f / SR; c, s_ = np.cos(w), np.sin(w); al = s_ / 2 / q; r = 2 * np.sqrt(A) * al
    B = {'pk': ([1 + al * A, -2 * c, 1 - al * A], [1 + al / A, -2 * c, 1 - al / A]), 'hs': ([A * ((A + 1) + (A - 1) * c + r), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - r)], [(A + 1) - (A - 1) * c + r, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - r]), 'ls': ([A * ((A + 1) - (A - 1) * c + r), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - r)], [(A + 1) + (A - 1) * c + r, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - r]), 'hp': ([(1 + c) / 2, -(1 + c), (1 + c) / 2], [1 + al, -2 * c, 1 - al]), 'lp': ([(1 - c) / 2, 1 - c, (1 - c) / 2], [1 + al, -2 * c, 1 - al])}[kind]
    b, a = np.array(B[0]), np.array(B[1]); return b / a[0], a / a[0]
def eq(x, L):
    from scipy.signal import tf2sos
    return sosfilt(np.concatenate([tf2sos(*bq(*e)) for e in L]), x, axis=0) if len(L) else x
KW = [('hs', 1500, .707, 4.0), ('hp', 38, .5)]
def kw(x):
    from scipy.signal import tf2sos
    return sosfilt(np.concatenate([tf2sos(*bq(*e)) for e in KW]), x, axis=0)
def enp(x): h = SR // 10; y = kw(x); k = len(y) // h; return (y[:k * h] ** 2).reshape(k, h, -1).sum((1, 2)) / h      # พลังงานทุก 0.1 วิ
def loud(x, gate=True): return ldp(enp(x), gate)
def ldp(e, gate=True):      # ความดังแบบ LUFS (เฉพาะช่วงที่มีเสียง)
    c = np.concatenate([[0], np.cumsum(e)]); z = (c[4:] - c[:-4]) / 4; l = -.691 + 10 * np.log10(z + 1e-12); m = l > -60
    if not m.any(): return -99
    th = -.691 + 10 * np.log10(z[m].mean()) - 10; m &= l > th; return -.691 + 10 * np.log10(z[m].mean()) if gate else l
def hall(rt=2.4, pre=.018, bright=1.0, seed=7, er=.5):      # ห้องเสียง: หางแยกย่านความถี่ + เสียงสะท้อนแรก
    r = np.random.default_rng(seed); n = int(SR * min(6, rt * 1.7)); t = np.arange(n) / SR; out = np.zeros((n + int(pre * SR), 2)); fs = [90, 180, 355, 710, 1400, 2800, 5600, 11000]; k = [1.18, 1.15, 1.08, 1.0, .92, .76 * bright, .52 * bright, .3 * bright]; g = [.9, 1, 1, 1, .92, .74, .45 * bright, .2 * bright]
    com = r.normal(size=n)
    for i in range(9):
        lo = 0 if i == 0 else fs[i - 1]; hi = None if i == 8 else fs[i]; q = min(i, 7); sos = butter(3, hi, 'low', fs=SR, output='sos') if not lo else butter(3, lo, 'high', fs=SR, output='sos') if hi is None else butter(2, [lo, hi], 'band', fs=SR, output='sos')
        for c in range(2):
            z = r.normal(size=n) + (com * .8 if i < 2 else 0); z = sosfilt(sos, z); out[int(pre * SR):, c] += g[q] * z * 10 ** (-3 * t / (rt * k[q])) * (1 - np.exp(-t / .018))
    out /= np.sqrt((out ** 2).sum() / 2); E = np.zeros_like(out)
    for c in range(2):
        for j in range(11): d = .007 + .068 * (j + r.random()) / 11; E[int(d * SR), c] += (1 if r.random() < .5 else -1) * .8 * np.exp(-d / .045)
    E = eq(E, [('lp', 5200), ('hp', 180)]); E /= np.sqrt((E ** 2).sum() / 2); return out + er * E
def pan(x, p, wid=1.0):      # ย้ายตำแหน่งแบบวงดนตรี: ยุบความกว้างก่อน แล้วเลื่อนซ้ายขวา (กำลังรวมคงที่)
    m, s = (x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2 * wid; l, r = m + s, m - s; a = (p + 1) * np.pi / 4; gl, gr = np.cos(a) * 1.414, np.sin(a) * 1.414
    return np.stack([l * min(1.25, gl) + (r * max(0, -p) * .25), r * min(1.25, gr) + (l * max(0, p) * .25)], 1)
def comp(x, th=-16, ratio=2, at=.02, rl=.25, knee=6):      # บีบเบาๆ ให้วงกลมกลืน
    e = np.sqrt((x ** 2).max(1) + 1e-12); h = 48; e = np.maximum.reduceat(e, np.arange(0, len(e), h)); g = np.zeros(len(e)); y = 0.0; ka, kr = np.exp(-h / SR / at), np.exp(-h / SR / rl)
    db = 20 * np.log10(e + 1e-9); ov = db - th; r = np.where(ov < -knee / 2, 0, np.where(ov > knee / 2, ov * (1 / ratio - 1), (1 / ratio - 1) * (ov + knee / 2) ** 2 / (2 * knee)))
    for i in range(len(r)): k = ka if r[i] < y else kr; y = k * y + (1 - k) * r[i]; g[i] = y
    return x * (10 ** (np.interp(np.arange(len(x)), np.arange(len(g)) * h + h / 2, g) / 20))[:, None]
def limit(x, ceil=-1.2, look=.004, rl=.12):
    c = 10 ** (ceil / 20); a = np.abs(x).max(1); g = np.minimum(1, c / (a + 1e-9)); n = int(look * SR); from_ = minimum_filter1d(g, 2 * n + 1, mode='nearest'); k = np.exp(-1 / SR / rl); h = 32; m = np.minimum.reduceat(from_, np.arange(0, len(from_), h)); y = 1.0; o = np.zeros(len(m)); k = k ** h
    for i in range(len(m)): y = min(m[i], 1 - (1 - y) * k); o[i] = y
    o = np.repeat(o, h)[:len(x)]; w = np.hanning(2 * (n // 2) + 1); w /= w.sum(); o = np.minimum(np.convolve(np.pad(o, n // 2, mode='edge'), w, 'valid'), 1); return np.clip(x * o[:, None], -c, c)
def mix(sc, out, lufs=-16, loop=True, rt=2.4, bright=1.0, extra=None, glue=(-18, 1.7), air=0, low=0, save_stems=False, th=4):
    n = int((sc.L + sc.tail) * SR); dry = np.zeros((n, 2)); snd = np.zeros((n, 2)); info = []; stems = {}
    def one(q):
        i, t = q; x = t.render(i); x = eq(x, t.eq) if t.eq else x; l = loud(x)
        if l < -90: return t, None, l, None
        x = pan(x * 10 ** ((t.lv - l) / 20), t.pan, t.wid).astype(np.float32); return t, x, l, enp(x)
    with ThreadPoolExecutor(th) as ex:
        for t, x, l, e in ex.map(one, enumerate(sc.tr)):
            if x is None: print('!! เงียบ', t.name); continue
            dry += x; snd += x * 10 ** (t.wet / 20); info.append((t.name, t.lv, round(l, 1), len(t.n))); stems[t.name] = e
    for q in extra or []:      # (เสียงสังเคราะห์, ห้องเสียง dB[, ความดังเป้าหมาย, ชื่อ])
        x, w = q[0], q[1]; x = np.pad(x[:n], ((0, max(0, n - len(x))), (0, 0)))
        if len(q) > 2: x = x * 10 ** ((q[2] - loud(x)) / 20); stems[q[3]] = enp(x)
        dry += x; snd += x * 10 ** (w / 20)
    ir = hall(rt, bright=bright); wet = np.stack([fftconvolve(snd[:, c], ir[:, c])[:n] for c in range(2)], 1); y = dry + eq(wet, [('hp', 110)]); y = eq(y, [('hp', 30), ('pk', 320, .8, -1.5), ('hs', 9000, .7, air), ('ls', 110, .7, low)])
    if loop:
        k = int(round(sc.L * SR)); z = y[:k].copy(); tl = y[k:]; m = min(len(tl), k); z[:m] += tl[:m]; y = z; zz = np.concatenate([y, y]); g = 10 ** ((lufs + 2 - loud(y)) / 20); zz = limit(comp(zz * g, *glue)); y = zz[k:]; y *= 10 ** ((lufs - loud(y)) / 20); y = limit(np.concatenate([y, y]))[k:]
    else: g = 10 ** ((lufs + 1 - loud(y)) / 20); y = limit(comp(y * g, *glue)); y *= 10 ** ((lufs - loud(y)) / 20); y = limit(y); e = np.ones(len(y)); f = int(.8 * SR); e[-f:] = np.linspace(1, 0, f) ** 1.5; y = y * e[:, None]
    wavfile.write(out, SR, (y * 32767).astype(np.int16)); return y, info, stems
def chroma(y, sc, pr):      # ตรวจว่าเสียงจริงตรงกับคอร์ดที่เขียนไหม: สัดส่วนพลังงานที่อยู่ในคอร์ด/บันไดเสียง
    m = y.mean(1); r = []
    for b, d, c in pr:
        a, e = int(sc.T(b) * SR), int(sc.T(b + d) * SR); s = m[a:e]; X = np.abs(np.fft.rfft(s * np.hanning(len(s)), 1 << 17)) ** 2; f = np.fft.rfftfreq(1 << 17, 1 / SR); w = (f > 55) & (f < 2000); k = np.round(69 + 12 * np.log2(f[w] / 440)).astype(int) % 12; h = np.bincount(k, X[w], 12); r.append(h[list(set(c.pcs + [c.bass]))].sum() / h.sum())
    return np.array(r)

def bands(y):      # สมดุลย่านเสียงเทียบ 1 kHz (อ็อกเทฟ)
    X = np.zeros(8193); m = y.mean(1)
    for i in range(0, len(m) - 16384, 16384 * 4): X += np.abs(np.fft.rfft(m[i:i + 16384] * np.hanning(16384))) ** 2
    f = np.fft.rfftfreq(16384, 1 / SR); o = {c: 10 * np.log10(X[(f >= c / 1.414) & (f < c * 1.414)].sum() + 1e-9) for c in (31, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000)}; return ' '.join(f'{c}:{v - o[1000]:+.0f}' for c, v in o.items())
def clash(sc, pr, skip=(), mind=.9):      # โน้ตยาวที่ไม่อยู่ในคอร์ด หรือชนกันครึ่งเสียง
    r = []
    for b, d, c in pr:
        ok = set(c.pcs + [c.bass])
        for t in sc.tr:
            if t.name in skip or t.kit: continue
            for nb, nd, p, v in t.n:
                ov = min(nb + nd, b + d) - max(nb, b)
                if ov >= mind and p % 12 not in ok and nb >= b - .01: r.append(f"{int(b // sc.beats)}.{nb - b:.1f} {c.t} {t.name} {['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B'][p % 12]}{p // 12 - 1}x{nd:.1f}")
    return r
def table(sc, y, stems, secs):
    Y = enp(y)
    for a, b, n in secs:
        i, e = int(sc.T(a) * 10), int(sc.T(b) * 10); r = [(k, ldp(v[i:e])) for k, v in stems.items()]; r = [q for q in r if q[1] > -45]
        print(f"{n.ljust(6)} all {ldp(Y[i:e]):.1f} | " + ' '.join(f'{k}:{l:.0f}' for k, l in sorted(r, key=lambda q: -q[1])))
