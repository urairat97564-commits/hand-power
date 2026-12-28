# ส่งออกห้อง: python rx.py เลข… → npz/room<i>.npz + ../out/room<i>.bin, room<i>_s.bin · พิมพ์ผลตรวจ
import sys, os, json, gzip, struct, math, time, random, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from kit import Prop, reset, aodirs, boxuv, solids
import kit, check, zfix
import rk
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'); os.makedirs('npz', exist_ok=True)
NOAO = (5, 10, 31, 19)

# ผิวถูกมองเห็นในห้องปิด = มีช่องว่างหน้าผิว ≥ 12 ซม. สักทิศ
def _seen(B, p, n):
    for sg in (1, -1):
        o = p + n * (.004 * sg)
        for d in check.ESC[::2]:
            if d.dot(n) * sg > .3 and B.ray_cast(o, d, .12)[0] is None: return True
            if -d.y > 0 and Vector((d.x, -d.y, d.z)).dot(n) * sg > .3 and B.ray_cast(o, Vector((d.x, -d.y, d.z)), .12)[0] is None: return True
    return False
check.seen = _seen; zfix._vis = _seen

def bake(R, P):
    D = aodirs(24 if P.hi else 14); VV = []; FF = []; n = 0
    for bm, M, col, uv, sm, cf, ao, us, occ in P.parts:
        bm.verts.ensure_lookup_table()
        if occ and M not in (19,):
            VV += [v.co.copy() for v in bm.verts]; idx = {v: i for i, v in enumerate(bm.verts)}; FF += [[idx[v] + n for v in f.verts] for f in bm.faces]; n += len(bm.verts)
    tree = BVHTree.FromPolygons(VV, FF)
    L = [(Vector((x, z, y)), c, r, k) for x, y, z, c, r, k in R.bake_l]      # Blender (x, z เกม, สูง)
    out = {}; V = []; I = []; cache = {}
    for pi, (bm, M, col, uv, sm, cf, aok, us, occ) in enumerate(P.parts):
        ul = bm.loops.layers.uv.get('u'); cs = math.cos(math.radians(sm)); fa = {f: max(f.calc_area(), 1e-9) for f in bm.faces}
        for f in bm.faces:
            fn = f.normal; ids = []; fc = f.calc_center_median()
            for l in f.loops:
                v = l.vert; N = Vector((0, 0, 0))
                for g in v.link_faces:
                    if g.normal.dot(fn) > cs: N += g.normal * fa[g]
                N = N.normalized() if N.length > 1e-9 else fn; co = v.co; t = l[ul].uv
                key = (pi, id(v), round(N.x, 2), round(N.y, 2), round(N.z, 2), round(t[0], 3), round(t[1], 3)); i = out.get(key)
                if i is None:
                    if M == 19: c = list(col)
                    else:
                        k2 = (pi, id(v), round(N.x, 1), round(N.y, 1), round(N.z, 1)); a = cache.get(k2)
                        if a is None:
                            q = N.to_track_quat('Z', 'Y').to_matrix()
                            o = co + N * .012 + (fc - co).normalized() * .02      # ขยับเข้าในหน้านิดเดียว มุมห้องจึงไม่ดำ
                            s = 0.0
                            for d in D:
                                h = tree.ray_cast(o, q @ d, .9)
                                if h[0] is not None: s += 1 - (h[3] / .9) ** .8 * .85
                            ao_ = max(.22, 1 - s / len(D)) ** .9
                            lr = lg = lb = 0.0
                            for p, lc, r, k in L:
                                d = p - o; e = d.length
                                if e > r * 3.2: continue
                                d /= max(e, 1e-5); nd = max(0.0, (N.dot(d) + .35) / 1.35)
                                if nd <= 0: continue
                                hit = tree.ray_cast(o, d, max(0, e - .12))
                                w = k * nd / (1 + (e / (r * .62)) ** 2) * (.28 if hit[0] is not None else 1.0)
                                lr += lc[0] * w; lg += lc[1] * w; lb += lc[2] * w
                            a = cache[k2] = (ao_, lr, lg, lb)
                        ao_, lr, lg, lb = a
                        if M in NOAO: c = list(col)
                        else:
                            base = .34 + .64 * (1 - (1 - ao_) * min(1.0, aok / .45))
                            c = [x * base * (1 + .34 * min(2.0, w)) * m for x, w, m in zip(col, (lr, lg, lb), (1.0, .985, .975))]
                    i = out[key] = len(V); V.append((co.x, co.z, co.y, N.x, N.z, N.y, *[min(1.59, x) for x in c], M, t[0], t[1]))
                ids.append(i)
            for k in range(1, len(ids) - 1): I.append((ids[0], ids[k], ids[k + 1]))
    V = np.array(V, np.float64); I = np.array(I, np.int64)
    if P.hi: P.sol = solids(P, tree)
    return V, I

