# ส่งออกมือตัวละคร c: art/hand{c}_h.bin (ละเอียด) + _l.bin (เบา) · export.py c โฟลเดอร์ปลายทาง [blend]
import sys, os, json, json, struct; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; from mathutils.bvhtree import BVHTree; from spec import *; from sculpt import *; from cage import *; from rig import *; import parts
c = int(sys.argv[1]); out = sys.argv[2]; h = Hand(c); os.makedirs('o', exist_ok=True)
for hi in (1, 0):
    ck = f'o/cache{c}{hi}.npz'
    if not os.path.exists(ck) or max(os.path.getmtime(f) for f in ('spec.py', 'sculpt.py', 'cage.py')) > os.path.getmtime(ck):
        POSE['grip'] = (json.load(open('grip.json'))[int(sys.argv[1])]['f'], 1.5); bpy.ops.wm.read_factory_settings(use_empty=True); s = sculpt(h); o, T = cage(h, s, parts.HEM.get(c)); q, N, C = fit(h, o, T, s, hi); np.savez(ck, SP=co(s), SF=np.array([tuple(p.vertices) for p in s.data.polygons if len(p.vertices) == 4]), P=co(q), F=np.array([tuple(p.vertices) for p in q.data.polygons]), N=N, C=C)
    bpy.ops.wm.read_factory_settings(use_empty=True); Z = np.load(ck); T = BVHTree.FromPolygons([tuple(p) for p in Z['SP']], [tuple(map(int, f)) for f in Z['SF']]); q = obj('q', Z['P'], Z['F']); S = parts.build(h, q, T, Z['N'], Z['C'], hi)
    P = np.concatenate([L['P'] for L in S.L]); N = np.concatenate([L['N'] for L in S.L]); I = np.concatenate([L['I'] for L in S.L]); W = np.concatenate([L['w'] for L in S.L]); M = np.concatenate([L['mul'] for L in S.L]); SLt = np.concatenate([np.full(len(L['P']), L['slot']) for L in S.L]); K = np.zeros(len(P)); D = np.zeros((len(P), 3)); tri_ = []; ed = []; n = 0; it = 1; ref = []
    for L in S.L:
        for f in L['F']:
            for a, b, d in [(f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1)]:
                g = np.cross(L['P'][b] - L['P'][a], L['P'][d] - L['P'][a]); tri_.append((a + n, b + n, d + n) if g @ (L['N'][a] + L['N'][b] + L['N'][d]) >= 0 else (a + n, d + n, b + n))
        m = L.get('mush')
        if m: m_ = len(L['P']); K[n:n + m_] = m.k[:, 0]; D[n:n + m_] = m.d; it = m.it; e = m.E[(m.k[m.E[:, 0], 0] > 0) | (m.k[m.E[:, 1], 0] > 0)]; ed.append(e + n)
        n += len(L['P'])
    ed = np.concatenate(ed); tri_ = np.array(tri_); w8 = np.round(W * 255).astype(int); w8[:, 0] += 255 - w8.sum(1); mk = (K[tri_] > 0).any(1); tri_ = np.concatenate([tri_[mk], tri_[~mk]])      # สามเหลี่ยมในเขตเกลาอยู่ต้นรายการ
    assert len(P) < 65536 and (w8 >= 0).all() and np.abs(P).max() < 32
    H = dict(nv=len(P), ni=len(tri_) * 3, ne=len(ed), nz=int(mk.sum()), it=it, slot=parts.SLOT, C=[[round(float(x), 4) for x in h.at_(f, s)] for f in h.D for s in f.S], d=[[[round(float(x), 5) for x in v] for v in f.d] for f in h.D], b=[[[round(float(x), 5) for x in v] for v in f.b] for f in h.D], gem=[[g[0], g[1]] + [float(x) for x in g[2:-1]] + [g[-1]] for g in S.G])
    J = json.dumps(H, separators=(',', ':')).encode(); J += b' ' * (-len(J) % 4); B = [struct.pack('<4sI', b'HND1', len(J)), J]
    for a, t in ((P * 1000, '<i2'), (D * 1000, '<i2'), (ed, '<u2'), (tri_, '<u2'), (N * 127, 'i1'), (I, 'u1'), (w8, 'u1'), (SLt, 'u1'), (np.clip(M * 200, 0, 255), 'u1'), (K * 255, 'u1')): b = np.round(a).astype(t).tobytes(); B.append(b + b'\0' * (-len(b) % 4))
    open(f'{out}/hand{c}_{"lh"[hi]}.bin', 'wb').write(b''.join(B)); print(c, hi, 'verts', len(P), 'tris', len(tri_), 'zone', int((K > 0).sum()), 'edges', len(ed), 'kB', round(sum(map(len, B)) / 1024))
    json.dump({nm: np.concatenate([skin(h, L['P'], L['N'], L['I'], L['w'], POSE[nm], L.get('mush'))[0] for L in S.L]).round(4).tolist() for nm in ('fist', 'point', 'rest')}, open(f'o/ref{c}{hi}.json', 'w'))
    if hi and len(sys.argv) > 3:
        m = parts.mesh(f'hand{c}', S, h); q.hide_viewport = True; bpy.data.objects.remove(q); r, names = armature(h, m, I, W); key(h, r, names, POSE); import look; look.clay(m, attr='col'); bpy.context.scene.frame_end = len(POSE) * 10; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[3]), compress=True)
