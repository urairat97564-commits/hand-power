#!/usr/bin/env python3
"""check.py <blend> <name> [outdir]          -> checks meshes + clips
   check.py --clips <blend> <name> [outdir]  -> clips only (skinned with the .blend's own rest mesh)
The packed side is rebuilt from the packed files with numpy only; Blender supplies the reference."""
import sys, os, json, struct
import numpy as np

def read(path):
    b = open(path, 'rb').read(); assert b[:4] == b'GRD1'; n = struct.unpack('<I', b[4:8])[0]; assert n % 4 == 0
    return json.loads(b[8:8 + n]), b[8 + n:]

def mesh(path):
    h, d = read(path)
    dt = np.dtype([('p', '<i2', 3), ('s', '<i2'), ('n', 'i1', 4), ('t', 'i1', 4), ('u', '<u2', 2), ('b', 'u1', 4), ('w', 'u1', 4)])
    V = np.frombuffer(d, dt, h['vertexCount'], h['vertexOffset'])
    I = np.frombuffer(d, '<u2' if h['indexType'] == 'u16' else '<u4', h['indexCount'], h['indexOffset']).astype(int)
    P = V['p'] * np.array(h['posScale']) + h['posOffset']; uv = V['u'] * np.array(h['uvScale']) + h['uvOffset']
    return h, V, I, P, V['n'][:, :3] / 127, V['t'][:, :3] / 127, V['s'].astype(float), uv

def clips(path):
    h, d = read(path); nb = len(h['bones']); out = {}
    for c in h['clips']:
        n, rot, trs, trn = c['frames'], c['rot'], c['trs'], c['trn']; still = [i for i in range(nb) if i not in rot]; o = c['offset']
        def take(dt, count):
            nonlocal o
            a = np.frombuffer(d, dt, count, o); o += a.nbytes + (-a.nbytes % 4); return a
        q = np.zeros((n, nb, 4)); t = np.tile(np.array(h['t0'], float), (n, 1, 1))
        q[:, still] = take('<i2', len(still) * 4).reshape(-1, 4)
        q[:, rot] = take('<i2', n * len(rot) * 4).reshape(n, -1, 4)
        t[:, trs] = take('<f4', len(trs) * 3).reshape(-1, 3)
        t[:, trn] = take('<f4', n * len(trn) * 3).reshape(n, -1, 3)
        out[c['name']] = dict(c, q=q / 32767, t=t)
    return h, out

def skin_matrices(h, c, sec):
    keys = c['keys']; x = min(max(sec * c['fps'], 0), keys[-1]); k = min(int(np.searchsorted(keys, x, 'right')) - 1, len(keys) - 2); a = (x - keys[k]) / (keys[k + 1] - keys[k])
    q = c['q'][k] * (1 - a) + c['q'][k + 1] * a; q /= np.linalg.norm(q, axis=1, keepdims=True); t = c['t'][k] * (1 - a) + c['t'][k + 1] * a
    G = []; par = h['parents']
    for i, (x_, y, z, w) in enumerate(q):
        L = np.eye(4); L[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x_ * y - z * w), 2 * (x_ * z + y * w)], [2 * (x_ * y + z * w), 1 - 2 * (x_ * x_ + z * z), 2 * (y * z - x_ * w)], [2 * (x_ * z - y * w), 2 * (y * z + x_ * w), 1 - 2 * (x_ * x_ + y * y)]]; L[:3, 3] = t[i]
        G.append(G[par[i]] @ L if par[i] >= 0 else L)
    R = np.tile(np.eye(4), (len(G), 1, 1)); R[:, :3] = np.array(h['rest']).reshape(-1, 3, 4)
    return np.array(G) @ np.linalg.inv(R)

def skin(M, P, bi, bw):
    A = sum(bw[:, k, None, None] * M[bi[:, k], :3] for k in range(4))
    return np.einsum('nij,nj->ni', A[:, :, :3], P) + A[:, :, 3]

fails = 0
def line(ok, text):
    global fails
    fails += not ok; print(('PASS ' if ok else 'FAIL ') + text)

def static_checks(path, label):
    h, V, I, P, N, T, S, uv = mesh(path)
    s = V['w'].astype(int).sum(1); line((s == 255).all(), f'{label} weights sum 255 (min {s.min()} max {s.max()})')
    line(V['b'].max() < len(h['bones']), f'{label} bone indices < {len(h["bones"])}')
    c = [r['count'] for r in h['ranges']]; firsts = [r['first'] for r in h['ranges']]
    line(I.min() >= 0 and I.max() < h['vertexCount'] and sum(c) == len(I) and firsts == list(np.cumsum([0] + c[:-1])), f'{label} index range 0..{I.max()} of {h["vertexCount"]}, draw ranges contiguous')
    tri = I.reshape(-1, 3); p = P[tri]; e1, e2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]; u = uv[tri]; d1, d2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]
    fn = np.cross(e1, e2); wind = ((fn[:, None] * N[tri]).sum(2).mean(1) > 0).mean()
    line(wind > .99, f'{label} winding agrees with normals on {wind*100:.2f} % of triangles')
    d1v, d2v = -d1[:, 1], -d2[:, 1]; det = d1[:, 0] * d2v - d2[:, 0] * d1v; ok = np.abs(det) > 1e-7
    Bt = (e2 * d1[:, 0, None] - e1 * d2[:, 0, None]) / np.where(ok, det, 1)[:, None]
    Bv = S[tri][:, :, None] * np.cross(N[tri], T[tri]); agree = (Bv * Bt[:, None]).sum(2) > 0
    z = p[:, :, 2].mean(1)
    for name, sel in (('z>0 half', ok & (z > .01)), ('z<0 half', ok & (z < -.01))):
        a = agree[sel].mean(); line(a > .97, f'{label} tangent sign {name}: bitangent matches UV direction on {a*100:.2f} % of corners (sign -1 on {(S[tri][sel] < 0).mean()*100:.0f} %)')
    return h, V, P