def cull(V, I):      # ทิ้งหน้าที่แนบสนิทกับของอื่นทั้งสองด้าน
    T = V[I, :3]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); Ln = np.linalg.norm(g, axis=1); keep = Ln > 2e-7
    g = g / np.maximum(Ln, 1e-12)[:, None]; B = check.bvh(T)
    s = np.sign((g * V[I, 3:6].sum(1)).sum(1)); s[s == 0] = 1; g *= s[:, None]
    D = check.dirs(40, math.radians(-89), math.radians(89), random.Random(3))
    W = [(1 / 3, 1 / 3, 1 / 3), (.86, .07, .07), (.07, .86, .07), (.07, .07, .86), (.46, .46, .08), (.08, .46, .46), (.46, .08, .46)]
    C = T.mean(1)
    for t in np.where(keep)[0]:
        n = Vector(g[t]); vis = False
        for w in W:
            p = Vector(w[0] * T[t][0] + w[1] * T[t][1] + w[2] * T[t][2]) + n * .003
            for d in D:
                if d.dot(n) > .12 and B.ray_cast(p, d, .05)[0] is None: vis = True; break
            if vis: break
        keep[t] = vis or V[I[t, 0], 9] == 19      # บานหน้าต่างห้ามทิ้ง (ทิ้งแล้วเห็นรูที่ขอบ)
    I = I[keep]; used = np.unique(I); R = np.zeros(len(V), np.int64); R[used] = np.arange(len(used))
    return V[used], R[I].astype(I.dtype)

src = open('pack.py').read(); exec(src[src.index('def planes'):src.index("for nm, lods in")])
# ตำแหน่งปัดที่ 1 มม. (เคยปัด 4 มม. → รอยต่อแบบตัว T แยกเห็นเป็นเส้นบางๆ) · ถ้าไฟล์โทรศัพท์เกินงบค่อยปัดสี/เส้นตั้งฉากหยาบลง
def slim(V, c=64, n=20, q=.001):
    V = V.copy(); V[:, :3] = np.round(V[:, :3] / q) * q; V[:, 3:6] = np.round(V[:, 3:6] * n) / n; V[:, 6:9] = np.round(V[:, 6:9] * c) / c; V[:, 10:12] = np.round(V[:, 10:12] * 32) / 32
    V[np.isin(V[:, 9], (0, 5, 10, 13, 20, 29, 31)), 10:12] = 0; return V

