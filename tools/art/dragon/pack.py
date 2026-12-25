# รวมเป็นไฟล์ของเกม: pack.py lo|hi ที่เก็บ [tex] · ภาพ dragon_<l|h>c.webp (สี) x y (แนวตั้งฉาก) e (เรืองไฟ) k (ร่อง) + dragon_<l|h>.bin
import sys, json, numpy as np
from PIL import Image
D = '/tmp/claude-0/s/788251548947/scratchpad/dr/m/'; hi = sys.argv[1] == 'hi'; nm = sys.argv[1]; x = 'h' if hi else 'l'; out = sys.argv[2]
GV = np.dtype([('p', 'f4', 3), ('n', 'f4', 3), ('uv', 'f4', 2), ('reg', 'i4'), ('b', 'i4', 4), ('w', 'f4', 4), ('ao', 'f4'), ('fx', 'f4')])
GS = np.dtype([('p', 'f4', 3), ('n', 'f4', 3), ('t', 'f4', 3), ('c', 'f4', 3), ('w', 'f4'), ('L', 'f4'), ('lift', 'f4'), ('h', 'f4'), ('id', 'f4'), ('b', 'i4', 4), ('bw', 'f4', 4), ('ao', 'f4'), ('hot', 'f4')])
GF = np.dtype([('p', 'f4', 3), ('d', 'f4', 3), ('len', 'f4'), ('wid', 'f4'), ('seed', 'f4'), ('k', 'f4'), ('b', 'i4', 4), ('bw', 'f4', 4)])
d = open(D + nm + '.geo', 'rb').read(); nG, nT, nS, sz = np.frombuffer(d, 'i4', 4); o = 16; G = np.frombuffer(d, GV, nG, o); o += nG * GV.itemsize; T = np.frombuffer(d, 'i4', nT * 3, o).reshape(-1, 3); o += nT * 12; S = np.frombuffer(d, GS, nS, o); o += nS * GS.itemsize; nb, nF, fz = np.frombuffer(d, 'i4', 3, o); o += 12; assert fz == GF.itemsize; F = np.frombuffer(d, GF, nF, o)
a = open(D + nm + '.atl', 'rb').read(); aV, aT, R, _ = np.frombuffer(a, 'i4', 4); o = 16; AV = np.frombuffer(a, 'f4', aV * 10, o).reshape(-1, 10); o += aV * 40; AF = np.frombuffer(a, 'i4', aT * 3, o).reshape(-1, 3); o += aT * 12; RC = np.frombuffer(a, 'f4', 133, o).reshape(19, 7); o += 532; SRC = np.frombuffer(a, 'i4', aV, o)
MAT = [0, 1, 1, 1, 7, 4, 3, 1, 2, 2, 2, 2, 2, 8, 4, 6, 5, 2, 9]
pt = T[G['reg'][T[:, 0]] > 0]; u, inv = np.unique(pt, return_inverse=True); Q = G[u]; r = RC[Q['reg']]; uvP = r[:, 1:3] + r[:, 3:5] * Q['uv'][:, :1] + r[:, 5:7] * Q['uv'][:, 1:]
V = np.concatenate([G[SRC], Q]); uv = np.concatenate([AV[:, 6:8], uvP]) / R; F2 = np.concatenate([AF, inv.reshape(-1, 3) + aV]); mat = np.array(MAT)[V['reg']]
# เรียงหน้าใหม่ให้การ์ดจอวาดเร็ว (แคชจุดยอด) แล้วเรียงจุดตามลำดับใช้งาน
def vcache(F, nV, K=24):
    from collections import deque
    adj = [[] for _ in range(nV)]; [adj[v].append(t) for t, f in enumerate(F.tolist()) for v in f]; live = [len(x) for x in adj]; done = [False] * len(F); ct = [0] * nV; ts = K + 1; dead = []; cur = 0; outF = []; f = 0; FL = F.tolist()
    while f >= 0:
        cand = []
        for t in adj[f]:
            if not done[t]:
                done[t] = True; outF.append(FL[t])
                for v in FL[t]:
                    dead.append(v); cand.append(v); live[v] -= 1
                    if ts - ct[v] > K: ct[v] = ts; ts += 1
        best, m = -1, -1
        for v in cand:
            if live[v] > 0:
                p = ts - ct[v] if ts - ct[v] + 2 * live[v] <= K else 0
                if p > m: m, best = p, v
        if best < 0:
            while dead:
                v = dead.pop()
                if live[v] > 0: best = v; break
            else:
                while cur < nV and live[cur] <= 0: cur += 1
                best = cur if cur < nV else -1
        f = best
    return np.array(outF)