def main(argv):
    only = argv[0] == '--clips'
    if only: argv = argv[1:]
    blend, name = argv[:2]; out = argv[2] if len(argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
    import bpy
    from mathutils import kdtree
    import pack
    S, rig = pack.load(blend); names, _ = pack.bone_order(rig); C = pack.C
    ah, A = clips(f'{out}/{name}_a.bin')
    line(ah['bones'] == names, f'{name}_a.bin has {len(names)} bones in the required order')
    line(set(A) == {a.name for a in bpy.data.actions}, f'clips: {", ".join(A)}')
    meshes = [o for o in S.objects if o.type == 'MESH']
    targets = []
    def evaluated(o):
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.data
        a = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', a); W = np.array(e.matrix_world)
        return (a.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]) @ C.T
    def rest_of(o):
        a = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', a); W = np.array(o.matrix_world)
        return (a.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]) @ C.T
    if only:
        for o in sorted(meshes, key=lambda o: o.name):    # every mesh of the .blend (dragon: body and scales)
            P = rest_of(o); bi = np.zeros((len(P), 4), int); bw = np.zeros((len(P), 4)); gi = {g.index: names.index(g.name) for g in o.vertex_groups if g.name in names}
            for v in o.data.vertices:
                for k, (w, b) in enumerate(sorted(((g.weight, gi[g.group]) for g in v.groups if g.group in gi), reverse=True)[:4]): bw[v.index, k] = w; bi[v.index, k] = b
            bw /= bw.sum(1, keepdims=True); targets.append((o.name, o, P, bi, bw, None))
    else:
        for s in 'hl':
            o = next(o for o in meshes if o.name.endswith('_' + s)); o.hide_viewport = False; o.hide_set(False)
            h, V, P = static_checks(f'{out}/{name}_{s}.bin', f'_{s}')
            line(h['bones'] == names and h['rest'] == ah['rest'], f'_{s} bones and rest matrices equal those of the clip file')
            R = rest_of(o); tree = kdtree.KDTree(len(R))
            for i, p in enumerate(R): tree.insert(p, i)
            tree.balance()
            pv, bvert = [], []; lost = 0
            for i, p in enumerate(P):
                c = [j for _, j, _ in tree.find_range(p, .001)]
                lost += not c; pv += [i] * len(c); bvert += c
            line(lost == 0 and len(set(bvert)) == len(R), f'_{s} rest shape: {len(P)-lost}/{len(P)} packed vertices and {len(set(bvert))}/{len(R)} Blender vertices matched within 1 mm')
            targets.append((f'_{s}', o, P, V['b'].astype(int), V['w'] / 255, (np.array(pv), np.array(bvert))))
    size = max((t[2].max(0) - t[2].min(0)).max() for t in targets); limit = min(.015, .003 * size)
    print(f'     size {size:.2f} m, error limit {limit*100:.2f} cm')
    src = S.render.fps / S.render.fps_base
    for cname, c in A.items():
        pack.set_action(rig, bpy.data.actions[cname]); a = bpy.data.actions[cname].frame_range[0]
        secs = [c['seconds'] * f for f in (.09, .31, .52, .73, .94)]                 # 5 arbitrary times
        secs += [(int(c['keys'][-1] * f) + .5) / c['fps'] for f in (.15, .4, .62, .85)]   # half way between ticks
        keys = [c['keys'][k] / c['fps'] for k in (0, c['frames'] // 3, c['frames'] - 1)]
        err = [None] * len(targets)
        secs += [i / c['fps'] for i in range(c['keys'][-1] + 1) if i not in c['keys']]   # every dropped tick
        for n, sec in enumerate(secs + keys):
            pack.goto(S, a + sec * src); M = skin_matrices(ah, c, sec)
            for k, (label, o, P, bi, bw, m) in enumerate(targets):
                q = skin(M, P, bi, bw); ref = evaluated(o)
                e = np.linalg.norm(q - ref, axis=1) if m is None else np.linalg.norm(q[m[0]] - ref[m[1]], axis=1)
                if err[k] is None: err[k] = np.zeros((2, len(e)))
                r = int(n >= len(secs)); err[k][r] = np.maximum(err[k][r], e)
        for k, (label, o, P, bi, bw, m) in enumerate(targets):
            e = err[k]
            if m is not None:   # several coincident Blender vertices can match one packed vertex: keep the best over the whole clip
                best = np.full(len(P), np.inf); total = e.max(0); np.minimum.at(best, m[0], total); e = e[:, total <= best[m[0]] + 1e-12]
            line(e.max() < limit, f'{label} {cname:7s} max error {e[0].max()*100:.3f} cm at arbitrary times, {e[1].max()*100:.3f} cm at stored keys ({e.max()/size*100:.3f} % of size)')
    for cname, c in A.items():
        if not c['loop']: continue
        label, o, P, bi, bw, m = targets[0]
        gap = np.linalg.norm(skin(skin_matrices(ah, c, 0), P, bi, bw) - skin(skin_matrices(ah, c, c['seconds']), P, bi, bw), axis=1).max()
        line(gap < .002, f'loop gap {cname:7s} {gap*100:.4f} cm')
    print(f'\n{"ALL PASS" if not fails else str(fails) + " FAIL"}')
    sys.exit(1 if fails else 0)

if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); main(sys.argv[1:])