def pack_room(i, head, D, out):      # head = ข้อมูล JSON ของห้อง (ไม่รวม G/F) · head['spin'] = ข้อมูลชิ้นหมุน
    meta = [{k: v for k, v in m.items() if k != 'G'} for m in head.get('spin', [])]
    for nm, lods in ((f'room{i}.bin', (True, False)), (f'room{i}_s.bin', (False,))):
        S_ = float(max(np.abs(D[h][0][:, :3]).max() for h in lods) + .001)
        for h in lods:
            for Vs, *_ in D[('spin', h)]: S_ = max(S_, float(np.abs(Vs[:, :3]).max()) + .6)
        for c, n in ((64, 20), (48, 14), (36, 10), (28, 8)):
            B = b''; G = []; F = []
            for h in lods:
                V, I = D[h]; g, b = geo(slim(V, c, n), I, S_); G.append([*g, len(B)]); B += b; F.append([0, 0, 2, .000488, len(B)])
            spin = []
            for k, m in enumerate(meta):
                gs = []
                for h in lods:
                    Vs, Is = D[('spin', h)][k][:2]; g, b = geo(slim(Vs, c, n), Is, S_); gs.append([*g, len(B)]); B += b
                spin.append(dict(m, G=gs))
            H = dict(head, s=round(S_, 5), G=G, F=F)
            if spin: H['spin'] = spin
            js = json.dumps([H], separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); z = gzip.compress(struct.pack('<4sI', b'PRP1', len(js)) + js + B, 9, mtime=0)
            budget = (220000 if i == 8 else 130000) if len(lods) == 1 else (700000 if i == 8 else 420000)
            if len(z) <= budget: break
        open(f'{out}/{nm}', 'wb').write(z); print(nm, 'gz', len(z), 'B · colour', c, 'normal', n, flush=True)

def eyes(M):      # จุดตาในห้องสำหรับตรวจรู
    return M.EYES

def run(i):
    mod = importlib.import_module(f'r{i}'); t = time.time(); D = {}
    for hi in (True, False):
        reset(); P = Prop(f'room{i}', hi); R = rk.Room(P, 100 + i * 7); mod.build(R); R.flush()
        V, I = bake(R, P); V, I = zfix.fix(V, I, .0147 if hi else .024); V, I = cull(V, I) if len(I) > 13800 else (V, I)
        D[hi] = (V, I)
        S = []
        for sp in R.spin:      # ชิ้นหมุน: ปั้นแยก แสงอบจากห้อง
            P2 = Prop(f'spin{i}', hi); R2 = rk.Room(P2, 7); R2.bake_l = R.bake_l; sp['fn'](R2); R2.flush()
            Vs, Is = bake(R2, P2); S.append((Vs, Is, {k: v for k, v in sp.items() if k != 'fn'}))
        D[('spin', hi)] = S
        if hi:
            J = dict(S=P.sol, W=r3(R.win), L=r3(R.lights), M=[], door=r3([R.door_pt])[0], spawn=r3([R.spawn])[0], ceil=r3(R.ceil), fire=r3(R.fire), fx=[[f[0], *[round(float(x), 3) for x in f[1:]]] for f in R.fx], amb=R.amb, snd=R.snd)
            eye = mod.eyes()
    A = D[True][0][:, :3]
    head = dict(n=f'room{i}', a=A.min(0).round(3).tolist(), b=A.max(0).round(3).tolist(), **J)
    if D[('spin', True)]: head['spin'] = [m for *_, m in D[('spin', True)]]
    pack_room(i, head, D, OUT)
    Vh, Ih = D[True]; Vl, Il = D[False]
    tri = lambda h: len(D[h][1]) + sum(len(x[1]) for x in D[('spin', h)])
    np.savez(f'npz/room{i}.npz', Vh=Vh, Ih=Ih, Vl=Vl, Il=Il, J=json.dumps(J), eye=np.array(eye), **{f'S{k}{"hl"[not h]}{q}': D[('spin', h)][k][q == 'I'] for h in (True, False) for k in range(len(D[('spin', h)])) for q in 'VI'}, meta=json.dumps([x[2] for x in D[('spin', True)]]))
    print(f'room{i} tris hi {tri(True)} lo {tri(False)} · solids {len(J["S"])} L {len(J["L"])} fire {len(J["fire"])} spin {len(J and D[("spin", True)])} · {time.time() - t:.0f}s', flush=True)

def r3(L): return [[round(float(x), 3) for x in v] for v in L]
if __name__ == '__main__':
    for a in sys.argv[1:]: run(int(a))