F2 = vcache(F2, len(V)); _, first = np.unique(F2.ravel(), return_index=True); order = F2.ravel()[np.sort(first)]; rm = np.full(len(V), -1); rm[order] = np.arange(len(order)); F2 = rm[F2]; V = V[order]; uv = uv[order]; mat = mat[order]
PS = 5.4; n = len(V); assert n < 65536 and np.abs(V['p']).max() < PS
fx = np.where(mat == 2, np.clip(V['fx'], 0, 1), 0); pos = np.zeros((n, 4), 'i2'); pos[:, :3] = np.round(V['p'] / PS * 32767); pos[:, 3] = mat * 256 + np.round(fx * 255).astype(int)
def qw(w): q = np.floor(w * 255 + .5).astype(int); q[np.arange(len(q)), q.argmax(1)] += 255 - q.sum(1); return q.astype('u1')
nrm = np.zeros((n, 4), 'i1'); nn = V['n'] / np.linalg.norm(V['n'], axis=1, keepdims=True); nrm[:, :3] = np.round(nn * 127); nrm[:, 3] = np.round(np.clip(V['ao'], 0, 1) * 127); tx = np.round(np.clip(uv, 0, 1) * 65535).astype('u2'); W = V['w'] / V['w'].sum(1, keepdims=True)
sec = []; head = {}; off = 0
def add(k, b):
    global off
    b = b.tobytes(); b += b'\0' * (-len(b) % 4); head[k] = off; sec.append(b); off += len(b)
add('P', pos); add('N', nrm); add('T', tx); add('B', V['b'].astype('u1')); add('W', qw(W)); add('I', F2.astype('u2'))
sp = np.zeros((nS, 3), 'i2'); sp[:] = np.round(S['p'] / PS * 32767); add('sP', sp); fr = np.zeros((nS, 6), 'i1'); fr[:, :3] = np.round(S['n'] * 127); fr[:, 3:] = np.round(S['t'] * 127); add('sF', fr); dm = np.stack([S['w'], S['L'], S['h'], S['lift']], 1) * [65535 / .4, 65535 / .6, 65535 / .15, 65535 / 1.5]; assert dm.max() < 65535 and dm.min() >= -3000, (dm.max(0), dm.min(0)); add('sD', np.round(np.clip(dm, 0, 65535)).astype('u2')); cc = np.concatenate([np.sqrt(np.clip(S['c'], 0, 1)), S['hot'][:, None], S['ao'][:, None], S['id'][:, None]], 1); add('sC', np.round(np.clip(cc, 0, 1) * 255).astype('u1')); add('sB', S['b'].astype('u1')); add('sW', qw(S['bw'] / S['bw'].sum(1, keepdims=True)))
add('fA', np.concatenate([F['p'], F['d'], F['len'][:, None], F['wid'][:, None], F['seed'][:, None], F['k'][:, None]], 1).astype('f4')); add('fB', F['b'].astype('u1')); add('fW', qw(F['bw'] / F['bw'].sum(1, keepdims=True)))
r = RC[16]; J = dict(v=3, nV=n, nT=len(F2), nS=int(nS), nF=int(nF), nB=int(nb), PS=PS, sr=[round(float(z) / R, 6) for z in r[1:]], o=head, rest=json.load(open(D + 'rest.json'))); js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
open(f'{out}/dragon_{x}.bin', 'wb').write(np.array([0x4e475244, len(js)], 'u4').tobytes() + js + b''.join(sec))
if len(sys.argv) > 3:
    raw = open(D + nm + '.raw', 'rb').read(); A = np.frombuffer(raw, 'u1', R * R * 7, 4).reshape(R, R, 7); qc, qg = (82, 76) if hi else (80, 74)
    Image.fromarray(A[..., :3]).save(f'{out}/dragon_{x}c.webp', quality=qc, method=6)
    for i, k in ((3, 'x'), (4, 'y'), (5, 'e'), (6, 'k')): Image.fromarray(np.repeat(A[..., i][..., None], 3, 2)).save(f'{out}/dragon_{x}{k}.webp', quality=qg, method=6)      # x y = แนวตั้งฉาก e = เรืองไฟ k = ร่อง
import os; print(nm, 'verts', n, 'tris', len(F2), 'scales', nS, 'flames', nF, {f: os.path.getsize(f'{out}/{f}') for f in sorted(os.listdir(out)) if f.startswith('dragon_' + x)})
